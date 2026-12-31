; =============================================================================
; os8088 - apps/flipper/ffcode.inc - the game's own parts unpacked: 8086 code by what each
; byte of it is, and the Hercules's module told by the CGA's (FLIPPER-SPEC 126.16;
; tools/ffcode.py is the packer, the formats' own words and the reference)
;
; %included by flipper.asm behind ffunz.inc, whose stream, table maker and tables B these
; are. Labels are fpc_*.
;
; An instruction is made at a time: its opcode by table A, and what belongs to it by four
; tables more, for which 3KB are wanted. They stand in the output's own place, where it
; ends in zeros or has a hole of them; what is behind the hole is made in front of it and
; moved. So DS = ES = the output's segment while it is made, and the stream, brought to
; just before the tables, is in it too.
; =============================================================================
FPC_ROOM    equ 5 * 512         ; the tables, in this order: MR, B, HI, LO, A
FPC_PAD     equ 12              ; bytes at a stream's end that no symbol begins in
FPC_MR      equ 1               ; what is behind an opcode (fpc_kinds): a byte that says more,
FPC_LO      equ 2               ; a word's low byte or a short jump,
FPC_B       equ 4               ; a constant's byte, or its high one,
FPC_HI      equ 8               ; an address's high byte;
FPC_F6      equ 16              ; ...and if the byte that says more has bits 4 or 5, none of it

; fpc_unpack - fpk_unpack's, for any stream of the package: BP:SI = CX bytes, ES:0 = where it
; goes (DI = 0), DX = its bytes there; DS = ours. CF = 1: it is not one. Nothing is written past
; DX. Clobbers all but DS, ES
fpc_unpack:
    push ds
    mov ds, bp
    mov al, [si]
    mov bx, [si + 1]
    pop ds
    cmp al, 1
    je .code
    jmp fpk_unpack
.code:
    sub cx, bx
    ja .two
    je fpc_code
.no:
    stc
    ret
.two:                           ; A MODULE AND ITS DIFFERENCE: CX bytes behind the first
    push dx
    push cx
    add bx, si
    push bx
    push ds
    mov ds, bp
    mov di, [bx]                ; where the other module goes, and the lists
    mov ax, [bx + 2]
    pop ds
    push ax
    push di
    sub dx, cx                  ; (the second stream may lie at the room's end)
    jb .bad
    sub dx, di
    jb .bad
    call fpc_code
.bad:
    pop ax
    pop di
    pop si
    pop cx
    pop dx
    jc .r
    push ax
    push di
    push dx
    sub dx, di
    jb .bad3
    lodsw                       ; (SI, four on)
    lodsw
    sub cx, 4
    jb .bad3
    call fpk_unpack
.bad3:
    pop cx
    pop bx
    pop dx
    jc .r
    push cx
    push dx
    push bx
    call OSAPI_CPU_INFO         ; THE CODE THAT DOES IT IS THE LISTS' FIRST BYTES
    pop bx                      ; (ffdiff.asm)
    mov dx, es
    OS88_CODESEL dx, ah
    mov ax, dx
    pop dx
    pop cx
    push cx
    push cs
    call .there
    pop cx
    jc .r
    sub cx, di                  ; ...and what is left are zeros
    xor ax, ax
    rep stosb
.r:
    ret
.there:
    push ax
    push bx
    retf

; -----------------------------------------------------------------------------
; fpc_code - the code stream at BP:SI to ES:DI, DX = the room there; DS = ours. CF = 1: it
; is not one. Keeps BP, DS, ES
; -----------------------------------------------------------------------------
fpc_code:
    push bp
    push ds
    push es
    mov cx, bp
    mov bp, sp
    push ds
    pop es                      ; ES = ours while the tables are made
    mov ds, cx
    cld
    add dx, di
    push dx                     ; [bp - 2] = the room's end
    push word [si + 5]          ; [bp - 4] = the hole's place, from
    push di                     ; [bp - 6] = the start
    mov bx, dx
    sub bx, FPC_ROOM
    jb .bad0
    and bx, 0FE00h              ; BX = the tables
    push bx                     ; [bp - 8]
    mov al, bh
    shr al, 1
    mov [es:..@fpc_mr + 1], al  ; (WRITES CODE, through a data selector, before it runs)
    inc ax
    mov [es:..@fpc_b + 1], al
    inc ax
    mov [es:..@fpc_h + 1], al
    inc ax
    mov [es:..@fpc_l + 1], al
    inc ax
    mov [es:..@fpc_a + 1], al
    dec bh                      ; ...before them the opcodes' kinds
    mov [es:..@fpc_k + 1], bh
    mov [es:..@fpk_e2 + 2], bx
    mov ax, di
    add ax, [si + 3]
    jc .bad0
    mov [es:..@fpc_e1 + 2], ax  ; where the output ends
    mov [es:..@fpc_e2 + 2], ax
    add ax, 8                   ; (an instruction may go over it)
    jc .bad0
    cmp bx, ax
    jb .bad0
    mov cx, [si + 1]
    mov ax, bx
    sub ax, cx                  ; ...and before those the stream
    jb .bad0
    cmp ax, di
    jae .room
.bad0:
    jmp .bad
.room:
    sub bx, FPC_PAD
    mov [es:..@fpc_s + 2], bx
    xchg ax, di
    push di
    mov es, [bp]
    rep movsb
    pop si
    push es
    pop ds                      ; DS = the output's, as it stays
    mov es, [bp + 2]
    mov al, [si + 7]
    xor ah, ah
    add si, 8
    mov bx, si                  ; BX = the first codes, SI = the offsets
    add si, 48
    lea dx, [si - 512]
    mov [es:fpk_own], dx
    add si, ax
    add si, ax
    inc ah
    push ax                     ; [bp - 10] = table B's symbols
    mov di, [bp - 8]            ; (CX = 0: the tables begin at a byte)
    mov ax, 5
.table:                         ; five of table A's kind, made in ours and taken to their place
    push ax
    push di
    mov dx, 512
    mov di, fpk_cur + 8
    call .made
    pop di
    pop ax
    jc .bad0
    push si
    push cx
    push ds
    push es
    pop ds
    pop es
    mov si, fpk_a
    mov cx, 256
    rep movsw
    push ds
    push es
    pop ds
    pop es
    pop cx
    pop si
    dec ax
    jnz .table
    mov dx, [bp - 10]
    mov di, fpk_cur
    call .made
    jc .bad0
    push si
    push cx
    mov ds, [bp + 2]
    mov es, [bp]
    mov di, [bp - 8]
    sub di, 256
    mov dl, 8
.row:
    mov si, fpc_kinds
.kind:
    lodsb
    mov cx, 7
    and cl, al
    inc cx
    shr al, 1
    shr al, 1
    shr al, 1
    rep stosb
    cmp si, fpc_kinds + 4       ; (0 to 3Fh are eight times the same)
    jne .past
    dec dl
    jnz .row
.past:
    test di, 255
    jnz .kind
    pop cx
    pop si
    push es
    pop ds
    mov di, [bp - 6]
    jmp short .top

.made:                          ; a table's first codes from BX to DI, and the table
    push cx
    mov cx, 4
    push di
    xchg si, bx
    rep movsw
    xchg si, bx
    pop di
    pop cx
    push bx
    push bp
    mov bp, di
    call fpk_table
    pop bp
    pop bx
    ret

.in:                            ; (it ends inside a byte)
    add cl, 8
.lit:
    stosb
    mov bl, al
..@fpc_k:
    mov bh, 0
    mov dl, [bx]
    or dl, dl
    jnz .more
.top:
..@fpc_s:
    cmp si, strict word 0
    ja .bad1
..@fpc_e1:
    cmp di, strict word 0
    jae .full
    mov bx, [si]
    shr bx, cl
..@fpc_a:
    mov bh, 0
    shl bx, 1
    mov ax, [bx]                ; (as FPK_LOOK's)
    sub cl, ah
    jc .same
    inc si
    jmp short .lit
.bad1:
    jmp .bad

.more:
    shr dl, 1
    jnc .rest
..@fpc_mr:
    mov bh, 0
    call .byte
    test dl, FPC_F6 >> 1
    jz .mod
    test al, 30h
    jz .mod
    xor dl, dl
.mod:
    cmp al, 0C0h
    jae .rest
    push dx
    mov dl, FPC_B >> 1
    test al, 0C0h
    js .word
    jnz .disp
    and al, 7
    cmp al, 6
    jne .none
.word:
    mov dl, (FPC_LO | FPC_HI) >> 1
.disp:
    call .those
.none:
    pop dx
.rest:
    mov ax, .top
    push ax
.those:                         ; what DL says, of the three
    shr dl, 1
    jnc .nlo
..@fpc_l:
    mov bh, 0
    call .byte
.nlo:
    shr dl, 1
    jnc .nb
..@fpc_b:
    mov bh, 0
    call .byte
.nb:
    shr dl, 1
    jnc .br
..@fpc_h:
    mov bh, 0

.byte:                          ; one by the table BH says: AL, and it is stored
    mov ax, [si]
    shr ax, cl
    mov bl, al
    shl bx, 1
    mov ax, [bx]
    sub cl, ah
    jc .bin
    inc si
    stosb
.br:
    ret
.bin:
    js .bl
    call .flag                  ; (one without a code: its 8 bits)
    call .eight
    stosb
    ret
.bl:
    add cl, 8
    stosb
    ret
.flag:                          ; past a code whose entry says 64 less
    sub cl, 64
    jnc .fl
    add cl, 8
    ret
.eight:                         ; AL = the next eight bits
    mov ax, [si]
    shr ax, cl
.fl:
    inc si
    ret

.full:
    jne .bad1
    mov bx, [bp - 6]
    add bx, [bp - 4]            ; BX = the hole
    jc .bad1
    mov cx, di
    sub cx, bx
    jb .bad1
    mov si, di
    mov di, [bp - 2]
    dec si
    dec di
    std                         ; what is behind it, to the room's end
    rep movsb
    cld
    inc di
    mov cx, di
    sub cx, bx
    mov di, bx
    xor ax, ax                  ; (CF = 0)
    rep stosb
    jmp short .out
.bad:
    stc
.out:
    mov sp, bp
    pop es
    pop ds
    pop bp
    ret

.same:                          ; a match, or an opcode without a code: fpk_unpack's
    js .in
    call .flag
    cbw
    dec ax
    jg .off
    or al, al
    jns .long
    call .eight
    jmp .lit
.long:
    call .eight
    xor ah, ah
    or al, al
    jnz .off
    call .eight
    mov dl, al
    call .eight
    mov ah, al
    mov al, dl
.off:
    mov bx, [si]
    shr bx, cl
    mov bh, fpk_bl >> 8
    sub cl, [cs:bx]
    jnc .o0
    jns .high
    add cl, 8
    dec si
.o0:
    inc si
    shl bx, 1
    mov bx, [cs:bx + fpk_bv - 2 * fpk_bl]
.copy:
    add bx, di
    xchg si, bx
    jnc .bad
    mov dx, di
    add dx, ax
    jc .bad
..@fpc_e2:
    cmp dx, strict word 0
    ja .bad
    xchg ax, cx
    rep movsb
    xchg ax, cx
    mov si, bx
    jmp .top
.high:
    call .flag
    push ax
    shl bx, 1
    mov bh, [cs:bx + fpk_bv - 2 * fpk_bl]
    cmp bh, 0FFh
    jne .low
    call .eight
    mov bh, al
.low:
    call .eight
    mov bl, al
    neg bx
    pop ax
    jmp short .copy

%macro FPC_K 2-*                ; a kind, opcodes; ...
 %rep %0 / 2
  %assign fpc_n %2
  %rep (fpc_n + 7) / 8
   %if fpc_n > 8
    db (%1) << 3 | 7
   %else
    db (%1) << 3 | (fpc_n - 1)
   %endif
   %assign fpc_n fpc_n - 8
  %endrep
  %rotate 2
 %endrep
%endmacro
FPC_W       equ FPC_LO | FPC_B
fpc_kinds:
    FPC_K FPC_MR, 4, FPC_B, 1, FPC_W, 1, 0, 2                       ; 00-3F, eight times
    FPC_K 0, 48, FPC_LO, 16                                         ; 40-7F
    FPC_K FPC_MR | FPC_B, 1, FPC_MR | FPC_W, 1, FPC_MR | FPC_B, 2, FPC_MR, 12, 0, 16
    FPC_K FPC_LO | FPC_HI, 4, 0, 4, FPC_B, 1, FPC_W, 1, 0, 6        ; A0
    FPC_K FPC_B, 8, FPC_W, 8, 0, 2, FPC_W, 1, 0, 1, FPC_MR, 2       ; B0
    FPC_K FPC_MR | FPC_B, 1, FPC_MR | FPC_W, 1, 0, 8, FPC_MR, 4, 0, 12 ; C6
    FPC_K FPC_LO, 4, FPC_B, 4, FPC_W, 2, 0, 1, FPC_LO, 1, 0, 10     ; E0
    FPC_K FPC_MR | FPC_B | FPC_F6, 1, FPC_MR | FPC_W | FPC_F6, 1, 0, 6, FPC_MR, 2
