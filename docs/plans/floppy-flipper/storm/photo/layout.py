import os
import math
def _disc(at, r, n=36): return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n) / 1.2) for k in range(n)]
def _shape(q, at, r, deg=0):
    a = math.radians(deg); return [(at[0] + r * (u * math.cos(a) - v * math.sin(a)), at[1] + r * (u * math.sin(a) + v * math.cos(a)) / 1.2) for u, v in q]
_AR = [(1.35, 0), (0, 0.95), (0, 0.42), (-1.15, 0.42), (-1.15, -0.42), (0, -0.42), (0, -0.95)]
_BO = [(0.35, -1.3), (-0.62, 0.15), (-0.05, 0.15), (-0.35, 1.3), (0.66, -0.25), (0.08, -0.25)]
_DR = [(0, -1.35)] + [(0.78 * math.cos(math.radians(t)), 0.28 + 0.78 * math.sin(math.radians(t))) for t in range(-28, 209, 12)]
def _arc(cx, cy, r, a0, a1, n=14): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)) / 1.2) for k in range(n + 1)]
OUTER = [(15, 612), (15, 64)] + _arc(85, 64, 70, 180, 270)[1:] + _arc(236, 64, 71, 270, 360)[0:] + [(307, 640)]
LANE = [(289, 640), (289, 128)]
GUIDES = [_arc(66, 190, 24, 180, 215, 5)[::-1] + [(42, 246)], _arc(238, 190, 24, 325, 360, 5) + [(262, 246)],
          [(43, 516), (43, 560), (47, 567), (92, 588)], [(261, 516), (261, 560), (257, 567), (212, 588)]]
WIRES = []
DIVIDERS = [((x, 82), (x, 104)) for x in (92, 122, 152, 182, 212)]
POSTS = [(42, 250), (262, 250), (43, 512), (261, 512), (72, 470), (232, 470)][:4]
BUMPERS = [((90, 158), 'b0', 'cap0.png', (1.0, 0.35, 0.2)), ((214, 158), 'b1', 'cap1.png', (0.35, 0.6, 1.0)), ((152, 190), 'b2', 'cap2.png', (1.0, 0.8, 0.3))]
SLINGS = [[(72, 514), (72, 552), (101, 571)], [(232, 514), (232, 552), (203, 571)]]
BANK = ((281, 292), (281, 376))
STANDUPS = [(17, 300), (17, 330), (17, 360)]
HOLES = [(152, 384)]
SPINNERS = [(29, 214), (275.5, 214)]
DISPLAYS = [(88, 17), (88, 434)]
APRON = [[(17, 606), (124, 633), (124, 660), (17, 660)], [(287.5, 606), (180, 633), (180, 660), (287.5, 660)]]
CARDS = [(28, 624, 92, 639.5), (212, 624, 276, 639.5)]
GI = [(30, 120), (274, 120), (30, 270), (274, 262), (52, 540), (252, 540), (28, 440), (276, 440)]
AM, RE, BL, GR, WH, VI = (1.0, 0.55, 0.08), (1.0, 0.10, 0.06), (0.10, 0.45, 1.0), (0.12, 0.9, 0.25), (1.0, 0.95, 0.8), (0.55, 0.2, 1.0)
INSERTS = [('cape%d' % k, _disc((107 + 30 * k, 116), 6.4), BL, 3.0) for k in range(4)]
INSERTS += [('orbL', _shape(_AR, (29, 268), 8, -90), RE, 3.0), ('orbR', _shape(_AR, (275, 268), 8, -90), RE, 3.0)]
INSERTS += [('in%d' % k, _shape([(0, -0.9), (1, 0.1), (1, 0.75), (0, -0.2), (-1, 0.75), (-1, 0.1)], (152, 403 + 9 * k), 9), AM, 3.0) for k in range(3)]
INSERTS += [('plate%d' % k, _disc((152 + 52 * math.sin(math.radians(-60 + 30 * k)), 512 - 24 * math.cos(math.radians(-60 + 30 * k)) + 12), 7.2), WH if k < 4 else AM, 2.6) for k in range(5)]
INSERTS += [('rain', _shape(_DR, (124, 540), 11), BL, 3.0), ('bolt', _shape(_BO, (180, 540), 11), AM, 3.4), ('again', _disc((152, 597), 6.5), RE, 3.0)]
INSERTS += [('outL', _disc((29, 540), 6), RE, 3), ('inL', _disc((57.5, 526), 5.6), GR, 3), ('inR', _disc((246.5, 526), 5.6), GR, 3), ('outR', _disc((275, 540), 6), RE, 3)]
KEY = [(p, 1) for _, p, _, _ in INSERTS] + [(_disc((152, 384), 10.5), 1)]
W = (250, 244, 228, 255); Y = (255, 206, 70, 255)
PIX = [(c, 107 + 30 * k, 128, 9, W) for k, c in enumerate('CAPE')] + [('RAIN', 124, 556, 8, W), ('LIGHTNING', 180, 556, 8, W),
        ('INFLOW', 152, 370, 9, Y), ('SHOOT AGAIN', 152, 609, 7, W), ('UPDRAFT', 152, 519, 8, Y), ('SPIN', 29, 285, 6.5, W), ('SPIN', 275, 285, 6.5, W),
        ] + [(str(k + 1), 152 + 52 * math.sin(math.radians(-60 + 30 * k)), 524 - 24 * math.cos(math.radians(-60 + 30 * k)), 7.5, (14, 14, 30, 255)) for k in range(5)][:0]
TEXT = [('SUPERCELL', 152, 566, 17, W, 'race')]
FLIPPERS = [dict(key='left', piv=(103, 590), rest=26, up=-28), dict(key='right', piv=(201, 590), rest=154, up=208)]
