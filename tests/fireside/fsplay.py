#!/usr/bin/env python3
"""FIRESIDE on MartyPC's XT with a VGA: is the glass what the host says it must be, does the camera
move at every refresh, how much of a refresh is used, and is the desktop back after Esc?

    python3 tests/fireside/fsplay.py [--build DIR] [--image IMG] [--docs DIR] [--scene N] [--secs S] [--every N] [--load S]

docs/FIRESIDE-SPEC.md 10. The show is stopped at the end of a refresh's work; the frame the card finished last is
compared PIXEL FOR PIXEL with the document (apps/fireside/art/out/<scene>.json) in the state the engine says: the
camera's line, the runs' frames, the flicker's level, the moods' mixture and the fade; a clip must
be in its old pose or its new one, whole. The script plays by itself all along.

`--break pose`, `line` or `colour` makes the host expect a wrong one, and the row must go red.
Suite row fireside-show (soak).
"""
import argparse
import struct
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "fireside"))
import fslib               # noqa: E402
import os88geom as G       # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

HZ = M.GUEST_HZ


class Judge:
    def __init__(self, show, host, broken=None):
        self.sh, self.h, self.broken = show, host, broken
        self.hist = []                          # the states of the refreshes before, and the DAC that went with them
        self.thin = self.slow = self.held = 0
        self.n = self.bad = self.torn = self.late = self.moved = self.steps = 0
        self.lines, self.worst = [], None
        self.poses = set()
        self.miss0 = None
        self.rest = 0
        self.all = False                        # (the next refresh finds a DAC nobody has followed)

    def stepped(self, name, *sts):
        i = next((i for i, c in enumerate(self.h.sc.clips) if c.name == name), None)
        return i is not None and len({q["g"][i] for q in sts}) > 1

    def frame(self, look=True):
        """One refresh on; the frame that is finished judged, if there is a history to judge it by."""
        sh, m = self.sh, self.sh.m
        for what in ("..@fi_t_prep", "..@fi_t_wait0"):          # (the colours' state, then the refresh's end)
            m.run()
            got = m.wait_stop(60)
            assert got == "breakpoint", got
            st = self.h.named(sh.state())
            if what == "..@fi_t_prep":
                self.h.step(st, self.all)
                self.all = False
        if self.miss0 is None:
            self.miss0 = st["miss"]
        if st["count"] < 2000 and self.hist:        # (a disk was read: the hook had the show, and the clock begins again)
            self.rest, self.all, self.miss0 = 60, True, self.miss0 + (st["miss"] - self.hist[-1][0]["miss"])
        look = look and not self.rest
        self.rest = max(0, self.rest - 1)
        H = self.hist
        if look and H and H[-1][0]["count"] > fslib.COUNTS:    # (the blank after the refresh that is judged came late: its colours met the picture)
            self.late += 1
        elif look and H and H[-1][0]["held"]:   # (POSTCARDS: that blank was met too late for its colours, which came with the next)
            self.held += 1
        elif look and st["count"] > fslib.COUNTS + 200:  # (the work ran into the blank, and the card may have turned the page)
            self.late += 1
        elif look and len(H) >= 3:
            (a, dac), (b, _) = H[-2], H[-1]
            cam = b["cam"] - (1 if b["cam"] else -1) * (self.broken == "line")
            now = list(b["g"])
            if self.broken == "pose" and now:
                now = [(k + 1) % c.n for k, c in zip(now, self.h.sc.clips)]
                a = dict(a, g=now)
            if self.broken == "colour":
                dac = dac.copy()
                dac[self.h.segs[-1]["start"]] ^= 1
            glass = sh.glass()
            wrong = self.h.wrong(glass, cam, a["g"], now, dac, b)
            if wrong and not self.broken and not self.h.wrong(glass, st["cam"], b["g"], st["g"], H[-1][1], st):
                self.late += 1                  # (a tick's handler came between the last look at the clock and the
                wrong = None                    # stop, and the card turned the page: it is this refresh's picture)
            else:
                self.n += 1
            if wrong and not self.broken:       # (a step that is longer than the beam gives is written over two refreshes)
                left = [q for q in wrong if not self.h.long(q[0], (a["g"], b["g"]), (b["g"], st["g"]), st)]
                self.torn += not left
                wrong = left
            if wrong and not self.broken and sum(q[1] for q in wrong) <= 16 and all(self.stepped(q[0], a, b, st) for q in wrong):
                self.thin += 1                  # (a run or two at the edge of a step that the beam met there, for one refresh)
                wrong = None
            if wrong and not self.broken and not sh.made() and all(self.stepped(q[0], a, b, st) for q in wrong):
                self.slow += 1                  # (while the scene is still made a step may end a leg of the loader's too late: its last
                wrong = None                    # lines are the old pose's for one refresh)
            if wrong:
                self.bad += 1
                n = sum(k[1] for k in wrong)
                print("      the lines %s" % [(q["cam"], q["next"], q["count"], q["miss"]) for q in (H[-2][0], b, st)])
                for i, c in enumerate(self.h.sc.clips):
                    if c.name in [q[0] for q in wrong]:
                        g = [q["g"][i] for q, _ in H] + [st["g"][i]]
                        gl = fslib.to6(glass)
                        rows = ["-" if x is None else x for x in self.h.rows(gl, c, i, b["cam"], g[-2], g[-1], dac)]
                        print("      by the line, o old n new x neither: " + "".join(rows))
                        print("      %s: poses %s, to be %s; lines of the view %s; steps %s" % (c.name, g, st["t"][i], [c.y - q["cam"] for q, _ in H],
                              [(p, c.window(*p)) for p in zip(g, g[1:]) if p in c.steps]))
                print("    wrong at refresh %d, line %d: %s; fade %d mix %d owed %d; the work ended at %d of %d counts" % (b["refs"], cam, wrong, b["fade"], b["mix"], b["owed"], st["count"], fslib.COUNTS))
                if self.worst is None or n > self.worst[0]:
                    self.worst = n, wrong, b
                    sh.shot(OUT / "wrong.png")
        if H:
            self.steps += sum(x != y for x, y in zip(H[-1][0]["g"], st["g"]))
        self.poses |= {(i, k) for i, k in enumerate(st["g"])}
        self.hist = H[-3:] + [(st, self.h.dac.copy())]
        self.lines.append((st["cam"], st["cact"], st["miss"]))
        return st


OUT = Path("/tmp")


def spans(hits, a, b):
    out, t = [], None
    for n, c in hits:
        if n == a:
            t = c
        elif n == b and t is not None:
            out.append((t, c))
            t = None
    return out


def load(sh, secs):
    """The share of each refresh that is spent waiting, off logged breakpoints: the guest carries no instrument.
    -> clocks at work a refresh, one each."""
    m = sh.m
    marks = {sh.at("..@fi_t_wait0"): "w0", sh.at("..@fi_t_wait1"): "w1", sh.at("..@fi_t_snd0"): "s0", sh.at("..@fi_t_snd1"): "s1", sh.at("..@fi_t_cel0"): "c0", sh.at("..@fi_t_cel1"): "c1",
             sh.at("..@fi_t_idle0"): "i0", sh.at("..@fi_t_idle1"): "i1", sh.at("..@fi_t_idle2"): "i1"}
    miss = sh.word("fi_miss")
    t0 = m.status()["cycles"]
    with M.bp_trace(m, *marks, log=list(marks), cap=400000) as tr:
        while m.status()["cycles"] - t0 < secs * HZ:
            m.advance(frames=30)
    m.pause()
    hits = [(marks[h["addr"]], h["cycles"]) for h in tr.hits]
    waits = spans(hits, "w0", "w1")
    idle = spans(hits, "i0", "i1")
    snd, cel = spans(hits, "s0", "s1"), spans(hits, "c0", "c1")
    ev = np.zeros(int(hits[-1][1] - hits[0][1]) // 16 + 2, np.int8)       # a sixteenth of the clocks: 1 idle
    z = hits[0][1]
    for q, v in ((idle, 1), (snd, 0), (cel, 0)):                            # (the piece that ended a rest is work)
        for c, d in q:
            ev[(c - z) // 16:(d - z) // 16] = v
    work = []
    for (_, c), (a, b) in zip(waits, waits[1:]):
        n = max(1, round((b - c) / fslib.REF))
        work += [((a - c) - 16 * int(ev[(c - z) // 16:(a - z) // 16].sum())) / n] * n
    return dict(work=np.array(work), snd=np.array([b - a for a, b in snd]), cel=np.array([b - a for a, b in cel]), miss=(sh.word("fi_miss") - miss) & 0xFFFF)


def say_load(q, what):
    w = q["work"] / fslib.REF * 100
    print("  load, %s: %d refreshes, mean %.0f%%, 95th %.0f%%, worst %.0f%%; %d missed; the sound %.1fk clocks a call (worst %.1fk), a cel %.1fk (worst %.1fk)"
          % (what, len(w), w.mean(), np.percentile(w, 95), w.max(), q["miss"], q["snd"].mean() / 1000 if len(q["snd"]) else 0, q["snd"].max() / 1000 if len(q["snd"]) else 0,
             q["cel"].mean() / 1000 if len(q["cel"]) else 0, q["cel"].max() / 1000 if len(q["cel"]) else 0))
    return w


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--image")
    ap.add_argument("--docs", default=str(ROOT / "apps/fireside/art/out"))
    ap.add_argument("--scene", type=int, default=0, help="the disk's scene to be judged (its key pressed)")
    ap.add_argument("--secs", type=float, default=12, help="guest seconds of it that are judged")
    ap.add_argument("--skip", type=float, default=0, help="guest seconds of it that go by first, before --act's too")
    ap.add_argument("--load", type=float, default=0, help="guest seconds of load measured first")
    ap.add_argument("--machine", default=fslib.MACHINE, help="os8088_xt_vga_sb has an AdLib")
    ap.add_argument("--act", metavar="CLIP:SEQUENCE", help="the show is hurried on (its waits and songs cut short) to where the script plays that; what is judged begins there")
    ap.add_argument("--line", type=int, help="with --act: judged from when the camera is at this line")
    ap.add_argument("--times", action="store_true", help="the launch, a line an event")
    ap.add_argument("--out", default="/tmp")
    ap.add_argument("--break", dest="broken", choices=["pose", "line", "colour"])
    a = ap.parse_args()
    OUT = Path(a.out)
    build = Path(a.build)
    ok = True

    def hold(yes, say):
        nonlocal ok
        ok &= bool(yes)
        print("  %-3s %s" % ("yes" if yes else "NO", say))
    t = time.time()
    with os88ui.boot(str(ROOT / "build/os8088-360.img"), apps=a.image or str(build / "fire360.img"), machine=a.machine, saver=True) as ui:
        sh = fslib.Show(ui, build)
        m = sh.m
        sh.open()
        had, free0 = claims(m)
        mine0 = [c for c in had if c[2] == sh.seg]
        marks = {sh.at(k): k for k in ("..@fi_t_begin", "..@fi_t_read0", "..@fi_t_read1", "..@fi_t_unz0", "..@fi_t_unz1", "..@fi_t_shown", "..@fi_t_music", "..@fi_t_go", "..@fi_t_ready", "..@fi_t_over")}
        with M.bp_trace(m, *marks, log=list(marks), cap=100000) as tr:
            while not any(marks[h["addr"]] in ("..@fi_t_ready", "..@fi_t_over") for h in tr.hits):
                m.advance(frames=30)
        m.pause()
        hits = [(marks[h["addr"]][8:], h["cycles"]) for h in tr.hits]
        T = {n: c for n, c in reversed(hits)}
        assert "ready" in T, "the show did not begin: error %d" % sh.byte("fi_err")
        rd, uz = (sum(y - x for x, y in spans(hits, n + "0", n + "1")) / HZ for n in ("read", "unz"))
        print("  from the double click: the bracket %.1f s, the picture %.1f, the music %.1f, the show moves %.1f, all is made %.1f; %.1f s of it reading, %.1f unpacking"
              % (*((T[k] - sh.t0) / HZ for k in ("begin", "shown", "music", "go", "ready")), rd, uz))
        if a.times:
            for (p, c), (q, d) in zip(hits, hits[1:]):
                print("      %-6s %6.2f s, %.2f to %s" % (p, (c - sh.t0) / HZ, (d - c) / HZ, q))
        print("  the sound: %s" % {2: "an AdLib", 1: "the speaker"}.get(sh.byte("fs_arm"), "none (%d)" % sh.byte("fs_arm")))
        n = sh.byte("fi_nfile")
        names = [bytes(m.read(sh.at("fi_files") + 26 * i, 13)).split(b"\0")[0].decode() for i in range(n)]
        mine = {c[0]: c[1] for c in claims(m)[0] if c[2] == sh.seg}
        segs = [struct.unpack("<H", m.read(sh.at("fi_files") + 26 * i + 18, 2))[0] for i in range(n)]
        print("  scenes: " + ", ".join("%s %s" % (k, "%d KB" % (mine[v] / 64) if v else "(not in memory)") for k, v in zip(names, segs)))
        print("  claims, KB: the scene %d, the buffer %d, the songs %d, %d in all with the package's region; free of the heap %d, before %d"
              % (*(mine.get(sh.word(k), 0) / 64 for k in ("fi_sc", "fi_work", "fi_sndc")), sum(mine.values()) / 64, claims(m)[1] / 64, free0 / 64))
        host = fslib.Host(Path(a.docs) / (names[a.scene].split(".")[0].lower() + ".json"))
        if a.scene:
            m.run()
            m.key("Digit%d" % (a.scene + 1))
            for _ in range(600):
                m.advance(frames=10)
                if sh.byte("fi_scene") == a.scene and sh.byte("fi_play") and sh.byte("fi_fade") == 16:
                    break
        m.run()
        if a.skip:
            c = m.status()["cycles"]
            while m.status()["cycles"] - c < a.skip * HZ:
                m.advance(frames=30)
        for _ in range(4000):                   # (made in the background: another load than the show's)
            if sh.byte("fi_made") or not (a.load or a.act):
                break
            m.advance(frames=30)
        if a.act:
            fslib.hurry(sh, host, *a.act.split(":"))
        if a.line is not None:                  # (hurried on, an act begins with the camera still on its way there)
            for _ in range(2000):
                if sh.word("fi_cam") == a.line:
                    break
                m.advance(frames=1)
            hold(sh.word("fi_cam") == a.line, "the camera came to line %d" % a.line)
        if a.load:
            q = load(sh, a.load)
            w = say_load(q, "%.0f s of the show" % a.load)
            hold(w.mean() < 55, "the mean load is under 55%")
        # --- the glass
        j = Judge(sh, host, a.broken)
        sh.stop("..@fi_t_wait0")
        m.bp_exec(sh.at("..@fi_t_prep"), sh.at("..@fi_t_wait0"))
        warm = 0
        c0 = None
        while True:
            st = j.frame(look=False if warm < 40 else True)     # (forty refreshes of it to know the DAC by)
            warm += 1
            if warm == 40:
                c0 = m.status()["cycles"]
            if warm > 40 and (m.status()["cycles"] - c0) / HZ > a.secs:
                break
        m.bp_exec()
        hold(not j.bad, "%d frames are the host's picture, pixel for pixel; %d are not%s" % (j.n - j.bad, j.bad, "" if not j.worst else " (the worst %s)" % (j.worst[1],)))
        cams = [c for c, _, _ in j.lines]
        run = [(x, y) for x, y in zip(j.lines, j.lines[1:]) if x[1] and y[1]]
        print("  seen: lines %d to %d, %d steps of clips, %d poses, moods %s" % (min(cams), max(cams), j.steps, len(j.poses), sorted({st["ma"] for st, _ in j.hist})))
        print("  frames with a long step under way, which is written over two refreshes: %d" % j.torn)
        hold(j.thin * 200 <= j.n, "frames with a run of a step's edge caught by the beam, 16 pixels at the most: %d" % j.thin)
        hold(j.slow * 100 <= j.n, "frames where a step ended too late for the beam, while the scene was still made: %d" % j.slow)
        print("  stops that came after the next blank had begun, not judged by the last picture: %d" % j.late)
        print("  steps that waited for the beam in vain: %d" % st["torn"])
        miss = (j.lines[-1][2] - j.miss0) & 0xFFFF
        hold(not miss, "no refresh was missed (%d)" % miss)
        if run:
            d = [abs(y[0] - x[0]) for x, y in run]
            jerk = max(abs(p - q) for p, q in zip(d, d[1:])) if len(d) > 1 else 0
            hold(jerk <= 1, "the camera moved in %d of %d refreshes of its way, %d lines at the most, and no refresh's move is over a line more or less than the last" % (sum(x > 0 for x in d), len(d), max(d)))
        # --- away
        m.run()
        m.key("Escape")
        for _ in range(200):
            m.advance(frames=10)
            if sh.byte("fi_quit") and not sh.word("fi_sc") and not sh.word("fi_work"):
                break
        m.run()
        ui.settle()
        got, free1 = claims(m)
        mine = [c for c in got if c[2] == sh.seg]
        hold(mine == mine0, "after Esc the package holds the claims it held before the show (%d), and the heap has %d KB free, %d before" % (len(mine), free1 / 64, free0 / 64))
        hold(any(w.i == sh.wini for w in ui.windows()), "the window is there again")
        sh.shot(OUT / "desk.png")
    print("  %.0f s on the host" % (time.time() - t))
    print("ok" if ok else "FAIL")
    return not ok


def claims(m):
    """(the kernel's claims: (segment, paragraphs, owner); the paragraphs that are free)."""
    raw = m.read(m.sym("mem_tab"), 32 * G.MC_SIZE)
    out = [struct.unpack_from("<HHH", raw, G.MC_SIZE * i) for i in range(32)]
    out = [c for c in out if c[0]]
    lo, hi = (struct.unpack("<H", m.read(m.sym(n), 2))[0] for n in ("mem_base", "mem_top"))
    return out, hi - lo - sum(c[1] for c in out)


if __name__ == "__main__":
    sys.exit(main())
