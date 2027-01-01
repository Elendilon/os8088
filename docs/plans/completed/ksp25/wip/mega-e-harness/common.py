import os, random, struct, sys
from kh import *
BASE_TREE = "/home/user/ksp25/base/tree"
TIP_TREE = "/home/user/wt/mega-e"
SC = "/home/user/ksp25/scratch/mega-e"
def kerns(defs=()):
    tag = "".join(d.replace("-D", "_") for d in defs)
    kb = Kern(BASE_TREE, SC + "/kb" + tag, defs)
    kt = Kern(TIP_TREE, SC + "/kt" + tag, defs)
    return kb, kt
CF = 1
def cf(r): return r["fl"] & 1
