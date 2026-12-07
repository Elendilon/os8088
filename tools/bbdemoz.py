#!/usr/bin/env python3
"""Bounce Bonanza's shipped demos as BIT STREAMS (SPEC.md 142.14.7.7).

A course's shipped demo part is eight zero bytes, then a BZR1 log's 16-byte
header exactly as it is, then its runs as a bit stream, MSB first: for each run the key byte's RANK in a
move-to-front list of the 128 key bytes and then the run's count, each an
Elias gamma code in its interleaved form (a 1 and a data bit while bits
remain, a 0 to end, the leading 1 implied).  The list starts
7Fh, 00h, 01h ... 7Eh; a run's key moves to the front, so the rank is at
least 1 (consecutive runs never share a key, and 7Fh - all seven bits -
is no key a shipped demo holds).  The guest (bz_rin's decode arm) expands
the stream into the runs of the session's log in the kit's tail, with the
list at the tail's last 128 bytes, so the log it builds is the BZR1 log
byte for byte.  The zeros are there because a stream alone does not pack:
os88pkg refuses an OP_COMP row that does not get smaller (SPEC.md 20.12.7),
and eight zeros make it pay under LZB and LZ4 alike, so the rows stay
OP_COMP and the package carries no plain-lazy arm (SPEC.md 20.12.7.4) for
them.  The title's part, BZTDEMO.BZZ, keeps its layout with each log
packed and no zeros: its start blocks pay for it.

This tool reads bbcourse.py's art (BZR1 logs, unchanged) and writes what
the package ships beside it:

    python3 tools/bbdemoz.py ART        ART/BZD<NAME>.BZZ, ART/BZTDEMO.BZZ and
                                        ART/bzpartz.lst (bzparts.lst with
                                        each shipped demo's .BZZ)
    python3 tools/bbdemoz.py --selfcheck [ART]

The log files stay BZR1, so every reader of the art (the model's replays,
the rows) reads what it always read.
"""

import argparse
import os
import re
import struct
import sys

RLOG_HDR = 16                   # BZR_RUNS
RLOG_SIZE = 4096                # BZR_SIZE
MTF_N = 128                     # the key bytes: bit 7 is never set (SPEC.md 142.11.8.2)
MTF_AT = RLOG_SIZE - MTF_N      # BZR_MTF: the list, the kit tail's last 128 bytes
RUNMAX = (MTF_AT - RLOG_HDR) // 2   # the runs a stream may expand to below the list
TILT = 4                        # +6 bit 2: runs of three bytes (SPEC.md 142.14.8.3)
SENT = 0x7F                     # the list's first entry, which no shipped key is
ZPAD = 8                        # BZR_ZPAD: a course demo part's zeros


class Refused(Exception):
    pass


def mtf0():
    return [(i - 1) & 0x7F for i in range(MTF_N)]


def _gamma(bits, v):
    """v >= 1, interleaved: (1, bit) per bit below the leading 1, then 0"""
    for i in range(v.bit_length() - 2, -1, -1):
        bits += (1, (v >> i) & 1)
    bits.append(0)


def pack_log(log, what="a demo"):
    """a BZR1 keyboard log -> the shipped part's bytes (header + stream)"""
    if len(log) < RLOG_HDR or log[:4] != b"BZR1":
        raise Refused("%s: not a BZR1 log" % what)
    fl = log[6]
    n = struct.unpack_from("<H", log, 12)[0]
    if fl & TILT:
        raise Refused("%s: a TILT log (runs of three bytes); a shipped demo is a keyboard log" % what)
    if not 1 <= n <= RUNMAX:
        raise Refused("%s: %d runs; a shipped demo holds 1 - %d (the list takes the tail's last %d bytes)"
                      % (what, n, RUNMAX, MTF_N))
    if len(log) != RLOG_HDR + 2 * n:
        raise Refused("%s: %d bytes for %d runs" % (what, len(log), n))
    lst, bits = mtf0(), []
    for i in range(n):
        k, c = log[RLOG_HDR + 2 * i], log[RLOG_HDR + 2 * i + 1]
        if k >= SENT or not c:
            raise Refused("%s: run %d: key %02Xh count %d" % (what, i, k, c))
        r = lst.index(k)
        if r < 1:
            raise Refused("%s: run %d repeats run %d's key %02Xh" % (what, i, i - 1, k))
        _gamma(bits, r)
        del lst[r]
        lst.insert(0, k)
        _gamma(bits, c)
    bits += [0] * (-len(bits) % 8)
    body = bytes(int("".join(map(str, bits[j:j + 8])), 2) for j in range(0, len(bits), 8))
    return bytes(log[:RLOG_HDR]) + body


def pays(part, what):
    """refuse a part that LZB or LZ4 would not make smaller (os88pkg's OP_COMP rule, SPEC.md 20.12.7)"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import os88lz
    for fid, fmt in ((os88lz.LZB, "LZB"), (os88lz.LZ4, "LZ4")):
        z = os88lz.compress(part, fid, filt=True, deep=os88lz.LZB_DEEP if fid == os88lz.LZB else 0)
        if len(z) >= len(part):
            raise Refused("%s: %s packs its %d bytes to %d: the row's OP_COMP would refuse it (ZPAD)"
                          % (what, fmt, len(part), len(z)))
    return part


def demo_part(log, what="a demo"):
    """a course's demo part: ZPAD zeros and the packed log, checked to pay"""
    return pays(bytes(ZPAD) + pack_log(log, what), what)


def unpack_log(part, at=0):
    """the guest's decode, step for step: (the log's bytes, the stream's end)"""
    head = bytes(part[at:at + RLOG_HDR])
    n = struct.unpack_from("<H", head, 12)[0]
    pos = [at + RLOG_HDR, 0, 0]           # the next byte, the tag, its bits left

    def bit():
        if not pos[2]:
            pos[1], pos[2] = part[pos[0]], 8
            pos[0] += 1
        pos[2] -= 1
        return (pos[1] >> pos[2]) & 1

    def gamma():
        v = 1
        while bit():
            v = 2 * v + bit()
        return v & 0xFFFF

    lst, runs = mtf0(), bytearray()
    for _ in range(n):
        r = gamma()
        k = lst[r & 0x7F]
        del lst[r & 0x7F]
        lst.insert(0, k)
        runs += bytes((k, gamma() & 0xFF))
    return head + bytes(runs), pos[0]


def pack_title(bzt, tstart):
    """BZTDEMO.BIN ('BZT1', the count, the steps, a word offset a demo; each demo its START BLOCK and its
    BZR1 log) -> the same layout, each log packed"""
    if bzt[:4] != b"BZT1":
        raise Refused("BZTDEMO.BIN: not BZT1")
    nd = struct.unpack_from("<H", bzt, 4)[0]
    offs = list(struct.unpack_from("<%dH" % nd, bzt, 8)) + [len(bzt)]
    head = 8 + 2 * nd
    out, blobs = bytearray(bzt[:8]), []
    for i in range(nd):
        blob = bzt[offs[i]:offs[i + 1]]
        blobs.append(blob[:tstart] + pack_log(blob[tstart:], "title demo %d" % (i + 1)))
    off = head
    for b in blobs:
        out += struct.pack("<H", off)
        off += len(b)
    for b in blobs:
        out += b
    return bytes(out)


def tstart_of(art):
    m = re.search(r"^BZ_TSTART\s+equ\s+(\d+)", open(os.path.join(art, "bzcourse.inc")).read(), re.M)
    if not m:
        raise Refused("%s/bzcourse.inc: no BZ_TSTART" % art)
    return int(m.group(1))


def zname(name):
    return name[:-4] + ".BZZ" if name.startswith("BZD") and name.endswith(".BIN") else name


def _write(path, data):
    if os.path.exists(path) and open(path, "rb").read() == data:
        return
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def write_art(art):
    """the shipped demos' parts and bzpartz.lst into ART.  -> [(name, log bytes, part bytes)]"""
    rows = open(os.path.join(art, "bzparts.lst")).read().split()
    demos = open(os.path.join(art, "bzdemo.lst")).read().split()
    done = []
    for d in demos:
        log = open(os.path.join(art, d), "rb").read()
        z = demo_part(log, d)
        if z[:ZPAD] != bytes(ZPAD) or unpack_log(z, ZPAD)[0] != log:
            raise Refused("%s: the stream does not decode to its log" % d)
        _write(os.path.join(art, zname(d)), z)
        done.append((d, len(log), len(z)))
    bzt = os.path.join(art, "BZTDEMO.BIN")
    if os.path.exists(bzt):
        t = open(bzt, "rb").read()
        z = pays(pack_title(t, tstart_of(art)), "BZTDEMO.BIN")
        _write(os.path.join(art, "BZTDEMO.BZZ"), z)
        done.append(("BZTDEMO.BIN", len(t), len(z)))
    _write(os.path.join(art, "bzpartz.lst"),
           "".join((zname(r) if r in demos else r) + "\n" for r in rows).encode())
    return done


def selfcheck(art):
    """every shipped demo round-trips, the title part's logs too, and the decoder's red arms go red"""
    fails, lines = [], []
    demos = open(os.path.join(art, "bzdemo.lst")).read().split()
    logs = [(d, open(os.path.join(art, d), "rb").read()) for d in demos]
    for d, log in logs:
        z = demo_part(log, d)
        back, end = unpack_log(z, ZPAD)
        ok = back == log and end == len(z)
        lines.append("%s %d -> %d bytes: %s" % (d, len(log), len(z), "round trip" if ok else "DIFFERS"))
        if not ok:
            fails.append(d)
    t = open(os.path.join(art, "BZTDEMO.BIN"), "rb").read()
    ts = tstart_of(art)
    zt = pack_title(t, ts)
    nd = struct.unpack_from("<H", t, 4)[0]
    for i in range(nd):
        a0 = struct.unpack_from("<H", t, 8 + 2 * i)[0]
        a1 = struct.unpack_from("<H", t, 10 + 2 * i)[0] if i + 1 < nd else len(t)
        z0 = struct.unpack_from("<H", zt, 8 + 2 * i)[0]
        back, _e = unpack_log(zt, z0 + ts)
        if zt[z0:z0 + ts] + back != t[a0:a1]:
            fails.append("title demo %d" % (i + 1))
    lines.append("BZTDEMO %d -> %d bytes, %d demos: %s" % (len(t), len(zt), nd, "round trip"
                                                          if not any(f.startswith("title") for f in fails)
                                                          else "DIFFERS"))
    # red arms: a stream with one bit flipped, and a list one entry out, must not decode to the log
    d, log = max(logs, key=lambda x: len(x[1]))
    z = bytearray(pack_log(log, d))
    z[RLOG_HDR + 3] ^= 0x10
    red1 = unpack_log(bytes(z))[0] != log
    good = pack_log(log, d)
    global mtf0
    keep = mtf0
    mtf0 = lambda: list(range(MTF_N))      # (the decoder's list unrotated, the stream the real one's)
    try:
        red2 = unpack_log(good)[0] != log
    finally:
        mtf0 = keep
    lines.append("red bitflip (%s, one stream bit): %s" % (d, "red" if red1 else "STAYED GREEN"))
    lines.append("red mtfinit (the list unrotated): %s" % ("red" if red2 else "STAYED GREEN"))
    for name, red in (("bitflip", red1), ("mtfinit", red2)):
        if not red:
            fails.append("red %s stayed green" % name)
    for bad, why in ((log[:6] + bytes((log[6] | TILT,)) + log[7:], "TILT"),
                     (log[:RLOG_HDR] + bytes((log[RLOG_HDR + 2], 1)) + log[RLOG_HDR + 2:], "a repeated key")):
        try:
            pack_log(bad, why)
            fails.append("%s was packed" % why)
        except Refused:
            lines.append("refused %s" % why)
    return lines, fails


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("art", nargs="?", default="build/bonanza-art")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.selfcheck:
            lines, fails = selfcheck(a.art)
            for ln in lines:
                print("bbdemoz: %s" % ln)
            print("bbdemoz --selfcheck: %s" % ("FAILED: " + "; ".join(fails) if fails else "ok"))
            return 1 if fails else 0
        tot = [0, 0]
        for name, n, z in write_art(a.art):
            tot[0] += n
            tot[1] += z
        print("bbdemoz: %s - the shipped demos %d -> %d bytes as streams" % (a.art, tot[0], tot[1]))
        return 0
    except Refused as e:
        print("bbdemoz: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
