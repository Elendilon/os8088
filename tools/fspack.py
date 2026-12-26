#!/usr/bin/env python3
"""The Christmas demos' packer: a painter's document (apps/postcard/art/out/<name>.json) into a scene file for the
disk (docs/POSTCARD-SPEC.md 7), and the songs into one (8.3).

    python3 tools/fspack.py scene apps/postcard/art/out/hearth.json -o build/postcard/HEARTH.CRD [--sfx ffsndgen.inc]
    python3 tools/fspack.py songs DIR -o build/postcard/SONGS.FSM      # DIR: ffmusic's parts, *SND.BIN and *M<n>.BIN
    python3 tools/fspack.py count apps/postcard/art/out/hearth.json    # a few seconds: what each clip takes, and the room
    python3 tools/fspack.py report build/postcard/*.CRD ...            # what a 360KB disk has left

What it makes sure of, and refuses: a name nobody has, a sequence or a frame that is not there, clips that
change each other's pixels, more than the engine's room. What it warns of: blanks that owe more colours than they take, a
clip's step that cannot be written behind the beam, a camera that crosses the neutral lines too fast.

A SCENE FILE IS A PROGRAM THE LOADER RUNS (`apps/postcard/fiload.inc`): a header that is not packed, then chunks,
each packed by tools/ffpack.py. Section 7 of the contract has every field.

CLIPS. What changes between two poses is kept in CELLS, four pixels that share an address, and in CELS: the
cells of one BAND of the clip's lines, for one step in one direction. A cel lies in spare video memory, where a cell is
one byte copied through the latches, or in RAM, where it is four; those the show uses most have the video memory.
Steps share the cels they have in common (a rocking pose with the eyes shut differs from the one with
them open in the head's band alone).

ON THE DISK there are no cels, no lists of runs and no steps' records: there are POSES, each as what makes it from another one (`Poses`),
and which steps are made of them. The loader draws the poses in RAM and takes the cels off them (fimake.inc). `Card` below
is that loader once more: every scene is unpacked and made by it before the file is written, and each step must show its pose.
"""
import argparse
import base64
import hashlib
import itertools
import json
import os
import re
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ffpack  # noqa: E402

CACHE = os.environ.get("FFPACK_CACHE", str(ROOT / "build" / "ffpack"))
BYTE = 4000                     # clocks a byte is worth: ffpack.py weighs its own disk's, and ours is full to the last cluster
LONGEST = 400                   # bytes of a match


class Short(ffpack.Matches):
    """No match is longer than the loader may be away from the show (it looks at the clock between two of them)."""

    def __init__(self, src):
        super().__init__(src)
        self.far = {p: (min(n, LONGEST), d) for p, (n, d) in self.far.items()}

    def runs(self, own):
        return np.minimum(super().runs(own), LONGEST)


def tune():
    """ffpack.py as this disk wants it (its files in the cache are then others than Flipper's)."""
    ffpack.BYTE, ffpack.B2 = BYTE, BYTE // 4
    ffpack.Matches = Short
    ffpack.SELF = hashlib.sha256(Path(ffpack.__file__).read_bytes() + b"%d %d" % (BYTE, LONGEST)).digest()


tune()


def pack_ahead(many):
    """These packed and kept, a process a core."""
    todo = sorted({bytes(b) for b in many if len(b) >= 16}, key=len, reverse=True)
    with ProcessPoolExecutor(min(len(todo), os.cpu_count() or 1), initializer=tune) as ex:
        list(ex.map(ffpack.packed, todo, [CACHE] * len(todo)))

# --- what the engine and this file must agree on (apps/postcard/fidefs.inc says the same; `consts` checks) ------
FS_VER = 1
K_HEAD, K_PLATE, K_BUILD, K_PIX, K_SHOW, K_LOAD, K_GO, K_PAL, K_PLATED = 1, 2, 3, 4, 5, 6, 7, 8, 9
HDR = 32
SEG_SIZE, CLIP_SIZE, STEP_SIZE, CEL_SIZE, HEAD_SIZE = 34, 40, 12, 8, 48
FS_MOODS = 4
MAX_SEGS, MAX_CLIPS, MAX_SEQS = 32, 16, 64
UNIT = 1024 / 1193.182                          # ms: the show's unit of time, 1,024 PIT counts
REFRESH = 1193182 / 17024.5                     # Hz
VIEW = 200                                      # lines
T_REF = 17025                                   # PIT counts: a refresh
VBYTES = 65536
SPARE = 120                                     # PIT counts: how far from the beam a step stays, a line and a half
BUDGET = 48                                     # colours a blank
ROOM = 65000                                    # bytes: the head, with what the loader makes of it
RAMSEG, RAMSEGS = 65024, 4                      # bytes of cels in a segment of RAM, and how many of those
WORK = 65024                                    # bytes: the loader's buffer
CLAIM = 264 * 1024                              # bytes: a scene's claim, the head and the cels, on a 640 KB machine
CELS = CLAIM - 36 * 1024                        # ...and of it the cels, with the poses they are made of
OPS = dict(end=0, cam=1, pan=2, wait=3, play=4, playw=5, loop=6, state=7, rate=8, mood=9, fade=10, sfx=11, maybe=12, scene=13, oneof=14, jump=15, times=16, next=17, song=18)
# clocks, measured on MartyPC: a cel's own in video memory, with 200 to come to it; a run's, a cell's; and in RAM a cel's own,
# a plane's, a run's in each plane (a cell is what it is there). The loader reckons with the same (fidefs.inc)
C_CEL, C_RUN, C_CELL, C_RAM, C_PLANE, C_RRUN = 610, 58, 18, 250, 198, 72
SFX = ["bells", "hoof", "thump", "poof", "whoosh", "creak", "meow", "chime", "ding", "knock", "hoho", "pop", "tick", "snore"]


def spare(lines):
    """Addresses of video memory a scene's cels may have: what lies behind the picture. (Of a card's: `cards`)"""
    return CARD_CELS if VIEW == 240 else VBYTES - lines * 80


# (a card, apps/postcard: 320 x 240 at 60 Hz, two of them on the video card at once: the pages at 0 and 19,200, and what is left halved)
CARD_CELS = (VBYTES - 2 * 19200) // 2


def cards():
    """The numbers above as a card's document has them (docs/POSTCARD-SPEC.md 7; fidefs.inc FI_CARDS)."""
    global REFRESH, VIEW, T_REF, BUDGET, CLAIM, CELS
    REFRESH, VIEW, T_REF, BUDGET = 1193182 / 19982.0, 240, 19982, 64
    CLAIM = 112 * 1024
    CELS = CLAIM - 28 * 1024


class Bad(Exception):
    pass


def need(ok, say):
    if not ok:
        raise Bad(say)


def unb(s, *shape):
    return np.frombuffer(zlib.decompress(base64.b64decode(s)), np.uint8).reshape(*shape)


def units(ms, least=1):
    return max(least, int(round(ms / UNIT)))


def zone_no(z):
    return {None: 0, "common": 0, "top": 1, "low": 2}[z]


# ------------------------------------------------------------------ the document, read --
class Doc:
    """A document in arrays, its colours renumbered: in each block of art those that follow the fire first."""

    def __init__(self, path):
        d = json.load(open(path))
        self.d, self.name, self.lines, self.moods = d, d["name"], d["lines"], d["moods"]
        if d.get("view") == 240:
            cards()
            need(self.lines == 240 and not d.get("split"), "a card has 240 lines and no split")
        need(VIEW <= self.lines <= VBYTES // 80, "%d lines: %d to %d fit" % (self.lines, VIEW, VBYTES // 80))
        need(len(self.moods) <= FS_MOODS, "%d moods: %d are the most" % (len(self.moods), FS_MOODS))
        self.split = d.get("split")
        if self.split:
            a, b = self.split
            need(b - a >= 200, "split %d, %d: no line of the camera sees neither" % (a, b))
        self.plate = unb(d["plate"], self.lines, 320).copy()
        self.levels, self.flick_ms = (d["flicker"]["levels"], d["flicker"]["ms"]) if d.get("flicker") else ([0], 0)
        need(max(self.levels) <= 8 and min(self.levels) >= 0, "a flicker's level is 0 to 8")
        self.clips = []
        for c in d["clips"]:
            c = dict(c)
            c["px"] = unb(c["px"], c["poses"], c["h"], c["w"]).copy()
            need(c["poses"] <= 254, "clip %s: %d poses" % (c["name"], c["poses"]))
            need(c["hold"] is None or c["hold"] in c["seqs"], "clip %s: no sequence %s" % (c["name"], c["hold"]))
            for k, q in c["seqs"].items():
                need(q and all(0 <= p < c["poses"] and ms > 0 for p, ms in q), "clip %s, sequence %s: a pose that is not there, or no time" % (c["name"], k))
            self.clips.append(c)
        # the blocks of colours: {zone: [first, n, rgb by mood, glow by mood, the flickering ones]}
        m = np.arange(256, dtype=np.uint8)
        self.art = {}
        for z, a in d["art"].items():
            rgb = [unb(q, a["n"], 3) for q in a["rgb"]]
            glow = [unb(q, a["n"], 3) for q in a["glow"]] if a.get("glow") else None
            fl = sorted(set(a.get("flick") or [])) if glow and self.flick_ms else []
            fl = [i - a["first"] for i in fl]
            need(all(0 <= i < a["n"] for i in fl), "art %s: a flicker colour outside it" % z)
            order = fl + [i for i in range(a["n"]) if i not in set(fl)]
            for new, old in enumerate(order):
                m[a["first"] + old] = a["first"] + new
            self.art[z] = dict(first=a["first"], n=a["n"], rgb=[q[order] for q in rgb], glow=[q[order] for q in glow] if glow else None, nf=len(fl))
        self.zmap = m                           # (blocks of two zones share numbers: the map is a zone's)
        self.remap(d)
        self.runs = []
        for r in d["runs"]:
            r = dict(r)
            r["rgb"] = [unb(q, r["frames"], r["n"], 3) for q in r["rgb"]]
            self.runs.append(r)
        names = [r["name"] for r in self.runs]
        need(len(set(names)) == len(names), "two runs of one name")
        # what each pixel's owner is, and that there is one
        self.owner = np.full((self.lines, 320), -1, np.int16)
        for i, c in enumerate(self.clips):
            sl = np.s_[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]]
            ch = (c["px"] != c["px"][0]).any(0)
            o = self.owner[sl]
            hit = ch & (o >= 0)
            need(not hit.any(), "clip %s changes %d pixels that clip %s changes too" % (c["name"], int(hit.sum()), self.clips[int(o[hit][0]) if hit.any() else 0]["name"]))
            o[ch] = i
            bad = int((self.plate[sl][ch] != c["px"][0][ch]).sum())
            need(not bad, "clip %s: its pose 0 is not what the plate shows (%d pixels)" % (c["name"], bad))

    def remap(self, d):
        """The plate and the poses in the new numbers. Two zones' art share numbers, so by the line."""
        maps = {}
        for z, a in self.art.items():
            src = d["art"][z]
            fl = [i - a["first"] for i in sorted(set(src.get("flick") or []))] if a["nf"] else []
            order = fl + [i for i in range(a["n"]) if i not in set(fl)]
            maps[z] = (a["first"], order)

        def table(*zones):
            t = np.arange(256, dtype=np.uint8)
            for z in zones:
                if z in maps:
                    first, order = maps[z]
                    for new, old in enumerate(order):
                        t[first + old] = first + new
            return t
        both = [table("common", "top"), table("common", "low")]
        by = np.zeros(self.lines, np.int8)      # a line's zone: whose numbers it may have
        if self.split:
            by[self.split[1]:] = 1
            first = self.d["bank"]
            mid = self.plate[self.split[0]:self.split[1]]
            need(not (mid >= first).any(), "%d pixels between the split's lines have a zone's colours" % int((mid >= first).sum()))
        for y in range(self.lines):
            self.plate[y] = both[by[y]][self.plate[y]]
        for c in self.clips:
            for r in range(c["h"]):
                c["px"][:, r] = both[by[c["y"] + r]][c["px"][:, r]]

    def held(self, clip):
        """The sequences a clip shows from the start on: its hold, and those the script sets before any time has gone by."""
        out = [clip.c["hold"]] if clip.c["hold"] else []
        for q in self.d["script"]:
            if q[0] in ("wait", "cam", "fade", "song", "playw", "scene", "oneof", "maybe", "times"):
                break
            if q[0] == "loop" and q[1] == clip.name and q[2]:
                out.append(q[2])
        return out

    def needs(self, clips):
        """{clip: about when it is wanted, in seconds}: when the camera comes to it, if it moves there by itself, or its first act."""
        s = self.d["script"]
        out, hold = {c.name: 1e6 for c in clips}, {c.name: bool(c.c["hold"]) for c in clips}
        at = {c.name: c for c in clips}
        now, cam = 0.0, self.first_line()

        def look(a, b):
            for c in clips:
                if hold[c.name] and c.y < b + VIEW and c.y + c.h > a:
                    out[c.name] = min(out[c.name], now)
        look(cam, cam)
        for op, *a in s:                        # (blocks as if each were done once: the earliest is what counts)
            if op == "wait":
                now += a[0]
            elif op in ("cam", "pan"):
                look(min(cam, a[0]), max(cam, a[0]))
                cam = a[0]
                now += a[1] if op == "cam" else 0
            elif op == "fade":
                now += a[1]
            elif op == "song":
                now += 60
            elif op == "loop" and a[0] in at:
                hold[a[0]] = bool(a[1])
                look(cam, cam)
            elif op in ("play", "playw") and a[0] in at:
                out[a[0]] = min(out[a[0]], now)
                now += sum(ms for _, ms in at[a[0]].c["seqs"][a[1]]) / 1000 if op == "playw" else 0
            elif op == "scene":
                break
        return out

    def first_line(self):
        """Where the camera is at the start (apps/postcard/art/page/player.js's rule)."""
        s, v = self.d["script"], self.d.get("views")
        cam = v[-1][1] if v else self.lines - VIEW
        if s and s[0][0] == "cam":
            cam = s[0][1]
        return max(0, min(self.lines - VIEW, cam))


# ---------------------------------------------------------------------- clips to cels --
class Cel:
    """The cells of one band of a clip's lines, for one step in one direction."""
    __slots__ = ("di", "runs", "mask", "pix", "row0", "row1", "rate", "vram", "at", "no", "clip")

    def cells(self):
        return sum(n for _, n in self.runs)

    def vsize(self):
        """Its addresses in video memory: every run's two and its cells, and the end's two."""
        return sum(2 + n for _, n in self.runs) + 2

    def rsize(self):
        """Its bytes in RAM: how many runs, they, once, and the cells of each plane it writes."""
        return 2 * len(self.runs) + 3 + self.planes() * self.cells()

    def planes(self):
        return bin(self.mask).count("1")

    def clocks(self, vram=None):
        v = self.vram if vram is None else vram
        r, n = len(self.runs), self.cells()
        return C_CEL + C_RUN * r + C_CELL * n if v == 1 else C_RAM + self.planes() * (C_PLANE + C_RRUN * r + C_CELL * n)

    def cost(self):
        """PIT counts, with something over for a slower card (the loader reckons the same: fimake.inc)."""
        c = self.clocks() >> 2
        return c + (c >> 3) if self.vram == 1 else c + (c >> 2) + (c >> 4)


def sdiff(a, b):
    return max(-32000, min(32000, a - b))


def beam(row):
    """When the beam is at a line, in PIT counts: 75.84 of them each."""
    return row * 19415 >> 8


class Clip:
    """One clip's steps, cels and poses."""

    def __init__(self, doc, i, gap=2):
        self.doc, self.i, self.c, self.gap = doc, i, doc.clips[i], gap
        c = self.c
        self.name, self.n = c["name"], c["poses"]
        y, h, x0, x1 = c["y"], c["h"], c["x"] & ~3, (c["x"] + c["w"] + 3) & ~3
        # the poses on whole cells, with the plate round them; which pixels are another's
        im = np.repeat(doc.plate[y:y + h, x0:x1][None], self.n, 0).copy()
        ch = (c["px"] != c["px"][0]).any(0)
        dx = c["x"] - x0
        q = im[:, :, dx:dx + c["w"]]
        q[:, ch] = c["px"][:, ch]
        own = doc.owner[y:y + h, x0:x1]
        self.seqs = list(c["seqs"])
        self.used = self.what_plays()
        self.im = im
        self.pairs = self.want()
        # its box: the cells that change, no more
        on = np.zeros(im.shape[1:], bool)
        for a, b in self.pairs:
            on |= im[a] != im[b]
        self.poses = sorted({p for q in self.pairs for p in q} | {0})
        if self.pairs:
            ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
            y0, y1, a0, a1 = int(ys[0]), int(ys[-1]) + 1, int(xs[0]) & ~3, (int(xs[-1]) & ~3) + 4
        else:
            y0, y1, a0, a1 = 0, 1, 0, 4
        self.im, self.y, self.h, self.x0, self.x1 = im[:, y0:y1, a0:a1], y + y0, y1 - y0, x0 + a0, x0 + a1
        own = own[y0:y1, a0:a1]
        self.other = (own >= 0) & (own != i)
        self.wide = (self.x1 - self.x0) // 4
        self.diffs = {}
        self.attr, self.masks = self.whose()
        self.band = self.bands()
        self.early = {0} | {p for k in self.doc.held(self) for p, _ in c["seqs"][k]}       # (what it shows until something happens)
        self.cels, self.steps = {}, {}
        for a, b in self.pairs:
            self.step(a, b)
        # how often in the show each is made, about: a hold for a hundred seconds, a sequence as often as the script plays it
        self.often = dict.fromkeys(self.steps, 0.5)
        for k, f in self.used.items():
            q = [p for p, _ in self.c["seqs"][k]]
            n = 100 * f if f > 0.05 else sum(1 for x in doc.d["script"] if x[0] in ("play", "playw") and x[1] == self.name and x[2] == k)
            for e in zip(q, q[1:]):
                if e in self.often:
                    self.often[e] += n

    # -- which steps
    def what_plays(self):
        """{sequence: how many times a second each of its steps is made, roughly}."""
        out = {}
        s = self.doc.d["script"]
        held = [self.c["hold"]] if self.c["hold"] else []
        held += [q[2] for q in s if q[0] == "loop" and q[1] == self.name and q[2]]
        for k in held:
            out[k] = 1000.0 / sum(ms for _, ms in self.c["seqs"][k])
        for q in s:
            if q[0] in ("play", "playw") and q[1] == self.name:
                need(q[2] in self.c["seqs"], "the script plays %s of clip %s: it has none" % (q[2], self.name))
                out.setdefault(q[2], 0.02)
        return out

    def flow(self):
        """The script as this clip meets it, each piece with where it can go next: ("ev", command, sequence), ("time",
        ms) for what is certainly waited, 0 where nobody can say, ("way", places), ("end",) where another scene follows: a scene
        begins fresh, so nothing leads from there to the top. Without one the script begins again."""
        s, code = self.doc.d["script"], []

        def time(ms):
            if code and code[-1] and code[-1][0] == "time" and len(code) not in marks:
                code[-1] = ("time", code[-1][1] + ms)
            else:
                code.append(("time", ms))
        marks = set()

        def here():
            marks.add(len(code))
            return len(code)

        def block(at, n):
            end = at + n
            while at < end:
                op, a = s[at][0], s[at][1:]
                at += 1
                if op in ("play", "playw", "loop") and a[0] == self.name:
                    code.append(("ev", op, a[1]))
                elif op == "wait":
                    time(a[0] * 1000)
                elif op in ("cam", "fade"):
                    time(a[1] * 1000)
                elif op in ("playw", "song"):
                    time(0)
                elif op == "scene":
                    code.append(("end",))
                elif op == "maybe":
                    w = here()
                    code.append(None)
                    block(at, a[1])
                    at += a[1]
                    code[w] = ("way", [w + 1, here()])
                elif op == "times":
                    lo, hi = a[0] if isinstance(a[0], (list, tuple)) else (a[0], a[0])
                    w = here()
                    code.append(None)
                    block(at, a[1])
                    at += a[1]
                    if hi > 1:
                        x = here()
                        code.append(("way", [w + 1, x + 1]))
                    code[w] = ("way", ([w + 1] if hi else []) + ([here()] if not lo else []))
                    here()
                elif op == "oneof":
                    w = here()
                    code.append(None)
                    starts, outs = [], []
                    for n1 in a:
                        starts.append(here())
                        block(at, n1)
                        at += n1
                        outs.append(here())
                        code.append(None)
                    for x in outs:
                        code[x] = ("way", [here()])
                    code[w] = ("way", starts)
        block(0, len(s))
        code.append(("top",))
        return code

    def seams(self):
        """Which sequence can follow which, None being home: the script gone through (`flow`) with every pass of a
        sequence ending where it may - while the script waits, for what stands together in it is done at once. A state is (the place in the script, the sequence that runs, was it played, what
        waits, the hold, does the script stand until it is over)."""
        code = self.flow()
        long = {k: sum(ms for _, ms in v) for k, v in self.c["seqs"].items()}
        out, seen = set(), set()
        todo = [(0, None, False, (), self.c["hold"], False)]
        while todo:
            st = todo.pop()
            if st in seen:
                continue
            seen.add(st)
            n, run, one, wait, hold, blk = st
            nxt = wait[0] if wait else hold
            blk = blk and bool(wait or one)
            q = code[n]
            if (blk or q[0] in ("time", "end")) and (run is not None or nxt is not None):       # (the pass that runs ends)
                out.add((run, nxt))
                todo.append((n, nxt, bool(wait), wait[1:], hold, blk))
            if blk:
                continue
            if q[0] == "way":
                todo += [(m, run, one, wait, hold, False) for m in q[1]]
            elif q[0] == "time":                        # (so long that whatever was asked for has been played out)
                if q[1] and q[1] > (long[run] if run else 0) + sum(long[k] for k in wait) + 100 and (wait or one or run != hold):
                    continue
                todo.append((n + 1, run, one, wait, hold, False))
            elif q[0] == "top":
                todo.append((0, run, one, wait, self.c["hold"], False))
            elif q[0] == "ev":
                if q[1] == "loop":
                    todo.append((n + 1, run, one, wait, q[2], False))
                elif len(wait) < 4:
                    todo.append((n + 1, run, one, wait + (q[2],), hold, q[1] == "playw"))
        return out

    def want(self):
        """The pairs that are ever side by side: a sequence's steps, and the seams between two that can meet."""
        out = set()
        pose = {k: [p for p, _ in q] for k, q in self.c["seqs"].items()}
        for k in self.used:
            out |= {(a, b) for a, b in zip(pose[k], pose[k][1:]) if a != b}
        for a, b in self.seams():
            p, q = pose[a][-1] if a else 0, pose[b][0] if b else 0
            if p != q:
                out.add((p, q))
        return sorted(out)

    # -- cells
    def whose(self):
        """({cell: which planes a step writes there}, the masks but 15). 15 where no other clip has a pixel; where one has, planes that are
        not its, as few masks as do for all of the clip's steps; 0 where nothing changes, and nothing may be written."""
        four = np.array([1, 2, 4, 8])
        free = 15 - (self.other.reshape(self.h, self.wide, 4) * four).sum(-1)
        attr = np.where(free == 15, 15, 0).astype(np.uint8)
        left = np.zeros((self.h, self.wide), np.uint8)
        for a, b in self.pairs:
            left |= ((self.im[a] != self.im[b]).reshape(self.h, self.wide, 4) * four).sum(-1).astype(np.uint8)
        left[free == 15] = 0
        masks = []
        while left.any():
            fit = {m: (left > 0) & (left & (15 - m) == 0) & (m & (15 - free) == 0) for m in range(1, 15)}
            m = max(fit, key=lambda m: (int(fit[m].sum()), -m))
            need(fit[m].any(), "clip %s: a cell no mask does for" % self.name)
            attr[fit[m]] = m
            left[fit[m]] = 0
            masks.append(m)
        # (one that may not be written matters only where a run would go over it)
        shut = attr == 0
        if shut.any():
            matters = np.zeros_like(shut)
            for a, b in self.pairs:
                on = self.cells_of(a, b) & (attr == 15)
                for d in range(2, self.gap + 2):
                    for r, c in zip(*np.nonzero(on[:, :-d] & on[:, d:])):
                        matters[r, c + 1:c + d] |= shut[r, c + 1:c + d]
            attr[shut & ~matters] = 15
        return attr, masks

    def cells_of(self, a, b):
        """The cells that change between two poses."""
        k = min(a, b), max(a, b)
        if k not in self.diffs:
            self.diffs[k] = (self.im[a] != self.im[b]).reshape(self.h, self.wide, 4).any(-1)
        return self.diffs[k]

    def bands(self):
        """Lines a band: as many as leave no cel over the time a refresh can spare it at once."""
        for n in (self.h, 48, 32, 24, 16, 12, 8, 6):
            if n > self.h or n > 255:
                continue
            worst = 0
            for a, b in self.pairs:
                on = self.cells_of(a, b)
                for r in range(0, self.h, n):
                    k = on[r:r + n]
                    worst = max(worst, C_CEL + C_CELL * int(k.sum()) + C_RUN * int((k & ~np.pad(k, ((0, 0), (1, 0)))[:, :-1]).sum()))
            if worst <= 5200:
                return n
        return min(6, self.h)

    def cuts(self, a, b):
        """The step a to b in cels, in the order the loader makes them: [(first address, runs, mask, first line, last + 1, pixels)].
        A line's cells that change are a run, with up to `gap` between them that do not and may be written. A run begins at most 255
        addresses after the one before: a cel that would not goes on in another."""
        on, out = self.cells_of(a, b), []
        rows = np.flatnonzero(on.any(1))
        b4 = self.im[b].reshape(self.h, self.wide, 4)
        for r0 in range(0, self.h, self.band):
            mine = [int(r) for r in rows[np.searchsorted(rows, r0):np.searchsorted(rows, r0 + self.band)]]
            for m in [15] + self.masks:
                cel = None
                for r in mine:
                    at, g, run = self.attr[r], 0, None
                    cs = np.flatnonzero(on[r] & (at == m))
                    runs = []
                    for c in cs:
                        c = int(c)
                        if runs and c - runs[-1][1] <= (self.gap if m == 15 else 0) and (at[runs[-1][1]:c] == 15).all():
                            runs[-1][1] = c + 1
                        else:
                            runs.append([c, c + 1])
                    for u, v in runs:
                        ad = (self.y + r) * 80 + self.x0 // 4 + u
                        if cel is None or ad - last > 255:
                            cel = [ad, [], m, r, r + 1, []]
                            out.append(cel)
                            last = ad
                        cel[1].append((ad - last, v - u))
                        cel[4] = r + 1
                        cel[5].append(b4[r, u:v].tobytes())
                        last = ad + v - u
        for c in out:
            need(len(c[1]) <= 250, "clip %s: a cel of %d runs" % (self.name, len(c[1])))
        return [(d, tuple(q), m, r, s, b"".join(p)) for d, q, m, r, s, p in out]

    def step(self, a, b):
        rate = sum(f for k, f in self.used.items() for (p, _), (q, _) in zip(self.c["seqs"][k], self.c["seqs"][k][1:] + self.c["seqs"][k][:1]) if (p, q) == (a, b))
        cels = []
        for first, runs, m, r0, r1, pix in self.cuts(a, b):
            key = (first, runs, m, pix)
            if key not in self.cels:
                c = self.cels[key] = Cel()
                c.di, c.runs, c.mask, c.pix, c.rate, c.vram, c.at, c.no, c.clip, c.row0, c.row1 = first, runs, m, pix, 0.0, 0, 0, -1, self, r0, r1
            self.cels[key].rate += rate
            cels.append(self.cels[key])
        need(all(k.clocks(0) < 65536 for k in cels), "clip %s, step %d to %d: a cel too large" % (self.name, a, b))
        need(len(cels) <= 255, "clip %s, step %d to %d: %d cels" % (self.name, a, b, len(cels)))
        self.steps[a, b] = cels

    # -- after the store is dealt out
    def clocks(self, a, b):
        return sum(c.clocks() for c in self.steps[a, b])

    def window(self, a, b):
        """(m1, m2, counts, long): the step may begin m1 counts after the beam has reached the clip's first line, and must
        have begun m2 after that, less a refresh. The loader reckons it too, in the same whole numbers (fimake.inc)."""
        cum, m1, m2 = 0, -32000, 32000
        for c in self.steps[a, b]:
            m1 = max(m1, sdiff(beam(c.row1), cum))
            cum = min(48000, cum + (c.clocks() >> 2))
            m2 = min(m2, sdiff(beam(c.row0), cum + (cum >> 2) + (cum >> 4)))
        if m1 > m2 + T_REF - 4000:              # (longer than the beam gives, or all but: from behind it, over two refreshes)
            return m1 + SPARE, 0, cum, 1
        return m1 + SPARE, m2 - SPARE, cum, 0

    def next_step(self):
        """{(from, to): the step to make first}, for every pair of poses that are used."""
        dist = {p: self.clocks(*p) for p in self.steps}
        poses = self.poses
        go = {p: p for p in self.steps}
        for k in poses:
            for a in poses:
                if (a, k) not in dist:
                    continue
                for b in poses:
                    if a != b and (k, b) in dist and dist[a, k] + dist[k, b] < dist.get((a, b), 1 << 60) and (a, b) not in self.steps:
                        dist[a, b] = dist[a, k] + dist[k, b]
                        go[a, b] = go[a, k]
        for p in self.poses:
            need(p == 0 or (0, p) in go, "clip %s: no step leads to pose %d" % (self.name, p))
        return go

    # -- the poses, on the disk: each made from another one that the loader has at hand (`Poses`)
    def slot(self):
        """Paragraphs of a pose in RAM, and behind it what the loader notes of its lines."""
        n = (4 * self.wide + 2) * self.h
        need(n < 65520, "clip %s: its box, %d x %d, is over a segment" % (self.name, 4 * self.wide, self.h))
        return (n + 15) // 16

    def order(self, most):
        """The loader's work, with at most so many poses in RAM at once and home: [("pose", pose, from, place, place), ("step", from,
        to, place, place)...], and how many places that takes. A pose stays as long as a step wants it; of those that can
        be made next the one that costs the disk the least, counted with how many it leaves to be kept."""
        p = Poses.of(self)
        best = None
        for keep in (0, 40, 200, 1000, 5000):
            got = self.walk(p, most, keep)
            if got and (best is None or got[0] < best[0]):
                best = got
        return best

    def walk(self, p, most, keep):
        left, out, tot, used = set(self.pairs), [], 0.0, 1
        at = {0: 0}                             # pose: its place
        todo = [q for q in self.poses if q]
        wants = {q: {x for e in self.pairs if q in e for x in e} - {q} for q in self.poses}
        soon = [q for q in todo if q in self.early]
        while todo:
            best = None
            if soon is not None and not soon:
                out.append(("hold",))
                soon = None
            idle = [q for q in at if q and not any(q in e for e in left)]
            for b in soon or todo:
                held = sum(1 for q in at if q and wants[q] & set(todo) - {b}) + bool(wants[b] - set(at))
                for q in at:
                    if len(at) > most and not [i for i in idle if i != q]:
                        continue
                    c = p.cost(q, b) + keep * held
                    if best is None or c < best[0]:
                        best = (c, b, q)
            if best is None:
                return None
            _, b, q = best
            if len(at) > most:
                gone = max((i for i in idle if i != q), key=lambda i: (min([p.cost(i, t) for t in todo if t != b] or [0]), i))
                place = at.pop(gone)
            else:
                place = next(i for i in range(1, most + 1) if i not in at.values())
            out.append(("pose", b, q, place, at[q]))
            tot += p.cost(q, b)
            used = max(used, place + 1)
            at[b] = place
            todo.remove(b)
            if soon:
                soon.remove(b)
            for e in sorted(left):
                if b in e and e[0] in at and e[1] in at:
                    out.append(("step", *e, at[e[0]], at[e[1]]))
                    left.discard(e)
        return tot, out + ([("hold",)] if soon is not None else []), used


class Poses:
    """What it takes to make a clip's pose from another: a line of it is the other's, or home's, or home's with a piece of
    a line of the other's laid over it, moved sideways, up or down; and what is wrong then is written, home's again or off the disk.
    Where another clip has pixels the loader's home may show any pose of that one: nothing is taken from there, and nothing put."""
    CV, CR, CH, CS, CL = 0.52, 1.25, 0.8, 2.0, 1.5      # bytes, packed: a pixel, a stretch, one of home's; a line that moves, another way
    known = {}

    @classmethod
    def of(cls, clip):
        key = zlib.crc32(clip.im.tobytes() + clip.other.tobytes()), clip.im.shape, tuple(clip.poses)
        if key not in cls.known:
            cls.known[key] = cls(clip, "%08x-%s" % (key[0], "x".join(map(str, clip.im.shape))))
        return cls.known[key]

    def __init__(self, clip, name):
        self.im, self.w = clip.im.astype(np.int16), 4 * clip.wide
        self.home, self.other = self.im[0], clip.other
        self.h = clip.h
        self.got = {}
        self.size = (2 * self.h, 2 * self.w)
        self.turn = np.exp(2j * np.pi * np.random.default_rng(1).random((3, 257)))
        self.waves = {}
        self.file = Path(CACHE) / ("poses4-%s.json" % name)
        try:
            self.costs = {tuple(map(int, k.split())): v for k, v in json.loads(self.file.read_text()).items()}
        except (OSError, ValueError):
            self.costs = {}
        self.fresh = False

    def save(self):
        if self.fresh:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            self.file.write_text(json.dumps({"%d %d" % k: v for k, v in self.costs.items()}))
            self.fresh = False

    def wave(self, p, j):
        if (p, j) not in self.waves:
            self.waves[p, j] = np.fft.fft2(np.where(self.im[p] != self.home, self.turn[j][self.im[p]], 0), self.size)
        return self.waves[p, j]

    def moves(self, a, b, n=16):
        """The ways to move pose a that bring the most of its figure onto b's: (across, down) from where in a."""
        out = [(dx, dy) for dy in (0, -1, 1) for dx in (0, 1, -1, 2, -2, 3, -3) if dx or dy]
        if a:
            r = sum(np.fft.ifft2(np.conj(self.wave(b, j)) * self.wave(a, j)).real for j in range(3))
            for k in np.argpartition(-r.ravel(), n)[:n]:
                dy, dx = divmod(int(k), self.size[1])
                dy, dx = dy - self.size[0] if dy >= self.h else dy, dx - self.size[1] if dx >= self.w else dx
                if abs(dx) <= 127 and abs(dy) <= 127 and (dx or dy) and (dx, dy) not in out:
                    out.append((dx, dy))
        return out

    def moved(self, a, dx, dy):
        """Pose a, every pixel taken from dx to the right and dy down of it; home's where there is none."""
        return self.slid(self.im[a], self.home.copy(), dx, dy)

    @staticmethod
    def slid(im, o, dx, dy):
        h, w = o.shape
        if abs(dy) < h and abs(dx) < w:
            o[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)] = im[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)]
        return o

    def price(self, base, b):
        bad = base != b
        hm = bad & (self.home == b)
        begins = lambda q: (q & ~np.pad(q, ((0, 0), (1, 0)))[:, :-1]).sum(1)  # noqa: E731
        return begins(bad) * self.CR + (bad & ~hm).sum(1) * self.CV + begins(hm) * self.CH

    def cost(self, a, b):
        if (a, b) not in self.costs:
            self.costs[a, b] = round(self.plan(a, b)[0], 2)        # (as the cache has it: the file is the same with it and without)
            self.fresh = True
        return self.costs[a, b]

    def plan(self, a, b):
        """(bytes about, the lines that change, for each what it is made from, the ways)."""
        A, B, H = self.im[a], self.im[b], self.home
        some = (A != B).any(1)
        ways = [None, None] + self.moves(a, b)
        # the piece that is laid over home's line, in cells
        nh = (B != H).reshape(self.h, self.w // 4, 4).any(-1)
        lo = np.where(nh.any(1), nh.argmax(1), 0)
        hi = np.where(nh.any(1), self.w // 4 - nh[:, ::-1].argmax(1), 0)
        x = np.arange(self.w)
        over = (x >= 4 * lo[:, None]) & (x < 4 * hi[:, None])
        src = [A, H] + [np.where(over, self.moved(a, *q), H) for q in ways[2:]]
        C = np.array([(0.8 if q is None else self.CS) + self.price(s, B) for q, s in zip(ways, src)])
        if self.other.any():                    # (another clip's pixels are neither moved nor written over)
            oth = np.where(self.other, 1, 0).astype(np.int16)
            for k, (dx, dy) in enumerate(ways[2:], 2):
                C[k, ((self.slid(oth, np.zeros_like(oth), dx, dy) | oth).astype(bool) & over).any(1)] = 1e6
        C[:, ~some] = 0
        turn = np.r_[0.3, 0.3, [self.CL] * (len(ways) - 2)]
        D, back = C[:, 0] + turn, []
        for y in range(1, self.h):
            i = int(D.argmin())
            sw = D[i] + turn
            back.append(np.where(D <= sw, np.arange(len(ways)), i))
            D = np.minimum(D, sw) + C[:, y]
        k = int(D.argmin())
        tot, pick = float(D[k]), [k]
        for bk in reversed(back):
            pick.append(int(bk[pick[-1]]))
        return tot, some, pick[::-1], ways, src, lo, hi

    GAP = 2

    def emit(self, a, b, out):
        """Pose b from pose a: the lines' codes to out.ctl, the stretches to out.skip and out.count, the pixels to out.pix."""
        _, some, pick, ways, src, lo, hi = self.plan(a, b)
        B, H, G, w = self.im[b], self.home, self.GAP, self.w
        still, now, p0, p1, x0 = 0, None, 0, 0, 0
        for y in range(self.h):
            if not some[y]:
                still += 1
                continue
            while still:
                out.ctl.append(min(still, 100))
                still -= min(still, 100)
            k = pick[y]
            s, t = src[k][y], B[y]
            if k < 2:
                out.ctl.append(128 + k)
            else:
                if ways[k] == now:
                    out.ctl.append(130)
                else:
                    now = ways[k]
                    out.ctl += bytes([131, now[0] & 255, now[1] & 255])
                out.ctl += bytes([int(lo[y] - p0) & 255, int(hi[y] - p1) & 255])
                p0, p1 = lo[y], hi[y]
            bad = s != t
            home = bad & (H[y] == t)
            i, last, oth = 0, 0, self.other[y]
            begun = len(out.skip)
            while i < w:
                if not bad[i]:
                    i += 1
                    continue
                e = i
                if home[i]:
                    while e < w and H[y, e] == t[e] and bad[e:e + G + 1].any() and not oth[e]:
                        e += 1
                else:
                    while e < w and bad[e:e + G + 1].any() and not oth[e] and not (e + 3 <= w and home[e:e + 3].all()):
                        e += 1
                e = min(e, i + 126)
                while i - last > 254:
                    out.skip.append(254)
                    out.count.append(0)
                    last += 254
                out.skip.append(i - last)
                out.count.append(e - i | (128 if home[i] else 0))
                if not home[i]:
                    out.pix += t[i:e].astype(np.uint8).tobytes()
                last = i = e
            if len(out.skip) > begun:           # (a line's first stretch begins about where the last such line's did)
                out.skip[begun], x0 = (out.skip[begun] - x0) % 255, out.skip[begun]
            out.skip.append(255)
        out.ctl.append(0)


# ------------------------------------------------------------------------ the scene file --
class Out:
    """Bytes with names for places."""

    def __init__(self, size=0):
        self.b = bytearray(size)

    def __len__(self):
        return len(self.b)

    def put(self, data):
        at = len(self.b)
        self.b += data
        return at


class Lists:
    """What the loader's program reads, side by side: the program itself, where the stretches begin, how long they are, the pixels."""

    def __init__(self):
        self.ctl, self.skip, self.count, self.pix = bytearray(), bytearray(), bytearray(), bytearray()
        self.hold = False


def packed_size(b):
    b = bytes(b)
    if len(b) < 16:
        return len(b)
    z = ffpack.packed(b, CACHE)[0]
    return min(len(z), len(b)) if z else len(b)


class Scene:
    def __init__(self, path, sfx=None, say=print, count=False):
        self.doc = Doc(path)
        self.sfx, self.say, self.warn = sfx or {n: i for i, n in enumerate(SFX)}, say, []
        self.clips = [Clip(self.doc, i) for i in range(len(self.doc.clips))]
        need(len(self.clips) <= MAX_CLIPS, "%d clips: %d are the most" % (len(self.clips), MAX_CLIPS))
        self.deal()
        if count:
            return
        self.segs = self.segments()
        self.arrange()
        self.head()
        self.chunks()

    # -- video memory
    def deal(self):
        """The spare video memory, where a cell takes a quarter of the time: first to the clips that hold on in a loop that would else
        take over a thirtieth of all the time there is, so that its steps are about as quick as each other; then to the steps that the beam catches: one that takes
        several refreshes is seen to wander down the picture, so what counts is how much of that is saved in the whole show, for
        the addresses it takes. What is left goes to parts of the longest steps, and then to the cels that are made the most often."""
        room = spare(self.doc.lines)
        cels = [k for c in self.clips for k in c.cels.values()]
        self.vused = 0

        def give(ks):
            for k in ks:
                k.vram = 1
                self.vused += k.vsize()
        for c in self.clips:
            seqs, slow = c.c["seqs"], {p: c.clocks(*p) for p in c.steps}
            loops = [f * sum(slow.get((a, b), 0) for (a, _), (b, _) in zip(seqs[k], seqs[k][1:] + seqs[k][:1])) for k, f in c.used.items() if f > 0.05]
            if max(loops or [0]) > 4772727 / 30:
                while True:                     # (the slowest of its steps gets the next one: all of them about as quick)
                    ways = [(c.clocks(*p), k.clocks(0), -k.di, p, k) for p, cs in c.steps.items() for k in cs if k.rate > 0.05 and k.vram != 1 and self.vused + k.vsize() <= room]
                    if not ways:
                        break
                    give([max(ways, key=lambda q: q[:4])[4]])

        def seen(c, p):
            """How much a step is seen half made: the refreshes it takes, squared, for a long wipe is worse than some short ones."""
            return (c.clocks(*p) / 50000 + 1) ** 2 if c.window(*p)[3] else 0
        steps = [(c, p) for c in self.clips for p in c.steps]
        while True:
            best = None
            for c, p in steps:
                ks = [k for k in {id(k): k for k in c.steps[p]}.values() if k.vram != 1]
                size = sum(k.vsize() for k in ks)
                if not ks or self.vused + size > room:
                    continue
                was = seen(c, p)
                if not was:
                    continue
                for k in ks:
                    k.vram = 1
                gain = c.often[p] * (was - seen(c, p)) / size
                for k in ks:
                    k.vram = 0
                if gain > 0 and (best is None or gain > best[0]):
                    best = gain, ks
            if not best:
                break
            give(best[1])
        while True:                             # (a part of a long step makes it shorter too: the longest of them first)
            ways = [(c.clocks(*p), k.vsize(), -k.di, k) for c, p in steps if seen(c, p) for k in c.steps[p] if k.vram != 1 and self.vused + k.vsize() <= room]
            if not ways:
                break
            give([max(ways, key=lambda q: q[:3])[3]])
        for k in sorted((k for k in cels if k.vram != 1), key=lambda k: (-round(k.rate, 3), k.vsize(), k.di)):
            if self.vused + k.vsize() <= room:
                give([k])
        self.ram = sum(k.rsize() for k in cels if k.vram != 1)
        self.ncels = len(cels)

    def cells(self):
        """{clip: its cels' bytes, as if all of them were in RAM}, all there is taken, and the most there can be."""
        got = {c.name: sum(k.rsize() for k in c.cels.values()) for c in self.clips}
        return got, self.ram + 4 * self.vused, CELS + 4 * spare(self.doc.lines)

    def biggest(self):
        got = self.cells()[0]
        return ", ".join("%s %d" % (n, v // 4) for n, v in sorted(got.items(), key=lambda q: -q[1])[:4]) + " cells"

    def count(self):
        """What the clips come to, a line each."""
        got, tot, most = self.cells()
        print("%-12s %5s %5s %7s   %-44s %s" % ("clip", "poses", "steps", "cells", "the worst step: pixels, clocks if in video / RAM", "while its loop holds"))
        load = 0
        for c in self.clips:
            if not c.steps:
                print("%-12s %5d     0       0   (nothing in the script or its hold plays it)" % (c.name, c.n))
                continue
            p = max(c.steps, key=lambda p: sum(k.clocks(1) for k in c.steps[p]))
            px = int((c.im[p[0]] != c.im[p[1]]).sum())
            clk = {q: c.clocks(*q) for q in c.steps}
            seqs = c.c["seqs"]
            rate = max([f * sum(clk.get((a, b), 0) for (a, _), (b, _) in zip(seqs[k], seqs[k][1:] + seqs[k][:1])) for k, f in c.used.items() if f > 0.05] or [0])
            load += rate
            print("%-12s %5d %5d %7d   %3d to %-3d %5d px  %6dk / %4dk %14s %5.1f%% of the time" % (c.name, len({q for e in c.steps for q in e}), len(c.steps), got[c.name] // 4, p[0], p[1], px,
                  sum(k.clocks(1) for k in c.steps[p]) // 1000, sum(k.clocks(0) for k in c.steps[p]) // 1000, "", rate / 47727.27))
        tot, most = tot // 4, most // 4
        print("%d cells; %d are the most (%d of them in video memory, where a cell is four times as quick): %s" % (tot, most, spare(self.doc.lines), "%d are left" % (most - tot) if tot <= most else "%d TOO MANY" % (tot - most)))
        print("a pose costs what CHANGES to and from every pose it is next to: a new neighbour is dearer than a new pose. All loops in view at once: %.0f%% of the time" % (load / 47727.27))
        return tot > most

    # -- the clips' making
    def arrange(self):
        """In which order the clips are made, out of which poses, and where every cel goes: the lists of the loader's
        program (`fimake.inc`), for the clips of the first view and for the rest."""
        c0 = self.doc.first_line()
        rest = [c for c in self.clips if c.steps]
        near = lambda c, y0, y1: c.y < y1 and c.y + c.h > y0  # noqa: E731
        first = [c for c in rest if near(c, c0, c0 + VIEW)]
        rest = [c for c in rest if c not in first]
        self.when = self.doc.needs(self.clips)
        self.first, self.rest = self.queue(first, 0), self.queue(rest, sum(k.rsize() for c in first for k in c.cels.values() if not k.vram))
        self.vat, self.rat, no, self.peak = self.doc.lines * 80, 0, 0, 0
        self.costs, self.told = {}, []
        self.lists = []
        for group in (self.first, self.rest):
            parts = []
            for c in group:                     # (one may move when its hold is made, and play when all of it is)
                more = self.make(c)
                next(q for q in more if q.hold).ctl += bytes([5, c.i])
                more[-1].ctl += bytes([6, c.i])
                parts += more
            self.lists.append(self.join(parts, group))
        self.ram = self.rat
        need(self.vat <= self.doc.lines * 80 + spare(self.doc.lines), "the cels in video memory")
        for c in self.clips:
            if c.steps:
                Poses.of(c).save()

    def queue(self, clips, full):
        """The clips in the order they are wanted in, but that one whose poses would not find room behind the cels that are there by then
        comes before others. full: the cels that are there."""
        todo, out = sorted(clips, key=lambda c: (self.when[c.name], -c.slot())), []
        ram = {c.name: sum(k.rsize() for k in c.cels.values() if not k.vram) for c in clips}

        def least(c, full):                     # (the end of its poses, at the least)
            keep, self.rat = getattr(self, "rat", 0), full
            top = min(self.places(c, got[1], got[2], c.slot(), ((c.wide + 1) * c.h + 15) // 16 if c.masks else 0)[0] for got in [c.order(n) for n in range(1, 31)] if got)
            self.rat = keep
            return 16 * top
        while todo:
            at = 0
            for i, c in enumerate(todo[1:], 1):         # (would it still fit after the one that is next?)
                if ram[todo[0].name] and least(c, full + ram[todo[0].name]) > CELS >= least(c, full):
                    at = i
                    break
            out.append(todo.pop(at))
            full += ram[out[-1].name]
        return out

    def make(self, c):
        """[Lists] of one clip, a piece at a time."""
        slot, own = c.slot(), ((c.wide + 1) * c.h + 15) // 16 if c.masks else 0
        best = None
        for most in range(1, 31):               # (the more at once, the less on the disk: as many as there is room for)
            got = c.order(most)
            if got:
                top, places = self.places(c, got[1], got[2], slot, own)
                if best is None or top <= CELS // 16:
                    best = got[1], got[2], top, places
                if top > CELS // 16 or got[2] < most + 1:
                    break
        need(best, "clip %s: its steps want more than 31 poses at once" % c.name)
        ops, used, top, places = best
        self.peak = max(self.peak, 16 * top)
        o = Lists()
        o.ctl += struct.pack("<BBBBBB", 1, c.i, c.x0 // 4, c.wide, c.band, used)
        o.ctl += b"".join(struct.pack("<H", q) for q in places)
        o.ctl.append(len(c.masks))
        if c.masks:
            o.ctl += bytes(c.masks) + struct.pack("<H", top - own)
            a, i = c.attr.reshape(-1), 0
            while i < len(a):
                e = i
                while e < len(a) and a[e] == a[i] and e - i < 255:
                    e += 1
                o.ctl += bytes([e - i, int(a[i])])
                i = e
        self.told.append("%s: %d of %d poses at once, %d bytes each; the cels begin at %d, the poses end at %d" % (c.name, used, len(c.poses), 16 * slot, self.rat, 16 * top))
        out, p, c.no = [o], Poses.of(c), {}
        c.renum = {0: 0}                        # (a pose's number in the file: the order they are made in)
        for op in ops:
            if op[0] == "pose":
                c.renum[op[1]] = len(c.renum)
        ops = [op for op in ops if op[0] != "step" or not (op[1] > op[2] and ("step", op[2], op[1], op[4], op[3]) in ops)]
        both = {op[1:3] for op in ops if op[0] == "step"} & {(b, a) for a, b in c.steps}
        bytes_ = Lists()
        for op in ops:
            o = Lists()
            if op[0] == "hold":
                o.hold = True
            elif op[0] == "pose":
                _, b, q, dst, src = op
                o.ctl += bytes([2, dst, src])
                p.emit(q, b, o)
                self.costs[c.name, b] = len(o.pix), q
                now = b
            else:                               # (with the pose that was made last: to it, from it, or the one and then the other)
                _, a, b, sa, sb = op
                other, at = (a, sa) if b == now else (b, sb)
                ways = [(other, now), (now, other)] if (a, b) in both else [(a, b)]
                o.ctl.append((80 if len(ways) > 1 else 16 if b == now else 48) + at)
                for e in ways:
                    c.no[e] = len(c.no)
                for ks in zip(*(c.steps[e] for e in ways)):     # (there and back differ in the same cells)
                    for k in ks:
                        o.ctl += self.place(k)
            for f in ("ctl", "skip", "count", "pix"):
                setattr(bytes_, f, getattr(bytes_, f) + getattr(o, f))
            out.append(o)
        self.costs[c.name] = bytes_
        return out

    def places(self, c, ops, used, slot, own):
        """Where the poses lie, in paragraphs, so that no cel is ever written over one that is still wanted: (the end of them, each
        one's place). The cels grow from below; who is wanted the longest lies highest."""
        full, last, had = self.rat, [0] * used, set()
        for op in ops:
            if op[0] == "step":
                for k in c.steps[op[1:3]]:
                    if not k.vram and id(k) not in had:
                        had.add(id(k))
                        full += k.rsize()
            for q in op[3:] + (0,):
                last[q] = full
        more = 600 * (full // RAMSEG - self.rat // RAMSEG + 1) + 32 # (a segment's end that stays empty)
        rank = sorted(range(used), key=lambda q: (-last[q], q))
        top = own + max((last[q] + more) // 16 + (i + 1) * slot for i, q in enumerate(rank))
        at = [0] * used
        for i, q in enumerate(rank):
            at[q] = top - own - (i + 1) * slot
        return top, at

    def place(self, k):
        """A cel's code in the program: 0 it is new and goes into video memory, 1 into RAM, 2 it is the one after the last that was
        spoken of so, 3 and its number."""
        if k.no < 0:
            k.no = self.nmade = getattr(self, "nmade", -1) + 1
            if k.vram == 1:
                k.at = self.vat
                self.vat += k.vsize()
                return b"\0"
            n = k.rsize()
            if self.rat % RAMSEG + n > RAMSEG:
                self.rat += RAMSEG - self.rat % RAMSEG
            g, k.at = divmod(self.rat, RAMSEG)
            k.vram = 2 * g
            self.rat += n
            need(g < RAMSEGS, "the clips' cels are more than there is room for in RAM: %s" % self.biggest())
            return b"\1"
        last, self.spoken = getattr(self, "spoken", -9), k.no
        return b"\2" if k.no == last + 1 else struct.pack("<BH", 3, k.no)

    def join(self, parts, group):
        """The pieces as chunks: (the program, the skips, the counts, [pixels]). A chunk of pixels ends before the pose that it has no room for."""
        size = 6 + sum(len(o.ctl) for o in parts) + sum(len(o.skip) + len(o.count) for o in parts) + 1
        most = WORK - size - 8
        o, pix = Lists(), []
        for q in parts:
            need(len(q.pix) <= most, "%s: a pose of %d pixels, and the loader's buffer has room for %d" % (", ".join(c.name for c in group), len(q.pix), most))
            if len(o.pix) + len(q.pix) > most:
                o.ctl.append(4)
                pix.append(bytes(o.pix))
                o.pix = bytearray()
            o.ctl += q.ctl
            o.skip += q.skip
            o.count += q.count
            o.pix += q.pix
        o.ctl.append(0)
        pix.append(bytes(o.pix))
        a = 6 + len(o.ctl)
        return struct.pack("<HHH", a, a + len(o.skip), a + len(o.skip) + len(o.count)) + bytes(o.ctl), bytes(o.skip), bytes(o.count), pix, a

    # -- the head
    def segments(self):
        """Every stretch of colours that is written together: dicts, in the numbers' order."""
        d, out = self.doc, []

        def art(z):
            a = d.art.get(z)
            if not a:
                return
            if a["nf"]:
                out.append(dict(name="flick " + z, start=a["first"], n=a["nf"], kind=1, zone=zone_no(z), per=units(d.flick_ms), seq=d.levels, flick=(a, a["nf"])))
            if a["n"] > a["nf"]:
                out.append(dict(name="art " + z, start=a["first"] + a["nf"], n=a["n"] - a["nf"], kind=0, zone=zone_no(z), per=0, seq=None, rgb=[q[a["nf"]:][None] for q in a["rgb"]]))

        def runs(z):
            for r in d.runs:
                if r["zone"] == z:
                    rgb, frames = np.array(r["rgb"]), r["frames"]
                    seq = list(r["seq"]) if r["seq"] else list(range(frames))
                    need(len(seq) <= 255 and all(0 <= k < frames for k in seq), "run %s: its order" % r["name"])
                    if r["kind"] == "cycle":    # (a frame that its order never shows is left out)
                        shown = sorted(set(seq))
                        rgb, seq, frames = rgb[:, shown], [shown.index(k) for k in seq], len(shown)
                    out.append(dict(name=r["name"], run=True, start=r["start"], n=r["n"], kind=1 if r["kind"] == "cycle" else 2, zone=zone_no(z), per=units(r["ms"]) if r["ms"] and r["kind"] == "cycle" else 0,
                                    seq=seq if r["kind"] == "cycle" else None, frames=frames, rgb=rgb, ms=r["ms"]))
        out.append(dict(name="black", start=0, n=1, kind=0, zone=0, per=0, seq=None, rgb=[np.zeros((1, 1, 3), np.uint8)] * len(d.moods)))
        art("common")
        runs(None)
        for z in ("top", "low"):
            art(z)
            runs(z)
        need(len(out) <= MAX_SEGS, "%d stretches of colours: %d are the most" % (len(out), MAX_SEGS))
        # their first steps are spread over the time to the quickest one's next
        cyc = [s for s in out if s["per"]]
        for i, s in enumerate(cyc):
            s["phase"] = max(1, int(s["per"] * (i + 1) / (len(cyc) + 1)))
        fl = [s for s in out if "flick" in s]   # (one fire: its two zones' colours step together)
        for s in fl:
            s["phase"] = fl[0]["phase"]
        return out

    def colours(self, blocks):
        """The colours for the disk: blocks of (moods, frames, colours, 3), each with its four places in some order and, or not,
        as differences to the frame before and to the mood before. (The records, the bytes.)"""
        def coded(a, way, how):
            b = a.astype(np.int16)
            if how & 1:
                b = np.concatenate([b[:1], b[1:] - b[:-1]])
            if how & 2:
                b = np.concatenate([b[:, :1], b[:, 1:] - b[:, :-1]], 1)
            return (b & 255).astype(np.uint8).transpose(way).tobytes()
        ways = [(w, h) for w in itertools.permutations(range(4)) for h in range(4)]
        pick = [None, None]
        kind = [int(a.shape[1] > 2) for a in blocks]        # (what stands; what plays)
        for k in (1, 0):
            mine = [a for a, q in zip(blocks, kind) if q == k]
            if mine:
                size = sorted((len(zlib.compress(b"".join(coded(a, *w) for a in mine), 9)), w) for w in ways)
                pick[k] = min((packed_size(b"".join(coded(a, *w) for a in mine)), w) for _, w in size[:6])[1]
        rec, out = b"", b""
        for a, k in zip(blocks, kind):
            way, how = pick[k]
            rec += bytes([*a.shape[:3], sum(v << 2 * i for i, v in enumerate(way)), how])
            out += coded(a, way, how)
        return rec, out

    def head(self):
        """The head's bytes on the disk, and behind them what the loader makes: the colours, the cels' records, the steps', the
        flicker's tables."""
        d = self.doc
        h = Out(HEAD_SIZE)
        segs = self.segs
        nm = len(d.moods)
        cache = {}

        def once(b):
            b = bytes(b)
            if b not in cache:
                cache[b] = h.put(b)
            return cache[b]
        oseg = h.put(bytes(SEG_SIZE * len(segs)))
        self.oclip = oclip = h.put(bytes(CLIP_SIZE * len(self.clips)))
        blocks, flicks, extra, at = [], [], 0, 0
        for s in segs:                          # (bases from the colours' first byte, or from the tables')
            if "flick" in s:
                a, n = s["flick"]
                s["base"] = []
                blocks.append(np.stack([np.stack([a["rgb"][m][:n], a["glow"][m][:n]]) for m in range(nm)]))
                for m in range(nm):
                    flicks.append([extra, at + 6 * n * m, at + 6 * n * m + 3 * n, 3 * n])
                    s["base"].append(("x", extra))
                    extra += 27 * n
            else:
                a = np.array(s["rgb"])
                if (a == a[:1]).all():
                    a = a[:1]
                blocks.append(a)
                s["base"] = [("p", at + a[0].size * (m if len(a) > 1 else 0)) for m in range(nm)]
            at += blocks[-1].size
            s["oseq"] = once(bytes(s["seq"])) if s["seq"] else 0
        rec, self.pal_bytes = self.colours(blocks)
        opal = h.put(rec)
        clip_recs, nstep, nlist = [], 0, 0
        for c in self.clips:
            need(len(c.steps) <= 254, "clip %s: %d steps, 254 are the most" % (c.name, len(c.steps)))
            nn, at_ = len(c.poses), getattr(c, "renum", {0: 0})
            nxt = bytearray(b"\xff" * (nn * nn))
            if c.steps:
                for (a, b), p in c.next_step().items():
                    nxt[at_[a] * nn + at_[b]] = c.no[p]
            onext = once(nxt)
            os_ = []
            for k in c.seqs:
                q = c.c["seqs"][k]
                need(len(q) <= 255, "clip %s: sequence %s is %d long" % (c.name, k, len(q)))
                os_.append(once(bytes([len(q)]) + b"".join(struct.pack("<BH", at_.get(p, 0), units(ms)) for p, ms in q)))
            clip_recs.append((c, onext, STEP_SIZE * nstep, h.put(b"".join(struct.pack("<H", o) for o in os_))))
            nstep += len(c.steps)
            nlist += sum(len(q) for q in c.steps.values())
        self.code = self.script()
        oscr = h.put(self.code)
        after = h.put(self.after) if self.after else 0
        ofl = h.put(struct.pack("<H", len(flicks)) + bytes(8 * len(flicks)))
        if len(h) & 1:
            h.put(b"\0")
        self.ocel = ocel = len(h)               # what the loader makes
        self.ostep = ostep = ocel + CEL_SIZE * self.ncels
        self.olist = olist = ostep + STEP_SIZE * nstep
        ocol = olist + 2 * nlist
        n = ocol + len(self.pal_bytes)
        for i, (x, a, b, k) in enumerate(flicks):
            struct.pack_into("<HHHH", h.b, ofl + 2 + 8 * i, n + x, ocol + a, ocol + b, k)
        for i, s in enumerate(segs):
            base = [{"x": n, "p": ocol}[k] + b for k, b in s["base"]]
            base += [base[-1]] * (FS_MOODS - len(base))
            struct.pack_into("<BBBBHHHBBH4H", h.b, oseg + SEG_SIZE * i, s["start"], s["n"], s["kind"], s["zone"], s["per"], s.get("phase", 0), s["oseq"], len(s["seq"] or []), 0, 3 * s["n"], *base)
            struct.pack_into("<H", h.b, oseg + SEG_SIZE * i + 32, s["per"])
        for i, (c, onext, at, oseqs) in enumerate(clip_recs):
            if not c.steps:
                h.b[oclip + CLIP_SIZE * i + 30] = 3
            hold = c.seqs.index(c.c["hold"]) if c.c["hold"] else 255
            c.ostep = ostep + at
            struct.pack_into("<HHBBHHHB", h.b, oclip + CLIP_SIZE * i, c.y, c.h, len(c.poses), len(c.seqs), onext, c.ostep, oseqs, hold)
        store = (n + extra + 15) & ~15
        need(store <= ROOM, "the scene's head is %d bytes, %d more than there is room for" % (store, store - ROOM))
        a, b = d.split or (0, 0)
        struct.pack_into("<2sHHHBBBBHHHHHHHHBBHHHH", h.b, 0, b"FS", d.lines, a, b, d.d["bank"] if d.split else 0, nm, len(segs), len(self.clips), oseg, oclip, oscr, ofl, d.first_line(), store, olist, ocel,
                         1 if d.split else 0, 0, after, opal, len(blocks), ocol)
        self.head_bytes, self.store = bytes(h.b), store

    # -- the script
    def script(self):
        """The script in bytes. Blocks (maybe, oneof, times) are compiled whole, one in another."""
        d = self.doc
        segno = {s["name"]: i for i, s in enumerate(self.segs) if s.get("run")}
        clipno = {c.name: i for i, c in enumerate(self.clips)}
        lay = d.d["script"]
        need(lay, "no script")

        def ease(line, sec):
            line = int(line)
            need(0 <= line <= d.lines - VIEW, "the camera to line %d of %d" % (line, d.lines))
            return struct.pack("<HI", line, min(0xFFFFFFFF, int(round(2 ** 32 / max(1.0, sec * REFRESH)))))

        def run(n):
            need(n in segno, "the script speaks of a run %r: there is none" % (n,))
            return segno[n]

        def clip(n, q=0, none=False):
            need(n in clipno, "the script speaks of a clip %r: there is none" % (n,))
            c = self.clips[clipno[n]]
            if q is None and none:
                return bytes([clipno[n], 255])
            need(q in c.seqs, "clip %s has no sequence %r" % (n, q))
            return bytes([clipno[n], c.seqs.index(q)])

        def one(q):
            """A command that counts no others."""
            op, a = q[0], list(q[1:])
            b = bytes([OPS[op]])
            if op in ("cam", "pan"):
                return b + ease(a[0], a[1])
            if op == "wait":
                u, more = units(a[0] * 1000), b""
                while u > 24000:
                    more += b + struct.pack("<H", 24000)
                    u -= 24000
                return more + b + struct.pack("<H", max(1, u))
            if op in ("play", "playw"):
                return b + clip(*a[:2])
            if op == "loop":
                return b + clip(a[0], a[1], True)
            if op == "state":
                s = run(a[0])
                need(self.segs[s]["kind"] == 2 and 0 <= a[1] < self.segs[s]["frames"], "state %s %s: no such frame, or it plays by itself" % (a[0], a[1]))
                return b + bytes([s, a[1]])
            if op == "rate":
                s = run(a[0])
                need(self.segs[s]["kind"] == 1, "rate %s: it is a state" % a[0])
                return b + struct.pack("<BH", s, units(a[1]) if a[1] else 0)
            if op == "mood":
                need(a[0] in d.moods, "there is no mood %r" % (a[0],))
                return b + struct.pack("<BH", d.moods.index(a[0]), units(a[1] * 1000 / 16))
            if op == "fade":
                need(a[0] in ("in", "out"), "fade %r" % (a[0],))
                return b + struct.pack("<BH", 16 if a[0] == "in" else 0, units(a[1] * 1000 / 16))
            if op == "sfx":
                need(a[0] in self.sfx, "there is no effect %r" % (a[0],))
                return b + bytes([self.sfx[a[0]]])
            if op == "scene":
                n = str(a[0]).upper()
                need(re.fullmatch(r"[A-Z0-9_]{1,8}", n), "scene %r" % (a[0],))
                self.after = self.after or n.encode().ljust(8)
                return b + n.encode().ljust(8)
            need(op == "song", "the script's %r" % (op,))
            return b

        def block(at, n, deep):
            """Commands at to at + n, those inside theirs with them. deep: how many `times` this is in."""
            need(at + n <= len(lay), "command %d counts %d more, and there are %d" % (at, n, len(lay) - at))
            out, end = b"", at + n
            while at < end:
                op, a = lay[at][0], list(lay[at][1:])
                at += 1
                if op == "maybe":
                    need(at + a[1] <= end, "command %d, maybe: its block ends outside the one it is in" % (at - 1))
                    b = block(at, a[1], deep)
                    out += struct.pack("<BBH", OPS[op], max(0, min(255, int(round(a[0] * 256 / 100)) - (a[0] >= 100))), len(b)) + b
                    at += a[1]
                elif op == "oneof":
                    need(a and at + sum(a) <= end, "command %d, oneof: its blocks end outside the one it is in" % (at - 1))
                    bs = []
                    for n in a:
                        bs.append(block(at, n, deep))
                        at += n
                    tail = 0                    # (from the last one: what each has to jump over)
                    for i in range(len(bs) - 1, -1, -1):
                        if i < len(bs) - 1:
                            bs[i] += struct.pack("<BH", OPS["jump"], tail + 2)
                        tail += len(bs[i])
                    table, off = b"", 2 * len(bs)
                    for i, b in enumerate(bs):  # (each from its own word)
                        table += struct.pack("<H", off - 2 * i)
                        off += len(b)
                    out += bytes([OPS[op], len(bs)]) + table + b"".join(bs)
                elif op == "times":
                    need(at + a[1] <= end, "command %d, times: its block ends outside the one it is in" % (at - 1))
                    need(deep < 4, "command %d: `times` is not deeper than 4" % (at - 1))
                    lo, hi = a[0] if isinstance(a[0], (list, tuple)) else (a[0], a[0])
                    need(0 <= lo <= hi <= 254, "command %d: times %r" % (at - 1, a[0]))
                    b = block(at, a[1], deep + 1)
                    b += struct.pack("<BBH", OPS["next"], deep, len(b) + 1)
                    out += struct.pack("<BBBBH", OPS[op], deep, lo, hi - lo + 1, len(b)) + b
                    at += a[1]
                else:
                    need(op in OPS and op not in ("end", "jump", "next"), "the script's %r" % (op,))
                    out += one(lay[at - 1])
            return out
        self.after = b""
        b = block(0, len(lay), 0) + b"\0"
        need(len(b) < 30000, "the script is %d bytes" % len(b))
        return b

    # -- the chunks
    def chunks(self):
        d = self.doc
        c0 = d.first_line()
        self.list = [(K_HEAD, 0, self.head_bytes), (K_PAL, 0, self.pal_bytes)]

        def plate(y0, y1):
            while y0 < y1:
                n = min(200, y1 - y0)
                self.list.append((K_PLATE, y0, d.plate[y0:y0 + n].tobytes()))
                y0 += n

        def clips(q):
            ctl, skip, count, pix, at = q
            if len(ctl) > 7:
                self.list += [(K_BUILD, 0, ctl), (K_LOAD, at, skip), (K_LOAD, at + len(skip), count)]
                self.list += [(K_PIX, at + len(skip) + len(count), p) for p in pix]
        plate(c0, c0 + VIEW)
        self.list += [(K_SHOW, 0, b""), (K_GO, 0, b"")]     # (the script begins: who is not made yet, it waits for)
        lo, hi = min([c.y for c in self.first] + [c0]), max([c.y + c.h for c in self.first] + [c0 + VIEW])
        plate(c0 + VIEW, hi)                     # (a clip's home is taken off the card)
        plate(lo, c0)
        clips(self.lists[0])
        plate(hi, d.lines)
        plate(0, lo)
        self.list.append((K_PLATED, 0, b""))
        clips(self.lists[1])
        need(len(self.list) <= 40, "%d chunks" % len(self.list))
        pack_ahead([b for _, _, b in self.list])
        body, table = bytearray(), bytearray()
        at = HDR + 12 * len(self.list)
        self.sizes, self.unz = [], 0
        for k, arg, b in self.list:
            z, clk = (ffpack.packed(b, CACHE) if len(b) >= 16 else (None, 0))
            if z is None or len(z) >= len(b):
                z, clk = b, 0
            table += struct.pack("<BBHIHH", k, int(z is not b), arg & 0xFFFF, at + len(body), len(z), len(b))
            body += z
            self.sizes.append((k, arg, len(b), len(z)))
            self.unz += clk
        self.file = struct.pack("<4sBBHIH", b"FSC1", FS_VER, len(self.list), self.store, max(self.ram, self.peak), d.first_line()).ljust(HDR, b"\0") + bytes(table) + bytes(body)

    # -- what the host can check
    def check(self):
        """The file unpacked, and its program run on a card of numpy: every step shows its pose."""
        card = Card(self.file)
        n = card.load()
        d, done = self.doc, 0
        need(n == self.ncels, "%d cels of %d were made" % (n, self.ncels))
        need((card.glass(d.lines) == d.plate).all(), "the plate is not what is on the card")
        head = card.head
        for i, s in enumerate(self.segs):       # the colours
            r = self.oseg_at(i)
            for m in range(len(d.moods)):
                if "flick" not in s:
                    a, at = np.array(s["rgb"])[m], struct.unpack_from("<H", head, r + 14 + 2 * m)[0]
                    need(bytes(head[at:at + a.size]) == a.astype(np.uint8).tobytes(), "the colours of %s" % s["name"])
        for c in self.clips:
            for (a, b), cels in c.steps.items():
                card.vm[:, :d.lines * 80] = self.with_pose(c, a).reshape(-1, 4).T
                st = c.ostep + STEP_SIZE * c.no[a, b]
                to, nc, ol, m1, m2, cost, big = struct.unpack_from("<BBHhhHH", head, st)
                need((to, nc, m1, m2, cost, big) == (c.renum[b], len(cels), *c.window(a, b)), "clip %s, step %d to %d: its record %s, %s" % (c.name, a, b, (to, nc, m1, m2, cost, big), c.window(a, b)))
                for j, k in enumerate(cels):
                    q = card.cel(struct.unpack_from("<H", head, ol + 2 * j)[0])
                    need(q == (k.at, k.di, k.cost(), k.mask, k.vram), "clip %s, step %d to %d, a cel: %s" % (c.name, a, b, q))
                    card.show(q)
                bad = int((card.glass(d.lines) != self.with_pose(c, b)).sum())
                need(not bad, "clip %s, step %d to %d: %d pixels wrong" % (c.name, a, b, bad))
                done += 1
        return done

    def oseg_at(self, i):
        return HEAD_SIZE + SEG_SIZE * i

    def with_pose(self, c, k):
        im = self.doc.plate.copy()
        im[c.y:c.y + c.h, c.x0:c.x1] = c.im[k]
        return im

    # -- the report
    def report(self, budget=False):
        d, say = self.doc, self.say
        n = len(self.file)
        kinds = {K_HEAD: "head", K_PAL: "colours", K_PLATE: "plate", K_BUILD: "lists", K_LOAD: "lists", K_PIX: "pixels"}
        tot = {}
        for k, _, u, z in self.sizes:
            q = tot.setdefault(kinds.get(k, "-"), [0, 0])
            q[0] += u
            q[1] += z
        say("%s: %d bytes, %d clusters of a 360KB disk's 354; unpacking %.1f s, %d chunks" % (d.name, n, -(-n // 1024), self.unz / 4772727, len(self.list)))
        say("  " + ", ".join("%s %d <- %d" % (k, z, u) for k, (u, z) in tot.items() if u))
        if budget:
            for k, a, u, z in self.sizes:
                if k == K_PLATE:
                    say("    plate, lines %3d to %3d  %6d" % (a, a + u // 320, z))
            sum_ = {c.name: [packed_size(getattr(self.costs[c.name], f)) for f in ("ctl", "skip", "count", "pix")] for c in self.clips if c.steps}
            real = tot["lists"][1] + tot["pixels"][1]
            f = real / max(1, sum(sum(v) for v in sum_.values()))       # (together they pack better than each by itself)
            for q in self.told:
                say("    making " + q)
            for nm, v in sorted(sum_.items(), key=lambda q: -sum(q[1])):
                big = sorted(((px, b, q) for (k, b), (px, q) in ((k, v) for k, v in self.costs.items() if isinstance(k, tuple)) if k == nm), reverse=True)
                say("    clip %-12s %6d  (its lists %d, its pixels %d); the dearest poses, in pixels off the disk: %s"
                    % (nm, round(f * sum(v)), round(f * sum(v[:3])), round(f * v[3]), ", ".join("%d from %d: %d" % (b, q, px) for px, b, q in big[:6])))
        say("  memory: head %d with what the loader makes, cels %d in RAM and %d with the poses they are made of (%d are the most): a claim of %d KB; video memory: cels %d of %d spare"
            % (self.store, self.ram, self.peak, CELS, -(-(self.store + max(self.ram, self.peak)) // 1024), self.vused, spare(d.lines)))
        if self.store + max(self.ram, self.peak) > CLAIM:
            self.warn.append("%d bytes over the claim's %d: there may be no room for it on a 640 KB machine beside the file" % (self.store + max(self.ram, self.peak) - CLAIM, CLAIM))
        for z in ((0,) if not d.split else (1, 2)):
            sg = [s for s in self.segs if s["zone"] in (0, z)]
            mean = sum(s["n"] / s["per"] for s in sg if s["per"]) * (T_REF / 1024)
            top = max([s["n"] for s in sg if s["per"]] or [0])
            say("  colours%s: %d stretches, %.1f a refresh in the mean, the longest step %d" % ({0: "", 1: ", top", 2: ", low"}[z], len(sg), mean, top))
            if mean > (45 if VIEW == 240 else 30):
                self.warn.append("%.1f colours a refresh in the mean (%d is the aim, %d all there are)" % (mean, 40 if VIEW == 240 else 22, BUDGET))
        load = 0
        for c in self.clips:
            if not c.steps:
                say("  clip %-12s never plays" % c.name)
                continue
            clk = {p: c.clocks(*p) for p in c.steps}
            inv = sum(k.vram == 1 for k in c.cels.values())
            rate = sum(f * sum(clk.get((p, q), 0) for (p, _), (q, _) in zip(c.c["seqs"][k], c.c["seqs"][k][1:] + c.c["seqs"][k][:1])) for k, f in c.used.items() if f > 0.05)
            load = max(load, rate)
            say("  clip %-12s %3d poses, %3d steps, %4d cels of %d lines (%d in video memory); a step %d clocks in the mean, %d at the most; %.1f%% of the time while it holds"
                % (c.name, len(c.poses), len(c.steps), len(c.cels), c.band, inv, sum(clk.values()) / len(clk), max(clk.values()), rate / 47727.27))
            big = [p for p in sorted(c.steps) if c.window(*p)[3]]
            if big:
                p = max(big, key=lambda p: clk[p])
                say("                    %d steps are written over two refreshes, the longest %d to %d, %d clocks" % (len(big), *p, clk[p]))
        if d.split:
            a, b = d.split
            cam = d.first_line()
            for q in d.d["script"]:
                if q[0] in ("cam", "pan"):
                    if (cam > b - VIEW) != (q[1] > b - VIEW) or (cam < a) != (q[1] < a):
                        D = abs(q[1] - cam)
                        fast = 1.5 * D / max(q[2], .01) / REFRESH
                        gap = b - VIEW - a
                        if gap / max(fast, .01) < 9:
                            self.warn.append("the camera to %d in %.1f s goes %.1f lines a refresh over %d neutral ones: it will wait there for the colours" % (q[1], q[2], fast, gap))
                    cam = q[1]
        for w in self.warn:
            say("  WARNING: " + w)


class Card:
    """The loader (apps/postcard/fiload.inc, fimake.inc) once more, on the host: it knows the file alone."""

    def __init__(self, f):
        self.f, self.vm, self.ram = f, np.zeros((4, VBYTES), np.uint8), bytearray(RAMSEG * RAMSEGS + 65536)
        self.ncel = 0
        self.work = np.zeros(65536, np.uint8)

    def glass(self, lines):
        return self.vm[:, :lines * 80].T.reshape(lines, 320)

    def w(self, at):
        return struct.unpack_from("<H", self.head, at)[0]

    def load(self):
        f = self.f
        for i in range(f[5]):
            k, z, arg, off, pl, ul = struct.unpack_from("<BBHIHH", f, HDR + 12 * i)
            b = f[off:off + pl]
            b = ffpack.unpack(b, ul) if z else b
            need(len(b) == ul, "chunk %d does not come back" % i)
            if k == K_HEAD:
                self.head = bytearray(b).ljust(struct.unpack_from("<H", b, 22)[0], b"\0")
                self.list, self.cels = self.w(24), self.w(26)
            elif k == K_PAL:
                self.colours(b)
            elif k == K_PLATE:
                q = np.frombuffer(b, np.uint8).reshape(-1, 80, 4)
                for p in range(4):
                    self.vm[p, arg * 80:arg * 80 + 80 * len(q)] = q[:, :, p].reshape(-1)
            elif k in (K_BUILD, K_LOAD, K_PIX):
                need(arg + ul <= WORK, "chunk %d: the loader's buffer" % i)
                self.work[arg:arg + ul] = np.frombuffer(b, np.uint8)
                if k == K_BUILD:
                    self.at, (self.skip, self.count, self.pix) = 6, struct.unpack_from("<HHH", b)
                if k == K_PIX:
                    self.p = arg
                    self.program()
                    need(self.p == arg + ul, "a chunk of pixels has %d bytes too many" % (arg + ul - self.p))
        return self.ncel

    def colours(self, b):
        rec, n, at = self.w(32), self.w(34), self.w(36)
        src = 0
        for i in range(n):
            m, f, c, way, how = self.head[rec + 5 * i:rec + 5 * i + 5]
            dims, step = (m, f, c, 3), (3 * c * f, 3 * c, 3, 1)
            order = [way >> 2 * j & 3 for j in range(4)]
            a = np.zeros(m * f * c * 3, np.uint8)
            ix = np.zeros((), int)
            for j in order:
                ix = np.add.outer(ix, np.arange(dims[j]) * step[j])
            a[ix.reshape(-1)] = np.frombuffer(b, np.uint8, a.size, src)
            src += a.size
            a = a.reshape(m, f, -1)
            if how & 2:
                a = np.cumsum(a, 1, dtype=np.uint8)
            if how & 1:
                a = np.cumsum(a, 0, dtype=np.uint8)
            self.head[at:at + a.size] = a.tobytes()
            at += a.size
        need(src == len(b), "the colours' bytes")

    def byte(self):
        self.at += 1
        return int(self.work[self.at - 1])

    def word(self):
        return self.byte() | self.byte() << 8

    def program(self):
        while True:
            op = self.byte()
            if op in (0, 4):
                return
            if op in (5, 6):
                self.byte()
                continue
            if op == 1:
                c = self.w(14) + CLIP_SIZE * self.byte()
                self.y, self.h, self.st = self.w(c), self.w(c + 2), self.w(c + 8)
                self.x, self.wide, self.band, n = self.byte(), self.byte(), self.byte(), self.byte()
                self.slots = [16 * self.word() for _ in range(n)]
                self.masks, self.attr = [self.byte() for _ in range(self.byte())], None
                if self.masks:
                    self.word()
                    a = []
                    while len(a) < self.wide * self.h:
                        k = self.byte()
                        a += [self.byte()] * k
                    self.attr = a
                q = np.concatenate([self.vm[:, (self.y + r) * 80 + self.x:(self.y + r) * 80 + self.x + self.wide].T.reshape(-1) for r in range(self.h)])
                self.put(self.slots[0], q.tobytes())
                self.holds, self.made = [0] * n, 0
            elif op == 2:
                self.now = self.byte()
                self.made += 1
                self.holds[self.now] = self.made
                self.pose(self.slots[self.now], self.slots[self.byte()])
            else:
                q = op - 16 & 31
                ways = [(q, self.now, self.made), (self.now, q, self.holds[q])]
                self.make([(self.slots[a], self.slots[b], to) for a, b, to in (ways if op >= 80 else ways[:1] if op < 48 else ways[1:])])

    def put(self, at, b):
        self.ram[at:at + len(b)] = b

    def pose(self, dst, src):
        w, y, lo, hi, dx, dy, x0 = 4 * self.wide, 0, 0, 0, 0, 0, 0
        s8 = lambda v: v - 256 if v > 127 else v  # noqa: E731
        A, H = (np.frombuffer(bytes(self.ram[q:q + w * self.h]), np.uint8).reshape(self.h, w) for q in (src, self.slots[0]))
        out = A.copy()
        while True:
            k = self.byte()
            if k == 0:
                break
            if k < 128:
                y += k
                continue
            if k == 129:
                out[y] = H[y]
            elif k >= 130:
                if k == 131:
                    dx, dy = s8(self.byte()), s8(self.byte())
                lo, hi = lo + self.byte() & 255, hi + self.byte() & 255
                out[y] = H[y]
                if 0 <= y + dy < self.h:
                    u, v = max(4 * lo + dx, 0), min(4 * hi + dx, w)
                    if u < v:
                        out[y, u - dx:v - dx] = A[y + dy, u:v]
            x, new = 0, True
            while True:
                s = int(self.work[self.skip])
                self.skip += 1
                if s == 255:
                    break
                if new:
                    s = x0 = (s + x0) % 255
                    new = False
                n = int(self.work[self.count])
                self.count += 1
                x += s
                m = n & 127
                if n & 128:
                    out[y, x:x + m] = H[y, x:x + m]
                else:
                    out[y, x:x + m] = self.work[self.p:self.p + m]
                    self.p += m
                x += m
            y += 1
        self.put(dst, out.tobytes())

    def make(self, ways):
        """The cels of a step, or of it and the one back: [(from, to: their places, to: its number)]."""
        w, n = 4 * self.wide, 4 * self.wide * self.h
        pic = {q: np.frombuffer(bytes(self.ram[q:q + n]), np.uint8).reshape(self.h, self.wide, 4) for q in ways[0][:2]}
        diff = (pic[ways[0][0]] != pic[ways[0][1]]).any(-1)
        cum, m1, m2, lists = [0, 0], [-32000] * 2, [32000] * 2, [[], []]
        for r0 in range(0, self.h, self.band):
            for m in [15] + self.masks:
                got, runs, last = [], [], None
                for r in range(r0, min(self.h, r0 + self.band)):
                    at = self.attr[r * self.wide:(r + 1) * self.wide] if self.attr else [15] * self.wide
                    c = 0
                    while c < self.wide:
                        if not diff[r, c] or at[c] != m:
                            c += 1
                            continue
                        e, gap, k = c + 1, 0, c + 1
                        while k < self.wide:
                            if diff[r, k] and at[k] == m:
                                e, gap = k + 1, 0
                            elif m == 15 and at[k] == 15 and gap < 2:
                                gap += 1
                            else:
                                break
                            k += 1
                        ad = (self.y + r) * 80 + self.x + c
                        if last is None or ad - last > 255:
                            if runs:
                                got.append((di, runs, rows))
                            di, runs, rows, last = ad, [], [r, r + 1], ad
                        runs.append((ad - last, e - c, r, c))
                        rows[1] = r + 1
                        last = ad + e - c
                        c = e
                if runs:
                    got.append((di, runs, rows))
                for di, runs, rows in got:
                    for i, (_, b, _) in enumerate(ways):
                        code = self.byte()
                        if code < 2:
                            k = self.new(code, di, runs, m, pic[b])
                        else:
                            k = self.spoken + 1 if code == 2 else self.word()
                            self.spoken = k
                        lists[i].append(self.cels + CEL_SIZE * k)
                        clk = self.clocks(len(runs), sum(q[1] for q in runs), m, self.head[self.cels + CEL_SIZE * k + 7])
                        m1[i] = max(m1[i], sdiff(beam(rows[1]), cum[i]))
                        cum[i] = min(48000, cum[i] + (clk >> 2))
                        m2[i] = min(m2[i], sdiff(beam(rows[0]), cum[i] + (cum[i] >> 2) + (cum[i] >> 4)))
        for i, (_, _, to) in enumerate(ways):
            big = m1[i] > m2[i] + T_REF - 4000
            struct.pack_into("<BBHhhHH", self.head, self.st, to, len(lists[i]), self.list, m1[i] + SPARE, 0 if big else m2[i] - SPARE, cum[i], big)
            for q in lists[i]:
                struct.pack_into("<H", self.head, self.list, q)
                self.list += 2
            self.st += STEP_SIZE

    @staticmethod
    def clocks(r, n, m, v):
        return C_CEL + C_RUN * r + C_CELL * n if v == 1 else C_RAM + bin(m).count("1") * (C_PLANE + C_RRUN * r + C_CELL * n)

    def new(self, code, di, runs, m, B):
        """A cel's place, record and bytes."""
        k = self.ncel
        self.ncel += 1
        cells = sum(q[1] for q in runs)
        px = np.concatenate([B[r, c:c + n] for _, n, r, c in runs])
        clk = self.clocks(len(runs), cells, m, 1 - code) >> 2
        if code == 0:
            if k == 0 or not hasattr(self, "vat"):
                self.vat = self.w(2) * 80
            at, v, cost = self.vat, 1, clk + (clk >> 3)
            x = i = 0
            for s, n, _, _ in runs:
                self.vm[:, self.vat], self.vm[:, self.vat + 1] = s, n
                self.vm[:, self.vat + 2:self.vat + 2 + n] = px[i:i + n].T
                self.vat += 2 + n
                i += n
            self.vm[:, self.vat:self.vat + 2] = 0
            self.vat += 2
        else:
            self.rat = getattr(self, "rat", 0)
            planes = [p for p in range(4) if m >> p & 1]
            size = 2 * len(runs) + 3 + cells * len(planes)
            if self.rat % RAMSEG + size > RAMSEG:
                self.rat += RAMSEG - self.rat % RAMSEG
            g, at = divmod(self.rat, RAMSEG)
            v, cost = 2 * g, clk + (clk >> 2) + (clk >> 4)
            self.put(self.rat, bytes([len(runs)]) + b"".join(bytes(q[:2]) for q in runs) + b"\0\0" + b"".join(px[:, p].tobytes() for p in planes))
            self.rat += size
        struct.pack_into("<HHHBB", self.head, self.cels + CEL_SIZE * k, at, di, cost, m, v)
        return k

    def cel(self, at):
        return struct.unpack_from("<HHHBB", self.head, at)

    def show(self, c):
        """A cel onto the screen."""
        at, di, _, mask, v = c
        planes = [p for p in range(4) if mask >> p & 1]
        if v == 1:
            while self.vm[0, at + 1]:
                s, n = int(self.vm[0, at]), int(self.vm[0, at + 1])
                di += s
                self.vm[:, di:di + n] = self.vm[:, at + 2:at + 2 + n]
                di, at = di + n, at + 2 + n
            return
        at += RAMSEG * (v // 2) + 1
        runs = []
        while self.ram[at + 1]:
            runs.append((self.ram[at], self.ram[at + 1]))
            at += 2
        at += 2
        for p in planes:
            b = di
            for s, n in runs:
                b += s
                self.vm[p, b:b + n] = np.frombuffer(bytes(self.ram[at:at + n]), np.uint8)
                b, at = b + n, at + n


# ------------------------------------------------------------------------------ songs --
def songs(where, out):
    """The sound part and the songs of ffmusic's directory, one file: 'FSM1', the count, then (off, packed bytes,
    bytes) each, the bank first."""
    where = Path(where)
    bank = sorted(where.glob("*SND.BIN"))                    # (Flipper's EHSND.BIN too)
    need(len(bank) == 1, "%s: %d sound parts" % (where, len(bank)))
    parts = {}
    for p in where.glob("*M*.BIN"):
        m = re.fullmatch(r"\D*M(\d+)\.BIN", p.name)
        if m:
            parts[int(m.group(1))] = p
    need(parts and len(parts) <= 48, "%s: %d songs" % (where, len(parts)))
    files = [bank[0].read_bytes()] + [parts[k].read_bytes() for k in sorted(parts)]
    # one stream: the songs' phrases are each other's
    blob, at = bytearray(), []
    for b in files:
        while len(blob) & 15:
            blob.append(0)
        at.append((len(blob), len(b)))
        blob += b
    need(len(blob) < 64000, "the songs are %d bytes" % len(blob))
    man = where / "manifest.json"               # (a song is over at its order's last row: fi_sound rests on that)
    if man.exists():
        for m, b in zip(json.load(open(man))["songs"], files[1:]):
            need(m["last"] == b[9] - 1, "%s: over at row %d of %d" % (m["file"], m["last"], b[9]))
    z, _ = ffpack.packed(bytes(blob), CACHE)
    head = struct.pack("<4sHHH", b"FSM1", len(files), len(z), len(blob)) + b"".join(struct.pack("<HH", a // 16, n) for a, n in at)
    head += bytes(-len(head) % 16)
    Path(out).write_bytes(head + z)
    print("%s: %d songs, %d bytes, %d packed" % (Path(out).name, len(files) - 1, len(blob), len(z)))


def sfx_numbers(path):
    out = {}
    for m in re.finditer(r"^FSX_(\w+)\s+equ\s+(\d+)", Path(path).read_text(), re.M):
        out[m.group(1).lower()] = int(m.group(2))
    return out


def report(files):
    tot = 0
    for p in files:
        n = os.path.getsize(p)
        tot += -(-n // 1024)
        print("  %-14s %7d bytes %4d clusters" % (Path(p).name, n, -(-n // 1024)))
    print("  %d clusters of a 360KB disk's 354: %d are left" % (tot, 354 - tot))
    return tot


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scene", "songs", "report", "count"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("-o", "--out")
    ap.add_argument("--sfx", help="ffmusic's ffsndgen.inc: the effects' numbers")
    ap.add_argument("--budget", action="store_true", help="scene: what each piece takes on the disk")
    ap.add_argument("--any-sfx", action="store_true", help="an effect the bank has not is its first one (developing)")
    a = ap.parse_args()
    try:
        if a.cmd == "count":
            sys.exit(Scene(a.files[0], count=True).count())
        if a.cmd == "songs":
            songs(a.files[0], a.out)
        elif a.cmd == "report":
            sys.exit(report(a.files) > 354)
        else:
            sfx = sfx_numbers(a.sfx) if a.sfx else None
            if sfx is not None and a.any_sfx:
                for n in SFX:
                    sfx.setdefault(n, 0)
            s = Scene(a.files[0], sfx)
            n = s.check()
            s.report(a.budget)
            print("  unpacked and built on the host: %d steps show their poses" % n)
            if a.out:
                Path(a.out).parent.mkdir(parents=True, exist_ok=True)
                Path(a.out).write_bytes(s.file)
    except Bad as e:
        sys.exit("fspack: %s: %s" % (Path(a.files[0]).name, e))


if __name__ == "__main__":
    main()
