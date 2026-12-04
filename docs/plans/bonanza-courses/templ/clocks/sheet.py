#!/usr/bin/env python3
"""THE SUNKEN TEMPLE's clock study, compiled and drawn (host only; ../../clockkit.py is the kit and says what each
option does, frames.py holds the concepts).    python3 docs/plans/bonanza-courses/templ/clocks/sheet.py --help
The course is `palette 2 ground 1` (BAY's): the kit's palette 2 is given a BLUE ink 0 here.  Take every number with
BB_CACHE=0 (the tool's compile cache does not notice a scratch frame), JOBS=2 at most on a shared machine, and
CLOCKKIT_CACHE outside the checkout (the cache is scratch)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1

_sizes = clockkit.sizes


def sizes(B, c):
    """the kit's sizes, and the part's 8-byte IDENTITY form plus the song (SPEC.md 141.30.4.1: the form that binds)"""
    lines, d = _sizes(B, c)
    song = len(B._music()[1][B.course_song(c)])
    d["ident8"] = B.one_part_len(B._nosong(c.model), 8) + song
    lines.append("its 8-byte identity form plus the song's %d: %d (%d under 65,024)" % (song, d["ident8"],
                                                                                       65024 - d["ident8"]))
    return lines, d


clockkit.sizes = sizes

if __name__ == "__main__":
    if sys.argv[1:2] == ["--help"]:
        print(clockkit.__doc__)
    else:
        clockkit.main(course="templ", palette=2,
                      positions=("the temple (start)", "the undercroft", "the altar"))
