"""assoc_run_x with the disk routines stubbed.
 once: a volume 7 whose mount failed must not stand for 'the rebuild has been tried' and back.
 di:   a redirected volume's goto spends DI: the slot assoc_tryvol carries must survive."""
import sys,struct; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kh import K, REG, UC_HOOK_CODE, UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_SS
bad=0
def ret(uc,cf=None):
    if cf is not None: uc.reg_write(REG['fl'],0x202|cf)
    sp=uc.reg_read(UC_X86_REG_SP); ip=struct.unpack('<H',uc.mem_read(uc.reg_read(UC_X86_REG_SS)*16+sp,2))[0]
    uc.reg_write(UC_X86_REG_SP,sp+2); uc.reg_write(UC_X86_REG_IP,ip)
for t in ('big','mega'):
  for dead7 in (0,1):
    k=K('/tmp/h/%s-%s'%(sys.argv[1],t)); log=[]
    def H(n,f): k.uc.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:f(uc),None,k.lin(n),k.lin(n))
    def locate(uc):                       # volume 7 would not mount: assoc_go marks its bit
        log.append('locate'); 
        if dead7: k.sb('assoc_dead',k.gb('assoc_dead')|0x80)
        log[-1]+=':dead=%02X'%k.gb('assoc_dead'); ret(uc,1)
    def slot(uc): uc.reg_write(REG['ax'],6); uc.reg_write(REG['bx'],k.off('asc_ext') if k.has('asc_ext') else 0x7000); ret(uc,0)
    def sweep(uc): log.append('resweep:dead=%02X'%k.gb('assoc_dead')); uc.reg_write(REG['ax'],6); ret(uc,0)
    def flush(uc): log.append('rebuild'); ret(uc,0)
    def back(uc): log.append('back'); ret(uc)
    for n,f in (('assoc_locate',locate),('assoc_slot_of',slot),('assoc_sweep',sweep),('asc_flush',flush),('assoc_back',back)): H(n,f)
    if k.has('lnk_is'): H('lnk_is',lambda uc:(uc.reg_write(REG['fl'],0x202),ret(uc)))
    import unicorn
    # the toast: a far door through int 81h; stop it at toast_show
    def far(uc):
        ss=uc.reg_read(UC_X86_REG_SS); sp=uc.reg_read(UC_X86_REG_SP); ip,cs=struct.unpack('<HH',uc.mem_read(ss*16+sp,4))
        log.append('toast'); uc.reg_write(UC_X86_REG_SP,sp+4); uc.reg_write(REG['cs'],cs); uc.reg_write(UC_X86_REG_IP,ip)
    def door(uc): log.append('toast'); ss=uc.reg_read(UC_X86_REG_SS); ret(uc)
    H('toast_show',door)
    for n in ('fmv_here',): H(n,lambda uc:(uc.reg_write(REG['ax'],0),uc.reg_write(REG['dx'],0),ret(uc,0)))
    k.sb('assoc_dapp',6); k.sw('assoc_pwin',0); k.sb('assoc_dead',0x3F); k.sb('assoc_drv',1,6)
    if k.has('assoc_once'): k.sb('assoc_once',0x80)
    try: r=k.call('assoc_run_x',limit=20000,kind='far')
    except Exception as e: log.append(str(e)); r=dict(ok=0)
    want=['locate:dead=%02X'%(0x80*dead7),'rebuild','resweep:dead=%02X'%(0x80*dead7),'locate:dead=%02X'%(0x80*dead7),'back','toast']
    ok=log==want; bad+=not ok
    print(t,'volume 7 dead' if dead7 else 'volume 7 fine',log,'ok' if ok else 'WRONG, want '+repr(want))
  # DI across a goto that spends it
  k=K('/tmp/h/%s-%s'%(sys.argv[1],t)); slots=[]
  def goto(uc): uc.reg_write(REG['di'],0x7777); uc.reg_write(REG['si'],0x7777); uc.reg_write(REG['ax'],0); ret(uc,0)
  def H(n,f): k.uc.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:f(uc),None,k.lin(n),k.lin(n))
  H('dsk_goto',goto); H('dskw_stat_x',lambda uc:(uc.reg_write(REG['ax'],0x10),uc.reg_write(REG['bx'],5),ret(uc,1))); H('asc_use_x',lambda uc:ret(uc))
  k.sb('assoc_dead',0)
  k.uc.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:slots.append(uc.reg_read(REG['di'])),None,k.lin('assoc_tryfold'),k.lin('assoc_tryfold'))
  r=k.call('assoc_tryvol',dx=3,di=9)
  ok=r['ok'] and r['di']==9 and slots==[9,9]; bad+=not ok
  print(t,'DI over a driver goto:',slots,'out',hex(r['di']),'ok' if ok else 'WRONG')
print('FAIL' if bad else 'ok')
