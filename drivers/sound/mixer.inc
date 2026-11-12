; Hardware mixer, SPEC.md 34.15. No IRQ/DMA/routing/filter registers here.
; Descriptors: left register, right (0=mono, FF=packed), shift, native max.
; The percentage ABI hides the chip's resolution, never its capabilities.
MIX_DSZ equ 4
mix_1335:
    db 02h,0,1,7, 0Ah,0,1,3, 06h,0,1,7, 08h,0,1,7
    times (MIX_NCHAN-4)*MIX_DSZ db 0
mix_1345:
    db 22h,0FFh,1,7, 04h,0FFh,1,7, 26h,0FFh,1,7
    db 28h,0FFh,1,7, 2Eh,0FFh,1,7, 0Ah,0,0,3
    times (MIX_NCHAN-6)*MIX_DSZ db 0
mix_1745:
    db 30h,31h,3,31, 32h,33h,3,31, 34h,35h,3,31
    db 36h,37h,3,31, 38h,39h,3,31, 3Ah,0,3,31
    db 3Bh,0,6,3, 46h,47h,4,15, 44h,45h,4,15

; --- MIX_ONCE: ATTACH-ONLY (SPEC.md 34.15.1) ------------------------------
; mix_probe runs inside the attach and never after.
; Defined as a macro and expanded HERE unless SND_SPLIT is set; SOUND.DRV
; sets it and expands MIX_ONCE past snd_keepmix, the end of what the driver
; keeps once its attach has answered, so these bytes leave the claim.
%macro MIX_ONCE 0
; Probe after the first successful DSP attach; own the base independently of
; stream tier teardown. Test two patterns so a floating/stuck bus cannot pass.
mix_probe:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    mov ax, [sbl_base]
    mov [mix_base], ax
    mov si, mix_1335
    mov bl, 1
    mov cx, 000Fh
    cmp byte [sbl_verhi], 3
    jb .test
    mov si, mix_1345
    inc bl
    mov cx, 003Fh
    cmp byte [sbl_verhi], 4
    jb .test
    mov si, mix_1745
    inc bl
    mov cx, 01FFh
.test:
    push cx
    pushf
    cli
    mov ah, [si]
    call mix_rd
    mov bh, al                  ; original register, restored even on failure
    mov cl, [si+2]
    mov al, [si+3]
    shl al, cl
    mov ch, al                  ; defined mask (left side is enough to test)
    mov al, [si+3]
    shr al, 1
    shl al, cl
    mov dl, al                  ; pattern one
    call mix_wr
    call mix_rd
    and al, ch
    cmp al, dl
    jne .bad
    mov al, dl
    xor al, ch                  ; pattern two: every defined bit changes
    mov dl, al
    call mix_wr
    call mix_rd
    and al, ch
    cmp al, dl
    jne .bad
    mov al, bh
    call mix_wr
    popf
    pop cx
    mov [mix_kind], bl
    mov [mix_mask], cx
    mov [mix_table], si
    ; Preserve the original native registers before the first user write.
    mov di, mix_orig
    mov cx, MIX_NCHAN
.save:
    cmp byte [si], 0
    je .next
    pushf
    cli
    mov ah, [si]
    call mix_rd
    mov [di], al
    cmp byte [si+1], 0
    je .saved
    cmp byte [si+1], 0FFh
    je .saved
    mov ah, [si+1]
    call mix_rd
    mov [di+1], al
.saved:
    popf
.next:
    add si, MIX_DSZ
    add di, 2
    loop .save
    or word [snd_services+DSV_CAPS], SND_CAP_MIXER
    jmp short .out
.bad:
    mov al, bh
    call mix_wr
    popf
    pop cx
    mov word [mix_base], 0
.out:
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret


; mix_restore - put back the levels SYSTEM.CFG remembers (SPEC.md 34.15.2):
; the sound row's blob is its port pin, then MIX_NCHAN left/right pairs whose
; left byte has bit 7 set once mix_set has saved it. A pair the card has no
; channel for, or a blob an older kernel cannot hand over whole, writes
; nothing. Through mix_put, so the restore itself owes SYSTEM.CFG no write.
; Clobbers AX, CX, SI (mix_probe banks them)
mix_restore:
    push es
    push ds
    pop es                      ; the blob's buffer is in OUR segment
    mov si, mix_lvbuf
    mov cx, MIX_BLOB
    xor al, al                  ; read
    call OSAPI_DRV_CFG
    cmp cx, MIX_BLOB            ; CF = 1 leaves CX = 0: nothing to restore
    jne .out
    xor ax, ax                  ; AL = the channel
.next:
    mov cx, [si+1]              ; CL = left, CH = right
    shl cl, 1                   ; CF = the saved bit
    jnc .skip
    shr cl, 1
    push ax
    call mix_put                ; refuses a channel this chip lacks
    pop ax
.skip:
    inc si
    inc si
    inc ax
    cmp al, MIX_NCHAN
    jb .next
.out:
    pop es
    ret

%endmacro
%ifndef SND_SPLIT
    MIX_ONCE
%endif
mix_info:                       ; (no mix_kind test in any verb here:
    xor ax, ax                  ; snd_pkg refuses them all without a mixer)
    mov al, [mix_kind]
    mov cx, [mix_mask]
    clc
    ret
mix_arg:
    mov ax, SNDE_MIXARG
    stc
    ret

; AL=channel -> SI=descriptor, CF. Callers bank SI.
mix_desc:
    cmp al, MIX_NCHAN
    jae mix_arg
    xor ah, ah
    mov si, ax
    shl si, 1
    shl si, 1
    add si, [mix_table]
    cmp byte [si], 0
    je mix_arg
    clc
    ret

mix_get:
    push bx
    push si
    push di
    mov di, ax                  ; channel, for the tone flag
    call mix_desc
    jc .out
    pushf
    cli
    call mix_rawget             ; AL=left raw, AH=right raw
    popf
    mov bh, ah
    mov cl, [si+2]
    shr al, cl
    and al, [si+3]
    call mix_to_pct
    mov bl, al
    mov al, bh
    mov cl, [si+2]
    shr al, cl
    and al, [si+3]              ; (packed right is already in the low nibble)
    call mix_to_pct
    mov ch, al
    mov cl, bl
    xor dx, dx
    cmp byte [si+1], 0
    je .flags
    inc dx
.flags:
    and di, 00FFh
    cmp di, 7
    jb .ok
    or dl, MIX_TONE
.ok:
    mov dh, [si+3]
    clc
.out:
    pop di
    pop si
    pop bx
    ret

; Native register images -> percentages, nearest step. AX/DX scratch.
mix_to_pct:
    mov dl, 100
    mul dl                      ; AX = AL * 100
    mov dl, [si+3]              ; DL = the native max...
    mov dh, dl
    shr dh, 1                   ; ...and half of it, to round
    add al, dh
    adc ah, 0
    div dl                      ; <= 100: it fits AL
    xor ah, ah
    ret

; mix_set - verb 9 and the volume popup: write the levels, then remember
; them for the next boot (SPEC.md 34.15.2). Same contract as mix_put
mix_set:
    push ax
    call mix_put
    jc .no
    pop ax
    jmp short mix_keep          ; (its RET is ours, AX = 0, CF = 0)
.no:
    add sp, 2                   ; the channel is not needed: AX is the
    stc                         ; refusal
    ret

; mix_keep - AL = a channel mix_put just wrote, CL/CH its percentages: into
; the sound row's blob, unless it already holds them. An unchanged pair owes
; SYSTEM.CFG nothing, and a kernel too old to hand the levels over (CX short
; of MIX_BLOB) is never written. Out AX = 0, CF = 0; all else preserved
mix_keep:
    push bx
    push cx
    push si
    push es
    push ds
    pop es                      ; the blob's buffer is in OUR segment
    cbw                         ; AL < MIX_NCHAN: AH = 0
    xchg bx, ax
    add bx, bx                  ; BX = the pair's offset past the pin
    mov si, mix_lvbuf
    push cx
    mov cx, MIX_BLOB
    xor al, al                  ; read, so the pin and the other pairs are
    call OSAPI_DRV_CFG          ; written back exactly as the kernel has them
    cmp cx, MIX_BLOB
    pop cx
    jne .out
    or cl, 80h                  ; saved
    cmp cx, [si+bx+1]
    je .out
    mov [si+bx+1], cx
    mov cx, MIX_BLOB
    mov al, 1                   ; write: SYSTEM.CFG is owed it, paid at the
    call OSAPI_DRV_CFG          ; panel's close, Restart or Shut Down (31.8)
.out:
    pop es
    pop si
    pop cx
    pop bx
    xor ax, ax
    ret

; mix_put - AL = channel, CL/CH = left/right 0..100: the registers alone.
; CF=0 AX=0 written; CF=1 AX=SNDE_MIXARG refused before any port
mix_put:
    push bx
    push cx
    push dx
    push si
    call mix_desc
    jc .out
    cmp cl, 100
    ja .arg
    cmp ch, 100
    ja .arg
    mov bl, ch
    mov al, cl
    call mix_from_pct
    mov bh, al                  ; native left, shifted
    mov al, bl
    call mix_from_pct
    mov bl, al                  ; native right, shifted
    pushf
    cli
    mov ah, [si]
    cmp byte [si+1], 0FFh
    jne .separate
    mov al, bh
    mov cl, 4
    shl al, cl
    or al, bl
    call mix_wr
    jmp short .done
.separate:
    mov al, bh
    call mix_wr
    cmp byte [si+1], 0
    je .done
    mov ah, [si+1]
    mov al, bl
    call mix_wr
.done:
    popf
    xor ax, ax
    jmp short .out
.arg:
    call mix_arg
.out:
    pop si
    pop dx
    pop cx
    pop bx
    ret
mix_from_pct:
    mul byte [si+3]
    add ax, 50
    mov dl, 100
    div dl
    mov cl, [si+2]
    shl al, cl
    ret

; AL=left raw, AH=right raw; packed left aligned to low nibble first.
mix_rawget:
    mov ah, [si]
    call mix_rd
    mov dh, al
    cmp byte [si+1], 0
    je .mono
    cmp byte [si+1], 0FFh
    je .packed
    mov ah, [si+1]
    call mix_rd
    mov ah, al
    mov al, dh
    ret
.packed:
    mov ah, al
    mov cl, 4
    shr al, cl
    ret
.mono:
    mov ah, al
    ret

; AH=index, AL=value. No implicit interrupt-state change: caller brackets
; the whole stereo transaction. DX is preserved (probe holds pattern in DL).
mix_rd:
    push dx
    mov dx, [mix_base]
    add dx, 4
    mov al, ah
    out dx, al
    inc dx
    in al, dx
    pop dx
    ret
mix_wr:
    push dx
    push ax
    mov dx, [mix_base]
    add dx, 4
    mov al, ah
    out dx, al
    inc dx
    pop ax
    out dx, al
    pop dx
    ret

mix_detach:
    push ax
    push cx
    push si
    push di                     ; (snd_detach tests mix_kind for us)
    mov si, [mix_table]
    mov di, mix_orig
    mov cx, MIX_NCHAN
.more:
    cmp byte [si], 0
    je .next
    pushf
    cli
    mov ah, [si]
    mov al, [di]
    call mix_wr
    cmp byte [si+1], 0
    je .done
    cmp byte [si+1], 0FFh
    je .done
    mov ah, [si+1]
    mov al, [di+1]
    call mix_wr
.done:
    popf
.next:
    add si, MIX_DSZ
    add di, 2
    loop .more
    mov byte [mix_kind], 0
.out:
    pop di
    pop si
    pop cx
    pop ax
    ret

%macro MIX_STATE 0               ; (mix_kind is the core's: sound.asm)
mix_lvbuf: times MIX_BLOB db 0  ; the blob, staged for a read or a write
mix_base:  dw 0
mix_mask:  dw 0
mix_table: dw 0
mix_n:     db 0                ; the table's channels, holes and all
%endmacro
