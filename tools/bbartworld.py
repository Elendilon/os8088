#!/usr/bin/env python3
"""SPEC.md 142.58.89: a Bounce Bonanza course's LEGACY `art FILE X Y` lines (X Y pixels of the PICTURE, which slide
when the picture's top-left moves) rewritten in the WORLD form `art FILE X Y world` (X Y pixels of the course's
own projection, world cell corner (0, 0) at height 0 the origin), in place:

    python3 tools/bbartworld.py COURSE.bbc...              convert by the picture each course compiles to NOW -
                                                           the same picture, byte for byte
    python3 tools/bbartworld.py COURSE.bbc --y0 N [--x0 N] convert by the picture the art was PLACED on (an art
                                                           that has slid since goes back where it was put)
    python3 tools/bbartworld.py --check COURSE.bbc...      write nothing; exit 1 if a play course has a legacy line

A course with a `view` (the title, the pathway) is left alone: its art is in the CGA window's pixels, which the view
pins to the projection already.  The picture's x0 is the course's `origin` (else 4 width) and needs no compile; its
y0 is the compile's (the reach and the alignment, SPEC.md 142.11.4.7, 142.37.6), so converting by the CURRENT
picture compiles the course once (without occluders: the same y0).  Nothing is guessed: a converted line keeps the
pixel it had on the picture named."""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bbcourse as B                                   # noqa: E402

ART_RE = re.compile(r"^(\s*art\s+\S+\s+)(-?\d+)(\s+)(-?\d+)")


def legacy_lines(src):
    """the line numbers of SRC's legacy (picture-pixel) art statements; none on a course with a view"""
    if src.view is not None:
        return []
    return [a[3] for a in src.arts if not a[6]]


def picture_origin(text, fname, y0=None, x0=None):
    """-> (x0, y0) of the picture TEXT compiles to (a given one kept): x0 from the `origin`, y0 from a compile"""
    src = B.parse(text, fname)
    if x0 is None:
        x0 = src.origin[0] if src.origin else src.width * 4
    if y0 is None:
        y0 = B.compile_course(text, fname=fname, occluders=False).y0
    return x0, y0


def convert_text(text, fname, x0, y0, lines=None):
    """TEXT with every legacy art line (LINES: their numbers, default all of them) in the world form for a picture
    whose top-left is (X0, Y0) -> (new text, [(line, old code, new code)])"""
    src = B.parse(text, fname)
    want = set(legacy_lines(src) if lines is None else lines)
    rows = text.split("\n")
    done = []
    for ln in sorted(want):
        raw = rows[ln - 1]
        m = ART_RE.match(raw)
        if not m:
            raise B.CourseError("%s:%d: an art line the converter cannot read: %r" % (fname, ln, raw))
        new = "%s%d%s%d world%s" % (m.group(1), int(m.group(2)) - x0, m.group(3), int(m.group(4)) - y0,
                                    raw[m.end():])
        rows[ln - 1] = new
        done.append((ln, raw.strip(), new.strip()))
    out = "\n".join(rows)
    if done:
        chk = B.parse(out, fname)
        if legacy_lines(chk):
            raise B.CourseError("%s: lines %s are still legacy after converting" % (fname, legacy_lines(chk)))
    return out, done


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("courses", nargs="+")
    ap.add_argument("--y0", type=int, help="the picture's y0 the art was placed on (default: the current one)")
    ap.add_argument("--x0", type=int, help="the picture's x0 the art was placed on (default: the course's origin)")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a legacy art line is left")
    a = ap.parse_args(argv)
    bad = 0
    for f in a.courses:
        with open(f, encoding="ascii", newline="") as fh:
            text = fh.read()
        src = B.parse(text, f)
        leg = legacy_lines(src)
        if a.check:
            if leg:
                print("%s: legacy (picture-pixel) art on line%s %s - convert with tools/bbartworld.py (SPEC.md "
                      "142.58.89)" % (f, "s" if len(leg) > 1 else "", ", ".join(map(str, leg))))
                bad += 1
            continue
        if not leg:
            print("%s: nothing to convert%s" % (f, " (a view: its art is the window's)" if src.view else ""))
            continue
        x0, y0 = picture_origin(text, f, a.y0, a.x0)
        out, done = convert_text(text, f, x0, y0)
        with open(f, "w", encoding="ascii", newline="") as fh:
            fh.write(out)
        print("%s: %d art line%s converted by the picture x0 %d, y0 %d%s" % (
            f, len(done), "" if len(done) == 1 else "s", x0, y0, "" if a.y0 is None else " (given)"))
        for ln, old, new in done:
            print("  %4d  %s  ->  %s" % (ln, old, new))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
