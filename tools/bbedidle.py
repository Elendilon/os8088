#!/usr/bin/env python3
"""SPEC.md 142.58.92, in the REAL window under Xvfb: the builder's jobs start when the author STOPS WORKING, an edit
kills only the jobs whose result it changes, and the check's ROUTE comes after it, in the background.

    xvfb-run -a python3 tools/bbedidle.py [COURSE.bbc] [--red]      (exit 1 on a failure; MILL by default)

1. The window settles: the picture, the check (its `"route": "pending"` and the problems list's "route:
   computing..." row), then the ROUTE job, whose result replaces the check's (the limit, the medals).
2. ACTIVITY DEFERS: a content edit, then the pointer moving over the course (real <Motion> events, after a click)
   for 3 s - no picture and no check is started while it moves; once it stops, both start within QUIET + 0.5 s.
3. A NOOCCLUDE edit while the check runs does not kill it (the same job runs on, no kill counted); a noocclude
   edit while the ROUTE runs does not kill it either; and once the route is in, a check of a noocclude variant
   finishes its route IN ITS OWN PROCESS off the route seed ("route": "done" in its first `done` line).
4. A CONTENT edit (the course's `limit`) while the check runs kills it at once.
5. --red: App.IDLE_LIVE False (the old rules) - the check starts 2 s after an edit while the pointer still moves, and
   a noocclude edit kills the running check: items 2 and 3 fail.

    xvfb-run -a python3 tools/bbedidle.py [COURSE.bbc] --session [SECS] [--red]

instead SELECTS OCCLUDERS for SECS (45) seconds once the window has settled: a noocclude or a nohide edit on a free
cell every 4 s, the pointer moving over the course between them, then hands off until every job is done - and
prints the jobs started and killed during the session and after it (the --red arm: the rules before 142.58.92).
It fails when, with the new rules, any job starts or is killed while the author works.

Prints the jobs started and killed (app.runs, app.kills) and the times; deletes its own folder."""
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix="bbedidle")
args = [a for a in sys.argv[1:] if not a.startswith("--") and not a.replace(".", "").isdigit()]
RED = "--red" in sys.argv[1:]
course = args[0] if args else os.path.join(ROOT, "apps/bonanza/courses/mill.bbc")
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


def running(j):
    return bool(j and j.running)


def wait(cond, secs=900, step=0.2):
    t0 = time.time()
    while time.time() < t0 + secs and not cond():
        settle(step)
    return time.time() - t0


def idle():
    return not (app.pic_after or app.check_after or app.occ_after or running(app.pic_job) or
                running(app.check_job) or running(app.occ_job) or running(app.route_job))


def busy_hand(secs, every=0.2):
    """the author working: a click on the course, then the pointer moving over it for SECS -> what started meanwhile"""
    cv = app.cv
    w, h = max(cv.winfo_width(), 200), max(cv.winfo_height(), 200)
    cv.event_generate("<ButtonPress-3>", x=w // 2, y=h // 2)       # (a right press: pans, edits nothing)
    cv.event_generate("<ButtonRelease-3>", x=w // 2, y=h // 2)
    r0 = dict(app.runs)
    t0, k = time.time(), 0
    while time.time() < t0 + secs:
        k += 1
        cv.event_generate("<Motion>", x=w // 2 + (k % 40), y=h // 2 + (k % 23))
        settle(every)
    return {j: app.runs[j] - r0[j] for j in r0}


def set_limit(n):
    t = re.sub(r"(?m)^limit \d+", "limit %d" % n, app.doc.text(), count=1)
    app._edit(app.doc.set_text, t, "limit")


def free_cell(but=()):
    """a floor cell no noocclude names and no ball is at in play (the start, a way), not one of BUT"""
    a = app.doc.analysis()
    have = {k for cs, _l in a["src"].noocc for k in cs}
    play = app.doc.in_play()
    for k, d in sorted(a["cells"].items()):
        if d["kind"] == "floor" and k not in have and k not in play and k not in but:
            return k
    return None


def free_cells(n):
    a = app.doc.analysis()
    have = {k for cs, _l in list(a["src"].noocc) + list(a["src"].nohide) for k in cs}
    play = app.doc.in_play()
    return [k for k, d in sorted(a["cells"].items()) if d["kind"] == "floor" and k not in have
            and k not in play][::7][:n]


def session(secs):
    """SECS of selecting occluders, then hands off: -> (started, killed) during it, (started, killed) after it"""
    r0, k0 = dict(app.runs), dict(app.kills)
    cells = free_cells(int(secs / 4) + 2)
    t0, i = time.time(), 0
    while time.time() < t0 + secs and i < len(cells):
        if i % 2:
            app._edit(app.doc.set_nohide, add={cells[i]})
        else:
            app._edit(app.doc.set_noocclude, add={cells[i]})
        i += 1
        busy_hand(min(4.0, t0 + secs - time.time()))
    r1, k1 = dict(app.runs), dict(app.kills)
    t1 = time.time()
    wait(lambda: not idle(), 5, 0.05)
    wait(idle, 1800)
    d = lambda a, b: {j: a[j] - b[j] for j in a}     # noqa: E731
    return i, d(r1, r0), d(k1, k0), d(app.runs, r1), d(app.kills, k1), time.time() - t1


shutil.copy(course, OUT)
W.App.IDLE_LIVE = not RED
app = W.App(os.path.join(OUT, os.path.basename(course)))
r = app.root
r.geometry("1366x768")
settle(0.8)
app.view.set("iso")
app._view_changed()
app.occ.show.set(True)
app.occ.toggled()

# 1. the window settles: the check, then the route
t0 = time.time()
first = {}
while time.time() < t0 + 1200 and not (idle() and app.check):
    settle(0.2)
    ck = app.check
    if ck and "check" not in first:
        first["check"] = (time.time() - t0, ck["result"].get("route"),
                          any("route: computing" in p[1] for p in app._problems()))
print("settled in %.0f s; the check's first result at %s; jobs started %s" % (time.time() - t0, first.get("check"),
                                                                               app.runs), flush=True)
ck = app.check["result"] if app.check else {}
pending = first.get("check", (0, None))[1] == "pending"
chk("the check came first with its route pending, and said so in the problems list",
    pending and first["check"][2])
chk("...then the route job ran and its result is the check's: route done, the time row with a route",
    app.runs["route"] >= 1 and ck.get("route") == "done" and
    any(rw["key"] == "time" and "route " in rw["text"] for rw in (ck.get("stats") or {}).get("rows", ())))

if "--session" in sys.argv[1:]:
    i = sys.argv.index("--session")
    secs = float(sys.argv[i + 1]) if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith("-") and \
        re.match(r"^[0-9.]+$", sys.argv[i + 1]) else 45.0
    n, rs, ks, ra, ka, tail = session(secs)
    print("SESSION (%s rules): %d noocclude/nohide edits in %.0f s - started %s, killed %s while working; after it: "
          "started %s, killed %s, all done %.0f s after the author stopped" % ("old" if RED else "new", n, secs, rs, ks,
                                                                           ra, ka, tail), flush=True)
    if not RED:
        chk("no job started or killed while the author worked", not any(rs.values()) and not any(ks.values()))
        chk("...and the course as it stands checked with its route at the end",
            bool(app.check and app.check["text"] == app.doc.text() and app.check["result"].get("route") == "done"))
    app.cancel_jobs()
    r.destroy()
    shutil.rmtree(OUT, ignore_errors=True)
    print("%d failure(s)" % len(fails))
    sys.exit(1 if fails else 0)

# 2. activity defers the jobs; quiet starts them
set_limit(97)
started = busy_hand(3.0)
chk("while the author works (3 s of pointer motion after a click) no picture and no check starts: %s" % started,
    started["pic"] == 0 and started["check"] == 0)
t1 = time.time()
c0, p0 = app.runs["check"], app.runs["pic"]
wait(lambda: app.runs["check"] > c0 and app.runs["pic"] > p0, 30, 0.02)
dt = time.time() - t1
chk("...and once it stops, both start within %.1f s: %.2f s" % (app.QUIET / 1000.0 + 0.5, dt),
    app.runs["check"] > c0 and app.runs["pic"] > p0 and dt <= app.QUIET / 1000.0 + 0.5)

# 3. a noocclude edit kills neither the check nor the route (nor the picture being drawn)
cell = free_cell()
chk("a floor cell to noocclude: %s" % (cell,), cell is not None)
wait(idle, 900)
set_limit(96)
wait(lambda: running(app.check_job), 30, 0.02)
cj, pj, k0 = app.check_job, app.pic_job, dict(app.kills)
app._edit(app.doc.set_noocclude, add={cell})
settle(app.QUIET / 1000.0 + 0.6)               # (past the quiet: the newer text's check does not replace it)
chk("a noocclude edit while the check runs: the same check job runs on past the quiet, none killed (kills %s)" %
    app.kills, app.check_job is cj and app.kills["check"] == k0["check"])
chk("...nor the picture being drawn", app.kills["pic"] == k0["pic"] and (app.pic_job is pj or not running(pj)))
wait(lambda: running(app.route_job) or not running(app.check_job), 900, 0.1)
if running(app.route_job):
    rj = app.route_job
    k1 = dict(app.kills)
    app._edit(app.doc.set_noocclude, remove={cell})
    settle(0.1)
    chk("a noocclude edit while the ROUTE runs: the same route job runs on, none killed",
        app.route_job is rj and running(rj) and app.kills["route"] == k1["route"])
else:
    chk("a route job ran after the check (the check's route was pending)", False)
wait(idle, 900)
ck = app.check
chk("...and the course as it stands is checked with its route: %s" % (ck and ck["result"].get("route")),
    bool(ck and ck["text"] == app.doc.text() and ck["result"].get("route") == "done"))
# the route is in for this course as the model sees it: a noocclude variant's check finishes it in its own process
seen = []
orig = app._want_route
app._want_route = lambda: (seen.append(app.check and app.check["result"].get("route")), orig())[1]
r0 = dict(app.runs)
app._edit(app.doc.set_noocclude, add={free_cell((cell,))})   # (a text no check has run on: its own new cut)
wait(lambda: not idle(), 5, 0.05)
wait(idle, 900)
app._want_route = orig
chk("a noocclude variant's check finishes its route off the seed, in its own process: first result %s, "
    "route jobs %d" % (seen[:1], app.runs["route"] - r0["route"]),
    seen[:1] == ["done"] and app.runs["route"] == r0["route"])

# 4. a content edit kills the running check at once
set_limit(95)
settle(1.2)
wait(lambda: running(app.check_job), 30, 0.05)
cj, k0 = app.check_job, dict(app.kills)
set_limit(94)
settle(0.1)
chk("a content edit (the limit) while the check runs kills it at once",
    running(cj) is False and app.kills["check"] == k0["check"] + 1 and app.check_job is not cj)
wait(idle, 900)
print("jobs started %s, killed %s" % (app.runs, app.kills), flush=True)
app.cancel_jobs()
r.destroy()
shutil.rmtree(OUT, ignore_errors=True)
print("%d failure(s)%s" % (len(fails), " - the RED arm (App.IDLE_LIVE False): failures expected" if RED else ""))
sys.exit(1 if fails else 0)
