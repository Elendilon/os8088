#!/usr/bin/env python3
"""BONANZA: recorded demos on the disk - W, L, R, D, V and the double-click (SPEC.md 141.14.7, 141.14.14 bonanzademo).

    make bonanzadisk && python3 tests/bonanza_demo.py [--adapter cga|herc|both] [--leg NAME ...]
    python3 tests/bonanza_demo.py --red NAME        (a red arm, below)
    python3 tests/bonanza_demo.py --check           (the host half: the hostile set built and each file's
                                                     refusal or notice decided by bbcourse.check_user_log; the reds)

On MartyPC's CGA and Hercules, ONE BOOT A CARD, BONANZA on a disk the row builds (the
shipped build/bonanza.o88, SYSTEM\\APPDATA, and a folder HOSTILE of files the HOST
wrote), the autopilot driving the play (bz_apilot, tests/bonanza_game.py).  Every log is MADE FROM THE
MODEL on TQUIK, the test course whose goal is 165 autopilot steps (3.0 s) from its start (SPEC.md 141.54,
found by NAME), never a prototype course's or demo's; the shipped demos are ROLL's and HOP's alone:

  save     a free play of TQUIK by the autopilot, then W through the Save dialog
           (os88ui's chooser verbs) into ANOTHER folder (SYSTEM) as QUIKA.BZR:
           the file read back off the floppy on the host equals bz_rlog's bytes,
           which equal the model's log of that play (bbcourse.encode_log); then
           F plays TQUIK again - the dialog moved the instance, so the play's
           fetches must go HOME first (141.14.7.6: `nohome`'s check)
  load     the log overwritten (another TQUIK log poked in), L of SYSTEM\\QUIKA.BZR:
           bz_rlog the file's bytes again, the face's log line its name
           (bz_lsv 2, bz_lfn); R to the model's end state (bbcourse.replay_log);
           D: the RESULTS page (bz_page, bz_res) and its measured frames those
           its replay presented (bz_rframes = bz_frames at its end)
  ship     V of the SHIPPED demos, ROLL's and HOP's ([bz_vk] poked to each one's row): each
           BZD<NAME>.BIN in bz_rlog byte for byte, D'd to its recorded end equal
           to the model's replay of it (nstep, the position, the velocities,
           the falls, and bz_nboost); each carries its course's identity (SPEC.md 141.15.10.5)
  wave4    (wave 5b, SPEC.md 141.15.7; 141.14.7.8) a TQUIK log whose +14 identity is not TQUIK's (ANOTHER
           BUILD's: the identity XOR W4_XOR) put in the log and R pressed: it PLAYS
           ([bz_err] 0, the bracket up) to the model's end - a log of another
           build is tried, not refused (the owner, 2026-11-29)
  hostile  THE HOSTILE SET (141.14.7.2), each through L's Open dialog: an
           extension not BZR, 15 bytes, 4,097 bytes, a bad magic, K = BZ_NCRS,
           material 3, +6 bit 3, N = 0, a length one byte off 16 + 2N, a TILT log
           one off 16 + 3N, steps one off the sum, a count of 0, a key byte with
           bit 7, a tilt nibble of 9 - each REFUSED with its toast (`Not a Bonanza
           demo` for the first three, `Damaged demo file` for the rest), bz_rlog
           unchanged byte for byte, no part row fetched, the instance's claims as
           before (tools/heapmap.py), and for the first three bz_lfile NEVER
           ENTERED - so no claim and no OSAPI_FILE_READ (breakpoints on bz_lfile
           and its read).  And the NOTICED set (SPEC.md 141.14.7.8): an identity
           of another build (the wave4 leg's log), +7 another physics, +7 = A0h
           (5b's BZ_PHYSV), 00h and 25h (wave 6's) - each LOADED with the toast
           `Demo from another build`, bz_rlog the file's bytes, no part row
           fetched, the claims as before
  dclick   with the window closed, a DOUBLE-CLICK on SYSTEM\\QUIKA.BZR in the
           Disk window opens BONANZA with it loaded (bz_rlog, bz_lsv 2, bz_lfn),
           and R after it fetches TQUIK from home and replays to the model's end;
           then the double-click legs of the set, each a new instance: 4,097
           bytes refused by FERR_BIG before any data (`Not a Bonanza demo`, the
           read's capacity 4,096), 15 bytes (`Not a Bonanza demo`), a bad
           magic (`Damaged demo file`) - no log held, no part fetched, the
           instance's claims those of a plain open; and another build's log
           (H08) LOADED with `Demo from another build` (SPEC.md 141.14.7.8)

--red NAME builds a broken package in a temporary directory (never build/) and
PASSES only if the row FAILS - at its own check:
  nosum      the step-sum check removed: the off-by-one file is accepted (hostile)
  readfirst  the size refused after the read: the 4,097-byte file reaches bz_lfile's read
  stageleak  the staging claim not freed on a refusal (hostile's claims)
  inplace    the checks run on what is already in bz_rlog: a refused file damages the log
  nohome     bz_home does not go home: the play after W cannot read its parts (save)
  argsize    the double-click reads at a capacity of 64KB: the 4,097-byte file is read
"""
import argparse
import os
import re
import struct
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import os88marty as M          # noqa: E402
import os88ui                  # noqa: E402
import os88flush               # noqa: E402
import bbcourse as BB          # noqa: E402
import bonanza_ring as R       # noqa: E402
import bonanza_exit as X       # noqa: E402
import bonanza_game as GM      # noqa: E402

LEGS = ("save", "load", "ship", "wave4", "hostile", "dclick")
SAVENAME = "QUIKA.BZR"
SHIPPED = ("roll", "hop")       # the shipped courses, whose shipped demos the ship leg runs
W4_XOR = 0x5A5A                 # ANOTHER BUILD's identity: TQUIK's XOR this (a wave 4 build stamped its courses
                                # with identities a later RAM form moved, SPEC.md 141.15.7 - any other value is one)
PHYSV_5B = 0xA0                 # wave 5b's BZ_PHYSV (SPEC.md 141.16.9: PHYSV_SHIPPED's last before wave 6)
PHYSV_6 = 0x25                  # wave 6's BZ_PHYSV, the owner's gate-1 playtest (SPEC.md 141.17.7: PHYSV_SHIPPED's
                                # last before wave 6b)


def quik():
    """TQUIK's K, by its NAME (SPEC.md 141.54: the test course every log here is made on)"""
    return R.CRS_K["tquik"]


def w4_ident():
    """the identity ANOTHER BUILD stamped on TQUIK (TQUIK's own XOR W4_XOR)"""
    return R.course_k(quik()).ident ^ W4_XOR


def wave4_log():
    """TQUIK's log (the model's autopilot play) AS ANOTHER BUILD WROTE IT: its +14 identity not TQUIK's
    (w4_ident) - the runs the same, only `ident` changed (SPEC.md 141.15.7)"""
    k = quik()
    return R.make_log(GM.auto_keys(k), k, R.course_k(k).ball, ident=w4_ident())


def toasts():
    """the package's own toast strings, read from bonanza.asm's TOASTSTRs"""
    t = open(os.path.join(ROOT, "apps", "bonanza", "bonanza.asm")).read()
    return {n: s for n, s in re.findall(r"^TOASTSTR (bz_t_\w+), ['\"](.*)['\"]\s*$", t, re.M)}


def quik_log():
    """TQUIK's log MADE FROM THE MODEL: the autopilot's play to its goal (bonanza_game.auto_keys)"""
    k = quik()
    return R.make_log(GM.auto_keys(k), k, R.course_k(k).ball)


def other_log():
    """a second, different TQUIK log (the load leg's: overwritten by L): 30 steps of no key"""
    return R.make_log([0] * 30, quik(), R.course_k(quik()).ball)


def tilt_log():
    """a valid TILT log of TQUIK (141.14.8.3): 40 steps, its caps changing"""
    k = quik()
    keys = [BB.K_R] * 20 + [BB.K_D] * 20
    tilts = [0x80 + (i // 5) for i in range(20)] + [0x08 + 0x10 * (i // 5) for i in range(20)]
    return BB.encode_log(keys, course=k, mat=R.course_k(k).ball, ident=R.course_k(k).ident, tilts=tilts)


def hostile_set():
    """[(file name, bytes, the toast's label, (the refusal, the notice) bbcourse.check_user_log decides,
    first-three)] - SPEC.md 141.14.14's set; toast bz_t_other is a NOTICED file, LOADED (SPEC.md 141.14.7.8)"""
    good = bytearray(quik_log())
    tl = bytearray(tilt_log())
    out = [("H01.BZX", bytes(good), "bz_t_notbzr", None, True),
           ("H02.BZR", bytes(good[:15]), "bz_t_notbzr", 1, True),
           ("H03.BZR", bytes(good) + bytes(4097 - len(good)), "bz_t_notbzr", 1, True)]

    def mut(name, f, toast="bz_t_dmg", base=good):
        b = bytearray(base)
        f(b)
        out.append((name, bytes(b), toast, None, False))
    mut("H04.BZR", lambda b: b.__setitem__(slice(0, 4), b"BZR2"))
    mut("H05.BZR", lambda b: b.__setitem__(4, GM.ncrs()))
    mut("H06.BZR", lambda b: b.__setitem__(5, 3))
    mut("H07.BZR", lambda b: b.__setitem__(6, b[6] | 8))
    out.append(("H08.BZR", wave4_log(), "bz_t_other", None, False))     # another BUILD's identity: TQUIK's
                                                                    # log with w4_ident (SPEC.md 141.15.13)
    mut("H09.BZR", lambda b: b.__setitem__(7, (BB.PHYSV ^ 0x5A) & 0xFF), "bz_t_other")
    # wave 6 (SPEC.md 141.16.14): THIS build's log with +7 5b's BZ_PHYSV (A0h) and the unset 00h - a real 5b log
    # of a course whose identity moved fails check 4 first (141.16.9), so it cannot be this case
    # wave 6b (SPEC.md 141.17.10): and +7 = 25h, wave 6's - a log the owner saved from round 1's disk
    for nm, v in (("H17.BZR", PHYSV_5B), ("H18.BZR", 0x00), ("H19.BZR", PHYSV_6)):
        assert v != BB.PHYSV, "BZ_PHYSV %02Xh is an earlier physics' value" % v
        mut(nm, lambda b, v=v: b.__setitem__(7, v), "bz_t_other")

    def n0(b):
        struct.pack_into("<H", b, 12, 0)
        del b[16:]
    mut("H10.BZR", n0)
    mut("H11.BZR", lambda b: b.append(0))
    mut("H12.BZR", lambda b: b.append(0), base=tl)
    mut("H13.BZR", lambda b: struct.pack_into("<I", b, 8, struct.unpack_from("<I", b, 8)[0] + 1))
    def c0(b):                                                      # the first run's count 0, the
        struct.pack_into("<I", b, 8, struct.unpack_from("<I", b, 8)[0] - b[17])   # steps still its sum
        b[17] = 0
    mut("H14.BZR", c0)
    mut("H15.BZR", lambda b: b.__setitem__(16, b[16] | 0x80))       # the first run's key byte
    mut("H16.BZR", lambda b: b.__setitem__(17, 0x89), base=tl)      # the first run's tilt byte, y cap 9
    ids = [R.course_k(i).ident for i in range(GM.ncrs())]
    res = []
    for name, raw, toast, _c, first in out:
        chk = BB.check_user_log(raw, GM.ncrs(), ids)
        res.append((name, raw, toast, chk, first))
    return res


def check_set():
    """-> failure lines: every hostile file refused by the model's checks (but
    the extension, refused by its name), in the toast the guest must give;
    every NOTICED file accepted by them with its notice (SPEC.md 141.14.7.8)"""
    bad = []
    for name, raw, toast, chk, first in hostile_set():
        why = "its extension" if name.endswith(".BZX") else chk
        print("bonanza_demo hostile %s %4d bytes: %s -> %s" % (name, len(raw), why, toasts()[toast]))
        if name.endswith(".BZX"):
            continue
        ref, note = chk
        if toast == "bz_t_other":
            if ref is not None or note is None:
                bad.append("hostile %s: bbcourse.check_user_log %s, not accepted with a notice" % (
                    name, "refuses it (%s)" % (ref,) if ref else "gives no notice"))
        elif ref is None:
            bad.append("hostile %s: bbcourse.check_user_log ACCEPTS it" % name)
    dks = R.demo_ks()
    for n in SHIPPED:                           # the ship leg's demos: the shipped courses' own
        if R.CRS_K[n] not in dks:
            bad.append("ship: %s has no shipped demo in this build (bzdemo.lst)" % n.upper())
    if GM.auto_steps(quik())[0] is None:
        bad.append("TQUIK: the model's autopilot does not reach the goal (every log here is its play)")
    ids = [R.course_k(i).ident for i in range(GM.ncrs())]
    if w4_ident() in ids:
        bad.append("wave4: another build's identity %04Xh is a course's of this build" % w4_ident())
    if BB.check_log(wave4_log(), GM.ncrs(), ids) is None:
        bad.append("wave4: the BUILD's strict check accepts another build's log (a shipped demo must match)")
    for nm, lg in (("TQUIK's autopilot", quik_log()), ("TQUIK's TILT", tilt_log())):
        if BB.check_log(lg, GM.ncrs(), ids) is not None:
            bad.append("the base %s log is itself refused: %s" % (nm, BB.check_log(lg, GM.ncrs(), ids)))
    return bad


def fresh(g):
    """(part rows, claims) of the instance now, bonanza_exit's readers"""
    g.m.pause()
    r = (X.rows(g), X.claims(g))
    g.m.run()
    return r


def rows_fetched(base, now):
    title = X.title_rows() | {X.shell_row()}     # (the shell part is held on the desktop, SPEC.md 141.19.2)
    return [i for i, ((f0, _), (f1, _)) in enumerate(zip(base, now)) if i not in title and f1 & X.OP_FETCHED]


def end_state(g):
    """the guest's end state; wave 6 (SPEC.md 141.16.14): with bz_nboost"""
    return (g.d("bz_nstep"), g.d("bz_gx"), g.d("bz_gy"), g.sd("bz_gz"), g.s("bz_gvx"), g.s("bz_gvy"),
            g.s("bz_gvz"), g.w("bz_nfall")) + ((g.w("bz_nboost"),) if "bz_nboost" in g.sym else ())


def model_end(log, boost=True):
    k = log[4]
    p, _first = BB.replay_log(R.course_k(k), bytes(log))
    return (p.nstep, p.gx, p.gy, p.gz, p.gvx, p.gvy, p.gvz, p.nfall) + ((p.nboost,) if boost else ())


def pick(ui, path):
    """answer the chooser with PATH ('FOLDER/NAME'): the name where the chooser
    opened, else in the folder, else from the parent"""
    w = ui.chooser()
    folder, name = path.split("/")
    for spec in (name, path, "../" + path):
        try:
            for p in spec.split("/")[:-1]:
                ui.open(p, expect="nav", win=w)
            ui.entry(name, w)
            ui.open(name, expect=None, win=w)
            ui.chooser_gone()
            return
        except os88ui.UIError:
            continue
    raise os88ui.UIError("the chooser never showed %s" % path)


def leg_save(g, ui):
    fails = []
    m = g.m
    k = quik()
    GM.free_play(g, k, "TQUIK by the autopilot")
    want = quik_log()
    got = bytes(g.read_log(len(want)))
    if got != want:
        fails.append("save: TQUIK's play left a log that is not the model's (%d bytes)" % len(want))
    GM.guard(g)
    g.key("KeyW")
    ui.chooser_save(SAVENAME, folders=("SYSTEM",))
    ui.wait_toast(says=toasts()["bz_t_saved"])
    GM.motor_off(g)
    try:
        f = os88flush.Flush(marty=m).volume(1).read("SYSTEM/" + SAVENAME)
    except os88flush.FlushError as e:
        f = None
        fails.append("save: SYSTEM\\%s is not on the floppy: %s" % (SAVENAME, e))
    if f is not None and f != got:
        fails.append("save: the file read back off the floppy (%d bytes) is not bz_rlog's %d" % (len(f), len(got)))
    try:
        GM.free_play(g, k, "TQUIK after W (the fetch from home)")
        ok = bool(g.b("bz_goal"))
    except (AssertionError, M.MartyError) as e:  # (a refused launch: no bracket ever comes up -
        ok = False                               # until's own error, the `nohome` red's case)
        fails.append("save: the play after W did not run (%s): its parts were not read from home, toast %r" % (
            e, ui.toast()[0]))
    print("%s save: TQUIK's log the model's, W into SYSTEM, the file = bz_rlog, the play after W at home: %s" % (
        g.tag, "yes" if not fails and ok else "NO"), flush=True)
    return fails


def leg_load(g, ui):
    fails = []
    m = g.m
    want = quik_log()
    m.pause()
    g.write_log(other_log())
    m.run()
    GM.guard(g)
    g.key("KeyL")
    pick(ui, "SYSTEM/" + SAVENAME)
    M.until(m, lambda _: bytes(g.read_log(len(want))) == want, "L to load %s" % SAVENAME, guest=20)
    lfn = bytes(m.read(g.a("bz_lfn"), 13)).split(b"\0")[0].decode("latin-1")
    if g.b("bz_lsv") != 2 or lfn != SAVENAME:
        fails.append("load: the log line is kind %d naming %r, not 2 and %r" % (g.b("bz_lsv"), lfn, SAVENAME))
    g.key("KeyR")
    GM.bracket(g, "R of the loaded log")
    if end_state(g) != model_end(want):
        fails.append("load: R ended at %s, the model's replay at %s" % (end_state(g), model_end(want)))
    GM.guard(g)
    g.key("KeyD")
    GM.bracket(g, "D of the loaded log")
    fr, rfr = g.w("bz_frames"), g.w("bz_rframes")
    if g.b("bz_page") == 0 or not g.b("bz_res") or rfr != fr or end_state(g) != model_end(want):
        fails.append("load: D left page %d, bz_res %d, its results' frames %d against the replay's %d, end %s "
                     "(the model's %s)" % (g.b("bz_page"), g.b("bz_res"), rfr, fr, end_state(g), model_end(want)))
    print("%s load: L of %s, R and D to the model's end, D's RESULTS (%d frames): %s" % (
        g.tag, SAVENAME, rfr, "yes" if not fails else "NO"), flush=True)
    return fails


def leg_ship(g):
    fails = []
    m = g.m
    art = R.at("build/bonanza-art")
    m.pause()
    g.putb("bz_vk", 0)
    m.run()
    rep = []
    dks = R.demo_ks(art)                        # (V's cycle: the demo rows' order)
    for kd in [R.CRS_K[n] for n in SHIPPED]:    # the SHIPPED courses' demos alone
        demo = open(os.path.join(ROOT, art, R.demo_name(kd)), "rb").read()
        m.pause()
        g.putb("bz_vk", dks.index(kd))          # (the row V loads next)
        m.run()
        GM.guard(g)
        g.key("KeyV")
        M.until(m, lambda _: bytes(g.read_log(len(demo))) == demo,
                "V to load BZD%d.BIN" % kd, guest=20)
        GM.guard(g)
        g.key("KeyD")
        GM.bracket(g, "D of BZD%d.BIN" % kd, guest=200)
        got = end_state(g)
        want = model_end(demo, len(got) > 8)
        rep.append("BZD%d %d steps (identity %04Xh%s)" % (kd, got[0], BB.log_ident(demo),
                                                         ", %d boost(s)" % got[8] if len(got) > 8 else ""))
        if got != want:
            fails.append("ship: D of BZD%d.BIN ended at %s, the model's replay at %s" % (kd, got, want))
        if BB.log_ident(demo) != R.course_k(kd).ident:
            fails.append("ship: BZD%d.BIN carries identity %04Xh, its course's is %04Xh (SPEC.md 141.15.10.5)"
                         % (kd, BB.log_ident(demo), R.course_k(kd).ident))
    print("%s ship: %s, each D'd to the model's end: %s" % (g.tag, ", ".join(rep), "yes" if not fails else "NO"),
          flush=True)
    return fails


def leg_wave4(g):
    """WAVE 5B (SPEC.md 141.15.7), as 141.14.7.8 amends it: a TQUIK log as another build wrote it (w4_ident)
    put in the log and R pressed - it PLAYS ([bz_err] 0, the bracket up) and ends where the model's replay of
    its runs ends: a log of another build is tried, never refused (the owner, 2026-11-29).  -> failures"""
    m = g.m
    log = wave4_log()
    m.pause()
    g.write_log(log)
    m.run()
    GM.guard(g)
    g.key("KeyR")
    fails = []
    try:
        GM.bracket(g, "R of another build's log")
    except (AssertionError, M.MartyError) as e:
        fails.append("wave4: TQUIK's log with another build's identity %04Xh did not PLAY (%s, [bz_err] %d; "
                     "SPEC.md 141.14.7.8)" % (w4_ident(), e, g.b("bz_err")))
    if not fails and (g.b("bz_err") or end_state(g) != model_end(log)):
        fails.append("wave4: R of another build's log left [bz_err] %d, ended at %s, the model's replay at %s" % (
            g.b("bz_err"), end_state(g), model_end(log)))
    print("%s wave4: R of TQUIK's log as another build wrote it (identity %04Xh, TQUIK's %04Xh): %s" % (
        g.tag, w4_ident(), R.course("tquik").ident, "PLAYED to the model's end" if not fails else "NOT played"),
        flush=True)
    return fails


def leg_hostile(g, ui):
    fails = []
    m = g.m
    T = toasts()
    m.pause()
    g.write_log(quik_log())
    m.run()
    for name, raw, toast, _chk, first in hostile_set():
        base_rows, base_claims = fresh(g)
        m.pause()
        log0 = bytes(g.read_log())
        m.write(ui._S("toast_buf"), b"\0")
        m.run()
        with M.bp_trace(m, g.a("bz_lfile"), g.a("bz_lfile.read"), log=True) as tr:
            GM.guard(g)
            g.key("KeyL")
            pick(ui, "HOSTILE/" + name)
            try:
                txt = ui.wait_toast(says=T[toast])
            except Exception:
                txt = None
            M.guest_sleep(m, 0.3)
            nl = tr.count()
        rows_now, claims_now = fresh(g)
        m.pause()
        log1 = bytes(g.read_log())
        m.run()
        why = []
        if txt is None:
            why.append("no `%s` toast (it says %r)" % (T[toast], ui.toast()[0]))
        if toast == "bz_t_other":               # NOTICED (SPEC.md 141.14.7.8): loaded, and plays
            if log1[:len(raw)] != raw or g.b("bz_lsv") != 2:
                why.append("NOT LOADED (bz_lsv %d)" % g.b("bz_lsv"))
        elif log1 != log0:
            why.append("bz_rlog CHANGED")
        f = rows_fetched(base_rows, rows_now)
        if f:
            why.append("part row(s) %s fetched" % f)
        why += X.kit_held(g, rows_now)          # (SPEC.md 141.37.5: the kit held through a refused L)
        if claims_now != base_claims:
            why.append("the claims %s, before %s" % (claims_now, base_claims))
        if first and nl:
            why.append("bz_lfile (its claim and OSAPI_FILE_READ) reached %d time(s)" % nl)
        if why:
            fails.append("hostile %s (%d bytes): %s" % (name, len(raw), "; ".join(why)))
    print("%s hostile: %d files through L, each refused (or, another build's, loaded) with its toast, the "
          "rows and claims as before: %s" % (
        g.tag, len(hostile_set()), "yes" if not fails else "NO"), flush=True)
    return fails


def leg_dclick(ui, tag, sym, g):
    """the double-click: a good .BZR, then three of the set, each a new instance"""
    fails = []
    T = toasts()
    m = ui.m
    base_claims = None
    want = quik_log()
    hs = {n: r for n, r, _t, _c, _f in hostile_set()}
    cases = [("SYSTEM", SAVENAME, None)] + [("HOSTILE", n, t) for n, t in (
        ("H03.BZR", "bz_t_notbzr"), ("H02.BZR", "bz_t_notbzr"), ("H04.BZR", "bz_t_dmg"),
        ("H08.BZR", "bz_t_other"))]
    where = "B:/"
    for folder, name, toast in cases:
        ui.close(g.win)
        dw = R.disk_b(ui)
        if where != folder:
            if where != "B:/":
                ui.open("..", expect="nav", win=dw)
            ui.open(folder, expect="nav", win=dw)
            where = folder
        m.pause()
        m.write(ui._S("toast_buf"), b"\0")
        m.run()
        ui.open(name)
        g = R.Bz(ui, tag, sym, live=True)
        ui.settle()
        if toast:
            try:
                txt = ui.wait_toast(says=T[toast])
            except Exception:
                txt = None
        rows, claims = fresh(g)
        why = X.kit_held(g, rows)               # (SPEC.md 141.37.5: fetched at the open, whatever it was handed)
        if toast is None:
            if bytes(g.read_log(len(want))) != want or g.b("bz_lsv") != 2:
                why.append("the log is not %s's (bz_lsv %d)" % (name, g.b("bz_lsv")))
            base_claims = claims
            g.key("KeyR")
            GM.bracket(g, "R after the double-click")
            if end_state(g) != model_end(want):
                why.append("R after it ended at %s, the model's %s" % (end_state(g), model_end(want)))
        elif toast == "bz_t_other":             # NOTICED (SPEC.md 141.14.7.8): loaded with the toast
            if txt is None:
                why.append("no `%s` toast (it says %r)" % (T[toast], ui.toast()[0]))
            if bytes(g.read_log(len(hs[name]))) != hs[name] or g.b("bz_lsv") != 2:
                why.append("another build's log NOT LOADED (bz_lsv %d)" % g.b("bz_lsv"))
        else:
            if txt is None:
                why.append("no `%s` toast (it says %r)" % (T[toast], ui.toast()[0]))
            if bytes(g.read_log(4)) == b"BZR1":
                why.append("a log is held")
            if claims != base_claims:
                why.append("the claims %s, a plain open's %s" % (claims, base_claims))
        if [i for i, (fl, _) in enumerate(rows) if i not in X.title_rows() | {X.shell_row()} and fl & X.OP_FETCHED]:
            why.append("a part row is held")
        if why:
            fails.append("dclick %s: %s" % (name, "; ".join(why)))
    print("%s dclick: %s opened BONANZA with it, R from home; three of the set refused, another build's "
          "loaded: %s" % (
        tag, SAVENAME, "yes" if not fails else "NO"), flush=True)
    return fails


def build_img(td, o88=None):
    files = []
    hd = os.path.join(td, "hostile")
    os.makedirs(hd, exist_ok=True)
    for name, raw, _t, _c, _f in hostile_set():
        p = os.path.join(hd, name)
        open(p, "wb").write(raw)
        files.append("HOSTILE:" + p)
    return R.disk(td, files, name="demo", o88=o88)


def run(tag, legs=LEGS, src=None, o88=None):
    sym = R.symbols(src)
    fails = []
    with tempfile.TemporaryDirectory() as td:
        img = build_img(td, o88)
        with GM.boot(tag, img) as ui:
            g = GM.open_game(ui, tag, sym)
            if "save" in legs:
                fails += leg_save(g, ui)
            if "load" in legs and not fails:
                fails += leg_load(g, ui)
            if "ship" in legs and not fails:
                fails += leg_ship(g)
            if "wave4" in legs and not fails:
                fails += leg_wave4(g)
            if "hostile" in legs and not fails:
                fails += leg_hostile(g, ui)
            if "dclick" in legs and not fails:
                fails += leg_dclick(ui, tag, sym, g)
    return fails


REDS = {
    # 7: the steps check removed
    "nosum": [("bonanza.asm", "    cmp ax, [es:BZR_STEPS]      ; 7: the steps, the runs' sum\n    jne .out\n"
               "    cmp bp, [es:BZR_STEPS + 2]\n    jne .out\n",
               "    nop                         ; RED nosum: no step-sum check\n")],
    # the size refused after the read: no size test before bz_lfile (its claim of 4,097 reads)
    "readfirst": [("bonanza.asm", "    cmp cx, BZR_SIZE\n    ja .not\n    xor al, al                  ; the size is the dialog's: exact\n",
                   "    xor al, al                  ; RED readfirst: the size after the read\n")],
    # the staging claim not freed on a refusal
    "stageleak": [("bonanza.asm", ".ref:\n    call .free\n    pop es\n.toast:\n",
                   ".ref:\n    pop es                      ; RED stageleak: the claim kept\n.toast:\n")],
    # the bytes into the log (bz_rin) BEFORE the checks (the checks run on the log's copy)
    "inplace": [("bonanza.asm", ".chk:\n    call bz_lchk                ; 2 - 8\n",
                 ".chk:\n    mov cx, [bz_lfsz]           ; RED inplace: into the log first\n"
                 "    xor si, si\n    call bz_rin\n"     # (bz_rin keeps ES, the claim: SPEC.md 141.11.12.1)
                 "    call bz_lchk\n")],
    # bz_home does not go home
    "nohome": [("bonanza.asm", "bz_home:\n    push bx\n",
                "bz_home:\n    mov byte [bz_hmov], 0       ; RED nohome: never moves\n    clc\n    ret\n"
                "    push bx\n")],
    # the double-click reads at a capacity of 64KB
    "argsize": [("bonanza.asm", "    mov al, 1\n    mov cx, BZR_SIZE\n    call bz_lfile\n",
                 "    mov al, 1\n    mov cx, 0fff0h              ; RED argsize: 64KB\n    call bz_lfile\n")],
}
RED_LEGS = {"nosum": ("hostile",), "readfirst": ("hostile",), "stageleak": ("hostile",), "inplace": ("hostile",),
            "nohome": ("save",), "argsize": ("save", "dclick")}
RED_WANT = {"nosum": "hostile H13", "readfirst": "hostile H03", "stageleak": "the claims",
            "inplace": "bz_rlog CHANGED", "nohome": "save: the play after W", "argsize": "dclick H03"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", choices=("cga", "herc", "both"), default="both")
    ap.add_argument("--leg", action="append", choices=LEGS)
    ap.add_argument("--red", choices=sorted(REDS))
    ap.add_argument("--check", action="store_true", help="the host half only")
    a = ap.parse_args()
    R.dev()                             # the BZDEV=1 build (SPEC.md 141.26.6.1)
    if a.check:
        bad = check_set()
        for line in R.check_reds(REDS, "bonanza_demo"):
            print(line)
        for b in bad:
            print("FAIL %s" % b)
        assert not bad, "%d hostile file(s) not decided" % len(bad)
        return
    tags = ("cga", "herc") if a.adapter == "both" else (a.adapter,)
    legs = tuple(a.leg) if a.leg else LEGS
    if a.red:
        with tempfile.TemporaryDirectory() as td:
            src, _img = R.build_tree(td, REDS[a.red])
            o88 = os.path.join(td, "BONANZA.O88")
            for tag in tags:
                try:
                    bad = run(tag, RED_LEGS[a.red], src=src, o88=o88)
                except AssertionError as e:
                    bad = ["assertion: %s" % e]
                for b in bad:
                    print("  red %s %s: %s" % (a.red, tag, b))
                assert bad, "RED ARM %s on %s: the row stayed GREEN against a broken package" % (a.red, tag)
                assert any(RED_WANT[a.red] in b for b in bad), \
                    "RED ARM %s on %s went red, but not at its own check (%r): %s" % (a.red, tag, RED_WANT[a.red], bad)
                print("bonanza_demo --red %s (%s): went red as it must" % (a.red, tag), flush=True)
        print("bonanza_demo --red %s: PASS (the row fails against the broken package)" % a.red)
        return
    allbad = []
    for tag in tags:
        bad = run(tag, legs)
        for b in bad:
            print("FAIL %s: %s" % (tag, b))
        allbad += bad
    assert not allbad, "%d demo failure(s)" % len(allbad)
    print("bonanza_demo (%s): PASS" % ", ".join(tags))


if __name__ == "__main__":
    main()
