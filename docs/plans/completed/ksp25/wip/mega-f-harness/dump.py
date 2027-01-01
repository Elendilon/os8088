#!/usr/bin/env python3
# dump.py <lst> <startlabel> <endlabel>: compact listing, code lines only
import sys,re
lst, a, b = sys.argv[1:4]
on=False
for l in open(lst, errors='replace'):
    l=l.rstrip('\n')
    if not on:
        if re.search(r'<\d+>\s+'+re.escape(a)+r':', l): on=True
        else: continue
    if re.search(r'<\d+>\s+'+re.escape(b)+r':', l): break
    m = re.match(r'\s*\d+\s+([0-9A-F]{8})\s+(\S+)\s+<\d+>\s?(.*)', l)
    if m:
        src = m.group(3)
        src = re.sub(r'\s*;.*$', '', src)
        print("%s %-18s %s" % (m.group(1)[4:], m.group(2), src.strip()))
        continue
    m = re.match(r'\s*\d+\s+<\d+>\s?(.*)', l)
    if m:
        s = m.group(1).strip()
        if s and not s.startswith(';') :
            s = re.sub(r'\s*;.*$', '', s)
            print("     %s" % s)
