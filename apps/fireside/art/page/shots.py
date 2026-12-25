#!/usr/bin/env python3
"""The stills of the chooser page: python3 shots.py OUT. Which moments, and what each shows, is SHOTS."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = json.load(open(os.path.join(HERE, "shots.json")))


def main(out):
    os.makedirs(os.path.join(out, "shots"), exist_ok=True)
    words = {sid: [None] * len(q) for sid, q in SHOTS.items()}

    def one(job):
        sid, k, ms, alt = job
        raw = os.path.join(out, "x-%s-%d.raw" % (sid, k))
        subprocess.check_output(["node", os.path.join(HERE, "..", "..", "..", "postcard", "art", "page", "film.js"), os.path.join(HERE, "..", "out", sid + ".json"), raw, "100000", str(ms), str(ms + 60)])
        a = np.fromfile(raw, np.uint8)[:192000].reshape(200, 320, 3)
        os.remove(raw)
        n = "shots/%s-%d.png" % (sid, k)
        Image.fromarray(a).resize((640, 480), Image.NEAREST).save(os.path.join(out, n), optimize=True)
        words[sid][k] = dict(src=n, alt=alt)
    with ThreadPoolExecutor(3) as ex:                                  # (three: other work shares the four cores)
        list(ex.map(one, [(sid, k, ms, alt) for sid, q in SHOTS.items() for k, (ms, alt) in enumerate(q)]))
    return words


if __name__ == "__main__":
    main(sys.argv[1])
