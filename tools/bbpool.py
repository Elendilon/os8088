"""bbpool - Bounce Bonanza's tools' WORKER POOL (SPEC.md 142.58.94): processes started with multiprocessing's
SPAWN method (the one every OS has: Windows has no fork), started ONCE a process and reused, each fed jobs
over its own pipe.

The pool knows nothing of courses.  A job names a module-level function by its module and name (never a
lambda or a closure: a spawned process imports what it runs), and carries a CONTEXT: a token and the bytes
that make it, sent to a worker the first time a job of that context goes there (a course and the module
state it is read under, SPEC.md 142.58.94 - bbcourse's _pool_ctx).  The HOME module (`bbcourse`) supplies
the worker's three hooks: `_pool_hello()` (what the worker says as it starts), `_pool_ctx(token, payload)`
(the context made in the worker) and `_pool_drop(token)`.  A job's function is called as fn(ctx, *args),
ctx the worker's object for the job's context (None: no context).

A job is never needed for an answer: a job that fails - its worker died, it raised, the pool would not
start - says so (Job.err), and the caller computes the same thing itself.  So the pool changes how long a
result takes and never what it is.

BB_START (spawn, fork, forkserver) picks the start method; spawn is the default on every OS, so Linux runs
the path Windows runs."""

import os
import sys
import time
import heapq
import itertools
import collections
import threading

_MISSING = object()


def start_method():
    m = os.environ.get("BB_START", "spawn")
    return m if m in ("spawn", "fork", "forkserver") else "spawn"


class _NoMain(object):
    """while a worker starts, the parent's __main__ has no file and no spec: a spawned process would otherwise
    RUN the parent's main script again as __mp_main__ (bbcourse.py from its source: a second, slow import) - a
    worker runs functions named by their modules and needs nothing of __main__"""
    def __enter__(self):
        m = sys.modules.get("__main__")
        self.m = m
        if m is None:
            return self
        self.f = m.__dict__.pop("__file__", _MISSING)
        self.s = m.__dict__.get("__spec__", _MISSING)
        m.__spec__ = None
        return self

    def __exit__(self, *a):
        m = self.m
        if m is None:
            return False
        if self.f is not _MISSING:
            m.__file__ = self.f
        if self.s is _MISSING:
            m.__dict__.pop("__spec__", None)
        else:
            m.__spec__ = self.s
        return False


def _worker(conn, home, wid):
    """a worker's whole life: hello, then jobs until the pipe closes or the parent dies"""
    import importlib
    import traceback
    dn = os.open(os.devnull, os.O_RDWR)             # (a worker says nothing on the parent's output: a job that
    os.dup2(dn, 1)                                  # prints captures its own, bbcourse's _par_job)
    os.dup2(dn, 2)
    os.close(dn)
    sys.stdout = open(1, "w", closefd=False)
    sys.stderr = open(2, "w", closefd=False)
    try:
        import multiprocessing
        pp = multiprocessing.parent_process()
    except Exception:
        pp = None
    if pp is not None:                              # (the parent killed - a builder job the window stops - takes
        def watch():                                # its workers with it, mid-job too)
            pp.join()
            os._exit(0)
        threading.Thread(target=watch, daemon=True).start()
    hm = importlib.import_module(home)
    try:
        conn.send(("hello", wid, hm._pool_hello()))
    except Exception:
        conn.send(("hello", wid, None))
    ctxs = {}
    _prof = None
    if os.environ.get("BB_POOL_PROF"):         # (a worker's profile, every 300 jobs to BB_POOL_PROF.<pid>)
        import cProfile
        _prof = cProfile.Profile()
        _prof.enable()
        _pn = [0]
    blobs = collections.OrderedDict()
    while True:
        try:
            msg = conn.recv()
        except (EOFError, OSError):
            os._exit(0)
        op = msg[0]
        if op == "quit":
            os._exit(0)
        if op == "ctx":
            _op, token, payload = msg
            try:
                ctxs[token] = hm._pool_ctx(token, payload)
            except BaseException:
                ctxs[token] = ("err", traceback.format_exc()[-3000:])
            for t in sorted(ctxs)[:-3]:             # (the last three contexts kept: a pass's, NO TRAP's, a map's)
                hm._pool_drop(ctxs.pop(t))
            continue
        if op == "run":
            _op, jid, token, mod, name, args = msg
            args = tuple(_blob_in(blobs, a) for a in args)
            try:
                ctx = ctxs.get(token) if token is not None else None
                if isinstance(ctx, tuple) and ctx and ctx[0] == "err":
                    raise RuntimeError("bbpool: the context did not load:\n" + ctx[1])
                if token is not None and ctx is None:
                    raise RuntimeError("bbpool: no context %r" % (token,))
                fn = getattr(importlib.import_module(mod), name)
                res = fn(ctx, *args)
                rt = getattr(hm, "_pool_retire", None)
                conn.send(("ok", jid, res, bool(rt is not None and rt())))
                if _prof is not None:
                    _pn[0] += 1
                    if _pn[0] % 300 == 0:
                        _prof.dump_stats(os.environ["BB_POOL_PROF"] + ".%d" % os.getpid())
            except BaseException:
                try:
                    conn.send(("err", jid, traceback.format_exc()[-3000:], True))
                except Exception:
                    os._exit(1)


BLOBS = 16                                          # blobs a worker keeps (and its parent knows it keeps)


class Blob(object):
    """bytes a job's argument that many jobs share (a planner's leg state, SPEC.md 142.58.94): sent to a worker
    once, then named.  The worker's function gets a BlobIn (.bid, .data) - .bid to keep what it made of them"""
    _n = itertools.count(1)
    __slots__ = ("bid", "data")

    def __init__(self, data):
        self.bid, self.data = next(Blob._n), data


class BlobIn(object):
    __slots__ = ("bid", "data")

    def __init__(self, bid, data):
        self.bid, self.data = bid, data


def _blob_out(have, a):
    """the parent: A as it goes to a worker that holds HAVE (both sides keep the same last BLOBS, in order)"""
    if not isinstance(a, Blob):
        return a
    known = a.bid in have
    have[a.bid] = True
    have.move_to_end(a.bid)
    while len(have) > BLOBS:
        have.popitem(last=False)
    return ("\0blob", a.bid, None if known else a.data)


def _blob_in(blobs, a):
    """the worker: a blob named or sent, kept as the parent keeps its record of it"""
    if not (isinstance(a, tuple) and len(a) == 3 and a[0] == "\0blob"):
        return a
    if a[2] is not None:
        blobs[a[1]] = a[2]
    data = blobs[a[1]]
    blobs.move_to_end(a[1])
    while len(blobs) > BLOBS:
        blobs.popitem(last=False)
    return BlobIn(a[1], data)


class Job(object):
    """one job: .done, then .res (the function's value) or .err (why there is none: the caller computes it)"""
    __slots__ = ("jid", "ctx", "mod", "name", "args", "prio", "done", "res", "err", "w", "solo")

    def __init__(self, jid, ctx, mod, name, args, prio, solo):
        self.jid, self.ctx, self.mod, self.name, self.args, self.prio = jid, ctx, mod, name, args, prio
        self.done, self.res, self.err, self.w, self.solo = False, None, None, None, solo


class Context(object):
    """a context's token and its payload, made on demand for each worker's hello (BUILD(hello) -> bytes; the
    payload may depend on what the worker said it is - the module state it started with)"""
    _n = itertools.count(1)

    def __init__(self, build):
        self.token = next(Context._n)
        self.build, self.made = build, {}

    def payload(self, hello_key, hello):
        if hello_key not in self.made:
            try:
                self.made[hello_key] = self.build(hello)
            except Exception as e:                  # (said once: every job of the context is the caller's)
                self.made[hello_key] = e
        if isinstance(self.made[hello_key], Exception):
            raise self.made[hello_key]
        return self.made[hello_key]


class _W(object):
    __slots__ = ("p", "conn", "wid", "hello", "hkey", "ctxs", "live", "dead", "retiring", "blobs")

    def __init__(self, p, conn, wid):
        self.p, self.conn, self.wid = p, conn, wid
        self.hello, self.hkey, self.ctxs, self.live, self.dead = None, None, set(), [], False
        self.retiring, self.blobs = False, collections.OrderedDict()


class Pool(object):
    """N workers (SPEC.md 142.58.94).  submit() queues a job (the highest PRIO first, then the order
    submitted); wait(job) runs the pool until it is done.  Not for two threads at once: take() and give()"""
    DEPTH = 1                                       # jobs a worker holds at once (one: a job no longer wanted
                                                    # is taken out of the queue, never run behind a wanted one)

    def __init__(self, n, home="bbcourse"):
        import multiprocessing
        self.mp = multiprocessing.get_context(start_method())
        self.n, self.home = n, home
        self.ws, self.q, self.seq, self.jid = [], [], itertools.count(), itertools.count(1)
        self.lock = threading.Lock()
        self.wids = itertools.count(1)
        self.broken = None
        for _ in range(n):
            self._spawn()

    def _spawn(self):
        a, b = self.mp.Pipe()
        wid = next(self.wids)
        p = self.mp.Process(target=_worker, args=(b, self.home, wid), daemon=True)
        with _NoMain():
            p.start()
        b.close()
        self.ws.append(_W(p, a, wid))

    def take(self):
        """the pool for this thread's use, or False when another thread is using it"""
        return self.lock.acquire(False)

    def give(self):
        self.lock.release()

    def ready(self):
        """workers that have said hello"""
        return sum(1 for w in self.ws if w.hello is not None and not w.dead)

    def submit(self, ctx, mod, name, args, prio=0, solo=False):
        """a job: fn(ctx's object, *ARGS) in a worker, fn MOD's NAME.  SOLO: run in a worker holding no other
        job, and none sent it until it answers (a job that may leave the worker unfit for the next: retire)"""
        j = Job(next(self.jid), ctx, mod, name, args, prio, solo)
        heapq.heappush(self.q, (-prio, next(self.seq), j))
        self._dispatch()
        return j

    def cancel(self, jobs):
        """the jobs not yet sent: taken out (sent ones run on; their answers are dropped)"""
        drop = {id(j) for j in jobs if not j.done and j.w is None}
        if drop:
            self.q = [e for e in self.q if id(e[2]) not in drop]
            heapq.heapify(self.q)
            for j in jobs:
                if id(j) in drop:
                    j.done, j.err = True, "cancelled"

    def _send(self, w, j):
        if j.ctx is not None and j.ctx.token not in w.ctxs:
            w.conn.send(("ctx", j.ctx.token, j.ctx.payload(w.hkey, w.hello)))
            w.ctxs.add(j.ctx.token)
        args = tuple(_blob_out(w.blobs, a) for a in j.args)
        w.conn.send(("run", j.jid, None if j.ctx is None else j.ctx.token, j.mod, j.name, args))

    def _dispatch(self):
        while self.q:
            if self.q[0][2].done:
                heapq.heappop(self.q)
                continue
            solo = self.q[0][2].solo
            free = [w for w in self.ws if w.hello is not None and not w.dead and not w.retiring and
                    len(w.live) < (1 if solo else self.DEPTH) and not (w.live and w.live[0].solo)]
            if not free:
                return
            w = min(free, key=lambda x: len(x.live))
            _p, _s, j = heapq.heappop(self.q)
            try:
                self._send(w, j)
            except Exception as e:                  # (a context that will not pickle, a pipe gone: the caller's)
                j.done, j.err = True, "send: %r" % (e,)
                if not isinstance(e, (OSError, EOFError, BrokenPipeError)):
                    continue
                self._lost(w)
                continue
            j.w = w
            w.live.append(j)

    def _lost(self, w):
        """a worker gone: its jobs answered with no result, and another started in its place"""
        if w.dead:
            return
        w.dead = True
        for j in w.live:
            j.done, j.err = True, "worker %d died" % w.wid
        w.live = []
        try:
            w.conn.close()
        except Exception:
            pass
        self.ws.remove(w)
        if len(self.ws) < self.n and not self.broken:
            try:
                self._spawn()
            except Exception as e:
                self.broken = repr(e)

    def retire(self, w):
        """a worker that a job left in another module state (bbcourse's _par_job): replaced once its jobs are
        answered"""
        if w.dead or w not in self.ws:
            return
        w.retiring = True
        if w.live:
            return
        try:
            w.conn.send(("quit",))
        except Exception:
            pass
        w.dead = True
        self.ws.remove(w)
        try:
            self._spawn()
        except Exception as e:
            self.broken = repr(e)

    def _pump(self, timeout):
        from multiprocessing.connection import wait
        conns = {w.conn: w for w in self.ws if not w.dead}
        sent = {w.p.sentinel: w for w in self.ws if not w.dead}
        if not conns:
            return
        got = wait(list(conns) + list(sent), timeout)
        for o in got:
            w = conns.get(o)
            if w is None:
                w = sent.get(o)
                if w is not None and not w.dead:
                    try:                            # (its last answers first, if it wrote any)
                        while w.conn.poll():
                            self._msg(w, w.conn.recv())
                    except Exception:
                        pass
                    self._lost(w)
                continue
            if w.dead:
                continue
            try:
                while w.conn.poll():
                    self._msg(w, w.conn.recv())
            except (EOFError, OSError):
                self._lost(w)
        self._dispatch()

    def _msg(self, w, m):
        if m[0] == "hello":
            w.hello = m[2]
            w.hkey = repr(m[2])[:200] if not isinstance(m[2], dict) else m[2].get("key")
            return
        _op, jid, res, rt = m
        if rt:                                      # (the worker is not fit for another job: replaced)
            w.retiring = True
        for i, j in enumerate(w.live):
            if j.jid == jid:
                del w.live[i]
                j.done = True
                if _op == "ok":
                    j.res = res
                else:
                    j.err = res
                if w.retiring and not w.live:
                    self.retire(w)
                return

    def poll(self):
        """take what has come back, without waiting"""
        self._pump(0)

    def wait(self, j, limit=None):
        """run the pool until J is done -> J (LIMIT seconds: then J may be not done)"""
        t1 = None if limit is None else time.time() + limit
        while not j.done:
            if not [w for w in self.ws if not w.dead]:
                j.done, j.err = True, "no workers: %s" % (self.broken or "every one died")
                break
            self._dispatch()
            self._pump(0.5 if t1 is None else max(0.0, min(0.5, t1 - time.time())))
            if t1 is not None and time.time() >= t1:
                break
        return j

    def close(self):
        for w in self.ws:
            try:
                w.conn.send(("quit",))
            except Exception:
                pass
        for w in self.ws:
            w.p.join(2)
            if w.p.is_alive():
                w.p.terminate()
        self.ws = []


_POOL = {"pool": None, "n": 0, "pid": None, "err": None}


def get(n, home="bbcourse"):
    """this process's pool of N workers (started on the first call, one a process: a later call with another
    N starts it again), or None when it cannot start"""
    if n < 1:
        return None
    P = _POOL
    if P["pid"] != os.getpid():                    # (a forked child: its parent's pool is not its own)
        P.update(pool=None, n=0, pid=os.getpid(), err=None)
    if P["pool"] is not None and P["n"] == n and not P["pool"].broken and P["pool"].ws:
        return P["pool"]
    if P["err"] is not None:
        return None
    if P["pool"] is not None:
        try:
            P["pool"].close()
        except Exception:
            pass
        P["pool"] = None
    try:
        P["pool"], P["n"] = Pool(n, home), n
    except Exception as e:
        P["err"] = repr(e)
        return None
    return P["pool"]


def shutdown():
    P = _POOL
    if P["pool"] is not None and P["pid"] == os.getpid():
        try:
            P["pool"].close()
        except Exception:
            pass
    P["pool"] = None
