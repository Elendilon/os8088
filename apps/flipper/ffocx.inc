; =============================================================================
; os8088 - apps/flipper/ffocx.inc - EIGHT WAYS' CAST ON A CGA AND A HERCULES (FLIPPER-SPEC
; 123.4): ffocc.inc says who looks how and what goes about where, and this has the small
; cards' pictures show it. Its boxes and pictures are tools/ffsurfc.py's (FFXB_*, FFXK_*).
;
; SPEED COMES FIRST. What is felt is the flip with the ball on it, so
;   - IN A BUSY IMAGE NOTHING IS TOLD: from a flipper's move or a strike to a third of a second
;     behind it (FFOX_QUIET), one that ran long, one whose view runs. When that has gone on for
;     FFOX_MOST images, one thing goes in the first that is not a stroke's own
;   - in a calm one, ONE THING: his face (two eyes and a mouth, which must go together), or a
;     move of one loose thing, each in its turn
;   - the other boxes wait in the engine's queue for time an image has over (ffe_due), and
;     that queue stands still through the busy ones, so none of them is hurried into a stroke
; What is out of the view is told as it comes and costs a flag; a loose thing there is away.
; =============================================================================
FFOX_QUIET  equ 9               ; images: a third of a second, or a little less
FFOX_MOST   equ 20              ; busy images running, before one thing goes all the same
FFOX_FAR    equ 9               ; card lines the view goes an image, and it runs
FFOX_NEAR   equ 56              ; a loose thing is told this many lines from the view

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
    ret

; -----------------------------------------------------------------------------
; ffox_image - every image, behind ffo_cast. Clobbers all but DS
; -----------------------------------------------------------------------------
ffox_image:
    push ds
    pop es
    ; HIS FACE COMES BACK IN WHATEVER IMAGE IT IS: the rule gives it back as the view goes up to
    ; him, before he is in it (ffocc.inc ffoc_under), which is a view that runs - and to wait
    ; for a calm image was a head with no eyes for a while. Out of the view it costs a flag.
    ; The head that hung under the board goes with it
    cmp byte [ffox_ps + FFOX_FACE], FFOX_FACE_NONE
    jne .has
    call ffox_face
    jnc .has
    mov bl, [ffo_ps + FFOX_PEEK]
    xor bh, bh
    mov al, [ffox_peeks + bx]
    mov di, FFXB_PEEK
    call ffox_set
.has:
    cmp byte [ffs_state], FFST_CARRY ; A BALL THAT IS CARRIED cannot be struck, and what goes
    je .carry                   ; with it goes in every image
    mov al, [ffe_posed]
    or al, [ffox_struck]        ; (ffox_strike: this image's steps had one)
    jz .q
    mov byte [ffox_struck], 0
    mov byte [ffox_quiet], FFOX_QUIET
    inc byte [ffox_wait]
    jmp short .hold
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
    cmp dx, FFOX_FAR
    jb .near
    inc ax
.near:
    or al, al
    jz .calm
    inc byte [ffox_wait]
    cmp byte [ffox_wait], FFOX_MOST
    jae .calm
.hold:
    mov byte [ffe_wcn], 0       ; (nor is one that waits committed)
    ret
.carry:
    mov byte [ffox_slot], FFOG_PUFF - 1
    call ffox_loose.next
    cmp word [ffox_lp + 2 * FFOG_PUFF], FFXK_FLAT
    jne .car1
    mov byte [ffe_hide], 1      ; (the ball gone flat is there in its place)
.car1:
    cmp byte [ffe_long], 0
    jne .hold
    jmp short .queue
.calm:
    mov byte [ffox_wait], 0
..@ffox_t_cast0:
    call ffox_face
    jc .queue
    call ffox_loose
.queue:
    call ffox_boxes
    call ffe_queue
    mov ax, [ffe_cam]           ; NO BOX GOES IN THE SPARE TIME OF A VIEW THAT MOVES
    cmp ax, [ffe_shown]         ; (FLIPPER-SPEC 114.7)
    je .r
    mov byte [ffe_wcn], 0
.r:
..@ffox_t_cast1:
    ret

; ffox_strike - an event that strikes the ball (ffocp.inc ffo_strikes)
ffox_strike:
    mov byte [ffox_struck], 1
    ret

; ffox_face - his two eyes and his mouth, by one word: told together. CF = 1: they were
ffox_face:
    mov bl, [ffo_ps + FFOX_FACE]
    cmp bl, [ffox_ps + FFOX_FACE]
    je .same
    mov [ffox_ps + FFOX_FACE], bl
    xor bh, bh
    mov si, bx
    mov al, [ffox_eyes + si]
    mov di, FFXB_EYE_L
    call ffox_set
    mov al, [ffox_eyes + si]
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
    call ffe_due
    pop si
.r:
    ret

; -----------------------------------------------------------------------------
; ffox_boxes - the rest of the cast when a word of it has changed, and a quarter of what
; goes by the clock and the state. Clobbers all but DS
; -----------------------------------------------------------------------------
ffox_boxes:
    mov si, ffo_ps
    mov di, ffox_ps
    mov cx, FFOX_N
    repe cmpsb
    je .same
    mov si, ffo_ps
    mov di, ffox_ps
    mov cx, FFOX_N
    rep movsb
    mov al, 6                   ; the pelican: fed, when nothing else is with him
    mov bl, [ffo_ps + FFOX_PELICAN]
    xor bh, bh
    or bl, bl
    jnz .pel
    test byte [ffo_ps + FFOX_FED], FFOX_FED_PELICAN
    jnz .pel1
.pel:
    mov al, [ffox_pelicans + bx]
.pel1:
    mov di, FFXB_PELICAN
    call ffox_due
    mov al, 4                   ; the boy
    mov bl, [ffo_ps + FFOX_BOY]
    xor bh, bh
    or bl, bl
    jnz .boy
    test byte [ffo_ps + FFOX_FED], FFOX_FED_BOY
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
    mov bl, [ffox_turn]
    inc byte [ffox_turn]
    and bx, byte 3
    shl bx, 1
    jmp [ffox_turns + bx]       ; STKBALANCE-OK: one of the four below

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
    cmp word [ffo_spoutt], 0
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
    mov bl, [ffox_kinds + bx]   ; the picture's number here
    add bl, al
    mov al, [ffox_pics + bx]
    cmp al, 0FFh
    je .away
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .line
    push ax                     ; (a Hercules has 1.56 lines to one)
    mov ax, 399
    mul dx
    mov al, ah
    mov ah, dl                  ; DX:AX / 256
    xchg ax, dx
    pop ax
.line:
    mov si, dx                  ; SI = its line, DX = the picture
    xor ah, ah
    xchg ax, dx
    add cx, byte 2              ; (a whole byte: four pixels)
    and cl, 0FCh
    mov ax, cx                  ; (NOT CLIPPED ON THESE CARDS: one that is partly off the
    sub ax, 16                  ; table's side is not there yet - a picture is 32 across)
    cmp ax, 320 - 32
    ja .gone
    call .near
    jnc .gone
    cmp dx, [ffox_lp + di]
    jne .tell
    cmp cx, [ffox_lx + di]
    jne .tell
    cmp si, [ffox_ll + di]
    je .not
.tell:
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
    xor cx, cx
    xor si, si
.gone:
    mov dx, 0FFh
    cmp dx, [ffox_lp + di]
    jne .tell
.not:
    clc
    ret
.near:                          ; CF = 1: line SI is within FFOX_NEAR of the view
    push bx
    mov bx, [ffe_l + FFL_DESC]
    mov ax, si
    sub ax, [ffe_cam]
    add ax, FFOX_NEAR
    mov bx, [bx + FFP_VIEW]
    add bx, 2 * FFOX_NEAR
    cmp ax, bx
    pop bx
    ret

ffox_turns: dw ffox_fins, ffox_air, ffox_sea, ffox_sky
; the words' poses as these cards have them: surf/cards/CARDS.md, by FFOX_*'s order. His face
; CALM, LEFT, RIGHT, UP, UPLEFT, UPRIGHT, DOWNLEFT, DOWNRIGHT, GRIN, SOUR, SOURER, BLUSH, FRIGHT, GRIT, DUNK, NONE:
; eyes calm left right up upleft upright downleft downright shut wide cross sour glad none, and
; mouths wry smile grin o grit none
ffox_eyes:  db 0, 1, 2, 3, 4, 5, 6, 7, 12, 11, 11, 12, 9, 10, 8, 13
ffox_mouths: db 0, 0, 0, 0, 1, 1, 1, 1, 2, 0, 4, 1, 3, 4, 3, 5
ffox_pelicans: db 0, 1, 2, 3, 5, 4 ; idle puff1 puff2 puff3 throw flinch fed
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
    db FFXB_PEEK, FFOX_PEEK
    dw ffox_peeks
    db 0
; the slots' pictures (FFOG_*) as FFXK_*: where each slot's begin, and they
ffox_kinds: db 0, 0, 0, 7, 19, 23, 25
ffox_pics:
    db FFXK_GULL, FFXK_GULL + 1, FFXK_GULL + 2, FFXK_GULL + 3, FFXK_THIEF, FFXK_THIEF + 1, FFXK_THIEF + 2
    db FFXK_DIVER, FFXK_DIVER + 1, FFXK_DIVER + 4, FFXK_DIVER + 5, FFXK_DIVER + 8, FFXK_DIVER + 9
    db FFXK_DIVER + 2, FFXK_DIVER + 3, FFXK_DIVER + 6, FFXK_DIVER + 7, FFXK_DIVER + 8, FFXK_DIVER + 9
    db FFXK_SHOAL, FFXK_SHOAL + 1, FFXK_SHOAL + 2, FFXK_SHOAL + 3
    db FFXK_BOTTLE, FFXK_BOTTLE + 1
    db FFXK_SPRAY, FFXK_SPRAY + 1, FFXK_SPRAY + 1, FFXK_JET, FFXK_JET + 1, FFXK_CREST, FFXK_CREST + 1, FFXK_FLAT, FFXK_DROP, FFXK_CONE
ffox_wait:  db 0
ffox_quiet: db 0
ffox_struck: db 0
ffox_turn:  db 0
ffox_slot:  db 0
    align 2, db 0
ffox_ps:    times FFOX_N db 0   ; the words as they were when the boxes were last told
ffox_lp:    times FFOG_N dw 0FFh ; what was told of a slot: its picture, its place
ffox_lx:    times FFOG_N dw 0
ffox_ll:    times FFOG_N dw 0
