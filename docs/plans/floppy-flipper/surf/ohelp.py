#!/usr/bin/env python3
"""EIGHT WAYS' HELP PAGES: the words, and which piece of the table goes beside them (FLIPPER-SPEC 66.8, 116, 120.14). Eight pages.

    python3 docs/plans/floppy-flipper/surf/ohelp.py [--ascii]

The bytes, the grid and the page's items are Event Horizon's (../sim/HELP.md) and so is the code that makes them (../sim/ffhelp.py: Page, compile_chunk). What is this
table's is here: the features, by model/olayout.py's names and the picture's; the words, which are model/osim.py's rules with its numbers; and ESCAPEMENT's two rules (../esc/ehelp.py):

  NO PICTURE IS OF A LINE FROM 619 DOWN: on the VGA the page itself lies there (116.1). LAST below.
  A PAGE'S PICTURES ARE OF ONE END of the table, or of what lies between the ends: 200 to 424. Each page's look says which; a page that has both is refused.

The pictures are of the table as it stands when H is pressed: what goes about (the gulls, the diver, the shoal, the bottle) is on none, and is told in words. A page's four colours are ENTRIES OF
THE TABLE'S OWN PALETTE that both ends have; the CGA's are its colours 0, 3 and 1. The words for the keys are every table's own (95.5): the spine changes them where the arrows flip.

tools/ffsurfshow.py calls chunk() at every build; nothing is kept.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAST = 619                                         # the first line no picture may have
TOP1, LOW0 = 200, 424                              # the ends: `top` above the one, `low` from the other
LOW, TOP = 1, 2                                    # (apps/flipper/ffabi.inc FFZ_LOW, FFZ_TOP)
GROUND, WORDS, ACCENT, MARK = 34, 33, 17, 41       # the deep; foam, sun, shallow water


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _ffhelp():
    m = load("ffhelp", HERE.parent / "sim/ffhelp.py")
    m.H = LAST                                     # (Page.pict keeps a picture above it, and refuses one that loses its subject)
    return m


class Features:
    """A name -> its box in world pixels and lines."""

    def __init__(self):
        self.L = load("olayout", HERE / "model/olayout.py").layout()
        src = json.loads((HERE / "out/eightways.json").read_text())["sprites"]
        at = lambda n: (src[n]["x"], src[n]["y"], src[n]["x"] + src[n]["w"], src[n]["y"] + src[n]["h"])      # noqa: E731
        self.by = {n: at(q) for n, q in dict(pelican="pel-puff0", boy="boy-idle", clam="clam-open", moray="moray-out", duck="wreckfin", bluefin="pelfin", head="face-calm").items()}
        self.by.update(urchins=(8, 306, 56, 372), crab=(270, 290, 312, 336), blimp=(88, 6, 248, 66), gondola=(150, 66, 186, 94), set=(88, 424, 234, 506), bubbles=(100, 545, 212, 562),
                       pit=(118, 566, 214, 606))
        for n, _, (x, y), ln, *_ in self.L["fins"]:
            self.by[n] = (x - 10, y - 14, x + ln, y + 14) if x < 160 else (x - ln, y - 14, x + 10, y + 14)

    def one(self, n):
        return self.by[n]

    def box(self, *names):
        b = [self.one(n) for n in names]
        return (min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b))

    def ids(self, name):
        return [name]


def pages(H, F):
    out = []

    p = H.Page(F, "EIGHT WAYS: THE KEYS")
    p.pict(0, 1, 40, 7, ["left", "right"])
    p.tag("1", "left", "t", dy=6)
    p.tag("2", "right", "t", dy=6)
    for i, k in enumerate((("<1>", "LEFT FINS", "Left Shift or Z"), ("<2>", "RIGHT FINS", "Right Shift, / or M"), ("", "THE DUNK", "Space"), ("", "THROW", "any of these: hold,"), ("", "", "let go"),
                           None, ("", "PAUSE", "P"), ("", "THESE PAGES", "H"), ("", "QUIT", "Esc or F"), ("", "SOUND, MUSIC", "N, U"), ("", "BALL RATE", "1 or 2"))):
        if k:
            if k[0]:
                p._text(0, 9 + i, H.markup(k[0]))
            if k[1]:
                p._text(2, 9 + i, H.markup("{" + k[1] + "}"))
            p._text(17, 9 + i, k[2])
    p.text(0, 21, 40, """One key works every fin on its side. Hold longer to throw further.""")
    out.append((p, LOW))

    p = H.Page(F, "SKY AND SEA")
    p.pict(0, 1, 40, 9, ["left", "right", "urchins"])
    p.tag("1", "urchins", "c")
    p.tag("2", "crab", "c")
    p.text(0, 11, 40, """Over the water the ball {FALLS}. Under it, it {FLOATS UP}. The two yellow fins kick it up when it is
        above them, and down when it is below.""")
    p.text(0, 15, 40, """The {CURRENT} takes a floating ball to the urchins <1> or the crab <2>. It turns after every third wave.""")
    p.text(0, 18, 40, """{THE PUSH}. Where a key's own fin cannot reach a floating ball, that key pushes it: left goes left, right goes
        right. Once, and not again for four seconds: PUSH on the television says when.""")
    out.append((p, LOW))

    p = H.Page(F, "FIND HIM SIX FINS: UP HERE")
    p.pict(0, 1, 13, 9, ["pelican"])
    p.tag("1", "pelican", "r", dx=-3, dy=-26)
    p.pict(28, 1, 12, 10, ["boy"])
    p.tag("2", "boy", "l", dx=1, dy=-20)
    p.text(14, 1, 13, """<1> {BLUE}. The pelican stands on it. Hit him twice.""")
    p.text(14, 7, 13, """<2> {ORANGE}. The boy wears it. Twice.""")
    p.text(0, 12, 40, """{RED}. A diver has it. He swims about under the board: hit him twice.""")
    p.text(0, 15, 40, """A fin you win goes on one of his arms and is a {FLIPPER} from then on. It is yours till all eight are found,
        whatever ball you are on.""")
    p.text(0, 19, 40, """All but the yellow two strike from one side, and let a ball by from the other.""")
    out.append((p, TOP))

    p = H.Page(F, "FIND HIM SIX FINS: DOWN THERE")
    p.pict(0, 1, 40, 12, ["clam", "moray", "duck", "pit"])
    p.tag("1", "clam", "t", dy=12)
    p.tag("2", "duck", "l")
    p.tag("3", "moray", "t", dy=8)
    p.text(0, 14, 40, """<1> {GREEN}. Put the ball in the clam. She thinks about it. After that she gives pearls.""")
    p.text(0, 17, 40, """<2> {THE DUCK}. Hit the wreck once. It leaves a hole, and there is gold in it.""")
    p.text(0, 20, 40, """<3> {THE PADDLE}. The moray has it: hit him, once.""")
    out.append((p, LOW))

    p = H.Page(F, "THE DUNK, AND YOUR BREATH")
    p.pict(0, 1, 20, 18, ["set", "bubbles"])
    p.tag("1", "bubbles", "l")
    p.text(21, 1, 19, """{SPACE} smacks a floating ball under water. Where it floats is where it goes:""")
    p._text(21, 7, H.markup("{THE MIDDLE}: the\ndiver"))
    p._text(21, 10, H.markup("{OVER THE LEFT FIN}:\nthe clam"))
    p._text(21, 13, H.markup("{OVER THE RIGHT}: the\nmoray and the wreck"))
    p.text(21, 16, 19, """Under the board it does nothing.""")
    p.text(0, 20, 40, """{BREATH} <1>: eight seconds, deep down. With none left the ball goes flat, and is lost. The clam gives
        you all of it back.""")
    out.append((p, LOW))

    p = H.Page(F, "HANG EIGHT, AND THE SUNDAY SET")
    p.pict(0, 1, 21, 12, ["blimp", "gondola"])
    p.tag("1", "gondola", "r")
    p.text(22, 1, 18, """{HANG EIGHT}. All eight found: 40 seconds, every score {FIVE TIMES}, and a lost ball comes back.""")
    p.text(22, 8, 18, """The gondola <1> hangs open: in it is the {JACKPOT}.""")
    p.text(0, 14, 40, """Then they all take their fins back, and you begin again. With a top fin, knock on the gondola first: each knock
        adds 25,000 to what is in it.""")
    p.text(0, 18, 40, """{SUNDAY SET}. Hit all three gulls. For 30 seconds the waves come one after another, and a ride pays double.
        After the first the gulls want hitting twice.""")
    out.append((p, TOP))

    p = H.Page(F, "WAVES AND FRIENDS")
    p.pict(0, 1, 40, 8, ["head"], up=8)
    p.text(0, 10, 40, """{WAVES} come small, small, {BIG}. A white line shows far out, and it is here in under three seconds. Be floating
        then: a small one throws the ball up, the big one carries it, 10,000 more each time.""")
    p.text(0, 15, 40, """{A SHOAL} comes out beside the television. The ball through it feeds the pelican, the next one the boy. A friend who
        is fed takes one ball back from the urchins, or from the crab.""")
    p.text(0, 20, 40, """{A BOTTLE} on the current: touch it. {STOP THIEF}: hit the gull with the ice cream. Three in a game: an extra ball.""")
    out.append((p, LOW))

    p = H.Page(F, "LOST AND SAVED, AND UPSTAIRS")
    p.pict(0, 1, 21, 9, ["pit", "bubbles"], up=-6)
    p.tag("1", "pit", "c")
    p.text(22, 1, 18, """<1> {IN THE PIT} something sleeps. Knock twice and it blows the ball up to a top fin.""")
    p.text(22, 7, 18, """His fin won and the one over it, the pelican or the boy throws it there.""")
    p.text(0, 12, 40, """{A BALL IS LOST} to the urchins, to the crab, and out of breath. Nowhere else.""")
    p.text(0, 15, 40, """{IT IS SAVED} for 12 seconds from the throw, for 8 when you win a fin, for all of HANG EIGHT, and once by each friend
        who is fed.""")
    p.text(0, 19, 40, """This table is not nudged and cannot tilt.""")
    out.append((p, LOW))
    return out


def facts():
    """The numbers the words above have, held to the model's."""
    src = (HERE / "model/osim.py").read_text()
    for w in ("PUSH_T=45", "SAFE_T=120", "FIN_SAFE=80", "HANG_T=400", "SUN_T=300", "AIR=8 * rate", "COME=tim(2.65)", "NEED = [2, 2, 2, 1, 1, 1]", "SET_T=[34, 34, 180]", "pts(self, 10000 * self.rides"):
        assert w in src, "ohelp: the pages say what the model no longer has: %s" % w
    rules = re.sub(r"\s+", " ", src)
    assert "self.caught == 3" in rules or "S.caught == 3" in rules, "ohelp: the extra ball"


def ends(H, raw):
    """The ends each page's pictures show, off the bytes."""
    got = []
    for pg in H.decode(raw)["pages"]:
        s = set()
        for it in pg["items"]:
            if it[0] == H.I_PICT:
                y, h = it[4], it[6]
                assert y + h <= LAST, "a picture of lines the page itself lies on"
                s |= {TOP} if y < TOP1 else set()
                s |= {LOW} if y + h > LOW0 else set()
        got.append(s)
    return got


def chunk():
    facts()
    H = _ffhelp()
    pgs = pages(H, Features())
    raw = bytearray(H.compile_chunk([p for p, _ in pgs]))
    for i, (s, (_, end)) in enumerate(zip(ends(H, bytes(raw)), pgs)):
        if s - {end}:
            raise SystemExit("ohelp: page %d is of end %d and shows a picture of the other" % (i + 1, end))
    raw[3] = 2
    raw[4:16] = len(raw).to_bytes(2, "little") + bytes(10)
    return bytes(raw) + b"".join(bytes([end << 4, GROUND, WORDS, ACCENT, MARK]) for _, end in pgs)


if __name__ == "__main__":
    H_, raw_ = _ffhelp(), chunk()
    print("EIGHT WAYS' help: %d pages, %d bytes" % (raw_[1], len(raw_)))
    if "--ascii" in sys.argv:
        print(H_.ascii_pages(H_.decode(raw_)))
