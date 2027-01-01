; =============================================================================
; os8088 - apps/flipper/ffvsplit.inc - THE SPLIT PALETTE (FLIPPER-SPEC 111, 114): a table
; whose two ends have 80 of the VGA's entries each and there are 80 for both, and whose
; every moving thing is a colour. Included by ffvga.asm, over ffvpal.inc's groups, queue
; and window, whose words it uses: a table has the one kind of block or the other
; (FFBK_PAL).
;
; EVERY ENTRY IS IN A GROUP, 24 at most (FFZU_*): the art's, the ball's, the lamps',
; what turns by the clock, what the engine says the frame of. A group's record says
; where its colours STAND NOW in the block; what has changed joins the queue - if its
; end's bank is in, or it is both ends'. The other end's are only kept.
; THE BANK of an end is its 80 colours, put together from its groups when the view
; leaves the other. It is written in the first windows in which the view shows neither
; end; an image that shows an end has it whole, or is not shown yet (ffv_sflip).
; Only the runs of the end whose bank is in turn, and those that are everybody's.
; =============================================================================
FFV_ZART    equ 48              ; the bank's entries: 16 from here...
FFV_ZMOV    equ 192             ; ...and 64 from here
FFV_ZN      equ 80
FFV_ZMANY   equ 10              ; so many groups in the queue are a look that goes over
FFV_ZFEW    equ 3               ; ...until there are fewer than these
FFV_ZROOM   equ 44              ; what of a bank may be left for the window an image
                                ; that shows it comes with
FFV_ZGS     equ FFZ_NG * PG_SIZE
FFV_ZGCYC   equ ffv_zgw + FFZ_GCYC * PG_SIZE

; ffv_zseg - what is this table's block, if it has ends: its segment is the second
; ball's, which it has not. Clobbers AX, BX
    FFV_ONCE
ffv_zseg:
    mov ax, [ffv_dseg]
    mov [ffv_cseg], ax
    mov bx, [ffv_fj + FFJ_FLS]
    or bx, bx
    jz .r
    cmp word [ffv_fj + bx + FFBK_PAL], 0FFFFh
    jne .r
    xor ax, ax
    xchg ax, [ffv_b2seg]
    mov [ffv_cseg], ax
.r:
    ret

; ffv_zinit - the groups' records and the runs, in the first look, every state's first
; frame and every lamp dark: what the table's own palette has. ES = the block's
; segment. Clobbers everything but DS, ES
ffv_zinit:
    mov word [ffv_prr], ffv_zrn
    mov word [ffv_prg], FFV_ZGCYC
    mov word [ffv_prge], FFV_ZGCYC + FFZ_NCYC * PG_SIZE
    call ffv_prlist             ; (none is awake yet)
    push es
    push ds
    pop es
    mov di, ffv_zw
    mov cx, FFPL_ZSIZE
    xor al, al
    rep stosb
    pop es
    mov word [ffv_zfst], 0
    mov si, FFZB_GRP
    mov bx, ffv_zgw
    mov dx, 1                   ; DX = a run's bit
.g:
    mov ax, [es:si + FFZU_AT]   ; AL its entry, AH its colours
    add ah, FFV_PGC
    mov [bx + PG_AT], ax
%if PG_COST != PG_AT + 1
 %error "ffv_zinit writes PG_AT and PG_COST together"
%endif
    mov al, ah                  ; where in the straight code so many begin: six
    sub al, FFV_PGC             ; bytes a colour before its end (24 colours: before
                                ; ffv_unrolled)
    mov ah, 6
    mul ah
    neg ax
    add ax, ffv_unrolled + 96
    mov [bx + PG_CODE], ax
    mov ah, [es:si + FFZU_END]
    mov al, ah
    and ax, 3 << 8 | FFZU_FIRST | FFZU_PAIR
    mov [bx + PG_FL], ax        ; (not queued, how it goes; and the byte after, whose it is)
    mov ax, [es:si + FFZB_LOOK0 - FFZB_GRP + FFZL_SRC]
    mov [bx + PG_SRC], ax
    cmp bx, FFV_ZGCYC           ; whose runs an end has awake
    jb .n
    cmp bx, FFV_ZGCYC + FFZ_NCYC * PG_SIZE
    jae .n
    mov al, [bx + PG_FL + 1]
    cmp al, FFZ_TOP
    je .t
    or [ffv_zwl], dx
.t:
    cmp al, FFZ_LOW
    je .l
    or [ffv_zwt], dx
.l:
    shl dx, 1
.n:
    add si, FFZU_SIZE
    add bx, PG_SIZE
    cmp bx, ffv_zgw + FFV_ZGS
    jb .g
%if FFZU_SIZE != FFZL_SIZE
 %error "ffv_zinit steps the groups and the first look together"
%endif
    mov si, FFZB_GRP + FFZ_GCYC * FFZU_SIZE
    mov di, ffv_zrn
.c:
    mov al, [es:si + FFZU_FR]
    mov ah, al
    mov [di + RN_LEFT], ax      ; (RN_N with it)
%if RN_N != RN_LEFT + 1
 %error "ffv_zinit writes RN_LEFT and RN_N together"
%endif
    add si, FFZU_SIZE
    add di, RN_SIZE
    cmp di, ffv_zrn + FFZ_NCYC * RN_SIZE
    jb .c
    call ffv_zruns
    mov al, FFZ_LOW
    call ffv_zend
    mov byte [ffv_zleft], 0     ; (the table's own palette has it)
    ret
    FFV_STAY

; ffv_zlk - SI = the place in the block of look [ffv_zw + FFPL_LOOK], worked out when it is another.
; Clobbers AX
ffv_zlk:
    mov al, [ffv_zw + FFPL_LOOK]
    mov si, [ffv_zlkat]
    cmp al, [ffv_zlkof]
    jne .new
    ret
.new:
    mov [ffv_zlkof], al
    mov ah, FFZ_NG * FFZL_SIZE
    mul ah
    add ax, FFZB_LOOK0
    mov si, ax
    mov [ffv_zlkat], ax
    ret

; ffv_zowe - group BX has other colours: it joins the queue, if they are on the card
; now (another end's are not) - or, FFZU_FIRST, those that go before it. Keeps every register
; but AH
ffv_zowe:
    mov ah, [bx + PG_FL + 1]
    or ah, ah
    jz .q
    cmp ah, [ffv_zcur]
    jne .r
.q:
    test byte [bx + PG_FL], FFZU_FIRST
    jnz .first
    jmp ffv_powe
.first:
    or byte [bx + PG_FL], 2
    push ax
    push cx
    mov cx, bx
    sub cx, ffv_zgw + FFZ_GST * PG_SIZE
    shr cx, 1
    shr cx, 1
    shr cx, 1
    mov ax, 1
    shl ax, cl
    or [ffv_zfst], ax
    pop cx
    pop ax
.r:
    ret

; ffv_zfirst - WHAT GOES BEFORE THE QUEUE (FLIPPER-SPEC 126.2): the state groups [ffv_zfst] has a
; bit of, the last first; a FFZU_PAIR and the group before it in one window or not at all, for a bird
; or a skin of two groups is one thing. In ffv_pwin's segments: ES = ours, DS = the colours', DX = 3C8h,
; CL = the colours there is room for. Keeps DX, DI, ES, DS
ffv_zfirst:
    mov ax, [es:ffv_zfst]
    mov bx, ffv_zgw + (FFZ_GST + 16) * PG_SIZE
    mov bp, 1
.l:
    sub bx, byte PG_SIZE
    ror bp, 1                   ; BP = its bit
    shl ax, 1
    jc .has
    jnz .l
    ret
.has:
    push ax
    mov al, [es:bx + PG_COST]
    test byte [es:bx + PG_FL], FFZU_PAIR
    jz .one
    test byte [es:bx + PG_FL - PG_SIZE], 2
    jz .one
    add al, [es:bx + PG_COST - PG_SIZE]
    cmp cl, al
    jb .neither
    call .put
    sub bx, byte PG_SIZE
    ror bp, 1
    call .put
    jmp short .both
.neither:                       ; (and not the one before it by itself)
    sub bx, byte PG_SIZE
    ror bp, 1
.both:
    pop ax
    shl ax, 1
    jnz .l
    ret
.one:
    cmp cl, al
    jb .no
    call .put
.no:
    pop ax
    or ax, ax
    jnz .l
    ret
.put:                           ; group BX to the DAC; it is owed no more
    sub cl, [es:bx + PG_COST]
    and byte [es:bx + PG_FL], ~2
    mov si, bp
    not si
    and [es:ffv_zfst], si
    mov al, [es:bx + PG_AT]
    out dx, al
    inc dx
    mov si, [es:bx + PG_SRC]
    call [es:bx + PG_CODE]
    dec dx
    ret
%if FFZ_NST > 16 || PG_SIZE != 8
 %error "ffv_zfirst: a word has a bit a state group, and a record is eight bytes"
%endif

; ffv_zruns - WHAT TURNS BY THE CLOCK, as [ffv_zw]'s look, way and times have it: a
; group stands where it stood in its round. [ffv_zway] = the way the records have.
; ES = the block's segment. Clobbers everything but DS, ES
ffv_zruns:
..@ffv_q_zruns:
    call ffv_zlk
    add si, FFZ_GCYC * FFZL_SIZE
    mov di, ffv_zrn
    mov bx, FFV_ZGCYC
    xor bp, bp
.r:
    mov cl, [di + RN_LEFT]      ; CL = the frame it is at
    cmp byte [ffv_zway], 0
    jne .wasb
    neg cl
    add cl, [di + RN_N]
    jmp short .at
.wasb:
    dec cx
.at:
    mov al, [bx + PG_COST]
    sub al, FFV_PGC
    mov ah, 3
    mul ah
    mov dx, ax                  ; DX = a frame's bytes
    mul cl
    add ax, [es:si + FFZL_SRC]
    cmp ax, [bx + PG_SRC]
    je .same
    mov [bx + PG_SRC], ax
    call ffv_zowe
.same:
    mov [di + RN_STEP], dx
    mov ax, [es:si + FFZL_SRC]  ; where its round begins again, and in how many
    mov ch, [di + RN_N]         ; steps
    cmp byte [ffv_zw + FFPL_BACK], 0
    jne .back
    sub ch, cl
    mov [di + RN_LEFT], ch
    jmp short .put
.back:                          ; (the other way: at its last frame)
    neg word [di + RN_STEP]
    inc cx
    mov [di + RN_LEFT], cl
    push ax
    mov al, ch
    dec ax
    mul dl
    pop cx
    add ax, cx
.put:
    mov [di + RN_SRC], ax
    mov al, [es:si + FFZL_TICKS]
    mov ah, [ds:bp + ffv_zw + FFPL_MUL]
    or ah, ah
    jz .t1                      ; (0: as the look has it)
    mul ah
    add ax, 8
    mov cl, 4
    shr ax, cl
    jnz .t2
    inc ax
    jmp short .t2
.t1:
    xor ah, ah
.t2:
    mov [di + RN_TICKS], ax
    inc bp
    add si, FFZL_SIZE
    add di, RN_SIZE
    add bx, PG_SIZE
    cmp bp, FFZ_NCYC
    jb .r
    mov al, [ffv_zw + FFPL_BACK]
    mov [ffv_zway], al
    mov ax, [ffv_now]           ; (and each is looked at)
    mov [ffv_prx], ax
    ret

; -----------------------------------------------------------------------------
; ffv_zset - FFV_PAL's FFVP_LOOK for a table with ends: ES:SI = what the state wants
; (FFPL_*). Before the sync, once an image; three compares when nothing is new.
; Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_zset:
    mov al, [es:si + FFPL_NEW]
    mov [ffv_zw + FFPL_NEW], al
    test al, FFPL_SAME
    jnz .hit
    test al, FFPL_SOME
    jz .all
    jmp ffv_zset.some
.all:
    mov [ffv_peng], es
    mov di, ffv_zw + FFPL_FR    ; THE STATES' FRAMES
    push ds
    pop es
    push si
    add si, FFPL_FR
    mov ds, [es:ffv_peng]       ; (DS the engine's, ES ours)
    mov cx, FFZ_NST
.st:
    repe cmpsb
    je .ste
    mov al, [si - 1]
    mov [es:di - 1], al
    push cx
    push si
    push di
    push es
    pop ds
    lea si, [di - 1 - ffv_zw - FFPL_FR]
    call ffv_zst
    pop di
    pop si
    pop cx
    mov ds, [es:ffv_peng]
    or cx, cx
    jnz .st
.ste:
    pop si
    push si                     ; THE LAMPS: a byte a group, and two of white
    add si, FFPL_ON
    mov di, ffv_zw + FFPL_ON
    mov cx, FFZ_NLG + 2
    repe cmpsb
    pop si
    push es
    pop ds
    mov es, [ffv_peng]
    je .lq
    call ffv_zlamps
.lq:
    mov al, [es:si + FFPL_LOOK] ; THE LOOK
    mov ah, [es:si + FFPL_BACK]
    mov dl, al
    xor dl, [ffv_zw + FFPL_LOOK]
    mov dh, ah
    xor dh, [ffv_zw + FFPL_BACK]
    test byte [es:si + FFPL_NEW], FFPL_NRUN
    jnz .mul
    or dx, dx
    jz .wake
.mul:
    mov [ffv_zw + FFPL_LOOK], al
    mov [ffv_zw + FFPL_BACK], ah
    push es
    push si
    push dx
    lea si, [si + FFPL_MUL]
    push ds
    pop es
    mov ds, [es:ffv_peng]
    mov di, ffv_zw + FFPL_MUL
    mov cx, FFZ_NCYC
    rep movsb
    push es
    pop ds
    mov es, [ffv_cseg]
    call ffv_zruns
    pop dx
    or dl, dl
    jz .nlook
    call ffv_zlook
.nlook:
    pop si
    pop es
.wake:
    mov ax, [es:si + FFPL_WAKE]
    mov [ffv_zw + FFPL_WAKE], ax
    call ffv_zwake
.hit:
    mov al, [es:si + FFPL_HIT]  ; THE BALL struck: its flare, from its first frame
    cmp al, [ffv_zw + FFPL_HIT]
    je .nh
    mov [ffv_zw + FFPL_HIT], al
    mov byte [ffv_pbf], 1
    mov byte [ffv_pbp], 0
    mov ax, [ffv_now]
    mov [ffv_pbn], ax
.nh:
    test byte [ffv_zw + FFPL_NEW], FFPL_BUSY
    jnz .r
    push si
    call ffv_zball
    call ffv_pruns
    pop si
    test byte [ffv_zw + FFPL_NEW], FFPL_MARCH
    jz .r
    mov es, [ffv_peng]
    jmp short ffv_zmarch
.r:
    ret

ffv_zset.some:                  ; WHAT HAS ANOTHER FRAME, and says so
    mov dx, [es:si + FFPL_MASK]
    push si
    mov bx, si
    xor si, si
.sl:
    shr dx, 1
    jnc .sn
    mov al, [es:bx + si + FFPL_FR]
    mov [ffv_zw + FFPL_FR + si], al
    push bx
    push dx
    push si
    call ffv_zst
    pop si
    pop dx
    pop bx
.sn:
    inc si
    or dx, dx
    jnz .sl
    pop si
    jmp ffv_zset.hit

; ffv_zmarch - THE RUNS THE ENGINE HAS IN STEP with its music: ES:SI's FFPL_MF, a frame and 1
; each. Where one is let go again the clock has it from there (RN_LEFT). Runs that turn the
; right way round alone: RN_SRC is their first frame. Clobbers AX, CX, DX, DI, BX, SI
ffv_zmarch:
    add si, FFPL_MF
    mov di, ffv_zrn
    mov bx, FFV_ZGCYC
    mov cx, FFZ_NCYC
.r:
    mov dl, [es:si]
    inc si
    or dl, dl
    jz .n
    dec dl
    mov al, dl
    mul byte [di + RN_STEP]     ; (a frame is 72 bytes at most)
    add ax, [di + RN_SRC]
    cmp ax, [bx + PG_SRC]
    je .n
    mov [bx + PG_SRC], ax
    mov al, [di + RN_N]
    sub al, dl
    mov [di + RN_LEFT], al
    call ffv_zowe
.n:
    add di, RN_SIZE
    add bx, PG_SIZE
    loop .r
    ret

; ffv_zwake - [ffv_pwant + FFPL_WAKE]: the runs the engine wants, of the end that is in.
; A RUN THAT WAKES IS LOOKED AT NOW (FLIPPER-SPEC 118.16). With none awake - the table
; stopped for a clip - ffv_pruns puts [ffv_prx] 32,767 ticks on, "none is due before";
; the list made again left it there, and what turns by the clock stood until a look
; changed or the view crossed the table's middle. And a run asleep for more than 32,768
; ticks (the barrel, with no song for eight minutes) has its old next step read as far
; AHEAD: further than its own ticks, which no run awake is. Its time is now. One that is
; behind is ffv_pruns' own ("far behind: from now"). Clobbers AX
ffv_zwake:
    mov ax, [ffv_zwl]
    cmp byte [ffv_zcur], FFZ_LOW
    je .l
    mov ax, [ffv_zwt]
.l:
    and ax, [ffv_zw + FFPL_WAKE]
    cmp ax, [ffv_pwant + FFPL_WAKE]
    je .r
    push bx
    push dx
    mov dx, ax
    xchg ax, [ffv_pwant + FFPL_WAKE]
    call ffv_prlist             ; (ffv_pruns' list of them)
    not ax
    and dx, ax                  ; DX = those that wake
    mov bx, ffv_zrn - RN_SIZE
    jmp short .w1
.w:
    add bx, RN_SIZE
    shr dx, 1
    jnc .w1
    mov ax, [bx + RN_NEXT]
    sub ax, [ffv_now]           ; (a difference: its sign, and then how far ahead)
    js .w1
    cmp ax, [bx + RN_TICKS]
    jbe .w1
    mov ax, [ffv_now]
    mov [bx + RN_NEXT], ax
.w1:
    or dx, dx
    jnz .w
    mov ax, [ffv_now]
    mov [ffv_prx], ax
    pop dx
    pop bx
.r:
    ret

; ffv_zst - state group SI (0..) shows frame [ffv_zw + FFPL_FR + SI] of the look's.
; Clobbers AX, BX, CX, DX, SI, DI
ffv_zst:
..@ffv_q_zst:
    mov cl, [ffv_zw + FFPL_FR + si]
    mov bx, si
    shl bx, 1
    shl bx, 1
    mov di, bx                  ; DI = 4 x it, BX = 8 x
    shl bx, 1
    add bx, ffv_zgw + FFZ_GST * PG_SIZE
%if PG_SIZE != 8 || FFZL_SIZE != 4
 %error "ffv_zst steps the groups by shifts"
%endif
    mov si, [ffv_zlkat]         ; (ffv_zlk's: another look asks it before it asks this)
    add si, di
    mov al, [bx + PG_COST]
    sub al, FFV_PGC
    mov ah, al                  ; (three bytes a colour: 72 at most)
    add al, al
    add al, ah
    mul cl
    push es
    mov es, [ffv_cseg]
    add ax, [es:si + FFZ_GST * FFZL_SIZE + FFZL_SRC]
    pop es
    mov [bx + PG_SRC], ax
    jmp ffv_zowe

; ffv_zlook - another look: the art's colours and the states' (the runs are
; ffv_zruns's, and a lamp is a lamp in every one). ES = the block's segment. Clobbers
; everything but DS, ES
ffv_zlook:
..@ffv_q_zlook:
    call ffv_zlk
    mov bx, ffv_zgw
.a:
    mov ax, [es:si + FFZL_SRC]
    cmp ax, [bx + PG_SRC]
    je .n
    mov [bx + PG_SRC], ax
    call ffv_zowe
.n:
    add si, FFZL_SIZE
    add bx, PG_SIZE
    cmp bx, ffv_zgw + FFZ_NART * PG_SIZE
    jb .a
    xor si, si
.s:
    push si
    call ffv_zst
    pop si
    inc si
    cmp si, FFZ_NST
    jb .s
    ret

; ffv_zlamps - the lamps' groups that differ from ES:SI's, made again in the block's
; room. Keeps SI, ES
ffv_zlamps:
    push si
    push es
    mov ax, [es:si + FFPL_WHITE]
    mov cx, [ffv_zw + FFPL_WHITE]
    mov [ffv_zw + FFPL_WHITE], ax
    xor cx, ax                  ; CL, CH: which of the two that can be are white anew
    xor bp, bp
    mov bx, ffv_zgw + FFZ_GLAMP * PG_SIZE
.g:
    mov dl, [es:si + FFPL_ON]
    cmp dl, [ds:bp + ffv_zw + FFPL_ON]
    jne .chg
    cmp bp, 2
    jae .n
    or bp, bp
    jnz .g1
    or cl, cl
    jnz .chg
    jmp short .n
.g1:
    or ch, ch
    jz .n
.chg:
..@ffv_q_zlamp:
    mov [ds:bp + ffv_zw + FFPL_ON], dl
    xor dh, dh                  ; DL = lit, DH = white
    cmp bp, 2
    jae .nw
    mov dh, [ds:bp + ffv_zw + FFPL_WHITE]
.nw:
    push cx
    push si
    push es
    push ds
    push bx
    push bp
    mov cl, [bx + PG_COST]
    sub cl, FFV_PGC
    xor ch, ch
    mov di, [bx + PG_SRC]
    mov ax, [ffv_cseg]
    mov es, ax
    mov ds, ax
    mov si, di                  ; (its place in the lists is its place in the room)
    sub si, [FFZB_ROOM]
    sub si, 3 * FFV_ZN
    mov bp, [FFZB_OFF]
    mov ax, [FFZB_ON]           ; (SS is not where they are: BP and AX go by way of BX)
    push ax
.l:
    pop ax
    push ax
    mov bx, bp
    shr dh, 1
    jc .white
    shr dl, 1
    jnc .o
    xchg ax, bx
.o:
    mov ax, [bx + si]
    stosw
    mov al, [bx + si + 2]
    stosb
.ln:
    add si, byte 3
    loop .l
    pop ax
    pop bp
    pop bx
    pop ds
    pop es
    pop si
    pop cx
    call ffv_zowe
.n:
    inc si
    inc bp
    add bx, PG_SIZE
    cmp bp, FFZ_NLG
    jb .g
    pop es
    pop si
    ret
.white:
    shr dl, 1
    mov ax, 3F3Fh
    stosw
    stosb
    jmp short .ln

; ffv_zball - the ball's flare, a frame when it is due, then its own colours again.
; Clobbers AX, BX, CX, DX, ES
ffv_zball:
    cmp byte [ffv_pbf], 0
    je .r
    mov ax, [ffv_now]
    sub ax, [ffv_pbn]
    js .r
    mov es, [ffv_cseg]
    mov bx, ffv_zgw + FFZ_GBALL * PG_SIZE
    mov al, [ffv_pbp]
    cmp al, [es:FFZB_NFL]
    jae .own
    inc byte [ffv_pbp]
    mov ah, 48
    mul ah
    add ax, [es:FFZB_FLARE]
    mov cl, [es:FFZB_TFL]
    xor ch, ch
    add cx, [ffv_now]
    mov [ffv_pbn], cx
    jmp short .put
.own:
    mov byte [ffv_pbf], 0
    mov ax, [es:FFZB_BALL]
.put:
    mov [bx + PG_SRC], ax
    jmp ffv_powe
.r:
    ret

; ffv_zend - AL = an end: its bank is put together, and is to be written, from its
; first colour; its runs are the ones that turn. What either end had in the window's
; queue is out of it. Clobbers AX, BX, CX, DX, SI, DI
ffv_zend:
..@ffv_q_zend:
    mov [ffv_zcur], al
    mov byte [ffv_zleft], FFV_ZN
    push es
    push bp
    mov es, [ffv_cseg]
    mov bp, [es:FFZB_ROOM]
    mov [ffv_zsrc], bp
    mov dl, al
    mov bx, ffv_zgw
.b:
    cmp dl, [bx + PG_FL + 1]
    jne .bn
    mov al, [bx + PG_AT]        ; where in the bank: 48 up, then 192 up
    sub al, FFV_ZART
    cmp al, 16
    jb .b1
    sub al, FFV_ZMOV - FFV_ZART - 16
.b1:
    mov ah, 3
    mul ah
    add ax, bp
    mov di, ax
    mov al, [bx + PG_COST]
    sub al, FFV_PGC
    mov ah, 3
    mul ah
    mov cx, ax
    mov si, [bx + PG_SRC]
    push ds
    push es
    pop ds
    shr cx, 1
    rep movsw
    adc cx, cx
    rep movsb
    pop ds
.bn:
    add bx, PG_SIZE
    cmp bx, ffv_zgw + FFV_ZGS
    jb .b
    pop bp
    pop es
    call ffv_zwake
    mov si, ffv_zrn             ; its own runs have slept: a whole time from now
    mov bx, FFV_ZGCYC
.r:
    cmp dl, [bx + PG_FL + 1]
    jne .rn
    mov ax, [ffv_now]
    add ax, [si + RN_TICKS]
    mov [si + RN_NEXT], ax
.rn:
    add si, RN_SIZE
    add bx, PG_SIZE
    cmp bx, [ffv_prge]
    jb .r
    mov cx, [ffv_now]
    mov [ffv_prx], cx           ; (each is looked at)
    mov bx, ffv_zgw + FFZ_GST * PG_SIZE ; what goes first, less the ends'
    mov ax, 1
.f:
    test [ffv_zfst], ax
    jz .fn
    cmp byte [bx + PG_FL + 1], 0
    je .fn
    and byte [bx + PG_FL], ~2
    xor [ffv_zfst], ax
.fn:
    add bx, byte PG_SIZE
    shl ax, 1
    jnz .f
    mov si, [ffv_pwh]           ; the queue, less the ends'
    mov di, si
.p:
    cmp si, [ffv_pwt]
    je .pe
    mov bx, [ffv_pwq + si]
    mov ah, [bx + PG_FL + 1]
    or ah, ah
    jz .k
    and byte [bx + PG_FL], ~2   ; (nor its own: the bank has them)
    jmp short .pn
.k:
    mov [ffv_pwq + di], bx
    inc di
    inc di
    and di, 2 * FFV_PQ - 1
.pn:
    inc si
    inc si
    and si, 2 * FFV_PQ - 1
    jmp short .p
.pe:
    mov [ffv_pwt], di
    ret

; -----------------------------------------------------------------------------
; ffv_sflip - FFV_FLIP for a table with ends: [ffv_line] is the next image's view.
;   it shows neither end        the bank of the end it did not come from is begun:
;                               the windows of this image write it
;   it shows the end that is in, and little or nothing of its bank is left: shown
;   ...or its bank is not whole and the glass shows neither end: what is left of it
;                               is written now, where nobody sees it
;   else                        THE VIEW GIVES WAY: line 200 or 224 is shown for this
;                               image, and the bank goes in while it stands
; Clobbers everything but DS
; -----------------------------------------------------------------------------
ffv_sflip:
    mov ax, [ffv_line]
    call ffv_zwhich             ; AL = the end wanted (0: neither)
    or al, al
    jnz .end
    mov ax, [ffv_cur]           ; THE GAP. Come from an end: the other's bank
    call ffv_zwhich
    or al, al
    jz .show                    ; (in the gap already: it is under way, or done)
    xor al, FFZ_LOW | FFZ_TOP
    cmp al, [ffv_zcur]
    je .show
    call ffv_zend
.show:
    call .out
    jmp ffv_start
.end:
    cmp al, [ffv_zcur]
    je .in
    call ffv_zend               ; (a jump, or a view that turned back)
    jmp short .gap
.in:
    mov cl, [ffv_zleft]
    or cl, cl
    jz .show
    cmp cl, FFV_ZROOM
    ja .gap
    test byte [ffv_zrow0], 1    ; (a box goes before the window's colours)
    jnz .now
    jmp short .show
.now:
    mov ax, [ffv_cur]           ; is the glass clear of both ends?
    call ffv_zwhich
    or al, al
    jnz .gap
    mov cl, FFV_ZN
    call ffv_zwr
    jmp short .show
.gap:
    push word [ffv_line]
    mov ax, FFZ_TOP1
    cmp ax, [ffv_line]
    ja .g
    mov ax, FFZ_LOW0 - 200
.g:
    mov [ffv_line], ax
    call .out
    call ffv_start
    pop word [ffv_line]
    ret
.out:                           ; THE BLANK MAY HAVE BEGUN since the engine saw that it had not (ffe_vout): a
    mov dx, 3DAh                ; bank put together is 14k clocks. A line written in it is behind the sync that
    xor cx, cx                  ; would have taken it, and the engine finds the blank and has the colours written:
.o:                             ; the new end's, under the view of the old, for a refresh
    in al, dx
    test al, 1
    loopnz .o
    ret

; ffv_zwhich - AX = a view's top line -> AL = the end it shows, or 0
ffv_zwhich:
    cmp ax, FFZ_TOP1
    jb .top
    cmp ax, FFZ_LOW0 - 200
    ja .low
    xor al, al
    ret
.top:
    mov al, FFZ_TOP
    ret
.low:
    mov al, FFZ_LOW
    ret

; -----------------------------------------------------------------------------
; ffv_zwin - A BLANKING WINDOW's front: what is left of a bank, FFV_ZROOM colours of
; it at most, HOWEVER LATE THE WINDOW IS - nobody sees them while the view is in the
; gap, and an image that shows their end has been let through with them owed. CL =
; what the window has room for -> what it has left for the queue. Clobbers the rest
; but DS
; -----------------------------------------------------------------------------
ffv_zwin:
    push cx
    mov al, [ffv_zleft]
    push ax
    mov cl, FFV_ZROOM
    call ffv_zwr
    pop ax
    sub al, [ffv_zleft]         ; AL = what went, and the two ways to it
    add al, 2 * FFV_PGC
    pop cx
    sub cl, al
    jnc .r
    xor cl, cl
.r:
    ret

; ffv_zwr - CL colours of the bank, or what is left of it, to the DAC. Clobbers
; everything but DS
ffv_zwr:
    mov al, [ffv_zleft]
    cmp cl, al
    jbe .n
    mov cl, al
.n:
    mov dx, 3C8h
.l:
    or cl, cl
    jz .r
    mov al, FFV_ZN              ; AL = the colour it is at
    sub al, [ffv_zleft]
    mov ch, 16                  ; CH = how many in one go: to the art's end, sixteen,
    cmp al, 16                  ; what is asked
    jae .mov
    sub ch, al
    add al, FFV_ZART
    jmp short .at
.mov:
    add al, FFV_ZMOV - 16
.at:
    cmp ch, cl
    jbe .c
    mov ch, cl
.c:
..@ffv_q_zwr:
    out dx, al
    sub cl, ch
    sub [ffv_zleft], ch
    mov al, 6
    mul ch
    mov di, ffv_unrolled + 96
    sub di, ax
    mov si, [ffv_zsrc]
    shr ax, 1
    add [ffv_zsrc], ax
    inc dx
    push ds
    mov ds, [ffv_cseg]
    call di
    pop ds
    dec dx
    jmp short .l
.r:
    ret

; ffv_zsync - every colour as it stands, into [ffv_pal]: the whole DAC is written next. The
; end is the one [ffv_line] shows; in the gap, the one that is in. Clobbers everything
; but DS
ffv_zsync:
    push ds
    pop es
    mov ax, [ffv_line]
    call ffv_zwhich
    or al, al
    jnz .e
    mov al, [ffv_zcur]
.e:
    call ffv_zend
    mov byte [ffv_zleft], 0
    mov bx, ffv_zgw
.g:
    mov al, [bx + PG_FL + 1]
    or al, al
    jz .w
    cmp al, [ffv_zcur]
    jne .n
.w:
    call ffv_pg1
.n:
    add bx, PG_SIZE
    cmp bx, ffv_zgw + FFV_ZGS
    jb .g
    ret

; ffv_zpeek - [ffv_line] is what FFV_PEEK is to show, while the table comes in: the
; end it shows has its bank in first, and the view stands in the gap meanwhile.
; Clobbers everything but DS
ffv_zpeek:
    cmp byte [ffv_peeked], 0    ; (nothing shows yet, the DAC is black: the whole of
    je ffv_zsync                ; it is written next)
    mov ax, [ffv_line]
    call ffv_zwhich
    or al, al
    jz .r
    cmp al, [ffv_zcur]
    je .r
    call ffv_zend
    push word [ffv_line]
    mov word [ffv_line], FFZ_LOW0 - 200
    call ffv_start
    mov dx, 3DAh                ; until a retrace has begun after that: bounded
    mov cx, 0FFFFh
.o:
    in al, dx
    test al, 8
    loopnz .o
    mov cx, 0FFFFh
.i:
    in al, dx
    test al, 8
    loopz .i
    mov cl, FFV_ZN
    call ffv_zwr
    pop word [ffv_line]
.r:
    ret

%macro FFVSPLIT_VARS 0
    align 2, db 0
ffv_pbk:    dw 0                ; a palette by state's block, in [ffv_dseg] (0: none;
                                ; 0FFFFh: the table has ends)
ffv_peng:   dw 0                ; the engine's segment
ffv_zbk:    dw 0                ; not 0: the table has ends
ffv_cseg:   dw 0                ; the segment the groups' colours are in (a table with
                                ; no ends: the ball's chunk)
ffv_zsrc:   dw 0                ; the next of the bank's colours there
ffv_zwl:    dw 0                ; the runs of the low end and both ends', a bit each;
ffv_zwt:    dw 0                ; ...of the top
ffv_zlkat:  dw FFZB_LOOK0       ; ffv_zlk's answer...
ffv_zlkof:  db 0, 0             ; ...and the look it is of
ffv_zfst:   dw 0                ; the state groups that go before the queue, owed: a bit each
ffv_zcur:   db 0                ; the end whose bank is in, or going in
ffv_zleft:  db 0                ; the colours of it still to write
ffv_zrow0:  db 0                ; FFV_BALLC's last answer (FFR_ROW0)
ffv_zway:   db 0                ; the way the runs' records have them turn
ffv_zgo:    db 0                ; a look goes over: the colours before the ball's box
    align 2, db 0
; from here to ffv_p1 is a palette by state's alone: the cycles' are laid over it
ffv_zgw:    times FFZ_NG * PG_SIZE db 0 ; the groups, as a window reads them...
ffv_zrn:    times FFZ_NCYC * RN_SIZE db 0 ; ...and the runs that turn
ffv_zw:     times FFPL_ZSIZE db 0 ; what the engine last asked for
%endmacro
