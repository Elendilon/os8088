; =============================================================================
; os8088 - apps/flipper/ffcast.inc - WHAT STANDS IN ONE PLACE AND CHANGES ITS
; PICTURE, its poses in RAM (FLIPPER-SPEC 121). Included by ffvga.asm, whose
; pose store is video memory and full; a table that has none pays nothing.
;
; A BOX has poses. tools/ffcast.py cuts it into PIECES - sets of addresses, no
; address in two - and gives each piece its PICTURES, each different one once:
; a pose is a picture's number for every piece. So any pose follows any other:
; the pieces whose picture is another are written, and no more. A pose asked for
; while the last is still being written needs no care: what counts is what each
; piece shows ([cst_shown]) and what it is to show ([cst_want]).
;
; A picture is a STREAM that a tower of straight code runs (cst_tower): the
; commonest colour of each address to all four planes at once, then, a plane at
; a time, the pixels that are another. A piece is one critical stretch of a few
; thousand clocks in the time an image has left before its sync (FFV_HALF, CX =
; 4: the engine's ffe_ahead), and it is not begun while the beam would come upon
; it: nothing half made is ever on the glass. What a player can see between two
; images of a long change is a line down the box, new above it.
;
; WHERE THE BALL OR A LOOSE THING LIES the glass is not the table. Such a piece
; waits; when it has waited CST_WAIT images it is written with care, at the top
; of an image, when all that was owed to the glass is on it (FFV_CAST, AL =
; 0FFh): what lies on it is taken off, the piece written, what each keeps of the
; plate (ffv_sold, a slot's save) taken anew, and it is put back; and the ball is
; composed again and the thing made again over it.
;
; IT LIES IN THE COVER'S ROOM, with the palette by state: a table with a cover
; has no cast (tools/fftable.py refuses it), and FFHV_CAST is where it is asked.
; Written for this; the wheel's beam test is ffeng.asm's ffe_wheel's.
; =============================================================================
CST_WAIT    equ 6               ; images a piece waits for a ball or a thing to go off it...
CST_LATE    equ 16              ; ...for time, and, the ball still there, for the beam to be near
CST_GRD     equ 2               ; lines kept clear of the beam
CST_GRDA    equ 18              ; ...that is still to come: a tick and what the music does in it may
                                ; lie between the clock's reading and a piece's end
CST_MANY    equ 3               ; pieces a call writes at most
CST_ASK     equ 800             ; PIT counts a box takes to be asked what is to be done to it...
CST_ASKP    equ 120             ; ...a piece...
CST_LNCALL  equ 17              ; ...and in lines the beam goes, at the most: from the clock's
CST_LNASK   equ 11              ; reading to the first box (a timer's tick in it: 10), a box,
CST_LNASKP  equ 2               ; a piece...
CST_STAY    equ 40              ; lines the beam is waited for with a ball at rest
CST_REFL    equ 220             ; the lines it goes in a refresh (224)
CST_LEAST   equ 1200            ; ...and what is worth beginning with

    FFV_STATE
; ffv_cst_here - FFHV_CAST: DX = the segment that has the table's cast (FFC_CAST), from
; now on; 0: none, and whatever is asked is said to be done. Clobbers everything but DS
ffv_cst_here:
    mov byte [cst_on], 0
    or dx, dx
    jz .r
    mov es, dx
    cmp word [es:FFCB_MAGIC], 'CB'
    jne .r
    mov [cst_seg], dx
    mov ax, [es:FFCB_NB]        ; AL = its boxes, AH = its pieces
    mov [cst_b0], al
    mov [cst_nb], al
    xchg al, ah
    xor ah, ah
    mov [cst_n0], ax
    mov di, [es:FFCB_NEXT]      ; ...and there may be more of them in the palette's
    or di, di                   ; segment
    jz .one
    mov es, [ffv_cseg]
    mov [cst_seg + 2], es
    mov [cst_off + 2], di
    mov al, [es:di + FFCB_NB]
    add [cst_nb], al
.one:
    mov byte [cst_on], 1
    or byte [ffv_hdr + FFM_CARD + FFK_FLAGS], FFKF_AHD
    jmp short cst_towered
.r:
    ret

; cst_towered - once: the tower to a page's beginning, for a stream has the low bytes of its entries.
; (For a table with a cast, and one whose loose things are streams.) Clobbers CX, SI, DI, ES
cst_towered:
    cmp word [cst_go], 0
    jne .r
    push ds
    pop es
    mov si, cst_tower + FFCE_SIZE - 1
    mov di, cst_tower + 255
    and di, 0FF00h
    mov [cst_go], di
    add di, FFCE_SIZE - 1
    mov cx, FFCE_SIZE
    std
    rep movsb
    cld
.r:
    ret

; ffv_cst - FFV_CAST: AL = a box, DL = its pose, asked for -> AL = its pieces that are not
; so yet. AL = 0FFh, or 0FEh, nothing to be written with care in it (0FDh: and the first box first): an image begins, DX = the counts since its refresh did (below) -> AL =
; the loose thing that was made again, its bit, and CX = where in our segment the boxes'
; bytes are, how many of each one's pieces are not so yet. Clobbers everything but DS
ffv_cst:
    cmp byte [cst_on], 0
    je .no
    cmp al, 0FDh
    jb .ask
    mov [cst_soft], al
    call cst_image
    mov cx, cst_cnt
    ret
.no:
    xor al, al
    mov cx, cst_cnt             ; (all 0)
    ret
.ask:
    xor bh, bh
    mov bl, al
    push bx
    push dx
    call cst_box                ; ES:DI = the box, SI = where its pieces begin in [cst_shown]
    pop ax
    mov cl, [es:di + FFCX_N]
    xor ch, ch
    mul cl
    mov bx, [es:di + FFCX_IDS]
    add bx, ax                  ; ES:BX = the pose: a picture's number a piece
    xor dl, dl
.p:
    mov al, [es:bx]
    inc bx
    mov [si + cst_want - cst_shown], al
    cmp al, [si]
    je .s
    inc dx
.s:
    inc si
    loop .p
    pop bx
    mov al, dl
    mov [cst_cnt + bx], al
    or [cst_any], al
    ret

; cst_box - box BX: ES:DI = its record, SI = where its pieces begin in [cst_shown], BP = its
; block. Clobbers AX, DX
cst_box:
    xor si, si
    mov ax, bx
    xor di, di
    cmp al, [cst_b0]
    jb .b
    sub al, [cst_b0]
    mov si, [cst_n0]
    mov di, 2
.b:
    mov es, [cst_seg + di]
    mov bp, [cst_off + di]
    mov ah, FFCX_SIZE
    mul ah
    mov di, [es:bp + FFCB_BOXES]
    add di, ax
    mov al, [es:di + FFCX_P]
    xor ah, ah
    add si, ax
    add si, cst_shown
    ret

; ffv_cst_go - FFV_HALF: AX = the PIT counts there are, DX = the counts since the refresh
; on the glass began: CST_MANY PIECES at most, first those of a box in the view, then those of
; one that is not. CF = 1: none. CF = 0, AL = 0: nothing written, the beam is on one - the engine
; asks again. Clobbers everything but DS
ffv_cst_go:
    cmp byte [cst_any], 0
    je .none
    cmp byte [cst_on], 0        ; (its claim is lent, and was not to be had again: what is
    je .none                    ; still to come waits for the block)
    cmp ax, 7FFFh               ; (counted down below 0, and compared so)
    jbe .t
    mov ax, 7FFFh
.t:
    mov [cst_left], ax
    mov word [cst_with], CST_MANY << 8 | 1
    call cst_scan
    mov al, [cst_done]
    jnc .r
    cmp byte [cst_spin], 1      ; (CF = 1: none that the beam keeps)
.r:
    ret
.none:
    stc
    ret

; cst_scan - PIECES FOUND AND WRITTEN: [cst_left] = the counts they may take, DX = the beam's,
; [cst_with] = 1 onto a glass that is the table alone, 0 with care, [cst_many] = how many at
; most. A box is asked first - has it anything to come, is it in the view, does a ball or a
; thing lie on it - and a piece's own questions are a few compares; what each asking takes is
; counted. (With every piece asked everything, twenty of a pelican's took 12k to 20k clocks of
; an image, and it was late by them.) -> CF = 1: none was; [cst_spin] = 1: the beam kept one
cst_scan:
    xchg ax, dx                 ; WHERE THE BEAM IS, a line of the table's
    mov cx, 16
    mul cx
    div word [ffv_hdr + FFM_CARD + FFK_LINE]
    sub ax, [ffv_hdr + FFM_CARD + FFK_B0]
    add ax, [ffv_cur]
    mov [cst_row], ax
    add ax, byte CST_LNCALL
    mov [cst_rowl], ax
    mov word [cst_spin], 0      ; (and [cst_done])
    mov bl, [cst_at]            ; (on from where this image's last one was found)
    xor bh, bh
    jmp short .box
.pass:
    xor bx, bx
.box:
    cmp byte [cst_cnt + bx], 0
    jne .some
.nb:
    inc bx
    cmp bl, [cst_nb]
    jb .box
    dec byte [cst_pass]
    jns .pass
    call .top
.out:                           ; CF = 1: none was written
    cmp byte [cst_done], 1
    ret
.top:                           ; (the next look is from the first box again)
    mov word [cst_at], 0100h
    ret
.some:
    cmp word [cst_left], CST_LEAST
    jl .out
    sub word [cst_left], CST_ASK
    add word [cst_rowl], byte CST_LNASK
    call cst_box
    mov ax, [ffv_cur]           ; in the view that shows, or in the next?
    call cst_in
    mov al, 1
    jnc .lit
    mov ax, [ffv_line]
    call cst_in
    mov al, 0
.lit:
    mov [cst_lit], al           ; (one that is not on the glass has no beam to mind)
    jnc .y
    cmp al, [cst_pass]
    je .this
    jmp short .nb
.y:
    cmp byte [cst_pass], 1
    jne .nb
.this:
    cmp byte [es:di + FFCX_SPR], 0FFh
    je .free
    call cst_ready
    jc .nb
.free:
    call cst_clear              ; (nothing on the box, nothing on a piece of it)
    mov al, 0
    adc al, 0
    mov [cst_lies], al
    mov cl, [es:di + FFCX_N]
    xor ch, ch
    mov al, FFCP_SIZE
    mul byte [es:di + FFCX_P]
    add ax, [es:bp + FFCB_PIECES]
    xchg ax, di                 ; ES:DI = its first piece
    push bx
.p:
    lodsb                       ; the next that is not as it is to be
    cmp al, [si + cst_want - cst_shown - 1]
    jne .piece
.pn:
    add di, byte FFCP_SIZE
    loop .p
    pop bx
.nb2:
    jmp .nb
.piece:
    mov ax, [es:di + FFCP_COST]
    cmp ax, [cst_left]
    jg .less                    ; (another of it may be cheaper)
    cmp byte [cst_with], 1
    jne .care
    cmp byte [cst_lit], 0
    je .beam
    mov al, [es:di + FFCP_LINES] ; THE BEAM will not be on its first line till it is done:
    xor ah, ah
    add ax, [cst_rowl]
    add ax, byte CST_GRDA
    mov dx, [es:di + FFCP_Y1]
    add dx, byte CST_GRD
    cmp dx, [cst_row]
    jg .come
    sub ax, CST_REFL            ; (it is past its last, and comes back)
.come:
    cmp ax, [es:di + FFCP_Y0]
    jle .beam
    mov byte [cst_spin], 1
.less:
    sub word [cst_left], CST_ASKP
    add word [cst_rowl], byte CST_LNASKP
    jmp short .pn
.beam:
    cmp byte [cst_lies], 0
    je .go
    call cst_clear
    jnc .go
    mov byte [cst_kept], 1
    jmp short .less
.care:                          ; (what lies under something, while that is what has waited)
    cmp byte [cst_age], CST_WAIT
    jbe .any
    call cst_clear
    jnc .less
.any:
    push cx
    push si
    push di
    push es
    lea bx, [si - 1]
    sub bx, cst_shown
    call cst_care
    pop es
    pop di
    pop si
    pop cx
    jc .less
    pop bx
    mov byte [cst_age], CST_WAIT ; (one is next image's, if it is still so: the wait was one)
    mov byte [cst_done], 1
    clc
    ret
.go:
    push cx
    push si
    push di
    push es
    lea bx, [si - 1]
    sub bx, cst_shown           ; BX = its number
    mov ax, [es:di + FFCP_COST]
    sub [cst_left], ax          ; (and what comes after it)
    mov al, [es:di + FFCP_LINES]
    xor ah, ah
    add [cst_rowl], ax
    mov dx, ax                  ; (what it takes at the most; and at the least a quarter less, for a
    shr dx, 1                   ; piece the beam is said to have passed)
    shr dx, 1
    inc dx
    sub ax, dx
    add [cst_row], ax
    call cst_write
    pop es
    pop di
    pop si
    pop cx
    mov byte [cst_done], 1
    dec byte [cst_many]
    jnz .less
    pop bx
    mov [cst_at], bl
    clc
    ret

; cst_in - CF = 0: the box or piece at ES:DI has a line of the view at AX. Clobbers AX
cst_in:
    cmp [es:di + FFCP_Y1], ax
    jbe .n
    add ax, 200
    cmp ax, [es:di + FFCP_Y0]
    jbe .n
    clc
    ret
.n:
    stc
    ret

; cst_ready - CF = 1: a sprite of the store stands in box ES:DI (a flipper that is put there or
; taken away) and is still owed to the glass in the view: it goes first. Out of the view, where
; it would wait for one, it is paid now - but for one that takes turns in the store, which may
; not have it (FLIPPER-SPEC 119.5): the box waits till it is seen. Keeps BX, SI, DI, ES
cst_ready:
    push bx
    mov bl, [es:di + FFCX_SPR]
    xor bh, bh
    cmp byte [ffv_po + bx], 0
    je .ok
    push si
    push di
    push es
    shl bx, 1
    mov si, [ffv_recp + bx]
    shr bx, 1
    mov ax, [si + FFJF_Y]
    mov dx, ax
    add dx, [si + FFJF_H]
    mov cx, [ffv_cur]
    call .in
    jc .w
    mov cx, [ffv_line]
    call .in
    jc .w
    cmp bl, [ffv_nst]
    cmc
    jc .w
    call ffv_lmode
    call ffv_pone
    call ffv_ldone
    clc
.w:
    pop es
    pop di
    pop si
.ok:
    pop bx
    ret
.in:                            ; CF = 1: AX to DX has a line of the view at CX
    cmp cx, dx
    jae .o
    add cx, 200
    cmp ax, cx
    ret
.o:
    clc
    ret

; cst_clear - CF = 1: THE BALL OR A LOOSE THING LIES on the box or piece at ES:DI, or what is
; still to go down with this image's sync does: the ball's box now and the last image's, a
; slot's box, a slot's cell that is owed. Keeps BX, SI, DI, ES; clobbers AX, DX
cst_clear:
    push si
    push bx
    mov si, ffv_o
    cmp byte [ffv_old], 0
    je .o
    call cst_on1
    jc .r
.o:
    mov si, cst_obox
    cmp byte [cst_oball], 0
    je .l
    call cst_on1
    jc .r
.l:
    test byte [ffv_lhalf], FFLO_REST ; (a cell half made has the plate as it was)
    jz .l1
    mov si, ffv_lb
    call cst_on1
    jc .r
.l1:
    cmp byte [ffv_lon], 0
    je .c0
    mov si, ffv_ls
.s:
    cmp byte [si + LS_ON], 0
    je .sn
    call cst_on1
    jc .r
.sn:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .s
.c0:
    mov bx, [ffv_lfst]          ; (a thing gone in this image owes the plate where it was)
.c:
    cmp bx, [ffv_nspr]
    jae .ok
    cmp byte [ffv_po + bx], 0
    je .cn
    shl bx, 1
    mov si, [ffv_recp + bx]
    shr bx, 1
    call cst_on1                ; (a record begins as a box: X, Y, W, H)
    jc .r
.cn:
    inc bx
    jmp short .c
.ok:
    clc
.r:
    pop bx
    pop si
    ret

; cst_on1 - CF = 1: the box at SI (address, line, addresses, lines) meets the one at ES:DI.
; Clobbers AX
cst_on1:
    mov ax, [si + LB_Y]
    cmp ax, [es:di + FFCP_Y1]
    jae .n
    add ax, [si + LB_H]
    cmp ax, [es:di + FFCP_Y0]
    jbe .n
    mov al, [si + LB_A]
    cmp al, [es:di + FFCP_X1]
    jae .n
    add al, [si + LB_W]
    cmp al, [es:di + FFCP_X0]
    jbe .n
    stc
    ret
.n:
    clc
    ret

; cst_pic - piece BX, ES:DI its record, is to show [cst_want]'s picture and from now on does:
; SI = its stream, BP = the place its addresses are reckoned from. Clobbers AX
cst_pic:
    mov byte [cst_idle], 0
    mov al, [cst_want + bx]
    mov [cst_shown + bx], al
    push bx
    mov bl, [es:di + FFCP_BOX]
    xor bh, bh
    dec byte [cst_cnt + bx]
    pop bx
    xor ah, ah
    shl ax, 1
    mov si, [es:di + FFCP_PICS]
    add si, ax
    mov si, [es:si]
    mov bp, [es:di + FFCP_ORG]
    ret

; cst_write - piece BX, ES:DI its record, onto the glass. Write mode 0, as it is found, and
; the four planes after. Clobbers everything but DS
cst_write:
..@ffv_t_cst0:
    call cst_pic
; cst_run - a stream, ES:SI, reckoned from address BP: likewise. (A loose thing's parts: ffloose.inc)
cst_run:
    mov bx, [cst_go]
    mov dx, 3C5h                ; (the sequencer stands at its map mask)
    xor cx, cx
    push ds
    push es
    mov es, [ffv_vseg]
    pop ds
    call .go
    pop ds
    mov al, 0Fh
    out dx, al
..@ffv_t_cst1:
    ret
.go:
    add bx, byte FFCE_EVEN      ; (an entry that writes nothing and takes the first item)
    jmp bx                      ; STKBALANCE-OK: the tower's end returns

; cst_image - AN IMAGE BEGINS: all that was owed in the view is on the glass, nothing is
; composed. The ball's box is kept, for cst_clear; one of the things that lay on a piece
; written with care is made again; and a piece that has waited for a clear place, or for time,
; is written WITH CARE. DX = the counts since the refresh on the glass began -> AL = the bit of
; the slot made again. ONE AN IMAGE, for slots may share a cell
cst_image:
    push ds
    pop es
    mov si, ffv_o
    mov di, cst_obox
    movsw
    movsw
    movsw
    movsw
    mov al, [ffv_old]
    mov [cst_oball], al
    mov byte [cst_pass], 1      ; (from the box that was being written on, till it is whole: by turns,
    cmp byte [cst_soft], 0FEh   ; or his eyes, the first, had all the time there is and the others
    je .on                      ; never came to stand)
    call cst_scan.top
.on:
    cmp byte [cst_hit], 0
    jne .again
    cmp byte [cst_any], 0
    je .r0
    xor al, al                  ; (is there any still?)
    mov bl, [cst_nb]
    xor bh, bh
.any:
    or al, [cst_cnt + bx - 1]
    dec bx
    jnz .any
    mov [cst_any], al
    or al, al
    jnz .some
    mov [cst_age], al
    jmp short .r0
.some:
    inc byte [cst_idle]         ; (images since a piece was written: time is all it wants)
    cmp [cst_kept], bh
    je .k
    mov [cst_kept], bh          ; (...since the first that a ball or a thing kept)
    inc byte [cst_age]
.k:
    cmp byte [cst_soft], 0FFh   ; (a ball is in play: what lies under something waits for it to
    jne .r0                     ; have gone)
    cmp byte [cst_age], CST_WAIT
    ja .go
    cmp byte [cst_idle], CST_LATE
    jb .r0
.go:
    mov word [cst_left], 7FFFh
    mov word [cst_with], 0100h
    call cst_scan
    cmp byte [cst_hit], 0
    je .r0
.again:                         ; the lowest of them, as it was asked for
    mov bl, [cst_hit]
    mov si, ffv_ls
    xor ax, ax
    mov cl, 1
.t:
    test bl, cl
    jnz .this
    add si, LS_SIZE
    inc ax
    shl cl, 1
    jmp short .t
.this:
    not cl
    and [cst_hit], cl
    not cl
    cmp byte [si + LS_ON], 0    ; (gone since)
    je .r0
    push cx
    mov dx, [si + LS_PIC]
    mov cx, [si + LS_X]
    mov si, [si + LS_LN]
    call ffv_loose
    pop ax
    ret
.r0:
    xor al, al
    ret

; cst_care - piece BX, ES:DI its record, onto a glass that is NOT the table alone: what lies on
; it is taken off - its rows of the piece's kept as they stand, and those it keeps of the plate
; put there - the piece is written as any is, and what is there now is the plate each keeps,
; and what stood there stands there again. The glass's part of it is right from here on; what
; is inside a thing's box has the old picture between its pixels till it is made again, which
; is this image's work ([cst_hit]: the slot), as is the ball's composing. All of it with the
; beam elsewhere. Every copy is through the latches, and free places are used that an image
; has not begun to use: the ball's other save, the compose buffer. (What this was first read
; the stream an item at a time and asked of each what it lies under: 17k to 84k clocks.)
; -> CF = 1: not now: the beam, or two things on it. Clobbers everything but DS
OV_G        equ 0               ; one of what lies on it: its place on the glass, ...
OV_V        equ 2               ; ...in what it keeps of the plate...
OV_T        equ 4               ; ...and in where it stands meanwhile...
OV_W        equ 6               ; ...addresses...
OV_H        equ 8               ; ...lines
OV_SIZE     equ 10
cst_care:
    push bx
    mov al, [es:di + FFCP_LINES]
    xor ah, ah
    add ax, 3 + CST_GRD
    mov [cst_olin], ax          ; (what it takes, in lines the beam goes)
    mov word [cst_ohit], 0
    mov bp, cst_ov
    mov cl, 1                   ; the slots first: CL = its bit
    mov si, ffv_ls
    cmp word [ffv_lot], 0
    je .ball
.s:
    cmp byte [si + LS_ON], 0
    je .sn
    call cst_on1
    jnc .sn
    cmp bp, cst_ov              ; (one has the compose buffer: a second, not now)
    jne .not
    mov [cst_ohit], cl
    push cx
    push di
    mov ax, si                  ; where it keeps the plate
    sub ax, ffv_ls
    mov cl, LS_SIZE
    div cl
    mov ah, FFLS_SIZE
    mul ah
    add ax, [ffv_lot]
    add ax, FFLO_SLOTS + FFLS_S0
    mov cl, [si + LS_SV]
    xor ch, ch
    shl cx, 1
    add ax, cx
    xchg ax, di
    mov ax, [di]
    pop di
    mov dx, [ffv_sold]          ; (the compose buffer is at the table's end, and the ball's
    cmp dx, [ffv_snew]          ; saves behind it)
    jb .sb
    mov dx, [ffv_snew]
.sb:
    sub dx, FFV_S0
    call .put
    pop cx
.sn:
    add si, LS_SIZE
    shl cl, 1
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .s
.ball:
    cmp byte [ffv_old], 0
    je .have
    mov si, ffv_o
    call cst_on1
    jnc .have
    mov ax, [ffv_sold]
    mov dx, [ffv_snew]
    call .put
    mov byte [cst_ohit + 1], 1
.have:
    pop bx
    cmp byte [cst_lit], 0       ; THE BEAM is past it and not back before it is done...
    je .ok
    mov ax, [cst_rowl]
    add ax, [cst_olin]
    sub ax, [es:di + FFCP_Y0]
    jle .ok                     ; ...or not there before it is
    mov cx, [es:di + FFCP_Y1]
    add cx, byte CST_GRD
    sub cx, [cst_row]
    jg .stay
    xor cx, cx
.stay:                          ; (it will be past it in so many lines. A ball at rest has
    cmp byte [cst_idle], CST_LATE ; every image begin with the beam at one place: some lines
    ja .long                    ; are waited for, or it was there each time; and as many as
    cmp cx, byte CST_STAY       ; it takes when nothing has been written for so long: a late
    ja .not1                    ; image, and not half a ball)
.long:
    add ax, cx
    cmp ax, CST_REFL
    jg .not1
    jcxz .ok
    mov ax, 18                  ; (LOOP: 17 clocks, a line of the table 303)
    mul cx
    xchg ax, cx
.w:
    loop .w
.ok:
..@ffv_t_care0:
    mov ax, [cst_ohit]
    mov [cst_hit], al
    or ah, ah
    jz .nb
    mov word [ffv_ofr], 0FFFFh  ; (the ball is composed again, whether it moves or not)
.nb:
    push bx
    push es
    push di
    mov [cst_oend], bp
    call ffv_lmode
.off:                           ; the last on it is the first off it
    cmp bp, cst_ov
    je .bare
    sub bp, byte OV_SIZE
    mov si, [ds:bp + OV_G]
    mov di, [ds:bp + OV_T]
    call .cp
    mov si, [ds:bp + OV_V]
    mov di, [ds:bp + OV_G]
    call .cp
    jmp short .off
.bare:
    call .m0
    pop di
    pop es
    pop bx
    call cst_write
    call ffv_lmode
    mov bp, cst_ov
.on:
    cmp bp, [cst_oend]
    je .there
    mov si, [ds:bp + OV_G]
    mov di, [ds:bp + OV_V]
    call .cp
    mov si, [ds:bp + OV_T]
    mov di, [ds:bp + OV_G]
    call .cp
    add bp, byte OV_SIZE
    jmp short .on
.there:
    call .m0
..@ffv_t_care1:
    clc
    ret
.m0:
    mov dx, 3CEh                ; write mode 0
    mov ax, 4005h
    out dx, ax
    ret
.not:
    pop bx
.not1:
    stc
    ret
.cp:
    push bp
    mov bx, [ds:bp + OV_W]
    mov bp, [ds:bp + OV_H]
    call ffv_lcopy
    pop bp
    ret
.put:                           ; the box at SI, that keeps the plate from AX on and may stand
    push ax                     ; from DX on (80 to a line, both), on the list at BP, as far as
    push dx                     ; the piece's lines go. Clobbers AX, BX, CX, DX
    mov ax, [si + LB_Y]
    mov cx, ax
    add cx, [si + LB_H]
    cmp ax, [es:di + FFCP_Y0]
    jae .p0
    mov ax, [es:di + FFCP_Y0]
.p0:
    cmp cx, [es:di + FFCP_Y1]
    jbe .p1
    mov cx, [es:di + FFCP_Y1]
.p1:
    sub cx, ax
    mov [ds:bp + OV_H], cx
    mov dx, cx                  ; (a line of it is four copies: some 5 of the beam's)
    shl cx, 1
    shl cx, 1
    add cx, dx
    add [cst_olin], cx
    mov dx, ax
    sub dx, [si + LB_Y]
    call ffv_mul80
    add ax, [si + LB_A]
    mov [ds:bp + OV_G], ax
    xchg ax, dx
    call ffv_mul80
    pop dx
    add dx, ax
    mov [ds:bp + OV_T], dx
    pop dx
    add dx, ax
    mov [ds:bp + OV_V], dx
    mov ax, [si + LB_W]
    mov [ds:bp + OV_W], ax
    add bp, byte OV_SIZE
    ret

; THE TOWER. BX = its page, DS:SI = the stream, ES = the card's, DX = the sequencer's data,
; CH = 0, BP = the piece's place. An item is two bytes: how far DI goes on, and the low byte
; of where in here to go. Moved to a page's beginning by ffv_cst_here (nothing in it is
; an address)
%macro CST_NEXT 0
    lodsw
    mov cl, al
    add di, cx
    mov bl, ah
    jmp bx                      ; STKBALANCE-OK: into the tower
%endmacro
cst_tower:
    times FFCE_EVEN movsw       ; an even run: entered so many words before the end
    CST_NEXT
    times FFCE_ODD - ($ - cst_tower) movsw ; an odd one
    movsb
    CST_NEXT
    times FFCE_PASS - ($ - cst_tower) nop
    mov al, cl                  ; another plane, or all four: how far on is the mask
    out dx, al
    mov di, bp
    CST_NEXT
    times FFCE_ONE - 8 * FFCE_ONES - ($ - cst_tower) nop
%rep FFCE_ONES                  ; pixels by themselves: how far on, and the pixel. DI stands on
    lodsw                       ; the last
    mov cl, al
    add di, cx
    mov [es:di], ah
%endrep
    CST_NEXT
    times FFCE_END - ($ - cst_tower) nop
    ret
    times FFCE_SIZE - ($ - cst_tower) db 0
    times 255 db 0              ; (what it moves by at most)
cst_go:     dw 0                ; where it stands (0: not moved yet)
cst_on:     db 0                ; the cast is there
cst_soft:   db 0                ; 0FEh, 0FDh: nothing is written with care in this image (and from the first box)
cst_any:    db 0                ; a piece may not be as it is to be
cst_b0:     db 0                ; the first block's boxes...
cst_nb:     db 0                ; ...both blocks'...
cst_n0:     dw 0                ; ...and the first's pieces
cst_seg:    dw 0, 0             ; the blocks: their segments, and where in them
cst_off:    dw 0, 0
cst_left:   dw 0                ; cst_scan: the counts there are, the beam's line - no
cst_row:    dw 0                ; further than it is, and no less far - ...
cst_rowl:   dw 0
cst_with:   db 0                ; ...1, or 0 with care, ...
cst_many:   db 0                ; ...how many pieces yet, ...
cst_at:     db 0                ; ...the box to begin at...
cst_pass:   db 1                ; ...1: boxes in a view, then 0: those in none...
cst_spin:   db 0                ; ...the beam is on one that could go...
cst_done:   db 0                ; ...one was written...
cst_lit:    db 0                ; ...the box is on the glass...
cst_lies:   db 0                ; ...and a ball or a thing is on it
cst_ov:     times 2 * OV_SIZE db 0 ; cst_care: what lies on the piece...
cst_oend:   dw 0                ; ...its end...
cst_olin:   dw 0                ; ...the lines the beam goes in it...
cst_ohit:   dw 0                ; ...the slot's bit, and in the high byte 1 for the ball
cst_idle:   db 0                ; images since a piece was written
cst_kept:   db 0                ; a ball or a thing kept one from it in this image...
cst_age:    db 0                ; ...and in so many, till every piece is written
cst_hit:    db 0                ; the slots that are to be made again, a bit each
cst_oball:  db 0                ; there was a ball on the glass as the image began...
cst_obox:   dw 0, 0, 0, 0       ; ...and its box
cst_cnt:    times FFCB_MAXB db 0 ; a box's pieces that are not as they are to be
cst_shown:  times FFCB_MAXP db 0 ; the picture each piece shows...
cst_want:   times FFCB_MAXP db 0 ; ...and the one it is to
    FFV_STAY
