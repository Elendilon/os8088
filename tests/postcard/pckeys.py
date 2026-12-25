#!/usr/bin/env python3
"""POSTCARDS' keys on MartyPC (docs/POSTCARD-SPEC.md 4): a card by its number while another is being made, the card that is up asked for, the
pause, the next one and the song before, no music, and Esc while the disk is read, while a card is made and while it is dark - each time every claim
given back and the window there.

    python3 tests/postcard/pckeys.py [--build DIR] [--image IMG]        Suite row postcard-keys (soak).
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "fireside"))
import fslib               # noqa: E402
import fsplay              # noqa: E402
import os88ui              # noqa: E402

fslib.cards()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    a = ap.parse_args()
    ok, t = True, time.time()

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say), flush=True)
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(Path(a.build) / "card360.img"), machine=fslib.MACHINE, saver=True) as ui:
        sh = fslib.Show(ui, a.build)
        m = sh.m

        def until(f, frames=4000):
            for _ in range(frames // 5):
                m.advance(frames=5)
                if f():
                    return True
            return False

        def key(k):
            m.run()
            m.key(k)

        def lit(card):
            return lambda: sh.byte("fi_scene") == card and sh.byte("fi_play") and sh.byte("fi_fade") == 16 and not sh.byte("fi_owed")
        sh.open()
        mine0 = [c for c in fsplay.claims(m)[0] if c[2] == sh.seg]

        def left(what):
            key("Escape")
            up = until(lambda: not sh.word("fi_work") and not sh.word("dk_sc"), 600)
            m.advance(frames=60)
            mine = [c for c in fsplay.claims(m)[0] if c[2] == sh.seg]
            hold(up and mine == mine0 and sh.byte("fi_err") == 0 and any(w.i == sh.wini for w in ui.windows()), "Esc %s: the claims are given back (%d), no complaint (%d)" % (what, len(mine), sh.byte("fi_err")))
        m.advance(frames=20)
        left("while the first file is read")
        key("Enter")
        hold(until(lit(0)) and until(lambda: sh.byte("fi_begun") and not sh.byte("fi_sil") and sh.byte("fs_live")), "Enter begins it again, with its music")
        n = sh.byte("fi_nfile")
        m.advance(frames=30)
        key("Digit%d" % n)
        hold(sh.byte("pc_ready") == 255 and until(lit(n - 1)), "card %d asked for while the second is being made: it comes" % n)
        hold(until(lambda: sh.byte("fs_live") == 1 and not sh.byte("fi_sil")) and sh.byte("fi_song") == 1, "...with the next song")
        key("Digit%d" % n)
        m.advance(frames=90)
        hold(lit(n - 1)(), "asked for again, it stays")
        hold(until(sh.made), "the first one is made after the last")
        key("Space")
        m.advance(frames=20)
        x, r = sh.word("fi_now"), sh.word("fi_refs")
        m.advance(frames=60)
        hold(sh.word("fi_now") == x and sh.word("fi_refs") != r, "Space: it stands")
        key("KeyN")
        m.advance(frames=30)
        key("Space")
        hold(until(lit(0)) and sh.byte("fi_song") == 2, "N, and Space again: the next card and the next song")
        key("KeyP")
        m.advance(frames=30)
        hold(sh.byte("fi_song") == 1 and lit(0)(), "P: the song before, the same card")
        key("KeyM")
        m.advance(frames=30)
        hold(sh.byte("fi_nomus") == 1 and sh.byte("fs_live") == 0, "M: no music")
        hold(until(sh.made), "the second is made")
        m.write(sh.at("pc_since"), ((sh.word("fi_refs") - 5380) & 0xFFFF).to_bytes(2, "little"))
        hold(until(lit(1), 900), "without music a card goes on by the clock")
        m.advance(frames=30)
        left("while a card is made")
        key("Enter")
        until(lit(0))
        until(sh.made)
        key("KeyN")
        m.advance(frames=25)
        left("while it gets dark")
        hold(not sh.word("fi_torn"), "no step waited for the beam in vain")
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
