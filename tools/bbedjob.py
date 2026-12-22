#!/usr/bin/env python3
"""bbedjob - THE COURSE BUILDER'S JOBS (SPEC.md 148.58.8), each run as a process
by tools/bbedit.py, reporting JSON lines on stdout and killed by Cancel or by
the next edit:

    python3 tools/bbedjob.py picture COURSE.bbc OUTDIR [--name PATH] [--gaps] [--occ] [--kit]   # the Iso view's picture
    python3 tools/bbedjob.py kit     OUTDIR [COURSE.bbc] [--name PATH] [--masks]   # the Kit tab: the kit, who uses it
    python3 tools/bbedjob.py check   COURSE.bbc [--strict] [--trap] [--name PATH]   # the full check
    python3 tools/bbedjob.py route   COURSE.bbc [--strict] [--trap] [--name PATH]   # the check with its route (148.58.92)
    python3 tools/bbedjob.py ride    COURSE.bbc LINE [--name PATH]     # how each ball rides a shape
    python3 tools/bbedjob.py occ     COURSE.bbc OUTDIR Y0 [--name PATH]   # the occluders alone (SPEC.md 148.58.85)

Each line is a JSON object: {"stage": ..., "what": ...} while it works, then
{"stage": "done", "ok": true|false, ...}.

PICTURE compiles WITHOUT the occluder pass (fast) and with the part's block
limit lifted, because the picture is all it keeps: a course over the limit
still gets a picture to look at, and the CHECK says what is over. It writes
OUTDIR/cga.png, OUTDIR/herc.png, OUTDIR/owners.bin (the cell that drew each
pixel, 256 wx + wy or -1, int32 rows), on a course with art OUTDIR/depth.bin
(which op of the painter's order drew each pixel last, + 1, rows of meta
`depth`'s type: SPEC.md 148.58.88) and OUTDIR/meta.json (the size, the
origin, every mark the visibility audit weighs with its seen and hidden
pixels; with --gaps, the gap band's candidate faces, SPEC.md 148.57.4). With
--occ it also compiles WITH the occluders - the full check's own compile, shared
with it through the compile cache (SPEC.md 148.58.91), after a `picture` line
that lets the window show the picture first - and writes OUTDIR/occ.json: every
record the rule cuts, the cells it hides and the OCC/OCCG cells (SPEC.md
148.58.32), every record's pixels in the
PICTURE's lines (the occluder compile is at the kit's alignment, the picture's at
+0: 148.58.52.4).  With --kit it writes OUTDIR/kit.json: which of the picture's
8 x 8 blocks and FIELD cells are THE STANDARD KIT's (SPEC.md 148.37), off a
compile at the kit's alignment; with --occ as well, occ.json's shipped records
name their mask's kit piece (SPEC.md 148.58.52).

KIT (SPEC.md 148.58.52.3) writes OUTDIR/kitlib.json: every piece of the kit,
the pool courses (bbcourse.KIT_POOL) that use each - each compiled WITH the
kit, as it ships, through the compile cache - the open COURSE's own use, the
totals and the kit's staleness (SPEC.md 148.37.2).

CHECK is bbcourse's compile_course: the errors that refuse the course and
the warnings that do not (SPEC.md 148.58.4); a blend warning carries its two
regions' cells and the seam's pixels (148.58.18); and the ROUTE's warnings
(bbcourse.route_lint, SPEC.md 148.58.49), the builder's own, each naming the
`way` line to move or add beside.  Its `done` line carries the course's STATS
(course_stats, SPEC.md 148.58.51): each figure against its bound, the bytes on
the floppy, and every option the course uses to go past a usual bound.

OCC (SPEC.md 148.58.85) is PICTURE's --occ half alone, for an edit that changed only `noocclude` statements:
the picture stands (a noocclude lays no pixel), so only OUTDIR/occ.json is written, in the lines of the picture
whose Y0 is given; its `done` line carries what meta's `occ` would.

ROUTE (SPEC.md 148.58.92) is CHECK with the hopping autopilot's route: the check's compile defers the route
search (bbcourse.PIC_NOPLAN) when the arrows alone do not finish - the occluders, the masks, the stats and every
warning but the route's own come without it - and says `"route": "pending"`; ROUTE takes the same compile out
of the compile cache, finishes it (bbcourse.finish_route: the search, or its ROUTE SEED when the same course as
the model sees it has been searched, whatever its noocclude, nohide and art) and reports what the old check
reported, the limit, the medals and the route's warnings with it.  It runs at a LOWER PRIORITY than the window.

RIDE (SPEC.md 148.58.19) rolls each ball over the shape on line LINE - a
chute, a pit or a hump - on the play-only compile, and answers in words.
"""

import json
import os
import re
import sys
import time
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbcourse as B  # noqa: E402
import bbedmap as M  # noqa: E402


def emit(**kw):
    sys.stdout.write(json.dumps(kw) + "\n")
    sys.stdout.flush()


def refusal(e):
    """a refusal's extra keys for the window: a MOUTH that does not fit (SPEC.md 148.58.41) names its tube's line
    and the largest height in half units that does (None: none does) -> {"mouth": [line, h2 | None]} or {}"""
    return {"mouth": [e.line, e.fit]} if isinstance(e, B.MouthFit) else {}


# the CGA's sixteen colours (IRGB), by number: a course's `palette ... ground <n>` (SPEC.md 148.16.6, 148.58.96)
CGA16 = (("black", (0, 0, 0)), ("blue", (0, 0, 170)), ("green", (0, 170, 0)), ("cyan", (0, 170, 170)),
         ("red", (170, 0, 0)), ("magenta", (170, 0, 170)), ("brown", (170, 85, 0)), ("light grey", (170, 170, 170)),
         ("dark grey", (85, 85, 85)), ("light blue", (85, 85, 255)), ("light green", (85, 255, 85)),
         ("light cyan", (85, 255, 255)), ("light red", (255, 85, 85)), ("light magenta", (255, 85, 255)),
         ("yellow", (255, 255, 85)), ("white", (255, 255, 255)))


def palette(src):
    """the course's CGA colours (SPEC.md 148.16.6): its `palette` byte, else palette 1 bright; colour 0 is the
    byte's GROUND (bits 0 - 3, one of the sixteen - SPEC.md 148.58.96), black without one"""
    b = src.palette[0] if src.palette else 0x30
    bright = bool(b & 0x10)
    if b & 0x40:                                # palette 2: mode 5's (the B/W bit), cyan, red, white
        cols = [(85, 255, 255), (255, 85, 85), (255, 255, 255)] if bright else \
               [(0, 170, 170), (170, 0, 0), (170, 170, 170)]
    elif b & 0x20:
        cols = [(85, 255, 255), (255, 85, 255), (255, 255, 255)] if bright else \
               [(0, 170, 170), (170, 0, 170), (170, 170, 170)]
    else:
        cols = [(85, 255, 85), (255, 85, 85), (255, 255, 85)] if bright else \
               [(0, 170, 0), (170, 0, 0), (170, 85, 0)]
    return [CGA16[b & 15][1]] + cols


BLEND_KEYS = ("regions", "lines", "seam", "px", "cards", "x0", "y0")
NOTRAP_KEYS = ("what", "ball")                  # SPEC.md 148.14.4.1.6: NO TRAP's warning, for the window
NOOCC_KEYS = ("stmt", "why", "note", "all")


def warning(w):
    """a warning as JSON: its kind, message, line, cell and whether accepted - and a blend's two regions' cells,
    lines and seam pixels with the picture's origin they were measured at (SPEC.md 148.58.18), for the window"""
    out = {k: w[k] for k in ("kind", "msg", "line", "cell", "accepted")}
    out.update({k: w[k] for k in BLEND_KEYS if k in w})
    if w["kind"] == "unocclude":                # SPEC.md 148.53.3: a stale unocclude's NOTE and its statement's line
        out.update({k: w[k] for k in NOOCC_KEYS if k in w})
    if w["kind"] in ("noocclude", "noocclude-stale"):   # SPEC.md 148.53.1: its statement's line and every cell,
        out.update({k: w[k] for k in NOOCC_KEYS if k in w})     # for the window's highlight and its fix
        out["cells"] = [list(k) for k in w.get("cells", ())]
    if w["kind"] == "notrap":                   # SPEC.md 148.14.4.1.6: where - the source, the reached cells, the edge
        out.update({k: w[k] for k in NOTRAP_KEYS if k in w})
        out["src"] = list(w["src"]) if w.get("src") else None
        out["strand"] = list(w["strand"]) if w.get("strand") else None
        out["cells"] = [list(k) for k in w.get("cells", ())]
        out["edge"] = [list(k) for k in w.get("edge", ())]
    return out


def pickup_icons(c):
    """SPEC.md 148.58.98: the PICKUPS' icons (hourglass, speed, jump, and THE LIFE's heart) as the Iso picture
    shows them, {(x, y): ink}. The compiled picture holds every lane at pose 0, and a pickup's pose 0 is the
    bare ground (taken, or hidden: an hourglass with no limit, a heart outside a game's course), so the builder
    paints each one's pose 1 - its icon, clipped by what is in front of its cell exactly as its lane is"""
    out = {}
    if getattr(c, "sbuf", None) is None:
        return out
    for p in getattr(c, "props", None) or ():
        if p.get("art") != "icon" or p["kind"] not in B.PU_INK or not p.get("fly"):
            continue
        sF = p["at"][0] + p["at"][1]
        for (x, y), ink in p["fly"].items():
            if 0 <= x < c.width and 0 <= y + c.y0 < c.lines and c.sbuf[y + c.y0][x] <= sF:
                out[(x, y + c.y0)] = ink
    return out


def picture(path, out, name=None, gaps=False, occ=False, kit=False):
    from PIL import Image
    t0 = time.time()
    with open(path, "r", encoding="ascii", newline="") as f:
        text = f.read()
    path = name or path
    B.BLK_MAX = 1 << 30                         # the picture's alone: never a part that ships (148.58.8)
    B.RAIL_PX = True                            # SPEC.md 148.58.87: the rails' pixels, for art behind them
    B.ART_DEPTH = True                          # SPEC.md 148.58.88: the painter's order a pixel, for art ON a cell
    B.GAP_DETECT = gaps                         # the gap band's candidates, only while the overlay shows (148.58.21)
    B.PIC_NOPLAN = True                         # SPEC.md 148.58.91: no hopping autopilot's search for a picture
    emit(stage="compile", what="laying the course")
    dropped = []                                # SPEC.md 148.58.21: a `gap` an edit left banding nothing is
    while True:                                 # dropped (the window removes it from the course) - never a
        try:                                    # picture refused for a mark that no longer fits
            if M.is_map(text):                  # a pathway: its pads' courses with the extra ones (148.58.20)
                c = M.compile_map(text, path)
            else:
                c = B.compile_course(text, path, occluders=False, strict=B.KIT_LAX)   # (a warning never stops
            break                                                                    # the picture, 148.53.1)
        except B.CourseError as e:
            m = re.search(r":(\d+): gap bands nothing", str(e))
            lines = text.split("\n")
            if m and len(dropped) < 64 and 0 < int(m.group(1)) <= len(lines) and \
                    lines[int(m.group(1)) - 1].split()[:1] == ["gap"]:
                dropped.append(int(m.group(1)))
                lines[int(m.group(1)) - 1] = "#" + lines[int(m.group(1)) - 1]     # (the line numbers kept)
                text = "\n".join(lines)
                continue
            emit(stage="done", ok=False, error=str(e), secs=round(time.time() - t0, 2), **refusal(e))
            return 1
    pic_hit = B._CACHE.get("hits", 0) > 0       # (SPEC.md 148.58.91: the picture compile came from the cache)
    emit(stage="render", what="drawing the picture")
    os.makedirs(out, exist_ok=True)
    pal = palette(c.src)
    # SPEC.md 148.58.78: a play course's ART is taken back out of the picture and painted by the window itself, so
    # an art moved (or dragged) shows at once with no new picture. A pixel something later drew over the art is
    # kept, and listed (art_over) for the window to paint over the art again. A title or pathway's (a `view`)
    # stays in the picture.
    pic, art_over = c.pic, []
    art_live = c.src.view is None and getattr(c, "art_under", None) is not None and not M.is_map(text)
    if art_live and c.art_under:
        pic = [bytearray(r) for r in c.pic]
        for (x, y), (under, ink) in c.art_under.items():
            if pic[y][x] == ink:
                pic[y][x] = under
            else:
                art_over.append([x, y, pic[y][x]])
    icons = pickup_icons(c)                     # SPEC.md 148.58.98: every pickup where it stands
    if icons:
        pic = [bytearray(r) for r in pic]
        for (x, y), ink in icons.items():
            pic[y][x] = ink
    img = Image.new("RGB", (c.width, c.lines))
    img.putdata([pal[v] for r in pic for v in r])
    img.save(os.path.join(out, "cga.png"))
    h = Image.new("L", (c.width * 2, c.lines))
    data = []
    for y, row in enumerate(pic):
        for x, v in enumerate(row):
            pr = B.herc_pair(v, y, x)
            data += [255 * (pr >> 1), 255 * (pr & 1)]
    h.putdata(data)
    h.save(os.path.join(out, "herc.png"))
    emit(stage="owners", what="who drew each pixel")
    ob = B.owners_canvas(c)
    a = array("i")
    for row in ob:
        a.extend(row)
    with open(os.path.join(out, "owners.bin"), "wb") as f:
        a.tofile(f)
    with open(os.path.join(out, "parts.bin"), "wb") as f:     # (SPEC.md 148.53.2: which PART of the owner drew it)
        for row in B.parts_canvas(c):
            f.write(row)
    depth = None
    if art_live and getattr(c, "depth_px", None) is not None:   # SPEC.md 148.58.88: which op drew each pixel last
        top = max(c.cell_rank.values()) if c.cell_rank else 0     # (+ 1, 0 none) and each cell's last op, for an art
        d = array("H" if top < 65536 else "i")                    # standing ON a cell, painted live by the window
        for row in c.depth_px:
            d.fromlist(row.tolist())
        with open(os.path.join(out, "depth.bin"), "wb") as f:
            d.tofile(f)
        depth = {"type": d.typecode, "rank": [[wx, wy, r] for (wx, wy), r in sorted(c.cell_rank.items())]}
    marks = []
    try:
        for m in B.vis_marks(c):
            pix = c.prop_pix[m["prop"]]
            key = m["what"].split()[-1] if m["what"].startswith("tube") else m["what"]
            pts = pix.get(key) or []
            own = 256 * m["cell"][0] + m["cell"][1]
            marks.append({"what": m["what"], "cell": list(m["cell"]), "pct": round(m["pct"], 1), "need": m["need"],
                          "below": m["below"], "accepted": m["accepted"], "line": c.props[m["prop"]].get("line"),
                          "cover": [[o >> 8, o & 255, n] for o, n in m["cover"] if o >= 0],
                          "seen": [[x, y] for (x, y) in pts if ob[y][x] == own],
                          "hidden": [[x, y] for (x, y) in pts if ob[y][x] != own]})
    except Exception as e:                      # (the audit wants more than a picture compile holds)
        emit(stage="log", what="no visibility marks: %s" % e)

    def meta_of(occm, kitm):
        return {"width": c.width, "lines": c.lines, "x0": c.x0, "y0": c.y0, "name": c.name, "marks": marks,
                "warnings": [warning(w) for w in c.warnings] + (occm.get("warnings") or [] if occm else []),
                "occ": occm, "kit": kitm,
                "art_live": art_live, "art_over": art_over, "pal": [list(v) for v in pal],
                "rail_px": rail_runs(c) if art_live else None, "depth": depth,
                "gaps": c.gap_faces if gaps else None, "dropped_gaps": dropped, "secs": round(time.time() - t0, 2)}
    if occ or kit:                              # SPEC.md 148.58.91: the picture SHOWN before the occluders and the
        _put_json(os.path.join(out, "meta.json"), meta_of(   # kit are cut - meta's `occ` and `kit` "pending" until the
            {"pending": True} if occ else None, {"pending": True} if kit else None))     # `done` line's full meta
        emit(stage="picture", ok=True, out=out, secs=round(time.time() - t0, 2))
    occm = None
    if occ:                                     # SPEC.md 148.58.32: the occluders, only while the overlay shows
        emit(stage="occluders", what="cutting the occluders (the full rules: a while on a big course)")
        tmp = os.path.join(out, "occ.bbc")
        with open(tmp, "w", encoding="ascii", newline="") as f:
            f.write(text)                       # (the text the picture drew: dropped gap marks commented out)
        t1, h1 = time.time(), B._CACHE.get("hits", 0)
        ws, err = occluders(tmp, out, path, pic_y0=c.y0)
        os.remove(tmp)
        occm = {"error": err, "secs": round(time.time() - t1, 2),
                "partial": bool(err) and os.path.exists(os.path.join(out, "occ.json")),   # (148.58.46)
                "cached": B._CACHE.get("hits", 0) > h1,     # (SPEC.md 148.58.91)
                "warnings": []}       # (the `shade` warnings' place: none is made since SPEC.md 148.12.19)
    kitm = None
    if kit:                                     # SPEC.md 148.58.52: what comes from the kit, only while it shows
        emit(stage="kit", what="what comes from the kit")
        t1 = time.time()
        try:
            kd = kit_overlay(c, text, path)
        except B.CourseError as e:              # (the compile at the kit's alignment refused: said, not raised)
            kd = {"play": False, "why": "the course does not lay out at the kit's alignment: %s" % e}
        kd["secs"] = round(time.time() - t1, 2)
        with open(os.path.join(out, "kit.json"), "w") as f:
            json.dump(kd, f, separators=(",", ":"))
        kitm = {"secs": kd["secs"], "play": kd["play"]}
    meta = meta_of(occm, kitm)
    _put_json(os.path.join(out, "meta.json"), meta)
    emit(stage="done", ok=True, out=out, secs=meta["secs"], cached=pic_hit,
         occ_cached=occm.get("cached") if occm else None)
    return 0


def _put_json(path, d):
    """D written to PATH whole or not at all (a reader sees the old file or the new, SPEC.md 148.58.91)"""
    with open(path + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(path + ".tmp", path)


def rail_runs(c):
    """SPEC.md 148.58.87: the picture's guard-rail pixels (c.rail_px, the pixels a rail drew last) as runs
    [[y, x0, x1], ...], x1 inclusive - the pixels a `behind rails` art leaves the rail's; [] when it has none"""
    out = []
    for y, row in enumerate(getattr(c, "rail_px", None) or ()):
        x = row.find(1)
        while x >= 0:
            e = row.find(0, x)
            e = len(row) if e < 0 else e
            out.append([y, x, e - 1])
            x = row.find(1, e)
    return out


def _runs(pix):
    """a pixel set -> [[y, x0, x1], ...]: its horizontal runs, x1 inclusive"""
    out = []
    for (x, y) in sorted(pix, key=lambda p: (p[1], p[0])):
        if out and out[-1][0] == y and out[-1][2] == x - 1:
            out[-1][2] = x
        else:
            out.append([y, x, x])
    return out


def _flag_recs(c, rc, margin, lo, hi):
    """the rule's records a ball in reach position RC at whole heights LO .. HI meets, margin MARGIN - what sets its
    cell's OCC (margin 0, the reach's heights) or OCCG (BZ_CLIMB, its floor's): _laid's test, a record of a block
    of the footprint's at height z when its s is over the cell's and its top over z + margin (to the line: a
    whole height's fraction taken at every height, so a record a line from the edge may be listed that the
    compiler's count leaves out - the flag is the compiler's)"""
    out = set()
    x0, y0 = c.x0, c.y0
    xl, xh = B.foot_x(rc, x0)
    k = 8 * rc.s - 13 + y0
    for br in range((k - hi - 1) >> 3, ((k - lo + 30) >> 3) + 1):
        zmin, zmax = max(lo, k - 8 * br - 8), min(hi, k + 30 - 8 * br)
        if zmin > zmax:
            continue
        for bc in range(xl >> 3, (xh >> 3) + 1):
            for r in c.rule_by_block.get((br, bc), ()):
                if r["s"] > rc.s and r["top"] > zmin + margin:
                    out.add(id(r))
    return out


def _floor_range(c, rc):
    """a FLOOR or GOAL reach cell's grounded heights, px (as _occg takes them), or None"""
    rs = [t for t in B.tile_recs(c.tiles.get((rc.wx, rc.wy))) if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)]
    if not rs or isinstance(c.tiles.get((rc.wx, rc.wy)), B.FieldTile):
        return None
    lo = 4 * min(min(t.wbed if getattr(t, "wbed", None) is not None else t.z0, min(t.corners())) for t in rs)
    return lo, 4 * max(max(t.corners()) for t in rs)


def occ_data(c):
    """SPEC.md 148.58.32: the occluder view's data, in the picture's pixels - every record the RULE cuts (the
    records the cells' OCC and OCCG flags are counted on: c.rule_records), its pixels as runs, s, top, the cells
    that drew them, the cells whose ball positions NEED it (the cutter's test, pixel by pixel: a `noocclude` over
    all of them and it is not cut) and the cells whose flags it sets; every flagged cell;
    and (SPEC.md 148.58.44) `shipped`, the same rows for the records the PART ships (c.records, after AV and the
    merge), each with `rule`, the rule's records that share its pixels"""
    ob = B.owners_canvas(c)
    y0 = c.y0
    recs = c.rule_records
    rid = {id(r): i for i, r in enumerate(recs)}
    rails = {}
    if c.redges:                                # (each rail's pixels, as rail_pixels lays them, by its line)
        bases = {}
        for key in c.redges:
            bases.setdefault(B.rail_key(key, c.tiles), set()).add(B.rail_base(key, c.tiles))
        for key in c.redges:
            two = len(bases[B.rail_key(key, c.tiles)]) > 1
            for (x, y) in B.rail_pix(key, c.redges[key], c.tiles, c.x0, two):
                rails[(x, y + y0)] = c.redges[key].get("line")
    pb = B.parts_canvas(c)                      # (SPEC.md 148.53.2: which part of its owner's drawing, each pixel)
    out = _rec_rows(c, recs, ob, rails, pb)
    _needs(c, recs, out, c.rule_by_block)
    # the flags, and which records set them
    fl = {}
    for rc in c.reach:
        cell = (rc.wx, rc.wy)
        f = c.cells.get(cell, (0, 0, 0, 0))[3] & (B.FL_OCC | B.FL_OCCG)
        if not f:
            continue
        fl[cell] = f
        ids = _flag_recs(c, rc, 0, rc.zlo, rc.zhi)
        if f & B.FL_OCCG:
            zr = _floor_range(c, rc)
            ids |= _flag_recs(c, rc, B.CLIMB, *(zr or (rc.zlo, rc.zhi)))
        for k in ids:
            out[rid[k]]["flags"].add(cell)
    # SPEC.md 148.58.44: the records the PART ships (c.records: AV's residual and today's records, merged) - the
    # same rows, their `needs` by the same test over their own blocks, and `rule`: the rule's records sharing
    # their pixels (what each shipped record was cut as)
    ship = _rec_rows(c, c.records, ob, rails, pb)
    _needs(c, c.records, ship, c.by_block)
    at = {}
    for o in out:
        for y, x0_, x1_ in o["runs"]:
            for x in range(x0_, x1_ + 1):
                at.setdefault((x, y), []).append(o["id"])
    for o, r in zip(ship, c.records):
        o["rule"] = sorted({k for p in r["pix"] for k in at.get(p, ())})
    for o in out + ship:
        o["needs"] = sorted(o["needs"])
        o["flags"] = sorted(o["flags"])
    return {"records": out, "shipped": ship, "av": bool(c.av),
            "cells": [[x, y, f] for (x, y), f in sorted(fl.items())],
            "noocc": sorted(getattr(c, "noocc", ()) or ()),
            "nohide": sorted(getattr(c, "nohide", ()) or ())}      # (SPEC.md 148.53.2: the DRAWERS - wx, wy, part
                                                                    # - whose drawing hides no ball)


def _rec_rows(c, recs, ob, rails, pb):
    """occ_data's row for each record of RECS: its pixels as runs, s, top, the DRAWERS that drew them (`own`: [wx,
    wy, pixels, part] - the part of that cell's drawing, SPEC.md 148.53.2's NHP_* code, PB the parts), a rail's line"""
    out = []
    for i, r in enumerate(recs):
        own = {}
        rl = set()
        for p in r["pix"]:
            o = (ob[p[1]][p[0]], pb[p[1]][p[0]])
            own[o] = own.get(o, 0) + 1
            if p in rails:
                rl.add(rails[p])
        out.append({"id": i, "s": r["s"], "top": r["top"], "brow": r["brow"], "col": r["col"],
                    "own": [[o >> 8, o & 255, n, k] for (o, k), n in sorted(own.items(), key=lambda kv: (-kv[1], kv[0]))
                            if o >= 0],
                    "rails": sorted(l_ for l_ in rl if l_), "runs": _runs(r["pix"]), "needs": set(), "flags": set()})
    return out


def _needs(c, recs, out, by_block):
    """who NEEDS each record of RECS (OUT its rows, BY_BLOCK its blocks): _occluders' test over the reach (feet_real,
    the cutter's poses), pixel by pixel"""
    rid = {id(r): i for i, r in enumerate(recs)}
    hi = {id(r): (max(m["s"] for m in r.get("members") or (r,)), max(m["top"] for m in r.get("members") or (r,)))
          for r in recs}                        # (a merged record's s and top are its first member's: the test
    sb, tb, y0 = c.sbuf, c.tbuf, c.y0           # below skips on the highest of its members')
    dyn = getattr(c, "cutdyn", None)
    plane = dyn is not None and (len(dyn) < 3 or dyn[2])     # (SPEC.md 148.49.9, as the cutter)
    for rc, zlo, zhi, xl, xh, yt0, yb0, flo, _vd in B.feet_real(c.reach, c.tiles, c.x0, dyn):
        pl = B.ball_plane(c.tiles, rc, c.x0, y0) if plane and flo else None
        s = rc.s
        ytop, ybot = yt0 - zhi + y0, yb0 - zlo + y0
        cell = (rc.wx, rc.wy)
        for br in range(max(ytop, 0) >> 3, (ybot >> 3) + 1):
            for bc in range(max(xl, 0) >> 3, (xh >> 3) + 1):
                for r in by_block.get((br, bc), ()):
                    o = out[rid[id(r)]]
                    sh, th = hi[id(r)]
                    if sh <= s or th <= zlo or cell in o["needs"]:
                        continue
                    for (x, y) in r["pix"]:
                        if not (xl <= x <= xh and ytop <= y <= ybot):
                            continue
                        sp, tp = sb[y][x], tb[y][x]
                        if sp <= s:
                            continue
                        zmax = zhi if tp > zhi else tp - 1
                        if zmax < zlo or (flo and tp <= zlo + B.CLIMB) or (pl is not None and tp <= pl(x, y)):
                            continue
                        if y < yt0 - zmax + y0 - (1 if zmax < zhi else 0):
                            continue
                        o["needs"].add(cell)
                        break


def occluders(path, out, name=None, pic_y0=None):
    """the --occ half of PICTURE: the course compiled WITH its occluders (the part's block limit lifted, as the
    picture's), written to OUTDIR/occ.json; -> the compile's warnings, or an error string.  PIC_Y0: the picture's
    Y0 - a play course's occluder compile is at the kit's alignment (SPEC.md 148.37.6) and the picture's at +0, so
    every line written is moved up by the difference into the picture's lines (148.58.52.4); and each shipped
    record names its mask's kit piece (`kmask`, 148.58.52.2)"""
    t0 = time.time()
    with open(path, "r", encoding="ascii", newline="") as f:
        text = f.read()
    refused = None
    try:
        c = check_compile(text, name or path)
    except B.CourseError as e:
        c = partial_course(e)                   # SPEC.md 148.58.46: a refusal AFTER the cut still shows the cut
        if c is None:
            return None, str(e)
        refused = str(e)
    d = occ_data(c)
    d["kit"] = kit_masks(c, d)
    d["dy"] = 0
    if pic_y0 is not None and c.y0 != pic_y0:
        d["dy"] = c.y0 - pic_y0
        shift_occ(d, d["dy"])
    d["secs"] = round(time.time() - t0, 2)
    d["refused"] = refused
    d["noocc_own"] = sorted({k for cs, _l in getattr(getattr(c, "src", None), "noocc", None) or () for k in cs})
    d["nohide_own"] = sorted(B.nh_src_drawers(getattr(c, "src", None)))     # (148.53.2: drawers, wx, wy, part)
    d["unocc_own"] = sorted(B.unocc_key(*u[:4]) for u in getattr(getattr(c, "src", None), "unocc", None) or ())
    with open(os.path.join(out, "occ.json"), "w") as f:
        json.dump(d, f, separators=(",", ":"))
    return [warning(w) for w in getattr(c, "warnings", None) or []], refused


_CHECK_STATE = {k: getattr(B, k) for k in ("BLK_MAX", "RAIL_PX", "ART_DEPTH", "GAP_DETECT", "PIC_NOPLAN")}
# (SPEC.md 148.58.91: the module as the CHECK job runs it - taken at import, before a job sets any of them)
_CHECK_STATE["PIC_NOPLAN"] = True   # (SPEC.md 148.58.92: the check's compile DEFERS the route search - ROUTE)


def _blk_refusal(e):
    """a refusal the block limit made - which a lifted limit (the picture's) gets past"""
    return "a map word's 12-bit index" in str(e) or "ROWNIBS map word's 12-bit" in str(e)


def check_compile(text, name):
    """SPEC.md 148.58.91: the occluders' compile IS the full check's - the same compile, keyed alike in the compile
    cache, so the picture's --occ, the OCC job, the check and Test Roll's full compile (148.58.86) make it once
    between them and a restarted builder finds it.  The check's module state (the block limit as the part has it,
    no rail or depth buffers, no gap candidates, NO TRAP off) for the call: the block limit is only a REFUSAL
    (ROWNIBS's index, 148.56) and no shadow retry runs without --shadow, so where the check's compile gets past it
    the lifted one is the same compile; the rail and depth buffers only keep what the picture shows, and NO TRAP is
    a verdict on the part laid (148.58.64) whose warnings the overlay never showed.  A refusal at the block limit,
    or a --shadow run, cuts with the limit lifted as before (picture's state, NO TRAP off)"""
    held = {k: getattr(B, k) for k in _CHECK_STATE}
    trap, B.TRAP_CHECK = B.TRAP_CHECK, False
    B.BUSY_SAY = lambda: emit(stage="occluders", what="waiting for the full check's compile of this text, which "
                              "is making the same cut")
    B.CUT_SAY = lambda w: emit(stage="occluders", what="cutting the occluders: " + w)
    try:
        if not B.SHADOW:
            for k, v in _CHECK_STATE.items():
                setattr(B, k, v)
            try:
                return B.compile_course(text, name, occluders=True, strict=B.KIT_LAX)
            except B.CourseError as e:
                if not _blk_refusal(e):
                    raise
            finally:
                for k, v in held.items():
                    setattr(B, k, v)
        B.BLK_MAX = 1 << 30
        B.PIC_NOPLAN = True                     # (SPEC.md 148.58.92: no occluder waits on the route)
        return B.compile_course(text, name, occluders=True, strict=B.KIT_LAX)
    finally:
        B.TRAP_CHECK = trap
        B.BUSY_SAY = B.CUT_SAY = None
        for k, v in held.items():
            setattr(B, k, v)


def occ_job(path, out, name=None, pic_y0=None):
    """OCC (SPEC.md 148.58.85): the --occ half of PICTURE alone - OUTDIR/occ.json for the picture of Y0 PIC_Y0, with
    the picture's block limit lifted as there; its `done` line carries meta's `occ` (`occ`)"""
    B.BLK_MAX = 1 << 30                         # (as the picture's: never a part that ships, 148.58.8)
    emit(stage="occluders", what="cutting the occluders (the full rules: a while on a big course)")
    os.makedirs(out, exist_ok=True)
    t1 = time.time()
    _ws, err = occluders(path, out, name, pic_y0=pic_y0)
    occm = {"error": err, "secs": round(time.time() - t1, 2),
            "partial": bool(err) and os.path.exists(os.path.join(out, "occ.json")), "warnings": [],
            "cached": B._CACHE.get("hits", 0) > 0}      # (SPEC.md 148.58.91)
    emit(stage="done", ok=True, out=out, occ=occm, secs=occm["secs"])
    return 0


def shift_occ(d, dy):
    """occ_data's rows moved DY lines up (SPEC.md 148.58.52.4): the occluder compile's lines into the picture's.
    A run above the picture's first line is dropped (none is there: those lines are the alignment's blank ones)"""
    for k in ("records", "shipped"):
        for o in d.get(k) or ():
            o["runs"] = [[y - dy, a, b] for y, a, b in o["runs"] if y - dy >= 0]


def kit_bytes(tag, idx, n, nkit, ref):
    """SPEC.md 148.58.52.2: one class's account - IDX the kit indices the course's section names (c.kit_use's), N
    its pieces in all, NKIT the kit's; REF whether the section is stored KITREF (148.37.4: only when the named
    pieces outweigh the bitmap; a PLAIN section carries them itself, so the kit saves it nothing)"""
    sz = B.KIT_SIZE[tag]
    bm = B.kit_bmlen(nkit) if ref else 0
    return {"kit": len(idx), "all": n, "ref": bool(ref), "named": sz * len(idx) if ref else 0,
            "own": sz * (n - len(idx)) if ref else sz * n, "bitmap": bm,
            "saved": sz * len(idx) - bm if ref else 0}


def kit_overlay(c, text, name):
    """SPEC.md 148.58.52.2: the Kit overlay's data for the picture compile C (of TEXT, named NAME): a play course
    is compiled again at the kit's alignment when the picture's is not it (occluders off, as the picture: its
    blocks and map are the shipped ones), and kit_data read off that; anything else is no play course"""
    if getattr(c, "kit_use", None) is None:
        return {"play": False, "why": "the pathway and the title name no kit piece (SPEC.md 148.37.3): only a play "
                                      "course does"}
    k = (B.KIT_Y0 - c.y0) % 8
    ca = c if k == 0 else B.compile_course(text, name, occluders=False, _hack={"y0add": k})
    return kit_data(ca, ca.y0 - c.y0)


def kit_data(c, dy=0):
    """SPEC.md 148.58.52.2: what of the course C (compiled at the kit's alignment) is THE KIT's - the block map
    (row-major, `cols` x `brows`: block index j is kit piece use["B"][j] when j < len(use["B"]), else the course's
    own, 148.37.3), the FIELD cells with their table's kit piece (-1: own), the blocks only the lanes' poses use,
    and each class's account (kit_bytes).  DY: the lines the picture's are above this compile's"""
    kit = B.kit_load()
    use = c.kit_use
    mk = c.model.get("kit") or {}
    nb, nf = len(use["B"]), len(use["F"])
    mp = list(c.map)
    inmap = set(mp)
    pose = [j for j in range(len(c.blocks)) if j not in inmap]
    fcells = []
    for cell, t in sorted(c.tiles.items()):
        if isinstance(t, B.FieldTile) and t.shape is not None:
            fcells.append([cell[0], cell[1], t.shape, use["F"][t.shape] if t.shape < nf else -1])
    return {"play": True, "dy": dy, "name": c.name, "cols": c.cols, "brows": c.brows, "map": mp,
            "use": {"B": list(use["B"]), "F": list(use["F"])}, "nkit": {t: len(kit[t]) for t in B.KIT_TAGS},
            "classes": {"B": kit_bytes("B", use["B"], len(c.blocks), len(kit["B"]), mk.get("B") is not None),
                        "F": kit_bytes("F", use["F"], len(c.ftabs), len(kit["F"]), mk.get("F") is not None)},
            "pose": {"n": len(pose), "kit": sum(1 for j in pose if j < nb)}, "fcells": fcells}


def kit_masks(c, d):
    """SPEC.md 148.58.52.2: the K class off the occluder compile C - each of occ_data's SHIPPED rows given `kmask`,
    its mask's kit piece (-1: the course's own; None: a record that lays nothing), and the class's account; None
    for no play course (or a refused compile cut before the kit was ordered)"""
    use = getattr(c, "kit_use", None)
    masks = getattr(c, "masks", None)
    if use is None or masks is None:
        return None
    nk = len(use["K"])
    mi = {m: i for i, m in enumerate(masks)}
    for o, r in zip(d["shipped"], c.records):
        i = None if r.get("kmask") == B.ALLKEEP else mi.get(r.get("cmask"))
        o["kmask"] = None if i is None else (use["K"][i] if i < nk else -1)
    mk = (getattr(c, "model", None) or {}).get("kit") or {}
    return dict(kit_bytes("K", use["K"], len(masks), len(B.kit_load()["K"]), mk.get("K") is not None),
                use=list(use["K"]))


def _open_course(text, name, full):
    """the open course for the Kit tab, the block limit lifted as the picture job lifts it (so its compiles are the
    picture's, from the cache): compiled WITH its occluders when FULL (K counted), else as the Kit overlay compiles
    it - occluders off, at the kit's alignment (B and F alone, seconds)"""
    held = B.BLK_MAX
    B.BLK_MAX = 1 << 30
    try:
        if full:
            return B.compile_course(text, name)
        c = B.compile_course(text, name, occluders=False)
        k = (B.KIT_Y0 - c.y0) % 8
        if c.kit_use is not None and k:
            c = B.compile_course(text, name, occluders=False, _hack={"y0add": k})
        return c
    finally:
        B.BLK_MAX = held


def _kit_course(arg):
    """the Kit tab's one course (SPEC.md 148.58.52.3): ARG a pool course's path, compiled WITH the kit as it ships
    (the occluders cut: K is theirs), or (text, name, full) for the open one (_open_course) -> {name, use, own:
    {tag: [hex]}, places, palette}, or None for no play course; an open course compiled without its occluders has
    `use` and `places` K None.  Small, so a forked child hands it back cheaply"""
    if isinstance(arg, str):
        held = B.TRAP_CHECK
        B.TRAP_CHECK = False                    # (the softlock search changes no piece: not run, 148.58.24)
        try:
            c = B.compile_course(arg)
        finally:
            B.TRAP_CHECK = held
    else:                                       # (as the picture job compiles it, so its compiles are cache hits)
        c = _open_course(*arg)
    if c.kit_use is None:
        return None
    pcs = B._kit_pieces(c)
    use = c.kit_use
    own = {t: [q.hex() for q in pcs[t][len(use[t]):]] for t in B.KIT_TAGS}
    cut = isinstance(arg, str) or arg[2]
    places = {t: {} for t in B.KIT_TAGS}
    nb, nk, nf = len(use["B"]), len(use["K"]), len(use["F"])
    for j in c.map:
        if j < nb:
            places["B"][use["B"][j]] = places["B"].get(use["B"][j], 0) + 1
    mi = {m: i for i, m in enumerate(c.masks)}
    for r in c.records:
        i = mi.get(r.get("cmask"))
        if i is not None and i < nk and r.get("kmask") != B.ALLKEEP:
            places["K"][use["K"][i]] = places["K"].get(use["K"][i], 0) + 1
    for t in c.tiles.values():
        if isinstance(t, B.FieldTile) and t.shape is not None and t.shape < nf:
            places["F"][use["F"][t.shape]] = places["F"].get(use["F"][t.shape], 0) + 1
    return {"name": c.name, "use": {t: list(use[t]) if cut or t != "K" else None for t in B.KIT_TAGS}, "own": own,
            "palette": palette(c.src),
            "places": {t: {str(k): n for k, n in v.items()} if cut or t != "K" else None for t, v in places.items()}}


def kit_cut_date():
    """when the kit's source was last committed (`git log`: date and commit), or None (no git, as in the bundle) -
    the source itself records no date (SPEC.md 148.37.2)"""
    import subprocess
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cs %h", "--", B.KIT_FILE], cwd=B.ROOT,
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return (r.stdout.strip() or None) if r.returncode == 0 else None


class _NoSrc(object):
    palette = None


def kit_lib(course=None, jobs=None):
    """SPEC.md 148.58.52.3: the Kit tab's data - every piece of the kit by class, which pool courses use each (each
    compiled with the kit, through the compile cache, in parallel), the open COURSE's use ((text, name, full) or
    None: _open_course),
    the totals and the staleness: pieces no pool course names, and pieces the kit lacks that its own rule would take
    (a block or mask KIT_MIN or more pool courses hold as their own; any FIELD table one holds)"""
    kit = B.kit_load()
    paths = B.kit_pool_paths()
    args = list(paths) + ([course] if course else [])
    got = B.par_map(_kit_course, args, jobs)
    pool, errs = [], []
    for p, (v, e) in zip(paths, got[:len(paths)]):
        if e is not None:
            errs.append([os.path.basename(p), str(e)])
        elif v is not None:
            pool.append(v)
    mine = None
    if course:
        v, e = got[-1]
        mine = v if e is None else {"error": str(e)}
    uses = {t: [[] for _ in kit[t]] for t in B.KIT_TAGS}
    for k, v in enumerate(pool):
        for t in B.KIT_TAGS:
            for i in v["use"][t]:
                uses[t][i].append(k)
    missing = {}
    for t in B.KIT_TAGS:
        held = {}
        for k, v in enumerate(pool):
            for q in set(v["own"][t]):
                held.setdefault(q, []).append(k)
        missing[t] = [[q, ks] for q, ks in held.items() if t == "F" or len(ks) >= B.KIT_MIN]
    part = B.kit_part(kit)
    return {"pieces": {t: [q.hex() for q in kit[t]] for t in B.KIT_TAGS}, "size": B.KIT_SIZE, "min": B.KIT_MIN,
            "pool": [v["name"] for v in pool], "pool_err": errs, "uses": uses, "course": mine,
            "unused": {t: [i for i, u in enumerate(uses[t]) if not u] for t in B.KIT_TAGS}, "missing": missing,
            "totals": {"part": len(part), "file": len(B.kit_file(kit)),
                       "lzb": B.packed_len(B.kit_stored(kit), "lzb"),     # (the STORED form's, SPEC.md 148.37.14)
                       "bytes": {t: B.KIT_SIZE[t] * len(kit[t]) for t in B.KIT_TAGS}},
            "cut": kit_cut_date(), "source": os.path.relpath(B.KIT_FILE, B.ROOT),
            "palette": (mine or {}).get("palette") or palette(_NoSrc())}


def kit_job(out, path=None, name=None, full=False):
    """the KIT job (SPEC.md 148.58.52.3): kit_lib written to OUTDIR/kitlib.json; FULL (--masks): the open course
    compiled with its occluders, so its masks are counted too"""
    t0 = time.time()
    course = None
    if path:
        with open(path, "r", encoding="ascii", newline="") as f:
            text = f.read()
        if not M.is_map(text):
            course = (text, name or path, full)
    emit(stage="compile", what="compiling the %d pool courses%s with the kit (cached after the first time)" % (
        len(B.KIT_POOL), " and this one" if course else ""))
    d = kit_lib(course)
    d["secs"] = round(time.time() - t0, 2)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "kitlib.json"), "w") as f:
        json.dump(d, f, separators=(",", ":"))
    emit(stage="done", ok=True, out=out, secs=d["secs"])
    return 0


class _Partial(object):
    """the course as far as a refused compile cut it (partial_course)"""


def partial_course(e):
    """SPEC.md 148.58.46: a compile refused AFTER its occluder cut (a bound: the 256 masks, a band's 256, a block
    row's records, the occluder pass, the part's size) -> the course as cut, read off the refused compile's own frame
    (bbcourse._compile_course's locals: the rule's records and the part's, the flags, the picture's buffers), so the
    overlay can show what to `noocclude` to come under the bound; None for a refusal before the cut.  The compiler
    is untouched: nothing it writes can differ"""
    tb, frame = e.__traceback__, None
    while tb is not None:
        f = tb.tb_frame
        if f.f_code is B._compile_course.__code__ and "rule" in f.f_locals and "records" in f.f_locals:
            frame = f.f_locals                  # (the innermost: a re-cut's, 148.49.5, after the first's)
        tb = tb.tb_next
    if frame is None:
        return None
    g = frame.get
    c = _Partial()
    c.tiles, c.ops, c.x0, c.y0, c.width, c.lines = g("tiles"), g("ops"), g("x0"), g("y0"), g("width"), g("lines")
    cv = g("cv")
    c.sbuf, c.tbuf = cv.sbuf, cv.tbuf
    c.reach, c.cells, c.redges, c.props, c.src = g("reach"), g("cells"), dict(g("redges") or {}), g("props"), g("src")
    c.rule_raw, c.rule_records, c.rule_occpix, c.rule_by_block = g("rule")
    c.records, c.by_block = g("records"), g("by_block")
    c.av, c.av_rcs = bool(g("av_on")), g("av_rcs")
    c.noocc = g("noocc") or frozenset()
    nh = g("nohide") or {}                      # (SPEC.md 148.53.2: {256 wx + wy: the parts' mask} there)
    c.nohide, c.nohide_px = B.nh_drawers(nh) if isinstance(nh, dict) else frozenset(nh), g("nhpx") or frozenset()
    c.cutdyn = g("dyn") if g("cutocc") else None
    c.warnings = []
    return c


def lower_priority():
    """SPEC.md 148.58.92: the ROUTE job yields to the window and to the other jobs - nice 10 (POSIX), below normal
    (Windows: its children, the route search's workers, inherit it)"""
    try:
        if sys.platform == "win32":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)     # BELOW_NORMAL_PRIORITY_CLASS
        else:
            os.nice(10)
    except Exception:                           # (not allowed: it runs as it is)
        pass


def check(path, strict, name=None, trap=False, route=False):
    """CHECK (SPEC.md 148.58.8), the route search DEFERRED (148.58.92): the `done` line's "route" is "pending" when
    the course's route is still to be searched (its limit, medals, route warnings and the noocclude lint's route
    cells come with the ROUTE job), "done" when it is in (searched, or the arrows alone finish).  ROUTE: the ROUTE
    job - the search made here, at a lower priority"""
    t0 = time.time()
    with open(path, "r", encoding="ascii", newline="") as f:
        text = f.read()
    path = name or path
    if M.is_map(text):                          # the pathway: its own compile and the map's PROOFS (148.58.20)
        emit(stage="compile", what="the map and every pad's course (its exits)")
        warns = []
        try:
            pr = M.proofs(text, path, warn=warns, log=lambda nm: emit(stage="compile", what="the map: %s's exits" % nm))
        except B.CourseError as e:
            emit(stage="done", ok=False, error=str(e), secs=round(time.time() - t0, 1), **refusal(e))
            return 1
        emit(stage="done", ok=True, warnings=[warning(w) for w in warns], proofs=str(pr)[:400], secs=round(time.time() - t0, 1))
        return 0
    B.TRAP_CHECK = trap                         # SPEC.md 148.58.24: NO TRAP only when asked
    held, B.PIC_NOPLAN = B.PIC_NOPLAN, True     # SPEC.md 148.58.92: the route search deferred (ROUTE finishes it)
    try:
        return _check(text, path, strict, trap, t0, route)
    finally:
        B.PIC_NOPLAN = held


def _check(text, path, strict, trap, t0, route):
    emit(stage="compile", what="the full check (occluders, reach%s)" % (", softlocks" if trap else ""))
    B.BUSY_SAY = lambda: emit(stage="compile", what="the full check: waiting for the occluders' cut of this text, "
                              "which is making the same compile (SPEC.md 148.58.91)")
    B.CUT_SAY = lambda w: emit(stage="compile", what="the full check: " + w)
    try:
        c = B.compile_course(text, path, strict=strict)
        if B.route_pending(c) and (route or B.route_seeded(c)):     # (seeded: the route is known, no search)
            emit(stage="route", what="the autopilot's route (for the limit, the medals and the route's warnings)")
            t1 = time.time()
            B.finish_route(c, strict)
            emit(stage="log", what="the route in %.1f s" % (time.time() - t1))
    except B.CourseError as e:
        emit(stage="done", ok=False, error=str(e), secs=round(time.time() - t0, 1), route="done", **refusal(e))
        return 1
    pending = B.route_pending(c)
    if not c.test and c.src.title_ln is None:   # SPEC.md 148.58.23: what the GAME BUILD asks of every course (its
        emit(stage="compile", what="the game's rules: the finish clock, music, target")   # finishes' clocks, its
        try:                                    # song, its target), checked here too, so "Put in the game" never
            B.course_song(c)                    # refuses a course the full check passed
            B.check_budget(c)
            B.finish_reach_rule(c)
            B.finish_clock_rule(c)
        except B.CourseError as e:
            emit(stage="done", ok=False, error=str(e), secs=round(time.time() - t0, 1),
                 route="pending" if pending else "done", **refusal(e))
            return 1
    warns = [warning(w) for w in c.warnings]
    if c.src.ways and not pending:              # SPEC.md 148.58.49: the route's warnings, the builder's own (never
        emit(stage="compile", what="the route's ways")    # the compiler's: no refusal, under --strict either)
        warns += [warning(w) for w in B.route_lint(c)]
    emit(stage="compile", what="the course's stats (its song, packed as the game packs it)")
    st = course_stats(c)                        # SPEC.md 148.58.51: last - it re-encodes c with its song
    emit(stage="done", ok=True, warnings=warns, stats=st, secs=round(time.time() - t0, 1),
         cached=B._CACHE.get("hits", 0) > 0,     # (SPEC.md 148.58.91: its compile came from the cache)
         route="pending" if pending else "done")     # (SPEC.md 148.58.92)
    return 0


NEAR = 0.9                      # SPEC.md 148.58.51: a figure at 90% of its bound or more is shown as near it


def _row(key, label, text, n=None, bound=None):
    """a stats row: N against BOUND (None: no bound) and TEXT, the words the window shows.  Its "state": "over"
    past the bound (only the size budget can be: it is reported, never refused), "near" at NEAR of it or more,
    else "ok" (and "near" True for either of the first two)"""
    st = "ok" if not bound or n is None else "over" if n > bound else "near" if n >= NEAR * bound else "ok"
    return {"key": key, "label": label, "text": text, "n": n, "max": bound, "state": st, "near": st != "ok"}


def _fmt(n):
    return format(n, ",")


def course_stats(c):
    """SPEC.md 148.58.51: course C's STATS, read off the compile the full check made (no second compile) ->
    {"rows": [row], "above": [{"key", "name", "spec", "detail"}], "summary": one line}.  The song is attached
    first (bbcourse.attach_song, as the game build does: its section S is in the part), so the part sizes and the
    bytes on the floppy are the shipped ones; the floppy's are os88pkg's - the part LZB-packed (BZPARTZF) with the
    near-call filter tried, bbcourse.packed_len"""
    rows, above = [], []
    song = None
    if c.src.music is not None:
        try:
            songs = B._music()[1]
            if songs:
                B.attach_song(c, songs[B.course_song(c)])
                song = True
        except B.CourseError as e:
            song = str(e)
    # THE PICTURE
    rows.append(_row("width", "Picture", "%s x %s px, %d x %d cells (COLS x BROWS)" % (
        _fmt(c.width), _fmt(c.lines), c.cols, c.brows), c.width, 8 * B.COLS_MAX))
    rows.append(_row("brows", "Block rows", "%d of %d" % (c.brows, B.BROWS_MAX), c.brows, B.BROWS_MAX))
    if c.cols > 128:
        above.append({"key": "wide", "name": "Wider than 1,024 px", "spec": "148.10.4.2",
                      "detail": "%s px (COLS %d): WIDTH 160, any multiple of 8 word columns up to 1,280 px" % (
                          _fmt(c.width), c.cols)})
    # BLOCKS
    nb = len(c.blocks)
    if nb > B.BLK_ROWP:
        rows.append(_row("blocks", "Blocks", "%s of %s (past 1,024: the map is form 9 ROWNIBS)" % (
            _fmt(nb), _fmt(B.BLK_MAX)), nb, B.BLK_MAX))
        above.append({"key": "rownibs", "name": "More than 1,024 blocks", "spec": "148.56",
                      "detail": "%s blocks: the map is stored as form 9 ROWNIBS (a 12-bit block index)" % _fmt(nb)})
    else:
        rows.append(_row("blocks", "Blocks", "%s of %s (form 1 ROWPLANES)" % (_fmt(nb), _fmt(B.BLK_ROWP)),
                         nb, B.BLK_ROWP))
    # OCCLUDER RECORDS AND MASKS
    ship = len(c.model["recs"])
    rows.append(_row("records", "Occluder records", "%s shipped; %s merged from %s cut by AV; the rule's %s "
                     "before AV (%s before its merge)" % (
                         _fmt(ship), _fmt(len(c.records)), _fmt(len(c.raw)), _fmt(len(c.rule_records)),
                         _fmt(len(c.rule_raw))), ship))
    prow = max(c.per_row.values()) if c.per_row else 0
    rows.append(_row("recrow", "Records a block row", "at most %d of %d" % (prow, B.REC_ROW_MAX), prow,
                     B.REC_ROW_MAX))
    rows.append(_row("pass", "Occluder pass", "at most %s of %s clocks" % (_fmt(c.wprice[0]), _fmt(B.OCC_PASS_MAX)),
                     c.wprice[0], B.OCC_PASS_MAX))
    nm = len(c.masks)
    if c.model.get("mband"):
        sl = B.band_slices(c.model)
        most = max(len(x) for x in sl) if sl else 0
        rows.append(_row("masks", "Masks", "%d in all; at most %d of 256 in a band (%d bands: %s)" % (
            nm, most, len(sl), ", ".join(str(len(x)) for x in sl)), most, 256))
        above.append({"key": "banded", "name": "masks banded", "spec": "148.52",
                      "detail": "a mask table a band of 16 block rows: %d masks in all, at most %d in a band" % (
                          nm, most)})
    else:
        rows.append(_row("masks", "Masks", "%d of 256 (%d as cut, %d merged, before the ghost dither)" % (
            nm, c.raw_masks, c.umasks), nm, 256))
    recut = getattr(c, "recut", None)
    if recut:
        above.append({"key": "recut", "name": "Real-pose re-cut", "spec": "148.49.5",
                      "detail": "over 256 masks at 4 ground units: cut again %s" % (
                          "at whole cells" if recut == "cell" else "in %d gu squares" % recut)})
    if getattr(c, "noshadow", False):
        above.append({"key": "noshadow", "name": "Shadows dropped", "spec": "148.47.5",
                      "detail": "over %s blocks with cast shadows: compiled again without them" % _fmt(B.BLK_MAX)})
    # THE PARTS
    sheets = B.sheets_of(c.cga)
    if sheets:
        for i, q in enumerate(sheets):
            rows.append(_row("sheet%d" % i, "Sheet %d" % i, "%s of %s bytes in RAM" % (
                _fmt(len(q)), _fmt(B.PARTMAX)), len(q), B.PARTMAX))
        above.append({"key": "sheets", "name": "Sheets", "spec": "148.30.12",
                      "detail": "the picture part cut into %d sheets of %d block rows (from rows %s), and a world "
                                "part" % (c.plan["k"], c.plan["n"], ", ".join(str(x["m0"]) for x in c.plan["sheets"]))})
    else:
        rows.append(_row("picture", "Picture part" if c.split else "The part", "%s of %s bytes in RAM" % (
            _fmt(len(c.cga)), _fmt(B.PARTMAX)), len(c.cga), B.PARTMAX))
    if c.split:
        rows.append(_row("world", "World part", "%s of %s bytes in RAM" % (_fmt(len(c.wcga)), _fmt(B.PARTMAX)),
                         len(c.wcga), B.PARTMAX))
        if not sheets:
            one = B.one_part_len(c.model, 4)
            above.append({"key": "two", "name": "Two parts", "spec": "148.30",
                          "detail": "a picture part and a world part, each its own segment (as one part it would be "
                                    "%s bytes, over %s)" % (_fmt(one), _fmt(B.PARTMAX))})
    stored = bytes(c.bstored or c.stored)
    lzb = B.packed_len(stored, "lzb")
    rows.append(_row("disk", "On the floppy", "%s bytes LZB (stored %s, %s in RAM)%s" % (
        _fmt(lzb), _fmt(len(stored)), _fmt(len(c.cga) * len(sheets or [0]) + len(c.wcga or b"")),
        "" if song is True else ", without its song (%s)" % (song if song else "no `music`")), lzb))
    if c.target:
        lz4 = B.check_budget(c)                 # (the game build's figure, after its song as there)
        cap = B.course_cap(c)
        rows.append(_row("budget", "Size budget", "LZ4 %s of %s for a %d s target (1.5x: %s; reported, never "
                         "refused)" % (_fmt(lz4), _fmt(B.budget(c.target)), c.target, _fmt(cap)), lz4,
                         B.budget(c.target)))
    # SHARED LANES (SPEC.md 148.58.69): what the group lanes cost against their props' own lanes apart
    sh = getattr(c, "shared", None)
    rows.append(_row("shared", "Shared lanes", B.shared_line(sh)[len("shared lanes: "):] if sh else
                     "none (no two props' lanes share a block)", sh["extra"] if sh else 0))
    # TIME
    if B.route_pending(c):                      # SPEC.md 148.58.92: the route's figures come with the ROUTE job
        t = "route: computing..."
        if c.limit:
            t += ", limit %d s (the course's)" % c.limit
        if c.medals and c.medals != (0, 0):
            t += ", gold %d s, silver %d s" % c.medals
        rows.append(_row("time", "Time", "target %d s, %s" % (c.target, t) if c.target else t))
    elif c.limit:
        t = "limit %d s" % c.limit
        if c.lroute:
            t = "route %.1f s, %s" % (c.lroute / float(B.SEC_STEPS), t)
        if c.target:
            t = "target %d s, %s" % (c.target, t)
        if c.medals and c.medals != (0, 0):
            t += ", gold %d s, silver %d s" % c.medals
        rows.append(_row("time", "Time", t))
    elif c.target:
        rows.append(_row("time", "Time", "target %d s" % c.target))
    near = [r["label"] for r in rows if r["near"]]
    summary = "%s records, %d masks, %s blocks; %s bytes in RAM, %s on the floppy%s%s%s" % (
        _fmt(ship), nm, _fmt(nb), _fmt(len(c.cga) * len(sheets or [0]) + len(c.wcga or b"")), _fmt(lzb),
        "; shared lanes %+d bytes" % sh["extra"] if sh else "",
        "; past: " + ", ".join(a["name"] for a in above) if above else "",
        "; near or over a bound: " + ", ".join(near) if near else "")
    return {"rows": rows, "above": above, "summary": summary}


SIDES = {(1, 0): "+x", (-1, 0): "-x", (0, 1): "+y", (0, -1): "-y"}


def _sg(v):
    return (v > 0) - (v < 0)


def shape_of(toks):
    """a shape statement's numbers: chute -> {"kind", "width", "ways": [(x, y, z or None)]}, pit -> {"kind",
    "at", "z", "radius", "depth", "hole"}, hump -> {"kind", "at", "z", "along", "n"}; None for anything else"""
    t, k = toks, toks[0] if toks else None
    try:
        if k == "chute":
            ways, i = [], 1
            while i < len(t):
                if t[i] == "way":
                    z = float(t[i + 3]) if i + 3 < len(t) and _num(t[i + 3]) else None
                    ways.append((int(t[i + 1]), int(t[i + 2]), z))
                    i += 4 if z is not None else 3
                else:
                    i += 1
            return {"kind": k, "width": int(t[1]), "ways": ways}
        if k in ("pit", "hump") and t[1:2] == ["rect"]:   # SPEC.md 148.58.76: an AREA pit or hump, as the old
            x0, y0, x1, y1 = (int(v) for v in t[2:6])    # form's numbers the rides below read
            w, h = x1 - x0, y1 - y0
            if k == "pit":
                kw = {t[i]: t[i + 1] for i in range(7, len(t) - 1)}
                r = min(w, h) // 2
                return {"kind": k, "at": (x0 + r, y0 + h // 2), "z": float(t[6]), "radius": r,
                        "depth": int(kw.get("depth", 8)), "hole": 0 if kw.get("hole") == "none" else
                        int(kw.get("hole", 1))}
            along = "x" if w >= h else "y"
            return {"kind": k, "at": (x0 + w // 2, y1 - 1) if along == "x" else (x1 - 1, y0 + h // 2),
                    "z": float(t[6]), "along": along, "n": max(w, h) - 2}
        if k == "pit":
            kw ={t[i]: t[i + 1] for i in range(4, len(t) - 1)}
            return {"kind": k, "at": (int(t[1]), int(t[2])), "z": float(t[3]), "radius": int(kw.get("radius", 2)),
                    "depth": int(kw.get("depth", 8)), "hole": int(kw.get("hole", 1))}
        if k == "hump":
            along, n = "x", 1
            if "along" in t:
                i = t.index("along")
                along, n = t[i + 1], int(t[i + 2])
            return {"kind": k, "at": (int(t[1]), int(t[2])), "z": float(t[3]) if len(t) > 3 and _num(t[3]) else 0,
                    "along": along, "n": n}
    except (ValueError, IndexError):
        return None
    return None


def _num(t):
    try:
        float(t)
        return True
    except ValueError:
        return False


def chute_route(ways):
    """the cells the autopilot steers through, a quarter and three quarters along each leg and the last way
    (never ON a corner: the tool lays it radial, and the autopilot cuts it as a player does)"""
    pts = []
    for (ax, ay, _), (bx, by, _) in zip(ways, ways[1:]):
        for f in (0.25, 0.75):
            q = (int(round(ax + (bx - ax) * f)), int(round(ay + (by - ay) * f)))
            if not pts or pts[-1] != q:
                pts.append(q)
    pts.append(tuple(ways[-1][:2]))
    return pts


def _roll(c, mat, at, v, route=None, secs=20.0, done=None):
    """one run: poke at AT with ground velocity V, steered by the autopilot along ROUTE (or no keys); ->
    (what happened, seconds, the cell it ended on, the top speed in tiles a second)"""
    p = B.Physics(c, play=True, mat=mat).poke(at[0], at[1], v[0], v[1])
    if route:
        p.route = [B._way_point(c, t) for t in route]
        p.wp = 0
    top, still = 0, 0
    for k in range(int(secs * B.STEP_HZ)):
        p.step(p.auto() if route else 0)
        cell = (p.gx >> 12, p.gy >> 12)
        sp = max(abs(p.gvx), abs(p.gvy))
        top = max(top, sp)
        if p.nfall:
            return "fell", k / B.STEP_HZ, cell, top
        if done and done(cell):
            return "through", k / B.STEP_HZ, cell, top
        still = still + 1 if sp < 8 and not p.air else 0
        if still > B.STEP_HZ:
            return "stopped", k / B.STEP_HZ, cell, top
    return "still rolling", secs, cell, top


def rides(c, toks):
    """SPEC.md 148.58.19: each ball over one shape, in words -> [{"ball", "test", "result", "words"}]"""
    sh = shape_of(toks)
    if not sh:
        return []
    tps = lambda v: v * B.STEP_HZ / 4096.0     # noqa: E731  (gu a step -> tiles a second)
    out = []
    for mat in (B.MAT_RUBBER, B.MAT_STEEL, B.MAT_GLASS):
        nm = B.MAT_NAMES[mat]
        if sh["kind"] == "chute":
            ws = sh["ways"]
            d = (_sg(ws[1][0] - ws[0][0]), _sg(ws[1][1] - ws[0][1]))
            end = ws[-1][:2]
            near = lambda cl: abs(cl[0] - end[0]) <= 1 and abs(cl[1] - end[1]) <= 1   # noqa: E731
            for test, v, route in (("steered along it", (B.VMAXG * d[0] // 2, B.VMAXG * d[1] // 2),
                                    chute_route(ws)),
                                   ("let go at the top", (B.VMAXG * d[0] // 2, B.VMAXG * d[1] // 2), None)):
                r, t, cl, top = _roll(c, mat, ws[0][:2], v, route, done=near)
                words = {"through": "reaches the far end in %.1f s" % t,
                         "fell": "falls off at %d, %d after %.1f s" % (cl[0], cl[1], t),
                         "stopped": "comes to rest at %d, %d after %.1f s" % (cl[0], cl[1], t),
                         "still rolling": "is still rolling after %.0f s (at %d, %d)" % (t, cl[0], cl[1])}[r]
                out.append({"ball": nm, "test": test, "result": r,
                            "words": "%s: %s, top speed %.1f tiles/s" % (test, words, tps(top))})
        elif sh["kind"] == "pit":
            x, y = sh["at"]
            rr = sh["radius"]
            for test, frac in (("round the lip at half speed", 2), ("round the lip at full speed", 1)):
                r, t, cl, top = _roll(c, mat, (x - rr, y), (0, B.VMAXG // frac), None, secs=10.0)
                words = {"fell": "drops into the hole after %.1f s" % t,
                         "stopped": "settles at %d, %d after %.1f s" % (cl[0], cl[1], t),
                         "still rolling": "is still circling after %.0f s" % t, "through": ""}[r]
                out.append({"ball": nm, "test": test, "result": r, "words": "%s: %s" % (test, words)})
        else:                                   # a hump: rolled across its axis at three speeds
            x, y = sh["at"]
            ax = (0, 1) if sh["along"] == "x" else (1, 0)      # (across the ridge)
            at = (x - 2 * ax[0], y - 2 * ax[1])
            over = lambda cl: (cl[0] - x) * ax[0] + (cl[1] - y) * ax[1] >= 1   # noqa: E731  (past its cells)
            for test, frac in (("rolled at it slowly", 4), ("at half speed", 2), ("at full speed", 1)):
                r, t, cl, top = _roll(c, mat, at, (B.VMAXG * ax[0] // frac, B.VMAXG * ax[1] // frac), None,
                                      secs=6.0, done=over)
                words = {"through": "gets over (%.1f s)" % t, "fell": "falls off at %d, %d" % cl,
                         "stopped": "stops at %d, %d" % cl, "still rolling": "rolls on"}[r]
                out.append({"ball": nm, "test": test, "result": r, "words": "%s: %s" % (test, words)})
    return out


def ride(path, line, name=None):
    t0 = time.time()
    with open(path, "r", encoding="ascii", newline="") as f:
        text = f.read()
    path = name or path
    lines = text.split("\n")
    toks = lines[line - 1].split("#")[0].split() if 0 < line <= len(lines) else []
    emit(stage="compile", what="laying the course to roll on")
    held = B.BLK_MAX
    B.BLK_MAX = 1 << 30
    try:
        c = B.compile_course(text, path, occluders=False)
    except B.CourseError as e:
        emit(stage="done", ok=False, error=str(e), secs=round(time.time() - t0, 2))
        return 1
    finally:
        B.BLK_MAX = held
    emit(stage="roll", what="rolling each ball")
    emit(stage="done", ok=True, line=line, rides=rides(c, toks), secs=round(time.time() - t0, 2))
    return 0


def main(argv):
    name = None
    if "--name" in argv:                        # the course's own path, for the messages (the text is a copy)
        i = argv.index("--name")
        name = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) >= 3 and argv[0] == "picture":
        return picture(argv[1], argv[2], name, "--gaps" in argv[3:], "--occ" in argv[3:], "--kit" in argv[3:])
    if len(argv) >= 4 and argv[0] == "occ":
        return occ_job(argv[1], argv[2], name, int(argv[3]))
    if len(argv) >= 2 and argv[0] == "kit":
        rest = [a for a in argv[2:] if a != "--masks"]
        return kit_job(argv[1], rest[0] if rest else None, name, "--masks" in argv[2:])
    if len(argv) >= 3 and argv[0] == "ride":
        return ride(argv[1], int(argv[2]), name)
    if len(argv) >= 2 and argv[0] in ("check", "route"):
        if argv[0] == "route":
            lower_priority()
        return check(argv[1], "--strict" in argv[2:], name, "--trap" in argv[2:], argv[0] == "route")
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:                      # a crash is a result too: the window shows it
        emit(stage="done", ok=False, error="%s: %s" % (type(e).__name__, e))
        sys.exit(1)
