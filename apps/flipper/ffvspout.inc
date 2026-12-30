; =============================================================================
; os8088 - apps/flipper/ffvspout.inc - THE WHALE'S SPOUT (FLIPPER-SPEC 126.11): a column of
; water under a ball that is carried up, all the way from the pit. The VGA's module's alone.
;
; NOTHING OF IT IS DRAWN TWICE. An image draws the rows the ball has left since the last,
; and those stand; that the water RUNS is three palette entries that take turns (the
; table's groups FFOS_JET*). Where the ball's box has all of the new rows they go, before the ball is
; composed, into what the box keeps (ffv_sold), so that the box's one copy after the sync
; has water and ball; in the bend, where they lean out of it, they come behind that copy.
;
; EVERY COPY IS THE LATCHES'. The plate under it is kept in VIDEO MEMORY, SP_CELLS addresses a
; row: in the cell the loose things are made in and the places two of them have for theirs, for while a
; column stands nobody of those is drawn (ffocv.inc ffov_wet). So it takes no memory, and the help
; pages, which keep those lines, find it as they left it.
;
; IT PASSES BEHIND THE FLIPPERS. The table's file says of each pose which pixels are the
; flipper's where a column can be (tools/ffspout.py). A flipper that has changed pose has
; written its own addresses, plate and all: what plate it bared is kept, and the water put back.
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
SP_CELLS    equ 5               ; addresses a row: 16 pixels from any one on
SP_WIDE     equ 16              ; its pixels across
SP_LINE0    equ 50              ; the line that has the first row of the places for the plate (the pit's lines
                                ; have the cell's, which is there to be had at once)
SP_N        equ 256             ; rows [sp_px], [sp_at] have (a line's low byte is its row)
SP_MOST     equ 24              ; rows that go in one image...
SP_MOST2    equ 32              ; (rows of a flipper's that go in one go)
SP_FEW      equ 12              ; ...and by a flipper, whose rows cost three; and by the ball, whose cost six
SP_LEAST    equ 3
SP_STILL    equ 10              ; images that the ball does not turn behind a flipper that moves (ffocv.inc's FFOV_CALMS: the others)
SP_BACK     equ 12              ; rows behind a flipper that has moved that are put back in one image
SP_LEAN     equ 16              ; ...and of its foot's where it leans
SP_FEW1     equ 5               ; ...and by a flipper of a foot's when the ball is let go: it is in play
SP_FOOT     equ 6               ; lines from the ball's middle to where the column stands under it: its last one
SP_BEND     equ 490             ; the line over which the ways go straight up
SP_UPL      equ 76              ; ...and where it stands then, a way to the left and one to the right
SP_UPR      equ 252
SP_BELOW    equ 24              ; lines under the view that it is kept for when the ball is let go, as the view may come back
SP_AHEAD    equ 16              ; rows over the ball whose plate is kept in an image that has the time...
SP_TOP      equ 64              ; ...none over this line
SP_RISE     equ 11              ; lines a refresh its foot comes up, let go
SP_TIME     equ 14500           ; what may wait goes in an image that has the time: PIT counts to the sync for the one
SP_TIME1    equ 9500            ; ...and of a ball in play
SP_TIME2    equ 17000           ; ...and for what is put back behind a flipper; and the images that it waits for one that has it
SP_WAITS    equ 5
SP_COST     equ 3000            ; thing or the other, and as many more for both
SP_TROWS    equ 9               ; its tile: rows, and addresses across: the left edge by where in an address a
SP_TWIDE    equ 11              ; row begins, 1 2 3 0; two of water; the right edge of 0; water; the right edge of
                                ; 1 2 3. So a row from an address's first pixel on is the four from SP_T0
SP_T0       equ 3
SP_FIN0     equ 2               ; the flippers it can meet are 2 to 6
SP_NFIN     equ 5

; the table's block (tools/ffspout.py), behind the clips; its place is the word behind the loose
; pictures' records
SP_PLACES   equ 219             ; places for the plate
SPB_TILE    equ 0               ; word: the tile's place in VRAM, 80 to a line
SPB_RING    equ 2               ; word: the rows there are for the plate; then where: SP_NRING times how
SP_NRING    equ 7               ; many and their first's place, 80 from one to the next
SPB_FIN     equ SPB_RING + 2 + 4 * SP_NRING ; a word a flipper, 2 up: its record from the block's first byte
SPB_LOW     equ SPB_FIN + 2 * SP_NFIN ; bytes, by a blurred ball's frame: the lines under it that its box has and it has not,
                                ; but for what it trails
SPB_PIX     equ SPB_LOW + FFB_NBLUR ; the tile, plane after plane
SPF_X       equ 0               ; a record: byte: its first address across, byte: addresses
SPF_W       equ 1
SPF_POSE    equ 2               ; ...then, a pose (three): word: its first line, byte: lines,
SPF_Y       equ 0               ; byte: bytes a line, word: where they are in the block. A line: a
SPF_H       equ 2               ; nibble an address, the lower first: the pixels that are NOT the
SPF_S       equ 3               ; flipper's
SPF_AT      equ 4
SPF_SIZE    equ 6
SPF_NPOSE   equ 3
SPF_CHG     equ SPF_POSE + SPF_NPOSE * SPF_SIZE ; ...then the lines in which a change writes any address of these: word:
SPF_NCHG    equ 4               ; the line they are told from; then SPF_CSIZE a change, from pose a to pose b
SPF_CSIZE   equ 4               ; SPF_NCHG x a + b: bytes: the first, how many; word: 0 (all of its addresses), or
                                ; where in the block a byte a line is: the record's addresses it writes, a bit each

; a flipper's pose at hand (ffv_sppose)
SPX_Y       equ 0               ; words: its first line, the one past its last (0, 0: nothing of it), where
SPX_E       equ 2               ; its lines are
SPX_AT      equ 4
SPX_X       equ 6               ; bytes: its first address, how many; bytes a line
SPX_W       equ 7
SPX_S       equ 8
SPX_SIZE    equ 10

SPO_KEEP    equ 0               ; what is done with a row: the glass to its place, ...
SPO_BACK    equ 1               ; ...and back, but where a flipper is
SPO_WET     equ 2               ; ...the water, but there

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
    push ax
    mov ax, [ffv_o + B_Y]       ; (the lines the ball is on, for a flipper that moves in this image: ffv_spnotes)
    mov [sp_oy], ax
    add ax, [ffv_o + B_H]
    mov [sp_oe], ax
    pop ax
    ; PAST THE BEND IT STANDS UPRIGHT IN ONE PLACE, on whole addresses, whatever the ball does over it: three pixels off that at the most
    ; (four as it is let go). A row is four copies there and nothing else, and the flippers it passes behind are known for
    ; that place (tools/ffspout.py). Under it, it is where the ball is
    cmp si, SP_BEND
    jae .leans
    mov cx, SP_UPL
    cmp al, FFSPV_UPL
    je .leans
    mov cx, SP_UPR
.leans:
    mov [sp_x], cx
    cmp al, [sp_on]
    je .on
    mov [sp_on], al
    or al, al
    jz .let
    cmp byte [sp_up], 0         ; IT BEGINS (one that stands yet goes first)
    je .new
    call ffv_spdown
.new:
    call ffv_sptile             ; (a hold as short as none: what is still to come of the tile)
    cmp byte [sp_tn], 4 * SP_TROWS + 1
    jb .new
    call ffv_spposes
    call ffv_spzones
    mov byte [sp_up], 1
    mov word [sp_ax], SP_MOUTHX
    mov ax, SP_MOUTHY
    mov [sp_t], ax
    mov [sp_b], ax
    mov [sp_pit], ax
    mov [sp_h], ax
    mov [sp_h1], ax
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
    call ffv_spahead
    call ffv_spplan
.r:
    mov al, [sp_up]
    ret
.grow:
    ; WHAT THE BALL'S BOX, AS IT IS ON THE GLASS, HAS ALL OF grows into what that keeps, so that the box's one copy
    ; has it with the ball. Else - it leans, in the bend - it comes behind the sync, under the box
    cmp byte [ffv_old], 0
    je .i9
    mov ax, [sp_y]              ; (to the ball's middle, but not over the box)
    cmp ax, [ffv_o + B_Y]
    jae .g1
    mov ax, [ffv_o + B_Y]
.g1:
    mov bx, [sp_t]
    cmp ax, bx
    jae .i9
    mov dx, [ffv_o + B_Y]
    add dx, [ffv_o + B_H]
    cmp bx, dx
    ja .i9
    mov dx, [sp_x]
    call .in
    jne .i9
    mov dx, [sp_ax]
    call .in
    jne .i9
    call ffv_spup
    jnc .i9
    mov dx, [sp_x]              ; (one that leans yet comes behind the sync)
    cmp dx, [sp_ax]
    jne .i9
    jmp ffv_spgrow
.in:                            ; ZF = 1: a row about DX has all its cells in the box. Clobbers DX
    sub dx, SP_WIDE / 2
    mov bx, dx
    add bx, byte SP_WIDE + 3
    shr bx, 1
    shr bx, 1                   ; (BX = the address past its last)
    shr dx, 1
    shr dx, 1
    cmp dx, [ffv_o + B_A]
    jl .i9
    mov dx, bx
    sub dx, [ffv_o + B_A]
    cmp [ffv_o + B_W], dx
    jl .i9
    cmp dl, dl
.i9:
    ret

; ffv_spup - STRAIGHT UP, as it is for most of the way: ffv_spgrow to line AX for rows that stand under each other, in the
; ball's box all of them, by no flipper, and in one piece in the tables - which is to be known by a
; dozen compares. CF = 1: they are not (AX is kept). Clobbers everything else but DS
ffv_spup:
    mov dx, [sp_x]
    cmp dx, [sp_ax]
    jne .no1
    test dl, 3                  ; (SP_WIDE / 2 is two addresses)
    jnz .no1
    mov cx, [sp_t]
    sub cx, ax                  ; CX = the rows
    mov bl, al
    xor bh, bh
    add bx, cx
    cmp bx, SP_N
    ja .no1
    call ffv_spfree
    jc .no1
    mov [sp_k], cx
    mov [sp_r], ax
    mov [sp_t], ax
    sub dx, SP_WIDE / 2
    mov bl, al                  ; where each stands
    xor bh, bh
    shl bx, 1
    lea di, [bx + sp_px]
    push ds
    pop es
    push cx
    push ax
    mov ax, dx
    rep stosw
    pop ax
    pop cx
    push cx
    push bx
    call ffv_mul80
    pop bx
    mov bp, dx                  ; BP = the first's place on the glass
    shr bp, 1
    shr bp, 1
    mov si, bp                  ; (SI = its address across)
    add bp, ax
    lea di, [bx + sp_at]
    mov ax, bp
    mov bx, FFV_STRIDE
.a:
    stosw
    add ax, bx
    loop .a
    pop cx
    mov word [sp_s], 0
    add bp, [ffv_sold]          ; ...and in what the box keeps
    sub bp, [ffv_og]
    mov word [ffv_ofr], 0FFFFh  ; (the ball is made again, whether or not it moves)
    push si
    push cx
    call ffv_lmode
    mov ax, [sp_r]
    call ffv_spline
    pop cx
    pop si
    mov ax, [sp_r]              ; is their plate kept?
    cmp si, [sp_hl]
    jne .keep
    cmp ax, [sp_h]
    jb .keep
    add ax, cx
    cmp ax, [sp_h1]
    jbe .kept
.keep:
    push bp
    mov si, bp
    mov ax, [sp_r]
    mov bp, [sp_k]
    call ffv_spput
    pop bp
.kept:
    mov di, bp
    mov bp, [sp_k]
    mov es, [ffv_vseg]
    call ffv_spstrip.di
    call ffv_spmode0
    clc
    ret
.no1:
    stc
    ret

; ffv_spput - BP rows from AX on, four addresses each, under each other from SI on, into their places. Write mode 1; clobbers
; everything but DS
ffv_spput:
    push ax
    call ffv_spring             ; DI = in its place, CX = as many as go there
    pop ax
    cmp cx, bp
    jbe .n
    mov cx, bp
.n:
    push ax
    push bp
    push cx
    push si
    mov bx, SP_CELLS - 1
    mov bp, cx
    call ffv_lcopy
    pop si
    pop cx
    pop bp
    pop ax
    sub bp, cx
    jz .r
    add ax, cx
    mov dx, cx                  ; (80 x)
    shl dx, 1
    shl dx, 1
    add dx, cx
    mov cl, 4
    shl dx, cl
    add si, dx
    jmp short ffv_spput
.r:
    ret

; ffv_spfree - CF = 0: rows AX on, CX of them, are by no flipper that is there. Clobbers BX, SI
ffv_spfree:
    push dx
    mov dx, ax
    add dx, cx
    mov si, sp_zone
.z:
    mov bx, [si]
    or bx, bx
    js .free
    cmp bx, dx
    jae .n
    cmp ax, [si + 2]
    jae .n
    mov bx, [si + 4]
    cmp byte [sp_pose + bx], SPF_NPOSE
    jb .r                       ; (CF = 1)
.n:
    add si, byte 6
    jmp short .z
.free:
    clc
.r:
    pop dx
    ret

; ffv_spplaces - [sp_ring] rows have a place for their plate: [sp_place] where, [sp_under] how many go on under it.
; Clobbers everything but DS
ffv_spplaces:
    push ds
    pop es
    mov bx, [sp_block]
    push ds
    mov ds, [fd_blob + 2]
    add bx, byte SPB_RING
    mov ax, [bx]
    mov [es:sp_ring], ax
    inc bx
    inc bx
    mov di, sp_place
    mov si, sp_under
.b:
    mov cx, [bx]
    jcxz .r
    mov ax, [bx + 2]
.l:
    stosw
    mov [es:si], cl
    inc si
    add ax, FFV_STRIDE
    loop .l
    add bx, byte 4
    cmp si, sp_under + SP_PLACES
    jb .b
.r:
    pop ds
    ret

; ffv_spafter - behind the ball's copies: the water behind the flippers that have changed; and the rows from
; the column to the ball's box. Clobbers everything but DS
ffv_spafter:
    cmp byte [sp_redo], 0
    je .grow
    call ffv_spnotes            ; (the poses first, for the new rows go behind them; then those, for the beam is on its way to
    call .grow                  ; the ball; and what there is to put back behind the flippers last)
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
    mov bx, [ffv_nfr]           ; A BLURRED BALL DOES NOT FILL ITS BOX, and it stands under the ball: the lines
    sub bx, FFB_BLUR0           ; that have nothing of that are the glass's as much as what is under them...
    jb .box
    mov si, [sp_block]
    mov es, [fd_blob + 2]
    mov cl, [es:bx + si + SPB_LOW]
    xor ch, ch
    jcxz .box
    sub ax, cx
    cmp [sp_t], ax              ; (it is in the box as it is, most of the way)
    jbe .r
    push ax
    push cx
    call .low
    xchg si, di                 ; (what it trails there goes)
    call ffv_lcopy
    pop cx
    pop ax
    push ax
    push cx
    mov byte [ffv_old], 0
    call ffv_spgrow
    mov byte [ffv_old], 1
    pop cx
    pop ax
    call .low                   ; ...and what the box keeps has them from there
    call ffv_lcopy
    jmp ffv_spmode0
.low:                           ; the box's CX lines from AX on: SI = on the glass, DI = in what it keeps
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
    ret
.box:
    jmp ffv_spgrow              ; (which does none when there are none)
.r:
    ret

; ffv_spahead - THE PLATE OF THE ROWS TO COME, over the ball, is kept in an image that has the time ([sp_h] to [sp_h1], where the
; column stands across now: [sp_hl]); a row that turns out to stand elsewhere is kept as it grows. Not where a flipper's
; pixels are, for its pose may be another by then. Clobbers everything but DS
ffv_spahead:
    cmp byte [fd_nd2], 0        ; (a page is about to go onto the display that shows: that image has no time)
    jne .on
    cmp byte [fd_nd], 0
    je .on
    mov word [sp_left], 0
.on:
    cmp word [sp_left], SP_TIME
    jb .r
    cmp byte [ffv_old], 0
    je .r
    mov dx, [sp_ax]
    cmp dx, [sp_x]              ; (it leans: where is not known)
    jne .r
    test dl, 3
    jnz .r
    sub dx, SP_WIDE / 2
    shr dx, 1
    shr dx, 1
    mov ax, [sp_h]
    cmp ax, [ffv_o + B_Y]       ; (the ball has come past them: from over its box)
    jae .new
    cmp dx, [sp_hl]
    je .go
.new:
    mov [sp_hl], dx
    mov ax, [ffv_o + B_Y]
    mov [sp_h], ax
    mov [sp_h1], ax
.go:
    mov dx, ax                  ; AX, DX = the rows
    sub ax, SP_AHEAD
    cmp ax, SP_TOP
    jb .r
    mov cx, [sp_b]              ; (there is to be a place for each)
    sub cx, ax
    cmp cx, [sp_ring]
    ja .r
    mov cx, SP_AHEAD
    call ffv_spfree
    jc .r
    sub word [sp_left], SP_COST
    mov [sp_h], ax
    mov bp, SP_AHEAD
    push ax
    call ffv_lmode
    pop ax
    push ax
    call ffv_mul80
    add ax, [sp_hl]
    mov si, ax                  ; SI = on the glass
    pop ax
    call ffv_spput
    jmp ffv_spmode0
.r:
    ret

; ffv_spdry - ITS FOOT: what the view has left behind goes, and, when the ball is let go, what the
; time has it. Clobbers everything but DS
ffv_spdry:
    push word [sp_b]
    call .dry
    pop cx                      ; (what is noted of a row goes with it: another may have its place in the tables)
    mov bx, [sp_b]
    sub cx, bx
    jbe .d9
    xor bh, bh
.d1:
    mov [bx + sp_thin], bh
    inc bl
    loop .d1
.d9:
    ret
.dry:
    mov ax, [ffv_line]
    add ax, 200 + 8
    cmp byte [sp_on], 0
    jne .have
    add ax, SP_BELOW - 8
    mov cx, [ffv_now]
    sub cx, [sp_t0]
    cmp cx, 100
    jb .c
    mov cx, 100
.c:
    push ax
    mov al, SP_RISE
    mul cl
    mov cx, [sp_pit]
    sub cx, ax
    pop ax
    cmp cx, ax                  ; (signed: it may be past the table's top)
    jge .have
    mov ax, cx
.have:
    cmp ax, [sp_t]
    jge .t
    mov ax, [sp_t]
.t:
    mov cx, [sp_b]
    sub cx, ax
    jge .due
    xor cx, cx
.due:
    mov ax, [sp_b]              ; (never more of them than there are places for the plate)
    sub ax, [sp_y]
    add ax, 32
    sub ax, [sp_ring]
    cmp byte [sp_on], 0         ; (let go it grows no more)
    jne .on
    xor ax, ax
.on:
    mov [sp_must], ax
    cmp ax, cx
    jle .room
    mov cx, ax
    jmp short .now
.room:
    or cx, cx
    jnz .some
    jmp .end
.some:
    cmp word [sp_must], 0       ; (nor may they wait that are in the way)
    jg .now
    mov ax, SP_TIME             ; IT CAN WAIT: the ball, the flippers and the colours cannot. Carried, till there are some...
    mov bx, SP_FEW
    cmp byte [sp_on], 0
    jne .wait
    mov ax, SP_TIME1            ; ...let go, it is in play and an image has less, but not for ever
    mov bx, 1
    cmp cx, 2 * SP_MOST
    jae .now
.wait:
    cmp cx, bx
    jb .r
    cmp [sp_left], ax
    jb .r
.now:
    mov ax, SP_MOST
    cmp ax, [sp_must]
    jge .many
    mov ax, [sp_must]
.many:
    cmp cx, ax
    jbe .few
    mov cx, ax
.few:
    mov ax, [sp_b]
    sub ax, cx
    cmp byte [ffv_old], 0       ; the short way for most, that are by no flipper nor in the lines of the ball's box
    je .free
    mov dx, [ffv_o + B_Y]
    add dx, [ffv_o + B_H]
    cmp ax, dx
    jae .free
    mov dx, [ffv_o + B_Y]
    cmp [sp_b], dx
    ja .slow
.free:
    call ffv_spfree
    jc .slow
    call ffv_spbared
    jc .slow
    call ffv_spfoot
    jnc .end
.slow:                          ; ...a few where it leans, or a flipper is; fewer where the ball is
    call ffv_spbox
    mov bx, SP_LEAST
    cmp byte [sp_boxed], 0
    jne .least
    mov bl, SP_FEW
    cmp byte [sp_on], 0
    jne .least
    mov bl, SP_FEW1
.least:
    cmp bx, [sp_must]
    jge .must
    mov bx, [sp_must]
.must:
    cmp cx, bx
    jbe .most
    mov cx, bx
.most:
    mov ax, [sp_b]
    sub ax, cx
    mov [sp_b], ax
    call ffv_spback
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

; ffv_spfoot - THE SHORT WAY for the CX rows from AX on that are the column's last: on the glass, under each other, by no
; flipper; and [sp_b] is AX. CF = 1: they are not so. Keeps AX, CX then; clobbers everything
; else but DS
ffv_spfoot:
    mov bl, al
    xor bh, bh
    mov si, bx
    add si, cx
    cmp si, SP_N
    ja .no
    shl bx, 1
    shl si, 1
    mov dx, [bx + sp_px]
    cmp dx, [si + sp_px - 2]
    jne .lean
    mov si, [bx + sp_at]
    mov [sp_b], ax
    push ax
    push cx
    push dx
    call ffv_lmode
    pop dx
    pop bp
    pop ax
    mov bx, SP_CELLS
    test dl, 3
    jnz .g
    dec bx
.g:                             ; AX = the row, BP = how many, BX = their addresses, SI = the glass
    push ax
    push bx
    call ffv_spring
    pop bx
    pop ax
    cmp cx, bp
    jbe .n
    mov cx, bp
.n:
    push ax
    push bx
    push cx
    push bp
    push si
    mov bp, cx
    xchg si, di
    call ffv_lcopy
    pop si
    pop bp
    pop cx
    pop bx
    pop ax
    sub bp, cx
    jz .done
    add ax, cx
    mov dx, cx
    shl dx, 1
    shl dx, 1
    add dx, cx
    mov cl, 4
    shl dx, cl
    add si, dx
    jmp short .g
.done:
    call ffv_spmode0
    clc
    ret
.no:
    stc
    ret
.lean:                          ; IT LEANS: row by row, each to where it stood
    mov di, SP_LEAN             ; (a few of them, the lowest)
    cmp di, [sp_must]
    jge .l5
    mov di, [sp_must]
.l5:
    mov si, cx
    sub si, di
    jbe .l0
    add ax, si
    shl si, 1
    add bx, si
    mov cx, di
.l0:
    mov [sp_b], ax
    push ax
    push bx
    push cx
    call ffv_lmode
    pop cx
    pop bx
    pop ax
    mov es, [ffv_vseg]
    mov dl, 1                   ; DL = the rows that have theirs under SI yet, DH = none
.l1:
    dec dl
    jnz .l2
    push ax
    push bx
    push cx
    call ffv_spring
    mov si, di
    mov dl, cl
    pop cx
    pop bx
    pop ax
.l2:
    mov di, [bx + sp_at]
    es movsb
    es movsb
    es movsb
    es movsb
    test byte [bx + sp_px], 3
    jz .l4
    es movsb
    dec si
.l4:
    add si, byte FFV_STRIDE - 4
    inc ax
    inc bx
    inc bx
    loop .l1
    jmp short .done

; ffv_spgrow - up to line AX, that included: straight from where its top row stands to under the ball. Clobbers
; everything but DS
ffv_spgrow:
    mov cx, [sp_t]
    sub cx, ax
    ja .some
    ret
.some:
    mov bx, [sp_p1]             ; (reckoned already?)
    cmp bx, [sp_t]
    jne .calc
    cmp ax, [sp_p0]
    jb .calc
    mov bl, al
    xor bh, bh
    shl bx, 1
    mov dx, [bx + sp_px]
    add dx, byte SP_WIDE / 2
    jmp short .set
.calc:
    call ffv_sprows
.set:
    mov [sp_ax], dx
    mov word [sp_p1], 0
    mov [sp_t], ax
    jmp ffv_spwet

; ffv_spplan - ONE THAT LEANS has its rows behind the sync, with the beam on its way to them: where they stand is reckoned
; before it. Clobbers everything but DS
ffv_spplan:
    mov dx, [sp_x]
    cmp dx, [sp_ax]
    je .r
    mov ax, [sp_y]
    mov cx, [sp_t]
    sub cx, ax
    jbe .r
    mov [sp_p0], ax
    call ffv_sprows
    mov ax, [sp_t]
    mov [sp_p1], ax
.r:
    ret

; ffv_sprows - [sp_px], [sp_at] of the CX rows from AX on that are over the column's top: AX, CX kept, DX = where the first
; stands ([sp_ax]). Clobbers everything else but DS
ffv_sprows:
    cmp cx, SP_N / 2            ; (no ball goes so far in an image)
    jbe .n
    mov cx, SP_N / 2
.n:
    push cx
    mov di, [sp_t]
    mov ax, di
    call ffv_mul80
    mov si, ax                  ; SI = the row's first address
    mov ax, [sp_x]              ; WHERE EACH ROW STANDS: from where the last one does straight to the
    sub ax, [sp_ax]             ; ball, 256ths of a pixel a row
    jnz .slant
    mov bx, di                  ; (straight up, most of the way)
    sub di, cx
    mov ax, [sp_ax]
    sub ax, SP_WIDE / 2
    mov dx, ax
    shr dx, 1
    shr dx, 1
    add si, dx
    mov dx, FFV_STRIDE
    shl bl, 1                   ; BX = 2 x the ring's row
    mov bh, 0
    adc bh, bh
.u:
    dec bx
    dec bx
    jns .u1
    mov bh, 1
.u1:
    sub si, dx
    mov [bx + sp_px], ax
    mov [bx + sp_at], si
    loop .u
    mov dx, [sp_ax]
    jmp .there
.slant:
    mov bx, di
    sub bx, [sp_y]
    sub bx, byte SP_FOOT
    jg .run
    mov bx, 1
.run:
    cmp ax, 127
    jle .r1
    mov ax, 127
.r1:
    cmp ax, -127
    jge .r2
    mov ax, -127
.r2:
    mov [sp_run], bx
    mov ah, al
    xor al, al
    cwd
    idiv bx
    mov dx, ax                  ; DX = the step
    mov bp, 80h                 ; BP = how far from [sp_ax]
    mov bx, [sp_ax]
    sub bx, SP_WIDE / 2
    mov ax, di
    sub ax, cx
    push ax                     ; (the first row)
    and di, SP_N - 1
    shl di, 1                   ; DI = 2 x the ring's row
    mov ax, cx
    sub ax, [sp_run]            ; (those over where it is under the ball stand there)
    jle .x0
    mov cx, [sp_run]
    push ax
    call .x
    pop cx
    xor dx, dx
.x0:
    call .x
    add ax, SP_WIDE / 2
    mov dx, ax
    pop di
    jmp short .there
.x:                             ; CX rows up. -> AX = where the last stands
    dec di
    dec di
    and di, 2 * SP_N - 1
    sub si, byte FFV_STRIDE
    add bp, dx
    mov ax, bp
    mov al, ah
    cbw
    add ax, bx
    mov [di + sp_px], ax
    push ax
    shr ax, 1
    shr ax, 1
    add ax, si
    mov [di + sp_at], ax
    pop ax
    loop .x
    ret
.there:
    pop cx
    mov ax, di                  ; AX = the first row, CX = how many
    ret

; ffv_spwet - rows AX on, CX of them: the plate under them kept, and the water. Clobbers everything but DS
ffv_spwet:
    call ffv_spbox
    call ffv_spline
    call ffv_lmode
.g:
    call ffv_spseg              ; those that go in one go...
    jc .row
    cmp byte [sp_f], 0
    jne .whole
    call ffv_splean
    jnc .next
.whole:
    call .kept
    jc .wet
    mov byte [sp_op], SPO_KEEP
    call ffv_spmove
.wet:
    call ffv_spdraws
    jmp short .next
.row:                           ; ...or a row that is in the ball's box in part
    mov byte [sp_op], SPO_KEEP
    call ffv_sprow
    call ffv_spfinrow
.next:
    call ffv_spgo
    ja .g
    jmp short ffv_spmode0
.kept:                          ; CF = 1: ffv_spahead has kept these
    mov ax, [sp_r]
    cmp ax, [sp_h]
    jb .k0
    mov bl, al
    add ax, [sp_k]
    cmp [sp_h1], ax
    jb .k0
    dec ax
    xor ah, ah
    mov si, ax
    shl si, 1
    xor bh, bh
    shl bx, 1
    mov ax, [bx + sp_px]
    cmp ax, [si + sp_px]
    jne .k0
    test al, 3
    jnz .k0
    shr ax, 1
    shr ax, 1
    cmp ax, [sp_hl]
    jne .k0
    stc
    ret
.k0:
    clc
    ret
ffv_spmode0:
    mov dx, 3CEh
    mov ax, 4005h
    out dx, ax
    ret

; ffv_spback - rows AX on, CX of them: the plate again, but where a flipper is. Clobbers everything but DS
ffv_spback:
    call ffv_spbox
    call ffv_lmode
    mov byte [sp_op], SPO_BACK
.g:
    call ffv_spseg
    jc .row
    mov bl, [sp_r]              ; (a row that has some noted by itself, and those before it without)
    xor bh, bh
    mov cx, [sp_k]
    cmp byte [bx + sp_bare], bh
    jne .one
.bare:
    inc bl
    dec cx
    jz .none
    cmp byte [bx + sp_bare], bh
    je .bare
.none:
    sub [sp_k], cx
    cmp byte [sp_f], 0
    je .whole
    mov ax, [sp_fin + SPX_Y]    ; (not over the flipper's first line; and of its lines one by one)
    sub ax, [sp_r]
    ja .to
    mov ax, [sp_r]
    cmp ax, [sp_fin + SPX_E]
    jae .whole
.one:
    mov word [sp_k], 1
    call ffv_spbackr
    jmp short .next
.row:
    call ffv_sprow
    jmp short .next
.to:
    cmp [sp_k], ax
    jbe .whole
    mov [sp_k], ax
.whole:
    call ffv_spmove
.next:
    call ffv_spgo
    ja .g
    jmp short ffv_spmode0

; ffv_spbared - CF = 1: some of the rows from AX to the foot are by addresses that are noted ([sp_bare]). Clobbers BX, DX, SI
ffv_spbared:
    cmp byte [sp_redo], 0
    je .r                       ; (CF = 0)
    mov bx, SP_NFIN - 1
.f:
    cmp byte [sp_pend + bx], 0
    je .n
    mov si, bx
    shl si, 1
    cmp ax, [sp_hi + si]
    jb .r
.n:
    dec bx
    jns .f
    clc
.r:
    ret

; ffv_spunder - THE PLATE OF WHAT IS NOTED IS NOT KEPT YET, and the glass has it: of row [sp_r] those cells are closed in [sp_fm], and the
; note goes with the row. Clobbers AX, BX, CX, SI
ffv_spunder:
    mov bl, [sp_r]
    xor bh, bh
    xor al, al
    xchg al, [bx + sp_bare]
    or al, al
    jz .r
    shl bx, 1
    mov cx, [bx + sp_px]
    shr cx, 1
    shr cx, 1
    sub cl, [sp_fin + SPX_X]
    shr al, cl
    mov si, sp_fm
    mov cx, SP_CELLS
.c:
    shr al, 1
    jnc .n
    mov byte [si], 0
.n:
    inc si
    loop .c
.r:
    ret

; ffv_spdown - all of it off the glass. Clobbers everything but DS
ffv_spdown:
    mov ax, [sp_t]
    mov cx, [sp_b]
    sub cx, ax
    ja ffv_spback
    ret

; -----------------------------------------------------------------------------
; ffv_spseg - of the rows from [sp_r] on, [sp_n] of them, those that go in one go: all on the glass, or all in what
; the ball's box keeps. -> [sp_k] = how many, BP = what is to be added to [sp_at] for them. CF = 1: ONE
; ROW, that lies in the box in part. Clobbers AX, BX, CX, DX, SI
; -----------------------------------------------------------------------------
ffv_spseg:
    mov ax, [sp_r]
    mov cx, [sp_n]
    mov dx, SP_N                ; (not over the ring's end)
    sub dl, al
    sbb dh, 0
    cmp cx, dx
    jbe .c0
    mov cx, dx
.c0:
    xor bp, bp
    cmp byte [sp_boxed], 0
    je .clear
    mov dx, [sp_by0]            ; not over the box's first line, nor its last
    sub dx, ax
    ja .b1
    mov dx, [sp_by1]
    sub dx, ax
    jbe .clear
    cmp cx, dx
    jbe .b0
    mov cx, dx
.b0:
    mov si, ax                  ; its first row's cells, and its last one's: between them no other's is farther
    call .cells
    push ax
    push dx
    add si, cx
    dec si
    call .cells
    pop si
    pop bx
    cmp ax, bx                  ; (AX, DX = the first and the past of all, from the box's)
    jle .lo
    mov ax, bx
.lo:
    cmp dx, si
    jge .hi
    mov dx, si
.hi:
    or dx, dx                   ; none of it in the box
    jle .clear
    cmp ax, [ffv_o + B_W]
    jge .clear
    or ax, ax                   ; all of it
    js .one
    cmp dx, [ffv_o + B_W]
    jg .one
    mov bp, [sp_save]
.clear:
    mov [sp_k], cx
    clc
    ret
.one:
    mov word [sp_k], 1
    stc
    ret
.b1:
    cmp cx, dx
    jbe .clear
    mov cx, dx
    jmp short .clear
.cells:                         ; row SI: AX, DX = its first address and the one past its last, from the box's first
    mov bx, si
    xor bh, bh
    shl bx, 1
    mov ax, [bx + sp_px]
    shr ax, 1
    shr ax, 1
    sub ax, [ffv_o + B_A]
    mov dx, ax
    add dx, byte SP_CELLS
    test byte [bx + sp_px], 3
    jnz .c9
    dec dx
.c9:
    ret

; ffv_spgo - past the rows of a go. The flags: "above" when there are more. Clobbers AX
ffv_spgo:
    mov ax, [sp_k]
    add [sp_r], ax
    sub [sp_n], ax
    ret

; ffv_spline1 - [sp_lof], [sp_line] past the rows of a group. Clobbers AX, BX, CX
ffv_spline1:
    mov bx, [sp_lof]
    add bx, [sp_k]
.m:
    cmp bx, SP_TROWS
    jb .in
    sub bx, SP_TROWS
    jmp short .m
.in:
    mov [sp_lof], bx
    mov cl, 4                   ; (x 80)
    shl bx, cl
    mov cx, bx
    shl bx, 1
    shl bx, 1
    add bx, cx
    add bx, [sp_tile]
    mov [sp_line], bx
    ret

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
    mov bx, ax
    mov cl, [bx + sp_under]
    xor ch, ch
    shl bx, 1
    mov di, [bx + sp_place]
    ret

; ffv_splean - [sp_k] rows from [sp_r] on, BP beyond [sp_at] each, by no flipper, that lean: a row's plate kept and its water put down before the
; next's. CF = 1: they do not lean. Write mode 1; clobbers everything else but DS, BP
ffv_splean:
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    mov cx, [sp_k]
    mov si, cx
    shl si, 1
    mov ax, [bx + si + sp_px - 2]
    cmp ax, [bx + sp_px]
    jne .go
    stc
    ret
.go:
    push bp
    mov [sp_d], bp
    mov byte [sp_gn], 1
    mov al, SP_TROWS
    sub al, [sp_lof]
    mov [sp_tl], al
    mov es, [ffv_vseg]
.row:
    dec byte [sp_gn]            ; BP = the row's place for its plate
    jnz .g1
    push bx
    push cx
    mov ax, [sp_r]
    add ax, [sp_k]
    sub ax, cx
    call ffv_spring
    mov bp, di
    mov [sp_gn], cl
    pop cx
    pop bx
.g1:
    mov si, [bx + sp_at]
    add si, [sp_d]
    push si
    mov di, bp
%rep SP_CELLS
    es movsb
%endrep
    pop di
    mov si, [bx + sp_px]
    and si, byte 3
    jz .four
    mov dx, 3C5h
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
    inc bx
    add bp, byte FFV_STRIDE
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
    pop bp
    mov al, SP_TROWS
    sub al, [sp_tl]
    mov [sp_lof], al
    clc
    ret
.four:
    mov si, [sp_line]
    add si, byte SP_T0
    es movsb
    es movsb
    es movsb
    es movsb
    jmp short .next

; ffv_spmove - [sp_k] rows from [sp_r] on, BP beyond [sp_at] each, whole: SPO_KEEP or SPO_BACK. Write mode 1. Keeps BP;
; clobbers everything else but DS
ffv_spmove:
    push word [sp_k]
    push word [sp_r]
.g:
    mov ax, [sp_r]
    call ffv_spring
    cmp cx, [sp_k]
    jbe .n
    mov cx, [sp_k]
.n:
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    push di
    mov si, [bx + sp_at]
    mov dx, si
    mov ax, [bx + sp_px]        ; (one that begins at an address's first pixel has four)
    and al, 3
    mov [sp_four], al
    push cx
    mov di, bx                  ; (most stand one under the other from the first to the last)
    shr di, 1
    add di, cx
    dec di
    and di, SP_N - 1
    shl di, 1
    mov ax, [di + sp_px]
    cmp ax, [bx + sp_px]
    mov ax, 0
    je .all
    mov al, [sp_four]
.l:                             ; as many as stand under each other, and are as wide
    dec cx
    jz .some
    add dx, byte FFV_STRIDE
    inc bx
    inc bx
    cmp dx, [bx + sp_at]
    jne .some
    mov ah, [bx + sp_px]
    and ah, 3
    cmp al, ah
    je .l
    or al, al
    jz .some
    or ah, ah
    jnz .l
.some:
    mov ax, cx
.all:
    pop cx
    sub cx, ax                  ; CX = them
    pop di
    push cx
    push bp
    add si, bp
    cmp byte [sp_op], SPO_KEEP
    je .keep
    xchg si, di
.keep:
    mov bx, SP_CELLS
    cmp byte [sp_four], 0
    jne .five
    dec bx
.five:
    mov bp, cx
    call ffv_lcopy
    pop bp
    pop cx
    add [sp_r], cx
    sub [sp_k], cx
    jnz .g
    pop word [sp_r]
    pop word [sp_k]
    ret

; ffv_spfinrow - ROW [sp_r] BY ITSELF, the water, and [sp_line] past it; ffv_sprow - the same row and [sp_op], a cell at a time:
; each on the glass or in what the ball's box keeps, and of a flipper's pixels none ([sp_f], [sp_fin]). Write
; mode 1. Keep BP; clobber everything else but DS
ffv_spfinrow:
    mov byte [sp_op], SPO_WET
    call ffv_sprow
    push word [sp_k]
    mov word [sp_k], 1
    call ffv_spline1
    pop word [sp_k]
    ret
ffv_sprow:
    mov ax, 0F0Fh
    mov [sp_fm], ax
    mov [sp_fm + 2], ax
    mov [sp_fm + 4], al
    cmp byte [sp_f], 0
    je .fm
    mov di, sp_fin
    mov si, sp_fm
    call ffv_spfm
.fm:
    cmp byte [sp_op], SPO_BACK
    jne .kept
    call ffv_spunder
.kept:
    push bp
    mov ax, [sp_r]
    call ffv_spring
    mov [sp_g], di
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    mov dx, [bx + sp_px]
    mov si, [bx + sp_at]
    mov ax, dx
    and ax, 3
    mov [sp_s], ax
    shr dx, 1
    shr dx, 1
    mov bp, 8000h               ; BP = its first address from the box's first, DX = the box's (none: no cell is under it)
    cmp byte [sp_boxed], 0
    je .c0
    mov ax, [sp_r]
    cmp ax, [sp_by0]
    jb .c0
    cmp ax, [sp_by1]
    jae .c0
    mov bp, dx
    sub bp, [ffv_o + B_A]
.c0:
    mov es, [ffv_vseg]
    xor bx, bx                  ; BX = the cell, SI = its place on the glass
.c:
    mov di, si                  ; DI = its place there, or in what the box keeps
    cmp bp, [ffv_o + B_W]
    jae .glass
    add di, [sp_save]
.glass:
    push bx
    push si
    mov al, [bx + sp_fm]
    mov si, [sp_g]
    add si, bx
    cmp byte [sp_op], SPO_BACK
    je .do
    ja .wet
    mov al, 0Fh
    xchg si, di
    jmp short .do
.wet:
    mov si, [sp_s]
    call ffv_spedge
.do:
    or al, al
    jz .cn
    mov dx, 3C5h
    out dx, al
    es movsb
.cn:
    pop si
    pop bx
    inc bp
    inc si
    inc bx
    cmp bl, SP_CELLS - 1
    jb .c
    ja .end
    cmp byte [sp_s], 0          ; (its fifth, if it has one)
    jne .c
.end:
    pop bp
    mov dx, 3C5h
    mov al, 0Fh
    out dx, al
    ret

; ffv_spfm - row [sp_r] of the pose at DI: SI's five bytes = of each cell the pixels that are not the flipper's. (A
; record has every address a column can be on.) Keeps BP; clobbers everything else but DS
ffv_spfm:
    mov ax, [sp_r]
    cmp ax, [di + SPX_E]
    jae .none
    mov bl, al
    xor bh, bh
    shl bx, 1
    mov cx, [bx + sp_px]
    shr cx, 1
    shr cx, 1
    sub cl, [di + SPX_X]        ; CL = its first cell in the record's line
    sub ax, [di + SPX_Y]
    jb .none
    mul byte [di + SPX_S]
    add ax, [di + SPX_AT]
    mov bl, cl
    xor bh, bh
    shr bl, 1
    add bx, ax
    mov es, [fd_blob + 2]
    mov dx, [es:bx]
    mov ch, [es:bx + 2]
    test cl, 1
    mov cl, 4
    jnz .odd
    mov al, dl
    and al, 0Fh
    mov [si], al
    shr dl, cl
    mov [si + 1], dl
    mov al, dh
    and al, 0Fh
    mov [si + 2], al
    shr dh, cl
    mov [si + 3], dh
    and ch, 0Fh
    mov [si + 4], ch
    ret
.odd:
    shr dl, cl
    mov [si], dl
    mov al, dh
    and al, 0Fh
    mov [si + 1], al
    shr dh, cl
    mov [si + 2], dh
    mov al, ch
    and al, 0Fh
    mov [si + 3], al
    shr ch, cl
    mov [si + 4], ch
    ret
.none:
    mov ax, 0F0Fh
    mov [si], ax
    mov [si + 2], ax
    mov [si + 4], al
    ret

; A ROW OF A FLIPPER'S LINES, all on the glass or all in the box (BP beyond [sp_at]), by cells that are each a test and a
; copy: ffv_spwetr the water, [sp_line] past it; ffv_spbackr the plate. Write mode 1. Keep BP; clobber everything else but DS
ffv_spwetr:
    mov di, sp_fin
    mov si, sp_fm
    call ffv_spfm
ffv_spwetm:                     ; ([sp_fm] is this row's)
    call ffv_sprplace
    mov dx, 3C5h
    xor ah, ah
%assign sp_i 0
%rep SP_CELLS
    mov al, [sp_fm + sp_i]
    and al, [bx + sp_em + sp_i]
    jz .n%[sp_i]
    out dx, al
    mov al, [bx + sp_to + sp_i]
    mov si, [sp_line]
    add si, ax
    es movsb
    dec di
.n%[sp_i]:
    inc di
 %assign sp_i sp_i + 1
%endrep
    mov al, 0Fh
    out dx, al
    add word [sp_line], byte FFV_STRIDE
    inc word [sp_lof]
    cmp word [sp_lof], SP_TROWS
    jb .r
    mov word [sp_lof], 0
    sub word [sp_line], SP_TROWS * FFV_STRIDE
.r:
    ret
ffv_spbackr:
    mov di, sp_fin
    mov si, sp_fm
    call ffv_spfm
    call ffv_sprplace
    push di
    push bx
    push di
    call ffv_spunder
    pop di
    pop bx
    or bx, bx                   ; (one that begins at an address's first pixel has four, and no plate of a fifth)
    jnz .five
    mov [sp_fm + SP_CELLS - 1], bl
.five:
    mov ax, [sp_r]
    call ffv_spring
    pop si
    xchg si, di
    mov dx, 3C5h
%assign sp_i 0
%rep SP_CELLS
    mov al, [sp_fm + sp_i]
    out dx, al                  ; (none: nothing is written)
    es movsb
 %assign sp_i sp_i + 1
%endrep
    mov al, 0Fh
    out dx, al
    ret
; ffv_sprplace - DI = row [sp_r]'s place, BX = 5 x where in an address it begins, ES = VRAM. Clobbers AX
ffv_sprplace:
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    mov di, [bx + sp_at]
    add di, bp
    mov bl, [bx + sp_px]
    and bx, byte 3
    mov ax, bx
    shl bx, 1
    shl bx, 1
    add bx, ax
    mov es, [ffv_vseg]
    ret
; the pixels of a row's cells that the column is on, and where in the tile's line each is, by where in an address the row
; begins (from an address's first pixel on it has four)
sp_em:      db 0Fh, 0Fh, 0Fh, 0Fh, 0
            db 0Eh, 0Fh, 0Fh, 0Fh, 1
            db 0Ch, 0Fh, 0Fh, 0Fh, 3
            db 08h, 0Fh, 0Fh, 0Fh, 7
sp_to:      db SP_T0, SP_T0 + 1, SP_T0 + 2, SP_T0 + 3, 0
            db 0, 4, 5, 7, 8
            db 1, 4, 5, 7, 9
            db 2, 4, 5, 7, 10

; ffv_spbox - rows AX on, CX of them, are at hand: [sp_r], [sp_n]; [sp_boxed]: some are in the lines of the ball's box, as it is on
; the glass ([sp_by0], [sp_by1], [sp_save]); [sp_f]: some are in those of a flipper's pose, [sp_fin]. Keeps AX, CX
ffv_spbox:
    push ax
    push cx
    mov [sp_r], ax
    mov [sp_n], cx
    mov dx, ax
    add dx, cx                  ; AX, DX = the rows
    mov word [sp_boxed], 0      ; (and [sp_f])
    cmp byte [ffv_old], 0
    je .fin
    mov bx, [ffv_o + B_Y]
    mov cx, bx
    add cx, [ffv_o + B_H]
    cmp bx, dx
    jae .fin
    cmp cx, ax
    jbe .fin
    mov [sp_by0], bx
    mov [sp_by1], cx
    mov bx, [ffv_sold]
    sub bx, [ffv_og]
    mov [sp_save], bx
    inc byte [sp_boxed]
    mov word [ffv_ofr], 0FFFFh  ; (the ball is made again, whether or not it moves)
.fin:
    mov si, sp_zone             ; the lines that each flipper on its way can have pixels in
.z:
    mov bx, [si]
    or bx, bx
    js .r
    cmp bx, dx
    jae .n
    cmp ax, [si + 2]
    jb .has
.n:
    add si, byte 6
    jmp short .z
.has:
    mov bx, [si + 4]
    push ax
    push dx
    mov al, [sp_was + bx]
    mov di, sp_fin
    call ffv_sppose
    pop dx
    pop ax
    cmp dx, [sp_fin + SPX_Y]
    jbe .r
    cmp ax, [sp_fin + SPX_E]
    jae .r
    inc byte [sp_f]
.r:
    pop cx
    pop ax
    ret

; ffv_sppose - DI's SPX_* = pose AL of flipper BX (from SP_FIN0). Clobbers all but DS, DI, BP
ffv_sppose:
    mov word [di + SPX_Y], 0
    mov word [di + SPX_E], 0
    mov si, [sp_block]
    mov es, [fd_blob + 2]
    shl bx, 1
    mov bx, [es:si + SPB_FIN + bx]
    add bx, si
    mov cx, [es:bx + SPF_X]     ; (and SPF_W: where its addresses are is asked of one that is not there too)
    mov [di + SPX_X], cx
    cmp al, SPF_NPOSE
    jae .r
    mov ah, SPF_SIZE
    mul ah
    add bx, ax
    mov cx, [es:bx + SPF_POSE + SPF_Y]
    mov [di + SPX_Y], cx
    mov al, [es:bx + SPF_POSE + SPF_H]
    xor ah, ah
    add cx, ax
    mov [di + SPX_E], cx
    mov al, [es:bx + SPF_POSE + SPF_S]
    mov [di + SPX_S], al
    add si, [es:bx + SPF_POSE + SPF_AT]
    mov [di + SPX_AT], si
.r:
    ret

; ffv_spzones - [sp_zone] = of the flippers that a column on this side can meet, the lines any pose of theirs is on
; and which it is, three words each; then 0FFFFh. Clobbers all but DS
ffv_spzones:
    mov es, [fd_blob + 2]
    mov si, [sp_block]
    mov di, sp_zone
    xor bx, bx
.f:
    push bx
    shl bx, 1
    mov bx, [es:si + SPB_FIN + bx]
    add bx, si
    mov al, [es:bx + SPF_X]     ; (one that no column meets has an address past them all)
    cmp al, FFV_STRIDE
    jae .n
    cmp al, FFV_STRIDE / 2
    mov al, FFSPV_UP
    jae .side
    mov al, FFSPV_UPL
.side:
    cmp al, [sp_on]
    jne .n
    mov ax, 7FFFh               ; the lines of all its poses
    xor dx, dx
    mov bp, SPF_NPOSE
.p:
    mov cx, [es:bx + SPF_POSE + SPF_Y]
    cmp byte [es:bx + SPF_POSE + SPF_H], 0
    je .p2                      ; (but one that has none where a column can be)
    cmp ax, cx
    jbe .p1
    mov ax, cx
.p1:
    add cl, [es:bx + SPF_POSE + SPF_H]
    adc ch, 0
    cmp dx, cx
    jae .p2
    mov dx, cx
.p2:
    add bx, byte SPF_SIZE
    dec bp
    jnz .p
    pop bx
    mov [di], ax
    mov [di + 2], dx
    mov [di + 4], bx
    add di, byte 6
    jmp short .on
.n:
    pop bx
.on:
    inc bx
    cmp bl, SP_NFIN
    jb .f
    mov word [di], 0FFFFh
    ret

; -----------------------------------------------------------------------------
; ffv_spdraws - [sp_k] rows from [sp_r] on, BP beyond [sp_at] each: the water, four pixels at a time out of its
; tile. Write mode 1. Keeps BP; clobbers everything else but DS
; -----------------------------------------------------------------------------
ffv_spdraws:                    ; its left edge, its middle, its right edge; [sp_line] goes with them
    mov es, [ffv_vseg]
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1                   ; BX = 2 x the ring's row
    mov cx, [sp_k]
    mov dx, 3C5h
    cmp byte [sp_f], 0
    jne .mixed
.some:                          ; those that stand at one place across, as most do, in strips
    push cx
    mov ax, [bx + sp_px]
    lea di, [bx + sp_px]
    mov si, cx
    push ds
    pop es
    repe scasw
    je .same
    inc cx
.same:
    mov es, [ffv_vseg]
    sub si, cx
    pop cx
    cmp si, 4
    jb .lean
    sub cx, si
    push cx
    push bx
    mov ax, [sp_k]
    push ax
    mov [sp_k], si
    mov cx, si
    call ffv_spstrip
    pop ax
    mov cx, [sp_k]
    mov [sp_k], ax
    pop bx
    add bx, cx
    add bx, cx
    pop cx
    mov dx, 3C5h
    jcxz .done
    jmp short .some
.done:
    ret
.lean:                          ; ...or one by one
.row:
    mov di, [bx + sp_at]
    add di, bp
    mov si, [bx + sp_px]
    and si, byte 3
    jz .four
    mov al, [si + sp_ml]
    mov ah, [si + sp_mr]
    out dx, al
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
    jmp short .next
.four:
    mov si, [sp_line]
    add si, byte SP_T0
    es movsb
    es movsb
    es movsb
    es movsb
.next:
    inc bx
    inc bx
    add word [sp_line], byte FFV_STRIDE
    inc word [sp_lof]
    cmp word [sp_lof], SP_TROWS
    jae .top
    loop .row
    ret
.top:
    mov word [sp_lof], 0
    sub word [sp_line], SP_TROWS * FFV_STRIDE
    loop .row
    ret
.mixed:                         ; A FLIPPER IS BY THEM: a row of its lines goes a cell at a time
    test byte [bx + sp_px], 3
    jnz .each
    mov si, cx                  ; ...or, where it stands straight and on whole addresses, all in one go
    shl si, 1
    mov ax, [bx + si + sp_px - 2]
    cmp ax, [bx + sp_px]
    jne .each
    cmp cx, SP_MOST2
    ja .each
    jmp ffv_spfins4
.each:
    push cx
    mov ax, [sp_r]
    push ax
.x:
    mov cx, 1
    mov ax, [sp_r]
    sub ax, [sp_fin + SPX_Y]
    jb .x1
    mov si, [sp_r]
    cmp si, [sp_fin + SPX_E]
    jae .x1
    call ffv_spwetr
    jmp short .x2
.x1:
    call .row
.x2:
    inc word [sp_r]
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    dec word [sp_k]
    jnz .x
    pop word [sp_r]
    pop word [sp_k]
    ret
; SP_THROUGH - one row of four addresses, SI to DI through [sp_buf]'s next four (BX): a row with nothing in it is stepped over and a
; whole one is four bytes moved, which most of a flipper's lines are. DX = 3C5h, the mask open before and after. Clobbers AX
%macro SP_THROUGH 0
    mov ax, [bx]
    or ax, [bx + 2]
    jz %%none
    mov ax, [bx]
    and ax, [bx + 2]
    cmp ax, 0F0Fh
    jne %%some
    es movsb
    es movsb
    es movsb
    es movsb
    jmp short %%next
%%none:
    add si, byte SP_CELLS - 1
    add di, byte SP_CELLS - 1
    jmp short %%next
%%some:
%assign sp_i 0
%rep SP_CELLS - 1
    mov al, [bx + sp_i]
    out dx, al
    es movsb
 %assign sp_i sp_i + 1
%endrep
    mov al, 0Fh
    out dx, al
%%next:
    add bx, byte SP_CELLS - 1
    add di, byte FFV_STRIDE - (SP_CELLS - 1)
    add si, byte FFV_STRIDE - (SP_CELLS - 1)
%endmacro

; ffv_spfins4 - ffv_spdraws' CX rows, BX, BP, ES as it has them, straight and on whole addresses, some by a flipper: the pixels first,
; four bytes a row, then the water through them. Keeps BP; clobbers everything else but DS
ffv_spfins4:
    push bp
    mov di, [bx + sp_at]
    add di, bp
    call ffv_spbuf
    call ffv_spbufw
    pop bp
    jmp ffv_spline1

; ffv_spbuf - the CX rows from [sp_r] on, BX = 2 x the first's in the ring: [sp_buf] = four bytes a row, the pixels that are not the
; pose's. Keeps CX, DI; clobbers everything else but DS
ffv_spbuf:
    push di
    push cx
    mov dx, [bx + sp_px]
    shr dx, 1
    shr dx, 1
    sub dl, [sp_fin + SPX_X]    ; DL = the first cell in the record's line
    mov ax, [sp_r]              ; the pose's line of the first row, or its first and how many rows are over that
    mov bp, ax
    sub bp, [sp_fin + SPX_Y]    ; BP = that, under 0 over it
    mov ax, bp
    or ax, ax
    jns .y
    xor ax, ax
.y:
    mul byte [sp_fin + SPX_S]
    add ax, [sp_fin + SPX_AT]
    mov si, ax
    mov al, dl
    shr al, 1
    xor ah, ah
    add si, ax                  ; ES:SI = its bytes
    mov bx, [sp_fin + SPX_E]
    sub bx, [sp_fin + SPX_Y]    ; BX = the pose's lines
    mov es, [fd_blob + 2]
    mov di, sp_buf
    mov ch, cl                  ; CH = the rows
.u:
    cmp bp, bx                  ; (unsigned: over it, or under it)
    jae .plain
    mov ax, [es:si]
    test dl, 1
    jz .even
    mov cl, 4
    shr ax, cl
    mov dh, [es:si + 2]
    shl dh, cl
    or ah, dh
.even:
    mov cl, 4                   ; AL, AH = two cells each, the lower first
    mov dh, al
    and al, 0Fh
    mov [di], al
    shr dh, cl
    mov [di + 1], dh
    mov dh, ah
    and ah, 0Fh
    mov [di + 2], ah
    shr dh, cl
    mov [di + 3], dh
    mov al, [sp_fin + SPX_S]
    xor ah, ah
    add si, ax
    jmp short .un
.plain:
    mov ax, 0F0Fh
    mov [di], ax
    mov [di + 2], ax
.un:
    add di, byte 4
    inc bp
    dec ch
    jnz .u
    pop cx
    pop di
    ret

; ffv_spbufw - the water of CX rows from DI on through them. Clobbers everything but DS
ffv_spbufw:
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov bx, sp_buf
    mov bp, SP_TROWS            ; BP = the tile's lines left
    sub bp, [sp_lof]
    mov si, [sp_line]
    add si, byte SP_T0
.w:
    SP_THROUGH
    dec bp
    jnz .wn
    mov bp, SP_TROWS
    sub si, SP_TROWS * FFV_STRIDE
.wn:
    dec cx
    jz .r
    jmp .w
.r:
    ret

; ffv_spstrip - ffv_spdraws' CX rows, BX, BP, ES as it has them, at one place across: as many at a time as the tile has from
; their line on, its left edge, its middle, its right edge. Keeps BP
ffv_spstrip:
    push bp
    mov di, [bx + sp_at]
    add di, bp
    mov bp, cx
    mov bx, [bx + sp_px]
    and bx, byte 3
    mov [sp_s], bx
    call .di
    pop bp
    ret
.di:                            ; (BP rows onto DI, [sp_s] and [sp_k] said)
    mov si, [sp_line]
    mov cx, SP_TROWS
    sub cx, [sp_lof]
.piece:
    cmp cx, bp
    jbe .p1
    mov cx, bp
.p1:
    push cx
    push bp
    push si
    push di
    mov bx, [sp_s]
    or bx, bx
    jnz .edges
    add si, byte SP_T0          ; FROM AN ADDRESS'S FIRST PIXEL ON, as it stands but where it leans: four whole ones
    mov bp, cx
    mov bl, 4
    call ffv_lcopy
    jmp short .p2
.edges:
    mov al, [bx + sp_ml]
    lea si, [bx + si - 1]
    call .mask
    pop di
    pop si
    push si
    push di
    inc di
    add si, byte 4
    call .whole
    inc di
    inc si
    call .whole
    inc di
    inc si
    inc si
    call .whole
    inc di
    mov bx, [sp_s]
    mov al, [bx + sp_mr]
    add si, bx
    call .mask
.p2:
    pop di
    pop si
    pop bp
    pop cx
    sub bp, cx
    jz .r
    mov ax, cx                  ; the rest from the tile's first line
    shl ax, 1
    shl ax, 1
    add ax, cx
    mov cl, 4
    shl ax, cl
    add di, ax
    mov si, [sp_tile]
    mov cx, SP_TROWS
    jmp short .piece
.r:
    jmp ffv_spline1
.whole:
    mov al, 0Fh
.mask:                          ; an address a row, CX of them, the pixels AL. Keeps SI, DI, CX
    mov es, [ffv_vseg]
    mov dx, 3C5h
    out dx, al
    push cx
    push si
    push di
    mov ax, FFV_STRIDE - 1
.s:
    es movsb
    add si, ax
    add di, ax
    loop .s
    pop di
    pop si
    pop cx
    mov al, 0Fh
    out dx, al
    ret

; ffv_spedge - cell BL of a row that begins SI pixels into an address, AL = its pixels: AL = those the column is
; on, SI = its place in the tile. Clobbers AH, BX
ffv_spedge:
    xor bh, bh
    add bx, si
    shl si, 1
    shl si, 1
    add bx, si                  ; (5 x that and it)
    and al, [bx + sp_em]
    mov bl, [bx + sp_to]
    xor bh, bh
    mov si, bx
    add si, [sp_line]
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
    cmp bx, SP_FIN0
    jb .r
    cmp bx, SP_FIN0 + SP_NFIN
    jae .r
    mov [sp_pose - SP_FIN0 + bx], dl
    mov byte [sp_redo], 1
.r:
    ret

; ffv_spposes - [sp_pose], [sp_was] = the poses that are on the glass. Clobbers AX, BX
ffv_spposes:
    mov bx, SP_NFIN - 1
.f:
    mov al, [ffv_shown + SP_FIN0 + bx]
    cmp al, 0FFh
    jne .p
    mov al, [ffv_pose + SP_FIN0 + bx]
.p:
    mov [sp_pose + bx], al
    mov [sp_was + bx], al
    dec bx
    jns .f
    ret

; ffv_spfins - BEHIND A FLIPPER THAT HAS MOVED. One that is in another pose than the column knows has written its addresses, plate and
; pose; which of the column's those are is noted ([sp_bare], a bit an address), and [sp_back] rows of it an image have their
; plate kept, where it shows, and the water put back. So a flip goes out at once whatever stands behind it, and no image has all of
; what it takes. Clobbers everything but DS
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
    mov si, sp_zone
.z:
    cmp word [si], 0
    jl .r
    mov bx, [si + 4]
    push si
    cmp byte [sp_pend + bx], 0
    je .n
    cmp byte [sp_moved + bx], 0 ; (one that moves is in another pose the next image: what is put back now is put back twice)
    jne .had
    mov cx, [sp_back]
    jcxz .had
    push bx
    call ffv_spredo
    pop bx
.had:
    mov byte [sp_moved + bx], 0
    mov al, [sp_pend + bx]
    or [sp_redo], al
.n:
    pop si
    add si, byte 6
    jmp short .z
.r:
    ret

; ffv_spnotes - those that are in another pose than the column knows: which of its addresses they have written. Clobbers
; everything but DS
ffv_spnotes:
    mov si, sp_zone
.z:
    cmp word [si], 0
    jl .r
    mov bx, [si + 4]
    mov al, [sp_was + bx]
    cmp al, [sp_pose + bx]
    je .n
    push si
    mov byte [sp_moved + bx], 1
    call .note
    pop si
.n:
    add si, byte 6
    jmp short .z
.r:
    ret
.note:
    push bx
    mov al, [sp_was + bx]       ; the lines that change writes any of the column's addresses in
    mov ah, [sp_pose + bx]
    mov [sp_was + bx], ah
    mov [sp_from], al
    mov si, [sp_block]
    mov es, [fd_blob + 2]
    shl bx, 1
    add si, [es:si + bx + SPB_FIN]
    mov bl, al
    shl bl, 1
    shl bl, 1
    add bl, ah
    cmp bl, SPF_NCHG * SPF_NCHG
    jb .known
    mov bl, SPF_NCHG * SPF_NCHG ; (from no one pose: all of them)
.known:
    xor bh, bh
    shl bx, 1
    shl bx, 1
%if SPF_CSIZE != 4
 %error "ffv_spfins steps the changes by shifts"
%endif
    mov cx, [es:si + bx + SPF_CHG + 2]
    mov al, cl
    xor ah, ah
    add ax, [es:si + SPF_CHG]   ; AX = the first
    mov cl, ch
    xor ch, ch
    mov dx, ax
    add dx, cx                  ; DX = the one past the last
    mov si, [es:si + bx + SPF_CHG + 4]
    add si, [sp_block]
    pop bx
    mov cx, [sp_t]              ; ...that the column has
    sub cx, ax
    jbe .t
    add ax, cx
    add si, cx
.t:
    cmp dx, [sp_b]
    jbe .b
    mov dx, [sp_b]
.b:
    mov cx, dx
    sub cx, ax
    jbe .r
    mov di, bx
    shl di, 1
    cmp byte [sp_pend + bx], 0
    je .new
    cmp ax, [sp_lo + di]
    jae .hi
.lo:
    mov [sp_lo + di], ax
.hi:
    cmp dx, [sp_hi + di]
    jbe .has
.last:
    mov [sp_hi + di], dx
.has:
    mov byte [sp_pend + bx], 1
    mov [sp_nf], bx
    mov byte [sp_fold + SPX_W], 0 ; (not looked up yet)
    mov bx, ax
.l:                             ; BX = the row
    cmp bx, [sp_oy]
    jb .new1
    cmp bx, [sp_oe]
    jb .ball
.new1:
    cmp bx, [ffv_o + B_Y]
    jb .clear
    mov ax, bx
    sub ax, [ffv_o + B_Y]
    cmp ax, [ffv_o + B_H]
    jb .ball
.clear:
    mov al, [es:si]
    mov di, bx
    and di, SP_N - 1
    or [di + sp_bare], al
.ln:
    inc si
    inc bx
    loop .l
    ret
.ball:
    push bx
    push cx
    push si
    push es
    call ffv_spball
    pop es
    pop si
    pop cx
    pop bx
    jmp short .ln
.new:
    mov [sp_lo + di], ax
    jmp short .last

; ffv_spball - A ROW THAT THE BALL IS OR WAS ON, BX, of flipper [sp_nf]'s, that has been in pose [sp_from]. What the ball's box keeps was
; given the new pose by its bands and the glass by its change, and neither need have all the addresses of the other: some have water
; yet, and which is not known. But what the flipper has bared is plate in either. So that is kept now, and all of the row's water
; is to be put down again ([sp_thin]), nothing kept. Those noted before are whole and stay so. Clobbers everything but DS
ffv_spball:
    mov [sp_r], bx
    cmp byte [sp_fold + SPX_W], 0
    jne .has
    mov bx, [sp_nf]
    mov al, [sp_from]
    mov di, sp_fold
    call ffv_sppose
    mov bx, [sp_nf]
    mov al, [sp_pose + bx]
    mov di, sp_fin
    call ffv_sppose
.has:
    mov di, sp_fold
    mov si, sp_fmo
    call ffv_spfm
    mov di, sp_fin
    mov si, sp_fm
    call ffv_spfm
    mov bl, [sp_r]
    xor bh, bh
    mov ch, [bx + sp_bare]
    mov al, ch
    not al
    mov [bx + sp_thin], al
    shl bx, 1
    mov dx, [bx + sp_px]
    shr dx, 1
    shr dx, 1
    mov cl, dl
    sub cl, [sp_fin + SPX_X]
    shr ch, cl                  ; CH = those that are noted
    mov si, SP_CELLS
    test byte [bx + sp_px], 3
    jnz .n5
    dec si
.n5:
    xor di, di                  ; DI = the cell, DX = its address across
    xor ah, ah
.c:
    mov al, [di + sp_fmo]
    not al
    and al, [di + sp_fm]
    shr ch, 1
    jnc .c1
    xor al, al
.c1:
    mov [di + sp_fm], al        ; (what is bared, and was not noted)
    or ah, al
    inc di
    cmp di, si
    jb .c
    or ah, ah
    jz .r
    push si
    push bx
    push dx
    call ffv_lmode
    mov ax, [sp_r]
    call ffv_spring
    mov [sp_g], di
    pop dx
    pop bx
    pop cx
    mov si, [bx + sp_at]
    mov es, [ffv_vseg]
    xor bx, bx
    mov ax, [sp_r]              ; (is it in the box's lines, as that is now?)
    sub ax, [ffv_o + B_Y]
    cmp ax, [ffv_o + B_H]
    sbb bp, bp                  ; BP = -1: it is
.k:
    mov al, [bx + sp_fm]
    or al, al
    jz .kn
    push si
    or bp, bp
    jz .glass
    mov di, dx
    sub di, [ffv_o + B_A]
    cmp di, [ffv_o + B_W]
    jae .glass
    add si, [ffv_sold]
    sub si, [ffv_og]
.glass:
    push dx
    mov dx, 3C5h
    out dx, al
    pop dx
    mov di, [sp_g]
    add di, bx
    es movsb
    pop si
.kn:
    inc si
    inc dx
    inc bx
    loop .k
    mov dx, 3C5h
    mov al, 0Fh
    out dx, al
    jmp ffv_spmode0
.r:
    ret

; ffv_spredo - flipper BX's (from SP_FIN0), CX rows at the most. [sp_pend] = 0: that was all. Clobbers everything but DS
ffv_spredo:
    mov di, bx
    shl di, 1
    mov ax, [sp_lo + di]
    mov dx, [sp_hi + di]
    cmp ax, [sp_t]
    jae .t
    mov ax, [sp_t]
.t:
    cmp dx, [sp_b]
    jbe .scan
    mov dx, [sp_b]
.scan:
    cmp ax, dx
    jae .none
    mov si, ax
    and si, SP_N - 1
    mov bh, [si + sp_bare]
    or bh, [si + sp_thin]
    mov bh, 0
    jnz .some
    inc ax
    jmp short .scan
.none:
    mov byte [sp_pend + bx], 0
    ret
.some:                          ; AX = the first; as many as may go, and stand in one piece in the tables
    sub dx, ax
    cmp cx, dx
    jbe .n
    mov cx, dx
.n:
    mov dx, SP_N
    sub dx, si
    cmp cx, dx
    jbe .cut
    mov cx, dx
.cut:
    sub [sp_back], cx
    mov dx, ax
    add dx, cx
    mov [sp_lo + di], dx
    push si
    push cx
    push bx
    call ffv_spbox
    pop bx
    push ax
    mov al, [sp_pose + bx]
    mov di, sp_fin
    call ffv_sppose
    mov byte [sp_f], 1
    pop ax
    call ffv_lmode
    mov word [sp_bits], sp_bare
    push ax
    call .round
    pop ax
    pop cx
    pop di
    push di
    push cx
    mov [sp_r], ax              ; ...and those that are the water's alone, if there are any
    mov [sp_n], cx
    lea si, [di + sp_thin]
    xor al, al
.t0:
    or al, [si]
    inc si
    loop .t0
    or al, al
    jz .gone
    mov word [sp_bits], sp_thin
    mov ax, [sp_r]
    call .round
.gone:
    pop cx
    pop di
    push ds
    pop es
    push di
    push cx
    xor al, al
    add di, sp_bare
    rep stosb
    pop cx
    pop di
    add di, sp_thin
    rep stosb
    jmp ffv_spmode0
.round:
    call ffv_spline
.go:                            ; those that go in one go: under each other by four cells at a time, or one by one
    mov byte [sp_in], 0
    mov byte [sp_cells], 0Fh
    call ffv_spseg
    jnc .whole
    inc byte [sp_in]            ; (one that lies in the box in part: and those under it, to the box's last)
    mov ax, [sp_by1]
    sub ax, [sp_r]
    cmp ax, [sp_n]
    jbe .in
    mov ax, [sp_n]
.in:
    mov [sp_k], ax
    xor bp, bp
.whole:
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    mov si, bx
    mov cx, [sp_k]
    mov ax, [bx + sp_px]
    test al, 3
    jnz .leans
.same:                          ; (as many as stand where the first does...)
    inc bx
    inc bx
    dec cx
    jz .four
    cmp ax, [bx + sp_px]
    je .same
.four:
    sub [sp_k], cx
    cmp byte [sp_in], 0
    jne .part
    call ffv_spmend4
    jmp short .next
.leans:                         ; (...or that lean)
    inc bx
    inc bx
    dec cx
    jz .lean
    test byte [bx + sp_px], 3
    jnz .leans
.lean:
    sub [sp_k], cx
    call ffv_spmend
.next:
    cmp word [sp_n], 0
    jne .go
    ret
.part:                          ; the cells of them that are on the glass, and then those that are in what the box keeps
    shr ax, 1
    shr ax, 1
    sub ax, [ffv_o + B_A]       ; AX = the first cell, from the box's
    mov bx, 0801h               ; BL = a bit a cell in it, from the top as they come
.c:
    cmp ax, [ffv_o + B_W]       ; (unsigned: before it, or behind it)
    rcl bl, 1                   ; (CF = 1: it is in it)
    inc ax
    dec bh
    cmp bh, 4
    ja .c
    mov cl, bl                  ; (the last one lowest: turned round)
    mov ax, 4
.t1:
    shr cl, 1
    rcl ah, 1
    dec al
    jnz .t1
    mov al, ah
    xor al, 0Fh
    mov [sp_cells], al
    push ax
    push word [sp_r]
    push word [sp_n]
    push word [sp_k]
    push word [sp_lof]
    push word [sp_line]
    call ffv_spmend4
    pop word [sp_line]
    pop word [sp_lof]
    pop word [sp_k]
    pop word [sp_n]
    pop word [sp_r]
    pop ax
    mov [sp_cells], ah
    mov bp, [sp_save]
    call ffv_spmend4
    jmp short .next

; ffv_spmend4 - ffv_spmend's, for rows under each other on whole addresses: the pixels first, then the plate through them and the
; water through them. A flipper that is told to move is told at once, and this is what it takes behind the ball: some 600 clocks a
; row and not five thousand
ffv_spmend4:
    mov [sp_d], bp
.chunk:
    mov ax, [sp_r]
    call ffv_spring
    mov [sp_g], di
    cmp cx, [sp_k]
    jbe .c1
    mov cx, [sp_k]
.c1:
    cmp cx, SP_MOST2
    jbe .c2
    mov cx, SP_MOST2
.c2:
    push word [sp_k]
    mov [sp_k], cx
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    push bx
    call ffv_spbuf
    pop bx
    push cx
    mov dx, [bx + sp_px]        ; (only the addresses that are noted: on the others the water stands)
    shr dx, 1
    shr dx, 1
    sub dl, [sp_fin + SPX_X]
    mov si, [sp_r]
    and si, SP_N - 1
    add si, [sp_bits]
    mov di, sp_buf
    mov ah, cl
    mov cl, dl
.m:
    lodsb
    shr al, cl
    and al, [sp_cells]
    cmp al, 0Fh                 ; (most of them)
    je .m9
%assign sp_i 0
%rep SP_CELLS - 1
    shr al, 1
    jc .m%[sp_i]
    mov byte [di + sp_i], 0
.m%[sp_i]:
 %assign sp_i sp_i + 1
%endrep
.m9:
    add di, byte SP_CELLS - 1
    dec ah
    jnz .m
    pop cx
    push cx
    mov si, [bx + sp_at]
    add si, [sp_d]
    push si
    cmp word [sp_bits], sp_bare
    jne .water                  ; (its plate is kept)
    mov di, [sp_g]
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov bx, sp_buf
.k:
    SP_THROUGH
    loop .k
.water:
    pop di
    pop cx
    call ffv_spbufw
    call ffv_spline1
    call ffv_spgo
    pop ax
    sub ax, [sp_k]
    mov [sp_k], ax
    jnz .chunk
    ret

; ffv_spmend - ffv_spfins' for those that lean, or lie in the ball's box in part ([sp_in]): of [sp_k] rows, BP beyond [sp_at], the addresses that are noted ([sp_bare])
; - there what the glass has is plate and flipper, whole - and no other. The plate that shows is kept, and the
; water goes on it. Write mode 1; clobbers everything but DS
ffv_spmend:
    mov [sp_d], bp
    mov word [sp_gn], 0
.row:
    push word [sp_k]
    dec word [sp_gn]            ; the row's place for the plate: under the last one's, as long as those go
    jg .g1
    mov ax, [sp_r]
    call ffv_spring
    mov [sp_g], di
    mov [sp_gn], cx
.g1:
    mov bp, [sp_d]
    call ffv_sprplace           ; DI = its place, BX = 5 x where in an address it begins, ES = VRAM
    mov [sp_s], bx
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1
    mov cx, [bx + sp_px]
    shr cx, 1
    shr cx, 1
    sub cl, [sp_fin + SPX_X]    ; CL = its first cell in the record's line
    mov bl, [sp_r]
    xor bh, bh
    add bx, [sp_bits]
    mov al, [bx]
    shr al, cl
    and al, 1Fh
    cmp word [sp_s], 0          ; (its fifth, if it has one)
    jne .five
    and al, 0Fh
.five:
    or al, al
    jz .next                    ; AL = those that are written
    mov ch, al
    mov dx, 0F00h               ; (DH: a row the pose is not on is all plate)
    mov ax, [sp_r]
    cmp ax, [sp_fin + SPX_E]
    jae .c
    sub ax, [sp_fin + SPX_Y]
    jb .c
    mul byte [sp_fin + SPX_S]
    add ax, [sp_fin + SPX_AT]
    mov [sp_fl], ax
    xor dx, dx
.c:
    shr ch, 1
    jnc .cn
    mov al, dh
    or al, al
    jnz .has
    mov bl, cl
    xor bh, bh
    shr bl, 1
    push es
    mov es, [fd_blob + 2]
    mov si, [sp_fl]
    mov al, [es:si + bx]
    pop es
    test cl, 1
    jz .lo
    shr al, 1
    shr al, 1
    shr al, 1
    shr al, 1
.lo:
    and al, 0Fh
    jz .cn
.has:
    push dx
    mov bl, dl
    xor bh, bh
    mov dx, 3C5h
    out dx, al
    push di
    cmp byte [sp_in], 0
    je .glass
    push ax
    mov al, cl                  ; (is this one in the box?)
    add al, [sp_fin + SPX_X]
    sub al, [ffv_o + B_A]
    cmp al, [ffv_o + B_W]
    pop ax
    jae .glass
    add di, [sp_save]
.glass:
    cmp word [sp_bits], sp_bare
    jne .kept
    mov si, di
    push di
    mov di, [sp_g]
    add di, bx
    es movsb
    pop di
.kept:
    mov si, [sp_line]
    add bx, [sp_s]
    and al, [bx + sp_em]
    out dx, al
    mov bl, [bx + sp_to]
    xor bh, bh
    add si, bx
    es movsb
    pop di
    pop dx
.cn:
    inc di
    inc cx
    inc dx
    or ch, ch
    jnz .c
.next:
    add word [sp_g], byte FFV_STRIDE
    mov word [sp_k], 1
    call ffv_spline1
    call ffv_spgo
    pop ax
    dec ax
    mov [sp_k], ax
    jz .end
    jmp .row
.end:
    mov dx, 3C5h
    mov al, 0Fh
    out dx, al
    ret

; -----------------------------------------------------------------------------
; ffv_sptile - THE TILE, a third of a plane at a time: [sp_tn] lines of all its planes are there. Clobbers
; everything but DS. -> AL = 0
; -----------------------------------------------------------------------------
ffv_sptile:
    cmp byte [sp_tn], 4 * SP_TROWS
    jb .piece
    ja .r
    inc byte [sp_tn]            ; (the last of them: where the plate's places are, and no flipper has written in it yet)
    push ds
    pop es
    mov di, sp_bare
    mov cx, SP_N
    xor ax, ax
    rep stosw                   ; (and [sp_thin])
    mov di, sp_pend
    mov cx, SP_NFIN
    rep stosb
    jmp ffv_spplaces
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
%if SP_TROWS % 3 || SP_CELLS != 5
 %error "ffv_sptile goes by thirds of a plane; ffv_sprow reckons five cells a row"
%endif

    align 2, db 0
sp_px:      times SP_N dw 0     ; where each row's first pixel stands across
sp_at:      times SP_N dw 0     ; ...and where on the glass that is
sp_ring:    dw 0                ; how many places for the plate there are...
sp_place:   times SP_PLACES dw 0 ; ...where
sp_under:   times SP_PLACES + 1 db 0 ; ...and how many go on from each, one under the other
sp_p0:      dw 0                ; ffv_spplan's rows
sp_p1:      dw 0
sp_x:       dw 0                ; the ball
sp_y:       dw 0
sp_left:    dw 0                ; PIT counts to the sync
sp_ax:      dw 0                ; where the last row stands
sp_t:       dw 0                ; its first line, and the one past its last
sp_b:       dw 0
sp_pit:     dw 0                ; where that was as it began
sp_t0:      dw 0                ; when the ball was let go: the module's clock
sp_block:   dw 0
sp_tile:    dw 0
sp_line:    dw 0                ; the tile's line at hand: where...
sp_lof:     dw 0                ; ...and its number
sp_r:       dw 0                ; the row, and how many more
sp_n:       dw 0
sp_k:       dw 0                ; those of a go
sp_s:       dw 0                ; where in an address a row begins
sp_g:       dw 0                ; its place for the plate
sp_frame:   dw 0                ; the picture the ball keeps...
sp_still:   db 0                ; ...for so many images yet
sp_must:    dw 0                ; the rows that have to go for want of a place for the next ones'
sp_run:     dw 0                ; the rows from the last one to under the ball
sp_h:       dw 0                ; the rows whose plate is kept ahead, from this one to under that,
sp_h1:      dw 0
sp_hl:      dw 0                ; ...and the address across they are kept from
sp_d:       dw 0                ; ffv_splean's BP
sp_gn:      dw 0                ; ...and how many have theirs under it
sp_fl:      dw 0                ; ...the pose's line
sp_by0:     dw 0                ; the ball's box, of those rows
sp_by1:     dw 0
sp_save:    dw 0
sp_zone:    times 3 * SP_NFIN + 1 dw 0
sp_fin:     times SPX_SIZE db 0 ; the flipper at hand
sp_ml:      db 0, 0Eh, 0Ch, 08h ; the pixels of a row's first cell, by where in an address it begins...
sp_mr:      db 0, 1, 3, 7       ; ...and of its fifth
sp_boxed:   db 0                ; some of a go are in the box; and, behind it,
sp_f:       db 0                ; some are by a flipper
sp_op:      db 0                ; SPO_*
sp_tl:      db 0                ; ffv_splean: the tile's lines that are left
sp_in:      db 0                ; the row at hand lies in the ball's box in part
sp_cells:   db 0                ; ffv_spmend4's cells, a bit each
sp_four:    db 0                ; 0: the rows at hand have four cells
sp_buf:     times 4 * SP_MOST2 db 0 ; ffv_spfins4
sp_fm:      times SP_CELLS db 0 ; a row's pixels that are not a flipper's, a byte a cell...
sp_pose:    times SP_NFIN db 0  ; the poses on the glass
sp_was:     times SP_NFIN db 0  ; ...and those the column stands behind
sp_bare:    times SP_N db 0     ; rows of the column that a flipper has written in: its record's addresses, a bit each
sp_thin:    times SP_N db 0     ; ...or whose water is to be put down again, their plate being kept
sp_bits:    dw 0                ; which of the two is at hand
sp_nf:      dw 0                ; the flipper that has moved, and the pose it was in
sp_from:    db 0
sp_oy:      dw 0                ; the ball's lines before this image
sp_oe:      dw 0
sp_fold:    times SPX_SIZE db 0 ; ...in the pose it was in
sp_fmo:     times SP_CELLS db 0
sp_lo:      times SP_NFIN dw 0  ; from and to where there are any, a flipper...
sp_hi:      times SP_NFIN dw 0
sp_back:    dw 0                ; the rows that may go yet in this image
sp_waits:   db 0                ; the images they have waited
sp_moved:   times SP_NFIN db 0  ; ...that has moved in this image
sp_pend:    times SP_NFIN db 0  ; ...that has some
sp_redo:    db 0                ; one has been written since
sp_on:      db 0                ; the ball is carried: FFSPV_UP, FFSPV_UPL
sp_up:      db 0                ; some of it stands
sp_tn:      db 0
