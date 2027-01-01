#!/usr/bin/env python3
"""EIGHT WAYS on the glass (FLIPPER-SPEC 120.8): every finished frame of a run against the table's picture, the eight
flippers in their poses and the ball, ALL COLOURS JUDGED on the VGA - each entry the colour its own end of the
table has there, each run whole in the picture the state says, or - what the module turns by its clock - in any of its own.

    python3 tests/flipper/ffo1.py [vga|cga|herc ...] [--images N]
    python3 tests/flipper/ffo1.py vga --look          # pictures of a game as it is played, and no judging
    python3 tests/flipper/ffo1.py vga --story [FROM] [--images N]        # the cast and the loose things, over ffo3.py's staged game (FLIPPER-SPEC 120.19)
    python3 tests/flipper/ffo1.py --race              # the view leaves an end as the blank begins (120.20); --break race
    ... --break shape | wave | turn | piece | fins | owes    # one thing wrong on purpose, to see it fail: a band of the clean copies moved; a
                                                      # wave taken to be 1.2 s on; the coming pair's runs not written; with
                                                      # --story: a piece of the cast said to be written and not; a bird left where a fin moves

It is played by a script's keys, and what a script would seldom meet is staged: all eight flippers there, the ball sent the length
of the table and back at three speeds, a wave of each size, HANG EIGHT's light and the deep's. FF_NOBUILD=1: build/fftest/eightvga360.img and eightcga360.img are there.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
os.environ.setdefault("OS88_BOOTCACHE", "0")
os.environ.setdefault("FF_TESTDIR", str(ROOT / "build/fftest"))
import ffs1                # noqa: E402  (how a glass is judged; it describes ESCAPEMENT)
import ffo2                # noqa: E402  (...and this describes ours, over it)
import ffe1                # noqa: E402
import ffsurf              # noqa: E402

M, T, A = ffo2.M, ffsurf.describe(), ffsurf.A
T.use(card_desc=ffs1.ffesc._CARD_DESC)
FIELDS = ffo2.OSIM.FIELDS


class Game(ffo2.Game):
    def state(self):
        st = super().state()
        if self.card != "vga":                     # (a box that is due goes when there is time: what the GLASS has of each)
            st["pose"] = tuple(self.m.read(self.vat("ffv_gp"), ffsurf.NFL))
        st["on"] = self.m.read(self.eat("fin_on"), 1)[0]
        if self.card == "vga":                     # (what the module shows, which may not be what was asked)
            st["ask"], st["cam"] = st["cam"], self.word(self.vat("ffv_cur"))
            st["left"], st["cur"] = self.m.read(self.vat("ffv_zleft"), 1)[0], self.m.read(self.vat("ffv_zcur"), 1)[0]
            b = self.m.read(self.eat("ffo_pl"), A["FFPL_ZSIZE"])
            st["show"] = b[0], bytes(b[A["FFPL_FR"]:A["FFPL_ON"]]), bytes(b[A["FFPL_ON"]:A["FFPL_WHITE"] + 2])
            v = self.m.read(self.eat("ffov_pic") + ffsurf.SC.SLOTS.index("MOUTH"), 1)[0]         # his mouth, and who stands (ffocv.inc): a picture each, whole
            st["cast"] = (0 if v == 0xFF else v - ffsurf.SC.FIRST["MOUTH"],) + tuple(self.m.read(self.eat("ffov_bshow"), len(ffsurf.SC.BOXES)))
            b = self.m.read(self.vat("ffv_ls"), A["FFLO_MAX"] * 16)            # ffloose.inc LS_*: a loose thing's picture, its place and line
            st["loose"] = tuple(struct.unpack_from("<Hhh", b, 16 * i + 10) if b[16 * i + 8] else None for i in range(len(ffsurf.SC.SLOTS) - 2))
            v = [self.word(self.vat(n)) for n in ("sp_t", "sp_b", "sp_ua", "sp_row")] if self.m.read(self.vat("sp_up"), 1)[0] else None
            if v:                                  # the whale's column (tests/flipper/ffspout.py has that): its lines, and where each stands; and as it was an image ago
                px = self.m.read(self.vat("sp_px"), 116)
                self.jet = getattr(self, "jet", {}) | {y: 4 * v[2] if y < v[3] else px[y - 484] for y in range(max(0, v[0] - 24), min(v[1] + 1, 600))}
            elif getattr(self, "jet", None) and self.gone:
                self.jet = {}
            self.gone = not v
            st["jet"] = dict(getattr(self, "jet", {}))
            if os.environ.get("FF_LOG"):           # (what the last images were, said with the first that is wrong)
                lf = self.word(self.vat("ffv_lfst"))
                R = lambda n, k: self.m.read(self.eat(n) if n in self.e else self.vat(n), k).hex()     # noqa: E731
                self.log = getattr(self, "log", [])[-40:] + ["%d ask %d cam %d per %d %s po %s pic %s half %s lh %s quiet %s long %s on %s y %s" % (
                    st["frames"], st["ask"], st["cam"], st["per"], st["loose"][:7], self.m.read(self.vat("ffv_po") + lf, 16).hex(), R("ffov_pic", 7), R("ffov_need", 1), R("ffv_lhalf", 1), R("ffe_quiet", 1), R("ffe_long", 1), R("ffv_lon", 1), R("ffov_y", 12))]
        return st


class Picture(ffs1.Picture):
    CGA16 = ffs1.Picture.CGA16
    MOODS = [c["colours"] for c in ffsurf.cards()[0]["cga_sets"]]

    def __init__(self, card):
        super().__init__(card)
        self.casts = []
        self.most, self.story = 20, None
        self.met, self.told_of, self.shot, self.last = {}, set(), set(), set()              # what of the cast and the loose things a judged view had
        if card != "vga":
            return
        np = self.np
        mouths, boxes = ffsurf.stand()
        x, y = ffsurf._P["mouth"]
        self.plate, self.pieces, self.poses = self.art.copy(), [], []
        for i, (name, x, y, pics, names) in enumerate([("mouth", x, y, mouths, list(ffsurf.art_()["mouths"]))] + [
                (n.lower(), x, y, pics, ["%s" % (q[0] if isinstance(q, tuple) else q) for q in dict(ffsurf.SC.BOXES)[n]]) for n, x, y, pics, _ in boxes]):
            ads, them = None, []                        # who stands: his box, its addresses, and each picture of it with the plate where that writes nothing
            for p in pics:
                g, m = self.plate.copy(), np.zeros((640, 320), bool)
                win = np.s_[y:y + p.shape[0], x:x + p.shape[1]]
                g[win] = np.where(p != ffsurf.SC.HOLE, p, g[win])
                m[win] = p != ffsurf.SC.HOLE
                ads = np.nonzero(m.reshape(-1, 4).any(1))[0]
                them.append((ads, g.reshape(-1, 4)[ads]))
            over = name.upper() in ffsurf.SC.OVER      # (what lies over another: 0 is nothing of it, and each picture has addresses of its own)
            if over:
                them, ads = [(ads[:0], ads[:0])] + them, np.unique(np.concatenate([q[0] for q in them]))
            self.pieces.append((i, ads, them))
            self.poses.append((name, [(q, (k + over,)) for k, q in enumerate(names)], i))
        self.cast = None, None
        self.fins = []                                  # what of a flipper's box is a flipper's: where any of its poses writes
        for f in T.sprites(card):
            b = np.zeros((f["h"], 4 * f["w"]), bool)
            for q in [f["clean"]] + f["bands"]:
                for y0, y1, x0, x1 in q:
                    b[y0:y1, 4 * x0:4 * x1] = True
            self.fins.append(b)
        self.things = [ffsurf.SC.drawn(k, ffsurf.art_()["sprites"], ffsurf.art_()["pal"]) for k in range(ffsurf.SC.NPIC)]
        self.hots = [(hx, hy) for _, hx, hy in ffsurf.SC.pictures(ffsurf.art_()["sprites"], ffsurf.art_()["pal"])]

    def note(self, st):
        if "cast" in st and "maybe" not in st:
            self.casts = self.casts[-3:] + [st["cast"]]
        super().note(st)

    def either(self, obs, st, older):
        """ffs1's; and ONE OF THE CAST WHO IS CHANGING is so piece by piece: every pixel as it was or as it is, the colours as late as they may be."""
        r = super().either(obs, st, older)
        if r[0] and older and "cast" in st and len(set(self.casts)) > 1:
            for v in (older, st):
                bad = None
                for u in dict.fromkeys(self.casts):
                    self.judge(obs, dict(v, cast=u, maybe=True))
                    bad = self.bad if bad is None else bad & self.bad
                if not bad.any():
                    return 0, 0
        return r

    def expect(self, st, fine=False):
        """The plate, who is on it as each piece stands, the flippers, the loose things, the ball."""
        if self.card != "vga" or "cast" not in st:
            return super().expect(st, fine)
        if self.cast[0] != st["cast"]:
            self.cast = st["cast"], self.plate.copy()
            v = self.cast[1].reshape(-1, 4)
            for (_, _, pics), q in zip(self.pieces, st["cast"]):
                if len(pics[q][0]):
                    v[pics[q][0]] = pics[q][1]
        a = self.cast[1].copy()
        for (x, y, boxes), b, p in zip(self.flips, self.fins, st["pose"]):
            a[y:y + b.shape[0], x:x + b.shape[1]][b] = boxes[p][b]
        for q in st["loose"]:
            if q:
                p, x, y = q
                x, y, px = x - self.hots[p][0] + 2 & ~3, y - self.hots[p][1], self.things[p]
                win = a[y:y + px.shape[0], x:x + px.shape[1]]
                win[px != ffsurf.SC.HOLE] = px[px != ffsurf.SC.HOLE]
        keep, self.art = self.art, a
        try:
            return super().expect(dict(st, pose=()), fine)
        finally:
            self.art = keep

    def judge(self, obs, st):
        """ffs1's, but where the whale's column stands, or stood an image ago."""
        r = super().judge(obs, st)
        if r[0] and st.get("jet"):
            xs, c = [*st["jet"].values(), st["bx"], 171], st["cam"]         # (the strip that it, the ball on it and its foam are in: ffspout.py reads that at every refresh)
            self.bad[max(0, min(*st["jet"], st["by"] - 30) - c):max(0, 610 - c), max(0, min(xs) - 26):max(xs) + 30] = False
            n = int(self.bad.sum())
            r = (n, min(n, r[1]), *r[2:])
        return r

    def whole(self, st):
        """What of them is in the view as a picture has it, every piece of it: told as met."""
        lo, hi, new = st["cam"], st["cam"] + 200, set()
        for name, poses, at in self.poses:
            n = len(poses[0][1])
            ads = [self.pieces[at + j][1] for j in range(n)]
            if n and min(q.min() for q in ads) // 80 < hi and max(q.max() for q in ads) // 80 >= lo:
                now = tuple(st["cast"][at:at + n])
                for pose, ids in poses:
                    if now == ids:
                        new.add((name, pose))
        for name, q in zip(ffsurf.SC.SLOTS, st["loose"]):
            if q and lo <= q[2] - self.hots[q[0]][1] and q[2] - self.hots[q[0]][1] + self.things[q[0]].shape[0] <= hi:
                new.add(("loose", q[0]))
        for k in new:
            self.met[k] = self.met.get(k, 0) + 1
        return new

    def colours(self, show):
        """What the 256 entries are at each end, told `show`; and the runs that turn by the clock, any frame of which will do."""
        if show in self.sets:
            return self.sets[show]
        np, a = self.np, ffsurf.art_()
        six = lambda b: np.frombuffer(bytes(v >> 2 for v in b), np.uint8).reshape(-1, 3)      # noqa: E731
        look, frames, lamps = ffsurf.LOOKS[show[0]], show[1], show[2]
        art, rec = six(ffsurf.look_art(look)), ffsurf.runs_by_name()
        base = six(a["pal"].tobytes()).copy()
        base[:64] = art[:64]
        ends = {"top": base, "low": base.copy()}
        ends["low"][48:64] = art[64:]

        def put(n, c):
            r = rec[n]
            for z in ("top", "low"):
                if r["zone"] in (None, z):
                    ends[z][r["start"]:r["start"] + r["n"]] = c
        for k, n in enumerate(ffsurf.STATERUNS):
            own = ffsurf.frames(n, look)
            past = frames[k] - (len(ffsurf.LOOKS[:3]) - show[0]) * len(own)       # (into what stands behind the last look's round: waves, the splash, his moods)
            put(n, six(own[frames[k]] if frames[k] < len(own) else ffsurf.behind(n)[past]))
        for k, n in enumerate(ffsurf.LAMPRUNS):
            on, off = six(rec[n]["on"]), six(rec[n]["off"])
            put(n, np.array([on[i] if lamps[k] >> i & 1 else off[i] for i in range(rec[n]["n"])], np.uint8))
        turn = [(rec[n]["start"], rec[n]["n"], rec[n]["zone"], [six(f) for f in ffsurf.frames(n, look)]) for n in ffsurf.CYCLERUNS]
        turn.append((64, 16, None, [np.frombuffer(T.ball_palette(), np.uint8).reshape(16, 3)] + [six(f) for f in ffsurf.flare()[0]]))
        self.sets[show] = ends, turn
        return self.sets[show]


def poke(g, **words):
    for n, v in words.items():
        g.m.write(g.eat(n), struct.pack("<H", v & 0xFFFF))


FULL = 1400
LAGS = (9, 14, 20, 36)                              # images a colour may be owed for, tried in turn
LATEST = LAGS[-1]
GLIDE = 80                                          # every so many images the ball is sent the length of the table and back...
SPEEDS = (8, 14, 24)                                # ...so many lines an image


MUST = {"his cave": ["moray moray-in"], "the gondola's door": ["car car-open"], "the gold": ["boat gold0"], "the pearl": ["clam clam-pearl"], "the diver": ["loose %d" % k for k in range(12)],
        "a splash": ["loose %d" % k for k in (26, 27, 28)], "a crest": ["loose 29", "loose 30"], "what a gull lets go": ["loose 32"], "feathers": ["loose 34", "loose 35", "loose 36"],
        "that on his head": ["splat splat%d" % k for k in range(4)], "under the board": ["loose %d" % k for k in range(37, 45)], **{"his %s" % n: ["mouth " + n] for n in "wry smile grin o grit puff".split()}}


class Story:
    every = int(os.environ.get("FF_EVERY", 4))     # (one image in so many is judged: what is met is met for a tenth of a second and more)

    # ...or tests/flipper/ffo3.py's staged game (--story), its keys and its stages, an image at a time: what the cast and the loose things are seen in

    def __init__(self, card, first=0):
        import ffo3
        import ffo6
        self.o3, self.o6, self.card, self.first, self.script = ffo3, ffo6, card, first, ffo3.story(card)[first:]
        self.age = 0

    def begin(self, ui):
        self.q = q = self.o3.Rig(ui, self.card)
        C = type("C", (), dict(S=self.o3.Rule(self.card).S))
        self.o6.begin(q, C)
        q.put("ffe_tin", bytes([self.script[0][0]] * 2)); q.put("ffe_tgo", b"\3")
        q.m.bp_exec(q.heard); q.m.run()
        assert q.m.wait_stop(60) == "breakpoint"
        self.o6.begin(q, C)
        return q.g

    def act(self, i):
        keys, f = self.script[i]
        self.age += 1                               # (images since the last stage: it is a cut, and he had no time to get up)
        if f:
            self.age = 0
            self.q.stage(f)
            if self.card == "vga":                  # (A BOX OF THE BALL'S WAS PATCHED TO ONE that is owed out of the view: it is so in one image of twenty)
                g = self.q.g
                owed, touch = g.m.read(g.vat("ffv_po"), ffsurf.NFL), bytearray(g.m.read(g.vat("ffv_ptouch"), ffsurf.NFL))
                g.m.write(g.vat("ffv_ptouch"), bytes(t or bool(o) for t, o in zip(touch, owed)))
        self.q.put("ffe_tin", bytes([keys] * 2)); self.q.put("ffe_ti", b"\0\0")
        self.q.put("ffe_owe", b"\0")


class Stage:
    """What the run has staged for it, by the image."""

    def __init__(self, g):
        self.g, self.down = g, 0

    def act(self, i):
        g, m = self.g, self.g.m
        k = (1 if i // 9 % 3 == 0 else 0) | (2 if (i + 4) // 11 % 3 == 1 else 0)
        for bit, name in ((1, "ShiftLeft"), (2, "ShiftRight")):
            if (k ^ self.down) & bit:
                m.key(name, down=bool(k & bit), up=not k & bit)
        self.down = k
        if i == 160:                                # every flipper is there
            m.write(g.eat("fin_on"), b"\xff")
            m.write(g.eat("fin_new"), b"\xff")
            poke(g, ffs_got=63)
        if i % 150 == 40:                           # a wave, small and big by turns
            poke(g, ffs_wave=1, ffs_wavef=(i // 150 & 1) * A["FFOW_BIG"] | A["FFOW_RIGHT"], ffs_set_t=600)
        if i in (520, 1040):                        # HANG EIGHT's light, and back
            poke(g, ffs_hang_t=9000 if i == 520 else 1)
        n, j = divmod(i, GLIDE)
        v = SPEEDS[n // 2 % 3]
        if (n % 4 > 1 or n == 1) and j * v <= 540:  # (the first time with six of them not there yet)
            y = 30 + j * v if n & 1 else 570 - j * v
            m.write(g.eat("ffs_x"), struct.pack("<iihhHH", 160 * 256 if 340 > y > 60 else 118 * 256, y * 307, 0, (v if n & 1 else -v) * 307 // 4, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
            m.write(g.eat("ffp_rkey"), struct.pack("<H", 0xFFFE))
            poke(g, ffs_reg=0, ffs_hold=0, ffs_clip=0, ffs_air=900, ffs_wet=ffo2.OSIM.OSim.depth(ffsurf.sim("vga"), y * 307))
        elif i == 1250:                             # out of breath: the deep's light, till it has sunk
            poke(g, ffs_state=0, ffs_air=2, ffs_wet=2)
            m.write(g.eat("ffs_x"), struct.pack("<ii", 150 * 256, 400 * 307)), m.write(g.eat("ffo_easy"), bytes(4))


TURNS_MOST = 28                                    # runs of ffturn.inc's in an image: two pictures are 24 (a pair has 37, and all of them were 86 ms)


def run(card, images, broken=None, story=None):
    seen, looks, waves, had, ghosts, steady = set(), set(), set(), [], {}, []
    runs_ = [0]
    with ffo2.boot(card) as ui:
        if story:
            g = story.begin(ui)
        else:
            g = Game(ui, card)
            print("==== %s\n  load: %.1f s from Enter to the first frame: %.1f in reads, %.1f unpacking, %d reads" % ((card,) + g.start()))
        m = g.m
        if broken == "turn":                       # (turn_image counts its runs and writes none: `call far` out of it)
            a = g.eat("turn_put")
            m.write(a + m.read(a, 160).index(b"\xFF\x1E"), b"\x90" * 4)
        if broken == "store":                      # (a picture is read from all of its pair's runs: a whole store in one image, as it was)
            m.write(g.eat("ffo") + A["FFO_TURN"] + A["FFTN_NEED"], bytes([0, A["FFTN_MOST"]]) * (4 * A["FFTN_NSIZE"] // 2))
        if broken == "shape":                      # (each clean copy's bands from an address on; a small card's poses from a byte on)
            for i in range(ffsurf.NFL):
                rec = g.vat("ffv_fj") + A["FFJ_FLIP"] + i * A["FFJF_SIZE"]
                if card != "vga":
                    m.write(rec + A["FFJF_AT"], struct.pack("<H", g.word(rec + A["FFJF_AT"]) + 1))
                    continue
                for k in range(ffsurf.MOST):
                    at = g.vat("ffv_fj") + g.word(rec + A["FFJF_ROWS"]) + 2 * T.NPOSE + A["FFBD_B"] + k * A["FFBB_SIZE"] + A["FFBB_AT"]
                    m.write(at, struct.pack("<H", g.word(at) + 1))
        if broken == "piece":                      # (a piece of the cast is said to be written, and is not)
            a = g.vat("cst_write")
            m.write(a, b"\xE8" + struct.pack("<h", g.v["cst_pic"] - g.v["cst_write"] - 3) + b"\xC3")
        if broken == "owes":                       # (the module says no flipper owes anything: with --story)
            m.write(g.vat("ffv_v_pose.owes"), b"\x30\xC0" + b"\x90" * 6)
        if broken == "fins":                       # (a thing that lies by a flipper stays there as it moves)
            m.write(g.eat("ffov_fins"), b"\xC3")
        pic, stage = Picture(card), story or Stage(g)
        pic.story = story
        reads = g.state

        def state():
            """A FIN THAT IS NOT WON IS ON NOBODY'S ARM. (The poses are what the GLASS has, and it is judged by them: they do not say who should be there. Asked of what is read of the
            guest and of nothing else: the judging below tries poses of its own)"""
            st = reads()
            if not steady or steady[0] != st["on"]:
                steady[:] = [st["on"], st["frames"]]
            for k, f in enumerate(T.sprites(card)[:ffsurf.NFL]):
                if k >= ffsurf.OWN and st["frames"] - steady[1] > 8 and f["y"] < st["cam"] + pic.d["view"] and f["y"] + f["h"] > st["cam"]:
                    # (a fin that is won waits, on a VGA, for who had it: ffocv.inc ffov_fin)
                    if (st["pose"][k] == ffsurf.AWAY) == bool(st["on"] >> k & 1) and not (card == "vga" and not g.m.read(g.eat("ffov_fin"), 1)[0] >> k & 1):
                        ghosts.setdefault(f["name"], set()).add(st["frames"])
            return st
        g.state = state
        told = pic.note

        def note(st):
            if "maybe" not in st and (st["frames"], st["pose"], st.get("cast")) not in [(q["frames"], q["pose"], q.get("cast")) for q in had[-12:]]:
                had.append(st)                     # (what the last images were, each once: judging tells of them again)
            if card == "vga":
                runs_.append(g.word(g.eat("turn_n")))
            v = st.get("show")
            if v:
                looks.add(v[0])
                n = len(ffsurf.frames("sea", "noon")) * (3 - v[0])
                if v[1][3] >= n:
                    waves.add(v[1][3] - n)
                if broken == "wave" and n <= v[1][3] < n + 60:      # (...the sea taken to be twelve pictures on: 1.2 s)
                    st = dict(st, show=(v[0], v[1][:3] + bytes([v[1][3] + 12]) + v[1][4:], v[2]))
            for f, p in zip(T.sprites(card), st["pose"]):
                if f["y"] < st["cam"] + pic.d["view"] and f["y"] + f["h"] > st["cam"]:
                    seen.add((f["name"], p))
            told(st)
            if card == "vga" and "maybe" not in st and st["frames"] not in pic.told_of:
                pic.told_of.add(st["frames"])
                new = pic.whole(st)
                if os.environ.get("FF_SHOTS") and st["frames"] % 4 == 0:   # (a picture of each as it is first met)
                    for k in [k for k in new & pic.last if k not in pic.shot]:
                        pic.shot.add(k)
                        g.shot("o1-met-%s-%s.png" % tuple(str(v).replace(" ", "_") for v in k))
                pic.last = new
        pic.note = note
        judge, late = pic.judge, {}

        def judged(obs, st):
            """A colour that is owed is right in its old picture, whole, until its window has room (FLIPPER-SPEC 111.3): how many images that
            is, is found and said. (While the ball's box is at the view's top the box goes first.)"""
            if card != "vga":
                note(st)
                return judge(obs, st)
            note(st)
            told_ = {k: v for k, v in pic.told.items() if st["frames"] - v < LATEST + 8}
            for n in LAGS:
                pic.slow, pic.told = n, dict(told_)
                r = judge(obs, st)
                if not r[0]:
                    break
            pic.told = told_
            if not r[0]:
                late[st["frames"]] = min(n, late.get(st["frames"], 99))
            return r
        pic.judge = judged
        either, behind, beam, said, torn, cut = pic.either, [], [], [], [], []

        def straddles(obs, v):
            """A RING CARD writes an image's boxes after its sync, and when a stroke moves every flipper in the view (or the image ran long, [ffe_long]) the beam
            is at the last of them first: one refresh with a box as the image before had it. -> the pixels of view v that are in none of what the
            last images had there, each flipper and the ball (ffs1.boxes, for more than one box and more than two poses)."""
            off = None
            for p in had[-4:]:                     # (no two flippers' boxes meet: a pixel is one's)
                for q in had[-4:]:
                    o, e = pic.undisplay(obs.copy(), pic.expect(dict(v, pose=p["pose"], **{k: q[k] for k in ("bx", "by", "bfr", "hide")})), v["cam"])
                    y, x = (pic.yoff if card == "herc" else None) or (0, 0)
                    w = o[y:y + e.shape[0], x:x + e.shape[1]] != e
                    off = w if off is None else off & w
            return int(off.sum())

        def pieced(obs, v):
            """The wrong pixels of view v, each piece of the cast taken as whichever of the last images' pictures of it has the fewest."""
            told_, pic.slow, v = pic.told, LAGS[-1], dict(v, maybe=True)      # (the colours as late as they may be: the pieces are what is asked)
            pic.told = {k: n for k, n in told_.items() if v["frames"] - n < LATEST + 8}
            now = dict(pic.told)

            def off(v):
                pic.told = dict(now)
                return judge(obs, v)[0], pic.bad.reshape(-1, 4)
            (best, bad), top = off(v), v["cam"]
            for p in [p for p in range(len(pic.pieces)) if len({h["cast"][p] for h in had[-4:]}) > 1]:
                a = pic.pieces[p][1]
                a = a[(a >= top * 80) & (a < (top + 200) * 80)] - top * 80
                if best and len(a) and bad[a].any():
                    for q in {h["cast"][p] for h in had[-4:]} - {v["cast"][p]}:
                        w = dict(v, cast=v["cast"][:p] + (q,) + v["cast"][p + 1:])
                        n, z = off(w)
                        if n < best:
                            best, bad, v = n, z, w
            pic.told = told_
            return best

        def whole(obs, st, older):
            r = either(obs, st, older)
            if r[0] > 20000 and card == "vga" and max(h["cam"] for h in had[-4:]) - min(h["cam"] for h in had[-4:]) > 60:
                cut.append(r[0])                   # (the staging puts the ball at the table's other end, and the view is cut: that image is late, and the one before it stands a refresh more)
                return 0, 0
            if story and st["frames"] <= LATEST or not story and card == "vga" and st["frames"] - had[0]["frames"] <= 12:   # (the colours told before the first image are nobody's to know)
                return 0, 0
            if card != "vga":
                for v in had[-3:] if r[0] and (any(q["long"] for q in had[-4:]) or len({tuple(q["pose"]) for q in had[-4:]}) > 1) else ():
                    if not straddles(obs, v):
                        beam.append(r[0])
                        return 0, 0
            if r[0] and card == "vga":             # WHO CHANGES does so piece by piece, in the spare time: each is whole as one of the last images
                for v in (older, st):              # had it, or as it is by now
                    if v and len({h["cast"] for h in had[-4:]}) > 1:
                        n = pieced(obs, v)
                        if not n:
                            return 0, 0
                        r = min(r, (n, 0))
                for v in (older, st):              # A VIEW THAT GAVE WAY (111.2: the colours were not in yet) shows lines the engine did not ask for: a fin
                    if v and v["ask"] != v["cam"]:  # in them stands as the glass last had it, whole, and is told with the view it was asked in, an image later
                        v, best = dict(v, pose=list(v["pose"])), r[0]
                        for k, f in enumerate(T.sprites(card)):
                            if v["cam"] - f["h"] < f["y"] < v["cam"] + 200:
                                best, v["pose"][k] = min((judged(obs, dict(v, pose=v["pose"][:k] + [p] + v["pose"][k + 1:]))[0], p) for p in range(len(f["data"])))
                        if not best:
                            behind.append(r[0])
                            return 0, 0
            if r[0] and card == "vga" and any(len({h["cast"][k] for h in had[-4:]}) > 1 for k in range(len(pic.pieces))):
                keep, pic.slow = pic.told, LAGS[-1]
                all_ = {k: n for k, n in keep.items() if st["frames"] - n < LATEST + 8}
                for v in (older, st) if older else ():
                    n = None                       # A PIECE AS THE BEAM WENT BY IT: one refresh, and every pixel as one of the last images had it
                    for h in had[-5:]:
                        pic.told = dict(all_)
                        judge(obs, dict(v, cast=h["cast"], maybe=True))
                        n = pic.bad if n is None else n & pic.bad
                    pic.told = keep
                    if not n.any():
                        beam.append(r[0])
                        return 0, 0
                    # ...or a piece the beam came upon half written: nothing wrong but in those that have just changed. A timer's tick in the writer's few
                    # thousand clocks does it, in one refresh of some hundreds
                    n = n.reshape(-1, 4).copy()
                    for k, (_, a, _) in enumerate(pic.pieces):
                        if len({h["cast"][k] for h in had[-5:]}) > 1:
                            n[a[(a >= v["cam"] * 80) & (a < (v["cam"] + 200) * 80)] - v["cam"] * 80] = False
                    if not n.any() and r[0] < 200:
                        torn.append(r[0])
                        return 0, 0
            if r[0] and card == "vga" and older and len(said) < 12:
                judge(obs, st)
                hit = [(self_[0], k, st["cast"][k], [h["cast"][k] for h in had[-4:]]) for k, (i, a, _) in enumerate(pic.pieces) for self_ in [pic.poses[i]]
                       if pic.bad.reshape(-1, 4)[(a_ := a[(a >= st["cam"] * 80) & (a < (st["cam"] + 200) * 80)] - st["cam"] * 80)].any()]
                if len(said) == 0 and hasattr(g, "log"):
                    print("\n".join(g.log))
                said.append(1)
                print("     (what is wrong lies in: %s; the loose things %s)" % (hit, st["loose"]))
            return r
        pic.either = whole
        r = ffs1.follow(g, pic, images, stage.act, every=story.every if story else 1)
        print("  %d finished frames judged, %d wrong (%d pixels the other end's); views held %d; late %d of %d" % (r + (images,)))
        if beam:
            print("  (%d refreshes with a stroke's boxes, or a piece of the cast, going by the beam: every pixel as one of the last images had it)" % len(beam))
            assert len(beam) * 100 <= r[0], "too many of those"
        if torn:
            print("  (%d with a piece the beam came upon half written: %d pixels at most)" % (len(torn), max(torn)))
            assert len(torn) * 200 <= r[0] or len(torn) < 2, "too many of those"
        if cut:
            print("  (%d refreshes at a cut of the view, with the view before it yet)" % len(cut))
            assert len(cut) <= 4, "too many of those"
        if behind:
            print("  (%d refreshes where the view gave way to its colours and a fin in it stood, whole, as it was left)" % len(behind))
        if card == "vga":
            v = list(late.values())
            print("  every colour is one told in the last %d images in %d of them, %d in %d, %d in %d, %d in %d" % sum(((n, v.count(n)) for n in LAGS), ()))
        if card == "vga":
            print("  %d runs of the turning pairs' store at the most in an image (%d: too many)" % (max(runs_), TURNS_MOST))
        want = {(n, k) for i, (n, p) in enumerate(ffsurf.FINS) for k in range(len(p) + (i >= ffsurf.OWN))}
        print("  %d of the %d poses were in a view (not: %s); the looks %s; %d of a wave's 72 pictures of the sea" % (
            len(want & seen), len(want), sorted(want - seen), sorted(looks), len(waves)))
        if card == "vga":                              # (the image in which one that waited comes: the pose is the next one's)
            ghosts = {k: v for k, v in ghosts.items() if len(v) > 2}
        if ghosts:
            print("  A FIN IS THERE AND IS NOT WON, or is won and is not there: %s" % {k: "%d images" % len(v) for k, v in ghosts.items()})
        m.pause()
        g.shot("o1-%s.png" % card)
        m.run(); m.key("Escape"); m.advance(frames=60)
    if card == "vga":
        names = {n: [q for q, _ in p] for n, p, _ in pic.poses}
        want_ = {(n, q) for n, p in names.items() for q in p} | {("loose", k) for k in range(ffsurf.SC.FIRST["MOUTH"])}
        miss = sorted("%s %s" % q for q in want_ - set(pic.met))
        print("  of the cast's %d poses and the %d loose pictures %d were in a view, whole%s" % (
            len(want_) - ffsurf.SC.FIRST["MOUTH"], ffsurf.SC.FIRST["MOUTH"], len(want_ & set(pic.met)), "; not: " + ", ".join(miss) if 0 < len(miss) < 40 else ""))
        if story and images >= len(story.script) and not broken:
            # (which of them a game has whole in a view is the game's; but of every one who feels something, that he is seen to)
            seen_ = {("%s %s" % q).replace(" gone", "").replace(" fed", "") for q in pic.met}
            no = [who for who, some in MUST.items() if not set(some) & seen_]
            print("  never whole in a view, of what is felt or falls: %s" % (", ".join(no) or "none of it"))
            assert len(no) <= 3, "too many of them"
            assert len(want_ & set(pic.met)) >= 45, "the game showed too few of them"
    assert max(runs_) < TURNS_MOST or broken and broken != "store", "a whole store in one image"
    if images >= FULL and not broken and not story:
        # (the picture in the middle of his own two's stroke, on a small card: an image has four steps there, and may go past it)
        assert not want - seen - ({(n, 3) for n, _ in ffsurf.FINS[:ffsurf.OWN]} if card != "vga" else set()), "the run did not show every pose"
        assert card != "vga" or looks >= {0, 1, 2} and len(waves) >= 45, "the run did not show every light, or the waves"
    return r[0] * (story.every if story else 1) >= images and not r[1] and not ghosts


def look(card):
    """Pictures of a game as it is: the wait, the throw, the fall, the surface; and a few seconds of the script's play."""
    with ffo2.boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        m.run()
        m.advance(frames=60)
        g.shot("o1-%s-look0.png" % card)
        m.key("ShiftLeft", down=True)
        m.advance(frames=36)
        m.key("ShiftLeft", up=True)
        for i in range(1, 13):
            m.advance(frames=24)
            if i % 3 == 0:
                m.key("ShiftLeft", down=True)
                m.advance(frames=6)
                g.shot("o1-%s-look%d.png" % (card, i))
                m.key("ShiftLeft", up=True)
            else:
                g.shot("o1-%s-look%d.png" % (card, i))
            print(i, {k: v for k, v in g.state().items() if k in ("cam", "bx", "by", "miss", "frames")}, "state", g.word(g.eat("ffs_state")))
    return True


HOLD = 1250                     # the race's shortest, x 17 clocks: with it half of its hundred come before the blank (1900 before 126.25's sound in the wait)


def race(broken=None):
    """THE BLANK BEGINS WHILE A BANK IS PUT TOGETHER (FLIPPER-SPEC 120.20): the view sent out of the top end again and again, the engine held a little longer each time between its look at the
    blank and the flip, and the first frames behind each judged. The sixteen lines of the sky with the low end's colours in them are what is looked for."""
    with ffo2.boot("vga") as ui:
        g = Game(ui, "vga")
        g.start()
        m, pic = g.m, Picture("vga")
        m.pause()
        m.write(g.eat("turn_image"), b"\xC3")      # (the turning pairs' runs take what time an image has, and it is the time that is asked here)
        if broken == "race":                       # (the flip goes out whether or not the blank has begun)
            m.write(g.vat("ffv_sflip.out"), b"\xC3")
        # `call ffe_vout`, the first behind ffe_ahead, goes by a loop in the test's own inputs, which no replay uses here
        b, at, vout, stub = m.read(g.ebase, 0x8000), g.e["..@ffe_r_ahead1"], g.e["ffe_vout"], g.e["ffe_tin"] + 112
        while b[at] != 0xE8 or (at + 3 + struct.unpack_from("<h", b, at + 1)[0]) & 0xFFFF != vout:
            at += 1
        m.write(g.ebase + stub, b"\xE8" + struct.pack("<H", vout - stub - 3 & 0xFFFF) + b"\xB9\1\0\xE2\xFE\xC3")
        m.write(g.ebase + at, b"\xE8" + struct.pack("<H", stub - at - 3 & 0xFFFF))
        pose, end, st, tot, bad, late, i = g.eat("..@ffe_t_pose"), g.eat("..@ffe_t_end"), None, 0, [], 0, 0
        was = 0
        m.bp_exec(pose, end)
        while tot < 100:
            m.run()
            assert m.wait_stop(60) == "breakpoint"
            s, low = m.status(), i // 6 & 1
            if m.lin(s["cs"], s["ip"]) == pose:
                m.write(g.eat("ffe_cam"), struct.pack("<H", 207 if low else 6))
                m.write(g.ebase + stub + 4, struct.pack("<H", HOLD + 12 * tot if low and i % 6 == 0 else 1))
                continue
            st, older = g.state(), st
            pic.note(st)
            if i % 6 == 0 and low:
                tot, late = tot + 1, late + (s["cycles"] - was > 10 * g.word(g.eat("ffe_k") + A["FFK_REFP"]))
                m.bp_exec()
                for _ in range(2):
                    m.advance(frames=1)
                    obs, pic.slow = pic.observed(m), LATEST
                    if ffs1.Picture.either(pic, obs, st, older)[1] > 1500:
                        bad.append(HOLD + 12 * (tot - 1))
                m.bp_exec(pose, end)
            i, was = i + 1, m.status()["cycles"]
        print("  the view out of the top end %d times, %d of them late: %d with the low end's colours in the old view%s" % (tot, late, len(bad), ", held %s x 17 clocks" % bad[:12] if bad else ""))
        assert 10 < late < 95, "it was not met on both sides of the blank"
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--images", type=int, default=0)
    ap.add_argument("--story", type=int, nargs="?", const=0, help="ffo3.py's staged game from this image on, for the cast and the loose things")
    ap.add_argument("--look", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("shape", "wave", "turn", "store", "piece", "fins", "owes", "race"))
    ap.add_argument("--race", action="store_true", help="the blank begins while a bank is put together")
    a = ap.parse_args()
    ffo2.build()
    ok = not a.race or race(a.broken)
    for c in () if a.race else a.cards:
        t = None if a.story is None else Story(c, a.story)
        ok &= look(c) if a.look else run(c, a.images or (len(t.script) if t else FULL), a.broken, t)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
