#!/usr/bin/env python3
"""rsz.py <map> <src.inc>... : span of every top-level label the sources define, per section."""
import re, sys
mapf, srcs = sys.argv[1], sys.argv[2:]
names = {}
for s in srcs:
    for ln in open(s, encoding='latin-1'):
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*:', ln)
        if m: names[m.group(1)] = s
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s+(resb|resw|db|dw|times)\b', ln)
        if m: names[m.group(1)] = s
sec = None; syms = {}
for ln in open(mapf):
    m = re.match(r'^---- Section (\S+) ', ln)
    if m: sec = m.group(1); syms.setdefault(sec, []); continue
    m = re.match(r'^\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$', ln)
    if m and sec: syms[sec].append((int(m.group(2), 16), m.group(3)))
tot = {}
for sec, l in syms.items():
    l = sorted(set(l))
    tops = [(a, n) for a, n in l if '.' not in n]
    for i, (a, n) in enumerate(tops):
        if n in names:
            nxt = tops[i+1][0] if i+1 < len(tops) else a
            # next top label with a greater address
            j = i+1
            while j < len(tops) and tops[j][0] == a: j += 1
            nxt = tops[j][0] if j < len(tops) else a
            print("%-8s %04X %5d  %-28s %s" % (sec, a, nxt-a, n, names[n].split('/')[-1]))
            tot[(sec, names[n].split('/')[-1])] = tot.get((sec, names[n].split('/')[-1]), 0) + nxt - a
for k in sorted(tot): print("TOTAL", k, tot[k])
