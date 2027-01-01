; =============================================================================
; os8088 - apps/flipper/ffvspout.inc - THE WHALE'S SPOUT (FLIPPER-SPEC 126.11): a column of
; water under a ball that is carried up, all the way from the pit. The VGA's module's alone.
;
; NOTHING OF IT IS DRAWN TWICE. An image draws the rows the ball has left since the last,
; and those stand; that the water RUNS is three palette entries that take turns (the
; table's groups FFOS_JET*).
;
; IT LEANS out of the pit after the ball, a row at whatever pixel that takes, and past the bend IT STANDS UPRIGHT IN ONE PLACE, on
; whole addresses ([sp_ua]): a row is four copies there. Upright rows go, before the ball is composed, into what
; the ball's box keeps (ffv_sold), so that the box's one copy after the sync has water and ball; those that
; lean, and what an image that was late leaves open, come behind that copy, under the box.
;
; EVERY COPY IS THE LATCHES'. The plate under it is kept in VIDEO MEMORY, SP_CELLS addresses a
; row: in the cell the loose things are made in and the places two of them have for theirs, for while a
; column stands nobody of those is drawn (ffocv.inc ffov_wet). So it takes no memory, and the help
; pages, which keep those lines, find it as they left it.
;
; IT PASSES BEHIND TWO FLIPPERS A SIDE, upright. The table's file has, for each pose of theirs, a word a line: the pixels of
; the column's four addresses that are NOT the flipper's (tools/ffspout.py, which says no where one comes
; by a row that leans). A FLIPPER THAT MOVES goes out at once, over the water. What poses a row has seen since its water was
; last right is noted ([sp_seen]); from that and the masks follows, to the pixel, where the plate has been bared (free
; now, a flipper's in one of those) and is kept, and where the kept one is good; SP_BACK rows an image are put right.
;
; WHEN THE BALL IS LET GO the column stands, and its foot comes up as fast as the played page's
; does: SP_RISE lines a refresh, from the pit.
;
; TWO WAYS TO BUILD IT, `make FF_SPOUT=steady` and without: -DFFV_STEADY has the ball not turn while it is carried up and nobody
; else move till the column is gone (here, FFV_BALLC, ffov_image), which is some 12k clocks an image; without it they all go on,
; but for SP_STILL images behind a flipper that moves.
;
; NEW: no ancestor (the played page's column, surf/play/play.src.html, is what it is like).
; =============================================================================
SP_MOUTHX   equ 168             ; the pit's mouth, where it comes out of the foam (tools/ffsurfcast.py blows()): the middle
SP_MOUTHY   equ 600             ; of its foot, and the line under that, the foam's first
SP_CELLS    equ 5               ; addresses a row is kept with: 16 pixels from any one on
SP_WIDE     equ 16              ; its pixels across
SP_UPL      equ 76              ; where its middle is once it stands upright, a way to the left...
SP_UPR      equ 252             ; ...and one to the right
SP_FROML    equ 478             ; the ball's line from which on up it goes there...
SP_FROMR    equ 498
SP_OFFL     equ 1               ; ...and under that it is under the ball; on the left this far to its right, past the tip of
                                ; the bottom flipper, which is at 68
SP_ROWL     equ 484             ; the rows over this one are upright
SP_ROWR     equ 504
SP_LEAN0    equ 484             ; the first row that can lean, of SP_NLEAN
SP_NLEAN    equ SP_MOUTHY - SP_LEAN0
SP_LINE0    equ 50              ; the line that has the first place for the plate (the pit's lines
                                ; have the cell's, which is there to be had at once)
SP_FOOT     equ 6               ; lines from the ball's middle to where the column stands under it: its last one
SP_BELOW    equ 24              ; lines under the view that it is kept for when the ball is let go, as the view may come back
SP_RISE     equ 11              ; lines a refresh its foot comes up, let go
SP_MOST     equ 24              ; rows of its foot that go in one image...
SP_MOSTL    equ 16              ; ...where they lean...
SP_FEW      equ 12              ; ...by a flipper...
SP_FEW1     equ 8               ; ...and that when the ball is let go: it is in play...
SP_LEAST    equ 3               ; ...and by the ball
SP_LATE     equ 3               ; let go, every third image has some whether it has the time or not
SP_TIME     equ 14500           ; what may wait goes in an image that has the time: PIT counts to the sync, carried...
SP_TIME1    equ 10000           ; ...and let go
SP_TIME2    equ 17000           ; ...and for what is put right behind a flipper...
SP_WAITS    equ 5               ; ...and the images that waits for one
SP_BACK     equ 6               ; the rows of that in an image; half as many when it has waited
SP_STILL    equ 10              ; images that the ball does not turn behind a flipper that moves (ffocv.inc's FFOV_CALMS: the others)
SP_CHUNK    equ 32              ; rows in one go, at most
SP_TROWS    equ 9               ; its tile: rows, and addresses across: the left edge by where in an address a
SP_TWIDE    equ 11              ; row begins, 1 2 3 0; two of water; the right edge of 0; water; the right edge of
                                ; 1 2 3. So a row from an address's first pixel on is the four from SP_T0
SP_T0       equ 3

; the table's block (tools/ffspout.py), behind the clips; its place is the word behind the loose
; pictures' records
SPB_TILE    equ 0               ; word: the tile's place in VRAM, 80 to a line
SPB_RING    equ 2               ; word: the rows there are for the plate; then where: SP_NRING times how
SP_NRING    equ 7               ; many and their first's place, 80 from one to the next
SPB_FIN     equ SPB_RING + 2 + 4 * SP_NRING ; the flippers 2 to 5, SPF_SIZE a record: the left way meets 2 and 4, the right one 3
SP_FIN0     equ 2               ; and 5
SP_NFIN     equ 4
SPF_LO      equ 0               ; words: the lines any pose of it has pixels in the column: the first, the one past the last;
SPF_HI      equ 2
SPF_POSE    equ 4               ; ...then for each pose words: its first line, its lines, where its masks are in the block, a
SPF_Y       equ 0               ; word a line, a nibble an address, the first lowest
SPF_H       equ 2
SPF_AT      equ 4
SPF_PSIZE   equ 6
SPF_NPOSE   equ 3
SPF_SIZE    equ SPF_POSE + SPF_NPOSE * SPF_PSIZE
SPB_LOW     equ SPB_FIN + SP_NFIN * SPF_SIZE ; bytes, by a blurred ball's frame: the lines under it that its box has and it has not,
                                ; but for what it trails
SPB_PIX     equ SPB_LOW + FFB_NBLUR ; the tile, plane after plane
SP_Z0       equ 60              ; the lines a flipper can have pixels in the column: from here on, so many
SP_NZ       equ 176

SPO_GROW    equ 0               ; what is done with upright rows: their plate kept and the water put down...
SPO_BACK    equ 1               ; ...the plate put back...
SPO_REDO    equ 2               ; ...or made right behind a flipper that has moved

; -----------------------------------------------------------------------------
; ffv_sp - FFV_POSE's FFV_SPOUT, once an image before the ball is composed: AL = FFSPV_*;
; CX, SI = the ball's place (pixels, line), DX = the PIT counts there are to the
; sync. -> AL = 1 while any of it stands. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_sp:
    cmp al, FFSPV_HOLD
    jne .up
    jmp ffv_sptile              ; (the hold: a piece of its tile)
.up:
%ifdef FFV_STEADY
    mov [sp_still], al          ; (as long as it is carried)
%else
    cmp byte [sp_still], 0
    je .st
    dec byte [sp_still]
    or al, al
    jnz .st
    mov [sp_still], al
.st:
%endif
    mov [sp_left], dx
    mov [sp_y], si
    or al, al
    jz .where
    mov bx, sp_sides
    cmp al, FFSPV_UPL
    jne .side
    add bx, byte 8
    add cx, byte SP_OFFL
.side:
    cmp si, [bx + 4]            ; under the bend it is where the ball is
    jae .leans
    mov cx, [bx]
.leans:
    mov [sp_x], cx
.where:
    cmp al, [sp_on]
    je .on
    mov [sp_on], al
    or al, al
    jz .let
    push bx                     ; IT BEGINS (one that stands yet goes first)
    call ffv_spdown
.new:
    call ffv_sptile             ; (a hold as short as none: what is still to come of the tile)
    cmp byte [sp_tn], 4 * SP_TROWS + 1
    jb .new
    pop bx
    mov ax, [bx + 2]
    mov [sp_ua], ax
    mov ax, [bx + 6]
    mov [sp_row], ax
    call ffv_spbegin
    mov word [sp_ax], SP_MOUTHX
    mov ax, SP_MOUTHY
    mov [sp_t], ax
    mov [sp_b], ax
    mov [sp_pit], ax
    mov byte [sp_up], 1
    jmp short .on
.let:                           ; LET GO: its foot begins to come up
    mov ax, [ffv_now]
    mov [sp_t0], ax
    mov byte [sp_tn], 0         ; (the next hold makes the tile again)
.on:
    cmp byte [sp_up], 0
    je .r
    call ffv_spdry              ; (first: a ball that has come far in a late image wants the places its foot has yet)
    cmp byte [sp_on], 0
    je .r
    call .grow
    call ffv_spplan
.r:
    mov al, [sp_up]
    ret
.grow:                          ; UPRIGHT, AND ALL FOUR ADDRESSES IN THE BALL'S BOX as it is on the glass: to the ball's middle, but not over
    cmp byte [ffv_old], 0       ; that box. Else it comes behind the sync
    je .g9
    mov bx, [sp_t]
    cmp bx, [sp_row]
    ja .g9
    mov dx, [ffv_o + B_Y]
    mov ax, [sp_y]
    cmp ax, dx
    jae .g1
    mov ax, dx
.g1:
    mov cx, bx
    sub cx, ax                  ; CX = the rows, AX = the first
    jbe .g9
    add dx, [ffv_o + B_H]
    cmp bx, dx
    ja .g9
    mov dx, [sp_ua]
    sub dx, [ffv_o + B_A]
    jb .g9
    add dx, byte 4
    cmp dx, [ffv_o + B_W]
    ja .g9
    mov [sp_t], ax
    mov dl, SPO_GROW
    jmp ffv_sprun
.g9:
    ret

; ffv_spplan - rows that LEAN go behind the sync, with the beam on its way to them: where they stand is reckoned
; before it. Clobbers everything but DS
ffv_spplan:
    mov ax, [sp_y]
    cmp ax, [sp_row]
    jae .a
    mov ax, [sp_row]
.a:
    cmp ax, [sp_t]
    jae .r
    mov [sp_p0], ax
    call ffv_sprows
    mov ax, [sp_t]
    mov [sp_p1], ax
.r:
    ret

; ffv_sprows - [sp_px] = the first pixel of each row from AX to the column's top, all of which lean: from where the last one stands
; straight to under the ball, 256ths of a pixel a row. Keeps AX; clobbers everything else but DS
ffv_sprows:
    push ax
    mov di, [sp_t]
    mov cx, di
    sub cx, ax                  ; CX = the rows
    mov bx, di
    sub bx, [sp_y]
    sub bx, byte SP_FOOT
    jg .run
    mov bx, 1
.run:                           ; BX = those to under the ball
    mov ax, [sp_x]
    sub ax, [sp_ax]
    cmp ax, 127
    jle .r1
    mov ax, 127
.r1:
    cmp ax, -127
    jge .r2
    mov ax, -127
.r2:
    mov ah, al
    xor al, al
    cwd
    idiv bx
    mov dx, ax                  ; DX = the step, BP = how far it is
    mov bp, 80h
    mov si, [sp_ax]
    sub si, SP_WIDE / 2
    add di, sp_px - SP_LEAN0
.x:
    dec di
    add bp, dx
    mov ax, bp
    mov al, ah
    cbw
    add ax, si
    mov [di], al
    dec bx                      ; (over that they stand there)
    jnz .n
    xor dx, dx
.n:
    loop .x
    pop ax
    ret

; ffv_spgrow - up to line AX, that included, on the glass: the upright rows, for the beam comes from there, and those that lean.
; Clobbers everything but DS
ffv_spgrow:
    mov dx, [sp_t]
    cmp ax, dx
    jae .r
    mov bx, [sp_row]
    cmp dx, bx
    jbe .up
    push ax                     ; WHERE THEY STAND, but for what ffv_spplan has said
    cmp ax, bx
    jae .l1
    mov ax, bx
.l1:
    cmp [sp_p1], dx
    jne .l2
    cmp ax, [sp_p0]
    jae .l3
.l2:
    call ffv_sprows
.l3:
    mov word [sp_p1], 0
    mov bx, ax
    mov cl, [bx + sp_px - SP_LEAN0]
    xor ch, ch
    add cx, byte SP_WIDE / 2
    mov [sp_ax], cx
    pop cx
    mov dx, [sp_t]
    mov [sp_t], cx
    push ax
    push dx
    cmp cx, ax
    jae .lean
    xchg ax, cx                 ; (AX = the first of all, CX = the first that leans)
    sub cx, ax
    mov dl, SPO_GROW
    call ffv_sprun
.lean:
    pop cx
    pop ax
    sub cx, ax
    jmp short ffv_splean
.up:
    mov [sp_t], ax
    mov cx, dx
    sub cx, ax
    mov dl, SPO_GROW
    jmp ffv_sprun
.r:
    ret

; ffv_splean - CX rows from AX on that lean, on the glass: a row's plate kept and its water put down before the next's.
; Clobbers everything but DS
ffv_splean:
    push cx
    push ax
    call ffv_lmode
    pop ax
    push ax
    call ffv_spline
    mov ax, SP_TROWS
    sub ax, [sp_lof]
    mov [sp_tl], al
    pop ax
    push ax
    call ffv_mul80
    mov [sp_ra], ax             ; (the row's first address)
    pop bx
    pop cx
    mov byte [sp_gn], 1
    mov es, [ffv_vseg]
.row:                           ; BX = the row, CX = how many yet, BP = its place for its plate
    dec byte [sp_gn]
    jnz .g1
    push bx
    push cx
    mov ax, bx
    call ffv_spring
    mov bp, di
    mov [sp_gn], cl
    pop cx
    pop bx
.g1:
    mov al, [bx + sp_px - SP_LEAN0]
    xor ah, ah
    mov si, ax
    shr si, 1
    shr si, 1
    add si, [sp_ra]
    push si
    mov di, bp
%rep SP_CELLS
    es movsb
%endrep
    pop di
    and ax, 3
    jz .four
    mov si, ax
    mov dx, 3C5h                ; its left edge, three of water, its right edge
    mov al, [si + sp_ml]
    out dx, al
    mov ah, [si + sp_mr]
    add si, [sp_line]
    dec si
    es movsb
    mov al, 0Fh
    out dx, al
    push si
    mov si, [sp_line]
    add si, byte 4
    es movsb
    es movsb
    inc si
    es movsb
    pop si
    mov al, ah
    out dx, al
    add si, byte 7
    es movsb
    mov al, 0Fh
    out dx, al
.next:
    inc bx
    add bp, byte FFV_STRIDE
    add word [sp_ra], byte FFV_STRIDE
    add word [sp_line], byte FFV_STRIDE
    dec byte [sp_tl]
    jnz .in
    mov byte [sp_tl], SP_TROWS
    sub word [sp_line], SP_TROWS * FFV_STRIDE
.in:
    dec cx
    jz .end
    jmp .row
.end:
    jmp ffv_spmode0
.four:
    mov si, [sp_line]
    add si, byte SP_T0
    es movsb
    es movsb
    es movsb
    es movsb
    jmp short .next

; ffv_spleanb - CX rows from AX on that lean: the plate again. Clobbers everything but DS
ffv_spleanb:
    push cx
    push ax
    call ffv_lmode
    pop ax
    push ax
    call ffv_mul80
    mov bp, ax                  ; BP = the row's first address
    pop bx
    pop cx
    mov dx, 1                   ; DX = the rows that have theirs under SI yet
    mov es, [ffv_vseg]
.l:
    dec dx
    jnz .in
    push bx
    push cx
    mov ax, bx
    call ffv_spring
    mov si, di
    mov dx, cx
    pop cx
    pop bx
.in:
    mov al, [bx + sp_px - SP_LEAN0]
    xor ah, ah
    shr ax, 1
    shr ax, 1
    add ax, bp
    mov di, ax
%rep SP_CELLS
    es movsb
%endrep
    add si, byte FFV_STRIDE - SP_CELLS
    add bp, byte FFV_STRIDE
    inc bx
    loop .l
ffv_spmode0:
    mov dx, 3CEh
    mov ax, 4005h
    out dx, ax
    ret

; -----------------------------------------------------------------------------
; ffv_spafter - behind the ball's copies (FFV_BALLW): the poses of the flippers first, for the new rows go behind them; then those, from
; the column to the ball, for the beam is on its way; then what there is to put right behind the flippers. Clobbers
; everything but DS
; -----------------------------------------------------------------------------
ffv_spafter:
    cmp byte [sp_redo], 0
    je .grow
    call ffv_spnotes
    call .grow
    jmp ffv_spfins
.grow:
    cmp byte [sp_on], 0
    je .r
    cmp byte [ffv_old], 0
    je .r
    mov ax, [ffv_o + B_Y]
    mov cx, [sp_b]              ; (an image in which ffv_sp had no turn: its foot goes here, for no row may have the place
    sub cx, ax                  ; of one that stands)
    cmp cx, [sp_ring]
    jbe .room
    mov [sp_y], ax
    call ffv_spdry
    mov ax, [ffv_o + B_Y]
.room:
    add ax, [ffv_o + B_H]
    xor cx, cx                  ; A BLURRED BALL DOES NOT FILL ITS BOX, and it stands under the ball: the lines CX
    mov bx, [ffv_nfr]           ; that have nothing of that are the glass's as much as what is under them...
    sub bx, FFB_BLUR0
    jb .full
    mov si, [sp_block]
    mov es, [fd_blob + 2]
    mov cl, [es:bx + si + SPB_LOW]
.full:
    sub ax, cx
    cmp [sp_t], ax              ; (it is in the box as it is, most of the way)
    jbe .r
    push ax
    push cx
    call .low
    jz .g1
    xchg si, di                 ; (what it trails there goes)
    call ffv_lcopy
.g1:
    pop cx
    pop ax
    push ax
    push cx
    mov byte [ffv_old], 0       ; (nothing of these rows is the box's)
    call ffv_spgrow
    mov byte [ffv_old], 1
    pop cx
    pop ax
    call .low                   ; ...and what the box keeps has them from there
    jz .r
    call ffv_lcopy
    jmp ffv_spmode0
.r:
    ret
.low:                           ; the box's CX lines from AX on, for ffv_lcopy: SI = on the glass, DI = in what it keeps. ZF = 1: none
    jcxz .none
    push ax
    push cx
    call ffv_lmode
    pop bp
    pop ax
    call ffv_mul80
    add ax, [ffv_o + B_A]
    mov si, ax
    add ax, [ffv_sold]
    sub ax, [ffv_og]
    mov di, ax
    mov bx, [ffv_o + B_W]
    or bx, bx
    ret
.none:
    cmp ax, ax
    ret

; -----------------------------------------------------------------------------
; ffv_spdry - ITS FOOT: what the view has left behind goes, and, when the ball is let go, what the
; time has it. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_spdry:
    mov ax, [ffv_line]
    add ax, 200 + 8
    xor dx, dx                  ; DX = the rows that have to go for want of a place for the next ones': let go it grows no more
    cmp byte [sp_on], 0
    jne .carried
    add ax, SP_BELOW - 8
    push ax
    mov cx, [ffv_now]
    sub cx, [sp_t0]
    cmp cx, 100
    jb .c
    mov cx, 100
.c:
    mov al, SP_RISE
    mul cl
    mov cx, [sp_pit]
    sub cx, ax
    pop ax
    cmp cx, ax                  ; (signed: it may be past the table's top)
    jge .have
    mov ax, cx
    jmp short .have
.carried:
    mov dx, [sp_b]
    sub dx, [sp_y]
    add dx, byte 32
    sub dx, [sp_ring]
    jge .have
    xor dx, dx
.have:                          ; AX = the line it may stand to
    cmp ax, [sp_t]
    jge .t
    mov ax, [sp_t]
.t:
    mov cx, [sp_b]
    sub cx, ax
    jge .due
    xor cx, cx
.due:                           ; CX = the rows that go
    cmp cx, dx
    jge .room
    mov cx, dx
.room:
    or cx, cx
    jz .end
    or dx, dx
    jnz .now
    mov ax, SP_TIME             ; IT CAN WAIT: the ball, the flippers and the colours cannot. Carried, till there are some...
    mov bx, SP_FEW
    cmp byte [sp_on], 0
    jne .wait
    mov ax, SP_TIME1            ; ...let go, it is in play and an image has less, but not for ever
    mov bx, 1
    inc byte [sp_dwait]
    cmp byte [sp_dwait], SP_LATE
    jae .now
.wait:
    cmp cx, bx
    jb .r
    cmp [sp_left], ax
    jb .r
.now:
    mov byte [sp_dwait], 0
    mov ax, [sp_b]
    mov si, [sp_row]
    cmp ax, si
    ja .lean
    mov bx, SP_MOST
    call .most
    call ffv_spdear             ; (a few by a flipper, fewer by the ball)
    call .most
    mov ax, [sp_b]
    sub ax, cx
    mov [sp_b], ax
    mov dl, SPO_BACK
    call ffv_sprun
.end:
    mov ax, [sp_b]
    cmp ax, [sp_t]
    ja .r
    cmp byte [sp_on], 0
    jne .r
    mov byte [sp_up], 0
    mov byte [sp_redo], 0
.r:
    ret
.lean:
    sub ax, si                  ; (as many as lean)
    cmp cx, ax
    jbe .l1
    mov cx, ax
.l1:
    mov bx, SP_MOSTL
    call .most
    mov ax, [sp_b]
    sub ax, cx
    cmp byte [ffv_old], 0       ; (none of them is in what a ball's box keeps: they wait for it to be past)
    je .l2
    mov dx, [ffv_o + B_Y]
    cmp dx, [sp_b]
    jae .l2
    add dx, [ffv_o + B_H]
    cmp dx, ax
    ja .r
.l2:
    mov [sp_b], ax
    call ffv_spleanb
    jmp short .end
.most:                          ; CX = BX of them at the most, but DX at the least
    cmp bx, dx
    jge .m1
    mov bx, dx
.m1:
    cmp cx, bx
    jbe .m2
    mov cx, bx
.m2:
    ret

; ffv_spdear - BX = how many of the foot's last CX rows, all upright, may go in one image. Keeps CX, DX
ffv_spdear:
    mov ax, [sp_b]
    sub ax, cx                  ; AX = the first of them
    cmp byte [ffv_old], 0
    je .fins
    mov bx, [ffv_o + B_Y]
    cmp bx, [sp_b]
    jae .fins
    add bx, [ffv_o + B_H]
    cmp ax, bx
    jae .fins
    mov bx, SP_LEAST
    ret
.fins:
    mov si, sp_zone
    mov bx, SP_MOST
.z:
    cmp ax, [si + 2]
    jae .n
    mov di, [si]
    cmp di, [sp_b]
    jae .n
    mov bl, SP_FEW
    cmp byte [sp_on], 0
    jne .n
    mov bl, SP_FEW1
.n:
    add si, byte 4
    cmp si, sp_zone + 8
    jb .z
    ret

; ffv_spdown - all of it off the glass. Clobbers everything but DS
ffv_spdown:
    cmp byte [sp_up], 0
    je .r
    mov ax, [sp_t]
    mov cx, [sp_b]
    mov [sp_b], ax
    mov bx, [sp_row]
    cmp cx, bx
    jbe .up
    push ax
    push bx
    cmp ax, bx
    jae .all
    mov ax, bx
.all:
    sub cx, ax
    call ffv_spleanb
    pop cx
    pop ax
.up:
    sub cx, ax
    jbe .r
    mov dl, SPO_BACK
    jmp short ffv_sprun
.r:
    ret

; -----------------------------------------------------------------------------
; ffv_sprun - CX UPRIGHT ROWS FROM AX ON, DL = SPO_*, wherever they are: on the glass, in what the ball's box keeps, or some of their
; addresses there and some here; by a flipper or by none. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_sprun:
    mov [sp_op], dl
    mov [sp_r], ax
    mov [sp_n], cx
    call ffv_lmode
.chunk:
    mov ax, [sp_r]
    mov cx, [sp_n]
    cmp cx, SP_CHUNK
    jbe .c1
    mov cx, SP_CHUNK
.c1:
    xor dx, dx                  ; DX = the addresses that are the box's, a nibble each
    cmp byte [ffv_old], 0
    je .clear
    mov bx, [ffv_o + B_Y]
    sub bx, ax
    ja .to                      ; (those over it first)
    add bx, [ffv_o + B_H]
    jle .clear
    call .least
    push cx
    mov si, [sp_ua]
    sub si, [ffv_o + B_A]
    mov bx, 4
    mov cl, bl
.a:
    shr dx, cl
    cmp si, [ffv_o + B_W]       ; (unsigned: before it, or behind it)
    jae .a1
    or dh, 0F0h
.a1:
    inc si
    dec bx
    jnz .a
    pop cx
    jmp short .clear
.to:
    call .least
.clear:
    mov si, sp_zone             ; A FLIPPER'S LINES, and those to them: [sp_fk] = which of the two, 2 = none
    mov byte [sp_fk], 0
.z:
    mov bx, [si]
    sub bx, ax
    ja .z1
    mov bx, [si + 2]
    sub bx, ax
    ja .z2
    jmp short .zn
.z1:
    call .least
.zn:
    add si, byte 4
    inc byte [sp_fk]
    cmp si, sp_zone + 8
    jb .z
    jmp short .ring
.z2:
    call .least
.ring:
    push dx                     ; ...and as many as have their places under each other
    push cx
    call ffv_spring
    mov [sp_g], di
    pop bx
    call .least
    mov [sp_k], cx
    mov ax, [sp_r]
    call ffv_mul80
    add ax, [sp_ua]
    mov [sp_ra], ax
    cmp byte [sp_fk], 2
    je .free
    call ffv_spmasks
    jmp short .go
.free:
    cmp byte [sp_op], SPO_REDO
    jne .go
    pop dx
    jmp short .done
.go:
    pop dx
    push dx
    not dx                      ; the addresses on the glass, and then those in what the box keeps
    or dx, dx
    jz .g1
    xor bp, bp
    call .some
.g1:
    pop dx
    or dx, dx
    jz .g2
    mov word [ffv_ofr], 0FFFFh  ; (the ball is made again, whether or not it moves)
    mov bp, [ffv_sold]
    sub bp, [ffv_og]
    call .some
.g2:
    call ffv_spright
.done:
    mov ax, [sp_k]
    add [sp_r], ax
    sub [sp_n], ax
    jz .end
    jmp .chunk
.end:
    jmp ffv_spmode0
.least:                         ; CX = the lesser of it and BX
    cmp cx, bx
    jbe .r
    mov cx, bx
.r:
    ret

; THE ROWS AT HAND, their addresses DX that are BP beyond the glass
.some:
    mov [sp_c], dx
    add bp, [sp_ra]
    cmp byte [sp_fk], 2
    jne .mixed
    cmp dx, byte -1
    jne .mixed
    mov si, bp                  ; MOST ARE BY NOBODY AND WHOLE: four addresses wide, in one copy
    mov di, [sp_g]
    cmp byte [sp_op], SPO_BACK
    jne .keep
    xchg si, di
.keep:
    push bp
    mov bp, [sp_k]
    mov bx, 4
    call ffv_lcopy
    pop di
    cmp byte [sp_op], SPO_BACK
    je .r
    push di
    mov ax, [sp_r]              ; ...and the water, as many at a time as the tile has from their line on
    call ffv_spline
    pop di
    mov bp, [sp_k]
    mov cx, SP_TROWS
    sub cx, [sp_lof]
    mov si, [sp_line]
.piece:
    cmp cx, bp
    jbe .p1
    mov cx, bp
.p1:
    push cx
    push bp
    push di
    add si, byte SP_T0
    mov bp, cx
    mov bx, 4
    call ffv_lcopy
    pop di
    pop bp
    pop cx
    sub bp, cx
    jz .r
    mov ax, cx
    call ffv_mul80
    add di, ax
    mov si, [sp_tile]
    mov cx, SP_TROWS
    jmp short .piece
.mixed:                         ; BY A FLIPPER, OR SOME OF THEM: pixels
    mov al, [sp_op]
    cmp al, SPO_BACK
    je .back
    call ffv_spwhich
    mov si, bp
    mov di, [sp_g]
    call ffv_spthru
    mov ax, [sp_r]
    call ffv_spline
    mov al, SPO_REDO + 1
    call ffv_spwhich
    mov ax, SP_TROWS
    sub ax, [sp_lof]
    mov [sp_tl], al
    mov si, [sp_line]
    add si, byte SP_T0
    mov di, bp
    jmp short ffv_spthru.on
.back:
    call ffv_spwhich
    mov si, [sp_g]
    mov di, bp
    ; falls into ffv_spthru

; ffv_spthru - [sp_k] rows of four addresses, 80 to a line, from SI to DI through [sp_mw]: a row with nothing in it is stepped over
; and a whole one is four bytes moved. .on: SI is the tile's, that has [sp_tl] lines from there. Write mode 1. Keeps BP;
; clobbers everything else but DS
ffv_spthru:
    mov byte [sp_tl], 0         ; (256 of them)
.on:
    push bp
    mov cx, [sp_k]
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov bp, sp_mw
.r:
    mov bx, [ds:bp]
    inc bp
    inc bp
    or bx, bx
    jz .none
    cmp bx, byte -1
    jne .some
    es movsb
    es movsb
    es movsb
    es movsb
    jmp short .next
.none:
    add si, byte 4
    add di, byte 4
    jmp short .next
.some:
%rep 4
    mov al, bl
    and al, 0Fh
    out dx, al
    es movsb
    shr bx, 1
    shr bx, 1
    shr bx, 1
    shr bx, 1
%endrep
    mov al, 0Fh
    out dx, al
.next:
    add si, byte FFV_STRIDE - 4
    add di, byte FFV_STRIDE - 4
    dec byte [sp_tl]
    jnz .in
    mov byte [sp_tl], SP_TROWS
    sub si, SP_TROWS * FFV_STRIDE
.in:
    loop .r
    pop bp
    ret

; ffv_spwhich - [sp_mw] = the pixels, of the addresses [sp_c], that go: AL = SPO_GROW the plate that is kept of new rows, all of it;
; SPO_BACK what is put back: what is free, but not what has been bared, which is plate as it is; SPO_REDO the plate that
; is kept of rows that stand: what has been bared; SPO_REDO + 1: the water, whatever is free. Keeps BP; clobbers everything
; else but DS
ffv_spwhich:
    push ds
    pop es
    mov cx, [sp_k]
    mov di, sp_mw
    xor si, si
    mov bl, al
.r:
    mov ax, [sp_c]
    cmp bl, SPO_GROW
    je .put
    cmp byte [sp_fk], 2
    je .put
    and ax, [si + sp_fw]
    mov dx, [si + sp_sw]
    cmp bl, SPO_REDO
    ja .put
    jb .seen
    not dx
.seen:
    and ax, dx
.put:
    stosw
    inc si
    inc si
    loop .r
    ret

; -----------------------------------------------------------------------------
; ffv_spmasks - the rows at hand and flipper [sp_fk]: [sp_fw] = a word a row, the pixels its pose on the glass leaves free;
; [sp_sw] = those that every pose the row has seen since its water was right left free. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_spmasks:
    push ds
    pop es
    mov cx, [sp_k]
    mov di, sp_sw
    mov ax, 0FFFFh
    rep stosw
    mov si, [sp_r]              ; AH = all they have seen
    add si, sp_seen - SP_Z0
    mov cx, [sp_k]
    xor ax, ax
.a:
    lodsb
    or ah, al
    loop .a
    mov al, 0
.p:                             ; AL = a pose, by its bit
    shr ah, 1
    jnc .n
    push ax
    mov di, sp_fw
    call .pose
    pop ax
    push ax
    mov cl, al
    mov ah, 1
    shl ah, cl
    mov si, [sp_r]
    add si, sp_seen - SP_Z0
    xor bx, bx
    mov cx, [sp_k]
.s:
    lodsb
    test al, ah
    jz .s1
    mov dx, [bx + sp_fw]
    and [bx + sp_sw], dx
.s1:
    inc bx
    inc bx
    loop .s
    pop ax
.n:
    inc ax
    cmp al, SPF_NPOSE
    jb .p
    mov bl, [sp_fk]
    xor bh, bh
    mov al, [bx + sp_pose]
    mov di, sp_fw
.pose:                          ; DI's words = the rows in pose AL (SPF_NPOSE or over: it is not there)
    mov cx, [sp_k]
    cmp al, SPF_NPOSE
    jb .there
    push ds
    pop es
    mov ax, 0FFFFh
    rep stosw
    ret
.there:
    mov ah, SPF_PSIZE
    mul ah
    add ax, SPF_POSE
    mov bl, [sp_fk]
    xor bh, bh
    shl bx, 1
    add ax, [bx + sp_frec]
    mov bx, ax
    mov es, [fd_blob + 2]
    mov dx, [sp_r]              ; DX = the row in the pose, BP = the pose's rows
    sub dx, [es:bx + SPF_Y]
    mov bp, [es:bx + SPF_H]
    mov si, [es:bx + SPF_AT]
    add si, [sp_block]
    add si, dx
    add si, dx
.l:
    mov ax, 0FFFFh
    cmp dx, bp                  ; (unsigned: over it, or under it)
    jae .put
    mov ax, [es:si]
.put:
    mov [di], ax
    inc di
    inc di
    inc si
    inc si
    inc dx
    loop .l
    ret

; ffv_spright - the rows at hand have their water, or are gone: nothing is noted of them. Clobbers AX, CX, DI, ES
ffv_spright:
    cmp byte [sp_fk], 2
    je .r
    push ds
    pop es
    mov di, [sp_r]
    add di, sp_seen - SP_Z0
    mov cx, [sp_k]
    xor al, al
    rep stosb
.r:
    ret

; -----------------------------------------------------------------------------
; THE FLIPPERS. ffv_sppone - flipper BX is written on the glass in pose DL (ffv_pone): noted, while any
; of the column stands. Clobbers nothing
; -----------------------------------------------------------------------------
ffv_sppone:
    cmp byte [sp_up], 0
    je .r
%ifndef FFV_STEADY
    cmp byte [sp_on], 0
    je .moved
    mov byte [sp_still], SP_STILL
.moved:
%endif
    push bx
    sub bl, [sp_f0]
    jz .his
    dec bx
    dec bx
    jnz .no
    inc bx
.his:
    mov [bx + sp_pose], dl
    mov byte [sp_redo], 1
.no:
    pop bx
.r:
    ret

; ffv_spbegin - of the two flippers this side's column passes behind: their records, their lines, the poses that are on the
; glass. Clobbers everything but DS
ffv_spbegin:
    mov bx, SP_FIN0             ; (the left way's two, or the next of each)
    cmp word [sp_ua], byte 40
    jb .f0
    inc bx
.f0:
    mov [sp_f0], bl
    mov es, [fd_blob + 2]
    xor di, di
.f:
    mov al, [bx + ffv_shown]
    cmp al, 0FFh
    jne .p
    mov al, [bx + ffv_pose]
.p:
    mov [di + sp_pose], al
    mov [di + sp_was], al
    mov byte [di + sp_pend], 0
    mov al, SPF_SIZE
    push bx
    sub bl, SP_FIN0
    mul bl
    add ax, SPB_FIN
    add ax, [sp_block]
    shl di, 1
    mov [di + sp_frec], ax
    mov si, ax
    mov bx, di
    shl bx, 1
    mov ax, [es:si + SPF_LO]
    mov [bx + sp_zone], ax
    mov ax, [es:si + SPF_HI]
    mov [bx + sp_zone + 2], ax
    shr di, 1
    pop bx
    inc bx
    inc bx
    inc di
    cmp di, byte 2
    jb .f
    mov byte [sp_redo], 0
    mov di, sp_seen
    mov cx, SP_NZ / 2
    push ds
    pop es
    xor ax, ax
    rep stosw
    ret

; ffv_spnotes - those that are in another pose than the column knows: every row of theirs that stands has seen the last one
; too. Clobbers everything but DS
ffv_spnotes:
    xor bx, bx
.f:
    mov cl, [bx + sp_was]
    mov al, [bx + sp_pose]
    cmp al, cl
    je .n
    mov [bx + sp_was], al
    mov byte [bx + sp_moved], 1
    mov byte [bx + sp_pend], 1
    mov ah, 1 << SPF_NPOSE      ; (one that was not there: its bit says that there is water to put down)
    cmp cl, SPF_NPOSE
    jae .bit
    mov ah, 1
    shl ah, cl
.bit:
    push ax
    call ffv_spclip
    pop dx
    jbe .n
    mov si, ax
.l:
    or [si + sp_seen - SP_Z0], dh
    inc si
    loop .l
.n:
    inc bx
    cmp bl, 2
    jb .f
    ret

; ffv_spclip - AX = the first line of flipper BX's that the column has, CX = how many. The flags: "above" when there are some. Clobbers
; SI, DX
ffv_spclip:
    mov si, bx
    shl si, 1
    shl si, 1
    mov ax, [si + sp_zone]
    mov dx, [si + sp_zone + 2]
    cmp ax, [sp_t]
    jae .t
    mov ax, [sp_t]
.t:
    cmp dx, [sp_b]
    jbe .b
    mov dx, [sp_b]
.b:
    mov cx, dx
    sub cx, ax
    ja .r
    xor cx, cx
.r:
    ret

; ffv_spfins - some rows behind the flippers that have moved are put right. Clobbers everything but DS
ffv_spfins:
    mov ax, SP_BACK             ; (what goes is the next image's time: by what this one had when the column was asked)
    cmp word [sp_left], SP_TIME2
    jae .many
    inc byte [sp_waits]
    cmp byte [sp_waits], SP_WAITS
    jae .few
    xor ax, ax
    jmp short .rows
.few:
    mov ax, SP_BACK / 2
.many:
    mov byte [sp_waits], 0
.rows:
    mov [sp_back], ax
    mov byte [sp_redo], 0
    xor bx, bx
.f:
    cmp byte [bx + sp_pend], 0
    je .n
    push bx
    xor al, al                  ; (one that moves is in another pose the next image: what is put right now is put right twice)
    xchg al, [bx + sp_moved]
    or al, al
    jnz .had
    cmp word [sp_back], 0
    je .had
    call .some
.had:
    pop bx
    mov al, [bx + sp_pend]
    or [sp_redo], al
.n:
    inc bx
    cmp bl, 2
    jb .f
    ret
.some:                          ; the first of flipper BX's that are to be, [sp_back] at the most
    call ffv_spclip
    jbe .none
    mov si, ax
.l:
    cmp byte [si + sp_seen - SP_Z0], 0
    jne .has
    inc si
    loop .l
.none:
    mov byte [bx + sp_pend], 0
    ret
.has:
    mov ax, si
    xor dx, dx
.k:
    cmp byte [si + sp_seen - SP_Z0], 0
    je .go
    inc si
    inc dx
    cmp dx, [sp_back]
    je .go
    loop .k
.go:
    sub [sp_back], dx
    mov cx, dx
    mov dl, SPO_REDO
    jmp ffv_sprun

; -----------------------------------------------------------------------------
; ffv_spline - [sp_lof], [sp_line] = the tile's line that row AX has. Clobbers AX, BX, DX
ffv_spline:
    xor dx, dx
    mov bx, SP_TROWS
    div bx
    mov [sp_lof], dx
    mov ax, dx
    call ffv_mul80
    add ax, [sp_tile]
    mov [sp_line], ax
    ret

; ffv_spring - DI = the place that row AX has for its plate, CX = the rows that have theirs under it, that
; included. Clobbers AX, BX
ffv_spring:
    sub ax, SP_LINE0
    mov bx, [sp_ring]
.m:
    sub ax, bx
    jnc .m
    add ax, bx
    mov bx, sp_ring + 2
.p:
    mov cx, [bx]
    sub cx, ax
    ja .r
    sub ax, [bx]
    add bx, byte 4
    jmp short .p
.r:
    mov di, [bx + 2]
    call ffv_mul80
    add di, ax
    ret

; -----------------------------------------------------------------------------
; ffv_sptile - THE TILE, a third of a plane at a time: [sp_tn] lines of all its planes are there. Clobbers
; everything but DS. -> AL = 0
; (It lies where a cover would be: the column is a table's with none, as its rows' bytes below. The test build has its
; cast in that room)
; -----------------------------------------------------------------------------
%ifndef FF_TEST
    FFV_STATE
%endif
ffv_sptile:
    cmp byte [sp_tn], 4 * SP_TROWS
    jb .piece
    ja .r
    inc byte [sp_tn]            ; (the last of them: where the places for the plate are)
    push ds
    pop es
    mov si, [sp_block]
    add si, byte SPB_RING
    mov di, sp_ring
    mov cx, 1 + 2 * SP_NRING
    push ds
    mov ds, [fd_blob + 2]
    rep movsw
    pop ds
    jmp short .r
.piece:
    mov bx, [ffv_lot]           ; (the block: behind the loose pictures' records)
    mov al, [bx + FFLO_NPIC]
    mov ah, FFLP_SIZE
    mul ah
    add ax, [bx + FFLO_PICS]
    mov bx, ax
    mov si, [ffv_fj + bx]
    mov [sp_block], si
    mov es, [fd_blob + 2]
    mov ax, [es:si + SPB_TILE]
    mov [sp_tile], ax
    mov al, [sp_tn]
    xor ah, ah
    mov bl, SP_TROWS
    div bl                      ; AL = the plane, AH = its line
    mov cl, al
    mov ch, ah
    mov al, 1
    shl al, cl
    mov dx, 3C5h
    out dx, al
    mov al, [sp_tn]
    mov ah, SP_TWIDE
    mul ah
    add si, ax
    add si, SPB_PIX
    mov al, ch
    xor ah, ah
    call ffv_mul80
    add ax, [sp_tile]
    mov di, ax
    mov ax, 3
.l:
    push es
    push ds
    mov cx, es
    mov es, [ffv_vseg]
    mov ds, cx
    mov cx, SP_TWIDE
    rep movsb
    pop ds
    pop es
    add di, FFV_STRIDE - SP_TWIDE
    inc byte [sp_tn]
    dec ax
    jnz .l
    mov al, 0Fh
    out dx, al
.r:
    xor al, al
    ret
    FFV_STAY
%if SP_TROWS % 3 || SP_CELLS != 5 || SP_UPL % 4 || SP_UPR % 4 || SP_NZ & 1
 %error "ffv_sptile goes by thirds of a plane; ffv_splean reckons five cells a row; upright it stands on whole addresses"
%endif

    align 2, db 0
; a side: where its middle is upright, the address of that row's first, the ball's line it goes there from, the row over
; which it is upright: the right one's, the left one's
sp_sides:   dw SP_UPR, SP_UPR / 4 - 2, SP_FROMR, SP_ROWR
            dw SP_UPL, SP_UPL / 4 - 2, SP_FROML, SP_ROWL
sp_ua:      dw 0                ; upright: its first address
sp_row:     dw 0                ; ...over this row
sp_ring:    times 1 + 2 * SP_NRING dw 0 ; how many places for the plate there are, and where (SPB_RING)
sp_x:       dw 0                ; where it is to stand under the ball
sp_y:       dw 0                ; the ball's line
sp_left:    dw 0                ; PIT counts to the sync
sp_ax:      dw 0                ; where the last row that leans stands
sp_t:       dw 0                ; its first line, and the one past its last
sp_b:       dw 0
sp_pit:     dw 0                ; where that was as it began
sp_t0:      dw 0                ; when the ball was let go: the module's clock
sp_p0:      dw 0                ; ffv_spplan's rows
sp_p1:      dw 0
sp_block:   dw 0
sp_tile:    dw 0
sp_line:    dw 0                ; the tile's line at hand: where...
sp_lof:     dw 0                ; ...and its number
sp_r:       dw 0                ; the row, and how many more
sp_n:       dw 0
sp_k:       dw 0                ; those of a go
sp_ra:      dw 0                ; its first address
sp_g:       dw 0                ; its place for the plate
sp_c:       dw 0                ; the addresses at hand, a nibble each
sp_frame:   dw 0                ; the picture the ball keeps...
sp_back:    dw 0                ; the rows that may go yet in this image
sp_zone:    times 4 dw 0        ; the two flippers' lines
sp_frec:    times 2 dw 0        ; ...and where their records are
sp_fw:      times SP_CHUNK dw 0 ; ffv_spmasks'
sp_sw:      times SP_CHUNK dw 0
sp_mw:      times SP_CHUNK dw 0 ; ffv_spwhich's
    FFV_STATE                   ; (the column is a table's that has a palette by state: its room, and no byte of the module)
sp_px:      times SP_NLEAN db 0 ; the rows that lean: their first pixels
    FFV_STAY
sp_seen:    times SP_NZ db 0    ; the upright ones by a flipper: the poses since their water was right, a bit each
sp_ml:      db 0, 0Eh, 0Ch, 08h ; the pixels of a row's first cell, by where in an address it begins...
sp_mr:      db 0, 1, 3, 7       ; ...and of its fifth
sp_still:   db 0                ; ...for so many images yet
sp_op:      db 0                ; SPO_*
sp_tl:      db 0                ; the tile's lines that are left
sp_gn:      db 0                ; the places that are left under the row's
sp_fk:      db 0                ; which of the two flippers is at hand
sp_f0:      db 0                ; the first one's number
sp_pose:    times 2 db 0        ; the poses on the glass
sp_was:     times 2 db 0        ; ...and those that are noted
sp_moved:   times 2 db 0        ; it has moved in this image
sp_pend:    times 2 db 0        ; ...and there are rows to be put right
sp_dwait:   db 0                ; the images its foot has waited
sp_waits:   db 0                ; the images they have waited
sp_redo:    db 0                ; one has been written, or there are such rows
sp_on:      db 0                ; the ball is carried: FFSPV_UP, FFSPV_UPL
sp_up:      db 0                ; some of it stands
sp_tn:      db 0
