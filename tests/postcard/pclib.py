"""What the Christmas demos' checks share (docs/POSTCARD-SPEC.md 10): the machine with the show on it, the engine's state
read out of the guest, and what the host says the glass must be in that state."""
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import fspack              # noqa: E402
import os88geom as G       # noqa: E402
import os88marty as M      # noqa: E402

MACHINE = "os8088_xt_vga"
COUNTS = 19982                                  # PIT counts a refresh
REF = COUNTS * 4                                # clocks
NAME, VIEW = "postcard", 240                    # the package, and the lines that are seen


def tall():
    """These checks for FIRESIDE, the same engine with 200 lines at 70 Hz over a taller picture."""
    global COUNTS, REF, NAME, VIEW
    COUNTS, NAME, VIEW = 17025, "fireside", 200
    REF = COUNTS * 4


def syms(path):
    """A map: label -> offset."""
    out = {}
    for line in Path(path).read_text().splitlines():
        t = line.split()
        if len(t) == 3:
            try:
                out[t[2]] = int(t[0], 16)
            except ValueError:
                pass
    return out


class Show:
    """A booted machine, the package open from drive B: and its show begun."""

    def __init__(self, ui, build):
        self.ui, self.m = ui, ui.m
        self.s = syms(Path(build) / (NAME + ".map"))
        self.seg = None

    def open(self):
        """The package started; the show follows by itself. Stops at the bracket's first work."""
        ui, m = self.ui, self.m
        ui.open_drive("B")
        fm = ui.disk_window()
        i, _ = ui.entry(NAME.upper() + ".O88")
        have = {w.i for w in ui.windows()}
        row = ui.scroll_to(i)
        x, y = ui.row_xy(fm, row)
        self.t0 = m.status()["cycles"]
        ui.mo.dblclick(x, y, settle=0)

        def up():
            for w in ui.windows():
                if w.i not in have:
                    return w
        for _ in range(600):
            w = up()
            if w:
                break
            m.advance(frames=6)
        else:
            raise AssertionError("no window of the package's came")
        self.wini = w.i
        self.rebase()

    def rebase(self):
        m = self.m
        self.seg = struct.unpack("<H", m.read(m.sym("wm_wins") + self.wini * G.WIN_SIZE + G.W_SEG, 2))[0]
        self.base = m.lin(self.seg, 0)

    def at(self, n):
        return self.base + self.s[n]

    def word(self, n):
        return struct.unpack("<H", self.m.read(self.at(n), 2))[0]

    def byte(self, n):
        return self.m.read(self.at(n), 1)[0]

    def stop(self, n, limit=240):
        m = self.m
        m.bp_exec(self.at(n) if isinstance(n, str) else n)
        m.run()
        got = m.wait_stop(limit)
        assert got == "breakpoint", "never came to %s (%s)" % (n, got)
        return m.status()["cycles"]

    def made(self):
        """Is the loader done? (Of cards: the next one lies ready)"""
        return self.byte("pc_ready") != 0xFF if VIEW == 240 else bool(self.byte("fi_made"))

    # -- the engine's state, all at once
    def state(self):
        m = self.m
        a, b = self.s["fi_zero"], self.s["fi_zeroend"]
        z = m.read(self.base + a, b - a)

        def w(n, k=0):
            return struct.unpack_from("<H", z, self.s[n] - a + 2 * k)[0]

        def c(n):
            return z[self.s[n] - a]
        sc = struct.unpack("<H", m.read(self.at("fi_sc"), 2))[0]
        st = dict(cam=w("fi_camsh"), next=w("fi_camwr"), refs=w("fi_refs"), miss=w("fi_miss"), torn=w("fi_torn"), now=w("fi_now"), ma=w("fi_ma") // 2, mb=w("fi_mb") // 2, mix=c("fi_mix"), fade=c("fi_fade"),
                  zone=c("fi_zone"), left=w("fi_sleft"), nseg=c("fi_nseg"), nclip=c("fi_nclip"), blk=c("fi_blk"), pc=w("fi_scr") - w("fi_scr0"), cact=c("fi_cact"), lit=c("fi_lit"), clips=c("fi_clips"),
                  play=c("fi_play"), scene=c("fi_scene"), song=c("fi_song"), owed=c("fi_owed"), man=c("fi_man"), stand=c("fi_stand"), to=c("fi_sto"), uclip=w("fi_uclip"), oclip=w("fi_oclip"))
        st["held"] = VIEW == 240 and c("pc_held")
        if VIEW == 240:                         # (a card's lines are counted from its page's first)
            st["cam"], st["next"] = st["cam"] - w("pc_line"), st["next"] - w("pc_line")
        st["count"] = (struct.unpack("<H", m.read(self.at("fi_clk"), 2))[0] - w("fi_base")) & 0xFFFF
        base = m.lin(sc, 0)
        sg = m.read(base + w("fi_oseg"), 34 * st["nseg"])
        st["segs"] = [dict(start=sg[i], n=sg[i + 1], kind=sg[i + 2], zone=sg[i + 3], stride=struct.unpack_from("<H", sg, i + 12)[0], cur=struct.unpack_from("<H", sg, i + 24)[0], owe=sg[i + 27])
                      for i in range(0, len(sg), 34)]
        cl = m.read(base + st["oclip"], 40 * st["nclip"]) if st["nclip"] else b""
        st["g"] = [cl[i + 14] for i in range(0, len(cl), 40)]
        st["t"] = [cl[i + 15] for i in range(0, len(cl), 40)]
        return st

    def glass(self):
        """The last frame the card finished: 200 x 320 x 3 (a card of Postcards: 240)."""
        wd, ht, rgb = self.m.fbuf()
        a = np.frombuffer(rgb, np.uint8).reshape(ht, wd, 3)
        return a[::2, ::2][:VIEW, :320].astype(np.int16)

    def shot(self, name):
        wd, ht, rgb = self.m.fbuf()
        M.write_png_rgb(str(name), wd, ht, rgb)


class Host:
    """The document, as the glass must have it."""

    def __init__(self, path):
        self.sc = fspack.Scene(path, say=lambda *a: None)
        self.doc, self.segs = self.sc.doc, self.sc.segs
        self.dac = np.zeros((256, 3), np.int32)
        nm = len(self.doc.moods)
        self.tab = []                           # a stretch's colours: mood, frame, n, 3
        for s in self.segs:
            if "flick" in s:
                a, n = s["flick"]
                self.tab.append([np.array([(8 * a["rgb"][m][:n].astype(int) + (a["glow"][m][:n].astype(int) - a["rgb"][m][:n].astype(int)) * lv + 4) >> 3 for lv in range(9)]) for m in range(nm)])
            else:
                self.tab.append([np.asarray(q, np.int32) for q in s["rgb"]])

        self.pose = [{v: k for k, v in getattr(c, "renum", {0: 0}).items()} for c in self.sc.clips]

    def named(self, st):
        """The state with the document's numbers for its poses: the file's are the order they are made in."""
        st["g"] = [q[k] for q, k in zip(self.pose, st["g"])]
        st["t"] = [q[k] for q, k in zip(self.pose, st["t"])]
        i = (st["uclip"] - st["oclip"]) // 40
        if st["left"] and 0 <= i < len(self.pose):
            st["to"] = self.pose[i][st["to"]]
        return st

    def step(self, st, all_=False):
        """The DAC after the blank that follows this state. all_: whatever is seen is there, as after a while it is (what is
        owed just then comes in the refreshes after)."""
        k = max(0, st["mix"] - 1)
        fa, fb = (16 - k) * st["fade"], k * st["fade"] if st["mix"] else 0
        for s, t in zip(st["segs"], self.tab):
            if s["zone"] not in (0, st["zone"]):
                continue
            f = s["cur"] // s["stride"]
            a, b = t[st["ma"]][f], t[st["mb"]][f]
            v = (a * fa + 128 >> 8) + (b * fb >> 8 if st["mix"] else 0)
            i, n = s["start"], s["n"] if all_ else s["owe"]
            self.dac[i:i + n] = v[:n]

    def long(self, name, *pairs_st):
        """Is the clip `name` in a step that takes longer than the beam gives?"""
        *pairs, st = pairs_st
        for i, c in enumerate(self.sc.clips):
            if c.name == name:
                go = c.next_step()
                got = [(x[i], y[i]) for x, y in pairs if x[i] != y[i]]
                if st["left"] and st["uclip"] == st["oclip"] + 40 * i:
                    got.append((st["g"][i], st["to"]))
                return any(p in go and c.window(*go[p])[3] for p in got)
        return False

    def view(self, cam, poses):
        """The lines that are seen, of indices with these poses."""
        d = self.doc
        im = d.plate[cam:cam + VIEW].copy()
        for c, k in zip(self.sc.clips, poses):
            a, b = max(cam, c.y), min(cam + VIEW, c.y + c.h)
            if a < b:
                own = d.owner[a:b, c.x0:c.x1] == c.i
                im[a - cam:b - cam, c.x0:c.x1][own] = c.im[k][a - c.y:b - c.y][own]
        return im

    def rows(self, g, c, i, cam, p, q, dac):
        """The clip's lines in the view: which pose does each show?"""
        d, out = self.doc, []
        poses = [0] * len(self.sc.clips)
        own = d.owner[cam:cam + VIEW] == i
        im = []
        for k in (p, q):
            poses[i] = k
            im.append(dac[self.view(cam, poses)])
        for y in range(max(0, c.y - cam), min(VIEW, c.y + c.h - cam)):
            m = own[y] & (im[0][y] != im[1][y]).any(-1)
            o, n = (g[y][m] == im[0][y][m]).all(), (g[y][m] == im[1][y][m]).all()
            out.append("." if not m.any() else "o" if o else "n" if n else "x")
        return out

    def wrong(self, glass, cam, was, now, dac, st=None):
        """Pixels that are neither the clip's old pose nor its new one, whole: [(what, how many)]. st: the state at
        that refresh's end: a step under way then may have written all that is seen of it."""
        d, out = self.doc, []
        rgb = dac[self.view(cam, now)]
        old = dac[self.view(cam, was)] if list(was) != list(now) else rgb
        g = to6(glass)
        bad, bad0 = (g != rgb).any(-1), (g != old).any(-1)
        if st and st["left"]:
            to = list(now)
            to[(st["uclip"] - st["oclip"]) // 40] = st["to"]
            bad1 = (g != dac[self.view(cam, to)]).any(-1)
        else:
            bad1 = bad
        own = d.owner[cam:cam + VIEW]
        n = int(bad[own < 0].sum())
        if n:
            r = np.flatnonzero((bad & (own < 0)).any(1))
            out.append(("plate, rows %d to %d" % (r[0], r[-1]), n))
        for c in self.sc.clips:
            m = own == c.i
            if m.any():
                n = min(int(bad[m].sum()), int(bad0[m].sum()), int(bad1[m].sum()))
                if n:
                    out.append((c.name, n))
        return out


def nudge(sh):
    """A wait of the script's is over, and a song at its last bars: the show hurries on."""
    if sh.byte("fi_blk") == 3:
        sh.m.write(sh.at("fi_until"), struct.pack("<H", sh.word("fi_now")))
    if not sh.byte("fi_sil") and sh.byte("fs_live") and sh.byte("fs_ord") < sh.byte("fs_olen") - 3:
        sh.m.write(sh.at("fs_ord"), bytes([sh.byte("fs_olen") - 3]))


def hurry(sh, host, clip, seq, secs=400):
    """...on to where the script plays the sequence `seq` of the clip `clip`."""
    c = next(c for c in host.sc.clips if c.name == clip)
    want, at = c.seqs.index(seq), None
    t0 = sh.m.status()["cycles"]
    while (sh.m.status()["cycles"] - t0) / M.GUEST_HZ < secs:
        sh.m.advance(frames=5)
        at = sh.m.lin(sh.word("fi_sc"), sh.word("fi_oclip") + 40 * c.i + 16)
        if sh.m.read(at, 1)[0] == want:
            return
        nudge(sh)
    raise AssertionError("%s never played %s in %d s" % (clip, seq, secs))


def to6(a):
    """The glass's 0..255 back to the DAC's 0..63 (either way a card may widen them)."""
    return (a.astype(np.int32) >> 2)
