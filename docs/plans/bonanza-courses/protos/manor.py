#!/usr/bin/env python3
"""PROTOTYPE 9, HOLLOW MANOR (MANOR): a haunted house in doll's-house cutaway.  HARD, two exits (one secret).

The idea: every haunting is a prop used as a house would use it.  The GLASS ball is the GHOST: it walks the
cobweb (a membrane) nothing solid can, and rises up the chimney on the draught.  The SECRET is the one thing the
house has taught the player not to do: go down a trapdoor.

What the engine made of the concept (a course is a HEIGHTMAP, one floor a cell, and a broken crack is a VOID
that kills at its floor less 3 units, so no ball falls through a tile onto a floor beneath it):
  - the house is a run of terraces, each behind and above the last, so nothing stands over anything;
  - the secret trapdoor is a HATCH: a `tube drop` whose mouth is in the hall's front wall, and the cellar
    lies in front of the hall, 2.5 units down, rather than under it;
  - the cobweb spans open air beside the house (chimney breast to study), not the hall;
  - 20 cracks, not the whole floor: cracks, see-saws and fans share one table of byte elements;
  - keys and plain gates are not in the picture job's drawing, so the sheet marks them itself (class Manor).

    python3 manor.py [--size]        # manor.bbc, manor.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto, font
from PIL import ImageDraw


class Manor(Proto):
    """the sheet's own marks for what the picture job leaves to the game's lanes: KEYS and plain GATES"""

    def sheet(self, pic, meta, out, K=2, SS=2):
        page = Proto.sheet(self, pic, meta, out, K, SS)
        bg, px = pic.getpixel((0, 0)), pic.load()               # (the kit's own crop, worked out again)
        W, H = pic.size
        xs = [x for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        ys = [y for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        cx0, cy0 = max(0, min(xs) - 28), max(0, min(ys) - 40)
        d = ImageDraw.Draw(page)

        def Q(wx, wy, z):
            return (24 + (meta["x0"] + 16 * (wx - wy) - cx0) * K, 118 + (8 * (wx + wy) - 8 * z + meta["y0"] - cy0) * K)
        f = font(13, True)
        for kind, k in self.glyphs:
            if kind not in ("key", "gate"):
                continue
            x, y = k["at"]
            z = self.zat(x + 0.5, y + 0.5) or 0
            name = k["ch"].upper()
            if kind == "key":
                cx, cy = Q(x + 0.5, y + 0.5, z + 1.4)
                d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 225, 60), outline=(0, 0, 0), width=2)
                d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(0, 0, 0))
                d.line([cx, cy + 9, cx, cy + 26], fill=(0, 0, 0), width=7)
                d.line([cx, cy + 9, cx, cy + 25], fill=(255, 225, 60), width=3)
                d.line([cx, cy + 18, cx + 7, cy + 18], fill=(255, 225, 60), width=3)
                d.line([cx, cy + 24, cx + 7, cy + 24], fill=(255, 225, 60), width=3)
                t = "%s KEY" % name
                w = d.textlength(t, font=f)
                d.rectangle([cx + 12, cy - 9, cx + 18 + w, cy + 9], fill=(10, 10, 25))
                d.text((cx + 15, cy - 8), t, font=f, fill=(255, 225, 60))
            elif not k.get("art"):
                a, b = (0, 1) if k["along"] == "x" else (1, 0)      # the bars stand ACROSS the path
                p0, p1 = Q(x + 0.5 - a * 0.5, y + 0.5 - b * 0.5, z), Q(x + 0.5 + a * 0.5, y + 0.5 + b * 0.5, z)
                hh = 30
                for i in range(6):
                    gx, gy = p0[0] + (p1[0] - p0[0]) * i / 5, p0[1] + (p1[1] - p0[1]) * i / 5
                    d.line([gx, gy, gx, gy - hh], fill=(0, 0, 0), width=5)
                    d.line([gx, gy, gx, gy - hh], fill=(255, 150, 60), width=2)
                for o in (hh, hh * 0.45):
                    d.line([p0[0], p0[1] - o, p1[0], p1[1] - o], fill=(255, 150, 60), width=2)
            if kind == "gate":
                cx, cy = Q(x + 0.5, y + 0.5, z + 4.6)
                t = "%s GATE" % name
                w = d.textlength(t, font=f)
                d.rectangle([cx - w / 2 - 3, cy - 9, cx + w / 2 + 3, cy + 9], fill=(10, 10, 25))
                d.text((cx - w / 2, cy - 8), t, font=f, fill=(255, 150, 60))
        d.text((page.size[0] - 590, page.size[1] - 30), "key and gate marks are the sheet's (the game draws them as lanes)",
               font=font(14), fill=(150, 150, 170))
        page.save(out)
        return page

p = Manor("MANOR", "Hollow Manor", "HARD",
          "Trapdoors, a stair that will not keep still, a bookcase that is a door - then cross the cobweb and "
          "rise up the chimney as the ghost.",
          ["rubber", "glass"], palette=os.environ.get("MANOR_PAL", "1 dim"), medals=(60, 78))
for s in "GHCURSTK":
    p.col(s, (150, 150, 170))

ZG, ZH, ZC, ZU, ZR = 4, 5, 2.5, 11, 17      # the graveyard, the hall, the cellar, the upper floor, the ridge

# ---- THE HOUSE (laid back to front: the ridge and tower furthest up the screen) -----------------------------
# the ROOF: a ridge one tile wide and the slope in front of it, down to a gutter over the gallery
p.floor("R", 8, 14, 9, 30, ZR, "the RIDGE, 1 wide, 16 long")
p.ramp("R", "x", 9, 14, 12, 26, ZR, ZR - 3, "the roof's front slope")
p.guard(11, 14, 12, 26, sides=["+x"])
p.floor("R", 9, 21, 10, 22, ZR, "the weathercock's dormer")
p.blower(9, 21, "-x", (8, 20, 8, 22), 6, gust=(48, 80), flag=True)
# the BELL TOWER at the ridge's far end
p.floor("T", 7, 11, 10, 14, ZR, "the BELFRY, 3 x 3")
p.wall(6, 10, 10, 11, ZR + 6, note="the tower's back walls")
p.wall(6, 11, 7, 14, ZR + 6)
p.wall(6, 10, 7, 11, ZR + 9, note="the spire")
p.goal(7, 11, 8, 13, ZR)
p.exit("EXIT 0: under the bell")
p.gate(8, 14, "ring", "y", art="door")
p.bumper(8, 12)                                  # the BELL: it rings when the ball strikes it
p.guard(9, 11, 10, 14, sides=["+x"])
p.guard(7, 13, 8, 14, sides=["+y"])

# the GALLERY and the LIBRARY: the upper floor, open to the hall
p.floor("U", 12, 14, 14, 26, ZU, "the GALLERY, 2 wide, no rail on the hall side")
for i, y in enumerate((17, 22)):          # the ghosts: gusts across the walk, each out of step with the last
    p.blower(12, y, "+x", (12, y - 1, 13, y + 1), 10, gust=(48, 80), seed=64 * i)
p.floor("U", 10, 26, 14, 30, ZU, "the LIBRARY")
p.floor("U", 9, 28, 10, 29, ZU, "the bookcase's alcove")
p.wall(9, 26, 10, 28, ZU + 3, note="bookshelves")
p.wall(9, 29, 10, 30, ZU + 0.75, note="a low cabinet: the alcove stays in view")
p.guard(10, 29, 14, 30, sides=["+y"])
p.teleport((9, 28), (8, 38), out="+x")

# the HAUNTED STAIR: three timed see-saws end to end, along the hall's back
p.floor("S", 14, 15, 15, 16, ZU, "the stair's head")
p.seesaw(14, 16, 15, 20, "y", ZU - 1, rest="+", period=256, flat=32, seed=88, sec="W")
p.floor("S", 14, 20, 15, 21, ZU - 2, "a landing")
p.seesaw(14, 21, 15, 25, "y", ZU - 3, rest="+", period=256, flat=32, seed=176, sec="W")
p.floor("S", 14, 25, 15, 26, ZU - 4, "a landing")
p.seesaw(14, 26, 15, 30, "y", ZU - 5, rest="+", period=256, flat=32, sec="W")
p.floor("S", 14, 30, 15, 31, ZH, "the stair's foot")

# the HALL: a thin floor of trapdoors
p.floor("H", 15, 15, 21, 31, ZH, "the HALL, 6 x 16")
p.float(14, 15, 21, 31, thick=0.5)
HATCH, RUG = (19, 26), [(18, 25), (18, 26), (18, 27), (19, 25), (19, 27)]
BUMP = [(17, 22), (18, 23), (16, 27)]
for x in range(15, 21):
    for y in range(21, 29):
        if (x + y) % 2 == 0 and (x, y) not in RUG + BUMP + [HATCH, (20, 26)]:
            p.crack(x, y)
for b in BUMP:
    p.bumper(*b)
p.guard(20, 23, 21, 31, sides=["+x"])

# the front door, its mat and its step
p.floor("H", 21, 17, 24, 18, ZH, "the door and its mat")
p.guard(21, 17, 23, 18, sides=["-y", "+y"])
p.wall(23, 16, 24, 17, ZH + 2, note="the door's jambs")
p.wall(23, 18, 24, 19, ZH + 2)
p.floor("G", 24, 16, 25, 19, ZH - 0.5, "the step")
p.gate(23, 17, "plus", "x", art="door")
p.plate(24, 16, "plus")

# ---- THE GRAVEYARD ------------------------------------------------------------------------------------------
p.floor("G", 25, 20, 32, 32, ZG, "the GRAVEYARD")
p.floor("G", 25, 16, 30, 20, ZG)
p.floor("G", 32, 28, 35, 30, ZG, "the lane to the lych gate")
p.wall(32, 27, 33, 28, ZG + 2.5, note="the lych gate's posts")
p.wall(32, 30, 33, 31, ZG + 1.5)
p.guard(33, 28, 35, 30, sides=["-y", "+y", "+x"])
p.guard(25, 23, 26, 31, sides=["-x"])
p.guard(26, 27, 32, 28, sides=["-y"])        # the railings between the rows of graves
p.guard(25, 23, 31, 24, sides=["-y"])
p.guard(31, 20, 32, 28, sides=["+x"])
p.guard(31, 30, 32, 32, sides=["+x"])
STONES = [(27, 29), (29, 30), (30, 25), (28, 24), (27, 26), (26, 20), (28, 22), (30, 20), (26, 18), (28, 17)]
for x, y in STONES:
    p.wall(x, y, x + 1, y + 1, ZG + 1.25, note="a headstone")
p.start = (34, 29)

# ---- THE CELLAR, in front of the hall and under its floor ---------------------------------------------------
p.floor("C", 21, 23, 25, 31, ZC, "the CELLAR")
p.tube("drop", HATCH, (21, 26), extra="out +x height 1")
p.surface("sand", 21, 25, 23, 28, (235, 215, 140))
for x, y in RUG:
    p.surface("sand", x, y, x + 1, y + 1, (235, 215, 140))
p.key(22, 23, "cross")
p.guard(21, 23, 25, 24, sides=["-y"])
p.guard(21, 30, 25, 31, sides=["+y"])
p.tube("keep", (24, 30), (26, 30))

# ---- THE CRYPT (exit 1, secret) -----------------------------------------------------------------------------
p.floor("K", 27, 32, 28, 33, ZG, "the crypt's door")
p.floor("K", 26, 33, 29, 36, ZG, "the CRYPT")
p.gate(27, 32, "cross", "y", art="crumble")
p.goal(26, 34, 28, 36, ZG, exit=1, hidden=True)
p.exit("EXIT 1: the crypt", hidden=True)

# ---- THE CHIMNEY, THE COBWEB, THE STUDY ---------------------------------------------------------------------
p.floor("U", 8, 30, 9, 31, ZU, "the HEARTH")
p.floor("U", 8, 31, 12, 33, ZU, "the chimney breast")
p.wall(7, 29, 8, 32, ZR + 3, note="the chimney's shoulders")
p.wall(7, 30, 8, 31, ZR + 6, note="the chimney stack")
p.blower(8, 30, "up", (8, 30, 8, 30), 40, top=8, lift=True)
p.floor("U", 10, 33, 11, 36, ZU, "the COBWEB (a membrane: glass only)")
p.membrane(10, 33, 11, 36)
p.floor("U", 9, 36, 12, 40, ZU, "the STUDY: a room with no door")
p.floor("U", 8, 38, 9, 39, ZU, "the bookcase, from behind")
p.wall(8, 36, 9, 38, ZU + 3, note="the same bookshelves")
p.wall(8, 39, 9, 40, ZU + 0.75)
p.key(11, 39, "ring")
p.pad("glass", 10, 37)
p.flag(21, 17, name="flag 0")
p.flag(14, 15, name="flag 1")
p.flag(10, 36, ball="glass", name="flag 2")
p.flag(8, 29, ball="glass", name="flag 3")

p.clock(31, 31, ZG, "graveyard")
p.clock(20, 15, ZH, "hall")
p.clock(8, 32, ZU, "chimney")
p.clock(9, 11, ZR, "bell")

p.route = [(34.5, 29), (31.5, 29), (30.5, 28.5), (28.5, 28.5), (26.5, 28.5), (25.5, 27.5), (25.5, 26.3), (26.5, 25.3),
           (29.4, 25.5), (31.5, 24.5), (31.5, 22.5), (29.5, 21.4), (27.5, 21.4), (25.5, 20.8), (25.5, 18.5),
           (25.5, 16.5), (24.5, 16.5), (24.5, 17.5), (20.5, 17.5),
           (19.5, 20.5), (16.5, 23.5), (15.5, 26.5), (15.5, 29.5), (14.5, 30.5), (14.5, 15.5), (13.5, 15.5), (13, 26),
           (11.5, 28.5), (9.5, 28.5), (8.5, 38.5), (9.5, 38.5), (11.5, 39.5), (10.5, 37.5), (10.5, 36.5),
           (10.5, 32.5), (9.5, 31.5), (8.5, 31.5), (8.5, 30.5), (8.5, 30.4, ZR + 1), (8.5, 29.5), (8.5, 14.5), (8.5, 13.5),
           (7.5, 13.5), (7.5, 12)]
p.arcs |= {("main", 29)}
p.branches["CRYPT"] = [(18.5, 24.5), (19.5, 26.5), (21.5, 26.5), (22.5, 23.5), (24.5, 30.5), (26.5, 30.5),
                       (27.5, 31.5), (27.5, 32.5), (27, 35)]

p.beat(28.5, 28.5, "The graveyard", "In at the lych gate. Three rows of graves between iron railings, and the gap in "
       "each railing is at the other end, so the path snakes. Headstones to steer round; nothing here kills.")
p.beat(25.5, 17.5, "The knocker", "The plate at the end of the front step is the door knocker: roll over it and the "
       "front door (a gate) opens. A flag on the mat.")
p.beat(17.5, 24.5, "The hall of trapdoors", "A thin floor in a chequer. Every cyan tile is cracked: it falls half a "
       "second after the ball first touches it, and at once under a ball that lands on it. Grey tiles are sound. Keep "
       "rolling, corner to corner, between the candlesticks (bumpers). The way you came is gone: a second crossing "
       "needs a new line.")
p.beat(14.5, 23, "The haunted stair", "Three see-saws end to end, each on its own clock, a third of a swing apart. A "
       "flight is a stair for under two seconds in five: roll on while its foot is down and ride the wave from flight "
       "to flight, or wait on a landing for the next to come down to you. One tile wide, the trapdoors below.")
p.beat(13.5, 19.5, "The gallery", "Two tiles wide: the roof's wall on one side, no rail on the other, and the stair well and the "
       "hall below it. Two ghosts (gusting blowers; a wisp shows while one blows) push across it toward the drop. "
       "Go between gusts.")
p.beat(11.5, 27.5, "The bookcase", "The library's shelves have one gap, and a pad in it: a teleport. It puts the ball "
       "out between the same shelves in the STUDY, the turret with no door at the far left. Both ends are in view.")
p.beat(11.5, 36.5, "Become the ghost", "In the study: the belfry's key, and a glass pad. The cobweb to the chimney "
       "breast is a membrane: a floor for glass alone. A flag at its mouth.")
p.beat(8.5, 30.5, "Up the chimney", "The hearth's draught launches a glass ball - only glass - six units up the "
       "open-fronted flue. Steer it onto the end of the ridge.", z=ZU + 3.5)
p.beat(8.5, 19.5, "The ridge", "One tile wide. Toward the camera the roof slopes to a gutter rail, so a slip that way "
       "costs only the climb back; behind is the drop, and the weathercock gusts toward it (glass feels wind twice "
       "over). A flag where the ghost lands. The key opens the belfry door; ring the bell (a bumper) and the "
       "finish is behind it.")
p.beat(18.5, 26.5, "The secret: down the hatch", "One trapdoor is already open, with a rug round it (sand: no dashing "
       "past). Do what the hall taught you not to and go down it: the ball drops out of the wall onto the coal heap "
       "in the cellar. The crypt's key is at the cellar's far end; the coal chute (a tube) carries the ball out by "
       "the crypt, locked since the start. Exit 1.")

if __name__ == "__main__":
    p.build()
