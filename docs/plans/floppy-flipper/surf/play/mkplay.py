#!/usr/bin/env python3
"""site/: EIGHT WAYS to play. index.html (play.src.html with the engine and the layout put in) and eightways.js (../out/eightways.json)."""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import surfkit as S  # noqa: E402

rd = lambda *p: open(os.path.join(HERE, *p)).read()                                # noqa: E731
font = {k: {c: g.split("/") for c, g in f.items()} for k, f in (
    ("F3", dict(S.E.F3, **{"'": "010/010/000/000/000", "!": "010/010/010/000/010", "<": "001/010/100/010/001"})),
    ("F5", dict(S.E.F5, **{"!": "1/1/1/1/1/0/1", ":": "0/0/1/0/1/0/0", "'": "1/1/0/0/0/0/0", "Q": "01110/10001/10001/10001/10101/10010/01101", "J": "00111/00010/00010/00010/00010/10010/01100"})))}


def clips():
    """../clips/*.json and .raw, the displays' clips, as many as there are: {name: {n, fps, raw}}"""
    at, out = os.path.join(HERE, "..", "clips"), {}
    for f in sorted(os.listdir(at)) if os.path.isdir(at) else []:
        if f.endswith(".json") and os.path.exists(os.path.join(at, f[:-5] + ".raw")):
            raw = open(os.path.join(at, f[:-5] + ".raw"), "rb").read()
            out[f[:-5]] = dict(n=len(raw) // 1536, fps=json.load(open(os.path.join(at, f))).get("fps", 12), raw=base64.b64encode(raw).decode())
    return json.dumps(out, separators=(",", ":"))


os.makedirs(os.path.join(HERE, "site"), exist_ok=True)
d = json.loads(rd("..", "out", "eightways.json"))
for k in ("panels", "path", "views"):                                               # the storyboard's, not the game's
    d.pop(k, None)
open(os.path.join(HERE, "site", "eightways.js"), "w").write("var EIGHTWAYS=" + json.dumps(d, separators=(",", ":")) + ";\n")
src = rd("play.src.html")
for mark, text in (("/*ENGINE*/", rd("..", "..", "retro", "play", "engine.js") + "\n" + rd("oengine.js") + "\n" + rd("otable.js")), ("/*SOUND*/", rd("..", "..", "web", "shell", "sound.js")), ("/*MUSIC*/{}", rd("..", "music", "songs.json")), ("/*CLIPS*/{}", clips()), ("/*FONT*/{}", json.dumps(font, separators=(",", ":")))):
    assert src.count(mark) == 1, mark
    src = src.replace(mark, text)
open(os.path.join(HERE, "site", "index.html"), "w").write(src)
print("site: %d KB" % (sum(os.path.getsize(os.path.join(HERE, "site", f)) for f in os.listdir(os.path.join(HERE, "site"))) // 1024))
