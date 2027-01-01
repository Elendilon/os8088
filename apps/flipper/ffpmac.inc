; =============================================================================
; os8088 - apps/flipper/ffpmac.inc - THE PHYSICS' MACROS (FLIPPER-SPEC 84): what a
; step has in line and not in a call, for the engine's own (ffphys.inc) and for
; every table's. Moved out of ffphys.inc whole.
; =============================================================================
; a video verb: BX = the module's data, a far call through the vector FFE_INIT
; built (FLIPPER-SPEC 5.2). One crossing; never inside a loop
%macro FFE_VCALL 1
    mov bx, [ffe_l + FFL_VDS]
    call far [ffe_vv + 4 * (%1)]
%endmacro
; DX:AX = %1 x %2 + %3 x %4, signed words (%2 and %4 not AX or DX). Clobbers
; SI, DI
%macro FP_DOT 4
    mov ax, %1
    imul %2
    mov si, ax
    mov di, dx
    mov ax, %3
    imul %4
    add ax, si
    adc dx, di
%endmacro
; DX:AX = %1 x %2 - %3 x %4
%macro FP_DOTS 4
    mov ax, %3
    imul %4
    mov si, ax
    mov di, dx
    mov ax, %1
    imul %2
    sub ax, si
    sbb dx, di
%endmacro
; AX = |AX|, DX its sign (0 or -1)
%macro FP_ABS 0
    cwd
    xor ax, dx
    sub ax, dx
%endmacro
; FP_SIZE - AX = the model's measure of the speed (SI, DI): the greater size and
; 3/8 of the lesser. Clobbers BX, DX
%macro FP_SIZE 0
    mov ax, si
    FP_ABS
    mov bx, ax
    mov ax, di
    FP_ABS
    cmp ax, bx
    ja %%m
    xchg ax, bx
%%m:
    mov dx, bx
    shl dx, 1
    add dx, bx
    shr dx, 1
    shr dx, 1
    shr dx, 1
    add ax, dx
%endmacro
; an event: code, argument in AL (or none)
%macro FP_EMIT 1-2 0
 %ifnidni %2, al
    mov al, %2
 %endif
    mov ah, %1
    call ffp_emit
%endmacro
; (v + 8192) >> 14 of DX:AX -> DX, inline (ffp_r14 without its call). The half is
; v's bit 13, which the third shift puts in the carry: (v + 8192) >> 14 is
; (v >> 14) + that bit, so nothing is added first (FLIPPER-SPEC 118.4: a byte
; less, and on an 8088 a byte is four clocks). AX is not kept
%macro FP_R14D 0
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    adc dx, 0
%endmacro
; A FLIPPER'S FRAME, for the engine's kind and a table's own (ffphys.inc, fffin.inc): the
; ball from the pivot, BP = rx and DI = ry, turned by its angle, BX = c and CX = s ->
; DX = u = r14(rx c + ry s), along it, and DI = wv = r14(ry c - rx s), across it.
; Clobbers AX, SI
%macro FP_ALONG 0
    mov ax, bp
    imul cx
    push dx
    mov si, ax
    mov ax, di
    imul bx
    sub ax, si
    pop si
    sbb dx, si
    FP_R14D
    push dx
    mov ax, bp
    imul bx
    push dx
    mov si, ax
    mov ax, di
    imul cx
    add ax, si
    pop si
    adc dx, si
    FP_R14D
    pop di
%endmacro
; DX = r14(BX x BP + CX x DI): a speed onto a normal. Clobbers AX, SI
%macro FP_ONTO 0
    mov ax, bx
    imul bp
    push dx
    mov si, ax
    mov ax, cx
    imul di
    add ax, si
    pop si
    adc dx, si
    FP_R14D
%endmacro
; the ball put DX along the normal BP, DI. Clobbers AX, CX, DX
%macro FP_PUTOFF 0
    mov cx, dx
    mov ax, dx
    imul bp
    FP_R14D
    mov ax, dx
    cwd
    add [ffs_x], ax
    adc [ffs_x + 2], dx
    mov ax, cx
    imul di
    FP_R14D
    mov ax, dx
    cwd
    add [ffs_y], ax
    adc [ffs_y + 2], dx
%endmacro
; the model's shr(v, n): AX / 2^CL toward zero
%macro FP_SHRZ 0
    or ax, ax
    jns %%p
    neg ax
    shr ax, cl
    neg ax
    jmp short %%d
%%p:
    shr ax, cl
%%d:
%endmacro
; -----------------------------------------------------------------------------
; FP_ROWS - a row against the map's rows, which are the table's height's (FLIPPER-
; SPEC 110): a constant, for the hot path, that ffp_setup writes into the place this
; notes. The number here is Event Horizon's
; -----------------------------------------------------------------------------
%assign ffp_nrw_ 0
%macro FP_ROWS 1
    cmp %1, strict word 300
..@ffp_rw_%[ffp_nrw_] equ $ - 2
 %assign ffp_nrw_ ffp_nrw_ + 1
%endmacro
; -----------------------------------------------------------------------------
; FP_MFAST name, start, half - THE MOVE'S USUAL CASE, in registers: SI = dx, DI
; = dy, the floor (level 0). The ball goes to the new place and CF = 0 when that
; place is a FREE cell that neither the plunger gate's patch nor the drop bank
; can be on; else nothing is changed, CF = 1 and ffp_move does the whole of it.
; The start is kept at `start` (8 bytes) either way. What it leaves is what
; ffp_move leaves on its free path: the place, [ffp_clean], [ffp_ckey] - and,
; with CF = 0, AX = that cell and BP = the ball's line in whole units (y >> 8),
; so that the step's next tests read neither back (FLIPPER-SPEC 118.4).
;
; Ancestor: ffp_move's own front, ffp_cell and ffp_take (E2), which made this
; trip through memory - 24 words read or written where this has 16, and a
; multiply where this has ffp_rowt. Measured, CGA: the move 1,977 clocks ->
; see FLIPPER-SPEC 12.5.
; -----------------------------------------------------------------------------
%macro FP_MFAST 3
%%byj:                          ; (a short jump's reach from the two tests of y)
    jmp %%by
%1:
    mov ax, di
    cwd
    mov bx, [ffs_y]
    mov cx, [ffs_y + 2]
    mov [%2 + 4], bx
    mov [%2 + 6], cx
    add ax, bx
    adc dx, cx
    mov [ffs_y], ax
    mov [ffs_y + 2], dx
    cmp dx, 3
    ja %%byj
    mov bl, ah
    mov bh, dl
    mov bp, bx                  ; (the ball's line, whole units: the caller's)
    shl bx, 1
    and bl, 0FCh
    and ax, 1FFh
    mov di, [ffp_rowt + bx]
    cmp ax, [ffp_rowt + bx + 2]
    jb %%r
    inc di
%%r:
    FP_ROWS di
    jae %%byj
    mov ax, si
    cwd
    mov bx, [ffs_x]
    mov cx, [ffs_x + 2]
    mov [%2], bx
    mov [%2 + 2], cx
    add ax, bx
    adc dx, cx
    mov [ffs_x], ax
    mov [ffs_x + 2], dx
    or dh, dh
    jnz %%bx
    mov al, ah
    mov ah, dl
    shr ax, 1
    cmp ax, 160
    jae %%bx
    mov si, ax
    mov bx, di
    shl bx, 1
    mov bx, [ffp_r160 + bx]
    add bx, si
    mov es, [ffe_l + FFL_MAP0]
    cmp byte [es:bx], 0
    jne %%hit
    test byte [ffp_rowf + di], 3
    jnz %%sp
%%free:
    mov ax, si                  ; the regions' cell: (row >> 1, column >> 1)
    shr ax, 1
    mov bx, di
    shr bx, 1
    or ah, bl                   ; (AH was 0: CF = 0 from here)
    mov [ffp_ckey], ax
    mov byte [ffp_clean], 1
    ret
%%sp:                           ; a row the gate's patch or the bank is on
    test byte [ffp_rowf + di], 1 ; (columns [ffp_sg0] to [ffp_sg1] of the gate's
    jz %%sp2                    ; rows, and up to [ffp_sb1] of the bank's: the
    cmp si, [ffp_sg0]           ; table keeps them, and may move them)
    jb %%sp2
    cmp si, [ffp_sg1]
    jb %%bx
%%sp2:
    test byte [ffp_rowf + di], 2
    jz %%free
    cmp si, [ffp_sb1]
    jae %%free
%%bx:
    mov ax, [%2]
    mov [ffs_x], ax
    mov ax, [%2 + 2]
    mov [ffs_x + 2], ax
    jmp short %%by2
%%by:
    mov ax, [ffs_x]
    mov [%2], ax
    mov ax, [ffs_x + 2]
    mov [%2 + 2], ax
%%by2:
    mov ax, [%2 + 4]
    mov [ffs_y], ax
    mov ax, [%2 + 6]
    mov [ffs_y + 2], ax
    mov al, 1                   ; CF = 1, ZF = 0: ffp_move's to do
    or al, al
    stc
    ret
%%hit:                          ; SOLID, and the map's own cell (no patch can
    mov al, [es:bx]             ; be the reason): straight to the bounce,
    mov ah, %3                  ; with no second look. It answers CF = 1, ZF = 1:
    mov [ffp_half], ah
    mov bx, %2                  ; the move is made
    jmp ffp_mhit
%endmacro
