import sys, struct
from kh import *
k = Kern("/home/user/ksp25/base/tree", "/home/user/ksp25/scratch/mega-e/kb")
for n in ("KERNEL_SEG","COLD_SEG","LOW_SEG","COLD_RAM","MEGA_RAM","MEGA_SEL_MXT","MEGA_SEL_LDTD","MEGA_SEL_CODE","MEGA_LDT_FREE0","MEGA_MXT_SIZE","MEGA_GDT_N","MEGA_CODE_KB","mega_wtab","mem_sel","MEGA_ALL","MEGA_SCR_OFF","COLD_SIZE","COLD_PARA","MEM_PG_MIN"):
    print(n, hex(k.c[n]))
m = Machine(k)
r = m.call("mega_xdescf", dict(bx=k.c["MEGA_SEL_XA"], ax=0x3456, dx=0x0012), far=True)
print({a: hex(b) for a, b in r.items()})
print(m.rd(GDT_LIN + k.c["MEGA_SEL_XA"], 8).hex(), m.icount)
