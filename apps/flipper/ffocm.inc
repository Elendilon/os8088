; =============================================================================
; os8088 - apps/flipper/ffocm.inc - WHAT GOES ABOUT ON EIGHT WAYS by itself: osim.py's
; gulls and their thief, the diver, the shoal, the bottle (FLIPPER-SPEC 120.4). Places in
; 64ths of a unit, words. Included by ffoc.asm.
; =============================================================================

; ffo_sin - r14(SIN[a >> 6] CX): AX = a, 65,536 a turn -> DX. ffo_cos: the cosine. Clobbers
; AX, BX, CL not CX
ffo_cos:
    add ah, 40h                 ; (a quarter of a turn on)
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

; ffp_gull_place - OSim.gull_place(n): SI = 2 n: where its place in the round is now.
; Clobbers AX, BX, CX, DX, DI
ffp_gull_place:
    mov ax, [ffs_lap]
    or si, si
    jz .a
    add ax, [ffq + FFQ_THIRD]
    cmp si, 2
    je .a
    add ax, [ffq + FFQ_THIRD]
.a:
    mov di, ax
    mov cx, [ffo + FFO_GULLRX]
    call ffo_cos
    add dx, [ffo + FFO_GULLX]
    mov [ffs_gx + si], dx
    mov ax, di
    mov cx, [ffo + FFO_GULLRY]
    call ffo_sin
    add dx, [ffo + FFO_GULLY]
    mov [ffs_gy + si], dx
    ret

; -----------------------------------------------------------------------------
; ffo_about - an image's: one gull moves, and the diver or the shoal (every eighth step
; each); and the bottle. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_about:
..@ffo_t_about0:
    mov ax, [ffq + FFQ_LAP]
    add [ffs_lap], ax
    mov si, [ffs_beat]
    lea ax, [si + 1]
    cmp al, 3
    jb .b
    xor ax, ax
.b:
    mov [ffs_beat], ax
    push si
    call ffp_gull_moves
    pop si
    shl si, 1
    call ffo_gulls_line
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

; -----------------------------------------------------------------------------
; ffp_gull_moves - OSim.gull_moves(n): SI = n. Clobbers all but DS
; -----------------------------------------------------------------------------
ffp_gull_moves:
    mov bx, [ffs_th]
    or bx, bx
    jz .place
    cmp si, [ffs_thn]
    je .thief
.place:
    shl si, 1
    jmp ffp_gull_place
.thief:
    cmp word [ffs_state], FFST_HOLD ; (its clock stands with the rest: as the state is NOW)
    jne .go
    cmp word [ffs_hold], FFOH_SHUT
    je .go
    ret
.go:
    shl si, 1
    inc word [ffs_thk]
    mov cx, [ffs_thk]           ; CX = its moves so far
    cmp bl, FFOT_FLIES
    je .flies
    ja .home
    cmp cx, [ffq + FFQ_GO]
    jae .there
    mov ax, [ffs_hx]
    add [ffs_gx + si], ax
    mov ax, [ffs_hy]
    add [ffs_gy + si], ax
    ret
.there:
    mov ax, [ffo + FFO_PIER]
    mov [ffs_gx + si], ax
    mov ax, [ffo + FFO_PIER + 2]
    mov [ffs_gy + si], ax
    mov word [ffs_th], FFOT_FLIES
    mov word [ffs_thk], 0
    ret
.flies:
    cmp cx, [ffq + FFQ_FLY]
    ja .away
    mov ax, cx
    mul word [ffq + FFQ_FLY_X]
    neg ax
    add ax, [ffo + FFO_PIER]
    mov [ffs_gx + si], ax
    mov ax, cx
    mul word [ffq + FFQ_FLY_B]
    push cx
    mov cx, [ffq + FFQ_FLY_RB]
    call ffo_sin
    pop ax
    mov di, dx
    mul word [ffq + FFQ_FLY_A]
    mov cx, [ffq + FFQ_FLY_RA]
    call ffo_sin
    sub di, dx
    add di, [ffo + FFO_PIER + 2]
    mov [ffs_gy + si], di
    ret
.away:
    mov ax, [ffo + FFO_OFF]
    mov [ffs_hx], ax
    mov [ffs_gx + si], ax
    mov ax, [ffo + FFO_OFF + 2]
    mov [ffs_hy], ax
    mov [ffs_gy + si], ax
    FP_EMIT FFEV_AWAY
; ffo_thome - it goes home; and when the next is. Clobbers AX
ffo_thome:
    mov word [ffs_th], FFOT_HOME
    mov word [ffs_thk], 0
    mov ax, [ffq + FFQ_THIEF_T]
    mov [ffs_thief_t], ax
    ret
ffp_gull_moves.home:            ; so much of the way to where it should be
    push cx
    call ffp_gull_place
    pop ax
    cmp ax, [ffq + FFQ_HOME]
    jb .on
    mov word [ffs_th], FFOT_NONE
    ret
.on:
    mul word [ffq + FFQ_HOME_R]
    mov cx, ax                  ; CX = f, 32,768 the whole
    lea bx, [ffs_gx + si]
    mov di, [ffs_hx]
    call .part
    lea bx, [ffs_gy + si]
    mov di, [ffs_hy]
.part:
    mov ax, [bx]
    sub ax, di
    imul cx
    shl ax, 1
    rcl dx, 1
    add dx, di
    mov [bx], dx
    ret

; ffp_steal - OSim.steal(): the gull nearest the pier goes for an ice cream. Clobbers all
; but DS
ffp_steal:
    mov cx, 7FFFh
    xor si, si
.g:
    mov ax, [ffs_gx + si]
    sub ax, [ffo + FFO_PIER]
    FP_ABS
    mov bx, ax
    mov ax, [ffs_gy + si]
    sub ax, [ffo + FFO_PIER + 2]
    FP_ABS
    add ax, bx
    cmp ax, cx
    jge .n
    mov cx, ax
    mov di, si
.n:
    inc si
    inc si
    cmp si, 6
    jb .g
    mov ax, [ffo + FFO_PIER]    ; (a move of the way there, until it is there)
    sub ax, [ffs_gx + di]
    imul word [ffq + FFQ_GO_R]
    FO_R16
    mov [ffs_hx], ax
    mov ax, [ffo + FFO_PIER + 2]
    sub ax, [ffs_gy + di]
    imul word [ffq + FFQ_GO_R]
    FO_R16
    mov [ffs_hy], ax
    shr di, 1
    mov [ffs_thn], di
    mov word [ffs_th], FFOT_GOES
    mov word [ffs_thk], 0
    mov ax, di
    FP_EMIT FFEV_STEAL, al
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
