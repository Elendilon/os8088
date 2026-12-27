; =============================================================================
; os8088 - apps/flipper/ffball1.inc - THE HERCULES'S BALL, KEPT ONCE (FLIPPER-SPEC 120):
; a roll frame as the file has it, shifted as it is laid; a blur frame at its four shifts,
; as strips that hold no more than is laid. Included by ff6845.inc, whose ffv_v_ballc
; calls ffv_blit; ffball4.inc is the CGA's way, every frame whole at four shifts.
; =============================================================================
FV_ROLL     equ FFB_HEAD + 4 * FV_RH ; the ball's segment is its chunk as the file has
                                ; it (FLIPPER-SPEC 6.7): the roll mask, the roll frames...
FV_BLURO    equ FV_ROLL + FFB_NROLL * 4 * FV_RH ; ...and each blur frame's mask and pixels,
                                ; which FFV_INIT makes the four shifts' STRIPS of, over them

; ffv_blit goes on from here
..@ffv_t_blit0:
    cmp byte [ffv_under], 0     ; (some of the table may stand over it)
    je .bare
    jmp ffv_covblit
.bare:
    cmp dx, [ffv_sh]            ; WHOLE, as nearly every one is: a roll frame is turned to
    jne .hand                   ; its shift as it is laid, a row at a time (FV_RR); a blur
                                ; frame is strips at this shift (ffv_bmake), nothing of it
    cmp word [ffv_nfr], FFB_BLUR0 ; to be made
    jae .blur
    push ds
    pop es
    mov al, [ffv_nsh]
    mov cl, al
    mov ah, 2 * FV_RSZ
    mul ah
    add ax, ffv_rmw
    sub ax, di
    mov bp, ax                  ; BP = from where a word goes to its mask
    mov al, FV_OLSZ
    mul cl
    add ax, ffv_ol
    mov [ffv_rp], ax
    mov al, [ffv_nfr]
    mov ah, 4 * FV_RH
    mul ah
    add ax, FV_ROLL
    mov si, ax
    mov ds, [ffv_ball0]
..@ffv_t_blitr:
.run:                           ; so many rows of one shape
    mov bx, [es:ffv_rp]
    add word [es:ffv_rp], byte 4
    mov ax, [es:bx]
    mov bl, [es:bx + 2]
    jmp ax                      ; STKBALANCE-OK: into this routine's own rows
.blur:
    push ds
    pop es
    mov bx, [ffv_nfr]
    sub bx, FFB_BLUR0
    shl bx, 1
    shl bx, 1
    add bl, [ffv_nsh]
    shl bx, 1
    mov si, [bx + ffv_bix]
    mov ds, [ffv_ball0]
    xor cx, cx
    xor bh, bh
..@ffv_t_blitb:
.strip:                         ; so many rows of one shape: a word all ball moved, one
    lodsw                       ; the ball's edge is in with its mask before it, one with
    mov cl, ah                  ; nothing passed over and not kept
    jcxz .strip9
    mov bl, al
    jmp [es:bx + ffv_obj]       ; STKBALANCE-OK: into this routine's own strips
.strip9:
    jmp .none
.hand:
    push dx
    push di
    call ffv_shift              ; [ffv_shp] = the frame at this shift, CF = 1 a blur's
    pop di                      ; and its mask before it
    pop dx
    mov si, ffv_shm
    jc .go
    mov al, [ffv_nsh]           ; (the roll frames have one mask, kept at its four
    mov ah, FV_RSZ              ; shifts)
    mul ah
    add ax, ffv_rmk
    xchg ax, si
.go:
    mov bx, ffv_shp - 2         ; BX = from the mask to the frame (its word behind SI)
    sub bx, si
    add si, bp                  ; (rows skipped at the top)
    mov cx, dx
    push ds
    pop es
    FV_PLAINROWS
.none:
.none1:
..@ffv_t_blit1:
    pop ds
    pop di
    ret

; ffv_blinit - once, the ball's segment being fresh off the disk. Clobbers everything but DS
ffv_blinit:
    mov word [ffv_shk], 0FFFFh  ; (no frame is in hand)
    call ffv_rmake
    call ffv_bmake
    xor al, al                  ; the roll frames' outline, at its four shifts
.ol:
    push ax
    call ffv_olmake
    pop ax
    inc ax
    cmp al, 4
    jb .ol
    ret

; ffv_lball - AX = a roll frame, for a loose ball at shift [ffv_lsh]: AX:SI = its mask,
; BX = its pixels, rows of 6 bytes (ffloose.inc ffv_ldraw)
ffv_lball:
    mov bl, [ffv_lsh]
    push bx
    call ffv_shift1
    pop ax
    mov ah, FV_RSZ
    mul ah
%if FV_RSZ > 255
 %error "ffv_lball: FV_RSZ is a byte here"
%endif
    add ax, ffv_rmk
    mov si, ax
    mov bx, ffv_shp
    mov ax, ds
    ret

; ffv_covblit - ffv_blit's DX rows from DI on (BP bytes of 6 a row skipped at the top), THE BALL
; UNDER WHAT STANDS ABOVE THE FLOOR (FLIPPER-SPEC 60, 120): the table is kept where the
; cover has a bit as it is where the mask has. First what each row has of the cover, [ffv_cvm]:
; three words, a box's step from row to row, zone by zone (60.7) and top one first - none
; where the zone holds nothing. Then a roll frame turned to its shift and laid through that
; and its mask together; a blur frame's strips a word at a time. On ffv_blit's stack
ffv_covblit:
    push dx
    push di
    push bp
    mov [ffv_cvn], dx           ; [ffv_cvl] = the next row's line, [ffv_cvn] = rows to come
    push ds
    pop es
    mov di, ffv_cvm
    mov bx, ffv_cz - Z_SIZE     ; (the first that ends below the row: there is always
    mov ax, [ffv_cvl]           ; one, if only Z_NONE, above which there is nothing)
.zs:
    add bx, byte Z_SIZE
    cmp ax, [bx + Z_Y1]
    jae .zs
.zone:
    mov ax, [bx + Z_Y0]
    sub ax, [ffv_cvl]           ; rows above the zone
    jle .in
    cmp ax, [ffv_cvn]
    jbe .a
    mov ax, [ffv_cvn]
.a:
    call .none
    jz .have
.in:
    mov ax, [bx + Z_Y1]
    sub ax, [ffv_cvl]           ; the zone's lines from the next row
    jle .next
    cmp ax, [ffv_cvn]
    jbe .c
    mov ax, [ffv_cvn]
.c:
    mov dx, ax                  ; DX = rows of it in this zone
    mov ax, [ffv_n + SP_B]      ; where the ball's first byte is in a line
    cmp ax, [bx + Z_MID]
    jb .left
    cmp ax, [bx + Z_SPLIT]
    jb .bare
    sub ax, [bx + Z_XR]
    jmp short .at
.left:
    sub ax, [bx + Z_XL]
.at:
    mov cx, ax                  ; (a box beside all that the zone holds: another
    add cx, byte FFCV_PAD       ; zone's lines are what it has of cover)
    cmp cx, [bx + Z_STRIDE]
    jae .bare
    push dx
    push ax
    mov ax, [ffv_cvl]
    sub ax, [bx + Z_Y0]
    jz .top                     ; (come in from the zone above)
    mul word [bx + Z_STRIDE]
.top:
    pop cx
    add ax, cx
    add ax, [bx + Z_BASE]
    mov si, ax                  ; SI = the cover under the row's 6 bytes
    pop cx
    add [ffv_cvl], cx
    sub [ffv_cvn], cx
    mov dx, [bx + Z_STRIDE]
    sub dx, byte FV_SPB
..@ffv_t_cov2:
.row:
    movsw
    movsw
    movsw
    add si, dx
    add di, FV_BW - FV_SPB
    loop .row
    jmp short .next
.bare:
    mov ax, dx
    call .none
.next:
    add bx, byte Z_SIZE
    cmp word [ffv_cvn], 0
    jne .zone
.have:
    pop bp
    pop di
    pop dx
    cmp word [ffv_nfr], FFB_BLUR0
    jb .roll
    jmp .blur
.none:                          ; AX rows with none of it. -> ZF = 1: they were the last
    add [ffv_cvl], ax
    sub [ffv_cvn], ax
    mov cx, ax
    xor ax, ax
.n1:
    stosw
    stosw
    stosw
    add di, FV_BW - FV_SPB
    loop .n1
    cmp [ffv_cvn], ax
    ret

.roll:                          ; the mask into it, and each row turned and laid through both
    mov [ffv_rn], dx
    push di
    mov al, [ffv_nsh]
    mov ah, FV_RSZ
    mul ah
    add ax, ffv_rmk
    add ax, bp
    xchg ax, si
    mov di, ffv_cvm
    mov cx, dx
.mk:
%rep 3
    lodsw
    or [di], ax
    inc di
    inc di
%endrep
    add di, FV_BW - FV_SPB
    loop .mk
    pop di
    mov al, [ffv_nfr]
    mov ah, 4 * FV_RH
    mul ah
    add ax, FV_ROLL
    mov si, ax
    mov ax, bp                  ; (rows skipped: 6 bytes each there, 4 here)
    mov cl, FV_SPB
    div cl
    shl ax, 1
    shl ax, 1
    add si, ax
    mov bp, ffv_cvm
    sub bp, di
    mov dl, [ffv_rn]
    mov bl, [ffv_nsh]
    xor bh, bh
    shl bx, 1
    mov ax, [bx + ffv_rrc]
    mov bl, dl
    mov ds, [ffv_ball0]
    jmp ax                      ; STKBALANCE-OK: into the rows below, which end at ffv_blit's

%macro FV_RC 0                  ; AX = a word of the ball: where the mask or the cover has a
    mov cx, ax                  ; bit the glass's, else its own
    xor cx, [es:di]
    and cx, [es:bp + di]
    xor ax, cx
    stosw
%endmacro
%assign fv_i 0
%rep 4
    align 2, db 90h
ffv_rc %+ fv_i:
    lodsw
    xchg ax, dx
    lodsw
    xor bh, bh
 %if fv_i = 3
  %rep 2
    shl ax, 1
    rcl dx, 1
    rcl bh, 1
  %endrep
    xchg ax, dx
    xchg al, bh
    FV_RC
    mov al, bh
    mov ah, dh
    FV_RC
    mov al, dl
 %else
  %rep 2 * fv_i
    shr dx, 1
    rcr ax, 1
    rcr bh, 1
  %endrep
    xchg ax, dx
    xchg al, ah
    FV_RC
    xchg ax, dx
    xchg al, ah
    FV_RC
    mov al, bh
 %endif
 %if fv_i
    xor ah, ah
    FV_RC
    add di, FV_BW - 6
 %else
    add di, FV_BW - 4
 %endif
    dec bl
    jnz ffv_rc %+ fv_i
    jmp ffv_blit.none
 %assign fv_i fv_i + 1
%endrep
    align 2, db 0
ffv_rrc:    dw ffv_rc0, ffv_rc1, ffv_rc2, ffv_rc3

ffv_covblit.blur:               ; its strips: the rows the view has not got passed over
    mov [ffv_rn], dx
    mov bx, [ffv_nfr]
    sub bx, FFB_BLUR0
    shl bx, 1
    shl bx, 1
    add bl, [ffv_nsh]
    shl bx, 1
    mov si, [bx + ffv_bix]
    mov ax, bp                  ; (rows skipped, 6 bytes each)
    mov bl, FV_SPB
    div bl
    mov bl, al                  ; BL = rows still to skip, BH = rows left of this run
    mov bp, ffv_cvm
    sub bp, di
    mov ds, [ffv_ball0]
.run:
    lodsw
    mov dl, al                  ; DL = 2 x the shape
    mov [es:ffv_shp1], al
    mov bh, ah
    or bh, bh
    jz .end
.brow:
    or bl, bl
    jnz .skip
    mov ch, dl
    shl ch, 1
    mov cl, 3
.w:
    shl ch, 1
    jc .k
    push cx
    mov dx, [es:bp + di]        ; DX = the cover
    jns .m                      ; (the shape's next bit: an edge, or all ball)
    lodsw
    mov cx, [es:di]
    and cx, dx
    not dx
    and ax, dx
    or ax, cx
    jmp short .put
.m:
    lodsw
    or ax, dx
    and ax, [es:di]
    not dx
    and dx, [si]
    inc si
    inc si
    or ax, dx
.put:
    stosw
    pop cx
    shl ch, 1
.wn:
    dec cl
    jnz .w
    add di, FV_BW - FV_SPB
    dec word [es:ffv_rn]
    jz .end
.bn:
    mov dl, [es:ffv_shp1]
    dec bh
    jnz .brow
    jmp short .run
.k:
    shl ch, 1
    inc di
    inc di
    jmp short .wn
.skip:                          ; (a row above the view: its words passed over)
    dec bl
    mov ch, dl
    shl ch, 1
    mov cl, 3
.sk:
    shl ch, 1
    jc .sk2
    inc si
    inc si
    or ch, ch
    js .sk2
    inc si
    inc si
.sk2:
    shl ch, 1
    dec cl
    jnz .sk
    jmp short .bn
.end:
    jmp ffv_blit.none

; A ROLL FRAME'S ROWS, WHOLE: two words of it at DS:SI (byte order turned once, FFV_INIT:
; the row's first byte is a register's high one), pixels coming in as nothing, so what is
; left is the table's by the mask alone: glass AND mask, OR ball. FV_RR shift, middle word m
; or o (all ball), and whether the third has any of it. BL rows. The outlines name these
; (ffv_olmake); CX is the mask's
%macro FV_RM 0
    mov cx, [es:bp + di]
    and cx, [es:di]
    or ax, cx
    stosw
%endmacro
%macro FV_RR 3
    align 2, db 90h
ffv_rr%1%2%3:
%%row:
 %if %1 = 0
  %rep 2
    lodsw
    xchg al, ah
   %ifidn %2, o
    stosw
   %else
    FV_RM
   %endif
  %endrep
 %else
    lodsw
    xchg ax, dx
    lodsw
    xor bh, bh
  %if %1 = 3                    ; (a byte right and one pixel left)
   %rep 2
    shl ax, 1
    rcl dx, 1
    rcl bh, 1
   %endrep
    xchg ax, dx
    xchg al, bh
    FV_RM
    mov al, bh
    mov ah, dh
  %else
   %rep 2 * %1
    shr dx, 1
    rcr ax, 1
    rcr bh, 1
   %endrep
    xchg ax, dx
    xchg al, ah
    FV_RM
    xchg ax, dx
    xchg al, ah
  %endif
  %ifidn %2, o
    stosw
  %else
    FV_RM
  %endif
  %if %3
   %if %1 = 3
    mov al, dl
   %else
    mov al, bh
   %endif
    mov cl, [es:bp + di]
    and cl, [es:di]
    or al, cl
    stosb
  %endif
 %endif
    add di, FV_BW - 4 - %3
    dec bl
    jnz %%row
    jmp ffv_blit.run
%endmacro
    FV_RR 0, m, 0
    FV_RR 0, o, 0
%assign fv_i 1
%rep 3
    FV_RR fv_i, m, 0
    FV_RR fv_i, o, 0
    FV_RR fv_i, o, 1
 %assign fv_i fv_i + 1
%endrep
%assign fv_k 0

%macro FV_OLCODE 0
    shl bl, 1
    shl bl, 1
    lodsw
    or ax, ax
    jz %%o
    inc ax
    jnz %%n
    inc bx
%%o:
    inc bx
%%n:
%endmacro
; ffv_olmake - outline AL's runs into [ffv_ol]: the roll frames' at shift AL, 0 to 3. Two
; words a run, its rows' code and how many, the last ffv_blit's end. tools/fftable.py strips()
; holds a table's ball to the shapes there are. Clobbers everything but DS
FV_OLSZ     equ 48              ; eleven runs and the end
FV_OLN      equ 4
ffv_olmake:
    push ds
    pop es
    mov ah, FV_OLSZ
    push ax
    mul ah
    mov di, ax
    add di, ffv_ol              ; ES:DI = the runs
    pop ax
    mov ah, FV_RSZ
    push ax
    mul ah
    add ax, ffv_rmk
    xchg ax, si                 ; SI = the mask
    pop bp
    and bp, 3
    shl bp, 1                   ; BP = 2 x the shift
    mov dx, 0FF00h | FV_RH      ; DL = the rows, DH = the last row's shape (none)
.r:
    xor bx, bx                  ; BX = the row's three words: 0 m, 1 o, 2 k
    FV_OLCODE
    FV_OLCODE
    FV_OLCODE
    and bl, 0Fh                 ; (the first is m, or k and laid as m: or o, at shift 0)
    cmp bl, dh
    je .more
    mov dh, bl
    mov ax, [ds:bp + ffv_rrm]   ; the middle one not all ball,
    test bl, 4
    jz .c
    mov ax, [ds:bp + ffv_rro]   ; ...all ball and nothing behind it,
    cmp bl, 6
    je .c
    mov ax, [ds:bp + ffv_rro3]  ; ...or some
.c:
    stosw
    mov ax, 1
    stosw
    jmp short .rn
.more:
    inc word [di - 2]
.rn:
    dec dl
    jnz .r
    mov ax, ffv_blit.none
    stosw
    ret
ffv_rrm:    dw ffv_rr0m0, ffv_rr1m0, ffv_rr2m0, ffv_rr3m0
ffv_rro:    dw ffv_rr0o0, ffv_rr1o0, ffv_rr2o0, ffv_rr3o0
ffv_rro3:   dw 0, ffv_rr1o1, ffv_rr2o1, ffv_rr3o1

; A BLUR FRAME'S STRIPS (FLIPPER-SPEC 120), one stream for each of its four shifts: runs of
; rows of one shape - byte 2 x the shape (0 m, 1 o, 2 k: a word, two bits), byte rows - and
; behind each its rows' words, m the mask and then the pixels, o the pixels, k nothing; no
; rows end it. Whole they were 30KB on a Hercules, so they are 20, and are laid in fewer
; clocks. The code of a shape: FV_OB, by ffv_obj
%macro FV_OBW 1
 %ifidn %1, k
  %assign fv_k fv_k + 1
 %else
  %if fv_k
    add di, 2 * fv_k
   %assign fv_k 0
  %endif
  %ifidn %1, o
    movsw
  %else
    lodsw
    and ax, [es:di]
    or ax, [si]
    inc si
    inc si
    stosw
  %endif
 %endif
%endmacro
%macro FV_OB 3
    align 2, db 90h
ffv_ob_%1%2%3:
%%row:
 FV_OBW %1
 FV_OBW %2
 FV_OBW %3
    add di, FV_BW - FV_SPB + 2 * fv_k
 %assign fv_k 0
    loop %%row
    jmp ffv_blit.strip
%endmacro
    FV_OB m, o, m
    FV_OB m, m, k
    FV_OB o, o, k
    FV_OB m, o, k
    FV_OB k, m, k
    FV_OB k, m, m
    FV_OB k, o, m
    FV_OB o, m, k
    FV_OB m, k, k
    FV_OB o, o, m
    FV_OB k, o, k
    FV_OB o, m, m
    FV_OB m, m, m
ffv_ob_kkk:
    mov ax, FV_BW               ; (rows with nothing in them)
    mul cx
    add di, ax
    jmp ffv_blit.strip
    align 2, db 90h
%macro FV_OBJ 1-*               ; (a shape no frame has is mmm)
 %rep %0
    dw %1
  %rotate 1
 %endrep
%endmacro
ffv_obj:
    FV_OBJ ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmk, ffv_ob_mmm, ffv_ob_mom, ffv_ob_mmm, ffv_ob_mok, ffv_ob_mmm
    FV_OBJ ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mkk, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm
    FV_OBJ ffv_ob_omm, ffv_ob_mmm, ffv_ob_omk, ffv_ob_mmm, ffv_ob_oom, ffv_ob_mmm, ffv_ob_ook, ffv_ob_mmm
    FV_OBJ ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm, ffv_ob_mmm
    FV_OBJ ffv_ob_kmm, ffv_ob_mmm, ffv_ob_kmk, ffv_ob_mmm, ffv_ob_kom, ffv_ob_mmm, ffv_ob_kok, ffv_ob_mmm
    FV_OBJ ffv_ob_mmm, ffv_ob_mmm, ffv_ob_kkk

; ffv_bmake - every blur frame's strips, where its mask and pixels were: those go to the
; end of the ball's segment first, and each to a buffer before its strips are written
; (they grow from the front and never reach the next's). [ffv_bix] = where each is. Once.
; Clobbers everything but DS
ffv_bmake:
    push ds
    mov es, [ffv_ball0]
    mov ds, [ffv_ball0]
    mov si, FV_BLURO
    mov di, FV_BLURO + FV_BSTR - FFB_NBLUR * FV_BRAW
    mov cx, FFB_NBLUR * FV_BRAW / 2
    cld
    rep movsw
    pop ds
    mov di, FV_BLURO            ; ES:DI = the strips
    xor bx, bx                  ; BX = 2 x (frame x 4 + shift)
.f:
    push bx
    push di
    push es
    mov ax, FV_BRAW / 4
    shr bx, 1
    mul bx
    add ax, FV_BLURO + FV_BSTR - FFB_NBLUR * FV_BRAW
    mov si, ax
    push ds
    pop es
    push ds
    mov ds, [ffv_ball0]
    mov di, ffv_buf0
    mov cx, FV_BRAW / 2
    rep movsw
    pop ds
    pop es
    pop di
    pop bx
.s:
    mov [bx + ffv_bix], di
    push bx
    push di
    push es
    push ds
    pop es
    and bx, 6
    push bx
    mov si, ffv_buf0
    mov di, ffv_shm
    mov cx, FV_BH
    mov ax, [bx + ffv_shtm]
    call ax
    pop bx
    mov cx, FV_BH
    mov ax, [bx + ffv_sht5]
    call ax
    pop es
    pop di
    call .enc
    pop bx
    inc bx
    inc bx
    test bl, 6
    jnz .s
    cmp bx, 8 * FFB_NBLUR
    jb .f
    ret
.enc:                           ; [ffv_shm] and [ffv_shp] as strips at ES:DI
    mov si, ffv_shm
    mov dx, 0FF00h | FV_BH      ; DL = the rows, DH = the last row's shape (none)
.r:
    push si
    xor bx, bx
    FV_OLCODE
    FV_OLCODE
    FV_OLCODE
    pop si
    shl bx, 1
    cmp word [bx + ffv_obj], ffv_ob_mmm
    jne .c
    xor bx, bx
.c:
    cmp bl, dh
    je .more
    mov dh, bl
    mov al, bl
    xor ah, ah
    mov bp, di
    inc bp
    stosw
.more:
    inc byte [es:bp]
    mov cl, bl                  ; (its six bits, the first word's highest)
    shl cl, 1
    mov ch, 3
.w:
    lodsw
    shl cl, 1
    jc .k
    shl cl, 1
    jc .o
    stosw
.o:
    mov ax, [si + FV_BSZ - 2]
    stosw
    jmp short .wn
.k:
    shl cl, 1
.wn:
    dec ch
    jnz .w
    dec dl
    jnz .r
    xor ax, ax
    stosw
    ret
FV_BSTR     equ FFB6_STRIPS
%if FFB6_MORES != FV_BSTR - FFB_NBLUR * FV_BRAW
 %error "ffv_bmake: the claim is the chunk and FFB6_MORES"
%endif

; -----------------------------------------------------------------------------
; A ROLL FRAME IS KEPT ONCE (FLIPPER-SPEC 120), as the file has it, rows of 4 bytes, and
; the one an image wants is shifted 0 to 3 WORLD pixels - two bits each on both cards -
; into rows of 6 as it is laid. At four shifts all of them were 33KB more on a CGA and 54
; on a Hercules.
; FV_SHL bytes a row, shift, what comes in beside the row (0 a frame, 1 a mask: the table is
; kept) - a loop of CX rows from DS:SI to ES:DI. The row is held in three registers, first
; byte highest; three pixels right is a byte right and one pixel left. A roll's rows (4)
; have been turned already
; -----------------------------------------------------------------------------
%macro FV_TURN 1
 %if %1 = 5
    xchg al, ah
 %endif
%endmacro
%macro FV_SHL 3
ffv_sh%1%2%3:
%%row:
 %if %2 = 0
  %if %1 = 5
    movsw
    movsw
    lodsb
    mov ah, -%3
  %else
   %rep 2
    lodsw
    xchg al, ah
    stosw
   %endrep
    mov ax, -%3
  %endif
    stosw
 %elif %2 = 3
  %if %1 = 5
    lodsb
    mov ah, -%3
    mov bx, ax                  ; BX DX AX, a byte on
    lodsw
    xchg al, ah
    xchg ax, dx
    lodsw
    xchg al, ah
  %else
    lodsw
    mov dh, al
    mov bl, ah
    xor bh, bh
    lodsw
    mov dl, ah
    mov ah, al
    xor al, al
  %endif
  %rep 2
   %if %3
    stc
    rcl ax, 1
   %else
    shl ax, 1
   %endif
    rcl dx, 1
    rcl bx, 1
  %endrep
    FV_SHO
 %else
    lodsw
    FV_TURN %1
    mov bx, ax                  ; BX DX AX
    lodsw
    FV_TURN %1
    xchg ax, dx
  %if %1 = 5
    lodsb
    mov ah, al
    mov al, -%3
  %else
    xor ax, ax
  %endif
  %rep 2 * %2
   %if %3
    stc
    rcr bx, 1
   %else
    shr bx, 1
   %endif
    rcr dx, 1
    rcr ax, 1
  %endrep
    FV_SHO
 %endif
    loop %%row
    ret
%endmacro
%macro FV_SHO 0                 ; ...and out, in the file's order
    xchg ax, bx
    xchg al, ah
    stosw
    xchg ax, dx
    xchg al, ah
    stosw
    xchg ax, bx
    xchg al, ah
    stosw
%endmacro
%assign fv_i 0
%rep 4
    FV_SHL 4, fv_i, 0
    FV_SHL 5, fv_i, 0
    FV_SHL 5, fv_i, 1
 %assign fv_i fv_i + 1
%endrep
    align 2, db 90h
ffv_sht4:   dw ffv_sh400, ffv_sh410, ffv_sh420, ffv_sh430
ffv_sht5:   dw ffv_sh500, ffv_sh510, ffv_sh520, ffv_sh530
ffv_shtm:   dw ffv_sh501, ffv_sh511, ffv_sh521, ffv_sh531

; ffv_shift - frame [ffv_nfr] at shift [ffv_nsh], at [ffv_shp]; a blur frame, out of its
; strips, with its mask before it ([ffv_shm]) and CF = 1. The one in hand is not made again. ffv_shift1: AX the frame,
; BL the shift. Clobbers all but BP, DS
ffv_shift:
    mov ax, [ffv_nfr]
    mov bl, [ffv_nsh]
ffv_shift1:
    mov dx, ax
    shl dx, 1
    shl dx, 1
    add dl, bl
    cmp dx, [ffv_shk]
    je .have
    mov [ffv_shk], dx
    push ds
    pop es
    sub ax, FFB_BLUR0
    jae .blur
    xor bh, bh
    shl bx, 1
    add al, FFB_BLUR0
    mov ah, 4 * FV_RH
    mul ah
    add ax, FV_ROLL
    mov si, ax
    mov di, ffv_shp
    mov cx, FV_RH
    mov ax, [ffv_sht4 + bx]
    push ds
    mov ds, [ffv_ball0]
    call ax
    pop ds
    clc
    ret
.blur:                          ; (one under a rail, or part of it out of the view)
    mov bx, dx
    shl bx, 1
    mov si, [bx + ffv_bix - 8 * FFB_BLUR0]
    mov di, ffv_shm
    push ds
    mov ds, [ffv_ball0]
.run:
    lodsw
    mov dx, ax                  ; DL = 2 x the shape, DH = rows
    or dh, dh
    jz .e
.row:
    mov cl, dl
    shl cl, 1
    mov ch, 3
.w:
    shl cl, 1
    jc .k
    xor ax, ax
    shl cl, 1
    jc .o
    lodsw
.o:
    stosw
    lodsw
    jmp short .p
.k:
    shl cl, 1
    mov ax, 0FFFFh
    stosw
    inc ax
.p:
    mov [es:di + FV_BSZ - 2], ax
    dec ch
    jnz .w
    dec dh
    jnz .row
    jmp short .run
.e:
    pop ds
.have:
    cmp word [ffv_shk], 4 * FFB_BLUR0
    cmc
    ret
%if 4 * FV_RH > 255
 %error "ffv_shift: a roll frame's bytes are a byte"
%endif

; ffv_rmake - the roll frames' mask at its four shifts: [ffv_rmk], and [ffv_rmw] with its
; rows as far apart as a box's are; and the frames' words turned, first byte highest. Once
ffv_rmake:
    push ds
    pop es
    push ds
    mov ds, [ffv_ball0]
    mov si, FFB_HEAD
    mov di, ffv_shp             ; (as rows of 5)
    mov cx, FV_RH
    mov al, 0FFh
.w:
    movsw
    movsw
    stosb
    loop .w
    push es
    mov ax, ds
    mov es, ax
    mov di, si
    mov cx, FFB_NROLL * 2 * FV_RH
.t:
    lodsw
    xchg al, ah
    stosw
    loop .t
    pop es
    pop ds
    mov di, ffv_rmk
    xor bx, bx
.s:
    push bx
    mov si, ffv_shp
    mov cx, FV_RH
    call [ffv_shtm + bx]
    pop bx
    inc bx
    inc bx
    cmp bl, 8
    jb .s
    mov si, ffv_rmk
    mov di, ffv_rmw
    mov cx, 4 * FV_RH
.m:
    movsw
    movsw
    movsw
    add di, FV_BW - FV_SPB
    loop .m
    ret


%macro FFBALL_VARS 0
ffv_shm:    times FV_BSZ db 0   ; THE FRAME IN HAND (ffv_shift): a blur frame's mask...
ffv_shp:    times FV_BSZ db 0   ; ...and the pixels, together
ffv_rmk:    times 4 * FV_RSZ db 0 ; the roll frames' mask at its four shifts...
ffv_rmw:    times 4 * 2 * FV_RSZ db 0 ; ...and with a box's step from row to row
ffv_rp:     dw 0                ; ffv_blit: the next of a roll frame's runs
ffv_shp1:   db 0, 0             ; ffv_covblit: a run's shape
ffv_cvm:    times FV_BW * FV_BH db 0 ; ...and each row's cover, with a box's step
ffv_ol:     times FV_OLN * FV_OLSZ db 0 ; the roll frames' outlines
ffv_bix:    times 4 * FFB_NBLUR dw 0 ; the blur frames' strips: where each is, by frame and shift
ffv_shk:    dw 0                ; the frame in hand: its number x 4 + its shift
%endmacro
