#!/usr/bin/env python3
"""The frame ROUND THE MODEL, block by block (FLIPPER-SPEC 118.6). A bench and no row.

ffe2.py --frames (Event Horizon) and ffk2.py --frames (640K) replay a played game an
image at a time through the real frame, with every `..@ffe_t_*` mark a logged
breakpoint on MartyPC: the guest carries no instrument. This puts MORE marks down -
the engine's `..@ffe_r_*` labels, the local labels of the frame's own routines, the
video module's verbs' doors, the spine's frame - and prints, for every pair of marks
that follow one another in a frame, the clocks between them: how often a frame, the
median (an idle image's), the mean, the dearest 5%. Marks in COUNT are counted and
not cut at (a routine many callers have: the clock's read).

    python3 tests/flipper/ffround.py vga [--table eh|k640] [--json out.json]
    python3 tests/flipper/ffround.py --diff before.json after.json

FF_NOBUILD=1 and FF_TESTDIR as ffe2.py. MartyPC's VGA charges no wait states: floors.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffe1                # noqa: E402
import ffe2                # noqa: E402

# Every local label of these is a mark...
WHOLE = ("ffe_v_frame", "ffe_display", "ffe_dlate", "ffe_ahead", "ffe_kwait", "ffe_nwait", "ffe_poses",
         "ffe_half", "ffe_keys", "ffe_queue", "ffe_props", "ffe_input", "ffa_input", "ffa_image", "ffe_period", "ffe_palt",
         "ffe_camera", "ffe_pick", "ffe_turn")
# ...and these by name
MARKS = ("ffe_play", "ffe_play.nofx", "ffe_play.place", "ffe_play.nk", "ffe_play.pl", "ffe_play.still",
         "ffe_turn", "ffe_turn.turn", "ffe_turn.unit", "ffe_turn.dir", "ffe_pick", "ffe_pick.roll",
         "ffe_camera", "ffe_camera.noclip", "ffe_camera.vgo", "ffe_camera.moveto", "ffe_camera.vhave",
         "ffe_wheel", "ffe_wheel.go", "ffe_wcalib", "ffe_period", "ffe_palt", "ffe_rowsw", "ffe_input",
         "ffe_dline1", "ffe_dbox", "ffe_vr", "ffe_vrmid", "ffe_vrown", "ffe_vout", "ffe_passed",
         "ffa_image", "ffa_code", "ffa_keys", "ffn_end", "ffe_sfxev", "ffe_flipfx")
# counted, not cut at
COUNT = ("ffe_clk", "ffe_wnow", "ffe_dtime", "ffe_ksamp", "ffe_sec", "ffe_setpose", "ffe_due", "ffe_inview",
         "ffp_nfill", "ffe_sdrain")
SPINE = ("ff_main.drain", "ff_main.go", "ff_main.nohelp", "ff_main.nofx", "ff_place", "ff_hkey", "ff_ksamp")

_plain = ffe1.mark_names
_parts = ffe1.frame_parts
_table = ffe1.table
INSIDE = False                                      # the module's writers' labels too (--inside)
RUNS = []                                           # a rate's hits, as they come


def mark_names(g):
    names = _plain(g)
    have = set(names)

    def put(addr, name):
        if addr not in have:
            have.add(addr)
            names[addr] = name
    for k in g.e:
        if k.startswith("..@ffe_r_"):
            put(g.eat(k), "r." + k[9:])
    for k in g.e:
        r = k.split(".")[0]
        if (r in WHOLE and not k.startswith("..@")) or k in MARKS or k in COUNT:
            put(g.eat(k), k)
    for k in g.v:
        if k.startswith("ffv_v_"):
            put(g.vat(k), "V." + k[6:])
        elif INSIDE and (k.split(".")[0] in ("fd_write", "fd_write2", "ffv_dlate", "ffv_dball", "ffv_dbud")
                         or k in ("fd_r_vga", "fd_r_vga.r", "fd_r_ln1", "fd_r_ln2", "fd_r_ln3")):
            put(g.vat(k), "v_" + k)
    for k in SPINE:
        if k in g.s:
            put(g.at(k), k)
    return names


def frame_parts(hits):
    RUNS.append(list(hits))
    return _parts(hits)


def group(a, b, verb):
    """Whose clocks the stretch from mark a to mark b is."""
    st = a.startswith
    if st(("V.", "v_")):
        return "(the module: %s)" % verb
    if a in ("frame", "ff_main.drain", "ff_main.go", "ff_hkey", "ff_main.nohelp", "ff_place", "ff_ksamp"):
        return "keys: the spine"
    if a in ("ffe_v_frame", "keys", "ffe_v_frame.notest", "r.keys1", "ffe_v_frame.go") or st(("ffe_keys", "ffa_keys")):
        return "keys: the engine"
    if a == "phys0":
        return "(the steps)"
    if a == "phys1" and b == "phys0":
        return "play: between two steps"
    if a in ("step", "ffe_v_frame.real", "ffe_play", "ffe_play.nofx", "ffe_flipfx") or st(("ffa_image", "ffe_input", "ffa_input")):
        return "play: before the steps"
    if a in ("phys1", "ffe_sfxev", "ffe_play.place", "ffe_play.nk"):
        return "play: after the steps (long? where?)"
    if a in ("ffe_play.pl", "ffe_play.still") or st(("ffe_turn", "ffe_pick")):
        return "place, pole, frame"
    if a == "cam" or st("ffe_camera"):
        return "camera"
    if a == "r.ride":
        return "(the table: ride)"
    if a == "pose" or st("ffe_poses"):
        return "poses"
    if a == "r.props" or st(("ffe_props", "walk", "loose")):
        return "(the table: props' walk)"
    if a == "ffe_queue" and not b.startswith("ffe_queue") and b != "rows":
        return "(the table: after the queue)"
    if st("ffe_queue"):
        return "props: the queue"
    if a in ("rows", "ffe_rowsw", "r.vrows", "r.vrows1"):
        return "rows"
    if a in ("disp", "ffe_v_frame.disp", "ffe_dline1") or st("ffe_display"):
        return "display: the look"
    if a in ("comp", "ffe_v_frame.shown", "ffe_v_frame.occ", "r.half1", "r.ballc1") or st("ffe_half"):
        return "compose: round it"
    if a in ("mid", "ffe_v_frame.nset", "ffe_v_frame.need"):
        return "need, passed"
    if a == "ffe_passed":
        return "need, passed" if b == "ffe_v_frame.present" else "wait 1"
    if a in ("ffe_vrmid",) or (a == "ffe_vrown" and b == "mrise"):
        return "wait 1"
    if a in ("mrise", "ffe_v_frame.mid1"):
        return "palette: round it"
    if a in ("ffe_v_frame.present", "ffe_v_frame.wh", "ffe_v_frame.nowheel", "ffe_wcalib") or st("ffe_wheel"):
        return "wheel"
    if a in ("dlate", "ffe_dbox") or st("ffe_dlate"):
        return "displays late: the look"
    if a == "dlate1" or st("ffe_ahead"):
        return "ahead"
    if a == "r.ahead1":
        return "flip: round it"
    if a == "ffe_vout":
        return "flip: out of the blank"
    if a in ("wait", "ffe_v_frame.w", "ffe_v_frame.w1", "ffe_v_frame.wevery", "ffe_v_frame.w2", "ffe_v_frame.w3"):
        return "wait 2: round it"
    if st(("ffe_kwait", "ffe_nwait")):
        return "wait 2: sampling"
    if a in ("ffe_vrown", "ffe_vr"):
        return "wait 2: the spin"
    if a in ("ffe_v_frame.w4", "flip", "ffe_v_frame.flipped", "ffe_v_frame.pal", "ffe_v_frame.pal1",
             "ffe_v_frame.nopal", "ballw") or st("ffe_palt"):
        return "present: round it"
    if a == "end" or st("ffe_period"):
        return "period"
    if a in ("ffe_v_frame.nomw",):
        return "(the test's log)"
    if a in ("ffe_v_frame.next", "ffe_v_frame.done", "ffe_v_frame.nohi", "ffe_v_frame.nolog", "ffa_code", "ffn_end"):
        return "the frame's end (the song wanted)"
    if a in ("out", "ff_main.nofx"):
        return "the spine: to the sound"
    if a == "snd0":
        return "(the sound)"
    if a == "snd1":
        return "the spine: to the sound"
    return "? " + a


IDLE = ("wait 1", "wait 2: sampling", "wait 2: the spin", "flip: out of the blank")
NOTOURS = ("(the steps)", "(the sound)", "(the test's log)")


def profile(hits):
    """-> {"frames": n, "seg": {"a > b": [(clocks, times) a frame]}, "count": {mark: [hits a frame]},
    "order": [seg...], "grp": {group: [clocks a frame]}, "play": [a ball moves in the frame],
    "struck": [a flipper was struck]}."""
    cut = [i for i, (n, _) in enumerate(hits) if n == "frame"]
    seg, cnt, order, grp, play, struck = {}, {}, [], {}, [], []
    nfr = 0
    for i, j in zip(cut[1:-1], cut[2:]):
        fr = hits[i:j + 1]
        if not any(n == "phys0" for n, _ in fr):       # (a hold between two scripts)
            continue
        here, c, g, prev, verb = {}, {}, {}, None, ""
        for n, t in fr:
            if n in COUNT:
                c[n] = c.get(n, 0) + 1
                continue
            if n.startswith("V.") and "." not in n[2:]:
                verb = n[2:]
            if prev is not None:
                k = "%s > %s" % (prev[0], n)
                here[k] = here.get(k, [0, 0])
                here[k][0] += t - prev[1]
                here[k][1] += 1
                if k not in seg:
                    seg[k] = []
                    order.append(k)
                gk = group(prev[0], n, verb)
                g[gk] = g.get(gk, 0) + t - prev[1]
            prev = (n, t)
        for k in set(seg) | set(here):
            seg.setdefault(k, [])
            if len(seg[k]) < nfr:
                seg[k] += [(0, 0)] * (nfr - len(seg[k]))
            seg[k].append(tuple(here.get(k, (0, 0))))
        for k in set(cnt) | set(c):
            cnt.setdefault(k, [0] * nfr).append(c.get(k, 0))
        for k in set(grp) | set(g):
            grp.setdefault(k, [0] * nfr).append(g.get(k, 0))
        names = set(n for n, _ in fr)
        play.append("ffe_display.cmv" in names and "ffe_display.cstop" not in names)
        struck.append(any(a == "phys0" and b[1] - a_t > 9000 for (a, a_t), b in zip(fr, fr[1:])))
        nfr += 1
    return {"frames": nfr, "seg": seg, "count": cnt, "order": order, "grp": grp, "play": play, "struck": struck}


def q(v, f):
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * f))] if v else 0


def rnd(p, which):
    """A frame's ROUND: every group that is the engine's or the spine's own and is not a wait."""
    ks = [k for k in p["grp"] if k[0] not in "(?" and k not in IDLE]
    return [sum(p["grp"][k][i] for k in ks) for i in which]


def kinds(p):
    n = p["frames"]
    return (("all", list(range(n))),
            ("a ball moves, no strike", [i for i in range(n) if p["play"][i] and not p["struck"][i]]),
            ("a ball moves, a strike", [i for i in range(n) if p["play"][i] and p["struck"][i]]),
            ("no ball moves", [i for i in range(n) if not p["play"][i]]))


def show(title, p, segs=True):
    n = p["frames"]
    if segs:
        print("  ---- %s: %d frames, block by block" % (title, n))
        print("    %-44s %6s %8s %8s %8s %8s" % ("between", "in", "times", "median", "mean", "95th"))
        for k in p["order"]:
            v = p["seg"][k]
            cl = [a for a, _ in v]
            tm = [b for _, b in v]
            used = sum(1 for b in tm if b)
            print("    %-44s %5d%% %8.2f %8d %8.0f %8d" % (k, 100 * used // n, sum(tm) / n, q(cl, 0.5), sum(cl) / n, q(cl, 0.95)))
    for name, which in kinds(p):
        if not which:
            continue
        r = rnd(p, which)
        print("  ---- %s, %s: %d frames. THE ROUND a frame: median %d, mean %d, 95th %d"
              % (title, name, len(which), q(r, 0.5), sum(r) / len(r), q(r, 0.95)))
        for k in sorted(p["grp"], key=lambda k: (k[0] in "(?", k in IDLE, k)):
            v = [p["grp"][k][i] for i in which]
            print("    %-44s %8d %8.0f %8d" % (k, q(v, 0.5), sum(v) / len(v), q(v, 0.95)))
        print("    counted a frame (mean / most): " + "  ".join(
            "%s %.2f/%d" % (k, sum(v[i] for i in which) / len(which), max(v[i] for i in which))
            for k, v in sorted(p["count"].items())))


def late_pass(hits, every):
    """THE DISPLAYS' LATE PASS against what it was given (FLIPPER-SPEC 92.9): from the last
    present to its door, what was left before the image's sync less the margin, what it
    took - and where, for one that took over twice that."""
    flips = [t for n, t in hits if n == "flip"]
    gaps = sorted(b - a for a, b in zip(flips, flips[1:]))
    ref = gaps[len(gaps) // 2] // (1 if every else 2)       # a refresh, clocks
    marg = 4608 * 4
    last, calls, over, i = None, 0, [], 0
    while i < len(hits):
        n, t = hits[i]
        if n == "flip":
            last = t
        elif n == "dlate" and last is not None:
            j = i
            while j < len(hits) and hits[j][0] != "dlate1":
                j += 1
            if j < len(hits):
                took = hits[j][1] - t
                given = ref * (1 if every else 2) - marg - (t - last)
                if took > 2000:
                    calls += 1
                    if took > 2 * max(given, 0) + 2000:
                        seg = {}
                        for (a, ta), (b, tb) in zip(hits[i:j], hits[i + 1:j + 1]):
                            if a in COUNT or b in COUNT:
                                continue
                        prev = None
                        for a, ta in hits[i:j + 1]:
                            if a in COUNT:
                                continue
                            if prev is not None and ta - prev[1] >= 1500:
                                seg["%s > %s" % (prev[0], a)] = seg.get("%s > %s" % (prev[0], a), 0) + ta - prev[1]
                            prev = (a, ta)
                        seq = " ".join("%s@%d" % (a.replace("ffe_dlate", "").replace("ffe_", ""), ta - t)
                                       for a, ta in hits[i:j + 1]
                                       if a in ("ffe_dtime", "V.dlate", "v_dlate1", "V.dtext", "ffe_dline1", "ffe_dlate.own1",
                                                "ffe_dlate.write", "ffe_dlate.w1", "ffe_dlate.r", "V.dlate.go", "ffe_dbox"))
                        if INSIDE:
                            h2, pv = {}, None
                            for a, ta in hits[i:j + 1]:
                                if a in COUNT:
                                    continue
                                if pv is not None and (pv[0].startswith(("v_", "V.")) or a.startswith(("v_", "V."))):
                                    k2 = "%s>%s" % (pv[0], a)
                                    h2.setdefault(k2, [0, 0])
                                    h2[k2][0] += 1
                                    h2[k2][1] += ta - pv[1]
                                pv = (a, ta)
                            seq += "\n          " + "  ".join("%s x%d %d" % (k2, c, tt) for k2, (c, tt) in h2.items() if tt >= 600)
                            # each call of the verb: when, and the rows its writer wrote (bytes, by the VGA's
                            # 516 + 144 a byte; which of the two writers called)
                            who, call = "", None
                            for (a, ta), (b, tb) in zip(hits[i:j], hits[i + 1:j + 1]):
                                if a == "V.dlate":
                                    call = [ta - t, []]
                                    seq += "\n          FFV_DLATE at %d (%d units left by the clock):" % (
                                        ta - t, (ref * (1 if every else 2) - marg - (ta - last)) // 256)
                                if a in ("v_fd_write", "v_fd_write2"):
                                    who = a[4:]
                                if a == "v_fd_r_vga" and b == "v_fd_r_vga.r":
                                    seq += " %s:%db" % (who[6:] or "1", round((tb - ta - 516) / 144))
                        over.append((t - last, given, took, seg, seq))
            i = j
        i += 1
    print("  ---- the displays' late pass: %d passes that worked; %d took over twice what the clock gave"
          % (calls, len(over)))
    for since, given, took, seg, seq in [o for o in over if o[1] > -200000 and o[2] > 20000][:8]:
        print("      at %d from the present, given %d, took %d: %s\n          %s"
              % (since, given, took, "  ".join("%s %d" % kv for kv in seg.items()), seq))


def table(title, parts):
    _table(title, parts)
    late_pass(RUNS[-1], "every" in title)
    p = profile(RUNS[-1])
    p["title"] = title
    show(title, p, table.segs)
    table.out.append(p)


table.out = []
table.segs = True


def diff(a, b):
    A, B = json.loads(Path(a).read_text()), json.loads(Path(b).read_text())
    for pa, pb in zip(A, B):
        for (name, wa), (_, wb) in zip(kinds(pa), kinds(pb)):
            if not wa or not wb:
                continue
            ra, rb = rnd(pa, wa), rnd(pb, wb)
            print("---- %s, %s (%d, %d frames): THE ROUND median %d -> %d, mean %d -> %d, 95th %d -> %d"
                  % (pa["title"], name, len(wa), len(wb), q(ra, 0.5), q(rb, 0.5), sum(ra) / len(ra), sum(rb) / len(rb),
                     q(ra, 0.95), q(rb, 0.95)))
            for k in sorted(set(pa["grp"]) | set(pb["grp"]), key=lambda k: (k[0] in "(?", k in IDLE, k)):
                va = [pa["grp"].get(k, [0] * pa["frames"])[i] for i in wa]
                vb = [pb["grp"].get(k, [0] * pb["frames"])[i] for i in wb]
                print("    %-44s median %7d -> %7d   mean %8.0f -> %8.0f  (%+.0f)"
                      % (k, q(va, 0.5), q(vb, 0.5), sum(va) / len(va), sum(vb) / len(vb),
                         sum(vb) / len(vb) - sum(va) / len(va)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--table", default="eh", choices=("eh", "k640"))
    ap.add_argument("--json")
    ap.add_argument("--diff", nargs=2)
    ap.add_argument("--inside", action="store_true", help="the module's display writers' labels as marks too")
    ap.add_argument("--groups", action="store_true", help="the groups alone, no block-by-block table")
    a = ap.parse_args()
    if a.diff:
        return diff(*a.diff)
    global INSIDE
    INSIDE = a.inside
    table.segs = not a.groups
    ffe1.mark_names, ffe1.frame_parts, ffe1.table = mark_names, frame_parts, table
    for c in a.cards:
        if a.table == "k640":
            import ffk2
            ffk2.build()
            ffk2.frames(c)
        else:
            ffe2.build()
            ffe2.frames(c)
    if a.json:
        Path(a.json).write_text(json.dumps(table.out))


if __name__ == "__main__":
    main()
