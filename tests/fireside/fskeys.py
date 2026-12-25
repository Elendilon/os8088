#!/usr/bin/env python3
"""FIRESIDE's keys, and its way out at any moment, on MartyPC.

    python3 tests/fireside/fskeys.py [--build DIR] [--image IMG] [--out DIR]

docs/FIRESIDE-SPEC.md 10. N and P change the song, M takes the music away and gives it back, Space stops picture and sound,
an arrow takes the camera and the script has it back, 1 to 3 go to a scene. Esc: while the first scene is read, while it is made,
while the next one is read ahead or made after a key: each time every claim is given back, the window is there and the
desktop is what it was. And with too little memory: a sentence, and no claim. Suite row fireside-keys (soak).
"""
import argparse
import struct
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "postcard"))
import pclib               # noqa: E402
import pcjudge             # noqa: E402
import os88geom as G       # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

pclib.tall()

HZ = M.GUEST_HZ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--out", default="/tmp")
    a = ap.parse_args()
    ok, t = True, time.time()

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say), flush=True)
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(Path(a.build) / "fire360.img"), machine=pclib.MACHINE, saver=True) as ui:
        sh = pclib.Show(ui, a.build)
        m = sh.m
        sh.open()

        def secs(s):
            c = m.status()["cycles"]
            while m.status()["cycles"] - c < s * HZ:
                m.advance(frames=7)

        def mine():
            return [c for c in pcjudge.claims(m)[0] if c[2] == sh.seg]

        def away(when, desk=None):
            """Esc now: True if all is as it was."""
            had, lit = len(mine()), sh.byte("fi_lit")
            m.run()
            m.key("Escape")
            for _ in range(200):
                m.advance(frames=10)
                if sh.byte("fi_quit") and not mine():
                    break
            m.run()
            ui.settle()
            m.advance(frames=30)
            wd, ht, rgb = m.fbuf()
            # (below the bar, whose clock goes on; and 400 lines, for the emulator measures some of these frames so though the
            # card's registers are the desktop's to the last bit)
            pic = np.frombuffer(rgb, np.uint8).reshape(ht, wd, 3)[24:400]
            pic = pic.copy()
            pic[96:112, 112:128] = 0            # (nor is the package's icon in the Disk window ours: the kernel gives its copy up for our memory)
            same = desk is None or (desk.shape == pic.shape and not (desk != pic).any())
            if not same:
                sh.shot(Path(a.out) / "desk-not.png")
                y, x = np.nonzero((desk != pic).any(-1)) if desk.shape == pic.shape else ([0], [0])
                print("      other pixels from %d, %d to %d, %d" % (min(x), min(y) + 24, max(x), max(y) + 24))
            hold(had and not mine() and any(w.i == sh.wini for w in ui.windows()) and same, "Esc %s (a picture was up: %d): %d claims given back, the window is there%s" % (when, lit, had, "" if desk is None else ", the desktop as before" if same else ", the desktop is NOT as before"))
            return pic

        def again():
            """Return in the window: the show once more."""
            m.run()
            m.key("Enter")
            sh.stop("fi_enter")
            m.bp_exec()
        sh.stop("..@fi_t_read0")
        m.bp_exec()
        desk = away("while the first scene's first read is made")
        again()
        sh.stop("..@fi_t_shown")
        m.bp_exec()
        secs(3)
        away("while the rest is read, the first picture up", desk)
        again()
        sh.stop("..@fi_t_go")
        m.bp_exec()
        secs(12)
        away("while its clips are made", desk)
        # --- the keys
        again()
        sh.stop("..@fi_t_go")
        m.bp_exec()
        m.run()
        s0 = sh.byte("fi_song")
        m.key("KeyN")
        secs(1)
        s1 = sh.byte("fi_song")
        m.key("KeyP")
        secs(1)
        hold(s1 == s0 + 1 and sh.byte("fi_song") == s0, "N: song %d to %d, P: back to %d" % (s0, s1, sh.byte("fi_song")))
        m.key("KeyM")
        secs(1)
        off = sh.byte("fi_nomus"), sh.byte("fs_live")
        m.key("KeyM")
        secs(1)
        hold(off == (1, 0) and (sh.byte("fi_nomus"), sh.byte("fs_live")) == (0, 1), "M: no music, and again music (%s)" % (off,))
        m.key("Space")
        secs(.5)
        x, r = (sh.word("fi_now"), sh.word("fs_ord"), m.fbuf()[2]), sh.byte("fi_stand")
        secs(2)
        y = sh.word("fi_now"), sh.word("fs_ord"), m.fbuf()[2]
        m.key("Space")
        secs(.5)
        hold(r == 1 and x == y and not sh.byte("fi_stand") and sh.word("fi_now") != x[0], "Space: for 2 s neither the picture nor the clock nor the song moves, then all of them")
        while not sh.byte("fi_made"):
            m.advance(frames=30)
        cam = sh.word("fi_cam")
        up = "ArrowUp" if cam > 100 else "ArrowDown"
        m.key(up, up=False)
        secs(1)
        m.key(up, down=False)
        moved = sh.word("fi_cam")
        secs(12)
        hold(abs(moved - cam) > 20 and not sh.byte("fi_man"), "an arrow for a second: the camera from line %d to %d; 12 s after, the script has it, at %d" % (cam, moved, sh.word("fi_cam")))
        for k in (3, 1, 2):
            m.key("Digit%d" % k)
            sh.stop("..@fi_t_go")
            m.bp_exec()
            m.run()
            secs(1)
            hold(sh.byte("fi_scene") == k - 1 and sh.byte("fi_lit"), "%d: scene %d" % (k, sh.byte("fi_scene") + 1))
        m.key("Digit3")
        sh.stop("..@fi_t_read0")
        m.bp_exec()
        away("while another scene is read, in the dark", desk)
        again()
        sh.stop("..@fi_t_go")
        m.bp_exec()
        m.run()
        m.key("Digit2")
        sh.stop("..@fi_t_shown")
        m.bp_exec()
        secs(8)
        away("while another scene is made", desk)
        # --- too little memory
        got, free = pcjudge.claims(m)
        free //= 64
        low = max([c[0] + c[1] for c in got if c[0] < 0x8000])
        tab = m.sym("mem_tab")
        slot = next(i for i in range(32) if not any(m.read(tab + G.MC_SIZE * i, 2)))
        for less in (30, 90, 250):              # (somebody else has as much)
            m.write(tab + G.MC_SIZE * slot, struct.pack("<HHH", low, less * 64, 1).ljust(G.MC_SIZE, b"\0"))
            m.run()
            m.key("Enter")
            c = m.status()["cycles"]
            went = None
            while (m.status()["cycles"] - c) / HZ < 130:
                m.advance(frames=20)
                if sh.byte("fi_err") == 3 and not mine():
                    went = "refused, and said that there is not enough memory"
                    break
                if sh.byte("fi_made"):
                    went = "played"
                    break
            if went == "played":
                m.run()
                m.key("Digit2")
                sh.stop("..@fi_t_shown")
                m.bp_exec()
                went += ", and the second scene after it"
                m.run()
                m.key("Escape")
            secs(4)
            hold(went and not mine(), "with %d KB free: %s" % (free - less, went))
        sh.shot(Path(a.out) / "less.png")
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
