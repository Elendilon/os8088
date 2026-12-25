#!/usr/bin/env python3
"""Floppy Flipper: WHAT A MACHINE CAN HOLD at half refresh and at every refresh
(FLIPPER-SPEC 101). A bench and no row: it prints figures and judges nothing.

    python3 tests/flipper/ffrate.py MACHINE [--table eh|k640] [--replay N] [--no-fine] [--flips N]
                                    [--rates half,every] [--plain] [--runs N] [--json FILE]
                                    [--turbo] [--anatomy | --clock] [--as X]
    MACHINE   marty-CARD                    MartyPC, 4.77 MHz (cga, herc, vga; +sb a Sound Blaster)
              CPU-MHZ-CARD[+sb]             86Box: 8088, v20, 8086, v30, 286, 386sx at 4.77, 7.16, 8 ...
                                            cga, herc, ega, or an 86Box name of a VGA (oti037c, oti067, et4000ax;
                                            vga is IBM's own: FLIPPER-SPEC 118.1 has what each charges a byte)
    --turbo   MartyPC's own --turbo: an XT's crystal undivided, 14.3 MHz. No image is late there
    --anatomy MartyPC: an image's clocks part by part (the engine's labels, logged)
    --clock   any machine: the engine's own clock at two places of every image, in PIT counts
    --as X    the frame decides as a machine X times slower would (the test engine's [ffe_tscl]): with
              --turbo --anatomy, 2 is an 8088 at 7.16 MHz with no waits, 2.1 with the OTI's; then the lines
              "reckoned" are of the frames THAT machine would have made one image (FLIPPER-SPEC 118.12)
    --runs N  each machine and table N times, a boot each; then the range of the N
    --json F  every figure printed, and each frame's period, as JSON in F

THE FLIP is what decides (DECISIONS D17): the ball laid on a flipper, its key put
down, and the period of each of the six frames from the key on, read off the
engine's own clock, in refreshes. A frame is two refreshes at either rate; one
over by half a refresh is late. Each flipper is flipped with the ball at --flips
places along it. The test engine takes the keys from the host's script, so the
model plays the same game whatever the machine.

86Box is not cycle exact; what it is off by is in FLIPPER-SPEC 101.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
RATE = {"vga": 140, "cga": 120, "herc": 100}
CPUS = {"8088": "8088", "v20": "necv20", "8086": "8086", "v30": "necv30", "286": "286", "386sx": "i386sx"}
HZ = {"4.77": 4772728, "7.16": 7159092, "9.54": 9545456, "12.5": 12500000, "33": 33333333}
# 86Box HAS THESE CLOCKS AND NO OTHERS (cpu/cpu_table.c), and takes the next one UP for a speed between two: an
# "8088-6.4" would be run at 7.16 MHz and called 6.4. So a clock that is not here is refused
SPEEDS = {"8088": (4772728, 7159092, 8000000, 9545456, 10000000, 12000000, 16000000),
          "v20": (4772728, 7159092, 8000000, 10000000, 12000000, 16000000),
          "8086": (7159092, 8000000, 9545456, 10000000, 12000000, 16000000),
          "v30": (7159092, 8000000, 9545456, 10000000, 12000000, 16000000),
          "286": (6000000, 8000000, 10000000, 12500000, 16000000, 20000000, 25000000),
          "386sx": (16000000, 20000000, 25000000, 33333333, 40000000)}
BOARD = {"8088": "glabios", "v20": "glabios", "8086": "deskpro", "v30": "deskpro", "286": "mr286", "386sx": "pbl300sx"}
FRAMES = 6


# --- the model's half: a process of its own (its fftable is not tools/fftable) ----
def states(table, card, flips, plain=False):
    """-> {"fields", "flips": [[flipper, state, key]]}: a ball lying on a flipper
    at rest, at places along it, and the key that flips it; every one a strike"""
    import math
    import ffgaps as F
    mod = F.load(table, plain=True)
    D = F.Director(table, card, mod)
    out = []
    # 640K dressed: every card in, Turbo on - five steps a frame (D17)
    more = dict(cards=[2, 2, 2, 2, 2], turbo=1) if table == "k640" and not plain else {}
    for i, f in enumerate(D.base.FL):
        a = f["rest"] * math.pi / 512
        got = 0
        for u in [0.30 + 0.6 * k / 47 for k in range(48)]:
            D.stage("flip")
            S = D.put(**more)
            L = f["len"] * u
            S.x = int(f["px"] + L * math.cos(a))
            S.y = int(f["py"] + L * math.sin(a)) - 16 * 256
            S.vx = S.vy = 0
            if S.cell(0, S.x, S.y):
                continue
            S.reg = S.region(S.x, S.y)
            for n in range(60):                         # (down onto it)
                S.step(0)
                if S.state != mod.ST_PLAY or any(e >> 8 == D.ev["FLIP"] for e in S.ev):
                    break
            if S.state != mod.ST_PLAY or not S.fside[i]:
                continue
            S.vx = S.vy = 0
            at = D.clone(S)
            key = f["key"]
            for n in range(20):                         # does the key strike it?
                S.step(key)
            if S.vy > -250 or S.state != mod.ST_PLAY:
                continue
            out.append([i, F.flat(at, D.names), key, round(u, 2)])
            got += 1
        mine = [o for o in out if o[0] == i]
        keep = [mine[j * len(mine) // flips] for j in range(min(flips, len(mine)))]
        out = [o for o in out if o[0] != i] + keep
    base = D.put(**more)
    sizes = [[n, len(getattr(base, n)) if isinstance(getattr(base, n), list) else 0] for n in D.names]
    return dict(fields=sizes, flips=out)


def host(table, card, flips, plain):
    r = subprocess.run([sys.executable, __file__, "--states", table, card, "--flips", str(flips)] + ["--plain"] * plain, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.splitlines()[-1])


# --- the machine -------------------------------------------------------------------
def machine(name):
    """-> (the picture's card, the machine's name)"""
    import ffe1
    name, sb = (name[:-3], "_sb") if name.endswith("+sb") else (name, "")
    t = name.split("-")
    if t[0] == "marty":
        m = {"vga": "os8088_xt_vga" + sb, "cga": "os8088_5150_cga_gla", "herc": "os8088_5150_herc%s_gla" % sb}[t[1]]
        return t[1], m
    cpu, mhz, vid = t
    hz = HZ.get(mhz) or int(float(mhz) * 1e6)
    if hz not in SPEEDS[cpu]:
        sys.exit("ffrate: 86Box has no %s at %s MHz (it has %s); it would run the next one up under this name" % (
            cpu, mhz, ", ".join("%.4g" % (v / 1e6) for v in SPEEDS[cpu])))
    card = vid if vid in ("cga", "herc") else "cga" if vid == "ega" else "vga"
    d = Path(os.environ.get("FF_VMDIR", ROOT / "build/ffrate-vm")) / ("%s-%s" % (cpu, mhz))
    d.mkdir(parents=True, exist_ok=True)
    at = cpu in ("286", "386sx")
    if at:                                        # the port's own AT, at another clock
        prof = {"286": "at286-port", "386sx": "386-ps2"}[cpu]
        src = (ROOT / "vm" / prof / "86box.cfg").read_text().splitlines()
        src = ["cpu_speed = %d" % hz if s.startswith("cpu_speed") else s for s in src]
        (d / "86box.cfg").write_text("\n".join(src) + "\n")
        seed = ROOT / "vm" / prof / "nvr-seed"
        if seed.is_dir() and not (d / "nvr-seed").exists():
            (d / "nvr-seed").symlink_to(seed)
    else:
        src = (ROOT / "vm/xt640/86box.cfg").read_text()
        for a, b in (("cpu_family = 8088", "cpu_family = " + CPUS[cpu]), ("cpu_speed = 4772728", "cpu_speed = %d" % hz),
                     ("machine = ibmxt86", "machine = " + os.environ.get("FF_BOARD", BOARD[cpu]))):
            assert a in src, a
            src = src.replace(a, b)
        (d / "86box.cfg").write_text(src)
    os.environ["OS88_EMU"] = "86box"
    os.environ["OS88_86BOX_VM"] = str(d)
    import os88box86api as api
    if vid not in ("cga", "herc", "ega"):
        api._CARDS[vid] = ("vga", None)
        old = api._cards_of
        api._cards_of = lambda n: [vid] if n.startswith("bench_vga") else old(n)
    ffe1.Game.start = box_start
    api._XT_CPUS = tuple(api._XT_CPUS) + ("necv20", "necv30")
    return card, "bench_%s%s" % (vid if vid in ("cga", "herc", "ega") else "vga", sb)


def box_start(g):
    """ffe1.Game.start with no breakpoint: until the engine's count of frames goes
    up. (ffe1's trace pumps from a thread of its own, which the debugger's stub in
    86Box loses its place under; and on a V20 that stub stops in the middle of the
    RET before the place asked for, which read as a launch that had failed.)"""
    m = g.m
    m.run()
    m.key("Enter")
    was, up = None, 0
    for _ in range(400):
        m.advance(frames=30)   # host: guest frames, counted
        eds = g.word(g.at("ff_eds"))
        now = g.word(m.lin(eds, g.e["ffe_frames"])) if eds else None
        up = up + 1 if None not in (now, was) and 9 <= (now - was & 0xFFFF) <= 20 else 0
        was = now
        if up == 4:
            break
    else:
        raise AssertionError("the launch gave no frame: error %d" % m.read(g.at("ff_err"), 1)[0])
    g.ebase, g.vbase = (m.lin(g.word(g.at(k)), 0) for k in ("ff_eds", "ff_vds"))
    m.run()
    return 0, 0, 0, 0


class Bench:
    def __init__(self, ui, table, card, mach):
        import ffe1
        import ffstage
        self.A = ffe1.T.A
        self.table, self.card, self.mach = table, card, mach
        self.look, self.images, self.fields, self.marks, self.ones = None, [], 1, {}, []
        if table == "esc":
            import ffs2
            G = ffs2.Game
        elif table == "eh":
            G = ffe1.Game
        else:
            import ffk2
            G = ffk2.Game
        self.g = g = G(ui, card)
        g.start()
        self.m = m = g.m
        # (ffe2.normals, with an end: every face's normal is made)
        n = {"eh": 6, "k640": 8, "esc": 8}[table]
        for _ in range(60):
            m.advance(frames=60)   # host: guest frames, counted
            if n <= g.word(g.eat("ffp_nfi")) < 100:
                break
        else:
            self.where("the normals were never made: %d" % g.word(g.eat("ffp_nfi")))
        self.ref = g.word(g.eat("ffe_k") + self.A["FFK_REFP"])
        if os.environ.get("FF_HMAX"):                # (every step may be halved at half refresh: 101.5)
            m.write(g.eat("ffe_k") + self.A["FFK_HMAX"], struct.pack("<H", 0x7FFF))
        self.st = ffstage.Stage(g, table)
        self.st._batch = self.batch
        # THE LOG: ffe_tlogcam's last word is a clip's line; it is made the frame's
        # period here, in the running guest, so no frame is stopped for its time
        self.tcam = 10
        a, old = g.eat("ffe_tlogcam"), struct.pack("<BH", 0xA1, g.e["ffe_tct"])
        code = m.read(a, 200)
        assert code.count(old) == 1, "ffe_tlogcam is not what it was"
        m.write(a + code.index(old), struct.pack("<BH", 0xA1, g.e["ffe_per"]))

    def where(self, what):
        """What the guest is doing, and the run is over"""
        g, m = self.g, self.m
        near = lambda e, a: max([(0, "?")] + [(v, k) for k, v in e.items() if v <= a]) if 0 <= a < 65536 else None     # noqa: E731
        for _ in range(8):
            m.advance(frames=1)   # host: guest frames, counted
            r = m.regs()
            ip = r["cs"] * 16 + r["ip"]
            print("     %04x:%04x frames %d tgo %d; the engine %s, the module %s, the spine %s" % (
                r["cs"], r["ip"], g.word(g.eat("ffe_frames")), m.read(g.eat("ffe_tgo"), 1)[0],
                near(g.e, ip - g.ebase), near(g.v, ip - g.vbase), near(g.s, ip - g.base)))
        r = m.regs()
        print("     registers", {k: "%04x" % v for k, v in r.items() if isinstance(v, int) and k != "ok"}, "the bases %05x %05x %05x" % (g.ebase, g.vbase, g.base))
        print("     the stack", m.read(r["ss"] * 16 + r["sp"], 192).hex(" ", 2))
        print("     the vectors", m.read(0, 0x130).hex(" ", 4))
        try:
            print("     faults:", m.faults()[-5:])
        except Exception as e:                      # noqa: BLE001
            print("     faults:", e)
        g.shot("ffrate-stuck.png")
        raise AssertionError(what)

    def clear(self):
        """The machine held where [ffe_tgo] may be written: NOT between the engine's three
        compares of it. A 3 written after the second is taken for a batch by the third, and
        a batch of 64 steps logs 14KB into a log of 5KB: the engine is written over, and
        the CPU ends in the vectors (seen twice in some 110 runs before this was here)"""
        g, m = self.g, self.m
        top = g.eat("..@ffe_t_keys")
        for _ in range(50):
            m.pause()
            r = m.regs()
            if not 0 <= r["cs"] * 16 + r["ip"] - top < 48:
                return
            m.advance(cycles=300)
        raise AssertionError("the guest never leaves the frame's top")

    def batch(self, keys, go):
        """Stage's, by the engine's own word: 86Box's least step is 1 ms, longer
        than the batch the breakpoint was to be armed in"""
        g, m = self.g, self.m
        m.bp_exec(); self.clear()
        m.write(g.eat("ffe_tin"), bytes(keys) or b"\0")
        self.st.poke("ffe_tn", len(keys))
        m.write(g.eat("ffe_tgo"), bytes([go]))
        for _ in range(500):
            m.advance(frames=2)   # host: guest frames, counted
            if m.read(g.eat("ffe_tgo"), 1)[0] == 4:
                return
        raise AssertionError("the batch never ended")

    def still(self, on):
        a = self.g.eat("ffe_set")
        self.m.write(a, bytes([self.m.read(a, 1)[0] & ~self.A["FFS_STILL"] | (self.A["FFS_STILL"] if on else 0)]))

    def stops(self, n, tag):
        """THE ENGINE'S OWN CLOCK, on any emulator (--clock): a stop behind the look at
        the clock every image has before its waits (..@ffe_t_mid's call of ffe_wnow), n
        times. AX there is PIT counts since the last present's rise; [ffe_sat] the same
        as the steps ended; the rises' own samples give the last image's period. A
        stopped machine's clock stands, so nothing is charged for the look"""
        g, m, out = self.g, self.m, []
        at = g.eat("..@ffe_t_mid")
        assert m.read(at, 1)[0] == 0xE8, "..@ffe_t_mid is not a call any more"
        w = lambda k: g.word(g.eat(k))                  # noqa: E731
        byte = lambda k: m.read(g.eat(k), 1)[0]         # noqa: E731
        over = g.eat("..@ffe_t_treplay")                # (the script's last frame is over: a frame that is ONE image
        m.bp_exec(at + 3, over)                         # - 118.12 - has no second, so the count is not known before)
        last = None
        for i in range(n):
            m.run()
            assert m.wait_stop(120) == "breakpoint", "image %d of %d never came" % (i, n)
            r = m.regs()
            if r["cs"] * 16 + r["ip"] == over:
                break
            rise = (w("ffe_psubs") << 16) - w("ffe_ppit")            # (the count runs down)
            if out:
                out[-1]["period"] = (rise - last) & 0xFFFFFFFF
            last = rise
            out.append(dict(tag=tag, i=i, frame=w("ffe_ti"), field=byte("ffe_field"), mid=r["ax"], sat=w("ffe_sat"),
                            one=bool(byte("ffe_set") & self.A.get("FFS_ONE", 0)),
                            steps=byte("ffe_sn"), strike=w("ffe_nk") // 2, long=byte("ffe_long"), owe=byte("ffe_owe"),
                            hot=byte("ffe_hot"), need=[w("ffe_need"), g.word(g.eat("ffe_need") + 2)]))
        m.bp_exec()
        return out

    def set(self, every, fine):
        self.fields = 2 if every else 1
        a, A = self.g.eat("ffe_set"), self.A
        v = self.m.read(a, 1)[0] & ~(A["FFS_RATE2"] | A["FFS_FINE"])
        self.m.write(a, bytes([v | (A["FFS_RATE2"] if every else 0) | (A["FFS_FINE"] if fine else 0)]))

    def frames(self, keys, tag=None):
        """The script through the real frame, not stopped. -> [each frame's period,
        in refreshes]: the word of the camera's log that held a clip's line.
        tag: with --anatomy or --clock, what this script is (its images are kept
        in self.images under it); None, and nothing is looked at"""
        g, m = self.g, self.m
        self.clear()
        m.write(g.eat("ffe_tin"), bytes(keys))
        self.st.poke("ffe_tn", len(keys)); self.st.poke("ffe_ti", 0)
        m.write(g.eat("ffe_tgo"), b"\3")

        def run():
            for _ in range(60):
                m.advance(frames=max(4, len(keys)))   # host: guest frames, counted
                if m.read(g.eat("ffe_tgo"), 1)[0] == 4:
                    break
            else:
                self.where("the script never ended: frame %d of %d" % (g.word(g.eat("ffe_ti")), len(keys)))
        if tag is not None and self.look == "anatomy":
            import os88marty as M
            with M.bp_trace(m, *self.marks, log=True, cap=4000000) as tr:
                run()
            assert not tr.overflowed, "more marks than the trace keeps"
            self.images += images_of([(self.marks[h["addr"]], h["cycles"]) for h in tr.hits if h["addr"] in self.marks],
                                     tag, self.fields)
        elif tag is not None and self.look == "clock":
            self.images += self.stops(len(keys) * self.fields, tag)
            run()
        else:
            run()
        n = self.tcam
        log = m.read(g.eat("ffe_tlog"), n * len(keys))
        out = [struct.unpack_from("<H", log, n * i + 8)[0] for i in range(len(keys))]
        self.ones += [bool(log[n * i + 6] & 4) for i in range(len(keys))]      # (ffe_tlogcam's flags: 4, a frame of one image)
        return [(v if v > 1.9 * self.ref else v + 65536) / self.ref for v in out]

    def flips(self, rec, every, fine):
        """-> {flipper: [the frames' periods a flip]}"""
        st, out = self.st, {}
        st.hold()
        self.set(every, fine)
        for i, state, key, u in rec["flips"]:
            it, f = iter(state), {}
            for n, k in rec["fields"]:
                f[n] = [next(it) for _ in range(k)] if k else next(it)
            st.put(f)
            self.still(True)                            # (the view comes, the ball kept where it lies)
            self.frames([0] * 40)
            self.still(False)
            self.ones = []
            p = self.frames([0] * 2 + [key] * FRAMES + [0] * 2, tag="flip %d at %.2f" % (i, u))
            vy = struct.unpack("<h", self.m.read(self.g.eat("ffs_vy"), 2))[0]
            out.setdefault(i, []).append(p[2:2 + FRAMES] + [u, vy])
            self.one_by = [a + b for a, b in zip(getattr(self, "one_by", [0] * FRAMES), self.ones[2:2 + FRAMES])]
        return out


def late(p):
    return [x > 2.5 for x in p]


# --- THE ANATOMY OF AN IMAGE (FLIPPER-SPEC 118.1) ----------------------------------
# --anatomy, MartyPC: the engine's labels (..@ffe_t_*, the module's ..@ffv_t_*, the
# spine's) logged by the debug server, the guest never stopped, as ffe1.py's. AN IMAGE
# is from the last present's rise (..@ffe_t_flip) to its own: what it does in between
# has to fit a refresh when the ball is at every refresh, two at half.
MAIN = {"flip": "after the sync", "end": "the frame's end", "out": "the spine", "frame": "keys", "step": "the steps",
        "cam": "camera", "pose": "poses", "rows": "rows", "disp": "displays", "comp": "compose", "mid": "wheel",
        "mrise": "wheel", "dlate": "displays late", "dlate1": "ahead", "wait": "wait"}
PARTS = ["after the sync", "(ball write)", "(palette)", "(rows after)", "the frame's end", "(sound sent)", "the spine", "(sound)", "keys",
         "the steps", "(the model)", "camera", "poses", "rows", "displays", "(by its budget)", "compose", "(the module's)", "wheel",
         "(commits)", "(poses)", "displays late", "(loose things)", "ahead", "WORK", "wait 1", "wait", "PERIOD"]
PAIRS = {"phys": "(the model)", "v_comp": "(the module's)", "v_boxw": "(ball write)", "v_pal": "(palette)",
         "v_pend": "(rows after)", "snd": "(sound)", "v_commit": "(commits)", "v_pose": "(poses)", "loose": "(loose things)",
         "dsp": "(by its budget)", "sndb": "(sound sent)"}


def marks_of(g):
    """address -> mark: the frame's own, and the pairs that are inside its parts"""
    import ffe1
    names = ffe1.mark_names(g)
    keep = set(MAIN) | {k + d for k in PAIRS for d in "01"}
    out = {a: k for a, k in names.items() if k in keep}
    if "..@ffp_t_fhit" in g.e:
        out[g.eat("..@ffp_t_fhit")] = "fhit"
    for k in ("dsp0", "dsp1"):                          # (the display's turn from its look at the clock: 118.12)
        if "..@ffe_q_" + k in g.e:
            out[g.eat("..@ffe_q_" + k)] = k
    for k in ("sndb0", "sndb1"):                        # (the sound's output, when the engine calls for it)
        if "..@ff_t_" + k in g.s:
            out[g.at("..@ff_t_" + k)] = k
    return out


def images_of(hits, tag, fields):
    """[(mark, clocks)] of one script -> a dict an image: clocks a part. The first image
    is not kept: its last present is the hold's, before the trace"""
    out, cur, last, t0, open_ = [], None, None, None, {}
    n, fr, fld, top = -1, -1, 0, False
    for k, c in hits:
        if k == "frame":                                # (the spine's: a frame begins. Its images are those presented
            top = True                                  # before the next - one, where the frame chose to be one: 118.12)
        if k == "fhit":
            if cur is not None:
                cur["strike"] += 1
            continue
        base = k[:-1]
        if base in PAIRS and k[-1] in "01":
            if k[-1] == "0":
                open_[base] = c
            elif base in open_ and cur is not None:
                cur["parts"][PAIRS[base]] = cur["parts"].get(PAIRS[base], 0) + c - open_.pop(base)
                if base == "phys":
                    cur["steps"] += 1
            continue
        if last is not None and cur is not None:
            part = "wait 1" if (last[0], k) == ("mid", "mrise") else MAIN[last[0]]
            cur["parts"][part] = cur["parts"].get(part, 0) + c - last[1]
        last = (k, c)
        if k == "flip":
            n += 1
            fr, fld, top = (fr + 1, 0, False) if top else (fr, fld + 1, False)
            if cur is not None:
                p = cur["parts"]
                p["PERIOD"] = c - t0
                p["WORK"] = p["PERIOD"] - p.get("wait", 0) - p.get("wait 1", 0)
                cur["frame"], cur["field"] = fr, fld
                out.append(cur)
            t0 = c
            cur = dict(tag=tag, i=n + 1, frame=0, field=0, strike=0, steps=0, parts={})
    last_of = {}
    for im in out:                                      # (how many images its frame had)
        last_of[im["frame"]] = max(last_of.get(im["frame"], 0), im["field"])
    for im in out:
        im["of"] = last_of[im["frame"]] + 1
    return out


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * q))] if v else 0


def anatomy(images, title, ref):
    """The table: clocks a part, the mean image, the 95th, the dearest; and a strike's"""
    if not images:
        return
    print("     %s: %d images; clocks a part: mean / 95th / most%s" % (
        title, len(images), "; a refresh is %d" % ref if ref else ""))
    hit = [im for im in images if im["strike"]]
    for part in PARTS:
        v = [im["parts"].get(part, 0) for im in images]
        if not any(v):
            continue
        h = [im["parts"].get(part, 0) for im in hit]
        print("       %-18s %7.0f %7d %7d%s" % (part, sum(v) / len(v), pct(v, .95), max(v),
                                                  "      a strike's: %7.0f %7d %7d" % (sum(h) / len(h), pct(h, .95), max(h)) if h else ""))
    if ref:
        over = [im["parts"]["WORK"] - ref for im in images if im["parts"]["WORK"] > ref]
        print("       %d of %d images have more work than a refresh%s; %d of the %d with a strike" % (
            len(over), len(images), ", by %d in the mean and %d at most" % (sum(over) / len(over), max(over)) if over else "",
            sum(im["parts"]["WORK"] > ref for im in hit), len(hit)))


# LATE FRAMES RECKONED OUT OF MARTYPC'S CLOCKS (--anatomy --turbo: at 14.3 MHz no image waits for another, so
# each one's whole work is seen). An image presents at the first rise after its work, so it takes
# ceil(work / a refresh) refreshes, and a frame of two images is late at three. Its work on another machine: what
# it did here, less what is only done in time left (the displays' late pass, the rows ahead), times the CPU's
# factor, plus the card's tax - its reads and writes of video memory times the card's clocks a byte.
#   RK_SHARE   MartyPC's clocks as counted. (The same replay work at 4.77 and at 14.3 MHz there differs by 0.7%: its
#              DRAM refresh takes the same share at both. A board whose refresh runs at the turbo clock is 2% better)
#   RK_BOX     86Box's 8088 does the frame's code in this much of MartyPC's clocks (the same replay images on both,
#              86Box worked back to no waits: 0.87 to 0.90 at 7.16 MHz, 0.91 at 4.77)
#   RK_BW, RK_COMP  accesses a clock of the ball's write and of the module's compose, fitted to what three cards
#              of 86Box's charge the same images (FLIPPER-SPEC 118.1). FITTED AGAIN ON ROUND ONE'S CODE (118.12): the
#              compose and the write lost clocks and kept their accesses, so the base's 0.050 and 0.022 read 60% of
#              what the OTI and the IBM VGA charge 1,487 images now (310 to 390 accesses a replay's image, 990 to
#              1,190 a flip's); and 86Box's 8088 is 0.91 of MartyPC's there, where it was 0.89
RK_REF, RK_SHARE, RK_BOX, RK_BW, RK_COMP = 102150, 1.0, 0.91, 0.069, 0.038
RK_ROWS = (("86Box's 8088 at 7.16 MHz, the OTI (6 clocks a byte): the check", RK_BOX, 6.0, 1.0),
           ("a real 8088 at 7.16 MHz, a card with no waits", 1.0, 0.0, 1.0),
           ("a real 8088 at 7.16 MHz, the OTI", 1.0, 6.0, 1.0),
           ("a real 8088 at 7.16 MHz, an IBM VGA (8)", 1.0, 8.0, 1.0),
           ("a real 8088 at 8 MHz, the OTI", 1.0, 6.0, 8 / 7.159092),
           ("a real 8088 at 10 MHz, the OTI", 1.0, 6.0, 10 / 7.159092))


def reckon(images, title):
    """-> [{name, late, of, over, images}]: printed, and for --json"""
    import math
    out = []
    if not images:
        return out
    ones = {}
    n1 = len({(im["tag"], im["frame"]) for im in images if im.get("of", 2) == 1})
    nf = len({(im["tag"], im["frame"]) for im in images})
    print("     %s: %d of %d frames were ONE image (118.12)" % (title, n1, nf))
    print("     %s, reckoned of these clocks for other machines (a frame is late at three refreshes):" % title)
    for name, cpu, tax, speed in RK_ROWS:
        by, over = {}, []
        for im in images:
            p = im["parts"]
            w = (p["WORK"] - p.get("displays late", 0) - p.get("ahead", 0) - p.get("(by its budget)", 0)) * RK_SHARE * cpu / speed
            w += (RK_BW * p.get("(ball write)", 0) + RK_COMP * p.get("(the module's)", 0)) * tax
            one = im.get("of", 2) == 1                  # (a frame of one image: two refreshes are its own)
            by.setdefault((im["tag"], im["frame"]), []).append(max(2 if one else 1, math.ceil(w / RK_REF)))
            ones[im["tag"], im["frame"]] = one
            if w > RK_REF * (2 if one else 1):
                over.append(w - RK_REF * (2 if one else 1))
        fr = [sum(v) for k, v in by.items() if len(v) == 2 or ones[k]]
        out.append(dict(machine=name, late=sum(x >= 3 for x in fr), of=len(fr), images_over=len(over), images=len(images),
                        over_mean=round(sum(over) / len(over)) if over else 0, over_most=round(max(over)) if over else 0))
        print("       %-62s %3d of %d frames late; %3d images over a refresh%s" % (
            name, out[-1]["late"], len(fr), len(over), ", by %d clocks in the mean, %d at most" % (
                out[-1]["over_mean"], out[-1]["over_most"]) if over else ""))
    return out


def clocked(images, title, ref):
    """--clock's table: PIT counts since the last present's rise, as the engine reads them"""
    if not images:
        return
    print("     %s: %d images; counts from the last present's rise (a refresh is %d): mean / 95th / most" % (title, len(images), ref))
    for name, sel in (("every image", lambda im: True), ("a strike's", lambda im: im["strike"]),
                      ("called long", lambda im: im["long"])):
        v = [im for im in images if sel(im)]
        if not v:
            continue
        for k, what in (("sat", "the steps ended"), ("mid", "all but the waits' work done")):
            x = [im[k] for im in v]
            print("       %-12s %-30s %6.0f %6d %6d   (%d images)" % (name, what, sum(x) / len(x), pct(x, .95), max(x), len(v)))
    x = [im["period"] for im in images if "period" in im]
    if x:
        print("       an image's period: %.0f in the mean; %d of %d over a refresh and a half" % (
            sum(x) / len(x), sum(p > 1.5 * ref for p in x), len(x)))


def show(rec, fl, rows=None):
    """rows: a list that gets one dict a flipper (--json)"""
    tot, n = 0, 0
    for i in sorted(fl):
        l = [sum(late(p[:FRAMES])) for p in fl[i]]
        by = [sum(late(p[:FRAMES])[k] for p in fl[i]) for k in range(FRAMES)]
        worst = max(max(p[:FRAMES]) for p in fl[i])
        tot, n = tot + sum(l), n + FRAMES * len(l)
        print("       flipper %d: %2d of %2d late; by the frame from the key %s; the longest %.2f refreshes"
              % (i, sum(l), FRAMES * len(l), by, worst))
        if rows is not None:
            rows.append(dict(flipper=i, late=sum(l), of=FRAMES * len(l), by_frame=by, longest=round(worst, 3),
                             flips=[dict(at=p[FRAMES], vy=p[FRAMES + 1], periods=[round(x, 3) for x in p[:FRAMES]])
                                    for p in fl[i]]))
    return tot, n


def span(v):
    """3 runs' figures as the spec writes a range: 11-12, or 12"""
    return "%d" % v[0] if min(v) == max(v) else "%d-%d" % (min(v), max(v))


def replay(b, images, every, fine):
    """The replayed game of ffe2.py --frames, each frame's period"""
    import ffe2
    if b.table == "esc":
        import ffs2
        out = subprocess.run([sys.executable, "-c", ffs2.RECORD2, str(ffs2.EDIR), str(RATE[b.card]), str(images), "4"],
                             check=True, capture_output=True, text=True).stdout
        inputs = json.loads(out)[0]
    elif b.table == "eh":
        out = subprocess.run([sys.executable, "-c", ffe2.RECORD2, str(ffe2.SIM), str(RATE[b.card]), str(images), "4"],
                             check=True, capture_output=True, text=True).stdout
        inputs = json.loads(out)[0]
    else:
        inputs = k640_inputs(b.card, images)
    b.st.hold()
    b.set(every, fine)
    p = []
    for i in range(0, len(inputs), 64):
        p += b.frames(inputs[i:i + 64], tag="replay %d" % i)[1:]        # (the first is reckoned from the hold)
    return p


def k640_inputs(card, images):
    import ffk2
    r = subprocess.run([sys.executable, "-c", ffk2.RECORD2, str(ffk2.KDIR),
                        str(RATE[card]), str(images), "4"], check=True, capture_output=True, text=True).stdout
    return json.loads(r)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("machine", nargs="*")
    ap.add_argument("--states", nargs=2)
    ap.add_argument("--table", choices=("eh", "k640", "both", "esc"), default="both", help="esc: ESCAPEMENT's replay, no flips")
    ap.add_argument("--flips", type=int, default=8)
    ap.add_argument("--replay", type=int, default=0)
    ap.add_argument("--no-fine", action="store_true")
    ap.add_argument("--plain", action="store_true", help="640K as a game begins: no card fitted, no Turbo")
    ap.add_argument("--rates", default="half,every")
    ap.add_argument("--runs", type=int, default=1, help="each machine and table this many times, a boot each, and the range")
    ap.add_argument("--json", metavar="FILE", help="every figure, machine-readable")
    ap.add_argument("--turbo", action="store_true", help="MartyPC's --turbo (marty-CARD alone): an XT's crystal undivided, "
                    "14.3 MHz. Nothing is late there: what an image wants")
    ap.add_argument("--anatomy", action="store_true", help="MartyPC: an image's clocks part by part, by logged marks")
    ap.add_argument("--clock", action="store_true", help="any machine: the engine's own clock an image, stopped at")
    ap.add_argument("--as", dest="scale", type=float, default=0, help="the frame decides as a machine this many times slower "
                    "would: [ffe_tscl], the test engine's (2: with --turbo, an 8088 at 7.16 MHz)")
    a = ap.parse_args()
    if a.states:
        print(json.dumps(states(*a.states, a.flips, a.plain)))
        return
    import ffe1
    import os88ui
    ffe1.B = Path(os.environ.get("FF_TESTDIR") or ROOT / "build/fftest")      # (ffk2.py's own word for it)
    doc = dict(tool="ffrate", late_over=2.5, frames_a_flip=FRAMES, flips=a.flips, fine=not a.no_fine, plain=a.plain,
               replay=a.replay, rates=a.rates.split(","), runs=a.runs, results=[])
    try:
        doc["commit"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                                       text=True).stdout.strip()
    except OSError:
        pass
    for name in a.machine:
        for table in ("eh", "k640") if a.table == "both" else (a.table,):
            card, mach = machine(name)
            marty = name.startswith("marty-")
            assert marty or not a.turbo, "--turbo is MartyPC's: an 86Box machine has its clock in its name"
            kw = dict(extra=("--turbo",)) if a.turbo else {}
            rec = host(table, card, a.flips, a.plain) if table != "esc" else None
            img = {"eh": "event360.img", "k640": "640k-360.img", "esc": "escap360.img"}[table]
            res = dict(machine=name, table=table, card=card, emulator="martypc" if marty else "86box",
                       mhz=(14.32 if a.turbo else 4.77) if marty else float(name.split("-")[1]), runs=[])
            doc["results"].append(res)
            for run in range(a.runs):
                with os88ui.boot("build/os8088-360.img", apps=str(ffe1.B / img), machine=mach, quick=True, **kw) as ui:
                    b = Bench(ui, table, card, name)
                    wt = [b.g.word(b.g.eat("ffe_wT") + 2 * i) for i in range(3)]
                    print("==== %s%s, %s: the card's %s; a refresh %d counts%s" % (
                        name, ", 14.3 MHz" if a.turbo else "", table, "/".join("%d" % v for v in wt), b.ref,
                        "; run %d of %d" % (run + 1, a.runs) if a.runs > 1 else ""), flush=True)
                    one = dict(card_counts=wt, refresh_counts=b.ref, rates={})
                    if a.scale:
                        b.m.write(b.g.eat("ffe_tscl"), struct.pack("<H", round(a.scale * 256)))
                        print("     the frame decides as a machine %.2f times slower would" % a.scale)
                    res["runs"].append(one)
                    if a.anatomy:
                        assert marty, "--anatomy counts MartyPC's clocks; --clock is for any machine"
                        b.look, b.marks = "anatomy", marks_of(b.g)
                    elif a.clock:
                        b.look = "clock"
                    per = b.ref * (12 if a.turbo else 4)       # (a refresh in CPU clocks, MartyPC: the PIT is the crystal by 12)
                    for r in a.rates.split(","):
                        every = r == "every"
                        q = one["rates"][r] = {}
                        if rec:
                            b.one_by = [0] * FRAMES
                            fl = b.flips(rec, every, not a.no_fine)
                            rows = []
                            print("     %s refresh:" % r)
                            tot, n = show(rec, fl, rows)
                            print("     %s refresh, the flips: %d of %d frames late%s" % (r, tot, n, "; ONE image: %d, by the frame "
                                  "from the key %s" % (sum(b.one_by), b.one_by) if every else ""), flush=True)
                            q["flips"] = dict(late=tot, of=n, flippers=rows, one=sum(b.one_by), one_by_frame=b.one_by)
                            if b.look:                  # (the images from the key's frame on)
                                ims, b.images = [im for im in b.images if 2 <= im["frame"] < 2 + FRAMES], []
                                q["flips"]["images"] = ims
                                (anatomy if b.look == "anatomy" else clocked)(
                                    ims, "the flips' images", (per if every else 0) if b.look == "anatomy" else b.ref)
                                if b.look == "anatomy" and a.turbo and every:
                                    q["flips"]["reckoned"] = reckon(ims, "the flips")
                        if a.replay:
                            b.ones = []
                            p = replay(b, a.replay, every, not a.no_fine)
                            l = late(p)
                            n1 = sum(b.ones)
                            run_ = best = 0
                            for x in l:
                                run_ = run_ + 1 if x else 0
                                best = max(best, run_)
                            print("     %s refresh, the replay: %d of %d frames late, the longest run %d%s" % (
                                r, sum(l), len(l), best, "; ONE image: %d of %d" % (n1, len(b.ones)) if every else ""), flush=True)
                            q["replay"] = dict(late=sum(l), of=len(l), longest_run=best, periods=[round(x, 3) for x in p],
                                               one=n1, one_of=len(b.ones))
                            if b.look:
                                ims, b.images = b.images, []
                                q["replay"]["images"] = ims
                                (anatomy if b.look == "anatomy" else clocked)(
                                    ims, "the replay's images", (per if every else 0) if b.look == "anatomy" else b.ref)
                                if b.look == "anatomy" and a.turbo and every:
                                    q["replay"]["reckoned"] = reckon(ims, "the replay")
                if a.json:                              # (after each boot: a run cut short leaves what it had)
                    Path(a.json).write_text(json.dumps(doc, indent=1) + "\n")
            if a.runs > 1:
                for r in a.rates.split(","):
                    qs = [one["rates"][r] for one in res["runs"]]
                    said = []
                    if "flips" in qs[0]:
                        said.append("the flips %s of %d frames late" % (span([q["flips"]["late"] for q in qs]), qs[0]["flips"]["of"]))
                    if "replay" in qs[0]:
                        said.append("the replay %s of %d" % (span([q["replay"]["late"] for q in qs]), qs[0]["replay"]["of"]))
                    print("==== %s, %s, %s refresh, %d runs: %s" % (name, table, r, a.runs, "; ".join(said)), flush=True)


if __name__ == "__main__":
    main()
