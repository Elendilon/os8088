import sys; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ldrun import one
from PIL import Image
import ldr
ldr_bios=sys.argv[2] if len(sys.argv)>2 else 'x'
ims=[]
for t,b in ((__import__("ldrun").BASE,"good"),(".","good"),(__import__("ldrun").BASE,"eot8b"),(".","eot8b")):
    m,r=one(t,sys.argv[1],"",bios=b,adapter="cga")
    k,fb=m.fb(); print(t[-4:],b,r["ok"],r["imgdiff"],r["live"],r["kind"],r["fbset"],r["n13"],r["log10"])
    im=Image.new("1",(640,200))
    m.u.mem_read(0xB8000,16384)
    raw=bytes(m.u.mem_read(0xB8000,16384))
    for y in range(200):
        row=raw[(y&1)*0x2000+(y>>1)*80:][:80]
        im.paste(Image.frombytes("1",(640,1),row),(0,y))
    ims.append(im)
W=Image.new("1",(1280,400))
for i,im in enumerate(ims): W.paste(im,((i%2)*640,(i//2)*200))
W.save("/tmp/fb.png")
