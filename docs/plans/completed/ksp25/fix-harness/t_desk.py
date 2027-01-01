"""desk_need puts the OUTER drv_vol bracket's cells back - all of them (kern_mega's high cluster word too)."""
import sys,struct; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kh import K, REG, UC_HOOK_CODE, UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_SS
bad=0
for t in ('big','mega'):
    k=K('/tmp/h/%s-%s'%(sys.argv[1],t)); wide='OS88_FAT32' if t=='mega' else ''
    def need(uc,a,s,u):       # mod_need's own drv_vol_bank writes the cells
        k.sw('drv_vol_cwd',0x1111)
        if wide: k.sw('drv_vol_cwd',0x2222,2)
        k.sb('drv_vol_drv',9)
        sp=uc.reg_read(UC_X86_REG_SP); ip=struct.unpack('<H',uc.mem_read(uc.reg_read(UC_X86_REG_SS)*16+sp,2))[0]
        uc.reg_write(REG['fl'],0x202|cf[0]); uc.reg_write(UC_X86_REG_SP,sp+2); uc.reg_write(UC_X86_REG_IP,ip)
    k.uc.hook_add(UC_HOOK_CODE,need,None,k.lin('mod_need'),k.lin('mod_need'))
    cf=[0]
    for cf[0] in (0,1):
        k.sw('drv_vol_cwd',0xBEEF); k.sb('drv_vol_drv',2)
        if wide: k.sw('drv_vol_cwd',0x0003,2)
        r=k.call('desk_need',kind='far')
        got=(k.gw('drv_vol_cwd',2) if wide else 0,k.gw('drv_vol_cwd'),k.gb('drv_vol_drv'))
        ok=r['ok'] and r['cf']==cf[0] and got==((3 if wide else 0),0xBEEF,2) and all(r[x]==0xA5A5 for x in('ax','bx','cx','dx','si','di','bp'))
        bad+=not ok; print(t,'CF',cf[0],'high:low,drv = %04X:%04X,%d'%got,'ok' if ok else 'WRONG')
print('FAIL' if bad else 'ok')
