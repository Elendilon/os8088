"""DISKOPS.DRV's cloner (m-disk's clone registers): base bytes against new, on
REAL FLOPPY IMAGES, through the whole resident disk layer.
    python3 t_clone.py big|small|mega [cases] [seed] [--break NAME] [--cover] [-v]
Each side starts from ITS OWN machine: 640KB of RAM dumped off a booted
desktop (`dump.py` beside this, MartyPC), with that build's system disk in A:.
The kernel then runs under unicorn - DISKOPS.DRV read off A: by mod_need, the
mounts, the FAT, the heap, READ_SEQ and WRITE_SEQ are its own code - and only
the BIOS is this script: int 13h over the images, with faults. Driven: Clone
Disk drive to drive and in one drive (the swap prompts, with the swap
forgotten, Y, Esc and dead keys), a disk that will not mount (the geometry
probe), Clone Disk to an image file, Write Img, the extended store, every
prompt line, and the module's other verbs (New Folder, Rename, folder delete,
Mount and Unmount Image). Buffers from 20KB to the heap's, and a failing
transfer anywhere. Compared: EVERY int 13h call (registers, address, answer),
every sector of every disk afterwards, each verb's answer and the registers
its contract keeps."""
import os, pickle, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kh
from dh import *
from unicorn import UC_HOOK_INSN
from unicorn.x86_const import UC_X86_INS_IN, UC_X86_INS_OUT
argv = sys.argv[1:]
brk = argv.pop(argv.index("--break") + 1) if "--break" in argv else None
a = [x for x in argv if not x.startswith("-")]
arm = a[0]; N = int(a[1]) if len(a) > 1 else 60; seed = int(a[2]) if len(a) > 2 else 1
H = os.environ.get("KSP25_H", "/tmp/cl")
CLV = dict(START=0, KEY=1, LINE=2, FREE=3, SAVED=4, WIMG=5)
CLA = {0x80: "LINE", 0x81: "DONE", 0x82: "STOP", 0x83: "ERR", 0x85: "JDONE"}
GEO = {368640: (40, 9, 2), 737280: (80, 9, 2), 1228800: (80, 15, 2), 1474560: (80, 18, 2)}


class W(K):
    """one booted machine: its RAM, its symbols, its floppies"""
    def __init__(self, tag):
        self.tag = tag
        super().__init__("%s/%s-%s" % (H, tag, arm))
        self.sysimg = open("%s/%s-%s.img" % (H, tag, arm), "rb").read()
        self.need()

    def reset(self):
        uc = Uc(UC_ARCH_X86, UC_MODE_16); self.uc = uc
        uc.mem_map(0, 0x110000)
        self.regs0, self.ram0 = pickle.load(open("%s/d-%s-%s.pkl" % (H, self.tag, arm), "rb"))
        uc.mem_write(0, self.ram0)
        if "api_coldseg" in self.sym: self.cseg = self.rw(self.lin("api_coldseg")); self.equ["COLD_SEG"] = self.cseg
        uc.mem_write(0xF0000, b"\xF4" * 0x10000)
        uc.hook_add(UC_HOOK_INTR, self._intr)
        uc.hook_add(UC_HOOK_INSN, lambda *a: 0, None, 1, 0, UC_X86_INS_IN)
        uc.hook_add(UC_HOOK_INSN, lambda *a: None, None, 1, 0, UC_X86_INS_OUT)
        self.hlt = {}; self.disk = {}; self.log = []; self.nx = 0; self.fault = self.lbaf = None; self.ask08 = {}; self.avail = None; self.xms = None; self.say = []
        for n, f in (("mmf_osapi_mem_avail", self.h_avail), ("fdf_fdlg_open", self.h_fdlg), ("fm_saycl", self.h_say),
                     ("xm_caps", self.h_xcaps), ("xm_alloc", self.h_xalloc), ("xm_copy", self.h_xcopy), ("xm_free", self.h_xfree)):
            if n in self.sym and self.sym[n][0] in SEG_OF: uc.hook_add(UC_HOOK_CODE, f, None, self.lin(n), self.lin(n))
        self.hf = 0xFF00 * 16
    # --- registers and returns
    def g(self, r): return self.uc.reg_read(kh.REG[r])
    def s(self, **kw):
        for r, v in kw.items(): self.uc.reg_write(kh.REG[r], v & 0xFFFF)
    def cf(self, c): self.uc.reg_write(kh.REG["fl"], self.g("fl") & ~1 | (1 if c else 0))
    def ret(self, far=0):
        sp = self.g("sp"); b = self.g("ss") * 16; self.s(ip=self.rw(b + sp))
        if far: self.s(cs=self.rw(b + sp + 2))
        self.s(sp=sp + (4 if far else 2))
    def h_avail(self, uc, *_):
        if self.avail is not None: self.s(ax=self.avail); self.ret(1)
    def h_fdlg(self, uc, *_): self.say.append(("fdlg", self.rb(self.kseg * 16 + self.g("si"), 13).split(b"\0")[0], self.g("bx") - self.off("fm_name"), self.g("di") - self.off("fm_img_done_x"), self.g("ax") & 255)); self.cf(0); self.ret(1)
    def h_say(self, uc, *_): self.say.append(("say", self.g("ax") & 255)); self.ret()
    def h_xcaps(self, uc, *_):
        if self.xms is not None: self.s(ax=self.xkb); self.cf(0); self.ret()
    def h_xalloc(self, uc, *_):
        if self.xms is not None: self.say.append(("xalloc", self.g("dx"), self.g("ax"))); self.s(dx=0x12, ax=0); self.cf(self.xbad == 1); self.ret()
    def h_xfree(self, uc, *_):
        if self.xms is not None: self.say.append(("xfree", self.g("dx"), self.g("ax"))); self.cf(0); self.ret()
    def h_xcopy(self, uc, *_):
        if self.xms is None: return
        b = (self.g("es") * 16 + self.g("si")) & 0xFFFFF; x = (self.g("dx") << 16 | self.g("ax")) - 0x120000; n = self.g("cx"); d = self.g("di")
        self.log.append(("xms", b, x, n, d)); self.xn += 1
        if self.xbad == 2 and self.xn == 5: self.s(ax=3); self.cf(1)
        else:
            if d == 0: self.xms[x:x + n] = self.rb(b, n)
            else: self.uc.mem_write(b, bytes(self.xms[x:x + n]))
            self.cf(0)
        self.ret()
    # --- the BIOS
    def _intr(self, uc, no, ud):
        off, seg = struct.unpack("<HH", uc.mem_read(no * 4, 4))
        if seg < 0xC000 or no == 0x81: return super()._intr(uc, no, ud)
        if no == 0x13: return self.i13()
        if no == 0x1A: t = self.rw(0x46C); self.s(ax=0, cx=0, dx=t); return
        if no in (0x10, 0x11, 0x12, 0x15, 0x16): return
        self.log.append(("int", no))
    def tick(self, n):
        t = (self.rw(0x46C) + n) & 0xFFFF; self.ww(0x46C, t); self.sw("ticks", self.gw("ticks") + n)
    def i13(self):
        ax, bx, cx, dx, es = (self.g(r) for r in ("ax", "bx", "cx", "dx", "es")); ah = ax >> 8; u = dx & 255
        self.tick(3); d = self.disk.get(u); st = 0
        if ah == 0: self.s(ax=0); self.cf(0); return
        if ah == 8:
            q = self.ask08.get(u)
            if q is None: self.log.append(("08", u, "no")); self.s(ax=0x100, cx=0); self.cf(1); return
            c, s, h = q; c -= 1; self.log.append(("08", u)); self.s(ax=0, bx=4, cx=(c & 255) << 8 | (c >> 8) << 6 | s, dx=(h - 1) << 8 | 2, di=0x1234, es=0xF000, bp=0x5555); self.cf(0); return
        if ah in (2, 3, 4):
            self.nx += 1; n = ax & 255; cyl = cx >> 8 | (cx & 0xC0) << 2; sec = cx & 63; hd = dx >> 8; lin = (es * 16 + bx) & 0xFFFFF
            self.wb(0x43F, self.rb(0x43F)[0] | 1 << u); self.wb(0x440, 37)
            if self.fault and self.nx >= self.fault[0] and self.nx < self.fault[0] + self.fault[1] and (self.fault[3] == 0 or ah == self.fault[3]): st = self.fault[2]
            elif d is None: st = 0x80
            elif ah != 4 and (lin & 0xFFFF) + n * 512 > 0x10000: st = 9
            else:
                C, S, Hh = GEO[len(d)]
                if sec < 1 or sec > S or cyl >= C or hd >= Hh: st = 4
                else:
                    lba = (cyl * Hh + hd) * S + sec - 1
                    if lba + n > C * S * Hh: st = 4
                    elif self.lbaf and self.lbaf[0] == u and self.lbaf[1] <= lba < self.lbaf[2] and self.lbaf[3] == ah: st = self.lbaf[4]
                    elif ah == 2: self.uc.mem_write(lin, bytes(d[lba * 512:(lba + n) * 512]))
                    elif ah == 3: d[lba * 512:(lba + n) * 512] = self.rb(lin, n * 512)
            rah = self.gw("dsk_rah_seg") * 16                    # (the read-ahead's claim sits under the image, whose size is the point)
            self.log.append(("13", ah, n, cx, dx, "cache" if rah and 0 <= lin - rah < 32768 else lin, st)); self.wb(0x441, st)
            self.s(ax=st << 8 | (0 if st else n)); self.cf(st != 0); return
        self.log.append(("13?", ah, u)); self.s(ax=0x100); self.cf(1)

    # --- calls
    def go(self, name, far=0, limit=60_000_000, **kw):
        k = {**dict(ax=0, bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, bp=0x6666), **kw}
        self.s(**k); self.s(ds=self.kseg, es=self.kseg, ss=self.lseg, sp=self.equ["STK0_TOP"] - 32)
        self.uc.reg_write(kh.REG["fl"], 0x202); seg, off = self.seg(name), self.off(name)
        if far: self._push(0xFF00); self._push(0)
        else: self._push(self.halt(seg))
        sp1 = self.g("sp"); self.s(cs=seg, ip=off)
        self.uc.mem_write(0xFF000, b"\xF4"); n = 0
        self.uc.emu_start(seg * 16 + off, 0, count=limit)
        while True:
            cs, ip = self.g("cs"), self.g("ip")
            if (cs, ip) == ((0xFF00, 1) if far else (seg, (self.rw(self.lseg * 16 + sp1) + 1) & 0xFFFF)) and self.g("sp") == sp1 + (4 if far else 2): break
            if self.rb((cs * 16 + ip - 1) & 0xFFFFF) == b"\xF4" and n < 2000:      # the idle's own hlt: a tick
                n += 1; self.tick(1); self.uc.emu_start(cs * 16 + ip, 0, count=limit); continue
            raise RuntimeError("%s: %s did not come back: %X:%X" % (self.tag, name, cs, ip))
        return {r: self.g(r) for r in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es")} | {"cf": self.g("fl") & 1, "kept": [self.g(r) == k[r] for r in ("cx", "dx", "si", "di", "bp")] + [self.g("ds") == self.kseg, self.g("es") == self.kseg]}
    def halt(self, seg):
        """a near return to a byte the kernel's own code already has an F4h in: nothing is written for it"""
        if seg not in self.hlt: c = self.sec[".cold" if seg != self.kseg else ".text"]; o = c["vstart"] + 16; self.hlt[seg] = o + self.rb(seg * 16 + o, c["length"] - 64).index(b"\xF4")
        return self.hlt[seg]
    def verb(self, v, **kw):
        """clo_call: the resident thunk, DL the verb"""
        r = self.go("clo_call", dx=0x3300 | v, **kw); r["kept"][1] = None        # DX: clo_disp_x's own
        return r
    def need(self):
        self.disk = {0: bytearray(self.sysimg), 1: None}; self.sb("sch_cur", 0); self.go("gfx_lock")
        r = self.go("clo_need"); assert not r["cf"], "DISKOPS.DRV did not load: %r" % self.log[-4:]
        self.mod = self.rw(self.lin("CLFP") + 2) * 16
        self.disk = {}; self.log.clear()
        self.snap = self.rb(0, 0xA0000); self.ctx = self.uc.context_save()
    def back(self):
        self.uc.mem_write(0, self.snap); self.uc.ctl_remove_cache(0, 0xA0000)
        if self.pl: self.uc.mem_write(*self.pl); self.uc.ctl_remove_cache(self.pl[0], self.pl[0] + 16)
        self.log = []; self.say = []; self.nx = 0; self.fault = self.lbaf = None; self.xms = None; self.ask08 = {}; self.avail = None; self.out = []; self.xn = 0
    pl = None
    def modplant(self, name, old, new, nth=0):
        b = [(o, n) for n, (s, o) in self.sym.items() if s == ".modl" and "." not in n]; o0 = self.sym[name][1]; o1 = min(o for o, n in b if o > o0)
        body = self.snap[self.mod + o0:self.mod + o1]; at = -1
        for _ in range(nth + 1): at = body.find(old, at + 1); assert at >= 0, (name, old.hex(), body.hex())
        self.pl = (self.mod + o0 + at, new)


P = [W("base"), W("new")]
def one_clock():
    """the two desktops were dumped at different moments: the NEW one takes the
    base's clock (a FAT stamp and a volume's serial are made of it)"""
    n, b = P[1], P[0]; sn = bytearray(n.snap); import re as _re
    for nm in n.sym:
        if _re.match(r"(ticks|clk_\w+|sch_(cycles|pit_last|subs)|ui_lastt)$", nm) and n.sym[nm][0] in (".text", ".bss") and nm in b.sym:
            z = min(o for q, (s, o) in n.sym.items() if s == n.sym[nm][0] and o > n.sym[nm][1]) - n.sym[nm][1]
            if n.sym[nm][0] == ".text" and z > 8: continue                 # code
            sn[n.lin(nm):n.lin(nm) + z] = b.snap[b.lin(nm):b.lin(nm) + z]
    sn[0x46C:0x471] = b.snap[0x46C:0x471]; n.snap = bytes(sn)
one_clock()
BREAKS = {
    "last": ("clo_rd", b"\x29\xF1", b"\x31\xF1"),        # what is left of the disk
    "skip0": ("clo_wr", b"\xBA\x20\x00", b"\xBA\x00\x00"), "dir": ("clo_span", b"\x88\xDA", b"\x88\xFA"),
    "span": ("clo_span", b"\xF7\xE1", b"\xF7\xE3"), "fput": ("clo_fput", b"\x91", b"\x90"),
    "foff": ("clo_imgrun", b"\xF7\xF1", b"\xF7\xF3"), "boot0": ("clo_keepboot", b"\xB9\x00\x01", b"\xB9\xFF\x00"),
    "src": ("clo_issrc", b"\x75", b"\x74", 1), "err": ("clo_ioerr", b"\xF9", b"\xF8"), "ferr": ("clo_ferr", b"\xF9", b"\xF8"),
    "geom": ("clo_geom_img", b"\x46", b"\x90"), "ask08": ("clo_ask08", b"\xD0\xC4", b"\xD0\xCC"),
    "next": ("clo_nextvol", b"\xB0\xFE", b"\xB0\xFD"), "regs": ("clo_keepboot", b"\x5F\x59", b"\x59\x5F"),
}
if brk: P[1].modplant(*BREAKS[brk])
seen = set()
if "--cover" in argv:
    w = P[1]; lo = w.mod + w.sym["clo_disp_x"][1]; hi = w.mod + min(o for n, (s, o) in w.sym.items() if s == ".modl" and n.startswith("cmz_") and "." not in n)
    w.uc.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: seen.add(a), None, lo, hi)
IMG = {n: open("%s/fl-%s.img" % (H, n), "rb").read() for n in ("apps", "files", "big")}
R0 = random.Random(99); RAW = {n: R0.randbytes(n) for n in GEO}


def both(f):
    o = []
    for w in P:
        try: o.append(f(w))
        except (RuntimeError, UcError) as e: o.append(("DIED", str(e).replace(w.tag, "?")))
    return o


def run(w, c):
    """one scripted operation; everything the user and the disks see goes in the answer"""
    w.back(); w.disk = {u: bytearray(x) if x is not None else None for u, x in c["disks"].items()}
    w.wb(0x43F, 0); w.wb(0x440, 0)                                           # other disks went in: the motors are off
    w.avail = c["avail"]; w.fault = None; w.ask08 = dict(c["ask08"])
    if c["xms"] is not None: w.xms = bytearray(1474560); w.xkb, w.xbad = c["xms"]
    out = w.out
    def note(tag, r):
        al = r["ax"] & 255; k = CLA.get(al, al)
        out.append((tag, r["cf"], k if not r["cf"] else ("AX", r["ax"]), r["ax"] >> 8 if k == "ERR" else None, r["bx"] if k == "DONE" else None, r["kept"]))
        return k if not r["cf"] else "REFUSED"
    def lines():
        for al in (0, 1, 2, 3):
            buf = w.off("fm_hdrbuf"); w.uc.mem_write(w.lin("fm_hdrbuf"), b"\0" * 64)
            r = w.go("clo_call", dx=0x3300 | 2, ax=al, di=buf); out.append(("line", al, w.rb(w.lin("fm_hdrbuf"), 64).split(b"\0")[0], r["di"] - buf, r["cf"]))
    def mount(v):
        r = w.go("dsk_goto", ax=v, bx=0); out.append(("mount", v, r["cf"], w.gb("dsk_mntok"))); return w.gb("dsk_mntok")
    kind = c["kind"]
    if kind in ("disk", "image"):
        ok = mount(c["src"]); w.fault = c["fault"]; w.nx = 0
        r = w.verb(0, ax=c["src"] | ok << 8); k = note("start", r); w.lbaf = c["lbaf"]
        if c["twice"]: note("again", w.verb(0, ax=c["src"] ^ 1)); note("wimg again", w.verb(5, ax=0, bx=5, cx=0xA000))
        if k != "REFUSED" or 1:
            if w.gw("clo_seg"):
                lines()
                want = 0xFE if kind == "image" else c["src"] if c["swap"] else c["src"] ^ 1
                if c["aim"]:                                             # Space until the prompt names the target wanted
                    for _ in range(12):
                        if w.rb(w.gw("clo_seg") * 16 + 1)[0] == want: break
                        note("space", w.verb(1, ax=32)); lines()
                for key in c["keys"]:
                    st = w.rb(w.gw("clo_seg") * 16 + 2)[0]
                    if kind == "disk" and c["swap"]:                     # the disk box, when the prompt asks - or not
                        want = {1: "src", 5: "src", 2: "tgt", 3: "tgt"}.get(st)
                        if want and key[1]:
                            w.disk["now"] = want; w.disk[c["src"]], w.disk["box"] = (w.disk["S"], w.disk["T"]) if want == "src" else (w.disk["T"], w.disk["S"])
                            w.wb(0x43F, 0); w.wb(0x440, 0)
                    k = note("key %r" % key[0], w.verb(1, ax=key[0], si=w.off("fm_name")))
                    if k == "LINE" and w.say and w.say[-1][0] == "fdlg" and len(w.say) != c.get("nsay"):
                        c["nsay"] = len(w.say)
                        w.uc.mem_write(w.lin("fdlg_name"), c["fname"] + b"\0"); mount(c["fvol"]); k = note("saved", w.verb(4)); break
                    lines()
                    if k != "LINE": break
            note("free", w.verb(3)); out.append(("seg", w.gw("clo_seg")))
    elif kind == "wimg":
        mount(c["fvol"]); w.fault = c["fault"]; w.nx = 0
        w.uc.mem_write(w.lin("fdlg_name"), c["fname"] + b"\0")
        k = note("wimg", w.verb(5, ax=c["tgt"], bx=c["size"] >> 16, cx=c["size"] & 0xFFFF))
        if w.gw("clo_seg"):
            lines(); w.lbaf = c["lbaf"]
            if c["gone"]: w.go("dsk_goto", ax=c["tgt"], bx=0); w.disk[c["fvol"]] = None; w.wb(0x43F, 0); w.wb(0x440, 0)
            for key in c["keys"]:
                k = note("key %r" % key[0], w.verb(1, ax=key[0]))
                if k != "LINE": break
            note("free", w.verb(3)); out.append(("seg", w.gw("clo_seg")))
    else:                                                                    # the module's other verbs, through their resident doors
        mount(c["fvol"]); w.fault = c["fault"]; w.nx = 0
        for v, n1, n2 in c["ops"]:
            nm = w.lin("fm_name"); w.uc.mem_write(nm, n1 + b"\0")
            if v == "mkdir": r = w.go("dskw_mkdir_x", si=w.off("fm_name"))
            elif v == "rmtree": r = w.go("dskw_rmtree", si=w.off("fm_name"))
            elif v == "imgmount":
                if "img_mount" and arm == "small": continue
                w.uc.mem_write(w.lin("fm_name"), n1 + b"\0"); r = w.verb(6, si=w.off("fm_name"), cx=c["size"] & 0xFFFF, bx=c["size"] >> 16)
            out.append((v, r["cf"], r["ax"] if r["cf"] else None))
    out.append(("geom", [w.gw(x) for x in ("disk_spt", "disk_heads", "dsk_totsec")], w.gb("disk_drive"), w.gw("dsk_cwd"), w.gb("dsk_rah_busy")))
    return out, w.log, w.say, {u: bytes(x) for u, x in w.disk.items() if isinstance(x, bytearray)}


bad = 0; kinds = {}; total = 0; ends = {}
for i in range(N):
    R = random.Random(seed * 7919 + i); kind = R.choice(("disk", "disk", "disk", "image", "image", "wimg", "wimg", "other"))
    SZ = 368640 if arm != "mega" or R.random() < .6 else R.choice((737280, 1474560))
    good = {368640: [IMG["apps"]], 737280: [], 1474560: []}[SZ]
    src = R.choice(good + [RAW[SZ]]) if good else RAW[SZ]
    blank = R.choice((None, 1, 1)) and R0.randbytes(0) or bytes(RAW[SZ][::-1])
    c = dict(kind=kind, src=R.randrange(2), fvol=0, avail=R.choice((20, 26, 30, 41, 60, 100, 200, 300, 700)), xms=None, fault=None, nsay=None)
    c["tgt"] = c["src"] ^ 1; c["twice"] = R.random() < .1; c["gone"] = R.random() < .1; c["lbaf"] = None
    if R.random() < .2: c["lbaf"] = (R.randrange(2), 0, R.choice((1, 1, 2, 20)), R.choice((3, 3, 2)), R.choice((3, 4)))
    g = GEO[SZ]; c["ask08"] = {u: R.choice((g, g, (80, 18, 2), (80, 9, 2), None, (40, 9, 1))) for u in (0, 1)}
    if R.random() < .45: c["fault"] = (R.choice((1, 2, 3, 5, R.randrange(1, 90), R.randrange(1, 90), R.randrange(1, 20))), R.choice((1, 2, 3, 99, 9999)), R.choice((3, 4, 0x80, 0x10)), R.choice((0, 2, 3)))
    if kind == "disk":
        c["swap"] = R.random() < .6
        c["disks"] = {c["src"]: src, c["tgt"]: blank if R.random() < .9 else None}
        if c["swap"]: c["disks"].update(S=src, T=blank if R.random() < .9 else src)
        if arm != "small" and R.random() < .5: c["xms"] = (R.choice((0, 360, 1440, 3000)), R.choice((0, 0, 0, 1, 2)))
        ks = [(13, 1)] * 60 if R.random() < .5 else [(R.choice((13, 13, 13, 13, ord("y"), ord("Y"), ord("x"), 1, 32)), R.random() < .8) for _ in range(60)]
        if R.random() < .15: ks[R.randrange(8)] = (27, 1)
        c["aim"] = R.random() < .9; c["fname"] = b"OUT.IMG"; c["keys"] = ks
    elif kind == "image":
        c["fvol"] = c["src"] ^ 1; c["swap"] = 0; c["fname"] = R.choice((b"OUT.IMG", b"DISK.IMG", b"README.TXT"))
        if R.random() < .1: c["fvol"] = c["src"]
        c["disks"] = {c["src"]: src, c["src"] ^ 1: IMG["big"] if R.random() < .85 else IMG["files"]}
        c["aim"] = R.random() < .95; c["keys"] = [(13, 0)] + [(R.choice((13, 32, 27)), 0) for _ in range(9)]
    elif kind == "wimg":
        c["tgt"] = R.randrange(2); c["fvol"] = c["tgt"] ^ 1 if R.random() < .9 else c["tgt"]; c["fname"] = R.choice((b"PIC.IMG", b"PIC.IMG", b"PIC.IMG", b"SHORT.IMG", b"ZERO.IMG", b"GONE.IMG"))
        c["size"] = R.choice((368640, 368640, 368640, 368640, 737280, 1228800, 1474560, 1234, 368641))
        c["disks"] = {c["tgt"]: blank, c["fvol"]: IMG["big"]}
        c["keys"] = [(R.choice((13, 13, 13, ord("y"), 27)), 0) for _ in range(6)]
    else:
        c["fvol"] = R.randrange(2); c["disks"] = {c["fvol"]: IMG["big"], c["fvol"] ^ 1: src}; c["size"] = 368640
        c["ops"] = [(R.choice(("mkdir", "rmtree", "rmtree", "imgmount")), R.choice((b"NEWDIR", b"TREE", b"PIC.IMG", b"BAD*NM", b"SUB")), b"") for _ in range(4)]
    c["nsay"] = None; x = None
    res = both(lambda w: run(w, dict(c)))
    kinds[kind] = kinds.get(kind, 0) + 1
    if "-v" in argv: print(i, kind, {k: v for k, v in c.items() if k not in ("disks", "keys")}, [(o[0], o[2]) for o in res[0][0] if len(o) == 6][-9:] if res[0][0] != "DIED" else res[0], res[0][1][-2:], res[0][2][-3:] if len(res[0]) > 2 else "")
    if res[0][0] == "DIED" or res[0] != res[1]:
        bad += 1
        if bad <= 4:
            print("  DIFF", i, kind, {k: v for k, v in c.items() if k not in ("disks", "keys")})
            if res[0][0] == "DIED" or res[1][0] == "DIED": print("    base", str(res[0])[:200], "\n    new ", str(res[1])[:200])
            else:
                for nm, p, q in zip(("answers", "int 13h", "said"), res[0], res[1]):
                    for j, (s, t) in enumerate(zip(p, q)):
                        if s != t: print("    %s %d of %d/%d: base %s\n       new  %s" % (nm, j, len(p), len(q), s, t)); break
                    else:
                        if len(p) != len(q): print("   ", nm, "lengths", len(p), len(q))
                print("    disks:", {u: sum(x != y for x, y in zip(res[0][3][u], res[1][3].get(u, b""))) for u in res[0][3]})
    if res[0][0] != "DIED":
        total += len(res[0][1])
        for o in res[0][0]:
            if len(o) == 6: ends[(kind, o[0][:3], o[2] if o[2] != "ERR" else "ERR %s" % o[3])] = ends.get((kind, o[0][:3], o[2] if o[2] != "ERR" else "ERR %s" % o[3]), 0) + 1
print(arm, "seed", seed, "cases", N, kinds, "int 13h calls", total)
print("   answers seen:", {" ".join(map(str, k)): v for k, v in sorted(ends.items(), key=str)})
if seen:
    import capstone
    w = P[1]; code = w.snap[lo:hi]; md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16); md.skipdata = True
    names = sorted((w.mod + o, n) for n, (s, o) in w.sym.items() if s == ".modl"); d = {}; tot = miss = 0; import bisect
    for ins in md.disasm(code, 0):
        ad = lo + ins.address; tot += 1
        if ad not in seen: miss += 1; n = names[bisect.bisect_right(names, (ad, "~")) - 1]; d.setdefault(n[1], []).append(ad - n[0])
    print("   covered %d of %d" % (tot - miss, tot), d)
print("FAIL %d" % bad if bad else "ok"); sys.exit(bool(bad))
