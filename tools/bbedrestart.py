#!/usr/bin/env python3
"""SPEC.md 137.58.91: THE BUILDER RESTARTED FINDS ITS WORK - the course builder's jobs after an edit (the picture
with its occluders at once, the full check two seconds later: bbedit.App.run_picture's and run_check's command
lines, each a fresh process with a fresh temp folder as a new builder session makes), then the same text again in
NEW processes - a restart - which must come out of the compile cache: the picture, its occluders and the check.
Headless (no Tk).

    python3 tools/bbedrestart.py [--course PATH] [--name PATH] [--red]   (exit 1 on a failure)

1. the picture job alone (--occ) on the course with a fresh comment line (a text no cache holds), as a builder
   closed before its check ran: compiled, the picture SHOWN (its `picture` line) before its occluders land;
2. the restart: the picture job again, a new process and temp folder: the picture and its occluders each a cache
   HIT (`cached`, `occ_cached` on its `done` line) - the old miss, the occluders' key moved by the memos the
   picture's own compile left (137.58.91);
3. the window's sequence on a second fresh text: the picture job and the check 2 s after it; the occluders'
   compile and the check's are ONE compile - whichever job comes second waits for the other's (or finds it);
4. the restart of 3: the picture, its occluders and the check each a cache HIT;
5. the red arm, a MISS and never a stale hit: that text one line changed - the picture, and one of the occluders'
   and the check's compiles, compiled afresh (the other waits for it);
6. the entries the run wrote are deleted.

--red runs the jobs with BB_RED_MEMOS=1 (the memos a compile leaves kept between compiles, the keying before
137.58.91) and must FAIL at item 2: the restarted picture is a hit and its occluders are not.  Default course:
MILL (half a minute cold here); the owner's KEEP for the measurement."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbcourse as B  # noqa: E402


def session(text, name, env, log, check=True):
    """one builder session's jobs on TEXT: the picture (--occ) at once, the check 2 s later, as processes in a
    fresh temp folder -> {"picture": done line, "check": done line, "shown": secs to the picture line, ...}"""
    tmp = tempfile.mkdtemp(prefix="bbedit-")
    got, t0 = {}, time.time()
    try:
        def job(who, argv, delay):
            time.sleep(delay)
            p = os.path.join(tmp, who + ".bbc")         # (bbedit._write_tmp's copy)
            with open(p, "w", encoding="ascii", newline="") as f:
                f.write(text)
            argv = [a.replace("@", p) for a in argv]
            pr = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "bbedjob.py")] + argv, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            for ln in pr.stdout:
                try:
                    e = json.loads(ln)
                except ValueError:
                    continue
                if not isinstance(e, dict):
                    continue
                if e.get("stage") == "picture":
                    got[who + ".shown"] = time.time() - t0
                if e.get("stage") == "done":
                    got[who] = e
                    got[who + ".at"] = time.time() - t0
                if e.get("stage") == "occluders" and "waiting" in (e.get("what") or ""):
                    got["waited"] = who
                if e.get("stage") == "compile" and "waiting" in (e.get("what") or ""):
                    got["waited"] = who
            pr.wait()
        ts = [threading.Thread(target=job, args=("picture", ["picture", "@", os.path.join(tmp, "pic"), "--name", name,
                                                              "--occ"], 0)),
              threading.Thread(target=job, args=("check", ["check", "@", "--name", name], 2))][:2 if check else 1]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    pd, cd = got.get("picture") or {}, got.get("check") or {}
    log("picture %s at %.1f s (shown at %s), its occluders %s%s%s" % (
        "a HIT" if pd.get("cached") else "compiled", got.get("picture.at", -1),
        "%.1f s" % got["picture.shown"] if "picture.shown" in got else "-",
        "a HIT" if pd.get("occ_cached") else "cut",
        "; check %s at %.1f s" % ("a HIT" if cd.get("cached") else "compiled", got.get("check.at", -1)) if check
        else "", "; %s waited for the other's compile" % got["waited"] if "waited" in got else ""))
    return got


def entries():
    d = os.path.join(B.CACHE_DIR, B.tool_hash())
    return set(os.listdir(d)) if os.path.isdir(d) else set()


def main(argv):
    course = argv[argv.index("--course") + 1] if "--course" in argv else os.path.join(B.COURSE_DIR, "mill.bbc")
    name = os.path.abspath(argv[argv.index("--name") + 1] if "--name" in argv else course)
    red = "--red" in argv
    if os.environ.get("BB_CACHE", "1") == "0":
        print("bbedrestart: BB_CACHE=0 turns the compile cache off - nothing to find")
        return 1
    env = dict(os.environ, BB_RED_MEMOS="1") if red else dict(os.environ)
    env.pop("BB_RED_MEMOS", None) if not red else None
    with open(course, "r", encoding="ascii", newline="") as f:
        text = f.read()
    stamp = "# bbedrestart %d %d" % (os.getpid(), time.time())
    text = text + ("" if text.endswith("\n") else "\n")
    before = entries()
    fails = []

    def log(s):
        print(s, flush=True)

    def fresh(n, g, both):
        """a session on a text no cache held: compiled - a hit only by waiting for the other job's compile"""
        pd, cd = g.get("picture") or {}, g.get("check") or {}
        if not pd.get("ok") or both and not cd.get("ok"):
            fails.append("%d: a job did not finish (%r, %r)" % (n, pd, cd))
        if pd.get("cached") or both and pd.get("occ_cached") and cd.get("cached") or \
                pd.get("occ_cached") and g.get("waited") != "picture" or cd.get("cached") and g.get("waited") != "check":
            fails.append("%d: a fresh text was a cache hit (a STALE one)" % n)
        if not g.get("picture.shown", 1e9) < g.get("picture.at", 0):
            fails.append("%d: the picture was not shown before its occluders landed" % n)

    try:
        t1 = text + stamp + " 1\n"
        print("1 the picture alone:", end=" ")
        fresh(1, session(t1, name, env, log, check=False), False)
        print("2 the restart:", end=" ")
        pd = session(t1, name, env, log, check=False).get("picture") or {}
        for what, ok in (("the picture", pd.get("cached")), ("its occluders", pd.get("occ_cached"))):
            if ok is not True:
                fails.append("2: after the restart %s was not a cache hit" % what)
        t3 = text + stamp + " 3\n"
        print("3 the window's sequence:", end=" ")
        g = session(t3, name, env, log)
        fresh(3, g, True)
        if not red and "waited" not in g:
            fails.append("3: neither job waited for the other's compile: the occluders and the check compiled twice")
        print("4 its restart:", end=" ")
        g = session(t3, name, env, log)
        pd, cd = g.get("picture") or {}, g.get("check") or {}
        for what, ok in (("the picture", pd.get("cached")), ("its occluders", pd.get("occ_cached")),
                         ("the check", cd.get("cached"))):
            if ok is not True:
                fails.append("4: after the restart %s was not a cache hit" % what)
        print("5 one line changed:", end=" ")
        fresh(5, session(t3 + "# one line more\n", name, env, log), True)
        print("bbedrestart: %s (%s%s)" % ("FAIL" if fails else "ok", os.path.relpath(course, B.ROOT),
                                          ", red arm" if red else ""))
    finally:
        d = os.path.join(B.CACHE_DIR, B.tool_hash())
        for n in entries() - before:                    # (4: this run's entries)
            try:
                os.remove(os.path.join(d, n))
            except OSError:
                pass
    for f in fails:
        print("FAIL " + f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
