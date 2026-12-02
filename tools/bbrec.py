#!/usr/bin/env python3
"""bbrec - Test Roll's RECORDINGS and its replays of them (SPEC.md 141.58.79).

A TEST ROLL RECORDING (`.bbrun`, JSON) is a run as Test Roll played it, from wherever it started - the
course's start or a selected cell (141.58.25), the whole run or as far as it got - for the HOST tools alone:
tools/bbplay.py replays it in its window (Open run or demo...) and on the command line
(`bbplay.py --replay FILE [--trace]`). The game never reads one: a demo the game plays is a `.BZR` from the
course's start (141.14.7), which Test Roll's "Save demo..." still writes as it did.

The same replay takes an ordinary game demo too - a `.bzd` (141.14.7.4's text) or a `.BZR` (the log's
bytes) - from the course's start, as the game would.

No Tk, no Pillow: the model half bbplay's window and its command line share, and what
tools/bbedreplay.py and tests/unit/t_bbplay.py drive.
"""

import difflib
import hashlib
import json
import os
import re
import struct
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbcourse as B  # noqa: E402

FORMAT = "bbrun 1"
EXT = ".bbrun"
ABOUT = ("a Bounce Bonanza TEST ROLL RECORDING (SPEC.md 141.58.79): a run from wherever Test Roll started it, "
         "read by tools/bbplay.py (Open run or demo..., or --replay FILE) and never by the game")

# the keys as the owner names them (bbcourse.KEY_LETTERS' letters, in its order)
KEY_NAMES = ((B.K_L, "Left"), (B.K_R, "Right"), (B.K_U, "Up"), (B.K_D, "Down"), (B.K_HOP, "Space"),
             (B.K_GRIP, "Grip"), (B.K_RET, "Backspace"))


class RecError(Exception):
    pass


def wstate(p):
    """the world state a replay must reproduce: Physics.state(), state2() and the run's counters (SPEC.md
    141.58.16.1)"""
    return p.state() + p.state2() + (p.nfall, p.nret, p.goal, p.cksn, p.tsec, p.mat)


def _flat(v):
    """a wstate as JSON holds it (tuples are lists)"""
    return [_flat(x) for x in v] if isinstance(v, (list, tuple)) else v


WSTATE_NAMES = ("step", "gx", "gy", "gz", "gvx", "gvy", "gvz", "air", "levels", "hopw", "kprev", "mst", "mct",
                "sqf", "lvz", "falls", "returns", "goal", "flags", "clock", "ball")


def crc(p):
    """one step's mark in a recording's TRAIL: the CRC-32 of its wstate's text"""
    return zlib.crc32(repr(_flat(wstate(p))).encode("ascii")) & 0xFFFFFFFF


def key_names(k):
    """a key byte in words: 'Right Space', or 'none'"""
    return " ".join(n for b, n in KEY_NAMES if k & b) or "none"


def key_runs(keys):
    """step key bytes -> [[the .bzd's letters, count], ...] (a run as long as it lasts: no 255 cap here)"""
    out = []
    for k in keys:
        t = B.keys_text(k)
        if out and out[-1][0] == t:
            out[-1][1] += 1
        else:
            out.append([t, 1])
    return out


def runs_keys(runs):
    letters = dict((ch, b) for b, ch in B.KEY_LETTERS)
    keys = []
    for t, n in runs:
        k = 0
        if t != "-":
            for ch in t:
                if ch not in letters:
                    raise RecError("a run's keys %r: the letters are L R U D H G B, or -" % t)
                k |= letters[ch]
        if not isinstance(n, int) or n < 1:
            raise RecError("a run's count %r" % (n,))
        keys += [k] * n
    return keys


def changes(keys):
    """every key pressed or let go: [(step, name, 'down' | 'up')] - step S is the S-th step (1-based), the
    first whose key byte has (down) or lacks (up) the key"""
    out = []
    prev = 0
    for i, k in enumerate(keys):
        if k != prev:
            for b, n in KEY_NAMES:
                if (k ^ prev) & b:
                    out.append((i + 1, n, "down" if k & b else "up"))
            prev = k
    return out


def sha1(text):
    return hashlib.sha1(text.encode("ascii", "replace")).hexdigest()


def course_name(text):
    m = re.search(r"^\s*course\s+(\S+)", text, re.M)
    return m.group(1) if m else None


# ----------------------------------------------------------------------------
# a recording, written and read
# ----------------------------------------------------------------------------

def make(text, path, keys, p, start=None, mat=None, clock=True, trail=None, tilts=None, compile_kind="play-only",
         ident=None, how="played", note=None):
    """a run -> the recording (a dict, as the file holds it).  TEXT the course as it was played, PATH the file it
    came from, KEYS every step's key byte, P the Physics after the last, START the cell it was poked onto (None:
    the course's start), CLOCK whether the course's time limit ran (an autopilot run's does not), TRAIL each
    step's crc()"""
    gx, gy = p.gx >> 12, p.gy >> 12
    rec = {
        "format": FORMAT,
        "about": ABOUT,
        "saved": time.strftime("%Y-%m-%d %H:%M:%S"),
        "how": how,
        "course": {"name": course_name(text), "path": path, "sha1": sha1(text), "text": text},
        "start": list(start) if start else None,
        "ball": B.MAT_NAMES[p.mat if mat is None else mat],
        "clock": bool(clock),
        "compile": compile_kind,
        "ident": "%04X" % ident if ident is not None else None,
        "physics": "%02X" % B.PHYSV,
        "steps": len(keys),
        "keys": key_runs(keys),
        "trail": "".join("%08x" % v for v in trail) if trail is not None else None,
        "end": {"step": p.nstep, "cell": [gx, gy], "goal": bool(p.goal), "falls": p.nfall, "returns": p.nret,
                "air": bool(p.air), "state": _flat(wstate(p))},
    }
    if tilts is not None:
        rec["tilts"] = ["%02X" % t for t in tilts]
    if note:
        rec["note"] = note
    return rec


def save(rec, out):
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="ascii", newline="\n") as f:
        json.dump(rec, f, indent=1, ensure_ascii=True)
        f.write("\n")
    os.replace(tmp, out)


def _load_run(d, path):
    if d.get("format") != FORMAT:
        raise RecError("%s: not a Test Roll recording (format %r, want %r)" % (path, d.get("format"), FORMAT))
    try:
        keys = runs_keys(d["keys"])
        if len(keys) != d["steps"]:
            raise RecError("its runs hold %d steps, its header %d" % (len(keys), d["steps"]))
        mat = B.MAT_NAMES.index(d["ball"])
        start = tuple(d["start"]) if d.get("start") else None
        tilts = [int(t, 16) for t in d["tilts"]] if d.get("tilts") else None
        trail = d.get("trail")
        if trail:
            if len(trail) != 8 * len(keys):
                raise RecError("its trail holds %d steps, its keys %d" % (len(trail) // 8, len(keys)))
            trail = [int(trail[8 * i:8 * i + 8], 16) for i in range(len(keys))]
        crs = d["course"]
        end = d["end"]
    except (KeyError, ValueError, TypeError) as e:
        raise RecError("%s: a damaged recording (%s)" % (path, e))
    return {"kind": "run", "file": path, "keys": keys, "tilts": tilts, "mat": mat, "start": start,
            "clock": bool(d.get("clock", True)), "trail": trail, "end": end, "name": crs.get("name"),
            "text": crs.get("text"), "path": crs.get("path"), "sha1": crs.get("sha1"),
            "physics": int(d["physics"], 16) if d.get("physics") else None,
            "ident": int(d["ident"], 16) if d.get("ident") else None, "complete": None, "raw": d}


def _load_log(log, path, K=None):
    """a game demo's BZR1 bytes -> the replay's dict"""
    try:
        Kl, mat, kt, fl = B.decode_log_t(log)
    except (ValueError, struct.error) as e:
        raise RecError("%s: not a Bonanza demo (%s)" % (path, e))
    tilt = bool(fl & B.RL_TILT)
    return {"kind": "demo", "file": path, "keys": [k for k, _t in kt], "tilts": [t for _k, t in kt] if tilt else None,
            "mat": mat, "start": None, "clock": True, "trail": None, "end": None, "name": None, "text": None,
            "path": None, "sha1": None, "physics": log[7], "ident": B.log_ident(log), "K": Kl if K is None else K,
            "complete": bool(fl & B.RL_COMPLETE), "truncated": bool(fl & B.RL_TRUNC), "raw": None}


def load(path):
    """a recording (.bbrun), a game demo's text (.bzd) or its bytes (.BZR) -> the replay's dict:
    kind ('run' | 'demo'), keys, tilts, mat, start, clock, trail, end, name, text, sha1, physics, ident, complete"""
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:4] == b"BZR1":
        return _load_log(raw, path)
    if raw.lstrip()[:1] == b"{":
        try:
            d = json.loads(raw.decode("ascii"))
        except (ValueError, UnicodeDecodeError) as e:
            raise RecError("%s: not a Test Roll recording (%s)" % (path, e))
        return _load_run(d, path)
    try:
        text = raw.decode("ascii")
        d = B.parse_bzd(text, os.path.basename(path))
    except (UnicodeDecodeError, B.CourseError) as e:
        raise RecError("%s: neither a Test Roll recording nor a game demo (%s)" % (path, e))
    r = _load_log(B.bzd_log(d, 0), path, K=None)
    r["name"] = d["name"]
    r["K"] = None
    return r


def find_course(rec):
    """the course file a demo is of, in the game's course list (bbcourse.default_paths): a .BZR by its K, a .bzd
    by the `course NAME` its file says -> the path, or None"""
    try:
        paths = B.default_paths()
    except (SystemExit, Exception):
        return None
    if rec.get("K") is not None and rec["K"] < len(paths) and rec.get("name") is None:
        return paths[rec["K"]]
    for pth in paths:
        try:
            with open(pth, encoding="ascii", errors="replace") as f:
                if course_name(f.read()) == rec.get("name"):
                    return pth
        except OSError:
            continue
    return None


def course_notes(rec, text, ident=None):
    """what differs between the course the replay plays on and the one the recording was made on - each a
    sentence; none is a refusal (SPEC.md 141.58.79: it still plays, so the change can be seen).  IDENT: the full
    compile's identity, once known (a demo names the part it was recorded on)"""
    out = []
    name = course_name(text)
    if rec["name"] and name and rec["name"] != name:
        out.append("the recording is of course %s, this is %s" % (rec["name"], name))
    if rec["kind"] == "run" and rec["sha1"] and sha1(text) != rec["sha1"]:
        old = (rec["text"] or "").splitlines()
        new = text.splitlines()
        ops = [o for o in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if o[0] != "equal"]
        nd = sum(max(i2 - i1, j2 - j1) for _t, i1, i2, j1, j2 in ops)
        out.append("THE COURSE HAS CHANGED since this run was recorded (%d line%s differ%s, the first at line %d of "
                   "the course now): it plays on the course as it is now" % (
                       nd, "" if nd == 1 else "s", "s" if nd == 1 else "", ops[0][3] + 1 if ops else 0))
    if rec["kind"] == "demo" and ident is not None and rec["ident"] is not None and rec["ident"] != ident:
        out.append("the demo was recorded on another build of the course (identity %04X, this one's %04X)"
                   % (rec["ident"], ident))
    if rec["physics"] is not None and rec["physics"] != B.PHYSV:
        out.append("it was recorded under other physics (%02X, this build's %02X): the same keys may play "
                   "another run" % (rec["physics"], B.PHYSV))
    return out


def new_physics(course, rec):
    """the Physics a replay starts from: the course's start (or the recording's start cell, poked), its ball,
    and the clock off for an autopilot run"""
    p = B.Physics(course, play=True, mat=rec["mat"])
    if not rec["clock"]:
        p.tsec = 0
    if rec["start"]:
        p.poke(*rec["start"])
    return p


def replay(course, rec, each=None):
    """the recording's keys on COURSE, headless -> {p, first_goal, first_diff (step, recorded, now) or None, steps}.
    EACH(p, step, key byte, the step's events) after every step.  A game demo stops at its timeout, as the game's
    replay does (bbcourse.replay_log); a run plays every key it holds"""
    p = new_physics(course, rec)
    first = diff = None
    tr = rec["trail"]
    for i, k in enumerate(rec["keys"]):
        n0 = len(p.events)
        p.step(k, rec["tilts"][i] if rec["tilts"] else B.TILT_KEYS)
        if p.goal and first is None:
            first = p.nstep
        if tr is not None and diff is None and crc(p) != tr[i]:
            diff = i + 1
        if each:
            each(p, i + 1, k, p.events[n0:])
        if rec["kind"] == "demo" and p.tout:
            break
    return {"p": p, "first_goal": first, "first_diff": diff, "steps": p.nstep}


def verdict(rec, p, first_goal=None, first_diff=None):
    """-> (ok, words): a run's end state against the one it recorded; a demo's end as the game judges it (one
    marked COMPLETE reaches the goal on its last step, 141.16.9)"""
    if rec["kind"] == "run":
        end = rec["end"]["state"]
        got = _flat(wstate(p))
        if got == end:
            return True, "END STATE MATCHES the recording's: step %d, cell (%d, %d)%s%s" % (
                p.nstep, p.gx >> 12, p.gy >> 12, ", at the goal" if p.goal else "",
                " - though it left the recorded states at step %d and came back to them" % first_diff
                if first_diff else "")
        what = ["%s %s, recorded %s" % (n, a, b) for n, a, b in zip(WSTATE_NAMES, got, end) if a != b]
        return False, "END STATE DIFFERS from the recording's%s: %s" % (
            " (the first step that differs: %d)" % first_diff if first_diff else "", "; ".join(what[:8]))
    n = len(rec["keys"])
    if rec["complete"]:
        if first_goal == n:
            return True, "THE DEMO ENDS AS RECORDED: it reaches the goal on its last step, %d" % n
        return False, "THE DEMO DOES NOT END AS RECORDED: it says COMPLETE and %s, not on its last step %d" % (
            "reaches the goal at step %d" % first_goal if first_goal else "never reaches the goal", n)
    if p.tout:
        return True, "the demo's run ends at the course's time limit, step %d" % p.nstep
    return True, "the demo played its %d steps (it is not marked complete)%s" % (
        n, "; it reached the goal at step %d" % first_goal if first_goal else "")


def describe(rec):
    """one line naming what was opened"""
    where = "from cell %d, %d" % tuple(rec["start"]) if rec["start"] else "from the course's start"
    if rec["kind"] == "run":
        return "Test Roll recording %s: %s, %d steps %s, %s%s" % (
            os.path.basename(rec["file"]), rec["name"] or "?", len(rec["keys"]), where, B.MAT_NAMES[rec["mat"]],
            "" if rec["clock"] else ", no time limit (an autopilot run)")
    return "game demo %s: %s, %d steps %s, %s%s" % (
        os.path.basename(rec["file"]), rec["name"] or "course %s" % rec.get("K"), len(rec["keys"]), where,
        B.MAT_NAMES[rec["mat"]], ", COMPLETE" if rec["complete"] else "")


def event_text(e):
    """an event of Physics.events (name, step, args...) in a line"""
    args = e[2:]
    if not args or args == (None,):
        return e[0]
    return "%s %s" % (e[0], " ".join(repr(a) if not isinstance(a, str) else a for a in args))
