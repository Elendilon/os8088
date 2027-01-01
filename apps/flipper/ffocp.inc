; =============================================================================
; os8088 - apps/flipper/ffocp.inc - EIGHT WAYS' half of the frame (FLIPPER-SPEC 120.7):
; where the ball is drawn and whether, the view of one that is not loose, and WHAT THE
; COLOURS SAY. The rules are the played page's (surf/play/play.src.html colours(), lamp())
; and, of who looks how, the trial's (surf/trial/).
;
;   BY THE CLOCK  the module's own (FFVP_LOOK's runs): kelp, anemones, the reef's glow; the
;                 propeller
;   BY THE STATE  a frame a group, FFOS_*, told by ffocv.inc: his skin, the current, the near sea,
;                 the light under it - which turn by themselves while no wave comes, and
;                 show A WAVE's 36 pictures, a tenth of a second each, from the horizon to
;                 the board - what sleeps in the pit, the gulls, the pelican and his eyes
;   THE LAMPS     the fins won, the breath left, the airship's bulbs, the gulls'
; =============================================================================

; --- what tools/ffsurf.py lays out, held to it there ------------------------------------
FFOS_SKIN   equ 0               ; the groups by the state (FFPL_FR's bytes): his skin, 35
FFOS_SKIN2  equ 1               ; colours, is two
FFOS_CURRENT equ 2
FFOS_SEA    equ 3
FFOS_UNDER  equ 4
FFOS_EYE    equ 5
FFOS_BIRDS  equ 6               ; the gulls: phases 0 and 1 of their places, 2 and 3
FFOS_BIRDS2 equ 7
FFOS_PELICAN equ 8              ; the pelican: 4 x a pouch + an eye
FFOS_EYES   equ 9               ; his eyes
FFOS_JETL   equ 10              ; the whale's column: three colours that take turns, two that are each end's and entry
FFOS_JET    equ 11              ; 191 between them, for it goes with either's in one window (FFZU_PAIR)
FFOS_JETT   equ 12
FFOS_FISH   equ 13              ; the shoal: its light side and its other, an entry each; what they do when it is met
FFOS_FISH2  equ 14
FFOS_N      equ 15
FFON_FRY    equ 11              ; ...its frames: as it swims, struck, and gone the colour of the water
FFON_NOBIRD equ 4               ; the frames of a group of gulls: two phases, wings up and down; none
FFON_EYES   equ 12              ; ...of his eyes: open, and shocked, six places each; then FFON_LIDS a
FFON_LIDS   equ 4               ; skin, half shut looking down left, down, down right, and shut
FFON_EYEN   equ 40              ; ...in all, in a look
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
FFO_WAKE    equ 0Fh             ; the four runs of the module's own clock

; ffo_where - FFTH_WHERE: SI = the place the ball is drawn at, [ffe_hide]: not in the gondola,
; the clam, the wreck, the pelican's pouch (on a VGA from the serve on, else from the moment he
; draws breath), nor when the game is over
ffo_where:
    call ffow_start             ; (a clip that is to be up: before the camera)
    mov si, ffs_x
    mov al, 0
    cmp byte [ffs_state], FFST_OVER
    je .h
    cmp byte [ffs_state], FFST_WAIT
    jne .n
%ifdef FFT_VGA
    jmp short .h
%else
    cmp word [ffs_charge], 1
    cmc
    adc al, 0
%endif
.n:
    cmp byte [ffs_state], FFST_HOLD
    jne .s
    mov bx, [ffs_hold]
    mov al, [ffo_hidden + bx]
    jmp short .s
.h:
    inc ax
.s:
%ifdef FFT_VGA
    or al, [ffo_flat]           ; (nor the round one, once the flat one is there in its place: ffo_props)
%endif
    mov [ffe_hide], al
    ret
ffo_hidden: db 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1 ; by FFOH_*

; ffo_held - FFTH_HELD: CL = 1, no ball moves; 2, one sinks out of breath, and its clip plays
; over it. Keeps AX, BX, DX
ffo_held:
    xor cx, cx
    cmp byte [ffs_state], FFST_PLAY
    je .last
    inc cx
    cmp byte [ffs_state], FFST_CARRY
    jne .r
    dec cx
    cmp word [ffs_clip], 0
    je .last
    mov cl, 2
.r:
    ret
.last:                          ; (A CLIP THAT IS OVER HAS ITS LAST PICTURE STAND, whatever the ball does by
    cmp byte [ffe_clip], 0FFh   ; then: the display asks ffow_clipq, and that says for how long)
    je .r
    test byte [ffe_k + FFK_FLAGS], FFKF_PRE
    jz .r
    inc cx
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
%ifdef FFT_VGA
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
%else
    ret
%endif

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
.hit:
%ifndef FFT_VGA
    call ffox_strike
%endif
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

; ffo_vnew - FFTH_NEWGAME: its clocks. Clobbers all but DS
ffo_vnew:
    push ds
    pop es
    xor ax, ax
    mov di, ffo_v0
    mov cx, (ffo_v1 - ffo_v0) / 2
    rep stosw
    mov ax, [ffs_t]
    mov [ffo_was], ax
%ifdef FFT_VGA
    jmp ffov_new
%else
    ret
%endif

; -----------------------------------------------------------------------------
; ffo_props - FFTH_PROPS: an image. The flippers that are not there, the two pairs that take
; turns, and the colours. Clobbers all but DS
; -----------------------------------------------------------------------------
ffo_props:
..@ffo_t_props0:
    call fin_show
%ifdef FFT_VGA
    call turn_image
%endif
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
%ifndef FFT_VGA
    jmp ffox_props              ; (a CGA's and a Hercules's way: ffocx.inc)
%else
    mov ah, FFPL_SAME
    cmp byte [ffe_field], 0     ; (the frame's second image, at every refresh)
    jne .tell
    call ffov_image
    xor ax, ax
    cmp [ffov_tell], al         ; (AH = 0: the lamps, the light, or all of it)
    jne .tell
    cmp [ffo_pl + FFPL_MASK], ax
    mov ah, FFPL_SAME
    je .tell
    mov ah, FFPL_SOME
.tell:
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
    cmp byte [ffe_field], 0
    jne .drawn
    call ffov_drawn
.drawn:
    cmp byte [ffs_state], FFST_CARRY ; THE BALL GONE FLAT is there in its place, from the image it is in on
    jne .round
    cmp byte [ffs_path], FFOP_FLAT
    jne .round
    cmp byte [ffov_pic + FFOV_SPUFF], FFOVP_PUFF + FFOG_PUFF_FLAT
    je .flat
    cmp byte [ffo_flat], 0      ; (and not the round one again while a flipper has it out of the way)
    je .round
.flat:
    mov byte [ffo_flat], 1
    mov byte [ffe_hide], 1
    jmp short .said
.round:
    mov byte [ffo_flat], 0
.said:
..@ffo_t_props1:
    ret
%endif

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

%ifndef FFT_VGA
; ffo_mood - AL = a CGA's pair of registers, scards.py SETS: day, a SUNDAY SET, HANG EIGHT's two beats,
; the deep. A wave has none: its light was the sea's own colour, and under water that is all of the
; glass (FLIPPER-SPEC 126.15). Clobbers AH
ffo_mood:
    mov al, 4                   ; (the game over: while the sun sets, and then as it was)
    cmp byte [ffs_state], FFST_OVER
    jne .on
    cmp byte [ffe_clip], 0FFh
    jne .r
.on:
    call ffo_look
    cmp al, FFOK_DEEP
    mov al, 4
    je .r
    cmp word [ffs_hang_t], 0
    je .ns
    mov al, 2                   ; HIS BEAT is by the steps themselves, 32 of them each: a clock that is
    test byte [ffs_t], 32       ; looked at now and then made of two tenths what it liked
    jz .r
    inc ax
    ret
.ns:
    mov al, 1
    cmp word [ffs_sun_t], 0
    jne .r
    dec ax
.r:
    ret
.here:                          ; (over 0 and no more than HERE since it came)
    mov ax, [ffs_wave + bx]
    sub ax, [ffq + FFQ_COME]
    dec ax
    cmp ax, [ffq + FFQ_HERE]
    ret
%endif

%ifdef FFT_VGA
; -----------------------------------------------------------------------------
; ffov_wave - A WAVE'S PICTURES, on a VGA (ffocv.inc asks): the sea has them from the horizon on, the
; current and the light under it from 0.15 s before it is here; the one that set out first before the
; other, and a splash's light under both. [ffo_wseen] = whose round stands back for them: a bit each,
; sea, current, under. -> AX = the steps to the next. Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_wave:
    mov byte [ffo_wseen], 0
    mov byte [ffo_wnext], 28    ; (none: a look now and then)
    xor si, si
    mov ax, [ffs_wave]
    cmp ax, [ffs_wave + 2]
    jae .w0
    mov si, 2
.w0:
    call .wave
    xor si, 2
    call .wave
    mov ax, [ffo_tm + 2 * FFOT_T_SPLASH]
    dec ax
    js .dry
    cmp word [ffoc_at + 2], FFOC_SEA
    jne .dry
    div byte [ffq + FFQ_TENTH]
    inc ah
    call .soon
    mov dl, 2 * FFON_WAVE + FFON_SPLASH - 1
    sub dl, al
    call .water
.dry:
    mov al, [ffo_wnext]
    xor ah, ah
    ret
.soon:                          ; (AH steps to another picture)
    cmp ah, [ffo_wnext]
    jae .wr
    mov [ffo_wnext], ah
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
    neg ah
    add ah, [ffq + FFQ_TENTH]
    call .soon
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
    jmp ffov_set
.wr:
    ret

; ffo_pit - WHAT SLEEPS: shut, an eye open, half up, awake. Clobbers AX, BX
ffo_pit:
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
    mov bx, FFOS_EYE
    jmp ffov_set
%endif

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
%ifdef FFT_VGA
ffo_flat:   db 0                ; the ball is flat, and was seen to be
%endif
ffo_v1:
ffo_was:    dw 0                ; the model's clock as it was last seen
ffo_age:    db 0                ; (the small cards': images since the lamps)
ffo_wseen:  db 0                ; ffov_wave's
ffo_wnext:  db 0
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
