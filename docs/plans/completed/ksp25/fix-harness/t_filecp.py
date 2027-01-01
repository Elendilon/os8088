"""filecp.inc (assoc's batch B): Cut, Copy, Paste and OSAPI_FILE_COPY's door,
base bytes against new, over a MOCK disk layer.
    python3 t_filecp.py big|small|emu|mega [cases] [seed] [--break NAME] [--cover]
Everything the engine calls OUT to - dsk_goto, dskw_stat_x, the reads, the
writes, the claims - is stopped at its first instruction, LOGGED with the
inputs its own header documents (a name as its string, never its address) and
answered from a generator seeded by the case: success, every refusal, short
reads, a list shed under the paste, redirected volumes, trees past FCP_MAXD.
Registers a callee's contract lets it spend come back as noise. The two
kernels have to make the SAME CALLS WITH THE SAME ARGUMENTS IN THE SAME ORDER
and leave the same record and answer; that is every sector the user's disk
gets, one layer up. kern_small runs its resident stubs and the FILECP.DRV
image (.modp) behind them. --no-empty leaves the first chunk of no bytes out:
the one case the FERR_IO fix changes on purpose. --cover names the instructions nothing reached."""
import os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kh
from dh import *
MODSEG = 0x6000
kh.SEG_OF[".modp"] = kh.SEG_OF[".modpb"] = "MODP_SEG"
_p = kh.K._parse
def _parse(self, path):
    _p(self, path); self.equ["MODP_SEG"] = MODSEG
kh.K._parse = _parse
argv = sys.argv[1:]
brk = argv.pop(argv.index("--break") + 1) if "--break" in argv else None
a = [x for x in argv if not x.startswith("--")]
arm = a[0]; N = int(a[1]) if len(a) > 1 else 400; seed = int(a[2]) if len(a) > 2 else 1
H = os.environ.get("KSP25_H", "/tmp/h")
P = Pair(H + "/base-" + arm, H + "/new-" + arm)
SMALL, MEGA, BIG = arm == "small", arm == "mega", arm != "small"
MODIMG = SMALL
EMPTY = "--no-empty" not in argv      # a first chunk of no bytes (the 2-byte defect's case)

FAR = {"dwf_dskw_read_seq", "dwf_dskw_write_seq", "fpg_opbegin"}
OUT = """dsk_goto dskw_stat_x dskw_mkdir_x dskw_delete_x dskw_rmtree dskw_append_x dskw_write_x dskw_dfree_x
dsk_dotdot_x mem_avail_x mem_claimp_dma_x mem_claimp_x mem_free_x fm_cldrop dskw_sync_x dsk_batch_begin_x mod_live
clo_need dskw_take_slot dskw_ent_store dsk_clus2lba_x dsk_c2lba_arm_x dsk_rd1_x dsk_wr1_x dsk_c2arm_x dsk_dscan
drv_fs_call dwf_dskw_read_seq dwf_dskw_write_seq dsk_farok fpg_opbegin mod_need mod_drop dsk_read_chain_x
dsk_next_clus_x dsk_dirw_start_x dsk_dirw_next_x dsk_dirw_get_x dsk_synth_x fm_stage_name""".split()
if not MODIMG:
    OUT = [x for x in OUT if x not in ("dsk_dirw_start_x", "dsk_dirw_next_x", "dsk_dirw_get_x", "dsk_synth_x",
                                       "dsk_read_chain_x", "dsk_next_clus_x", "mod_need", "mod_drop", "dskw_append_x")]


class Mock:
    """one kernel under the scripted disk layer"""
    def __init__(self, k):
        self.k = k; self.log = []; self.r = random.Random(0); self.seen = set(); self.left = 0; self.empty = None; self.mk = False; self.size = 1
        for n in OUT:
            if k.has(n) and k.sym[n][0] in kh.SEG_OF:
                k.uc.hook_add(UC_HOOK_CODE, self.stop, n, k.lin(n), k.lin(n))
        self.ld = {n for n in OUT if not k.has(n)}
        if "--cover" in argv and k is P.n:
            lo = k.lin("fcp_arm_x" if MODIMG else "fcp_arm"); hi = k.lin("fcp_god") + 24
            self.span = (lo, hi)
            k.uc.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: self.seen.add(a), None, lo, hi)
    def g(self, r): return self.k.uc.reg_read(kh.REG[r])
    def s(self, **kw):
        for r, v in kw.items(): self.k.uc.reg_write(kh.REG[r], v & 0xFFFF)
    def zs(self, seg, off):
        b = self.k.rb((seg * 16 + off) & 0xFFFFF, 14); return b.split(b"\0")[0].decode("latin1")
    def name(self): return self.zs(self.g("ds"), self.g("si"))
    def cf(self, c, z=None):
        fl = self.g("fl") & ~0x8D5 | (self.r.randrange(256) & 0xD4) & ~1
        if z is not None: fl = fl & ~0x40 | (0x40 if z else 0)
        self.k.uc.reg_write(kh.REG["fl"], fl | (1 if c else 0))
    def ch(self): return self.k.gw("dsk_ch") if MEGA else None

    def stop(self, uc, addr, size, n):
        k, r, g, s = self.k, self.r, self.g, self.s
        self.left -= 1
        if self.left < 0: uc.emu_stop(); self.log.append("RUNAWAY"); return
        rnd = lambda: r.randrange(65536)
        bad = r.random() < self.pfail
        L = lambda *a: self.log.append((n,) + a)
        fe = r.choice((1, 2, 4, 6, 7, 8, 9))
        if n == "dsk_goto":
            al, bx = g("ax") & 255, g("bx"); L(al, bx, self.ch())
            k.sb("disk_drive", al); k.sb("dsk_mntok", 1)
            kind = self.kind[al % 4]
            if k.has("dsk_vkind"): k.sb("dsk_vkind", kind)
            k.sb("dsk_spc", self.spc[al % 4]); k.sb("dsk_fattype", self.ft[al % 4])
            if bad: s(ax=r.choice((1, 2))); self.cf(1)
            else:
                k.sw("dsk_cwd", bx)
                if MEGA: k.sw("dsk_cwd", self.ch() if self.ft[al % 4] == 2 else 0, 2); k.sw("dsk_ch", rnd())
                s(ax=rnd()); self.cf(0)
            if kind == 2: s(cx=rnd(), si=rnd())
            if r.random() < .02 and k.has("fcp_lseg"): k.sw("fcp_lseg", 0)        # another task shed the list
        elif n == "dskw_stat_x":
            L(self.name())
            mk, self.mk = self.mk, False
            if not mk and r.random() < self.pmiss: s(ax=r.choice((4, 4, 4, fe)), bx=rnd(), cx=rnd(), dx=rnd()); self.cf(1)
            else:
                at = r.choice((0, 0x20, 0x20, 0x10, 0x10))
                k.uc.mem_write(k.lin("dskw_raw"), r.randbytes(32))
                s(ax=at, bx=r.choice((rnd(), r.randrange(2, 9), r.randrange(2, 400), k.gw("dsk_cwd"))), cx=rnd(), dx=r.randrange(4))
                if MEGA: k.sw("dsk_ch", r.choice((0, rnd())))
                self.cf(0)
            k.sw("dskw_fsec", r.choice((0xFFFF, 5, 9)), 2 if BIG else 0)
        elif n in ("dskw_mkdir_x", "dskw_delete_x", "dskw_rmtree"):
            L(self.name()); s(ax=fe if bad else 0); self.cf(bad); self.mk = n == "dskw_mkdir_x" and not bad
            if n == "dskw_rmtree": s(bx=g("bx"))
        elif n in ("dskw_append_x", "dskw_write_x"):
            L(self.name(), g("es"), g("bx"), g("cx"), g("dx") if n == "dskw_write_x" else None)
            if self.size == 0 and n == "dskw_write_x": self.empty = g("cx")
            s(ax=fe if bad else 0); self.cf(bad)
        elif n == "dskw_dfree_x":
            L(k.gw("dsk_fcgoal") if k.has("dsk_fcgoal") else None)
            big = r.random() < .85
            s(ax=rnd(), dx=(r.randrange(8, 900) if big else 0), bx=r.choice((1, 2, 8, 64))); self.cf(bad)
        elif n == "dsk_dotdot_x":
            L(g("ax"), self.ch()); s(ax=r.choice((0, rnd(), r.randrange(2, 9))))
            if MEGA: k.sw("dsk_ch", r.choice((0, 0, rnd())))
            self.cf(bad)
        elif n == "mem_avail_x": L(); s(ax=r.choice((r.randrange(0, 6), r.randrange(70), 200)), bx=rnd()); self.cf(r.random() < .5)
        elif n in ("mem_claimp_dma_x", "mem_claimp_x"):
            L(g("ax"), g("bx")); b = r.random() < .3
            s(dx=0 if b else 0x7000); self.cf(b)
        elif n == "mem_free_x": L(g("dx"), g("bx")); self.cf(g("dx") == 0)
        elif n == "fm_cldrop": L(); s(ax=rnd()); self.cf(r.random() < .5)
        elif n in ("dskw_sync_x",): L(k.gb("dskw_batch")); self.cf(r.random() < .5)
        elif n == "dsk_batch_begin_x": L(k.gb("dskw_batch")); self.cf(r.random() < .5)
        elif n == "mod_live": L(g("ax") & 255); s(ax=rnd(), bx=rnd()); self.cf(r.random() < .5)
        elif n in ("clo_need", "mod_need"): L(g("ax") & 255 if n == "mod_need" else None); self.cf(bad)
        elif n == "mod_drop": L(g("ax") & 255); self.cf(r.random() < .5)
        elif n == "dskw_take_slot": L(); k.sb("dskw_zapnext", r.randrange(2)); s(ax=rnd()); self.cf(r.random() < .5)
        elif n == "dskw_ent_store": L(k.rb(k.lin("dskw_raw"), 32).hex(), k.gb("dskw_zapnext")); s(ax=fe if bad else rnd()); self.cf(bad)
        elif n in ("dsk_clus2lba_x", "dsk_c2lba_arm_x", "dsk_next_clus_x"): L(g("ax"), self.ch()); s(ax=r.choice((rnd(), r.randrange(2, 400), r.randrange(2, 400)))); self.cf(bad)
        elif n == "dsk_c2arm_x": L()
        elif n == "dsk_rd1_x":
            L(g("ax"), g("es") - k.lseg)
            sec = bytearray(r.randbytes(512))
            if r.random() < .8: sec[32:34] = b".."
            k.uc.mem_write(k.lin("dsk_secbuf"), bytes(sec)); s(bx=rnd(), cx=rnd()); self.cf(bad)
        elif n == "dsk_wr1_x": L(g("ax"), k.rb(k.lin("dsk_secbuf"), 512).hex()); s(bx=rnd(), cx=rnd()); self.cf(bad)
        elif n == "dsk_dscan":
            L(g("ax"), g("cx"), g("dx") & 255, g("bp"), self.ch()); self.ent(bad)
            s(bx=rnd(), dx=rnd(), si=rnd(), bp=rnd())
        elif n == "dsk_dirw_start_x": L(g("ax")); self.cf(r.random() < .5)
        elif n == "dsk_dirw_next_x": L(); s(ax=rnd()); self.cf(bad)
        elif n == "dsk_dirw_get_x":
            L(); x = r.random()
            if x < .15: s(ax=0); self.cf(1, True)
            elif bad: s(ax=7); self.cf(1, False)
            else:
                sec = bytearray(512)
                for i in range(16):
                    e = bytearray(r.randbytes(32)); e[0] = r.choice(b"ABC\xE5. \x00" if i > 4 else b"ABC\xE5.")
                    e[11] = r.choice((0, 0x20, 0x10, 0x0F, 2)); sec[32 * i:32 * i + 32] = e if r.random() < .6 else b"\xE5" + bytes(31)
                k.uc.mem_write(k.lin("dsk_secbuf"), bytes(sec)); s(ax=rnd()); self.cf(0)
        elif n == "dsk_synth_x":
            raw = k.rb(k.lin("dsk_secbuf") + (g("si") - k.off("dsk_secbuf")), 32); L(raw.hex()); self.stage()
            self.cf(r.random() < .5)
        elif n == "fm_stage_name":
            L(g("ax")); k.uc.mem_write(k.lin("fm_name"), b"N%05d.X\0" % r.randrange(9999)); k.sw("fm_ftype", r.choice((0, 1, 2, 2, 3)))
        elif n == "drv_fs_call":
            L(g("bp"), g("ax"), g("dx"), self.name()); s(ax=rnd(), bx=rnd(), cx=rnd(), dx=rnd(), si=rnd(), bp=rnd()); self.cf(r.random() < .5)
        elif n == "dwf_dskw_read_seq":
            c = g("es") * 16 + g("di"); off = k.rw(c + 12) | k.rw(c + 14) << 16; gen = k.rw(c)
            if gen == 0:
                self.size = r.choice((0 if EMPTY else 7, 1, 511, 512, 20000, r.randrange(65536), r.randrange(200000), r.randrange(300000)))
            L(self.name(), g("dx"), g("bx"), g("cx"), gen, off)
            if bad: s(ax=fe, dx=0); self.cf(1)
            else:
                got = min(self.size - off, g("cx"))
                if r.random() < .03 and (EMPTY or off): got = 0
                k.ww(c, 3); k.ww(c + 8, self.size & 0xFFFF); k.ww(c + 10, self.size >> 16)
                k.ww(c + 12, (off + got) & 0xFFFF); k.ww(c + 14, (off + got) >> 16)
                s(ax=got, dx=0); self.cf(0)
        elif n == "dwf_dskw_write_seq":
            cx = g("cx")
            if cx: L(self.name(), g("es"), g("bx"), cx, g("ax") & 255, g("di"))
            else: L("close")
            s(ax=fe if bad else 0)
            if cx and not bad: s(di=r.randrange(1, 65536))
            self.cf(bad)
        elif n == "dsk_farok": L(g("bx") & 255, g("ax")); self.cf(r.random() < .1)
        elif n == "fpg_opbegin": L(g("dx"), g("cx"))
        elif n == "dsk_read_chain_x":
            L(g("ax"), g("dx"), g("es"), g("bx")); k.sw("dsk_chain_end", r.randrange(2, 400))
            if bad: s(ax=g("ax") & 0xFF00 | 1)
            self.cf(bad)
        else: raise KeyError(n)
        # the callee's own return
        sp = g("sp"); ss = g("ss")
        ip = k.rw(ss * 16 + sp); s(ip=ip)
        if n in FAR: s(cs=k.rw(ss * 16 + sp + 2), sp=sp + 4)
        else: s(sp=sp + 2)

    def stage(self):
        r, k = self.r, self.k
        t = (2 if self.deep == 1 else r.choice((0, 1, 1, 0, 2, 2))) if r.random() < self.deep else r.choice((0, 1))
        k.uc.mem_write(k.lin("dsk_ent"), (b"E%05d.Y" % r.randrange(9999)).ljust(16, b"\0") + struct.pack("<HH", t, r.randrange(65536)) + bytes(12))
        if MEGA: k.sw("dsk_ch", r.randrange(65536))
    def ent(self, bad):
        r = self.r
        if bad: self.s(ax=2, cx=r.randrange(65536)); self.cf(1)
        elif r.random() < self.pend: self.s(ax=4, cx=r.randrange(65536)); self.cf(1)
        else: self.stage(); self.s(ax=r.randrange(65536), cx=self.g("cx") + 1); self.cf(0)


def dis(code, at):        # (FCPX's inline word on kern_small is two data bytes)
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16); i = 0
    while i < len(code):
        x = next(md.disasm(code[i:i + 15], at + i), None)
        if x is None: i += 1; continue
        yield x
        i += x.size + (2 if MODIMG and x.mnemonic == "call" and int(x.op_str, 16) & 0xFFFF == P.n.lin("fcpx_go") & 0xFFFF else 0)


M = [Mock(P.b), Mock(P.n)]
CELLS = [n for n in P.b.sym if n.startswith("fcp_") and P.b.sym[n][0] in (".bss", ".modpb") and "." not in n and P.n.has(n)]
for m in M:
    m.size_of = {}
    for sec in (".bss", ".modpb"):
        b = sorted((o, n) for n, (s, o) in m.k.sym.items() if s == sec)
        for (o, n), (q, _) in zip(b, b[1:] + [(b[-1][0] + 1, "")] if b else []): m.size_of[n] = min(q - o, 80)
BREAKS = {  # a routine of the NEW kernel, old bytes, new bytes
    "pend": ("fcp_file2", b"\x00\xFF", b"\xFF\xFF"),
    "span": ("fcp_claim", b"\x31\xDB", b"\x31\xD2"),
    "minkb": ("fcp_claim", b"\xB0\x03", b"\xB0\x04"),
    "maxch": ("fcp_claim", b"\xB4\xFE", b"\xB4\xFC"),
    "made": ("fcp_xfer" if SMALL or 1 else "", b"\xFE\x06", b"\xFE\x0E"),
    "spent": ("fcp_paste_x" if SMALL else "fcp_paste", b"\x88\x2C", b"\x88\x0C"),
    "ans": ("fcp_door_x" if SMALL else "fcp_door", b"\xF5", b"\x90"),
    "list": ("fcp_lnext", b"\x83\xEE\x10", b"\x83\xEE\x20"),
}
if brk:
    f, o, w = BREAKS[brk]
    if brk == "made" and not SMALL: f = "fcp_opend"
    P.n.plant(f, o, w)
def room(k):            # a .bss block of 90 bytes that is nobody's here
    b = sorted((o, n) for n, (s, o) in k.sym.items() if s == ".bss" and "." not in n)
    return {n for (o, n), (q, _) in zip(b, b[1:]) if q - o >= 90 and not n.startswith(("fcp", "dsk", "dskw", "mod", "sch", "fm_"))}
ROOM = sorted(room(P.b) & room(P.n))[0]
bad = 0; calls = 0; ans = {}; empty = [0, 0]
LABEL = {}
for c in range(N):
    R = random.Random(seed * 1000003 + c)
    cfg = dict(pfail=R.choice((0, 0, .01, .05, .2)), pmiss=R.choice((.1, .5, .9, 1)), pend=R.choice((.02, .2, .5, .8)), deep=R.choice((0, .3, .9, 1)),
               kind=[R.choice((0, 0, 1, 2)) if BIG else 0 for _ in range(4)], spc=[R.choice((1, 2, 4, 8, 16, 64)) for _ in range(4)],
               ft=[R.choice((0, 1, 2)) if MEGA else R.randrange(2) for _ in range(4)])
    src, dst = R.randrange(4), R.randrange(4)
    if R.random() < .5: dst = src
    cwd = R.choice((0, R.randrange(2, 9), R.randrange(65536))); dcw = cwd if R.random() < .2 else R.randrange(2, 2000)
    how = R.choice(("paste", "paste", "door", "arm", "list")) if BIG else R.choice(("paste", "paste", "door", "arm"))
    typ = R.choice((0, 1, 1, 2, 2)); op = R.choice((1, 2, 2, 0) if R.random() < .2 else (1, 2)); nm = b"SRC%04d.A" % R.randrange(9999)
    far = MEGA and R.random() < .5; cwh = R.choice((0, 0, 3)); dch = R.choice((0, 0, 5)); junk = R.randbytes(4)
    vseg = R.choice((0, 0x5000, 0x5000)); rec = [(R.choice((0, 1, 2)), b"L%04d.B" % R.randrange(9999)) for _ in range(R.randint(2, 6))]
    idx = R.choice((0, 3, 8, 9, 0xFFFF))
    replies = [R.choice((0, 1, 1, 2, 1)) for _ in range(40)]
    st = {r: R.randrange(65536) for r in ("bx", "cx", "dx", "si", "di", "bp")}
    res = []
    for m in M:
        k = m.k; m.log = []; m.r = random.Random(seed * 7919 + c); m.__dict__.update(cfg); m.left = 1500; m.size = 0
        for n in CELLS:                                          # as boot leaves them
            k.uc.mem_write(k.lin(n), bytes(m.size_of[n]))
        k.sb("dsk_mntok", 0 if c % 97 == 5 else 1); k.sb("disk_drive", src); k.sb("dskw_batch", 0); k.sw("dsk_maxclus", 500)
        k.sw("dsk_cwd", 77); k.uc.mem_write(k.lin("mem_pg_fl") if k.has("mem_pg_fl") else k.lin("fcp_err"), b"\0")
        if MEGA: k.sw("dsk_ch", dch)
        if k.has("fpg_on"): k.sb("fpg_on", junk[0])
        if MODIMG:
            fp = None
        out = []
        def call(n, **kw):
            kw = {**st, **kw}; x = k.run(n, limit=400000, **kw)
            m.log.append(("RET", n, x["ok"], x["spd"], [x[q] == kw[q] for q in ("bx", "cx", "dx", "si", "di", "bp")], x["ds"], x["es"]))
            return x
        if MODIMG:
            hdr = struct.unpack("<8H", k.rb(MODSEG * 16, 16)); tab = k.rb(MODSEG * 16, 32)
            ents = struct.unpack("<4H", tab[14:22])
            t = k.lin("FCPFP")
            for i, e in enumerate(ents): k.ww(t + 4 * i, e); k.ww(t + 4 * i + 2, MODSEG)
        if how == "arm":
            base = k.off(ROOM)                                    # an FS record
            k.sw("fm_vp", base); k.uc.mem_write(k.kseg * 16 + base, bytes(90))
            o = lambda f: k.kseg * 16 + base + k.equ[f]
            k.ww(o("FS_N"), 9); k.wb(o("FS_DRV"), src); k.ww(o("FS_CWD"), cwd)
            if MEGA: k.ww(o("FS_CWDH"), cwh)
            if k.has("fm_vseg"): k.sw("fm_vseg", vseg)
            x = call("fcp_arm", ax=op or 1, bx=idx)
            out.append(("arm", x["cf"], x["ax"] & 255, k.rb(k.lin("fcp_cbop"), k.equ["FCP_CBSZ"]).hex()))
        cb = struct.pack("<BBHH", op, src, cwd, typ) + nm.ljust(13, b"\0") + (struct.pack("<H", cwh) if MEGA else b"")
        if how in ("paste", "list"):
            k.uc.mem_write(k.lin("fcp_cbop"), cb)
            if how == "list":
                lb = b"".join(struct.pack("<H", t) + q.ljust(14, b"\0") for t, q in rec)
                k.uc.mem_write(0x8F000, lb); k.sw("fcp_lseg", 0x8F00 if c % 11 else 0); k.sw("fcp_lcnt", 16 * len(rec))
        if how == "door":
            kw = dict(ax=(op - 1 if op else 7) | (0x80 if far else 0), bx=src | dst << 8, dx=cwd, cx=dcw)
            if c % 41 == 3 and not SMALL: k.sb("fcp_busy", 1)
            k.uc.mem_write(k.lin("api_name"), nm + b"\0"); kw["si"] = k.off("api_name")
            if far: k.uc.mem_write(0x8E000, struct.pack("<4H", cwd, cwh, dcw, dch)); kw["es"] = 0x8E00; kw["di"] = 0
            x = call("fcp_door", **kw); out.append(("door", x["ax"], x["cf"]))
        else:
            x = call("fcp_paste", ax=dst, bx=dcw); i = 0
            while x["ax"] & 255 == 1 and i < 40:
                out.append("ASK"); x = call("fcp_answer", ax=replies[i]); i += 1
            out.append(("paste", x["ax"] & 255))
        skip = {"fcp_rcur"} if EMPTY else {"fcp_rcur", "fcp_flen"}    # (the fix stores it a test earlier)
        cells = {}
        for n in CELLS:
            if n in skip: continue
            cells[n] = k.rb(k.lin(n), m.size_of[n]).hex()
        for n in ("dskw_batch", "fpg_on", "mem_pg_fl"):
            if k.has(n): cells[n] = k.gb(n)
        res.append((m.log, out, cells))
    b, n = res
    calls += len(b[0]); kindk = how; ans[kindk] = ans.get(kindk, 0) + 1
    if b != n:
        bad += 1
        if bad <= 5:
            print("  DIFF case", c, how, "op", op, "type", typ)
            for i, (p, q) in enumerate(zip(b[0], n[0])):
                if p != q: print("    call %d: base %s\n           new  %s" % (i, p, q)); break
            else: print("    lengths", len(b[0]), len(n[0]), "answers", b[1], n[1], {x: (b[2][x], n[2][x]) for x in b[2] if b[2][x] != n[2][x]})
if BIG:                 # A FILE OF NO BYTES is one: what each kernel asks dskw_write_x for
    print("an empty file's create is asked for", ["%d bytes" % m.empty if m.empty is not None else "-" for m in M], "(base, new)")
print(arm, "seed", seed, "cases", N, ans, "calls out", calls)
if "--cover" in argv:
    k = P.n; m = M[1]; lo, hi = m.span; code = k.rb(lo, hi - lo); miss = []; tot = 0
    names = sorted((k.lin(x), x) for x, (s, o) in k.sym.items() if s in (".cold", ".modp") and lo <= k.lin(x) < hi)
    at = lo; skipnext = 0
    for ins in dis(code, lo):
        tot += 1
        if ins.address not in m.seen: miss.append(ins.address)
    import bisect
    d = {}
    for x in miss:
        i = bisect.bisect_right(names, (x, "~")) - 1; d.setdefault(names[i][1], []).append(x - names[i][0])
    print("covered %d of %d" % (tot - len(miss), tot)); print({q: v for q, v in d.items()})
print("FAIL %d" % bad if bad else "ok"); sys.exit(bool(bad))
