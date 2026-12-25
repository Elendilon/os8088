; =============================================================================
; os8088 - apps/fireside/fishow.inc - THE SHOW'S FRAME (docs/FIRESIDE-SPEC.md 8)
;
; %included by fireside.asm. Labels are fi_*. DS = our segment throughout, ES anybody's;
; a routine keeps DS and nothing else unless it says so.
;
; A REFRESH is fi_frame, then fi_unit until the next blank is near:
;   fi_vwait     the display's end is waited for
;   fi_blast     the colours staged in the last refresh go to the card, 48 at most
;   fi_tick      how many refreshes that was, by the clock: the show's time is theirs
;   fi_camera    the camera's line for the NEXT refresh, and which zone's colours it wants
;   fi_prep      the colours that are due, staged
;   fi_start     the start address: the card is displaying, so it takes it at the next blank
;   fi_script, fi_sequence   what the script and the clips' clocks ask for
;   fi_unit      one piece of work: a cel of a step under way, the sound, or a step whose
;                time has come (ficlip.inc)
; The loader (fiload.inc) calls fi_poll from between its own pieces, so the same refresh goes
; on while a scene is unpacked.
; =============================================================================

; -----------------------------------------------------------------------------
; fi_clock - [fi_clk], PIT counts, brought up to now: AX = those since the blank
; ([fi_base]), under 65,536: asked at least every 27 ms (IRQ0's period, FT_DIV). Clobbers DX
; -----------------------------------------------------------------------------
fi_clock:
    pushf
    cli
    xor al, al
    out 43h, al                 ; latch channel 0: the kernel's mode 2
    in al, 40h
    mov ah, al
    in al, 40h
    popf
    xchg al, ah
    mov dx, [fi_pit]
    mov [fi_pit], ax
    sub dx, ax                  ; (it counts down)
    and dh, (FT_DIV - 1) >> 8
    add [fi_clk], dx
    adc word [fi_clk + 2], 0
    mov ax, [fi_clk]
    sub ax, [fi_base]
    ret

; fi_sync - a blank begins now, as far as anybody knows
fi_sync:
    call fi_clock
    mov ax, [fi_clk]
    mov [fi_base], ax
    ret

; fi_again - ...and nobody has looked at the clock for longer than it goes (a disk was read): the sound's begins
; again too
fi_again:
    call fi_sync
    mov ax, [fi_clk]
    mov [fi_sclk], ax
    mov ax, [fi_clk + 2]
    mov [fi_sclk + 2], ax
    ret

; -----------------------------------------------------------------------------
; fi_vwait - to the vertical blank's start: "not displaying" six reads running (a line's own
; blank is shorter). One that has already begun is it, unless it is the one we
; have had. AX = the counts since the last
; -----------------------------------------------------------------------------
fi_vwait:
..@fi_t_wait0:
.early:
    call fi_clock
    cmp ax, 2300
    jb .early
    mov dx, 3DAh
    xor cx, cx                  ; (bounded: a card that never says so is a second here)
    mov byte [fi_edge], 0
.s:
    mov ah, 6
.t:
    in al, dx
    test al, 1
    jz .no
    dec ah
    jnz .t
    jmp short .got
.no:
    mov byte [fi_edge], 1       ; (it was displaying: the blank's start is seen)
    loop .s
.got:
..@fi_t_wait1:
    mov ax, [fi_camwr]          ; (the card takes the start address now)
    mov [fi_camsh], ax
    jmp fi_clock

; -----------------------------------------------------------------------------
; fi_blast - the stage onto the card: first colour, count, their bytes, until a word 0
; -----------------------------------------------------------------------------
fi_blast:
%ifdef FI_CARDS                 ; (64 colours are 4,000 clocks of the blank's 6,800: a tick's handler has no room between them)
    pushf
    cli
%endif
    cld
    mov si, fi_stage
    mov dx, 3C8h
.e:
    lodsw
    or ah, ah
    jz .r
    out dx, al
    inc dx
    mov bl, ah
    xor bh, bh
    shl bx, 1
    mov cx, bx
    shl bx, 1
    add bx, cx
    neg bx
    add bx, .end
    jmp bx                      ; STKBALANCE-OK: a jump into straight code
%rep FT_BUDGET
    lodsb
    out dx, al
    lodsb
    out dx, al
    lodsb
    out dx, al
%endrep
.end:
    dec dx
    jmp .e
.r:
    mov word [fi_stage], 0
%ifdef FI_CARDS
    popf
%endif
    ret

; -----------------------------------------------------------------------------
; fi_tick - AX = the counts since the last blank: [fi_n] = the refreshes that is, the
; base moved on by them - and toward where this one was found: at once when it was
; before its time, an eighth of the way when late (an interrupt's handler), and when it had begun
; before anybody looked a little earlier than its time, for nobody knows when -
; and the show's clock with it, unless it stands. [fi_now] = that in units of 1,024
; -----------------------------------------------------------------------------
fi_tick:
    xor cx, cx
.n:
    cmp ax, FT_REF / 2
    jb .d
    add word [fi_base], FT_REF
    inc cx
    sub ax, FT_REF
    jnc .n
.d:
    cmp byte [fi_edge], 0
    jne .e
    mov ax, -50
.e:
    or ax, ax
    js .m
    shr ax, 1
    shr ax, 1
    shr ax, 1
.m:
    add [fi_base], ax
    jcxz .one
    jmp short .c
.one:
    inc cx
.c:
    mov [fi_n], cx
    add [fi_refs], cx
    dec cx
    add [fi_miss], cx
    inc cx
    cmp byte [fi_stand], 0
    jne .r
    cmp cl, 8
    jbe .t
    mov cl, 8
.t:
    add word [fi_show], FT_REF
    adc word [fi_show + 2], 0
    loop .t
    call fi_nowset
.r:
    ret

fi_nowset:                      ; [fi_now] = the show's clock in units of 1,024 counts
    mov ax, [fi_show + 1]
    mov dl, [fi_show + 3]
    shr dl, 1
    rcr ax, 1
    shr dl, 1
    rcr ax, 1
    mov [fi_now], ax
    ret

; -----------------------------------------------------------------------------
; fi_hook - THE SHOW WHILE THE DISK IS READ (SPEC.md 53.2.2: a hook on IRQ0, 36.4 a second). A read is a
; second in which nothing else runs, so the colours and the clips go on from here, when [fi_hon]
; says that one is under way: one refresh's work at each call, from a blank on. The camera
; stands (nothing is read while it moves), and there is no sound: a hook may
; call nothing in the kernel, which is why the disk is read in the silence between two songs. AX =
; the periods since the last call. Some 30 bytes of stack
; -----------------------------------------------------------------------------
fi_hook:
    cmp byte [fi_hon], 0
    jne .go
    ret
.go:
    cld
    sti                         ; (the disk's own interrupt is not to wait for us)
    mov cx, ax
.t:
    add word [fi_show], FT_DIV
    adc word [fi_show + 2], 0
    loop .t
    call fi_nowset
    mov dx, 3DAh
    mov cx, 1500                ; (a refresh, about)
.s:
    mov ah, 6
.b:
    in al, dx
    test al, 1
    jz .no
    dec ah
    jnz .b
    jmp short .got
.no:
    loop .s
.got:
    call fi_clock
    mov ax, [fi_clk]
    mov [fi_base], ax
    call fi_blast
    call fi_prep
    cmp byte [fi_clips], 0
    je .r
    call fi_sequence
    call fi_plan
    mov word [fi_lim], 10000
.u:
    mov al, [fi_pn]             ; (and home when nothing is behind)
    or al, [fi_sleft]
    jz .r
    call fi_clock
    cmp ax, 9000
    jae .r
    call fi_step
    jmp .u
.r:
    ret

; =============================================================================
; THE COLOURS
; =============================================================================

; -----------------------------------------------------------------------------
; THE COLOURS THAT PLAY are a list of their times, [fi_dn] of them, [fi_dt], with the stretches' places in [fi_ds]:
; those of the zone that is seen. The other zone's stand still. What the card does not have
; yet of a stretch - it has stepped, or everything was asked for again - puts it into a QUEUE, and a blank
; takes as many colours as it can from its head.
; -----------------------------------------------------------------------------

; fi_prep - the moods' mixing and the fade moved on, the runs that are due stepped, and up to a
; blank's colours staged from the queue
fi_prep:
    cld
    mov es, [fi_sc]
    call fi_mixstep
    mov cl, [fi_dn]
    xor ch, ch
    jcxz .emit
    mov dx, [fi_now]
    mov si, fi_dt
.c:
    lodsw
    sub ax, dx
    dec ax
    js .due
.n:
    loop .c
.emit:
    mov di, fi_stage
    cmp byte [fi_qn], 0
    je .full
    mov al, FT_BUDGET
    cmp byte [fi_mix], 0
    je .b
    mov al, FT_BMIX
.b:
    mov [fi_bud], al
.q:
    mov bl, [fi_qh]
    xor bh, bh
    mov si, [fi_q + bx]
    mov al, [es:si + SG_ZONE]
    or al, al
    jz .vis
    cmp al, [fi_zone]
    jne .pop
.vis:
    call fi_emit
    mov al, [es:si + SG_OWE]
    cmp al, [es:si + SG_N]
    jb .full                    ; (it goes on from there)
    cmp byte [es:si + SG_FRESH], 0
    je .pop
    mov byte [es:si + SG_FRESH], 0
    dec byte [fi_owed]
    cmp byte [es:si + SG_ZONE], 0
    je .pop
    dec byte [fi_zowed]
.pop:
    mov byte [es:si + SG_Q], 0
    mov al, [fi_qh]
    inc ax
    inc ax
    and al, 63
    mov [fi_qh], al
    dec byte [fi_qn]
    jz .full
    cmp byte [fi_bud], 0
    jne .q
.full:
    mov word [di], 0
    ret
.due:
    push cx
    push dx
    inc ax                      ; AX = less the units it is past its time
    mov bx, [si - 2 + fi_ds - fi_dt]
    mov cx, [es:bx + SG_PER]
    mov dl, [es:bx + SG_POS]
.step:
    inc dl
    cmp dl, [es:bx + SG_SEQN]
    jb .p
    xor dl, dl
.p:
    add [si - 2], cx
    add ax, cx
    jle .step
    mov [es:bx + SG_POS], dl
    xor dh, dh
    mov di, [es:bx + SG_OSEQ]
    add di, dx
    mov al, [es:di]
    xor ah, ah
    mul word [es:bx + SG_STRIDE]
    mov [es:bx + SG_CUR], ax
    call fi_owe
    pop dx
    pop cx
    jmp .n

; fi_owe - the stretch ES:BX, all of it, to the card. Clobbers AX, DI
fi_owe:
    mov byte [es:bx + SG_OWE], 0
    cmp byte [es:bx + SG_Q], 0
    jne .r
    inc byte [es:bx + SG_Q]
    mov al, [fi_qh]             ; (a ring of 32: no stretch is in it twice)
    add al, [fi_qn]
    add al, [fi_qn]
    and ax, 63
    mov di, ax
    mov [fi_q + di], bx
    inc byte [fi_qn]
.r:
    ret

; fi_seen - is the stretch ES:BX seen? CF = 1: no. Clobbers AL
fi_seen:
    mov al, [es:bx + SG_ZONE]
    or al, al
    jz .r
    cmp al, [fi_zone]
    je .r
    stc
.r:
    ret

; fi_dlist - the list of what plays made anew: another zone is seen, or a rate has changed (fi_dsave before
; that). ES = the scene. Clobbers AX, BX, CX, DI
fi_dlist:
    call fi_dsave
    mov di, fi_dt
    mov bx, [fi_oseg]
    mov cl, [fi_nseg]
    mov byte [fi_dn], 0
.s:
    cmp byte [es:bx + SG_KIND], 1
    jne .n
    cmp word [es:bx + SG_PER], 0
    je .n
    call fi_seen
    jc .n
    mov ax, [fi_now]            ; (it stood while nobody saw it: it goes on from now)
    sub ax, [es:bx + SG_DUE]
    cmp ax, [es:bx + SG_PER]
    mov ax, [es:bx + SG_DUE]
    jl .d
    mov ax, [fi_now]
    add ax, [es:bx + SG_PHASE]
.d:
    mov [di], ax
    mov [di + fi_ds - fi_dt], bx
    inc di
    inc di
    inc byte [fi_dn]
.n:
    add bx, SG_SIZE
    dec cl
    jnz .s
    ret

; fi_dsave - the times in the list, to their stretches. Clobbers AX, BX, CX, DI
fi_dsave:
    mov cl, [fi_dn]
    xor ch, ch
    jcxz .r
    mov di, fi_dt
.l:
    mov ax, [di]
    mov bx, [di + fi_ds - fi_dt]
    mov [es:bx + SG_DUE], ax
    inc di
    inc di
    loop .l
.r:
    ret

; fi_emit - of the stretch at ES:SI what the blank still takes, staged at DI. Keeps SI, ES;
; DI moves on
fi_emit:
    mov al, [es:si + SG_N]
    sub al, [es:si + SG_OWE]
    cmp al, [fi_bud]
    jbe .k
    mov al, [fi_bud]
.k:
    sub [fi_bud], al
    mov ah, al
    mov cl, al
    xor ch, ch
    mov al, [es:si + SG_START]
    add al, [es:si + SG_OWE]
    mov [di], ax
    inc di
    inc di
    mov al, 3
    mul byte [es:si + SG_OWE]
    add [es:si + SG_OWE], cl
    add ax, [es:si + SG_CUR]
    mov dx, ax                  ; DX = the first one's place in its mood's frames
    mov ax, cx
    shl cx, 1
    add cx, ax                  ; CX = bytes
    mov bx, [fi_ma]
    mov bp, [es:bx + si + SG_BASE]
    add bp, dx
    cmp byte [fi_plain], 0
    je .mixed
    push si
    push ds
    push es
    mov ax, es
    push ds
    pop es
    mov ds, ax
    mov si, bp
    shr cx, 1
    rep movsw
    adc cx, cx
    rep movsb
    pop es
    pop ds
    pop si
    ret
.mixed:
    xor bh, bh
    cmp byte [fi_mix], 0
    jne .two
.one:                           ; faded alone
    mov bl, [es:bp]
    inc bp
    mov al, [fi_ta + bx]
    mov [di], al
    inc di
    loop .one
    ret
.two:                           ; two moods, their shares (and the fade in them)
    push si
    mov bx, [fi_mb]
    mov si, [es:bx + si + SG_BASE]
    add si, dx
    xor bh, bh
.t:
    mov bl, [es:bp]
    inc bp
    mov al, [fi_ta + bx]
    mov bl, [es:si]
    inc si
    add al, [fi_tb + bx]
    mov [di], al
    inc di
    loop .t
    pop si
    ret

; fi_touch - everything that is seen is owed again. ES = the scene. Clobbers AX, BX, CX, DI
fi_touch:
    mov bx, [fi_oseg]
    mov cl, [fi_nseg]
    xor ch, ch                  ; CH = of the zone's
    mov byte [fi_owed], 0
.l:
    mov byte [es:bx + SG_FRESH], 0
    call fi_seen
    jc .n
    inc byte [es:bx + SG_FRESH]
    inc byte [fi_owed]
    or al, al
    jz .o
    inc ch
.o:
    call fi_owe
.n:
    add bx, SG_SIZE
    dec cl
    jnz .l
    mov [fi_zowed], ch
    ret

; fi_mixstep - the crossfade's and the fade's next step, when its time has come AND the card has
; all of the last one. ES = the scene
fi_mixstep:
    cmp byte [fi_owed], 0
    jne .r
    xor bl, bl                  ; BL = something moved
    mov ax, [fi_now]
    cmp byte [fi_mix], 0
    je .fade
    mov dx, ax
    sub dx, [fi_mixt]
    js .fade
    inc bl
.m:
    inc byte [fi_mix]
    mov cx, [fi_mixp]
    add [fi_mixt], cx
    sub dx, cx
    jns .m
    cmp byte [fi_mix], 17       ; (1: none of the new one yet; 17: all of it)
    jb .fade
    mov byte [fi_mix], 0
    mov cx, [fi_mb]
    mov [fi_ma], cx
.fade:
    mov dl, [fi_fade]
    cmp dl, [fi_fadeto]
    je .done
    mov cx, ax
    sub cx, [fi_fadet]
    js .done
    inc bl
.f:
    mov al, 1
    cmp dl, [fi_fadeto]
    je .fd
    jb .fu
    mov al, -1
.fu:
    add dl, al
    mov ax, [fi_fadep]
    add [fi_fadet], ax
    sub cx, ax
    jns .f
.fd:
    mov [fi_fade], dl
.done:
    or bl, bl
    jz .r
    call fi_tables
    call fi_touch
.r:
    ret

; fi_tables - [fi_ta], [fi_tb], [fi_plain] for [fi_mix] and [fi_fade]: what a value 0 to 63
; is worth of the one mood, and of the other. The first is rounded and the second cut, so
; that no two come to 64. Keeps ES
fi_tables:
    push es
    push ds
    pop es
    mov al, [fi_mix]
    or al, al
    jz .m
    dec al
.m:
    mov cl, al                  ; CL = the new mood's sixteenths
    mov al, 16
    sub al, cl
    mul byte [fi_fade]          ; AX = the old one's share, of 256
    mov dx, ax
    mov byte [fi_plain], 0
    cmp dx, 256
    jne .t
    inc byte [fi_plain]
.t:
    mov di, fi_ta
    mov ax, 128
    call .one
    mov al, cl
    mul byte [fi_fade]
    mov dx, ax
    mov di, fi_tb
    xor ax, ax
    call .one
    pop es
    ret
.one:
    push cx
    mov cx, 64
.l:
    mov [di], ah
    inc di
    add ax, dx
    loop .l
    pop cx
    ret

; fi_mood - AL = a mood, DX = units a sixteenth: a crossfade to it. One under way is over
fi_mood:
    cmp byte [fi_mix], 0
    je .a
    mov cx, [fi_mb]
    mov [fi_ma], cx
.a:
    xor ah, ah
    shl ax, 1
    cmp ax, [fi_ma]
    mov byte [fi_mix], 0
    je .same
    mov [fi_mb], ax
    mov byte [fi_mix], 1
    mov [fi_mixp], dx
    add dx, [fi_now]
    mov [fi_mixt], dx
.same:
    push es
    mov es, [fi_sc]
    call fi_tables
    call fi_touch
    pop es
    ret

; fi_setfade - AL = the light there is to be, 0 to 16, DX = units a sixteenth
fi_setfade:
    mov [fi_fadeto], al
    mov [fi_fadep], dx
    add dx, [fi_now]
    mov [fi_fadet], dx
    ret

; =============================================================================
; THE CAMERA
; =============================================================================

; fi_go - AX = a line, DX:CX = how far of the way (of 2^32) a refresh is: the script's camera is on
; its way there. fi_camera has the easing
fi_go:
    mov [fi_cinc], cx
    mov [fi_cinc + 2], dx
    mov dx, [fi_scam]
    mov [fi_cfrom], dx
    mov [fi_cto], ax
    xor ax, ax
    mov [fi_cu], ax
    mov [fi_cu + 2], ax
    mov byte [fi_cact], 1
    ret

; fi_ease - AX = u, 0 to 1 in 65,536ths: DX = u x u x (3 - 2u) of 65,536. Clobbers AX, BX
fi_ease:
    mov bx, ax
    mul ax                      ; DX = u squared
    shr bx, 1
    mov ax, 0C000h
    sub ax, bx                  ; AX = (3 - 2u) / 4
    mul dx
    shl ax, 1
    rcl dx, 1
    jc .one
    shl ax, 1
    rcl dx, 1
    jc .one
    ret
.one:
    mov dx, 0FFFFh
    ret

; fi_way - AX = from, BX = to, DX = how much of the way: AX = the line, to the nearest
fi_way:
    sub bx, ax
    push ax
    jnc .down
    neg bx
    mov ax, bx
    mul dx
    add ax, 8000h
    adc dx, 0
    pop ax
    sub ax, dx
    ret
.down:
    mov ax, bx
    mul dx
    add ax, 8000h
    adc dx, 0
    pop ax
    add ax, dx
    ret

fi_camera:
    cmp byte [fi_stand], 0
    jne .hand
    cmp byte [fi_cact], 0
    je .hand
    mov cx, [fi_n]
    mov ax, [fi_cu]
    mov dx, [fi_cu + 2]
.u:
    add ax, [fi_cinc]
    adc dx, [fi_cinc + 2]
    jc .there
    loop .u
    mov [fi_cu], ax
    mov [fi_cu + 2], dx
    mov ax, dx
    call fi_ease
    mov ax, [fi_cfrom]
    mov bx, [fi_cto]
    call fi_way
    jmp short .set
.there:
    mov byte [fi_cact], 0
    mov ax, [fi_cto]
.set:
    mov [fi_scam], ax
.hand:
    call fi_hand                ; AX = the line, the player's or the script's
    ; --- which zone's colours, and may the camera go there already?
    cmp byte [fi_split], 0
    je .put
    mov bx, ax
    mov dl, 1                   ; DL = the zone that is seen there
    cmp ax, [fi_sa]
    jb .z
    inc dx
    cmp ax, [fi_sb200]
    ja .z
    ; between them neither is: the next one's are written while nobody looks
    mov dl, 1
    cmp ax, [fi_cam]
    jb .want
    inc dx
    cmp ax, [fi_cam]
    ja .want
    jmp short .put
.want:
    cmp dl, [fi_zone]
    je .put
    call fi_flip
    jmp short .put
.z:
    cmp dl, [fi_zone]
    je .zw
    call fi_flip
.zw:
    cmp byte [fi_zwait], 0
    je .put
    cmp byte [fi_zowed], 0
    jne .hold
    mov byte [fi_zwait], 0
    jmp short .put
.hold:                          ; (not all there: the camera waits at the edge)
    mov ax, [fi_sa]
    cmp dl, 1
    je .put
    mov ax, [fi_sb200]
.put:
    mov [fi_cam], ax
    ret

; fi_flip - the zone's colours are DL's from now on. Keeps AX, DX
fi_flip:
    push ax
    push es
    mov [fi_zone], dl
    mov byte [fi_zwait], 1
    mov es, [fi_sc]
    call fi_dlist
    mov bx, [fi_oseg]
    mov cl, [fi_nseg]
    mov word [fi_owed], 0       ; (and fi_zowed)
.l:
    mov al, [es:bx + SG_ZONE]
    or al, al
    jz .c
    mov byte [es:bx + SG_FRESH], 0
    cmp al, dl
    jne .n
    inc byte [es:bx + SG_FRESH]
    inc byte [fi_zowed]
    call fi_owe
.c:
    mov al, [es:bx + SG_FRESH]
    add [fi_owed], al
.n:
    add bx, SG_SIZE
    dec cl
    jnz .l
    pop es
    pop ax
    ret

; -----------------------------------------------------------------------------
; fi_hand - THE PLAYER'S CAMERA: the arrows (Up, Down; Left and Right, Page Up and Down go to an end)
; take it from the script, whose own goes on unseen; four seconds without one and
; it glides back to where the script's is by then. -> AX = the line to show
; -----------------------------------------------------------------------------
FI_VMAX     equ 4 * 256         ; lines a refresh, /256
FI_VUP      equ 20              ; ...more a refresh, held...
FI_VDN      equ 48              ; ...and less, let go
fi_hand:
    cmp byte [fi_man], 0
    jne .on
.script:
    mov ax, [fi_scam]
    ret
.on:
    cmp byte [fi_man], 2
    je .back
    mov cx, [fi_n]
    cmp cl, 4
    jbe .n
    mov cl, 4
.n:
    push cx
    call fi_arrow               ; DX = the speed that is wanted
    mov ax, [fi_mv]
    cmp ax, dx
    je .v
    mov bx, FI_VUP
    or dx, dx
    jnz .up
    mov bx, FI_VDN
.up:
    cmp ax, dx
    jl .more
    sub ax, bx
    cmp ax, dx
    jge .v
    mov ax, dx
    jmp short .v
.more:
    add ax, bx
    cmp ax, dx
    jle .v
    mov ax, dx
.v:
    mov [fi_mv], ax
    cwd
    add [fi_mp], al             ; the place, 16.8
    adc ah, 0                   ; (AH: whole lines, and the fraction's carry)
    mov al, ah
    cbw
    add [fi_mp + 1], ax
    jns .low
    mov word [fi_mp + 1], 0
    mov byte [fi_mp], 0
    mov word [fi_mv], 0
.low:
    mov ax, [fi_mp + 1]
    cmp ax, [fi_last]
    jb .in
    mov ax, [fi_last]
    mov [fi_mp + 1], ax
    mov byte [fi_mp], 0
.in:
    pop cx
    loop .n
    cmp word [fi_mv], 0
    jne .hold
    mov ax, [fi_n]
    add [fi_mi], ax
    cmp word [fi_mi], 280       ; four seconds
    jb .show
    mov byte [fi_man], 2
    mov word [fi_mu], 0
    jmp short .show
.hold:
    mov word [fi_mi], 0
.show:
    mov ax, [fi_mp + 1]
    ret
.back:
    mov ax, 450                 ; (two seconds of the way)
    mul word [fi_n]
    add ax, [fi_mu]
    jc .over
    mov [fi_mu], ax
    call fi_ease
    mov ax, [fi_mp + 1]
    mov bx, [fi_scam]
    jmp fi_way
.over:
    mov byte [fi_man], 0
    jmp .script

; fi_arrow - DX = the speed the keys that are down want. Clobbers AX, DI
fi_arrow:
    mov di, fi_kmap
    call OSAPI_KEY_MAP
    xor dx, dx
    test byte [fi_kmap + (48h >> 3)], 1 << (48h & 7)
    jz .d
    mov dx, -FI_VMAX
.d:
    test byte [fi_kmap + (50h >> 3)], 1 << (50h & 7)
    jz .r
    add dx, FI_VMAX
.r:
    ret

; fi_take - the camera is the player's
fi_take:
    cmp byte [fi_made], 0       ; (not while a scene is still being made)
    je .r
    mov word [fi_mi], 0
    cmp byte [fi_man], 1
    je .r
    mov byte [fi_man], 1
    mov ax, [fi_cam]
    mov [fi_mp + 1], ax
    mov byte [fi_mp], 0
    mov word [fi_mv], 0
.r:
    ret

; -----------------------------------------------------------------------------
; fi_start - the start address for [fi_cam], for the next blank to take: not before this one is
; over. A card takes it as the blank begins or at the sync, and MartyPC's still did when the
; picture was about to begin again: written before that, one refresh in 1,700 showed it early
; -----------------------------------------------------------------------------
fi_start:
    mov ax, [fi_cam]
    cmp ax, [fi_camwr]
    je .r
    mov [fi_camwr], ax
    mov dx, 80
    mul dx
    mov bx, ax
.w:
    call fi_clock
    cmp ax, FT_VS
    jb .w
    mov dx, 3D4h
    mov al, 0Ch
    mov ah, bh
    out dx, ax
    inc ax
    mov ah, bl
    out dx, ax
.r:
    mov al, 1                   ; (fi_unit's answer)
    ret

; =============================================================================
; THE SCRIPT
; =============================================================================
fi_script:
    mov byte [fi_ops], 60       ; (a script that never waits is not for ever)
    mov es, [fi_sc]
.n:
    mov al, [fi_blk]
    or al, al
    jz .op
    cmp al, FO_WAIT
    jne .b2
    mov ax, [fi_now]
    sub ax, [fi_until]
    js .r
    jmp short .clear
.b2:
    cmp al, FO_CAM
    jne .b3
    cmp byte [fi_cact], 0
    jne .r
    jmp short .clear
.b3:
    cmp al, FO_SONG
    jne .b5
    cmp byte [fi_sil], 0        ; (over: it is the silence behind it, or there is no music)
    jne .clear
    call fi_heard
    jnc .r
    jmp short .clear
.b5:
    cmp al, FO_FADE
    jne .b4
    mov al, [fi_fade]
    cmp al, [fi_fadeto]
    jne .r
    cmp byte [fi_owed], 0
    jne .r
    jmp short .clear
.b4:                            ; a clip's one time over
    mov si, [fi_wclip]
    cmp byte [es:si + CL_QN], 0
    jne .r
    cmp byte [es:si + CL_ONE], 0
    jne .r
.clear:
    mov byte [fi_blk], 0
.op:
    cmp byte [fi_ops], 0
    je .r
    dec byte [fi_ops]
    mov si, [fi_scr]
    mov al, [es:si]
    inc si
    cmp al, FO_SONG
    ja .end
    mov bl, al
    xor bh, bh
    shl bx, 1
    call [fi_optab + bx]
    mov [fi_scr], si
    jmp .n
.end:
    mov si, [fi_scr0]
    mov [fi_scr], si
.r:
    ret
fi_optab:   dw fio_end, fio_cam, fio_pan, fio_wait, fio_play, fio_playw, fio_loop, fio_state
            dw fio_rate, fio_mood, fio_fade, fio_sfx, fio_maybe, fio_scene
            dw fio_oneof, fio_jump, fio_times, fio_next, fio_song

; each: ES:SI = its operands -> SI past them
fio_end:                        ; from the top: what the script left is put as it was
    call fi_asnew
    mov si, [fi_scr0]
    ret
fio_cam:
    call fi_clear
    jc fio_notyet
    mov byte [fi_blk], FO_CAM
    jmp short fio_pan.go
fio_pan:
    call fi_clear
    jc fio_notyet
.go:
    mov ax, [es:si]
    mov cx, [es:si + 2]
    mov dx, [es:si + 4]
    add si, 6
    jmp fi_go
fi_clear:                       ; may the camera go to the line at ES:SI? CF = 1: not yet - not all that is seen on its way is there
    cmp byte [fi_made], 0
    jne .r                      ; (CF = 0)
    cmp byte [fi_plated], 1
    jb .r
    mov ax, [fi_cam]
    mov dx, [es:si]
    cmp ax, dx
    jbe .s
    xchg ax, dx
.s:
    add dx, FI_VIEW             ; AX = the first line, DX = the last + 1
    mov bx, [fi_oclip]
.c:
    cmp bx, [fi_eclip]
    jae .r
    test byte [es:bx + CL_FIRST], 1
    jnz .n
    cmp [es:bx + CL_Y], dx
    jae .n
    mov cx, [es:bx + CL_Y]
    add cx, [es:bx + CL_H]
    cmp ax, cx
    jb .r                       ; (CF = 1)
.n:
    add bx, CL_SIZE
    jmp .c
.r:
    ret
fio_notyet:                     ; (the scene is not all there: the command is looked at again)
    dec si
    mov byte [fi_ops], 0
    ret
fio_wait:
    mov ax, [es:si]
    inc si
    inc si
    add ax, [fi_now]
    mov [fi_until], ax
    mov byte [fi_blk], FO_WAIT
    ret
fio_playw:
    call fio_play
    cmp byte [fi_ops], 0        ; (it waits for the clip to be made)
    je fio_play.r
    mov byte [fi_blk], FO_PLAYW
    ret
fio_play:
    call fi_clipat
    mov al, [es:bx + CL_FIRST]
    and al, 2
    or al, [fi_made]
    jnz .made
    dec si
    dec si
    jmp fio_notyet
.made:
    mov [fi_wclip], bx
    mov al, [es:bx + CL_QN]
    cmp al, 4
    jb .q
.r:
    ret
.q:
    inc byte [es:bx + CL_QN]
    xor ah, ah
    mov di, ax
    mov al, [es:si - 1]
    mov [es:bx + di + CL_Q], al
fi_wake:                        ; the clip ES:BX: does it stand? Its time is now, then
    cmp byte [es:bx + CL_SEQ], 0FFh
    jne fio_play.r
    mov di, [es:bx + CL_NO]
    mov ax, [fi_now]
    mov [fi_ct + di], ax
    ret
fio_loop:
    call fi_clipat
    mov al, [es:si - 1]
    mov [es:bx + CL_HOLD], al
    jmp fi_wake
fi_clipat:                      ; the clip of the operands: ES:BX, and SI past them
    mov al, CL_SIZE
    mul byte [es:si]
    add ax, [fi_oclip]
    mov bx, ax
    inc si
    inc si
    ret
fi_segat:
    mov al, SG_SIZE
    mul byte [es:si]
    add ax, [fi_oseg]
    mov bx, ax
    inc si
    ret
fio_state:
    call fi_segat
    mov al, [es:si]
    inc si
fi_state:                       ; the stretch ES:BX shows frame AL
    xor ah, ah
    mul word [es:bx + SG_STRIDE]
    cmp ax, [es:bx + SG_CUR]
    je .r
    mov [es:bx + SG_CUR], ax
    call fi_seen
    jc .r
    jmp fi_owe
.r:
    ret
fio_rate:
    call fi_segat
    mov ax, [es:si]
    inc si
    inc si
fi_rate:                        ; ...plays at AX units a frame. Keeps BX, CX, SI
    push cx
    push bx
    push ax
    call fi_dsave
    pop ax
    pop bx
    mov byte [fi_dn], 0
    mov [es:bx + SG_PER], ax
    add ax, [fi_now]
    mov [es:bx + SG_DUE], ax
    push bx
    call fi_dlist
    pop bx
    pop cx
    ret
fio_mood:
    mov al, [es:si]
    mov dx, [es:si + 1]
    add si, 3
    push si
    call fi_mood
    pop si
    ret
fio_fade:
    mov al, [es:si]
    mov dx, [es:si + 1]
    add si, 3
    mov byte [fi_blk], FO_FADE
    jmp fi_setfade
fio_sfx:
    mov al, [es:si]
    inc si
    xor ah, ah
    xor dx, dx
    push si
    push es
    call fs_sfx
    pop es
    pop si
.r:
    ret
fio_maybe:
    call fi_rand
    cmp al, [es:si]
    mov ax, [es:si + 1]
    lea si, [si + 3]
    jb .r
    add si, ax
.r:
    ret
fio_oneof:                      ; one of so many blocks
    mov al, [es:si]
    inc si
    call fi_upto                ; AX = 0 to that less 1
    shl ax, 1
    add si, ax
fio_jump:
    add si, [es:si]
    ret
fio_times:
    mov al, [es:si + 2]
    call fi_upto
    add al, [es:si + 1]
    mov bl, [es:si]
    xor bh, bh
    mov [fi_times + bx], al
    add si, 5
    or al, al
    jnz .r
    add si, [es:si - 2]         ; (none: past the block)
.r:
    ret
fio_next:
    mov bl, [es:si]
    xor bh, bh
    dec byte [fi_times + bx]
    jz .on
    sub si, [es:si + 1]
    ret
.on:
    add si, 3
    ret
fio_song:
    mov byte [fi_blk], FO_SONG
    ret

; fi_upto - AL = n, 1 to 255: AX = 0 to n - 1, by chance. Clobbers BL
fi_upto:
    mov bl, al
    call fi_rand
    mul bl
    mov al, ah
    xor ah, ah
    ret

fio_scene:
    call fi_named               ; AL = the file of that name, CF = 1 none here
    lea si, [si + 8]
    jc .r
    mov [fi_goto], al
    mov byte [fi_force], 0
    mov byte [fi_ops], 1        ; (nothing after it is run)
.r:
    ret

; fi_rand - AL = anything
fi_rand:
    mov ax, [fi_seed]
    shr ax, 1
    jnc .n
    xor ax, 0B400h
.n:
    mov [fi_seed], ax
    push dx
    push ax
    call fi_clock               ; (and when it is asked)
    pop dx
    xor al, dl
    pop dx
    ret

; fi_asnew - every rate, state and hold as the document has them, and the first mood. ES = the
; scene
fi_asnew:
    mov bx, [fi_oseg]
    mov cl, [fi_nseg]
.s:
    mov al, [es:bx + SG_KIND]
    cmp al, 2
    jne .c
    xor al, al
    call fi_state
.c:
    cmp al, 1
    jne .sn
    mov ax, [es:bx + SG_PER0]
    cmp ax, [es:bx + SG_PER]
    je .sn
    call fi_rate
.sn:
    add bx, SG_SIZE
    dec cl
    jnz .s
    mov bx, [fi_oclip]
    mov cl, [fi_nclip]
    or cl, cl
    jz .m
.l:
    mov al, [es:bx + CL_HOLD0]
    mov [es:bx + CL_HOLD], al
    call fi_wake
    add bx, CL_SIZE
    dec cl
    jnz .l
.m:
    mov ax, [fi_ma]
    cmp byte [fi_mix], 0
    je .a
    mov ax, [fi_mb]
.a:
    or ax, ax
    jz .r
    mov dx, 73                  ; (a second)
    jmp fi_mood
.r:
    ret

; =============================================================================
; THE SOUND
; =============================================================================

; fi_sound - the sequencer, for the time since it was last called. A song's last row is a silence that it loops on
; (tools/fsmusic.py): there it is over, and fi_silence has what follows
fi_sound:
    mov byte [fi_sowed], 0
    call fi_clock
    mov ax, [fi_clk]
    mov dx, [fi_clk + 2]
    mov bx, ax
    mov cx, dx
    sub ax, [fi_sclk]
    sbb dx, [fi_sclk + 2]
    mov [fi_sclk], bx
    mov [fi_sclk + 2], cx
    cmp byte [fi_snd], 0
    je .r
..@fi_t_snd0:
    call fs_frame
..@fi_t_snd1:
    cmp byte [fi_sil], 0
    jne .r
    call fi_heard
    jc .r
    mov al, [fs_ord]
    inc al
    cmp al, [fs_olen]
    jb .r
..@fi_t_over_song:
    mov byte [fi_sil], 1
    mov ax, [fi_now]
    mov [fi_silt], ax
.r:
    ret

; fi_heard - is there music? CF = 1: none
fi_heard:
    cmp byte [fi_nomus], 0
    jne .no
    cmp byte [fi_snd], 0
    je .no
    cmp byte [fs_live], 1       ; (CF = 1: no song plays)
    ret
.no:
    stc
    ret

; -----------------------------------------------------------------------------
; fi_silence - BETWEEN TWO SONGS: a second and a half of nothing; and in it the next scene's file is read, a
; second a read, two of them at the most (fiload.inc fi_ahead). Without music there is no
; silence to wait for: then a read now and then. Called between two refreshes
; -----------------------------------------------------------------------------
FI_SILENCE  equ 1750            ; units of 1,024 counts: 1.5 s
FI_SILMAX   equ 1300            ; ...no read is begun later than this into it
FI_RDEVERY  equ 23300           ; ...20 s
fi_silence:
    mov ax, [fi_now]
    cmp byte [fi_sil], 0
    jne .sil
    call fi_heard
    jnc .r
    sub ax, [fi_silt]
    cmp ax, FI_RDEVERY
    jb .r
    call fi_ahead
    mov ax, [fi_now]
    mov [fi_silt], ax
.r:
    ret
.sil:
    sub ax, [fi_silt]
    cmp ax, FI_SILMAX
    jae .late
    call fi_ahead
    jnc .r                      ; (one was made, and there may be time for another)
.late:
    mov ax, [fi_now]
    sub ax, [fi_silt]
    cmp ax, FI_SILENCE
    jb .r
    cmp byte [fi_leaving], 0    ; (a scene that is being left: the next song begins with the next)
    jne .r
    cmp byte [fi_goto], 0FFh
    jne .r
fi_goon:                        ; the next song
    call fi_nextsong
    jmp fi_playsong

; fi_nextsong, fi_prevsong - [fi_song] moved on or back: DX = its segment
fi_nextsong:
    mov al, [fi_song]
    inc al
    cmp al, [fi_nsong]
    jb fi_songat
    xor al, al
    jmp short fi_songat
fi_prevsong:
    mov al, [fi_song]
    or al, al
    jnz .d
    mov al, [fi_nsong]
.d:
    dec al
fi_songat:
    mov [fi_song], al
    xor ah, ah
    mov bx, ax
    shl bx, 1
    mov dx, [fi_songs + bx]
    ret

; fi_playsong - DX = a song's segment: from its top, now (unless the music is off)
fi_playsong:
    mov byte [fi_sil], 0
    cmp byte [fi_nomus], 0
    je .on
    xor dx, dx
.on:
    jmp fs_song

; =============================================================================
; THE KEYS
; =============================================================================

; fi_keys - what has been typed. The keyboard's buffer is looked at every fourth refresh
fi_keys:
    inc byte [fi_kn]
    test byte [fi_kn], 3
    jnz fi_keysnow.r
fi_keysnow:                     ; (the loader's way in, between two reads)
.l:
    mov ah, 1
    int 16h
    jz .r
    xor ah, ah
    int 16h
    call fi_key
    jmp .l
.r:
    ret

fi_key:                         ; AL = the character, AH = the scancode
    cmp al, 27
    jne .k1
    mov byte [fi_quit], 1
    ret
.k1:
    cmp al, ' '
    je .pause
    cmp ah, 48h
    je .arrow
    cmp ah, 50h
    je .arrow
    cmp al, '1'
    jb .k2
    cmp al, '9'
    ja .k2
    sub al, '1'
    cmp al, [fi_nfile]
    jae .r
    mov [fi_goto], al
    mov byte [fi_force], 1      ; (now, and not when the song is over)
    ret
.arrow:
    jmp fi_take
.k2:
    or al, 20h
    cmp al, 'n'
    je .next
    cmp al, 'p'
    je .prev
    cmp al, 'm'
    je .music
    cmp al, 'f'
    jne .r
    mov byte [fi_quit], 1
.r:
    ret
.next:
%ifdef FI_CARDS                 ; (the next card with it, if it is made)
    cmp byte [pc_ready], 0FFh
    je .song
    mov byte [pc_skip], 1
    ret
.song:
%endif
    call fi_nextsong
    jmp fi_playsong
.prev:
    call fi_prevsong
    jmp fi_playsong
.music:
    xor byte [fi_nomus], 1
    mov al, [fi_song]
    call fi_songat
    jmp fi_playsong
.pause:                         ; everything stands, the picture and the sound
    xor byte [fi_stand], 1
    jz .go
    jmp fs_pause
.go:
    jmp fs_resume
