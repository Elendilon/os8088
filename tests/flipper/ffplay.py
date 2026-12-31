#!/usr/bin/env python3
"""Floppy Flipper AS IT IS PLAYED: what a player feels, worst first (FLIPPER-SPEC 123).

    python3 tests/flipper/ffplay.py [TABLE ...] [vga|cga|herc ...] [--every] [--seeds 1,2] [--secs N] [--jobs 2]
    TABLE     eh k640 esc ways (all four)
    --card    the cards again, with commas; all three
    --machine another machine with that card in it, by MartyPC's name (a VGA that charges its wait states)
    --every   the ball at every refresh (the game's own choice at 4.77 MHz is half)
    --waits C the VGA whose wait states are charged: oti037c (6 clocks a byte, the slow end), pvga1a (2, measured on a real one) ...
    --no-waits a VGA that holds the bus for nothing, as every VGA figure of MartyPC's was before (a floor)
    --speaker the machine without a Sound Blaster: the music is the PC speaker's
    --secs    stop a game that is not over by then (guest seconds)
    --more    the ten worst moments, for one table on one card (always there when one run is asked for)
    --break N the engine made N clocks longer an image a flipper strikes in (--break-all: every image), to see this say so
    --where   where the CPU was, every 997 clocks: a usual frame's routines beside those of one late in a flip
    --proof   the same game with nothing logged: is the guest's memory the same?
    --bars    exit 1 when a table is under a bar
    --between  exit 1 when a stroke goes from one end to the other with no picture between, up or down, or its end is never shown (the owner's rule)
    --longest N  exit 1 when an image of play stood longer than N refreshes (two is an image's; a whole store written at once was six)
    --raised  exit 1 when a flipper in the view does not rise for a Shift, or more than two images behind the first

The engine that SHIPS, launched from its window, with the settings it launches with: a game from the
first ball to the last. The keys go through the emulated keyboard at moments the engine does not
choose, from a bot that reads the ball's place 60 times a second and plays as a person does: it
flips a ball that is on a flipper or about to be, taps or holds, raises a flipper early and cradles the ball,
lets it down and flips again, uses both sides, nudges, misses, and presses the table's own key.

Every image is recorded as it is presented, with what the game was doing, by breakpoints the EMULATOR logs and
resumes itself (tools/martypc/debug_server.rs, `log` and `peek`): the guest runs the code that ships and no clock of
it is spent on being measured. --proof holds that to the bit.

WHAT IS REPORTED, and none of it a mean alone:
  late      a frame that took a third refresh or more. In the third of a second from a flip or a strike, and
            elsewhere: that is where the player looks
  flips     flips and strikes with a late frame in that third of a second
  gap, run  the longest time one picture stood, ms; the most late frames running
  second    the worst second's speed: the model's clock over the real one. 1.00 is full speed, less is slow motion;
            and the share of the seconds under 0.95
  key       from the key going down to the present that shows its flipper moved, ms, the middle one and the worst
"""
import argparse
import gzip
import json
import math
import multiprocessing as mp
import os
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
B = Path(os.environ.get("FF_BUILD") or ROOT / "build")
OUT = B / "flipper" / "ffplay"
PLANS = ROOT / "docs/plans/floppy-flipper"
HZ = 4772727

# a table: its floppy, its own code's map, its flippers (None: ffk2.py has 640K's)
TABLES = {"eh": ("event360.img", "ffeh", "sim/eh.table.json", "Event Horizon"),
          "k640": ("640k-360.img", "ffk640", None, "640K"),
          "esc": ("escape-t720.img", "ffesc", "esc/escapement.table.json", "ESCAPEMENT"),
          "ways": (None, "ffoc", "surf/model/eightways.table.json", "EIGHT WAYS")}
CARDS = ("vga", "cga", "herc")
RATE = {"vga": 140, "cga": 120, "herc": 100}
# The machines have a Sound Blaster unless --speaker: music on an AdLib costs a frame more than the speaker's, and a game is
# played with it. The VGA is an OTI-037C that holds the bus 6 clocks for every byte of its memory (86Box's figure for that
# chip, measured on no card: the slow end; a PVGA1A is 2, measured on a real 5150: --waits pvga1a), and --no-waits is upstream's, which holds it for none. (esc's floppy is a 720KB one)
MACHINES = {(True, False): {"vga": "os8088_xt_vga_sb_oti037c", "cga": "os8088_5150_sb_gla", "herc": "os8088_5150_herc_sb_gla"},
            (True, True): {"vga": "os8088_xt_vga_sb_720b_oti037c", "cga": "os8088_5150_cga_sb_720b_gla", "herc": "os8088_5150_herc_sb_720_gla"},
            (False, False): {"vga": "os8088_xt_vga_oti037c", "cga": "os8088_5150_cga_gla", "herc": "os8088_5150_herc_gla"},
            (False, True): {"vga": "os8088_xt_vga_720b_oti037c", "cga": "os8088_5150_cga_720b_gla", "herc": "os8088_5150_herc_720_gla"}}

# THE BARS, and why (FLIPPER-SPEC 123.3)
BARS = [("flips", "late in a flip", "%d of 100 flips have a late frame", 20, "one flip in five: more, and a player calls the flippers sticky"),
        ("gap", "longest gap", "%d ms", 60, "one picture for longer than this is seen as a stop"),
        ("run", "late running", "%d", 2, "three late running is a tenth of a second and more of slow motion"),
        ("slow", "seconds under 0.95", "%.1f%%", 3.0, "a lurch a half minute"),
        ("second", "worst second", "%.2f", 0.90, "a tenth slow is seen by whoever knows the game"),
        ("key", "key, worst", "%d ms", 90, "a touch and its answer are one thing up to about here"),
        ("up0", "strokes up with nothing between", "%d%%", 0, "THE OWNER'S RULE: a stroke shows three positions at the least, and no saving may drop one (FLIPPER-SPEC 123.9)"),
        ("down0", "strokes down with nothing between", "%d%%", 0, "the same, on its way home")]

SEG = {"keys": "keys", "step": "steps", "cam": "camera", "pose": "poses", "r_props": "props", "rows": "rows", "disp": "display", "comp": "compose",
       "mid": "(wait)", "mrise": "palette, wheel", "dlate": "display, late", "dlate1": "rows ahead", "wait": "(wait)", "flip": "colours",
       "ballw": "ball, poses", "end": "frame's end", "out": "sound", "frame": "keys"}


def flippers(table):
    js = TABLES[table][2]
    if js:
        fl = json.loads((PLANS / js).read_text())["flippers"]
        if any("swing" not in f for f in fl):
            import fftable as T
            fl = [dict(f, swing=z) for f, z in zip(fl, T.simmods()[0].build_constants(140)["SWING"])]
        return fl
    import ffk2
    return ffk2.T.simmods()[1]["flippers"]


class Bot:
    """A player: reads the ball's place, says which keys are down. Its chance is its seed's."""

    def __init__(self, table, fl, seed):
        self.table, self.fl, self.r = table, fl, random.Random("%s %d" % (table, seed))
        self.t = 0.0
        self.till = {}                            # key -> when it comes up
        self.plan = [None] * len(fl)              # what is meant with the ball at a flipper
        self.seen = [0.0] * len(fl)
        self.moved, self.at = 0.0, (0, 0)
        self.tries, self.next_own, self.next_nudge = 0, 3.0, 5.0
        self.n = dict(tap=0, hold=0, cradle=0, both=0, miss=0, plunge=0, nudge=0, own=0)

    def press(self, key, secs):
        self.till[key] = max(self.till.get(key, 0), self.t + secs)

    def near(self, i, s):
        """-> (how far along flipper i the ball is, 0 to 1; its height over the face now, and in four steps)"""
        f = self.fl[i]
        a = (f["rest"] + f["dir"] * f.get("home", 0)) * 2 * math.pi / 1024
        ux, uy = math.cos(a), math.sin(a)
        out = []
        for k in (0, 5):
            x, y = (s["x"] + k * s["vx"] - f["px"]) / 256, (s["y"] + k * s["vy"] - f["py"]) / 256
            d = (x * ux + y * uy) * 256 / f["len"]
            r = (f["rb"] + (f["rt"] - f["rb"]) * min(max(d, 0), 1)) / 256
            out += [d, abs(x * uy - y * ux) - r]
        return out[0], out[1], out[3]

    def keys(self, dt, s):
        """dt: seconds since the last look. s: the guest's words. -> the keys that are down"""
        self.t += dt
        t, r = self.t, self.r
        x, y = s["x"] / 256, s["y"] / 256
        play = s["state"] == 0
        if abs(x - self.at[0]) + abs(y - self.at[1]) > 6:
            self.at, self.moved, self.tries = (x, y), t, self.tries if t - self.moved < 2 else 0
        busy = False
        for i, f in enumerate(self.fl):
            key = "ShiftLeft" if f["key"] == "L" else "ShiftRight"
            if not s["on"] >> i & 1:
                continue
            d, h, h4 = self.near(i, s)
            if not play or not (-.1 < d < 1.25 and h < 40):
                if t - self.seen[i] > .3:
                    self.plan[i] = None
                continue
            self.seen[i] = t
            p = self.plan[i]
            if p is None:                         # (what a person decides as it comes)
                k = r.choices(["tap", "hold", "cradle", "both", "miss"], [46, 14, 20, 12, 8])[0]
                p = self.plan[i] = dict(k=k, d=r.uniform(.4, .95), t=t, up=None, slow=t)
            busy |= h < 12
            if p["k"] == "miss" or key in self.till and p["k"] != "cradle":
                if p["k"] == "miss" and t - p["t"] > .8:
                    p["k"] = "tap"                # (it is still there: a person sees that)
                continue
            if p["k"] == "cradle":
                if p["up"] is None:
                    if min(h, h4) < 10 and d < 1.1:
                        p["up"] = t
                        self.n["cradle"] += 1
                        self.press(key, .5)
                elif t - p["up"] < 3:
                    if abs(s["vx"]) + abs(s["vy"]) > 60:
                        p["slow"] = t
                    if t - p["slow"] < .5:
                        self.press(key, .1)       # (held until it has lain half a second)
                    elif key not in self.till:
                        self.plan[i] = dict(k="tap", d=r.uniform(.3, .85), t=t, up=None, slow=t)
                else:
                    self.plan[i] = dict(k="tap", d=r.uniform(.3, .85), t=t, up=None, slow=t)
                continue
            on = h < 2.5 or h4 < 1
            if on and (d > p["d"] or h > 1.5 or t - p["t"] > 1.2):
                self.n[p["k"]] += 1
                self.press(key, {"tap": r.uniform(.04, .12), "hold": r.uniform(.25, .7), "both": r.uniform(.06, .3)}[p["k"]])
                if p["k"] == "both":
                    self.press("ShiftRight" if key == "ShiftLeft" else "ShiftLeft", r.uniform(.06, .3))
                self.plan[i] = dict(k=r.choice(["tap", "tap", "hold", "miss"]), d=r.uniform(.4, .95), t=t, up=None, slow=t)
        if self.table == "ways" and play and s["wet"] == 1:
            busy = True                           # (it floats: smacked under, or pushed off the side)
            if t > self.next_own:
                self.next_own = t + r.uniform(.6, 2)
                if r.random() < .5:
                    self.n["own"] += 1
                    self.press("Space", .08)
                else:
                    self.n["nudge"] += 1
                    self.press("ShiftRight" if x < 160 else "ShiftLeft", .08)
        elif play and t > self.next_own and not busy and t - self.moved < .3:
            self.next_own = t + r.uniform(4, 9)
            self.n["own"] += 1
            self.press("Space", .08)
        elif play and self.table != "ways" and t > self.next_nudge and not busy and t - self.moved < .3:
            self.next_nudge = t + r.uniform(5, 12)
            self.n["nudge"] += 1
            self.press(r.choice(["ArrowLeft", "ArrowRight", "ArrowUp"]), .08)
        if t - self.moved > .8 and not self.till and not busy:   # IT LIES SOMEWHERE: the plunger, and what else might let it go
            self.tries += 1
            self.n["plunge"] += 1
            self.press(("Space", "Space", "ShiftLeft", "Space", "ShiftRight")[self.tries % 5], r.uniform(.3, 1.2))
            self.moved = t + .4
        for k in [k for k, v in self.till.items() if v <= t]:
            del self.till[k]
        return set(self.till)


# --- the machine ---------------------------------------------------------------------------------------------------------------------
class Rig:
    def __init__(self, table, card, machine, every, spoil=0, spoil_all=False):
        import ffe1
        import ffe10
        import os88ui
        self.table, self.card, self.every = table, card, every
        img, code, _, self.name = TABLES[table]
        self.fl = flippers(table)
        self.A = A = ffe1.T.A
        ffe1.B = B
        ffe1.Game.TABLE = code
        self.booted = os88ui.boot("build/os8088-%d.img" % (720 if "_720_gla" in machine else 360), apps=str(B / (img or ffe1.WAYS[card] + "360.img")), machine=machine, quick=True)
        self.ui = self.booted.__enter__()
        self.g = g = ffe10.launch(self.ui, card)
        self.m = m = g.m
        self.ref = 4 * g.word(g.eat("ffe_k") + A["FFK_REFP"])     # (a refresh, CPU clocks)
        m.bp_exec()
        if spoil:
            self.spoil(spoil, spoil_all)
        nfl = len(self.fl)
        self.flips_n = nfl
        want = [("ffs_x", "I", 1), ("ffs_y", "I", 1), ("ffs_vx", "h", 1), ("ffs_vy", "h", 1), ("ffs_state", "H", 1), ("ffs_t", "H", 1),
                ("ffs_ball", "H", 1), ("ffs_score", "I", 1), ("ffs_level", "H", 1), ("ffs_nev", "H", 1), ("ffe_frames", "H", 1), ("ffe_miss", "H", 1), ("ffe_cam", "H", 1),
                ("ffe_bcx", "H", 1), ("ffe_bcy", "H", 1), ("ffe_bfr", "H", 1), ("ffe_bfl", "B", 1), ("ffe_set", "B", 1), ("ffe_field", "B", 1),
                ("ffe_long", "B", 1), ("ffe_owe", "B", 1), ("ffe_nk", "H", 1), ("ffe_hot", "B", 1), ("ffe_clip", "B", 1), ("ffe_hide", "B", 1),
                ("ffe_attr", "B", 1), ("ffs_fp", "H", nfl), ("ffe_pose", "B", 2 * 72), ("ffe_lit", "B", 44)]
        self.at_flip = [w for w in want if w[0] in g.e]
        self.peek = [[g.eat(n), struct.calcsize("<%d%s" % (k, t))] for n, t, k in self.at_flip] + [[g.eat("ffq") + A["FFQ_STEPS"], 2]]
        self.at_flip.append(("steps", "H", 1))
        self.fmt = struct.Struct("<" + "".join("%d%s" % (k, t) if k > 1 else t for _, t, k in self.at_flip))
        self.marks = {g.at("..@ff_t_frame"): "frame"}
        for k in ("keys", "step", "cam", "pose", "rows", "disp", "comp", "mid", "mrise", "dlate", "dlate1", "wait", "flip", "ballw", "end", "out", "phys1"):
            self.marks[g.eat("..@ffe_t_" + k)] = k
        self.marks[g.eat("..@ffe_r_props")] = "r_props"
        self.hits, self.down, self.presses = [], set(), []
        self.sample, self.samples = 0, []
        # (each flipper's lines on the card, and the view's)
        d = g.word(g.eat("ffe_l") + A["FFL_FLIP"])
        rec = lambda i, o: g.word(g.ebase + d + A["FFJ_FLIP"] + i * A["FFJF_SIZE"] + A[o])          # noqa: E731
        self.boxes = [[rec(i, "FFJF_Y"), rec(i, "FFJF_Y") + rec(i, "FFJF_H")] for i in range(nfl)]
        self.view = g.word(g.ebase + g.word(g.eat("ffe_l") + A["FFL_DESC"]) + A["FFP_VIEW"])

    def spoil(self, clocks, always):
        """BROKEN ON PURPOSE: the image's `call ffe_poses` goes by way of a loop that does nothing."""
        g, m = self.g, self.m
        a = g.eat("..@ffe_t_pose")
        assert m.read(a, 1) == b"\xe8", "the poses' call is not where it was"
        import ffe1
        used = max(ffe1.syms(ffe1.code(ffe1.Game.TABLE, g.card)).values()) + 512      # (the table's code and zeros end by there; its head is at the far end: the link block's
        ends = struct.unpack("<%dH" % (self.A["FFL_SIZE"] // 2), m.read(g.eat("ffe_l"), self.A["FFL_SIZE"]))      # words say where)
        head = min(v for v in ends if used < v < g.e["ffe_end"])
        assert head - used > 64, "no room for the delay"
        off = head - 48
        loop = max(1, clocks // 17)
        code = b"" if always else b"\x83\x3e" + struct.pack("<H", g.e["ffe_nk"]) + b"\x02\x75\x05"      # cmp word [ffe_nk],2 / jne past the loop
        code += b"\xb9" + struct.pack("<H", loop) + b"\xe2\xfe"                                          # mov cx,n / loop $
        code += b"\xe9" + struct.pack("<H", g.e["ffe_poses"] - (off + len(code) + 3) & 0xFFFF)
        m.write(g.ebase + off, code)
        m.write(a, b"\xe8" + struct.pack("<H", off - (g.e["..@ffe_t_pose"] + 3) & 0xFFFF))

    def arm(self, on=True):
        self.logging = on
        bps = [dict(type="exec", addr=a, log=True) for a in self.marks]
        for b in bps:
            if self.marks[b["addr"]] == "flip":
                b["peek"] = self.peek
            elif self.marks[b["addr"]] == "phys1":
                b["peek"] = [[self.g.eat("ffs_keys"), 1]]
            elif self.marks[b["addr"]] == "out":
                b["peek"] = [[self.g.eat("ffe_sfx"), 2], [self.g.eat("ffe_mus"), 2]]
        self.m.breakpoints(bps if on else [])

    def fetch(self):
        if self.logging:
            r = self.m.cmd(cmd="bplog")
            assert not r.get("dropped"), "the log ran over"
            self.hits += r["hits"]

    def look(self):
        g, m = self.g, self.m
        x, y, vx, vy = struct.unpack("<iihh", m.read(g.eat("ffs_x"), 12))
        s = dict(x=x, y=y, vx=vx, vy=vy, state=g.word(g.eat("ffs_state")), on=0xFF)
        if "fin_on" in g.e:
            s["on"] = m.read(g.eat("fin_on"), 1)[0]
        if "ffs_wet" in g.e:
            s["wet"] = g.word(g.eat("ffs_wet"))
        return s

    def hold(self, keys):
        for k in sorted(self.down - keys):
            self.m.key(k, down=False, up=True)
        for k in sorted(keys - self.down):
            c = self.m.key(k, down=True, up=False)
            self.presses.append([(c or {}).get("cycles") or self.m.status()["cycles"], k])
        self.down = set(keys)

    def close(self):
        self.booted.__exit__(None, None, None)


TICK = HZ // 60


def game(rig, seed, secs, log=True):
    """A game played: the keys and what the guest did, logged. -> how it ended"""
    m, g, A = rig.m, rig.g, rig.A
    w = lambda n: g.word(g.eat(n))                          # noqa: E731
    m.pause()
    for _ in range(40):                                     # (it opens in attract; Enter begins a game)
        m.advance(cycles=TICK * 20, exact=True)
        if not m.read(g.eat("ffe_attr"), 1)[0]:
            break
        m.key("Enter")
    assert not m.read(g.eat("ffe_attr"), 1)[0], "no game began"
    if rig.every != bool(m.read(g.eat("ffe_set"), 1)[0] & (A["FFS_RATE2"] | A["FFS_ONE"])):
        m.key("Digit2" if rig.every else "Digit1")
        m.advance(cycles=TICK * 20, exact=True)
    assert rig.every == bool(m.read(g.eat("ffe_set"), 1)[0] & (A["FFS_RATE2"] | A["FFS_ONE"])), "the ball's rate is not what was asked"
    bot = Bot(rig.table, rig.fl, seed)
    rig.arm(log)
    c0 = last = m.status()["cycles"]
    end, n = "stopped", 0
    while last - c0 < secs * HZ:
        s = rig.look()
        if s["state"] == A["FFST_OVER"]:
            end = "over"
            break
        st = m.advance(cycles=TICK, exact=True, sample=rig.sample)
        c = st["cycles"]
        rig.samples += st.get("samples", ())
        rig.hold(bot.keys((c - last) / HZ, rig.look()))
        last, n = c, n + 1
        if n % 60 == 0:
            rig.fetch()
    rig.fetch()
    rig.hold(set())
    return dict(end=end, c0=c0, c1=last, arm=m.read(g.at("fs_arm"), 1)[0], balls=w("ffs_ball"), score=struct.unpack("<I", m.read(g.eat("ffs_score"), 4))[0], bot=bot.n)


def play(job):
    """One game on one machine. -> the record analyse() reads, kept in build/flipper/ffplay/"""
    table, card, machine, every, seed, secs, spoil, spoil_all, where = job
    rig = Rig(table, card, machine, every, spoil, spoil_all)
    rig.sample = SAMPLE if where else 0
    try:
        r = game(rig, seed, secs)
        r.update(table=table, card=card, machine=machine, every=every, seed=seed, spoil=spoil, ref=rig.ref, nfl=len(rig.fl), sides=[f["key"] for f in rig.fl],
                 presses=rig.presses, images=images(rig), samples=named(rig), boxes=rig.boxes, view=rig.view)
    finally:
        rig.close()
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / ("%s-%s-%s-%d%s.json.gz" % (table, machine, "every" if every else "half", seed, "-broken" if spoil else ""))
    with gzip.open(f, "wt") as z:
        json.dump(r, z)
    return r


SAMPLE = 997


def named(rig):
    """The samples of where the CPU was: [clock, routine, the frame's part]"""
    import bisect
    g, spans = rig.g, []
    for base, t, who in ((g.ebase, g.e, ""), (g.vbase, g.v, "module "), (g.base, g.s, "spine ")):
        at = sorted((v, k) for k, v in t.items() if not k.startswith("..@") and k[:1].islower())
        spans.append((base, [v for v, _ in at], [who + k for _, k in at]))
    spans.sort()
    out, cuts, n = [], [(h[1], SEG[rig.marks[h[0]]]) for h in rig.hits if rig.marks[h[0]] != "phys1"], 0
    for c, a in rig.samples:
        while n + 1 < len(cuts) and cuts[n + 1][0] <= c:
            n += 1
        part = cuts[n][1]
        i = max((n for n, q in enumerate(spans) if q[0] <= a < q[0] + 0x10000), default=None)
        if i is None or a - spans[i][0] > spans[i][1][-1] + 4000:
            out.append([c, "kernel, driver, ROM", part])
            continue
        base, at, names = spans[i]
        out.append([c, names[max(0, bisect.bisect_right(at, a - base) - 1)], part])
    return out


def profile(r, most=34, local=False):
    """Where the clocks go, a routine a line: a usual frame of play, and one that is late in a flip."""
    a = analyse(r)["fr"]
    i, tot = 0, [{}, {}]
    n = [0, 0]
    sm = r["samples"]
    for f in a:
        k = 1 if f["late"] and f["flip"] and not f["ffs_state"] else 0 if not f["late"] and not f["flip"] and not f["ffs_state"] else None
        lo = f["c"] - f["per"] * r["ref"]
        while i < len(sm) and sm[i][0] < lo:
            i += 1
        j = i
        while j < len(sm) and sm[j][0] < f["c"]:
            if k is not None and sm[j][2] not in ("(wait)", "display, late", "rows ahead", "palette, wheel"):      # (what is not only time left)
                q = sm[j][1] if local else sm[j][1].split(".")[0]
                tot[k][q] = tot[k].get(q, 0) + SAMPLE
            j += 1
        if k is not None:
            n[k] += 1
    print("\n  WHERE THE CLOCKS GO, thousands a frame: %d usual ones, %d late in a flip, and the difference (what is done in time left is not in it)" % tuple(n))
    print("    %-34s %6.1f %6.1f" % (("all of it",) + tuple(sum(t.values()) / max(1, q) / 1000 for t, q in zip(tot, n))))
    v = sorted(((tot[1].get(q, 0) / max(1, n[1]) - tot[0].get(q, 0) / max(1, n[0]), q) for q in set(tot[0]) | set(tot[1])), key=lambda z: -tot[1].get(z[1], 0))
    for d, q in v[:most]:
        print("    %-34s %6.1f %6.1f  %+6.1f" % (q, tot[0].get(q, 0) / max(1, n[0]) / 1000, tot[1].get(q, 0) / max(1, n[1]) / 1000, d / 1000))


def kind(routine, part):
    """The kind of work a sample is, for budget()."""
    n = routine.split(".")[0].split(" ")[-1]
    if part in LEFT:
        return "waiting for the retrace" if part == "(wait)" else "done in time left"
    if part in ("sound", "keys", "rows", "colours", "display", "camera", "frame's end"):
        return {"sound": "music and effects", "rows": "rows, as the view moves", "display": "displays", "frame's end": "words and songs, a frame's end"}.get(part, part)
    if n == "ROM":
        return "interrupts"
    if part == "steps":
        return ("steps: the flippers' strokes and test" if n.startswith(("fin_", "ffp_flip")) else "steps: how many, by the clock" if n.startswith("ffe_")
                else "steps: the ball and the rules")
    if part == "props":
        return "the table's walk: props, pairs that take turns, colours"
    if part == "poses" or n in ("ffv_dues", "ffv_posereq", "ffv_pone", "ffv_posew", "ffv_pearly", "ffv_prec", "ffv_v_pose"):
        return "finding out what is owed"
    if n.startswith(("ffv_cb", "ffv_ce", "ffv_rb")) or n in ("ffv_pcopy", "ffv_bcopy", "ffv_lcopy", "ffv_clist"):
        return "copying"
    return "a picture cut to the ball's box" if n in ("ffv_bpatch", "ffv_ppatch", "ffv_bcln", "ffv_bent") else "the ball and the box under it"


LEFT = ("(wait)", "display, late", "rows ahead", "palette, wheel")


def budget(rs):
    """Where the time of a flip's LATE image goes, largest first."""
    import bisect
    tot, by, n = {}, {}, 0
    for r in rs:
        sm = r["samples"]
        t = [q[0] for q in sm]
        for f in analyse(r)["fr"]:
            if f["late"] and f["flip"] and not f["ffs_state"]:
                n += 1
                for _, a, p in sm[bisect.bisect_left(t, f["c"] - f["per"] * r["ref"]):bisect.bisect_left(t, f["c"])]:
                    k = kind(a, p)
                    tot[k] = tot.get(k, 0) + SAMPLE
                    q = by.setdefault(k, {})
                    a = a.split(".")[0].split(" ")[-1]
                    q[a] = q.get(a, 0) + SAMPLE
    if not n:
        return
    left = ("waiting for the retrace", "done in time left")
    work = sum(v for k, v in tot.items() if k not in left) / n / 1000
    print("\n  A FLIP'S LATE IMAGE, %d of them, thousand clocks: %.1f of work, and an image has %.0f" % (n, work, 2 * rs[0]["ref"] / 1000))
    for k, v in sorted(tot.items(), key=lambda q: (q[0] in left, -q[1])):
        print("    %5.1f  %-56s %s" % (v / n / 1000, k, ", ".join("%s %.1f" % (a, w / n / 1000) for a, w in sorted(by[k].items(), key=lambda q: -q[1])[:5])))


def tops(r):
    """[strokes the MODEL took to the end of the swing with the flipper in the view, those of them whose end no image showed]"""
    im, n, no = r["images"], 0, 0
    if "boxes" not in r or "ffs_fp" not in im[0]:
        return [0, 0]
    ways = r["table"] == "ways"
    for k, (y0, y1) in enumerate(r["boxes"]):
        at = [b["ffs_fp"][k] for b in im]
        home, far = max(set(at), key=at.count), {max(at), min(at)}
        ends = {0, 4} if ways and k < 2 else {2} if ways else {max(b["pose"][k] for b in im)}
        seen = [y0 < b["ffe_cam"] + r["view"] and y1 > b["ffe_cam"] and not b["ffs_state"] for b in im]
        j = 0
        while j < len(im) - 12:
            m = j + 1
            if at[j] == home != at[m] and not (ways and k > 1 and im[j]["pose"][k] == 3):
                while m < len(im) - 1 and at[m] != home:
                    m += 1
                if all(seen[j:m + 6]) and (far - {home}) & set(at[j:m]):
                    n += 1
                    no += not any(b["pose"][k] in ends for b in im[j + 1:m + 9])
            j = m
    return [n, no]


def howlate(rs):
    """HOW LATE A LATE FLIP IS: how many of its dozen images are, and by how much the worst."""
    by = {}
    for r, q in rs:
        by.setdefault((NAMES.get(r["table"], r["table"]) if "NAMES" in globals() else r["table"], r["card"], r["machine"].split("_")[-1]), []).extend(q["how"])
    for (t, c, m), v in by.items():
        late = [q for q in v if q[0]]
        if not late:
            continue
        n = lambda f: 100 * sum(map(f, late)) / len(late)                                # noqa: E731
        print("  %s, %s (%s): %d flips, %d with a late image. Of those: one late image %.0f%%, two %.0f%%, three %.0f%%, four or more %.0f%%; the longest image one refresh over %.0f%%, two %.0f%%, three or more %.0f%%" % (
            t, c, m, len(v), len(late), n(lambda q: q[0] == 1), n(lambda q: q[0] == 2), n(lambda q: q[0] == 3), n(lambda q: q[0] > 3), n(lambda q: q[1] == 3), n(lambda q: q[1] == 4), n(lambda q: q[1] > 4)))


def strokes(r):
    """THE STROKES SEEN WHOLE, in the view from rest to the end of the swing and home: [how many, with no picture between going up, and coming down] of those with the ball at the
    flipper, and of the others. By the pictures asked for: a tap that turns back on its way is none."""
    im, out = r["images"], [[0, 0, 0], [0, 0, 0]]
    if "boxes" not in r:
        return out
    ways = r["table"] == "ways"                    # (his own two rest in the middle of five pictures; a fin that is not there has a picture of its own, 3)
    for k, (y0, y1) in enumerate(r["boxes"]):
        rest = 2 if ways and k < 2 else 0
        ends = {0, 4} if ways and k < 2 else {2} if ways else {max(b["pose"][k] for b in im)}
        seen = lambda b: y0 < b["ffe_cam"] + r["view"] and y1 > b["ffe_cam"] and not b["ffs_state"]        # noqa: E731
        j = 0
        while j < len(im) - 1:
            j += 1
            if im[j - 1]["pose"][k] != rest or im[j]["pose"][k] in (rest, 3 if ways and k > 1 else rest) or not seen(im[j - 1]):
                continue
            m, went, whole, near = j, [], True, False
            while m < len(im) and im[m]["pose"][k] != rest:
                whole &= seen(im[m])
                near |= m < j + 3 and y0 - 24 <= im[m]["ffe_bcy"] <= y1 + 24
                went.append(im[m]["pose"][k])
                m += 1
            if whole and m < len(im) and ends & set(went):
                o = out[0 if near else 1]
                o[0] += 1
                o[1] += went[0] in ends
                o[2] += went[-1] in ends
            j = m
    return out


def covered(rig):
    """-> f(state): is any of the ball under what stands over it?"""
    try:
        import ffe1
        cov, xs, d = ffe1.T.cover_bits(rig.card), 2 if rig.card == "herc" else 1, 9
        import numpy as np
        cov = np.asarray(cov)
        return lambda s: bool(s["ffe_bfl"] and cov[max(0, s["ffe_bcy"] - d):s["ffe_bcy"] + d, max(0, (s["ffe_bcx"] - d) * xs):(s["ffe_bcx"] + d) * xs].any())
    except Exception:                             # noqa: BLE001  (a table whose cover is not ffe1's: said as not known)
        return lambda s: None


def images(rig):
    """The log cut at the presents: an image each, what it did and the clocks of its parts."""
    out, parts, last, steps, sfx, prev, heard = [], {}, None, 0, [], None, ""
    under = covered(rig) if rig.table == "eh" else (lambda s: None)
    for h in rig.hits:
        k, c = rig.marks[h[0]], h[1]
        if k == "phys1":                          # (inside `step`: counted, with its Shifts, and no cut)
            steps += 1
            heard += str(int(h[2], 16) & 3)
            continue
        if last:
            n = SEG[last[0]]
            parts[n] = parts.get(n, 0) + c - last[1]
        last = (k, c)
        if k == "out":
            e, p, mu = struct.unpack("<BBH", bytes.fromhex(h[2]))
            if e != 0xFF or mu != 0xFFFF:
                sfx.append([e, mu])
        if k != "flip":
            continue
        v, s, i = rig.fmt.unpack(bytes.fromhex(h[2])), {}, 0
        for n, t, q in rig.at_flip:
            s[n] = v[i] if q == 1 else list(v[i:i + q])
            i += q
        pose, lit = s.pop("ffe_pose"), s.pop("ffe_lit", [])
        pose = [a | b << 8 for a, b in zip(pose[::2], pose[1::2])]
        s["pose"] = pose[:rig.flips_n]
        s["props"] = 0 if prev is None else sum(a != b for a, b in zip(pose[rig.flips_n:], prev[0]))
        s["lamps"] = 0 if prev is None else sum(a != b for a, b in zip(lit, prev[1]))
        s["under"] = under(s)
        prev = (pose[rig.flips_n:], lit)
        s.update(c=c, parts=parts, did=steps, sfx=sfx, heard=heard)
        if len(out) > 1:                          # (the parts are the whole of the time between two presents, or the cut is wrong)
            assert sum(parts.values()) == c - out[-1]["c"], (parts, c - out[-1]["c"])
        out.append(s)
        parts, steps, sfx, heard = {}, 0, [], ""
    return out


# --- what a player feels -------------------------------------------------------------------------------------------------------------
def analyse(r):
    ref, im = r["ref"], [i for i in r["images"] if not i["ffe_attr"]]
    ms = 1000.0 / HZ
    # a FRAME is its last image: two refreshes at either rate
    fr = []
    for a, b in zip(im, im[1:] + [None]):
        if b is None or b["ffe_frames"] != a["ffe_frames"]:
            fr.append(dict(a))
        elif b["ffe_frames"] == a["ffe_frames"]:
            b["parts"] = {k: a["parts"].get(k, 0) + b["parts"].get(k, 0) for k in set(a["parts"]) | set(b["parts"])}
            b["did"] += a["did"]
            b["sfx"] = a["sfx"] + b["sfx"]
            b["props"] += a["props"]
            b["lamps"] += a["lamps"]
            b["ffe_nk"] |= a["ffe_nk"]
            b["halves"] = True
    for a, b in zip(fr, fr[1:]):
        b["per"] = (b["c"] - a["c"]) / ref
        b["gone"] = max(2, round(b["per"]))
        b["late"] = b["per"] > 2.5
        b["took"] = (b["ffs_t"] - a["ffs_t"]) & 0xFFFF
        b["scroll"] = b["ffe_cam"] - a["ffe_cam"]
    fr = fr[1:]
    out = dict(fr=fr, frames=len(fr), secs=(fr[-1]["c"] - fr[0]["c"]) / HZ, one=sum(not f.get("halves") for f in fr) if r["every"] else 0)
    # THE MOMENTS THAT MATTER: a third of a second from a Shift going down with a ball in play, or from a strike's first image
    look, begun = HZ // 3, []
    downs = [c for c, k in r["presses"] if k.startswith("Shift")]
    strikes = [b["c"] - b["per"] * ref for a, b in zip([fr[0]] + fr, fr) if b["ffe_nk"] and not a["ffe_nk"]]
    for c in sorted(downs + strikes):
        if not begun or c - begun[-1] > look:
            begun.append(c)
    j = 0
    struck = [False] * len(begun)
    tally = [[0, 0, 0] for _ in begun]
    for f in fr:
        while j < len(begun) and begun[j] + look < f["c"] - f["per"] * ref:
            j += 1
        f["flip"] = j < len(begun) and f["c"] >= begun[j]
        if f["flip"]:
            tally[j][0] += 1
            tally[j][1] += f["late"]
            tally[j][2] = max(tally[j][2], round(f["per"]))
            struck[j] |= bool(f["ffe_nk"])
    hit = [t for t, s in zip(tally, struck) if s]
    inn, rest = [f for f in fr if f["flip"]], [f for f in fr if not f["flip"]]
    out.update(late=sum(f["late"] for f in fr), late_in=sum(f["late"] for f in inn), n_in=len(inn), late_out=sum(f["late"] for f in rest), n_out=len(rest))
    out["permin"] = 60 * out["late"] / out["secs"]
    out["nflips"], out["flips"] = len(hit), 100.0 * sum(t[1] > 0 for t in hit) / max(1, len(hit))
    out["between"], out["tops"] = strokes(r), tops(r)
    nst = max(1, sum(q[0] for q in out["between"]))
    out["up0"], out["down0"] = (100.0 * sum(q[i] for q in out["between"]) / nst for i in (1, 2))
    out["how"] = [t[1:] for t in hit]          # (of each: its late images, and the refreshes of the longest)
    out["gap"] = max((b["c"] - a["c"]) * ms for a, b in zip(im, im[1:]))
    run = best = 0
    for f in fr:
        run = run + 1 if f["late"] else 0
        best = max(best, run)
    out["run"] = best
    # THE MODEL'S CLOCK AGAINST THE REAL ONE: steps taken, over those the time that went by should have had
    j, worst, sec = 0, (9, None), []
    took = want = t = 0
    for i, f in enumerate(fr):
        took, want, t = took + f["took"], want + f["gone"] * f["steps"] / 2, t + f["gone"] * ref
        while t - fr[j]["gone"] * ref >= HZ:
            took, want, t = took - fr[j]["took"], want - fr[j]["gone"] * fr[j]["steps"] / 2, t - fr[j]["gone"] * ref
            j += 1
        if t > .97 * HZ:
            v = took / want
            worst = min(worst, (v, i), key=lambda q: q[0])
    took = want = t = 0
    for f in fr:
        took, want, t = took + f["took"], want + f["gone"] * f["steps"] / 2, t + f["gone"] * ref
        if t >= HZ:
            sec.append(took / want)
            took = want = t = 0
    out["second"], out["slow"] = worst[0], 100.0 * sum(v < .95 for v in sec) / max(1, len(sec))
    out["speed"] = sum(f["took"] for f in fr) / sum(f["gone"] * f["steps"] / 2 for f in fr)
    # THE KEY'S ANSWER: to the present whose picture has a flipper of that key moved
    # (a press on a flipper that is not at rest, or is not there, has no answer to time. A ball in the pocket by the pivot has the
    # model's own slow stroke, 118.10: its rise is counted apart and is not the engine's)
    ans, dead, i, lame = [], 0, 0, []
    rest = [max(set(q), key=q.count) for q in zip(*(b["pose"] for b in im))]
    for c, k in r["presses"]:
        if not k.startswith("Shift"):
            continue
        side = [n for n, q in enumerate(r["sides"]) if (q == "L") == (k == "ShiftLeft")]
        while i + 1 < len(im) and im[i + 1]["c"] <= c:
            i += 1
        if "boxes" in r:                               # (one out of the view is not drawn: nobody sees it answer)
            side = [n for n in side if r["boxes"][n][0] < im[i]["ffe_cam"] + r["view"] and r["boxes"][n][1] > im[i]["ffe_cam"]]
        if im[i]["c"] > c or im[i]["ffs_state"] != 0 or not side or any(im[i]["pose"][n] != rest[n] for n in side):
            continue
        for b in im[i + 1:i + 9]:
            if any(b["pose"][n] != im[i]["pose"][n] for n in side):
                (lame if (b["ffs_t"] - im[i]["ffs_t"]) & 0xFFFF > 14 else ans).append((b["c"] - c) * ms)
                break
        else:
            dead += 1
    # EVERY FLIPPER IN THE VIEW THAT A SHIFT WORKS IS SEEN RAISED, however short the tap: images from the first that shows any of
    # that Shift's moved to the one that shows it (a view of its box from the press to there; one at rest when the key went down)
    behind, never, asked, i = [], [], 0, 0
    rest = [2, 2] + [0] * 6 if r["table"] == "ways" else rest
    for c, k in r["presses"] if "boxes" in r else ():
        if not k.startswith("Shift"):
            continue
        while i + 1 < len(im) and im[i + 1]["c"] <= c:
            i += 1
        if i + 9 >= len(im):                          # (the record ends in it)
            break
        side = [n for n, q in enumerate(r["sides"]) if (q == "L") == (k == "ShiftLeft")]
        inn = lambda b, n: r["boxes"][n][0] < b["ffe_cam"] + r["view"] and r["boxes"][n][1] > b["ffe_cam"]        # noqa: E731
        at, first, seen = im[i], None, {}
        there = [n for n in side if at["ffs_state"] == 0 and at["pose"][n] == rest[n] and all(inn(b, n) for b in im[i:i + 9])
                 and any(b["pose"][n] != rest[n] for b in im)]
        if r["table"] == "ways":                  # (one that is not won has the plate for its picture: 3)
            there = [n for n in there if n < 2 or at["pose"][n] != 3]
        if "ffs_fp" in at:                        # (one the model moved)
            there = [n for n in there if any(b["ffs_fp"][n] != at["ffs_fp"][n] for b in im[i + 1:i + 9])]
        for m_, b in enumerate(im[i + 1:i + 13]):
            for n in there:
                if n not in seen and b["pose"][n] != rest[n]:
                    seen[n] = m_
        if any(b["ffe_attr"] or b["ffs_state"] for b in im[i:i + 9]) or not seen:
            continue
        asked += len(there)
        behind += [v - min(seen.values()) for v in seen.values()]
        never += [((c - r["c0"]) / HZ, n) for n in there if n not in seen]
    out["raise"] = asked, len(never), max(behind or [0]), never[:6]
    # THE SHIFTS THE MODEL HEARD GO DOWN, against those that did
    said = "".join(i.get("heard", "") for i in im)
    out["heard"] = sum(int(b) & bit and not int(a_) & bit for bit in (1, 2) for a_, b in zip(said, said[1:])) if said else None
    ans.sort()
    out["over"] = sum(v > 90 for v in ans)
    out["lame"] = len(lame), max(lame or [0])
    out["keys"], out["key50"], out["key"], out["dead"] = len(ans), ans[len(ans) // 2] if ans else 0, ans[-1] if ans else 0, dead
    # THE TEN WORST MOMENTS: late frames within a third of a second of each other are one
    ok = [f for f in fr if not f["late"]]
    usual = {k: sorted(f["parts"].get(k, 0) for f in ok)[len(ok) // 2] for k in {k for f in fr for k in f["parts"]}}
    groups = []
    for n, f in enumerate(fr):
        if f["late"]:
            if groups and f["c"] - groups[-1][-1][1]["c"] < look:
                groups[-1].append((n, f))
            else:
                groups.append([(n, f)])
    why = {}
    for f in fr:
        if f["late"]:
            over = {k: v - usual.get(k, 0) for k, v in f["parts"].items() if not k.startswith("(")}
            f["over"] = sorted(((v, k) for k, v in over.items() if v > 1500), reverse=True)
            tot = sum(v for v, _ in f["over"]) or 1
            for v, k in f["over"]:
                q = why.setdefault(k, [0, 0, 0])
                q[0] += v / tot
                q[1] += v
                q[2] += 1
    groups.sort(key=lambda q: (-sum(f["per"] - 2 for _, f in q) * (1.5 if any(f["flip"] for _, f in q) else 1)))
    c0 = r["c0"]
    out["worst"] = [dict(at=(q[0][1]["c"] - c0) / HZ, pers=[round(f["per"]) for _, f in q], flip=any(f["flip"] for _, f in q),
                         on=sorted({k for _, f in q for k in on(f)} - ({"nothing"} if len(q) > 1 else set()), key=ORDER.index) or ["nothing"], over=total(f for _, f in q)[:3]) for q in groups[:10]]
    out["why"] = sorted(((v[0], v[1] / v[2], v[2], k) for k, v in why.items()), reverse=True)
    what = {}
    for f in fr:
        for k in on(f):
            q = what.setdefault(k, [0, 0])
            q[0] += 1
            q[1] += f["late"]
    out["what"] = what
    out["same"] = sum(f["late"] for f in fr), (fr[-1]["ffe_miss"] - fr[0]["ffe_miss"] + fr[0]["late"]) & 0xFFFF
    return out


def total(fs):
    """The clocks over a usual frame's, by part, of several late frames together."""
    o = {}
    for f in fs:
        for v, k in f["over"]:
            o[k] = o.get(k, 0) + v
    return sorted(o.items(), key=lambda q: -q[1])


ORDER = ["a strike", "a sound starts", "a clip", "steps made up", "the view flies", "the view moves", "props", "lamps", "under the cover", "the ball held", "nothing"]


def on(f):
    """What was going on in a frame, in words."""
    o = []
    if f["ffe_nk"]:
        o.append("a strike")
    if f["sfx"]:
        o.append("a sound starts")
    if f["ffe_clip"] != 0xFF:
        o.append("a clip")
    if f["scroll"]:
        o.append("the view moves" if abs(f["scroll"]) < 12 else "the view flies")
    if f["props"]:
        o.append("props")
    if f["lamps"]:
        o.append("lamps")
    if f["under"]:
        o.append("under the cover")
    if f["did"] > f["steps"]:
        o.append("steps made up")
    if f["ffs_state"]:
        o.append("the ball held")
    return o or ["nothing"]


def merge(qs):
    """Several games of one table on one card: the worst of each, and the shares over all of them."""
    a = dict(qs[0])
    for k in ("frames", "secs", "one", "late", "late_in", "n_in", "late_out", "n_out", "nflips", "keys", "over", "dead"):
        a[k] = sum(q[k] for q in qs)
    for k in ("gap", "run", "key"):
        a[k] = max(q[k] for q in qs)
    a["second"] = min(q["second"] for q in qs)
    a["between"] = [[sum(q["between"][w][i] for q in qs) for i in range(3)] for w in (0, 1)]
    a["tops"] = [sum(q["tops"][i] for q in qs) for i in (0, 1)]
    a["up0"], a["down0"] = (100.0 * sum(q[i] for q in a["between"]) / max(1, sum(q[0] for q in a["between"])) for i in (1, 2))
    a["permin"] = 60 * a["late"] / a["secs"]
    for k, by in (("flips", "nflips"), ("slow", "secs"), ("speed", "secs"), ("key50", "keys")):
        a[k] = sum(q[k] * q[by] for q in qs) / max(1, a[by])
    return a


def verdict(a):
    bad = []
    for k, _, _, bar, _ in BARS:
        if a[k] < bar if k == "second" else a[k] > bar:
            bad.append(k)
    return bad


def table(rows):
    """One screen, the worst first. rows: [(name, card, merged)]"""
    rows.sort(key=lambda q: (-len(verdict(q[2])), -q[2]["flips"]))
    print("\nWHAT A PLAYER FEELS, worst first%s" % ("" if len(rows) < 2 else ": the table and card with most bars missed at the top"))
    print("%-14s %-5s| flips | late of 100 |late |longest|late|worst |secs  |key, ms   | game    |nothing  | verdict" % ("", ""))
    print("%-14s %-5s| late  | flip  rest  |/min |gap ms |run |second|<0.95 |mid worst | s  flips|up  down |" % ("", ""))
    for n, c, a in rows:
        bad = verdict(a)
        print("%-14s %-5s| %3.0f%%  | %4.1f  %4.1f  | %3.0f | %4.0f  | %2d | %.2f | %4.1f%%|%4.0f %4.0f |%4.0f %4d |%3.0f%% %3.0f%%| %s" % (
            n, c, a["flips"], 100 * a["late_in"] / max(1, a["n_in"]), 100 * a["late_out"] / max(1, a["n_out"]), a["permin"], a["gap"], a["run"], a["second"],
            a["slow"], a["key50"], a["key"], a["secs"], a["nflips"], a["up0"], a["down0"], "holds" if not bad else "FAILS: " + ", ".join(bad)))
    for n, c, a in rows:
        (n0, u0, d0), (n1, u1, d1) = a["between"]
        print("%-14s %-5s  strokes seen whole: the ball's own %d, with nothing between their ends %d up and %d down; others %d: %d up and %d down; the model's %d to the end, %d never shown there. Shifts answered (by the first of theirs in the view) after more than 90 ms: %d of %d, %.1f%%" % (
            n, c, n0, u0, d0, n1, u1, d1, *a["tops"], a["over"], a["keys"], 100 * a["over"] / max(1, a["keys"])))
    print("bars: " + "; ".join("%s %s %s" % (n.lower(), ">=" if k == "second" else "<=", (f.split(" of")[0] if k == "flips" else f) % b) for k, n, f, b, _ in BARS))


def more(r, a):
    print("\n  %s on %s, seed %d, %s refresh: %s after %.0f s, %d points; %d frames, %d late (the engine's own count: %d)%s; the bot: %s" % (
        TABLES[r["table"]][3], r["machine"], r["seed"], "every" if r["every"] else "half", r["end"], a["secs"], r["score"], a["frames"], a["same"][0], a["same"][1],
        "; %d frames of one image" % a["one"] if r["every"] else "", " ".join("%s %d" % q for q in r["bot"].items() if q[1])))
    print("  %d keys timed; %d more were the model's own slow stroke with the ball by the pivot, %.0f ms at most; the music is the %s's; the model's clock over the game %.3f; %d Shifts went down, the model heard %s" % (
        a["keys"], a["lame"][0], a["lame"][1], {1: "speaker", 2: "AdLib"}.get(r["arm"], "nobody"), a["speed"],
        sum(k.startswith("Shift") for _, k in r["presses"]), a["heard"]))
    print("  of %d flippers in the view that a Shift worked %d were never seen raised%s; the last of a Shift's rose %d images behind the first" % (
        a["raise"][0], a["raise"][1], " (%s)" % ", ".join("%.1f s: %d" % q for q in a["raise"][3]) if a["raise"][1] else "", a["raise"][2]))
    print("  THE WORST MOMENTS (refreshes of each late frame; the time over a usual frame's, thousand clocks)")
    for w in a["worst"]:
        print("  %6.1f s  %-12s %s %-62s %s" % (w["at"], "+".join(map(str, w["pers"][:5])) + (".." if len(w["pers"]) > 5 else ""), "FLIP" if w["flip"] else "    ", ", ".join(w["on"])[:62],
                                                 ", ".join("%s +%.0fk" % (k, v / 1000) for k, v in w["over"])))
    print("  WHERE A LATE FRAME'S TIME WENT: " + "; ".join("%s %.0f%% (+%.0fk in %d)" % (k, 100 * s / max(1, a["late"]), v / 1000, n) for s, v, n, k in a["why"][:7]))
    print("  LATE BY WHAT WAS ON: " + "; ".join("%s %d of %d (%.0f%%)" % (k, v[1], v[0], 100 * v[1] / v[0]) for k, v in sorted(a["what"].items(), key=lambda q: -q[1][1] / q[1][0])))


def proof(job):
    """The same game twice from one frozen machine, logged and not: the guest's memory and clock at the end."""
    import hashlib
    import os88marty as M
    import socket
    table, card, machine, every, seed, secs = job[:6]
    rig = Rig(table, card, machine, every)
    out = []
    try:
        top = rig.m
        snap = top.snapshot()["id"]
        for log in (True, False):
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            m = top.restore(snap, port)
            rig.m = rig.g.m = m
            rig.hits, rig.down, rig.presses = [], set(), []
            r = game(rig, seed, secs, log)
            mem = b"".join(m.read(a, 0x8000) for a in range(0, 0xA0000, 0x8000))
            out.append((m.status()["cycles"], hashlib.sha1(mem).hexdigest(), r["score"], rig.g.word(rig.g.eat("ffe_frames")), len(rig.presses), len(rig.hits)))
            try:
                m.quit()
            except M.MartyError:
                pass
        rig.m = rig.g.m = top
    finally:
        rig.close()
    for q, n in zip(out, ("logged", "not logged")):
        print("  %-11s clock %d, memory %s, %d points, %d frames, %d keys (%d stops logged)" % (n, q[0], q[1][:16], q[2], q[3], q[4], q[5]))
    ok = out[0][:5] == out[1][:5]
    print("  %s" % ("THE SAME GAME, every byte of memory and the clock: the measuring cost the guest nothing" if ok else "NOT THE SAME: the measuring disturbs the game"))
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tables", nargs="*", metavar="TABLE", help="eh k640 esc ways, and vga cga herc")
    ap.add_argument("--card")
    ap.add_argument("--machine")
    ap.add_argument("--every", action="store_true")
    ap.add_argument("--speaker", action="store_true")
    ap.add_argument("--no-waits", action="store_true")
    ap.add_argument("--waits", default="oti037c", choices=("pvga1a", "oti037c", "et4000", "ibmvga"))
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--secs", type=int, default=240)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--more", action="store_true")
    ap.add_argument("--bars", action="store_true")
    ap.add_argument("--raised", action="store_true")
    ap.add_argument("--between", action="store_true")
    ap.add_argument("--longest", type=float, metavar="REFRESHES")
    ap.add_argument("--break", dest="spoil", type=int, default=0, metavar="CLOCKS")
    ap.add_argument("--break-all", action="store_true")
    ap.add_argument("--proof", action="store_true")
    ap.add_argument("--where", action="store_true")
    ap.add_argument("--local", action="store_true", help="--where by every label")
    ap.add_argument("--read", action="store_true", help="the records there are, and no machine")
    a = ap.parse_args()
    a.card = a.card or ",".join(t for t in a.tables if t in CARDS) or ",".join(CARDS)
    a.tables = [t for t in a.tables if t not in CARDS]
    if any(t not in TABLES for t in a.tables):
        ap.error("the tables are " + " ".join(TABLES))
    seeds = [int(s) for s in a.seeds.split(",")]
    jobs = []
    for c in a.card.split(","):
        for t in a.tables or TABLES:
            m = a.machine or MACHINES[not a.speaker, t == "esc"][c]
            m = m.replace("_oti037c", "" if a.no_waits else "_" + a.waits)
            jobs += [(t, c, m, a.every, s, a.secs, a.spoil, a.break_all, a.where) for s in seeds]
    if a.proof:
        return 0 if all([proof(j) for j in jobs]) else 1
    if a.read:
        rs = [json.load(gzip.open(OUT / ("%s-%s-%s-%d%s.json.gz" % (j[0], j[2], "every" if j[3] else "half", j[4], "-broken" if j[6] else "")), "rt")) for j in jobs]
    elif len(jobs) > 1:                           # (a process a game: a table's tools stand in for another's)
        with mp.get_context("spawn").Pool(min(a.jobs, len(jobs)), maxtasksperchild=1) as p:
            rs = list(p.imap(play, jobs, chunksize=1))
    else:
        rs = [play(j) for j in jobs]
    got = {}
    for r in rs:
        got.setdefault((r["table"], r["card"]), []).append((r, analyse(r)))
    rows = [(TABLES[t][3], c, merge([q for _, q in v])) for (t, c), v in got.items()]
    table(rows)
    if a.more or len(rs) == 1:
        for v in got.values():
            for r, q in v:
                more(r, q)
                if r.get("samples"):
                    profile(r, 60 if a.local else 34, a.local)
    if a.where:
        for v in got.values():
            budget([r for r, _ in v])
    if a.more:
        howlate([(r, q) for v in got.values() for r, q in v])
    if a.between:
        none = [(r["table"], r["seed"], q["between"]) for v in got.values() for r, q in v if q["up0"] or q["down0"]]
        none += [(r["table"], r["seed"], "the end never shown: %d of %d" % (q["tops"][1], q["tops"][0])) for v in got.values() for r, q in v if q["tops"][1]]
        few = sum(k[0] for v in got.values() for _, q in v for k in q["between"])
        print("  %s" % ("every stroke of %d showed a picture between its ends, up and down" % few if few and not none else
                        "STROKES WITH NOTHING BETWEEN THEIR ENDS, or none seen: (table, seed, [strokes, up, down] with the ball at it and not) %s" % none))
        if none or not few:
            return 1
        if not (a.longest or a.raised):
            return 0
    if a.longest:
        long_ = [(r["table"], round((f["c"] - r["c0"]) / HZ, 1), round(f["per"], 1)) for v in got.values() for r, q in v for f in q["fr"] if f["per"] > a.longest + .5 and not f["ffs_state"]]
        print("  %s" % ("no image of play stood longer than %g refreshes" % a.longest if not long_ else "AN IMAGE STOOD TOO LONG (table, second, refreshes): %s" % long_[:8]))
        if long_:
            return 1
        if not a.raised:
            return 0
    if a.raised:
        bad = [q["raise"] for v in got.values() for _, q in v if q["raise"][1] or q["raise"][2] > 2 or not q["raise"][0]]
        print("  %s" % ("every flipper of every Shift was seen raised, and none more than two images behind" if not bad else "A FLIPPER IS NOT SEEN TO RISE, OR LATE: %s" % bad))
        return 1 if bad else 0
    return 1 if a.bars and any(verdict(q) for _, _, q in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
