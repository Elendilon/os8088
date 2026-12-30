; =============================================================================
; os8088 - apps/flipper/ffoc.inc - EIGHT WAYS' OWN PHYSICS: a line-for-line port of
; docs/plans/floppy-flipper/surf/model/osim.py (FLIPPER-SPEC 120). Part of the table's
; own code (ffoc.asm): its step, the sea, what holds and carries a ball, its reset. What
; goes about by itself is ffocm.inc, the rules ffocr.inc, the flippers fffin.inc.
;
; osim.py is the SPECIFICATION and this file is held to its NUMBERS by
; tests/flipper/ffo2.py: every value of the model's snapshot and its events, after every
; step, no tolerance. One routine a method of OSim and one variable a field, ffp_ and
; ffs_ in front; what has no method of its own is ffo_. Shared, and in ffphys.inc: move,
; clamp, region, dir64.
;
; WHAT IS SKIPPED, and why the answer is the model's all the same (FLIPPER-SPEC 12.5):
;   the pinch      a ball where the move found a free cell, not moved since
;   the region     not looked up again in the cell it was looked up in
;   the clamp      not made again when nothing touched the velocity
;   the place the move left, which only a pinched ball goes back to, is kept when
;                  something is about to be asked that may move it
; =============================================================================
%define FS_SOFT ffo_hitq
%define FS_R ffo_r
%include "ffstep.inc"           ; (FS_GO, FS_CELLS, FS_OFF)

; FO_64 a place's dword -> AX = it in 64ths. Clobbers DX
%macro FO_64 1
    mov ax, [%1]
    mov dx, [%1 + 2]
    shr dx, 1
    rcr ax, 1
    shr dx, 1
    rcr ax, 1
%endmacro
; FO_ADD8 a dword += AX, a signed word. Clobbers DX
%macro FO_ADD8 1
    cwd
    add [%1], ax
    adc [%1 + 2], dx
%endmacro
; FO_R16 AX = (DX:AX + 32,768) >> 16. Clobbers DX
%macro FO_R16 0
    add ax, 8000h
    adc dx, 0
    mov ax, dx
%endmacro
; FO_AT SI = a place behind what the engine copies (FFL_PROPS)
%macro FO_AT 1
    mov si, [ffe_l + FFL_PROPS]
    add si, %1
%endmacro
; FO_K BX = the constants behind what the engine copies: [bx + FFQ_*]
%macro FO_K 0
    mov bx, [ffe_l + FFL_KONST]
%endmacro

; -----------------------------------------------------------------------------
; ffo_setup - FFTH_SETUP: THE SEA'S DRAGS, a sum of shifts of the speed each and other
; shifts at each rate, written as code: AX = a speed -> DX = its share. Clobbers AX. The
; model's part(), whose shifts are arithmetic: one after another is the same as each by
; itself. (A write to code goes through DS, long before it runs: FLIPPER-SPEC 110.1.)
; -----------------------------------------------------------------------------
FFOC_DRAGSZ equ 24              ; ([-3, 0, 2] is 8 shifts, 3 sums and the ret: 23)
ffo_setup:
    push ds
    pop es
    mov si, [ffe_l + FFL_KONST]
    add si, FFQ_D_AIR
    mov di, ffo_dair
.d:
    push di
    xor bp, bp                  ; BP = how far AX is shifted, DX = the terms so far
    xor dx, dx
    mov cx, 3
.t:
    lodsw
    cmp ax, FFOC_NOSH
    je .n
    mov bx, ax
    sub ax, bp
    mov bp, bx
    mov bx, 0F8D1h              ; sar ax, 1
    jns .s
    neg ax
    mov bx, 0E0D1h              ; shl ax, 1
.s:
    push cx
    mov cx, ax
    mov ax, bx
    rep stosw
    pop cx
    mov ax, 0C289h              ; mov dx, ax
    or dx, dx
    jz .f
    mov ax, 0C201h              ; add dx, ax
.f:
    stosw
    inc dx
.n:
    loop .t
    mov al, 0C3h                ; ret
    stosb
    pop di
    add di, FFOC_DRAGSZ
    cmp di, ffo_dair + 4 * FFOC_DRAGSZ
    jb .d
    mov ax, [ffq + FFQ_VMAX]
    cmp ax, [ffq + FFQ_SUB_V]
    jb .v
    mov ax, [ffq + FFQ_SUB_V]
.v:
    sub ax, FFOC_EASYV
    mov [ffo_slow], ax
    ret
%if FFQ_D_TOP - FFQ_D_AIR != 6 || FFQ_D_SEA - FFQ_D_TOP != 6 || FFQ_BOB - FFQ_D_SEA != 6
 %error "ffo_setup reads the four drags in a row"
%endif
ffo_dair:   times FFOC_DRAGSZ db 0C3h
ffo_dtop:   times FFOC_DRAGSZ db 0C3h
ffo_dsea:   times FFOC_DRAGSZ db 0C3h
ffo_dbob:   times FFOC_DRAGSZ db 0C3h
    align 2, db 0

; ffp_rnd - OSim.rnd(n): AX = n (to 256) -> AX = 0 to n - 1. Clobbers CX, DX
ffp_rnd:
    mov cx, ax
    mov ax, 25173
    mul word [ffs_seed]
    add ax, 13849
    mov [ffs_seed], ax
    mov al, ah
    xor ah, ah
    mul cx
    mov al, ah
    mov ah, dl
    ret

; ffo_put - the ball at the pair of dwords at SI. Clobbers CX, SI, DI, ES
ffo_put:
    push ds
    pop es
    mov di, ffs_x
    mov cx, 4
    rep movsw
    ret

; ffp_depth - OSim.depth(y), of the ball's line -> AX = 0 over the sea, 1 at the surface, 2
; under. Clobbers DX
ffp_depth:
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, [ffo + FFO_WET0]
    sbb dx, [ffo + FFO_WET0 + 2]
    js .over
    or dx, dx
    jnz .under
    or ax, ax
    jz .r
    cmp ax, [ffo + FFO_WETH]
    jae .under
    mov ax, 1
.r:
    ret
.over:
    xor ax, ax
    ret
.under:
    mov ax, 2
    ret

; ffo_nofins - no band, and no side of any flipper known. Clobbers AX, CX, DI, ES
ffo_nofins:
    xor ax, ax
    mov [fin_pr], ax
    mov [fin_band], al
    dec ax
    mov [fin_lo], ax            ; (its next step looks: fin_ball)
    jmp fin_forget

; -----------------------------------------------------------------------------
; ffp_loose - OSim.loose(at, vx, vy): SI = the place, AX = vx, DX = vy. ffo_loose: the ball
; where it is. Clobbers all but DS
; -----------------------------------------------------------------------------
ffp_loose:
    call ffo_put                ; (keeps AX, DX)
ffo_loose:
    mov [ffs_vx], ax
    mov [ffs_vy], dx
    xor ax, ax
    mov [ffo_easy], ax          ; (and [ffo_calm])
    mov [ffs_state], ax
%if FFST_PLAY != 0 || FFOH_NONE != 0
 %error "ffo_loose stores one 0"
%endif
    mov [ffs_clip], ax
    mov [ffs_hold], ax
    mov [ffs_reg], ax
    mov word [ffp_rkey], 0FFFEh
    call ffo_nofins
    call ffp_depth
    mov [ffs_wet], ax
    ret

; ffp_hold_for - OSim.hold_for(why, on): AX = why, CX = the display. Clobbers AX, BX
ffp_hold_for:
    mov word [ffs_state], FFST_HOLD
    mov [ffs_hold], ax
    mov [ffs_clipon], cx
    FO_K
    push si
    mov si, ax
    shl si, 1
    mov cx, [bx + si + FFQ_HOLD]
    pop si
    mov [ffs_timer], cx
    cmp al, FFOH_SHUT
    jne .c
    xor ax, ax
.c:
    mov [ffs_clip], ax
    ret

; ffp_pause - OSim.pause(why): AX = why; the nearer display. Clobbers AX, BX, CX
FFOC_HALF   equ 92160           ; line 300
ffp_pause:
    call ffo_nearer
    jmp ffp_hold_for
; ffo_nearer - CX = 0, the ball is over line 300; 1
ffo_nearer:
    xor cx, cx
    cmp word [ffs_y + 2], FFOC_HALF >> 16
    jb .r
    ja .low
    cmp word [ffs_y], FFOC_HALF & 0FFFFh
    jb .r
.low:
    inc cx
.r:
    ret

; ffp_carry - OSim.carry(path): AX = the path. Clobbers all but DS
ffp_carry:
    mov [ffs_path], ax
    xor ax, ax
    mov [ffs_leg], ax
    mov [ffs_clip], ax
    mov [ffs_hold], ax
    mov word [ffs_state], FFST_CARRY
; ffp_aim - OSim.aim(): the next leg, from where the ball is
ffp_aim:
    call ffo_legat              ; BX = the leg's words
    mov ax, [bx]
    mov [ffs_legn], ax
    mov cx, [bx + 2]
    mov di, [bx + 4]            ; CX, DI = where it ends
    mov bp, [bx + 6]            ; BP = 65,536 / its steps
    FO_64 ffs_x
    mov si, ax                  ; SI = the ball's x, 64ths
    FO_64 ffs_y
    mov bx, ax                  ; BX = its y
    cmp word [ffs_path], FFOP_FLAT
    jne .go
    cmp word [ffs_leg], 0       ; half way to the middle, and never up
    jne .go
    mov cx, si
    add cx, 160 * 64
    shr cx, 1
    cmp bx, di
    jbe .go
    mov di, bx
.go:
    mov [ffs_tx], cx
    mov [ffs_ty], di
    mov ax, cx
    sub ax, si
    imul bp
    FP_R14D
    mov [ffs_dx], dx
    mov ax, di
    sub ax, bx
    imul bp
    FP_R14D
    mov [ffs_dy], dx
    ret

; ffo_legat - the path's leg: BX = its four words; CF = 1: there is none. Clobbers AX, SI
ffo_legat:
    FO_K
    mov si, [ffs_path]
    shl si, 1
    mov ax, [bx + si + FFQ_WAYAT]
    add ax, [ffs_leg]
    cmp ax, [bx + si + FFQ_WAYAT + 2]
    cmc                         ; (CF = 1: at the next one's first, or past it)
    pushf
    shl ax, 1
    shl ax, 1
    shl ax, 1
%if FFOC_LEGSZ != 8
 %error "ffo_legat steps the legs by shifts"
%endif
    add bx, ax
    add bx, FFQ_WAYS
    popf
    ret

; -----------------------------------------------------------------------------
; ffp_carried - OSim.carried(): a step of a ball on a path. Clobbers all but DS
; -----------------------------------------------------------------------------
ffp_carried:
    dec word [ffs_legn]
    cmp word [ffs_path], FFOP_RIDE
    je .ride
    cmp word [ffs_legn], 0
    je .end
    mov ax, [ffs_dx]
    FO_ADD8 ffs_x
    mov ax, [ffs_dy]
    FO_ADD8 ffs_y
    ret
.ride:                          ; along, and up its shoulder; then off the top of it
    cmp word [ffs_legn], 0
    je .off
    mov ax, [ffs_dx]
    cwd
    add ax, [ffs_x]
    adc dx, [ffs_x + 2]
    mov bl, ah                  ; BX = the place's whole units: over 24.0 and under 296.0
    mov bh, dl
    cmp bx, 24
    jb .y
    ja .x1
    or al, al
    jz .y
.x1:
    cmp bx, 296
    jae .y
    mov [ffs_x], ax
    mov [ffs_x + 2], dx
.y:
    mov ax, [ffq + FFQ_RIDE_Y]  ; a sixteenth of the way to RIDE_Y (which is under a
    shl ax, 1                   ; word's worth of 8.8 from the surface: the low words'
    shl ax, 1                   ; difference is the difference)
    sub ax, [ffs_y]
    sar ax, 1
    sar ax, 1
    sar ax, 1
    sar ax, 1
    FO_ADD8 ffs_y
    ret
.off:
    FO_AT FFO_RIDES
    mov ax, [ffq + FFQ_RIDE_VX]
    mov dx, [ffq + FFQ_RIDE_VY]
    neg dx
    cmp word [ffs_dx], 0
    jle .l
    add si, 8
    neg ax
.l:
    jmp ffp_loose
.end:                           ; the leg's end is where it said
    mov bx, ffs_x
    mov ax, [ffs_tx]
    call .set
    mov bx, ffs_y
    mov ax, [ffs_ty]
    call .set
    inc word [ffs_leg]
    call ffo_legat
    jc .last
    jmp ffp_aim
.last:
    mov bx, [ffs_path]
    cmp bl, FFOP_CRAB
    jbe .saved
    cmp bl, FFOP_HOLE
    je .hole
    cmp bl, FFOP_FLAT
    je .sunk
    FO_K                        ; to a top fin, just off it, and rolling in: TOSSL,
    mov ax, [bx + FFQ_ROLL_V]   ; SPOUTL to the right
    test byte [ffs_path], 1
    jz .roll
    neg ax
.roll:
    xor dx, dx
    jmp ffo_loose
.saved:
    mov ax, FFOH_SCOOP
    add ax, bx
    xor cx, cx
    jmp ffp_hold_for
.hole:
    mov ax, FFOH_GOLD
    mov cx, 1
    jmp ffp_hold_for
.sunk:
    mov word [ffs_clip], 0
    mov ax, FFOL_FLAT
    jmp ffp_lose
.set:                           ; [bx] = AX << 2, unsigned
    xor dx, dx
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    rcl dx, 1
    mov [bx], ax
    mov [bx + 2], dx
    ret
%if FFOP_URCHIN != 0 || FFOP_CRAB != 1 || FFOH_HOOK != FFOH_SCOOP + 1 || FFOP_TOSSL & 1 || FFOP_SPOUTL & 1
 %error "ffp_carried: the paths' and the holds' numbers"
%endif

; -----------------------------------------------------------------------------
; ffp_held - OSim.held(): a step of a ball in somebody's keeping. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_PITX   equ 161 * 256       ; where the whale has it as it blows (osim.py's PIT)
FFOC_PITY   equ 618 * 307
; ffo_suck - the place at BX, 256ths, a 32nd of the way nearer to DX:AX. Clobbers AX, CX, DX
ffo_suck:
    sub ax, [bx]
    sbb dx, [bx + 2]
    mov cx, 5
.s:
    sar dx, 1
    rcr ax, 1
    loop .s
    add [bx], ax
    adc [bx + 2], dx
    ret
ffp_held:
    cmp word [ffs_hold], FFOH_SPOUT ; IT DRAWS ITS BREATH, and the ball to the middle of the pit
    jne .t
    mov bx, ffs_x
    mov ax, FFOC_PITX
    xor dx, dx
    call ffo_suck
    mov bx, ffs_y
    mov ax, FFOC_PITY & 0FFFFh
    mov dx, FFOC_PITY >> 16
    call ffo_suck
.t:
    dec word [ffs_timer]
    jle .go
    ret
.go:
    mov bx, [ffs_hold]
    shl bx, 1
    jmp [ffo_heldt - 2 + bx]
ffo_heldt:  dw .gondola, .on, .on, .spout, .gold, .clam, .scoop, .hook, .hook, .hook, .clam
.gondola:
    mov ax, 10000
    mul word [ffs_pot]
    call ffo_pts2
    cmp word [ffs_hang_t], 1    ; (again in the same HANG EIGHT: half. AX = 1 then, else 2)
    mov ax, 1
    adc al, 0
    xchg ax, [ffs_pot]
    mov [ffo_paid], ax          ; (for the displays)
    FP_EMIT FFEV_JACKPOT_
    mov ax, 2
    call ffp_rnd
    FO_K
    mov dx, [bx + FFQ_JACK_Y]
    or ax, ax
    mov ax, [bx + FFQ_JACK_X]
    jnz .g1
    neg ax
.g1:
    FO_AT FFO_GONDOLA_OUT
    jmp ffp_loose
.on:                            ; it goes on as it was going
    push word [ffs_wet]
    mov ax, [ffs_vx]
    mov dx, [ffs_vy]
    call ffo_loose
    pop word [ffs_wet]
    ret
.spout:
    mov word [ffs_x], FFOC_PITX
    mov word [ffs_x + 2], 0
    mov word [ffs_y], FFOC_PITY & 0FFFFh
    mov word [ffs_y + 2], FFOC_PITY >> 16
    mov al, [ffs_got]           ; up to a top fin that is won, if one is; both, by turns
    mov bx, FFOP_SPOUTR
    test al, 1 << 2
    jz .sp
    test al, 1 << 3
    jz .sl
    push bx                     ; (of both, either)
    mov ax, 2
    call ffp_rnd
    pop bx
    or ax, ax
    jz .sp
.sl:
    dec bx
.sp:
    mov ax, bx
    jmp ffp_carry
.gold:
    mov bx, ffs_golds
    call ffo_more
    mov ax, 3000
    mul word [ffs_golds]
    call ffo_pts2
    FP_EMIT FFEV_GOLD
    FO_AT FFO_GOLD_OUT
    FO_K
    mov ax, [bx + FFQ_GOLD_X]
    mov dx, [bx + FFQ_GOLD_Y]
    neg ax
    jmp short .up
.clam:                          ; with her fin, the first time, else with a pearl
    mov ax, 256
    call ffp_rnd
    FO_K
    mul word [bx + FFQ_CLAM_R]
    mov al, ah
    mov ah, dl
    add ax, [bx + FFQ_CLAM_X]
    mov dx, [bx + FFQ_CLAM_Y]
    neg dx
    FO_AT FFO_CLAM_OUT
    call ffp_loose
    mov ax, [ffq + FFQ_AIR]
    mov [ffs_air], ax
    mov ax, FFOF_CLAM
    call ffp_won
    jc .r
    mov bx, ffs_pearls
    call ffo_more
    mov ax, 3000
    mul word [ffs_pearls]
    call ffo_pts2
    FP_EMIT FFEV_PEARL
.r:
    ret
.scoop:
    FO_AT FFO_PELICAN_OUT
    FO_K
    mov ax, [bx + FFQ_SCOOP_X]
    mov dx, [bx + FFQ_SCOOP_Y]
    jmp short .up
.hook:
    FO_AT FFO_BOY_OUT
    FO_K
    mov ax, [bx + FFQ_HOOK_X]
    mov dx, [bx + FFQ_HOOK_Y]
    neg ax
.up:
    neg dx
    jmp ffp_loose

; ffp_serve - OSim.serve(saved): AX. On the pelican, to be thrown. Clobbers all but DS
ffp_serve:
    push ax
    FO_AT FFO_WAIT
    xor ax, ax
    xor dx, dx
    call ffp_loose
    xor ax, ax
    mov [ffs_charge], ax
    mov [ffs_nip], ax
    mov word [ffs_state], FFST_WAIT
    mov ax, [ffq + FFQ_AIR]
    mov [ffs_air], ax
    mov ax, 3
    call ffp_rnd
    mov [ffs_lit], ax
    pop ax
    mov [ffs_saved], ax
    FP_EMIT FFEV_SERVE, al
    ret

; ffp_waiting - OSim.waiting(keys). Clobbers all but DS
ffp_waiting:
    mov ax, [ffs_charge]
    test byte [ffs_keys], FFI_LEFT | FFI_RIGHT | FFI_PLUNGE
    jz .letgo
    cmp ax, [ffq + FFQ_PULL_MAX]
    jae .r
    inc word [ffs_charge]
.r:
    ret
.letgo:
    or ax, ax
    jz .r
    mov cx, ax
    mul word [ffq + FFQ_PULL_KY]
    mov al, ah
    mov ah, dl
    add ax, [ffq + FFQ_LAUNCH_VY]
    neg ax
    push ax
    mov ax, cx
    mul word [ffq + FFQ_PULL_KX]
    mov al, ah
    mov ah, dl
    add ax, [ffq + FFQ_LAUNCH_VX]
    pop dx
    FO_AT FFO_LAUNCH
    call ffp_loose
    xor ax, ax
    mov [ffs_charge], ax
    cmp [ffs_saved], ax
    jne .s
    mov ax, [ffq + FFQ_SAFE_T]
.s:
    cmp ax, [ffs_hang_t]        ; in HANG EIGHT a lost ball comes straight back
    jge .s1
    mov ax, [ffs_hang_t]
.s1:
    mov [ffs_safe_t], ax
    mov word [ffs_first], 1
    FP_EMIT FFEV_LAUNCH
    ret

; =============================================================================
; THE WAVES: two counts of steps since the horizon
; =============================================================================
; ffp_swell - OSim.swell(big): AX = FFOW_BIG or 0. A third takes the older's place.
; Clobbers AX, BX
ffp_swell:
    mov bx, [ffs_wave]
    or bx, bx
    jz .a
    cmp word [ffs_wave + 2], 0
    je .b
    cmp bx, [ffs_wave + 2]
    ja .a
.b:
    mov bx, 2
    jmp short .p
.a:
    xor bx, bx
.p:
    mov word [ffs_wave + bx], 1
    cmp word [ffs_side], 0
    jle .f
    or al, FFOW_RIGHT
.f:
    mov [ffs_wavef + bx], ax
    ret

; ffp_waves_move - OSim.waves_move(). Clobbers AX, BX
ffp_waves_move:
    xor bx, bx
.w:
    mov ax, [ffs_wave + bx]
    or ax, ax
    jz .n
    inc ax
    mov [ffs_wave + bx], ax
    cmp ax, [ffq + FFQ_COME]
    jne .o
    mov al, [ffs_wavef + bx]
    and al, FFOW_BIG
    FP_EMIT FFEV_BREAKS, al
    jmp short .n
.o:
    cmp ax, [ffq + FFQ_OVER]
    jbe .n
    mov word [ffs_wave + bx], 0
.n:
    xor bl, 2
    jnz .w
    ret

; -----------------------------------------------------------------------------
; ffp_wave_meets - OSim.wave_meets(): the ball is at the surface. CF = 1: it is riding.
; Clobbers all but DS
; -----------------------------------------------------------------------------
ffp_wave_meets:
    xor bx, bx
.w:
    mov ax, [ffs_wave + bx]
    sub ax, [ffq + FFQ_COME]
    jbe .n
    cmp ax, [ffq + FFQ_HERE]
    ja .n
    mov cx, [ffs_wavef + bx]
    test cl, FFOW_HIT
    jnz .n
    or byte [ffs_wavef + bx], FFOW_HIT
    mov byte [ffo_easy], 0
    test cl, FFOW_BIG
    jnz .big
    mov ax, [ffq + FFQ_TOSS_V]
    neg ax
    mov [ffs_vy], ax
    mov ax, [ffq + FFQ_TOSS_X]
    mov dl, 1
    test cl, FFOW_RIGHT
    jnz .r1
    neg ax
    dec dx
.r1:
    add [ffs_vx], ax
    push dx
    mov ax, 200
    call ffo_pts
    pop dx
    FP_EMIT FFEV_WAVE, dl
.n:
    xor bl, 2
    jnz .w
    clc
    ret
.big:
    push cx
    mov bx, ffs_rides
    call ffo_more
    mov ax, 5000
    cmp word [ffs_sun_t], 0
    je .p
    mov ax, 10000
.p:
    mul word [ffs_rides]
    call ffo_pts2
    pop cx
    FO_64 ffs_x
    mov bx, ax
    sub ax, 84 * 64             ; (osim.py's own: from here to there it rides)
    mov dl, 0
    test cl, FFOW_RIGHT
    jz .d
    mov ax, 236 * 64
    sub ax, bx
    inc dx
.d:
    push dx
    cmp ax, [ffq + FFQ_RIDE_LEAST]
    jge .d1
    mov ax, [ffq + FFQ_RIDE_LEAST]
.d1:
    mov bx, ax
    mul word [ffq + FFQ_RIDE_K]
    mov ax, [ffq + FFQ_RIDE_V]  ; DX = the steps, AX = the speed
    cmp dx, [ffq + FFQ_RIDE_N]
    jae .d2
    mov ax, bx                  ; a short way: slower, and never under 0.6 s
    imul word [ffq + FFQ_RIDE_R]
    FP_R14D
    mov ax, dx
    mov dx, [ffq + FFQ_RIDE_N]
.d2:
    mov [ffs_legn], dx
    pop dx
    or dl, dl
    jnz .d3
    neg ax
.d3:
    mov [ffs_dx], ax
    FP_EMIT FFEV_RIDE, dl
    xor ax, ax
    mov [ffs_dy], ax
    mov [ffs_tx], ax
    mov [ffs_ty], ax
    mov [ffs_leg], ax
    mov word [ffs_path], FFOP_RIDE
    mov word [ffs_state], FFST_CARRY
    stc
    ret

; =============================================================================
; WHAT IS HIT
; =============================================================================
; ffp_bumped - OSim.bumped(b): AX = its bit -> ZF = 1: it has not been touched for two or
; three tenths of a second. Clobbers DX
ffp_bumped:
    mov dx, [ffs_bump0]
    or dx, [ffs_bump1]
    or dx, [ffs_bump2]
    or [ffs_bump0], ax
    test dx, ax
    ret

; ffo_hitq - a move that touched something: what it hit is a thing? The engine's move says so
; by an event, FFEV_BUMPER or FFEV_STANDUP, its last word: it is taken off the step's list,
; and the thing says its own (OSim.emit). Clobbers all but DS
ffo_hitq:
    mov bx, [ffs_nev]
    or bx, bx
    jz ffp_hit_map.r
    mov ax, [ffs_ev - 2 + bx]
    cmp ah, FFEV_BUMPER
    je .k
    cmp ah, FFEV_STANDUP
    jne ffp_hit_map.r
    add al, FFOR_PELICAN - FFOR_BOAT
.k:
    inc ax                      ; AL = its region
    sub word [ffs_nev], 2
%if FFOR_BOAT != 1
 %error "ffo_hitq: the first thing's region is 1"
%endif
; ffp_hit_map - OSim.hit_map(): AL = the region of the thing
ffp_hit_map:
    cmp al, FFOR_BOY
    ja .eye
    je .boy
    cmp al, FFOR_PELICAN
    je .pel
    cmp al, FFOR_BOAT
    je .boat
    mov cx, [ffq + FFQ_BOOM_V]  ; the loudspeaker: out to the nearer side, and down
    mov bl, 0
    cmp al, FFOR_BOOML
    je .bl
    inc bx
    cmp [ffs_vx], cx
    jge .bd
    jmp short .bv
.bl:
    neg cx
    cmp [ffs_vx], cx
    jle .bd
.bv:
    mov [ffs_vx], cx
.bd:
    mov cx, [ffq + FFQ_BOOM_DN]
    mov [ffs_vy], cx
    mov ax, FFOB_BOOM_
    call ffp_bumped
    jnz .r
    FP_EMIT FFEV_BOOM, bl
.r:
    ret
.pel:
    mov cx, [ffq + FFQ_AWAY_V]
    cmp [ffs_vx], cx
    jge .p1
    mov [ffs_vx], cx
.p1:
    mov ax, FFOB_PELICAN_
    mov cl, FFEV_PELICAN
    jmp short .away
.boy:
    mov cx, [ffq + FFQ_AWAY_V]
    neg cx
    cmp [ffs_vx], cx
    jle .b1
    mov [ffs_vx], cx
.b1:
    mov ax, FFOB_BOY_
    mov cl, FFEV_BOY
.away:                          ; (batted one way and down, never back where it came from)
    mov dx, [ffq + FFQ_AWAY_DN]
    cmp [ffs_vy], dx
    jge .say
    mov [ffs_vy], dx
.say:                           ; AX = its bit, CL = its event
    call ffp_bumped
    jnz .r
    FP_EMIT cl
    ret
.eye:
    mov ax, [ffq + FFQ_K_EYE]
    sub [ffs_vy], ax
    mov ax, FFOB_EYE_
    mov cl, FFEV_EYE
    jmp short .say
.boat:
    mov ax, FFOB_BOAT_
    mov cl, FFEV_BOAT
    jmp short .say

; ffo_keep - where the step's move left the ball, before what may move it is asked.
; Clobbers CX, SI, DI, ES
ffo_keep:
    cmp byte [ffo_kept], 0
    jne .r
    mov byte [ffo_kept], 1
    push ds
    pop es
    mov si, ffs_x
    mov di, ffo_x0
    mov cx, 4
    rep movsw
.r:
    ret

; ffo_puts - ffo_keep for fffin.inc (FIN_PUTS): keeps every register
ffo_puts:
    push cx
    push si
    push di
    call ffo_keep
    pop di
    pop si
    pop cx
    ret

; ffo_off - THE BALL PUT OFF A ROUND THING of radius CX, [ffp_dx], [ffp_dy] from it, along
; [ffp_nx], [ffp_ny]
ffo_off:
    FS_OFF

; -----------------------------------------------------------------------------
; ffp_disc_hit - OSim.disc_hit(x, y, r, E_RUBBER, kick, soft): BX = the place (a pair of
; dwords), CX = the radius, AX = the kick; ffo_soft: any touch is a hit, and the ball is not
; put off it. CF = 1: it was hit. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_soft:
    xor ax, ax
    mov byte [ffo_softq], 1
    jmp short ffp_disc_hit.go
ffp_disc_hit:
    mov byte [ffo_softq], 0
.go:
    mov [ffo_kick], ax
    mov [ffo_rad], cx
    call ffp_near
    jc .on
    ret                         ; (CF = 0)
.on:
    call ffo_keep
    mov ax, [ffp_dx]
    mov dx, [ffp_dy]
    call ffp_dir64
    call ffp_norm
    FP_DOT [ffs_vx], word [ffp_nx], [ffs_vy], word [ffp_ny]
    FP_R14D
    mov [ffo_vn], dx            ; DX = vn, under 0 into it
    or dx, dx
    jge .v
    mov byte [ffp_vdirty], 1
    mov cx, dx                  ; CX = j
    mov ax, dx
    add dx, [ffq + FFQ_REST_V]
    jg .j                       ; (a touch: no bounce)
    mov dx, [ffq + FFQ_E_RUBBER]
    inc dh
    imul dx
    add ax, 80h
    adc dx, 0
    mov cl, ah
    mov ch, dl
.j:
    mov ax, [ffo_vn]
    add ax, [ffq + FFQ_KICK_AT]
    jge .nk
    sub cx, [ffo_kick]
.nk:
    mov ax, cx
    imul word [ffp_nx]
    FP_R14D
    sub [ffs_vx], dx
    mov ax, cx
    imul word [ffp_ny]
    FP_R14D
    sub [ffs_vy], dx
.v:
    cmp byte [ffo_softq], 0
    jne .hit
    mov cx, [ffo_rad]
    call ffo_off
    mov ax, [ffo_vn]
    add ax, [ffq + FFQ_KICK_MIN]
    jg .no
.hit:
    stc
    ret
.no:
    clc
    ret
ffo_softq:  db 0
    align 2, db 0
; WHAT NEED NOT BE ASKED in every step, because nothing can have changed it since it was
ffo_easy:   db 0                ; steps, 1 up, in which it cannot get as fast as VMAX, or as what goes in two halves;
ffo_calm:   db 0                ; ...and 1: it is loose over the sea, with its breath whole, and nothing falls or floats (ffp_clocks).
                                ; Whoever gives it another speed, or begins one of those, writes 0
ffo_ghi:    dw 0                ; the lines round the ball that no gull is in: the end, 0 not known...
ffo_glo:    dw 0                ; ...and the first. (A host that puts the ball somewhere writes 0 to the four bytes from ffo_easy on)
ffo_slow:   dw 0                ; the speed under which there are FFOC_EASY steps till then
FFOC_EASY   equ 7               ; (seven and the step itself...
FFOC_EASYV  equ 256             ; ...each adding under 32, weight and current together at any of the three rates)

; =============================================================================
; ffp_ball_step - OSim.ball_step(keys)
; =============================================================================
ffp_ball_step:
    mov word [ffp_vdirty], 0    ; (and [ffp_clean])
    mov word [ffo_kept], 0      ; (and [ffo_met])
    ; --- 1. over the sea, in it, or between. IN REGISTERS: SI, DI = the velocity ----
    mov si, [ffs_vx]
    mov di, [ffs_vy]
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, [ffo + FFO_WET0]
    sbb dx, [ffo + FFO_WET0 + 2]
    jns .notover
.over:
    cmp byte [ffs_wet], 0
    jne .chg0
.over1:
    ; --- 2. the forces: over it, its weight; and on every fourth step the air's drag, of
    ; four steps at once
    mov ax, [ffq + FFQ_G]
    test byte [ffs_t], 3
    jz .drag
.down:                          ; AX = the force down: into the 24 bits of the speed
    add [ffs_fy], al
    mov al, ah
    cbw                         ; (the carry is kept)
    adc di, ax
    jmp .forced
.drag:
    mov ax, di
    call ffo_dair
    push dx
    mov ax, si
    call ffo_dair
    neg dx
    add [ffs_fx], dl
    mov al, dh
    cbw
    adc si, ax
    mov ax, [ffq + FFQ_G]
    pop dx
    sub ax, dx
    jmp short .down
.chg0:
    xor bx, bx
    call ffo_change
    jmp short .over1
.notover:
    jnz .under                  ; (the SBB's: a high word over 0)
    or ax, ax
    jz .over
    cmp ax, [ffo + FFO_WETH]
    jae .under
    jmp .top
.under:
    cmp byte [ffs_wet], 2
    je .und1
    mov bx, 2
    call ffo_change
.und1:                          ; it is lighter than the water
    mov ax, si
    call ffo_dsea
    neg dx
    add [ffs_fx], dl
    mov al, dh
    cbw
    adc si, ax
    mov ax, di
    call ffo_dsea
    mov ax, [ffq + FFQ_LIFT]
    add ax, dx
    neg ax
    jmp short .down
.top:                           ; IT BOBS, and the current has it. AX = how deep
    mov cx, ax
    cmp byte [ffs_wet], 1
    je .top1
    mov bx, 1
    push cx
    call ffo_change
    pop cx
.top1:
    mov ax, [ffs_wave]
    or ax, [ffs_wave + 2]
    jz .top2
    push cx
    mov [ffs_vx], si            ; (what a splash took of it)
    call ffp_wave_meets
    pop cx
    jnc .met
    ret                         ; it rides: the step is over
.met:
    mov si, [ffs_vx]
    mov di, [ffs_vy]
.top2:
    mov ax, si
    call ffo_dtop
    neg dx                      ; DX = the drag across
    mov ax, [ffq + FFQ_FLOW]    ; ...and the current, till the ball goes as fast
    cmp word [ffs_side], 0
    jl .left
    cmp si, ax
    jg .across
    add dx, [ffq + FFQ_DRIFT]
    jmp short .across
.left:
    neg ax
    cmp si, ax
    jl .across
    sub dx, [ffq + FFQ_DRIFT]
.across:
    add [ffs_fx], dl
    mov al, dh
    cbw
    adc si, ax
    mov ax, cx                  ; what is left of its weight, by how deep
    mul word [ffq + FFQ_WET_K]
    mov cx, [ffq + FFQ_G]
    sub cx, dx
    mov ax, di
    FP_ABS
    cmp ax, [ffq + FFQ_BOB_V]
    mov ax, di
    jae .fast
    call ffo_dbob
    jmp short .bob
.fast:
    call ffo_dtop
.bob:
    mov ax, cx
    sub ax, dx
    jmp .down
    ; --- 3. the move, and what the map has there ----------------------------------
.clampv:
    call ffp_clamp              ; (AX = its measure after)
    mov si, [ffs_vx]
    mov di, [ffs_vy]
    jmp short .mv
.forced:
    mov [ffs_vx], si
    mov [ffs_vy], di
    dec byte [ffo_easy]         ; (HOW FAST IT GOES is not measured again while it cannot have got near a
    jns .mvq                    ; limit: ffo_eased)
    FP_SIZE
    cmp ax, [ffo_slow]
    jbe .eased
    cmp ax, [ffq + FFQ_VMAX]
    ja .clampv
    FS_GO
    jmp short .fl
.eased:
    mov byte [ffo_easy], FFOC_EASY
    jmp .mvq
.fl:
    mov bp, [ffs_y + 1]
    ; --- 4. the flippers of the band the ball is in. BP = its line, whole units -------
.free:
..@ffp_t_flip0:
    cmp bp, [fin_lo]            ; (fin_ball's own first look: between two bands there is
    jbe .fb                     ; nobody to ask)
    cmp bp, [fin_hi]
    jae .fb
    cmp word [fin_pr], 0
    je .fdone
.fb:
    call fin_ball               ; (it keeps the place, FIN_PUTS, if it is about to move it)
.fdone:
..@ffp_t_flip1:
    ; --- 5. what the ball is over; what is round, and only there --------------------
    cmp word [ffp_vdirty], 0100h ; THE USUAL STEP: nothing touched it, and it is where a
..@ffp_t_cl:                    ; move found a free cell
    jne .cls
    mov ax, [ffp_ckey]
    cmp ax, [ffp_rkey]
    jne .rnew
    mov al, [ffs_reg]
    jmp short .have1
.rnew:
    mov [ffp_rkey], ax
    call .grid
.have1:
    mov [ffo_r], al
    jmp short .body
    FS_CELLS FFE_MAXROW / 2     ; (.cls: it was touched, or put off something)
.body:
    cmp byte [ffo_r], FFOR_GONDOLA
    jae .round
.about:
    mov al, [ffs_wet]           ; the gulls over the sea, the diver under it
    dec al
    js .sky
    jz .done
    cmp word [ffs_dive_t], 0
    jne .done
    FO_64 ffs_y
    sub ax, [ffs_dvy]
    add ax, 19 * 64 - 1
    cmp ax, 2 * 19 * 64 - 1
    jae .done
    call ffo_diver
    jmp short .done
.sky:                           ; THE GULLS, by whole lines ([ffo_gline], which only their own
..@ffo_t_sky:                   ; moves change); then as the model has it
    mov ax, [ffs_y + 1]
    cmp ax, [ffo_ghi]           ; (the lines round it that no gull is in, from one's end to the next one's
    jae .birds                  ; beginning: ffo_noone)
    cmp ax, [ffo_glo]
    jae .done
.birds:
    mov cx, FFOC_GLINES
%assign ffo_n_ 0
%rep 3
    mov bx, ax
    sub bx, [ffo_gline + ffo_n_]
    cmp bx, cx
    jb .g%[ffo_n_]
.gn%[ffo_n_]:
 %assign ffo_n_ ffo_n_ + 2
%endrep
    call ffo_noone
.done:
    cmp byte [ffp_vdirty], 0
    je .c1
    mov byte [ffo_easy], 0
    call ffp_clampq             ; a flipper or a gull may have passed the limit
.c1:
    cmp byte [ffp_clean], 0
    je .pinch
.c2:
    mov al, [ffo_r]
    xor ah, ah
    cmp ax, [ffs_reg]
    je .r
    mov [ffs_reg], ax
    cmp al, FFOR_CLAM
    jne .r
    FP_EMIT FFEV_SHUT
.r:
    ret
%assign ffo_n_ 0
%rep 3
.g%[ffo_n_]:
    mov si, ffo_n_
    call ffp_gull_near
    jmp .gn%[ffo_n_]
 %assign ffo_n_ ffo_n_ + 2
%endrep
.pinch:
    mov word [ffp_rkey], 0FFFEh ; (it was moved since the cell was looked up)
    mov si, ffs_x
    call ffp_at
    xor al, al
    call ffp_cell
    jz .c2
    mov si, ffo_x0              ; pinched between a fin, or a gull, and a wall: it stays
    call ffo_put                ; where the move left it
    inc word [ffs_reverts]
    call fin_forget             ; (and which side of a fin it is on is asked afresh)
    jmp short .c2
.round:
    je .gond
    mov bx, ffo + FFO_MORAY
    mov cx, [ffo + FFO_MORAY_R]
    mov ax, [ffq + FFQ_K_MORAY]
    call ffp_disc_hit
    jnc .rn
    mov ax, FFOB_MORAY_
    mov cl, FFEV_MORAY
    jmp short .said
.gond:
    mov bx, ffo + FFO_GONDOLA
    mov cx, [ffo + FFO_GONDOLA_R]
    mov ax, [ffq + FFQ_K_GONDOLA]
    call ffp_disc_hit
    jnc .rn
    mov ax, FFOB_GONDOLA_
    mov cl, FFEV_GONDOLA
.said:
    call ffp_bumped
    jnz .rn
    FP_EMIT cl
.rn:
    jmp .about

; ffo_change - BX = where the ball is now, [ffs_wet] another: the crossing's event, and
; what a splash takes. SI = its speed across, changed. Clobbers AX, BX, CX, DX
ffo_change:
    mov byte [ffo_calm], 0
    mov ax, bx
    xchg ax, [ffs_wet]          ; AX = where it was
    cmp bl, 2
    jne .n
    FP_EMIT FFEV_DIVE
    ret
.n:
    or ax, ax
    jnz .w
    FP_EMIT FFEV_SPLASH
    mov ax, si
    FP_ABS
    cmp ax, [ffq + FFQ_SPLASH_V]
    jbe .r
    mov cx, ax                  ; it loses three sixteenths of what it had along it
    shr ax, 1                   ; (each toward nothing)
    shr ax, 1
    shr ax, 1
    sub cx, ax
    shr ax, 1
    sub cx, ax
    xor cx, dx
    sub cx, dx
    mov si, cx
.r:
    ret
.w:
    cmp al, 2                   ; (from the surface into the air it says nothing)
    jne .r
    FP_EMIT FFEV_SURFACE
    ret

FFOC_GULLR  equ 17 * 64
FFOC_GLINES equ (2 * FFOC_GULLR >> 6) + 1 ; the whole units its lines are in, at most
; ffo_gulls_line - gull SI = 2 n has moved: [ffo_gline + SI] = the first of its lines, whole
; units. Clobbers AX, CL
ffo_gulls_line:
    mov ax, [ffs_gy + si]
    sub ax, FFOC_GULLR - 1
    mov cl, 6
    sar ax, cl
    mov [ffo_gline + si], ax
    mov word [ffo_ghi], 0       ; (asked again)
    ret

; ffo_noone - AX = the ball's line, whole units, in no gull's: [ffo_glo] = the first line round it that
; is in none, [ffo_ghi] = the first past it that is in one. In one's: nothing. Keeps AX
ffo_noone:
    push cx
    mov ax, [ffs_y + 1]
    mov di, 7FFFh               ; DI, BP = the two as they are found
    mov bp, -7FFFh
    mov si, ffo_gline
    mov cx, 3
.g:
    mov bx, [si]
    inc si
    inc si
    cmp ax, bx
    jl .over                    ; (it is over this one)
    add bx, FFOC_GLINES
    cmp ax, bx
    jl .in
    cmp bx, bp
    jle .n
    mov bp, bx
    jmp short .n
.over:
    cmp bx, di
    jge .n
    mov di, bx
.n:
    loop .g
    or bp, bp
    jns .put
    xor bp, bp
.put:
    mov [ffo_glo], bp
    mov [ffo_ghi], di
.in:
    pop cx
    ret

; ffp_gull_near - OSim.gull_near(n) and the two tests before it: SI = 2 n, the ball in its lines
; or a unit off them. The model asks all three of the line the ball was on: a gull that is met
; says so ([ffo_met], its line as it was). Clobbers BX, DX, SI, DI, BP; keeps AX, CX
ffp_gull_near:
    push ax
    push cx
    FO_64 ffs_y
    cmp byte [ffo_met], 0
    je .y
    mov ax, [ffo_was6]
.y:
    mov bx, ax
    sub ax, [ffs_gy + si]
    add ax, FFOC_GULLR - 1
    cmp ax, 2 * FFOC_GULLR - 1
    jae .far
    FO_64 ffs_x
    sub ax, [ffs_gx + si]
    add ax, FFOC_GULLR - 1
    cmp ax, 2 * FFOC_GULLR - 1
    jae .far
..@ffo_t_gull:
    mov [ffo_was6], bx
    mov byte [ffo_met], 1
    push si
    mov ax, [ffs_gx + si]
    mov dx, [ffs_gy + si]
    call ffo_place
    shr si, 1
    mov bx, ffo_at
    mov cx, [ffo + FFO_GULL_R]
    mov ax, [ffq + FFQ_K_GULL]
    call ffp_disc_hit
    jnc .n
    pop si
    push si
    shr si, 1
    mov ax, FFOB_GULL_
    mov cx, si
    shl ax, cl
    mov cl, FFEV_GULL
    call ffp_bumped
    jnz .n
    mov ax, [ffq + FFQ_RUSH]
    mov [ffs_rush], ax
    mov ax, si
    FP_EMIT cl, al
.n:
    pop si
.far:
    pop cx
    pop ax
    ret

; ffo_place - AX, DX = a place in 64ths, signed: [ffo_at] = it as a ball's is kept. Clobbers
; AX, DX
ffo_place:
    push dx
    cwd
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    rcl dx, 1
    mov [ffo_at], ax
    mov [ffo_at + 2], dx
    pop ax
    cwd
    shl ax, 1
    rcl dx, 1
    shl ax, 1
    rcl dx, 1
    mov [ffo_at + 4], ax
    mov [ffo_at + 6], dx
    ret

; ffo_diver - the ball is in the diver's lines. Clobbers all but DS
ffo_diver:
    mov ax, [ffs_dvx]
    mov dx, [ffs_dvy]
    call ffo_place
    mov bx, ffo_at
    mov cx, [ffo + FFO_DIVER_R]
    call ffo_soft
    jnc .r
    mov ax, [ffq + FFQ_DIVE_T]
    mov [ffs_dive_t], ax
    mov ax, FFOB_DIVER_
    call ffp_bumped
    jnz .r
    FP_EMIT FFEV_DIVER
.r:
    ret

; -----------------------------------------------------------------------------
; ffp_pressed - OSim.pressed(press): AH = the keys that have just gone down, over a loose
; ball: the dunk, or the push. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_PUSHL  equ 150             ; whole units (osim.py's own): right of the one the left key
FFOC_PUSHR  equ 170             ; has no fin of its own to reach it with, left of the other
ffp_pressed:
    mov cl, ah                  ; CL = the press
    call ffp_depth
    mov ch, al                  ; CH = where it is
    test cl, FFI_PLUNGE
    jz .push
    cmp word [ffs_smack_t], 0
    jne .push
    cmp ch, 1
    jne .air
    mov ax, [ffs_x]
    mov dx, [ffs_x + 2]
    mov bx, ffo + FFO_DUNK
    call ffo_over               ; (over the one, and under the other)
    jbe .air
    add bx, 4
    call ffo_over
    jae .air
    mov ax, [ffq + FFQ_SMACK_T]
    mov [ffs_smack_t], ax
    mov ax, [ffq + FFQ_DUNK_N]
    mov [ffs_dunk_n], ax
    mov byte [fin_held], 3
    mov byte [fin_new], 0FFh
    xor ax, ax
    mov [fin_side], ax
    mov [fin_side + 2], ax
    mov ax, [ffq + FFQ_DUNK_V]
    mov [ffs_vy], ax
    mov ax, [ffs_x]             ; (off the middle, which is under a word's worth away)
    sub ax, 40960
    imul word [ffq + FFQ_DUNK_K]
    FO_R16
    mov [ffs_vx], ax
    FP_EMIT FFEV_DUNK
    jmp short .push
.air:
    FP_EMIT FFEV_SMACK
.push:
    cmp ch, 1
    jne .r
    cmp word [ffs_push_t], 0
    jne .r
    and cl, FFI_LEFT | FFI_RIGHT
    mov ax, [ffq + FFQ_PUSH_V]
    mov bx, [ffs_x + 1]
    cmp cl, FFI_LEFT
    je .left
    cmp cl, FFI_RIGHT
    jne .r
    cmp bx, FFOC_PUSHR          ; x under 170.0
    jae .r
    cmp [ffs_vx], ax
    jge .rs
    mov [ffs_vx], ax
.rs:
    mov cl, 1
    jmp short .did
.left:
    cmp bx, FFOC_PUSHL          ; x over 150.0
    jb .r
    ja .l1
    cmp byte [ffs_x], 0
    je .r
.l1:
    neg ax
    cmp [ffs_vx], ax
    jle .ls
    mov [ffs_vx], ax
.ls:
    xor cl, cl
.did:
    mov ax, [ffq + FFQ_PUSH_T]
    mov [ffs_push_t], ax
    FP_EMIT FFEV_PUSH, cl
.r:
    ret

; ffo_over - DX:AX against the dword at BX: the flags of it, unsigned. Keeps all
ffo_over:
    cmp dx, [bx + 2]
    jne .r
    cmp ax, [bx]
.r:
    ret

; =============================================================================
; ffp_step - OSim.step(keys): AL = the step's input byte (FFI_*)
; =============================================================================
ffp_step:
..@ffp_t_step0:
    inc word [ffs_t]
    jnz .t
    inc word [ffs_t + 2]
.t:
    mov word [ffs_nev], 0
    mov [ffs_keys], al
    cmp byte [ffs_state], FFST_OVER
    je .last
    cmp word [ffs_dunk_n], 0
    je .nd
    dec word [ffs_dunk_n]
    jnz .nd
    mov byte [fin_held], 0      ; (his own two are the ball's again)
    mov byte [fin_new], 0FFh
.nd:
    mov ah, [ffs_lastkeys]
    not ah
    and ah, al
    jz .fins
    cmp byte [ffs_state], FFST_PLAY
    jne .fins
    mov word [ffo_easy], 0      ; (and [ffo_calm])
    call ffp_pressed
    mov al, [ffs_keys]
.fins:
    call fin_move
..@ffp_t_fm1:
    mov bl, [ffs_state]
    mov byte [ffo_still], 0
    cmp bl, FFST_HOLD
    jne .run
    cmp byte [ffs_hold], FFOH_SHUT
    je .run
    inc byte [ffo_still]        ; (a clip has the ball: no clock runs)
    jmp short .st
.run:
    mov ax, [ffs_wave]
    or ax, [ffs_wave + 2]
    jz .st
    call ffp_waves_move
    mov bl, [ffs_state]
.st:
    or bl, bl
    jnz .nplay
..@ffp_t_ball0:
    call ffp_ball_step
..@ffp_t_ball1:
.moved:
    test byte [ffs_t], 3        ; AN IMAGE IS FOUR STEPS: one gull moves in it, and the
    jnz .rules                  ; diver or the shoal
    call ffo_about
.rules:
    cmp word [ffs_nev], 0
    je .clk
    mov word [ffo_easy], 0      ; (and [ffo_calm]: whatever begins says so)
    call ffp_rules
.clk:
    cmp byte [ffo_still], 0
    jne .last
    call ffp_clocks
.last:
    mov al, [ffs_keys]
    mov [ffs_lastkeys], al
..@ffp_t_step1:
    ret
.nplay:
%if FFST_PLAY != 0
 %error "ffp_step tests the state against 0"
%endif
    mov word [ffo_easy], 0      ; (and [ffo_calm])
    cmp bl, FFST_CARRY
    jb .wait
    je .carry
    call ffp_held
    jmp short .moved
.carry:
    call ffp_carried
    jmp short .moved
.wait:
    call ffp_waiting
    jmp short .moved

; -----------------------------------------------------------------------------
; ffo_reset - FFTH_RESET, OSim.reset(seed): what is not 0
; -----------------------------------------------------------------------------
ffo_reset:
    mov al, 3                   ; (his own two)
    call fin_reset
%ifndef FF_TEST
    call ffe_wnow               ; A GAME'S CHANCE begins with the timer's count, at 838 ns the
    add [ffo_seed], ax          ; player's own (the test build has it from the host)
%endif
    mov ax, [ffo_seed]
    mov [ffs_seed], ax
    mov word [ffs_hitdrop], -1
    xor ax, ax
    mov [ffo_easy], ax          ; (and [ffo_calm])
    mov [ffo_ghi], ax
    mov ax, 1
    mov [ffs_ball], ax
    mov [ffs_side], ax
    inc ax
    mov [ffs_pot], ax
    mov ax, [ffq + FFQ_TENTH]
    mov [ffs_tenth], ax
    mov ax, [ffq + FFQ_SET_FIRST]
    mov [ffs_set_t], ax
    mov ax, [ffq + FFQ_SHOAL_FIRST]
    mov [ffs_shoal_t], ax
    mov ax, [ffq + FFQ_THIEF_FIRST]
    mov [ffs_thief_t], ax
    FO_AT FFO_DIVEP
    lodsw
    mov [ffs_dvx], ax
    lodsw
    mov [ffs_dvy], ax
    mov ax, 2
    call ffp_rnd                ; which side the shoal comes out of next
    mov [ffs_shoals], ax
    mov ax, 5
    call ffp_rnd
    mov [ffs_letters], ax
    mov ax, 2
    call ffp_rnd
    or ax, ax
    jnz .g
    neg word [ffs_side]
.g:
    mov ax, [ffq + FFQ_HOP]
    mov [ffs_beat], ax
    call ffp_gull_place
    xor ax, ax
    jmp ffp_serve
