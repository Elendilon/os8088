; =============================================================================
; os8088 - apps/flipper/ffk640r.inc - 640K's RULES: ksim.py's krules, relight,
; earn, fit, program and turbo_off, ported line for line (FLIPPER-SPEC 74).
; Part of the table's own code (ffk640.asm); ffp_step ends in ffp_rules, once a
; step, after the ball.
;
; The step's events are the list ([ffs_ev]), and what the rules raise joins
; its end and is read in its turn, as the model's is. The points of a step
; add up in [ffp_add] (32 bits) and are multiplied once.
; =============================================================================

; points: FFK_ADD n for a constant that fits a word, or AX, onto [ffp_add]. A call:
; an event is seldom, and eleven bytes a place were 640K's room (FLIPPER-SPEC
; 118.5). AX = the points after it
%macro FFK_ADD 1
 %ifnidni %1, ax
    mov ax, %1
 %endif
    call ffk_add
%endmacro
ffk_add:
    add [ffp_add], ax
    adc word [ffp_add + 2], 0
    ret

; -----------------------------------------------------------------------------
; ffk_relight - the lit slot: the cheapest card that can be bought now, and of
; two at one price the first of LIT_ORDER. Asked only when the parts or the
; cards change. Clobbers AX, BX, CX, SI
; -----------------------------------------------------------------------------
ffk_relight:
    mov word [ffs_lit], FFK_NOLIT
    mov cx, [ffs_parts]
    inc cx                      ; CX = best: a price it cannot pay
    xor si, si
.i:
    mov bl, [ffk_order + si]
    xor bh, bh
    shl bx, 1
    mov ax, [ffs_cards + bx]
    cmp ax, 3
    jae .n
    inc ax
    cmp ax, cx
    jae .n
    mov cx, ax
    shr bx, 1
    mov [ffs_lit], bx
.n:
    inc si
    cmp si, 5
    jb .i
    ret
ffk_order:  db FFKD_VIDEO, FFKD_SOUND, FFKD_DISK, FFKD_TURBO, FFKD_MEMORY

; ffk_earn - AX parts earned below; past nine they are lost. Clobbers AX, BX,
; CX, SI
ffk_earn:
    mov bx, [ffs_parts]
    cmp bx, FFK_PARTSMAX
    jae .r
    add bx, ax
    cmp bx, FFK_PARTSMAX
    jbe .s
    mov bx, FFK_PARTSMAX
.s:
    mov [ffs_parts], bx
    mov al, bl
    FP_EMIT FFEV_PART, al
    jmp short ffk_relight
.r:
    ret

; -----------------------------------------------------------------------------
; ffk_fit - slot CL used, from the bus (CH = 0) or shot up through (1): its next
; card, if there are the parts. -> AX = the points. Clobbers BX, CX, DX, SI
; -----------------------------------------------------------------------------
ffk_fit:
    mov bl, cl
    xor bh, bh
    shl bx, 1
    mov dx, [ffs_cards + bx]    ; DX = c
    cmp dx, 3
    jne .buy
    mov al, cl
    FP_EMIT FFEV_CARDFULL, al
    mov ax, 1000
    jmp short .below
.buy:
    cmp [ffs_parts], dx
    ja .has
    mov al, dl                  ; how many are missing, in bits 4 to 7
    inc al
    sub al, [ffs_parts]
    mov ah, 16
    mul ah
    or al, cl
    FP_EMIT FFEV_NEEDPARTS, al
    mov ax, 500
    jmp short .recalc
.has:
    mov ax, 1000
    push dx
    mov dl, cl
    xor dh, dh
    cmp dx, [ffs_lit]
    pop dx
    jne .p
    mov ax, 5000
.p:
    push ax
    push cx
    inc dx
    sub [ffs_parts], dx
    mov [ffs_cards + bx], dx
    mov al, cl
    FP_EMIT FFEV_CARD, al
    cmp cl, FFKD_DISK
    jne .nd
    xor ax, ax                  ; the drive opens, and is lit
    mov [ffp_sg1], ax
    inc ax
    mov [ffs_gate], ax
    mov [ffs_dlit], ax
.nd:
    call ffk_relight
    pop cx
    pop ax
.below:
    or ch, ch
    jz .recalc
    shl ax, 1
.recalc:
    cmp word [ffs_mode], FFKP_RECALC ; (RECALC lights all five)
    jne .r
    mov ax, 5000
    or ch, ch
    jz .r
    shl ax, 1
.r:
    ret

; ffk_program - AX = the program to run. Clobbers AX
ffk_program:
    push bx
    mov bx, ax
    mov [ffs_mode], ax
    xor ax, ax
    mov [ffs_debug_n], ax
    mov [ffs_recalc], ax
    mov [ffs_pc_best], ax
    mov ax, [ffq + FFQ_MODE_T]
    cmp bl, FFKP_BOOTED
    jne .n
    mov ax, [ffq + FFQ_BOOT_T]
    mov [ffs_mode_t], ax
    pop bx
    FFK_EMIT FFEV_BOOT
    ret
.n:
    mov [ffs_mode_t], ax
    lea ax, [bx + 1]
    cmp bl, 5
    jb .m
    mov ax, 1
.m:
    mov [ffs_next_mode], ax
    cmp bl, FFKP_MEMTEST
    jne .e
    mov word [ffs_drop_t], 1    ; (the ball is in the drive: clear of the bank)
.e:
    mov al, bl
    pop bx
    FP_EMIT FFEV_PROGRAM, al
    ret

; ffk_turbo_off. Clobbers AX
ffk_turbo_off:
    mov word [ffs_turbo], 0
    mov word [ffq + FFQ_STEPS], FFK_STEPS
    mov ax, FFEV_TURBOOFF << 8
    jmp ffp_emit

; ffk_score - DX:AX points more, and the score stops at 9,999,999. Clobbers AX, DX
ffk_score:
    add ax, [ffs_score]
    adc dx, [ffs_score + 2]
    cmp dx, 9999999 >> 16
    jb .sc
    ja .top
    cmp ax, 9999999 & 0FFFFh
    jbe .sc
.top:
    mov ax, 9999999 & 0FFFFh
    mov dx, 9999999 >> 16
.sc:
    mov [ffs_score], ax
    mov [ffs_score + 2], dx
    ret

; -----------------------------------------------------------------------------
; THE PLAY CLOCKS ARE OWED, as Event Horizon's are (ffrules.inc; FLIPPER-SPEC 118.13).
; The model takes a step from mode_t and save_t and moves the heat in every step
; with the ball loose: three or four words looked at, 140 clocks, and 290 with
; Turbo in. Here a step takes one from [ffp_tleft], the steps to the next one a
; clock has something to do on - a program's end, the bar full, the bar cold -
; and [ffp_tdue0] less that is what the three are owed. PAID (ffk_pay) before
; anything reads or writes one: the step's events, Turbo's key, an image's end
; (ffk_where) - so what shows them reads what the model has. ARMED (ffk_arm)
; where one may have been set: behind a step's events, and on the step that was
; due. A host that writes a clock writes both words 1: the next step is due.
; -----------------------------------------------------------------------------
; ffk_pay - the steps owed are paid. Clobbers AX, BX, CX, DX
ffk_pay:
    mov ax, [ffp_tleft]
    mov cx, ax
    xchg cx, [ffp_tdue0]
    sub cx, ax                  ; CX = the steps owed
    jz .r
    mov ax, [ffs_mode_t]        ; (it comes to 0 on the step that is due, no sooner)
    or ax, ax
    jz .s
    sub ax, cx
    mov [ffs_mode_t], ax
.s:
    mov ax, [ffs_save_t]
    sub ax, cx
    jae .s1
    xor ax, ax
.s1:
    mov [ffs_save_t], ax
    mov bx, [ffs_cards + 2 * FFKD_TURBO]
    shl bx, 1
    cmp word [ffs_turbo], 0
    je .cool
    mov ax, [ffq + FFQ_HEAT_UP + bx] ; Turbo: the heat rises by the card
    mul cx
    add [ffs_heat], ax
.r:
    ret
.cool:
    mov ax, [ffq + FFQ_HEAT_DN]
    cmp word [ffs_hot], 0       ; (tripped, it cools by the card, and slowly)
    je .c1
    mov ax, [ffq + FFQ_HOT_DN + bx]
.c1:
    mul cx
    or dx, dx
    jnz .cold
    sub [ffs_heat], ax
    ja .r
.cold:
    xor ax, ax
    mov [ffs_heat], ax
    mov [ffs_hot], ax
    ret

; ffk_arm - [ffp_tleft], [ffp_tdue0]: the steps to the next one a clock has something
; to do on, nothing owed: the program's end; with Turbo in the step the bar is full on,
; else the one it is cold on. Clobbers AX, BX, CX, DX
ffk_arm:
    mov cx, [ffs_mode_t]
    or cx, cx                   ; (0: none runs - 65,535 steps)
    jnz .h
    dec cx
.h:
    mov ax, [ffs_heat]
    mov bx, [ffs_cards + 2 * FFKD_TURBO]
    shl bx, 1
    cmp word [ffs_turbo], 0
    je .cool
    neg ax
    add ax, [ffq + FFQ_HEAT_MAX]
    mov bx, [ffq + FFQ_HEAT_UP + bx]
    jmp short .div
.cool:
    or ax, ax
    jz .set
    cmp word [ffs_hot], 0
    mov bx, [ffq + FFQ_HOT_DN + bx]
    jne .div
    mov bx, [ffq + FFQ_HEAT_DN]
.div:
    or bx, bx                   ; (no card: it does not move)
    jz .set
    dec ax                      ; AX / BX, up: the step it gets there on
    xor dx, dx
    div bx
    inc ax
    cmp ax, cx
    jae .set
    xchg ax, cx
.set:
    mov [ffp_tleft], cx
    mov [ffp_tdue0], cx
    ret

; =============================================================================
; ffp_rules - krules(S, keys), AND THE STEP'S END: ffp_step comes here by a jump
; and this returns for it, the keys kept for the next step ([ffs_lastkeys]).
;   ffp_rules   after a held ball's step (it may have been let go in it)
;   .play       after a loose ball's step that left it loose: the state is not
;               looked at
;   .held       ...that took it (the drain, the drive, the bus): no play clock
;   .last       no rules at all (the game over)
; THE USUAL STEP FALLS STRAIGHT THROUGH (FLIPPER-SPEC 118.5): each clock is a
; word in a register and a jump not taken, the keys are read once, and Turbo's
; heat - the dear table's own - is the first thing asked after the two counts.
; =============================================================================
ffp_rules:
    cmp word [ffs_state], FFST_PLAY ; the play clocks run only while a ball is
    jne .held                   ; loose
.play:
..@ffp_t_ball1:
    dec word [ffp_tleft]        ; (the play clocks are owed: below)
    jz .due
.held:
    mov ax, [ffs_tilt_m]
    or ax, ax
    jnz .tilt
.h1:
    mov al, [ffs_keys]          ; AL = the keys, to the step's end
    test al, FFI_PLUNGE
    jnz .space
.h2:
    mov bx, [ffs_nev]
    or bx, bx
    jnz .ev
.last1:
    mov [ffs_lastkeys], al
..@ffp_t_step1:
    ret
.tilt:
    dec ax
    mov [ffs_tilt_m], ax
    jmp short .h1
.ev:                            ; BX = the events, x 2. A flipper's strike alone
    cmp bx, 2                   ; has no line in ffk_rt: nothing is read, nothing
    jne .evs                    ; is scored
    cmp byte [ffs_ev + 1], FFEV_FLIP
    je .last1
.evs:
    jmp .events
.due:                           ; A CLOCK HAS SOMETHING TO DO ON THIS STEP: paid, it is
    call ffk_pay                ; a program's time up, or the bar full (its last step
    cmp word [ffs_mode_t], 0    ; cold is ffk_pay's own)
    jne .d1
    xor ax, ax                  ; a program's time is up
    xchg ax, [ffs_mode]
    or ax, ax
    jz .d1
    mov cl, al
    FP_EMIT FFEV_PROGEND, al
    cmp cl, FFKP_BOOTED
    jne .run
    xor ax, ax                  ; the counts start over, the cards are kept
    mov [ffs_progs], ax
    inc ax
    mov [ffs_next_mode], ax
    jmp short .d1
.run:
    dec cl                      ; run to its end: only then does it count
    mov ax, 1
    shl ax, cl
    or [ffs_progs], ax
.d1:
    cmp word [ffs_turbo], 0
    je .d2
    mov ax, [ffq + FFQ_HEAT_MAX]
    cmp [ffs_heat], ax
    jb .d2
    mov [ffs_heat], ax          ; Turbo trips
    mov word [ffs_hot], 1
    FFK_EMIT FFEV_HOT
    call ffk_turbo_off
.d2:
    call ffk_arm
    jmp .held
.space:                         ; (AL is kept to .h2)
    test byte [ffs_lastkeys], FFI_PLUNGE
    jnz .h2
    cmp word [ffs_cards + 2 * FFKD_TURBO], 0
    je .h2
    cmp word [ffs_tilted], 0
    jne .h2
    mov cx, [ffs_state]
    cmp cl, FFST_PLAY
    je .sp1
    cmp cl, FFST_BUS
    jne .h2
.sp1:
    cmp word [ffs_turbo], 0
    je .sp2
    call ffk_pay                ; (the heat's steps so far were Turbo's)
    call ffk_turbo_off
    jmp short .events           ; (an event of its own: the list is read)
.sp2:
    cmp word [ffs_hot], 0
    jne .h2
    call ffk_pay
    mov word [ffs_turbo], 1
    mov word [ffq + FFQ_STEPS], FFK_TURBO ; (five steps for four, from the next image)
    FFK_EMIT FFEV_TURBOON
.events:
    ; --- the step's events, and those they raise --------------------------------
    call ffk_pay                ; (they read the clocks, and may set them)
    xor ax, ax
    mov [ffp_add], ax
    mov [ffp_add + 2], ax
    mov [ffk_touch], al
    cmp word [ffs_mode], FFKP_SAVER ; (a program that ends on this step still
    jne .sv                     ; pays for it)
    inc ax
.sv:
    mov [ffk_saver], al
    mov al, 1
    cmp word [ffs_mode], FFKP_BOOTED
    jne .ml
    mov al, 10
.ml:
    cmp word [ffs_turbo], 0
    je .ml1
    shl al, 1
.ml1:
    mov [ffk_mul], ax
    xor di, di                  ; DI = the event, 2 i
.e:
    mov ax, [ffs_ev + di]       ; AH = its code, AL = its argument
    inc di
    inc di
    mov bl, ah                  ; its lines: a byte a code (ffk_ri) says which of
    sub bl, FFEV_BUMPER         ; the eighteen (ffk_rj). The codes past SLIDE have
    cmp bl, FFEV_SLIDE - FFEV_BUMPER ; none
    ja .end
    xor bh, bh
    mov bl, [ffk_ri + bx]
    jmp [ffk_rj + bx]
.addt:
    call ffk_add
.touch:
    mov byte [ffk_touch], 1
.end:
    cmp word [ffk_touch], 0101h ; (a touch, in SCREEN SAVER: the two bytes)
    jne .next
    FFK_ADD 1500
    mov byte [ffk_touch], 0
.next:
    cmp di, [ffs_nev]
    jb .e
    ; --- the points --------------------------------------------------------------
    cmp word [ffs_tilted], 0
    jne .r
    mov ax, [ffp_add]
    or ax, [ffp_add + 2]
    jz .r
    mov ax, [ffp_add + 2]       ; n = add x mul
    mul word [ffk_mul]
    mov cx, ax
    mov ax, [ffp_add]
    mul word [ffk_mul]
    add dx, cx
    cmp word [ffs_hot], 0       ; OVERHEATED: a quarter, until the bar is empty
    je .whole
    shr dx, 1
    rcr ax, 1
    shr dx, 1
    rcr ax, 1
.whole:
    call ffk_score
.r:
    call ffk_arm                ; (a program begun, Turbo in or out, a card bought)
.last:                          ; the step's end, from anywhere
    mov al, [ffs_keys]
    jmp .last1

; --- the events: AL = the argument, DI kept -------------------------------------------
.chip:
    mov ax, 500
    cmp word [ffs_mode], FFKP_MEMTEST
    jne .ch1
    mov ax, 2000
.ch1:
    FFK_ADD ax
    mov byte [ffk_touch], 1
    inc word [ffs_found]
    cmp word [ffs_tilted], 0
    jne .cht
    inc word [ffs_kb]
    mov ax, [ffs_chipn]         ; eight of them: 0 again
    inc ax
    and al, 7
    mov [ffs_chipn], ax
    jnz .ch2
    mov word [ffs_dlit], 1
    FFK_EMIT FFEV_BANK
    mov ax, 1
    call ffk_earn
.ch2:
    cmp word [ffp_sb1], 0       ; (no chip stands)
    jne .end1
    cmp word [ffs_drop_t], 0
    jne .end1
    FFK_ADD 64000
    mov ax, [ffq + FFQ_DROP_RESET]
    mov [ffs_drop_t], ax
    inc word [ffs_fulls]
    cmp word [ffs_fulls], 1
    jne .ch3
    mov word [ffs_xlit], 1
.ch3:
    mov ax, [ffq + FFQ_HOLD_MEMFULL]
    mov dx, FFKC_MEMFULL
    call ffp_freeze
    FFK_EMIT FFEV_MEMFULL
.end1:
    jmp .end
.cht:                           ; in a tilt it earns nothing; but the last to stand, and
    mov ax, [ffp_sb1]           ; the bank fills again: no other chip is left to ask it
    or ax, [ffs_drop_t]
    jnz .ch4
    mov ax, [ffq + FFQ_DROP_RESET]
    mov [ffs_drop_t], ax
.ch4:
    jmp .next
.sling:
    mov ax, 10
    jmp short .at
.panel:                         ; the inherited stand-up: which one is told
    or al, al                   ; apart here
    jz .shut
    FFK_ADD 50
    FFK_EMIT FFEV_FAN
    jmp .touch
.shut:
    FFK_EMIT FFEV_DRIVESHUT
.cap:
    mov ax, 100
.at:
    jmp .addt
.slot:
    cmp word [ffs_tilted], 0
    je .sl0
    jmp .next
.sl0:
    mov cl, al
    and cl, 7
    mov ch, al
    shr ch, 1
    shr ch, 1
    shr ch, 1
    push cx
    push word [ffs_cards + 2 * FFKD_VIDEO]
    call ffk_fit
    FFK_ADD ax
    pop ax
    pop cx
    cmp ax, [ffs_cards + 2 * FFKD_VIDEO]
    je .sl2
    mov ax, [ffq + FFQ_HOLD_VIDEO]
    or ch, ch
    jz .sl1
    mov [ffs_bus_lock], ax      ; it is on its way up: the bus keeps it for the
    jmp short .sl2              ; clip
.sl1:
    mov dx, FFKC_VIDEO
    call ffp_freeze
.sl2:
    cmp word [ffs_mode], FFKP_RECALC
    jne .end1
    mov ax, 1
    shl ax, cl
    or ax, [ffs_recalc]
    mov [ffs_recalc], ax
    xor bx, bx                  ; how many different slots
    mov cx, 5
.bits:
    shr ax, 1
    adc bx, 0
    loop .bits
    cmp bx, 3
    jne .end1
    mov word [ffs_recalc], 0
    FFK_ADD 30000
    FFK_EMIT FFEV_RECALC
    jmp .end
.onbus:
    or al, al
    jz .end2
    FFK_ADD 1000
.end2:
    jmp .end
.offbus:
    xor ax, ax                  ; the ball's own save runs from its first drop
    xchg ax, [ffs_fresh]
    or ax, ax
    jz .end2
    xor ax, ax
    cmp [ffs_saved], ax
    jne .ob
    mov ax, [ffq + FFQ_SAVE_T]
.ob:
    mov [ffs_save_t], ax
    jmp .end
.pc:
    xor ah, ah
    mov bx, ax
    shl bx, 1
    add bx, ffk_pcpts
    cmp word [ffs_mode], FFKP_BENCHMARK
    jne .pc1
    add bx, 10
.pc1:
    xchg ax, dx
    FFK_ADD [bx]
    xchg ax, dx
    cmp ax, [ffs_pc_best]
    jle .pc2
    mov [ffs_pc_best], ax
.pc2:
    cmp al, 2
    jb .end2
    cmp word [ffs_tilted], 0
    jne .end2
    push ax
    cmp al, 4
    mov ax, 1
    jne .pc3
    inc ax
.pc3:
    call ffk_earn
    pop ax
    cmp al, 4
    jne .end2
    FFK_EMIT FFEV_HALT
    cmp word [ffs_xlit], 0
    je .pc4
    mov word [ffs_xlit], 0
    inc word [ffs_extra]
    FFK_EMIT FFEV_EXTRA
.pc4:
    cmp word [ffs_state], FFST_PLAY
    jne .end2
    mov ax, [ffq + FFQ_HOLD_HALT]
    mov dx, FFKC_HALT
    call ffp_freeze
    jmp .end
.speaker:
    mov ax, 300
    cmp word [ffs_cards + 2 * FFKD_SOUND], 2
    jb .spk1
    mov ax, 600
    je .spk1
    mov ax, 900
.spk1:
    jmp .addt
.disk:
    mov ax, 3000
    cmp word [ffs_cards + 2 * FFKD_DISK], 2
    jb .dk1
    mov ax, 6000
.dk1:
    FFK_ADD ax
    mov ax, 1
    call ffk_earn
    cmp word [ffs_mode], 0
    jne .end3
    cmp word [ffs_dlit], 0
    jne .dk2
    cmp word [ffs_cards + 2 * FFKD_DISK], 3
    jne .end3
.dk2:
    mov word [ffs_dlit], 0
    mov ax, [ffs_next_mode]
    cmp word [ffs_progs], 31
    jne .dk3
    cmp word [ffs_cards + 2 * FFKD_VIDEO], 3
    jne .dk3
    mov ax, [ffq + FFQ_HOLD_BOOT]
    mov [ffs_timer], ax
    mov word [ffs_clip], FFKC_BOOT
    mov ax, FFKP_BOOTED
.dk3:
    call ffk_program
.end3:
    jmp .end
.bug:
    mov byte [ffk_touch], 1
    mov ax, 2500
    xor dx, dx
    cmp word [ffs_mode], FFKP_DEBUG
    jne .bg1
    inc word [ffs_debug_n]      ; 10,000, then 2,000 more each time
    mov ax, 2000
    mul word [ffs_debug_n]
    add ax, 8000
    adc dx, 0
.bg1:
    add [ffp_add], ax
    adc [ffp_add + 2], dx
    inc word [ffs_bugn]
    mov ax, [ffs_bugn]
    cmp ax, [ffq + FFQ_BUG_PART]
    jl .bg2
    cmp word [ffs_tilted], 0
    jne .bg2
    mov word [ffs_bugn], 0
    mov ax, 1
    call ffk_earn
.bg2:
    cmp word [ffs_kickback], 0
    jne .end3
    mov word [ffs_kickback], 1
    FFK_EMIT FFEV_SWITCHLIT
    jmp .end
.lane:
    mov ax, 100
    jmp short .ae
.outlane:
    mov ax, 500
.ae:
    call ffk_add
    jmp .end
.nudge:
    mov ax, [ffs_tilt_m]
    add ax, [ffq + FFQ_TILT_ADD]
    mov [ffs_tilt_m], ax
    cmp ax, [ffq + FFQ_TILT_MAX]
    jle .nd1
    cmp word [ffs_tilted], 0
    jne .end3
    mov word [ffs_tilted], 1
    cmp word [ffs_turbo], 0
    je .nd0
    call ffk_turbo_off
.nd0:
    FFK_EMIT FFEV_TILT
    jmp .end
.nd1:
    cmp ax, [ffq + FFQ_TILT_ADD]
    jle .end3
    FFK_EMIT FFEV_TILTWARN
    jmp .end
.drain:
    cmp word [ffs_turbo], 0
    je .dr0
    call ffk_turbo_off
.dr0:
    cmp word [ffs_tilted], 0
    jne .lost
    cmp word [ffs_mode], FFKP_BOOTED
    je .dr1                     ; (while os8088 runs a lost ball is served again)
    cmp word [ffs_save_t], 0
    je .lost
    mov word [ffs_save_t], 0
    mov word [ffs_saved], 1
.dr1:
    FFK_EMIT FFEV_SAVED
    jmp .end
.lost:
    xor ax, ax                  ; the bonus: 100 a K found, times the MEMORY card
    xor dx, dx
    cmp word [ffs_tilted], 0
    jne .bn
    mov ax, 1600
    mul word [ffs_kb]
.bn:
    mov cx, [ffs_cards + 2 * FFKD_MEMORY]
    mov si, ax
    mov bx, dx
    jcxz .bn2
.bn1:
    add ax, si
    adc dx, bx
    loop .bn1
.bn2:
    mov [ffs_last_bonus], ax
    mov [ffs_last_bonus + 2], dx
    call ffk_score
    mov ax, [ffq + FFQ_BONUS_T]
    mov [ffs_timer], ax
    mov dx, ax
    sub ax, [ffq + FFQ_BONUS_MIN]
    cmp word [ffs_tilted], 0
    je .bh
    mov word [ffs_clip], FFKC_PARITY
    mov ax, dx
    sub ax, [ffq + FFQ_HOLD_PARITY]
.bh:
    mov [ffs_bonus_hold], ax
    xor ax, ax
    mov [ffs_kb], ax
    mov [ffs_saved], ax
    mov [ffs_tilted], ax
    mov [ffs_tilt_m], ax
    mov [ffs_mode], ax
    mov [ffs_mode_t], ax
    mov [ffs_heat], ax
    mov [ffs_hot], ax
    inc ax
    mov [ffs_fresh], ax
    mov [ffs_kickback], ax
    mov al, [ffs_ball]
    FP_EMIT FFEV_BALL_END, al
    cmp word [ffs_extra], 0
    je .bx
    dec word [ffs_extra]
    jmp short .bz
.bx:
    mov ax, [ffe_balls]
    cmp [ffs_ball], ax
    je .over
    inc word [ffs_ball]
    jmp short .bz
.over:
    mov word [ffs_state], FFST_OVER
    mov word [ffs_clip], FFKC_GAMEOVER
    FFK_EMIT FFEV_OVER
.bz:
    xor ax, ax
    mov [ffp_add], ax
    mov [ffp_add + 2], ax
    mov [ffk_touch], al
    jmp .end

ffk_pcpts:  dw 100, 500, 2000, 8000, 20000      ; PC_PTS
            dw 1000, 2000, 5000, 10000, 25000   ; PC_BENCH
; what an event's code does. ffk_rj: the lines there are; ffk_ri: which of them a
; code has, BUMPER to SLIDE (0: none, the event's end)
%assign ffk_rj_ 0
%macro FFK_RJ 2
RJ_%1 equ ffk_rj_
    dw ffp_rules.%2
 %assign ffk_rj_ ffk_rj_ + 2
%endmacro
ffk_rj:
    FFK_RJ END, end
    FFK_RJ NEXT, next
    FFK_RJ CAP, cap
    FFK_RJ SLING, sling
    FFK_RJ PANEL, panel
    FFK_RJ CHIP, chip
    FFK_RJ LANE, lane
    FFK_RJ OUTLANE, outlane
    FFK_RJ DRAIN, drain
    FFK_RJ NUDGE, nudge
    FFK_RJ ONBUS, onbus
    FFK_RJ OFFBUS, offbus
    FFK_RJ SLOT, slot
    FFK_RJ TOUCH, touch
    FFK_RJ PC, pc
    FFK_RJ SPEAKER, speaker
    FFK_RJ DISK, disk
    FFK_RJ BUG, bug
ffk_ri:
    db RJ_CAP, RJ_SLING, RJ_PANEL, RJ_CHIP              ; 2-5: BUMPER, SLING, STANDUP, DROP
    times FFEV_INLANE - 6 db 0
    db RJ_LANE, RJ_OUTLANE, 0, RJ_DRAIN                 ; 15-18
    db 0, 0, RJ_NEXT, 0, RJ_NUDGE                       ; 19-23: FLIP has none, nor an end
    times FFEV_ONBUS - 24 db 0
    db RJ_ONBUS, RJ_OFFBUS, RJ_SLOT                     ; 40-42
    times FFEV_PCHIT - 43 db 0
    db RJ_TOUCH, RJ_PC, 0, RJ_SPEAKER, RJ_DISK          ; 47-51
    db 0, 0, 0, RJ_BUG, 0, RJ_LANE                      ; 52-57: BUG, SLIDE
%if ($ - ffk_ri) != FFEV_SLIDE - FFEV_BUMPER + 1 || FFEV_BUMPER != 2 || FFEV_DROP != 5 || FFEV_INLANE != 15
 %error "ffk_ri is by the events' codes"
%endif
%if FFEV_FLIP != 21 || FFEV_NUDGE != 23 || FFEV_DRAIN != 18 || FFEV_PCHIT != 47 || FFEV_BUG != 55 || FFEV_SLIDE != 57
 %error "ffk_ri is by the events' codes"
%endif
%if FFEV_ONBUS != 40 || FFEV_SPEAKER != 50 || FFEV_DISK != 51 || FFEV_PC != 48 || FFEV_SLOT != 42 || FFEV_OUTLANE != 16
 %error "ffk_ri is by the events' codes"
%endif
