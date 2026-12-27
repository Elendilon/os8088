; =============================================================================
; os8088 - apps/flipper/ffball4.inc - THE CGA'S BALL, EVERY FRAME AT FOUR SHIFTS
; (FLIPPER-SPEC 6.7, 120): shifted 0 to 3 world pixels, 6 bytes a row, made once out of the
; file's. Kept once and shifted as it is laid - ffball1.inc, the Hercules's - it was 38KB
; less and 1.0k to 1.9k clocks a roll frame more, and ESCAPEMENT's flips on a 4.77 MHz CGA had
; 16 or 17 late frames of 216 for 10 to 12: a CGA has the memory and has not the clocks.
; =============================================================================
FV_MASK     equ FFB_HEAD        ; the ball's segment: the four roll masks...
FV_ROLL     equ FV_MASK + 4 * FV_RSZ ; ...then the frames, four shifts each...
FV_BLURO    equ FV_ROLL + FFB_NROLL * 4 * FV_RSZ ; ...and each blur frame's mask and pixels, the same
FV_BALLE    equ FV_BLURO + FFB_NBLUR * 8 * FV_BSZ
%if FFB6_MOREC != FV_BALLE - FFB_HEAD - (FFB_NROLL + 1) * 4 * FV_RH - FFB_NBLUR * FV_BRAW
 %error "ffv_blinit: the claim is the chunk and FFB6_MOREC"
%endif

; ffv_blit goes on from here
    ; the mask's and the frame's first rows
    mov ax, [ffv_nfr]
    cmp ax, FFB_BLUR0
    jae .blur
    shl ax, 1
    shl ax, 1
    add al, [ffv_nsh]
    mov bx, FV_RSZ
    push dx
    mul bx
    pop dx
    add ax, FV_ROLL             ; AX = the frame at this shift
    mov si, ax
    mov al, [ffv_nsh]
    xor ah, ah
    mov bx, FV_RSZ
    push dx
    mul bx
    pop dx
    add ax, FV_MASK             ; AX = the mask at this shift
    mov bx, [ffv_ball0]
    jmp short .go
.blur:
    sub ax, FFB_BLUR0
    shl ax, 1
    shl ax, 1
    add al, [ffv_nsh]
    mov bx, 2 * FV_BSZ
    push dx
    mul bx
    pop dx
    add ax, FV_BLURO            ; AX = the mask; its pixels follow it
    mov si, ax
    add si, FV_BSZ
    mov bx, [ffv_ball0]
.go:
    add ax, bp                  ; (rows skipped at the top)
    add si, bp
    sub si, ax
    xchg ax, si                 ; SI = the mask, AX = frame - mask
    dec ax
    dec ax                      ; (the frame's word behind SI)
    mov cx, dx
    push ds
    pop es                      ; ES = the buffer's
    mov ds, bx                  ; DS = the frames from here
    mov bx, ax
..@ffv_t_blit0:
    cmp byte [es:ffv_under], 0
    jne .cov
    cmp cx, [es:ffv_sh]         ; all the frame's rows: BY ITS OUTLINE
    jne .plain0                 ; (FLIPPER-SPEC 90) - runs of rows of one shape,
    mov ax, [es:ffv_nfr]        ; a word the ball covers moved, one it has
    sub ax, FFB_BLUR0           ; nothing in passed over
    jae .ol
    mov ax, -1                  ; (the roll frames have one outline)
.ol:
    inc ax
    shl ax, 1
    shl ax, 1
    add al, [es:ffv_nsh]
    mov ah, FV_OLSZ
    mul ah
    add ax, ffv_ol
    mov bp, ax
    cmp byte [es:bp], 0FFh      ; (not worked out yet: ffv_xfill)
    je .plain0
    xor ch, ch
.run:
    mov ax, [es:bp]             ; AL = its code, AH = rows
    inc bp
    inc bp
    mov cl, ah
    jcxz .run1
    xor ah, ah
    shl ax, 1
    add ax, ffv_ol0
    jmp ax                      ; STKBALANCE-OK: into this routine's own runs
.run1:
    jmp .none
.plain0:
    jmp .plain
.cov:
    ; A ZONE AT A TIME (FLIPPER-SPEC 60.7), top one first: the rows above it
    ; plain, its rows covered - or plain, where the ball is in the middle
    ; the zone keeps nothing of. [ffv_cvl] = the next row's line, [ffv_cvn]
    ; = rows still to lay
    mov [es:ffv_cvn], cx
    mov bp, ffv_cz - Z_SIZE     ; (the first that ends below the row: there is always
    mov ax, [es:ffv_cvl]        ; one, if only Z_NONE, above which all is plain)
.zs:
    add bp, byte Z_SIZE
    cmp ax, [es:bp + Z_Y1]
    jae .zs
    mov [es:ffv_czp], bp
.zone:                          ; BP = the zone, CX = [ffv_cvn]
    mov ax, [es:bp + Z_Y0]
    sub ax, [es:ffv_cvl]        ; rows above the zone
    jle .zin
    cmp ax, cx
    jb .zb
    mov ax, cx
.zb:
    sub [es:ffv_cvn], ax
    add [es:ffv_cvl], ax
    mov cx, ax
    FV_PLAINROWS
    mov cx, [es:ffv_cvn]
    or cx, cx
    jnz .zin
    jmp .none
.zin:
    mov ax, [es:bp + Z_Y1]
    sub ax, [es:ffv_cvl]        ; the zone's lines from the next row
    jle .znext
    cmp ax, cx
    jb .zc
    mov ax, cx
.zc:
    mov dx, ax                  ; DX = rows to lay in this zone
    sub [es:ffv_cvn], ax
    mov ax, [es:ffv_n + SP_B]   ; where the ball's first byte is in a line
    cmp ax, [es:bp + Z_MID]
    jb .zl
    cmp ax, [es:bp + Z_SPLIT]
    jb .zplain
    sub ax, [es:bp + Z_XR]
    jmp short .zo
.zl:
    sub ax, [es:bp + Z_XL]
.zo:
    mov cx, ax                  ; (a box beside all that the zone holds: another
    add cx, byte FFCV_PAD       ; zone's lines are what it has of cover)
    cmp cx, [es:bp + Z_STRIDE]
    jae .zplain
    push ax
    push dx
    mov ax, [es:ffv_cvl]
    sub ax, [es:bp + Z_Y0]
    jz .ztop                    ; (come in from the zone above)
    mul word [es:bp + Z_STRIDE]
.ztop:
    pop dx
    pop cx
    add ax, cx
    add ax, [es:bp + Z_BASE]
    add [es:ffv_cvl], dx
    mov cx, [es:bp + Z_STRIDE]
    mov [es:ffv_cskip], cx
    mov bp, ax                  ; ES:BP = the cover under the row's 6 bytes
    mov cx, dx
..@ffv_t_cov2:
.crow:
%assign fv_i 0
%rep 3
    lodsw                       ; the mask...
    mov dx, [es:bp + fv_i]      ; ...with the cover: the table is kept there
    or ax, dx
    and ax, [es:di]
    not dx
    and dx, [bx + si]           ; the frame, less what is covered
    or ax, dx
    stosw
%assign fv_i fv_i + 2
%endrep
    add di, FV_BW - FV_SPB
    add bp, [es:ffv_cskip]
    loop .crow
    jmp short .znext
.zplain:
    add [es:ffv_cvl], dx
    mov cx, dx
    FV_PLAINROWS
.znext:
    mov cx, [es:ffv_cvn]        ; (no row left: done)
    jcxz .none
    mov bp, [es:ffv_czp]
    add bp, byte Z_SIZE
    mov [es:ffv_czp], bp
    jmp .zone
.plain:
    FV_PLAINROWS
.none:
.none1:
..@ffv_t_blit1:
    pop ds
    pop di
    ret

; ffv_blinit - once, the ball's segment being fresh off the disk: the file's frames to its
; end, and each, by way of a buffer, written four times from the front. Clobbers everything but DS
ffv_blinit:
    push ds
    mov es, [ffv_ball0]
    mov ds, [ffv_ball0]
    mov cx, ((FFB_NROLL + 1) * 4 * FV_RH + FFB_NBLUR * FV_BRAW) / 2
    mov si, FFB_HEAD + 2 * (((FFB_NROLL + 1) * 4 * FV_RH + FFB_NBLUR * FV_BRAW) / 2) - 2
    mov di, FV_BALLE - 2
    std
    rep movsw
    cld
    pop ds
    lea si, [di + 2]            ; SI = the next in, DI = the next out
    mov di, FV_MASK
    mov dx, FFB_NROLL + 1       ; the roll's mask, then its frames
    mov bl, 0FFh
.roll:
    mov cx, 4 * FV_RH
    call .in
    push dx
    push si
    mov cl, FV_RH
    mov ch, bl
    mov bp, FV_RSZ - FFB6_ROWB
    mov si, ffv_buf0
    call ffv_four
    pop si
    pop dx
    xor bl, bl
    dec dx
    jnz .roll
    mov dx, FFB_NBLUR
.blur:
    mov cx, FV_BRAW
    call .in
    push dx
    push si
    push di
    mov si, ffv_buf0
    mov bp, 2 * FV_BSZ - FFB6_ROWB
    mov cx, 0FF00h | FV_FIVE | FV_BH ; the four masks...
    call ffv_four
    pop di
    push di
    add di, FV_BSZ              ; ...and the four pictures, each behind its mask
    mov cx, FV_FIVE | FV_BH
    call ffv_four
    pop di
    add di, 8 * FV_BSZ
    pop si
    pop dx
    dec dx
    jnz .blur
    push ds
    pop es
    mov di, ffv_ol
    mov cx, FV_OLN * FV_OLSZ / 2
    mov ax, 0FFFFh
    rep stosw
    xor al, al                  ; the roll frames' outline, at its four shifts;
.ol:                            ; the blur frames' when there is time (ffv_blmore)
    push ax
    call ffv_olmake
    pop ax
    inc ax
    cmp al, 4
    jb .ol
    mov [ffv_xm], al
    ret
.in:                            ; CX bytes at SI of the ball's segment to the buffer, SI on. Keeps
    push di                     ; the rest
    push ds
    push es
    push ds
    mov ds, [ffv_ball0]
    pop es
    mov di, ffv_buf0
    shr cx, 1
    rep movsw
    pop es
    pop ds
    pop di
    ret
%if FV_BRAW > FV_BW * FV_BL
 %error "ffv_blinit: a blur frame is over the buffer it goes by"
%endif

; ffv_blmore - one more of the blur frames' outlines. CF = 1: all are there
ffv_blmore:
    mov al, [ffv_xm]
    cmp al, FV_OLN
    jae .no
    inc byte [ffv_xm]
    call ffv_olmake
    clc
    ret
.no:
    stc
    ret

; ffv_lball - AX = a roll frame, for a loose ball at shift [ffv_lsh]: AX:SI = its mask,
; BX = its pixels (ffloose.inc ffv_ldraw)
ffv_lball:
    shl ax, 1
    shl ax, 1
    add al, [ffv_lsh]
    mov bx, FV_RSZ
    mul bx
    add ax, FV_ROLL
    mov bx, ax
    mov al, [ffv_lsh]
    mov ah, FV_RSZ
    mul ah
%if FV_RSZ > 255
 %error "ffv_lball: FV_RSZ is a byte here"
%endif
    add ax, FV_MASK
    mov si, ax
    mov ax, [ffv_ball0]
    ret

; ffv_four - CL rows (FV_FIVE: of five bytes, else of four) from DS:SI, each
; written four times, shifted right 0, 2, 4 and 6 bits, as 6 bytes at ES:DI,
; + BP + 6, + 2 (BP + 6), + 3 (BP + 6); the next row 6 bytes on. CH = 0FFh a
; mask: ones come in from the left and stand behind it; 0 a frame: zeros. The
; row is held in AX BX DX, first byte highest, so a shift is six register
; rotates: 230 clocks a copy, where a shifted OR a byte into memory was 850.
; -> SI past the rows, DI past the last copy of the last row. Clobbers AX
; BX CX DX
FV_FIVE    equ 80h
%macro FV_PUT4 0                ; AX, BX, DX to ES:DI, bytes in the file's order
    xchg al, ah
    stosw
    xchg al, ah                 ; (kept for the next shift)
    xchg ax, bx
    xchg al, ah
    stosw
    xchg al, ah
    xchg ax, bx
    xchg ax, dx
    xchg al, ah
    stosw
    xchg al, ah
    xchg ax, dx
%endmacro
ffv_four:
.row:
    lodsw
    xchg al, ah
    mov bx, ax
    lodsw
    xchg al, ah
    xchg ax, bx                 ; AX = bytes 0, 1; BX = 2, 3
    mov dl, ch
    mov dh, ch
    test cl, FV_FIVE
    jz .four
    xchg ax, dx
    mov ah, [si]
    inc si
    xchg ax, dx
.four:
    push di
    FV_PUT4
%rep 3
  %rep 2
    rol ch, 1                   ; CF = a mask's one, a frame's zero
    rcr ax, 1
    rcr bx, 1
    rcr dx, 1
  %endrep
    add di, bp
    FV_PUT4
%endrep
    mov ax, di
    pop di
    add di, FFB6_ROWB
    dec cl
    test cl, 7Fh
    jz .r
    jmp .row
.r:
    mov di, ax
    ret

; the shapes a frame's rows have, a word each: m the mask and the frame, o
; the ball alone, k the table alone
%macro FV_OL 3
    align 2, db 90h
ffv_ol_%1%2%3:
%%row:
 FV_OLW %1
 FV_OLW %2
 FV_OLW %3
 %if fv_k
    add si, 2 * fv_k
 %endif
    add di, FV_BW - FV_SPB + 2 * fv_k
 %assign fv_k 0
    loop %%row
    jmp ffv_blit.run
%endmacro
%assign fv_k 0
%macro FV_OLW 1
 %ifidn %1, k
  %assign fv_k fv_k + 1
 %else
  %if fv_k
    add si, 2 * fv_k
    add di, 2 * fv_k
   %assign fv_k 0
  %endif
  %ifidn %1, o
    mov ax, [bx + si + 2]       ; (BX is for a SI that LODSW has moved on)
    stosw
    inc si
    inc si
  %else
    lodsw
    and ax, [es:di]
    or ax, [bx + si]
    stosw
  %endif
 %endif
%endmacro
    align 2, db 90h
ffv_ol0:
    FV_OL m, o, m
    FV_OL m, m, k
    FV_OL o, o, k
    FV_OL m, o, k
    FV_OL k, m, k
    FV_OL k, k, k
    FV_OL k, m, m
    FV_OL k, o, m
    FV_OL o, m, k
    FV_OL m, k, k
    FV_OL o, o, m
    FV_OL k, o, k
    FV_OL o, m, m
    FV_OL m, m, m
%if $ - ffv_ol0 > 510
 %error "ffv_blit: a row's code is a byte, half its place"
%endif

; ffv_olmake - outline AL's runs into [ffv_ol]: 0 to 3 the roll frames' at each
; shift, then each blur frame's four. Two bytes a run, where the code is and how
; many rows, ended by none. Clobbers everything but DS
FV_OLSZ     equ 34              ; sixteen runs and the end
FV_OLN      equ 4 + 4 * FFB_NBLUR
ffv_olmake:
    push ds
    pop es
    xor ah, ah
    mov bx, ax
    mov cl, FV_OLSZ
    mul cl
    mov di, ax
    add di, ffv_ol              ; ES:DI = the runs
    mov dl, FV_RH               ; DL = the rows, BP = the mask's segment
    mov bp, [ffv_ball0]
    sub bx, 4
    jae .blur
    add bx, 4
    mov ax, FV_RSZ
    mul bl
    add ax, FV_MASK
    jmp short .m
.blur:
    mov bp, [ffv_ball0]
    push dx
    mov ax, 2 * FV_BSZ
    mul bx
    pop dx
    add ax, FV_BLURO
    mov dl, FV_BH
.m:
    mov si, ax
    mov dh, 0FFh                ; DH = the last row's code (none)
.r:
    push ds
    mov ds, bp
    xor bx, bx                  ; BX = the row's three words: 0 m, 1 o, 2 k
    shl bl, 1
    shl bl, 1
    lodsw
    or ax, ax
    jz .o0
    inc ax
    jnz .n0
    inc bx
.o0:
    inc bx
.n0:
    shl bl, 1
    shl bl, 1
    lodsw
    or ax, ax
    jz .o1
    inc ax
    jnz .n1
    inc bx
.o1:
    inc bx
.n1:
    shl bl, 1
    shl bl, 1
    lodsw
    or ax, ax
    jz .o2
    inc ax
    jnz .n2
    inc bx
.o2:
    inc bx
.n2:
    pop ds
    mov al, [bx + ffv_olk]
    cmp al, dh
    je .more
    mov dh, al
    mov ah, 1
    stosw
    jmp short .rn
.more:
    inc byte [di - 1]
.rn:
    dec dl
    jnz .r
    xor ax, ax
    stosw
    ret


; a row's code by its three words, two bits each: m 0, o 1, k 2 (one that is not
; here is laid as mmm)
%macro FV_OLK 1-*
 %rep %0
    db (%1 - ffv_ol0) / 2
  %rotate 1
 %endrep
%endmacro
ffv_olk:
    FV_OLK ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmk, ffv_ol_mmm, ffv_ol_mom, ffv_ol_mmm, ffv_ol_mok, ffv_ol_mmm
    FV_OLK ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mkk, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm
    FV_OLK ffv_ol_omm, ffv_ol_omm, ffv_ol_omk, ffv_ol_mmm, ffv_ol_oom, ffv_ol_oom, ffv_ol_ook, ffv_ol_mmm
    FV_OLK ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm, ffv_ol_mmm
    FV_OLK ffv_ol_kmm, ffv_ol_kmm, ffv_ol_kmk, ffv_ol_mmm, ffv_ol_kom, ffv_ol_kom, ffv_ol_kok, ffv_ol_mmm
    FV_OLK ffv_ol_mmm, ffv_ol_mmm, ffv_ol_kkk, ffv_ol_mmm
    align 2, db 0

%macro FFBALL_VARS 0
ffv_xm:     db 0, 0             ; the outline ffv_blmore is to make next
ffv_ol:     times FV_OLN * FV_OLSZ db 0 ; the frames' outlines
%endmacro
