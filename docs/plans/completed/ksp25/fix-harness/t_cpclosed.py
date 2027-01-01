"""drv_cp_closed asks EVERY class though a driver's DSV_CPCLOSE proc spends CX (httppage's HFV_SAVE returns CX = 100)."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kh import K, REG, UC_HOOK_CODE, UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_SS
import struct
bad=0
for t in ('big','mega'):
    k=K('/tmp/h/%s-%s'%(sys.argv[1],t)); seen=[]; spend=[0]
    def ret(uc):
        sp=uc.reg_read(UC_X86_REG_SP); ip=struct.unpack('<H',uc.mem_read(uc.reg_read(UC_X86_REG_SS)*16+sp,2))[0]
        uc.reg_write(UC_X86_REG_SP,sp+2); uc.reg_write(UC_X86_REG_IP,ip)
    def svc(uc,a,s,u):
        uc.reg_write(REG['es'],0x9000); uc.reg_write(REG['di'],0); uc.reg_write(REG['fl'],0x202); ret(uc)
    def cpc(uc,a,s,u):
        seen.append(uc.reg_read(REG['ax'])&255)
        if spend[0]: uc.reg_write(REG['cx'],100)
        ret(uc)
    def skip(uc,a,s,u): ret(uc)
    k.uc.mem_write(0x90000,b'\x34\x12'*64)
    for n,f in (('drv_cls_svc_x',svc),('drv_cp_call_x',cpc),('drv_call_ent',skip),('drv_release',skip)):
        k.uc.hook_add(UC_HOOK_CODE,f,None,k.lin(n),k.lin(n))
    for sp in (0,1):
        seen.clear(); spend[0]=sp; r=k.call('drv_cp_closed')
        regs=all(r[x]==0xA5A5 for x in('ax','bx','cx','dx','si','di','bp')) and r['es']==k.kseg and r['ok']
        good=seen==list(range(1,k.equ['DRVC_MAX']+1)) and regs; bad+=not good
        print(t,'driver spends CX' if sp else 'driver keeps CX','classes asked:',seen,'ok' if good else 'WRONG')
print('FAIL' if bad else 'ok')
