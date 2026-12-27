#!/usr/bin/env python3
"""Does EIGHT WAYS fit a CGA and a Hercules: out/ew-props.json's own prices against the room there is (docs/reports/FLIPPER-MEMORY-2026-12-27.md).

    python3 docs/plans/floppy-flipper/surf/cards/sfit.py [-v]        # after scards.py; -v every prop

A box is kept whole, or "by its own rows": the first pose whole and of every other only the scroll rows it changes, which no engine does yet. Says what is
left out in each room, by sprops.DROP's order. Fails if the full set is over in the room it is meant for."""
import json
import os
import sys

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "ew-props.json")))


def main():
    if "-v" in sys.argv:
        for r in D["props"]:
            print("  %-12s %-5s %2d  %6d %6d" % (r["id"], r["kind"], len(r["poses"]), r["bytes"]["cga"], r["bytes"]["herc"]))
    for cn in ("cga", "herc"):
        q = {k: sum(r["bytes"][cn] for r in D["props"] if (r["kind"] == "loose") == k) for k in (False, True)}
        print("%-5s every pose, boxes whole: %6d and %5d of loose things = %6d" % (cn, q[False], q[True], sum(q.values())))
    bad = 0
    for n, s in D["sets"].items():
        k = sum(map(len, s["poses"].values()))
        print("%-13s %-18s room %6d: %6d, %6d under; %3d pictures, %2d left out%s" % (n, s["rows"], s["room"], s["bytes"], s["room"] - s["bytes"], k, len(s["gone"]), ": " + ", ".join(s["gone"]) if s["gone"] else ""))
        bad |= s["bytes"] > s["room"] or n in ("cga", "herc") and bool(s["gone"])
    print("DOES NOT FIT" if bad else "IT FITS")
    return bad


if __name__ == "__main__":
    sys.exit(main())
