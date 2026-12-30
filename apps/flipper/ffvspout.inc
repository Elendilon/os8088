; =============================================================================
; os8088 - apps/flipper/ffvspout.inc - THE WHALE'S SPOUT (FLIPPER-SPEC 126.11): a column of
; water under a ball that is carried up, all the way from the pit. The VGA's module's alone.
;
; NOTHING OF IT IS DRAWN TWICE. An image draws the rows the ball has left since the last,
; and those stand; that the water RUNS is three palette entries that take turns (the
; table's groups FFOS_JET*). It grows before the ball is composed: what lies in the ball's box goes into the
; box's save area (ffv_sold), so the box's one copy after the sync has ball and water, and there
; is no moment with neither.
;
; THE PLATE UNDER IT is read off the glass as it grows, SP_CELLS addresses a row, into the help
; pages' room ([ffv_cov]), which a table with no cover has over while it is played; so the
; column goes down before help reads into it (FFHV_WET) and is there again behind it.
;
; IT PASSES BEHIND THE FLIPPERS. The table's file says of each pose which pixels are the
; flipper's where a column can be (tools/ffspout.py). A flipper that has changed pose has
; written its own addresses, plate and all: the water is put back on them behind it, and
; what plate it bared is read first ([SP_OK]: the pixels of the ring that are plate).
;
; WHEN THE BALL IS LET GO the column stands, and its foot comes up as fast as the played page's
; does: SP_RISE lines a refresh, from the pit.
;
; NEW: no ancestor (the played page's column, surf/play/play.src.html, is what it is like).
; =============================================================================
SP_CELLS    equ 5               ; addresses a row: 16 pixels from any one on
SP_WIDE     equ 16              ; its pixels across
SP_N        equ 256             ; rows of plate the ring has (a line's low byte is its row)
SP_MOST     equ 24              ; rows that go in one image...
SP_FEW      equ 6               ; ...and where a flipper is, or the ball: such a row costs four
SP_FOOT     equ 7               ; lines from the ball's middle to where the column stands under it
SP_BELOW    equ 24              ; lines under the view that it is kept for, as the view may come back
SP_RISE     equ 11              ; lines a refresh its foot comes up, let go
SP_WAIT     equ 40              ; rows under the view that may wait for an image with the time
SP_TIME     equ 7200 + 3500     ; ...PIT counts to the sync
SP_TROWS    equ 9               ; its tile: rows, and addresses across: the left edge by where
SP_TWIDE    equ 11              ; in an address it begins, three of water, the right edge by the same
SP_FIN0     equ 2               ; the flippers it can meet are 2 to 6
SP_NFIN     equ 5

; the table's block (tools/ffspout.py), behind the clips; its place is the word behind the loose
; pictures' records
SPB_TILE    equ 0               ; word: the tile's place in VRAM, 80 to a line
SPB_FIN     equ 2               ; a word a flipper, 2 up: its record from the block's first byte
SPB_PIX     equ SPB_FIN + 2 * SP_NFIN ; the tile, plane after plane
SPF_X       equ 0               ; a record: byte: its first address across, byte: addresses
SPF_W       equ 1
SPF_POSE    equ 2               ; ...then, a pose (three): word: its first line, byte: lines,
SPF_Y       equ 0               ; byte: bytes a line, word: where they are in the block. A line: a
SPF_H       equ 2               ; nibble an address, the lower first: the pixels that are NOT the
SPF_S       equ 3               ; flipper's
SPF_AT      equ 4
SPF_SIZE    equ 6
SPF_NPOSE   equ 3

; the room
SP_RING     equ ffv_cov         ; the plate: four planes of SP_N rows
SP_OK       equ SP_RING + 4 * SP_CELLS * SP_N ; a byte a cell: its pixels that are plate
SP_ROOM     equ SP_OK - ffv_cov + SP_CELLS * SP_N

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
    mov [sp_left], dx
    mov [sp_x], cx
    mov [sp_y], si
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
    cmp byte [sp_tn], 4 * SP_TROWS
    jb .new
    call ffv_spposes
    call ffv_spzones
    mov byte [sp_up], 1
    mov ax, [sp_x]
    mov [sp_ax], ax
    mov ax, [sp_y]
    add ax, 7
    mov [sp_t], ax
    mov [sp_b], ax
    mov [sp_pit], ax
    jmp short .on
.let:                           ; LET GO: its foot begins to come up
    mov ax, [ffv_now]
    mov [sp_t0], ax
    mov byte [sp_tn], 0         ; (the next hold makes the tile again)
.on:
    cmp byte [sp_up], 0
    je .r
    call ffv_spdry
    cmp byte [sp_on], 0
    je .r
    ; WHAT THE BALL'S BOX, AS IT IS ON THE GLASS, HAS ALL OF grows into what that keeps, so that the box's one copy
    ; has it with the ball. Else - it leans, in the bend - it comes behind the sync, under the box
    cmp byte [ffv_old], 0
    je .r
    mov ax, [sp_y]              ; (to the ball's middle, but not over the box)
    cmp ax, [ffv_o + B_Y]
    jae .g1
    mov ax, [ffv_o + B_Y]
.g1:
    mov bx, [sp_t]
    cmp ax, bx
    jae .r
    mov dx, [ffv_o + B_Y]
    add dx, [ffv_o + B_H]
    cmp bx, dx
    ja .r
    mov dx, [sp_x]
    call .in
    jne .r
    mov dx, [sp_ax]
    call .in
    jne .r
    call ffv_spgrow
.r:
    mov al, [sp_up]
    ret
.in:                            ; ZF = 1: a row about DX has all its cells in the box. Clobbers DX
    sub dx, SP_WIDE / 2
    shr dx, 1
    shr dx, 1
    sub dx, [ffv_o + B_A]
    js .i9
    add dx, byte SP_CELLS
    cmp [ffv_o + B_W], dx
    jl .i9
    cmp dl, dl
.i9:
    ret

; ffv_spafter - behind the ball's copies: the rows from the column to the ball's box; and the water behind the
; flippers that have changed. Clobbers everything but DS
ffv_spafter:
    cmp byte [sp_on], 0
    je .fins
    cmp byte [ffv_old], 0
    je .fins
    mov ax, [ffv_o + B_Y]
    add ax, [ffv_o + B_H]
    call ffv_spgrow
.fins:
    cmp byte [sp_redo], 0
    je .r
    jmp ffv_spfins
.r:
    ret

; ffv_spdry - ITS FOOT: what the view has left behind goes, and, when the ball is let go, what the
; time has it. Clobbers everything but DS
ffv_spdry:
    mov ax, [ffv_line]
    add ax, 200 + SP_BELOW
    mov bx, SP_WAIT
    cmp byte [sp_on], 0
    jne .have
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
    jbe .end
    cmp cx, bx
    ja .now
    cmp word [sp_left], SP_TIME ; (it can wait: the ball, the flippers and the colours cannot)
    jb .r
.now:
    cmp cx, SP_MOST
    jbe .few
    mov cx, SP_MOST
.few:
    mov ax, [sp_b]
    sub ax, cx
    call ffv_spbox              ; (where a flipper is, or the ball, a row costs four)
    cmp word [sp_boxed], 0
    je .most
    cmp cx, SP_FEW
    jbe .most
    mov cx, SP_FEW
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

; ffv_spgrow - up to line AX, that included: straight from where its top row stands to under the ball. Clobbers
; everything but DS
ffv_spgrow:
    mov cx, [sp_t]
    sub cx, ax
    ja .some
    ret
.some:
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
    jmp short .there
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
    mov ah, al
    xor al, al
    cwd
    idiv bx
    mov dx, ax                  ; DX = the step
    mov bp, 80h                 ; BP = how far from [sp_ax]
.x:
    dec di
    sub si, byte FFV_STRIDE
    add bp, dx
    mov ax, bp
    mov al, ah
    cbw
    add ax, [sp_ax]
    sub ax, SP_WIDE / 2
    mov bx, di
    xor bh, bh
    shl bx, 1
    mov [sp_px + bx], ax
    shr ax, 1
    shr ax, 1
    add ax, si
    mov [sp_at + bx], ax
    loop .x
    mov ax, [sp_px + bx]
    add ax, SP_WIDE / 2
    mov [sp_ax], ax
.there:
    pop cx
    mov ax, di                  ; AX = the first row, CX = how many
    mov [sp_t], ax
    ; falls into ffv_spwet

; ffv_spwet - rows AX on, CX of them: the plate under them kept, and the water. Clobbers everything but DS
ffv_spwet:
    call ffv_spbox
    call ffv_spline
    mov dx, 3CEh                ; (write mode 1 reads a plane as mode 0 does)
    mov ax, 4105h
    out dx, ax
.g:
    call ffv_spseg              ; those that go in one go...
    jc .row
    call ffv_spok0
    call ffv_spkeeps
    call ffv_spdraws
    jmp short .next
.row:                           ; ...or a row by itself
    call ffv_sprow
    mov al, [sp_all]
    push ax
    call ffv_sprwet
    pop ax
    call ffv_spok
    call ffv_spline1
.next:
    call ffv_spgo
    ja .g
.mode0:
    mov dx, 3CEh
    mov ax, 4005h
    out dx, ax
    ret

; ffv_spok0 - the rows of a go: all that is read of them is plate (ffv_spdraws says what is not, where a flipper is).
; Keeps BP
ffv_spok0:
    cmp byte [sp_anyf], 0       ; (none of those on its way is there to be won: nobody asks)
    je .r
    mov bl, [sp_r]
    xor bh, bh
    mov di, bx
    shl bx, 1
    shl bx, 1
    lea di, [bx + di + SP_OK]
    mov ax, [sp_k]
    mov cx, ax
    shl cx, 1
    shl cx, 1
    add cx, ax
    push ds
    pop es
    mov al, 0Fh
    rep stosb
.r:
    ret

; ffv_spdown - all of it off the glass, and it is still to be there: ffv_spraise. Clobbers everything
; but DS
ffv_spdown:
    mov ax, [sp_t]
.l:
    mov cx, [sp_b]
    sub cx, ax
    jbe .r
    cmp cx, SP_MOST
    jbe .n
    mov cx, SP_MOST
.n:
    push ax
    push cx
    call ffv_spback
    pop cx
    pop ax
    add ax, cx
    jmp short .l
.r:
    ret
ffv_spraise:
    cmp byte [sp_up], 0
    je .r
    call ffv_spposes
    mov byte [sp_redo], 0
    mov ax, [sp_t]
    mov cx, [sp_b]
    sub cx, ax
    ja ffv_spwet
.r:
    ret

; ffv_spok - of row ffv_sprow has: its cells AL have been read, and these of their pixels are plate. Clobbers
; AX, BX, DI
ffv_spok:
    mov di, [sp_g]
    xor bx, bx
.c:
    shr al, 1
    jnc .n
    mov ah, [bx + sp_fm]
    mov [di + SP_OK], ah
.n:
    inc di
    inc bx
    cmp bl, SP_CELLS
    jb .c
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
    ret

; ffv_spgo - past the rows of a go. The flags: "above" when there are more.
; Clobbers AX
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

; ffv_sprow - ROW [sp_r] BY ITSELF, as ffv_spbox has what is about: [sp_a] its place on the glass, [sp_g] in the
; ring, [sp_s]; [sp_all] its cells, a bit each, [sp_ib] those in the ball's box, [sp_full] those with no pixel
; of a flipper's, [sp_part] those with some, [sp_fm] the pixels of each that are not. Clobbers everything but DS
ffv_sprow:
    mov ax, [sp_r]
    mov bl, al
    xor bh, bh
    mov cx, bx
    shl bx, 1
    mov dx, [sp_px + bx]
    mov si, [sp_at + bx]
    mov [sp_a], si
    shl bx, 1
    add bx, cx
    mov [sp_g], bx
    mov bx, dx
    and bx, byte 3
    mov [sp_s], bx
    mov cx, 001Fh               ; CL = all, CH = those in the box
    jnz .n
    mov cl, 0Fh
.n:
    shr dx, 1
    shr dx, 1                   ; DX = its first address across
    cmp byte [sp_boxed], 0
    je .nobox
    cmp ax, [sp_by0]
    jb .nobox
    cmp ax, [sp_by1]
    jae .nobox
    mov si, [ffv_o + B_A]
    sub si, dx                  ; from which cell...
    mov di, si
    add di, [ffv_o + B_W]       ; ...to which
    jle .nobox
    cmp si, byte SP_CELLS
    jge .nobox
    cmp di, byte SP_CELLS
    jle .x1
    mov di, SP_CELLS
.x1:
    mov ch, [di + .low]
    or si, si
    jle .x2
    xor ch, [si + .low]
.x2:
    and ch, cl
.nobox:
    mov [sp_all], cx            ; (and [sp_ib])
    mov ch, 0
    mov [sp_full], cx           ; (and [sp_part])
    cmp byte [sp_f], ch
    jne .fin
.plain:
    mov ax, 0F0Fh
    mov [sp_fm], ax
    mov [sp_fm + 2], ax
    mov [sp_fm + 4], al
    ret
.fin:                           ; A FLIPPER'S PIXELS
    mov ax, [sp_r]
    cmp ax, [sp_fe]
    jae .plain
    sub ax, [sp_fy]
    jb .plain
    mul byte [sp_fs]
    add ax, [sp_fat]
    mov si, ax                  ; ES:SI = its line's
    mov es, [fd_blob + 2]
    mov bl, [sp_r]              ; (DX went with the MUL)
    xor bh, bh
    shl bx, 1
    mov dx, [sp_px + bx]
    shr dx, 1
    shr dx, 1
    sub dl, [sp_fx]             ; DL = the cell in the record's line
    xor di, di
    mov ch, 1                   ; CH = its bit, CL = those that are full, DH = in part
    mov cl, 0
    mov dh, 0
.c:
    mov al, 0Fh
    cmp dl, [sp_fw]
    jae .has
    mov bl, dl
    xor bh, bh
    shr bl, 1
    mov al, [es:si + bx]
    jnc .lo
    shr al, 1
    shr al, 1
    shr al, 1
    shr al, 1
.lo:
    and al, 0Fh
.has:
    mov [di + sp_fm], al
    cmp al, 0Fh
    je .full
    or al, al
    jz .cn
    or dh, ch
    jmp short .cn
.full:
    or cl, ch
.cn:
    shl ch, 1
    inc dx
    inc di
    cmp di, byte SP_CELLS
    jb .c
    mov ch, dh
    mov al, [sp_all]
    mov ah, al
    and cx, ax
    mov [sp_full], cx
    ret
.low:       db 0, 1, 3, 7, 0Fh, 1Fh ; so many cells from the first

; ffv_sprwet, ffv_sprback - the row that ffv_sprow has, its cells AL (a bit each): kept and wet; the plate
; again. Write modes 1 and 0. Clobber everything but DS
ffv_sprwet:
    mov [sp_want], al
    mov word [sp_do], ffv_spkeepr ; (what is under a flipper is read too: it is no plate, and [SP_OK] says so)
    call ffv_spboth
    ; falls into ffv_sprdraw
ffv_sprdraw:                    ; ([sp_want]) the water alone
    mov word [sp_do], ffv_spdrawr
    mov si, ffv_spdrawp
    jmp short ffv_spfull
ffv_sprback:
    mov [sp_want], al
    mov word [sp_do], ffv_spbackr
    mov si, ffv_spbackp
ffv_spfull:
    mov al, [sp_want]
    mov ah, al
    and al, [sp_full]
    and ah, [sp_part]
    push ax
    push si
    call ffv_spboth
    pop si
    pop ax
    xor bx, bx                  ; ...then those in part, one by one: BX = the cell
.p:
    shr ah, 1
    jnc .pn
    push ax
    push bx
    push si
    mov cl, bl                  ; DI = its place
    mov di, [sp_a]
    add di, bx
    mov al, [sp_ib]
    inc cx
    shr al, cl
    jnc .glass
    add di, [sp_save]
.glass:
    mov es, [ffv_vseg]
    call si
    pop si
    pop bx
    pop ax
.pn:
    inc bx
    or ah, ah
    jnz .p
    ret

; ffv_spboth - cells AL: [sp_do] for each run of them that is in the ball's box, then for those on the glass.
; Clobbers everything but DS
ffv_spboth:
    mov ah, al
    and al, [sp_ib]
    xor ah, al
    mov bp, [sp_save]
    push ax
    call .runs
    pop ax
    mov al, ah
    xor bp, bp
.runs:
    or al, al
    jz .r
    xor cx, cx                  ; CL = the first of a run, CH = how many
.f:
    shr al, 1
    jc .s
    inc cx
    jmp short .f
.s:
    mov ch, 1
.n:
    shr al, 1
    jnc .go
    inc ch
    jmp short .n
.go:
    push ax
    push cx
    push bp
    mov bl, cl                  ; SI = its place there, DI = in the ring's plane 0, BX = 2 x how many
    xor bh, bh
    mov si, [sp_a]
    add si, bx
    add si, bp
    mov di, [sp_g]
    lea di, [bx + di + SP_RING]
    mov bl, ch
    shl bx, 1
    call [sp_do]
    pop bp
    pop cx
    pop ax
    or al, al
    jz .r
    add cl, ch
    inc cx
    jmp short .f
.r:
    ret

; what is done with a run of a row's cells (ffv_spboth's registers)
ffv_spkeepr:
    mov dx, 3CEh
    mov ax, 0004h               ; (the plane that is read)
    push ds
    pop es
    mov bx, [bx + .tab - 2]
    push ds
    mov ds, [ffv_vseg]
    call bx
    pop ds
    ret
.tab:       dw sp_k1, sp_k2, sp_k3, sp_k4, sp_k5
ffv_spbackr:
    xchg si, di
    mov dx, 3C5h                ; (the sequencer stands at its map mask)
    mov al, 1
    mov es, [ffv_vseg]
    call [bx + .tab - 2]
    mov al, 0Fh
    out dx, al
    ret
.tab:       dw sp_b1, sp_b2, sp_b3, sp_b4, sp_b5
%macro SP_MOVS 1
 %rep %1 / 2
    movsw
 %endrep
 %rep %1 & 1
    movsb
 %endrep
%endmacro
%assign sp_i 1
%rep SP_CELLS
sp_k%[sp_i]:
 %rep 4
    out dx, ax
    SP_MOVS sp_i
    sub si, byte sp_i
    add di, SP_CELLS * SP_N - sp_i
    inc ah
 %endrep
    ret
sp_b%[sp_i]:
 %rep 4
    out dx, al
    SP_MOVS sp_i
    sub di, byte sp_i
    add si, SP_CELLS * SP_N - sp_i
    shl al, 1
 %endrep
    ret
 %assign sp_i sp_i + 1
%endrep

ffv_spdrawr:                    ; CL = the run's first cell, CH = how many
    mov di, si
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov bx, [sp_s]
    or cl, cl
    jnz .mid
    mov al, [sp_ml + bx]        ; its left edge
    out dx, al
    mov si, [sp_line]
    add si, bx
    es movsb
    mov al, 0Fh
    out dx, al
    inc cx
    dec ch
    jz .r
.mid:
    mov al, 3                   ; AL = the cell its right edge is in
    or bl, bl
    jz .m1
    inc ax
.m1:
    mov si, [sp_line]
    mov ah, cl
    add si, byte 3              ; (cell 1's is the fifth of the tile's)
    push cx
    xor ch, ch
    add si, cx
    pop cx
.m:
    cmp ah, al
    jae .right
    es movsb
    inc ah
    dec ch
    jnz .m
.r:
    ret
.right:
    mov al, [sp_mr + bx]
    out dx, al
    mov si, [sp_line]
    lea si, [bx + si + 7]
    es movsb
    mov al, 0Fh
    out dx, al
    ret
sp_ml:      db 0Fh, 0Eh, 0Ch, 08h ; the pixels of a row's first cell, by where in an address it begins...
sp_mr:      db 0Fh, 1, 3, 7     ; ...and of its last: its fifth, or, from an address's first pixel on, its fourth

; ...and with one cell that has some of a flipper's: BX = it, DI = its place, ES = VRAM
ffv_spdrawp:
    mov al, [bx + sp_fm]
    mov si, [sp_line]
    mov cx, [sp_s]
    or bl, bl
    jnz .n0
    add si, cx
    mov bx, cx
    and al, [sp_ml + bx]
    jmp short .put
.n0:
    mov ah, 3
    jcxz .n1
    inc ah
.n1:
    cmp bl, ah
    je .last
    lea si, [bx + si + 3]
    jmp short .put
.last:
    mov bx, cx
    and al, [sp_mr + bx]
    lea si, [bx + si + 7]
.put:
    mov dx, 3C5h
    out dx, al
    es movsb
    mov al, 0Fh
    out dx, al
    ret
ffv_spbackp:
    mov ah, [bx + sp_fm]
    add bx, [sp_g]
    add bx, SP_RING
    mov dx, 3C5h
    mov al, 1
.p:
    shr ah, 1
    jnc .n
    out dx, al
    mov cl, [bx]
    mov [es:di], cl
.n:
    add bx, SP_CELLS * SP_N
    shl al, 1
    or ah, ah
    jnz .p
    mov al, 0Fh
    out dx, al
    ret

; ffv_spbox - what of the rows AX on, CX of them, meets the ball's box on the glass, and which flipper's
; pixels: [sp_boxed] with [sp_by0], [sp_by1], [sp_save]; [sp_f] with [sp_fy] and what follows. Keeps AX, CX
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
    mov di, sp_zone             ; the lines that each flipper on its way can have pixels in
.z:
    mov bx, [di]
    or bx, bx
    js .r
    cmp bx, dx
    jae .n
    cmp ax, [di + 2]
    jae .n
    mov bx, [di + 4]            ; one of them has: the pose that is on the glass
    push ax
    mov al, [sp_pose + bx]
    cmp al, SPF_NPOSE
    jae .no
    mov ah, SPF_SIZE
    mul ah
    mov si, [sp_block]
    mov es, [fd_blob + 2]
    shl bx, 1
    mov bx, [es:si + SPB_FIN + bx]
    add bx, si
    mov cx, [es:bx + SPF_X]     ; (and SPF_W)
    mov [sp_fx], cx
    add bx, ax
    mov cx, [es:bx + SPF_POSE + SPF_Y]
    mov [sp_fy], cx
    mov al, [es:bx + SPF_POSE + SPF_H]
    xor ah, ah
    add cx, ax
    mov [sp_fe], cx
    mov al, [es:bx + SPF_POSE + SPF_S]
    mov [sp_fs], al
    add si, [es:bx + SPF_POSE + SPF_AT]
    mov [sp_fat], si
    pop ax
    cmp dx, [sp_fy]
    jbe .r
    cmp ax, cx
    jae .r
    inc byte [sp_f]
    jmp short .r
.no:
    pop ax
.n:
    add di, byte 6
    jmp short .z
.r:
    pop cx
    pop ax
    ret

; ffv_spzones - [sp_zone] = of the flippers that a column on this side can meet, the lines any pose of theirs is on
; and which it is, three words each; then 0FFFFh. Clobbers all but DS
ffv_spzones:
    mov es, [fd_blob + 2]
    mov si, [sp_block]
    mov di, sp_zone
    xor bx, bx
    mov [sp_anyf], bl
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
    cmp byte [sp_pose + bx], SPF_NPOSE
    jae .on
    mov byte [sp_anyf], 1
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
; [sp_k] ROWS from [sp_r] on, BP beyond [sp_at] each. Keep BP; clobber everything else but DS
; -----------------------------------------------------------------------------
ffv_spkeeps:                    ; ...the plate, into the ring
    call .at
    mov dx, 3CEh
    mov ax, 0004h               ; (the plane that is read)
    push ds
    pop es
    push ds
    mov ds, [ffv_vseg]
    call .same
    jne .p
    mov si, [es:bx]             ; ALL AT ONE PLACE ACROSS, as most are
    add si, bp
    mov bx, FFV_STRIDE - SP_CELLS
.q:
    out dx, ax
    push cx
    push si
    push di
.s:
    movsw
    movsw
    movsb
    add si, bx
    loop .s
    pop di
    pop si
    pop cx
    add di, SP_CELLS * SP_N
    inc ah
    cmp ah, 4
    jb .q
    pop ds
    ret
.p:
    out dx, ax
    push bx
    push cx
    push di
.r:
    mov si, [es:bx]
    add si, bp
    movsw
    movsw
    movsb
    inc bx
    inc bx
    loop .r
    pop di
    pop cx
    pop bx
    add di, SP_CELLS * SP_N
    inc ah
    cmp ah, 4
    jb .p
    pop ds
    ret
.at:                            ; BX = where the first is in [sp_at], DI = in the ring, CX = how many
    mov bl, [sp_r]
    xor bh, bh
    mov di, bx
    shl bx, 1
    shl bx, 1
    lea di, [bx + di + SP_RING]
    shr bx, 1
    add bx, sp_at
    mov cx, [sp_k]
    push bx                     ; (its first row's place across against its last one's)
    mov si, bx
    add si, cx
    add si, cx
    mov si, [si + sp_px - sp_at - 2]
    sub si, [bx + sp_px - sp_at]
    mov [sp_lean], si
    pop bx
    ret
.same:                          ; ZF = 1: they do not lean. ES = ours
    cmp word [es:sp_lean], 0
    ret

ffv_spbacks:                    ; ...the plate again
    call ffv_spkeeps.at
    mov si, di
    mov es, [ffv_vseg]
    mov dx, 3C5h
    mov al, 1
    cmp word [sp_lean], 0
    jne .p
    mov di, [bx]
    add di, bp
    mov bx, FFV_STRIDE - SP_CELLS
.q:
    out dx, al
    push cx
    push si
    push di
.s:
    movsw
    movsw
    movsb
    add di, bx
    loop .s
    pop di
    pop si
    pop cx
    add si, SP_CELLS * SP_N
    shl al, 1
    cmp al, 16
    jb .q
    mov al, 0Fh
    out dx, al
    ret
.p:
    out dx, al
    push bx
    push cx
    push si
.r:
    mov di, [bx]
    add di, bp
    movsw
    movsw
    movsb
    inc bx
    inc bx
    loop .r
    pop si
    pop cx
    pop bx
    add si, SP_CELLS * SP_N
    shl al, 1
    cmp al, 16
    jb .p
    mov al, 0Fh
    out dx, al
    ret

ffv_spdraws:                    ; ...the water: its left edge, its middle, its right edge. Write mode 1. ([sp_line]
    mov es, [ffv_vseg]          ; goes with them)
    mov bl, [sp_r]
    xor bh, bh
    shl bx, 1                   ; BX = 2 x the ring's row
    mov cx, [sp_k]
    mov dx, 3C5h
    cmp byte [sp_f], 0
    jne .mixed
    cmp word [sp_lean], 0       ; (ffv_spkeeps was asked first)
    jne .row
    jmp ffv_spstrip
.row:
    mov si, [bx + sp_px]
    and si, byte 3
    mov al, [si + sp_ml]
    mov ah, [si + sp_mr]
    mov di, [bx + sp_at]
    add di, bp
    out dx, al
    add si, [sp_line]
    es movsb
    mov al, 0Fh
    out dx, al
    push si
    mov si, [sp_line]
    add si, byte 4
    es movsw
    cmp ah, al
    je .four
    es movsb
    pop si
    mov al, ah
    out dx, al
    add si, byte 6
    es movsb
    mov al, 0Fh
    out dx, al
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
.four:                          ; (from an address's first on: its right edge is in the fourth)
    inc si
    es movsb
    pop si
    jmp short .next
.mixed:                         ; A FLIPPER IS BY THEM: a row of its lines goes a cell at a time
    push cx
    mov ax, [sp_r]
    push ax
.x:
    mov cx, 1
    mov ax, [sp_r]
    sub ax, [sp_fy]
    jb .x1
    mov si, [sp_r]
    cmp si, [sp_fe]
    jae .x1
    call .fin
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
.fin:                           ; (AX = its line in the pose's)
    mul byte [sp_fs]
    add ax, [sp_fat]
    mov si, ax
    mov cx, [bx + sp_px]
    mov ax, cx
    and al, 3
    mov [sp_s], al
    shr cx, 1
    shr cx, 1
    sub cl, [sp_fx]             ; CL = the cell in the record's line
    mov di, [bx + sp_at]
    add di, bp                  ; DI = its place
    mov dx, bx
    shl dx, 1
    shr bx, 1
    add bx, dx                  ; (5 x the ring's row)
    add bx, SP_OK
    mov ch, 0                   ; CH = the cell
    push bp
.c:
    mov al, 0Fh
    cmp cl, [sp_fw]
    jae .has
    push es
    push bx
    mov es, [fd_blob + 2]
    mov bl, cl
    xor bh, bh
    shr bl, 1
    mov al, [es:si + bx]
    pop bx
    pop es
    jnc .lo
    shr al, 1
    shr al, 1
    shr al, 1
    shr al, 1
.lo:
    and al, 0Fh
.has:
    mov [bx], al                ; (these of its pixels are plate)
    or al, al
    jz .cn
    push bx
    push si
    mov bl, ch
    mov si, [sp_s]
    call ffv_spedge
    mov dx, 3C5h
    out dx, al
    es movsb
    dec di
    pop si
    pop bx
.cn:
    inc di
    inc bx
    inc cl
    inc ch
    cmp ch, SP_CELLS
    jb .c
    pop bp
    mov al, 0Fh
    mov dx, 3C5h
    out dx, al
    push word [sp_k]
    mov word [sp_k], 1
    call ffv_spline1
    pop word [sp_k]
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
    mov si, [sp_line]
    mov cx, SP_TROWS
    sub cx, [sp_lof]
.piece:
    cmp cx, bp
    jbe .p1
    mov cx, bp
.p1:
    mov bx, [sp_s]
    mov dx, 3C5h
    push si
    push di
    mov al, [sp_ml + bx]
    out dx, al
    add si, bx
    call .strip
    mov al, 0Fh
    out dx, al
    pop di
    pop si
    push si
    push di
    inc di
    add si, byte 4
    push cx
    mov ax, FFV_STRIDE - 3
    or bx, bx
    jz .four
.m:
    es movsb
    es movsb
    es movsb
    add si, ax
    add di, ax
    loop .m
    pop cx
    pop di
    pop si
    push si
    push di
    mov al, [sp_mr + bx]
    out dx, al
    lea si, [bx + si + 7]
    add di, byte 4
    call .strip
    mov al, 0Fh
    out dx, al
.p2:
    pop di
    pop si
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
.four:                          ; (from an address's first on: its right edge is in the fourth)
    es movsb
    es movsb
    inc si
    es movsb
    add si, byte FFV_STRIDE - 4
    add di, ax
    loop .four
    pop cx
    jmp short .p2
.strip:                         ; a cell a row, CX rows
    push cx
    mov ax, FFV_STRIDE - 1
.s:
    es movsb
    add si, ax
    add di, ax
    loop .s
    pop cx
    ret
.r:
    pop bp
    jmp ffv_spline1

; ffv_spedge - cell BL of a row that begins SI pixels into an address, AL = its pixels: AL = those the column is
; on, SI = its place in the tile. Clobbers AH, BX
ffv_spedge:
    xor bh, bh
    or bl, bl
    jnz .n0
    and al, [si + sp_ml]
    jmp short .at
.n0:
    mov ah, 3
    or si, si
    jz .n1
    inc ah
.n1:
    cmp bl, ah
    ja .none
    je .last
    lea si, [bx + 3]
    jmp short .at
.none:                          ; (it has no fifth)
    mov al, 0
    jmp short .at
.last:
    and al, [si + sp_mr]
    add si, byte 7
.at:
    add si, [sp_line]
    ret

; ffv_spback - rows AX on, CX of them: the plate again, but where a flipper is. Write mode 0, as it is
; found. Clobbers everything but DS
ffv_spback:
    call ffv_spbox
.g:
    call ffv_spseg
    jc .row
    cmp byte [sp_f], 0
    je .whole
    mov ax, [sp_fy]             ; (not over the flipper's first line; and of its lines one by one)
    sub ax, [sp_r]
    ja .to
    mov ax, [sp_r]
    cmp ax, [sp_fe]
    jae .whole
    mov word [sp_k], 1
    jmp short .row
.to:
    cmp [sp_k], ax
    jbe .whole
    mov [sp_k], ax
.whole:
    call ffv_spbacks
    jmp short .next
.row:
    call ffv_sprow
    mov al, [sp_all]
    call ffv_sprback
.next:
    call ffv_spgo
    ja .g
    ret

; -----------------------------------------------------------------------------
; THE FLIPPERS. ffv_sppone - flipper BX is written on the glass in pose DL, and had pose AL (ffv_pone):
; noted, while any of the column stands. Clobbers nothing
; -----------------------------------------------------------------------------
ffv_sppone:
    cmp byte [sp_up], 0
    je .r
    cmp bx, SP_FIN0
    jb .r
    cmp bx, SP_FIN0 + SP_NFIN
    jae .r
    push cx
    mov cl, bl
    mov ch, 1
    shl ch, cl
    or [sp_redo], ch
    mov [sp_pose - SP_FIN0 + bx], dl
    pop cx
.r:
    ret

; ffv_spposes - [sp_pose] = the poses that are on the glass. Clobbers AX, BX
ffv_spposes:
    mov bx, SP_NFIN - 1
.f:
    mov al, [ffv_shown + SP_FIN0 + bx]
    cmp al, 0FFh
    jne .p
    mov al, [ffv_pose + SP_FIN0 + bx]
.p:
    mov [sp_pose + bx], al
    dec bx
    jns .f
    ret

; ffv_spfins - the flippers of [sp_redo] have written their addresses, plate and pose: of the rows of
; the column that any pose of theirs is on, the plate that is bared is kept, and the water put
; back. Clobbers everything but DS
ffv_spfins:
    cmp byte [sp_anyf], 0       ; ONE THAT WAS NOT THERE IS WON, and shows: all that was read so far is plate
    jne .any
    inc byte [sp_anyf]
    push ds
    pop es
    mov di, SP_OK
    mov cx, SP_CELLS * SP_N / 2
    mov ax, 0F0Fh
    rep stosw
.any:
    mov di, sp_zone
.z:
    mov ax, [di]
    or ax, ax
    js .end
    mov cl, [di + 4]
    mov bl, 1 << SP_FIN0
    shl bl, cl
    test [sp_redo], bl
    jz .n
    mov dx, [di + 2]
    cmp ax, [sp_t]              ; (what the column has of them)
    jae .t
    mov ax, [sp_t]
.t:
    cmp dx, [sp_b]
    jbe .b
    mov dx, [sp_b]
.b:
    sub dx, ax
    jbe .n
    push di
    mov cx, dx
.go:                            ; AX = the first, CX = how many
    push ax
    push cx
    cmp cx, SP_MOST
    jbe .g1
    mov cx, SP_MOST
.g1:
    push cx
    call .some
    pop dx
    pop cx
    pop ax
    add ax, dx
    sub cx, dx
    jnz .go
    pop di
.n:
    add di, byte 6
    jmp short .z
.end:
    mov byte [sp_redo], 0
    ret
.some:
    call ffv_spbox
    call ffv_spline
    mov dx, 3CEh
    mov ax, 4105h
    out dx, ax
.row:
    call ffv_sprow
    mov al, [sp_all]
    mov [sp_want], al
    xor bx, bx                  ; the pixels of each cell that are plate and were not
.c:
    mov di, [sp_g]
    mov al, [bx + di + SP_OK]
    not al
    and al, [bx + sp_fm]
    jz .cn
    mov cl, bl
    inc cx
    mov ah, [sp_all]
    shr ah, cl
    jnc .cn
    or [bx + di + SP_OK], al
    push bx
    lea si, [bx + di + SP_RING]
    mov di, [sp_a]
    add di, bx
    mov ah, [sp_ib]
    shr ah, cl
    jnc .glass
    add di, [sp_save]
.glass:
    mov es, [ffv_vseg]
    mov cl, al
    mov dx, 3CEh
    mov ax, 0004h
.cp:
    shr cl, 1
    jnc .cq
    out dx, ax
    mov ch, [es:di]
    mov [si], ch
.cq:
    add si, SP_CELLS * SP_N
    inc ah
    or cl, cl
    jnz .cp
    pop bx
.cn:
    inc bx
    cmp bl, SP_CELLS
    jb .c
    call ffv_sprdraw
    mov word [sp_k], 1
    call ffv_spline1
    call ffv_spgo
    ja .row
    jmp ffv_spwet.mode0

; -----------------------------------------------------------------------------
; ffv_sptile - THE TILE, a third of a plane at a time: [sp_tn] lines of all its planes are there. Clobbers
; everything but DS. -> AL = 0
; -----------------------------------------------------------------------------
ffv_sptile:
    cmp byte [sp_tn], 4 * SP_TROWS
    jae .r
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
    add si, byte SPB_PIX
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
sp_a:       dw 0                ; a row's place on the glass,
sp_g:       dw 0                ; ...in a plane of the ring,
sp_do:      dw 0                ; ...and what is done with a run of its cells
sp_lean:    dw 0                ; from the first of a go's rows to its last, pixels across
sp_k:       dw 0                ; those of a go
sp_s:       dw 0                ; where in an address a row begins
sp_by0:     dw 0                ; the ball's box, of those rows
sp_by1:     dw 0
sp_save:    dw 0
sp_fy:      dw 0                ; the flipper in them: its pose's lines, where they are
sp_fe:      dw 0
sp_fat:     dw 0
sp_zone:    times 3 * SP_NFIN + 1 dw 0
sp_boxed:   db 0                ; some of a go are in the box; and, behind it,
sp_f:       db 0                ; some are by a flipper
sp_fx:      db 0                ; its first address, and, behind it, how many
sp_fw:      db 0
sp_fs:      db 0                ; ...bytes a line
sp_all:     db 0                ; A ROW, a bit a cell: all it has; behind it,
sp_ib:      db 0                ; those in the ball's box;
sp_full:    db 0                ; those with nothing of a flipper's; behind it,
sp_part:    db 0                ; those with some of it
sp_want:    db 0                ; those to do
sp_fm:      times 6 db 0        ; ...and the pixels of each that are not a flipper's
sp_pose:    times SP_NFIN db 0  ; the poses on the glass
sp_anyf:    db 0                ; one of the flippers on its way is there
sp_redo:    db 0                ; a bit a flipper that has been written since
sp_on:      db 0                ; the ball is carried: FFSPV_UP, FFSPV_UPL
sp_up:      db 0                ; some of it stands
sp_tn:      db 0
