#!/usr/bin/env python3
"""bbedit - THE BOUNCE BONANZA COURSE BUILDER (SPEC.md 142.58).

    python3 tools/bbedit.py [COURSE.bbc]

A window over tools/bbedproj.py's Document: the course is its .bbc text, and
every edit rewrites only the lines it is about (comments and order are kept).
Two views of one selection - PLAN, top-down with a height map, and ISO, the
game's own picture out of tools/bbcourse.py - and the compiler as the only
judge: its refusals are ERRORS, its visual checks WARNINGS (SPEC.md 142.58.4).
Slow work (the picture, the full check) runs as a process (tools/bbedjob.py)
that the next edit cancels.

Needs Tk and Pillow (macOS: python.org's Python, `pip install pillow`;
Windows: `pip install pillow`; Linux: python3-tk and python3-pil).
"""

import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbedproj as E  # noqa: E402
import bbcourse as B  # noqa: E402
import bbedshape  # noqa: E402
import bbedmap  # noqa: E402
import bbedocc  # noqa: E402
import bbedkit  # noqa: E402
import bbedopts as OPT  # noqa: E402
import bbedjob as J  # noqa: E402

TITLE = "Bounce Bonanza course builder"
CONFIG = os.path.join(os.path.expanduser("~"), ".config", "os8088", "bbedit.json")
CELL = 24                       # a plan cell at zoom 1, screen px
INS_W = 380                     # the inspector column's width as the window opens, px (SPEC.md 142.58.54)

# ----------------------------------------------------------------------------
# the palette: every part, its group, plain name, what it does, its template
# ({x} {y}: the clicked cell; {x0} {y0} {x1} {y1}: a dragged rectangle; {h}: the toolbar's height)
# ----------------------------------------------------------------------------

PALETTE = [
    ("Ground", [
        ("Floor", "rect", "floor rect {x0} {y0} {x1} {y1} flat {h}", "Solid flat ground, at the height of the "
         "floor already there or beside it (the toolbar's height in empty space). Make it a ramp on the right"),
        ("Ramp", "rect", "floor rect {x0} {y0} {x1} {y1} ramp x {x0} {x1} {h} {h1}", "A floor that rises one unit "
         "across the area's longer side, half a unit a tile; change its direction and heights on the right"),
        ("Wall", "rect", "wall rect {x0} {y0} {x1} {y1} flat {h}", "A block the ball cannot cross: one unit "
         "above the floor it stands on, or in an empty gap above the lowest floor beside it (a wall need only "
         "stand above what it walls off; a higher floor beside it ends at its edge)"),
        ("Hole", "rect", "hole rect {x0} {y0} {x1} {y1}", "Open void: the ball falls"),
        ("Goal", "rect", "goal rect {x0} {y0} {x1} {y1} flat {h}", "Finish floor"),

        ("Guard rail", "rect", "guard rect {x0} {y0} {x1} {y1}", "A see-through rail standing on the floor's "
         "edges: select the floor, and it rails the edges open to the void or a drop (or tick the edges it stands "
         "on, on the right)"),
        ("Water", "cell", "water tile {x} {y} top {h} bed 0", "A pool: a surface and a bed"),
        ("Waterfall face", "cell", "arch {x} {y} +x", "The face a water column spills from"),
        ("Hump", "cell", "hump rect {x0} {y0} {x1} {y1} {h}", "A rounded bump over the area (2 to 16 cells each "
         "way): a dome in a square area, a ridge along a long one - it runs the way the area is longer. Select it "
         "to change its height, or drag its corners on the plan to resize it"),
        ("Archway", "rect", "archway tile {x} {y} along x", "A ceiling over a path: select the path (1 or 2 "
         "cells wide, with empty space on both sides for its legs)"),
        ("Chute", "cell", "chute 1 round depth 5 way {x} {y} {h} way {x4} {y}", "A curved channel, along the area's "
         "longer side (or trace it: Ctrl-click its cells)"),
        ("Pit", "cell", "pit rect {x0} {y0} {x1} {y1} {h} depth 16", "A bowl over the area (2 to 16 cells each "
         "way; a trough in a long one), with a hole at the bottom or none. Select it to change its depth and "
         "hole, or drag its corners on the plan to resize it"),
    ]),
    ("Diagonals and corners", [        # SPEC.md 142.58.53: the area tools, where a part is looked for
        ("Half tile", "rect", "half", "Cuts each cell of the area along a diagonal and keeps ONE half; the other "
         "half is left empty. Choose the half below (the triangle is the half as the plan shows it). A floor, "
         "wall or goal there keeps its height; an empty cell gets floor. Click a half later to change it, or to "
         "make it whole again"),
        ("Quarter tile", "rect", "quarter", "Cuts each cell of the area along both diagonals and keeps ONE "
         "quarter, the one on the cell edge you choose below; the rest is left empty. Click a quarter later to "
         "change it, or to make it whole again"),
        ("Cut a corner", "rect", "corner", "Cuts one corner off the area along a diagonal, as deep as the area's "
         "shorter side: the cells on the line halved, those beyond it emptied. Drag an area over a floor's "
         "corner, choose the corner below, and Add"),
        ("Diagonal strip", "rect", "strip", "A straight lane on the screen, one diamond (32 px) wide, from the "
         "area's first cell to its last - down the screen or across it - at the floor's height there"),
        ("Box", "rect", "box", "Ground with STRAIGHT sides on the screen: the screen rectangle through the centres "
         "of the area's four corner cells - whole cells inside, halves along its sides. Its four numbers are "
         "screen columns (a) and rows (s); Cut corners on the right makes it an octagon"),
    ]),
    ("Surface", [
        ("Ice", "rect", "surface ice rect {x0} {y0} {x1} {y1}", "Slippery: keeps speed, steers badly"),
        ("Sand", "rect", "surface sand rect {x0} {y0} {x1} {y1}", "Drags the ball to a stop"),
        ("Bounce mat", "rect", "surface bounce rect {x0} {y0} {x1} {y1}", "Springy: landings bounce high"),
        ("Normal", "rect", "surface normal rect {x0} {y0} {x1} {y1}", "Ordinary grip"),
    ]),
    ("Movers", [
        ("Windmill", "cell", "prop windmill {x} {y}", "Turning blades (over a KEEP tube's mouth)"),
        ("Bumper", "cell", "prop bumper {x} {y}", "A post that kicks the ball away"),
        ("Lift", "cell", "prop platform {x} {y} 4", "A platform that rises and falls (in a void shaft)"),
        ("Turntable", "cell", "prop turntable {x} {y} size 2 fill oo/..", "A spinning disc"),
        ("Seesaw", "rect", "seesaw {x0} {y0} {x1} {y1} along x pivot 3", "A plank the ball's weight tips"),
        ("Bridge", "rect", "prop bridge {x0} {y0} {x1} {y1} period 256 on 128", "A floor on a timer"),
    ]),
    ("Launch", [
        ("Spring", "cell", "spring {x} {y} 768", "Fires the ball straight up"),
        ("Tube (keep)", "cell", "tube keep {x} {y} {x3} {y}", "In one mouth, out the other (body in a wall)"),
        ("Tube (launch)", "cell", "tube launch {x} {y} {x3} {y} speed 192 0 300", "Fires the ball out"),
        ("Tube (drop)", "cell", "tube drop {x} {y} {x3} {y} out +x height 3", "Drops the ball out"),
        ("Teleport pad", "rect", "teleport keep {x0} {y0} {x1} {y1} to {x3} {y}", "Touch it and the ball comes "
         "out of a tube exit anywhere, no pipe between: select its pad cells (a pit's bottom or hole works), then "
         "click the floor it comes out on"),
        ("Boost pad", "cell", "prop boost {x} {y} face +x", "A shove the way its arrows point"),
        ("Blower", "cell", "prop blower {x} {y} face +y region {x} {y1b} {x4} {y3} strength 8", "A fan over a region"),
        ("Magnet", "cell", "prop magnet {x} {y} face -x range 4 strength 48", "Pulls the ball in"),
    ]),
    ("Hazards", [
        ("Spikes", "rect", "prop spikes {x0} {y0} {x1} {y1}", "Pop rubber and glass; steel rolls over"),
        ("Pop-up spikes", "cell", "prop popspikes {x} {y} period 128 on 64", "Spikes on a timer"),
        ("Membrane", "rect", "prop membrane {x0} {y0} {x1} {y1}", "Only glass crosses it"),
        ("Cracked floor", "cell", "prop crack {x} {y}", "Breaks under the ball; on an edge cell it can fall away with "
         "its column (tick Falls away)"),
        ("Glass path", "cell", "prop glass {x} {y}", "Solid, unseen until touched"),
    ]),
    ("Pickups", [
        ("Hourglass", "cell", "prop hourglass {x} {y}", "+10 seconds, once a try"),
        ("Speed", "cell", "prop speed {x} {y} for 3", "Faster for a few seconds"),
        ("Jump", "cell", "prop jump {x} {y} for 3", "A higher hop for a few seconds"),
        ("Life", "cell", "prop life {x} {y}", "A heart: one more life for the game. `Once` keeps it taken for good "
         "(each one, for the game)"),
    ]),
    ("Game", [
        ("Start", "cell", "start {x} {y}", "Where the ball appears (one a course)"),
        ("Route point", "cell", "way {x} {y}", "The route the checks and autopilot follow"),
        ("Flag", "cell", "checkpoint {x} {y}", "A checkpoint; a fall returns here"),
        ("Ball pad: rubber", "cell", "pad rubber {x} {y}", "Swaps the ball"),
        ("Ball pad: steel", "cell", "pad steel {x} {y}", "Swaps the ball"),
        ("Ball pad: glass", "cell", "pad glass {x} {y}", "Swaps the ball"),
        ("Goal tile", "cell", "goal tile {x} {y} flat {h}", "One finish cell"),
        ("Cup", "cell", "cup {x} {y}", "A hole to drop into to finish"),
        ("Clock", "cell", "clock {x} {y}", "The time, on the course"),
        ("Art picture", "cell", "art", "A .bba picture painted over the course (pick it in Iso to move it)"),
        ("Gate", "cell", "prop gate {x} {y} channel ring along x", "Opened by its channel's plate or key"),
        ("Pressure plate", "cell", "prop plate {x} {y} channel ring", "Opens its channel while pressed"),
        ("Key", "cell", "prop key {x} {y} channel ring", "Opens its channel for good"),
    ]),
]

# SPEC.md 142.58.53: what the Add panel asks before a diagonal part is added - (value, the button's text, its row
# and column: the halves laid out where their triangles are on the plan, the quarters as a compass, the corners
# where they are)
DIAG_CHOICES = {
    "Half tile": [("half up", "\u25e4 up", 0, 0), ("half right", "\u25e5 right", 0, 1),
                  ("half left", "\u25e3 left", 1, 0), ("half down", "\u25e2 down", 1, 1)],
    "Quarter tile": [("quarter n", "\u25bc n", 0, 1), ("quarter w", "\u25b6 w", 1, 0),
                     ("quarter e", "\u25c0 e", 1, 2), ("quarter s", "\u25b2 s", 2, 1)],
    "Cut a corner": [("nw", "\u2196 top-left", 0, 0), ("ne", "\u2197 top-right", 1, 0),
                     ("sw", "\u2199 bottom-left", 2, 0), ("se", "\u2198 bottom-right", 3, 0)],
    "Diagonal strip": [("down", "\u2198 down the screen", 0, 0), ("across", "\u2197 across", 1, 0)],
    "Box": [("floor", "Floor", 0, 0), ("wall", "Wall", 0, 1), ("hole", "Hole", 1, 0), ("goal", "Goal", 1, 1)],
}

GLYPH = {"Windmill": "W", "Bumper": "B", "Lift": "L", "Turntable": "T", "Start": "S", "Route point": "·",
         "Flag": "F", "Ball pad": "P", "Cup": "U", "Clock": "C", "Tube": "", "Spring": "Sp", "Boost": "»",
         "Blower": "~", "Magnet": "M", "Spikes": "^", "Pop-up spikes": "^", "Membrane": "=", "Cracked floor": "x",
         "Glass path": "g", "Hourglass": "H", "Speed": ">", "Jump": "J", "Life": "♥", "Gate": "G", "Pressure plate": "_",
         "Key": "K", "Bridge": "#", "Seesaw": "/", "Probe": "?", "Teleport": "\u25ce"}

# SPEC.md 142.58.53: the Piece row's words. A piece's button shows its triangle AS THE PLAN DRAWS IT
# (bbedproj.PIECE_POLY: x right, y down) beside the grammar's name for it, a half named by the side of the SCREEN
# (Iso) it is on
PIECE_HINT = ("Each cell of its shape keeps only this piece; the rest of the cell is left to what an earlier "
              "statement laid there, or empty. The triangle is the piece as the Plan shows it; a half's name is the "
              "side of the screen it is on in Iso, a quarter's the cell edge it owns (n: the Plan's top). To cut "
              "only some cells, drag an area and use Half tile or Cut a corner.")
PIECE_HINT_ONE = ("The cell keeps only this piece; the rest is left to what an earlier statement laid there, or "
                  "empty. The triangle is the piece as the Plan shows it; a half's name is the side of the screen "
                  "it is on in Iso, a quarter's the cell edge it owns (n: the Plan's top).")

# a height (units) to a colour: dark blue low, through green and yellow, to pale high
RAMP = [(-8, (38, 52, 110)), (0, (42, 110, 150)), (4, (64, 160, 120)), (10, (150, 200, 80)),
        (18, (235, 205, 80)), (30, (250, 236, 200)), (60, (255, 250, 240))]


def hcolour(h):
    for i in range(1, len(RAMP)):
        if h <= RAMP[i][0]:
            (a, ca), (b, cb) = RAMP[i - 1], RAMP[i]
            f = max(0.0, (h - a) / float(b - a))
            return "#%02x%02x%02x" % tuple(int(ca[k] + (cb[k] - ca[k]) * f) for k in range(3))
    return "#%02x%02x%02x" % RAMP[-1][1]


def _elide(font, text, room):
    """TEXT cut to ROOM px of FONT, an ellipsis ending what was cut (SPEC.md 142.58.54)"""
    if not text or font.measure(text) <= room:
        return text
    lo, hi = 0, len(text)
    while lo < hi:                      # (the longest head that fits with its ellipsis)
        m = (lo + hi + 1) // 2
        if font.measure(text[:m].rstrip() + "\u2026") <= room:
            lo = m
        else:
            hi = m - 1
    return text[:lo].rstrip() + "\u2026"


def _descendants(w):
    for c in w.winfo_children():
        yield c
        for d in _descendants(c):
            yield d


def _wrap_px(font, text, room):
    """TEXT broken into lines of at most ROOM px of FONT, at spaces (a check box's words: ttk's cannot wrap)"""
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            t = (line + " " + word) if line else word
            if line and font.measure(t) > room:
                out.append(line)
                line = word
            else:
                line = t
        out.append(line)
    return "\n".join(out)


def wrap_to(label, box, pad=0, least=120):
    """SPEC.md 142.58.54: LABEL's wraplength follows BOX's width (less PAD) as the window is sized, so a hint
    wraps to the room it has instead of running off the side"""
    def fit(e=None):
        w = box.winfo_width()
        if w > 1:
            want = max(least, w - pad)
            if abs(int(str(label.cget("wraplength") or 0)) - want) > 2:
                label.configure(wraplength=want)
    box.bind("<Configure>", lambda e: fit(), add="+")
    fit()
    return label


def load_config():
    try:
        with open(CONFIG) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    try:
        os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
        with open(CONFIG, "w") as f:
            json.dump(cfg, f, indent=1)
    except OSError:
        pass


# ----------------------------------------------------------------------------
# jobs: a tools/bbedjob.py process, its JSON lines, a kill that takes the group
# ----------------------------------------------------------------------------

def _cut_height(toks):
    """SPEC.md 142.58.97: the height a Cut out offers - one unit over the statement's flat height (or its ramp's
    higher end)"""
    t = list(toks)
    try:
        if "flat" in t:
            return E._hnum(float(t[t.index("flat") + 1]) + 1)
        j = t.index("ramp")
        return E._hnum(max(float(t[j + 4]), float(t[j + 5])) + 1)
    except (ValueError, IndexError):
        return "1"


HANG_KINDS = ("floor", "wall", "goal", "pit", "hump")  # (SPEC.md 142.58.83: an AREA pit or hump hangs too)
ALL_BRANCHES, MAIN_ROUTE, NEW_BRANCH = "All branches", "Main route", "New branch..."   # SPEC.md 142.58.43


class Job(object):
    def __init__(self, argv, on_event, text=None):
        self.argv = [sys.executable, "-u", os.path.join(HERE, "bbedjob.py")] + list(argv)
        self.on_event = on_event
        self.text = text                # (the course text it runs on: SPEC.md 142.58.92 keeps it or kills it by that)
        self.opts = None
        self.p = None
        self.killed = False
        self.q = queue.Queue()

    def start(self):
        kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                  encoding="utf-8", errors="replace", bufsize=1)
        if sys.platform == "win32":
            kw["creationflags"] = 0x00000200 | 0x08000000      # a new group, no console window
        else:
            kw["start_new_session"] = True
        self.p = subprocess.Popen(self.argv, **kw)
        threading.Thread(target=self._read, daemon=True).start()
        return self

    def _read(self):
        for line in self.p.stdout:
            try:
                ev = json.loads(line)
            except ValueError:
                ev = {"stage": "log", "what": line.rstrip()}
            self.q.put(ev)
        self.p.wait()
        self.q.put({"stage": "exit", "code": self.p.returncode})

    def poll(self):
        while True:
            try:
                ev = self.q.get_nowait()
            except queue.Empty:
                return
            if not self.killed:
                self.on_event(self, ev)

    def kill(self):
        self.killed = True
        if self.p and self.p.poll() is None:
            try:
                if sys.platform == "win32":
                    self.p.kill()
                else:
                    os.killpg(self.p.pid, 9)
            except OSError:
                pass

    @property
    def running(self):
        return self.p is not None and self.p.poll() is None


# ----------------------------------------------------------------------------
# the window
# ----------------------------------------------------------------------------

# SPEC.md 142.58.96: the Course tab's Background - `palette`'s ground, one of the CGA's sixteen
GROUND_CHOICES = ("(default) black",) + tuple("%d %s" % (i, nm) for i, (nm, _rgb) in enumerate(J.CGA16))


def ground_number(choice):
    """the Background field's colour number, or None for the default (black, no `ground` word)"""
    w = choice.split()[:1]
    return int(w[0]) if w and w[0].isdigit() and 0 <= int(w[0]) <= 15 else None


def palette_fields(st):
    """a `palette` statement as the Course tab's two fields (the CGA palette, the Background): every word but
    `ground <n>` stays in the first, so an option the fields do not name is kept as written"""
    if st is None:
        return "(default)", GROUND_CHOICES[0]
    w = list(st.toks[1:])
    gr = GROUND_CHOICES[0]
    if "ground" in w:
        i = w.index("ground")
        n = ground_number(w[i + 1]) if i + 1 < len(w) else None
        if n is not None:
            gr = GROUND_CHOICES[1 + n]
            del w[i:i + 2]
    return (" ".join(w) or "(default)"), gr


def palette_code(pal, ground):
    """the Course tab's two fields as the one `palette` line, or None for none (palette 1 bright, black): a
    Background with the default palette is written on palette 1, the default's own"""
    n = ground_number(ground)
    if pal in ("", "(default)"):
        return None if n is None else "palette 1 ground %d" % n
    return "palette %s" % pal + ("" if n is None else " ground %d" % n)


class App(object):
    wrap_to = staticmethod(wrap_to)     # (for the views in tools/bbed*.py, which do not import this module)

    def __init__(self, path=None):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk = tk, ttk
        self.root = tk.Tk()
        self.root.title(TITLE)
        self.cfg = load_config()
        # (SPEC.md 142.58.54: the first size 1400 x 860, or the screen less a margin when it is smaller)
        self.root.geometry(self.cfg.get("geometry", "%dx%d" % (min(1400, self.root.winfo_screenwidth() - 24),
                                                               min(860, self.root.winfo_screenheight() - 72))))
        self.doc = E.Document("")
        self.sel = None                 # the selected statement's line
        self.zoom = 1.0
        self.tool = tk.StringVar(value="select")
        self.view = tk.StringVar(value="plan")
        self.height = tk.StringVar(value="4")
        self.show_heights = tk.BooleanVar(value=True)
        self.show_route = tk.BooleanVar(value=True)
        self.route_branch = tk.StringVar(value=ALL_BRANCHES)   # SPEC.md 142.58.43: the route shown and edited
        self.show_hard = tk.BooleanVar(value=True)
        self.xray = tk.BooleanVar(value=True)
        self.show_gaps = tk.BooleanVar(value=False)   # the gap band's candidates on the Iso view (142.58.21)
        self.gap_min = tk.IntVar(value=4)             # ... with at least this many feet (or marked)
        self.adapter = tk.StringVar(value="cga")
        self.strict = tk.BooleanVar(value=False)
        self.part = None                # the palette entry chosen: (name, mode, template, hint)
        self.area = None                # the selected AREA, cells (x0, y0, x1, y1) inclusive
        self.path_pick = []             # the cells Ctrl-clicked for a Tube or Chute (SPEC.md 142.58.27)
        self.sels = []                  # Ctrl-click's MULTI-selection: lines (self.sel the last one)
        self.clip = None                # Copy's course text (SPEC.md 142.58.57), beside the system clipboard
        self.drag = None
        self.good = None                # the last analysis that laid out (shown while one does not)
        self.undo_mark = None           # SPEC.md 142.58.62: (text, undo depth) the banner's Undo takes back
        self.tmp = tempfile.mkdtemp(prefix="bbedit-")
        self.pic = None                 # the Iso picture: {meta, img_cga, img_herc, owners}
        self.pic_err = None             # (the text the last picture compiled, and its refusal or None)
        self.pic_job = self.check_job = None
        self.pic_after = self.check_after = None
        self.occ_job = self.occ_after = None    # SPEC.md 142.58.85: the occluders alone, after a noocclude edit
        self.occ_runs = 0                       # (how many it has started: the Xvfb check counts them)
        self.route_job = None                   # SPEC.md 142.58.92: the check's ROUTE, finished in the background
        self.last_act = time.monotonic()        # SPEC.md 142.58.92: the author's last ACTIVITY (_activity)
        self.runs = {"pic": 0, "check": 0, "occ": 0, "route": 0}    # (jobs started, and killed: tools/bbedidle.py)
        self.kills = {"pic": 0, "check": 0, "occ": 0, "route": 0}
        self.check = None               # the last full check's result
        self.photo = None
        self._build_ui()
        self.doc.listeners.append(self._changed)
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.root.bind("<FocusIn>", self._focus)
        self.root.after(100, self._tick)
        if path:
            self.open(path)
        else:
            self._redraw()

    # -- layout -----------------------------------------------------------
    def _build_ui(self):
        tk, ttk = self.tk, self.ttk
        r = self.root
        style = ttk.Style()
        if "clam" in style.theme_names() and sys.platform.startswith("linux"):
            style.theme_use("clam")
        mb = tk.Menu(r)
        fm = tk.Menu(mb, tearoff=0)
        fm.add_command(label="New course", command=self.new, accelerator="Ctrl+N")
        fm.add_command(label="Open...", command=self.open_dialog, accelerator="Ctrl+O")
        self.recent_menu = tk.Menu(fm, tearoff=0)
        fm.add_cascade(label="Open recent", menu=self.recent_menu)
        self._fill_recent()                     # (from the saved list at once, not only once a file is opened)
        fm.add_command(label="Save", command=self.save, accelerator="Ctrl+S")
        fm.add_command(label="Save as...", command=self.save_as)
        fm.add_command(label="Reload from disk", command=self.reload)
        fm.add_separator()
        fm.add_command(label="Quit", command=self.quit)
        mb.add_cascade(label="File", menu=fm)
        em = tk.Menu(mb, tearoff=0)
        em.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        em.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        em.add_separator()
        em.add_command(label="Cut", command=self.cut_sel, accelerator="Ctrl+X")       # SPEC.md 142.58.57
        em.add_command(label="Copy", command=self.copy_sel, accelerator="Ctrl+C")
        em.add_command(label="Paste", command=self.paste, accelerator="Ctrl+V")
        em.add_command(label="Duplicate", command=self.duplicate, accelerator="Ctrl+D")
        em.add_command(label="Delete", command=self.delete, accelerator="Del")
        mb.add_cascade(label="Edit", menu=em)
        vm = tk.Menu(mb, tearoff=0)
        vm.add_radiobutton(label="Plan", variable=self.view, value="plan", command=self._redraw)
        vm.add_radiobutton(label="Iso", variable=self.view, value="iso", command=self._redraw)
        vm.add_separator()
        vm.add_checkbutton(label="Height map", variable=self.show_heights, command=self._redraw)
        vm.add_checkbutton(label="Route", variable=self.show_route, command=self._redraw)
        vm.add_checkbutton(label="Hard to see", variable=self.show_hard, command=self._redraw)
        vm.add_separator()
        vm.add_command(label="Zoom in", command=lambda: self.set_zoom(self.zoom * 1.25), accelerator="+")
        vm.add_command(label="Zoom out", command=lambda: self.set_zoom(self.zoom / 1.25), accelerator="-")
        mb.add_cascade(label="View", menu=vm)
        cm = tk.Menu(mb, tearoff=0)
        cm.add_command(label="Check now", command=self.run_check)
        cm.add_command(label="Check for softlocks (NO TRAP) now", command=lambda: self.run_check(trap=True))
        cm.add_checkbutton(label="Treat warnings as errors (--strict)", variable=self.strict,
                           command=self.run_check)
        cm.add_separator()
        cm.add_command(label="Replay a run or demo in Test Roll...", command=self.replay_roll)   # SPEC.md 142.58.79
        mb.add_cascade(label="Course", menu=cm)
        r.config(menu=mb)
        for k, fn in (("<Control-n>", self.new), ("<Control-o>", self.open_dialog), ("<Control-s>", self.save),
                      ("<Control-z>", self.undo), ("<Control-y>", self.redo), ("<Control-d>", self.duplicate)) + (
                (("<Command-z>", self.undo), ("<Command-s>", self.save)) if sys.platform == "darwin" else ()):
            # (the Command keys on a Mac ONLY: Tk elsewhere takes `Command` as no modifier at all, so on Windows a
            #  plain s typed into a field opened Save and a plain z undid an edit)
            try:
                r.bind_all(k, lambda e, fn=fn: (fn(), "break")[1])
            except tk.TclError:
                pass
        # SPEC.md 142.58.57: Cut, Copy and Paste are the COURSE's on the Build tab, and a field's own anywhere else
        # (a text field's class binding has already copied its text when this runs: it is left to it)
        for k, fn in (("<Control-c>", self.copy_sel), ("<Control-v>", self.paste), ("<Control-x>", self.cut_sel)) + (
                (("<Command-c>", self.copy_sel), ("<Command-v>", self.paste), ("<Command-x>", self.cut_sel))
                if sys.platform == "darwin" else ()):
            try:
                r.bind_all(k, lambda e, fn=fn: self._clip_key(e, fn))
            except tk.TclError:
                pass

        # toolbar
        tb = ttk.Frame(r, padding=(6, 4))
        tb.pack(side="top", fill="x")
        ttk.Button(tb, text="Open...", command=self.open_dialog).pack(side="left")
        ttk.Button(tb, text="Save", command=self.save).pack(side="left", padx=(2, 8))
        ttk.Button(tb, text="Undo", command=self.undo).pack(side="left")
        ttk.Button(tb, text="Redo", command=self.redo).pack(side="left", padx=(2, 8))
        ttk.Button(tb, text="Test Roll", command=self.test_roll).pack(side="left")
        self.roll_l = ttk.Label(tb, text="from the start", foreground="#555")   # (where it will start: 142.58.25)
        self.roll_l.pack(side="left", padx=(4, 8))
        ttk.Button(tb, text="Autopilot", command=self.autopilot_roll).pack(side="left", padx=(0, 8))  # 142.58.50
        self.badge_err = ttk.Label(tb, text="", foreground="#b3261e")
        self.badge_err.pack(side="right", padx=4)
        self.badge_warn = ttk.Label(tb, text="", foreground="#8a6d00")
        self.badge_warn.pack(side="right", padx=4)

        # status bar
        # (SPEC.md 142.58.54: Cancel and the bar packed FIRST, so a long message never pushes them off the
        #  window; the two messages are cut to the room left, with an ellipsis, and a click shows the whole)
        sb = self.sbar = ttk.Frame(r, padding=(6, 2))
        sb.pack(side="bottom", fill="x")
        self.cancel_b = ttk.Button(sb, text="Cancel", command=self.cancel_jobs)
        self.cancel_b.pack(side="right")
        self.job_l = ttk.Label(sb, text="")
        self.job_l.pack(side="right", padx=8)
        self.pbar = ttk.Progressbar(sb, mode="indeterminate", length=140)
        self.pbar.pack(side="right")
        self.status = ttk.Label(sb, text="")
        self.status.pack(side="left")
        self._status_full, self._job_full = "Open a course (File > Open) or start a new one.", ""
        sb.bind("<Configure>", lambda e: self._fit_bar())
        for w_ in (self.status, self.job_l):
            w_.bind("<Button-1>", lambda e: self._bar_whole())
        self._fit_bar()

        self.nb = ttk.Notebook(r)
        self.nb.pack(side="top", fill="both", expand=True)
        self._build_build_tab()
        self._build_course_tab()
        self._build_source_tab()
        self.shapes = bbedshape.ShapeEditor(self, self.tk, self.ttk, Job, hcolour)   # SPEC.md 142.58.29: in place
        self.map = bbedmap.MapTab(self, self.nb, self.tk, self.ttk, _photo)                  # SPEC.md 142.58.20
        self.kittab = bbedkit.KitTab(self, self.nb, Job, _photo)                             # SPEC.md 142.58.52
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self._tab_changed())

    def _build_build_tab(self):
        tk, ttk = self.tk, self.ttk
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="Build")
        pw = ttk.PanedWindow(f, orient="horizontal")
        pw.pack(fill="both", expand=True)

        # palette
        left = ttk.Frame(pw, padding=6, width=240)
        self.find = tk.StringVar()
        e = ttk.Entry(left, textvariable=self.find)
        e.pack(fill="x")
        e.insert(0, "")
        self.find.trace_add("write", lambda *a: self._fill_palette())
        ttk.Label(left, text="Find a part", foreground="#666").pack(anchor="w")
        self.pal = ttk.Treeview(left, show="tree", selectmode="browse", height=10)
        self.pal.pack(fill="both", expand=True, pady=4)
        self.pal.bind("<<TreeviewSelect>>", lambda e: self._pick_part())
        self.pal.bind("<Double-Button-1>", lambda e: self.add_part())
        addf = ttk.LabelFrame(left, text="Add", padding=6)
        addf.pack(fill="x")
        self.add_name = ttk.Label(addf, text="Choose a part above", font=("TkDefaultFont", 11, "bold"))
        self.add_name.pack(anchor="w")
        self.add_desc = ttk.Label(addf, text="", wraplength=220, foreground="#444")
        self.add_desc.pack(anchor="w")
        wrap_to(self.add_desc, addf, 24)                     # (the panel's width: 142.58.54)
        self.add_opts = ttk.Frame(addf)         # a diagonal part's choice (SPEC.md 142.58.53), shown for one
        self.add_choice = tk.StringVar()
        self.add_opts_for = None
        self.add_btn = ttk.Button(addf, text="Add to the selection", command=self.add_part)
        self.add_btn.pack(fill="x", pady=(6, 2))
        self.add_where = ttk.Label(addf, text="", wraplength=220, foreground="#666")
        self.add_where.pack(anchor="w")
        wrap_to(self.add_where, addf, 24)                     # (the panel's width: 142.58.54)
        pw.add(left, weight=0)

        # view
        mid = ttk.Frame(pw)
        vb = ttk.Frame(mid, padding=(4, 4))
        vb.pack(side="top", fill="x")
        for txt, v in (("Plan", "plan"), ("Iso", "iso")):
            ttk.Radiobutton(vb, text=txt, variable=self.view, value=v, command=self._view_changed).pack(side="left")
        ttk.Label(vb, text="  (Tab)").pack(side="left")
        ttk.Separator(vb, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Radiobutton(vb, text="Select", variable=self.tool, value="select",
                        command=self._tool_changed).pack(side="left")
        ttk.Radiobutton(vb, text="Erase", variable=self.tool, value="erase",
                        command=self._tool_changed).pack(side="left")
        ttk.Label(vb, text="   New floor height").pack(side="left")
        ttk.Spinbox(vb, from_=-20, to=60, increment=0.5, width=5, textvariable=self.height).pack(side="left")
        # the view's own options: a row of their own under the tools (SPEC.md 142.58.54 - beside them they ran
        # off the right of the view at the window's first size)
        vb2 = self.vb2 = ttk.Frame(mid, padding=(4, 0, 4, 4))
        vb2.pack(side="top", fill="x")
        self.plan_opts = ttk.Frame(vb2)
        self.plan_opts.pack(side="left")
        for txt, v in (("Height map", self.show_heights), ("Route", self.show_route), ("Hard to see", self.show_hard)):
            ttk.Checkbutton(self.plan_opts, text=txt, variable=v, command=self._redraw).pack(side="left")
            if v is self.show_route:            # SPEC.md 142.58.43: which branch of the route to show and edit
                self.br_cb = ttk.Combobox(self.plan_opts, textvariable=self.route_branch, state="readonly",
                                          width=14, values=(ALL_BRANCHES, MAIN_ROUTE, NEW_BRANCH))
                self.br_cb.pack(side="left", padx=(0, 6))
                self.br_cb.bind("<<ComboboxSelected>>", self._branch_chosen)
        self.iso_opts = ttk.Frame(vb2)
        # (two lines: the card and X-ray, then the occluder overlays - on one they ran 61 px off the view at the
        #  window's first size, SPEC.md 142.58.54)
        iso1 = ttk.Frame(self.iso_opts)
        iso1.pack(side="top", anchor="w")
        self.iso_occ_row = ttk.Frame(self.iso_opts)
        self.iso_occ_row.pack(side="top", anchor="w")
        for txt, v in (("CGA", "cga"), ("Hercules", "herc")):
            ttk.Radiobutton(iso1, text=txt, variable=self.adapter, value=v,
                            command=self._redraw).pack(side="left")
        ttk.Checkbutton(iso1, text="X-ray the selection", variable=self.xray,
                        command=self._redraw).pack(side="left", padx=6)
        # the gap band's row (SPEC.md 142.58.21): the Iso view's alone, under the toolbar
        self.gap_row = ttk.Frame(mid, padding=(4, 0, 4, 4))
        ttk.Checkbutton(self.gap_row, text="Gap bands", variable=self.show_gaps,
                        command=self._gaps_toggled).pack(side="left")
        ttk.Label(self.gap_row, text="  show places at least").pack(side="left")
        ttk.Spinbox(self.gap_row, from_=1, to=60, width=3, textvariable=self.gap_min,
                    command=self._redraw).pack(side="left")
        ttk.Label(self.gap_row, text="px wide").pack(side="left")
        self.gap_l = ttk.Label(self.gap_row, text="", foreground="#0b6b80", justify="left")   # (a line of its
        wrap_to(self.gap_l, self.gap_row, 40)                           # own under the row while it says something)
        self.occ = bbedocc.OccView(self, self.iso_occ_row)  # SPEC.md 142.58.32: the Occluders and Shade overlays (beside
        #                                                  X-ray since 142.58.54: beside Gap bands they ran off the view)
        self.kit_row = ttk.Frame(mid, padding=(4, 0, 4, 4))     # SPEC.md 142.58.52: the Kit overlay, a row of its own
        self.kitv = bbedkit.KitView(self, self.kit_row)
        self.gap_row_after = vb2
        # SPEC.md 142.58.56: the banner is the WINDOW's, over the notebook - an edit refused, or an error, from any
        # tab shows in the tab it was made in (it was the Build tab's, so the Course, Source, Map and Kit tabs'
        # errors were a cut line in the status bar)
        self.banner = tk.Frame(self.root, background="#fde2df", padx=8, pady=6)
        self.banner_l = tk.Label(self.banner, text="", background="#fde2df", foreground="#5c1510",
                                 justify="left", anchor="w", wraplength=700)
        # (the buttons packed FIRST and the text wrapped to what they leave, so a long refusal never pushes them
        #  off the view: SPEC.md 142.58.54)
        self.banner_dismiss = tk.Button(self.banner, text="Dismiss", command=lambda: self._banner(None))
        self.banner_dismiss.pack(side="right")
        self.banner_keep = tk.Button(self.banner, text="Undo this change", command=self._undo_banner)
        self.banner_keep.pack(side="right", padx=6)
        self.banner_l.pack(side="left", fill="x", expand=True)
        self.banner.bind("<Configure>", lambda e: self._fit_banner())
        self.banner_shown = False
        self.banner_after = mid
        cf = ttk.Frame(mid)
        cf.pack(fill="both", expand=True)
        self.cf = cf
        self.cv = tk.Canvas(cf, background="#2b2f36", highlightthickness=0)
        xs = ttk.Scrollbar(cf, orient="horizontal", command=self.cv.xview)
        ys = ttk.Scrollbar(cf, orient="vertical", command=self.cv.yview)
        self.cv.configure(xscrollcommand=lambda *a: (xs.set(*a), self._pin_rulers()),     # 142.58.42: the
                          yscrollcommand=lambda *a: (ys.set(*a), self._pin_rulers()))     # grid numbers stay put
        self._rul_at = (0.0, 0.0)
        self.cv.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        cf.rowconfigure(0, weight=1)
        cf.columnconfigure(0, weight=1)
        self.readout = ttk.Label(mid, text="", padding=(6, 2))
        self.readout.pack(side="bottom", fill="x")
        # problems
        pf = ttk.Frame(mid)
        pf.pack(side="bottom", fill="x")
        self.fixbar = ttk.Frame(pf, padding=(6, 3))     # (a picked error's whole explanation, and its fix)
        self.fix_l = ttk.Label(self.fixbar, text="", wraplength=640, foreground="#7a1a14", justify="left")
        self.fix_l.pack(side="left", fill="x", expand=True)
        self.fix_b = ttk.Button(self.fixbar, text="", command=self.do_fix)
        # SPEC.md 142.58.63: beside a stale noocclude's own fix, every stale one taken out in ONE edit (one build)
        self.fix_all_b = ttk.Button(self.fixbar, text="", command=self.do_fix_all_stale)
        # SPEC.md 142.58.84: ANY warning row accepted from here (`accept <kind> [<wx> <wy>]`), or all of its kind
        self.acc_b = ttk.Button(self.fixbar, text="Accept this warning", command=lambda: self.do_accept(False))
        self.acc_all_b = ttk.Button(self.fixbar, text="", command=lambda: self.do_accept(True))
        self.acc_w = None
        self.fix = None
        self.fixbar.bind("<Configure>", lambda e: self._fit_fix())       # (142.58.54: wrapped to the view)
        self.probs = ttk.Treeview(pf, show="tree", height=4, selectmode="browse")
        self.probs.column("#0", width=600, stretch=True)
        self.probs.pack(fill="x")
        self.probs.bind("<<TreeviewSelect>>", lambda e: self._pick_problem())
        self.probs.tag_configure("err", foreground="#b3261e")
        self.probs.tag_configure("warn", foreground="#8a6d00")
        self.probs.tag_configure("ok", foreground="#2e7d32")
        pw.add(mid, weight=1)
        c = self.cv
        c.bind("<Button-1>", self._press)
        c.bind("<B1-Motion>", self._motion)
        c.bind("<ButtonRelease-1>", self._release)
        c.bind("<Motion>", self._hover)
        for seq in ("<Motion>", "<ButtonPress>", "<B1-Motion>", "<B2-Motion>", "<B3-Motion>"):
            c.bind(seq, self._activity, add="+")    # SPEC.md 142.58.92: working over the course is ACTIVITY
        c.bind("<MouseWheel>", self._wheel)
        c.bind("<Button-4>", lambda e: self.set_zoom(self.zoom * 1.25))
        c.bind("<Button-5>", lambda e: self.set_zoom(self.zoom / 1.25))
        c.bind("<ButtonPress-2>", lambda e: c.scan_mark(e.x, e.y))
        c.bind("<B2-Motion>", lambda e: c.scan_dragto(e.x, e.y, gain=1))
        c.bind("<ButtonPress-3>", lambda e: (c.scan_mark(e.x, e.y), setattr(self, "rpress", (e.x, e.y))))
        c.bind("<ButtonRelease-3>", self._right_release)
        c.bind("<B3-Motion>", lambda e: c.scan_dragto(e.x, e.y, gain=1))
        r = self.root
        for seq in ("<KeyPress>", "<ButtonPress>", "<<MenuSelect>>"):
            r.bind_all(seq, self._activity, add="+")    # (SPEC.md 142.58.92: typing, clicks and menus anywhere)
        r.bind("<Tab>", self._toggle_view)
        r.bind("<Escape>", lambda e: self._escape())
        r.bind("<Delete>", lambda e: self._key_delete(e))
        r.bind("<BackSpace>", lambda e: self._key_delete(e))
        for k, d in (("<Left>", (-1, 0)), ("<Right>", (1, 0)), ("<Up>", (0, -1)), ("<Down>", (0, 1))):
            r.bind(k, lambda e, d=d: self._nudge(e, *d))
        r.bind("<plus>", lambda e: self.set_zoom(self.zoom * 1.25))
        r.bind("<equal>", lambda e: self.set_zoom(self.zoom * 1.25))
        r.bind("<minus>", lambda e: self.set_zoom(self.zoom / 1.25))

        # inspector: a column of its own width that SCROLLS (SPEC.md 142.58.54) - a tube's or a chute's rows are
        # taller than the window, and the text in it wraps to whatever width the sash gives it
        outer, right, self.ins_cv = self.scroll_column(pw, INS_W, padding=8, on_width=self._ins_resized)
        self.ins_outer, self.ins_right = outer, right
        right.bind("<Configure>", lambda e: self._ins_fit_soon(), add="+")
        self.ins_title = ttk.Label(right, text="Nothing selected", font=("TkDefaultFont", 13, "bold"))
        self.ins_title.pack(anchor="w")
        self.ins_line = ttk.Label(right, text="", foreground="#555", wraplength=310)
        wrap_to(self.ins_line, right, 24)
        self.ins_line.pack(anchor="w", pady=(0, 6))
        self.ins_also = ttk.Frame(right)        # every other part on the clicked cell (SPEC.md 142.58.28)
        self.ins_also.pack(fill="x", pady=(0, 6))
        self.ins_body = ttk.Frame(right)
        self.ins_body.pack(fill="x")
        ttk.Label(right, text="The statement").pack(anchor="w", pady=(10, 0))
        self.raw = tk.StringVar()
        re_ = ttk.Entry(right, textvariable=self.raw, font=("TkFixedFont", 10))
        re_.pack(fill="x")
        re_.bind("<Return>", lambda e: self.apply_raw())
        bf = ttk.Frame(right)
        bf.pack(fill="x", pady=4)
        ttk.Button(bf, text="Apply", command=self.apply_raw).pack(side="left")
        ttk.Button(bf, text="Duplicate", command=self.duplicate).pack(side="left", padx=4)
        ttk.Button(bf, text="Delete", command=self.delete).pack(side="left")
        self.ins_help = ttk.Label(right, text="", wraplength=310, foreground="#444")
        self.ins_help.pack(anchor="w", pady=(8, 0))
        wrap_to(self.ins_help, right, 24)
        self.ins_err = ttk.Label(right, text="", wraplength=310, foreground="#b3261e")
        self.ins_err.pack(anchor="w", pady=(8, 0))
        wrap_to(self.ins_err, right, 24)
        pw.add(outer, weight=0)
        self._fill_palette()
        self._fill_add()

    def _fit_ins(self):
        """SPEC.md 142.58.54: the inspector's own wrapping - each wrapped hint narrowed to the room left of it in
        the column, and a long check box's words broken onto lines of their own - so a row written for one width
        never runs off the side of another. Narrows only from each control's own width, so it re-fits both ways"""
        import tkinter.font as tkfont
        self._ins_fit_after = None
        right, body = self.ins_right, self.ins_body
        W = self.ins_cv.winfo_width()
        if W <= 1:
            return
        f = tkfont.nametofont("TkDefaultFont")
        for _pass in range(3):
            self.root.update_idletasks()
            changed = False
            for w in _descendants(body):
                cls = w.winfo_class()
                if cls not in ("TLabel", "TCheckbutton", "TRadiobutton"):
                    continue
                room = W - 12 - (w.winfo_rootx() - right.winfo_rootx())
                if cls == "TLabel":
                    wl0 = getattr(w, "_wl0", None)
                    if wl0 is None:
                        wl0 = w._wl0 = int(str(w.cget("wraplength")) or 0)
                    if wl0 <= 0:
                        continue
                    want = max(80, min(wl0, room - 4))
                    if int(str(w.cget("wraplength"))) != want:
                        w.configure(wraplength=want)
                        changed = True
                else:
                    t0 = getattr(w, "_t0", None)
                    if t0 is None:
                        t0 = w._t0 = str(w.cget("text"))
                    if f.measure(t0) < 200:     # (a short choice in a row is the row's to fit, not its words)
                        continue
                    want = _wrap_px(f, t0, max(120, room - 30))
                    if str(w.cget("text")) != want:
                        w.configure(text=want)
                        changed = True
            if not changed:
                break

    def _ins_resized(self, e):
        if getattr(self, "_ins_w", None) != e.width:
            self._ins_w = e.width
            self._ins_fit_soon()

    def _ins_fit_soon(self):
        """(whatever filled the inspector - a selection, the shape editor's form, an overlay's record)"""
        if getattr(self, "_ins_fit_after", None):
            self.root.after_cancel(self._ins_fit_after)
        self._ins_fit_after = self.root.after(30, self._fit_ins)

    def scroll_column(self, parent, width, padding=0, on_width=None):
        """SPEC.md 142.58.54: a column WIDTH px wide (as it opens) whose content scrolls up and down and is laid
        out to the column's width - the inspector's, and the Kit tab's list. -> (outer, the frame to fill, canvas)"""
        tk, ttk = self.tk, self.ttk
        outer = ttk.Frame(parent)
        bg = ttk.Style().lookup("TFrame", "background") or self.root.cget("background")
        cv = tk.Canvas(outer, width=width, highlightthickness=0, borderwidth=0, background=bg)
        ys = ttk.Scrollbar(outer, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=ys.set)
        ys.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        inner = ttk.Frame(cv, padding=padding)
        win = cv.create_window(0, 0, window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: cv.configure(
            scrollregion=(0, 0, inner.winfo_reqwidth(), inner.winfo_reqheight())))

        def resized(e):
            cv.itemconfigure(win, width=e.width)
            if on_width:
                on_width(e)
        cv.bind("<Configure>", resized)
        if not getattr(self, "_columns", None):
            self._columns = []
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.root.bind_all(seq, self._column_wheel, add="+")
        self._columns.append((outer, inner, cv))
        return outer, inner, cv

    def _column_wheel(self, e):
        """the wheel over a scrolling column scrolls it (and nothing else; the view's own wheel zooms)"""
        w = e.widget
        if isinstance(w, str):
            return
        for outer, inner, cv in self._columns:
            if str(w).startswith(str(outer)) and inner.winfo_reqheight() > cv.winfo_height():
                cv.yview_scroll(-1 if getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0 else 1, "units")

    def _build_course_tab(self):
        tk, ttk = self.tk, self.ttk
        f = ttk.Frame(self.nb, padding=12)
        self.nb.add(f, text="Course")
        g = ttk.LabelFrame(f, text="About this course", padding=10)
        g.grid(row=0, column=0, sticky="nwe", padx=(0, 12))
        self.cv_title = tk.StringVar()
        self.cv_name = tk.StringVar()
        self.cv_width = tk.StringVar()
        self.cv_ball = tk.StringVar()
        self.cv_music = tk.StringVar()
        self.cv_pal = tk.StringVar()
        self.cv_ground = tk.StringVar()             # SPEC.md 142.58.96: `palette ... ground <n>`
        self.cv_target = tk.StringVar()
        self.cv_limit = tk.StringVar()
        self.cv_gold = tk.StringVar()
        self.cv_silver = tk.StringVar()
        self.cv_gstyle = tk.StringVar()
        self.cv_cstrict = tk.BooleanVar()
        self.cv_mbanded = tk.BooleanVar()
        self.cv_lock = tk.BooleanVar()              # SPEC.md 142.45: `lock across`
        self.cv_stops = {e: tk.BooleanVar() for e in B.STOP_EDGES}     # SPEC.md 142.45.4, 142.45.5: `stop`
        self.cv_over = tk.BooleanVar()              # SPEC.md 142.45.6: `stop ... over [wx0 wy0 wx1 wy1]`
        self.cv_overc = tk.StringVar()
        # SPEC.md 142.58.55: what the author TYPES on the Course tab is theirs until it is applied - a refill from
        # the course (any edit, an undo, a save) never throws it away, Save applies it first, and only opening
        # or starting another course drops it (as the Source tab's working copy, src_dirty)
        self.cv_dirty = False
        self.cv_filling = False
        for v in self._cv_vars():
            v.trace_add("write", lambda *a: self._cv_touched())
        rows = [
            ("Title", ttk.Entry(g, textvariable=self.cv_title, width=26), "1 - 24 characters, no quote marks"),
            ("Short name", ttk.Entry(g, textvariable=self.cv_name, width=8), "1 - 5 of A-Z 0-9"),
            ("Picture width", ttk.Combobox(g, textvariable=self.cv_width, values=[str(w) for w in range(64, 161, 8)],
                                           width=6, state="readonly"),
             "columns of 8 px (64 - 160); wider leaves less room for the course's length"),
            ("Course's ball", ttk.Combobox(g, textvariable=self.cv_ball, values=E.MATERIALS, width=8,
                                           state="readonly"), "best times count only with this ball"),
            ("Music", ttk.Combobox(g, textvariable=self.cv_music, values=["(default)"] + list(_songs()),
                                   width=14, state="readonly"), ""),
            ("CGA palette", ttk.Combobox(g, textvariable=self.cv_pal, values=("(default)", "0", "1", "2", "0 dim",
                                                                             "1 dim", "2 dim"), width=8,
                                         state="readonly"),
             "0: green, red, brown; 1: cyan, magenta, white; 2: cyan, red, white"),
            ("Background", self._ground_row(g), "colour 0: the ground and the border, one of the CGA's sixteen"),
            ("Gate style", ttk.Combobox(g, textvariable=self.cv_gstyle, values=("(default)",) + tuple(B.GT_STYLES),
                                        width=10, state="readonly"), ""),
            ("Designed to take", ttk.Combobox(g, textvariable=self.cv_target, values=("(none)", "30", "60", "90"),
                                              width=6, state="readonly"), "seconds: sets the size budget"),
            ("Time limit", ttk.Entry(g, textvariable=self.cv_limit, width=6), "whole seconds; empty: automatic"),
            ("Gold medal", ttk.Entry(g, textvariable=self.cv_gold, width=6), "seconds"),
            ("Silver medal", ttk.Entry(g, textvariable=self.cv_silver, width=6), "seconds"),
        ]
        for i, (lab, w, hint) in enumerate(rows):
            ttk.Label(g, text=lab).grid(row=i, column=0, sticky="w", pady=2)
            w.grid(row=i, column=1, sticky="w", padx=8)
            ttk.Label(g, text=hint, foreground="#666", wraplength=300, justify="left").grid(row=i, column=2,
                                                                                         sticky="w")
        ttk.Checkbutton(g, text="This course is finished: hold it to --strict in every build (`strict`)",
                        variable=self.cv_cstrict).grid(row=len(rows), column=0, columnspan=3, sticky="w", pady=4)
        ttk.Checkbutton(g, text="Give each band its own mask table (`masks banded`):\nup to 256 occluder masks a "
                        "band of 16 block rows, not 256 in all", variable=self.cv_mbanded
                        ).grid(row=len(rows) + 1, column=0, columnspan=3, sticky="w")      # SPEC.md 142.52, 142.58.45
        cam = ttk.Frame(g)                          # SPEC.md 142.58: the camera's course flags (142.45)
        cam.grid(row=len(rows) + 2, column=0, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Checkbutton(cam, text="Hold the camera across (`lock across`)", variable=self.cv_lock
                        ).grid(row=0, column=0, columnspan=5, sticky="w")
        ttk.Label(cam, text="Once the finish is in view, stop scrolling:").grid(row=1, column=0, sticky="w")
        for i, e in enumerate(B.STOP_EDGES):
            ttk.Checkbutton(cam, text=e, variable=self.cv_stops[e]).grid(row=1, column=1 + i, sticky="w", padx=4)
        ovf = ttk.Frame(cam)                        # (the cells' box beside its own words, not in the edges' column)
        ovf.grid(row=2, column=0, columnspan=5, sticky="w")
        ttk.Checkbutton(ovf, text="...only while the window shows the finish across (`over`), or these two cells:",
                        variable=self.cv_over).pack(side="left")
        ttk.Entry(ovf, textvariable=self.cv_overc, width=14).pack(side="left", padx=4)
        ttk.Label(cam, text="(`stop`: for a finish at an edge of the course - it keeps the cup or goal and its clock "
                  "in view past it; `over` lets down and up go elsewhere - the cells wx0 wy0 wx1 wy1, empty for the "
                  "finish's own)", foreground="#666", wraplength=640, justify="left").grid(row=3, column=0,
                                                                                         columnspan=5, sticky="w")
        ttk.Button(g, text="Apply", command=self.apply_course).grid(row=len(rows) + 3, column=0, sticky="w", pady=4)
        self.cv_note = ttk.Label(g, text="", foreground="#a40")    # SPEC.md 142.58.55: "not applied yet"
        self.cv_note.grid(row=len(rows) + 3, column=1, columnspan=4, sticky="w", pady=4)
        ttk.Label(g, text="Extras the course loads (`uses`) are added for you as you place parts.",
                  foreground="#666").grid(row=len(rows) + 4, column=0, columnspan=3, sticky="w", pady=(4, 0))
        self.cv_artw = ttk.Button(g, text="Convert the art to world positions",    # SPEC.md 142.58.89: shown
                                  command=self.convert_art_world)                  # while a legacy art is left
        self.cv_artw.grid(row=len(rows) + 5, column=0, columnspan=3, sticky="w", pady=(4, 0))

        c = ttk.LabelFrame(f, text="Ready to play?", padding=10)
        c.grid(row=0, column=1, sticky="nsew")
        f.columnconfigure(1, weight=1)
        f.rowconfigure(0, weight=1)
        top = ttk.Frame(c)                          # (two lines: on one they ran off the tab, 142.58.54)
        top.pack(fill="x")
        ttk.Button(top, text="Check now", command=self.run_check).pack(side="left")
        ttk.Button(top, text="Put this course in the game...", command=self.put_in_game).pack(side="right")
        ttk.Checkbutton(c, text="Treat warnings as errors (--strict, what agents' runs use)",
                        variable=self.strict, command=self.run_check).pack(anchor="w", pady=(4, 0))
        self.check_l = ttk.Label(c, text="", wraplength=520)
        self.check_l.pack(anchor="w", pady=6)
        wrap_to(self.check_l, c, 24)
        self.checks = ttk.Treeview(c, show="tree", height=7)
        self.checks.column("#0", width=600, stretch=True)
        self.checks.pack(fill="x")             # (fixed: the stats box below takes the rest, 142.58.51)
        self.checks.tag_configure("err", foreground="#b3261e")
        self.checks.tag_configure("warn", foreground="#8a6d00")
        self.checks.tag_configure("ok", foreground="#2e7d32")
        self.checks.tag_configure("acc", foreground="#666")
        self.checks.bind("<<TreeviewSelect>>", lambda e: self._pick_check())
        self.check_hint = (ttk.Label(c, text="Errors stop a build. Warnings never do; mark an element `hidden` "
                                     "(its inspector) or "
                  "`accept` a warning to keep it under --strict (SPEC.md 142.58.5).", wraplength=520,
                  foreground="#444"))
        self.check_hint.pack(anchor="w", pady=(6, 0))
        wrap_to(self.check_hint, c, 24)
        # SPEC.md 142.58.51: the course's STATS, off the last full check's compile (bbedjob.course_stats)
        sf = ttk.LabelFrame(c, text="Course stats", padding=6)
        sf.pack(fill="both", expand=True, pady=(8, 0))
        self.stats = tk.Text(sf, height=16, width=70, wrap="word", borderwidth=0, takefocus=0,
                             background=self.root.cget("background"), font="TkDefaultFont", tabs=(170,),
                             spacing1=1, spacing3=1)
        sb = ttk.Scrollbar(sf, orient="vertical", command=self.stats.yview)
        self.stats.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.stats.pack(side="left", fill="both", expand=True)
        self.stats.tag_configure("row", lmargin1=0, lmargin2=170)     # (a wrapped figure hangs under its column)
        self.stats.tag_configure("label", foreground="#444")
        self.stats.tag_configure("near", foreground="#8a6d00")
        self.stats.tag_configure("over", foreground="#b3261e")
        self.stats.tag_configure("above", foreground="#1a4fa0")
        self.stats.tag_configure("head", foreground="#222", font="TkHeadingFont", spacing1=6)
        self.stats.config(state="disabled")

    def put_in_game(self):
        """ADD TO THE GAME (SPEC.md 142.58.17): tools/bbgame.py as a process - BONANZA.O88 with the shipped
        courses and this one on the pathway's pad 0, or a floppy holding it (an .img name)"""
        import shutil
        from tkinter import filedialog, messagebox
        if not self.doc.path or self.doc.dirty:
            messagebox.showinfo(TITLE, "Save the course first: the game is made from the file on disk.")
            return
        out = filedialog.asksaveasfilename(
            title="Put this course in the game: save the game as", initialfile="BONANZA.O88",
            defaultextension=".o88", initialdir=self.cfg.get("dir"),
            filetypes=[("The game (BONANZA.O88)", "*.o88"), ("A floppy with the game (1.44 MB)", "*.img")])
        if not out:
            return
        trap = messagebox.askyesno(TITLE, "Check for softlocks first?\n\nNO TRAP searches every flag and pad for a "
                                   "place the ball can reach but never leave (a way to the goal for each ball). "
                                   "It only WARNS if it finds one (SPEC.md 142.14.4.1.6): the game is built either "
                                   "way, unless the course says `strict`. It can take minutes on a big course, "
                                   "and it cannot see every trick a player can do.", default="no")
        work = tempfile.mkdtemp(prefix="bbgame-")
        img = out.lower().endswith(".img")
        pk = os.path.join(work, "BONANZA.O88") if img else out
        is_map = bbedmap.is_map(self.doc.text())
        if is_map:                              # the pathway: the game with this map and the courses it names
            argv = [sys.executable, "-u", os.path.join(HERE, "bbgame.py"), pk, "--path", self.doc.path]
        else:
            name = B.parse(self.doc.text(), self.doc.path).name
            argv = [sys.executable, "-u", os.path.join(HERE, "bbgame.py"), pk, self.doc.path, "--pad0", name]
        argv += ["--disk", out, "--size", "1440"] if img else []
        argv += [] if trap else ["--no-trap"]
        self._msg("Putting the course in the game: compiling every course (minutes the first time)...")
        res = {}

        def go():
            r = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            res["r"] = r

        def wait():
            if "r" not in res:
                self.root.after(500, wait)
                return
            r = res["r"]
            shutil.rmtree(work, ignore_errors=True)
            if r.returncode == 0:
                self._msg("Wrote %s" % out)
                rep = [ln_ for ln_ in (r.stdout or "").splitlines() if " replaces the shipped " in ln_]
                messagebox.showinfo(TITLE, ("Wrote %s.\n\nThe game has this map, and the courses it names." % out)
                                    if is_map else ("Wrote %s.\n\n%s." % (out, rep[0].split(": ", 1)[1].capitalize())
                                                    if rep else "Wrote %s.\n\nYour course is on the pathway's "
                                                    "first pad: Play Game, then Enter plays it." % out))
            else:
                self._msg("The game was not made")
                messagebox.showerror(TITLE, (r.stderr or r.stdout).strip()[-1500:] or "bbgame.py failed")

        threading.Thread(target=go, daemon=True).start()
        self.root.after(500, wait)

    def _build_source_tab(self):
        """SPEC.md 142.58.38: the course's text, EDITABLE - typing changes a working copy; Apply (Ctrl+Enter, or
        leaving the tab) puts it in the course as ONE undo step through the checked edit (never refused: it is
        the author's own text, and a refusal shows in the problems list), Revert throws it away. The gutter's
        line numbers are read-only: a double-click there (or a Ctrl-double-click in the text) selects that
        line's part"""
        tk, ttk = self.tk, self.ttk
        f = ttk.Frame(self.nb)
        self.nb.add(f, text="Source")
        bar = ttk.Frame(f, padding=(4, 3))
        bar.pack(side="top", fill="x")
        ttk.Button(bar, text="Apply", command=self.src_apply).pack(side="left")
        ttk.Button(bar, text="Revert", command=self.src_revert).pack(side="left", padx=4)
        self.src_l = ttk.Label(bar, text="", foreground="#444")
        self.src_l.pack(side="left", padx=8)
        body = ttk.Frame(f)
        body.pack(side="top", fill="both", expand=True)
        self.src_g = tk.Text(body, wrap="none", font=("TkFixedFont", 10), width=6, takefocus=0, cursor="arrow",
                             background="#eeeeee", foreground="#666", borderwidth=0)
        self.src_t = tk.Text(body, wrap="none", font=("TkFixedFont", 10), undo=True, maxundo=-1)
        ys = ttk.Scrollbar(body, orient="vertical", command=self._src_yview)

        def ysync(lo, hi):
            ys.set(lo, hi)
            self.src_g.yview_moveto(lo)
        self.src_t.configure(yscrollcommand=ysync)
        self.src_g.configure(yscrollcommand=lambda lo, hi: None)
        self.src_g.pack(side="left", fill="y")
        self.src_t.pack(side="left", fill="both", expand=True)
        ys.pack(side="right", fill="y")
        for w in (self.src_t, self.src_g):
            w.tag_configure("sel_line", background="#fff3c4")
            w.tag_configure("err_line", background="#fde2df")
            w.tag_configure("cmt", foreground="#777")
        self.src_g.bind("<Double-Button-1>", self._src_pick)
        self.src_g.bind("<Button-1>", lambda e: "break")
        self.src_t.bind("<Control-Double-Button-1>", self._src_pick)
        t = self.src_t                  # (the window's own keys - Ctrl+Z the COURSE's undo, Ctrl+D duplicate -
        t.bindtags((str(t), "Text", str(self.root)))     # are not the text's: it keeps its own)
        t.bind("<Control-Return>", lambda e: (self.src_apply(), "break")[1])
        t.bind("<Control-s>", lambda e: (self.src_apply(), self.save(), "break")[2])
        t.bind("<<Modified>>", self._src_modified)
        self.src_dirty = False
        self.src_filling = False
        self.src_g.configure(state="disabled")

    def _src_yview(self, *a):
        self.src_t.yview(*a)
        self.src_g.yview(*a)

    def _src_modified(self, e=None):
        if self.src_filling or not self.src_t.edit_modified():
            return
        self.src_dirty = True
        self.src_l.config(text="Edited - Apply (Ctrl+Enter) puts it in the course, Revert throws it away")

    def _src_text(self):
        """the working copy as the course's text (the Text widget's own final newline taken off)"""
        txt = self.src_t.get("1.0", "end-1c")
        return txt

    def src_apply(self):
        """the working copy into the course: one undo step, checked like any other edit but never undone"""
        if not self.src_dirty:
            return
        text = self._src_text()
        self.src_dirty = False
        self.src_l.config(text="")
        if text.split("\n") == self.doc.lines:
            return
        self.sel, self.sels = None, []
        self._edit(self.doc.set_text, text, label="edit the source", _allow=True)
        self._fill_source()
        err = self.doc.analysis()["error"]
        if err:                         # SPEC.md 142.58.56: an error shows where it was made, over this tab
            self._error("Applied the text. It does not build: %s" % explain(err).split("\n")[0])
        else:
            self._msg("Applied the text (one undo step)")

    def src_revert(self):
        self.src_dirty = False
        self.src_l.config(text="")
        self._fill_source()

    # -- files ------------------------------------------------------------
    def new(self):
        if not self._discard_ok():
            return
        text = ('course NEW "New course"\nwidth 64\nball rubber\nmusic fairway\n\n'
                "floor rect 4 4 14 12 flat 4\nstart 5 5\ngoal rect 12 10 14 12 flat 4\nclock 13 9\n"
                "target 30\nway 5 5\nway 13 11\n")     # (what the game build asks of every course: SPEC.md 142.58.23)
        self._set_doc(E.Document(text))

    def open_dialog(self):
        from tkinter import filedialog
        p = filedialog.askopenfilename(title="Open a course", filetypes=[("Courses", "*.bbc"), ("All", "*")],
                                       initialdir=self.cfg.get("dir") or os.path.join(B.ROOT, "apps", "bonanza",
                                                                                     "courses"))
        if p:
            self.open(p)

    def open(self, path):
        if not self._discard_ok():
            return
        try:
            d = E.Document.load(path)
        except (OSError, UnicodeDecodeError) as e:
            self._msg("Cannot open %s: %s" % (path, e))
            return
        self.cfg["dir"] = os.path.dirname(os.path.abspath(path))
        rec = [p for p in self.cfg.get("recent", []) if p != os.path.abspath(path)]
        self.cfg["recent"] = [os.path.abspath(path)] + rec[:9]
        save_config(self.cfg)
        self._set_doc(d)

    def _set_doc(self, d):
        self.doc.listeners = []
        self.doc = d
        d.listeners.append(self._changed)
        self.sel = None
        self.area = None
        self.good = None
        self.pic = None
        self.check = None
        self.cv_dirty = False                   # SPEC.md 142.58.55: another course: its own settings, not these
        self._banner(None)
        self._fill_recent()
        self._changed("open")
        self.root.after(50, self._fit)
        if bbedmap.is_map(d.text()):            # a pathway opens on its Map tab (SPEC.md 142.58.20)
            self.nb.select(self.map.frame)

    def save(self):
        if self.cv_dirty:                       # SPEC.md 142.58.55: the Course tab's typed fields go in first
            self.apply_course()
        if self.doc.path is None:
            return self.save_as()
        try:
            self.doc.save()
        except E.EditError as e:
            from tkinter import messagebox
            if messagebox.askyesno(TITLE, "%s\n\nOverwrite the file on disk?" % e):
                self.doc.save(force=True)
            else:
                return
        self._msg("Saved %s" % self.doc.path)
        self._title()

    def save_as(self):
        if self.cv_dirty:                       # SPEC.md 142.58.55
            self.apply_course()
        from tkinter import filedialog
        p = filedialog.asksaveasfilename(title="Save the course", defaultextension=".bbc",
                                         filetypes=[("Courses", "*.bbc")], initialdir=self.cfg.get("dir"))
        if p:
            self.doc.save(p, force=True)
            self._msg("Saved %s" % p)
            self._title()

    def reload(self):
        if self.doc.path and self._discard_ok():
            self.open(self.doc.path)

    def _discard_ok(self):
        if not self.doc.dirty and not self.cv_dirty:    # (unapplied Course tab fields are unsaved work too)
            return True
        from tkinter import messagebox
        return messagebox.askyesno(TITLE, "The course has unsaved changes. Discard them?")

    def _focus(self, e):
        if e.widget is not self.root or not self.doc.path:
            return
        if self.doc.changed_on_disk() and not getattr(self, "_asked_disk", False):
            self._asked_disk = True
            from tkinter import messagebox
            if messagebox.askyesno(TITLE, "%s changed on disk. Reload it?%s" % (
                    os.path.basename(self.doc.path), "\n\nYour unsaved edits would be lost." if self.doc.dirty
                    else "")):
                self.doc.saved_text = self.doc.text()
                self.open(self.doc.path)
            else:
                self.doc.stamp = E.file_stamp(self.doc.path)
            self._asked_disk = False

    def quit(self):
        if not self._discard_ok():
            return
        self.cancel_jobs()
        self.cfg["geometry"] = self.root.geometry()
        save_config(self.cfg)
        self.root.destroy()

    def _fill_recent(self):
        self.recent_menu.delete(0, "end")
        for p in self.cfg.get("recent", []):
            self.recent_menu.add_command(label=p, command=lambda p=p: self.open(p))

    def _title(self):
        nm = os.path.basename(self.doc.path) if self.doc.path else "untitled"
        self.root.title("%s%s - %s" % (nm, " *" if self.doc.dirty else "", TITLE))

    # -- edits ------------------------------------------------------------
    _hushed = None          # (inside one edit's own steps: their notices, made one change at its end - _edit)

    def _changed(self, what):
        if self._hushed is not None:
            self._hushed.append(what)
            return
        self._title()
        a = self.doc.analysis()
        if a["cells"] and not a["error"]:
            self.good = a
        if self.sel is not None and (self.sel > len(self.doc.lines) or not self.doc.lines[self.sel - 1].strip()
                                     or self.doc.lines[self.sel - 1].lstrip().startswith("#")):
            self.sel = None
        self._redraw()
        self._fill_inspector()
        self._fill_course()
        self._fill_source()
        self._fill_problems()
        if getattr(self, "map", None) and self.map.shown():
            self.map.refresh()
        self._activity()
        self._schedule_jobs()
        if a["error"]:
            self._msg(a["error"])

    def undo(self):
        lab = self.doc.undo()
        self._msg("Undid: %s" % lab if lab else "Nothing to undo")

    def redo(self):
        lab = self.doc.redo()
        self._msg("Redid: %s" % lab if lab else "Nothing to redo")

    def _edit(self, fn, *a, _allow=False, **kw):
        """every edit the window makes: done, `uses` added for it, and KEPT. SPEC.md 142.58.62 (the owner,
        2026-11-29): an edit is never undone behind the author's back - one that leaves the course refused where
        it was not before stays in the course, the banner saying why in plain words with an Undo button, the
        problems list showing it red, and a warning it adds is named in the status line. SPEC.md 142.58.38:
        "where it was not before" is by the error's IDENTITY (its statement and words, not its line number)
        against every error the course was already refused for - and what only made sense on ground the edit
        removed (a float floating nothing, its paint) goes with it"""
        snap = self.doc.snapshot()
        before = self.doc.analysis()["error"]
        w0 = self.doc.analysis().get("warnings", [])
        known = self.doc.error_keys() if before else set()
        n0 = len(self.doc.undo_stack)
        m0 = [(x, y) for _l, x, y, b_ in self._ways() if b_ is None] \
            if hasattr(self, "_ways") else None     # (SPEC.md 142.58.82: the forks' main points)
        self._hushed = []                       # (SPEC.md 142.58.85: the steps of ONE edit - a noocclude rewritten as
        try:                                    # 34 lines is 68 - make ONE change: redrawn and scheduled once)
            r = fn(*a, **kw)
        except E.EditError as e:
            self._error(str(e))
            return None
        finally:
            hushed, self._hushed = self._hushed, None
            if hushed:
                self._changed(hushed[-1])
        added = self.doc.auto_uses()
        # SPEC.md 142.58.57: a part past the grid's edge moves the WHOLE course back inside, when there is room
        shift = self.doc.auto_shift() if len(self.doc.undo_stack) > n0 and not E._GRID_ERR.search(before or "") \
            else None
        self.doc.last_shift = shift.get("moved") if shift else None
        if self.doc.last_shift:
            added += self.doc.auto_uses()       # (a refusal the grid's hid: the part's family)
        band = self.doc.auto_band()
        self._note = ("The course grew past the game's picture, so the builder %s. " % band) if band else ""
        if shift and shift.get("moved"):
            self._note = ("It reached the edge of the course's grid, so the builder moved the whole course %s "
                          "(every part with it; the picture is the same). " % shift_words(*shift["moved"])) + self._note
        if m0 is not None and len(self.doc.undo_stack) > n0 and App._carry_forks(self, m0):
            self.doc.merge_since(n0)            # (SPEC.md 142.58.82: renumbered in the same undo step)
            self._note += "Branch forks renumbered with the main route. "
        if len(self.doc.undo_stack) > n0:
            gone = self.doc.drop_dependents(snap)
            if gone:
                self.doc.merge_since(n0)
                self._note += "Taken with the ground under it (nothing left to hang or paint): %s. " % "; ".join(
                    "`%s`" % code for _ln, code in gone)
        after = self.doc.analysis()["error"]

        def new(err):
            return err and self.doc.err_key(err) not in known
        if new(after) and E.Document.WAY_ERR.search(after) and len(self.doc.undo_stack) > n0:
            moved = self.doc.relocate_ways()        # SPEC.md 142.58.22: a route point the edit stranded moves
            if moved:                               # to the nearest floor, in the same undo step
                self.doc.merge_since(n0)
                self._note += "Route point%s moved to stay on the floor: %s. " % (
                    "s" if len(moved) > 1 else "", "; ".join("line %d to %d, %d" % (ln, n[0], n[1])
                                                             for ln, _o, n in moved))
                after = self.doc.analysis()["error"]
        self.edit_note = self._note             # (what the edit did besides: a caller's own message keeps it)
        if new(after) and not _allow and len(self.doc.undo_stack) > n0:
            # SPEC.md 142.58.62 (the owner, 2026-11-29): an edit is NEVER undone behind the author's back. What
            # the course cannot be built with stays in the editor, marked - the banner says what and offers
            # Undo, the problems list shows it red with its cells - and the next edit can fix it
            self.undo_mark = (self.doc.text(), len(self.doc.undo_stack))
            if shift and shift.get("refused"):      # (no room to move the course over)
                why = "it reaches the edge of the course's grid, and %s." % shift["refused"]
            else:
                why = explain(after)
            self._msg("Done, but the course cannot be built like this - the red line in the list below says why")
            self._banner("Kept, but the course cannot be built like this (Undo takes the change back): %s" % why,
                         keep=True)
        else:
            self._banner(None)
        warned = self._new_warnings(w0) if len(self.doc.undo_stack) > n0 else []
        self.edit_warned = warned
        if new(after) and not _allow and len(self.doc.undo_stack) > n0:
            pass
        elif after and len(self.doc.undo_stack) > n0:
            self._msg("Done. The course was refused before this edit and still is, for the same reason - the "
                      "red line in the list below says what, and clicking it shows the part: %s"
                      % explain(after).split("\n")[0])
        elif self._note and len(self.doc.undo_stack) > n0:
            self._msg("Done.")
        if warned:                              # SPEC.md 142.58.62: what the build will only WARN about
            self._msg("Done, with %d new warning%s (the list below; nothing is refused): %s" % (
                len(warned), "" if len(warned) == 1 else "s", warned[0]["msg"].split(": ", 1)[-1][:160]))
        plus, minus = [n for n in added if not n.startswith("-")], [n[1:] for n in added if n.startswith("-")]
        if plus:
            self._msg("Added `uses %s`: the course needs it for the part you added" % " ".join(plus))
        if minus:
            self._msg("Took `%s` off the `uses` line: nothing in the course uses it now" % " ".join(minus))
        return r

    def _new_warnings(self, w0):
        """SPEC.md 142.58.62: the cheap check's warnings the edit added (by their words, line numbers aside), not
        accepted - against W0, the warnings before it"""
        import re

        def key(w):
            return (w["kind"], re.sub(r"^[^:]*:\d+: ", "", w["msg"]))
        was = {key(w) for w in w0}
        return [w for w in self.doc.analysis().get("warnings", []) if not w["accepted"] and key(w) not in was]

    def _fit_mouth(self, e, text):
        """SPEC.md 142.58.41: a job refused TEXT because a tube's exit mouth is not wholly on its last wall's face,
        naming the largest height that is - and that tube's height is one the BUILDER wrote (the palette's, the
        kind switch's, a trace's: Document.auto_mouth), never one the author typed: the height is set to the one
        that fits, folded into the edit that made TEXT (one undo step), and the status line says so. -> True when
        it did"""
        mf = e.get("mouth")
        if not mf or mf[1] is None or self.doc.text() != text or not self.doc.is_auto_mouth(mf[0]):
            return False
        line, h2 = mf
        n0 = len(self.doc.undo_stack)
        if not self._edit(self.doc.fit_mouth, line, h2):
            return False
        if n0:
            self.doc.merge_since(n0 - 1)
        new = self.doc.statement(line).code
        hs = E.mouth_height(new)
        sh = getattr(self, "shapes", None)
        pend = getattr(sh, "pending", None) if sh else None
        if pend and pend[0] == line:            # a shape's Try it: the fitted text is now the one it tried
            sh.pending = (line, new, dict(pend[2], height=float(hs)), pend[3], self.doc.text())
        if sh and sh.line == line:
            sh.sh, sh.draft = bbedshape.parse(new.split()), None
        self.select(line)
        self._msg("Mouth height set to %s: the most its wall's face holds (line %d; Ctrl+Z takes the tube back)"
                  % (hs, line))
        return True

    def _banner(self, text, keep=False):
        if not text:
            if self.banner_shown:
                self.banner.pack_forget()
                self.banner_shown = False
            return
        self.banner_l.config(text=text)
        if keep:
            self.banner_keep.pack(side="right", padx=6, before=self.banner_l)
        else:
            self.banner_keep.pack_forget()
        if not self.banner_shown:
            self.banner.pack(side="top", fill="x", before=self.nb)
            self.banner_shown = True

    def _error(self, text):
        """SPEC.md 142.58.56: an error from any tab - the window's banner (over every tab) and the status bar"""
        self._msg(text)
        self._banner(text)

    def _fit_banner(self):
        w = self.banner.winfo_width() - self.banner_dismiss.winfo_reqwidth() - 40 - (
            self.banner_keep.winfo_reqwidth() + 12 if self.banner_keep.winfo_manager() else 0)
        if w > 100 and abs(int(self.banner_l.cget("wraplength")) - w) > 2:
            self.banner_l.config(wraplength=w)

    def _undo_banner(self):
        """SPEC.md 142.58.62: the banner's Undo - the change it names taken back, when the course is still the
        text that change left (a later edit came first: Ctrl+Z is the author's to use)"""
        mark, self.undo_mark = getattr(self, "undo_mark", None), None
        self._banner(None)
        if mark and mark == (self.doc.text(), len(self.doc.undo_stack)):
            self.undo()
        elif mark:
            self._msg("The course has changed since: Ctrl+Z steps back through the changes")

    def delete(self):
        lines = sorted(set(self.sels) | ({self.sel} if self.sel else set()), reverse=True)
        if not lines:
            return
        self.sel, self.sels = None, []

        def rm():
            with self.doc.group("delete"):
                for ln in lines:
                    self.doc.remove(ln)
            return True
        # SPEC.md 142.58.38: deleting the very part the course is refused for is never refused itself
        self._edit(rm, _allow=self.doc.analysis()["error_line"] in lines)

    def duplicate(self):
        if not self.sel:
            return
        st = self.doc.statement(self.sel)
        n = self._edit(self.doc.insert, st.code, after=self.sel, label="duplicate %s" % st.subkind)
        if n:
            self.sel = n
            if E.coord_slots(st.toks):
                self._edit(self.doc.move, n, 1, 1, label="duplicate %s" % st.subkind)

    # -- SPEC.md 142.58.57: several parts moved together; copy, cut and paste ---------------------------------
    def _selected(self):
        return sorted(set(self.sels) | ({self.sel} if self.sel else set()))

    def _reselect(self, codes):
        """select the statements holding CODES after an edit (moved over by a whole-course shift, when one came
        with it) -> their lines"""
        sh = getattr(self.doc, "last_shift", None)
        if sh:
            codes = [E.shifted_code(c, sh[0], sh[1]) for c in codes]
        lines = self.doc.lines_of(codes)
        self.sels, self.sel = list(lines), (lines[-1] if lines else None)
        if lines:
            self.select(lines[-1], add=False)
            self.sels = list(lines)
            self._fill_inspector()
            self._redraw()
        return lines

    def move_multi(self, dx, dy):
        """several selected parts dragged (or nudged) together by (DX, DY) whole cells: each keeps its own
        shape and height; a floor's, wall's or goal's own paint and hang and what stands wholly on it ride along
        (142.58.34); the ground they land on is cut away under them; ONE checked edit"""
        sel = [ln for ln in self._selected() if E.coord_slots(self.doc.statement(ln).toks)]
        if not sel:
            return None
        block = set(sel)
        for ln in sel:
            st = self.doc.statement(ln)
            if st.kind in ("floor", "wall", "goal"):
                block.update(self._companions(ln))
                sh = self._shape(st)
                if sh:
                    block.update(self.doc.paint_in(sh[2], skip=block))
                    block.update(w for w, _c in self.doc.riders(sh[2], skip=block)[0])
        bc = self.doc.block_codes(sorted(block), dx, dy)     # (a teleport's exit stays unless its floor moves)
        codes = [bc[ln] for ln in sel]
        held = (self.sel, list(self.sels))
        self.sel, self.sels = None, []          # (the edit renumbers lines: the selection is found again after)
        r = self._edit(self.doc.move_block, sorted(block), dx, dy, label="move %d parts" % len(sel))
        if not r:
            self.sel, self.sels = held          # (refused and undone: the same lines again)
            self._fill_inspector()
            self._redraw()
        if r:
            self._reselect(codes)
            rode = len(block) - len(sel)
            self._msg(getattr(self, "edit_note", "") + "Moved %d parts %s%s" % (
                len(sel), shift_words(dx, dy).split(" (")[0],
                (", with %d that ride%s on them" % (rode, "" if rode == 1 else "s")) if rode else ""))
        return r

    def _clip_key(self, e, fn):
        """Ctrl+C, Ctrl+V, Ctrl+X: the course's on the Build tab, a text field's own in a field"""
        if isinstance(e.widget, (self.tk.Entry, self.ttk.Entry, self.tk.Text, self.ttk.Spinbox, self.ttk.Combobox)):
            return None
        try:
            if self.nb.index("current") != 0:
                return None
        except self.tk.TclError:
            return None
        fn()
        return "break"

    def copy_sel(self):
        """the selected statement or statements as course text: to the builder's clipboard and the system's"""
        lines = self._selected()
        if not lines:
            self._msg("Select a part (Ctrl-click for several) to copy it")
            return None
        codes, skipped = self.doc.copy_codes(lines)
        if not codes:
            self._msg("Nothing to copy: %s %s the course's own, not a part" % (
                ", ".join("`%s`" % k for k in skipped), "is" if len(skipped) == 1 else "are"))
            return None
        self.clip = "\n".join(codes) + "\n"
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.clip)
        except Exception:
            pass
        self._msg("Copied %d part%s%s. Ctrl+V pastes %s - into the selected area, else at the pointer when it is over the plan" % (
            len(codes), "" if len(codes) == 1 else "s",
            (" (left out %s: a course has one)" % ", ".join("`%s`" % k for k in sorted(set(skipped))))
            if skipped else "", "it" if len(codes) == 1 else "them"))
        return codes

    def cut_sel(self):
        if self.copy_sel():
            self.delete()

    def _pointer_cell(self):
        """the plan cell under the pointer, or None (not over the plan, or the Iso view)"""
        try:
            if self.view.get() != "plan":
                return None
            c = self.cv
            x, y = c.winfo_pointerx() - c.winfo_rootx(), c.winfo_pointery() - c.winfo_rooty()
            if not (0 <= x < c.winfo_width() and 0 <= y < c.winfo_height()):
                return None

            class _E(object):
                pass
            ev = _E()
            ev.x, ev.y = x, y
            return self._cell_at(ev)
        except Exception:
            return None

    def paste(self, text=None, at=False):
        """SPEC.md 142.58.57: the clipboard's statements (this builder's copy, or course text copied from anywhere)
        added as new parts - the first of them in the selected area's top-left cell, else at the pointer's cell
        when it is over the plan (142.58.60), else one cell over (diagonally) from
        where they were, as far as it takes not to lie exactly on a copy - then selected, so they can be dragged.
        AT: a cell (a test's pointer); False asks the pointer"""
        if text is None:
            text = None
            try:
                text = self.root.clipboard_get()
            except Exception:
                pass
            text = text or getattr(self, "clip", None)
        if not text or not text.strip():
            self._msg("Nothing to paste: copy a part first (select it, Ctrl+C)")
            return None
        # SPEC.md 142.58.60: into the selected AREA when there is one (its top-left cell, wherever the pointer
        # is - a menu's Paste has it off the plan), else at the pointer's cell, else one cell over
        cell = ((self.area[0], self.area[1]) if self.area else self._pointer_cell()) if at is False else at
        codes, (dx, dy), notes = self.doc.paste_plan(text, at=cell)
        if not codes:
            self._error("Nothing to paste: the clipboard holds no part a course can take twice%s" % (
                " (" + "; ".join(notes) + ")" if notes else ""))
            return None
        self.sel, self.sels = None, []          # (the paste renumbers lines; the pasted set is selected after)
        r = self._edit(self.doc.paste, codes, label="paste %d part%s" % (len(codes), "" if len(codes) == 1 else "s"))
        if not r:
            self._fill_inspector()
            self._redraw()
        if r:
            self.area = None                    # (the pasted set is the selection now, not the area)
            lines = self._reselect(codes)
            self._msg(getattr(self, "edit_note", "") + "Pasted %d part%s %s%s - selected, so a drag moves them" % (
                len(codes), "" if len(codes) == 1 else "s",
                "at x %d, y %d" % tuple(v + w for v, w in zip(cell, getattr(self.doc, "last_shift", None) or (0, 0)))
                if cell else "%d cell%s over" % (dx, "" if dx == 1 else "s"),
                "; " + "; ".join(notes) if notes else ""))
            return lines
        return None

    def apply_raw(self):
        if not self.sel:
            code = self.raw.get().strip()
            if code:
                n = self._edit(self.doc.insert, code)
                if n:
                    self.select(n)
            return
        self._edit(self.doc.set_statement, self.sel, self.raw.get())

    def _key_delete(self, e):
        if isinstance(e.widget, (self.tk.Entry, self.ttk.Entry, self.tk.Text, self.ttk.Spinbox)):
            return
        if self.sel:
            self.delete()
        elif self.area:
            self.clear_area()

    def _parts_in_area(self, whole=True):
        """the lines of the parts lying in the selected area: wholly inside it (WHOLE), else touching it"""
        x0, y0, x1, y1 = self.area
        a = self.doc.analysis()
        foot = {}
        for c, d in a["cells"].items():
            foot.setdefault(d["line"], set()).add(c)
        for it in a["items"]:
            foot.setdefault(it["line"], set()).update(it["cells"])
        test = all if whole else any
        return sorted(ln for ln, cs in foot.items() if ln and cs and test(x0 <= x <= x1 and y0 <= y <= y1
                                                                         for x, y in cs))

    def select_area(self, whole=True):
        """SPEC.md 142.58.59: the area's parts made the selection - wholly inside it, or every one touching it -
        so a drag moves them together, Ctrl+C copies them and Delete removes them"""
        if not self.area:
            return
        lines = self._parts_in_area(whole)
        if not lines:
            self._msg("Nothing lies %s the area" % ("wholly inside" if whole else "in"))
            return
        self.area = None
        self.select(lines[-1])
        self.sels = list(lines)
        self._fill_inspector()
        self._redraw()
        self._msg("%d part%s selected: drag one to move them all, Ctrl+C copies them, Delete removes them; "
                  "Ctrl-click adds or drops one" % (len(lines), "" if len(lines) == 1 else "s"))

    def clear_area(self):
        """remove every part whose whole footprint is inside the selected area (one undo step)"""
        gone = self._parts_in_area(True)[::-1]
        if not gone:
            self._msg("Nothing lies wholly inside the area; click a part to delete it")
            return

        def rm():
            new = [l_ for i, l_ in enumerate(self.doc.lines, 1) if i not in set(gone)]
            self.doc._commit("clear the area", new)
        self._edit(rm)

    def _nudge(self, e, dx, dy):
        if isinstance(e.widget, (self.tk.Entry, self.ttk.Entry, self.tk.Text, self.ttk.Spinbox,
                                 self.ttk.Treeview)) or not self.sel:
            return
        if len(self._selected()) > 1:           # SPEC.md 142.58.57: several selected move together
            self.move_multi(dx, dy)
        elif E.coord_slots(self.doc.statement(self.sel).toks):
            self.move_sel(dx, dy)
        return "break"

    def _ground_row(self, g):
        """SPEC.md 142.58.96: the Background dropdown (the sixteen by number and name) and its swatch"""
        tk, ttk = self.tk, self.ttk
        fr = ttk.Frame(g)
        ttk.Combobox(fr, textvariable=self.cv_ground, values=GROUND_CHOICES, width=16, state="readonly"
                     ).pack(side="left")
        sw = tk.Label(fr, width=3, relief="solid", borderwidth=1, background="#000000")
        sw.pack(side="left", padx=(6, 0))

        def show(*a):
            n = ground_number(self.cv_ground.get())
            sw.config(background="#%02x%02x%02x" % J.CGA16[n or 0][1])
        self.cv_ground.trace_add("write", show)
        return fr

    def _cv_vars(self):
        """every variable the Course tab's fields hold"""
        return [getattr(self, k) for k in ("cv_title", "cv_name", "cv_width", "cv_ball", "cv_music", "cv_pal",
                                           "cv_ground", "cv_gstyle", "cv_target", "cv_limit", "cv_gold", "cv_silver",
                                           "cv_cstrict", "cv_mbanded", "cv_lock", "cv_over", "cv_overc")] + \
            [self.cv_stops[e] for e in B.STOP_EDGES]

    def _cv_touched(self):
        if self.cv_filling:
            return
        self.cv_dirty = True
        self._cv_mark()

    def _cv_mark(self):
        n = getattr(self, "cv_note", None)
        if n is not None:
            n.config(text="Changed - not applied yet (Apply, or Save applies it)" if self.cv_dirty else "")

    def apply_course(self):
        """SPEC.md 142.58.55: the fields read, the course edited, the tab clean again - unless the edit was
        refused and undone, when what was typed is put back, still not applied"""
        typed = [v.get() for v in self._cv_vars()]
        text0 = self.doc.text()
        self.cv_dirty = False                       # (the edit's own refill now shows the course)
        self._edit(self._apply_course)
        if self.doc.text() == text0 and typed != [v.get() for v in self._cv_vars()]:
            self.cv_filling = True
            try:
                for v, x in zip(self._cv_vars(), typed):
                    v.set(x)
            finally:
                self.cv_filling = False
            self.cv_dirty = True
        self._cv_mark()

    def _apply_course(self):
        d = self.doc
        sts = {s.kind: s for s in d.statements()}
        cv = {k: getattr(self, k).get() for k in ("cv_title", "cv_name", "cv_width", "cv_ball", "cv_music", "cv_pal",
                                                  "cv_ground", "cv_gstyle", "cv_target", "cv_limit", "cv_gold", "cv_silver",
                                                  "cv_cstrict", "cv_mbanded", "cv_lock")}
        stops = [e for e in B.STOP_EDGES if self.cv_stops[e].get()]
        if stops and self.cv_over.get():            # SPEC.md 142.45.6: the span, after the edges
            stops += ["over"] + self.cv_overc.get().split()
        # (read EVERY field first: an edit below refills the Course tab from the course, which wiped what was typed
        # into the fields not yet read - the medals vanished after a `limit` was written)

        def put(kind, code):
            if code is None:
                if kind in sts:
                    d.remove(sts[kind].line, label="course settings")
                return
            if kind in sts:
                if sts[kind].code != code:
                    d.set_statement(sts[kind].line, code, label="course settings")
            else:
                anchor = [s.line for s in d.statements() if s.kind in ("course", "width", "ball", "uses")]
                d.insert(code, after=anchor[-1] if anchor else 0, label="course settings")
            sts.update({s.kind: s for s in d.statements()})
        n0 = len(d.undo_stack)                      # (SPEC.md 142.58.96: every field written is ONE undo step)
        try:
            title = cv["cv_title"].strip().replace('"', "")
            put("course", '%s "%s"' % ("course " + (cv["cv_name"].strip().upper() or "NEW"), title or "Course"))
            put("width", "width %s" % (cv["cv_width"] or "64"))
            put("ball", "ball %s" % cv["cv_ball"] if cv["cv_ball"] else None)
            m = cv["cv_music"]
            put("music", None if m in ("", "(default)") else "music %s" % m)
            put("palette", palette_code(cv["cv_pal"], cv["cv_ground"]))     # SPEC.md 142.58.96
            g = cv["cv_gstyle"]
            put("gatestyle", None if g in ("", "(default)") else "gatestyle %s" % g)
            t = cv["cv_target"]
            put("target", None if t in ("", "(none)") else "target %s" % t)
            lim = cv["cv_limit"].strip()
            put("limit", "limit %s" % lim if lim else None)
            gd, sv = cv["cv_gold"].strip(), cv["cv_silver"].strip()
            put("medals", "medals %s %s" % (gd, sv) if gd and sv else None)
            put("strict", "strict" if cv["cv_cstrict"] else None)
            put("masks", "masks banded" if cv["cv_mbanded"] else None)
            put("lock", "lock across" if cv["cv_lock"] else None)          # SPEC.md 142.45
            put("stop", "stop " + " ".join(stops) if stops else None)      # SPEC.md 142.45.4 - 142.45.6
        except E.EditError as e:
            self._error(str(e))
        d.merge_since(n0, "course settings")
        return True

    # -- the palette --------------------------------------------------------
    def _fill_palette(self):
        q = self.find.get().strip().lower()
        self.pal.delete(*self.pal.get_children())
        self.pal_items = {}
        for grp, items in PALETTE:
            shown = [it for it in items if not q or q in it[0].lower() or q in it[3].lower() or q in it[2].lower()]
            if not shown:
                continue
            gid = self.pal.insert("", "end", text=grp,
                                  open=bool(q) or grp in ("Ground", "Diagonals and corners", "Game"))
            for it in shown:
                iid = self.pal.insert(gid, "end", text=it[0])
                self.pal_items[iid] = it

    def _pick_part(self):
        sel = self.pal.selection()
        it = self.pal_items.get(sel[0]) if sel else None
        if not self._is_path_part(it):
            self.path_pick = []
        self.part = it
        self._fill_add()
        self._redraw()

    # -- a path traced on the plan (SPEC.md 142.58.27) -----------------------------
    @staticmethod
    def _is_path_part(it):
        return bool(it) and it[0].split()[0] in ("Tube", "Chute")

    def _trace(self, cell):
        """Ctrl-click with a Tube or Chute chosen: CELL added to the path traced on the plan (clicked again: the
        last cell taken off)"""
        pp = self.path_pick
        if pp and pp[-1] == cell:
            pp.pop()
        elif cell not in pp:
            pp.append(cell)
        self._fill_add()
        self._redraw()

    def _add_traced(self, it):
        """the chosen Tube or Chute laid along the traced path: its turns found (each leg along an axis), the
        tube's body its own (the compiler lays it), an end off the floor given a floor tile at the height of
        the nearest floor - then shown on the Shapes tab to draft further. SPEC.md 142.58.41: ground goes only on
        an EMPTY cell, never over one the course has (a wall stays a wall); a tube traced onto a wall with a floor
        next along its last leg comes out on that floor, the wall its last body cell (a DROP's mouth on its face)"""
        pts = bbedshape.axis_path([[x, y, None] for (x, y) in self.path_pick])
        if len(pts) < 2:
            self._msg("Trace at least two cells (Ctrl-click them on the plan)")
            return
        a = self.doc.analysis()
        onto = None
        if it[0].split()[0] == "Tube":
            end, prev = pts[-1], pts[-2]
            dx, dy = (end[0] > prev[0]) - (end[0] < prev[0]), (end[1] > prev[1]) - (end[1] < prev[1])
            d = a["cells"].get((end[0], end[1]))
            nx = a["cells"].get((end[0] + dx, end[1] + dy))
            if d and d["kind"] == "wall" and nx and nx["kind"] in ("floor", "goal"):
                onto = (end[0], end[1])
                pts[-1] = [end[0] + dx, end[1] + dy, None]      # (along the last leg: still axis-legged)

        def floor_h(c):
            d = a["cells"].get(c)
            if d and d["kind"] in ("floor", "goal") and d["slope"] == (0, 0):
                return d["h"], False
            near = sorted((abs(q[0] - c[0]) + abs(q[1] - c[1]), dd["h"]) for q, dd in a["cells"].items()
                          if dd["kind"] in ("floor", "goal"))
            return (near[0][1] if near else 0.0), d is None    # (a cell the course has: never written over)
        h0, need0 = floor_h(tuple(pts[0][:2]))
        h1, need1 = floor_h(tuple(pts[-1][:2]))
        f = lambda v: ("%d" % v) if v == int(v) else ("%g" % v)      # noqa: E731
        ground = []
        if need0:
            ground.append("floor tile %d %d flat %s" % (pts[0][0], pts[0][1], f(h0)))
        if need1 and pts[-1][:2] != pts[0][:2]:
            ground.append("floor tile %d %d flat %s" % (pts[-1][0], pts[-1][1], f(h1)))
        kind = it[0].split()[0]
        if kind == "Tube":
            sub = it[2].split()[1]
            dx, dy = (pts[-1][0] > pts[-2][0]) - (pts[-1][0] < pts[-2][0]), (pts[-1][1] > pts[-2][1]) - (pts[-1][1] < pts[-2][1])
            sh = {"kind": "tube", "sub": sub, "width": 1, "ways": pts, "out": None,
                  "speed": [192 * dx, 192 * dy, 300] if sub == "launch" else None,
                  "height": 3.0 if sub == "drop" else None}
            if sub == "drop" and (dx, dy) not in ((1, 0), (0, 1)):
                sh["out"] = "+x" if dx == 0 else "+y"
        else:
            pts[0][2] = h0
            sh = {"kind": "chute", "width": 1, "prof": "round", "depth": 5, "ways": pts}
        code = bbedshape.code(sh)
        n_ = self._edit(self.doc.replace_area, None, ground=ground, then=[code], kinds=(),
                        label="add a %s along a path" % kind.lower())
        if n_ and E.mouth_height(code) is not None:     # (SPEC.md 142.58.41: the builder's height)
            self.doc.auto_mouth.add(code)
        if n_:
            self.path_pick = []
            ln = next((s_.line for s_ in reversed(self.doc.statements()) if s_.code == code), n_)
            self.select(ln)
            self._show_shape(ln)
            self._msg("Added a %s along the %d points you traced%s%s. Draft it further here; Try it puts a draft in."
                      % (kind.lower(), len(pts), " (with floor under an end)" if ground else "",
                         ", out onto the floor past the wall (%d, %d)" % onto if onto else ""))

    def _fit_shape(self, kind, area, h):
        """a hump, pit or chute fitted INSIDE the selected area (SPEC.md 142.58.30) - a hump's and a pit's position is
        a cell CORNER (a dome lays the 2 x 2 cells round it, a pit the cells within its radius), so the area's
        corner would put the shape half outside it: a hump a dome centred in a square area or a ridge the length
        of a long one, a pit centred at the largest radius it holds (2 - 4), a chute along the area's longer
        side through its middle"""
        x0, y0, x1, y1 = area
        w, ht = x1 - x0 + 1, y1 - y0 + 1
        f = lambda v: ("%d" % v) if v == int(v) else ("%g" % v)      # noqa: E731
        if kind in ("hump", "pit"):                     # SPEC.md 142.58.76: an AREA pit or hump over the whole area,
            return self._fit_area(kind, area, f(h))     # its depth or height one the area takes
        if w >= ht:                                     # a chute along x through the area's middle row
            return "chute 1 round depth 5 way %d %d %s way %d %d" % (x0, y0 + ht // 2, f(h), x1, y0 + ht // 2)
        return "chute 1 round depth 5 way %d %d %s way %d %d" % (x0 + w // 2, y0, f(h), x0 + w // 2, y1)

    def _fit_area(self, kind, area, z):
        """SPEC.md 142.58.76: `pit rect` / `hump rect` over the selected AREA (inclusive cells) - one cell clicked is
        a 2 x 2 hump or a 6 x 6 pit round it - its depth or height the STANDARD one (pit 16 px, hump 6) where the
        area takes it, else the most it takes (bbcourse.field_max), so a plain Add is never refused or warned of.
        An area under 2 cells across or over 16 along is said in plain words -> the statement, or None"""
        x0, y0, x1, y1 = area
        if (x0, y0) == (x1, y1):
            x0, y0, x1, y1 = (x0, y0, x0 + 1, y0 + 1) if kind == "hump" else (x0 - 2, y0 - 2, x0 + 3, y0 + 3)
        w, ht = x1 - x0 + 1, y1 - y0 + 1
        nm = "A pit" if kind == "pit" else "A hump"
        if min(w, ht) < B.FIELD_SIDEMIN:
            self._msg("%s needs an area at least 2 cells wide each way (this one is %d x %d): drag a wider area"
                      % (nm, w, ht))
            return None
        if max(w, ht) > B.FIELD_SIDE:
            self._msg("%s's area is at most %d cells along each side (this one is %d x %d): drag a smaller area"
                      % (nm, B.FIELD_SIDE, w, ht))
            return None
        r = (x0, y0, x1 + 1, y1 + 1)
        if kind == "pit":
            d = B.pit_depth_max(*r)
            if d is None:
                self._msg("A pit does not fit an area %d x %d: drag a bigger one" % (w, ht))
                return None
            return "pit rect %d %d %d %d %s depth %d" % (r + (z, min(B.PIT_STD, d)))
        hm = B.hump_height_max(*r)
        if hm is None:
            self._msg("A hump does not fit an area %d x %d: drag a bigger one" % (w, ht))
            return None
        return "hump rect %d %d %d %d %s%s" % (r + (z, "" if hm >= B.HUMP_STD[0] else " height %d" % hm))

    def _show_shape(self, line):
        """the shape on LINE, selected for editing in place on the plan (SPEC.md 142.58.29)"""
        self.nb.select(0)
        self.select(line)

    def _tool_changed(self):
        self._msg("Erase: click something to remove it" if self.tool.get() == "erase" else
                  "Select: click a part to edit it, or drag across the course to choose an area")

    def _right_release(self, e):
        """a right-click that did not pan: on the selected shape's point, removes it (SPEC.md 142.58.29)"""
        rp = getattr(self, "rpress", None)
        if not rp or abs(rp[0] - e.x) + abs(rp[1] - e.y) > 3:
            return
        if self.view.get() == "plan" and self.shapes.active():
            self.shapes.remove_point(self.shapes.hit(e))

    def _escape(self):
        self.tool.set("select")
        self.path_pick = []
        self.area = None
        self.select(None)
        self._fill_add()
        self._msg("Nothing selected")

    def _target(self):
        """the cells an Add goes to: the selected area, else the selected part's footprint"""
        if self.area:
            return self.area
        cells = self._sel_cells() if self.sel else set()
        if cells:
            xs = [c[0] for c in cells]
            ys = [c[1] for c in cells]
            return min(xs), min(ys), max(xs), max(ys)
        return None

    def _fill_add_opts(self, it):
        """the Add panel's choice for a diagonal part (SPEC.md 142.58.53): which half, quarter, corner, way or
        kind - kept while the same part stays chosen"""
        name = it[0] if it else None
        if name == self.add_opts_for:
            return
        self.add_opts_for = name
        for w in self.add_opts.winfo_children():
            w.destroy()
        ch = DIAG_CHOICES.get(name)
        if not ch:
            self.add_opts.pack_forget()
            return
        self.add_choice.set(ch[0][0])
        for val, lab, r_, c_ in ch:
            self.ttk.Radiobutton(self.add_opts, text=lab, value=val, variable=self.add_choice).grid(
                row=r_, column=c_, sticky="w", padx=(0, 4))
        self.add_opts.pack(fill="x", pady=(4, 0), before=self.add_btn)

    def _fill_add(self):
        it = self.part
        self._fill_add_opts(it)
        t = self._target()
        if self._is_path_part(it) and len(self.path_pick) >= 2:
            self.add_name.config(text=it[0])
            self.add_desc.config(text=it[3])
            self.add_btn.config(text="Add %s" % it[0].lower())
            self.add_btn.state(["!disabled"])
            self.add_where.config(text="along the %d cells you Ctrl-clicked (Esc clears them)" % len(self.path_pick))
            return
        if not it:
            self.add_name.config(text="Choose a part above")
            self.add_desc.config(text="Then press Add to put it on the selected area. Drag across the course "
                                 "to select an area; click a part to select it.")
            self.add_btn.state(["disabled"])
            self.add_where.config(text="")
            return
        self.add_name.config(text=it[0])
        self.add_desc.config(text=it[3] + (". Or Ctrl-click cells on the plan to trace its path - its ends and any "
                                           "turns - then Add; the turns between are found for you."
                                           if self._is_path_part(it) else ""))
        self.add_btn.config(text="Add %s" % it[0].lower())
        if t:
            self.add_btn.state(["!disabled"])
            w, h = t[2] - t[0] + 1, t[3] - t[1] + 1
            self.add_where.config(text=("on the %d x %d area at (%d, %d)" % (w, h, t[0], t[1])) if it[1] == "rect"
                                  else "at (%d, %d)%s" % (t[0], t[1], "" if w == h == 1 else ", the area's corner"))
        else:
            self.add_btn.state(["disabled"])
            self.add_where.config(text="First drag across the course to choose where (or click a cell).")

    def _covers(self, st, cell):
        sh = self._shape(st)
        if not sh:
            return False
        x0, y0, x1, y1 = sh[2]
        return x0 <= cell[0] < x1 and y0 <= cell[1] < y1

    def _ramp_fit(self, area):
        """a ramp that JOINS the floors on two opposite sides of the area: (axis, p0, p1, h0, h1), its low end
        at the lower floor's edge, rising toward the higher one as nearly as half units a tile allow; the axis
        whose two floors differ most. None when no two opposite sides have floor"""
        a = self.doc.analysis()["cells"]
        x0, y0, x1, y1 = area
        best = None
        for ax in ("x", "y"):
            if ax == "x":
                lo_cells = [(x0 - 1, y) for y in range(y0, y1 + 1)]
                hi_cells = [(x1 + 1, y) for y in range(y0, y1 + 1)]
                e_lo, e_hi, n, p0, p1 = "+x", "-x", x1 - x0 + 1, x0, x1 + 1
            else:
                lo_cells = [(x, y0 - 1) for x in range(x0, x1 + 1)]
                hi_cells = [(x, y1 + 1) for x in range(x0, x1 + 1)]
                e_lo, e_hi, n, p0, p1 = "+y", "-y", y1 - y0 + 1, y0, y1 + 1
            A = [a[c]["edges"][e_lo] for c in lo_cells if c in a and a[c]["kind"] in ("floor", "goal")]
            Bv = [a[c]["edges"][e_hi] for c in hi_cells if c in a and a[c]["kind"] in ("floor", "goal")]
            if not A or not Bv:
                continue
            ha, hb = max(A), max(Bv)
            if ha == hb:
                continue
            rate = (hb - ha) / float(n)
            k = round(abs(rate) * 2) / 2.0 or 0.5
            k = k if hb > ha else -k
            if ha <= hb:                         # anchored at the lower floor
                h0, h1 = ha, ha + k * n
            else:
                h1, h0 = hb, hb - k * n
            cand = (abs(hb - ha), ax, p0, p1, h0, h1)
            if best is None or cand[0] > best[0]:
                best = cand
        return best[1:] if best else None

    def cut_corner(self, corner):
        """SPEC.md 142.58.15: cut the area's CORNER off along a diagonal - the cells before the line dropped,
        the cells ON it halved (the half away from the corner kept), every piece keeping its own statement's
        kind, height and ramp. The cut is as deep as the area's shorter side"""
        if not self.area:
            return
        x0, y0, x1, y1 = self.area
        n = min(x1 - x0, y1 - y0) + 1
        keep, depth = {"nw": ("down", lambda x, y: (x - x0) + (y - y0)), "ne": ("left", lambda x, y: (x1 - x) + (y - y0)),
                       "sw": ("right", lambda x, y: (x - x0) + (y1 - y)),
                       "se": ("up", lambda x, y: (x1 - x) + (y1 - y))}[corner]
        a = self.doc.analysis()
        drop, halves, skipped = [], [], 0
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                k = depth(x, y)
                d = a["cells"].get((x, y))
                if not d or k > n - 1:
                    continue
                if d.get("pieces") or d["kind"] == "field":
                    skipped += 1
                    continue
                st = self.doc.statement(d["line"])
                sh = self.doc._ground_shape(st)
                if not sh:
                    skipped += 1
                    continue
                if k < n - 1:
                    drop.append((x, y, x, y))
                else:
                    i, _r, w = sh
                    halves.append(E.join_tokens(st.toks[:i] + ["half", keep, "tile", str(x), str(y)] +
                                                st.toks[i + w:]))
        if not drop and not halves:
            self._msg("Nothing to cut there: the corner's cells are empty%s" % (
                " or already diagonal" if skipped else ""))
            return

        def go():
            with self.doc.group("cut a corner"):
                if drop:
                    self.doc.replace_area(drop, surfaces=True)
                hc = []
                for h in halves:
                    t_ = h.split()
                    j = t_.index("tile")
                    hc.append((int(t_[j + 1]), int(t_[j + 2]), int(t_[j + 1]), int(t_[j + 2])))
                if halves:
                    self.doc.replace_area(hc, ground=halves)
                self.doc.tidy(self.area)
            return True
        if self._edit(go):
            self._msg("Cut the corner: %d cells dropped, %d halved%s" % (len(drop), len(halves), (
                "; %d already diagonal or shaped, left alone" % skipped) if skipped else ""))

    def diagonal_strip(self, how):
        """SPEC.md 142.58.15: a STRAIGHT strip of the screen (`floor box`), one diamond (32 px) wide, from the
        area's first cell to its last - down the screen along the plan's x = y diagonal, or across it along
        x + y - at the height of the floor there. Laid over what is there (a box is never cut)"""
        if not self.area:
            return
        x0, y0, x1, y1 = self.area
        inside, around = self._heights(self.area)
        try:
            typed = float(self.height.get())
        except ValueError:
            typed = 4.0
        h = inside if inside is not None else around if around is not None else typed
        h = round(h * 4) / 4.0
        hs = ("%d" % h) if h == int(h) else ("%g" % h)
        if how == "down":                       # cells x - y = a, from (x0, y0) toward (x1, y1)
            a = x0 - y0
            n = max(x1 - x0, y1 - y0)
            a0, a1, s0, s1 = a - 1, a + 1, x0 + y0, x0 + y0 + 2 * n + 2
        else:                                   # cells x + y = k, from (x0, y1) toward (x1, y0)
            k = x0 + y1
            n = max(x1 - x0, y1 - y0)
            a0, a1, s0, s1 = x0 - y1 - 1, x0 - y1 + 2 * n + 1, k, k + 2
        code = "floor box %d %d %d %d flat %s" % (a0, a1, s0, s1, hs)

        def go():
            self.doc.replace_area(None, ground=[code], label="a diagonal strip")
            return True
        if self._edit(go):
            ln = next((s_.line for s_ in self.doc.statements() if s_.code == code), None)
            self.select(ln)
            self._msg("Added a diagonal strip %s the screen at height %s: %s" % (
                "down" if how == "down" else "across", hs, code))

    def add_diagonal(self, name, choice, area):
        """SPEC.md 142.58.53: a part of the palette's Diagonals and corners on AREA (cells, inclusive) with the
        Add panel's CHOICE - a half or quarter of each cell, a corner cut, a strip, a box"""
        self.area = tuple(area)
        if name in ("Half tile", "Quarter tile"):
            return self.piece_area(choice)
        if name == "Cut a corner":
            return self.cut_corner(choice)
        if name == "Diagonal strip":
            return self.diagonal_strip(choice)
        return self.add_box(choice)

    def piece_area(self, piece):
        """SPEC.md 142.58.53: each cell of the area cut to PIECE ("half left", "quarter n", ...): a cell laid by a
        floor, wall or goal `tile` or `rect` keeps that statement's kind, height and clauses for the piece; an
        empty cell gets floor at the height there; the rest of the cell is left empty. Cells already split,
        laid by a band or a box, or under a shaped floor are left. One undo step"""
        if not self.area or piece not in OPT.PIECES:
            return
        x0, y0, x1, y1 = self.area
        a = self.doc.analysis()
        by, empty, skipped = {}, [], 0
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                d = a["cells"].get((x, y))
                if not d:
                    empty.append((x, y))
                    continue
                if d.get("pieces") or d["kind"] == "field":
                    skipped += 1
                    continue
                st = self.doc.statement(d["line"])
                if st.kind not in ("floor", "wall", "goal") or not self.doc._ground_shape(st):
                    skipped += 1
                    continue
                by.setdefault(d["line"], []).append((x, y))
        if not by and not empty:
            self._msg("Nothing to cut there: the area's cells are already diagonal, or shaped")
            return
        inside, around = self._heights(self.area)
        try:
            typed = float(self.height.get())
        except ValueError:
            typed = 4.0
        flat_in, flat_out = self._flat_heights(self.area)
        h = next(v for v in (flat_in, flat_out, inside, around, typed) if v is not None)
        h = round(h * 4) / 4.0
        hs = ("%d" % h) if h == int(h) else ("%g" % h)
        codes, cells = [], []
        for line, cs in sorted(by.items()):
            st = self.doc.statement(line)
            i, _r, w = self.doc._ground_shape(st)
            for rx0, ry0, rx1, ry1 in cell_rects(cs):
                shape = ["tile", str(rx0), str(ry0)] if (rx0, ry0) == (rx1, ry1) else \
                    ["rect", str(rx0), str(ry0), str(rx1 + 1), str(ry1 + 1)]
                codes.append(E.join_tokens(st.toks[:i] + piece.split() + shape + st.toks[i + w:]))
            cells += cs
        for rx0, ry0, rx1, ry1 in cell_rects(empty):
            shape = "tile %d %d" % (rx0, ry0) if (rx0, ry0) == (rx1, ry1) else "rect %d %d %d %d" % (
                rx0, ry0, rx1 + 1, ry1 + 1)
            codes.append("floor %s %s flat %s" % (piece, shape, hs))

        def go():
            with self.doc.group("cut to a %s" % piece.split()[0]):
                self.doc.replace_area([(x, y, x, y) for x, y in cells] or None, ground=codes)
                self.doc.tidy(self.area)
            return True
        if self._edit(go):
            ln = next((s_.line for s_ in self.doc.statements() if s_.code == codes[0]), None)
            self.select(ln)
            self._msg("Cut %d cells to their %s%s; change it on the right%s" % (
                len(cells) + len(empty), piece, (" (%d new floor)" % len(empty)) if empty else "",
                ("; %d already diagonal or shaped, left alone" % skipped) if skipped else ""))

    def add_box(self, kind):
        """SPEC.md 142.58.53: `<kind> box A0 A1 S0 S1`, the screen rectangle through the centres of the area's
        four corner cells (a cell's centre is at a = wx - wy, s = wx + wy + 1), at least one column and row
        across; at the floor's height there, laid over what is there (a box is never cut)"""
        if not self.area or kind not in ("floor", "wall", "hole", "goal"):
            return
        x0, y0, x1, y1 = self.area
        a0, a1, s0, s1 = x0 - y1, x1 - y0, x0 + y0 + 1, x1 + y1 + 1
        if a1 - a0 < 2:
            a0, a1 = a0 - 1, a1 + 1
        if s1 - s0 < 2:
            s0, s1 = s0 - 1, s1 + 1
        inside, around = self._heights(self.area)
        try:
            typed = float(self.height.get())
        except ValueError:
            typed = 4.0
        h = inside if inside is not None else around if around is not None else typed
        if kind == "wall":
            h += 1
        h = round(h * 4) / 4.0
        hs = ("%d" % h) if h == int(h) else ("%g" % h)
        code = "%s box %d %d %d %d%s" % (kind, a0, a1, s0, s1, "" if kind == "hole" else " flat " + hs)

        def go():
            self.doc.replace_area(None, ground=[code], label="add a box")
            return True
        if self._edit(go):
            ln = next((s_.line for s_ in self.doc.statements() if s_.code == code), None)
            self.select(ln)
            self._msg("Added a %s box with straight sides on the screen: %s. Its columns (a) and rows (s) and Cut "
                      "corners are on the right" % (kind, code))

    def _flat_heights(self, t):
        """(the highest FLAT floor in the area, the highest flat floor touching it from outside), or None"""
        a = self.doc.analysis()
        x0, y0, x1, y1 = t
        fin, fout = [], []
        for (x, y), d in a["cells"].items():
            if d["kind"] not in ("floor", "goal") or d["slope"] != (0, 0) or d["hmin"] != d["hmax"]:
                continue
            if x0 <= x <= x1 and y0 <= y <= y1:
                fin.append(d["h"])
            elif x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
                fout.append(d["h"])
        return (max(fin) if fin else None), (max(fout) if fout else None)

    def _heights(self, t):
        """(the highest floor IN the area, the highest floor in it or touching it), units, or None"""
        a = self.doc.analysis()
        x0, y0, x1, y1 = t
        inside = [d["hmax"] for (x, y), d in a["cells"].items() if x0 <= x <= x1 and y0 <= y <= y1
                  and d["kind"] in ("floor", "goal", "field")]
        around = [d["hmax"] for (x, y), d in a["cells"].items() if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1
                  and d["kind"] in ("floor", "goal", "field")]
        return (max(inside) if inside else None), (max(around) if around else None)

    def _lowest_beside(self, t):
        """the height a wall laid over the empty area T needs to wall off what is below it (SPEC.md 142.10.3: each
        wall cell above at least one floor it shares an edge with): for every cell of T the lowest floor point on
        its four sides, the highest of those - in units, or None when no cell of T touches a floor"""
        a = self.doc.analysis()
        x0, y0, x1, y1 = t
        need = []
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                low = [a["cells"][q]["hmin"] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                       if q in a["cells"] and a["cells"][q]["kind"] in ("floor", "goal", "field")]
                if low:
                    need.append(min(low))
        return max(need) if need else None

    GROUND = {"Floor": "floor", "Ramp": "floor", "Wall": "wall", "Hole": "hole", "Goal": "goal"}
    PAINT = {"Ice": "ice", "Sand": "sand", "Bounce mat": "bounce", "Normal": "normal"}
    # the parts that stand ON the ground: added on an empty cell, they bring a floor tile with them
    ON_GROUND = {"Windmill", "Bumper", "Turntable", "Spring", "Boost pad", "Blower", "Magnet",
                 "Pop-up spikes", "Cracked floor", "Glass path", "Hourglass", "Speed", "Jump", "Start",
                 "Route point", "Flag", "Ball pad: rubber", "Ball pad: steel", "Ball pad: glass", "Cup", "Clock",
                 "Gate", "Pressure plate", "Key", "Pit", "Chute", "Hump", "Life"}

    def add_part(self, name=None):
        """the chosen part on the selected area (SPEC.md 142.58.12, 142.58.13): the GROUND is one layer of
        cells, so Floor, Ramp, Wall, Hole and Goal REPLACE the area's cells (the statements round it are cut,
        keeping their own heights and ramps), the surfaces repaint it, a part that stands on the ground brings
        a floor tile to an empty cell, and an archway goes OVER the area with its legs made for it"""
        it = self.part if name is None else next((i for _g, its in PALETTE for i in its if i[0] == name), None)
        if self._is_path_part(it) and len(self.path_pick) >= 2:     # a path traced on the plan (142.58.27)
            return self._add_traced(it)
        t = self._target()
        if not it or not t:
            self._fill_add()
            return
        if it[0] in DIAG_CHOICES:               # SPEC.md 142.58.53: the area tools, from the palette
            return self.add_diagonal(it[0], self.add_choice.get() or DIAG_CHOICES[it[0]][0][0], t)
        if it[0] == "Art picture":              # SPEC.md 142.58.65: a .bba, centred on the target's first cell
            return self.add_art(t)
        name, mode, tpl, _hint = it
        x0, y0, x1, y1 = t
        inside, around = self._heights(t)
        try:
            typed = float(self.height.get())
        except ValueError:
            typed = 4.0
        base = inside if inside is not None else around if around is not None else typed
        if name in ("Floor", "Goal"):           # level with the FLAT floor here, or round it (not a ramp's top)
            flat_in, flat_out = self._flat_heights(t)
            base = flat_in if flat_in is not None else flat_out if flat_out is not None else base
        if name == "Wall":                      # (SPEC.md 142.10.3: a wall need only stand above what it walls off)
            h = (inside if inside is not None else self._lowest_beside(t) if self._lowest_beside(t) is not None
                 else typed) + 1
        else:
            h = base
        h = round(h * 4) / 4.0

        def f(v):
            return ("%d" % v) if v == int(v) else ("%g" % v)
        a = self.doc.analysis()
        area = (x0, y0, x1, y1)
        if name in self.GROUND or name in self.PAINT:
            if name == "Ramp":                  # between two floors it joins them; else half a unit a tile
                fit = self._ramp_fit(area)
                if fit:
                    ax, p0, p1, ha, hb = fit
                else:
                    ax = "y" if (y1 - y0) > (x1 - x0) else "x"
                    n = (y1 - y0 + 1) if ax == "y" else (x1 - x0 + 1)
                    p0, p1 = (y0, y1 + 1) if ax == "y" else (x0, x1 + 1)
                    ha, hb = h, h + 0.5 * n
                code = "floor rect %d %d %d %d ramp %s %d %d %s %s" % (x0, y0, x1 + 1, y1 + 1, ax, p0, p1, f(ha),
                                                                     f(hb))
            elif name in self.PAINT:
                code = None if name == "Normal" else "surface %s rect %d %d %d %d" % (self.PAINT[name], x0, y0,
                                                                                      x1 + 1, y1 + 1)
            else:
                kind = self.GROUND[name]
                shape = "tile %d %d" % (x0, y0) if (x0, y0) == (x1, y1) else "rect %d %d %d %d" % (
                    x0, y0, x1 + 1, y1 + 1)
                code = "%s %s%s" % (kind, shape, "" if kind == "hole" else " flat %s" % f(h))
            paint = name in self.PAINT

            def go():
                with self.doc.group("make the area %s" % name.lower()):
                    n0 = self.doc.replace_area(area, ground=[code] if code else [],
                                               kinds=() if paint else ("floor", "wall", "goal", "hole"),
                                               surfaces=paint or name in ("Wall", "Hole"))
                    self.doc.tidy(area)
                return n0 or True
            n_ = self._edit(go)
            if n_ and code:
                n_ = next((s_.line for s_ in self.doc.statements() if s_.code == code),
                          next((s_.line for s_ in self.doc.statements() if s_.kind == code.split()[0] and
                                self._covers(s_, (x0, y0))), None))
            if n_:
                self.area = area
                self.select(n_ if code else None)
                self._msg("The area is now %s. Its settings are on the right; Ctrl+Z takes it back." % name.lower())
            return
        if name == "Archway":                   # OVER the area, its legs the cells beside it, made walls
            w, hh = x1 - x0 + 1, y1 - y0 + 1
            if min(w, hh) <= 2 and max(w, hh) >= 3:
                # leg, passage, leg: the area IS the arch, its legs its two ends, the ball passing across it
                if hh > w:
                    along = "x"
                    y0, y1 = y0 + 1, min(y1 - 1, y0 + 2)
                else:
                    along = "y"
                    x0, x1 = x0 + 1, min(x1 - 1, x0 + 2)
            elif w <= 2 and hh <= 2:
                along = "y" if w > hh else "x"
            else:
                along = "x" if w >= hh else "y"
                if along == "x":
                    mx = (x0 + x1) // 2
                    x0, x1, y1 = mx, mx, min(y1, y0 + 1)
                else:
                    my = (y0 + y1) // 2
                    y0, y1, x1 = my, my, min(x1, x0 + 1)
            legs = ([(x, y0 - 1) for x in range(x0, x1 + 1)] + [(x, y1 + 1) for x in range(x0, x1 + 1)]
                    if along == "x" else
                    [(x0 - 1, y) for y in range(y0, y1 + 1)] + [(x1 + 1, y) for y in range(y0, y1 + 1)])
            walls = []
            cuts = []
            for c in legs:
                d = a["cells"].get(c)
                if d and d["kind"] in ("floor", "goal"):
                    cuts.append((c[0], c[1], c[0], c[1]))
                    walls.append("wall tile %d %d flat %s" % (c[0], c[1], f(d["hmax"])))
            code = ("archway tile %d %d along %s" % (x0, y0, along) if (x0, y0) == (x1, y1) else
                    "archway rect %d %d %d %d along %s" % (x0, y0, x1 + 1, y1 + 1, along))
            n_ = self._edit(self.doc.replace_area, cuts, ground=walls, then=[code], kinds=("floor", "goal"),
                            label="add an archway")
            if n_:
                ln = next((s_.line for s_ in self.doc.statements() if s_.code == code), None)
                self.select(ln)
                self._msg("Added an archway over (%d, %d)%s. Change its clearance on the right." % (
                    x0, y0, "; its legs stand on %d cells made walls" % len(walls) if walls else ""))
            return
        code = tpl.format(x=x0, y=y0, x0=x0, y0=y0, x1=x1 + 1, y1=y1 + 1, h=f(h), x3=x0 + 3, x4=x0 + 4,
                          y1b=y0 + 1, y3=y0 + 3)
        fitted = code.split()[0] in ("hump", "pit") or (code.split()[0] == "chute" and (x1 > x0 or y1 > y0))
        if fitted:                              # fitted INSIDE the area (SPEC.md 142.58.30, 142.58.76)
            code = self._fit_shape(code.split()[0], (x0, y0, x1, y1), base)
            if code is None:                    # (the area cannot take it: _fit_shape said why)
                return
        if code.startswith("seesaw "):          # a plate is 2, 4 or 6 along and 1 or 2 across (142.42.2): the
            t_ = code.split()                   # largest that fits the area, along its longer side
            ax = "y" if (y1 - y0) > (x1 - x0) else "x"
            n_along, n_across = (y1 - y0 + 1, x1 - x0 + 1) if ax == "y" else (x1 - x0 + 1, y1 - y0 + 1)
            L, W = max([v for v in (2, 4, 6) if v <= n_along] or [2]), min(2, n_across)
            t_[3:5] = [str(x0 + (W if ax == "y" else L)), str(y0 + (L if ax == "y" else W))]
            t_[t_.index("along") + 1] = ax
            code = E.join_tokens(t_)
        tall = (y1 - y0) > (x1 - x0) and not fitted and not code.startswith("seesaw ")
        if tall:
            code = (code.replace(" along x", " along y").replace(" face +x", " face +y")
                    .replace(" face -x", " face -y"))
            if code.startswith("tube "):        # a tube from the area's top to its bottom
                t_ = code.split()
                t_[4], t_[5] = str(x0), str(y1 if y1 > y0 else y0 + 3)
                code = " ".join(t_).replace(" out +x", " out +y")
        elif code.startswith("tube ") and x1 > x0:
            t_ = code.split()
            t_[4] = str(x1)
            code = " ".join(t_)
        elif code.startswith("tube ") and (x0, y0) == (x1, y1):   # one cell: the exit on the nearest floor in a
            t_ = code.split()                                   # straight line, 2 - 8 cells off (SPEC.md 142.58.27)
            dirs = ((1, 0), (0, 1)) if t_[1] == "drop" else ((1, 0), (0, 1), (-1, 0), (0, -1))
            best = None
            for n in range(2, 9):
                for dx, dy in dirs:
                    d = a["cells"].get((x0 + n * dx, y0 + n * dy))
                    if d and d["kind"] == "floor" and d["slope"] == (0, 0) and not d.get("pieces"):
                        best = (x0 + n * dx, y0 + n * dy, dx, dy)
                        break
                if best:
                    break
            if not best:
                self._msg("A tube needs a floor to come out on: select a strip from where the ball goes in to "
                          "where it comes out (both on floor), or put floor 2 - 8 cells away in a straight line")
                return
            t_[4], t_[5] = str(best[0]), str(best[1])
            code = " ".join(t_)
            if " out +x" in code and best[2:] == (0, 1):
                code = code.replace(" out +x", " out +y")
        if code.startswith("teleport "):        # SPEC.md 142.58.77: its pads the area, its exit a guess until clicked
            code = self._tp_code(code, a, (x0, y0, x1, y1))
        kind = code.split()[0]
        ground = []
        if name in self.ON_GROUND and (x0, y0) not in a["cells"]:
            ground = ["floor tile %d %d flat %s" % (x0, y0, f(base))]
        if kind == "start":                 # one start: move it
            st = [s_ for s_ in self.doc.statements() if s_.kind == "start"]
            if st:
                def mv():
                    self.doc.set_statement(st[0].line, code, label="move the start")
                    if ground:
                        self.doc.replace_area(None, ground=ground, label="move the start")
                    return True
                if self._edit(mv):
                    self.select(next(s_.line for s_ in self.doc.statements() if s_.kind == "start"))
                return
        n_ = self._edit(self.doc.replace_area, None, ground=ground, then=[code], kinds=(),
                        label="add %s" % name.lower())
        if n_ and E.mouth_height(code) is not None:     # SPEC.md 142.58.41: the template's height, not the author's
            self.doc.auto_mouth.add(code)
        if n_:
            ln = next((s_.line for s_ in reversed(self.doc.statements()) if s_.code == code), n_)
            self.select(ln)
            self._msg("Added %s%s (line %d). Edit it on the right; Ctrl+Z takes it back." % (
                name.lower(), " with floor under it" if ground else "", ln))
            if kind == "teleport":
                self.tp_pick_exit(ln)
            if self._is_path_part(it):         # a tube or a chute: drafted further on the Shapes tab
                self._show_shape(ln)

    # -- teleports (SPEC.md 142.58.77) --------------------------------------------
    def _tp_code(self, code, a, area):
        """a new teleport's statement: its pads the area (one cell: no rectangle), its exit a first guess - the
        nearest flat floor outside the pads, the highest of the nearest - until the author clicks one"""
        x0, y0, x1, y1 = area
        t_ = code.split()
        if (x0, y0) == (x1, y1):
            del t_[4:6]
        pads = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        best = None
        for (x, y), d in a["cells"].items():
            if (x, y) in pads or d["kind"] != "floor" or d["slope"] != (0, 0) or d.get("pieces"):
                continue
            r = max(abs(x - min(max(x, x0), x1)), abs(y - min(max(y, y0), y1)))
            k = (r < 2, r, -d["h"], x, y)       # (2 cells off at least: not a step off the pad)
            if best is None or k < best[0]:
                best = (k, x, y)
        ex, ey = (best[1], best[2]) if best else (x1 + 3, y0)
        i = t_.index("to")
        t_[i + 1:i + 3] = [str(ex), str(ey)]
        return " ".join(t_)

    def tp_pick_exit(self, line):
        """the next click on the course names teleport LINE's exit"""
        self.tp_pick = line
        self._msg("Click the floor the ball should come out on (the teleport on line %d), or set Exit on the right"
                  % line)

    def _tp_set_exit(self, cell):
        line, self.tp_pick = self.tp_pick, None
        try:
            st = self.doc.statement(line)
        except E.EditError:
            return
        t_ = list(st.toks)
        if st.kind != "teleport" or "to" not in t_:
            return
        i = t_.index("to")
        t_[i + 1:i + 3] = [str(cell[0]), str(cell[1])]
        if self._edit(self.doc.set_statement, line, E.join_tokens(t_), label="a teleport's exit") is not None:
            self.select(line)
            self._msg("The teleport on line %d now comes out at (%d, %d). Ctrl+Z takes it back." % (
                line, cell[0], cell[1]))

    # -- selection and the inspector ---------------------------------------------
    def select(self, line, scroll=False, add=False):
        if add and line:                        # Ctrl-click: toggle it in the multi-selection
            if line in self.sels:
                self.sels.remove(line)
                line = self.sels[-1] if self.sels else None
            else:
                self.sels.append(line)
        else:
            self.sels = [line] if line else []
        self.sel = line
        here = getattr(self, "here", None)
        if here and line not in here[1]:        # (selected some other way: the 'Also here' row is stale)
            self.here = None
        self._redraw()
        self._fill_inspector()
        self._fill_also()
        self._fill_source()
        self._fill_add()
        if scroll:
            self.root.after(10, self._scroll_to_sel)

    def _sel_cells(self, lines=None):
        a = self.doc.analysis()
        want = set(lines) if lines is not None else ({self.sel} | set(self.sels))
        cells = {c for c, d in a["cells"].items() if d["line"] in want}
        for it in a["items"]:
            if it["line"] in want:
                cells.update(it["cells"])
        src = a["src"]                          # SPEC.md 142.58.38: a float's or paint's own shape, so an error
        if src is not None:                     # naming one shows where it is even over the void
            for cs, ln in [(f[0], f[1]) for f in src.floats] + [(s_[1], s_[2]) for s_ in src.surfaces] + [
                    (h_[0], h_[1]) for h_ in src.holes]:     # (a hole's cells too: a drag shows where it goes)
                if ln in want:
                    cells.update(cs)
        return cells

    def _scroll_to_sel(self):
        """bring the selection into view, in either view"""
        cells = self._sel_cells() or ({self.hilite} if getattr(self, "hilite", None) else set())
        c = self.cv
        if not cells:                            # nothing selected: the middle of the course
            if self.view.get() == "iso" and self.pic and getattr(self, "iso_scale", None):
                kx, ky = self.iso_scale
                cx, cy = self.pic["meta"]["centre"]
                cx, cy = cx * kx, cy * ky
                sr = [float(v) for v in str(c.cget("scrollregion")).split()] or [0, 0, 1, 1]
                c.xview_moveto(max(0.0, (cx - c.winfo_width() / 2.0) / max(1.0, sr[2])))
                c.yview_moveto(max(0.0, (cy - c.winfo_height() / 2.0) / max(1.0, sr[3])))
            return
        if self.view.get() == "plan":
            xs, ys = zip(*[self._cpx(x + .5, y + .5) for (x, y) in cells])
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        else:
            if not self.pic:
                return
            meta = self.pic["meta"]
            W = meta["width"]
            ow = self.pic["owners"]
            keys = {256 * x + y for (x, y) in cells}
            pts = [i for i in range(len(ow)) if ow[i] in keys]
            if not pts:
                return
            kx, ky = self.iso_scale
            cx = sum(i % W for i in pts) / float(len(pts)) * kx
            cy = sum(i // W for i in pts) / float(len(pts)) * ky
        sr = [float(v) for v in str(c.cget("scrollregion")).split()] or [0, 0, 1, 1]
        tw, th = max(1.0, sr[2] - sr[0]), max(1.0, sr[3] - sr[1])
        c.xview_moveto(max(0.0, (cx - c.winfo_width() / 2.0) / tw))
        c.yview_moveto(max(0.0, (cy - c.winfo_height() / 2.0) / th))

    def _name_of(self, line):
        try:
            return "%s (line %d)" % (_plain_kind(self.doc.statement(line)), line)
        except E.EditError:
            return "line %d" % line

    def _fill_also(self):
        """the inspector's 'Also here' row: a button for every other part on the cell last clicked"""
        for w in self.ins_also.winfo_children():
            w.destroy()
        cell, lines = getattr(self, "here", None) or (None, [])
        others = [ln for ln in lines if ln != self.sel and ln <= len(self.doc.lines)]
        if not cell or not others:
            return
        self.ttk.Label(self.ins_also, text="Also here:", foreground="#555").pack(side="left")
        for ln in others[:6]:
            try:
                nm = _plain_kind(self.doc.statement(ln))
            except E.EditError:
                continue
            self.ttk.Button(self.ins_also, text=nm, command=lambda ln=ln: (self.select(ln), self._fill_also())).pack(
                side="left", padx=1)

    def _fill_inspector(self):
        self._fill_inspector_main()
        self._ins_warnings()

    def _ins_warnings(self):
        """SPEC.md 142.58.84: the selected part's own unaccepted warnings, each with its Accept, under its panel"""
        if not self.sel or not getattr(self, "wkind", None):
            return
        mine = [(t, k, c) for t, v in self.wkind.items() for k, c, ln in [v + (None,) * (3 - len(v))]
                if ln == self.sel and k in B.VIS_KINDS]
        if not mine:
            return
        ttk = self.ttk
        r0 = self.ins_body.grid_size()[1]
        ttk.Label(self.ins_body, text="Its warnings", font=("TkDefaultFont", 9, "bold")).grid(
            row=r0, column=0, columnspan=2, sticky="w", pady=(8, 0))
        for i, (t, k, c) in enumerate(mine[:12]):
            fr = ttk.Frame(self.ins_body)
            fr.grid(row=r0 + 1 + i, column=0, columnspan=2, sticky="we")
            ttk.Button(fr, text="Accept", width=7,
                       command=lambda k=k, c=c: (setattr(self, "acc_w", (k, c)), self.do_accept(False))).pack(
                side="left")
            ttk.Label(fr, text=" ".join(t.split(": ", 1)[-1].split())[:110], wraplength=260, foreground="#8a6d00",
                      justify="left").pack(side="left", padx=4)

    def _fill_inspector_main(self):
        for w in self.ins_body.winfo_children():
            w.destroy()
        self.ins_cv.yview_moveto(0)
        if self.occ.fill_inspector():           # an occluder record or a noocclude cell (142.58.32)
            return
        a = self.doc.analysis()
        if not self.sel:
            self.raw.set("")
            self.ins_err.config(text="")
            if self.area:
                x0, y0, x1, y1 = self.area
                inside, around = self._heights(self.area)
                ttk, tk = self.ttk, self.tk
                ttk.Label(self.ins_body, text="Make it:").grid(row=0, column=0, sticky="w")
                bf = ttk.Frame(self.ins_body)
                bf.grid(row=0, column=1, sticky="w")
                for k, nm in enumerate(("Floor", "Ramp", "Wall", "Hole", "Goal")):
                    ttk.Button(bf, text=nm, width=6, command=lambda nm=nm: self.add_part(nm)).grid(
                        row=k // 3, column=k % 3, padx=1, pady=1)
                ttk.Label(self.ins_body, text="Cut a corner:").grid(row=2, column=0, sticky="w")
                cf_ = ttk.Frame(self.ins_body)
                cf_.grid(row=2, column=1, sticky="w")
                for k, (lab, corner) in enumerate((("\u2196", "nw"), ("\u2197", "ne"), ("\u2199", "sw"),
                                                   ("\u2198", "se"))):
                    ttk.Button(cf_, text=lab, width=3, command=lambda c_=corner: self.cut_corner(c_)).grid(
                        row=0, column=k, padx=1)
                ttk.Label(self.ins_body, text="Diagonal strip:").grid(row=3, column=0, sticky="w")
                df_ = ttk.Frame(self.ins_body)
                df_.grid(row=3, column=1, sticky="w")
                ttk.Button(df_, text="\u2198 down the screen", command=lambda: self.diagonal_strip("down")).grid(
                    row=0, column=0, padx=1)
                ttk.Button(df_, text="\u2197 across", command=lambda: self.diagonal_strip("across")).grid(
                    row=0, column=1, padx=1, sticky="w")
                ttk.Label(self.ins_body, text="Half tile:").grid(row=4, column=0, sticky="w")
                hf_ = ttk.Frame(self.ins_body)
                hf_.grid(row=4, column=1, sticky="w")
                for k, (val, lab, _r, _c) in enumerate(DIAG_CHOICES["Half tile"]):
                    ttk.Button(hf_, text=lab.split()[0], width=3, command=lambda p_=val: self.piece_area(p_)).grid(
                        row=0, column=k, padx=1)
                ttk.Label(self.ins_body, text="Quarter tile:").grid(row=5, column=0, sticky="w")
                qf_ = ttk.Frame(self.ins_body)
                qf_.grid(row=5, column=1, sticky="w")
                for k, (val, lab, _r, _c) in enumerate(sorted(DIAG_CHOICES["Quarter tile"],
                                                              key=lambda q: "nesw".index(q[0][-1]))):
                    ttk.Button(qf_, text=lab.split()[0], width=3, command=lambda p_=val: self.piece_area(p_)).grid(
                        row=0, column=k, padx=1)
                ttk.Label(self.ins_body, text="Box:").grid(row=6, column=0, sticky="w")
                xf_ = ttk.Frame(self.ins_body)
                xf_.grid(row=6, column=1, sticky="w")
                ttk.Button(xf_, text="Straight-sided floor", command=lambda: self.add_box("floor")).grid(
                    row=0, column=0, padx=1)
                ttk.Label(self.ins_body, text="Select:").grid(row=7, column=0, sticky="w")
                sf_ = ttk.Frame(self.ins_body)                  # SPEC.md 142.58.59: the outline's parts selected
                sf_.grid(row=7, column=1, sticky="w")
                ttk.Button(sf_, text="Parts inside", command=lambda: self.select_area(True)).grid(
                    row=0, column=0, padx=1)
                ttk.Button(sf_, text="Parts touching", command=lambda: self.select_area(False)).grid(
                    row=0, column=1, padx=1)
                host = self._cut_host(self.area)            # SPEC.md 142.58.97: inside one floor - raise it
                if host:
                    hs = self.doc.statement(host)
                    ttk.Label(self.ins_body, text="Cut out at:").grid(row=8, column=0, sticky="w")
                    of_ = ttk.Frame(self.ins_body)
                    of_.grid(row=8, column=1, sticky="w")
                    hv_ = tk.StringVar(value=_cut_height(hs.toks))
                    ttk.Spinbox(of_, from_=-99, to=999, increment=0.5, width=5, textvariable=hv_).pack(side="left")
                    ttk.Button(of_, text="Cut out", command=lambda l_=host, v=hv_: self.cut_out(
                        l_, self.area, v.get())).pack(side="left", padx=4)
                ttk.Label(self.ins_body, text="Paint:").grid(row=1, column=0, sticky="w")
                pf_ = ttk.Frame(self.ins_body)
                pf_.grid(row=1, column=1, sticky="w")
                for k, nm in enumerate(("Ice", "Sand", "Bounce mat", "Normal")):     # (three a row, as Make it's:
                    ttk.Button(pf_, text=nm.split()[0], width=6, command=lambda nm=nm: self.add_part(nm)).grid(
                        row=k // 3, column=k % 3, padx=1, pady=1)                 # four ran off: 142.58.54)
                self.ins_title.config(text="An area, %d x %d" % (x1 - x0 + 1, y1 - y0 + 1))
                self.ins_line.config(text="from (%d, %d) to (%d, %d)" % (x0, y0, x1, y1))
                self.ins_help.config(text="%s\n\nMake it replaces just these cells (the floor around keeps "
                                     "its height). Cut a corner, Diagonal strip, Half tile, Quarter tile and Box "
                                     "make diagonal edges (the parts list's Diagonals and corners says what each "
                                     "does). Or choose any part on the left and press Add. Select makes the "
                                     "parts inside the area (or every one touching it) the selection, to drag, "
                                     "copy or delete together. Delete removes every part lying wholly inside "
                                     "the area." % ("Floor here: up to %g units high." % inside if inside is not None
                                                   else "Empty space%s." % (
                                                       ", next to floor %g units high" % around
                                                       if around is not None else "")))
            else:
                self.ins_title.config(text="Nothing selected")
                self.ins_line.config(text="")
                self.ins_help.config(text="Click a part on the course to edit it, or drag across the course to "
                                     "choose an area to add to. Diagonal edges and corners: drag an area, then "
                                     "use Cut a corner, Half tile or Diagonal strip here, or a part from "
                                     "Diagonals and corners on the left; click a half or quarter to change it. "
                                     "You can also type a whole statement below and press Apply.")
            return
        if len(self.sels) > 1:
            return self._fill_multi()
        try:
            st = self.doc.statement(self.sel)
        except E.EditError:
            self.sel = None
            return self._fill_inspector()
        self.ins_title.config(text=_plain_kind(st))
        self.ins_line.config(text="line %d%s" % (st.line, ("   " + st.comment.strip()) if st.comment.strip() else ""))
        self.raw.set(st.code)
        ttk, tk = self.ttk, self.tk
        body = self.ins_body
        if st.kind in bbedshape.ShapeEditor.KINDS and self.shapes.load(st.line):   # edited in place (142.58.29)
            self.shapes.fill(body)
            self.ins_help.config(text="Drag its numbered points on the plan; Ctrl-click adds one, right-click "
                                 "removes one - a draft (dashed orange) until Try it.")
            return
        slots = E.coord_slots(st.toks)
        row = 0
        if st.kind in E.SHAPED:                 # the ramp's span is the Slope's to keep in step, not a point
            cut = min([st.toks.index(w) for w in ("ramp", "flat") if w in st.toks] or [len(st.toks)])
            slots = [q for q in slots if q[0] < cut]
        if slots:
            pairs = [slots[k:k + 2] for k in range(0, len(slots), 2)]
            names = {1: ["At"], 2: ["From", "To"]}.get(len(pairs), ["Point %d" % (k + 1) for k in range(len(pairs))])
            if st.kind == "tube":
                names = ["In", "Out"] + ["Via"] * 4
            if st.kind == "teleport":           # SPEC.md 142.58.77
                names = ["Pad", "Exit"] if len(pairs) == 2 else ["Pads from", "Pads to (past)", "Exit"]
            if "region" in st.toks and len(pairs) == 3:
                names = ["At", "Region from", "Region to"]
            for k, pr in enumerate(pairs[:6]):
                ttk.Label(body, text=names[k] if k < len(names) else "Point").grid(row=row, column=0, sticky="w")
                fr = ttk.Frame(body)
                fr.grid(row=row, column=1, sticky="w")
                for i, ax in pr:
                    v = tk.StringVar(value=st.toks[i])
                    ttk.Label(fr, text=ax).pack(side="left")
                    sp = ttk.Spinbox(fr, from_=-999, to=999, width=4, textvariable=v,
                                     command=lambda i=i, v=v: self._set_word(i, v.get()))
                    sp.pack(side="left", padx=(1, 6))
                    sp.bind("<Return>", lambda e, i=i, v=v: self._set_word(i, v.get()))
                row += 1
            ttk.Label(body, text="Drag it on the plan, or use the arrow keys.", foreground="#666").grid(
                row=row, column=0, columnspan=2, sticky="w")
            row += 1
        row = self._slope_rows(st, body, row)
        if st.kind == "teleport":
            ttk.Button(body, text="Pick the exit on the course", command=lambda l_=st.line: self.tp_pick_exit(l_)).grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(2, 4))
            row += 1
        if st.kind == "seesaw":
            row = self._seesaw_rows(st, body, row)
        if st.kind == "way":
            row = self._route_rows(st, body, row)
        if st.kind == "prop" and st.toks[1:2] == ["crack"]:
            row = self._crack_rows(st, body, row)
        if st.kind == "art":
            row = self._art_rows(st, body, row)
        row = self._option_rows(st, body, row)      # every clause it may take, written or not (142.58.37)
        covered = OPT.covered_words(st.toks)
        for word, n, label in (("flat", 1, "Height"), ("top", 1, "Water top"), ("bed", 1, "Water bed"),
                               ("period", 1, "Period (steps)"), ("on", 1, "On for (steps)"),
                               ("seed", 1, "Starts at"), ("strength", 1, "Strength"), ("range", 1, "Range"),
                               ("for", 1, "Seconds"), ("depth", 1, "Depth (px)"), ("radius", 1, "Radius"),
                               ("pivot", 1, "Pivot height"), ("height", 1, "Height"), ("kick", 1, "Kick"),
                               ("dwell", 1, "Wait at each end"), ("under", 1, "Clearance (units)")):
            if word in st.toks[1:] and word not in covered and not (st.kind == "seesaw" and word in ("period",
                                                                                                  "flat", "seed")):
                i = st.toks.index(word, 1) + n
                if i < len(st.toks):
                    v = tk.StringVar(value=st.toks[i])
                    ttk.Label(body, text=label).grid(row=row, column=0, sticky="w")
                    sp = ttk.Spinbox(body, from_=-999, to=9999, increment=0.5 if word == "flat" else 1, width=7,
                                     textvariable=v, command=lambda i=i, v=v: self._set_word(i, v.get()))
                    sp.grid(row=row, column=1, sticky="w")
                    sp.bind("<Return>", lambda e, i=i, v=v: self._set_word(i, v.get()))
                    row += 1
        for word, choices, label in (("face", ("+x", "-x", "+y", "-y"), "Faces"),
                                     ("along", ("x", "y"), "Runs along"),
                                     ("channel", B.GT_CHANNELS, "Channel"),
                                     ("style", B.GT_STYLES, "Style")):
            if word in st.toks[1:] and word not in covered and not (st.kind == "seesaw" and word == "along"):
                i = st.toks.index(word, 1) + 1
                if i < len(st.toks):
                    v = tk.StringVar(value=st.toks[i])
                    ttk.Label(body, text=label).grid(row=row, column=0, sticky="w")
                    cb = ttk.Combobox(body, values=choices, textvariable=v, width=8, state="readonly")
                    cb.grid(row=row, column=1, sticky="w")
                    cb.bind("<<ComboboxSelected>>", lambda e, i=i, v=v: self._set_word(i, v.get()))
                    row += 1
        if st.kind == "surface" and len(st.toks) > 1:
            v = tk.StringVar(value=st.toks[1])
            ttk.Label(body, text="Surface").grid(row=row, column=0, sticky="w")
            cb = ttk.Combobox(body, values=B.SURFACES, textvariable=v, width=8, state="readonly")
            cb.grid(row=row, column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", lambda e, v=v: self._set_word(1, v.get()))
            row += 1
        if st.kind in HANG_KINDS and self._shape(st):
            hv = tk.StringVar(value=self._hang_label(st))     # (142.58.72: a float it is UNDER counts)
            ttk.Label(body, text="Hangs down").grid(row=row, column=0, sticky="w")
            hc = ttk.Combobox(body, values=HANGS, textvariable=hv, width=13)     # (142.58.73: or typed, units)
            hc.grid(row=row, column=1, sticky="w")
            hc.bind("<<ComboboxSelected>>", lambda e, v=hv: self.set_hang(v.get()))
            hc.bind("<Return>", lambda e, v=hv: self.set_hang(v.get()))
            row += 1
            if "ramp" in st.toks:
                rf = ttk.Frame(body)
                rf.grid(row=row, column=0, columnspan=2, sticky="w", pady=(4, 0))
                ttk.Button(rf, text="Add stepped rails", command=lambda: self.add_rails("steps")).pack(side="left")
                ttk.Button(rf, text="Smooth rails", command=lambda: self.add_rails("smooth")).pack(side="left",
                                                                                                  padx=4)
                row += 1
            if st.kind in ("floor", "wall", "goal"):
                row = self._cut_rows(st, body, row)
            und = self._surface_under(st)            # (SPEC.md 142.58.74: what its cells really are)
            v = tk.StringVar(value="(mixed)" if und == "mixed" else und)
            ttk.Label(body, text="Surface").grid(row=row, column=0, sticky="w")
            cb = ttk.Combobox(body, values=B.SURFACES, textvariable=v, width=8, state="readonly")
            cb.grid(row=row, column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", lambda e, v=v: self.set_surface(v.get()))
            row += 1
            for ln_, nm_, code_ in self._surfaces_on(st):    # (142.58.74: one painted on PART of it, by name)
                pf = ttk.Frame(body)
                pf.grid(row=row, column=0, columnspan=2, sticky="w")
                ttk.Label(pf, text="%s on part: %s" % (nm_, code_)).pack(side="left")
                ttk.Button(pf, text="Remove", command=lambda l_=ln_: self._edit(
                    self.doc.remove, l_, label="the surface")).pack(side="left", padx=4)
                row += 1
        if st.kind in B.VIS_HIDEABLE:
            v = tk.BooleanVar(value=st.toks[-1] == "hidden")
            ttk.Checkbutton(body, text="Hidden on purpose (a secret: no warning)", variable=v,
                            command=lambda v=v: self._edit(self.doc.set_flag, self.sel, "hidden", v.get())).grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(4, 0))
            row += 1
        hint = next((it[3] for _g, its in PALETTE for it in its if it[2].split()[0:2] == st.toks[0:2]
                     or (it[2].split()[0] == st.kind and st.kind not in ("prop", "surface", "tube", "pad"))), "")
        self.ins_help.config(text=hint)
        err = a["error"] if a["error_line"] == st.line else ""
        self.ins_err.config(text=err)

    def _fill_multi(self):
        """several parts (Ctrl-click): what they can share - a height, a surface, a hang - and Delete"""
        ttk, tk = self.ttk, self.tk
        body = self.ins_body
        sts = [self.doc.statement(l_) for l_ in self.sels]
        ground = [st for st in sts if st.kind in ("floor", "wall", "goal") and self._shape(st)]
        self.ins_title.config(text="%d parts selected" % len(sts))
        self.ins_line.config(text=", ".join(sorted({_plain_kind(st) for st in sts})))
        self.raw.set("")
        self.ins_err.config(text="")
        self.ins_help.config(text="Ctrl-click (Command-click on a Mac) adds or removes a part; drag any of them "
                             "(or use the arrow keys) to move them all. Changes here apply to every selected "
                             "floor, wall or goal; Delete removes them all, Ctrl+C copies them.")
        row = 0
        if ground:
            flats = [float(st.toks[st.toks.index("flat") + 1]) for st in ground if "flat" in st.toks]
            hv = tk.StringVar(value="%g" % flats[0] if flats else "")
            ttk.Label(body, text="Height").grid(row=row, column=0, sticky="w")
            fr = ttk.Frame(body)
            fr.grid(row=row, column=1, sticky="w")
            sp = ttk.Spinbox(fr, from_=-60, to=60, increment=0.5, width=6, textvariable=hv)
            sp.pack(side="left")
            ttk.Button(fr, text="Set", width=4, command=lambda: self.multi_height(set_to=hv.get())).pack(side="left")
            row += 1
            ttk.Label(body, text="Raise").grid(row=row, column=0, sticky="w")
            fr2 = ttk.Frame(body)
            fr2.grid(row=row, column=1, sticky="w")
            for d_ in (-1, -0.5, 0.5, 1):
                ttk.Button(fr2, text="%+g" % d_, width=4, command=lambda d_=d_: self.multi_height(by=d_)).pack(
                    side="left")
            row += 1
            sv = tk.StringVar(value="")
            ttk.Label(body, text="Surface").grid(row=row, column=0, sticky="w")
            cb = ttk.Combobox(body, values=B.SURFACES, textvariable=sv, width=8, state="readonly")
            cb.grid(row=row, column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", lambda e: self.multi_surface(sv.get()))
            row += 1
            hv2 = tk.StringVar(value="")
            ttk.Label(body, text="Hangs down").grid(row=row, column=0, sticky="w")
            hc = ttk.Combobox(body, values=HANGS, textvariable=hv2, width=13)
            hc.grid(row=row, column=1, sticky="w")
            hc.bind("<<ComboboxSelected>>", lambda e: self.set_hang(hv2.get()))
            hc.bind("<Return>", lambda e: self.set_hang(hv2.get()))
            row += 1

    def height_plan(self, lines, set_to=None, by=None):
        """SPEC.md 142.58.62: the selection's height change as ONE set of new statements, {line: code}, worked
        out on the course as it stands and written at once - so no state half-way through it exists to be
        checked. BY: every absolute height of every selected part (bbedproj.raised_toks: a floor's, wall's or
        goal's flat or ramp, water, a pit, a hump, a chute's ways, a tube's body) moved BY units; SET_TO: a
        flat floor, wall or goal to that height (a ramp keeps its own). What stands on a selected floor, wall
        or goal - a part wholly on its cells, the ground laid over it (a floor tile, a wall, water), a tube
        with both ends on it - moves with it by the same amount, as it rides a drag (142.58.34); every other
        height in the grammar is relative to the floor under it and follows by itself. -> ({line: code},
        how many of them rode along)"""
        codes, rode = {}, 0
        delta, moved = {}, {}
        for ln in lines:
            st = self.doc.statement(ln)
            if set_to not in (None, ""):
                if st.kind in ("floor", "wall", "goal") and "flat" in st.toks:
                    i = st.toks.index("flat") + 1
                    delta[ln] = float(set_to) - float(st.toks[i])
            elif by:
                delta[ln] = by
        sel = set(lines)
        for ln in list(delta):
            st = self.doc.statement(ln)
            d = delta[ln]
            t = E.raised_toks(st.toks, d) if d else None
            if t is not None:
                codes[ln], moved[ln] = E.join_tokens(t), d
            sh = self._shape(st) if st.kind in ("floor", "wall", "goal") else None
            if not sh or not d:
                continue
            rect = sh[2]
            on = [w for w, _c in self.doc.riders(rect, skip=sel)[0]]
            for o in self.doc.statements():         # (the ground laid wholly over it: a later tile, a wall, water)
                if o.line in sel or o.line <= ln or o.kind not in ("floor", "wall", "goal", "water"):
                    continue
                g = self.doc._ground_shape(o)
                if g and rect[0] <= g[1][0] and rect[1] <= g[1][1] and g[1][2] <= rect[2] and g[1][3] <= rect[3]:
                    on.append(o.line)
            for o in on:
                if o in codes or o in delta:
                    continue
                t = E.raised_toks(self.doc.statement(o).toks, d)
                if t is not None:
                    codes[o], moved[o] = E.join_tokens(t), d
                    rode += 1
        rode += self._walls_kept_up(codes, moved)
        return codes, rode

    def _walls_kept_up(self, codes, moved):
        """SPEC.md 142.58.62's smart half: a part RAISED past a wall beside it that walled it off (a floor, a chute
        between its curbs) leaves that wall sunk under every floor it touches - a `wall` warning. Such a wall - one
        the plan would sink, not sunk before, whose sunk cell is beside a cell of a part the plan raises - goes up
        with it, by the most its raised neighbours move; a wall the plan sinks any other way is left, and warns.
        MOVED: {line: units} of every line in CODES. CODES gains the walls -> how many"""
        if not codes or not any(d > 0 for d in moved.values()):
            return 0
        a0 = self.doc.analysis()
        up = {c: moved[d_["line"]] for c, d_ in a0["cells"].items() if moved.get(d_["line"], 0) > 0}
        lines = list(self.doc.lines)
        for ln, code in codes.items():
            lines[ln - 1] = code
        a1 = E.analyse("\n".join(lines) + "\n", self.doc.path or "<course>")
        was = {w["line"] for w in a0.get("warnings", []) if w["kind"] == "wall"}
        lift = {}
        for w in a1.get("warnings", []):
            ln, c = w["line"], w.get("cell")
            if w["kind"] != "wall" or ln is None or c is None or ln in was or ln in codes:
                continue
            ds = [up[n] for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)) if n in up]
            if ds:
                lift[ln] = max([lift.get(ln, 0)] + ds)
        n = 0
        for ln, d in sorted(lift.items()):
            t = E.raised_toks(self.doc.statement(ln).toks, d)
            if t is not None:
                codes[ln] = E.join_tokens(t)
                n += 1
        return n

    def multi_height(self, set_to=None, by=None):
        """every selected floor, wall and goal: a flat one to SET_TO, or every height (a ramp's two ends) BY - and
        what stands on them with them; ONE edit, the course checked once, after (SPEC.md 142.58.62)"""
        lines = sorted(set(self.sels) | ({self.sel} if self.sel else set()))
        codes, rode = self.height_plan(lines, set_to=set_to, by=by)
        if not codes:
            self._msg("Nothing selected has a height to change")
            return None
        n = len(codes) - rode
        label = ("set %d heights to %s" % (n, set_to)) if set_to not in (None, "") else \
            ("%s %d parts by %g" % ("raise" if by > 0 else "lower", n, abs(by)))

        def go():
            return self.doc.set_many(codes, label=label)
        r = self._edit(go)
        if r is not None:
            w = getattr(self, "edit_warned", None) or []
            if getattr(self, "undo_mark", None) == (self.doc.text(), len(self.doc.undo_stack)):
                label += " - kept, but the course cannot be built like this (the bar above says why, and Undoes it)"
            self._msg(getattr(self, "edit_note", "") + "%s%s%s" % (
                label[:1].upper() + label[1:], (", and %d more with them (on them, or a wall beside them kept above them)" % rode) if rode else "",
                (" - %d new warning%s, nothing refused (the list below): %s" % (
                    len(w), "" if len(w) == 1 else "s", w[0]["msg"].split(": ", 1)[-1][:120])) if w else ""))
        self._fill_inspector()
        return r

    def multi_surface(self, surf):
        lines = list(self.sels)

        def go():
            with self.doc.group("surfaces"):
                for ln in lines:
                    st = self.doc.statement(ln)
                    sh = self._shape(st)
                    if not sh:
                        continue
                    x0, y0, x1, y1 = sh[2]
                    self.doc.replace_area((x0, y0, x1 - 1, y1 - 1), kinds=(), surfaces=True,
                                          ground=[] if surf == "normal" else ["surface %s %s" % (surf, " ".join(
                                              sh[1]))])
            return True
        self._edit(go)
        self._fill_inspector()

    def add_rails(self, style):
        """RAILS beside the selected ramp, on both its long sides: walls 1.5 units over the ramp beside them,
        STEPPED (a wall a tile, each at the ramp's height there, joined where equal) or SMOOTH (one ramped wall,
        the ramp's plane raised). The cells they take are cut out of whatever was there"""
        st = self.doc.statement(self.sel)
        sh = self._shape(st)
        if not sh or "ramp" not in st.toks:
            return
        x0, y0, x1, y1 = sh[2]
        j = st.toks.index("ramp")
        ax, p0, p1, h0, h1 = st.toks[j + 1], int(st.toks[j + 2]), int(st.toks[j + 3]), float(st.toks[j + 4]), \
            float(st.toks[j + 5])
        if ax not in ("x", "y"):
            return
        RAIL = 1.5

        def hat(p):                             # the ramp's height at position p along its axis
            return h0 + (h1 - h0) * (p - p0) / float(p1 - p0)

        def f(v):
            return ("%d" % v) if v == int(v) else ("%g" % v)
        sides = [(x0, y0 - 1, x1, y0), (x0, y1, x1, y1 + 1)] if ax == "x" else [(x0 - 1, y0, x0, y1), (x1, y0, x1 + 1, y1)]
        walls, cuts = [], []
        for (a0, b0, a1, b1) in sides:
            cuts.append((a0, b0, a1 - 1, b1 - 1))
            if style == "smooth":
                walls.append("wall rect %d %d %d %d ramp %s %d %d %s %s" % (a0, b0, a1, b1, ax, p0, p1, f(h0 + RAIL),
                                                                          f(h1 + RAIL)))
                continue
            lo, hi = (a0, a1) if ax == "x" else (b0, b1)
            run = []
            for p in range(lo, hi):
                h = max(hat(p), hat(p + 1)) + RAIL
                h = -(-h * 2 // 1) / 2.0                 # up to the half unit
                if run and run[-1][2] == h:
                    run[-1][1] = p + 1
                else:
                    run.append([p, p + 1, h])
            for q0, q1, h in run:
                walls.append(("wall rect %d %d %d %d flat %s" % (q0, b0, q1, b1, f(h))) if ax == "x" else
                             ("wall rect %d %d %d %d flat %s" % (a0, q0, a1, q1, f(h))))

        def go():
            with self.doc.group("rails"):
                self.doc.replace_area(cuts, ground=walls, surfaces=True)
            return True
        if self._edit(go):
            self._msg("Added %d rail walls beside the ramp, %g units over it" % (len(walls), RAIL))

    def _shape(self, st):
        """(index of the shape word, the shape's tokens, (x0, y0, x1, y1) end-exclusive) of a floor, wall or
        goal laid by `tile` or `rect`, or None"""
        t = st.toks
        i = 1
        if i + 1 < len(t) and t[i] in ("half", "quarter"):
            i += 2
        if i < len(t) and t[i] == "tile" and i + 2 < len(t):
            x, y = int(t[i + 1]), int(t[i + 2])
            return i, t[i:i + 3], (x, y, x + 1, y + 1)
        if i < len(t) and t[i] == "rect" and i + 4 < len(t):
            x0, y0, x1, y1 = (int(t[i + k]) for k in range(1, 5))
            return i, t[i:i + 5], (x0, y0, x1, y1)
        return None

    def _slope_rows(self, st, body, row):
        """Flat or Ramp, for a floor, wall or goal: a ramp rises toward one side, from Low to High"""
        tk, ttk = self.tk, self.ttk
        sh = self._shape(st) if st.kind in ("floor", "wall", "goal") else None
        t = st.toks
        if not sh or not ("flat" in t or "ramp" in t):
            return row
        ttk.Label(body, text="Slope").grid(row=row, column=0, sticky="w")
        mode = tk.StringVar(value="Ramp" if "ramp" in t else "Flat")
        cb = ttk.Combobox(body, values=("Flat", "Ramp"), textvariable=mode, width=8, state="readonly")
        cb.grid(row=row, column=1, sticky="w")
        row += 1
        if "ramp" in t:
            i = t.index("ramp")
            ax, p0, p1, h0, h1 = t[i + 1:i + 6]
            lo, hi = sorted((float(h0), float(h1)))
            rises = {("x", True): "the right (+x)", ("x", False): "the left (-x)", ("y", True): "the bottom (+y)",
                     ("y", False): "the top (-y)"}.get((ax, float(h1) >= float(h0)), "")
        else:
            i = t.index("flat")
            lo = float(t[i + 1])
            hi = lo + 1
            rises = "the right (+x)"
        if "ramp" in t:
            dv = tk.StringVar(value=rises)
            lv, hv = tk.StringVar(value="%g" % lo), tk.StringVar(value="%g" % hi)
            ttk.Label(body, text="Rises toward").grid(row=row, column=0, sticky="w")
            dcb = ttk.Combobox(body, values=("the right (+x)", "the left (-x)", "the bottom (+y)", "the top (-y)"),
                               textvariable=dv, width=14, state="readonly")
            dcb.grid(row=row, column=1, sticky="w")
            row += 1
            for lab, var in (("Low end", lv), ("High end", hv)):
                ttk.Label(body, text=lab).grid(row=row, column=0, sticky="w")
                sp = ttk.Spinbox(body, from_=-60, to=60, increment=0.5, width=6, textvariable=var,
                                 command=lambda: self.set_slope("Ramp", dv.get(), lv.get(), hv.get()))
                sp.grid(row=row, column=1, sticky="w")
                sp.bind("<Return>", lambda e: self.set_slope("Ramp", dv.get(), lv.get(), hv.get()))
                row += 1
            dcb.bind("<<ComboboxSelected>>", lambda e: self.set_slope("Ramp", dv.get(), lv.get(), hv.get()))
        cb.bind("<<ComboboxSelected>>", lambda e: self.set_slope(mode.get(), rises, "%g" % lo, "%g" % hi))
        return row

    def set_slope(self, mode, rises, low, high):
        """rewrite the selected floor's height clause: `flat LOW`, or `ramp AXIS P0 P1 H0 H1` across its shape"""
        st = self.doc.statement(self.sel)
        sh = self._shape(st)
        if not sh:
            return
        x0, y0, x1, y1 = sh[2]
        t = list(st.toks)
        for w, n in (("flat", 2), ("ramp", 6)):
            if w in t:
                i = t.index(w)
                del t[i:i + n]
                break
        else:
            i = len(t)
        try:
            lo, hi = float(low), float(high)
        except ValueError:
            return
        if mode != "Flat":                      # a ramp rises a whole number of half units a tile
            ax_ = "y" if "bottom" in rises or "top" in rises else "x"
            n = (y1 - y0) if ax_ == "y" else (x1 - x0)
            rate = max(0.5, round((hi - lo) / float(n) * 2) / 2.0) if n else 0.5
            if lo + rate * n != hi:
                self._msg("High end set to %g: a ramp rises a whole number of half units on each of its %d "
                          "tiles" % (lo + rate * n, n))
            hi = lo + rate * n

        def f(v):
            return ("%d" % v) if v == int(v) else ("%g" % v)
        if mode == "Flat":
            t[i:i] = ["flat", f(lo)]
        else:
            ax = "y" if "bottom" in rises or "top" in rises else "x"
            p0, p1 = (y0, y1) if ax == "y" else (x0, x1)
            up = "right" in rises or "bottom" in rises
            t[i:i] = ["ramp", ax, str(p0), str(p1), f(lo if up else hi), f(hi if up else lo)]
        self._edit(self.doc.set_tokens, self.sel, t, label="the slope")

    def _surface_of(self, st):
        """the `surface` statement painted over exactly this floor's shape: (surface, its line), or None"""
        sh = self._shape(st)
        if not sh:
            return None
        for s_ in self.doc.statements():
            if s_.kind == "surface" and len(s_.toks) > 2 and s_.toks[2:] == list(sh[1]):
                return s_.toks[1], s_.line
        return None

    def _shape_cells(self, st):
        sh = self._shape(st)
        if not sh:
            return set()
        x0, y0, x1, y1 = sh[2]
        return {(x, y) for x in range(x0, x1) for y in range(y0, y1)}

    def _surface_under(self, st):
        """SPEC.md 142.58.74: the surface ST's cells really have, every `surface` read in file order as the
        compiler reads them: its name when every cell has the same, "mixed" otherwise"""
        cells = self._shape_cells(st)
        src = self.doc.analysis().get("src")
        got = {}
        for surf, tiles, _ln, *_ in (src.surfaces if src is not None else ()):
            for c in set(tiles) & cells:
                got[c] = B.SURFACES[surf]
        names = {got.get(c, "normal") for c in cells}
        return names.pop() if len(names) == 1 else "mixed"

    def _surfaces_on(self, st):
        """the `surface` statements painted on PART of ST's cells (not its own, over exactly its shape):
        [(line, surface, its text)]"""
        cells = self._shape_cells(st)
        own = self._surface_of(st)
        src = self.doc.analysis().get("src")
        out = []
        for surf, tiles, ln, *_ in (src.surfaces if src is not None else ()):
            if (own and ln == own[1]) or not set(tiles) & cells:
                continue
            try:
                out.append((ln, B.SURFACES[surf], " ".join(self.doc.statement(ln).toks)))
            except E.EditError:
                pass
        return out

    def set_surface(self, surf):
        """the whole piece to SURF (SPEC.md 142.58.74): its own `surface` set, and every one painted wholly inside
        it taken out, so what the box says is what every cell is"""
        st = self.doc.statement(self.sel)
        sh = self._shape(st)
        cells = self._shape_cells(st)
        line = self.sel
        src = self.doc.analysis().get("src")

        def go():
            with self.doc.group("the surface"):
                own = self._surface_of(st)
                inside = [ln for _s, tiles, ln, *_ in (src.surfaces if src is not None else ())
                          if set(tiles) <= cells and not (own and ln == own[1])]
                partial = [ln for _s, tiles, ln, *_ in (src.surfaces if src is not None else ())
                           if set(tiles) & cells and not set(tiles) <= cells]
                for ln in sorted(inside + ([own[1]] if own else []), reverse=True):
                    self.doc.remove(ln)
                if surf != "normal" or partial:      # (after any it only overlaps: a later surface wins)
                    self.doc.insert("surface %s %s" % (surf, " ".join(sh[1])))
            return True
        self._edit(go)
        self.select(line if line <= len(self.doc.lines) else None)

    def _companions(self, line):
        """the lines that travel with LINE: a floor's, wall's or goal's own `surface` (the same shape)"""
        try:
            st = self.doc.statement(line)
        except E.EditError:
            return []
        cur = self._surface_of(st) if st.kind in ("floor", "wall", "goal") else None
        fl = self._float_of(st) if st.kind in ("floor", "wall", "goal") else None
        return ([cur[1]] if cur else []) + ([fl[1]] if fl else [])

    # -- the route (SPEC.md 142.58.22) ---------------------------------------------
    def _ways(self):
        """every `way` statement in file order: [(line, x, y, branch or None)]"""
        out = []
        for st in self.doc.statements():
            if st.kind == "way" and len(st.toks) >= 3:
                try:
                    br = st.toks[st.toks.index("branch") + 1] if "branch" in st.toks else None
                    out.append((st.line, int(st.toks[1]), int(st.toks[2]), br))
                except (ValueError, IndexError):
                    pass
        return out

    def _route_rows(self, st, body, row):
        """a route point's panel: the whole route listed (a click selects a point), and its edits"""
        tk, ttk = self.tk, self.ttk
        ways = [w for w in self._ways() if self._br_shown(w[3]) or w[0] == st.line]   # 142.58.43: the branch shown
        mine = next((w for w in ways if w[0] == st.line), None)
        same = [w for w in ways if mine and w[3] == mine[3]]
        k = same.index(mine) if mine in same else 0
        ttk.Label(body, text="Route point %d of %d%s" % (k + 1, len(same), (" (branch %s)" % mine[3]) if mine and
                                                          mine[3] else ""), font=("TkDefaultFont", 9, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=(6, 0))
        row += 1
        bf = ttk.Frame(body)                    # SPEC.md 142.58.43: the branch picker here too (the plan's twin)
        bf.grid(row=row, column=0, columnspan=2, sticky="w")
        ttk.Label(bf, text="Show and edit").pack(side="left")
        bcb = ttk.Combobox(bf, textvariable=self.route_branch, state="readonly", width=16,
                           values=(ALL_BRANCHES, MAIN_ROUTE) + tuple(self._branches()) + (NEW_BRANCH,))
        bcb.pack(side="left", padx=4)
        bcb.bind("<<ComboboxSelected>>", lambda e: (self._branch_chosen(), self._fill_inspector()))
        row += 1
        ttk.Label(body, text="Ctrl-click the plan to add a point to this route after the selected one.",
                  foreground="#666", wraplength=300).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1
        lb = tk.Listbox(body, height=min(10, max(3, len(ways))), width=34, exportselection=False)
        start = next((s_ for s_ in self.doc.statements() if s_.kind == "start"), None)
        lb.insert("end", "start  %s" % " ".join(start.toks[1:3]) if start else "start  (none)")
        n = {}
        for i, (ln, x, y, br) in enumerate(ways):
            n[br] = n.get(br, 0) + 1
            lb.insert("end", "%2d.  %d, %d%s   (line %d)" % (n[br], x, y, ("   branch %s" % br) if br else "", ln))
            if ln == st.line:
                lb.selection_set(i + 1)
                lb.see(i + 1)
        lb.grid(row=row, column=0, columnspan=2, sticky="we")
        lb.bind("<<ListboxSelect>>", lambda e: lb.curselection() and lb.curselection()[0] > 0 and self.select(
            ways[lb.curselection()[0] - 1][0], scroll=True))
        row += 1
        fr = ttk.Frame(body)
        fr.grid(row=row, column=0, columnspan=2, sticky="w", pady=2)
        ttk.Button(fr, text="Insert one after", command=lambda: self.route_insert(st.line)).pack(side="left")
        if mine and not mine[3]:                # 142.58.43: a main point - fork a new branch from it
            ttk.Button(fr, text="Branch from here", command=lambda: self.route_fork(st.line)).pack(side="left")
        row += 1
        fr = ttk.Frame(body)                    # (a second line: five buttons ran off the inspector, 142.58.54)
        fr.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 2))
        ttk.Button(fr, text="Earlier", width=7, command=lambda: self.route_shift(st.line, -1)).pack(side="left")
        ttk.Button(fr, text="Later", width=6, command=lambda: self.route_shift(st.line, 1)).pack(side="left")
        ttk.Button(fr, text="Delete", width=7, command=self.delete).pack(side="left")
        row += 1
        ttk.Label(body, text="With Route on, drag a point on the plan. An edit that leaves a point off the floor "
                            "moves it to the nearest floor by itself.", foreground="#666", wraplength=300).grid(
            row=row, column=0, columnspan=2, sticky="w")
        return row + 1

    def route_insert(self, line):
        """a route point after LINE's: halfway to the next point of its route (or one cell on past it), on floor"""
        ways = self._ways()
        me = next(w for w in ways if w[0] == line)
        same = [w for w in ways if w[3] == me[3]]
        i = same.index(me)
        if i + 1 < len(same):
            nx, ny = (me[1] + same[i + 1][1]) // 2, (me[2] + same[i + 1][2]) // 2
        elif i > 0:
            nx, ny = 2 * me[1] - same[i - 1][1], 2 * me[2] - same[i - 1][2]
        else:
            nx, ny = me[1] + 1, me[2]
        code = "way %d %d%s" % (nx, ny, (" branch %s" % me[3]) if me[3] else "")
        ln = self._edit(self.doc.insert, code, after=line, label="insert a route point")
        if ln:
            self.select(ln)

    def route_shift(self, line, d):
        """a route point one place earlier (D -1) or later (+1) in its route: two lines swap their text"""
        ways = self._ways()
        me = next(w for w in ways if w[0] == line)
        same = [w for w in ways if w[3] == me[3]]
        j = same.index(me) + d
        if not 0 <= j < len(same):
            return
        other = same[j][0]
        a_, b_ = self.doc.statement(line).code, self.doc.statement(other).code
        if self._edit(self.doc.set_many, {line: b_, other: a_}, label="reorder the route"):
            self.select(other)

    # -- drag resizing (SPEC.md 142.58.22) -----------------------------------------
    def _resizable(self):
        """the one selected floor, wall, goal or hole laid by `tile` or `rect`: (statement, shape, rect), or None"""
        if not self.sel or len(self.sels) > 1 or self.view.get() != "plan":
            return None
        try:
            st = self.doc.statement(self.sel)
        except E.EditError:
            return None
        sh = self._shape(st) if st.kind in ("floor", "wall", "goal", "hole") else None
        return (st, sh, sh[2]) if sh else None

    def _handles(self, rect):
        """the eight resize handles of RECT (end-exclusive cells): [(name, canvas x, canvas y)]"""
        x0, y0, x1, y1 = rect
        ax, ay = self._cpx(x0, y0)
        bx, by = self._cpx(x1, y1)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        return [("nw", ax, ay), ("n", mx, ay), ("ne", bx, ay), ("e", bx, my), ("se", bx, by), ("s", mx, by),
                ("sw", ax, by), ("w", ax, my)]

    def _handle_at(self, e):
        rz = self._resizable()
        if not rz:
            return None
        x, y = self.cv.canvasx(e.x), self.cv.canvasy(e.y)
        for h, hx, hy in self._handles(rz[2]):
            if abs(hx - x) <= 7 and abs(hy - y) <= 7:
                return h
        return None

    def _resize_motion(self, e):
        d = self.drag
        s = CELL * self.zoom
        gx = int(round(self.cv.canvasx(e.x) / s)) + self.origin[0]      # (the nearest grid LINE)
        gy = int(round(self.cv.canvasy(e.y) / s)) + self.origin[1]
        x0, y0, x1, y1 = d["orig"]
        h = d["resize"]
        if "w" in h:
            x0 = min(gx, x1 - 1)
        if "e" in h:
            x1 = max(gx, x0 + 1)
        if "n" in h:
            y0 = min(gy, y1 - 1)
        if "s" in h:
            y1 = max(gy, y0 + 1)
        if (x0, y0, x1, y1) != d["rect"]:
            d["rect"] = (x0, y0, x1, y1)
            self._draw_plan()

    def resize_sel(self, rect):
        """the selected floor, wall, goal or hole laid over RECT (end-exclusive) instead: it cuts its way into
        what is there (as a move does), a ramp keeps its slope along its run (its span and end heights follow the
        new extent), its own surface and hang go with it, its guard rails follow its edges (142.58.70), and the
        floor round it is rejoined"""
        st, sh, old = self._resizable()
        x0, y0, x1, y1 = rect
        shape = ["tile", str(x0), str(y0)] if (x1 - x0, y1 - y0) == (1, 1) else ["rect"] + [str(v) for v in rect]

        def reshaped(t, si, n):
            return E.reshape(t, si, n, rect)
        code = reshaped(st.toks, sh[0], len(sh[1]))
        comp = []
        for ln in self._companions(self.sel):
            cs = self.doc.statement(ln)
            csh = None if cs.kind == "surface" else self._shape(cs)
            if cs.kind == "surface":
                comp.append(E.join_tokens(cs.toks[:2] + shape))
            elif csh:
                comp.append(reshaped(cs.toks, csh[0], len(csh[1])))
        dest = (x0, y0, x1 - 1, y1 - 1)
        # SPEC.md 142.58.70: its guard rails follow its edges (found again by their text: the lines above move)
        rails = self.doc.rails_follow(old, tuple(rect), skip=[self.sel] + self._companions(self.sel)) \
            if st.kind != "hole" else []

        def go():
            with self.doc.group("resize %s" % st.kind):
                for ln in sorted([self.sel] + self._companions(self.sel), reverse=True):
                    self.doc.remove(ln)
                self.doc.replace_area(dest, ground=[code], surfaces=True)   # (the cells it takes keep no paint)
                for cc in comp:
                    self.doc.replace_area(dest, ground=[cc], kinds=(), surfaces=cc.startswith("surface"))
                self.doc.tidy((min(old[0], x0), min(old[1], y0), max(old[2], x1) - 1, max(old[3], y1) - 1))
                done = set()
                for _ln, gc, codes in rails:
                    w = next((s_ for s_ in self.doc.statements() if s_.line not in done and s_.kind == "guard"
                              and s_.code == gc), None)
                    if not w:
                        continue
                    if not codes:
                        self.doc.remove(w.line)
                        done = {d - (d > w.line) for d in done}
                        continue
                    self.doc.set_statement(w.line, codes[0])
                    for o in reversed(codes[1:]):
                        self.doc.insert(o, after=w.line)
                    done = {d + (len(codes) - 1) * (d > w.line) for d in done} | set(
                        range(w.line, w.line + len(codes)))
            return True
        if self._edit(go):
            ln = next((s_.line for s_ in self.doc.statements() if s_.code == code), None)
            self.area = dest
            self.select(ln)
            gone = sum(1 for r_ in rails if not r_[2])
            self._msg("Resized to %d x %d%s" % (x1 - x0, y1 - y0, (", its guard rails with it" + (
                " (%d no longer on it, taken out)" % gone if gone else "")) if rails else ""))

    def _route_ctrl(self):
        """does a Ctrl-click on the plan lay a route point (142.58.43)?  With Route on, when a branch is chosen
        above the plan or a route point is selected - otherwise Ctrl-click still adds to the selection"""
        if not self.show_route.get() or self.view.get() != "plan":
            return False
        if self.route_branch.get() not in (ALL_BRANCHES, NEW_BRANCH, ""):
            return True
        return any(w[0] == self.sel for w in self._ways())

    def _br_shown(self, br):
        """SPEC.md 142.58.43: is a route point of branch BR (None: the main route) shown and editable?"""
        v = self.route_branch.get()
        return v in (ALL_BRANCHES, NEW_BRANCH, "") or (br is None if v == MAIN_ROUTE else br == v)

    def _br_target(self):
        """the branch a Ctrl-clicked route point joins: the one chosen above the plan, else the selected point's
        (None: the main route)"""
        v = self.route_branch.get()
        if v == MAIN_ROUTE:
            return None
        if v not in (ALL_BRANCHES, NEW_BRANCH, ""):
            return v
        me = next((w for w in self._ways() if w[0] == self.sel), None)
        return me[3] if me else None

    def _branches(self):
        return sorted({w[3] for w in self._ways() if w[3]})

    def _carry_forks(self, m0):
        """SPEC.md 142.58.82: the main route changed from M0 ([(x, y)]): each branch's `from N` follows the main
        point it named - points inserted or removed before it renumber it, a point moved keeps its number, a
        removed fork goes to the point after it -> whether a statement changed"""
        import difflib
        m1 = [(x, y) for _l, x, y, b_ in self._ways() if b_ is None]
        if m1 == m0:
            return False
        mp = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, m0, m1, autojunk=False).get_opcodes():
            if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                mp.update((i1 + k, j1 + k) for k in range(i2 - i1))
            else:
                mp.update((i1 + k, min(j1 + k, max(j2 - 1, j1), len(m1) - 1)) for k in range(i2 - i1))
        changed = False
        for st in self.doc.statements():
            t = list(st.toks)
            if st.kind != "way" or "from" not in t[:-1] or "branch" not in t[:-1]:
                continue
            try:
                k = int(t[t.index("from") + 1])
            except ValueError:
                continue
            j = mp.get(k - 1)
            if j is None or j + 1 == k or not m1:
                continue
            t[t.index("from") + 1] = str(j + 1)
            self.doc.set_statement(st.line, " ".join(t), label="renumber a branch's fork")
            changed = True
        return changed

    def _fork_of(self, b):
        """SPEC.md 142.58.82: the main point (1-based) branch B names with `from`, else None"""
        for st in self.doc.statements():
            t = st.toks
            if st.kind == "way" and "branch" in t[:-1] and t[t.index("branch") + 1] == b and "from" in t[:-1]:
                try:
                    return int(t[t.index("from") + 1])
                except ValueError:
                    return None
        return None

    @staticmethod
    def branch_fork(main, first):
        """SPEC.md 142.58.81: where a branch whose first point is FIRST leaves the MAIN route ([(x, y)]), as
        bbcourse._branch_ways decides it - the NEAREST main point (cells across plus down), the earliest of
        several as near -> (its index, [every other index as near])"""
        if not main:
            return None, []
        d = [abs(x - first[0]) + abs(y - first[1]) for x, y in main]
        i0 = min(range(len(main)), key=lambda i: d[i])
        return i0, [i for i in range(len(main)) if i != i0 and d[i] == d[i0]]

    def branch_where(self, b):
        """SPEC.md 142.58.81: branch B in words - where it leaves the main route and where it rejoins - and
        whether that fork is in doubt -> (words, doubtful)"""
        src = self.doc.analysis()["src"]
        main = [t for t, _l in (src.ways if src is not None else ())]
        bw = [(x, y) for _ln, x, y, br_ in self._ways() if br_ == b]
        if not main or not bw:
            return "", False
        k_ = self._fork_of(b)
        if k_ is not None and not 1 <= k_ <= len(main):
            return ("%s forks from main point %d, and the main route has %d: set its first point's 'Forks from "
                    "main point'" % (b, k_, len(main))), True
        i0, ties = (k_ - 1, []) if k_ else self.branch_fork(main, bw[0])
        on = tuple(bw[0]) == tuple(main[i0])
        words = "%s leaves the main route at point %d (%d, %d)" % (b, i0 + 1, main[i0][0], main[i0][1])
        if k_:
            words += ", as its first point names (from %d)" % k_
        elif not on:
            words += ", the main point nearest its first point (%d, %d)" % tuple(bw[0])
        rj = next((k for k in range(i0 + 1, len(main)) if tuple(main[k]) == tuple(bw[-1])), None)
        words += ("; it rejoins at point %d" % (rj + 1)) if rj is not None else "; it ends on its own"
        doubt = bool(ties) and not on
        if doubt:
            words += (" - IN DOUBT: point%s %s %s as near. To fork where you mean, select the branch's first point "
                      "and set 'Forks from main point'" % ("s" if len(ties) > 1 else "",
                                                                 ", ".join(str(t + 1) for t in ties),
                                                                 "are" if len(ties) > 1 else "is"))
        return words, doubt

    def _draw_branch_points(self, c, s, src, b, bw):
        """SPEC.md 142.58.81: a shown branch's points, numbered, its FORK off the main route and its REJOIN"""
        main = [t for t, _l in src.ways]
        r_ = max(3.0, s * .2)
        for k, (ln_, x, y) in enumerate(bw):
            px, py = self._cpx(x + .5, y + .5)
            sel = ln_ == self.sel or ln_ in self.sels
            c.create_oval(px - r_, py - r_, px + r_, py + r_, fill="#ffd54f" if sel else "#9fd3ff", outline="#111",
                          width=2)
            if s >= 10:
                for dx_, col_ in ((1, "#000000"), (0, "#cfe9ff")):     # (a shadow: read on floor and void alike)
                    c.create_text(px + r_ + 2 + dx_, py - r_ - 2 + dx_, anchor="sw", fill=col_, text=str(k + 1),
                                  font=("TkDefaultFont", max(8, int(s / 3.0)), "bold"))
        if not main:
            return
        k_ = self._fork_of(b)
        if k_ is not None and not 1 <= k_ <= len(main):
            return
        i0 = k_ - 1 if k_ else self.branch_fork(main, bw[0][1:])[0]
        fx, fy = self._cpx(main[i0][0] + .5, main[i0][1] + .5)
        if tuple(bw[0][1:]) != tuple(main[i0]):     # (the leg the planner adds from the fork to the first point)
            c.create_line(fx, fy, *self._cpx(bw[0][1] + .5, bw[0][2] + .5), fill="#ff9f1c", width=2, dash=(2, 3),
                          arrow="last")
        R = r_ * 1.9
        c.create_oval(fx - R, fy - R, fx + R, fy + R, outline="#ff9f1c", width=3)
        c.create_text(fx, fy + R + 2, anchor="n", fill="#ff9f1c", text="fork %d" % (i0 + 1),
                      font=("TkDefaultFont", max(7, int(s / 3.0)), "bold"))
        rj = next((k for k in range(i0 + 1, len(main)) if tuple(main[k]) == (bw[-1][1], bw[-1][2])), None)
        if rj is not None:
            jx, jy = self._cpx(main[rj][0] + .5, main[rj][1] + .5)
            c.create_rectangle(jx - R, jy - R, jx + R, jy + R, outline="#7ee787", width=3)
            c.create_text(jx, jy + R + 2, anchor="n", fill="#7ee787", text="rejoin %d" % (rj + 1),
                          font=("TkDefaultFont", max(7, int(s / 3.0)), "bold"))

    def _branch_chosen(self, e=None):
        """the branch picker: NEW_BRANCH asks a name (the branch exists once its first point is Ctrl-clicked)"""
        if self.route_branch.get() == NEW_BRANCH:
            from tkinter import simpledialog
            name = simpledialog.askstring("New branch", "The new branch's name (one word, e.g. GLASS):",
                                          parent=self.root)
            name = (name or "").strip().split()[0] if (name or "").strip() else ""
            if not name:
                self.route_branch.set(ALL_BRANCHES)
            else:
                self.route_branch.set(name)
                mains = [w[0] for w in self._ways() if w[3] is None]   # (SPEC.md 142.58.82: the SELECTED main
                self.fork_from = (mains.index(self.sel) + 1) if self.sel in mains else None   # point is its fork)
                self._msg(("Branch %s forks from main point %d: Ctrl-click its points in order; end on a main point "
                           "to rejoin" % (name, self.fork_from)) if self.fork_from else
                          ("Branch %s: Ctrl-click the main point it forks from (a faded dot) first, then its cells "
                           "in order; end on a main point to rejoin" % name))
        self.show_route.set(True)
        self._redraw()
        v = self.route_branch.get()
        if v not in (ALL_BRANCHES, MAIN_ROUTE, NEW_BRANCH, ""):
            words, _doubt = self.branch_where(v)    # (SPEC.md 142.58.81)
            if words:
                self._msg(words)

    def route_fork(self, line, name=None):
        """SPEC.md 142.58.43: a NEW branch forking from main route point LINE - its first point on that very cell
        (so branch_route forks exactly there), the picker set to it and the point selected, so Ctrl-clicks lay
        the rest"""
        me = next((w for w in self._ways() if w[0] == line), None)
        if me is None:
            return
        if name is None:
            from tkinter import simpledialog
            name = simpledialog.askstring("Branch from here", "The new branch's name (1 - 5 of A-Z 0-9, e.g. "
                                          "GLASS):", parent=self.root)
        name = (name or "").strip().upper()
        if not name:
            return
        if name in self._branches():
            self._msg("There is already a branch %s: choose it above to add to it" % name)
            return
        mains = [w[0] for w in self._ways() if w[3] is None]
        frm = (" from %d" % (mains.index(line) + 1)) if line in mains else ""   # (SPEC.md 142.58.82: named)
        ln = self._edit(self.doc.insert, "way %d %d branch %s%s" % (me[1], me[2], name, frm),
                        after=self._ways()[-1][0], label="branch from a route point")
        if ln:
            self.route_branch.set(name)
            self.select(ln)
            self._msg("Branch %s forks at %d, %d: Ctrl-click its cells in order; end on a main point (the "
                      "faded dots) to rejoin" % (name, me[1], me[2]))
            self._redraw()

    def route_add(self, cell):
        """SPEC.md 142.58.43: Ctrl-click lays a route point on CELL, in the chosen branch: after the selected
        point when it is that branch's, else after that branch's last point - then selects it, so the next
        Ctrl-click follows it"""
        br = self._br_target()
        ways = self._ways()
        same = [w for w in ways if w[3] == br]
        me = next((w for w in same if w[0] == self.sel), None)
        after = me[0] if me else (same[-1][0] if same else (ways[-1][0] if ways else None))
        code = "way %d %d%s" % (cell[0], cell[1], (" branch %s" % br) if br else "")
        if br and not same:                     # SPEC.md 142.58.82: a branch's FIRST point names its fork
            mains = [w for w in ways if w[3] is None]
            k_ = getattr(self, "fork_from", None)
            if not k_:
                k_ = next((i + 1 for i, w in enumerate(mains) if (w[1], w[2]) == tuple(cell)), None)
            if not k_:
                self._error("Branch %s starts from a main route point: click the main point it leaves from, choose "
                            "New branch again (or Ctrl-click that main point first), then lay its points" % br)
                return
            code += " from %d" % k_
            self.fork_from = None
        ln = self._edit(self.doc.insert, code, after=after, label="add a route point")
        if ln:
            self.select(ln)
            self._msg("Route point at %d, %d%s; Ctrl-click the next one" % (cell[0], cell[1],
                                                                          (" (branch %s)" % br) if br else ""))

    def _way_at(self, e):
        """the route point under the pointer on the plan (Route on), or None"""
        if self.view.get() != "plan" or not self.show_route.get():
            return None
        x, y = self.cv.canvasx(e.x), self.cv.canvasy(e.y)
        s = CELL * self.zoom
        for ln, wx, wy, _br in [w for w in self._ways() if self._br_shown(w[3])]:
            px, py = self._cpx(wx + .5, wy + .5)
            if (px - x) ** 2 + (py - y) ** 2 <= max(6.0, s * .3) ** 2:
                return ln
        return None

    def _float_of(self, st):
        """the `float` statement over exactly this shape: (its thickness in units, its line), or None"""
        sh = self._shape(st)
        if not sh:
            return None
        for s_ in self.doc.statements():
            if s_.kind == "float" and s_.toks[1:1 + len(sh[1])] == list(sh[1]):
                rest = s_.toks[1 + len(sh[1]):]
                return (None if rest[:2] == ["thick", "ground"] else float(rest[1]) if rest[:1] == ["thick"]
                        else 3.0), s_.line
        return None

    def _hang_under(self, st, skip=None):
        """SPEC.md 142.58.72: how far the cells of ST's shape hang by the OTHER float statements (all but line
        SKIP), in file order as the compiler takes them: their depth in units when every cell hangs the same,
        None when none floats (to the ground), "mixed" otherwise"""
        sh = self._shape(st)
        if not sh:
            return None
        x0, y0, x1, y1 = sh[2]
        cells = {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
        src = self.doc.analysis().get("src")
        dep = {}
        for fcells, fln, d in (src.floats if src is not None else ()):
            if fln == skip:
                continue
            for c in fcells & cells:
                if d is None:
                    dep.pop(c, None)
                else:
                    dep[c] = d / 8.0
        got = {dep.get(c) for c in cells}
        return got.pop() if len(got) == 1 else "mixed"

    def _hang_label(self, st):
        """the Hangs down box's value for ST: its own float's, else the one it is under (142.58.72)"""
        fl = self._float_of(st)
        u = (fl[0] if fl else self._hang_under(st))
        return "to the ground" if u is None else "(mixed)" if u == "mixed" else "%g units" % u

    def set_hang(self, how):
        """`Hangs down`: to the ground (no float), or so many units (`float <shape> [thick N]`)"""
        lines = [l_ for l_ in (self.sels or [self.sel]) if l_]
        how = how.strip()
        if how.lower() not in ("to the ground", "ground"):       # SPEC.md 142.58.73: any depth, typed
            try:
                u = float(how.split()[0])
            except (ValueError, IndexError):
                u = -1
            if u * 4 != int(u * 4) or not 0.25 <= u <= B.FLOAT_THICK_MAX:
                self.root.bell()
                self.status.config(text="Hangs down takes units, a multiple of 0.25 from 0.25 to %d, or 'to the "
                                "ground' - not %r" % (B.FLOAT_THICK_MAX, how))
                return
            how = "%g units" % u
        else:
            how = "to the ground"

        def go():
            with self.doc.group("hangs down"):
                for ln in sorted(lines, reverse=True):
                    st = self.doc.statement(ln)
                    sh = self._shape(st)
                    if not sh or st.kind not in HANG_KINDS:
                        continue
                    cur = self._float_of(st)
                    code = None if how == "to the ground" else "float %s%s" % (
                        " ".join(sh[1]), "" if how == "3 units" else " thick %s" % how.split()[0])
                    if code is None and self._hang_under(st, skip=cur[1] if cur else None) is not None:
                        # (SPEC.md 142.58.72: under a float that covers more - a castle's - "to the ground" is
                        # `thick ground`, or the cells would go on hanging by the bigger one)
                        code = "float %s thick ground" % " ".join(sh[1])
                    if cur and code:
                        self.doc.set_statement(cur[1], code)
                    elif cur:
                        self.doc.remove(cur[1])
                    elif code:
                        self.doc.replace_area(None, ground=[code])
            return True
        self._edit(go)

    # -- SPEC.md 142.58.65: ART - picked in Iso, moved by its X and Y, added from the parts list ------------------
    _ART_CACHE = {}
    NOOCC_LIVE = True       # SPEC.md 142.58.85: a noocclude-only edit keeps the picture (False: the red arm - it waits)
    OCC_DELAY = 1000        # (ms after the last noocclude edit before the occluders are cut again: one job, the newest)

    def _art_pixels(self, name):
        """the opaque pixels of courses/NAME ({(x, y)}, its width and height), or None when it does not read"""
        path = os.path.join(B.COURSE_DIR, name)
        try:
            key = (path, os.path.getmtime(path))
        except OSError:
            return None
        got = self._ART_CACHE.get(key)
        if got is None:
            try:
                px = B.read_bba(path)
            except B.CourseError:
                return None
            w = max((x for x, _ in px), default=-1) + 1
            h = max((y for _, y in px), default=-1) + 1
            got = self._ART_CACHE[key] = (frozenset(px), w, h)
        return got

    @staticmethod
    def _art_world(st):
        """SPEC.md 142.58.89: whether the `art` statement ST is in the world form (X Y the projection's pixels)"""
        return "world" in st.toks[4:]

    def _art_origin(self):
        """the shown picture's top-left (x0, y0) in the projection (meta x0, y0), or None with no picture: what a
        world art's X Y are moved by onto the picture (SPEC.md 142.58.89)"""
        meta = (self.pic or {}).get("meta") or {}
        return (meta["x0"], meta["y0"]) if "x0" in meta and "y0" in meta else None

    def _arts(self):
        """every `art` statement -> [(line, file, x, y, pixels, w, h)], in file order (the last is drawn on top);
        X Y the PICTURE's pixels - a world art's moved by the shown picture's origin (SPEC.md 142.58.89; with no
        picture it is left out)"""
        out = []
        org = self._art_origin()
        for st in self.doc.statements():
            if st.kind != "art" or len(st.toks) < 4:
                continue
            try:
                x, y = int(st.toks[2]), int(st.toks[3])
            except ValueError:
                continue
            if self._art_world(st):
                if org is None:
                    continue
                x, y = x + org[0], y + org[1]
            got = self._art_pixels(st.toks[1])
            if got:
                out.append((st.line, st.toks[1], x, y) + got)
        return out

    def _art_at(self, e):
        """the line of the art whose opaque pixel is under the Iso pointer, the topmost first, or None"""
        k = getattr(self, "iso_scale", None)
        if not k or not self.pic or self.view.get() != "iso":
            return None
        px, py = int(self.cv.canvasx(e.x) / k[0]), int(self.cv.canvasy(e.y) / k[1])
        for ln, _f, x, y, pix, _w, _h in reversed(self._arts()):
            if (px - x, py - y) in pix:
                return ln
        return None

    def _draw_art_sel(self, c):
        """the selected art's box, dashed, in Iso"""
        k = getattr(self, "iso_scale", None)
        if not k or not self.sel:
            return
        ad = getattr(self, "art_drag", None)
        for ln, _f, x, y, _pix, w, h in self._arts():
            if ln == self.sel:
                if ad and ad["line"] == ln:
                    x, y = x + ad["d"][0], y + ad["d"][1]
                c.create_rectangle(x * k[0] - 1, y * k[1] - 1, (x + w) * k[0] + 1, (y + h) * k[1] + 1,
                                   outline="#ffd54f", dash=(4, 3), width=2, tags="artsel")

    _INK_CACHE = {}

    def _art_inks(self, name):
        """courses/NAME's opaque pixels with their inks {(x, y): 0 - 3}, or None"""
        path = os.path.join(B.COURSE_DIR, name)
        try:
            key = (path, os.path.getmtime(path))
            got = self._INK_CACHE.get(key)
            if got is None:
                got = self._INK_CACHE[key] = B.read_bba(path)
            return got
        except (OSError, B.CourseError):
            return None

    def _art_live(self):
        return bool(self.pic and self.pic["meta"].get("art_live"))

    def _art_behind(self):
        """SPEC.md 142.58.87: the lines of the `art ... behind rails` statements"""
        return {st.line for st in self.doc.statements() if st.kind == "art" and "behind" in st.toks[4:]}

    def _rail_px(self):
        """SPEC.md 142.58.87: the picture's guard-rail pixels {(x, y)} (meta `rail_px`, runs), kept with the picture"""
        meta = self.pic["meta"] if self.pic else {}
        got = getattr(self, "_rail_cache", None)
        if got is None or got[0] is not meta:
            got = self._rail_cache = (meta, frozenset((x, y) for y, a, b in meta.get("rail_px") or ()
                                                      for x in range(a, b + 1)))
        return got[1]

    def _art_front(self, line):
        """SPEC.md 142.58.88: for the `art ... on WX WY` on LINE, a test (X, Y) -> whether the picture's pixel there
        was drawn IN FRONT of the cell it stands on (meta `depth`'s rank against depth.bin) - left the picture's;
        None for an art with no `on`, or a picture with no depth (a refused cell: the check says why)"""
        st = self.doc.statement(line)
        dp = self.pic.get("depth") if self.pic else None
        if st is None or dp is None or "on" not in st.toks[4:]:
            return None
        meta = self.pic["meta"]
        got = getattr(self, "_rank_cache", None)
        if got is None or got[0] is not meta:
            got = self._rank_cache = (meta, {(wx, wy): r for wx, wy, r in meta["depth"]["rank"]})
        i = st.toks.index("on", 4)                  # (SPEC.md 142.58.89: `world` may stand before it)
        try:
            r = got[1].get((int(st.toks[i + 1]), int(st.toks[i + 2])))
        except (ValueError, IndexError):
            return None
        if r is None:
            return None
        W, H = meta["width"], meta["lines"]
        return lambda X, Y: 0 <= X < W and 0 <= Y < H and dp[Y * W + X] > r

    def _art_layered(self, line):
        """whether the art on LINE is drawn round what stands in front of it (behind rails, 142.58.87; on a cell,
        142.58.88), so a drag draws it again where it is rather than moving one drawing"""
        return (line in self._art_behind() and bool(self._rail_px())) or self._art_front(line) is not None

    @staticmethod
    def _art_key(text):
        """TEXT with every `art` statement's line blanked to one token: two texts with one key draw one picture
        once the window paints the art itself (SPEC.md 142.58.78)"""
        return tuple("art" if ln.split()[:1] == ["art"] else ln for ln in text.split("\n"))

    def _art_paint(self, img, herc):
        """SPEC.md 142.58.78: every art of the course AS IT STANDS painted over the picture (which left it out),
        the one being dragged excepted - it is drawn on its own, under the pointer"""
        if not self._art_live():
            return img
        meta = self.pic["meta"]
        W, H = meta["width"], meta["lines"]
        pal = [tuple(v) for v in meta.get("pal") or ((0, 0, 0), (85, 255, 255), (255, 85, 255), (255, 255, 255))]
        skip = (getattr(self, "art_drag", None) or {}).get("line")
        arts = [a for a in self._arts() if a[0] != skip]
        if not arts and not meta.get("art_over"):
            return img
        img = img.copy()
        px = img.load()
        behind, rails = self._art_behind(), self._rail_px()
        for ln, f, x, y, _pix, _w, _h in arts:
            skip_ = rails if ln in behind else ()   # (142.58.87: a rail's pixel stays the rail's)
            front = self._art_front(ln)             # (142.58.88: what is in front of its cell stays the picture's)
            for (ax, ay), v in (self._art_inks(f) or {}).items():
                X, Y = x + ax, y + ay
                if (X, Y) in skip_ or (front is not None and front(X, Y)):
                    continue
                if 0 <= X < W and 0 <= Y < H:
                    if herc:
                        pr = B.herc_pair(v, Y, X)
                        px[2 * X, Y] = (255,) * 3 if pr & 2 else (0,) * 3
                        px[2 * X + 1, Y] = (255,) * 3 if pr & 1 else (0,) * 3
                    else:
                        px[X, Y] = pal[v]
        for X, Y, v in meta.get("art_over") or ():  # (what the game draws over the art, over it again)
            if herc:
                pr = B.herc_pair(v, Y, X)
                px[2 * X, Y] = (255,) * 3 if pr & 2 else (0,) * 3
                px[2 * X + 1, Y] = (255,) * 3 if pr & 1 else (0,) * 3
            else:
                px[X, Y] = pal[v]
        return img

    def _draw_art_drag(self, c):
        """the dragged art, drawn on the canvas at its pointer offset (tag `artdrag`, moved as the pointer moves)"""
        ad = getattr(self, "art_drag", None)
        k = getattr(self, "iso_scale", None)
        if not ad or not k:
            return
        for ln, f, x, y, _pix, _w, _h in self._arts():
            if ln != ad["line"]:
                continue
            herc = self.adapter.get() == "herc"
            pal = self.pic["meta"].get("pal") or ((0, 0, 0), (85, 255, 255), (255, 85, 255), (255, 255, 255))
            col = ["#%02x%02x%02x" % tuple(v) for v in pal] if not herc else \
                  ["#000000", "#aaaaaa", "#aaaaaa", "#ffffff"]
            rows = {}
            x, y = x + ad["d"][0], y + ad["d"][1]
            rails = self._rail_px() if ln in self._art_behind() else ()   # (142.58.87: the rail in front, live)
            front = self._art_front(ln)             # (142.58.88: what stands in front of its cell, live)
            for (ax, ay), v in (self._art_inks(f) or {}).items():
                if (x + ax, y + ay) not in rails and not (front is not None and front(x + ax, y + ay)):
                    rows.setdefault(ay, []).append((ax, v))
            for ay, run in rows.items():
                run.sort()
                i = 0
                while i < len(run):
                    j = i
                    while j + 1 < len(run) and run[j + 1][0] == run[j][0] + 1 and run[j + 1][1] == run[i][1]:
                        j += 1
                    c.create_rectangle((x + run[i][0]) * k[0], (y + ay) * k[1], (x + run[j][0] + 1) * k[0],
                                       (y + ay + 1) * k[1], fill=col[run[i][1]], width=0, tags="artdrag")
                    i = j + 1

    def _art_motion(self, e):
        """SPEC.md 142.58.78: the art follows the pointer in whole picture pixels; nothing is compiled until it is
        let go, and then only the `art` statement's X and Y change - the picture needs no new job"""
        d = self.drag
        k = getattr(self, "iso_scale", None)
        if not k:
            return
        dx = int(round((self.cv.canvasx(e.x) - d["at"][0]) / k[0]))
        dy = int(round((self.cv.canvasy(e.y) - d["at"][1]) / k[1]))
        ad = getattr(self, "art_drag", None)
        if ad is None:
            if (dx, dy) == (0, 0):
                return
            self.art_drag = {"line": d["art"], "d": (dx, dy)}
            self._redraw()                      # (once: the picture without it, and it on its own)
            return
        if (dx, dy) != ad["d"]:
            self.cv.move("artsel", (dx - ad["d"][0]) * k[0], (dy - ad["d"][1]) * k[1])
            if self._art_layered(ad["line"]):
                ad["d"] = (dx, dy)                  # (SPEC.md 142.58.87/88: behind the rails, or on a cell - drawn
                self.cv.delete("artdrag")           # again where it is now, so what stands in front stays in front)
                self._draw_art_drag(self.cv)
                if self.cv.find_withtag("artsel"):  # (under the dashed box and the overlays, as drawn first)
                    self.cv.tag_lower("artdrag", "artsel")
            else:
                self.cv.move("artdrag", (dx - ad["d"][0]) * k[0], (dy - ad["d"][1]) * k[1])
            ad["d"] = (dx, dy)
            st = self.doc.statement(d["art"])
            try:
                self._msg("Art at %s %d, %d - let go to put it there"
                          % ("world position" if self._art_world(st) else "picture pixel (legacy)",
                             int(st.toks[2]) + dx, int(st.toks[3]) + dy))
            except (ValueError, IndexError, AttributeError):
                pass

    def _art_rows(self, st, body, row):
        """an art's nudges: 1 and 8 picture pixels each way"""
        ttk = self.ttk
        ttk.Label(body, text="Nudge").grid(row=row, column=0, sticky="w")
        fr = ttk.Frame(body)
        fr.grid(row=row, column=1, sticky="w")
        for k_, (lab, dx, dy) in enumerate((("\u2190 8", -8, 0), ("\u2190", -1, 0), ("\u2192", 1, 0), ("8 \u2192", 8, 0),
                                            ("\u2191 8", 0, -8), ("\u2191", 0, -1), ("\u2193", 0, 1), ("8 \u2193", 0, 8))):
            ttk.Button(fr, text=lab, width=4, command=lambda dx=dx, dy=dy, ln=st.line: self.nudge_art(ln, dx, dy)).grid(
                row=k_ // 4, column=k_ % 4, padx=1, pady=1)
        ttk.Label(body, text="Art is painted over the finished picture: it shows (and is picked) in the Iso "
                  "view, not the Plan. Drag it there to move it - it moves at once, with no new picture. "
                  + ("Its X and Y are a WORLD position (the course's own projection), so it stays on the course "
                     "when the picture's top moves." if self._art_world(st) else
                     "LEGACY: its X and Y are pixels of the PICTURE, so it slides whenever the picture's top "
                     "moves (a reach or alignment change). Convert the course's art to world positions below "
                     "(SPEC.md 142.58.89)."), foreground="#666" if self._art_world(st) else "#b04000",
                  wraplength=300, justify="left").grid(row=row + 1, column=0, columnspan=2, sticky="w")
        cell = self._art_cell_under(st.line)        # SPEC.md 142.58.88: anchored on the cell under its foot
        b = ttk.Button(body, text="Stand on the cell under it" + (" (%d, %d)" % cell if cell else ""),
                       command=lambda ln=st.line: self.art_stand(ln))
        b.grid(row=row + 2, column=0, columnspan=2, sticky="w", pady=(4, 0))
        if cell is None:
            b.state(["disabled"])
        row += 3
        if not self._art_world(st):                 # SPEC.md 142.58.89: the legacy lines converted, all at once
            cb = ttk.Button(body, text="Convert this course's art to world positions",
                            command=self.convert_art_world)
            cb.grid(row=row, column=0, columnspan=2, sticky="w", pady=(4, 0))
            if self._art_origin() is None:
                cb.state(["disabled"])
            row += 1
        return row

    def _legacy_arts(self):
        """SPEC.md 142.58.89: the lines of the course's legacy (picture-pixel) `art` statements; none on a course
        with a `view` (its art is the window's)"""
        if any(st.kind == "view" for st in self.doc.statements()):
            return []
        return [st.line for st in self.doc.statements() if st.kind == "art" and len(st.toks) >= 4
                and not self._art_world(st)]

    def convert_art_world(self, y0=None):
        """SPEC.md 142.58.89: every legacy `art` line rewritten in the world form, in ONE undo step, by the picture
        the art was placed on: the shown picture's x0 and the Y0 asked for (the shown picture's filled in: the
        same picture; an art that has slid since goes back by giving the Y0 it was placed on). Y0 given: no
        question. -> the number of lines converted, or None"""
        lines = self._legacy_arts()
        org = self._art_origin()
        if not lines or org is None:
            self._msg("No art to convert" if not lines else "Convert needs the course's picture: wait for it")
            return None
        if y0 is None:
            from tkinter import simpledialog
            y0 = simpledialog.askinteger(
                TITLE, "Convert %d art line%s to world positions.\n\nThe picture's Y0 the art was placed on - "
                "this picture's is %d, which keeps every art exactly where it is now. If the art has slid since "
                "you placed it (the picture's top moved), give the Y0 of the picture you placed it on instead, "
                "or drag it back first. (X0 %d stays.)" % (len(lines), "" if len(lines) == 1 else "s", org[1],
                                                           org[0]),
                initialvalue=org[1], parent=self.root)
            if y0 is None:
                return None
        import bbartworld
        try:
            text, done = bbartworld.convert_text(self.doc.text(), self.doc.path or "<course>", org[0], y0, lines)
        except B.CourseError as e:
            self._error(str(e))
            return None
        if self._edit(self.doc.set_text, text, label="convert the art to world positions") is None:
            return None
        self._msg("Converted %d art line%s to world positions (by the picture's X0 %d, Y0 %d%s)" % (
            len(done), "" if len(done) == 1 else "s", org[0], y0, "" if y0 == org[1] else ", not this picture's"))
        return len(done)

    def _art_cell_under(self, line):
        """SPEC.md 142.58.88: the cell the picture drew under the art's bottom-centre pixel (owners.bin, the first
        drawn pixel up from its foot that is not a guard rail's), or None with no picture or nothing drawn there"""
        if not self._art_live():
            return None
        meta, ow = self.pic["meta"], self.pic["owners"]
        W, H = meta["width"], meta["lines"]
        rails = self._rail_px()
        for ln, _f, x, y, _pix, w, h in self._arts():
            if ln != line:
                continue
            X = x + w // 2
            for Y in range(y + h - 1, y - 1, -1):
                if 0 <= X < W and 0 <= Y < H and ow[Y * W + X] >= 0 and (X, Y) not in rails:
                    return ow[Y * W + X] >> 8, ow[Y * W + X] & 255
        return None

    def art_stand(self, line):
        """SPEC.md 142.58.88: the art on LINE stood on the cell under its foot (`on WX WY`; a `behind rails` taken
        out - the anchor puts the back rails behind it and the front ones in front)"""
        cell = self._art_cell_under(line)
        st = self.doc.statement(line)
        if cell is None or st is None:
            return
        t = list(st.toks[:4]) + (["world"] if self._art_world(st) else []) + ["on", str(cell[0]), str(cell[1])]
        if t != list(st.toks) and self._edit(self.doc.set_statement, line, " ".join(t),
                                             label="stand the art on a cell") is not None:
            self.select(line)

    def nudge_art(self, line, dx, dy):
        st = self.doc.statement(line)
        try:
            x, y = int(st.toks[2]) + dx, int(st.toks[3]) + dy
        except (ValueError, IndexError):
            return
        t = list(st.toks)
        if self._art_world(st):                     # (SPEC.md 142.58.89: a world position may be negative)
            t[2], t[3] = str(x), str(y)
        else:
            t[2], t[3] = str(max(0, x)), str(max(0, y))
        if self._edit(self.doc.set_statement, line, " ".join(t), label="move the art") is not None:
            self.select(line)

    def add_art(self, t):
        """SPEC.md 142.58.65: a .bba chosen (copied into the courses folder when it is not there), centred on the
        target's first cell at its height, then selected - nudged from there"""
        from tkinter import filedialog, messagebox
        import shutil
        path = filedialog.askopenfilename(title="Art picture (.bba)", initialdir=B.COURSE_DIR,
                                          filetypes=[("Bonanza art", "*.bba"), ("all", "*")])
        if not path:
            return
        name = os.path.basename(path)
        dst = os.path.join(B.COURSE_DIR, name)
        if os.path.abspath(os.path.dirname(path)) != os.path.abspath(B.COURSE_DIR):
            if os.path.exists(dst) and not messagebox.askyesno(TITLE, "%s is in the courses folder already. "
                                                               "Replace it with this one?" % name):
                return
            shutil.copyfile(path, dst)
        got = self._art_pixels(name)
        if not got:
            self._error("%s does not read as art: one line a pixel row, every row the same length, '.' and 0 - 3 "
                        "(SPEC.md 142.23.2)" % name)
            return
        _pix, w, h = got
        meta = (self.pic or {}).get("meta") or {}
        cx, cy = t[0], t[1]
        inside, around = self._heights((cx, cy, cx, cy))
        hgt = inside if inside is not None else around if around is not None else 0
        x = 16 * (cx - cy) + 16 - w // 2            # (SPEC.md 142.58.89: a WORLD position - the projection's
        y = 8 * (cx + cy) + 8 - int(8 * hgt) - h // 2   # pixels, which no reach or alignment change moves; kept
        x = max(x, -meta.get("x0", 0))                  # on the picture's top-left as the legacy form was)
        y = max(y, -meta["y0"]) if "y0" in meta else y
        code = "art %s %d %d world" % (name, x, y)
        n = self._edit(self.doc.insert, code, label="add art")
        if n:
            self.select(n)
            self._msg("Added %s at world position %d, %d. Drag it in the Iso view; the Nudge buttons and its X "
                      "and Y move it." % (name, x, y))

    def _crack_float(self, cell):
        """SPEC.md 142.58.61: the `float` statements whose cells take in CELL -> [(line, tile only)]"""
        a = self.doc.analysis()
        src = a["src"]
        out = []
        for f in (src.floats if src is not None else ()):
            if tuple(cell) in {tuple(c) for c in f[0]}:
                st = self.doc.statement(f[1])
                out.append((f[1], st.toks[1:2] == ["tile"]))
        return out

    def _crack_rows(self, st, body, row):
        """SPEC.md 142.58.61: a crack FALLS AWAY with its column when its cell floats (142.25.18.1) - a tick
        that writes or takes out a one-tile `float` under it"""
        tk, ttk = self.tk, self.ttk
        try:
            cell = (int(st.toks[2]), int(st.toks[3]))
        except (ValueError, IndexError):
            return row
        fl = self._crack_float(cell)
        v = tk.BooleanVar(value=bool(fl))
        wide = bool(fl) and not any(t for _l, t in fl)
        cb = ttk.Checkbutton(body, text="Falls away with its column", variable=v,
                             command=lambda: self.set_crack_falls(cell, v.get()))
        cb.grid(row=row, column=0, columnspan=2, sticky="w")
        if wide:
            cb.state(["disabled"])
        row += 1
        ttk.Label(body, text=("Its floor hangs (the floor's Hangs down), so it falls away; set that floor "
                              "to the ground to keep the column." if wide else
                              "When it breaks, the tile and the column under it vanish and the void shows. Only "
                              "on a cell whose front edge (down the screen) is over the void."),
                  foreground="#666", wraplength=300, justify="left").grid(row=row, column=0, columnspan=2,
                                                                          sticky="w")
        return row + 1

    def set_crack_falls(self, cell, on):
        """SPEC.md 142.58.61: a one-tile `float` under a crack written (ON) or taken out"""
        x, y = cell
        sel = self.sel

        def go():
            with self.doc.group("crack falls away" if on else "crack keeps its column"):
                if on:
                    self.doc.replace_area(None, ground=["float tile %d %d" % (x, y)])
                else:
                    for ln, tile in sorted(self._crack_float(cell), reverse=True):
                        if tile:
                            self.doc.remove(ln)
            return True
        r = self._edit(go)
        if r:
            ln = next((s_.line for s_ in self.doc.statements() if s_.kind == "prop" and s_.toks[1:4] ==
                       ["crack", str(x), str(y)]), sel)
            self.select(ln)
        else:
            self._fill_inspector()

    def _option_rows(self, st, body, row):
        """SPEC.md 142.58.37: a control for every clause the statement may take (tools/bbedopts.py's table),
        written or not - setting one writes its clause, clearing it (blank, unticked, the "none" choice) takes it
        out; a choice offers only its legal values"""
        tk, ttk = self.tk, self.ttk
        t, ln = list(st.toks), st.line
        for o in OPT.options_for(t):
            cur, k = OPT.value(t, o), o["t"]
            if k == "flag":
                v = tk.BooleanVar(value=bool(cur))
                ttk.Checkbutton(body, text=o["label"], variable=v,
                                command=lambda o=o, v=v: self.set_option(ln, o, v.get())).grid(
                    row=row, column=0, columnspan=2, sticky="w")
                row += 1
                continue
            ttk.Label(body, text=o["label"]).grid(row=row, column=0, sticky="nw")
            fr = ttk.Frame(body)
            fr.grid(row=row, column=1, sticky="w")
            row += 1
            if k == "piece":                                # SPEC.md 142.58.53: whole, a half or a quarter
                v = tk.StringVar(value=cur or "")
                ttk.Radiobutton(fr, text="Whole cell", value="", variable=v,
                                command=lambda o=o, v=v: self.set_option(ln, o, v.get())).grid(
                    row=0, column=0, columnspan=3, sticky="w")
                for r0, (lab, name) in ((1, ("Half", "Half tile")), (2, ("Quarter", "Quarter tile"))):
                    ttk.Label(fr, text=lab, foreground="#555").grid(row=r0, column=0, sticky="nw", padx=(0, 4),
                                                                   pady=2)
                    gf = ttk.Frame(fr)
                    gf.grid(row=r0, column=1, sticky="w", pady=2)
                    for val, text, r_, c_ in DIAG_CHOICES[name]:
                        ttk.Radiobutton(gf, text=text, value=val, variable=v,
                                        command=lambda o=o, v=v: self.set_option(ln, o, v.get())).grid(
                            row=r_, column=c_, sticky="w")
                fr._v = v
                ttk.Label(body, text=PIECE_HINT_ONE if self._one_cell(st) else PIECE_HINT, foreground="#666",
                          wraplength=260, justify="left").grid(row=row, column=1, sticky="w")
                row += 1
                continue
            if k in ("choice", "bare", "mode"):
                dflt = None
                if k == "mode":
                    pairs = [(m[0], m[1]) for m in o["modes"]]
                else:
                    dflt = o["blank"] if o["blank"] in o["vals"] else None    # (that value: the clause out)
                    pairs = ([] if o["req"] or dflt else [("", o["blank"] or "none")]) + [
                        ("" if x == dflt else x, x) for x in o["vals"]]
                v = tk.StringVar(value="" if cur == (dflt or "") else cur or "")
                if 7 * sum(len(lab) for _x, lab in pairs) + 25 * len(pairs) <= 250:
                    for x, lab in pairs:
                        ttk.Radiobutton(fr, text=lab, value=x, variable=v,
                                        command=lambda o=o, v=v: self.set_option(ln, o, v.get())).pack(side="left")
                else:
                    shown = {x: (("(%s)" % lab) if not x else lab) for x, lab in pairs}
                    back = {lab: x for x, lab in shown.items()}
                    cv = tk.StringVar(value=shown.get(cur or "", cur or ""))
                    cb = ttk.Combobox(fr, values=[shown[x] for x, _l in pairs], textvariable=cv, state="readonly",
                                      width=max(11, max(len(t_) for t_ in shown.values()) + 1))   # (none cut off)
                    cb.pack(side="left")
                    cb.bind("<<ComboboxSelected>>", lambda e, o=o, cv=cv, back=back: self.set_option(
                        ln, o, back.get(cv.get(), "")))
                    v = cv
            elif k == "sides":
                cur = cur or set()
                vs = {}
                for d in OPT.DIRS4:
                    vs[d] = tk.BooleanVar(value=d in cur)
                    ttk.Checkbutton(fr, text=d, variable=vs[d], command=lambda o=o, vs=vs: self.set_option(
                        ln, o, {d_ for d_, b in vs.items() if b.get()})).pack(side="left")
                v = vs
            elif k in ("pair", "triple"):                 # (a triple: a teleport's launch speed, 142.58.77)
                cs = (cur.split() + [""] * o["n"])[:o["n"]] if cur else [""] * o["n"]
                vv = tuple(tk.StringVar(value=x_) for x_ in cs)

                def setp(o=o, vv=vv):
                    xs = [q.get().strip() for q in vv]
                    if all(xs) or not any(xs):
                        self.set_option(ln, o, " ".join(xs) if xs[0] else "")
                for var in vv:
                    sp = ttk.Spinbox(fr, from_=o["lo"], to=o["hi"], increment=o["inc"], width=5, textvariable=var,
                                     command=setp)
                    sp.pack(side="left", padx=(0, 2))
                    sp.bind("<Return>", lambda e, f=setp: f())
                v = vv
            else:                                           # num, name
                v = tk.StringVar(value=cur or "")
                if k == "num":
                    w = ttk.Spinbox(fr, from_=o["lo"], to=o["hi"], increment=o["inc"], width=6, textvariable=v,
                                    command=lambda o=o, v=v: self.set_option(ln, o, v.get()))
                    if cur is None:                         # (an arrow starts it at its default, not at the bottom)
                        w.bind("<Button-1>", lambda e, v=v, o=o: self._spin_default(e, v, o), add="+")
                else:
                    w = ttk.Entry(fr, width=12, textvariable=v)
                w.pack(side="left")
                w.bind("<Return>", lambda e, o=o, v=v: self.set_option(ln, o, v.get()))
                w.bind("<FocusOut>", lambda e, o=o, v=v, c=cur: v.get().strip() != (c or "") and self.set_option(
                    ln, o, v.get()))
            fr._v = v                                       # (kept alive with its frame)
            if o["hint"] and k in ("num", "name"):          # (beside a narrow control; under a wide one)
                ttk.Label(fr, text=o["hint"], foreground="#666", wraplength=150, justify="left").pack(
                    side="left", padx=4)
            elif o["hint"]:
                ttk.Label(body, text=o["hint"], foreground="#666", wraplength=260, justify="left").grid(
                    row=row, column=1, sticky="w")
                row += 1
        return row

    def _one_cell(self, st):
        sh = self._shape(st)
        return bool(sh) and sh[2][2] - sh[2][0] == 1 and sh[2][3] - sh[2][1] == 1

    def _spin_default(self, e, v, o):
        """an arrow of an empty spinbox steps from the clause's default (the arrow's own step then lands on it),
        not from the bottom of its range"""
        if v.get().strip() or o["d"] is None or e.x < e.widget.winfo_width() - 18:
            return
        d = float(o["d"]) + (-o["inc"] if e.y < e.widget.winfo_height() // 2 else o["inc"])
        v.set("%g" % d)

    def set_option(self, line, o, val):
        """one of _option_rows' controls (for the statement on LINE) changed: that statement with the clause
        set, added or taken out"""
        if not self.sel or self.sel != line:
            return
        st = self.doc.statement(self.sel)
        if OPT.key_of(st.toks) not in OPT.OPTIONS or o not in OPT.OPTIONS[OPT.key_of(st.toks)]:
            return
        if o["t"] == "name" and val and o["pattern"]:
            import re
            if not re.match(o["pattern"], val.strip()):
                self._msg("%s: %s" % (o["label"], o["hint"]))
                return
        if o["req"] and val in ("", None):
            return self._fill_inspector()
        t = OPT.apply(st.toks, o, val)
        if t != list(st.toks):
            self._edit(self.doc.set_tokens, self.sel, t, label=o["label"].lower())

    def _seesaw_rows(self, st, body, row):
        """SPEC.md 142.42.2: a plate is 2, 4 or 6 cells along its axis and 1 or 2 across - its size picked from
        those, never stepped a cell at a time into one the compiler refuses"""
        t = st.toks
        try:
            x0, y0, x1, y1 = (int(v) for v in t[1:5])
            ax = t[t.index("along") + 1]
        except (ValueError, IndexError):
            return row
        L, W = (x1 - x0, y1 - y0) if ax == "x" else (y1 - y0, x1 - x0)
        tk, ttk = self.tk, self.ttk

        def size(L_, W_, ax_):
            t_ = list(t)
            t_[3:5] = [str(x0 + (L_ if ax_ == "x" else W_)), str(y0 + (W_ if ax_ == "x" else L_))]
            t_[t_.index("along") + 1] = ax_
            self._edit(self.doc.set_statement, self.sel, E.join_tokens(t_), label="seesaw size")
            self._fill_inspector()
            self._redraw()
        for label, cur, vals, mk in (("Length along", L, (2, 4, 6), lambda v: size(v, W, ax)),
                                     ("Width across", W, (1, 2), lambda v: size(L, v, ax)),
                                     ("Tilts along", ax, ("x", "y"), lambda v: size(L, W, v))):
            ttk.Label(body, text=label).grid(row=row, column=0, sticky="w")
            fr = ttk.Frame(body)
            fr.grid(row=row, column=1, sticky="w")
            v = tk.StringVar(value=str(cur))
            for c_ in vals:
                ttk.Radiobutton(fr, text=str(c_), value=str(c_), variable=v,
                                command=lambda v=v, mk=mk, c_=c_: mk(c_)).pack(side="left")
            fr._v = v                       # (kept alive with its frame)
            row += 1
        ttk.Label(body, text="A see-saw is 2, 4 or 6 cells long (its pivot on a cell edge) and 1 or 2 wide.",
                  foreground="#666", wraplength=280).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1
        # SPEC.md 142.42.11: tipped by the ball's WEIGHT, or TIMED (`period P [flat F] [seed S]`)
        timed = "period" in t

        def mode(m):
            t_ = list(t)
            if m == "timer" and "period" not in t_:
                t_ += ["period", "64"]
            elif m == "weight" and "period" in t_:
                i = t_.index("period")
                j = i + 2
                while j + 1 < len(t_) and t_[j] in ("flat", "seed"):
                    j += 2
                del t_[i:j]
            self._edit(self.doc.set_statement, self.sel, E.join_tokens(t_), label="seesaw mode")
            self._fill_inspector()
            self._redraw()
        ttk.Label(body, text="Tipped by").grid(row=row, column=0, sticky="w")
        fr = ttk.Frame(body)
        fr.grid(row=row, column=1, sticky="w")
        mv = tk.StringVar(value="timer" if timed else "weight")
        for txt, m in (("the ball's weight", "weight"), ("a timer", "timer")):
            ttk.Radiobutton(fr, text=txt, value=m, variable=mv, command=lambda m=m: mode(m)).pack(side="left")
        fr._v = mv
        row += 1
        if timed:
            i = t.index("period") + 1
            pv = tk.StringVar(value=t[i] if i < len(t) else "64")
            ttk.Label(body, text="Swings every").grid(row=row, column=0, sticky="w")
            fr = ttk.Frame(body)
            fr.grid(row=row, column=1, sticky="w")
            cb = ttk.Combobox(fr, values=("32", "64", "128", "256"), textvariable=pv, width=5, state="readonly")
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda e, i=i, v=pv: self._set_word(i, v.get()))
            ttk.Label(fr, text="steps, there and back").pack(side="left", padx=4)
            fr._v = pv
            row += 1
            for word, label, dflt, hint in (("flat", "Level for", "4", "steps a swing (blank 4)"),
                                            ("seed", "Starts at", "0", "step (staggers two)")):
                v = tk.StringVar(value=t[t.index(word) + 1] if word in t and t.index(word) + 1 < len(t) else "")
                ttk.Label(body, text=label).grid(row=row, column=0, sticky="w")
                fr = ttk.Frame(body)
                fr.grid(row=row, column=1, sticky="w")
                sp = ttk.Spinbox(fr, from_=0, to=255, width=5, textvariable=v)
                sp.pack(side="left")
                ttk.Label(fr, text=hint, foreground="#666").pack(side="left", padx=4)

                def setw(word=word, v=v):
                    t_ = list(self.doc.statement(self.sel).toks)
                    val = v.get().strip()
                    if word in t_:
                        k = t_.index(word)
                        if val:
                            t_[k + 1] = val
                        else:
                            del t_[k:k + 2]
                    elif val:
                        k = t_.index("period") + 2
                        if word == "seed" and "flat" in t_:
                            k = t_.index("flat") + 2
                        t_[k:k] = [word, val]
                    self._edit(self.doc.set_statement, self.sel, E.join_tokens(t_), label="seesaw " + word)
                    self._fill_inspector()
                    self._redraw()
                sp.configure(command=setw)
                sp.bind("<Return>", lambda e, f=setw: f())
                fr._v = v
                row += 1
        return row

    def _cut_host(self, area):
        """the line of the ONE floor, wall or goal laid by tile or rect whose shape holds every cell of AREA (cells
        inclusive) and that is the ground there, or None (SPEC.md 142.58.97)"""
        if not area:
            return None
        x0, y0, x1, y1 = area
        cells = self.doc.analysis()["cells"]
        lines = {cells.get((x, y), {}).get("line") for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        if len(lines) != 1 or None in lines:
            return None
        ln = lines.pop()
        st = self.doc.statement(ln)
        sh = self._shape(st) if st.kind in ("floor", "wall", "goal") else None
        if not sh or sh[0] != 1 or "ramp" not in st.toks and "flat" not in st.toks:
            return None
        return ln if sh[2][0] <= x0 and sh[2][1] <= y0 and x1 < sh[2][2] and y1 < sh[2][3] else None

    def cut_out(self, line, area, h):
        """SPEC.md 142.58.97: the cells AREA (inclusive) of line LINE's floor, wall or goal laid at height H, the
        rest of it kept round them - one checked edit, the new piece selected. Its rails keep their cells: a rail's
        height is over the floor under it (raised_toks), so the part on the piece rises with it"""
        try:
            h = float(str(h).strip())
        except ValueError:
            self._msg("Cut out: the height %r is not a number" % h)
            return
        x0, y0, x1, y1 = area
        n_ = self._edit(self.doc.cut_out, line, (x0, y0, x1 + 1, y1 + 1), h, label="cut out a piece")
        if n_:
            self.area = None
            self.select(n_)
            self._msg("Cut out (%d, %d) to (%d, %d) at height %g; the rest kept its height. Ctrl+Z takes it back"
                      % (x0, y0, x1, y1, h))

    def _cut_rows(self, st, body, row):
        """SPEC.md 142.58.97: a floor's, wall's or goal's Cut out row - the cells (inclusive; the dragged area when it
        lies inside, else the middle cell) and the height they are laid at"""
        sh = self._shape(st)
        if not sh or sh[0] != 1 or "flat" not in st.toks and "ramp" not in st.toks:
            return row
        ttk, tk = self.ttk, self.tk
        X0, Y0, X1, Y1 = sh[2]
        ar = self.area
        if not (ar and X0 <= ar[0] <= ar[2] < X1 and Y0 <= ar[1] <= ar[3] < Y1):
            ar = ((X0 + X1 - 1) // 2, (Y0 + Y1 - 1) // 2) * 2
        ttk.Label(body, text="Cut out").grid(row=row, column=0, sticky="w")
        fr = ttk.Frame(body)
        fr.grid(row=row, column=1, sticky="w")
        vs = []
        for lab, v0 in (("x", ar[0]), ("y", ar[1]), ("to x", ar[2]), ("y", ar[3])):
            v = tk.StringVar(value=str(v0))
            ttk.Label(fr, text=lab).pack(side="left")
            ttk.Spinbox(fr, from_=-999, to=999, width=4, textvariable=v).pack(side="left", padx=(1, 4))
            vs.append(v)
        row += 1
        fr = ttk.Frame(body)
        fr.grid(row=row, column=1, sticky="w")
        hv = tk.StringVar(value=_cut_height(st.toks))
        ttk.Label(fr, text="at height").pack(side="left")
        ttk.Spinbox(fr, from_=-99, to=999, increment=0.5, width=5, textvariable=hv).pack(side="left", padx=(1, 4))

        def go(l_=st.line):
            try:
                area = tuple(int(v.get()) for v in vs)
            except ValueError:
                self._msg("Cut out: the cells must be whole numbers")
                return
            self.cut_out(l_, area, hv.get())
        ttk.Button(fr, text="Cut out", command=go).pack(side="left")
        return row + 1

    def move_sel(self, dx, dy):
        """move the selection. GROUND (a floor, wall, goal or hole laid by tile or rect) moves as one layer:
        its old cells are left empty, it cuts its way into the cells it lands on, a flat GOAL takes the height
        of the floor it lands on (a floor keeps its own, so a raised piece stays raised and rejoins only floor
        of its own height: SPEC.md 142.58.97), its own surface and hang go with it, and the floor round it is
        rejoined (SPEC.md 142.58.14)"""
        st = self.doc.statement(self.sel)
        sh = self._shape(st) if st.kind in ("floor", "wall", "goal", "hole") else None
        if not sh:
            lines = [self.sel] + self._companions(self.sel)
            self._edit(self.doc.move_many, lines, dx, dy, label="move")
            return
        x0, y0, x1, y1 = sh[2]
        dest = (x0 + dx, y0 + dy, x1 - 1 + dx, y1 - 1 + dy)
        a = self.doc.analysis()
        under = [d["hmax"] for (x, y), d in a["cells"].items() if dest[0] <= x <= dest[2] and dest[1] <= y <= dest[3]
                 and d["line"] != self.sel and d["kind"] in ("floor", "goal", "field")]
        toks = self.doc.moved_code(self.sel, dx, dy).split()
        if under and st.kind == "goal" and "flat" in toks:
            h = max(under)
            toks[toks.index("flat") + 1] = ("%d" % h) if h == int(h) else ("%g" % h)
        code = E.join_tokens(toks)
        own = self._companions(self.sel)
        if st.kind != "hole":           # (SPEC.md 142.58.38: its other paint and hang inside it go along too)
            own += [ln for ln in self.doc.paint_in(sh[2], skip=[self.sel] + own)]
        comp = [(ln, self.doc.moved_code(ln, dx, dy)) for ln in sorted(own)]
        whole, split = self.doc.riders(sh[2], skip=[self.sel] + [c for c, _ in comp]) \
            if st.kind != "hole" else ([], [])
        # (what stands on it rides along: its rails, route points, the start, flags, props, pads, clocks -
        # SPEC.md 142.58.22, 142.58.34; a rail reaching past it is split, its part on the ground going along)

        old_code = {ln0: self.doc.statement(ln0).code for ln0, _i, _o in split}

        def mv():
            with self.doc.group("move %s" % st.kind):
                for ln in sorted([self.sel] + [c for c, _ in comp], reverse=True):
                    self.doc.remove(ln)
                self.doc.replace_area(dest, ground=[code], surfaces=True)   # (the paint of the cells it lands on
                for _ln, cc in comp:                                      # was theirs: cut - its own goes with it,
                    self.doc.replace_area(None, ground=[cc])              # in file order: a later paint wins)
                self.doc.tidy((min(x0, dest[0]), min(y0, dest[1]), max(x1 - 1, dest[2]), max(y1 - 1, dest[3])))
                done = set()
                for _ln, wc in whole:               # (found again by their text: the lines above moved)
                    w = next((s_ for s_ in self.doc.statements() if s_.code == wc and s_.line not in done), None)
                    if w:
                        done.add(w.line)
                        self.doc.set_statement(w.line, self.doc.moved_code(w.line, dx, dy))
                for ln0, inside, outs in split:
                    w = next((s_ for s_ in self.doc.statements() if s_.line not in done and s_.kind == "guard"
                              and s_.code == old_code[ln0]), None)
                    if w:
                        done.add(w.line)
                        self.doc.set_statement(w.line, inside)
                        self.doc.set_statement(w.line, self.doc.moved_code(w.line, dx, dy))
                        for o in reversed(outs):
                            self.doc.insert(o, after=w.line)
            return True
        if self._edit(mv):
            ln = next((s_.line for s_ in self.doc.statements() if s_.code == code), None)
            self.area = dest
            self.select(ln)
            rode = sorted({wc.split()[0] for _l, wc in whole} | ({"guard"} if split else set()))
            names = {"way": "its route points", "start": "the start", "checkpoint": "its flags",
                     "guard": "its guard rails", "prop": "its props", "pad": "its pads", "clock": "its clocks",
                     "tube": "its tubes", "cup": "the cup"}
            self._msg("Moved%s%s" % ((", with " + ", ".join(names.get(k, "its " + k) for k in rode)) if rode else "",
                                    ("; it took the height of the floor it landed on (%g)" % max(under))
                                    if under and st.kind == "goal" and "flat" in toks else ""))

    def _set_word(self, i, value):
        if not self.sel:
            return
        st = self.doc.statement(self.sel)
        comp = self._companions(self.sel)
        if comp and self._shape(st) and i < self._shape(st)[0] + len(self._shape(st)[1]):
            # a corner of a floor with its own surface: the surface's shape follows, in the same edit
            t = list(st.toks)
            t[i] = value.strip()
            sh0 = self._shape(st)
            new_shape = t[sh0[0]:sh0[0] + len(sh0[1])]
            sf = self.doc.statement(comp[0])
            codes = {comp[0]: E.join_tokens(sf.toks[:2] + new_shape)}
            if "ramp" in t:
                j = t.index("ramp")
                ax = t[j + 1]
                sh = self._shape(E.Statement(0, " ".join(t)))
                if sh and ax in ("x", "y"):
                    x0, y0, x1, y1 = sh[2]
                    on = int(t[j + 3]) - int(t[j + 2])
                    nn = (y1 - y0) if ax == "y" else (x1 - x0)
                    rate = (float(t[j + 5]) - float(t[j + 4])) / on if on else 0
                    t[j + 2:j + 4] = [str(y0), str(y1)] if ax == "y" else [str(x0), str(x1)]
                    e = float(t[j + 4]) + rate * nn
                    t[j + 5] = ("%d" % e) if e == int(e) else ("%g" % e)
            codes[self.sel] = E.join_tokens(t)
            self._edit(self.doc.set_many, codes, label="the corners")
            return
        if "ramp" in st.toks and self._shape(st) and i < st.toks.index("ramp"):
            # a corner of a ramped floor: the ramp's span follows it, in the same edit
            t = list(st.toks)
            t[i] = value.strip()
            j = t.index("ramp")
            ax, h0, h1 = t[j + 1], t[j + 4], t[j + 5]
            sh = self._shape(E.Statement(0, " ".join(t)))
            if sh and ax in ("x", "y"):
                x0, y0, x1, y1 = sh[2]
                on = int(t[j + 3]) - int(t[j + 2])
                nn = (y1 - y0) if ax == "y" else (x1 - x0)
                t[j + 2:j + 4] = [str(y0), str(y1)] if ax == "y" else [str(x0), str(x1)]
                if on and nn:                   # the same steepness over the new length
                    rate = (float(h1) - float(h0)) / on
                    e = float(h0) + rate * nn
                    t[j + 5] = ("%d" % e) if e == int(e) else ("%g" % e)
            self._edit(self.doc.set_tokens, self.sel, t, label="the corners")
            return
        self._edit(self.doc.set_word, self.sel, i, value.strip())

    # -- the course tab and the source --------------------------------------------
    def _fill_course(self):
        if self.cv_dirty:               # SPEC.md 142.58.55: what was typed is never thrown away by a refill
            self._cv_mark()
            return
        self.cv_filling = True
        try:
            self._fill_course_now()
        finally:
            self.cv_filling = False
        self._cv_mark()

    def _fill_course_now(self):
        sts = {s.kind: s for s in self.doc.statements()}

        def tok(kind, i, d=""):
            s = sts.get(kind)
            return s.toks[i] if s and len(s.toks) > i else d
        self.cv_name.set(tok("course", 1))
        self.cv_title.set(tok("course", 2).strip('"'))
        self.cv_width.set(tok("width", 1, "64"))
        self.cv_ball.set(tok("ball", 1, "rubber"))
        self.cv_music.set(tok("music", 1, "(default)"))
        pal, gr = palette_fields(sts.get("palette"))  # SPEC.md 142.58.96
        self.cv_pal.set(pal)
        self.cv_ground.set(gr)
        self.cv_gstyle.set(tok("gatestyle", 1, "(default)"))
        self.cv_target.set(tok("target", 1, "(none)"))
        self.cv_limit.set(tok("limit", 1))
        self.cv_gold.set(tok("medals", 1))
        self.cv_silver.set(tok("medals", 2))
        self.cv_cstrict.set("strict" in sts)
        self.cv_mbanded.set("masks" in sts)
        self.cv_lock.set("lock" in sts)
        st = sts.get("stop")
        for e in B.STOP_EDGES:
            self.cv_stops[e].set(bool(st) and e in st.toks[1:])
        ov = st.toks.index("over") if st and "over" in st.toks else None    # SPEC.md 142.45.6
        self.cv_over.set(ov is not None)
        self.cv_overc.set(" ".join(st.toks[ov + 1:]) if ov is not None else "")
        btn = getattr(self, "cv_artw", None)        # SPEC.md 142.58.89: only while there is legacy art to convert
        if btn is not None:
            btn.grid() if self._legacy_arts() else btn.grid_remove()

    def _fill_source(self):
        t, g = self.src_t, self.src_g
        if self.src_dirty:          # (an unapplied working copy is never thrown away under the author's hands)
            self.src_l.config(text="Edited - not applied; the course has changed since (Revert shows it)")
            return
        self.src_filling = True
        top = t.yview()[0]
        t.delete("1.0", "end")
        g.configure(state="normal")
        g.delete("1.0", "end")
        t.insert("end", "\n".join(self.doc.lines))
        g.insert("end", "\n".join("%5d" % i for i in range(1, len(self.doc.lines) + 1)))
        for i, ln in enumerate(self.doc.lines, 1):
            if ln.lstrip().startswith("#"):
                t.tag_add("cmt", "%d.0" % i, "%d.end" % i)
        a = self.doc.analysis()
        for w in (t, g):
            if a["error_line"]:
                w.tag_add("err_line", "%d.0" % a["error_line"], "%d.end" % a["error_line"])
            if self.sel:
                w.tag_add("sel_line", "%d.0" % self.sel, "%d.end" % self.sel)
        t.edit_reset()
        t.edit_modified(False)
        g.configure(state="disabled")
        if self.sel:
            t.see("%d.0" % self.sel)
        else:
            t.yview_moveto(top)
        self.src_filling = False

    def _src_pick(self, e):
        line = int(e.widget.index("@%d,%d" % (e.x, e.y)).split(".")[0])
        if 1 <= line <= len(self.doc.lines) and self.doc.lines[line - 1].strip() \
                and not self.doc.lines[line - 1].lstrip().startswith("#"):
            self.src_apply()
            self.select(line)
            self.nb.select(0)
        return "break"

    def _tab_changed(self):
        cur = self.nb.index("current")
        if getattr(self, "src_tab_was", None) == self._src_tab() and cur != self._src_tab():
            self.src_apply()            # (leaving the Source tab applies its working copy, SPEC.md 142.58.38)
        self.src_tab_was = cur
        if getattr(self, "map", None) and self.map.shown():
            self.map.refresh()
        if getattr(self, "kittab", None) and self.kittab.shown():
            self.kittab.refresh()

    def _src_tab(self):
        return self.nb.index(self.src_t.master.master)

    # -- problems -----------------------------------------------------------------
    def _problems(self):
        """[(tag, text, line, cell)]: the analysis's error, the last check's errors and warnings, and the
        picture's visibility marks below their share"""
        out = []
        self.wkind = {}                             # SPEC.md 142.58.84: a warning row's text -> (its kind, its cell)
        a = self.doc.analysis()
        if a["error"]:
            out.append(("err", a["error"], a["error_line"], None))
        shown = set()
        pe = self.pic_err                           # SPEC.md 142.58.71: a refused PICTURE is an error here too -
        if pe and pe[1] and pe[0] == self.doc.text() and pe[1] != a["error"]:   # the full check does not cut
            out.append(("err", pe[1], E._line_of(pe[1]), None))                # the picture's lanes, so only the
        if self.check and self.check.get("text") == self.doc.text():            # picture's job sees some refusals
            r = self.check["result"]
            if not r.get("ok") and r.get("error") and r.get("error") != a["error"] \
                    and not (pe and pe[1] == r.get("error")):
                out.append(("err", r["error"], E._line_of(r["error"]), None))
            if r.get("ok") and r.get("route") == "pending":     # SPEC.md 142.58.92: what the route will add
                out.append(("acc", "route: computing... - the time limit, the medals and the route's warnings come "
                            "when the autopilot's route is found (SPEC.md 142.58.92)", None, None))
            for w in r.get("warnings", []):         # (a NOTE - a stale noocclude, 142.53.1 - is listed as one)
                shown.add(_wkey(w["msg"]))
                if not w["accepted"] and not w.get("note"):
                    self.wkind[w["msg"]] = (w.get("kind"), tuple(w["cell"]) if w.get("cell") else None, w.get("line"))
                out.append(("acc" if w["accepted"] or w.get("note") else "warn",
                            ("accepted: " if w["accepted"] else "") + w["msg"],
                            w["line"], tuple(w["cell"]) if w.get("cell") else None))
        for w in a.get("warnings", []):         # SPEC.md 142.58.62: the cheap check's, at once (a sunk wall, a
            if _wkey(w["msg"]) not in shown:    # rail with nothing to rail) - the full check's own once it reports
                shown.add(_wkey(w["msg"]))
                if not w["accepted"] and not w.get("note"):
                    self.wkind[w["msg"]] = (w.get("kind"), tuple(w["cell"]) if w.get("cell") else None, w.get("line"))
                out.append(("acc" if w["accepted"] or w.get("note") else "warn",
                            ("accepted: " if w["accepted"] else "") + w["msg"],
                            w["line"], tuple(w["cell"]) if w.get("cell") else None))
        if self.pic and self.pic.get("text") == self.doc.text():
            for m in self.pic["meta"]["marks"]:
                if m["below"] or m["pct"] < 100:
                    cov = ", ".join("(%d, %d)" % (c[0], c[1]) for c in m["cover"][:3])
                    tag = "warn" if m["below"] and not m.get("accepted") else "acc"   # (`accept mark`, 142.58.5)
                    t_ = "%s at (%d, %d) is %d%% visible (needs %d%%)%s" % (
                        m["what"], m["cell"][0], m["cell"][1], m["pct"], m["need"], "; in front: " + cov if cov else "")
                    if m["below"] and not m.get("accepted"):
                        self.wkind[t_] = ("mark", tuple(m["cell"]), m.get("line"))
                    out.append((tag, ("accepted: " if m["below"] and m.get("accepted") else "") + t_, m["line"],
                                tuple(m["cell"])))
        return out

    def _fill_problems(self):
        self.probs.delete(*self.probs.get_children())
        self.prob_rows = {}
        probs = self._problems()
        nerr = sum(1 for p in probs if p[0] == "err")
        nwarn = sum(1 for p in probs if p[0] == "warn")
        for tag, text, line, cell in probs:
            raw = text
            if tag == "err":
                ex = explain(text)
                text = ex.split("\n")[0] if ex != text else text
            iid = self.probs.insert("", "end", text=("ERROR   " if tag == "err" else "warning  " if tag == "warn"
                                                     else "note     ") + text, tags=(tag,))
            self.prob_rows[iid] = (line, cell, raw)
        if not probs:
            self.probs.insert("", "end", text="No problems found" + ("" if self.check else
                                                                     " yet (the full check runs after you stop "
                                                                     "editing)"), tags=("ok",))
        self._keep_fix(self.probs, self.prob_rows)
        self.badge_err.config(text="%d error%s" % (nerr, "" if nerr == 1 else "s") if nerr else "")
        self.badge_warn.config(text="%d warning%s" % (nwarn, "" if nwarn == 1 else "s") if nwarn else "")
        self._fill_checks(probs)

    def _fill_checks(self, probs):
        t = self.checks
        t.delete(*t.get_children())
        self.check_rows = {}
        if self.check_job and self.check_job.running:
            self.check_l.config(text="Checking...")
        elif self.check and self.check.get("text") == self.doc.text():
            r = self.check["result"]
            self.check_l.config(text="%s - full check took %s s%s%s" % (
                "Builds" if r.get("ok") else "REFUSED", r.get("secs", "?"),
                " (strict)" if self.check.get("strict") else "",
                "; route: computing..." if r.get("route") == "pending" else ""))
        else:
            self.check_l.config(text="Not checked since the last edit.")
        for tag, text, line, cell in probs:
            iid = t.insert("", "end", text=text, tags=(tag,))
            self.check_rows[iid] = (line, cell, text)
        if not probs and self.check and self.check.get("text") == self.doc.text():
            t.insert("", "end", text="Everything passes.", tags=("ok",))
        self._keep_fix(t, self.check_rows)
        self._fill_stats()

    def _fill_stats(self):
        """SPEC.md 142.58.51: the Course stats box - the last full check's stats while the text is the one it
        checked: each figure against its bound (near one at 90%: amber and a warning sign; over the size
        budget: red), then each option the course uses to go past a usual bound, named with its section"""
        t = getattr(self, "stats", None)
        if t is None:
            return
        t.config(state="normal")
        t.delete("1.0", "end")
        cur = self.check and self.check.get("text") == self.doc.text()
        st = (self.check["result"].get("stats") if cur else None) or None
        if not st:
            t.insert("end", "Checking..." if self.check_job and self.check_job.running else
                     "Known once the full check has built the course." if not cur else
                     "The course did not build: no stats.", ("label",))
            t.config(state="disabled")
            return
        t.insert("end", "Past the usual bounds" + ("" if st["above"] else ": none (one part, up to 1,024 px "
                                                   "and 1,024 blocks, 256 masks)") + "\n", ("head",))
        for a in st["above"]:
            t.insert("end", a["name"] + "\t", ("row", "above"), "%s (SPEC.md %s)\n" % (a["detail"], a["spec"]),
                     ("row",))
        t.insert("end", "Against the bounds\n", ("head",))
        for r in st["rows"]:
            mark = {"near": "\u26a0 ", "over": "\u26a0 over: "}.get(r["state"], "")
            t.insert("end", r["label"] + "\t", ("row", "label"), mark + r["text"] + "\n",
                     ("row", r["state"]) if r["state"] != "ok" else ("row",))
        t.delete("end-2c", "end-1c")              # (no blank line under the last)
        t.config(state="disabled")

    def _keep_fix(self, tree, rows):
        """SPEC.md 142.58.59: after a refill the bar under the problems list still describes a SELECTED row or
        it goes - the same problem picked again where it is still listed (quietly: no jump), else hidden"""
        src, raw = getattr(self, "fix_src", (None, None))
        if src is not tree:
            return
        for iid, (_line, _cell, r) in rows.items():
            if r == raw:
                self.fix_quiet = iid
                tree.selection_set(iid)
                return
        self._hide_fix()

    def _hide_fix(self):
        self.fixbar.pack_forget()
        self.fix_all_b.pack_forget()
        if hasattr(self, "acc_b"):
            self.acc_b.pack_forget()
            self.acc_all_b.pack_forget()
        self.fix = None
        self.fix_src = (None, None)

    def _picked(self, tree, rows):
        """the row TREE has picked, or None - and with none picked, the bar goes if it was this tree's"""
        s = tree.selection()
        if s and s[0] == getattr(self, "fix_quiet", None):
            self.fix_quiet = None               # (_keep_fix's own re-pick: not a click)
            return None
        if not s or s[0] not in rows:
            if getattr(self, "fix_src", (None,))[0] is tree:
                self._hide_fix()
            return None
        return s[0]

    def _pick_problem(self):
        iid = self._picked(self.probs, self.prob_rows)
        if iid:
            s = [iid]
            line, cell, raw = self.prob_rows[s[0]]
            self.hl_noocc = self.noocc_warning(raw)     # SPEC.md 142.53.1: its cells, lit in both views
            self.hl_trap = self.trap_warning(raw)       # SPEC.md 142.58.66: NO TRAP's where, lit in both views
            if line:                            # SPEC.md 142.58.38: the part on the plan and in the inspector
                self.nb.select(0)
                self.hilite = cell
                self.select(line, scroll=True)
            self._show_fix(raw, line, self.probs)

    def _pick_check(self):
        iid = self._picked(self.checks, self.check_rows)
        if iid:
            s = [iid]
            line, cell, raw = self.check_rows[s[0]]
            self.hl_noocc = self.noocc_warning(raw)     # SPEC.md 142.53.1: its cells, lit in both views
            self.hl_trap = self.trap_warning(raw)       # SPEC.md 142.58.66: NO TRAP's where, lit in both views
            if line:
                self.nb.select(0)
                self.hilite = cell
                self.select(line, scroll=True)
            self._show_fix(raw, line, self.checks)

    def _show_fix(self, err, line, src=None):
        """SPEC.md 142.58.38: under the problems list, a picked ERROR's explanation in full and - where FIXES knows
        the obvious way out - a button that takes it, as one checked edit"""
        fix = (fix_for(err, line, self.doc) or noocc_fix(self.noocc_warning(err))) if err else None
        if not err:
            self._hide_fix()
            return
        self.fix_src = (src, err)
        # SPEC.md 142.58.58: ANY picked row's whole text, wrapped - the list keeps one line a problem, and a long
        # one ran off the view with no way to read it (an explained error: its explanation in full, then the
        # tool's own words when they differ)
        ex = explain(err)
        self.fix_l.config(text=ex if ex == err else "%s\n(%s)" % (ex, " ".join(err.split())))
        self.fix = fix
        if fix:
            self.fix_b.config(text=fix[0])
            self.fix_b.pack(side="right", padx=6, before=self.fix_l)
        else:
            self.fix_b.pack_forget()
        w_ = self.noocc_warning(err) if err else None
        stale = self.stale_noocc() if w_ is not None and w_.get("kind") == "noocclude-stale" else {}
        if len(stale) > 1:
            n = sum(len(v) for v in stale.values())
            self.fix_all_b.config(text="Remove all %d stale nooccludes (%d cell%s)" % (
                len(stale), n, "" if n == 1 else "s"))
            self.fix_all_b.pack(side="bottom", anchor="e", padx=6, pady=(2, 0), before=self.fix_l)
        else:
            self.fix_all_b.pack_forget()
        kc = getattr(self, "wkind", {}).get(err)    # SPEC.md 142.58.84: an unaccepted warning: Accept, and all
        self.acc_w = kc[:2] if kc and kc[0] in B.VIS_KINDS else None      # of its kind when there are more
        self.acc_b.pack_forget()
        self.acc_all_b.pack_forget()
        if self.acc_w:
            self.acc_b.pack(side="right", padx=6, before=self.fix_l)
            same = self._unaccepted(self.acc_w[0])
            if len(same) > 1:
                self.acc_all_b.config(text="Accept all %d %s warnings" % (len(same), self.acc_w[0]))
                self.acc_all_b.pack(side="bottom", anchor="e", padx=6, pady=(2, 0), before=self.fix_l)
        self.fixbar.pack(side="top", fill="x", before=self.probs)

    def _unaccepted(self, kind):
        """SPEC.md 142.58.84: the unaccepted warnings of KIND in the problems list -> [their cells (None: none)]"""
        return [v[1] for v in getattr(self, "wkind", {}).values() if v[0] == kind]

    def do_accept(self, every):
        """SPEC.md 142.58.84: `accept <kind> <wx> <wy>` (or `accept <kind>` for a warning with no cell) for the
        picked warning - or EVERY unaccepted one of its kind - after the course's settings, ONE undo step"""
        kc = self.acc_w
        self._hide_fix()
        if not kc:
            return
        kind = kc[0]
        cells = self._unaccepted(kind) if every else [kc[1]]
        have = {s.code for s in self.doc.statements() if s.kind == "accept"}
        codes = []
        for c in ([None] if None in cells else sorted(set(cells))):
            code = "accept %s" % kind + ("" if c is None else " %d %d" % c)
            if code not in have and code not in codes:
                codes.append(code)
        if not codes:
            return

        def go():
            sts = self.doc.statements()
            anchor = [s.line for s in sts if s.kind in ("course", "width", "ball", "uses", "strict", "accept",
                                                        "masks")]
            with self.doc.group("accept"):
                at = anchor[-1] if anchor else 0
                for code in codes:
                    at = self.doc.insert(code, after=at, label="accept a warning") or at
            return True
        if self._edit(go) is not None:
            self._msg("Accepted: %s (one undo step)" % "; ".join(codes) if len(codes) < 4 else
                      "Accepted %d %s warnings (one undo step)" % (len(codes), kind))

    def stale_noocc(self):
        """SPEC.md 142.58.63: every stale noocclude note of the last check or picture of the text as it stands ->
        {its statement's line: the cells it names that do nothing}"""
        ws = []
        for got in (self.check, self.pic):
            if got and got.get("text") == self.doc.text():
                ws += (got.get("result") or got.get("meta") or {}).get("warnings") or []
        out = {}
        for w in ws:
            if w.get("kind") == "noocclude-stale" and w.get("cells") and w.get("stmt"):
                out.setdefault(int(w["stmt"]), set()).update(tuple(k) for k in w["cells"])
        return out

    def do_fix_all_stale(self):
        """SPEC.md 142.58.63: every stale noocclude's idle cells taken out, ONE undo step and one build - the last
        line first, so a statement split into several lines moves none still to come"""
        stale = self.stale_noocc()
        self._hide_fix()
        if not stale:
            return
        n = sum(len(v) for v in stale.values())

        def go():
            with self.doc.group("remove every stale noocclude"):
                for ln in sorted(stale, reverse=True):
                    self.doc.noocclude_without(ln, stale[ln])
            return True
        self.sel, self.sels = None, []
        self.hl_noocc = self.hl_trap = None
        if self._edit(go) is not None:
            self._msg("Removed %d stale noocclude cell%s from %d line%s (one undo step)" % (
                n, "" if n == 1 else "s", len(stale), "" if len(stale) == 1 else "s"))

    def _fit_fix(self):
        w = self.fixbar.winfo_width() - 30 - (self.fix_b.winfo_reqwidth() + 12 if self.fix_b.winfo_manager() else 0)
        if w > 100 and abs(int(self.fix_l.cget("wraplength")) - w) > 2:
            self.fix_l.config(wraplength=w)

    def do_fix(self):
        f = self.fix
        self._hide_fix()
        if not f:
            return
        label, fn = f
        self.sel, self.sels = None, []
        self.hl_noocc = self.hl_trap = None     # (SPEC.md 142.53.1: the cells it lit are fixed)
        if self._edit(fn, self.doc) is not None:
            self._msg("%s: done (one undo step)" % label)

    def _show_cell(self, cell):
        self.hilite = cell
        self._redraw()

    def noocc_warning(self, raw):
        """SPEC.md 142.53.1: the noocclude warning (or note) a problem row's text RAW is - its own, or a check's
        refusal of it under strict (then the picture job's, never strict, stands in: the same statement) - from
        the last check or picture of the text as it stands; None for any other row"""
        import re
        if not raw:
            return None
        raw = raw[len("accepted: "):] if raw.startswith("accepted: ") else raw
        m = re.search(r":(\d+): noocclude on line (\d+) ", raw)
        if not m:
            return None
        ws = []
        for got in (self.check, self.pic):
            if got and got.get("text") == self.doc.text():
                ws += (got.get("result") or got.get("meta") or {}).get("warnings") or []
        ws = [w for w in ws if w.get("kind") in ("noocclude", "noocclude-stale") and w.get("cells")]
        stale = " does nothing at " in raw
        return next((w for w in ws if raw.startswith(w["msg"])), None) or next(
            (w for w in ws if w.get("stmt") == int(m.group(2)) and (w["kind"] == "noocclude-stale") == stale), None)

    def trap_warning(self, raw):
        """SPEC.md 142.58.66: the NO TRAP warning (142.14.4.1.6) a problem row's text RAW is, from the last check
        of the text as it stands - with its source, ball, the cells its search reached and their edge - or None
        for any other row (and for a check that REFUSED it under strict: no warning came back)"""
        if not raw:
            return None
        raw = raw[len("accepted: "):] if raw.startswith("accepted: ") else raw
        if ": NO TRAP: " not in raw:
            return None
        got = self.check
        if not got or got.get("text") != self.doc.text():
            return None
        ws = [w for w in (got.get("result") or {}).get("warnings") or [] if w.get("kind") == "notrap"]
        return next((w for w in ws if raw.startswith(w["msg"])), None)

    def _draw_trap(self, c, view):
        """SPEC.md 142.58.66: the picked NO TRAP warning lit - every cell its search reached tinted violet ("a
        ball gets here, and from here cannot finish"), the EDGE it does not get past outlined red, and the
        source (the start, flag or pad) ringed yellow; in Plan over the grid, in Iso on each cell's top"""
        w = getattr(self, "hl_trap", None)
        if not w or not w.get("cells"):
            return
        reach, edge, src = TRAP_REACH_INK, TRAP_EDGE_INK, TRAP_SRC_INK
        cells = [tuple(k) for k in w["cells"]]
        edges = {tuple(k) for k in w.get("edge") or ()}
        sc = tuple(w["src"]) if w.get("src") else None
        if view == "plan":
            s = CELL * self.zoom
            for (x, y) in cells:
                px, py = self._cpx(x, y)
                c.create_rectangle(px, py, px + s, py + s, fill=reach, stipple="gray50", width=0,
                                   tags=("trap", "trapcell"))
                if (x, y) in edges:
                    c.create_rectangle(px + 1, py + 1, px + s - 1, py + s - 1, outline=edge, width=max(2, s / 7),
                                       tags=("trap", "trapedge"))
            if sc:
                px, py = self._cpx(*sc)
                c.create_oval(px + 1, py + 1, px + s - 1, py + s - 1, outline=src, width=max(2, s / 6),
                              tags=("trap", "trapsrc"))
            return
        if not self.pic or not getattr(self, "iso_scale", None):
            return
        meta = self.pic["meta"]
        kx, ky = self.iso_scale
        a = self.doc.analysis()
        for k, role in [(k, "edge" if k in edges else "cell") for k in cells] + ([(sc, "src")] if sc else []):
            pts = []
            for (dx, dy) in noocc_corners():
                z = 8 * (cell_corner(a, k, dx, dy) - a.get("zbase", 0))
                gx, gy = 16 * (k[0] + dx), 16 * (k[1] + dy)
                pts += [(gx - gy + meta["x0"]) * kx, ((gx + gy) / 2.0 - z + meta["y0"]) * ky]
            if role == "src":
                c.create_polygon(*pts, outline=src, fill="", width=max(2, kx * 2), tags=("trap", "trapsrc"))
            elif role == "edge":
                c.create_polygon(*pts, outline=edge, fill=reach, stipple="gray25", width=max(2, kx * 1.5),
                                 tags=("trap", "trapedge"))
            else:
                c.create_polygon(*pts, outline="", fill=reach, stipple="gray25", tags=("trap", "trapcell"))

    def _draw_noocc(self, c, view):
        """SPEC.md 142.53.1: the picked noocclude warning's cells lit - in Plan each cell outlined and hatched, in
        Iso each cell's top outlined where the picture drew it (142.58.18's way: over the picture, at its origin)
        so they can be found on the occluder screen; orange for a warning, pale blue for a stale note"""
        w = getattr(self, "hl_noocc", None)
        if not w:
            return
        ink = "#9ad0ff" if w.get("note") else "#ff8a1e"
        a = self.doc.analysis()
        if view == "plan":
            s = CELL * self.zoom
            for (x, y) in w["cells"]:
                px, py = self._cpx(x, y)
                c.create_rectangle(px + 1, py + 1, px + s - 1, py + s - 1, outline=ink, width=max(2, s / 8))
                for f in (.5, 1.0, 1.5):
                    c.create_line(px + max(0, f - 1) * s, py + min(f, 1) * s, px + min(f, 1) * s,
                                  py + max(0, f - 1) * s, fill=ink, width=max(1, s / 14))
            return
        if not self.pic or not getattr(self, "iso_scale", None):
            return
        meta = self.pic["meta"]
        kx, ky = self.iso_scale
        for (x, y) in w["cells"]:
            pts = []
            for (dx, dy) in noocc_corners():
                z = 8 * (cell_corner(a, (x, y), dx, dy) - a.get("zbase", 0))
                gx, gy = 16 * (x + dx), 16 * (y + dy)
                pts += [(gx - gy + meta["x0"]) * kx, ((gx + gy) / 2.0 - z + meta["y0"]) * ky]
            c.create_polygon(*pts, outline=ink, fill=ink, stipple="gray25", width=max(2, kx * 1.5))

    # -- jobs -----------------------------------------------------------------
    # SPEC.md 142.58.92: the jobs start when the author has STOPPED WORKING - QUIET ms after the last ACTIVITY (an edit,
    # a key, a click, a drag or the pointer moving over the course, a menu) - and an edit kills only the jobs whose
    # result it changes: one that moves the course as the model sees it (bbcourse.route_geo) kills the check and the
    # route; a noocclude, nohide or art edit kills nothing (the newest text's job replaces an older one as it starts)
    IDLE_LIVE = True        # (False: the red arm - fixed delays after the edit, and every edit kills the check)
    QUIET = 800             # (ms of no activity before the jobs start)
    HOVER_SPAN = 10.0       # (s: the pointer merely MOVING over the course is activity this long after a real act)
    last_real = 0.0

    def _activity(self, e=None):
        """the author is working (SPEC.md 142.58.92): an edit, a key, a click, a drag, a menu - or the pointer moving
        over the course within HOVER_SPAN of one of those (hunting for the next occluder to click; a pointer that
        only wanders while the author reads does not hold the jobs back for longer than that)"""
        now = time.monotonic()
        st = getattr(e, "state", 0)
        if e is not None and str(getattr(e, "type", "")) in ("Motion", "6") and \
                not (st & 0x700 if isinstance(st, int) else 0):      # (a move with no button held: a hover)
            if now - self.last_real > self.HOVER_SPAN:
                return
        else:
            self.last_real = now
        self.last_act = now

    def _later(self, attr, fn, ms):
        """FN once the author has stopped working (SPEC.md 142.58.92): QUIET ms after the last activity, its pending
        call kept in ATTR (an after id: cancelled and replaced by the next); MS, the fixed delay, in the red arm"""
        if getattr(self, attr):
            self.root.after_cancel(getattr(self, attr))
        if not self.IDLE_LIVE:
            setattr(self, attr, self.root.after(ms, fn))
            return
        setattr(self, attr, self.root.after(self.QUIET, lambda: self._when_quiet(attr, fn)))

    def _when_quiet(self, attr, fn):
        left = self.QUIET / 1000.0 - (time.monotonic() - self.last_act)
        if left > 0.01:                         # (still working: again when the quiet would be over)
            setattr(self, attr, self.root.after(int(left * 1000) + 1, lambda: self._when_quiet(attr, fn)))
            return
        setattr(self, attr, None)
        fn()

    def _kill(self, attr, who):
        j = getattr(self, attr)
        if j:
            if j.running:
                self.kills[who] += 1
            j.kill()
            setattr(self, attr, None)

    def _schedule_jobs(self):
        for attr in ("pic_after", "check_after"):
            if getattr(self, attr):
                self.root.after_cancel(getattr(self, attr))
                setattr(self, attr, None)
        geo = B.route_geo(self.doc.text())
        for attr, who in (("check_job", "check"), ("route_job", "route")):
            j = getattr(self, attr)             # an edit that moves the course as the model sees it makes a running
            if j and (not self.IDLE_LIVE or B.route_geo(j.text) != geo):    # check and route stale: cancelled
                self._kill(attr, who)           # (142.58.8); a noocclude, nohide or art edit leaves them (142.58.92)
        a = self.doc.analysis()
        if a["src"] is None or not (a["cells"] or bbedmap.is_map(self.doc.text())):
            return
        stands = self._pic_stands()
        if stands:                              # SPEC.md 142.58.78: only art moved - the picture stands, the window
            noocc = stands == "noocc"           # paints the art; 142.58.85: only noocclude changed - it lays no
            self._carry_pic(self.doc.text(), noocc)     # pixel: the overlay at once, the occluders cut behind
            if noocc:
                self._noocc_changed()
        elif not self._pic_coming():
            self._later("pic_after", self.run_picture, 400)
        self._later("check_after", self.run_check, 2000)

    def _art_only(self):
        """the course differs from the picture's only in its `art` statements, and no picture is being drawn"""
        return self._pic_stands() == "art"

    def _pic_key(self, text):
        """TEXT as the picture sees it: every `art` line blanked when the window paints the art (142.58.78), and
        every `noocclude` line left out - a noocclude lays no pixel, it takes out occluder records (SPEC.md
        142.58.85); two texts with one key draw one picture"""
        art = self._art_live()
        return tuple("art" if art and ln.split()[:1] == ["art"] else ln for ln in text.split("\n")
                     if not (self.NOOCC_LIVE and bbedocc.is_noocc(ln)))

    def _pic_stands(self):
        """-> "noocc" when the course differs from the picture's only in `noocclude` statements (and perhaps art),
        "art" when only in art, None when a new picture is wanted (or one is being drawn)"""
        if not self.pic or (self.pic_job and self.pic_job.running and not self._pic_coming()) or \
                self._pic_key(self.pic["text"]) != self._pic_key(self.doc.text()):
            return None
        return "noocc" if self._noocc_lines(self.pic["text"]) != self._noocc_lines(self.doc.text()) else "art"

    def _pic_coming(self):
        """SPEC.md 142.58.92: the picture being drawn is the course's as it stands (only noocclude, nohide or art
        differ): it is not replaced - it lands and is carried (_load_picture)"""
        j = self.pic_job
        return bool(self.IDLE_LIVE and j and j.running and j.text is not None and
                    self._pic_key(j.text) == self._pic_key(self.doc.text()))

    @staticmethod
    def _noocc_lines(text):
        return [ln.strip() for ln in text.split("\n") if bbedocc.is_noocc(ln)]

    def _carry_pic(self, text, noocc=True):
        """the picture taken as TEXT's (SPEC.md 142.58.85): its marks' and warnings' lines moved past the noocclude
        lines added or taken out (bbedocc.line_map), and - when the noocclude statements changed - the picture
        compile's own noocclude warnings dropped: they name the old statements, and the full check says the new"""
        old = self.pic["text"]
        if old == text:
            return
        lm = {k: v for k, v in bbedocc.line_map(old, text).items() if k != v}
        meta = self.pic["meta"]
        if lm:
            for m in meta.get("marks") or ():
                m["line"] = lm.get(m.get("line"), m.get("line"))
        ws = []
        for w in meta.get("warnings") or ():
            if noocc and w.get("kind") in ("noocclude", "noocclude-stale", "unocclude"):
                continue
            if lm:
                w = dict(w, line=lm.get(w.get("line"), w.get("line")))
                if "stmt" in w:
                    w["stmt"] = lm.get(w["stmt"], w["stmt"])
            ws.append(w)
        meta["warnings"] = ws
        self.pic["text"] = text

    def _noocc_changed(self):
        """SPEC.md 142.58.85: a noocclude-only edit (or its undo): the overlay shows the cells as they stand at
        once (OccView.retext: a real cut kept for them, else derived from one, provisional) and, when that is not a
        real cut and the overlay shows, the occluders alone are cut again OCC_DELAY after the LAST such edit - a
        running cut is killed, so quick edits make one job, the newest"""
        if self.occ_after:
            self.root.after_cancel(self.occ_after)
            self.occ_after = None
        if self.occ_job and not self.IDLE_LIVE:     # (SPEC.md 142.58.92: left running - it lands as a base of the
            self._kill("occ_job", "occ")            # overlay, and the next one, at the quiet, replaces it)
        exact = self.occ.retext()
        if not exact and self.occ.wanted():
            self._later("occ_after", self.run_occ, self.OCC_DELAY)
        if self.view.get() == "iso":
            self._redraw()

    def run_occ(self):
        """SPEC.md 142.58.85: the occluders alone (bbedjob `occ`) for the course as it stands, in the lines of the
        picture shown; it lands as a base of the overlay when that picture still stands"""
        self.occ_after = None
        if self.IDLE_LIVE and self.occ_job and self.occ_job.running:
            return                              # (SPEC.md 142.58.92: it runs on, a base when it lands; the course
        self._kill("occ_job", "occ")            # as it stands is cut next, when the overlay still wants it)
        if not self.pic:
            return
        text = self.doc.text()
        out = os.path.join(self.tmp, "occ-%d" % int(time.time() * 1000))
        p = self._write_tmp("occ")

        def ev(job, e):
            if e["stage"] == "done":
                if job is self.occ_job:
                    self.occ_job = None
                if e.get("ok") and self.pic and self._pic_key(text) == self._pic_key(self.pic["text"]):
                    self.occ.landed(out, e["occ"], text)
                    if self.IDLE_LIVE and text != self.doc.text() and self.occ.prov is not None and \
                            self.occ.wanted() and not self.occ_after:      # (SPEC.md 142.58.92: edited since -
                        self._later("occ_after", self.run_occ, self.OCC_DELAY)     # the course now)
                elif not e.get("ok"):
                    self._msg("The occluders could not be cut: %s" % e.get("error"))
            elif e["stage"] not in ("exit", "log"):
                self._job_say("Occluders: %s" % e.get("what", e["stage"]), "occ")
        self.occ_runs += 1
        self.runs["occ"] += 1
        self.occ_job = Job(["occ", p, out, str(self.pic["meta"]["y0"]), "--name", self._name()], ev, text).start()

    def _write_tmp(self, tag):
        p = os.path.join(self.tmp, "%s.bbc" % tag)
        with open(p, "w", encoding="ascii", newline="") as f:
            f.write(self.doc.text())
        return p

    def _name(self):
        return self.doc.path or "untitled.bbc"

    def run_picture(self):
        self.pic_after = None
        self._kill("pic_job", "pic")
        if self.occ_after:                      # (SPEC.md 142.58.85: a new picture cuts its own occluders)
            self.root.after_cancel(self.occ_after)
            self.occ_after = None
        self._kill("occ_job", "occ")
        text = self.doc.text()
        out = os.path.join(self.tmp, "pic-%d" % int(time.time() * 1000))
        p = self._write_tmp("pic")

        def ev(job, e):
            if e["stage"] == "picture":             # SPEC.md 142.58.91: the picture shown while its occluders and
                self._load_picture(out, text)       # kit are still being cut (meta's "pending"); `done` again
                self._job_say("Picture: shown; cutting its occluders" if self.occ.wanted() else
                              "Picture: shown; finding what comes from the kit", "pic")
            elif e["stage"] == "done":
                if e.get("ok"):
                    self.shapes.picture_ok()
                    self._load_picture(out, text)
                elif self._fit_mouth(e, text):       # SPEC.md 142.58.41: the builder's own mouth height, fitted
                    self.pic_err = (text, e.get("error"))
                    return
                elif self.shapes.picture_refused(e.get("error"), text):   # a shape's Try it the full rules refuse
                    pass
                elif self.view.get() == "iso":
                    self._msg("No picture: %s" % e.get("error"))
                self.pic_err = (text, None if e.get("ok") else e.get("error"))   # (what the NEXT one compares with)
                if not e.get("ok"):                 # (SPEC.md 142.58.71: listed with the problems, and the Iso
                    self._fill_problems()           # view says it rather than "drawing")
                    if self.view.get() == "iso":
                        self._redraw()
            elif e["stage"] not in ("exit", "log"):
                self._job_say("Picture: %s" % e.get("what", e["stage"]), "pic")
        self.runs["pic"] += 1
        self.pic_job = Job(["picture", p, out, "--name", self._name()] + (["--gaps"] if self.show_gaps.get() else []) +
                           (["--occ"] if self.occ.wanted() or self.kitv.wants_occ() else []) +
                           (["--kit"] if self.kitv.wanted() else []), ev, text).start()

    def run_check(self, trap=False):
        """the full check; TRAP: NO TRAP too (SPEC.md 142.58.24 - the softlock search, off unless asked)"""
        self.check_after = None
        text = self.doc.text()
        strict = self.strict.get()
        j = self.check_job
        if j and j.running and (j.text == text and j.opts == (strict, trap) or
                                self.IDLE_LIVE and B.route_geo(j.text) == B.route_geo(text)):
            return                              # (SPEC.md 142.58.92: this text's check is running already - or a
        self._kill("check_job", "check")        # noocclude/nohide/art variant's, which runs on: when it lands, this
        if self.doc.analysis()["src"] is None:  # text's is started)
            return
        p = self._write_tmp("check-%d" % int(time.time() * 1000))
        t0 = time.time()

        def ev(job, e):
            if e["stage"] == "done":
                if not e.get("ok") and self._fit_mouth(e, text):    # (SPEC.md 142.58.41: the check saw it first)
                    return
                self.check = {"text": text, "strict": strict, "trap": trap, "result": e, "t0": t0}
                self._fill_problems()
                st = e.get("stats")             # (SPEC.md 142.58.51: its one line)
                self._msg("Full check: %s in %.1f s%s%s" % (
                    "builds" if e.get("ok") else "refused", time.time() - t0, " - " + st["summary"] if st else "",
                    "; the route is being computed (the limit, the medals, the route's warnings)"
                    if e.get("route") == "pending" else ""))
                self._want_route()
                if self.IDLE_LIVE and self.doc.text() != text and not self.check_after:
                    self._later("check_after", self.run_check, 2000)    # (an edit it ran on past: the course now)
            elif e["stage"] == "exit":            # (the process ends after its "done": the box's "Checking..."
                self._fill_checks(self._problems())     # was filled while it still ran)
            elif e["stage"] != "log":
                self._job_say("Check: %s" % e.get("what", e["stage"]), "check")
        self.runs["check"] += 1
        self.check_job = Job(["check", p, "--name", self._name()] + (["--strict"] if strict else []) +
                             (["--trap"] if trap else []), ev, text).start()
        self.check_job.opts = (strict, trap)
        self._fill_checks(self._problems())

    def _want_route(self):
        """SPEC.md 142.58.92: the check's ROUTE in the background, when the last check said `"route": "pending"` - for
        the text that check ran on while the course is the same as the model sees it (route_geo).  One at a time: a
        route job running for the same course carries on (its ROUTE SEED serves every noocclude, nohide and art
        variant), and when it lands this is asked again (a later text then finishes off the seed in seconds)"""
        ck = self.check
        if not (ck and ck["result"].get("route") == "pending") or self.route_job:
            return
        if B.route_geo(ck["text"]) != B.route_geo(self.doc.text()):
            return
        text, strict, trap = ck["text"], ck["strict"], ck["trap"]
        p = os.path.join(self.tmp, "route-%d.bbc" % int(time.time() * 1000))
        with open(p, "w", encoding="ascii", newline="") as f:
            f.write(text)
        t0 = ck.get("t0") or time.time()

        def ev(job, e):
            if e["stage"] == "done":
                if job is self.route_job:
                    self.route_job = None
                cur = self.check
                if cur and cur["text"] == text and cur["result"].get("route") == "pending":
                    self.check = {"text": text, "strict": strict, "trap": trap, "result": e, "t0": t0}
                    self._fill_problems()
                    st = e.get("stats")
                    self._msg("The route is in: %s%s" % ("builds" if e.get("ok") else "refused",
                                                         " - " + st["summary"] if st else ""))
                self.root.after(10, self._want_route)
            elif e["stage"] == "exit":
                if job is self.route_job:
                    self.route_job = None
                self._fill_checks(self._problems())
            elif e["stage"] != "log":
                self._job_say("Route: %s" % e.get("what", e["stage"]), "route")
        self.runs["route"] += 1
        self.route_job = Job(["route", p, "--name", self._name()] + (["--strict"] if strict else []) +
                             (["--trap"] if trap else []), ev, text).start()

    def _roll_cell(self):
        """where Test Roll starts (SPEC.md 142.58.25): the selected one-cell part's cell, or the selected area's
        centre, when that is a floor the ball can rest on - else None, the course's start"""
        cells = self._sel_cells() if self.sel else None
        if not (cells and len(cells) == 1) and self.area:
            x0, y0, x1, y1 = self.area
            cells = {((x0 + x1) // 2, (y0 + y1) // 2)}
        if not cells or len(cells) != 1:
            return None
        cell = next(iter(cells))
        d = self.doc.analysis()["cells"].get(cell)
        return cell if d and d["kind"] in ("floor", "goal", "field") else None

    def _roll_trap(self):
        """SPEC.md 142.58.86: Test Roll's full compile is the full check's (bbplay.compile_full), so it comes out
        of the compile cache when the check has run on this text - with NO TRAP when the last check of the text
        as it stands ran it (Course > Check for softlocks), so that compile is the one Test Roll finds and its
        warning shows there too; else without, as the check runs after every edit"""
        cur = self.check and self.check.get("text") == self.doc.text()
        return ["--trap"] if cur and self.check.get("trap") else []

    def test_roll(self):
        """TEST ROLL (SPEC.md 142.58.16, 142.58.25): tools/bbplay.py on the text as it stands, as a process of
        its own - from the selected floor cell when there is one (the note beside the button says which), else
        from the course's start"""
        cell = self._roll_cell()
        p = os.path.join(self.tmp, "roll-%d.bbc" % int(time.time() * 1000))
        with open(p, "w", encoding="ascii", newline="") as f:
            f.write(self.doc.text())
        argv = [sys.executable, os.path.join(HERE, "bbplay.py"), p, "--name", self._name()] + self._roll_trap()
        if cell:
            argv += ["--start", str(cell[0]), str(cell[1])]
        subprocess.Popen(argv, stdin=subprocess.DEVNULL)
        self._msg("Test Roll: %s" % ("from cell %s, %s" % tuple(argv[-2:]) if "--start" in argv else "from the start"))

    def replay_argv(self, path, rec):
        """SPEC.md 142.58.79: Test Roll on the text in PATH, opening REC - a Test Roll recording (.bbrun) or a game
        demo (.bzd, .BZR) - and replaying it, paused at step 0, from the start the recording names"""
        return [sys.executable, os.path.join(HERE, "bbplay.py"), path, "--name", self._name(), "--load", rec] + \
            self._roll_trap()

    def replay_roll(self):
        """Course > Replay a run or demo in Test Roll... (SPEC.md 142.58.79): a recording or a demo replayed on the
        course as it stands (Test Roll warns when it is not the course the recording was made on)"""
        from tkinter import filedialog
        rec = filedialog.askopenfilename(
            title="Replay a Test Roll recording or a game demo",
            filetypes=[("Test Roll recordings and game demos", "*.bbrun *.bzd *.BZR *.bzr"),
                       ("Test Roll recording", "*.bbrun"), ("game demo", "*.bzd *.BZR *.bzr"), ("All", "*")])
        if not rec:
            return
        p = os.path.join(self.tmp, "replay-%d.bbc" % int(time.time() * 1000))
        with open(p, "w", encoding="ascii", newline="") as f:
            f.write(self.doc.text())
        subprocess.Popen(self.replay_argv(p, rec), stdin=subprocess.DEVNULL)
        self._msg("Test Roll: replaying %s" % os.path.basename(rec))

    def autopilot_argv(self, path):
        """SPEC.md 142.58.50: Test Roll's AUTOPILOT on the text in PATH - the route the plan's branch picker
        chooses (a branch's whole route, branch_route), else the main route"""
        argv = [sys.executable, os.path.join(HERE, "bbplay.py"), path, "--name", self._name(), "--autopilot"] + \
            self._roll_trap()
        br = self.route_branch.get()
        if br not in (ALL_BRANCHES, MAIN_ROUTE, NEW_BRANCH, "") and br in self._branches():
            argv += ["--branch", br]
        return argv

    def autopilot_roll(self):
        """AUTOPILOT (SPEC.md 142.58.50): Test Roll replaying the route the planner finds (route_plan, or
        branch_plan for the branch the picker chooses) - or, when it finds none, its furthest progress and the
        arrows on from there, ending where the ball gets stuck. The planning runs in Test Roll's own job"""
        p = os.path.join(self.tmp, "auto-%d.bbc" % int(time.time() * 1000))
        with open(p, "w", encoding="ascii", newline="") as f:
            f.write(self.doc.text())
        argv = self.autopilot_argv(p)
        subprocess.Popen(argv, stdin=subprocess.DEVNULL)
        self._msg("Autopilot: %s - planning in Test Roll's window" % (
            "branch %s" % argv[-1] if "--branch" in argv else "the main route"))

    def cancel_jobs(self):
        for j in (self.pic_job, self.check_job, self.occ_job, self.route_job):
            if j:
                j.kill()
        self.pic_job = self.check_job = self.occ_job = self.route_job = None

    def _tick(self):
        busy = False
        for j in (self.pic_job, self.check_job, self.occ_job, self.route_job):
            if j:
                j.poll()
                busy = busy or bool(j.running)
        self._job_gone()
        self.shapes.poll()
        busy = self.kittab.poll() or busy
        if busy:
            self.pbar.start(12) if not getattr(self, "_spin", False) else None
            self._spin = True
        else:
            if getattr(self, "_spin", False):
                self.pbar.stop()
                self._job_say("")
            self._spin = False
        self.cancel_b.state(["!disabled"] if busy else ["disabled"])
        self.root.after(100, self._tick)

    def _load_picture(self, out, text):
        from PIL import Image
        from array import array
        try:
            with open(os.path.join(out, "meta.json")) as f:
                meta = json.load(f)
            cga = Image.open(os.path.join(out, "cga.png")).convert("RGB")
            herc = Image.open(os.path.join(out, "herc.png")).convert("RGB")
            ow = array("i")
            with open(os.path.join(out, "owners.bin"), "rb") as f:
                ow.frombytes(f.read())
            pt = None                               # SPEC.md 142.53.2: which PART of its owner drew each pixel
            if os.path.exists(os.path.join(out, "parts.bin")):
                with open(os.path.join(out, "parts.bin"), "rb") as f:
                    pt = f.read()
            dp = None
            if meta.get("depth"):                   # SPEC.md 142.58.88: the painter's order a pixel, for art ON a cell
                dp = array(meta["depth"]["type"])
                with open(os.path.join(out, "depth.bin"), "rb") as f:
                    dp.frombytes(f.read())
        except (OSError, ValueError) as e:
            self._msg("The picture could not be read: %s" % e)
            return
        W = meta["width"]
        drawn = [i for i in range(0, len(ow), 7) if ow[i] >= 0]
        meta["centre"] = ((sum(i % W for i in drawn) / float(len(drawn)), sum(i // W for i in drawn) / float(len(drawn)))
                          if drawn else (W / 2.0, meta["lines"] / 2.0))
        if meta.get("dropped_gaps") and self.doc.text() == text:   # SPEC.md 142.58.21: marks that no longer fit
            self.root.after(10, lambda: self._drop_gaps(meta["dropped_gaps"], text))
        if self.show_gaps.get() and meta.get("gaps") is None and not self.pic_after:
            self.root.after(10, self.run_picture)   # (drawn before the overlay was turned on: again, with them)
        first = self.pic is None
        self.pic = {"meta": meta, "cga": cga, "herc": herc, "owners": ow, "text": text, "depth": dp,
                    "parts": pt if pt is not None and len(pt) == len(ow) else None}
        self.occ.loaded(out, meta)
        if text != self.doc.text() and self._pic_key(text) == self._pic_key(self.doc.text()):
            noocc = self._noocc_lines(text) != self._noocc_lines(self.doc.text())
            self._carry_pic(self.doc.text(), noocc)     # (an art moved while it drew: SPEC.md 142.58.78; a
            if noocc:                                   # noocclude changed, 142.58.85: shown at once, cut again)
                self._noocc_changed()
        self.kitv.loaded(out, meta)
        if getattr(self, "map", None) and self.map.shown():
            self.map.draw()
        if first and self.view.get() == "iso":
            self.root.after(20, self._scroll_to_sel)
        self._fill_problems()
        if self.view.get() == "iso":
            self._redraw()

    # -- drawing --------------------------------------------------------------
    def set_zoom(self, z):
        self.zoom = max(0.25, min(6.0, z))
        self._redraw()

    def _wheel(self, e):
        self.set_zoom(self.zoom * (1.25 if e.delta > 0 else 0.8))

    def _toggle_view(self, e=None):
        if e is not None and isinstance(e.widget, (self.tk.Entry, self.ttk.Entry, self.tk.Text, self.ttk.Spinbox)):
            return
        self.view.set("iso" if self.view.get() == "plan" else "plan")
        self._view_changed()
        return "break"

    def _view_changed(self):
        self._redraw()
        self.root.after(10, self._scroll_to_sel)

    def _bounds(self):
        a = self.doc.analysis()
        if not a["cells"] and self.good:
            a = self.good
        cells = list(a["cells"]) + [c for it in a["items"] for c in it["cells"]]
        if not cells:
            return 0, 0, 20, 16
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        return min(xs) - 6, min(ys) - 6, max(xs) + 7, max(ys) + 7

    def _fit(self):
        if self.view.get() == "plan":
            x0, y0, x1, y1 = self._bounds()
            w = max(200, self.cv.winfo_width())
            h = max(200, self.cv.winfo_height())
            self.zoom = max(0.25, min(3.0, min(w / float((x1 - x0) * CELL), h / float((y1 - y0) * CELL))))
        self._redraw()

    def _redraw(self):
        if getattr(self, "roll_l", None):
            c_ = self._roll_cell()
            self.roll_l.config(text=("from %d, %d (the selection)" % c_) if c_ else "from the start")
        if self.view.get() == "plan":
            self.iso_opts.pack_forget()
            self.gap_row.pack_forget()
            self.kit_row.pack_forget()
            self.plan_opts.pack(side="left")
            self._draw_plan()
        else:
            self.plan_opts.pack_forget()
            self.iso_opts.pack(side="left")
            if not self.gap_row.winfo_ismapped():
                self.gap_row.pack(side="top", fill="x", after=self.gap_row_after)
            if not self.kit_row.winfo_ismapped():
                self.kit_row.pack(side="top", fill="x", after=self.gap_row)
            self._draw_iso()

    def _pin_rulers(self):
        """SPEC.md 142.58.42: keep the plan's grid numbers at the view's top and left edges however it is
        scrolled or zoomed, above everything else on the plan"""
        c = getattr(self, "cv", None)
        if c is None or not c.find_withtag("rulx"):
            return
        left, top = c.canvasx(0), c.canvasy(0)
        ax, ay = self._rul_at
        c.move("rulx", 0, top - ay)
        c.move("ruly", left - ax, 0)
        bb_ = c.bbox("brwhere")                 # (SPEC.md 142.58.81: the branch's words stay put as well)
        if bb_:
            c.move("brwhere", left + 30 - bb_[0], top + 23 - bb_[1])
            c.tag_raise("brwhere")
        self._rul_at = (left, top)
        c.tag_raise("ruly")
        c.tag_raise("rulx")

    def _cpx(self, x, y):
        s = CELL * self.zoom
        x0, y0 = self.origin
        return (x - x0) * s, (y - y0) * s

    def _draw_plan(self):
        c = self.cv
        c.delete("all")
        a = self.doc.analysis()
        stale = False
        if a["error"] and not a["cells"] and self.good:     # refused: draw the last that laid out
            a, stale = self.good, True
        bx0, by0, bx1, by1 = self._bounds()
        self.origin = (bx0, by0)
        s = CELL * self.zoom
        c.configure(scrollregion=(0, 0, (bx1 - bx0) * s, (by1 - by0) * s))
        band = a.get("band")
        if band:                    # where no floor may go: past the picture's edge, less a ball's flight
            box = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
            for k, side in ((band["amin"] + E.FLY - 0.5, -1), (band["amax"] - E.FLY + 1.5, 1)):
                poly = _clip(box, k, side)          # cells x - y beyond k (continuous: centre at +0.5)
                if len(poly) >= 3:
                    pts = [v for p in poly for v in self._cpx(*p)]
                    c.create_polygon(*pts, fill="#3d2a2e", outline="")
                    ends = sorted(poly, key=lambda p: p[1])
                    q = [p for p in poly if abs((p[0] - p[1]) - k) < 1e-6]
                    if len(q) >= 2:
                        c.create_line(*self._cpx(*q[0]), *self._cpx(*q[-1]), fill="#ff6b5e", width=2, dash=(8, 4))
                        lx, ly = self._cpx(*max(q, key=lambda p: p[1]))
                        c.create_text(lx + (6 if side > 0 else -6), ly - 6, anchor="se" if side < 0 else "sw",
                                      fill="#ff8a80", font=("TkDefaultFont", 9),
                                      text="edge of the picture (%d columns)" % band["width"])
        for gx in range(bx0, bx1 + 1):          # the grid, every 4 cells marked
            x, _ = self._cpx(gx, 0)
            c.create_line(x, 0, x, (by1 - by0) * s, fill="#3a3f48" if gx % 4 else "#4a505b")
        for gy in range(by0, by1 + 1):
            _, y = self._cpx(0, gy)
            c.create_line(0, y, (bx1 - bx0) * s, y, fill="#3a3f48" if gy % 4 else "#4a505b")
        rstep = next((k for k in (1, 2, 4, 8, 16, 32) if k * s >= 26), 64)   # SPEC.md 142.58.42: the RULERS,
        rxs = [g for g in range(bx0, bx1) if g % rstep == 0]                # at every zoom, pinned to the
        rys = [g for g in range(by0, by1) if g % rstep == 0]                # view's top and left edges
        self._ruler_items = [c.create_rectangle(0, 0, (bx1 - bx0) * s, 13, fill="#23262c", outline="",
                                                tags=("rulx",)),
                             c.create_rectangle(0, 0, 24, (by1 - by0) * s, fill="#23262c", outline="",
                                                tags=("ruly",))]
        for gx in rxs:
            x, _ = self._cpx(gx, by0)
            c.create_text(x + 2, 1, text=str(gx), anchor="nw", fill="#b8c0cc", font=("TkDefaultFont", 8),
                          tags=("rulx", "rultext"))
        for gy in rys:
            _, y = self._cpx(bx0, gy)
            c.create_text(2, y + 2, text=str(gy), anchor="nw", fill="#b8c0cc", font=("TkDefaultFont", 8),
                          tags=("ruly", "rultext"))
        self._rul_at = (0.0, 0.0)
        c.after_idle(self._pin_rulers)          # once the rest of the plan is drawn: on top of it, at the edges
        selcells = set()
        lines_cells = {}
        for (x, y), d in a["cells"].items():
            lines_cells.setdefault(d["line"], []).append((x, y))
            px, py = self._cpx(x, y)
            if self.show_heights.get():
                fill = hcolour(d["h"])
            else:
                fill = "#9aa0a6" if d["kind"] != "wall" else "#6f747a"
            if d["kind"] == "goal":
                fill = "#ffffff"
            if d.get("pieces"):                    # a split cell: its pieces, each its own colour
                for pc in d["pieces"]:
                    pf = hcolour(pc["h"]) if self.show_heights.get() else ("#9aa0a6" if pc["kind"] != "wall"
                                                                            else "#6f747a")
                    if pc["kind"] == "goal":
                        pf = "#ffffff"
                    pts = [v for (u, w) in pc["poly"] for v in (px + u * s, py + w * s)]
                    c.create_polygon(*pts, fill=pf, outline="#1b1d22",
                                     width=2 if pc["kind"] == "wall" else 1)
                    if pc["line"] == self.sel or pc["line"] in self.sels:
                        selcells.add((x, y))
                continue
            c.create_rectangle(px, py, px + s, py + s, fill=fill, outline="#1b1d22")
            if d["kind"] == "goal":
                q = s / 2
                c.create_rectangle(px, py, px + q, py + q, fill="#111", width=0)
                c.create_rectangle(px + q, py + q, px + s, py + s, fill="#111", width=0)
            if d["kind"] == "wall":
                c.create_line(px + 2, py + s - 2, px + s - 2, py + 2, fill="#1b1d22", width=max(1, s / 12))
                c.create_rectangle(px + 1, py + 1, px + s - 1, py + s - 1, outline="#1b1d22", width=max(1, s / 10))
            if d["surf"] == "ice":
                c.create_rectangle(px + s * .2, py + s * .2, px + s * .8, py + s * .8, outline="#e8f8ff",
                                   width=max(1, s / 12))
            elif d["surf"] == "sand":
                for fx, fy in ((.3, .3), (.7, .45), (.4, .72)):
                    r_ = max(1, s / 14)
                    c.create_oval(px + s * fx - r_, py + s * fy - r_, px + s * fx + r_, py + s * fy + r_,
                                  fill="#7a4a12", width=0)
            elif d["surf"] == "bounce":
                for fy in (.33, .66):
                    c.create_line(px + 2, py + s * fy, px + s - 2, py + s * fy, fill="#c0249f",
                                  width=max(1, s / 10))
            if d["kind"] == "field" and s >= 10:          # a shaped floor (a chute, a pit): its groove
                c.create_arc(px + s * .15, py - s * .35, px + s * .85, py + s * .75, start=200, extent=140,
                             style="arc", outline="#1b1d22", width=max(1, s / 14))
            if d["water"]:
                c.create_text(px + s / 2, py + s / 2, text="≈", fill="#0b3d91", font=("TkDefaultFont",
                                                                                     max(6, int(s / 2))))
            if d["slope"] != (0, 0) and s >= 12:
                ax, ay = d["slope"]
                cx_, cy_ = px + s / 2, py + s / 2
                L = s * .3
                n = (ax * ax + ay * ay) ** 0.5 or 1
                c.create_line(cx_ - ax / n * L, cy_ - ay / n * L, cx_ + ax / n * L, cy_ + ay / n * L,
                              arrow="last", fill="#1b1d22", width=max(1, s / 14))     # (uphill)
            if d["line"] == self.sel or d["line"] in self.sels:
                selcells.add((x, y))
        # a label for each statement's region: its height
        if s >= 10 and self.show_heights.get():
            for ln, cl in lines_cells.items():
                if len(cl) < 2 and s < 30:
                    continue
                xs = [p[0] for p in cl]
                ys = [p[1] for p in cl]
                ds = [a["cells"][q] for q in cl]
                lo, hi = min(q["hmin"] for q in ds), max(q["hmax"] for q in ds)
                cx_, cy_ = self._cpx((min(xs) + max(xs) + 1) / 2.0, (min(ys) + max(ys) + 1) / 2.0)
                txt = ("%g" % lo) if lo == hi else "%g-%g" % (lo, hi)
                c.create_text(cx_, cy_, text=txt, fill="#111", font=("TkDefaultFont", max(7, min(11, int(s / 2.4))),
                                                                   "bold"))
        # the guard rails, on the floors' edges (SPEC.md 142.35.1): a yellow line along each railed edge
        vr_ = set(getattr(a["src"], "vrails", {}) or {}) if a["src"] else set()   # (SPEC.md 142.58.83: the rails
        for ((rx, ry), ax) in sorted(set(getattr(a["src"], "rails", {}) or {}) | vr_) if a["src"] else ():   # beside
            p0 = (rx + 1, ry) if ax == "x" else (rx, ry + 1)    # a lower WALL too, the picture's alone: dashed)
            p1 = (rx + 1, ry + 1)
            c.create_line(*self._cpx(*p0), *self._cpx(*p1), fill="#111", width=max(4, s / 5), capstyle="round")
            c.create_line(*self._cpx(*p0), *self._cpx(*p1), fill="#ffd400", width=max(2, s / 9), capstyle="round",
                          dash=(4, 3) if ((rx, ry), ax) in vr_ else ())
        # tubes and the route
        for it in a["items"]:
            if it["kind"] == "tube" and it.get("path"):
                pts = []
                for (x, y) in it["path"]:
                    pts += list(self._cpx(x + .5, y + .5))
                if len(pts) >= 4:
                    c.create_line(*pts, fill="#111", width=max(3, s / 3), capstyle="round", joinstyle="round")
                    c.create_line(*pts, fill="#9fd3ff", width=max(2, s / 5), capstyle="round", joinstyle="round")
            if it["kind"] == "teleport" and it.get("pads"):     # SPEC.md 142.58.77: its pads ringed, and a dashed
                xs_ = [x for x, _y in it["pads"]]               # line from them to its exit (no pipe between)
                ys_ = [y for _x, y in it["pads"]]
                sel_ = it["line"] == self.sel or it["line"] in self.sels
                p0, p1 = self._cpx(min(xs_), min(ys_)), self._cpx(max(xs_) + 1, max(ys_) + 1)
                c.create_rectangle(p0[0] + 2, p0[1] + 2, p1[0] - 2, p1[1] - 2, outline="#ffd54f" if sel_ else
                                   "#c58bff", width=2)
                a0 = self._cpx((min(xs_) + max(xs_) + 1) / 2.0, (min(ys_) + max(ys_) + 1) / 2.0)
                a1 = self._cpx(it["exit"][0] + .5, it["exit"][1] + .5)
                c.create_line(*a0, *a1, fill="#c58bff", width=2, dash=(5, 4), arrow="last")
        ways_ = self._ways()
        try:                                    # SPEC.md 142.58.43: the picker lists the course's branches
            self.br_cb.configure(values=(ALL_BRANCHES, MAIN_ROUTE) + tuple(self._branches()) + (NEW_BRANCH,))
        except Exception:
            pass
        if self.show_route.get() and a["src"]:
            src = a["src"]
            pts = []
            for (x, y), _l in ([src.start] if src.start else []) + list(src.ways):
                pts += list(self._cpx(x + .5, y + .5))
            if self._br_shown(None):
                if len(pts) >= 4:
                    c.create_line(*pts, fill="#ffffff", width=2, dash=(6, 5))
            else:                               # 142.58.43: a branch chosen - the main route FADED, for reference
                if len(pts) >= 4:               # (where to fork from and rejoin at), not pickable
                    c.create_line(*pts, fill="#6b7280", width=1, dash=(4, 6))
                for k_, ((x, y), _l) in enumerate(src.ways):
                    px, py = self._cpx(x + .5, y + .5)
                    r0 = max(2.0, s * .12)
                    c.create_oval(px - r0, py - r0, px + r0, py + r0, outline="#9aa3b2", width=1)
                    if s >= 12:                 # (142.58.81: the main points' numbers, faded, to fork and rejoin by)
                        c.create_text(px + r0 + 2, py - r0 - 2, anchor="sw", fill="#9aa3b2", text=str(k_ + 1),
                                      font=("TkDefaultFont", max(7, int(s / 3.4))))
            for b in self._branches():          # each branch its own line, in file order (142.58.43)
                if not self._br_shown(b):
                    continue
                pts = []
                bw = [(ln_, x, y) for ln_, x, y, br_ in ways_ if br_ == b]
                for _ln, x, y in bw:
                    pts += list(self._cpx(x + .5, y + .5))
                if len(pts) >= 4:
                    c.create_line(*pts, fill="#9fd3ff", width=2, dash=(3, 4))
                if not self._br_shown(None) and bw:
                    self._draw_branch_points(c, s, src, b, bw)
                    words, doubt = self.branch_where(b)     # (SPEC.md 142.58.81: in words, top left)
                    if words:
                        t_ = c.create_text(c.canvasx(0) + 34, c.canvasy(0) + 26, anchor="nw", text=words,
                                           width=max(300, c.winfo_width() - 60), fill="#ff6b6b" if doubt else
                                           "#9fd3ff", font=("TkDefaultFont", 10, "bold"), tags="brwhere")
                        bb_ = c.bbox(t_)
                        if bb_:
                            c.tag_lower(c.create_rectangle(bb_[0] - 4, bb_[1] - 3, bb_[2] + 4, bb_[3] + 3,
                                                           fill="#111318", outline="#444", tags="brwhere"), t_)
        # items
        wnum, wc, wbr = {}, {}, {}
        for ln_, _x, _y, br_ in ways_:
            wc[br_] = wc.get(br_, 0) + 1
            wnum[ln_] = wc[br_]
            wbr[ln_] = br_
        for it in a["items"]:
            if it["kind"] == "tube" or not it["cells"]:
                continue
            if it["kind"] == "way" and (not self.show_route.get() or not self._br_shown(wbr.get(it["line"]))):
                continue
            sel = it["line"] == self.sel or it["line"] in self.sels
            if len(it["cells"]) > 1 and it["kind"] == "prop":
                for (x, y) in it["cells"]:
                    px, py = self._cpx(x, y)
                    c.create_rectangle(px + 3, py + 3, px + s - 3, py + s - 3, outline="#ffd54f" if sel else "#ffb3ff",
                                       width=2)
            x, y = it["at"] or it["cells"][0]
            px, py = self._cpx(x, y)
            g = GLYPH.get(it["what"], it["what"][:1])
            fill = {"start": "#9be29b", "way": "#ffffff", "checkpoint": "#ffcc80"}.get(it["kind"], "#ffffff")
            if sel:
                fill = "#ffd54f"
            r_ = s * (.2 if it["kind"] == "way" else .38)
            c.create_oval(px + s / 2 - r_, py + s / 2 - r_, px + s / 2 + r_, py + s / 2 + r_, fill=fill,
                          outline="#111", width=2)
            if it["kind"] != "way" and s >= 14:
                c.create_text(px + s / 2, py + s / 2, text=g, font=("TkDefaultFont", max(7, int(s / 2.6)), "bold"))
            elif it["kind"] == "way" and s >= 12:
                c.create_text(px + s / 2 + r_ + 2, py + s / 2 - r_ - 2, anchor="sw", fill="#ffffff",
                              text=str(wnum.get(it["line"], "")), font=("TkDefaultFont", max(7, int(s / 3.2)), "bold"))
            if sel:
                selcells.update(it["cells"])
        # the hard-to-see marks: the mark, and the cells in front of it
        if self.show_hard.get() and self.pic and self.pic.get("text") == self.doc.text():
            for m in self.pic["meta"]["marks"]:
                if not m["below"] and m["pct"] >= 100:
                    continue
                px, py = self._cpx(*m["cell"])
                c.create_rectangle(px, py, px + s, py + s, outline="#ff5a4e", width=3)
                for cx_, cy_, _n in m["cover"]:
                    qx, qy = self._cpx(cx_, cy_)
                    c.create_rectangle(qx + 2, qy + 2, qx + s - 2, qy + s - 2, outline="#ffb020", width=3)
        paint = [l_ for l_ in set(self.sels) | {self.sel} if l_ and l_ <= len(self.doc.lines)
                 and E.Statement(l_, self.doc.lines[l_ - 1]).kind in ("float", "surface")]
        if paint:                               # a float's or paint's own cells, over the void too (142.58.38)
            selcells.update(self._sel_cells(paint))
        for (x, y) in selcells:
            px, py = self._cpx(x, y)
            c.create_rectangle(px, py, px + s, py + s, outline="#ffffff", width=2, dash=(4, 3))
        hl = getattr(self, "hilite", None)
        if hl:
            px, py = self._cpx(*hl)
            c.create_oval(px - s * .4, py - s * .4, px + s * 1.4, py + s * 1.4, outline="#ff5a4e", width=3)
        if self.area:                            # the selected AREA: it stays until another is chosen
            x0, y0, x1, y1 = self.area
            ax, ay = self._cpx(x0, y0)
            bx, by = self._cpx(x1 + 1, y1 + 1)
            c.create_rectangle(ax - 1, ay - 1, bx + 1, by + 1, outline="#111", width=4)
            c.create_rectangle(ax, ay, bx, by, outline="#ffd54f", width=2, dash=(6, 3))
        if self.shapes.active():                 # the selected shape's handles (SPEC.md 142.58.29)
            self.shapes.draw(c)
        if self.path_pick:                       # a path traced for a Tube or Chute (SPEC.md 142.58.27)
            fin = bbedshape.axis_path([[x, y, None] for (x, y) in self.path_pick])
            pts = [v for w in fin for v in self._cpx(w[0] + .5, w[1] + .5)]
            if len(pts) >= 4:
                c.create_line(*pts, fill="#ff9f1c", width=3, dash=(6, 4))
            for k, (x, y) in enumerate(self.path_pick):
                px, py = self._cpx(x + .5, y + .5)
                r_ = max(7, s * .3)
                c.create_oval(px - r_, py - r_, px + r_, py + r_, fill="#ff9f1c", outline="#111", width=2)
                c.create_text(px, py, text=str(k + 1), font=("TkDefaultFont", 8, "bold"))
        rz = self._resizable()
        if rz and not (self.drag and self.drag.get("resize")):
            for _h, hx, hy in self._handles(rz[2]):
                c.create_rectangle(hx - 5, hy - 5, hx + 5, hy + 5, fill="#ffd54f", outline="#111", width=1)
        if self.drag and self.drag.get("resize"):
            x0_, y0_, x1_, y1_ = self.drag["rect"]
            ax, ay = self._cpx(x0_, y0_)
            bx, by = self._cpx(x1_, y1_)
            c.create_rectangle(ax, ay, bx, by, outline="#ffd54f", width=3)
            c.create_text(bx + 4, by + 4, anchor="nw", fill="#ffd54f", font=("TkDefaultFont", 10, "bold"),
                          text="%d x %d" % (x1_ - x0_, y1_ - y0_))
        if self.drag and self.drag["move"] and self.drag["to"] != self.drag["from"]:
            dx = self.drag["to"][0] - self.drag["from"][0]
            dy = self.drag["to"][1] - self.drag["from"][1]
            for (x, y) in self._sel_cells():
                px, py = self._cpx(x + dx, y + dy)
                c.create_rectangle(px, py, px + s, py + s, outline="#ffd54f", width=2)
        if stale:
            c.create_text(10, 10, anchor="nw", fill="#ffd54f", width=700, font=("TkDefaultFont", 11, "bold"),
                          text="Showing the last version that laid out: the course as it stands is refused "
                               "(see the problems below). Undo, or fix that line.")
        if not a["cells"] and not a["items"]:
            c.create_text(20, 20, anchor="nw", fill="#e6e6e6", text=self.doc.analysis()["error"] or
                          "An empty course: drag across the grid to choose an area, then choose Floor on the "
                          "left and press Add.", width=600)
        self._draw_blends(c, "plan")
        self._draw_noocc(c, "plan")              # (SPEC.md 142.53.1: the picked noocclude warning)
        self._draw_trap(c, "plan")               # (SPEC.md 142.58.66: the picked NO TRAP warning)

    def _draw_iso(self):
        c = self.cv
        c.delete("all")
        pe = self.pic_err
        if pe and pe[1] and pe[0] == self.doc.text() and not (self.pic_job and self.pic_job.running):
            c.create_text(20, 20, anchor="nw", fill="#ff8a80", width=600,      # (SPEC.md 142.58.71)
                          text="The picture cannot be drawn - the course is refused there:\n\n%s\n\n(It is "
                          "listed with the problems below.)" % pe[1])
            return
        if not self.pic:
            busy = bool(self.pic_after) or bool(self.pic_job and self.pic_job.running)
            c.create_text(20, 20, anchor="nw", fill="#e6e6e6", text="Drawing the game's picture (a few seconds "
                          "on a big course)..." if busy else "No picture yet: the course has to lay out first "
                          "(see the problems below).", width=600)
            if busy:
                self.root.after(500, lambda: self.view.get() == "iso" and not self.pic and self._redraw())
            return
        from PIL import Image
        meta = self.pic["meta"]
        herc = self.adapter.get() == "herc"
        img = self.pic["herc"] if herc else self.pic["cga"]
        W, H = meta["width"], meta["lines"]
        img = self._art_paint(img, herc)        # SPEC.md 142.58.78: the art as the course stands now
        if self.xray.get() and self.sel:
            img = self._xray(img, herc)
        img = self.occ.composite(img, herc)
        img = self.kitv.composite(img, herc)
        z = max(1, int(round(self.zoom * 2)))
        disp = img.resize((W * z, H * z), Image.NEAREST)     # (the Hercules image is 2 px a pixel across)
        self.iso_scale = (disp.width / float(W), disp.height / float(H))
        self.photo = _photo(self.tk, disp)
        c.configure(scrollregion=(0, 0, disp.width, disp.height))
        c.create_image(0, 0, image=self.photo, anchor="nw")
        if self.pic.get("text") != self.doc.text():
            c.create_text(8, 8, anchor="nw", fill="#ffd54f", text="(updating...)")
        if self.show_hard.get():
            kx, ky = self.iso_scale
            for m in meta["marks"]:
                if not m["below"] and m["pct"] >= 100:
                    continue
                for (x, y) in m["hidden"]:
                    c.create_rectangle(x * kx, y * ky, (x + 1) * kx, (y + 1) * ky, fill="#ff2828", width=0)
        if self.show_gaps.get():
            self._draw_gaps()
        else:
            self._gap_say("")
        self.occ.draw(c)
        self.kitv.draw(c)
        self._draw_art_drag(c)                  # SPEC.md 142.58.78
        self._draw_art_sel(c)                   # SPEC.md 142.58.65
        self._draw_blends(c, "iso")
        self._draw_noocc(c, "iso")
        self._draw_trap(c, "iso")

    # -- the gap band (SPEC.md 142.58.21, 142.57) --------------------------------
    def _gaps_toggled(self):
        """the detector costs every picture compile time, so it runs only while the overlay shows: turned on
        with a picture that has no candidates, the picture is drawn again with them"""
        if self.show_gaps.get() and (self.pic_job and self.pic_job.running or self.pic
                                     and self.pic["meta"].get("gaps") is None):
            self.run_picture()                  # (one already drawing has no candidates either: started again)
            self._msg("Finding where a gap band could go...")
        self._redraw()

    def _drop_gaps(self, lines, text):
        """the `gap` lines the picture found banding nothing after an edit, removed - one undo step"""
        if self.doc.text() != text:
            return
        lines = [ln for ln in lines if ln <= len(self.doc.lines) and self.doc.lines[ln - 1].split()[:1] == ["gap"]]
        if not lines:
            return

        def go():
            with self.doc.group("gap bands that no longer fit removed"):
                for ln in sorted(lines, reverse=True):
                    self.doc.remove(ln)
            return True
        if self._edit(go):
            self._msg("Removed %d gap band mark%s the edit left with nothing to band (line%s %s)" % (
                len(lines), "" if len(lines) == 1 else "s", "" if len(lines) == 1 else "s",
                ", ".join(map(str, sorted(lines)))))

    def _gaps_shown(self):
        """the candidates the overlay draws: every marked face, and the unmarked ones at least gap_min wide"""
        if not (self.show_gaps.get() and self.pic and self.pic["meta"].get("gaps") is not None):
            return []
        try:
            n = int(self.gap_min.get())
        except (tk.TclError, ValueError):
            n = 1
        return [g for g in self.pic["meta"]["gaps"] if g["marked"] or g["feet"] >= n]

    def _draw_gaps(self):
        c = self.cv
        kx, ky = self.iso_scale
        shown = self._gaps_shown()
        for g in shown:
            x0, y0, x1, y1 = g["box"]
            r = (x0 * kx - 1, y0 * ky - 1, (x1 + 1) * kx + 1, (y1 + 1) * ky + 1)
            if g["marked"]:
                c.create_rectangle(*r, outline="#ff3df5", width=2)      # (the band itself shows inside)
            else:
                c.create_rectangle(*r, outline="#29e6ff", width=1, dash=(3, 2))
        allg = self.pic["meta"].get("gaps") or []
        m = sum(1 for g in allg if g["marked"])
        self._gap_say(("%d of %d shown, %d marked (pink): click a box to mark or unmark it" % (len(shown), len(allg), m))
                      if self.pic["meta"].get("gaps") is not None else "finding them...")

    def _gap_say(self, text):
        """the gap bands' count, on a line of its own under the row (SPEC.md 142.58.54), as the occluders' is"""
        self.gap_l.config(text=text)
        if text and not self.gap_l.winfo_manager():
            self.gap_l.pack(side="bottom", anchor="w", padx=8, before=self.gap_row.winfo_children()[0])
        elif not text:
            self.gap_l.pack_forget()

    def _gap_at(self, e):
        """the shown candidate under the pointer (the smallest box, within a few screen px of a sliver)"""
        if self.view.get() != "iso" or not getattr(self, "iso_scale", None):
            return None
        x, y = self.cv.canvasx(e.x), self.cv.canvasy(e.y)
        kx, ky = self.iso_scale
        hit = []
        for g in self._gaps_shown():
            x0, y0, x1, y1 = g["box"]
            if x0 * kx - 4 <= x <= (x1 + 1) * kx + 4 and y0 * ky - 4 <= y <= (y1 + 1) * ky + 4:
                hit.append(((x1 - x0 + 1) * (y1 - y0 + 1), g))
        return min(hit, key=lambda h: h[0])[1] if hit else None

    def toggle_gap(self, g):
        faces = [(f["cell"], f["side"]) for f in self.pic["meta"]["gaps"]]
        r = self._edit(self.doc.toggle_gap, g["cell"], g["side"], faces)
        if r:
            g["marked"] = r == "marked"          # (shown at once; the picture drawn again confirms it)
            self._redraw()
            self._msg("%s the gap band on the %s face of x %d, y %d (%d px wide)" % (
                "Marked" if g["marked"] else "Unmarked", g["side"].upper(), g["cell"][0], g["cell"][1], g["feet"]))

    def _draw_blends(self, c, view):
        """SPEC.md 142.58.18: the last full check's BLEND warnings, while "Hard to see" is on - in Plan both
        floors hatched (one green, one magenta), in Iso the seam's pixels where the checker runs on.  A check
        refused (under strict) carries none, so the picture job's warnings stand in for it"""
        if not self.show_hard.get():
            return
        ws = []
        for got in (self.check, self.pic):
            if got and got.get("text") == self.doc.text():
                ws = (got.get("result") or got.get("meta") or {}).get("warnings") or []
                if ws:
                    break
        blends = [w for w in ws if w.get("kind") == "blend" and w.get("regions")]
        for w in blends:
            if view == "plan":
                s = CELL * self.zoom
                for reg, ink in zip(w["regions"], ("#39ff7a", "#ff4fd8")):
                    for (x, y) in reg:
                        px, py = self._cpx(x, y)
                        for f in (.5, 1.0, 1.5):
                            c.create_line(px + max(0, f - 1) * s, py + min(f, 1) * s, px + min(f, 1) * s,
                                          py + max(0, f - 1) * s, fill=ink, width=max(1, s / 12))
            elif self.pic:
                meta = self.pic["meta"]
                dx, dy = meta["x0"] - w.get("x0", meta["x0"]), meta["y0"] - w.get("y0", meta["y0"])
                kx, ky = self.iso_scale
                ink = "#39ff7a" if not w.get("accepted") else "#7fa88c"
                for (x, y) in w.get("seam", ()):    # (each pixel a pixel wider all round: a seam is thin)
                    x, y = x + dx, y + dy
                    c.create_rectangle((x - .5) * kx, (y - .5) * ky, (x + 1.5) * kx, (y + 1.5) * ky, fill=ink,
                                       width=0)

    def _xray(self, img, herc):
        """the picture dimmed but for the pixels the selection's cells drew, and what drew over them"""
        from PIL import Image
        a = self.doc.analysis()
        mine = {256 * x + y for (x, y), d in a["cells"].items() if d["line"] == self.sel or d["line"] in self.sels}
        for it in a["items"]:
            if it["line"] == self.sel or it["line"] in self.sels:
                mine |= {256 * x + y for (x, y) in it["cells"]}
        if not mine:
            return img
        meta = self.pic["meta"]
        W, H = meta["width"], meta["lines"]
        ow = self.pic["owners"]
        mask = bytearray(W * H)
        for i in range(W * H):
            if ow[i] in mine:
                mask[i] = 255
        m = Image.frombytes("L", (W, H), bytes(mask))
        if herc:
            m = m.resize((W * 2, H), Image.NEAREST)
        dim = Image.blend(img, Image.new("RGB", img.size, (20, 22, 28)), 0.7)
        out = Image.composite(img, dim, m)
        # what hides the selection's marks (the visibility audit's cover cells): orange, dithered
        cover = set()
        for mk in meta.get("marks", []):
            if mk.get("line") == self.sel:
                cover |= {256 * c[0] + c[1] for c in mk["cover"]}
        if cover:
            cm = bytearray(W * H)
            for i in range(W * H):
                if ow[i] in cover and ((i % W) + (i // W)) & 1:
                    cm[i] = 255
            cmi = Image.frombytes("L", (W, H), bytes(cm))
            if herc:
                cmi = cmi.resize((W * 2, H), Image.NEAREST)
            out = Image.composite(Image.new("RGB", img.size, (255, 170, 0)), out, cmi)
        return out

    # -- the mouse --------------------------------------------------------------
    def _cell_at(self, e):
        x, y = self.cv.canvasx(e.x), self.cv.canvasy(e.y)
        if self.view.get() == "plan":
            s = CELL * self.zoom
            self.frac = ((x % s) / s, (y % s) / s)
            return int(x // s) + self.origin[0], int(y // s) + self.origin[1]
        if not self.pic:
            return None
        kx, ky = self.iso_scale
        px, py = int(x / kx), int(y / ky)
        W, H = self.pic["meta"]["width"], self.pic["meta"]["lines"]
        self.frac = None
        if 0 <= px < W and 0 <= py < H:
            o = self.pic["owners"][py * W + px]
            if o >= 0:
                cell = o >> 8, o & 255
                self.frac = iso_frac(self.doc.analysis(), cell, px, py, self.pic["meta"])
                return cell
        return None

    def _press(self, e):
        self.cv.focus_set()
        g = self._gap_at(e) if self.show_gaps.get() else None
        if g:                                            # the gap overlay: a click marks or unmarks that face
            self.toggle_gap(g)
            return
        if self.view.get() == "iso" and self.occ.press(e):   # the occluder overlay's click (142.58.32)
            return
        cell = self._cell_at(e)
        self.hilite = self.hl_noocc = self.hl_trap = None
        if self.view.get() != "plan" and self.tool.get() != "erase":
            art = self._art_at(e)                       # SPEC.md 142.58.65: ART is the topmost layer - picked
            if art is not None:                         # first, over the void too; clicked again, what is
                was = art == self.sel                   # under it. Pressed, it DRAGS (SPEC.md 142.58.78)
                if not was:
                    self.here = None
                    self.select(art)
                    self.last_click = cell
                self.drag = {"art": art, "was": was, "cell": cell,
                             "at": (self.cv.canvasx(e.x), self.cv.canvasy(e.y))}
                return
        if cell is None:
            return
        if getattr(self, "tp_pick", None):              # SPEC.md 142.58.77: the click names a teleport's exit
            return self._tp_set_exit(cell)
        a = self.doc.analysis()
        if self.tool.get() == "erase":
            lines = E.at_cell(a, cell)
            if lines:
                self._edit(self.doc.remove, lines[0], label="erase")
            return
        if self.view.get() != "plan":                    # Iso: a click selects what drew that pixel
            return self._iso_pick(cell)
        self._press_plan(e, cell, a)

    def _iso_pick(self, cell):
        """Iso: a click selects what drew that pixel"""
        if cell is None:
            return
        lines = E.at_cell(self.doc.analysis(), cell, getattr(self, "frac", None))   # (a split cell's piece: 142.58.53)
        self.area = (cell[0], cell[1], cell[0], cell[1])
        if lines and self.sel in lines and cell == getattr(self, "last_click", None):
            self.here = (cell, lines)                   # (the same cell again: the next part there)
            self.select(lines[(lines.index(self.sel) + 1) % len(lines)])
        else:
            self.here = (cell, lines)
            self.select(lines[0] if lines else None)
        self.last_click = cell
        self._fill_add()

    def _press_plan(self, e, cell, a):
        """the Plan view's press: a trace, a route point, a move or an area"""
        ctrl_ = bool(e.state & 0x0004) or (sys.platform == "darwin" and bool(e.state & 0x0008))
        if ctrl_ and self._is_path_part(self.part):     # Ctrl-click with a Tube or Chute chosen: trace its path
            self._trace(cell)
            return
        if ctrl_ and self._route_ctrl():                 # SPEC.md 142.58.43: Ctrl-click lays a route point
            self.route_add(cell)
            return
        if self.shapes.active():                         # the selected shape, edited in place (142.58.29)
            if ctrl_:
                self.shapes.add_point(e)
                return
            i = self.shapes.hit(e)
            if i is not None:
                self.shapes.press(e, i)
                self.drag = {"from": cell, "to": cell, "move": False, "shift": False, "ctrl": False, "shape": True}
                return
        h = self._handle_at(e)                           # a resize handle of the selected floor, wall, goal or hole
        if h:
            rz = self._resizable()
            self.drag = {"from": cell, "to": cell, "move": False, "shift": False, "ctrl": False, "resize": h,
                         "orig": rz[2], "rect": rz[2]}
            return
        w = self._way_at(e) if cell != getattr(self, "last_click", None) else None   # (a route point picked off
        if w:                                                                     # the plan; a repeat click steps)
            if not (w in self._selected() and len(self._selected()) > 1):   # (one of several: they drag together)
                self.select(w)
            self.drag = {"from": cell, "to": cell, "move": True, "shift": False, "ctrl": False}
            return
        movable = self.sel and cell in self._sel_cells() and any(    # (several: any of them, SPEC.md 142.58.57)
            E.coord_slots(self.doc.statement(ln).toks) for ln in self._selected())
        ctrl = bool(e.state & 0x0004) or (sys.platform == "darwin" and bool(e.state & 0x0008))
        self.drag = {"from": cell, "to": cell, "move": bool(movable) and not ctrl, "shift": bool(e.state & 0x0001),
                     "ctrl": ctrl}

    def _motion(self, e):
        if self.occ.dragging():                 # the occluder overlay's rectangle (SPEC.md 142.58.47)
            return self.occ.motion(e)
        d = self.drag
        if not d:
            return
        if d.get("art") is not None:            # SPEC.md 142.58.78: an art dragged in Iso
            return self._art_motion(e)
        if d.get("resize"):
            return self._resize_motion(e)
        if d.get("shape"):
            return self.shapes.motion(e)
        cell = self._cell_at(e)
        if cell is None or cell == d["to"]:
            return
        d["to"] = cell
        if not d["move"]:                        # dragging out an AREA
            fx, fy = d["from"]
            self.area = (min(fx, cell[0]), min(fy, cell[1]), max(fx, cell[0]), max(fy, cell[1]))
            if self.sel:
                self.sel = None
                self._fill_inspector()
        self._draw_plan()

    def _release(self, e):
        if self.occ.dragging():                 # the occluder overlay's click or rectangle (SPEC.md 142.58.47)
            return self.occ.release(e)
        d, self.drag = self.drag, None
        if not d:
            return
        if d.get("art") is not None:            # SPEC.md 142.58.78: dropped where it was let go; not moved and
            ad, self.art_drag = getattr(self, "art_drag", None), None    # already picked, what is under it
            if ad and ad["d"] != (0, 0):
                self.nudge_art(d["art"], *ad["d"])
            elif ad:
                self._redraw()
            elif d["was"]:
                self._iso_pick(d["cell"])
            return
        if d.get("shape"):                      # a shape's handle: dragged, an edit of the draft; pressed and
            moved = bool(self.shapes.drag and self.shapes.drag.get("moved"))   # let go where it was, a CLICK
            self.shapes.release(e)              # (so the same cell clicked again still steps to its next part)
            if moved:
                return
        if d.get("resize"):                     # a resize handle: dragged, a resize; let go where it was, a CLICK
            if d["rect"] != d["orig"]:
                self.resize_sel(d["rect"])
                return
        if d["move"] and d["to"] != d["from"] and len(self._selected()) > 1:     # SPEC.md 142.58.57
            self.move_multi(d["to"][0] - d["from"][0], d["to"][1] - d["from"][1])
        elif d["move"] and d["to"] != d["from"]:
            self.move_sel(d["to"][0] - d["from"][0], d["to"][1] - d["from"][1])
        elif not d["move"] and d["to"] != d["from"]:
            self._fill_inspector()                # an area: it stays selected
            x0, y0, x1, y1 = self.area
            self._msg("Selected %d x %d cells. Choose a part on the left and press Add - or on the right make it "
                      "floor, cut a corner, halve it or lay a diagonal strip - or press Delete to clear what is in "
                      "it." % (x1 - x0 + 1, y1 - y0 + 1))
        else:                                     # a click: select what is there
            cell = d["from"]
            lines = E.at_cell(self.doc.analysis(), cell, getattr(self, "frac", None))
            self.area = (cell[0], cell[1], cell[0], cell[1])
            if lines and d.get("ctrl"):
                self.select(lines[0], add=True)
            elif lines and self.sel in lines and (d["shift"] or cell == getattr(self, "last_click", None)):
                k = (lines.index(self.sel) + 1) % len(lines)     # the same cell again: the next part there
                self.select(lines[k])
                if len(lines) > 1:
                    self._msg("%d of %d here: %s - click again for the next" % (
                        k + 1, len(lines), self._name_of(lines[k])))
            elif lines and self.sel in lines:
                self.select(self.sel)
            else:
                self.select(lines[0] if lines else None)
                if len(lines) > 1:
                    self._msg("1 of %d here: %s - click again for the next, or pick one under its name"
                              % (len(lines), self._name_of(lines[0])))
            self.last_click = cell
            self.here = (cell, lines)
            self._fill_also()
        self._fill_add()
        self._redraw()

    def _hover(self, e):
        g = self._gap_at(e) if self.show_gaps.get() else None
        if g:
            self.readout.config(text="gap band: the %s face of x %d, y %d, %d px wide - %s" % (
                g["side"].upper(), g["cell"][0], g["cell"][1], g["feet"],
                "marked (click to unmark)" if g["marked"] else "click to mark it"))
            return
        if self.view.get() == "iso" and self.occ.hover(e):
            return
        kw = self._kit_words(e)                 # (SPEC.md 142.58.52: the block under the pointer, kit's or own)
        cell = self._cell_at(e)
        if cell is None:
            self.readout.config(text=kw or "")
            return
        a = self.doc.analysis()
        d = a["cells"].get(cell)
        parts = ["x %d, y %d" % cell] + ([kw] if kw else [])
        if d and d["slope"] != (0, 0):
            sx_, sy_ = d["slope"]
            parts.append("rises toward %s" % ("+x" if sx_ > 0 else "-x" if sx_ < 0 else "+y" if sy_ > 0 else "-y"))
        if d:
            parts.append("%s, height %s%s" % ({"field": "shaped floor"}.get(d["kind"], d["kind"]),
                                              ("%g" % d["h"]) if d["slope"] == (0, 0) and d["kind"] != "field" else
                                              "%g to %g" % (d["hmin"], d["hmax"]),
                                              "" if d["surf"] == "normal" else ", " + d["surf"]))
        names = []
        for ln in E.at_cell(a, cell):
            try:
                names.append("%s (line %d)" % (_plain_kind(self.doc.statement(ln)), ln))
            except E.EditError:
                pass
        if names:
            parts.append(("drawn by " if self.view.get() == "iso" else "") + "; ".join(names))
        self.readout.config(text="    ".join(parts))

    def _kit_words(self, e):
        """the Kit overlay's words for the picture pixel under the pointer (SPEC.md 142.58.52), or None"""
        if self.view.get() != "iso" or not self.pic or not getattr(self, "iso_scale", None):
            return None
        kx, ky = self.iso_scale
        return self.kitv.describe_at(int(self.cv.canvasx(e.x) / kx), int(self.cv.canvasy(e.y) / ky))

    def _msg(self, text):
        note, self._note = getattr(self, "_note", ""), ""
        self._status_full = note + text
        self._fit_bar()

    JOB_ORDER = ("pic", "occ", "check", "route")

    def _job_say(self, text, who=None):
        """SPEC.md 142.58.91: the status bar's job message - each RUNNING job's own last stage (WHO: "pic", "occ",
        "check"), never one job's last word left standing while another works; "" with no WHO clears them all"""
        msgs = self.__dict__.setdefault("_job_msgs", {})
        if who is None:
            msgs.clear()
        else:
            msgs[who] = text
        self._job_full = "  |  ".join(msgs[k] for k in self.JOB_ORDER if msgs.get(k))
        self._fit_bar()

    def _job_gone(self):
        """the messages of the jobs that are no longer running taken off the bar (SPEC.md 142.58.91)"""
        msgs = self.__dict__.get("_job_msgs") or {}
        gone = [k for k, j in (("pic", self.pic_job), ("check", self.check_job), ("occ", self.occ_job),
                               ("route", self.route_job))
                if msgs.get(k) and not (j and j.running)]
        if gone:
            for k in gone:
                msgs.pop(k)
            self._job_full = "  |  ".join(msgs[k] for k in self.JOB_ORDER if msgs.get(k))
            self._fit_bar()

    def _fit_bar(self):
        """SPEC.md 142.58.54: the status bar's two messages, each cut with an ellipsis to the room the bar has
        (the running job's at most two fifths of it)"""
        import tkinter.font as tkfont
        f = tkfont.nametofont("TkDefaultFont")
        room = self.sbar.winfo_width() - self.pbar.winfo_reqwidth() - self.cancel_b.winfo_reqwidth() - 40
        room = max(120, room if self.sbar.winfo_width() > 1 else 1000)
        job = " ".join(self._job_full.split())
        jw = min(f.measure(job), int(room * 0.4)) if job else 0
        self.job_l.config(text=_elide(f, job, jw))
        self.status.config(text=_elide(f, " ".join(self._status_full.split()), room - jw))

    def _bar_whole(self):
        """a click on a cut message: the whole of it"""
        from tkinter import messagebox
        whole = "\n\n".join(t for t in (self._status_full, self._job_full) if t)
        if self.status.cget("text").endswith("\u2026") or self.job_l.cget("text").endswith("\u2026"):
            messagebox.showinfo(TITLE, whole, parent=self.root)

    def run(self):
        self.root.mainloop()


HANGS = ("to the ground", "3 units", "2 units", "1.5 units", "1 units", "0.5 units", "0.25 units")

EXPLAIN = [
    # SPEC.md 142.58.62: one of the refusals kept - the part holds a hanging magnet's ceiling in one signed byte
    (r"a hanging magnet on \((-?\d+), (-?\d+)\): its ceiling (-?\d+) px", "the hanging magnet on ({0}, {1}) keeps "
     "its ceiling (a few px over its post's floor) in one byte of the part, -128 to 127 px from the course's base "
     "height, and its post is now too high for that ({2} px). Lower that post's floor, or Undo."),
    (r"the (launch|drop) tube's exit, (\w+) ball[^:]*: (\w+) at \((-?\d+), (-?\d+)\), not a landing on a FLOOR",
     "the tube itself is fine - it is where the ball LANDS. Shot out of the {0} tube's mouth, the {1} ball comes "
     "down on the {2} at ({3}, {4}), and it must land on a floor. For a launch, change its speeds (along x and y "
     "point it at a floor, 'up' sets how high it flies), or raise its Mouth height so it fires from higher up - "
     "over the face of a block it hits now (the Pipe height raises only the pipe, not where the ball comes out); "
     "for a drop, turn the mouth ('Comes out') or change its mouth height; or move the tube so the floor is "
     "where it lands."),
    (r"channel (\w+) has a gate and nothing opens it|channel (\w+)'s (plate|key) opens nothing",
     "a gate and what opens it are a pair: a gate needs a plate or key of its channel, and a plate or key needs "
     "a gate or bridge of its channel. Half a pair only warns (a gate nothing opens stays shut): add the other half "
     "on the same channel (its inspector's Channel)."),
    (r"solid outside 3 \.\. 252|outside 3 \.\.", "it reaches the edge of the course's grid. Keep it at least "
     "3 cells from the edge."),
    (r"past the \d+ px width|footprint", "the course would be wider than its picture. Keep it nearer the rest "
     "of the course, or choose Size 128 on the Course tab."),
    (r"archway's leg", "an archway stands ACROSS a path, and its legs need empty space on both sides of it. "
     "Select a path one or two cells wide with nothing beside it."),
    (r"guard: its shape holds no floor", "a guard rail stands ON a floor's edge: select the floor itself (the "
     "rail goes on its outer edges), not the empty cells beside it."),
    (r"guard( on \([^)]*\))?: the floor in its shape has no open edge", "every edge of that floor is against a wall or more floor, "
     "so there is nothing to rail. To rail an edge between two floors, name its side: add `side +x` (or -x, +y, "
     "-y) to the line."),
    (r"guard( on \([^)]*\))?: the floor in its shape has no edge on its", "the sides you named are all against walls, which close "
     "them already. Name another side, or leave the side off to rail the open edges."),
    (r"beside a see-saw's plate", "a see-saw's plate tilts, so a rail cannot stand beside it: close that side with "
     "a low wall, or leave it open."),
    (r"tube's body cell .* not a WALL", "a tube runs through a wall: its two ends sit on floor and every cell "
     "between them must be wall. Add the wall first."),
    (r"without a KEEP tube", "a windmill sits on the mouth of a Tube (keep): add the tube first, then the "
     "windmill on its in-end."),
    (r"lift's shaft .* not VOID", "a lift rises out of an empty shaft: put it on an empty cell (or a Hole)."),
    (r"a see-saw is \d+ cells (along|across)", "a see-saw is 2, 4 or 6 cells long along the way it tilts "
     "(its pivot sits on a cell edge) and 1 or 2 cells wide. Use Length along and Width across on the right."),
    (r"laid already: a plate lays its own cells", "a seesaw makes its own floor: select empty space for it."),
    (r"hump's .* meets the floor .* off its base", "a hump's rim must be level with the floor around it. Put it "
     "on one flat floor."),
    (r"HALF filled", "a turntable needs exactly half of its cells filled; change its fill on the right."),
    (r"is empty", "the area is empty (zero cells across)."),
    # SPEC.md 142.58.45: the 256 masks - one table for the course, and then one a band (142.52)
    (r"(\d+) occluder masks, over the 256 a 4-byte record's mask byte names", "the course's occluders need {0} "
     "different masks (the 8 x 8 cut-outs that lay a ball behind what stands in front of it), and one table holds "
     "256. Give each band of 16 block rows its own table (masks banded, the button below or the Course tab), or "
     "mark cells no ball realistically reaches `noocclude` (the Iso view's Occluders overlay shows the records and "
     "the cells that need them)."),
    (r"band (\d+) \(block rows (\d+) - (\d+)\) names (\d+) occluder masks, over the 256",
     "even with a mask table a band (masks banded), band {0} - block rows {1} to {2} of the picture - needs {3} "
     "masks, over its 256, and a table a band is as far as the game goes. Mark cells no ball realistically reaches "
     "in that band `noocclude` (the Occluders overlay shows which records they cost), or stand fewer things in "
     "front of each other there."),
    (r"the occluder pass at cell .* over the \d+ a frame's pass may cost", "too many things stand in front of "
     "each other at one spot of the game's picture - usually tall parts close together at different heights. "
     "Move them apart or make the drops between them lower."),
    (r"NO TRAP: from (.*?) an? (\w+) ball cannot reach the (goal|cup) without stranding it.*come to rest at "
     r"\((\d+), (\d+)\)", "a {1} ball that takes a pickup could get stuck: from {0} it gets to the {2} with the "
     "pickup, but if it misses it can stop at cell ({3}, {4}) with no way on and no edge to fall from. Give that "
     "spot a way out (a ramp up, or open floor to roll off), or fill it in."),
    (r"NO TRAP: from the (flag \d+), which names no `ball` .*? an? (\w+) ball cannot reach the (goal|cup)",
     "{0} has no Ball here, so a fall there gives back the ball that touched it - and a {1} ball can get to it "
     "on this course but cannot get from it to the {2}. Set its Ball here to a ball that can make it on from "
     "there (a fall then returns as that ball), or make the way on easier for a {1} ball."),
    (r"NO TRAP: from (.*?) an? (\w+) ball cannot reach the (goal|cup)", "a {1} ball could get stuck: from {0} "
     "there is no way to the {2}, even hopping with Space and taking the course's Speed and Jump pickups. Make the way on easier "
     "there: a rubber or glass ball's hop clears a gap of two cells (a steel ball's, one) and a Jump pickup lets "
     "any ball clear three, so narrow the gap, lower the step, add a ramp or put a Jump pickup before it - or "
     "give that flag or pad a ball that can make it. The violet cells on the plan are where the ball gets to, "
     "the red-edged ones where it cannot get past. This is a WARNING, not a refusal (SPEC.md 142.14.4.1.6): if a "
     "player really can (a trick the check does not try), leave it - the course builds and plays."),
    (r"way \(\d+, \d+\) is on a", "a route point must be on floor."),
    # SPEC.md 142.58.49: the route's warnings (the builder's, never a refusal) - what the autopilot does with a way
    (r"route: way \((-?\d+), (-?\d+)\) is (on|next to) the see-saw", "the autopilot (the route demo's and the "
     "limit's driver) slows the ball as it comes to a route point and counts the point reached about a cell "
     "before it, so a point {2} a see-saw leaves the ball creeping on the plate: the plate tips under it, and the "
     "next stretch may have to climb the plate's raised lip from a standstill. Move the point two cells clear of "
     "the plate (or remove it - the button beside this explanation) so the ball crosses the see-saw at speed."),
    (r"route: the straight line from way \((-?\d+), (-?\d+)\) to way \((-?\d+), (-?\d+)\).* passes over "
     r"\((-?\d+), (-?\d+)\)", "between two route points the autopilot steers straight, and the straight line from "
     "({0}, {1}) to ({2}, {3}) cuts across ({4}, {5}), which has no floor - and rolled with the arrows alone the "
     "ball falls off there. Add a route point on the floor round the gap (select ({0}, {1})'s point and use "
     "Insert after, or Ctrl-click the floor), so each straight stretch stays on floor."),
    (r"route: the (\S+(?: tube)?) of line (\d+) goes in at \((-?\d+), (-?\d+)\)", "a tube takes the ball only "
     "when the ball rolls onto its mouth cell ({2}, {3}), and no route point is on it and no straight stretch "
     "of the route crosses it: the autopilot rolls past it. Put a route point on ({2}, {3}) (the button beside "
     "this explanation adds one after this point)."),
    (r"route: the windmill of line (\d+) is entered through its (\S+) face", "a windmill's doorway is on its "
     "{1} face only, and the ball goes in only when it is pushed into that face. The autopilot steers at the "
     "NEXT route point as soon as it reaches one, and from here that point pulls the ball out of the cell "
     "sideways, so it never presses into the doorway. A route point just past the doorway, straight through "
     "the house (the button beside this explanation adds it), makes the push go in."),
    (r"start .* is not a flat FLOOR", "the start must be on flat floor with no other part on it."),
    (r"NO TRAP: from the", "the softlock check (NO TRAP) found a flag or pad from which a ball, rolling and "
     "hopping as its search does, cannot reach the goal. It is a warning, not a refusal (SPEC.md 142.14.4.1.6): "
     "if a player really can (a jump pickup, a trick the search does not try), leave it. Otherwise connect "
     "that part, or move the flag or pad."),
    (r"its exit mouth .* is not wholly on the face of its last wall \((-?\d+), (-?\d+)\): height (\S+) fits",
     "a DROP tube's (or a raised LAUNCH's) mouth sits on the face of its last wall ({0}, {1}) - its height over "
     "the exit floor, and 9 px tall - and that face is too short to hold it: a Mouth height of {2} is the most it "
     "holds (the button beside this explanation sets it). Or raise the Pipe height (or set it to Automatic; where "
     "the pipe runs through a wall you laid, raise that wall)."),
    (r"its exit mouth .* is not wholly on the face of its last wall", "a DROP tube's (or a raised LAUNCH's) mouth "
     "sits on the face of its last wall (its height over the exit floor, and 9 px tall), and the pipe is too low "
     "to hold it: raise the Pipe height (or set it to Automatic; where the pipe runs through a wall you laid, "
     "raise that wall), or lower the Mouth height."),
    (r"a raised LAUNCH's last wall \((-?\d+), (-?\d+)\) is too low for its mouth", "a raised LAUNCH's mouth sits "
     "on its last wall ({0}, {1}), and the pipe there is lower than the mouth: raise the Pipe height (or set it to "
     "Automatic), or lower the Mouth height."),
    (r"a (DROP|raised LAUNCH)'s mouth must be on the face of the body's last wall", "a {0}'s mouth stands on the "
     "face of the pipe's last block, so the exit cell must be right in front of it along 'Comes out': set Comes "
     "out to the way the last leg runs (or leave it 'along its last leg')."),
    (r"the tube's column hangs nothing", "the tube's Column reaches a depth only over the void (SPEC.md 142.12.3.5): "
     "every cell of this tube's body stands on floor or beside it, so its column already stops there. Set Column "
     "reaches back to the ground, run the tube out over a gap, or raise the Pipe height so the column stops 2 "
     "units over the floor and the ball can pass under it (142.12.3.6)."),
    (r"the tube's `top` makes its body a floor", "the tube's Walkable top makes its pipe a floor the ball lands "
     "and rolls on, which the archway extra does (SPEC.md 142.12.3.7): add `archway` to the course's extras (the "
     "builder does when you tick it), or untick Walkable top."),
    (r"the cell \((\d+), (\d+)\) under a walkable top is not a flat WALL", "a walkable top lies on the tube's "
     "body, and ({0}, {1}) is part of it but is not a flat wall the tube laid - a ramp or a sloped wall the tube "
     "runs through (SPEC.md 142.12.3.7). Move the tube off it, or untick Walkable top."),
    (r"the tube's column stops (\S+) units over the floor at \((\d+), (\d+)\): a ball needs (\d+) units",
     "the tube's column stops {0} units over the floor at ({1}, {2}): too low for the ball to pass under the pipe "
     "(it needs {3}), and a gap it cannot use is not allowed (SPEC.md 142.12.3.6). Raise the Pipe height (or that "
     "leg's) so the gap is {3} units, or make Column reaches deeper - to the floor, or the ground - so it stands "
     "on it."),
    (r"the tube's column stops (\d+) px over the cell \((\d+), (\d+)\), which is not a whole FLAT FLOOR",
     "the tube's column stops short over ({1}, {2}), and the ball could only pass under the pipe there if the cell "
     "were a plain flat floor - it is a ramp, a goal, water or a split cell (SPEC.md 142.12.3.6). Make Column "
     "reaches deep enough to stand on it, or make the cell under the pipe a flat floor."),
    (r"a tube's body takes one height, or one a leg: (\d+) heights for (\d+) legs", "a tube's pipe height is one "
     "for the whole tube, or one for each leg - this one has {1} legs and {0} heights. Set them on the Shapes "
     "tab (Pipe height, and each Leg)."),
    (r"a KEEP exit's next cell \((\d+), (\d+)\) along (\S+) is not a FLOOR", "a KEEP tube lets the ball roll "
     "out onto the floor beyond its end, and ({0}, {1}) - the next cell along {2} - is not floor. Put floor "
     "there, end the tube one cell sooner, or turn its last leg toward the floor."),
    (r"the tube's (IN|OUT) cell \((\d+), (\d+)\) is not a FLOOR", "a tube goes in and comes out on floor: its {0} "
     "end, ({1}, {2}), is not on one. Select a strip from where the ball goes in to where it comes out, both on "
     "floor (the cells between become the tube's body by themselves), or drag that end onto floor on the "
     "Shapes tab."),
    (r"has no clock whose digits lie inside the CGA window", "every finish needs a clock the player can see from "
     "it (the finish flashes its time there): add a Clock (Game, on the left) on a floor tile near the goal."),
    (r"no `music` line", "every course names its song: choose one on the Course tab (Music)."),
    (r"no `target` statement", "every course gives its design time: set Target (30, 60 or 90 s) on the Course tab."),
    (r"float floats nothing", "an overhang (a `float` line) marks the cells of a floor whose edge hangs over "
     "empty space, so that edge is drawn as a thin slab instead of a column down to the ground. This one covers "
     "no floor edge over empty space any more - usually because the floor under it was deleted or moved - so it "
     "changes nothing, and the game's build refuses it. Remove it (the button beside this explanation, or "
     "select it and press Delete), or put a floor back under it."),
    (r"gap bands nothing", "that `gap` line names no face that stands over a gap, so it would change no pixel. "
     "Turn on Gap bands in the Iso view and click the places you want instead; a line left with no mark is "
     "deleted."),
    (r"gap takes whole cells", "a gap band goes on whole cells' faces, never a half or a quarter: name the "
     "whole cell (`gap tile X Y sw`)."),
    (r"too near the edge of the course's picture", "the course would reach past the edge of the game's picture "
     "(the dashed red lines), even at its widest (160 columns). Build toward the bottom-right or top-left of the "
     "plan instead: that is down or up the screen, which has no limit."),
    (r"ramp rate", "a ramp must rise by a whole number of half units on each tile it crosses. Set the high end "
     "to the low end plus 0.5, 1, 1.5 ... times its length."),
    (r"already belongs to the prop", "only one part can stand on a cell. Choose another cell."),
    (r"an archway .* at most 2 cells", "an archway is at most 2 cells each way: select the path's width, "
     "not its length."),
    # the LANE bounds that remain (SPEC.md 142.19.10 item 14, 142.32): what the game's drawing can really not do
    (r"lanes on their own clocks meet", "too many things that keep changing by themselves (windmills, fans, "
     "and the clock's digits) are on one screen together with a clock. At the finish the clock's digits are "
     "drawn all at once, which needs room for all of them in one frame. Move the clock, or a windmill or fan, "
     "further away (about a screen)."),
    (r"two lanes share blocks", "two animated parts are drawn into the same 8 x 8 pixel squares of the picture, "
     "and at least one of them (a windmill, a bumper, a flag, a clock, a sign, a pickup) cannot share its "
     "squares. Move them at least a cell apart."),
    (r"FAST lanes \(rotors\) meet the|FAST lanes in the walk's range", "too many constantly moving parts "
     "(windmills, fans) are near each other: at most 6 on one screen and 8 a little beyond it. Spread them out."),
    (r"rotor pose changes on one step", "windmills in one screen turn too often on the same moment. Give one of "
     "them a different `seed` or `period` on the right."),
    (r"a group lane of \d+ members|an element in \d+ group lanes|a group member of \d+ poses", "too many parts "
     "that share their picture squares overlap in one spot (at most 4 in any 32 x 24 pixel patch). Split the "
     "row or the area into smaller pieces with a cell between them."),
    (r"does not name|`uses ", "it needs an extra the course does not load."),
    (r"no '(course|width|start)' statement", "a course needs a name, a width and a start."),
    (r"HIDDEN", "the player could not see it (it is behind something taller)."),
    (r"unknown statement", "that is not a statement the course language has."),
]


def cell_rects(cells):
    """CELLS as few rectangles (x0, y0, x1, y1 inclusive): runs along x, rows with the same run joined"""
    rows = {}
    for x, y in sorted(set(cells), key=lambda c: (c[1], c[0])):
        r = rows.setdefault(y, [])
        if r and r[-1][1] == x - 1:
            r[-1][1] = x
        else:
            r.append([x, x])
    out, open_ = [], {}
    for y in sorted(rows):
        now = {}
        for a, b in rows[y]:
            k = (a, b)
            if k in open_ and open_[k][3] == y - 1:
                open_[k][3] = y
                now[k] = open_.pop(k)
            else:
                now[k] = [a, y, b, y]
        out += [tuple(v) for v in open_.values()]
        open_ = now
    out += [tuple(v) for v in open_.values()]
    return sorted(out, key=lambda r: (r[1], r[0]))


def iso_frac(a, cell, px, py, meta):
    """SPEC.md 142.58.53: the point (u, v), 0 - 1 each way, of a SPLIT cell under the Iso picture's pixel (PX, PY)
    - the top's projection inverted (bbcourse._top_world: gx - gy = x + 0.5 - X0, gx + gy = 2 (y - Y0 + 0.5 + z))
    at each piece's own height, the first piece the point then falls in; a face pixel (below every top) clamped
    to the cell. None for a cell that is not split"""
    d = a["cells"].get(cell)
    if not d or not d.get("pieces"):
        return None
    zb = a.get("zbase", 0)
    A = px + 0.5 - meta["x0"]
    best = None
    for p in d["pieces"]:
        b = 2 * (py - meta["y0"] + 0.5 + 8 * (p["h"] - zb))
        u = ((A + b) / 2.0 - 16 * cell[0]) / 16.0
        v = ((b - A) / 2.0 - 16 * cell[1]) / 16.0
        f = (min(max(u, 0.0), 0.999), min(max(v, 0.0), 0.999))
        if 0 <= u < 1 and 0 <= v < 1 and E._inside(f, p["poly"]):
            return f
        best = best or f
    return best


def shift_words(dx, dy):
    """SPEC.md 142.58.57: a whole-course shift in the plan's words: '2 cells right and 1 down (x +2, y +1)'"""
    parts = []
    if dx:
        parts.append("%d %s" % (abs(dx), "right" if dx > 0 else "left"))
    if dy:
        parts.append("%d %s" % (abs(dy), "down" if dy > 0 else "up"))
    return "%s cell%s %s (x %+d, y %+d)" % (parts[0].split()[0], "" if parts[0].startswith("1 ") else "s",
                                           " and ".join([parts[0].split(" ", 1)[1]] + parts[1:]), dx, dy)


def _wkey(msg):
    """a warning's words with its file name off the front (the cheap check names the course's path, the full
    check's job its temporary copy)"""
    import re
    m = re.match(r"^.*?(:\d+: .*)$", msg, re.S)
    return m.group(1) if m else msg


def explain(err):
    """the compiler's refusal, with what to do about it in plain words where we know it"""
    import re
    for pat, words in EXPLAIN:
        m = re.search(pat, err)
        if m:
            words = words.format(*m.groups())
            return "%s\n(The compiler said: %s)" % (words[:1].upper() + words[1:], err)
    return err


# SPEC.md 142.58.38: a refusal with an obvious way out - (pattern, the button's words, fix(doc, line, match)
# making the edit, through the window's checked edit) - offered under the problems list when its row is picked
FIXES = [
    (r"float floats nothing", "Remove this overhang (the float)",
     lambda d, ln, m: d.remove(ln, label="remove a float")),
    (r"gap bands nothing", "Remove this gap line", lambda d, ln, m: d.remove(ln, label="remove a gap line")),
    # SPEC.md 142.53.3: an unocclude that takes no pixel now is a NOTE - it does nothing, so removing it changes nothing
    (r"unocclude on line \d+ takes no pixel now", "Remove this unocclude (it does nothing)",
     lambda d, ln, m: d.remove(ln, label="remove an unocclude")),
    # SPEC.md 142.58.62: a rail with nothing to rail is a WARNING - it lays nothing, so removing it changes nothing
    (r"guard( on \(-?\d+, -?\d+\))?: (its shape holds no floor|the floor in its shape has .*nothing to rail)",
     "Remove this guard rail", lambda d, ln, m: d.remove(ln, label="remove a guard rail")),
    # SPEC.md 142.58.41: a mouth the wall's face does not hold - the height the compiler names that it does
    (r"the tube on line \d+: its exit mouth .*: height (\S+) fits;", "Use height {0}",
     lambda d, ln, m: d.set_clause(ln, "height", [m.group(1)], label="lower a tube's mouth")),
    # SPEC.md 142.58.49: the route's warnings - the way named, removed, or a way added after it (in its branch)
    (r"route: way \(-?\d+, -?\d+\) is (on|next to) the see-saw", "Remove this route point",
     lambda d, ln, m: d.remove(ln, label="remove a route point")),
    (r"route: the .* never goes in - put a way on \((-?\d+), (-?\d+)\)", "Add a route point on ({0}, {1})",
     lambda d, ln, m: way_after(d, ln, int(m.group(1)), int(m.group(2)))),
    (r"route: the windmill .* add a way past the doorway at \((-?\d+), (-?\d+)\)", "Add a route point on ({0}, {1})",
     lambda d, ln, m: way_after(d, ln, int(m.group(1)), int(m.group(2)))),
]


def way_after(d, line, x, y):
    """SPEC.md 142.58.49: `way X Y` right after the way on LINE, in that way's branch (a fix's edit)"""
    st = next(s for s in d.statements() if s.line == line)
    br = st.toks[st.toks.index("branch") + 1] if "branch" in st.toks[:-1] else None
    return d.insert("way %d %d%s" % (x, y, " branch %s" % br if br else ""), after=line, label="add a route point")


def masks_banded(d):
    """SPEC.md 142.58.45: `masks banded` written once, after the course's settings (as the Course tab writes it)"""
    sts = d.statements()
    if any(s.kind == "masks" for s in sts):
        return False
    anchor = [s.line for s in sts if s.kind in ("course", "width", "ball", "uses", "strict")]
    d.insert("masks banded", after=anchor[-1] if anchor else 0, label="masks banded")
    return True


# SPEC.md 142.58.45: a refusal of the COURSE (no line of its own) with an obvious way out
WHOLE_FIXES = [
    (r"occluder masks, over the 256 a 4-byte record's mask byte names", "Give each band its own mask table "
     "(masks banded)", lambda d, ln, m: masks_banded(d)),
    # SPEC.md 142.58.62: the compile banded the course itself - the same line written makes it the course's own
    (r"so the compile gave each band its own table", "Write `masks banded` (the course's own)",
     lambda d, ln, m: masks_banded(d)),
]


def fix_for(err, line, doc):
    """the FIXES row for ERR on LINE -> (the button's words, fn(doc) making it) or None"""
    import re
    for pat, label, fn in WHOLE_FIXES:
        m = re.search(pat, err)
        if m:
            return label.format(*m.groups()), (lambda d, fn=fn, m=m: fn(d, line, m) or True)
    if not line:
        line = E._line_of(err)
    if not line:
        return None
    for pat, label, fn in FIXES:
        m = re.search(pat, err)
        if m:
            return label.format(*m.groups()), (lambda d, fn=fn, m=m: fn(d, line, m) or True)
    return None


def noocc_fix(w):
    """SPEC.md 142.53.1: a noocclude warning's (or stale note's) way out -> (the button's words, fn(doc)) taking
    exactly its cells out of its one statement (Doc.noocclude_without), or None for W None"""
    if not w or not w.get("cells") or not w.get("stmt"):
        return None
    cells = [tuple(k) for k in w["cells"]]
    n = len(cells)
    label = ("Remove this noocclude (it does nothing)" if w.get("note") and w.get("all") else
             "Take %s cell%s out of this noocclude" % ("the" if n == 1 else "these %d" % n, "" if n == 1 else "s"))
    return label, (lambda d, ln=w["stmt"], cs=cells: d.noocclude_without(ln, cs) or True)


TRAP_REACH_INK = "#b05cff"     # SPEC.md 142.58.66: NO TRAP's reached cells, their edge, its source
TRAP_EDGE_INK = "#ff3b3b"
TRAP_SRC_INK = "#ffe14d"


def noocc_corners():
    """a cell top's four corners in drawing order (dx, dy): back, right, front, left"""
    return ((0, 0), (1, 0), (1, 1), (0, 1))


def cell_corner(a, cell, dx, dy):
    """the height (units, as written) of CELL's top at corner (DX, DY), 0 or 1 each, from the analysis A: a plane
    through its edge mid-heights (a ramp's corner exactly); a cell with no top (the void) at the lowest
    neighbour's height, else the course's base"""
    d = a["cells"].get(cell)
    if d is None:
        hs = [a["cells"][k]["hmin"] for k in ((cell[0] + i, cell[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
              if k in a["cells"]]
        return min(hs) if hs else a.get("zbase", 0)
    e = d.get("edges") or {}
    if not e:
        return d["h"]
    return e["+x" if dx else "-x"] + e["+y" if dy else "-y"] - d["h"]


def _clip(poly, k, side):
    """the part of polygon POLY where side * (x - y - k) > 0 (one half-plane, Sutherland-Hodgman)"""
    def inside(p):
        return side * (p[0] - p[1] - k) > 0

    def cut(p, q):
        fp, fq = p[0] - p[1] - k, q[0] - q[1] - k
        t = fp / (fp - fq)
        return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        if inside(p):
            out.append(p)
            if not inside(q):
                out.append(cut(p, q))
        elif inside(q):
            out.append(cut(p, q))
    return out


def _photo(tk, img):
    """a Tk image of a PIL one through PNG bytes: Tk 8.6 reads PNG itself, so no ImageTk is needed (Debian
    ships it apart from Pillow)"""
    import base64
    import io
    b = io.BytesIO()
    img.save(b, "PNG")
    return tk.PhotoImage(data=base64.b64encode(b.getvalue()).decode("ascii"))


def _songs():
    try:
        return B.song_names()
    except Exception:
        return []


def _plain_kind(st):
    k, t = st.kind, st.toks
    if k == "prop" and len(t) > 1:
        return E._plain(t[1])
    if k == "surface" and len(t) > 1:
        return "Surface: %s" % t[1]
    if k == "tube" and len(t) > 1:
        return "Tube (%s)" % t[1]
    if k == "pad" and len(t) > 1 and t[1] in E.MATERIALS:
        return "Ball pad: %s" % t[1]
    names = {"floor": "Floor", "wall": "Wall", "hole": "Hole", "goal": "Goal", "float": "Overhang",
             "guard": "Guard rail", "water": "Water", "arch": "Waterfall face", "hump": "Hump", "archway": "Archway",
             "chute": "Chute", "pit": "Pit", "seesaw": "Seesaw", "spring": "Spring", "start": "Start",
             "way": "Route point", "checkpoint": "Flag", "cup": "Cup", "clock": "Clock", "course": "Course name",
             "uses": "Extras loaded", "accept": "Accepted warning", "gap": "Gap band"}
    return names.get(k, k.capitalize())


def main(argv):
    path = argv[0] if argv else None
    App(path).run()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
