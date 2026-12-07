#!/usr/bin/env python3
"""SPEC.md 142.58.84, in the REAL window under Xvfb:

    xvfb-run -a python3 tools/bbedaccept.py COURSE.bbc      (exit 1 on a failure)

COURSE has unaccepted warnings of some kind more than once (the picture's or the full check's).  1. a picked
warning row shows "Accept this warning"; pressed, it writes `accept <kind> [<wx> <wy>]` and, once the jobs come
back, that row reads "accepted"; 2. "Accept all N <kind> warnings" writes one `accept` a cell for the rest, ONE undo
step, and none of that kind is left unaccepted."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedaccept")
shutil.copy(sys.argv[1], os.path.join(OUT, "c.bbc"))
sys.path[:0] = [os.path.join(ROOT, "tools")]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbedit as W  # noqa: E402

fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.02)


def jobs_done(app, r, secs=1200):
    t = time.time() + secs
    while time.time() < t:
        settle(r, 1.0)
        txt = app.doc.text()
        if app.pic and app.pic.get("text") == txt and app.check and app.check.get("text") == txt \
                and not (app.pic_job and app.pic_job.running) and not (app.check_job and app.check_job.running):
            return True
    return False


def rows(app):
    return [(iid, app.prob_rows[iid]) for iid in app.probs.get_children() if iid in app.prob_rows]


app = W.App(os.path.join(OUT, "c.bbc"))
r = app.root
r.geometry("1366x768")
settle(r, 0.8)
app.view.set("iso")
app._view_changed()
chk("the picture and the full check came back", jobs_done(app, r))
kinds = {}
for t, (k, c, _l) in app.wkind.items():
    if k in W.B.VIS_KINDS:
        kinds.setdefault(k, []).append(t)
kind = max(kinds, key=lambda k: len(kinds[k])) if kinds else None
chk("unaccepted warnings by kind: %s" % {k: len(v) for k, v in kinds.items()}, kind and len(kinds[kind]) > 1)
if kind:
    raw = kinds[kind][0]
    iid = next(i for i, (_l, _c, rw) in rows(app) if rw == raw)
    app.probs.selection_set(iid)
    settle(r, 0.4)
    chk("picking a %s warning shows Accept and Accept all" % kind,
        app.acc_b.winfo_manager() and app.acc_all_b.winfo_manager())
    k_, c_, ln_ = app.wkind[raw]
    if ln_:                                     # (its part's panel lists it, with its own Accept)
        app.select(ln_)
        settle(r, 0.4)
        labs = [w for f in app.ins_body.winfo_children() if f.winfo_class() == "TFrame"
                for w in f.winfo_children() if w.winfo_class() == "TButton" and w.cget("text") == "Accept"]
        chk("the warned part's panel lists it with an Accept button (%d)" % len(labs), bool(labs))
        app.probs.selection_set(iid)
        settle(r, 0.4)
    app.acc_b.invoke()
    settle(r, 0.4)
    want = "accept %s" % kind + ("" if c_ is None else " %d %d" % c_)
    chk("Accept writes %r" % want, want in [s.code for s in app.doc.statements()])
    back = jobs_done(app, r)
    mine = [rw for _i, (_l, _c, rw) in rows(app) if rw.endswith(raw[-60:])]
    chk("...and once the jobs are back that row is accepted (%s)" % [m_[:40] for m_ in mine],
        back and any(rw.startswith("accepted: ") for rw in mine))
    left = [t for t, (k, _c, _l) in app.wkind.items() if k == kind]
    if left:
        iid = next((i for i, (_l, _c, rw) in rows(app) if rw == left[0]), None)
        iid and app.probs.selection_set(iid)
        settle(r, 0.4)
        n0 = len(app.doc.undo_stack)
        (app.acc_all_b if app.acc_all_b.winfo_manager() else app.acc_b).invoke()
        settle(r, 0.4)
        chk("Accept all: one undo step", len(app.doc.undo_stack) == n0 + 1)
        chk("...and none of kind %s is left unaccepted" % kind, jobs_done(app, r)
            and not [t for t, (k, _c, _l) in app.wkind.items() if k == kind])
r.destroy()
print("FAILS", len(fails))
shutil.rmtree(OUT, ignore_errors=True)
sys.exit(1 if fails else 0)
