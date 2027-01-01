#!/usr/bin/env python3
"""dis.py <arm> <section> <label> [endlabel]: ndisasm of a label's span from scratch/<arm>.bin using the map"""
import sys, re, subprocess
S = "/home/user/ksp25/scratch/boot"
arm, sec, lab = sys.argv[1:4]
end = sys.argv[4] if len(sys.argv) > 4 else None
L = open("%s/%s.map" % (S, arm)).read().split("\n")
info = None
for l in L:
    m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+\w+\s+(\.\S+)', l)
    if m and m.group(5) == sec: info = (int(m.group(1), 16), int(m.group(2), 16), int(m.group(4), 16))
vstart, start, length = info
idx = [i for i, l in enumerate(L) if l.startswith('---- Section %s ' % sec)]
ss = []
for l in L[idx[-1]+1:]:
    if l.startswith('---- Section'): break
    m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)', l)
    if m: ss.append((int(m.group(2), 16), m.group(3)))
ss.sort()
d = dict((n, a) for a, n in ss)
a0 = d[lab]
top = [a for a, n in ss if '.' not in n and a > a0]
a1 = d[end] if end else (top[0] if top else vstart + length)
data = open("%s/%s.bin" % (S, arm), "rb").read()[start + a0 - vstart: start + a1 - vstart]
open(S + "/dis.tmp", "wb").write(data)
out = subprocess.run(["ndisasm", "-b16", "-o", hex(a0), S + "/dis.tmp"], capture_output=True, text=True).stdout
lab_at = {}
for a, n in ss:
    if a0 <= a < a1: lab_at.setdefault(a, []).append(n)
allsym = {}
for l in L:
    m = re.match(r'\s*([0-9A-F]{8})\s+([0-9A-F]{8})\s+(\S+)\s*$', l)
    if m: allsym.setdefault(int(m.group(2), 16), m.group(3))
for l in out.split("\n"):
    m = re.match(r'([0-9A-F]{8})\s+(\S+)\s+(.*)', l)
    if not m: continue
    a = int(m.group(1), 16)
    for n in lab_at.get(a, []): print("      %s:" % n)
    txt = m.group(3)
    mm = re.search(r'0x([0-9a-f]{3,4})\b', txt)
    note = ""
    if mm:
        v = int(mm.group(1), 16)
        if txt.startswith(("call 0x", "jmp 0x", "j", "loop")) and v in dict(ss and [(x, y) for x, y in ss]):
            note = "  ; " + dict(ss)[v]
        elif v in allsym and v > 0x40: note = "  ; ?" + allsym[v]
    print("%04X %-14s %s%s" % (a, m.group(2), txt, note))
print("; %d bytes" % len(data))
