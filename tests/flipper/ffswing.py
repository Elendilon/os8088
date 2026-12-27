#!/usr/bin/env python3
"""Floppy Flipper: HOW HARD A FLIP THROWS, the guest's against the model's (FLIPPER-SPEC 118.10).

    python3 tests/flipper/ffswing.py [vga|cga|herc ...] [--table k640|eh] [--taps 1,2,3,5,0] [--turbo] [--all-cards]
                                     [--spots lying,rolling] [--only middle] [--machine M] [--json FILE]
    --machine   a MartyPC machine's name, vm/NAME (86Box), or ffrate.py's CPU-MHZ-CARD (8088-4.77-oti037c: 86Box)

fffeel.py times a flip and fftap.py counts the taps that are flips at all; neither says what the
BALL got. The steps of an image that do not fit are owed (99.2) and are taken later: the model's
own steps, but which KEYS does a later step have? So: the shipped engine, the ball put on each
flipper (fffeel's places), the key down for 1, 2, 3 .. images and then up (0: held), and after
every image the guest's whole model state read. Then the model itself is played twice from the
state the key found:

  as the guest stepped    each image's steps with the input the guest gave them: the guest's every
                          word must be the model's, or nothing below means anything
  as time has it          each image FFQ_STEPS steps (Turbo: 5) with the input the frame read for
                          it: no step owed. What a machine with time to spare does, and the page.

and both are played on, keys up, until the ball has left. Read for each: the steps the flipper had
its key for, how far it swung, the ball's speed after the last strike, and how high it went.
A flip is WEAK when the guest's ball leaves slower than time's.
"""
import argparse
import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88ui              # noqa: E402

IMAGES = int(os.environ.get("FF_IMAGES", "12"))
SIGNED = {"vx", "vy", "fw", "fd", "fside", "pcv", "bus_d"}
OWED = {"mode_t", "save_t", "skill_t", "tilt_m"}             # Event Horizon's clocks: stored less what is owed
SKIP = {"eh": {"hitdrop", "balls"}, "k640": {"hitdrop", "balls", "fup", "band", "level"}}
EV_FLIP = None


class Mirror:
    """The guest's model state read into a model of the host's, by the fields' names (ffs_*)."""

    def __init__(self, g, table, card):
        import ffgaps
        self.g, self.m, self.table, self.card = g, g.m, table, card
        at = sorted(set(v for k, v in g.e.items() if "." not in k))
        self.gap = lambda a: next((b for b in at if b > a), a + 2) - a
        self.fields = [f for f in ffgaps.fields(None, table) if f not in SKIP[table]]

    def new(self):
        if self.table == "k640":
            import ffk640
            return ffk640.sim(self.card)
        import fftable
        return fftable.sim(self.card)

    def read(self):
        """-> {field: value or list}"""
        g, m, out = self.g, self.m, {}
        S = self.new()
        owe = 0
        if self.table == "eh":
            owe = g.word(g.eat("ffp_tdue0")) - g.word(g.eat("ffp_tleft"))
        for f in self.fields:
            a = g.e.get("ffs_" + f)
            assert a is not None, "the model's %s has no word ffs_%s" % (f, f)
            v0 = getattr(S, f)
            if isinstance(v0, list):
                v = list(struct.unpack("<%d%s" % (len(v0), "h" if f in SIGNED else "H"), m.read(g.ebase + a, 2 * len(v0))))
            elif self.gap(a) >= 4:
                v = struct.unpack("<i" if f in ("x", "y") else "<I", m.read(g.ebase + a, 4))[0]
            else:
                v = struct.unpack("<h" if f in SIGNED else "<H", m.read(g.ebase + a, 2))[0]
                if f in OWED and self.table == "eh":
                    v = max(0, v - owe)
            out[f] = v
        return out

    def model(self, state):
        S = self.new()
        for f, v in state.items():
            setattr(S, f, list(v) if isinstance(v, list) else v)
        if self.table == "k640":
            S.fup = int(any(S.fp))
            y = S.y
            S.band = 3 if y >= S.BAND_L else 1 if S.BAND_U[0] <= y <= S.BAND_U[1] else 2 if S.BAND_M[0] <= y <= S.BAND_M[1] else 0
        S.ev = []
        return S


class Glass:
    """Each finished frame of a flip against the picture (ffk2.py's and ffe1.py's Picture), and the flipper's box of
    every image side by side as a PNG: what was seen, and under it in red what is not the picture's."""

    def __init__(self, g, table, card, out):
        import ffe1
        if table == "k640":
            import ffk2
            self.pic = ffk2.Picture(card)
        else:
            self.pic = ffe1.Picture(card)
        self.g, self.m, self.card, self.out, self.np = g, g.m, card, out, self.pic.np
        self.T = ffe1.T if table != "k640" else __import__("ffk2").T
        if out:
            Path(out).mkdir(parents=True, exist_ok=True)

    def seen(self):
        if hasattr(self.pic, "seen"):
            return self.pic.seen(self.m, self.g)
        return self.pic.observed(self.m), self.g.state()

    def judge(self, obs, st, after):
        if hasattr(self.pic, "judge"):
            return self.pic.judge(obs, st, after)
        return self.pic.wrong(*self.pic.undisplay(obs.copy(), self.pic.expect(st), self.pic.top(st)))

    def bad(self, obs, st):
        """-> a mask of the view: pixels that are not state st's picture (the VGA: by colour, as Picture.wrong)"""
        np, pic = self.np, self.pic
        o, e = pic.undisplay(obs.copy(), pic.expect(st), pic.top(st))
        h, w = e.shape
        y0, x0 = pic.yoff if self.card == "herc" and pic.yoff is not None else (0, 0)
        o = o[y0:y0 + h, x0:x0 + w]
        if self.card != "vga":
            return o != e
        bad = np.zeros(e.shape, bool)
        for i in np.unique(e):
            k = e == i
            vals, n = np.unique(o[k], return_counts=True)
            bad |= k & (o != vals[n.argmax()])
        return bad

    def sheet(self, name, i, shots):
        """shots: [(the frame as fbuf gave it, the state it should show, the frame as the picture reads it)] -> a PNG"""
        from PIL import Image
        np, pic = self.np, self.pic
        fx, fy, boxes = pic.flips[i]
        bh, bw = boxes[0].shape
        tiles = []
        for (wd, ht, rgb), st, obs in shots:
            a = np.frombuffer(rgb, dtype=np.uint8).reshape(ht, wd, 3)
            top = pic.top(st)
            sy, sx = ht / pic.d["view"] if self.card == "vga" else 1, wd / (pic.art.shape[1])
            y0, y1 = max(0, fy - top - 28), min(pic.d["view"], fy - top + bh + 6)
            x0, x1 = max(0, fx - 12), min(pic.art.shape[1], fx + bw + 12)
            if self.card != "vga":
                oy = (ht - pic.d["view"]) // 2 if self.card == "cga" else (pic.yoff or (0, 0))[0]
                crop = a[oy + y0:oy + y1, int(x0 * sx):int(x1 * sx)]
            else:
                crop = a[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)]
            if not crop.size or x1 <= x0 or y1 <= y0:
                continue
            im = Image.fromarray(crop).resize((3 * (x1 - x0), 3 * (y1 - y0)), Image.NEAREST)
            b = self.bad(obs, st)[y0:y1, x0:x1]
            red = np.zeros(b.shape + (3,), np.uint8)
            red[b] = (255, 40, 40)
            tiles.append((im, Image.fromarray(red).resize(im.size, Image.NEAREST)))
        if not tiles:
            return
        W, H = sum(t[0].size[0] + 4 for t in tiles), max(t[0].size[1] for t in tiles)
        sh = Image.new("RGB", (W, 2 * H + 4), (40, 40, 40))
        x = 0
        for im, red in tiles:
            sh.paste(im, (x, 0))
            sh.paste(red, (x, H + 4))
            x += im.size[0] + 4
        sh.save(str(Path(self.out) / name))


def speed(S, rate):
    return (S.vx * S.vx + S.vy * S.vy) ** .5 / 256 * rate


def play(S, seq, i, rate, after=280):
    """The model through seq = [(steps, keys)], then keys up. -> what flipper i did and the ball got, and the model
    after each image."""
    F = S.FL[i]
    bit = F["key"] if isinstance(F["key"], int) else {"L": 1, "R": 2}[F["key"]]
    q = dict(keyed=0, swing=0, strikes=0, last=None, exit=0.0, top=S.y, n=0, lastn=None, full=None)
    ends = []

    def one(k):
        S.step(k)
        q["n"] += 1
        q["keyed"] += bool(k & bit)
        q["swing"] = max(q["swing"], S.fp[i])
        if S.fp[i] >= F["swing"] and q["full"] is None:
            q["full"] = q["n"]
        if any(e >> 8 == EV_FLIP and e & 255 == i for e in S.ev):
            q["strikes"] += 1
            q["lastn"] = q["n"]
            q["exit"] = speed(S, rate)
            q["vx"], q["vy"] = S.vx, S.vy
        q["top"] = min(q["top"], S.y)
    for n, k in seq:
        for _ in range(n):
            one(k)
        ends.append((S.x, S.y, S.vx, S.vy, tuple(S.fp)))
    for _ in range(after):
        if S.state != 0:
            break
        one(0)
    q["rise"] = (F["py"] - q["top"]) / 256
    q["of"] = F["swing"]
    return q, ends


def run(card, table, taps, cards=False, turbo=False, machine=None, only=None, kinds=None, every=False, glass=None, sheets=False, slack=False):
    global EV_FLIP
    import fffeel
    import ffe1
    import ffe10
    rate = {"vga": 140, "cga": 120, "herc": 100}[card]
    B = Path(os.environ.get("FF_BUILD") or ROOT / "build")
    img, fl, ball_r, A = fffeel.table_of(table, B)
    EV_FLIP = A["FFEV_FLIP"]
    machine = machine or fffeel.BIG.get(table, ffe1.MACHINE)[card]
    rows = []
    with os88ui.boot("build/os8088-%d.img" % (720 if "herc_720" in machine else 360), apps=str(img), machine=machine, quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        end = g.eat("..@ffe_t_end" if every else "..@ffe_t_out")   # (an IMAGE's end: at every refresh a frame has two)
        m.bp_exec(end)
        w = lambda n: g.word(g.eat(n))                      # noqa: E731
        ref = w("ffe_k") if False else g.word(g.eat("ffe_k") + A["FFK_REFP"])
        mir = Mirror(g, table, card)
        gl = Glass(g, table, card, glass) if glass else None
        if gl and card != "vga":                    # (the picture is judged without the fine scroll, as every picture row's is)
            s_ = m.read(g.eat("ffe_set"), 1)[0]
            m.write(g.eat("ffe_set"), bytes([s_ & ~A["FFS_FINE"]]))
        swing = [f["swing"] for f in fl]

        seen_rise = [None]

        def frame():
            """One image. -> refreshes from the last image's present to this one's, by the engine's own samples of the clock."""
            ffe10.step(g)
            subs, pit = g.word(g.eat("ffe_vsubs")), g.word(g.eat("ffe_vpit"))
            was, seen_rise[0] = seen_rise[0], (subs, pit)
            if was is None:
                return 2.0
            return (((subs - was[0]) & 0xFFFF) * 65536 + was[1] - pit) / ref

        def tnow():
            return struct.unpack("<I", m.read(g.eat("ffs_t"), 4))[0]
        # --slack (MartyPC's clocks): where an image's time went - to its steps' end, to its picture made, to its present
        marks = {g.eat("..@ffe_t_" + k): k for k in ("step", "cam", "mid", "flip")} if slack else {}
        last = [0]

        def clocked():
            """One frame by its marks. -> (its period, {mark: clocks since the last present})"""
            at = {}
            while True:
                m.run()
                assert m.wait_stop(120) == "breakpoint", "the frame never ended"
                r = m.regs()
                a, c = r["cs"] * 16 + r["ip"], m.status()["cycles"]
                if a == end:
                    break
                at[marks[a]] = c - last[0]
                if marks[a] == "flip":
                    at["flip"], last[0] = c - last[0], c
            subs, pit = g.word(g.eat("ffe_vsubs")), g.word(g.eat("ffe_vpit"))
            was, seen_rise[0] = seen_rise[0], (subs, pit)
            return (((subs - was[0]) & 0xFFFF) * 65536 + was[1] - pit) / ref if was else 2.0, at
        for _ in range(8):
            frame()
        m.key("Enter")
        for _ in range(90):
            frame()
        s = m.read(g.eat("ffe_set"), 1)[0]
        m.write(g.eat("ffe_set"), bytes([s | A["FFS_RATE2"] if every else s & ~A["FFS_RATE2"]]))
        if table == "k640" and (cards or turbo):
            m.write(g.eat("ffs_cards"), struct.pack("<5H", 3, 3, 3, 3, 3))
        for _ in range(30):
            frame()
        k = 0
        places = fffeel.spots(fl, ball_r)
        places += [("cradled", f["name"], "ShiftLeft" if f["key"] == "L" else "ShiftRight", 0, 0, 0, 0) for f in fl]
        for name, which, key, x, y, vx, vy in places:
            if (only and which not in only) or (kinds and name not in kinds):
                continue
            i = next(n for n, f in enumerate(fl) if f["name"] == which)
            for tap in taps:
                k += 1
                still, cam = 0, None
                for n in range(60 if name != "cradled" else 0):
                    m.write(g.eat("ffs_state"), b"\0\0")
                    m.write(g.eat("ffs_level"), b"\0\0")
                    m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, 0, 0))
                    frame()
                    c_, cam = cam, w("ffe_cam")
                    still = still + 1 if c_ == cam else 0
                    if still > 6 and not any(struct.unpack("<4H", m.read(g.eat("ffs_fp"), 8))[:len(fl)]) and not m.read(g.eat("ffe_in"), 1)[0] & 3:
                        break
                if table == "k640":
                    m.write(g.eat("ffs_turbo"), struct.pack("<H", int(turbo)))
                    m.write(g.eat("ffs_heat"), b"\0\0")
                    m.write(g.eat("ffp_tleft"), struct.pack("<2H", 1, 1))   # (its play clocks are owed: the next step is due)
                    m.write(g.eat("ffq") + A["FFQ_STEPS"], struct.pack("<H", 5 if turbo else 4))
                if name == "cradled":
                    if not fffeel.cradle(m, g, frame, fl, i, key):
                        print("   %-12s %-6s the ball did not stay on the held flipper" % (name, which))
                        m.key(key, down=False, up=True)
                        break
                else:
                    m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, vx, vy))
                for _ in range({"lying": 5, "rolling": 6, "arriving": 2, "cradled": 0}.get(name, 3)):
                    frame()
                if slack:
                    m.bp_exec(*(list(marks) + [end]))
                    clocked()
                s0, t0, owe0 = mir.read(), tnow(), m.read(g.eat("ffe_owe"), 1)[0]
                oq, cut, took, kins, fields = g.word(g.eat("ffe_okeys")) if "ffe_okeys" in g.e else 0, [], [], [], []
                # the keys an image: "1" this flipper's Shift, "2" the other, "3" both, "0" none (--taps 1010, 1300 ...)
                nimg = IMAGES if name != "cradled" else 2 * IMAGES
                pat = tap if isinstance(tap, str) else "1" * (tap or nimg)
                pat = (pat + "0" * nimg)[:nimg]
                other = "ShiftRight" if key == "ShiftLeft" else "ShiftLeft"
                held = 0

                def keys(want):
                    nonlocal held
                    for bit, k_ in ((1, key), (2, other)):
                        if (want ^ held) & bit:
                            m.key(k_, down=bool(want & bit), up=not want & bit)
                    held = want
                keys(int(pat[0]))
                seq, per, owes, guest, lost = [], [], [], [], 0
                poses, told, shots, wrong, worst, ups = [], 0, [], 0, 0, []
                prev = older = None
                if gl:
                    prev = gl.seen()[1]
                clocks = []
                for n in range(nimg):
                    if n:
                        keys(int(pat[n]))
                    if slack:
                        p_, at = clocked()
                        per.append(p_)
                        at["nk"], at["need"] = g.word(g.eat("ffe_nk")), struct.unpack("<2H", m.read(g.eat("ffe_need"), 4))
                        clocks.append(at)
                    else:
                        per.append(frame())
                    fp = struct.unpack("<4H", m.read(g.eat("ffs_fp"), 8))[:len(fl)]
                    asked = struct.unpack("<%dH" % len(fl), m.read(g.eat("ffe_pose"), 2 * len(fl)))
                    poses.append(asked[i])
                    # (of the one the ball is on, from the key on: another in the view may be told an image or more later, and is
                    # out of this ball's way - 123.6. Once the ball has left it a picture may stand for one image more)
                    was = pose_ if len(poses) > 1 else None
                    pose_ = (fp[i] * 5 + swing[i] // 2) // swing[i]
                    # (or the first picture, once, for a tap no image saw half a picture up: 123.6)
                    first_ = asked[i] == 1 and not any(poses[:-1]) and max(ups + [0]) > 0
                    ups = (ups + [fp[i]]) if len(poses) > 1 else [fp[i]]
                    told += asked[i] not in (pose_, was) and not first_
                    if gl:
                        raw = m.fbuf()
                        obs, now = gl.seen()
                        if card == "herc" and gl.pic.yoff is None:
                            gl.pic.wrong(obs, gl.pic.expect(prev))
                        bad = gl.judge(obs, prev, now)
                        if bad and older:
                            bad = min(bad, gl.judge(obs, older, prev))
                        wrong, worst = wrong + bool(bad), max(worst, bad)
                        shots.append((raw, prev, obs, bad))
                        older, prev = prev, now
                    t1 = tnow()
                    # (the steps an image takes first are the owed ones, three at most, each with the flippers' keys it
                    # was owed with besides: [ffe_okeys], two bits a step - 118.10. An engine without the word: none)
                    # Since 118.18 ([ffe_ql]) with any owed they all come from the front of the queue, its own behind those owed
                    kin, ex = m.read(g.eat("ffe_in"), 1)[0] & 0x3F, min(3, owes[-1] if owes else owe0, t1 - t0)
                    if "ffe_ql" in g.e and ex:
                        ex = t1 - t0
                    for j in range(ex):
                        seq.append((1, kin | oq >> 2 * j & 3))
                    seq.append((t1 - t0 - ex, kin))
                    cut.append(len(seq))
                    took.append(t1 - t0)
                    kins.append(kin)
                    fields.append(m.read(g.eat("ffe_field"), 1)[0])
                    t0 = t1
                    owes.append(m.read(g.eat("ffe_owe"), 1)[0])
                    oq = g.word(g.eat("ffe_okeys")) if "ffe_okeys" in g.e else 0
                    guest.append(struct.unpack("<iihh", m.read(g.eat("ffs_x"), 12)) + (struct.unpack("<4H", m.read(g.eat("ffs_fp"), 8))[:len(fl)],))
                keys(0)
                if slack:
                    m.bp_exec(end)
                # as the guest stepped: it has to be the model
                qg, ends = play(mir.model(s0), seq, i, rate)
                ends = [ends[c - 1] for c in cut]
                same = sum(tuple(a[:4]) + (tuple(a[4]),) == tuple(b[:4]) + (tuple(b[4]),) for a, b in zip(guest, ends))
                # as time has it: every image its own steps, with the input the frame read for it
                S = mir.model(s0)
                fourths = 5 if (table == "k640" and turbo) else g.word(g.eat("ffq") + A["FFQ_STEPS"])
                # (at every refresh half of them an image, an odd one the frame's second image's)
                tseq = [(fourths // 2 + (fourths & 1 and f_) if every else fourths, k_) for k_, f_ in zip(kins, fields)]
                qt, _ = play(S, tseq, i, rate)
                tposes = []
                St = mir.model(s0)
                for n_, k_ in tseq:
                    for _ in range(n_):
                        St.step(k_)
                    tposes.append((St.fp[i] * 5 + swing[i] // 2) // swing[i])
                rows.append(dict(spot=name, flipper=which, tap=tap, guest=qg, time=qt, same=same, of=len(guest), owes=owes, per=per,
                                 steps=took, owe0=owe0, poses=poses, tposes=tposes, told=told, wrong=wrong, worst=worst,
                                 judged=len(shots), clocks=clocks, spr=fourths / 2, rpi=1 if every else 2))
                if clocks:
                    # (k clocks) an image: its steps began, they took, the picture was made by, the present; what the engine thought it needs
                    print("        clocks: " + "  ".join("%d:%d+%d>%d/%d%s" % (
                        n_, c["step"] // 1000, (c["cam"] - c["step"]) // 1000, c["mid"] // 1000, c["flip"] // 1000,
                        " need %dk" % (c["need"][c["nk"] // 2] * 4 // 1000) if o_ or c["nk"] else "")
                        for n_, c, o_ in zip(took, clocks, owes) if "mid" in c))
                if gl and glass and (wrong or sheets):
                    gl.sheet("%s-%s-%s-%s%s.png" % (card, which, name.replace(" ", ""), "held" if not tap else "tap%s" % tap, "-WRONG" if wrong else ""),
                             i, [(r_, st_, o_) for r_, st_, o_, b_ in shots])
                weak = qg["exit"] / qt["exit"] if qt["exit"] else 1.0
                print("   %-12s %-6s %-5s keyed %2d/%2d  swing %3d/%3d of %d  strikes %2d/%2d  leaves at step %s/%s  speed %4.0f/%4.0f (%3.0f%%)  rise %4.0f/%4.0f  "
                      "steps %s owed %s%s" % (
                          name, which, "held" if not tap else "tap %s" % tap, qg["keyed"], qt["keyed"], qg["swing"], qt["swing"], qg["of"],
                          qg["strikes"], qt["strikes"], qg["lastn"], qt["lastn"], qg["exit"], qt["exit"], 100 * weak, qg["rise"], qt["rise"],
                          "".join(str(n_) for n_ in took), "".join(str(v) for v in owes),
                          "" if same == len(guest) else "  THE GUEST IS NOT THE MODEL in %d images of %d" % (len(guest) - same, len(guest))))
                # (the rise: the image that first shows the flipper up, and the refreshes from the key's to its present)
                upg = next((n for n, v in enumerate(poses) if v == 5), None)
                upt = next((n for n, v in enumerate(tposes) if v == 5), None)
                rise = "" if upg is None or upt is None else "  UP in image %d, %.0f refreshes (time's: image %d, %d; the model's rise is %s steps)" % (
                    upg + 1, sum(per[:upg + 1]), upt + 1, (1 if every else 2) * (upt + 1), qt["full"])
                rows[-1].update(up=upg, upt=upt, uprefs=sum(per[:upg + 1]) if upg is not None else None, full=qt["full"])
                print("        poses %s (time's %s)  periods %s%s%s%s" % (
                    "".join(map(str, poses)), "".join(map(str, tposes)), "".join("%.0f" % v for v in per), rise,
                    "  A POSE TOLD THAT IS NOT THE MODEL'S in %d images" % told if told else "",
                    "  the glass: %d wrong of %d (%d pixels at worst)" % (wrong, len(shots), worst) if gl else ""))
                for _ in range(12):
                    frame()
        m.bp_exec()
    return rows


LATE = 2.5
WEAK = .85


def summary(rows, card, table):
    print("==== %s, %s: the ball's speed leaving a flipper, the guest's of time's (%%): mean, least; flips under 90%%" % (card, table))
    taps = sorted({r["tap"] for r in rows}, key=lambda t: (isinstance(t, str), t or 99))
    bad = sum(r["same"] != r["of"] for r in rows)
    for which in dict.fromkeys(r["flipper"] for r in rows):
        line = []
        for t in taps:
            v = [r["guest"]["exit"] / r["time"]["exit"] for r in rows if r["flipper"] == which and r["tap"] == t and r["time"]["exit"]]
            miss = sum(1 for r in rows if r["flipper"] == which and r["tap"] == t and r["time"]["exit"] and not r["guest"]["exit"])
            if v:
                line.append("%s %3.0f %3.0f %d/%d%s" % ("held" if not t else "tap %s:" % t, 100 * sum(v) / len(v), 100 * min(v), sum(x < .9 for x in v), len(v),
                                                        " (%d never struck)" % miss if miss else ""))
        print("     %-7s %s" % (which, "   ".join(line)))
    print("     the guest's steps are the model's in every image" if not bad else "     THE GUEST IS NOT THE MODEL in %d flips" % bad)
    per = [v for r in rows for v in r["per"]]
    print("     %d images of %d late; steps owed %d at most, by image %s of a flip all paid; poses not the model's place: %d images"
          % (sum(v > LATE for v in per), len(per), max(max(r["owes"]) for r in rows),
             max(max([k + 1 for k, v in enumerate(r["owes"]) if v] or [0]) for r in rows), sum(r["told"] for r in rows)))
    # THE CLOCK over a flip: the model's steps it had for the steps its time was worth (1.00: full speed)
    clk = [sum(r["steps"]) / (sum(r["per"]) * r["spr"]) for r in rows]
    ups = [(r["uprefs"], r["upt"]) for r in rows if not r["tap"] and r.get("uprefs") and r.get("upt") is not None and r["spot"] != "cradled"]
    print("     the clock %.2f in the mean, %.2f at worst%s" % (sum(clk) / len(clk), min(clk), "" if not ups else
          "; a held flipper is UP %.1f refreshes from the first image of the key in the mean, %.0f at most (the model's: %.1f)" % (
              sum(u for u, _ in ups) / len(ups), max(u for u, _ in ups), sum((t + 1) * rows[0]["rpi"] for _, t in ups) / len(ups))))
    if any(r["judged"] for r in rows):
        print("     the glass: %d images wrong of %d judged, %d pixels at worst" % (sum(r["wrong"] for r in rows), sum(r["judged"] for r in rows), max(r["worst"] for r in rows)))
    # WHAT IT IS HELD TO: the guest's steps are the model's; no flip leaves the ball under WEAK of the speed time gives it (an
    # owed step taken with the next image's keys left 43 to 82%: 118.10); no pose told that is not the model's place
    weak = [r for r in rows if r["time"]["exit"] and r["guest"]["exit"] < WEAK * r["time"]["exit"]]
    told = sum(r["told"] for r in rows)
    good = not bad and not weak and not told
    print("     %s: %s" % (card, "holds" if good else "DOES NOT HOLD (%d flips not the model's, %d under %d%% of the speed, %d poses)"
                           % (bad, len(weak), 100 * WEAK, told)))
    return 0 if good else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--table", choices=("k640", "eh"), default="k640")
    ap.add_argument("--taps", default="1,2,3,5,0", help="images the key is down for; 0 is held; or the keys image by image: 1 this "
                    "flipper's Shift, 2 the other, 3 both, 0 none (1010: two taps; 1300: the other Shift joins)")
    ap.add_argument("--spots", help="lying,rolling,arriving,near the tip")
    ap.add_argument("--only", help="flippers by name")
    ap.add_argument("--all-cards", action="store_true")
    ap.add_argument("--turbo", action="store_true")
    ap.add_argument("--every", action="store_true")
    ap.add_argument("--machine")
    ap.add_argument("--json")
    ap.add_argument("--glass", metavar="DIR", help="every finished frame of each flip against the picture; a flip with a wrong one is a PNG in DIR")
    ap.add_argument("--sheets", action="store_true", help="...a PNG of every flip")
    ap.add_argument("--slack", action="store_true", help="MartyPC: an image's clocks - steps:began+took>picture made/present")
    a = ap.parse_args()
    if (a.machine or "").startswith("vm/"):
        os.environ.update(OS88_EMU="86box", OS88_86BOX_VM=a.machine[3:])
        a.machine = None
    elif a.machine and a.machine.count("-") == 2:             # ffrate.py's: 8088-4.77-oti037c, an 86Box machine made for it
        import ffrate
        a.cards, a.machine = (lambda c, n: ([c], n))(*ffrate.machine(a.machine))
    bad, out = 0, {}
    LATE = 1.5 if a.every else 2.5
    for c in a.cards:
        rows = run(c, a.table, [int(t) if len(t) == 1 else t for t in a.taps.split(",")], a.all_cards, a.turbo, a.machine,
                   a.only.split(",") if a.only else None, a.spots.split(",") if a.spots else None, a.every, a.glass, a.sheets, a.slack)
        bad += summary(rows, c, a.table)
        out[c] = rows
    if a.json:
        Path(a.json).write_text(json.dumps(out))
    sys.exit(1 if bad else 0)
