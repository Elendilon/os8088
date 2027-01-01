"""xmem.inc's cells and clip.inc: base against tip under unicorn."""
import sys, random, struct
from kh import K
arm = sys.argv[1] if len(sys.argv) > 1 else "big"
seed = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
BREAK = "--break" in sys.argv
A = K("/home/user/ksp25/scratch/mem/base-" + arm)
B = K("/home/user/ksp25/scratch/mem/tip-" + arm)
fake = open("/home/user/ksp25/scratch/mem/fakedrv.bin", "rb").read()
n = len(fake)
ptab = struct.unpack("<6H4H", fake[n-20:])
P = ptab[:6]; LOG, BLK, SCRIPT, TAB = ptab[6:]
DSEG = 0x9400            # the fake image's segment
CSEG = 0x9800            # a caller's segment
random.seed(seed)
big = A.has("xm_svc")

def setup(k, store, script, sndinst, cur):
    k.reset()
    k.sw("mem_base", 0x2000); k.sw("mem_top", 0x9000)
    if big:
        k.uc.mem_write(DSEG*16, fake)
        k.uc.mem_write(DSEG*16 + SCRIPT, script)
        if store:
            k.sw("xm_kb", 1024)
            if k.has("xm_row"):
                k.sw("xm_row", DSEG, k.equ["DRVR_SEG"])
            for i in range(6):
                k.sw("xm_svc", P[i], 2*i)
    k.sw("snd_inst", sndinst)
    k.sb("sch_cur", cur)

def run(k, name, regs, fl):
    r = k.call(name, flags=fl, **regs)
    log = k.rb(DSEG*16 + LOG, 16); blk = k.rb(DSEG*16 + BLK, 12); which = k.rb(DSEG*16 + SCRIPT + 9)[0]
    return r, log, blk, which

tot = 0
names = ["xm_caps", "xm_alloc", "xm_free", "xm_copy", "xm_release_rec"]
if A.has("osapi_xmem_walk"): names.append("osapi_xmem_walk")
for trial in range(1500):
    store = big and A.has("xm_row") and random.random() < 0.7
    script = struct.pack("<4HBB", random.getrandbits(16), random.getrandbits(16), random.getrandbits(16), random.getrandbits(16), random.getrandbits(1), 0)
    sndinst = random.choice([0xFFFF, 0x00FF, 0x0003, 0x0105, 0x0007, random.getrandbits(16)])
    cur = random.choice([0, 0, 1, 2])
    name = random.choice(names)
    regs = {r: random.getrandbits(16) for r in ("ax", "bx", "cx", "dx", "si", "di", "bp")}
    if name == "xm_copy":
        regs["di"] = random.choice([0, 1, 0, 1, 2, 0x100, random.getrandbits(16)])
        regs["cx"] &= 0xFFFE
    es = CSEG
    fl = random.choice([0x0202, 0x0203, 0x0002, 0x0246])
    res = []
    for k in (A, B):
        setup(k, store, script, sndinst, cur)
        rg = dict(regs); rg["es"] = es
        if name == "xm_release_rec":
            rg["di"] = k.off("inst_tab") + random.Random(trial).randrange(k.equ["INST_MAX"]) * k.equ["I_RECSZ"]
        if BREAK and k is B and name == "xm_copy":      # the tip's block loses its direction byte
            a0 = k.lin("xm_copy"); code = k.rb(a0, 96); i = code.index(b"\x88\xF4")   # mov ah, dh
            k.uc.mem_write(a0 + i, b"\x30\xE4")                                        # xor ah, ah
        r, log, blk, which = run(k, name, rg, fl)
        out = dict(ok=r["ok"], spd=r["spd"], cf=r["cf"], which=which, ds=r["ds"], es=r["es"])
        keep = {"xm_caps": "si di bp", "xm_alloc": "bx cx si di bp", "xm_free": "ax bx cx dx si di bp",
                "xm_copy": "bx cx dx si di bp", "xm_release_rec": "ax bx cx dx si bp", "osapi_xmem_walk": "bx cx dx si di bp"}[name]
        outs = {"xm_caps": "ax bx cx dx", "xm_alloc": "ax dx", "xm_free": "", "xm_copy": "ax", "xm_release_rec": "", "osapi_xmem_walk": "ax"}[name]
        for x in keep.split():
            want = rg[x]
            if r[x] != want:
                out["LOST_" + x] = (hex(want), hex(r[x]))
        if name == "xm_caps" and (r["bx"] >> 8) != (rg["bx"] >> 8): out["LOST_bh"] = 1
        for x in outs.split():
            out[x] = r[x] if x != "bx" else r[x] & 0xFF
        if which:
            ax, bx, cx, dx, si, di, ds_, es_ = struct.unpack("<8H", log)
            if which in (2, 3):  out["in"] = (ax, bx & 0xFF, dx, ds_, es_)          # DX:AX, BL = owner
            elif which == 4:     out["in"] = (blk, ds_, es_, si - k.off("xm_cblk"))  # the block alone
            elif which == 5:     out["in"] = (ax & 0xFF, ds_, es_)                  # AL = the slot
            elif which == 6:     out["in"] = (cx, dx, di, ds_, es_)
            else:                out["in"] = (ds_, es_)
        out["nest"] = (k.gw("wm_pkgd") if k.has("wm_pkgd") else 0, k.gb("sch_lock"))
        res.append(out)
    tot += 1
    if res[0] != res[1] or not res[0]["ok"] or any(x.startswith("LOST") for x in res[1]):
        print("MISMATCH trial", trial, name, "store", store, {k_: hex(v) for k_, v in regs.items()})
        print("  base", res[0]); print("  tip ", res[1]); sys.exit(1)
print("xmem: %d calls identical on kern_%s" % (tot, arm))
