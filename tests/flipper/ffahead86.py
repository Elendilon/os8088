#!/usr/bin/env python3
"""THE SOUND IN A FRAME'S OWN WAIT IS THE SOUND IT WAS (apps/flipper/ffsnd.inc fs_ahead; FLIPPER-SPEC 126.21), under Unicorn's 8086: no machine is booted.

    python3 tests/flipper/ffahead86.py [eh k640 esc ways] [--secs 60] [--seed 1] [--break acc|batch]

One game's worth of frames twice, the same periods and the same events (effects, songs cut in and back, stings, hangs, fittings): with fs_frame behind every frame, as the sound was and as the Christmas
cards have it; and as flipper.asm does it, most frames' sub-ticks and batch in the frame's own wait, by the period it will have, most of those sent there too, and what the period was more or less
given to fs_frame behind it. At every frame's end the song's clock is the same to the sub-tick, and what was written to the chip, register by register in its order, or what the speaker was told.
A frame that a sub-tick's end falls in the few counts of (or whose wait ran over a refresh more) has its last sub-tick behind it: there the song's time is compared, and the two are set alike.
  --break   the remainder's sign lost, or the batch begun anew behind the wait: it must go red
"""
import argparse
import random
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "ffprobe")]
CODE, STK, BANK, KERN = 0x1000, 0x3000, 0x4000, 0x0060
REFP = dict(eh=17025, k640=19912, esc=23864, ways=17025)                # (a refresh: a VGA's, a CGA's, a Hercules's)
STUB = """
    cpu 8086
    org 0
[map symbols %s]
%%include "os88api.inc"
%%include "drivers/sound/sndpkg.inc"
%%define OSAPI_SND_CAPS KERNEL_SEG:0F00h
%%define OSAPI_SND_FM KERNEL_SEG:0F10h
%%define OSAPI_SND_TONE KERNEL_SEG:0F20h
%%define OSAPI_DRV_CALL KERNEL_SEG:0F30h
t_end:
    hlt
%%assign T_BSS 0
%%macro FSVAR 2
    %%1 equ t_bss + T_BSS
    %%assign T_BSS T_BSS + (%%2)
%%endmacro
%%include "%s"
    align 16, db 0
t_bss:
    FS_VARS
    times 1024 db 0
"""
BREAKS = {"acc": ("    or dx, dx\n    js .have\n", "    or dx, dx\n    js .sub\n"), "batch": ("    mov bp, [fs_fmn]\n", "    xor bp, bp\n")}


def assemble(src, ahead):
    with tempfile.TemporaryDirectory(prefix="ffahead-") as d:
        d = Path(d)
        (d / "snd.inc").write_text(src)
        (d / "s.asm").write_text(("%define FS_AHEAD 1\n" if ahead else "") + STUB % (d / "s.map", d / "snd.inc"))
        subprocess.run(["nasm", "-f", "bin", "-w+error", "-I", str(ROOT) + "/", "-I", str(ROOT / "apps") + "/", "-o", str(d / "s.bin"), str(d / "s.asm")], check=True)
        sy = {f[2]: int(f[0], 16) for f in map(str.split, (d / "s.map").read_text().splitlines()) if len(f) == 3 and set(f[0]) <= set("0123456789ABCDEFabcdef")}
        return (d / "s.bin").read_bytes(), sy


def music(table):
    """-> (the sound part, the song parts, how many effects)"""
    if table == "eh":
        import ffmusic as F
        with tempfile.TemporaryDirectory() as d:
            F.emit(d)
            n = sum(1 for x in (Path(d) / "ffsndgen.inc").read_text().split("\n") if x.startswith("FSX_") and "equ" in x)
            return (Path(d) / "EHSND.BIN").read_bytes(), [(Path(d) / ("EHM%d.BIN" % i)).read_bytes() for i in range(len(F.SONGS))], n
    if table == "k640":
        sys.path.insert(0, str(ROOT / "docs/plans/floppy-flipper/k640/music"))
        import kmusic as K
        bank, songs, snd, parts = K.load()
        return snd, [parts[s.id] for s in songs], len(bank.sfx)
    if table == "esc":
        import ffesc as T
        import ffescshow as SH
    else:
        import ffsurf as T
        import ffsurfshow as SH
    T.describe()
    _, bank, songs, snd, parts = SH.music()
    return snd, [parts[s.id] for s in songs], len(bank.sfx)


class Rig:
    def __init__(self, src, ahead, snd, songs, arm):
        import unicorn
        import unicorn.x86_const as X
        self.X, self.said, self.arm = X, [], arm
        code, self.sy = assemble(src, ahead)
        self.u = u = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        u.mem_map(0, 0x100000)
        u.mem_write(CODE * 16, code)
        u.mem_write(KERN * 16 + 0xF00, b"\xCB" * 0x40)
        self.segs, at = [], BANK
        for b in [snd] + songs:
            u.mem_write(at * 16, b)
            self.segs.append(at)
            at += len(b) + 31 >> 4
        u.hook_add(unicorn.UC_HOOK_CODE, self.api, begin=KERN * 16 + 0xF00, end=KERN * 16 + 0xF3F)
        self.poke("fs_mode", 1 if arm == "spk" else 0)
        self.call("fs_open", AX=self.segs[0])
        assert self.peek("fs_arm") == (1 if arm == "spk" else 2), "the arm that opened is not the one asked for"

    def r(self, n, v=None):
        k = getattr(self.X, "UC_X86_REG_" + n)
        if v is None:
            return self.u.reg_read(k)
        self.u.reg_write(k, v & 0xFFFF)

    def api(self, u, at, size, _):
        w = at - KERN * 16
        cf = 0
        if w == 0xF00:
            self.r("AX", 0x7FFF), self.r("BX", 1)
        elif w == 0xF20:
            self.said.append(("tone", self.r("AX"), self.r("CX")))
        elif w == 0xF30:
            if self.r("BX") & 255 == 0:
                self.r("AX", int.from_bytes(b"SD", "little"))   # (SND_SIG)
            else:
                b = u.mem_read(self.r("ES") * 16 + self.r("SI"), 2 * self.r("CX"))
                self.said += [(b[i], b[i + 1]) for i in range(0, len(b), 2)]
        self.r("EFLAGS", self.r("EFLAGS") & ~1 | cf)

    def call(self, name, **regs):
        for k, v in dict(dict(CS=CODE, DS=CODE, ES=CODE, SS=STK, SP=0xFFFC, BP=0x5A5A, EFLAGS=2), **regs).items():
            self.r(k, v)
        self.u.mem_write(STK * 16 + 0xFFFC, struct.pack("<H", self.sy["t_end"]))
        self.u.emu_start(CODE * 16 + self.sy[name], CODE * 16 + self.sy["t_end"], count=200000)
        assert self.r("IP") == self.sy["t_end"] and self.r("SP") == 0xFFFE and self.r("BP") == 0x5A5A, name

    def peek(self, n, size=1):
        return int.from_bytes(self.u.mem_read(CODE * 16 + self.sy[n], size), "little")

    def poke(self, n, v, size=1):
        self.u.mem_write(CODE * 16 + self.sy[n], v.to_bytes(size, "little"))


def events(r, songs, fx):
    """A frame's events, as ff_heard has them: an effect, the music's, one that waits, a hang."""
    out = []
    if r.random() < .12:
        out.append(("fs_sfx", dict(AX=r.randrange(fx) | r.choice((0, 0, 0, 2, 5)) << 8, DX=r.choice((0, 0, 20, 60)))))
    q = r.random()
    if q < .004:
        out.append(("fs_sting", dict(DX=r.randrange(1, songs + 1))))
    if .002 < q < .007:
        out.append(("fs_cut", dict(DX=r.randrange(songs + 1), AX=r.randrange(4))))
    if .007 < q < .01:
        out.append(("fs_back", dict(AX=r.choice((0, 1, 4, 5)))))
    if r.random() < .01:
        out.append(("fs_after", dict(AX=r.randrange(fx))))
    if r.random() < .002:
        out.append(("fs_hang", dict(DX=r.randrange(5, 90))))
    return out


def play(table, arm, secs, seed, broken):
    src = (ROOT / "apps/flipper/ffsnd.inc").read_text()
    new = src
    if broken:
        assert src.count(BREAKS[broken][0]) == 1
        new = src.replace(*BREAKS[broken])
    snd, songs, fx = music(table)
    a, b, r, ref = Rig(src, False, snd, songs, arm), Rig(new, True, snd, songs, arm), random.Random("%s %d" % (table, seed)), REFP[table]
    fits = snd[2] == 3
    wrong, regs, n = [], ({}, {}), dict(frames=0, ahead=0, sent=0, split=0, writes=0)
    for q in (a, b):
        q.call("fs_song", DX=q.segs[1])
    for i in range(int(secs * 1193182 / (2 * ref))):
        k = 3 if r.random() < .05 else 2
        period, ev = k * ref + r.randint(-60, 60), events(r, len(songs), fx)
        over = r.random() < .01                        # (the wait was not long enough after all: a refresh more)
        if over:
            period += ref
        fit, when = r.randrange(4) if fits and r.random() < .01 else None, r.random()
        for q in (a, b):
            q.said = []
            if fit is not None:
                q.poke("fs_fit", fit)
            for name, regs_ in ev:
                regs_ = dict(regs_)
                if name in ("fs_sting", "fs_cut"):
                    regs_["DX"] = q.segs[regs_["DX"]] if regs_["DX"] else 0
                q.call(name, **regs_)
        a.call("fs_frame", AX=period, DX=period >> 16)
        n["frames"] += 1
        rest, steps = period, 0
        if when < .85:
            n["ahead"] += 1
            t0 = b.peek("fs_acc", 2)
            b.call("fs_ahead", AX=k * ref, DX=k * ref >> 16)
            rest -= k * ref
            if arm == "fm" and when < .75:
                b.call("fs_aheadmake")
            if when < .6:
                n["sent"] += 1
                b.call("fs_aheadsend")
            acc = b.peek("fs_acc", 2)
            steps = not 0 <= (acc - 65536 if acc > 32767 else acc) + rest < 21845 or t0 > 32767
        b.call("fs_frame", AX=rest, DX=rest >> 16)
        n["split"] += bool(steps)
        if steps:                                      # (what the cap left, and an effect that waited, may come in the other order: what it came to is held, then set right)
            at = [q.peek("fs_nsub", 2) * 21845 + (q.peek("fs_acc", 2) ^ 32768) - 32768 for q in (a, b)]      # (a sub-tick some 60 counts early is one, and the rest under 0)
            if at[0] != at[1]:
                wrong.append("frame %d, in two goes: the song is at %d counts, not %d" % (i, at[1], at[0]))
            first, size = a.sy["fs_mode"], a.sy["fs_owed"] + 1 - a.sy["fs_mode"]
            b.u.mem_write(CODE * 16 + b.sy["fs_mode"], bytes(a.u.mem_read(CODE * 16 + first, size)))
            b.poke("fs_fmn", 0, 2)
            b.said = list(a.said)
        n["writes"] += len(a.said)
        for q, s in zip((a, b), regs):
            for w in q.said:
                s[w[0]] = w[1:]
        if a.peek("fs_nsub", 2) != b.peek("fs_nsub", 2):
            wrong.append("frame %d: the song's clock is %d, not %d" % (i, b.peek("fs_nsub", 2), a.peek("fs_nsub", 2)))
        if a.said != b.said:
            wrong.append("frame %d: %s, not %s" % (i, b.said[:12], a.said[:12]))
        if regs[0] != regs[1]:
            wrong.append("frame %d: registers %s" % (i, {k: (regs[1].get(k), v) for k, v in regs[0].items() if regs[1].get(k) != v}))
        if len(wrong) > 5:
            break
    drift = b.peek("fs_acc", 2) - a.peek("fs_acc", 2)
    print("%-5s %-3s %d frames, %d ahead, %d of them sent there; %d with a sub-tick behind the wait; %d writes; the song at %d and %d, the rest of a sub-tick %+d counts apart: %s" % (
        table, arm, n["frames"], n["ahead"], n["sent"], n["split"], n["writes"], a.peek("fs_nsub", 2), b.peek("fs_nsub", 2), drift, "WRONG" if wrong else "the same"))
    for w in wrong:
        print("   ", w)
    return bool(wrong)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tables", nargs="*", default=[])
    ap.add_argument("--secs", type=float, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--break", dest="broken", choices=BREAKS)
    a = ap.parse_args()
    if len(a.tables) != 1:                         # (each table's tools put their own sequencer in ffmusic's place)
        more = ["--secs", str(a.secs), "--seed", str(a.seed)] + (["--break", a.broken] if a.broken else [])
        return max(subprocess.run([sys.executable, __file__, t] + more).returncode for t in a.tables or REFP)
    return 1 if sum(play(a.tables[0], arm, a.secs, a.seed, a.broken) for arm in ("fm", "spk")) else 0


if __name__ == "__main__":
    sys.exit(main())
