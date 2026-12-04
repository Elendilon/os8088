# The WORLD-GRID trial of PIN (PIN.md section 11): the table laid in floor rects, long axis along +y, drawn by
# the picture job to compare with the screen-square boxes.  Not the course; kept for the record.
#   python3 grid_trial.py  -> build/bzproto/pinw/crop.png (grid-trial.png here is that picture)
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "protos"))
from protokit import Proto
O = 12
class PP(Proto):
    def floor(self, sec, x0, y0, x1, y1, z, note=""): Proto.floor(self, sec, x0+O, y0+O, x1+O, y1+O, z, note)
    def wall(self, x0, y0, x1, y1, z, **k): Proto.wall(self, x0+O, y0+O, x1+O, y1+O, z, **k)
    def bumper(self, x, y): Proto.bumper(self, x+O, y+O)
    def seesaw(self, x0, y0, x1, y1, *a, **k): Proto.seesaw(self, x0+O, y0+O, x1+O, y1+O, *a, **k)
    def clock(self, x, y, *a, **k): Proto.clock(self, x+O, y+O, *a, **k)
p = PP("PINW", "Pinball Grid", "MEDIUM", "grid test", ["steel", "rubber"], palette="1")
F, L, R, G, GL = (120, 200, 230), (230, 200, 120), (220, 140, 220), (240, 240, 250), (150, 110, 200)
# table: x 0..11 across, y 0..30 down (head at y 0, up-right on the screen)
p.wall(-2, -4, 13, -2, 16, col=GL, note="backglass")
p.floor("G", 0, -2, 10, 2, 10.5, "gallery")
p.wall(10, -2, 13, 2, 11.5, col=GL)
p.wall(-2, -2, 0, 31, 8.5, col=GL, note="left cabinet side")
p.wall(12, 2, 13, 31, 7.5, col=GL, note="right side")
p.floor("F", 0, 2, 12, 4, 6.5, "arch band")
p.wall(11, 2, 12, 3, 7.5, bounce=True)
p.floor("L", 10, 4, 12, 28, 6.5, "plunger lane")
p.wall(9, 6, 10, 28, 7.5, col=GL, note="lane rail")
for x in (1, 3, 5, 7):
    p.floor("F", x, 4, x + 1, 7, 6, "lane")
for x in (0, 2, 4, 6, 8):
    p.wall(x, 4, x + 1, 7, 7, col=GL)
p.floor("F", 0, 7, 9, 18, 5.5, "bumper tier")
p.floor("F", 0, 18, 9, 23, 5, "slings tier")
for (x, y) in ((4, 9), (2, 12), (6, 12)):
    p.bumper(x, y)
p.wall(1, 19, 2, 21, 6, bounce=True); p.wall(7, 19, 8, 21, 6, bounce=True)
p.floor("F", 0, 23, 9, 24, 5)
p.seesaw(0, 24, 4, 25, "x", 4, rest="+", period=256, flat=16)
p.seesaw(5, 24, 9, 25, "x", 4, rest="-", period=256, flat=16)
p.floor("F", 4, 24, 5, 25, 3.5)
p.wall(0, 26, 10, 29, 2, col=GL, note="apron")
p.wall(10, 28, 12, 29, 7.5, col=GL)
p.start = (10+O, 26+O)
p.exit("J")
p.clock(11, 27, 6.5, "s")
p.route = [(x+O, y+O) for x, y in [(10.5, 26.5), (10.5, 3.5), (4.5, 3.5), (4.5, 20.5)]]
import os, tempfile
p.build(here=tempfile.mkdtemp())
