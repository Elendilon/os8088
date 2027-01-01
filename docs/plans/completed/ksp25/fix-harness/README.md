# ksp25: the checks behind the closing fixes

Unicorn harnesses, run by hand (no row runs them). Each drives the kernel's
own assembled bytes and prints `ok` or `FAIL`.

    sh lst.sh <tree> big|small|mega /tmp/h/new-big nolst     # ...-small, -mega; and base-* from f04724c0a
    python3 t_fontdis.py new        # green; `base` is red. Likewise t_cpclosed, t_desk, t_assoc, t_fm
    KSP25_BASE=<built base tree> python3 t_rerun.py os8088-360.img    # from the repository root: a good ROM and one
                                                                      # that flips a head early, base and tip; writes /tmp/fb.png

`kh.py` and `lst.sh` are the mem agent's, `ldr.py` and `ldrun.py` the boot
agent's (with the `eot8b` ROM added).

The DIFFERENTIAL harnesses behind the batches landed after the close (the
harness agent) run the base's bytes against the new ones, and go red with
`--break <name>`. `dh.py` is their driver: a pair of kernels, a clock model,
the planted bytes. `KSP25_H` names the directory `lst.sh` wrote to (`/tmp/h`).

    python3 t_softgfx.py big|small|emu|mega 400 7 --cost
    python3 t_filecp.py big|small|emu|mega 5000 2 --cover
    python3 t_wmtimer.py big|emu|mega
    python3 t_megasvc.py 6000 9 [--cost]           # needs base-mega and new-mega
    python3 t_clone.py big|small|mega 2500 11 --cover

`t_clone.py` wants, in `KSP25_H` (`/tmp/cl`), for each of `base` and `new` and
each kernel: the assembly (`base-big.bin`, `.map`), the system floppy it boots
from (`base-big.img`) and its RAM (`d-base-big.pkl`, by `dump.py` from the
repository root), and three floppies: `fl-apps.img` (any 360KB disk),
`fl-big.img` (1.44MB, `os88disk.py --fatcap 2`, with a 368,640-byte PIC.IMG, a
SHORT.IMG of 300,032, a ZERO.IMG emptied by hand, README.TXT and a TREE of
folders) and `fl-files.img` (1.44MB, nearly full).
