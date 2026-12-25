#!/usr/bin/env python3
"""OVER AND UNDER: can a kicked ball catch a wave? One dimension, the model's gravity and top speed
(../sim/ffsim.py), a splash that takes speed, a wave every 3 s and every third a big one.
Prints the figures of docs/plans/FLOPPY-FLIPPER-SURF.md 13.4. Not the game's physics: no walls, no fins."""
import random, math
G=306.0; A=1.2                       # units/s2 (sim/ffsim.py), units a line
SURF,FIN5,DEN=310,292,545            # lines
def run(v0,start,keep,phase,period,big_every,small,big,dur=1.1,sink=160,dt=1/140):
    """ball from line `start`, speed v0 up; returns (line reached, wave caught 0/1/2, seconds before it is back under)"""
    y=start*A; v=-v0; t=0; best=y; crossed=start<=SURF; caught=0; w=None
    while t<12:
        t+=dt
        if caught:
            f=min(1,(t-w[0])/dur); ln=SURF-(w[1])*(1-(1-f)**2)      # the front: quick, then slowing
            y=min(y,ln*A); best=min(best,y)
            if f>=1: return best/A,caught,t
            continue
        v+=G*dt; y+=v*dt
        if not crossed and y<=SURF*A: crossed=True; v*=keep
        best=min(best,y)
        if crossed and v>0 and y>SURF*A: return best/A,0,t
        if not crossed and v>0: return best/A,0,t
        n=math.floor((t+phase)/period); s=(t+phase)-n*period      # seconds since wave n set out
        reach=big if n%big_every==big_every-1 else small
        if crossed and s<dur:
            ln=SURF-reach*(1-(1-s/dur)**2)
            if ln*A<=y<=(ln+26)*A: caught=2 if reach==big else 1; w=(t-s,reach)
    return best/A,0,t
random.seed(1)
for keep in (1,.6,.45):
    r=[run(v,DEN,keep,0,1e9,3,0,0)[0] for v in (420,500,600,700,860)]
    print("splash keeps %.2f: a den shot at 420/500/600/700/860 reaches line"%keep,[round(x) for x in r])
P,B=3.0,3
for name,start,vs in(("den fin",DEN,(450,860)),("surface fin",FIN5,(150,420))):
    N=20000; c=[0,0,0]; dw=0
    for _ in range(N):
        b=run(random.uniform(*vs),start,.45,random.uniform(0,P*B),P,B,70,215); c[b[1]]+=1
    # how wide is the window for the big one: sweep the moment of the flip at a middling speed
    v=sum(vs)/2; k=sum(run(v,start,.45,i/100,P,B,70,215)[1]==2 for i in range(900))
    print(name,"flipped at random: none %d%%, a small one %d%%, the big one %d%%; the flip that catches the big one is a window of %d ms in every 9 s"%(*[100*x//N for x in c],k*10))
print("sinking 235 lines at 160 units/s: %.1f s; at 120: %.1f"%(235*A/160,235*A/120))
