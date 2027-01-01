#!/usr/bin/env python3
"""print top-level labels of one section of a nasm map with sizes"""
import sys,re
mapf, sec = sys.argv[1], sys.argv[2]
L = open(mapf).read().split('\n')
# second occurrence (symbols) of "---- Section X ---"
idx=[i for i,l in enumerate(L) if l.startswith('---- Section %s '%sec)]
i=idx[-1]
syms=[]
for l in L[i+1:]:
    if l.startswith('---- Section'): break
    m=re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)',l)
    if m: syms.append((int(m.group(2),16),m.group(3)))
# section length
for l in L:
    m=re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+\w+\s+(\S+)',l)
    if m and m.group(5)==sec: length=int(m.group(4),16); vstart=int(m.group(1),16)
syms.sort()
top=[(a,n) for a,n in syms if '.' not in n]
end=vstart+length
for k,(a,n) in enumerate(top):
    nxt=top[k+1][0] if k+1<len(top) else end
    print("%04X %5d %s"%(a,nxt-a,n))
print("total",length)
