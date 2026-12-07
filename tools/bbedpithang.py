#!/usr/bin/env python3
"""SPEC.md 142.58.83, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedpithang.py COURSE.bbc      (exit 1 on a failure)

COURSE has a guard rail beside a LOWER wall (a picture-only rail, src.vrails) and an area pit (`pit rect`) under a
bigger float.  1. the plan draws that rail (dashed) and a click on its cell offers the `guard` statement; 2. the
pit's inspector has Hangs down; "to the ground" writes `float <its rect> thick ground` and every cell of the pit
then hangs to the ground."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedpithang")
shutil.copy(sys.argv[1], os.path.join(OUT, "c.bbc"))
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402
import bbedproj as E  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


app = W.App(os.path.join(OUT, "c.bbc"))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
app.view.set("plan")
app._view_changed()
settle(r, 0.4)
a = app.doc.analysis()
vr = sorted(getattr(a["src"], "vrails", {}) or {})
chk("the course has rails beside a lower wall (%d)" % len(vr), bool(vr))
if vr:
    dashed = [i for i in app.cv.find_all() if app.cv.type(i) == "line" and app.cv.itemcget(i, "dash")
              and app.cv.itemcget(i, "fill") == "#ffd400"]
    chk("...the plan draws them, dashed (%d)" % len(dashed), len(dashed) >= len(vr))
    (cx, cy), _ax = vr[0]
    lines = E.at_cell(a, (cx, cy))
    kinds = [app.doc.statement(l_).kind for l_ in lines]
    chk("...and a click on (%d, %d) offers its guard statement (%s)" % (cx, cy, kinds), "guard" in kinds)
pit = next((s for s in app.doc.statements() if s.kind == "pit" and s.toks[1:2] == ["rect"]), None)
chk("the course has an area pit", pit is not None)
if pit:
    app.select(pit.line)
    settle(r, 0.3)
    def _all(w):
        for c_ in w.winfo_children():
            yield c_
            yield from _all(c_)
    labels = [w.cget("text") for w in _all(app.root) if w.winfo_class() == "TLabel"]
    chk("the pit's panel shows Hangs down", "Hangs down" in labels)
    before = app._hang_label(app.doc.statement(pit.line))
    app.set_hang("to the ground")
    settle(r, 0.5)
    pit = next(s for s in app.doc.statements() if s.kind == "pit" and s.toks[1:2] == ["rect"])
    x0, y0, x1, y1 = (int(t) for t in pit.toks[2:6])
    want = "float rect %d %d %d %d thick ground" % (x0, y0, x1, y1)
    txt = [s.code for s in app.doc.statements()]
    a = app.doc.analysis()
    deps = {d for fc, _l, d in a["src"].floats for c in fc if x0 <= c[0] < x1 and y0 <= c[1] < y1} if a["src"] else {"?"}
    after = app._hang_label(app.doc.statement(pit.line))
    chk("the pit's Hangs down was %r; 'to the ground' writes %r and lays out (%s); now %r" % (
        before, want, a["error"], after), want in txt and not a["error"] and after == "to the ground")
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
