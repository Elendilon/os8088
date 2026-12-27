#!/usr/bin/env python3
"""Floppy Flipper: WHAT A CGA'S AND A HERCULES'S MODULE MAKES OF THE BALL (FLIPPER-SPEC 122).

    python3 tests/flipper/ffball.py [cga|herc ...] [--break shift]

Asked of the guest at a launch's first frame.
  A CGA: every frame and mask at four shifts, the file's shifted on the host, byte for byte.
  A Hercules: a roll frame is in memory as the file has it, its words turned, and is shifted as it is laid; a blur frame
  is strips, for each shift, that the module makes as it starts:
    the segment is the file's chunk up to the blur frames, and then tools/fftable.py's strips() of them, all 96, each
        where [ffv_bix] says;
    each of the 152 frames at each shift, by the module's own ffv_shift (called on the stopped guest), is the file's
        frame shifted on the host: the pixels, and a blur's mask. The roll frames twice: out of the shifts that are ready, and
        turned, as where memory is short;
    the shifts that are ready (FFL_BALL1), all three on a 640KB machine: every frame of each, byte for byte.
--break shift: one shift made wrong, by a byte of the module written as it starts.
FF_NOBUILD=1: build/ is there already.
"""
import argparse
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88ui              # noqa: E402
import ffe1                # noqa: E402

T, A = ffe1.T, ffe1.T.A


def shifted(rows, s, fill):
    """Rows of bytes, two bits a world pixel, s pixels right, in six bytes."""
    out = bytearray()
    for r in rows:
        v = int.from_bytes(r + bytes([fill]) * (6 - len(r)), "big") | (fill > 0) * 255 << 48
        out += (v >> 2 * s & (1 << 48) - 1).to_bytes(6, "big")
    return bytes(out)


def stream(runs):
    """fftable.strips()'s as the module writes them."""
    at, out = "mok", bytearray()
    for k, n, words in runs:
        out += bytes([2 * sum(at.index(c) << 2 * (2 - i) for i, c in enumerate(k)), n])
        out += b"".join(w.to_bytes(2, "big") for w in words)
    return bytes(out) + b"\0\0"


def run(card, spoil):
    chunk = T.ball_chunk(card)
    rh, bh = chunk[A["FFB_RH"]], chunk[A["FFB_BH"]]
    roll = A["FFB_HEAD"] + 4 * rh
    blur = roll + A["FFB_NROLL"] * 4 * rh
    want, size = T.strips(card, chunk) if card == "herc" else (None, 0)
    bad = 0
    with os88ui.boot("build/os8088-360.img", apps="build/event360.img", machine=ffe1.MACHINE[card], quick=True) as ui:
        g = ffe1.Game(ui, card)
        m = g.m
        if spoil:
            m.pause()
            m.bp_exec(g.at("ff_main.start"))       # (behind FFV_INIT: so its table is written, and it is called again below)
            m.bp_exec(g.at("ff_main.m1"))
            m.run()
            m.key("Enter")
            assert m.wait_stop(120) == "breakpoint"
            v = m.lin(g.word(g.at("ff_vds")), 0)
            if card == "cga":                      # (the first rotation of the first copy's is one of the register by itself)
                c = m.read(v + g.v["ffv_four"], 120)
                m.write(v + g.v["ffv_four"] + c.index(b"\xD1\xD8"), b"\xD1\xC8")
            else:                                  # (one shift's loop for another)
                m.write(v + g.v["ffv_sht5"] + 2, m.read(v + g.v["ffv_sht5"] + 4, 2))
            m.bp_exec(g.at("..@ff_t_loaded"))
            m.run()
            assert m.wait_stop(120) == "breakpoint"
            g.vbase = v
        else:
            g.start()
            g.stop(g.at("..@ff_t_frame"), 60)
        seg = g.word(g.at("ff_link") + A["FFL_BALL0"])
        if card == "cga":
            four = lambda at, w, h, fill: [shifted([chunk[at + w * r:][:w] for r in range(h)], s, fill) for s in range(4)]       # noqa: E731
            exp = bytes(chunk[:A["FFB_HEAD"]]) + b"".join(four(A["FFB_HEAD"], 4, rh, 255))
            exp += b"".join(v for f in range(A["FFB_NROLL"]) for v in four(roll + 4 * rh * f, 4, rh, 0))
            for f in range(A["FFB_NBLUR"]):
                a = blur + 10 * bh * f
                exp += b"".join(v for q in zip(four(a, 5, bh, 255), four(a + 5 * bh, 5, bh, 0)) for v in q)
            got = m.read(m.lin(seg, 0), len(exp))
            off = sum(a != b for a, b in zip(got, exp))
            print("  cga: the ball %d bytes in memory, 153 masks and frames and 24 more at four shifts: %d bytes are not the host's" % (len(exp), off))
            return off
        got = m.read(m.lin(seg, 0), blur + size)
        turned = bytearray(chunk[:blur])            # (each word's first byte the high one: ffv_rmake)
        turned[roll::2], turned[roll + 1::2] = chunk[roll + 1:blur:2], chunk[roll:blur:2]
        if got[:blur] != bytes(turned):
            print("  %s: the roll frames are not the file's" % card)
            bad += 1
        ix = struct.unpack("<96H", m.read(g.vat("ffv_bix"), 192))
        off = [i for i in range(96) if got[ix[i]:][:len(stream(want[i // 4][i % 4]))] != stream(want[i // 4][i % 4])]
        print("  %s: the ball %d bytes, %d of them the blur frames' strips; %d of 96 are not the host's" % (card, len(got), size, len(off)))
        bad += len(off)
        more = g.word(g.at("ff_link") + A["FFL_BALL1"])
        n = struct.unpack("<H", m.read(m.lin(more, 0), 2))[0] if more else 0
        rdy = m.read(g.vat("ffv_rdy"), 8)
        for s, at in enumerate(struct.unpack("<4H", rdy)):
            if at != 0xFFFF:
                n -= 1
                exp = b"".join(shifted([chunk[roll + 4 * rh * f + 4 * r:][:4] for r in range(rh)], s, 0) for f in range(A["FFB_NROLL"]))
                off = sum(a != b for a, b in zip(m.read(m.lin(more, at), len(exp)), exp))
                print("  %s: shift %d ready, %d bytes, %d not the host's" % (card, s, len(exp), off))
                bad += off > 0
        if n or rdy == b"\xFF" * 8:
            print("  %s: %d shifts more were claimed than are ready, or none was" % (card, n))
            bad += 1
        # each frame by the module's own routine, called in the stopped guest
        vcs, ret = g.word(g.at("ff_vv") + 2), g.v["ffv_shift1"]
        loop = g.vbase + g.v["ffv_buf0"]
        m.write(loop, b"\xFC\xE8" + struct.pack("<h", ret - g.v["ffv_buf0"] - 4) + b"\xEB\xFE")
        vds = g.word(g.at("ff_vds"))
        wrong, q = 0, m.regs()
        ways = [(f, True) for f in range(A["FFB_NROLL"])] + [(f, False) for f in range(A["FFB_NROLL"] + A["FFB_NBLUR"])]
        for f, ready in ways:
            if not f:
                m.write(g.vat("ffv_rdy"), rdy if ready else b"\xFF" * 8)
                m.write(g.vat("ffv_shk"), b"\xFF\xFF")
            for s in range(4):
                m.cmd(cmd="park", cs=vcs, ip=g.v["ffv_buf0"])
                for r, v in dict(ax=f, bx=s, ds=vds, es=vds, ss=q["ss"], sp=q["sp"], flags=2).items():
                    m.setreg(r, v)
                m.bp_exec(loop + 4)
                m.run()
                assert m.wait_stop(20) == "breakpoint", "the module's routine never came back"
                if f < A["FFB_NROLL"]:
                    a = roll + 4 * rh * f
                    ok = m.read(g.vat("ffv_shp"), 6 * rh) == shifted([chunk[a + 4 * r:][:4] for r in range(rh)], s, 0)
                else:
                    a = blur + 10 * bh * (f - A["FFB_NROLL"])
                    mk = shifted([chunk[a + 5 * r:][:5] for r in range(bh)], s, 255)
                    px = shifted([chunk[a + 5 * bh + 5 * r:][:5] for r in range(bh)], s, 0)
                    ok = m.read(g.vat("ffv_shm"), 12 * bh) == mk + px
                wrong += not ok
        print("  %s: %d frames at 4 shifts made by the module: %d wrong" % (card, f + 1, wrong))
        bad += wrong
        m.bp_exec()
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["cga", "herc"])
    ap.add_argument("--break", dest="spoil", choices=("shift",))
    a = ap.parse_args()
    os.chdir(ROOT)
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "build/event360.img"], check=True, stdout=subprocess.DEVNULL)
    bad = sum(run(c, a.spoil) for c in a.cards or ["cga", "herc"])
    print("RED" if bad else "green")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
