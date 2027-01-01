#!/usr/bin/env python3
"""dead3.py <arm>: rename every textual top-level label definition in the boot sections and see which names nasm then misses."""
import sys, re, json, os, subprocess, shutil, glob
S = "/home/user/ksp25/scratch/boot"
ARM = {"big": ("", ["-DKERN_BIG"]), "small": ("smallk", ["-DKERN_SMALL"]),
       "emu": ("emuk", ["-DKERN_BIG", "-DKERN_EMU"]), "mega": ("megak", ["-DKERN_BIG", "-DKERN_MEGA"])}
arm = sys.argv[1]
secs = sys.argv[2:] or [".boot2", ".boot3", ".ovl", ".boot3m"]
sub, defs = ARM[arm]
bd = os.path.join("build", sub) if sub else "build"
k = json.load(open(os.path.join(bd, "kernel.kz.json")))
kz = ["-DKZIP", "-DKZ_SECS=%d" % k["ksecs"], "-DKZ_RPARA=%d" % k["rpara"], "-DKZ_NBLK=%d" % k["nblk"], "-DKZ_HEADSEC=%d" % k["headsecs"]]
L = open("%s/%s.map" % (S, arm)).read().split("\n")
names = {}
for sec in secs:
    idx = [i for i, l in enumerate(L) if l.startswith('---- Section %s ' % sec)]
    if not idx: continue
    ss = []
    for l in L[idx[-1]+1:]:
        if l.startswith('---- Section'): break
        m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)', l)
        if m and '.' not in m.group(3): ss.append((int(m.group(2), 16), m.group(3)))
    ss.sort()
    for i, (a, n) in enumerate(ss):
        names[n] = (sec, a, (ss[i+1][0] if i+1 < len(ss) else a) - a)
skip = set()
while True:
    renamed = set()
    kx = S + "/kx"
    shutil.rmtree(kx, ignore_errors=True)
    os.makedirs(kx + "/kernel"); os.makedirs(kx + "/boot")
    for d in ("kernel", "boot"):
        for f in glob.glob(d + "/*.inc") + glob.glob(d + "/*.asm"):
            t = open(f, errors="replace").read()
            def rep(m):
                n = m.group(1)
                if n in names and n not in skip:
                    renamed.add(n); return n + "__d" + m.group(2)
                return m.group(0)
            t2 = re.sub(r'(?m)^([A-Za-z_][A-Za-z0-9_]*)(:)', rep, t)
            open(kx + "/" + f, "w").write(t2)
    r = subprocess.run(["nasm", "-f", "bin", "-I", kx + "/kernel/", "-I", "apps/", "-I", bd + "/", *defs, *kz,
                        "-o", S + "/dead3.bin", kx + "/kernel/kernel.asm"], capture_output=True, text=True)
    crit = set(re.findall(r"symbol `([^']+)' not defined before use", r.stderr))
    if not crit: break
    skip |= crit
print("critical-use (referenced):", " ".join(sorted(skip)))
missing = set(re.findall(r"symbol `([^']+)' not defined", r.stderr))
open(S + "/dead3.err", "w").write(r.stderr)
other = [l for l in r.stderr.split("\n") if l and "not defined" not in l]
print("renamed %d of %d labels; nasm missed %d; other errors: %d" % (len(renamed), len(names), len(missing), len(other)))
for l in other[:8]: print("   ", l[:200])
for n in sorted(renamed - missing, key=lambda n: (names[n][0], names[n][1])):
    print("UNREFERENCED %-8s %04X %4d %s" % (names[n] + (n,)))
nr = sorted(set(names) - renamed, key=lambda n: (names[n][0], names[n][1]))
print("not textual (macro-made):", " ".join(nr))
shutil.rmtree(kx, ignore_errors=True)
