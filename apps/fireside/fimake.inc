; =============================================================================
; os8088 - apps/fireside/fimake.inc - THE CLIPS ARE MADE (docs/FIRESIDE-SPEC.md 7.3)
;
; %included by fireside.asm. On the disk there are a clip's POSES, each as what makes it from another one, and which steps
; go between them. The poses are drawn here, in the RAM behind the cels, a byte a pixel; a step's cels are taken off two of
; them where they differ, with their records and the step's. tools/fspack.py (`Card`) does the same on the host, number
; for number, and `Scene.make` has laid it out: which poses are there at once, and where.
;
; Four lists are read side by side from the loader's buffer: the program (mk_ctl), and for the poses' lines where a stretch
; begins (mk_skip), how long it is (mk_cnt), and the pixels (mk_pix).
; =============================================================================

MK_SPARE    equ 120             ; counts, a line and a half of the beam's: how far from it a step stays (fspack.py)
MK_LEG      equ 7500            ; clocks between two looks at the clock (fi_poll)
MK_RUNS     equ 252             ; runs of a cel (fspack.py: 250 are the most)

; mk_byte - AL = the program's next byte. Clobbers ES, SI
mk_byte:
    mov es, [fi_work]
    mov si, [mk_ctl]
    mov al, [es:si]
    inc word [mk_ctl]
    ret

mk_word:                        ; AX = its next word
    call mk_byte
    mov ah, [es:si + 1]
    inc word [mk_ctl]
    ret

; mk_pay - AX = the clocks that what follows takes, about: the clock is looked at when a leg is over. Keeps every register
mk_pay:
    sub [mk_bud], ax
    jl .due
    ret
.due:
    call fi_poll
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    push es
    mov bp, ax
    mov cl, 2
    shr bp, cl                  ; BP = counts
    mov bx, MK_LEG / 4
    cmp byte [fi_lit], 0
    je .set
.look:
    call fi_clock
    mov bx, FT_REF - 800        ; (a tick of the kernel's fits in there)
    sub bx, ax                  ; BX = the counts to the blank
    jb .blank
    cmp bx, bp
    jae .room
.blank:                         ; (too few for it)
    push bp
    call fi_frame
    pop bp
    jmp .look
.room:
    cmp bx, MK_LEG / 4
    jbe .set
    mov bx, MK_LEG / 4
.set:
    sub bx, bp                  ; (what is left of the leg behind this)
    jae .left
    xor bx, bx
.left:
    mov cl, 2
    shl bx, cl
    mov [mk_bud], bx
    pop es
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; -----------------------------------------------------------------------------
; fi_program - the program run until the pixels that are here are used up
; -----------------------------------------------------------------------------
fi_program:
    mov word [fi_near], FT_REF - 900
    call .next
    mov word [fi_near], FT_REF - FI_PIECE
    mov word [mk_bud], 0
    clc
    ret
.next:
    mov ax, 400
    call mk_pay
    call mk_byte
    cmp al, 2
    je .pose
    cmp al, 1
    je .clip
    cmp al, 6
    je .whole
    cmp al, 5
    je .ready
    jb .end                     ; (0: that is all; 4: another chunk of pixels follows)
    ; --- a step, or two: between the pose that was made last and the one at a place
    mov bl, al
    sub bl, 16
    and bx, 31                  ; BX = the place of the other one
    mov si, [mk_now]
    mov dl, [mk_made]
    mov dh, [mk_hold + bx]
    shl bx, 1
    shl si, 1
    mov [mk_pa], bx
    mov [mk_pb], si
    mov bx, [mk_slot + bx]
    mov si, [mk_slot + si]
    mov [mk_a], bx              ; (which is which matters to nobody: they are looked at where they differ)
    mov [mk_b], si
    mov byte [mk_ways], 2
    cmp al, 48
    jb .go                      ; ...from that one to this,
    cmp al, 80
    jb .from
    mov byte [mk_ways], 4       ; ...or that way and then back,
    mov [mk_src + 2], bx
    mov [mk_dto + 2], dh
    jmp short .go
.from:                          ; ...or from this to that one
    mov si, bx
    mov dl, dh
.go:
    mov [mk_src], si
    mov [mk_dto], dl
    call mk_step
    jmp .next
.end:
    ret
.pose:
    call mk_pose
    jmp .next
.ready:                         ; a clip may move: its hold is made
    mov dl, 1
    jmp short .flag
.whole:                         ; ...and may play: it is all there
    mov dl, 2
.flag:
    call mk_byte
    mov ah, CL_SIZE
    mul ah
    add ax, [ld_oclip]
    mov bx, ax
    mov es, [ld_sc]
    or [es:bx + CL_FIRST], dl
    jmp .next

    ; --- a clip: its box, where its poses will lie, which planes of which cells are its own; and its home, off the card
.clip:
    call mk_byte
    mov ah, CL_SIZE
    mul ah
    add ax, [ld_oclip]
    mov bx, ax
    mov es, [ld_sc]
    mov ax, [es:bx + CL_Y]
    mov dx, 80
    mul dx
%ifdef FI_CARDS
    add ax, [ld_page]
%endif
    mov [mk_ad], ax
    mov ax, [es:bx + CL_H]
    mov [mk_h], ax
    mov ax, [es:bx + CL_OSTEP]
    mov [mk_st], ax
    call mk_byte
    xor ah, ah
    add [mk_ad], ax             ; the address of its first cell
    call mk_byte
    mov [mk_wide], ax
    shl ax, 1
    mov [mk_words], ax
    shl ax, 1
    mov [mk_rowb], ax
    mul word [mk_h]
    mov [mk_ext], ax            ; behind a pose's lines: where each has something that is not home's, two bytes
    push ds
    pop es
    mov di, mk_hold
    mov cx, 32 / 2
    xor ax, ax
    cld
    rep stosw                   ; (no place has a pose)
    call mk_byte
    mov [mk_band], al
    call mk_byte
    mov cl, al
    xor ch, ch
    mov di, mk_slot
.slot:
    push cx
    call mk_word
    call mk_seg
    mov [di], dx
    inc di
    inc di
    pop cx
    loop .slot
    call mk_byte
    mov [mk_nmask], al
    mov byte [mk_masks], 15
    or al, al
    jz .home
    mov cl, al
    xor ch, ch
    mov di, mk_masks + 1
.mask:
    call mk_byte
    mov [di], al
    inc di
    loop .mask
    call mk_word
    call mk_seg
    mov [mk_attr], dx
    mov ax, [mk_wide]
    mul word [mk_h]
    mov dx, ax                  ; DX = cells
    xor di, di
.at:
    call fi_poll
    call mk_word                ; AL = how many, AH = what
    mov cl, al
    xor ch, ch
    mov al, ah
    mov es, [mk_attr]
    cld
    rep stosb
    cmp di, dx
    jb .at
    mov dx, [mk_h]              ; behind them a byte a line: is any of its cells not all ours?
    mov bx, di
    xor di, di
.row:
    mov ax, [mk_wide]
    mov cl, 4
    shl ax, cl
    add ax, 300
    call mk_pay
    mov cx, [mk_wide]
    mov ax, 15
    repe scasb
    je .own
    inc ah
.own:
    add di, cx
    mov [es:bx], ah
    inc bx
    dec dx
    jnz .row
.home:
    mov byte [mk_made], 0
    mov es, [mk_slot]
    xor bx, bx                  ; BX = the plane
.hp:
    mov dx, 3CEh                ; (who draws does not change the plane that is read)
    mov al, 4
    mov ah, bl
    out dx, ax
    mov si, [mk_ad]
    mov di, bx
    mov bp, [mk_h]
.hl:
    call fi_poll
    push si
    mov cx, [mk_wide]
    push ds
    mov ds, [fi_vseg]
    cld
.hc:
    movsb
    add di, 3
    loop .hc
    pop ds
    pop si
    add si, 80
    dec bp
    jnz .hl
    inc bx
    cmp bl, 4
    jb .hp
    mov di, [mk_ext]            ; (home: nothing anywhere)
    mov cx, [mk_h]
    mov [mk_top], cx
    mov word [mk_bot], 0
    mov ax, 00FFh
    rep stosw
    jmp .next

; mk_seg - AX = a place among the scene's cels, in paragraphs from the first one's: DX = a segment there. Keeps DI
mk_seg:
    push di
    add ax, [ld_store]
    mov dx, [ld_sc]
    xor cx, cx
    mov bl, SEG_SUB
    call OSAPI_SEG
    pop di
    ret

; -----------------------------------------------------------------------------
; mk_pose - a pose is made from another one. A line of it is that one's (128), home's (129), or home's with a
; piece of a line of the other's over it, from dx to the right and dy below (131: the way is new, 130: it is
; the last line's); under 128, so many lines are the other's as they are. Then what is wrong with it, a
; stretch after another: home's again, or off the disk
; -----------------------------------------------------------------------------
mk_pose:
    call mk_byte
    xor ah, ah
    mov [mk_now], ax
    mov bx, ax
    cmp byte [mk_hold + bx], 0  ; (a place that had none yet: home, that a pose may be told by what is not)
    jne .had
    push bx
    shl bx, 1
    mov ax, [mk_h]
    mov [mk_top + bx], ax
    mov word [mk_bot + bx], 0
    mov dx, ax
    mov es, [mk_slot + bx]
    xor si, si
    xor di, di
.virgin:
    mov ax, [mk_words]
    mov cl, 5
    shl ax, cl
    add ax, 200
    call mk_pay
    mov cx, [mk_words]
    push ds
    mov ds, [mk_slot]
    cld
    rep movsw
    pop ds
    dec dx
    jnz .virgin
    mov ax, 00FFh
    mov cx, [mk_h]
    rep stosw
    pop bx
.had:
    inc byte [mk_made]
    mov al, [mk_made]
    mov [mk_hold + bx], al
    shl bx, 1
    mov ax, [mk_slot + bx]
    mov [mk_b], ax              ; the one that is made
    mov cx, [mk_top + bx]
    mov dx, [mk_bot + bx]
    call mk_byte
    mov bl, al
    xor bh, bh
    shl bx, 1
    mov ax, [mk_slot + bx]
    mov [mk_a], ax              ; the one it is made from
    cmp cx, [mk_top + bx]       ; the lines where either has something that is not home's
    jbe .t
    mov cx, [mk_top + bx]
.t:
    mov [mk_from0], cx
    cmp dx, [mk_bot + bx]
    jae .b
    mov dx, [mk_bot + bx]
.b:
    mov [mk_to0], dx
    mov ax, [mk_h]
    mov [mk_ntop], ax
    xor ax, ax
    mov [mk_nbot], ax
    mov [mk_y], ax
    mov [mk_off], ax            ; the line's first byte
    mov [mk_lo], ax             ; (and mk_hi)
    mov [mk_x0], al
    mov ax, [mk_ext]
    mov [mk_yext], ax
.line:
    call mk_byte
    or al, al
    js .one
    mov cl, al
    xor ch, ch
    or al, al
    jnz .same
    mov cx, [mk_h]              ; (0: and the rest of them)
    sub cx, [mk_y]
.same:                          ; CX lines as they are: those that lie over or under both have nothing to be copied
    push ax
.sl:
    jcxz .sx
    mov ax, [mk_y]
    cmp ax, [mk_to0]
    jae .over
    mov dx, [mk_from0]
    sub dx, ax
    jbe .his1
    cmp dx, cx                  ; (DX lines over the first)
    jbe .skip
.over:
    mov dx, cx
.skip:
    sub cx, dx
    add [mk_y], dx
    add [mk_yext], dx
    add [mk_yext], dx
    mov ax, [mk_rowb]
    mul dx
    add [mk_off], ax
    jmp .sl
.his1:
    push cx
    mov ax, [mk_a]
    call .copy
    call .down
    pop cx
    dec cx
    jmp .sl
.sx:
    pop ax
    or al, al
    jnz .line
    mov bx, [mk_now]
    shl bx, 1
    mov ax, [mk_ntop]
    mov [mk_top + bx], ax
    mov ax, [mk_nbot]
    mov [mk_bot + bx], ax
    ret
.one:
    push ax
    mov ax, [mk_rowb]           ; (about: how much of it is wrong nobody knows yet)
    mov cl, 3
    shl ax, cl
    add ax, 3000
    call mk_pay
    pop ax
    cmp al, 129
    jb .his
    push ax
    mov ax, [mk_slot]
    call .copy
    pop ax
    cmp al, 129
    je .wrong
    cmp al, 130
    je .way
    call mk_word
    mov [mk_dx], ax             ; (and mk_dy)
.way:
    call mk_word
    add [mk_lo], al
    add [mk_hi], ah
    mov al, [mk_dy]             ; the line it comes from
    cbw
    add ax, [mk_y]
    js .wrong
    cmp ax, [mk_h]
    jae .wrong
    mul word [mk_rowb]
    mov bx, ax                  ; BX = its first byte
    mov al, [mk_dx]
    cbw
    mov dx, ax                  ; DX = how far
    mov al, [mk_lo]
    xor ah, ah
    shl ax, 1
    shl ax, 1
    add ax, dx
    jns .u
    xor ax, ax
.u:
    mov si, ax                  ; SI = from
    mov al, [mk_hi]
    xor ah, ah
    shl ax, 1
    shl ax, 1
    add ax, dx
    cmp ax, [mk_rowb]
    jle .v
    mov ax, [mk_rowb]
.v:
    sub ax, si
    jle .laid
    mov cx, ax
    mov di, si
    sub di, dx
    add di, [mk_off]
    add si, bx
    mov es, [mk_b]
    push ds
    mov ds, [mk_a]
    cld
    rep movsb
    pop ds
.laid:
    mov ax, [mk_lo]             ; (and mk_hi)
    mov es, [mk_b]
    mov di, [mk_yext]
    mov [es:di], ax
    jmp short .wrong
.his:
    mov ax, [mk_a]
    call .copy
.wrong:                         ; DS:BX = where the next stretch begins, DS:BP = its length, DS:DX = the pixels,
    mov bx, [mk_skip]           ; ES:DI = the line, so far
    mov bp, [mk_cnt]
    mov dx, [mk_pix]
    mov di, [mk_off]
    mov es, [fi_work]
    mov al, [es:bx]
    inc bx
    cmp al, 255
    je .le
    add al, [mk_x0]             ; (the first of a line is counted from where the last one's was, of 255)
    adc al, 0
    cmp al, 255
    jne .x0
    xor al, al
.x0:
    mov [mk_x0], al
    mov es, [mk_b]
    push ds
    mov ds, [fi_work]
    xor cx, cx
    cld
    jmp short .go
.s:
    mov al, [bx]
    inc bx
    cmp al, 255
    je .se
.go:
    xor ah, ah
    add di, ax
    mov cl, [ds:bp]
    inc bp
    or cl, cl
    js .home
    mov si, dx
    rep movsb
    mov dx, si
    jmp .s
.home:
    and cl, 127
    mov si, di
    mov ds, [cs:mk_slot]
    rep movsb
    mov ds, [cs:fi_work]
    jmp .s
.se:
    pop ds
    sub di, [mk_off]            ; the line has something as far as this, and from its first stretch on
    add di, 3
    mov cl, 2
    shr di, cl
    mov ax, di                  ; AL = the end
    mov ah, [mk_x0]
    shr ah, cl
    mov di, [mk_yext]
    cmp ah, [es:di]
    jae .lo
    mov [es:di], ah
.lo:
    cmp al, [es:di + 1]
    jbe .le
    mov [es:di + 1], al
.le:
    mov [mk_skip], bx
    mov [mk_cnt], bp
    mov [mk_pix], dx
    call .down
    jmp .line

.copy:                          ; the line of the pose at AX, as far as that or what lies here is not home's
    mov di, [mk_yext]
    mov es, ax
    mov dx, [es:di]
    mov es, [mk_b]
    mov cx, [es:di]
    mov [es:di], dx
    cmp dl, cl
    jae .c1
    mov cl, dl
.c1:
    cmp dh, ch
    jbe .c2
    mov ch, dh
.c2:
    sub ch, cl
    ja .c3
    mov ax, 600
    jmp mk_pay
.c3:
    mov dx, ax
    mov al, ch                  ; AX = cells, CX = the first of them
    xor ah, ah
    xor ch, ch
    push ax
    mov bx, ax
    mov ah, al
    xor al, al
    shr ax, 1
    shr ax, 1                   ; (64 clocks each)
    add ax, 1500
    call mk_pay
    pop ax
    mov si, cx
    shl si, 1
    shl si, 1
    add si, [mk_off]
    mov di, si
    mov cx, ax
    shl cx, 1
    push ds
    mov ds, dx
    cld
    rep movsw
    pop ds
    ret
.down:                          ; the line is done: has it something?
    mov es, [mk_b]
    mov di, [mk_yext]
    mov ax, [es:di]
    mov dx, [mk_y]
    cmp al, ah
    jae .d
    cmp dx, [mk_ntop]
    jae .n1
    mov [mk_ntop], dx
.n1:
    inc dx
    mov [mk_nbot], dx
.d:
    inc word [mk_y]
    add word [mk_yext], 2
    mov ax, [mk_rowb]
    add [mk_off], ax
    ret

; -----------------------------------------------------------------------------
; mk_step - THE STEP between the poses in [mk_a] and [mk_b], or the step and the one back ([mk_ways], twice): to the pose in
; [mk_src], whose number is [mk_dto]. Its cels, and its record. A band of lines after another; in each the cells that differ
; and are ours alone, then those with another clip's pixels, a mask after another. In a line they are a run, with one or two
; between that do not differ and may be written
; -----------------------------------------------------------------------------
mk_step:
    xor ax, ax
    mov [mk_nc], ax
    mov [mk_cum], ax
    mov [mk_cum + 2], ax
    mov [mk_nr], ax
    mov [mk_cells], ax
    mov ax, -32000
    mov [mk_m1], ax
    mov [mk_m1 + 2], ax
    neg ax
    mov [mk_m2], ax
    mov [mk_m2 + 2], ax
    mov bx, [mk_pa]             ; from the first line where either has something of its own, or the band's that is in, to the last
    mov si, [mk_pb]
    mov ax, [mk_bot + bx]
    cmp ax, [mk_bot + si]
    jae .bot
    mov ax, [mk_bot + si]
.bot:
    mov [mk_yend], ax
    mov ax, [mk_top + bx]
    cmp ax, [mk_top + si]
    jbe .top
    mov ax, [mk_top + si]
.top:
    xor dx, dx
    mov cl, [mk_band]
    xor ch, ch
    div cx
    mul cx
    mov [mk_y], ax
    cmp ax, [mk_yend]
    jae .recs
    mov cx, ax
    mul word [mk_rowb]
    mov [mk_off], ax
    mov ax, 80
    mul cx
    add ax, [mk_ad]
    mov [mk_rad], ax
.band:
    mov al, [mk_band]
    xor ah, ah
    add ax, [mk_y]
    cmp ax, [mk_yend]
    jbe .be
    mov ax, [mk_yend]
.be:
    mov [mk_ye], ax
    mov byte [mk_mi], 0
.mask:
    push word [mk_y]
    push word [mk_off]
    push word [mk_rad]
    mov bx, [mk_y]
    shl bx, 1
    add bx, [mk_ext]
.line:                          ; BX = where the two poses have something of theirs in the line
    mov es, [mk_a]
    mov ax, [es:bx]
    mov es, [mk_b]
    mov dx, [es:bx]
    cmp dl, al
    jae .lo
    mov al, dl
.lo:
    cmp dh, ah
    jbe .hi
    mov ah, dh
.hi:
    cmp al, ah
    jae .none
    push bx
    call mk_line
    pop bx
.none:
    sub word [mk_bud], 240
    jge .paid
    xor ax, ax
    call mk_pay
.paid:
    inc bx
    inc bx
    mov ax, [mk_rowb]
    add [mk_off], ax
    add word [mk_rad], 80
    inc word [mk_y]
    mov ax, [mk_y]
    cmp ax, [mk_ye]
    jb .line
    cmp word [mk_nr], 0
    je .mn
    call mk_cel
.mn:
    mov al, [mk_mi]
    cmp al, [mk_nmask]
    jae .next
    inc byte [mk_mi]
    pop word [mk_rad]
    pop word [mk_off]
    pop word [mk_y]
    jmp .mask
.next:
    add sp, 6
    mov ax, [mk_y]
    cmp ax, [mk_yend]
    jb .band
.recs:                          ; --- its record, and that of the way back
    xor bx, bx
.rec:
    mov es, [ld_sc]
    mov di, [mk_st]
    mov al, [mk_dto + bx]
    mov ah, [mk_nc]
    mov [es:di + ST_TO], ax
    mov ax, [mk_list]
    mov [es:di + ST_LIST], ax
    mov ax, [mk_cum + bx]
    mov [es:di + ST_COST], ax
    mov ax, [mk_m1 + bx]
    mov dx, [mk_m2 + bx]
    mov cx, dx
    add cx, FT_REF - 4000       ; does it take longer than the beam gives, or all but?
    jo .short                   ; (over 32,767: it does not)
    cmp ax, cx
    jle .short
    xor dx, dx
    mov cx, 1
    jmp short .put
.short:
    sub dx, MK_SPARE
    xor cx, cx
.put:
    add ax, MK_SPARE
    mov [es:di + ST_M1], ax
    mov [es:di + ST_M2], dx
    mov [es:di + ST_LONG], cx
    add word [mk_st], ST_SIZE
    mov cx, [mk_nc]
    mov di, [mk_list]
    add di, cx
    add di, cx
    mov [mk_list], di
    inc bx
    inc bx
    cmp bl, [mk_ways]
    jae .r
    mov si, mk_back             ; (its list was gathered here)
    cld
    rep movsw
    jmp .rec
.r:
    ret

; mk_line - the runs of one line, from the cell AL to AH: DS:SI against ES:DI, two pixels at a time as long as they are the same
mk_line:
    mov bx, ax
    sub al, ah
    neg al
    mov ah, 160
    mul ah
    add ax, 1300
    call mk_pay
    mov al, bh
    xor ah, ah
    mov dx, ax
    xor bh, bh
    shl bx, 1
    shl bx, 1
    shl dx, 1
    shl dx, 1
    mov ax, [mk_off]
    add dx, ax                  ; DX = the last one's end
    add ax, bx
    mov si, ax
    mov byte [mk_mixed], 0
    cmp byte [mk_nmask], 0
    je .go
    push dx
    mov ax, [mk_wide]
    mul word [mk_h]
    pop dx
    add ax, [mk_y]
    mov bx, ax
    mov es, [mk_attr]
    mov al, [es:bx]
    mov [mk_mixed], al
    or al, al
    jnz .go
    cmp [mk_mi], al             ; (a line that is all ours has nothing for the other masks)
    jne .r
.go:
    mov es, [mk_b]
.scan:
    mov di, si
    mov cx, dx
    sub cx, si
    jbe .r
    shr cx, 1
    push ds
    mov ds, [mk_a]
    cld
    repe cmpsw
    pop ds
    je .r
    dec si
    dec si
    and si, 0FFFCh              ; SI = the first cell that differs
    cmp byte [mk_mixed], 0
    jne .attr
    mov bx, si                  ; --- the run: BX = the cell that is looked at, BP = the end so far, CX = cells since
    push ds
    mov ds, [mk_a]
.in:
    lea bp, [bx + 4]
    xor cx, cx
.on:
    add bx, 4
    cmp bx, dx
    jae .out
    mov ax, [bx]
    cmp ax, [es:bx]
    jne .in
    mov ax, [bx + 2]
    cmp ax, [es:bx + 2]
    jne .in
    inc cx
    cmp cx, 3
    jb .on
.out:
    pop ds
.close:                         ; SI = its first cell, BP = its end, BX = where to go on
    push bx
    push dx
    call mk_run
    pop dx
    pop si
    mov es, [mk_b]
    jmp .scan
.r:
    ret
    ; --- the same with cells that are not all ours: [mk_attr] has the planes of each
.attr:
    mov bl, [mk_mi]
    xor bh, bh
    mov al, [mk_masks + bx]
    mov [mk_m], al
    mov bx, si
    call .whose
    cmp al, [mk_m]
    je .his
    add si, 4                   ; (another mask's: not now)
    jmp .scan
.his:
    lea bp, [bx + 4]
    mov byte [mk_gap], 0
.aon:
    add bx, 4
    cmp bx, dx
    jae .close
    push ds
    mov ds, [mk_a]
    mov ax, [bx]
    mov cx, [bx + 2]
    pop ds
    cmp ax, [es:bx]
    jne .adiff
    cmp cx, [es:bx + 2]
    jne .adiff
    cmp byte [mk_m], 15
    jne .close
    call .whose
    cmp al, 15
    jne .close
    inc byte [mk_gap]
    cmp byte [mk_gap], 3
    jb .aon
    jmp .close
.adiff:
    call .whose
    cmp al, [mk_m]
    je .his
    jmp .close
.whose:                         ; AL = the planes of the cell at BX
    push es
    push bx
    shr bx, 1
    shr bx, 1
    mov es, [mk_attr]
    mov al, [es:bx]
    pop bx
    pop es
    ret

; mk_run - a run from the byte SI to BP of the line: into the cel that is being gathered, or a new one if it begins over
; 255 addresses behind the last
mk_run:
    mov ax, si
    sub ax, [mk_off]
    shr ax, 1
    shr ax, 1
    add ax, [mk_rad]            ; AX = its address
    cmp word [mk_nr], 0
    je .new
    mov dx, ax
    sub dx, [mk_last]
    or dh, dh
    jz .add
    push ax
    push si
    push bp
    call mk_cel
    pop bp
    pop si
    pop ax
.new:
    mov [mk_di], ax
    mov dx, [mk_y]
    mov [mk_r0], dx
    xor dx, dx
.add:                           ; DL = the cells that are skipped
    mov cx, bp
    sub cx, si
    shr cx, 1
    shr cx, 1                   ; CX = the run's
    mov bx, [mk_nr]
    shl bx, 1
    mov dh, cl
    mov [mk_runs + bx], dx
    mov [mk_from + bx], si
    inc word [mk_nr]
    add [mk_cells], cx
    add ax, cx
    mov [mk_last], ax
    mov dx, [mk_y]
    inc dx
    mov [mk_r1], dx
    ret

; -----------------------------------------------------------------------------
; mk_cel - the cel that was gathered, and the one of the way back: the program says whether it is new, and for which memory, or
; which one it is. New, it is written there out of the pose in [mk_src], with its record. Either way it goes on the step's
; list, and the step's times are reckoned on (fspack.py Clip.window)
; -----------------------------------------------------------------------------
mk_cel:
    mov bx, [mk_nr]
    mov al, 120
    mul bl
    add ax, 1500
    call mk_pay
    shl bx, 1
    mov word [mk_runs + bx], 0
    mov bl, [mk_mi]
    xor bh, bh
    mov al, [mk_masks + bx]
    mov [mk_m], al
    mov ax, [mk_cells]          ; a plane of it, in clocks
    mov cx, 58
    mul cx
    mov bx, ax
    mov ax, [mk_nr]
    mov cl, 200
    mul cx
    add ax, bx
    mov [mk_pcost], ax
    xor bp, bp                  ; BP = the way, twice
.way:
    mov ax, 2200
    call mk_pay
    call mk_byte
    cmp al, 2
    jb .new
    je .after
    call mk_word
    jmp short .known
.after:
    mov ax, [mk_said]
    inc ax
.known:
    mov [mk_said], ax
    call .rec
    mov al, [es:bx + CE_VRAM]
    call .clocks
    jmp .timed
.new:
    mov [mk_v], al
    mov ax, [mk_ncel]
    inc word [mk_ncel]
    call .rec                   ; ES:BX = its record
    mov ax, [mk_di]
    mov [es:bx + CE_DI], ax
    mov al, [mk_v]              ; (0 is video memory, as CE_VRAM's 1)
    xor al, 1
    push ax
    call .clocks                ; AX = clocks
    mov cx, ax
    shr cx, 1
    shr cx, 1                   ; CX = counts
    pop ax
    mov dx, cx
    shr dx, 1
    shr dx, 1
    mov di, dx
    shr di, 1                   ; a quarter, an eighth
    or al, al
    jnz .cv
    shr di, 1
    add di, dx
.cv:
    add di, cx
    mov [es:bx + CE_COST], di
    or al, al
    jz .ram
    ; --- in video memory: the runs, on every plane; then the cells
    mov ah, 1
    mov al, [mk_m]
    mov [es:bx + CE_MASK], ax
    mov ax, [mk_vat]
    mov [es:bx + CE_AT], ax
    push bx
    mov di, ax
    mov dx, 3C4h
    mov ax, 0F02h
    out dx, ax
    mov es, [fi_vseg]
    mov si, mk_runs
    xor cx, cx
    cld
.k:
    lodsw
    stosw
    mov cl, ah
    jcxz .kx
    add di, cx
    jmp .k
.kx:
    push di                     ; (the next one's place)
    xor bx, bx
.vp:
    mov ax, [mk_pcost]
    call mk_pay
    mov dx, 3C4h
    mov cx, bx
    mov ax, 0102h
    shl ah, cl
    out dx, ax
    mov di, [mk_vat]
    mov dx, 2                   ; (the runs' own bytes lie between)
    call mk_plane
    inc bx
    cmp bl, 4
    jb .vp
    pop word [mk_vat]
    pop bx
    jmp .made
    ; --- in RAM: how many runs, and they, and a plane of cells after another
.ram:
    mov al, [mk_m]
    call .planes                ; CX
    mov ax, [mk_cells]
    mul cx
    add ax, [mk_nr]
    add ax, [mk_nr]
    add ax, 3                   ; AX = its bytes
    mov dx, [mk_rat]
    add dx, ax
    jc .seg
    cmp dx, FT_RSEGP * 16
    jbe .fits
.seg:
    mov word [mk_rat], 0        ; (the next segment)
    add byte [mk_rs], 2
    mov dx, ax
.fits:
    mov di, [mk_rat]
    mov [mk_rat], dx
    mov [es:bx + CE_AT], di
    mov al, [mk_m]
    mov ah, [mk_rs]
    mov [es:bx + CE_MASK], ax
    push bx
    mov bl, ah
    xor bh, bh
    mov es, [ld_rseg + bx]
    mov ax, [mk_nr]
    mov cx, ax
    inc cx
    mov si, mk_runs
    cld
    stosb
    rep movsw
    xor bx, bx
.rp:
    mov al, [mk_m]
    mov cl, bl
    inc cx
    shr al, cl
    jnc .rn
    mov ax, [mk_pcost]
    call mk_pay
    xor dx, dx
    call mk_plane
.rn:
    inc bx
    cmp bl, 4
    jb .rp
    pop bx
.made:
    mov es, [ld_sc]
    mov al, [es:bx + CE_VRAM]
    call .clocks
.timed:                         ; AX = its clocks, BX = its record
    shr ax, 1
    shr ax, 1
    push ax
    mov di, [mk_nc]
    shl di, 1
    or bp, bp
    jnz .back
    add di, [mk_list]           ; (ES = the scene's still)
    mov [es:di], bx
    jmp short .on
.back:
    mov [mk_back + di], bx
.on:
    mov ax, [mk_r1]
    call .beam
    mov dx, [ds:bp + mk_cum]
    call .diff
    cmp ax, [ds:bp + mk_m1]
    jle .m1
    mov [ds:bp + mk_m1], ax
.m1:
    pop ax
    add ax, [ds:bp + mk_cum]
    jc .far
    cmp ax, 48000
    jbe .cum
.far:
    mov ax, 48000
.cum:
    mov [ds:bp + mk_cum], ax
    mov dx, ax
    shr ax, 1
    shr ax, 1
    add dx, ax
    shr ax, 1
    shr ax, 1
    add dx, ax
    push dx
    mov ax, [mk_r0]
    call .beam
    pop dx
    call .diff
    cmp ax, [ds:bp + mk_m2]
    jge .m2
    mov [ds:bp + mk_m2], ax
.m2:
    inc bp
    inc bp
    mov ax, bp
    cmp al, [mk_ways]
    jb .way
    inc word [mk_nc]
    xor ax, ax
    mov [mk_nr], ax
    mov [mk_cells], ax
    ret

.rec:                           ; AX = a cel's number: ES:BX = its record
    mov cl, 3
    shl ax, cl
    mov es, [ld_sc]
    add ax, [es:FH_OCEL]
    mov bx, ax
    ret
.beam:                          ; AX = a line: AX = when the beam is there, 75.84 counts each
    mov dx, 19415
    mul dx
    mov al, ah
    mov ah, dl
    ret
.diff:                          ; AX = AX - DX, within 32,000 either way
    sub ax, dx
    jb .neg
    cmp ax, 32000
    jbe .dr
    mov ax, 32000
.dr:
    ret
.neg:
    cmp ax, -32000
    jae .dr
    mov ax, -32000
    ret
.planes:                        ; AL = a mask: CX = its planes
    xor cx, cx
.pl:
    shr al, 1
    adc cl, 0
    or al, al
    jnz .pl
    ret
.clocks:                        ; AL = 1: in video memory. AX = the clocks that it takes. Keeps BX and ES
    push bx
    mov bl, al
    mov ax, C_CELL
    mul word [mk_cells]
    mov cx, ax
    mov ax, C_RUN
    cmp bl, 1
    je .cr
    mov al, C_RRUN
.cr:
    mul word [mk_nr]
    add ax, cx
    cmp bl, 1
    jne .crm
    add ax, C_CEL
    pop bx
    ret
.crm:
    add ax, C_PLANE
    mov dx, ax
    mov al, [mk_m]
    call .planes
    mov ax, dx
    mul cx
    add ax, C_RAM
    pop bx
    ret

; mk_plane - the cells of a plane, BX, of the cel out of the pose of the way BP: to ES:DI, DX bytes left between two runs. Clobbers
; AX, CX, SI
mk_plane:
    push bx
    push bp
    mov ax, bx
    mov cx, [mk_nr]
    mov [mk_left], cx
    mov bp, [ds:bp + mk_src]    ; BP = the pose
    xor bx, bx
    xor ch, ch
.r:
    mov si, [mk_from + bx]
    add si, ax
    mov cl, [mk_runs + bx + 1]
    inc bx
    inc bx
    add di, dx
    push ds
    mov ds, bp
.c:
    movsb
    add si, 3
    loop .c
    pop ds
    dec word [mk_left]
    jnz .r
    pop bp
    pop bx
    ret
