#!/usr/bin/env python3
"""WHAT AN IMAGE HAS OVER on a CGA and a Hercules, EIGHT WAYS as it is played (surf/trial-small's budget is made of this).

    python3 tests/flipper/ffspare.py [--secs 40] [--seed 1] [--cards cga,herc] [--jobs 3] [--read]
    python3 tests/flipper/ffspare.py --bytes          # what a byte costs, by the way it is written: code put into the stopped guest

Four games a card: ffplay.py's player and that player with a Shift every third of a second over it (ffwhole.py's Busy); each as the game ships and with NOBODY moving (ffox_props made a RET
in the guest: the plate stands, and what is left is what a cast can have). The clocks are ffplay.py's cuts between the parts of an image: every part but the waits is work.
"""
import argparse
import gzip
import json
import multiprocessing as mp
import sys

import ffplay as P
import ffwhole as W

GROUP = [("steps", ("steps",)), ("camera, rows", ("camera", "rows")), ("flippers", ("poses",)), ("cast", ("props",)), ("display", ("display",)), ("ball", ("compose", "ball, poses")),
         ("sound", ("sound",)), ("the rest", ("keys", "colours", "frame's end"))]


class Player(P.Bot):
    busy = None

    def keys(self, dt, s):
        k = super().keys(dt, s)
        return k | Player.busy.keys(self.t, s["state"] == 0) if Player.busy else k


def job(q):
    card, busy, cast, seed, secs = q
    P.Bot = Player
    Player.busy = W.Busy(seed) if busy else None
    rig = P.Rig("ways", card, P.MACHINES[True, False][card], False)
    try:
        if not cast:
            rig.m.write(rig.g.eat("ffox_props"), b"\xc3")
        for n, t, k in (("ffox_lp", "H", 7), ("ffox_lx", "H", 7), ("ffox_ll", "H", 7), ("ffe_ptru", "B", 64)):     # (who was told what: say_moves)
            rig.at_flip.append((n, t, k))
            rig.peek.append([rig.g.eat(n), P.struct.calcsize("<%d%s" % (k, t))])
        rig.fmt = P.struct.Struct("<" + "".join("%d%s" % (k, t) if k > 1 else t for _, t, k in rig.at_flip))
        r = P.game(rig, seed, secs)
        r.update(table="ways", card=card, machine="", every=False, seed=seed, ref=rig.ref, nfl=8, sides=[f["key"] for f in rig.fl], presses=rig.presses, images=P.images(rig), boxes=rig.boxes, view=rig.view)
    finally:
        rig.close()
    P.OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(P.OUT / ("spare-%s-%d-%d-%d.json.gz" % (card, busy, cast, seed)), "wt") as z:
        json.dump(r, z)
    return r


def pc(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] / 1000 if v else 0


def say(q, r):
    a = P.analyse(r)
    fr = [f for f in a["fr"] if not f["ffs_state"]]
    im = 2 * r["ref"]
    for f in fr:
        f["work"] = sum(v for k, v in f["parts"].items() if k not in P.LEFT)
        f["over"] = im - f["work"]
    print("\n%s, %s, %s: %.0f s of play, %d images, %.1f a second (%.1f if none were late); an image is %.0fk clocks; %.1f late of 100, longest %.0f ms, the model's clock %.3f, worst second %.2f" % (
        q[0].upper(), "a Shift every third of a second" if q[1] else "the bot", "the cast as it ships" if q[2] else "NOBODY MOVES", sum(f["per"] for f in fr) * r["ref"] / P.HZ, len(fr),
        P.HZ * len(fr) / sum(f["per"] * r["ref"] for f in fr), P.HZ / im, im / 1000, 100 * sum(f["late"] for f in fr) / len(fr), a["gap"], a["speed"], a["second"]))
    kinds = [("all of play", fr), ("nothing is on", [f for f in fr if not f["flip"] and not f["scroll"]]), ("the view moves", [f for f in fr if not f["flip"] and f["scroll"]]),
             ("behind a flip, 1/3 s", [f for f in fr if f["flip"]]), ("...the view stands", [f for f in fr if f["flip"] and not f["scroll"]]), ("a page shows or is drawn", [f for f in fr if f["parts"].get("display", 0) + f["parts"].get("display, late", 0) > 9000])]
    print("  %-26s %6s | over: %5s %5s %5s %5s | %s" % ("thousand clocks", "images", "1/2", "1/4", "1/10", "1/20", " ".join("%-12s" % g[0] for g in GROUP)))
    for n, v in kinds:
        if v:
            o = [f["over"] for f in v]
            print("  %-26s %5.0f%% | %11.0f %5.0f %5.0f %5.0f | %s" % (n, 100 * len(v) / len(fr), pc(o, .5), pc(o, .25), pc(o, .1), pc(o, .05),
                  " ".join("%-12s" % ("%.1f (%.0f)" % (sum(sum(f["parts"].get(k, 0) for k in g) for f in v) / len(v) / 1000, pc([sum(f["parts"].get(k, 0) for k in g) for f in v], .95))) for _, g in GROUP)))
    print("  (a mean, and in brackets the twentieth dearest.) in time left: display %.1f, rows ahead %.1f, waiting %.1f" % tuple(sum(f["parts"].get(k, 0) for f in fr) / len(fr) / 1000 for k in ("display, late", "rows ahead", "(wait)")))
    for need in (10, 20, 30, 40, 50, 60):              # HOW LONG IT WAITS for an image with that much over
        gap, worst, n = 0, [], 0
        for f in fr:
            if f["over"] >= need * 1000:
                worst.append(gap)
                gap = 0
            else:
                gap += 1
        worst.append(gap)
        w = sorted(worst)
        print("    %2dk over: %3.0f%% of images; the longest wait for one %3d images, a hundredth wait %d" % (need, 100 * sum(f["over"] >= need * 1000 for f in fr) / len(fr), w[-1], w[int(.99 * len(w))]), end=";" if need % 20 else "\n")


def say_moves(q, r):
    """What a move of a loose thing and a change of boxes take of an image, as the engine that ships does them: images in which nothing else is on, with one of them and with none."""
    a = P.analyse(r)["fr"]
    import json as J
    props = J.loads((P.PLANS / "surf/cards/out/ew-props.json").read_text())["props"]
    rows = []
    for x, y in zip(a, a[1:]):
        if y["ffs_state"] or y["flip"] or y["scroll"] or y["parts"].get("display", 0) > 6000:
            continue
        w = sum(v for k, v in y["parts"].items() if k not in P.LEFT)
        mv = [i for i in range(7) if (x["ffox_lp"][i], x["ffox_lx"][i], x["ffox_ll"][i]) != (y["ffox_lp"][i], y["ffox_lx"][i], y["ffox_ll"][i])]
        bx = [i for i in range(8, 56) if x["ffe_ptru"][i] != y["ffe_ptru"][i]]
        rows.append((mv, bx, w))
    # (the glass is paid behind the sync, so in the image after the telling: two images' work together)
    two = [(a_[0], a_[1], a_[2] + b[2]) for a_, b in zip(rows, rows[1:]) if not b[0] and not b[1]]
    calm = [w for m, b, w in two if not m and not b]
    med = lambda v: sorted(v)[len(v) // 2] / 1000 if v else 0                          # noqa: E731
    print("\n%s: two images with nothing on %.1fk (%d)" % (q[0].upper(), med(calm), len(calm)))
    for i, n in enumerate(("gull", "gull", "gull", "diver", "shoal", "bottle", "puff")):
        v = [w for m, b, w in two if m == [i] and not b]
        if v:
            print("   %-10s a move %+6.1fk (%d)" % (n, med(v) - med(calm), len(v)))
    by = {}
    for m, b, w in two:
        if not m and b:
            by.setdefault(tuple(b), []).append(w)
    for b, v in sorted(by.items(), key=lambda z: -len(z[1]))[:14]:
        n = [props[i - 8] for i in b if i - 8 < len(props)]
        print("   %-44s %+6.1fk (%d)   boxes of %s bytes" % (" ".join(z["id"] for z in n), med(v) - med(calm), len(v), "+".join(str(z.get("bytes", {}).get(q[0], 0) // max(1, len(z["poses"]))) for z in n)))


# WAYS TO WRITE A PICTURE of W words by N lines, run with the interrupts off. DS:SI a picture in RAM, ES the glass (or RAM), [bp] the lines; a line's step is a ring card's: two banks (a Hercules four),
# the row's end brought back into the bank. %1 words a line, N lines
WAYS_ASM = """
cpu 8086
org 0
%define W {w}
%define N {n}
%define RL {rl}
%define RB {rb}
%define V {v}
%define R 7000h
    cli
    cld
    mov ax, 9400h
    mov ds, ax
    mov ax, V
    mov es, ax
    xor si, si
    mov di, 200h
    mov bp, N
%macro STEP 0                   ; the next line of the ring
    add di, 2000h - 2 * W
    cmp di, RL * 2000h
    jb %%k
    sub di, RL * 2000h - RB
    and di, 1FFFh
%%k:
%endmacro
    jmp go
    align 16
go:
%if {how} == 0                  ; whole: a block a line
.l: mov cx, W
    rep movsw
    STEP
    dec bp
    jnz .l
%elif {how} == 1                ; whole, the words of a line written out
.l:
%rep W
    movsw
%endrep
    STEP
    dec bp
    jnz .l
%elif {how} == 2                ; with holes: mask and picture by turns, over what the glass has
.l:
%rep W
    lodsw
    and ax, [es:di]
    or ax, [si]
    inc si
    inc si
    stosw
%endrep
    STEP
    dec bp
    jnz .l
%elif {how} == 3                ; whole, as CODE: every word is in an instruction
    push es
    pop ds
%rep N
 %assign K 0
 %rep W
    mov word [di + K], 5AA5h
  %assign K K + 2
 %endrep
    add di, 2000h
    dec bp
%endrep
%elif {how} == 4                ; with holes, as code
    push es
    pop ds
%rep N
 %assign K 0
 %rep W
    mov ax, [di + K]
    and ax, 0F00Fh
    or ax, 0A50h
    mov [di + K], ax
  %assign K K + 2
 %endrep
    add di, 2000h
    dec bp
%endrep
%elif {how} == 5                ; A LIST: a place and a word
    mov cx, W * N
.l: lodsw
    xchg ax, di
    movsw
    loop .l
%elif {how} == 6                ; A CELL: the table out of the picture in RAM, the thing over it, and then the glass
    mov ax, 9800h
    mov es, ax
    mov dx, N
    xor di, di
    mov bx, 4000h
.c:
%assign K 0
%rep W
    mov ax, [bx + K]
    and ax, [si]
    or ax, [si + 2]
    add si, byte 4
    stosw
  %assign K K + 2
%endrep
    add bx, 80
    dec dx
    jnz .c
    mov ax, 9800h
    mov ds, ax
    mov ax, V
    mov es, ax
    xor si, si
    mov di, 200h
.l:
%rep W
    movsw
%endrep
    STEP
    dec bp
    jnz .l
%elif {how} == 7                ; whole, a sixth of its words skipped: spans (a place in the line, how many words)
.l: lodsw
    add di, ax
    mov cx, W - 1
    rep movsw
    STEP
    dec bp
    jnz .l
%endif
    jmp 8F00h:0
"""
# (a stub waits with the interrupts off till it is told, and goes to the code; the code comes back to it)
STUB = bytes.fromhex("fa2e833e20000074f82ec70620000000ea00000090")
WAYS = ("whole, a block a line", "whole, a line's words written out", "with holes, mask and picture", "whole, as code", "with holes, as code", "a list of places and words", "a cell made in RAM, then the glass", "whole, a span a line")


def ways_job(card):
    import subprocess
    import tempfile
    import pathlib
    rig = P.Rig("ways", card, P.MACHINES[True, False][card], False)
    out = []
    try:
        m = rig.m
        m.pause()
        seg = 0xB800 if card == "cga" else 0xB000
        m.advance(cycles=3 * P.HZ, exact=True)
        m.write(0x8F000, STUB + bytes(32))
        m.write(rig.g.at("..@ff_t_frame"), b"\xea\x00\x00\x00\x8f")
        for _ in range(100):
            m.advance(cycles=400000, exact=True)
            if m.regs()["cs"] == 0x8F00:
                break
        assert m.regs()["cs"] == 0x8F00, m.regs()
        with tempfile.TemporaryDirectory() as d:
            for v in (seg, 0x9A00):
                for w, n in ((3, 24), (4, 24), (5, 32)):
                    for how in range(8):
                        f = pathlib.Path(d) / "a.asm"
                        f.write_text(WAYS_ASM.format(w=w, n=n, how=how, v="0%Xh" % v, rl=2 if card == "cga" else 4, rb=80 if card == "cga" else 90))
                        subprocess.run(["nasm", "-f", "bin", "-w+error", "-o", d + "/a.bin", "-l", d + "/a.lst", str(f)], check=True)
                        code = (pathlib.Path(d) / "a.bin").read_bytes()
                        m.write(0x90000, code)
                        m.write(0x94000, bytes(8192) if how == 7 else b"\x00\x02\x55\xaa" * 1024)
                        ends = 0x90000 + len(code) - 5
                        go = 0x90000 + code.index(b"\xbd") + 3          # (past `mov bp, N`)
                        m.breakpoints([dict(type="exec", addr=a, log=True) for a in (go, ends)])
                        m.write(0x8F020, b"\x01\x00")
                        m.advance(cycles=60000, exact=True)
                        h = m.cmd(cmd="bplog")["hits"]
                        t = next(q[1] for q in h if q[0] == ends) - next(q[1] for q in h if q[0] == go)
                        out.append((v == seg, w, n, how, t))
                        m.breakpoints([])
    finally:
        rig.close()
    return out


def bytes_(a):
    cs = a.cards.split(",")
    with mp.get_context("spawn").Pool(2, maxtasksperchild=1) as p:
        rs = p.map(ways_job, cs, chunksize=1)
    for c, r in zip(cs, rs):
        print("\n%s: clocks a byte (and the whole picture)" % c.upper())
        for how, name in enumerate(WAYS):
            print("  %-40s" % name + "  ".join("%dx%d %s %4.1f (%5.1fk)" % (2 * w, n, "glass" if g else "RAM", t / (2 * w * n), t / 1000) for g, w, n, q, t in r if q == how))


def tapes(js, rs, path):
    """Of the games with nobody moving: what every image of play had over, thousand clocks, 1 more for a view that moved (surf/trial-small's page plays them)."""
    out = {}
    for q, r in zip(js, rs):
        if q[2]:
            continue
        fr = [f for f in P.analyse(r)["fr"] if not f["ffs_state"]]
        v = [max(0, min(127, (2 * r["ref"] - sum(v for k, v in f["parts"].items() if k not in P.LEFT)) // 1000)) for f in fr]
        out.setdefault(q[0], dict(image=2 * r["ref"], rate=round(P.HZ / 2 / r["ref"], 2)))["busy" if q[1] else "bot"] = v[:1200]
    with open(path, "w") as f:
        f.write(json.dumps(out, separators=(",", ":")) + "\n")


# THE CHANGES OF THE TRIAL'S OWN PICTURES, timed: small.py's out/changes.json says which lines and how many bytes, and a loop with a table of (where, from where, words) writes them
SPANS_ASM = """
cpu 8086
org 0
    cli
    cld
    mov ax, 9400h
    mov ds, ax
    mov ax, {v}
    mov es, ax
    jmp go
    align 16
go:
{body}
    jmp 8F00h:0
tab:
{tab}
"""


def spans_job(card):
    import pathlib
    import subprocess
    import tempfile
    rig = P.Rig("ways", card, P.MACHINES[True, False][card], False)
    out = {}
    rl, rb = (2, 80) if card == "cga" else (4, 90)
    try:
        m = rig.m
        m.pause()
        m.advance(cycles=3 * P.HZ, exact=True)
        m.write(0x8F000, STUB + bytes(32))
        m.write(rig.g.at("..@ff_t_frame"), b"\xea\x00\x00\x00\x8f")
        while m.regs()["cs"] != 0x8F00:
            m.advance(cycles=400000, exact=True)
        with tempfile.TemporaryDirectory() as d:
            for name, runs in json.loads((P.PLANS / "surf/trial-small/out/changes.json").read_text())[card].items():
                body, tab = [], []
                for k, (y, x, wide, rows) in enumerate(r for r in runs if r[3]):              # (a box: its line, its byte, how wide its picture is kept, [(line, first byte, bytes)])
                    body.append("mov bx, t%d\nmov dx, %d\n.l%d: mov di, [cs:bx]\nmov si, [cs:bx + 2]\nmov cx, [cs:bx + 4]\nadd bx, byte 6\nrep movsw\ndec dx\njnz .l%d" % (k, len(rows), k, k))
                    tab.append("t%d:" % k)
                    for j, a, n in rows:
                        l_ = y + j
                        tab.append("dw %d, %d, %d" % ((l_ % rl) * 0x2000 + (l_ // rl * rb + x + a) % 0x1F00, j * wide + a, (n + 1) // 2))
                f = pathlib.Path(d) / "a.asm"
                f.write_text(SPANS_ASM.format(v="0B800h" if card == "cga" else "0B000h", body="\n".join(body).replace(".l", "l"), tab="\n".join(tab)))
                subprocess.run(["nasm", "-f", "bin", "-w+error", "-o", d + "/a.bin", str(f)], check=True)
                code = (pathlib.Path(d) / "a.bin").read_bytes()
                m.write(0x90000, code)
                go, ends = 0x90010, 0x90000 + code.index(b"\xea\x00\x00\x00\x8f")
                m.breakpoints([dict(type="exec", addr=a, log=True) for a in (go, ends)])
                m.write(0x8F020, b"\x01\x00")
                m.advance(cycles=120000, exact=True)
                h = m.cmd(cmd="bplog")["hits"]
                out[name] = next(q[1] for q in h if q[0] == ends) - next(q[1] for q in h if q[0] == go)
                m.breakpoints([])
    finally:
        rig.close()
    return out


def spans_(a):
    cs = a.cards.split(",")
    with mp.get_context("spawn").Pool(2, maxtasksperchild=1) as p:
        r = dict(zip(cs, p.map(spans_job, cs, chunksize=1)))
    for c in cs:
        print("%s: " % c.upper() + "; ".join("%s %.1fk" % (k, v / 1000) for k, v in r[c].items()))
    (P.PLANS / "surf/trial-small/timed.json").write_text(json.dumps(r, separators=(",", ":")) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--secs", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--cards", default="cga,herc")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--bytes", action="store_true")
    ap.add_argument("--spans", action="store_true", help="the changes of trial-small/out/changes.json, timed on the glass -> trial-small/timed.json")
    ap.add_argument("--tapes", metavar="FILE", help="with --read: what each image had over, for trial-small's page")
    a = ap.parse_args()
    if a.spans:
        spans_(a)
        return 0
    if a.bytes:
        bytes_(a)
        return 0
    js = [(c, b, k, a.seed, a.secs) for c in a.cards.split(",") for k in (0, 1) for b in (0, 1)]
    if a.read:
        rs = [json.load(gzip.open(P.OUT / ("spare-%s-%d-%d-%d.json.gz" % (*q[:4],)), "rt")) for q in js]
    else:
        with mp.get_context("spawn").Pool(a.jobs, maxtasksperchild=1) as p:
            rs = p.map(job, js, chunksize=1)
    if a.tapes:
        tapes(js, rs, a.tapes)
        return 0
    for q, r in zip(js, rs):
        say(q, r)
    for q, r in zip(js, rs):
        if q[2] and "ffox_lp" in r["images"][0]:
            say_moves(q, r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
