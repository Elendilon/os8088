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
    python3 t_megasvc.py 6000 9 [--cost]           # needs base-mega and new-mega
