#!/usr/bin/env python3
"""EIGHT WAYS' TWO DISKS (FLIPPER-SPEC 125): one has the VGA's pictures, the other the CGA's, the Hercules's and the EGA's.

    python3 tests/flipper/ffdisk.py [vga|cga|herc ...] [--break words|again]

The game is opened from the disk that is not for the machine's card. Play says which one to put in, in the window, and nothing else on
the glass is another; so it does with the same disk still in, and with none. With the right one in, the same press plays, to
its first frame, and once more after it. The disk is changed as a hand does it: the guest is told nothing.

--break words  the head is made to say that the card's pictures are there: a launch is begun, and no such words
--break again  Play does not look for the other disk: it says "put it in" for ever
"""
import argparse
import subprocess
import sys

import numpy as np

import ffe15
from ffe15 import B, M, Run, booted, fresh
import ffe1

A = ffe15.A
SAYS = {"vga": "Put in this table's VGA disk.", "cga": "Put in its CGA, Hercules, EGA disk."}


def glass(m):
    M.guest_sleep(m, 0.6)
    m.pause()
    out = m.fbuf()
    m.run()
    return out


def apart(a, b, at):
    """The box of what differs between two pictures of the screen, but for the pointer's place `at`: (x0, y0, x1, y1), or None."""
    p, q = (np.frombuffer(bytes(z[2]), dtype=np.uint8).reshape(z[1], z[0], -1) for z in (a, b))
    d = (p != q).any(axis=2)
    d[:20] = False                                    # (the menu bar has a clock)
    d[max(0, at[1] - 4):at[1] + 20, max(0, at[0] - 28):at[0] + 28] = False
    ys, xs = np.nonzero(d)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(ys) else None


def begin(r):
    """Enter, till the game shows images: whatever moves meanwhile (what "Reload tables" keeps moves the package). -> guest seconds"""
    g, m = r.g, r.m
    m.write(g.at("ff_err"), b"\0")                   # (the last answer's)
    m.write(g.at("ff_sh") + A["FFSB_ERR"], b"\0")
    t0, n = m.status()["cycles"], 0xFFFF
    m.key("Enter")
    for _ in range(400):
        M.guest_sleep(m, 0.5)
        g.rebase()
        err = m.read(g.at("ff_err"), 1)[0]
        if err and r.sh("FFSB_ERR"):
            raise AssertionError("the launch answers %d" % err)
        if g.word(g.at("ff_eds")) and m.read(g.at("ff_lnch"), 1)[0]:
            g.ebase = m.lin(g.word(g.at("ff_eds")), 0)
            was, n = n, g.word(g.eat("ffe_frames"))
            if 4 <= n < 2000 and was < n:            # (it stands still while the next game is read)
                return (m.status()["cycles"] - t0) / M.GUEST_HZ
    r.shot("disks-stuck")
    raise AssertionError("no image in %d s: status %s, ff_err %d" % (200, r.st(), err))


def run(card, broken):
    wrong, right = fresh(card, "wrong", ffe1.WAYS["cga" if card == "vga" else "vga"] + "360.img"), fresh(card, "right", ffe1.WAYS[card] + "360.img")
    want = SAYS["vga" if card == "vga" else "cga"]
    ffe1.Game.TABLE = "ffoc"
    print("%s: %s in the drive" % (card, wrong.name))
    with booted(card, wrong) as ui:
        r = Run(ui, card)
        m, g, r.cur = r.m, r.g, wrong
        M.until(m, lambda _: (g.rebase(), r.sh("FFSB_PICH", 2))[1], "the window's picture", guest=60)
        r.ready()
        r.say("the window has the table, and its picture", r.sh("FFSB_NTAB") == 1 and r.name() == "EIGHT WAYS", r.name())
        r.say("...and has made nothing ready for a card the disk is not for", not m.read(g.at("ff_eng"), 1)[0])
        if broken == "words":
            m.write(g.at("ff_need"), bytes([100] * 3))
        if broken == "again":                        # (ff_right: "is it known, and not ours?" and no more)
            m.write(g.at("ff_right"), b"\xF8\xC3")
        before, claims = glass(m), r.claims()

        def refused(what):
            err = m.read(g.at("ff_err"), 1)[0]
            at = r.sh("FFSB_EMSG", 2)
            said = m.read(g.base + at, 36).split(b"\0")[0].decode("latin1").strip() if r.sh("FFSB_ERR") and not r.sh("FFSB_MSG") else ""
            now = glass(m)
            box = apart(before, now, [g.word(m.sym(n)) for n in ("mouse_x", "mouse_y")])
            r.say("%s: \"%s\"" % (what, want), said == want and err in (10, 11), (err, said, r.st()))
            r.say("   on the glass: one line of the window is another, the rest as it was", bool(box) and box[3] - box[1] < 20, box)
            r.say("   nothing is held that was not", r.claims() == claims, (claims, r.claims()))

        t = r.press("Play", "Enter")
        refused("Play, %.1f s" % t)
        r.shot("disks-refused")
        t = r.press("Play", "Enter")
        refused("the same disk still in, %.1f s" % t)
        r.swap(right)
        try:
            t = begin(r)
        except (AssertionError, M.MartyError) as e:
            r.say("the right one in: the same press plays", False, e)
            return r.bad
        r.say("the right one in: the same press plays, its first frame after %.1f s" % t, True)
        M.guest_sleep(m, 1.0)
        r.shot("disks-plays")
        r.press("Esc", "Escape")
        r.say("   back at the window, with no word of a disk", r.sh("FFSB_ERR") == 0 and r.sh("FFSB_NTAB") == 1, (r.sh("FFSB_ERR"), r.st()))
        r.ready()
        t = begin(r)
        r.say("   and once more: %.1f s" % t, True)
        r.press("Esc", "Escape")
        return r.bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--break", dest="broken", choices=("words", "again"))
    a = ap.parse_args()
    if not ffe15.os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "build/eightvga360.img", "build/eightcga360.img"], cwd=ffe15.ROOT, check=True, stdout=subprocess.DEVNULL)
    n = sum(run(c, a.broken) for c in a.cards)
    print("%d wrong" % n)
    sys.exit(1 if n else 0)
