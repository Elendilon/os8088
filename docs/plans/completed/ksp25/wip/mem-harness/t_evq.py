"""evq_push / evq_pop / evq_mup / evq_drain: base against tip, random op sequences."""
import sys, random, struct
from kh import K
arm = sys.argv[1] if len(sys.argv) > 1 else "big"
A = K("/home/user/ksp25/scratch/mem/base-" + arm)
B = K("/home/user/ksp25/scratch/mem/tip-" + arm)
BREAK = "--break" in sys.argv

def state(k):
    return (k.gb("evq_head"), k.gb("evq_tail"), k.gb("evq_count"), k.rb(k.lin("evq_buf"), 128),
            k.rb(k.lin("wm_wins"), 64), k.gb("wm_wkdef"))

def rec_at(k):   # a scratch record in KERNEL_SEG .bss: ui_ev
    return k.off("ui_ev")

random.seed(int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1)
nops = 0
for trial in range(300):
    A.reset(); B.reset()
    if BREAK:       # the tip's full arm stores a count one short: `mov ah, EVQ_CAP - 1` -> - 2
        a0 = B.lin("evq_push"); code = B.rb(a0, 64); i = code.index(b"\xB4\x0F")
        B.wb(a0 + i + 1, 0x0E)
    # random starting ring: head anywhere, count anywhere
    h = random.randrange(16) * 8; c = random.randrange(17)
    buf = bytearray(random.getrandbits(8) for _ in range(128))
    # types 0..5 so WAKE (4) and MUP (2) turn up; wake records name a window slot
    for i in range(16):
        struct.pack_into("<H", buf, i*8, random.choice([1, 1, 2, 3, 4, 4, 5]))
    for k in (A, B):
        k.sb("evq_head", h); k.sb("evq_tail", (h + c*8) & 0x7F); k.sb("evq_count", c)
        k.uc.mem_write(k.lin("evq_buf"), bytes(buf))
    # wake records point at wm_wins (a real W_WKQ byte gets touched): per kernel address
    wkq = random.choice([0, 1, 1, 2])
    for k in (A, B):
        for i in range(16):
            if struct.unpack_from("<H", buf, i*8)[0] == 4:
                k.ww(k.lin("evq_buf") + i*8 + 2, k.off("wm_wins"))
        k.sb("wm_wins", wkq, k.equ["W_WKQ"])
    for step in range(40):
        op = random.choice(["push", "push", "push", "pop", "pop", "mup", "drain"])
        fl = random.choice([0x0202, 0x0002, 0x0203, 0x0003])
        recv = bytes(random.getrandbits(8) for _ in range(8))
        if random.random() < 0.3:
            recv = struct.pack("<H", 4) + recv[2:]
        outs = []
        for k in (A, B):
            ev = rec_at(k)
            k.uc.mem_write(k.kseg*16 + ev, recv)
            if op == "push":
                if recv[0:2] == b"\x04\x00":
                    k.ww(k.kseg*16 + ev + 2, k.off("wm_wins"))
                r = k.call("evq_push", si=ev, flags=fl)
                outs.append((r["ok"], r["spd"], r["ax"], r["bx"], r["cx"], r["dx"], r["si"] - ev, r["di"], r["es"], r["fl"], state(k)))
            else:
                name = {"pop": "evq_pop", "mup": "evq_mup", "drain": "evq_drain"}[op]
                r = k.call(name, di=ev, flags=fl)
                got = k.rb(k.kseg*16 + ev, 8)
                if got[0:2] == b"\x04\x00":      # a wake's window is this kernel's own address
                    got = got[0:2] + b"WW" + got[4:]
                fmask = 0x0201 if op == "pop" else 0x0200
                if op == "pop" and not r["cf"] == 0: pass
                outs.append((r["ok"], r["spd"], r["ax"], r["bx"], r["cx"], r["dx"], r["si"], r["di"] - ev, r["es"], r["fl"] & fmask, r["cf"] if op != "drain" else 0, got, state(k)))
        nops += 1
        a, b = outs
        # the ring's wake records hold each kernel's own wm_wins offset: normalise
        def norm(o, k):
            st = o[-1]
            ring = bytearray(st[3])
            for i in range(16):
                if struct.unpack_from("<H", ring, i*8)[0] == 4 and struct.unpack_from("<H", ring, i*8+2)[0] == k.off("wm_wins"):
                    ring[i*8+2:i*8+4] = b"WW"
            return o[:-1] + ((st[0], st[1], st[2], bytes(ring), st[4], st[5]),)
        a, b = norm(a, A), norm(b, B)
        if a != b:
            print("MISMATCH trial", trial, "step", step, op)
            for x, y in zip(a, b):
                if x != y: print("  base", x, "\n  tip ", y)
            sys.exit(1)
        if not a[0]:
            print("did not return cleanly", trial, step, op); sys.exit(1)
print("evq: %d ops identical on kern_%s" % (nops, arm))
