#!/usr/bin/env python3
"""bzprof: where BONANZA's frame goes on a REAL course, on MartyPC's 4.77 MHz 8088.

Run it FROM THE ROOT OF THE TREE YOU WANT MEASURED (it imports that tree's tests/ and tools/):

    cd <tree> && python3 /tmp/claude-0/-home-user-os8088/90e4baf2-b0a6-5001-b750-b295ec9481ca/scratchpad/bzprof.py \
        --card cga --course keep [--course mill ...] [--sound on|off] [--sym NAME[+OFF] ...] [--noseq] \
        [--json OUT.json] [--tag LABEL]

It builds (or reuses) that tree's BZDEV=1 private build (bonanza_ring.dev()), boots it, loads each course's
shipped ROUTE DEMO (V with bz_vk poked) and replays it through R - a PLAY's cost, the instrument of
docs/reports/BONANZA-COURSE-PERF-2026-11-28.md - under LOGGED breakpoints (they cost the guest no cycle).

Printed per course:
  * the report's line: on time %, fps, late frames, longest late run, busy mean / p95 / max, steps a second
  * the PARTS (bonanza_perf's marks), mean over all frames and over the LATE frames
  * a SEQUENTIAL attribution: the clocks between one logged hit and the next go to the EARLIER symbol
    (the main loop is a straight line of calls, so this is each callee's own time plus the glue after it);
    mean a frame, mean a LATE frame, calls a frame, clocks a call.  A mark closes the symbol before it.
    --sym adds symbols to that list (anything hit INSIDE a listed routine SPLITS that routine's time:
    the routine keeps the clocks up to the inner hit and the inner symbol takes the rest up to the next hit),
    which is how you look inside your own routine: add its inner labels (NAME or NAME+OFFSET, .local labels by
    their full name as the listing has them).
  * --json: every frame's record (period, busy, parts, seq clocks by symbol, steps) for your own analysis

Cycle counts are emulated: host load cannot move them, and two runs of one build over one demo agree unless
the run's phase against the retrace differs (the WAIT part absorbs that; busy parts repeat closely).
LATE is a frame held past 1.5 targets (target: one refresh on the CGA and the Hercules, two on the VGA).
"""
import argparse
import json
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import bonanza_ring as R        # noqa: E402
import bonanza_perf as P        # noqa: E402
import os88marty as M           # noqa: E402
import os88ui                   # noqa: E402

SEQ = ["bz_exitchk", "bz_input", "bz_step", "bz_fstep", "bzs_frame", "bz_foot", "bz_fdis", "bz_props", "bz_camera",
       "bz_lfull", "bz_pfull", "bz_mkboxes", "bz_boxc", "bz_occ", "bz_pover", "bz_rows", "bz_vcol", "bz_wheel",
       "bz_early", "bz_r0pend", "bz_vstart", "bz_vr", "bz_flip", "bz_csplit", "bz_col", "bz_wbox", "bz_tcmid",
       "bz_lead"]
MARKS = ["bz_t0", "bz_ts", "bz_tr", "bz_tw", "bz_tv", "bz_tf", "bz_tb", "bz_tc", "bz_presented"]


def sym_addr(g, s):
    if "+" in s:
        n, off = s.rsplit("+", 1)
        return g.a(n) + int(off, 0)
    return g.a(s)


def trace(g, extra, noseq, cap_frames=P.DEMO_CAP):
    """R of the held demo under logged breakpoints -> (hits, a {name: addr}, seqnames {addr: name}, refresh, steps/s)"""
    m = g.m
    a = P.addrs(g)                              # the marks, the writers, the sound, the occluders, the props
    seq = {}
    for s in ([] if noseq else SEQ) + list(extra):
        base = s.split("+")[0]
        if base not in g.sym:
            print("  (no symbol %s in this build: skipped)" % s)
            continue
        seq[sym_addr(g, s) & 0xFFFFF] = s
    for n in MARKS:
        if n in g.sym:
            a[n] = g.a(n)
    logged = sorted(set(list(a.values()) + list(seq.keys())))
    with M.bp_trace(m, *logged, log=logged, cap=cap_frames * 160 + 40000) as tr:
        g.key("KeyR")
        M.until(m, lambda _: g.b("bz_fs") == 1, "the replay starts", guest=60)
        m.pause()
        c0, f0, s0 = m.status()["cycles"], m.cards()[0]["frames"], g.d("bz_nstep")
        m.run()
        M.until(m, lambda _: g.b("bz_fs") == 0, "the replay's frames", guest=120 * cap_frames // P.BENCH)
        m.pause()
        c1, f1, s1 = m.status()["cycles"], m.cards()[0]["frames"], g.d("bz_nstep")
        hits = tr.hits
        assert not tr.overflowed, "the trace overflowed its cap"
        m.run()
    return hits, a, seq, (c1 - c0) / float(f1 - f0), (s1 - s0) * 4772727.0 / (c1 - c0)


def seq_frames(hits, a, seq):
    """per frame: {symbol or 'glue:<mark>': clocks}, calls {symbol: n}"""
    marks = {v & 0xFFFFF: k for k, v in a.items() if k in MARKS}
    pres = a["bz_presented"] & 0xFFFFF
    out, cur, calls = [], {}, {}
    who, t = None, None
    for h in hits:
        ad, c = h["addr"] & 0xFFFFF, h["cycles"]
        if ad in seq:
            n = seq[ad]
        elif ad in marks:
            n = "glue:" + marks[ad]
        else:
            continue
        if who is not None:
            cur[who] = cur.get(who, 0) + c - t
        who, t = n, c
        if ad in seq:
            calls[n] = calls.get(n, 0) + 1
        if ad == pres:
            out.append((cur, calls))
            cur, calls = {}, {}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", choices=("cga", "herc", "vga"), default="cga")
    ap.add_argument("--course", action="append", required=True)
    ap.add_argument("--sound", choices=("on", "off"), default="on")
    ap.add_argument("--sym", action="append", default=[])
    ap.add_argument("--noseq", action="store_true", help="only the --sym symbols in the sequential attribution")
    ap.add_argument("--json")
    ap.add_argument("--tag", default="")
    ap.add_argument("--top", type=int, default=40)
    x = ap.parse_args()
    R.dev()
    sym = R.symbols()
    names = R.crs_all()
    tmul = 2 if x.card == "vga" else 1
    dump = {}
    with os88ui.boot(R.at("build/os8088-360.img"), apps=R.at("build/bonanza360.img"),
                     machine=R.MACHINE[x.card]) as ui:
        ui.open_drive("B")
        ui.open("BONANZA.O88")
        g = R.Bz(ui, x.card, sym)
        ui.settle()
        for crs in x.course:
            kd = names[crs.lower()]
            P.load_demo(g, kd)
            P.set_snd(g, x.sound == "on")
            hits, a, seq, refresh, sps = trace(g, x.sym, x.noseq)
            fr = P.frames_of(hits, a)
            sf = seq_frames(hits, a, seq)
            assert len(sf) == len(fr), "frame split mismatch %d %d" % (len(sf), len(fr))
            target = refresh * tmul
            rows = [(r, s) for r, s in zip(fr, sf) if not r["full"] and "busy" in r and r["period"] is not None]
            late = [(r, s) for r, s in rows if r["period"] > 1.5 * target]
            n = len(rows)
            longest = run = 0
            for r, _ in rows:
                run = run + 1 if r["period"] > 1.5 * target else 0
                longest = max(longest, run)
            bs = P.stats([r["busy"] for r, _ in rows])
            tot = sum(r["period"] for r, _ in rows)
            print("\n=== %s %s %s (sound %s): %d frames, on time %.1f%%, %.1f fps (target %.1f), late %d, longest run "
                  "%d, busy mean %.0f p95 %d max %d, %.1f steps/s"
                  % (x.tag, crs.upper(), x.card.upper(), x.sound, n, 100.0 * (n - len(late)) / max(1, n),
                     4772727.0 * n / max(1, tot), 4772727.0 / target, len(late), longest, bs["mean"], bs["p95"],
                     bs["max"], sps), flush=True)
            print("  budget (one target) %.0f clk; steps a frame: %s; late frames' steps: %s" % (
                target,
                ", ".join("%d:%d" % (k, sum(1 for r, _ in rows if r["steps"] == k)) for k in range(0, 5)),
                ", ".join("%d:%d" % (k, sum(1 for r, _ in late if r["steps"] == k)) for k in range(0, 5))))
            print("  PARTS (clk a frame)        all frames   late frames")
            for pn in P.PARTS:
                av = sum(r["parts"][pn] for r, _ in rows) / float(max(1, n))
                lv = sum(r["parts"][pn] for r, _ in late) / float(max(1, len(late)))
                print("    %-22s %10.0f %12.0f" % (pn, av, lv))
            keys = {}
            for _, (cur, _c) in rows:
                for k, v in cur.items():
                    keys[k] = keys.get(k, 0) + v
            print("  SEQUENTIAL (clk)           a frame   a LATE frame   calls/frame   clk a call   (busy share)")
            busy_keys = sum(keys.values())
            for k in sorted(keys, key=lambda k: -keys[k])[:x.top]:
                av = keys[k] / float(max(1, n))
                lv = sum(s[0].get(k, 0) for _, s in late) / float(max(1, len(late)))
                nc = sum(s[1].get(k, 0) for _, s in rows)
                print("    %-24s %9.0f %12.0f %12.2f %12s %10.1f%%" % (
                    k, av, lv, nc / float(max(1, n)), "%.0f" % (keys[k] / float(nc)) if nc else "-",
                    100.0 * keys[k] / max(1, busy_keys)))
            dump[crs] = {"refresh": refresh, "target": target, "sps": sps,
                         "frames": [{"period": r["period"], "busy": r["busy"], "steps": r["steps"], "rows": r["rows"],
                                     "boxes": r["boxes"], "column": r["column"], "parts": r["parts"],
                                     "seq": s[0], "calls": s[1]} for r, s in rows]}
    if x.json:
        with open(x.json, "w") as f:
            json.dump(dump, f)
        print("\nwrote %s" % x.json)


if __name__ == "__main__":
    main()
