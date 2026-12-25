#!/usr/bin/env python3
"""FIRESIDE on MartyPC's XT with a VGA: is the glass what the host says it must be, does the camera
move at every refresh, how much of a refresh is used, and is the desktop back after Esc?

    python3 tests/fireside/fsplay.py [--build DIR] [--image IMG] [--docs DIR] [--scene N] [--secs S] [--every N] [--load S]

docs/FIRESIDE-SPEC.md 10. The show is stopped at the end of a refresh's work; the frame the card finished last is
compared PIXEL FOR PIXEL with the document (apps/fireside/art/out/<scene>.json) in the state the engine says: the
camera's line, the runs' frames, the flicker's level, the moods' mixture and the fade; a clip must
be in its old pose or its new one, whole. The script plays by itself all along.

`--break pose`, `line` or `colour` makes the host expect a wrong one, and the row must go red.
Suite row fireside-show (soak).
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

pclib.tall()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--docs", default=str(ROOT / "apps/fireside/art/out"))
    ap.add_argument("--scene", type=int, default=0, help="the disk's scene to be judged (its key pressed)")
    ap.add_argument("--secs", type=float, default=12, help="guest seconds of it that are judged")
    ap.add_argument("--skip", type=float, default=0, help="guest seconds of it that go by first, before --act's too")
    ap.add_argument("--load", type=float, default=0, help="guest seconds of load measured first")
    ap.add_argument("--machine", default=pclib.MACHINE, help="os8088_xt_vga_sb has an AdLib")
    ap.add_argument("--act", metavar="CLIP:SEQUENCE", help="the show is hurried on (its waits and songs cut short) to where the script plays that; what is judged begins there")
    ap.add_argument("--line", type=int, help="with --act: judged from when the camera is at this line")
    ap.add_argument("--times", action="store_true", help="the launch, a line an event")
    ap.add_argument("--out", default="/tmp")
    ap.add_argument("--break", dest="broken", choices=["pose", "line", "colour"])
    a = ap.parse_args()
    OUT = pcjudge.OUT = Path(a.out)
    build = Path(a.build)
    ok = True

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say))
    t = time.time()
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(build / "fire360.img"), machine=a.machine, saver=True) as ui:
        sh = pclib.Show(ui, build)
        m = sh.m
        sh.open()
        had, free0 = pcjudge.claims(m)
        mine0 = [c for c in had if c[2] == sh.seg]
        marks = {sh.at(k): k for k in ("..@fi_t_begin", "..@fi_t_read0", "..@fi_t_read1", "..@fi_t_unz0", "..@fi_t_unz1", "..@fi_t_shown", "..@fi_t_music", "..@fi_t_go", "..@fi_t_ready", "..@fi_t_over")}
        with M.bp_trace(m, *marks, log=list(marks), cap=100000) as tr:
            while not any(marks[h["addr"]] in ("..@fi_t_ready", "..@fi_t_over") for h in tr.hits):
                m.advance(frames=30)
        m.pause()
        hits = [(marks[h["addr"]][8:], h["cycles"]) for h in tr.hits]
        T = {n: c for n, c in reversed(hits)}
        assert "ready" in T, "the show did not begin: error %d" % sh.byte("fi_err")
        rd, uz = (sum(y - x for x, y in pcjudge.spans(hits, n + "0", n + "1")) / M.GUEST_HZ for n in ("read", "unz"))
        print("  from the double click: the bracket %.1f s, the picture %.1f, the music %.1f, the show moves %.1f, all is made %.1f; %.1f s of it reading, %.1f unpacking"
              % (*((T[k] - sh.t0) / M.GUEST_HZ for k in ("begin", "shown", "music", "go", "ready")), rd, uz))
        if a.times:
            for (p, c), (q, d) in zip(hits, hits[1:]):
                print("      %-6s %6.2f s, %.2f to %s" % (p, (c - sh.t0) / M.GUEST_HZ, (d - c) / M.GUEST_HZ, q))
        print("  the sound: %s" % {2: "an AdLib", 1: "the speaker"}.get(sh.byte("fs_arm"), "none (%d)" % sh.byte("fs_arm")))
        n = sh.byte("fi_nfile")
        names = [bytes(m.read(sh.at("fi_files") + 26 * i, 13)).split(b"\0")[0].decode() for i in range(n)]
        mine = {c[0]: c[1] for c in pcjudge.claims(m)[0] if c[2] == sh.seg}
        segs = [struct.unpack("<H", m.read(sh.at("fi_files") + 26 * i + 18, 2))[0] for i in range(n)]
        print("  scenes: " + ", ".join("%s %s" % (k, "%d KB" % (mine[v] / 64) if v else "(not in memory)") for k, v in zip(names, segs)))
        print("  claims, KB: the scene %d, the buffer %d, the songs %d, %d in all with the package's region; free of the heap %d, before %d"
              % (*(mine.get(sh.word(k), 0) / 64 for k in ("fi_sc", "fi_work", "fi_sndc")), sum(mine.values()) / 64, pcjudge.claims(m)[1] / 64, free0 / 64))
        host = pclib.Host(Path(a.docs) / (names[a.scene].split(".")[0].lower() + ".json"))
        if a.scene:
            m.run()
            m.key("Digit%d" % (a.scene + 1))
            for _ in range(600):
                m.advance(frames=10)
                if sh.byte("fi_scene") == a.scene and sh.byte("fi_play") and sh.byte("fi_fade") == 16:
                    break
        m.run()
        if a.skip:
            c = m.status()["cycles"]
            while m.status()["cycles"] - c < a.skip * M.GUEST_HZ:
                m.advance(frames=30)
        for _ in range(4000):                   # (made in the background: another load than the show's)
            if sh.byte("fi_made") or not (a.load or a.act):
                break
            m.advance(frames=30)
        if a.act:
            pclib.hurry(sh, host, *a.act.split(":"))
        if a.line is not None:                  # (hurried on, an act begins with the camera still on its way there)
            for _ in range(2000):
                if sh.word("fi_cam") == a.line:
                    break
                m.advance(frames=1)
            hold(sh.word("fi_cam") == a.line, "the camera came to line %d" % a.line)
        if a.load:
            q = pcjudge.load(sh, a.load)
            w = pcjudge.say_load(q, "%.0f s of the show" % a.load)
            hold(w.mean() < 55, "the mean load is under 55%")
        # --- the glass
        j = pcjudge.Judge(sh, host, a.broken)
        sh.stop("..@fi_t_wait0")
        m.bp_exec(sh.at("..@fi_t_prep"), sh.at("..@fi_t_wait0"))
        warm = 0
        c0 = None
        while True:
            st = j.frame(look=False if warm < 40 else True)     # (forty refreshes of it to know the DAC by)
            warm += 1
            if warm == 40:
                c0 = m.status()["cycles"]
            if warm > 40 and (m.status()["cycles"] - c0) / M.GUEST_HZ > a.secs:
                break
        m.bp_exec()
        hold(not j.bad, "%d frames are the host's picture, pixel for pixel; %d are not%s" % (j.n - j.bad, j.bad, "" if not j.worst else " (the worst %s)" % (j.worst[1],)))
        cams = [c for c, _, _ in j.lines]
        run = [(x, y) for x, y in zip(j.lines, j.lines[1:]) if x[1] and y[1]]
        print("  seen: lines %d to %d, %d steps of clips, %d poses, moods %s" % (min(cams), max(cams), j.steps, len(j.poses), sorted({st["ma"] for st, _ in j.hist})))
        print("  frames with a long step under way, which is written over two refreshes: %d" % j.torn)
        hold(j.thin * 200 <= j.n, "frames with a run of a step's edge caught by the beam, 16 pixels at the most: %d" % j.thin)
        hold(j.slow * 100 <= j.n, "frames where a step ended too late for the beam, while the scene was still made: %d" % j.slow)
        print("  stops that came after the next blank had begun, not judged by the last picture: %d" % j.late)
        print("  steps that waited for the beam in vain: %d" % st["torn"])
        miss = (j.lines[-1][2] - j.miss0) & 0xFFFF
        hold(not miss, "no refresh was missed (%d)" % miss)
        if run:
            d = [abs(y[0] - x[0]) for x, y in run]
            jerk = max(abs(p - q) for p, q in zip(d, d[1:])) if len(d) > 1 else 0
            hold(jerk <= 1, "the camera moved in %d of %d refreshes of its way, %d lines at the most, and no refresh's move is over a line more or less than the last" % (sum(x > 0 for x in d), len(d), max(d)))
        # --- away
        m.run()
        m.key("Escape")
        for _ in range(200):
            m.advance(frames=10)
            if sh.byte("fi_quit") and not sh.word("fi_sc") and not sh.word("fi_work"):
                break
        m.run()
        ui.settle()
        got, free1 = pcjudge.claims(m)
        mine = [c for c in got if c[2] == sh.seg]
        hold(mine == mine0, "after Esc the package holds the claims it held before the show (%d), and the heap has %d KB free, %d before" % (len(mine), free1 / 64, free0 / 64))
        hold(any(w.i == sh.wini for w in ui.windows()), "the window is there again")
        sh.shot(OUT / "desk.png")
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
