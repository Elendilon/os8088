import os
import base64, json, sys, zlib, numpy as np
from PIL import Image
P=os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
D=json.load(open(P+'supercell.json')); B=lambda s:np.frombuffer(base64.b64decode(s),np.uint8).reshape(-1,3).astype(float)
IDX=np.frombuffer(zlib.decompress(base64.b64decode(D['idx'])),np.uint8).reshape(640,320)
def pal(zone,mood,t,rain,light):
    p=B(D['pal']).copy(); s=next(q for q in D['scenes'] if q['id']==mood); p[:64]=B(s['art'])
    if zone=='low': p[48:64]=B(s['art_low'])
    k=None; g=0
    if light:
        q=D['flash']['seq'][int(t*1000/D['flash']['ms'])%len(D['flash']['seq'])]
        if q: k,g=q
    F=D['flash']['state'][mood].get(k) if k else None
    if F:
        p[:64]=p[:64]*(1-g)+B(F['art'])*g
        if zone=='low': p[48:64]=B(s['art_low'])*(1-g)+B(F['art_low'])*g
    for r in D['runs']:
        if r['zone'] and r['zone']!=zone: continue
        n=r['name']; q=s['runs'][n]; wet=rain and n in D['rain'][mood]
        if wet: q=D['rain'][mood][n]
        if light and n in D['bolts'][mood]: q=D['bolts'][mood][n]
        i=int(t*1000/q['ms'])%len(q['frames']); c=B(q['frames'][i])
        if F:
            z=(F['wet'] if wet else F['runs']).get(n)
            if z: c=c*(1-g)+B(z[i%len(z)])*g
        p[r['start']:r['start']+r['n']]=c
    return p
def pic(mood,t=0.0,rain=False,light=False,flips=True):
    x=IDX.copy()
    if flips:
        for f in D['flippers']:
            q=f['poses'][0]; v=np.frombuffer(base64.b64decode(q['px']),np.uint8).reshape(q['h'],q['w']); w=x[q['y']:q['y']+q['h'],q['x']:q['x']+q['w']]; w[v>0]=v[v>0]
    for l in D['leds']:
        d=np.frombuffer(zlib.decompress(base64.b64decode(l['frames'][0])),np.uint8).reshape(24,64); x[l['y']:l['y']+48,l['x']:l['x']+128]=80+np.repeat(np.repeat(d,2,0),2,1)
    a,b=pal('top',mood,t,rain,light),pal('low',mood,t,rain,light)
    return np.concatenate([a[x[:312]],b[x[312:]]]).round().astype(np.uint8)
if __name__=='__main__':
    o=[pic('dusk',.3),pic('night',.36,True,True),pic('day',.3)]
    im=Image.fromarray(np.concatenate(o,1)); im.resize((960*2,1536),Image.NEAREST).save(P+'q.png')
    c=[pic('dusk',.3)[180:380],pic('night',3.72,True,True)[180:380]]
    Image.fromarray(np.concatenate(c,1)).resize((1920,720),Image.NEAREST).save(P+'qz.png')
