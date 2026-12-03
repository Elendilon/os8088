#!/usr/bin/env python3
"""TREASURE VAULT's clock study, compiled and drawn (host only; ../../clockkit.py is the kit and says what each
option does, frames.py holds the concepts).    python3 docs/plans/bonanza-courses/vault/clocks/sheet.py --help"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

# the course's colour select: palette 0, bright, `ground 15` - colour 0 is BRIGHT WHITE here, not black, so the
# tool's BLK ink (the edges, the void, the digits' default ink) is white on the CGA (SPEC.md 141.16.6)
clockkit.PALS[0] = ((255, 255, 255), (85, 255, 85), (255, 85, 85), (255, 255, 85))

POSITIONS = ("the vault floor (10, 14)",)


def installed(concept="chest", z=4):
    """clocks/<concept>.png: the installed clock cropped out of the course's REAL compiled picture (the kit's cache,
    so run the concept first), "47" in its digits' blocks, CGA left and Hercules right"""
    import bbcourse as B
    from PIL import Image
    here = os.path.dirname(os.path.abspath(__file__))
    cfg = {"cache": os.environ.get("CLOCKKIT_CACHE") or os.path.join(here, "cache")}
    d, pic = clockkit.load(cfg, concept)
    p = d["clocks"][0]
    cx, cy = clockkit.centre(p, d)
    w, h = 112, 88
    ims = [clockkit.crop(B, pic, d, cx - w // 2, cy - 30 - h // 2, w, h, card, 0) for card in ("cga", "herc")]
    out = Image.new("RGB", (2 * w * z + 8, h * z), (70, 70, 70))
    for i, im in enumerate(ims):
        out.paste(im.resize((w * z, h * z), Image.NEAREST), (i * (w * z + 8), 0))
    path = os.path.join(here, "%s.png" % concept)
    out.save(path)
    return path


if __name__ == "__main__":
    if sys.argv[1:2] == ["--help"]:
        print(clockkit.__doc__ + "\n    python3 vault/clocks/sheet.py --installed   clocks/chest.png, the installed clock")
    elif sys.argv[1:2] == ["--installed"]:
        sys.path.insert(0, os.path.join(clockkit.ROOT, "tools"))
        print(installed())
    else:
        clockkit.main(course="vault", palette=0, positions=POSITIONS)
