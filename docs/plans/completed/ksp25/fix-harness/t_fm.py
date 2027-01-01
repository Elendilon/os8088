"""A package's window whose org-0 W_MENUS offset equals fm_menus is not a Disk window:
fm_choose at the cap must step over it, fm_bar_gate_x must leave the Disk menu greyed."""
import sys,struct; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kh import K, REG, UC_HOOK_CODE, UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_SS
bad=0
def ret(uc,cf=None):
    if cf is not None: uc.reg_write(REG['fl'],0x202|cf)
    sp=uc.reg_read(UC_X86_REG_SP); ip=struct.unpack('<H',uc.mem_read(uc.reg_read(UC_X86_REG_SS)*16+sp,2))[0]
    uc.reg_write(UC_X86_REG_SP,sp+2); uc.reg_write(UC_X86_REG_IP,ip)
for t in ('big','small','mega'):
    k=K('/tmp/h/%s-%s'%(sys.argv[1],t)); moved=[]
    def H(n,f): k.uc.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:f(uc),None,k.lin(n),k.lin(n))
    W,M,F,S=(k.equ[x] for x in('W_SEG','W_MENUS','W_FLAGS','WIN_SIZE'))
    tab=k.lin('wm_wins'); to=k.off('wm_wins')
    def win(i,seg,menus): k.ww(tab+i*S+W,seg); k.ww(tab+i*S+M,menus); k.ww(tab+i*S+F,2)
    H('fm_count',lambda uc:(uc.reg_write(REG['cx'],k.equ['FM_MAXWIN']),ret(uc)))
    H('fmv_inext',lambda uc:ret(uc,1))
    for n in ('ct_cw_gfx_lock','ct_cw_gfx_unlock','fmv_load','fm_settitle','fm_repaint_bx')+(('fm_pthseed',) if k.has('fm_pthseed') else ()): H(n,ret)
    H('fm_vp_set',lambda uc:(moved.append(uc.reg_read(REG['bx'])),ret(uc)))
    for what,segs,want in (('package window in front',(0,0x4000),0),('Disk window in front',(0x4000,0),1)):
        moved.clear(); win(0,segs[0],k.off('fm_menus')); win(1,segs[1],k.off('fm_menus'))
        k.sb('wm_zn',2); k.sb('wm_zord',0); k.sb('wm_zord',1,1)
        r=k.call('fm_choose',ax=1,dx=0,si=0,limit=20000)
        ok=r['ok'] and moved==[to+want*S]; bad+=not ok
        print(t,'fm_choose,',what,': moved window',[(m-to)//S for m in moved],'ok' if ok else 'WRONG')
    if t!='small':
        H('inst_win_owner',lambda uc:(uc.reg_write(REG['di'],k.off('inst_tab')),ret(uc))); H('fm_fmt_ok',lambda uc:ret(uc,0))
        cell=(k.equ['FM_IFMT'] if 'FM_IFMT' in k.equ else None)
        for seg in (0x4000,0):
            win(0,seg,k.off('fm_menus')); k.sw('menu_win',to)
            r=k.call('fm_bar_gate_x',kind='far'); got=k.gw('fm_items_disk',cell*2)
            want=k.off('fm_s_format') if seg==0 else k.off('fm_s_formatx')
            ok=r['ok'] and got==want; bad+=not ok
            print(t,'fm_bar_gate_x, W_SEG=%04X: Format is'%seg,'live' if got==k.off('fm_s_format') else 'greyed','ok' if ok else 'WRONG')
print('FAIL' if bad else 'ok')
