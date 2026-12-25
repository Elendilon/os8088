#!/usr/bin/env python3
"""FIRESIDE's change of scene on MartyPC: does the music go on over it, and is the next scene's picture right?

    python3 tests/fireside/fschange.py [--build DIR] [--image IMG] [--docs DIR] [--changes N] [--key]

docs/FIRESIDE-SPEC.md 9. The scenes on the disk name each other (("scene", name) ends a script). A scene is minutes long,
so the guest is HURRIED: a wait of the script's is cut short and a song sent to its last bars, by a word written into the
engine now and then; nothing else is touched. What must hold:

  the disk is read only while no song plays (every read lies between a song's end and the next one's beginning, or
  before the first);
  while a song plays the sequencer is called at least every 50 ms, through the unpacking of the next scene too;
  a silence between two songs is 1 to 4.5 s, one with a change of scene in it the same or the dark's length;
  the next scene's first frames are the host's picture, pixel for pixel.

--key: the change is asked for by a key instead, at once, with nothing read ahead. Suite row fireside-change (soak).
"""
import argparse
import struct
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "fireside"))
import fslib               # noqa: E402
import fsplay              # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

HZ = M.GUEST_HZ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--docs", default=str(ROOT / "apps/fireside/art/out"))
    ap.add_argument("--changes", type=int, default=1)
    ap.add_argument("--key", action="store_true")
    ap.add_argument("--out", default="/tmp")
    a = ap.parse_args()
    fsplay.OUT = Path(a.out)
    build = Path(a.build)
    ok, t = True, time.time()

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say), flush=True)
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(build / "fire360.img"), machine=fslib.MACHINE, saver=True) as ui:
        sh = fslib.Show(ui, build)
        m = sh.m
        sh.open()
        sh.stop("..@fi_t_ready")
        m.bp_exec()
        names = [bytes(m.read(sh.at("fi_files") + 26 * i, 13)).split(b"\0")[0].decode() for i in range(sh.byte("fi_nfile"))]
        ev = {"..@fi_t_snd0": "snd", "..@fi_t_read0": "read", "..@fi_t_read1": "done", "..@fi_t_over_song": "over", "fi_playsong": "song", "fi_enter": "enter", "..@fi_t_shown": "shown", "..@fi_t_go": "go",
              "..@fi_t_unz0": "unz", "..@fi_t_unz1": "unzd"}
        marks = {sh.at(k): v for k, v in ev.items()}
        for turn in range(a.changes):
            was = sh.byte("fi_scene")
            m.run()
            with M.bp_trace(m, *marks, log=list(marks), cap=400000) as tr:
                t0 = m.status()["cycles"]
                if a.key:
                    m.advance(frames=70)
                    m.run()
                    m.key("Digit%d" % ((was + 1) % len(names) + 1))
                while (m.status()["cycles"] - t0) / HZ < 260:
                    m.advance(frames=20)
                    if sh.byte("fi_scene") != was and sh.byte("fi_made"):
                        break
                    if a.key or sh.byte("fi_scene") != was:
                        continue
                    if sh.byte("fi_blk") == 3:                       # (the script waits: long enough)
                        m.write(sh.at("fi_until"), struct.pack("<H", sh.word("fi_now")))
                    if not sh.byte("fi_sil") and sh.byte("fs_live") and sh.byte("fs_ord") < sh.byte("fs_olen") - 3:
                        m.write(sh.at("fs_ord"), bytes([sh.byte("fs_olen") - 3]))
                m.advance(frames=60)
            m.pause()
            now = sh.byte("fi_scene")
            hold(now != was and sh.byte("fi_made"), "from %s to %s" % (names[was], names[now]))
            H = [(marks[h["addr"]], (h["cycles"] - t0) / HZ) for h in tr.hits]
            songs, at = [], 0.0                 # songs as stretches: begun by `song`, over by `over`
            for n, c in H:
                if n == "over":
                    songs.append((at, c))
                    at = None
                elif n == "song":
                    if at is not None and at:
                        songs.append((at, c))
                    at = c
            if at is not None:
                songs.append((at, H[-1][1]))
            reads = fsplay.spans(H, "read", "done")
            inside = [(x, y) for x, y in reads if any(p + 0.02 < y and x < q - 0.001 for p, q in songs)]
            hold(not inside, "%d reads, %.1f s of them, %d while a song plays %s" % (len(reads), sum(y - x for x, y in reads), len(inside), ["%.2f-%.2f" % r for r in inside[:4]]))
            snd = [c for n, c in H if n == "snd"]
            gaps = sorted(((y - x) * 1000, x) for x, y in zip(snd, snd[1:]) if any(p <= x and y <= q for p, q in songs))
            hold(gaps and gaps[-1][0] < 50, "the sequencer is called at least every %.1f ms while a song plays (the longest gaps: %s)" % (gaps[-1][0], ", ".join("%.1f at %.2f s" % g for g in gaps[-4:])))
            quiet = [(y0, x1) for (_, y0), (x1, _) in zip(songs, songs[1:])]
            print("      songs %s" % ["%.1f-%.1f" % q for q in songs])
            hold(all(1.0 < q - p < 4.5 for p, q in quiet), "the silences: %s s" % ", ".join("%.1f" % (q - p) for p, q in quiet))
            T = {n: c for n, c in H if n in ("enter", "shown", "go")}
            if len(T) == 3:
                print("      the change: black at %.1f s, the picture at %.1f, it moves at %.1f; the reads at %s" % (T["enter"], T["shown"], T["go"], ["%.1f" % x for x, _ in reads]))
            host = fslib.Host(Path(a.docs) / (names[now].split(".")[0].lower() + ".json"))
            j = fsplay.Judge(sh, host)
            sh.stop("..@fi_t_wait0")
            m.bp_exec(sh.at("..@fi_t_prep"), sh.at("..@fi_t_wait0"))
            for k in range(260):
                j.frame(look=k >= 60)
            m.bp_exec()
            hold(not j.bad, "%d frames of it are the host's picture, %d are not" % (j.n - j.bad, j.bad))
            sh.shot(Path(a.out) / ("change%d.png" % turn))
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
