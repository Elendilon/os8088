; =============================================================================
; os8088 - apps/flipper/ffshow.inc - what the tables' shows do alike (640K, ESCAPEMENT, EIGHT WAYS):
; source, as macros, for a table's own code. Each names its words; the labels are the
; including proc's own.
; =============================================================================
; FSW_DRAW page, over, least - FFTH_PAGE for a table that draws its displays itself. A TURN WHETHER
; THERE IS TIME OR NOT is of FFE_OWNLEAST counts: 33k clocks when the image has none, and it
; was late. Here it is one thing's worth, `least`, and not begun where the sync is nearer
; than that - twice at most (FLIPPER-SPEC 115.5). [over] counts them
%macro FSW_DRAW 3
    cmp word [ffe_dleft], FFE_OWNLEAST
    jne .turn
    call ffe_wnow
    jc .turn
    mov dx, [ffe_k + FFK_REFP]
    test byte [ffe_set], FFS_RATE2
    jnz .one
    shl dx, 1
.one:
    sub dx, %3 + 800
    cmp ax, dx
    jbe .fits
    inc byte [%2]
    cmp byte [%2], 3
    jae .turn
    mov al, 1                   ; (there is more to do)
    ret
.fits:
    mov word [ffe_dleft], %3
.turn:
    mov byte [%2], 0
    mov al, [%1]
    jmp ffg_run
%endmacro

; FSW_ENDS since, beat, pages - THE GAME IS OVER, so many steps ago: AL = the page of three, four seconds each,
; round - the new best ([beat] 1), the score, the best; with no new one it begins at the second -
; and `ret`. Clobbers AX, BX, CX, DX
%macro FSW_ENDS 3
    mov cx, [ffe_rate]
    shl cx, 1
    shl cx, 1
    mov ax, %1
    xor dx, dx
    div cx                      ; AX = which four seconds it is
    mov cl, 2
    add cl, [%2]
    div cl
    mov al, ah                  ; AL = its place in the round
    add al, 3
    sub al, cl
    mov bx, %3
    xlatb
    ret
%endmacro
; FSW_TOLINE - DI = the line that has the camera's rule go to line AX ([ffe_camh]), whichever
; side of it the view is. BX = the card's FFC_DESC. Clobbers AX, CX
%macro FSW_TOLINE 0
    mov cx, [bx + FFP_ROWL]
    dec cx
    not cx
    and ax, cx
    mov di, [bx + FFP_ZT]
    cmp ax, [ffe_cam]
    jle .z
    mov di, [bx + FFP_ZB]
.z:
    add di, ax
%endmacro

; FSW_BLINK clock - AX = steps gone by -> CX: [clock] goes on with them, and [ffg_lit] turns
; over every 0.164 s of them. Clobbers AX, BX, DX
%macro FSW_BLINK 1
    push ax
    mov ax, 21
    mul word [ffe_rate]
    mov cl, 7                   ; (/ 128)
    shr ax, cl
    pop cx
    mov bx, [%1]
    add bx, cx
    cmp bx, ax
    jb .b1
    xor byte [ffg_lit], 1
    sub bx, ax
    cmp bx, ax
    jb .b1
    xor bx, bx
.b1:
    mov [%1], bx
%endmacro

; FSW_CLOCK at, no - ATTRACT, an image: [at] = its clock as it was last seen, jumping
; to `no` when it has not gone on (a pause); ...
%macro FSW_CLOCK 2
    mov ax, [ffa_at]            ; (once a frame, and not in a pause)
    cmp ax, [%1]
    je %2
    mov [%1], ax
    mov ax, [ffq + FFQ_STEPS]
    add [ffs_t], ax
%endmacro
; FSW_LEG end, leg, legs, look, no - ...and the view has just come to an end: AL = the next
; leg of so many, to `look`; else to `no`. [end] = 1 while it stands at one
%macro FSW_LEG 5
    mov bx, [ffe_l + FFL_DESC]
    mov ax, [ffe_cam]
    xor cx, cx
    cmp ax, [bx + FFP_TOP]
    je .e
    cmp ax, [bx + FFP_MAXLINE]
    jne .n
.e:
    inc cx
.n:
    mov al, cl
    xchg al, [%1]
    cmp al, cl
    jae %5                      ; (it stood there, or it is on its way)
    mov al, [%2]
    inc ax
    cmp al, %3
    jb %4
    xor al, al
    jmp %4
%endmacro
; FSW_BEGIN new, on, end - attract begins: `new`, and the last game's score kept (the window
; says it, LAST, when the table is left from here). AL = 0, the first leg
%macro FSW_BEGIN 3
    push word [ffs_score]
    push word [ffs_score + 2]
    call %1
    pop word [ffs_score + 2]
    pop word [ffs_score]
    mov byte [%2], 1
    mov byte [%3], 1            ; (the end it may stand on is no leg's yet)
    xor al, al
%endmacro
; FSW_TARGET new, on, wait - a game was asked for: `new`, once, so many images before it. AX
; = the line it begins at. Keeps BX, SI
%macro FSW_TARGET 3
    cmp byte [%2], 0
    je .at
    mov byte [%2], 0
    push bx
    push si                     ; (the camera's speeds: ffa_target)
    call %1
    pop si
    pop bx
    mov byte [ffa_wait], %3
.at:
    mov ax, [ffo + FFO_WAIT + 5] ; (y, whole units)
    ret
%endmacro
