#!/usr/bin/env python3
"""site/: the page that plays the SUPERCELL designs (index.html), a script and a picture a table.
    python3 mkpage.py        after the painters' scripts have written out/<name>.json"""
import html
import json
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)                                             # noqa: E731
DOC = P("..", "..", "FLOPPY-FLIPPER-SUPERCELL.md")
b = lambda t: re.sub(r"\*+(.+?)\*+", r"<b>\1</b>", html.escape(t.strip()))          # noqa: E731
up = lambda t: t[:1].upper() + t[1:]                                              # noqa: E731


def part(n):
    s = open(DOC).read()
    if "\n## %d. " % n not in s:
        return ""
    s = s[s.index("\n## %d. " % n) + 4:]
    return s[:s.index("\n## ")] if "\n## " in s else s


def rows(s):
    return [[c for c in ln.strip("|").split("|")] for ln in s.splitlines() if ln.startswith("|") and "---" not in ln]


def extras():
    return "".join("<div><dt>%s</dt><dd>%s.</dd></div>" % (up(re.sub(r"</?b>", "", b(r[0]))), up(b(r[1])).rstrip(".")) for r in rows(part(9))[1:])


def compare():
    r = rows(part(12))
    if not r:
        return ""
    out = "<div class=\"scroll\"><table><thead><tr>" + "".join("<th>%s</th>" % up(b(c).lower()) for c in r[0]) + "</tr></thead><tbody>"
    return out + "".join("<tr><th>%s</th>%s</tr>" % (up(b(q[0])), "".join("<td>%s</td>" % up(b(c)) for c in q[1:])) for q in r[1:]) + "</tbody></table></div>"


def pick():
    s = part(12)
    s = s[s.index("**The recommendation"):] if "**The recommendation" in s else ""
    return "".join("<p>%s</p>" % b(re.sub(r" \(section \d+\)", "", p.replace("\n", " "))) for p in re.split(r"\n\n+", s) if p.strip() and p[0] not in "|#!-")


def main():
    os.makedirs(P("site", "tables"), exist_ok=True)
    words = [w for w in json.load(open(P("words.json"))) if os.path.exists(P("out", w["id"] + ".json"))]
    for w in words:
        doc = open(P("out", w["id"] + ".json")).read()
        open(P("site", "tables", w["id"] + ".js"), "w").write("STORM.add(" + doc + ");\n")
        im = Image.open(P("out", w["id"] + ".png")).convert("RGB")
        im.resize((320, 768), Image.NEAREST).save(P("site", "tables", w["id"] + ".png"), optimize=True)
        print(w["id"], len(doc) // 1024, "KB")
    s = open(P("page.src.html")).read()
    for k, v in (("/*WORDS*/[]", json.dumps(words)), ("<!--COMPARE-->", compare()), ("<!--PICK-->", pick()), ("<!--EXTRAS-->", extras())):
        s = s.replace(k, v)
    open(P("site", "index.html"), "w").write(s)


if __name__ == "__main__":
    main()
