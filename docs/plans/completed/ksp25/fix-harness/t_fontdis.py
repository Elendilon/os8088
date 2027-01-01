"""font_char on a 1bpp CGA plane: live/disabled x black/white ink x skew x clip row bias.
Expected picture from the glyph itself; also every live and every black case equals the base kernel's bytes."""
import sys, random; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kh import K
def prep(k):
    k.sb('vid_mono',1)
    for n,v in (('vid_planes',1),('vid_ndisp',1)):
        if k.has(n): k.sb(n,v)
    for n,v in (('vid_rseg',0xB800),('vid_stride',80),('vid_bmask',1),('vid_rowadd',0x2000),('vid_wrapbit',0x4000),('vid_wrapfix',(0x10000-0x4000+80)&0xFFFF),('vid_rowmax',0),('vid_cwm8',632),('vid_chm8',192)):
        k.sw(n,v)
    k.sb('vid_bshift',1); k.sb('font_span',94)
    k.sw('font_seg',0x9000); k.sw('font_base',0); k.sb('wm_clip_n',0) if k.has('wm_clip_n') else None
def run(k,ch,x,y,col,dis,disink,ground,g):
    prep(k); k.uc.mem_write(0x90000,g); k.uc.mem_write(0xB8000,bytes([ground])*0x4000)
    k.sb('gfx_color',col); k.sb('gfx_dis',dis); k.sb('gfx_disink',disink)
    r=k.call('font_char',ax=0x5500|(32+ch),cx=x,dx=y)
    assert r['ok'] and r['spd'] in(0,2),(r,)
    assert (r['ax'],r['bx'],r['cx'],r['dx'],r['si'],r['di'],r['bp'],r['ds'])==(0x5500|(32+ch),0xA5A5,x,y,0xA5A5,0xA5A5,0xA5A5,k.kseg),r
    return k.rb(0xB8000,0x4000),r['n']
def model(ch,x,y,white,dis,ground,g):
    m=bytearray([ground])*0x4000
    for r in range(8):
        for c in range(8):
            if g[ch*8+r]>>(7-c)&1:
                px=x+c; 
                if dis and ((px+r)&1): continue
                o=((y+r)&1)*0x2000+((y+r)>>1)*80+(px>>3); b=0x80>>(px&7)
                m[o]=m[o]|b if white else m[o]&~b
    return bytes(m)
random.seed(1); bad=0
for t in ('big','mega'):
    n=K('/tmp/h/%s-%s'%(sys.argv[1],t)); b=K('/tmp/h/base-'+t); wr=0; cy={}
    for i in range(1500):
        g=bytes(random.choice((0,random.randrange(256))) for _ in range(95*8))
        ch=random.randrange(95); x=random.randrange(633); y=random.randrange(193)
        dis=i&1; white=i>>1&1; gr=random.choice((0,0xFF,0x3C))
        col=(7 if white else 8) if dis else (15 if white else 0)
        a,ni=run(n,ch,x,y,col,dis,15 if white else 0,gr,g)
        if a!=model(ch,x,y,white,dis,gr,g): wr+=1
        o,no=run(b,ch,x,y,col,dis,15 if white else 0,gr,g)
        if not(dis and white) and o!=a: bad+=1; print("differs from base",i)
        cy.setdefault((dis,white),[]).append(ni-no)
    print(t,'cases 1500, wrong picture:',wr,' insns new-base by (dis,white):',{k:(min(v),max(v)) for k,v in cy.items()}); bad+=wr
print('FAIL' if bad else 'ok')
