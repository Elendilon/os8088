#!/usr/bin/env python3
"""os88bootrec - wrap a system disk in the FREEZE RECORDER, and read its reports.

    python3 tools/os88bootrec.py wrap build/os8088-360.img -o OUT.img
    python3 tools/os88bootrec.py names OUT.json 017B 0060:72AC 179B:0166
    python3 tools/os88bootrec.py report OUT.json BOOTLOG.TXT
    python3 tools/os88bootrec.py wrap build/os8088-720.img -o OUT.img --auto
    python3 tools/os88bootrec.py auto OUT.json DIR|IMAGE   (the files it left)

SPEC.md 127.6 is the contract, tools/bootrec/bootrec.asm the recorder.

For a machine that FREEZES, in the boot or the OS, and a user with a camera.
The kernel on the disk is the shipped KERNEL.SYS, byte for byte: only the boot
sector is replaced, two files are added (BOOTREC.SYS, BOOTLOG.TXT) and the
drivers of DROP and DROP2 make room for them. All the
instrumenting is done in RAM at stage 2's last jump, off tables this file makes
from the kernel's own map and listing - so a report's numbers mean something
only with the .json written beside the image. KEEP THAT FILE.
"""
import argparse
import base64
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from os88fat import Fat12          # noqa: E402
import os88layout                   # noqa: E402

MON_KB = 56
LF_BOOT, LF_ROLL = 1, 2
HDR = 4
LOG_BYTES = 8192
# What the 360KB disk gives up for the two files: SPEC.md 127.1 rule 6's list,
# none of it read by a boot (a floppy boot asks for HIBER.DRV only when the
# disk carries a hibernation).
DROP = ("SAVER.DRV", "HIBER.DRV", "RAMDISK.DRV", "RAMPAGE.DRV")
# ...and, where those are not enough (the 360KB disk), the network's file
# system and its page: a machine under test has no use for either.
DROP2 = ("HTTPFS.DRV", "HTTPPAGE.DRV")
DATA_OPS = {"db", "dw", "dd", "dq", "dt", "times", "incbin", "resb", "resw",
            "resd", "align", "alignb"}

# The 512-byte blocks of the kernel that never match at the handoff: the boot
# header's two words and the variables stage 2 and the splash write.
OWN = ("00", "01", "02", "03")

# What of `.text` is worth a one-shot INT 3: the boot's own path through it.
# `.ovl` and `.boot3` are boot-only and get every label and every call.
TEXT = ("kmain", "ui_task", "wm_paint_all", "cursor_show", "sch_idle_body",
        "task_yield")

VARS = ["ticks", "sch_lock", "sch_cur", "sch_top", "sch_coop", "sch_chbusy",
        "sch_idleslot", "sch_idlewake", "sch_idlespin", "sch_fast",
        "sch_old08", "sch_old08+2", "spl_live", "spl_busy", "spl_fseg",
        "spl_ifp", "spl_ifseg", "cpu_tier", "vid_kind", "vid_seg", "vid_avail",
        "disk_drive", "dsk_bootvol", "api_coldseg", "mem_base", "mem_top",
        "snd_live", "ui_rebootq", "fdd_dbg_blk", "fdd_dbg_blk+2",
        "fdd_dbg_blk+4", "fdd_dbg_blk+6", "fdd_dbg_blk+8", "fdd_dbg_blk+10",
        "mou_bases", "mou_bases+2", "mou_need", "mou_p2st", "kbm_ivec",
        "boot_ticks", "drv_tab+14", "clk_tier", "gfx_lockv", "cur_lazy"]


def kernel_tables(build):
    """syms, sections, equates - and the LISTING of that same assembly.

    os88sym proves its own assembly byte-identical to build/kernel.bin and
    runs whatever $NASM names, so a wrapper that adds `-l` gives the listing
    of exactly the kernel on the disk.
    """
    tmp = tempfile.mkdtemp(prefix="os88bootrec")
    lst = os.path.join(tmp, "k.lst")
    real = os.environ.get("NASM", "nasm")
    wrap = os.path.join(tmp, "nasm")
    with open(wrap, "w") as f:
        f.write('#!/bin/sh\nexec "%s" -l "%s" "$@"\n' % (real, lst))
    os.chmod(wrap, 0o755)
    os.environ["NASM"] = wrap
    os.environ["OS88_NOSYMCACHE"] = "1"
    os.environ["OS88_BUILD"] = build
    import os88sym
    try:
        off, sect, equ = os88sym._load(os88sym._DEFAULT, True)
        with open(lst, errors="replace") as f:
            lines = f.read().split("\n")
    finally:
        os.environ["NASM"] = real
        for p in (lst, wrap):
            if os.path.exists(p):
                os.unlink(p)
        os.rmdir(tmp)
    return off, sect, equ, lines


LINE = re.compile(r"^ *\d+ (?:([0-9A-F]{8}) (\S+))? *(?:<\d+>)? ?(.*)$")
LABEL = re.compile(r"^([A-Za-z_.$?@%][\w.$?@#~]*):?(?:\s|$)")


def vstarts(build):
    """{section: vstart}, off kernel.map's summary: a listing counts from 0."""
    with open(os.path.join(build, "kernel.map")) as f:
        return dict((m[2], int(m[1], 16)) for m in re.finditer(
            r"^ +([0-9A-F]+) +[0-9A-F]+ +[0-9A-F]+ +[0-9A-F]+ +\w+ +(\.\w+)$",
            f.read(), re.M))


def code_points(lines, off, sect, vstart):
    """{(section, offset): name} of the labels that stand on an INSTRUCTION in
    `.ovl`, `.boot3` and TEXT, of the calls in the first two, and of every
    other routine of the resident kernel (`.text`'s and `.cold`'s globals)."""
    want = {}
    last = ""
    pend = []
    cursec = None
    where = {}
    for n, s in sect.items():
        where.setdefault(n, s)
    for ln in lines:
        m = LINE.match(ln)
        if not m:
            continue
        addr, hexb, src = m.groups()
        code = src.split(";", 1)[0].rstrip()
        lm = LABEL.match(code)
        if lm and (code[lm.end(1):lm.end(1) + 1] == ":" ):
            n = lm.group(1)
            if n.startswith("."):
                full = last + n
            else:
                full = last = n
            if full in off:
                pend.append(full)
                cursec = where[full]
            code = code[lm.end(1) + 1:].strip()
        sm = re.match(r"\s*\[?section\s+(\.\w+)", code)
        if sm:
            cursec = sm.group(1)
            pend = []
            continue
        if not addr or not hexb or hexb.startswith("<"):
            continue
        a = int(addr, 16)
        if pend:
            a += vstart.get(where[pend[0]], 0)
        op = code.split()[0].lower() if code.split() else ""
        isdata = op in DATA_OPS or op == ""
        for n in pend:
            if off[n] == a and not isdata:
                s = where[n]
                g = n.split(".")[0]
                if s in (".ovl", ".boot3") or (s == ".text" and g in TEXT) or \
                        (s in (".text", ".cold") and n == g):
                    want.setdefault((s, a), n)
        pend = []
        if cursec in (".ovl", ".boot3") and op == "call" and last:
            if where.get(last) == cursec and off[last] <= a:
                want.setdefault((cursec, a), "%s+%Xh call" % (
                    last, a - off[last]))
    return want


def add_file(fat, name, data):
    """Add NAME; its sectors' LBAs, in order."""
    fd, p = tempfile.mkstemp()
    os.write(fd, data)
    os.close(fd)
    try:
        fat.add(p, name)
    finally:
        os.unlink(p)
    first = struct.unpack_from("<H", fat.find(name)[2], 26)[0]
    lbas = [fat.cluster_lba(c) + i for c in fat.chain(first)
            for i in range(fat.spc)]
    return lbas[:-(-len(data) // 512)]


# --- the automatic session's disk (SPEC.md 127.6.1) ----------------------------
# The letters are atab's rows in bootrec.asm, in its order.
TESTS = (("a", "no os8088: HLT, the ROM's handlers, 18 a second"),
         ("b", "no os8088: HLT, the ROM's handlers, 291 a second, mode 2"),
         ("c", "no os8088: HLT, our int 08h and no ROM, 1165 a second"),
         ("d", "no os8088: HLT, sch_isr's shape and stacks, 18 a second"),
         ("e", "no os8088: HLT, the same, 291 a second"),
         ("f", "no os8088: HLT, the same, every line but the timer masked"),
         ("g", "no os8088: NOP for HLT, otherwise e (the control)"),
         ("h", "os8088 as it is"),
         ("i", "os8088, the CPU taken for an 8088"),
         ("j", "os8088, IRQ3 masked"),
         ("k", "os8088, only the timer may end a HLT"),
         ("l", "os8088, the ROM's int 08h never entered"),
         ("m", "os8088, the CPU cache flushed round the HLT"),
         ("n", "os8088 as it is, arrow keys held"))
WHY = {0: "", 1: "boot stopped", 2: "boot going round", 3: "desktop stopped",
       4: "asked for", 5: "timer stopped", 6: "REGISTER/SP CHANGED OVER HLT",
       7: "STACK MEMORY CHANGED OVER HLT", 8: "time up: it ran",
       9: "A HANDLER RETURNED WITH A WRONG SP", 10: "WRONG FRAME PUSHED AT HLT",
       11: "ROM INT 08 RETURNED A WRONG SP", 12: "ROM INT 08 CHANGED BX",
       0x80: "FAULT 00", 0x83: "FAULT: stray INT 3", 0x86: "FAULT 06",
       0x87: "FAULT 07", 0x8D: "FAULT 0D"}
AL_HDR, AL_LN, AL_DMP, NREP, REPSZ = 84, 27, 500, 9, 8192
DLOW, NEVX, EVSZ = 224, 512, 12
BSS = 0x8000
DUMP = DLOW * 512 + MON_KB * 1024 - BSS
# ...and what its disk carries none of: programs, which no test opens. Every
# driver but DROP's stays, so the boot is the shipped disk's.
STRIP = ("APPS", "GAMES", "MEDIA", "INSTALL.O88", "README.TXT", "BOOTHD.SYS",
         "SYSTEM/TASKMGR.O88", "SYSTEM/THEWIRE.O88", "SYSTEM/RLAPPLY.O88",
         "SYSTEM/WALLIMP.O88", "SYSTEM/SYSCHECK.O88", "SYSTEM/FSCHECK.DRV")


def strip(fat, name):
    """Free a root entry, or a folder's, and all under it if it is one."""
    o = None
    d, _, leaf = name.rpartition("/")
    if d:
        up = fat.find(d)[2]
        for c in fat.chain(struct.unpack_from("<H", up, 26)[0]) if up else ():
            at = fat.cluster_off(c)
            for k in range(at, at + fat.spc * fat.bps, 32):
                if bytes(fat.img[k:k + 11]) == fat.raw11(leaf):
                    o, e = k, bytes(fat.img[k:k + 32])
    else:
        o, e = fat.find(name)[1:]
    if o is None:
        return

    def free(ent):
        first = struct.unpack_from("<H", ent, 26)[0]
        if not first:
            return
        ch = fat.chain(first)
        if ent[11] & 0x10:
            for c in ch:
                at = fat.cluster_off(c)
                d = bytes(fat.img[at:at + fat.spc * fat.bps])
                for k in range(0, len(d), 32):
                    x = d[k:k + 32]
                    if x[0] not in (0, 0xE5, 0x2E) and not x[11] & 0x08:
                        free(x)
        for c in ch:
            fat.put(c, 0)
    free(e)
    fat.img[o] = 0xE5


def compact(fat):
    """Every file's clusters down into the lowest free ones, so what is free is
    one run at the top. Folders stay where they are (their `..` name them), and
    so does KERNEL.SYS, which is lowest already."""
    prev = {}                           # cluster -> who names it

    def walk(offs):
        for o in offs:
            x = fat.img[o:o + 32]
            if x[0] in (0, 0xE5, 0x2E) or x[11] & 0x08:
                continue
            ch = fat.chain(struct.unpack_from("<H", x, 26)[0])
            if x[11] & 0x10:
                for c in ch:
                    at = fat.cluster_off(c)
                    walk(range(at, at + fat.spc * fat.bps, 32))
                continue
            for k, c in enumerate(ch):
                prev[c] = ("dir", o) if k == 0 else ("fat", ch[k - 1])
    walk(range(fat.root_off, fat.root_off + fat.nroot * 32, 32))
    n = fat.spc * fat.bps
    while True:
        c, t = max(prev), min(fat.free_clusters())
        if t > c:
            return
        fat.img[fat.cluster_off(t):fat.cluster_off(t) + n] = \
            fat.img[fat.cluster_off(c):fat.cluster_off(c) + n]
        nxt = fat.get(c)
        fat.put(t, nxt)
        fat.put(c, 0)
        kind, who = prev.pop(c)
        if kind == "dir":
            struct.pack_into("<H", fat.img, who + 26, t)
        else:
            fat.put(who, t)
        prev[t] = (kind, who)
        if nxt in prev:
            prev[nxt] = ("fat", t)


def add_run(fat, name, data):
    """add_file in ONE run, the highest that fits. Its first LBA."""
    need = -(-len(data) // (fat.spc * fat.bps))
    free = set(fat.free_clusters())
    for top in sorted(free, reverse=True):
        run = range(top - need + 1, top + 1)
        if all(c in free for c in run):
            break
    else:
        raise SystemExit("os88bootrec: no run of %d clusters for %s"
                         % (need, name))
    fat.free_clusters = lambda: list(run)
    try:
        lba = add_file(fat, name, data)
    finally:
        del fat.free_clusters
    assert lba == list(range(lba[0], lba[0] + len(lba)))
    return lba[0]


def autolog():
    h = (b"os8088 tests: . not run, > started, P ran, X report, H hung the PC"
         .ljust(AL_HDR - 2) + b"\r\n")
    b = h + b"".join(b"%s=. 00000000 why=00 rep=-\r\n" % n.encode()
                     for n, _ in TESTS)
    assert len(h) == AL_HDR and len(b) == AL_HDR + AL_LN * len(TESTS) <= AL_DMP
    b = b.ljust(AL_DMP) + b"0"
    return (b.ljust(510) + b"\r\n").ljust(512 + NREP * REPSZ)


def loglba_seed(fat):
    """What tells one geometry's disk from another's of the same kernel."""
    return (fat.total, fat.spt, fat.free_clusters()[:4])


def assemble(src, defs=()):
    fd, p = tempfile.mkstemp()
    os.close(fd)
    try:
        subprocess.run([os.environ.get("NASM", "nasm"), "-f", "bin",
                        "-w+error", "-DMON_KB=%d" % MON_KB] + list(defs) +
                       ["-o", p, os.path.join(HERE, "bootrec", src)],
                       check=True)
        with open(p, "rb") as f:
            return bytearray(f.read())
    finally:
        if os.path.exists(p):
            os.unlink(p)


def wrap(a):
    build = os.path.abspath(a.build)
    off, sect, equ, lines = kernel_tables(build)
    with open(os.path.join(build, "kernel.bin"), "rb") as f:
        kern = f.read()
    kseg = equ["KERNEL_SEG"] if "KERNEL_SEG" in equ else 0x60
    segs = {".text": kseg, ".ovl": equ["FAT_SEG"], ".boot3": equ["B3_SEG"],
            ".cold": equ["COLD_SEG"]}
    pad = os88layout.boot2_pad()
    fat = Fat12(a.image)
    sysf = fat.read("KERNEL.SYS")
    with open(os.path.join(build, "kernel.sys"), "rb") as f:
        if f.read() != sysf:
            raise SystemExit("os88bootrec: %s does not carry %s/kernel.sys - "
                             "the tables would describe another kernel"
                             % (a.image, a.build))

    def filebyte(sec, o, n):
        """The kernel's bytes at section:offset, out of kernel.bin."""
        at = os88layout.seg_at(segs[sec], kseg) + o
        return kern[at:at + n]

    pts = code_points(lines, off, sect, vstarts(build))
    order = sorted(pts, key=lambda k: (segs[k[0]], k[1]))
    at = {}
    for n in off:                       # ...and who each call is OF
        at.setdefault((sect[n], off[n]), n)
    where = dict((v, k) for k, v in segs.items())
    where[equ["BLOB_SEG_AT"]] = ".boot2"
    for s, o in order:
        if pts[s, o].endswith(" call"):
            b = filebyte(s, o, 5)
            t = None
            if b[0] == 0xE8:
                t = (s, (o + 3 + struct.unpack_from("<h", b, 1)[0]) & 0xFFFF)
            elif b[0] == 0x9A:
                to, ts = struct.unpack_from("<HH", b, 1)
                t = (where.get(ts), to)
            pts[s, o] += " " + at.get(t, "(indirect)")
    names = [pts[k] for k in order]

    def flags(sec, name):
        g = name.split(".")[0].split("+")[0]
        boot = sec in (".ovl", ".boot3") or (sec == ".text" and g in TEXT)
        roll = sec in (".text", ".cold") and g != "kmain"
        return LF_BOOT * boot | LF_ROLL * roll
    tab = b"".join(struct.pack("<HH", segs[s], o) + filebyte(s, o, 1) +
                   bytes((flags(s, pts[s, o]),)) for s, o in order)
    desk = names.index("ui_task")

    # --- the variants' patches ------------------------------------------------
    pats = []

    def patch(mask, seg, o, old, new):
        assert len(old) == len(new) <= 3
        pats.append(struct.pack("<HHHH", mask, seg, o, len(old)) +
                    old.ljust(3, b"\0") + new.ljust(3, b"\0"))

    # `mov [cpu_tier], al`, the one store of the verdict: without it the tier
    # stays what the image was built with, an 8088
    d1, t = off["cpu_detect.store"], off["cpu_tier"]
    st = b"\xA2" + struct.pack("<H", t)
    if filebyte(".ovl", d1, 3) != st or filebyte(sect["cpu_tier"], t, 1) != b"\0":
        raise SystemExit("os88bootrec: cpu_detect.store is not `mov [cpu_tier], "
                         "al` over an 8088's tier any more")
    patch(0x01, segs[".ovl"], d1, st, b"\x90\x90\x90")
    h = off["sch_idle_body.rearm"] - 1
    assert filebyte(".text", h, 1) == b"\xF4", "the idle task's hlt moved"
    patch(0x02, kseg, h, b"\xF4", b"\x90")
    # ...and THE SCREEN IS SIXTEEN LINES SHORTER, every variant: the CGA's and
    # the Hercules's rows of the blob's vid_tab, which vid_init applies again
    # after the handoff. The recorder's two live rows go under it.
    for row, high in (((0xB800, 80, 1, 1, 0x2000, 0x4000, 0xC050, 640), 200),
                      ((0xB000, 90, 3, 2, 0x2000, 0x8000, 0x805A, 720), 348)):
        r = struct.pack("<9H", *row, high)
        i = kern[:pad].find(r)
        if i < 0 or kern[:pad].find(r, i + 1) >= 0:
            raise SystemExit("os88bootrec: the blob's vid_tab moved")
        patch(0x4000, equ["BLOB_SEG_AT"], i + 16, r[16:],
              struct.pack("<H", high - 16))
    o = off["dsk_fdd_probe"]
    patch(0x04, segs[".ovl"], o, filebyte(".ovl", o, 3), b"\xB0\x01\xC3")
    o = off["drv_sniff"]
    patch(0x08, segs[".ovl"], o, filebyte(".ovl", o, 1), b"\xCB")
    blob = equ["BLOB_SEG_AT"]

    if a.hang:                          # the recorder's own test: stop there
        how, _, n = a.hang.partition(":")
        new = {"spin": b"\xEB\xFE", "cli": b"\xFA\xEB\xFE",
               "ud": b"\x0F\xFF"}[how]
        s = sect[n]
        patch(0x4000, segs[s], off[n], filebyte(s, off[n], len(new)), new)

    # --- variables, sums, the last jump ---------------------------------------
    var, vnames = [], []
    for v in VARS:
        n, _, plus = v.partition("+")
        if n not in off or sect[n] not in (".text", ".bss"):
            continue
        vnames.append(v)
        short = "%s%s" % (n.split("_", 1)[-1][:6 - len(plus)], plus)
        var.append(struct.pack("<HH", kseg, off[n] + int(plus or 0)) +
                   short.encode().ljust(6)[:6])
    end = os88layout.seg_at(segs[".boot3"], kseg) + section_len(off, sect, ".boot3")
    img = kern[pad:end]
    nsum = len(img) // 512
    sums = b"".join(struct.pack("<H", sum(struct.unpack_from(
        "<256H", img, i * 512)) & 0xFFFF) for i in range(nsum))
    jmp = kern[:pad].find(struct.pack("<BHH", 0xEA, 0, kseg))
    if jmp < 0 or kern[:pad].find(struct.pack("<BHH", 0xEA, 0, kseg),
                                  jmp + 1) >= 0:
        raise SystemExit("os88bootrec: stage 2's `jmp 0060:0000` is not the "
                         "one far jump of its shape any more")

    # --- the recorder's image -------------------------------------------------
    mon = assemble("bootrec.asm")
    bss = struct.unpack_from("<H", mon, 36)[0]
    boot = bytes(fat.img[:512])
    if mon[HDR:HDR + 4] != b"BREC":
        raise SystemExit("os88bootrec: bootrec.asm's header moved")

    def put(at, blob_):
        if len(mon) & 1:
            mon.append(0)
        struct.pack_into("<H", mon, at, len(mon))
        mon.extend(blob_)

    def word(at, v):
        struct.pack_into("<H", mon, at, v)
    word(8, len(order)); put(10, tab)
    word(12, len(pats)); put(14, b"".join(pats))
    word(16, len(var)); put(18, b"".join(var))
    word(20, nsum); put(22, sums)
    put(24, boot)
    word(26, blob); word(28, jmp)
    word(30, off["vid_kind"]); word(32, desk)
    for n in DROP:
        if fat.find(n)[2] is not None:
            fat.delete(n)
    if a.auto:
        for n in STRIP + DROP:
            strip(fat, n)
        compact(fat)
        word(102, add_run(fat, "DUMP1.BIN", bytes(DUMP)))
        word(104, add_run(fat, "DUMP2.BIN", bytes(DUMP)))
        word(100, add_run(fat, "AUTOLOG.TXT", autolog()))
        word(98, 1)
        word(106, a.auto_shift)
    room = (len(mon) + LOG_BYTES + 4096) // (fat.spc * fat.bps)
    for n in DROP2:
        if len(fat.free_clusters()) < room and fat.find(n)[2] is not None:
            fat.delete(n)
    log = b"The boot recorder has not written a report on this disk yet.\r\n"
    loglba = add_file(fat, "BOOTLOG.TXT", log.ljust(LOG_BYTES))
    put(34, struct.pack("<%dH" % len(loglba), *loglba))
    word(78, h)
    for at_, n in ((80, "api_coldseg"), (84, "sch_cur"), (86, "sch_lock"),
                   (88, "gfx_lock_flag"), (90, "fsx_task")):
        word(at_, off[n])
    word(82, equ["COLD_SEG"])
    stamp = zlib.crc32(tab + sums + str(loglba_seed(fat)).encode()) or 1
    struct.pack_into("<I", mon, 92, stamp)
    if a.desk_secs:
        word(96, a.desk_secs * 18)
    title = (a.title or os.path.basename(a.image)).encode()[:39]
    mon[38:38 + len(title)] = title
    while len(mon) % 512:
        mon.append(0)
    assert bss == BSS
    if len(mon) > bss:
        raise SystemExit("os88bootrec: %d bytes of recorder and tables, and "
                         "its bss is at %d" % (len(mon), bss))
    monlba = add_file(fat, "BOOTREC.SYS", bytes(mon))
    if a.readme:
        with open(a.readme, "rb") as f:
            t = f.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        add_file(fat, "BOOTREC.TXT", t)

    # --- the boot sector: ours, with the volume's own BPB ---------------------
    bs = assemble("brboot.asm")
    bs[3:62] = boot[3:62]
    struct.pack_into("<I", bs, 376, stamp)
    if len(monlba) > 64:
        raise SystemExit("os88bootrec: the loader's sector table holds 64")
    struct.pack_into("<%dH" % (len(monlba) + 1), bs, 380, len(monlba), *monlba)
    fat.img[:512] = bs
    with open(a.output, "wb") as f:
        f.write(fat.img)

    side = os.path.splitext(a.output)[0] + ".json"
    js = {"image": os.path.basename(a.image), "title": title.decode(),
          "steps": [["%04X:%04X" % (segs[s], o), n]
                    for (s, o), n in zip(order, names)],
          "vars": vnames, "segs": {k: v for k, v in segs.items()},
          "cold": equ.get("COLD_SEG"), "blob": blob, "blocks": nsum,
          "kern": base64.b64encode(zlib.compress(img, 9)).decode(),
          "ksegs": {n: [segs[n], section_len(off, sect, n)]
                    for n in (".text", ".cold")},
          "equ": {"stacks": [off.get("mou_pstack"), off.get("sch_chstack"),
                             off.get("sch_stacks")], "low": 0x0C79},
          "syms": sorted([sect[n], off[n], n] for n in off
                         if sect[n] in (".text", ".cold", ".vga", ".bss",
                                        ".ovl", ".boot3", ".boot2"))}
    with open(side, "w") as f:
        json.dump(js, f)
    print("os88bootrec: %s: %d steps, %d patches, %d variables, %d blocks "
          "summed; recorder %d bytes; names in %s"
          % (a.output, len(order), len(pats), len(var), nsum, len(mon),
             side))


def section_len(off, sect, name):
    return max(off[n] for n in off if sect[n] == name)


# --- reading a report ----------------------------------------------------------
def resolve(js, seg, o):
    segs = js["segs"]
    secs = []
    for s, v in segs.items():
        if v == seg:
            secs.append(s)
    if seg == segs[".text"]:
        secs += [".vga", ".bss"]
    if seg == js["blob"]:
        secs.append(".boot2")
    if js["cold"] and js["cold"] - 0x200 <= seg <= js["cold"]:
        secs.append(".cold")            # home, or slid down over `.vga`
    if seg >= 0xC000:
        return "ROM"
    best = None
    for s, at, n in js["syms"]:
        if s in secs and at <= o and (best is None or at >= best[1]):
            best = (s, at, n)
    if not best:
        return ("not the kernel's: a program, or the recorder at the top of "
                "memory (the idle hlt it executes)")
    return "%s+%Xh (%s)" % (best[2], o - best[1], best[0])


def names(a):
    with open(a.json) as f:
        js = json.load(f)
    for t in a.what:
        m = re.fullmatch(r"([0-9A-Fa-f]{4}):([0-9A-Fa-f]{4})", t)
        if m:
            print("%s  %s" % (t, resolve(js, int(m[1], 16), int(m[2], 16))))
        else:
            i = int(t.split("@")[0], 16)
            print("%s  %s  %s" % ((t,) + tuple(js["steps"][i])))


def report(a):
    with open(a.json) as f:
        js = json.load(f)
    with open(a.log, "rb") as f:
        text = f.read(8000).decode("latin1")
    reptext(js, text)


def reptext(js, text):
    print(text.rstrip("\0 "))
    print("\n--- decoded, newest first ---")
    for m in re.finditer(r"\b([0-9A-F]{4})@([0-9A-F]{4})\b", text):
        i, t = int(m[1], 16), int(m[2], 16)
        if t and i < len(js["steps"]):
            print("  tick %5d (%6.2f s)  %s  %s" % ((t, t / 18.2065) +
                                                    tuple(js["steps"][i])))
    print("--- the kernel image ---")
    m = re.search(r"at the handoff (\d+) of \d+:\s*\n([0-9A-F ]*)", text)
    if m:
        bad = [b for b in m[2].split() if b not in OWN]
        print("  %s" % (("BLOCKS CORRUPT IN RAM: " + " ".join(bad)) if bad else
                        "as built (blocks 00-03 hold the splash's own "
                        "variables and always differ)"))
    print("--- addresses ---")
    seen = set()
    for m in re.finditer(r"\b([0-9A-F]{4}):([0-9A-F]{4})\b", text):
        if m[0] not in seen and m[0] != "0000:0000":
            seen.add(m[0])
            print("  %s  %s" % (m[0], resolve(js, int(m[1], 16),
                                              int(m[2], 16))))


def autoread(a):
    """AUTOLOG.TXT and the two dumps, out of a folder or a disk image."""
    out = {}
    if os.path.isdir(a.src):
        have = {n.upper(): n for n in os.listdir(a.src)}
        for n in ("AUTOLOG.TXT", "DUMP1.BIN", "DUMP2.BIN"):
            if n in have:
                with open(os.path.join(a.src, have[n]), "rb") as f:
                    out[n] = f.read()
    else:
        fat = Fat12(a.src)
        for n in ("AUTOLOG.TXT", "DUMP1.BIN", "DUMP2.BIN"):
            out[n] = fat.read(n)
    return out


def auto(a):
    with open(a.json) as f:
        js = json.load(f)
    fs = autoread(a)
    log = fs["AUTOLOG.TXT"]
    print(log[:AL_HDR].decode("latin1").strip())
    reps = []
    for i, (n, what) in enumerate(TESTS):
        ln = log[AL_HDR + i * AL_LN:][:AL_LN].decode("latin1")
        st, val, why, rep = ln[2], ln[4:12], int(ln[17:19], 16), ln[24]
        v = int(val, 16)
        if i < 7:
            t = "%d wakes" % v
        elif v >> 16:
            t = "in the BOOT, tick %d" % (v & 0xFFFF)
        else:
            t = "%.1f s of desktop" % (v / 18.2065)
        print("  %s  %s  %-58s %-22s %s%s" % (
            n, st, what, t if st in "PX" else "", WHY.get(why, hex(why))
            if st in "PX" else "", "  [report %s]" % rep if rep != "-" else ""))
        if rep != "-" and st in "PX":
            reps.append((n, int(rep), st))
    nd = log[AL_DMP] - 48
    for n, r, st in reps:
        if st == "P" and not a.all:
            continue
        print("\n===== test %s, report %d =====" % (n, r))
        at = 512 + (r - 1) * REPSZ
        reptext(js, log[at:at + 8000].decode("latin1"))
    for k in range(nd):
        d = fs.get("DUMP%d.BIN" % (k + 1))
        if d and len(d) == DUMP:
            print("\n===== DUMP%d.BIN =====" % (k + 1))
            dump(js, d)


def dump(js, d):
    low, mon = d[:DLOW * 512], d[DLOW * 512:]
    w = lambda b, o: struct.unpack_from("<H", b, o)[0]     # noqa: E731
    at = (w(mon, 1024) - BSS - 1026) // EVSZ
    print("interrupt edges, newest last (H hlt r out, 0 tick R into the ROM, "
          "1-7 in, A-H their return, ! a return with no frame)")
    ev = [mon[1026 + ((at + i) % NEVX) * EVSZ:][:EVSZ] for i in range(NEVX)]
    for e in [e for e in ev if e[0]][-64:]:
        _, cs, ip, fl, ss, sp = struct.unpack("<6H", e)
        print("  %s %d  %04X:%04X fl %04X  sp %04X:%04X  %s" % (
            chr(e[0]), e[1], cs, ip, fl, ss, sp, resolve(js, cs, ip)))
    print("the kernel's code against what was built (a few are its own "
          "variables; 0CCh is the recorder's):")
    kern = zlib.decompress(base64.b64decode(js["kern"]))
    o = next(o for _, o, x in js["syms"] if x == "api_coldseg")
    home, slid = struct.pack("<H", js["cold"]), low[0x600 + o:0x602 + o]
    for sec, (seg, n) in js["ksegs"].items():
        src = os88layout.seg_at(seg, 0x60) - os88layout.seg_at(0x60, 0x60)
        cur = seg
        if sec == ".cold":
            cur = struct.unpack("<H", slid)[0]
        runs = []
        o = min(x[1] for x in js["syms"] if x[0] == sec)    # (its vstart)
        n = min(n, len(kern) - src, len(low) - cur * 16)
        mem = low[cur * 16:cur * 16 + n]
        want = kern[src:src + n]
        while o < n:
            if want[o:o + 2] == home and mem[o:o + 2] == slid:
                o += 2                  # a far call's segment: `.cold` slid
                continue
            if mem[o] != want[o] and mem[o] != 0xCC:
                e = o
                while e < n and mem[e] != want[e]:
                    e += 1
                runs.append((o, e - o))
                o = e
            o += 1
        print("  %s at %04X: %d runs differ" % (sec, cur, len(runs)))
        for o, k in runs[:80]:
            print("    %04X +%-3d %s  %s -> %s" % (
                o, k, resolve(js, seg, o), want[o:o + min(k, 8)].hex(),
                mem[o:o + min(k, 8)].hex()))
    lo = js["equ"]["low"] * 16
    print("the interrupt and idle stacks, LOW_SEG %04X:" % js["equ"]["low"])
    for o in range(0x6D0, 0x860, 16):
        print("  %04X  %s" % (o, " ".join("%04X" % w(low, lo + o + i)
                                          for i in range(0, 16, 2))))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("wrap")
    w.add_argument("image")
    w.add_argument("-o", "--output", required=True)
    w.add_argument("--build", default=os.path.join(ROOT, "build"))
    w.add_argument("--title")
    w.add_argument("--readme")
    w.add_argument("--desk-secs", type=int, help="TEST ONLY: how long a "
                   "desktop may stop before it is reported (120)")
    w.add_argument("--hang", metavar="spin|cli|ud:LABEL", help="TEST ONLY: "
                   "make the boot stop at LABEL - looping, looping with "
                   "interrupts off, or on an invalid opcode")
    w.add_argument("--auto", action="store_true", help="the automatic "
                   "session's disk: no programs, and room for its log and dumps")
    w.add_argument("--auto-shift", type=int, default=0, help="TEST ONLY: "
                   "every test's length shifted right by this")
    u = sub.add_parser("auto")
    u.add_argument("json")
    u.add_argument("src", help="a folder with the files, or a disk image")
    u.add_argument("--all", action="store_true", help="the reports of the "
                   "tests that ran to their end as well")
    n = sub.add_parser("names")
    n.add_argument("json")
    n.add_argument("what", nargs="+")
    r = sub.add_parser("report")
    r.add_argument("json")
    r.add_argument("log")
    a = p.parse_args()
    {"wrap": wrap, "names": names, "report": report, "auto": auto}[a.cmd](a)


if __name__ == "__main__":
    main()
