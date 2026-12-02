#!/usr/bin/env python3
"""bbedocc - THE COURSE BUILDER'S OCCLUDER VIEW (SPEC.md 141.58.32): the Iso view's *Occluders* overlay over
the picture job's occ.json (tools/bbedjob.py `picture ... --occ`).  (Its second overlay, *Shade: why*, explained
141.12.4.6's windmill warning and went with it: SPEC.md 141.12.19, 2026-11-25.)

- **Occluders**: the records the PART ships (141.58.44: after AV, 141.29, and the merge) or, with *as cut*,
  every record the occluder RULE cuts (the records the cells' OCC and OCCG flags are counted on, 141.11.4.3), drawn
  over the picture, tinted by the cell that drew it; the cells a ball CAN be hidden in (OCC /
  OCCG) dithered faintly, `noocclude` cells hatched blue. Hovering names a record's owner cell (and its guard rail),
  the cells whose ball it hides and the cells it flags; a click selects it and the inspector offers *Don't hide the
  ball here (noocclude)* for the cells it hides, written through the window's checked edit; a click on a
  noocclude cell offers to take it out again.  SPEC.md 141.58.90: first, *Never hide the ball behind this*, a
  `nohide` over the PARTS of the cells that DREW the record (141.53.2) - their faces, their top, the guard rail keyed
  at them, a prop on them - whose other parts' occluders stay; the pixels a nohide part drew are hatched orange and a
  click on one offers to take the cell's nohide out.  SPEC.md 141.58.95: *Leave out exactly these records*, an
  `unocclude` over exactly the selected records' PIXELS (141.53.3) whatever drew them - a prop, a rail only partly
  selected, a wall; the pixels left out are hatched violet and a click on one offers to put that statement back, or
  every one.

Made by tools/bbedit.py with the window (`OccView(app, row)`); the window hands it its picture, its canvas and
its `_edit`. Nothing here runs a compile: the picture job does, and only while an overlay is on.
"""

import json
import os
import sys


def _tint(o):
    """a bright colour for owner cell O (256 wx + wy): its hue from the cell, so neighbours differ"""
    h = ((o >> 8) * 7 + (o & 255) * 13) % 12
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h / 12.0, 0.85, 1.0)
    return int(r * 255), int(g * 255), int(b * 255)


class OccView(object):
    """the overlay and its row of the Iso view's options"""
    prov = None             # (SPEC.md 141.58.85: set by __init__ too; here for a view made without Tk, as the row's)
    bases = ()
    nohide = frozenset()    # (SPEC.md 141.58.90: occ.json's `nohide` DRAWERS - wx, wy, part - set by _index)
    uo_at = {}              # (SPEC.md 141.58.95: picture pixel index -> the `unocclude` line leaving it out: _index)

    def __init__(self, app, row):
        self.app = app
        tk, ttk = app.tk, app.ttk
        self.show = tk.BooleanVar(value=False)
        self.data = None                # occ.json, as loaded with the picture it was cut for
        self.sel = None                 # ("rec", id) - an id of the list shown (recs()) - or ("noocc", cell); SEVERAL
        #                                 (141.58.47): ("recs", frozenset of ids) or ("noocs", frozenset of cells);
        #                                 ("nohid", cell): a `nohide` cell (141.58.90); ("unoc", line): an
        #                                 `unocclude` statement (141.58.95)
        self.drag = None                # a press on the overlay: {x, y (picture px), ctrl, moved, e} (141.58.47)
        self.passing = False            # (a click that hit nothing, handed back to the window's own press)
        self.hot = None                 # the record under the pointer
        self.which = tk.StringVar(value="shipped")     # 141.58.44: "shipped" (c.records) or "cut" (the rule's)
        self.cache = None               # (key, the composited overlay image)
        self.bases = []                 # SPEC.md 141.58.85: this picture's real cuts, by their noocclude cells
        self.prov = None                # ...and, while the view is DERIVED from one, what it took out
        ttk.Label(row, text="  |").pack(side="left")
        ttk.Checkbutton(row, text="Occluders", variable=self.show, command=self.toggled).pack(side="left")
        for v, t in (("shipped", "as shipped"), ("cut", "as cut")):
            ttk.Radiobutton(row, text=t, value=v, variable=self.which, command=self.which_changed).pack(side="left")
        self.row = row
        self.label = ttk.Label(row, text="", foreground="#6b3a0b", justify="left")    # (its own line under the
        app.wrap_to(self.label, row, 40)                        # row while it says something: _say; 141.58.54)

    # -- the job --------------------------------------------------------------
    def wanted(self):
        """the picture job cuts the occluders only while an overlay shows (they cost the full rules' compile)"""
        return bool(self.show.get())

    def toggled(self):
        a = self.app
        if self.wanted() and (a.pic_job and a.pic_job.running or a.pic and a.pic["meta"].get("occ") is None):
            a.run_picture()
            self._say("Cutting the occluders (the full rules: tens of seconds on a big course)...")
        elif self.wanted() and self.bases and not self.retext() and not (a.occ_job or a.occ_after):
            a.run_occ()                 # (noocclude changed while it was off: shown at once, cut again, 141.58.85)
        self.hot = None                 # (the list shown may be another now: 141.58.44)
        if self.sel and self.sel[0] in ("rec", "recs"):
            self.sel = None
        if not self.wanted():
            self.sel = None
            self._say("")
        self.cache = None
        a._redraw()

    def which_changed(self):
        """141.58.44: as shipped / as cut - the other list drawn, hovered and selected"""
        self.sel, self.hot, self.cache = None, None, None
        self.app._fill_inspector()
        self.app._redraw()
        self._counts()

    def shipped(self):
        """-> True when the list shown is the part's (an occ.json from before 141.58.44 has only the rule's)"""
        return bool(self.show.get() and self.which.get() == "shipped" and self.data is not None
                    and "shipped" in self.data)

    def recs(self):
        """the records shown, hovered and selected: the part's or (*as cut*) the rule's"""
        return self.data["shipped"] if self.shipped() else self.data["records"]

    def _counts(self):
        """the status: both counts, shipped and as cut (141.58.44)"""
        if self.data is None or not self.wanted() or not self.show.get():
            return
        n, om = len(self.data["records"]), self.app.pic["meta"].get("occ") or {}
        if "shipped" in self.data:
            m = len(self.data["shipped"])
            what = "%s records shipped (%s %s)" % (format(m, ","), format(n, ","), "before AV" if self.data["av"]
                                                   else "as cut: AV is off")
        else:
            what = "%s occluder records as cut" % format(n, ",")
        ref = self.data.get("refused")
        pv = self.prov
        self._say("%s%s%s%s; cut in %.1f s; %d cells where a ball can be hidden" % (
            ("PROVISIONAL, cutting again in the background (141.58.85): %s\n" % pv["said"]) if pv else "",
            ("REFUSED, shown as cut before the refusal - noocclude cells no ball reaches to come under it: %s\n"
             % _bare(ref)) if ref else "",
            what, " - showing the rule's" if self.which.get() == "cut" else "", om.get("secs", 0), len(self.flags)))

    def loaded(self, out, meta):
        """the picture job's OUTDIR read: its occ.json, when it cut one (meta's `occ`); a picture drawn before an
        overlay was turned on is drawn again with it.  The cut is this picture's first BASE (141.58.85)"""
        self.data, self.cache, self.hot, self.prov = None, None, None, None
        self.bases = []
        om = meta.get("occ")
        if om and not om.get("pending") and (not om.get("error") or om.get("partial")):  # (141.58.46: a bound's
                                                                # refusal, the cut shown; 141.58.91: not yet cut)
            try:
                with open(os.path.join(out, "occ.json")) as f:
                    self.data = json.load(f)
            except (OSError, ValueError) as e:
                om["error"] = "occ.json could not be read: %s" % e
        if self.data is not None:
            self._base(self.data, self.app.pic.get("text", ""))
            self._index()
        if self.wanted() and om is None and not self.app.pic_after:
            self.app.root.after(10, self.app.run_picture)
        if self.wanted():
            if om and om.get("pending"):            # (SPEC.md 141.58.91: the picture shown first, its cut to come)
                self._say("Occluders: being cut - they show when the cut lands (SPEC.md 141.58.91)")
            elif om and om.get("error") and self.data is None:
                self._say("No occluders: the full rules refuse the course - %s" % om["error"][:200])
            elif self.data is not None:
                self._counts()

    def _index(self):
        """self.data's lookups: each list's pixel -> record ids, the flagged cells, the noocclude cells; a selection
        kept where it still names something"""
        W = self.app.pic["meta"]["width"]
        self.ats = {}               # per list: pixel index -> [record ids], the front-most (highest s) first
        for k in ("records", "shipped"):
            at = self.ats[k] = {}
            for r in sorted(self.data.get(k, ()), key=lambda r: -r["s"]):
                for y, x0, x1 in r["runs"]:
                    for x in range(x0, x1 + 1):
                        at.setdefault(y * W + x, []).append(r["id"])
        self.flags = {(x, y): f for x, y, f in self.data["cells"]}
        self.noocc = {tuple(c) for c in self.data.get("noocc", ())}
        self.nohide = {tuple(c) for c in self.data.get("nohide", ())}      # (SPEC.md 141.58.90: drawers)
        if self.sel and self.sel[0] == "nohid" and self.sel[1] not in self.nh_shown():
            self.sel = None
        self.uo_at = self.uo_pixels()                  # (SPEC.md 141.58.95: as the course stands)
        self.uo_sig = hash(frozenset(self.uo_at.items()))
        if self.sel and self.sel[0] == "unoc" and self.sel[1] not in set(self.uo_at.values()):
            self.sel = None
        if self.sel and self.sel[0] == "rec" and self.sel[1] >= len(self.recs()):
            self.sel = None
        if self.sel and self.sel[0] == "recs":
            self._set_sel("recs", {k for k in self.sel[1] if k < len(self.recs())})
        if self.sel and self.sel[0] == "noocs":
            self._set_sel("noocs", set(self.sel[1]) & self.noocc)

    # -- noocclude at once (SPEC.md 141.58.85) ------------------------------------
    def _base(self, data, text):
        """a real cut of this picture, for TEXT, kept as a BASE by the author's own noocclude cells it was cut with
        (the newest of each set; six at most).  -> False for a cut that does not say them (no provisional view)"""
        if "noocc_own" not in data:
            return False
        own = frozenset(tuple(c) for c in data["noocc_own"])
        nh = frozenset(tuple(c) for c in data.get("nohide_own", ()))      # (SPEC.md 141.58.90: and its nohide)
        uo = frozenset(data.get("unocc_own", ()))                           # (SPEC.md 141.58.95: and its unocclude)
        self.bases = [b for b in self.bases if (b["own"], b["nh"], b["uo"]) != (own, nh, uo)][-5:] + [
            {"data": data, "text": text, "own": own, "nh": nh, "uo": uo}]
        return True

    def nh_shown(self):
        """SPEC.md 141.58.90: the cells with a `nohide` part in the cut shown (self.nohide's drawers' cells)"""
        return {(d[0], d[1]) for d in self.nohide}

    def own_cells(self):
        """the author's noocclude cells in the course as it stands (None: it does not lay out)"""
        src = self.app.doc.analysis()["src"]
        return None if src is None else frozenset(k for cs, _l in src.noocc for k in cs)

    def nh_cells(self):
        """the author's `nohide` DRAWERS (wx, wy, part) in the course as it stands (SPEC.md 141.58.90, 141.53.2; None:
        it does not lay out)"""
        src = self.app.doc.analysis()["src"]
        import bbcourse as B
        return None if src is None else B.nh_src_drawers(src)

    def uo_keys(self):
        """SPEC.md 141.58.95: the course's `unocclude` statements as it stands, by key (bbcourse.unocc_key; None: it
        does not lay out)"""
        src = self.app.doc.analysis()["src"]
        import bbcourse as B
        return None if src is None else frozenset(B.unocc_key(*u[:4]) for u in src.unocc)

    def uo_pixels(self, keys=None):
        """SPEC.md 141.53.3, 141.58.95: {picture pixel index: line} the course's `unocclude` statements (only those
        whose key is in KEYS, when given) take out as the compiler does - each window's pixels moved by the picture's
        origin, in the picture, and drawn last by a `by` cell (the picture's owners)"""
        a = self.app
        src = a.doc.analysis()["src"] if getattr(a, "doc", None) is not None else None
        if src is None or not a.pic or not getattr(src, "unocc", None):
            return {}
        import bbcourse as B
        meta, ow = a.pic["meta"], a.pic["owners"]
        W, H = meta["width"], meta["lines"]
        x0, y0 = B.unocc_origin(src, meta["x0"], meta["y0"])
        out = {}
        for x, y, m, by, ln in src.unocc:
            if keys is not None and B.unocc_key(x, y, m, by) not in keys:
                continue
            own = None if by is None else {256 * wx + wy for wx, wy in by}
            for px, py in B.unocc_window(x + x0, y + y0, m):
                if 0 <= px < W and 0 <= py < H and (own is None or ow[py * W + px] in own):
                    out.setdefault(py * W + px, ln)
        return out

    def retext(self):
        """the course's text changed in its `noocclude` statements alone (the picture stands): the overlay shown
        for the cells it names NOW, at once, off the best base - one cut with exactly those cells (the real cut),
        else one cut with fewer (every record the new cells need is in it), else the newest; from any but the
        first PROVISIONAL (self.prov), the records no remaining cell needs taken out (derive).  -> True when what
        is shown is a real cut (no job is wanted); False when it is provisional, or no cut has landed"""
        a = self.app
        own, nh, uo = self.own_cells(), self.nh_cells(), self.uo_keys()
        if not self.bases or own is None or not a.pic:
            return False
        same = [b for b in self.bases if b["own"] == own and b["nh"] == nh and b["uo"] == uo]
        sub = sorted((b for b in self.bases if b["own"] <= own and b["nh"] <= nh and b["uo"] <= uo),
                     key=lambda b: len(b["own"]) + len(b["nh"]) + len(b["uo"]))
        b = same[-1] if same else sub[-1] if sub else self.bases[-1]
        W = a.pic["meta"]["width"]
        self.data, self.prov = derive(b["data"], b["own"], own, line_map(b["text"], a.doc.text()), b["nh"], nh,
                                      b["uo"], uo, lambda ks: {(i % W, i // W) for i in self.uo_pixels(ks)})
        self.cache, self.hot = None, None
        self._index()
        if self.wanted():
            self._counts()
        return self.prov is None

    def landed(self, out, occm, text):
        """the background occluder job's OUTDIR (SPEC.md 141.58.85), cut for TEXT - the picture shown: kept as a
        base, and the overlay shown again for the course as it stands (the real cut wins over the provisional)"""
        a = self.app
        a.pic["meta"]["occ"] = occm
        data = None
        if not occm.get("error") or occm.get("partial"):
            try:
                with open(os.path.join(out, "occ.json")) as f:
                    data = json.load(f)
            except (OSError, ValueError) as e:
                occm["error"] = "occ.json could not be read: %s" % e
        was = self.prov
        if data is None:
            self.bases, self.data, self.prov, self.cache = [], None, None, None
            if self.wanted():
                self._say("No occluders: the full rules refuse the course - %s" % (occm.get("error") or "")[:200])
        elif self._base(data, text) and self.retext() and was:
            a._msg("Occluders cut again: %s" % self._agree(was))
        a._fill_inspector()
        a._redraw()

    def _agree(self, was):
        """the short note when the real cut lands over a provisional view: what it ships against what that showed"""
        n = len(self.recs()) if self.data is not None else 0
        return "%s records, as the provisional view showed" % format(n, ",") if n == was["n"] else \
            "%s records (the provisional view showed %s)" % (format(n, ","), format(was["n"], ","))

    def _say(self, text):
        """the overlay's status, on a line of its own under the options row (the counts do not fit beside them)"""
        self.label.config(text=text)
        if text and not self.label.winfo_manager():
            self.label.pack(side="bottom", anchor="w", padx=8, before=self.row.winfo_children()[0])
        elif not text:
            self.label.pack_forget()

    # -- drawing --------------------------------------------------------------
    def _ready(self):
        a = self.app
        return self.data is not None and a.pic and a.pic["meta"].get("occ") and self.wanted()

    def composite(self, img, herc):
        """the picture with the records tinted over it (Occluders), the flagged cells faintly dithered and the
        noocclude cells hatched - one image, kept until the picture changes"""
        if not self._ready():
            return img
        from PIL import Image
        key = (id(self.app.pic), id(self.data), herc, self.show.get(), self.shipped(), getattr(self, "uo_sig", 0))
        if self.cache and self.cache[0] == key:
            return self.cache[1]
        meta = self.app.pic["meta"]
        W, H = meta["width"], meta["lines"]
        ow = self.app.pic["owners"]
        pt = self.app.pic.get("parts")         # (SPEC.md 141.53.2: the part each pixel is, parts.bin; None: an older job)
        nhc = self.nh_shown()
        over = Image.new("RGB", (W, H))
        mask = bytearray(W * H)
        px = over.load()
        if self.show.get():
            for i in range(W * H):      # the cells a ball can be hidden in: a faint dither; noocclude: hatched
                o = ow[i]
                if o < 0:
                    continue
                x, y = i % W, i // W
                cl = (o >> 8, o & 255)
                if i in self.uo_at and (x + y) % 3 == 0:     # (SPEC.md 141.58.95: left out, unocclude)
                    px[x, y] = (190, 70, 255)
                    mask[i] = 220
                elif cl in self.noocc and (x + y) % 4 == 0:
                    px[x, y] = (60, 140, 255)
                    mask[i] = 200
                elif cl in nhc and (x - y) % 4 == 0 and (pt is None or (cl[0], cl[1], pt[i]) in self.nohide):
                    # (SPEC.md 141.58.90: what it draws hides nothing - the parts it names, 141.53.2)
                    px[x, y] = (255, 150, 40)
                    mask[i] = 200
                elif cl in self.flags and (x + 2 * y) % 6 == 0:
                    px[x, y] = (255, 255, 255) if self.flags[cl] & 4 else (200, 200, 200)
                    mask[i] = 110
            for r in self.recs():
                own = r["own"][0] if r["own"] else None
                ink = _tint(256 * own[0] + own[1]) if own else (255, 255, 255)
                for y, x0, x1 in r["runs"]:
                    for x in range(x0, x1 + 1):
                        if (x + y) & 1:     # (a checker: the picture shows through the other half)
                            px[x, y] = ink
                            mask[y * W + x] = 230
        m = Image.frombytes("L", (W, H), bytes(mask))
        if herc:
            over = over.resize((W * 2, H), Image.NEAREST)
            m = m.resize((W * 2, H), Image.NEAREST)
        out = Image.composite(over, img.convert("RGB"), m)
        self.cache = (key, out)
        return out

    def draw(self, c):
        """over the canvas: the selected or hovered record in full (its pixels outlined)"""
        if not self._ready():
            return
        kx, ky = self.app.iso_scale
        recs = self.recs()

        def runs(r, ink, w=2):
            for y, x0, x1 in r["runs"]:
                c.create_rectangle(x0 * kx, y * ky, (x1 + 1) * kx, (y + 1) * ky, outline=ink, width=w)
        def ring(r, ink):                   # (a record is a few pixels: a ring round it finds it)
            xs = [x for _y, x0, x1 in r["runs"] for x in (x0, x1)]
            ys = [y for y, _x0, _x1 in r["runs"]]
            c.create_oval((min(xs) - 6) * kx, (min(ys) - 6) * ky, (max(xs) + 7) * kx, (max(ys) + 7) * ky,
                          outline=ink, width=2)
        if self.hot is not None and (not self.sel or self.sel != ("rec", self.hot)):
            runs(recs[self.hot], "#ffffff", 1)
        if self.sel and self.sel[0] == "rec":
            r = recs[self.sel[1]]
            for y, x0, x1 in r["runs"]:
                c.create_rectangle(x0 * kx, y * ky, (x1 + 1) * kx, (y + 1) * ky, fill="#00ffd0", outline="#000000")
            ring(r, "#00ffd0")
        if self.sel and self.sel[0] == "recs":          # several (141.58.47): each filled, no rings
            for k in self.sel[1]:
                for y, x0, x1 in recs[k]["runs"]:
                    c.create_rectangle(x0 * kx, y * ky, (x1 + 1) * kx, (y + 1) * ky, fill="#00ffd0", outline="")
        if self.sel and self.sel[0] in ("noocc", "noocs", "nohid"):
            for cl in ([self.sel[1]] if self.sel[0] in ("noocc", "nohid") else self.sel[1]):
                bb = self._cell_box(cl)
                if bb:
                    c.create_rectangle(bb[0] * kx, bb[1] * ky, (bb[2] + 1) * kx, (bb[3] + 1) * ky, outline="#3c8cff",
                                       width=2)
        if self.prov:                                   # (SPEC.md 141.58.85: shown at once, cut behind)
            c.create_text(c.canvasx(8), c.canvasy(24), anchor="nw", fill="#7fd7ff",
                          text="(occluders: provisional - cutting again in the background)")
        d = self.drag
        if d and d["moved"]:                            # the rectangle being dragged out
            x0, x1 = sorted((d["x"], d["x1"]))
            y0, y1 = sorted((d["y"], d["y1"]))
            c.create_rectangle(x0 * kx, y0 * ky, (x1 + 1) * kx, (y1 + 1) * ky, outline="#00ffd0", width=1,
                               dash=(4, 2))

    def _cell_box(self, cl):
        """a cell's pixels' box in the picture (its owner pixels), or None"""
        pic = self.app.pic
        W = pic["meta"]["width"]
        o, ow = 256 * cl[0] + cl[1], pic["owners"]
        xs, ys = [], []
        for i in range(len(ow)):
            if ow[i] == o:
                xs.append(i % W)
                ys.append(i // W)
        return (min(xs), min(ys), max(xs), max(ys)) if xs else None

    # -- the mouse ------------------------------------------------------------
    def _rec_at(self, e):
        a = self.app
        if not self._ready() or a.view.get() != "iso" or not getattr(a, "iso_scale", None):
            return None
        x, y = a.cv.canvasx(e.x), a.cv.canvasy(e.y)
        kx, ky = a.iso_scale
        W, H = a.pic["meta"]["width"], a.pic["meta"]["lines"]
        px, py = int(x / kx), int(y / ky)
        for r in (0, 1, 2):             # (within 2 px: a rail is thin)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if 0 <= px + dx < W and 0 <= py + dy < H:
                        ids = self.ats["shipped" if self.shipped() else "records"].get((py + dy) * W + px + dx)
                        if ids:
                            return ids[0]
        return None

    def describe(self, k):
        r = self.recs()[k]
        own = ", ".join("%d, %d" % (o[0], o[1]) for o in r["own"][:3]) or "nothing"
        rail = (" (the guard rail on line%s %s)" % ("s" if len(r["rails"]) > 1 else "",
                                                    ", ".join(map(str, r["rails"])))) if r["rails"] else ""
        hides = _cells(r["needs"])
        if self.shipped():
            return ("shipped occluder %d (cut as the rule's %s): drawn by %s%s, row %d, top %d px - hides the ball "
                    "in %s" % (k, _ids(r["rule"]), own, rail, r["s"], r["top"], hides or "no cell"))
        return ("occluder %d: drawn by %s%s, row %d, top %d px - hides the ball in %s%s" % (
            k, own, rail, r["s"], r["top"], hides or "no cell (it is the merge's)",
            ("; flags %s" % _cells(r["flags"])) if r["flags"] != r["needs"] else ""))

    def hover(self, e):
        """-> True when the pointer is over a record (the readout names it)"""
        if not (self.wanted() and self._ready()):
            return False
        k = self._rec_at(e)
        if k != self.hot:
            self.hot = k
            self.app._redraw()
        if k is None:
            ln = self._uo_at(e)
            if ln is not None:
                self.app.readout.config(text="left out of the occluders: unocclude on line %d - no ball is hidden "
                                             "behind these pixels (click to put it back)" % ln)
                return True
            cell = self.app._cell_at(e)
            if cell and cell in self.noocc and self.show.get():
                self.app.readout.config(text="x %d, y %d: noocclude - no occluder is cut for a ball here "
                                             "(click to change)" % cell)
                return True
            if cell and cell in self.nh_shown() and self.show.get():
                self.app.readout.config(text="x %d, y %d: nohide (%s) - what this draws never hides the ball "
                                             "(click to change)" % (cell + (self.nh_parts(cell),)))
                return True
            if cell and cell in self.flags and self.show.get():
                f = self.flags[cell]
                self.app.readout.config(text="x %d, y %d: a ball here can be hidden (%s)" % (
                    cell[0], cell[1], "OCC and OCCG: grounded too" if f & 4 else "OCC: airborne"))
                return True
            return False
        self.app.readout.config(text=self.describe(k))
        return True

    def _uo_at(self, e):
        """SPEC.md 141.58.95: the `unocclude` line leaving out the pixel under the pointer (within a pixel), or None"""
        if not self.uo_at or not self.show.get() or self.app.view.get() != "iso" or \
                not getattr(self.app, "iso_scale", None):
            return None
        x, y = self._px(e)
        W = self.app.pic["meta"]["width"]
        for dy in (0, -1, 1):
            for dx in (0, -1, 1):
                if 0 <= x + dx < W:
                    ln = self.uo_at.get((y + dy) * W + x + dx)
                    if ln is not None:
                        return ln
        return None

    def _px(self, e):
        a = self.app
        kx, ky = a.iso_scale
        return int(a.cv.canvasx(e.x) / kx), int(a.cv.canvasy(e.y) / ky)

    def dragging(self):
        return self.drag is not None

    def press(self, e):
        """-> True when the press is the overlay's.  With Occluders shown every press in Iso is: a click selects a
        record or a noocclude cell (Ctrl-click adds or takes one away) and a drag selects every record - or, with
        none, every noocclude cell - with a pixel in the rectangle (141.58.47); a click on neither is handed back
        to the window"""
        if self.passing or not (self.wanted() and self._ready()):
            return False
        if self.show.get() and self.app.view.get() == "iso" and getattr(self.app, "iso_scale", None):
            x, y = self._px(e)
            ctrl = bool(e.state & 0x0004) or (sys.platform == "darwin" and bool(e.state & 0x0008))
            self.drag = {"x": x, "y": y, "x1": x, "y1": y, "ctrl": ctrl, "moved": False, "e": e}
            return True
        return self._click(e, False)

    def motion(self, e):
        d = self.drag
        x, y = self._px(e)
        if (x, y) != (d["x1"], d["y1"]):
            d["x1"], d["y1"] = x, y
            d["moved"] = d["moved"] or abs(x - d["x"]) + abs(y - d["y"]) > 2
            if d["moved"]:
                self.app._redraw()

    def release(self, e):
        d, self.drag = self.drag, None
        if not d["moved"]:
            if not self._click(d["e"], d["ctrl"]) and not d["ctrl"]:
                self.passing = True             # nothing of the overlay's there: the window's own click
                try:
                    self.app._press(d["e"])
                finally:
                    self.passing = False
            return
        x0, x1 = sorted((d["x"], d["x1"]))
        y0, y1 = sorted((d["y"], d["y1"]))
        self.pick_rect(x0, y0, x1, y1, d["ctrl"])

    def pick_rect(self, x0, y0, x1, y1, add=False):
        """the records of the list shown with a pixel in the picture's rectangle - or, with none, the noocclude
        cells with one - selected (ADD: added to what is selected of their kind)"""
        ids = set()
        for r in self.recs():
            if any(y0 <= y <= y1 and r_x0 <= x1 and r_x1 >= x0 for y, r_x0, r_x1 in r["runs"]):
                ids.add(r["id"])
        if ids:
            self._set_sel("recs", ids | (self._sel_set("recs") if add else set()))
        else:
            pic = self.app.pic
            W, ow = pic["meta"]["width"], pic["owners"]
            cells = set()
            for y in range(max(y0, 0), min(y1, pic["meta"]["lines"] - 1) + 1):
                for x in range(max(x0, 0), min(x1, W - 1) + 1):
                    o = ow[y * W + x]
                    if o >= 0 and (o >> 8, o & 255) in self.noocc:
                        cells.add((o >> 8, o & 255))
            self._set_sel("noocs", cells | (self._sel_set("noocs") if add else set()))
        self._selected()

    def _sel_set(self, kind):
        """what is selected of KIND ("recs": record ids, "noocs": cells), one or several"""
        if not self.sel:
            return set()
        one = {"recs": "rec", "noocs": "noocc"}[kind]
        return {self.sel[1]} if self.sel[0] == one else set(self.sel[1]) if self.sel[0] == kind else set()

    def _set_sel(self, kind, items):
        one = {"recs": "rec", "noocs": "noocc"}[kind]
        items = set(items)
        self.sel = None if not items else (one, next(iter(items))) if len(items) == 1 else (kind, frozenset(items))

    def sel_cells(self):
        """the selected records' cells (141.58.47) -> (every cell they hide, sorted; those noocclude may take - not
        the start's or a route point's; those noocclude already names)"""
        ks = self._sel_set("recs")
        cells = sorted({tuple(c) for k in ks for c in self.recs()[k]["needs"]})
        play = self.app.doc.in_play()
        return cells, {c for c in cells if c not in play}, set(cells) & self.noocc

    def sel_drawers(self):
        """SPEC.md 141.58.90: the DRAWERS of the selected records (each record's `own`: the cell and the PART of its
        drawing, 141.53.2) -> sorted (wx, wy, part)"""
        return sorted({_drw(o) for k in self._sel_set("recs") for o in self.recs()[k]["own"]})

    def nh_parts(self, cell):
        """the parts of CELL's drawing the cut shown has `nohide`, in the course's words"""
        return _parts_said({d for d in self.nohide if (d[0], d[1]) == tuple(cell)})

    def drawer_name(self, r):
        """SPEC.md 141.58.90: what drew record R, in the builder's words, by the PART its first drawer drew
        (141.53.2) - "the guard rail at 18, 17 (its -x edge)", "the wall faces of 32, 30", "the floor top of 3, 4",
        "the pop-up spikes at 22, 18" (a prop: the course's statement at the cell), with "and N more" """
        if not r["own"]:
            return "nothing"
        o = r["own"][0]
        cell, k = (o[0], o[1]), _drw(o)[2]
        import bbcourse as B
        if k >= B.NHP_RAIL or (not k and r["rails"]):
            name = "the guard rail at %d, %d%s" % (cell + ((" (its %s edge)" % B.NH_EDGES[k - B.NHP_RAIL]) if k else "",))
        else:
            what = None
            try:
                import bbedproj as E
                kinds = [(l_, self.app.doc.statement(l_).kind) for l_ in E.at_cell(self.app.doc.analysis(), cell)]
                kinds = [(l_, kd) for l_, kd in kinds if kd not in ("guard", "noocclude", "nohide", "gap", "accept",
                                                                    "surface")]
                pick = [l_ for l_, kd in kinds if (kd in _SHAPE_KINDS) == (k != B.NHP_PROP)] or [l_ for l_, _kd in kinds]
                what = _kind_word(self.app.doc.statement(pick[-1 if k != B.NHP_PROP else 0])) if pick else None
            except Exception:
                what = None
            if k == B.NHP_FACES:
                name = "the %sfaces of %d, %d" % ((what + " ") if what else "", cell[0], cell[1])
            elif k == B.NHP_TOP:
                name = "the %stop of %d, %d" % ((what + " ") if what else "", cell[0], cell[1])
            else:
                name = "the %s at %d, %d" % (what or "cell", cell[0], cell[1])
        more = len({_drw(q) for q in r["own"]}) - 1
        return name + (" and %d more" % more if more else "")

    def toggle(self, kind, item):
        """Ctrl-click: ITEM (a record id, kind "recs", or a noocclude cell, "noocs") in or out of the selection"""
        cur = self._sel_set(kind)
        self._set_sel(kind, cur ^ {item})
        self._selected()

    def _selected(self):
        a = self.app
        a.sel, a.sels, a.area = None, [], None
        a._fill_inspector()
        a._redraw()
        if self.sel and self.sel[0] in ("recs", "noocs"):
            a._msg("%d %s selected" % (len(self.sel[1]), "occluder records" if self.sel[0] == "recs"
                                       else "noocclude cells"))
        elif self.sel and self.sel[0] == "rec":
            a._msg(self.describe(self.sel[1]))

    def _click(self, e, ctrl):
        """a click: -> True when it hit a record or a noocclude cell"""
        k = self._rec_at(e)
        a = self.app
        if k is None and self.show.get() and not ctrl:
            ln = self._uo_at(e)
            if ln is not None:                          # (SPEC.md 141.58.95: a left-out pixel)
                self.sel = ("unoc", ln)
                self._selected()
                return True
        if k is None and self.show.get():
            cell = a._cell_at(e)
            if cell and cell in self.noocc:
                if ctrl:
                    self.toggle("noocs", cell)
                else:
                    self._set_sel("noocs", {cell})
                    self._selected()
                return True
            if cell and cell in self.nh_shown() and not ctrl:     # (SPEC.md 141.58.90)
                self.sel = ("nohid", cell)
                self._selected()
                return True
        if k is None:
            if self.sel and not ctrl:
                self.sel = None
                a._redraw()
            return False
        if ctrl:
            self.toggle("recs", k)
        else:
            self._set_sel("recs", {k})
            self._selected()
        return True

    # -- the inspector ----------------------------------------------------------
    def fill_inspector(self):
        """the inspector for the selected record or noocclude cell; -> True when it filled it"""
        a = self.app
        if self.sel and a.view.get() != "iso":
            self.sel = None
        if not self.sel or a.sel or a.area or self.data is None:
            return False
        ttk = a.ttk
        body = a.ins_body
        a.raw.set("")
        a.ins_err.config(text="")
        if self.sel[0] == "noocs":                       # several noocclude cells (141.58.47)
            cells = set(self.sel[1])
            a.ins_title.config(text="%d noocclude cells selected" % len(cells))
            a.ins_line.config(text=_cells(sorted(cells)))
            ttk.Button(body, text="Hide the ball here again (remove noocclude from %d cells)" % len(cells),
                       command=lambda: self.noocclude(remove=cells)).grid(row=0, column=0, sticky="w")
            a.ins_help.config(text="No occluder is cut for a ball in these cells. Take them out (one undo step) and "
                              "the occluders are cut for them again. Ctrl-click adds or takes away one cell; drag "
                              "a rectangle to choose again.")
            return True
        if self.sel[0] == "nohid":                       # a nohide cell (SPEC.md 141.58.90)
            cell = self.sel[1]
            a.ins_title.config(text="Never hides the ball: %d, %d" % cell)
            a.ins_line.config(text="nohide %s (SPEC.md 141.53.2)" % self.nh_parts(cell))
            ttk.Button(body, text="Hide the ball behind it again (remove nohide)",
                       command=lambda: self.set_nohide(remove={cell})).grid(row=0, column=0, sticky="w")
            ttk.Button(body, text="Remove every nohide (%d cells)" % len(self.nh_shown()),
                       command=lambda: self.set_nohide(remove=set(self.nohide))).grid(row=1, column=0, sticky="w",
                                                                                      pady=4)
            a.ins_help.config(text="No occluder record is cut from these parts of what this cell draws (its faces, "
                              "its top, a guard rail keyed at it, a prop on it), so a ball behind them is drawn over "
                              "them; every other occluder of the same places - its other parts' too - is still cut. "
                              "Take it out and their occluders are cut again.")
            return True
        if self.sel[0] == "unoc":                        # an unocclude statement (SPEC.md 141.58.95)
            ln = self.sel[1]
            n = sum(1 for v in self.uo_at.values() if v == ln)
            lines = sorted(set(self.uo_at.values()))
            a.ins_title.config(text="Left out of the occluders (line %d)" % ln)
            try:
                a.ins_line.config(text="%s (SPEC.md 141.53.3)" % a.doc.statement(ln).code)
            except Exception:
                a.ins_line.config(text="unocclude (SPEC.md 141.53.3)")
            ttk.Button(body, text="Put these occluders back (remove this unocclude: %d px)" % n,
                       command=lambda: self.set_unocclude(remove={ln})).grid(row=0, column=0, sticky="w")
            ttk.Button(body, text="Put every left-out occluder back (%d unocclude line%s)" % (
                len(lines), "" if len(lines) == 1 else "s"),
                command=lambda: self.set_unocclude(remove=set(lines))).grid(row=1, column=0, sticky="w", pady=4)
            a.ins_help.config(text="These pixels were taken out of the occluders exactly as selected (Leave out "
                              "exactly these records), whatever drew them, so a ball behind them is drawn over them. "
                              "Put them back and their records are cut again.")
            return True
        if self.sel[0] == "recs":                        # several records (141.58.47)
            ks = sorted(self.sel[1])
            cells, ok, back = self.sel_cells()
            drw = self.sel_drawers()
            a.ins_title.config(text="%d %soccluder records selected" % (len(ks), "shipped " if self.shipped()
                                                                          else ""))
            a.ins_line.config(text="records %s" % _ids(ks))
            ttk.Label(body, text="Drawn by").grid(row=0, column=0, sticky="nw")
            ttk.Label(body, text="%d cells: %s" % (len({d[:2] for d in drw}), _drawers_said(drw) or "-"),
                      wraplength=220).grid(row=0, column=1, sticky="w")
            self._nohide_row(body, 1, drw, "these")
            self._unocc_row(body, 7, ks, "exactly these %d records" % len(ks))
            ttk.Label(body, text="Hide the ball in").grid(row=2, column=0, sticky="nw")
            ttk.Label(body, text="%d cells: %s" % (len(cells), _cells(cells) or "-"),
                      wraplength=220).grid(row=2, column=1, sticky="w")
            self._pick_rows(body, 3, ok)
            b2 = ttk.Button(body, text="Hide it again (remove noocclude from %d cell%s)" % (
                len(back), "" if len(back) == 1 else "s"), command=lambda: self.noocclude(remove=back))
            b2.grid(row=6, column=0, columnspan=2, sticky="w")
            if not back:
                b2.state(["disabled"])
            a.ins_help.config(text="Each button is ONE edit (one undo step). The first says nothing these records' "
                              "cells DRAW ever hides the ball (nohide): every other occluder of the same places is "
                              "still cut. The second takes the ticked places out of occluding altogether (noocclude: "
                              "every occluder there, whatever drew it). Ctrl-click adds or takes away one record; "
                              "drag a rectangle to choose again (with Ctrl held, to add). The last takes out EXACTLY "
                              "the selected records' pixels (unocclude), whatever drew them, and nothing else.%s" % (
                                  " The start and route points cannot take noocclude: %s." %
                                  _cells(sorted(set(cells) - ok)) if len(ok) < len(cells) else ""))
            return True
        if self.sel[0] == "noocc":
            cell = self.sel[1]
            a.ins_title.config(text="No occluding at %d, %d" % cell)
            a.ins_line.config(text="noocclude (SPEC.md 141.53)")
            ttk.Button(body, text="Hide the ball here again (remove noocclude)",
                       command=lambda: self.noocclude(remove={cell})).grid(row=0, column=0, sticky="w")
            ttk.Button(body, text="Remove every noocclude (%d cells)" % len(self.noocc),
                       command=lambda: self.noocclude(remove=set(self.noocc))).grid(row=1, column=0, sticky="w",
                                                                                     pady=4)
            a.ins_help.config(text="No occluder is cut for a ball in this cell, so a ball here is drawn whole, in "
                              "front of whatever stands nearer the viewer. Take it out and the occluders are cut "
                              "for it again.")
            return True
        r = self.recs()[self.sel[1]]
        drw = sorted({_drw(o) for o in r["own"]})
        a.ins_title.config(text="%s %d" % ("Shipped occluder" if self.shipped() else "Occluder", r["id"]))
        a.ins_line.config(text="drawn by %s" % (", ".join("%d, %d %s (%d px)" % (o[0], o[1], _part_word(_drw(o)[2]),
                                                                                 o[2]) for o in r["own"][:3])
                                                or "nothing"))
        rows = [("Rail", ", ".join("line %d" % l_ for l_ in r["rails"]) if r["rails"] else "-"),
                ("Row / top", "%d / %d px" % (r["s"], r["top"])),
                ("Hides the ball in", _cells(r["needs"]) or "-")]
        rows.append(("Cut as", "the rule's %s" % _ids(r["rule"])) if self.shipped() else
                    ("Flags OCC in", _cells(r["flags"]) or "-"))
        for i, (k, v) in enumerate(rows):
            ttk.Label(body, text=k).grid(row=i, column=0, sticky="nw")
            ttk.Label(body, text=v, wraplength=220).grid(row=i, column=1, sticky="w")
        play = a.doc.in_play()
        cells = [tuple(c) for c in r["needs"]]
        ok = [c for c in cells if c not in play]
        self._nohide_row(body, len(rows), drw, "this", self.drawer_name(r))
        self._pick_rows(body, len(rows) + 1, ok)
        self._unocc_row(body, len(rows) + 4, [self.sel[1]], "exactly THIS record")
        a.ins_help.config(text="These pixels are laid back over a ball in the cells it hides, so the ball shows "
                          "behind what drew them. The first button says the parts that drew them never hide the "
                          "ball (nohide: a rail or a spike nothing can roll behind) - every other occluder of the "
                          "same cells, their other parts' too, is still cut. The second takes the ticked cells out of occluding altogether "
                          "(noocclude: every occluder there, whatever drew it - a wall's, a flag's). The last "
                          "takes out exactly this record's pixels (unocclude), whatever drew them.%s" % (
                              " The start and route points cannot take noocclude: %s." % _cells(
                                  [c for c in cells if c in play]) if len(ok) < len(cells) else ""))
        return True

    def _nohide_row(self, body, row, drw, this, name=None):
        """SPEC.md 141.58.90: the inspector's first button - a `nohide` over exactly the DRAWERS DRW (wx, wy, part:
        141.53.2) that drew the selected record(s), one edit - the other parts of the same cells keep their
        occluders; greyed when they all say it already"""
        new = [d for d in drw if d not in self.nohide]
        nc = len({d[:2] for d in drw})
        b = self.app.ttk.Button(body, text="Never hide the ball behind %s\n%s(nohide %d cell%s: %s)" % (
            this.upper() if this == "this" else this, (name + "\n") if name else "", nc, "" if nc == 1 else "s",
            _parts_said(drw)), command=lambda: self.set_nohide(add=set(drw)))   # (three lines: 0 clipped)
        b.grid(row=row, column=0, columnspan=2, sticky="w", pady=(6, 2))
        if not new:
            b.state(["disabled"])
        return b

    def _unocc_row(self, body, row, ks, what):
        """SPEC.md 141.58.95: the inspector's *Leave out* button - an `unocclude` over exactly the pixels of the
        records KS of the list shown (as shipped or as cut), whatever drew them, one checked edit"""
        win = self.uo_windows(ks)
        n = sum(bin(m).count("1") for m, _c in win.values())
        b = self.app.ttk.Button(body, text="Leave out %s\n(unocclude %d px in %d line%s)" % (
            what, n, len(win), "" if len(win) == 1 else "s"), command=lambda: self.set_unocclude(add=win))
        b.grid(row=row, column=0, columnspan=2, sticky="w", pady=(6, 2))
        if not win:
            b.state(["disabled"])
        return b

    def uo_windows(self, ks):
        """SPEC.md 141.53.3: the pixels of the records KS (ids of the list shown) as `unocclude` windows -> {(X, Y):
        (mask, cells)}: each pixel from the picture's origin, in the 8 x 8 window of a grid on that origin, and the
        cells that drew the window's pixels (the picture's owners; None when one has none)"""
        a = self.app
        import bbcourse as B
        meta, ow = a.pic["meta"], a.pic["owners"]
        W = meta["width"]
        x0, y0 = B.unocc_origin(a.doc.analysis()["src"], meta["x0"], meta["y0"])
        recs = self.recs()
        win, bare = {}, set()
        for k in ks:
            for y, r0, r1 in recs[k]["runs"]:
                for x in range(r0, r1 + 1):
                    wx, wy = x - x0, y - y0
                    X, Y = wx - wx % 8, wy - wy % 8
                    m, cs = win.get((X, Y), (0, set()))
                    o = ow[y * W + x]
                    if o >= 0:
                        cs.add((o >> 8, o & 255))
                    else:
                        bare.add((X, Y))
                    win[(X, Y)] = (m | 1 << (63 - 8 * (wy - Y) - (wx - X)), cs)
        return {k: (m, None if k in bare or not cs else frozenset(cs)) for k, (m, cs) in win.items()}

    def _pick_rows(self, body, row, ok):
        """SPEC.md 141.58.67: the cells a record hides the ball in, a tick each (all ticked at first), All and None,
        and the button that nooccludes the ticked ones - rows ROW .. ROW + 2.  A record can hide the ball in a run
        of cells, and the button took every one of them"""
        a, ttk = self.app, self.app.ttk
        picks = {}
        b = ttk.Button(body, text="", command=lambda: self.noocclude(
            add={c_ for c_, v_ in picks.items() if v_.get()}))
        if ok:
            ck = ttk.Frame(body)
            ck.grid(row=row, column=0, columnspan=2, sticky="w")
            for k_, c_ in enumerate(sorted(ok, key=lambda q: (q[1], q[0]))):
                v = a.tk.BooleanVar(value=True)
                picks[c_] = v
                ttk.Checkbutton(ck, text="%d, %d" % c_, variable=v, command=lambda: self._picks_said(picks, b)).grid(
                    row=k_ // 4, column=k_ % 4, sticky="w", padx=(0, 6))
            lk = ttk.Frame(body)
            lk.grid(row=row + 1, column=0, columnspan=2, sticky="w")
            for k_, (lab, on) in enumerate((("All", True), ("None", False))):
                ttk.Button(lk, text=lab, width=6, command=lambda on=on: (
                    [v_.set(on) for v_ in picks.values()], self._picks_said(picks, b))).grid(row=0, column=k_)
        b.grid(row=row + 2, column=0, columnspan=2, sticky="w", pady=(6, 2))
        self._picks_said(picks, b)
        return picks

    def _picks_said(self, picks, b):
        """the noocclude button's words for the cells ticked (SPEC.md 141.58.67), greyed with none"""
        n = sum(1 for v in picks.values() if v.get())
        b.config(text="Don't hide the ball in these cells - removes every\noccluder there (noocclude %d cell%s)" % (
            n, "" if n == 1 else "s"))
        b.state(["!disabled"] if n else ["disabled"])

    def noocclude(self, add=(), remove=()):
        a = self.app
        r = a._edit(a.doc.set_noocclude, add=add, remove=remove)
        if r is None:
            return
        added, removed, refused = r
        self.sel = None
        a._fill_inspector()
        a._msg("%s%s%s - shown at once; the occluders are cut again in the background" % (
            ("noocclude added for %s" % _cells(sorted(added))) if added else "",
            ("; " if added and removed else "") + (("noocclude taken out of %s" % _cells(sorted(removed)))
                                                   if removed else ""),
            ("; not on the start or a route point: %s" % _cells(sorted(refused))) if refused else ""))

    def set_nohide(self, add=(), remove=()):
        """SPEC.md 141.58.90: `nohide` cells added or taken out, ONE checked edit - shown at once as a noocclude is
        (141.58.85: the records only those cells drew taken out, the real cut in the background)"""
        a = self.app
        r = a._edit(a.doc.set_nohide, add=add, remove=remove)
        if r is None:
            return
        added, removed, _refused = r
        self.sel = None
        a._fill_inspector()
        a._msg("%s%s - shown at once; the occluders are cut again in the background" % (
            _said("nohide added for", added), ("; " if added and removed else "") + _said("nohide taken out of",
                                                                                           removed)))


    def set_unocclude(self, add=None, remove=()):
        """SPEC.md 141.58.95: records left out (ADD: uo_windows') or put back (REMOVE: lines or keys), ONE checked
        edit - shown at once as a noocclude is (141.58.85: the pixels taken out of the records shown, the real cut in
        the background)"""
        a = self.app
        r = a._edit(a.doc.set_unocclude, add=add or {}, remove=remove)
        if r is None:
            return
        added, removed, _refused = r
        self.sel = None
        a._fill_inspector()
        a._msg("%s%s - shown at once; the occluders are cut again in the background" % (
            ("left out of the occluders: %d unocclude line%s" % (len(added), "" if len(added) == 1 else "s"))
            if added else "", ("; " if added and removed else "") + (
                ("put back: %d unocclude line%s" % (len(removed), "" if len(removed) == 1 else "s")) if removed
                else "")))


def _said(verb, cells):
    if cells and len(next(iter(cells))) == 3:   # (drawers: their cells and parts, SPEC.md 141.53.2)
        return "%s %s" % (verb, _drawers_said(cells))
    return ("%s %s" % (verb, _cells(sorted(cells)))) if cells else ""


# (the statements that lay a cell's OWN drawing - its faces and top - as against a prop on it: drawer_name)
_SHAPE_KINDS = ("floor", "wall", "goal", "hole", "float", "water", "field", "ramp", "split")


def _drw(o):
    """an occ.json `own` entry [wx, wy, pixels, part] -> its DRAWER (wx, wy, part) (SPEC.md 141.53.2; 0: a cut made
    before parts, which no `nohide` part names)"""
    return (o[0], o[1], o[3] if len(o) > 3 else 0)


def _part_word(k):
    import bbcourse as B
    return B.nh_part_name(k)


def _parts_said(drw):
    """the parts of DRW's drawers in the course's words, as a `nohide` statement writes them - "faces", "rails -x",
    "faces top" - or "everything" for every part"""
    import bbcourse as B
    m = 0
    for d in drw:
        m |= 1 << d[2]
    return B.nh_words(m & B.NHP_ALL) or "everything"


def _drawers_said(drw):
    """drawers (wx, wy, part) as "32, 30 (faces); 33, 30 (rails -x)" - by cell, eight at most"""
    by = {}
    for d in drw:
        by.setdefault((d[0], d[1]), set()).add(tuple(d))
    cs = sorted(by, key=lambda c: (c[1], c[0]))
    s = "; ".join("%d, %d (%s)" % (c + (_parts_said(by[c]),)) for c in cs[:8])
    return s + (" and %d more" % (len(cs) - 8) if len(cs) > 8 else "")


def is_noocc(ln):
    """a `noocclude` statement's line (SPEC.md 141.53) - or a `nohide` one (141.53.2), or an `unocclude` one
    (141.53.3): none lays a pixel, each only takes occluder records out (SPEC.md 141.58.85, 141.58.90, 141.58.95)"""
    return ln.split()[:1] in (["noocclude"], ["nohide"], ["unocclude"])


def _kind_word(st):
    """a statement's kind in the builder's words, lower case (the inspector's names: bbedit._plain_kind)"""
    try:
        import bbedit
        return bbedit._plain_kind(st).lower()
    except Exception:
        return st.kind


def line_map(old, new):
    """SPEC.md 141.58.85: {line in OLD: its line in NEW} for two texts that differ in their `noocclude` statements
    alone - the other lines, in order ({} when they are not as many)"""
    a = [i + 1 for i, ln in enumerate(old.split("\n")) if not is_noocc(ln)]
    b = [i + 1 for i, ln in enumerate(new.split("\n")) if not is_noocc(ln)]
    return dict(zip(a, b)) if len(a) == len(b) else {}


def derive(data, own0, own1, lmap=None, nh0=frozenset(), nh1=frozenset(), uo0=frozenset(), uo1=frozenset(),
           uopix=None):
    """SPEC.md 141.58.85: the overlay for the author's noocclude cells OWN1 off DATA, a real cut made with OWN0.  The
    compiler cuts no record for a ball position in a noocclude cell, and occ_data's `needs` of a record are the reach
    cells whose ball needs it (over the WHOLE reach), so a record whose every `needs` cell is noocclude now is one no
    position left needs: taken out, of both lists (one needed by none - the merge's, AV's residual - stays).  A
    flagged cell (OCC/OCCG) whose every rule record listed as flagging it is taken out loses its flag; one no record
    lists keeps it.  The cells hatched are the VOID no flight reaches (DATA's noocc beyond OWN0, 141.11.4.7) and
    OWN1.  A cell taken OUT of noocclude has no record in DATA (none was cut for it): its records come with the
    real cut.  LMAP (line_map) moves the rails' line numbers.  SPEC.md 141.58.90: NH0, NH1 the author's `nohide`
    DRAWERS (wx, wy, part) the same way - a record every drawer of which (its `own`: a cell and the PART of its
    drawing, 141.53.2) is named is taken out at once (the compiler drops a nohide part's PIXELS: a record it drew in
    part loses those with the real cut), and a drawer taken out of nohide has its records come with the real cut.
    SPEC.md 141.58.95: UO0, UO1 the `unocclude` statements (their keys) the same way - the pixels of those added
    (UOPIX(keys): {(x, y)} in the picture) taken out of every record of both lists at once, a record left with none
    taken out; one taken out has its records come with the real cut.  -> (the data, None when OWN1 is OWN0 - the real cut -
    else what it took out: {"n": records left in the list shown by default, "drop": (rule, shipped) taken out,
    "back": cells taken out of noocclude whose records are still to come, "said": the status's words})"""
    lmap = {k: v for k, v in (lmap or {}).items() if k != v}

    def rails(r):
        return [lmap.get(l_, l_) for l_ in r.get("rails") or ()]
    nh0, nh1 = frozenset(map(tuple, nh0 or ())), frozenset(map(tuple, nh1 or ()))
    uo0, uo1 = frozenset(uo0 or ()), frozenset(uo1 or ())
    if own1 == own0 and nh1 == nh0 and uo1 == uo0:
        if not lmap:
            return data, None
        out = dict(data)
        for k in ("records", "shipped"):
            if k in data:
                out[k] = [dict(r, rails=rails(r)) for r in data[k]]
        return out, None
    nooc = ({tuple(c) for c in data.get("noocc", ())} - set(own0)) | set(own1)

    def gone(r):
        return bool(r["needs"]) and all(tuple(c) in nooc for c in r["needs"]) or \
            bool(nh1) and bool(r["own"]) and all(_drw(o) in nh1 for o in r["own"])
    upx = uopix(uo1 - uo0) if uopix is not None and uo1 - uo0 else set()

    def trim(r):                                # (SPEC.md 141.58.95: the left-out pixels out of R's runs; None: none left)
        if not upx:
            return r
        runs = []
        for y, a, b in r["runs"]:
            x = a
            while x <= b:
                if (x, y) in upx:
                    x += 1
                    continue
                e = x
                while e + 1 <= b and (e + 1, y) not in upx:
                    e += 1
                runs.append([y, x, e])
                x = e + 1
        return dict(r, runs=runs) if runs else None
    out = dict(data)
    rid, recs = {}, []
    for r in data["records"]:
        r2 = None if gone(r) else trim(r)
        if r2 is not None:
            rid[r["id"]] = len(recs)
            recs.append(dict(r2, id=len(recs), rails=rails(r)))
    named, kept = set(), set()
    for r in data["records"]:
        for c in r.get("flags", ()):
            named.add(tuple(c))
            if r["id"] in rid:
                kept.add(tuple(c))
    out["records"] = recs
    if "shipped" in data:
        out["shipped"] = [dict(r, id=k, rails=rails(r), rule=[rid[i] for i in r.get("rule", ()) if i in rid])
                          for k, r in enumerate([r2 for r2 in (None if gone(r) else trim(r) for r in data["shipped"])
                                                 if r2 is not None])]
    out["cells"] = [[x, y, f] for x, y, f in data["cells"] if (x, y) not in named or (x, y) in kept]
    out["noocc"] = sorted(nooc)
    out["noocc_own"] = sorted(own1)
    out["nohide"] = out["nohide_own"] = sorted(nh1)
    out["unocc_own"] = sorted(uo1)
    add, back = set(own1) - set(own0), sorted(set(own0) - set(own1))
    nadd, nback = {d[:2] for d in nh1 - nh0}, sorted({d[:2] for d in nh0 - nh1})   # (the drawers' cells, 141.53.2)
    dr = len(data["records"]) - len(recs)
    ds = len(data["shipped"]) - len(out["shipped"]) if "shipped" in data else dr
    uadd, uback = uo1 - uo0, uo0 - uo1
    said = "%s record%s taken out for %s" % (format(ds, ","), "" if ds == 1 else "s", " and ".join(
        w for w in ("%d noocclude cell%s added" % (len(add), "" if len(add) == 1 else "s") if add or not (nadd or uadd)
                    else "", "%d nohide cell%s added" % (len(nadd), "" if len(nadd) == 1 else "s") if nadd else "",
                    "%d unocclude line%s added (%d px)" % (len(uadd), "" if len(uadd) == 1 else "s", len(upx))
                    if uadd else "")
        if w))
    if back:
        said += "; %d cell%s taken out of noocclude - their records show when the cut lands" % (
            len(back), "" if len(back) == 1 else "s")
    if nback:
        said += "; %d cell%s taken out of nohide - their records show when the cut lands" % (
            len(nback), "" if len(nback) == 1 else "s")
    if uback:
        said += "; %d unocclude line%s taken out - their records show when the cut lands" % (
            len(uback), "" if len(uback) == 1 else "s")
    back = back + [c for c in nback if c not in back]
    return out, {"n": len(out.get("shipped", recs)), "drop": (dr, ds), "back": back, "said": said}


def _bare(err):
    """a refusal without its file name, cut short for the status line"""
    err = err.split(": ", 1)[1] if ": " in err else err
    return err[:220]


def _ids(ks):
    s = ", ".join(map(str, ks[:6]))
    return (s + (" and %d more" % (len(ks) - 6) if len(ks) > 6 else "")) if ks else "none (AV's residual alone)"


def _cells(cs):
    cs = [tuple(c) for c in cs]
    s = "; ".join("%d, %d" % c for c in cs[:8])
    return s + (" and %d more" % (len(cs) - 8) if len(cs) > 8 else "")
