; =============================================================================
; tools/bootrec/brboot.asm - the freeze recorder's boot sector (SPEC.md 127.6)
;
; Loads tools/bootrec/bootrec.asm (BOOTREC.SYS) to the top of
; conventional memory, takes MON_KB off int 12h so the kernel's heap stays
; under it, and jumps to it. One sector an int 13h and nothing patched, for
; tests/bootdiag/bdboot.asm's reasons: this must not depend on what it is
; there to look at. tools/os88bootrec.py stamps br_secs and br_tab (its sectors, one
; LBA each: a packed disk has no run long enough) and keeps
; the volume's own BPB; the disk's ORIGINAL boot sector travels inside the
; recorder, which enters it at 0000:7C00 exactly as the BIOS would have.
; =============================================================================
cpu 8086
bits 16
org 0x7C00
%ifndef MON_KB
%error "MON_KB is bootrec.asm's; tools/os88bootrec.py passes it"
%endif
    jmp short entry
    nop
    times 24 - ($ - $$) db 0
bpb_spt:   dw 0                 ; +24
bpb_heads: dw 0                 ; +26
    times 62 - ($ - $$) db 0
entry:
    cli
    xor ax, ax
    mov ds, ax
    mov ss, ax
    mov sp, 0x7C00
    sti
    cld
    cmp dl, 3                   ; boot.asm's own rule: a ROM that leaves junk
    jbe .dl                     ; in DL means A: (SPEC.md 2.9.11)
    xor dl, dl
.dl:
    mov [drive], dl
    mov si, msg
    call puts
    int 0x12
    sub ax, MON_KB
    mov [0x0413], ax            ; int 12h answers this from here on
    mov cl, 6
    shl ax, cl
    mov [dest], ax
    mov [seg0], ax
    mov di, br_tab
    xor ah, ah
    int 0x13
.next:
    mov si, 5                   ; attempts a sector
.try:
    mov ax, [di]
    xor dx, dx
    div word [bpb_spt]
    inc dx
    mov cl, dl
    xor dx, dx
    div word [bpb_heads]
    mov ch, al
    mov dh, dl
    mov dl, [drive]
    mov es, [dest]
    xor bx, bx
    mov ax, 0x0201
    int 0x13
    jnc .ok
    push ax
    xor ah, ah
    int 0x13
    pop ax
    dec si
    jnz .try
    mov si, err                 ; the status, as two characters '@'..'O'
    mov cl, 4
    mov al, ah
    shr al, cl
    or al, 0x40
    mov [err.st], al
    and ah, 0x0F
    or ah, 0x40
    mov [err.st+1], ah
    call puts
.stop:
    jmp short .stop
.ok:
    mov si, dot
    call puts
    add word [dest], 0x20
    inc di
    inc di
    dec word [br_secs]
    jnz .next
    mov dl, [drive]
    push word [seg0]
    xor ax, ax
    push ax
    retf
puts:
    lodsb
    or al, al
    jz .r
    mov ah, 0x0E
    mov bx, 7
    int 0x10
    jmp short puts
.r: ret
msg:   db 13, 10, 'os8088 boot recorder ', 0
dot:   db '.', 0
err:   db ' DISK READ FAILED, STATUS '
.st:   db '??', 0
drive: db 0
dest:  dw 0
seg0:  dw 0
    times 376 - ($ - $$) db 0
br_stamp:  dd 0                 ; +376 this disk's own number: the recorder
                                ; writes its report on no other
br_secs:   dw 0                 ; +380 stamped by tools/os88bootrec.py
br_tab:    times 64 dw 0        ; +382
    times 510 - ($ - $$) db 0
    dw 0xAA55
