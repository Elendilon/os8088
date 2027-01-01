#!/usr/bin/env python3
"""diff.py <base-tag> <tip-tag> [ncases] [only-test-regex] [seed0]
Drive both kernels' routines from the same random worlds and compare."""
import sys, re, struct, random, collections
sys.path.insert(0,'/home/user/ksp25/scratch/mega-f/h')
from emu import *
from world import *

def stubs(m,w,c):
    """native stubs for what is not this range's: the claim doors, mx_alloc, mx_free, mega_ivt_sync.
    Each entry becomes a 3-byte near jmp to a body in the segment's free top"""
    k=m.k
    free={'.cold':0xF000,'.mega':0xF000}
    def put(section,name,code):
        base={'.mega':MB,'.cold':CB}[section]
        at=free[section]; free[section]+=len(code)+1
        m.uc.mem_write(base+at,code)
        ent=k.a(name); rel=(at-(ent+3))&0xFFFF
        m.uc.mem_write(base+ent,bytes([0xE9,rel&0xFF,rel>>8]))
    def ret16(dx,cf,far=True):
        return bytes([0xBA,dx&0xFF,dx>>8, 0xF9 if cf else 0xF8, 0xCB if far else 0xC3])
    put('.cold','mega_claimf',ret16(c.get('claim_dx',0),c.get('claim_cf',1)))
    put('.cold','mmf_mem_claim_hi',ret16(c.get('chi_dx',0),c.get('chi_cf',1)))
    put('.cold','mmf_mem_claim_lo',ret16(c.get('clo_dx',0),c.get('clo_cf',1)))
    # mmf_mem_free: record DX, BX and count
    put('.cold','mmf_mem_free',bytes([0x36,0x89,0x16,SCR&0xFF,SCR>>8, 0x36,0x89,0x1E,(SCR+2)&0xFF,SCR>>8, 0x36,0xFE,0x06,(SCR+4)&0xFF,SCR>>8, 0xF8,0xCB]))
    al=c.get('drv_al',0)
    put('.cold','drv_row_ixf',bytes([0xB0,al,0xF9 if c.get('drv_cf',1) else 0xF8,0xCB]))
    ma=c.get('mxa',0x180000)
    put('.mega','mx_alloc',bytes([0xB8,ma&0xFF,(ma>>8)&0xFF,0xBA,(ma>>16)&0xFF,0,0xF9 if c.get('mxa_cf',1) else 0xF8,0xC3]))
    put('.mega','mx_free',bytes([0x36,0xA3,(SCR+6)&0xFF,SCR>>8, 0x36,0x89,0x16,(SCR+8)&0xFF,SCR>>8, 0x36,0x88,0x1E,(SCR+10)&0xFF,SCR>>8, 0x36,0xFE,0x06,(SCR+11)&0xFF,SCR>>8,0xC3]))
    put('.mega','mega_ivt_sync',bytes([0x36,0xFE,0x06,(SCR+12)&0xFF,SCR>>8,0xC3]))
    m.uc.mem_write(MB+k.a('mega_fault'),b'\xf4')

def loadable(w):
    out=[SEL_KDATA]
    for e,(b,l,a,b6) in w.ldt.items():
        if a in (0x92,0x93,0xF2,0xF3,0x9E): out.append(e|4)
    return out
def anysel(w,r):
    x=r.random()
    s=w.sels()
    if x<0.75 and s: return r.choice(s)
    if x<0.80: return 0
    if x<0.85: return r.choice([SEL_KDATA,0x20,0x60,LOW_SEG])
    if x<0.92 and s: return r.choice(s)^r.choice([1,2,3,4,8])
    return r.getrandbits(16)
def regsel(w,r):
    if w.inst and r.random()<0.8: return r.choice(list(w.inst.values()))
    return r.choice(loadable(w))
def small(r): return r.choice([0,1,2,3,16,64,0xFF,0x100,0x800,0xFFF,0x1000,0x1001,0x7FFF,0x8000,0xFFFE,0xFFFF,r.getrandbits(16),r.getrandbits(8),r.getrandbits(12)])
def owner(w,r):
    s=r.choice(list(w.inst) or [0])
    return r.choice([s,0x80|s,0xA0|s,0xC0|r.randrange(4),0xFD,0xFE,0xFF,r.choice([b['own'] for b in w.pool] or [0])])
def junkregs(r): return dict(ax=r.getrandbits(16),bx=r.getrandbits(16),cx=r.getrandbits(16),dx=r.getrandbits(16),si=r.getrandbits(16),di=r.getrandbits(16),bp=r.getrandbits(16))

TESTS={}
def T(name,far=False,section='.mega',entry=None):
    def d(f): TESTS[name]=(f,far,section,entry or name); return f
    return d

def newpair(w,base,limit): return w.pair(base,limit)
def claimprep(w,r,c,key,conv=True,align=True):
    """a fresh claim the stubbed door will answer with"""
    if conv:
        para=r.choice([64,128,1024,0x1000])
        seg=0x9F00-para-r.choice([0,32]) if align or r.random()<0.5 else 0x9F00-para-1
        cl=dict(seg=seg,para=para,own=r.choice([0,1,0xFF03]),sel=0,rloc=0)
        if len(w.conv)<31:
            w.conv.append(cl); cl['sel']=w.pair(seg*16,min(para*16,0x10000)-1)
            c[key+'_dx']=cl['sel']
        else: c[key+'_dx']=0
    c[key+'_cf']=1 if r.random()<0.2 else 0

@T('mega_rgnblk')
def _(w,r,c): return dict(ax=anysel(w,r),bx=owner(w,r)|(r.getrandbits(8)<<8))
@T('mega_pkghif',far=True)
def _(w,r,c):
    c['claim_dx']=w.pair(0x180000,0xFFFF); c['claim_cf']=1 if r.random()<0.15 else 0
    src=r.choice([x['sel'] for x in w.conv] or [SEL_KDATA])
    if r.random()<0.4: return dict(ax=src,cx=r.choice([0x1000,0x1001,0x1400,0x17FF,0x1800,0x2000,0x10FF]),si=r.choice([1,0x8000,0xFFFF,0xFE00,r.getrandbits(16)|1]),dx=r.randrange(0,12))
    return dict(ax=src,cx=r.choice([1,2,3,0x1FF,0x200,0x7FFF,0x8000,0x8001,0xFDFF,0xFE00,0xFFFD,0xFFFE,0xFFFF,r.getrandbits(16)|1,r.getrandbits(12)|1]),si=0,dx=r.randrange(0,12))
@T('mega_imghif',far=True)
def _(w,r,c):
    c['claim_dx']=w.pair(0x180000,0xFFFF); c['claim_cf']=1 if r.random()<0.15 else 0
    src=r.choice([x['sel'] for x in w.conv] or [SEL_KDATA])
    return dict(ax=src,cx=r.choice([1,2,3,0x1FF,0x200,0x7FFF,0x8000,0x8001,0xFDFF,0xFE00,0xFFFD,0xFFFE,0xFFFF,r.getrandbits(16)|1]),si=r.getrandbits(16),bx=0xFD|(r.getrandbits(8)<<8))
@T('mega_pkghifree',far=True)
def _(w,r,c):
    if w.inst and r.random()<0.8:
        s=r.choice(list(w.inst)); return dict(ax=w.inst[s],dx=s|(r.getrandbits(8)<<8))
    return dict(ax=anysel(w,r),dx=r.randrange(0,12))
@T('mega_drvhifree',far=True)
def _(w,r,c): return dict(ax=r.choice([s for s,p in w.drv] or [anysel(w,r)]))
@T('mega_subsegf',far=True)
def _(w,r,c): return dict(es=regsel(w,r),ax=r.choice([0,1,2,0x10,0x3F,0x40,0x41,0xFFF,0x1000,0x1001,r.getrandbits(12),r.getrandbits(16)]),bx=r.randrange(0,4)|(r.getrandbits(8)<<8),cx=small(r))
def segf_case(verb):
    def f(w,r,c):
        c['drv_al']=r.randrange(0,4); c['drv_cf']=1 if r.random()<0.5 else 0
        claimprep(w,r,c,'chi')
        es=regsel(w,r)
        d=dict(es=es,bx=verb|(r.getrandbits(8)<<8))
        d['dx']=anysel(w,r); d['ax']=small(r); d['cx']=small(r); d['si']=anysel(w,r) if r.random()<0.7 else 0; d['di']=r.getrandbits(16)
        wins=[s for s,o,b in w.wt]
        if verb in (2,10):     # WIN/WINL: AX or SI a window to re-aim, DX a paragraph / DX:AX linear
            d['ax']=r.choice(wins+[0,0,anysel(w,r)]) if verb==2 else r.getrandbits(16)&~15
            d['dx']=r.choice([0xA000,0xB800,0x6000,0x7000,c2seg(w,r),r.getrandbits(16)]) if verb==2 else r.choice([0x10,0x11,0x06,0x0A,0x12,r.randrange(0,0x20)])
            d['si']=r.choice(wins+[0,0,anysel(w,r)])
        if verb==8: d['cx']=r.choice(wins+[0,0,anysel(w,r)])
        if verb in (4,7,13): d['dx']=r.choice(wins+[anysel(w,r)])
        if verb==7: d['cx']=r.choice([0,0,0,1,2,r.getrandbits(4)]); d['ax']=small(r)
        if verb==9: d['cx']=r.choice([0,1,1,2,3,4,8,r.getrandbits(5)])
        if verb==12: d['dx']=r.choice([0,0,anysel(w,r)]+[e|4 for e,(b,l,a,b6) in w.ldt.items() if b6==0x10]); d['si']=r.choice([0,anysel(w,r),anysel(w,r)])
        if verb==13: d['cx']=r.choice([0,1,2,3,3,4]); d['si']=r.getrandbits(16)
        if verb==14: d['dx']=es if r.random()<0.85 else anysel(w,r); d['ax']=r.choice([0,0x1234])
        if verb==11: d['dx']=r.choice([0,0,c2seg(w,r),r.getrandbits(16)])
        if verb in(0,1): d['dx']=anysel(w,r)
        return d
    return f
def c2seg(w,r):
    return r.choice([x['seg'] for x in w.conv] or [0x6000])
for v in range(17):
    T('segf_%02d'%v,far=True,entry='mega_segf')(segf_case(v))
@T('mega_mvblk')
def _(w,r,c):
    c['xs']=r.choice([0x100000+b['off']*1024 for b in w.pool]+[x['seg']*16 for x in w.conv] or [0x100000])
    c['xd']=r.choice([0x1C0000,0x90000,0x1E0000,0x80000])
    return dict(ax=r.choice([1,2,8,16,63,64]))
@T('mega_mselset')
def _(w,r,c): return dict(dx=r.choice([x['sel'] for x in w.conv]+[anysel(w,r)]),ax=anysel(w,r),es=regsel(w,r))
@T('mega_mselof')
def _(w,r,c): return dict(dx=r.choice([x['sel'] for x in w.conv]+[anysel(w,r)]),es=regsel(w,r))
@T('mega_drvlow')
def _(w,r,c):
    claimprep(w,r,c,'clo',align=r.random()<0.8)
    return dict(dx=r.choice([s for s,p in w.drv]+[anysel(w,r)] ))
@T('mega_drvup')
def _(w,r,c):
    c['mxa']=r.choice([0x1C0000,0x1D0400]); c['mxa_cf']=1 if r.random()<0.3 else 0
    return junkregs(r)
@T('mega_segown')
def _(w,r,c):
    c['drv_al']=r.randrange(0,12); c['drv_cf']=1 if r.random()<0.5 else 0
    return dict(es=regsel(w,r),bx=r.getrandbits(16),ax=r.getrandbits(16))
def basereg(w,r):
    if r.random()<0.85:
        b,room=w.anyplace(); 
        if r.random()<0.3: b+=r.choice([1,15,16,room-1 if room>0 else 0,room,room+1])
        return b&0xFFFFFF
    return r.getrandbits(24)
@T('mega_wfind')
def _(w,r,c):
    if w.wt and r.random()<0.7:
        s,o,b=r.choice(w.wt); ba,l,a,b6=w.ldt[s&0xFFF8]
        return dict(ax=ba&0xFFFF,dx=ba>>16,cx=l,bx=o|(r.getrandbits(8)<<8))
    b=basereg(w,r); return dict(ax=b&0xFFFF,dx=b>>16,cx=small(r),bx=owner(w,r))
@T('mega_wset')
def _(w,r,c):
    b=basereg(w,r); wins=[s for s,o,bd in w.wt]
    d=dict(ax=b&0xFFFF,dx=b>>16,cx=small(r),bx=owner(w,r)|(r.getrandbits(8)<<8),si=r.choice(wins+[0,0,anysel(w,r)]),di=r.choice(wins+[0,0]))
    if w.wt and r.random()<0.6:
        s,o,bd=r.choice(w.wt); d['si']=s; d['bx']=o|(r.getrandbits(8)<<8)
    return d
@T('mega_wnew')
def _(w,r,c):
    b=basereg(w,r); return dict(ax=b&0xFFFF,dx=b>>16,cx=small(r),bx=owner(w,r)|(r.choice([0,1])<<8))
@T('mega_wslot')
def _(w,r,c): return dict(dx=r.choice([s for s,o,b in w.wt]+[anysel(w,r)]))
def mxt(c): c['es_mxt']=1
@T('mega_blkof')
def _(w,r,c):
    b=basereg(w,r); mxt(c); return dict(ax=b&0xFFFF,dx=b>>16,bx=r.getrandbits(16),si=r.getrandbits(16),di=r.getrandbits(16),cx=r.getrandbits(16))
@T('mega_bclip')
def _(w,r,c):
    b=basereg(w,r); return dict(ax=b&0xFFFF,dx=b>>16,cx=small(r),bx=r.getrandbits(16),si=r.getrandbits(16),di=r.getrandbits(16))
@T('mega_padd')
def _(w,r,c): return junkregs(r)
@T('mega_bfmap')
def _(w,r,c):
    b=basereg(w,r); o=r.choice([0,16,0x1000,0xFFF0,0x10000,0x20000,r.getrandbits(18)])
    p=(b+o)&0xFFFFFF
    return dict(si=b&0xFFFF,di=b>>16,ax=p&0xFFFF,dx=p>>16,cx=small(r),bx=r.getrandbits(16),bp=r.getrandbits(16))
@T('mega_wbind')
def _(w,r,c):
    b=basereg(w,r); return dict(ax=b&0xFFFF,dx=b>>16,cx=small(r),bx=r.getrandbits(16),si=r.getrandbits(16),di=r.getrandbits(16))
@T('mega_bown')
def _(w,r,c):
    b=basereg(w,r); return dict(ax=b&0xFFFF,dx=b>>16,bx=owner(w,r)|(r.getrandbits(8)<<8),cx=r.getrandbits(16),si=r.getrandbits(16),di=r.getrandbits(16))
@T('mx_inblk')
def _(w,r,c):
    mxt(c); return dict(ax=r.choice([b['off']+r.randrange(0,b['kb']+1) for b in w.pool]+[r.getrandbits(10),r.getrandbits(16)]),si=r.getrandbits(16),cx=r.getrandbits(16))
@T('mega_ishif',far=True)
def _(w,r,c): return dict(ax=anysel(w,r),dx=r.getrandbits(16))
@T('mega_mpix')
def _(w,r,c): return dict(si=m_rec(w,r),ax=r.getrandbits(16),dx=r.getrandbits(16),bx=r.getrandbits(16))
def m_rec(w,r):
    k=w.k
    return k.a('mem_tab')+10*r.randrange(0,32)
@T('mega_mpbase')
def _(w,r,c): return dict(si=m_rec(w,r))
@T('mega_mpnewf',far=True)
def _(w,r,c): c['drop_sel']=r.random()<0.5; return dict(si=m_rec(w,r),**{a:b for a,b in junkregs(r).items() if a!='si'})
@T('mega_mpsyncf',far=True)
def _(w,r,c): c['resize']=1; return dict(si=m_rec(w,r),**{a:b for a,b in junkregs(r).items() if a!='si'})
@T('mega_mpgap')
def _(w,r,c): c['resize']=1; return dict(si=m_rec(w,r),**{a:b for a,b in junkregs(r).items() if a!='si'})
@T('mega_mpfreef',far=True)
def _(w,r,c): return dict(si=m_rec(w,r),es=regsel(w,r),**{a:b for a,b in junkregs(r).items() if a!='si'})
@T('mega_mpmovef',far=True)
def _(w,r,c):
    d=dict(si=m_rec(w,r),**{a:b for a,b in junkregs(r).items() if a!='si'})
    d['ax']=r.choice([0x6000,0x7000,0x9000,r.getrandbits(16)])
    c['movefrom']=1
    return d
@T('mega_rseg')
def _(w,r,c): return dict(ax=r.choice([0,8,0x10,0x38,0x40,0x48,0x60,0x68,0xF58,0xF60,0xA000,0xB800,0xF000,0xC800,0xDE0,c2seg(w,r),c2seg(w,r),r.getrandbits(16)]),dx=r.getrandbits(16))
@T('mega_useg')
def _(w,r,c): return dict(ax=r.choice([0xA000,0xB800,0xF000,0xC800,0xC000,0xB000,0xD000,0xE000,0xE800,0xCC00,0xFFFF]),**{a:b for a,b in junkregs(r).items() if a!='ax'})
@T('mega_cdin')
def _(w,r,c):
    b=basereg(w,r); c['es_ldtd']=1
    return dict(di=r.choice(list(w.ldt)),ax=b&0xFFFF,dx=(b>>16)|(r.getrandbits(8)<<8),cx=r.choice([1,16,64,0x400,0x1000,0x4000,r.getrandbits(14)]),bx=r.getrandbits(16))
@T('mega_iswin')
def _(w,r,c): return dict(ax=r.choice(list(w.ldt)+[s&0xFFF8 for s,o,b in w.wt]+[s&0xFFF8 for g,s in w.ust]+[0x1040,0x1800]),si=r.getrandbits(16),di=r.getrandbits(16))
@T('mega_cdfree')
def _(w,r,c):
    x=r.choice(w.conv) if w.conv and r.random()<0.8 else dict(seg=r.getrandbits(16),para=r.getrandbits(12))
    return dict(ax=x['seg'],cx=x['para'],es=regsel(w,r),dx=r.getrandbits(16),di=r.getrandbits(16))
@T('mega_dklibf',far=True)
def _(w,r,c):
    c['dklib']=r.choice([0,0,0x1234])
    return dict(ax=r.choice([(e|4) for e,(b,l,a,b6) in w.ldt.items() if a in(0x9A,0x9B)] or [SEL_KDATA]),cx=small(r),dx=small(r),bx=r.getrandbits(16))
@T('mega_dklibfree',far=True,section='.text')
def _(w,r,c):
    c['dklib']=r.choice([0,anysel(w,r),anysel(w,r)]); return dict(ax=r.getrandbits(16),es=regsel(w,r))
@T('mega_imgnf',far=True)
def _(w,r,c): return dict(ax=r.choice([b['off'] for b in w.pool]+[r.getrandbits(10)]),cx=r.getrandbits(16),bx=r.getrandbits(16),dx=r.getrandbits(16),si=r.getrandbits(16))
@T('mega_vwalk')
def _(w,r,c): c['vwalk']=1; return dict(ax=0xFF00,bx=r.getrandbits(16),si=r.getrandbits(16),dx=r.getrandbits(16))

def prep(m,w,c,regs):
    k=m.k
    stubs(m,w,c)
    if 'xs' in c:
        m.uc.mem_write(KB+k.a('mega_xsrc'),struct.pack('<I',c['xs'])); m.uc.mem_write(KB+k.a('mega_xdst'),struct.pack('<I',c['xd']))
    if 'dklib' in c: m.w16(KB+k.a('mega_dklib'),c['dklib'])
    if c.get('es_mxt'): regs=dict(regs,es=k.SEL_MXT)
    if c.get('es_ldtd'): regs=dict(regs,es=k.SEL_LDTD)
    if c.get('vwalk'):
        # the step: [ss:ptr] = DI, ptr += 2  (ptr at SCR+0x10, buffer from SCR+0x20.. in lowbss is small: use 0x1600..)
        code=bytes([0x53, 0x36,0x8B,0x1E,(SCR+0x10)&0xFF,SCR>>8, 0x36,0x89,0x3F, 0x36,0x83,0x06,(SCR+0x10)&0xFF,SCR>>8,0x02, 0x5B,0xC3])
        m.uc.mem_write(MB+0xFF00,code); m.w16(LB+SCR+0x10,0x1700)
    return regs

def run(m,w,c,name,regs):
    f,far,section,entry=TESTS[name]
    regs=prep(m,w,c,regs)
    before=m.snap()
    try:
        o=m.call(entry,far,regs,section=section)
    except UcError as e:
        o=dict(fault=('setup',str(e)))
    after=m.snap()
    return o,Machine.diff(before,after)

def main():
    bt,tt=sys.argv[1],sys.argv[2]
    n=int(sys.argv[3]) if len(sys.argv)>3 else 200
    only=re.compile(sys.argv[4]) if len(sys.argv)>4 else None
    seed0=int(sys.argv[5]) if len(sys.argv)>5 else 1
    kb,kt=Kern(bt),Kern(tt)
    mb,mt=Machine(kb),Machine(kt)
    pb,pt=mb.fullsnap(),mt.fullsnap()
    names=[x for x in TESTS if not only or only.search(x)]
    faultlog=[]
    stats=collections.Counter(); mism=collections.defaultdict(list); faults=collections.Counter()
    for name in names:
        for i in range(n):
            seed=seed0*1000003+i
            outs=[]
            for m,p,k in ((mb,pb,kb),(mt,pt,kt)):
                m.restore(p)
                w=World(seed,k); r=random.Random(seed^0x5a5a)
                c={}
                regs=TESTS[name][0](w,r,c)
                w.apply(m)
                try:
                    outs.append(run(m,w,c,name,regs))
                except UcError as e:
                    outs.append((dict(fault=('setup',str(e))),{}))
            (ob,db),(ot,dt)=outs
            stats[name]+=1
            fb,ft=ob.get('fault'),ot.get('fault')
            if fb: faults[(name,'base',str(fb[:2]))]+=1
            if ft: faults[(name,'tip',str(ft[:2]))]+=1
            if fb or ft:            # a faulted CPU is not trusted again: fresh machines
                mb,mt=Machine(kb),Machine(kt); pb,pt=mb.fullsnap(),mt.fullsnap()
                if len(faultlog)<40: faultlog.append((name,seed,regs,fb,ft))
            d=[]
            if (fb is None)!=(ft is None): d.append(('fault',fb,ft))
            elif fb is None:
                for key in ob:
                    if key in('ip','fault'): continue
                    if ob[key]!=ot[key]: d.append((key,ob[key],ot[key]))
                # stack scratch below SP is not compared: only what lies outside the stack
                kb_=set(x for x in db if not (x[0]=='low' and 0xD000<=x[1]))
                for key in set(db)|set(dt):
                    if key[0]=='low' and key[1]>=0x1800: continue
                    if db.get(key)!=dt.get(key): d.append(('mem',key,db.get(key),dt.get(key)))
            if d: mism[name].append((seed,regs,d[:6],ob.get('cf'),ot.get('cf')))
    for name in names:
        print("%-16s %4d cases, %4d mismatches" % (name,stats[name],len(mism[name])))
        kinds=collections.Counter()
        for seed,regs,d,cb,ct in mism[name]:
            kinds[tuple(sorted(set((x[0] if x[0]!='mem' else 'mem:'+x[1][0]) for x in d)))+(('cf%d'%cb) if cb is not None else 'f',)]+=1
        for kk,v in kinds.most_common(8): print("      %4d  %s" % (v,kk))
        for seed,regs,d,cb,ct in mism[name][:2]:
            print("      e.g. seed %d regs %s\n           %s" % (seed,{a:hex(b) for a,b in regs.items()},d))
    for kk,v in sorted(faults.items()): print("fault",kk,v)
    for x in faultlog[:12]: print('  faultlog',x[0],x[1],{a:hex(b) for a,b in x[2].items()},x[3],x[4])
main()
