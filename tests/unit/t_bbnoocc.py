#!/usr/bin/env python3
"""t_bbnoocc - `noocclude` A WARNING, NEVER A REFUSAL (SPEC.md 141.53.1), on the host, no emulator:

 1. WARN: a `noocclude` over the start, a way, a flag, a GOAL cell and the
    autopilot's route, behind a wall that hides a ball there, BUILDS and
    WARNS (kind `noocclude`): exactly the cells the ball is at in play where
    a wall stands in front, each with why, its statement's line (`stmt`,
    `line`); the route's cells are the autopilot's (`c.route_cells`);
 2. STRICT and ACCEPT: --strict and a course's `strict` refuse it as any
    warning; `accept noocclude` and `accept noocclude X Y` (a cell of it) let
    it build, accepted; a cell not of it does not;
 3. STALE: a `noocclude` where no ball can be (off the course) and one where
    nothing stands in front of a ball (the goal's back cell) are NOTES (kind
    `noocclude-stale`, `note`, `all`), never refused, under --strict and the
    course's `strict` too; a path cell where the statement does nothing is the
    note's, not the warning's;
 4. THE FIX: bbedit.noocc_fix's edit (Document.noocclude_without) takes
    exactly the warning's cells out of its ONE statement - a rect split into
    the rects and tiles that remain, every remaining cell kept, the other
    noocclude line and its comment untouched, the whole edit one undo step;
    a statement left with nothing goes; compiled again, the warning is gone;
    bbedjob.warning carries `stmt` and `cells` to the window;
 5. SHIPPED: every course under apps/bonanza/courses/ that says `noocclude`
    raises exactly SHIPPED_WARN's `noocclude` WARNINGS (MILL's one: a change
    is a finding to report) and the notes printed - one compile at a time.

Red arms, by hand (`--quick` skips item 5 for them; BB_CACHE=0, since the
cache keys no patched function): bbcourse.noocc_lint returning at once (items
1, 2 and 3 go red); bbcourse.noocc_idle returning {} (item 3 goes red: no
note, and the goal's back cell becomes a warning); Document.noocclude_without
removing the whole statement (item 4 goes red: cells lost).
"""

import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B  # noqa: E402
import bbedproj as E  # noqa: E402

COURSE = """course NOOC "Noocclude"
width 64
floor rect 4 4 14 8 flat 0
wall  rect 4 8 14 9 flat 8
goal  rect 13 4 14 8 flat 0
start 5 5
checkpoint 10 6 hidden
way 5 5
way 8 7
way 13 7
noocclude rect 4 5 14 8   # the wall's shadow side: the owner's
noocclude tile 30 30      # off the course
%s
"""
# the cells the ball is at in play under line 11 where the wall hides it (the start, the ways, the flag, the
# route's cells and the goal's) - and (13, 5), the goal's cell nothing stands in front of: the note's
WANT = {(5, 5), (6, 5), (6, 6), (7, 6), (8, 7), (9, 7), (10, 6), (10, 7), (11, 7), (12, 7), (13, 6), (13, 7)}
WHY = {(5, 5): {"the start", "a way", "the route"}, (10, 6): {"a flag"}, (13, 7): {"a way", "the goal", "the route"}}
IDLE = {(13, 5)}
SHIPPED_WARN = {"mill.bbc": [(22, 49)],     # SPEC.md 141.53.1: the shipped courses' noocclude WARNINGS
                "lode.bbc": [(18, 15), (19, 15), (22, 9), (22, 10), (22, 11), (22, 12), (22, 13), (30, 35),
                             (30, 36), (30, 38), (35, 32), (38, 29), (41, 40), (42, 40), (44, 22), (45, 24),
                             (45, 25), (45, 37), (45, 38)]}   # (LODE's since the owner's re-cut, 2026-12-03) - MILL's
#   line 269 (`noocclude rect 22 49 23 53`): the autopilot's ball crosses (22, 49), behind what stands there


def kinds(c, k):
    return [w for w in c.warnings if w["kind"] == k]


def comp(extra="", strict=False, text=None):
    return B.compile_course(text or COURSE % extra, "nooc.bbc", strict=strict)


def main():
    bad = []
    B.TRAP_CHECK = False                        # (the builder's own check: NO TRAP off, SPEC.md 141.58.24)
    # 1. it builds, and warns with exactly the cells
    c = comp()
    ws = kinds(c, "noocclude")
    if len(ws) != 1:
        bad.append("1: %d noocclude warnings, want 1: %s" % (len(ws), [w["msg"] for w in c.warnings]))
    else:
        w = ws[0]
        got = {tuple(k) for k in w["cells"]}
        if got != WANT or w["stmt"] != 11 or w["line"] != 11 or w.get("note"):
            bad.append("1: the warning's cells %s line %s/%s, want %s on line 11" % (
                sorted(got), w["stmt"], w["line"], sorted(WANT)))
        why = dict(zip([tuple(k) for k in w["cells"]], w["why"]))
        for k, want in WHY.items():
            if set(why.get(k, "").split(", ")) != want:
                bad.append("1: (%d, %d)'s why %r, want %s" % (k[0], k[1], why.get(k), sorted(want)))
        if "IN FRONT of any wall" not in w["msg"] or "(5, 5) the start, a way, the route" not in w["msg"]:
            bad.append("1: the words do not say the cost or name the cells: %s" % w["msg"])
        if not {(6, 6), (7, 6), (9, 7)} <= set(c.route_cells or ()):
            bad.append("1: the route's cells %s miss the autopilot's" % sorted(c.route_cells or ()))
        print("  1. builds; %s" % w["msg"][:160])
    # 2. strict refuses it, accept keeps it
    refusal = ""
    for extra, strict, why in (("", True, "--strict"), ("strict", False, "the course's `strict`")):
        try:
            comp(extra, strict)
            bad.append("2: not refused under %s" % why)
        except B.CourseError as e:
            refusal = str(e)
            if "a noocclude warning" not in str(e) or ":11: noocclude on line 11" not in str(e):
                bad.append("2: refused under %s, but not for the noocclude: %s" % (why, e))
            else:
                print("  2. refused under %s" % why)
    for extra, ok in (("accept noocclude", True), ("accept noocclude 8 7", True), ("accept noocclude 13 7", True),
                      ("accept noocclude 20 20", False)):
        try:
            c2 = comp(extra, True)
            if not ok:
                bad.append("2: `%s` (no cell of it) let it build" % extra)
            elif not (kinds(c2, "noocclude") and all(x["accepted"] for x in kinds(c2, "noocclude"))):
                bad.append("2: `%s` built without an accepted noocclude warning" % extra)
            else:
                print("  2. `%s`: builds under --strict, accepted" % extra)
        except B.CourseError as e:
            if ok:
                bad.append("2: `%s` still refused: %s" % (extra, e))
            else:
                print("  2. `%s`: still refused" % extra)
    # 3. the stale ones: notes, never refused
    notes = {w["stmt"]: w for w in kinds(c, "noocclude-stale")}
    if set(notes) != {11, 12} or not all(w.get("note") for w in notes.values()):
        bad.append("3: stale notes on lines %s, want 11 and 12" % sorted(notes))
    else:
        if {tuple(k) for k in notes[11]["cells"]} != IDLE or notes[11]["all"]:
            bad.append("3: line 11's note names %s, want %s" % (notes[11]["cells"], sorted(IDLE)))
        if [tuple(k) for k in notes[12]["cells"]] != [(30, 30)] or not notes[12]["all"] or \
                "no ball can be there" not in notes[12]["msg"]:
            bad.append("3: line 12's note: %s" % notes[12]["msg"])
        if "nothing stands in front of a ball there" not in notes[11]["msg"]:
            bad.append("3: line 11's note does not say why: %s" % notes[11]["msg"])
        print("  3. %s" % notes[12]["msg"][:150])
    for extra, strict, why in (("accept noocclude", True, "--strict"), ("accept noocclude|strict", False,
                                                                        "the course's `strict`")):
        try:
            c3 = comp(extra.replace("|", "\n"), strict)
            if len(kinds(c3, "noocclude-stale")) != 2:
                bad.append("3: under %s the notes went: %s" % (why, [w["msg"] for w in c3.warnings]))
            else:
                print("  3. the notes build under %s" % why)
        except B.CourseError as e:
            bad.append("3: a stale note refused under %s: %s" % (why, e))
    # 4. the fix: exactly the warning's cells out of its one statement
    import bbedit
    import bbedjob
    d = E.Document(COURSE % "", "nooc.bbc")
    wj = bbedjob.warning(ws[0]) if ws else None
    if not wj or wj.get("stmt") != 11 or sorted(tuple(k) for k in wj.get("cells", ())) != sorted(WANT):
        bad.append("4: bbedjob.warning carries %r" % (wj and {k: wj.get(k) for k in ("stmt", "cells")}))
    # the window's lookup (bbedit.App.noocc_warning): a row's own text, its "accepted: " form, and a strict
    # check's REFUSAL of it matched to the picture job's warning for the same statement
    class _W(object):
        pass
    win = _W()
    win.doc = d
    win.check = {"text": d.text(), "result": {"ok": True, "warnings": [bbedjob.warning(x) for x in c.warnings]}}
    win.pic = None
    look = bbedit.App.noocc_warning
    if not ws or look(win, ws[0]["msg"]) is None or look(win, "accepted: " + ws[0]["msg"]) is None:
        bad.append("4: the window finds no warning for its own row")
    win.check, win.pic = {"text": d.text(), "result": {"ok": False, "error": refusal}}, \
        {"text": d.text(), "meta": {"warnings": [bbedjob.warning(x) for x in c.warnings]}}
    hit = look(win, refusal)
    if not hit or hit.get("stmt") != 11 or hit["kind"] != "noocclude":
        bad.append("4: a strict check's refusal is matched to %r" % (hit and hit.get("msg")))
    if look(win, "nooc.bbc:7: a flag on (10, 6), not a FLAT FLOOR") is not None:
        bad.append("4: another row is taken for a noocclude warning")
    fx = bbedit.noocc_fix(wj)
    if not fx:
        bad.append("4: noocc_fix offers nothing")
    else:
        n0 = len(d.undo_stack)
        fx[1](d)
        src = B.parse(d.text(), "nooc.bbc")
        left = {k for cs, _l in src.noocc for k in cs}
        want = (set((x, y) for x in range(4, 14) for y in range(5, 8)) - WANT) | {(30, 30)}
        kept = [l_ for l_ in d.text().split("\n") if "noocclude tile 30 30" in l_]
        if left != want:
            bad.append("4: %s left %s, want %s" % (fx[0], sorted(left), sorted(want)))
        elif len(d.undo_stack) != n0 + 1:
            bad.append("4: the fix took %d undo steps" % (len(d.undo_stack) - n0))
        elif kept != ["noocclude tile 30 30      # off the course"]:
            bad.append("4: the other noocclude line was touched: %r" % kept)
        elif "# the wall's shadow side: the owner's" not in d.text():
            bad.append("4: the statement's comment went")
        else:
            print("  4. %s: %d lines now %s" % (fx[0], len(src.noocc), [l_.split("#")[0].strip() for l_ in
                                                                        d.text().split("\n") if "noocc" in l_]))
        c4 = comp(text=d.text())
        if kinds(c4, "noocclude"):
            bad.append("4: fixed, it still warns: %s" % kinds(c4, "noocclude")[0]["msg"])
        d.undo()
        if d.text() != COURSE % "":
            bad.append("4: one Undo does not take the fix back")
        n12 = [w for w in kinds(c, "noocclude-stale") if w["stmt"] == 12]
        fx2 = bbedit.noocc_fix(bbedjob.warning(n12[0])) if n12 else None
        if not fx2 or not fx2[0].startswith("Remove this noocclude"):
            bad.append("4: the all-stale note offers %r" % (fx2 and fx2[0]))
        else:
            fx2[1](d)
            if "noocclude tile 30 30" in d.text() or "noocclude rect 4 5 14 8" not in d.text():
                bad.append("4: the all-stale fix left %r" % [l_ for l_ in d.text().split("\n") if "noocc" in l_])
            else:
                print("  4. %s: the line goes" % fx2[0])
    # 5. the shipped courses that say noocclude (one compile at a time: SPEC.md 141.53.1's record)
    if "--quick" not in sys.argv:
        cdir = os.path.join(ROOT, "apps", "bonanza", "courses")
        for nm in sorted(os.listdir(cdir)):
            p = os.path.join(cdir, nm)
            if not nm.endswith(".bbc") or not re.search(r"^noocclude\b", open(p).read(), re.M):
                continue
            try:
                c5 = B.compile_course(p)
            except B.CourseError as e:
                bad.append("5: %s refused: %s" % (nm, e))
                continue
            got = sorted(tuple(k) for w in kinds(c5, "noocclude") for k in w["cells"])
            notes = kinds(c5, "noocclude-stale")
            print("  5. %s: %s; %d stale notes over %d cells%s" % (
                nm, "warns at %s" % got if got else "no noocclude warning", len(notes),
                sum(len(w["cells"]) for w in notes),
                "".join("\n       line %d: %s" % (w["stmt"], json.dumps(w["cells"])) for w in notes)))
            if got != sorted(SHIPPED_WARN.get(nm, [])):
                bad.append("5: %s warns at %s, SPEC.md 141.53.1 records %s" % (nm, got, SHIPPED_WARN.get(nm, [])))
    for b in bad:
        print("FAIL", b)
    print("t_bbnoocc: %s" % ("FAIL" if bad else "ok"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
