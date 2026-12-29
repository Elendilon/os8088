#!/usr/bin/env python3
"""Record traces of osim.py for osim.js to reproduce (../../esc/etrace.py is the pattern).

    python3 docs/plans/floppy-flipper/surf/model/otrace.py            # writes eightways-otrace.json in the machine's temporary
                                                                      # directory ($TMPDIR; it is 50MB and nobody's to keep)
    node docs/plans/floppy-flipper/surf/model/otrace.js               # replays it in osim.js; exit 1 at the first difference
    python3 docs/plans/floppy-flipper/surf/model/otrace.py --find     # after a wall has moved: seeds that cross every event

60,000 steps at 140 a second and 40,000 each at 120 and at 100: scripted games one after another, a new one begun when one is over, its seed the
step it begins on. Every step's whole snapshot and its events are compared. The recorder REFUSES traces that do not BETWEEN THEM cross every event
there is, every state, every hold, every way the ball is carried, the five letters, the three ways a ball is lost and the three it is saved,
the thief in each of its moods, and each of the things in WAYS below.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ochecks  # noqa: E402  (it puts ../../sim on the path)
import osim  # noqa: E402
import ffsim  # noqa: E402

PATH = os.path.join(tempfile.gettempdir(), "eightways-otrace.json")
RUNS = ((60000, 140, 5), (40000, 120, 3), (40000, 100, 14))           # steps, rate, seed
WAYS = ["a wave in both slots", "a ball pinched", "a fin that let it by"]


def record(steps, rate, seed, keep=True):
    S = ochecks.new_sim(rate, seed)
    A = ochecks.Auto(S, seed, .15, True)
    keys, snaps, events, met = [], [], [], set()
    begun = [(0, seed)]
    for n in range(steps):
        if S.state == osim.ST_OVER:
            S.reset(n)
            begun.append((n, n))
            A = ochecks.Auto(S, seed + n, .15 if len(begun) % 3 else .4, len(begun) & 1 == 1)
        k = A.keys()
        if n % 1777 < 9:                                  # and now and then a key for no reason: Space over nothing, both at once
            k |= (osim.K_PLUNGE, 3, osim.K_LEFT)[(n // 1777) % 3]
        rv, side = S.reverts, S.fside[:]
        S.step(k)
        met |= {("event", e >> 8) for e in S.ev}
        for e in S.ev:
            if osim.EV_NAMES[e >> 8] in ("LETTER", "LOST", "SAVED", "SCOOP", "FED", "FIN", "FLIP", "TOSS", "PUSH", "BOOM", "RIDE", "WAVE"):
                met.add((osim.EV_NAMES[e >> 8], e & 255))
        met.add(("state", S.state))
        if S.state == osim.ST_HOLD:
            met.add(("hold", S.hold))
        if S.state == osim.ST_CARRY:
            met.add(("path", S.path))
        met.add(("thief", S.th))
        met.add(("clip", S.clip))
        met.add(("side", S.side))
        if S.waves[0] and S.waves[1]:
            met.add(WAYS[0])
        if S.reverts != rv:
            met.add(WAYS[1])
        if any(S.fside[i] == -S.FL[i]["dir"] for i in range(2, 8)):
            met.add(WAYS[2])
        if keep:
            keys.append(k)
            snaps.extend(S.snapshot())
            events.append(list(S.ev))
    return S, keys, snaps, events, met, begun


def wanted():
    w = {("event", c) for c in osim.EV_NAMES} | {("state", s) for s in (0, 1, 2, 4, 5)} | {("path", p) for p in range(9)}
    w |= {("hold", h) for h in range(1, 12) if h not in (osim.H_FLAT, osim.H_GAMEOVER)} | {("clip", h) for h in range(11)}
    w |= {("LETTER", n) for n in range(5)} | {("LOST", n) for n in range(3)} | {("SAVED", n) for n in range(3)} | {("SCOOP", n) for n in range(2)}
    w |= {("FED", n) for n in range(4)} | {("FIN", n) for n in range(6)} | {("FLIP", n) for n in range(8)} | {("side", 1), ("side", -1)}
    w |= {(e, n) for e in ("TOSS", "PUSH", "BOOM", "RIDE", "WAVE") for n in (0, 1)} | {("thief", n) for n in range(4)} | set(WAYS)
    if not osim.THIEVES:                                  # (no gull goes: nothing of the thief's, nor of the extra ball that three of them are)
        w -= {("event", osim.EV[n]) for n in ("STEAL", "AWAY", "CAUGHT", "EXTRA", "BALL")} | {("thief", n) for n in range(1, 4)}
    return w


def missing(met):
    return sorted("%s %s" % (m[0], osim.EV_NAMES[m[1]] if m[0] == "event" else m[1]) if isinstance(m, tuple) else m for m in wanted() - met)


def find(job):
    return job, missing(record(*job, keep=False)[4])


def main():
    if "--find" in sys.argv:
        jobs = [(st, ra, s) for st, ra, _ in RUNS for s in range(1, 81)]
        got = ochecks.spread(find, jobs)
        by = [sorted(((set(m), j[2]) for j, m in got if j[1] == ra), key=lambda v: len(v[0]))[:25] for _, ra, _ in RUNS]
        best = sorted((len(a & b & c), i, j, k, sorted(a & b & c)) for a, i in by[0] for b, j in by[1] for c, k in by[2])[:5]
        for n, i, j, k, m in best:
            print("seeds %d, %d, %d: not crossed: %s" % (i, j, k, ", ".join(m) or "none"))
        return 0
    out = dict(TAB=ffsim.tables(), fields=osim.FIELDS, traces=[])
    seen = set()
    for (steps, rate, seed), (S, keys, snaps, events, met, begun) in zip(RUNS, ochecks.spread(whole, RUNS)):
        seen |= met
        assert len(S.snapshot()) == len(osim.FIELDS)
        out["traces"].append(dict(rate=rate, K=S.K, keys=keys, snaps=snaps, events=events, begun=begun))
        print("%d steps at %d a second, %d games: %d events of %d kinds" % (steps, rate, len(begun), sum(map(len, events)), sum(isinstance(m, tuple) and m[0] == "event" for m in met)))
    if missing(seen):
        print("FAILED: the traces must cross everything: not %s; look for seeds with --find" % ", ".join(missing(seen)))
        return 1
    print("between them every one of the %d kinds of event, and all %d things asked for" % (len(osim.EV), len(wanted())))
    with open(PATH, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    return 0


def whole(job):
    r = record(*job)
    r[0].T = None                                         # (the table need not come back with it)
    r[0].MAP0 = r[0].REGS = None
    return r


if __name__ == "__main__":
    sys.exit(main())
