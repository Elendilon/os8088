"""GLACIER REGATTA's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: on `palette 1 ground 1` the tool's BLK (0) is the lake's dark BLUE on the CGA (every edge and the
digits' default ink), 1 cyan, 2 magenta, 3 white; on the Hercules 0 is black, 1 and 2 one grey checker, 3 white.

The four clocks, in the course file's order: the JETTY (6, 10, the start), the LAKE's shore (21, 28, the
slalom), the BEACH (52, 32, the floes' foot) and the LIGHTHOUSE's lamp (35, 9, the tower's top, the finish).

  sail   an ICE YACHT: a runner plank with its blades on the tile, a mast, and a white mainsail whose belly
         carries the digits (no window: the sail is the field).  The WIND fills it down the course:
           sail0 (jetty)   SLACK: moored, the sail hangs straight, the masthead pennant limp
           sail1 (lake)    DRAWING: the leech bellies, the pennant half out
           sail2 (beach)   FULL: a deep belly, the pennant streaming
           sail3 (lamp)    the yacht as the lighthouse's WEATHER VANE: full, wind marks past the leech
  light  a HARBOUR LANTERN on a post: a chimney cap and a bail, a glass globe that carries the digits, guard
         wires over it.  The LIGHT comes on as the lighthouse nears (dusk on the fjord):
           light0 (jetty)  UNLIT: cyan glass, nothing round it
           light1 (lake)   LIT: white glass, a glint
           light2 (beach)  LIT, four short rays
           light3 (lamp)   the LIGHTHOUSE'S LAMP itself, no post: a gallery rail round its foot, long beams

Thin parts (the mast, the boom, the plank's runners, the bail, the rays and beams) are PAINT (`put(...,
"shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in every block
it crosses)."""
import math

CONCEPTS = {
    "sail": [("sail0", ""), ("sail1", ""), ("sail2", ""), ("sail3", "")],
    "light": [("light0", ""), ("light1", ""), ("light2", ""), ("light3", "")],
    "regatta": [("sail0", ""), ("sail1", ""), ("sail2", ""), ("light3", "")],     # the pick: yachts racing to the light
}
BASE = "crystal"
SAIL_FILL = {0: 0.0, 1: 2.5, 2: 4.5, 3: 4.5}          # the leech's belly, px past the straight line
PENNANT = {0: "limp", 1: "half", 2: "out", 3: "out"}


def _sail(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy = a.cx, a.cy
    wx0, wx1, wy0, wy1 = a.win
    mx = wx0 - 3                                    # the mast's left column (2 px: dark, white)
    top = wy0 - 16                                  # the masthead
    foot = wy1 + 3                                  # the boom's line
    luff, clew = mx + 2, wx1 + 9
    if pos != 3:                                    # the YACHT's HULL on the tile (paint), forward from the mast's
        for x in range(mx - 4, mx + 13):            # foot toward the screen's lower right: a white deck, a magenta
            y = cy - 2 + (x - mx) // 2              # side, a dark keel line; only on the tile's top
            for dy, ink in ((0, WHT), (1, MAG if x < mx + 11 else BLK), (2, BLK)):
                if B._clock_ontop(a, x, y + dy):
                    a.put(x, y + dy, ink, "shadow")
    else:                                           # the VANE's spindle on the tower top
        for (x, y) in B._ellipse(mx + 1.0, cy - 2.0, 3.2, 2.2, mx - 3, mx + 5, cy - 5, cy + 1):
            a.put(x, y, BLK if y >= cy - 1 or x in (mx - 2, mx + 4) else (WHT if x < mx + 1 else MAG))
    for y in range(top - 1, cy - 2 if pos != 3 else cy - 4):         # the MAST (paint: 2 px)
        a.put(mx, y, BLK, "shadow")
        a.put(mx + 1, y, WHT, "shadow")
    for x in range(mx, clew + 2):                   # the BOOM along the sail's foot (paint)
        a.put(x, foot + 1, BLK, "shadow")
        a.put(x, foot + 2, MAG, "shadow")
    bel = SAIL_FILL[pos]

    def edge(y):                                    # the LEECH: from the head to the clew, bellied by the wind
        t = (y - top) / float(foot - top)
        return luff + (clew - luff) * t ** 0.8 + bel * math.sin(math.pi * t)
    cells = {(x, y) for y in range(top, foot + 1) for x in range(luff, int(edge(y)) + 1)}
    cells |= {(x, y) for x in range(wx0 - 1, wx1 + 2) for y in range(wy0 - 1, wy1 + 2)}

    def ink(x, y):
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return WHT                              # the field
        if bel > 0 and x >= edge(y) - 2 and (x + y) & 1:
            return CYN                              # the shade in the belly
        if pos == 0 and (y - top) % 5 == 4 and x > luff + 1:
            return CYN                              # a slack sail's folds
        if top + 5 <= y <= top + 6:
            return MAG                              # the racing band under the head
        return WHT
    a.blob(cells, ink)
    px, py = mx + 2, top - 1                        # the PENNANT at the masthead
    if PENNANT[pos] == "limp":
        for j in range(5):
            a.put(px, py + 1 + j, MAG)
            a.put(px + 1, py + 1 + j, BLK)
    else:
        L = 6 if PENNANT[pos] == "half" else 9
        for i in range(L):
            d = i // 3 if PENNANT[pos] == "half" else 0
            h = 1 if i < L - 3 else 0
            for j in range(-h - 1, h):
                a.put(px + i, py + j + d, MAG)
            a.put(px + i, py + h + d, BLK)
    if pos >= 2:                                    # the wind past the leech (paint)
        for k, (dx, dy) in enumerate(((0, -4), (3, 0), (0, 4))):
            for i in range(5 - 2 * (k == 1)):
                a.put(clew + 2 + dx + i, wy0 + dy, WHT, "shadow")
    return a.done(tops)


def _light(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy = a.cx, a.cy
    fx, fy = a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    gx0, gx1, gy0, gy1 = wx0 - 2, wx1 + 2, wy0 - 3, wy1 + 3          # the GLASS round the digits
    lit = pos > 0
    if pos != 3:
        a.shadow(4, 8, 2.4)
        a.column(fx - 2, gy1 + 4, cy - 2)           # the POST
        foot = B._ellipse(fx + 0.0, cy - 1.0, 5.0, 2.2, fx - 6, fx + 6, cy - 4, cy + 2)
        a.blob(foot, lambda x, y: WHT if x < fx - 1 else MAG)
    else:                                           # the LAMP ROOM on the tower's top: a gallery, its wall
        # (PAINT, both: no ball is ever behind the tower's top, so they need no occluder mask)
        for x in range(gx0 + 2, gx1 - 1):
            for y in range(gy1 + 4, cy - 2):
                edge = x in (gx0 + 2, gx1 - 2)
                a.put(x, y, BLK if edge else (WHT if x < gx0 + 5 else (MAG if x < gx1 - 5 or (x + y) & 1 else BLK)),
                      "shadow")
        gal = B._ellipse(fx + 0.0, cy - 3.0, 14.0, 3.6, fx - 15, fx + 15, cy - 8, cy + 1)
        for (x, y) in gal:
            edge = any((x + dx, y + dy) not in gal for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            a.put(x, y, BLK if edge else (WHT if (x - fx) % 3 == 0 else MAG), "shadow")
    base = {(x, y) for x in range(gx0 + 1, gx1) for y in range(gy1 + 1, gy1 + 4)}   # the font under the glass
    a.blob(base, B._lit3(gx0 + 1, gx1 - 1))
    glass = B._ellipse((gx0 + gx1 + 1) / 2.0, (gy0 + gy1 + 1) / 2.0, (gx1 - gx0 + 2) / 2.0, (gy1 - gy0 + 2) / 2.0,
                       gx0, gx1, gy0, gy1)
    glass |= {(x, y) for x in range(wx0 - 1, wx1 + 2) for y in range(wy0 - 1, wy1 + 2)}

    def gink(x, y):
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return WHT if lit else CYN
        if not lit:
            return CYN if (x < fx + 4) else (CYN if (x + y) & 1 else BLK)
        return WHT if x < fx + 6 else CYN
    a.blob(glass, gink)
    for gxw in (gx0 + 3, gx1 - 3):                  # the GUARD wires down the glass (outside the field)
        for y in range(gy0, gy1 + 1):
            if not (wx0 - 1 <= gxw <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1):
                a.put(gxw, y, BLK)
    cap = set()                                     # the CHIMNEY CAP: a low cone and a stack
    for k, y in enumerate(range(gy0 - 5, gy0)):
        h = 4 + 2 * k
        cap |= {(x, y) for x in range(fx - h, fx + h)}
    cap |= {(x, y) for x in range(fx - 2, fx + 2) for y in range(gy0 - 8, gy0 - 5)}
    a.blob(cap, B._lit3(fx - 12, fx + 11))
    if pos != 3:                                    # the BAIL: a wire hoop over the cap (paint)
        for (x, y) in B._ellipse(fx + 0.0, gy0 - 8.0, 7.0, 5.0, fx - 8, fx + 8, gy0 - 14, gy0 - 8):
            if not ((x + 0.5 - fx) / 6.0) ** 2 + ((y + 0.5 - gy0 + 8) / 4.0) ** 2 <= 1.0:
                a.put(x, y, BLK, "shadow")
    if lit:                                         # the glint
        a.put(gx0 + 2, gy0 + 2, WHT)
    if pos >= 2:                                    # RAYS (paint): four short ones, or the lamp's long beams
        L = 5 if pos == 2 else 14
        for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)) if pos == 2 else ((-1, 0), (1, 0)):
            ox = gx1 + 3 if dx > 0 else gx0 - 3
            oy = (gy0 + 1 if dy < 0 else gy1 - 1) if pos == 2 else fy
            for i in range(L):
                if pos == 2:
                    a.put(ox + dx * i, oy + dy * (i // 2), WHT, "shadow")
                else:
                    for j in range(-1 - i // 5, 2 + i // 5):
                        if (i + j) & 1 or abs(j) <= 0:
                            a.put(ox + dx * i, oy + j, WHT, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["sail%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _sail(B, p, x0, y0, tops, q))(_k)
    DRAW["light%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _light(B, p, x0, y0, tops, q))(_k)
