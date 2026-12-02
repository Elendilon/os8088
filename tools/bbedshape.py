#!/usr/bin/env python3
"""bbedshape - THE COURSE BUILDER'S SHAPE EDITOR (SPEC.md 141.58.19, 141.58.29): chutes, pits, humps and
tubes (141.28, 141.44, 141.12.3.3) edited in place on the Build tab's plan - a path drawn with handles, a bowl,
a ridge - as a DRAFT until Try it, with the height graph and how each ball rides the shape (bbedjob.py `ride`,
the game's own Physics).

The helpers at the top are the editor's model and import no Tk: the window and the row
(tests/unit/t_bbedit.py) both call them. The editor (`ShapeEditor`) is made by tools/bbedit.py, which hands
it the window (its document, `_edit`, the plan's coordinates, the job runner and the height colours).
"""

import sys

DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
PATHS = ("chute", "tube")      # the shapes drawn and dragged as a path of points (a chute's ways, a tube's IN/vias/OUT)


def _num(t):
    try:
        float(t)
        return True
    except ValueError:
        return False


def _g(v):
    """a height as the course writes it: 4, 4.5, 4.25"""
    return ("%g" % v) if v is not None else None


def _sg(v):
    return (v > 0) - (v < 0)


# ----------------------------------------------------------------------------
# the statements (no Tk)
# ----------------------------------------------------------------------------

def parse(toks):
    """a shape statement's fields, or None: chute {"kind", "width", "prof", "depth", "ways": [[x, y, z|None]]},
    pit {"kind", "x", "y", "z", "radius", "depth", "hole"}, hump {"kind", "x", "y", "z", "along", "n", "open",
    "height"}"""
    t = list(toks)
    k = t[0] if t else None
    try:
        if k == "chute":
            sh = {"kind": k, "width": int(t[1]), "prof": t[2], "depth": 5, "ways": []}
            i = 3
            while i < len(t):
                if t[i] == "depth":
                    sh["depth"] = int(t[i + 1])
                    i += 2
                elif t[i] == "way":
                    z = float(t[i + 3]) if i + 3 < len(t) and _num(t[i + 3]) else None
                    sh["ways"].append([int(t[i + 1]), int(t[i + 2]), z])
                    i += 4 if z is not None else 3
                else:
                    return None
            return sh if len(sh["ways"]) >= 2 else None
        if k == "tube":                         # SPEC.md 141.12.3.3: its IN, vias and OUT as the path's points
            sh = {"kind": k, "sub": t[1], "width": 1, "ways": [[int(t[2]), int(t[3]), None]], "out": None,
                  "speed": None, "height": None, "body": None}
            last = [int(t[4]), int(t[5]), None]
            i = 6
            while i < len(t):
                if t[i] == "via":
                    sh["ways"].append([int(t[i + 1]), int(t[i + 2]), None])
                    i += 3
                elif t[i] == "out":
                    sh["out"] = t[i + 1]
                    i += 2
                elif t[i] == "speed":
                    sh["speed"] = [int(t[i + 1]), int(t[i + 2]), int(t[i + 3])]
                    i += 4
                elif t[i] == "height":
                    sh["height"] = float(t[i + 1])
                    i += 2
                elif t[i] == "body":            # (one height, or one a leg: SPEC.md 141.12.3.5)
                    hs = [float(t[i + 1])]
                    i += 2
                    while i < len(t) and _num(t[i]):
                        hs.append(float(t[i]))
                        i += 1
                    sh["body"] = hs[0]
                    if len(hs) > 1:
                        sh["legs"] = hs
                elif t[i] == "column":
                    sh["column"] = float(t[i + 1])
                    i += 2
                elif t[i] == "top":             # (SPEC.md 141.12.3.7: a walkable top)
                    sh["top"] = True
                    i += 1
                else:
                    return None
            sh["ways"].append(last)
            hs = sh.pop("legs", None)
            if hs is not None:                  # each leg's height on the way it STARTS at, where it changes
                if len(hs) != len(sh["ways"]) - 1:
                    return None
                for k in range(1, len(hs)):
                    sh["ways"][k][2] = hs[k] if hs[k] != hs[k - 1] else None
            return sh
        if k in ("pit", "hump") and t[1:2] == ["rect"]:     # SPEC.md 141.58.76: an AREA pit or hump
            sh = {"kind": k, "rect": [int(v) for v in t[2:6]], "z": float(t[6])}
            if k == "pit":
                sh.update(depth=16, hole=None)
            else:
                sh.update(height=None, open=False)
            i = 7
            while i < len(t):
                if k == "pit" and t[i] == "depth":
                    sh["depth"] = int(t[i + 1])
                    i += 2
                elif k == "pit" and t[i] == "hole":
                    sh["hole"] = 0 if t[i + 1] == "none" else int(t[i + 1])
                    i += 2
                elif k == "hump" and t[i] == "height":
                    sh["height"] = int(t[i + 1])
                    i += 2
                elif k == "hump" and t[i] == "open":
                    sh["open"] = True
                    i += 1
                    if i < len(t) and t[i] in ("x", "y"):
                        sh["open"] = t[i]
                        i += 1
                else:
                    return None
            return sh
        if k == "pit":
            sh = {"kind": k, "x": int(t[1]), "y": int(t[2]), "z": float(t[3]), "radius": 3, "depth": 16, "hole": 1}
            i = 4
            while i + 1 < len(t):
                sh[t[i]] = int(t[i + 1])
                i += 2
            return sh
        if k == "hump":
            sh = {"kind": k, "x": int(t[1]), "y": int(t[2]), "z": float(t[3]), "along": None, "n": 0,
                  "open": False, "height": None}
            i = 4
            while i < len(t):
                if t[i] == "along":
                    sh["along"], sh["n"] = t[i + 1], int(t[i + 2])
                    i += 3
                elif t[i] == "open":
                    sh["open"] = True
                    i += 1
                elif t[i] == "height":
                    sh["height"] = int(t[i + 1])
                    i += 2
                else:
                    return None
            return sh
    except (ValueError, IndexError):
        return None
    return None


def code(sh):
    """the statement for parse()'s fields"""
    if sh["kind"] == "chute":
        out = ["chute", str(sh["width"]), sh["prof"], "depth", str(sh["depth"])]
        for i, (x, y, z) in enumerate(sh["ways"]):
            out += ["way", str(x), str(y)] + ([_g(z if z is not None or i else 0)] if z is not None or not i else [])
        return " ".join(out)
    if sh["kind"] == "tube":
        w = sh["ways"]
        out = "tube %s %d %d %d %d" % (sh["sub"], w[0][0], w[0][1], w[-1][0], w[-1][1])
        out += "".join(" via %d %d" % (x, y) for x, y, _z in w[1:-1])
        if sh.get("out"):
            out += " out %s" % sh["out"]
        if sh["sub"] == "launch":
            out += " speed %d %d %d" % tuple(sh.get("speed") or (0, 0, 0))
            if sh.get("height"):                # SPEC.md 141.12.3.3 (2026-11-23): a RAISED launch's mouth
                out += " height %s" % _g(sh["height"])
        if sh["sub"] == "drop":
            out += " height %s" % _g(sh.get("height") or 2)
        hs = leg_heights(sh)
        if hs is not None:
            out += " body " + (_g(hs[0]) if len(set(hs)) == 1 else " ".join(_g(h) for h in hs))
        if sh.get("column") is not None:
            out += " column %s" % _g(sh["column"])
        if sh.get("top"):
            out += " top"
        return out
    if "rect" in sh:                            # SPEC.md 141.58.76: an AREA pit or hump
        out = "%s rect %d %d %d %d %s" % ((sh["kind"],) + tuple(sh["rect"]) + (_g(sh["z"]),))
        if sh["kind"] == "pit":
            out += " depth %d" % sh["depth"]
            if sh.get("hole") is not None:
                out += " hole %s" % ("none" if sh["hole"] == 0 else sh["hole"])
            return out
        if sh.get("open"):
            out += " open" + (" %s" % sh["open"] if sh["open"] in ("x", "y") else "")
        return out + (" height %d" % sh["height"] if sh.get("height") else "")
    if sh["kind"] == "pit":
        out = "pit %d %d %s radius %d depth %d" % (sh["x"], sh["y"], _g(sh["z"]), sh["radius"], sh["depth"])
        return out + (" hole %d" % sh["hole"] if sh["hole"] != 1 else "")
    out = "hump %d %d %s" % (sh["x"], sh["y"], _g(sh["z"]))
    if sh["along"]:
        out += " along %s %d%s" % (sh["along"], sh["n"], " open" if sh["open"] else "")
    return out + (" height %d" % sh["height"] if sh["height"] else "")


def leg_heights(sh):
    """SPEC.md 141.58.39: a tube's pipe height a LEG, [h1 .. hn] (None: automatic) - its `body` the first leg's,
    and a way's own height (ways[k][2], k >= 1) the leg that STARTS there and every one after it until the next"""
    if sh.get("body") is None:
        return None
    z, out = sh["body"], []
    for k in range(len(sh["ways"]) - 1):
        if k and sh["ways"][k][2] is not None:
            z = sh["ways"][k][2]
        out.append(z)
    return out


def set_leg_height(sh, k, v):
    """the tube SH with leg K's pipe at V and every other leg as it was (an automatic tube's legs all at V
    first) -> the new fields"""
    hs = leg_heights(sh) or [v] * (len(sh["ways"]) - 1)
    hs[k] = v
    w = [list(p) for p in sh["ways"]]
    for j in range(1, len(w)):
        w[j][2] = hs[j] if j < len(hs) and hs[j] != hs[j - 1] else None
    return dict(sh, body=hs[0], ways=w)


def axis_path(ways):
    """SPEC.md 141.58.27: a drafted path made one an axis-legged shape can take - a corner added where two points
    differ along both axes (along x first), a repeated point dropped, and a point in the middle of a straight run
    dropped unless it carries a height of its own (a chute's lip). -> the new ways"""
    out = [list(ways[0])]
    for q in ways[1:]:
        p = out[-1]
        if p[0] != q[0] and p[1] != q[1]:
            out.append([q[0], p[1], None])
        if q[:2] != out[-1][:2]:
            out.append(list(q))
        elif q[2] is not None:
            out[-1][2] = q[2]
    i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if b[2] is None and ((a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1])):
            del out[i]
        else:
            i += 1
    return out


def insert_point(ways, cell):
    """a point added at CELL where it is nearest the path: after the last point when past it, before the first
    when before it, else between the two points of the nearest leg"""
    best = None
    for j, (p, q) in enumerate(zip(ways, ways[1:])):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L2 = float(dx * dx + dy * dy) or 1.0
        t = ((cell[0] - p[0]) * dx + (cell[1] - p[1]) * dy) / L2
        tc = max(0.0, min(1.0, t))
        d = (p[0] + tc * dx - cell[0]) ** 2 + (p[1] + tc * dy - cell[1]) ** 2
        if best is None or d < best[0] - 1e-9:
            best = (d, j, t)
    w = [list(p) for p in ways]
    _d, j, t = best
    if j == len(ways) - 2 and t >= 1:           # (at or past the last point: a new last point)
        w.append([cell[0], cell[1], None])
    elif j == 0 and t <= 0:
        w.insert(0, [cell[0], cell[1], w[0][2]])
        w[1][2] = None if w[1][2] == w[0][2] else w[1][2]
    else:
        w.insert(j + 1, [cell[0], cell[1], None])
    return w


def lip_heights(ways):
    """each way's lip height: its own, else the way before's (141.28.3)"""
    out, z = [], 0.0
    for w in ways:
        z = w[2] if w[2] is not None else z
        out.append(z)
    return out


def drag_way(ways, i, nx, ny):
    """way I moved to (NX, NY), every leg kept on its axis: an END slides along its own leg (it lengthens or
    shortens the chute), an inner corner moves freely and takes its two neighbours' shared coordinate with
    it. -> the new ways (the caller's are not changed)"""
    w = [list(p) for p in ways]
    n = len(w)

    def along_x(a, b):
        return w[a][1] == w[b][1]
    if i in (0, n - 1):
        j = 1 if i == 0 else n - 2
        if along_x(i, j):
            w[i][0] = nx
        else:
            w[i][1] = ny
        return w
    for j in (i - 1, i + 1):
        if along_x(i, j):
            w[j][1] = ny
        else:
            w[j][0] = nx
    w[i][0], w[i][1] = nx, ny
    return w


def add_leg(ways, turn, length=4):
    """a leg added at the far end: turn 'left', 'right' (a new corner, on the plan as drawn: x right, y
    down) or 'straight' (the last leg made longer)"""
    w = [list(p) for p in ways]
    d = (_sg(w[-1][0] - w[-2][0]), _sg(w[-1][1] - w[-2][1]))
    if turn == "straight":
        w[-1][0] += d[0] * length
        w[-1][1] += d[1] * length
        return w
    r = (d[1], -d[0]) if turn == "left" else (-d[1], d[0])
    w.append([w[-1][0] + r[0] * length, w[-1][1] + r[1] * length, None])
    return w


def remove_leg(ways):
    return [list(p) for p in ways[:-1]] if len(ways) > 2 else [list(p) for p in ways]


def reverse(ways):
    """the same chute run the other way: each way's lip as it was, written only where it changes"""
    z = lip_heights(ways)
    w = [[x, y, h] for (x, y, _), h in zip(ways, z)][::-1]
    for i in range(len(w) - 1, 0, -1):
        if w[i][2] == w[i - 1][2]:
            w[i][2] = None
    return w


def new_shape(kind, x, y, z):
    """a shape made from nothing at cell (X, Y) on ground Z: each is the smallest the compiler lays"""
    if kind == "chute":
        return {"kind": kind, "width": 1, "prof": "round", "depth": 5, "ways": [[x, y, z], [x + 6, y, None]]}
    if kind == "tube":                          # (a KEEP tube 4 cells along x: its body the tube lays itself)
        return {"kind": kind, "sub": "keep", "width": 1, "ways": [[x, y, None], [x + 4, y, None]], "out": None,
                "speed": None, "height": None, "body": None}
    if kind == "pit":
        return {"kind": kind, "x": x + 3, "y": y + 3, "z": z, "radius": 3, "depth": 16, "hole": 1}
    return {"kind": kind, "x": x + 1, "y": y + 1, "z": z, "along": None, "n": 0, "open": False, "height": None}


def set_kind(sh, k):
    """the tube SH made a K ("keep", "launch", "drop") tube: a launch given a speed along its last leg, a drop
    the builder's mouth height (2 units) when it has none - marked `mouth_auto`, the builder's and not the
    author's, so a refusal for a mouth its wall's face does not hold fits it (SPEC.md 141.58.41) - and a keep
    none -> the new fields"""
    w = sh["ways"]
    dx, dy = _sg(w[-1][0] - w[-2][0]), _sg(w[-1][1] - w[-2][1])
    new = dict(sh, sub=k)
    if k == "launch" and not sh.get("speed"):
        new["speed"] = [192 * dx, 192 * dy, 300]
    if k == "drop" and not sh.get("height"):
        new["height"] = 2.0
        new["mouth_auto"] = True
    if k == "keep":
        new["height"] = None
        new["mouth_auto"] = False
    return new


def describe(sh):
    if sh["kind"] == "chute":
        n = len(sh["ways"]) - 1
        return "Chute: %d wide, %s, %d leg%s" % (sh["width"], sh["prof"], n, "" if n == 1 else "s")
    if sh["kind"] == "tube":
        n = len(sh["ways"]) - 1
        return "Tube (%s): %d, %d to %d, %d, %d leg%s" % (sh["sub"], sh["ways"][0][0], sh["ways"][0][1],
                                                          sh["ways"][-1][0], sh["ways"][-1][1], n, "" if n == 1 else "s")
    if "rect" in sh:
        x0, y0, x1, y1 = sh["rect"]
        return "%s over %d, %d to %d, %d (%d x %d)" % ("Pit" if sh["kind"] == "pit" else "Hump", x0, y0, x1, y1,
                                                      x1 - x0, y1 - y0)
    if sh["kind"] == "pit":
        return "Pit at %d, %d: radius %d" % (sh["x"], sh["y"], sh["radius"])
    return "Hump at %d, %d%s" % (sh["x"], sh["y"], (", a ridge along %s" % sh["along"]) if sh["along"] else "")


def to_area(sh):
    """SPEC.md 141.58.76: an OLD-form pit or hump as the AREA form over the same cells (bbcourse.area_form, the
    compiler's own rewrite) -> (the new fields, exact), or None"""
    import bbcourse
    af = bbcourse.area_form(code(sh).split())
    if not af:
        return None
    new = parse(af[0])
    return (new, af[1]) if new else None


def rect_drag(rect, i, nx, ny, start=None):
    """an area's handle I dragged to the cell corner (NX, NY): 0 - 3 its corners (x0 y0, x1 y0, x1 y1, x0 y1),
    the far corner held and each side kept 2 - 16 cells; 4 its middle, the area moved by (NX, NY) - START ->
    the new [x0, y0, x1, y1]"""
    x0, y0, x1, y1 = rect
    if i == 4:
        dx, dy = nx - start[0], ny - start[1]
        return [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    lo, hi = 2, 16
    if i in (0, 3):
        x0 = max(x1 - hi, min(x1 - lo, nx))
    else:
        x1 = min(x0 + hi, max(x0 + lo, nx))
    if i in (0, 1):
        y0 = max(y1 - hi, min(y1 - lo, ny))
    else:
        y1 = min(y0 + hi, max(y0 + lo, ny))
    return [x0, y0, x1, y1]


def area_max(sh):
    """the deepest (a pit) or tallest (a hump) SH's area takes, px (bbcourse.field_max; cached) or None"""
    import bbcourse
    x0, y0, x1, y1 = sh["rect"]
    key = (sh["kind"], x1 - x0, y1 - y0, sh.get("hole"), sh.get("open"))
    if key not in _AMAX:
        _AMAX[key] = (bbcourse.pit_depth_max(0, 0, x1 - x0, y1 - y0, sh.get("hole")) if sh["kind"] == "pit" else
                      bbcourse.hump_height_max(0, 0, x1 - x0, y1 - y0, sh.get("open") or False))
    return _AMAX[key]


_AMAX = {}


def fit_area(sh):
    """an area pit or hump after its area changed: a pit's written hole kept under what the area holds, so a
    resize never makes a warning the author did not ask for -> the new fields"""
    if sh["kind"] == "pit" and sh.get("hole"):
        import bbcourse
        hm = bbcourse.pit_hole_max(sh["rect"])
        if sh["hole"] > hm:
            sh = dict(sh, hole=hm if hm else 0)
    return sh


# ----------------------------------------------------------------------------
# the tab
# ----------------------------------------------------------------------------

class ShapeEditor(object):
    """SPEC.md 141.58.29: a chute, pit, hump or tube edited IN PLACE on the Build tab - its handles drawn on the
    plan over the real floors and walls, its form, height graph and ride readout in the inspector, its edits a
    DRAFT until Try it (141.58.27), a refusal in the same tab's banner"""

    def __init__(self, app, tk, ttk, Job, hcolour):
        self.app, self.tk, self.ttk, self.Job, self.hcolour = app, tk, ttk, Job, hcolour
        self.line = None                # the shape statement being edited
        self.sh = None
        self.drag = None
        self.ride_job = None
        self.rides = {}                 # {statement text: the job's answer}
        self.wsel = None                # the selected point (a path's)
        self.draft = None               # the shape as edited, not yet tried (SPEC.md 141.58.27)
        self.form = self.graph = self.ride_t = None

    KINDS = ("chute", "pit", "hump", "tube")

    def load(self, line):
        """the shape on LINE (its draft kept while the same line stays selected) -> its fields, or None"""
        try:
            st = self.app.doc.statement(line)
        except Exception:
            return None
        sh = parse(st.toks) if st.kind in self.KINDS else None
        if sh and sh["kind"] == "tube" and self.app.doc.is_auto_mouth(line):
            sh["mouth_auto"] = True             # (SPEC.md 141.58.41: its mouth height is the builder's)
        if line != self.line:
            self.draft, self.wsel, self.drag = None, None, None
        self.line, self.sh = (line, sh) if sh else (None, None)
        return sh

    def active(self):
        return self.line is not None and self.app.sel == self.line and self.cur() is not None

    def fill(self, body):
        """the inspector's part: the draft bar and the form, the height graph, how each ball rides it"""
        tk, ttk = self.tk, self.ttk
        self.form = ttk.Frame(body)
        self.form.grid(row=0, column=0, columnspan=2, sticky="we")
        ttk.Label(body, text="Height along it", font=("TkDefaultFont", 9, "bold")).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.graph = tk.Canvas(body, width=300, height=110, background="#1b1d22", highlightthickness=0)
        self.graph.grid(row=2, column=0, columnspan=2, sticky="w")
        rb = ttk.Frame(body)
        rb.grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))
        ttk.Label(rb, text="How each ball rides it", font=("TkDefaultFont", 9, "bold")).pack(anchor="w")
        ttk.Button(rb, text="Roll each ball", command=self.run_ride).pack(anchor="w")
        self.ride_t = tk.Text(body, width=36, height=8, wrap="word", font=("TkDefaultFont", 9),
                              background="#f6f6f2", relief="flat")
        self.ride_t.grid(row=4, column=0, columnspan=2, sticky="we")
        self.ride_t.tag_configure("ball", font=("TkDefaultFont", 9, "bold"))
        self.ride_t.tag_configure("bad", foreground="#a01818")
        key = self.app.doc.lines[self.line - 1] if self.line else None
        if key in self.rides:
            self._show_ride(self.rides[key])
        else:
            self._ride_text([("Roll each ball to see how rubber, steel and glass ride it (the game's physics).",
                              None)])
        self._fill_form()
        self._draw_graph(self.cur())

    def refresh(self):
        """after an edit of the draft: the form and graph again, and the plan"""
        if self.form is not None and self.form.winfo_exists():
            self._fill_form()
            self._draw_graph(self.cur())
        self.app._redraw()

    def apply(self, sh, label="edit a shape"):
        """SPEC.md 141.58.27: every edit of the shape goes into the DRAFT - drawn dashed, nothing written or
        compiled - until Try it"""
        if self.line is None:
            return
        self.draft = sh
        self.refresh()

    def cur(self):
        return self.draft or self.sh

    def try_draft(self):
        """the draft written to the course through the window's checked edit (its path made axis-legged first);
        refused, the draft stays, the banner above the plan saying why"""
        d = self.draft
        if not d or self.line is None:
            return
        if d["kind"] in PATHS:
            d = dict(d, ways=axis_path(d["ways"]))
        want = code(d)
        line = self.line
        self.draft = None                       # (the edit refills the inspector: no draft while it does)
        was = self.app.doc.text()
        self.app._edit(self.app.doc.set_statement, line, want, label="edit a %s" % d["kind"])
        try:
            now = self.app.doc.statement(line).code
        except Exception:
            now = None
        if now == want:
            if d.get("mouth_auto") and d["sub"] == "drop":     # SPEC.md 141.58.41: the builder's height, fitted
                self.app.doc.auto_mouth.add(want)               # on a refusal; a typed one never
            elif "mouth_auto" in d:
                self.app.doc.auto_mouth.discard(want)
            self.sh = parse(want.split())
            self.pending = (line, want, d, was, self.app.doc.text())   # (the picture's compile may still refuse
                                                                       # it: picture_refused)
            self.app._msg("The %s is changed (line %d); the picture is checking it..." % (d["kind"], line))
        else:                                   # (an EditError: nothing could be written)
            self.draft = d
            self.app._msg("Not changed: the %s could not be written - the red bar says why; the draft is kept, fix "
                          "it and Try it again, or Discard" % d["kind"])
        self.app._fill_inspector()
        self.app._redraw()

    def picture_refused(self, error, text):
        """the picture's compile (the full rules, a few seconds after Try it) refused the course: when it names the
        line a draft was just tried on, and the course is still that text, the banner says why with an Undo
        (SPEC.md 141.58.62: the edit is KEPT, never undone by the builder) -> True when it said so"""
        pend, self.pending = getattr(self, "pending", None), None
        if not pend:
            return False
        line, want, d, was, tried = pend
        import re
        m = re.search(r":(\d+):", error or "")
        if not m or int(m.group(1)) != line or self.app.doc.text() != text or text != tried:
            return False                # SPEC.md 141.58.38: refused text is not the text the draft made (a later
                                        # edit came first, its picture killed): the undo would take THAT edit
        try:
            if self.app.doc.statement(line).code != want:
                return False
        except Exception:
            return False
        prev = getattr(self.app, "pic_err", None)       # SPEC.md 141.58.38: the course was refused for this very
        if prev and prev[0] == was and prev[1]:         # thing (its line, the same words) before the draft was
            pm = re.search(r":(\d+): (.*)", prev[1])     # tried: not the draft's doing, so it is kept
            if pm and int(pm.group(1)) == line and re.sub(r"-?\d+", "#", pm.group(2)) == re.sub(
                    r"-?\d+", "#", error[m.end():].lstrip()):        # (where it lands may move: the same refusal)
                self.app._msg("The %s is changed, but the course is still refused as it was before: %s" % (
                    d["kind"], self.app_explain(error).split("\n")[0]))
                return False
        # SPEC.md 141.58.62 (the owner, 2026-11-29): never undone behind the author's back - the tried shape STAYS
        # in the course, selected, the banner naming why it cannot be built, with an Undo that takes it back
        self.line = line
        self.app.select(line)
        self.app.undo_mark = (self.app.doc.text(), len(self.app.doc.undo_stack))
        self.app._banner("Kept, but the course cannot be built like this (Undo takes the change back): %s"
                         % self.app_explain(error), keep=True)
        self.app._msg("The %s is in the course but the full check refuses it: change it here and Try it again, "
                      "or Undo" % d["kind"])
        return True

    def picture_ok(self):
        self.pending = None

    @staticmethod
    def app_explain(why):
        try:
            import bbedit
            return bbedit.explain(why)
        except Exception:
            return why

    def discard(self):
        self.draft = None
        self.app._fill_inspector()
        self.app._redraw()

    def _ivar(self, v, lo, hi):
        try:
            return max(lo, min(hi, int(float(v.get()))))
        except (ValueError, self.tk.TclError):
            return None

    def _fvar(self, v):
        try:
            return round(float(v.get()) * 4) / 4.0
        except (ValueError, self.tk.TclError):
            return None

    def _fill_form(self):
        tk, ttk = self.tk, self.ttk
        for w in self.form.winfo_children():
            w.destroy()
        sh = self.cur()
        if not sh:
            return
        self.app.ins_title.config(text="%s%s" % (describe(sh), " - DRAFT" if self.draft else ""))
        row = [0]
        bar = tk.Frame(self.form, background="#fff1cf" if self.draft else "#eef3f7", padx=6, pady=4)
        bar.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 6))
        row[0] = 1
        if self.draft:
            tk.Label(bar, text="Draft: not in the course yet.", background="#fff1cf").pack(anchor="w")
            bb = tk.Frame(bar, background="#fff1cf")
            bb.pack(anchor="w")
            ttk.Button(bb, text="Try it", command=self.try_draft).pack(side="left", padx=(0, 4))
            ttk.Button(bb, text="Discard", command=self.discard).pack(side="left")
        else:
            tk.Label(bar, text="Edits make a draft; Try it puts it in the course. Drag points; Ctrl-click adds one, "
                               "right-click removes one.", background="#eef3f7", wraplength=290,
                     justify="left").pack(side="left")

        def field(label, var, lo, hi, inc=1, cmd=None, width=6):
            ttk.Label(self.form, text=label).grid(row=row[0], column=0, sticky="w", pady=1)
            sb = ttk.Spinbox(self.form, from_=lo, to=hi, increment=inc, width=width, textvariable=var,
                             command=cmd)
            sb.grid(row=row[0], column=1, sticky="w")
            sb.bind("<Return>", lambda e: cmd())
            sb.bind("<FocusOut>", lambda e: cmd())
            row[0] += 1

        def choice(label, var, values, cmd):
            ttk.Label(self.form, text=label).grid(row=row[0], column=0, sticky="w", pady=1)
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=1, sticky="w")
            if len(values) > 2:                 # (three choices: their own row, the inspector is narrow)
                row[0] += 1
                fr.grid(row=row[0], column=0, columnspan=2, sticky="w", padx=(12, 0))
            for v in values:
                ttk.Radiobutton(fr, text=str(v), value=v, variable=var, command=cmd).pack(side="left")
            row[0] += 1
        if sh["kind"] == "chute":
            wv, pv, dv = tk.IntVar(value=sh["width"]), tk.StringVar(value=sh["prof"]), tk.IntVar(value=sh["depth"])
            setw = lambda: self.apply(dict(sh, width=wv.get()), "chute width")       # noqa: E731
            choice("Width (cells)", wv, (1, 2, 3), setw)
            choice("Cross-section", pv, ("round", "bank"), lambda: self.apply(dict(sh, prof=pv.get()), "chute profile"))
            field("Depth (px)", dv, 2, 24, 1,
                  lambda: self._ivar(dv, 2, 24) and self._ivar(dv, 2, 24) != sh["depth"]
                  and self.apply(dict(sh, depth=self._ivar(dv, 2, 24)), "chute depth"))
            ttk.Label(self.form, text="Ways (click one in the list or on the plan)").grid(
                row=row[0], column=0, columnspan=2, sticky="w", pady=(6, 0))
            row[0] += 1
            tv = ttk.Treeview(self.form, columns=("x", "y", "lip"), show="headings", height=min(6, len(sh["ways"])))
            for c_, w_ in (("x", 60), ("y", 60), ("lip", 150)):
                tv.heading(c_, text={"lip": "lip height"}.get(c_, c_))
                tv.column(c_, width=w_, anchor="center")
            zs = lip_heights(sh["ways"])
            for i, (x, y, z) in enumerate(sh["ways"]):
                tv.insert("", "end", iid=str(i), values=(x, y, ("%g" % zs[i]) + ("" if z is not None or not i
                                                                                 else " (level)")))
            tv.grid(row=row[0], column=0, columnspan=2, sticky="we")
            if self.wsel is not None and self.wsel < len(sh["ways"]):
                tv.selection_set(str(self.wsel))
            tv.bind("<<TreeviewSelect>>", lambda e: self._way_picked(tv))
            row[0] += 1
            zv = tk.StringVar(value=("%g" % zs[self.wsel]) if self.wsel is not None and self.wsel < len(zs) else "")
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w", pady=2)
            ttk.Label(fr, text="Selected way's lip").pack(side="left")
            e = ttk.Spinbox(fr, from_=-8, to=60, increment=0.5, width=6, textvariable=zv)
            e.pack(side="left", padx=4)
            ttk.Button(fr, text="Set", width=5, command=lambda: self._set_lip(zv)).pack(side="left")
            ttk.Button(fr, text="Level", width=6, command=lambda: self._set_lip(None)).pack(side="left")
            row[0] += 1
            ttk.Label(self.form, text="A lip on a later way makes the leg before it a slope.", foreground="#555",
                      wraplength=330).grid(row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w", pady=(6, 0))
            ttk.Label(fr, text="Add a leg at the end:").pack(side="left")
            row[0] += 1
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w")
            for txt, t in (("Turn left", "left"), ("Straight on", "straight"), ("Turn right", "right")):
                ttk.Button(fr, text=txt, command=lambda t=t: self.apply(dict(sh, ways=add_leg(sh["ways"], t)),
                                                                         "add a leg")).pack(side="left")
            row[0] += 1
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w")
            ttk.Button(fr, text="Remove the last leg",
                       command=lambda: self.apply(dict(sh, ways=remove_leg(sh["ways"])), "remove a leg")).pack(side="left")
            ttk.Button(fr, text="Run it the other way",
                       command=lambda: self.apply(dict(sh, ways=reverse(sh["ways"])), "reverse the chute")).pack(side="left")
            row[0] += 1
        elif sh["kind"] == "tube":
            kv = tk.StringVar(value=sh["sub"])

            def setk():
                k = kv.get()
                if k != sh["sub"]:
                    self.apply(set_kind(sh, k), "tube kind")
            choice("Kind", kv, ("keep", "launch", "drop"), setk)
            ov = tk.StringVar(value=sh.get("out") or "along its last leg")
            ttk.Label(self.form, text="Comes out").grid(row=row[0], column=0, sticky="w", pady=1)
            cb = ttk.Combobox(self.form, values=("along its last leg", "+x", "-x", "+y", "-y"), textvariable=ov,
                              state="readonly", width=16)
            cb.grid(row=row[0], column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", lambda e: self.apply(
                dict(sh, out=None if ov.get().startswith("along") else ov.get()), "tube exit"))
            row[0] += 1
            if sh["sub"] == "drop":
                hv = tk.StringVar(value=_g(sh.get("height") or 2))
                field("Mouth height", hv, 1, 12, 0.5,
                      lambda: self._fvar(hv) is not None and self._fvar(hv) != sh.get("height")
                      and self.apply(dict(sh, height=self._fvar(hv), mouth_auto=False), "drop height"))
            if sh["sub"] == "launch":
                sp = sh.get("speed") or [0, 0, 0]
                svs = [tk.StringVar(value=str(v)) for v in sp]

                def sets():
                    try:
                        v = [int(float(x.get())) for x in svs]
                    except ValueError:
                        return
                    if v != list(sp):
                        self.apply(dict(sh, speed=v), "launch speed")
                for k_, (lab, lo, hi) in enumerate((("Speed along x", -512, 512), ("Speed along y", -512, 512),
                                                    ("Speed up", 0, 600))):
                    field(lab, svs[k_], lo, hi, 16, sets)
                # SPEC.md 141.12.3.3 (2026-11-23): a RAISED launch - its mouth, where the flight starts, that many
                # units over the exit floor, on the last wall's face as a drop's; blank fires from the floor
                mv = tk.StringVar(value=_g(sh["height"]) if sh.get("height") else "")

                def setm():
                    v = self._fvar(mv) if mv.get().strip() else None
                    if v is not None and v < 1:
                        v = None
                    if v != sh.get("height"):
                        self.apply(dict(sh, height=v, mouth_auto=False), "launch mouth height")
                field("Mouth height", mv, 1, 12, 0.5, setm)
                ttk.Label(self.form, text=("blank: fires from the exit floor; a height raises the mouth that many "
                                           "units over it, on the face of the last wall (the pipe is laid tall "
                                           "enough for it)"), wraplength=290, foreground="#555").grid(
                    row=row[0], column=0, columnspan=2, sticky="w")
                row[0] += 1
            bv = tk.StringVar(value=_g(sh["body"]) if sh.get("body") is not None else "")
            hs = leg_heights(sh)
            ttk.Label(self.form, text="Pipe height" if not hs or len(set(hs)) == 1 else "Every leg at").grid(
                row=row[0], column=0, sticky="w", pady=1)
            pf = ttk.Frame(self.form)
            pf.grid(row=row[0], column=1, sticky="w")
            sbp = ttk.Spinbox(pf, from_=-8, to=60, increment=0.5, width=6, textvariable=bv)
            sbp.pack(side="left")

            def setb():                         # (every leg at it: the legs' own heights cleared)
                v = self._fvar(bv)
                if v is not None and (v != sh.get("body") or len(set(hs or [v])) > 1):
                    self.apply(dict(sh, body=v, ways=[[x, y, None] for x, y, _z in sh["ways"]]), "pipe height")
            sbp.configure(command=setb)
            sbp.bind("<Return>", lambda e: setb())
            ttk.Button(pf, text="Automatic", command=lambda: self.apply(dict(sh, body=None), "pipe height")).pack(
                side="left", padx=2)
            row[0] += 1
            ttk.Label(self.form, text=("the pipe's top, in units (blank: automatic - one over the higher end, a "
                                       "drop's or a raised launch's just high enough for its mouth; it does not "
                                       "move where the ball comes out - the Mouth height does)"
                                       if sh.get("body") is None else
                                       "the pipe's top, in units; each leg can have its own"), wraplength=290,
                      foreground="#555").grid(row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            w_ = sh["ways"]                     # SPEC.md 141.58.39: a height a LEG (the riser joins a change)
            for k in range(len(w_) - 1):
                lv = tk.StringVar(value=_g(hs[k]) if hs else "")
                lf = ttk.Frame(self.form)       # (across both columns: in the first, its cells pushed every
                lf.grid(row=row[0], column=0, columnspan=2, sticky="w", pady=1)    # control off the side, 141.58.54)
                ttk.Label(lf, text="  Leg %d (%d, %d to %d, %d)" % (k + 1, w_[k][0], w_[k][1], w_[k + 1][0],
                                                                  w_[k + 1][1])).pack(side="left")
                sl = ttk.Spinbox(lf, from_=-8, to=60, increment=0.5, width=6, textvariable=lv)
                sl.pack(side="left", padx=(6, 0))

                def setl(k=k, lv=lv):
                    v = self._fvar(lv)
                    if v is not None and (hs is None or v != hs[k]):
                        self.apply(set_leg_height(sh, k, v), "leg %d's pipe height" % (k + 1))
                sl.configure(command=setl)
                sl.bind("<Return>", lambda e, f_=setl: f_())
                row[0] += 1
            cv = tk.StringVar(value="ground" if sh.get("column") is None else "depth")
            dv = tk.StringVar(value=_g(sh.get("column") or 1.0))
            ttk.Label(self.form, text="Column reaches").grid(row=row[0], column=0, sticky="w", pady=1)
            cf = ttk.Frame(self.form)
            cf.grid(row=row[0], column=1, sticky="w")

            def setc():
                if cv.get() == "ground":
                    if sh.get("column") is not None:
                        self.apply(dict(sh, column=None), "column")
                    return
                v = self._fvar(dv)
                if v is not None:
                    v = max(0.25, min(3.0, v))
                    if v != sh.get("column"):
                        self.apply(dict(sh, column=v), "column")
            ttk.Radiobutton(cf, text="the ground", value="ground", variable=cv, command=setc).pack(side="left")
            ttk.Radiobutton(cf, text="depth", value="depth", variable=cv, command=setc).pack(side="left")
            sc = ttk.Spinbox(cf, from_=0.25, to=3, increment=0.25, width=4, textvariable=dv,
                             command=lambda: (cv.set("depth"), setc()))
            sc.pack(side="left")
            sc.bind("<Return>", lambda e: (cv.set("depth"), setc()))
            row[0] += 1
            ttk.Label(self.form, text="over the void, the column hangs that many units under the pipe (like "
                                      "`float ... thick`). Over a floor it stands on it unless it stops at least 2 "
                                      "units above it: then the ball passes UNDER the pipe (the course loads the "
                                      "archway extra for it); stopping closer than 2 units is refused",
                      wraplength=290, foreground="#555").grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            tv = tk.BooleanVar(value=bool(sh.get("top")))     # SPEC.md 141.12.3.7: a walkable top
            ttk.Checkbutton(self.form, text="Walkable top: the ball lands and rolls on the pipe (and passes under "
                                            "it where the column leaves room)", variable=tv,
                            command=lambda: self.apply(dict(sh, top=tv.get() or None), "walkable top")).grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            ttk.Label(self.form, text="Points: 1 is where the ball goes in, %d where it comes out; drag them on "
                                      "the plan (an end slides along its leg)." % len(sh["ways"]),
                      wraplength=290, foreground="#555").grid(row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w", pady=(6, 0))
            ttk.Label(fr, text="Add a leg at the end:").pack(side="left")
            row[0] += 1
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=0, columnspan=2, sticky="w")
            for txt, t_ in (("Turn left", "left"), ("Straight on", "straight"), ("Turn right", "right")):
                ttk.Button(fr, text=txt, command=lambda t_=t_: self.apply(dict(sh, ways=add_leg(sh["ways"], t_, 3)),
                                                                           "add a leg")).pack(side="left")
            row[0] += 1
            ttk.Button(self.form, text="Remove the last leg", command=lambda: self.apply(
                dict(sh, ways=remove_leg(sh["ways"])), "remove a leg")).grid(row=row[0], column=0, sticky="w")
            row[0] += 1
        elif "rect" in sh:
            self._area_form(sh, field, row)
        elif sh["kind"] == "pit":
            vs = {k: tk.StringVar(value=_g(sh[k]) if k == "z" else str(sh[k]))
                  for k in ("z", "radius", "depth", "hole")}

            def setp(k, lo, hi):
                def f_():
                    v = self._fvar(vs[k]) if k == "z" else self._ivar(vs[k], lo, hi)
                    if v is not None and v != sh[k]:
                        self.apply(dict(sh, **{k: v}), "pit %s" % k)
                return f_
            field("Lip height", vs["z"], -8, 60, 0.5, setp("z", 0, 0))
            field("Radius (1 - 8)", vs["radius"], 1, 8, 1, setp("radius", 1, 8))
            field("Depth (px)", vs["depth"], 1, 60, 1, setp("depth", 1, 60))
            field("Hole (0 - 7)", vs["hole"], 0, 7, 1, setp("hole", 0, 7))
            self._convert_row(sh, row)
        else:
            vs = {"z": tk.StringVar(value=_g(sh["z"])), "height": tk.StringVar(value=str(sh["height"] or 8)),
                  "n": tk.StringVar(value=str(sh["n"] or 3))}
            av = tk.StringVar(value=sh["along"] or "dome")
            ov = tk.BooleanVar(value=sh["open"])

            def seth():
                n = self._ivar(vs["n"], 1, 14) or 3
                new = dict(sh, z=self._fvar(vs["z"]) if self._fvar(vs["z"]) is not None else sh["z"],
                           height=self._ivar(vs["height"], 1, 60), along=None if av.get() == "dome" else av.get(),
                           n=0 if av.get() == "dome" else n, open=ov.get() and av.get() != "dome")
                if new["height"] == 8 and not sh["height"]:
                    new["height"] = None
                if code(new) != code(sh):
                    self.apply(new, "edit the hump")
            choice("Shape", av, ("dome", "x", "y"), seth)
            field("Ridge length", vs["n"], 1, 14, 1, seth)
            ttk.Checkbutton(self.form, text="Open ends (no caps)", variable=ov, command=seth).grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
            field("Base height", vs["z"], -8, 60, 0.5, seth)
            field("Height (px)", vs["height"], 1, 60, 1, seth)
            self._convert_row(sh, row)

    def _convert_row(self, sh, row):
        """SPEC.md 141.58.76: an OLD-form pit or hump - a point and a radius or axis - offers to become an AREA one
        over the same cells, which its corners then resize"""
        conv = to_area(sh)
        if not conv:
            return
        new, exact = conv
        ttk = self.ttk
        ttk.Button(self.form, text="Make it an area %s (resizable)" % sh["kind"],
                   command=lambda: self.apply(new, "make it an area %s" % sh["kind"])).grid(
            row=row[0], column=0, columnspan=2, sticky="w", pady=(6, 0))
        row[0] += 1
        ttk.Label(self.form, text="the same cells and the same %s%s; then drag its corners on the plan to resize "
                                  "it, and Try it" % ("bowl" if sh["kind"] == "pit" else "hump",
                                                      "" if exact else " (but its square hole becomes round: the "
                                                      "corner cells of a hole of 2 or more turn to bowl)"),
                  wraplength=290, foreground="#555").grid(row=row[0], column=0, columnspan=2, sticky="w")
        row[0] += 1

    def _area_form(self, sh, field, row):
        """SPEC.md 141.58.76: an AREA pit's or hump's inspector - its area's four numbers, its lip or base, its
        depth or height TYPED (Return puts it in the draft) with the most its area takes beside it, a pit's hole,
        a hump's open ends"""
        tk, ttk = self.tk, self.ttk
        x0, y0, x1, y1 = sh["rect"]
        rv = [tk.StringVar(value=str(v)) for v in sh["rect"]]

        def setr():
            try:
                r = [int(float(v.get())) for v in rv]
            except ValueError:
                return
            if r != list(sh["rect"]):
                if not (2 <= r[2] - r[0] <= 16 and 2 <= r[3] - r[1] <= 16):
                    self.app._msg("An area %s is 2 to 16 cells along each side" % sh["kind"])
                    return
                self.apply(fit_area(dict(sh, rect=r)), "resize the %s" % sh["kind"])
        for lab, a, b in (("From (x, y)", 0, 1), ("To (x, y)", 2, 3)):
            ttk.Label(self.form, text=lab).grid(row=row[0], column=0, sticky="w", pady=1)
            fr = ttk.Frame(self.form)
            fr.grid(row=row[0], column=1, sticky="w")
            for k in (a, b):
                sb = ttk.Spinbox(fr, from_=-999, to=999, width=4, textvariable=rv[k], command=setr)
                sb.pack(side="left", padx=(0, 4))
                sb.bind("<Return>", lambda e: setr())
            row[0] += 1
        ttk.Label(self.form, text="%d x %d cells (To is the cell corner past the last cell); it runs along %s. "
                                  "Drag its corners on the plan to resize it, its middle to move it"
                                  % (x1 - x0, y1 - y0, "x" if x1 - x0 > y1 - y0 else "y" if y1 - y0 > x1 - x0
                                     else "both (round)"), wraplength=290, foreground="#555").grid(
            row=row[0], column=0, columnspan=2, sticky="w")
        row[0] += 1
        zv = tk.StringVar(value=_g(sh["z"]))
        field("Lip height" if sh["kind"] == "pit" else "Base height", zv, -8, 60, 0.5,
              lambda: self._fvar(zv) is not None and self._fvar(zv) != sh["z"]
              and self.apply(dict(sh, z=self._fvar(zv)), "%s height" % sh["kind"]))
        key = "depth" if sh["kind"] == "pit" else "height"
        mx = area_max(sh)
        cur = sh[key] if sh.get(key) else 6
        dv = tk.StringVar(value=str(cur))

        def setd():
            v = self._ivar(dv, 1, 60)
            if v is not None and v != cur:
                self.apply(dict(sh, **{key: v}), "%s %s" % (sh["kind"], key))
        ttk.Label(self.form, text="Depth (px)" if key == "depth" else "Height (px)").grid(
            row=row[0], column=0, sticky="w", pady=1)
        fr = ttk.Frame(self.form)
        fr.grid(row=row[0], column=1, sticky="w")
        sb = ttk.Spinbox(fr, from_=1, to=60, increment=1, width=5, textvariable=dv, command=setd)
        sb.pack(side="left")
        sb.bind("<Return>", lambda e: setd())
        sb.bind("<FocusOut>", lambda e: setd())
        self.dmax_l = ttk.Label(fr, text="max %s px" % mx if mx else "", foreground="#555")
        self.dmax_l.pack(side="left", padx=(6, 0))
        row[0] += 1
        if mx and cur > mx:
            ttk.Label(self.form, text="%d px is more than this area takes: it is laid %d px deep%s. Make the area "
                                      "bigger, or the %s %s" % (cur, mx, "" if key == "depth" else " (high)",
                                                               key, "shallower" if key == "depth" else "lower"),
                      wraplength=290, foreground="#a01818").grid(row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
        if sh["kind"] == "pit":
            import bbcourse
            hm = bbcourse.pit_hole_max(sh["rect"])
            vals = ["none"] + [str(k) for k in range(1, hm + 1)]
            hcur = sh.get("hole")
            hv = tk.StringVar(value=("1" if hm else "none") if hcur is None else ("none" if hcur == 0 else str(hcur)))

            def seth(e=None):
                v = hv.get()
                h = 0 if v == "none" else int(v) if v.isdigit() else None
                if h is None:
                    return
                new = None if h == 1 else h
                if new != hcur:
                    self.apply(dict(sh, hole=new), "pit hole")
            ttk.Label(self.form, text="Hole").grid(row=row[0], column=0, sticky="w", pady=1)
            cb = ttk.Combobox(self.form, values=vals, textvariable=hv, width=6, state="readonly")
            cb.grid(row=row[0], column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", seth)
            row[0] += 1
            ttk.Label(self.form, text="the hole at the bottom the ball falls through (its reach in cells from the "
                                      "middle), or none: a bowl", wraplength=290, foreground="#555").grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
        else:
            w, h = x1 - x0, y1 - y0
            vals = ["no"] + (["along x", "along y"] if w == h else ["yes"])
            o = sh.get("open")
            ov = tk.StringVar(value="no" if not o else ("along %s" % o if w == h else "yes"))

            def seto(e=None):
                v = ov.get()
                new = False if v == "no" else v.split()[-1] if v.startswith("along") else True
                if new != o:
                    self.apply(dict(sh, open=new), "hump ends")
            ttk.Label(self.form, text="Open ends").grid(row=row[0], column=0, sticky="w", pady=1)
            cb = ttk.Combobox(self.form, values=vals, textvariable=ov, width=8, state="readonly")
            cb.grid(row=row[0], column=1, sticky="w")
            cb.bind("<<ComboboxSelected>>", seto)
            row[0] += 1
            ttk.Label(self.form, text="open: its two ends cut square (no round caps) - they must meet a wall or "
                                      "the void", wraplength=290, foreground="#555").grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1
        # SPEC.md 141.58.83: Hangs down, as a floor's - its own `float <rect>` statement, written at once (not a
        # draft: the pit or hump itself is unchanged by it)
        app = self.app
        st = app.doc.statement(app.sel) if app.sel else None
        if st is not None and st.kind == sh["kind"] and st.toks[1:2] == ["rect"]:
            hangs = getattr(sys.modules.get(type(app).__module__), "HANGS", ())
            hv2 = tk.StringVar(value=app._hang_label(st))
            ttk.Label(self.form, text="Hangs down").grid(row=row[0], column=0, sticky="w", pady=1)
            hc = ttk.Combobox(self.form, values=hangs, textvariable=hv2, width=13)
            hc.grid(row=row[0], column=1, sticky="w")
            hc.bind("<<ComboboxSelected>>", lambda e: app.set_hang(hv2.get()))
            hc.bind("<Return>", lambda e: app.set_hang(hv2.get()))
            row[0] += 1
            ttk.Label(self.form, text="how far its sides hang under it: to the ground, or so many units (written "
                                      "at once, a float line of its own)", wraplength=290, foreground="#555").grid(
                row=row[0], column=0, columnspan=2, sticky="w")
            row[0] += 1

    def _way_picked(self, tv):
        s = tv.selection()
        self.wsel = int(s[0]) if s else None
        self.app._redraw()

    def _set_lip(self, zv):
        sh, i = self.cur(), self.wsel
        if not sh or sh["kind"] != "chute" or i is None:
            self.app._msg("Select a way first (in the list, or click its handle)")
            return
        z = None if zv is None else self._fvar(zv)
        if zv is not None and z is None:
            return
        if i == 0 and z is None:
            self.app._msg("The first way always names the lip's height")
            return
        w = [list(p) for p in sh["ways"]]
        w[i][2] = z
        self.apply(dict(sh, ways=w), "set a lip height")

    # -- the plan -----------------------------------------------------------
    # -- the plan ---------------------------------------------------------------
    def _pt(self, x, y, centre):
        k = 0.5 if centre else 0.0
        return self.app._cpx(x + k, y + k)

    def _handles(self, sh):
        """[(index, x, y, centre)]: the draggable points"""
        if sh["kind"] in PATHS:
            c = sh["width"] != 2
            return [(i, w[0], w[1], c) for i, w in enumerate(sh["ways"])]
        if "rect" in sh:                        # SPEC.md 141.58.76: its four corners and its middle
            x0, y0, x1, y1 = sh["rect"]
            return [(0, x0, y0, False), (1, x1, y0, False), (2, x1, y1, False), (3, x0, y1, False),
                    (4, (x0 + x1) / 2.0, (y0 + y1) / 2.0, False)]
        return [(0, sh["x"], sh["y"], False)]

    def draw(self, c):
        """the shape's path, bowl or ridge and its numbered handles, over the plan (the draft dashed orange, the
        path Try it will lay)"""
        sh = self.drag["sh"] if self.drag else self.cur()
        if not sh:
            return
        s = self._scale()
        hs = self._handles(sh)
        if sh["kind"] in PATHS:
            pts = [self._pt(x, y, ctr) for _, x, y, ctr in hs]
            if self.draft or self.drag:
                fin = [self._pt(w[0], w[1], sh["width"] != 2) for w in axis_path(sh["ways"])]
                c.create_line(*[v for p in fin for v in p], fill="#ff9f1c", width=3, dash=(6, 4))
            else:
                c.create_line(*[v for p in pts for v in p], fill="#29e6ff", width=3, capstyle="round",
                              joinstyle="round")
        elif "rect" in sh:
            self._draw_area(c, sh, s)
        elif sh["kind"] == "pit":
            cx_, cy_ = self._pt(sh["x"], sh["y"], False)
            r = sh["radius"] * s
            c.create_oval(cx_ - r, cy_ - r, cx_ + r, cy_ + r, outline="#ff9f1c" if self.draft else "#29e6ff", width=2)
            if sh["hole"]:
                q = sh["hole"] * s
                c.create_rectangle(cx_ - q, cy_ - q, cx_ + q, cy_ + q, outline="#ff6b6b", width=2, dash=(3, 2))
        else:
            cx_, cy_ = self._pt(sh["x"], sh["y"], False)
            n = sh["n"] or 0
            ex, ey = (n * s, 0) if sh["along"] == "x" else (0, n * s) if sh["along"] == "y" else (0, 0)
            c.create_line(cx_, cy_, cx_ + ex, cy_ + ey, fill="#ff9f1c" if self.draft else "#29e6ff", width=4,
                          capstyle="round")
        for i, x, y, ctr in hs:
            px, py = self._pt(x, y, ctr)
            on = i == self.wsel and sh["kind"] in PATHS
            c.create_oval(px - 9, py - 9, px + 9, py + 9, fill="#ffd54f" if on else "#29e6ff", outline="#111")
            c.create_text(px, py, text="+" if "rect" in sh and i == 4 else str(i + 1), fill="#111",
                          font=("TkDefaultFont", 8, "bold"))

    def _draw_area(self, c, sh, s):
        """an AREA pit or hump on the plan: its area, its core (the crest or the bottom), a pit's hole cells"""
        import bbcourse
        col = "#ff9f1c" if self.draft or self.drag else "#29e6ff"
        x0, y0, x1, y1 = sh["rect"]
        ax, ay = self._pt(x0, y0, False)
        bx, by = self._pt(x1, y1, False)
        c.create_rectangle(ax, ay, bx, by, outline=col, width=2, dash=(6, 4) if self.draft or self.drag else ())
        R, core = bbcourse.field_core(tuple(sh["rect"]), sh.get("open") if sh["kind"] == "hump" else False)
        p0 = self._pt(core[0] / 16.0, core[1] / 16.0, False)
        p1 = self._pt(core[2] / 16.0, core[3] / 16.0, False)
        c.create_line(p0[0], p0[1], p1[0] + (1 if p0 == p1 else 0), p1[1], fill=col, width=4, capstyle="round")
        if sh["kind"] == "pit":
            hm = bbcourse.pit_hole_max(sh["rect"])
            h = min(hm, 1 if sh.get("hole") is None else sh["hole"])
            if h:
                for wx in range(x0, x1):
                    for wy in range(y0, y1):
                        if bbcourse._core_d(16 * wx + 8, 16 * wy + 8, core) < 16 * h:
                            qa, qb = self._pt(wx, wy, False), self._pt(wx + 1, wy + 1, False)
                            c.create_rectangle(qa[0] + 2, qa[1] + 2, qb[0] - 2, qb[1] - 2, outline="#ff6b6b",
                                               width=2, dash=(3, 2))

    def _draw_graph(self, sh):
        g = self.graph
        g.delete("all")
        Wg, Hg = 300, 110
        if sh["kind"] == "tube" and leg_heights(sh):  # SPEC.md 141.58.39: the pipe's top leg by leg, its column
            ws, hs = sh["ways"], leg_heights(sh)
            dist = [0]
            for p, q in zip(ws, ws[1:]):
                dist.append(dist[-1] + abs(q[0] - p[0]) + abs(q[1] - p[1]))
            col = sh.get("column")
            lo, hi = min(hs) - (col if col is not None else 1.0) - 0.5, max(hs) + 0.5
            L = float(dist[-1] or 1)
            X = lambda d: 30 + d / L * (Wg - 45)                    # noqa: E731
            Y = lambda z: Hg - 18 - (z - lo) / (hi - lo) * (Hg - 30)   # noqa: E731
            top = []
            for k, h in enumerate(hs):
                top += [X(dist[k]), Y(h), X(dist[k + 1]), Y(h)]
            g.create_line(*top, fill="#9fd3ff", width=2)
            if col is not None:
                g.create_line(*[v if j % 2 == 0 else v + (Y(0) - Y(col)) for j, v in enumerate(top)],
                              fill="#7aa7ff", width=2, dash=(4, 2))
            for i, d in enumerate(dist):
                g.create_text(X(d), Hg - 8, text=str(i + 1), fill="#ccc", font=("TkDefaultFont", 7))
            g.create_text(4, Y(hi - 0.5), anchor="w", text="%g" % (hi - 0.5), fill="#ccc", font=("TkDefaultFont", 7))
            g.create_text(Wg - 4, 8, anchor="ne", fill="#ccc", font=("TkDefaultFont", 7),
                          text="pipe top (cyan)%s, units; %g cells" % (
                              ", column's foot (blue): over a floor 2 units or more under it the ball passes "
                              "under" if col is not None else "; its column reaches "
                              "the ground", L))
            return
        if sh["kind"] == "tube":
            g.create_text(8, 8, anchor="nw", fill="#ccc", width=Wg - 16, text=(
                "In at 1, out at %d. The cells between are its body: the tube lays them as walls itself, its "
                "pipe on top. Both ends on floor; a KEEP rolls out onto the floor beyond %d." % (
                    len(sh["ways"]), len(sh["ways"]))))
            return
        if sh["kind"] == "chute":
            ws = sh["ways"]
            zs = lip_heights(ws)
            dist = [0]
            for p, q in zip(ws, ws[1:]):
                dist.append(dist[-1] + abs(q[0] - p[0]) + abs(q[1] - p[1]))
            bot = [z - sh["depth"] / 8.0 for z in zs]
            lo, hi = min(bot) - 0.5, max(zs) + 0.5
            L = float(dist[-1] or 1)
            X = lambda d: 30 + d / L * (Wg - 45)                    # noqa: E731
            Y = lambda z: Hg - 18 - (z - lo) / (hi - lo) * (Hg - 30)   # noqa: E731
            g.create_line(*[v for d, z in zip(dist, zs) for v in (X(d), Y(z))], fill="#7ee081", width=2)
            g.create_line(*[v for d, z in zip(dist, bot) for v in (X(d), Y(z))], fill="#7aa7ff", width=2, dash=(4, 2))
            for i, (d, z) in enumerate(zip(dist, zs)):
                g.create_oval(X(d) - 3, Y(z) - 3, X(d) + 3, Y(z) + 3, fill="#ffd54f" if i == self.wsel else "#7ee081")
                g.create_text(X(d), Hg - 8, text=str(i + 1), fill="#ccc", font=("TkDefaultFont", 7))
            g.create_text(4, Y(hi - 0.5), anchor="w", text="%g" % (hi - 0.5), fill="#ccc", font=("TkDefaultFont", 7))
            g.create_text(4, Y(lo + 0.5), anchor="w", text="%g" % (lo + 0.5), fill="#ccc", font=("TkDefaultFont", 7))
            g.create_text(Wg - 4, 8, anchor="ne", text="lip (green), bottom (blue), units; %g cells long" % L,
                          fill="#ccc", font=("TkDefaultFont", 7))
        else:                                   # a cross-section through the centre
            depth = (sh["depth"] if sh["kind"] == "pit" else -(sh["height"] or (6 if "rect" in sh else 8))) / 8.0
            if "rect" in sh:                    # (across its short side: half of it the radius)
                import bbcourse
                r = min(sh["rect"][2] - sh["rect"][0], sh["rect"][3] - sh["rect"][1]) / 2.0
                hole = (min(bbcourse.pit_hole_max(sh["rect"]), 1 if sh.get("hole") is None else sh["hole"])
                        if sh["kind"] == "pit" else 0)
            else:
                r = sh["radius"] if sh["kind"] == "pit" else 1.5
                hole = sh.get("hole", 0) if sh["kind"] == "pit" else 0
            import math
            pts = []
            for k in range(61):
                u = -r - 1 + (2 * r + 2) * k / 60.0
                f = max(0.0, 1 - (u / r) ** 2) if abs(u) < r else 0.0
                pts.append((u, sh["z"] - depth * math.sqrt(f)))
            zl = [p[1] for p in pts]
            lo, hi = min(zl) - 0.5, max(zl) + 0.5
            X = lambda u: 20 + (u + r + 1) / (2 * r + 2) * (Wg - 40)   # noqa: E731
            Y = lambda z: Hg - 18 - (z - lo) / (hi - lo) * (Hg - 30)   # noqa: E731
            seg = []
            for u, z in pts:
                if hole and abs(u) < hole:
                    if len(seg) > 1:
                        g.create_line(*seg, fill="#7ee081", width=2)
                    seg = []
                    continue
                seg += [X(u), Y(z)]
            if len(seg) > 1:
                g.create_line(*seg, fill="#7ee081", width=2)
            g.create_text(Wg - 4, 8, anchor="ne", fill="#ccc", font=("TkDefaultFont", 7),
                          text="a cross-section through the centre (a sketch; units)%s" % (
                              ", the hole falls through" if hole else ""))

    def hit(self, e):
        """the handle under the pointer on the plan, or None"""
        sh = self.cur()
        if not sh:
            return None
        x, y = self.app.cv.canvasx(e.x), self.app.cv.canvasy(e.y)
        for i, hx, hy, ctr in self._handles(sh):
            px, py = self._pt(hx, hy, ctr)
            if abs(px - x) <= 11 and abs(py - y) <= 11:
                return i
        return None

    def _scale(self):
        return self.app._cpx(1, 0)[0] - self.app._cpx(0, 0)[0]

    def _cell(self, e, centre):
        import math
        s = self._scale()
        fx = self.app.cv.canvasx(e.x) / s + self.app.origin[0]
        fy = self.app.cv.canvasy(e.y) / s + self.app.origin[1]
        return (int(math.floor(fx)), int(math.floor(fy))) if centre else (int(round(fx)), int(round(fy)))

    def press(self, e, i):
        sh = self.cur()
        self.wsel = i if sh["kind"] in PATHS else None
        self.drag = {"i": i, "sh": sh, "moved": False, "at": self._cell(e, False)}
        self.app._redraw()

    def motion(self, e):
        """a point dragged FREELY (SPEC.md 141.58.27): the draft takes any cell; Try it makes the legs lie on axes"""
        d = self.drag
        if not d:
            return
        sh = self.cur()
        ctr = sh["kind"] in PATHS and sh["width"] != 2
        nx, ny = self._cell(e, ctr if sh["kind"] in PATHS else False)
        if sh["kind"] in PATHS:
            w = [list(p) for p in sh["ways"]]
            w[d["i"]][0], w[d["i"]][1] = nx, ny
            new = dict(sh, ways=w)
        elif "rect" in sh:                      # SPEC.md 141.58.76: a corner resizes it, the middle moves it
            new = fit_area(dict(sh, rect=rect_drag(sh["rect"], d["i"], nx, ny, d["at"])))
        else:
            new = dict(sh, x=nx, y=ny)
        if code(new) != code(d["sh"]):
            d["sh"], d["moved"] = new, True
            self.app._draw_plan()

    def release(self, e):
        d, self.drag = self.drag, None
        if d and d["moved"] and code(d["sh"]) != code(self.cur()):
            self.apply(d["sh"], "move a point")
        else:
            self.refresh()

    def add_point(self, e):
        """Ctrl-click: a point added to the draft's path where it is nearest (past an end, a new end)"""
        sh = self.cur()
        if not sh or sh["kind"] not in PATHS:
            return
        cell = self._cell(e, sh["width"] != 2)
        if any(w[:2] == list(cell) for w in sh["ways"]):
            return
        self.apply(dict(sh, ways=insert_point(sh["ways"], cell)), "add a point")

    def remove_point(self, i):
        """a right-clicked point removed from the draft's path (a path keeps its two ends)"""
        sh = self.cur()
        if not sh or sh["kind"] not in PATHS or i is None:
            return
        if len(sh["ways"]) <= 2:
            self.app._msg("A path keeps at least its two ends")
            return
        w = [list(p) for j, p in enumerate(sh["ways"]) if j != i]
        if i == 0 and sh["ways"][0][2] is not None and w[0][2] is None:
            w[0][2] = sh["ways"][0][2]          # (the first point always names the lip)
        self.wsel = None
        self.apply(dict(sh, ways=w), "remove a point")

    # -- how each ball rides it ---------------------------------------------------
    def run_ride(self):
        if self.ride_job:
            self.ride_job.kill()
        if not self.sh or self.app.doc.analysis()["error"]:
            self._ride_text([("The course has to lay out first.", None)])
            return
        if self.draft:
            self._ride_text([("Try the draft first: the ride rolls the course as it stands.", None)])
            return
        key = self.app.doc.lines[self.line - 1]
        p = self.app._write_tmp("ride")
        line = self.line

        def ev(job, e):
            if e["stage"] == "done":
                if e.get("ok"):
                    self.rides[key] = e["rides"]
                    if self.line == line and self.app.doc.lines[line - 1] == key:
                        self._show_ride(e["rides"])
                else:
                    self._ride_text([("Could not roll it: %s" % e.get("error"), "bad")])
            elif e["stage"] not in ("exit", "log"):
                self._ride_text([("%s..." % e.get("what", e["stage"]).capitalize(), None)])
        self.ride_job = self.Job(["ride", p, str(line), "--name", self.app._name()], ev).start()

    def poll(self):
        if self.ride_job:
            self.ride_job.poll()
            if not self.ride_job.running:
                self.ride_job.poll()
                self.ride_job = None

    def _ride_text(self, parts):
        t = self.ride_t
        if t is None or not t.winfo_exists():
            return
        t.configure(state="normal")
        t.delete("1.0", "end")
        for txt, tag in parts:
            t.insert("end", txt, tag or ())
        t.configure(state="disabled")

    def _show_ride(self, rides):
        parts, last = [], None
        for r in rides:
            if r["ball"] != last:
                parts.append(("%s%s\n" % ("\n" if last else "", r["ball"].capitalize()), "ball"))
                last = r["ball"]
            parts.append(("  %s\n" % r["words"], "bad" if r["result"] == "fell" else None))
        parts.append(("\nThe game's own physics, steered by its autopilot (or no keys), on the course as it "
                      "stands. A sketch of what a player meets, not a promise.", None))
        self._ride_text(parts)
