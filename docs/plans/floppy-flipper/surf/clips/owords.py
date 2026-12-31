#!/usr/bin/env python3
"""owords.py - EVERY page of words EIGHT WAYS' two displays show. OWORDS.md is written by it, and says what brings each.

    python3 docs/plans/floppy-flipper/surf/clips/owords.py            # owords.json, owords.png, mono-owords.png, OWORDS.md; the checks (a few seconds)

sclips.py's twelve, which follow its clips, are taken from it as they are; the rest are here. owords.json is tools/ffpages.py's form, as
../../esc/clips/escenes.json is, and holds them all: a table's tool wants this file and not spages.json. WHAT IS SHOWN WHEN is ../oshow.py's.

A page is 64 x 24 dots. What is to be DONE is in the big letters, ten of them a line and two lines; what it is about in the small ones over them. What was
PAID blinks. The television's own face is `stand`, and has a row for each thing one asks of it. ffpages.inc's rules: at most one figure in the big letters a page,
144 bytes of a page's ops, twelve that may change, and no words with two figures that move.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np                                             # noqa: E402
from PIL import Image, ImageDraw                               # noqa: E402
import sclips as C                                             # noqa: E402
from sclips import E, F, H, T, W, bar, ffpages, mid, pays      # noqa: E402

PAGES = []
# the values, their most characters, and what a page's own have. WAY, FLOW, PUSH, PLUS, FIN and WHO are words (tools/ffescshow.py's JOB and SONG are the like)
VALUES = ["SCORE", "HIGH", "POINTS", "BALL", "BALLS", "FINS", "SECS", "FIN", "LEFT", "N", "AIR", "BREATH", "PUSH", "WAY", "FLOW", "PLUS", "WHO"]
WIDEST = dict(SCORE=9, HIGH=9, POINTS=9, BALL=1, BALLS=1, FINS=1, SECS=2, FIN=10, LEFT=1, N=1, AIR=1, PUSH=4, WAY=3, FLOW=7, PLUS=1, WHO=7)
CONSTANT = ["BALLS"]
UP, DOWN, BOTH = "blimp", "television", "both"


def page(name, group, display, when, until, els, note="", **ex):
    PAGES.append(dict(name=name, group=group, display=display, when=when, until=until, elements=els, example=ex, note=note))


def big(s, y, level=3, **k):
    return mid(s, y, level, "5x7", **k)


def lit(s, y, font="5x7"):
    """It blinks."""
    return [mid(s, y, 3, font, blink="on"), mid(s, y, 2, font, blink="off")]


def do(about, a, b, *more):
    """What it is about, and two lines of what to do."""
    return [mid(about, 1, 2), big(a, 8), big(b, 16), *more]


# ---------------------------------------------------------------------------------------------------------------- what always stands
FEET = [dict(op="bar", x=5, y=9, w=56, h=2, value="FINS", max=8, level=3, ground=1, seg=[2, 5]), dict(op="bar", x=4, y=11, w=56, h=3, value="FINS", max=8, level=3, ground=1, seg=[4, 3])]
page("stand", "standing", DOWN, "nothing else to say: the television's own face; on the blimp by turns with what to do next", "a message",
     E.SCORE + FEET + [T("BALL {BALL}", 2, 16, 2), T("{PUSH}", 30, 16), T("{WAY}", None, 16, 3, align="right", blink="on"), T("{WAY}", None, 16, 1, align="right", blink="off"), T("{PLUS}", 60, 1),
                       dict(op="bar", x=4, y=22, w=56, h=2, value="AIR", max=8, level=2, ground=1, seg=[6, 1])],
     "The score; his eight feet, those with a fin on lit; the ball; PUSH when he has it, and `IN 3` when he will; which way the current runs; eight seconds of breath. `+` is an extra ball to come.",
     SCORE="402,300", FINS=5, BALL=2, PUSH="PUSH", WAY=">>>", PLUS="+", AIR=6)
WHO = [("BLUE FIN", "HIT THE", "PELICAN", 2), ("ORANGE FIN", "HIT THE", "BOY", 2), ("RED FIN", "HIT THE", "DIVER", 2), ("DUCK FIN", "HIT THE", "WRECK", 1),
       ("GREEN FIN", "INTO THE", "CLAM", 1), ("A PADDLE", "HIT THE", "MORAY", 1)]
for f, (nm, a, b, n) in enumerate(WHO):
    page("go%d" % f, "standing", BOTH, "fin %d is the next to win" % f, "it is won", [T(nm, 2, 1, 2), T("X{LEFT}", None, 1, 3, align="right"), big(a, 8), big(b, 16)] if n > 1 else do(nm, a, b),
         "LEFT is how many blows it still wants." if f == 0 else "", **(dict(LEFT=2) if n > 1 else {}))
for f, a, b in ((2, "DUNK FROM", "THE MIDDLE"), (3, "DUNK FROM", "FAR RIGHT"), (4, "DUNK OVER", "LEFT FIN"), (5, "DUNK OVER", "RIGHT FIN")):
    page("how%d" % f, "standing", UP, "by turns with `go%d`: how to get at what is under the water" % f, "3 s", do("SPACE DUNKS IT", a, b),
         "From where the ball floats: ../../../FLOPPY-FLIPPER-SURF.md, 14.1." if f == 2 else "")
page("gulls", "standing", UP, "a hint, by turns: no mode, and not all three lit", "3 s", do("SUNDAY SET", "HIT ALL", "3 GULLS"))
page("board", "standing", UP, "by turns with `hanging`: the gondola's doors hang open", "3 s", do("THE DOOR IS OPEN", "HIT THE", "BLIMP"))
page("blimp", "standing", UP, "a hint, by turns: a top fin is won", "3 s", do("OFF A TOP FIN", "HIT THE", "BLIMP"))
page("wreck", "standing", DOWN, "a hint, by turns: the duck fin is won, so there is a hole", "3 s", do("A HOLE IN IT", "GOLD IN", "THE WRECK"))
page("sleeps", "standing", DOWN, "a hint, by turns", "3 s", do("IN THE PIT", "KNOCK", "TWICE"))
page("lowair", "standing", DOWN, "under three seconds of breath, deep", "it is up, or flat", [mid("COME UP FOR AIR", 3, 3), *lit("{SECS}", 13)], SECS=3)
# ------------------------------------------------------------------------------------------------------------------- the throw
page("open1", "the throw", BOTH, "a game's first ball waits: by turns, 2.4 s each", "a key", [big("EIGHT", 3), big("WAYS", 13)])
page("open2", "the throw", BOTH, "the second of the turns", "a key", [mid("EIGHT FEET", 2, 2), mid("TWO FINS", 9, 2), mid("FIND HIM SIX", 16)])
page("open3", "the throw", BOTH, "the third", "a key", do("TO THROW", "HOLD A KEY", "AND LET GO"))
page("hold", "the throw", BOTH, "a later ball waits", "a key", E.TOP + [mid("HOLD, LET GO", E.YA, 3, blink="on"), mid("HOLD, LET GO", E.YA, 2, blink="off"), mid("BALL {BALL} OF {BALLS}", E.YB, 2)],
     "BALLS is three or five, and stands while a game does.", SCORE="188,400", BALL=2, BALLS=3)
STEPS = [dict(op="box", x=9 + 8 * i, y=21 - i, w=6, h=3 + i, level=1) for i in range(6)] + [dict(op="box", x=9 + 8 * i, y=21 - i, w=6, h=3 + i, level=3 if i > 3 else 2, upto="BREATH", step=i + 1) for i in range(6)]
page("breathe", "the throw", BOTH, "a key is down: the pelican takes a breath, in six steps", "it is let go", [big("BREATHE IN", 3)] + STEPS, "BREATH is 1 to 6, as his pouch: 1 + 6 of the pull, 6 at the most.", BREATH=4)
page("letgo", "the throw", BOTH, "he has no room for more", "it is let go", lit("LET GO!", 3) + STEPS, BREATH=6)
page("throw", "the throw", BOTH, "THROW: the lit gull, first off the throw", "1.5 s", pays("GOOD THROW"), POINTS="5,000")
# ------------------------------------------------------------------------------------------------------------------------ fins
page("more", "fins", BOTH, "MORE(f): a blow, and one more to come", "1.5 s", [mid("{FIN}", 1, 2), big("ONE MORE", 8), mid("{POINTS}", 18, 3)], FIN="ORANGE FIN", POINTS="1,000")
page("clam", "fins", BOTH, "SHUT, the first time: she thinks, 1.3 s", "FIN", [big("THE CLAM", 4), mid("IS THINKING", 15, 2)])
page("fin", "fins", BOTH, "FIN(f), but the eighth", "2.5 s", [mid("{FIN}", 1), *lit("{FINS} OF 8", 8), mid("{POINTS}", 18, 2)], "sclips.py's `afin`, with the fin's name a value and what it paid.", FIN="GREEN FIN", FINS=5, POINTS="25,000")
page("whatride", "fins", BOTH, "HANGEND", "2.5 s", [mid("WHAT A RIDE!", 2), mid("THEY ALL TAKE", 10, 2), mid("THEIR FINS BACK", 17, 2)])
page("upstairs", "fins", UP, "TOSS: the pelican, or the boy, puts it on the top fin", "1.5 s", [big("UPSTAIRS", 4), mid("HIT THE BLIMP", 15, 2)])
# ------------------------------------------------------------------------------------------------------------------------ the sky
page("lit", "the sky", BOTH, "LIT, but the last", "1.5 s", [mid("GULLS LIT", 1), big("{N} OF 3", 8), mid("THEN SUNDAY SET", 18, 2)], N=2)
page("again", "the sky", BOTH, "AGAIN: all three lit, and it wants them twice", "2 s", do("ONCE MORE", "ALL THREE", "GULLS"))
page("calm", "the sky", BOTH, "SUNEND, but when HANG EIGHT ends it", "2 s", [big("FLAT CALM", 4), mid("THE SET IS OVER", 15, 2)])
page("knock", "the sky", BOTH, "KNOCK: the gondola, off a top fin", "2 s", [mid("KNOCK KNOCK", 1), *lit("{POINTS}", 8), mid("BEHIND THE DOOR", 18, 2)], "What is behind the door now; HANG EIGHT opens it.", POINTS="75,000")
page("lookout", "the sky", BOTH, "DROP", "SPLAT", [*lit("LOOK UP!", 8)])
page("splat", "the sky", BOTH, "SPLAT", "2 s", [big("SPLAT", 4), mid("HE NOTICED", 15, 2)])
page("clean", "the sky", BOTH, "CLEAN", "1.5 s", pays("THAT IS BETTER"), POINTS="2,500")
page("thief", "the sky", BOTH, "while a gull has the ice cream", "CAUGHT or AWAY", [*lit("STOP THIEF", 1, "3x5"), big("{POINTS}", 8), mid("HIT THAT GULL", 18, 2)], "POINTS is what it would pay now: 20,000 down to 5,000.", POINTS="17,000")
page("away", "the sky", BOTH, "AWAY", "1.5 s", [mid("OVER THE CLIFF", 6, 2), mid("AND AWAY", 14, 2)])
page("caught", "the sky", BOTH, "CAUGHT, the first two of a game", "2 s", [mid("GOT IT BACK", 1), *lit("{POINTS}", 8), mid("{N} MORE: A BALL", 18, 2)], POINTS="17,000", N=2)
page("caught4", "the sky", BOTH, "CAUGHT, past the third", "1.5 s", pays("GOT IT BACK"), POINTS="17,000")
page("extra", "the sky", BOTH, "EXTRA: the third one caught", "2.5 s", [mid("THREE THIEVES", 1, 2), *lit("EXTRA BALL", 8), mid("IS YOURS", 18, 2)])
# ------------------------------------------------------------------------------------------------------------------------ the sea
page("bigone", "the sea", BOTH, "SWELL(2): the big one is on the horizon", "BREAKS", [mid("THE BIG ONE", 1), *lit("BE AFLOAT", 8), mid("AND RIDE IT", 18, 2)])
page("current", "the sea", BOTH, "TURN, and nothing else to say", "1.5 s", [big("CURRENT", 3), big("{FLOW}", 13)], FLOW="> > > >")
page("shoal", "the sea", BOTH, "SHOAL, and somebody is hungry", "2 s", [mid("A SHOAL", 1, 2), big("FEED THE", 8), big("{WHO}", 16)], WHO="PELICAN")
page("shoalup", "the sea", BOTH, "SHOAL, and nobody is", "2 s", [mid("A SHOAL", 1), big("{POINTS}", 8), mid("GO THROUGH IT", 18, 2)], POINTS="10,000")
page("fed0", "the sea", BOTH, "FED(0)", "2 s", [big("PELICAN", 1), big("IS FED", 9), mid("HE SAVES A BALL", 18, 2)])
page("fed1", "the sea", BOTH, "FED(1)", "2 s", [big("HOOK IS", 1), big("BAITED", 9), mid("IT SAVES A BALL", 18, 2)])
page("fed2", "the sea", BOTH, "FED(2)", "1.5 s", pays("ALL FULL UP"), POINTS="10,000")
page("bottle", "the sea", BOTH, "BOTTLE", "2 s", do("ON THE CURRENT", "A BOTTLE", "OPEN IT"))
MAIL = [("FISH FOR", "ALL"), ("THE BIG", "ONE"), None, ("GULLS", "ARE LIT"), ("SOMETHING", "WAKES")]
for i, m in enumerate(MAIL):
    page("mail%d" % i, "the sea", BOTH, "LETTER(%d)" % i, "2 s", do("THE LETTER SAYS", *m) if m else [mid("THE LETTER SAYS", 1, 2), *lit("{POINTS}", 10)], **({} if m else dict(POINTS="50,000")))
page("stir", "the sea", BOTH, "STIR: the eye knocked on once", "2 s", do("SOMETHING MOVED", "KNOCK", "AGAIN"))
# ------------------------------------------------------------------------------------------------------------------------ the ball
page("saved", "the ball", BOTH, "SAVED, and the ball waits", "2 s, then `hold`", [*lit("SAVED", 4), mid("HAVE IT BACK", 15, 2)])
page("lost0", "the ball", BOTH, "LOST(0), and the next ball waits", "2 s, then `hold`", [big("URCHINS", 4), mid("THEY HAVE IT", 15, 2)])
page("lost1", "the ball", BOTH, "LOST(1), and the next ball waits", "2 s, then `hold`", [big("THE CRAB", 4), mid("HE HAS IT", 15, 2)])
page("xball", "the ball", BOTH, "BALL: the extra one is played", "2 s, then `hold`", [mid("NOT LOST", 1, 2), *lit("EXTRA BALL", 8), mid("HERE IT IS", 18, 2)])
page("high", "the end", BOTH, "GAMEOVER, by turns with `over`, 4 s each; attract", "a key", [mid("BEST RIDE", 4, 2), big("{HIGH}", 12)], HIGH="880,880")
page("newhigh", "the end", BOTH, "GAMEOVER with a score past the best: the first of the turns", "a key",
     [dict(op="frame", x=0, y=0, w=64, h=24, level=3, blink="on"), dict(op="frame", x=0, y=0, w=64, h=24, level=1, blink="off"), mid("THE BEST RIDE", 5), *lit("{SCORE}", 13)], SCORE="902,900")
page("atitle", "attract", BOTH, "attract, by turns with `open2`, `open3`, `high`", "3 s", [big("EIGHT WAYS", 4), mid("FLOPPY FLIPPER", 15, 2)])
page("atplay", "attract", BOTH, "attract, by turns", "3 s", [mid("SURF IS UP", 6, blink="on"), mid("ANY FIN KEY", 14, 2)])
page("athelp", "attract", BOTH, "attract, by turns", "3 s", [mid("PRESS H", 6), mid("FOR HELP", 13, 2)])

# sclips.py's, as they are, but `afin`, which is `fin` here. Behind the others: so its numbers are its own
CLIPS_OWN = [p for p in C.PAGES if p["name"] != "afin"]
ALL = PAGES + CLIPS_OWN
TRIES = dict(SCORE=("0", "9,999,999"), HIGH=("0", "9,999,999"), POINTS=("500", "2,475,000"), BALL=(1, 5), BALLS=(3, 5), FINS=(2, 8), SECS=(1, 40), FIN=("A PADDLE", "ORANGE FIN"), LEFT=(1, 2), N=(1, 2), AIR=(0, 8),
             BREATH=(1, 6), PUSH=("IN 5", "PUSH"), WAY=("<<<", ">>>"), FLOW=("< < < <", "> > > >"), PLUS=("", "+"), WHO=("BOY", "PELICAN"))


def data():
    return dict(w=W, h=H, levels=4, blink_half_seconds=0.164, values=VALUES, widest=WIDEST, constant=CONSTANT, sprites={}, pages=ALL)


def blob_of(d):
    code = {n: 0x80 + i for i, n in enumerate(VALUES)}
    return ffpages.pack(json.loads(json.dumps(d)), [p["name"] for p in d["pages"]], code, d["widest"], constant=d["constant"], both={}), code


def check(d):
    """ffpages' own drawing of what it packed, held to ours: both halves of the blink, three sets of figures, the most a figure can be."""
    names = [p["name"] for p in ALL]
    assert len(set(names)) == len(names), sorted(n for n in names if names.count(n) > 1)
    blob, code = blob_of(d)
    back = {v: k for k, v in code.items()}
    n = 0
    for i, p in enumerate(ALL):
        used = {q for e in p["elements"] for q in [e.get("value"), e.get("upto")] + [v.split("}")[0] for v in e.get("s", "").split("{")[1:]] if q}
        assert used == set(p["example"]), (p["name"], used)
        for turn in range(3):
            ex = dict(p["example"]) if not turn else {k: TRIES[k][turn - 1] for k in p["example"]}
            for on in (True, False):
                n += 1
                if (np.array(ffpages.draw(blob, i, lambda k: ex[back[k]], on)) != E.page_dots(p, on, **ex)).any():
                    raise SystemExit("owords: ffpages draws %s differently with %s" % (p["name"], ex))
    return blob, n


def sheet(mono, out):
    cols, pad, cap = 6, 10, 14
    fw, fh = W * F.CELL, H * F.CELL
    im = Image.new("RGB", (pad + cols * (fw + pad), pad + -(-len(ALL) // cols) * (fh + cap + pad)), (0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, p in enumerate(ALL):
        x, y = pad + i % cols * (fw + pad), pad + i // cols * (fh + cap + pad)
        dr.text((x, y), p["name"], fill=(200, 200, 200))
        im.paste(F.render(E.page_dots(p), mono), (x, y + cap))
    im.convert("P", palette=Image.ADAPTIVE, colors=16).save(os.path.join(HERE, out), optimize=True)


def say(p):
    out = []
    for e in p["elements"]:
        if e["op"] == "text" and e["s"] not in out:
            out.append(e["s"])
    return " / ".join(out)


MD = """# EIGHT WAYS: the words

Every page the two displays show: %(n)d, **%(b)s bytes** as `tools/ffpages.py` packs them, as it stands. `owords.py` writes this file, `owords.json` (the data, in `escenes.json`'s form), and
the two sheets. When each is up is [`../oshow.py`](../oshow.py)'s. The clips are [SCLIPS.md](SCLIPS.md)'s, and the eleven pages that end this table came with them.

![the pages](owords.png)

- **What to do is in the big letters**, what it is about in the small ones over them, and what was paid blinks.
- **The television's own face is `stand`**: the score, his eight feet, the ball, PUSH, the current, the breath. The page said PUSH dimly when he had none; here it says when he will.
- **A value may be a word** (FIN, WHO, PUSH, WAY, FLOW, PLUS), as ESCAPEMENT's JOB and SONG are. BALLS stands while a game does (`constant` in the JSON).
- No page has words with two figures that move, so `ffpages.pack(both=...)` wants no code.
- Held, both halves of the blink and three sets of figures, to `ffpages`' own drawing: %(d)d drawings.

| page | on | what it says | what brings it | until |
|---|---|---|---|---|
%(t)s

%(notes)s
"""


def main():
    d = data()
    blob, n = check(d)
    with open(os.path.join(HERE, "owords.json"), "w") as f:
        json.dump(d, f, indent=1)
        f.write("\n")
    sheet(False, "owords.png")
    sheet(True, "mono-owords.png")
    rows = ["| `%s` | %s | %s | %s | %s |" % (p["name"], p["display"], say(p), p["when"], p["until"]) for p in ALL]
    with open(os.path.join(HERE, "OWORDS.md"), "w") as f:
        f.write(MD % dict(n=len(ALL), b=format(len(blob), ","), d=n, t="\n".join(rows), notes="\n".join("- `%s`: %s" % (p["name"], p["note"]) for p in ALL if p["note"])))
    print("owords: %d pages, %d bytes packed; %d drawings are ffpages'" % (len(ALL), len(blob), n))


if __name__ == "__main__":
    main()
