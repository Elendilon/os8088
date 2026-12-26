"""What judges a show's frames (docs/POSTCARD-SPEC.md 10): `Judge`, each frame the card finished against the document, PIXEL FOR PIXEL; the load of a
refresh; the kernel's claims. pcplay.py and FIRESIDE's checks use it over pclib.py. The show is stopped at the end of a refresh's work; the frame the card finished last is
compared with the document in the state the engine says: the camera's line, the runs' frames, the flicker's level, the moods' mixture and the fade; a clip must
be in its old pose or its new one, whole."""
import struct
from pathlib import Path

import numpy as np

import pclib
import os88geom as G
import os88marty as M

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
        if look and H and H[-1][0]["count"] > pclib.COUNTS:    # (the blank after the refresh that is judged came late: its colours met the picture)
            self.late += 1
        elif look and H and H[-1][0]["held"]:   # (POSTCARDS: that blank was met too late for its colours, which came with the next)
            self.held += 1
        elif look and st["count"] > pclib.COUNTS + 200:  # (the work ran into the blank, and the card may have turned the page)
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
            if wrong and not self.broken and (pclib.VIEW == 240 or not sh.made()) and all(self.stepped(q[0], a, b, st) for q in wrong):
                self.slow += 1                  # (while the scene is still made a step may end a leg of the loader's too late: its last
                wrong = None                    # lines are the old pose's for one refresh. A card's large steps meet a tick's handler, too: pcplay.py counts them)
            if wrong:
                self.bad += 1
                n = sum(k[1] for k in wrong)
                print("      the lines %s" % [(q["cam"], q["next"], q["count"], q["miss"]) for q in (H[-2][0], b, st)])
                for i, c in enumerate(self.h.sc.clips):
                    if c.name in [q[0] for q in wrong]:
                        g = [q["g"][i] for q, _ in H] + [st["g"][i]]
                        gl = pclib.to6(glass)
                        rows = ["-" if x is None else x for x in self.h.rows(gl, c, i, b["cam"], g[-2], g[-1], dac)]
                        print("      by the line, o old n new x neither: " + "".join(rows))
                        print("      %s: poses %s, to be %s; lines of the view %s; steps %s" % (c.name, g, st["t"][i], [c.y - q["cam"] for q, _ in H],
                              [(p, c.window(*p)) for p in zip(g, g[1:]) if p in c.steps]))
                print("    wrong at refresh %d, line %d: %s; fade %d mix %d owed %d; the work ended at %d of %d counts" % (b["refs"], cam, wrong, b["fade"], b["mix"], b["owed"], st["count"], pclib.COUNTS))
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
        n = max(1, round((b - c) / pclib.REF))
        work += [((a - c) - 16 * int(ev[(c - z) // 16:(a - z) // 16].sum())) / n] * n
    return dict(work=np.array(work), snd=np.array([b - a for a, b in snd]), cel=np.array([b - a for a, b in cel]), miss=(sh.word("fi_miss") - miss) & 0xFFFF)


def say_load(q, what):
    w = q["work"] / pclib.REF * 100
    print("  load, %s: %d refreshes, mean %.0f%%, 95th %.0f%%, worst %.0f%%; %d missed; the sound %.1fk clocks a call (worst %.1fk), a cel %.1fk (worst %.1fk)"
          % (what, len(w), w.mean(), np.percentile(w, 95), w.max(), q["miss"], q["snd"].mean() / 1000 if len(q["snd"]) else 0, q["snd"].max() / 1000 if len(q["snd"]) else 0,
             q["cel"].mean() / 1000 if len(q["cel"]) else 0, q["cel"].max() / 1000 if len(q["cel"]) else 0))
    return w


def claims(m):
    """(the kernel's claims: (segment, paragraphs, owner); the paragraphs that are free)."""
    raw = m.read(m.sym("mem_tab"), 32 * G.MC_SIZE)
    out = [struct.unpack_from("<HHH", raw, G.MC_SIZE * i) for i in range(32)]
    out = [c for c in out if c[0]]
    lo, hi = (struct.unpack("<H", m.read(m.sym(n), 2))[0] for n in ("mem_base", "mem_top"))
    return out, hi - lo - sum(c[1] for c in out)
