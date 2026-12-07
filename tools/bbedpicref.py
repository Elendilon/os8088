#!/usr/bin/env python3
"""SPEC.md 142.58.71 and 142.27.2.3, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedpicref.py COURSE_REFUSED.bbc COURSE_OK.bbc HALF_X HALF_Y   (exit 1 on a failure)

1. a course whose PICTURE is refused (the full check passes - it does not cut the lanes) lists the refusal with
   the problems, and the Iso view says it instead of "drawing";
2. on COURSE_OK, "Hangs down" 0.25 units on the floor piece at HALF_X HALF_Y (a half tile whose only front face is
   against a FLOATING neighbour) writes its `float ... thick 0.25` and keeps it (it used to be refused as
   floating nothing, and the edit undone)."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedpicref")
refused, okc, hx, hy = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
for f in (refused, okc):
    shutil.copy(f, OUT)
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


# 1. the refused picture
app = W.App(os.path.join(OUT, os.path.basename(refused)))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
app.view.set("iso")
app._view_changed()
t = time.time() + 300
while time.time() < t and not (app.pic_err and app.pic_err[0] == app.doc.text()):
    settle(r, 0.5)
err = app.pic_err[1] if app.pic_err else None
chk("the picture job is refused (%s)" % (err or "")[:90], bool(err))
settle(r, 0.5)
rows = [app.probs.item(i, "text") for i in app.probs.get_children()]
chk("...and the refusal is listed with the problems", bool(err) and any(err[:60] in x for x in rows))
texts = [app.cv.itemcget(i, "text") for i in app.cv.find_all() if app.cv.type(i) == "text"]
chk("...and the Iso view says it, not 'drawing'", any("cannot be drawn" in x for x in texts)
    and not any("Drawing the game's picture" in x for x in texts))
r.destroy()

# 2. Hangs down on the half tile
app = W.App(os.path.join(OUT, os.path.basename(okc)))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
st = next((s for s in app.doc.statements() if s.kind == "floor" and " ".join(s.toks[:3]) != "floor rect"
           and "tile %d %d" % (hx, hy) in " ".join(s.toks)), None)
chk("the half tile at %d, %d is found (%s)" % (hx, hy, " ".join(st.toks) if st else None), st is not None)
if st:
    app.select(st.line)
    settle(r, 0.3)
    app.set_hang("0.25 units")
    settle(r, 0.5)
    txt = "\n".join(" ".join(s.toks) for s in app.doc.statements())
    chk("Hangs down 0.25 writes its float and keeps it", "float tile %d %d thick 0.25" % (hx, hy) in txt)
    chk("...and the course lays out (%s)" % app.doc.analysis()["error"], not app.doc.analysis()["error"])
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
