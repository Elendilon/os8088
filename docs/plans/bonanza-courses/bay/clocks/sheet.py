#!/usr/bin/env python3
"""BROADSIDE BAY's clock study, compiled and drawn (host only; ../../clockkit.py is the kit and says what each
option does, frames.py holds the concepts).    python3 docs/plans/bonanza-courses/bay/clocks/sheet.py --help
The night sea is the course's ground (`palette 2 ground 1`): the kit's palette 2 is given a BLUE ink 0 here."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1

_sizes = clockkit.sizes


def sizes(B, c):
    """the kit's sizes, and the part's 8-byte IDENTITY form, the one that binds BAY (SPEC.md 141.30.4.1)"""
    lines, d = _sizes(B, c)
    d["ident8"] = B.one_part_len(c.model, 8)
    lines.append("its 8-byte identity form %d (%d under 65,024)" % (d["ident8"], 65024 - d["ident8"]))
    return lines, d


clockkit.sizes = sizes

if __name__ == "__main__":
    if sys.argv[1:2] == ["--help"]:
        print(clockkit.__doc__)
    else:
        clockkit.main(course="bay", palette=2,
                      positions=("the Minnow (start)", "the galleon's poop", "the cove (the X)", "the wreck (chest)"))
