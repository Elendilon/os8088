#!/usr/bin/env python3
"""assemble one kernel arm with the KZIP pass-2 numbers into scratch; print boot sections.
usage: kasm.py [--src DIR] arm...   (run from worktree root)"""
import json, os, subprocess, sys, re
S = "/home/user/ksp25/scratch/boot"
ARM = {"big": ("", ["-DKERN_BIG"]), "small": ("smallk", ["-DKERN_SMALL"]),
       "emu": ("emuk", ["-DKERN_BIG", "-DKERN_EMU"]), "mega": ("megak", ["-DKERN_BIG", "-DKERN_MEGA"])}
def secs(mapf):
    out = {}
    for l in open(mapf):
        m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+\w+\s+(\.\S+)', l)
        if m: out[m.group(5)] = int(m.group(4), 16)
    return out
def build(arm, src=".", tag=""):
    sub, defs = ARM[arm]
    bd = os.path.join("build", sub) if sub else "build"
    k = json.load(open(os.path.join(bd, "kernel.kz.json")))
    kz = ["-DKZIP", "-DKZ_SECS=%d" % k["ksecs"], "-DKZ_RPARA=%d" % k["rpara"],
          "-DKZ_NBLK=%d" % k["nblk"], "-DKZ_HEADSEC=%d" % k["headsecs"]]
    base = os.path.join(S, arm + tag)
    cmd = ["nasm", "-f", "bin", "-w+error", "-I", src + "/kernel/", "-I", src + "/apps/", "-I", bd + "/",
           *defs, *kz, "--before", "[map all %s.map]" % base, "-l", base + ".lst",
           "-o", base + ".bin", src + "/kernel/kernel.asm"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(arm, "FAILED\n", r.stderr[-3000:]); return None
    return secs(base + ".map")
if __name__ == "__main__":
    a = sys.argv[1:]
    src = "."; tag = ""
    if a and a[0] == "--src": src = a[1]; a = a[2:]
    if a and a[0] == "--tag": tag = a[1]; a = a[2:]
    cols = [".boot2", ".boot3", ".boot3m", ".ovl", ".text", ".cold", ".bss", ".lowbss", ".vga", ".mega"]
    print("%-6s" % "arm" + "".join("%9s" % c for c in cols))
    for arm in a or list(ARM):
        s = build(arm, src, tag)
        if s: print("%-6s" % arm + "".join("%9d" % s.get(c, 0) for c in cols))
