; =============================================================================
; apps/bonanza/bzload.inc - the LOAD PART's ABI (SPEC.md 142.60), included by
; the package (bonanza.asm) and by the part (bzload.asm), so the two cannot
; hold different opinions about where a vector is.
;
; BZLOAD.BIN is a flat binary at org 0, a lazy OP_SEG row of BONANZA.O88
; (BZ_P_LOAD, after the VGA part's), LINKED against the package's bss as the
; shell part is (bzlink.inc), fetched by bz_entry before the kit and the
; bundle and HELD for the instance.  Its head:
;   +0  dw 'BZ', 'LD'          the signature
;   +4  dw BZL_IMAGE           the package's image size it was linked against
;   +6  dw BZL_BSS             ...and its bss: both checked against DS:8, DS:10
;   +8  the vectors, BZO_VECB bytes each (a `jmp near`), entered by `call far`
;       with DS = the package, answering by `retf`
; Each vector is the routine of the same name as it stood in the resident
; image (its contract unchanged, CS aside), and the package keeps a thunk of
; that name that far-calls it (bz_lfp), so every caller - and every host
; harness that calls the routine by its name - is unchanged.
; =============================================================================
%ifndef BZLOAD_INC
%define BZLOAD_INC
BZO_SIG0    equ 'BZ'
BZO_SIG1    equ 'LD'
BZO_IMAGE   equ 4
BZO_BSSW    equ 6
BZO_VEC     equ 8               ; vector 0's offset
BZO_VECB    equ 3               ; a vector's size
BZO_CEXP    equ 0               ; bz_cexp: the course part expanded in place (142.15.4.5)
BZO_BALLGEN equ 1               ; bz_ballgen: AX = a ball part, BZB3 -> BZB2 (142.25.5)
BZO_HGEN    equ 2               ; bz_hgen: BZ_HTAB into bz_boxbuf (142.11.3)
BZO_HXLAT   equ 3               ; bz_hxlat: the course and balls through it (142.11.3)
BZO_HXSHS   equ 4               ; bz_hxshs: a sheeted course's sheets past 0 (142.30.12.5)
BZO_DCHK    equ 5               ; bz_dchk: BONANZA.DAT's header and entries (142.22.5.1)
BZO_DSLOTS  equ 6               ; bz_dslots: its slots, DL = [bz_pcount], BP = bz_pexits
BZO_NVEC    equ 7

; BZ_LCALL n - vector n of the held load part (bz_lget set its code alias)
%macro BZ_LCALL 1
    mov word [bz_lfp], BZO_VEC + BZO_VECB * (%1)
    call far [bz_lfp]
%endmacro
%endif
