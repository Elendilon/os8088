"""wm_timer (wm-a item 18), base against new: every delay at the ticks that
matter, and THE ORDER OF THE STORES - the deadline before [wm_tarm], which is
what was wrong with the form the pass's draft had.
    python3 t_wmtimer.py big|emu|mega [--break]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dh import *
from unicorn import UC_HOOK_MEM_WRITE
arm = sys.argv[1]; H = os.environ.get("KSP25_H", "/tmp/h"); P = Pair(H + "/base-" + arm, H + "/new-" + arm); w = []
if "--break" in sys.argv: P.n.plant("wm_timer", b"\x74", b"\x75", 1)
for k in (P.b, P.n):
    k.w = []; names = {k.lin("wm_tarm"): "tarm", k.lin("ui_post"): "post", k.lin("wm_wins") + k.equ["W_TIMER"]: "timer"}
    k.uc.hook_add(UC_HOOK_MEM_WRITE, lambda uc, t, a, n, v, k_, names=names, k=k: k.w.append((names[a], v & 0xFFFF)) if a in names else None)
n = bad = 0
for tk in (0, 1, 2, 0x7FFF, 0x8000, 0xFFFE, 0xFFFF):
    for ax in list(range(0, 600)) + list(range(600, 65536, 97)) + [65535, 65534, (-tk) & 0xFFFF]:
        o = []
        for k in (P.b, P.n):
            k.w.clear(); k.sw("ticks", tk); k.sb("wm_tarm", 0); k.sb("ui_post", 0)
            r = k.call("wm_timer", ax=ax, bx=k.off("wm_wins")); o.append((list(k.w), [r[x] for x in ("ax", "cx", "dx", "si", "di", "bp", "cf", "ok", "spd")], r["bx"] - k.off("wm_wins")))
        n += 1; good = o[0] == o[1] and (ax == 0 or [x for x, _ in o[1][0]] == ["timer", "tarm", "post"]); bad += not good
        if not good and bad < 4: print("  DIFF ticks %X ax %X" % (tk, ax), o)
print(arm, n, "FAIL %d" % bad if bad else "ok"); sys.exit(bool(bad))
