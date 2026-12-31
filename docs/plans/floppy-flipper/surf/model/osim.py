#!/usr/bin/env python3
"""EIGHT WAYS' reference model: OSim, over Event Horizon's (../../sim/ffsim.py). INTEGERS ONLY.

What is inherited, untouched: line, dir64, bounce, move, clamp. `cell` and `region` are ESCAPEMENT's less its patches.
flipper_hit is ffsim's with four differences, said there. The rest is this table's. ffsim.py's formats, shifts and
rounding hold here; read its docstring first. MODEL.md is this file in words, with the numbers.

NOTHING HERE DIVIDES, TAKES A ROOT OR USES A FLOAT AT RUN TIME. build_constants() does all three, on the host, once a
step rate, and what it makes is a table.

THE SEA is decided by the ball's line, twice compared: over it, in it, or in the 16 units between (`wet` 0, 2, 1). Its forces
are smaller than a 256th a step, so each direction of the speed has A LOW BYTE under it (`fx`, `fy`: the speed is 8.16
with it), and force() adds to all 24 bits. Whatever else writes a speed writes its word and leaves the byte alone.

STATES   ST_PLAY a loose ball. In every other state no physics touches it: ST_WAIT on the pelican, ST_CARRY along a path of
         legs (or on the big wave), ST_HOLD in somebody's keeping, for a clip or for the clam; ST_OVER.
HOLD     why it is held and what comes of it: H_*, which are the displays' clips by the same numbers; H_SHUT has no clip.
CLOCKS   tenths of a second, `*_t`; ONE countdown (`tenth`) stands for them all, and only the step that ends a tenth looks
         at them. WHILE A CLIP HOLDS THE BALL EVERY ONE OF THEM STANDS, and so do the waves and what drifts on them.
KEYS     K_LEFT, K_RIGHT, and K_PLUNGE, which is Space: here the dunk. There is no nudge.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "sim"))
import ffsim  # noqa: E402
from ffsim import COS, K_LEFT, K_PLUNGE, K_RIGHT, SIN, ST_OVER, ST_PLAY, m32, r8, r14, r16, shr  # noqa: E402

ST_WAIT, ST_CARRY, ST_HOLD = 1, 2, 5
(H_NONE, H_GONDOLA, H_HANG, H_SUNSET, H_SPOUT, H_GOLD, H_PEARL, H_SCOOP, H_HOOK, H_FLAT, H_GAMEOVER, H_SHUT) = range(12)
CLIP_NAMES = ["", "gondola", "hang", "sunset", "spout", "gold", "pearl", "scoop", "hook", "flat", "gameover"]
PIT = (161 * 256, 618 * 307)                                              # where the whale has the ball as it blows: the ways' own first place
CLIP_S = dict(gondola=3.0, hang=2.0 + 1 / 3.0, sunset=1.5 + 1 / 3.0, spout=1.5 + 1 / 3.0, gold=1.25, pearl=16 / 12.0, scoop=1.0, hook=1.0, flat=29 / 12.0, gameover=22 / 12.0)

LEFT, RIGHT, LEFT2, RIGHT2, LEFT3, RIGHT3, LEFT4, RIGHT4 = range(8)    # the fins; fin 2 + f is won as "fin f"
PELICAN, BOY, DIVER, BOAT, CLAM, MORAY = range(6)                      # whose fin f is
NEED = [2, 2, 2, 1, 1, 1]                                              # how many blows it takes
URCHIN, CRAB, FLAT = range(3)                                          # how a ball is lost
P_URCHIN, P_CRAB, P_TOSSL, P_TOSSR, P_SPOUTL, P_SPOUTR, P_HOLE, P_FLAT, P_RIDE = range(9)      # the ways it is carried
# what can be bumped, for `bumps`: a thing touched again within three tenths of a second is one bump
(B_GONDOLA, B_GULL, B_THIEF, B_PELICAN, B_BOY, B_BOOM, B_EYE, B_BOAT, B_MORAY, B_DIVER) = [1 << n for n in (0, 1, 4, 5, 6, 7, 8, 9, 10, 11)]
W_BIG, W_RIGHT, W_HIT = 1, 2, 4                                        # a wave
TH_NONE, TH_GOES, TH_FLIES, TH_HOME = range(4)                         # the thief: after its ice cream, off with it, finding its place again
THIEVES = 0                                                            # 0: NONE GOES. The gulls share their colours on a VGA, and one cannot leave the others (surf/trial)

# Events. Five have ffsim's numbers; this table's own begin at 41. The inherited move says EV_BUMPER and EV_STANDUP of a thing in the map that
# was hit: emit() keeps those for hit_map(), which says the thing's own, and they are never in S.ev.
EV = dict(LAUNCH=ffsim.EV_LAUNCH, SERVE=ffsim.EV_SERVE, FLIP=ffsim.EV_FLIP, SAVED=ffsim.EV_SAVED, GAMEOVER=ffsim.EV_OVER)
EV.update({n: i + 41 for i, n in enumerate((
    "PUSH DUNK SMACK SPLASH DIVE SURFACE SWELL BREAKS WAVE RIDE TURN GULL GONDOLA PELICAN BOY DIVER BOOM EYE BOAT MORAY SHUT THROW LIT "
    "AGAIN SUN SUNEND KNOCK ABOARD JACKPOT MORE FIN HANG HANGEND TOSS GOLD PEARL STIR SPOUT STEAL AWAY CAUGHT EXTRA SHOAL FED SCOOP "
    "BOTTLE LETTER DROP SPLAT CLEAN FLAT LOST BALL").split())})
EV_NAMES = {v: k for k, v in EV.items()}
globals().update({"EV_" + k: v for k, v in EV.items()})

SCORE_MAX = 9999999
MANY = 5                                                  # what pays more with every time it is won does so no further than this


# ============================================================== constants ==
def shifts(c, most=3):
    """The least-wrong sum of at most `most` of v << 3 .. v >> 6 that makes c * v: [shift, ..], a negative one to the left."""
    best = (abs(c), [])
    def go(at, left, got, s):
        nonlocal best
        if (abs(c - s), len(got)) < (best[0], len(best[1])):
            best = (abs(c - s), list(got))
        for n in range(at, 7):
            if left:
                go(n + 1, left - 1, got + [n], s + 2.0 ** -n)
    go(-3, most, [], 0.0)
    return best[1]


DROPPED = ("FIN_T FIN_TOT FREE_VX FREE_VY G_RAMP G_LANE RAMP_AX MOON_V CAP_R CAP_V CAP0 CAP_U1 CAP_K1 CAP_K2 CAP_SCALE WCAP_K WCAP_MIN W_SOFT "
           "ACC_UP2 WELL_G WELL_G_IN DISK_R HOLE_HOLD HOLE_COOL EJECT_VX EJECT_VY WORM_R WORM_HOLD WORM_COOL WORM_V RAMP_VMIN FOOT_V SPIN_UNIT "
           "SPIN_DECAY PL_SUB PL_STEP PL_MAX PL_REST PL_V SKILL_T ORBIT_WIN KB_VX KB_VY BONUS_T BONUS_MIN DROP_RESET SAVE_T MODE_T SWING W_UP "
           "ACC_UP W_DN ACC_DN FBOX FBOX_FIT SLING_MIN SLING_V NUDGE NUDGE_COOL TILT_ADD TILT_MAX SERVE_T FRIC_N G DRAG_SH").split()


def build_constants(rate=140, table=None):
    """ffsim's constants less what this table has not got, and its own: the page's numbers at this rate."""
    def ups(x):                                          # units a second -> 8.8 a step
        return int(round(x * 256.0 / rate))

    def acc(x):                                          # units a second a second -> 65,536ths a step
        return int(round(x * 65536.0 / rate / rate))

    def tim(s):
        return int(round(s * rate))

    def clip(c):                                         # never shorter than the clip
        return -int(-CLIP_S[c] * rate // 1)

    def rot(turns_a_second, steps):                      # a turn is 65,536; how much of it in so many steps
        return int(round(turns_a_second * 65536.0 * steps / rate))

    K = ffsim.build_constants(rate)
    for k in DROPPED:
        del K[k]
    gull = 12.0 / rate                                   # a gull moves every 12th step: 11.7 times a second at 140
    fish = 8.0 / rate                                    # the shoal every 8th, and the diver every 8th between
    go, fly, home = int(round(1.2 / gull)), int(round(9 / gull)), int(round(2 / gull))
    stay, reach = int(round(14 / fish)), int(round(2 / fish))
    pull = tim(0.9)
    K.update(
        STEPS=4, TENTH=rate // 10,
        # ---- the sea. Gravity over it; at the surface what is left of it, by how deep: G - (depth * WET_K >> 16), the depth 0 to 4,096
        G=acc(306) if rate != 140 else 1024, LIFT=acc(150), WET_K=int(round(acc(306 + 150) * 16)),
        D_AIR=shifts(4 * 0.068 * 256 / rate), D_TOP=shifts((0.068 + 0.55 * 0.67) * 256 / rate), D_SEA=shifts((0.068 + 0.55) * 256 / rate),
        BOB=shifts((3.2 + 0.068 + 0.55 * 0.67) * 256 / rate), BOB_V=ups(170), DRIFT=acc(60), FLOW=ups(46), SPLASH_V=ups(60),
        # ---- the ball against things
        KICK_MIN=ups(18), E_KICK=115, BUMP_V=0,          # metal that is hit: it bounces as a wall does, and says so
        FLIP_REST=ups(40), KICK_AT=ups(20),
        K_GONDOLA=ups(60), K_GULL=ups(150), K_THIEF=ups(120), K_MORAY=ups(90), K_EYE=ups(80),
        AWAY_V=ups(120), AWAY_DN=ups(40), BOOM_V=ups(170), BOOM_DN=ups(60),
        # ---- his three keys
        PUSH_V=ups(110), DUNK_V=ups(440), DUNK_K=int(round(2.2 * 65536 / rate)), DUNK_N=tim(0.22), PUSH_T=45, SMACK_T=12,
        PULL_MAX=pull, LAUNCH_VX=ups(30), PULL_KX=int(round(120 * 256.0 / rate * 256 / pull)), LAUNCH_VY=ups(190), PULL_KY=int(round(30 * 256.0 / rate * 256 / pull)),
        # ---- the waves: steps from the horizon to here, how long it is here, and when it is over
        COME=tim(2.65), HERE=tim(0.5), OVER=tim(3.85), TOSS_V=ups(210), TOSS_X=ups(60),
        RIDE_V=ups(125), RIDE_K=int(round(rate / 125.0 / 64 * 65536)), RIDE_N=tim(0.6), RIDE_R=int(round(65536.0 / tim(0.6))),
        RIDE_VX=ups(70), RIDE_VY=ups(430), RIDE_Y=int(round(272 * 1.2 * 64)), RIDE_LEAST=40 * 64,
        # ---- breath, the edges: steps
        AIR=8 * rate, AIR_IN=rate // 20, NIP=tim(0.5),
        # ---- the gulls, in images of four steps: to the next place, a lap of ten seconds in twelve; quicker, and for so long, when one was hit; the thief, in moves of its own
        HOP=int(round(10 / 12.0 * rate / 4)), HOP_Q=int(round(0.32 * rate / 4)), RUSH=int(round(1.6 * rate / 4)), GO=go, GO_R=int(round(65536.0 / go)), FLY=fly, FLY_X=int(round(330 * 64.0 / fly)),
        FLY_A=int(round(65536 * 3.2 / (2 * math.pi) / fly)), FLY_B=rot(2.2 / (2 * math.pi), 12), FLY_RA=48 * 64, FLY_RB=int(round(10.8 * 64)),
        FLY_PAY=int(round(15 * 65536.0 / fly)), HOME=home, HOME_R=int(round(32768.0 / home)),
        # ---- the shoal and the diver, in moves
        STAY=stay, REACH=reach, REACH_K=int(round(70 * 64 * 256.0 / reach / reach)), SWAY=rot(0.9 / (2 * math.pi), 8), SWAY_R=int(round(13 * 1.2 * 64)),
        SHOAL_X=110 * 64, SHOAL_Y=int(round(436 * 1.2 * 64)), DIVE_N=int(round(1.5 / fish)),
        # ---- what a gull lets go: lines, 8.8
        DROP_G=int(round(300 * 256.0 / rate / rate)), DROP_V=ups(20), DROP_END=219 * 256,
        BOTTLE_V=int(round(17 * 64 * 4.0 / rate)), BOTTLE_EVERY=2,       # a bottle is put in as the current turns, after every second big wave (MODEL.md 8)
        # ---- how somebody lets it go again
        ROLL_V=ups(14), JACK_X=ups(70), JACK_Y=ups(60), GOLD_X=ups(150), GOLD_Y=ups(120), CLAM_X=ups(30), CLAM_R=ups(60), CLAM_Y=ups(60),
        SCOOP_X=ups(90), SCOOP_Y=ups(250), HOOK_X=ups(90), HOOK_Y=ups(190),
        # ---- holds, steps
        HOLD=[0] + [clip(c) for c in CLIP_NAMES[1:]] + [tim(1.3)],
        # ---- tenths of a second
        SAFE_T=120, FIN_SAFE=80, HANG_T=400, SUN_T=300, SUN_SET=16, SUN_REST=150, SET_FIRST=180, SET_T=[34, 34, 180], TURN_T=30, TOSS_T=150, BOAT_T=10,
        DIVE_T=6, DIRT_T=800, SPLAT_T=140, SPLAT_WET=115, SHOAL_FIRST=80, SHOAL_ATE=260, SHOAL_NOT=70, THIEF_FIRST=250, THIEF_T=350,
    )
    if table:
        L = {}
        for i, f in enumerate(table["flippers"][::2]):   # 0.064 s a stroke whichever way, and 0.12 s back: above its rest, below it
            hi, lo = f["swing"] - f["home"], f["home"]
            L[i] = [max(1, int(round(v / (s * rate)))) for v, s in ((hi, UP_S), (lo, UP_S), (hi, DOWN_S), (lo, DOWN_S))]
        K["STROKE"] = [L[i // 2] for i in range(8)]
        K["DIVE"] = []
        P = table["diver"]["pts"]
        for a, b in zip(P, P[1:] + P[:1]):
            K["DIVE"].append([int(round((b[0] - a[0]) / float(K["DIVE_N"]))), int(round((b[1] - a[1]) / float(K["DIVE_N"])))])
        K["SHOAL_W"] = [int(round(30 * 64 * math.sqrt(1 - ((i + 0.5) / 22.8) ** 2))) for i in range(22)]     # the shoal is 30 by 19 lines: how wide, so many units off its middle
        K["WAYS"] = ways(rate)
    return K


UP_S, DOWN_S = 0.064, 0.12                                # a fin's stroke, and its way back


def ways(rate):
    """The carried paths, as legs [steps, x, y, 65,536 / steps]: where the leg ends, in 64ths. The first begins where the ball is; so
    the steps are shared out by the way as the page has it from a usual place (the first point here)."""
    W = {
        P_URCHIN: (0.8, [(40, 306), (58, 250), (66, 176), (74, 150)]),
        P_CRAB: (1.0, [(275, 306), (240, 270), (214, 200), (203, 146)]),
        P_TOSSL: (0.55, [(60, 160), (67, 76), (82, 66), (82, 80)]),
        P_TOSSR: (0.55, [(222, 140), (232, 56), (254, 46), (254, 60)]),
        P_SPOUTL: (1.5, [(161, 618), (125, 580), (94, 543), (76, 504), (76, 300), (76, 90), (80, 78)]),
        P_SPOUTR: (1.5, [(161, 618), (199, 580), (232, 543), (252, 504), (252, 300), (253, 90), (256, 60)]),
        P_HOLE: (0.22, [(258, 556), (264, 588)]),
        P_FLAT: (CLIP_S["flat"], [(80, 480), (120, 540), (160, 616)]),       # (its first leg ends halfway to the middle: see carry)
    }
    out = []
    for i in range(8):
        s, p = W[i]
        d = [math.hypot(b[0] - a[0], (b[1] - a[1]) * 1.2) for a, b in zip(p, p[1:])]
        total, done, run, legs = -int(-s * rate // 1), 0, 0.0, []
        for q, ln in zip(p[1:], d):
            run += ln
            n = int(round(total * run / sum(d))) - done
            assert n >= 3, (i, n)
            legs.append([n, int(round(q[0] * 64)), int(round(q[1] * 1.2 * 64)), int(round(65536.0 / n))])
            done += n
        out.append(legs)
    return out


def part(v, L):
    """A share of v made of shifts."""
    s = 0
    for n in L:
        s += v >> n if n >= 0 else v << -n
    return s


# ================================================================== model ==
class OSim(ffsim.Sim):
    """One game of EIGHT WAYS on a compiled table. All state is integers."""

    def __init__(self, table, K=None, seed=1):            # (not the base's: that one is for Event Horizon's props)
        self.T = t = table
        self.K = K or build_constants(140, table)
        D = t["data"]
        self.COLS, self.ROWS = t["cols"], t["rows"]
        self.MAP0, self.REGS = D["map0"], D["regions"]
        self.NORMX = [n[0] for n in t["normals"]]
        self.NORMY = [n[1] for n in t["normals"]]
        self.R = t["regions"]
        self.FL = []
        pad = self.K["FBOX_PAD"]
        for i, f in enumerate(t["flippers"]):
            F = dict(f, key=K_LEFT if f["key"] == "L" else K_RIGHT, side=1 if f["key"] == "L" else -1)
            xs, ys = [0], [0]
            for p in list(range(0, F["swing"], 4)) + [F["swing"]]:
                a = (F["rest"] + F["dir"] * p) & 1023
                xs.append(r14(F["len"] * COS[a]))
                ys.append(r14(F["len"] * SIN[a]))
            F["bx0"], F["bx1"], F["by0"], F["by1"] = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
            self.FL.append(F)
        # THE FINS' BANDS, a pair in each: 1 the two at the top, 2 the arms', 3 his own at the surface, 4 the two at the bottom
        self.BANDS = [(4, 5), (2, 3), (0, 1), (6, 7)]
        self.BAND = [(min(self.FL[i]["py"] + self.FL[i]["by0"] for i in b), max(self.FL[i]["py"] + self.FL[i]["by1"] for i in b)) for b in self.BANDS]
        assert all(a[1] < b[0] for a, b in zip(self.BAND, self.BAND[1:])), self.BAND
        self.reset(seed)

    # ------------------------------------------------------------ state ---
    def reset(self, seed=1):
        K = self.K
        self.t = 0
        self.seed = seed & 0xFFFF
        self.x = self.y = self.vx = self.vy = 0
        self.fx = self.fy = 0                            # the low byte of each speed: 65,536ths of a unit a step
        self.level = 0                                   # (move() asks: the one level)
        self.hitdrop = -1                                # (and this: there are no drop targets)
        self.drops = 0
        self.wet = 0                                     # 0 over the sea, 1 at the surface, 2 under
        self.state = ST_WAIT
        self.timer = 0                                   # ST_HOLD
        self.hold = H_NONE                               # ST_HOLD: why. The clip on show is `clip`
        self.clip = H_NONE
        self.clipon = 0                                  # which display it is on: 0 the blimp's, 1 the television
        self.charge = 0                                  # ST_WAIT: how much breath the pelican has
        self.path = self.leg = self.legn = 0             # ST_CARRY
        self.tx = self.ty = 0                            # ...where the leg ends, 64ths
        self.dx = self.dy = 0                            # ...and a step of it, 8.8
        self.fp = [F["home"] for F in self.FL]
        self.fd = [0] * 8                                # what each moved this step (made anew each step)
        self.fside = [0] * 8                             # the side of it the ball was on last step
        self.fup = 0                                     # some fin is off its rest
        self.fdown = 0                                   # bit i: his own fin i was told to go DOWN by its key
        self.fon = 3                                     # bit i: fin i is there
        self.band = 0
        self.keys = self.lastkeys = 0
        self.reg = 0
        self.reverts = 0
        self.struck = 0
        self.ev = []
        self.dunk_n = 0                                  # steps his own fins are still out of the way of a ball he smacked
        self.air = K["AIR"]                              # steps
        self.nip = 0                                     # steps an edge has had hold of the ball
        self.waves = [0, 0]                              # steps since each was on the horizon, 0 none
        self.wavef = [0, 0]                              # W_*
        self.bump0 = self.bump1 = self.bump2 = 0         # what was bumped in this tenth, the last, the one before
        # what goes about: places in 64ths
        self.beat = K["HOP"]                             # images to the gulls' next hop
        self.lap = 0                                     # the first gull's place, 0 to 11
        self.rush = 0                                    # images they go quicker for: one was hit
        self.gx = [0, 0, 0]
        self.gy = [0, 0, 0]
        self.th = TH_NONE
        self.thn = 0                                     # which of them is the thief
        self.thk = 0                                     # its moves so far
        self.hx = self.hy = 0                            # where it set out from
        self.divek = 0                                   # the diver: moves into his leg
        self.divel = 0                                   # and the leg
        self.dvx, self.dvy = self.T["diver"]["pts"][0]
        self.shk = 0                                     # the shoal: moves since it came out, 0 none
        self.shd = 0                                     # the side it is on, 1 the right
        self.shx = self.shy = 0
        self.botx = 0                                    # the bottle, 0 none
        self.dirt = 0                                    # 1 + the gull with something to let go
        self.dropx = self.dropy = self.dropv = 0         # what it let go: 64ths, and lines 8.8; dropy 0 none
        # the rules' state. Clocks (_t) are tenths of a second; 0 is off
        self.tenth = K["TENTH"]
        self.score = 0
        self.ball = 1
        self.balls = 3                                   # a game's (the options: FLIPPER-SPEC 95.5)
        self.got = 0                                     # bit f: fin f is won
        self.blows = [0, 0, 0]                           # of the three that need two
        self.gulls = 0                                   # their lights
        self.sunlap = 0                                  # the gulls have been lit once, and want it again
        self.suns = self.rides = self.pearls = self.golds = self.spouts = 0
        self.whale = 0                                   # knocks on what sleeps in the pit
        self.pot = 2                                     # behind the gondola's door: 25,000s
        self.top = 0                                     # the last fin that struck was one at the top
        self.fed = 0                                     # 1 the pelican, 2 the boy
        self.caught = 0
        self.extra = 0
        self.first = 0                                   # nothing hit since the throw
        self.lit = 0                                     # the gull that is lit for it
        self.saved = 0                                   # this ball was given back, and has no time of its own
        self.setn = 0                                    # which of the three waves of a set comes next
        self.safe_t = self.hang_t = self.sun_t = self.turn_t = self.push_t = self.smack_t = self.boat_t = self.dive_t = 0
        self.dirt_t = self.splat_t = 0
        self.toss_t = [0, 0]                             # until the pelican, the boy, will put a ball upstairs again
        self.set_t = K["SET_FIRST"]
        self.shoal_t = K["SHOAL_FIRST"]
        self.thief_t = K["THIEF_FIRST"]
        self.shoals = self.rnd(2)                        # which side it comes out of next
        self.letters = self.rnd(5)
        self.botn = 0                                    # turns of the current since a bottle
        self.side = 1 if self.rnd(2) else -1             # the current: 1 to the right
        for n in range(3):
            self.gull_place(n)
        self.serve(0)

    def rnd(self, n):
        """0 to n - 1. One multiply, the low word of it; and the high byte times n."""
        self.seed = (self.seed * 25173 + 13849) & 0xFFFF
        return ((self.seed >> 8) * n) >> 8

    # ----------------------------------------------------------- lookups --
    def cell(self, level, x, y):
        cx = x >> 9
        row = (((y >> 2) * 54613) >> 16) >> 7
        if cx < 0 or cx >= self.COLS or row < 0:
            return 0x40 | 16
        if row >= self.ROWS:
            row = self.ROWS - 1
        return self.MAP0[row * self.COLS + cx]

    def region(self, x, y):
        i = (((((y >> 2) * 54613) >> 16) >> 6) >> 2) * 80 + (x >> 10)
        if i < 0 or i >= 12800:
            return 0
        return self.REGS[i]

    def emit(self, code, arg=0):
        """A thing in the map that was hit is kept for the step to deal with; the rest are the step's events."""
        if code == ffsim.EV_BUMPER:
            self.struck = self.R["BUMPER1"] + arg
        elif code == ffsim.EV_STANDUP:
            self.struck = self.R["STANDUP1"] + arg
        else:
            self.ev.append(code << 8 | arg)

    def depth(self, y):
        """0 over the sea, 1 at the surface, 2 under."""
        if y <= self.T["wet0"]:
            return 0
        return 1 if y < self.T["wet1"] else 2

    def force(self, ax, ay):
        """65,536ths of a unit a step, into the 24 bits of each speed."""
        v = self.fx + ax
        self.fx = v & 255
        self.vx += v >> 8
        v = self.fy + ay
        self.fy = v & 255
        self.vy += v >> 8

    # ------------------------------------------------------------- fins ---
    def fins_move(self, keys):
        """Each fin is on its way to a place: its rest; or, its key down, one end of its swing. A stroke is at its full rate at once."""
        press = keys & ~self.lastkeys
        if not self.fup and not (keys & (K_LEFT | K_RIGHT)) and not self.dunk_n:
            return
        up = 0
        for i in range(8):
            F = self.FL[i]
            p0 = self.fp[i]
            home = F["home"]
            if i < 2:                                    # his own: up if the ball is over it when its key goes down, down if it is under it
                if press & F["key"]:
                    self.fdown &= ~(1 << i)
                    if self.state == ST_PLAY:
                        a = (F["rest"] + F["dir"] * p0) & 1023
                        w = r14((self.y - F["py"]) * COS[a] - (self.x - F["px"]) * SIN[a])
                        if (w if i == 0 else -w) > 0:
                            self.fdown |= 1 << i
                hit = 1
                if self.dunk_n:
                    to = 0
                    self.fdown |= 1 << i
                elif keys & F["key"]:
                    to = 0 if self.fdown >> i & 1 else F["swing"]
                else:
                    to = home
                    hit = 0
            else:
                hit = keys & F["key"] and self.fon >> i & 1
                to = F["swing"] if hit else 0
            if p0 == to:
                self.fd[i] = 0
                if p0 != home:
                    up = 1
                continue
            W = self.K["STROKE"][i]
            if to > p0:
                w = W[0 if hit else 2] if p0 >= home else W[1 if hit else 3]
                p = p0 + w
                if p > to:
                    p = to
            else:
                w = W[0 if hit else 2] if p0 > home else W[1 if hit else 3]
                p = p0 - w
                if p < to:
                    p = to
            self.fp[i] = p
            self.fd[i] = p - p0
            up = 1
        self.fup = up

    def flipper_hit(self, i):
        """ffsim's, with four differences: nothing caps a stroke and nothing grips the ball, as on the page; a face is square to
        the fin's own line, so its normal is (-+sin, +-cos) out of the table; a blow bounces if it is hard enough, whether the fin moves or
        not; and A FIN THAT SWINGS ONE WAY LETS A BALL BY FROM ITS BACK, until the ball has been clear of it on the other side."""
        K = self.K
        F = self.FL[i]
        rx = self.x - F["px"]
        ry = self.y - F["py"]
        if rx < F["bx0"] or rx > F["bx1"] or ry < F["by0"] or ry > F["by1"]:
            self.fside[i] = 0
            return
        a = (F["rest"] + F["dir"] * self.fp[i]) & 1023
        c = COS[a]
        s = SIN[a]
        u = r14(rx * c + ry * s)                         # along the fin, 8.8
        wv = r14(ry * c - rx * s)                        # across it; + is the side the angle grows toward
        aw = wv if wv >= 0 else -wv
        ln = F["len"]
        side = self.fside[i]
        sn = 1 if wv >= 0 else -1
        hit = 0
        nx = ny = depth = 0
        if u >= 0 and u <= ln:
            r = F["rb"] - (r16(u * F["taper"]))
            if side != 0 and sn != side and (F["both"] or side == F["dir"]):
                sn = side                                # the centre line passed through the ball
                depth = r + aw
                hit = 1
            elif aw < r + K["SKIN"]:                     # touching, or a hair off: still in contact
                if not F["both"] and (side or sn) != F["dir"]:
                    self.fside[i] = -F["dir"]            # from behind: by it goes
                    return
                depth = r - aw if aw < r else 0
                hit = 1
            self.fside[i] = sn
            if hit:
                nx = -s if sn > 0 else s
                ny = c if sn > 0 else -c
        else:
            du = u
            r = F["rb"]
            if u > 0:
                du = u - ln
                r = F["rt"]
            ad = du if du >= 0 else -du
            if ad < r and aw < r and m32(du * du + wv * wv) < r * r:
                if not F["both"] and (side or sn) != F["dir"]:
                    self.fside[i] = -F["dir"]
                    return
                dxw = r14(du * c - wv * s)
                dyw = r14(du * s + wv * c)
                n = self.dir64(dxw, dyw)
                nx = self.NORMX[n]
                ny = self.NORMY[n]
                depth = r - (r14(dxw * nx + dyw * ny))
                if depth < 0:
                    depth = 0
                hit = 1
                self.fside[i] = 0
            else:
                self.fside[i] = 0 if F["both"] else sn
        if not hit:
            return
        fd = self.fd[i]
        wk = F["dir"] * fd * K["K_W"]                    # the surface's velocity at the ball: w x arm
        vsx = r16(-ry * wk)
        vsy = r16(rx * wk)
        vn = r14((self.vx - vsx) * nx + (self.vy - vsy) * ny)
        if vn < 0:
            j = vn if vn > -K["FLIP_REST"] else r8(vn * (256 + K["E_FLIP"]))
            self.vx -= r14(j * nx)
            self.vy -= r14(j * ny)
            if fd:
                if self.keys & F["key"]:
                    self.emit(EV_FLIP, i)
            elif vn > -K["REST_V"] and self.vx > -K["CREEP_V"] and self.vx < K["CREEP_V"]:
                if nx > 0:                               # as in move(): no balancing on a round end
                    self.vx += 2
                elif nx < 0:
                    self.vx -= 2
                elif c >= 0:                             # dead level: toward the tip
                    self.vx += 2
                else:
                    self.vx -= 2
        self.x += r14(depth * nx)
        self.y += r14(depth * ny)

    # --------------------------------------------------- what goes about ---
    def disc_hit(self, x, y, r, e, kick, soft):
        """A round thing at a place (8.8): 1 if it was hit. `kick` is given on top of the bounce, along the line between them. `soft`: any touch
        is a hit, and the ball is not put off it (the diver)."""
        dx = self.x - x
        dy = self.y - y
        if dx <= -r or dx >= r or dy <= -r or dy >= r or m32(dx * dx + dy * dy) >= r * r:
            return 0
        n = self.dir64(dx, dy)
        nx = self.NORMX[n]
        ny = self.NORMY[n]
        vn = r14(self.vx * nx + self.vy * ny)
        if vn < 0:
            j = vn if vn > -self.K["REST_V"] else r8(vn * (256 + e))
            if vn < -self.K["KICK_AT"]:
                j -= kick
            self.vx -= r14(j * nx)
            self.vy -= r14(j * ny)
        if soft:
            return 1
        d = r - r14(dx * nx + dy * ny)
        if d > 0:
            self.x += r14(d * nx)
            self.y += r14(d * ny)
        return 1 if vn <= -self.K["KICK_MIN"] else 0

    def gull_place(self, n):
        """Where gull n is: a third of the twelve places behind the last. There is nothing between two places."""
        self.gx[n], self.gy[n] = self.T["gulls"][(self.lap + 4 * n) % 12]

    def gulls_hop(self):
        """An image of the gulls': all three to their next places, when it is time."""
        K = self.K
        if self.rush:
            self.rush -= 1
            if self.beat > K["HOP_Q"]:
                self.beat = K["HOP_Q"]
        self.beat -= 1
        if self.beat > 0:
            return
        self.beat = K["HOP"]
        self.lap = self.lap + 1 if self.lap < 11 else 0
        for n in range(3):
            if self.th == TH_NONE or n != self.thn:
                self.gull_place(n)

    def thief_moves(self, n):
        """The thief's turn, gull n: every twelfth step."""
        K = self.K
        T = self.T
        if self.held_clip():                             # the thief's clock stands with the rest
            return
        self.thk += 1
        k = self.thk
        if self.th == TH_GOES:
            if k < K["GO"]:
                self.gx[n] += self.hx
                self.gy[n] += self.hy
            else:
                self.gx[n], self.gy[n] = T["pier"]
                self.th = TH_FLIES
                self.thk = 0
        elif self.th == TH_FLIES:
            if k > K["FLY"]:
                self.hx, self.hy = T["off"]
                self.gx[n] = self.hx
                self.gy[n] = self.hy
                self.th = TH_HOME
                self.thk = 0
                self.thief_t = K["THIEF_T"]
                self.emit(EV_AWAY)
            else:
                self.gx[n] = T["pier"][0] - k * K["FLY_X"]
                self.gy[n] = T["pier"][1] - r14(SIN[((k * K["FLY_A"]) & 0xFFFF) >> 6] * K["FLY_RA"]) + r14(SIN[((k * K["FLY_B"]) & 0xFFFF) >> 6] * K["FLY_RB"])
        else:
            self.gull_place(n)
            if k < K["HOME"]:                            # so much of the way to where it should be
                f = k * K["HOME_R"]
                self.gx[n] = self.hx + (((self.gx[n] - self.hx) * f) >> 15)
                self.gy[n] = self.hy + (((self.gy[n] - self.hy) * f) >> 15)
            else:
                self.th = TH_NONE

    def steal(self):
        """The gull nearest the pier goes for an ice cream."""
        px, py = self.T["pier"]
        best = 0x7FFF
        for n in range(3):
            dx = self.gx[n] - px
            dy = self.gy[n] - py
            d = (dx if dx >= 0 else -dx) + (dy if dy >= 0 else -dy)
            if d < best:
                best = d
                self.thn = n
        n = self.thn
        self.th = TH_GOES
        self.thk = 0
        self.hx = r16((px - self.gx[n]) * self.K["GO_R"])    # (a move of the way there, until it is there)
        self.hy = r16((py - self.gy[n]) * self.K["GO_R"])
        self.emit(EV_STEAL, n)

    def diver_moves(self):
        K = self.K
        self.divek += 1
        if self.divek < K["DIVE_N"]:
            d = K["DIVE"][self.divel]
            self.dvx += d[0]
            self.dvy += d[1]
            return
        self.divek = 0
        self.divel = self.divel + 1 if self.divel < 5 else 0
        self.dvx, self.dvy = self.T["diver"]["pts"][self.divel]

    def shoal_moves(self):
        K = self.K
        self.shk += 1
        k = self.shk
        if k > K["STAY"]:
            self.shk = 0
            self.shoal_t = K["SHOAL_NOT"]
            return
        q = K["STAY"] - k
        if q > k:
            q = k
        q = K["REACH"] - q                               # how much of the way out, or in, there is still to go
        x = K["SHOAL_X"]
        if q > 0:
            x += (q * q * K["REACH_K"]) >> 8
        self.shx = 160 * 64 + (x if self.shd else -x)
        self.shy = K["SHOAL_Y"] + r14(SIN[((k * K["SWAY"]) & 0xFFFF) >> 6] * K["SWAY_R"])

    def shoal_met(self):
        """1 if the ball is in it, and it is more than half way out."""
        K = self.K
        h = K["REACH"] >> 1
        if self.shk <= h or self.shk >= K["STAY"] - h:
            return 0
        dy = (self.y >> 2) - self.shy
        if dy < 0:
            dy = -dy
        if dy >= 22 * 64:
            return 0
        dx = (self.x >> 2) - self.shx
        if dx < 0:
            dx = -dx
        return 1 if dx < K["SHOAL_W"][dy >> 6] else 0

    # ------------------------------------------------------ holds, paths --
    def held_clip(self):
        """1 while the ball is held for a clip: every clock of the game stands."""
        return 1 if self.state == ST_HOLD and self.hold != H_SHUT else 0

    def loose(self, at, vx, vy):
        """The ball is free, at a place, at a speed."""
        self.x, self.y = at
        self.vx = vx
        self.vy = vy
        self.state = ST_PLAY
        self.clip = H_NONE
        self.hold = H_NONE
        self.reg = 0
        self.band = 0
        self.fside = [0] * 8
        self.wet = self.depth(self.y)

    def hold_for(self, why, on):
        """In somebody's keeping; its place and speed are kept, for what goes on afterwards."""
        self.state = ST_HOLD
        self.hold = why
        self.timer = self.K["HOLD"][why]
        self.clip = H_NONE if why == H_SHUT else why
        self.clipon = on

    def pause(self, why):
        """The table stops for a clip on the nearer display, and the ball goes on as it was going."""
        self.hold_for(why, 0 if self.y < 92160 else 1)       # line 300

    def carry(self, path):
        self.path = path
        self.leg = 0
        self.state = ST_CARRY
        self.clip = H_NONE
        self.hold = H_NONE
        self.aim()

    def aim(self):
        """The next leg: from where the ball is. Two multiplies."""
        g = self.K["WAYS"][self.path][self.leg]
        self.legn = g[0]
        self.tx = g[1]
        self.ty = g[2]
        if self.path == P_FLAT and self.leg == 0:        # half way to the middle, and never up
            self.tx = ((self.x >> 2) + 160 * 64) >> 1
            if self.y >> 2 > self.ty:
                self.ty = self.y >> 2
        self.dx = r14((self.tx - (self.x >> 2)) * g[3])
        self.dy = r14((self.ty - (self.y >> 2)) * g[3])

    def carried(self):
        K = self.K
        T = self.T
        self.legn -= 1
        if self.path == P_RIDE:                          # along, and up its shoulder; then off the top of it
            if self.legn:
                x = self.x + self.dx
                if x > 6144 and x < 75776:               # (never past 24, nor 296: from an edge it has nowhere to go but up)
                    self.x = x
                self.y += ((K["RIDE_Y"] << 2) - self.y) >> 4
                return
            d = 1 if self.dx > 0 else -1
            self.loose(T["rides"][1 if d > 0 else 0], -d * K["RIDE_VX"], -K["RIDE_VY"])
            return
        if self.legn:
            self.x += self.dx
            self.y += self.dy
            return
        self.x = self.tx << 2
        self.y = self.ty << 2
        self.leg += 1
        if self.leg < len(K["WAYS"][self.path]):
            self.aim()
            return
        p = self.path
        if p == P_URCHIN:
            self.hold_for(H_SCOOP, 0)
        elif p == P_CRAB:
            self.hold_for(H_HOOK, 0)
        elif p == P_TOSSL or p == P_SPOUTL:              # to a top fin, just off it, and rolling in
            self.loose((self.x, self.y), K["ROLL_V"], 0)
        elif p == P_TOSSR or p == P_SPOUTR:
            self.loose((self.x, self.y), -K["ROLL_V"], 0)
        elif p == P_HOLE:
            self.hold_for(H_GOLD, 1)
        else:                                            # it has sunk
            self.clip = H_NONE
            lose(self, FLAT)

    def held(self):
        """A step of a ball in somebody's keeping; and what comes of it."""
        if self.hold == H_SPOUT:                         # the whale draws its breath, and the ball to the middle of the pit
            self.x += (PIT[0] - self.x) >> 5
            self.y += (PIT[1] - self.y) >> 5
        self.timer -= 1
        if self.timer > 0:
            return
        K = self.K
        T = self.T
        why = self.hold
        if why == H_GONDOLA:
            pts(self, self.pot * 10000)
            self.pot = 1 if self.hang_t else 2           # (again in the same HANG EIGHT: half)
            self.emit(EV_JACKPOT)
            self.loose(T["gondola_out"], K["JACK_X"] if self.rnd(2) else -K["JACK_X"], K["JACK_Y"])
        elif why == H_HANG or why == H_SUNSET:
            w = self.wet
            self.loose((self.x, self.y), self.vx, self.vy)
            self.wet = w
        elif why == H_SPOUT:
            self.x, self.y = PIT
            red = self.got >> 2 & 1                      # up to a top fin that is won, if one is; of both, either
            self.carry(P_SPOUTL if red and (not self.got >> 3 & 1 or self.rnd(2)) else P_SPOUTR)
        elif why == H_GOLD:
            if self.golds < MANY:
                self.golds += 1
            pts(self, 3000 * self.golds)
            self.emit(EV_GOLD)
            self.loose(T["gold_out"], -K["GOLD_X"], -K["GOLD_Y"])
        elif why == H_PEARL or why == H_SHUT:            # the clam gives it back: with her fin, the first time, else with a pearl
            self.loose(T["clam_out"], K["CLAM_X"] + ((self.rnd(256) * K["CLAM_R"]) >> 8), -K["CLAM_Y"])
            self.air = K["AIR"]
            if not won(self, CLAM):
                if self.pearls < MANY:
                    self.pearls += 1
                pts(self, 3000 * self.pearls)
                self.emit(EV_PEARL)
        elif why == H_SCOOP:
            self.loose(T["pelican_out"], K["SCOOP_X"], -K["SCOOP_Y"])
        else:
            self.loose(T["boy_out"], -K["HOOK_X"], -K["HOOK_Y"])

    def serve(self, saved):
        """On the pelican, to be thrown."""
        K = self.K
        self.loose(self.T["wait"], 0, 0)
        self.state = ST_WAIT
        self.charge = 0
        self.air = K["AIR"]
        self.nip = 0
        self.saved = saved
        self.lit = self.rnd(3)
        self.emit(EV_SERVE, saved)

    def waiting(self, keys):
        K = self.K
        if keys & (K_LEFT | K_RIGHT | K_PLUNGE):
            if self.charge < K["PULL_MAX"]:
                self.charge += 1
        elif self.charge:
            self.loose(self.T["launch"], K["LAUNCH_VX"] + ((self.charge * K["PULL_KX"]) >> 8), -(K["LAUNCH_VY"] + ((self.charge * K["PULL_KY"]) >> 8)))
            self.safe_t = 0 if self.saved else K["SAFE_T"]
            if self.hang_t > self.safe_t:                # in HANG EIGHT a lost ball comes straight back
                self.safe_t = self.hang_t
            self.charge = 0
            self.first = 1
            self.emit(EV_LAUNCH)

    # ------------------------------------------------------------ waves ---
    def swell(self, big):
        """A wave on the horizon. It is here COME steps later, along the whole surface at once."""
        i = 0 if self.waves[0] == 0 else 1 if self.waves[1] == 0 else 0 if self.waves[0] > self.waves[1] else 1
        self.waves[i] = 1
        self.wavef[i] = (W_BIG if big else 0) | (W_RIGHT if self.side > 0 else 0)

    def waves_move(self):
        K = self.K
        for i in (0, 1):
            if self.waves[i]:
                self.waves[i] += 1
                if self.waves[i] == K["COME"]:
                    self.emit(EV_BREAKS, self.wavef[i] & W_BIG)
                elif self.waves[i] > K["OVER"]:
                    self.waves[i] = 0

    def wave_meets(self):
        """The ball is at the surface: a wave that is here now, and has not had it yet. 1 if it is riding on it."""
        K = self.K
        for i in (0, 1):
            w = self.waves[i]
            f = self.wavef[i]
            if w > K["COME"] and w <= K["COME"] + K["HERE"] and not f & W_HIT:
                self.wavef[i] = f | W_HIT
                right = f & W_RIGHT
                if not f & W_BIG:
                    self.vy = -K["TOSS_V"]
                    self.vx += K["TOSS_X"] if right else -K["TOSS_X"]
                    pts(self, 200)
                    self.emit(EV_WAVE, 1 if right else 0)
                    continue
                if self.rides < MANY:
                    self.rides += 1
                pts(self, 5000 * self.rides * (2 if self.sun_t else 1))
                self.emit(EV_RIDE, 1 if right else 0)
                d = (236 * 64 - (self.x >> 2)) if right else (self.x >> 2) - 84 * 64
                if d < K["RIDE_LEAST"]:
                    d = K["RIDE_LEAST"]
                n = (d * K["RIDE_K"]) >> 16
                v = K["RIDE_V"]
                if n < K["RIDE_N"]:                      # a short way: slower, and never under 0.6 s
                    n = K["RIDE_N"]
                    v = r14(d * K["RIDE_R"])
                self.path = P_RIDE
                self.leg = 0
                self.legn = n
                self.dx = v if right else -v
                self.dy = 0
                self.tx, self.ty = 0, 0
                self.state = ST_CARRY
                return 1
        return 0

    # ---------------------------------------------------------- the ball --
    def hit_map(self):
        """What the move hit, if it was a thing: its kick, and what it says. (What bats a ball bats it one way and down, never back
        where it came from.)"""
        K = self.K
        R = self.R
        r = self.struck
        self.struck = 0
        if r == R["PELICAN"] or r == R["BOY"]:
            if r == R["PELICAN"]:
                if self.vx < K["AWAY_V"]:
                    self.vx = K["AWAY_V"]
                b = B_PELICAN
            else:
                if self.vx > -K["AWAY_V"]:
                    self.vx = -K["AWAY_V"]
                b = B_BOY
            if self.vy < K["AWAY_DN"]:
                self.vy = K["AWAY_DN"]
            if self.bumped(b):
                self.emit(EV_PELICAN if b == B_PELICAN else EV_BOY)
        elif r == R["EYE"]:
            self.vy -= K["K_EYE"]
            if self.bumped(B_EYE):
                self.emit(EV_EYE)
        elif r == R["BOAT"]:
            if self.bumped(B_BOAT):
                self.emit(EV_BOAT)
        else:                                            # the loudspeaker: out to the nearer side, and down
            if r == R["BOOML"]:
                if self.vx > -K["BOOM_V"]:
                    self.vx = -K["BOOM_V"]
            elif self.vx < K["BOOM_V"]:
                self.vx = K["BOOM_V"]
            self.vy = K["BOOM_DN"]
            if self.bumped(B_BOOM):
                self.emit(EV_BOOM, 0 if r == R["BOOML"] else 1)

    def bumped(self, b):
        """1 if this thing has not been touched for two or three tenths of a second."""
        new = not (self.bump0 | self.bump1 | self.bump2) & b
        self.bump0 |= b
        return new

    def ball_step(self, keys):
        K = self.K
        T = self.T
        R = self.R
        # 1. over the sea, in it, or between
        y = self.y
        was = self.wet
        if y <= T["wet0"]:
            w = 0
        elif y < T["wet1"]:
            w = 1
        else:
            w = 2
        if w != was:
            self.wet = w
            if w == 2:
                self.emit(EV_DIVE)
            elif was == 0:
                self.emit(EV_SPLASH)
                if self.vx > K["SPLASH_V"] or self.vx < -K["SPLASH_V"]:      # it loses three sixteenths of what it had along it
                    self.vx -= shr(self.vx, 3) + shr(self.vx, 4)
            elif was == 2:
                self.emit(EV_SURFACE)
        if w == 1 and (self.waves[0] | self.waves[1]) and self.wave_meets():
            return
        # 2. forces
        vx = self.vx
        vy = self.vy
        if w == 0:
            if self.t & 3:
                self.force(0, K["G"])
            else:                                        # the air's drag is so small that four steps of it are taken at once
                self.force(-part(vx, K["D_AIR"]), K["G"] - part(vy, K["D_AIR"]))
        elif w == 2:                                     # it is lighter than the water
            self.force(-part(vx, K["D_SEA"]), -K["LIFT"] - part(vy, K["D_SEA"]))
        else:                                            # it bobs, and the current has it
            ax = -part(vx, K["D_TOP"])
            if self.side > 0:
                if vx <= K["FLOW"]:
                    ax += K["DRIFT"]
            elif vx >= -K["FLOW"]:
                ax -= K["DRIFT"]
            ay = K["G"] - (((y - T["wet0"]) * K["WET_K"]) >> 16)
            if vy < K["BOB_V"] and vy > -K["BOB_V"]:
                ay -= part(vy, K["BOB"])
            else:
                ay -= part(vy, K["D_TOP"])
            self.force(ax, ay)
        m = self.clamp()
        # 3. move, and what the map has there
        if m > K["SUB_V"]:
            self.move(self.vx >> 1, self.vy >> 1, 1)
            if self.struck:
                self.hit_map()
            self.move(self.vx - (self.vx >> 1), self.vy - (self.vy >> 1), 1)
        else:
            self.move(self.vx, self.vy, 0)
        if self.struck:
            self.hit_map()
        # 4. the fins of the band the ball is in
        x0 = self.x                                      # (what the move leaves is never inside anything)
        y0 = self.y
        y = y0
        b = 0
        for i in range(4):
            if y >= self.BAND[i][0] and y <= self.BAND[i][1]:
                b = i + 1
        if b != self.band:
            self.band = b
            self.fside = [0] * 8
        if b:
            for i in self.BANDS[b - 1]:
                if self.fon >> i & 1 and not (i < 2 and self.dunk_n):
                    self.flipper_hit(i)
        # 5. what is round, and only there
        r = self.region(self.x, self.y)
        if r >= R["BODY"]:
            if r == R["GONDOLA"]:
                g = T["gondola"]
                if self.disc_hit(g["x"], g["y"], g["r"], K["E_RUBBER"], K["K_GONDOLA"], 0) and self.bumped(B_GONDOLA):
                    self.emit(EV_GONDOLA)
            else:
                g = T["moray"]
                if self.disc_hit(g["x"], g["y"], g["r"], K["E_RUBBER"], K["K_MORAY"], 0) and self.bumped(B_MORAY):
                    self.emit(EV_MORAY)
        y6 = self.y >> 2
        if w == 0:                                       # the gulls: by line, then across
            for n in range(3):
                d = y6 - self.gy[n]
                if d < 17 * 64 and d > -17 * 64:
                    d = (self.x >> 2) - self.gx[n]
                    if d < 17 * 64 and d > -17 * 64:
                        self.gull_near(n)
        elif w == 2 and self.dive_t == 0:
            d = y6 - self.dvy
            if d < 19 * 64 and d > -19 * 64:
                if self.disc_hit(self.dvx << 2, self.dvy << 2, T["diver"]["r"], K["E_RUBBER"], 0, 1):
                    self.dive_t = K["DIVE_T"]
                    if self.bumped(B_DIVER):
                        self.emit(EV_DIVER)
        self.clamp()
        if self.cell(0, self.x, self.y):                 # pinched between a fin, or a gull, and a wall: it stays where the move left it
            self.x = x0
            self.y = y0
            self.reverts += 1
            self.fside = [0] * 8                         # (and which side of a fin it is on is asked afresh)
        was = self.reg
        self.reg = r
        if r != was and r == R["CLAM"]:
            self.emit(EV_SHUT)

    def gull_near(self, n):
        K = self.K
        x = self.gx[n] << 2
        y = self.gy[n] << 2
        if self.th and n == self.thn:
            if self.th == TH_FLIES and self.disc_hit(x, y, self.T["thief_r"], K["E_RUBBER"], K["K_THIEF"], 0) and self.bumped(B_THIEF):
                self.emit(EV_CAUGHT, n)
        elif self.disc_hit(x, y, self.T["gull_r"], K["E_RUBBER"], K["K_GULL"], 0) and self.bumped(B_GULL << n):
            self.rush = K["RUSH"]
            self.emit(EV_GULL, n)

    # ------------------------------------------------------------ a step --
    def step(self, keys):
        K = self.K
        self.t += 1
        self.ev = []
        self.keys = keys
        if self.state == ST_OVER:
            self.lastkeys = keys
            return
        if self.dunk_n:
            self.dunk_n -= 1
        if self.state == ST_PLAY and keys & ~self.lastkeys:
            self.pressed(keys & ~self.lastkeys)
        self.fins_move(keys)
        still = self.held_clip()
        if not still and (self.waves[0] | self.waves[1]):
            self.waves_move()
        st = self.state
        if st == ST_PLAY:
            self.ball_step(keys)
        elif st == ST_CARRY:
            self.carried()
        elif st == ST_HOLD:
            self.held()
        else:
            self.waiting(keys)
        # an image is four steps: the gulls hop when it is time; and the diver or the shoal
        if self.t & 3 == 0:
            self.gulls_hop()
            if self.th and self.t % 12 == 0:
                self.thief_moves(self.thn)
            if self.t & 4:
                self.diver_moves()
            elif self.shk and not still:
                self.shoal_moves()
            if self.botx and not still:
                bottle_moves(self)
        orules(self)
        if not still:
            clocks(self)
        self.lastkeys = keys

    def pressed(self, press):
        """A key goes down over a ball at the surface: the dunk, or the push."""
        K = self.K
        T = self.T
        w = self.depth(self.y)
        if press & K_PLUNGE and self.smack_t == 0:
            if w == 1 and self.x > T["dunk"][0] and self.x < T["dunk"][1]:
                self.smack_t = K["SMACK_T"]
                self.dunk_n = K["DUNK_N"]
                self.fside[0] = self.fside[1] = 0        # (nobody asks them till it is over: what they knew would be old)
                self.vy = K["DUNK_V"]
                self.vx = r16((self.x - 40960) * K["DUNK_K"])
                self.emit(EV_DUNK)
            else:
                self.emit(EV_SMACK)
        k = press & (K_LEFT | K_RIGHT)
        if w == 1 and self.push_t == 0 and (k == K_LEFT or k == K_RIGHT):
            if k == K_LEFT:                              # where that key's own fin cannot reach it, it is pushed the way the key says
                if self.x > 38400:                       # x 150: 10 past the left fin's tip
                    if self.vx > -K["PUSH_V"]:
                        self.vx = -K["PUSH_V"]
                    self.push_t = K["PUSH_T"]
                    self.emit(EV_PUSH, 0)
            elif self.x < 43520:                         # x 170
                if self.vx < K["PUSH_V"]:
                    self.vx = K["PUSH_V"]
                self.push_t = K["PUSH_T"]
                self.emit(EV_PUSH, 1)

    def snapshot(self):
        """Every word of the state."""
        s = 0
        for i in range(8):
            s |= (self.fside[i] + 1) << (2 * i)
        return [self.x, self.y, self.vx, self.vy, self.fx, self.fy, self.state, self.timer, self.hold, self.clip, self.clipon] + self.fp + [
            s, self.fdown, self.fon, self.band, self.reg, self.wet, self.charge, self.path, self.leg, self.legn, self.tx, self.ty, self.dx, self.dy,
            self.dunk_n, self.air, self.nip] + self.waves + self.wavef + [
            self.bump0, self.bump1, self.bump2, self.beat, self.lap, self.rush] + self.gx + self.gy + [
            self.th, self.thn, self.thk, self.hx, self.hy, self.divek, self.divel, self.dvx, self.dvy, self.shk, self.shd, self.shx, self.shy, self.botx,
            self.dirt, self.dropx, self.dropy, self.dropv, self.seed, self.tenth, self.score, self.ball, self.got] + self.blows + [
            self.gulls, self.sunlap, self.suns, self.rides, self.pearls, self.golds, self.spouts, self.whale, self.pot, self.top, self.fed, self.caught,
            self.extra, self.first, self.lit, self.saved, self.setn, self.side, self.safe_t, self.hang_t, self.sun_t, self.turn_t, self.push_t,
            self.smack_t, self.boat_t, self.dive_t, self.dirt_t, self.splat_t] + self.toss_t + [
            self.set_t, self.shoal_t, self.thief_t, self.shoals, self.letters, self.botn]


FIELDS = ("x y vx vy fx fy state timer hold clip clipon fp0 fp1 fp2 fp3 fp4 fp5 fp6 fp7 fside fdown fon band reg wet charge path leg legn tx ty dx dy "
          "dunk_n air nip wave0 wave1 wavef0 wavef1 bump0 bump1 bump2 beat lap rush gx0 gx1 gx2 gy0 gy1 gy2 th thn thk hx hy divek divel dvx dvy shk shd shx "
          "shy botx dirt dropx dropy dropv seed tenth score ball got blows0 blows1 blows2 gulls sunlap suns rides pearls golds spouts whale pot top fed "
          "caught extra first lit saved setn side safe_t hang_t sun_t turn_t push_t smack_t boat_t dive_t dirt_t splat_t toss_t0 toss_t1 set_t shoal_t "
          "thief_t shoals letters botn").split()


# ================================================================== rules ==
def pts(S, n):
    """Five times while he hangs eight."""
    S.score += n * 5 if S.hang_t else n
    if S.score > SCORE_MAX:
        S.score = SCORE_MAX


def won(S, f):
    """A blow towards fin f, or the ball in the clam: 1 if that fin was still to be won."""
    K = S.K
    if S.got >> f & 1:
        return 0
    if f < 3:
        S.blows[f] += 1
        if S.blows[f] < NEED[f]:
            pts(S, 1000)
            S.emit(EV_MORE, f)
            return 1
    S.got |= 1 << f
    S.fon |= 4 << f
    pts(S, 25000)
    if S.safe_t < K["FIN_SAFE"]:                         # a while with nothing to lose
        S.safe_t = K["FIN_SAFE"]
    S.emit(EV_FIN, f)
    if S.got == 63:
        if S.sun_t:
            S.sun_t = 0
            S.gulls = 0
            S.emit(EV_SUNEND)
        S.hang_t = S.safe_t = K["HANG_T"]
        S.emit(EV_HANG)
        S.pause(H_HANG)
    return 1


def hang_over(S):
    """Everybody takes their own back."""
    if S.pot < 2:
        S.pot = 2
    S.got = 0
    S.blows = [0, 0, 0]
    S.fon = 3
    for i in range(2, 8):
        S.fp[i] = 0
        S.fd[i] = 0
        S.fside[i] = 0
    S.emit(EV_HANGEND)


def lose(S, how):
    """The ball is lost; but a fed friend has it out of there, once, and there is a while when it comes back."""
    if how == URCHIN and S.fed & 1:
        S.fed &= ~1
        S.emit(EV_SCOOP, 0)
        S.carry(P_URCHIN)
        return
    if how == CRAB and S.fed & 2:
        S.fed &= ~2
        S.emit(EV_SCOOP, 1)
        S.carry(P_CRAB)
        return
    if S.safe_t:
        S.emit(EV_SAVED, how)
        S.serve(1)
        return
    S.emit(EV_LOST, how)
    if S.extra:
        S.extra = 0
        S.emit(EV_BALL)
        S.serve(0)
        return
    S.ball += 1
    if S.ball > S.balls:
        S.state = ST_OVER
        S.clip = H_GAMEOVER
        S.clipon = 0 if S.y < 92160 else 1
        S.emit(EV_GAMEOVER)
        return
    S.serve(0)


def light(S, n):
    """A light on gull n; with all three, the first time, a SUNDAY SET; after that they want it twice."""
    K = S.K
    if S.hang_t or S.sun_t or S.gulls >> n & 1:
        return
    S.gulls |= 1 << n
    pts(S, 500)
    S.emit(EV_LIT, n)
    if S.gulls != 7:
        return
    if S.suns and not S.sunlap:
        S.sunlap = 1
        S.gulls = 0
        S.emit(EV_AGAIN)
        return
    S.sunlap = 0
    S.sun_t = K["SUN_T"]
    if S.safe_t < K["SAFE_T"]:
        S.safe_t = K["SAFE_T"]
    if S.suns < MANY:
        S.suns += 1
    S.set_t = K["SUN_SET"]
    S.setn = 1
    pts(S, 10000)
    S.emit(EV_SUN)
    if S.state == ST_PLAY:
        S.pause(H_SUNSET)


def gull(S, n):
    K = S.K
    if S.dirt == 0 and S.dropy == 0 and S.splat_t == 0 and S.dirt_t == 0 and (S.y >> 2) < S.gy[n] - 230 and S.rnd(10) < 3:
        S.dirt = n + 1                                   # hit from above (3 lines and more): it will let something go
        S.dirt_t = K["DIRT_T"]
    pts(S, 100)
    if S.first:
        S.first = 0
        if n == S.lit:
            pts(S, 5000)
            S.emit(EV_THROW)
    light(S, n)


def person(S, f, side):
    """The pelican, the boy, the diver, the wreck, the moray: a blow."""
    K = S.K
    if side >= 0 and S.state == ST_PLAY and S.toss_t[side] == 0 and S.got >> f & 1 and S.got >> (f + 2) & 1:
        S.toss_t[side] = K["TOSS_T"]                     # with no fin of theirs left to win, and the top one won: UPSTAIRS
        pts(S, 1000)
        S.emit(EV_TOSS, side)
        S.carry(P_TOSSR if side else P_TOSSL)
        return
    if won(S, f):
        return
    pts(S, 500)
    if f == BOAT and S.x > 60416 and S.state == ST_PLAY:     # x 236: with the duck gone there is a hole, and gold behind it
        S.carry(P_HOLE)


def orules(S):
    """The step's events, in order; what they add is read in the same pass."""
    K = S.K
    i = 0
    while i < len(S.ev):
        e = S.ev[i]
        i += 1
        code = e >> 8
        arg = e & 255
        if code == EV_FLIP:
            S.top = 1 if arg == LEFT3 or arg == RIGHT3 else 0
        elif code == EV_GULL:
            gull(S, arg)
        elif code == EV_GONDOLA:
            if S.hang_t and S.state == ST_PLAY:          # its doors hang open
                S.x, S.y = S.T["gondola_in"]
                S.vx = S.vy = 0
                S.emit(EV_ABOARD)
                S.hold_for(H_GONDOLA, 0)
            elif S.top:
                S.top = 0
                if S.pot < MANY:
                    S.pot += 1
                pts(S, 5000)
                S.emit(EV_KNOCK)
            else:
                pts(S, 500)
        elif code == EV_PELICAN:
            person(S, PELICAN, 0)
        elif code == EV_BOY:
            person(S, BOY, 1)
        elif code == EV_DIVER:
            person(S, DIVER, -1)
        elif code == EV_MORAY:
            person(S, MORAY, -1)
        elif code == EV_BOAT:
            if S.boat_t == 0:
                S.boat_t = K["BOAT_T"]
                person(S, BOAT, -1)
        elif code == EV_EYE:
            S.whale += 1
            S.air = K["AIR"]
            if S.whale < 2:
                pts(S, 5000)
                S.emit(EV_STIR)
            else:                                        # awake: it blows, and up the ball goes to a top fin, one that is won if one is
                S.whale = 0
                if S.spouts < MANY:
                    S.spouts += 1
                pts(S, 15000 * S.spouts)
                S.emit(EV_SPOUT)
                if S.state == ST_PLAY:
                    S.vx = S.vy = 0
                    S.hold_for(H_SPOUT, 1)
        elif code == EV_SHUT:
            if S.state == ST_PLAY:
                S.x, S.y = S.T["clam_in"]
                S.vx = S.vy = 0
                S.hold_for(H_PEARL if S.got >> CLAM & 1 else H_SHUT, 1)
        elif code == EV_CAUGHT:                          # worth less the longer it had it
            pts(S, 1000 * (20 - ((S.thk * K["FLY_PAY"] + 32768) >> 16)))
            S.hx = S.gx[arg]
            S.hy = S.gy[arg]
            S.th = TH_HOME
            S.thk = 0
            S.thief_t = K["THIEF_T"]
            if S.caught < MANY:
                S.caught += 1
            if S.caught == 3:
                S.extra = 1
                S.emit(EV_EXTRA)


def bottle_moves(S):
    """It goes the way the current goes, and past either edge it is gone."""
    K = S.K
    S.botx += K["BOTTLE_V"] if S.side > 0 else -K["BOTTLE_V"]
    if S.botx < 56 * 64 or S.botx > 264 * 64:
        S.botx = 0


def letter(S):
    """The ball has opened a bottle."""
    n = S.letters
    S.letters = n + 1 if n < 4 else 0
    S.botx = 0
    pts(S, 3000)
    S.emit(EV_LETTER, n)
    if n == 0:                                           # FISH FOR ALL
        S.fed = 3
        S.emit(EV_FED, 3)
    elif n == 1:                                         # THE BIG ONE
        S.swell(1)
        S.emit(EV_SWELL, 2)
    elif n == 2:
        pts(S, 50000)
    elif n == 3:                                         # GULLS LIT
        if S.hang_t == 0 and S.sun_t == 0:
            S.gulls = 3
            S.sunlap = 1
            gull(S, 2)
    else:                                                # IT WAKES
        S.whale = 1
        S.emit(EV_STIR)


def clocks(S):
    """What the step's end looks at while no clip has the ball: a loose ball's air, the edges, the bottle and the shoal; what a gull let go; and at
    the end of a tenth every clock."""
    K = S.K
    T = S.T
    if S.dropy:
        S.dropv += K["DROP_G"]
        S.dropy += S.dropv
        if S.dropy > K["DROP_END"]:
            S.dropy = 0
            S.splat_t = K["SPLAT_T"]
            S.emit(EV_SPLAT)
    if S.state == ST_PLAY:
        w = S.wet
        if w == 2:
            if S.y > T["breath"]:
                S.air -= 1
                if S.air == 0:
                    S.emit(EV_FLAT)
                    S.carry(P_FLAT)
                    S.clip = H_FLAT
                    S.clipon = 1
                    return
            elif S.air < K["AIR"]:
                S.air += K["AIR_IN"]
            if S.shk and S.shoal_met():
                S.shk = 0
                S.shoal_t = K["SHOAL_ATE"]
                pts(S, 2000)
                if S.fed & 1 == 0:
                    S.fed |= 1
                    S.emit(EV_FED, 0)
                elif S.fed & 2 == 0:
                    S.fed |= 2
                    S.emit(EV_FED, 1)
                else:
                    pts(S, 8000)
                    S.emit(EV_FED, 2)
            if S.splat_t and S.splat_t < K["SPLAT_WET"] and S.y > 116736:      # line 380: he puts his head down to look
                clean(S)
        elif S.air < K["AIR"]:
            S.air += K["AIR_IN"]
        if S.air > K["AIR"]:
            S.air = K["AIR"]
        if S.botx and S.y > 88781 and S.y < 97997:       # 15 lines either side of the bottle's
            d = (S.x >> 2) - S.botx
            if d < 960 and d > -960:
                letter(S)
                if S.state != ST_PLAY:
                    return
        if w == 1 and (S.x < T["edge"][0] or S.x > T["edge"][1]):
            S.nip += 1
            if S.nip > K["NIP"]:
                S.nip = 0
                lose(S, URCHIN if S.x < T["edge"][0] else CRAB)
        else:
            S.nip = 0
    else:
        S.nip = 0
    S.tenth -= 1
    if S.tenth == 0:
        S.tenth = K["TENTH"]
        tenth(S)


def clean(S):
    S.splat_t = 0
    pts(S, 2500)
    S.emit(EV_CLEAN)


def tenth(S):
    """A tenth of a second has gone by."""
    K = S.K
    S.bump2 = S.bump1
    S.bump1 = S.bump0
    S.bump0 = 0
    for k in ("safe_t", "push_t", "smack_t", "boat_t", "dive_t", "dirt_t", "thief_t"):
        v = getattr(S, k)
        if v:
            setattr(S, k, v - 1)
    for i in (0, 1):
        if S.toss_t[i]:
            S.toss_t[i] -= 1
    wait = S.state == ST_WAIT                            # a mode's clock stands while there is no ball
    if S.hang_t and not wait:
        S.hang_t -= 1
        if S.hang_t == 0:
            hang_over(S)
    if S.sun_t and not wait:
        S.sun_t -= 1
        if S.sun_t == 0:
            S.gulls = 0
            S.set_t = K["SUN_REST"]
            S.setn = 0
            S.emit(EV_SUNEND)
    if S.turn_t:
        S.turn_t -= 1
        if S.turn_t == 0:
            if S.botx == 0:                              # it comes in where the current has run to till now, and will be coming from
                if S.botn == 0:
                    bottle(S)
                S.botn = S.botn + 1 if S.botn + 1 < K["BOTTLE_EVERY"] else 0
            S.side = -S.side
            S.emit(EV_TURN, 1 if S.side > 0 else 0)
    # the sets: small, small, big, and then a lull. A Sunday Set has no lull: small, big, small, big
    if S.set_t and not (wait and S.sun_t):
        S.set_t -= 1
    if S.set_t == 0 and not wait:
        if S.sun_t and S.setn == 0:
            S.setn = 1
        n = S.setn
        S.swell(n == 2)
        S.emit(EV_SWELL, n)
        S.set_t = K["SET_T"][0] if S.sun_t else K["SET_T"][n]
        if n == 2:
            S.turn_t = K["TURN_T"]
        S.setn = n + 1 if n < 2 else 0
    # what a gull lets go, over his head; and the big wave has it off him
    if S.dirt:
        n = S.dirt - 1
        d = S.gx[n] - 158 * 64
        if d < 26 * 64 and d > -26 * 64:
            S.dirt = 0
            S.dropx = S.gx[n]
            S.dropy = (((S.gy[n] * 54613) >> 16) << 2) + 2048
            S.dropv = K["DROP_V"]
            S.emit(EV_DROP, n)
    if S.splat_t:
        S.splat_t -= 1
        if S.splat_t and S.splat_t < K["SPLAT_WET"]:
            for i in (0, 1):
                if S.wavef[i] & W_BIG and S.waves[i] > K["COME"]:
                    clean(S)
                    break
    if THIEVES and S.th == TH_NONE and S.thief_t == 0 and S.state == ST_PLAY and S.hang_t == 0 and S.sun_t == 0:
        S.steal()
    if S.shk == 0:
        if S.shoal_t:
            S.shoal_t -= 1
        if S.shoal_t == 0:
            S.shd = 0 if S.shoals else 1
            S.shoals ^= 1
            S.shoal_moves()
            S.emit(EV_SHOAL, S.shd)


def bottle(S):
    S.botx = 255 * 64 if S.side > 0 else 65 * 64
    S.emit(EV_BOTTLE, 1 if S.side > 0 else 0)


def new(rate=140, seed=1, table=None):
    import otable
    t = table or otable.load()
    return OSim(t, build_constants(rate, t), seed)


if __name__ == "__main__":
    for rate in (140, 120, 100):
        K = new(rate).K
        print("%d a second: %s" % (rate, " ".join("%s=%s" % (k, str(v).replace(" ", "")) for k, v in sorted(K.items()))))
