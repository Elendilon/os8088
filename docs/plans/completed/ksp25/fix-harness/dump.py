#!/usr/bin/env python3
"""dump.py IMG APPS MACHINE OUT.pkl - boot IMG on MartyPC to an IDLE desktop and
write (registers, the first 640KB): what t_clone.py starts each kernel from.
Run from the repository root."""
import pickle, sys, time
sys.path.insert(0, 'tools')
import os88marty
img, apps, machine, out = sys.argv[1:5]
with os88marty.launch(img, apps=None if apps == '-' else apps, machine=machine, boot=False) as m:
    m.run()
    for _ in range(600):
        time.sleep(.25)
        if int.from_bytes(m.read(0x46C, 2), 'little') < 18 * 45: continue
        m.pause(); r = m.regs()                     # asleep: the CPU is past the idle task's `hlt`
        if r['ss'] != 0 and m.read(r['cs'] * 16 + r['ip'] - 1, 1) == b'\xF4': break
        m.run()
    else: sys.exit('dump: the desktop never idled')
    pickle.dump((r, m.read(0, 0xA0000)), open(out, 'wb')); print(out, r)
