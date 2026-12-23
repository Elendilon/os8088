#!/usr/bin/env python3
"""RasterRoll's two load-bearing ideas, checked on the host before any code.

    python3 docs/plans/rasterroll/rasmodel.py            # every check, some 10 s
    python3 docs/plans/rasterroll/rasmodel.py windows    # one of: parallax judder
                                                         # windows budget
    python3 docs/plans/rasterroll/rasmodel.py demo OUT   # OUT.gif and OUT.png

Needs numpy and Pillow. It is a study beside a plan, not a build tool: nothing
in `make` runs it (docs/plans/RASTERROLL-PLAN.md sections 4 and 5).

1. PARALLAX BY PALETTE. A background painted once in the world, in indices that
   say WHERE IN ITS PATTERN a pixel is, is moved at any fraction of the camera's
   speed by rotating DAC entries alone. The check composes every frame twice -
   by the DAC, and by drawing the layer at its own offset - and compares pixels.

2. THREE DRIFTING WINDOWS. Front, back and clean are windows on the 64K plane
   that all move with the camera; a world pixel's address in a window never
   changes. The check keeps a real 65,536-byte plane through a random camera and
   asks, after every frame, that the new view is right, that the clean one is, and
   that nothing written touched the view still on the glass.
"""
import sys
import numpy as np

VW, VH, HUD = 320, 176, 24
RING = 65536


# --- 1. parallax by palette --------------------------------------------------
def world(w=1024, h=VH, seed=1):
    """-> index map, the colours that never move, and the moving signals.
    A signal: (base, N period, R row classes, speed as num/den, pattern RxNx3)."""
    rng = np.random.default_rng(seed)
    pal = np.zeros((256, 3), np.uint8)
    idx = np.zeros((h, w), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    # sky: 16 steps of a ramp, still
    for i in range(16):
        pal[1 + i] = (10 + i * 3, 8 + i * 2, 40 + i * 6)
    idx[:] = 1 + np.minimum(yy * 16 // h, 15)
    # far: stars. One signal of 32 entries carries every star there is
    far = np.zeros((1, 32, 3), np.uint8)
    far[0, 0] = (255, 255, 230); far[0, 11] = (150, 160, 220); far[0, 21] = (200, 170, 150)
    # (where a star is NOT lit the entry must be the sky's colour: one height
    #  band of the sky per signal, so stars stay in the top bands)
    star_rows = [r for r in range(4, 44, 5)]
    # mid: a colonnade, 4 row classes x 32
    mid = np.zeros((4, 32, 3), np.uint8)
    for r in range(4):
        for k in range(32):
            lit = [70, 95, 120, 100, 80, 60, 45, 35, 28, 24]
            v = lit[k] if k < 10 else 0
            sky = np.array([20 + 4 * r, 16 + 3 * r, 70 + 10 * r])
            mid[r, k] = (np.array([v * 0.8, v * 0.7, v * 1.1]) if v else sky).astype(np.uint8)
    # pattern cells are 2 px wide, so 32 entries make a 64 px period
    b_far, b_mid = 96, 128
    for r in star_rows:
        idx[r, :] = b_far + ((np.arange(w) // 2 + r * 7) % 32)
    top, bot = 60, 150
    rc = np.minimum((yy - top) * 4 // (bot - top), 3)
    m = (yy >= top) & (yy < bot)
    idx[m] = (b_mid + rc * 32 + (xx // 2) % 32)[m]
    sig = [(b_far, 32, 1, (1, 4), far, 2), (b_mid, 32, 4, (1, 2), mid, 2)]
    # foreground: ground, platforms and a few things that move by cycles
    pal[17:33] = [(40 + i * 9, 26 + i * 6, 20 + i * 3) for i in range(16)]
    g = yy >= 150
    idx[g] = (17 + ((xx * 3 + yy * 5) ^ (xx // 7)) % 10)[g]
    idx[150:153, :] = 33; pal[33] = (90, 190, 70)
    for px in range(40, w - 64, 128):
        y = (106, 126, 96, 116)[px // 128 % 4]
        idx[y:y + 8, px:px + 48] = (24 + (xx + yy) % 6)[y:y + 8, px:px + 48]
        idx[y, px:px + 48] = 33
        for c in range(3):                      # coins: four entries that turn
            cx, cy = px + 8 + c * 16, y - 9
            d = (xx - cx) ** 2 + (yy - cy) ** 2 < 14
            idx[d] = (40 + (xx - cx + 4) // 2 % 4)[d]
    for wx in range(312, w, 512):               # a fall: 8 entries, downwards
        idx[60:150, wx:wx + 14] = (48 + (yy + (xx // 3) * 3) // 2 % 8)[60:150, wx:wx + 14]
    idx = np.concatenate([idx[:, :512]] * (w // 512), axis=1)   # (it comes round)
    return idx, pal, sig


def dac(pal, sig, cam, t):
    p = pal.copy()
    n = 0
    for base, N, R, (a, b), pat, cell in sig:
        # the layer stands at cam*(1 - a/b) in the world
        sh = (cam * (b - a) // b) // cell
        for r in range(R):
            p[base + r * N:base + (r + 1) * N] = np.roll(pat[r], sh, axis=0)
        n += R * N
    coin = np.array([(120, 80, 10), (250, 210, 60), (255, 250, 190), (200, 140, 20)], np.uint8)
    fall = np.array([(40, 90 + i * 14, 200 + (i % 4) * 14) for i in range(8)], np.uint8)
    p[40:44] = np.roll(coin, t // 3, axis=0)
    p[48:56] = np.roll(fall, t, axis=0)
    return p, n


def true_parallax(idx, pal, sig, cam, t):
    """The same frame with each layer DRAWN at its own offset."""
    p, _ = dac(pal, [], cam, t)
    v = idx[:, cam:cam + VW]
    out = p[v]
    x = np.arange(VW)
    for base, N, R, (a, b), pat, cell in sig:
        lay = cam - (cam * (b - a) // b) // cell * cell     # layer's own scroll
        for r in range(R):
            m = (v >= base + r * N) & (v < base + (r + 1) * N)
            if base == 96:                                  # stars: a phase a row
                k = ((x + cam) // 2 + np.arange(VH)[:, None] * 7 - (cam - lay) // 2) % N
            else:
                k = np.broadcast_to(((x + lay) // cell) % N, v.shape)
            out[m] = pat[r][k[m]]
    return out


def check_parallax():
    idx, pal, sig = world()
    bad = frames = 0
    for cam in range(0, 700, 1):
        p, n = dac(pal, sig, cam, cam)
        a = p[idx[:, cam:cam + VW]]
        b = true_parallax(idx, pal, sig, cam, cam)
        bad += int((a != b).any(axis=2).sum()); frames += 1
    moved = np.isin(idx[:, :VW], np.arange(96, 256)).sum()
    print("parallax by palette: %d frames, %d wrong pixels; %d colours a frame "
          "move %d px of a %d px view" % (frames, bad, n, moved, VW * VH))
    assert bad == 0
    # the check can fail: a rotation one entry late must be caught
    p, _ = dac(pal, sig, 101, 0)
    p[128:160] = np.roll(p[128:160], 1, axis=0)
    assert (p[idx[:, 101:101 + VW]] != true_parallax(idx, pal, sig, 101, 0)).any()


def judder():
    """How evenly a layer moves ON THE GLASS: its largest step backwards and its
    spread of steps, by camera speed. A cell wider than a pixel is even only when
    the layer's slip against the world is whole cells a frame."""
    print("a layer's steps on the glass, px a frame (even = one number):")
    for cell in (1, 2):
        for a, b in ((1, 2), (1, 4)):
            o = []
            for v in range(1, 9):
                c = np.arange(0, 64 * v + 1, v)
                pos = (c * (b - a) // b) // cell * cell - c
                st = -np.diff(pos)
                o.append("%d:%s" % (v, st.min() if st.min() == st.max()
                                    else "%d..%d" % (st.min(), st.max())))
            print("  cell %d px, %d/%d speed   %s" % (cell, a, b, "  ".join(o)))


# --- 2. three drifting windows ----------------------------------------------
class Windows:
    """One plane of the ring. A cell is one address (4 px); a world cell's value
    is a hash of where it is, so a wrong one cannot look right."""
    COLS, ROWS = VW // 4 + 1, VH + 1

    def __init__(s, pitch, slot, base):
        s.P, s.slot, s.base = pitch, slot, base
        s.v = np.zeros(RING, np.uint32)
        s.rect = [None] * 3                      # what each window holds: (cx, cy)
        s.front = 0
        s.written = s.copied = 0
        s.top = 0

    def cells(s, w, cx, cy, c0=0, c1=None, r0=0, r1=None):
        c = np.arange(c0, s.COLS if c1 is None else c1) + cx
        r = np.arange(r0, s.ROWS if r1 is None else r1) + cy
        lin = s.base + w * s.slot * s.P + r[:, None] * s.P + c[None, :]
        s.top = max(s.top, int(lin.max()) + 1) if lin.size else s.top
        return lin % RING, (r[:, None] * 40503 + c[None, :] * 9973 + 7).astype(np.uint32)

    def strips(s, old, new):
        """New's cells that old has not: a block of columns and one of rows."""
        if old is None:
            return [(0, s.COLS, 0, s.ROWS)]
        dx, dy = new[0] - old[0], new[1] - old[1]
        if abs(dx) >= s.COLS or abs(dy) >= s.ROWS:
            return [(0, s.COLS, 0, s.ROWS)]
        o = []
        if dx: o.append((s.COLS - dx, s.COLS, 0, s.ROWS) if dx > 0 else (0, -dx, 0, s.ROWS))
        if dy: o.append((0, s.COLS, s.ROWS - dy, s.ROWS) if dy > 0 else (0, s.COLS, 0, -dy))
        return o

    def frame(s, cam):
        back = 1 - s.front
        fa, _ = s.cells(s.front, *s.rect[s.front]) if s.rect[s.front] else (np.zeros(0, int), 0)
        before = s.v[fa].copy()
        for c0, c1, r0, r1 in s.strips(s.rect[2], cam):     # RAM -> clean
            a, val = s.cells(2, *cam, c0, c1, r0, r1)
            s.v[a] = val; s.written += a.size
        for c0, c1, r0, r1 in s.strips(s.rect[back], cam):  # clean -> back
            a, _ = s.cells(back, *cam, c0, c1, r0, r1)
            b, _ = s.cells(2, *cam, c0, c1, r0, r1)
            s.v[a] = s.v[b]; s.copied += a.size
        s.rect[2] = s.rect[back] = cam
        ok = (s.v[fa] == before).all()
        for w in (back, 2):
            a, val = s.cells(w, *cam)
            ok = ok and (s.v[a] == val).all()
        s.front = back
        return ok


def drive(pitch, slot, base, vx, vy, xmax, ymax, frames, seed):
    """A camera that runs, stops, turns and falls, never past its caps."""
    rng = np.random.default_rng(seed)
    w = Windows(pitch, slot, base)
    x = y = 0
    dx = dy = 0
    for f in range(frames):
        if f % 13 == 0:
            dx = int(rng.integers(-vx, vx + 1)) if rng.random() < .6 else int(rng.choice([-vx, vx]))
            dy = 0 if rng.random() < .4 else int(rng.choice([-vy, vy]))
        x = min(max(x + dx, 0), xmax); y = min(max(y + dy, 0), ymax)
        if not w.frame((x // 4, y)):
            return False, f, w
    return True, frames, w


def least_slot(pitch, base, vx, vy, xmax, ymax):
    for slot in range(VH + vy - 2, VH + 80):
        if all(drive(pitch, slot, base, vx, vy, xmax, ymax, 400, s)[0] for s in range(3)):
            return slot


def check_windows():
    P = 84
    base = HUD * P
    print("windows, pitch %d addresses, view %dx%d and a %d-line HUD at 0:" % (P, VW, VH, HUD))
    for vy in (8, 12, 16):
        n = least_slot(P, base, 16, vy, 1500, 60)
        print("  %2d lines a frame: least slot %d rows (view %d + %d)" % (vy, n, VH + 1, n - VH - 1))
    slot = 194
    room = RING - base - 3 * slot * P
    for width in (4096, 8192, 16384):
        ymax = (room - (width - VW) // 4) // P
        ok, f, w = drive(P, slot, base, 16, 16, width - VW, ymax, 3000, 9)
        assert ok and w.top <= RING, (ok, f, w.top)
        print("  split HUD, slot %d: a level %5d px long may be %d lines tall "
              "(3000 frames, top address %d)" % (slot, width, ymax + VH, w.top))
    # no HUD at 0: the ring wraps, and a level has no size
    ok, f, w = drive(P, slot, 0, 16, 16, 60000, 4000, 5000, 3)
    assert ok
    print("  no split, the ring wraps: 5000 frames through a 60,320 x 4,176 level, "
          "%d turns of the ring" % (w.top // RING))
    # the check can fail: a slot too short is caught
    assert not drive(P, VH + 2, base, 16, 12, 4000, 60, 700, 0)[0]


# --- 3. the frame's arithmetic ----------------------------------------------
MOVSB, LATCH, RAMW = 1.224, 2.133, 0.330     # us: VIDBENCH-PVGA286-2026-10-08
SLICE = 1.227                                # us a byte in a run, ditto
FRAME = 1e6 / 70.07


def budget():
    """[estimate]: measured unit costs times counted bytes, and the overheads
    guessed at the right. A probe replaces it."""
    row = 1.5                                # us a row or a run of loop [guess]
    erase = lambda w, h: (w // 4 + 1) * h * LATCH + h * row
    draw = lambda px, h: px * SLICE + 4 * h * row
    def scroll(px):                          # a frame's columns, 4 px each
        c = px / 4
        return c * VH * (4 * (MOVSB + 1.0)) + c * 2 / 2 * VH * (LATCH + 1.0)
    rows = [("scroll, 4 px a frame (140 px/s)", scroll(4)),
            ("scroll, 8 px a frame (280 px/s)", scroll(8)),
            ("hero, 24x32, 480 px opaque", erase(24, 32) + draw(480, 32)),
            ("one enemy, 16x24, 250 px", erase(16, 24) + draw(250, 24)),
            ("one shot or pickup, 8x8, 40 px", erase(8, 8) + draw(40, 8)),
            ("a view redrawn from RAM", VW * VH * MOVSB),
            ("a view copied by the latches", VW * VH / 4 * LATCH)]
    for n, us in rows:
        print("  %-36s %6.2f ms" % (n, us / 1000))
    t = scroll(8) + rows[2][1] + 8 * rows[3][1] + 8 * rows[4][1]
    print("  8 px scroll, hero, 8 enemies, 8 shots: %.1f ms drawing, of %.1f at "
          "35 fps (%.1f at 70)" % (t / 1000, 2 * FRAME / 1000, FRAME / 1000))


def demo(out):
    # (8 px a frame: both layers slip whole cells, so both move evenly)
    from PIL import Image
    idx, pal, sig = world()
    ims = []
    for f in range(64):                      # 512 px: all of it comes round
        cam = f * 8
        p, _ = dac(pal, sig, cam, f)
        im = Image.fromarray(idx[:, cam:cam + VW].copy(), "P")
        im.putpalette(p.tobytes())
        ims.append(im.convert("RGB").quantize(128, dither=0))
    ims[0].save(out + ".gif", save_all=True, append_images=ims[1:], duration=30, loop=0)
    a = [Image.fromarray(dac(pal, sig, c, 0)[0][idx[:, c:c + VW]]) for c in (0, 32)]
    raw = pal.copy()
    rng = np.random.default_rng(5)
    raw[96:256] = rng.integers(40, 255, (160, 3))
    a.append(Image.fromarray(raw[idx[:, 0:VW]]))
    sheet = Image.new("RGB", (VW * 3 + 16, VH), (255, 255, 255))
    for i, im in enumerate(a):
        sheet.paste(im, (i * (VW + 8), 0))
    sheet.save(out + ".png")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["demo"]:
        demo(a[1])
    else:
        for n, f in (("parallax", check_parallax), ("judder", judder),
                     ("windows", check_windows), ("budget", budget)):
            if not a or n in a:
                f()
