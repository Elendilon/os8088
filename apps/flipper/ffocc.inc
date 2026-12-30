; =============================================================================
; os8088 - apps/flipper/ffocc.inc - EIGHT WAYS' CAST (FLIPPER-SPEC 120.16): who looks how, and
; what goes about where. surf/ocast.py's rule, held to it by tests/flipper/ffo6.py; what a
; card draws of it is ffocx.inc's. (A VGA's is ffocv.inc's own: it takes from here the timers an
; event starts, where a loose thing is, his head under the board and the lift.) The names
; below are that file's, in its order: tools/ffsurf.py refuses another.
;
;   ffo_cast    once an image, after its steps and the view's move
;   [ffo_ps + FFOX_*]  a box's pose, FFOX_FACE_CALM ..; [ffo_tm + 2 * FFOT_FEEL] steps that
;               the mood [ffo_feel] (FFOFE_*) has left
;   ffo_goes    AL = a slot (FFOG_*) -> AL = its picture (FFOG_GULL_UP ..; 0FFh: it is not
;               there), CX = its place's x, DX = its line, the table's 320 x 640
;   ffo_lift    -> AX = lines a wave moves the view by
; =============================================================================
%macro FFOXB 2-*                ; a box, and its poses
FFOX_%1 equ FFOX_N
 %assign FFOX_N FFOX_N + 1
 %define FFOX_B %1
 %assign FFOX_P 0
 %rep %0 - 1
  %rotate 1
FFOX_%[FFOX_B]_%1 equ FFOX_P
  %assign FFOX_P FFOX_P + 1
 %endrep
%endmacro
%assign FFOX_N 0
    FFOXB FACE, CALM, LEFT, RIGHT, UP, UPLEFT, UPRIGHT, DOWNLEFT, DOWNRIGHT, GRIN, SOUR, SOURER, BLUSH, FRIGHT, GRIT, DUNK, NONE
    FFOXB PELICAN, REST, PUFF1, PUFF2, PUFF3, FLINCH, THROW
    FFOXB PELFIN, THERE, GONE
    FFOXB BOY, IDLE, NOD, HIT, CHEER
    FFOXB BOYFIN, THERE, GONE
    FFOXB CLAM, FIN, PEARL, SHUT
    FFOXB MORAY, OUT, IN, HIT, BARE
    FFOXB BOAT, FIN, GOLD, GLINT
    FFOXB CAR, SHUT, OPEN, IN
    FFOXB SPLAT, NONE, LAND, SIT, RUN, DRIP
    FFOXB PEEK, NONE, L1, L2, L3, L4, R1, R2, R3, R4
    FFOXB FED, NONE, PELICAN, BOY, BOTH
%macro FFOGS 1-*                ; a loose thing's pictures
 %define FFOX_B %1
 %assign FFOX_P 0
 %rep %0 - 1
  %rotate 1
FFOG_%[FFOX_B]_%1 equ FFOX_P
  %assign FFOX_P FFOX_P + 1
 %endrep
%endmacro
    FFOGS GULL, UP, LEVEL, DOWN, HIT, THIEF_UP, THIEF_LEVEL, THIEF_DOWN
    FFOGS DIVER, L0, L1, R0, R1, HIT_L, HIT_R, L0_ONE, L1_ONE, R0_ONE, R1_ONE, HIT_L_ONE, HIT_R_ONE
    FFOGS SHOAL, L0, L1, R0, R1
    FFOGS BOTTLE, B0, B1
%ifdef FFT_VGA                  ; (a VGA's spout is a column, all the way: ffvspout.inc)
    FFOGS PUFF, SPLASH0, SPLASH1, SPLASH2, CREST_R, CREST_L, FLAT, DROP, CONE
%else
    FFOGS PUFF, SPLASH0, SPLASH1, SPLASH2, JET0, JET1, CREST_R, CREST_L, FLAT, DROP, CONE
%endif
FFOG_GULL0  equ 0               ; the slots
FFOG_GULL1  equ 1
FFOG_GULL2  equ 2
FFOG_DIVER  equ 3
FFOG_SHOAL  equ 4
FFOG_BOTTLE equ 5
FFOG_PUFF   equ 6
FFOG_N      equ 7
FFOFE_NONE  equ 0               ; the moods
FFOFE_BLUSH equ 1
FFOFE_WHITE equ 2
FFOFE_HUNT  equ 3
%macro FFOTS 1-*
 %rep %0
FFOT_T_%1 equ FFOT_N
  %assign FFOT_N FFOT_N + 1
  %rotate 1
 %endrep
%endmacro
%assign FFOT_N 0
    FFOTS THROW, BOY, FLINCH, SHUT, MHIT, MIN, DIVER, GULL0, GULL1, GULL2, GRIT, FRIGHT, BLUSH, GRIN, DUNK, SPLASH, FEEL
FFOT_FEEL   equ FFOT_T_FEEL
FFOC_STANDS equ 2               ; tenths a pose stands at the least
FFOC_PEEKS  equ 5               ; the steps of his head under the board
FFOC_HELD   equ 80              ; steps he stays once he is to be seen there
FFOC_SINKS  equ 480             ; units down that the ball will be in half a second, or he does not begin
FFOC_SEA    equ 367 * 64        ; line 306, 64ths
FFOC_CONEG  equ 21              ; an ice cream falls: 64ths every four steps

FFOC_COUNTS equ 5               ; what turns by tenths: [ffo_n]
FFON_NOD    equ 0
FFON_SEVEN  equ 1
FFON_SOUR   equ 2
FFON_GLINT  equ 3
FFON_CHEER  equ 4
%macro FFOC_T 1                 ; ZF = 1: timer %1 has run out
    cmp word [ffo_tm + 2 * FFOT_T_%1], 0
%endmacro

; ffoc_new - a new game. Clobbers AX, CX, DI, ES
ffoc_new:
    push ds
    pop es
    mov di, ffoc_z0
    mov cx, (ffoc_z1 - ffoc_z0) / 2
    xor ax, ax
    rep stosw
    inc byte [ffo_back]
    mov ax, [ffs_t]
    mov [ffoc_was], ax
    ret

; -----------------------------------------------------------------------------
; ffoc_event - AH = an event, AL its argument, its step done. Keeps AX, SI
; -----------------------------------------------------------------------------
ffoc_event:
    push si
    push ax
    push ds                     ; (found by REPNE SCASB, 15 clocks a kind that it is not; an event's own stand
    pop es                      ; together)
    mov dx, ax                  ; (AL = the argument, AH = the event)
    mov al, ah
    mov di, .sets
    mov cx, FFOC_NSETS
    repne scasb
    mov cl, [ffq + FFQ_TENTH]
    mov ax, dx
    jne .set1
.s:
    mov si, di
    sub si, .sets + 1
    shl si, 1
    mov ax, [.setsw + si]       ; AL = a timer, AH = its tenths
    mov bl, al
    and bx, byte 7Fh
    or al, al
    jns .n
    add bl, dl
.n:
    shl bx, 1
    mov al, ah
    mul cl
    mov [ffo_tm + bx], ax
    mov ax, dx
    inc di
    cmp ah, [di - 1]
    je .s
.set1:
    ; HOW HE FEELS
    mov bx, FFOFE_BLUSH | 31 << 8
    cmp ah, FFEV_FIN
    je .feel
    mov bx, FFOFE_WHITE | 24 << 8
    cmp ah, FFEV_LOST
    je .feel
    cmp ah, FFEV_FLAT
    je .feel
    mov bx, FFOFE_HUNT | 33 << 8
    cmp ah, FFEV_STEAL
    je .feel
    cmp ah, FFEV_STIR
    jne .wet
.feel:
    mov [ffo_feel], bl
    mov al, bh
    mul cl
    mov [ffo_tm + 2 * FFOT_FEEL], ax
    mov ax, dx
.wet:
    ; WATER, where something goes in or out of it
    mov bx, FFOC_SEA
    cmp ah, FFEV_SPLASH
    je .ball
    cmp ah, FFEV_PUSH
    je .push
    cmp ah, FFEV_LOST
    je .lost
    cmp ah, FFEV_FED
    je .fed
    cmp ah, FFEV_CAUGHT
    jne .r
    call ffoc_ball              ; (and it lets go of the ice cream)
    mov [ffoc_cone], cx
    mov [ffoc_cone + 2], bx
    mov word [ffoc_cone + 4], -77
    jmp short .r
.ball:
    call ffoc_ball
    mov bx, FFOC_SEA
    jmp short .put
.push:                          ; the side it is kicked from: AL = 1, it goes to the right
    call ffoc_ball
    mov bx, FFOC_SEA
    add cx, 20 * 64
    or al, al
    jz .put
    sub cx, 40 * 64
    jmp short .put
.lost:                          ; at his edge, whoever has it
    mov cx, 50 * 64
    cmp al, 1
    ja .r
    jb .put
    mov cx, 270 * 64
    jmp short .put
.fed:                           ; the shoal is off, every way at once
%ifdef FFT_VGA                  ; (a VGA's flashes where it is, and is gone: ffov_fish)
    jmp short .r
%else
    cmp al, 2
    ja .r
    mov cx, [ffs_shx]
    mov bx, [ffs_shy]
%endif
.put:
    call ffoc_splash
.r:
    pop ax
    pop si
    ret
%define FFOC_A 80h              ; (...the timer so many on, the event's argument)
%macro FFOC_SETS 1              ; an event, a timer, its tenths
    %1 PELICAN, FFOT_T_FLINCH, 8
    %1 PELICAN, FFOT_T_GRIT, 8
    %1 BOY, FFOT_T_BOY, 8
    %1 BOY, FFOT_T_GRIT, 8
    %1 MORAY, FFOT_T_MHIT, 8
    %1 MORAY, FFOT_T_MIN, 22
    %1 MORAY, FFOT_T_GRIT, 8
    %1 BOAT, FFOT_T_GRIT, 8
    %1 DIVER, FFOT_T_DIVER, 8
    %1 GULL, FFOT_T_GULL0 | FFOC_A, 8
    %1 CAUGHT, FFOT_T_GULL0 | FFOC_A, 8
    %1 CAUGHT, FFOT_T_GRIN, 14
    %1 SHUT, FFOT_T_SHUT, 13
    %1 LAUNCH, FFOT_T_THROW, 7
    %1 FIN, FFOT_T_BLUSH, 14
    %1 FIN, FFOT_T_GRIN, 23
    %1 RIDE, FFOT_T_GRIN, 14
    %1 JACKPOT_, FFOT_T_GRIN, 14
    %1 SPOUT, FFOT_T_GRIN, 14
    %1 GOLD, FFOT_T_GRIN, 14
    %1 PEARL, FFOT_T_GRIN, 14
    %1 SCOOP, FFOT_T_THROW | FFOC_A, 7
    %1 SCOOP, FFOT_T_GRIN, 14
    %1 TOSS, FFOT_T_THROW | FFOC_A, 7
    %1 LOST, FFOT_T_FRIGHT, 13
    %1 FLAT, FFOT_T_FRIGHT, 13
    %1 SPLAT, FFOT_T_FRIGHT, 0
    %1 DUNK, FFOT_T_DUNK, 6
    %1 PUSH, FFOT_T_GRIT, 8
%endmacro
%macro FFOC_SET_E 3
    db FFEV_%1
%endmacro
%macro FFOC_SET_W 3
    db %2, %3
%endmacro
.sets:
    FFOC_SETS FFOC_SET_E
FFOC_NSETS  equ $ - .sets
    db 0                        ; (no event)
.setsw:
    FFOC_SETS FFOC_SET_W

; ffoc_splash - water at CX, BX (64ths). Clobbers AX
ffoc_splash:
    mov [ffoc_at], cx
    mov [ffoc_at + 2], bx
    mov al, 3
    mul byte [ffq + FFQ_TENTH]
    mov [ffo_tm + 2 * FFOT_T_SPLASH], ax
    ret

; ffoc_ball - CX, BX = the ball's place, 64ths. Clobbers DX
ffoc_ball:
    push ax
    FO_64 ffs_x
    mov cx, ax
    FO_64 ffs_y
    mov bx, ax
    pop ax
    ret

%ifndef FFT_VGA                 ; (a VGA's cast is ffocv.inc's)
; =============================================================================
; ffo_cast - AN IMAGE. Clobbers all but DS
; =============================================================================
ffo_cast:
..@ffo_t_cast0:
    mov ax, [ffs_t]
    mov dx, ax
    xchg dx, [ffoc_was]
    sub ax, dx                  ; the steps since the last (a clock set back: as many as
    cmp ax, 16                  ; there can be)
    jbe .dt
    mov ax, 16
.dt:
    mov [ffoc_dt], al
    mov dx, ax
    mov si, ffo_tm              ; WHAT EVENTS BEGAN
    mov cx, FFOT_N
    call ffoc_timers
    mov al, [ffoc_tick]         ; WHAT TURNS BY ITSELF, by tenths
    add al, dl
.c:
    cmp al, [ffq + FFQ_TENTH]
    jb .c2
    sub al, [ffq + FFQ_TENTH]
    inc byte [ffo_ten]
    mov bx, FFOC_COUNTS - 1
.k:
    mov ah, [ffo_n + bx]
    inc ah
    cmp ah, [.rounds + bx]
    jb .k1
    xor ah, ah
.k1:
    mov [ffo_n + bx], ah
    dec bx
    jns .k
    jmp short .c
.rounds: db 90, 70, 30, 15, 9
.c2:
    mov [ffoc_tick], al
    cmp word [ffoc_cone], 0     ; AN ICE CREAM falls, and goes in
    je .c3
    mov cl, [ffoc_dt]
    shr cl, 1
    shr cl, 1
.fall:
    mov ax, [ffoc_cone + 4]
    add ax, FFOC_CONEG
    mov [ffoc_cone + 4], ax
    mov bx, [ffoc_cone + 2]
    add bx, ax
    mov [ffoc_cone + 2], bx
    dec cl
    jg .fall
    cmp bx, FFOC_SEA
    jbe .c3
    xor cx, cx
    xchg cx, [ffoc_cone]
    mov bx, FFOC_SEA
    call ffoc_splash
.c3:
    mov ax, [ffe_cam]           ; the view, the table's lines
    cmp word [ffe_k + FFK_KIND], FFK_HERC
    jne .v
    mov dx, 41943               ; (x 0.64)
    mul dx
    xchg ax, dx
.v:
    mov [ffoc_cam], ax
    call ffoc_under
    push ds
    pop es
    mov di, ffoc_want           ; WHAT EACH IS TO SHOW, FFOX_*'s order
    call ffoc_face
    stosb
    call ffoc_others
    mov ax, [ffoc_cam]
    mov [ffoc_cam0], ax
    ; and shows, when what it shows has stood a moment, or it will not wait
    mov al, FFOC_STANDS
    mul byte [ffq + FFQ_TENTH]
    mov dh, al
    mov dl, [ffoc_dt]
    xor bx, bx
.b:
    mov cl, [ffoc_hold + bx]
    sub cl, dl
    jnc .b1
    xor cl, cl
.b1:
    mov [ffoc_hold + bx], cl
    mov al, [ffoc_want + bx]
    mov ah, [ffo_ps + bx]
    cmp al, ah
    je .bn
    or cl, cl
    jz .set
    cmp bl, FFOX_PEEK
    je .set
    mov cl, al
    shl bx, 1
    mov si, [.urgent + bx]
    shr bx, 1
    shr si, cl
    shr si, 1                   ; CF = its bit
    jc .set
    or bl, bl
    jnz .bn
    cmp ah, FFOX_FACE_NONE
    jne .bn
.set:
    mov [ffo_ps + bx], al
    mov [ffoc_hold + bx], dh
.bn:
    inc bx
    cmp bl, FFOX_N
    jb .b
..@ffo_t_cast1:
    ret
.urgent:                        ; a bit a pose
    dw 1 << FFOX_FACE_BLUSH | 1 << FFOX_FACE_FRIGHT | 1 << FFOX_FACE_DUNK | 1 << FFOX_FACE_NONE
    dw 1 << FFOX_PELICAN_FLINCH | 1 << FFOX_PELICAN_THROW
    dw 0
    dw 1 << FFOX_BOY_HIT
    dw 0
    dw 1 << FFOX_CLAM_SHUT
    dw 1 << FFOX_MORAY_HIT
    dw 0, 0, 0, 0, 0

%endif

; ffoc_timers - CX of ffo_tm's from SI on, DX steps less each -> AL = 0: none of them is left. Clobbers
; AX, BL, CX, SI
ffoc_timers:
    xor bl, bl
.t:
    lodsw
    or ax, ax
    jz .n
    sub ax, dx
    ja .t1
    xor ax, ax
.t1:
    mov [si - 2], ax
    or bl, ah
    or bl, al
.n:
    loop .t
    mov al, bl
    ret

; -----------------------------------------------------------------------------
; ffoc_under - HIS HEAD UNDER THE BOARD (ocast.py under()): [ffo_peek], 0 to FFOC_PEEKS steps
; down, the first of them his face gone; and which way he looks. Clobbers all but DS
; -----------------------------------------------------------------------------
FFOC_HIDES  equ 276             ; the first view that has nothing of his eyes any more: their last line is 274
ffoc_under:
    mov si, [ffs_y + 1]         ; SI = the ball's line, whole units
    xor cl, cl                  ; CL = 1: it is loose, and under water
    cmp byte [ffs_state], FFST_PLAY
    jne .f
    cmp byte [ffs_wet], 2
    jne .f
    inc cx
.f:
    mov al, [ffo_deep]
    or cl, cl
    jz .d0
    cmp si, 422                 ; (line 352)
    jle .d0
    add al, [ffoc_dt]
    jnc .d1
    mov al, 0FFh
    jmp short .d1
.d0:
    xor al, al
.d1:
    mov [ffo_deep], al
    mov ax, [ffoc_cam]          ; BL = 1 the view goes down, 0FFh up, 0 it stands
    xor bl, bl
    cmp ax, [ffoc_cam0]
    je .c1
    mov bl, 1
    ja .c1
    neg bl
.c1:
    or cl, cl                   ; HE COMES BACK when it is not, or the view goes up, or it
    jz .back                    ; will be at the surface in half a second
    or bl, bl
    jns .up
    cmp byte [ffo_peek], 0
    jne .back
.up:
    mov ax, [ffs_vy]
    or ax, ax
    jns .dn
    mov dx, 70
    imul dx
    mov al, ah
    mov ah, dl
    add ax, si
    cmp ax, 390
    jge .same
.back:
    mov byte [ffo_back], 1
    jmp short .same
.dn:
    jz .same
    or bl, bl
    js .same
    mov byte [ffo_back], 0
.same:
    mov al, [ffo_peek]
    mov dl, [ffo_back]          ; DL = he goes back: not before he has been seen there for FFOC_HELD
    mov ah, 0                   ; steps (his face above does not wait for it)
    cmp al, 2
    jb .h
    mov ah, [ffoc_held]
    add ah, [ffoc_dt]
    jnc .h1
    mov ah, 0FFh
.h1:
    cmp ah, FFOC_HELD
    jae .h
    mov dl, 0
.h:
    mov [ffoc_held], ah
    or dl, dl
    jz .going
    or al, al                   ; AT ONCE, when his head above is about to be seen
    jz .still
    cmp word [ffoc_cam], 340
    jge .down
    cmp bl, 1
    je .down
    xor al, al
    jmp short .put
.down:
    cmp al, FFOC_PEEKS          ; (from the bottom of it, up)
    jne .on
    mov byte [ffoc_way], 0FFh
    jmp short .on
.going:
    cmp al, FFOC_PEEKS
    je .still
    or al, al
    jnz .on
    cmp word [ffoc_cam], FFOC_HIDES ; (nor while his eyes up there are to be seen)
    jl .still
    cmp byte [ffo_deep], 17     ; he begins when it has been deep for a moment, and will be deeper in
    jb .still                   ; half a second: one that lies by the board or bobs under it brought a
    mov ax, [ffs_vy]            ; second head for a blink
    mov dx, 70
    imul dx
    mov al, ah
    mov ah, dl
    add ax, si
    cmp ax, FFOC_SINKS
    mov al, 0
    jl .still
    mov byte [ffoc_way], 1
.on:
    mov ah, [ffoc_pt]
    add ah, [ffoc_dt]
    cmp ah, 8
    jb .pt
    xor ah, ah
    add al, [ffoc_way]
.pt:
    mov [ffoc_pt], ah
    jmp short .put
.still:
    mov byte [ffoc_pt], 0
.put:
    mov [ffo_peek], al
    mov dx, [ffs_x + 1]         ; WHICH WAY: kept while he is on his way
    mov cx, 160
    or al, al
    jz .x
    cmp al, FFOC_PEEKS
    jne .r
    mov cl, 149
    cmp byte [ffo_side], 0
    je .x1
.x:                             ; (left up to CX)
    mov al, 0
    cmp dx, cx
    jle .s
    inc ax
.s:
    mov [ffo_side], al
.r:
    ret
.x1:
    mov cl, 170
    jmp short .x

%ifndef FFT_VGA
; -----------------------------------------------------------------------------
; ffoc_face - AL = his face (ocast.py face()). Clobbers AH, BX, CX, DX, SI
; -----------------------------------------------------------------------------
ffoc_face:
    mov al, FFOX_FACE_NONE
    cmp byte [ffo_peek], 2      ; (he is to be seen under the board first)
    jb .on
    cmp byte [ffo_back], 0      ; (he turns round: his face above is back from that moment)
    je .r
.on:
    mov cx, [ffs_splat_t]
    jcxz .clean
    FFOC_T GRIT
    jne .clean
    FFOC_T DUNK
    jne .clean
    mov ax, [ffq + FFQ_SPLAT_T]
    sub ax, 26
    cmp cx, ax
    mov al, FFOX_FACE_SOUR
    ja .r
    cmp byte [ffo_n + FFON_SOUR], 10
    jb .r
    inc ax                      ; SOURER
.r:
    ret
.clean:
    mov al, FFOX_FACE_UP
    cmp word [ffs_dropy], 0
    jne .r
    mov al, FFOX_FACE_BLUSH
    FFOC_T BLUSH
    jne .r
    mov al, FFOX_FACE_GRIN
    FFOC_T GRIN
    jne .r
    mov al, FFOX_FACE_FRIGHT
    FFOC_T FRIGHT
    jne .r
    mov cx, [ffq + FFQ_NIP]
    shr cx, 1
    cmp [ffs_nip], cx
    ja .r
    mov al, FFOX_FACE_DUNK
    FFOC_T DUNK
    jne .r
    mov al, FFOX_FACE_GRIT
    FFOC_T GRIT
    jne .r
    cmp byte [ffs_state], FFST_WAIT
    jne .look
    mov al, FFOX_FACE_CALM
    cmp byte [ffo_n + FFON_SEVEN], 12
    jb .r
    mov al, FFOX_FACE_LEFT
    ret
.look:                          ; WHERE THE BALL IS
    mov ax, [ffs_y + 1]
    xor bx, bx
    cmp ax, 306 - 48
    jl .v
    mov bl, 3
    cmp ax, 306 + 36
    jle .v
    mov bl, 6
.v:
    mov ax, [ffs_x + 1]
    cmp ax, 160 - 34
    jl .h1
    cmp ax, 160 + 34
    jle .h
    inc bx
.h1:
    inc bx
.h:
    mov al, [.looks + bx]
    ret
.looks:
    db FFOX_FACE_UP, FFOX_FACE_UPLEFT, FFOX_FACE_UPRIGHT
    db FFOX_FACE_CALM, FFOX_FACE_LEFT, FFOX_FACE_RIGHT
    db FFOX_FACE_CALM, FFOX_FACE_DOWNLEFT, FFOX_FACE_DOWNRIGHT
%if FFOX_FACE_SOURER != FFOX_FACE_SOUR + 1
 %error "ffoc_face: one sour face is the other's next"
%endif

; -----------------------------------------------------------------------------
; ffoc_others - the other boxes' poses to ES:DI, in FFOX_*'s order. Clobbers all but DS
; -----------------------------------------------------------------------------
ffoc_others:
    mov dl, [ffs_got]
    mov al, FFOX_PELICAN_FLINCH ; THE PELICAN; and his fin
    FFOC_T FLINCH
    jne .pel
    cmp byte [ffs_state], FFST_WAIT
    jne .thr
    mov cx, [ffs_charge]
    jcxz .thr
    mov ax, cx                  ; (thirds of the breath)
    shl cx, 1
    add cx, ax
    mov al, FFOX_PELICAN_PUFF1
    mov bx, [ffq + FFQ_PULL_MAX]
    cmp cx, bx
    jbe .pel
    inc ax
    shl bx, 1
    cmp cx, bx
    jbe .pel
    inc ax
    jmp short .pel
.thr:
    mov al, FFOX_PELICAN_THROW
    FFOC_T THROW
    jne .pel
    mov al, FFOX_PELICAN_REST
.pel:
    stosb
    mov al, dl
    and al, 1 << FFOF_PELICAN
    stosb
    mov al, FFOX_BOY_HIT        ; THE BOY; and his
    FFOC_T BOY
    jne .boy
    cmp word [ffs_hang_t], 0
    je .nod
    cmp byte [ffo_n + FFON_CHEER], 5
    jae .boy
    mov al, FFOX_BOY_CHEER
    jmp short .boy
.nod:
    mov al, FFOX_BOY_NOD
    cmp byte [ffo_n + FFON_NOD], 40
    jb .boy
    mov al, FFOX_BOY_IDLE
.boy:
    stosb
    mov al, dl
    shr al, 1
    and al, 1
    stosb
    mov al, FFOX_CLAM_SHUT      ; THE CLAM
    FFOC_T SHUT
    jne .clam
    mov al, FFOX_CLAM_PEARL
    test dl, 1 << FFOF_CLAM
    jnz .clam
    mov al, FFOX_CLAM_FIN
.clam:
    stosb
    mov al, FFOX_MORAY_HIT      ; THE MORAY: wide-eyed, then two eyes in his hole
    FFOC_T MHIT
    jne .mor
    mov al, FFOX_MORAY_IN
    FFOC_T MIN
    jne .mor
    cmp byte [ffo_n + FFON_SEVEN], 12
    jb .mor
    mov al, FFOX_MORAY_BARE
    test dl, 1 << FFOF_MORAY
    jnz .mor
    mov al, FFOX_MORAY_OUT
.mor:
    stosb
    mov al, FFOX_BOAT_FIN       ; THE WRECK
    test dl, 1 << FFOF_BOAT
    jz .boat
    inc ax
    cmp byte [ffo_n + FFON_GLINT], 3
    jae .boat
    inc ax
.boat:
    stosb
    mov al, FFOX_CAR_IN         ; THE GONDOLA
    cmp byte [ffs_state], FFST_HOLD
    jne .car0
    cmp byte [ffs_hold], FFOH_GONDOLA
    je .car
.car0:
    mov al, FFOX_CAR_OPEN
    cmp word [ffs_hang_t], 0
    jne .car
    mov al, FFOX_CAR_SHUT
.car:
    stosb
    mov al, FFOX_SPLAT_NONE     ; WHAT A GULL LET GO
    cmp [ffo_peek], al
    jne .spl
    call ffoc_splat
.spl:
    stosb
    mov al, [ffo_peek]          ; HIS HEAD UNDER THE BOARD
    sub al, 1
    jnc .pk
    xor al, al
.pk:
    jz .pk1
    cmp byte [ffo_side], 0
    je .pk1
    add al, FFOX_PEEK_R1 - FFOX_PEEK_L1
.pk1:
    stosb
    mov al, [ffs_fed]           ; WHO IS FED
    and al, 3
    stosb
    ret

%endif

; ffoc_splat - AL = how what a gull let go lies there, FFOX_SPLAT_*: it lands, sits, and runs down.
; Clobbers AH, BX, CX
ffoc_splat:
    mov al, FFOX_SPLAT_NONE
    mov bx, [ffs_splat_t]
    or bx, bx
    jz .r
    mov cx, [ffq + FFQ_SPLAT_T]
    sub cx, bx                  ; CX = how long it has been there, tenths
    inc ax
    cmp cx, byte 4
    jb .r
    inc ax
    cmp cx, byte 30
    jb .r
    inc ax
    cmp cx, byte 80
    jb .r
    inc ax
.r:
    ret

; =============================================================================
; ffo_goes - A LOOSE THING (ocast.py slot()): AL = its slot -> AL = its picture, 0FFh: it is
; not there, CX = x, DX = line. Clobbers all but DS
; =============================================================================
ffo_goes:
    mov bl, al
    xor bh, bh
    mov ch, [ffo_ten]
    shr ch, 1                   ; CH = fifths of a second
    cmp al, FFOG_DIVER
    je .diver
    ja .n3
    mov si, bx                  ; A GULL
    shl si, 1
    mov al, FFOG_GULL_HIT
    cmp word [ffo_tm + 2 * FFOT_T_GULL0 + si], 0
    jne .g1
    mov al, ch
    add al, bl
    and al, 3
    cmp al, 3
    jne .g0
    mov al, 1
.g0:
    cmp byte [ffs_th], FFOT_FLIES
    jne .g1
    cmp bl, [ffs_thn]
    jne .g1
    add al, FFOG_GULL_THIEF_UP
.g1:
    mov cx, [ffs_gx + si]
    mov dx, [ffs_gy + si]
    jmp .at
.no:
    mov al, 0FFh
    ret
.diver:
    mov bx, [ffs_divel]         ; (which way this leg goes)
    shl bx, 1
    shl bx, 1
    add bx, [ffe_l + FFL_KONST]
    cmp word [bx + FFQ_DIVE], 0
    mov al, FFOG_DIVER_R0
    jg .d1
    mov al, FFOG_DIVER_L0
.d1:
    FFOC_T DIVER
    je .d2
    shr al, 1
    add al, FFOG_DIVER_HIT_L
    jmp short .d3
.d2:
    and ch, 1
    add al, ch
.d3:
    test byte [ffs_got], 1 << FFOF_DIVER
    jz .d4
    add al, FFOG_DIVER_L0_ONE
.d4:
    mov cx, [ffs_dvx]
    mov dx, [ffs_dvy]
    jmp .at
.n3:
    cmp al, FFOG_BOTTLE
    je .bottle
    ja .puff
    mov ax, [ffs_shk]           ; THE SHOAL: they face the way they go
    or ax, ax
    jz .no
    mov dx, [ffq + FFQ_STAY]
    shr dx, 1
    cmp dx, ax
    mov al, 0
    adc al, al                  ; AL = 1: on its way in again
    cmp byte [ffs_shd], 0
    jne .s1
    xor al, 1
.s1:
    and ch, 1
    shl al, 1
    add al, ch
    mov cx, [ffs_shx]
    mov dx, [ffs_shy]
    jmp short .at
.bottle:
    mov cx, [ffs_botx]
    jcxz .no
    mov al, [ffo_ten]
    shr al, 1
    shr al, 1
    and al, 1
    mov dx, FFOC_SEA
    ; falls into .at
.at:                            ; CX, DX 64ths of a unit -> pixels, lines
    push ax
    mov ax, 54613               ; (/ 1.2)
    mul dx
    add dx, byte 32
    add cx, byte 32
    mov al, cl
    mov cl, 6
    shr dx, cl
    mov cl, al
    mov al, 6
.sar:                           ; (SAR CX, 6)
    sar cx, 1
    dec al
    jnz .sar
    pop ax
    ret
.puff:                          ; WHAT GOES WITH THE BALL, or falls, or splashes: one of them
    cmp byte [ffs_state], FFST_CARRY
    jne .loose
    mov bl, [ffs_path]
    mov al, FFOG_PUFF_FLAT
    cmp bl, FFOP_FLAT
    je .withb
    cmp bl, FFOP_RIDE
    je .ride
%ifdef FFT_VGA
    jmp short .loose
%else
    sub bl, FFOP_SPOUTL
    cmp bl, FFOP_SPOUTR - FFOP_SPOUTL
    ja .loose
    mov al, [ffo_ten]           ; the spout
    and al, 1
    add al, FFOG_PUFF_JET0
%endif
.withb:
    push ax
    call ffoc_ball
    pop ax
    mov dx, bx
    call .at
    mov cx, [ffs_x + 1]
    ret
.ride:                          ; the crest it rides on
    mov al, FFOG_PUFF_CREST_R
    cmp word [ffs_dx], 0
    jg .rr
    inc ax
.rr:
    call .withb
    sub cx, byte 4
    cmp al, FFOG_PUFF_CREST_R
    je .rx
    add cx, byte 8
.rx:
    ret
.loose:
    mov dx, [ffs_dropy]
    or dx, dx
    jz .water
    mov dl, dh                  ; THE DROP: the wind has it over the middle of his head as it
    xor dh, dh                  ; comes down
    mov ax, [ffs_dropx]
    mov cl, 6
    shr ax, cl
    sub ax, 160
    mov cl, [ffq + FFQ_DROP_END + 1]
    sub cl, dl
    xor ch, ch
    push dx
    imul cx
    mov cl, 7
    sar ax, cl
    add ax, 160
    xchg ax, cx
    pop dx
    mov al, FFOG_PUFF_DROP
    ret
.water:
    mov bx, [ffo_tm + 2 * FFOT_T_SPLASH]
    or bx, bx
    jz .cone
    mov dl, [ffq + FFQ_TENTH]
    xor dh, dh
    mov al, FFOG_PUFF_SPLASH2
    cmp bx, dx
    jbe .w
    dec ax
    shl dx, 1
    cmp bx, dx
    jbe .w
    dec ax
.w:
    mov cx, [ffoc_at]
    mov dx, [ffoc_at + 2]
    jmp .at
.cone:
    mov cx, [ffoc_cone]
    or cx, cx
    jz .no1
    mov dx, [ffoc_cone + 2]
    mov al, FFOG_PUFF_CONE
    jmp .at
.no1:
    jmp .no

%ifdef FF_TEST
; ffo_tgoes - [ffo_tall] is not 0, the host's: every slot's answer, for tests/flipper/ffo6.py
ffo_tgoes:
    cmp byte [ffo_tall], 0
    je .r
    mov al, FFOG_N - 1
.s:
    push ax
    call ffo_goes
    pop bx
    push bx
    xor bh, bh
    shl bx, 1
    mov [ffo_tgo + bx], al
    mov [ffo_tgo + 2 * FFOG_N + bx], cx
    mov [ffo_tgo + 4 * FFOG_N + bx], dx
    pop ax
    dec al
    jns .s
    call ffo_lift
    mov [ffo_tgo + 6 * FFOG_N], ax
.r:
    ret
ffo_tall:   dw 0
ffo_tgo:    times 3 * FFOG_N + 1 dw 0
%endif

; -----------------------------------------------------------------------------
; ffo_lift - AX = the lines the waves move the view by (ocast.py lift()): a little down as one
; draws near, then up and down with it. Clobbers BX, CX, DX, SI
; -----------------------------------------------------------------------------
ffo_lift:
    xor dx, dx
    mov cl, [ffq + FFQ_TENTH]
    shr cl, 1                   ; CL = a twentieth of a second, steps
    xor si, si
.w:
    mov ax, [ffs_wave + si]
    or ax, ax
    jz .n
    sub ax, [ffq + FFQ_COME]
    mov bx, ax
    mov al, 23
    mul cl
    add ax, bx                  ; (steps since 1.15 s before it is here)
    js .n
    div cl
    cmp al, FFOC_LIFTN
    jae .n
    xor ah, ah
    mov bx, ax
    test byte [ffs_wavef + si], FFOW_BIG
    jz .s
    add bx, byte FFOC_LIFTN
.s:
    mov al, [.lines + bx]
    cbw
    add dx, ax
.n:
    xor si, 2
    jnz .w
    xchg ax, dx
    ret
FFOC_LIFTN  equ 43
.lines:
    db 0, -1, -1, -1, -1, -2, -2, -2, -2, -2, -2, -2, -2, -1, -1, -1, -1, 0, 0, 1, 2, 3
    db 3, 3, 3, 3, 3, 3, 3, 2, 2, 1, 1, 0, 0, 0, 0, -1, -1, -1, 0, 0, 0, -1
    db -2, -3, -3, -4, -5, -5, -6, -6, -6, -6, -5, -5, -4, -3, -3, -2, -1, 1, 3, 5, 7, 8
    db 9, 9, 9, 9, 8, 7, 6, 5, 3, 2, 1, 0, -1, -1, -1, -2, -1, -1, -1, 0

    align 2, db 0
ffoc_was:   dw 0                ; the model's clock as it was last seen
ffoc_z0:                        ; zeroed by a new game
ffo_tm:     times FFOT_N dw 0   ; what an event began: steps left (FFOT_T_*)
ffoc_cone:  dw 0, 0, 0          ; an ice cream: x (0 none), y, 64ths, its speed
ffoc_at:    dw 0, 0             ; the splash's place
ffoc_cam:   dw 0                ; the view's line, the table's; and the image's before
ffoc_cam0:  dw 0
ffoc_dt:    db 0                ; the steps of this image
ffoc_tick:  db 0                ; ...over a tenth of a second
ffo_ten:    db 0                ; tenths
ffo_n:      times FFOC_COUNTS db 0
ffo_ps:     times FFOX_N db 0   ; WHAT EACH BOX SHOWS (FFOX_*)
ffoc_want:  times FFOX_N db 0   ; ...would...
ffoc_hold:  times FFOX_N db 0   ; ...and how long it stays as it is
ffo_feel:   db 0                ; his mood (FFOFE_*), while FFOT_FEEL has some left
ffo_peek:   db 0                ; steps down, 0 to FFOC_PEEKS
ffo_side:   db 0                ; ...looking right
ffo_back:   db 0                ; ...on his way up
ffo_deep:   db 0                ; steps the ball has been deep
ffoc_way:   db 0
ffoc_pt:    db 0
ffoc_held:  db 0                ; steps he has been there to be seen
    align 2, db 0
ffoc_z1:
