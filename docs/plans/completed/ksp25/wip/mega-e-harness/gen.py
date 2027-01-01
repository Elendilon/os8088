"""Random but VALID pool states for the harness: mx_tab, the LDT's allocator,
the window table and the kernel's words beside them."""
import random, struct
from kh import *
MX_OFF, MX_KB, MX_OWN, MX_FL, MX_SEL, MX_AUX, MX_BLKSZ = 0, 2, 4, 5, 6, 8, 10
FHUGE, FH32, FPURGE, FPIN, FWIN, FH16, FBRIDGE, FDMA = 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80

def istok(o): return o == 0xFF or o < 0x80

class State:
    pass

def gen(rnd, k, ldt_entries=64, pool_kb=None, nblk=None, dense=False, owners=None,
        pin_p=0.12, allow_flags=True, sel_p=0.5, free_ldt_p=0.5):
    c = k.c
    st = State()
    st.pool_kb = pool_kb if pool_kb is not None else rnd.choice([256, 512, 1024, 2048])
    st.flr = rnd.choice([0, 0, 0, 64, 64, rnd.randrange(0, 128)])
    N = c["MX_NBLK"]
    ents = [dict(off=0, kb=0, own=rnd.choice([0xFF, 0xFF, 0]), fl=0, sel=0, aux=0) for _ in range(N)]
    # stale fields in free entries (as mx_kill leaves them)
    for e in ents:
        if rnd.random() < 0.5:
            e["off"] = rnd.randrange(0, st.pool_kb)
            e["aux"] = rnd.randrange(0, 0xFFFF)
            e["fl"] = rnd.choice([0, 0, FHUGE, FPURGE, FWIN, FH16]) if allow_flags else 0
            e["own"] = 0xFF
    n = nblk if nblk is not None else rnd.randrange(0, 14)
    if dense: n = rnd.randrange(N - 6, N + 1)
    # physical layout: random non-overlapping runs
    cuts = sorted(rnd.sample(range(0, st.pool_kb + 1), min(2 * n, st.pool_kb + 1) // 2 * 2))
    runs = [(cuts[i], cuts[i + 1] - cuts[i]) for i in range(0, len(cuts), 2)]
    runs = [r for r in runs if r[1] > 0]
    rnd.shuffle(runs)
    slots = rnd.sample(range(N), len(runs))
    owners = owners or [0, 1, 2, 5, 0x80, 0x81, 0xA0, 0xA1, 0xA5, 0xC0, 0xC1, 0xFE, 0xFE, 0xFD, 0xFF]
    toks = []          # live token ranges
    st.live = []
    ldt_free = list(range(ldt_entries))
    rnd.shuffle(ldt_free)
    ldt = bytearray(ldt_entries * 8)
    F0 = c["MEGA_LDT_FREE0"] * 8
    def desc(i, base, limit, acc=0x92, w6=0):
        struct.pack_into("<HHBBH", ldt, i * 8, limit & 0xFFFF, base & 0xFFFF, (base >> 16) & 0xFF, acc, w6)
    for (off, kb), si in zip(runs, slots):
        e = ents[si]
        e.update(off=off, kb=kb, own=rnd.choice(owners), fl=0, sel=0, aux=0)
        o = e["own"]
        if istok(o):
            # a token: its own place, or a place of its own that overlaps no live token
            tok = off
            if rnd.random() < 0.5:
                tok = rnd.randrange(0, 4 * st.pool_kb)
            tries = 0
            while any(t < tok + kb and tok < t + l for t, l in toks):
                tok = rnd.randrange(0, 60000 - kb); tries += 1
            toks.append((tok, kb))
            e["aux"] = tok
        else:
            if allow_flags and rnd.random() < pin_p: e["fl"] |= FPIN
            if o == 0xFE and allow_flags and rnd.random() < 0.4:
                e["fl"] |= FPURGE; e["aux"] = rnd.choice([0xFB00, 0xFC10, 0xFD22, 0xFE00]) | rnd.randrange(4)
            if o >= 0xA0 and o < 0xE0 and allow_flags and rnd.random() < 0.15:
                e["fl"] |= FDMA | (FPIN if rnd.random() < 0.7 else 0); e["aux"] = rnd.randrange(1, min(kb, 64) + 1)
        base = 0x100000 + off * 1024
        if rnd.random() < sel_p and ldt_free:
            r = rnd.random()
            if allow_flags and r < 0.25 and not istok(o) and not (e["fl"] & FDMA):
                # a huge run: one selector per 64KB (or 32/16)
                step = rnd.choice([64, 64, 32, 16])
                cnt = (kb + step - 1) // step
                # find cnt consecutive free entries
                fr = sorted(ldt_free)
                start = None
                for a in fr:
                    if all((a + j) in ldt_free for j in range(cnt)) and a + cnt <= ldt_entries:
                        start = a; break
                if start is not None:
                    for j in range(cnt):
                        ldt_free.remove(start + j)
                        lim = 0xFFFF if (kb - j * step) >= 64 else (kb - j * step) * 1024 - 1
                        desc(start + j, base + j * step * 1024, lim)
                    e["sel"] = F0 + start * 8 + 4
                    e["fl"] |= FHUGE | {64: 0, 32: FH32, 16: FH16}[step]
            elif r < 0.35 and istok(o) and o != 0xFF:
                # an OSAPI_XMEM_RUN: bit 0 marks it, a window every 32KB
                cnt = (kb + 31) // 32
                fr = sorted(ldt_free)
                start = None
                for a in fr:
                    if all((a + j) in ldt_free for j in range(cnt)) and a + cnt <= ldt_entries:
                        start = a; break
                if start is not None:
                    for j in range(cnt):
                        ldt_free.remove(start + j)
                        desc(start + j, base + j * 32 * 1024, 0xFFFF)
                    e["sel"] = (F0 + start * 8 + 4) | 1
            else:
                i = ldt_free.pop()
                lim = min(kb * 1024, 65536) - 1
                desc(i, base + (rnd.randrange(0, kb) * 1024 if rnd.random() < 0.3 else 0), lim)
                e["sel"] = F0 + i * 8 + 4
        st.live.append(si)
    # other descriptors: SUBs inside blocks, pairs, strangers
    for i in list(ldt_free):
        if rnd.random() < free_ldt_p: continue
        ldt_free.remove(i)
        r = rnd.random()
        if st.live and r < 0.6:
            e = ents[rnd.choice(st.live)]
            b = 0x100000 + e["off"] * 1024 + rnd.randrange(0, e["kb"] * 2) * 512
            lim = rnd.choice([0xFFFF, 0x1FF, 0x3FF, 0x7FFF, rnd.randrange(0, 0xFFFF)])
            desc(i, b, lim, rnd.choice([0x92, 0x93, 0x9A, 0x9B]))
        elif r < 0.8:
            desc(i, rnd.randrange(0, 0x100000), rnd.randrange(0, 0xFFFF), rnd.choice([0x92, 0x9A]))
        else:
            desc(i, 0x100000 + rnd.randrange(0, st.pool_kb * 1024), 0xFFFF, 0x92, rnd.choice([0, 0x10]))
    st.ents, st.ldt, st.ldt_entries = ents, ldt, ldt_entries
    # the window table: some of the present descriptors are somebody's windows
    WT = (c["mega_wtab_end"] - c["mega_wtab"]) // 4
    st.wtab = bytearray(WT * 4)
    present = [i for i in range(ldt_entries) if ldt[i * 8 + 5]]
    for j in range(WT):
        if present and rnd.random() < 0.15:
            i = rnd.choice(present)
            struct.pack_into("<HBB", st.wtab, j * 4, F0 + i * 8 + 4, rnd.choice(owners), rnd.choice([0, 1]))
    st.ustab = bytearray(c["mega_wtab"] - c["mega_ustab"])
    st.dmah = 0
    return st

def tail_bytes(st, k):
    c = k.c
    t = bytearray(c["MEGA_MXT_SIZE"])
    t[c["mx_dmah"]] = st.dmah
    for i, e in enumerate(st.ents):
        struct.pack_into("<HHBBHH", t, c["mx_tab"] + i * MX_BLKSZ, e["off"], e["kb"], e["own"], e["fl"], e["sel"], e["aux"])
    t[c["mega_ustab"]:c["mega_ustab"] + len(st.ustab)] = st.ustab
    t[c["mega_wtab"]:c["mega_wtab"] + len(st.wtab)] = st.wtab
    return bytes(t)

def apply(m, st, extra=None):
    """write a State into a Machine (its own symbol addresses)"""
    k, c = m.k, m.k.c
    assert m.ldte == (c["MEGA_LDT_FREE0"] + st.ldt_entries) * 8
    m.wr(GDT_LIN, m.gdt0[:c["MEGA_LDT_FREE0"] * 8] + bytes(st.ldt))
    m.wr(MXT_LIN, tail_bytes(st, k))
    m.w16("xm_kb", st.pool_kb)
    m.w16("mega_mxflr", st.flr)
    m.w8("mega_cpry", 0)
    m.w8("sch_lock", 0)
    m.w8("sch_rbusy", 0)
    m.w16("spk_seg", 0)
    m.w16("mega_ldte", m.ldte)
    m.w16("mega_ldtl", m.ldte - 8)
    m.w8("mega_on", 1)
    for a in ("mega_xsrc", "mega_xdst"):
        m.w16(a, 0); m.w16(a, 0, 2)
    m.w16("mega_bfpart", 0x5A5A)
    if extra: extra(m)

def snap(m, names=("sch_lock", "mega_cpry", "sch_rbusy", "mega_xsrc", "mega_xdst", "mega_bfpart", "mega_mxflr", "xm_kb")):
    """the comparable outcome: the tail, the tables, and the kernel's words"""
    c = m.k.c
    d = dict(tail=m.rd(MXT_LIN, c["MEGA_MXT_SIZE"]), tbl=m.rd(GDT_LIN, m.ldte))
    for n in names:
        d[n] = m.rd(m.lin(n), 4 if n in ("mega_xsrc", "mega_xdst") else 2 if n in ("mega_bfpart", "mega_mxflr", "xm_kb", "spk_seg") else 1)
    return d

def diff(a, b, what=("tail", "tbl")):
    out = []
    for key in a:
        if a[key] != b[key]:
            if isinstance(a[key], (bytes, bytearray)) and len(a[key]) > 8:
                ix = [i for i in range(len(a[key])) if a[key][i] != b[key][i]]
                out.append("%s differs at %s..." % (key, ", ".join(hex(i) for i in ix[:8])))
            else:
                out.append("%s: %r vs %r" % (key, a[key], b[key]))
    return out
