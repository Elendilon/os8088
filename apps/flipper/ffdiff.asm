; =============================================================================
; os8088 - apps/flipper/ffdiff.asm - a module made of another one (FLIPPER-SPEC 126.16)
;
; It is in no module and not in the spine: tools/ffcode.py puts it before the lists it reads, in the
; Hercules's stream, and ffcode.inc's fpc_unpack calls it there, FAR, once. So it runs wherever it
; stands: no word of it is an address.
;
;   ES:DX = the module there is     ES:BX = this code, and behind it the lists
;   CX    = the new one's room, from ES:0
;   -> CF = 0, DI = the bytes made; CF = 1: the lists want more room. Keeps DS, ES, BP
; =============================================================================
    cpu 8086
    bits 16
    org 0

fd_there:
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
    add bx, ax                  ; BX = the blocks
    lodsw
    push ax                     ; [bp - 6] = half the shifts' bytes, a power of two
    push si                     ; [bp - 8] = the shifts
    add si, ax
    add si, ax
    push si                     ; [bp - 10] = the places
    sub sp, 4                   ; [bp - 12] = how far a block has moved; [bp - 14] = what the next place is
    xor di, di
    mov ax, dx                  ; DX = the next place, AX = C, read so far
    xchg bx, ax
    xchg si, ax                 ; SI = the blocks, BX = C
    call .next
.block:
    call .count
    call .copy                  ; what is new
    jc .out
    call .count
    add bx, cx
    call .count
    jcxz .end
    mov ax, di
    sub ax, bx
    mov [bp - 12], ax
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
    add di, [bp - 12]
    mov al, [bp - 14]
    cmp al, 1
    ja .byte
    mov ax, [di]
    pushf
    jne .abs
    add ax, dx                  ; a call's: where it goes, in C
    sub ax, [bp - 4]
    inc ax
    inc ax
.abs:
    mov si, [bp - 8]
    mov cx, [bp - 6]
.half:
    add si, cx
    cmp ax, [si]
    jae .up
    sub si, cx
.up:
    shr cx, 1
    cmp cl, 2
    jne .half
    add ax, [si + 2]
    popf
    jne .put
    sub ax, di                  ; ...and from here
    dec ax
    dec ax
.put:
    stosw
    inc dx
    jmp short .on
.byte:
    mov si, [bp - 10]
    lodsb
    mov [bp - 10], si
    stosb
.on:
    inc dx
    pop di
    pop si
    call .next
    jmp short .place
.end:
    clc
.out:
    mov sp, bp
    pop bp
    pop ds
    retf

.next:                          ; the next place
    push si
    mov si, [bp - 10]
.far:
    lodsb
    mov cl, al
    and cl, 3
    xor ah, ah
    shr al, 1
    shr al, 1
    add dx, ax
    cmp cl, 3
    je .far
    mov [bp - 10], si
    mov [bp - 14], cl
    pop si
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
    rep movsb
.cr:
    ret
fd_end:
