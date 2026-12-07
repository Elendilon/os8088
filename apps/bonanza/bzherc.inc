; =============================================================================
; apps/bonanza/bzherc.inc - THE HERCULES MADE AT THE FETCH (SPEC.md 142.11.3):
; bz_hgen, bz_hxlat (with bz_hxball, bz_hxents, bz_hxrows) and bz_hxshs,
; assembled into the LOAD PART (bzload.asm, SPEC.md 142.60) - moved whole out
; of bonanza.asm, whose thunks of the same names far-call them.  BZ_HTAB is
; the package's bss (bz_boxbuf) and XLAT reads it through DS, the package's,
; as before.
; =============================================================================
; -----------------------------------------------------------------------------
; THE HERCULES MADE AT THE FETCH (SPEC.md 142.11.3).  A Hercules byte is the
; CGA byte with each 2-bit pixel c replaced by herc_pair(c, line, column): 00
; for 0, 11 for 3, and for 1 or 2, 10 where line + column is even and 01 where
; it is odd.  Every block, ball row and squash or shatter row starts on a
; 4-pixel world column, so only the PARITY p of a byte's line chooses, and
; BZ_HTAB[256 p + b] is the byte b translated: two 256-byte tables.
;
; bz_hgen - BUILD BZ_HTAB into the first 512 bytes of bz_boxbuf, which nothing
; uses until the bracket starts.  Per byte, bitwise rather than per pixel: a
; field is MID (1 or 2) where its two bits differ, m = those fields' 11s, and
; the byte is b ^ ((b ^ P) & m) with P the parity's mid pattern - 10 01 10 01
; (99h) for p = 0, 01 10 01 10 (66h) for p = 1, which is NOT 99h.  The tool's
; bbcourse.htab() is the same table; bonanzaring's Hercules oracle checks this
; one by its picture (SPEC.md 142.11.17.2).  DS = ours.  Preserves nothing.
; -----------------------------------------------------------------------------
bz_hgen:
    mov di, bz_boxbuf
    mov dl, 99h                 ; P for p = 0
.p:
    xor cx, cx                  ; CL = b, 0 .. 255
.b:
    mov al, cl
    mov ah, al
    shr ah, 1
    xor ah, al
    and ah, 55h                 ; each mid field's low bit
    mov bh, ah
    shl ah, 1
    or ah, bh                   ; AH = m
    mov bh, al
    xor bh, dl
    and bh, ah
    xor al, bh                  ; AL = b ^ ((b ^ P) & m)
    mov [di], al
    inc di
    inc cl
    jnz .b
    not dl                      ; 99h -> 66h: the second table; 66h -> 99h: done
    cmp dl, 66h
    je .p
    ret

; -----------------------------------------------------------------------------
; bz_hxlat - translate the fetched course and ball parts IN PLACE through
; BZ_HTAB (SPEC.md 142.11.3), on the Hercules, before the bracket:
;   the course's blocks, BLKOFF .. BLKOFF + 16 N: a block line is ONE WORD, its
;     index in the block the line, so the table changes every two bytes (8
;     lines a block, even: one run of 8 N rows of 2 bytes from table 0);
;   the ball's ROLL frames: frame f's row r through ((f >> 3) + r) & 1, so each
;     run of 8 frames is 128 rows of 5 bytes from table (f >> 3) & 1;
;   the FRAME half of each squash, shatter and stretch entry (frame x shift
;     x parity copy p x (mask 80, frame 80)): 16 rows from table p;
;   a PLATFORM's sprite (wave 3, SPEC.md 142.12.6.4): parity copy p x (mask
;     144, frame 144), the frame's row r through table (p + r) AND 1.
; Every ball part this launch fetched (bz_bsegs, wave 4), each the same way.
; Masks and the shadow are the same bytes on both cards and are not touched.
; XLAT reads DS:BX + AL, so DS = OURS (the table, in our bss) and the part is
; ES (`es lodsb`, `stosb`, SI = DI): on kern_mega ES is the part's own
; selector, written whole at offsets under its length, as op_fetch's expand
; already writes it; nothing through CS (SPEC.md 142.11.14).  DS = ours.
; Preserves nothing; ES is left the ball's (bz_launch saves and restores it).
; -----------------------------------------------------------------------------
bz_hxlat:
    mov bx, bz_boxbuf           ; BX = table 0, BP = the toggle to table 1 and
    lea bp, [bx + 256]          ; back: table 0 ^ table 1, two byte bases 256
    xor bp, bx                  ; apart (any alignment)
%if BZ_PATH_NPAD
    cmp byte [bz_phre], 0       ; a HELD pathway was translated when it was
    jne .noplat                 ; fetched: the balls alone (142.22.7)
%endif
    mov es, [bz_mseg]           ; the course: 8 N rows of 2 bytes (its PICTURE part)
    mov si, [es:BZC_BLKOFF]
    mov cx, [es:BZC_NBLK]
    shl cx, 1
    shl cx, 1
    shl cx, 1
    mov dl, 2
    call bz_hxrows
%if BZ_NCRS2 + BZ_NSHC
    mov es, [bz_cseg]           ; (the sprites: the WORLD part, 142.30.5)
%endif
    mov cx, [es:BZC_NPROP]      ; the PLATFORMS' sprites (SPEC.md 142.12.6.4):
    mov di, [es:BZC_PROPOFF]    ; parity copy p's frame half, row r through
    jcxz .noplat                ; table (p + r) AND 1 (BX is table 0 here: the
.prec:                          ; blocks' run is even)
    cmp byte [es:di + BZP_KIND], BZ_PK_PLATFORM
    jne .pnext
    push cx
    push di
    mov si, [es:di + BZP_PSPR]
    mov dl, BZ_PLW / 4
    add si, BZ_PLH * BZ_PLW / 4 ; past copy 0's mask
    mov cx, BZ_PLH              ; (even: back on table 0)
    call bz_hxrows
    add si, BZ_PLH * BZ_PLW / 4 ; past copy 1's mask
    xor bx, bp                  ; copy 1's first row: table 1
    mov cx, BZ_PLH
    call bz_hxrows
    xor bx, bp                  ; (table 0 again)
    pop di
    pop cx
    jmp short .noplat           ; (ONE sprite, every lift's: SPEC.md 142.12.4.7)
.pnext:
    add di, BZ_PROPREC
    loop .prec
.noplat:
    cmp byte [bz_bform], 0      ; the three HELD balls (142.25.5.2): translated
    jne .nbr                    ; ONCE, then marked so (bz_bget)
    inc byte [bz_bform]
    mov di, bz_bsegs
.nb:
    push di
    mov es, [di]
    call bz_hxball
    pop di
    inc di
    inc di
    cmp di, bz_bsegs + 2 * BZ_NMAT
    jb .nb
.nbr:
    ret
; ES = a ball part: its roll frames, squash and shatter entries (BP the toggle)
bz_hxball:
    mov bx, bz_boxbuf           ; (table 0 for its first row)
    mov si, BZ_BAL_FRMOFF
    mov dl, BZ_BAL_RB
    mov dh, BZ_BAL_FRAMES / 8
.roll:
    mov cx, 8 * BZ_BAL_ROWS     ; (even: the run ends on its first table)
    call bz_hxrows
    xor bx, bp                  ; the next run's first row: the other table
    dec dh
    jnz .roll
    mov si, BZ_BAL_SQOFF        ; the squash entries
    mov al, BZ_BAL_NSQ
    call bz_hxents
    mov si, BZ_BAL_SHAOFF       ; ...and glass's shatter entries or rubber's
    mov al, [es:BZB_NSHA]       ; stretch (wave 6), one table at the same
    add al, [es:BZB_NSTR]       ; offset: +12 and +14 count them, never both
; AL = frames of entries at SI: each frame's BZ_BAL_SHIFTS entries, ONE line
; parity copy each (SPEC.md 142.38.10), every frame half 16 rows from table 0
bz_hxents:
    mov ah, BZ_BAL_SHIFTS       ; (one parity copy each, SPEC.md 142.38.10)
    mul ah
    or ax, ax
    jz .out
    mov dh, al                  ; (at most 4 x 8 entries)
    mov bx, bz_boxbuf
.ent:
    add si, BZ_BAL_ENT / 2      ; past the mask half to the frame half
    mov cx, BZ_BAL_ROWS
    call bz_hxrows              ; (even: back on the copy's own table)
    dec dh
    jnz .ent
.out:
    ret

%if BZ_NSHC
; -----------------------------------------------------------------------------
; bz_hxshs - SPEC.md 142.30.12.5: a SHEETED course's sheets past 0, each one's
; blocks through BZ_HTAB as bz_hxlat translates sheet 0's (the lifts' sprites
; are the world part's, translated once; the blocks are the same in every
; sheet, at the same offsets).  None on any other course ([bz_shn] 0).  Each
; through the sheet's own segment (kern_mega: its selector, op_seg's):
; nothing computed on it.  (The VGA's, bz_vshs, stays resident: it far-calls
; the VGA part.)  Preserves nothing.
; -----------------------------------------------------------------------------
bz_hxshs:
    mov cl, [bz_shn]
    mov di, bz_shseg + 2
.s:
    dec cl
    jle .out                    ; (0 or 1 sheets: none past 0)
    push cx
    push di
    mov bx, bz_boxbuf           ; (bz_hxlat's tables, made by bz_hgen)
    lea bp, [bx + 256]
    xor bp, bx
    mov es, [di]
    mov si, [es:BZC_BLKOFF]
    mov cx, [es:BZC_NBLK]
    shl cx, 1
    shl cx, 1
    shl cx, 1
    mov dl, 2
    call bz_hxrows
    pop di
    pop cx
    inc di                      ; (the next sheet's: CL counts them down)
    inc di
    jmp short .s
.out:
    ret
%endif

; ES:SI = the first byte, CX = rows (at least 1) of DL bytes, BX = the first
; row's table, BP = the toggle: each byte through the table, each row then the
; other table.  Out: SI past the last byte, BX the next row's table.  Clobbers
; AX, CX, DI.
bz_hxrows:
    mov di, si
.r:
    mov ah, dl
.b:
    es lodsb
    xlat
    stosb
    dec ah
    jnz .b
    xor bx, bp
    loop .r
    ret
