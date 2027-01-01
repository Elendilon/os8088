from common import *
from gen import *
kb, kt = kerns()
mb, mt = Machine(kb), Machine(kt)
rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
stats = dict(chk_ok=0, chk_no=0, sel_ok=0, sel_reaim=0, sel_new=0, sel_1=0, sel_2=0)
for it in range(N):
    st = gen(rnd, kb, nblk=rnd.randrange(0, 20))
    ents = st.ents
    # an address: mostly inside a live block's NAME
    if st.live and rnd.random() < 0.85:
        e = ents[rnd.choice(st.live)]
        key = e["aux"] if istok(e["own"]) else e["off"]
        addr = 0x100000 + key * 1024 + rnd.randrange(-2048, e["kb"] * 1024 + 2048)
        bl = e["own"] if rnd.random() < 0.9 else rnd.choice([0, 1, 0x80, 0xFF, 0xFE])
        ln = rnd.choice([0, 2, 1024, 4096, 0x8000, 0xFFFF, rnd.randrange(0, 0x10000), e["kb"] * 1024 & 0xFFFF])
    else:
        addr = rnd.randrange(0, 0x1400000)
        bl = rnd.choice([0, 1, 0x80, 0xA0, 0xFF, 0xFE])
        ln = rnd.randrange(0, 0x10000)
    addr &= 0xFFFFFFFF
    ax, dx = addr & 0xFFFF, (addr >> 16) & 0xFFFF
    # ---- mega_xmself, every length (0 = 64KB) -------------------------------
    outs = []
    for m in (mb, mt):
        apply(m, st)
        r = m.call("mega_xmself", dict(ax=ax, dx=dx, cx=ln, bx=0x7700 | bl, si=0x1111, di=0x2222, es=0x10), far=True)
        outs.append((r, snap(m)))
    (ra, sa), (rb, sb) = outs
    d = diff(sa, sb)
    if d or any(ra[x] != rb[x] for x in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es", "sp")) or cf(ra) != cf(rb):
        print("mega_xmself DIFF it", it, hex(addr), hex(ln), hex(bl), d, ra, rb); sys.exit(1)
    assert ra["bx"] == 0x7700 | bl and ra["cx"] == ln and ra["dx"] == dx and ra["si"] == 0x1111 and ra["di"] == 0x2222
    if cf(ra): stats["sel_%d" % ra["ax"]] += 1
    else:
        stats["sel_ok"] += 1
    # ---- mx_chk in mx_copy's domain (even, 2..32768): DI is the tip's to spend
    ln2 = rnd.choice([2, 4, 1024, 0x8000, rnd.randrange(2, 0x8001) & ~1])
    outs = []
    for m in (mb, mt):
        apply(m, st)
        r = m.call("mx_chk", dict(ax=ax, dx=dx, cx=ln2, bx=0x7700 | bl, si=0x1111, di=0x2222, es=0x10))
        outs.append((r, snap(m)))
    (ra, sa), (rb, sb) = outs
    d = diff(sa, sb)
    if d or any(ra[x] != rb[x] for x in ("ax", "bx", "cx", "dx", "si", "bp", "ds", "es", "sp")) or cf(ra) != cf(rb):
        print("mx_chk DIFF it", it, hex(addr), hex(ln2), hex(bl), d, ra, rb); sys.exit(1)
    if cf(ra):
        stats["chk_no"] += 1
    else:
        stats["chk_ok"] += 1
        # the tip's DI is the entry
        assert rb["di"] in [kt.c["mx_tab"] + i * 10 for i in st.live], rb
print("mega_xmself and mx_chk: %d states identical" % N, stats)
