; =============================================================================
; apps/bonanza/bzdat.inc - BONANZA.DAT's WHOLE-FILE CHECKS (SPEC.md 142.14.17
; item 6, 142.22.5.1): bz_dchk, bz_dslots and bz_dzero, assembled into the
; LOAD PART (bzload.asm, SPEC.md 142.60.6) - moved whole out of bonanza.asm,
; whose thunks of the same names far-call them.  They run when the file is
; read (the entry, and each save's merge, on the desktop), never in a frame.
; bz_dat and every BZD_ constant are the package's, through bzlink.inc.
; =============================================================================
; bz_dchk - BONANZA.DAT's header and entries in [bz_dat], checked IN FULL
; (SPEC.md 142.14.17 item 6, 142.22.5.1): `BZ` (+2 `S6`: bz_dload matched it
; with the length); the count it was written with 1 - BZD_NENT; +6 - +7 zero
; (+5, the physics, any value: bz_dnorm judges it, 142.16.9); every entry's
; falls at most 9,999; every EMPTY entry (key 0) all zero.  The keys are
; bz_dnorm's, the slots bz_dslots'.  -> CL = 1 it passes, 0 it is refused
; whole.  Clobbers AX, SI.
bz_dchk:
    xor cl, cl
    cmp word [bz_dat], 'BZ'     ; (+2 `S6`: bz_dload matched it with the
    jne .out                    ; length)
    mov al, [bz_dat + 4]
    dec al
    cmp al, BZD_NENT
    jae .out
    cmp word [bz_dat + 6], 0
    jne .out
    mov si, bz_dat + BZD_ENT
.e:
    cmp word [si + 4], BZ_FALLMAX
    ja .out
    cmp word [si], 0
    jne .n
    mov ax, [si + 2]
    or ax, [si + 4]
    jnz .out
.n:
    add si, BZD_ENTB
    cmp si, bz_dat + BZD_SLOT
    jb .e
    inc cx
.out:
    ret

; bz_dslots - each SLOT judged alone (BZS6, SPEC.md 142.22.5.1): EMPTIED when
; its lives are over BZ_LVMAX (142.55), +1 has a bit but the mode's, +3 is not zero,
; a route TAKEN is not one OPENED, its exits found or its bests past the
; pathway's PADS (at or past BZ_PATH_NPAD) are not zero, +20 is not this
; build's pathway VERSION, or - it having lives - pad 0 is not open, its pad
; is not one of the pathway's (BZD_NPAD), or - TIMED - its pad is not open
; (EXPLORE rests on any pad: every one is open to it, none in the open set).
; An empty slot (lives 0) keeps its exits found.  Then each pad's exits found
; are masked to the exits of the course it plays (BZ_PAD_EXITS).  Preserves
; all but the flags.  IN THE LOAD PART (SPEC.md 142.60.6): entered with DL =
; [bz_pcount] and BP = bz_pexits, both the image's, which the part cannot
; name (bzlink.inc names the bss); the thunk passes them.
bz_dslots:
    push ax
    push bx
    push cx
    push di
    push si
    mov si, bz_dat + BZD_SLOT
    mov bl, BZD_NSLOT
.s:
    mov al, [si]                ; lives (a LIFE pickup's: up to BZ_LVMAX, 142.55)
    cmp al, BZ_LVMAX
    ja .bad
    test byte [si + 1], 0feh    ; (+1: bit 0 the MODE, 8c)
    jnz .bad
    cmp byte [si + 3], 0
    jne .bad
    mov ax, [si + BZD_SROPN]    ; a route taken was opened: TAKEN & ~OPENED
    not ax
    test ax, [si + BZD_SRTAK]
    jnz .bad
    mov ax, [si + BZD_SROPN + 2]
    not ax
    test ax, [si + BZD_SRTAK + 2]
    jnz .bad
    mov al, dl                  ; the exits found and the bests of pads that
    cbw                         ; are not here are zero (the map's count,
    shl ax, 1                   ; DATA: SPEC.md 142.58.36)
    lea di, [si + BZD_SEXIT]
    add di, ax
    mov cx, BZ_PAD_MAX * 2
    sub cx, ax
    shr cx, 1                   ; (the words past the pads)
    push cx
    call bz_dzero
    pop cx
    jnz .bad
    lea di, [si + BZD_SBEST]
    add di, ax
    call bz_dzero
    jnz .bad
    cmp word [si + BZD_SVER], BZ_PATH_VER ; this build's pathway VERSION (an
    jne .bad                    ; all-zero slot's emptying changes nothing)
    cmp byte [si], 0
    je .n
    test byte [si + BZD_SOPEN], 1 ; a game with lives has pad 0 open ...
    jz .bad
    mov al, [si + BZD_SPAD]     ; ...its pad one of the pathway's (the
    cmp al, dl                  ; loop indexes the part's tables by it) ...
    jae .bad
    test byte [si + 1], 1       ; ...and, TIMED, an open one (EXPLORE plays
    jnz .n                      ; any pad, 142.19.8: none of them in the set)
    push bx
    call bzo_dwbit              ; AL the mask, BX the byte
    test al, [si + bx + BZD_SOPEN]
    pop bx
    jnz .n
.bad:
    mov di, si
    push es
    push ds
    pop es
    mov cx, BZD_SLOTB / 2
    xor ax, ax
    rep stosw
    mov al, BZD_NSLOT           ; ...and its LIVES GIVEN (142.55): slot
    sub al, bl                  ; NSLOT - BL's 6 bytes
    mov ah, BZD_LIFEB
    mul ah
    add ax, bz_dat + BZD_LIFE
    xchg ax, di
    xor ax, ax
    stosw
    stosw
    stosw
    pop es
.n:
    push si                     ; each pad's exits found masked to its
    lea cx, [bp + 2 * BZ_PAD_MAX] ; (the table's end: CX is free here)
    mov di, bp                  ; course's (142.22.5.1: the course on a pad
.x:                             ; can change under its progress)
    mov ax, [di]
    and [si + BZD_SEXIT], ax
    inc si
    inc si
    inc di
    inc di
    cmp di, cx                  ; (every pad's word: past the map's they
    jb .x                       ; are 0, and those words are already zero)
    pop si
    add si, BZD_SLOTB
    dec bl
    jnz .s
    pop si
    pop di
    pop cx
    pop bx
    pop ax
    ret

; bz_dzero - ZF = 1 when the CX words at DS:DI are all zero (CX 0: they are).
; Preserves all but CX, DI.
bz_dzero:
    push ax
    xor ax, ax                  ; (ZF = 1 for CX = 0)
.l:
    jcxz .out
    mov ax, [di]
    inc di
    inc di
    or ax, ax
    jnz .out
    dec cx                      ; (ZF = 1 when it reaches 0)
    jmp short .l
.out:
    pop ax
    ret

; bzo_dwbit - the package's bz_dwbit (bonanza.asm), which the part cannot call:
; AL = a bit 0 - 31 -> AL the mask, BX the byte.  Clobbers CX.
bzo_dwbit:
    mov cl, al
    and cl, 7
    shr al, 1
    shr al, 1
    shr al, 1
    xor ah, ah
    mov bx, ax
    mov al, 1
    shl al, cl
    ret
