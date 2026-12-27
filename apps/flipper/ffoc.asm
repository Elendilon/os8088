; =============================================================================
; os8088 - apps/flipper/ffoc.asm - EIGHT WAYS'S OWN CODE (FLIPPER-SPEC 85, 120):
; what its table file carries. Not in the package. (ffoc: Ocho, whose table it is.)
; =============================================================================
    cpu 8086
%define FF_TABINC "ffoca.inc"
%include "fftbegin.inc"
FFT_NFL     equ 8               ; its flippers are its own (fffin.inc), four bands of a pair
FFT_NFIB    equ 4
FFT_REGO    equ 0               ; (no second map: the regions grid is alone)
FFT_NTSZ    equ 0               ; (their faces are square to their lines: no normals)
%define FIN_PUTS ffo_puts      ; (where the ball was: ffoc.inc)
%define FIN_AWAY 3              ; the pose of one that is not there: the plate
FIN_POSES   equ 5
TURN_PL     equ FIN_AWAY
%define FFT_Z0 ffo_z0
%define FFT_Z1 ffo_z1
%define FFT_HOOKS ffo_init, ffo_setup, ffo_reset, ffp_step, ffo_cell, ffo_none, ffo_none, \
    ffo_vnew, ffo_props, ffo_ride, ffo_where, ffo_event, ffe_ownfx, ffo_none, ffo_held, \
    0, ffo_none, ffo_none, ffo_none, ffo_none, ffo_none, ffo_none, ffo_none, \
    ffo_none, ffo_none, ffo_none, ffo_none, ffo_clips, 0, 0
%include "ffthead.inc"

ffo_init:
%ifdef FF_TEST
    mov word [ffe_tlist], ffo_tlist
%endif
    mov word [ffe_camh], ffo_view
    mov byte [ffo_mooded], 0FFh
    call turn_init
    jmp ffo_vnew
ffo_none:
    ret
ffo_cell:                       ; (nothing comes and goes over the map)
    xor al, al
    ret
ffo_clips:  db 0, 0FFh          ; (its clips are a later wave's)
    align 2, db 0

%include "ffoc.inc"             ; the model: the step, the sea, what holds a ball
%include "ffocm.inc"            ; ...what goes about
%include "ffocr.inc"            ; ...its rules
%include "fffin.inc"            ; ...its flippers
%include "ffocp.inc"            ; its half of the frame
%include "ffturn.inc"           ; ...two pairs in one place of the store
%include "ffocd.inc"            ; its words
%ifdef FF_TEST
ffo_tlist:                      ; a step's snapshot: places and bytes
    dw ffs_x, 16, ffs_fp, 16, fin_side, 16, fin_band, 4, fin_on, 1, ffs_reg, 2, ffs_score, 4
    dw ffo_z0, ffo_tl1 - ffo_z0, ffs_t, 4, ffs_nev, 34
    dw 0, 0
%endif
%include "fftend.inc"
