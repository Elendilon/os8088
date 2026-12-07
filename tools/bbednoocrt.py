#!/usr/bin/env python3
"""SPEC.md 142.58.85, in the REAL window under Xvfb: a noocclude shown AT ONCE, the occluders cut behind it.

    xvfb-run -a python3 tools/bbednoocrt.py [COURSE.bbc]      (exit 1 on a failure; MILL by default)

1. With Occluders shown, a shipped record's cells nooccluded (its inspector's button): within a second the record
   is gone from the overlay, marked provisional, and NO picture job is started; the occluders alone are cut in the
   background (one job) and land: the real cut agrees - the record not shipped, none of the rule's pixels the
   provisional view took out, the same noocclude cells (the shipped count is said: AV's residual may differ).
2. Undo: the record is back at once, the real cut of the old cells kept, and no job at all.
3. Two quick noocclude edits run ONE background cut, not two.
3b. SPEC.md 142.58.90: a record's DRAWERS `nohide`d (its inspector's first button): within a second every record
   they alone drew is gone, provisional, no picture job; the background cut lands with no pixel any of them drew
   in either list, the provisional view's rule pixels a superset of it, and the other drawers' records of the same
   cells still cut; undo brings it back at once with no job.  (A drawer is a cell AND the PART of its drawing,
   142.53.2: its faces, its top, a rail keyed at it by its edge, a prop.)
3c. SPEC.md 142.53.2 (2026-12-02, the owner's Dungeon): a record ONE part of a cell drew, selected and the
   inspector's button pressed: the button names that part, the line written says it (`nohide ... <part>`), and when
   the cut lands the cell's OTHER parts keep every occluder pixel they had - only that part's are gone.
4. The red arm: the instant path off (App.NOOCC_LIVE False) - the edit waits for a whole new picture, and how long
   it waits is the "before" figure."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbednoocrt")
course = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "apps/bonanza/courses/mill.bbc")
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what, flush=True)
    cond or fails.append(what)


def settle(secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


def pix(recs):
    return {(y, x) for rec in recs for y, a, b in rec["runs"] for x in range(a, b + 1)}


def key(rec):
    return (tuple(tuple(x) for x in rec["runs"]), rec["s"], rec["top"])


def has(rec):
    """the record (its pixels, row and top) is in the list the overlay shows"""
    return key(rec) in {key(q) for q in app.occ.recs()}


def wait_cut(secs=900):
    """until no occluder job is pending or running -> seconds waited"""
    t0 = time.time()
    while time.time() < t0 + secs and (app.occ_after or app.occ_job or app.occ.prov):
        settle(0.5)
    return time.time() - t0


def pick(exclude=()):
    """a shipped record whose cells (none the start's or a route point's, none nooccluded yet) are 2 to 4"""
    play, have = app.doc.in_play(), app.occ.own_cells()
    for rec in app.occ.recs()[len(app.occ.recs()) // 3:]:
        cs = {tuple(c) for c in rec["needs"]}
        if 2 <= len(cs) <= 4 and not cs & (play | have | set(exclude)):
            return rec, cs
    return None, set()


def nooc(cells):
    """the record's inspector button: noocclude its cells, through the window's checked edit -> seconds it took"""
    t = time.time()
    app.occ.noocclude(add=cells)
    settle(0.05)
    return time.time() - t


shutil.copy(course, OUT)
app = W.App(os.path.join(OUT, os.path.basename(course)))
r = app.root
r.geometry("1366x768")
settle(0.8)
app.view.set("iso")
app._view_changed()
app.occ.show.set(True)
app.occ.toggled()
t0 = time.time()
while time.time() < t0 + 900 and not (app.occ.data is not None and app.occ.bases and not
                                      (app.pic_job and app.pic_job.running)):
    settle(0.5)
chk("the occluder overlay is cut (%.0f s, the picture and its occluders)" % (time.time() - t0),
    app.occ.data is not None and len(app.occ.bases) == 1)
text0 = app.doc.text()

# 1. a record's cells nooccluded: shown at once, no picture job, one background cut that agrees
rec, cells = pick()
chk("a shipped record hides the ball in 2 to 4 free cells: %s" % sorted(cells), bool(cells))
n0 = len(app.occ.recs())
pjob, runs0 = app.pic_job, app.occ_runs
secs = nooc(cells)
shown = pix(app.occ.recs())
chk("the edit is in the course", app.occ.own_cells() >= cells)
chk("...and the overlay shows the record gone in %.2f s (under a second)" % secs, secs < 1.0 and not has(rec))
chk("...marked provisional: %s" % (app.occ.prov or {}).get("said"), app.occ.prov is not None)
chk("...its cells hatched as noocclude", cells <= app.occ.noocc)
chk("...%d records shown, %d before" % (len(app.occ.recs()), n0), len(app.occ.recs()) < n0)
chk("...NO picture job started (the picture stands: a noocclude lays no pixel)",
    app.pic_job is pjob and not app.pic_after and app.pic["text"] == app.doc.text())
chk("...the occluders alone are to be cut in the background", app.occ_after is not None)
prov_pix, prov_noocc, n_prov = shown, set(app.occ.noocc), len(app.occ.recs())
prov_rule = pix(app.occ.data["records"])
w = wait_cut()
chk("the background cut landed in %.0f s, one job (%d)" % (w, app.occ_runs - runs0),
    app.occ.prov is None and app.occ_runs - runs0 == 1 and len(app.occ.bases) == 2)
real = pix(app.occ.recs())
print("note shipped: %d records (the provisional view showed %d); %d shipped pixels the view had taken out (AV's "
      "residual can bring some back: the real cut wins)" % (len(app.occ.recs()), n_prov, len(real - prov_pix)))
chk("...the real cut has none of the rule's pixels the provisional view took out (%d px)"
    % len(pix(app.occ.data["records"]) - prov_rule), not pix(app.occ.data["records"]) - prov_rule)
chk("...and hatches the same noocclude cells", set(app.occ.noocc) == prov_noocc)
chk("...and it does not ship the record either", not has(rec))
chk("...still no picture job", app.pic_job is pjob and not app.pic_after)

# 2. undo: back at once, off the first cut, no job
runs1 = app.occ_runs
t = time.time()
app.undo()
settle(0.05)
secs = time.time() - t
chk("undo: the text is back", app.doc.text() == text0)
chk("...the record is back in %.2f s, a real cut (not provisional)" % secs,
    secs < 1.0 and has(rec) and app.occ.prov is None and len(app.occ.recs()) == n0)
settle(1.5)
chk("...with no job of any kind", app.occ_runs == runs1 and not app.occ_after and not app.occ_job
    and app.pic_job is pjob and not app.pic_after)

# 3. two quick edits: one background cut
rec2, cells2 = pick(cells)
rec3, cells3 = pick(cells | cells2)
chk("two more records to noocclude: %s, %s" % (sorted(cells2), sorted(cells3)), bool(cells2 and cells3))
nooc(cells2)
settle(0.2)
nooc(cells3)
chk("...both shown at once", not has(rec2) and not has(rec3) and app.occ.prov is not None)
w = wait_cut()
chk("...and ONE background cut ran for the two (%d), landed in %.0f s" % (app.occ_runs - runs1, w),
    app.occ_runs - runs1 == 1 and app.occ.prov is None)
chk("...cut for the text as it stands", app.occ.own_cells() >= cells2 | cells3 and app.pic["text"] == app.doc.text())
app.undo()
app.undo()
settle(0.5)
chk("two undos: the first cut shown again, no job", app.doc.text() == text0 and app.occ.prov is None
    and not app.occ_after and len(app.occ.recs()) == n0)

# 3b. SPEC.md 142.58.90: nohide on a record's drawers - shown at once, the other drawers' records of its cells kept
W_ = app.pic["meta"]["width"]
OW = app.pic["owners"]
PT = app.pic.get("parts")
DRW = __import__("bbedocc")._drw
chk("the picture says which PART of its cell drew each pixel (parts.bin)", PT is not None)


def drawn_by(recs, drawers):
    """the pixels of RECS drawn by DRAWERS (wx, wy, part: the picture's owners and parts)"""
    return {(y, x) for (y, x) in pix(recs) if (OW[y * W_ + x] >> 8, OW[y * W_ + x] & 255, PT[y * W_ + x]) in drawers}


def others(recs, needs, drawers):
    """the records of RECS that hide the ball in one of NEEDS and were drawn by a drawer outside DRAWERS"""
    return [q for q in recs if {tuple(c) for c in q["needs"]} & needs and any(DRW(o) not in drawers
                                                                             for o in q["own"])]


play = app.doc.in_play()
recn = next((q for q in app.occ.recs() if 1 <= len(q["own"]) <= 2 and q["needs"]
             and not {(o[0], o[1]) for o in q["own"]} & play
             and others(app.occ.recs(), {tuple(c) for c in q["needs"]}, {DRW(o) for o in q["own"]})), None)
dcells = {DRW(o) for o in recn["own"]} if recn else set()
needn = {tuple(c) for c in recn["needs"]} if recn else set()
chk("a shipped record drawn by %s hides the ball in %s, where other drawers' records hide it too"
    % (sorted(dcells), sorted(needn)), bool(recn))
n0, runs2 = len(app.occ.recs()), app.occ_runs
oth0 = len(others(app.occ.recs(), needn, dcells))
t = time.time()
app.occ.set_nohide(add=dcells)
settle(0.05)
secs = time.time() - t
chk("nohide: the edit is in the course (%s)" % [ln for ln in app.doc.text().split("\n") if ln.startswith("nohide")],
    app.occ.nh_cells() == dcells)
chk("...the record is gone in %.2f s, provisional: %s" % (secs, (app.occ.prov or {}).get("said")),
    secs < 1.0 and not has(recn) and app.occ.prov is not None)
chk("...no record shown that those cells alone drew",
    not [q for q in app.occ.recs() if q["own"] and all(DRW(o) in dcells for o in q["own"])])
chk("...the other drawers' %d records of its cells still shown (%d)" % (oth0, len(others(app.occ.recs(), needn,
                                                                                         dcells))),
    len(others(app.occ.recs(), needn, dcells)) == oth0)
chk("...NO picture job started, the occluders to be cut behind",
    app.pic_job is pjob and not app.pic_after and app.occ_after is not None)
prov_rule = pix(app.occ.data["records"])
w = wait_cut()
chk("the background cut landed in %.0f s, one job" % w, app.occ.prov is None and app.occ_runs - runs2 == 1)
chk("...no pixel those cells drew in either list (%d, %d)" % (len(drawn_by(app.occ.data["records"], dcells)),
                                                            len(drawn_by(app.occ.recs(), dcells))),
    not drawn_by(app.occ.data["records"], dcells) and not drawn_by(app.occ.recs(), dcells))
chk("...the rule's pixels within the provisional view's (%d past it)" % len(pix(app.occ.data["records"]) - prov_rule),
    not pix(app.occ.data["records"]) - prov_rule)
chk("...and the other drawers' records of the same cells still cut (%d)" % len(others(app.occ.recs(), needn, dcells)),
    bool(others(app.occ.recs(), needn, dcells)))
runs3 = app.occ_runs
app.undo()
settle(0.05)
chk("undo: the text and the record back at once, no job", app.doc.text() == text0 and has(recn)
    and app.occ.prov is None and len(app.occ.recs()) == n0)
settle(1.5)
chk("...with no job of any kind", app.occ_runs == runs3 and not app.occ_after and not app.occ_job)

# 3c. SPEC.md 142.53.2: ONE part of a cell nohided through the inspector's button - the cell's other parts keep theirs
import bbcourse as B  # noqa: E402


def part_px(recs, drawer):
    return sum(o[2] for q in recs for o in q["own"] if DRW(o) == drawer)


recs0 = app.occ.data["records"]
mine = {}
for q in recs0:
    for o in q["own"]:
        mine.setdefault((o[0], o[1]), set()).add(DRW(o)[2])
recp = next((q for q in app.occ.recs() if len({DRW(o) for o in q["own"]}) == 1 and q["own"][0][3] >= B.NHP_RAIL
             and len(mine.get((q["own"][0][0], q["own"][0][1]), ())) > 1), None) or \
    next((q for q in app.occ.recs() if len({DRW(o) for o in q["own"]}) == 1
          and len(mine.get((q["own"][0][0], q["own"][0][1]), ())) > 1), None)
chk("a shipped record drawn by ONE part of a cell whose other parts draw occluders too: %s" % (
    str(DRW(recp["own"][0]) if recp else None)), bool(recp))
if recp:
    dp = DRW(recp["own"][0])
    rest = {(dp[0], dp[1], k) for k in mine[dp[:2]] if k != dp[2]}
    rest0 = {d: part_px(recs0, d) for d in rest}
    app.occ._set_sel("recs", {recp["id"]})
    app.occ._selected()
    settle(0.2)
    btn = [w for w in app.ins_body.winfo_children() if str(w.cget("text") if "text" in w.keys() else "").startswith(
        "Never hide")]
    word = B.nh_words(1 << dp[2])
    chk("...the inspector's button names the part: %r" % (btn[0].cget("text") if btn else None),
        bool(btn) and word in btn[0].cget("text"))
    btn and btn[0].invoke()
    settle(0.05)
    nl = [ln for ln in app.doc.text().split("\n") if ln.startswith("nohide")]
    chk("...the line written names it: %s" % nl, app.occ.nh_cells() == {dp} and len(nl) == 1 and nl[0].endswith(word))
    w = wait_cut()
    gone = part_px(app.occ.data["records"], dp)
    kept = {d: part_px(app.occ.data["records"], d) for d in rest}
    chk("...the cut landed (%.0f s): %s's pixels %d -> %d; the cell's other parts %s -> %s" % (
        w, B.nh_part_name(dp[2]), part_px(recs0, dp), gone, {B.nh_part_name(d[2]): n for d, n in rest0.items()},
        {B.nh_part_name(d[2]): n for d, n in kept.items()}), gone == 0 and kept == rest0 and any(rest0.values()))
    app.undo()
    settle(0.5)
    wait_cut()

# 4. the red arm: the instant path off - the change waits for a whole new picture with its occluders
W.App.NOOCC_LIVE = False
t = time.time()
nooc(cells)
settle(0.8)
chk("RED ARM: with the instant path off the record is still shown after a second", has(rec))
chk("...and a new picture is to be drawn", app.pic_after is not None or app.pic_job is not pjob)
while time.time() < t + 900 and (app.pic_after or (app.pic_job and app.pic_job.running)
                                 or app.pic["text"] != app.doc.text()):
    settle(0.5)
chk("...the old way, the overlay shows it after %.0f s (the picture and its occluders again)" % (time.time() - t),
    not has(rec))
W.App.NOOCC_LIVE = True
app.cancel_jobs()
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
