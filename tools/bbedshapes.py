#!/usr/bin/env python3
"""SPEC.md 141.58.76: AREA pits and humps in the course builder, driven through the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedshapes.py      (exit 1 on a failure)

On a small course (one plate): the Add button over areas 2 x 2 to 16 x 3 lays
a `pit rect` and a `hump rect` with no error and no warning (the depth or height one the area takes); the
inspector's typed Depth (past what the area takes: laid at its max, one `shape` warning), its Hole (none), a
hump's Height; a corner dragged on the plan resizes it (a 2 x 5 ridge turned 5 x 2); an OLD pit and hump made area
ones with one click (the same cells); and a course refused on a pit still draws its plan and lets the pit be
selected and mended."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedshapes")
SRC = os.path.join(OUT, "plate.bbc")
with open(SRC, "w") as f_:                       # (a small course: one plate with room for a 16 x 10 shape)
    f_.write('course PLATE "Plate"\nwidth 128\norigin 352\nfloor rect 20 3 40 17 flat 0\nstart 21 4\n'
             'goal tile 39 16 flat 0\n')
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

app = W.App(SRC)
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


def last(kind):
    return [s for s in app.doc.statements() if s.kind == kind][-1]


def on_line(ln):
    a = app.doc.analysis()
    return a["error"], [w["msg"] for w in a["warnings"] if w.get("line") == ln]


def widgets(root, cls):
    out = []
    for w in root.winfo_children():
        if isinstance(w, cls):
            out.append(w)
        out += widgets(w, cls)
    return out


class Ev(object):
    def __init__(self, x, y):
        self.x, self.y = x, y


def ev_at(cx, cy):
    """an event at the cell corner (CX, CY) of the plan"""
    px, py = app._cpx(cx, cy)
    return Ev(px - app.cv.canvasx(0), py - app.cv.canvasy(0))


settle(0.8)
app.view.set("plan")
app._view_changed()
settle(0.3)
base = app.doc.text()
chk("the course lays out to start with (%s)" % app.doc.analysis()["error"], not app.doc.analysis()["error"])

# 1. Add over areas of every shape: no error, no warning (the owner, 2026-12-01)
for kind, nm in (("pit", "Pit"), ("hump", "Hump")):
    app.part = next(i for _g, its in W.PALETTE for i in its if i[0] == nm)
    for w, h in ((2, 2), (2, 5), (3, 3), (5, 2), (7, 4), (10, 10), (16, 3)):
        app.select(None)
        app.area = (22, 4, 22 + w - 1, 4 + h - 1)
        app._fill_add()
        app.add_btn.invoke()
        settle(0.2)
        st = last(kind)
        ok = st.toks[:6] == [kind, "rect", "22", "4", str(22 + w), str(4 + h)]
        err, warns = on_line(st.line)
        chk("Add %s over %d x %d: %s - no error, no warning%s" % (nm, w, h, st.code, (": " + (err or "") + " "
                                                                                     + " ".join(warns))
                                                                 if err or warns else ""),
            ok and not err and not warns)
        app.doc.set_text(base)
        settle(0.1)

# 2. the inspector: a pit's typed depth past its area's max, its hole; a hump's height
app.part = next(i for _g, its in W.PALETTE for i in its if i[0] == "Pit")
app.select(None)
app.area = (22, 4, 27, 9)                        # 6 x 6
app._fill_add()
app.add_btn.invoke()
settle(0.3)
st = last("pit")
app.select(st.line)
settle(0.3)
mx = app.shapes.dmax_l.cget("text") if getattr(app.shapes, "dmax_l", None) else ""
chk("the pit's inspector shows the most its area takes (%s)" % mx, mx.startswith("max ") and mx.endswith(" px"))
sb = app.shapes.dmax_l.master.winfo_children()[0]
sb.set("60")
sb.focus_force()
settle(0.1)
sb.event_generate("<Return>")
settle(0.2)
app.shapes.try_draft()
settle(0.3)
st = app.doc.statement(st.line)
err, warns = on_line(st.line)
chk("typed 60 px and Try it: written (%s), laid at its max with ONE warning naming both (%s)" % (
    st.code, " | ".join(warns)), "depth 60" in st.code and not err and len(warns) == 1
    and "asked for 60 px" in warns[0] and "laid %s" % mx[4:] in warns[0])
app.select(st.line)
settle(0.2)
cb = [c for c in widgets(app.shapes.form, app.ttk.Combobox) if list(c.cget("values"))[:1] == ["none"]]
chk("the pit's Hole box offers none and the holes its area holds (%s)" % (list(cb[0].cget("values")) if cb else None,),
    bool(cb))  # noqa
if cb:
    cb[0].set("none")
    cb[0].event_generate("<<ComboboxSelected>>")
    settle(0.2)
    app.shapes.try_draft()
    settle(0.3)
    st = app.doc.statement(st.line)
    chk("Hole none: %s, and no hole cell is void" % st.code, st.code.endswith("hole none") and
        all((x, y) in app.doc.analysis()["cells"] for x in range(22, 28) for y in range(4, 10)))
app.doc.set_text(base)
settle(0.1)

# 3. a hump's corner dragged on the plan: a 2 x 5 ridge along y made 5 x 2, along x
app.part = next(i for _g, its in W.PALETTE for i in its if i[0] == "Hump")
app.select(None)
app.area = (22, 4, 23, 8)
app._fill_add()
app.add_btn.invoke()
settle(0.3)
st = last("hump")
app.select(st.line)
settle(0.3)
app.shapes.press(ev_at(24, 9), 2)
app.shapes.motion(ev_at(27, 6))
app.shapes.release(ev_at(27, 6))
settle(0.2)
app.shapes.try_draft()
settle(0.3)
st = app.doc.statement(st.line)
err, warns = on_line(st.line)
chk("the hump's far corner dragged: %s - turned along x, no error or warning" % st.code,
    st.toks[2:6] == ["22", "4", "27", "6"] and not err and not warns)
app.shapes.press(ev_at(24.5, 5), 4)                # its middle: moved 3 cells along y
app.shapes.motion(ev_at(24.5, 8))
app.shapes.release(ev_at(24.5, 8))
settle(0.2)
app.shapes.try_draft()
settle(0.3)
st = app.doc.statement(st.line)
chk("its middle dragged moves it: %s" % st.code, st.toks[2:6] == ["22", "7", "27", "9"])
hv = app.shapes.dmax_l.master.winfo_children()[0]
hv.set("9")
hv.focus_force()
settle(0.1)
hv.event_generate("<Return>")
settle(0.2)
app.shapes.try_draft()
settle(0.3)
st = app.doc.statement(st.line)
chk("its Height typed 9: %s, no error or warning" % st.code, st.code.endswith("height 9")
    and on_line(st.line) == (None, []))
app.doc.set_text(base)
settle(0.1)

# 4. OLD pit and hump made area ones, one click each
for old, want in (("pit 26 12 0 radius 3 depth 16", "pit rect 23 9 29 15 0 depth 16"),
                  ("hump 33 8 0 along x 3 height 8", "hump rect 32 7 37 9 0 height 8")):
    app.doc.set_text(base + old + "\n")
    settle(0.2)
    st = last(old.split()[0])
    app.select(st.line)
    settle(0.3)
    bt = [b for b in widgets(app.shapes.form, app.ttk.Button) if b.cget("text").startswith("Make it an area")]
    chk("an old %s offers 'Make it an area %s'" % (old.split()[0], old.split()[0]), bool(bt))
    if bt:
        bt[0].invoke()
        settle(0.2)
        app.shapes.try_draft()
        settle(0.3)
        st = app.doc.statement(st.line)
        chk("...one click and Try it: %s, the course lays out" % st.code, st.code == want
            and on_line(st.line) == (None, []))

# 5. a course refused on a pit still draws, and the pit is selected and mended
app.doc.set_text(base + "pit rect 22 4 28 10 0 depth 16\nhump rect 26 8 30 12 0\n")
settle(0.3)
a = app.doc.analysis()
chk("two shapes on one cell are refused (%s)" % a["error"], bool(a["error"]) and "laid by this" in a["error"])
app._redraw()
settle(0.3)
chk("...and the plan still draws (%d items)" % len(app.cv.find_all()), len(app.cv.find_all()) > 50)
st = last("hump")
app.select(st.line)
settle(0.3)
chk("...and the refused hump is selected with its inspector (%s)" % app.ins_title.cget("text"),
    app.shapes.active() and app.shapes.form is not None and app.shapes.form.winfo_exists())
app.shapes.press(ev_at(28, 10), 4)
app.shapes.motion(ev_at(32, 10))
app.shapes.release(ev_at(32, 10))
settle(0.2)
app.shapes.try_draft()
settle(0.3)
st = app.doc.statement(st.line)
chk("...dragged clear of the pit: %s, the course lays out (%s)" % (st.code, app.doc.analysis()["error"]),
    st.toks[2:6] == ["30", "8", "34", "12"] and not app.doc.analysis()["error"])
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
