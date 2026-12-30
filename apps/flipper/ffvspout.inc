; =============================================================================
; os8088 - apps/flipper/ffvspout.inc - A STUDY, not shipped (branch spout-study):
; THE WHALE'S COLUMN, grown behind the ball that is spouted up. An image draws
; only the rows the ball's box has just left, out of a tile in VRAM by the latches,
; in three palette entries nobody has (191, 254, 255) that take turns: so the whole
; of it runs. The plate under each row is kept in RAM first. Rows under the view go
; back as they leave it; when the ball is let go the rest falls, from its top.
; =============================================================================
SP_W        equ 5               ; addresses a row
SP_RING     equ 256             ; rows of plate kept
SP_COL      equ 54              ; its tile, beside the compose buffer: PUFF's place
SP_ROWS     equ 27              ; ...three times nine lines
SP_FALL     equ 24              ; rows an image that fall when it is over
SP_FOAM     equ 1               ; (a stand-in: the plate's white)

ffv_spgo:
    test byte [ffv_spf], FFG_SPOUT
    jnz .on
    cmp byte [ffv_spon], 0
    jne .fall
    ret
.fall:
    mov ax, [ffv_spt]
    mov cx, SP_FALL
    mov bx, [ffv_spb]
    sub bx, ax
    cmp cx, bx
    jbe .f1
    mov cx, bx
.f1:
    add [ffv_spt], cx
    call ffv_spback
    mov ax, [ffv_spt]
    cmp ax, [ffv_spb]
    jb .low
    mov byte [ffv_spon], 0
    jmp .cols
.on:
    cmp byte [ffv_spon], 0
    jne .grow
    inc byte [ffv_spon]
    call ffv_sptile
    mov ax, [ffv_n + B_Y]
    add ax, [ffv_n + B_H]
    mov [ffv_spt], ax
    mov [ffv_spb], ax
.grow:
    mov ax, [ffv_n + B_Y]
    add ax, [ffv_n + B_H]
    mov cx, [ffv_spt]
    sub cx, ax
    jbe .low
    mov [ffv_spt], ax
    mov dx, [ffv_n + B_A]
..@ffv_t_sp0:
    call ffv_spkeep             ; AX = the first line, CX = rows, DX = the address across
..@ffv_t_sp1:
    call ffv_spdraw
..@ffv_t_sp2:
.low:                           ; what the view has left goes back
    mov ax, [ffv_line]
    add ax, 200
    mov cx, [ffv_spb]
    sub cx, ax
    jbe .cols
    cmp cx, SP_FALL
    jbe .l1
    mov cx, SP_FALL
.l1:
    mov ax, [ffv_spb]
    sub ax, cx
    cmp ax, [ffv_spt]
    jb .cols
    mov [ffv_spb], ax
    call ffv_spback
..@ffv_t_sp3:
.cols:                          ; the three colours, a place on
    mov al, [ffv_spp]
    inc ax
    cmp al, 3
    jb .c1
    mov al, 0
.c1:
    mov [ffv_spp], al
    mov ah, 9
    mul ah
    mov si, ffv_sprgb
    add si, ax
    mov dx, 3C8h
    mov al, 191
    out dx, al
    inc dx
%rep 3
    lodsb
    out dx, al
%endrep
    dec dx
    mov al, 254
    out dx, al
    inc dx
%rep 6
    lodsb
    out dx, al
%endrep
..@ffv_t_sp4:
    ret

; the rows AX.. (CX of them) up to the ring's end in one go, then the rest: BX = what does it
ffv_spsplit:
    mov di, ax
    and di, SP_RING - 1
    mov si, SP_RING
    sub si, di
    cmp cx, si
    jbe .one
    push ax
    push cx
    push dx
    push bx
    push si
    mov cx, si
    call bx
    pop si
    pop bx
    pop dx
    pop cx
    pop ax
    add ax, si
    sub cx, si
.one:
    jmp bx

; DI = the ring's place of line AX, SI = its place on the glass at address DX. Clobbers BX
ffv_spat:
    mov di, ax
    and di, SP_RING - 1
    push ax
    call ffv_mul80
    add ax, dx
    mov si, ax
    pop ax
    mov bx, di
    shl di, 1
    shl di, 1
    add di, bx
    add di, ffv_spring
    ret

ffv_spkeep:
    push ax
    push cx
    push dx
    mov bx, .some
    call ffv_spsplit
    pop dx
    pop cx
    pop ax
    ret
.some:
    push ds
    pop es
    mov di, ax                  ; where across, a byte a row
    and di, SP_RING - 1
    add di, ffv_spx
    push ax
    push cx
    mov al, dl
    rep stosb
    pop cx
    pop ax
    call ffv_spat
    mov bx, cx
    mov dx, 3CEh
    mov ax, 0004h
    mov ds, [ffv_vseg]
.p:
    out dx, ax
    push ax
    push si
    push di
    mov cx, bx
    mov ax, 80 - SP_W
.r:
    movsw
    movsw
    movsb
    add si, ax
    loop .r
    pop di
    pop si
    pop ax
    add di, SP_W * SP_RING
    inc ah
    cmp ah, 4
    jb .p
    push es
    pop ds
    ret

; the plate of rows AX.. (CX) back on the glass: runs of rows that stand at one place across
ffv_spback:
    jcxz .r0
    mov bx, .some
    jmp ffv_spsplit
.r0:
    ret
.some:
    mov di, ax
    and di, SP_RING - 1
    add di, ffv_spx
    push ds
    pop es
    push ax
    mov al, [di]
    mov dl, al
    xor dh, dh
    mov bx, cx
    repe scasb
    pop ax
    je .all
    inc cx
.all:
    sub bx, cx                  ; BX = the run, CX = what is left
    push ax
    push cx
    push bx
    mov cx, bx
    call .run
    pop bx
    pop cx
    pop ax
    add ax, bx
    jcxz .r0
    jmp short .some
.run:
    call ffv_spat
    xchg si, di
    mov bx, cx
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov al, 1
.p:
    out dx, al
    push ax
    push si
    push di
    mov cx, bx
    mov ax, 80 - SP_W
.r:
    movsw
    movsw
    movsb
    add di, ax
    loop .r
    pop di
    pop si
    pop ax
    add si, SP_W * SP_RING
    shl al, 1
    cmp al, 16
    jb .p
    mov al, 0Fh
    out dx, al
    ret

; rows AX.. (CX) of the column at address DX, by the latches: its middle, then its two edges
ffv_spdraw:
    push cx
    push dx
    push ax
    mov dx, 3CEh
    mov ax, 4105h
    out dx, ax
    pop ax
    pop dx
    pop bp
.more:
    push ax
    push dx
    push bp
    cmp bp, 18                  ; (what the tile has from any of its nine lines)
    jbe .fits
    mov bp, 18
.fits:
    push dx
    push ax
    xor dx, dx
    mov bx, 9
    div bx
    mov ax, dx
    call ffv_mul80
    FFV_AT add ax
    add ax, SP_COL
    mov si, ax
    pop ax
    call ffv_mul80
    pop dx
    add ax, dx
    mov di, ax
    push si
    push di
    push bp
    inc si
    inc di
    mov bx, 3
    call ffv_lcopy
    pop bp
    pop di
    pop si
    mov dx, 3C5h
    mov al, 0Eh
    out dx, al
    push si
    push di
    push bp
    mov bx, 1
    call ffv_lcopy
    pop bp
    pop di
    pop si
    mov dx, 3C5h
    mov al, 07h
    out dx, al
    add si, 4
    add di, 4
    push bp
    mov bx, 1
    call ffv_lcopy
    pop cx
    mov dx, 3C5h
    mov al, 0Fh
    out dx, al
    pop bp
    pop dx
    pop ax
    add ax, cx
    sub bp, cx
    jnz .more
    mov dx, 3CEh
    mov ax, 4005h
    out dx, ax
    ret

; its tile: 20 pixels by 27, a plane at a time
ffv_sptile:
    mov es, [ffv_vseg]
    xor bx, bx                  ; BL = the plane
.p:
    mov cl, bl
    mov al, 1
    shl al, cl
    mov dx, 3C5h
    out dx, al
    FFV_AT mov di
    add di, SP_COL
    xor bp, bp                  ; the line
.l:
    push di
    mov bh, 0
    mov si, bx                  ; the pixel across
.x:
    mov al, [ffv_spg + si]
    xor ah, ah
    add ax, bp
    push bx
    mov bl, 9
    div bl
    mov al, ah
    xor ah, ah
    mov bl, 3
    div bl
    mov bl, al
    xor bh, bh
    mov al, [ffv_spe + bx]
    cmp si, 2
    jbe .foam
    cmp si, 17
    jb .put
.foam:
    or bl, bl                   ; (an edge is foam, and runs a little)
    jz .put
    mov al, SP_FOAM
.put:
    pop bx
    stosb
    add si, 4
    cmp si, 4 * SP_W
    jb .x
    pop di
    add di, 80
    inc bp
    cmp bp, SP_ROWS
    jb .l
    inc bx
    cmp bl, 4
    jb .p
    mov dx, 3C5h
    mov al, 0Fh
    out dx, al
    ret

ffv_spg:    db 3, 0, 6, 4, 1, 7, 2, 5, 8, 3, 0, 4, 7, 1, 6, 2, 8, 5, 0, 4
ffv_spe:    db 191, 254, 255
ffv_sprgb:                      ; foam, spray, wet, by turns (6 bits a gun)
    db 63, 63, 63, 37, 55, 60, 15, 40, 52
    db 15, 40, 52, 63, 63, 63, 37, 55, 60
    db 37, 55, 60, 15, 40, 52, 63, 63, 63
ffv_spf:    dw 0
ffv_spt:    dw 0                ; its top line, and the one past its last
ffv_spb:    dw 0
ffv_spon:   db 0
ffv_spp:    db 0
ffv_spx:    times SP_RING db 0
ffv_spring: times 4 * SP_W * SP_RING db 0
