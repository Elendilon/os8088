#!/usr/bin/env python3
"""SPEC.md 137.58.65: ART in the builder - an `art` statement picked by its pixels in the Iso view, outlined, its
file and X / Y in the inspector, nudged, deleted, and added from the parts list - driven through the REAL window
(the canvas's own press, the inspector's own buttons), so it needs a Python with Tk and a display:

    xvfb-run -a python3 tools/bbedart.py [--shots DIR]      (exit 1 on a failure)

FIRST is the course (small: its picture is a few seconds); the art is one the courses folder already has."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedart")
shutil.copy(os.path.join(ROOT, "apps", "bonanza", "courses", "first.bbc"), OUT)
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
ART = "down_sign.bba"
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


def shot(name):
    if not SHOTS:
        return
    os.makedirs(SHOTS, exist_ok=True)
    settle(0.3)
    subprocess.call(["import", "-window", "root", "-crop", "%dx%d+%d+%d" % (
        r.winfo_width(), r.winfo_height(), r.winfo_rootx(), r.winfo_rooty()), os.path.join(SHOTS, name)])


def picture():
    """wait for the Iso picture of the text as it stands"""
    t = time.time() + 180
    while time.time() < t and (app.pic is None or app.pic.get("text") != app.doc.text()
                               or (app.pic_job and app.pic_job.running)):
        settle(0.5)
    app._redraw()
    settle(0.3)


def click_pic(px, py):
    """a press and release on picture pixel (px, py) of the Iso view"""
    kx, ky = app.iso_scale
    c = app.cv
    c.xview_moveto(max(0.0, (px * kx - 200) / float(c.bbox("all")[2])))
    c.yview_moveto(max(0.0, (py * ky - 200) / float(c.bbox("all")[3])))
    settle(0.2)
    x, y = int(px * kx - c.canvasx(0) + kx / 2), int(py * ky - c.canvasy(0) + ky / 2)
    c.focus_force()
    c.event_generate("<Button-1>", x=x, y=y)
    settle(0.05)
    c.event_generate("<ButtonRelease-1>", x=x, y=y)
    settle(0.3)


settle(0.8)
t0 = app.doc.text()
pix, w, h = app._art_pixels(ART)
chk("the art reads (%d opaque pixels, %d x %d)" % (len(pix), w, h), len(pix) > 0)

# 1. the parts list's Art picture: the file chosen, centred on the target cell, selected
import tkinter.filedialog as FD  # noqa: E402
FD.askopenfilename = lambda **kw: os.path.join(W.B.COURSE_DIR, ART)
app.view.set("iso")
app._view_changed()
picture()
app.area = (6, 5, 6, 5)
app.select(None)
app.add_part("Art picture")
settle(0.5)
art = [s for s in app.doc.statements() if s.kind == "art"]
chk("Art picture adds an `art` line naming the file (%s)" % [" ".join(s.toks) for s in art],
    len(art) == 1 and art[0].toks[1] == ART and "world" in art[0].toks[4:])    # (the world form, 137.58.89)
chk("...and selects it", bool(art) and app.sel == art[0].line)
ln = art[0].line if art else None

# 2. the inspector: its file, X and Y, and the nudges move it
names = [wd.cget("text") for wd in app.ins_body.winfo_children() if isinstance(wd, app.ttk.Label)]
chk("the inspector shows the picture file and X / Y (%s)" % [n for n in names if n][:6],
    "Picture file" in names and "Across (X)" in names and "Down (Y)" in names)
x0, y0 = int(art[0].toks[2]), int(art[0].toks[3])
btn = [b for f in app.ins_body.winfo_children() for b in f.winfo_children()
       if isinstance(b, app.ttk.Button) and b.cget("text") == "8 →"]
chk("a Nudge 8 right button", len(btn) == 1)
if btn:
    btn[0].invoke()
    settle(0.3)
st = app.doc.statement(app.sel) if app.sel else None
chk("Nudge 8 right moves it 8 picture pixels (%s)" % (" ".join(st.toks) if st else None),
    st is not None and st.kind == "art" and int(st.toks[2]) == x0 + 8 and int(st.toks[3]) == y0)

# 3. picked in Iso by its pixels (the topmost layer), outlined; a click elsewhere picks the course
picture()
st = app.doc.statement(app.sel)
ax, ay = next((a[2], a[3]) for a in app._arts() if a[0] == st.line)   # (the picture's pixels, 137.58.89)
app.select(None)
settle(0.2)
px, py = sorted(pix)[len(pix) // 2]
click_pic(ax + px, ay + py)
chk("a click on its pixel in Iso selects the art (line %s)" % app.sel,
    app.sel is not None and app.doc.statement(app.sel).kind == "art")
dash = [i for i in app.cv.find_all() if app.cv.type(i) == "rectangle" and app.cv.itemcget(i, "dash")]
chk("...and outlines it", bool(dash))
shot("art-picked.png")
click_pic(ax + px, ay + py)
chk("clicked again, what is under it is picked instead",
    app.sel is None or app.doc.statement(app.sel).kind != "art")

# 4. Delete removes it; the course is as it was
app.select(next(s.line for s in app.doc.statements() if s.kind == "art"))
settle(0.2)
app.delete()
settle(0.3)
chk("Delete removes the art", not any(s.kind == "art" for s in app.doc.statements()))
chk("the course is as it was", app.doc.text() == t0)

r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
