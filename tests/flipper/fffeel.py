#!/usr/bin/env python3
"""Floppy Flipper: A FLIP WITH THE BALL ON IT, timed (FLIPPER-SPEC 99).

    python3 tests/flipper/fffeel.py [vga|cga|herc ...] [--table eh|k640] [--all-cards] [--turbo] [--parts] [--every] [--machine M]
    --machine 8088-7.16-oti037c   the shipped engine on an 86Box machine of ffrate.py's making (FLIPPER-SPEC 118.1)

A replay's late frames say little of the feel: they are few, and they all fall where the
player looks - a flipper struck under the ball. So: the shipped engine, the ball put on each
flipper in turn (lying, rolling, near the tip, arriving - and CRADLED: held on the raised
flipper until it lies by the pivot, let down, flipped again: the owner's "full hold", whose
rise is the model's slow stroke), the key pressed, held or tapped, and the frames from the
press on read one by one:
  the periods     refreshes a frame, 2.00 when it is on time
  the clock       the model's time over the flip for each real second: 1.00 is full speed,
                  less is slow motion
  the answer      refreshes from the frame's top the key is seen at to the rise that first
                  shows the flipper moved
  up              refreshes from there to the image with a held flipper at its swing's end
                  (tests/flipper/ffswing.py has the model's beside it, and the ball's speed)
A VGA is judged on 86Box (OS88_EMU=86box): MartyPC's charges no wait states.
--parts (MartyPC): the late frames part by part.
"""
import argparse
import json
import math
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

FRAMES = int(os.environ.get("FF_FRAMES", "9"))                 # from the key's on: the swing is two, the ball leaves in four


def spots(fl, ball_r):
    """Where the ball is put: (name, flipper, key, x, y, vx, vy), whole units and 8.8 a step."""
    out = []
    for f in fl:
        a = f["rest"] * 2 * math.pi / 1024
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = (uy, -ux) if uy * 0 - ux * 1 < 0 else (-uy, ux)          # (the face that looks up)
        if ny > 0:
            nx, ny = -nx, -ny
        key = "ShiftLeft" if f["key"] == "L" else "ShiftRight"
        for name, d, up, v in (("lying", .35, .5, 0), ("rolling", .25, .5, 150), ("arriving", .6, 24, 0), ("near the tip", .7, .5, 60)):
            r = f["rb"] + (f["rt"] - f["rb"]) * d         # (the ball's radius is in `rb` and `rt` already: fftable.py, ktable.py)
            h = r / 256 + (ball_r if os.environ.get("FF_SPOTS_OLD") else 0) + up
            x, y = f["px"] / 256 + ux * d * f["len"] / 256 + nx * h, f["py"] / 256 + uy * d * f["len"] / 256 + ny * h
            vy = 350 if name == "arriving" else v * uy
            out.append((name, f["name"], key, round(x), round(y), round(v * ux), round(vy)))
    return out


def cradle(m, g, frame, fl, i, key, rest=6):
    """THE BALL HELD ON A RAISED FLIPPER, AND THE FLIPPER LET GO (the owner's "full hold", FLIPPER-SPEC 118.10): the key
    down, the ball put over the raised flipper, left until it lies still - in the pocket by the pivot, where a held ball
    ends - then the key up and `rest` images after the flipper is down. -> the ball lies on the resting flipper (or by
    its pivot): True; it rolled away: False. The next press is the slow stroke the model has for a ball there."""
    f = fl[i]
    w = lambda n, k="H": struct.unpack("<" + k, m.read(g.eat(n), struct.calcsize("<" + k)))      # noqa: E731
    for _ in range(60):                          # (the last flip's keys and swings are over)
        if not any(w("ffs_fp", "4H")[:len(fl)]) and not m.read(g.eat("ffe_in"), 1)[0] & 3:
            break
        frame()
    m.write(g.eat("ffs_state"), b"\0\0")
    m.write(g.eat("ffs_level"), b"\0\0")
    m.key(key, down=True, up=False)
    up = lambda: w("ffs_fp", "4H")[i]                                                            # noqa: E731
    for _ in range(40):
        frame()
        if up() == f["swing"]:
            break
    a = (f["rest"] + f["dir"] * f["swing"]) * 2 * math.pi / 1024
    ux, uy = math.cos(a), math.sin(a)
    x, y = f["px"] / 256 + ux * .5 * f["len"] / 256, f["py"] / 256 + uy * .5 * f["len"] / 256 - 22
    m.write(g.eat("ffs_state"), b"\0\0")
    m.write(g.eat("ffs_x"), struct.pack("<iihh", round(x) * 256, round(y) * 256, 0, 0))
    m.write(g.eat("ffs_fside"), bytes(8))        # (which side of each flipper it was on is of the place it was at)
    for k in ("ffp_fsz", "ffk_band"):
        if k in g.e:
            m.write(g.eat(k), b"\0")
    still, seen = 0, []
    for _ in range(150):                         # (it lies: eight images within a unit and a half - over the pivot it rocks)
        frame()
        seen = (seen + [w("ffs_x", "ii")])[-8:]
        still = 6 if len(seen) == 8 and all(max(v[k] for v in seen) - min(v[k] for v in seen) < 384 for k in (0, 1)) else 0
        if still > 5 or w("ffs_state")[0]:
            break
    m.key(key, down=False, up=True)
    for _ in range(60):
        frame()
        if not up():
            break
    for _ in range(rest):
        frame()
    bx, by = (v / 256 for v in w("ffs_x", "ii"))
    near = abs(bx - f["px"] / 256) < f["len"] / 256 + 12 and abs(by - f["py"] / 256) < f["len"] / 256 + 12
    return still > 5 and near and not w("ffs_state")[0] and not up()


# A TABLE: its floppy, its own code's map in build/, and where its flippers are (docs/plans/floppy-flipper)
PLANS = ROOT / "docs/plans/floppy-flipper"
TABLES = {"k640": ("640k-360.img", "ffk640", None),
          "eh": ("event360.img", "ffeh", PLANS / "sim/eh.table.json"),
          "esc": ("escape-t720.img", "ffesc", PLANS / "esc/escapement.table.json"),
          "ways": ("eight360.img", "ffoc", PLANS / "surf/model/eightways.table.json")}
# (its floppy is a 720KB one: the machines with a drive for it, the Hercules's having two)
BIG = {"esc": {"vga": "os8088_xt_vga_720b", "cga": "os8088_5150_cga_720b_gla", "herc": "os8088_5150_herc_720_gla"}}


def table_of(name, B):
    """-> (the floppy, its flippers, the ball's radius, the engine's constants), and ffe1 set to its symbols."""
    import ffe1
    img, code, js = TABLES[name]
    ffe1.B = B
    if js is None:
        import ffk2
        ffk2.TEST, ffe1.Game, T = B, ffk2.Game, ffk2.T
        fl, r = T.simmods()[1]["flippers"], T.simmods()[1].get("ball_r", 9)
    else:
        import fftable as T
        ffe1.Game.TABLE = code
        t = json.loads(js.read_text())
        fl, r = t["flippers"], t["ball_r"]
        if name == "ways":                        # (his own two, at home part way along their swing: the others are to be won)
            fl = [dict(f, rest=f["rest"] + f["dir"] * f["home"] & 1023) for f in fl[:2]]
        if any("swing" not in f for f in fl):     # (Event Horizon's are the model's constants)
            fl = [dict(f, swing=z) for f, z in zip(fl, T.simmods()[0].build_constants(140)["SWING"])]
    if not (B / img).exists():
        sys.exit("%s: no such floppy (%s)" % (B / img, name))
    return B / img, fl, r / 256 if r > 100 else r, T.A


def run(card, table, cards=False, turbo=False, parts=False, every=False, reps=1, machine=None):
    import ffe1
    import ffe10
    rate = {"vga": 140, "cga": 120, "herc": 100}[card]
    B = Path(os.environ.get("FF_BUILD") or ROOT / "build")
    img, fl, ball_r, A = table_of(table, B)
    rows, late_parts, paid = [], [], []
    machine = machine or BIG.get(table, ffe1.MACHINE)[card]
    with os88ui.boot("build/os8088-%d.img" % (720 if "herc_720" in machine else 360), apps=str(img), machine=machine, quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        end = g.eat("..@ffe_t_out")            # (behind ffe_period: [ffe_per] is this frame's)
        m.bp_exec(end)
        w = lambda n: g.word(g.eat(n))                      # noqa: E731
        ref = g.word(g.eat("ffe_k") + A["FFK_REFP"])
        nfl = len(fl)                            # (of `ways` his own two)

        def frame():
            ffe10.step(g)
            return struct.unpack("<I", m.read(g.eat("ffe_per"), 4))[0] / ref

        def pose():
            return tuple(struct.unpack("<%dH" % nfl, m.read(g.eat("ffe_pose"), 2 * nfl)))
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
        names = ffe1.mark_names(g) if parts else {}
        k = 0
        ones = lambda: w("ffe_ones") if "ffe_ones" in g.e else 0                 # noqa: E731
        n1 = [0]                                 # (frames of a flip that every refresh made ONE image: 118.12)

        def dress():
            if table == "k640":
                m.write(g.eat("ffs_turbo"), struct.pack("<H", int(turbo)))
                m.write(g.eat("ffs_heat"), b"\0\0")
                m.write(g.eat("ffp_tleft"), struct.pack("<2H", 1, 1))   # (its play clocks are owed: written, the next step is due - 118.13)
                m.write(g.eat("ffq") + A["FFQ_STEPS"], struct.pack("<H", 5 if turbo else 4))

        def flip(name, which, key, hold, before, n=FRAMES):
            """The key down, n frames read. hold: held through; else let go after three frames."""
            p0, t0, o0 = pose(), w("ffs_t"), ones()
            fourths = g.word(g.eat("ffq") + A["FFQ_STEPS"])  # (5 in Turbo, 2 in Event Horizon's TIME DILATION)
            fi = next(j for j, f in enumerate(fl) if f["name"] == which)
            m.key(key, down=True, up=False)
            per, moved, hits, up = [], None, [], None
            if parts:
                hits, per, moved = trace(M, m, g, names, end, ref, n, key if not hold else None, pose, p0)
            else:
                owes = []
                for i in range(n):
                    per.append(frame())
                    owes.append(m.read(g.eat("ffe_owe"), 1)[0] if "ffe_owe" in g.e else 0)
                    if moved is None and pose()[fi] != p0[fi]:    # (its own: another of its Shift's may be out of the view)
                        moved = sum(per)
                    if up is None and hold and g.word(g.eat("ffs_fp") + 2 * fi) >= fl[fi].get("swing", 1 << 15):
                        up = sum(per)
                    if i == 2 and not hold:
                        m.key(key, down=False, up=True)
                # (the images from the press to the last that owed a step, and the most that were owed)
                paid.append((max([i + 1 for i, v in enumerate(owes) if v] or [0]), max(owes)))
            steps = (w("ffs_t") - t0) & 0xFFFF
            if moved is None and not parts:
                print("       (its picture did not change: the view at %d, the ball %d, its place %d, picture %d, state %d, on %02X, nr %s pk %s pfp %s)" % (
                    w("ffe_cam"), w("ffe_bcy"), w("ffs_fp") if fi == 0 else g.word(g.eat("ffs_fp") + 2 * fi), pose()[fi], w("ffs_state"), m.read(g.eat("fin_on"), 1)[0] if "fin_on" in g.e else 0,
                    m.read(g.eat("ffe_nr"), 16).hex(), m.read(g.eat("ffe_pk"), 16).hex(), m.read(g.eat("ffe_pfp"), 16).hex()))
            n1[0] += (ones() - o0) & 0xFFFF
            if hold:
                m.key(key, down=False, up=True)
            real = sum(per) / {"vga": 70, "cga": 60, "herc": 50}[card]
            pace = steps / (rate * fourths / 4) / real
            rows.append((name, which, per, pace, moved, before, up))
            if parts and os.environ.get("FF_NEED"):
                print("       before the steps, the steps, after them: " + "  ".join("%d+%d+%d" % tuple(dict(h).get(k, 0) // 1000 for k in ("TOSTEP", "step", "NEED")) for h in hits))
            late_parts.extend((name, which, i, h) for i, h in enumerate(hits) if per[i] > 2.5)
            print("   %-13s %-7s %-6s %s  the clock %.2f, the answer %s%s" % (
                name, which, "held" if hold else "tapped", " ".join("%.0f" % v for v in per), pace, "%.1f" % moved if moved else "-",
                ", up in %.0f" % up if up else ""))
            for _ in range(12):
                frame()
        for rep in range(reps):
            for name, which, key, x, y, vx, vy in spots(fl, ball_r):
                hold = (k + rep) % 2                        # (held through, or tapped: three frames)
                k += 1
                # (held where it is to lie until the view has come to it and stands)
                still, cam = 0, None
                for i in range(40):
                    m.write(g.eat("ffs_state"), b"\0\0")
                    m.write(g.eat("ffs_level"), b"\0\0")   # (the last shot may have left it on a ramp)
                    m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, 0, 0))
                    frame()
                    c_, cam = cam, w("ffe_cam")
                    still = still + 1 if c_ == cam else 0
                    if still > 6:
                        break
                m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, vx, vy))
                dress()
                before = [frame() for _ in range({"lying": 5, "rolling": 6, "arriving": 2}.get(name, 3) + k % 2)]
                flip(name, which, key, hold, before)
            # THE BALL HELD, LET DOWN AND FLIPPED AGAIN (the owner's "full hold"): the stroke the model slows for a ball by
            # the pivot, its whole rise - twice the frames
            for i, f in enumerate(fl if "swing" in fl[0] and table != "ways" else ()):
                key = "ShiftLeft" if f["key"] == "L" else "ShiftRight"
                dress()
                if not cradle(m, g, frame, fl, i, key):
                    print("   %-13s %-7s the ball did not stay on the held flipper" % ("cradled", f["name"]))
                    continue
                dress()
                flip("cradled", f["name"], key, True, [], 2 * FRAMES)
        m.bp_exec()
    per = [v for r in rows for v in r[2]]
    lim = 2.5
    q = dict(card=card, table=table, mean=sum(per) / len(per), late=sum(v > lim for v in per), of=len(per), worst=max(per),
             flips=sum(any(v > lim for v in r[2]) for r in rows), n=len(rows), pace=min(r[3] for r in rows),
             pacem=sum(r[3] for r in rows) / len(rows), answer=max(r[4] or 99 for r in rows), slow=0)
    # (a key pressed as a frame ends is in the map for the next one; 86Box's keyboard takes a while to send it, and that is one more)
    # ...AN IMAGE LATE: past the key's own image, a refresh over or not (3.5; before 118.10 it was any answer over 2.5)
    # (not the cradled ones': their rise is the model's slow stroke, whose first image is not half a picture up)
    q["slow"] = sum((r[4] or 99) > (5.5 if os.environ.get("OS88_EMU") == "86box" else 3.5) for r in rows if r[0] != "cradled")
    print("==== %s, %s%s: %d flips of %d with a late frame; %d of %d frames late, %.2f refreshes a frame, %.0f at most; the clock %.2f "
          "in the mean, %.2f at worst; the flipper answers in %.1f refreshes at most" % (
              card, table, ", Turbo" if turbo else ", all cards" if cards else "", q["flips"], q["n"], q["late"], q["of"], q["mean"], q["worst"], q["pacem"], q["pace"], q["answer"]))
    q["one"] = n1[0]
    if every:
        print("     %d of the %d frames were ONE image (118.12)" % (n1[0], len(per)))
    ups = [r[6] for r in rows if r[6] and r[0] != "cradled"]
    if ups:                                                 # (a held flipper with the ball on it or coming: the swing as it is SEEN)
        q["up"], q["upmax"] = sum(ups) / len(ups), max(ups)
        print("     a held flipper is up %.1f refreshes from the key in the mean, %.0f at most (%d flips; the cradled ones' rise is the model's slow stroke)"
              % (q["up"], q["upmax"], len(ups)))
    if paid:
        print("     steps owed: %d at most, and none after image %d of a flip (%.1f in the mean)"
              % (max(n for _, n in paid), max(i for i, _ in paid), sum(i for i, _ in paid) / len(paid)))
    if parts:
        for name, which, i, p in late_parts:
            print("     late %-12s %-6s frame %d: %s" % (name, which, i, "  ".join("%s %dk" % (n, v / 1000) for n, v in p if v >= 900)))
    return q


SEG = [("keys", "frame", "step"), ("step", "step", "cam"), ("camera", "cam", "pose"), ("poses", "pose", "rows"), ("rows", "rows", "disp"),
       ("display", "disp", "comp"), ("compose", "comp", "mid"), ("wait 1", "mid", "mrise"), ("wheel..", "mrise", "dlate"), ("dlate", "dlate", "dlate1"), ("ahead", "dlate1", "wait"),
       ("wait 2", "wait", "flip"), ("after", "flip", "end"), ("score", "end", "out"), ("sound", "out", "frame")]


def trace(M, m, g, names, end, ref, n, tap, pose, p0):
    """n frames by their marks: a list of (part, clocks) a frame, their periods, when the flipper moved."""
    out, per, moved = [], [], None
    marks = {a: k for a, k in names.items() if k in {x for s in SEG for x in s[1:]} | {"phys0", "phys1"} or k.startswith("v_")}
    flips = []
    for i in range(n):
        m.bp_exec(*set(list(marks) + [end]))
        cur = []
        c0 = m.status()["cycles"]
        acc = {}
        steps = []
        while True:
            m.run()
            assert m.wait_stop(60) == "breakpoint"
            r = m.regs()
            a, c = r["cs"] * 16 + r["ip"], m.status()["cycles"]
            k = marks.get(a, "out")
            cur.append((k, c))
            if a == end:
                break
        seq = [("out", c0)] + cur
        main = [(k, c) for k, c in seq if not k.startswith("v_") and k not in ("phys0", "phys1")]
        for (k, c), (_, d) in zip(main, main[1:]):
            acc[k] = acc.get(k, 0) + d - c
        for (k, c), (l, d) in zip(seq, seq[1:]):
            if k == "phys0":
                steps.append((d - c) // 1000)
        at = dict((k, c) for k, c in main)
        if "cam" in at and "mid" in at and flips:
            acc["TOSTEP"], acc["NEED"] = at["step"] - flips[-1], at["mid"] - at["cam"]
        flips += [c for k, c in seq if k == "flip"]
        acc["REAL"] = (flips[-1] - flips[-2]) if len(flips) > 1 else 0
        acc["ALL"] = cur[-1][1] - c0
        vs = {}
        for j, (k, c) in enumerate(seq):
            if k.startswith("v_") and k.endswith("0"):
                e = next((d for l, d in seq[j + 1:] if l == k[:-1] + "1"), None)
                if e:
                    vs[k[:-1]] = vs.get(k[:-1], 0) + e - c
        out.append([(k, v) for k, v in acc.items()] + [("[" + k, v) for k, v in vs.items()] + [("[steps %s" % "+".join(map(str, steps)), sum(steps) * 1000)])
        per.append(struct.unpack("<I", m.read(g.eat("ffe_per"), 4))[0] / ref)
        if moved is None and pose() != p0:
            moved = sum(per)
        if i == 2 and tap:
            m.key(tap, down=False, up=True)
    m.bp_exec(end)
    return out, per, moved


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--table", choices=tuple(TABLES), default="k640")
    ap.add_argument("--all-cards", action="store_true", help="640K with every card at its third")
    ap.add_argument("--turbo", action="store_true")
    ap.add_argument("--parts", action="store_true")
    ap.add_argument("--every", action="store_true", help="the ball at every refresh")
    ap.add_argument("--machine", help="another machine than the card's 4.77 MHz one, with that card in it: a MartyPC machine's name, or "
                    "vm/NAME, one of 86Box's (its cpu_speed is its 86box.cfg's), or ffrate.py's CPU-MHZ-CARD (8088-7.16-oti037c: "
                    "86Box, made for the run); read, not judged")
    a = ap.parse_args()
    if (a.machine or "").startswith("vm/"):
        os.environ.update(OS88_EMU="86box", OS88_86BOX_VM=a.machine[3:])
        a.machine = None if "286" not in os.environ["OS88_86BOX_VM"] else "at286_" + a.cards[0]
        read = True
    elif a.machine and a.machine.count("-") == 2 and a.machine.split("-")[1][:1].isdigit():
        import ffrate                                       # (ffrate.py's name of an 86Box machine: 8088-7.16-oti037c)
        card, a.machine = ffrate.machine(a.machine)
        a.cards, read = [card], True
    else:
        read = a.machine is not None
    # WHAT IT IS HELD TO, with the ball ON the flipper (118.10): frames late of a hundred, the clock's mean and its worst flip,
    # flips answered an image late. The answer is what 118.10 mended and is held hard: the engine before it has 2 or 3 flips
    # of 20 whose key's image shows nothing, on the VGA; now none. The rest is what the engine does today with room for a run's
    # scatter - a late frame near a flip's end is 0.94 of that flip's clock, two 0.89 - and is the fence for what comes next.
    # The ring cards' late frames are their rows'
    LIMITS = {("vga", "k640"): (4, .98, .93, 0), ("vga", "eh"): (4, .98, .93, 0), ("vga", "esc"): (4, .98, .93, 0),
              ("cga", "k640"): (14, .97, .78, 1), ("cga", "eh"): (6, .98, .93, 1),
              ("herc", "k640"): (18, .96, .70, 1), ("herc", "eh"): (6, .96, .85, 1)}
    ok = True
    for c in a.cards:
        q = run(c, a.table, a.all_cards, a.turbo, a.parts, a.every, machine=a.machine)
        if a.every or read or (c, a.table) not in LIMITS:
            print("     %s: no limits here: read the figures" % c)
            continue
        late, mean, worst, slow = LIMITS[c, a.table]
        if a.turbo:                                         # five steps a frame: a strike that lasts owes eight and LOSES the rest
            late, mean, worst, slow = max(12, late), min(.90, mean), min(.70, worst), 1
        elif a.all_cards:
            late, mean, worst = max(8, late), min(.96, mean), min(.78, worst)
        good = 100 * q["late"] <= late * q["of"] and q["pacem"] >= mean and q["pace"] >= worst and q["slow"] <= slow
        print("     %s: %s" % (c, "within its limits" if good else
                               "OVER ITS LIMITS (%d late of 100, a clock of %.2f, %.2f at worst, %d answers an image late; it has %d)"
                               % (late, mean, worst, slow, q["slow"])))
        ok = ok and good
    sys.exit(0 if ok else 1)
