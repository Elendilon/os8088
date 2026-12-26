#!/usr/bin/env python3
"""EIGHT WAYS' music: the songs and the stings, over tools/ffmusic.py (IMPORTED, never edited).

A SONG HAS TWO DRESSES that share every beat: `air`, the band, as its .bmu has it, and `sea`, the same bars as they are heard
under water. The sea dress is not written: under() makes it from the air's, so it cannot be another tune. A pattern of
the packed song is HALF a bar, so the change falls within half a bar of the ball going under (order tables a fitting, flag
bit 2: what ESCAPEMENT's songs use and apps/flipper/ffsnd.inc plays).

`sea N` in a song (not packed): the tune is kept at every 1/N of a bar: 4 a note a beat, 2 a note a half bar at the least.

    python3 omusic.py check [-v] [SONG]     # ffmusic's analysis of each song in each dress
    python3 omusic.py emit                  # songs.json: the bank and the packed songs, for the page
    python3 omusic.py wav DIR [SONG]        # rendered, both devices, both dresses (pyopl)
"""
import base64
import copy
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, *[".."] * 5, "tools"))
sys.dont_write_bytecode = True
import ffmusic as M  # noqa: E402

BANK = os.path.join(HERE, "bank.bmb")
SONGS = ["eightfeet", "thirdwave", "slacktide", "otherfeet", "sundayset"]
CHOSEN = ["eightfeet", "thirdwave", "sundayset"]                         # the owner's choice: the table, HANG EIGHT, the SUNDAY SET. The others stay as sources
STINGS = ["s_fin", "s_hang", "s_sun", "s_calm", "s_lost", "s_over"]    # once, over the tune; one dress
LEAD, BASS, CHORD, DRUM = range(4)


def load(name, bank):
    """-> a Song with .sea, the order of its other dress added to its phrases, and .orders"""
    sea = [4]

    def line_(x):
        m = re.match(r"^sea\s+(\d)", x)
        if m:
            sea[0] = int(m.group(1))
            return ""
        m = re.match(r"^(lead|bass|chord|drum)\s+(\S+)(\s*=.*)$", x)                 # a name is its own channel's: `D1` may be a bass bar and a drum bar
        if m:
            return "%s %s:%s%s" % (m.group(1), m.group(1)[0], m.group(2), m.group(3))
        m = re.match(r"^order\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", x)
        if m:
            return "order " + " ".join(n if n == "-" else k + ":" + n for k, n in zip("lbcd", m.groups()))
        return x
    f = tempfile.NamedTemporaryFile("w", suffix="-%s.bmu" % name, delete=False)
    f.write("\n".join(line_(x) for x in open(os.path.join(HERE, name + ".bmu"), encoding="utf-8").read().split("\n")))
    f.close()
    try:
        s = M.parse_song(f.name, bank)
    except M.ScoreError as e:
        raise M.ScoreError("%s: %s" % (name, e))
    finally:
        os.unlink(f.name)
    if name in STINGS:
        s.orders = [s.order]
        return s
    s.sea = sea[0]
    s.voice = {k: v for k, v in s.voice.items()}
    air, out = list(s.order), []
    for n, row in enumerate(air):
        new = []
        for kind, nm in enumerate(row):
            if kind == DRUM:
                k = "~d%d" % (n % 2)
                s.phrases.setdefault(k, (DRUM, bubbles(s, bank, n % 2)))
                new.append(k)
            elif nm == "-":
                new.append("-")
            else:
                ch = s.phrases[row[CHORD]][1] if row[CHORD] != "-" else []
                k = "~" + nm + ("/" + row[CHORD] if kind == LEAD else "")
                if k not in s.phrases:
                    s.phrases[k] = (kind, under(kind, s.phrases[nm][1], s, ch))
                new.append(k if any(e.notes for e in s.phrases[k][1]) else "-")
        out.append(tuple(new))
    s.orders = [air, out]
    return s


def ev(row, rows, notes, inst, q, vol):
    return M.Ev(row, rows, notes, inst, q, vol)


def under(kind, evs, s, chord=()):
    """A bar of the air's, as it is heard under water. The tune keeps, at every place, the first of its notes there that
    belongs to the chord: held long, a passing note would rub."""
    rows = s.rows
    grid = rows // (s.sea if kind == LEAD else 2)
    out = []
    for at in range(0, rows, grid):
        # the note that is sounding here, or the first to begin before the next place
        hit = next((e for e in evs if e.row <= at < e.row + e.rows and e.notes), None) or \
            next((e for e in evs if at < e.row < at + grid and e.notes), None)
        if kind == LEAD and hit and hit.slur is False and hit.rows <= 1 and any(e.slur and e.row == hit.row + hit.rows for e in evs):
            hit = next(e for e in evs if e.row == hit.row + hit.rows)              # not the scoop: the note it comes up to
        if kind == LEAD and hit:
            here = [e for e in evs if e.notes and e.row < at + grid and e.row + e.rows > at and not (e.rows <= 1 and any(q.slur and q.row == e.row + e.rows for q in evs))]
            c = [e for e in chord if e.notes and e.row <= at + grid // 2] or [e for e in chord if e.notes]
            pcs = {n % 12 for n in c[-1].notes} if c else set()
            rubs = lambda e: any((e.notes[0] - q) % 12 in (1, 11) for q in pcs)                      # noqa: E731
            hit = next((e for e in here if e.notes[0] % 12 in pcs), None) or next((e for e in here if not rubs(e)), None)
            if hit is None and here and pcs:                                        # none does: the chord's own, nearest
                n = here[0].notes[0]
                n = min((m for m in range(n - 6, n + 7) if m % 12 in pcs), key=lambda m: abs(m - n))
                hit = ev(at, grid, [n], None, 0, 12)
        notes = list(hit.notes) if hit else []
        if kind == LEAD and notes:
            n = notes[0]
            while n > 74:                                                          # no higher than D5: it is dark down there
                n -= 12
            notes = [n]
        if out and out[-1].notes == notes and (kind != LEAD or out[-1].rows < 2 * grid):
            out[-1].rows += grid                                                   # picked over and over up there, held down here
            continue
        out.append(ev(at, grid, notes, {LEAD: "vibe", BASS: "deep", CHORD: "pad"}[kind], {LEAD: 4, BASS: 6, CHORD: 3}[kind],
                      {LEAD: 13, BASS: 12, CHORD: 9}[kind]))
    if kind == LEAD:                                                               # let go half way: the chip's bar rings on by itself,
        rt = M.row_ticks(s.groove, rows)                                           # and the speaker's note is a drop, not a drone
        for e in out:
            e.q = (rt[e.row + e.rows] - rt[e.row]) // 2
    return out


def bubbles(s, bank, odd):
    """What is left of the drums: a slow heart, and bubbles going up."""
    r, out, at = s.rows, [], 0
    q = r // 4
    third = max(1, q // 4) if r == 16 else 1
    plan = [(0, "d", 11)] + ([(q + third, "b", 7), (q + 2 * third, "B", 6), (3 * q, "b", 6)] if odd else [(2 * q, "d", 8), (3 * q + third, "B", 5)])
    for row, ch, vol in plan:
        if row > at:
            out.append(ev(at, row - at, [], None, 0, 12))
        inst, n = bank.drums[ch]
        nxt = min([p[0] for p in plan if p[0] > row] + [r])
        out.append(ev(row, nxt - row, [n], inst, 0, vol))
        at = nxt
    return out


def halve(s):
    """The song with a pattern half as long: the same notes at the same ticks. A note that rings over the middle keeps its gate."""
    rt, half = M.row_ticks(s.groove, s.rows), s.rows // 2
    v = copy.copy(s)
    v.rows, v.measure, v.phrases, names = half, 0, {}, {}

    def cut(evs, side):
        lo, hi, out = side * half, (side + 1) * half, []
        for i, e in enumerate(evs):
            a, b = e.row, e.row + e.rows
            if b <= lo or a >= hi:
                continue
            if a < lo:                                                             # began before the middle: it rings, and we wait
                out.append(ev(0, min(b, hi) - lo, [], None, 0, 12))
                continue
            n = min(b, hi) - a
            nxt = evs[i + 1] if i + 1 < len(evs) else None
            ticks = rt[b] - rt[a]
            gate = ticks + 1 if nxt is not None and nxt.slur else max(1, ticks - e.q)
            x = M.Ev(a - lo, n, e.notes, e.inst, (rt[a + n] - rt[a]) - gate, e.vol, e.slur)
            out.append(x)
        return out

    def key(evs):
        return tuple((e.row, e.rows, tuple(e.notes), e.inst if e.notes else 0, e.q if e.notes else 0, e.vol if e.notes else 0, e.slur) for e in evs)
    where = {}
    for nm, (kind, evs) in s.phrases.items():
        for side in (0, 1):
            h = cut(evs, side)
            if not any(e.notes for e in h) and all(e.row == 0 or e.notes for e in h) and not h[0].notes:
                names[nm, side] = "-"                                              # nothing begins here: silence, and what rings, rings
                continue
            k = (kind, key(h))
            if k not in where:
                where[k] = "p%d" % len(where)
                v.phrases[where[k]] = (kind, h)
            names[nm, side] = where[k]
    v.orders = [[tuple("-" if nm == "-" else names[nm, side] for nm in row) for row in o for side in (0, 1)] for o in s.orders]
    v.loop = s.loop * 2
    return v


def pack(s, bank):
    if len(s.orders) == 1:
        return bytes(M.build_song(s, bank))
    v = halve(s)
    v.order = v.orders[0] + v.orders[1]
    if len(v.order) > 510:
        raise M.ScoreError("%s: too long" % s.id)
    p = bytearray(M.build_song(v, bank)) if len(v.order) < 256 else None
    if p is None:
        raise M.ScoreError("%s: %d half bars over the two dresses, 255 at most here" % (s.id, len(v.order)))
    p[9] = len(v.orders[0])
    p[11] |= 4
    return bytes(p)


def dressed(s, f):
    """one dress, whole bars, as a stock ffmusic song: for the check"""
    v = copy.copy(s)
    v.id, v.order = "%s/%s" % (s.id, ("air", "sea")[f]), s.orders[f % len(s.orders)]
    if f:
        v.scale = s.scale
    return v


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    bank = M.parse_bank(BANK)
    snd = M.build_snd(bank)
    only = [a for a in sys.argv[2:] if a in SONGS + STINGS]
    songs = [load(n, bank) for n in (only or SONGS + STINGS)]
    if cmd == "check":
        finds = []
        for s in songs:
            for f in range(len(s.orders)):
                v = dressed(s, f)
                warm = M.build_song(dressed(load("eightfeet", bank), 0), bank) if s.id in STINGS else None      # a sting is cut into a tune that is playing
                finds += M.check_song(v, M.build_song(v, bank), snd, bank, [35], verbose="-v" in sys.argv, warm=warm)
            print("%-10s %5d bytes packed; a pass %.1f s" % (s.id, len(pack(s, bank)), M.row_ticks(s.groove, s.rows)[-1] * (len(s.order) - s.loop) / M.TICK_HZ))
        print("%d finding(s)" % len(finds))
        for x in finds:
            print("  " + x)
    elif cmd == "emit":
        songs = [s for s in songs if s.id in CHOSEN + STINGS]
        b = lambda x: base64.b64encode(x).decode()                                   # noqa: E731
        json.dump(dict(snd=b(snd), songs={s.id: b(pack(s, bank)) for s in songs}, names={s.id: s.name for s in songs}), open(os.path.join(HERE, "songs.json"), "w"))
        print("songs.json: the bank %d bytes, songs %s" % (len(snd), ", ".join("%s %d" % (s.id, len(pack(s, bank))) for s in songs)))
    elif cmd == "wav":
        for s in songs:
            for f in range(len(s.orders)):
                v = dressed(s, f)
                p = M.build_song(v, bank)
                for arm in ("fm", "spk"):
                    M.write_wav(os.path.join(sys.argv[2], "%s-%s-%s.wav" % (s.id, ("air", "sea")[f], arm)), M.render(snd, p, arm, M.song_ticks(p) / M.TICK_HZ, 35))


if __name__ == "__main__":
    main()
