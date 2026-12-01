#!/usr/bin/env python3
"""SPEC.md 137.58.78, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedartdrag.py [COURSE.bbc]      (exit 1 on a failure; HOP by default)

1. the Iso picture of a play course comes WITHOUT its art, and the window's own painting of the art over it is
   pixel for pixel the game's picture (both cards) - the compile with the art in;
2. an art DRAGGED in Iso by (12, 5) picture pixels moves its `art` statement by exactly that, starts NO new
   picture job, and the picture shown has it at the new place at once;
3. a press on the art already picked, let go without moving, picks what is under it (the old click), and a
   non-art edit still draws a new picture."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedartdrag")
course = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "apps/bonanza/courses/hop.bbc")
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbcourse as B  # noqa: E402
import bbedit as W  # noqa: E402
import bbedjob as J  # noqa: E402
from PIL import Image  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


class Ev(object):
    def __init__(self, x, y):
        self.x, self.y, self.state = x, y, 0


def wait_pic(app, r, text):
    t = time.time() + 600
    while time.time() < t and not (app.pic and app.pic["text"] == text and not (app.pic_job and app.pic_job.running)):
        settle(r, 0.5)
    return bool(app.pic and app.pic["text"] == text)


shutil.copy(course, OUT)
app = W.App(os.path.join(OUT, os.path.basename(course)))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
app.view.set("iso")
app._view_changed()
chk("the picture is drawn", wait_pic(app, r, app.doc.text()))
meta = app.pic["meta"]
chk("...without the art: the window paints it (art_live)", bool(meta.get("art_live")))

# 1. the window's art over the art-less picture == the game's picture with it
with open(app.doc.path) as f:
    c = B.compile_course(f.read(), app.doc.path, occluders=False, strict=B.KIT_LAX)
pal = J.palette(c.src)
want = Image.new("RGB", (c.width, c.lines))
want.putdata([pal[v] for row in c.pic for v in row])
hw = Image.new("RGB", (c.width * 2, c.lines))
hd = []
for y, row in enumerate(c.pic):
    for x, v in enumerate(row):
        pr = B.herc_pair(v, y, x)
        hd += [(255,) * 3 if pr & 2 else (0,) * 3, (255,) * 3 if pr & 1 else (0,) * 3]
hw.putdata(hd)
got = app._art_paint(app.pic["cga"], False)
got_h = app._art_paint(app.pic["herc"], True)
chk("...and with the art painted it is the game's CGA picture, pixel for pixel",
    list(got.getdata()) == list(want.getdata()))
chk("...and the game's Hercules picture", list(got_h.getdata()) == list(hw.getdata()))
chk("...and without it, it is NOT (the art really was left out)", list(app.pic["cga"].getdata()) != list(want.getdata()))

# 2. drag the first art by (12, 5)
arts = app._arts()
ln, f, ax, ay, pix, aw, ah = arts[0]
k = app.iso_scale
px0 = sorted(pix)[len(pix) // 2]
cvx, cvy = (ax + px0[0] + 0.5) * k[0], (ay + px0[1] + 0.5) * k[1]
app.cv.xview_moveto(max(0.0, (cvx - 300) / float(app.cv.bbox("all")[2])))
app.cv.yview_moveto(max(0.0, (cvy - 200) / float(app.cv.bbox("all")[3])))
settle(r, 0.3)
sx, sy = cvx - app.cv.canvasx(0), cvy - app.cv.canvasy(0)
job0 = app.pic_job
app._press(Ev(sx, sy))
chk("a press on the art picks it (%s)" % f, app.sel == ln)
for t in range(1, 7):
    app._motion(Ev(sx + 12 * k[0] * t / 6.0, sy + 5 * k[1] * t / 6.0))
    settle(r, 0.05)
chk("...the dragged art is drawn under the pointer", len(app.cv.find_withtag("artdrag")) > 0)
app._release(Ev(sx + 12 * k[0], sy + 5 * k[1]))
settle(r, 1.0)
st = app.doc.statement(ln)
chk("...let go, its statement moved by (12, 5): %s" % " ".join(st.toks),
    (int(st.toks[2]), int(st.toks[3])) == (ax + 12, ay + 5))
chk("...with NO new picture job", app.pic_job is job0 and not app.pic_after)
chk("...and the picture is current at once (no 'updating')", app.pic["text"] == app.doc.text())
shown = app._art_paint(app.pic["cga"], False).load()
ink = app._art_inks(f)
pal_ = [tuple(v) for v in meta["pal"]]
chk("...and the art shows at its new place", all(shown[ax + 12 + x, ay + 5 + y] == pal_[v] for (x, y), v in ink.items()))

# 3. a click (no move) on the picked art picks what is under it; a real edit draws a new picture
app.select(ln)
app.last_click = None
cell0 = app._cell_at(Ev(sx + 12 * k[0], sy + 5 * k[1]))
app._press(Ev(sx + 12 * k[0], sy + 5 * k[1]))
app._release(Ev(sx + 12 * k[0], sy + 5 * k[1]))
settle(r, 0.3)
chk("a click on the picked art picks what is under it (line %s)" % app.sel,
    cell0 is None or app.sel != ln)
app.undo()
settle(r, 0.5)
chk("undo puts the art back with no picture job either", app.pic_job is job0 and app.pic["text"] == app.doc.text()
    and (int(app.doc.statement(ln).toks[2]), int(app.doc.statement(ln).toks[3])) == (ax, ay))
n = app._edit(app.doc.insert, "# a comment line", label="t")
settle(r, 1.0)
chk("a non-art edit still draws a new picture", app.pic_after is not None or app.pic_job is not job0)
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
