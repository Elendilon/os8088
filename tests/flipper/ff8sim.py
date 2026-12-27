"""The eight-flipper test table's MODEL (FLIPPER-SPEC 119.6; ff8fins.asm is its port).

EIGHT WAYS' map and flippers, and its model's own two routines for them, INHERITED AS THEY ARE:
docs/plans/floppy-flipper/surf/model/osim.py fins_move and flipper_hit. Round them a step that
stands in for the table's: a ball that falls over the sea and rises under it, put at another place
every T_STAY steps, with some of the flippers there and some not.
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SURF = ROOT / "docs/plans/floppy-flipper/surf"
sys.path.insert(0, str(SURF / "model"))
import osim                                                         # noqa: E402
import otable                                                       # noqa: E402
from osim import COS, SIN, K_PLUNGE, ST_PLAY, ffsim, r14            # noqa: E402

PLACES = 24
FIELDS = "x y vx vy fp0 fp1 fp2 fp3 fp4 fp5 fp6 fp7 side0 side1 side2 side3 side4 side5 side6 side7 band held fdown fon left at dunk".split()


def table():
    """The compiled table (otable.py's), with where this one puts its ball: PLACES of (x, y, vx, vy, which are there)."""
    if "t" not in _T:
        t = _T["t"] = otable.load()
        t["places"] = places(t)
    return _T["t"]


_T = {}


def build_constants(rate, t):
    K = osim.build_constants(rate, t)
    K.update(T_G=round(306 * 256.0 / rate / rate), T_L=-round(150 * 256.0 / rate / rate), T_STAY=rate * 3 // 4)
    return K


def places(t):
    """Two for each flipper - over it and under it, falling (or rising) onto it - and eight more anywhere; each in a free cell. The two pairs
    that take turns in the store are there or not; the other four, which the plate has at rest, always."""
    out, rnd = [], random.Random(8)

    def free(x, y):
        return t["data"]["map0"][(y * 5 // 6 >> 9) * t["cols"] + (x >> 9)] == 0
    for n in range(16):
        f = t["flippers"][n >> 1]
        a = (f["rest"] + f["dir"] * f["home"]) & 1023
        up = -1 if n & 1 == 0 else 1
        for tries in range(200):
            u, d = f["len"] * (40 + rnd.randrange(50)) // 100, (6 + rnd.randrange(3 + tries // 4)) * 256 + f["rb"]
            nx, ny = (-SIN[a], COS[a]) if COS[a] * up > 0 else (SIN[a], -COS[a])
            x, y = f["px"] + r14(u * COS[a] + d * nx), f["py"] + r14(u * SIN[a] + d * ny)
            if 0 < x < 320 * 256 and free(x, y):
                break
        else:
            raise AssertionError("no place by flipper %d" % (n >> 1))
        out.append((x, y, rnd.randrange(-300, 300), -up * rnd.randrange(100, 700), 15 | rnd.randrange(16) << 4 | 1 << (n >> 1)))
    while len(out) < PLACES:
        x, y = rnd.randrange(12 * 256, 308 * 256), rnd.randrange(20 * 256, 640 * 307)
        if free(x, y):
            out.append((x, y, rnd.randrange(-900, 900), rnd.randrange(-900, 900), 15 | rnd.randrange(16) << 4))
    order = list(range(PLACES))
    rnd.shuffle(order)
    return [out[i] for i in order]


class Sim(osim.OSim):
    def __init__(self, t, K):
        self.met = {}
        osim.OSim.__init__(self, t, K)

    def reset(self, seed=1):
        osim.OSim.reset(self, seed)
        self.state, self.x, self.y, self.vx, self.vy = ST_PLAY, 0, 0, 0, 0
        self.left, self.at, self.fon, self.ev = 1, PLACES - 1, 15, []

    def emit(self, code, arg=0):                    # (what the map says is said: the inherited move's own)
        self.ev.append(code << 8 | arg)

    def step(self, keys):
        K = self.K
        self.t += 1
        self.ev = []
        self.keys = keys
        press = keys & ~self.lastkeys
        if self.dunk_n:
            self.dunk_n -= 1
        if not self.dunk_n and press & K_PLUNGE:
            self.dunk_n = K["DUNK_N"]
            self.fside[0] = self.fside[1] = 0
        self.left -= 1
        if not self.left:
            self.left = K["T_STAY"]
            self.at = (self.at + 1) % PLACES
            self.x, self.y, self.vx, self.vy, self.fon = self.T["places"][self.at]
        self.fins_move(keys)
        self.vy += K["T_G"] if self.y <= self.T["wet0"] else K["T_L"]
        if self.clamp() > K["SUB_V"]:
            self.move(self.vx >> 1, self.vy >> 1, 1)
            self.move(self.vx - (self.vx >> 1), self.vy - (self.vy >> 1), 1)
        else:
            self.move(self.vx, self.vy, 0)
        x0, y0, y, b = self.x, self.y, self.y, 0
        for i in range(4):
            if self.BAND[i][0] <= y <= self.BAND[i][1]:
                b = i + 1
        if b != self.band:
            self.band = b
            self.fside = [0] * 8
        if b:
            for i in self.BANDS[b - 1]:
                if self.fon >> i & 1 and not (i < 2 and self.dunk_n):
                    self.meet(i)
        self.clamp()
        if self.cell(0, self.x, self.y):
            self.x, self.y = x0, y0
            self.fside = [0] * 8
            self.met["pinched"] = self.met.get("pinched", 0) + 1
        self.lastkeys = keys

    def meet(self, i):
        """flipper_hit, and what of it a script has met: a strike up and one down by fins that go either way, one let by, one gone through."""
        n, was, v = len(self.ev), self.fside[i], (self.vx, self.vy, self.x, self.y)
        self.flipper_hit(i)
        F = self.FL[i]
        if len(self.ev) > n:
            self.say("%s struck%s" % (F["name"], " down" if self.fd[i] < 0 else ""))
        elif v != (self.vx, self.vy, self.x, self.y):
            self.say("%s touched" % F["name"])
        elif not F["both"] and self.fside[i] == -F["dir"] != was:
            self.say("%s let by, or behind it" % F["name"])

    def say(self, k):
        self.met[k] = self.met.get(k, 0) + 1

    def snap(self):
        return ([self.x, self.y, self.vx, self.vy] + self.fp + self.fside
                + [self.band, 3 if self.dunk_n else 0, self.fdown, self.fon, self.left, self.at, self.dunk_n])


def script(n, seed=5):
    """A hand's keys: each Shift held and let go for a while of its own, Space now and then."""
    r, out, k, till = random.Random(seed), [], 0, [0, 0, 0]
    for t in range(n):
        for b in range(3):
            if t >= till[b]:
                k ^= 1 << b
                till[b] = t + (r.randrange(2, 60) if b < 2 else r.randrange(3, 12) if k & 4 else r.randrange(60, 400))
        out.append(k)
    return out


def record(rate, n, seed=5):
    """-> (inputs, [[the snapshot, the events] a step], what was met)"""
    t = table()
    S = Sim(t, build_constants(rate, t))
    keys, got = script(n, seed), []
    for k in keys:
        S.step(k)
        got.append((S.snap(), S.ev))
    return keys, got, S.met


if __name__ == "__main__":
    for rate in (140, 120, 100):
        _, _, met = record(rate, 60000)
        print(rate, len(met), sorted(met.items()))
