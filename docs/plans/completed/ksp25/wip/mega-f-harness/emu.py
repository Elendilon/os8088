#!/usr/bin/env python3
"""ksp25 mega-f: a 16-bit PROTECTED-MODE harness for kern_mega's `.mega`/`.cold`
routines, run from a kernel's own assembled bytes (unicorn).  Two kernels (base
and tip) are driven from the same world and their effects compared."""
import re, struct, sys, random
from unicorn import *
from unicorn.x86_const import *

KERNEL_SEG=0x60; LOW_SEG=0x0DE0
SEL_LOW0=0x08; SEL_KDATA=0x10; SEL_LDT=0x18; SEL_WIN=0x20
KB=0x10000; LB=0x20000; CB=0x30000; MB=0x40000; TB=0x50000; XB=0x5C000
STOP=0xFFF0         # in `.mega`'s segment: the far/near return lands here
STOPC=0xFFE0        # ...and in KERNEL_SEG's for a `.text` far routine

class Kern:
    def __init__(self, tag, d='/home/user/ksp25/scratch/mega-f'):
        self.bin=open('%s/%s.bin'%(d,tag),'rb').read()
        self.sec={}; self.sym={}; self.equ={}
        cur=None; insum=False
        for l in open('%s/%s.map'%(d,tag)):
            if l.startswith('-- Sections (summary)'): insum=True; continue
            if l.startswith('-- Sections (detailed)'): insum=False; continue
            if insum:
                m=re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s+(\S+)',l)
                if m: self.sec[m.group(6)]=dict(vstart=int(m.group(1),16),start=int(m.group(2),16),length=int(m.group(4),16),cls=m.group(5))
                continue
            m=re.match(r'^---- Section (\S+)',l)
            if m: cur=m.group(1); continue
            m=re.match(r'^\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$',l)
            if m and cur: self.sym[m.group(3)]=(cur,int(m.group(2),16))
        # the selectors, off the image: `call COLD_SEG:mega_claimf` in mega_imghif's
        # neighbourhood and `call MEGA_SEL_CODE:mega_ishif` in mega_drvup
        self.COLD_SEG=0x0F58; self.SEL_CODE=0x1018
        self.SEL_MXT=0x0FC0; self.SEL_LDTD=0x1028; self.SEL_XA=0x1030; self.SEL_XB=0x1038
        self.FREE0=0x1040
    def a(self,name):
        return self.sym[name][1]
    def secbytes(self,name):
        s=self.sec[name]; return self.bin[s['start']:s['start']+s['length']]

def desc(base,limit,access,b6=0):
    return struct.pack('<HHBBBB',limit&0xFFFF,base&0xFFFF,(base>>16)&0xFF,access,b6&0xFF,(base>>24)&0xFF)

class Fault(Exception): pass

class Machine:
    """One kernel loaded, with a GDT/LDT, ready to call routines."""
    def __init__(self,k,ldt_entries=96):
        self.k=k
        uc=self.uc=Uc(UC_ARCH_X86,UC_MODE_32)
        uc.mem_map(0,0x200000)
        t=k.secbytes('.text'); uc.mem_write(KB,t)
        c=k.secbytes('.cold'); uc.mem_write(CB+k.sec['.cold']['vstart'],c)
        m=k.secbytes('.mega'); uc.mem_write(MB,m)
        uc.mem_write(MB+STOP,b'\xf4'*8); uc.mem_write(KB+STOPC,b'\xf4'*8)
        self.ldte=k.FREE0+ldt_entries*8
        g={}
        g[SEL_LOW0]=desc(0,0xFFFF,0x92)
        g[SEL_KDATA]=desc(KB,0xFFFF,0x92)
        g[SEL_LDT]=desc(TB,self.ldte-1,0x82)
        g[SEL_WIN]=desc(TB,0xFFFF,0x92)
        g[KERNEL_SEG]=desc(KB,0xFFFF,0x9A)
        g[LOW_SEG]=desc(LB,0xFFFF,0x92)
        g[k.COLD_SEG]=desc(CB,0xFFFF,0x9A)
        g[k.SEL_MXT]=desc(XB,0x7FF,0x92)        # A REAL LIMIT: a read past the tail faults
        g[k.SEL_CODE]=desc(MB,0xFFFF,0x9A)
        g[k.SEL_LDTD]=desc(TB,0xFFFF,0x92)
        g[k.SEL_XA]=desc(0,0xFFFF,0x92); g[k.SEL_XB]=desc(0,0xFFFF,0x92)
        for s,d in g.items(): uc.mem_write(TB+s,d)
        uc.reg_write(UC_X86_REG_GDTR,(0,TB,k.FREE0-1,0))
        uc.reg_write(UC_X86_REG_CR0,uc.reg_read(UC_X86_REG_CR0)|1)
        uc.reg_write(UC_X86_REG_LDTR,(SEL_LDT,TB,self.ldte-1,0))
        uc.reg_write(UC_X86_REG_SS,LOW_SEG)
        uc.reg_write(UC_X86_REG_DS,SEL_KDATA)
        uc.reg_write(UC_X86_REG_ES,SEL_KDATA)
        uc.reg_write(UC_X86_REG_CS,k.SEL_CODE)
        self.w16(LB+k.a('mega_ldte'),self.ldte)
        self.w16(LB+k.a('mega_ldtl'),self.ldte-8)
        self.fault=None
        uc.hook_add(UC_HOOK_CODE,lambda uc,a,sz,ud: None)   # (without one, unicorn loses a far return's CS)
        uc.hook_add(UC_HOOK_INTR,self._intr)
        uc.hook_add(UC_HOOK_MEM_UNMAPPED,self._unm)
    def _intr(self,uc,intno,ud):
        self.fault=('int',intno,uc.reg_read(UC_X86_REG_CS),uc.reg_read(UC_X86_REG_EIP)); uc.emu_stop()
    def _unm(self,uc,acc,addr,size,val,ud):
        self.fault=('unmapped',addr); return False
    def w16(self,a,v): self.uc.mem_write(a,struct.pack('<H',v&0xFFFF))
    def w8(self,a,v): self.uc.mem_write(a,bytes([v&0xFF]))
    def r16(self,a): return struct.unpack('<H',bytes(self.uc.mem_read(a,2)))[0]
    def r8(self,a): return self.uc.mem_read(a,1)[0]
    def setdesc(self,sel,base,limit,access,b6=0):
        self.uc.mem_write(TB+(sel&0xFFF8),desc(base,limit,access,b6))
    def patch(self,section,name,code):
        """native stub over a routine's first bytes"""
        base={'.mega':MB,'.cold':CB,'.text':KB}[section]
        self.uc.mem_write(base+self.k.a(name),code)
    REGS=dict(ax=UC_X86_REG_AX,bx=UC_X86_REG_BX,cx=UC_X86_REG_CX,dx=UC_X86_REG_DX,si=UC_X86_REG_SI,di=UC_X86_REG_DI,bp=UC_X86_REG_BP,
              ds=UC_X86_REG_DS,es=UC_X86_REG_ES)
    def call(self,name,far,regs,section='.mega',flags=0x2,sp=0xE000,maxi=400000,prepush=()):
        uc=self.uc; k=self.k
        self.fault=None
        full=dict(ax=0,bx=0,cx=0,dx=0,si=0,di=0,bp=0,ds=SEL_KDATA,es=SEL_KDATA); full.update(regs)
        uc.reg_write(UC_X86_REG_SS,LOW_SEG)
        for r,v in full.items(): uc.reg_write(self.REGS[r],v&0xFFFF)
        code_sel={'.mega':k.SEL_CODE,'.cold':k.COLD_SEG,'.text':KERNEL_SEG}[section]
        base={'.mega':MB,'.cold':CB,'.text':KB}[section]
        stop_sel,stop_off,stop_lin=k.SEL_CODE,STOP,MB+STOP
        for w in prepush:
            sp-=2; self.w16(LB+sp,w)
        if far:
            sp-=2; self.w16(LB+sp,stop_sel)
        sp-=2; self.w16(LB+sp,stop_off)
        if not far and section!='.mega': raise Exception('near call outside .mega')
        uc.reg_write(UC_X86_REG_SS,LOW_SEG)
        uc.reg_write(UC_X86_REG_ESP,sp)
        uc.reg_write(UC_X86_REG_EFLAGS,flags)
        uc.reg_write(UC_X86_REG_CS,code_sel)
        try:
            uc.emu_start(k.a(name),0xFFFFFFFF,count=maxi)
        except UcError as e:
            if self.fault is None: self.fault=('ucerr',str(e),uc.reg_read(UC_X86_REG_CS),uc.reg_read(UC_X86_REG_EIP))
        out={r:uc.reg_read(c) for r,c in self.REGS.items()}
        out['sp']=uc.reg_read(UC_X86_REG_ESP)&0xFFFF
        fl=uc.reg_read(UC_X86_REG_EFLAGS)
        out['cf']=fl&1; out['zf']=(fl>>6)&1; out['if']=(fl>>9)&1; out['df']=(fl>>10)&1
        out['ss']=uc.reg_read(UC_X86_REG_SS)
        out['cs']=uc.reg_read(UC_X86_REG_CS); out['ip']=uc.reg_read(UC_X86_REG_EIP)&0xFFFF
        if self.fault is None and not (out['cs']==stop_sel and out['ip']==stop_off+1):
            self.fault=('nostop',out['cs'],out['ip'])
        out['fault']=self.fault
        return out
    def fullsnap(self):
        return self.snap()
    def restore(self,p):
        uc=self.uc
        for (a,n),b in zip(self.REGIONS,p): uc.mem_write(a,b)
    REGIONS=((KB,0x10000),(LB,0x1800),(TB,0x2000),(XB,0x800),(0,0x400),(0x60000,0x40000),(0x100000,0x100000))
    def snap(self):
        uc=self.uc
        return tuple(bytes(uc.mem_read(a,n)) for a,n in self.REGIONS)
    def _old(self):
        uc=self.uc
        return (bytes(uc.mem_read(KB+0xB000,0x5000)),bytes(uc.mem_read(LB,0x1800)),bytes(uc.mem_read(TB,0x2000)),bytes(uc.mem_read(XB,0x800)),
                bytes(uc.mem_read(0,0x400)),bytes(uc.mem_read(0x60000,0x40000)),bytes(uc.mem_read(0x100000,0x100000)))
    NAMES=('kdata','low','tbl','mxt','ivt','conv','pool')
    @staticmethod
    def diff(a,b):
        out={}
        for n,x,y in zip(Machine.NAMES,a,b):
            if x!=y:
                for i in range(len(x)):
                    if x[i]!=y[i]: out[(n,i)]=y[i]
        return out
