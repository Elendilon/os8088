"""softgfx.inc (gfx-softgfx, S1-S7): the 1bpp renderer, base bytes against new.
    python3 t_softgfx.py big|small|emu|mega [cases] [seed] [--break NAME] [--cost]
Every entry of the file is driven through its own door: sw_fill, sw_fill_gray,
sw_xor_fill, sw_fill_pat, sw_save, sw_restore (whole and sub-rect), gfx_spans
(-> sw_spans), gfx_blit4 (-> sw_blit_row) and sw_pairbuild, on CGA, Hercules
and a linear 1bpp geometry. The framebuffer starts as noise and is compared
WHOLE (64KB), with the caller's buffer, every register a caller gets back, the
segments and SP. Prints `ok` or `FAIL` and the clocks per routine."""
import random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dh import *
a = [x for x in sys.argv[1:] if not x.startswith("--")]
brk = None
if "--break" in sys.argv:
    brk = sys.argv[sys.argv.index("--break") + 1]; a.remove(brk)
arm = a[0]; N = int(a[1]) if len(a) > 1 else 400; seed = int(a[2]) if len(a) > 2 else 1
H = os.environ.get("KSP25_H", "/tmp/h")
P = Pair(H + "/base-" + arm, H + "/new-" + arm, meter="--cost" in sys.argv)
R = random.Random(seed)
GEO = {"cga": (640, 200, 80, 1, 1, 0x2000, 0x4000, 80 - 0x4000, 0xB800),
       "herc": (720, 348, 90, 3, 2, 0x2000, 0x8000, 90 - 0x8000, 0xB000),
       "lin": (640, 480, 80, 0, 0, 80, 0, 0, 0xB000)}
BUF = 0xC000                    # the caller's segment
BREAKS = {  # routine, old, new (bytes in the NEW image)
    "prime": ("sw_blit_row", b"\xD3\xC2", b"\xD3\xCA"),        # rol dx,cl -> ror
    "rest": ("sw_blit_row", b"\x83\xE1\x03", b"\x83\xE1\x01"),  # the leftover pairs
    "odd": ("sw_blit_row", b"\x19\xED", b"\x31\xED"),          # sbb bp,bp -> xor: the odd pixel lost
    "tail": ("sw_blit_row", b"\x20\xE0", b"\x08\xE0"),         # and al,ah -> or
    "mode": ("sw_rect", b"\xFE\xC8", b"\xFE\xC0"),             # dec al -> inc
    "toggle": ("sw_ink", b"\xB0\xFF", b"\xB0\x00"),            # the dither stops alternating
    "ink": ("sw_ink", b"\x80\xFC\x01", b"\x80\xFC\x02"),
    "roff": ("sw_rect", b"\x97", b"\x90"),                     # xchg ax,di
    "pat": ("sw_fill_pat", b"\x92", b"\x90"),                  # xchg ax,dx
    "save": ("sw_xfer", b"\x96", b"\x90"),
    "restore": ("sw_xfer", b"\x97", b"\x90"),
    "step": ("sw_xfer", b"\x29\xEB", b"\x01\xEB"),
    "pbit": ("sw_pbit", b"\x24\x01", b"\x24\x00"),
    "span": ("sw_spans", b"\x92", b"\x90")}
if brk: P.n.plant(*BREAKS[brk])

def geo(k, g):
    w, h, st, bm, bs, ra, wb, wf, seg = GEO[g]
    for n, v in dict(vid_seg=seg, vid_rseg=seg, vid_tseg=seg, vid_stride=st, vid_bmask=bm, vid_bshift=bs,
                     vid_rowadd=ra, vid_wrapbit=wb, vid_wrapfix=wf & 0xFFFF, vid_cw=w, vid_ch=h,
                     vid_cwm1=w - 1, vid_chm1=h - 1, vid_cwm8=w - 8, vid_chm8=h - 8, vid_w=w, vid_h=h,
                     vid_wm1=w - 1, vid_hm1=h - 1).items():
        k.sw(n, v)
    k.sb("vid_mono", 1); k.sb("vid_planes", 1); k.sb("vid_kind", 1)
    if k.has("vid_ndisp"): k.sb("vid_ndisp", 1)
    nt = min(h, 480)
    for y in range(nt):
        k.sw("vid_rowtab", (y & bm) * 0x2000 + (y >> bs) * st, 2 * y)
    k.sw("vid_rowmax", nt if geo.tab else 0)
geo.tab = True

KEEP = ("ds", "es", "ok", "spd")          # (LOW_SEG moves with the kernel's size, so SS and SP do)
bad = 0; runs = {}; costs = {}; sets = 0
def rect(w, h):
    k = R.random()
    if k < .08:                                 # off an edge, or empty
        x1 = R.randint(-40, w + 20); y1 = R.randint(-40, h + 10)
        return x1, y1, x1 + R.randint(-3, 60), y1 + R.randint(-3, 40)
    x1 = R.randrange(w); y1 = R.randrange(h)
    ww = R.choice((1, 2, 7, 8, 9, 15, 16, 17, 24, R.randint(1, 200), R.randint(1, w)))
    hh = R.choice((1, 1, 2, 3, 8, 9, R.randint(1, 40)))
    if R.random() < .3: x1 &= ~7
    return x1, y1, min(x1 + ww - 1, w + 5), min(y1 + hh - 1, h + 5)

def check(what, x, y, k0, regs, detail):
    global bad
    runs[what] = runs.get(what, 0) + 1
    c = costs.setdefault(what, [0, 0, -9999]); c[0] += x["cost"]; c[1] += y["cost"]; c[2] = max(c[2], y["cost"] - x["cost"])
    d = [r for r in regs if x[r] != y[r]]
    if not x["ok"]: d.append("BASE did not return")
    for s, n in ((GEO[g][8] * 16, 0x10000), (BUF * 16, 0x10000)):
        if P.b.rb(s, n) != P.n.rb(s, n):
            p, q = P.b.rb(s, n), P.n.rb(s, n)
            d.append("mem %X: %d bytes, first %04X" % (s, sum(i != j for i, j in zip(p, q)), next(i for i in range(n) if p[i] != q[i])))
    if d:
        bad += 1
        if bad <= 6: print("  DIFF", what, g, detail, d)
        P.each(lambda k: k.uc.mem_write(GEO[g][8] * 16, noise)); P.each(lambda k: k.uc.mem_write(BUF * 16, srcs))

ALL = ("ax", "bx", "cx", "dx", "si", "di", "bp") + KEEP + ("df",)
for g in GEO:
    noise = R.randbytes(0x10000); srcs = R.randbytes(0x10000)
    P.each(lambda k: (geo(k, g), k.uc.mem_write(GEO[g][8] * 16, noise), k.uc.mem_write(BUF * 16, srcs)))
    w, h = GEO[g][:2]
    for i in range(N):
        geo.tab = R.random() > .1
        P.each(lambda k: k.sw("vid_rowmax", min(h, 480) if geo.tab else 0))
        x1, y1, x2, y2 = rect(w, h); R16 = lambda v: v & 0xFFFF
        col = R.randrange(16); tab = bytes(R.choice((0, 1, 255)) for _ in range(16)) if R.random() < .3 else None
        def setc(k):
            k.sb("gfx_color", col)
            if tab: k.uc.mem_write(k.lin("gfx_inktab"), tab)
            # what the last call left: nothing may depend on it
            for n in ("sw_mode", "sw_altm", "sw_pat"): k.sb(n, junk)
        junk = R.randrange(256)
        for nm in ("sw_fill", "sw_fill_gray", "sw_xor_fill"):
            P.each(setc)
            x, y = P.call(nm, ax=R16(x1), bx=R16(y1), cx=R16(x2), dx=R16(y2), si=R.randrange(65536), di=7, bp=R.randrange(65536), es=0x1234)
            check(nm, x, y, 0, ALL, (x1, y1, x2, y2, col))
        # the pattern lives where a kernel pattern does: any .text bytes will do
        po = R.randrange(0x200, 0x2000)
        P.each(lambda k: (k.sw("gfx_pat", k.off("gfx_lmtab") + po % 9)))
        x, y = P.call("sw_fill_pat", ax=R16(x1), bx=R16(y1), cx=R16(x2), dx=R16(y2), si=1, di=2, bp=3, es=0x1234)
        check("sw_fill_pat", x, y, 0, ALL, (x1, y1, x2, y2))
        # save / restore
        so = R.randrange(0, 0x1000) & ~1 if R.random() < .5 else R.randrange(0x1000)
        x1c, x2c = max(0, x1), min(w - 1, x2)
        P.each(lambda k: [k.sw(n, 0) for n in ("gfx_sub_st", "gfx_sub_rs", "gfx_sub_ps")])
        if (x2 - x1) // 8 * (abs(y2 - y1) + 1) < 0xC000:
            x, y = P.call("sw_save", ax=R16(x1), bx=R16(y1), cx=R16(x2), dx=R16(y2), si=0x77, di=so, bp=9, es=BUF)
            check("sw_save", x, y, 0, ALL, (x1, y1, x2, y2, so))
            sub = [R.randrange(40), R.randrange(20), R.randrange(100)] if R.random() < .5 else [0, 0, 0]
            P.each(lambda k: [k.sw(n, v) for n, v in zip(("gfx_sub_st", "gfx_sub_rs", "gfx_sub_ps"), sub)])
            x, y = P.call("sw_restore", ax=R16(x1 ^ R.choice((0, 0, 8))), bx=R16(y1), cx=R16(x2), dx=R16(y2), si=so, di=0x55, bp=9, es=BUF)
            check("sw_restore", x, y, 0, ALL, (x1, y1, x2, y2, so, sub))
            if [P.b.gw(n) for n in ("gfx_sub_st", "gfx_sub_rs", "gfx_sub_ps")] != [P.n.gw(n) for n in ("gfx_sub_st", "gfx_sub_rs", "gfx_sub_ps")]:
                bad += 1; print("  DIFF sub cells")
        # spans
        if arm != "small":
            n = R.randint(0, 20); rec = b""
            for _ in range(n):
                sx1, _, sx2, _ = rect(w, h); rec += struct.pack("<HH", R16(sx1), R16(sx2))
            P.each(lambda k: k.uc.mem_write(BUF * 16 + 0x8000, rec + bytes(4)))
            P.each(setc); P.each(lambda k: k.sb("wm_clip_on", 0) if k.has("wm_clip_on") else None)
            x, y = P.call("gfx_spans", ax=R16(y1), cx=n, si=0x8000, es=BUF)
            check("gfx_spans", x, y, 0, ALL + ("cf",), (y1, n, rec.hex()))
        # the blit: gfx_blit4 AX=x BX=y CX=w DX=h ES:SI, BP = stride
        bw = R.choice((1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 18, 19, R.randint(1, 120), R.randint(1, w)))
        bx = R.randint(0, w - bw); by = R.randint(-2, h - 1); bh = R.choice((1, 2, 5))
        if R.random() < .06: bx = R.randint(-9, w)
        if not P.b.gb("gfx_pairbuilt") or tab:      # its own line: once a boot
            P.each(lambda k: k.sb("gfx_pairbuilt", 0))
            x, y = P.call("sw_pairbuild"); check("sw_pairbuild", x, y, 0, ALL, tab)
        x, y = P.call("gfx_blit4", ax=R16(bx), bx=R16(by), cx=bw, dx=bh, si=R.randrange(0x4000), bp=(bw + 1) // 2, es=BUF)
        check("gfx_blit4", x, y, 0, ALL + ("cf",), (bx, by, bw, bh))
        if P.b.rb(P.b.lin("gfx_pairtab0"), 512) != P.n.rb(P.n.lin("gfx_pairtab0"), 512): bad += 1; print("  DIFF pair tables")
print(arm, "seed", seed, "geometries", list(GEO), runs)
if P.b.meter:
    for w_, (c, d, m) in costs.items(): print("   %-14s %9d -> %9d  %+.1f clocks a call (%+.2f%%), the worst single call %+d" % (w_, c // runs[w_], d // runs[w_], (d - c) / runs[w_], 100 * (d - c) / c, m))
print("FAIL %d" % bad if bad else "ok"); sys.exit(bool(bad))
