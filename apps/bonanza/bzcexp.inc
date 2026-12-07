; =============================================================================
; apps/bonanza/bzcexp.inc - THE COURSE PART EXPANDED IN PLACE (SPEC.md
; 141.15.4.4, 141.15.4.5): bz_cexp, the D3 bounds (bz_dfind, bz_drec,
; bz_dval) and the stored forms (bz_cxtab, bz_cx*), assembled into the LOAD
; PART (bzload.asm, SPEC.md 141.60) - moved whole out of bonanza.asm, whose
; thunk bz_cexp far-calls it.  The one change: the forms' dispatch table is
; the part's own, read through CS.
; =============================================================================
; -----------------------------------------------------------------------------
; bz_cexp - THE COURSE PART EXPANDED IN PLACE (SPEC.md 141.15.4.4, 141.15.4.5),
; right after the fetch that DECODED it and before anything reads it.  The
; part is BZC2's STORED form: each section's slot [off, off + len) holds a
; zero hole and then its dlen stored bytes; the directory (the part's last
; 8 NSEC bytes) names each section's form.  The walk takes the entries in
; order, which is also the order the forms depend on (ROWTAB reads G, WAYS
; reads G, C and T, all before it).  Each form runs FORWARD through its own
; slot and never reaches a stored byte it has not read (the tool's in-place
; proof, --selfcheck item 10), and every loop counts with a field of the
; header, of BZG1 or of its own entry, never with a byte it is expanding.
; NOT idempotent (WDIFF adds), so it runs exactly once a decoding fetch: the
; caller drops the part on every way out, so every fetch decodes.  The
; Hercules translates AFTER it (bz_hgen's table lives in bz_boxbuf, which
; ROWPLANES and CELLS use as scratch first).  The part is read and written through its
; own segment (kern_mega: its LDT selector) in DS or ES, at offsets inside its
; length; nothing through CS, no segment arithmetic (141.15.11).
; DS = ours, [bz_cseg] the part.  Preserves BP, DS, ES.
; -----------------------------------------------------------------------------
bz_cexp:
    push bp
    push es
    cld
    mov es, [bz_cseg]           ; ES = the part (the walk reads it with ES:)
    call bz_dfind               ; D3: sections C and D (bz_drec's bounds)
    mov bx, [es:BZC_DIROFF]
    mov cx, [es:BZC_NSEC]
.ent:
    push cx
    push bx
    mov di, [es:bx + BZX_OFF]   ; DI = S, the slot
    mov cx, [es:bx + BZX_LEN]   ; CX = its RAM length
    mov si, di
    add si, cx
    sub si, [es:bx + BZX_DLEN]  ; SI = S + H: its stored bytes
    mov dx, [es:bx]             ; DL = the TAG, DH = the FORM (KITREF's class)
    mov bl, dh
    xor bh, bh
    shl bx, 1
    push ds
    call [cs:bx + bz_cxtab]     ; (the table is the LOAD PART's, through CS)
    pop ds
    pop bx
    pop cx
    add bx, BZX_ENTB
    loop .ent
    call bz_dval                ; D3: no split cell names records outside D
    pop es
    pop bp
    ret

; -----------------------------------------------------------------------------
; D3 (SPEC.md 141.24.5.2): A PART IS HOSTILE, so a split cell's +0 - +1 - an
; offset IN the part, read through - is BOUNDED before anything reads through
; it: inside section D, 4-aligned from D's start, its 2 (TB, LR) or 4
; (QUARTERED) records within D's length; a kind 7 - 15 is no split this build
; reads.  bz_dfind: bz_dlo, bz_dhi = D's [offset, end) and bz_clo, bz_chi =
; C's (0, 0 when the part has none), off the directory, whose entries the walk
; trusts as it trusts every other entry.  ES = the part.  Clobbers AX, BX,
; CX, DX.
bz_dfind:
    xor ax, ax
    mov [bz_ffo], ax
    mov [bz_ffe], ax
    mov [bz_dlo], ax
    mov [bz_dhi], ax
    mov [bz_clo], ax
    mov [bz_chi], ax
    mov bx, [es:BZC_DIROFF]
    mov cx, [es:BZC_NSEC]
    jcxz .r
.e:
    mov al, [es:bx]             ; the entry's tag
    mov dx, [es:bx + BZX_OFF]
    cmp al, 'D'
    jne .c
    mov [bz_dlo], dx
    add dx, [es:bx + BZX_LEN]
    mov [bz_dhi], dx
    jmp short .n
.c:
    cmp al, 'F'                 ; (SPEC.md 141.28.2: the FIELD tables)
    jne .c2
    mov [bz_ffo], dx
    add dx, [es:bx + BZX_LEN]
    mov [bz_ffe], dx
    jmp short .n
.c2:
    cmp al, 'C'
    jne .n
    mov [bz_clo], dx
    add dx, [es:bx + BZX_LEN]
    mov [bz_chi], dx
.n:
    add bx, BZX_ENTB
    loop .e
.r:
    ret

; bz_drec - ES:SI a cell of kind AL (4 - 15): CF = 0 and SI its records'
; offset when they lie in D as 141.24.5.2 says, else CF = 1.  Preserves all
; but SI and the flags.
bz_drec:
    push ax
    mov ah, BZ_PAIR
    cmp al, BZ_KQ
    ja .bad                     ; (7 - 15: no split this build reads)
    jb .h
    mov ah, BZ_QUAD
.h:
    mov si, [es:si]
    mov al, ah
    cbw
    add ax, si                  ; AX = the records' end
    jc .bad
    cmp ax, [bz_dhi]
    ja .bad
    mov ax, si
    sub ax, [bz_dlo]
    jb .bad
    test al, 3
    jnz .bad
    pop ax
    clc
    ret
.bad:
    pop ax
    stc
    ret

; bz_dval - after the walk: every cell of C whose kind is a split's (4 and
; above) and whose records bz_drec refuses becomes an OPEN cell (z0 -128,
; flat, VOID, no flags), and every record of D a kind 0 - 3 (above: VOID) -
; so the step's window (bz_wsplit) and bz_blocks read only D and only a
; record of 141.24.5.2's kinds.  A part the tool built has neither (its
; read_part checks them).  SPEC.md 141.28.2: a FIELD cell whose shape (its
; +1's bits 0 - 3, bit 7 the fifth) is not inside F becomes OPEN.  ES = the
; part.  Clobbers AX,
; BX, CX, DX, SI.
bz_dval:
    mov bx, [bz_clo]
.c:
    cmp bx, [bz_chi]
    jae .d
    mov al, [es:bx + 2]
    and al, 0fh
    cmp al, BZ_KTB
    jb .cn
    cmp al, BZ_KFIELD           ; a FIELD cell: its shape (five bits)
    je .cf                      ; inside F (else OPEN)
    mov si, bx
    call bz_drec
    jnc .cn
.co:
    mov word [es:bx], BZ_ZOPEN
    mov word [es:bx + 2], 0
.cn:
    add bx, 4
    jmp short .c
.cf:
    mov al, [es:bx + 1]
    cbw                         ; AH = FFh when bit 7, the shape's fifth bit
    and ax, 100fh
    or al, ah
    xor ah, ah                  ; AX = the shape, 0 - 31
    mov si, BZ_FIELDTAB
    mul si                      ; (launch-only: one MUL a FIELD cell)
    add ax, BZ_FIELDTAB
    add ax, [bz_ffo]
    jc .co
    cmp ax, [bz_ffe]
    ja .co
    jmp short .cn
.d:
    mov bx, [bz_dlo]
.r:
    lea ax, [bx + 4]
    cmp ax, [bz_dhi]
    ja .out
    test byte [es:bx + 2], 0ch  ; a record's kind 4 - 15: VOID
    jz .rn
    and byte [es:bx + 2], 0f0h
.rn:
    add bx, 4
    jmp short .r
.out:
    ret

; THE FORMS: SI = the stored bytes, DI = the slot, CX = its RAM length, DL =
; the section's tag, DS = ours, ES = the part.  Each may change DS (bz_cexp
; restores it), and clobbers AX, BX, CX, DX, SI, DI, BP.
bz_cxtab:
    dw bz_cxret                 ; 0 PLAIN: in place already
    dw bz_cxmap                 ; 1 ROWPLANES
    dw bz_cxcnt                 ; 2 COUNTS
    dw bz_cxdif                 ; 3 WDIFF
    dw bz_cxmtb                 ; 4 MASKTAB (the 4-byte record's, D)
    dw bz_cxrtb                 ; 5 ROWTAB
    dw bz_cxway                 ; 6 WAYS
    dw bz_cxcel                 ; 7 CELLS
    dw bz_cxkit                 ; 8 KITREF (SPEC.md 141.37.4)
%if BZ_FORMS & (1 << 9)
BZ_CXFORMS  equ 3FFh
    dw bz_cxnib                 ; 9 ROWNIBS (SPEC.md 141.56): a course past
%else                           ; 1,024 blocks, in a build that has one
BZ_CXFORMS  equ 1FFh
%endif
%if BZ_FORMS & ~BZ_CXFORMS
 %error "bz_cexp: a course part uses a stored form its dispatch table does not hold"
%endif
%if BZ_REC != 4
 %error "bonanza: the occluder pass reads D's 4-byte records (SPEC.md 141.15.5.4); bzcourse.inc's BZ_REC is not 4"
%endif

; 8 KITREF (SPEC.md 141.37.4): the section's pieces at the head of its slot
; are THE KIT's, named by a bitmap (bit i of byte i >> 3, low bit first: kit
; piece i of the class), stored first and then the course's own pieces, which
; are the slot's tail and in place already.  The kit's class is found by the
; tag (its header's entries: tag, 0, a piece's bytes, the pieces, their
; offset); the bitmap is copied to scratch (bz_boxbuf: the pieces written
; from the slot's start overtake it) and each piece named is copied from the
; kit, in order, from the slot's start.  The walk counts with the kit's own
; count, the copy with its piece size: the tool proves the pieces named fill
; exactly the slot's head.  The kit is read through its own segment (kern_mega:
; its LDT selector, op_seg's, kept in bz_kseg by bz_kget), never through CS.
bz_cxkit:
    mov ds, [bz_kseg]           ; DS = the kit (bz_kget's: fetched before any
                                ; play course, held)
    mov bx, BZK_ENT
.cls:
    cmp [bx], dl                ; the class (the tool: it is there)
    je .got
    add bx, BZK_ENTB
    jmp short .cls
.got:
    mov bp, [bx + 2]            ; BP = a piece's bytes
    mov cx, [bx + 4]
    mov dx, [bx + 6]            ; DX = kit piece 0 of the class
    pop ax                      ; (the return address: our DS under it)
    pop ds                      ; DS = ours, and kept on the stack for
    push ds                     ; the walk's returns from the kit
    push ax
    add cx, 7                   ; CX = the bitmap's bytes
    shr cx, 1
    shr cx, 1
    shr cx, 1
    jcxz .out
    mov bx, bz_boxbuf
    push cx
.cp:
    es lodsb                    ; the bitmap to scratch
    mov [bx], al
    inc bx
    loop .cp
    pop cx
    mov bx, bz_boxbuf
.byte:
    mov al, [bx]                ; DS = ours
    inc bx
    mov ah, 8
.bit:
    shr al, 1
    jnc .next
    push cx
    mov si, dx
    mov cx, bp
    mov ds, [bz_kseg]           ; DS = the kit: one piece to ES:DI
    shr cx, 1
    rep movsw
    adc cx, cx                  ; (an odd size: a table's 289)
    rep movsb
    pop cx
    pop si                      ; DS = ours again, from under the
    pop ds                      ; return address
    push ds
    push si
.next:
    add dx, bp
    dec ah
    jnz .bit
    loop .byte
.out:
    ret

; 1 ROWPLANES: block row r stored as C/4 high bytes (cell j's two high bits at
; bits 2 (j AND 3) of byte j >> 2) and then C low bytes; map word j = BLKOFF +
; 16 (low + 256 high).  The row's high bytes go to scratch (bz_boxbuf, at most
; 32) first, because the words of a late row overrun them.  COLS and BROWS
; count.
bz_cxmap:
    mov bp, [es:BZC_BLKOFF]
%if BZ_NSHC
    xchg ax, cx                 ; SPEC.md 141.30.12.1: its RAM length / ROWB
    xor dx, dx                  ; counts (a SHEET's map is n rows, every other
    div word [es:BZC_ROWB]      ; part's BROWS)
    xchg ax, dx
%else
    mov dx, [es:BZC_BROWS]
%endif
.row:
    push dx                     ; (the rows left)
    mov cx, [es:BZC_COLS]
    shr cx, 1
    shr cx, 1
    mov dx, cx                  ; DL = C/4: the row's high bytes
    mov bx, bz_boxbuf
.hi:
    es lodsb                    ; ...to scratch, before the words overrun them
    mov [bx], al
    inc bx
    loop .hi
    mov ch, dl                  ; CH = the high bytes left
    mov cl, 4
    mov bx, bz_boxbuf
.grp:
    mov dl, [bx]                ; DL = four cells' high bits
    inc bx
    mov dh, 4
.cell:
    es lodsb                    ; AL = the cell's low byte
    mov ah, dl
    and ah, 3
    shl ax, cl
    add ax, bp
    stosw                       ; BLKOFF + 16 (low + 256 high)
    shr dl, 1
    shr dl, 1
    dec dh
    jnz .cell
    dec ch
    jnz .grp
    pop dx
    dec dx
    jnz .row
bz_cxret:
    ret

%if BZ_FORMS & (1 << 9)
; 9 ROWNIBS (SPEC.md 141.56): ROWPLANES with a NIBBLE a cell - block row r
; stored as C/2 high bytes (cell j's four high bits at bits 4 (j AND 1) of
; byte j >> 1) and then C low bytes; map word j = BLKOFF + 16 (low + 256
; high), so a course may pass 1,024 blocks (the part bounds it first).  The
; row's high bytes go to scratch (bz_boxbuf, at most 80) first, as ROWPLANES'.
; Assembled only in a build with such a course (BZ_FORMS' bit 9).
bz_cxnib:
    mov bp, [es:BZC_BLKOFF]
 %if BZ_NSHC
    xchg ax, cx                 ; (a SHEET's map: its RAM length / ROWB rows)
    xor dx, dx
    div word [es:BZC_ROWB]
    xchg ax, dx
 %else
    mov dx, [es:BZC_BROWS]
 %endif
.row:
    push dx                     ; (the rows left)
    mov cx, [es:BZC_COLS]
    shr cx, 1
    mov dx, cx                  ; DL = C/2: the row's high bytes
    mov bx, bz_boxbuf
.hi:
    es lodsb                    ; ...to scratch, before the words overrun them
    mov [bx], al
    inc bx
    loop .hi
    mov ch, dl                  ; CH = the high bytes left
    mov cl, 4
    mov bx, bz_boxbuf
.grp:
    mov dl, [bx]                ; DL = two cells' high nibbles
    inc bx
    es lodsb                    ; the even cell: the low nibble
    mov ah, dl
    and ah, 0fh
    shl ax, cl
    add ax, bp
    stosw                       ; BLKOFF + 16 (low + 256 high)
    es lodsb                    ; the odd cell: the high nibble
    mov ah, dl
    shr ah, cl
    shl ax, cl
    add ax, bp
    stosw
    dec ch
    jnz .grp
    pop dx
    dec dx
    jnz .row
    ret
%endif

; 2 COUNTS: a count byte a block row; OCCIDX[br] = OCCREC + RECB x (the
; records before row br), br = 0 .. BROWS.  BROWS counts.
bz_cxcnt:
    mov dx, [es:BZC_OCCREC]
    mov cx, [es:BZC_BROWS]
    mov ax, dx
.w:
    stosw                       ; word br: it ends before count br's byte
    es lodsb
    mul byte [es:BZC_RECB]      ; (a count is a byte: AX = RECB count)
    add dx, ax
    mov ax, dx
    loop .w
    stosw                       ; word BROWS: OCCREC + RECB NOCC
    ret

; 3 WDIFF: the first record as it is, then each word the difference from the
; same word of the record before.  w[i] += w[i - RECB / 2], forward, so it
; reads only what it has already written.  ONE loop for both strides: RECB
; from the header; the entry's length (RECB NOCC) counts.
bz_cxdif:
    push es
    pop ds                      ; DS = the part
    mov bl, [BZC_RECB]
    xor bh, bh
    add si, bx                  ; (SI = S: stored as long as it is in RAM)
    sub cx, bx
    shr cx, 1                   ; the words after the first record
    jcxz .out                   ; (one record)
    neg bx                      ; BX = -RECB
.w:
    mov ax, [bx + si]
    add [si], ax
    inc si
    inc si
    loop .w
.out:
    ret

; 4 MASKTAB: MTAB[m] = MASKOFF + 16 m, NMASK counts
bz_cxmtb:
    mov cx, [es:BZC_NMASK]
    mov ax, [es:BZC_MASKOFF]
    mov dx, 16
    jmp short bz_cxramp

; 5 ROWTAB: ROWTAB[r] = GRIDOFF + 32 + 4 KW r, NROWS counts (BZG1, before it)
bz_cxrtb:
    mov bx, [es:BZC_GRID]
    mov cx, [es:bx + BZG_NROWS]
    mov dx, [es:bx + BZG_KW]
    shl dx, 1
    shl dx, 1
    lea ax, [bx + 32]
bz_cxramp:                      ; CX words from AX, DX apart
    stosw
    add ax, dx
    loop bz_cxramp
    ret

; 6 WAYS: each way's tile (wx, wy), a byte each; written as the ball's picture
; top-left on the tile's centre (the tool's rule, 141.10.4.5):
;   x = 16 a + X0 - 8,  y = 8 s - 2 (z0 + sx + sy) + Y0 - 5 (z0 QUARTER units,
; SPEC.md 141.48),
; s = wx + wy, a = wx - wy, z0, sx and sy the tile's CELL's, found as
; bzphys.inc finds a cell: ROWTAB[s - SMIN] + 4 ((a - AMIN) >> 1).  NWAY
; counts; way w's words end before way w + 1's stored pair.  A way on a FIELD
; cell (SPEC.md 141.28.10) is at GROUND height, y = 8 s + Y0 - 5 (its +1 is a
; shape, not slopes), and MARKED: bit 0 of its x flipped (bz_auto's test).
bz_cxway:
    push es
    pop ds                      ; DS = ES = the part
    mov bx, [BZC_GRID]
    mov cx, [bx + BZG_NWAY]
.way:
    push cx
    lodsw                       ; AL = wx, AH = wy
    mov cl, ah
    xor ch, ch
    xor ah, ah
    mov dx, ax
    add dx, cx                  ; DX = s
    sub ax, cx                  ; AX = a
    mov bp, ax
    mov cl, 4
    shl ax, cl
    add ax, [bx + BZG_X0]
    sub ax, 8
    stosw                       ; x
    sub bp, [bx + BZG_AMIN]
    and bp, byte -2
    shl bp, 1                   ; BP = 4 k
    mov ax, dx
    sub ax, [bx + BZG_SMIN]
    shl ax, 1
    add ax, [bx + BZG_ROWTAB]
    push si
    xchg ax, si
    mov si, [si]                ; ROWTAB[r]
    add si, bp
    lodsw                       ; AL = z0, AH = sy : sx (signed nibbles)
    mov ch, [si]                ; +2: the kind (low nibble)
    pop si
    and ch, 15
    cmp ch, BZ_KFIELD
    je .fld
    mov ch, ah
    sar ch, cl                  ; CH = sy
    shl ah, cl
    sar ah, cl                  ; AH = sx
    add ch, ah                  ; CH = sx + sy
    cbw                         ; AX = z0
    xchg ax, cx
    mov al, ah
    cbw
    add ax, cx
    shl ax, 1                   ; AX = 2 (z0 + sx + sy)
    mov cl, 3
    shl dx, cl
    sub dx, ax
    add dx, [bx + BZG_Y0]
    sub dx, 5
.y:
    xchg ax, dx
    stosw                       ; y
    pop cx
    loop .way
    ret
.fld:                           ; a FIELD way (141.28.10): x marked, y at the
    xor word [di - 2], 1        ; ground's height
    mov cl, 3
    shl dx, cl
    add dx, [bx + BZG_Y0]
    sub dx, 5
    jmp short .y
; 7 CELLS (SPEC.md 141.15.6): each cell as in RAM but two fields, each stored
; as its difference from the RULE: a VOID cell's z0 as z0 - rule_z0 (8 bits),
; and every cell's SAFE bit XOR rule_safe.  The rule, as the tool builds the
; grid (bbcourse.cells_rule is this routine's model):
;   V = a cell's lowest corner + 73h, z0 + 2 min(0, sx) + 2 min(0, sy) + 73h
;       in 8 bits (z0 QUARTER units, SPEC.md 141.48.3), UNSIGNED, for a cell
;       that is not VOID; FFh for a VOID cell and outside the grid
;   rule_z0 = the least V within two tiles (Chebyshev in wx and wy) + 81h:
;       the least corner less 12 (NEAR), or FFh + 81h = -128 (OPEN).  The bias
;       makes OPEN's value the sentinel's and the order the corners' for every
;       corner a NEAR cell can hold (-116 .. 127; -116's NEAR z0 IS -128)
;   rule_safe = a FLOOR cell with sx = sy = 0 and OBS clear, whatever its
;       neighbours (141.10.4.3, 2026-11-23: a respawn is the centre at rest)
; The 5 x 5 least is SEPARABLE: A = the least V on the wx diagonal's 5 cells
; through a cell, then the least A on the wy diagonal's.  In the grid's rows
; a wx step is (row + 1, k + p) and a wy step (row + 1, k + p - 1), p the
; row's parity (SMIN + row, AND 1), so each reaches 2 rows and a cell either
; way.  The A rows are scratch in bz_boxbuf, BZ_CXRW bytes a row with a pad
; (FFh) either side of KW cells, in a window that slides down the buffer and
; is copied back to its start at the end.  Iteration j = 0 .. NROWS + 3 holds
; A rows j - 6 .. j + 2: it sets row j + 2 to FFh; lays each non-VOID cell of
; grid row j into A rows j - 2 .. j + 2 and XORs its SAFE; then takes A rows
; j - 6 .. j - 2 for each VOID cell of grid row j - 4.  The rule reads only
; fields the form does not change (a VOID cell's z0 and every SAFE bit are the
; two it never reads), so its order is free.  NROWS and KW count; the A
; writes stay inside the window (one cell either side of KW, the pads), and
; the grid writes inside the slot, whatever the bytes; SAFE reads its own
; cell alone (141.10.4.3, 2026-11-23: it read the four edge neighbours, in
; bz_cxsafe, until then).  DS = ours (the A rows), ES = the part; the frame
; is SS:BP.  Under the 0.19 s priced on PEAK with bz_cxsafe (141.15.6).
BZ_CXRW     equ 44              ; an A row's stride: a pad, KW cells, a pad (1,280 px)
BZ_CXNS     equ 4 * BZ_BOXB / BZ_CXRW   ; the A rows bz_boxbuf holds
%if BZ_CXRW < BZ_KWMAX + 2 || BZ_CXNS < 10 || BZ_CXRW & 1
 %error "bz_cxcel: bz_boxbuf does not hold its window of A rows"
%endif
BZ_CXF_R    equ 0               ; A row j - 6's first byte (its left pad)
BZ_CXF_J    equ 2               ; j
BZ_CXF_P    equ 4               ; row j's parity
BZ_CXF_RS   equ 6               ; 4 KW: a grid row's bytes
BZ_CXF_G    equ 8               ; grid row j
BZ_CXF_N    equ 10              ; NROWS
BZ_CXF_KW   equ 12              ; KW
BZ_CXF      equ 14
%if BZ_CXF != 14
 %error "bz_cxcel: .out's add sp is the frame's size"
%endif
bz_cxcel:
    mov bx, [es:BZC_GRID]
    mov cx, [es:bx + BZG_KW]
    mov dx, cx
    shl dx, 1
    shl dx, 1                   ; DX = 4 KW
    mov ax, [es:bx + BZG_SMIN]
    and ax, 1                   ; AX = p, row 0's
    push cx                     ; KW
    push word [es:bx + BZG_NROWS]       ; N
    push di                     ; G: grid row 0, the slot
    push dx                     ; RS
    push ax                     ; P
    xor ax, ax
    push ax                     ; J
    mov di, bz_boxbuf
    push di                     ; R
    mov bp, sp
    mov cx, 9 * BZ_CXRW / 2     ; A rows -6 .. 2: FFh
.fill:
    push es
    push ds
    pop es
    mov ax, 0FFFFh
    rep stosw
    pop es
    mov bx, [bp + BZ_CXF_P]     ; BX = p, both passes'
; row j: lay each cell that is not VOID into the A rows j - 2 .. j + 2
    mov ax, [bp + BZ_CXF_J]
    cmp ax, [bp + BZ_CXF_N]
    jae .gat                    ; (past the grid: no row j)
    mov si, [bp + BZ_CXF_G]
    mov di, [bp + BZ_CXF_R]
    add di, 6 * BZ_CXRW + 1     ; A row j, cell 0
    mov ch, [bp + BZ_CXF_KW]
    mov cl, 4
.sc:
    mov ax, [es:si + 2]         ; AL = surface : kind, AH = flags
    test al, 15
    jz .scn                     ; VOID: no corner
    and al, 15                  ; SAFE (141.10.4.3): a FLOOR, OBS clear,
    cmp al, 1                   ; sx = sy = 0 - XOR rule_safe into its
    jne .sk                     ; flags.  No neighbour is read (2026-11-23)
    test ah, BZ_FL_OBS          ; a prop's cell: never SAFE
    jnz .sk
    cmp byte [es:si + 1], 0
    jne .sk
    xor byte [es:si + 3], BZ_FL_SAFE
.sk:
    test byte [es:si + 2], 0ch  ; D3: a SPLIT cell (kind 4 - 15): its V by its
    jnz .ssp                    ; records (141.24.5.3); 141.28.2: a FIELD's, its z0's
    mov dx, [es:si]             ; DL = z0, DH = sy : sx
    call .v
.ly:                            ; AL = V, what this cell lays
    cmp [di + 2 * BZ_CXRW + 1], al      ; A(j + 2, k + 1)
    jbe .s1
    mov [di + 2 * BZ_CXRW + 1], al
.s1:
    cmp [bx + di + BZ_CXRW], al         ; A(j + 1, k + p)
    jbe .s2
    mov [bx + di + BZ_CXRW], al
.s2:
    cmp [di], al                        ; A(j, k)
    jbe .s3
    mov [di], al
.s3:
    cmp [bx + di - BZ_CXRW - 1], al     ; A(j - 1, k + p - 1)
    jbe .s4
    mov [bx + di - BZ_CXRW - 1], al
.s4:
    cmp [di - 2 * BZ_CXRW - 1], al      ; A(j - 2, k - 1)
    jbe .scn
    mov [di - 2 * BZ_CXRW - 1], al
.scn:
    add si, 4
    inc di
    dec ch
    jnz .sc
; row j - 4: each VOID cell's z0, from the A rows j - 6 .. j - 2
.gat:
    cmp word [bp + BZ_CXF_J], 4
    jb .nx
    mov si, [bp + BZ_CXF_RS]
    shl si, 1
    shl si, 1
    neg si
    add si, [bp + BZ_CXF_G]     ; grid row j - 4 (its parity is row j's)
    mov di, [bp + BZ_CXF_R]
    add di, 2 * BZ_CXRW + 1     ; A row j - 4, cell 0
    mov cx, [bp + BZ_CXF_KW]
.ga:
    test byte [es:si + 2], 15
    jnz .gan                    ; not VOID: its z0 is stored as it is
    mov al, [di - 2 * BZ_CXRW + 1]      ; A(s - 2, k + 1)
    cmp al, [bx + di - BZ_CXRW]         ; A(s - 1, k + p)
    jbe .g1
    mov al, [bx + di - BZ_CXRW]
.g1:
    cmp al, [di]                        ; A(s, k)
    jbe .g2
    mov al, [di]
.g2:
    cmp al, [bx + di + BZ_CXRW - 1]     ; A(s + 1, k + p - 1)
    jbe .g3
    mov al, [bx + di + BZ_CXRW - 1]
.g3:
    cmp al, [di + 2 * BZ_CXRW - 1]      ; A(s + 2, k - 1)
    jbe .g4
    mov al, [di + 2 * BZ_CXRW - 1]
.g4:
    add al, 81h                 ; the least corner - 12, or FFh + 81h = -128
    add [es:si], al             ; z0 = the stored difference + rule_z0
.gan:
    add si, 4
    inc di
    loop .ga
.nx:
    mov ax, [bp + BZ_CXF_RS]
    add [bp + BZ_CXF_G], ax
    xor byte [bp + BZ_CXF_P], 1
    mov ax, [bp + BZ_CXF_N]
    add ax, 4
    inc word [bp + BZ_CXF_J]
    cmp [bp + BZ_CXF_J], ax     ; j = 0 .. NROWS + 3
    jae .out
; the window moves down a row; at the buffer's end, rows j - 6 .. j + 1 go
; back to its start
    mov si, [bp + BZ_CXF_R]
    add si, BZ_CXRW
    mov di, si
    cmp si, bz_boxbuf + (BZ_CXNS - 9) * BZ_CXRW
    jbe .fit
    push es
    push ds
    pop es
    mov di, bz_boxbuf
    mov cx, 4 * BZ_CXRW
    rep movsw
    pop es
    mov di, bz_boxbuf
.fit:
    mov [bp + BZ_CXF_R], di
    add di, 8 * BZ_CXRW         ; row j + 2: FFh
    mov cx, BZ_CXRW / 2
    jmp .fill
.out:
    add sp, 14                  ; BZ_CXF: the frame's seven words (spelled as
    ret                         ; a number, which tools/stkbalance.py reads)
.v:                             ; DL = z0, DH = sy : sx (CL = 4) -> AL = V,
    mov al, 73h                 ; z0 + 2 min(0, sx) + 2 min(0, sy) + 73h, in
    add al, dl                  ; quarter units (SPEC.md 141.48.3).  Clobbers
    test dh, 8                  ; DX
    jz .lx
    mov dl, dh
    or dl, 0F0h                 ; sx < 0
    add al, dl
    add al, dl
.lx:
    sar dh, cl                  ; DH = sy
    jns .lv
    add al, dh
    add al, dh
.lv:
    ret
.ssp:                           ; D3: a split cell's V, the least of its
    mov al, [es:si + 2]         ; records' that are not VOID (FFh: none, or
    and al, 15                  ; records bz_drec refuses) - or a FIELD cell's,
    cmp al, BZ_KFIELD           ; z0 + 73h (SPEC.md 141.28.2: its +1 is not
    jne .ssq                    ; slopes)
    mov dl, [es:si]
    xor dh, dh
    call .v
    jmp .ly
.ssq:
    push si
    push cx
    mov al, [es:si + 2]
    and al, 15
    mov ah, 0ffh
    call bz_drec                ; SI = its records
    jc .sx
    mov ch, 2
    cmp al, BZ_KQ
    jne .sr
    mov ch, 4
.sr:
    test byte [es:si + 2], 15
    jz .sn
    mov dx, [es:si]
    call .v
    cmp al, ah
    jae .sn
    mov ah, al
.sn:
    add si, 4
    dec ch
    jnz .sr
.sx:
    mov al, ah
    pop cx
    pop si
    jmp .ly

