#!/usr/bin/env python3
"""SPEC.md 141.58.70: a floor's guard rails follow it when it is RESIZED (and, as before, when it is moved) -
driven through the REAL window (the canvas's own press, motion and release on a resize handle and on the floor),
so it needs a Python with Tk and a display:

    xvfb-run -a python3 tools/bbedrailresize.py      (exit 1 on a failure)

FIRST's copy is given rails: the plateau A (`floor rect 3 4 7 7`) a front strip and a west strip, a floor of its
own with a rail over the whole of it, one on its east strip and one tile in its middle, and floor C a rail that
belongs to C alone."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedrr")
src = open(os.path.join(ROOT, "apps", "bonanza", "courses", "first.bbc")).read()
RAILS = ("guard rect 3 6 7 7 side +y\n"         # A's front edge strip
         "guard rect 3 4 4 7 side -x\n"         # A's west edge strip
         "floor rect 20 10 23 13 flat 0\n"      # D, a floor of its own
         "guard rect 20 10 23 13\n"             # ... railed all round
         "guard rect 22 10 23 13 side +x\n"     # ... its east strip
         "guard tile 21 11 side +y\n"           # ... and one tile in its middle
         "guard rect 11 6 13 7 side +y\n"       # C's: no part of A or D
         "floor rect 17 10 20 13 flat 1\n"      # E, beside D to its west (a unit up: not rejoined)
         "guard rect 18 10 22 11 side -y\n")    # one rail along E's and D's north edges
open(os.path.join(OUT, "first.bbc"), "w").write(src.rstrip("\n") + "\n" + RAILS)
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


def line_of(code):
    return next((s.line for s in app.doc.statements() if " ".join(s.toks) == code), None)


def guards():
    return sorted(" ".join(s.toks) for s in app.doc.statements() if s.kind == "guard")


def px(cx, cy):
    c = app.cv
    return int(cx - c.canvasx(0)), int(cy - c.canvasy(0))


def press_drag(a, b):
    """press at canvas pixel A, drag to B, let go (the canvas's own events)"""
    c = app.cv
    c.focus_force()
    c.event_generate("<Button-1>", x=a[0], y=a[1])
    settle(0.05)
    c.event_generate("<B1-Motion>", x=(a[0] + b[0]) // 2, y=(a[1] + b[1]) // 2, state=0x100)
    settle(0.05)
    c.event_generate("<B1-Motion>", x=b[0], y=b[1], state=0x100)
    settle(0.2)
    c.event_generate("<ButtonRelease-1>", x=b[0], y=b[1])
    settle(0.2)


def resize(code, handle, gx, gy):
    """select the ground CODE, then drag its HANDLE to the grid line (GX, GY)"""
    app.select(line_of(code))
    settle()
    rz = app._resizable()
    h = next((p for n, *p in app._handles(rz[2]) if n == handle), None) if rz else None
    if not h:
        chk("%s has a %s handle" % (code, handle), False)
        return
    press_drag(px(*h), px(*app._cpx(gx, gy)))


def cell(x, y):
    return px(*app._cpx(x + .5, y + .5))


settle(0.8)
app.view.set("plan")
app._fit()
settle(0.3)
t0 = app.doc.text()
g0 = guards()
C = "guard rect 11 6 13 7 side +y"

# 1. A's south edge dragged down a row: the front strip goes down with it, the west strip lengthens to the new
# depth, C's rail is left alone - ONE undo step
n0 = len(app.doc.undo_stack)
resize("floor rect 3 4 7 7 flat 4", "s", 5, 8)
g = guards()
chk("A was resized to 4 x 4", line_of("floor rect 3 4 7 8 flat 4") is not None)
chk("A's front rail followed its south edge (%s)" % g, "guard rect 3 7 7 8 side +y" in g
    and "guard rect 3 6 7 7 side +y" not in g)
chk("A's west rail lengthened along its west edge", "guard rect 3 4 4 8 side -x" in g)
chk("C's rail was left alone", C in g)
chk("one undo step", len(app.doc.undo_stack) == n0 + 1)
chk("the status line says the rails went with it", "guard rails" in app._status_full)
app.undo()
settle()
chk("one Undo takes it back", app.doc.text() == t0)

# 2. A's east edge dragged in two columns: the front strip shortens with it, the west strip is not touched
resize("floor rect 3 4 7 7 flat 4", "e", 5, 5)
g = guards()
chk("A was narrowed to 2 x 3", line_of("floor rect 3 4 5 7 flat 4") is not None)
chk("A's front rail shortened to the new width (%s)" % g, "guard rect 3 6 5 7 side +y" in g)
chk("A's west rail kept", "guard rect 3 4 4 7 side -x" in g)
chk("no rail left on the cells A gave up", not any(s for s in g if s.startswith("guard rect 3 6 7")))
app.undo()
settle()

# 3. D grown from its south-east corner: the rail over the whole of it takes its new shape, the east strip goes
# to the new east edge at the new depth, the middle tile stays
resize("floor rect 20 10 23 13 flat 0", "se", 25, 14)
g = guards()
chk("D was grown to 5 x 4", line_of("floor rect 20 10 25 14 flat 0") is not None)
chk("the rail over the whole of D took its new shape (%s)" % g, "guard rect 20 10 25 14" in g)
chk("D's east rail moved to its new east edge", "guard rect 24 10 25 14 side +x" in g)
chk("the middle tile stayed", "guard tile 21 11 side +y" in g)
app.undo()
settle()

# 4. D shrunk from its east edge to one column: the middle tile, now off D, is taken out - never left on blank
# cells - and the east strip comes in to the new edge
resize("floor rect 20 10 23 13 flat 0", "e", 21, 11)
g = guards()
chk("D was narrowed to 1 x 3", line_of("floor rect 20 10 21 13 flat 0") is not None)
chk("the middle tile, now off D, was taken out (%s)" % g, not any("21 11" in s for s in g))
chk("the east rail came in with the east edge", "guard rect 20 10 21 13 side +x" in g)
chk("the whole rail shrank with D", "guard rect 20 10 21 13" in g)
chk("C's rail was left alone again", C in g)
app.undo()
settle()
chk("the course is as it was", app.doc.text() == t0 and guards() == g0)

# 6. a rail reaching past D onto E: D's north edge dragged up a row - D's part follows the edge, E's part stays
resize("floor rect 20 10 23 13 flat 0", "n", 21, 9)
g = guards()
chk("D was resized to 3 x 4 northward", line_of("floor rect 20 9 23 13 flat 0") is not None)
chk("the shared rail's part on D followed D's north edge (%s)" % g, "guard rect 20 9 22 10 side -y" in g)
chk("...its part on E stayed on E", "guard rect 18 10 20 11 side -y" in g and
    "guard rect 18 10 22 11 side -y" not in g)
app.undo()
settle()
chk("one Undo takes it back", app.doc.text() == t0)

# 5. a MOVE: D dragged one cell along x - its rails ride with it (141.58.34), C's stay
app.select(line_of("floor rect 20 10 23 13 flat 0"))
settle()
press_drag(cell(20, 10), cell(21, 10))
g = guards()
chk("D moved one cell along x", line_of("floor rect 21 10 24 13 flat 0") is not None)
chk("its rails rode with it (%s)" % g, "guard rect 21 10 24 13" in g and "guard rect 23 10 24 13 side +x" in g
    and "guard tile 22 11 side +y" in g)
chk("C's rail stayed", C in g)
app.undo()
settle()
chk("the course is as it was at the end", app.doc.text() == t0)

r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
