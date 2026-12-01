#!/usr/bin/env python3
"""SPEC.md 137.58.86: TEST ROLL'S FULL COMPILE IS THE BUILDER'S CHECK'S - the course builder's full check
(`bbedjob.py check`, run after every edit) and Test Roll's full compile (`bbplay.py --job full`) of the same
text and name are one compile-cache entry, so Test Roll after a check comes out of build/bbcache/ instead of
compiling again.  Headless (no Tk): the two jobs run as processes with the command lines the builder gives them
(bbedit.App.run_check's and test_roll's), as the owner's session runs them.

    python3 tools/bbedrollcache.py [--course PATH] [--name PATH] [--red] [--quick]   (exit 1 on a failure)

1. the CHECK job on the course with a fresh comment line (a text no cache holds: a cold compile), timed;
2. Test Roll's FULL job on the same text and name: its `done` line says `cached` and it is timed;
3. red arms, each a MISS and never a stale hit: the text one line changed, and the full compile with NO TRAP's
   search (--trap, an option the check did not run);
4. the entries the run wrote are deleted (a big course's is tens of MB).

--quick leaves out the --trap arm (NO TRAP's search: minutes on a big course).
--red breaks the sharing on purpose (Test Roll's job given --trap after a check without it, the keying before
137.58.86) and must FAIL at item 2.  Default course: HUMPS (seconds: a compile of a text under a second is not
cached, 137.58.86); MILL, or the owner's KEEP (a re-cut course: its route, 137.58.86), for the measurement."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bbcourse as B  # noqa: E402


def run(argv):
    """one job as a process: -> (its `done` line, wall seconds)"""
    t0 = time.time()
    p = subprocess.run([sys.executable, "-u"] + argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    secs = time.time() - t0
    done = None
    for ln in p.stdout.splitlines():
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("stage") == "done":
            done = e
    if done is None:
        sys.stderr.write(p.stdout[-2000:] + p.stderr[-2000:])
    return done or {}, secs


def entries():
    d = os.path.join(B.CACHE_DIR, B.tool_hash())
    return set(os.listdir(d)) if os.path.isdir(d) else set()


def main(argv):
    course = argv[argv.index("--course") + 1] if "--course" in argv else os.path.join(B.COURSE_DIR, "humps.bbc")
    name = os.path.abspath(argv[argv.index("--name") + 1] if "--name" in argv else course)
    red = "--red" in argv
    if os.environ.get("BB_CACHE", "1") == "0":
        print("bbedrollcache: BB_CACHE=0 turns the compile cache off - nothing to share")
        return 1
    with open(course, "r", encoding="ascii", newline="") as f:
        text = f.read()
    tmp = tempfile.mkdtemp(prefix="bbedrollcache")
    before = entries()
    fails = []
    try:
        # (a text no cache holds: the check's compile is cold whatever ran before)
        text = text + ("" if text.endswith("\n") else "\n") + "# bbedrollcache %d %d\n" % (os.getpid(), time.time())
        src = os.path.join(tmp, "check.bbc")            # (the builder's own copies: bbedit._write_tmp, test_roll)
        with open(src, "w", encoding="ascii", newline="") as f:
            f.write(text)
        roll = os.path.join(tmp, "roll.bbc")
        with open(roll, "w", encoding="ascii", newline="") as f:
            f.write(text)
        jobs = [os.path.join(HERE, "bbedjob.py")]
        play = [os.path.join(HERE, "bbplay.py"), "--job", "full"]
        # 1. the builder's full check (run_check: `check FILE --name NAME`, no --trap)
        d, t_check = run(jobs + ["check", src, "--name", name])
        print("1 the builder's check: %s in %.1f s" % ("builds" if d.get("ok") else "REFUSED %r" % d.get("error"),
                                                     t_check))
        # 2. Test Roll's full compile on the same text (test_roll's job: no --trap after a check without it)
        d, t_roll = run(play + [roll, os.path.join(tmp, "full.pkl"), "--name", name] + (["--trap"] if red else []))
        ok = d.get("ok") and d.get("cached") is True
        print("2 Test Roll's full compile after it: %s, %s, %.1f s (%.1f s in the job)" % (
            "ok" if d.get("ok") else "REFUSED", "a cache HIT" if d.get("cached") else "a MISS", t_roll,
            d.get("secs", -1)))
        if not ok:
            fails.append("2: Test Roll's full compile after the check was not a cache hit (%r)" % d)
        # 3. red arms: a changed text and a changed option are each a miss, never the check's entry
        chg = os.path.join(tmp, "changed.bbc")
        with open(chg, "w", encoding="ascii", newline="") as f:
            f.write(text + "# one line more\n")
        d, t = run(play + [chg, os.path.join(tmp, "chg.pkl"), "--name", name])
        print("3 the text one line changed: %s, %.1f s" % ("a cache HIT (STALE)" if d.get("cached") else "a miss", t))
        if d.get("cached") is not False or not d.get("ok"):
            fails.append("3: the changed text was not a fresh compile (%r)" % d)
        if not red and "--quick" not in argv:           # (--quick: no --trap arm, minutes on a big course)
            d, t = run(play + [roll, os.path.join(tmp, "trap.pkl"), "--name", name, "--trap"])
            print("3 NO TRAP's search asked (--trap): %s, %.1f s" % (
                "a cache HIT (STALE)" if d.get("cached") else "a miss", t))
            if d.get("cached") is not False or not d.get("ok"):
                fails.append("3: the full compile with --trap was not a fresh compile (%r)" % d)
        print("bbedrollcache: %s - Test Roll %.1f s after the check's %.1f s (%s)" % (
            "FAIL" if fails else "ok", t_roll, t_check, os.path.relpath(course, B.ROOT)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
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
