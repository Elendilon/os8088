; =============================================================================
; apps/bonanza/bztest.inc - the TEST PART's ABI (SPEC.md 141.26.6.2), included
; by the package (bonanza.asm) and by the part (bztest.asm), so the two cannot
; hold different opinions about where a vector is.  The BZDEV=1 build's alone.
;
; BZTEST.BIN is a flat binary at org 0, a lazy OP_SEG row of the BZDEV=1
; package (the last, BZ_P_TEST), LINKED against the package's bss as the shell
; part is (bzlink.inc), fetched by bz_entry before anything else and HELD for
; the instance.  Its head:
;   +0  dw 'BZ', 'TS'          the signature
;   +4  dw BZL_IMAGE           the package's image size it was linked against
;   +6  dw BZL_BSS             ...and its bss: both checked against DS:8, DS:10
;   +8  the vectors, BZT_VECB bytes each (a `jmp near`), entered by `call far`
;       with DS = the package, answering by `retf`
; =============================================================================
%ifndef BZTEST_INC
%define BZTEST_INC
BZT_SIG0    equ 'BZ'
BZT_SIG1    equ 'TS'
BZT_IMAGE   equ 4
BZT_BSSW    equ 6
BZT_VEC     equ 8               ; vector 0's offset
BZT_VECB    equ 3               ; a vector's size
; the vectors.  Each keeps DS, SS and SP and names what else it clobbers
BZT_AUTO    equ 0               ; bz_auto's (the autopilot, SPEC.md 141.6): BL out; all else kept
BZT_SCRIPT  equ 1               ; bz_camera's scripted step (141.17.6.7): CL = bz_lsh and
                                ; DI = bz_scyc in; bz_R0n, bz_c0n out; clobbers AX - DX, SI
BZT_BALLGEN equ 2               ; bz_ballgen (bzballgen.inc, SPEC.md 141.25.5): AX = a ball part
                                ; in; AX and ES kept, all else clobbered - the BZDEV build's copy,
                                ; out of its resident image (141.25.4.4: that build's 64KB)
BZT_NVEC    equ 3

; BZ_TCALL n - vector n of the held test part (bz_tget set its segment)
%macro BZ_TCALL 1
    mov word [bz_tfp], BZT_VEC + BZT_VECB * (%1)
    call far [bz_tfp]
%endmacro
%endif
