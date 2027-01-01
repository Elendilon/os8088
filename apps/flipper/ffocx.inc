; =============================================================================
; os8088 - apps/flipper/ffocx.inc - EIGHT WAYS' CAST ON A CGA AND A HERCULES (FLIPPER-SPEC
; 124.4): ffocc.inc says who looks how and what goes about where, and this has the small
; cards' pictures show it. Its boxes and pictures are tools/ffsurfc.py's (FFXB_*, FFXK_*).
;
; SPEED COMES FIRST. What is felt is the flip with the ball on it, so (FLIPPER-SPEC 124.6)
;   - FROM A FLIPPER'S MOVE OR A STRIKE TO A THIRD OF A SECOND BEHIND IT NOTHING of this is done,
;     not the rule either: a reaction begins when that is past. (A thing on a flipper that moves
;     is away till then: ffloose.inc ffv_lagain.) Nor in an image that ran long, or whose view runs
;   - in the others, by turns, and only when the image HAS THE TIME (ffox_time): in one of three the
;     rule, his face and the boxes; in the others A MOVE OF ONE loose thing
;   - boxes wait in the engine's queue for what an image has over (ffe_due), and that queue stands
;     still through the busy ones
;   - gulls and diver are STAMPS (FLIPPER-SPEC 126.14): flat ground round them, no mask, no cell. A gull
;     is at one of twelve places where the sky is flat
;   - a thing that lies on a box or a thing that changed is laid again as it is, and has its cell made
;     in its own next turn (ffox_shown)
; What is out of the view is told as it comes and costs a flag; a loose thing there is away.
; =============================================================================
FFOX_QUIET  equ 2               ; images: the one with the stroke, and what it leaves behind its flip
FFOX_MOST   equ 20              ; images running that had not the time, before one thing goes all the same
FFOX_STAYS  equ 5               ; askings his small head stays under the board, once it is there
FFOX_LAMPS  equ 2               ; askings of the rule to a look at the lamps and the mood
FFOX_FAR    equ 9               ; card lines the view goes an image, and it runs
FFOX_BESIDE equ 24              ; what is told so near the view is seen in it, or may be...
FFOX_TALL   equ 22              ; half of a thing's height, card lines, and to spare
FFOX_GTALL  equ 14              ; ...a gull's
; ...and THE DIVER'S, as it is, with the highest line he is drawn at: there he is below the two flippers
; by the board, whatever they do (FLIPPER-SPEC 126.15; tools/ffsurfc.py lane() holds these to the art)
FFOX_DTALL  equ 12
FFOX_DTOP   equ 378
FFOX_DTALLH equ 18
FFOX_DTOPH  equ 590
FFOX_DMOST  equ 2               ; as FFOX_MOST, for him when he is missed: with half of a move's time...
FFOX_DLATE  equ 6               ; ...and with none
FFOX_DSEEN  equ 3               ; lines of him that are worth his while
FFOX_REACH  equ 100             ; card lines from a flipper's box in which the ball is near it
FFOX_HELD   equ 120             ; ...and one that is there beside it is left till it is so far away:
                                ; the engine keeps rows ahead beside the view, and what is told
                                ; there throws them away (124.6)
; what an image must have left for each, PIT counts of four clocks: itself, and what is behind it
; (the ball composed, the rows ahead)
FFOX_RULE   equ 12000           ; the rule and the boxes, a CGA; a Hercules has a third more
FFOX_DISP   equ 9000            ; (what a display that is being drawn takes, behind this)
FFOX_MOVE   equ 11500           ; a loose thing's move: 15 to 24 thousand clocks a stamp's
FFOX_MOVEH  equ 9000            ; ...on a Hercules, by its own count (ffox_time)

; ffox_init - a launch: nothing loose is there. Clobbers AX, CX, DI, ES
ffox_init:
    push ds
    pop es
    mov di, ffox_lp
    mov cx, FFOG_N
    mov ax, 0FFh
    rep stosw
    mov di, ffox_ps             ; (the plate has the first pose of each)
    mov cx, FFOX_N / 2
    xor ax, ax
    rep stosw
    mov [ffox_wait], al
    mov [ffox_fc], al
    mov [ffox_sp], al
    ret

; -----------------------------------------------------------------------------
; ffox_props - every image: the rest of ffo_props, on these cards. Clobbers all but DS
; -----------------------------------------------------------------------------
ffox_props:
    push ds
    pop es
    cmp word [ffox_lp + 2 * FFOG_PUFF], FFXK_FLAT
    jne .round
    cmp byte [ffs_state], FFST_CARRY
    jne .round
    mov byte [ffe_hide], 1      ; THE BALL GONE FLAT is there in its place, in every image
.round:
    cmp byte [ffe_field], 0     ; (the frame's second image, at every refresh)
    je .first
    ret
.first:
    call ffo_mood               ; A CGA's two registers, by the mood (surf/cards/CARDS.md): COLOURS NEVER
    cmp al, [ffo_mooded]        ; WAIT, a flip or not; two OUTs behind the sync. A Hercules's module does
    je .moody                   ; nothing with it
    mov [ffo_mooded], al
    mov ah, FFV_CSET
    FFE_VCALL FFV_POSE
    push ds
    pop es
.moody:
    mov al, [ffs_keys]          ; A SHIFT THAT HAS GONE DOWN, or up: its flippers are to move in
    mov ah, al                  ; this very image
    xchg al, [ffox_keys]
    xor al, ah
    and al, FFI_LEFT | FFI_RIGHT
    jz .none
    mov cl, 0FFh                ; (what is on one of that side's goes first: before the
    cmp al, FFI_LEFT | FFI_RIGHT ; flipper has moved it is the plate back and no more. CH = those
    je .left                    ; that have one, which ffox_loose knows)
    mov cl, 55h
    test al, FFI_LEFT
    jnz .left
    shl cl, 1
.left:
    xor ch, ch
    mov bx, FFOG_N - 1
.on:
    or ch, [ffox_on + bx]
    dec bx
    jns .on
    and ch, cl
    push ax
    mov ax, FFV_LOOSE << 8 | 0FDh
    FFE_VCALL FFV_POSE
    push ds
    pop es
    pop ax
.none:
    or al, [ffe_posed]
    or al, [ffox_struck]        ; (ffox_strike: this image's steps had one)
    jz .q
    mov byte [ffox_struck], 0
    mov byte [ffox_quiet], FFOX_QUIET
    jmp short .busy
.q:
    mov al, [ffox_quiet]
    sub al, 1
    adc al, 0
    mov [ffox_quiet], al
    or al, [ffe_long]
    mov dx, [ffe_cam]
    sub dx, [ffe_shown]
    jns .d
    neg dx
.d:
    mov [ffox_dv], dl
    cmp dx, FFOX_FAR
    jb .near
    inc ax
.near:
    or al, al
    jz .calm
.busy:
.hold:
    mov byte [ffe_wcn], 0       ; (nor is one that waits committed)
    ret
.calm:
    call ffox_time
    cmp byte [ffs_state], FFST_CARRY ; WHAT GOES WITH A BALL THAT IS CARRIED goes in every image
    jne .loose                  ; there is time in: nobody can strike it
    cmp dx, FFOX_MOVE / 2
    jb .hold
    call ffox_ask
    mov byte [ffox_slot], FFOG_PUFF - 1
    call ffox_loose.next
    jmp .boxes
.loose:
    dec byte [ffox_odd]
    js .rule
    push dx
    call ffox_missed            ; THE DIVER, WHO IS NOT THERE AND SHOULD BE, is the next, before any gull;
    pop dx
    mov al, FFOX_MOST           ; and he waits less
    jnc .most
    mov byte [ffox_slot], FFOG_DIVER - 1
    cmp byte [ffox_wait], FFOX_DLATE
    jae .go                     ; (whatever the time)
    mov al, FFOX_DMOST
.most:
    mov [ffox_lim], al
    cmp dx, FFOX_MOVEH
    jb .few
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    je .go
    cmp dx, FFOX_MOVE
    jae .go
.few:
    inc byte [ffox_wait]
    mov al, [ffox_wait]
    cmp al, [ffox_lim]
    jb .hold
    cmp dx, FFOX_MOVE / 2
    jb .hold
.go:
    mov byte [ffox_wait], 0
    call ffox_shown
    call ffox_loose
    jmp .queue
.rule:
    mov byte [ffox_odd], 0      ; (not in this one, and it is the next's again)
    cmp dx, FFOX_RULE
    jb .hold
    mov byte [ffox_odd], 2
..@ffox_t_cast0:
    call ffox_ask
    inc byte [ffo_age]
    cmp byte [ffo_age], FFOX_LAMPS
    jb .face
    mov byte [ffo_age], 0
    call ffo_clock
    call ffo_lamps
.face:
    push ds
    pop es
    call ffox_face
    jc .queue
.boxes:
    push ds
    pop es
    call ffox_boxes
.queue:
    call ffe_queue
    mov ax, [ffe_cam]           ; NO BOX GOES IN THE SPARE TIME OF A VIEW THAT MOVES
    cmp ax, [ffe_shown]         ; (FLIPPER-SPEC 114.7)
    je .r
    mov byte [ffe_wcn], 0
.r:
..@ffox_t_cast1:
    ret

; ffox_ask - the rule (and what it says of the loose things, for the test build's host)
%ifdef FF_TEST
ffox_ask:
    call ffo_cast
    jmp ffo_tgoes
%else
ffox_ask equ ffo_cast
%endif

; ffox_time - DX = what this image has left, PIT counts to its sync, as a CGA's would be: a
; Hercules's work is a third more. Clobbers AX, CX
ffox_time:
    call ffe_wnow
    mov dx, 0
    jc .r
    mov dx, [ffe_k + FFK_REFP]
    test byte [ffe_set], FFS_RATE2
    jnz .one                    ; (at every refresh the frame's second image has time of its own)
    shl dx, 1
.one:
    mov ch, [ffox_dv]           ; (the rows of a view that moves: 512 a line. DV is under FFOX_FAR)
    xor cl, cl
    shl ch, 1
    add ax, cx
    cmp word [ffe_clipq], 0FFFFh ; (a clip to begin, or a page that is being drawn)
    jne .disp
    cmp byte [ffg_st], FFG_LIVE
    je .sub
.disp:
    cmp byte [ffs_state], FFST_PLAY ; (with the ball in somebody's keeping nobody can flip: a clip
    jne .held                   ; is seconds long, and the birds stood still through it)
    add ax, FFOX_DISP - FFOX_DISP / 4
.held:
    add ax, FFOX_DISP / 4
.sub:
    sub dx, ax
    jae .left
    xor dx, dx
.left:
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .r
    mov ax, dx
    shr ax, 1
    shr ax, 1
    sub dx, ax
.r:
    ret

; ffox_shown - what was put away for a flipper, or lies on one that moved, is asked for again
ffox_shown:
    mov ax, FFV_LOOSE << 8 | 0FEh
    FFE_VCALL FFV_POSE
    mov di, ffox_lp
.s:
    shr al, 1
    jnc .n
    mov word [di], 0FEh         ; (it is not what it will be asked to be)
.n:
    inc di
    inc di
    or al, al
    jnz .s
    push ds
    pop es
    ret

; ffox_strike - an event that strikes the ball (ffocp.inc ffo_strikes)
ffox_strike:
    mov byte [ffox_struck], 1
    ret

; ffox_face - his two eyes and his mouth, by one word: told together. CF = 1: they were
ffox_face:
    mov bl, [ffo_ps + FFOX_FACE]
    cmp bl, FFOX_FACE_NONE      ; HIS FACE STAYS as it is while his small head hangs under the
    je .same                    ; board, as it does on a VGA: nobody sees him without his eyes
    cmp bl, FFOX_FACE_GRIN      ; ONE WHO ONLY LOOKS winks when the diver is met, and blinks
    jae .feels
    cmp word [ffo_tm + 2 * FFOT_T_DIVER], 0
    je .open
    mov bl, FFOX_WINK
    jmp short .feels
.open:
    mov al, [ffo_n + FFON_SEVEN]
    sub al, FFOX_BLINKS
    cmp al, 2
    jae .feels
    mov bl, FFOX_BLINK
.feels:
    cmp bl, [ffox_fc]
    je .same
    push bx                     ; (where the ball is, out of the view, is not told him: ffox_due)
    mov di, FFXB_EYE_L
    call ffe_inview
    pop bx
    jnc .same
    mov [ffox_fc], bl
    xor bh, bh
    mov si, bx
    mov al, [ffox_eyes + si]
    mov di, FFXB_EYE_L
    call ffox_set
    mov al, [ffox_eyes + si]
    cmp si, FFOX_WINK
    jne .two
    mov al, 2                   ; (his right one looks on)
.two:
    mov di, FFXB_EYE_R
    call ffox_set
    mov al, [ffox_mouths + si]
    mov di, FFXB_MOUTH
    call ffox_set
    stc
    ret
.same:
    clc
    ret

; ffox_set - sprite DI in pose AL, in this image. Keeps SI
ffox_set:
    push si
    xor ah, ah
    mov [ffe_ptru + di], al
    mov bx, di
    shl bx, 1
    call ffe_setpose
    pop si
    ret

; ffox_due - ...in pose AL when there is time. Keeps SI
ffox_due:
    cmp al, [ffe_ptru + di]
    je .r
    push si
    xor ah, ah
    cmp byte [ffox_amb], 0      ; WHAT TURNS BY ITSELF, AND THE LAMPS, out of the view are not told:
    je .tell                    ; the rows held beside it would be thrown away for them. Their next
    push ax                     ; turn is a third of a second off
    call ffe_inview             ; (CX, DX: its first line and the one past its last)
    pop ax
    jnc .s
    cmp cx, [ffe_cam]           ; (and all of it: one across the view's edge does the same)
    jb .s
    mov bx, [ffe_l + FFL_DESC]
    mov bx, [bx + FFP_VIEW]
    add bx, [ffe_cam]
    cmp dx, bx
    ja .s
.tell:
    call ffe_due
.s:
    pop si
.r:
    ret

; -----------------------------------------------------------------------------
; ffox_boxes - the rest of the cast when a word of it has changed, and a quarter of what
; goes by the clock and the state. Clobbers all but DS
; -----------------------------------------------------------------------------
ffox_boxes:
    mov byte [ffox_amb], 0
    mov si, ffo_ps
    mov di, ffox_ps
    mov cx, FFOX_N
    repe cmpsb
    je .same
    mov si, ffo_ps
    mov di, ffox_ps
    mov cx, FFOX_N
    rep movsb
    mov al, 4                   ; the boy
    mov bl, [ffo_ps + FFOX_BOY]
    xor bh, bh
    or bl, bl
    jnz .boy
    test byte [ffo_ps + FFOX_FED], 2
%if FFOX_FED_PELICAN != 1 || FFOX_FED_BOY != 2
 %error "ffox_boxes: who has been fed is a bit each, he the first"
%endif
    jnz .boy1
.boy:
    mov al, bl
.boy1:
    mov di, FFXB_BOY
    call ffox_due
    mov bl, [ffo_ps + FFOX_CLAM]
    xor bh, bh
    mov al, [ffox_clams + bx]
    mov di, FFXB_CLAM
    cmp al, 4                   ; (on its way shut it is half shut, an image)
    jne .clam
    cmp byte [ffe_ptru + FFXB_CLAM], 3
    jae .clam
    dec ax
    mov byte [ffox_ps + FFOX_CLAM], 0FFh
.clam:
    call ffox_due
    mov si, ffox_map            ; and those a word says whole
.b:
    lodsw                       ; AL = a sprite, AH = its word
    or al, al
    jz .same
    mov bl, ah
    xor bh, bh
    mov cl, [ffo_ps + bx]
    xor ch, ch
    xor ah, ah
    xchg ax, di
    lodsw
    xchg ax, bx                 ; BX = its poses, by the word's
    add bx, cx
    mov al, [bx]
    call ffox_due
    jmp short .b
.same:
    mov al, 7                   ; the pelican: fed, when nothing else is with him; and he blinks
    mov bl, [ffo_ps + FFOX_PELICAN]
    xor bh, bh
    or bl, bl
    jnz .pel
    test byte [ffo_ps + FFOX_FED], 1
    jnz .pel1
    mov al, [ffo_n + FFON_NOD]
    sub al, FFOX_BLINKS
    cmp al, 2
    mov al, 1
    jb .pel1
.pel:
    mov al, [ffox_pelicans + bx]
.pel1:
    mov di, FFXB_PELICAN
    call ffox_due
    call ffox_fish
    call ffox_spout
    call ffox_head
    mov bl, [ffox_turn]
    inc byte [ffox_turn]
    and bx, byte 3
    shl bx, 1
    mov byte [ffox_amb], 1
    jmp [ffox_turns + bx]       ; STKBALANCE-OK: one of the four below

; ffox_fish - THE SHOAL, out from behind the rock at its side and back (its slot among the loose
; things has nothing). Clobbers all but DS
ffox_fish:
    xor dx, dx                  ; DL = the left's pose, DH the right's
    mov ax, [ffs_shk]
    or ax, ax
    jz .put
    mov bx, [ffq + FFQ_STAY]    ; how far it is from either end of its stay
    sub bx, ax
    cmp bx, ax
    jae .q
    mov ax, bx
.q:
    mov bx, [ffq + FFQ_REACH]
    shr bx, 1
    inc dx                      ; half of them...
    cmp ax, bx
    jb .side
    mov dl, [ffo_ten]           ; ...all, that close up and open
    shr dl, 1
    shr dl, 1
    and dx, byte 1
    inc dx
    inc dx
.side:
    cmp byte [ffs_shd], 0
    je .put
    xchg dl, dh
.put:
    push dx
    mov al, dl
    mov di, FFXB_SHOAL_L
    call ffox_due
    pop ax
    mov al, ah
    mov di, FFXB_SHOAL_R
    jmp ffox_due

; ffox_spout - THE WHALE'S: a dome while he has the ball and draws his breath; as it goes the fountain,
; then drops. By where the ball is, and not by the event's clock, which is over before the clip of it
; is. Clobbers all but DS
FFOX_JETS   equ 7               ; tenths that the fountain stands...
FFOX_DROPS  equ 11              ; ...and that the drops are gone
ffox_spout:
    call ffox_has
    jne .on
    mov byte [ffox_sp], 0FFh
.dome:
    mov al, 1
    jmp short .put
.on:
    mov al, [ffo_ten]
    cmp byte [ffox_sp], 0
    je .stir
    jns .runs
    mov byte [ffox_sp], 1
    mov [ffox_sp0], al
.runs:
    sub al, [ffox_sp0]
    cmp al, FFOX_DROPS
    jae .none
    cmp al, FFOX_JETS
    mov al, 2
    jb .put
    inc ax
    jmp short .put
.none:
    mov byte [ffox_sp], 0
.stir:
    cmp word [ffo_stirt], 0
    jne .dome
    xor al, al
.put:
    mov di, FFXB_SPOUT
    jmp ffox_due
; ZF = 1: the whale has the ball
ffox_has:
    cmp byte [ffs_state], FFST_HOLD
    jne .r
    cmp byte [ffs_hold], FFOH_SPOUT
.r:
    ret

; ffox_head - his small head under the board: IT COMES ONLY WHILE THE RULE HAS IT ON ITS WAY DOWN
; (a turn that had no time may have been put off till he goes back), and once there it stays FFOX_STAYS
; askings, half a second. Clobbers all but SI, DS
ffox_head:
    cmp byte [ffox_held], FFOX_STAYS
    adc byte [ffox_held], 0
    mov bl, [ffo_ps + FFOX_PEEK]
    xor bh, bh
    mov al, [ffox_peeks + bx]
    mov di, FFXB_PEEK
    cmp byte [ffe_ptru + di], 0
    jne .there
    or al, al
    jz .r
    cmp byte [ffo_back], 0
    jne .r
    mov byte [ffox_held], 0
    jmp short .due
.there:
    or al, al
    jnz .due
    cmp byte [ffox_held], FFOX_STAYS
    jb .r
.due:
    jmp ffox_due
.r:
    ret

; AL's low CX bits, a lamp each from sprite DI on: pose BL when it is lit, BL ^ 1 when not
ffox_lamps:
    push ax
    shr al, 1
    mov al, 0
    adc al, 0
    xor al, bl
    push bx
    push cx
    call ffox_due
    pop cx
    pop bx
    pop ax
    shr al, 1
    inc di
    loop ffox_lamps
    ret

ffox_fins:                      ; the fins that are won; the push
    mov al, [ffo_lm + FFOM_FINS]
    mov di, FFXB_FINLAMP0
    mov cx, 6
    xor bl, bl
    call ffox_lamps
    xor al, al
    cmp word [ffs_push_t], 1
    adc al, 0
    mov di, FFXB_PUSH
    jmp ffox_due

ffox_air:                       ; the breath: the plate has it lit
    mov al, [ffo_lm + FFOM_AIR]
    mov di, FFXB_BREATH0
    mov cx, 8
    mov bl, 1
    call ffox_lamps
    mov bl, [ffo_ten]           ; his legs, that swing
    mov cl, 3
    shr bl, cl
    and bl, 1
    mov al, [ffo_ps + FFOX_BOYFIN]
    shl al, 1
    add al, bl
    mov di, FFXB_LEGS
    jmp ffox_due

ffox_sea:                       ; the gulls' lamps; THE WAVES
    mov al, [ffo_lm + FFOM_GULLS]
    mov di, FFXB_GULL0
    mov cx, 3
    xor bl, bl
    call ffox_lamps
    xor bx, bx                  ; how far the one that comes has come: thirds
    mov ax, [ffs_wave]
    call .far
    mov cl, al
    mov ax, [ffs_wave + 2]
    call .far
    cmp al, cl
    jae .sw
    mov al, cl
.sw:
    mov di, FFXB_SWELL
    call ffox_due
    xor bx, bx                  ; ...and one that is here has the waterline white
    call ffo_mood.here
    jbe .white
    mov bl, 2
    call ffo_mood.here
    jbe .white
    mov bl, [ffo_ten]           ; (it drifts: a pose in 0.8 s)
    mov cl, 3
    shr bl, cl
    and bl, 1
    mov al, bl
    mov ah, 0
    jmp short .line
.white:
    mov ax, 0102h
.line:                          ; AL for the two at the sides, AH for the middle one
    push ax
    mov di, FFXB_SURF_L
    call ffox_due
    pop ax
    push ax
    mov di, FFXB_SURF_R
    call ffox_due
    pop ax
    mov al, ah
    mov di, FFXB_SURF_M
    jmp ffox_due
.far:                           ; AX = its steps -> AL = 0 none, 1 to 3
    or ax, ax
    jz .f0
    cmp ax, [ffq + FFQ_COME]
    jae .f0
    mov dx, 3
    mul dx
    div word [ffq + FFQ_COME]
    inc ax
    ret
.f0:
    xor al, al
    ret

ffox_sky:                       ; the sun; the bulbs of a mode; what sleeps in the wreck; the crab
    mov al, [ffo_ten]
    shr al, 1
    shr al, 1
    and al, 1
    mov di, FFXB_SUN
    call ffox_due
    xor al, al
    mov bx, [ffs_hang_t]
    or bx, [ffs_sun_t]
    jz .bl
    mov al, [ffo_ten]
    and al, 1
.bl:
    push ax
    mov di, FFXB_BULBS_TOP
    call ffox_due
    pop ax
    mov di, FFXB_BULBS_FOOT
    call ffox_due
    mov al, 2                   ; shut, half, awake
    cmp byte [ffox_sp], 0
    jne .eye
    dec ax
    cmp word [ffo_stirt], 0
    jne .eye
    cmp word [ffs_whale], 1
    ja .eye
    dec ax
.eye:
    mov di, FFXB_EYE
    call ffox_due
    xor al, al                  ; the ball at the crab's edge
    cmp word [ffs_x + 1], 262   ; (its whole units)
    jl .cr
    mov dx, [ffe_bcy]
    mov bx, [ffe_l + FFL_FLIP]
    sub dx, [bx + FFJ_FLIP + FFXB_CRAB * FFJF_SIZE + FFJF_Y]
    add dx, 24
    cmp dx, 60
    ja .cr
    inc ax
.cr:
    mov di, FFXB_CRAB
    jmp ffox_due

; -----------------------------------------------------------------------------
; ffox_loose - ONE MOVE OF ONE THING: from the slot after the last that moved, the first
; whose picture or place is not what was told, three asked at the most. Clobbers all but DS
; -----------------------------------------------------------------------------
ffox_loose:
    mov cx, 3
.s:
    push cx
    call .next
    pop cx
    jc .r
    loop .s
.r:
    ret
.next:                          ; the next slot's. CF = 1: it was told
    mov al, [ffox_slot]
    inc al
    cmp al, FFOG_N
    jb .n
    xor al, al
.n:
    mov [ffox_slot], al
    call ffo_goes
    mov bl, [ffox_slot]
    xor bh, bh
    mov di, bx
    shl di, 1
    cmp al, 0FFh
    je .away
    cmp bl, FFOG_DIVER
    jae .else
    call ffox_perch
    jmp short .has
.else:
    mov bl, [ffox_kinds + bx]   ; the picture's number here
    add bl, al
    mov al, [ffox_pics + bx]
    cmp al, 0FFh
    je .away
    call ffox_line
    mov si, dx                  ; SI = its line, DX = the picture
    xor ah, ah
    xchg ax, dx
    add cx, byte 2              ; (a whole byte: four pixels)
    and cl, 0FCh
    cmp byte [ffox_slot], FFOG_DIVER
    jne .has
    call ffox_lane
    jnc .off
    mov byte [ffox_met], 0      ; (NO FLIPPER IS EVER OVER HIM: he went whenever the ball was near one of
    jmp short .shows            ; the two over his lane, which was half of the time)
.has:
    mov ax, cx                  ; (NOT CLIPPED ON THESE CARDS: one that is partly off the
    sub ax, 12                  ; table's side is not there yet - a picture is 24 across, what
    cmp ax, 320 - 24            ; goes with the ball 32)
    ja .gone
    cmp byte [ffox_slot], FFOG_PUFF
    jne .in
    sub ax, 4
    cmp ax, 320 - 32
    ja .gone
.in:
    mov ax, -FFOX_GTALL
    cmp byte [ffox_slot], FFOG_DIVER
    jb .edge
    mov ax, -FFOX_TALL          ; (ALL OF IT: one across the view's edge threw away every row the
.edge:                          ; engine held beyond it, with each of its moves)
    call .near
    jnc .off
    call .fins
    jc .gone                    ; (BEHIND A FLIPPER THE BALL IS NEAR: a stroke of it then finds
.shows:                         ; nothing to put away)
    cmp dx, [ffox_lp + di]
    jne .tell
    cmp cx, [ffox_lx + di]
    jne .tell
    cmp byte [ffox_slot], FFOG_DIVER ; (he goes up or down with a kick or a move, not for a line)
    je .not
    cmp si, [ffox_ll + di]
    je .not
.tell:
    mov bl, [ffox_slot]
    xor bh, bh
    mov al, [ffox_met]
    cmp dx, 0FFh
    jne .met
    xor al, al
.met:
    mov [ffox_on + bx], al
    mov [ffox_lp + di], dx
    mov [ffox_lx + di], cx
    mov [ffox_ll + di], si
    mov ax, FFV_LOOSE << 8
    mov al, [ffox_slot]
    FFE_VCALL FFV_POSE
    push ds
    pop es
    stc
    ret
.away:
    cmp word [ffox_lp + di], 0FEh
    jae .gone
    mov si, [ffox_ll + di]      ; (what is no more, beside the view: as below)
.off:                           ; IT IS OUT OF THE VIEW. Where the glass has it is in it: gone. Beside
    push si                     ; it: that can wait
    mov si, [ffox_ll + di]
    mov ax, FFOX_BESIDE
    call .near
    jc .off1
    mov ax, FFOX_HELD
    call .near
    cmc
.off1:
    pop si
    jnc .not
.gone:
    mov dx, 0FFh
    cmp dx, [ffox_lp + di]
    jne .tell
.not:
    clc
    ret
.fins:                          ; [ffox_met] = the flippers that a thing at CX, line SI is over, a
    push cx                     ; bit each; CF = 1: the ball is near one of them. Clobbers AX, BX
    push dx
    push bp
    shr cx, 1
    shr cx, 1
    mov bx, [ffe_l + FFL_FLIP]
    add bx, FFJ_FLIP
    mov ah, [fin_on]
    mov dx, 1                   ; DL = its bit, DH = those it is over
    xor bp, bp
.fs:
    test ah, dl
    jz .fn
    mov al, cl                  ; (24 pixels across, six bytes)
    add al, 3
    cmp al, [bx + FFJF_X]
    jbe .fn
    sub al, 6
    sub al, [bx + FFJF_X]
    jc .fx
    cmp al, [bx + FFJF_W]
    jae .fn
.fx:
    push ax
    mov ax, si
    sub ax, [bx + FFJF_Y]
    add ax, FFOX_TALL
    push dx
    mov dx, [bx + FFJF_H]
    add dx, 2 * FFOX_TALL
    cmp ax, dx
    pop dx
    jae .fy
    or dh, dl
    mov ax, [ffe_bcy]
    sub ax, [bx + FFJF_Y]
    add ax, FFOX_REACH
    cmp ax, 2 * FFOX_REACH + 48
    jae .fy
    inc bp
.fy:
    pop ax
.fn:
    add bx, FFJF_SIZE
    shl dl, 1
    jnz .fs
    mov [ffox_met], dh
    cmp bp, 1
    cmc
    pop bp
    pop dx
    pop cx
    ret
.near:                          ; CF = 1: line SI is within AX lines of the view. Clobbers AX
    push bx
    mov bx, [ffe_l + FFL_DESC]
    mov bx, [bx + FFP_VIEW]
    add bx, ax
    add bx, ax
    add ax, si
    sub ax, [ffe_cam]
    cmp ax, bx
    pop bx
    ret

; ffox_line - DX = a line of the model's -> the card's. Keeps the rest
ffox_line:
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .r
    push ax                     ; (a Hercules has 1.56 lines to one)
    mov ax, 399
    mul dx
    mov al, ah
    mov ah, dl                  ; DX:AX / 256
    xchg ax, dx
    pop ax
.r:
    ret

; ffox_missed - CF = 1: the diver is in the view and the glass has him not. Clobbers all but DS
ffox_missed:
    cmp word [ffox_lp + 2 * FFOG_DIVER], 0FEh
    jb .no
    cmp word [ffe_cam], FFOX_DTOP - 200 - FFOX_DTALL
    jb .no                      ; (a look, for most of the time)
    mov al, FFOG_DIVER
    call ffo_goes
    call ffox_line
    mov si, dx
    jmp short ffox_lane
.no:
    clc
    ret

; ffox_lane - SI = the diver's line, no higher than his lane's top -> CF = 1: some of him is in the view.
; (HE IS CUT AT ITS EDGE as the boxes are: with the ball at the board the view ends in his lane.) Clobbers AX
ffox_lane:
    mov ax, FFOX_DTOP
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .top
    mov ax, FFOX_DTOPH
.top:
    cmp si, ax
    jae .in
    mov si, ax
.in:
    cmp ax, FFOX_DTOPH
    mov ax, FFOX_DTALL - FFOX_DSEEN
    jne ffox_loose.near
    mov ax, FFOX_DTALLH - FFOX_DSEEN
    jmp ffox_loose.near

; ffox_perch - gull BX (AL = its picture, FFOG_GULL_*) at its place of the twelve: a whole byte, a line
; with the sky's tone in step, flat sky round it. DX = its picture's number here, CX = x, SI = the card's
; line. Keeps DI. Clobbers AX, BX
ffox_perch:
    xor ah, ah
    xchg ax, dx
    shl bx, 1
    shl bx, 1
    add bx, [ffs_lap]           ; (each a third of them behind the last)
    cmp bx, byte 12
    jb .n
    sub bx, byte 12
.n:
    shl bx, 1
    shl bx, 1
    mov cl, [ffox_perches + bx]
    cmp dl, FFOG_GULL_THIEF_UP  ; (NO GULL IS A THIEF any more, osim.py THIEVES: one would be a gull)
    jb .g
    sub dl, FFOG_GULL_THIEF_UP
.g:
    shl cl, 1                   ; the pictures that go left are behind those that go right
    jnc .right
    add dx, byte 4
.right:
    xor ch, ch
    shl cx, 1
    mov al, [ffox_perches + bx + 1]
    xor ah, ah
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .cga
    mov ax, [ffox_perches + bx + 2]
.cga:
    mov si, ax
    ret
%if FFXK_GULL != 0
 %error "ffox_perch: a gull's picture is its number"
%endif

ffox_turns: dw ffox_fins, ffox_air, ffox_sea, ffox_sky
; the words' poses as these cards have them: surf/cards/CARDS.md, by FFOX_*'s order. His face
; CALM, LEFT, RIGHT, UP, UPLEFT, UPRIGHT, DOWNLEFT, DOWNRIGHT, GRIN, SOUR, SOURER, BLUSH, FRIGHT, GRIT, DUNK, NONE:
; eyes calm left right up upleft upright downleft downright shut wide cross sour glad, and
; mouths wry smile grin o grit flat
ffox_eyes:  db 0, 1, 2, 3, 4, 5, 6, 7, 12, 11, 11, 3, 9, 10, 8, 0, 8, 8
ffox_mouths: db 0, 0, 0, 0, 1, 1, 0, 0, 2, 5, 5, 2, 3, 4, 3, 0, 0, 2
FFOX_BLINK  equ 16              ; (two that the rule has not)
FFOX_WINK   equ 17
FFOX_BLINKS equ 33              ; the tenth of its round in which who blinks does
ffox_pelicans: db 0, 2, 3, 4, 6, 5 ; idle (blink) puff1 puff2 puff3 throw flinch (fed)
; the gulls' twelve: x of the middle / 4, 80h: it goes left; the CGA's line; the Hercules's. (tools/ffsurfc.py
; holds them to surf/cards/cast.py's)
%macro FFOXP 4
    db (%1) / 4 | %2
    db %3
    dw %4
%endmacro
ffox_perches:
    FFOXP 124, 0, 106, 164
    FFOXP 140, 0, 106, 164
    FFOXP 164, 0, 106, 164
    FFOXP 192, 0, 106, 164
    FFOXP 212, 128, 106, 164
    FFOXP 208, 128, 120, 188
    FFOXP 188, 128, 140, 216
    FFOXP 180, 128, 164, 256
    FFOXP 164, 128, 176, 274
    FFOXP 140, 128, 176, 274
    FFOXP 120, 0, 156, 244
    FFOXP 124, 0, 132, 206
ffox_clams: db 0, 2, 4          ; fin bare pearl half shut
ffox_same:  db 0, 1, 2, 3       ; (as the word has it)
ffox_splats: db 0, 1, 2, 3, 3   ; none land sit run
ffox_peeks: db 0, 1, 2, 3, 3, 1, 2, 4, 4 ; none a b l r
ffox_map:
    db FFXB_PELFIN, FFOX_PELFIN
    dw ffox_same
    db FFXB_MORAY, FFOX_MORAY
    dw ffox_same
    db FFXB_BOATFIN, FFOX_BOAT
    dw ffox_same
    db FFXB_CAR, FFOX_CAR
    dw ffox_same
    db FFXB_SPLAT, FFOX_SPLAT
    dw ffox_splats
    db 0
; the slots' pictures (FFOG_*) as FFXK_*: where each slot's begin, and they
ffox_kinds: db 0, 0, 0, 7, 19, 23, 25
ffox_pics:                      ; (a gull's: ffox_perch. The shoal is a box, and the spout: nothing here)
    db 0, 0, 0, 0, 0, 0, 0
    db FFXK_DIVER, FFXK_DIVER + 1, FFXK_DIVER + 4, FFXK_DIVER + 5, FFXK_DIVER + 8, FFXK_DIVER + 9
    db FFXK_DIVER + 2, FFXK_DIVER + 3, FFXK_DIVER + 6, FFXK_DIVER + 7, FFXK_DIVER + 8, FFXK_DIVER + 9
    db 0FFh, 0FFh, 0FFh, 0FFh
    db FFXK_BOTTLE, FFXK_BOTTLE + 1
    db FFXK_SPRAY, FFXK_SPRAY + 1, FFXK_SPRAY + 1, 0FFh, 0FFh, FFXK_CREST, FFXK_CREST + 1, FFXK_FLAT, FFXK_DROP, 0FFh ; (nor has one a cone)
ffox_wait:  db 0
ffox_lim:   db 0                ; ...and how many images it may be
ffox_fc:    db 0                ; his face as it was last told
ffox_sp:    db 0                ; the spout: 0 none, 0FFh the whale has the ball, 1 it runs...
ffox_sp0:   db 0                ; ...from this tenth on
ffox_held:  db 0                ; askings since his small head came, to FFOX_STAYS
ffox_odd:   db 0
ffox_dv:    db 0                ; card lines the view goes in this image
ffox_met:   db 0                ; .fins'
ffox_on:    times FFOG_N db 0   ; the flippers each thing is over, as it was told
ffox_amb:   db 0                ; ffox_due: what is asked now can wait till it is seen
ffox_quiet: db 0
ffox_struck: db 0
ffox_keys:  db 0                ; the Shifts, as they were an image ago
ffox_turn:  db 0
ffox_slot:  db 0
    align 2, db 0
ffox_ps:    times FFOX_N db 0   ; the words as they were when the boxes were last told
ffox_lp:    times FFOG_N dw 0FFh ; what was told of a slot: its picture, its place
ffox_lx:    times FFOG_N dw 0
ffox_ll:    times FFOG_N dw 0
