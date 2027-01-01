; =============================================================================
; os8088 - apps/flipper/ffpcode.inc - A FLIPPER'S CHANGE OF POSE AS CODE, on the ring cards
; (FLIPPER-SPEC 126.7). Included by ff6845.inc.
;
; By spans of eight lines (ffv_bands, 90) a change is 10k clocks on a CGA and 14k on a Hercules, and an image
; of a flip has two to four of them: each span is as wide as the widest of its lines, and each
; costs 0.7k beside its bytes. Here every line has its own first and last byte that differ, and its
; bytes are MOVSWs one after another: half the clocks. WHAT DIFFERS BETWEEN TWO POSES IS THE SAME BOTH
; WAYS, so a pair has one code, and which of the two it writes is where DS:SI begins.
; The code is made at the launch, from the poses, into a claim that is there where memory is over
; ([ffv_pcs], 0: none; the spine's ff_ballmore), for poses next to each other, which are 99 of EIGHT WAYS'
; 100 changes; and behind those, where a flipper has six poses, for the others it goes through (FFPV_MORE):
; 23 to 48 changes of 100 on the other three tables are not to the next pose. Till the claim is
; full, the commonest first. A pair with no code goes by its spans, as every pair did.
;
; The claim: a word a pair, flipper after flipper (b (b - 1) / 2 + a, a < b), 0 for none, else its record:
;   byte  the first ring row of its box with a line that differs; byte: the one past the last
;   word  where its rows' words are, had the box's first row any
;   code  a far return at its end
;   words three for each of those rows, and one row more: where the row's code begins; SI there, from the
;         pose's first byte; DI there, from the row's own place in the ring
; A run of rows ends early - at the view's edge, the ring's end, where a pose's own rows do
; (FFBS_OWN) - by a far return written over the first byte of the row it stops at, and
; taken out again. It is written through the claim's data selector.
; =============================================================================
FFPV_REC    equ 4               ; a record's code
FFPV_ROW    equ 6
FFPV_TMP    equ 48 * FFPV_ROW   ; (its rows' words are made at the claim's end)

; ffv_pmake - the claim filled. Once a launch, the poses being there. Clobbers all but DS
ffv_pmake:
    mov ax, [ffv_pcs]
    or ax, ax
    jnz .is
    ret
.is:
    mov es, ax
    mov ax, [es:0]              ; (the spine's word: its bytes)
    mov [ffv_pcz], ax
    mov al, [ffv_fj + FFJ_NPOSE]
    mov ah, al
    dec al
    mul ah
    shr ax, 1
    mov [ffv_pcn], al           ; the pairs of a flipper
    mul byte [ffv_nfl]
    mov cx, ax
    xor di, di
    xor ax, ax
    cld
    rep stosw
    mov [ffv_pcf], di
    xor bx, bx
.f:
    mov byte [ffv_pca], 0
.a:
    mov al, [ffv_pca]
    inc ax
    cmp al, [ffv_fj + FFJ_NPOSE]
    jae .fn
    mov [ffv_pcb], al
    push bx
    call .pair
    pop bx
    inc byte [ffv_pca]
    jmp short .a
.fn:
    inc bx
    cmp bx, [ffv_nfl]
    jb .f
    cmp byte [ffv_fj + FFJ_NPOSE], 6
    jne .none
    mov si, .more
.m:                             ; (every flipper's of one pair, then the next pair's)
    lodsw
    mov [ffv_pca], al
    mov [ffv_pcb], ah
    push si
    xor bx, bx
.mf:
    push bx
    call .pair
    pop bx
    inc bx
    cmp bx, [ffv_nfl]
    jb .mf
    pop si
    cmp si, .moree
    jb .m
.none:
    ret
.more:                          ; the commonest in twelve games' late images first (all others: under 3
    db 0, 2, 3, 5, 2, 5         ; of 100 changes, but 640K's 1 to 3 and 2 to 4)
%if FV_KIND = FFK_HERC
    db 0, 3                     ; (a CGA has a step more an image: there it is ESCAPEMENT's alone, and a
%endif                          ; sixth of a second of every launch)
.moree:
.pair:                          ; flipper BX, poses [ffv_pca] and [ffv_pcb]
    call ffv_recsi
    cmp word [si + FFJF_H], (FFPV_TMP / FFPV_ROW - 3) * FV_RL
    ja .none                    ; (a box taller than its rows' words have room for)
    mov ax, [si + FFJF_W]       ; IS THERE ROOM for the most it can be: 9 bytes a line and one
    shr ax, 1                   ; a word, and its rows
    add ax, 9 + FFPV_ROW
    mov dx, [si + FFJF_H]
    mul dl                      ; (under 8K)
    add ax, FFPV_REC + 3 * FFPV_ROW + 1
    add ax, FFPV_TMP
    add ax, [ffv_pcf]
    jc .none
    cmp ax, [ffv_pcz]
    ja .none
    mov al, [ffv_pca]
    mov ah, [ffv_pcb]
    call ffv_pcidx              ; DI = its word
    mov es, [ffv_pcs]
    mov ax, [ffv_pcf]
    push di
    mov di, ax
    mov [ffv_pcr], ax
    mov word [es:di], 00FFh     ; (none yet)
    add di, FFPV_REC            ; DI = the code
    mov ax, [ffv_pcz]
    sub ax, FFPV_TMP
    mov [ffv_pce], ax           ; the next row's words
    xor ax, ax
    mov [ffv_pcl], ax           ; the line, the row; SI and DI as the code has them; where the
    mov [ffv_pck], ax           ; line begins in a pose, and where the row does in the ring
    mov [ffv_psi], ax
    mov [ffv_pdi], ax
    mov [ffv_pls], ax
    mov [ffv_pld], ax
    mov [ffv_pra], ax           ; (and the lines each pose goes on for: 0, to be asked)
    push di                     ; WHAT NEITHER POSE IS ON is the plate in both: not looked at
    mov cl, [ffv_pca]
    mov ch, [ffv_pcb]
    call ffv_rowsu
    mov [ffv_pcy], ax
    pop di
    call .row
.l:
    mov al, [ffv_pcl]
    xor dh, dh
    cmp al, [ffv_pcy]
    jb .skip
    cmp al, [ffv_pcy + 1]
    jae .skip
    mov bx, ffv_pra             ; BX = pose a's line, AX = pose b's
    mov al, [ffv_pca]
    call .line
    push ax
    mov bx, ffv_pra + 1
    mov al, [ffv_pcb]
    call .line
    pop bx
    push di
    push si
    mov cx, [si + FFJF_W]
    mov si, ax
    mov di, bx
    mov bx, cx
    push ds
    mov ax, [ffv_sseg]
    mov ds, ax
    mov es, ax
    repe cmpsb                  ; DL = the first byte that differs, DH = the one past the last
    mov dx, 0
    je .same
    mov dl, bl
    sub dl, cl
    dec dl
    add si, cx
    add di, cx
    dec si
    dec di
    mov cx, bx
    std
    repe cmpsb
    cld
    inc cx
    mov dh, cl
.same:
    pop ds
    pop si
    pop di
.skip:
    mov es, [ffv_pcs]
    or dh, dh
    jz .ln
    push dx
    mov bx, [ffv_pcr]
    mov al, [ffv_pck]
    cmp byte [es:bx], 0FFh
    jne .had
    mov [es:bx], al
.had:
    inc al
    mov [es:bx + 1], al
    pop dx                      ; SI: the line's, and its first byte
    push dx
    xor dh, dh
    mov ax, [ffv_pls]
    add ax, dx
    mov cx, ax
    xchg ax, [ffv_psi]
    sub cx, ax
    mov ah, 0C6h
    call .add
    mov ax, [si + FFJF_Y]       ; DI: the line's bank, the rows down, that byte
    add ax, [ffv_pcl]
    and ax, FV_RL - 1
%rep 5
    shl al, 1
%endrep
    mov ch, al
    xor cl, cl
%if FV_RING != 2000h
 %error "ffv_pmake: a bank is a shift by 13"
%endif
    add cx, [ffv_pld]
    pop dx
    push dx
    xor dh, dh
    add cx, dx
    mov ax, cx
    xchg ax, [ffv_pdi]
    sub cx, ax
    mov ah, 0C7h
    call .add
    pop cx
    sub ch, cl
    mov cl, ch
    xor ch, ch                  ; CX = its bytes
    add [ffv_psi], cx
    add [ffv_pdi], cx
    mov al, 0A5h                ; movsw
    shr cx, 1
    rep stosb
    jnc .ln
    mov al, 0A4h                ; movsb
    stosb
.ln:
    mov ax, [si + FFJF_W]
    add [ffv_pls], ax
    inc word [ffv_pcl]
    mov ax, [ffv_pcl]
    cmp ax, [si + FFJF_H]
    jae .end
    add ax, [si + FFJF_Y]
    test al, FV_RL - 1
    jnz .l1
    call .next
.l1:
    jmp .l
.end:
    call .next
    mov al, 0CBh                ; retf
    stosb
    pop bx
    mov si, [ffv_pcr]
    mov ax, [es:si]             ; AL, AH = its rows
    cmp al, 0FFh                ; (two poses that are one: none)
    je .r
    mov [es:bx], si
    mov cl, FFPV_ROW
    mov ch, al
    mul cl
    neg ax
    add ax, di
    mov [es:si + 2], ax
    mov al, [es:si + 1]
    sub al, ch
    inc al
    mul cl
    xchg cx, ax                 ; CX = the bytes of their words
    mov si, [ffv_pcz]
    sub si, FFPV_TMP
    push ds
    push es
    pop ds
    rep movsb
    pop ds
    mov [ffv_pcf], di
.r:
    ret
.line:                          ; AX = pose AL's line, BX = its lines to come. Clobbers DX
    cmp byte [bx], 0
    je .ask
    dec byte [bx]
    push bx
    sub bx, ffv_pra
    shl bx, 1
    mov ax, [ffv_ppa + bx]
    add ax, [si + FFJF_W]
    mov [ffv_ppa + bx], ax
    pop bx
    ret
.ask:
    push bx
    mov dl, [ffv_pcl]
    call ffv_storep
    pop bx
    mov dl, [ffv_srun]
    dec dl
    mov [bx], dl
    push bx
    sub bx, ffv_pra
    shl bx, 1
    mov [ffv_ppa + bx], ax
    pop bx
    ret
.next:
    inc word [ffv_pck]
    add word [ffv_pld], FV_RB
.row:                           ; ROW [ffv_pck] BEGINS HERE. Clobbers AX, BX
    mov bx, [ffv_pcr]
    cmp byte [es:bx], 0FFh      ; (nothing differs yet: the first row's again)
    mov bx, [ffv_pcz]
    lea bx, [bx - FFPV_TMP]
    je .r1
    mov bx, [ffv_pce]
.r1:
    mov [ffv_pce], bx
    add word [ffv_pce], FFPV_ROW
    mov [es:bx], di
    mov ax, [ffv_psi]
    mov [es:bx + 2], ax
    mov ax, [ffv_pdi]
    sub ax, [ffv_pld]
    mov [es:bx + 4], ax
    ret
.add:                           ; add si / di, CX, the shorter way; AH = the register's byte. Clobbers AX
    jcxz .a0
    mov al, 81h
    push ax
    mov al, cl
    cbw
    cmp ax, cx
    pop ax
    jne .long
    mov al, 83h
    stosw
    mov al, cl
    stosb
.a0:
    ret
.long:
    stosw
    mov ax, cx
    stosw
    ret

; ffv_pairn - AL, AH = two poses: AX = their pair's number in a flipper's. Clobbers DX
ffv_pairn:
    cmp ah, al
    ja .o
    xchg ah, al
.o:                             ; (AL the lesser: b (b - 1) / 2 + a)
    mov dl, al
    xor dh, dh
    mov al, ah
    dec al
    mul ah
    shr ax, 1
    add ax, dx
    ret

; ffv_pcidx - flipper BX, poses AL and AH: DI = where its pair's word is. Clobbers AX, DX
ffv_pcidx:
    call ffv_pairn
    mov di, ax
    mov al, [ffv_pcn]
    mul bl
    add di, ax
    shl di, 1
    ret

; -----------------------------------------------------------------------------
; ffv_prun - flipper BX, record SI, from pose CL to pose CH, onto the ring's lines
; ([ffv_wlo], [ffv_whi]; the rows they are in, whole). CF = 1: it has no code, and BX, CX and SI are kept.
; Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_prun:
    cmp word [ffv_pcs], 0
    je .no
    cmp cl, 0FFh
    je .no
    mov ax, cx
    call ffv_pcidx
    mov es, [ffv_pcs]
    mov di, [es:di]
    or di, di
    jnz .go
.no:
    stc
    ret
.go:
    mov [ffv_pcb], ch
    mov dx, [si + FFJF_Y]
    mov ax, [ffv_wlo]
    mov bx, [ffv_whi]
    add bx, FV_RL - 1
%rep FV_LSH
    shr dx, 1
    shr ax, 1
    shr bx, 1
%endrep
    mov [ffv_pck], dx           ; the box's first row
    sub ax, dx
    sub bx, dx                  ; AX, BX = the rows there may be, from it
    mov cx, [es:di]             ; CL, CH = those with something to write
    mov di, [es:di + 2]
    mov [ffv_pcr], di
    mov dl, ch
    xor ch, ch
    xor dh, dh
    cmp ax, cx
    jge .lo
    mov ax, cx
.lo:
    cmp bx, dx
    jle .hi
    mov bx, dx
.hi:
    mov [ffv_pcz], bx           ; BX = the one past the last, AX = the first
.run:
    cmp ax, [ffv_pcz]
    jge .done
    mov [ffv_pcl], ax
    add ax, [ffv_pck]
    mov dx, FV_RB
    mul dx
    add ax, [si + FFJF_X]
    add ax, FV_LEFT
    and ax, FV_RING - 1
    mov bp, ax                  ; BP = the row's place
    mov cx, FV_RING
    sub cx, [si + FFJF_W]
    sub cx, ax                  ; (this row is over the ring's end)
    jb .over
    mov ax, cx                  ; the rows before one is
    mov cl, FV_RB
    div cl
    xor ah, ah
    inc ax
    add ax, [ffv_pcl]
    cmp ax, [ffv_pcz]
    jbe .to
    mov ax, [ffv_pcz]
.to:
    mov [ffv_pce], ax           ; ...so far, or
    call .line                  ; DL = the box's line there
    push dx
    mov al, [ffv_pcb]
    call ffv_storep
    pop dx
    mov bx, ax                  ; BX = the pose's first byte, had it all its lines
    mov al, dl
    mul byte [si + FFJF_W]
    sub bx, ax
    xor dh, dh
    mov al, [ffv_srun]          ; ...as far as this piece of it goes
    xor ah, ah
    add ax, dx
    cmp ax, [si + FFJF_H]
    jae .piece
    add ax, [si + FFJF_Y]
%rep FV_LSH
    shr ax, 1
%endrep
    sub ax, [ffv_pck]
    cmp ax, [ffv_pce]
    jae .piece
    mov [ffv_pce], ax
.piece:
    push si
    mov es, [ffv_pcs]
    mov ax, [ffv_pce]
    call .at
    mov di, [es:di]             ; DI = where to stop
    mov al, 0CBh
    xchg al, [es:di]
    push ax
    push di
    mov ax, [ffv_pcl]
    call .at
    mov si, [es:di + 2]
    add si, bx
    add bp, [es:di + 4]
    mov ax, [ffv_vseg]
    mov dx, [ffv_sseg]
    push ds
    push cs
    mov cx, .back
    push cx
    mov cx, [ffv_pcs]
    add cx, [ffv_cstep]
    push cx
    push word [es:di]
    mov di, bp
    mov es, ax
    mov ds, dx
    retf                        ; STKBALANCE-OK: into the pair's code, whose own far return comes to .back
.back:
    pop ds
    mov es, [ffv_pcs]
    pop di
    pop ax
    mov [es:di], al
    pop si
    mov ax, [ffv_pce]
    jmp .run
.done:
    clc
    ret
.over:                          ; A ROW THAT GOES OVER THE RING'S END: its lines, the box wide
    call .line
    mov ax, dx
    add ax, [si + FFJF_Y]       ; AX = the first, on the table
    mov cx, ax
    and cx, FV_RL - 1
    neg cx
    add cx, FV_RL
    mov bx, [si + FFJF_H]
    sub bx, dx
    cmp cx, bx
    jbe .o1
    mov cx, bx
.o1:
    push si
    push ax
    push cx
    mov al, [ffv_pcb]
    call ffv_storep
    pop cx
    mov bx, [si + FFJF_X]
    mov [ffv_rx], bx
    mov bx, [si + FFJF_W]
    mov [ffv_rw], bx
    mov si, ax
    pop ax
    xor dx, dx
    mov bx, [ffv_sseg]
    call ffv_wlines
    pop si
    mov ax, [ffv_pcl]
    inc ax
    jmp .run
.line:                          ; DX = the first of the box's lines in row [ffv_pcl]
    mov dx, [ffv_pcl]
    add dx, [ffv_pck]
%rep FV_LSH
    shl dx, 1
%endrep
    sub dx, [si + FFJF_Y]
    jns .l1
    xor dx, dx
.l1:
    ret
.at:                            ; DI = the words of row AX. Clobbers AX
    shl ax, 1
    mov di, ax
    shl ax, 1
    add di, ax
    add di, [ffv_pcr]
    ret
%if FFPV_ROW != 6
 %error "ffv_prun.at: six bytes a row"
%endif

    align 2, db 0
ffv_pcs:    dw 0                ; the claim, 0 none
ffv_cstep:  dw 0                ; from a claim's data selector to its code's (0 in real mode)
ffv_pcz:    dw 0
ffv_pcf:    dw 0
ffv_pcr:    dw 0
ffv_pce:    dw 0
ffv_pcl:    dw 0
ffv_pck:    dw 0
ffv_psi:    dw 0
ffv_pdi:    dw 0
ffv_pls:    dw 0
ffv_pld:    dw 0
ffv_ppa:    dw 0, 0             ; the two poses' lines, and how many more there are one after another
ffv_pra:    db 0, 0
ffv_pcy:    dw 0
ffv_pcn:    db 0                ; the pairs a flipper has
ffv_pca:    db 0
ffv_pcb:    db 0
