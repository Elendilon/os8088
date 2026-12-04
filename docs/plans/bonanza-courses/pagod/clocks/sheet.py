#!/usr/bin/env python3
"""PORCELAIN PAGODA's clock study (../CLOCKS.md): ../../clockkit.py over pagod/clocks/frames.py.

    python3 sheet.py [CONCEPT ...]   compile the course with each concept's frames, write <concept>.txt
    python3 sheet.py --overview      overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview       frames.png: every frame on a plain block, no compile
    python3 sheet.py --installed joss LOG ...   the course as committed with the joss named: sizes, the
                                                guide's run checks and the visibility on each recorded LOG

Take every number with BB_CACHE=0 and JOBS=2 at most.  Each <concept>.txt also carries the part's 8-byte
identity form plus the song (SPEC.md 141.30.4.1), the size that binds."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                   # noqa: E402

# palette 2 (mode 5's, bright, the black ground): black, light cyan (the cobalt), light red, white (the porcelain)
clockkit.PALS[2] = ((0, 0, 0), (85, 255, 255), (255, 85, 85), (255, 255, 255))
_sizes = clockkit.sizes


def _sizes8(B, c):
    lines, d = _sizes(B, c)
    song = len(B._music()[1][B.course_song(c)])
    d["ident8"] = B.one_part_len(B._nosong(c.model), 8) + song
    lines.append("its 8-byte identity form plus the song's %d: %d (%d under 65,024)" % (song, d["ident8"],
                                                                                       65024 - d["ident8"]))
    return lines, d


clockkit.sizes = _sizes8
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "pagod-clocks"))   # scratch


def installed(concept, logs):
    """the course AS COMMITTED (its art in) with CONCEPT's frames named on its clocks, installed in this process
    only: the sizes, the guide's run checks on each recorded log (both cards) and the visibility audit on each"""
    import bbcourse as B
    here = os.path.dirname(os.path.abspath(__file__))
    cfg = {"name": "pagod", "palette": 2, "positions": (), "here": here,
           "course": os.path.join(clockkit.ROOT, "apps", "bonanza", "courses", "pagod.bbc"),
           "cache": os.environ["CLOCKKIT_CACHE"]}
    F = clockkit._frames(cfg)
    clockkit.install(B, F)
    path, names = clockkit.scratch(cfg, F, concept)
    c = B.compile_course(path)
    lines, d = _sizes8(B, c)
    print("%s installed: %s" % (concept, ", ".join(names)))
    for ln in lines:
        print("    " + ln)
    print("    LZ4 with the song: %d" % (d["lz4"] + B.packed_len(B._music()[1][B.course_song(c)], "lz4")))
    print("    the longest wholly-hidden run behind each clock: %s" % ", ".join(str(v[4]) for v in B.clock_vis(c)))
    print("    " + c.guide_static)
    runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs]
    for ln in B.guide_run_checks(c, runs):
        print("    " + ln)
    for nm, demo in runs:
        print("    %s: %s" % (nm, B.visibility(c, demo=demo)[0][0]))


if __name__ == "__main__" and sys.argv[1:2] == ["--installed"]:
    installed(sys.argv[2], sys.argv[3:])               # sheet.py --installed joss DIR/BZDPAGOD.BIN
elif __name__ == "__main__":
    clockkit.main(course="pagod", palette=2,
                  positions=("the finial", "the burner's tower", "roof 2's eave", "the gate (start, cup)"))
