; =============================================================================
; os8088 - apps/flipper/ffocr.inc - EIGHT WAYS' RULES: osim.py's orules, clocks, tenth and
; what is under them - pts, won, lose, light, gull, person, letter - ported line for
; line (FLIPPER-SPEC 120.5). ffp_step calls ffp_rules in a step that has events, and
; ffp_clocks at its end unless a clip has the ball.
;
; The step's events are the list ([ffs_ev]), and what the rules raise joins its end and
; is read in its turn, as the model's is. What ffp_clocks raises is for the show alone.
; =============================================================================

; ffo_five - DX:AX five times, while he hangs eight. Keeps the rest
ffo_five:
    cmp word [ffs_hang_t], 0
    je .r
    push bx
    push cx
    mov bx, ax
    mov cx, dx
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    rcl dx, 1
    add ax, bx
    adc dx, cx
    pop cx
    pop bx
.r:
    ret

; ffo_pts - OSim's pts(): AX points; ffo_pts2 - DX:AX. Five times while he hangs eight.
; Clobbers AX, DX
ffo_pts:
    xor dx, dx
ffo_pts2:
    call ffo_five
    add ax, [ffs_score]
    adc dx, [ffs_score + 2]
    cmp dx, FFOC_SCOREMAX >> 16
    jb .s
    ja .max
    cmp ax, FFOC_SCOREMAX & 0FFFFh
    jbe .s
.max:
    mov ax, FFOC_SCOREMAX & 0FFFFh
    mov dx, FFOC_SCOREMAX >> 16
.s:
    mov [ffs_score], ax
    mov [ffs_score + 2], dx
    ret

; ffo_more - the count at BX, one more, to FFOC_MANY. Keeps every register
ffo_more:
    cmp word [bx], FFOC_MANY
    jae .r
    inc word [bx]
.r:
    ret

; -----------------------------------------------------------------------------
; ffp_won - won(f): AX = whose fin. A blow towards it, or the ball in the clam. CF = 1: that
; fin was still to be won. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_NEED   equ 2               ; blows, for the first three (osim.py NEED: the rest want 1)
ffp_won:
    mov cx, ax                  ; CL = the fin
    mov dx, 1
    shl dx, cl
    test [ffs_got], dx
    jnz .no
    cmp al, FFOF_BOAT
    jae .win
    mov bx, ax
    shl bx, 1
    inc word [ffs_blows + bx]
    cmp word [ffs_blows + bx], FFOC_NEED
    jae .win
    mov ax, 1000
    call ffo_pts
    FP_EMIT FFEV_MORE, cl
    stc
    ret
.no:
    clc
    ret
.win:
    or [ffs_got], dx
    mov al, 1 << 2              ; (fin f is flipper f + 2)
    shl al, cl
    or [fin_on], al
    mov byte [fin_new], 0FFh
    mov ax, 25000
    call ffo_pts
    mov ax, [ffq + FFQ_FIN_SAFE] ; a while with nothing to lose
    cmp [ffs_safe_t], ax
    jge .s
    mov [ffs_safe_t], ax
.s:
    FP_EMIT FFEV_FIN, cl
    cmp word [ffs_got], 63
    jne .yes
    xor ax, ax                  ; HANG EIGHT
    cmp [ffs_sun_t], ax
    je .h
    mov [ffs_sun_t], ax
    mov [ffs_gulls], ax
    FP_EMIT FFEV_SUNEND
.h:
    mov ax, [ffq + FFQ_HANG_T]
    mov [ffs_hang_t], ax
    mov [ffs_safe_t], ax
    FP_EMIT FFEV_HANG
    mov ax, FFOH_HANG
    call ffp_pause
.yes:
    stc
    ret

; ffo_hang_over - hang_over(): everybody takes their own back. Clobbers AX, CX, DI, ES
ffo_hang_over:
    push ds
    pop es
    xor ax, ax
    mov [ffs_got], ax
    mov di, ffs_blows
    mov cx, 3
    rep stosw
    mov di, ffs_fp + 4
    mov cx, FFT_NFL - 2
    rep stosw
    mov di, fin_fd + 4
    mov cx, FFT_NFL - 2
    rep stosw
    mov di, fin_side + 4
    mov cx, FFT_NFL - 2
    rep stosw
    mov byte [fin_on], 3
    mov byte [fin_new], 0FFh
    FP_EMIT FFEV_HANGEND
    ret

; -----------------------------------------------------------------------------
; ffp_lose - lose(how): AX = FFOL_*. A fed friend has it out of there, once; and there is a
; while when it comes back. Clobbers all but DS
; -----------------------------------------------------------------------------
ffp_lose:
    cmp al, FFOL_FLAT
    jae .nf
    mov cl, al
    mov dx, 1
    shl dx, cl                  ; (the pelican's fish, the boy's)
    test [ffs_fed], dx
    jz .nf
    xor [ffs_fed], dx
    push ax
    FP_EMIT FFEV_SCOOP, al
    pop ax
    jmp ffp_carry
%if FFOL_URCHIN != FFOP_URCHIN || FFOL_CRAB != FFOP_CRAB || FFOL_CRAB != 1
 %error "ffp_lose: how it is lost is the way it is carried"
%endif
.nf:
    cmp word [ffs_safe_t], 0
    je .lost
    FP_EMIT FFEV_SAVED, al
    mov ax, 1
    jmp ffp_serve
.lost:
    FP_EMIT FFEV_LOST, al
    cmp word [ffs_extra], 0
    je .ball
    mov word [ffs_extra], 0
    FP_EMIT FFEV_BALL
    jmp short .serve
.ball:
    mov ax, [ffs_ball]
    inc ax
    mov [ffs_ball], ax
    cmp ax, [ffe_balls]         ; (the options': the model's game is of three)
    ja .over
.serve:
    xor ax, ax
    jmp ffp_serve
.over:
    mov word [ffs_state], FFST_OVER
    mov word [ffs_clip], FFOH_GAMEOVER
    call ffo_nearer
    mov [ffs_clipon], cx
    FP_EMIT FFEV_OVER
    ret

; -----------------------------------------------------------------------------
; ffo_gull - gull(n): SI = n. Hit from above it may let something go; the first off a throw;
; and light(n), a light on it: with all three a SUNDAY SET, and after the first they want
; it twice. Clobbers all but DS, SI
; -----------------------------------------------------------------------------
FFOC_ABOVE  equ 230             ; 64ths: three lines and more (osim.py's own)
ffo_gull:
    mov ax, [ffs_dirt]
    or ax, [ffs_dropy]
    or ax, [ffs_splat_t]
    or ax, [ffs_dirt_t]
    jnz .p
    FO_64 ffs_y
    mov bx, si
    shl bx, 1
    add ax, FFOC_ABOVE
    cmp ax, [ffs_gy + bx]
    jge .p
    mov ax, 10
    call ffp_rnd
    cmp al, 3
    jae .p
    lea ax, [si + 1]
    mov [ffs_dirt], ax
    mov ax, [ffq + FFQ_DIRT_T]
    mov [ffs_dirt_t], ax
.p:
    mov ax, 100
    call ffo_pts
    cmp word [ffs_first], 0
    je .light
    mov word [ffs_first], 0
    cmp si, [ffs_lit]
    jne .light
    mov ax, 5000
    call ffo_pts
    FP_EMIT FFEV_THROW
.light:
    mov ax, [ffs_hang_t]
    or ax, [ffs_sun_t]
    jnz .r
    mov cx, si
    mov dx, 1
    shl dx, cl
    test [ffs_gulls], dx
    jnz .r
    or [ffs_gulls], dx
    mov ax, 500
    call ffo_pts
    mov ax, si
    FP_EMIT FFEV_LIT, al
    cmp word [ffs_gulls], 7
    jne .r
    cmp word [ffs_suns], 0
    je .sun
    cmp word [ffs_sunlap], 0
    jne .sun
    mov word [ffs_sunlap], 1
    mov word [ffs_gulls], 0
    FP_EMIT FFEV_AGAIN
.r:
    ret
.sun:
    mov word [ffs_sunlap], 0
    mov ax, [ffq + FFQ_SUN_T]
    mov [ffs_sun_t], ax
    mov ax, [ffq + FFQ_SAFE_T]
    cmp [ffs_safe_t], ax
    jge .s1
    mov [ffs_safe_t], ax
.s1:
    mov bx, ffs_suns
    call ffo_more
    mov ax, [ffq + FFQ_SUN_SET]
    mov [ffs_set_t], ax
    mov word [ffs_setn], 1
    mov ax, 10000
    call ffo_pts
    FP_EMIT FFEV_SUN
    cmp word [ffs_state], FFST_PLAY
    jne .r
    mov ax, FFOH_SUNSET
    jmp ffp_pause

; -----------------------------------------------------------------------------
; ffo_person - person(f, side): AX = whose fin; the pelican and the boy (0 and 1) have a side.
; Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_DUCK   equ 60416           ; x 236 (osim.py's own): the hole in the wreck is right of it
ffo_person:
    cmp al, FFOF_BOY
    ja .blow
    mov bx, ax
    shl bx, 1
    cmp word [ffs_state], FFST_PLAY
    jne .blow
    cmp word [ffs_toss_t + bx], 0
    jne .blow
    mov cl, al                  ; with no fin of theirs left to win, and the top one won
    mov dl, 101b
    shl dl, cl
    mov dh, [ffs_got]
    and dh, dl
    cmp dh, dl
    jne .blow
    mov dx, [ffq + FFQ_TOSS_T]  ; UPSTAIRS
    mov [ffs_toss_t + bx], dx
    push ax
    mov ax, 1000
    call ffo_pts
    pop ax
    push ax
    FP_EMIT FFEV_TOSS, al
    pop ax
    add ax, FFOP_TOSSL
    jmp ffp_carry
%if FFOF_PELICAN != 0 || FFOF_BOY != 1 || FFOP_TOSSR != FFOP_TOSSL + 1 || FFOF_DIVER != 2
 %error "ffo_person: whose fin, and whose way upstairs"
%endif
.blow:
    push ax
    call ffp_won
    pop bx
    jc .r
    mov ax, 500
    call ffo_pts
    cmp bl, FFOF_BOAT           ; with the duck gone there is a hole, and gold behind it
    jne .r
    cmp word [ffs_state], FFST_PLAY
    jne .r
    cmp word [ffs_x + 2], 0
    jne .h
    cmp word [ffs_x], FFOC_DUCK
    jbe .r
.h:
    mov ax, FFOP_HOLE
    jmp ffp_carry
.r:
    ret

; =============================================================================
; ffp_rules - orules(). Clobbers everything but DS
; =============================================================================
ffp_rules:
..@ffp_t_rules0:
    xor bp, bp                  ; BP = the event, 2 x its place
.e:
    mov ax, [ds:bp + ffs_ev]
    inc bp
    inc bp
    mov si, ffo_ruled
    mov cx, FFOC_NRULE
.s:
    cmp ah, [si]
    je .do
    add si, 3
    loop .s
.n:
    cmp bp, [ffs_nev]
    jb .e
..@ffp_t_rules1:
    ret
.do:
    push bp
    xor ah, ah                  ; AX = its argument
    call [si + 1]
    pop bp
    jmp short .n
%macro FO_RULE 2
    db FFEV_%1
    dw %2
%endmacro
ffo_ruled:
    FO_RULE FLIP, ffo_r_flip
    FO_RULE GULL, ffo_r_gull
    FO_RULE GONDOLA, ffo_r_gondola
    FO_RULE PELICAN, ffo_r_pelican
    FO_RULE BOY, ffo_r_boy
    FO_RULE DIVER, ffo_r_diver
    FO_RULE MORAY, ffo_r_moray
    FO_RULE BOAT, ffo_r_boat
    FO_RULE EYE, ffo_r_eye
    FO_RULE SHUT, ffo_r_shut
    FO_RULE CAUGHT, ffo_r_caught
FFOC_NRULE  equ ($ - ffo_ruled) / 3

ffo_r_flip:                     ; the last to strike was one at the top?
    sub al, 4
    cmp al, 2
    mov al, 0
    adc al, al
    mov [ffs_top], ax
    ret
ffo_r_gull:
    mov si, ax
    jmp ffo_gull
ffo_r_pelican:
    mov ax, FFOF_PELICAN
    jmp short ffo_r_who
ffo_r_boy:
    mov ax, FFOF_BOY
    jmp short ffo_r_who
ffo_r_diver:
    mov ax, FFOF_DIVER
    jmp short ffo_r_who
ffo_r_boat:
    cmp word [ffs_boat_t], 0
    jne ffo_r_none
    mov ax, [ffq + FFQ_BOAT_T]
    mov [ffs_boat_t], ax
    mov ax, FFOF_BOAT
    jmp short ffo_r_who
ffo_r_moray:
    mov ax, FFOF_MORAY
ffo_r_who:
    jmp ffo_person
ffo_r_none:
    ret
ffo_r_gondola:
    cmp word [ffs_hang_t], 0
    je .shut
    cmp word [ffs_state], FFST_PLAY
    jne .shut
    FO_AT FFO_GONDOLA_IN        ; its doors hang open
    call ffo_have
    FP_EMIT FFEV_ABOARD
    mov ax, FFOH_GONDOLA
    xor cx, cx
    jmp ffp_hold_for
.shut:
    mov ax, 500
    cmp word [ffs_top], 0
    je .p
    mov word [ffs_top], 0
    mov bx, ffs_pot
    call ffo_more
    mov ax, 5000
    call ffo_pts
    FP_EMIT FFEV_KNOCK
    ret
.p:
    jmp ffo_pts
ffo_r_eye:
    mov ax, [ffq + FFQ_AIR]
    mov [ffs_air], ax
    inc word [ffs_whale]
    cmp word [ffs_whale], 2
    jae .up
    mov ax, 5000
    call ffo_pts
    FP_EMIT FFEV_STIR
    ret
.up:                            ; awake: it blows
    mov word [ffs_whale], 0
    mov bx, ffs_spouts
    call ffo_more
    mov ax, 25000
    mul word [ffs_spouts]
    call ffo_pts2
    FP_EMIT FFEV_SPOUT
    cmp word [ffs_state], FFST_PLAY
    jne ffo_r_none
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_vy], ax
    mov ax, FFOH_SPOUT
    jmp short ffo_r_below
ffo_r_shut:
    cmp word [ffs_state], FFST_PLAY
    jne ffo_r_none
    FO_AT FFO_CLAM_IN
    call ffo_have
    mov ax, FFOH_SHUT
    test byte [ffs_got], 1 << FFOF_CLAM
    jz ffo_r_below
    mov ax, FFOH_PEARL
ffo_r_below:
    mov cx, 1
    jmp ffp_hold_for
; ffo_thief_pays - DX:AX = the thief's worth, AX of its moves on: less the longer it has it
ffo_thief_pays:
    mul word [ffq + FFQ_FLY_PAY]
    add ax, 8000h
    adc dx, 0
    mov ax, 20
    sub ax, dx
    mov dx, 1000
    mul dx
    ret
ffo_r_caught:
    mov si, ax
    shl si, 1
    mov ax, [ffs_thk]
    call ffo_thief_pays
    mov [ffo_paid], ax          ; (for the displays)
    call ffo_pts2
    mov ax, [ffs_gx + si]
    mov [ffs_hx], ax
    mov ax, [ffs_gy + si]
    mov [ffs_hy], ax
    call ffo_thome
    mov bx, ffs_caught
    call ffo_more
    cmp word [ffs_caught], 3
    jne .r
    mov word [ffs_extra], 1
    FP_EMIT FFEV_EXTRA
.r:
    ret
; ffo_have - the ball at the place SI, still. Clobbers AX, CX, SI, DI, ES
ffo_have:
    call ffo_put
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_vy], ax
    ret

; -----------------------------------------------------------------------------
; ffo_letter - letter(): the ball has opened a bottle. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_letter:
    mov ax, 3000
    call ffo_pts
    mov ax, [ffs_letters]
    mov cx, ax                  ; CL = the letter
    inc ax
    cmp al, 5
    jb .n
    xor ax, ax
.n:
    mov [ffs_letters], ax
    mov word [ffs_botx], 0
    FP_EMIT FFEV_LETTER, cl
    cmp cl, 1
    jb .fish
    je .big
    cmp cl, 3
    jb .cash
    je .lit
    mov word [ffs_whale], 1     ; IT WAKES
    FP_EMIT FFEV_STIR
    ret
.fish:
    mov word [ffs_fed], 3
    FP_EMIT FFEV_FED, 3
    ret
.big:
    mov ax, FFOW_BIG
    call ffp_swell
    FP_EMIT FFEV_SWELL, 2
    ret
.cash:
    mov ax, 50000
    jmp ffo_pts
.lit:
    mov ax, [ffs_hang_t]
    or ax, [ffs_sun_t]
    jnz .r
    mov word [ffs_gulls], 3
    mov word [ffs_sunlap], 1
    mov si, 2
    jmp ffo_gull
.r:
    ret

; -----------------------------------------------------------------------------
; ffp_clocks - clocks(): the end of a step that no clip has. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_DEEP   equ 116736          ; line 380: he puts his head down to look...
FFOC_BOT0   equ 88781           ; ...and 15 lines either side of the bottle's (osim.py's own)
FFOC_BOT1   equ 97997
ffp_clocks:
..@ffo_t_clk0:
    cmp word [ffs_dropy], 0
    je .nd
    mov ax, [ffs_dropv]
    add ax, [ffq + FFQ_DROP_G]
    mov [ffs_dropv], ax
    add ax, [ffs_dropy]
    mov [ffs_dropy], ax
    cmp ax, [ffq + FFQ_DROP_END]
    jbe .nd
    mov word [ffs_dropy], 0
    mov ax, [ffq + FFQ_SPLAT_T]
    mov [ffs_splat_t], ax
    FP_EMIT FFEV_SPLAT
.nd:
    cmp byte [ffs_state], FFST_PLAY
    je .play
    mov word [ffs_nip], 0
.ten:
    dec word [ffs_tenth]
    jz .tenth
..@ffo_t_clk1:
    ret
.tenth:
    mov ax, [ffq + FFQ_TENTH]
    mov [ffs_tenth], ax
    jmp ffp_tenth
.play:
    cmp byte [ffs_wet], 2
    jne .shallow
    mov ax, [ffs_y + 1]         ; (whole units decide, but in the line's own)
    cmp ax, [ffo + FFO_BREATH + 1]
    jb .breath
    ja .deep
    mov al, [ffs_y]
    cmp al, [ffo + FFO_BREATH]
    jbe .breath
.deep:
    dec word [ffs_air]
    jnz .sea
    FP_EMIT FFEV_FLAT           ; out of breath
    mov ax, FFOP_FLAT
    call ffp_carry
    mov word [ffs_clip], FFOH_FLAT
    mov word [ffs_clipon], 1
    ret
.breath:
    mov ax, [ffs_air]
    cmp ax, [ffq + FFQ_AIR]
    je .sea
    call .in
.sea:
    cmp word [ffs_shk], 0
    je .ns
    call ffp_shoal_met
    jnc .ns
    mov word [ffs_shk], 0
    mov ax, [ffq + FFQ_SHOAL_ATE]
    mov [ffs_shoal_t], ax
    mov ax, 2000
    call ffo_pts
    mov ax, [ffs_fed]
    mov cx, 1                   ; CX = whose, CL - 1 its number: he first, then the boy
    test al, cl
    jz .feed
    inc cx
    test al, cl
    jz .feed
    push cx
    mov ax, 8000
    call ffo_pts
    pop cx
    jmp short .fed
.feed:
    or [ffs_fed], cx
    dec cx
.fed:
    FP_EMIT FFEV_FED, cl
.ns:
    mov ax, [ffs_splat_t]
    or ax, ax
    jz .bot
    cmp ax, [ffq + FFQ_SPLAT_WET]
    jge .bot
    cmp word [ffs_y + 2], FFOC_DEEP >> 16
    jb .bot
    ja .cl
    cmp word [ffs_y], FFOC_DEEP & 0FFFFh
    jbe .bot
.cl:
    call ffo_clean
    jmp short .bot
.shallow:
    mov ax, [ffs_air]
    cmp ax, [ffq + FFQ_AIR]
    je .bot
    call .in
.bot:
    cmp word [ffs_botx], 0
    je .nip
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, (FFOC_BOT0 + 1) & 0FFFFh
    sbb dx, (FFOC_BOT0 + 1) >> 16
    jnz .nip
    cmp ax, FFOC_BOT1 - FFOC_BOT0 - 1
    jae .nip
    FO_64 ffs_x
    sub ax, [ffs_botx]
    add ax, 959
    cmp ax, 2 * 960 - 1
    jae .nip
    call ffo_letter
    cmp word [ffs_state], FFST_PLAY
    je .nip
    ret
.nip:
    cmp byte [ffs_wet], 1
    jne .safe
    mov ax, [ffs_x]
    mov dx, [ffs_x + 2]
    mov bx, ffo + FFO_EDGE
    xor cx, cx                  ; CX = whose edge: the urchins', the crab's
    call ffo_over
    jb .edge
    inc cx
    add bx, 4
    call ffo_over
    ja .edge
.safe:
    mov word [ffs_nip], 0
    jmp .ten
.edge:
    mov ax, [ffs_nip]
    inc ax
    mov [ffs_nip], ax
    cmp ax, [ffq + FFQ_NIP]
    ja .has
    jmp .ten
.has:
    mov word [ffs_nip], 0
    mov ax, cx
    call ffp_lose
    jmp .ten
.in:                            ; AX = its breath, which is not whole: a step's more
    add ax, [ffq + FFQ_AIR_IN]
    cmp ax, [ffq + FFQ_AIR]
    jbe .is
    mov ax, [ffq + FFQ_AIR]
.is:
    mov [ffs_air], ax
    ret

; ffo_clean - clean(): it is washed off him. Clobbers AX, DX
ffo_clean:
    mov word [ffs_splat_t], 0
    mov ax, 2500
    call ffo_pts
    FP_EMIT FFEV_CLEAN
    ret

; -----------------------------------------------------------------------------
; ffp_tenth - tenth(): a tenth of a second has gone by. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_HEAD   equ 158 * 64        ; 64ths (osim.py's own): the middle of his head, and how near
FFOC_HEADR  equ 26 * 64
ffp_tenth:
    xor ax, ax
    xchg ax, [ffs_bump0]
    xchg ax, [ffs_bump1]
    mov [ffs_bump2], ax
    mov bx, ffs_cool
    mov cx, FFOC_NCOOL
.c:
    cmp word [bx], 0
    je .cn
    dec word [bx]
.cn:
    inc bx
    inc bx
    loop .c
    cmp word [ffs_state], FFST_WAIT ; (a mode's clock stands while there is no ball)
    je .turn
    cmp word [ffs_hang_t], 0
    je .sun
    dec word [ffs_hang_t]
    jnz .sun
    call ffo_hang_over
.sun:
    cmp word [ffs_sun_t], 0
    je .turn
    dec word [ffs_sun_t]
    jnz .turn
    xor ax, ax
    mov [ffs_gulls], ax
    mov [ffs_setn], ax
    mov ax, [ffq + FFQ_SUN_REST]
    mov [ffs_set_t], ax
    FP_EMIT FFEV_SUNEND
.turn:                          ; THE CURRENT TURNS
    cmp word [ffs_turn_t], 0
    je .set
    dec word [ffs_turn_t]
    jnz .set
    cmp word [ffs_botx], 0      ; (a bottle comes in where it has run to till now, and
    jne .nb                     ; will be coming from)
    mov ax, [ffs_botn]
    or ax, ax
    jnz .bn
    mov cx, 255 * 64
    mov bl, 1
    cmp word [ffs_side], 0
    jg .bp
    mov cx, 65 * 64
    dec bx
.bp:
    mov [ffs_botx], cx
    FP_EMIT FFEV_BOTTLE, bl
    mov ax, [ffs_botn]
.bn:
    inc ax
    cmp ax, [ffq + FFQ_BOTTLE_EVERY]
    jb .bs
    xor ax, ax
.bs:
    mov [ffs_botn], ax
.nb:
    neg word [ffs_side]
    mov al, 1
    jns .tr
    dec ax
.tr:
    FP_EMIT FFEV_TURN, al
.set:                           ; THE SETS: small, small, big, and a lull. A Sunday Set has
    mov cx, [ffs_set_t]         ; none: small, big, small, big
    cmp word [ffs_state], FFST_WAIT
    jne .run
    cmp word [ffs_sun_t], 0
    jne .drop
    jcxz .drop
    dec word [ffs_set_t]
    jmp short .drop
.run:
    jcxz .send
    dec cx
    mov [ffs_set_t], cx
    jnz .drop
.send:
    mov si, [ffs_setn]          ; SI = which of the three
    cmp word [ffs_sun_t], 0
    je .s1
    or si, si
    jnz .s1
    inc si
.s1:
    xor ax, ax
    cmp si, 2
    jne .s2
    mov ax, FFOW_BIG
.s2:
    call ffp_swell
    mov ax, si
    FP_EMIT FFEV_SWELL, al
    FO_K
    mov ax, [bx + FFQ_SET_T]
    cmp word [ffs_sun_t], 0
    jne .s3
    shl si, 1
    mov ax, [bx + si + FFQ_SET_T]
    shr si, 1
.s3:
    mov [ffs_set_t], ax
    inc si
    cmp si, 3
    jb .s4
    mov ax, [ffq + FFQ_TURN_T]
    mov [ffs_turn_t], ax
    xor si, si
.s4:
    mov [ffs_setn], si
.drop:                          ; WHAT A GULL LETS GO, over his head
    mov si, [ffs_dirt]
    or si, si
    jz .splat
    dec si
    mov bx, si
    shl bx, 1
    mov ax, [ffs_gx + bx]
    mov cx, ax
    sub ax, FFOC_HEAD - FFOC_HEADR + 1
    cmp ax, 2 * FFOC_HEADR - 1
    jae .splat
    mov word [ffs_dirt], 0
    mov [ffs_dropx], cx
    mov ax, [ffs_gy + bx]
    mov dx, 54613
    mul dx
    mov ax, dx
    shl ax, 1
    shl ax, 1
    add ax, 2048
    mov [ffs_dropy], ax
    mov ax, [ffq + FFQ_DROP_V]
    mov [ffs_dropv], ax
    mov ax, si
    FP_EMIT FFEV_DROP_, al
.splat:                         ; ...and the big wave has it off him
    mov ax, [ffs_splat_t]
    or ax, ax
    jz .thief
    dec ax
    mov [ffs_splat_t], ax
    jz .thief
    cmp ax, [ffq + FFQ_SPLAT_WET]
    jge .thief
    xor bx, bx
.w:
    test byte [ffs_wavef + bx], FFOW_BIG
    jz .wn
    mov ax, [ffs_wave + bx]
    cmp ax, [ffq + FFQ_COME]
    ja .wash
.wn:
    xor bl, 2
    jnz .w
    jmp short .thief
.wash:
    call ffo_clean
.thief:
    mov ax, [ffs_th]
    or ax, [ffs_thief_t]
    or ax, [ffs_state]          ; (loose: 0)
    or ax, [ffs_hang_t]
    or ax, [ffs_sun_t]
    jnz .shoal
    call ffp_steal
.shoal:
    cmp word [ffs_shk], 0
    jne .r
    cmp word [ffs_shoal_t], 0
    je .out
    dec word [ffs_shoal_t]
    jnz .r
.out:
    mov ax, [ffs_shoals]
    xor ax, 1
    mov [ffs_shoals], ax
    mov [ffs_shd], ax           ; (0 while it was 1: what it is now)
    call ffp_shoal_moves
    mov al, [ffs_shd]
    FP_EMIT FFEV_SHOAL, al
.r:
    ret
