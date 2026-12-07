#!/usr/bin/env python3
"""SPEC.md 142.58.67: an occluder record's cells, a tick each - the record's "Don't hide the ball here" takes only
the cells left ticked, not every cell the record hides the ball in.  Driven through the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbednoocpick.py      (exit 1 on a failure)

FIRST, its occluder overlay shown: the first record whose cells (not the start's or a route point's) are two or
more, selected alone and then with another; one cell unticked; the button; the course's noocclude cells read back."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbednoocpick")
shutil.copy(os.path.join(ROOT, "apps", "bonanza", "courses", "first.bbc"), OUT)
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

app = W.App(os.path.join(OUT, "first.bbc"))
r = app.root
r.geometry("1366x768")
fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


def noocc():
    a = app.doc.analysis()
    src = a["src"]
    return {tuple(c) for cs, _ln in (src.noocc if src is not None else ()) for c in cs}


settle(0.8)
t0 = app.doc.text()
app.view.set("iso")
app._view_changed()
app.occ.show.set(True)
app.occ.toggled()
t = time.time() + 240
while time.time() < t and (app.occ.data is None or app.pic is None):
    settle(0.5)
chk("the occluder overlay has its records", app.occ.data is not None)
play = app.doc.in_play()
recs = app.occ.recs() if app.occ.data is not None else {}
pick = [k for k, rec in enumerate(recs) if len([c for c in rec["needs"] if tuple(c) not in play]) >= 2]
chk("a record hides the ball in two or more cells (%d such)" % len(pick), bool(pick))


def run(sel, what):
    app.occ.sel = sel
    app.sel, app.sels, app.area = None, [], None
    app._fill_inspector()
    settle(0.3)
    boxes = [w for f in app.ins_body.winfo_children() if isinstance(f, app.ttk.Frame)
             for w in f.winfo_children() if isinstance(w, app.ttk.Checkbutton)]
    btn = [w for w in app.ins_body.winfo_children() if isinstance(w, app.ttk.Button)
           and w.cget("text").startswith("Don't hide the ball here")]
    chk("%s: a tick a cell (%d) and the button (%s)" % (what, len(boxes), btn[0].cget("text") if btn else None),
        len(boxes) >= 2 and len(btn) == 1 and "(noocclude %d cells)" % len(boxes) in btn[0].cget("text"))
    if len(boxes) < 2 or not btn:
        return
    off = boxes[0].cget("text")
    boxes[0].invoke()                                   # (untick the first cell)
    settle(0.2)
    chk("%s: unticking one says one fewer (%s)" % (what, btn[0].cget("text")),
        "(noocclude %d cell" % (len(boxes) - 1) in btn[0].cget("text"))
    before = noocc()
    btn[0].invoke()
    settle(0.5)
    got = noocc() - before
    x, y = (int(v) for v in off.split(", "))
    chk("%s: the button nooccludes the %d ticked cells and not the unticked (%s): %d new" % (
        what, len(boxes) - 1, off, len(got)), len(got) == len(boxes) - 1 and (x, y) not in got)
    app.undo()
    settle(0.3)


if pick:
    run(("rec", pick[0]), "one record")
    if len(pick) > 1:
        run(("recs", frozenset(pick[:2])), "two records")
chk("the course is as it was", app.doc.text() == t0)
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
