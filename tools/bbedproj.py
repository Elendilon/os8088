#!/usr/bin/env python3
"""bbedproj - THE COURSE BUILDER'S MODEL (SPEC.md 141.58.2, 141.58.3).

    python3 tools/bbedproj.py check COURSE.bbc [--strict] [--json]
    python3 tools/bbedproj.py show  COURSE.bbc [--json]          # the statements, their lines and kinds
    python3 tools/bbedproj.py add   COURSE.bbc 'prop bumper 14 19' [--after LINE]
    python3 tools/bbedproj.py set   COURSE.bbc LINE 'floor rect 6 9 11 14 flat 16'
    python3 tools/bbedproj.py move  COURSE.bbc LINE DX DY
    python3 tools/bbedproj.py remove COURSE.bbc LINE
    python3 tools/bbedproj.py shift COURSE.bbc DX DY [--prove]   # the WHOLE course (SPEC.md 141.58.57)

A `.bbc` course is its TEXT. Every edit rewrites only the lines it is about:
a changed statement keeps its indentation and its trailing comment, a new one
is inserted after the last statement of its kind, and every other byte -
comments, blank lines, order, line endings - is what was read. tools/bbcourse.py
stays the only judge of a course: this module reads statements with its
tokenizer and asks its parser, and never decides what is legal itself.

Nothing here needs Tk; tools/bbedit.py (the window) is a view of a Document
and does every edit through its methods, so a script or a test can do
anything the window can.
"""

import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbcourse as B  # noqa: E402

# The statements whose first operand is a SHAPE (SPEC.md 141.10.3, 141.24.4).
SHAPED = ("floor", "wall", "goal", "hole", "surface", "float", "guard", "water", "noocclude", "nohide", "archway",
          "gap")
MATERIALS = ("rubber", "steel", "glass")
# prop kinds that take a rectangle, not a cell (SPEC.md 141.38, 141.41)
RECT_PROPS = ("spikes", "membrane", "bridge")


class EditError(Exception):
    pass


# ----------------------------------------------------------------------------
# lines: indent, code, comment
# ----------------------------------------------------------------------------

def split_line(line):
    """-> (indent, code, comment): the comment from the first '#' outside a
    quoted string (with the spaces before it), the code without trailing
    spaces. Joined back they are the line."""
    n = len(line)
    i = 0
    while i < n and line[i] in " \t":
        i += 1
    indent = line[:i]
    j = i
    inq = False
    while j < n:
        c = line[j]
        if c == '"':
            inq = not inq
        elif c == "#" and not inq:
            break
        j += 1
    code = line[i:j]
    stripped = code.rstrip(" \t\r")
    comment = code[len(stripped):] + line[j:]
    return indent, stripped, comment


def tokens(code):
    """the statement's tokens as written: words and "quoted strings" (with
    their quotes), via bbcourse's own tokenizer"""
    return [('"%s"' % v) if k == '"' else v for k, v in B._tokens(code, "<line>")]


def join_tokens(toks):
    return " ".join(toks)


# ----------------------------------------------------------------------------
# coordinates: which tokens of a statement are world positions
# ----------------------------------------------------------------------------

def _isnum(t):
    try:
        float(t)
        return True
    except ValueError:
        return False


def coord_slots(toks):
    """-> [(index, axis)], axis 'x' or 'y' (a world cell) or 'a' / 's' (the
    screen axes of `band` and `box`: a = wx - wy, s = wx + wy). A statement
    with none (course, width, music, ...) answers []."""
    if not toks:
        return []
    st = toks[0]
    out = []

    def pair(i):
        if i + 1 < len(toks) and _isnum(toks[i]) and _isnum(toks[i + 1]):
            out.extend([(i, "x"), (i + 1, "y")])

    def shape(i):
        if i + 1 < len(toks) and toks[i] in ("half", "quarter"):     # `half right tile ...` (141.24.4)
            i += 2
        if i >= len(toks):
            return i
        k = toks[i]
        if k == "tile":
            pair(i + 1)
            return i + 3
        if k == "rect":
            pair(i + 1)
            pair(i + 3)
            return i + 5
        if k in ("band", "box"):
            for j, ax in zip(range(i + 1, i + 5), "aass"):
                if j < len(toks) and _isnum(toks[j]):
                    out.append((j, ax))
            return i + 5
        return i

    if st in SHAPED:
        i = shape(2 if st == "surface" else 1)
        while i < len(toks):                # clauses: a ramp's positions run along its axis
            if toks[i] in ("always", "ripple") and i + 2 < len(toks):     # water's ripple cells
                pair(i + 1)
                i += 3
            elif toks[i] == "ramp" and i + 3 < len(toks):
                ax = {"x": "x", "y": "y", "s": "s"}.get(toks[i + 1])
                if ax:
                    out.extend([(i + 2, ax), (i + 3, ax)])
                i += 4
            else:
                i += 1
    elif st == "prop" and len(toks) > 2:
        if toks[1] in RECT_PROPS and len(toks) > 5 and all(_isnum(t) for t in toks[2:6]):
            pair(2)
            pair(4)
        else:
            pair(2)
        for i, t in enumerate(toks):
            if t == "region" and i + 4 < len(toks):
                pair(i + 1)
                pair(i + 3)
    elif st in ("pit", "hump") and toks[1:2] == ["rect"]:      # SPEC.md 141.58.76: an AREA pit or hump
        pair(2)
        pair(4)
    elif st in ("start", "checkpoint", "cup", "clock", "spring", "hump", "arch", "lives", "pit"):
        pair(1)
    elif st == "way" and len(toks) >= 3:
        pair(1)
    elif st == "pad":
        pair(2 if toks[1:2] and toks[1] in MATERIALS else 3)
    elif st == "seesaw":
        pair(1)
        pair(3)
    elif st == "tube":
        pair(2)
        pair(4)
        for i, t in enumerate(toks):
            if t == "via":
                pair(i + 1)
    elif st == "chute":
        for i, t in enumerate(toks):
            if t == "way":
                pair(i + 1)
    elif st == "teleport":                  # SPEC.md 141.59.2: its pads (a cell, or a rect's two corners), its exit
        pair(2)
        if toks[4:5] != ["to"]:
            pair(4)
        if "to" in toks:
            pair(toks.index("to") + 1)
    return out


def world_slots(toks):
    """SPEC.md 141.58.57: EVERY world cell a statement names - coord_slots' positions, and the two kinds of cell
    that are not a part's position and so never move with a part: an `accept`'s cell (141.58.5) and a camera
    stop's `over` span (141.45.6). What a whole-course shift moves. -> [(index, axis)]"""
    out = list(coord_slots(toks))
    if not toks:
        return out
    if toks[0] == "accept" and len(toks) == 4 and _isnum(toks[2]) and _isnum(toks[3]):
        out += [(2, "x"), (3, "y")]
    elif toks[0] == "stop" and "over" in toks:
        k = toks.index("over")
        if len(toks) == k + 5 and all(_isnum(t) for t in toks[k + 1:]):
            out += [(k + 1, "x"), (k + 2, "y"), (k + 3, "x"), (k + 4, "y")]
    elif toks[0] == "art" and len(toks) >= 4:       # SPEC.md 141.58.89: a WORLD art's X Y are the projection's
        if "world" in toks[4:] and _isnum(toks[2]) and _isnum(toks[3]):     # pixels: the cells' move, 16 (dx -
            out += [(2, "px"), (3, "py")]           # dy) and 8 (dx + dy) (a legacy art's are the picture's, and
        if "on" in toks[4:]:                        # the shift keeps the picture); the cell it stands ON moves
            k = toks.index("on", 4)                 # with the cells in both forms (141.58.88)
            if k + 2 < len(toks) and _isnum(toks[k + 1]) and _isnum(toks[k + 2]):
                out += [(k + 1, "x"), (k + 2, "y")]
    elif toks[0] == "unocclude" and len(toks) >= 4 and _isnum(toks[1]) and _isnum(toks[2]):    # SPEC.md 141.53.3:
        out += [(1, "px"), (2, "py")]               # its window's pixels are the projection's, from the origin (the
        if "by" in toks[4:]:                        # cells' move, as a world art's), and its `by` cells move with
            k = toks.index("by", 4) + 1             # the cells
            while k + 1 < len(toks) and _isnum(toks[k]) and _isnum(toks[k + 1]):
                out += [(k, "x"), (k + 1, "y")]
                k += 2
    return out


def tele_exit_slots(toks):
    """a teleport's EXIT cell's slots ([] for any other statement): a teleport's pads and its exit are far apart,
    so moving the pads (a drag, a nudge, a block that does not hold the exit's floor) leaves the exit where it is
    (SPEC.md 141.58.93)"""
    if toks[:1] != ["teleport"] or "to" not in toks:
        return []
    i = toks.index("to") + 1
    return [(i, "x"), (i + 1, "y")] if i + 1 < len(toks) and _isnum(toks[i]) and _isnum(toks[i + 1]) else []


def part_slots(toks):
    """coord_slots, less a teleport's exit (tele_exit_slots): what moving a PART moves"""
    ex = set(tele_exit_slots(toks))
    return [s for s in coord_slots(toks) if s not in ex]


def shifted_code(code, dx, dy, slots=None):
    """CODE (one statement) with every world position moved by (DX, DY): coord_slots' by default (an art's world
    pixels, world_slots' "px" and "py", by the projection's 16 (dx - dy) and 8 (dx + dy))"""
    toks = tokens(code)
    d = {"x": dx, "y": dy, "a": dx - dy, "s": dx + dy, "px": 16 * (dx - dy), "py": 8 * (dx + dy)}
    for i, ax in (slots or coord_slots)(toks):
        toks[i] = _shift(toks[i], d[ax])
    return join_tokens(toks)


GRID_LO, GRID_HI = 3, 252       # every SOLID cell inside 3 .. 252 on both axes (bbcourse.build_tiles, 141.10.3)
_GRID_ERR = re.compile(r"tile \((-?\d+), (-?\d+)\) is solid outside 3 \.\. 252")
# statements a course holds once (or that are the course's settings): never copied (SPEC.md 141.58.57)
CLIP_SINGLE = ("start",)


def _shift(tok, d):
    if "." in tok:
        v = float(tok) + d
        return ("%g" % v)
    return str(int(tok) + d)


# ----------------------------------------------------------------------------
# the document
# ----------------------------------------------------------------------------

class Statement(object):
    __slots__ = ("line", "indent", "code", "comment", "toks")

    def __init__(self, line, raw):
        self.line = line                    # 1-based, as bbcourse reports lines
        self.indent, self.code, self.comment = split_line(raw)
        self.toks = tokens(self.code) if self.code else []

    @property
    def kind(self):
        return self.toks[0] if self.toks else None

    @property
    def subkind(self):
        """'prop windmill', 'surface ice', 'tube launch', ... or the kind"""
        if self.kind in ("prop", "surface", "tube") and len(self.toks) > 1:
            return "%s %s" % (self.kind, self.toks[1])
        return self.kind

    def text(self):
        return self.indent + self.code + self.comment


def file_stamp(path):
    try:
        st = os.stat(path)
        with open(path, "rb") as f:
            h = hashlib.sha1(f.read()).hexdigest()
        return (st.st_size, h)
    except OSError:
        return None


class Document(object):
    """one course: its lines, undo and redo, and the file it came from"""

    UNDO_MAX = 500

    def __init__(self, text="", path=None):
        self.path = path
        self.eol = "\r\n" if "\r\n" in text else "\n"
        self.final_eol = text.endswith("\n")
        body = text[:-len(self.eol)] if self.final_eol and text.endswith(self.eol) else text
        self.lines = body.split(self.eol) if body else []
        self.undo_stack = []
        self.redo_stack = []
        self.stamp = None
        self.saved_text = text
        self.listeners = []
        self._analysis = None
        self.auto_mouth = set()     # SPEC.md 141.58.41: the tube statements whose mouth HEIGHT the builder wrote

    # -- files --------------------------------------------------------------
    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="ascii", newline="") as f:
            text = f.read()
        d = cls(text, path)
        d.stamp = file_stamp(path)
        return d

    def text(self):
        t = self.eol.join(self.lines)
        return t + self.eol if self.final_eol else t

    def changed_on_disk(self):
        """True when the file is not what was loaded or last saved (SPEC.md 141.58.3)"""
        return self.path is not None and self.stamp is not None and file_stamp(self.path) != self.stamp

    def save(self, path=None, force=False):
        path = path or self.path
        if path is None:
            raise EditError("no file to save to")
        if not force and path == self.path and self.changed_on_disk():
            raise EditError("%s changed on disk since it was opened; save again to overwrite it" % path)
        with open(path, "w", encoding="ascii", newline="") as f:
            f.write(self.text())
        self.path = path
        self.stamp = file_stamp(path)
        self.saved_text = self.text()
        self._notify("save")

    @property
    def dirty(self):
        return self.text() != self.saved_text

    # -- reading ------------------------------------------------------------
    def statements(self):
        out = []
        for i, raw in enumerate(self.lines, 1):
            s = Statement(i, raw)
            if s.toks:
                out.append(s)
        return out

    def statement(self, line):
        if not 1 <= line <= len(self.lines):
            raise EditError("there is no line %d" % line)
        s = Statement(line, self.lines[line - 1])
        if not s.toks:
            raise EditError("line %d is not a statement" % line)
        return s

    def analysis(self):
        """the course as bbcourse reads it, cached until the next edit"""
        if self._analysis is None:
            self._analysis = analyse(self.text(), self.path or "<course>")
        return self._analysis

    # -- editing (every edit goes through _commit) ----------------------------
    def _commit(self, label, newlines):
        if newlines == self.lines:
            return False
        self.undo_stack.append((label, self.lines))
        del self.undo_stack[:-self.UNDO_MAX]
        self.redo_stack = []
        self.lines = newlines
        self._analysis = None
        self._notify(label)
        return True

    def group(self, label):
        """`with doc.group("label"):` - every edit inside is ONE undo step"""
        doc = self

        class _G(object):
            def __enter__(self_):
                self_.n = len(doc.undo_stack)
                return doc

            def __exit__(self_, et, ev, tb):
                if len(doc.undo_stack) > self_.n + 1:
                    first = doc.undo_stack[self_.n]
                    del doc.undo_stack[self_.n:]
                    doc.undo_stack.append((label, first[1]))
                return False
        return _G()

    def undo(self):
        if not self.undo_stack:
            return None
        label, lines = self.undo_stack.pop()
        self.redo_stack.append((label, self.lines))
        self.lines = lines
        self._analysis = None
        self._notify("undo " + label)
        return label

    def redo(self):
        if not self.redo_stack:
            return None
        label, lines = self.redo_stack.pop()
        self.undo_stack.append((label, self.lines))
        self.lines = lines
        self._analysis = None
        self._notify("redo " + label)
        return label

    def _notify(self, what):
        for fn in list(self.listeners):
            fn(what)

    def set_statement(self, line, code, label=None):
        """replace line LINE's statement with CODE, keeping its indentation and
        comment (the comment keeps its column when the new code fits)"""
        s = self.statement(line)
        code = code.strip()
        if not code:
            raise EditError("an empty statement; use remove")
        comment = s.comment
        if comment.strip():
            col = len(s.indent) + len(s.code) + (len(comment) - len(comment.lstrip(" \t")))
            pad = max(1, col - len(s.indent) - len(code))
            comment = " " * pad + comment.lstrip(" \t")
        new = list(self.lines)
        new[line - 1] = s.indent + code + comment
        self._carry_mouth(s.code, code)
        return self._commit(label or "edit line %d" % line, new)

    def set_text(self, text, label=None):
        """the whole course replaced by TEXT (the Source tab's Apply, SPEC.md 141.58.38) as ONE edit; its line
        ends are the file's own whatever TEXT uses"""
        body = text.replace("\r\n", "\n")
        if body.endswith("\n"):
            body = body[:-1]
        return self._commit(label or "edit the source", body.split("\n") if body else [])

    def set_many(self, codes, label=None):
        """replace several statements in ONE edit (one undo step): {line: code}"""
        new = list(self.lines)
        for line, code in codes.items():
            st = self.statement(line)
            comment = st.comment
            if comment.strip():
                col = len(st.indent) + len(st.code) + (len(comment) - len(comment.lstrip(" \t")))
                comment = " " * max(1, col - len(st.indent) - len(code)) + comment.lstrip(" \t")
            new[line - 1] = st.indent + code.strip() + comment
            self._carry_mouth(st.code, code.strip())
        return self._commit(label or "edit %d lines" % len(codes), new)

    # -- SPEC.md 141.58.41: a mouth height the builder wrote, not the author ---------------------------------
    def _carry_mouth(self, old, new):
        """a statement rewritten in place (moved, reshaped): when its mouth height was the builder's and stays the
        same, the new text's is the builder's too - a height changed is the author's"""
        if old in self.auto_mouth and mouth_height(old) is not None and mouth_height(new) == mouth_height(old):
            self.auto_mouth.add(new)

    def is_auto_mouth(self, line):
        try:
            return self.statement(line).code in self.auto_mouth
        except EditError:
            return False

    def fit_mouth(self, line, h2, label=None):
        """line LINE's tube with its mouth at H2 half units - still the builder's height"""
        s = self.statement(line)
        toks = list(s.toks)
        i = toks.index("height", 1)
        toks[i + 1] = ("%d" % (h2 // 2)) if h2 % 2 == 0 else ("%g" % (h2 / 2.0))
        code = join_tokens(toks)
        r = self.set_statement(line, code, label or "fit a tube's mouth")
        self.auto_mouth.add(code)
        return r

    def moved_code(self, line, dx, dy):
        """line LINE's statement moved by (DX, DY), as code (no edit)"""
        st = self.statement(line)
        slots = part_slots(st.toks)
        if not slots:
            raise EditError("line %d (%s) has no position to move" % (line, st.kind))
        toks = list(st.toks)
        d = {"x": dx, "y": dy, "a": dx - dy, "s": dx + dy}
        for i, ax in slots:
            toks[i] = _shift(toks[i], d[ax])
        return join_tokens(toks)

    def move_many(self, lines, dx, dy, label=None):
        """move several statements in ONE edit"""
        return self.set_many({ln: self.moved_code(ln, dx, dy) for ln in lines}, label or "move")

    def set_tokens(self, line, toks, label=None):
        return self.set_statement(line, join_tokens(toks), label)

    def insert(self, code, after=None, label=None):
        """add statement CODE after line AFTER (default: after the last
        statement of its kind, else at the end). -> its line number"""
        code = code.strip()
        kind = code.split()[0] if code else None
        if not kind:
            raise EditError("an empty statement")
        if after is None:
            same = [s.line for s in self.statements() if s.kind == kind]
            after = same[-1] if same else len(self.lines)
            while after > 0 and after == len(self.lines) and not self.lines[after - 1].strip():
                after -= 1
        new = list(self.lines)
        new.insert(after, code)
        self._commit(label or "add %s" % kind, new)
        return after + 1

    def auto_uses(self):
        """add the family a refusal names (`uses NAME`, SPEC.md 141.25.6.4) to the course's `uses` line, as
        often as the refusals name one - and take out a family whose last element the edit removed; part of
        the edit that needed it (one undo step). -> names added (a removed one as -NAME)"""
        import re
        added = []
        for _ in range(8):
            err = analyse(self.text(), self.path or "<course>")["error"] or ""
            m = re.search(r"uses (\w+), and no element of it is placed", err)
            if m and "-" + m.group(1) not in added:     # (the last of a family deleted: its name goes too)
                fam = m.group(1)
                us = [st for st in self.statements() if st.kind == "uses" and fam in st.toks[1:]]
                if not us:
                    break
                st, new = us[0], list(self.lines)
                rest = [t for t in st.toks[1:] if t != fam]
                if rest:
                    new[st.line - 1] = st.indent + join_tokens(["uses"] + rest) + st.comment
                else:
                    del new[st.line - 1]
                self.lines = new
                self._analysis = None
                added.append("-" + fam)
                continue
            m = re.search(r"`uses (\w+)`", err)
            if not m or m.group(1) in added:
                break
            fam = m.group(1)
            us = [st for st in self.statements() if st.kind == "uses"]
            new = list(self.lines)
            if us:
                st = us[0]
                new[st.line - 1] = st.indent + join_tokens(st.toks + [fam]) + st.comment
            else:
                anchor = [st.line for st in self.statements() if st.kind in ("ball", "width", "course")]
                new.insert(anchor[-1] if anchor else 0, "uses %s" % fam)
            self.lines = new                # (folded into the edit that needed it: no undo step of its own)
            self._analysis = None
            added.append(fam)
        if added:
            self._notify("uses " + " ".join(added).replace("-", "no more "))
        return added

    # -- the ground as ONE LAYER of cells (SPEC.md 141.58.13) ---------------------
    def _ground_shape(self, st):
        """(index, (x0, y0, x1, y1) end-exclusive) of a statement's `tile` or `rect` shape - one a piece can be
        cut out of - or None (a band, a box, a half or a quarter: never split)"""
        t = st.toks
        i = 2 if st.kind == "surface" else 1
        if i < len(t) and t[i] in ("half", "quarter"):
            return None
        try:
            if i < len(t) and t[i] == "tile":
                x, y = int(t[i + 1]), int(t[i + 2])
                return i, (x, y, x + 1, y + 1), 3
            if i < len(t) and t[i] == "rect":
                return i, tuple(int(t[i + k]) for k in range(1, 5)), 5
        except (ValueError, IndexError):
            return None
        return None

    def replace_area(self, area, ground=(), then=(), kinds=("floor", "wall", "goal", "hole"),
                     surfaces=False, label=None):
        """ONE edit: cut the AREA (x0, y0, x1, y1, cells inclusive) out of every `tile`/`rect` statement of
        KINDS (and of `surface`s when SURFACES) - each keeps its own clauses, so a ramp's pieces keep its
        plane - then add the GROUND statements after the course's last ground statement and the THEN
        statements after the last of their own kind. A shape that cannot be cut (band, box, half,
        quarter) is left, and the new ground, coming later, lies over it. -> the line of the first added"""
        areas = list(area) if area and isinstance(area[0], (tuple, list)) else ([area] if area else [])
        cut_kinds = tuple(kinds) + (("surface",) if surfaces else ())
        lines = list(self.lines)
        for ar in areas:
            lines, last_ground = self._cut(lines, ar, cut_kinds)
        if not areas:
            last_ground = max([j + 1 for j, raw in enumerate(lines) if Statement(j + 1, raw).kind in
                               ("floor", "wall", "goal", "hole", "surface", "float")] or [len(lines)])
        new = lines
        for code in ground:
            new.insert(last_ground, code)
            last_ground += 1
        first = last_ground - len(ground) + 1 if ground else None
        for code in then:
            kind = code.split()[0]
            same = [j for j, raw in enumerate(new) if Statement(j + 1, raw).kind == kind]
            at = same[-1] + 1 if same else len(new)
            while at > 0 and at == len(new) and not new[at - 1].strip():
                at -= 1
            new.insert(at, code)
            if first is None:
                first = at + 1
        self._commit(label or "change the area", new)
        return first

    def _cut(self, lines, area, cut_kinds, skip=None):
        """LINES with AREA cut out of every statement of CUT_KINDS; -> (lines, the index after the last
        ground statement). SKIP (a set of 1-based line numbers in LINES) are left whole, and are renumbered into
        the result in place (SPEC.md 141.58.57: a moved block is not cut by its own landing)"""
        ax0, ay0, ax1, ay1 = area[0], area[1], area[2] + 1, area[3] + 1
        new = []
        last_ground = 0
        kept = set()
        for i, raw in enumerate(lines, 1):
            st = Statement(i, raw)
            if skip is not None and i in skip:
                new.append(raw)
                kept.add(len(new))
                if st.kind in ("floor", "wall", "goal", "hole", "surface", "float"):
                    last_ground = len(new)
                continue
            if st.kind not in cut_kinds:
                new.append(raw)
                if st.kind in ("floor", "wall", "goal", "hole", "surface", "float"):
                    last_ground = len(new)
                continue
            sh = self._ground_shape(st)
            if not sh:
                new.append(raw)
                last_ground = len(new)
                continue
            k, (x0, y0, x1, y1), n = sh
            ix0, iy0, ix1, iy1 = max(x0, ax0), max(y0, ay0), min(x1, ax1), min(y1, ay1)
            if ix0 >= ix1 or iy0 >= iy1:            # untouched
                new.append(raw)
                last_ground = len(new)
                continue
            pieces = []
            if iy0 > y0:
                pieces.append((x0, y0, x1, iy0))
            if iy1 < y1:
                pieces.append((x0, iy1, x1, y1))
            if ix0 > x0:
                pieces.append((x0, iy0, ix0, iy1))
            if ix1 < x1:
                pieces.append((ix1, iy0, x1, iy1))
            for j, (p0, q0, p1, q1) in enumerate(pieces):
                shape = ["tile", str(p0), str(q0)] if (p1 - p0, q1 - q0) == (1, 1) else \
                    ["rect", str(p0), str(q0), str(p1), str(q1)]
                code = join_tokens(st.toks[:k] + shape + st.toks[k + n:])
                new.append(st.indent + code + (st.comment if j == 0 else ""))
                last_ground = len(new)
        if skip is not None:
            self._cut_kept = kept
        return new, last_ground

    def auto_band(self):
        """SPEC.md 141.58.13: a course whose floors (and the flight past their edges) leave its picture - the
        diagonal band its `width` (word columns, 64 - 160 in 8s) and `origin` draw - gets the `origin` that
        centres them; failing that the SMALLEST wider `width` that holds them, centred. Never past 160 (1,280
        px): then it is left refused, for the author. Folded into the edit that needed it. -> what was done,
        in words, or None"""
        a = analyse(self.text(), self.path or "<course>")
        b = a.get("band")
        if not b or not b["out"]:
            return None
        lo, hi = b["span"]
        sts = {st.kind: st for st in self.statements()}
        for width in range(b["width"], B.COLS_MAX + 1, 8):
            W = width * 8
            xmin, xmax = 24 - 16 * lo, W - 24 - 16 * hi - 1       # 16 lo + x0 - 24 >= 0, 16 hi + x0 + 23 < W
            if xmin > xmax:
                continue
            x0 = 16 * int(round(((xmin + xmax) / 2.0) / 16))
            while x0 < xmin:
                x0 += 16
            while x0 > xmax:
                x0 -= 16
            if not xmin <= x0 <= xmax:
                continue
            saved = list(self.lines)
            new = list(self.lines)
            done = []
            if width != b["width"]:
                if "width" in sts:
                    st = sts["width"]
                    new[st.line - 1] = st.indent + "width %d" % width + st.comment
                done.append("widened the picture to %d columns (%d px)" % (width, 8 * width))
            org = None if x0 == width * 4 else "origin %d" % x0
            if "origin" in sts:
                st = sts["origin"]
                if org:
                    new[st.line - 1] = st.indent + org + st.comment
                else:
                    del new[st.line - 1]
            elif org:
                new.insert(sts["width"].line if "width" in sts else 1, org)
            if org and width == b["width"]:
                done.append("moved the picture across (origin %d)" % x0)
            self.lines = new
            self._analysis = None
            if analyse(self.text(), self.path or "<course>").get("band", {}).get("out"):
                self.lines = saved
                self._analysis = None
                continue
            self._notify("band")
            return " and ".join(done) or None
        return None

    # -- SPEC.md 141.58.57: the whole course moved, a block moved, copy and paste ------------------------------
    def shifted_lines(self, dx, dy, lines=None):
        """LINES (default the document's) with every world cell of every statement moved by (DX, DY)
        (world_slots: positions, an accept's cell, a stop's span) and the picture's `origin` moved back by
        16 (dx - dy) px, so every cell draws at the same place in the picture: the same course, elsewhere on
        the grid. A comment and a statement with no cell are untouched"""
        lines = list(self.lines if lines is None else lines)
        width, org = 64, None
        for i, raw in enumerate(lines):
            st = Statement(i + 1, raw)
            if not st.toks:
                continue
            if st.kind == "width" and len(st.toks) == 2 and st.toks[1].isdigit():
                width = int(st.toks[1])
            elif st.kind == "origin" and len(st.toks) == 2 and _isnum(st.toks[1]):
                org = i
            slots = world_slots(st.toks)
            if slots:
                lines[i] = st.indent + shifted_code(st.code, dx, dy, world_slots) + st.comment
        if dx != dy:
            x0 = int(Statement(org + 1, lines[org]).toks[1]) if org is not None else 4 * width
            x0 -= 16 * (dx - dy)
            if org is not None:
                st = Statement(org + 1, lines[org])
                if x0 == 4 * width and not st.comment.strip():
                    del lines[org]
                else:
                    lines[org] = st.indent + "origin %d" % x0 + st.comment
            elif x0 != 4 * width:
                at = next((i + 1 for i, raw in enumerate(lines) if Statement(i + 1, raw).kind == "width"),
                          next((i + 1 for i, raw in enumerate(lines) if Statement(i + 1, raw).kind == "course"), 0))
                lines.insert(at, "origin %d" % x0)
        return lines

    def shift_course(self, dx, dy, label=None):
        """the whole course moved by (DX, DY) cells as ONE edit (shifted_lines)"""
        return self._commit(label or "move the whole course", self.shifted_lines(dx, dy))

    def grid_extent(self):
        """(x0, y0, x1, y1) inclusive: the SOLID cells' extent as the compiler lays them, wherever the course is -
        found by laying a copy moved to the grid's middle, so a course already past the edge is measured too.
        -> None when it does not lay out for another reason, or 'wide' when it is wider than the grid itself"""
        xs, ys = [], []
        for st in self.statements():
            for i, ax in coord_slots(st.toks):
                if ax in "xy" and _isnum(st.toks[i]):
                    (xs if ax == "x" else ys).append(float(st.toks[i]))
        px = 128 - int((min(xs) + max(xs)) // 2) if xs else 0
        py = 128 - int((min(ys) + max(ys)) // 2) if ys else 0
        text = self.eol.join(self.shifted_lines(px, py))
        try:
            tiles = B.build_tiles(B.parse(text, self.path or "<course>"))
        except B.CourseError as e:
            return "wide" if _GRID_ERR.search(str(e)) else None
        except Exception:
            return None
        if not tiles:
            return None
        return (min(x for x, _y in tiles) - px, min(y for _x, y in tiles) - py,
                max(x for x, _y in tiles) - px, max(y for _x, y in tiles) - py)

    def shift_needed(self):
        """the smallest whole-cell (dx, dy) that brings every solid cell inside 3 .. 252, preferring an EVEN
        dx + dy (the floor's checker is by cell parity, so an odd shift swaps its two colours: SPEC.md 141.58.57).
        -> (dx, dy), (0, 0) when it is inside already, or the reason there is no room, in words"""
        ext = self.grid_extent()
        if ext is None:
            return "the course does not lay out, so the builder cannot tell how far to move it"
        span = GRID_HI - GRID_LO + 1
        if ext == "wide":
            return ("the course is wider than the game's grid (%d cells each way, x and y from %d to %d), so "
                    "there is no room to move it over" % (span, GRID_LO, GRID_HI))
        x0, y0, x1, y1 = ext
        need = []
        for lo, hi, ax in ((x0, x1, "x"), (y0, y1, "y")):
            if hi - lo + 1 > span:
                return ("the course would be %d cells along %s, and the game's grid holds %d (%d to %d): there is "
                        "no room to move the course over" % (hi - lo + 1, ax, span, GRID_LO, GRID_HI))
            need.append(GRID_LO - lo if lo < GRID_LO else GRID_HI - hi if hi > GRID_HI else 0)
        dx, dy = need

        def fits(dx_, dy_):
            return GRID_LO <= x0 + dx_ and x1 + dx_ <= GRID_HI and GRID_LO <= y0 + dy_ and y1 + dy_ <= GRID_HI
        if (dx + dy) % 2 == 0:
            return dx, dy
        sx = 1 if dx > 0 else -1 if dx < 0 else 0
        sy = 1 if dy > 0 else -1 if dy < 0 else 0
        for c in ((dx + sx, dy) if sx else None, (dx, dy + sy) if sy else None,
                  (dx, dy + 1), (dx, dy - 1), (dx + 1, dy), (dx - 1, dy)):
            if c and fits(*c):
                return c
        return dx, dy

    def auto_shift(self):
        """SPEC.md 141.58.57: an edit that put a solid cell past the grid's edge (3 .. 252) moves the WHOLE course
        back inside, by shift_needed's offset, when there is room - folded into the edit that needed it (one undo
        step). A pathway (path.bbc) is never moved. -> None (nothing to do), {"moved": (dx, dy)} or
        {"refused": the reason in words}"""
        a = analyse(self.text(), self.path or "<course>")
        if not a["error"] or not _GRID_ERR.search(a["error"]):
            return None
        if a["src"] is not None and getattr(a["src"], "pathway", None) is not None:
            return None
        n = self.shift_needed()
        if isinstance(n, str):
            return {"refused": n}
        if n == (0, 0):
            return None
        self.lines = self.shifted_lines(*n)
        self._analysis = None
        self._notify("shift")
        return {"moved": n}

    def block_codes(self, lines, dx, dy):
        """LINES' statements as move_block writes them, {line: code}: each moved whole, but a teleport's exit only
        when the block holds the floor, wall or goal under it (part_slots, SPEC.md 141.58.93)"""
        held = set()
        for ln in lines:
            st = self.statement(ln)
            if st.kind in ("floor", "wall", "goal"):
                sh = self._ground_shape(st)
                if sh:
                    x0, y0, x1, y1 = sh[1]
                    held.update((x, y) for x in range(x0, x1) for y in range(y0, y1))
        out = {}
        for ln in lines:
            st = self.statement(ln)
            if not coord_slots(st.toks):
                continue
            ex = tele_exit_slots(st.toks)
            whole = not ex or (int(float(st.toks[ex[0][0]])), int(float(st.toks[ex[1][0]]))) in held
            out[ln] = shifted_code(st.code, dx, dy, None if whole else part_slots)
        return out

    def move_block(self, lines, dx, dy, label=None):
        """SPEC.md 141.58.57: several statements (LINES, with whatever rides with them) moved together by
        (DX, DY) as ONE edit: each rewritten in its own place, and the ground they land on (floor, wall, goal,
        hole and paint not in the block) cut away under the block's floors, walls, goals and holes, so the
        block lies on top - the ground is one layer (141.58.13). -> the block's codes after the move"""
        lines = sorted(set(lines))
        new = list(self.lines)
        codes, areas = [], []
        shifted = self.block_codes(lines, dx, dy)
        for ln in lines:
            st = self.statement(ln)
            if ln not in shifted:
                continue
            code = shifted[ln]
            new[ln - 1] = st.indent + code + st.comment
            codes.append(code)
            if st.kind in ("floor", "wall", "goal", "hole"):
                sh = self._ground_shape(Statement(ln, new[ln - 1]))
                if sh:
                    x0, y0, x1, y1 = sh[1]
                    areas.append((x0, y0, x1 - 1, y1 - 1))
        if not codes:
            raise EditError("nothing selected has a position to move")
        skip = set(lines)
        for ar in areas:
            new, _lg = self._cut(new, ar, ("floor", "wall", "goal", "hole", "surface"), skip=skip)
            skip = self._cut_kept
        self._commit(label or "move %d parts" % len(codes), new)
        return codes

    def lines_of(self, codes):
        """the lines holding CODES (each once, the LAST such statement first: a paste lands after its
        originals) -> [line]"""
        want = {}
        for c in codes:
            c = join_tokens(tokens(c))
            want[c] = want.get(c, 0) + 1
        out = []
        for st in reversed(self.statements()):
            c = join_tokens(st.toks)
            if want.get(c):
                want[c] -= 1
                out.append(st.line)
        return sorted(out)

    def copy_codes(self, lines):
        """SPEC.md 141.58.57: what Copy takes of LINES - each statement's code, comments left behind - and what it
        leaves: a course's settings (no position) and what it holds once (the start). -> (codes, [skipped kind])"""
        codes, skipped = [], []
        for ln in sorted(set(lines)):
            try:
                st = self.statement(ln)
            except EditError:
                continue
            if not coord_slots(st.toks) or st.kind in CLIP_SINGLE:
                skipped.append(st.kind)
            else:
                codes.append(join_tokens(st.toks))
        return codes, skipped

    def paste_plan(self, text, at=None):
        """SPEC.md 141.58.57: TEXT (statements, a line each: this builder's copy, or any course's text) made ready
        to paste: settings and singletons left out, a route BRANCH renamed to a name this course does not use (the
        pasted points are a branch of their own), a pathway pad refused - then moved so the set's first part
        in reading order (topmost, then leftmost) has its top-left on AT (a cell), or else by (k, k), the smallest k >= 1 that puts no statement exactly where one
        already is. -> (codes, (dx, dy), [notes]); codes [] when nothing is left"""
        notes, skipped, codes = [], [], []
        for raw in text.replace("\r\n", "\n").split("\n"):
            try:
                st = Statement(0, raw)
            except Exception:
                continue
            if not st.toks:
                continue
            if st.kind == "pad" and len(st.toks) > 1 and st.toks[1].isdigit():
                notes.append("a pathway pad is laid on the Map tab, not pasted")
                continue
            if not coord_slots(st.toks) or st.kind in CLIP_SINGLE:
                skipped.append(st.kind)
                continue
            codes.append(st.code)
        if skipped:
            names = sorted(set(skipped))
            notes.append("left out %s: a course has one of %s" % (", ".join("`%s`" % k for k in names),
                                                                   "each" if len(names) > 1 else "it"))
        used = {st.toks[st.toks.index("branch") + 1] for st in self.statements()
                if st.kind == "way" and "branch" in st.toks[:-1]}
        ren = {}
        for i, c in enumerate(codes):
            t = tokens(c)
            if t[0] == "way" and "branch" in t[:-1]:
                k = t.index("branch") + 1
                old = t[k]
                if old not in ren:
                    n = 2
                    while True:
                        cand = (old[:5 - len(str(n))] + str(n))
                        if cand not in used and cand not in ren.values():
                            break
                        n += 1
                    ren[old] = cand
                t[k] = ren[old]
                codes[i] = join_tokens(t)
        for o, n_ in sorted(ren.items()):
            notes.append("route branch %s pasted as %s (a branch of its own)" % (o, n_))
        if not codes:
            return [], (0, 0), notes
        if at is not None:
            # SPEC.md 141.58.60: the FIRST PART in reading order (the topmost, then the leftmost of those) lands
            # on AT, the rest keeping their places around it. The set's bounding corner was the anchor, and for
            # a diagonal pair that corner is an empty cell, so nothing landed where the author pointed
            anchors = []
            for c in codes:
                t = tokens(c)
                xs = [int(float(t[i])) for i, ax in coord_slots(t) if ax == "x" and _isnum(t[i])]
                ys = [int(float(t[i])) for i, ax in coord_slots(t) if ax == "y" and _isnum(t[i])]
                if xs and ys:
                    anchors.append((min(ys), min(xs)))
            if anchors:
                ay, ax_ = min(anchors)
                dx, dy = at[0] - ax_, at[1] - ay
            else:
                dx, dy = 0, 0
        else:
            have = {join_tokens(st.toks) for st in self.statements()}
            k = 1
            while k < 64 and any(shifted_code(c, k, k) in have for c in codes):
                k += 1
            dx = dy = k
        return [shifted_code(c, dx, dy) for c in codes], (dx, dy), notes

    def paste(self, codes, label=None):
        """CODES (paste_plan's) added as ONE edit: ground (floor, wall, goal, hole, its paint and hang) laid over
        what is under it the way an area is changed (replace_area: cut, then added after the last ground), every
        other statement after the last of its kind. -> CODES"""
        ground = [c for c in codes if c.split()[0] in ("floor", "wall", "goal", "hole", "surface", "float")]
        then = [c for c in codes if c not in ground]
        areas = []
        for c in ground:
            st = Statement(0, c)
            if st.kind in ("floor", "wall", "goal", "hole"):
                sh = self._ground_shape(st)
                if sh:
                    x0, y0, x1, y1 = sh[1]
                    areas.append((x0, y0, x1 - 1, y1 - 1))
        self.replace_area(areas, ground=ground, then=then, surfaces=True, label=label or "paste")
        return list(codes)

    def tidy(self, near=None, label=None):
        """SPEC.md 141.58.14: rejoin ground statements of ONE kind and the SAME clauses (a ramp's are its
        plane, so its pieces rejoin too) into the fewest rectangles. Only statements with no comment of their
        own, laid by `tile` or `rect`, touching NEAR (cells x0, y0, x1, y1 inclusive, grown by one) when given,
        and whose cells no other ground statement covers. -> True when something was rejoined"""
        groups = {}
        sts = [st for st in self.statements() if st.kind in ("floor", "wall", "goal", "hole", "surface", "float")]
        cover = {}
        for st in sts:
            sh = self._ground_shape(st)
            if not sh:
                continue
            k, (x0, y0, x1, y1), n = sh
            for x in range(x0, x1):
                for y in range(y0, y1):
                    cover.setdefault((st.kind == "surface" or st.kind == "float", x, y), []).append(st.line)
        for st in sts:
            sh = self._ground_shape(st)
            if not sh or st.comment.strip():
                continue
            k, (x0, y0, x1, y1), n = sh
            key = (st.kind, tuple(st.toks[:k]), tuple(st.toks[k + n:]), st.indent)
            groups.setdefault(key, []).append((st, (x0, y0, x1, y1)))
        new = list(self.lines)
        drop = set()
        changed = False
        for key, members in groups.items():
            if len(members) < 2:
                continue
            if near:
                nx0, ny0, nx1, ny1 = near[0] - 1, near[1] - 1, near[2] + 2, near[3] + 2
                if not any(r[0] < nx1 and r[2] > nx0 and r[1] < ny1 and r[3] > ny0 for _s, r in members):
                    continue
            mine = {m[0].line for m in members}
            lo_l, hi_l = min(mine), max(mine)
            cells = set()
            clash = False
            lay = key[0] in ("surface", "float")
            for st, (x0, y0, x1, y1) in members:
                for x in range(x0, x1):
                    for y in range(y0, y1):
                        cells.add((x, y))
                        # the rejoined statement takes the FIRST member's place: a statement over this cell
                        # that a LATER member overrode would then win the cell - a different course
                        if any(l_ not in mine and lo_l < l_ < st.line for l_ in cover.get((lay, x, y), [])):
                            clash = True
            if clash:
                continue
            rects = _rects(cells)
            if len(rects) >= len(members):
                continue
            st0, _r = members[0]
            k = self._ground_shape(st0)[0]
            head, tail = list(key[1]), list(key[2])
            codes = [join_tokens(head + (["tile", str(a), str(b)] if (c - a, d - b) == (1, 1) else
                                         ["rect", str(a), str(b), str(c), str(d)]) + tail) for a, b, c, d in rects]
            new[st0.line - 1] = "\n".join(key[3] + cd for cd in codes)
            drop |= {m[0].line for m in members[1:]}
            changed = True
        if not changed:
            return False
        out = []
        for i, l_ in enumerate(new, 1):
            if i not in drop:
                out.extend(l_.split("\n"))
        self._commit(label or "rejoin the floor", out)
        return True

    def cut_out(self, line, rect, h, label=None):
        """SPEC.md 141.58.97: cut RECT (x0, y0, x1, y1 end-exclusive) out of line LINE's floor, wall or goal (laid
        by tile or rect) and lay it at height H - in the statement's place, the up-to-four pieces round the hole
        (_rect_minus: above, below, left, right) keeping every clause, then the piece with its `flat` (or its
        `ramp`) made `flat H`, every other clause kept. ONE commit. -> the new piece's line"""
        st = self.statement(line)
        sh = self._ground_shape(st) if st.kind in ("floor", "wall", "goal") else None
        if not sh:
            raise EditError("only a floor, wall or goal laid by tile or rect can have a piece cut out of it")
        k, whole, n = sh
        a0, b0, a1, b1 = rect
        if not (whole[0] <= a0 < a1 <= whole[2] and whole[1] <= b0 < b1 <= whole[3]):
            raise EditError("the piece to cut out must lie inside the %s's cells (%d, %d) to (%d, %d)" % (
                st.kind, whole[0], whole[1], whole[2] - 1, whole[3] - 1))
        if tuple(rect) == tuple(whole):
            raise EditError("that is the whole %s: set its Height instead" % st.kind)
        head, rest = st.toks[:k], st.toks[k + n:]
        hv = _hnum(float(h))
        if "flat" in rest and rest.index("flat") + 1 < len(rest):
            j = rest.index("flat")
            mine = rest[:j] + ["flat", hv] + rest[j + 2:]
        elif "ramp" in rest and rest.index("ramp") + 5 < len(rest):
            j = rest.index("ramp")
            mine = rest[:j] + ["flat", hv] + rest[j + 6:]
        else:
            raise EditError("the %s writes no height to change" % st.kind)

        def shape(r):
            return ["tile", str(r[0]), str(r[1])] if (r[2] - r[0], r[3] - r[1]) == (1, 1) else \
                ["rect"] + [str(v) for v in r]
        codes = [join_tokens(head + shape(r) + rest) for r in _rect_minus(whole, tuple(rect))]
        codes.append(join_tokens(head + shape(rect) + mine))
        new = list(self.lines)
        new[line - 1:line] = [st.indent + c + (st.comment if i == 0 else "") for i, c in enumerate(codes)]
        self._commit(label or "cut out a piece at %s" % hv, new)
        return line + len(codes) - 1

    def toggle_gap(self, cell, side, faces):
        """SPEC.md 141.58.21, 141.57: mark or unmark ONE face (cell, side 'sw'|'se') for the gap band, as one undo
        step. FACES is every face the detector found (c.gap_faces as {((wx, wy), side)}): a statement naming the
        face loses it - rewritten as the fewest `gap rect` / `gap tile` lines that still name what it marked
        and that a face of FACES is in (a piece that would band nothing is dropped), deleted when nothing is
        left - and an unmarked face gains a `gap tile X Y side`, folded into a same-side statement it squares
        off. -> 'marked' or 'unmarked'"""
        cell = tuple(cell)
        src = self.analysis()["src"]
        if src is None:
            raise EditError("the course does not lay out, so no gap can be marked")
        faces = {(tuple(c), sd) for c, sd in faces}
        naming = [(tiles, sides, ln) for tiles, sides, ln in src.gaps if cell in tiles and side in sides]

        def codes(marks):
            """{(cell, side)} -> the fewest gap lines: cells marked on both sides with no side, the rest per side"""
            both = {c for c, sd in marks if sd == "sw" and (c, "se") in marks}
            out = []
            for sd, cs in ((None, both), ("sw", {c for c, s_ in marks if s_ == "sw"} - both),
                           ("se", {c for c, s_ in marks if s_ == "se"} - both)):
                for x0, y0, x1, y1 in _rects(cs):
                    if not any(((x, y), s_) in faces for x in range(x0, x1) for y in range(y0, y1)
                               for s_ in ((sd,) if sd else ("sw", "se"))):
                        continue
                    shp = ("tile %d %d" % (x0, y0) if (x1 - x0, y1 - y0) == (1, 1)
                           else "rect %d %d %d %d" % (x0, y0, x1, y1))
                    out.append("gap %s%s" % (shp, " " + sd if sd else ""))
            return out
        with self.group("unmark a gap band" if naming else "mark a gap band"):
            if naming:
                for tiles, sides, ln in sorted(naming, key=lambda g: -g[2]):     # (bottom first: lines stay put)
                    rest = codes({(c, sd) for c in tiles for sd in sides} - {(cell, side)})
                    if not rest:
                        self.remove(ln)
                        continue
                    self.set_statement(ln, rest[0])
                    for k, code in enumerate(rest[1:]):
                        self.insert(code, after=ln + k)
                return "unmarked"
            for tiles, sides, ln in src.gaps:            # folded into a same-side statement it squares off
                if sides == (side,) and len(_rects(set(tiles) | {cell})) == 1:
                    self.set_statement(ln, codes({(c, side) for c in set(tiles) | {cell}})[0])
                    return "marked"
            self.insert("gap tile %d %d %s" % (cell[0], cell[1], side))
            return "marked"

    def in_play(self):
        """the cells `noocclude` may not name (SPEC.md 141.53): the start's and every route point's"""
        src = self.analysis()["src"]
        if src is None:
            return set()
        return ({tuple(src.start[0])} if src.start else set()) | {tuple(w) for w, _l in src.ways}

    def set_noocclude(self, add=(), remove=()):
        """SPEC.md 141.58.32, 141.53: the `noocclude` cells changed as one undo step - ADD cells put in (the start's
        and the route points' left out: refused there), REMOVE cells taken out - and every `noocclude` statement
        rewritten as the fewest `noocclude rect` / `noocclude tile` lines over what is left, at the first one's
        place (its comment kept); none left, the lines go. -> (cells added, cells removed, cells refused)"""
        return self._set_cells("noocclude", add, remove, self.in_play())

    def set_nohide(self, add=(), remove=()):
        """SPEC.md 141.53.2, 141.58.90: the `nohide` DRAWERS - the parts of cells' drawing that never hide the ball -
        changed as one undo step: ADD and REMOVE hold drawers (wx, wy, part: bbcourse's NHP_* code) or bare cells (wx,
        wy: every part of it).  Every `nohide` statement is rewritten, at the first one's place (its comment kept), as
        the fewest `nohide rect` / `nohide tile` lines a set of parts - the cells with every part bare, first, then
        each other set with its words (`faces`, `top`, `prop`, `rails [-x ...]`); none left, the lines go.  No drawer
        is refused (what hides no ball costs the route nothing). -> (drawers added, drawers removed, refused: none)"""
        src = self.analysis()["src"]
        if src is None:
            raise EditError("the course does not lay out, so no nohide can be changed")
        have = set(B.nh_src_drawers(src))

        def drawers(items):
            out = set()
            for it in items:
                it = tuple(it)
                out |= {it} if len(it) == 3 else {(it[0], it[1], k) for k in range(1, 8) if B.NHP_ALL >> k & 1}
            return out
        add, remove = drawers(add) - have, drawers(remove) & have
        if not add and not remove:
            return set(), set(), set()
        masks = {}
        for x, y, k in (have | add) - remove:
            masks[(x, y)] = masks.get((x, y), 0) | 1 << k
        codes = []
        for m in sorted(set(masks.values()), key=lambda m: (m != B.NHP_ALL, B.nh_words(m))):
            w = B.nh_words(m)
            codes += ["nohide %s%s" % ("tile %d %d" % (x0, y0) if (x1 - x0, y1 - y0) == (1, 1)
                                       else "rect %d %d %d %d" % (x0, y0, x1, y1), " " + w if w else "")
                      for x0, y0, x1, y1 in _rects({c for c, v in masks.items() if v == m})]
        self._write_cells("nohide", sorted(ln for _cs, ln, _m in src.nohide), codes, add)
        return add, remove, set()

    def set_unocclude(self, add=(), remove=()):
        """SPEC.md 141.53.3, 141.58.95: the `unocclude` windows changed as ONE undo step.  ADD: {(X, Y): (mask, cells)}
        - pixels, by their 8 x 8 window from the course's origin, and the cells that drew them; a window a statement
        already names has its mask and cells merged into that line (in place, its comment kept), a new one is a new
        line after the last `unocclude` (else at the end).  REMOVE: statement KEYS (bbcourse.unocc_key) or line
        numbers, those lines taken out.  Nothing is refused.  -> (keys added or grown, keys taken out, set())"""
        src = self.analysis()["src"]
        if src is None:
            raise EditError("the course does not lay out, so no unocclude can be changed")
        have = list(src.unocc)
        rm = {r for r in remove}
        gone = [st for st in have if st[4] in rm or B.unocc_key(*st[:4]) in rm]
        by_win = {}
        for st in have:
            if st not in gone:
                by_win.setdefault((st[0], st[1]), st)
        edits, new, added = [], [], set()
        for (x, y), (m, cells) in sorted((add or {}).items(), key=lambda kv: (kv[0][1], kv[0][0])):
            if not m:
                continue
            cells = frozenset(tuple(c) for c in cells) if cells is not None else None
            st = by_win.get((x, y))
            if st is not None:
                m2 = st[2] | m
                by2 = None if st[3] is None or cells is None else st[3] | cells
                if (m2, by2) != (st[2], st[3]):
                    edits.append((st[4], B.unocc_key(x, y, m2, by2)))
                    added.add(B.unocc_key(x, y, m2, by2))
            else:
                new.append(B.unocc_key(x, y, m, cells))
                added.add(new[-1])
        if not edits and not new and not gone:
            return set(), set(), set()
        with self.group("unocclude: %s" % ("leave these occluders out" if added else "put the occluders back")):
            for ln, key in edits:
                self.set_statement(ln, "unocclude " + key)
            for st in sorted(gone, key=lambda q: -q[4]):
                self.remove(st[4])
            if new:
                left = [s_.line for s_ in self.statements() if s_.kind == "unocclude"]
                after = left[-1] if left else None
                for k, key in enumerate(new):
                    self.insert("unocclude " + key, after=None if after is None else after + k)
        return added, {B.unocc_key(*st[:4]) for st in gone}, set()

    def _set_cells(self, kw, add, remove, play):
        """set_noocclude's one edit: KW's statements (src.noocc) rewritten over the cells they name, ADD put in (PLAY
        refused) and REMOVE taken out"""
        src = self.analysis()["src"]
        if src is None:
            raise EditError("the course does not lay out, so no %s can be changed" % kw)
        stmts = src.noocc
        have = set()
        for cs, _ln in stmts:
            have |= set(cs)
        add = {tuple(c) for c in add}
        refused = add & play
        add = add - play - have
        remove = {tuple(c) for c in remove} & have
        if not add and not remove:
            return set(), set(), refused
        cells = (have | add) - remove
        codes = ["%s %s" % (kw, "tile %d %d" % (x0, y0) if (x1 - x0, y1 - y0) == (1, 1)
                            else "rect %d %d %d %d" % (x0, y0, x1, y1)) for x0, y0, x1, y1 in _rects(cells)]
        self._write_cells(kw, sorted(ln for _cs, ln in stmts), codes, add)
        return add, remove, refused

    def _write_cells(self, kw, lines, codes, add):
        """set_noocclude's and set_nohide's rewrite: KW's statements on LINES replaced by CODES, one undo step"""
        with self.group("%s: %s" % (kw, ("don't hide the ball" if kw == "noocclude" else "never hide the ball behind")
                                    if add else "hide the ball again")):
            for ln in reversed(lines[1:]):
                self.remove(ln)
            if lines and codes:
                self.set_statement(lines[0], codes[0])
                for k, code in enumerate(codes[1:]):
                    self.insert(code, after=lines[0] + k)
            elif lines:
                self.remove(lines[0])
            else:
                for code in codes:
                    self.insert(code)

    def noocclude_without(self, line, cells):
        """SPEC.md 141.53.1: the fix of a noocclude warning - CELLS taken out of the ONE `noocclude` statement on
        LINE (no other is touched, so their comments and order stay), as one undo step: what is left written as
        the fewest `noocclude rect` / `noocclude tile` lines at its place (its comment kept on the first); nothing
        left, the line goes. -> the cells taken out"""
        src = self.analysis()["src"]
        if src is None:
            raise EditError("the course does not lay out, so no noocclude can be changed")
        have = next((set(cs) for cs, ln in src.noocc if ln == line), None)
        if have is None:
            raise EditError("line %d is not a noocclude statement any more" % line)
        out = {tuple(c) for c in cells} & have
        if not out:
            return set()
        left = have - out
        codes = ["noocclude %s" % ("tile %d %d" % (x0, y0) if (x1 - x0, y1 - y0) == (1, 1)
                                   else "rect %d %d %d %d" % (x0, y0, x1, y1)) for x0, y0, x1, y1 in _rects(left)]
        with self.group("noocclude: %d cell%s out of line %d" % (len(out), "" if len(out) == 1 else "s", line)):
            if not codes:
                self.remove(line)
            else:
                self.set_statement(line, codes[0])
                for k, code in enumerate(codes[1:]):
                    self.insert(code, after=line + k)
        return out

    WAY_ERR = re.compile(r"way \((-?\d+), (-?\d+)\) is on a (WALL|VOID) tile")

    def relocate_ways(self, reach=4, tries=40):
        """SPEC.md 141.58.22: every route point an edit left on a WALL or on VOID moved to the nearest cell it may
        stand on (a floor, goal or shaped floor, the nearest first, then the one nearest the route's next point),
        each a commit of its own - the caller folds them into its edit's undo step (merge_since). -> [(line,
        (x, y), (nx, ny))] moved; a point with no such cell within REACH cells is left (its edit is refused)"""
        moved = []
        for _ in range(tries):
            a = self.analysis()
            m = self.WAY_ERR.search(a["error"] or "")
            if not m or not a.get("error_line"):
                break
            ln, wx, wy = a["error_line"], int(m.group(1)), int(m.group(2))
            ok = {c for c, d in a["cells"].items() if d["kind"] in ("floor", "goal", "field") and not d.get("pieces")}
            ways = [w for w, _l in a["src"].ways] if a["src"] else []
            nxt = next((ways[i + 1] for i, (w, l_) in enumerate(a["src"].ways) if l_ == ln and i + 1 < len(ways)),
                       None)
            best = None
            for r in range(1, reach + 1):
                ring = [(wx + dx, wy + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                        if max(abs(dx), abs(dy)) == r and (wx + dx, wy + dy) in ok]
                if ring:
                    best = min(ring, key=lambda c: ((c[0] - wx) ** 2 + (c[1] - wy) ** 2,
                                                    (abs(c[0] - nxt[0]) + abs(c[1] - nxt[1])) if nxt else 0))
                    break
            if best is None:
                break
            self.set_statement(ln, self.moved_code(ln, best[0] - wx, best[1] - wy), label="move a route point")
            moved.append((ln, (wx, wy), best))
        return moved

    def merge_since(self, n, label=None):
        """the undo steps from N on folded into one (the first's label, or LABEL)"""
        if len(self.undo_stack) > n + 1:
            first = self.undo_stack[n]
            del self.undo_stack[n:]
            self.undo_stack.append((label or first[0], first[1]))

    # -- what only made sense on the ground, and an error's identity (SPEC.md 141.58.38) -------------------------
    LOC = re.compile(r"^[^\n]*?:(\d+): ")

    def err_key(self, err, lines=None):
        """an error as itself, not as where it is: its words with the `file:LINE: ` prefix replaced by the
        statement on that line (LINES, default the document's) - so a line inserted above it, which renumbers
        it, does not make it another error"""
        if not err:
            return None
        lines = self.lines if lines is None else lines
        m = self.LOC.match(err)
        if not m:
            return err
        ln = int(m.group(1))
        code = Statement(ln, lines[ln - 1]).code if 1 <= ln <= len(lines) else "?"
        return "%s | %s" % (code, err[m.end():])

    def error_keys(self, limit=6):
        """the keys (err_key) of the analysis's error AND of the errors standing behind it: the compiler stops at
        the first, so each one found has its statement taken out and the course asked again, up to LIMIT - an
        error with no line of its own (a missing `start`, ...) behind the first is one the taking-out made, and
        ends the search. -> set (empty: the course is not refused)"""
        keys, lines = set(), list(self.lines)
        a = self.analysis()
        for k in range(limit):
            err, ln = a["error"], a["error_line"]
            if not err or (k and not ln):
                break
            keys.add(self.err_key(err, lines))
            if not ln or not 1 <= ln <= len(lines):
                break
            lines = lines[:ln - 1] + [""] + lines[ln:]          # (blanked: the line numbers stay)
            a = analyse(self.eol.join(lines) + (self.eol if self.final_eol else ""), self.path or "<course>")
        return keys

    def snapshot(self):
        """what drop_dependents compares an edit against: the ground's cells and the floats already stranded (by
        their text, which survives renumbering)"""
        a = self.analysis()
        return {"cells": set(a["cells"]),
                "stranded": {Statement(ln, self.lines[ln - 1]).code for _c, ln in a.get("stranded") or ()}}

    def drop_dependents(self, before):
        """SPEC.md 141.58.38: after an edit, what only made sense on the ground it removed goes too, each a commit
        of its own (the caller folds them into the edit's undo step): a `float` that floats nothing now and did
        not before the edit (BEFORE: the analysis before it) - none of its cells hangs a face over the void, so it
        marks nothing - and a `surface` that painted ground before the edit and lies wholly off the ground now.
        A float or paint partly on what is left is kept as it is (its cells off the ground change no pixel, and
        the compiler takes them). -> [(line, code)] removed, lines as they were before the removals"""
        old_str, g0 = before["stranded"], before["cells"]
        a = self.analysis()
        src = a["src"]
        if src is None or not a["cells"]:                # (a course that does not lay out: nothing judged)
            return []
        g1 = set(a["cells"])
        gone = []
        for cells, ln in a.get("stranded") or ():
            code = Statement(ln, self.lines[ln - 1]).code
            if code not in old_str:
                gone.append((ln, code))
        for sent in src.surfaces:
            cells, ln = set(sent[1]), sent[2]
            if cells & g0 and not cells & g1:
                gone.append((ln, Statement(ln, self.lines[ln - 1]).code))
        for ln, _code in sorted(set(gone), reverse=True):
            self.remove(ln, label="take what stood on it")
        return sorted(set(gone))

    def paint_in(self, rect, skip=()):
        """the `float` and `surface` statements laid by tile or rect wholly inside RECT (x0, y0, x1, y1
        end-exclusive) - a moved floor's paint and hang that are not its own shape's (SPEC.md 141.58.38) -> [line]"""
        out = []
        for st in self.statements():
            if st.line in skip or st.kind not in ("float", "surface"):
                continue
            sh = self._ground_shape(st)
            if sh and rect[0] <= sh[1][0] and rect[1] <= sh[1][1] and sh[1][2] <= rect[2] and sh[1][3] <= rect[3]:
                out.append(st.line)
        return out

    def ways_in(self, rect, kinds=("way",)):
        """the KINDS statements (a cell first: `way`, `start`, `checkpoint`) standing in RECT (x0, y0, x1, y1
        end-exclusive): [(line, code)]"""
        out = []
        for st in self.statements():
            if st.kind in kinds and len(st.toks) >= 3:
                try:
                    x, y = int(st.toks[1]), int(st.toks[2])
                except ValueError:
                    continue
                if rect[0] <= x < rect[2] and rect[1] <= y < rect[3]:
                    out.append((st.line, st.code))
        return out

    GROUND = ("floor", "wall", "goal", "hole", "float", "surface")

    def riders(self, rect, skip=()):
        """SPEC.md 141.58.34: what stands on RECT (x0, y0, x1, y1 end-exclusive) and rides when the ground under it
        moves - every statement but ground and paint whose every world cell is inside (a rail, a flag, a route
        point, a prop, a pad, a clock, a tube with both ends on it), and the part inside of a `guard rect` that
        reaches past it -> ([(line, code)] wholly inside, [(line, inside code, [outside codes])] split)"""
        whole, split = [], []
        for st in self.statements():
            if st.line in skip or st.kind in self.GROUND:
                continue
            slots = coord_slots(st.toks)
            if not slots or any(ax in "as" for _i, ax in slots):
                continue
            ok = True
            for k in range(0, len(slots) - 1, 2):
                i = slots[k][0]
                excl = i >= 3 and st.toks[i - 3] == "rect"          # (a rect's far corner is end-exclusive)
                try:
                    x, y = int(st.toks[i]), int(st.toks[i + 1])
                except ValueError:
                    ok = False
                    break
                if excl:
                    ok = rect[0] < x <= rect[2] and rect[1] < y <= rect[3]
                else:
                    ok = rect[0] <= x < rect[2] and rect[1] <= y < rect[3]
                if not ok:
                    break
            if ok:
                whole.append((st.line, st.code))
                continue
            t = st.toks
            if st.kind == "guard" and len(t) >= 6 and t[1] == "rect" and all(_isnum(v) for v in t[2:6]):
                gx0, gy0, gx1, gy1 = (int(v) for v in t[2:6])
                ix0, iy0, ix1, iy1 = max(gx0, rect[0]), max(gy0, rect[1]), min(gx1, rect[2]), min(gy1, rect[3])
                if ix0 < ix1 and iy0 < iy1:
                    rest = t[6:]

                    def g(x0_, y0_, x1_, y1_):
                        sh = ["tile", str(x0_), str(y0_)] if (x1_ - x0_, y1_ - y0_) == (1, 1) else \
                            ["rect", str(x0_), str(y0_), str(x1_), str(y1_)]
                        return join_tokens(["guard"] + sh + rest)
                    outs = [g(*r) for r in ((gx0, gy0, gx1, iy0), (gx0, iy1, gx1, gy1), (gx0, iy0, ix0, iy1),
                                            (ix1, iy0, gx1, iy1)) if r[0] < r[2] and r[1] < r[3]]
                    split.append((st.line, g(ix0, iy0, ix1, iy1), outs))
        return whole, split

    def rails_follow(self, old, new, skip=()):
        """SPEC.md 141.58.70: the guard rails standing on the ground OLD (x0, y0, x1, y1 end-exclusive) when it is
        resized to NEW - each `guard rect`/`guard tile` wholly on OLD, and the part on OLD of one reaching past it
        (141.58.34's riders). Along each axis a rail spanning OLD's whole extent takes NEW's, one at one end of it
        (an edge strip, or a run from a corner) stays at that end with its own length, one at neither keeps its
        cells; each is then clipped to NEW, and a rail with no cell left on it goes. A split rail's part off OLD
        stays where it is, less what NEW now covers. -> [(line, old code, [new codes])] for the rails that change
        ([] removes it); a `band` guard is not a rider and is left"""
        def ax(g0, g1, a0, a1, n0, n1):
            lo, hi = g0 == a0, g1 == a1
            r0, r1 = (n0, n1) if lo and hi else (n0, n0 + g1 - g0) if lo else (n1 - (g1 - g0), n1) if hi \
                else (g0, g1)
            return max(r0, n0), min(r1, n1)

        def follow(g):
            x0, x1 = ax(g[0], g[2], old[0], old[2], new[0], new[2])
            y0, y1 = ax(g[1], g[3], old[1], old[3], new[1], new[3])
            return (x0, y0, x1, y1) if x0 < x1 and y0 < y1 else None
        out = []
        whole, split = self.riders(old, skip)
        for ln, code in whole:
            g = _guard_rect(self.statement(ln).toks)
            if g:
                f = follow(g[0])
                codes = [_guard_code(f, g[1])] if f else []
                if codes != [code]:
                    out.append((ln, code, codes))
        for ln, inside, outs in split:
            g = _guard_rect(inside.split())
            f = follow(g[0]) if g else None
            codes = ([_guard_code(f, g[1])] if f else []) + [
                _guard_code(r, o[1]) for o in (_guard_rect(c.split()) for c in outs) if o
                for r in _rect_minus(o[0], new)]
            if f != (g[0] if g else None):      # (a split rail whose part here keeps its cells is left whole)
                out.append((ln, self.statement(ln).code, codes))
        return out

    def remove(self, line, label=None):
        self.statement(line)
        new = list(self.lines)
        del new[line - 1]
        return self._commit(label or "remove line %d" % line, new)

    def move(self, line, dx, dy, label=None):
        """shift every world position of line LINE's statement by (DX, DY)
        cells (the screen axes of band and box by dx - dy and dx + dy)"""
        s = self.statement(line)
        slots = part_slots(s.toks)
        if not slots:
            raise EditError("line %d (%s) has no position to move" % (line, s.kind))
        toks = list(s.toks)
        d = {"x": dx, "y": dy, "a": dx - dy, "s": dx + dy}
        for i, ax in slots:
            toks[i] = _shift(toks[i], d[ax])
        return self.set_tokens(line, toks, label or "move %s" % s.subkind)

    def set_word(self, line, index, value, label=None):
        """set token INDEX of line LINE (append when INDEX is its length)"""
        s = self.statement(line)
        toks = list(s.toks)
        if index == len(toks):
            toks.append(str(value))
        else:
            toks[index] = str(value)
        return self.set_tokens(line, toks, label)

    def set_clause(self, line, word, values, label=None):
        """set (or add) the clause WORD v1 v2 ... of line LINE; VALUES None
        removes it. A clause is the word and the len(VALUES) tokens after it"""
        s = self.statement(line)
        toks = list(s.toks)
        n = None
        if word in toks[1:]:
            i = toks.index(word, 1)
            n = i
            j = i + 1
            while j < len(toks) and (_isnum(toks[j]) or j - i <= (len(values) if values else 0)):
                if values is not None and j - i > len(values):
                    break
                j += 1
            del toks[i:j]
        if values is not None:
            ins = [word] + [str(v) for v in values]
            pos = n if n is not None else len(toks)
            toks[pos:pos] = ins
        return self.set_tokens(line, toks, label)

    def set_flag(self, line, word, on, label=None):
        """a trailing bare word (`hidden`, `open`, ...) on or off"""
        s = self.statement(line)
        toks = [t for t in s.toks if t != word]
        if on:
            toks.append(word)
        return self.set_tokens(line, toks, label)


# ----------------------------------------------------------------------------
# analysis: what the window draws (no compile: milliseconds)
# ----------------------------------------------------------------------------

# a split cell's pieces in the plan (u right, v down, the cell's corner T at (0, 0)): SPEC.md 141.24.3's halves -
# TB along T-B (A left, B right), LR along L-R (A up, B down) - and quarters N, E, S, W round the centre
PIECE_POLY = {(B.KIND_TB, 0): ((0, 0), (0, 1), (1, 1)), (B.KIND_TB, 1): ((0, 0), (1, 0), (1, 1)),
              (B.KIND_LR, 0): ((0, 0), (1, 0), (0, 1)), (B.KIND_LR, 1): ((1, 0), (1, 1), (0, 1)),
              (B.KIND_Q, 0): ((0, 0), (1, 0), (.5, .5)), (B.KIND_Q, 1): ((1, 0), (1, 1), (.5, .5)),
              (B.KIND_Q, 2): ((1, 1), (0, 1), (.5, .5)), (B.KIND_Q, 3): ((0, 1), (0, 0), (.5, .5))}
FLY = 4                         # diagonals a ball's flight reaches past a floor's edge (SPEC.md 141.58.13)
KIND_NAMES = {B.KIND_FLOOR: "floor", B.KIND_WALL: "wall", B.KIND_GOAL: "goal", B.KIND_FIELD: "field"}


def _hnum(v):
    return ("%d" % v) if v == int(v) else ("%g" % v)


def raised_toks(toks, by):
    """SPEC.md 141.58.62: TOKS with every ABSOLUTE height it writes moved BY units - a ground statement's `flat`
    and both ends of its `ramp`, water's `top` and `bed`, a pit's lip and a hump's base, a chute's way heights,
    a tube's `body` (one, or one a leg) - or None when it writes none. Every other height in the grammar is
    RELATIVE to the floor under it (a rail's, a float's, a blower's top, a mouth, an archway's clearance) and
    moves with that floor by itself"""
    t = list(toks)
    if not t:
        return None
    k = t[0]
    hit = []
    if k in ("floor", "wall", "goal", "hole", "water"):
        for i, w in enumerate(t):
            if w == "flat" and i + 1 < len(t) and _isnum(t[i + 1]):
                hit.append(i + 1)
            elif w == "ramp" and i + 5 < len(t) and _isnum(t[i + 4]) and _isnum(t[i + 5]):
                hit += [i + 4, i + 5]
            elif k == "water" and w in ("top", "bed") and i + 1 < len(t) and _isnum(t[i + 1]):
                hit.append(i + 1)
    elif k in ("pit", "hump") and t[1:2] == ["rect"] and len(t) > 6 and _isnum(t[6]):   # (an area one: 141.58.76)
        hit.append(6)
    elif k in ("pit", "hump") and len(t) > 3 and _isnum(t[3]):
        hit.append(3)
    elif k == "chute":
        for i, w in enumerate(t):
            if w == "way" and i + 3 < len(t) and all(_isnum(v) for v in t[i + 1:i + 4]):
                hit.append(i + 3)
    elif k == "tube" and "body" in t:
        i = t.index("body") + 1
        while i < len(t) and _isnum(t[i]):
            hit.append(i)
            i += 1
    if not hit:
        return None
    for i in hit:
        t[i] = _hnum(float(t[i]) + by)
    return t


def _guard_rect(toks):
    """a `guard tile`/`guard rect` statement's tokens -> ((x0, y0, x1, y1) end-exclusive, its clauses), or None"""
    t = list(toks)
    if len(t) >= 6 and t[0] == "guard" and t[1] == "rect" and all(_isnum(v) for v in t[2:6]):
        return tuple(int(v) for v in t[2:6]), t[6:]
    if len(t) >= 4 and t[0] == "guard" and t[1] == "tile" and all(_isnum(v) for v in t[2:4]):
        x, y = int(t[2]), int(t[3])
        return (x, y, x + 1, y + 1), t[4:]
    return None


def _guard_code(r, rest):
    x0, y0, x1, y1 = r
    sh = ["tile", str(x0), str(y0)] if (x1 - x0, y1 - y0) == (1, 1) else ["rect", str(x0), str(y0), str(x1), str(y1)]
    return join_tokens(["guard"] + sh + list(rest))


def _rect_minus(g, r):
    """the rect G (end-exclusive) less the rect R: up to four rects"""
    ix0, iy0, ix1, iy1 = max(g[0], r[0]), max(g[1], r[1]), min(g[2], r[2]), min(g[3], r[3])
    if not (ix0 < ix1 and iy0 < iy1):
        return [g]
    return [q for q in ((g[0], g[1], g[2], iy0), (g[0], iy1, g[2], g[3]), (g[0], iy0, ix0, iy1),
                        (ix1, iy0, g[2], iy1)) if q[0] < q[2] and q[1] < q[3]]


def reshape(toks, si, n, rect):
    """SPEC.md 141.58.22: a statement's shape (its tokens SI .. SI + N) laid over RECT (x0, y0, x1, y1 end-exclusive)
    instead - `tile` for one cell - and a ramp along x or y keeping its SLOPE: its span is the new extent along its
    run and its end heights follow at the same rate. -> the code"""
    x0, y0, x1, y1 = rect
    shape = ["tile", str(x0), str(y0)] if (x1 - x0, y1 - y0) == (1, 1) else ["rect"] + [str(v) for v in rect]
    t = list(toks[:si]) + shape + list(toks[si + n:])
    if "ramp" in t:
        j = t.index("ramp")
        if j + 5 < len(t) + 1 and t[j + 1] in ("x", "y"):
            a0, a1, h0, h1 = int(t[j + 2]), int(t[j + 3]), float(t[j + 4]), float(t[j + 5])
            rate = (h1 - h0) / float(a1 - a0) if a1 != a0 else 0.0
            n0, n1 = (x0, x1) if t[j + 1] == "x" else (y0, y1)
            t[j + 2], t[j + 3] = str(n0), str(n1)
            t[j + 4], t[j + 5] = "%g" % (h0 + rate * (n0 - a0)), "%g" % (h0 + rate * (n1 - a0))
    return join_tokens(t)


def shift_same(c0, c1, dx, dy):
    """SPEC.md 141.58.57's proof that a whole-course shift moved only the course's POSITION: two compiled courses
    (bbcourse.compile_course), C1 the C0 course shifted by (DX, DY). -> [what differs] ([] for the same course):
    the picture pixel for pixel, every route point's place in it, the laid cells (one over), the occluder masks
    and records (their pixels; a record's depth s is wx + wy, so one over by dx + dy), the warnings (kind,
    accepted; a cell one over), the camera's stops, the part's size and block count, the limit and medals"""
    out = []

    def same(what, a, b):
        if a != b:
            out.append(what)
    same("picture", list(map(bytes, c0.pic)), list(map(bytes, c1.pic)))
    same("picture size", (c0.cols, c0.brows, c0.lines, c0.width), (c1.cols, c1.brows, c1.lines, c1.width))
    same("route (the ways' places in the picture)", c0.route, c1.route)
    same("laid cells", {(x + dx, y + dy): v for (x, y), v in c0.cells.items()}, c1.cells)
    same("start", (c0.start[0] + dx, c0.start[1] + dy) if c0.start else None, c1.start)
    same("occluder masks", c0.masks, c1.masks)

    def recs(c, ds):
        return [(r["brow"], r["col"], r["top"], r["mask"], r["s"] + ds) for r in c.records]
    same("occluder records", recs(c0, dx + dy), recs(c1, 0))

    def warns(c, d_):               # (not the line: a shift may have written an `origin` line above it)
        return sorted((w["kind"], w["accepted"], tuple(w["cell"]) if w.get("cell") else None)
                      for w in [dict(w_, cell=(w_["cell"][0] + d_[0], w_["cell"][1] + d_[1]) if w_.get("cell")
                                     else None) for w_ in c.warnings])
    same("warnings", warns(c0, (dx, dy)), warns(c1, (0, 0)))
    same("camera stops", (c0.stoptab, c0.spantab, c0.lockx), (c1.stoptab, c1.spantab, c1.lockx))
    same("part size", (len(c0.part_bytes), c0.nblk_pic, len(c0.blocks)), (len(c1.part_bytes), c1.nblk_pic,
                                                                          len(c1.blocks)))
    same("limit and medals", (c0.limit, c0.medals, c0.target), (c1.limit, c1.medals, c1.target))
    return out


def _rec_height(r):
    """a record's centre height, half units"""
    try:
        return r.corner(0.5, 0.5)
    except Exception:
        return getattr(r, "z0", 0)


def analyse(text, fname="<course>"):
    """-> {ok, error, error_line, src, cells: {(wx, wy): {kind, h, hmin, hmax,
    slope, surf, line, split}}, items: [{what, kind, at, cells, line}], zbase}
    The course's tiles as bbcourse lays them; heights are in UNITS as written.
    A course that does not parse returns ok False and the message; one that
    parses but whose tiles are refused returns the src and no cells."""
    out = {"ok": False, "error": None, "error_line": None, "src": None, "cells": {}, "items": [], "zbase": 0,
           "stranded": [], "warnings": []}
    try:
        src = B.parse(text, fname)
    except B.CourseError as e:
        out["error"], out["error_line"] = str(e), _line_of(str(e))
        return out
    out["src"] = src
    zb = src.zbase
    out["zbase"] = zb
    # SPEC.md 141.58.62: the layout's WARNINGS (a sunk wall, a rail that rails nothing) collected as the compile
    # collects them, so the cheap check never refuses what the build only warns about
    held, B._VWARN = B._VWARN, []
    try:
        try:
            tiles = B.build_tiles(src)
        except B.CourseError as e:
            out["error"], out["error_line"] = str(e), _line_of(str(e))
            tiles = {}
        except Exception as e:              # a half-made statement the tool did not expect
            out["error"] = "%s: %s" % (type(e).__name__, e)
            tiles = {}
        if tiles and not out["error"]:
            try:                            # the props' own refusals (a family not named, a tube's body ...)
                props = B.build_props(src, tiles, fname)
                out["walkw"] = {p["at"] for p in props if p.get("walk")}   # SPEC.md 141.12.3.7 T4: walkable walls
                out["stranded"] = B.float_stranded(src, tiles, props)   # SPEC.md 141.58.38: the compile's own
                if out["stranded"]:                                     # rule, in the cheap check
                    ln = out["stranded"][0][1]
                    raise B.CourseError("%s:%d: float floats nothing: no cell of its shape hangs a face over the "
                                        "void (SPEC.md 141.27.2)" % (fname, ln))
            except B.CourseError as e:
                out["error"], out["error_line"] = str(e), _line_of(str(e))
            except Exception as e:
                out["error"] = "%s: %s" % (type(e).__name__, e)
        vw = B._VWARN
    finally:
        B._VWARN = held
    hid, acc = getattr(src, "hidden_lines", set()), getattr(src, "accepts", [])
    out["warnings"] = [dict(w, accepted=any(a_["kind"] == w["kind"] and (a_["cell"] is None or a_["cell"] == w["cell"])
                                            for a_ in acc))
                       for w in vw or () if not (w["kind"] == "hidden" and w["line"] in hid)]
    for cell, t in tiles.items():
        recs = B.tile_recs(t)
        if not recs:
            continue
        top = max(recs, key=_rec_height)
        if isinstance(top, B.FieldTile):
            hmin, hmax = top.hmin / 32.0 + zb, top.hmax / 32.0 + zb   # quarter px: 32 a unit
            h = (hmin + hmax) / 2.0
            slope = (0, 0)
            edges = {k: hmax for k in ("+x", "-x", "+y", "-y")}
        else:
            h = _rec_height(top) / 2.0 + zb
            hs = [top.corner(dx, dy) / 2.0 + zb for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))]
            hmin, hmax = min(hs), max(hs)
            slope = (getattr(top, "sx", 0), getattr(top, "sy", 0))
            edges = {k: top.corner(dx, dy) / 2.0 + zb for k, (dx, dy) in
                     (("+x", (1, .5)), ("-x", (0, .5)), ("+y", (.5, 1)), ("-y", (.5, 0)))}
        out["cells"][cell] = {
            "kind": KIND_NAMES.get(top.kind, "floor"), "h": h, "hmin": hmin, "hmax": hmax, "slope": slope,
            "surf": B.SURFACES[t.surf] if 0 <= t.surf < len(B.SURFACES) else "normal",
            "line": getattr(top, "line", None) or t.line, "split": isinstance(t, B.Split),
            "water": getattr(top, "wbed", None) is not None, "guard": getattr(top, "guard", None) is not None,
            "edges": edges}
        if isinstance(t, B.Split):              # its pieces, drawn and picked as triangles
            ps = []
            for i, r in enumerate(t.halves):
                poly = PIECE_POLY.get((t.diag, i))
                if poly is None or r is None:
                    continue
                ps.append({"poly": poly, "kind": KIND_NAMES.get(r.kind, "floor"), "h": _rec_height(r) / 2.0 + zb,
                           "line": getattr(r, "line", None) or t.line})
            out["cells"][cell]["pieces"] = ps
    # the start and the route on the ground (the compiler's own rules, cheap enough for every edit)
    if out["cells"] and not out["error"] and src.start and src.pathway is None:
        (sx, sy), sln = src.start
        d = out["cells"].get((sx, sy))
        if d is None or d["kind"] != "floor" or d["slope"] != (0, 0) or d.get("pieces"):
            out["error"] = "%s:%d: start (%d, %d) is not a flat FLOOR" % (fname, sln, sx, sy)
            out["error_line"] = sln
    if out["cells"] and not out["error"]:
        for (wx, wy), ln in src.ways:
            d = out["cells"].get((wx, wy))
            if d is None or (d["kind"] == "wall" and (wx, wy) not in out.get("walkw", ())):    # (a walkable wall: a floor)
                out["error"] = "%s:%d: way (%d, %d) is on a %s tile" % (fname, ln, wx, wy, "WALL" if d else "VOID")
                out["error_line"] = ln
                break
    # the picture's band (SPEC.md 141.58.13): a cell is drawn when 16 (wx - wy) + x0 - 24 >= 0 and
    # 16 (wx - wy) + x0 + 23 < 8 width (bbcourse.foot_x); the floors must lie inside it
    width = src.width or 64
    x0 = src.origin[0] if src.origin else width * 4
    amin = -((x0 - 24) // 16)
    amax = (8 * width - 24 - x0 - 1) // 16
    # the compiler holds every cell the ball can REACH to it - a flight carries it about 4 diagonals past an
    # edge (MEASURED on the shipped courses: 4 to 6, the extra clipped by the band), so a floor needs FLY
    # diagonals of room on either side
    fl = [x - y for (x, y), d in out["cells"].items() if d["kind"] in ("floor", "goal", "field")]
    outs = sorted(c for c, d in out["cells"].items() if d["kind"] in ("floor", "goal", "field")
                  and not amin + FLY <= c[0] - c[1] <= amax - FLY)
    out["band"] = {"width": width, "x0": x0, "amin": amin, "amax": amax,
                   "span": (min(fl) - FLY, max(fl) + FLY) if fl else (0, 0), "out": outs}
    if outs and not out["error"]:
        out["error"] = ("%s: the floor at (%d, %d) is too near the edge of the course's picture: %d columns "
                        "(%d px) draw the cells whose x - y runs from %d to %d, and a ball flies about %d past a "
                        "floor's edge" % (fname, outs[0][0], outs[0][1], width, 8 * width, amin, amax, FLY))
        out["error_kind"] = "band"
    items = out["items"]

    def item(what, kind, at, line, cells=None, **kw):
        d = {"what": what, "kind": kind, "at": tuple(at) if at else None, "line": line,
             "cells": sorted(cells) if cells else ([tuple(at)] if at else [])}
        d.update(kw)
        items.append(d)

    if src.start:
        item("Start", "start", src.start[0], src.start[1])
    for (at, ln) in src.ways:
        item("Route point", "way", at, ln)
    for p in src.props:
        fam = B.PK_NAMES.get(p.get("kind"))
        if p.get("fam"):                    # a family's element (SPEC.md 141.25.6.4): its kind's name
            fam = next((k["name"] for k in p["fam"]["kinds"] if k["kind"] == p["kind"]), p["fam"]["name"])
        fam = fam or "prop"
        at = p.get("at")
        cells = p.get("cells")
        item(_plain(fam), "prop", at if isinstance(at, tuple) else None, p["line"],
             cells=list(cells) if cells else None, fam=fam)
    for t in src.tubes:
        a, b, via = t.get("inn"), t.get("out"), t.get("via")
        via = [via] if isinstance(via, tuple) and via and isinstance(via[0], int) else list(via or [])
        item("Tube", "tube", a, t["line"], cells=[c for c in (a, b) if c], path=[c for c in [a] + via + [b] if c],
             sub=t.get("sub"))
    for t in getattr(src, "teleports", ()):     # SPEC.md 141.58.77: its pads and its exit, a line from one to the other
        item("Teleport", "teleport", t["pads"][0], t["line"], cells=list(t["pads"]) + [t["out"]], pads=list(t["pads"]),
             exit=t["out"], sub=t.get("sub"))
    for q in src.ckpts:
        item("Flag", "checkpoint", q.get("at"), q["line"])
    for q in src.pads:
        item("Ball pad", "pad", q.get("at"), q["line"], mat=q.get("mat"))
    for q in src.cups:
        item("Cup", "cup", q.get("at"), q["line"])
    for q in src.springs:
        item("Spring", "spring", q.get("at"), q["line"])
    for q in src.clocks:
        item("Clock", "clock", q.get("at"), q["line"])
    return out


def _rects(cells):
    """CELLS as few rectangles (x0, y0, x1, y1 end-exclusive) as a greedy cover finds, rows first or columns
    first, whichever is fewer"""
    def cover(cs, swap):
        cs = {(y, x) for x, y in cs} if swap else set(cs)
        out = []
        while cs:
            x0, y0 = min(cs, key=lambda c: (c[1], c[0]))
            x1 = x0
            while (x1 + 1, y0) in cs:
                x1 += 1
            y1 = y0
            while all((x, y1 + 1) in cs for x in range(x0, x1 + 1)):
                y1 += 1
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    cs.discard((x, y))
            out.append((y0, x0, y1 + 1, x1 + 1) if swap else (x0, y0, x1 + 1, y1 + 1))
        return out
    a, b = cover(cells, False), cover(cells, True)
    return sorted(a if len(a) <= len(b) else b, key=lambda r: (r[1], r[0]))


def _plain(fam):
    return {"platform": "Lift", "windmill": "Windmill", "bumper": "Bumper", "popspikes": "Pop-up spikes",
            "crack": "Cracked floor", "glass": "Glass path", "plate": "Pressure plate", "blower": "Blower",
            "seesawlane": "Seesaw"}.get(fam, fam[:1].upper() + fam[1:])


def _line_of(msg):
    import re
    m = re.search(r":(\d+): ", msg) or re.search(r"\bon line (\d+): ", msg)   # (a prop's: "the tube on line N: ")
    return int(m.group(1)) if m else None


def mouth_height(code):
    """a DROP's or a raised LAUNCH's `height` word as written (SPEC.md 141.12.3.3), else None"""
    t = tokens(code) if code else []
    if t[:1] != ["tube"] or "height" not in t[1:-1]:
        return None
    return t[t.index("height", 1) + 1]


def _inside(pt, poly):
    x, y = pt
    n = len(poly)
    sgn = None
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        c = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
        if abs(c) < 1e-9:
            continue
        if sgn is None:
            sgn = c > 0
        elif (c > 0) != sgn:
            return False
    return True


def at_cell(analysis, cell, frac=None):
    """-> the line numbers whose element covers CELL, the topmost first: items
    (props, flags, ...) before the tile's own statement; in a SPLIT cell, the piece under FRAC (the point in
    the cell, 0 - 1 each way) first"""
    lines = [it["line"] for it in analysis["items"] if cell in it["cells"] and it["kind"] != "way"]
    c = analysis["cells"].get(cell)
    if c and c.get("pieces") and frac is not None:
        for p in c["pieces"]:
            if _inside(frac, p["poly"]) and p["line"] not in lines:
                lines.append(p["line"])
    src = analysis.get("src")                   # a GUARD RAIL on one of the cell's edges (SPEC.md 141.35: a rail
    rails = getattr(src, "rails", None) if src is not None else None     # stands on a floor's edge)
    if rails is not None and getattr(src, "vrails", None):      # (SPEC.md 141.58.83: and one beside a lower wall,
        rails = {**src.vrails, **rails}   # the picture's alone)
    if rails:
        x, y = cell
        for key in ((cell, "x"), (cell, "y"), ((x - 1, y), "x"), ((x, y - 1), "y")):
            r = rails.get(key)
            ln = r.get("line") if isinstance(r, dict) else None
            if ln and ln not in lines:
                lines.append(ln)
    elif src is not None:
        for g in getattr(src, "guards", ()):
            if cell in g.get("tiles", ()) and g["line"] not in lines:
                lines.append(g["line"])
    if c and c["line"] and c["line"] not in lines:
        lines.append(c["line"])
    if src is not None:                         # the PAINT on it (a `surface`, the last one laid wins), so a
        for sent in reversed(getattr(src, "surfaces", ())):     # surface can be selected and changed or deleted
            if cell in sent[1] and sent[2] not in lines:
                lines.append(sent[2])
                break
    # a route point is never drawn in the game: it is last, under the ground it marks (Shift-click reaches it)
    lines += [it["line"] for it in analysis["items"] if cell in it["cells"] and it["kind"] == "way"
              and it["line"] not in lines]
    return lines


# ----------------------------------------------------------------------------
# the command line (agents edit through the same methods as the window)
# ----------------------------------------------------------------------------

def _check(path, strict, as_json):
    with open(path, "r", encoding="ascii", newline="") as f:
        text = f.read()
    res = {"file": path, "ok": True, "errors": [], "warnings": []}
    try:
        c = B.compile_course(text, path, strict=strict)
        res["warnings"] = [{k: w[k] for k in ("kind", "msg", "line", "cell", "accepted")}
                           for w in c.warnings]
    except B.CourseError as e:
        res["ok"] = False
        res["errors"].append({"msg": str(e), "line": _line_of(str(e))})
    if as_json:
        print(json.dumps(res, default=list))
    else:
        for e in res["errors"]:
            print("ERROR   %s" % e["msg"])
        for w in res["warnings"]:
            print("WARNING %s%s" % (w["msg"], "  (accepted)" if w["accepted"] else ""))
        print("%s: %s, %d warning(s)" % (path, "builds" if res["ok"] else "REFUSED", len(res["warnings"])))
    return 0 if res["ok"] else 1


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("course")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("show")
    p.add_argument("course")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("add")
    p.add_argument("course")
    p.add_argument("code")
    p.add_argument("--after", type=int)
    p = sub.add_parser("set")
    p.add_argument("course")
    p.add_argument("line", type=int)
    p.add_argument("code")
    p = sub.add_parser("move")
    p.add_argument("course")
    p.add_argument("line", type=int)
    p.add_argument("dx", type=int)
    p.add_argument("dy", type=int)
    p = sub.add_parser("remove")
    p.add_argument("course")
    p.add_argument("line", type=int)
    p = sub.add_parser("shift")
    p.add_argument("course")
    p.add_argument("dx", type=int)
    p.add_argument("dy", type=int)
    p.add_argument("--prove", action="store_true", help="compile both and compare (shift_same); write nothing")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return _check(a.course, a.strict, a.json)
    d = Document.load(a.course)
    if a.cmd == "show":
        rows = [{"line": s.line, "kind": s.subkind, "code": s.code} for s in d.statements()]
        if a.json:
            print(json.dumps(rows))
        else:
            for r in rows:
                print("%5d  %-18s %s" % (r["line"], r["kind"], r["code"]))
        return 0
    if a.cmd == "shift" and a.prove:
        t0 = d.text()
        d.shift_course(a.dx, a.dy)
        diff = shift_same(B.compile_course(t0, a.course), B.compile_course(d.text(), a.course), a.dx, a.dy)
        print("%s shifted (%d, %d): %s" % (a.course, a.dx, a.dy, "differs in " + ", ".join(diff) if diff else
                                           "the same course, elsewhere on the grid"))
        return 1 if diff else 0
    try:
        if a.cmd == "add":
            n = d.insert(a.code, after=a.after)
            print("added at line %d" % n)
        elif a.cmd == "set":
            d.set_statement(a.line, a.code)
        elif a.cmd == "move":
            d.move(a.line, a.dx, a.dy)
        elif a.cmd == "remove":
            d.remove(a.line)
        elif a.cmd == "shift":
            d.shift_course(a.dx, a.dy)
        an = analyse(d.text(), a.course)
        if an["error"] and not an["src"]:
            print("refused, nothing written: %s" % an["error"])
            return 1
        d.save()
    except EditError as e:
        print("bbedproj: %s" % e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
