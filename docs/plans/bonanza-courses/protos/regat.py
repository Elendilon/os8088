#!/usr/bin/env python3
"""PROTOTYPE 4, GLACIER REGATTA (REGAT): a frozen lake raced like a regatta.  MEDIUM, one exit.

The idea: ICE + WIND = SAILING.  On ice the arrows hardly bite (every ball pushes 1 a step there, against 4 - 8
on plain floor, and nothing brakes), so the WIND is the engine - and which ball you are decides what it does to
you.  Glass is the ice yacht (pushed twice as hard as rubber), steel the anchor (a quarter), rubber in between.
KITE HILL's wind is gusts and gliding in the AIR; this course's is wind on the GROUND, as transport and as
opposition.

    python3 regat.py --size     # regat.bbc, regat.png
    python3 regat.py "--pal=1"  # ...in another palette (the kept one is "1 ground 1": the void is the lake's water)
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto, font
from PIL import Image, ImageDraw
import math

WIND_RGB = (255, 232, 96)


class Regatta(Proto):
    """Proto, and the sheet's own WIND marks: the engine draws a gusting blower's wisps only while it blows, so
    the picture alone shows half this course's wind.  `wind()` puts an arrow on the sheet (not in the course)."""

    def __init__(self, *a, **k):
        Proto.__init__(self, *a, **k)
        self.winds = []          # ((wx, wy), (dx, dy), gusting)
        self.windtags = []       # (wx, wy, text)

    def wind(self, pts, d, gust=False):
        self.winds += [(q, d, gust) for q in pts]

    def windtag(self, wx, wy, text, z=None):
        self.windtags.append((wx, wy, text, z))

    def sheet(self, pic, meta, out, K=2, SS=2):
        page = Proto.sheet(self, pic, meta, out, K, SS)
        bg, px = pic.getpixel((0, 0)), pic.load()
        W, H = pic.size
        xs = [x for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        ys = [y for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        cx0, cy0 = max(0, min(xs) - 28), max(0, min(ys) - 40)       # (the kit's own crop)
        x0, y0 = meta["x0"], meta["y0"]
        U = 3                                                       # supersampling

        def Q(wx, wy, z):
            return ((24 + (x0 + 16 * (wx - wy) - cx0) * K) * U, (118 + (8 * (wx + wy) - 8 * z + y0 - cy0) * K) * U)

        ov = Image.new("RGBA", (page.width * U, page.height * U), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for (wx, wy), (dx, dy), gust in self.winds:
            z = self.znear(wx, wy) + 1.3
            a, b = Q(wx, wy, z), Q(wx + dx, wy + dy, z)
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            hl = 11 * U
            neck = (b[0] - hl * 0.8 * math.cos(ang), b[1] - hl * 0.8 * math.sin(ang))
            for wdt, col in ((7 * U, (0, 0, 60, 255)), (3.6 * U, WIND_RGB + (255,))):
                if gust:                                            # a gust: a broken shaft
                    n = 5
                    for j in range(0, n, 2):
                        d.line([(a[0] + (neck[0] - a[0]) * j / n, a[1] + (neck[1] - a[1]) * j / n),
                                (a[0] + (neck[0] - a[0]) * (j + 1) / n, a[1] + (neck[1] - a[1]) * (j + 1) / n)],
                               fill=col, width=int(wdt))
                else:
                    d.line([a, neck], fill=col, width=int(wdt))
            for grow, col in ((2.2 * U, (0, 0, 60, 255)), (0, WIND_RGB + (255,))):
                h2 = hl + grow
                tip = (b[0] + grow * math.cos(ang), b[1] + grow * math.sin(ang))
                d.polygon([tip, (tip[0] - h2 * 1.5 * math.cos(ang - 0.42), tip[1] - h2 * 1.5 * math.sin(ang - 0.42)),
                           (tip[0] - h2 * 1.5 * math.cos(ang + 0.42), tip[1] - h2 * 1.5 * math.sin(ang + 0.42))], fill=col)
        f = font(13 * U, True)
        for wx, wy, text, tz in self.windtags:
            c = Q(wx, wy, (self.znear(wx, wy) if tz is None else tz) + 1.3)
            w = d.textlength(text, font=f)
            d.rectangle([c[0] - 4 * U, c[1] - 2 * U, c[0] + w + 4 * U, c[1] + 17 * U], fill=(10, 10, 40, 225))
            d.text((c[0], c[1]), text, font=f, fill=WIND_RGB + (255,))
        # the key, under the legend
        fk = font(14 * U)
        kx, ky = (page.width - 536) * U, (page.height - 30) * U
        d.line([kx, ky + 8 * U, kx + 30 * U, ky + 8 * U], fill=WIND_RGB + (255,), width=4 * U)
        d.polygon([(kx + 40 * U, ky + 8 * U), (kx + 28 * U, ky + 2 * U), (kx + 28 * U, ky + 14 * U)], fill=WIND_RGB + (255,))
        d.text((kx + 48 * U, ky), "the wind (the sheet's mark; a broken arrow blows in gusts)", font=fk,
               fill=(200, 200, 215, 255))
        ov = ov.resize(page.size, Image.LANCZOS)
        page = Image.alpha_composite(page.convert("RGBA"), ov).convert("RGB")
        page.save(out)
        return page


PAL = "1 ground 1"
for a in sys.argv[1:]:
    if a.startswith("--pal="):
        PAL = a[6:]

p = Regatta("REGAT", "Glacier Regatta", "MEDIUM",
          "Ice + wind = sailing: glass is the yacht with the wind behind it, steel the anchor that leans into it.",
          ["rubber", "glass", "steel"], palette=PAL, medals=(60, 78))
ICE, SNOW, ROCK, WOOD, RED = (190, 235, 250), (245, 245, 250), (150, 150, 165), (200, 150, 95), (220, 80, 80)
for s, c in (("J", WOOD), ("G", ICE), ("L", ICE), ("N", SNOW), ("R", ROCK), ("F", SNOW), ("T", ICE)):
    p.col(s, c)

ZJ, ZG, ZL = 5.5, 4.5, 3            # the jetty; the GLACIER's shelf; the LAKE


def sheet(sec, rows, z, ice=True, thick=None):
    """a floor with an irregular shore: rows = {wy: (x0, x1)}; where the shore steps ONE cell between two rows
    the step is filled with a diagonal half tile, so the outline reads as a shore and not as a staircase"""
    ys = sorted(rows)
    for y in ys:
        x0, x1 = rows[y]
        p.floor(sec, x0, y, x1, y + 1, z)
    halves = []
    for y in ys:
        x0, x1 = rows[y]
        for yy, upper in ((y - 1, True), (y + 1, False)):
            if yy not in rows:
                continue
            a0, a1 = rows[yy]
            if a0 == x0 - 1:          # the neighbour row reaches one further left: fill (x0 - 1, y)
                halves.append((x0 - 1, y, "right" if upper else "down"))
            if a1 == x1 + 1:          # ...one further right: fill (x1, y)
                halves.append((x1, y, "up" if upper else "left"))
    laid = []
    for x, y, side in halves:
        if (x, y) not in p.cells:
            p.half(sec, side, x, y, z)
            laid.append((x, y))
    xs0, xs1 = min(r[0] for r in rows.values()) - 1, max(r[1] for r in rows.values()) + 1
    if ice:
        for y in ys:
            p.surface("ice", rows[y][0], y, rows[y][1], y + 1, ICE)
        for x, y in laid:
            p.surface("ice", x, y, x + 1, y + 1, ICE)
    if thick:
        p.float(xs0, ys[0], xs1, ys[-1] + 1, thick)


# 1. THE JETTY and the BOATHOUSE: the start, as rubber, on plain boards ------------------------------------
p.floor("J", 4, 8, 9, 12, ZJ, "the JETTY, 5 x 4")
p.float(4, 8, 9, 12, 1)
p.guard(4, 8, 9, 12, sides=["-x", "+y"])
p.guard(8, 8, 9, 10, sides=["+x"])
p.guard(8, 11, 9, 12, sides=["+x"])
p.wall(4, 5, 8, 8, ZJ + 2.5, col=RED, note="the BOATHOUSE", thick=3.5)
p.wall(4, 6, 8, 7, ZJ + 3.5, col=RED, note="its ridge", thick=4.5)
p.start = (5, 10)
p.ramp("J", "x", 9, 10, 11, 11, ZJ, ZG, "the SLIPWAY, 1 wide: down onto the ice")
p.float(9, 10, 11, 11, 1)
p.guard(9, 10, 11, 11, sides=["-y", "+y"])
p.floor("J", 11, 10, 13, 11, ZG, "the HARD at the slipway's foot: plain boards for the pad and the flag")
p.float(11, 10, 13, 11, 1)
p.guard(11, 10, 13, 11, sides=["-y", "+y"])
p.pad("glass", 11, 10)
p.flag(12, 10, ball="glass", name="flag 0")

# 2. THE DOWNWIND REACH: the glacier's shelf, a tailwind the length of it, the kicker and the CREVASSE ------
sheet("G", {8: (14, 27), 9: (13, 28), 10: (13, 28), 11: (13, 28), 12: (13, 28), 13: (15, 26)}, ZG, thick=2)
p.floor("G", 20, 7, 21, 8, ZG, "the second fan's perch")
p.surface("ice", 20, 7, 21, 8, ICE)
p.float(20, 7, 21, 8, 2)
p.blower(13, 9, "+x", (14, 8, 21, 13), 6, flag=True)
p.blower(20, 7, "+x", (20, 8, 31, 13), 6, flag=True)
p.ramp("G", "x", 28, 9, 29, 13, ZG, ZG + 1, "the KICKER: an ice ramp, a unit in a tile")
p.surface("ice", 28, 9, 29, 13, ICE)
p.float(28, 9, 29, 13, 2)
# the glacier's seracs: its broken face, behind the reach (up the screen of it: they hide nothing)
for x0, x1, h in ((14, 16, 2.5), (16, 17, 4), (17, 19, 3), (22, 24, 3.5), (24, 25, 2), (25, 27, 4.5)):
    p.wall(x0, 6, x1, 8, ZG + h, col=ICE, thick=h + 2)
for x0, x1, h in ((15, 17, 5.5), (17, 20, 4.5), (20, 22, 6.5), (22, 25, 5), (25, 26, 6)):      # ...and the ice behind them
    p.wall(x0, 4, x1, 6, ZG + h, col=ICE, thick=h + 2)

# the LANDING: plain snow to stop on, a rail at its end
sheet("N", {7: (32, 36), 8: (31, 37), 9: (31, 37), 10: (31, 37), 11: (31, 37), 12: (31, 37), 13: (31, 37),
            14: (31, 37)}, ZL, ice=False, thick=1)
p.guard(36, 8, 37, 15, sides=["+x"])
p.surface("sand", 31, 9, 34, 13, SNOW)      # deep snow under the flight: a landing that does not bounce

# 3. THE BUOY SLALOM: the open lake, a crosswind in gusts, strings of buoys from each shore in turn ----------
LAKE = {15: (31, 37), 16: (30, 37), 17: (29, 37), 18: (28, 37), 19: (27, 37), 31: (27, 37), 32: (28, 37)}
LAKE.update((y, (26, 37)) for y in range(20, 31))
sheet("L", LAKE, ZL, thick=0.5)
p.wall(25, 20, 26, 31, ZL + 1, col=ICE, bounce=True, note="the lee BANK: a bumper", thick=1.5)
p.guard(36, 15, 37, 24, sides=["+x"])
p.guard(36, 25, 37, 33, sides=["+x"])
p.guard(28, 32, 34, 33, sides=["+y"])
p.floor("L", 37, 24, 38, 25, ZL, "the slalom's fan")
p.surface("ice", 37, 24, 38, 25, ICE)
p.float(37, 24, 38, 25, 0.5)
p.blower(37, 24, "-x", (26, 20, 36, 30), 2, gust=(64, 64), flag=True)
BOOMS = [(18, range(32, 37)), (22, range(26, 31)), (26, range(32, 37)), (30, range(27, 32))]
for by, xs in BOOMS:
    for bx in xs:
        p.bumper(bx, by)
p.floor("N", 35, 33, 36, 36, ZL, "the slalom's exit: one lane of plain snow for the pad and the flag, and a tile to get rolling on")
p.half("N", "right", 34, 33, ZL)
p.half("N", "up", 36, 33, ZL)
p.float(34, 33, 37, 36, 0.5)
p.pad("rubber", 35, 33)
p.flag(35, 34, name="flag 1")

# 4. THIN ICE: cracked tiles over open water ---------------------------------------------------------------
THIN = ["..###.",
        ".####.",
        "###.##",
        "##.###",
        ".###.."]
for j, row in enumerate(THIN):
    for i, ch in enumerate(row):
        if ch == "#":
            x, y = 33 + i, 36 + j
            p.floor("T", x, y, x + 1, y + 1, ZL)
            p.crack(x, y)
p.float(33, 36, 39, 41, 0.25)

# 5. DROP ANCHOR: the anchor rock, the steel pad, and THE STRAIT into a headwind ---------------------------
sheet("R", {41: (34, 37), 42: (33, 38), 43: (33, 38), 44: (34, 37)}, ZL, ice=False, thick=1)
p.pad("steel", 36, 43)
p.floor("L", 38, 42, 47, 44, ZL, "THE STRAIT: ice, 2 wide, 9 long")
p.surface("ice", 38, 42, 47, 44, ICE)
p.float(38, 42, 47, 44, 0.5)
p.guard(38, 43, 47, 44, sides=["+y"])
for x0, x1, h in ((38, 40, 2), (40, 41, 3), (41, 43, 1.5), (43, 44, 3.5), (44, 46, 2), (46, 47, 1)):
    p.wall(x0, 41, x1, 42, ZL + h, col=ROCK, thick=h + 1)
p.floor("N", 47, 40, 52, 45, ZL, "the BEACH")
p.float(47, 40, 52, 45, 1)
p.surface("sand", 48, 41, 51, 45, SNOW)
p.guard(51, 40, 52, 45, sides=["+x"])
p.guard(47, 44, 52, 45, sides=["+y"])
p.blower(47, 42, "-x", (38, 42, 46, 43), 6, flag=True)
p.pad("rubber", 48, 40)

# 6. BEATING UPWIND: floes a tile apart, gusts from each side in turn --------------------------------------
FLOES = [(47, 36, 50, 39), (43, 33, 46, 36), (47, 30, 50, 33), (43, 27, 46, 30)]
CUTS = ["right left down", "up left", "right down", "up left"]      # (the corners a hop leaves or lands on stay whole)
for (x0, y0, x1, y1), cuts in zip(FLOES, CUTS):
    p.floor("F", x0, y0, x1, y1, ZL)
    for side in cuts.split():
        cx, cy = {"up": (x0, y0), "right": (x1 - 1, y0), "left": (x0, y1 - 1), "down": (x1 - 1, y1 - 1)}[side]
        p.cut(cx, cy, side)
    p.float(x0, y0, x1, y1, 0.75)
p.floor("R", 42, 31, 43, 32, ZL, "the west fan's rock")
p.floor("R", 50, 34, 51, 35, ZL, "the east fan's rock")
p.float(42, 31, 43, 32, 0.75)
p.float(50, 34, 51, 35, 0.75)
p.blower(42, 31, "+x", (43, 28, 49, 38), 6, gust=(64, 64), flag=True)
p.blower(50, 34, "-x", (43, 28, 49, 38), 6, gust=(64, 64), seed=64, flag=True)
p.flag(48, 38, name="flag 2")
p.spring(44, 27, 512)

# 7. THE LIGHTHOUSE: a rock in two steps, the tower at its back, the cup under it ---------------------------
ZR, ZT = ZL + 2, ZL + 3
sheet("R", {22: (43, 48), 23: (42, 48), 24: (43, 48)}, ZR, ice=False, thick=3)      # the apron
p.surface("sand", 43, 22, 46, 25, SNOW)
p.ramp("R", "y", 46, 20, 48, 22, ZT, ZR, "the rock's ramp, 2 wide")
p.float(46, 20, 48, 22, 3)
p.floor("R", 42, 16, 44, 18, ZT, "the terrace, round the tower's foot")
p.cut(42, 16, "up")
p.floor("R", 42, 18, 48, 20, ZT)
p.floor("R", 42, 20, 46, 22, ZT, "the terrace's front")
p.float(42, 16, 48, 22, 4)
ZTOP = ZT + 11
p.floor("H", 44, 14, 48, 18, ZT + 2.5, "the LIGHTHOUSE's plinth (2.5 units: no ball's Hop)")
p.float(44, 14, 48, 18, 6.5)
p.floor("H", 45, 15, 47, 17, ZTOP, "the tower; its top is a floor for the lamp (the last clock)")
p.float(45, 15, 47, 17, 15)
p.cup(43, 18)
p.exit("THE CUP")

# bergs: scenery in the open water (walls: nothing to stand on)
for bx, by, w, d, h in ((20, 18, 2, 2, 1.5), (18, 23, 1, 2, 1), (26, 36, 2, 2, 1.75), (29, 38, 1, 1, 0.75),
                       (31, 4, 2, 1, 1.5), (33, 3, 1, 1, 0.75), (52, 26, 2, 2, 1.5)):
    p.wall(bx, by, bx + w, by + d, ZL - 0.5 + h, col=ICE, thick=h + 0.25)

p.clock(4, 11, ZJ, "jetty")
p.clock(25, 19, ZL, "lake", own_tile=True)
p.clock(51, 44, ZL, "beach")
p.clock(46, 16, ZTOP, "the lighthouse's lamp")

# the sheet's wind marks (the course's wind is the blowers above)
p.wind([(x, 8.9) for x in (15.2, 19.2, 23.2)] + [(x, 13.0) for x in (15.8, 19.8, 23.8)], (2.0, 0))
p.windtag(11.5, 17.5, "TAILWIND: glass x2, rubber x1, steel x1/4", z=ZL)
p.wind([(35.9, y) for y in (20.4, 24.2, 28.2)] + [(31.6, y) for y in (20.4, 24.2, 28.2)] +
       [(28.2, y) for y in (24.2, 28.2)], (-2.0, 0), gust=True)
p.windtag(24.2, 35.2, "CROSSWIND, in gusts", z=ZL)
p.wind([(46.6, 42.3), (43.4, 42.3), (40.4, 42.3)], (-2.0, 0))
p.windtag(38.5, 46.0, "HEADWIND", z=ZL)
p.wind([(43.0, 31.6), (46.2, 31.6)], (2.0, 0), gust=True)
p.wind([(50.0, 34.6), (46.8, 34.6)], (-2.0, 0), gust=True)
p.windtag(51.0, 31.0, "GUSTS, from each side in turn", z=ZL)

p.route = [(5.5, 10.5), (9, 10.5), (11.5, 10.5), (14, 10.6), (20, 11), (28.5, 11), (32.5, 11, ZL), (34, 12.5), (33.5, 15.3),
           (30.5, 17.6), (30.3, 19), (33.5, 21.3), (33.8, 22.8), (30, 25.2), (29.6, 26.8), (33.5, 29.4), (34, 30.8),
           (35.5, 32.6), (35.5, 34.5),
           (35.5, 36.5), (36.5, 37.5), (37.5, 38.5), (36.5, 39.5), (35.5, 40.5), (35.5, 42),
           (36.5, 43.5), (38.5, 43), (46.5, 43), (49, 43), (48.5, 40.5),
           (48.5, 37.5), (44.5, 34.5), (48.5, 31.5), (44.5, 28.5), (44.5, 27.5),
           (44.5, 23.5, ZR), (47, 23), (47, 21), (47, 19), (43.5, 18.5)]
p.arcs |= {("main", 6), ("main", 30), ("main", 31), ("main", 32), ("main", 33), ("main", 35)}

p.beat(7.5, 8.8, "The jetty and the boathouse", "Start as rubber on the boards, a clock on the corner. The slipway is "
       "one lane down to the hard: a glass pad, then a flag.")
p.beat(11.5, 9.5, "Hoist the sail (glass)", "Glass is the ice yacht: the wind pushes it twice as hard as rubber. On ice "
       "the arrows barely bite (a ball needs seven seconds to reach top speed by itself), so on this lake the WIND "
       "is the engine.")
p.beat(20.5, 11.9, "The downwind reach", "Two fans, pennants flying, blow down the glacier's shelf: the yacht is at top "
       "speed inside a second and holds it for fifteen tiles of open ice. Hands off: only small corrections.")
p.beat(30, 11, "The crevasse", "The kicker, an ice ramp, throws the yacht over two tiles of open water onto the snow "
       "1.5 units below. A ball at wind speed clears it; a slow one falls short, back to the flag. Deep snow (sand) "
       "kills the bounce, a rail ends the slide.", z=ZG + 1)
p.beat(32.2, 24.2, "The buoy slalom", "The open lake. Strings of buoys (bumpers) reach in from each shore in turn, and a "
       "crosswind gusts toward the lee bank. Slide left through a gate WITH the gust, work back right in the lull. "
       "The bank is a bumper: a yacht blown too far is thrown back across the ice.")
p.beat(38.2, 37.4, "Thin ice (rubber)", "A rubber pad and a flag on the one lane off the lake, then cracked ice over open "
       "water: a tile goes half a second after the ball rolls onto it. Pick a line round the two holes and keep moving.")
p.beat(35.4, 43.7, "Drop anchor (steel)", "The anchor rock, and a steel pad at the mouth of the strait. Why is in plain "
       "sight: the fan at the far end, its pennant flying straight at you.")
p.beat(42, 43.6, "The strait", "Nine tiles of ice into a hard headwind. Rubber and glass are blown back out; steel feels "
       "a quarter of it and leans through, slowly. Steel on ice does not stop, so the strait ends on a sand beach; "
       "the rubber pad is at its top.")
p.beat(46.5, 33, "Beating upwind", "Four floes a Hop apart in a zig-zag, a fan on each side gusting in turn. Hop when the "
       "gust is going your way: left with the east fan's, right with the west's. A flag on the first floe.")
p.beat(45, 20.4, "The lighthouse", "A spring on the last floe throws the ball onto the rock's snow. The cup is not "
       "straight ahead: along the apron, up the ramp (or Hop the one-unit step) and back left under the tower. "
       "The lighthouse's lamp is the course's last clock.", z=ZT)

if __name__ == "__main__":
    p.build()
