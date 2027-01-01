; =============================================================================
; os8088 - apps/flipper/ffoc.asm - EIGHT WAYS'S OWN CODE (FLIPPER-SPEC 85, 120):
; what its table file carries. Not in the package. (ffoc: Ocho, whose table it is.)
; =============================================================================
;
; TWO CODES, one source: FFT_VGA (the Makefile's: build/ffocvga.bin) is a VGA's, without it a CGA's and
; a Hercules's (build/ffoc.bin). What the cast does there and here has nothing in common but its events,
; and a launch wants one of them: 4k each way (FLIPPER-SPEC 126; tools/fftable.py code_names).
    cpu 8086
%define FF_TABINC "ffoca.inc"
%include "fftbegin.inc"
%include "ffocb.inc"            ; its show by number
%include "ffshow.inc"           ; (macros)
FFT_NFL     equ 8               ; its flippers are its own (fffin.inc), four bands of a pair
FFT_NFIB    equ 4
FFT_REGO    equ 0               ; (no second map: the regions grid is alone)
FFT_NTSZ    equ 0               ; (their faces are square to their lines: no normals)
%define FIN_PUTS ffo_puts      ; (where the ball was: ffoc.inc)
%define FIN_AWAY 3              ; the pose of one that is not there: the plate
FIN_POSES   equ 5
%define FIN_OWN 2               ; his own two
%ifdef FFT_VGA
%define FIN_LATE ffov_fin       ; (one that is won waits for who had it: ffocv.inc)
TURN_PL     equ FIN_AWAY
%define TURN_TIME ffov_turns
%define TURN_FROM              ; (which may say where they begin)
%define TURN_SEG FFL_MAP1       ; (the turning pairs' runs: behind the regions grid)
%endif
%define FFT_Z0 ffo_z0
%define FFT_Z1 ffo_z1
%define FFT_HOOKS ffo_init, ffo_setup, ffo_reset, ffp_step, ffo_cell, ffo_none, ffo_none, \
    ffo_newgame, ffo_props, ffo_ride, ffo_where, ffo_ev, ffos_flip, ffos_sfx, ffo_held, \
    ffo_zero, ffo_zero, ffo_zero, ffow_pageq, ffow_draw, ffow_clipq, ffo_zero, ffow_clippl, \
    ffos_sound, ffoq_begin, ffoq_lamp, ffoq_target, ffow_clips, 0, ffow_ask
%include "ffthead.inc"

ffo_init:
%ifdef FF_TEST
    mov word [ffe_tlist], ffo_tlist
%endif
    mov word [ffe_camh], ffow_view
    mov byte [ffo_mooded], 0FFh
%ifdef FFT_VGA
    call turn_init
    call ffov_init
%else
    call ffox_init
%endif
ffo_newgame:                    ; a new game: the props', the displays'
    call ffo_vnew
    call ffoc_new
    jmp ffow_new
ffo_zero:                       ; (its displays are its own: ffocw.inc)
    xor ax, ax
    xor dx, dx
ffo_none:
    ret
ffo_cell:                       ; (nothing comes and goes over the map)
    xor al, al
    ret
ffo_ev:                         ; AN EVENT: what the displays say, what the music does, how the
    cmp ah, FFEV_FLIP           ; cast takes it, what the colours do. (A STROKE THAT MEETS THE BALL is one in
    je .own                     ; every step of it, and only the last of them has a use for it)
    call ffow_event
    call ffos_event
    call ffoc_event
%ifdef FFT_VGA
    push ax
    call ffov_event
    pop ax
%endif
.own:
    jmp ffo_event

%include "ffoc.inc"             ; the model: the step, the sea, what holds a ball
%include "ffocm.inc"            ; ...what goes about
%include "ffocr.inc"            ; ...its rules
%include "fffin.inc"            ; ...its flippers
%include "ffocp.inc"            ; its half of the frame
%include "ffocc.inc"            ; ...who looks how, and what goes about where
%ifdef FFT_VGA
%include "ffocv.inc"            ; ...who looks how on a VGA
%include "ffturn.inc"           ; ...two pairs in one place of the store
%else
%include "ffocx.inc"            ; ...the cast on the small cards
%endif
%include "ffocw.inc"            ; ...what its displays show
%include "ffocs.inc"            ; ...what is heard
%include "ffocq.inc"            ; ...its attract
%include "ffocd.inc"            ; its words
%ifdef FF_TEST
ffo_tlist:                      ; a step's snapshot: places and bytes
    dw ffs_x, 16, ffs_fp, 16, fin_side, 16, fin_band, 4, fin_on, 1, ffs_reg, 2, ffs_score, 4
    dw ffo_z0, ffo_tl1 - ffo_z0, ffs_t, 4, ffs_nev, 34
    dw 0, 0
%endif
%include "fftend.inc"
