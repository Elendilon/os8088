import os
import base64, json, sys, zlib, numpy as np
from PIL import Image
P=os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
D=json.load(open(P+'supercell.json')); B=lambda s:np.frombuffer(base64.b64decode(s),np.uint8).reshape(-1,3).astype(float)
IDX=np.frombuffer(zlib.decompress(base64.b64decode(D['idx'])),np.uint8).reshape(640,320)
def pal(zone,mood,t,rain,light):
    s=D['states'][mood][int(rain)]; p=B(D['pal']).copy(); k,g=0,0
    if light:
        q=D['seq'][int(t*1000/D['seqms'])%len(D['seq'])]
        if q: k,g=' AB'.index(q[0]),q[1]
    m=lambda v:B(v[0])*(1-g)+B(v[k])*g
    p[:64]=m(s['art'])
    if zone=='low': p[48:64]=m(s['low'])
    for r in D['runs']:
        if r['zone'] and r['zone']!=zone: continue
        n=r['name']
        if light and n in s['bolts']: c=B(s['bolts'][n][int(t*1000/D['seqms'])%120])
        else: f=s['runs'][n]; i=int(t*1000/r['ms'])%len(f[0]); c=m([f[0][i],f[1][i],f[2][i]])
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
