#!/usr/bin/env python3
"""FIRESIDE's show at its full length on MartyPC, a scene of it: from its first picture through its script, song after song, into the
next scene. Nothing is hurried.

    python3 tests/fireside/fsloop.py --scene N [--build DIR] [--image IMG] [--docs DIR] [--every SECS] [--jobs]

docs/FIRESIDE-SPEC.md 10. Looked at every --every seconds: forty refreshes, all of whose pictures must be the host's (tests/
postcard/pclib.py), and by the way: refreshes without a frame, steps that were torn, the show's clock against the guest's,
the claims, the songs that were played. --jobs: the three scenes at once, an emulator each. Suite row fireside-loop (soak).
"""
import argparse
import struct
import subprocess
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

HZ = M.GUEST_HZ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--docs", default=str(ROOT / "apps/fireside/art/out"))
    ap.add_argument("--scene", type=int, default=0)
    ap.add_argument("--every", type=float, default=10)
    ap.add_argument("--out", default="/tmp")
    ap.add_argument("--jobs", action="store_true")
    a = ap.parse_args()
    if a.jobs:
        mine = [q for q in sys.argv[1:] if q != "--jobs"]
        ps = [subprocess.Popen([sys.executable, __file__, "--scene", str(i), *mine], stdout=subprocess.PIPE, text=True) for i in range(3)]
        out = [p.communicate()[0] for p in ps]
        print("\n".join(out))
        return any(p.returncode for p in ps)
    pcjudge.OUT = Path(a.out)
    build, t = Path(a.build), time.time()
    ok = True

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say), flush=True)
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(build / "fire360.img"), machine=pclib.MACHINE, saver=True) as ui:
        sh = pclib.Show(ui, build)
        m = sh.m
        sh.open()
        sh.stop("..@fi_t_go")
        m.bp_exec()
        n = sh.byte("fi_nfile")
        names = [bytes(m.read(sh.at("fi_files") + 26 * i, 13)).split(b"\0")[0].decode() for i in range(n)]
        if a.scene:
            m.run()
            m.key("Digit%d" % (a.scene + 1))
            sh.stop("..@fi_t_go")
            m.bp_exec()
        c0, now0, was = m.status()["cycles"], sh.word("fi_now"), names[a.scene]
        host = pclib.Host(Path(a.docs) / (was.split(".")[0].lower() + ".json"))
        j = pcjudge.Judge(sh, host)
        looks, units, last, songs, miss0, torn0, made = 0, 0, now0, [], sh.word("fi_miss"), 0, None
        ev = {sh.at("fi_playsong"): "song"}
        have, at_made = 0.0, 0
        while (m.status()["cycles"] - c0) / HZ < 1500 and sh.byte("fi_scene") == a.scene:
            m.run()
            with M.bp_trace(m, *ev, log=list(ev), cap=1000) as tr:
                t1 = m.status()["cycles"]
                while m.status()["cycles"] - t1 < a.every * HZ and sh.byte("fi_scene") == a.scene:
                    m.advance(frames=35)
            H = [(ev[h["addr"]], h["cycles"]) for h in tr.hits]
            songs += [(c - c0) / HZ for k, c in H]
            if sh.byte("fi_next") != 255 and sh.byte("fi_goto") == 255:
                f = m.read(sh.at("fi_files") + 26 * sh.byte("fi_next") + 14, 10)
                have = struct.unpack_from("<I", f, 6)[0] / struct.unpack_from("<I", f, 0)[0] if any(f[4:6]) else 0.0
            v = sh.word("fi_now")
            units, last = units + (v - last & 0xFFFF), v
            if made is None and sh.byte("fi_made"):
                made, at_made = (m.status()["cycles"] - c0) / HZ, sh.word("fi_miss")
            if sh.byte("fi_scene") != a.scene or not sh.byte("fi_lit") or sh.byte("fi_goto") != 255:
                break
            sh.stop("..@fi_t_wait0")
            m.bp_exec(sh.at("..@fi_t_prep"), sh.at("..@fi_t_wait0"))
            j.hist = []
            j.all = True
            for k in range(60):
                j.frame(look=k >= 20)
            m.bp_exec()
            looks += 1
        secs = (m.status()["cycles"] - c0) / HZ
        for _ in range(400):                    # (it is said which one comes before it is there)
            if sh.byte("fi_scene") != a.scene:
                break
            m.advance(frames=20)
        hold(sh.byte("fi_scene") != a.scene, "%s ran %.0f s and %s followed" % (was, secs, names[sh.byte("fi_scene")]))
        hold(looks and not j.bad and j.slow * 100 <= j.n, "%d looks: %d frames are the host's picture, %d are not; %d of them with a run of a step's edge that the beam caught, %d with a step that ended too late while the scene was still made" % (looks, j.n - j.bad, j.bad, j.thin, j.slow))
        end = sh.word("fi_miss")
        print("      all of it made after %.0f s; refreshes without a frame: %d while it was made, %d in the %.0f s after; read ahead of the next scene's file: %.0f%%" % (made or 0, at_made - miss0, end - at_made, secs - (made or 0), 100 * have))
        hold((end - at_made) / max(1, secs - (made or 0)) < 0.2, "under one refresh in five seconds was missed once it was made")
        d = units * 1024 / 1193182 - secs
        hold(abs(d) < 4, "the show's clock is %.2f s from the guest's (it waits a little while a disk is read)" % d)
        print("      songs begun at %s s" % ", ".join("%.0f" % q for q in songs))
        m.run()
        m.key("Escape")
        for _ in range(300):
            m.advance(frames=10)
            if sh.byte("fi_quit") and not sh.word("fi_sc") and not sh.word("fi_work"):
                break
        m.run()
        ui.settle()
        got, free = pcjudge.claims(m)
        hold(not [c for c in got if c[2] == sh.seg], "after Esc in the next scene's beginning the package has no claim; %d KB are free" % (free / 64))
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
