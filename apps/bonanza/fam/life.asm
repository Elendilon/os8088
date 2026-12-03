; =============================================================================
; apps/bonanza/fam/life.asm - BONANZA's LIFE FAMILY (SPEC.md 141.55): one kind,
; the HEART (27), taken when the ball's centre is in its cell (CONTACT) and
; its one state bit, COLLECTED, clear -
;   +1 on the game's lives (bz_lives, never past BZ_LVMAX), once an attempt
;   (ATTEMPT) - or, record +19 BZ_PU_ONCE, once a GAME: taking it sets its
;   bit in bz_nlife (bit bz_lfx - 1 + its +18: the pad's base in the game's
;   pool and the heart's index, 141.55.7), which the rounds keep in the slot -
;   and HIDDEN (pose 0, no take) outside a game's course (bz_lfx 0: EXPLORE,
;   a free play, a replay, a demo, the benchmark), or once its bit is set.
; Its cue is the sparkles RISING (bz_cue bit 2, bz_cuef) for BZ_LF_RISE steps:
; the slot's byte +0, which STEP counts down - no flash, since this is a thing
; gained, not a thing that runs out.  Bits 0 and 1 of bz_cue are PICKUPS', and
; kept.  RESET (a respawn: a play's start finds the slot zero) ends the rise.
; bbcourse.LifeFamily is the model, step for step.
;
; A FAMILY PART (SPEC.md 141.25.6.2), linked against the package's bss as the
; probe is (build/bonanza-art/bzlink.inc: no code label).  Entered by `call
; far` with DS = ES = the package, AL = the slot, AH = the argument (CONTACT,
; POSE: the kind), BX = the element; `retf`.
; =============================================================================
cpu 8086
org 0
%include "os88api.inc"
%include "bzcourse.inc"
%include "bzlink.inc"
%include "fam/bzfwalk.inc"

    db 'BF'
    db BZ_FID_LIFE              ; (bzcourse.inc's: the ID is FAMILIES' alone)
    db BZ_FAMV_LIFE
    dw BZL_IMAGE, BZL_BSS
    db BZ_FH_RESET | BZ_FH_CONTACT | BZ_FH_STEP | BZ_FH_POSE
    db 1, BZ_K_LIFE             ; one kind
    db 0
    dw lf_reset, 0, lf_contact, lf_step, lf_pose, 0
%if $ - $$ != BZF_HDR
 %error "the family part's header is BZF_HDR bytes (SPEC.md 141.25.6.2)"
%endif

; RESET: the rise ended, its cue bit cleared, every life's lane MARKED (its
; pose may have moved: a play's start, a respawn)
lf_reset:
    call lf_slot
    mov byte [di], 0
    and byte [bz_cue], 3        ; (bits 0 and 1 PICKUPS')
    mov cl, [bz_nprop]
    xor ch, ch
    jcxz .out
    mov es, [bz_cseg]
    mov si, [bz_poff]
    xor bx, bx
.l:
    cmp byte [es:si], BZ_K_LIFE
    jne .n
    call far [bz_fmkp]          ; its lane MARKED, the next walk made (bz_fmark; BX the element)
.n:
    add si, 32
    inc bx
    loop .l
.out:
    retf

; CONTACT: a life not yet COLLECTED and not HIDDEN is taken - its bit set,
; its lane marked, bz_nfev counted (the PICKUP sound), a life given (to
; BZ_LVMAX at most), a ONCE one's bit in bz_nlife set, and the rise begun
lf_contact:
    call lf_slot
    call lf_bit                 ; SI its byte in bz_fst, AL its bit, DX +18
    test [si], al
    jnz .out
    call lf_hid
    jc .out
    or [si], al
    call far [bz_fmkp]          ; its lane MARKED, the next walk made (bz_fmark; BX the element)
    inc word [bz_nfev]
    test dh, BZ_PU_ONCE         ; ONCE a game: its bit in the game's pool
    jz .l1                      ; (bz_nlife, the rounds keep it)
    push bx
    call lf_nlb
    or [bz_nlife + bx], ch
    pop bx
.l1:
    cmp byte [bz_lives], BZ_LVMAX
    jae .l2
    inc byte [bz_lives]
.l2:
    mov byte [di], BZ_LF_RISE   ; its cue: the sparkles RISING
    xor ax, ax                  ; (its STEP every step now: 141.25.6.11)
    call lf_setwk
.out:
    retf

; STEP: the rise counted down; bz_cue bit 2 while it runs (bits 0 and 1 kept)
lf_step:
    call lf_slot
    mov al, [bz_cue]
    and al, 3
    cmp byte [di], 0
    je .c
    dec byte [di]
    jz .c
    or al, 4
.c:                             ; (ZF: the count is 0 - je and jz come
    mov [bz_cue], al            ; here with it set, `or al, 4` clears it)
    mov ax, 0                   ; (141.25.6.11: the rise running, every step;
    jnz .w                      ; none, none until CONTACT starts one)
    mov ax, [bz_nstep]
    add ax, 4000h
.w:
    call lf_setwk
    retf

    BZ_FSETWK lf_setwk

; POSE: 1 the heart, 0 gone - COLLECTED, or HIDDEN
lf_pose:
    call lf_bit
    test [si], al
    jnz .z
    call lf_hid
    jc .z
    mov al, 1
    retf
.z:
    mov al, 0
    retf

; DX = the element's +18 -> CF = 1 HIDDEN: outside a game's course (bz_lfx
; 0), or a ONCE life (DH, +19) whose bit in bz_nlife is set.  Preserves all
; but the flags.
lf_hid:
    cmp byte [bz_lfx], 0
    je .yes
    test dh, BZ_PU_ONCE
    jz .no
    push bx
    push cx
    call lf_nlb
    test [bz_nlife + bx], ch
    pop cx
    pop bx
    jz .no
.yes:
    stc
    ret
.no:                            ; (CF clear: `test` cleared it)
    ret

; DL = a ONCE life's index (+18), bz_lfx not 0 -> BX its byte in bz_nlife, CH
; its bit: bit bz_lfx - 1 + DL (141.55.7).  Clobbers CL.
lf_nlb:
    mov cl, [bz_lfx]
    add cl, dl
    dec cx
    mov bl, cl
    mov ch, 1
    and cl, 7
    shl ch, cl
    mov cl, 3
    shr bl, cl
    xor bh, bh
    ret

; AL = the slot -> DI = its bytes, bz_fsl + BZF_SLOT AL.  Preserves all else.
%if BZF_SLOT != 8
 %error "lf_slot's three shifts are BZF_SLOT = 8 (bbcourse.FSLOT)"
%endif
lf_slot:
    push ax
    xor ah, ah
    mov di, ax
    shl di, 1
    shl di, 1
    shl di, 1
    add di, bz_fsl
    pop ax
    ret

; BX = an element -> SI = its COLLECTED bit's byte in bz_fst, AL the bit
; (record +16, FSB), DL its +18 (a ONCE life's index), DH its flags (+19).
; Clobbers CL.
lf_bit:
    push bx
    push es
    mov es, [bz_cseg]
    mov cl, 5
    shl bx, cl
    add bx, [bz_poff]
    mov dx, [es:bx + 18]
    mov bl, [es:bx + BZP_FSB]
    pop es
    xor bh, bh
    mov cl, bl
    and cl, 7
    shr bx, 1
    shr bx, 1
    shr bx, 1
    lea si, [bz_fst + bx]
    mov al, 1
    shl al, cl
    pop bx
    ret

%if $ - $$ > BZ_FAMP_LIFE * 16
 %error "the life's part passes its FAMILIES paras ceiling: raise it there"
%endif
