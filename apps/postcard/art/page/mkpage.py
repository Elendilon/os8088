#!/usr/bin/env python3
"""The page that plays the cards in a browser: index.html, player.js (Fireside's), cards/, shots/ and songs/ in OUT.
    python3 mkpage.py OUT --songs DIR      DIR: a sound file a song, their names in the songs' order (tools/fsmusic.py wav, then mp3)"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRE = os.path.join(HERE, "..", "..", "..", "fireside")
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--songs", required=True)
    ap.add_argument("--manifest", default=os.path.join(HERE, "..", "..", "..", "..", "build", "fireside", "music", "manifest.json"))
    a = ap.parse_args()
    from PIL import Image
    for d in ("cards", "shots", "songs"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    cards = [w for w in json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "..", "out", w["id"] + ".json"))]
    for w in cards:
        shutil.copy(os.path.join(HERE, "..", "out", w["id"] + ".json"), os.path.join(a.out, "cards"))
        w["shot"] = "shots/%s.png" % w["id"]
        Image.open(os.path.join(HERE, "..", "out", w["id"] + ".png")).convert("RGB").resize((640, 480), Image.NEAREST).quantize(255, dither=0).save(os.path.join(a.out, w["shot"]), optimize=True)
    songs = []
    for m, f in zip(json.load(open(a.manifest))["songs"], sorted(os.listdir(a.songs))):
        shutil.copy(os.path.join(a.songs, f), os.path.join(a.out, "songs"))
        songs.append(dict(title=m["title"], src="songs/" + f))
    shutil.copy(os.path.join(FIRE, "art", "page", "player.js"), a.out)
    h = open(os.path.join(HERE, "index.src.html")).read()
    h = h.replace("/*CARDS*/[]", json.dumps(cards)).replace("/*SONGS*/[]", json.dumps(songs))
    open(os.path.join(a.out, "index.html"), "w").write(h)


if __name__ == "__main__":
    main()
