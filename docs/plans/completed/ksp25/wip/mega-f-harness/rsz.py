#!/usr/bin/env python3
# rsz.py <map> <mega.inc> <lo> <hi>: sizes of the global labels in a line range
import re, sys
mp, src, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
syms = {}   # name -> (section, addr)
sec = None
allsyms = []
for l in open(mp):
    m = re.match(r'^---- Section (\S+)', l)
    if m: sec = m.group(1); continue
    m = re.match(r'^\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$', l)
    if m and sec:
        real, virt, name = int(m.group(1),16), int(m.group(2),16), m.group(3)
        if '.' in name[1:] and not name.startswith('..'): 
            continue
        syms[name] = (sec, virt); allsyms.append((sec, virt, name))
allsyms.sort()
nxt = {}
for i,(s,a,n) in enumerate(allsyms):
    j = i+1
    while j < len(allsyms) and allsyms[j][0]==s and allsyms[j][1]==a: j+=1
    nxt[n] = allsyms[j][1]-a if j < len(allsyms) and allsyms[j][0]==s else None
tot = {}
for i,l in enumerate(open(src, errors='replace'),1):
    if i<lo or i>hi: continue
    m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):', l)
    if m and m.group(1) in syms:
        n = m.group(1); s,a = syms[n]
        print("%5d %-8s %04X %5s %s" % (i, s, a, nxt[n], n))
        tot[s] = tot.get(s,0)+(nxt[n] or 0)
print(tot)
