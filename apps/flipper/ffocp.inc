; =============================================================================
; os8088 - apps/flipper/ffocp.inc - EIGHT WAYS' half of the frame (FLIPPER-SPEC 120.7):
; where the ball is drawn and whether, the view of one that is not loose, and WHAT THE
; COLOURS SAY. The rules are the played page's (surf/play/play.src.html colours(), lamp()).
;
;   BY THE CLOCK  the module's own (FFVP_LOOK's runs): kelp, anemones, the reef's glow; the
;                 lighthouse, the wind, the sun, the propeller, the pennant
;   BY THE STATE  a frame a group told by this file: his skin, the current, the near sea,
;                 the light under it - which turn by themselves while no wave comes, and
;                 show A WAVE's 36 pictures, a tenth of a second each, from the horizon to
;                 the board - and what sleeps in the pit
;   THE LAMPS     the fins won, the breath left, the airship's bulbs, the gulls'
; What stands in one place and what goes about have no picture here yet: his face, the
; pelican, the boy, the clam, the moray, the gulls, the diver, the shoal, the bottle.
; =============================================================================

; --- what tools/ffsurf.py lays out, held to it there ------------------------------------
FFOS_SKIN   equ 0               ; the groups by the state (FFPL_FR's bytes): his skin, 35
FFOS_SKIN2  equ 1               ; colours, is two
FFOS_CURRENT equ 2
FFOS_SEA    equ 3
FFOS_UNDER  equ 4
FFOS_EYE    equ 5
FFOS_N      equ 6
FFON_SKIN   equ 14              ; the frames of each round...
FFON_CURRENT equ 12
FFON_SEA    equ 10
FFON_UNDER  equ 11
FFON_FEEL   equ 7               ; ...of a mood, a tenth each, and of a splash
FFON_SPLASH equ 3
FFON_WAVE   equ 36              ; ...and of a wave. A group's frames are its round in each of
FFON_LOOKS  equ 3               ; FFON_LOOKS looks, then the small wave's, then the big one's
FFOK_NOON   equ 0               ; the looks
FFOK_GOLD   equ 1               ; ...HANG EIGHT
FFOK_DEEP   equ 2               ; ...out of breath
FFOM_FINS   equ 0               ; the lamps' groups (FFPL_ON's bytes)
FFOM_AIR    equ 1
FFOM_BULBS  equ 2
FFOM_GULLS  equ 3
FFO_WAKE    equ 0FFh            ; the eight runs of the module's own clock

; ffo_where - FFTH_WHERE: SI = the place the ball is drawn at, [ffe_hide]: not in the gondola,
; the clam, the wreck, the pelican's pouch (from the moment he draws breath on), nor when the
; game is over
ffo_where:
    call ffow_start             ; (a clip that is to be up: before the camera)
    mov si, ffs_x
    mov al, 0
    cmp byte [ffs_state], FFST_OVER
    je .h
    cmp byte [ffs_state], FFST_WAIT
    jne .n
    cmp word [ffs_charge], 1
    cmc
    adc al, 0
.n:
    cmp byte [ffs_state], FFST_HOLD
    jne .s
    mov bx, [ffs_hold]
    mov al, [ffo_hidden + bx]
    jmp short .s
.h:
    inc ax
.s:
    mov [ffe_hide], al
    ret
ffo_hidden: db 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1 ; by FFOH_*

; ffo_held - FFTH_HELD: CL = 1, no ball moves; 2, one sinks out of breath, and its clip plays
; over it. Keeps AX, BX, DX
ffo_held:
    xor cx, cx
    cmp byte [ffs_state], FFST_PLAY
    je .r
    inc cx
    cmp byte [ffs_state], FFST_CARRY
    jne .r
    dec cx
    cmp word [ffs_clip], 0
    je .r
    mov cl, 2
.r:
    ret

; ffo_ride - FFTH_RIDE: nothing is drawn under the ball
ffo_ride:
%ifdef FF_TEST
    mov ax, [ffe_bcy]
    mov [ffe_bmy], ax
%endif
    ; ...and THE WAVES MOVE THE VIEW, on a VGA, whose picture is all there (a ring card would
    ; draw the rows): by as much more or less than an image ago; the camera's rule goes on from
    ; there. Not while a display is what is looked at
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    call ffo_lift
    mov dx, ax
    xchg dx, [ffo_lifted]
    sub ax, dx
    jz .r
    cmp word [ffe_clipq], 0FFFFh
    jne .r
    cmp byte [ffs_state], FFST_PLAY
    je .up
    cmp byte [ffs_state], FFST_CARRY
    jne .r
.up:
    add ax, [ffe_cam]
    js .r
    mov bx, [ffe_l + FFL_DESC]
    cmp ax, [bx + FFP_MAXLINE]
    ja .r
    mov [ffe_cam], ax
.r:
    ret
ffo_lifted: dw 0                ; the lines it was

; ffo_event - FFTH_EVENT: event AH in the step it happens. What strikes the ball has it
; flare; and what sleeps opens its eye
; Clobbers all but DS, SP
ffo_event:
    cmp ah, FFEV_SPOUT
    je .spout
    cmp ah, FFEV_STIR
    je .stir
    mov si, ffo_strikes
    mov cx, FFO_NSTRIKE
.s:
    cmp ah, [si]
    je .hit
    inc si
    loop .s
    ret
.hit:                           ; (and the images after it are kept clear: a flipper's strike, a
    mov al, FFOV_QUIET          ; third of a second; another thing's, a tenth)
    cmp ah, FFEV_FLIP
    je .q
    mov al, 4
    cmp al, [ffe_quiet]
    jbe .q1
.q:
    mov [ffe_quiet], al
.q1:
    cmp word [ffo_hitt], 0      ; (struck again at once, it goes on as it was)
    jne .r
    inc byte [ffo_pl + FFPL_HIT]
    mov ax, 3
    mov bx, ffo_hitt
    jmp short .set
.spout:
    mov ax, 16
    mov bx, ffo_spoutt
    jmp short .set
.stir:
    mov ax, 5
    mov bx, ffo_stirt
.set:                           ; so many tenths, in steps
    mul word [ffq + FFQ_TENTH]
    mov [bx], ax
.r:
    ret
ffo_strikes: db FFEV_FLIP, FFEV_GULL, FFEV_CAUGHT, FFEV_GONDOLA, FFEV_PELICAN, FFEV_BOY, FFEV_BOOM, FFEV_BOAT, FFEV_MORAY
FFO_NSTRIKE equ $ - ffo_strikes

; ffo_vnew - FFTH_NEWGAME: its clocks. Clobbers AX, CX, DI, ES
ffo_vnew:
    push ds
    pop es
    xor ax, ax
    mov di, ffo_v0
    mov cx, (ffo_v1 - ffo_v0) / 2
    rep stosw
    mov ax, [ffs_t]
    mov [ffo_was], ax
    ret

; -----------------------------------------------------------------------------
; ffo_props - FFTH_PROPS: an image. The flippers that are not there, the two pairs that take
; turns, and the colours. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_props:
..@ffo_t_props0:
    call fin_show
    call turn_image
..@ffo_t_turn1:
    mov ax, [ffs_t]             ; the steps since the last image's
    mov dx, ax
    xchg dx, [ffo_was]
    sub ax, dx
    cmp ax, 16                  ; (a clock set back, or a long way on: one image's)
    jbe .dt
    mov ax, [ffq + FFQ_STEPS]
.dt:
    add [ffo_steps], ax
    cmp byte [ffe_field], 0     ; (the frame's second image, at every refresh)
    jne .same
    call ffov_quiet
    call ffov_fins
..@ffo_t_fins1:
    call ffov_wait
..@ffo_t_wait1:
    inc byte [ffo_age]          ; (images since the colours were told)
    mov al, [ffe_long]          ; NONE OF THIS IN A LONG IMAGE, NOR WHILE STEPS ARE OWED, NOR IN THE
    or al, [ffe_owe]            ; THIRD OF A SECOND FROM A STROKE OR A STRIKE: it waits; and the
    mov ah, al                  ; colours too, but for one look in nine images (their steps are kept:
    or al, [ffe_quiet]          ; they catch up)
    jz .clear
    or ah, ah
    jnz .wait
    cmp byte [ffov_eyes], 0     ; BUT FOR HIS EYES: a fin that sends the ball up from the deep sends the
    je .up                      ; view after it, to a head whose face is under the board
    call ffov_write
    jmp short .wait
.up:
    cmp byte [ffo_ps + FFOX_FACE], FFOX_FACE_NONE
    jne .wait
    cmp byte [ffs_vy + 1], 0
    jl .cast
.wait:
    mov al, 9
    call ffo_due
    jnc .walk
    jmp short .same
.clear:                         ; THE COLOURS GO BY THEMSELVES when they have waited; while one is changing, the sixth
    cmp byte [ffo_wseen], 1     ; image; and the third with a wave or a splash on: a picture of theirs is a
    mov al, 3                   ; tenth of a second
    adc al, 0
    cmp byte [ffov_busy], 0
    je .cd
    mov al, 6
.cd:
    call ffo_due
    jnc .walk
    cmp byte [ffov_busy], 0     ; ONE WHO HAS BEGUN TO CHANGE is gone on with first, as long as
    je .turn                    ; pieces of it can go down. When all that is left lies under
    dec byte [ffov_shy]         ; something it is asked again after four images: the birds have those
    jns .turn
    mov byte [ffov_shy], 0
    call ffov_write
    jnc .same
    cmp byte [ffov_eyes], 0
    jne .turn
    mov byte [ffov_shy], 4
    jmp short .turn
.turn:
    dec byte [ffo_turn]         ; else THREE IMAGES BY TURNS: in one who looks how is asked, and the
    jns .goes                   ; colours; in the others a loose thing is made again
    call ffov_time
    cmp dx, FFOV_LOOK
    jae .cast
    inc byte [ffo_turn]         ; (not in this one: it may do for a loose thing)
    jmp short .goes
.cast:
    mov byte [ffo_turn], 2
..@ffo_t_cst0:
    call ffo_cast
%ifdef FF_TEST
    call ffo_tgoes
%endif
    call ffov_boxes
..@ffo_t_cst1:
    mov al, 3                   ; (and the colours with it, when it left them the time)
    call ffo_due
    jnc .walk
    jmp short .same
.goes:
    call ffov_loose
.same:
    mov ah, FFPL_SAME
    jmp .tell
.walk:
..@ffo_t_wk0:
    mov byte [ffo_age], 0
    call ffo_clock
    call ffo_look
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .card
    mov [ffo_pl + FFPL_LOOK], al
    call ffo_runs
..@ffo_t_wk1:
    call ffo_lamps
..@ffo_t_wk2:
    xor ah, ah
.tell:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    cmp byte [ffe_long], 0      ; (a long image steps no run)
    je .b
    or ah, FFPL_BUSY
.b:
    mov [ffo_pl + FFPL_NEW], ah
    mov word [ffo_pl + FFPL_WAKE], FFO_WAKE
    push ds                     ; (turn_image leaves its own in ES)
    pop es
    mov si, ffo_pl
    mov ax, FFVP_LOOK
    FFE_VCALL FFV_PAL
.r:
..@ffo_t_props1:
    ret
.card:                          ; A CGA's two registers, by the mood (surf/cards/CARDS.md:
    call ffo_mood               ; day, a wave, a SUNDAY SET, HANG EIGHT's two beats, dark);
    cmp al, [ffo_mooded]        ; a Hercules's module does nothing with it
    je .r
    mov [ffo_mooded], al
    mov ah, FFV_CSET
    FFE_VCALL FFV_POSE
    jmp short .r

; ffo_due - CF = 0: the colours go in this image: AL images have gone since they did, and it has the
; time for them; or it is half a second. Clobbers AX, DX
ffo_due:
    cmp [ffo_age], al
    jb .r
    call ffov_time
    cmp dx, FFOV_COLS
    jae .r
    cmp byte [ffo_age], 18
.r:
    ret

; ffo_clock - [ffo_steps] have gone since the last look: the timers and the blinks; and
; [ffo_dt] = them. Clobbers AX, BX, CX, DX
ffo_clock:
    xor dx, dx
    xchg dx, [ffo_steps]
    mov [ffo_dt], dx
    mov bx, ffo_hitt
    mov cx, 3
.t:
    sub [bx], dx
    jnc .t1
    mov word [bx], 0
.t1:
    inc bx
    inc bx
    loop .t
    mov ax, [ffq + FFQ_TENTH]   ; [ffo_sec]: how far into a second; [ffo_two]: into 0.4 s
    mov cl, 10
    mul cl
    mov cx, ax
    mov bx, ffo_sec
    call .round
    mov cx, [ffq + FFQ_TENTH]
    shl cx, 1
    shl cx, 1
    mov bx, ffo_two
.round:
    mov ax, [bx]
    add ax, dx
    cmp ax, cx
    jb .s
    sub ax, cx
    cmp ax, cx
    jb .s
    xor ax, ax
.s:
    mov [bx], ax
    ret

; ffo_blink - CF = 1: the lit half of 0.4 s. Clobbers AX
ffo_blink:
    mov ax, [ffo_two]
    shr ax, 1
    cmp ax, [ffq + FFQ_TENTH]
    ret

; ffo_look - AL = the light
ffo_look:
    mov al, FFOK_GOLD
    cmp word [ffs_hang_t], 0
    jne .r
    mov al, FFOK_DEEP
    cmp byte [ffs_state], FFST_CARRY
    jne .noon
    cmp byte [ffs_path], FFOP_FLAT
    je .r
.noon:
    mov al, FFOK_NOON
.r:
    ret

; ffo_mood - AL = a CGA's pair of registers. Clobbers AH, BX
ffo_mood:
    mov al, 5                   ; (the game over: while the sun sets, and then as it was. The
    cmp byte [ffs_state], FFST_OVER ; score, the best and the letters asked for were
    jne .on                     ; hardly to be read in the dark)
    cmp byte [ffe_clip], 0FFh
    jne .r
.on:
    call ffo_look
    cmp al, FFOK_DEEP
    mov al, 5
    je .r
    cmp word [ffs_hang_t], 0
    je .ns
    call ffo_blink
    mov al, 3
    adc al, 0
    ret
.ns:
    mov al, 2
    cmp word [ffs_sun_t], 0
    jne .r
    xor bx, bx
    call .here
    jbe .wave
    mov bl, 2
    call .here
    ja .day
.wave:
    mov al, 1
    ret
.day:
    xor al, al
.r:
    ret
.here:                          ; (over 0 and no more than HERE since it came)
    mov ax, [ffs_wave + bx]
    sub ax, [ffq + FFQ_COME]
    dec ax
    cmp ax, [ffq + FFQ_HERE]
    ret

; -----------------------------------------------------------------------------
; ffo_runs - THE FRAMES BY THE STATE, [ffo_fr]. Each round goes by the light's own time
; (FFQ_SHOW: a 65,536th of a frame a step); the current's, the way the current runs. A wave
; has the sea from the horizon on, and the current and the light under it from 0.15 s
; before it is here; the one that set out first before the other. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_runs:
    mov si, ffo_round
.r:
    mov bl, [ffo_pl + FFPL_LOOK]
    xor bh, bh
    mov ax, bx
    shl bx, 1
    add bx, [si + 6]            ; its words of FFQ_SHOW
    add bx, [ffe_l + FFL_KONST]
    mov ax, [bx]
    mul word [ffo_dt]
    cmp si, ffo_round + 8       ; (the current's)
    jne .on
    cmp word [ffs_side], 0
    jg .on
    sub [si], ax                ; back
    mov al, [si + 2]
    sbb al, dl
.bk:                            ; (half a second without a look is more than a round of the
    jns .put                    ; current's: once was not enough)
    add al, [si + 3]
    jmp short .bk
.on:
    add [si], ax
    mov al, [si + 2]
    adc al, dl
.fw:
    cmp al, [si + 3]
    jb .put
    sub al, [si + 3]
    jmp short .fw
.put:
    mov [si + 2], al
    mov bx, [si + 4]
    mov [ffo_fr + bx], al
    add si, 8
    cmp si, ffo_round + 4 * 8
    jb .r
    mov al, [ffo_fr + FFOS_SKIN]
    mov [ffo_fr + FFOS_SKIN2], al
    ; the waves
    mov byte [ffo_wseen], 0
    xor si, si
    mov ax, [ffs_wave]
    cmp ax, [ffs_wave + 2]
    jae .w0
    mov si, 2
.w0:
    call .wave
    xor si, 2
    call .wave
    ; the light of a splash, under a wave's
    mov ax, [ffo_tm + 2 * FFOT_T_SPLASH]
    dec ax
    js .dry
    cmp word [ffoc_at + 2], FFOC_SEA
    jne .dry
    div byte [ffq + FFQ_TENTH]
    mov dl, 2 * FFON_WAVE + FFON_SPLASH - 1
    sub dl, al
    call .water
.dry:
    ; HIS MOOD
    mov ax, [ffo_tm + 2 * FFOT_FEEL]
    or ax, ax
    jz .calm
    div byte [ffq + FFQ_TENTH]  ; (330 steps at the most)
    xor ah, ah
    mov cl, FFON_FEEL
    div cl
    mov dh, ah                  ; DH = how far into its round, backwards
    mov al, [ffo_feel]
    mul cl
    xchg ax, dx
    dec dx
    sub dl, ah
    mov bx, FFOS_SKIN
    mov dh, FFON_SKIN
    mov al, 8
    call .show
    mov [ffo_fr + FFOS_SKIN2], al
.calm:
    ; WHAT SLEEPS: shut, an eye open, half up, awake
    mov al, 3
    cmp word [ffo_spoutt], 0
    jne .e
    cmp byte [ffo_pl + FFPL_LOOK], FFOK_DEEP
    je .e
    dec ax
    cmp word [ffo_stirt], 0
    jne .e
    mov al, [ffs_whale]
    cmp al, 1
    jbe .e
    mov al, 1
.e:
    mov [ffo_fr + FFOS_EYE], al
    ret
.wave:
    mov ax, [ffs_wave + si]
    or ax, ax
    jz .wr
    mov cx, ax
    div byte [ffq + FFQ_TENTH]  ; (550 steps at the most: a tenth each)
    cmp al, FFON_WAVE
    jae .wr
    mov dl, al                  ; DL = its picture
    test byte [ffs_wavef + si], FFOW_BIG
    jz .sm
    add dl, FFON_WAVE
.sm:
    mov ax, [ffq + FFQ_TENTH]
    mov bx, ax
    shr bx, 1
    add ax, bx
    add cx, ax                  ; CX = its steps, and 0.15 s
    mov bx, FFOS_SEA
    mov dh, FFON_SEA
    mov al, 1
    call .show
    cmp cx, [ffq + FFQ_COME]
    jb .wr
.water:
    mov bx, FFOS_CURRENT
    mov dh, FFON_CURRENT
    mov al, 2
    call .show
    mov bx, FFOS_UNDER
    mov dh, FFON_UNDER
    mov al, 4
.show:                          ; group BX, whose round is DH, shows picture DL of the waves',
    test [ffo_wseen], al        ; if no older one has it
    jnz .wr
    or [ffo_wseen], al
    mov al, FFON_LOOKS
    sub al, [ffo_pl + FFPL_LOOK]
    mul dh
    add al, dl
    mov [ffo_fr + bx], al
.wr:
    ret
; a round: its fraction, its frame, how many, its group, its words of FFQ_SHOW
ffo_round:
    dw 0
    db 0, FFON_SKIN
    dw FFOS_SKIN, FFQ_SHOW
    dw 0
    db 0, FFON_CURRENT
    dw FFOS_CURRENT, FFQ_SHOW + 6
    dw 0
    db 0, FFON_SEA
    dw FFOS_SEA, FFQ_SHOW + 12
    dw 0
    db 0, FFON_UNDER
    dw FFOS_UNDER, FFQ_SHOW + 18

; -----------------------------------------------------------------------------
; ffo_lamps - [ffo_lm], a byte a group. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_lamps:
    cmp byte [ffe_attr], 0      ; (attract's are the show's)
    je .game
    jmp ffoq_lamps
.game:
    mov al, [ffs_got]           ; THE FINS: those that are won; the next to win blinks, a
    mov bl, al                  ; second long; all of them in HANG EIGHT
    not bl
    mov cl, bl
    neg cl
    and bl, cl                  ; BL = the first that is not
    cmp word [ffs_hang_t], 0
    je .f
    push ax
    call ffo_blink
    pop ax
    jnc .f1
    mov al, 3Fh
    jmp short .f1
.f:
    mov dx, [ffo_sec]
    mov cx, [ffq + FFQ_TENTH]
    shl cx, 1
    shl cx, 1
    add cx, [ffq + FFQ_TENTH]
    cmp dx, cx
    jae .f1
    or al, bl
.f1:
    and al, 3Fh
    mov [ffo_lm + FFOM_FINS], al
    mov ax, [ffq + FFQ_TENTH]   ; THE BREATH: a lamp a second, the last ones begun; under
    mov cl, 10                  ; 2.5 of them they blink
    mul cl
    mov cx, ax                  ; CX = a second
    mov ax, [ffs_air]
    add ax, cx
    dec ax
    xor dx, dx
    div cx
    mov bx, ax
    mov ax, cx                  ; (2.5 s)
    shr ax, 1
    add ax, cx
    add ax, cx
    cmp [ffs_air], ax
    ja .a
    call ffo_blink
    jc .a
    xor bx, bx
.a:
    mov cx, bx
    mov ax, 1
    shl ax, cl
    dec ax
    mov [ffo_lm + FFOM_AIR], al
    mov cx, [ffq + FFQ_TENTH]   ; how far into half a second, for the two that chase
    mov ax, cx
    shl cx, 1
    shl cx, 1
    add cx, ax                  ; CX = half a second
    mov bx, [ffo_sec]
    cmp bx, cx
    jb .h
    sub bx, cx
.h:
    mov ax, bx                  ; THE BULBS: one in four, eight steps a second
    shl ax, 1
    shl ax, 1
    xor dx, dx
    div cx
    push cx
    mov cl, al
    mov al, 11h
    shl al, cl
    pop cx
    mov [ffo_lm + FFOM_BULBS], al
    mov al, [ffs_gulls]         ; THE GULLS': those that are lit; the one the throw is for;
    cmp word [ffs_sun_t], 0     ; and round the three in a SUNDAY SET
    je .g
    mov ax, bx
    shl ax, 1
    add ax, bx
    xor dx, dx
    div cx
    mov cl, al
    mov al, 1
    shl al, cl
    jmp short .g1
.g:
    cmp byte [ffs_state], FFST_WAIT
    jne .g1
    push ax
    call ffo_blink
    pop ax
    jnc .g1
    mov cl, [ffs_lit]
    mov bl, 1
    shl bl, cl
    or al, bl
.g1:
    mov [ffo_lm + FFOM_GULLS], al
    ret

    align 2, db 0
ffo_v0:                         ; zeroed by a new game
ffo_steps:  dw 0                ; the steps the walk has not seen yet...
ffo_dt:     dw 0                ; ...and those it is at
ffo_sec:    dw 0                ; how far into a second, and into 0.4 of one
ffo_two:    dw 0
ffo_hitt:   dw 0                ; three timers, steps: the ball was struck, it stirs, it
ffo_stirt:  dw 0                ; blows
ffo_spoutt: dw 0
ffo_v1:
ffo_was:    dw 0                ; the model's clock as it was last seen
ffo_age:    db 0                ; looks at the colours that have waited
ffo_turn:   db 0                ; whose image it is: at 0 the cast's is next
ffo_wseen:  db 0
ffo_mooded: db 0FFh
    align 2, db 0
ffo_pl:     times FFPL_Q db 0   ; what the VGA's module is told (FFPL_*), and in it
ffo_fr:     times FFZ_NST db 0  ; the frames,
ffo_lm:     times FFZ_NLG db 0  ; the lamps, a bit each,
    times FFPL_ZSIZE - FFPL_WHITE db 0 ; and none that is white
%if ffo_fr - ffo_pl != FFPL_FR || ffo_lm - ffo_pl != FFPL_ON
 %error "ffo_pl is not FFPL_*"
%endif
    align 2, db 0
