#!/usr/bin/env python3
"""SPEC.md 141.58.79: Test Roll's RECORDINGS and REPLAYS, driven through the REAL windows - the builder's selection
and its Course menu, Test Roll's own keys and buttons - so it needs a Python with Tk and a display:

    xvfb-run -a python3 tools/bbedreplay.py [--shots DIR]      (exit 1 on a failure)

  1. the builder (MILL) with a floor cell selected: Test Roll's command line starts there (--start), and the Course
     menu's replay entry opens a file with --load;
  2. Test Roll on MILL from that cell: keys held and let go through its own key bindings, played in real time,
     paused, saved with S (Save run...), its file a recording that names the start, the keys and the end;
  3. opened with O: paused at step 0, N steps exactly one step and the step counter and the keys line follow it,
     played to the end - the end state is the one the run ended in, and no step left the recording;
  4. RED: the same recording with ONE key flipped stops at that very step and says the end state differs;
  5. on a changed course text (a comment added): a warning that the course changed, and it still plays to the
     recorded end;
  6. a shipped game demo (apps/bonanza/demos/moon.bzd) on MOON, loaded with --load: the keys line at step 101
     names the keys pressed there, and it plays to its recorded end (the goal on its last step);
  7. the command line: `bbplay.py --replay` on the recording exits 0, on the flipped one 1.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
OUT = tempfile.mkdtemp(prefix="bbedreplay")
sys.path[:0] = [TOOLS]
os.environ["HOME"] = os.path.join(OUT, "home")
os.makedirs(os.environ["HOME"], exist_ok=True)
import bbcourse as B  # noqa: E402
import bbplay as P  # noqa: E402
import bbrec as R  # noqa: E402

SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
COURSES = os.path.join(ROOT, "apps", "bonanza", "courses")
CELL = (14, 18)                         # a floor cell of MILL's, away from its start (9, 12)
fails = []


def chk(what, cond):
    print(("ok   " if cond else "FAIL ") + what)
    cond or fails.append(what)
    return cond


def settle(r, secs=0.3):
    t = time.time() + secs
    while time.time() < t:
        r.update()
        time.sleep(0.01)


def shot(r, name):
    if not SHOTS:
        return
    os.makedirs(SHOTS, exist_ok=True)
    settle(r, 0.3)
    subprocess.call(["import", "-window", "root", "-crop", "%dx%d+%d+%d" % (
        r.winfo_width(), r.winfo_height(), r.winfo_rootx(), r.winfo_rooty()), os.path.join(SHOTS, name)])


def key(pl, sym, up=False):
    """a key through Test Roll's own bindings (the root's <KeyPress> / <KeyRelease>)"""
    pl.r.focus_force()
    pl.r.event_generate("<KeyRelease-%s>" % sym if up else "<KeyPress-%s>" % sym, when="now")
    settle(pl.r, 0.05)


def until(pl, cond, secs, what):
    t = time.time() + secs
    while time.time() < t and not cond():
        settle(pl.r, 0.1)
    return chk(what, cond())


def close(pl):
    for j in (pl.jplay, pl.jfull):
        j.kill()
    try:
        pl.r.destroy()
    except Exception:
        pass


def player(argv):
    """Test Roll's window from a command line as the builder writes it (bbplay.py COURSE --name N ...)"""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("--name")
    ap.add_argument("--start", nargs=2, type=int)
    ap.add_argument("--load")
    a = ap.parse_args(argv)
    pl = P.Player(a.course, a.name, tuple(a.start) if a.start else None, None, False, False, None, a.load)
    pl.r.geometry("+0+0")
    return pl


# ---------------------------------------------------------------------------
# 1. the builder: a selected cell, and the Course menu's replay
# ---------------------------------------------------------------------------
mill = os.path.join(OUT, "mill.bbc")
shutil.copy(os.path.join(COURSES, "mill.bbc"), mill)
import bbedit as W  # noqa: E402

app = W.App(mill)
settle(app.root, 0.8)
app.area = (CELL[0], CELL[1], CELL[0], CELL[1])
app._redraw()
settle(app.root, 0.2)
chk("the builder's note beside Test Roll names the selected cell", app.roll_l.cget("text").startswith(
    "from %d, %d" % CELL))
spawned = []
W.subprocess.Popen, held_popen = (lambda argv, **kw: spawned.append(argv)), W.subprocess.Popen
app.test_roll()
chk("Test Roll is started from the selected cell (--start %d %d)" % CELL,
    spawned and spawned[-1][-3:] == ["--start", str(CELL[0]), str(CELL[1])])
roll_argv = spawned[-1][2:]
from tkinter import filedialog, messagebox  # noqa: E402
held_open = filedialog.askopenfilename
filedialog.askopenfilename = lambda **kw: os.path.join(OUT, "picked.bbrun")
app.replay_roll()
chk("Course > Replay a run or demo in Test Roll... starts it with --load FILE",
    spawned[-1][-2:] == ["--load", os.path.join(OUT, "picked.bbrun")] and "--name" in spawned[-1])
filedialog.askopenfilename = held_open
W.subprocess.Popen = held_popen
app.cancel_jobs()
app.root.destroy()

# ---------------------------------------------------------------------------
# 2. a run from the selected cell, played with Test Roll's keys, saved with S
# ---------------------------------------------------------------------------
pl = player(roll_argv)
until(pl, lambda: pl.roll is not None, 60, "Test Roll's play-only compile lands")
chk("the run starts on the selected cell", (pl.roll.p.gx >> 12, pl.roll.p.gy >> 12) == CELL
    and pl.roll.start == CELL)
key(pl, "p")
key(pl, "r")
chk("paused and restarted at step 0", pl.paused and len(pl.roll.keys) == 0)
key(pl, "p")
for sym, secs in (("Right", 0.6), ("space", 0.2), ("Down", 0.5), ("Shift_L", 0.4)):
    key(pl, sym)
    settle(pl.r, secs)
    if sym in ("space", "Right"):
        key(pl, sym, up=True)
settle(pl.r, 0.4)
key(pl, "Down", up=True)
key(pl, "Shift_L", up=True)
settle(pl.r, 0.3)
key(pl, "p")
keys = list(pl.roll.keys)
chk("the run's keys came through the window (%d steps; Right, Space, Down, Grip held)" % len(keys),
    len(keys) > 60 and any(k & B.K_R for k in keys) and any(k & B.K_HOP for k in keys)
    and any(k & B.K_D for k in keys) and any(k & B.K_GRIP for k in keys))
end = R._flat(P.wstate(pl.roll.p))
shot(pl.r, "1-run.png")
saved = os.path.join(OUT, "mill-run.bbrun")
held_save, held_info = filedialog.asksaveasfilename, messagebox.showinfo
said = []
filedialog.asksaveasfilename = lambda **kw: saved
messagebox.showinfo = lambda title, msg, **kw: said.append(msg)
key(pl, "s")
filedialog.asksaveasfilename, messagebox.showinfo = held_save, held_info
chk("S saved a recording and said it replays to its end", os.path.exists(saved) and said
    and "END STATE MATCHES" in said[-1])
with open(saved) as f:
    d = json.load(f)
chk("the file is a Test Roll recording naming the start cell, the course's text and hash, every step's keys",
    d["format"] == R.FORMAT and d["start"] == list(CELL) and d["steps"] == len(keys)
    and d["course"]["sha1"] == R.sha1(pl.text) and R.runs_keys(d["keys"]) == keys and d["end"]["state"] == end)
kl = d.get("keylog") or []
chk("...and the raw KEY LOG (141.58.80): each key's down and its settled up, on the step it fell (%d events)" % len(kl),
    all(any(e[1] == "down" and e[2] == s_ for e in kl) and any(e[1] == "up-settled" and e[2] == s_ for e in kl)
        for s_ in ("Right", "space", "Down", "Shift_L"))
    and all(0 <= e[0] <= len(keys) for e in kl if e[1] in ("down", "up-settled")))

# ---------------------------------------------------------------------------
# 3. reopened with O: step 0, single steps, played to the end
# ---------------------------------------------------------------------------
filedialog.askopenfilename = lambda **kw: saved
key(pl, "o")
filedialog.askopenfilename = held_open
chk("O opened it: paused at step 0, on the recording's start cell", pl.rec is not None and pl.paused
    and len(pl.roll.keys) == 0 and (pl.roll.p.gx >> 12, pl.roll.p.gy >> 12) == CELL)
chk("the keys line counts step 0 of %d" % len(keys), pl.keysl.cget("text").startswith("step 0 of %d" % len(keys)))
for i in range(3):
    key(pl, "n")
chk("N steps exactly one step (3 presses, 3 steps)", len(pl.roll.keys) == 3 and pl.roll.p.nstep == 3)
chk("the keys line follows it", pl.keysl.cget("text").startswith("step 3 of %d   held on it: %s" % (
    len(keys), R.key_names(keys[2]))))
ch = R.changes(keys)
first_hop = next(s for s, n, how in ch if n == "Space" and how == "down")
while len(pl.roll.keys) < first_hop:
    pl.step_once()
settle(pl.r, 0.1)
chk("at step %d the keys line says Space is held from it" % first_hop, "Space held from step %d" % first_hop
    in pl.keysl.cget("text"))
shot(pl.r, "2-replay-step.png")
key(pl, "p")
until(pl, lambda: pl.rec_verdict is not None, 60, "the replay plays to its end")
chk("it ends in the run's end state, and says so", pl.rec_verdict and pl.rec_verdict[0]
    and R._flat(P.wstate(pl.roll.p)) == end and "END STATE MATCHES" in pl.note.cget("text"))
chk("no step left the recording", pl.rec_diff is None)
shot(pl.r, "3-replay-end.png")

# ---------------------------------------------------------------------------
# 4. RED: one key flipped
# ---------------------------------------------------------------------------
flip = next(i for i, k in enumerate(keys) if k & B.K_R and i > 5)
bad = list(keys)
bad[flip] ^= B.K_R | B.K_L
d2 = dict(d, keys=R.key_runs(bad))
red = os.path.join(OUT, "mill-flipped.bbrun")
R.save(d2, red)
chk("the flipped recording opens", pl.load_replay(red))
key(pl, "p")
until(pl, lambda: pl.paused and pl.rec_diff is not None, 30, "the flipped replay stops where it leaves the recording")
chk("...at the flipped step itself, %d" % (flip + 1), pl.rec_diff == flip + 1 and len(pl.roll.keys) == flip + 1
    and "LEAVES THE RECORDING at step %d" % (flip + 1) in pl.note.cget("text"))
key(pl, "p")
until(pl, lambda: pl.rec_verdict is not None, 60, "the flipped replay plays on to its end")
chk("its end state is reported as DIFFERENT, in red", pl.rec_verdict and not pl.rec_verdict[0]
    and "END STATE DIFFERS" in pl.note.cget("text") and pl.note.cget("foreground") == "#ff6060")
shot(pl.r, "4-red.png")
close(pl)

# ---------------------------------------------------------------------------
# 5. a changed course: warned, still played
# ---------------------------------------------------------------------------
changed = os.path.join(OUT, "mill-changed.bbc")
with open(mill) as f:
    txt = f.read()
with open(changed, "w", newline="") as f:
    f.write(txt + "# a line added after the run was recorded\n")
pl = player([changed, "--name", changed, "--load", saved])
until(pl, lambda: pl.roll is not None and pl.rec is not None, 60, "a replay opened on the changed course")
chk("it warns that the course has changed", any("THE COURSE HAS CHANGED" in n for n in pl.rec_notes)
    and "THE COURSE HAS CHANGED" in pl.note.cget("text"))
key(pl, "p")
until(pl, lambda: pl.rec_verdict is not None, 60, "it still plays to its end")
chk("and ends as recorded (a comment changes no physics)", pl.rec_verdict and pl.rec_verdict[0])
shot(pl.r, "5-changed.png")
close(pl)

# ---------------------------------------------------------------------------
# 6. a shipped game demo
# ---------------------------------------------------------------------------
moon = os.path.join(COURSES, "moon.bbc")
demo = os.path.join(ROOT, "apps", "bonanza", "demos", "moon.bzd")
pl = player([moon, "--name", moon, "--load", demo])
until(pl, lambda: pl.roll is not None and pl.rec is not None, 60, "MOON's demo opened in Test Roll")
chk("it is the game demo, from the course's start, paused at step 0", pl.rec["kind"] == "demo" and pl.paused
    and pl.roll.start is None and len(pl.roll.keys) == 0 and "game demo moon.bzd" in pl.note.cget("text"))
dk = pl.rec["keys"]
s_up = next(s for s, n, how in R.changes(dk) if n == "Up" and how == "down")
while len(pl.roll.keys) < s_up:
    pl.step_once()
settle(pl.r, 0.1)
chk("the keys line at step %d: Up held from it, and what came before" % s_up,
    pl.keysl.cget("text").startswith("step %d of %d" % (s_up, len(dk)))
    and "Up held from step %d" % s_up in pl.keysl.cget("text"))
shot(pl.r, "6-demo-step.png")
until(pl, lambda: isinstance(pl.full, B.Course), 120, "MOON's full compile lands (the demo's identity)")
chk("the demo's identity is the course's: no warning", pl.rec_notes == [])
pl.set_speed(1.0)
key(pl, "p")
until(pl, lambda: pl.rec_verdict is not None, 240, "the demo plays to its end")
chk("it ends as recorded: the goal on its last step", pl.rec_verdict and pl.rec_verdict[0]
    and "THE DEMO ENDS AS RECORDED" in pl.note.cget("text") and pl.roll.p.goal and len(pl.roll.keys) == len(dk))
shot(pl.r, "7-demo-end.png")
close(pl)

# ---------------------------------------------------------------------------
# 7. the command line
# ---------------------------------------------------------------------------
for f, want in ((saved, 0), (red, 1)):
    q = subprocess.run([sys.executable, os.path.join(TOOLS, "bbplay.py"), "--replay", f], capture_output=True,
                       text=True)
    chk("bbplay.py --replay %s exits %d" % (os.path.basename(f), want), q.returncode == want
        and ("END STATE MATCHES" if want == 0 else "END STATE DIFFERS") in q.stdout)

shutil.rmtree(OUT, ignore_errors=True)
print("%d failed" % len(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
