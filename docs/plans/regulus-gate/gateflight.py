#!/usr/bin/env python3
"""gateflight.py - a WHOLE LANE JUMP flown on MartyPC and recorded (the prototype of
docs/plans/REGULUS-GATE-PLAN.md 8). A MEASUREMENT and a recording, not a suite row.

A NEW RUN (galaxy 2A17h) by real keys, the system map's J to the gate to VATIS, then the
ship poked 2.15 km out and off the gate's axis, W held: the approach, the ring, the lane
and the arrival. The game runs FREE (its own ticks); a breakpoint at rr_mailbox stops it
once a frame, and each frame's glass (raw RGB) and guest cycles go to OUTDIR with
frames.json. gatevideo.py makes the films.

    python3 docs/plans/regulus-gate/gateflight.py vga|cga|herc OUTDIR
    GYAW=-7 GPITCH=2       the nose on the gate (the prototype's flights)
    NOLOCK=1 GYAW=0 GPITCH=0 GROLL=0 GOX=60 GOY=30   today's passage: the lock held off,
                           flown straight in
    UNLOCKAT=700           the lock let go inside 700 hu (the flat gate back to the mesh)
    TRACEAT=600            stop at the first frame inside 600 hu and trace it by instruction
"""
import sys, os, math, struct, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(ROOT)
sys.path.insert(0, ROOT + '/tests'); sys.path.insert(0, ROOT + '/tools')
import regulusgen as RG
import regulusflight as RF
from regulusgen import M, os88ui, rrprobe, NK, G, N, S, K
import rrbench as B
tag, out = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:
    RF.GAMEIMG = sys.argv[3]
LST = os.environ.get('SPINELST', 'build/regulus.lst')
machine = dict(RG.MACHINES)[tag]
os.makedirs(out, exist_ok=True)
D, OX, OY = int(os.environ.get('GD', 4300)), int(os.environ.get('GOX', 650)), int(os.environ.get('GOY', -220))
YAW, PITCH, ROLL = float(os.environ.get('GYAW', 14)), float(os.environ.get('GPITCH', -4)), float(os.environ.get('GROLL', 24))

def pose(fw):
    """The ship D hu out along the gate's axis and (OX, OY) off it, turned off the line."""
    GW = RG.__dict__.get('NB', None)
    import rrnavbench as NB
    rows = [list(r) for r in NB.gate_w(*fw)]
    y, p_, r = (math.radians(v) for v in (YAW, PITCH, ROLL))
    Ry = [[math.cos(y), 0, -math.sin(y)], [0, 1, 0], [math.sin(y), 0, math.cos(y)]]
    Rx = [[1, 0, 0], [0, math.cos(p_), -math.sin(p_)], [0, math.sin(p_), math.cos(p_)]]
    Rz = [[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]
    def mm(A, Bm): return [[sum(A[i][k] * Bm[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    Rm = mm(Rz, mm(Rx, Ry))
    ap = lambda v: [int(round(sum(Rm[i][k] * v[k] for k in range(3)))) for i in range(3)]
    return [ap(w) for w in rows], ap([-OX, -OY, D])

g, sblk, _r = G.new_run(0x2A17)
at = g["home"]
sy = G.generate(G.node_context(g, at))
with os88ui.boot(RF.SYSIMG, apps=RF.GAMEIMG, machine=machine, quick=True, verbose=False) as ui:
    m = ui.m
    ui.open_drive("B"); ui.still()
    w = ui.open("REGULUS.O88")
    p = rrprobe.Probe(m, w)
    ui.still()
    ui.press("Enter", done=False)
    p.wait(lambda d: d["bracket"] and d["frames"] > 0, "the door", 40.0)
    p.wait_ticks(9)
    RG.nr_pages(m, p, "TITLE: NEW RUN")
    p.wait_ticks(2)
    NK.key(p, "Enter", "NEW RUN -> fly")
    assert RG.fly_run(m, p, tag, 0x2A17, None) is not None
    RG.comms_quiet(m, p, tag, "NEW RUN's start")
    RG.calm(m, p, sy)
    vat = next(j for j in g["nodes"][at]["nb"] if len(g["nodes"][j]["nb"]) >= 3)
    gi = next(i for i, q in enumerate(sy["pois"]) if q["kind"] == N.K_GATE and G.gate_node(g, at, q["name"]) == vat)
    RG.map_jump(m, p, tag, sy, gi)
    RG.comms_quiet(m, p, tag, "the in-system jump's arrival")
    fw = N.local_facing(sy["pois"][gi], True)
    W, L = pose(fw)
    print("pose", W, L, flush=True)
    m.pause()
    b = p.block()
    sa = b["segs"]["STATE"] << 4
    m.write(sa + S.offs_of("WX"), struct.pack("<9h", *(W[0] + W[1] + W[2])))
    m.write(sa + S.offs_of("L"), struct.pack("<BhBhBh", 0, L[0], 0, L[1], 0, L[2]))
    m.write(sa + S.offs_of("L") + 11, struct.pack("<H", S.rlen(*L)))
    RG.fuel_full(m, sa)
    spine = b["spine"]
    bp = [{"type": "execseg", "seg": spine, "off": B.lstoff(LST, "rr_mailbox")}]
    m.breakpoints(bp)
    m.key("KeyW", down=True, up=False)
    frames, phase, after = [], "approach", 0
    TR = int(os.environ.get("TRACEAT", 0))
    import re
    NOLOCK = os.environ.get("NOLOCK")
    UNLOCKAT = int(os.environ.get("UNLOCKAT", 0))
    mm_ = re.search(r"C606([0-9A-F]{2})([0-9A-F]{2})00\s+mov byte \[SC_lock\], 0", open("build/rrflt.lst").read())
    lk = int(mm_.group(2) + mm_.group(1), 16)
    LANE, SYSM = K["RRMO_LANE"], K["RRMO_SYSTEM"]
    lo = S.offs_of("L")
    try:
        for n in range(1400):
            if TR and frames and 0 < frames[-1]["rng"] < TR and frames[-1]["mode"] != LANE:
                mods = B.tracemods(machine, b, spine, B.R3BYID.get(b["slots"]["W2"][1], B.R3LST[machine]))
                m.breakpoints([])
                B.trace_frame(m, mods, (spine, B.lstoff(LST, "rr_mailbox")), out + "/trace.json")
                break
            if UNLOCKAT and phase == "approach" and frames and 0 < frames[-1]["rng"] < UNLOCKAT:
                m.write(sa + lk, bytes([4]))        # let go inside this range: the mesh again
            if NOLOCK and phase == "approach":
                m.write(sa + lk, bytes([4]))        # FLK_INH: the lock never takes
            m.run()
            if not m.wait_stop(120, poll=0.001):
                raise SystemExit("no stop")
            st = m.status()
            cy = int(st["cycles"])
            wd, ht, data = m.fbuf(0)
            open("%s/f%04d.raw" % (out, n), "wb").write(data); dims = (wd, ht)
            raw = bytes(m.read(sa, 400))
            Lz = struct.unpack_from("<h", raw, lo + 7)[0]
            rng = struct.unpack_from("<H", raw, lo + 11)[0]
            mode = p.block()["mode"]
            frames.append(dict(n=n, cy=cy, mode=mode, lz=Lz, rng=rng, lock=m.read(sa + lk, 1)[0], tick=struct.unpack_from("<H", raw, 0)[0]))
            if os.environ.get("PROBE") and frames[-1]["lock"] & 2 and rng < 1500:
                fxo = re.search(r"890E([0-9A-F]{2})([0-9A-F]{2})\s+mov \[SC_fx\], cx", open("build/rrflt.lst").read())
                fxa = int(fxo.group(2) + fxo.group(1), 16)
                sc = b["segs"]["SCENE"] << 4
                ln = bytes(m.read(sc + K["RRSC_LINE"], 80))
                print("PROBE rng", rng, "L", struct.unpack_from("<hxhxh", raw, lo + 1), "fx..", struct.unpack("<8H", bytes(m.read(sa + fxa - 4, 16))),
                      "lines", [struct.unpack_from("<4hBB", ln, 10 * i) for i in range(8)], flush=True)
                break
            if phase == "approach" and mode == LANE:
                phase = "lane"; m.key("KeyW", down=False, up=True)
            elif phase == "lane" and mode == SYSM:
                phase = "arrived"
            elif phase == "arrived":
                after += 1
                if after > 45:
                    break
    finally:
        json.dump(dict(frames=frames, dims=dims), open(out + "/frames.json", "w"))
        m.breakpoints([])
    print("frames", len(frames), phase, flush=True)
