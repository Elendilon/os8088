#!/usr/bin/env python3
"""SPEC.md 137.58.81 and 137.58.82, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedfork.py COURSE.bbc MAIN_POINT     (exit 1 on a failure)

COURSE has a main route of more than MAIN_POINT points.  1. "Branch from here" on main point MAIN_POINT writes the
branch's first point with `from MAIN_POINT`, the plan draws its points and its fork, and the words name that point;
2. a main point inserted before the fork renumbers `from` (one undo step), and removing it renumbers it back;
3. New branch with a main point selected: the first Ctrl-clicked point (anywhere) takes `from` that point; with no
main point selected the first point is refused; 4. the compile forks the branch where `from` says."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedfork")
course, K = sys.argv[1], int(sys.argv[2])
shutil.copy(course, os.path.join(OUT, "c.bbc"))
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbcourse as B  # noqa: E402
import bbedit as W  # noqa: E402
from tkinter import simpledialog  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


def froms(app, b):
    return [st.code for st in app.doc.statements() if st.kind == "way" and "branch" in st.toks and b in st.toks]


app = W.App(os.path.join(OUT, "c.bbc"))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
app.view.set("plan")
app._view_changed()
mains = [w for w in app._ways() if w[3] is None]
# 1. Branch from here
app.select(mains[K - 1][0])
app.route_fork(mains[K - 1][0], name="TFORK")
settle(r, 0.4)
code = froms(app, "TFORK")
chk("Branch from here on main point %d writes `from %d`: %s" % (K, K, code), code and code[0].endswith("from %d" % K))
app.route_add((mains[K - 1][1] + 1, mains[K - 1][2]))
settle(r, 0.3)
app.show_route.set(True)
app.route_branch.set("TFORK")
app.zoom = 1.0                                  # (numbers are drawn from a cell of 10 px up)
app._redraw()
settle(r, 0.4)
words, doubt = app.branch_where("TFORK")
chk("the words name point %d, no doubt: %s" % (K, words), ("point %d " % K) in words and not doubt)
texts = [app.cv.itemcget(i, "text") for i in app.cv.find_all() if app.cv.type(i) == "text"]
chk("the plan draws 'fork %d' and the branch's numbered points (%d points: %s)" % (
    K, len(froms(app, "TFORK")), sorted(set(t for t in texts if t in ("1", "2")))),
    ("fork %d" % K) in texts and texts.count("2") >= 2 and len(froms(app, "TFORK")) == 2)
# 2. a main point inserted before the fork renumbers it; removed, back
n0 = len(app.doc.undo_stack)
ln = app._edit(app.doc.insert, "way %d %d" % mains[0][1:3], after=mains[0][0], label="t")
settle(r, 0.3)
code = froms(app, "TFORK")
chk("a main point inserted before it renumbers the fork to %d in one undo step: %s" % (K + 1, code[0]),
    code[0].endswith("from %d" % (K + 1)) and len(app.doc.undo_stack) == n0 + 1)
app.undo()
settle(r, 0.3)
chk("...and undo puts it back to %d" % K, froms(app, "TFORK")[0].endswith("from %d" % K))
# 3. New branch with a main point selected / with none
simpledialog.askstring = lambda *a, **kw: "TNEW"
app.select(mains[1][0])
app.route_branch.set(W.NEW_BRANCH)
app._branch_chosen()
app.route_add((mains[2][1], mains[2][2]))
settle(r, 0.3)
code = froms(app, "TNEW")
chk("New branch with main point 2 selected: its first point takes `from 2`: %s" % code, code and code[0].endswith("from 2"))
errs = []
app._error = lambda m: errs.append(m)
app.select(None)
simpledialog.askstring = lambda *a, **kw: "TNONE"
app.route_branch.set(W.NEW_BRANCH)
app._branch_chosen()
app.route_add((mains[1][1] + 2, mains[1][2] + 2))
settle(r, 0.3)
chk("New branch with no main point selected: the first point off the route is refused, saying why",
    not froms(app, "TNONE") and errs and "starts from a main route point" in errs[-1])
# 4. the compile forks where `from` says
c = B.compile_course(app.doc.text(), "c.bbc", occluders=False, strict=B.KIT_LAX)
tiles = [t for t, _l in B._branch_ways(c, "TFORK")]
main = [t for t, _l in c.src.ways]
chk("the compile's branch route follows the main route to point %d, then the branch" % K,
    tiles[:K] == main[:K] and c.branch_from.get("TFORK") == K)
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
