#!/usr/bin/env python3
"""Grey-box sums for three of the SUPERCELL designs (FLOPPY-FLIPPER-SUPERCELL.md, section 10). NOT the game's physics: ../xmas/hooks.py's
ball, capsule flippers and player, on an ordinary pair of flippers under a wide open table. "Is this worth painting", not "is this fun".
    python3 hooks.py bang | funnel [one case] | wheel [one radius]"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "xmas"))
from hooks import A, DT, G, R, VMAX, Flip, bump, wall  # noqa: E402

PLACES = (70, 115, 160, 205, 250)


def play(seconds, seed, miss=0.045, funnel=None, wheel=None, gap=19.0):
    """funnel: (seconds at each place, up speed, down speed). wheel: radius of a solid round thing at (160, 300). Returns a dict of what happened."""
    rng = random.Random(seed)
    ln = (100 - gap - 10) / 2 / math.cos(math.radians(24))
    fl = [Flip(110, 578, ln, 24, -28, "l"), Flip(210, 578, ln, 156, 208, "r")]
    walls = [(14, 0, 14, 510 * A), (306, 0, 306, 510 * A), (14, 510 * A, 106, 572 * A), (306, 510 * A, 214, 572 * A), (14, 60 * A, 90, 0), (306, 60 * A, 230, 0), (14, 0, 306, 0)]
    bs = [(100, 110, 14), (160, 80, 14), (220, 110, 14)]
    b = [rng.uniform(60, 260), 40.0, rng.uniform(-60, 60), 0.0]
    hold, due = {"l": 0.0, "r": 0.0}, {"l": None, "r": None}
    t, lost, hits, up, down, rim, low, last = 0.0, 0, [], 0, 0, 0, 0.0, -9
    side = b[0] < 160
    mark = (0.0, 0.0, 0.0)
    while t < seconds:
        t += DT
        b[3] += G * DT
        v = math.hypot(b[2], b[3])
        if v > VMAX:
            b[2] *= VMAX / v
            b[3] *= VMAX / v
        b[0] += b[2] * DT
        b[1] += b[3] * DT
        for q in fl:
            ux, uy = math.cos(q.rest), math.sin(q.rest)
            dx, dy = b[0] - q.x, b[1] - q.y
            u, n = dx * ux + dy * uy, abs(-dx * uy + dy * ux)
            if q.l * 0.45 < u < q.l + 6 and n < R + q.r + 4 and due[q.key] is None and t > hold[q.key] and b[3] > -60:
                due[q.key] = t + max(0, rng.gauss(0.03, miss))
        for k in due:
            if due[k] is not None and t >= due[k]:
                hold[k], due[k] = t + 0.16, None
                hits.append(t)
        for q in fl:
            q.move(t < hold[q.key])
            q.hit(b)
        for w in walls:
            wall(b, w)
        for c in bs:
            bump(b, c, 130)
        if funnel:
            x = PLACES[[0, 1, 2, 3, 4, 3, 2, 1][int(t / funnel[0]) % 8]]
            dx, dy = b[0] - x, b[1] - 372 * A
            if math.hypot(dx, dy) < R + (funnel[3] if len(funnel) > 3 else 12) and t - last > 0.3:
                last = t
                if dx >= 0:
                    up += 1
                    b[2], b[3] = rng.uniform(40, 160), -funnel[1]
                else:
                    down += 1
                    b[2], b[3] = -rng.uniform(40, 160), funnel[2]
        if wheel:
            dx, dy = b[0] - 160, b[1] - 300 * A
            d = math.hypot(dx, dy) or 1e-6
            if d < wheel + R:
                nx, ny = dx / d, dy / d
                b[0], b[1] = 160 + nx * (wheel + R), 300 * A + ny * (wheel + R)
                vn = b[2] * nx + b[3] * ny
                if vn < 0:
                    if t - last > 0.25:
                        rim += 1
                    last = t
                    b[2] -= 1.6 * vn * nx
                    b[3] -= 1.6 * vn * ny
        low += DT * (b[1] / A > 400)
        if t - mark[0] >= 2:
            if math.hypot(b[0] - mark[1], b[1] - mark[2]) < 6:
                b[2] += rng.choice((-90, 90))
                b[3] -= 60
            mark = (t, b[0], b[1])
        if b[1] / A > 625:
            lost += 1
            b = [rng.uniform(60, 260), 40.0, rng.uniform(-60, 60), 0.0]
    del side
    return dict(t=t, lost=lost, hits=hits, up=up, down=down, rim=rim, low=low / t)


def bang():
    hits, total = [], 0
    for s in range(12):
        r = play(300, s)
        hits.append(r["hits"])
        total += r["t"]
    n = sum(map(len, hits))
    print("a flip every %.1f s" % (total / n))
    rng = random.Random(5)
    for w in (8, 7, 6, 5, 4, 3, 2, 1):
        ok = many = 0
        for _ in range(6000):
            h = hits[rng.randrange(len(hits))]
            t = rng.uniform(5, 280)
            k = sum(t + 0.25 < q < t + w - 0.55 for q in h)          # a quarter second to see it; half a second for the ball to get there
            ok += k > 0
            many += k
        print("  %d s to the thunder: a flip that could still make it in %3d of 100, %.1f of them" % (w, round(ok / 60), many / 6000))


def funnel():
    for name, f in (("no funnel", None), ("walks every 3 s", (3, 560, 420)), ("every 6 s", (6, 560, 420)), ("throws down harder", (3, 560, 700)), ("foot 40 across", (3, 560, 420, 20)), ("foot 60 across", (3, 560, 420, 30))):
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        rs = [play(300, s, funnel=f) for s in range(16)]
        t, lost = sum(r["t"] for r in rs), sum(r["lost"] for r in rs)
        u, d = sum(r["up"] for r in rs), sum(r["down"] for r in rs)
        print("  %-20s a ball lasts %4.1f s; met every %4.1f s, up %d, down %d" % (name, t / lost, t / max(1, u + d), u, d))


def wheel():
    for r in (0, 60, 75, 85, 95):
        if len(sys.argv) > 2 and int(sys.argv[2]) != r:
            continue
        rs = [play(300, s, wheel=r) for s in range(16)]
        t, lost = sum(q["t"] for q in rs), sum(q["lost"] for q in rs)
        k = sum(q["rim"] for q in rs)
        print("  radius %2d: a ball lasts %4.1f s, the rim is hit every %4.1f s, below line 400 for %d in 100" % (r, t / lost, t / max(1, k), 100 * sum(q["low"] for q in rs) / len(rs)))


if __name__ == "__main__":
    dict(bang=bang, funnel=funnel, wheel=wheel)[sys.argv[1]]()
