#!/usr/bin/env python3
"""The Bounce Bonanza course builder's zip, used where there is no os8088 tree
(`make bbeditbundle`, tools/bbeditbundle.py, SPEC.md 142.58.11).

    make bbeditbundle && python3 tests/bbeditbundle.py

Unpacked in a temporary folder and run from THERE with `python -I`, with an
audit hook that fails on any file opened under the tree: the compiler's ROOT
must be the bundle's data/; bbedproj must read and write a shipped course
byte for byte and `check` it; bbedjob must draw MILL's picture and run its
full check; the pathway (which reads the course list out of data/Makefile)
must lay out; Test Roll's player must play MILL on its play-only compile; the window's module must import; bbgame.py must compose
(in an interpreter of its own, as the builder runs it: GAME_APART) BONANZA.O88 from the zip's bbgame-bin/ with the shipped courses, byte for
byte build/bonanza.o88 (SPEC.md 142.58.17); and two zips from the same
tree must be the same bytes. Red: take the data/ ROOT out of bbcourse.py and
the hook catches the tree's files being read.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
ZIP = os.path.join(TREE, "build", "os8088-course-builder.zip")
fails = []

PROBE = r'''
import os, sys
TREE = sys.argv[1]
B = os.path.dirname(os.path.abspath(__file__))
seen = set()
def hook(ev, a):
    if ev == "open" and a and isinstance(a[0], str):
        p = os.path.abspath(a[0])
        if p.startswith(TREE + os.sep):
            seen.add(p)
sys.addaudithook(hook)
sys.path.insert(0, B)
if sys.argv[2:] == ["game"]:                # (its own interpreter, as the builder runs bbgame.py: see GAME_APART)
    import bbgame
    o = os.path.join(B, "game.o88")
    print("GAME", bbgame.main([o]))
    print("GAMEBIN", bbgame.BIN)
    print("TREE_OPENED", sorted(seen))
    sys.exit(0)
import bbcourse, bbedproj, bbedjob, bbedit, bbplay
print("ROOT", bbcourse.ROOT)
p = os.path.join(B, "data", "apps", "bonanza", "courses", "mill.bbc")
d = bbedproj.Document.load(p)
print("ROUNDTRIP", d.text() == open(p, newline="").read())
print("CELLS", len(d.analysis()["cells"]))
print("PICTURE", bbedjob.picture(p, os.path.join(B, "pic")))
print("CHECK", bbedjob.check(p, False))
pa = os.path.join(B, "data", "apps", "bonanza", "courses", "path.bbc")
print("PATHWAY", bbedjob.picture(pa, os.path.join(B, "pic-path")))
c = bbplay.compile_play(open(p, newline="").read(), p)
r = bbplay.Roll(c)
for _ in range(120):
    r.frame(bbcourse.K_D)
print("ROLL", r.p.nstep, bbplay.Art(c).window(r)[0].size)
print("TREE_OPENED", sorted(seen))
'''

# GAME_APART (soak 20261203-000616): the probe used to call bbgame.main() in the SAME interpreter that had just
# run bbedjob.picture() - and a builder job sets bbcourse's module state for its whole process (picture() leaves
# PIC_NOPLAN, BLK_MAX, RAIL_PX, ART_DEPTH and GAP_DETECT as the picture wants them, never restored: each job IS a
# process, bbedjob.py's main).  bbgame's compile then deferred DOWN's and HOP's route searches (142.58.92), their
# medals came out 0 and BZ_CRS_MEDALS was rewritten: a BONANZA.O88 that was not build/bonanza.o88, from a zip
# that composes it byte for byte when bbgame.py runs as its own process, as the builder's ADD TO THE GAME runs
# it (bbedit.py).  So the composition is a second interpreter here too, under the same audit hook.


def ok(cond, what):
    print("%s %s" % ("ok  " if cond else "FAIL", what), flush=True)
    if not cond:
        fails.append(what)


if not os.path.exists(ZIP):
    sys.exit("no %s: make bbeditbundle" % ZIP)
with tempfile.TemporaryDirectory() as t:
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        z.extractall(t)
    b = os.path.join(t, "os8088-course-builder")
    for f in ("bbedit.py", "bbedproj.py", "bbedjob.py", "bbplay.py", "bbcourse.py", "README.TXT", "data/Makefile",
              "data/fonts/tallx.f8", "data/apps/bonanza/courses/kit.bzk", "data/apps/bonanza/courses/mill.bbc"):
        ok(os.path.isfile(os.path.join(b, f)), "the zip holds %s" % f)
    with open(os.path.join(b, "probe.py"), "w") as f:
        f.write(PROBE)
    r = subprocess.run([sys.executable, "-I", os.path.join(b, "probe.py"), TREE], cwd=t, capture_output=True,
                       text=True, timeout=3600)
    rg = subprocess.run([sys.executable, "-I", os.path.join(b, "probe.py"), TREE, "game"], cwd=t,
                        capture_output=True, text=True, timeout=3600)
    vals = {}
    opened = []
    for out in (r.stdout, rg.stdout):
        for ln in out.splitlines():
            k, _, v = ln.partition(" ")
            if k == "TREE_OPENED":
                opened.append(v)
            elif k.isupper():
                vals[k] = v
    vals["TREE_OPENED"] = "[]" if opened == ["[]", "[]"] else " ".join(opened) or None
    # (the exit status FIRST, then the last stderr line that is not the course compiler's WARNING: a probe
    # the OOM killer took - soak 20261203-000616, the selfcheck's forks beside it - says "signal 9" rather
    # than ending on a stale-noocclude note that reads like the cause)
    for what, q in (("the probe", r), ("the composition's probe", rg)):
        why = [ln for ln in q.stderr.strip().splitlines() if ln and not ln.startswith("bbcourse: WARNING")][-1:]
        ok(q.returncode == 0, "%s ran (%s%s)" % (what,
           "exit 0" if q.returncode == 0 else "killed by signal %d - the OOM killer, if it is 9" % -q.returncode
           if q.returncode < 0 else "exit %d" % q.returncode, ": %s" % why[0] if why else ""))
    ok(vals.get("ROOT") == os.path.join(b, "data"), "the compiler's ROOT is the bundle's data/ (%s)" % vals.get("ROOT"))
    ok(vals.get("ROUNDTRIP") == "True", "MILL read and written byte for byte")
    ok(vals.get("CELLS", "0").isdigit() and int(vals.get("CELLS", "0")) > 100, "MILL lays out (%s cells)"
       % vals.get("CELLS"))
    ok(vals.get("PICTURE") == "0" and os.path.isfile(os.path.join(b, "pic", "owners.bin")), "MILL's picture drawn")
    ok(vals.get("CHECK") == "0", "MILL's full check passes")
    ok(vals.get("PATHWAY") == "0", "the pathway lays out from data/Makefile's course list")
    ok(vals.get("ROLL") == "110 (320, 200)", "Test Roll plays MILL 120 frames (110 steps) and draws a frame (%s)"
       % vals.get("ROLL"))
    ok(vals.get("GAME") == "0" and vals.get("GAMEBIN") == os.path.join(b, "bbgame-bin"),
       "bbgame.py composed BONANZA.O88 from the zip's bbgame-bin/ (%s)" % vals.get("GAME"))
    g = os.path.join(b, "game.o88")
    ok(os.path.isfile(g) and open(g, "rb").read() == open(os.path.join(TREE, "build", "bonanza.o88"), "rb").read(),
       "the shipped list composed in the zip is build/bonanza.o88 byte for byte")
    ok(vals.get("TREE_OPENED") == "[]", "nothing read from the tree (%s)" % vals.get("TREE_OPENED", "")[:200])
with tempfile.TemporaryDirectory() as t:
    z2 = os.path.join(t, "again.zip")
    subprocess.run([sys.executable, os.path.join(TREE, "tools", "bbeditbundle.py"), z2], check=True,
                   capture_output=True)
    ok(open(z2, "rb").read() == open(ZIP, "rb").read(), "two zips from the same tree are the same bytes")
print("bbeditbundle: %s" % ("%d failed" % len(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
