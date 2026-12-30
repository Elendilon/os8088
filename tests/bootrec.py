#!/usr/bin/env python3
"""The boot recorder, on a boot that stops (SPEC.md 127.6).

    python3 tests/bootrec.py [--machine M]

Wraps build/os8088-360.img with tools/os88bootrec.py, its test-only --hang
making desk_init.kset loop,
boots it on MartyPC's CGA 5150 and reads the screens as a user would photograph
them: the hardware page with a cache that is not stale and the menu, then after
1 the REPORT, whose newest step must resolve to the label that was made to hang
and whose kernel image must have arrived whole; the same in the OS, where the UI
task is made to stop and the timer is not; then the unbroken disk, which
must reach the desktop with the recorder in front of it.
"""
import argparse
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import json                    # noqa: E402
import subprocess              # noqa: E402
import os88marty as M          # noqa: E402

LABEL = "desk_init.kset"


def text(m):
    b = m.read(0xB8000, 4000)[::2]
    return "\n".join(b[i:i + 80].decode("latin1") for i in range(0, 2000, 80))


def wait(m, want, limit):
    last = [""]

    def seen(_m):
        was, last[0] = last[0], text(m)     # ...and the page has stopped being
        return want in last[0] and was == last[0]   # written
    try:
        M.until(m, seen, what="%r on the text screen" % want, limit=limit)
    except Exception:
        print(last[0])
        raise
    return last[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", default="os8088_5150_cga_gla")
    a = ap.parse_args()
    bad = []

    def check(ok, what):
        print("  %s  %s" % ("ok  " if ok else "FAIL", what))
        if not ok:
            bad.append(what)
    with tempfile.TemporaryDirectory(prefix="bootrec") as d:
        for leg, extra in (("hang", ["--hang", "spin:" + LABEL]),
                           ("inos", ["--hang", "spin:ui_task.events",
                                     "--desk-secs", "15"]),
                           ("whole", [])):
            img = os.path.join(d, leg + ".img")
            subprocess.run([sys.executable, "tools/os88bootrec.py", "wrap",
                            "build/os8088-360.img", "-o", img] + extra,
                           check=True)
            with open(os.path.join(d, leg + ".json")) as f:
                js = json.load(f)
            with M.launch(img, machine=a.machine, boot=0) as m:
                m.run()
                t = wait(m, "then press 1.", 180)
                if leg == "hang":
                    check("are stale: 0000 (good)" in t,
                          "the cache test ran and found nothing stale")
                    check("5 HLTs = " in t, "HLT woke")
                m.key("Digit1")
                if leg == "hang":
                    t = wait(m, "WHY: ", 180)
                    print(t)
                    check("the boot stopped: 30 s" in t, "it says why")
                    s = re.search(r"tick\):\s*\n([0-9A-F]{4})@", t)
                    got = js["steps"][int(s[1], 16)][1] if s else None
                    check(got == LABEL, "the newest step is %s (got %s)"
                          % (LABEL, got))
                    m.key("Space")
                    wait(m, "REPORT 2/4", 60)
                    m.key("Space")
                    t = wait(m, "REPORT 3/4", 60)
                    s = re.search(r"at the handoff (\d+) of", t)
                    check(s and int(s[1]) <= 4, "the kernel arrived whole "
                          "but for the splash's own blocks (%s)"
                          % (s and s[1]))
                elif leg == "inos":
                    # the timer lives and the UI does not: the steps the tick
                    # itself makes must not pass for a desktop at work
                    t = wait(m, "WHY: ", 300)
                    check("the desktop came up and then stopped" in t,
                          "a hang in the OS reports itself")
                else:
                    M.kernel_up(m)
                    check(True, "the recorded boot reached the desktop")
                    h = int.from_bytes(m.read(m.sym("vid_h"), 2), "little")
                    check(h == 184, "the OS leaves the recorder its 16 lines "
                          "(%d)" % h)

                    def rows():
                        return b"".join(m.read(0xB8000 + 0x2000 * (y & 1) +
                                               (y >> 1) * 80, 80)
                                        for y in range(184, 200))
                    r, t0 = rows(), m.read(m.sym("ticks"), 2)
                    M.until(m, lambda _m: m.read(m.sym("ticks"), 2) != t0 and
                            rows() != r, what="the live rows to move", limit=30)
                    check(m.read(m.sym("sch_idle_body.rearm") - 1, 1) ==
                          b"\xCC", "the idle hlt is the recorder's, and the "
                          "rows go on past the boot")
    print("bootrec: %s" % ("FAIL: " + "; ".join(bad) if bad else "PASS"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
