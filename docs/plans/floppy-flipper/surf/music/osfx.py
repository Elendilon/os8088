#!/usr/bin/env python3
"""EIGHT WAYS' effects: bank.bmb's and sfx.map's, checked, measured and put on a page (SFX.md). The songs are omusic.py's.

    python3 osfx.py --selfcheck     # the map against ../model/osim.py; every effect heard on both devices at every phase of a frame; the rules
    python3 osfx.py measure         # how loud and how long each is, and the registers it sends
    python3 osfx.py sizes           # the block behind the collision map
    python3 osfx.py page            # listen.html: everything, both devices, one file (needs pyopl and ffmpeg)
    python3 osfx.py wav DIR [NAME]  # rendered
    python3 osfx.py emit DIR        # the parts: OSND.BIN OM<n>.BIN OEVM.BIN
    python3 osfx.py game [DIR]      # some minutes of the model's play with ../oshow.py asking: what the chip is sent, and what the tune loses; DIR: rendered, both devices
"""
import base64
import json
import os
import re
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import omusic as O  # noqa: E402

M = O.M
SFXMAP = os.path.join(HERE, "sfx.map")
SONGS = O.CHOSEN + O.STINGS                                  # THE MANIFEST: song S is SONGS[S]. The table's own is 0
FAMILY = dict(SWELL=3, BREAKS=2, GULL=3, FED=4, SCOOP=2, BREATH=6, AIR=3)
FIRST = 23                                                   # the effects' own instruments: from the 23rd, fxhit the 22nd's place
HELD = {9, 11, 2, 4}                                         # A B D E: what all three songs have
WRONG = {"edge": {10}, "steal": {8}}                         # and what is outside them on purpose
FPS = 35


# ------------------------------------------------------------------------------------------------------------------ the parts --
def load():
    bank = M.parse_bank(O.BANK)
    songs = [O.load(n, bank) for n in SONGS]
    return bank, songs, M.build_snd(bank), {s.id: O.pack(s, bank) for s in songs}


def load_map(bank):
    """-> [(event, number or None, effect or None, a family's first argument or None, priority, music)], tools/ffescshow.py's form."""
    rows = []
    for raw in open(SFXMAP, encoding="utf-8"):
        t = raw.split(";")[0].split()
        if not t:
            continue
        if len(t) != 5:
            raise M.ScoreError("sfx.map: EVENT NO EFFECT PRIO MUSIC: %s" % raw.strip())
        fx = None if t[2] == "-" else t[2].rstrip("+")
        if fx and fx not in bank.sfx:
            raise M.ScoreError("sfx.map: no effect %s" % fx)
        fam = int(re.search(r"\d+$", fx).group()) if t[2].endswith("+") else None
        rows.append((t[0], None if t[1] == "-" else int(t[1]), fx, fam, int(t[3]), t[4]))
    return rows


def pack_map(bank):
    """Two bytes an event, as ESCAPEMENT's: the effect (0FFh none; a family's less its first argument), the priority (bit 7 a family)."""
    rows = [r for r in load_map(bank) if r[1] is not None]
    fxn = list(bank.sfx)
    out = bytearray([0xFF, 0] * (max(r[1] for r in rows) + 1))
    for name, no, fx, fam, prio, music in rows:
        out[2 * no] = 0xFF if fx is None else fxn.index(fx) - (fam or 0)
        out[2 * no + 1] = (prio or (bank.sfx[fx].prio if fx else 0)) | (0x80 if fam is not None else 0)
    return bytes(out)


ROOM = 64000 - 160 * 320                                     # behind the map, in one chunk with it (FLIPPER-SPEC 115.2)


def block(all_, nfit=2):
    """Bytes there, each part on a paragraph. nfit: the order tables the tool gives a song that has two (tools/ffescshow.py gives three)."""
    bank, songs, snd, parts = all_
    up = lambda n: (n + 15) // 16 * 16                                                                    # noqa: E731
    return up(len(snd)) + sum(up(len(p) + (4 * p[9] * (nfit - 2) if p[11] & 4 else 0)) for p in parts.values())


def sizes():
    al = load()
    bank, songs, snd, parts = al
    print("the bank     %5d  %d instruments (a song may name the first 32; the effects' own begin at %d), %d effects" % (len(snd), len(bank.insts), FIRST, len(bank.sfx)))
    for i, s in enumerate(songs):
        print("song %d %-10s %5d  %s" % (i, s.id, len(parts[s.id]), s.name))
    m = len(pack_map(bank))
    for nf in (2, 3):
        n = block(al, nf)
        print("behind the map, %d order tables a song: %d of %d bytes, %d left" % (nf, n, ROOM, ROOM - n))
    print("the event map %d" % m)


# ---------------------------------------------------------------------------------------------------------------- the check --
def heard(snd, fxn, i, arm, after):
    """At how many of 36 phases of the frame clock (three cards' frames) the effect is NOT heard."""
    miss = 0
    for ph in range(12):
        for fps in (35, 30, 25):
            q = M.Seq(snd, None, arm)
            chip = M.Chip(q) if arm == "fm" else None
            if after:
                q.trigger(fxn.index(after))
                for _ in range(60):
                    q.frame(M.FPS_PERIOD[fps])
                    chip.frame()
            q.acc = ph * M.SUB // 12
            q.trigger(i)
            got = 0
            for _ in range(8):
                q.frame(M.FPS_PERIOD[fps])
                if arm == "spk":
                    a = q.spk_out()
                    got += bool(a and a[0])
                else:
                    got += any(r == 0xB0 + M.FX_CH and v & 0x20 for r, v in chip.frame())
            miss += not got
    return miss


def selfcheck():
    al = load()
    bank, songs, snd, parts = al
    bad = M.seg_problems(bank, O.BANK)
    rows, fxn, used = load_map(bank), list(bank.sfx), set()
    sys.path.insert(0, os.path.join(HERE, "..", "model"))
    from osim import CLIP_NAMES, EV
    here = {r[0]: r[1] for r in rows if r[1] is not None}
    for nm in sorted(set(EV) | set(here)):
        if EV.get(nm) != here.get(nm):
            bad.append("sfx.map: %s is %s in osim.py, %s here" % (nm, EV.get(nm), here.get(nm)))
    for name, no, fx, fam, prio, music in rows:
        if "@" in name:
            c, f = name.split("@")
            n = os.path.getsize(os.path.join(HERE, "..", "clips", c + ".raw")) // 1536
            if c not in CLIP_NAMES or int(f) >= n:
                bad.append("sfx.map: %s is no frame of a clip" % name)
        if fx:
            i = fxn.index(fx)
            mem = fxn[i:i + (FAMILY[name] if fam is not None else 1)]
            used |= set(mem)
            if fam is not None:
                stem = re.sub(r"\d+$", "", fx)
                if mem != ["%s%d" % (stem, fam + k) for k in range(FAMILY[name])] or len({bank.sfx[x].prio for x in mem}) != 1:
                    bad.append("sfx.map: %s's family is broken: %s" % (name, mem))
        for w in music.split(","):
            k, _, x = w.partition("=")
            if k in ("sting", "cut") and x not in SONGS or k == "after" and x not in fxn or k not in ("sting", "cut", "after", "back", "-"):
                bad.append("sfx.map: %s says %s" % (name, w))
            if k == "after":
                used.add(x)
    bad += ["the effect %s is played by nothing" % x for x in fxn if x not in used]
    names = list(bank.insts)
    if [n for n in names[:FIRST - 2] if n.startswith("fx")] or any(not n.startswith("fx") for n in names[FIRST - 2:]):
        bad.append("the effects' instruments are not behind the songs'")
    old = json.load(open(os.path.join(HERE, "songs.json")))["songs"]
    for n, p in parts.items():
        if base64.b64decode(old[n]) != p:
            bad.append("songs.json's %s is not what omusic.py packs now" % n)
    for nm, x in bank.sfx.items():
        for arm, g in (("AdLib", x.segs), ("speaker", x.spk or [])):
            for t, n, s, v, d, j in g:
                n &= 127
                if t < 2:
                    bad.append("%s (%s): a segment of one sub-tick" % (nm, arm))
                if n and not s and n % 12 not in HELD | WRONG.get(nm, set()):
                    bad.append("%s (%s) holds %s" % (nm, arm, M.PC_NAME[n % 12]))
                if arm == "AdLib" and j and not s:
                    bad.append("%s: a jitter that writes every frame" % nm)
    for i, nm in enumerate(fxn):
        for arm, afters in (("spk", (None,)), ("fm", (None, "splash", "finl"))):
            if arm == "spk" and bank.sfx[nm].spk == []:
                continue
            for after in afters:
                k = heard(snd, fxn, i, arm, after)
                if k > (arm == "spk"):
                    bad.append("%s is not heard on %s (after %s) at %d of 36 phases" % (nm, arm, after, k))
    if block(al, 3) > ROOM:
        bad.append("the sound is %d bytes behind the map, of %d" % (block(al, 3), ROOM))
    print("osfx selfcheck: %d effects, %d rows of the map, %d songs: %d problem(s)" % (len(fxn), len(rows), len(songs), len(bad)))
    for x in bad:
        print("  FAIL " + x)
    return not bad


# ----------------------------------------------------------------------------------------------------------------- measured --
def fx_play(snd, i, arm, t, song=None, at=2):
    return M.play(snd, song, arm, t, FPS, {at: [(i, 0, 0)]})


def fx_secs(bank, nm, arm):
    x = bank.sfx[nm]
    g = x.spk if arm == "spk" and x.spk is not None else x.segs
    return sum(s[0] for s in g) / M.TICK_HZ


def peak(y, w=0.05):
    import numpy as np
    k = int(w * M.RATE)
    return 10 * np.log10(np.convolve(np.asarray(y, float) ** 2, np.ones(k) / k, "valid").max() + 1e-12)


def measure():
    import numpy as np
    bank, songs, snd, parts = load()
    print("AdLib: seconds, the loudest 50 ms in dB, how high its weight lies in Hz, registers sent in all, a frame at worst | speaker: seconds, tones sent")
    rows = []
    for i, nm in enumerate(bank.sfx):
        t = fx_secs(bank, nm, "fm") + .5
        a = fx_play(snd, i, "fm", t)
        y = np.asarray(M.render_fm(a, t)[0], float)
        s = np.abs(np.fft.rfft(y)) ** 2
        f = np.fft.rfftfreq(len(y), 1 / M.RATE)
        k0 = fx_play(snd, i, "fm", t, at=10 ** 6)                       # (what the chip is set up with, whatever plays)
        n = [len(b) for _, b in a]
        n0 = [len(b) for _, b in k0]
        sp = fx_play(snd, i, "spk", t)
        rows.append((nm, fx_secs(bank, nm, "fm"), peak(y), (s * f).sum() / s.sum(), sum(n) - sum(n0), max(n[len(n0) and 1:] or [0]), fx_secs(bank, nm, "spk"), sum(1 for x in M.spk_segments(sp, t))))
    for r in rows:
        print("  %-9s %.2f %6.1f %6.0f %4d %3d | %.2f %3d" % r)
    pk = [r[2] for r in rows]
    print("the loudest %.1f, the quietest %.1f" % (max(pk), min(pk)))
    for s in songs[:3]:
        for d, nm in enumerate(("the band", "under the water")):
            p = M.build_song(O.dressed(s, d), bank)
            t = min(20, M.song_ticks(p) / M.TICK_HZ)
            print("%-10s %-16s loudest 50 ms %.1f" % (s.id, nm, peak(M.render_fm(M.play(snd, p, "fm", t, FPS), t)[0])))


# ------------------------------------------------------------------------------------------------------------------ the page --
WORDS = {"eightfeet": ("Eight Feet", "The table's. A sunny surf stomp in A, twangy guitar and then a combo organ. Under the water: the game's end and attract, too."),
         "thirdwave": ("Third Wave", "HANG EIGHT's. Picked guitar at full tilt over a galloping band."),
         "sundayset": ("Sunday Set", "The SUNDAY SET's. Steel pan and hand drums, everything leaning three, three and two.")}
STING = [("s_fin", "A fin is won", "also the blimp's jackpot, and the whale before he blows"), ("s_hang", "Hang Eight begins", "2.9 s"), ("s_sun", "A Sunday Set begins", "2.1 s"),
         ("s_calm", "Either is over", "1.8 s"), ("s_lost", "A ball is lost", "1.8 s"), ("s_over", "The game is over", "4.1 s"), ("game", "A minute and a half of play", "a script's, with all it asks of the sound, on this device")]
GROUPS = [
    ("Your keys", "finl:A left fin|finr:A right fin|finup:The key let go|push:The push|dunk:The dunk|smack:Space over nothing"),
    ("The pelican's breath, and out", "breath0:One|breath1:Two|breath2:Three|breath3:Four|breath4:Five|breath5:Six|blow:He blows|serve:The next ball"),
    ("The sea", "swell0:A wave on the horizon: the first|swell1:The second|swell2:The big one|breaks0:A small one is here|breaks1:The big one is here|toss:It tosses the ball, or a friend does|ride:The big one ridden|turn:The current turns|"
                "splash:In from above|dive:Under|surface:Up again|air3:Three seconds of air|air2:Two|air1:One"),
    ("In the sky", "gull0:The cross gull|gull1:The startled gull|gull2:The sleepy gull|lit:Its light|again:All three, but once more|throw:A good throw|gondola:The gondola|knock:Knock, knock|aboard:Come aboard|jackpot:The blimp's jackpot|"
                   "drop:It lets something go|splat:The splat|clean:That is better|steal:Stop thief|away:Away with it|caught:Caught|extra:An extra ball"),
    ("Friends, and the others", "pelican:The pelican is hit|boy:The boy is hit|diver:The diver is hit|moray:The moray is hit|boat:The wreck, and wood|boom:The loudspeaker|more:One blow more|shoal:The shoal|fed0:The pelican has fish|fed1:The hook is baited|"
                                "fed2:Everybody is full|fed3:Fish for both|bottle:A bottle|letter:Its letter"),
    ("Down there", "shut:The clam shuts|think:It thinks|pearl:A pearl|gold:Gold|out:Out again|stir:Something moved|spout:Thar she blows"),
    ("Kept and lost", "edge:The crab has nearly got it|scoop0:The pelican has it out|scoop1:The boy's hook has it out|saved:Saved|flat:Out of breath|bubble:The last bubble|last:A mode's last seconds"),
    ("In the clips", "bump:On the pilot's cap|whistle:The floor opens|snap:The claws")]


def play_song(snd, bank, s, d, arm, t):
    return M.play(snd, M.build_song(O.dressed(s, d), bank), arm, t, FPS)


def page():
    bank, songs, snd, parts = load()
    out = {}
    LEAD = .75

    def put(key, t, ac, **o):
        y = M.render_fm(ac["fm"], t)[0] * 1.4
        with tempfile.TemporaryDirectory() as d:
            M.write_wav(d + "/a.wav", y)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-bitexact", "-i", d + "/a.wav", "-ac", "1", "-ar", "32000", "-b:a", "48k", "-fflags", "+bitexact", d + "/a.mp3"], check=True)
            b = open(d + "/a.mp3", "rb").read()
        out[key] = dict(o, t=round(t, 3), fm=base64.b64encode(b).decode(), spk=[[round(x, 4), round(z - x, 4), round(h, 1)] for x, z, h in M.spk_segments(ac["spk"], t)])
    for s in songs:
        if s.id in O.STINGS:
            p = parts[s.id]
            n = M.song_ticks(p) / M.TICK_HZ
            put(s.id, n + 1, {a: M.play(snd, None, a, n + 1, FPS, {0: [("sting", p)]}) for a in ("fm", "spk")}, len=n)
            continue
        for d, nm in enumerate(("air", "sea")):
            p = M.build_song(O.dressed(s, d), bank)
            full, loop = M.song_ticks(p) / M.TICK_HZ, M.song_ticks(p, True) / M.TICK_HZ
            t = full + LEAD + .3
            put("%s-%s" % (s.id, nm), t, {a: play_song(snd, bank, s, d, a, t) for a in ("fm", "spk")}, loop=[full - loop + LEAD, full + LEAD], bar=full / len(s.orders[0]) / 2)
    for i, nm in enumerate(bank.sfx):
        t = max(fx_secs(bank, nm, "fm"), fx_secs(bank, nm, "spk")) + .45
        put(nm, t, {a: fx_play(snd, i, a, t) for a in ("fm", "spk")})
    put("game", 90, game(None, 90, True), len=90)
    groups = [[t, [w.split(":", 1) for w in g.split("|")]] for t, g in GROUPS]
    miss = set(bank.sfx) - {k for _, g in groups for k, _ in g}
    if miss:
        raise SystemExit("osfx: listen.html has no button for " + " ".join(sorted(miss)))
    html = open(os.path.join(HERE, "listen.src.html"), encoding="utf-8").read()
    html = html.replace("/*DATA*/", "const S=%s,WORDS=%s,STING=%s,GROUPS=%s;" % tuple(json.dumps(x, separators=(",", ":")) for x in (out, WORDS, STING, groups)))
    p = os.path.join(HERE, "listen.html")
    open(p, "w", encoding="utf-8").write(html)
    print("listen.html: %.2f MB" % (os.path.getsize(p) / 1e6))


def wav(d, only):
    bank, songs, snd, parts = load()
    os.makedirs(d, exist_ok=True)
    for i, nm in enumerate(bank.sfx):
        if only and nm not in only:
            continue
        t = max(fx_secs(bank, nm, "fm"), fx_secs(bank, nm, "spk")) + .45
        for a in ("fm", "spk"):
            M.write_wav(os.path.join(d, "%s-%s.wav" % (nm, a)), M.render(snd, None, a, t, FPS, {2: [(i, 0, 0)]}))


class Fitted(M.Seq):
    """The sequencer with [fs_fit] (apps/flipper/ffsnd.inc; ../../esc/music/emusic.py's ESeq)."""
    fit = 0

    def load_pattern(self):
        keep = self.ooff
        if self.flags & 4:
            self.ooff += 4 * self.fit * self.olen
        super().load_pattern()
        self.ooff = keep


def game(d=None, secs=200, quiet=False):
    """The spine's calls (FLIPPER-SPEC 14, 28, 88.1): the sting, the cut, the effect and the one that waits, then a frame."""
    sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "model")]
    import ochecks
    import osim as o
    import oshow
    bank, songs, snd, parts = load()
    fxn = list(bank.sfx)
    S = ochecks.new_sim(140, 6)
    A = ochecks.Auto(S, 6, .15, True)
    W = oshow.Show(o, S, 140, oshow.sounds())
    log = []
    for n in range(secs * 140):
        k = A.keys()
        S.step(k)
        W.step(k)
        if S.t % 4 == 0:
            W.image()
            log.append(W.heard())
    acts = {}
    quiet or print("%d s of a game at 140 steps a second, 35 frames: %d effects, %.0f a minute" % (secs, sum(h["fx"] is not None for h in log), sum(h["fx"] is not None for h in log) * 60 / secs))
    for arm in ("fm", "spk"):
        for on in (True, False):
            q = Fitted(snd, parts["eightfeet"], arm)
            chip = M.Chip(q) if arm == "fm" else None
            main, wait, out, sent, taken = True, None, [], [], 0
            for i, h in enumerate(log):
                q.fit = h["fit"]
                if h["sting"]:
                    q.sting(parts[h["sting"]])
                if h["cut"] == "back":
                    q.back(M.FSC_BAR)
                    main = True
                elif h["cut"]:
                    q.cut(parts[h["cut"]], M.FSC_BAR | (M.FSC_HOLD if main else 0))
                    main = False
                if on:
                    if h["fx"]:
                        q.trigger(fxn.index(h["fx"]), 0, h["prio"])
                    wait = h["after"] or wait
                    if wait and q.fx[0].ptr == 0:
                        q.trigger(fxn.index(wait))
                        wait = None
                q.frame(M.FPS_PERIOD[FPS])
                t = (i + 1) * M.FPS_PERIOD[FPS] / M.PIT_HZ
                b = chip.frame() if chip else q.spk_out()
                taken += q.fx[0].ptr != 0
                sent.append(len(b) if chip else b is not None)
                if b:
                    out.append((t, b))
            if quiet:
                if on:
                    acts[arm] = out
            elif chip:
                late = [x[1] for x in chip.late if x[0] == 0]
                print("  AdLib, %-15s %.2f registers a frame, %4.1f%% of frames at the eight there may be; the tune: %d notes, %.1f%% over two frames late; never struck, of the tune %d, the bass %d, the chords %d, the drums %d, of %d notes" % (
                    "with effects" if on else "without them", sum(sent) / len(sent), 100 * sum(n >= 7 for n in sent) / len(sent), len(late), 100 * sum(x > 2 for x in late) / len(late), *[sum(x[1] in v for x in q.dropped) for v in ((0,), (1,), (2, 3, 4), (5,))], len(chip.late) + len(q.dropped)))
            elif on:
                print("  speaker: an effect has its voice %.0f%% of the time" % (100 * taken / len(log)))
            if d and on:
                os.makedirs(d, exist_ok=True)
                t = len(log) * M.FPS_PERIOD[FPS] / M.PIT_HZ
                M.write_wav(os.path.join(d, "game-%s.wav" % arm), M.render_fm(out, t)[0] if chip else M.render_spk(out, t))
    return acts


def emit(d):
    bank, songs, snd, parts = load()
    os.makedirs(d, exist_ok=True)
    for n, b in [("OSND.BIN", snd), ("OEVM.BIN", pack_map(bank))] + [("OM%d.BIN" % i, parts[s.id]) for i, s in enumerate(songs)]:
        open(os.path.join(d, n), "wb").write(b)


if __name__ == "__main__":
    a = sys.argv[1:] or ["sizes"]
    if a[0] == "--selfcheck":
        sys.exit(not selfcheck())
    dict(measure=measure, sizes=sizes, page=page, wav=lambda: wav(a[1], a[2:]), emit=lambda: emit(a[1]), game=lambda: game(*a[1:2]))[a[0]]()
