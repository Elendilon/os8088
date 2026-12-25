#!/usr/bin/env python3
"""site/: the page that plays the Christmas designs' storyboards (index.html), and a script and a picture a table.
    python3 mkpage.py        after the painters' scripts have written out/<name>.json"""
import html
import json
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)                                             # noqa: E731


DOC = P("..", "..", "FLOPPY-FLIPPER-CHRISTMAS.md")


def mech():
    s = open(DOC).read()
    s = s[s.index("## 2. "):s.index("## 3. ")]
    b = lambda t: re.sub(r"\*+(.+?)\*+", r"\1", html.escape(t.strip()))                # noqa: E731
    rows = [[b(c) for c in ln.strip("|").split("|")] for ln in s.splitlines() if ln.startswith("| **")]
    cap = lambda t: t if t == "free" else t.capitalize()                              # noqa: E731
    return "".join("<div><dt>%s</dt><dd>%s<i>%s</i></dd></div>" % (r[0], r[1][0].upper() + r[1][1:], "Free for any table" if r[2] == "free" else cap(r[2])) for r in rows)


def verdict():
    s = open(DOC).read()
    s = s[s.index("## 12. "):]
    b = lambda t: re.sub(r"\*+(.+?)\*+", r"<b>\1</b>", html.escape(t.strip()))   # noqa: E731
    s = s[:s.index("**What painting them settled")]
    rows = [[b(c) for c in ln.strip("|").split("|")] for ln in s.splitlines() if ln.startswith("|") and "---" not in ln]
    out = "<div class=\"scroll\"><table><thead><tr>" + "".join("<th>%s</th>" % c.title().replace("Do Not", "Do not").replace("Cat Did It", "cat did it").replace("The Sprouts", "the sprouts").replace("Not Shake", "not shake").replace("Do not Shake", "Do not shake").replace("Peeking", "peeking") for c in rows[0])
    out += "</tr></thead><tbody>" + "".join("<tr><th>%s</th>%s</tr>" % (r[0], "".join("<td>%s</td>" % c for c in r[1:])) for r in rows[1:])
    out += "</tbody></table></div>"
    for para in re.split(r"\n\n+", s):
        if para and para[0] not in "|#!":
            out += "<p>%s</p>" % b(re.sub(r" \(section \d+\)", "", para.replace("\n", " ")))
    return out


def main():
    os.makedirs(P("site", "tables"), exist_ok=True)
    words = [w for w in json.load(open(P("words.json"))) if os.path.exists(P("out", w["id"] + ".json"))]
    for w in words:
        doc = open(P("out", w["id"] + ".json")).read()
        open(P("site", "tables", w["id"] + ".js"), "w").write("YULE.add(" + doc + ");\n")
        Image.open(P("out", w["id"] + "-thumb.png")).save(P("site", "tables", w["id"] + ".png"), optimize=True)
        print(w["id"], len(doc) // 1024, "KB")
    s = open(P("page.src.html")).read().replace("/*WORDS*/[]", json.dumps(words)).replace("<!--VERDICT-->", verdict()).replace("<!--MECH-->", mech())
    open(P("site", "index.html"), "w").write(s)


if __name__ == "__main__":
    main()
