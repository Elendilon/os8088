#!/usr/bin/env python3
"""The chooser page: index.html, scenes/, shots/, songs/ in OUT, from words.json, ../out/*.json and a folder of rendered songs.
    python3 mkpage.py OUT [--songs DIR]        DIR holds songs.json: [{"title", "sec", "src"}] and the files"""
import argparse
import json
import os
import shutil

import shots

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--songs")
    a = ap.parse_args()
    words = [w for w in json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "..", "out", w["id"] + ".json"))]
    os.makedirs(os.path.join(a.out, "scenes"), exist_ok=True)
    for w in words:
        shutil.copy(os.path.join(HERE, "..", "out", w["id"] + ".json"), os.path.join(a.out, "scenes"))
    pics = shots.main(a.out)
    for w in words:
        w["shots"] = pics.get(w["id"], [])
    songs = []
    if a.songs:
        os.makedirs(os.path.join(a.out, "songs"), exist_ok=True)
        for s in json.load(open(os.path.join(a.songs, "songs.json"))):
            shutil.copy(os.path.join(a.songs, s["src"]), os.path.join(a.out, "songs"))
            songs.append(dict(s, src="songs/" + os.path.basename(s["src"])))
    shutil.copy(os.path.join(HERE, "..", "..", "..", "postcard", "art", "page", "player.js"), a.out)
    h = open(os.path.join(HERE, "index.src.html")).read()
    h = h.replace("/*WORDS*/[]", json.dumps(words)).replace("/*SONGS*/[]", json.dumps(songs))
    open(os.path.join(a.out, "index.html"), "w").write(h)


if __name__ == "__main__":
    main()
