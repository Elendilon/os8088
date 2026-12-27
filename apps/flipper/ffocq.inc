; =============================================================================
; os8088 - apps/flipper/ffocq.inc - EIGHT WAYS' ATTRACT (FLIPPER-SPEC 120.13): Ocho dreams
; that he finds his fins. The pan, the lamps' beat, the pages' turns and how a game is asked
; for are the engine's (ffattr.inc).
;
; IT IS THE MODEL'S OWN STATE that is dressed up - reset, and a fin more for each leg of the
; pan; with all eight the light is HANG EIGHT's - so what the flippers and the colours
; make of it is what a game has them make. Its clock is run by hand (no step is taken); a wave
; sets out as each leg begins, small, small, big, and the current turns behind it.
;   [ffoq_lit]  THE LAMPS, a byte each (ffocb.inc FFOL_*): while [ffe_attr] is not 0 the
;               table's lamps are these (ffo_lamps), not the state's
; IT IS RESET AGAIN AS THE VIEW LEAVES for a game, so a game's first image has nothing of it.
; =============================================================================
FFOQ_LEGS   equ 7               ; none of the six, one more each, and all
FFOQ_WAIT   equ 12              ; images from the key to the game, at least

; ffoq_begin - FFTH_ABEGIN: his own two
ffoq_begin:
    FSW_BEGIN ffoq_new, ffoq_on, ffoq_end
; ffoq_look - leg AL: so many fins, and a wave. Clobbers AX, BX, CX
ffoq_look:
    mov [ffoq_leg], al
    mov cl, al
    mov ax, 1
    shl ax, cl
    dec ax                      ; AX = those he has
    mov [ffs_got], ax
    mov bl, al
    shl bl, 1
    shl bl, 1
    or bl, 3
    mov [fin_on], bl
    mov byte [fin_new], 0FFh
    xor bx, bx
    cmp al, 63
    jne .h
    inc bx                      ; (its clock does not run here: it is the light)
.h:
    mov [ffs_hang_t], bx
    neg word [ffs_side]
    mov bx, FFOW_RIGHT
    jns .w
    xor bx, bx
.w:
    mov al, cl
    xor ah, ah
    mov cl, 3
    div cl
    cmp ah, 2
    jne .s
    or bl, FFOW_BIG
.s:
    mov [ffs_wavef], bx
    mov word [ffs_wave], 1
    ret

; ffoq_new - all as a new game has it. ES = DS after
ffoq_new:
    call ffp_reset
    call ffow_new
    push ds
    pop es
    mov di, ffoq_lit
    mov cx, (FFOL_N + 1) / 2
    xor ax, ax
    rep stosw
    ret

; ffoq_target - FFTH_ATARGET: a game was asked for. AX = the place whose line brings the view
; to the blimp's display, whole over the ball that waits (ffow_view). Keeps BX
ffoq_target:
    cmp byte [ffoq_on], 0
    je .at
    mov byte [ffoq_on], 0
    push bx
    call ffoq_new
    pop bx
    mov byte [ffa_wait], FFOQ_WAIT
.at:
    mov ax, FFOQ_AT
    ret
FFOQ_AT     equ 67              ; line 56: a quarter of the view under line 6

; ffoq_lamp - FFTH_ALAMP: lamp BX (FFOL_*) lit or dark, AL
ffoq_lamp:
    cmp byte [ffoq_on], 0
    je .r
    cmp bx, FFOL_N
    jae .r
    mov [ffoq_lit + bx], al
.r:
    ret

; ffoq_lamps - ffo_lamps's, in attract: [ffo_lm] of [ffoq_lit], a bit a lamp. Clobbers AX, BX,
; CX, DX, SI
ffoq_lamps:
    mov si, ffoq_lit
    xor bx, bx
.g:
    mov cl, [ffoq_n + bx]
    xor ch, ch
    mov dx, 1                   ; DL = the lamp's bit, DH = the group
.l:
    lodsb
    neg al                      ; (0 or 1: none of the bit or all of it)
    and al, dl
    or dh, al
    shl dl, 1
    loop .l
    mov [ffo_lm + bx], dh
    inc bx
    cmp bl, 4
    jb .g
    ret
ffoq_n:     db FFOL_AIR - FFOL_FINS, FFOL_BULBS - FFOL_AIR, FFOL_GULLS - FFOL_BULBS, FFOL_N - FFOL_GULLS
%if FFOM_FINS != 0 || FFOM_AIR != 1 || FFOM_BULBS != 2 || FFOM_GULLS != 3
 %error "ffoq_lamps fills the groups in ffocp.inc's order"
%endif

; ffoq_image - ffos_sound's, in attract, once a frame: the clock and the wave, and the next leg
; when the view has come to an end. Clobbers all but DS
ffoq_image:
    FSW_CLOCK ffoq_at, .r       ; (AX = an image's steps)
    cmp word [ffs_wave], 0
    je .nw
    add ax, [ffs_wave]
    cmp ax, [ffq + FFQ_OVER]
    jbe .w
    xor ax, ax
.w:
    mov [ffs_wave], ax
.nw:
    cmp byte [ffoq_on], 0
    je .r
    FSW_LEG ffoq_end, ffoq_leg, FFOQ_LEGS, ffoq_look, .r
.r:
    ret

ffoq_pages: db FFWP_ATITLE, FFWP_ATPLAY, FFWP_OPEN2, FFWP_OPEN3, FFWP_HIGH, FFWP_ATHELP ; (oshow.py's ATTRACT)
ffoq_on:    db 0                ; the show is up (and not on its way out)
ffoq_leg:   db 0
ffoq_end:   db 0                ; the view stands at an end
    align 2, db 0
ffoq_at:    dw 0                ; attract's clock as it was last seen
ffoq_lit:   times FFOL_N db 0
    align 2, db 0
