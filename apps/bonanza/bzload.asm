; =============================================================================
; apps/bonanza/bzload.asm - BONANZA's LOAD PART, BZLOAD.BIN (SPEC.md 141.60)
;
; The code a COURSE LOAD runs once and a frame never does - the course part's
; expansion (bzcexp.inc), the Hercules translation (bzherc.inc) and the ball
; generator (bzballgen.inc), and BONANZA.DAT's whole-file checks (bzdat.inc,
; 141.60.6) - out of the resident image, whose 64KB the
; per-lane tables grow into as the pathway grows (SPEC.md 141.60.1), and into
; a lazy, compressed OP_SEG row of BONANZA.O88, fetched by bz_entry before the
; kit and HELD for the instance, so a load inside the game's bracket finds it
; here and no load costs a read.  The test part's shape (SPEC.md 141.26.6.2),
; taken whole:
;   1. ITS OWN TABLES THROUGH CS: the forms' dispatch (bz_cxtab) and the ball
;      generator's bg_nib (BG_INPART) are read `[cs:...]`; nothing here is
;      ever WRITTEN through CS, so on kern_mega, where CS is the claim's code
;      alias (op_cseg), it is plain.
;   2. THE PACKAGE THROUGH DS: every vector is entered with DS = the package,
;      and its bss is named by bzlink.inc, which names NO code label - a
;      `call` into the package cannot assemble.
;   3. IT NEVER CLAIMS: no OSAPI_*, no fetch, no task - so nothing under a far
;      call into it can move a claim, and it is MOVABLE (bz_mvtab: bz_lfp).
; The code is the package's as it stood, moved whole; each vector is a near
; call of the routine and a far return.
; =============================================================================
cpu 8086
org 0
%include "os88api.inc"
%include "bzcourse.inc"         ; the course tables' macros (identical equates)
%include "bzlink.inc"           ; the package's constants and bss (pxlink)
%include "bzload.inc"

    dw BZO_SIG0, BZO_SIG1
    dw BZL_IMAGE, BZL_BSS
    times BZO_VEC - ($ - $$) db 0   ; (a negative count fails: the head is BZO_VEC bytes)
    times ($ - $$) - BZO_VEC db 0
bzo_v0: jmp near bzo_cexp           ; BZO_CEXP (each entered from outside, by far call)
bzo_v1: jmp near bzo_ballgen        ; BZO_BALLGEN
bzo_v2: jmp near bzo_hgen           ; BZO_HGEN
bzo_v3: jmp near bzo_hxlat          ; BZO_HXLAT
bzo_v4: jmp near bzo_hxshs          ; BZO_HXSHS
bzo_v5: jmp near bzo_dchk           ; BZO_DCHK
bzo_v6: jmp near bzo_dslots         ; BZO_DSLOTS
    times BZO_VEC + BZO_VECB * BZO_NVEC - ($ - $$) db 0
    times ($ - $$) - BZO_VEC - BZO_VECB * BZO_NVEC db 0

bzo_cexp:
    call bz_cexp
    retf
bzo_ballgen:
    call bz_ballgen
    retf
bzo_hgen:
    call bz_hgen
    retf
bzo_hxlat:
    call bz_hxlat
    retf
bzo_hxshs:
%if BZ_NSHC
    call bz_hxshs
%endif
    retf
bzo_dchk:
    call bz_dchk
    retf
bzo_dslots:
    call bz_dslots
    retf

%include "bzcexp.inc"
%include "bzdat.inc"
%include "bzherc.inc"
%define BG_INPART
%include "bzballgen.inc"
