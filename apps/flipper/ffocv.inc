; =============================================================================
; os8088 - apps/flipper/ffocv.inc - EIGHT WAYS ON A VGA: WHO LOOKS HOW (FLIPPER-SPEC 126). What moves,
; or must answer at once, is COLOUR: the gulls, the pelican, his eyes and his skin are groups by the
; state (FFOS_*), told here, and change whole. What is drawn is ONE THING AN IMAGE, whole: his
; mouth, what goes with the ball, the diver ...(ffloose.inc). Nothing of anybody is ever half done.
;
;   ffov_event  an event: it says who has to change, and wakes those whose time that is
;   ffov_image  once an image. NOTHING IS LOOKED FOR: what goes by a time has a bit in the wheel at it
;               ([ffov_wheel]), and what is wanted drawn has a bit in [ffov_need]. An
;               image with nothing to do pays a word of the wheel for the one and a test for the other
;
; The pictures' numbers are tools/ffsurfcast.py's FIRST, and the places its boxes()'; tools/ffsurf.py
; refuses others. (The small cards' is ffocx.inc, by ffocc.inc's rule.)
; =============================================================================
FFOVP_DIVER equ 0
FFOVP_SHOAL equ 12
FFOVP_LEAD  equ 16              ; the half of a shoal that is out of the rocks, the left's, the
FFOVP_BOTTLE equ 24             ; right's
FFOVP_PUFF  equ 26
FFOVP_FEATHER equ 34
FFOVP_PEEK  equ 37              ; ...and his head under the board
FFOVP_MOUTH equ 45
FFOVP_BOX   equ 52
FFOV_MOUTHX equ 132
FFOV_MOUTHY equ 276
FFOV_SDIVER equ 0               ; the module's slots: FFOG_* from the diver on, ...
FFOV_SSHOAL equ 1
FFOV_SBOTTLE equ 2
FFOV_SPUFF  equ 3
FFOV_SPEEK  equ 4               ; ...his head,
FFOV_SMOUTH equ 5               ; his mouth, which has a cell of its own, and what stands in one place
FFOV_SBOX   equ 6
FFOV_N      equ 7
%if FFOG_DIVER != 3 || FFOG_PUFF - FFOG_DIVER != FFOV_SPUFF
 %error "ffocv.inc: a slot of the module's is one of ffo_goes' and 3 less"
%endif
FFOV_STAYS  equ 18              ; images his head stays under the board, once it is there: half a second
FFOV_EYEY   equ 295             ; units: a ball over this is over his eyes (line 246)
FFOV_BEAT   equ 28              ; steps from one of a swimmer's pictures to his next, a fifth of a second...
FFOV_AHEAD  equ 4               ; ...or so many before that, in an image that has all the time...
FFOV_EASE   equ 60              ; ...PIT counts less that he asks for, for each step he waits...
FFOV_BEATL  equ 36              ; ...and as many more as he waits for an image with the time, and then no longer
%if FFOV_BEATL * FFOV_EASE > 7200
 %error "ffov_draws: the diver asks for less than nothing"
%endif
FFOV_LATEB  equ 12              ; ...who stands, and may
FFOV_LATED  equ 6               ; (...images for the rest of a picture that is begun)
FFOV_POSED  equ 900
FFOV_LOST   equ 4200            ; PIT counts to the sync: AN IMAGE THAT HAS NO MORE when it comes to who is drawn is
                                ; late whatever is done, and stands a refresh longer: it has all that time
FFOV_CALM   equ 100             ; steps with no splash, and the next is one again (what bobs makes one)
FFOV_LATE   equ 2               ; images his mouth waits for one with the time, and then no longer

; --- his mouth, his lids, the pelican's eye, by the pictures' own order (trial.py) ------------------------
FFOVM_WRY   equ 0
FFOVM_SMILE equ 1
FFOVM_GRIN  equ 2
FFOVM_O     equ 3
FFOVM_GRIT  equ 4
FFOVM_PUFF  equ 5
FFOVM_FLAT  equ 6               ; ...what he has for a gull's present
FFOVL_OPEN  equ 0 << 4
FFOVL_SHOCK equ 1 << 4
FFOVL_HALF  equ 2 << 4
FFOVL_SHUT  equ 3 << 4
FFOVE_HALF  equ 0
FFOVE_WIDE  equ 1
FFOVE_SHOCK equ 2
FFOVE_SHUT  equ 3

; --- who is woken by a time ([ffov_next], a word each, in the order of ffov_procs) ------------------------
%assign FFOVW_N 0
%macro FFOVW 1-*
 %rep %0
FFOVW_%1 equ 2 * FFOVW_N
  %assign FFOVW_N FFOVW_N + 1
  %rotate 1
 %endrep
%endmacro
    FFOVW WAVE, SKIN, CURRENT, SEA, UNDER, WING, GAZE, LOOK, PELICAN, FISH
FFOVW_SOON  equ 2 * FFOVW_N     ; (from here on they may wait an image: one of them in an image, and none for
    FFOVW LAMPS, BOX, IDLE      ; three while a flipper is at work or it is long)

; PIT counts to the sync that a piece of work wants, with what comes after it in the image: the
; display's look, the ball composed, the frame's end
FFOV_AFTER  equ 6900
FFOV_DISP   equ 4500            ; ...and as many more while a clip shows or a page is being drawn

; WHEN: THE WHEEL (Bounce Bonanza has its like). A bit for each of them, in one of 32 words: the word
; of the four steps its time is in, or the next ones. An image takes the words of the steps that have gone since
; the last and looks at who has a bit there, and at nobody else; it was all eleven in every image one was due
; in, and one was in two of three. Their times are kept beside ([ffov_next]), for who is asked for earlier than
; he said leaves his bit where it was: it finds that his time is another, and is nothing.
FFOVW_FAR   equ 120             ; steps the wheel goes round in, all but one word: who has longer is asked then
FFOVW_NEVER equ 1000            ; ...and from here up is not at all
%macro FFOV_WAKE 1              ; %1 has its time now. Clobbers AX
    mov ax, [ffs_t]
    mov [ffov_next + FFOVW_%1], ax
    or word [ffov_due], 1 << (FFOVW_%1 / 2)
%endmacro

; ffov_init - every thing as the plate has it, and everybody's time now. ffov_new - a new game: the
; times. Clobbers all but DS
ffov_init:
    push ds
    pop es
    mov di, ffov_pic
    mov cx, FFOV_N
    mov al, 0FFh
    rep stosb
    mov di, ffov_bshow
    mov cx, FFOV_NBOX
    xor al, al
    rep stosb
    mov byte [ffov_need], FFOVD_MOUTH ; (asked for once while nothing lies on it: its cell is filled)
ffov_new:
    push ds
    pop es
    mov di, ffov_next
    mov cx, FFOVW_N
    mov ax, [ffs_t]
    rep stosw
    push ax
    xor ax, ax
    mov cx, 32
    rep stosw                   ; (ffov_wheel)
    mov ax, (1 << FFOVW_N) - 1
    stosw                       ; (ffov_due: all of them)
    pop ax
    push ax
    shr ax, 1
    shr ax, 1
    mov [ffov_at], al
    pop ax
    mov word [ffov_lookt], ax
    mov word [ffov_pelt], ax
    mov byte [ffov_looks], 0
    mov byte [ffov_mouth], FFOVM_WRY
    mov byte [ffov_feather], 0
    mov byte [ffov_fry], 0
    mov byte [ffov_fin], 0FFh
    mov [ffov_dnext], ax
    mov [ffov_dnext + 2], ax
    mov [ffov_dnext + 4], ax
    jmp ffov_paces

FFOVD_MOUTH equ 1               ; [ffov_need]: his mouth is to change
FFOVD_PUFF  equ 2               ; ...something goes with the ball, or falls, or splashes
FFOVD_BOX   equ 4               ; ...somebody who stands
FFOVD_PEEK  equ 8               ; ...his head is on its way under the board, or there
FFOVD_HALF  equ 16              ; ...what is begun and not on the glass
FFOVD_RUSH  equ 32              ; ...who stands has just met the ball: he waits for no time and nobody
FFOV_SWIM1  equ 440             ; (the diver, the shoal, the bottle are always asked, but in a view under this)

; -----------------------------------------------------------------------------
; ffov_event - AH = an event, AL its argument, its step done. Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_event:
    mov byte [ffov_timed], 1
    cmp ah, FFEV_GULL
    jne .looks
    mov bl, al                  ; FEATHERS where it was hit, and its wings go quicker
    xor bh, bh
    shl bx, 1
    mov cx, [ffs_gx + bx]
    mov [ffov_fx], cx
    mov cx, [ffs_gy + bx]
    mov [ffov_fy], cx
    mov byte [ffov_feather], 1
    mov cx, [ffs_t]
    mov [ffov_ft], cx
    or byte [ffov_need], FFOVD_PUFF
    push ax
    FFOV_WAKE WING
    pop ax
    jmp short .looks0
.looks:
    cmp ah, FFEV_FED            ; THE SHOAL FLASHES where it was met, and goes out
    jne .looks0
    push ax
    mov byte [ffov_fry], 1
    FFOV_WAKE FISH
    pop ax
.looks0:                        ; (AN EVENT IS FOUND BY REPNE SCASB, 15 clocks a kind that it is not and not 60:
    push ds                     ; the kinds stand by themselves, what goes with each behind them in their order)
    pop es
    xchg al, ah                 ; AL = the event here
    mov di, ffov_faces
    mov cx, FFOV_NFACES
    repne scasb
    je .face
    xchg al, ah
    jmp short .others
.face:
    xchg al, ah
    mov si, di
    sub si, ffov_faces + 1
    shl si, 1
    push ax
    mov al, [ffov_facesw + si + 1]            ; HOW HE TAKES IT, and for so many tenths
    mul byte [ffq + FFQ_TENTH]
    add ax, [ffs_t]
    mov [ffov_lookt], ax
    push si
    mov si, FFOVW_LOOK
    call ffov_sched
    pop si
    mov al, [ffov_facesw + si]
    mov ah, al
    and ax, 0F00Fh
    mov [ffov_mouth], ax        ; (and [ffov_lid])
    or byte [ffov_need], FFOVD_MOUTH
    FFOV_WAKE GAZE
    pop ax
.others:
    cmp ah, FFEV_SPLASH         ; ONE THAT BOBS splashes as it falls in, and no more
    jne .o1
    mov cx, [ffs_t]
    mov dx, cx
    xchg dx, [ffov_spl]
    sub dx, cx
    add dx, FFOV_CALM
    jns .small
    mov [ffov_splt], cx
    jmp .n2
.small:
    mov al, 3                   ; (the one that is on goes on: as much is left of it as there was)
    mul byte [ffq + FFQ_TENTH]
    add ax, [ffov_splt]
    sub ax, cx
    jns .left
    xor ax, ax
.left:
    mov [ffo_tm + 2 * FFOT_T_SPLASH], ax
    ret
.o1:
    cmp ah, FFEV_FIN            ; A FIN THAT SOMEBODY HOLDS is seen when he is there without it
    jne .o2
    cmp al, FFOF_BOAT
    jae .o4
    cmp al, FFOF_DIVER          ; (or the pelican's, that is across his bill, or the boy's; the diver swims without
    jae .o2                     ; it at once)
%if FFOF_PELICAN != 0 || FFOF_BOY != 1 || FFOF_DIVER != 2
 %error "ffov_heard: who holds his fin is not the first two and from the boat on"
%endif
.o4:
    mov cl, al
    mov ch, ~(1 << 2)           ; (fin f is flipper f + 2)
    rol ch, cl
    mov [ffov_fin], ch
    mov cx, [ffs_t]
    mov [ffov_fint], cx
.o2:
    cmp ah, FFEV_LOST           ; HE IS WHITE while he is to be seen with the ball gone, and not when the next
    jne .o3                     ; is thrown; of one that sank he has been by now
    push ax
    xor cl, cl
    cmp al, 2
    je .white
    mov cl, FFOV_WHITE
.white:
    mov al, [ffq + FFQ_TENTH]
    mul cl
    mov [ffo_tm + 2 * FFOT_FEEL], ax
    or cl, cl
    jnz .w9
    call ffov_calm
.w9:
    pop ax
.o3:
    cmp ah, FFEV_PELICAN
    jne .n1
    mov bx, (4 | FFOVE_SHOCK) | 5 << 8 ; THE PELICAN is hit: his pouch jumps
    jmp short .pel
.n1:
    cmp ah, FFEV_LAUNCH
    je .throws
    cmp ah, FFEV_TOSS
    jne .n2
    or al, al
    jnz .n2
.throws:
    mov bx, FFOVE_SHOCK | 3 << 8
.pel:
    push ax
    mov [ffov_pel], bl
    mov al, bh
    mul byte [ffq + FFQ_TENTH]
    add ax, [ffs_t]
    mov [ffov_pelt], ax
    FFOV_WAKE PELICAN
    pop ax
.n2:
    push ds                     ; THE BOY: hit, glad, or something has his line
    pop es
    xchg al, ah                 ; (to the end: AL = the event)
    mov di, ffov_lads
    mov cx, FFOV_NLADS
    repne scasb
    jne .noy
    cmp ax, FFOF_BOY << 8 | FFEV_FIN ; (his own fin is nothing to be glad of)
    je .noy
    cmp ax, FFEV_FED            ; (the first that is fed is the pelican)
    je .noy
    push ax
    sub di, ffov_lads + 1
    shl di, 1
    mov ax, [ffov_ladsw + di]
    mov [ffov_ladp], al
    mov al, ah
    mul byte [ffq + FFQ_TENTH]
    add ax, [ffs_t]
    mov [ffov_ladt], ax
    pop ax
.noy:
    mov di, ffov_wakes          ; ...AND WHO ELSE IS CONCERNED: what goes with the ball, what stands
    mov cx, FFOV_NWAKES
    repne scasb
    je .wk
    ret
.wk:
    mov al, [di + FFOV_NWAKES - 1]
    or [ffov_need], al
    test al, FFOVD_BOX
    jz .w1
    FFOV_WAKE BOX
.w1:
    FFOV_WAKE WAVE              ; (a splash has its light)
    FFOV_WAKE LAMPS
    FFOV_WAKE SKIN
    ret
; an event, his mouth, his lids, tenths
%macro FFOV_FACES 1
    %1 GULL, GRIN, OPEN, 9
    %1 PELICAN, SMILE, OPEN, 8
    %1 BOY, SMILE, OPEN, 8
    %1 LAUNCH, SMILE, OPEN, 6
    %1 SCOOP, GRIN, OPEN, 14
    %1 TOSS, GRIN, OPEN, 14
    %1 GONDOLA, SMILE, OPEN, 8
    %1 DIVER, SMILE, OPEN, 8
    %1 BOOM, GRIT, HALF, 6
    %1 BOAT, GRIT, HALF, 8
    %1 MORAY, GRIT, HALF, 8
    %1 PUSH, GRIT, OPEN, 8
    %1 DUNK, PUFF, SHUT, 6
    %1 FIN, SMILE, HALF, 23
    %1 RIDE, GRIN, OPEN, 14
    %1 JACKPOT_, GRIN, OPEN, 14
    %1 SPOUT, GRIN, OPEN, 14
    %1 GOLD, GRIN, OPEN, 14
    %1 PEARL, GRIN, OPEN, 14
    %1 LOST, O, SHOCK, FFOV_WHITE
    %1 FLAT, O, SHOCK, 13
    %1 SPLAT, FLAT, OPEN, 0  ; (at once his own, with that on his head: ffov_look, ffov_gaze)
    %1 CLEAN, GRIN, OPEN, 16
    %1 STIR, GRIT, HALF, 20
%endmacro
%macro FFOVF_E 4
    db FFEV_%1
%endmacro
%macro FFOVF_W 4
    db FFOVM_%2 | FFOVL_%3, %4
%endmacro
ffov_faces:
    FFOV_FACES FFOVF_E
FFOV_NFACES equ $ - ffov_faces
ffov_facesw:
    FFOV_FACES FFOVF_W
ffov_lads:                      ; an event; his picture, its tenths
    db FFEV_BOY, FFEV_FIN, FFEV_JACKPOT_, FFEV_RIDE, FFEV_GOLD, FFEV_SCOOP, FFEV_FED
FFOV_NLADS  equ $ - ffov_lads
ffov_ladsw:
    db 1, 8, 2, 16, 2, 14, 2, 14, 2, 14, 2, 14, 3, 14
ffov_wakes:                     ; an event; what it asks for
    db FFEV_SPLASH, FFEV_PUSH, FFEV_LOST, FFEV_FED, FFEV_SPOUT, FFEV_RIDE, FFEV_FLAT, FFEV_DROP_
    db FFEV_SPLAT, FFEV_CLEAN, FFEV_FIN, FFEV_GOLD, FFEV_BOY, FFEV_SHUT, FFEV_SCOOP, FFEV_JACKPOT_
    db FFEV_PEARL, FFEV_MORAY, FFEV_GONDOLA, FFEV_ABOARD, FFEV_HANG, FFEV_HANGEND, FFEV_SERVE
    db FFEV_SWELL, FFEV_LIT
FFOV_NWAKES equ $ - ffov_wakes
    db FFOVD_PUFF, FFOVD_PUFF, FFOVD_PUFF, FFOVD_BOX, FFOVD_PUFF, FFOVD_PUFF | FFOVD_BOX
    db FFOVD_PUFF, FFOVD_PUFF, FFOVD_BOX, FFOVD_BOX, FFOVD_BOX | FFOVD_RUSH, FFOVD_BOX
    db FFOVD_BOX | FFOVD_RUSH, FFOVD_BOX | FFOVD_RUSH, FFOVD_BOX, FFOVD_BOX, FFOVD_BOX
    db FFOVD_BOX | FFOVD_RUSH, 0, FFOVD_BOX, FFOVD_BOX, FFOVD_BOX, FFOVD_BOX, 0, 0
%if $ - ffov_wakes != 2 * FFOV_NWAKES
 %error "ffov_wakes: what each event asks for stands FFOV_NWAKES behind it"
%endif

; -----------------------------------------------------------------------------
; ffov_image - AN IMAGE, [ffo_steps] steps since the last. [ffov_tell] = 1: the module has something
; new to be told. Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_image:
..@ffo_t_ov0:
    mov byte [ffov_tell], 0
    mov word [ffo_pl + FFPL_MASK], 0
    call ffov_fins
    mov al, [ffs_lap]           ; THE GULLS HAVE HOPPED: in the image they are there
    cmp al, [ffov_lap]
    je .hop0
    call ffov_birds
.hop0:
    cmp byte [ffs_state], FFST_WAIT ; THE PELICAN FILLS as the key says, in every image it does
    jne .pel0
    call ffov_pelican
    cmp word [ffs_charge], 0
    je .pel0
    call ffov_calm
.pel0:
    cmp byte [ffov_fin], 0FFh
    je .fin0
    call ffov_given
.fin0:
    mov dx, [ffs_t]             ; the steps since the last image
    mov ax, dx
    xchg ax, [ffoc_was]
    sub dx, ax
    cmp dx, 16
    jbe .dt
    mov dx, 16
.dt:
    mov [ffoc_dt], dl
    mov al, [ffoc_tick]         ; TENTHS, for what beats by them (ffo_goes)
    add al, dl
    cmp al, [ffq + FFQ_TENTH]
    jb .t0
    sub al, [ffq + FFQ_TENTH]
    inc byte [ffo_ten]
.t0:
    mov [ffoc_tick], al
    cmp byte [ffov_timed], 0    ; WHAT AN EVENT BEGAN (ffoc_event's timers), while any is left
    je .t1
    mov si, ffo_tm + 2 * FFOT_T_MHIT
    mov cx, 3                   ; (those a VGA asks: the moray's two and the diver's...
    call ffoc_timers
    mov bh, al
    mov si, ffo_tm + 2 * FFOT_T_SPLASH
    mov cx, 2                   ; ...a splash's, his mood's)
    call ffoc_timers
    or al, bh
    mov [ffov_timed], al
%if FFOT_T_DIVER != FFOT_T_MHIT + 2 || FFOT_T_FEEL != FFOT_T_SPLASH + 1
 %error "ffov_image: the timers it asks do not stand together"
%endif
.t1:
    cmp byte [ffov_jet], 0      ; (they hold still while the whale's column stands, and are asked behind it, one an image: -DFFV_STEADY,
    je .all                     ; ffvspout.inc; without it behind a flipper that moves, which takes what they do)
%ifdef FFV_STEADY
    jmp short .under
%else
    cmp byte [ffe_posed], 0
    je .calm
    mov byte [ffov_calms], FFOV_CALMS
.calm:
    cmp byte [ffov_calms], 0
    je .all
    dec byte [ffov_calms]
    jmp short .under
%endif
.all:
    mov dx, [ffs_t]             ; WHOEVER'S TIME IT IS: DI = a bit each
    mov bx, dx
    shr bx, 1
    shr bx, 1
    xor di, di
    xchg di, [ffov_due]
    mov al, [ffov_at]
.g:
    cmp al, bl
    je .gd
    inc ax
    mov si, ax
    and si, byte 31
    shl si, 1
    xor cx, cx
    xchg cx, [ffov_wheel + si]
    or di, cx
    jmp short .g
.gd:
    mov [ffov_at], al
    or di, di
    jz .under
    mov al, [ffe_posed]
    or al, [ffe_long]
    mov [ffov_one], al
    xor si, si                  ; SI = 2 x whose
.l:
    shr di, 1
    jnc .ln
    mov ax, [ffov_next + si]
    sub ax, dx
    jg .ln                      ; (his time is another: a bit that was left)
    cmp si, byte FFOVW_SOON
    jb .now
    cmp byte [ffov_one], 0
    je .one
    cmp ax, -12
    jle .one
    mov ax, [ffov_bits + si]    ; (the next image's)
    or [ffov_due], ax
    jmp short .ln
.one:
    inc byte [ffov_one]
.now:
    push di
    push si
    call [ffov_procs + si]      ; -> AX = steps to its next time
    pop si
    mov dx, [ffs_t]
    add ax, dx
    call ffov_sched
    pop di
.ln:
    inc si
    inc si
    or di, di
    jnz .l
.under:
    cmp byte [ffov_jet], 0      ; (nor is he asked while the whale's column stands)
    jne .dry
    cmp byte [ffs_wet], 2       ; HIS HEAD UNDER THE BOARD, while a ball is under water or he is on his
    je .deep                    ; way
    mov al, [ffo_peek]
    or al, [ffo_deep]
    jz .dry
.deep:
    mov ax, [ffe_cam]
    mov [ffoc_cam], ax
    call ffoc_under
    or byte [ffov_need], FFOVD_PEEK
.dry:
    call ffov_spout
    mov ax, [ffe_cam]
    mov [ffoc_cam0], ax
    ret

; ffov_drawn - ONE THING DRAWN, whole, in what the image has over: BEHIND ITS COLOURS (ffo_props), which are told
; whatever it has, and were 4k to 8k clocks nobody had reckoned with when a picture was begun. Clobbers all but DS
ffov_drawn:
..@ffo_t_ov1:
    cmp word [ffe_cam], FFOC_HIDES ; HIS HEAD UNDER THE BOARD IS NEVER THERE WITH HIS EYES OVER IT: the view has come up to
    jae .peek                   ; them, and he goes in this image, whatever it has and whatever is on its way (a page half
    mov bx, FFOV_SPEEK          ; written had him stand there for eight). The plate is put back behind the sync, and nothing
    mov al, 0FFh                ; else is asked for; ffov_try_peek brings nobody into such a view
    cmp [ffov_pic + bx], al
    je .peek
    and byte [ffov_need], ~FFOVD_HALF ; (another asking: what is half made is dropped)
    call ffov_asks
    FFOV_WAKE GAZE
    ret
.peek:
    test byte [ffov_need], 0FFh
    jnz .some
    cmp word [ffe_cam], FFOV_SWIM1 ; (who swims has no event: him the view alone says)
    ja .r
.some:
    jmp ffov_draws
.r:
    ret

; ffov_spout - THE WHALE'S COLUMN (FLIPPER-SPEC 126.11): the module has it made ready in the hold, grows it
; under the ball that is carried up, and has it stand and drain when that is let go; [ffov_jet] = 1 while
; any of it is there, and its three colours take turns. Clobbers all but DS
ffov_spout:
    mov al, FFSPV_HOLD
    cmp byte [ffs_state], FFST_HOLD
    jne .up
    cmp byte [ffs_hold], FFOH_SPOUT
    je .ask
.up:
    cmp byte [ffs_state], FFST_CARRY
    jne .off
    mov al, [ffs_path]          ; (the left way's is FFSPV_UPL, the right one's FFSPV_UP)
    sub al, FFOP_SPOUTL
    cmp al, 1
    ja .off
    shl al, 1
    neg al
    add al, FFSPV_UPL
    jmp short .ask
%if FFOP_SPOUTR != FFOP_SPOUTL + 1 || FFSPV_UPL != FFSPV_UP + 2
 %error "ffov_spout: the ways' numbers and the module's"
%endif
.off:
    mov al, FFSPV_OFF
    cmp [ffov_jet], al
    je .off1
.ask:
    push ax
    call ffov_time
    cmp byte [ffe_dhalf], 0     ; (a page that is on its way to the display takes all there is)
    je .left
    xor dx, dx
.left:
    mov [ffov_left], dx
    pop ax
    mov ah, FFV_SPOUT
    mov cx, [ffs_x + 1]
    mov si, [ffe_bcy]
    FFE_VCALL FFV_POSE
    mov [ffov_jet], al
    or al, al
    jnz .stands
    mov [ffov_swept], al
    cmp byte [ffov_bshow + FFOV_BPIT], al
    je .r                       ; (THE FOAM in the pit is of its water, and boils before it comes)
.stands:
    mov ax, [ffe_cam]           ; (not while the view goes from one end to the other: that end's two are written with
    sub ax, 188                 ; its bank, as they were when that was put together, and the third by itself)
    cmp ax, 48
    jb .r
    cmp word [ffov_left], 7200 + 3500 ; (nor in an image that is short of time)
    jb .r
    mov al, [ffov_flow]         ; every second image
    inc ax
    cmp al, 6
    jb .f
    mov al, 0
.f:
    mov [ffov_flow], al
    shr al, 1
    jc .r
    mov bx, FFOS_JETL
.g:
    call ffov_set
    inc bx
    cmp bl, FFOS_JETT
    jbe .g
.r:
    ret
.off1:                          ; (no more: a foam that is to be seen yet boils)
    cmp byte [ffov_bshow + FFOV_BPIT], al
    jne .stands
    ret

; ffov_wet - ffov_draws' while the column stands. NOTHING IS DRAWN THAT MIGHT LIE BY IT: who swims keeps his place,
; who stands keeps his picture, and what the column will come over goes before it is there (the plate
; is back when the column takes it down). They are asked again behind it. Clobbers all but DS
ffov_wet:
    and byte [ffov_need], ~FFOVD_HALF ; (what was begun is begun again)
    cmp byte [ffov_swept], 0
    jne .clear
    mov bx, FFOV_SPEEK
.s:
    cmp byte [ffov_pic + bx], 0FFh
    je .n
    cmp bl, FFOV_SPUFF          ; (these two have the places the plate under the column is kept in)
    jae .goes
    mov si, bx
    shl si, 1
    mov al, [ffov_halves + si]
    xor ah, ah
    add ax, FFOV_JETW           ; (half of it and half of the column)
    mov cx, [ffov_x + si]
    add cx, ax                  ; (off its middle by no more than that, either way)
    shl ax, 1
    sub cx, FFOV_JETL
    cmp cx, ax
    jbe .goes
    sub cx, FFOV_JETR - FFOV_JETL
    cmp cx, ax
    jbe .goes
.n:
    dec bx
    jns .s
    inc byte [ffov_swept]
.clear:
    ret
.goes:
    cmp byte [ffov_went], 0     ; (one an image)
    jne .clear
    mov al, 0FFh
    jmp ffov_asks
FFOV_CJET   equ 5000            ; PIT counts a piece of it may take that image
FFOV_JETL   equ 76              ; where it stands over the pit's lines, left and right, and half of it with what it leans
FFOV_JETR   equ 252
FFOV_JETW   equ 14

; ffov_sched - SI = 2 x whose, AX = his time. Clobbers BX
ffov_sched:
    mov [ffov_next + si], ax
    mov bx, ax
    sub bx, [ffs_t]
    cmp bx, FFOVW_FAR
    jbe .in
    cmp bx, FFOVW_NEVER
    jae .r
    mov bx, [ffs_t]
    add bx, FFOVW_FAR
    mov [ffov_next + si], bx
    mov bx, FFOVW_FAR
.in:
    add bx, [ffs_t]
    add bx, byte 3              ; (the first word that is wholly behind it)
    shr bx, 1
    and bx, byte 62
    push ax
    mov ax, [ffov_bits + si]
    or [ffov_wheel + bx], ax
    pop ax
.r:
    ret

; -----------------------------------------------------------------------------
; WHO GOES BY A TIME: each its proc, -> AX = steps to when it is to be asked again (1 up). They may
; clobber all but DS
; -----------------------------------------------------------------------------
    align 2, db 0
ffov_procs:
    dw ffov_wave, ffov_skin, ffov_current, ffov_sea, ffov_under, ffov_wing, ffov_gaze, ffov_look
    dw ffov_pelican, ffov_fish, ffov_lamps, ffov_box, ffov_idle
%if ($ - ffov_procs) / 2 != FFOVW_N
 %error "ffov_procs: a proc for each of FFOVW_*"
%endif

; ffov_fish - THE SHOAL THAT WAS MET stays where it was and nothing of it is drawn: two colours are struck and
; go to the water's, and then it is taken away. [ffov_fry] = the frame that is next, 0: none was met
ffov_fish:
    mov al, [ffov_fry]
    cmp al, FFON_FRY
    jb .show
    cmp byte [ffov_pic + FFOV_SSHOAL], 0FFh ; (till it is away its colours are the water's)
    jne .soon
    mov al, 0
    mov [ffov_fry], al
.show:
    mov bx, FFOS_FISH
    call ffov_set
    inc bx
    call ffov_set
    or al, al
    jz .none
    inc byte [ffov_fry]
.soon:
    mov ax, FFOV_FRYT
    ret
.none:
    mov ax, FFOVW_NEVER
    ret
FFOV_FRYT   equ 7               ; steps a frame of it stands

; ffov_calm - the next is about to be thrown: he is over the one that was lost. Clobbers AX
ffov_calm:
    cmp byte [ffo_feel], FFOFE_WHITE
    jne .face
    cmp word [ffo_tm + 2 * FFOT_FEEL], 0
    je .face
    mov word [ffo_tm + 2 * FFOT_FEEL], 0
    FFOV_WAKE SKIN
.face:
    cmp byte [ffov_lid], FFOVL_SHOCK
    jne .r
    cmp word [ffov_lookt], 0
    je .r
    FFOV_WAKE LOOK
    mov [ffov_lookt], ax
.r:
    ret
; ffov_given - the fin that is won and not seen yet: is its box without it (or is it long enough)?
; Clobbers AX, BX
ffov_given:
    mov bx, FFOV_BMORAY
    mov al, [ffov_fin]
    test al, 1 << (FFOF_MORAY + 2)
    jz .box
    mov bl, FFOV_BCLAM
    test al, 1 << (FFOF_CLAM + 2)
    jz .box
    mov bl, FFOV_BBOAT
    test al, 1 << (FFOF_BOAT + 2)
    jz .box
    mov bl, FFOV_BFOOT
    test al, 1 << (FFOF_BOY + 2)
    jz .box
    mov bl, FFOV_BBILL
.box:
    cmp byte [ffov_bshow + bx], 0
    jne .there
    mov ax, [ffs_t]
    sub ax, [ffov_fint]
    cmp ax, FFOV_GIVEN
    jb .r
.there:
    mov byte [ffov_fin], 0FFh
.r:
    ret
FFOV_WHITE  equ 9               ; tenths he is startled by a ball that is lost
FFOV_GIVEN  equ 210             ; steps a fin that is won may wait for who had it to be without

; ffov_set - state group BX shows picture AL. Clobbers nothing
ffov_set:
    cmp [ffo_fr + bx], al
    je .r
    mov [ffo_fr + bx], al
    shl bx, 1
    push word [.bits + bx]
    shr bx, 1
    xchg ax, [ffov_ax]
    pop ax
    or [ffo_pl + FFPL_MASK], ax
    mov ax, [ffov_ax]
.r:
    ret
    align 2, db 0
.bits:
%assign ffov_i 0
%rep FFOS_N
    dw 1 << ffov_i
 %assign ffov_i ffov_i + 1
%endrep

; ffov_round - the round at SI (ffo_round's) is a picture on, DX = 1, or back, 0FFFFh -> AL = it,
; CX = the steps it stands, by the light's own time. Clobbers DX
ffov_round:
    mov al, [si]
    add al, dl
    jns .up
    mov al, [si + 1]
    dec ax
.up:
    cmp al, [si + 1]
    jb .in
    xor al, al
.in:
    mov [si], al
    mov cx, [si + 2]
    ret

; ffov_paces - each round's steps a picture, of the light that is on (FFQ_SHOW: 65,536ths of a picture a
; step). Clobbers AX, BX, CX, DX, SI
ffov_paces:
    mov bl, [ffo_pl + FFPL_LOOK]
    xor bh, bh
    shl bx, 1
    add bx, [ffe_l + FFL_KONST]
    mov si, ffo_round
.r:
    xor ax, ax
    mov dx, 1
    div word [bx + FFQ_SHOW]
    mov [si + 2], ax
    add bx, byte 2 * FFON_LOOKS
    add si, byte 4
    cmp si, ffo_round + 4 * 4
    jb .r
    ret
ffo_round:                      ; a round: its picture, how many, the steps one stands (ffov_paces)
    db 0FFh, FFON_SKIN          ; (the first is what the module begins with: at the launch it stands already)
    dw 18
    db 0, FFON_CURRENT
    dw 18
    db 0FFh, FFON_SEA
    dw 18
    db 0FFh, FFON_UNDER
    dw 18

; the current goes the way the current runs; a wave's pictures, or a splash's, go before the round's
ffov_current:
    mov si, ffo_round + 4
    mov dx, [ffs_side]          ; (1 or -1)
    mov ax, FFOS_CURRENT | 2 << 8
    jmp short ffov_water
ffov_sea:
    mov si, ffo_round + 8
    mov ax, FFOS_SEA | 1 << 8
    jmp short ffov_w1
ffov_under:
    mov si, ffo_round + 12
    mov ax, FFOS_UNDER | 4 << 8
ffov_w1:
    mov dx, 1
ffov_water:
    push ax
    call ffov_round
    pop bx
    test [ffo_wseen], bh
    jnz .r
    xor bh, bh
    call ffov_set
.r:
    xchg ax, cx
    ret

; HIS SKIN: his mood's pictures, a tenth each, while it lasts; and his lids are his skin
ffov_skin:
    mov ax, [ffo_tm + 2 * FFOT_FEEL]
    or ax, ax
    jnz .mood
    mov si, ffo_round
    mov dx, 1
    call ffov_round
    jmp short .put
.mood:
    div byte [ffq + FFQ_TENTH]  ; (330 steps at the most)
    xor ah, ah
    mov cl, FFON_FEEL
    div cl
    mov dh, ah                  ; DH = how far into its round, backwards
    mov al, [ffo_feel]
    mul cl
    xchg ax, dx
    dec dx
    sub dl, ah                  ; DL = its picture of the moods'
    mov al, FFON_LOOKS
    sub al, [ffo_pl + FFPL_LOOK]
    mov cl, FFON_SKIN
    mul cl
    add al, dl
    mov cl, [ffq + FFQ_TENTH]
    xor ch, ch
.put:
    xor bx, bx                  ; (FFOS_SKIN)
    call ffov_set
    inc bx
    call ffov_set
    push cx
    call ffov_eyes
    pop ax
    ret
%if FFOS_SKIN != 0 || FFOS_SKIN2 != 1
 %error "ffov_skin: his skin is the first two groups"
%endif

; ffov_eyes - his eyes as [ffov_eye] has them, 0 to 15: a lid and where he looks, with the lids of the
; skin that is on. Clobbers AX, BX, CX, DX
ffov_eyes:
    mov al, [ffov_eye]
    cmp al, FFON_EYES           ; (open, or shocked: no lid)
    jb .set
    sub al, FFON_EYES
    mov dl, al                  ; DL = 0 to 3
    mov al, [ffo_fr + FFOS_SKIN]
    cmp al, FFON_SKIN
    jae .mood
    shr al, 1                   ; (two of his calm round's have one kind of lid)
    mov cl, FFON_EYES
    jmp short .at
.mood:                          ; behind the last look's round, as his skin's are
    push ax
    mov al, FFON_LOOKS
    sub al, [ffo_pl + FFPL_LOOK]
    mov dh, al
    mov cl, FFON_SKIN
    mul cl
    pop cx
    sub cl, al
    mov al, FFON_EYEN
    mul dh
    xchg al, cl
.at:
    shl al, 1                   ; (FFON_LIDS a kind)
    shl al, 1
    add al, cl
    add al, dl
.set:
    mov bx, FFOS_EYES
    jmp ffov_set
%if FFON_LIDS != 4
 %error "ffov_eyes: four lids a kind"
%endif

; WHERE HE LOOKS: at the ball, by one of six places, five times a second and at once when something
; happened; his lids half shut when nothing is near, and a blink
ffov_gaze:
    inc byte [ffov_looks]
    mov ax, [ffs_y + 1]         ; (whole units: a line is 1.2)
    mov dx, [ffs_x + 1]
    xor bl, bl
    cmp ax, FFOV_EYEY
    jl .h
    mov bl, 3
.h:
    cmp dx, 160 - 26
    jl .v
    inc bx
    cmp dx, 160 + 26
    jle .v
    inc bx
.v:                             ; BL = the place
    mov cx, 28                  ; CX = when he looks again (a fifth of a second)
    cmp byte [ffov_pic + FFOV_SPEEK], 0FFh ; HIS HEAD IS UNDER THE BOARD: up here his eyes are shut
    jne .shut
    cmp byte [ffo_peek], 2
    jb .up
    cmp byte [ffo_back], 0
    je .shut
.up:
    mov bh, [ffov_lid]
    cmp word [ffov_lookt], 0    ; (something has just happened to him)
    jne .lid
    push ax
    call ffov_own
    cmp word [ffs_splat_t], 0
    je .clean
    mov ax, [ffq + FFQ_SPLAT_T] ; IT IS ON HIS HEAD, for so many tenths: five seconds round he looks up at it,
    sub ax, [ffs_splat_t]       ; aside, at whoever plays, all with lids like lead; and at the ball, under them
.five:
    sub ax, 50
    jns .five
    add al, 50
    mov bh, FFOVL_HALF
    cmp al, 36
    jae .sour
    mov bl, 4
    cmp al, 22
    jae .sour
    inc bx
    cmp al, 9
    jae .sour
    mov bx, 1 | FFOVL_OPEN << 8
.sour:
    pop ax
    jmp .lid
.clean:
    pop ax
    mov bh, FFOVL_OPEN
    sub ax, 300                 ; NEAR HIM: he opens them
    FP_ABS
    cmp ax, 75
    ja .far
    mov ax, dx
    sub ax, 160
    FP_ABS
    cmp ax, 80
    jbe .lid
.far:
    mov al, [ffov_looks]
    cmp al, 26
    jb .nb
    mov byte [ffov_looks], 0
    mov cx, 18
    jmp short .shut
.nb:
    test al, 10h                ; (and now and then to follow one that is up there)
    jz .half
    cmp bl, 3
    jb .lid
.half:
    mov bh, FFOVL_HALF
.lid:
    cmp bh, FFOVL_HALF
    ja .shut
    je .down
    or bh, bh                   ; open or shocked: six places each
    jz .eye
    add bl, 6
    jmp short .eye
.down:                          ; (half shut he looks down, on its side)
    cmp bl, 3
    jb .d1
    sub bl, 3
.d1:
    add bl, FFON_EYES
    jmp short .eye
.shut:
    mov bl, FFON_EYES + 3
.eye:
    mov [ffov_eye], bl
    push cx
    call ffov_eyes
    pop ax
    ret

; ffov_own - his mouth is his own again: wry; or, for as long as that is on his head, a line. Clobbers AL
ffov_own:
    mov al, FFOVM_WRY
    cmp word [ffs_splat_t], 0
    je .m
    mov al, FFOVM_FLAT
.m:
    cmp al, [ffov_mouth]
    je .r
    mov [ffov_mouth], al
    or byte [ffov_need], FFOVD_MOUTH
.r:
    ret

; how he took it is over
ffov_look:
    mov ax, [ffov_lookt]
    or ax, ax
    jz .none
    sub ax, [ffs_t]
    jg .r
    mov word [ffov_lookt], 0
    call ffov_own
    FFOV_WAKE GAZE
.none:
    mov ax, 2000
.r:
    ret

; THE GULLS: three of the twelve places, four apart, have the same colours, so a phase of the four shows
; all three; and in it wings up or down
ffov_wing:
    xor byte [ffov_wings], 1
    call ffov_birds
    mov ax, 34                  ; (a quarter of a second)
    cmp word [ffs_rush], 0
    je .r
    mov al, 15
.r:
    ret
; ffov_birds - as [ffs_lap] and [ffov_wings] have them. Clobbers AX, BX, CX
ffov_birds:
    mov al, [ffs_lap]
    mov [ffov_lap], al
    and al, 3
    shl al, 1
    or al, [ffov_wings]
    mov ah, FFON_NOBIRD
    cmp al, 4                   ; (two phases a group)
    jb .a
    sub al, 4
    xchg al, ah
.a:
    mov bx, FFOS_BIRDS
    call ffov_set
    inc bx
    mov al, ah
    jmp ffov_set
%if FFOS_BIRDS2 != FFOS_BIRDS + 1
 %error "ffov_birds: their two groups are not together"
%endif

; THE PELICAN: his pouch by the breath, his eye. Four pictures a pouch
ffov_pelican:
    mov dx, 28                  ; DX = when he is asked again
    cmp byte [ffs_state], FFST_WAIT
    jne .play
    mov cx, [ffs_charge]
    jcxz .play
    mov ax, cx                  ; (thirds of the breath)
    shl cx, 1
    add cx, ax
    mov al, 4 | FFOVE_HALF
    mov bx, [ffq + FFQ_PULL_MAX]
    cmp cx, bx
    jbe .set
    mov al, 8 | FFOVE_WIDE
    shl bx, 1
    cmp cx, bx
    jbe .set
    mov al, 12 | FFOVE_WIDE
    jmp short .set
.play:
    mov ax, [ffov_pelt]         ; hit, or he has just thrown one
    or ax, ax
    jz .rest
    sub ax, [ffs_t]
    jle .over
    xchg ax, dx
    mov al, [ffov_pel]
    jmp short .set
.over:
    mov word [ffov_pelt], 0
.rest:
    mov al, 8 | FFOVE_HALF      ; a ball he has caught is in his pouch
    cmp byte [ffs_state], FFST_HOLD
    jne .blink
    cmp byte [ffs_hold], FFOH_SCOOP
    je .set
.blink:
    mov al, FFOVE_HALF
    inc byte [ffov_blinks]
    cmp byte [ffov_blinks], 24
    jb .set
    mov byte [ffov_blinks], 0
    mov dl, 20
    mov al, FFOVE_SHUT
.set:
    mov bx, FFOS_PELICAN
    call ffov_set
    xchg ax, dx
    ret

; THE LAMPS and the light, eight times a second; and what sleeps in the pit
ffov_lamps:
    call ffo_clock
    call ffo_look
    cmp al, [ffo_pl + FFPL_LOOK]
    je .same
    mov ah, [ffo_pl + FFPL_LOOK]
    mov [ffo_pl + FFPL_LOOK], al
    mov byte [ffov_tell], 1
    sub ah, al                  ; WHAT STANDS BEHIND THE LAST LOOK'S ROUND - a wave's, a splash's, his mood's -
    mov si, .behind             ; stands elsewhere from another look: so many rounds on, in this same image
    mov dh, ah
.b:
    lodsw                       ; AL = a group, AH = its pictures in a look
    mov bl, al
    xor bh, bh
    mov al, ah
    cmp [ffo_fr + bx], al
    jb .bn
    imul dh
    add [ffo_fr + bx], al
.bn:
    cmp si, .behind1
    jb .b
    call ffov_paces
.same:
    push word [ffo_lm]
    push word [ffo_lm + 2]
    call ffo_lamps
    call ffo_pit
    pop dx
    pop ax
    xor ax, [ffo_lm]
    xor dx, [ffo_lm + 2]
    or ax, dx
    jz .r
    mov byte [ffov_tell], 1
.r:
    mov ax, 17
    ret
.behind:
    db FFOS_SKIN, FFON_SKIN, FFOS_SKIN2, FFON_SKIN, FFOS_CURRENT, FFON_CURRENT, FFOS_SEA, FFON_SEA, FFOS_UNDER, FFON_UNDER, FFOS_EYES, FFON_EYEN
.behind1:
%if FFOM_GULLS != 3
 %error "ffov_lamps: his lamps are four bytes"
%endif

; -----------------------------------------------------------------------------
; WHO STANDS AND IS DRAWN when he is another: [ffov_bwant], in boxes()' order. Asked now and then,
; and when something happened to one
; -----------------------------------------------------------------------------
FFOV_NBOX   equ 13
FFOV_BBOAT  equ 0
FFOV_BMORAY equ 1
FFOV_BCAR   equ 2
FFOV_BSPLAT equ 3
FFOV_BCLAM  equ 4
FFOV_BFOOT  equ 5               ; ...the boy's foot: his second fin on it, till it is won; ahead of him, for the flipper waits for it
FFOV_BLAD   equ 6               ; ...the boy, what is on his line, what the pelican has across his bill
FFOV_BLINE  equ 7
FFOV_BBILL  equ 8
FFOV_BCRAB  equ 10              ; ...the crab's claws
FFOV_BLID   equ 11              ; ...and two that lie over the moray's, his lids and his jaw: 0 is as he was drawn, then a pair
FFOV_BJAW   equ 12              ; for each of two pictures of him, as he was drawn once more, and the other
FFOV_BPIT   equ 9               ; ...the foam in the pit, before the whale's spout and at its foot
ffov_box:
    push ds
    pop es
    mov di, ffov_bwant
    mov dl, [ffs_got]
    mov al, 0                   ; the wreck: the duck, or gold, with a glint on it now and then
    test dl, 1 << FFOF_BOAT
    jz .boat
    inc ax
    cmp word [ffe_cam], 360
    jb .boat
    inc byte [ffov_glint]
    test byte [ffov_glint], 7
    jnz .boat
    inc ax
.boat:
    stosb
    test dl, 1 << FFOF_MORAY    ; the moray: HE HAS LOST HIS FIN, and is in his hole at once
    jz .mor0
    cmp byte [ffov_bshow + FFOV_BMORAY], 0
    jne .mor0
    mov word [ffo_tm + 2 * FFOT_T_MHIT], 0
.mor0:
    mov al, 2                   ; ...hit again, wide-eyed, then two eyes in his hole
    FFOC_T MHIT
    jne .mor
    dec ax
    FFOC_T MIN
    jne .mor
    mov al, 0
    test dl, 1 << FFOF_MORAY
    jz .mor
    mov al, 3
.mor:
    stosb
    mov al, 2                   ; the gondola
    cmp byte [ffs_state], FFST_HOLD
    jne .car0
    cmp byte [ffs_hold], FFOH_GONDOLA
    je .car
.car0:
    dec ax
    cmp word [ffs_hang_t], 0
    jne .car
    dec ax
.car:
    stosb
    call ffoc_splat             ; what a gull let go
    stosb
    mov al, 2                   ; the clam: she has the ball, and is shut; her fin, or a pearl
    cmp byte [ffs_state], FFST_HOLD
    jne .open
    cmp byte [ffs_hold], FFOH_SHUT
    je .clam
.open:
    mov al, 0
    test dl, 1 << FFOF_CLAM
    jz .clam
    inc ax
.clam:
    stosb
    mov al, 0
    test dl, 1 << FFOF_BOY
    jz .foot
    inc ax
.foot:
    stosb
    mov cx, [ffov_ladt]         ; the boy, while what he does lasts
    mov al, 0
    jcxz .lad
    sub cx, [ffs_t]
    jle .lad0
    mov al, [ffov_ladp]
    jmp short .lad
.lad0:
    mov word [ffov_ladt], 0
.lad:
    stosb
    mov dh, [ffs_fed]
    mov al, dh                  ; who is fed has the fish by him
    shr al, 1
    and al, 1
    stosb
    mov al, 2
    test dh, 1
    jnz .bill
    mov al, dl
    and al, 1 << FFOF_PELICAN
.bill:
    stosb
    mov al, 0                   ; THE WHALE BLOWS: from a second before the ball goes up till it is there
    cmp byte [ffs_state], FFST_HOLD
    jne .up
    cmp byte [ffs_hold], FFOH_SPOUT
    jne .pit
    mov al, [ffq + FFQ_TENTH]
    mov cl, 10
    mul cl
    mov dx, ax                  ; (a second)
    mov al, 0
    cmp [ffs_timer], dx
    ja .pit
    inc ax
    jmp short .pit
.up:
    cmp byte [ffs_state], FFST_CARRY
    jne .pit
    cmp byte [ffs_path], FFOP_SPOUTL
    jb .pit
    cmp byte [ffs_path], FFOP_SPOUTR
    ja .pit
    inc ax
.pit:
    stosb
    mov dl, [ffov_idf]          ; WHO SITS THERE AND BREATHES (ffov_idle)
    mov al, dl
    shr al, 1
    shr al, 1
    stosb
    mov dh, [ffov_bshow + FFOV_BMORAY]
    mov ah, 1                   ; (his lids: a pair for him with his teeth in the paddle or without, one for him in his hole)
    cmp dh, 1
    jb .lid
    mov ah, 3
    je .lid
    mov ah, 1
    cmp dh, 3
    je .lid
    mov ah, 0
.lid:
    mov bx, FFOV_BLID
    call ffov_over
    mov ah, 1                   ; (his jaw: with the paddle, and without)
    cmp dh, 1
    jb .jaw
    mov ah, 3
    cmp dh, ah
    je .jaw
    mov ah, 0
.jaw:
    inc bx
    shr dl, 1
    call ffov_over
%if FFOF_PELICAN != 0
 %error "ffov_box: the pelican's fin is not the first"
%endif
    mov si, ffov_bwant
    mov di, ffov_bshow
    mov cx, FFOV_NBOX
    repe cmpsb
    je .r
    or byte [ffov_need], FFOVD_BOX
.r:
    mov ax, 28
    ret

; ffov_over - what lies over the moray, box BX: DL bit 0 = it is to be the other of the pair that begins with
; AH (0: he has none now) -> stored. While he is about to be another it stays as it is
ffov_over:
    mov al, [ffov_bshow + bx]
    cmp dh, [ffov_bwant + FFOV_BMORAY]
    jne .s
    or ah, ah
    jz .s
    test dl, 1
    jz .one
    inc ah
    jmp short .set
.one:
    or al, al                   ; (as he was drawn: nothing to put back)
    jz .s
.set:
    mov al, ah
.s:
    stosb
    ret

; ffov_idle - WHO SITS THERE ALL GAME IS NOT DEAD: the moray breathes, and shuts his eyes now and then; the crab
; opens and shuts his claws. [ffov_idf] = bit 0 his lids, bit 1 his jaw, bits 2 and 3 the claws' picture; nobody
; begins anything out of the view. A few dozen addresses each, when an image has the time
ffov_idle:
    mov bl, [ffov_idn]
    xor bh, bh
    mov ax, [bx + ffov_idles]
    inc bx
    inc bx
    cmp bl, FFOV_NIDLE
    jb .n
    xor bl, bl
.n:
    mov [ffov_idn], bl
    mov cx, [ffe_cam]
    cmp cx, 340                 ; (the moray is at line 529 to 555)
    jae .eel
    and al, ~3
.eel:
    sub cx, 95                  ; (the crab at 285 to 295)
    cmp cx, 185
    jbe .crab
    and al, 3
.crab:
    push ax
    cmp al, [ffov_idf]
    je .same
    mov [ffov_idf], al
    call ffov_box
.same:
    pop ax
    mov al, ah
    xor ah, ah
    ret
ffov_idles:                     ; what of it, and for how many steps (a 140th of a second, about)
    db 2 | 8, 30, 2 | 4, 14, 8, 14, 4, 14, 0, 150, 1, 12, 0, 70, 2, 44, 0, 130
    db 2 | 8, 30, 2 | 4, 14, 0, 40, 1, 12, 0, 16, 1, 12, 0, 220
FFOV_NIDLE  equ $ - ffov_idles
ffov_idn:   db 0
ffov_idf:   db 0

; -----------------------------------------------------------------------------
; ffov_draws - ONE THING, by [ffov_need]: what is begun; his mouth, when it has waited; what goes with
; the ball; his mouth; his head; who stands; the diver, and the shoal and the bottle when none of
; those has the turn. A thing is whole when the glass gets it. Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_draws:
    cmp byte [ffov_jet], 0      ; (the whale's column stands: whoever may lie by it waits)
    je .dry
    jmp ffov_wet
.dry:
    cmp byte [ffe_dage], 2      ; (THE DISPLAY in the view has all of a page's rows in this image, 48k clocks, and that is
    jb .page0                   ; all it can hold: FLIPPER-SPEC 126.4. But whom the ball met waits no image for it, nor the
    test byte [ffov_need], FFOVD_MOUTH | FFOVD_PUFF | FFOVD_RUSH ; diver one more than he may)
    jnz .page0
    call ffow_halved
    je .page0
    mov ax, [ffs_t]
    sub ax, [ffov_dnext]
    cmp ax, FFOV_BEATL
    jge .page0
    ret
.page0:
    call ffov_sync              ; DX = the counts there are to the sync
    cmp dx, FFOV_LOST
    jae .sync
    mov dx, [ffe_k + FFK_REFP]  ; (it is late, and has till the next one)
    mov cx, dx
    shl dx, 1
    add dx, cx
    sub dx, ax
    jae .next
    xor dx, dx
.next:
    call ffov_shows
    jmp short .left
.sync:
    call ffov_shows
    cmp byte [ffe_posed], 0     ; (a flipper under the ball, or beside it, is so much more behind this)
    je .left
    sub dx, FFOV_POSED
    jae .left
    xor dx, dx
.left:
    mov [ffov_left], dx
    test byte [ffov_need], FFOVD_MOUTH
    jz .begun
    inc byte [ffov_mwait]
    cmp byte [ffov_mwait], FFOV_LATE + 1
    jb .begun
    call ffov_try_mouth         ; (whatever the time)
    jc .r
.begun:
    cmp byte [ffov_went], 0
    jne .r
    mov al, [ffov_need]
    test al, FFOVD_HALF
    jz .late
    mov al, [ffov_half]
    cmp al, 80h | FFOV_SDIVER   ; (while a page of the display is half new none of the others is drawn)
    je .half2
    cmp al, 80h | FFOV_SPUFF
    je .half2
    test byte [ffov_need], FFOVD_RUSH ; (nor waits he whom the ball has just met: his fin waits for him)
    jnz .half2
    call ffow_halved
    je .half2
    and byte [ffov_need], ~FFOVD_HALF ; (IT IS LEFT, to be begun again: it stood in the diver's way for as long as the
    jmp short .late             ; page took, with a ball on that a second and more)
.half2:
    jmp .half
.late:
    mov al, [ffov_need]
    test al, FFOVD_RUSH         ; WHOM THE BALL HAS JUST MET
    jnz .rush
    test al, FFOVD_PUFF         ; (what goes with the ball waits for none of those below)
    jnz .late1
    test al, FFOVD_BOX          ; ...and who stands and has waited FFOV_LATEB images: nobody and nothing goes before him then
    jz .late1                   ; (he had no longest wait, and was 0.7 s and more behind what he was asked to be)
    inc byte [ffov_bwait]
    cmp byte [ffov_bwait], FFOV_LATEB
    jb .late1
.rush:
    call ffov_try_box
    jc .r
.late1:                         ; THE DIVER, when he has waited too long: whatever the time, and whoever else
    mov ax, [ffs_t]
    sub ax, [ffov_dnext]
    cmp byte [ffov_pic], 0FFh   ; (the view has just come to him: he is not there yet, and waits for nobody)
    je .late2
    sub ax, FFOV_BEATL          ; (a flipper at work or not: he asks for less than he takes no longer, and would
    js .puff                    ; stand there longer than he did)
.late2:
    xor bx, bx                  ; (FFOV_SDIVER)
    call ffov_try
    jc .r
    mov ax, [ffs_t]             ; (he is out of the view, or where he should be, or something lies there: two images on. It was
    sub ax, FFOV_BEATL - 8      ; all he waits once more, and a flipper under him had him stand for 0.6 s)
    mov [ffov_dnext], ax
.puff:
    test byte [ffov_need], FFOVD_PUFF
    jz .mouth
    call ffov_try_puff
    jc .r
.mouth:
    test byte [ffov_need], FFOVD_MOUTH ; (or the image before has the time: at once)
    jz .peek
    cmp word [ffov_left], FFOV_CMOUTH
    jb .peek
    call ffov_try_mouth
    jc .r
.peek:
    mov ax, [ffs_t]             ; THE DIVER in his turn: the longer it is past, the less he asks for; and ahead of
    sub ax, [ffov_dnext]        ; it in an image that has the time for the whole of him, for lean ones may come
    mov cx, FFOV_CWHOLE
    cmp ax, -FFOV_AHEAD
    jl .page
    or ax, ax
    js .when
    cmp ax, FFOV_BEATL
    jbe .past
    mov ax, FFOV_BEATL
.past:
    mov cx, FFOV_EASE
    mul cx
    mov cx, FFOV_CHALF
    sub cx, ax
.when:
    cmp [ffov_left], cx
    jb .page
    xor bx, bx
    call ffov_try
    jc .r
.page:
    call ffow_halved
    jne .r
    test byte [ffov_need], FFOVD_PEEK
    jz .box
    call ffov_try_peek
    jc .r
.box:
    test byte [ffov_need], FFOVD_BOX
    jz .swim
    call ffov_try_box
    jc .r
.swim:
    cmp word [ffov_left], FFOV_CHALF
    jb .r
    xor byte [ffov_turn], 3     ; (1, 2 by turns)
    mov bl, [ffov_turn]
    xor bh, bh
    mov si, bx
    shl si, 1
    mov ax, [ffs_t]
    sub ax, [ffov_dnext + si]
    js .r
    push si
    call ffov_try
    pop si
    jc .r
    mov ax, [ffs_t]             ; (out of the view, or as it should be)
    mov [ffov_dnext + si], ax
.r:
    ret
.half:                          ; THE REST of the one begun, or a part of who stands: when the image has the
    mov dx, [ffov_left]         ; time; or, of what goes with the ball and of who stands, whatever the time in
    mov al, [ffov_hwait]        ; the third (and the diver asks for less in each)
    mov ah, 700 / 256
    mul ah
    mov ah, al
    xor al, al
    neg ax
    add ax, FFOV_CREST
    cmp byte [ffov_half], 80h | FFOV_SDIVER
    je .want
    mov ax, FFOV_CREST
    cmp byte [ffov_half], 80h
    jae .want
    mov ax, FFOV_CPART
    test byte [ffov_need], FFOVD_RUSH
    jnz .rest
.want:
    cmp dx, ax
    jae .rest
    inc byte [ffov_hwait]
    mov al, FFOV_LATE + 1
    cmp byte [ffov_half], 80h | FFOV_SPUFF
    je .wait
    mov al, FFOV_LATED + 1
    cmp byte [ffov_half], 80h
    jae .loosed
    cmp byte [ffov_bwait], FFOV_LATEB ; (his next part at once, when he has waited so long already)
    jae .rest
    jmp short .wait
.loosed:
    mov al, FFOV_LATE + 1
    cmp byte [ffov_pic], 0FFh
    je .wait
    mov al, FFOV_LATED + 1      ; (a swimmer's: and what goes with the ball does not wait for him)
    cmp byte [ffe_hot], 0       ; (...but the diver's no longer than else)
    je .cold
    cmp byte [ffov_half], 80h | FFOV_SDIVER
    je .cold
    add al, FFOV_LATED
.cold:
    test byte [ffov_need], FFOVD_PUFF
    jnz .puffs
    cmp byte [ffov_half], 80h | FFOV_SDIVER ; (one who was begun because he had waited so long waits no longer for the rest)
    jne .wait
    mov dx, [ffs_t]
    sub dx, [ffov_dnext]
    cmp dx, FFOV_BEATL
    jl .wait
.puffs:
    mov al, FFOV_LATE + 1       ; (but his own rest goes first: dropped for every splash, he was begun four times)
    cmp byte [ffov_half], 80h | FFOV_SDIVER
    je .wait
    mov byte [ffov_hwait], 0
    and byte [ffov_need], ~FFOVD_HALF
    jmp .puff
.wait:
    cmp [ffov_hwait], al
    jb .r1
.rest:
    mov byte [ffov_hwait], 0
    mov ax, FFV_LOOSE << 8 | FFLO_REST
..@ffo_t_ro0:
    FFE_VCALL FFV_POSE
..@ffo_t_ro1:
    cmp al, 4
    je .r1
    and byte [ffov_need], ~FFOVD_HALF
    or al, al                   ; (0: it was dropped, and what is there is as it was)
    jz .r1
    mov bl, [ffov_half]
    xor bh, bh
    mov al, [ffov_bnew]
    or bl, bl
    js .loose
    mov [ffov_bshow + bx], al
    mov byte [ffov_bwait], 0
    cmp bl, FFOV_BLID           ; (WHAT LIES OVER HIM, and he shut his mouth again before it was whole: 0 was asked for,
    jb .his                     ; for nothing lay there yet, and 0's picture is not of him as he is now. The one of this
    cmp byte [ffov_bwant + bx], 0 ; pair in which he is as he was drawn)
    jne .r1
    dec ax
    or al, 1
    mov [ffov_bwant + bx], al
    ret
.his:
    cmp bl, FFOV_BMORAY         ; (he is drawn anew, and what lay over him is not there)
    jne .r1
    xor ax, ax
    mov [ffov_bshow + FFOV_BLID], ax
    mov [ffov_bwant + FFOV_BLID], ax
.r1:
    ret
.loose:
    and bl, 7Fh
    mov cx, [ffov_nx]
    mov dx, [ffov_ny]
    mov si, bx
    shl si, 1
    jmp ffov_asks.shown
; PIT counts that each wants to have before the sync: what it takes nine times of ten ON AN OTI-037C, which holds the bus
; six clocks a byte, and what comes after it (FLIPPER-SPEC 126.5). They were a PVGA1A's, with a third over for most
FFOV_CMOUTH equ FFOV_AFTER + 3600
FFOV_CWHOLE equ FFOV_AFTER + 9800 ; ...a loose thing's making, in one image...
FFOV_CHALF  equ FFOV_AFTER + 5000 ; ...its cell alone; the plate kept, and it drawn
FFOV_CREST  equ FFOV_AFTER + 5100
FFOV_CBOX   equ FFOV_AFTER + 4800 ; ...who stands, begun: his cell, off the glass. IT TAKES 7,200, and an image that begins
                                ; one with less is late: with 7,200 asked for the boy stood for 0.97 s where he had for 0.69...
FFOV_CPART  equ FFOV_AFTER + 4500 ; ...and a part of him

; ffov_try_mouth - his mouth as [ffov_mouth] has it, whole. CF = 1: it was drawn. Clobbers all but DS
ffov_try_mouth:
    mov ax, [ffe_cam]           ; is the view near it, and he up there?
    cmp ax, FFOV_MOUTHY - 200 - 30
    jl .no
    cmp ax, FFOV_MOUTHY + 17 + 30
    jg .no
    cmp byte [ffov_eye], FFON_EYES + 3
    jne .up
    cmp byte [ffov_pic + FFOV_SPEEK], 0FFh
    jne .no
.up:
    mov dl, [ffov_mouth]
    add dl, FFOVP_MOUTH
    and byte [ffov_need], ~FFOVD_MOUTH
    mov byte [ffov_mwait], 0
    cmp dl, [ffov_pic + FFOV_SMOUTH]
    je .no
    mov [ffov_pic + FFOV_SMOUTH], dl
    and byte [ffov_need], ~FFOVD_HALF ; (another asking drops what is half made)
    xor dh, dh
    mov ax, FFV_LOOSE << 8 | FFOV_SMOUTH
    mov cx, FFOV_MOUTHX
    mov si, FFOV_MOUTHY
..@ffo_t_mo0:
    FFE_VCALL FFV_POSE
..@ffo_t_mo1:
    stc
    ret
.no:
    clc
    ret

; ffov_try_box - the first of those who stand that is to be another: made in its cell in this image, a
; part of it in each that has the time, and on the glass when it is whole. CF = 1: begun
ffov_try_box:
    test byte [ffov_need], FFOVD_RUSH
    jnz .now
    cmp byte [ffov_bwait], FFOV_LATEB
    jae .now
    cmp word [ffov_left], FFOV_CBOX
    jb .no
.now:
    xor bx, bx
.b:
    mov al, [ffov_bwant + bx]
    cmp al, [ffov_bshow + bx]
    jne .this
.next:
    inc bx
    cmp bl, FFOV_NBOX
    jb .b
    and byte [ffov_need], ~(FFOVD_BOX | FFOVD_RUSH)
.idle:
    mov byte [ffov_bwait], 0
.no:
    clc
    ret
.this:
    cmp bl, FFOV_BCRAB          ; (who sits there and breathes has time)
    jae .calm
    cmp bl, FFOV_BLAD           ; (the boy is glad, or himself again, or has a fish: that has time)
    jb .met
    cmp bl, FFOV_BLINE
    ja .met
    cmp al, 1
    je .met
.calm:
    and byte [ffov_need], ~FFOVD_RUSH
    cmp word [ffov_left], FFOV_CBOX
    jae .met
    cmp bl, FFOV_BCRAB
    jae .idle
    cmp byte [ffov_bwait], FFOV_LATEB
    jb .no
.met:
    mov [ffov_bnew], al
    mov [ffov_half], bl
    mov si, bx
    shl si, 1
    shl si, 1
    shl si, 1
    add al, [ffov_boxat + 4 + si]
    mov dl, al
    xor dh, dh
    mov cx, [ffov_boxat + si]
    mov si, [ffov_boxat + 2 + si]
    mov ax, FFV_LOOSE << 8 | FFLO_HALF | FFOV_SBOX
    push bx
..@ffo_t_bo0:
    FFE_VCALL FFV_POSE
..@ffo_t_bo1:
    pop bx
    cmp al, 1
    jne .next                   ; (something lies on it: it waits)
    or byte [ffov_need], FFOVD_HALF
    stc
    ret

; ffov_try_puff - what goes with the ball, or falls, or splashes; and a gull's feathers before them.
; CF = 1: something was asked for. Clobbers all but DS
ffov_try_puff:
    mov bx, FFOV_SPUFF
    cmp byte [ffov_feather], 0
    je .water
    mov ax, [ffs_t]             ; three pictures, a tenth each less a little
    sub ax, [ffov_ft]
    cmp ax, 3 * 13
    jae .gone
    mov cl, 13
    div cl
    add al, FFOVP_FEATHER
    push ax
    mov cx, [ffov_fx]
    mov dx, [ffov_fy]
    call ffo_goes.at
    pop ax
    mov ah, FFV_LOOSE
    jmp short .ask
.gone:
    mov byte [ffov_feather], 0
.water:
    push bx
    mov al, FFOG_PUFF
    call ffo_goes
    pop bx
    cmp al, 0FFh
    je .none
    add al, FFOVP_PUFF
.ask:
    cmp word [ffov_left], FFOV_CHALF
    jae .time
    cmp al, [ffov_pic + bx]     ; (what is to come, or another picture, waits two images and no more)
    je .no
    inc byte [ffov_pwait]
    cmp byte [ffov_pwait], FFOV_LATE + 1
    jb .no
.time:
    mov byte [ffov_pwait], 0
    jmp ffov_asks
.none:
    cmp [ffov_pic + bx], al
    jne .ask1
    and byte [ffov_need], ~FFOVD_PUFF ; (none, and none there: till something happens)
.no:
    clc
    ret
.ask1:
    jmp ffov_asks

; ffov_try_peek - his head under the board. CF = 1: asked for
ffov_try_peek:
    mov bx, FFOV_SPEEK
    mov ah, [ffov_pic + FFOV_SPEEK]
    cmp ah, 0FFh
    je .n
    cmp byte [ffov_seen], FFOV_STAYS
    jae .n
    inc byte [ffov_seen]
.n:
    mov cx, [ffe_cam]
    cmp cx, FFOC_HIDES          ; (no two of him)
    jb .away
    cmp cx, 400
    ja .away
    mov al, [ffo_peek]
    sub al, 1
    jbe .up
    cmp byte [ffo_side], 0
    je .left
    add al, 4
.left:
    add al, FFOVP_PEEK - 1
    cmp ah, 0FFh                ; (HE COMES ONLY ON THE WAY DOWN: an image that had no time for it may
    jne .have                   ; have been that of his way back; and seen, he stays half a second)
    cmp byte [ffo_back], 0
    jne .away
    mov byte [ffov_seen], 0
    jmp short .have
.up:
    cmp ah, 0FFh
    je .done
    cmp byte [ffov_seen], FFOV_STAYS
    jae .away
    mov al, ah
.have:
    cmp al, 0FFh
    je .ask
    cmp al, ah                  ; (as he is: nothing to wait for)
    je .no
    cmp word [ffov_left], FFOV_CHALF
    jae .ask
    inc byte [ffov_kwait]       ; (HE WAITS AS WHAT GOES WITH THE BALL DOES: he comes on its way down and no other time. He
    cmp byte [ffov_kwait], FFOV_LATE + 1 ; had no longest wait, and what let him come in most of his dives was an image
    jb .no                      ; told wrongly that it was late)
.ask:
    mov byte [ffov_kwait], 0
    mov cx, 144
    mov dx, 322
    call ffov_asks
    jnc .no
    FFOV_WAKE GAZE              ; (and his eyes up here shut, or open again)
    stc
    ret
.away:
    mov al, 0FFh
    cmp ah, al
    jne .ask
.done:
    cmp byte [ffo_peek], 0
    jne .no
    and byte [ffov_need], ~FFOVD_PEEK
.no:
    clc
    ret

; ffov_try - slot BX, the diver, the shoal or the bottle: where it goes now. CF = 1: it was asked for
ffov_try:
    mov si, bx
    shl si, 1
    shl si, 1
    mov ax, [ffe_cam]           ; is the view near its lines?
    cmp ax, [ffov_view + si]
    jb .away
    cmp ax, [ffov_view + si + 2]
    jbe .near
.away:                          ; ONE THAT IS LEFT BEHIND GOES
    mov al, 0FFh
    cmp [ffov_pic + bx], al
    jne ffov_asks
.stays:
    clc
    ret
.near:
    cmp bl, FFOV_SSHOAL
    jne .goes
    mov al, [ffov_fry]          ; (met: it stays, till its colours are the water's)
    dec ax
    cmp al, FFON_FRY - 1
    jb .stays
.goes:
    push bx
    mov al, bl
    add al, FFOG_DIVER
    call ffo_goes
    pop bx
    cmp al, 0FFh
    je ffov_asks
    cmp bl, FFOV_SSHOAL
    ja .n5
    jb ffov_asks                ; (the diver's pictures are the first)
    mov ah, FFOVP_SHOAL         ; the shoal: whole, or the half of it that is out of the rocks
    cmp cx, 278
    jg .left
    cmp cx, byte 45
    jge .shoal
    mov ah, FFOVP_LEAD + 4
    cmp cx, byte 25
    jl .away
    jmp short .shoal
.left:
    mov ah, FFOVP_LEAD
    cmp cx, 300
    jg .away
.shoal:
    add al, ah
    jmp short ffov_asks
.n5:
    add al, FFOVP_BOTTLE
    ; falls into ffov_asks
; ffov_asks - slot BX is to show picture AL (0FFh: away) at CX, DX: whole, or, in an image that has not the
; time, its cell in this one and the rest in the next that has. CF = 1: it was asked for, CF = 0: it does
; already, or it may not lie there now. Clobbers all but DS
ffov_asks:
    mov si, bx
    shl si, 1
    mov ah, [ffov_pic + bx]     ; what it shows
    cmp al, ah
    jne .ask
    cmp al, 0FFh
    je .r1
    cmp dx, [ffov_y + si]
    jne .ask
    mov di, cx
    sub di, [ffov_x + si]
    inc di
    cmp di, byte 2              ; (a pixel to one side is not worth it)
    jbe .r1
.ask:
    cmp bl, FFOV_SSHOAL         ; NO FARTHER THAN HIS CELL HOLDS both places: one that is late catches up, and
    ja .there                   ; is never away for it
    cmp ah, 0FFh
    je .there
    cmp al, 0FFh
    je .there
    push ax
    push cx
    mov di, FFOV_FARX
    mov cl, al                  ; (one that has turned round has his place elsewhere in his picture)
    mov al, ah
    mov bp, FFOV_LEFTS
    shr bp, cl
    mov cl, al
    mov ax, FFOV_LEFTS
    shr ax, cl
    xor ax, bp
    test al, 1
    jz .same
    mov di, FFOV_FART
.same:
    pop ax
    mov cx, [ffov_x + si]
    call .near
    xchg ax, dx
    mov dx, cx
    mov cx, [ffov_y + si]
    mov di, FFOV_FARY
    call .near
    xchg cx, dx
    pop ax
.there:
    push bx
    push si
    push ax
    push cx
    push dx
    mov si, dx
    mov dl, al
    xor dh, dh
    mov ah, FFV_LOOSE
    cmp al, 0FFh                ; (one that goes is one asking)
    mov al, bl
    je .all
    cmp word [ffov_left], FFOV_CWHOLE
    jae .all
    or al, FFLO_HALF
.all:
..@ffo_t_lo0:
    FFE_VCALL FFV_POSE
..@ffo_t_lo1:
    cmp al, 1
    je .begun
    cmp al, 2
    pop dx
    pop cx
    pop ax
    pop si
    pop bx
    je .held
    jb .shown
    mov al, 0FFh                ; (too far for its cell: away, and there in its next)
.shown:
    cmp bl, FFOV_SBOTTLE        ; (who swims has his beat)
    ja .sh1
    mov di, [ffs_t]
    add di, FFOV_BEAT
    mov [ffov_dnext + si], di
.sh1:
    mov [ffov_pic + bx], al
    mov [ffov_x + si], cx
    mov [ffov_y + si], dx
    stc
    ret
.begun:
    pop word [ffov_ny]
    pop word [ffov_nx]
    pop ax
    pop si
    pop bx
    mov [ffov_bnew], al
    or bl, 80h
    mov [ffov_half], bl
    or byte [ffov_need], FFOVD_HALF
    stc
    ret
.near:                          ; CX, no farther than DI from it to AX
    push ax
    sub ax, cx
    cmp ax, di
    jle .ne1
    mov ax, di
.ne1:
    neg di
    cmp ax, di
    jge .ne2
    mov ax, di
.ne2:
    add cx, ax
    pop ax
    ret
FFOV_FARX   equ 14
FFOV_FART   equ 6
FFOV_LEFTS  equ 0000010011010011b ; the diver's pictures in which he goes to the left
FFOV_FARY   equ 16
%if FFOV_SDIVER != 0
 %error "ffov_draws: the diver is slot 0"
%endif
.held:                          ; (TWO MEET, or a flipper under it is on its way: it stays as it is)
.r1:
    clc
    ret

; ffov_fins - every image, first: A FLIPPER THAT CHANGES POSE writes its own addresses, and what lies
; over them would have holes, and keep a plate that is no more: it goes, in the same image (what is
; taken away is paid before the flippers), and is back with its next asking. (Nothing is made over one
; in the image it changes in: the module sees to that, and drops what is half made over one.) Clobbers
; all but DS
ffov_fins:
    mov byte [ffov_went], 0
    cmp byte [ffe_posed], 0     ; (none has since the display last asked)
    je .r
    push ds
    pop es
    mov si, ffe_pose
    mov di, ffov_poses
    mov cx, 8
    mov ax, [ffov_pic]          ; (the four that may lie by one: none is there)
    and ax, [ffov_pic + 2]
    inc ax
    jnz .there
    rep movsw
.r:
    ret
.there:
    repe cmpsw
    je .r
    mov byte [ffov_chg], 0
    mov si, ffe_pose
    mov di, ffov_poses
    mov cx, 8
.f:
    shr byte [ffov_chg], 1      ; (flipper 0's bit comes down to the lowest)
    cmpsw
    je .n
    mov ax, [si - 2]
    mov [di - 2], ax
    or byte [ffov_chg], 80h
.n:
    loop .f
    mov bx, FFOV_SPUFF
.s:
    cmp byte [ffov_pic + bx], 0FFh
    je .sn
    mov si, bx
    shl si, 1
    mov cx, [ffov_x + si]
    mov dx, [ffov_y + si]
    call ffov_meets
    jnc .sn
    push bx                     ; slot BX's is taken away
    mov byte [ffov_pic + bx], 0FFh
    inc byte [ffov_went]        ; (nothing else is asked for in this image: what goes is owed, and another
    mov ax, bx                  ; asking pays it at once, behind the back of a ball that lies on it)
    mov ah, FFV_LOOSE
    mov dx, 0FFh
    and byte [ffov_need], ~FFOVD_HALF ; (another asking: what is half made is dropped)
    FFE_VCALL FFV_POSE
    pop bx
.sn:
    dec bx
    jns .s
    ret

; ffov_meets - CF = 1: a thing of slot BX at CX, DX lies by a flipper of [ffov_chg]. Clobbers AX, SI, DI
ffov_meets:
    push bx
    push cx
    push dx
    shl bx, 1
    mov al, [ffov_halves + bx]  ; its box: from CX, DX, and SI, DI wide and high
    mov bl, [ffov_halves + 1 + bx]
    xor ah, ah
    xor bh, bh
    sub cx, ax
    sub dx, bx
    shl ax, 1
    shl bx, 1
    mov [ffov_bw], ax
    mov [ffov_bh], bx
    mov bl, [ffov_chg]
    mov si, [ffe_l + FFL_FLIP]
    add si, byte FFJ_FLIP - FFJF_SIZE
.f:
    add si, byte FFJF_SIZE
    shr bl, 1
    jnc .n
    mov ax, [si + FFJF_X]       ; (addresses: four pixels)
    shl ax, 1
    shl ax, 1
    sub ax, cx                  ; the flipper's first from the thing's: under its width, and over the
    cmp ax, [ffov_bw]           ; flipper's own the other way
    jge .n
    mov di, [si + FFJF_W]
    shl di, 1
    shl di, 1
    add ax, di
    jle .n
    mov ax, [si + FFJF_Y]
    sub ax, dx
    cmp ax, [ffov_bh]
    jge .n
    add ax, [si + FFJF_H]
    jle .n
    stc
    jmp short .r
.n:
    or bl, bl
    jnz .f
.r:
    pop dx
    pop cx
    pop bx
    ret

; ffov_time - DX = the PIT counts there are to this frame's sync, 0 if none, less the display's own; AX = those gone
; since the last. Clobbers nothing else
ffov_time:
    call ffov_sync
ffov_shows:                     ; (DX, less that: a clip or a page that is being drawn is still to have its part
    cmp word [ffe_clipq], 0FFFFh ; of the image)
    jne .less
    cmp byte [ffg_st], FFG_LIVE
    je .r
.less:
    sub dx, FFOV_DISP
    jae .r
    xor dx, dx
.r:
    ret
; ffov_sync - ...and all of them
ffov_sync:
    call ffe_wnow
    jc .far
    mov dx, [ffe_k + FFK_REFP]
    test byte [ffe_set], FFS_RATE2
    jnz .one
    shl dx, 1
.one:
    sub dx, ax
    jae .r
.none:
    xor dx, dx
.r:
    ret
.far:
    mov ax, 0FFFFh              ; (over a tick)
    jmp short .none

; ffov_turns - ffturn.inc's: the same, less what the whale's column is still to take of the image
FFOV_TURNS  equ 208
FFOV_CALMS  equ 10
ffov_turns:
    call ffov_time
    cmp byte [ffov_jet], 0
    je .r
    sub dx, FFOV_CJET
    jae .least
    xor dx, dx
.least:                         ; (but two runs whatever there is: the view is on its way up for certain, and what is not there when
    cmp dx, TURN_REST + 2 * TURN_COST ; the pair comes into it goes in one image, 60k clocks)
    jae .r
    cmp word [ffe_cam], FFOV_TURNS ; (from here on: over it a display's rows are made ready)
    ja .r
    mov dx, TURN_REST + 2 * TURN_COST
    cmp byte [turn_for], 0      ; ...and the right one's first when the left is not there to be seen
    je .r
    cmp word [ffe_pose + TURN_F], FIN_AWAY
    jne .r
    mov al, [ffo + FFO_TURN + FFTN_NEED + FFTN_NSIZE]
    cbw
    cmp word [turn_left], FFTN_MOST ; (before the first of all: they go round to the left's)
    jne .r
    mov [turn_next], ax
.r:
    ret

    align 2, db 0
ffov_view:                      ; the views the diver, the shoal, the bottle may be in, or come into: from, to
    dw 110, 440, 160, 440, 50, 350
ffov_halves:                    ; ...and as much of a slot's things, from their places, or more
    db 29, 10, 27, 19, 18, 7, 27, 32, 38, 38
ffov_boxat:                     ; where who stands stands: x, line, its first picture, its last line and 1
    dw 240, 559, 52, 595
    dw 256, 515, 55, 560
    dw 148, 77, 59, 97
    dw 144, 211, 62, 246
    dw 28, 532, 67, 578
    dw 216, 167, 70, 184
    dw 204, 113, 72, 155
    dw 196, 163, 76, 191
    dw 56, 166, 78, 183
    dw 136, 593, 81, 621
    dw 272, 285, 83, 295
    dw 284, 529, 85, 541
    dw 276, 542, 89, 555
ffov_poses: times 8 dw 0
ffov_x:     times FFOV_N dw 0   ; where each is, and what it shows
ffov_y:     times FFOV_N dw 0
ffov_next:  times FFOVW_N dw 0  ; when each is to be asked: the model's steps, the low word
ffov_wheel: times 32 dw 0       ; ...and the four steps that is in: a bit each
ffov_due:   dw 0                ; those who are asked whatever the wheel says
ffov_bits:
%assign ffov_i 0
%rep FFOVW_N
    dw 1 << ffov_i
 %assign ffov_i ffov_i + 1
%endrep
ffov_at:    db 0                ; the word the last image ended with
    align 2, db 0
ffov_ax:    dw 0                ; ffov_set's
ffov_left:  dw 0                ; ffov_draws: the counts there were
ffov_ladt:  dw 0                ; till when the boy does what he does (0: nothing)
ffov_ladp:  db 0                ; ...and his picture
ffov_glint: db 0                ; looks at the gold
ffov_dnext: dw 0, 0, 0          ; when the diver, the shoal, the bottle has its next picture
ffov_spl:   dw 0                ; the last splash, ...
ffov_splt:  dw 0                ; ...and the last that was one
ffov_fint:  dw 0                ; since when [ffov_fin] waits
ffov_lookt: dw 0                ; till when he has the face that something gave him; 0: his own
ffov_pelt:  dw 0                ; ...and the pelican
ffov_fx:    dw 0                ; the feathers: where, since when
ffov_fy:    dw 0
ffov_ft:    dw 0
ffov_bw:    dw 0                ; ffov_meets
ffov_bh:    dw 0
ffov_nx:    dw 0                ; the loose thing that is begun: where it will be
ffov_ny:    dw 0
ffov_mouth: db 0                ; the mouth he is to have...
ffov_lid:   db 0                ; ...and his lids (FFOVL_*), with that face
ffov_eye:   db 0                ; what his eyes do, 0 to 15
ffov_looks: db 0                ; looks since he blinked
ffov_blinks: db 0               ; ...and the pelican
ffov_pel:   db 0                ; his picture while [ffov_pelt] lasts
ffov_wings: db 0                ; the gulls': 1, down
ffov_lap:   db 0FFh             ; where they are on the glass
ffov_feather: db 0
ffov_fin:   db 0FFh             ; a flipper's bit is 0: it is won, and who had it still shows it (fin_show)
ffov_mwait: db 0                ; images his mouth has waited,
ffov_bwait: db 0                ; ...who stands,
ffov_kwait: db 0                ; ...his head,
ffov_hwait: db 0                ; ...the rest of what is begun,
ffov_pwait: db 0                ; ...what goes with the ball
ffov_need:  db 0                ; FFOVD_*
ffov_went:  db 0                ; ...and that a thing was taken away for one
ffov_chg:   db 0                ; ffov_fins: the flippers that change pose in this image, a bit each
ffov_one:   db 0                ; one of those that may wait has gone in this image, or none may
ffov_tell:  db 0                ; the lamps or the light are new: the module is to compare all of it
ffov_fry:   db 0                ; ffov_fish
ffov_timed: db 0                ; a timer of ffo_tm's runs
ffov_jet:   db 0                ; the whale's column stands...
%ifndef FFV_STEADY
ffov_calms: db 0                ; images that nobody moves in yet, for a flipper has
%endif
ffov_swept: db 0                ; ...nobody is left where it comes by...
ffov_flow:  db 0                ; ...and which of its three colours is where
ffov_seen:  db 0                ; images since his head came under the board, to FFOV_STAYS
ffov_turn:  db 1                ; the shoal's, or the bottle's
ffov_half:  db 0                ; the box that is begun, or 80h and the loose thing's slot...
ffov_bnew:  db 0                ; ...and what it will show
ffov_bwant: times FFOV_NBOX db 0
ffov_bshow: times FFOV_NBOX db 0
ffov_pic:   times FFOV_N db 0FFh
%if ffov_lid != ffov_mouth + 1
 %error "ffov_event writes the mouth and the lid as one"
%endif
    align 2, db 0
