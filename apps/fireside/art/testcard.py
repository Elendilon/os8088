#!/usr/bin/env python3
"""A small scene with one of everything, for the engine's checks and the packer. Not on the disk."""
import numpy as np
import firekit as F


def build():
    s = F.Scene("testcard", 600)
    X, Y = s.grid()
    s.paint(s.all, F.ramp(["#0a1030", "#28407a"], Y / 720))
    w = s.win(0, 520, 320, 720)
    X, Y = s.grid(w)
    s.paint(w, F.ramp(["#2a1408", "#7a4018", "#c88038"], F.grain(X, Y, 1)))
    w = s.win(60, 560, 160, 660)
    X, Y = s.grid(w)
    s.paint(w, *F.figure([(F.circle(X, Y, (110, 610), 40), ["#400808", "#c02020", "#ff9080"]),
                          (F.ellipse(X, Y, (95, 600), 8, 12, 20), ["#a0a0a0", "#ffffff", "#ffffff"])], X, Y))
    XX, YY = s.grid()
    s.maps["fire"] = np.exp(-((XX - 250) ** 2 + (YY - 640) ** 2) / 6000)
    s.moods = ["base", "dim"]

    def relight(m, g, rgb, win):
        f = s.maps["fire"][win][..., None]
        o = rgb * (1 if m == "base" else 0.4)
        return o + g * 0.35 * f * np.array([1, .6, .2], np.float32) * (0.3 + rgb)
    s.relight = relight
    s.flicker()

    def fire(X, Y, k):
        n = F.fbm(X, Y + k * 3, (8, 12), 3)
        d = F.ellipse(X, Y, (250, 640), 20, 30)
        return F.ramp(["#400000", "#ff6000", "#ffff80"], n), F.aa(d + n * 20 - 8)
    s.animate("fire", s.win(220, 600, 280, 680), fire, 16, 24, 80, zone="low", seq=[0, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])

    def lamp(X, Y, k):
        return F.rgb8("#ffd040") * (0.2 + 0.8 * (k == 1)), F.aa(F.circle(X, Y, (30, 680), 9))
    s.animate("lamp", s.win(15, 660, 45, 700), lamp, 2, 1, 0, kind="state", zone="low")
    m = np.zeros((600, 320), bool)
    m[0:170] = True
    s.snow("snow", m, layers=((10, 1, 2, 0.6), (5, 2, 3, 1)), zone="top")

    def ball(at, c):
        return lambda X, Y, k: F.figure([(F.circle(X, Y, (at[0] + k * 3, at[1]), 12), c)], X, Y)
    s.clip("ball", s.win(160, 560, 215, 620), ball((180, 590), ["#103010", "#30a030", "#c0ffc0"]), 7,
           {"go": [(k, 80) for k in (0, 1, 2, 3, 2, 1)], "far": [(0, 60), (2, 60), (4, 60), (6, 300), (3, 60)]}, "go")
    s.clip("up", s.win(100, 60, 160, 110), ball((120, 84), ["#401030", "#c040a0", "#ffc0f0"]), 5, {"slide": [(k, 100) for k in (0, 1, 2, 3, 4, 3, 2, 1)]})
    s.script = [("wait", 2), ("play", "ball", "far"), ("state", "lamp", 1), ("sfx", "ding"), ("wait", 2), ("mood", "dim", 1.5), ("wait", 2), ("cam", 0, 5), ("loop", "up", "slide"),
                ("wait", 3), ("playw", "up", "slide"), ("rate", "snow-0", 0), ("wait", 1), ("rate", "snow-0", 70), ("loop", "up", None), ("mood", "base", 1), ("cam", 400, 5), ("state", "lamp", 0),
                ("fade", "out", 1), ("fade", "in", 1)]
    s.view("top", 0)
    s.view("room", 400)
    return s


if __name__ == "__main__":
    build().save()
