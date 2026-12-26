#!/usr/bin/env python3
"""fsmusic - the Christmas demos' songs and effects (docs/POSTCARD-SPEC.md 6), over tools/ffmusic.py.

ffmusic.py is IMPORTED, never edited: its parser, packer, sequencer model, chip model, renders and
analysis do the work on apps/postcard/music/. What this file adds:

  * the PLAYLIST (SONGS below) and the effects' names, held to the spec's (FX below);
  * `tight`: a rest behind a note is that note's own wait, and one that ends a phrase is what a phrase's
    end is, so neither is packed. ffsnd.inc plays both the same to the sub-tick (docs/plans/floppy-flipper/
    esc/music/emusic.py found it); the selfcheck holds each packed song to its source's notes;
  * a song that ENDS: its last order row is silence and the loop is that row, so when [fs_ord] is
    FSM_LAST (or the song's sub-ticks are up) the engine goes on to the next one.

    python3 tools/fsmusic.py emit -o DIR     FSND.BIN FM00.BIN.. manifest.json fsmusgen.inc
    python3 tools/fsmusic.py --selfcheck     packed == source, every effect heard, the names, the sizes
    python3 tools/fsmusic.py check [--song ID] [-q]     the analysis: ranges, clashes, the speaker, the chip
    python3 tools/fsmusic.py proof [--song ID]          each song's tune as note names, a bar a line
    python3 tools/fsmusic.py wav -o DIR [--song ID] [--arm fm|spk] [--fps N] [--sfx]
    python3 tools/fsmusic.py sizes

The .bmu files are WRITTEN by apps/postcard/music/arrange.py, which is where to change a song.
Rendering wants numpy, and pyopl for the AdLib; nothing else wants more than the library.
"""
import argparse
import copy
import json
import os
import struct
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ffmusic as M                                                     # noqa: E402

MUSDIR = os.path.join(ROOT, "apps", "postcard", "music")
BANK = os.path.join(MUSDIR, "bank.bmb")
# THE PLAYLIST: song S is SONGS[S], and they play in this order.
SONGS = ["deck", "tannen", "housetop", "noel", "jingle", "child", "jolly", "godrest",
         "joy", "bells", "manger", "wences", "hark", "adeste", "silent", "wewish"]
# POSTCARD-SPEC 6's effects, by name, in its order
FX = ["bells", "hoof", "thump", "poof", "whoosh", "creak", "meow", "chime", "ding", "knock", "hoho",
      "pop", "tick", "snore"]
BUDGET = 30 * 1024
FPS = [70, 35]


def tight(p):
    """the same part, smaller: rests folded into the waits before them"""
    oo, po, so = struct.unpack_from("<HHH", p, 12)
    n = (so - po) // 2
    ptr = list(struct.unpack_from("<%dH" % n, p, po))
    blobs = []
    for a in ptr:
        ev, o = [], a
        while p[o] != M.EV_END:
            b = p[o]
            if b == M.EV_REST:
                ev.append(["r", p[o + 1]])
                o += 2
            elif b < 0x80:
                ev.append(["n", b, p[o + 1], p[o + 2]])
                o += 3
            else:
                ev.append(["c", b])
                o += 1
        out = []
        for e in ev:
            k = len(out) - 1
            while k >= 0 and out[k][0] == "c":
                k -= 1
            if e[0] == "r" and k >= 0:
                at = 2 if out[k][0] == "n" else 1
                if out[k][at] + e[1] < 255:
                    out[k][at] += e[1]
                    continue
            out.append(e)
        while out and out[-1][0] != "n":
            out.pop()
        b = bytearray()
        for e in out:
            b += bytes([M.EV_REST, e[1]] if e[0] == "r" else e[1:])
        blobs.append(bytes(b) + bytes([M.EV_END]))
    head = p[:po]
    body = bytearray()
    base = min(ptr)
    at, seen = [], {}
    for b in blobs:
        if b not in seen:
            seen[b] = base + len(body)
            body += b
        at.append(seen[b])
    return bytes(head) + struct.pack("<%dH" % n, *at) + p[so:base] + bytes(body)


def song_path(sid):
    return os.path.join(MUSDIR, sid + ".bmu")


def load(only=None):
    """-> (bank, its part, [(Song, part)])"""
    bank = M.parse_bank(BANK)
    out = []
    for sid in SONGS:
        if only and sid != only:
            continue
        if not os.path.exists(song_path(sid)):
            raise M.ScoreError("%s.bmu is not there" % sid)
        s = M.parse_song(song_path(sid), bank)
        out.append((s, tight(M.build_song(s, bank))))
    return bank, M.build_snd(bank), out


def ticks(sp):
    """the song's sub-ticks: all of its rows but the silent one it stays on"""
    return M.song_ticks(sp) - M.song_ticks(sp, True)


def seconds(sp):
    return ticks(sp) / M.TICK_HZ


def emit(outdir):
    bank, snd, songs = load()
    os.makedirs(outdir, exist_ok=True)
    man = {"bank": {"file": "FSND.BIN", "bytes": len(snd)}, "songs": [], "effects": list(bank.sfx)}
    open(os.path.join(outdir, "FSND.BIN"), "wb").write(snd)
    for i, (s, sp) in enumerate(songs):
        fn = "FM%02d.BIN" % i
        open(os.path.join(outdir, fn), "wb").write(sp)
        man["songs"].append({"file": fn, "id": s.id, "title": s.name, "seconds": round(seconds(sp), 1),
                             "subticks": ticks(sp), "last": sp[9] - 1, "bytes": len(sp)})
    man["total"] = len(snd) + sum(x["bytes"] for x in man["songs"])
    json.dump(man, open(os.path.join(outdir, "manifest.json"), "w"), indent=1)
    ln = ["; GENERATED by tools/fsmusic.py from apps/postcard/music/ - do not edit.",
          "FS_NSONG        equ %d" % len(songs), "FS_NINST        equ %d" % len(bank.insts),
          "FS_NFX          equ %d" % len(bank.sfx), "FS_SNDBYTES     equ %d     ; FSND.BIN" % len(snd),
          "FS_SONGMAX      equ %d     ; the longest song's part" % max(len(p) for _, p in songs),
          "; an EFFECT's number: fs_sfx's AL"]
    ln += ["FSX_%-11s equ %d" % (n.upper(), i) for i, n in enumerate(bank.sfx)]
    ln.append("; a SONG's number: FM<nn>.BIN")
    ln += ["FS_SONG_%-9s equ %-3d ; %s: %d bytes, %.1f s" % (s.id.upper(), i, s.name, len(p), seconds(p))
           for i, (s, p) in enumerate(songs)]
    ln += ["; a song is over when [fs_ord] is its LAST order row (a silence it stays on): a byte a song",
           "%macro FSM_LAST 0",
           "    db " + ", ".join(str(p[9] - 1) for _, p in songs), "%endmacro", ""]
    open(os.path.join(outdir, "fsmusgen.inc"), "w").write("\n".join(ln))
    print("%s: the bank and %d songs, %d bytes" % (outdir, len(songs), man["total"]))


def sizes(songs, snd, bank):
    print("the bank %6d bytes: %d instruments, %d effects" % (len(snd), len(bank.insts), len(bank.sfx)))
    t = 0
    for i, (s, p) in enumerate(songs):
        print("%2d %-9s %5d bytes %6.1f s  %s" % (i, s.id, len(p), seconds(p), s.name))
        t += seconds(p)
    tot = len(snd) + sum(len(p) for _, p in songs)
    print("total    %6d bytes, %d:%02d" % (tot, t // 60, t % 60))
    return tot


def selfcheck():
    probs = []
    bank, snd, songs = load()
    if list(bank.sfx) != FX:
        probs.append("the bank's effects are not the spec's: %s" % " ".join(bank.sfx))
    for s, sp in songs:
        want, n = M.source_notes(s, bank)
        q = M.Seq(snd, sp)
        q.keylog = []
        for _ in range(n):
            q.step()
        if sorted(q.keylog) != want:
            probs.append("%s: the part does not play its source's notes" % s.id)
        if s.loop != len(s.order) - 1 or set(s.order[-1]) != {"-"}:
            probs.append("%s: its last order row is not the silence it stays on" % s.id)
        for fps in FPS:
            acts, q, chip = M.fm_run(snd, sp, seconds(sp) + 1, fps)
            # (a hit in the first beat can fall while its patch is going out)
            drops = [d for d in q.dropped if d[0] > 60]
            if drops:
                probs.append("%s: %d key(s) the chip never struck at %d a second, the first %s"
                             % (s.id, len(drops), fps, drops[0]))
            if not 45 <= seconds(sp) <= 130:
                probs.append("%s: %.0f s" % (s.id, seconds(sp)))
    probs += M.seg_problems(bank, BANK)
    for i, nm in enumerate(bank.sfx):
        for arm in ("spk", "fm"):
            for ph in range(4):
                if not M.play(snd, None, arm, 3.0, 35, {2 + ph: [(i, 0, 0)]}):
                    probs.append("effect %s never sounds on %s" % (nm, arm))
    tot = len(snd) + sum(len(p) for _, p in songs)
    if tot > BUDGET:
        probs.append("%d bytes, and the budget is %d" % (tot, BUDGET))
    for p in probs:
        print("FAIL: " + p)
    print("fsmusic selfcheck: %d songs, %d effects, %d bytes, %d problem(s)"
          % (len(songs), len(bank.sfx), tot, len(probs)))
    return not probs


def late(s, sp, snd, fps):
    """notes that MATTER (over v4: arrange.py's handover is under it) struck more than 90 ms late (180 at 35 a second): [(second, voice, ms)]"""
    _, q, chip = M.fm_run(snd, sp, seconds(sp), fps)
    vol = {(t, v): x for t, v, _, _, _, x in M.source_notes(s, NAMES)[0]}
    out = []
    for v, n, t in chip.late:
        ms = 1000.0 * n * M.FPS_PERIOD[fps] / M.PIT_HZ
        if v >= 6 or ms <= (90 if fps == 70 else 180) or t < 60:
            continue
        near = [x for (tt, vv), x in vol.items() if vv == v and 0 <= t - tt <= ms * M.TICK_HZ / 1000 + 3]
        if near and max(near) > 4:
            out.append((t / M.TICK_HZ, v, ms))
    return out


NAMES = None


def check(songs, snd, bank, quiet):
    global NAMES
    NAMES = bank
    finds = []
    for s, sp in songs:
        v = copy.copy(s)                # (the silent row it stays on is nothing to analyse)
        v.order, v.loop = s.order[:-1], 0
        finds += [f for f in M.check_song(v, M.build_song(v, bank), snd, bank, FPS, not quiet) if " frames late " not in f]
        for fps in FPS:
            for sec, vi, ms in late(s, sp, snd, fps):
                finds.append("%s: at %.1f s voice %d is struck %d ms late at %d a second" % (s.id, sec, vi, ms, fps))
    print("fsmusic check: %d finding(s)" % len(finds))
    for f in finds:
        print("  " + f)
    return not finds


def proof(s):
    """the lead, a pattern a line: note names, * for each row it stands, r a rest, | a bar"""
    print("== %s  (%s; %d rows to a quarter)" % (s.name, s.id, s.unit // 4))
    for i, o in enumerate(s.order[:-1]):
        if o[0] == "-":
            print("%3d  -" % i)
            continue
        w = []
        for e in s.phrases[o[0]][1]:
            if s.measure and e.row and e.row % s.measure == 0:
                w.append("|")
            w.append("%s%s:%d" % ("~" if e.slur else "", M.note_name(e.notes[0]) if e.notes else "r", e.rows))
        print("%3d  %s" % (i, " ".join(w)))


def wav(a, songs, snd, bank):
    import numpy as np
    os.makedirs(a.o, exist_ok=True)
    arms = [a.arm] if a.arm else ["fm", "spk"]
    if a.sfx:
        evs = {5 + i * 105: [(i, 0, 0)] for i in range(len(bank.sfx))}
        for arm in arms:
            y = M.render(snd, None, arm, 1.5 * len(bank.sfx) * 2 / 2 + 1, a.fps, evs)
            M.write_wav(os.path.join(a.o, "effects-%s.wav" % arm), y)
        return
    for s, sp in songs:
        for arm in arms:
            y = M.render(snd, sp, arm, seconds(sp) + 1.0, a.fps)
            path = os.path.join(a.o, "%02d-%s-%s.wav" % (SONGS.index(s.id), s.id, arm))
            M.write_wav(path, y)
            print("%s %.1f s, peak %.2f, rms %.3f" % (path, len(y) / M.RATE, np.abs(y).max(), np.sqrt((y ** 2).mean())))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", default="sizes", choices=["emit", "check", "proof", "wav", "sizes"])
    ap.add_argument("-o", default=os.path.join(ROOT, "build", "postcard", "music"))
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--song", choices=SONGS)
    ap.add_argument("--arm", choices=["fm", "spk"])
    ap.add_argument("--fps", type=int, default=70, choices=[0, 70, 35])
    ap.add_argument("--sfx", action="store_true")
    ap.add_argument("-q", action="store_true", help="check: the findings alone")
    a = ap.parse_args()
    try:
        if a.selfcheck:
            sys.exit(0 if selfcheck() else 1)
        if a.cmd == "emit":
            return emit(a.o)
        bank, snd, songs = load(a.song)
        if a.cmd == "sizes":
            sizes(songs, snd, bank)
        elif a.cmd == "check":
            sys.exit(0 if check(songs, snd, bank, a.q) else 1)
        elif a.cmd == "proof":
            for s, _ in songs:
                proof(s)
        else:
            wav(a, songs, snd, bank)
    except M.ScoreError as e:
        print("fsmusic: %s" % e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
