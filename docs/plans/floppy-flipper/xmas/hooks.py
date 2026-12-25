#!/usr/bin/env python3
"""Grey-box sums for two of the Christmas designs (FLOPPY-FLIPPER-CHRISTMAS.md, section 11). NOT the game's physics: a ball of 8, the
model's gravity (306) and top speed (860), capsule flippers, walls that bounce 0.45, a player who is a little out. It answers "is
this worth painting", not "is this fun".
    python3 hooks.py tree | snow | sprouts"""
import math
import random
import sys

G, VMAX, R, DT, A = 306.0, 860.0, 8.0, 1 / 300, 1.2


class Flip:
    def __init__(s, x, line, ln, rest, up, key, w=15.0, r=5.0):
        s.x, s.y, s.l, s.rest, s.up, s.key, s.w, s.r = x, line * A, ln, math.radians(rest), math.radians(up), key, w, r
        s.a, s.v = s.rest, 0.0

    def move(s, held):
        to = s.up if held else s.rest
        d = to - s.a
        st = math.copysign(min(abs(d), (s.w if held else s.w * 0.6) * DT), d)
        s.a += st
        s.v = st / DT

    def hit(s, b):
        ux, uy = math.cos(s.a), math.sin(s.a)
        dx, dy = b[0] - s.x, b[1] - s.y
        u = max(0, min(s.l, dx * ux + dy * uy))
        nx, ny = dx - u * ux, dy - u * uy
        d = math.hypot(nx, ny) or 1e-6
        if d >= R + s.r:
            return False
        nx, ny = nx / d, ny / d
        b[0] += nx * (R + s.r - d)
        b[1] += ny * (R + s.r - d)
        sx, sy = -uy * u * s.v, ux * u * s.v                          # the surface's own speed
        vn = (b[2] - sx) * nx + (b[3] - sy) * ny
        if vn < 0:
            e = 0.35 if abs(vn) > 40 else 0
            b[2] -= (1 + e) * vn * nx
            b[3] -= (1 + e) * vn * ny
        return True


def wall(b, w, e=0.45):
    x0, y0, x1, y1 = w
    vx, vy = x1 - x0, y1 - y0
    f = max(0, min(1, ((b[0] - x0) * vx + (b[1] - y0) * vy) / (vx * vx + vy * vy)))
    nx, ny = b[0] - x0 - f * vx, b[1] - y0 - f * vy
    d = math.hypot(nx, ny) or 1e-6
    if d >= R:
        return
    nx, ny = nx / d, ny / d
    b[0] += nx * (R - d)
    b[1] += ny * (R - d)
    vn = b[2] * nx + b[3] * ny
    if vn < 0:
        q = 1 + (e if vn < -40 else 0)
        b[2] -= q * vn * nx
        b[3] -= q * vn * ny


def bump(b, c, kick):
    d = math.hypot(b[0] - c[0], b[1] - c[1] * A) or 1e-6
    if d < R + c[2]:
        nx, ny = (b[0] - c[0]) / d, (b[1] - c[1] * A) / d
        b[0] += nx * (R + c[2] - d)
        b[1] += ny * (R + c[2] - d)
        vn = b[2] * nx + b[3] * ny
        if vn < 0:
            b[2] -= 1.45 * vn * nx
            b[3] -= 1.45 * vn * ny
        b[2] += kick * nx
        b[3] += kick * ny


def tree(gap, tiers=True):
    """The boughs hinge at the trunk. gap: true units between a resting tip's end and the sideboard."""
    f = []
    rows = [(540, 58, 14), (366, 64, 12), (262, 56, 11), (158, 46, 10)] if tiers else [(540, 58, 14)]
    for ln, l_, o in rows:
        f += [Flip(160 - o, ln, l_, 156, 208, "l"), Flip(160 + o, ln, l_, 24, -28, "r")]
    tip = 146 - 58 * math.cos(math.radians(24)) - 5
    e = tip - gap                                                     # the sideboard's end
    w = [(14, 0, 14, 480 * A), (306, 0, 306, 480 * A), (14, 480 * A, e, 552 * A), (306, 480 * A, 320 - e, 552 * A), (14, 0, 306, 0),
         (14, 0, 14, 1)]
    for ln, l_, o in rows:                                            # a pointed cap over each pair of hinges: without it a ball balances there
        w += [(160 - o, ln * A - 5, 160 + 2 * (ln % 3 - 1), ln * A - 24), (160 + o, ln * A - 5, 160 + 2 * (ln % 3 - 1), ln * A - 24)]
    return f, w, [(62, 296, 9), (92, 306, 9), (40, 320, 9), (262, 126, 9)]


def usual(gap=19.0):
    """The same room with an ordinary pair at the bottom and one flipper up the table, for comparison."""
    d = (100 - gap - 10) / 2 / math.cos(math.radians(24))
    f = [Flip(110, 578, d, 24, -28, "l"), Flip(210, 578, d, 156, 208, "r"), Flip(300, 300, 50, 150, 205, "r")]
    w = [(14, 0, 14, 510 * A), (306, 0, 306, 510 * A), (14, 510 * A, 106, 572 * A), (306, 510 * A, 214, 572 * A), (14, 0, 306, 0)]
    return f, w, [(100, 160, 14), (160, 130, 14), (210, 180, 14), (90, 330, 9)]


def play(table, seconds, seed, miss, foot):
    """miss: the player's timing error, seconds (1 s.d.). Returns lives, the share of time with > 1.5 s since a flipper or bumper, reaches."""
    rng = random.Random(seed)
    fl, walls, bs = table
    t, lost, idle, last, reach, tops = 0.0, 0, 0.0, 0.0, 700.0, []
    still, mark = 0, (0.0, 0.0, 0.0)
    b = [rng.uniform(60, 260), 40.0, rng.uniform(-60, 60), 0.0]
    hold = {"l": 0.0, "r": 0.0}
    due = {"l": None, "r": None}
    while t < seconds:
        t += DT
        b[3] += G * DT
        v = math.hypot(b[2], b[3])
        if v > VMAX:
            b[2] *= VMAX / v
            b[3] *= VMAX / v
        b[0] += b[2] * DT
        b[1] += b[3] * DT
        for q in fl:                                                  # the player: aims to flip when the ball is well out along one
            ux, uy = math.cos(q.rest), math.sin(q.rest)
            dx, dy = b[0] - q.x, b[1] - q.y
            u, n = dx * ux + dy * uy, abs(-dx * uy + dy * ux)
            if q.l * 0.55 < u < q.l + 6 and n < R + q.r + 4 and due[q.key] is None and t > hold[q.key] and b[3] > -60:
                due[q.key] = t + max(0, rng.gauss(0.03, miss))
        for k in due:
            if due[k] is not None and t >= due[k]:
                hold[k], due[k] = t + 0.16, None
        touched = False
        for q in fl:
            q.move(t < hold[q.key])
            if q.hit(b):
                touched = True
        for w in walls:
            wall(b, w)
        for c in bs:
            x = b[2]
            bump(b, c, 130)
            touched |= x != b[2]
        if touched:
            if t - last > 1.5:
                idle += t - last
            last = t
            if b[1] / A > 420 and reach < 420:
                tops.append(reach)
                reach = 700.0
        reach = min(reach, b[1] / A)
        if t - mark[0] >= 2:                                          # standing still: nudged on, and counted
            if math.hypot(b[0] - mark[1], b[1] - mark[2]) < 6:
                still += 2
                b[2] += rng.choice((-90, 90))
                b[3] -= 60
            mark = (t, b[0], b[1])
        if b[1] / A > foot:
            lost += 1
            tops.append(reach)
            reach = 700.0
            b = [rng.uniform(60, 260), 40.0, rng.uniform(-60, 60), 0.0]
            last = t
    return seconds / max(1, lost), idle / seconds, tops, still / seconds


TABLES = {"ordinary pair, gap 19": lambda: usual(19), "tree, side gaps 34": lambda: tree(34), "tree, side gaps 24": lambda: tree(24),
          "tree, side gaps 19": lambda: tree(19), "tree, 19, bottom boughs only": lambda: tree(19, False)}


def one(q):
    return play(TABLES[q[0]](), 100, q[2], q[1], 610)


def main_tree():
    from multiprocessing import Pool
    n = 8
    jobs = [(k, m, s) for m in (0.015, 0.045) for k in TABLES for s in range(n)]
    with Pool(3) as p:
        res = p.map(one, jobs, chunksize=2)
    for i in range(0, len(jobs), n):
        q = res[i:i + n]
        tops = [y for r in q for y in r[2]]
        tier = [100 * sum(y < k for y in tops) // max(1, len(tops)) for k in (420, 310, 205, 100)]
        print("%-29s %2d ms out: a ball lasts %5.1f s; %2.0f%% of it untouched for over 1.5 s, %2.0f%% standing; its trips up pass 420 %d%%, 310 %d%%, 205 %d%%, 100 %d%%"
              % (jobs[i][0], jobs[i][1] * 1000, n * 100 / max(1, sum(100 / r[0] for r in q)), 100 * sum(r[1] for r in q) / n, 100 * sum(r[3] for r in q) / n, *tier))
    straw, oval, period = 40, 2 * (250 + 30), 6.0
    print("the train: straw %d of a %d oval, %.0f s round: a ball lost at no particular time is caught %d times in 100. Standing 1.5 s under each"
          " drain: %d in 100" % (straw, oval, period, 100 * (straw + 8) / oval, 100 * ((straw + 8) / oval * period + 1.5) / (period + 3)))


def main_snow():
    # growth by yards rolled, melting by the clock. sizes are ACROSS
    sizes = [10, 16, 24, 34]
    run = 900.0                                                       # the groomed S, true units
    for v in (110, 160):
        print("the run, %d units at %d a second: %.1f s" % (run, v, run / v))
    for need in (260, 340, 420):
        k = int(run // need)
        print("  one size every %d units of snow: a snowball leaves the run %s, a marble %s"
              % (need, sizes[min(3, 1 + k)], sizes[min(3, k)]))
    for per in (3.0, 4.0, 5.0):
        print("  a size lost every %.0f s indoors (half that by the fire, a third of the time there): from the door, lump-proof for %.1f s, puddle at %.1f s"
              % (per, 2 * per / (1 + 1 / 3), 4 * per / (1 + 1 / 3)))
    print("how far up a good flip sends each (speed at the paw 700 for the 16; the paw gives up speed to weight as 1/(1+m/6)):")
    m16 = 1.0
    for d in sizes:
        m = (d / 16) ** 3
        v = min(VMAX, 700 * (1 + m16 / 6) / (1 + m / 6))
        h = v * v / 2 / G / A
        print("  %2d across: weight %4.1f, leaves at %3.0f, rises %3.0f lines: from the paws at 575 to line %d" % (d, m, v, h, max(0, 575 - h)))


def main_sprouts():
    rng = random.Random(1)
    print("a head is down 3 s and up 2 s, by turns, +-40%. A shot takes 0.5 to 1.2 s to arrive.")
    for think in (0, 1):
        ok, n = 0, 40000
        for _ in range(n):
            t, up, seq = 0, False, []
            while t < 40:
                d = (2 if up else 3) * rng.uniform(0.6, 1.4)
                seq.append((t, t + d, up))
                t += d
                up = not up
            s = rng.uniform(5, 25)
            if think:                                                 # shoots only once the head has just gone down
                s = next(a for a, b, u in seq if a >= s and not u) + rng.uniform(0.1, 0.5)
            a = s + rng.uniform(0.5, 1.2)
            ok += not next(u for p, q, u in seq if p <= a < q)
        print("  %s: %d in 100 go unseen" % ("waits for the head to go down" if think else "shoots at any time", 100 * ok // n))


if __name__ == "__main__":
    dict(tree=main_tree, snow=main_snow, sprouts=main_sprouts)[sys.argv[1]]()
