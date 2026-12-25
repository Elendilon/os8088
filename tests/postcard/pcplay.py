#!/usr/bin/env python3
"""POSTCARDS on MartyPC's XT with a VGA (docs/POSTCARD-SPEC.md 10): is every card's glass what the host says it must be, is the page turned
without a gap, does the disk stay still under a song, and is the desktop back after Esc?

    python3 tests/postcard/pcplay.py [--build DIR] [--image IMG] [--docs DIR] [--from N] [--cards K] [--secs S] [--load S] [--machine M]

tests/postcard/pclib.py has the host's picture of a state, pcjudge.py the Judge (each
frame the card finished against it, PIXEL FOR PIXEL). From the card --from (its key pressed), K cards one after another: each judged for S seconds
while the next is being made beside it and S after, then turned by N. Of the turns: how long from the last light to the next, and
that every read of the disk lies in a silence.

`--break pose` or `colour` makes the host expect a wrong one, and the row must go red. Suite rows postcard-* (soak).
"""
import argparse
import struct
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "postcard"))
import pclib               # noqa: E402
import pcjudge             # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

HZ = M.GUEST_HZ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--docs", default=str(ROOT / "apps/postcard/art/out"))
    ap.add_argument("--from", dest="first", type=int, default=0)
    ap.add_argument("--cards", type=int, default=1)
    ap.add_argument("--secs", type=float, default=4)
    ap.add_argument("--load", type=float, default=4)
    ap.add_argument("--machine", default=pclib.MACHINE, help="os8088_xt_vga_sb has an AdLib")
    ap.add_argument("--out", default="/tmp")
    ap.add_argument("--break", dest="broken", choices=["pose", "colour"])
    a = ap.parse_args()
    pcjudge.OUT = Path(a.out)
    build, ok, t = Path(a.build), True, time.time()

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say), flush=True)
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(build / "card360.img"), machine=a.machine, saver=True) as ui:
        sh = pclib.Show(ui, build)
        m = sh.m
        sh.open()
        had, free0 = pcjudge.claims(m)
        mine0 = [c for c in had if c[2] == sh.seg]
        ev = {"..@fi_t_read0": "read", "..@fi_t_read1": "done", "..@fi_t_over_song": "over", "fi_playsong": "song", "..@fi_t_shown": "shown", "..@fi_t_ready": "ready", "..@fi_t_made": "made", "..@fi_t_turn": "turn", "..@fi_t_fall": "fall", "..@fi_t_over": "end",
              "pc_hush": "over"}
        marks = {sh.at(k): v for k, v in ev.items()}
        H = []

        def on(until, limit=150, key=None):
            """The show goes on, its events written down, until the condition; -> the events."""
            m.bp_exec()
            with M.bp_trace(m, *marks, log=list(marks), cap=100000) as tr:
                c = m.status()["cycles"]
                if key:
                    m.run()
                    m.key(key)
                while (m.status()["cycles"] - c) / HZ < limit:
                    m.advance(frames=12)
                    if until():
                        break
                else:
                    raise AssertionError("it did not come in %d s: error %d" % (limit, sh.byte("fi_err")))
            m.pause()
            got = [(marks[h["addr"]], (h["cycles"] - sh.t0) / HZ) for h in tr.hits]
            assert not any(n == "end" for n, _ in got), "the show is over: error %d" % sh.byte("fi_err")
            H.extend(got)
            return got

        def lit():
            return sh.byte("fi_play") and sh.byte("fi_fade") == 16 and not sh.byte("fi_owed")
        on(lit)
        T = {n: c for n, c in reversed(H)}
        print("  from the double click: the first picture after %.1f s, the music after %.1f" % (T["shown"], T["song"] if "song" in T else H[-1][1]))
        if M.vga_relatch(m):                    # (the emulator showed 400 lines of the 480: its fault, os88marty.py says why)
            m.advance(frames=3)
        names = [bytes(m.read(sh.at("fi_files") + 26 * i, 13)).split(b"\0")[0].decode() for i in range(sh.byte("fi_nfile"))]
        if a.first:
            on(lambda: sh.byte("fi_scene") == a.first and lit(), key="Digit%d" % (a.first + 1))
        for k in range(a.cards):
            i = sh.byte("fi_scene")
            hold(i == (a.first + k) % len(names), "card %d, %s; %s" % (i + 1, names[i], {2: "an AdLib", 1: "the speaker"}.get(sh.byte("fs_arm"), "no sound")))
            host = pclib.Host(Path(a.docs) / (names[i].split(".")[0].lower() + ".json"))
            for part in ("while the next is made", "with the next one ready"):
                if part[:4] == "with":
                    on(sh.made)
                    took = [c for n, c in H if n == "made"]
                    if took:
                        print("  the next one lay ready %.1f s after this one was shown" % (took[-1] - [c for n, c in H if n == "shown"][-1]))
                    if a.load:
                        w = pcjudge.say_load(pcjudge.load(sh, a.load), "%.0f s of it" % a.load)
                        hold(w.mean() < 60, "the mean load is under 60%")
                j = pcjudge.Judge(sh, host, a.broken)
                sh.stop("..@fi_t_wait0")
                m.bp_exec(sh.at("..@fi_t_prep"), sh.at("..@fi_t_wait0"))
                warm, c0 = 0, None
                while True:                     # (some refreshes of it to know the DAC by)
                    j.frame(look=warm >= 60)
                    warm += 1
                    if warm == 60:
                        c0 = m.status()["cycles"]
                    if warm > 60 and (m.status()["cycles"] - c0) / HZ > a.secs:
                        break
                m.bp_exec()
                miss = (j.lines[-1][2] - j.miss0) & 0xFFFF
                hold(not j.bad and j.n + j.late + j.held > 45 * a.secs, "%s: %d frames are the host's picture, pixel for pixel, %d are not%s; %d steps, %d long ones under way, %d an edge late, %d with a step half made, %d late stops, %d refreshes' colours held for the next"
                     % (part, j.n - j.bad, j.bad, "" if not j.worst else " (the worst %s)" % (j.worst[1],), j.steps, j.torn, j.thin, j.slow, j.late, j.held))
                hold(j.held * (8 if part[:5] == "while" else 20) <= j.n, "...one in eight at the most while a card is made, one in twenty after")
                hold(j.slow * 100 <= max(j.n, 200), "...frames that met a step half made, for one refresh: one in a hundred at the most")
                hold(miss <= (j.n // 30 if part[:5] == "while" else 0), "%s: %d refreshes of %d missed" % (part, miss, j.n))
            sh.shot(Path(a.out) / ("card-%s.png" % names[i].split(".")[0].lower()))
            if k + 1 < a.cards:
                n0 = len(H)
                on(lambda: sh.byte("fi_scene") != i and lit(), key="KeyN")
                q = H[n0:]
                at = {n: c for n, c in reversed(q)}
                gap, dark = at["shown"] - at["turn"], at["shown"] - at["fall"]
                rd = pcjudge.spans(q, "read", "done")
                hold(gap < 7 and dark < 2, "the page was turned %.1f s after the song's end: %.1f s of reading by the lit card, then %.1f s for the light to go" % (gap, sum(y - x for x, y in rd), dark))
        quiet, reads = True, 0                  # (does a song play?)
        for n, c in H:
            quiet = True if n == "over" else False if n == "song" else quiet
            reads += n == "read" and not quiet
        hold(not reads, "%d reads of the disk under a song" % reads)
        got, low = pcjudge.claims(m)
        print("  claims, KB: %s; the heap has %d free of %d" % (sorted(round(c[1] / 64) for c in got if c[2] == sh.seg), low / 64, free0 / 64))
        m.run()
        m.key("Escape")
        for _ in range(300):
            m.advance(frames=10)
            if sh.byte("fi_quit") and not sh.word("dk_sc") and not sh.word("fi_work"):
                break
        m.run()
        ui.settle()
        got, free1 = pcjudge.claims(m)
        mine = [c for c in got if c[2] == sh.seg]
        hold(mine == mine0, "after Esc the package holds the claims it held before (%d); the heap has %d KB free, %d before" % (len(mine), free1 / 64, free0 / 64))
        hold(any(w.i == sh.wini for w in ui.windows()), "the window is there again")
        sh.shot(Path(a.out) / "desk.png")
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
