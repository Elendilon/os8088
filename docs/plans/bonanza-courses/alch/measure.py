#!/usr/bin/env python3
"""THE ALCHEMIST'S SCALES: the MEASURED numbers of ../ALCH.md section 3, on the tool's model (tools/bbcourse.py's
Physics and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start scales steps furnace walk lens updraft vault exits held
    python3 measure.py [COURSE.bbc] --gold DIR
        DIR/BZDALCH-GOLD.BIN: the run to the CELLAR's gold (exit 1) as a demo log, for `bbcourse.py --guide --log`
    python3 measure.py [COURSE.bbc] --dither LOG.BIN ...     the camera's dither map on these runs, both cards
    python3 measure.py [COURSE.bbc] --vis LOG.BIN ...        visibility on these RECORDED runs
    python3 measure.py [COURSE.bbc] --size
        the binding size (SPEC.md 141.30.4.1): the ONE part's 8-byte identity form plus the song's stored bytes

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the pop-up spikes read (a play starts at 0).  The model is the PLAY compile (no occluders, the route
search deferred), except `exits`, `--gold` and `--size`, which take the full one.
"""
import collections
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402
import bbplay as BP                                     # noqa: E402

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUBBER, STEEL, GLASS = 0, 1, 2
MATS = (RUBBER, STEEL, GLASS)
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "alch.bbc")

# the places (the sketch's constants)
HIGH = {(x, y) for x in range(28, 31) for y in range(17, 21)} | {(29, 21), (30, 21)}     # the observatory and its sill
LOW = {(x, y) for x in range(31, 35) for y in range(19, 22)}                              # the furnace's ledge
COALS = {(x, y) for x in range(35, 39) for y in range(20, 22)}
HEARTH = {(x, y) for x in range(39, 43) for y in range(19, 23)}
BEAM = {(x, y) for x in (30, 31) for y in range(22, 26)}
HUB = {(x, y) for x in range(27, 35) for y in range(26, 36)}
VAULT_HALL = {(x, y) for x in range(31, 37) for y in (40, 41)}           # laid +x off the landing
ACROSS = {(x, y) for x in range(38, 42) for y in range(40, 49)} | {(37, y) for y in range(46, 49)}
CELLAR = {(x, y) for x in range(43, 46) for y in range(28, 34)}
WALK = {(x, y) for x in (41, 42) for y in range(23, 35)}
GALLERY = {(x, y) for x in range(19, 25) for y in range(12, 18)} | {(x, y) for x in (19, 20) for y in range(18, 21)}


def play_compile(path):
    held = B.PIC_NOPLAN
    B.PIC_NOPLAN = True
    try:
        return BP.compile_play(open(path).read(), os.path.basename(path))
    finally:
        B.PIC_NOPLAN = held


def ball(c, wx, wy, n=0, mat=RUBBER, ch=0, fst=None):
    """a ball at rest on a tile's centre at phase n, the channels `ch` open"""
    p = B.Physics(c, play=True)
    if mat != RUBBER:
        p._setmat(mat)
    sb = p.fsl[p._fk[B.GT_KP]] if B.GT_KP in p._fk else None
    if sb is not None and ch:
        sb[0] = ch
        for i in range(len(B.GT_CHANNELS)):
            if ch >> i & 1:
                sb[2 + i] = B.GT_AFR - 1
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    if fst is not None:                                 # a plate's pose carried over (the beam REMEMBERS)
        p.fst[:] = fst
    p.poke(wx, wy)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def zu(p):
    return p.gz / 2048.0


def chans(p):
    return p.fsl[p._fk[B.GT_KP]][0] if B.GT_KP in p._fk else 0


def run(p, keys, n, stop=None):
    """n steps of `keys` (a key byte, or f(p, i)) -> ('FELL' | 'GOAL' | 'stop' | 'end', the step)"""
    nf = p.nfall
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL", i
        if p.goal:
            return "GOAL", i
        if stop and stop(p):
            return "stop", i
    return "end", n


def rest(p, n=500):
    """let go: steps until the ball is still on the ground (or falls, or is in a goal)"""
    last, still = None, 0
    for i in range(n):
        nf = p.nfall
        p.step(0)
        if p.goal:
            return "GOAL"
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL"
        s = (p.gx >> 8, p.gy >> 8, p.air)
        still = still + 1 if s == last else 0
        last = s
        if still > 12 and not p.air:
            return "rest"
    return "moving"


def spans(ds, per=256):
    s = sorted(ds)
    if not s:
        return "none"
    step = min(b - a for a, b in zip(s, s[1:])) if len(s) > 1 else 1
    out, a, prev = [], s[0], s[0]
    for d in s[1:] + [None]:
        if d is None or d != prev + step:
            out.append((a, prev))
            a = d
        prev = d
    return ", ".join("%d - %d" % ab for ab in out)


class Course:
    def __init__(self, path):
        self.path = path
        self.c = c = play_compile(path)
        self.rm = rm = B.rec_map(c.tiles)
        self.start = tuple(c.src.start[0])
        pr = c.props
        self.flags = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}
                            - {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK})
        self.goals = {k[:2]: t.exit for k, t in rm.items() if t.kind == B.KIND_GOAL}


# ---- the sections --------------------------------------------------------------------------------------------
def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s from a play's first step" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i = run(p, k, 660)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, cell(p)) if r == "FELL" else
                              "%s at %s, z %.2f, %s" % (r, cell(p), zu(p), B.MAT_NAMES[p.mat])))


def scale_one(c, mat, x, y0, keys, n=420):
    """a ball of `mat` from rest on (x, y0) under `keys`: where it gets to first - 'HIGH' (on the observatory's
    floor), 'LOW' (on the furnace's ledge), 'FELL', or 'hub'/'beam' (where it is at the end)"""
    p = ball(c, x, y0, mat=mat)
    nf = p.nfall
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL", B.MAT_NAMES[p.mat]
        k = cell(p)
        if not p.air and k in HIGH and zu(p) > 7.2:
            return "HIGH", B.MAT_NAMES[p.mat]
        if not p.air and (k in LOW or k in COALS) and zu(p) < 6.5:
            return "LOW", B.MAT_NAMES[p.mat]
    k = cell(p)
    return ("beam" if k in BEAM else "hub" if k in HUB else "at %s" % (k,)), B.MAT_NAMES[p.mat]


def _scales(a):
    path, mat, x, y0, kind, t = a
    L = _scales.L if getattr(_scales, "L", None) is not None and _scales.L.path == path else Course(path)
    _scales.L = L
    if kind == "hold":
        keys = MY
    elif kind == "hop":
        keys = (lambda p, i, t=t: MY | (K_HOP if i == t else 0))
    elif kind == "let":                                 # the pair -y for t steps, then let go
        keys = (lambda p, i, t=t: MY if i < t else 0)
    elif kind == "boost":                               # a Hop at t, Space again in the flight (the armed boost)
        keys = (lambda p, i, t=t: MY | (K_HOP if i in (t, t + 10) else 0))
    elif kind == "U":
        keys = K_U
    else:
        keys = K_R
    return (mat, x, y0, kind, t), scale_one(L.c, mat, x, y0, keys)


def m_scales(L):
    """THE GREAT SCALES, strict: every ball up each lane from every run-up, the pair held; the pair with a Hop at
    every step of the first 2 s; the pair let go at every step; the one arrows.  Which ball reaches which side"""
    jobs = []
    for mat in MATS:
        for x in (30, 31):
            pad = (30, 32) if x == 30 else (31, 31)
            ys = [y for y in range(26, 36) if mat == (GLASS if x == 30 else STEEL) or y < pad[1]]
            for y0 in ys:
                jobs.append((L.path, mat, x, y0, "hold", 0))
                jobs.append((L.path, mat, x, y0, "U", 0))
                jobs.append((L.path, mat, x, y0, "R", 0))
                for t in range(0, 110, 2):
                    jobs.append((L.path, mat, x, y0, "hop", t))
                for t in range(0, 110, 4):
                    jobs.append((L.path, mat, x, y0, "boost", t))
                for t in range(4, 110, 3):
                    jobs.append((L.path, mat, x, y0, "let", t))
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_scales, jobs, chunksize=16)
    tab = collections.defaultdict(collections.Counter)
    where = collections.defaultdict(list)
    for (mat, x, y0, kind, t), (out, endmat) in res:
        tab[(B.MAT_NAMES[mat], x)][out] += 1
        if out in ("HIGH", "LOW"):
            where[(B.MAT_NAMES[mat], x, out)].append((y0, kind, t, endmat))
    print("THE GREAT SCALES: %d runs (each ball from rest on each lane's run-up tiles; the pair -y held, with a Hop "
          "at each step of 0 - 2 s, let go at each step of 0 - 2 s, and the one arrows U and R)" % len(res))
    for k in sorted(tab):
        print("   %-6s lane x %d: %s" % (k[0], k[1], dict(tab[k])))
    for k in sorted(where):
        v = where[k]
        print("   %s on lane %d reaches %s %d times, e.g. %s" % (k[0], k[1], k[2], len(v), v[:6]))


def _steps(a):
    path, fst, mat, sx, t1, t2 = a
    L = _steps.L if getattr(_steps, "L", None) is not None and _steps.L.path == path else Course(path)
    _steps.L = L
    p = ball(L.c, sx, 26, mat=mat, fst=bytes(fst))
    nf, ph, i0 = p.nfall, 0, 0
    for i in range(500):
        k = (MX, MY, PX, 0)[ph]
        if ph == 0 and i - i0 == t1 or ph == 1 and i - i0 == t2:
            k |= K_HOP
        p.step(k)
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL in phase %d" % ph
        g = not p.air
        if ph == 0 and g and cell(p) == (29, 26) and zu(p) > 6.4:
            ph, i0 = 1, i
        elif ph == 1 and g and cell(p) == (29, 24) and zu(p) > 6.9:
            ph, i0 = 2, i
        elif ph == 2 and g and cell(p) in BEAM:
            ph, i0 = 3, i
        elif ph == 3 and i - i0 > 80:
            return "LEVELLED" if p.fst[1] == 0 else "on the beam, pose %d" % p.fst[1]
    return "stuck in phase %d" % ph


def m_steps(L):
    """the BRASS STEPS: steel tips the beam (the right lane); then a ball from rest on the causeway climbs the two
    steps (-x with a Hop at t1, -y with a Hop at t2) and rolls +x onto the raised arm: does the beam level again?"""
    c = L.c
    p = ball(c, 31, 28, mat=STEEL)
    r, i = run(p, MY, 200, stop=lambda p: cell(p) in LOW and not p.air)
    print("THE BRASS STEPS: steel up the right lane from (31, 28): %s at %s in %.1f s; the beam's pose %d (2: tipped)"
          % (r, cell(p), i / SEC, p.fst[1]))
    ts = [999] + list(range(0, 40, 3))
    jobs = [(L.path, bytes(p.fst), mat, 30, t1, t2) for mat in MATS for t1 in ts for t2 in ts]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_steps, jobs, chunksize=16)
    tab = collections.defaultdict(collections.Counter)
    ok = collections.defaultdict(list)
    for j, r in zip(jobs, res):
        tab[B.MAT_NAMES[j[2]]][r] += 1
        if r == "LEVELLED":
            ok[B.MAT_NAMES[j[2]]].append((j[4], j[5]))
    for m in sorted(tab):
        print("   %-6s from (30, 26), no Hop or a Hop at t1, t2 in 0 - 0.7 s: %s; e.g. %s (999: no Hop)" % (m, dict(tab[m]), ok[m][:4]))


ZH = 6


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    for name, br in (("the Philosopher's Stone", None), ("the gold", "GOLD")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        hops, mats = [], []
        for i, k in enumerate(r["keys"]):
            n, m = p.nhop, p.mat
            p.step(k)
            if p.nhop > n:
                hops.append("%.1f s at %s" % (i / SEC, cell(p)))
            if p.mat != m:
                mats.append("%.1f s %s" % (i / SEC, B.MAT_NAMES[p.mat]))
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, ball %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))
        print("   its Hops: %s; its balls: %s" % ("; ".join(hops) or "none", "; ".join(mats) or "none"))


def size(path):
    c = B.compile_course(open(path).read(), fname=os.path.basename(path))
    m = c.model
    i8 = B.one_part_len(m, 8)
    i4 = B.one_part_len(m, 4)
    song = len(m.get("song") or b"")
    sh = c.sstored or [c.stored]
    print("the part %d (RAM, as written); the 4-byte form %d; the 8-byte identity form %d; the song in the model %d "
          "bytes; %d blocks, %d masks, %d records; LZ4 %d" % (len(c.cga), i4, i8, song, len(c.blocks), len(c.masks),
                                                            len(c.records), sum(B.packed_len(x, "lz4") for x in sh)))
    print("the binding size (SPEC.md 141.30.4.1): the 8-byte identity form %d + the song's stored bytes %d = %d of 65,024 "
          "(%d to spare)" % (i8, SONG, i8 + SONG, 65024 - i8 - SONG) if not song else
          "the binding size: the 8-byte identity form %d, the song in it: %d to spare" % (i8, 65024 - i8))
    print("nooc_idle %s" % sorted(getattr(c, "nooc_idle", ()) or ()))
    return c


def song_stored():
    """the song's stored bytes, as bbmusic packs it"""
    import bbmusic as BM
    _snd, parts, _bank, songs = BM.load_parts()
    return [len(sp) for s, sp in zip(songs, parts) if os.path.basename(s.path) == "alchemist.bmu"][0]


def gold(path, out):
    """the branch GOLD's run (the tool's own search over its way points) as a demo log for `--guide`; refused
    unless it ends at exit 1"""
    c = B.compile_course(open(path).read(), fname=os.path.basename(path))
    r = B.autopilot_run(c, "GOLD")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal or p.exit != 1:
        sys.exit("measure.py: the branch GOLD does not end at exit 1 (%s, exit %s)" % (
            r["reason"] or "a goal", p.exit if p.goal else "-"))
    fn = os.path.join(out, "BZD%s-GOLD.BIN" % c.name)
    with open(fn, "wb") as f:
        f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
    print("%s: %d steps (%.1f s), exit %d, %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                        p.exit, p.nfall, p.nhop, p.nckpt))


# ---- a strict gate: every ball from every tile before it, every key, with a Hop (and a boost) at every step ----
def _gate(a):
    path, mat, start, target, key, t, mode, ch, n, zmin, phase = a
    L = _gate.L if getattr(_gate, "L", None) is not None and _gate.L.path == path else Course(path)
    _gate.L = L
    p = ball(L.c, *start, mat=mat, ch=ch, n=phase)
    nf = p.nfall
    for i in range(n):
        k = key
        if mode == "hop" and i == t:
            k |= K_HOP
        elif mode == "boost" and i in (t, t + 10):
            k |= K_HOP
        elif mode == "let" and i >= t:
            k = 0
        p.step(k)
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL"
        if not p.air and cell(p) in target and zu(p) >= zmin and p.mat == mat:
            return "THROUGH"
        if p.goal:
            return "GOAL"
    return "short"


def gate(L, name, starts, target, keys=None, mats=MATS, ts=range(0, 120, 3), n=500, ch=0, zmin=-99, phases=(0,)):
    jobs = []
    for mat in mats:
        for s in starts:
            for key in (keys or ALL8):
                for ph in phases:
                    jobs.append((L.path, mat, s, target, key, 0, "hold", ch, n, zmin, ph))
                    for t in ts:
                        for mode in ("hop", "boost", "let"):
                            jobs.append((L.path, mat, s, target, key, t, mode, ch, n, zmin, ph))
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_gate, jobs, chunksize=16)
    tab = collections.defaultdict(collections.Counter)
    eg = {}
    for j, r in zip(jobs, res):
        tab[B.MAT_NAMES[j[1]]][r] += 1
        if r == "THROUGH":
            eg.setdefault(B.MAT_NAMES[j[1]], (j[2], NAMES[j[4]], j[6], j[5], j[10]))
    print("%s: %d runs (each ball from rest on %d tiles, each of 8 keys held, with a Hop, a Hop and a boost, or let go, "
          "at every 3rd step of the first 2.2 s; %d phase(s))" % (name, len(jobs), len(starts), len(phases)))
    for m in sorted(tab):
        print("   %-6s %s%s" % (m, dict(tab[m]), "   e.g. %s" % (eg[m],) if m in eg else ""))
    return tab


def m_furnace(L):
    """the COALS: from the low ledge, only steel reaches the hearth"""
    gate(L, "THE COALS (the low ledge -> the hearth)", sorted(LOW), HEARTH, keys=[PX, K_R, K_D, PX | 0])


def m_lens(L):
    """the LENS and the UPDRAFT: from the observatory's floor, only glass reaches the gallery"""
    obs = sorted(k for k in HIGH if k[1] <= 20)
    gal = GALLERY
    gate(L, "THE LENS AND THE UPDRAFT (the observatory -> the gallery)", obs, gal, keys=[MX, K_L, K_U, MY],
         zmin=9.5)


def _turn(a):
    """a ball from rest: key k1 held for t steps, then k2 held (the updraft's line: in -x along the lens, then -y)"""
    path, mat, start, target, k1, t, k2, n, zmin = a
    L = _gate.L if getattr(_gate, "L", None) is not None and _gate.L.path == path else Course(path)
    _gate.L = L
    p = ball(L.c, *start, mat=mat)
    nf = p.nfall
    for i in range(n):
        p.step(k1 if i < t else k2)
        if p.nfall != nf or p.mst == B.ST_SHATTER:
            return "FELL"
        if not p.air and cell(p) in target and zu(p) >= zmin and p.mat == mat:
            return "THROUGH"
    return "short"


def m_updraft(L):
    """the UPDRAFT as it is played: in along the lens (-x, or up the screen), then over to the gallery (-y): only glass
    rises.  Each ball from rest on the lens's mouth, the first key held 0 - 3.9 s, then the second"""
    starts = [(28, 18), (28, 19), (29, 18), (29, 19)]
    jobs = [(L.path, mat, s, GALLERY, k1, t, k2, 600, 9.5) for mat in MATS for s in starts for k1 in (MX, K_U, K_L)
            for k2 in (MY, K_U, K_R, 0) for t in range(0, 216, 6)]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_turn, jobs, chunksize=16)
    tab = collections.defaultdict(collections.Counter)
    eg = {}
    for j, r in zip(jobs, res):
        tab[B.MAT_NAMES[j[1]]][r] += 1
        if r == "THROUGH":
            eg.setdefault(B.MAT_NAMES[j[1]], (j[2], NAMES[j[4]], j[5], NAMES[j[6]]))
    print("THE UPDRAFT AS PLAYED (the lens's mouth -> the gallery, %d runs: each ball from rest on 4 tiles, -x, U or L "
          "held 0 - 3.9 s, then -y, U, R or nothing)" % len(jobs))
    for m in sorted(tab):
        print("   %-6s %s%s" % (m, dict(tab[m]), "   e.g. %s" % (eg[m],) if m in eg else ""))


def m_vault(L):
    """the VAULT, one answer to a ball: the DROP into the hall (glass shatters), the retorts' pop-up spikes, the GAP
    (rubber's Hop)"""
    ch = CH["ring"] | CH["plus"]
    # (the hall runs +x off the landing: x 31 - 36, the retorts x 32 - 34, the gap x 37, the ledge x 38 - 39)
    gate(L, "THE RETORTS (the hall's top -> past the pop-up spikes, every 8th phase)", [(31, 40), (31, 41)],
         {(x, y) for x in (35, 36) for y in (40, 41)}, keys=[PX, K_R, K_D], ts=range(0, 60, 6), ch=ch,
         phases=tuple(range(0, 128, 8)), n=300)
    gate(L, "THE GAP (the hall's last rows -> across)", [(x, y) for x in (35, 36) for y in (40, 41)], ACROSS,
         keys=[PX, K_R, K_D], ts=range(0, 120, 2), ch=ch)
    gate(L, "THE GAP from the hall's top, the pair +x through the retorts at every 4th phase",
         [(31, 40), (31, 41)], ACROSS, keys=[PX], ts=range(20, 160, 3), ch=ch, phases=tuple(range(0, 128, 4)),
         n=320)


def m_walk(L):
    """the LODESTONE WALK: steel down the walk past the magnets, each lane, every key - the plate or the cellar"""
    c = L.c
    out = collections.Counter()
    for x in (41, 42):
        for y0 in (25, 26, 27):
            for key in (PY, K_L, K_D, PY):
                p = ball(c, x, y0, mat=STEEL)
                nf = p.nfall
                r = "short"
                for i in range(600):
                    p.step(key)
                    if p.nfall != nf:
                        r = "FELL from %s" % (cell(p),)
                        break
                    if p.goal:
                        r = "GOAL %d" % p.exit
                        break
                    if chans(p) & CH["plus"]:
                        r = "the PLATE"
                        break
                out[(x, y0, NAMES[key], r)] += 1
    print("THE LODESTONE WALK (steel, magnets strength %s): from rest, each key held" % MAG)
    for k in sorted(out):
        print("   lane x %d from y %d, %-3s held: %s" % (k[0], k[1], k[2], k[3]))


MAG = "24"
SONG = 1065


def _held(a):
    path, k, phases, chs, mat = a
    L = _held.L if getattr(_held, "L", None) is not None and _held.L.path == path else Course(path)
    _held.L = L
    out = []
    for key in ALL8:
        for d in phases:
            for ch in chs:
                p = ball(L.c, *k, n=d, ch=ch, mat=mat)
                last, edge, was_air = k, k, False
                nf = p.nfall
                r = "end"
                for i in range(440):
                    p.step(key)
                    if p.air and not was_air:
                        edge = last
                    was_air = p.air
                    if not p.air:
                        last = cell(p)
                    if p.nfall != nf:
                        r = "FELL"
                        last = edge
                        break
                    if p.goal:
                        r = "GOAL"
                        break
                out.append((key, r, last, cell(p)))
    return k, mat, out


STEEL_TILES = LOW | COALS | HEARTH | WALK | CELLAR | {(41, 23), (42, 23), (41, 24), (42, 24)}
GLASS_TILES = HIGH | GALLERY | {(x, y) for x in range(23, 28) for y in range(18, 21)}


def m_held(L):
    """every arrow from rest on every tile: rubber everywhere (no channel, and both); steel on the furnace's tiles,
    glass on the observatory's"""
    phases, chs = (0, 64), (0, CH["ring"] | CH["plus"])
    cells = [k for k in L.stand if k not in L.goals]
    jobs = [(L.path, k, phases, chs, RUBBER) for k in cells]
    jobs += [(L.path, k, phases, (CH["plus"],), STEEL) for k in cells if k in STEEL_TILES]
    jobs += [(L.path, k, phases, (0,), GLASS) for k in cells if k in GLASS_TILES]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_held, jobs, chunksize=4)
    off = {m: collections.Counter() for m in MATS}
    stuck, n = [], 0
    for k, mat, out in res:
        n += len(out)
        if all(r == "end" and at == k for _key, r, _last, at in out):
            stuck.append((k, B.MAT_NAMES[mat]))
        for _key, r, last, _at in out:
            if r == "FELL":
                off[mat][last] += 1
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each of 8 keys held 8 s from 2 phases (rubber with no channel "
          "and with both; steel on the furnace's %d tiles, glass on the observatory's %d): %d runs; tiles no key "
          "leaves: %s" % (len(cells), sum(1 for k in cells if k in STEEL_TILES), sum(1 for k in cells if k in GLASS_TILES),
                          n, stuck or "none"))
    for mat in MATS:
        print("   %s: %d falls off %d tiles: %s" % (B.MAT_NAMES[mat], sum(off[mat].values()), len(off[mat]),
                                                 " ".join("%s%s:%d" % (k[0], k[1], v) for k, v in sorted(off[mat].items()))))


def camdither(path, logs):
    """THE DITHER MAP on this course's own runs (the whole-list --camcheck is the lead's): each log, both cards,
    the guide's taps -> the samples and how many reverse (spine/measure.py's)"""
    c = B.compile_course(open(path).read(), fname=path)
    for fn in logs:
        log = open(fn, "rb").read()
        for herc in (False, True):
            out = B.cam_dither(c, herc, log=log)
            print("%s, %s: %s" % (os.path.basename(fn), "Hercules" if herc else "CGA", "; ".join(
                "tap %d: %d samples, %d reverse" % (t, len(v), sum(1 for q in v if q[2] > q[3]))
                for t, v in sorted(out.items()))))


def vis(path, logs):
    """VISIBILITY on the RECORDED runs (btop/art.py's call): the ball hidden, and each mark, on each log"""
    c = B.compile_course(open(path).read(), fname=path)
    for fn in logs:
        lines, _summary = B.visibility(c, demo=open(fn, "rb").read())
        print("%s:" % os.path.basename(fn))
        for ln in lines:
            print("    %s" % ln.strip())


SECTIONS = collections.OrderedDict((("start", m_start), ("scales", m_scales), ("steps", m_steps), ("furnace", m_furnace), ("lens", m_lens), ("updraft", m_updraft), ("vault", m_vault), ("walk", m_walk), ("held", m_held),
                                    ("exits", m_exits)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--gold":
            args = [x for x in args if x != sys.argv[i + 1]]
            return gold(args[0] if args else DEFAULT, sys.argv[i + 1])
    if "--dither" in sys.argv or "--vis" in sys.argv:
        logs = [x for x in args if x.upper().endswith(".BIN")]
        path = ([x for x in args if x not in logs] or [DEFAULT])[0]
        return (camdither if "--dither" in sys.argv else vis)(path, logs)
    path = args[0] if args else DEFAULT
    if "--size" in sys.argv:
        global SONG
        try:
            SONG = song_stored()
        except Exception as e:                          # (the song agent's report: 1,065 bytes)
            print("measure.py: the song's size not read (%s); 1,065 from alch-song-report.md" % e)
            SONG = 1065
        return size(path)
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
