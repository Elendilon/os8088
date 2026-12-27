import sys,struct
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[2]/"tools"),str(Path(__file__).resolve().parent)]
import ffo2, ffe1
with ffo2.boot("vga") as ui:
    g=ffo2.Game(ui,"vga"); print(g.start()); m=g.m
    for i in range(12):
        m.run(); m.advance(frames=20); m.pause(); r=m.regs(); 
        l=(r["cs"]<<4)+r["ip"]
        print(g.state()["frames"], "%04x:%04x"%(r["cs"],r["ip"]), hex(g.ebase), hex(l-g.ebase), hex(l-g.vat("ffv_fj")+g.v["ffv_fj"]) if hasattr(g,"v") else "", g.word(g.eat("ffs_t")))
    g.shot("k3d.png")
