#!/usr/bin/env python3
"""640K on the VGA: ffk_lampq against what it is a faster way to (FLIPPER-SPEC 118.3).

Suite row flipper-k640-lamps-vga (soak). apps/flipper/ffk640c.inc ffk_lampq makes only the lamps whose own words have
changed; until 118.3 it made all 74 from the state every time. This is that routine as it was,
in Python, line for line, run on the guest's own words each time the guest's has run: the 74
bytes it tells the video module ([ffk_pl + FFPL_Q + 24] on) must be those, every time, and the
24 chips' before them what ffk_chipc says. A replayed game on the TEST engine, as it comes, then
with every card in, then in SCREEN SAVER (what is touched lights and goes out: 104), then held
in attract.

    python3 tests/flipper/ffkq.py [vga] [--images 768] [--break]

--break: the guest's lit bytes are spoiled behind its back once, to see the check go red
(a lamp of [ffk_lit] changed where ffk_lampq keeps what it last saw).
FF_NOBUILD=1: the test tree (build/fftest) is there already.
"""
import argparse
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffe1                # noqa: E402
import ffe2                # noqa: E402
import ffk2                # noqa: E402

A = ffk2.T.A
# ffk640c.inc's own (FFKT_*): what SCREEN SAVER shows of a thing
KT = dict(SIGN=13, LAUNCH=14, PARTS=15, DRIVE=16, SWITCH=17, TURBO=18, SAVE=19, KEY=20, CONE=21, SLOT=22, BAY=27,
          OP=32, FULL=37, NONE=38)
KEEP, LIT = 6, 16
DIM = ([(1, "SIGN", 0), (8, "LAUNCH", 1), (4, "NONE", 1)] + [(1, ("SLOT", i), 1) for i in range(5)]
       + [(3, ("SLOT", i), 0) for i in range(5)] + [(1, ("BAY", i), 0) for i in range(5)] + [(9, "PARTS", 0)]
       + [(1, ("OP", i), 1) for i in range(5)] + [(1, "NONE", 0), (7, "TURBO", 1), (1, "DRIVE", 1), (4, "NONE", 1),
                                                  (1, "FULL", 0), (1, "NONE", 0), (1, "SWITCH", 0), (1, "TURBO", 1),
                                                  (1, "KEY", 1), (1, "SAVE", 0), (3, "CONE", 0)])


class Words:
    """The guest's words ffk_lampq reads, as they stand."""

    def __init__(self, g):
        m, e = g.m, g.eat
        w = lambda n, k=1: struct.unpack("<%dH" % k, m.read(e(n), 2 * k))                # noqa: E731
        b = lambda n, k=1: m.read(e(n), k)                                               # noqa: E731
        self.lit = b("ffk_lit", A["FFKL_N"])
        self.cards = w("ffs_cards", 5)
        self.state, self.path, self.leg, self.legn = w("ffs_state")[0], w("ffs_path")[0], w("ffs_leg")[0], w("ffs_legn")[0]
        self.t, self.rate, self.turbo, self.mode = w("ffk_t")[0], w("ffe_rate")[0], w("ffs_turbo")[0], w("ffs_mode")[0]
        self.kick, self.b4, self.attr, self.show = b("ffs_kickback")[0], b("ffk_b4")[0], b("ffe_attr")[0], b("ffka_on")[0]
        self.sq = w("ffk_sq", max(A["FFKB_SWITCH"], A["FFKB_SPEAKER"]) + 1)
        self.wk = b("ffk_wk", 39)
        q = m.read(e("ffq"), A["FFQ_LOAD_LEGS"] + 3 * A["FFK_LEGSZ"])
        self.legs = lambda at, n: [struct.unpack_from("<H", q, at + i * A["FFK_LEGSZ"])[0] for i in range(n)]   # noqa: E731
        self.q = m.read(e("ffk_pl") + A["FFPL_Q"], 98)
        self.drops = struct.unpack("<I", m.read(e("ffs_drops"), 4))[0]


def along(S, at, n):
    dx = bp = 0
    for i, v in enumerate(S.legs(at, n)):
        dx = (dx + v) & 0xFFFF
        if i < S.leg:
            bp = (bp + v) & 0xFFFF
        elif i == S.leg:
            bp = (bp + v - S.legn) & 0xFFFF
    p = bp * 2048
    return 2047 if (p >> 16) >= dx else p // dx


def chase(ax, n):
    out = []
    for i in range(n):
        d = (ax - (128 + 256 * i)) & 0xFFFF
        if d & 0x8000:
            d = -d & 0xFFFF
        out.append(0 if d >= 384 else (384 - d) // 24)
    return out


def lamps(S):
    """The 74 as ffk_lampq made them before 118.3, and ffk_dim over them."""
    L, lit, n = A, S.lit, lambda v: LIT if v else 0
    some = lambda at, k: [n(v) for v in lit[at:at + k]]                                   # noqa: E731
    q = [n(lit[L["FFKL_SIGN"]])]
    ax = 0xFF00
    if S.state == L["FFST_CARRY"] and S.path == 0:
        ax = along(S, L["FFQ_LAUNCH_LEGS"], 8)
    if S.show:
        ax = (S.t << 4) & 0x0FFF
    q += chase(ax, 8)
    ax = 0xFF00
    if S.state == L["FFST_CARRY"] and S.path:
        ax = along(S, L["FFQ_LOAD_LEGS"], 3) >> 1
    elif S.cards[L["FFKD_DISK"]] >= 2:
        ax = ((S.t // (S.rate >> 3)) % 9) << 8 | 128
    q += chase(ax, 4)
    q += some(L["FFKL_WANT"], 5) + some(L["FFKL_LEVEL"], 15)
    for i in range(5):
        v = S.cards[i] * 5 & 0xFF
        q.append((v >> 1) + 7 if lit[L["FFKL_WANT"] + i] else v)
    q += some(L["FFKL_PARTS"], 14) + some(L["FFKL_EXTRA"], 1) + some(L["FFKL_HEAT"], 7) + some(L["FFKL_DRIVE"], 1)
    q += some(L["FFKL_PROG"], 5) + some(L["FFKL_BOOT"], 1)
    sw = S.sq[L["FFKB_SWITCH"]]
    q.append(n(S.kick | sw & 0xFF | sw >> 8))
    q.append(LIT if S.turbo else 7 if S.cards[L["FFKD_TURBO"]] else 0)
    q.append((S.b4 if S.state in (L["FFST_WAIT"], L["FFST_BUS"]) else 0) * (LIT - 2) + 2 & 0xFF)
    q += some(L["FFKL_SAVE"], 1)
    q += [LIT if S.sq[L["FFKB_SPEAKER"]] else 6 if S.cards[L["FFKD_SOUND"]] else 0] * 3
    assert len(q) == 74
    if S.mode == L["FFKP_SAVER"] and not S.attr:
        at = 0
        for k, what, aim in DIM:
            lvl = S.wk[KT[what] if isinstance(what, str) else KT[what[0]] + what[1]]
            if aim and lvl < KEEP:
                lvl = KEEP
            for i in range(at, at + k):
                q[i] = min(q[i], lvl)
            at += k
    return q


def run(g, inputs, names, title, pre=None, spoil=False):
    """A replayed game; at every return of ffk_lampq the guest's 74 against the model's. -> (runs, wrong)."""
    m = g.m
    m.pause()
    m.write(g.eat("ffe_tn"), b"\0\0")
    m.write(g.eat("ffe_tgo"), b"\2")
    m.bp_exec(); m.advance(cycles=60)
    m.bp_exec(g.eat("..@ffe_t_tbatch")); m.run()
    assert m.wait_stop(60) == "breakpoint"
    if pre:
        pre(g)
    runs = wrong = 0
    first = None
    for i in range(0, len(inputs), ffe2.RUN):
        chunk = inputs[i:i + ffe2.RUN]
        m.pause()
        m.write(g.eat("ffe_tin"), bytes(chunk))
        m.write(g.eat("ffe_tn"), struct.pack("<H", len(chunk)))
        m.write(g.eat("ffe_ti"), b"\0\0")
        m.write(g.eat("ffe_tgo"), b"\3")
        m.bp_exec(g.eat("..@ffk_q_lq1"))
        while True:
            m.run()
            if m.wait_stop(3) != "breakpoint":     # (no lamp turn in 3 s of the guest's: the script is over)
                m.pause()
                assert m.read(g.eat("ffe_tgo"), 1)[0] == 4, "the replay stopped"
                break
            if m.read(g.eat("ffe_tgo"), 1)[0] == 4:  # (held: the lamps go on being looked at, the script is over)
                break
            st = m.status()
            if m.lin(st["cs"], st["ip"]) != g.eat("..@ffk_q_lq1"):
                continue                             # (the stop the script was begun from, seen again)
            S = Words(g)
            want, got = lamps(S), list(S.q[24:])
            runs += 1
            if want != got:
                wrong += 1
                if first is None:
                    first = (runs, [(j, got[j], want[j]) for j in range(74) if got[j] != want[j]][:8])
            if spoil and runs == 20:                 # (a lamp's byte another, and what it last saw with it)
                at = A["FFKL_PARTS"] + 3
                v = bytes([S.lit[at] ^ 1])
                m.write(g.eat("ffk_lit") + at, v)
                m.write(g.eat("ffk_litp") + at, v)
    m.bp_exec()
    print("     %-34s ffk_lampq ran %4d times; its 74 lamps not what all of them made anew are: %d%s"
          % (title, runs, wrong, "" if first is None else "  (first at run %d: lamp, has, wants %s)" % first))
    return runs, wrong


def cards(turbo=0, mode=0):
    def f(g):
        m = g.m
        m.write(g.eat("ffs_cards"), struct.pack("<5H", 3, 3, 3, 3, 3))
        m.write(g.eat("ffs_turbo"), struct.pack("<H", turbo))
        if mode:
            m.write(g.eat("ffs_mode"), struct.pack("<H", mode))
            m.write(g.eat("ffs_mode_t"), struct.pack("<H", 30000))
        m.write(g.eat("ffp_tleft"), struct.pack("<2H", 1, 1))       # (the play clocks are owed: the next step is due)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga"])       # (the suite names the card: a lamp is a colour on the VGA alone)
    ap.add_argument("--images", type=int, default=768)
    ap.add_argument("--break", dest="spoil", action="store_true")
    a = ap.parse_args()
    if a.cards != ["vga"]:
        sys.exit("ffkq.py: the VGA alone has lamps that are colours")
    ffk2.build()
    ok = True
    with ffk2.boot("vga") as ui:
        g = ffk2.Game(ui, "vga")
        g.start()
        ffk2.normals(g)
        out = subprocess.run([sys.executable, "-c", ffk2.RECORD2, str(ffk2.KDIR), str(ffk2.RATE["vga"]), str(a.images), "4"],
                             check=True, capture_output=True, text=True).stdout
        inputs, _ = json.loads(out)
        names = None
        for title, pre in (("a replayed game", None), ("...with every card in", cards()),
                           ("...and Turbo", cards(1)), ("...in SCREEN SAVER", cards(0, A["FFKP_SAVER"]))):
            n, bad = run(g, inputs, names, title, pre, a.spoil and pre is None)
            ok = ok and n > 20 and (bad > 0 if a.spoil and pre is None else bad == 0)
        g.m.write(g.eat("ffe_tgo"), b"\0")
        g.m.run()
    print("==== ffkq: %s" % (("the spoiled lamp was seen" if a.spoil else "ffk_lampq makes what it made") if ok else "FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
