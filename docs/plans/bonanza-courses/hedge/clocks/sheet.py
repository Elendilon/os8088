#!/usr/bin/env python3
"""HEDGEHOP GARDENS' clock study, compiled and drawn (host only; ../../clockkit.py is the kit and says what each
option does, frames.py holds the concepts).    python3 docs/plans/bonanza-courses/hedge/clocks/sheet.py --help
The course is `palette 0 ground 1`: the kit's palette 0 is given a BLUE ink 0 here.  Take every number with
BB_CACHE=0 (the tool's compile cache does not notice a scratch frame); JOBS=2 at most on a shared machine."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[0] = ((0, 0, 170), (85, 255, 85), (255, 85, 85), (255, 255, 85))   # palette 0, bright, ground 1

_sizes = clockkit.sizes


def sizes(B, c):
    """the kit's sizes, and the part's 8-byte IDENTITY form (SPEC.md 141.30.4.1)"""
    lines, d = _sizes(B, c)
    d["ident8"] = B.one_part_len(c.model, 8)
    lines.append("its 8-byte identity form %d (%d under 65,024)" % (d["ident8"], 65024 - d["ident8"]))
    return lines, d


clockkit.sizes = sizes

if __name__ == "__main__":
    if sys.argv[1:2] == ["--help"]:
        print(clockkit.__doc__)
    else:
        clockkit.main(course="hedge", palette=0,
                      positions=("the gate terrace (start)", "the knot's corner", "the pond's corner",
                                 "the lower lawn (gazebo)"))
