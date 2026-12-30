#!/usr/bin/env python3
"""EIGHT WAYS on a CGA's and a Hercules's glass (FLIPPER-SPEC 124.5; the VGA's is ffo1.py): every finished refresh of a run against the table's picture, the eight flippers in their
poses and the ball, and THE CAST WITH THEM: his face, the pelican, the boy, the clam, the moray, the door, the lamps, the waves, each box in the pose the module says the glass has,
and the seven loose things where they are.

    python3 tests/flipper/ffo1c.py cga herc [--images N]       # played by a script's keys, as ffo1.py
    python3 tests/flipper/ffo1c.py cga --cast                  # every one of the cast staged, forty images each: a run that has not shown everybody react is refused, and one in which
                                                               # HIS FACE IS TOLD while his head is under the board
    ... --break shape | wave | turn                            # one thing wrong on purpose, to see it fail: ffo1.py's
    ... --break own | eyes | left                              # ...a pose's own rows a line on; his face goes shut-eyed when his small head hangs under the board; no old place put back
    python3 tests/flipper/ffo1c.py cga --look                  # pictures of a game as it is played, and no judging

FF_NOBUILD=1: build/fftest/eightvga360.img and eightcga360.img are there.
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
    LS = 34                                        # (ffloose.inc LS_SIZE)

    def state(self):
        st = super().state()
        if self.card != "vga":                     # (a box that is due goes when there is time: what the GLASS has of each)
            st["pose"] = tuple(self.m.read(self.vat("ffv_gp"), A["FFXB_N"]))
            n, ls = self.LS, self.m.read(self.vat("ffv_ls"), 7 * self.LS)
            st["loose"] = tuple(struct.unpack_from("<HHh", ls, i * n + 10) if ls[i * n + 8] else None for i in range(7))
        st["on"] = self.m.read(self.eat("fin_on"), 1)[0]
        if self.card == "vga":                     # (what the module shows, which may not be what was asked)
            st["ask"], st["cam"] = st["cam"], self.word(self.vat("ffv_cur"))
            st["left"], st["cur"] = self.m.read(self.vat("ffv_zleft"), 1)[0], self.m.read(self.vat("ffv_zcur"), 1)[0]
            b = self.m.read(self.eat("ffo_pl"), A["FFPL_ZSIZE"])
            st["show"] = b[0], bytes(b[A["FFPL_FR"]:A["FFPL_ON"]]), bytes(b[A["FFPL_ON"]:A["FFPL_WHITE"] + 2])
        return st


class Picture(ffs1.Picture):
    CGA16 = ffs1.Picture.CGA16
    MOODS = [c["colours"] for c in ffsurf.cards()[0]["cga_sets"]]

    def expect(self, st, fine=False):
        """...on a small card with the loose things of st over the boxes, the later slot over the earlier, all of them under the ball."""
        if self.card == "vga" or not any(st.get("loose") or ()):
            return super().expect(st, fine)
        np, keep = self.np, (self.art, self.flips)
        a = self.art.copy()
        for i, (spr, k) in enumerate(zip(self.flips, st["pose"])):
            if spr and (k or i < ffsurf.NFL):      # (a flipper's plate is not its first pose)
                x, y, boxes = spr
                a[y:y + boxes[k].shape[0], x:x + boxes[k].shape[1]] = boxes[k]
        for t in st["loose"]:
            if t:
                px, hx, hy, hole = ffsurf.CARD.loose_pics(ffsurf, self.card)[t[0]]
                x, y = (t[1] - hx) * self.xs, t[2] - hy
                y0, y1 = max(0, y), min(len(a), y + px.shape[0])
                w = a[y0:y1, x:x + px.shape[1]]
                np.copyto(w, px[y0 - y:y1 - y], where=px[y0 - y:y1 - y] != hole)
        self.art, self.flips = a, []
        try:
            return super().expect(dict(st, pose=()), fine)
        finally:
            self.art, self.flips = keep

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
            own, waves = ffsurf.frames(n, look), a["waves"]
            past = frames[k] - (len(ffsurf.LOOKS[:3]) - show[0]) * len(own)       # (into the waves' pictures, which stand behind the last look's round)
            put(n, six(own[frames[k]] if frames[k] < len(own) else (waves["small"][n] + waves["big"][n])[past]))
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
LAGS = (9, 14, 20, 28)                              # images a colour may be owed for, tried in turn
LATEST = LAGS[-1]
GLIDE = 80                                          # every so many images the ball is sent the length of the table and back...
SPEEDS = (8, 14, 24)                                # ...so many lines an image


TIMERS = "THROW BOY FLINCH SHUT MHIT MIN DIVER GULL0 GULL1 GULL2 GRIT FRIGHT BLUSH GRIN DUNK SPLASH FEEL".split()     # (surf/ocast.py's)
SMALL = 4                                          # images a pose is asked for... (x 10)


class Stage:
    """What the run has staged for it, by the image."""

    def __init__(self, g):
        self.g, self.down = g, 0

    def cast(self, i):
        """THE CAST ON THE SMALL CARDS: a place for the ball, and what is to be seen from there, forty images each, over and over the list."""
        g, m = self.g, self.g.m
        k, j = divmod(i, 10 * SMALL)
        x, y, wet, timers, words = SCENES[k % len(SCENES)]
        poke(g, ffs_state=0, ffs_reg=0, ffs_hold=0, ffs_clip=0, ffs_air=900, ffs_wet=wet, ffs_hang_t=0, ffs_sun_t=0, ffs_push_t=0, ffs_fed=0, ffs_whale=0, ffs_splat_t=0)
        way = 0
        if isinstance(y, tuple):
            way, x = DOWN if y[1] > y[0] else UP, x[0]
            y = y[0] + (y[1] - y[0]) * j // (10 * SMALL)
            wet = 2 if y > 330 else 0
            poke(g, ffs_wet=wet)
        m.write(g.eat("ffs_x"), struct.pack("<iihhHH", x * 256, y * 307, 0, way, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
        m.write(g.eat("ffp_rkey"), struct.pack("<H", 0xFFFE))
        if not j:
            m.write(g.eat("ffo_tm"), bytes(2 * len(TIMERS)))
        for t in timers:
            m.write(g.eat("ffo_tm") + 2 * TIMERS.index(t), struct.pack("<H", 60))
        poke(g, **words)
        if j in (12, 25):                          # (and a Shift worked now and then: the cast waits, and is right behind it)
            m.key("ShiftLeft", down=j == 12, up=j == 25)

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


# (the ball's place; under water; the timers that run; the model's words) - surf/ocast.py's reasons, one by one
# x, y: a place, or from it to another over the scene
UP, DOWN = -300, 300
SCENES = [(130, 150, 0, ("FLINCH", "GRIT"), {}), (160, 130, 0, ("BOY",), {}), (160, 130, 0, ("GULL0", "GULL1", "GULL2"), {}), (100, 235, 0, ("GRIN",), {}), (225, 235, 0, ("GRIT",), {}), (225, 235, 0, ("FRIGHT",), {}),
          (160, 150, 0, ("THROW",), dict(ffs_fed=3)), (160, 60, 0, (), dict(ffs_hang_t=9000, ffs_got=63)), (168, 70, 0, (), dict(ffs_hang_t=9000, ffs_state=5, ffs_hold=1, ffs_timer=200)), (100, 14, 0, (), dict(ffs_hang_t=9000, ffs_gulls=2)),
          (160, 60, 0, ("BLUSH",), dict(ffs_sun_t=500, ffs_gulls=5)), (120, 120, 0, (), dict(ffs_fed=3)), (150, 260, 0, (), dict(ffs_splat_t=139)), (150, 260, 0, (), dict(ffs_splat_t=125)),
          (150, 260, 0, (), dict(ffs_splat_t=90)), (150, 260, 0, (), dict(ffs_splat_t=40)), (60, 300, 0, (), dict(ffs_wave=60)), (60, 300, 0, (), dict(ffs_wave=140)),
          (60, 300, 0, (), dict(ffs_wave=230)), (280, 300, 0, (), {}), (230, 150, 0, (), {}), (90, 260, 0, (), {}), (230, 260, 0, (), {}), (160, 200, 0, (), dict(ffs_th=2, ffs_thn=1)),
          (60, 130, 0, (), dict(ffs_state=1, ffs_charge=10)), (60, 130, 0, (), dict(ffs_state=1, ffs_charge=45)), (60, 130, 0, (), dict(ffs_state=1, ffs_charge=90)),
          ((100, 100), (350, 520), 2, (), {}), ((100, 100), (520, 120), 2, (), {}), ((220, 220), (350, 560), 2, (), {}), ((220, 220), (560, 40), 2, (), {}),   # HIS HEAD, down and up again
          ((160, 160), (350, 420), 2, (), {}), ((160, 160), (420, 250), 2, (), {}), (200, 405, 2, ("DIVER",), {}), (200, 405, 2, (), dict(ffs_shk=9, ffs_shd=0, ffs_shx=70 * 64, ffs_shy=436 * 77)),
          (200, 405, 2, (), dict(ffs_shk=9, ffs_shd=1, ffs_shx=250 * 64, ffs_shy=436 * 77)), (90, 400, 2, ("DIVER",), dict(ffs_got=8)), (90, 400, 2, (), dict(ffs_got=8)),
          (160, 420, 2, (), {}), (260, 420, 2, (), {}), (160, 560, 2, ("MHIT",), dict(ffs_got=0)), (160, 560, 2, ("MIN",), {}), (160, 540, 2, ("SHUT",), {}),
          (160, 560, 2, (), dict(ffs_got=63)), (160, 580, 2, (), dict(ffs_whale=2)), (160, 580, 2, (), dict(ffs_state=5, ffs_hold=4, ffs_timer=200)), (160, 570, 2, (), {}), (160, 520, 2, (), dict(ffs_push_t=400, ffs_air=60, ffs_got=0)),
          (160, 200, 0, (), {}), (60, 304, 0, (), dict(ffs_botx=150 * 64)), (160, 330, 1, ("DUNK", "SPLASH"), {}),
          (100, 14, 0, (), dict(ffs_hang_t=9000, ffs_gulls=2)), (100, 14, 0, (), dict(ffs_hang_t=9000, ffs_gulls=2)), (120, 120, 0, (), dict(ffs_fed=3)), (60, 130, 0, (), dict(ffs_state=1, ffs_charge=90)), (120, 120, 0, (), dict(ffs_fed=3)),
          # (what has to wait for its turn, once more)
          (200, 405, 2, ("DIVER",), dict(ffs_got=8)), (200, 405, 2, (), dict(ffs_got=8)), (90, 400, 2, (), dict(ffs_got=8)), (200, 405, 2, ("DIVER",), dict(ffs_got=0)), (60, 290, 0, (), dict(ffs_botx=150 * 64)),
          (60, 290, 0, (), dict(ffs_botx=150 * 64)), ((100, 100), (350, 520), 2, (), {}), ((100, 100), (520, 120), 2, (), {}), ((220, 220), (350, 560), 2, (), {}), ((220, 220), (560, 40), 2, (), {}),
          (160, 520, 2, (), dict(ffs_push_t=400, ffs_air=60)), (160, 520, 2, (), dict(ffs_push_t=400, ffs_air=10))]


def run(card, images, broken=None, cast=False):
    seen, looks, waves, had, ghosts, steady, eyeless, upto, under = set(), set(), set(), [], {}, [], [], set(), []
    with ffo2.boot(card) as ui:
        g = Game(ui, card)
        print("==== %s\n  load: %.1f s from Enter to the first frame: %.1f in reads, %.1f unpacking, %d reads" % ((card,) + g.start()))
        m = g.m
        if broken == "turn":                       # (turn_image counts its runs and writes none: `call far` out of it)
            a = g.eat("turn_image")
            m.write(a + m.read(a, 160).index(b"\xFF\x1E"), b"\x90" * 4)
        if broken == "shape":                      # (each clean copy's bands from an address on; a small card's poses from a byte on)
            for i in range(ffsurf.NFL):
                rec = g.vat("ffv_fj") + A["FFJ_FLIP"] + i * A["FFJF_SIZE"]
                if card != "vga":
                    m.write(rec + A["FFJF_AT"], struct.pack("<H", g.word(rec + A["FFJF_AT"]) + 1))
                    continue
                for k in range(ffsurf.MOST):
                    at = g.vat("ffv_fj") + g.word(rec + A["FFJF_ROWS"]) + 2 * T.NPOSE + A["FFBD_B"] + k * A["FFBB_SIZE"] + A["FFBB_AT"]
                    m.write(at, struct.pack("<H", g.word(at) + 1))
        if broken == "own":                        # (where a pose's own rows are: each a line on, from its second pose)
            for i in range(ffsurf.NFL, A["FFXB_N"]):
                at = g.vat("ffv_fj") + g.word(g.vat("ffv_fj") + A["FFJ_FLIP"] + i * A["FFJF_SIZE"] + A["FFJF_ROWS"]) - 4
                m.write(at, struct.pack("<H", g.word(at) + 1))
        if broken == "left":                       # (what lay at a thing's old place stays: ffloose.inc's ffv_lglass.plate puts nothing back)
            m.write(g.vat("ffv_lglass.plate"), b"\xC3")
        if broken == "eyes":                       # (his face goes with the rule's "none": ffocx.inc ffox_face's first compare)
            a = g.eat("ffox_face")
            c = m.read(a, 40)
            m.write(a + c.index(b"\x80\xFB\x0F") + 2, b"\xFE")
            c = m.read(a, 110)                     # (...and is told out of the view too, where he is whenever he ducks: `jnc .same` behind ffe_inview)
            m.write(a + c.index(b"\x5B\x73") + 1, b"\x90\x90")
            m.write(g.eat("ffox_eyes") + 15, b"\x08")
        pic, stage = Picture(card), Stage(g)
        reads = g.state

        def state():
            """A FIN THAT IS NOT WON IS ON NOBODY'S ARM. (The poses are what the GLASS has, and it is judged by them: they do not say who should be there. Asked of what is read of the
            guest and of nothing else: the judging below tries poses of its own)"""
            st = reads()
            if not steady or steady[0] != st["on"]:
                steady[:] = [st["on"], st["frames"]]
            for k, f in enumerate(T.sprites(card)[:ffsurf.NFL]):
                if k >= ffsurf.OWN and st["frames"] - steady[1] > 8 and f["y"] < st["cam"] + pic.d["view"] and f["y"] + f["h"] > st["cam"]:
                    if (st["pose"][k] == ffsurf.AWAY) == bool(st["on"] >> k & 1):
                        ghosts.setdefault(f["name"], set()).add(st["frames"])
            f = T.sprites(card)[A["FFXB_EYE_L"]]   # HIS EYES: there in every view they are in (here, of what the machine has: judging makes states up)
            if st["cam"] + 4 < f["y"] + f["h"] and f["y"] < st["cam"] + pic.d["view"]:
                upto.add(st["frames"])
            hid = m.read(g.eat("ffo_ps"), 1)[0] == 15       # (HIS HEAD IS UNDER THE BOARD: nothing is told of his face from there on; it has no picture without eyes)
            told_face = m.read(g.eat("ffe_ptru") + A["FFXB_EYE_L"], 1)[0]
            if not hid:                            # (as it was before the image in which he went: what is wrong is told in that very one)
                under[:] = [told_face]
            elif under and told_face != under[0]:
                eyeless.append(st["frames"])
            return st
        g.state = state
        told = pic.note

        def note(st):
            if (st["frames"], st["pose"]) not in [(q["frames"], q["pose"]) for q in had[-12:]]:
                had.append(st)                     # (what the last images were, each once: judging tells of them again)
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
            for t in st.get("loose") or ():
                if t:
                    seen.add(("loose", t[0]))
            told(st)
        pic.note = note
        judge, late = pic.judge, {}

        def judged(obs, st):
            """A colour that is owed is right in its old picture, whole, until its window has room (FLIPPER-SPEC 111.3): how many images that
            is, is found and said. (While the ball's box is at the view's top the box goes first.)"""
            if card != "vga":
                note(st)
                r = judge(obs, st)
                if r[0]:                  # A LOOSE THING is asked for in one image and paid for after the next sync, as a box is: whole in
                    best = pic.where               # one place or the other, each of them by itself
                    near = [q["loose"] for q in had if 0 <= st["frames"] - q["frames"] <= 2] + [q["loose"] for q in had if q["frames"] == st["frames"] + 1]
                    v = dict(st, loose=list(st["loose"]))
                    for k in range(7):
                        for t in {q[k] for q in near} - {v["loose"][k]}:
                            keep, v["loose"][k] = v["loose"][k], t
                            n = judge(obs, v)
                            if n[0] < r[0]:
                                r, best = n, pic.where
                            else:
                                v["loose"][k] = keep
                    pic.where = best
                    if r[0]:                       # A THING ON WHAT CHANGED IS LAID AGAIN AS IT WAS, its ground with it, till its own next turn (124.6):
                        r = (aged(obs, v),) + tuple(r[1:])      # in its cell, and nowhere else, what was there a while ago is right
                return r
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
        either, behind, beam, sure = pic.either, [], [], []

        def grounds(q, v, cell):
            """The boxes under a thing as image q had them; and each by itself so, the others as they are now: two that were told in one image go into
            the picture one after the other, and the cell is made between (the pelican of one image, and his fin of the next)."""
            out = [tuple(q["pose"])]
            for k, f in enumerate(T.sprites(card)):
                if k < len(q["pose"]) and q["pose"][k] != v["pose"][k] and "lamp" not in f:
                    x, y, box = f["x"] * (8 if card == "herc" else 4), f["y"] - v["cam"], f["data"][0]
                    if cell[max(0, y):max(0, y + len(box)), x:x + len(box[0])].any():
                        out.append(tuple(v["pose"][:k]) + (q["pose"][k],) + tuple(v["pose"][k + 1:]))
            return out

        def aged(obs, v):
            o, e = pic.undisplay(obs.copy(), pic.expect(v), v["cam"])
            y, x = (pic.yoff if card == "herc" else None) or (0, 0)
            o = o[y:y + e.shape[0], x:x + e.shape[1]]
            off = o != e
            for k in range(7):                     # ITS GROUND MAY BE AS OLD AS IT HAS STOOD THERE, and no older
                cell, since = pic.np.zeros(e.shape, bool), v["frames"]
                for t in {q["loose"][k] for q in had[-6:] if q.get("loose")} | {v["loose"][k]}:
                    if t:
                        px, hx, hy, _ = ffsurf.CARD.loose_pics(ffsurf, card)[t[0]]
                        a, b = t[2] - hy - v["cam"], (t[1] - hx) * pic.xs
                        cell[max(0, a - 9):max(0, a + px.shape[0] + 9), max(0, b - 8 * pic.xs):max(0, b + px.shape[1] + 8 * pic.xs)] = True
                        for q in had[::-1]:
                            if q["frames"] < v["frames"] - 8 and q["loose"][k] != t:
                                break
                            since = min(since, q["frames"])
                tried = set()
                for q in had[::-1]:
                    if q["frames"] < since - 3 or not (off & cell).any():
                        break
                    for p, t in [(p, t) for t in (tuple(v["loose"]), q["loose"], (None,) * 7) for p in grounds(q, v, cell)]:       # (that ground with what lies there now, with what did then, and bare: where it was in the way)
                        if (p, t) not in tried and (off & cell).any():
                            tried.add((p, t))
                            off &= ~cell | (o != pic.undisplay(obs.copy(), pic.expect(dict(v, pose=p, loose=t)), v["cam"])[1])
            return int(off.sum())

        def straddles(obs, v):
            """A RING CARD writes an image's boxes after its sync, and when a stroke moves every flipper in the view (or the image ran long, [ffe_long]) the beam
            is at the last of them first: one refresh with a box as the image before had it. -> the pixels of view v that are in none of what the
            last images had there, each flipper and the ball (ffs1.boxes, for more than one box and more than two poses)."""
            off, near = None, had[-4:] if card == "vga" else [z for z in had[-40:] if -2 <= z["frames"] - v["frames"] <= 1]
            ball = ("bx", "by", "bfr", "hide")
            for p in {tuple(z["pose"]) for z in near}:                 # (no two flippers' boxes meet: a pixel is one's)
                for q in {tuple(z[k] for k in ball) for z in near}:
                    for t in {z.get("loose") for z in near} | {(None,) * 7} if card != "vga" else {None}:       # (and a bird its place, or none: a box that
                                                                                                       # changed under it goes first, and it is over that next)
                        o, e = pic.undisplay(obs.copy(), pic.expect(dict(v, pose=p, loose=t, **dict(zip(ball, q)))), v["cam"])
                        y, x = (pic.yoff if card == "herc" else None) or (0, 0)
                        w = o[y:y + e.shape[0], x:x + e.shape[1]] != e
                        off = w if off is None else off & w
            return int(off.sum())

        def parts(obs, st):
            """Of such a refresh: WHO IS PARTS OF TWO in it, a box or a thing. One that the wheel wrote before the sync is a pose ahead of its image and whole, and is nobody here."""
            near, w = [z for z in had[-40:] if -2 <= z["frames"] - st["frames"] <= 1], 8 if card == "herc" else 4
            o, e = pic.undisplay(obs.copy(), pic.expect(st), st["cam"])
            y, x = (pic.yoff if card == "herc" else None) or (0, 0)
            cut = lambda e_, r: (o[y:y + e_.shape[0], x:x + e_.shape[1]] != e_)[max(0, r[0]):max(0, r[1]), max(0, r[2]):max(0, r[3])].any()        # noqa: E731
            who = []
            for k, f in enumerate(T.sprites(card)[:A["FFXB_N"]]):
                r = f["y"] - st["cam"], f["y"] + f["h"] - st["cam"], f["x"] * w, (f["x"] + f["w"]) * w
                if cut(e, r) and all(cut(pic.undisplay(obs.copy(), pic.expect(dict(st, pose=tuple(st["pose"][:k]) + (p,) + tuple(st["pose"][k + 1:]), loose=t)), st["cam"])[1], r)
                                     for p in {z["pose"][k] for z in near} for t in {z.get("loose") for z in near}):
                    who.append(f["name"])
            for k in range(7):
                for t in {z["loose"][k] for z in near} - {None}:
                    px, hx, hy, _ = ffsurf.CARD.loose_pics(ffsurf, card)[t[0]]
                    r = t[2] - hy - st["cam"], t[2] - hy - st["cam"] + px.shape[0], (t[1] - hx) * pic.xs, (t[1] - hx) * pic.xs + px.shape[1]
                    if cut(e, r) and all(cut(pic.undisplay(obs.copy(), pic.expect(dict(st, pose=z["pose"], loose=tuple(st["loose"][:k]) + (v,) + tuple(st["loose"][k + 1:]))), st["cam"])[1], r)
                                         for z in near for v in {q["loose"][k] for q in near} | {None}):
                        who.append("slot %d" % k)
                        break
            return who

        def says(obs, st):
            """...and that it would: the wreck, the clam or his eye with its upper half a pose away."""
            w = 8 if card == "herc" else 4
            y, x = (pic.yoff if card == "herc" else None) or (0, 0)
            for n in ("eye_l", "clam", "boy", "pelican", "moray"):
                k = [f["name"] for f in T.sprites(card)[:A["FFXB_N"]]].index(n)
                f = T.sprites(card)[k]
                a, b = f["y"] - st["cam"], f["x"] * w
                if a >= 0 and a + f["h"] <= pic.d["view"]:
                    o, h = obs.copy(), f["h"] // 2
                    e = pic.expect(dict(st, pose=tuple(st["pose"][:k]) + (len(f["data"]) - 1 if st["pose"][k] != len(f["data"]) - 1 else 0,) + tuple(st["pose"][k + 1:])))
                    o[y + a:y + a + h, x + b:x + b + f["w"] * w] = e[a:a + h, b:b + f["w"] * w]
                    assert n in parts(o, st), "%s in halves was not seen" % n
                    return True

        def whole(obs, st, older):
            r = either(obs, st, older)
            if card != "vga":
                for v in had[-3:] if r[0] and (any(q["long"] for q in had[-4:]) or len({(tuple(q["pose"]), q.get("loose")) for q in had[-4:]}) > 1) else ():
                    if not straddles(obs, v):
                        beam.append(parts(obs, st))
                        if not sure:
                            sure.extend([1] * bool(says(obs, st)))
                        return 0, 0
            if r[0] and card == "vga":
                for v in (older, st):              # A VIEW THAT GAVE WAY (111.2: the colours were not in yet) shows lines the engine did not ask for: a fin
                    if v and v["ask"] != v["cam"]:  # in them stands as the glass last had it, whole, and is told with the view it was asked in, an image later
                        v, best = dict(v, pose=list(v["pose"])), r[0]
                        for k, f in enumerate(T.sprites(card)):
                            if v["cam"] - f["h"] < f["y"] < v["cam"] + 200:
                                best, v["pose"][k] = min((judged(obs, dict(v, pose=v["pose"][:k] + [p] + v["pose"][k + 1:]))[0], p) for p in range(len(f["data"])))
                        if not best:
                            behind.append(r[0])
                            return 0, 0
            return r
        pic.either = whole
        r = ffs1.follow(g, pic, images, stage.cast if cast else stage.act)
        print("  %d finished frames judged, %d wrong (%d pixels the other end's); views held %d; late %d of %d" % (r + (images,)))
        if beam:
            print("  (%d refreshes with a stroke's boxes going by the beam: every pixel as one of the last images had it)" % len(beam))
            if card != "vga":                      # (a box the wheel wrote early is whole, and there are more of them the more there is that moves: what counts is who was seen in two parts)
                torn = [w for w in beam if w]
                n = sorted(((sum(k in w for w in torn), k) for k in {k for w in torn for k in w}), reverse=True)
                print("  (in %d of those somebody was parts of two poses for that refresh: %s)" % (len(torn), ", ".join("%s %d" % q[::-1] for q in n)))
                beam = torn
            assert len(beam) * 100 <= r[0] * (1 if card == "vga" else 4), "too many of those"       # (the cast's run: a stroke in every twenty images, three birds)
        if behind:
            print("  (%d refreshes where the view gave way to its colours and a fin in it stood, whole, as it was left)" % len(behind))
        if card == "vga":
            v = list(late.values())
            print("  every colour is one told in the last %d images in %d of them, %d in %d, %d in %d, %d in %d" % sum(((n, v.count(n)) for n in LAGS), ()))
        want = {(n, k) for i, (n, p) in enumerate(ffsurf.FINS) for k in range(len(p) + (i >= ffsurf.OWN))}
        if cast:                                   # (no word of the rule asks for the clam `bare` or the wreck's fin gone; the clam half shut and a step of his swing stand an image, and may be missed)
            want = {(f["name"], k) for f in T.sprites(card)[ffsurf.NFL:A["FFXB_N"]] for k in range(len(f["data"]))} - {("clam", 1), ("boatfin", 3), ("clam", 3), ("peek", 2)}
            want |= {("loose", k) for k in range(A["FFXK_N"])} - {("loose", A["FFXK_" + n] + k) for n, c in (("DROP", 1), ("FLAT", 1), ("CREST", 2)) for k in range(c)}
            assert not eyeless, "HIS FACE CHANGES WHILE HIS HEAD IS UNDER THE BOARD in images %s" % eyeless[:6]
            print("  he was in the view in %d images, and his face stood while his head was under the board" % len(upto))
            assert len(upto) > 20, "too few to say so"
        print("  %d of the %d poses were in a view (not: %s); the looks %s; %d of a wave's 72 pictures of the sea" % (
            len(want & seen), len(want), sorted(want - seen), sorted(looks), len(waves)))
        if ghosts:
            print("  A FIN IS THERE AND IS NOT WON, or is won and is not there: %s" % {k: "%d images" % len(v) for k, v in ghosts.items()})
        m.pause()
        g.shot("o1-%s.png" % card)
        m.run(); m.key("Escape"); m.advance(frames=60)
    if cast and not broken:
        # WHO REACTS WHEN STRUCK, and his feelings, every one: he flinches, the boy, the moray, the clam shuts, a gull, the diver either way about, his eyes wide, cross, sour and glad. Of
        # the rest a few: which way the diver swims, which half of a blink an image has, is chance
        must = {("pelican", 6), ("boy", 2), ("moray", 2), ("clam", 4), ("car", 1), ("car", 2)} | {(e, k) for e in ("eye_l", "eye_r") for k in (9, 10, 11, 12)} | {("mouth", k) for k in range(6)}
        assert seen & {("loose", A["FFXK_GULL"] + 3), ("loose", A["FFXK_GULL"] + 7)}, "no gull was struck"
        assert not must - seen and seen & {("loose", A["FFXK_DIVER"] + 8), ("loose", A["FFXK_DIVER"] + 9)}, "somebody did not react: %s" % sorted(must - seen)
        assert len(want - seen) <= 6, "the run did not show the poses"
    elif images >= FULL and not broken:
        assert len(want - seen) <= 2, "the run did not show the poses"       # (a flipper is told up to two images behind, FLIPPER-SPEC 123: one of its five may be passed over)
        assert card != "vga" or looks >= {0, 1, 2} and len(waves) >= 60, "the run did not show every light, or the waves"
    # (the cast's: what is left behind stands for images on end, and is some tens of wrong refreshes. One alone, or two in 2,700, is a box and a bird the beam came between)
    return r[0] > images and r[1] <= (0 if card == "vga" else 2) and not ghosts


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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["cga", "herc"])
    ap.add_argument("--images", type=int, default=FULL)
    ap.add_argument("--look", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("shape", "wave", "turn", "own", "eyes", "left"))
    ap.add_argument("--cast", action="store_true", help="a CGA, a Hercules: every one of the cast staged, 40 images each")
    a = ap.parse_args()
    ffo2.build()
    ok = True
    for c in a.cards:
        ok &= look(c) if a.look else run(c, len(SCENES) * 10 * SMALL if a.cast and a.images == FULL else a.images, a.broken, a.cast)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
