; =============================================================================
; os8088 - apps/fireside/ficlip.inc - THE CLIPS (docs/FIRESIDE-SPEC.md 3, 8.4)
;
; %included by fireside.asm. A clip has a pose that is ON THE CARD (CL_G) and one that is TO
; BE THERE (CL_T); its sequence moves the second by the clock, and the first follows
; by steps, each a list of CELS. Where no step was made from the one to the other the table CL_ONEXT
; names the first of the way.
;
; A CEL is runs of some lines of the screen: cells to skip, cells to write, a 0 count at the end. In video memory a cell is one
; byte whose four pixels go through the latches, and a run's lie behind its two bytes; in RAM there is first how many
; runs, then they, then the cells, a plane after another.
; =============================================================================

; fi_sequence - every clip's sequence brought up to now: [fi_ct] is when each goes on
fi_sequence:
    mov es, [fi_sc]
    mov cl, [fi_nclip]
    xor ch, ch
    jcxz .r
    mov dx, [fi_now]
    mov si, fi_ct
.c:
    lodsw
    sub ax, dx
    dec ax
    js .due
.n:
    loop .c
.r:
    ret
.due:
    push cx
    push dx
    push si
    lea bp, [si - 2]            ; BP = where its time is
    mov al, CL_SIZE / 2
    mov cx, bp
    sub cx, fi_ct
    mul cl
    add ax, [fi_oclip]
    mov si, ax                  ; ES:SI = the clip
.go:
    cmp byte [es:si + CL_SEQ], 0FFh
    jne .on
    mov [ds:bp], dx
    cmp byte [es:si + CL_QN], 0 ; it stands at home: is there anything to play?
    jne .pick
    cmp byte [es:si + CL_HOLD], 0FFh
    jne .pick
    add word [ds:bp], 20000     ; (fi_wake sets it when there is)
    jmp .done
.on:
    mov al, [es:si + CL_IDX]
    inc al
    call .seq                   ; BX = the sequence
    cmp al, [es:bx]
    jb .set
.pick:                          ; a pass is over
    mov byte [es:si + CL_ONE], 0
    cmp byte [es:si + CL_QN], 0
    je .held
    dec byte [es:si + CL_QN]
    mov byte [es:si + CL_ONE], 1
    mov al, [es:si + CL_Q]
    mov bx, [es:si + CL_Q + 1]  ; (the others move up)
    mov cl, [es:si + CL_Q + 3]
    mov [es:si + CL_Q], bx
    mov [es:si + CL_Q + 2], cl
    jmp short .new
.held:
    mov al, [es:si + CL_HOLD]
.new:
    mov [es:si + CL_SEQ], al
    cmp al, 0FFh
    jne .top
    mov byte [es:si + CL_T], 0  ; home, and it stands
    add word [ds:bp], 20000
    jmp .done
.top:
    call .seq
    xor al, al
.set:                           ; AL = the place in it
    mov [es:si + CL_IDX], al
    xor ah, ah
    mov di, ax
    shl ax, 1
    add di, ax                  ; three bytes a pose
    mov al, [es:bx + di + 1]
    mov [es:si + CL_T], al
    mov ax, [es:bx + di + 2]
    add [ds:bp], ax
    mov ax, dx                  ; (over a second behind: it goes on from now)
    sub ax, [ds:bp]
    js .done
    cmp ax, 1165
    jb .go
    mov [ds:bp], dx
    jmp .go
.done:
    mov al, [es:si + CL_T]      ; is the card behind now? Then it is in the list of those
    cmp al, [es:si + CL_G]
    je .next
    cmp byte [es:si + CL_PEND], 0
    jne .next
    inc byte [es:si + CL_PEND]
    mov bl, [fi_pn]
    xor bh, bh
    shl bx, 1
    mov [fi_pd + bx], si
    inc byte [fi_pn]
.next:
    pop si
    pop dx
    pop cx
    jmp .n
.seq:
    mov bl, [es:si + CL_SEQ]
    xor bh, bh
    shl bx, 1
    add bx, [es:si + CL_OSEQS]
    mov bx, [es:bx]
    ret

; -----------------------------------------------------------------------------
; fi_plan - WHEN IN THIS REFRESH may each clip that is behind have its step? A step begins when the beam has
; left what it writes, and is done before the beam is back there: fspack.py has worked out from its
; cels when that is, against the time the beam reaches the clip's first line - ST_M1 the
; earliest, ST_M2 the latest before the beam's next pass. So, in counts since the blank, for the clip
; in [fi_pd + i]:
;   [fi_pb + i]   up to then it may begin before the beam comes (-1: no)
;   [fi_pa + i]   from then on it may once the beam has gone, but
;   [fi_pc + i]   no later than that
; and [fi_ps + i] is the step. One that is long begins behind the beam and is finished in the
; refresh after. A clip that is out of the view and not near it waits; one that is near, and not seen, may
; at any time
; -----------------------------------------------------------------------------
FI_NEAR     equ 24              ; lines
fi_plan:
    mov es, [fi_sc]
    xor bp, bp                  ; BP = the place in the list, twice
.l:
    mov al, [fi_pn]
    xor ah, ah
    shl ax, 1
    cmp bp, ax
    jb .one
    ret
.one:
    mov si, [ds:bp + fi_pd]
    mov al, [es:si + CL_G]
    cmp al, [es:si + CL_T]
    jne .behind
    mov word [es:si + CL_AGE], 0
    mov byte [es:si + CL_PEND], 0 ; it is not behind any more: the last one takes its place
    dec byte [fi_pn]
    mov bl, [fi_pn]
    xor bh, bh
    shl bx, 1
    mov ax, [fi_pd + bx]
    mov [ds:bp + fi_pd], ax
    jmp .l
.behind:
    mov word [ds:bp + fi_pb], -1
    mov word [ds:bp + fi_pa], 7FFFh
    mov al, [fi_made]           ; (not made yet)
    or al, [es:si + CL_FIRST]
    shr al, 1
    jnc .n
    mov al, [es:si + CL_G]
    cmp word [fi_sleft], 0      ; (its step is under way, over the blank)
    je .mul
    cmp si, [fi_uclip]
    je .n
.mul:
    mul byte [es:si + CL_P]
    mov bl, [es:si + CL_T]
    xor bh, bh
    add bx, ax
    add bx, [es:si + CL_ONEXT]
    mov al, [es:bx]
    cmp al, 0FFh
    je .n
    mov ah, ST_SIZE
    mul ah
    add ax, [es:si + CL_OSTEP]
    mov di, ax                  ; DI = the step
    cmp word [es:di + ST_LIST], 0
    je .n                       ; (not made yet: it stays as it is)
    mov [ds:bp + fi_ps], ax
    mov ax, [es:si + CL_Y]
    sub ax, [fi_camsh]
    mov dx, ax                  ; DX = its first line in the view
    cmp ax, 200
    jge .below
    add ax, [es:si + CL_H]
    jle .above
    mov ax, 19415               ; 75.84 counts a line: x 19,415 / 256
    imul dx
    mov al, ah
    mov ah, dl
    add ax, FT_TOP
    mov bx, ax                  ; BX = when the beam is at its first line
    add ax, [es:di + ST_M1]
    cmp ax, FT_REF - 2 * FT_GUARD ; (it hangs out of the view's foot, or all but: not in this refresh, then)
    jle .m1
    mov ax, 7FFFh
.m1:
    mov [ds:bp + fi_pa], ax
    mov word [ds:bp + fi_pc], 7FFFh
    cmp byte [es:di + ST_LONG], 0
    jne .long
    add bx, [es:di + ST_M2]
    mov [ds:bp + fi_pb], bx
    add bx, FT_REF - FT_XBLANK  ; it is over in this refresh, or before the beam's next pass
    mov ax, FT_REF - FT_GUARD
    sub ax, [es:di + ST_COST]
    cmp ax, bx
    jge .pc
    mov ax, bx
.pc:
    mov [ds:bp + fi_pc], ax
    mov ax, [fi_refs]           ; (and when it has waited four refreshes, any time is as good)
    or al, 1
    cmp word [es:si + CL_AGE], 0
    jne .age
    mov [es:si + CL_AGE], ax
.age:
    sub ax, [es:si + CL_AGE]
    cmp ax, 5
    jb .n
    mov word [ds:bp + fi_pc], 7FFFh
    mov word [ds:bp + fi_pa], FT_REF - 2 * FT_GUARD
    inc word [fi_torn]
.n:
    inc bp
    inc bp
    jmp .l
.long:                          ; (at the view's foot it has nothing to wait for)
    cmp word [ds:bp + fi_pa], 7FFFh
    jne .n
    mov word [ds:bp + fi_pa], FT_REF - 2 * FT_GUARD
    jmp .n
.below:
    cmp ax, 200 + FI_NEAR
    jmp short .out
.above:
    neg ax
    cmp ax, FI_NEAR
.out:
    jge .n
    mov word [ds:bp + fi_pb], 7FFFh
    jmp .n

; -----------------------------------------------------------------------------
; fi_unit - ONE PIECE OF A REFRESH'S WORK, if there is one whose time has come: AL = 1, or 0: there is
; none now. AX = the counts since the blank. The start address first, when the picture runs; the cels
; of a step that was begun, for a step is to be on the card between two looks of the beam; then
; the sound; then a step to begin
; -----------------------------------------------------------------------------
FI_SNDROOM  equ 3300            ; PIT counts
fi_unit:
    mov dx, [fi_cam]
    cmp dx, [fi_camwr]
    je .cam
    cmp ax, FT_VS
    jae fi_start
.cam:
    cmp word [fi_sleft], 0
    je .free
    mov dl, [fi_sowed]          ; (but over a refresh the sound does not wait for them, nor at all for those of a
    or dl, dl                   ; step that takes several)
    jz fi_cont
    cmp byte [fi_slong], 0
    jne .snd
    cmp dl, 2
    jae .snd
    jmp fi_cont
.free:
    cmp byte [fi_sowed], 0
    je .step
    cmp ax, FT_REF - FI_SNDROOM ; (too near the blank for a bar's first row: after it, then - but not
    jb .snd                     ; twice running)
    cmp byte [fi_sowed], 2
    jae .snd
.none:
    xor al, al
    ret
.snd:
    call fi_sound
    mov al, 1
    ret
.step:
    cmp byte [fi_clips], 0
    je .none
fi_step:                        ; (the hook's way in: a step under way, or one to begin)
    cmp word [fi_sleft], 0
    jne fi_cont
    mov cl, [fi_pn]
    xor ch, ch
    jcxz .none
    xor bx, bx
.c:
    cmp ax, [fi_pb + bx]
    jle fi_begin
    cmp ax, [fi_pa + bx]
    jl .n
    cmp ax, [fi_pc + bx]
    jle fi_begin
.n:
    inc bx
    inc bx
    loop .c
.none:
    xor al, al
    ret

fi_begin:                       ; the one at BX in the list
    mov si, [fi_pd + bx]
    mov di, [fi_ps + bx]
    mov word [fi_pb + bx], -1   ; (its next is the next refresh's)
    mov word [fi_pa + bx], 7FFFh
    mov es, [fi_sc]
    mov [fi_uclip], si
    mov al, [es:di + ST_LONG]
    mov [fi_slong], al
    mov al, [es:di + ST_TO]
    mov [fi_sto], al
    mov word [es:si + CL_AGE], 0
    mov ax, [es:di + ST_LIST]
    mov [fi_slist], ax
    mov al, [es:di + ST_N]
    xor ah, ah
    mov [fi_sleft], ax
    or ax, ax
    jz fi_ended                 ; (two poses that are the same picture)
fi_cont:                        ; [fi_lim] = no cel is begun that would end past it
    call fi_clock
.next:                          ; (AX = the time, or what it must be about: the clock is looked at again when that
    mov es, [fi_sc]             ; says that it is late)
    mov si, [fi_slist]
    mov bx, [es:si]
    add ax, [es:bx + CE_COST]
    cmp ax, [fi_lim]
    jl .go
    call fi_clock
    mov dx, [fi_lim]
    sub dx, [es:bx + CE_COST]
    cmp ax, dx
    jge .late
    add ax, [es:bx + CE_COST]
    jmp short .go
.late:
    cmp ax, FT_REF              ; (the blank first; but one that is late already waits for nothing)
    jae .go
    xor al, al
    ret
.go:
    inc si
    inc si
    mov [fi_slist], si
    push ax
..@fi_t_cel0:
    call fi_cel
..@fi_t_cel1:
    pop ax
    dec word [fi_sleft]
    jnz .next
fi_ended:
    mov es, [fi_sc]
    mov si, [fi_uclip]
    mov al, [fi_sto]
    mov [es:si + CL_G], al
    mov al, 1
    ret

; -----------------------------------------------------------------------------
; fi_cel - ES:BX = a cel, onto the screen. Clobbers all but DS
; -----------------------------------------------------------------------------
fi_cel:
    cld
    mov si, [es:bx + CE_AT]
    mov di, [es:bx + CE_DI]
    mov ah, [es:bx + CE_MASK]
    mov bl, [es:bx + CE_VRAM]
    cmp bl, 1
    jne .ram
    mov dx, 3C4h
    mov al, 2
    out dx, ax
    mov dx, 3CEh
    mov ax, 4105h               ; write mode 1: the latches (and 256 colours kept)
    out dx, ax
    push ds
    mov ax, [fi_vseg]
    mov ds, ax
    mov es, ax
    xor cx, cx
.v:
%rep 8
    lodsw
    mov cl, ah
    jcxz .vx
    xor ah, ah
    add di, ax
    rep movsb
%endrep
    jmp .v
.vx:
    pop ds
    mov ax, 4005h
    out dx, ax
    ret
.ram:
    mov dl, ah                  ; DL = the planes, DH = this one
    mov dh, 1
    mov bp, di
    xor bh, bh
    mov es, [fi_vseg]
    push ds
    mov ds, [fi_rseg + bx]
    cld
    lodsb                       ; SI = the runs, and behind them the cells
    xor ah, ah
    inc ax
    shl ax, 1
    push si                     ; (sp: the runs)
    add si, ax
    xor cx, cx
.p:
    test dl, dh
    jz .pn
    pop bx
    push bx
    push dx
    mov al, 2
    mov ah, dh
    mov dx, 3C4h
    out dx, ax
    mov di, bp
.c:
%rep 6
    mov ax, [bx]
    inc bx
    inc bx
    mov cl, ah
    jcxz .cx
    xor ah, ah
    add di, ax
    rep movsb
%endrep
    jmp .c
.cx:
    pop dx
.pn:
    shl dh, 1
    cmp dh, 16
    jb .p
    pop bx
    pop ds
    ret
