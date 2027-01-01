; =============================================================================
; os8088 - apps/flipper/ffloose.inc - LOOSE SPRITES (FLIPPER-SPEC 81): a thing
; with holes that may be anywhere, UNDER the ball - 640K's bug, a card, a part
; or a chip in the air, and the captive ball. Included by ffvga.asm and
; ff6845.inc; a table that has none says so (FFBK_LOOSE) and costs a compare.
;
; A SLOT is one such thing, and it is shown by the machinery every sprite is:
; its picture is COMPOSED IN A CELL - the table under it, the thing over that -
; and the cell is then a sprite's one picture, owed to the glass and paid after
; the sync with the rest. So the ball over it, a view that moves and a box half
; out of the view are what they are for a flipper, and nothing is written twice.
; Two sprites a slot: the SECOND is where it is now; the FIRST, when a move is
; too far for one cell to hold both places, puts the plate back where it was.
; THE VGA keeps the plate under a slot's thing (two places in turn: the last one
; may still be owed), for its picture is the glass. THE CGA AND THE HERCULES
; have the picture, and NO LOOSE THING IS EVER IN IT: a cell is made from it, the
; plate goes back from it, and what else is read from it - a row the view gains,
; the ball's box - has the thing laid over from its cell (ffv_lrow, ffv_lover).
; Their first build put the thing into the picture and took it out again: 45k
; clocks an image of the captive ball's flight on a Hercules, where this is 20k.
; Not ported from anywhere; the cell is FLIPPER-SPEC 24's union.
; =============================================================================
%define LB_A 0                  ; a box, as the VGA's B_*: byte across, line,
%define LB_Y 2                  ; bytes, lines
%define LB_W 4
%define LB_H 6
LS_BOX      equ 0               ; a slot's state: where its thing is...
LS_ON       equ 8               ; byte: it is there
LS_SV       equ 9               ; byte: the VGA, which place keeps the plate; else its picture's
                                ; FFLP_SOLID and _RIGHT
LS_PIC      equ 10              ; words: as it was asked for
LS_X        equ 12
LS_LN       equ 14
LS_CB       equ 16              ; (the small cards) the cell's box...
LS_AT       equ 24              ; ...where in it the thing's own box begins...
LS_OB       equ 26              ; ...and the box the first sprite puts back
%ifdef FFLO_VGA
LS_SIZE     equ LS_CB
%else
LS_SIZE     equ 34
%endif
FFLO_MAXW   equ 4               ; the small cards: words a line of a picture has

; ffv_linit - the chunk's loose sprites, all away. Clobbers AX, BX, CX, SI, DI
%ifmacro FFV_ONCE 0
    FFV_ONCE
%endif
ffv_linit:
    mov word [ffv_lot], 0
    mov word [ffv_lfst], 0FFFFh
    mov byte [ffv_lon], 0
%ifdef FFLO_VGA
    mov word [ffv_lown1], 0FFFFh
%else
    mov word [ffv_ll2], 0FFFFh
    mov word [ffv_lnum], 0
%endif
    mov bx, [ffv_fj + FFJ_FLS]
    or bx, bx
    jz .r
    mov bx, [ffv_fj + bx + FFBK_LOOSE]
    or bx, bx
    jz .r
    add bx, ffv_fj
    mov [ffv_lot], bx
    mov ax, [bx + FFLO_FIRST]
    mov [ffv_lfst], ax
    mov [ffv_llast], ax
%ifdef FFLO_VGA
%endif
%ifndef FFLO_VGA
    mov al, [bx + FFLO_NSLOT]
    xor ah, ah
    shl ax, 1
    mov [ffv_lnum], ax
%endif
    push es
    push ds
    pop es
    mov di, ffv_ls
    mov cx, FFLO_MAX * LS_SIZE / 2
    xor ax, ax
    rep stosw
    pop es
.r:
    ret
%ifmacro FFV_STAY 0
    FFV_STAY
%endif

; -----------------------------------------------------------------------------
; ffv_lask - FFV_LOOSE's arguments (AL, DX, CX, SI: ffabi.inc) kept, and its
; slot found: [ffv_lsp] its first sprite, [ffv_ltb] its places, [ffv_lsl] and SI
; its state. CF = 1: this table has no such slot. Clobbers AX, BX, DX, DI
; -----------------------------------------------------------------------------
ffv_lask:
    mov bx, [ffv_lot]
    or bx, bx
    jz .no
    cmp al, [bx + FFLO_NSLOT]
    jae .no
    mov [ffv_lpic], dx
    mov [ffv_lx], cx
    mov [ffv_lline], si
    xor ah, ah
    mov si, ax
    shl ax, 1
    add ax, [bx + FFLO_FIRST]
    mov [ffv_lsp], ax
    mov ax, si
    mov dl, LS_SIZE
    shl si, 1
    shl si, 1
    shl si, 1
    lea di, [bx + si + FFLO_SLOTS]
    mov [ffv_ltb], di
    mul dl
    add ax, ffv_ls
    mov si, ax
    mov [ffv_lsl], si
    clc
    ret
.no:
    stc
    ret

; ffv_lnew - what was asked for is what is there: the slot's state from
; [ffv_ln] and the arguments. Clobbers AX, SI, DI, ES
ffv_lnew:
    push ds
    pop es
    mov di, [ffv_lsl]
    cmp byte [di + LS_ON], 0
    jne .k
    inc byte [ffv_lon]
.k:
    mov si, ffv_ln
    movsw
    movsw
    movsw
    movsw
    mov byte [di + LS_ON - 8], 1
    mov ax, [ffv_lpic]
    mov [di + LS_PIC - 8], ax
    mov ax, [ffv_lx]
    mov [di + LS_X - 8], ax
    mov ax, [ffv_lline]
    mov [di + LS_LN - 8], ax
    ret

; ffv_lunion - [ffv_lb] = the slot's box and the new one's ([ffv_ln]) in one; CF
; = 1: they do not meet, or the cell does not hold it, and it is the new alone.
; Clobbers everything but DS
ffv_lunion:
    call ffv_lalone
%ifdef FFLO_VGA
    mov si, [ffv_lsl]
%else
    call ffv_lwas
%endif
    mov di, ffv_lb
    mov bx, [ffv_ltb]
    mov cl, [bx + FFLS_CW]
    call .axis
    jc .ur
    inc si
    inc si
    inc di
    inc di
    mov cl, [bx + FFLS_CH]
    call .axis
    jnc .r
.ur:
    call ffv_lalone
    stc
.r:
    ret
.axis:                          ; one axis: the box at DI joined to that at SI,
    xor ch, ch                  ; CX = the most
    mov ax, [si]
    mov dx, ax
    add dx, [si + LB_W]
    mov bp, [di]
    add bp, [di + LB_W]         ; BP = the new one's end
%ifdef FFLO_VGA
    cmp byte [ffv_lone], 0      ; (one that has one place for the plate: with what is between them)
    jne .a0
%endif
    cmp ax, bp
    jae .no
    cmp [di], dx
    jae .no
.a0:
    cmp ax, [di]
    jbe .a1
    mov ax, [di]
.a1:
    cmp dx, bp
    jae .a2
    mov dx, bp
.a2:
    sub dx, ax
    cmp cx, dx
    jb .no
    mov [di], ax
    mov [di + LB_W], dx
    clc
    ret
.no:
    stc
    ret

; ffv_lalone - [ffv_lb] = the new box alone. ES = DS; clobbers SI, DI
ffv_lalone:
    push ds
    pop es
    mov si, ffv_ln
    mov di, ffv_lb
    movsw
    movsw
    movsw
    movsw
    ret

; ffv_linter - where the box at SI meets the cell's, [ffv_lb]: AX, DX = its
; first byte and line, BX, BP = bytes and lines. CF = 1: it does not
ffv_linter:
    mov ax, [si + LB_A]
    mov bx, ax
    add bx, [si + LB_W]
    cmp ax, [ffv_lb + LB_A]
    jae .1
    mov ax, [ffv_lb + LB_A]
.1:
    mov dx, [ffv_lb + LB_A]
    add dx, [ffv_lb + LB_W]
    cmp bx, dx
    jbe .2
    mov bx, dx
.2:
    sub bx, ax
    jbe .no
    mov dx, [si + LB_Y]
    mov bp, dx
    add bp, [si + LB_H]
    cmp dx, [ffv_lb + LB_Y]
    jae .3
    mov dx, [ffv_lb + LB_Y]
.3:
    push ax
    mov ax, [ffv_lb + LB_Y]
    add ax, [ffv_lb + LB_H]
    cmp bp, ax
    jbe .4
    mov bp, ax
.4:
    pop ax
    sub bp, dx
    jbe .no
    clc
    ret
.no:
    stc
    ret

; ffv_lgeo - [ffv_ln]: the box of picture [ffv_lpic] at [ffv_lx], [ffv_lline];
; [ffv_lsh] = its shift, [ffv_lrec] = its record. Clobbers AX-DX, SI, ES
ffv_lgeo:
    mov ax, [ffv_lpic]
    cmp ax, FFLX_BALL
    jae .ball
    mov si, ax
    shl si, 1
    add si, ax
    shl si, 1
%if FFLP_SIZE != 6
 %error "ffv_lgeo: a picture's record is six bytes"
%endif
    mov bx, [ffv_lot]
    add si, [bx + FFLO_PICS]
    add si, ffv_fj
    mov [ffv_lrec], si
    mov bx, [si + FFLP_W]       ; (and FFLP_H)
    mov al, [si + FFLP_HY]
    cbw
    mov dx, ax
    mov al, [si + FFLP_HX]
    cbw
    jmp short .have
.ball:
%ifdef FFLO_VGA
    mov es, [ffv_bseg]
    mov bx, FFV_RH * 256 + 4
%else
    mov es, [ffv_ball0]
    mov bx, FV_RH * 256 + FV_SPB
%endif
    xor dh, dh
    mov dl, [es:FFB_RHY]
    xor ah, ah
    mov al, [es:FFB_RHX]
.have:                          ; BL, BH its bytes and lines, AX, DX its place in it
%ifndef FFLO_VGA
    mov [ffv_lsol], bl
    and bl, ~(FFLP_SOLID | FFLP_RIGHT)
%endif
    neg dx
    add dx, [ffv_lline]
    mov [ffv_ln + LB_Y], dx
    neg ax
    add ax, [ffv_lx]
%ifdef FFLO_VGA
    or bl, bl                   ; (IN PARTS: it stands on whole addresses, the nearest)
    jns .plain
    and bl, ~(FFLP_PARTS | FFLP_THERE | FFLP_LIT)
    inc ax
    inc ax
    and al, ~3
.plain:
%endif
    mov cx, ax
    and cl, 3
    mov [ffv_lsh], cl
    shr ax, 1
    shr ax, 1
    mov [ffv_ln + LB_A], ax
%ifdef FFLO_VGA
    or cl, cl
    jz .w0
    inc bl                      ; (a shifted picture spills into one more)
.w0:
%endif
    mov al, bl
    xor ah, ah
    mov [ffv_ln + LB_W], ax
    mov al, bh
    mov [ffv_ln + LB_H], ax
    ret

%ifdef FFLO_VGA
; =============================================================================
; THE VGA: the cells are VRAM beside the compose buffer, 80 addresses to a line,
; and every copy is the latches'
; =============================================================================
; -----------------------------------------------------------------------------
; ffv_loose - FFV_LOOSE. IN TWO IMAGES when it is asked so (FLIPPER-SPEC 120.18): with FFLO_HALF
; the cell is made, the table alone, and no more; the next asking, FFLO_REST, keeps the plate, draws
; and owes it. Between them any other asking drops the half, and nothing may change
; what is under it. -> AL = 1: the half that was asked for is done; 2: NOTHING WAS DONE, for of the
; slots that share a cell another one's thing lies where this is to be: each keeps the plate under
; its own, and what the later of two kept is no plate; 3: it is away, for its cell does not hold where
; it was and where it is to be. Clobbers everything but DS
;
; WHAT STANDS IN ONE PLACE AND CHANGES (FLIPPER-SPEC 126.3) is a slot that keeps nothing: its two
; places are 0. Its cell is the table under it with the picture over that, whole, and when the glass
; has it there is nothing to give back. By halves it is drawn a part an asking, and AL = 4 says that
; there are more. A slot of these with A CELL OF ITS OWN keeps its picture there, so it needs no
; copy of the glass and no turn at the others' cell, and what lies over it is made again on it.
; -----------------------------------------------------------------------------
ffv_loose:
    test al, FFLO_REST
    jnz .second
    mov [ffv_lhalf], al
    and al, ~FFLO_HALF
    mov byte [ffv_lheld], 0
    mov bx, [ffv_lown1]         ; (the one of its own cell, owed out of the view: the glass is read
    cmp bx, byte -1             ; below. It is never asked for in one image with another)
    je .a
    cmp byte [ffv_po + bx], 0
    je .a
    push ax
    push cx
    push dx
    push si
    call ffv_lmode
    call ffv_pone
    pop si
    pop dx
    pop cx
    pop ax
.a:
    call .ask
    mov al, [ffv_lheld]
    ret
.second:
    test byte [ffv_lhalf], FFLO_REST
    mov byte [ffv_lhalf], 0
    mov al, 0
    jz .r1
    call ffv_lmode
    mov di, [ffv_ltb]
    cmp word [di + FFLS_S0], 0
    jne .rest
    call ffv_lpart              ; (one part of a box)
    call ffv_ldone              ; (it keeps the flags)
    mov al, 1
    jc .r1
    mov byte [ffv_lhalf], FFLO_REST
    mov al, 4
    ret
.rest:
    call ..@ffv_t_lkeep0
    mov al, 1
.r1:
    ret
.ask:
    call ffv_lask
    jnc .go
.r0:
    ret
.go:
    cmp word [ffv_lpic], 0FFh
    jne .new
.gone:
    mov si, [ffv_lsl]
    cmp byte [si + LS_ON], 0
    je .q                       ; (from .new, which has set the latches' mode: not out with it. What was
                                ; written next as it found it - a piece of the cast, a run of the
                                ; flippers' store - was the latches' four pixels all over)
    call ffv_lown               ; (what it still owed is paid)
    call .off                   ; AWAY: the plate back
    mov si, [ffv_lsl]
    mov byte [si + LS_ON], 0
    dec byte [ffv_lon]
.q:
    jmp ffv_ldone
.new:
    mov di, [ffv_ltb]
    cmp word [di + FFLS_S0], 0
    jne .cells
    mov bx, [ffv_lot]           ; (a cell of its own: another than the first slot's)
    mov ax, [bx + FFLO_SLOTS + FFLS_C]
    cmp ax, [di + FFLS_C]
    je .cells
    jmp .own
.cells:
    call ffv_lready
    call ffv_lgeo               ; [ffv_ln] = its box now
    mov ax, [ffv_ln + LB_A]     ; (one that is not whole on the table is not there)
    cmp ax, 80
    jae .gone
    add ax, [ffv_ln + LB_W]
    cmp ax, 80
    ja .gone
    mov ax, [ffv_ln + LB_Y]     ; (nor over its top or its foot: the spray under a ball in the last lines
    or ax, ax                   ; of the deep was written ten lines past the table, into the compose
    js .gone                    ; buffer and the cells)
    add ax, [ffv_ln + LB_H]
    cmp ax, [..@ffv_atl]
    ja .gone
    mov di, [ffv_ltb]
    mov ax, [di + FFLS_S0]
    cmp ax, [di + FFLS_S1]
    mov byte [ffv_lone], 0
    jne .free
    inc byte [ffv_lone]
    call ffv_lalone
    mov si, ffv_ls
.m:
    cmp si, [ffv_lsl]
    je .mn
    cmp byte [si + LS_ON], 0
    je .mn
    call ffv_linter
    jc .mn
.held:
    mov byte [ffv_lheld], 2
    mov byte [ffv_lhalf], 0
    jmp ffv_ldone
.mn:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .m
    mov bx, [ffv_nfl]           ; NOR OVER A FLIPPER THAT IS TO CHANGE: the glass has it as it was, and that is
.fl:                            ; what it would keep
    dec bx
    js .free
    cmp byte [ffv_po + bx], 0
    je .fl
    push bx
    shl bx, 1
    mov si, [ffv_recp + bx]     ; (its record begins as a box does: ffv_ldrop)
    call ffv_linter
    pop bx
    jc .fl
    jmp short .held
.free:
    call ffv_lunion
    mov si, [ffv_lsl]
    jc .was                     ; (apart: the new box alone - nothing there yet?)
    cmp byte [si + LS_ON], 0
    jne .cell
    call ffv_lalone
    jmp short .cell
.was:                           ; BOTH places in one cell, when they meet...
    cmp byte [si + LS_ON], 0
    je .cell
    cmp byte [ffv_lone], 0      ; (A SLOT WITH ONE PLACE FOR THE PLATE: that is still to be paid
    je .was1                    ; from. It goes, and is there at its next asking)
    mov byte [ffv_lheld], 3
    mov byte [ffv_lhalf], 0
    jmp .gone
.was1:
    call .off                   ; ...or the plate back over the old one
.cell:
..@ffv_t_lcell0:
    call ffv_lcell              ; the cell: the table, without ball or thing
    mov di, [ffv_ltb]
    cmp word [di + FFLS_S0], 0
    je .box
    test byte [ffv_lhalf], FFLO_HALF
    jz ..@ffv_t_lkeep0
    or byte [ffv_lhalf], FFLO_REST
    mov byte [ffv_lheld], 1
    jmp ffv_ldone
.box:                           ; ONE THAT KEEPS NOTHING: its parts from the first
    call ffv_lparts
    test byte [ffv_lhalf], FFLO_HALF
    jz .all
    or byte [ffv_lhalf], FFLO_REST
    mov byte [ffv_lheld], 1
    jmp ffv_ldone
.all:
    call ffv_lpart
    jnc .all
    jmp ffv_ldone
.own:                           ; ...IN ITS OWN CELL, which has it as the glass will
    call ffv_lgeo
    call ffv_lalone
    call ffv_lmode
    mov ax, [ffv_lsp]
    inc ax
    cmp [ffv_lown1], ax
    je .own1
    mov [ffv_lown1], ax         ; (the first time: off the glass, with nothing over it but the ball)
    call ffv_lcell
.own1:
    call ffv_lparts
.o2:
    call ffv_lpart
    jnc .o2
    mov ax, [ffv_lk]            ; WHAT LIES OVER IT keeps another plate now, and is made again on that: owed
    mov [ffv_lat1], ax          ; behind it, so it goes down behind it, in the same image
    mov cx, FFLO_MAX
.over:
    push cx
    mov al, FFLO_MAX
    sub al, cl
    mov dl, LS_SIZE
    mov bl, al
    mul dl
    add ax, ffv_ls
    mov si, ax
    cmp byte [si + LS_ON], 0
    je .on
    call ffv_linter
    jc .on
    push ax                     ; (the meeting's first address and line, BX by BP)
    push dx
    push bx
    push bp
    mov bx, si                  ; (its slot is LS_SIZE bytes a slot in)
    sub bx, ffv_ls
%if LS_SIZE != 16
 %error "ffv_loose .over reckons a slot's number by a shift"
%endif
    shr bx, 1
    shr bx, 1
    shr bx, 1
    shr bx, 1
    xchg ax, bx
    mov dx, [si + LS_PIC]
    mov cx, [si + LS_X]
    mov si, [si + LS_LN]
    call ffv_lask
    call ffv_lmode
    call ffv_lsave              ; AX = its place for the plate
    pop bp
    pop bx
    pop dx
    pop cx                      ; CX, DX = the meeting's address and line
    push bx
    push cx
    push dx
    mov si, [ffv_lsl]
    call ffv_lat                ; AX = where that is in what it keeps...
    mov di, ax
    pop dx
    pop cx
    mov si, ffv_lb
    mov ax, [ffv_lat1]
    push di
    call ffv_lat                ; ...and in the cell
    pop di
    mov si, ax
    pop bx
    call ffv_lcopy
    push word [ffv_lb]          ; (the box all of them are asked of)
    push word [ffv_lb + 2]
    push word [ffv_lb + 4]
    push word [ffv_lb + 6]
    call .cells
    pop word [ffv_lb + 6]
    pop word [ffv_lb + 4]
    pop word [ffv_lb + 2]
    pop word [ffv_lb]
.on:
    pop cx
    dec cx
    jz .o9
    jmp .over
.o9:
    jmp ffv_ldone
..@ffv_t_lkeep0:
    mov si, [ffv_lsl]
    xor byte [si + LS_SV], 1
    call ffv_lkeep              ; the plate under it kept
..@ffv_t_ldraw0:
    call ffv_ldraw              ; ...and the thing
..@ffv_t_lowes0:
    mov si, ffv_lb
    mov di, [ffv_ltb]
    mov ax, [di + FFLS_C]
    mov bx, [ffv_lsp]
    inc bx
    call ffv_lowes
    call ffv_lnew
    jmp ffv_ldone
.off:                           ; the first sprite: the old box, as kept
    mov si, [ffv_lsl]
    call ffv_lsave
    mov bx, [ffv_lsp]
    jmp ffv_lowes

; ffv_lsave - AX = where the slot at [ffv_lsl] keeps the plate now. Clobbers
; DI
ffv_lsave:
    mov di, [ffv_lsl]
    mov al, [di + LS_SV]
    xor ah, ah
    shl ax, 1
    add ax, [ffv_ltb]
    mov di, ax
    mov ax, [di + FFLS_S0]
    ret

; ffv_lat - AX = a place's first address, SI = its box, and DX, CX a line and an
; address on the glass: AX = where that is in it. Clobbers BX, DX
ffv_lat:
    push ax
    mov ax, dx
    sub ax, [si + LB_Y]
    call ffv_mul80
    add ax, cx
    sub ax, [si + LB_A]
    pop dx
    add ax, dx
    ret

; ffv_lready - what the slot's sprites still owe is paid: only one the view does
; not hold can (the rest went after the last sync), so nobody sees it. SLOTS THAT
; SHARE A CELL (their two places for the plate are one: FFLS_S0) pay the slot's that
; had it last, for it is about to be written over. Leaves write mode 1
ffv_lready:
    call ffv_lown
    mov di, [ffv_ltb]
    mov ax, [di + FFLS_S0]
    cmp ax, [di + FFLS_S1]
    jne ffv_lown.r
    mov bx, [ffv_lsp]
    xchg bx, [ffv_llast]
    jmp short ffv_lown.two
; ...its own alone: for one that goes, which wants no cell. Another's is paid with its image
ffv_lown:
    call ffv_lmode
    mov bx, [ffv_lsp]
.two:
    call .p
    inc bx
.p:
    cmp byte [ffv_po + bx], 0
    je .r
    jmp ffv_pone
.r:
    ret

; ffv_lstale - loose sprite BX's cell is on the glass, and where the thing is not it is
; GROUND THAT WAS KEPT: where that is a display's, the display's rows may have been
; written since, and what they were came back with it (FLIPPER-SPEC 105.8: two dots of
; a bar for as long as the page stood). So those rows are owed again, but for what the
; thing itself lies over: that is asked for when it leaves. A thing by no display is
; four compares. Preserves BX
ffv_lstale:
    push bx
    mov ax, bx
    shl bx, 1
    mov si, [ffv_recp + bx]     ; SI = its record
    mov dx, [si + FFJF_Y]       ; the cell, out to whole dots of a display: [ffv_lsr] =
    mov cx, dx                  ; from and past, across and down. Its lines first:
    and dl, ~1
    mov [ffv_lsr + 4], dx
    add cx, [si + FFJF_H]
    inc cx
    and cl, ~1
    mov [ffv_lsr + 6], cx
    mov bx, [ffv_dxy + 2]       ; BY NEITHER DISPLAY'S LINES, as nearly every cell is: out.
    cmp cx, bx                  ; (This is behind the sync, the ball's box still to
    jbe .o1                     ; come: 0.8k clocks of looking were spent on it)
    add bx, FV_DLINES
    cmp dx, bx
    jb .by
.o1:
    mov bx, [ffv_dxy + 6]
    cmp cx, bx
    jbe .out
    add bx, FV_DLINES
    cmp dx, bx
    jae .out
.by:
    mov dx, [si + FFJF_X]
    and dl, ~1
    mov [ffv_lsr], dx
    mov dx, [si + FFJF_X]
    add dx, [si + FFJF_W]
    inc dx
    and dl, ~1
    mov [ffv_lsr + 2], dx
    sub ax, [ffv_lfst]
    shr ax, 1
    mov ah, LS_SIZE
    mul ah
    add ax, ffv_ls
    mov si, ax                  ; SI = the slot
    xor di, di
.d:
    call .disp
    add di, 4
    cmp di, 8
    jb .d
.out:
..@ffv_t_lstale1:
    pop bx
    ret
.disp:                          ; the display at DI of the two: its rows and bytes that
    mov ax, [ffv_dxy + di]      ; the cell has: AX, BX from and past, CX, DX down
    mov bx, ax
    add bx, 32
    mov cx, [ffv_dxy + di + 2]
    mov dx, cx
    add dx, FV_DLINES
    cmp ax, [ffv_lsr]
    jae .x0
    mov ax, [ffv_lsr]
.x0:
    cmp bx, [ffv_lsr + 2]
    jbe .x1
    mov bx, [ffv_lsr + 2]
.x1:
    cmp cx, [ffv_lsr + 4]
    jae .y0
    mov cx, [ffv_lsr + 4]
.y0:
    cmp dx, [ffv_lsr + 6]
    jbe .y1
    mov dx, [ffv_lsr + 6]
.y1:
    cmp ax, bx
    jae .r
    cmp cx, dx
    jae .r
.row:                           ; a dot row at a time (there are few)
    push ax
    push bx
    cmp byte [si + LS_ON], 0
    je .m
    mov bp, [si + LB_Y]         ; is the thing on it?
    cmp cx, bp
    jb .m
    add bp, [si + LB_H]
    cmp cx, bp
    jae .m
    mov bp, [si + LB_A]         ; then as far as it, or from behind it on
    cmp bp, ax
    jbe .right
    and bp, ~1
    cmp bx, bp
    jbe .m
    mov bx, bp
    jmp short .m
.right:
    add bp, [si + LB_W]
    inc bp
    and bp, ~1
    cmp ax, bp
    jae .m
    mov ax, bp
.m:
    cmp ax, bx
    jae .n
    push cx
    push dx
    push di
    sub ax, [ffv_dxy + di]      ; a canvas byte is two addresses, a row two lines
    sub bx, [ffv_dxy + di]
    sub cx, [ffv_dxy + di + 2]
    shr ax, 1
    shr bx, 1
    shr cx, 1
    mov dh, cl
    mov dl, al
    mov cl, bl
    dec cx
    mov ch, 1
    call fd_mark
    pop di
    pop dx
    pop cx
.n:
    pop bx
    pop ax
    inc cx
    inc cx
    cmp cx, dx
    jb .row
.r:
    ret

%ifdef FD_LATCH
; ffv_dunder - the other display's rows that a loose thing's box lies on: AX = the first x 2, DX = the last x 2, and
; 2; none, AX = 0FFFFh. Clobbers BX, CX, SI, DI
ffv_dunder:
    mov bl, [ffv_dcur]
    xor bl, 1
    xor bh, bh
    shl bx, 1
    shl bx, 1
.at:                            ; (BX = 4 x a display)
    mov ax, 0FFFFh
    xor dx, dx
    cmp byte [ffv_lon], 0
    je .r
    mov si, ffv_ls
.s:
    cmp byte [si + LS_ON], 0
    je .n
    mov cx, [si + LB_A]         ; (by its addresses it is beside it)
    mov di, [ffv_dxy + bx]
    add di, 32
    cmp cx, di
    jae .n
    add cx, [si + LB_W]
    cmp cx, [ffv_dxy + bx]
    jbe .n
    mov cx, [si + LB_Y]
    mov di, cx
    add di, [si + LB_H]         ; CX, DI = its lines, from and past, on the display
    sub di, [ffv_dxy + bx + 2]
    jbe .n
    sub cx, [ffv_dxy + bx + 2]
    jns .y
    xor cx, cx
.y:
    cmp cx, FV_DLINES
    jae .n
    and cl, ~1
    inc di
    cmp cx, ax                  ; (a dot row is two lines)
    jae .a
    mov ax, cx
.a:
    cmp di, dx
    jbe .n
    mov dx, di
.n:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .s
.r:
    ret
%endif

; ffv_ldone - write mode 0 again, all four planes
ffv_ldone:
    mov dx, 3CEh
    mov ax, 4005h
    out dx, ax
    mov dx, 3C4h
    mov ax, 0F02h
    out dx, ax
    ret

; ffv_lcell - the cell = the glass at [ffv_lb], the ball's own pixels put back
; under it and then the thing's. WHERE THE THING STANDS THE GLASS IS NOT READ,
; when the cell holds the whole of its box: what it keeps goes in, and what is
; beside that box comes off the glass (FLIPPER-SPEC 89)
ffv_lcell:
    mov ax, [ffv_lb + LB_Y]
    call ffv_mul80
    add ax, [ffv_lb + LB_A]
    mov [ffv_lk], ax            ; (the cell's first address on the glass)
    mov si, [ffv_lsl]
    cmp byte [si + LS_ON], 0
    je .whole
    mov cx, [si + LB_A]         ; the thing's box in the cell's: from CX, line
    sub cx, [ffv_lb + LB_A]     ; BX, to DX and AX
    jb .whole
    mov dx, cx
    add dx, [si + LB_W]
    cmp dx, [ffv_lb + LB_W]
    ja .whole
    mov bx, [si + LB_Y]
    sub bx, [ffv_lb + LB_Y]
    jb .whole
    mov ax, bx
    add ax, [si + LB_H]
    cmp ax, [ffv_lb + LB_H]
    jbe .round
.whole:
    mov si, [ffv_lk]
    mov di, [ffv_ltb]
    mov di, [di + FFLS_C]
    mov bx, [ffv_lb + LB_W]
    mov bp, [ffv_lb + LB_H]
    call ffv_lcopy
    call .ball
    mov si, [ffv_lsl]
    cmp byte [si + LS_ON], 0
    je .sr
    call ffv_lsave
    mov si, [ffv_lsl]
    jmp .paste
.sr:
    ret
.round:
    mov [ffv_lin], cx
    mov [ffv_lin + 2], bx
    mov [ffv_lin + 4], dx
    mov [ffv_lin + 6], ax
    mov bp, bx
    or bp, bp                   ; above it, the cell wide
    jz .r1
    xor ax, ax
    mov bx, [ffv_lb + LB_W]
    call .strip
.r1:
    mov bx, [ffv_lin + 6]       ; below it
    mov bp, [ffv_lb + LB_H]
    sub bp, bx
    jz .r2
    shl bx, 1
    mov ax, [ffv_r80 + bx]
    mov bx, [ffv_lb + LB_W]
    call .strip
.r2:
    mov bx, [ffv_lin + 2]       ; its own first line in the cell
    mov bp, [ffv_lin + 6]
    sub bp, bx
    shl bx, 1
    mov ax, [ffv_r80 + bx]
    mov [ffv_lin + 2], ax
    mov bx, [ffv_lin]           ; left of it
    or bx, bx
    jz .r3
    push bp
    call .strip
    pop bp
.r3:
    mov ax, [ffv_lin + 4]       ; right of it
    mov bx, [ffv_lb + LB_W]
    sub bx, ax
    jz .r4
    add ax, [ffv_lin + 2]
    call .strip
.r4:
    call .ball
    call ffv_lsave              ; and what it keeps, whole
    mov si, ax
    mov di, [ffv_ltb]
    mov di, [di + FFLS_C]
    add di, [ffv_lin]
    add di, [ffv_lin + 2]
    mov bx, [ffv_lsl]
    mov bp, [bx + LB_H]
    mov bx, [bx + LB_W]
    jmp ffv_lcopy
.strip:                         ; BX addresses by BP lines from AX in the cell
    mov si, ax
    add si, [ffv_lk]
    mov di, [ffv_ltb]
    mov di, [di + FFLS_C]
    add di, ax
    jmp ffv_lcopy
.ball:
    cmp byte [ffv_old], 0
    je .sr
    mov si, ffv_o
    mov ax, [ffv_sold]
.paste:                         ; the box at SI, kept at AX, over the cell
    mov [ffv_lk], ax
    push si
    call ffv_linter
    pop si
    jc .r
    mov cx, ax
    push bx
    push dx
    mov ax, [ffv_lk]
    call ffv_lat
    pop dx
    push ax
    mov di, [ffv_ltb]
    mov ax, [di + FFLS_C]
    mov si, ffv_lb
    call ffv_lat
    mov di, ax
    pop si
    pop bx
    jmp ffv_lcopy
.r:
    ret

; ffv_lkeep - the cell's part under the thing, kept; [ffv_lk] = where in the
; cell that is
ffv_lkeep:
    mov bx, [ffv_ln + LB_Y]
    sub bx, [ffv_lb + LB_Y]
    shl bx, 1
    mov ax, [ffv_r80 + bx]
    add ax, [ffv_ln + LB_A]
    sub ax, [ffv_lb + LB_A]
    mov di, [ffv_ltb]
    add ax, [di + FFLS_C]
    mov [ffv_lk], ax
    push ax
    call ffv_lsave
    mov di, ax
    pop si
    mov bx, [ffv_ln + LB_W]
    mov bp, [ffv_ln + LB_H]
    jmp ffv_lcopy

; ffv_ldraw - the picture into the cell: THE BALL'S OWN BLIT
ffv_ldraw:
    mov al, [ffv_lsh]
    mov [ffv_nsh], al
    mov es, [ffv_bseg]
    mov ax, [ffv_lpic]
    sub ax, FFLX_BALL
    jb .pic
    mul word [es:FFBV_RLEN]     ; a roll frame: the shared runs, its data
    add ax, [es:FFBV_ROLL]
    mov [ffv_fdat], ax
    mov ax, [es:FFBV_RUNS]
    mov [ffv_frun], ax
    mov ax, [ffv_lk]
    mov [ffv_cpos], ax
    jmp ffv_planes
.pic:
    push word [ffv_bseg]
    mov si, [ffv_lrec]
    call ffv_lseg
    mov bx, si
    mov [ffv_bseg], es
    mov si, [si + FFLP_DATA]
    test byte [bx + FFLP_W], FFLP_PARTS
    jnz .parts
    mov ax, [es:si]
    mov [ffv_frun], ax
    mov ax, [es:si + 2]
    mov [ffv_fdat], ax
    mov ax, [ffv_lk]
    mov [ffv_cpos], ax
    call ffv_planes
.drawn:
    pop word [ffv_bseg]
    ret
.parts:                         ; ITS PARTS, one over the other
    call ffv_ldone              ; (what is code is 5k clocks a diver, a stream was 14k)
.part:
    mov bp, [es:si]
    cmp bp, byte -1
    je .drawn
    add bp, [ffv_lk]
    push es
    push si
    call ffv_lrun
    pop si
    pop es
    add si, byte 4
    jmp short .part

; ffv_lseg - ES = the segment the picture of record SI has its parts in. Preserves the rest
ffv_lseg:
    mov es, [ffv_dseg]
    test byte [si + FFLP_W], FFLP_THERE | FFLP_LIT
    jz .r
    mov es, [ffv_mseg]
    test byte [si + FFLP_W], FFLP_LIT
    jz .r
    mov es, [ffv_cseg]
    test byte [si + FFLP_W], FFLP_THERE
    jz .r
    mov es, [fd_blob + 2]
.r:
    ret

; ffv_lrun - the part of a picture whose entry is at ES:SI, to BP: code of its own, which takes two clocks for
; a stream's five. Clobbers everything but DS
ffv_lrun:
    mov di, bp
    mov dx, 3C5h                ; (the sequencer stands at its map mask)
    push ds
    push cs
    mov ax, .back
    push ax
    mov ax, es                  ; (code by its claim's code selector: on kern_mega the data's is not to be run)
    add ax, [ffv_cstep]
    push ax
    push word [es:si + 2]
    mov ds, [ffv_vseg]
    retf                        ; STKBALANCE-OK: into the part's code, whose own far return comes to .back
.back:
    pop ds
    mov al, 0Fh
    out dx, al
    ret

ffv_cstep:  dw 0                ; from a claim's data selector to its code's (0 in real mode)

; ffv_ldrop - sprite BX is to change and a thing's cell is half made: where the two meet the cell has it as it
; was, beside the thing too, and would put that back. The half is dropped (FFLO_REST: AL = 0). Clobbers
; AX, BP
ffv_ldrop:
    push bx
    push dx
    push si
    shl bx, 1
    mov si, [ffv_recp + bx]
%if FFJF_X != LB_A || FFJF_Y != LB_Y || FFJF_W != LB_W || FFJF_H != LB_H
 %error "ffv_ldrop reads a sprite's record as a box"
%endif
    call ffv_linter
    jc .r
    mov byte [ffv_lhalf], 0
.r:
    pop si
    pop dx
    pop bx
    ret

; ffv_lparts - the parts of the picture asked for are to be drawn into the slot's cell, from the first.
; Clobbers BX, SI, DI
ffv_lparts:
    mov di, [ffv_ltb]
    mov si, [di + FFLS_C]
    mov [ffv_lk], si
    mov si, [ffv_lrec]
    call ffv_lseg
    mov [ffv_lps], es
    mov si, [si + FFLP_DATA]
    mov [ffv_lpt], si
    ret

; ffv_lpart - the next of them. CF = 1: that was the last, and the cell is owed to the glass. Clobbers
; everything but DS
FFLO_PARTS  equ 3
ffv_lpart:
    call ffv_ldone
    mov cx, FFLO_PARTS          ; (so many of them, nine lines each)
.p:
    push cx
    mov es, [ffv_lps]
    mov si, [ffv_lpt]
    mov bp, [es:si]
    add bp, [ffv_lk]
    push si
    call ffv_lrun
    pop si
    add si, byte 4
    mov [ffv_lpt], si
    mov es, [ffv_lps]
    pop cx
    cmp word [es:si], byte -1
    je .last
    loop .p
    clc
    ret
.last:
    mov si, ffv_lb
    mov di, [ffv_ltb]
    mov ax, [di + FFLS_C]
    mov bx, [ffv_lsp]
    inc bx
    call ffv_lowes
    stc
.r:
    ret

; ffv_lowes - sprite BX is the box at SI, its picture at AX: owed to the glass,
; the last of those that are. (An entry of it that is there still, paid, comes
; off the list: the first sprite goes down before the second)
ffv_lowes:
    push ax
    shl bx, 1
    mov di, [ffv_recp + bx]
    shr bx, 1
    mov ax, [si + LB_A]
    mov [di + FFJF_X], ax
    mov ax, [si + LB_Y]
    mov [di + FFJF_Y], ax
    mov ax, [si + LB_W]
    mov [di + FFJF_W], ax
    mov ax, [si + LB_H]
    mov [di + FFJF_H], ax
    mov ah, al
    xor al, al
    mov si, bx
    shl si, 1
    mov [ffv_pp + si], ax       ; (every line of it)
    pop ax
    sub ax, [ffv_fj + FFJ_STORE]
    mov [di + FFJF_AT], ax      ; (below 0: 80 to a line, FLIPPER-SPEC 16.4)
    mov byte [ffv_pose + bx], 0
    mov byte [ffv_po + bx], 1
    mov byte [ffv_anyo], 1
    cmp byte [ffv_oin + bx], 0
    je .add
    xor si, si
.f:
    cmp [ffv_ol + si], bl
    je .off
    inc si
    jmp short .f
.off:
    inc si                      ; (the last of them already: it stays)
    cmp si, [ffv_oln]
    je .there
    dec si
    dec word [ffv_oln]
.o1:
    cmp si, [ffv_oln]
    jae .add
    mov al, [ffv_ol + si + 1]
    mov [ffv_ol + si], al
    inc si
    jmp short .o1
.add:
    mov byte [ffv_oin + bx], 1
    mov si, [ffv_oln]
    mov [ffv_ol + si], bl
    inc word [ffv_oln]
.there:
    ret
%else
; =============================================================================
; THE CGA AND THE HERCULES: the cells are in the pose store's segment, their
; lines as far apart as they are wide; the table is the picture
; =============================================================================
; -----------------------------------------------------------------------------
; ffv_loose - FFV_LOOSE. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_loose:
    cmp al, 0FEh
    jne .ask
    xor al, al                  ; which were put away for a flipper (FFBS_HIDE)
    xchg al, [ffv_lhid]
    ret
.stroke:                        ; the flippers CL has a bit for are to move, and on those CH has one
    push cx                     ; for there is something: it is put away, and all of them are clear
    xor bx, bx                  ; till a thing is told again ([ffv_lclr]): a flip asks a bit a flipper
.sf:
    or ch, ch
    jz .s1
    shr ch, 1
    jnc .s0
    push bx
    push cx
    call ffv_lmeets
    pop cx
    pop bx
.s0:
    inc bx
    jmp short .sf
.s1:
    pop cx
    mov [ffv_lclr], cl
    ret
.ask:
    cmp al, 0FDh
    je .stroke
    call ffv_lask
    jnc .go
.r0:
    ret
.go:
    cmp byte [ffv_lnest], 0
    jne .one
    mov byte [ffv_lclr], 0
    ; THINGS CROSS (three gulls do, all the time). A thing's cell has those of the slots before
    ; it in it (ffv_lcell); so when one moves, those after it that it lay under, or does now,
    ; are made again
    mov al, [si + LS_ON]
    mov [ffv_lhad], al
    push si
    call ffv_lwas
    push ds
    pop es
    mov di, ffv_lold            ; (where it was)
    movsw
    movsw
    movsw
    movsw
    pop si
    push si
    call .one
    pop si
    cmp byte [ffv_lon], 1
    jb .r0
    push si
    inc byte [ffv_lnest]
.k:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jae .ke
    cmp byte [si + LS_ON], 0
    je .k
    pop di
    push di
    push si
    cmp byte [di + LS_ON], 0
    je .k1
    lea bx, [di + LS_CB]
    call .meets
    jnc .k2
.k1:
    cmp byte [ffv_lhad], 0
    je .k3
    pop si
    push si
    mov bx, ffv_lold
    call .meets
    jc .k3
.k2:
    pop si
    push si
    mov ax, si
    sub ax, ffv_ls
    mov dl, LS_SIZE
    div dl
    xor ah, ah
    call ffv_lagain
.k3:
    pop si
    jmp short .k
.ke:
    dec byte [ffv_lnest]
    pop si
    ret
.meets:                         ; CF = 0: the thing at SI meets the box at BX
    push ds
    pop es
    push si
    mov si, bx
    mov di, ffv_lb
    movsw
    movsw
    movsw
    movsw
    pop si
    jmp ffv_linter
.one:
    cmp word [ffv_lpic], 0FFh
    jne .new
.gone:
    mov si, [ffv_lsl]
    cmp byte [si + LS_ON], 0
    je .r0
    mov byte [si + LS_ON], 0    ; AWAY: the plate back
    dec byte [ffv_lon]
    call ffv_llist
    jmp short .off
.new:
    call ffv_lgeo               ; [ffv_ln] = its box now
    test byte [ffv_lsol], FFLP_SOLID
    jz .holes
    jmp .stamp
.holes:
    call ffv_lunion
    mov si, [ffv_lsl]
    jc .was                     ; (apart: the new box alone - nothing there yet?)
    cmp byte [si + LS_ON], 0
    jne .cell
    push ds                     ; (nothing there yet: the new box alone)
    pop es
    mov si, ffv_ln
    mov di, ffv_lb
    movsw
    movsw
    movsw
    movsw
    jmp short .cell
.was:                           ; BOTH places in one cell, when they meet...
    cmp byte [si + LS_ON], 0
    je .cell
    cmp byte [ffv_lone], 0      ; (A SLOT WITH ONE PLACE FOR THE PLATE: that is still to be paid
    je .was1                    ; from. It goes, and is there at its next asking)
    mov byte [ffv_lheld], 3
    mov byte [ffv_lhalf], 0
    jmp short .gone
.was1:
    call .off                   ; ...or the plate back over the old one
.cell:
..@ffv_t_lcell0:
    call ffv_lcell              ; the cell: the table, without thing or ball
..@ffv_t_ldraw0:
    call ffv_ldraw              ; ...and the thing
..@ffv_t_lowes0:
    call ffv_lnew
    push ds
    pop es
    mov di, [ffv_lsl]
    mov ax, [ffv_lk]
    mov [di + LS_AT], ax
    add di, LS_CB
    mov si, ffv_lb
    movsw
    movsw
    movsw
    movsw
    call ffv_llist
    mov bx, [ffv_lsp]
    inc bx
    call ffv_lbit
    not ch
    and [ffv_lrel], ch
    and [ffv_lwid], ch
    jmp ffv_gowes
.off:                           ; the first sprite: the old box, from the picture
    push ds
    pop es
    call ffv_lwas
    mov di, [ffv_lsl]
    add di, LS_OB
    push di
    movsw
    movsw
    movsw
    movsw
    pop di
    call ffv_lfresh             ; (now, while there is time: the picture may be behind there,
    mov bx, [ffv_lsp]           ; and an old pose came back with the plate - FLIPPER-SPEC 124.5)
    jmp ffv_gowes
    ; A STAMP (FLIPPER-SPEC 126.14): its picture has the flat ground round it that it is on, so
    ; nothing is composed: the glass has it from the store. A move of a byte the way it goes and a
    ; scroll row up or down covers where it was; from anywhere else the plate is put back there
.stamp:
    mov si, [ffv_lsl]
    cmp byte [si + LS_ON], 0
    je .st1
    mov cl, [ffv_lsol]
    cmp cl, [si + LS_SV]
    jne .st0
    mov ax, [ffv_ln + LB_A]
    sub ax, [si + LB_A]
    test cl, FFLP_RIGHT
    jnz .st
    neg ax
.st:
    cmp ax, 1
    ja .st0
    mov ax, [ffv_ln + LB_Y]
    sub ax, [si + LB_Y]
    add ax, 1 << FV_LSH
    cmp ax, 2 << FV_LSH
    jbe .st1
.st0:
    call .off
.st1:
    call ffv_lalone
    mov si, [ffv_lsl]
    mov al, [ffv_lsol]
    mov [si + LS_SV], al
    mov si, [ffv_lrec]
    mov ax, [si + FFLP_DATA]
    mov [ffv_lk], ax
    jmp ..@ffv_t_lowes0

; ffv_lwas - SI = the box the glass has the slot's thing in: its own - and WHILE ITS CELL IS
; STILL OWED the cell's, which has the place before too. (Made again in the image it moved in,
; for a box that changed under it, the cell was the new place alone: a wing's tip stayed at the
; old one. FLIPPER-SPEC 124.5.) Clobbers BX
ffv_lwas:
    mov si, [ffv_lsl]
    mov bx, [ffv_lsp]
    cmp byte [ffv_gowe + bx + 1], 0
    jne .c
    push cx
    call ffv_lbit
    test [ffv_lwid], ch
    pop cx
    jz .r
.c:
    add si, LS_CB
.r:
    ret

; ffv_llist - [ffv_ll2]: of each thing that is there its cell's first line, the one past
; its last and its state, ended by a first line of 0FFFFh: what a row and the
; ball's box look at, every one. Clobbers AX, SI, DI
ffv_llist:
    mov si, ffv_ls
    mov di, ffv_ll2
.s:
    cmp byte [si + LS_ON], 0
    je .n
    mov ax, [si + LS_CB + LB_Y]
    mov [di], ax
    add ax, [si + LS_CB + LB_H]
    mov [di + 2], ax
    mov [di + 4], si
    add di, 6
.n:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .s
    mov word [di], 0FFFFh
    ret

; ffv_lrect - BX bytes by BP lines: DS:SI to ES:DI, AX and DX more bytes from a
; line's end to the next's start (from, to). Clobbers CX, SI, DI, BP
ffv_lrect:
.l:
    mov cx, bx
    shr cx, 1
    rep movsw
    jnc .e
    movsb
.e:
    add si, ax
    add di, dx
    dec bp
    jnz .l
    ret

; ffv_lfresh - the picture brought up to date in the box at DI, for what is read of it
; there. Clobbers everything but DS
ffv_lfresh:
    cmp byte [ffv_stale], 0
    je .r
    mov byte [ffv_flo], 1
    mov ax, [di + LB_A]
    mov [ffv_fx0], ax
    add ax, [di + LB_W]
    mov [ffv_fx1], ax
    mov ax, [di + LB_Y]
    mov dx, ax
    add dx, [di + LB_H]
    call ffv_fresh
    mov byte [ffv_flo], 0
.r:
    ret

; ffv_lcell - the cell = the picture at [ffv_lb], brought up to date there (the
; bug's box and the middle flipper's meet, though no pixel does); [ffv_lk] = where in the cell
; the thing's own box begins
ffv_lcell:
    mov di, ffv_lb
    call ffv_lfresh
    mov di, [ffv_ltb]
    mov di, [di + FFLS_C]
    mov ax, [ffv_ln + LB_Y]
    sub ax, [ffv_lb + LB_Y]
    mul word [ffv_lb + LB_W]
    add ax, [ffv_ln + LB_A]
    sub ax, [ffv_lb + LB_A]
    add ax, di
    mov [ffv_lk], ax
    mov ax, [ffv_lb + LB_Y]
    mov cx, [ffv_lb + LB_H]
.half:                          ; (A HERCULES'S PICTURE IS IN TWO CLAIMS, and the lanes of
    push ax                     ; EIGHT WAYS' things go across the parting)
    push cx
    call ffv_lclaim
    push di
    call ffv_src                ; ES:SI = the line
    pop di
    add si, [ffv_lb + LB_A]
    mov bx, [ffv_lb + LB_W]
    mov ax, FV_IMGB
    sub ax, bx
    xor dx, dx
    push ds
    push es
    mov es, [ffv_lseg]
    pop ds
    push bp
    call ffv_lrect
    pop bp
    pop ds
    pop cx
    pop ax
    add ax, bp
    sub cx, bp
    jnz .half
    mov si, ffv_ls              ; ...and what lies there of the slots before it, off
.b:                             ; their cells: their ground is this one's
    cmp si, [ffv_lsl]
    jae .be
    cmp byte [si + LS_ON], 0
    je .bn
    push si
    call ffv_linter             ; AX, DX = the first byte and line, BX, BP = how many
    jc .bm
    mov cx, ax
    push dx
    mov ax, dx
    sub ax, [ffv_lb + LB_Y]
    mul word [ffv_lb + LB_W]
    add ax, cx
    sub ax, [ffv_lb + LB_A]
    mov di, [ffv_ltb]
    add ax, [di + FFLS_C]
    mov di, ax                  ; DI = there in this one
    pop ax
    sub ax, [si + LB_Y]
    mul word [si + LS_CB + LB_W]
    add ax, cx
    sub ax, [si + LB_A]
    add ax, [si + LS_AT]
    mov dx, [ffv_lb + LB_W]
    sub dx, bx
    mov cx, [si + LS_CB + LB_W]
    sub cx, bx
    mov si, ax                  ; SI = ...in its own
    mov ax, cx
    push ds
    mov es, [ffv_lseg]
    mov ds, [ffv_lseg]
    call ffv_lrect
    pop ds
.bm:
    pop si
.bn:
    add si, LS_SIZE
    jmp short .b
.be:
    ret

; ffv_lclaim - of CX lines from line AX, BP = those that are in the one claim. Clobbers CX
ffv_lclaim:
    mov bp, cx
%if FV_KIND = FFK_HERC
    cmp ax, [ffv_split]
    jae .r
    add cx, ax
    sub cx, [ffv_split]
    jbe .r
    sub bp, cx
.r:
%endif
    ret

; -----------------------------------------------------------------------------
; ffv_lglass - sprite BX, one of theirs: its box onto the glass, the lines the
; ring holds ([ffv_wlo], [ffv_whi]) - the first of two from the picture, the
; second from its cell. Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_lglass:
    mov ax, bx
    sub ax, [ffv_lfst]
    shr ax, 1                   ; CF = 1: the second
    pushf
    mov dl, LS_SIZE
    mul dl
    add ax, ffv_ls
    mov si, ax
    popf
    jnc .plate
    cmp byte [si + LS_ON], 0    ; (told and put away in one image: the plate has been put back)
    je .gone
    mov ax, [si + LS_AT]        ; the cell's own first byte: its box's corner
    mov di, si                  ; from the thing's
    push ax
    mov ax, [di + LB_Y]
    sub ax, [di + LS_CB + LB_Y]
    mul word [di + LS_CB + LB_W]
    add ax, [di + LB_A]
    sub ax, [di + LS_CB + LB_A]
    pop dx
    sub dx, ax
    mov ax, dx
    mov dx, [di + LS_CB + LB_W]
    call ffv_lbit
    test [ffv_lrel], ch
    jz .cell
    not ch
    and [ffv_lrel], ch
    mov ax, [di + LS_AT]        ; (its own box out of the cell: ffv_lrelay)
    jmp short ffv_lput
.gone:
    ret
.cell:
    add di, LS_CB
    ; (falls into ffv_lput)

; ffv_lput - the box at DI from the store's AX, its lines DX apart, to the ring:
; what [ffv_wlo] and [ffv_whi] have of it. Clobbers everything but DS
ffv_lput:
    mov [ffv_lk], ax
    mov [ffv_lsk], dx
    call .clip
    jbe .r
    mov ax, bx
    sub ax, [di + LB_Y]
    push cx
    mul word [ffv_lsk]
    pop cx
    add ax, [ffv_lk]
    mov si, ax
    mov ax, bx
    mov dx, [ffv_lsk]
    sub dx, [di + LB_W]
    mov bx, [ffv_lseg]
    jmp ffv_wlines
.r:
    ret
.clip:                          ; BX = the first line, CX = lines (ZF, CF: none)
    mov bx, [di + LB_Y]
    mov cx, bx
    add cx, [di + LB_H]
    cmp bx, [ffv_wlo]
    jae .c1
    mov bx, [ffv_wlo]
.c1:
    cmp cx, [ffv_whi]
    jbe .c2
    mov cx, [ffv_whi]
.c2:
    mov ax, [di + LB_A]
    mov [ffv_rx], ax
    mov ax, [di + LB_W]
    mov [ffv_rw], ax
    cmp cx, bx
    jbe .c3
    sub cx, bx
    ret
.c3:
    xor cx, cx
    ret
ffv_lglass.plate:
    lea di, [si + LS_OB]
    push di
    call ffv_lfresh             ; (what was told since it was asked for)
    pop di
    call ffv_lput.clip
    jbe ffv_lput.r
    mov ax, bx
.half:
    push ax
    push cx
    push di
    call ffv_lclaim
    push bp
    push ax
    call ffv_src
    pop ax
    pop cx                      ; (those of this claim)
    push cx
    add si, [di + LB_A]
    mov dx, FV_IMGB
    sub dx, [di + LB_W]
    mov bx, es
    call ffv_wlines
    pop bp
    pop di
    pop cx
    pop ax
    add ax, bp
    sub cx, bp
    jnz .half
    mov si, di                  ; what else lies there goes over it
    mov di, ffv_lb
    push ds
    pop es
    movsw
    movsw
    movsw
    movsw
    mov si, ffv_ls
    mov cx, [ffv_lfst]
    mov byte [ffv_lhad], 0
.o:
    cmp byte [si + LS_ON], 0
    je .on
    push si
    push cx
    cmp byte [ffv_lhad], 0      ; (from the first of them on, all: they may lie on it. But a stamp lies
    je .meets                   ; on nobody)
    test byte [si + LS_SV], FFLP_SOLID
    jz .oo
.meets:
    call ffv_linter
    jc .om
.oo:
    pop bx
    push bx
    inc bx
    mov byte [ffv_lhad], 1
    call ffv_lrelay
.om:
    pop cx
    pop si
.on:
    add si, LS_SIZE
    inc cx
    inc cx
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .o
    ret

; -----------------------------------------------------------------------------
; ffv_lrow - row AX has been written to the ring from the picture: what is
; loose on it, over it. Preserves every register
; -----------------------------------------------------------------------------
ffv_lrow:
    push ax
    push si
%rep FV_LSH
    shl ax, 1
%endrep
    mov si, ffv_ll2 - 6
.q:
    add si, 6
    cmp ax, [si + 2]            ; (past its last line)
    jae .q1
    add ax, FV_RL
    cmp ax, [si]
    ja .some
    sub ax, FV_RL
.q1:
    cmp word [si], 0FFFFh
    jne .q
    pop si
    pop ax
    ret
.some:
    push bx
    push cx
    push dx
    push di
    push bp
    push es
    push word [ffv_wlo]
    push word [ffv_whi]
    mov [ffv_whi], ax
    sub ax, FV_RL
    mov [ffv_wlo], ax
.s:
    mov ax, [si]
    cmp ax, 0FFFFh
    je .e
    cmp ax, [ffv_whi]
    jae .n
    mov ax, [si + 2]
    cmp ax, [ffv_wlo]
    jbe .n
    push si
    mov si, [si + 4]
    mov di, si
    mov ax, [si + LS_AT]
    mov dx, [si + LS_CB + LB_W]
    call ffv_lput
    pop si
.n:
    add si, 6
    jmp short .s
.e:
    pop word [ffv_whi]
    pop word [ffv_wlo]
    pop es
    pop bp
    pop di
    pop dx
    pop cx
    pop bx
    pop si
    pop ax
    ret

; -----------------------------------------------------------------------------
; ffv_lover - the ball's box at DI has been filled from the picture: what is
; loose in it, over it. Preserves DI; clobbers the rest but DS
; -----------------------------------------------------------------------------
ffv_lover:
    mov si, ffv_ll2             ; (none on its lines, mostly)
    mov ax, [di + BX_Y]
    mov dx, ax
    add dx, [di + BX_H]
.q:
    cmp dx, [si]
    jbe .q1
    cmp ax, [si + 2]
    jb .some
.q1:
    add si, 6
    cmp word [si - 6], 0FFFFh
    jne .q
    ret
.some:
    mov ax, [di + BX_X]
    mov [ffv_lb + LB_A], ax
    mov ax, [di + BX_Y]
    mov [ffv_lb + LB_Y], ax
    mov ax, [di + BX_W]         ; (words)
    shl ax, 1
    mov [ffv_lb + LB_W], ax
    mov ax, [di + BX_H]
    mov [ffv_lb + LB_H], ax
    mov si, ffv_ls
.s:
    cmp byte [si + LS_ON], 0
    je .n
    push di
    push si
    call ffv_linter             ; AX, DX, BX, BP
    jc .m
    mov cx, ax
    push dx
    mov ax, dx                  ; where in the buffer: line x 12 + its byte
    sub ax, [ffv_lb + LB_Y]
%if FV_BW != 12
 %error "ffv_lover: a line of the box's buffer is twelve bytes"
%endif
    shl ax, 1
    shl ax, 1
    mov dx, ax
    shl ax, 1
    add ax, dx
    add ax, cx
    sub ax, [ffv_lb + LB_A]
    add ax, [di + BX_BUF]
    mov di, ax
    pop ax
    sub ax, [si + LB_Y]         ; ...and in the cell
    mul word [si + LS_CB + LB_W]
    add ax, cx
    sub ax, [si + LB_A]
    add ax, [si + LS_AT]
    push ax
    mov ax, [si + LS_CB + LB_W]
    sub ax, bx
    pop si
    mov dx, FV_BW
    sub dx, bx
    push ds
    pop es
    push ds
    mov ds, [ffv_lseg]
    call ffv_lrect
    pop ds
.m:
    pop si
    pop di
.n:
    add si, LS_SIZE
    cmp si, ffv_ls + FFLO_MAX * LS_SIZE
    jb .s
..@ffv_t_lover1:
    ret

; -----------------------------------------------------------------------------
; ffv_lmeets - sprite BX has been asked for another pose: THE LOOSE THINGS OVER
; ITS BOX are made again over it, and go to the glass after it. Clobbers
; everything but DS
; -----------------------------------------------------------------------------
ffv_lmeets:
    push bx
    call ffv_lunder             ; the first of them, and any after it
    pop bx
    jc .r
.s:
    push bx
    push ax
    push si
    cmp bx, [ffv_nfl]
    jae .prop
    mov byte [ffv_lhide], 1
.prop:
    call ffv_lagain             ; (and those that lie on it, whatever box they are on)
    mov byte [ffv_lhide], 0
    pop si
    pop ax
    pop bx
    push bx
    push ax
    push si
    call ffv_lbox
    pop si
    pop ax
    call ffv_lunder.n
    pop bx
    jnc .s
..@ffv_t_lmeets1:
.r:
    ret

; ffv_lagain - slot AX, its state SI, made again as it is, for what changed under it. WHERE A
; TABLE'S THINGS MOVE BY TURNS (FFBS_HIDE) it is only laid again over that, its ground as it
; was, and made in a turn of its own ([ffv_lhid]) an image or a few behind: to make it here was
; 60k to 200k clocks, with a big box's picture to be brought up to date or three birds that cross.
; AND UNDER A STROKE ([ffv_lhide]) IT IS PUT AWAY till then: a Shift moves four flippers in each
; of some eight images, 110k an image (FLIPPER-SPEC 124.6). Clobbers everything but DS
ffv_lagain:
    mov dx, [si + LS_PIC]       ; (its slot asks for what it shows)
    test byte [ffv_kept], FFBS_HIDE
    jz .a
    mov cl, al
    mov ch, 1
    shl ch, cl
    or [ffv_lhid], ch
    cmp byte [ffv_lhide], 0
    jne .away
    mov bx, ax
    shl bx, 1
    add bx, [ffv_lfst]
    inc bx
    jmp short ffv_lrelay
.away:
    mov dx, 0FFh
.a:
    mov cx, [si + LS_X]
    mov si, [si + LS_LN]
    jmp ffv_loose

; ffv_lrelay - a thing's cell (sprite BX, the second of its two) is owed again as it is: ITS OWN
; BOX OUT OF IT ([ffv_lrel]), for beside that the cell has the place before with the ground of
; then. When the whole cell is owed yet it goes down with that ground round it, and that is
; kept in mind ([ffv_lwid]): its next move is made from all of it. Preserves all but SI
ffv_lrelay:
    push cx
    call ffv_lbit
    cmp byte [ffv_gowe + bx], 0
    jne .w
    or [ffv_lrel], ch
    jmp short .g
.w:
    or [ffv_lwid], ch
.g:
    pop cx
    jmp ffv_gowes

; ffv_lbit - CH = the bit of the slot whose sprite is BX. Clobbers CL
ffv_lbit:
    mov cx, bx
    sub cx, [ffv_lfst]
    shr cx, 1
    mov ch, 1
    shl ch, cl
    ret

; ffv_lbox - [ffv_lb] = sprite BX's box. Clobbers AX, DX, SI, DI, ES
ffv_lbox:
    call ffv_recsi              ; (a record begins as a box: X, Y, W, H)
    push ds
    pop es
    mov di, ffv_lb
    movsw
    movsw
    movsw
    movsw
    ret

; ffv_lunder - CF = 0: a loose thing is on sprite BX's box, the first of them: AL =
; its slot, SI = its state. (.n: the next after AL, SI, [ffv_lb] being the box.) Clobbers
; everything but DS
ffv_lunder:
    call ffv_lbox
    xor ax, ax
    mov si, ffv_ls
.s:
    cmp byte [si + LS_ON], 0
    je .n
    push ax
    push si
    mov bx, ax                  ; (while its cell is owed, all of the cell: ffv_lwas)
    shl bx, 1
    add bx, [ffv_lfst]
    cmp byte [ffv_gowe + bx + 1], 0
    je .own
    add si, LS_CB
.own:
    call ffv_linter
    pop si
    pop ax
    jnc .r
.n:
    add si, LS_SIZE
    inc ax
    cmp ax, FFLO_MAX
    jb .s
    stc
.r:
    ret

; ffv_ldraw - the picture into the cell: mask AND, picture OR, by words
ffv_ldraw:
    mov ax, [ffv_lpic]
    sub ax, FFLX_BALL
    jb .pic
    call ffv_lball              ; a roll frame at this shift, and the shift's mask
    jmp short .go
.pic:
    mov di, [ffv_lrec]
    mov si, [di + FFLP_DATA]
    mov al, [di + FFLP_W]
    mul byte [di + FFLP_H]
    mov bx, ax
    add bx, si
    mov ax, [ffv_lseg]
.go:                            ; AX:SI = the mask, BX = the picture
    sub bx, si
    dec bx
    dec bx                      ; (the picture's word behind SI)
    mov di, [ffv_lk]
    mov es, [ffv_lseg]
    mov cx, [ffv_ln + LB_W]
    mov dx, [ffv_lb + LB_W]
    sub dx, cx
    shr cx, 1                   ; a line is straight code, entered CX words
    mov bp, cx                  ; from its end (7 bytes a word)
    shl cx, 1
    shl cx, 1
    shl cx, 1
    sub bp, cx
    add bp, ..@ffv_lw1
    mov cx, [ffv_ln + LB_H]
    push ds
    mov ds, ax
.l:
    jmp bp                      ; STKBALANCE-OK: a jump into straight code
..@ffv_lw0:
%rep FFLO_MAXW
    lodsw
    and ax, [es:di]
    or ax, [bx + si]
    stosw
%endrep
..@ffv_lw1:
    add di, dx
    loop .l
    pop ds
    ret
    times (7 * FFLO_MAXW) - (..@ffv_lw1 - ..@ffv_lw0) db 0 ; (a word IS 7 bytes,
    times (..@ffv_lw1 - ..@ffv_lw0) - (7 * FFLO_MAXW) db 0 ; or the build stops)

%endif

%macro FFLO_VARS 0
    align 2, db 0
ffv_lot:    dw 0                ; FFLO_*, here (0: the table has none)
ffv_lfst:   dw 0FFFFh           ; the first sprite of theirs
ffv_lpic:   dw 0                ; what ffv_loose was asked for
ffv_lx:     dw 0
ffv_lline:    dw 0
ffv_lhalf:  db 0                ; the asking, and FFLO_REST: half of it is done
ffv_lheld:  db 0                ; ...and what it says
ffv_lone:   db 0                ; the slot asked for has one place for the plate, not two
ffv_llast:  dw 0                ; ...and the one of the slot that had the shared cell last
ffv_lsp:    dw 0
ffv_ltb:    dw 0
ffv_lsl:    dw 0
ffv_lrec:   dw 0
ffv_lk:     dw 0
ffv_ln:     dw 0, 0, 0, 0       ; the thing's box now
ffv_lb:     dw 0, 0, 0, 0       ; the cell's
%ifdef FFLO_VGA
ffv_lin:    dw 0, 0, 0, 0       ; ffv_lcell: the thing's in it, from and past
ffv_lsr:    dw 0, 0, 0, 0       ; ffv_lstale: the cell, from and past, across and down
ffv_lpt:    dw 0                ; ffv_lpart: a picture's next part...
ffv_lps:    dw 0                ; ...in this segment
ffv_lown1:  dw 0FFFFh           ; the sprite of the slot that has a cell of its own, once that is filled
ffv_lat1:   dw 0                ; ...and that cell
%endif
ffv_ls:     times FFLO_MAX * LS_SIZE db 0
ffv_lon:    db 0                ; slots with a thing on the table
ffv_lsh:    db 0
%ifndef FFLO_VGA
ffv_lsol:   db 0, 0             ; the picture's FFLP_SOLID and _RIGHT
ffv_lsk:    dw 0
ffv_lold:   dw 0, 0, 0, 0       ; ffv_loose: where the thing was...
ffv_lhad:   db 0                ; ...if it was
ffv_lnest:  db 0                ; ...and it is one asked for on another's account
ffv_lhide:  db 0                ; ...or put away, for a flipper
ffv_lhid:   db 0                ; those that were, a bit a slot
ffv_lrel:   db 0                ; those owed again as they are: ffv_lrelay...
ffv_lwid:   db 0                ; ...and those whose cell went down with old ground round them
ffv_lclr:   db 0                ; the flippers no thing is on, a bit each
ffv_lnum:   dw 0                ; the loose things' sprites, two a slot: OTHERS MAY STAND BEHIND THEM
ffv_ll2:    dw 0FFFFh           ; ffv_llist's
            times 3 * FFLO_MAX dw 0
ffv_fx0:    dw 0                ; ffv_fresh: when [ffv_flo], only what is behind
ffv_fx1:    dw 0                ; between these bytes across
ffv_flo:    db 0, 0
%endif
%endmacro
