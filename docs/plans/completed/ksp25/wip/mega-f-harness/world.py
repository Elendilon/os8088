"""A random but structured world: pool blocks, conventional claims, pairs, SUBs,
windows, handles, instances and driver rows - written into a Machine's tables."""
import random, struct
from emu import *
MX_TAB=10; MX_N=96; USTAB=0x3CA; WTAB=0x3EA; WTAB_END=0x46A; MEM_SEL=0x46A
I_RECSZ=32; INST_MAX=12; DRV_MAX_GUESS=12
SCR=0x17E0          # lowbss scratch the stubs record into

class World:
    def __init__(self,seed,k):
        r=self.r=random.Random(seed); self.k=k
        self.next_e=k.FREE0
        self.ldt={}         # entry offset -> (base,limit,access,b6)
        self.pool=[]        # dicts
        self.conv=[]        # dicts (index = mem_tab record)
        self.wt=[]          # (sel,owner,bound)
        self.ust=[]         # (segment, sel)
        self.inst={}        # slot -> I_SPTR
        self.drv=[]         # (seg, para)
        self.fill=r.getrandbits(32)
        poolcur=r.choice([0,0,1,7,64]); convcur=0x6000
        def newblk(kb,own,fl=0,sel=0,aux=0):
            nonlocal poolcur
            off=poolcur+r.choice([0,0,0,1,3,64])
            if off+kb>1000 or len(self.pool)>=20: return None
            poolcur=off+kb
            b=dict(off=off,kb=kb,own=own,fl=fl,sel=sel,aux=aux); self.pool.append(b); return b
        def newconv(para,own,rloc=0):
            nonlocal convcur
            seg=convcur+r.choice([0,0,32,64])
            if seg+para>0x9F00 or len(self.conv)>=28: return None
            convcur=seg+para
            c=dict(seg=seg,para=para,own=own,sel=0,rloc=rloc); self.conv.append(c); return c
        self.newblk=newblk; self.newconv=newconv
        # instances and their regions
        for s in r.sample(range(0,6),r.randint(1,4)):
            if r.random()<0.6:
                kb=r.choice([1,2,8,31,64,64,70,130])
                b=newblk(kb,0x80|s)
                if not b: continue
                lim=min(kb*1024,0x10000)-1 if r.random()<0.7 else r.randrange(16,min(kb*1024,0x10000))|1
                sel=self.pair(0x100000+b['off']*1024,lim)
            else:
                c=newconv(r.choice([32,64,512,0x1000,0x1400]),s)
                if not c: continue
                sel=self.pair(c['seg']*16,min(c['para']*16,0x10000)-1); c['sel']=sel
            self.inst[s]=sel
        slots=list(self.inst) or [0]
        # more pool blocks
        for _ in range(r.randint(0,7)):
            s=r.choice(slots)
            own=r.choice([s,0xA0|s,0xC0|r.randrange(0,4),0xFD,0xFE,0xA0|s,s])
            fl=r.choice([0,0,0,0x10,0x08,0x01,0x03,0x21])
            kb=r.choice([1,4,16,64,64,65,128,200])
            b=newblk(kb,own,fl)
            if not b: continue
            if own==0xFD:
                sel=self.pair(0x100000+b['off']*1024,min(kb*1024,0x10000)-1)
                self.drv.append((sel,0))
        # conventional claims
        for _ in range(r.randint(0,8)):
            s=r.choice(slots)
            own=r.choice([s,self.inst.get(s,0x1234),0xFF03,0xFF05,self.inst.get(s,0x1234)])
            c=newconv(r.choice([32,64,96,1024,0x1000,0x1800]),own,r.choice([0,0,0x4321]))
            if not c: continue
            c['sel']=self.pair(c['seg']*16,min(c['para']*16,0x10000)-1)
            if own==0xFF03: self.drv.append((c['sel'],r.choice([0,0,c['para']])))
        # a bridge: a pool block whose MX_AUX names a conventional piece
        if self.conv and r.random()<0.4:
            c=r.choice(self.conv); s=r.choice(slots)
            newblk(r.choice([64,128]),0xA0|s,0x41,0,c['sel'])
        # descriptors inside blocks: SUBs, SUBC pairs, handles, tiles, windows
        for _ in range(r.randint(0,14)):
            base,room=self.anyplace()
            kind=r.choice(['sub','sub','subc','hnd','win','bwin','tile','out'])
            lim=r.choice([0xFFFF,room-1 if 0<room<=0x10000 else 0xFFFF,0xFFF,15,r.randrange(1,0x10000)])
            if kind=='sub': self.ent(base,lim,r.choice([0x92,0x93]))
            elif kind=='subc': self.pair(base,lim,r.choice([0x9A,0x9B]))
            elif kind=='hnd': self.ent(base,lim,r.choice([0xF2,0xF3,0x9E,0x1A]),0x10)
            elif kind=='tile': self.ent(base,lim,0xF2)
            elif kind in('win','bwin','out'):
                if kind=='out': base=r.choice([0xA0000,0xB8000,0xF0000,0x500,r.randrange(0,0x200000)&~15])
                sel=self.ent(base,lim,r.choice([0x92,0x92,0x93,0x9E]))
                if len(self.wt)<30: self.wt.append((sel,r.choice(slots+[0xC0,0xFF,r.choice(slots)]),1 if kind=='bwin' else 0))
        for seg in r.sample([0xA000,0xB800,0xF000,0xC000,0xB000],r.randint(0,3)):
            self.ust.append((seg,self.ent(seg*16,0xFFFF,0x92)))
        self.ldte=k.FREE0+r.choice([40,64,96])*8
        if self.next_e+32>self.ldte: self.ldte=self.next_e+r.choice([0,8,16,64])
    def gap(self):
        if self.r.random()<0.3: self.next_e+=8*self.r.choice([1,1,2])
    def ent(self,base,limit,access,b6=0):
        self.gap(); e=self.next_e; self.next_e+=8
        self.ldt[e]=(base&0xFFFFFF,limit&0xFFFF,access,b6); return e|4
    def pair(self,base,limit,acc=0x9A):
        self.gap(); e=self.next_e; self.next_e+=16
        self.ldt[e]=(base&0xFFFFFF,limit&0xFFFF,acc,0); self.ldt[e+8]=(base&0xFFFFFF,limit&0xFFFF,0x92,0)
        return (e+8)|4
    def anyplace(self):
        r=self.r; ch=r.random()
        if ch<0.45 and self.pool:
            b=r.choice(self.pool); o=r.randrange(0,b['kb']*64)*16
            if r.random()<0.5: o=0
            return 0x100000+b['off']*1024+o, b['kb']*1024-o
        if ch<0.85 and self.conv:
            c=r.choice(self.conv); o=r.randrange(0,c['para'])*16
            if r.random()<0.5: o=0
            return c['seg']*16+o, c['para']*16-o
        return r.choice([0x500,0x5F000,0xA0000,0x1F0000]),0x1000
    def sels(self):
        """every selector in the world"""
        return [e|4 for e in self.ldt]
    def apply(self,m):
        k=m.k; uc=m.uc; r=random.Random(self.fill)
        # memory content: the same bytes for both kernels
        uc.mem_write(0x60000,bytes(r.getrandbits(8) for _ in range(0x1000))*0x40)
        uc.mem_write(0x100000,bytes(r.getrandbits(8) for _ in range(0x1000))*0x100)
        uc.mem_write(0,bytes(r.getrandbits(8) for _ in range(0x400)))
        for e,(b,l,a,b6) in self.ldt.items(): m.setdesc(e,b,l,a,b6)
        m.w16(LB+k.a('mega_ldte'),self.ldte); m.w16(LB+k.a('mega_ldtl'),self.ldte-8)
        m.uc.mem_write(TB+SEL_LDT,desc(TB,self.ldte-1,0x82))
        m.uc.reg_write(UC_X86_REG_LDTR,(SEL_LDT,TB,self.ldte-1,0))
        rows=list(range(MX_N)); r.shuffle(rows)
        for b,i in zip(self.pool,rows):
            a=XB+MX_TAB+i*10
            uc.mem_write(a,struct.pack('<HHBBHH',b['off'],b['kb'],b['own'],b['fl'],b['sel'],b['aux'])); b['ent']=MX_TAB+i*10
        mt=LB+k.a('mem_tab'); recs=list(range(32)); r.shuffle(recs)
        for c,i in zip(self.conv,recs):
            uc.mem_write(mt+i*10,struct.pack('<HHHHH',c['seg'],c['para'],c['own'],0,c['rloc']))
            m.w16(XB+MEM_SEL+i*2,c['sel']); c['rec']=k.a('mem_tab')+i*10
        wr=list(range(32)); r.shuffle(wr)
        for (sel,own,bd),i in zip(self.wt,wr):
            uc.mem_write(XB+WTAB+i*4,struct.pack('<HBB',sel,own&0xFF,bd))
        for i,(seg,sel) in enumerate(self.ust):
            uc.mem_write(XB+USTAB+i*4,struct.pack('<HH',seg,sel))
        it=KB+k.a('inst_tab')
        for s,sp in self.inst.items():
            uc.mem_write(it+s*32,bytes([1,0,0x80,0,0,0])+struct.pack('<H',sp))
        dt=KB+k.a('drv_tab'); dr=list(range(8)); r.shuffle(dr)
        self.drvrows={}
        for (seg,para),i in zip(self.drv,dr):
            m.w16(dt+i*16+2,seg); m.w16(dt+i*16+8,para); self.drvrows[i]=seg
        m.w16(KB+k.a('mem_base'),0x6000); m.w16(KB+k.a('mem_top'),0xA000)
        m.w8(KB+k.a('mega_on'),1); m.w8(LB+k.a('mega_pm'),1)
        m.w16(KB+k.a('ld_rec'),0); m.w16(KB+k.a('ld_base'),0)
