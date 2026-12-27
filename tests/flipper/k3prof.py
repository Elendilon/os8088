"""scratch: clocks of an image's parts in a replayed game"""
import os,sys,struct
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[2]/"tools"),str(Path(__file__).resolve().parent)]
import ffo2, ffo3, ffsurf
M=ffo2.M
card="vga"; n0=int(sys.argv[1]) if len(sys.argv)>1 else 700
o=ffo2.otrace(); S=ffo2.sim_(card,1); P=o.ochecks.Auto(S,1,.15,True); keys=[]
while len(keys)<n0:
    keys.append([P.keys() for _ in range(4)][-1])
    for _ in range(4): S.step(keys[-1])
    if S.state==4: break
ffo2.MACHINE["vga"]="os8088_xt_vga_sb_oti037c"
ffo2.build()
with ffo2.boot(card) as ui:
    g=ffo2.Game(ui,card); g.start(); m=g.m
    g.setting("Digit1",ffo2.T.A["FFS_RATE2"],False)
    ffo2.begin(g,1); m.bp_exec()
    m.write(g.eat("ffow_z0"),bytes(g.e["ffow_z1"]-g.e["ffow_z0"])); m.write(g.eat("ffow_m"),b"\xff"); m.write(g.eat("ffow_then"),b"\xff")
    m.write(g.eat("ffoc_z0"),bytes(g.e["ffoc_z1"]-g.e["ffoc_z0"])); m.write(g.eat("ffe_in"),b"\0")
    names=["..@ffo_t_props0","..@ffo_t_cast0","..@ffo_t_cast1","..@ffo_t_ov2","..@ffo_t_lo0","..@ffo_t_lo1","..@ffo_t_props1","..@ffo_t_wk0","..@ffo_t_wk1","..@ffo_t_wk2","..@ffo_t_ro0","..@ffo_t_ro1","..@ffe_t_step","..@ffe_t_comp","..@ffe_t_mid","..@ffe_t_dlate1","..@ffe_r_ahead1","..@ffe_t_flip"]
    v=["..@ffv_t_cst0","..@ffv_t_cst1","..@ffv_t_care0","..@ffv_t_care1","..@ffv_t_lcell0","..@ffv_t_lkeep0","..@ffv_t_ldraw0","..@ffv_t_lowes0"]
    marks={g.eat(n):n[9:] for n in names}
    for n in v: marks[g.vat(n)]="V"+n[9:]
    rows=[]
    chunk=keys[:255]
    for i in range(0,len(keys),192):
        c=keys[i:i+192]
        m.pause(); m.write(g.eat("ffe_tin"),bytes(c)); m.write(g.eat("ffe_tn"),struct.pack("<H",len(c))); m.write(g.eat("ffe_ti"),b"\0\0"); m.write(g.eat("ffe_tgo"),b"\3")
        a=g.state()
        with M.bp_trace(m,*marks,log=True,cap=400000) as tr:
            m.run()
            while m.read(g.eat("ffe_tgo"),1)[0]!=4: m.advance(frames=2)
        rows+= [(marks[h["addr"]],h["cycles"]) for h in tr.hits if h["addr"] in marks]
        print(len(tr.hits),tr.hits[:3],sorted(marks.items())[:20],hex(g.ebase),hex(g.vbase)) if not rows else None
        if not i: print(tr.n,len(tr.hits),tr.hits[:2],[hex(v) for v in list(marks)[:18]],hex(g.ebase),hex(g.vbase))
        m.pause(); b=g.state(); print(i,"late",b["miss"]-a["miss"],"of",b["frames"]-a["frames"])
im=[];cur=None
for n,c in rows:
    if n=="step":
        cur={}; im.append(cur)
    if cur is not None: cur.setdefault(n,[]).append(c)
import statistics as st
def span(a,b):
    r=[]
    for q in im:
        if a in q and b in q and q[b][0]>=q[a][0]: r.append(q[b][0]-q[a][0])
    r.sort(); return "%-22s n %4d mean %6d p50 %6d p95 %6d max %6d"%(a+"-"+b,len(r),sum(r)/max(1,len(r)),r[len(r)//2] if r else 0,r[len(r)*95//100] if r else 0,r[-1] if r else 0)
for a,b in (("step","props0"),("props0","cast0"),("cast0","cast1"),("ov2","lo0"),("cast1","wk0"),("wk0","wk1"),("wk1","wk2"),("wk2","props1"),("ro0","ro1"),("ro1","props1"),("props0","ov2"),("lo0","lo1"),("lo0","Vlcell0"),("Vlcell0","Vlkeep0"),("Vlkeep0","Vldraw0"),("Vldraw0","Vlowes0"),("Vlowes0","lo1"),("props0","props1"),("props1","comp"),("comp","mid"),("mid","dlate1"),("dlate1","ahead1"),("step","mid"),("step","flip"),("lo1","mid")): print(span(a,b))
fl=[q["flip"][0] for q in im if "flip" in q]; d=[b-a for a,b in zip(fl,fl[1:])]; print("frames",len(d),"over 140k:",sum(x>140000 for x in d))
r=sorted(b["step"][0]-a["flip"][0] for a,b in zip(im,im[1:]) if "flip" in a and "step" in b); print("flip-step mean",sum(r)/len(r),"p95",r[len(r)*95//100])
for w in (0,1):
    r=sorted(q["mid"][0]-q["step"][0] for q in im if "mid" in q and ("lo0" in q)==bool(w)); print("step-mid","with a loose" if w else "without",len(r),sum(r)/max(1,len(r)),r[len(r)*95//100] if r else 0)
print("cst pieces",sum(len(q.get("Vcst0",[])) for q in im), "care",sum(len(q.get("Vcare0",[])) for q in im))
last=None
for k,q in enumerate(im):
    if "flip" not in q: continue
    f=q["flip"][0]
    if last and f-last>140000:
        t0=last; ev=sorted((c,n) for n,cs in q.items() for c in cs)
        print(k,"%dk:"%((f-last)//1000)," ".join("%s@%d"%(n,(c-t0)//1000) for c,n in ev if n not in("props1",)))
    last=f
