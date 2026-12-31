; =============================================================================
; os8088 - apps/flipper/ffocm.inc - WHAT GOES ABOUT ON EIGHT WAYS by itself: osim.py's
; gulls, the diver, the shoal, the bottle (FLIPPER-SPEC 120.4, 126). NO GULL IS A THIEF: they share
; their colours on a VGA and one cannot leave the others (osim.py THIEVES). Places in
; 64ths of a unit, words. Included by ffoc.asm.
; =============================================================================

; ffo_sin - r14(SIN[a >> 6] CX): AX = a, 65,536 a turn -> DX. Clobbers AX, BX
ffo_sin:
    mov bl, ah                  ; the entry: a >> 6, a word each
    mov bh, 0
    shl bx, 1
    shl bx, 1
    rol al, 1
    rol al, 1
    and al, 3
    or bl, al
    shl bx, 1
    add bx, [ffe_l + FFL_TRIG]
    mov ax, [bx + FFG_SIN]
    imul cx
    FP_R14D
    ret

; ffp_gull_place - OSim.gull_place(n), of all three: each a third of the twelve places behind the
; last. Clobbers AX, BX, CL, SI
ffp_gull_place:
    mov bx, [ffs_lap]
    xor si, si
.g:
    push bx
    shl bx, 1                   ; (a place is two words of FFO_GULLP, read where the chunk is)
    shl bx, 1
    add bx, [ffe_l + FFL_PROPS]
    mov ax, [bx + FFO_GULLP]
    mov [ffs_gx + si], ax
    mov ax, [bx + FFO_GULLP + 2]
    mov [ffs_gy + si], ax
    call ffo_gulls_line
    pop bx
    add bx, byte 4
    cmp bx, byte 12
    jb .n
    sub bx, byte 12
.n:
    inc si
    inc si
    cmp si, byte 6
    jb .g
    ret

; -----------------------------------------------------------------------------
; ffo_about - an image's: the gulls hop when it is time (OSim.gulls_hop), the diver or the shoal
; moves (every eighth step each); and the bottle. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_about:
..@ffo_t_about0:
    mov ax, [ffs_beat]
    cmp word [ffs_rush], 0      ; (one was hit: they go quicker)
    je .beat
    dec word [ffs_rush]
    cmp ax, [ffq + FFQ_HOP_Q]
    jbe .beat
    mov ax, [ffq + FFQ_HOP_Q]
.beat:
    dec ax
    mov [ffs_beat], ax
    jnz .hopped
    mov ax, [ffq + FFQ_HOP]
    mov [ffs_beat], ax
    mov ax, [ffs_lap]
    inc ax
    cmp al, 12
    jb .lap
    xor ax, ax
.lap:
    mov [ffs_lap], ax
    call ffp_gull_place
.hopped:
    test byte [ffs_t], 4
    jz .fish
    call ffp_diver_moves
    jmp short .bot
.fish:
    cmp word [ffs_shk], 0
    je .bot
    cmp byte [ffo_still], 0
    jne .bot
    call ffp_shoal_moves
.bot:                           ; bottle_moves: the way the current goes, and past either
    mov ax, [ffs_botx]          ; edge it is gone
    or ax, ax
    jz .r
    cmp byte [ffo_still], 0
    jne .r
    mov dx, [ffq + FFQ_BOTTLE_V]
    cmp word [ffs_side], 0
    jg .bs
    neg dx
.bs:
    add ax, dx
    cmp ax, 56 * 64
    jl .gone
    cmp ax, 264 * 64
    jle .bk
.gone:
    xor ax, ax
.bk:
    mov [ffs_botx], ax
.r:
..@ffo_t_about1:
    ret

; ffp_diver_moves - OSim.diver_moves(). Clobbers AX, BX, SI
ffp_diver_moves:
    mov ax, [ffs_divek]
    inc ax
    mov si, [ffs_divel]
    cmp ax, [ffq + FFQ_DIVE_N]
    jae .leg
    mov [ffs_divek], ax
    shl si, 1
    shl si, 1
    FO_K
    mov ax, [bx + si + FFQ_DIVE]
    add [ffs_dvx], ax
    mov ax, [bx + si + FFQ_DIVE + 2]
    add [ffs_dvy], ax
    ret
.leg:
    mov word [ffs_divek], 0
    inc si
    cmp si, 6
    jb .l
    xor si, si
.l:
    mov [ffs_divel], si
    shl si, 1
    shl si, 1
    add si, [ffe_l + FFL_PROPS]
    mov ax, [si + FFO_DIVEP]
    mov [ffs_dvx], ax
    mov ax, [si + FFO_DIVEP + 2]
    mov [ffs_dvy], ax
    ret

; ffp_shoal_moves - OSim.shoal_moves(). Clobbers all but DS, SI, DI, BP
ffp_shoal_moves:
    mov cx, [ffs_shk]
    inc cx                      ; CX = k
    mov ax, [ffq + FFQ_STAY]
    sub ax, cx
    jae .in
    mov word [ffs_shk], 0
    mov ax, [ffq + FFQ_SHOAL_NOT]
    mov [ffs_shoal_t], ax
    ret
.in:
    mov [ffs_shk], cx
    cmp ax, cx
    jbe .q
    mov ax, cx
.q:
    sub ax, [ffq + FFQ_REACH]   ; how much of the way out, or in, there is still to go
    neg ax
    mov bx, [ffq + FFQ_SHOAL_X]
    jle .x
    mul al                      ; (REACH is under 256)
    mul word [ffq + FFQ_REACH_K]
    mov al, ah
    mov ah, dl
    add bx, ax
.x:
    cmp word [ffs_shd], 0
    jne .r
    neg bx
.r:
    add bx, 160 * 64
    mov [ffs_shx], bx
    mov ax, cx
    mul word [ffq + FFQ_SWAY]
    mov cx, [ffq + FFQ_SWAY_R]
    call ffo_sin
    add dx, [ffq + FFQ_SHOAL_Y]
    mov [ffs_shy], dx
    ret

; ffp_shoal_met - OSim.shoal_met() -> CF = 1: the ball is in it, and it is more than half way
; out. Clobbers AX, BX, CX, DX, SI
ffp_shoal_met:
    mov cx, [ffq + FFQ_REACH]
    shr cx, 1
    mov ax, [ffs_shk]
    cmp ax, cx
    jbe .no
    add ax, cx
    cmp ax, [ffq + FFQ_STAY]
    jae .no
    FO_64 ffs_y
    sub ax, [ffs_shy]
    FP_ABS
    cmp ax, 22 * 64
    jae .no
    mov cl, 6
    shr ax, cl
    shl ax, 1
    mov si, ax
    FO_64 ffs_x
    sub ax, [ffs_shx]
    FP_ABS
    FO_K
    cmp ax, [bx + si + FFQ_SHOAL_W] ; (CF = 1: under it)
    ret
.no:
    clc
    ret
