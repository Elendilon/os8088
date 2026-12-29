#!/usr/bin/env python3
"""EIGHT WAYS: every position, once. World pixels and world LINES (320 x 640; a line is 1.2 pixels tall).

The collision map (otable.py), the model (osim.py) and the painter read this file's numbers and nothing else says
where a thing is. They are ../play/otable.js's, the layout the owner played and approved, but for the pelican, a
bumper as large as he is drawn, where he lets a ball go, and the gulls' places (2026-12-29: surf/trial/); MODEL.md
section 6 lists what the map does with them that the page does not.

    python3 docs/plans/floppy-flipper/surf/model/olayout.py             # is it still the page's? (needs node)
    python3 docs/plans/floppy-flipper/surf/model/olayout.py --write     # writes ../play/layout.json, for the painter

    walls     [points, half-thickness, id]. A line; what is behind it is made solid by otable.py
    circles   [x, y, radius, id, which]
    fins      [name, key, pivot, length, rest, up, down]: degrees as on the glass, 0 right, 90 down
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(os.path.dirname(HERE), "play")
W, H, ASPECT, BALL_R = 320, 640, 1.2, 8.0


def layout():
    return dict(
        sea=308, edge=[60, 260],                          # the waterline; at the surface, past these: the urchins, the crab
        walls=[
            ([(8, 306), (8, 4), (312, 4), (312, 306)], 1.5, ""),                       # the sky
            ([(8, 196), (44, 198)], 1.5, ""), ([(44, 198), (62, 205)], 2, ""),         # the arm's curl in front of the pelican's post
            ([(312, 110), (278, 114), (258, 126)], 1.5, ""), ([(248, 157), (262, 180)], 1.5, ""),      # the hut's roof; its side
            ([(262, 180), (312, 180)], 1.5, ""), ([(312, 197), (276, 198), (258, 205)], 2, ""),        # the pier's deck; the other arm's curl
            ([(8, 306), (40, 318), (46, 332), (34, 352), (22, 382), (16, 430), (14, 490), (20, 540)], 2, ""),      # rocks and urchins
            ([(312, 306), (280, 316), (270, 330), (278, 346), (296, 362), (306, 392), (308, 470), (304, 530), (312, 552)], 2, ""),     # sand and a crab
            ([(88, 494), (88, 432), (96, 425), (226, 425), (234, 432), (234, 494)], 2, "tv"),          # the television
            ([(161, 505), (120, 503), (88, 494)], 2, "boom"), ([(161, 505), (202, 503), (234, 494)], 2, "boom"),       # its loudspeaker, underneath
            ([(20, 540), (24, 547), (33, 549)], 2, ""), ([(81, 551), (97, 560), (104, 578), (118, 606)], 2, ""),       # the reef
            ([(33, 549), (38, 566), (77, 566), (81, 551)], 2, ""),                     # the clam, open
            ([(118, 606), (214, 606)], 2, "eye"), ([(214, 606), (226, 588), (240, 572), (312, 552)], 2, "boat"),
        ],
        circles=[(168, 82, 12, "gondola", None), (75, 62, 8, "gull", 0), (292, 101, 8, "gull", 1), (160, 198, 8, "gull", 2),
                 (-50, 100, 9, "thief", None), (33, 146, 13, "pelican", None), (33, 176, 25, "pelican", None),
                 (242, 142, 15, "boy", None), (296, 538, 10, "moray", None)],
        zones=[("clam", 34, 548, 80, 566)],
        movers=[("diver", 11, 1.5, [(108, 386), (140, 372), (184, 370), (218, 380), (186, 398), (142, 400)])],
        displays=[(104, 12), (96, 432)],
        fins=[("left", "left", (90, 324), 50, 8, 48, 60), ("right", "right", (230, 324), 50, 172, 48, 60),
              ("left2", "left", (62, 209), 46, 24, 54, 0), ("right2", "right", (258, 209), 46, 156, 54, 0),
              ("left3", "left", (70, 102), 38, 42, 66, 0), ("right3", "right", (266, 82), 38, 138, 66, 0),
              ("left4", "left", (17, 494), 50, -28, 0, 50), ("right4", "right", (305, 494), 50, 208, 0, 50)],
        # the places the rules put a ball
        wait=(74, 170), launch=(70, 158), gondola_in=(168, 82), gondola_out=(176, 100), pelican_out=(70, 154), boy_out=(200, 144),
        gold_out=(258, 556), clam_in=(57, 552), clam_out=(57, 540), rides=((84, 270), (236, 270)),
        # (how a ball is carried from one place to another is osim.py's ways())
        # what goes about
        # (the gulls are in three of twelve places, four apart, and hop all at once: what is seen is colours, surf/trial/trial.py places())
        gulls=dict(places=[(111, 105), (138, 105), (164, 105), (191, 105), (217, 105), (207, 120), (187, 139), (182, 164), (166, 175), (139, 175), (120, 156), (111, 132)], lap=10.0), pier=(284, 128),
        shoal=dict(y=436, far=180, by=70, sway=13), bottle_y=304, splat_x=158, splat_y=219,
        dunk=(78, 242), breath_y=352,
    )


def num(v):
    v = round(v * 10) / 10.0
    return int(v) if v == int(v) else v


def painter(L=None):
    """What export.js says, in its order and its form."""
    L = L or layout()
    walls = []
    for pts, r, name in L["walls"]:
        for a, b in zip(pts, pts[1:]):
            walls.append(dict(a=[num(v) for v in a], b=[num(v) for v in b], r=num(r), id=name))
    circles = []
    for x, y, r, name, n in L["circles"]:
        circles.append(dict(x=x, y=num(y), r=r, id=name))
        if n is not None:
            circles[-1]["n"] = n
    d = dict(sea=L["sea"], edge=L["edge"], walls=walls, circles=circles, hulls=[],
             zones=[dict(id=z[0], box=[num(v) for v in z[1:]]) for z in L["zones"]],
             movers=[dict(id=m[0], r=m[1], step=m[2], pts=[[num(v) for v in p] for p in m[3]]) for m in L["movers"]],
             displays=[list(p) for p in L["displays"]],
             fins=[dict(key=f[0], side=f[1], piv=[num(v) for v in f[2]], len=f[3], rest=num(f[4]), up=num(f[5]), down=num(f[6])) for f in L["fins"]])
    return json.dumps(d, indent=1)


def exported():
    """What the page's own export.js would write now: run on a copy, so nothing of the page's is touched."""
    code = ("const fs=require('fs'),w=fs.writeFileSync;let s='';fs.writeFileSync=(p,t)=>{s=t};require(%s);process.stdout.write(s)"
            % json.dumps(os.path.join(PLAY, "export.js")))
    return subprocess.run(["node", "-e", code], stdout=subprocess.PIPE, check=True).stdout.decode()


def main():
    p = os.path.join(PLAY, "layout.json")
    mine = painter()
    same = mine == exported()
    print("as the page's own export.js would write it now:", "identical" if same else "DIFFERENT")
    with open(p) as f:
        now = f.read()
    print("as layout.json lies there:", "identical" if mine == now else "different")
    if mine != now:
        a, b = json.loads(mine), json.loads(now)
        for k in a:
            if a[k] != b.get(k):
                print("  %s: the page has %s\n  %s  the file has %s" % (k, json.dumps(a[k]), " " * len(k), json.dumps(b.get(k))))
    if "--write" in sys.argv:
        with open(p, "w") as f:
            f.write(mine)
        print("written")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
