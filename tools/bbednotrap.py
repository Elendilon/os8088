#!/usr/bin/env python3
"""SPEC.md 137.58.66: NO TRAP's WARNING in the builder (137.14.4.1.6) - a course with a pit the ball cannot
climb out of BUILDS, Course > Check for softlocks lists its `notrap` warning in the problems list, and picking
that row lights where: every cell the search reached tinted, the edge it does not get past outlined red, the
start ringed - in the Plan view and on the Iso picture - with the warning's whole text in the bar under the list.
Driven through the REAL window (the menu's own check, the list's own selection), so it needs a Python with Tk
and a display:

    xvfb-run -a python3 tools/bbednotrap.py [--shots DIR] [--red]      (exit 1 on a failure)

--red breaks the feature on purpose (the picked warning lights nothing) and must FAIL."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbednotrap")
# a 6-cell pit (x 9 - 14) 8 units down across the only way to the goal: a rubber ball rolls in and never leaves
PIT = ('course PIT "Pit"\ntest\nwidth 96\norigin 320\nball rubber\n'
       'floor rect 4 10 22 14 flat 8\nfloor rect 9 10 15 14 flat 0\n'
       'start 5 11\ngoal rect 20 10 22 14 flat 8\n')
with open(os.path.join(OUT, "pit.bbc"), "w", newline="\n") as f:
    f.write(PIT)
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
if "--red" in sys.argv:                         # (the red arm: a picked NO TRAP warning lights nothing)
    W.App._draw_trap = lambda self, c, view: None
app = W.App(os.path.join(OUT, "pit.bbc"))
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


def shot(name):
    if not SHOTS:
        return
    os.makedirs(SHOTS, exist_ok=True)
    settle(0.3)
    subprocess.call(["import", "-window", "root", "-crop", "%dx%d+%d+%d" % (
        r.winfo_width(), r.winfo_height(), r.winfo_rootx(), r.winfo_rooty()), os.path.join(SHOTS, name)])


def tagged(tag):
    return [i for i in app.cv.find_withtag(tag)]


settle(0.8)
# 1. Course > Check for softlocks (NO TRAP) now: the course BUILDS, with the warning
if app.check_after:
    r.after_cancel(app.check_after)
    app.check_after = None
app.run_check(trap=True)
t = time.time() + 300
while time.time() < t and (app.check is None or app.check.get("text") != app.doc.text()
                           or (app.check_job and app.check_job.running)):
    settle(0.3)
res = (app.check or {}).get("result") or {}
ws = [w for w in res.get("warnings", []) if w.get("kind") == "notrap"]
chk("the softlock check BUILDS the course (ok %s, %s)" % (res.get("ok"), res.get("error", "")[:120]),
    res.get("ok") is True)
w0 = ws[0] if ws else {}
chk("...with one `notrap` warning from the start, rubber, %d cells reached, edge %s" % (
    len(w0.get("cells", ())), w0.get("edge")),
    len(ws) == 1 and w0.get("src") == [5, 11] and w0.get("ball") == "rubber" and w0.get("what") == "start"
    and [9, 11] in w0["cells"] and not any(x >= 15 for x, _y in w0["cells"])
    and w0.get("edge") == [[14, 10], [14, 11], [14, 12], [14, 13]])

# 2. the problems list shows it as a warning; picking it lights the cells in Plan and fills the bar
app.view.set("plan")
app._view_changed()
settle(0.3)
rows = [(iid, v) for iid, v in app.prob_rows.items() if ": NO TRAP: " in (v[2] or "")]
chk("the problems list has the NO TRAP row as a warning (%s)" % [app.probs.item(i, "text")[:70] for i, _v in rows],
    len(rows) == 1 and app.probs.item(rows[0][0], "tags") == ("warn",)
    and app.probs.item(rows[0][0], "text").startswith("warning"))
if rows:
    app.probs.selection_set(rows[0][0])
    settle(0.5)
    app._redraw()
    settle(0.3)
cells, edges, src = tagged("trapcell"), tagged("trapedge"), tagged("trapsrc")
chk("picking it lights the reached cells in Plan (%d tinted, %d edge, %d source)" % (len(cells), len(edges),
                                                                                    len(src)),
    len(cells) == len(w0.get("cells", ())) > 0 and len(edges) == 4 and len(src) == 1)
if cells:
    chk("...tinted in the reach ink, the edge red, the source yellow",
        app.cv.itemcget(cells[0], "fill") == W.TRAP_REACH_INK and app.cv.itemcget(edges[0], "outline") ==
        W.TRAP_EDGE_INK and app.cv.itemcget(src[0], "outline") == W.TRAP_SRC_INK)
bar = app.fix_l.cget("text")
chk("the bar under the list shows the warning's whole text (%r)" % bar[:90],
    bool(app.fixbar.winfo_manager()) and "NO TRAP: from the start at (5, 11) a rubber ball cannot reach the goal"
    in bar and "face floor it never reaches" in bar and "WARNING, not a refusal" in bar)
shot("notrap-plan.png")

# 3. ...and in Iso, on the picture
app.view.set("iso")
app._view_changed()
t = time.time() + 180
while time.time() < t and (app.pic is None or app.pic.get("text") != app.doc.text()
                           or (app.pic_job and app.pic_job.running)):
    settle(0.5)
app._redraw()
settle(0.3)
iso = tagged("trap")
chk("...and on the Iso picture (%d cell tops)" % len(iso), len(iso) == len(w0.get("cells", ())) + 1)
shot("notrap-iso.png")

# 4. a click on the plan elsewhere clears it
app.view.set("plan")
app._view_changed()
app.hl_trap = None
app._redraw()
settle(0.2)
chk("cleared, nothing is lit", not tagged("trap"))

r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
