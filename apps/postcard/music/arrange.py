#!/usr/bin/env python3
"""arrange - the Christmas demos' songs as they are written, and what turns them into the .bmu files.

    python3 apps/postcard/music/arrange.py [ID ...]      writes ID.bmu (all of them without one)
    python3 apps/postcard/music/arrange.py --check       are the .bmu files the ones this writes?

A song here is its TUNE, its CHORDS and what to do with them, a passage at a time (songs.py). The .bmu
has neither chords nor transposition, and says every passing note of every bar; this works them out:

  * everything is put on one time line of rows (the .bmu's row) and cut into patterns at the end; a
    pattern is one, two or four bars, whichever packs smallest, and equal passages share a phrase;
  * a chord is VOICED: of all the ways to lay it under the tune, the one that moves the voices
    least, crosses nothing, and puts no minor ninth against anything it sounds with;
  * a struck lead's key goes up after RING sub-ticks (bank.bmb says why), and a held lead's
    long note is written on the instrument whose name says what chord it stands on.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import ffmusic as M                                                     # noqa: E402
import fsmusic as F                                                     # noqa: E402

PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "M7": (0, 4, 7, 11),
        "o": (0, 3, 6), "o7": (0, 3, 6, 9), "sus": (0, 5, 7), "7sus": (0, 5, 7, 10), "+": (0, 4, 8),
        "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "h7": (0, 3, 6, 10), "5": (0, 7)}
STRUCK = {"mbox": 17, "celes": 20, "bell": 20, "lute": 17, "harp": 24, "pizz": 22}     # RING, sub-ticks
SHAPES = {"clar": {"58", "59", "49", "38", "37", "47"}, "horn": {"58", "49", "37"}}
LONG = 34                               # a held lead this long is its chord on the speaker


class Chord:
    def __init__(self, s, tr=0):
        m = re.match(r"^([A-G])([#b]?)(m7|m6|M7|7sus|sus|o7|o|h7|m|7|6|\+|5)?(?:/([A-G])([#b]?))?$", s)
        if not m:
            raise ValueError("chord " + s)
        acc = {"": 0, "#": 1, "b": -1}
        self.root = (PC[m.group(1).lower()] + acc[m.group(2)] + tr) % 12
        self.q = QUAL[m.group(3) or ""]
        self.pcs = [(self.root + i) % 12 for i in self.q]
        self.bass = (PC[m.group(4).lower()] + acc[m.group(5)] + tr) % 12 if m.group(4) else self.root
        self.key = (self.root, self.q, self.bass)


class Arr:
    def __init__(self, sid, title, groove, bar, rpq=2, scale="", sharp=True, note=""):
        self.sid, self.title, self.groove, self.bar, self.rpq = sid, title, groove, bar, rpq
        self.scale, self.sharp, self.note = scale, sharp, note
        self.t = {"lead": [], "bass": [], "chord": [], "drum": []}      # [row, rows, notes, inst, q or None, vol, slur, ring]
        self.h = {}                     # row -> Chord
        self.tr, self.sc = 0, None
        self.at = 0                     # the bar the next passage starts at
        self.used = {}
        self.tunes = []                 # what proof-reading compares: (first row, transposition, name)
        self.dissonant = False
        self.pats = (1, 2, 4)

    # ---- the source's notation: the .bmu's own, with lengths in fractions of a whole note
    def mml(self, body, inst, vol, tr, slur=False):
        unit, evs, row, octv, ln, amp = 4 * self.rpq, [], 0, 4, self.rpq, False
        rx = re.compile(r"\s*(?:(@\w+)|(o\d)|(>)|(<)|(l\d+\.*)|(v\d+)|(\|)|(&)|(\^\d+\.*)|(\[[^\]]*\]\d*\.*)|([a-gr][+#-]?\d*\.*))")

        def rows(x, d):
            if not x:
                return d
            m = re.match(r"(\d*)(\.*)", x)
            n = unit / int(m.group(1)) if m.group(1) else d
            t = n * (2 - 0.5 ** len(m.group(2)))
            if t != int(t):
                raise ValueError("%s: %s is no whole number of rows" % (self.sid, x))
            return int(t)
        p = 0
        while p < len(body):
            if not body[p:].strip():
                break
            m = rx.match(body, p)
            if not m:
                raise ValueError("%s: %r" % (self.sid, body[p:p + 20]))
            p = m.end()
            i, o, up, dn, l, v, bar, am, ext, ch, nt = m.groups()
            if i:
                inst = i[1:]
            elif o:
                octv = int(o[1])
            elif up:
                octv += 1
            elif dn:
                octv -= 1
            elif l:
                ln = rows(l[1:], ln)
            elif v:
                vol = int(v[1:])
            elif bar:
                self.bars_.append(row)
            elif am:
                amp = True
            elif ext:
                k = rows(ext[1:], ln)
                evs[-1][1] += k
                row += k
            else:
                if ch:
                    inner, x = re.match(r"\[([^\]]*)\](.*)", ch).groups()
                    ns, o2 = [], octv
                    for tok in re.findall(r"[<>]|[a-g][+#-]?", inner):
                        if tok in "<>":
                            o2 += 1 if tok == ">" else -1
                        else:
                            ns.append(self.num(tok, o2) + tr)
                    ns.sort()
                else:
                    a, x = re.match(r"([a-gr][+#-]?)(.*)", nt).groups()
                    ns = [] if a[0] == "r" else [self.num(a, octv) + tr]
                k = rows(x, ln)
                if ns:
                    evs.append([row, k, ns, inst, None, vol, amp or slur, None])
                amp = False
                row += k
        return evs, row

    @staticmethod
    def num(tok, o):
        return 12 * (o + 1) + PC[tok[0]] + {"": 0, "+": 1, "#": 1, "-": -1}[tok[1:]]

    def put(self, track, evs, r0, r1):
        """evs over [r0, r1) of a track: what was there is cut"""
        keep = []
        for e in self.t[track]:
            if r0 <= e[0] < r1:
                continue
            if e[0] < r0 < e[0] + e[1]:
                e = e[:]
                e[1] = r0 - e[0]
            keep.append(e)
        self.t[track] = sorted(keep + evs, key=lambda e: e[0])

    def line(self, track, b, body, inst=None, vol=12, pick=0, tr=0, q=None, ring=None, slur=False, tune=None):
        """a written line from bar b, its first `pick` rows ahead of the bar line"""
        self.bars_ = []
        evs, n = self.mml(body, inst, vol, self.tr + tr, slur)
        for x in self.bars_:
            if (x - pick) % self.bar:
                raise ValueError("%s bar %d: a bar line at row %d of %s" % (self.sid, b, x - pick, body[:60]))
        r0 = b * self.bar - pick
        for e in evs:
            e[0] += r0
            e[4], e[7] = q, ring
        self.put(track, evs, r0, r0 + n)
        if tune:
            self.tunes.append((r0, r0 + n, self.tr + tr, tune))
        return evs

    def lead(self, b, body, inst, vol=14, **k):
        return self.line("lead", b, body, inst, vol, **k)

    def harm(self, b, body):
        """chords from bar b: `F . C7 | Bb`: a bar's symbols share it equally"""
        body = body.strip().strip("|")
        for i, bar in enumerate(body.split("|")):
            w = bar.split()
            step = self.bar / len(w)
            if step != int(step):
                raise ValueError("%s: chords %s" % (self.sid, bar))
            for r in range((b + i) * self.bar, (b + i + 1) * self.bar):
                self.h.pop(r, None)
            for k, s in enumerate(w):
                r = (b + i) * self.bar + k * int(step)
                if s != ".":
                    self.h[r] = Chord(s, self.tr)
        return i + 1

    def turn(self, b, s, tr):
        """the last beat of bar b is chord s of the key to come, `tr`"""
        self.h[(b + 1) * self.bar - self.rpq] = Chord(s, tr)

    def chord(self, r):
        while r not in self.h:
            r -= 1
            if r < 0:
                raise ValueError("%s: no chord" % self.sid)
        return self.h[r]

    # ---- the bass: a pattern of degrees, each `step` rows
    def bass(self, b0, b1, pat, step, inst="tuba", vol=12, lo=33, q=None, ring=None, each=False):
        pat, evs, last = pat.split(), [], None
        n = (b1 - b0) * self.bar // step
        prev = None
        for i in range(n):
            r = b0 * self.bar + i * step
            c = self.chord(r)
            tok = pat[i % len(pat)]
            root = lo + (c.bass - lo) % 12
            if tok == "-":
                last = None
                continue
            if tok == "." and prev is c and last:
                last[1] += step
                continue
            if tok == "." and not last:
                continue
            if tok == ".":
                tok = "1"
            prev = c
            if tok == "w":              # a step into the next root
                k = r + step
                nx = self.chord(k) if k < b1 * self.bar or k in self.h else c
                goal = lo + (nx.bass - lo) % 12
                cur = last[2][0] if last else root
                opts = [goal - 2, goal + 2] if nx is not c else [lo + (c.pcs[2] - lo) % 12]
                opts = [o for o in opts if o % 12 in (self.sc or range(12)) and o >= lo - 2] or [goal + (1 if cur > goal else -1)]
                nt = min(opts, key=lambda o: abs(o - cur) + (9 if o == cur else 0))
            else:
                up = tok.count("^") * 12 - tok.count("_") * 12
                d = tok.strip("^_")
                if d == "1":
                    nt = root
                elif d == "8":
                    nt = root + 12
                elif d == "5":              # the fifth: below the root if there is room
                    f = c.pcs[2] if c.bass != c.pcs[2] else c.root
                    nt = root - (root - f) % 12
                    if nt < lo - 5:
                        nt += 12
                elif d in ("a", "b", "c", "d", "e", "f"):   # the chord upward from the root, a being the next tone
                    up_ = [x for x in range(root + 1, root + 40) if x % 12 in c.pcs]
                    nt = up_["abcdef".index(d)]
                elif d == "3":
                    nt = root + (c.pcs[1] - root) % 12
                else:
                    raise ValueError("bass " + tok)
                nt += up
            last = [r, step, [nt], inst, q, vol, False, ring]
            evs.append(last)
        self.put("bass", evs, b0 * self.bar, b1 * self.bar)

    # ---- the chords
    def around(self, r0, r1, but="chord"):
        """[(note, first tick, last tick)] of the other voices sounding in rows r0..r1"""
        out = []
        for k in ("lead", "bass"):
            for e in self.t[k]:
                if e[0] < r1 and e[0] + e[1] > r0:
                    out += [(n, max(e[0], r0), min(e[0] + e[1], r1), k) for n in e[2]]
        return out

    def voice(self, c, r0, r1, n, lo, hi, prev, gap=1, hug=0):
        """n notes of chord c for rows r0..r1"""
        import itertools
        tone = sum(self.groove) / len(self.groove)
        near = self.around(r0, r1)
        tops = [x[0] for x in near if x[3] == "lead"]
        lid = min([hi] + [t - gap for t in tops])
        if lid < lo + 7:
            lo = max(48, lid - 14)
        cand = [x for x in range(lo, lid + 1) if x % 12 in c.pcs]
        fresh = self.used.setdefault((c.key, n, hi), {})
        best = None
        for k in range(n, 0, -1):
            for v in itertools.combinations(cand, k):
                pcs = {x % 12 for x in v}
                s = 0.0
                if len(pcs) < k:
                    s += 14
                if k > 1 and c.pcs[1] not in pcs and not any(t[0] % 12 == c.pcs[1] and t[2] - t[1] >= (r1 - r0) * 0.6 for t in near):
                    s += 12
                if len(c.q) == 4 and c.pcs[3] not in pcs and not any(t[0] % 12 == c.pcs[3] for t in near):
                    s += 5
                for a, b in zip(v, v[1:]):
                    s += 7 if b - a < 3 else 0
                    s += 3 if b - a > 9 else 0
                for x in v:
                    for t, a, b, w in near:
                        if (b - a) * tone >= 8 and (max(x, t) - min(x, t)) % 12 == 1:
                            s += 60
                        if w == "lead" and x == t:
                            s += 2
                        if (b - a) * tone >= 20 and 0 < abs(t - x) <= 2:
                            s += 5
                s += 20 * (n - k)
                if prev:
                    if len(prev) == len(v):
                        s += 0.8 * sum(abs(a - b) for a, b in zip(v, prev))
                    else:
                        s += 0.8 * abs(v[-1] - prev[-1]) + 2
                else:
                    s += 0.4 * abs(v[-1] - (lid - 3))
                if hug and tops:
                    s += hug * abs(min(tops) - 4 - v[-1])
                elif v in fresh:
                    s -= 4
                if best is None or s < best[0]:
                    best = (s, v)
        if best is None:
            return None
        fresh[best[1]] = 1
        return list(best[1])

    def comp(self, b0, b1, pat, step, inst="harp", vol=9, n=3, lo=52, hi=72, q=None, ring=None, slur=False, gap=1):
        """`X` the chord, `x` softer, `a b c d` its voices from the lowest (d: a an octave up), `.` held,
           `-` silent; a voicing stands until the chord changes, and is worked out for as long as it stands"""
        pat, evs, last, v, cc, vend = pat.split(), [], None, None, None, 0
        r, end = b0 * self.bar, b1 * self.bar
        i = 0
        while r < end:
            c = self.chord(r)
            tok = pat[i % len(pat)]
            new = c is not cc
            if new:
                e = r + 1
                while e < end and e not in self.h:
                    e += 1
                v = self.voice(c, r, e, n, lo, hi, v, gap) or v
                cc = c
            if tok == "-":
                last = None
            elif tok == "." and (not new or last is None):
                if last:
                    last[1] += step
            else:
                w = "X" if tok == "." else tok[0]
                vv = max(1, vol - 2) if w == "x" else vol
                if tok[1:].isdigit():
                    vv = int(tok[1:])
                if w in "Xx":
                    ns = list(v)
                elif w == "T":
                    ns = v[-2:]
                else:
                    k = "abcdef".index(w)
                    ns = [v[k % len(v)] + 12 * (k // len(v))]
                last = [r, step, ns, inst, q, vv, slur and last is not None, ring]
                evs.append(last)
            if slur and tok != "-":     # a chord that changes inside the step
                for k in range(r + 1, min(r + step, end)):
                    if k in self.h and self.h[k] is not cc:
                        cc = self.h[k]
                        v = self.voice(cc, k, r + step, n, lo, hi, v, gap) or v
                        last[1] = k - last[0]
                        last = [k, r + step - k, list(v), inst, q, last[5], True, ring]
                        evs.append(last)
            r += step
            i += 1
        self.put("chord", evs, b0 * self.bar, end)

    def parts(self, b0, b1, inst="organ", vol=9, n=3, lo=50, hi=76, step=None):
        """the lower parts of a hymn: a voicing to each beat that keeps close under the tune, and a voice that
           does not move is held"""
        step = step or self.rpq
        evs, v, r = [], None, b0 * self.bar
        cuts = sorted({k for k in range(r, b1 * self.bar, step)} | {k for k in self.h if r <= k < b1 * self.bar})
        for k, e in zip(cuts, cuts[1:] + [b1 * self.bar]):
            c = self.chord(k)
            x = self.voice(c, k, e, n, lo, hi, v, 1, 0.9) or v
            if x == v and evs:
                evs[-1][1] += e - k
            else:
                evs.append([k, e - k, list(x), inst, None, vol, bool(evs) and x != v, None])
            v = x
        self.put("chord", evs, r, b1 * self.bar)

    def under(self, b0, b1, inst, vol=9, n=1, near=3, q=None, ring=None, pick=0, top=0):
        """a second (and third) part note for note under the tune: the nearest chord note a third or more below,
           and where the tune has a passing note the part passes too. `top`: and the tune itself that much higher"""
        evs = []
        r0, r1 = b0 * self.bar - pick, b1 * self.bar - pick
        for e in [x for x in self.t["lead"] if r0 <= x[0] < r1]:
            c, t = self.chord(e[0]), e[2][0]
            ns = []
            roof = [t + top] if top else []
            lid = t - near
            pcs = c.pcs if t % 12 in c.pcs else (self.sc or c.pcs)
            for k in range(n):
                opts = [x for x in range(lid, lid - 9, -1) if x % 12 in pcs and (t - x) % 12 not in (1, 11)]
                bs = [x[0] for x in self.around(e[0], e[0] + 1) if x[3] == "bass"]
                opts = [x for x in opts if all((x - y) % 12 != 1 for y in bs)] or opts
                if not opts:
                    break
                ns.insert(0, opts[0])
                lid, pcs = opts[0] - 3, c.pcs
            if ns:
                evs.append([e[0], e[1], ns + roof, inst, q, vol, False, ring])
        self.put("chord", evs, r0, r1)

    def double(self, b0, b1, inst, vol=9, up=12, pick=0, ring=None, q=None):
        """the tune again on another instrument, `up` semitones away"""
        r0, r1 = b0 * self.bar - pick, b1 * self.bar - pick
        self.put("chord", [[e[0], e[1], [e[2][0] + up], inst, q, vol, False, ring]
                           for e in self.t["lead"] if r0 <= e[0] < r1], r0, r1)

    def drums(self, b0, b1, pat, step):
        """letters of the bank's drums and a volume each: `j9 j6 . j8`"""
        pat, evs = pat.split(), []
        for i in range((b1 - b0) * self.bar // step):
            t = pat[i % len(pat)]
            if t not in ".-":
                evs.append([b0 * self.bar + i * step, step, t[0], None, 0, int(t[1:]), False, None])
        self.put("drum", evs, b0 * self.bar, b1 * self.bar)

    def drumline(self, b, body, step):
        self.drums(b, b + (len(body.split()) * step + self.bar - 1) // self.bar, body, step)

    def key(self, tr, scale=None):
        self.tr = tr
        if scale is not None:
            self.sc = {(x + tr) % 12 for x in scale}

    def handover(self):
        """The chords' three voices changing instrument on a downbeat are 33 registers at 8 a refresh: the chord would be
           struck a tenth of a second late. So the new instrument says the old chord very softly on the last beat before it"""
        ev = self.t["chord"]
        for a, b in list(zip([None] + ev, ev)):
            if (a and a[3] == b[3]) or b[0] < self.rpq:
                continue
            r = b[0] - self.rpq
            c = self.chord(r)
            v = self.voice(c, r, b[0], max(1, len(b[2])), 50, max(60, max(b[2])), b[2] if len(b[2]) == 3 else None)
            if not v:
                continue
            keep = [e for e in ev if e[0] < r or e[0] >= b[0]]
            for e in keep:
                if e[0] < r < e[0] + e[1]:
                    e[1] = r - e[0]
            keep.append([r, self.rpq, v, b[3], None, 3, False, None])
            ev = sorted(keep, key=lambda e: e[0])
        self.t["chord"] = ev

    # ---- the .bmu
    def nname(self, n):
        k = n % 12
        return (["c", "c+", "d", "d+", "e", "f", "f+", "g", "g+", "a", "a+", "b"] if self.sharp else
                ["c", "d-", "d", "e-", "e", "f", "g-", "g", "a-", "a", "b-", "b"])[k], n // 12 - 1

    def tk(self, r, n):
        """sub-ticks in n rows from row r"""
        g = self.groove
        return sum(g[(r + i) % len(g)] for i in range(n))

    def speaker_shape(self, inst, e):
        if inst not in SHAPES or self.tk(e[0], e[1]) < LONG:
            return inst
        c, t = self.chord(e[0]), e[2][0]
        pcs = c.pcs[:3]
        if t % 12 not in pcs:
            return inst
        d = [x for x in range(1, 13) if (t - x) % 12 in pcs][:2]
        s = "%d%d" % tuple(d)
        return inst + s if s in SHAPES[inst] else inst

    def phrase(self, track, r0, r1, voice):
        """the text of one track's rows r0..r1, or None for silence"""
        w, at, st = [], r0, {"i": voice, "q": None, "v": None, "o": None}

        def say(k, v):
            if st[k] != v:
                w.append(("@%s" if k == "i" else k + "%s") % v)
                st[k] = v
        evs = [e for e in self.t[track] if r0 <= e[0] < r1]
        if track in ("bass", "chord"):  # a held note goes on over the line, struck again there
            evs = [[r0, e[0] + e[1] - r0] + e[2:6] + [False, e[7]] for e in self.t[track] if e[0] < r0 < e[0] + e[1]] + evs
        if not evs:
            return None
        for j, e in enumerate(evs):
            if e[0] > at:
                w.append("r:%d" % (e[0] - at))
            n = min(e[1], r1 - e[0])
            if n < e[1] and track == "lead":
                raise ValueError("%s: the tune's note at row %d crosses a pattern's end" % (self.sid, e[0]))
            t = self.tk(e[0], n)
            if track == "drum":
                q = max(0, t - 9) if e[2] in "jJbsS" else 0
                say("q", q)
                say("v", e[5])
                w.append("%s:%d" % (e[2], n))
            else:
                inst = e[3]
                nxt = evs[j + 1] if j + 1 < len(evs) else None
                tied = nxt is not None and nxt[6] and nxt[0] == e[0] + n
                ring = e[7] if e[7] is not None else STRUCK.get(inst)
                if inst in STRUCK and e[7] != 0:
                    gate = min(t - 1, ring)
                else:
                    gate = t - (2 if e[4] is None else e[4])
                    if ring:
                        gate = min(gate, ring)
                gate = max(1, min(255, gate))
                if track == "lead":
                    inst = self.speaker_shape(inst, e)
                say("i", inst)
                if not tied:
                    say("q", t - gate)
                say("v", e[5])
                amp = "&" if e[6] and j and evs[j - 1][0] + evs[j - 1][1] == e[0] and evs[j - 1][2] != e[2] else ""
                ns = [self.nname(x) for x in sorted(e[2])]
                say("o", ns[0][1])
                if len(ns) == 1:
                    w.append("%s%s:%d" % (amp, ns[0][0], n))
                else:
                    o, x = ns[0][1], ""
                    for a, b in ns:
                        x += ">" * (b - o) + a
                        o = b
                    w.append("%s[%s]:%d" % (amp, x, n))
            at = e[0] + n
        if at < r1:
            w.append("r:%d" % (r1 - at))
        return " ".join(w)

    def text(self, nbars, per):
        """the .bmu of nbars bars, `per` bars a pattern"""
        rows = per * self.bar
        out, order, names = [], [], {}
        voice = {}
        for k in ("lead", "bass", "chord"):
            cnt = {}
            for e in self.t[k]:
                cnt[e[3]] = cnt.get(e[3], 0) + 1
            if cnt:
                voice[k] = max(cnt, key=cnt.get)
        for p in range(-(-nbars // per)):
            row = []
            for k in ("lead", "bass", "chord", "drum"):
                x = self.phrase(k, p * rows, (p + 1) * rows, voice.get(k))
                if x is None:
                    row.append("-")
                    continue
                if (k, x) not in names:
                    names[k, x] = "%s%d" % (k[0].upper(), 1 + sum(1 for a, _ in names if a == k))
                    out.append("%-5s %s = %s |" % (k, names[k, x], x))
                row.append(names[k, x])
            order.append(row)
        order.append(["-"] * 4)
        head = ["; %s" % self.title, "; WRITTEN BY arrange.py from songs.py, which is where to change it."]
        head += ["; " + x.strip() for x in self.note.strip().split("\n") if x.strip()]
        head += ['song %s "%s"' % (self.sid, self.title), "groove " + " ".join(map(str, self.groove)), "unit %d" % (4 * self.rpq),
                 "rows %d" % rows, "measure %d" % self.bar, "spkbass"]
        if self.dissonant:
            head.append("dissonant")
        head += ["voice %s %s" % x for x in voice.items()]
        if self.t["drum"]:
            head.append("voice drum jing")
        tail = ["order " + " ".join("%-4s" % x for x in r).rstrip() for r in order]
        return "\n".join(head + out + tail + ["loop %d" % (len(order) - 1), ""])

    def best(self, bank):
        import tempfile
        nb = self.at
        self.handover()
        res = []
        for per in self.pats:
            if (-(-nb // per) * per - nb) > 1 or per * self.bar > 255 or per * self.bar % len(self.groove):
                continue
            try:
                t = self.text(nb, per)
                f = tempfile.NamedTemporaryFile("w", suffix=".bmu", delete=False)
                f.write(t)
                f.close()
                s = M.parse_song(f.name, bank)
                res.append((len(F.tight(M.build_song(s, bank))), per, t))
                self.sizes = [x[:2] for x in res]
                os.unlink(f.name)
            except (ValueError, M.ScoreError) as e:
                res.append((10 ** 6, per, str(e)))
        res.sort(key=lambda x: x[0])
        if not res or res[0][0] == 10 ** 6:
            raise SystemExit("%s: %s" % (self.sid, "; ".join("%s: %s" % x[1:] for x in res) or "no pattern length fits"))
        return res[0]


def main():
    import songs
    bank = M.parse_bank(os.path.join(HERE, "bank.bmb"))
    want = [a for a in sys.argv[1:] if a[0] != "-"] or F.SONGS
    chk, bad = "--check" in sys.argv, 0
    for sid in want:
        a = getattr(songs, sid)()
        n, per, t = a.best(bank)
        path = F.song_path(sid)
        if chk:
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != t:
                print("%s.bmu is not what arrange.py writes" % sid)
                bad = 1
            continue
        open(path, "w", encoding="utf-8").write(t)
        print("%-9s %5d bytes, %d bar(s) a pattern, %d bars  (%s)" % (sid, n, per, a.at, " ".join("%d:%d" % x[::-1] for x in a.sizes)))
    sys.exit(bad)


if __name__ == "__main__":
    main()
