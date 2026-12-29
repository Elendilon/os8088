import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, os, prev, numpy as np
prev.D=json.load(open(prev.P+os.environ.get('OUT','supercell.json'))); import zlib, base64
prev.IDX=np.frombuffer(zlib.decompress(base64.b64decode(prev.D['idx'])),np.uint8).reshape(640,320)
R=(slice(300,412),slice(70,230))
R=(slice(240,335),slice(70,230))
true=np.stack([np.load(prev.P+'st/dusk_off_%02d.npy'%f)[R].astype(float).mean(-1)*255 for f in range(16)])
pal=np.stack([prev.pic('dusk',(f*3+.5)*.066)[R].astype(float).mean(-1) for f in range(16)])
def shift(a,b):
    c={}
    for d in range(-24,25):
        x,y=a[:,30:130],b[:,30+d:130+d]; c[d]=np.corrcoef(x.ravel(),y.ravel())[0,1]
    d=max(c,key=c.get); return d,round(c[d],2)
for n,v in (('render',true),('256 colours',pal)):
    from scipy.ndimage import gaussian_filter
    v=gaussian_filter(v,(0,1.6,1.6)); q=v-v.mean(0); print(n,'swing',round(q.std(),1),'of 255; by steps 1..4:',[shift(q[0],q[k]) for k in (1,2,3,4)])
