; a stand-in for XMEM.DRV's image: the dispatcher at PKG_DISP and six verbs
; that LOG what they were handed and answer from a script (t_xm.py)
        bits 16
        org 0
        times PKG_DISP db 0x90
disp:   call bp
        retf
        align 16
log:    times 32 db 0           ; ax bx cx dx si di ds es, then flags-in
blk:    times 16 db 0           ; the XMC block, as ES:SI named it
script: dw 0                    ; +0 answer AX
        dw 0                    ; +2 answer DX
        dw 0                    ; +4 answer CX
        dw 0                    ; +6 answer BX
        db 0                    ; +8 CF out
        db 0                    ; +9 which verb ran (1..6), written
dolog:  mov [cs:log+0], ax
        mov [cs:log+2], bx
        mov [cs:log+4], cx
        mov [cs:log+6], dx
        mov [cs:log+8], si
        mov [cs:log+10], di
        mov [cs:log+12], ds
        mov [cs:log+14], es
        ret
cfout:  cmp byte [cs:script+8], 1
        cmc                     ; CF = 1 iff the script says 1
        ret
p_caps: call dolog              ; out AX, DX:CX, BL
        mov byte [cs:script+9], 1
        mov ax, [cs:script+0]
        mov dx, [cs:script+2]
        mov cx, [cs:script+4]
        mov bl, [cs:script+6]
        call cfout
        ret
p_alloc: call dolog             ; out CF, DX:AX
        mov byte [cs:script+9], 2
        mov ax, [cs:script+0]
        mov dx, [cs:script+2]
        call cfout
        ret
p_free: call dolog              ; out CF
        mov byte [cs:script+9], 3
        call cfout
        ret
p_copy: call dolog              ; in ES:SI = the block; out CF, AX; keeps the rest
        mov byte [cs:script+9], 4
        push si
        push di
        push cx
        push ds
        push es
        push es
        pop ds
        push cs
        pop es
        mov di, blk
        mov cx, 12
        cld
        rep movsb
        pop es
        pop ds
        pop cx
        pop di
        pop si
        mov ax, [cs:script+0]
        call cfout
        ret
p_rel:  call dolog
        mov byte [cs:script+9], 5
        ret
p_walk: call dolog              ; out AX, CF
        mov byte [cs:script+9], 6
        mov ax, [cs:script+0]
        call cfout
        ret
tab:    dw p_caps, p_alloc, p_free, p_copy, p_rel, p_walk
        dw log, blk, script, tab
