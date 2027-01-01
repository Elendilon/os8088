; =============================================================================
; os8088 - apps/flipper/fffin.inc - FLIPPERS OF A TABLE'S OWN KIND (FLIPPER-SPEC 119):
; up to eight, in bands of lines a pair each. Source for a table's own code, as
; ffstep.inc is: the engine runs FFE_NFLMAX of its own kind (ffphys.inc) and has none of
; this in it, so a table that does not want it carries no byte of it.
;
; docs/plans/floppy-flipper/surf/model/osim.py fins_move and flipper_hit are the
; SPECIFICATION, value for value. What such a flipper has that the engine's has not:
;   - A HOME part way along its swing (FFIN_HOME): it goes to either end of it from there,
;     by where the ball is as its key goes down (FFIN_FRONT 0), and home when it is let go;
;   - A STROKE AT ONE RATE, its own, above its home and below it, out and back
;     (FFQ_STROKE): no gain, no cap, no grip;
;   - A FRONT (FFIN_FRONT 1 or -1: a side): a ball that touches its back goes by it, until
;     it has been clear on the other side;
;   - IT MAY NOT BE THERE ([fin_on], a bit each) or be held down out of the way
;     ([fin_held]);
;   - a face square to its own line, so its normal is the sine and cosine of its angle and
;     no table of them is wanted (FFT_NTSZ 0);
;   - its FLIP event is said when it moved and its key is down, whichever way it went.
;
; The places are the engine's [ffs_fp], eight of them (ffstate.inc): that is all the
; frame reads. The rest is here.
;
; THE TABLE HAS, before it includes this: FFT_NFL, 2 to 8, even; FFT_NFIB, the bands;
; in its FFO list FIN, FFT_NFL * FFIN_SIZE and FINB, FFT_NFIB * FFIB_SIZE (ffabi.inc); in its
; FFQ list STROKE, two words a flipper. And, to have fin_show, FIN_AWAY (a %define) and
; FIN_POSES, FFJ_NPOSE's number; FIN_OWN (a %define), how many are always there. It may have FIN_PUTS (a %define), a proc called as the ball is about to be
; put off one, which keeps every register: a pinched ball goes back to where it was then.
; THE TABLE CALLS: fin_reset for a new game; fin_move in every step, before the ball is
; moved; fin_ball after it; fin_forget where the model forgets the sides; fin_show in every image.
; Whoever writes [fin_on], [fin_held] or a place writes FFh to [fin_new] too.
; The labels are fin_*. Nothing here writes through CS.
; =============================================================================

; fin_reset - a new game: every flipper at home, AL = those that are there.
; Clobbers all but DS
fin_reset:
    mov [fin_on], al
    mov byte [fin_new], 0FFh
    push ds
    pop es
    xor ax, ax
    mov di, fin_z0
    mov cx, (fin_z1 - fin_z0) / 2
    rep stosw
    dec ax
    mov di, fin_cp              ; (no angle kept; and no band's lines: fin_ball)
    mov cx, FFT_NFL + 1
    rep stosw
    mov si, ffo + FFO_FIN + FFIN_HOME
    mov di, ffs_fp
    mov cx, FFT_NFL
.h:
    movsw
    add si, FFIN_SIZE - 2
    loop .h
    ret

; fin_forget - what is known of the side of each the ball is on: nothing. Clobbers
; AX, CX, DI, ES
fin_forget:
    push ds
    pop es
    xor ax, ax
    mov di, fin_side
    mov cx, FFT_NFL
    rep stosw
    ret

; -----------------------------------------------------------------------------
; fin_move - THE STROKES (OSim.fins_move): AL = the step's inputs. Each flipper is on its
; way to a place: its home; or, its key down, one end of its swing. WHERE IT IS GOING and at
; what rate is worked out once, as its key changes ([fin_to], [fin_rt]) or all of them when
; the table has written [fin_new]; one that has got there is passed over, and with all of
; them there it is three compares. HOW MANY STEPS IT MAY TAKE AT THE RATE IT IS AT, before it
; is at its home's other rate or would be past its end, is worked out with a division and
; counted down ([fin_go]): such a step is an addition, 110 clocks for the 330 of
; the rule itself, which is asked where the count is out. Eight fins on their way were 8k
; clocks of a flip's image (FLIPPER-SPEC 123.6). Clobbers all but DS
; -----------------------------------------------------------------------------
fin_move:
    and al, FFI_LEFT | FFI_RIGHT
    mov ah, al
    xor ah, [fin_key]           ; AH = the keys that changed
    or ah, [fin_new]
    jnz .aim
.go:
    mov cl, [fin_mv]            ; CL = those on their way, a bit each
    or cl, cl
    jnz .move
    ret
.move:
%assign fin_n_ 0
%rep FFT_NFL                    ; (each by itself: 20 clocks one that stands, 110 one that moves)
.fl%[fin_n_]:
    shr cl, 1
    jnc .fn%[fin_n_]
    dec byte [fin_go + 2 * fin_n_]
    jns .fm%[fin_n_]
    mov bx, 2 * fin_n_
    push cx
    call .slow
    pop cx
    jmp short .fn%[fin_n_]
.fm%[fin_n_]:
    mov ax, [fin_st + 2 * fin_n_]
    mov [fin_fd + 2 * fin_n_], ax
    add [ffs_fp + 2 * fin_n_], ax
.fn%[fin_n_]:
 %assign fin_n_ fin_n_ + 1
%endrep
    ret
.there:
    xor ax, ax                  ; (it does not move in this step, nor till its key does)
    mov [fin_fd + bx], ax
    mov al, [fin_bits + bx]
    not al
    and [fin_mv], al
    ret
.slow:                          ; THE RULE: SI = its record, DI = where it is, DX = where
    mov si, [fin_rec + bx]      ; it is going
    mov di, [ffs_fp + bx]
    mov dx, [fin_to + bx]
    cmp di, dx
    je .there
    call .rate                  ; AX = its rate, signed
    add ax, di
    cmp di, dx
    jg .dn
    cmp ax, dx
    jle .at
    jmp short .end
.dn:
    cmp ax, dx
    jge .at
.end:
    mov ax, dx
.at:
    mov [ffs_fp + bx], ax
    mov cx, ax
    sub cx, di
    mov [fin_fd + bx], cx
    mov di, ax
    mov byte [fin_go + bx], 0   ; (none counted yet)
    cmp di, dx
    je .cr                      ; (there: the next step says so)
.count:                         ; HOW MANY SUCH STEPS from DI on, where it is, to DX, where it goes and
    call .rate                  ; is not: [fin_st], [fin_go]. Clobbers all but BX, SI, DS
    mov [fin_st + bx], ax
    mov bp, ax                  ; BP = the rate, CX = its size
    mov cx, ax
    or cx, cx
    jz .cr
    jns .p
    neg cx
.p:
    mov ax, dx                  ; to its end: whole steps
    sub ax, di
    call .per
    mov di, ax
    mov ax, [si + FFIN_HOME]    ; ...and, its home on the way, the steps that begin before
    sub ax, [ffs_fp + bx]       ; it: one more than the whole ones of a unit less
    jz .c
    mov dx, ax
    xor dx, bp
    js .c                       ; (its home is behind it)
    or ax, ax
    js .h1
    dec ax
    jmp short .h2
.h1:
    inc ax
.h2:
    call .per
    inc ax
    cmp ax, di
    jae .c
    mov di, ax
.c:
    mov ax, di
    cmp ax, 127                 ; (the count is a signed byte)
    jbe .c1
    mov al, 127
.c1:
    mov [fin_go + bx], al
.cr:
    ret
.per:                           ; AX = |AX| / CX, whole. Clobbers DX
    or ax, ax
    jns .per1
    neg ax
.per1:
    cmp ah, cl                  ; (a rate is a byte: 85 clocks for 150, where the answer is one too)
    jae .per2
    div cl
    xor ah, ah
    ret
.per2:
    xor dx, dx
    div cx
    ret
.rate:                          ; AX = the rate at DI on the way to DX (it is not there),
    mov ax, [fin_rt + bx]       ; its sign the way it goes: AL above its home, AH below
    cmp di, dx
    jg .fall
    cmp di, [si + FFIN_HOME]
    jge .r1
    mov al, ah
.r1:
    xor ah, ah
    ret
.fall:
    cmp di, [si + FFIN_HOME]
    jg .f1
    mov al, ah
.f1:
    xor ah, ah
    neg ax
    ret

.aim:                           ; WHERE EACH WHOSE KEY CHANGED IS GOING: AL the keys, AH
    mov cl, al                  ; those that changed, or [fin_new]'s FFh
    mov ch, 1                   ; CL = the keys, CH = the flipper's bit
    mov dh, ah
    mov dl, [fin_key]
    not dl
    and dl, al
    mov [fin_press], dl         ; (those that went down)
    mov [fin_key], al
    mov byte [fin_new], 0
    mov dl, 0FFh                ; DL = whom to ask: all of them when the table has written; for a key, those that
    cmp dh, dl                  ; are there and not held. The others stand, or go home, whatever it does
    je .all
    mov dl, [fin_held]
    not dl
    and dl, [fin_on]
.all:
    xor bx, bx
    mov si, ffo + FFO_FIN
.a:
    shr dl, 1
    jnc .an
    test dh, [si + FFIN_KEY]
    jz .an
    push dx
    xor dx, dx                  ; DX = where, BP = 0 for a stroke, 2 for the way back
    xor bp, bp
    test [fin_held], ch
    jnz .held
    test [fin_on], ch
    jz .back
    test cl, [si + FFIN_KEY]
    jz .back
    cmp dx, [si + FFIN_FRONT]   ; (one way: up)
    jne .up
    mov al, [fin_press]
    test al, [si + FFIN_KEY]
    jz .known
    call .which
.known:
    test [fin_down], ch
    jnz .to
.up:
    mov dx, [si + FFIN_SWING]
    jmp short .to
.held:
    or [fin_down], ch
    jmp short .to
.back:
    mov dx, [si + FFIN_HOME]
    inc bp
    inc bp
.to:
    mov [fin_to + bx], dx
    add bp, bx
    add bp, bx
    mov ax, [ds:bp + ffq + FFQ_STROKE]
    mov [fin_rt + bx], ax
    mov byte [fin_go + bx], 0
    push cx                     ; ITS STEPS COUNTED: a stroke from its home, and the way back from
    mov cl, 2                   ; an end of it, are the same each time and the last one of each
    shl bp, cl                  ; is kept ([fin_ca]: from, to, the step, how many); only another is
    mov ax, [ffs_fp + bx]       ; worked out. It is the image a key goes down in that pays
    cmp ax, dx
    je .cd
    cmp ax, [ds:bp + fin_ca]
    jne .cn
    cmp dx, [ds:bp + fin_ca + 2]
    jne .cn
    mov ax, [ds:bp + fin_ca + 4]
    mov [fin_st + bx], ax
    mov al, [ds:bp + fin_ca + 6]
    mov [fin_go + bx], al
.cd:
    pop cx
    pop dx
    or [fin_mv], ch
.an:
    add si, FFIN_SIZE
    shl ch, 1
    inc bx
    inc bx
    cmp bl, 2 * FFT_NFL
    jb .a
    jmp .go

.cn:
    mov [ds:bp + fin_ca], ax
    mov [ds:bp + fin_ca + 2], dx
    mov di, ax
    push bp
    call .count
    pop bp
    mov ax, [fin_st + bx]
    mov [ds:bp + fin_ca + 4], ax
    mov al, [fin_go + bx]
    mov [ds:bp + fin_ca + 6], al
    jmp .cd

; .which - its key has gone down and it may go either way: DOWN, its bit in [fin_down],
; when a loose ball is under its line. The model's test is the rounded r14(dy cos - dx
; sin) against 0, dy and dx of up to 18 bits: with each split at its low byte the sum is
; Q x 256 and what is under a 256th, and the test is Q >= 32 - or, for one whose places go
; the way its angle does, Q < -32, which is NOT Q >= 32. Keeps all but AX
.which:
    push bx
    push cx
    push dx
    push si
    push di
    mov al, ch
    not al
    and [fin_down], al
    cmp word [ffs_state], FFST_PLAY
    jne .w9
    call fin_turn               ; BX, CX = its cosine and sine
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, [si + FFIN_PY]
    sbb dx, [si + FFIN_PY + 2]
    push ax                     ; (its low byte's product is asked for near the line alone)
    call .mul
    mov [fin_a], ax
    mov [fin_a + 2], dx
    xchg bx, cx
    mov ax, [ffs_x]
    mov dx, [ffs_x + 2]
    sub ax, [si + FFIN_PX]
    sbb dx, [si + FFIN_PX + 2]
    push ax
    call .mul
    sub [fin_a], ax
    sbb [fin_a + 2], dx
    pop di
    pop bp
    mov ax, [fin_a]             ; 32,768 OR MORE EITHER WAY IS TWO UNITS FROM ITS LINE, and the low
    mov dx, [fin_a + 2]         ; bytes' products, 32,640 between them at the most, cannot turn it
    add ax, 8000h
    adc dx, 0
    mov ax, [fin_a]
    mov dx, [fin_a + 2]
    jnz .far
    mov ax, di
    xor ah, ah
    imul bx
    mov di, ax
    push dx
    mov ax, bp
    xor ah, ah
    imul cx
    sub ax, di
    pop di
    sbb dx, di
    mov al, ah                  ; DX:AX >> 8
    mov ah, dl
    mov dl, dh
    shl dh, 1
    sbb dh, dh
    add ax, [fin_a]
    adc dx, [fin_a + 2]
.far:
    cmp word [si + FFIN_DIR], 0
    jl .w1
    not ax
    not dx
.w1:
    or dx, dx
    js .w9
    jnz .w2
    cmp ax, 32
    jb .w9
.w2:
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    or [fin_down], ch
    xor bp, bp
    ret
.w9:
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    xor bp, bp
    ret
.mul:                           ; DX:AX = the top 16 bits of DX:AX, a signed 24, by BX
    mov al, ah
    mov ah, dl
    imul bx
    ret

; fin_turn - the flipper SI, BX = 2 i -> BX, CX = its angle's cosine and sine: a =
; (rest + dir x place) & 1023, kept for the place it is in. Clobbers AX
fin_turn:
    mov ax, [ffs_fp + bx]
    cmp ax, [fin_cp + bx]
    jne .new
    mov cx, [fin_cs + bx]
    mov bx, [fin_cc + bx]
    ret
.new:
    mov [fin_cp + bx], ax
    cmp word [si + FFIN_DIR], 0
    jg .a1
    neg ax
.a1:
    add ax, [si + FFIN_REST]
    and ax, 1023
    push bx
    mov bx, ax
    shl bx, 1
    add bx, [ffe_l + FFL_TRIG]
    mov cx, [bx + FFG_SIN]
    add bx, 512                 ; (the cosine: a quarter on, or three back)
    cmp ax, 768
    jb .a2
    sub bx, 2048
.a2:
    mov ax, [bx + FFG_SIN]
    pop bx
    mov [fin_cs + bx], cx
    mov [fin_cc + bx], ax
    mov bx, ax
    ret

; -----------------------------------------------------------------------------
; fin_ball - the ball where the step's move left it against the two flippers of the band
; of lines it is in; another band, or none, and every side is forgotten.
; [fin_lo], [fin_hi]: whole units with none of a band's ends between them, so that most
; steps are two compares. Clobbers all but DS
; -----------------------------------------------------------------------------
fin_ball:
    mov dx, [ffs_y + 1]         ; DX = its line, whole units
    cmp dx, [fin_lo]
    jbe .look
    cmp dx, [fin_hi]
    jae .look
.in:
    mov di, [fin_pr]
    or di, di
    jz .r
    mov bl, [di + FFIB_A]
    call .one
    mov di, [fin_pr]
    mov bl, [di + FFIB_B]
.one:
    xor bh, bh                  ; BX = 2 i
    mov al, [fin_bits + bx]
    test [fin_on], al
    jz .r
    test [fin_held], al
    jnz .r
    mov si, [fin_rec + bx]
    jmp short fin_hit
.r:
    ret
.look:
    mov di, ffo + FFO_FINB
    mov al, [ffs_y]             ; (at an end of one its fraction decides)
    xor ah, ah                  ; AH = the band
    xor bp, bp                  ; BP = the last end above
    mov cx, FFT_NFIB
.b:
    mov bx, [di + FFIB_LO + 1]
    cmp dx, bx
    jb .gap
    ja .b1
    cmp al, [di + FFIB_LO]
    jb .gap
.b1:
    mov si, [di + FFIB_HI + 1]
    cmp dx, si
    jb .band
    ja .b2
    cmp al, [di + FFIB_HI]
    jbe .band
.b2:
    mov bp, si
    add di, FFIB_SIZE
    loop .b
    mov bx, 0FFFFh
.gap:
    xor di, di
    jmp short .have
.band:
    mov bp, bx
    mov bx, si
    mov ah, FFT_NFIB + 1
    sub ah, cl
.have:
    mov [fin_lo], bp
    mov [fin_hi], bx
    cmp di, [fin_pr]
    je .in
    mov [fin_pr], di
    mov [fin_band], ah
    call fin_forget
    jmp .in

; -----------------------------------------------------------------------------
; fin_hit - THE STRIKE (OSim.flipper_hit): SI = the flipper, BX = 2 i.
; Clobbers all but DS
; -----------------------------------------------------------------------------
fin_hit:
    mov ax, [ffs_x + 1]         ; its columns first: past them there is no word's
    cmp ax, [si + FFIN_C0]      ; worth of a difference
    jb .off
    cmp ax, [si + FFIN_C1]
    ja .off
    mov bp, [ffs_x]             ; BP = rx, DI = ry: the ball from the pivot
    sub bp, [si + FFIN_PX]
    cmp bp, [si + FFIN_X0]
    jl .off
    cmp bp, [si + FFIN_X1]
    jg .off
    mov di, [ffs_y]
    sub di, [si + FFIN_PY]
    cmp di, [si + FFIN_Y0]
    jl .off
    cmp di, [si + FFIN_Y1]
    jle .box
.off:
    mov word [fin_side + bx], 0
.r:
    ret
.clear:
    mov [fin_side + bx], cx
    ret
.box:
    mov [fin_ry], di            ; (rx is kept where it is struck)
    push bx
    push si
    call fin_turn               ; BX = c, CX = s
    FP_ALONG                    ; DX = u, along it; DI = wv, across it
    pop si
    pop bx
    mov cx, 1                   ; DI = aw, CX = its side
    or di, di
    jns .aw
    neg di
    neg cx
.aw:
    cmp dx, [si + FFIN_LEN]     ; (under 0 is over any length, as a size)
    ja .endsj
    ; --- alongside: 0 <= u <= len ---------------------------------------------
    mov ax, [fin_side + bx]
    or ax, ax
    jz .touch
    cmp ax, cx
    je .touch
    cmp word [si + FFIN_FRONT], 0
    je .thru
    cmp ax, [si + FFIN_FRONT]
    jne .touch
.thru:                          ; its centre line passed through the ball
    mov cx, ax
    call .rad
    add dx, di
    jmp short .face
.touch:
    mov ax, di                  ; (clear of it at its thickest: no multiply)
    sub ax, [ffq + FFQ_SKIN]
    cmp ax, [si + FFIN_RB]
    jge .clear
    call .rad
    mov ax, dx
    add ax, [ffq + FFQ_SKIN]
    cmp di, ax
    jge .clear
    call .front
    jc .r
    sub dx, di                  ; DX = how deep
    jge .face
    xor dx, dx
.face:
    mov [fin_side + bx], cx
    mov [fin_rx], bp
    mov bp, [fin_cs + bx]       ; BP, DI = the normal: square to its line, on the
    mov di, [fin_cc + bx]       ; ball's side
    or cx, cx
    jl .n1
    neg bp
    jmp .hit
.n1:
    neg di
    jmp .hit
.endsj:
    jmp .ends
.rad:                           ; DX = u -> its half thickness there: rb - r16(u taper)
    mov ax, dx
    imul word [si + FFIN_TAPER]
    add ax, 8000h
    adc dx, 0
    neg dx
    add dx, [si + FFIN_RB]
    ret
.front:                         ; CF = 1: touched on its back, and by it goes
    mov ax, [si + FFIN_FRONT]
    or ax, ax                   ; (CF = 0, and after a CMP that finds them equal)
    jz .fr
    cmp word [fin_side + bx], 0
    jne .s
    cmp ax, cx                  ; (no side known: the one it is on)
    je .fr
    jmp short .by
.s:
    cmp ax, [fin_side + bx]
    je .fr
.by:
    neg ax
    mov [fin_side + bx], ax
    stc
.fr:
    ret
.ends:
    ; --- off an end: a round cap. DX = u, DI = aw, CX = the side -----------------
    mov [fin_rx], bp
    mov ax, dx                  ; AX = du, BP = its radius
    mov bp, [si + FFIN_RB]
    or ax, ax
    jle .e1
    sub ax, [si + FFIN_LEN]
    mov bp, [si + FFIN_RT]
.e1:
    mov [fin_a], ax
    FP_ABS
    cmp ax, bp                  ; ad < r, aw < r and du^2 + wv^2 < r^2
    jge .miss
    cmp di, bp
    jge .miss
    mul ax
    mov [fin_b], ax
    mov [fin_b + 2], dx
    mov ax, di
    mul ax
    add [fin_b], ax
    adc [fin_b + 2], dx
    mov ax, bp
    mul ax
    cmp [fin_b + 2], dx
    ja .miss
    jb .e2
    cmp [fin_b], ax
    jb .e2
.miss:
    cmp word [si + FFIN_FRONT], 0
    je .m0
    jmp .clear
.m0:
    jmp .off
.e2:
    call .front
    jc .fr
    mov word [fin_side + bx], 0
    push bx
    push si
    push bp
    or cx, cx                   ; DI = wv, its sign on it
    jns .e3
    neg di
.e3:
    mov cx, [fin_cs + bx]
    mov bx, [fin_cc + bx]
    mov bp, [fin_a]
    mov ax, di                  ; dxw = r14(du c - wv s)
    imul cx
    push dx
    mov si, ax
    mov ax, bp
    imul bx
    sub ax, si
    pop si
    sbb dx, si
    FP_R14D
    push dx
    mov ax, bp                  ; dyw = r14(du s + wv c)
    imul cx
    push dx
    mov si, ax
    mov ax, di
    imul bx
    add ax, si
    pop si
    adc dx, si
    FP_R14D
    pop ax
    push dx
    push ax
    call ffp_dir64
    call ffp_norm
    pop bx                      ; BX, CX = dxw, dyw; BP, DI = the normal
    pop cx
    mov bp, [ffp_nx]
    mov di, [ffp_ny]
    call .dot
    pop cx
    sub cx, dx                  ; how deep: r - r14(d . n), not under 0
    jns .e4
    xor cx, cx
.e4:
    mov dx, cx
    pop si
    pop bx

    ; --- IT IS TOUCHED: BP, DI the normal, DX how deep, SI, BX the flipper
.hit:
..@fin_t_hit:
    mov byte [ffp_vdirty], 1
    or dx, dx
    jz .np
%ifdef FIN_PUTS
    call FIN_PUTS
%endif
    mov byte [ffp_clean], 0     ; (the ball is put off it)
    FP_PUTOFF
.np:
    mov [fin_i], bx
    mov ax, [fin_fd + bx]
    mov bx, [ffs_vx]            ; BX, CX = the ball's speed off the surface's, which
    mov cx, [ffs_vy]            ; is w x arm, w = dir x fd x K_W
    or ax, ax
    jz .still
    cmp word [si + FFIN_DIR], 0
    jg .d1
    neg ax
.d1:
    push si
    imul word [ffq + FFQ_K_W]
    mov si, ax
    mov ax, [fin_ry]
    neg ax
    imul si
    add ax, 8000h
    adc dx, 0
    sub bx, dx
    mov ax, [fin_rx]
    imul si
    add ax, 8000h
    adc dx, 0
    sub cx, dx
    pop si
    call .dot                   ; DX = vn, into it under 0
    or dx, dx
    jge .q
    call .bounce
    mov al, [fin_key]           ; FLIP: it moved and its key is down
    test al, [si + FFIN_KEY]
    jz .q
    mov ax, [fin_i]
    shr ax, 1
    mov ah, FFEV_FLIP
    jmp ffp_emit
.q:
    ret
.still:
    call .dot
    or dx, dx
    jge .q
    push dx
    call .bounce
    pop dx
    add dx, [ffq + FFQ_REST_V]  ; slow into one that is still, and slow across:
    jle .q                      ; eased off a round end, as in ffp_move
    mov ax, [ffq + FFQ_CREEP_V]
    cmp [ffs_vx], ax
    jge .q
    neg ax
    cmp [ffs_vx], ax
    jle .q
    mov ax, 2
    or bp, bp
    jg .c
    jl .cn
    mov bx, [fin_i]             ; (dead level: toward the tip)
    cmp word [fin_cc + bx], 0
    jge .c
.cn:
    neg ax
.c:
    add [ffs_vx], ax
    ret
.bounce:                        ; DX = vn: j = vn when it is a touch, else r8(vn (256 +
    mov cx, dx                  ; E_FLIP)); v -= j n. Clobbers AX, CX, DX
    mov ax, dx
    add dx, [ffq + FFQ_FLIP_REST]
    jg .j
    mov dx, [ffq + FFQ_E_FLIP]
    inc dh
    imul dx
    add ax, 80h
    adc dx, 0
    mov cl, ah
    mov ch, dl
.j:
    mov ax, cx
    imul bp
    FP_R14D
    sub [ffs_vx], dx
    mov ax, cx
    imul di
    FP_R14D
    sub [ffs_vy], dx
    ret
.dot:                           ; DX = r14(BX x BP + CX x DI). Clobbers AX
    push si
    FP_ONTO
    pop si
    ret

%ifdef FIN_AWAY
%ifndef FIN_OWN
 %define FIN_OWN 0
%endif
; -----------------------------------------------------------------------------
; fin_show - ONE THAT IS NOT THERE IS IN POSE FIN_AWAY, which the store has as the plate
; alone, and one that has come is in its place's: in every image, behind the engine's own
; look at the places (FFTH_PROPS). Clobbers all but DS
; -----------------------------------------------------------------------------
fin_show:
    mov al, [fin_on]
%ifdef FIN_LATE                 ; (the table's: a bit that is 0 is one that is won and not to be seen yet)
    and al, [FIN_LATE]
%endif
    cmp al, [fin_onp]
    jne .go
    cmp byte [ffe_posed], 0     ; (one on its way home when it was lost was just asked for)
    je .r
    cmp al, (1 << FFT_NFL) - 1
    je .r
.go:
    mov [fin_onp], al
    mov bx, 2 * FIN_OWN         ; (the first FIN_OWN are always there, and FIN_AWAY is a picture of their
    mov cl, al                  ; own: taken for the plate, one of theirs that was asked for up was put
%rep FIN_OWN                    ; back to where the flipper was by then, and a tap showed nothing)
    shr cl, 1
%endrep
.f:
    mov ax, FIN_AWAY
    shr cl, 1
    jnc .none
    cmp [ffe_pose + bx], ax
    jne .n
    mov ax, [ffs_fp + bx]       ; (the engine's own rounding, ffe_poses)
    mov dx, FIN_POSES - 1
    mul dx
    mov di, [ffq + FFQ_SWING0 + bx]
    mov dx, di
    shr dx, 1
    add ax, dx
    xor dx, dx
    div di
    jmp short .ask
.none:
    cmp [ffe_pose + bx], ax     ; (one that is not there and has been told so)
    je .n
.ask:
    push cx
    call ffe_setpose
    pop cx
.n:
    inc bx
    inc bx
    cmp bl, 2 * FFT_NFL
    jb .f
.r:
    ret
%endif

fin_rec:                        ; each one's record, and its bit
%assign fin_n_ 0
%rep FFT_NFL
    dw ffo + FFO_FIN + fin_n_ * FFIN_SIZE
 %assign fin_n_ fin_n_ + 1
%endrep
fin_bits:
%assign fin_n_ 0
%rep FFT_NFL
    dw 1 << fin_n_
 %assign fin_n_ fin_n_ + 1
%endrep
fin_z0:                         ; (fin_reset: 0)
fin_fd:     times FFT_NFL dw 0  ; what each moved in this step
fin_side:   times FFT_NFL dw 0  ; the side of it the ball was on last: 1, -1, 0 none
fin_pr:     dw 0                ; the band's record, 0: in none
fin_band:   db 0                ; ...its number, from 1
fin_held:   db 0                ; bits: held at place 0, and no ball meets it
fin_down:   db 0                ; ...one that goes either way was sent down
fin_key:    db 0                ; the last step's keys...
fin_press:  db 0                ; ...those that went down in it
fin_mv:     db 0                ; bits: those on their way
fin_go:     times FFT_NFL dw 0  ; a byte in each: how many steps it may take that are [fin_st] and
                                ; nothing else
fin_st:     times FFT_NFL dw 0
fin_to:     times FFT_NFL dw 0  ; ...to this place...
fin_rt:     times FFT_NFL dw 0  ; ...at these rates, bytes: above its home, below it
fin_z1:
fin_cp:     times FFT_NFL dw 0FFFFh ; the place each one's cosine and sine are kept for...
fin_lo:     dw 0FFFFh           ; (behind it: fin_reset writes both FFFFh)
fin_hi:     dw 0
fin_cc:     times FFT_NFL dw 0
fin_cs:     times FFT_NFL dw 0
fin_ca:     times 8 * FFT_NFL dw 0 ; a stroke's steps counted, a leg each way (fin_move .aim)
fin_a:      dd 0
fin_b:      dd 0
fin_rx:     dw 0
fin_ry:     dw 0
fin_i:      dw 0
fin_new:    db 0                ; FFh: [fin_on], [fin_held] or a place was written (fin_move)
fin_on:     db 0                ; bits: those that are there
fin_onp:    db 0                ; ...as fin_show last had them
    align 2, db 0
