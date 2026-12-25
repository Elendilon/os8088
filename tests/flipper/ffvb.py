#!/usr/bin/env python3
"""Floppy Flipper: THE VGA'S BALL, image by image - what the module pays to put the
ball, its save area, the cover and a flipper's change of pose on the glass, in two
currencies (FLIPPER-SPEC 118.2).

Not a suite row: an instrument. The replayed game of ffe2.py --frames (Event Horizon)
or ffk2.py --frames (640K) on MartyPC's XT with a VGA, the TEST engine. Nothing is
carried by the guest:

  CLOCKS    between the module's own labels, by logged breakpoints: the compose
            (FFV_BALLC), the write after the sync (FFV_BALLW), and inside them the
            ball's planes, the latch copies, the cover, the look at what is owed.
  ACCESSES  to the card. Every latch copy is stopped at with its registers (addresses
            a row, rows), every list of a flipper's change read where it is run, a
            frame's bytes counted off its shape, and every OUT of the module's logged
            where the listing has it. A latch copy's address is one read of video
            memory and one write; a byte of the ball's is one write; a cover put is a
            read, a write and a port write. MartyPC's VGA charges none of them more
            than memory: on a card with wait states each is so many clocks more, and
            this is what to multiply.

Each image is classed by the way FFV_BALLC took: the same box, the union (a ball that
crawls), the new box alone (one that went further), two boxes apart; a roll frame or
a blur; under the cover; a flipper's pose patched under the ball.

    python3 tests/flipper/ffvb.py eh|k640 [--rate half|every|both] [--images N]
                                  [--json OUT] [--dir build/fftest] [--fine]
    python3 tests/flipper/ffvb.py eh --dir build/ffbase --glass a.pkl     # THE SAME PICTURE:
    python3 tests/flipper/ffvb.py eh --glass b.pkl                        # the replay on two
    python3 tests/flipper/ffvb.py --same a.pkl b.pkl                      # builds, then this

--glass keeps the table's video memory - all four planes of its 600 lines - as it stands
after every image's write, with what the engine asked for (the ball's place, frame and
flags; every pose). --same holds two such files of one replay against each other: an
image asked for alike on both builds must leave the same bytes, the displays' own rows
apart. It does not depend on when a frame was presented, which the played rows do: at
every refresh on a loaded host they are red one run in three on any build. At 4.77 MHz
the ball at every refresh takes its steps by the time it has, and two builds' images are
not the same balls: --turbo (14.3 MHz, nothing late) is where every refresh is compared.

FF_NOBUILD=1: the test tree is built already.
"""
import argparse
import json
import os
import re
import struct
import subprocess
import sys
import pickle
import tempfile
import zlib
from pathlib import Path

os.environ.setdefault("OS88_BOOTCACHE", "0")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os88marty as M      # noqa: E402
import ffe1                # noqa: E402
import ffe2                # noqa: E402

RUN = 64
FINE = ("ffv_v_ballc", "ffv_dues", "ffv_ppatch", "ffv_v_ballw", "ffv_pcopy", "ffv_lcopy", "ffv_wnew", "ffv_wold",
        "ffv_cover", "ffv_covzone", "ffv_planes", "ffv_bpatch", "ffv_posew", "ffv_pone", "ffv_clist", "ffv_prec",
        "ffv_lmode", "ffv_mul80", "ffv_shend", "ffv_bands", "ffv_vband", "ffv_bent", "ffv_bat")


def listing(tree, asm="apps/flipper/ffvga.asm"):
    """The module's OUT instructions in .text: {offset: 1 (a byte) or 2 (a word)}. The
    module is assembled again with a listing, and must be the tree's byte for byte."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["nasm", "-f", "bin", "-w+error", "-DFF_TEST", "-I", "apps/", "-I", "apps/flipper/",
                        "-I", str(tree) + "/", "-l", d + "/v.lst", "-o", d + "/v.bin", asm],
                       cwd=ROOT, check=True)
        assert Path(d, "v.bin").read_bytes() == (tree / "ffvga.bin").read_bytes(), \
            "the listing is not of the module in %s (--asm: the source that tree was built from)" % tree
        outs, sec = {}, ".text"
        pat = re.compile(r"^\s*\d+\s+([0-9A-F]{8})\s+([0-9A-F]+)\s+(?:<\d+>\s+)?(.*)$")
        for line in Path(d, "v.lst").read_text(errors="replace").splitlines():
            s = re.search(r"\bsection\s+(\.\w+)", line)
            if s and ";" not in line.split("section")[0]:
                sec = s.group(1)
            g = pat.match(line)
            if g and sec == ".text" and re.match(r"out\s+dx\s*,\s*a[lx]\b", g.group(3).strip()):
                outs[int(g.group(1), 16)] = 2 if g.group(2) == "EF" else 1
        return outs


class Prof:
    def __init__(self, g, tree, fine=False, glass=False, asm=None):
        self.g, self.m, v = g, g.m, g.v
        self.glass, self.shots = glass, []
        self.v = v
        at = g.vat
        lst = listing(tree, asm) if asm else listing(tree)
        self.outs = {at_: n for at_, n in ((g.vbase + o, n) for o, n in lst.items())}
        owner = sorted((o, k) for k, o in v.items() if not k.startswith("..@") and "." not in k)
        self.outwho = {}
        for o in lst:
            who = [k for a, k in owner if a <= o][-1]
            self.outwho[g.vbase + o] = who
        # a latch copy's ends: each width's block, and the wide one's
        binv = (tree / "ffvga.bin").read_bytes()
        self.cx = {}
        w = 1
        while "ffv_ce%d" % w in v:
            o = v["ffv_ce%d" % w]                   # (dec bp; js its end; jmp the block)
            assert binv[o] == 0x4D and binv[o + 1] == 0x78, "ffv_ce%d is not what it was" % w
            o += 3 + binv[o + 2]
            assert binv[o] == 0x1F, "ffv_ce%d: its end is not where it was" % w
            self.cx[g.vbase + o] = w
            w += 1
        self.maxw = w - 1
        o = binv.index(b"\x1F\xC3", v["..@ffv_ucopy1"])     # (the wide one's: pop ds, ret)
        assert o - v["..@ffv_ucopy1"] < 12
        self.cx[g.vbase + o] = 0
        # a list's copy by its code's address: (addresses, rows)
        self.code = {}
        for w in range(1, self.maxw + 1):
            for r in range(1, 17):
                self.code[v["ffv_ce%d" % w] - r * (w + 4)] = (w, r)
        # a shape's rectangle by its code's address
        self.rb = {}
        for w in range(1, 6):
            for r in range(1, 17):
                self.rb[v["ffv_rb%d" % w] - r * (w // 2 + (w & 1) + 3)] = (w, r)
        self.stops = {at("ffv_pcopy"): "pcopy", at("ffv_clist.go"): "clgo", at("ffv_planes"): "planes",
                      at("ffv_v_ballc.work"): "work", g.at("..@ff_t_frame"): "frame"}
        if "ffv_bcopy" in v:                     # (a ball's whole box, by its record)
            self.stops[at("ffv_bcopy")] = "bcopy"
        logs = {}
        for k in v:
            if k.startswith("..@ffv_t_"):
                logs[at(k)] = k[9:]
        for k, n in (("ffv_v_ballc.union", "union"), ("ffv_v_ballc.far", "far"), ("ffv_v_ballc.same0", "same0"),
                     ("ffv_v_ballc.both", "both"), ("ffv_v_ballc.alone", "alone"),
                     ("ffv_v_ballc.restore", "restore"), ("ffv_planes.disc", "disc"), ("ffv_shend", "shend"),
                     ("ffv_dues", "dues"), ("ffv_v_ballc.nodue", "nodue"), ("ffv_ppatch.whole", "pwhole"),
                     ("ffv_bpatch", "bpatch"), ("ffv_bands", "bands"), ("ffv_pone.wide", "pwide"),
                     ("ffv_ppatch.some", "ppatch"), ("ffv_clist", "clist"), ("ffv_cover", "cover")):
            logs.setdefault(at(k), n)
        for a in self.cx:
            logs[a] = "cx"
        self.fine = {}
        if fine:                                # every label of the ball's routines, for --fine
            for k, o in v.items():
                if k.split(".")[0] in FINE and at(k) not in self.stops:
                    self.fine[at(k)] = k
                    logs.setdefault(at(k), "fine")
        for a in self.outs:
            logs.setdefault(a, "out")       # (an OUT that is also a mark: none is)
        if glass:                               # --glass: the marks an image is read at are stops
            for k in ("comp0", "boxw1", "pose0", "commit0"):   # (a commit is a pose asked for too)
                a_ = at("..@ffv_t_" + k)
                del logs[a_]
                self.stops[a_] = k
            dx = struct.unpack("<4H", self.m.read(at("ffv_dxy"), 8))
            self.disp = [(dx[0], dx[1]), (dx[2], dx[3])]
            # (the sprites that are boxes of video memory: a lamp is two colours, and blinks by
            # the clock)
            A_ = ffe1.T.A
            rec = lambda i: at("ffv_fj") + A_["FFJ_FLIP"] + i * A_["FFJF_SIZE"]      # noqa: E731
            self.boxes = [i for i in range(g.word(at("ffv_nspr"))) if g.word(rec(i) + A_["FFJF_W"])]
        self.logs = logs
        assert not set(self.stops) & set(logs)

    def shape_bytes(self):
        """The bytes of the frame ffv_planes is about to lay."""
        m, g = self.m, self.g
        frun = g.word(g.vat("ffv_frun"))
        if not frun:
            return 168, False
        seg = g.word(g.vat("ffv_bseg"))
        n, o = 0, m.lin(seg, frun)
        for _ in range(64):
            _, code = struct.unpack("<HH", m.read(o, 4))
            o += 4
            if code == self.v["ffv_shend"]:
                return n, True
            if code == self.v["ffv_shplane"]:
                continue
            w, r = self.rb[code]
            n += w * r
        raise AssertionError("a shape with no end")

    def owed(self):
        """The sprites owed to the glass: (which, owed still, the pose asked, the pose shown or -1, patched,
        due, its first line)."""
        m, g = self.m, self.g
        n = g.word(g.vat("ffv_oln"))
        nfl = g.word(g.vat("ffv_nfl"))
        out = []
        for i in m.read(g.vat("ffv_ol"), n):
            rd = lambda k: m.read(g.vat(k) + i, 1)[0]       # noqa: E731
            rec = g.word(g.vat("ffv_recp") + 2 * i)
            out.append((i, rd("ffv_po"), rd("ffv_pose"), rd("ffv_shown") if i < nfl else -1, rd("ffv_ptouch"),
                        rd("ffv_pq"), g.word(g.vbase + rec + ffe1.T.A["FFJF_Y"])))
        return out

    def replay(self, inputs):
        """The inputs through the frame loop. -> the events in order: (clocks, name,
        what a stop read)."""
        g, m = self.g, self.m
        ev, odd = [], 0
        self.cur, self.poses = None, []
        bps = [{"type": "exec", "addr": a} for a in self.stops]
        bps += [{"type": "exec", "addr": a, "log": True} for a in self.logs]

        def fetch():
            r = m.cmd(cmd="bplog")
            assert not r.get("dropped"), "the server's log overflowed"
            for a, c in r.get("hits", ()):
                ev.append((int(c), self.logs[a], a))

        for i in range(0, len(inputs), RUN):
            chunk = inputs[i:i + RUN]
            m.pause()
            m.breakpoints([])
            m.write(g.eat("ffe_tin"), bytes(chunk))
            m.write(g.eat("ffe_tn"), struct.pack("<H", len(chunk)))
            m.write(g.eat("ffe_ti"), struct.pack("<H", 0))
            m.write(g.eat("ffe_tgo"), b"\3")
            m.breakpoints(bps)
            m.cmd(cmd="bplog")
            while True:
                mark = m.go()
                assert m.wait_stop(120, poll=0.001, since=mark) == "breakpoint", "the replay stood still"
                st = m.status()
                flat = ((st["cs"] << 4) + st["ip"]) & 0xFFFFF
                if flat not in self.stops:
                    # (an interrupt taken as the stop was met: the mark is the frame's return
                    # address, and the registers are still the mark's)
                    r = m.regs()
                    ip, cs = struct.unpack("<HH", m.read(m.lin(r["ss"], r["sp"]), 4))
                    flat = ((cs << 4) + ip) & 0xFFFFF
                    if flat not in self.stops:  # (the stop the machine stood on: resumed again)
                        odd += 1
                        assert odd < 64, "a stop at %04X:%04X that is no mark of ours" % (st["cs"], st["ip"])
                        continue
                name, c = self.stops[flat], int(st["cycles"])
                if name == "frame":
                    fetch()
                    if m.read(g.eat("ffe_tgo"), 1)[0] == 4:
                        break
                    continue
                r = m.regs()
                if name in ("comp0", "boxw1", "pose0", "commit0"):     # (--glass)
                    ev.append((c, name, flat))
                    if name == "comp0":
                        self.cur = dict(args=(r["ax"], r["dx"], r["cx"], r["si"]), poses=self.poses[:])
                    elif name in ("pose0", "commit0"):
                        self.poses.append((r["ax"], r["dx"]))
                    elif self.cur is not None:
                        self.cur["line"] = g.word(g.vat("ffv_line"))
                        self.cur["glass"] = zlib.compress(b"".join(m.planes(0, 80 * 600)), 1)
                        self.shots.append(self.cur)
                        self.cur, self.poses = None, []
                    continue
                if name == "pcopy":
                    ev.append((c, "pcopy", (r["bx"], r["bp"], r["ax"])))
                elif name == "bcopy":
                    wh = struct.unpack("<HH", m.read(g.vbase + r["bx"] + 4, 4))       # (B_W, B_H)
                    ev.append((c, "pcopy", wh + (80,)))
                elif name == "clgo":
                    ev.append((c, "pcopy", self.code[r["cx"]] + (0,)))
                elif name == "planes":
                    ev.append((c, "planes", self.shape_bytes()))
                elif name == "work":
                    d = m.read(g.vat("ffv_o"), 8) + m.read(g.vat("ffv_n"), 8)
                    b = struct.unpack("<8H", d)
                    ev.append((c, "work", dict(
                        o=b[:4], n=b[4:], new=m.read(g.vat("ffv_new"), 1)[0], old=m.read(g.vat("ffv_old"), 1)[0],
                        nsh=m.read(g.vat("ffv_nsh"), 1)[0], osh=m.read(g.vat("ffv_osh"), 1)[0],
                        fr=g.word(g.vat("ffv_nfr")), under=m.read(g.vat("ffv_under"), 1)[0],
                        nn=g.word(g.vat("ffv_nn")), line=g.word(g.vat("ffv_line")), owed=self.owed())))
            fetch()
        m.pause()
        m.breakpoints([])
        m.write(g.eat("ffe_tgo"), b"\0")
        m.run()
        ev.sort(key=lambda e: e[0])
        return ev

    def images(self, ev):
        """Events -> one record an image: its compose and the write that followed."""
        out, cur, where, open_ = [], None, None, {}

        def new():
            return dict(comp=0, write=0, way="idle", blur=False, under=0, patched=False, posew=0, bands=0,
                        planes=0, copies_c=0, copies_w=0, cover=0, dues=0, pairs_c=0, pairs_w=0, ncopy_c=0,
                        ncopy_w=0, bytes=0, puts=0, outb=0, outw=0, work=None, cops=[], fine={})

        last = None
        for c, n, x in ev:
            if n == "comp0":
                cur, where = new(), "c"
                open_ = {"comp": c}
                last = (c, "comp0")
                continue
            if cur is not None and where is not None and n != "out":
                k = last[1]
                cur["fine"][k] = cur["fine"].get(k, 0) + c - last[0]
                last = (c, self.fine[x] if n == "fine" else n)
            if cur is None:
                continue
            if n == "comp1":
                cur["comp"] = c - open_["comp"]
                where = None
            elif n == "boxw0":
                where, open_["write"] = "w", c
            elif n == "boxw1":
                if "write" in open_:
                    cur["write"] = c - open_["write"]
                    out.append(cur)
                cur, where = None, None
            elif where is None:
                continue
            elif n == "work":
                cur["work"], cur["way"] = x, "work"
            elif n in ("union", "far", "both", "alone", "restore"):
                cur["way"] = n
            elif n == "same0":
                cur["way"] = "same"                 # (.union or .far follows when it is not)
            elif n == "pcopy":
                cur["pairs_" + where] += x[0] * x[1]
                cur["ncopy_" + where] += 1
                cur["cops"].append((where, x[0], x[1]))
                open_["copy"] = c
            elif n == "cx":
                if "copy" in open_:
                    cur["copies_" + where] += c - open_.pop("copy")
            elif n == "planes":
                cur["bytes"] += x[0]
                cur["blur"] = cur["blur"] or x[1]
                open_["planes"] = c
            elif n == "shend":
                if "planes" in open_:
                    cur["planes"] += c - open_.pop("planes")
            elif n == "cov0":
                open_["cov"] = c
            elif n == "cov1":
                cur["cover"] += c - open_.pop("cov", c)
            elif n == "cov2":
                cur["under"] += 1
            elif n == "dues":
                open_["dues"] = c
            elif n == "nodue":
                cur["dues"] += c - open_.pop("dues", c)
            elif n in ("pwhole", "bpatch"):
                cur["patched"] = True
            elif n == "posew0":
                open_["posew"] = c
            elif n == "posew1":
                cur["posew"] += c - open_.pop("posew", c)
            elif n == "bands":
                cur["bands"] += 1
            elif n == "out":
                if self.outwho[x] == "ffv_covzone":
                    cur["puts"] += 1
                elif self.outs[x] == 2:
                    cur["outw"] += 1
                else:
                    cur["outb"] += 1
        return out


def kind(r):
    """An image's case, the dearest thing in it first."""
    if r["way"] == "idle":
        return "nothing to compose" if not r["posew"] else "no ball's compose, a pose to write"
    k = {"union": "crawl (the union)", "far": "further (the new box alone)", "same": "the same box",
         "both": "two boxes apart", "alone": "no old box", "restore": "no new box"}[r["way"]]
    if r["blur"]:
        k += ", a blur frame"
    if r["patched"]:
        k += ", a pose under it"
    elif r["posew"]:
        k += ", a pose beside it"
    if r["under"]:
        k += ", under the cover"
    return k


def stat(v):
    v = sorted(v)
    if not v:
        return "       -       -       -"
    top = v[-max(1, len(v) // 20):]
    return "%7.0f %7d %7.0f" % (sum(v) / len(v), v[int(len(v) * 0.95)] if len(v) > 1 else v[0], sum(top) / len(top))


def acc(r):
    """An image's accesses: (reads of video memory, writes of it, port writes)."""
    pairs = r["pairs_c"] + r["pairs_w"]
    return pairs + r["puts"], pairs + r["bytes"] + r["puts"], r["outb"] + 2 * r["outw"] + r["puts"]


def report(title, im):
    print("  %s: %d images" % (title, len(im)))
    print("    clocks an image (mean / 95th / mean of the dearest twentieth)")
    print("      the compose            %s" % stat([r["comp"] for r in im]))
    print("      the write after sync   %s" % stat([r["write"] for r in im]))
    print("      both                   %s" % stat([r["comp"] + r["write"] for r in im]))
    rd, wr, pt = zip(*[acc(r) for r in im])
    print("    accesses an image (the same three)")
    print("      video memory, read     %s" % stat(rd))
    print("      video memory, written  %s" % stat(wr))
    print("      ports written (bytes)  %s" % stat(pt))
    kinds = {}
    for r in im:
        kinds.setdefault(kind(r), []).append(r)
    print("    by case: images | compose: all, planes, copies (n), cover, owed, rest | write: all, copies (n), "
          "poses | reads, writes, ports")
    for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
        n = len(v)
        mean = lambda f: sum(f(r) for r in v) / n       # noqa: E731
        rest = mean(lambda r: r["comp"] - r["planes"] - r["copies_c"] - r["cover"] - r["dues"])
        a = [acc(r) for r in v]
        print("      %-58s %4d | %6.0f %5.0f %5.0f (%3.1f) %5.0f %4.0f %5.0f | %6.0f %5.0f (%3.1f) %5.0f | %4.0f %4.0f %3.0f"
              % (k, n, mean(lambda r: r["comp"]), mean(lambda r: r["planes"]), mean(lambda r: r["copies_c"]),
                 mean(lambda r: r["ncopy_c"]), mean(lambda r: r["cover"]), mean(lambda r: r["dues"]), rest,
                 mean(lambda r: r["write"]), mean(lambda r: r["copies_w"]), mean(lambda r: r["ncopy_w"]),
                 mean(lambda r: r["posew"]), sum(x[0] for x in a) / n, sum(x[1] for x in a) / n,
                 sum(x[2] for x in a) / n))


def fine_report(im, top=45):
    """Where the clocks go between one label and the next, for each way."""
    ways = {}
    for r in im:
        ways.setdefault(r["way"] + (" blur" if r["blur"] else "") + (" patched" if r["patched"] else
                        " posew" if r["posew"] else "") + (" under" if r["under"] else ""), []).append(r)
    for w, v in sorted(ways.items(), key=lambda kv: -len(kv[1])):
        tot = {}
        for r in v:
            for k, c in r["fine"].items():
                tot[k] = tot.get(k, 0) + c
        print("    --fine, %s (%d images): clocks an image from a label to the next one logged" % (w, len(v)))
        for k, c in sorted(tot.items(), key=lambda kc: -kc[1])[:top]:
            print("      %-28s %7.0f" % (k, c / len(v)))


def same(fa, fb):
    """Two --glass files of one replay, on two builds: every image whose ball and poses were asked
    for alike must leave the table's video memory alike, the displays' own rows apart."""
    import numpy as np
    A, B = pickle.loads(Path(fa).read_bytes()), pickle.loads(Path(fb).read_bytes())
    bad = 0
    boxes = A.get("boxes") or B.get("boxes")
    for rate in A["shots"]:
        a, b = A["shots"][rate], B["shots"].get(rate, [])
        # (the two builds' frames are not paced alike, and at every refresh one may compose an
        # image the other put off: the images are paired by what was asked, in order)
        import difflib
        ka = [x["args"] + (x["line"],) for x in a]
        kb = [y["args"] + (y["line"],) for y in b]
        pairs = [(m.a + k, m.b + k) for m in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_matching_blocks()
                 for k in range(m.size)]
        sa, sb, st = [], [], {}
        for seq, out in ((a, sa), (b, sb)):
            st = {}
            for x in seq:
                for k, v in x["poses"]:
                    if boxes is None or k in boxes or k > 255:
                        st[k] = v
                out.append(dict(st))
        n, cmp, diff, other = len(pairs), 0, 0, 0
        for i, j_ in pairs:
            x, y = a[i], b[j_]
            if sa[i] != sb[j_]:
                other += 1                      # (a pose asked an image on)
                continue
            cmp += 1
            ga = np.frombuffer(zlib.decompress(x["glass"]), dtype=np.uint8).reshape(4, 600, 80)
            gb = np.frombuffer(zlib.decompress(y["glass"]), dtype=np.uint8).reshape(4, 600, 80)
            d = (ga != gb).any(0)
            for dx, dy in A["disp"]:
                d[dy:dy + 48, dx:dx + 32] = False
            if d.any():
                diff += 1
                ys, xs = np.nonzero(d)
                if diff <= 12:
                    print("    %s image %d (%d): %d addresses differ, lines %d to %d, addresses %d to %d; the ball %s, "
                          "the view's line %d" % (rate, i, j_, d.sum(), ys.min(), ys.max(), xs.min(), xs.max(),
                                                  x["args"], x["line"]))
        n = min(len(a), len(b))
        print("  %s refresh: %d images; %d asked for alike on both builds and compared, %d of them differ; %d with "
              "a pose asked an image apart, %d with no like (a long image's roll frame)"
              % (rate, n, cmp, diff, other, n - len(pairs)))
        bad += diff
    return bad


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--same":
        sys.exit(1 if same(sys.argv[2], sys.argv[3]) else 0)
    ap = argparse.ArgumentParser()
    ap.add_argument("table", choices=["eh", "k640"])
    ap.add_argument("--rate", default="both", choices=["half", "every", "both"])
    ap.add_argument("--images", type=int, default=768)
    ap.add_argument("--fine", action="store_true", help="every label of the ball's routines logged")
    ap.add_argument("--turbo", action="store_true", help="at 14.3 MHz: no image is late, and two builds' "
                    "replays are image for image the same (for --glass at every refresh)")
    ap.add_argument("--asm", help="ffvga.asm as the tree in --dir was built from (another commit's)")
    ap.add_argument("--glass", help="the table's video memory after every image's write, for --same")
    ap.add_argument("--json", help="every image's record, for a model of another way")
    ap.add_argument("--dir", default=os.environ.get("FF_TESTDIR") or str(ROOT / "build/fftest"))
    a = ap.parse_args()
    tree = Path(a.dir)
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "BUILD=build/fftest", "FFTEST=1", "build/fftest/event360.img",
                        "build/fftest/640k-360.img"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ffe1.B = ffe2.TEST = tree
    if a.table == "k640":
        import ffk2
        ffk2.TEST = tree
        ffe2.SIM, ffe2.RECORD2, ffe2.BATCH = ffk2.KDIR, ffk2.RECORD2, ffk2.BATCH
        ffe2.boot, ffe2.normals, ffe1.Game = ffk2.boot, ffk2.normals, ffk2.Game
    dump = {}
    boot = ffe2.boot
    if a.turbo:                                  # MartyPC's --turbo: an XT's crystal undivided, 14.3 MHz
        import os88ui
        boot = lambda card: os88ui.boot("build/os8088-360.img", machine=ffe1.MACHINE[card], quick=True,  # noqa: E731
                                        apps=str(tree / ("640k-360.img" if a.table == "k640" else "event360.img")),
                                        extra=("--turbo",))
    with boot("vga") as ui:
        g = ffe1.Game(ui, "vga")
        g.start()
        m = g.m
        ffe2.normals(g)
        p = Prof(g, tree, a.fine, bool(a.glass), a.asm)
        shots = {}
        print("==== the VGA's ball, %s (MartyPC: its VGA charges no wait states - clocks are FLOORS; "
              "accesses are counts)" % {"eh": "Event Horizon", "k640": "640K"}[a.table])
        for rate, key, on in (("half", "Digit1", False), ("every", "Digit2", True)):
            if a.rate not in (rate, "both"):
                continue
            out = subprocess.run([sys.executable, "-c", ffe2.RECORD2, str(ffe2.SIM), "140", str(a.images), "4"],
                                 check=True, capture_output=True, text=True).stdout
            inputs = json.loads(out)[0]
            g.setting(key, ffe1.T.A["FFS_RATE2"], on)
            m.pause()
            m.write(g.eat("ffe_tn"), struct.pack("<H", 0))       # a new game
            m.write(g.eat("ffe_tgo"), b"\2")
            m.bp_exec(g.eat("..@ffe_t_tbatch")); m.run()
            assert m.wait_stop(60) == "breakpoint"
            m.bp_exec()
            s0 = g.state()
            im = p.images(p.replay(inputs))
            m.pause()
            s1 = g.state()
            m.run()
            report("the ball at %s refresh" % rate, im)
            if a.fine:
                fine_report(im)
            print("    retraces missed %d in %d frames" % (s1["miss"] - s0["miss"], s1["frames"] - s0["frames"]))
            dump[rate] = im
            shots[rate], p.shots = p.shots, []
        m.key("Escape"); m.advance(frames=30)   # host: guest frames, counted (the game leaves; nothing is read after)
    if a.glass:
        Path(a.glass).write_bytes(pickle.dumps(dict(shots=shots, disp=p.disp, boxes=p.boxes)))
    if a.json:
        Path(a.json).write_text(json.dumps(dump))


if __name__ == "__main__":
    main()
