; =============================================================================
; os8088 - apps/flipper/ffdiff.asm - a module made of another one (FLIPPER-SPEC 126.16)
;
; It is in no module and not in the spine: tools/ffcode.py puts it before the lists it reads, in the
; Hercules's stream, and ffcode.inc's fpc_unpack calls it there, FAR, once. So it runs wherever it
; stands: no word of it is an address.
;
;   ES:DX = the module there is, 512 bytes or more from ES:0     ES:BX = this code, and behind it
;   CX    = the new one's room, from ES:0                        the lists (tools/ffcode.py has them)
;   -> CF = 0, DI = the bytes made; CF = 1: the lists want more room. Keeps DS, ES, BP
; =============================================================================
    cpu 8086
    bits 16
    org 0

fd_there:                       ; STKBALANCE-OK: `.out` drops all that is pushed behind BP, by BP
    push ds
    push es
    pop ds
    push bp
    mov bp, sp
    push cx                     ; [bp - 2] = the room
    push dx                     ; [bp - 4] = where C is
    add bx, fd_end - fd_there
    mov si, bx
    lodsw
    add ax, bx
    push ax                     ; [bp - 6] = the blocks
    lodsw
    add ax, bx
    push ax                     ; [bp - 8] = the places
    push ax                     ; [bp - 10] = how far a block has moved
    push ax                     ; [bp - 12] = what the next place is
    lodsw
    push ax                     ; [bp - 14] = how many addresses
    ; ES:0, a word for each 256 addresses: the last shift there that may be theirs
    xor di, di
    mov dx, 0FFh
    mov cx, 255
.page:
    cmp dx, [si + 4]
    jb .last
    add si, 4
    jmp short .page
.last:
    mov ax, si
    stosw
    inc dh
    loop .page
.end:
    add si, 4                   ; (0FFFFh ends the shifts)
    cmp word [si - 4], 0FFFFh
    jne .end
    dec si
    dec si
    pop cx
    mov di, [bp - 4]
.address:                       ; EVERY ADDRESS TOLD ANEW, where it stands in C
    lodsb
    xor ah, ah
    add di, ax
    cmp al, 255
    je .address
    mov ax, [di]
    mov bl, ah                  ; (.moved, here: there are many)
    xor bh, bh
    shl bx, 1
    mov bx, [bx]
.a0:
    cmp ax, [bx]
    jae .a1
    sub bx, 4
    jmp short .a0
.a1:
    add ax, [bx + 2]
    stosw
    loop .address
    mov si, [bp - 8]            ; ...and where a call goes: the place, for now
    mov di, [bp - 4]
.call:
    call .next
    add di, ax
    cmp cl, 1
    jb .made
    ja .other
    mov ax, [di]
    add ax, di
    sub ax, [bp - 4]
    inc ax
    inc ax
    call .moved
    stosw
    jmp short .call
.other:
    cmp cl, 3
    je .call
    lodsb
    inc di
    jmp short .call
.made:
    xor di, di
    mov dx, [bp - 4]            ; DX = the next place,
    mov bx, dx                  ; BX = C, read so far,
    mov si, [bp - 6]            ; SI = the blocks
    call .find
.block:
    call .count
    call .copy                  ; what is new
    jc .out
    call .count
    add bx, cx
    call .count
    jcxz .all
    mov ax, di
    sub ax, bx
    mov [bp - 10], ax
    xchg si, bx
    call .copy                  ; ...and C's
    xchg si, bx
    jc .out
.place:
    cmp dx, bx
    jae .block
    push si
    push di
    mov di, dx
    add di, [bp - 10]
    inc dx
    cmp byte [bp - 12], 1
    jne .byte
    inc dx
    lea ax, [di + 2]            ; a call's: from here
    sub [di], ax
    jmp short .on
.byte:
    mov si, [bp - 8]
    lodsb
    mov [bp - 8], si
    stosb
.on:
    pop di
    pop si
    call .find
    jmp short .place
.all:                           ; (CF = 0)
    clc
.out:
    mov sp, bp
    pop bp
    pop ds
    retf

.moved:                         ; AX = an address of C's: the new module's
    mov bl, ah
    xor bh, bh
    shl bx, 1
    mov bx, [bx]
.m:
    cmp ax, [bx]
    jae .m1
    sub bx, 4
    jmp short .m
.m1:
    add ax, [bx + 2]
    ret

.find:                          ; the next place
    push si
    mov si, [bp - 8]
.f:
    call .next
    add dx, ax
    cmp cl, 3
    je .f
    mov [bp - 8], si
    mov [bp - 12], cl
    pop si
    ret

.next:                          ; AX = how far on it is, CL = what
    lodsb
    mov cl, al
    and cl, 3
    xor ah, ah
    shr al, 1
    shr al, 1
    ret

.count:                         ; CX = a count
    lodsb
    xor ah, ah
    cmp al, 0E0h
    jb .c
    and al, 1Fh
    xchg al, ah
    lodsb
.c:
    xchg ax, cx
    ret

.copy:                          ; CX bytes to where the module is made, if it has the room
    mov ax, di
    add ax, cx
    jc .cr
    cmp [bp - 2], ax
    jb .cr
    shr cx, 1
    rep movsw
    adc cx, cx
    rep movsb                   ; (CF = 0)
.cr:
    ret
fd_end:
