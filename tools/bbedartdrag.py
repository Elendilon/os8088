#!/usr/bin/env python3
"""SPEC.md 137.58.78, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedartdrag.py [COURSE.bbc]      (exit 1 on a failure; HOP by default)

1. the Iso picture of a play course comes WITHOUT its art, and the window's own painting of the art over it is
   pixel for pixel the game's picture (both cards) - the compile with the art in;
2. an art DRAGGED in Iso by (12, 5) picture pixels moves its `art` statement by exactly that, starts NO new
   picture job, and the picture shown has it at the new place at once;
3. a press on the art already picked, let go without moving, picks what is under it (the old click), and a
   non-art edit still draws a new picture.

SPEC.md 137.58.87: on a course with an `art ... behind rails` (the owner's KEEP with its treasure room), that art
is the one dragged, and also: the picture job hands the window the rails' pixels (meta `rail_px`); every rail
pixel under the art is the rail's in the composite; while it is dragged no drawn piece of it covers a rail pixel;
and after the drag the composite is the game's picture of the moved course, pixel for pixel, the rails under its
new place still the rail's.

SPEC.md 137.58.88: on a course with an `art ... on WX WY` (the owner's KEEP with its treasure room standing on
cells), THAT art is the one dragged, and also: the picture job hands the window the depth (meta `depth`,
depth.bin); while it is dragged no drawn piece of it covers a pixel drawn in front of its cell; and after the drag
the composite is the game's picture of the moved course, pixel for pixel, on both cards."""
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


def composite_ok(app, c):
    """the window's art over the art-less picture == the game's picture of C, on both cards"""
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
    return (list(app._art_paint(app.pic["cga"], False).getdata()) == list(want.getdata()),
            list(app._art_paint(app.pic["herc"], True).getdata()) == list(hw.getdata()), want)


def rails_kept(app, ln, x, y, pix):
    """(rail pixels under the art LN placed at X, Y; how many of them show the art-less picture's pixel)"""
    rp = app._rail_px()
    shown, bare = app._art_paint(app.pic["cga"], False).load(), app.pic["cga"].load()
    under = [(x + ax, y + ay) for (ax, ay) in pix if (x + ax, y + ay) in rp]
    return len(under), sum(1 for p in under if shown[p] == bare[p])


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
ok_c, ok_h, want = composite_ok(app, c)
chk("...and with the art painted it is the game's CGA picture, pixel for pixel", ok_c)
chk("...and the game's Hercules picture", ok_h)
chk("...and without it, it is NOT (the art really was left out)", list(app.pic["cga"].getdata()) != list(want.getdata()))

# 2. drag an art by (12, 5): the first `on` one when the course has one (SPEC.md 137.58.88), else the first `behind
# rails` one (137.58.87), else the first
arts = app._arts()
behind = app._art_behind()
ln, f, ax, ay, pix, aw, ah = next((a for a in arts if app._art_front(a[0]) is not None),
                                  next((a for a in arts if a[0] in behind), arts[0]))
BEHIND = ln in behind
ON = app._art_front(ln) is not None
st0 = app.doc.statement(ln)
WORLD = app._art_world(st0)                      # SPEC.md 137.58.89: the form the line is written in, kept by a drag
tx, ty = int(st0.toks[2]), int(st0.toks[3])
if WORLD:
    chk("world: %s's line is in the world form, placed at its X Y + the picture's origin (%d, %d) -> (%d, %d)"
        % (f, meta["x0"], meta["y0"], ax, ay), (tx + meta["x0"], ty + meta["y0"]) == (ax, ay))
if ON:
    chk("on a cell: the picture job hands the window the depth (%d cells ranked) and %s stands on %s"
        % (len(meta["depth"]["rank"]), f, " ".join(st0.toks[st0.toks.index("on", 4) + 1:][:2])),
        bool(meta.get("depth")))
    fr_ = app._art_front(ln)
    n_ = sum(1 for (x, y) in pix if fr_(ax + x, ay + y))
    chk("on a cell: %d of its %d pixels are drawn in front of its cell (left the picture's)" % (n_, len(pix)),
        0 < n_ < len(pix))
if BEHIND:
    chk("behind rails: the picture job hands the window the rails' pixels (%d)" % len(app._rail_px()),
        len(app._rail_px()) > 0)
    n_, kept_ = rails_kept(app, ln, ax, ay, pix)
    chk("behind rails: the %d rail pixels under %s are the rail's in the composite (%d)" % (n_, f, kept_),
        n_ > 0 and kept_ == n_)
later = set()
for a in arts[arts.index(next(a for a in arts if a[0] == ln)) + 1:]:
    later |= {(a[2] + x, a[3] + y) for (x, y) in a[4]}
fr0 = app._art_front(ln) or (lambda X, Y: False)
opts = sorted(p for p in pix if (ax + p[0], ay + p[1]) not in later and (ax + p[0], ay + p[1]) not in app._rail_px()
              and not fr0(ax + p[0], ay + p[1]))
pix_press = opts or sorted(pix)
k = app.iso_scale
px0 = pix_press[len(pix_press) // 2]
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
if BEHIND:                                  # (SPEC.md 137.58.87: no drawn piece of it over a rail pixel, live)
    rp, hit = app._rail_px(), 0
    for it in app.cv.find_withtag("artdrag"):
        x0_, y0_, x1_, y1_ = app.cv.coords(it)
        X0, Y0 = int(round(x0_ / k[0])), int(round(y0_ / k[1]))
        X1, Y1 = int(round(x1_ / k[0])), int(round(y1_ / k[1]))
        hit += sum(1 for X in range(X0, X1) for Y in range(Y0, Y1) if (X, Y) in rp)
    chk("...behind rails: while dragged, none of it is drawn over a rail pixel (%d)" % hit, hit == 0)
if ON:                                      # (SPEC.md 137.58.88: no drawn piece of it over a pixel in front, live)
    fr_, hit, drawn = app._art_front(ln), 0, 0
    for it in app.cv.find_withtag("artdrag"):
        x0_, y0_, x1_, y1_ = app.cv.coords(it)
        X0, Y0 = int(round(x0_ / k[0])), int(round(y0_ / k[1]))
        X1, Y1 = int(round(x1_ / k[0])), int(round(y1_ / k[1]))
        drawn += (X1 - X0) * (Y1 - Y0)
        hit += sum(1 for X in range(X0, X1) for Y in range(Y0, Y1) if fr_(X, Y))
    chk("...on a cell: while dragged, none of its %d drawn pixels covers one in front of its cell (%d)"
        % (drawn, hit), drawn > 0 and hit == 0)
app._release(Ev(sx + 12 * k[0], sy + 5 * k[1]))
settle(r, 1.0)
st = app.doc.statement(ln)
chk("...let go, its statement moved by (12, 5), in the form it had (%s): %s"
    % ("world" if WORLD else "legacy", " ".join(st.toks)),
    (int(st.toks[2]), int(st.toks[3])) == (tx + 12, ty + 5) and app._art_world(st) == WORLD)
chk("...with NO new picture job", app.pic_job is job0 and not app.pic_after)
chk("...and the picture is current at once (no 'updating')", app.pic["text"] == app.doc.text())
shown = app._art_paint(app.pic["cga"], False).load()
ink = app._art_inks(f)
pal_ = [tuple(v) for v in meta["pal"]]
rp = app._rail_px() if BEHIND else ()
fr1 = app._art_front(ln) or (lambda X, Y: False)
chk("...and the art shows at its new place", all(shown[ax + 12 + x, ay + 5 + y] == pal_[v] for (x, y), v in ink.items()
                                                 if (ax + 12 + x, ay + 5 + y) not in rp and (ax + 12 + x, ay + 5 + y)
                                                 not in later and not fr1(ax + 12 + x, ay + 5 + y)))
if BEHIND:
    n_, kept_ = rails_kept(app, ln, ax + 12, ay + 5, pix)
    chk("...behind rails: after the drag the %d rail pixels under it are the rail's (%d)" % (n_, kept_),
        n_ > 0 and kept_ == n_)
if BEHIND or ON:
    c2 = B.compile_course(app.doc.text(), app.doc.path, occluders=False, strict=B.KIT_LAX)
    ok_c, ok_h, _w = composite_ok(app, c2)
    chk("...%s: and the composite is the game's picture of the moved course (CGA %s, Hercules %s)"
        % ("on a cell" if ON else "behind rails", ok_c, ok_h), ok_c and ok_h)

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
    and (int(app.doc.statement(ln).toks[2]), int(app.doc.statement(ln).toks[3])) == (tx, ty))

# 4. SPEC.md 137.58.89: the course's art written back in picture pixels (legacy) is the same picture in the window,
# and the builder's Convert (by this picture's Y0) gives back exactly the world lines, as one undo step
if WORLD:
    world_text = app.doc.text()
    leg = []
    for line_ in world_text.split("\n"):
        t_ = line_.split()
        if t_[:1] == ["art"] and "world" in t_[4:]:
            t_ = t_[:2] + [str(int(t_[2]) + meta["x0"]), str(int(t_[3]) + meta["y0"])] + \
                [w for w in t_[4:] if w != "world"]
            line_ = " ".join(t_)
        leg.append(line_)
    app._edit(app.doc.set_text, "\n".join(leg), label="t")
    settle(r, 1.0)
    ok_c, ok_h, _w = composite_ok(app, c)
    chk("legacy: the same lines in picture pixels draw the same composite (CGA %s, Hercules %s), %d legacy lines"
        % (ok_c, ok_h, len(app._legacy_arts())), ok_c and ok_h and len(app._legacy_arts()) > 0)
    n_ = app.convert_art_world(y0=meta["y0"])
    settle(r, 0.5)
    norm = (lambda t: [" ".join(x.split("#")[0].split()) for x in t.split("\n")])
    chk("convert: %s legacy lines back in the world form, the text the course had" % n_,
        norm(app.doc.text()) == norm(world_text) and not app._legacy_arts())
    app.undo()
    settle(r, 0.5)
    chk("...one undo step puts the legacy lines back", len(app._legacy_arts()) == len(
        [x for x in leg if x.split()[:1] == ["art"]]))
n = app._edit(app.doc.insert, "# a comment line", label="t")
settle(r, 1.0)
chk("a non-art edit still draws a new picture", app.pic_after is not None or app.pic_job is not job0)
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
