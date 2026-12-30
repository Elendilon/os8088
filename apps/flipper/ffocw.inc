; =============================================================================
; os8088 - apps/flipper/ffocw.inc - WHAT EIGHT WAYS' DISPLAYS SHOW (FLIPPER-SPEC 120.11):
; which page, the messages, the figures, the clips and the view that frames them. The rule
; is surf/oshow.py, which tests/flipper/ffo3.py holds this to, image by image. Its clock is
; the model's steps, so a pause stops it. ffpages.inc draws the pages.
;
; ONE CANVAS, TWO THINGS TO SAY: the blimp says what to do next, the television has its own
; face. No view has any of both, so the canvas is the one's the view is coming to
; ([ffow_side]), and it changes over half way between them, where neither is seen.
; =============================================================================
%define FFG_VAL ffow_val
%define FFG_SLOT ffow_slot
FFG_LONG    equ FFWV_BALL
%define FFG_PIECES               ; (its words by pieces: a line of large letters is 4,200 counts, and an image has 1,000 to 5,000 left)
%define FFG_WHOLE ffow_going    ; (a page goes to the glass whole: ZF = 0, one is on its way there)
FFG_WORDS   equ FFWV_FIN
FFOW_TURNS  equ 4               ; images
FFOW_ONE    equ 2600            ; counts: any one piece of a page
FFOW_LEAST  equ 5300            ; counts: the dearest thing on a page, its large letters
%include "ffpages.inc"

FFOW_PAGE   equ 0               ; a message: its page, its rank,
FFOW_RANK   equ 1
FFOW_LEFT   equ 2               ; the steps it has left,
FFOW_UP     equ 4               ; ...and has been up,
FFOW_WAIT   equ 6               ; ...and has waited for a view with a display in it;
FFOW_PTS    equ 8               ; its figure, a dword,
FFOW_ARG    equ 12              ; and what else it says: whose, how many
FFOW_SIZE   equ 14
FFOW_NONE   equ 0FFh
FFOW_GRACE  equ 3               ; seconds one waits, at most

; ffow_new - a new game (and the launch): nothing said, nothing kept
ffow_new:
    push ds
    pop es
    mov di, ffow_z0
    mov cx, (ffow_z1 - ffow_z0) / 2
    xor ax, ax
    rep stosw
    mov [ffe_fit], al
    call ffow_sums
    ; falls into ffow_clear
; ffow_clear - nothing is said any more. Keeps every register
ffow_clear:
    mov byte [ffow_m + FFOW_PAGE], FFOW_NONE
    mov byte [ffow_then], FFOW_NONE
    ret

; =============================================================================
; THE EVENTS: ffow_event - AH = an event, AL its argument, its step done (FFTH_EVENT).
; Clobbers all but AX, SI, DS, SP
; =============================================================================
ffow_event:
    push si
    push ax
    mov [ffow_arg], al
    mov bl, ah
    xor bh, bh
    shl bx, 1
    call [.tab + bx]
    pop ax
    pop si
.none:
    ret
%macro FFOW_EV 2
 %if FFEV_%1 == ffow_i
    dw %2
  %assign ffow_f 1
 %endif
%endmacro
.tab:
%assign ffow_i 0
%rep FFEV_LAST + 1
 %assign ffow_f 0
    FFOW_EV LAUNCH, ffow_clear
    FFOW_EV OVER, .over
    FFOW_EV SAVED, .saved
    FFOW_EV SWELL, .swell
    FFOW_EV BREAKS, .breaks
    FFOW_EV RIDE, .ride
    FFOW_EV TURN, .turn
    FFOW_EV THROW, .throw
    FFOW_EV LIT, .lit
    FFOW_EV AGAIN, .again
    FFOW_EV SUN, ffow_clear
    FFOW_EV SUNEND, .sunend
    FFOW_EV KNOCK, .knock
    FFOW_EV JACKPOT_, .jackpot
    FFOW_EV MORE, .more
    FFOW_EV FIN, .fin
    FFOW_EV HANG, ffow_clear
    FFOW_EV HANGEND, .hangend
    FFOW_EV TOSS, .toss
    FFOW_EV GOLD, .gold
    FFOW_EV PEARL, .pearl
    FFOW_EV STIR, .stir
    FFOW_EV SPOUT, .spout
%ifdef FFO_THIEF                ; (NONE GOES: osim.py THIEVES. What only one brings about, and the ball three are worth)
    FFOW_EV AWAY, .away
    FFOW_EV CAUGHT, .caught
    FFOW_EV EXTRA, .extra
%endif
    FFOW_EV SHOAL, .shoal
    FFOW_EV FED, .fed
    FFOW_EV SCOOP, .scoop
    FFOW_EV BOTTLE, .bottle
    FFOW_EV LETTER, .letter
    FFOW_EV DROP_, .drop
    FFOW_EV SPLAT, .splat
    FFOW_EV CLEAN, .clean
    FFOW_EV FLAT, .flat
    FFOW_EV LOST, .lost
%ifdef FFO_THIEF
    FFOW_EV BALL, .ball
%endif
 %if ffow_f == 0
    dw .none
 %endif
 %assign ffow_i ffow_i + 1
%endrep
%if ($ - .tab) != 2 * (FFEV_LAST + 1)
 %error "ffow_event has two lines for one event"
%endif
; a message: its page, its half seconds, its rank
%macro FFOW_SAY 3
    mov ax, FFWP_%1 | (%3) << 8
    mov bl, %2
    jmp ffow_say
%endmacro
; what it paid: %1 points x %2 (a word), five times in HANG EIGHT
%macro FFOW_PAID 2
    mov ax, %1
    mov cx, %2
    call ffow_paid
%endmacro
.saved:
    call ffow_clear
    FFOW_SAY SAVED, 4, 8
.hangend:
    call ffow_clear
    FFOW_SAY WHATRIDE, 5, 7
.toss:
    FFOW_SAY UPSTAIRS, 3, 3
.again:
    FFOW_SAY AGAIN, 4, 5
.drop:
    FFOW_SAY LOOKOUT, 2, 2
.splat:
    FFOW_SAY SPLAT, 4, 3
%ifdef FFO_THIEF
.away:
    FFOW_SAY AWAY, 3, 3
.extra:
    FFOW_SAY EXTRA, 5, 8
.ball:
    FFOW_SAY XBALL, 4, 9
%endif
.bottle:
    FFOW_SAY BOTTLE, 4, 2
.stir:
    FFOW_SAY STIR, 4, 4
.throw:
    FFOW_PAID 5000, 1
    FFOW_SAY THROW, 3, 4
.clean:
    FFOW_PAID 2500, 1
    FFOW_SAY CLEAN, 3, 3
.gold:
    FFOW_PAID 3000, [ffs_golds]
    FFOW_SAY TREASURE, 3, 5
.pearl:
    FFOW_PAID 3000, [ffs_pearls]
    FFOW_SAY APEARL, 3, 5
.spout:
    FFOW_PAID 25000, [ffs_spouts]
    FFOW_SAY BLOWS, 4, 5
.jackpot:                       ; (the rules' word of what was behind the door)
    FFOW_PAID 25000, [ffo_paid]
    FFOW_SAY OVERBORD, 4, 7
.knock:                         ; what is behind it now
    mov ax, 25000
    mul word [ffs_pot]
    call ffow_paid.keep
    FFOW_SAY KNOCK, 4, 4
.ride:                          ; (twice in a SUNDAY SET)
    mov ax, 10000
    cmp word [ffs_sun_t], 0
    je .ride1
    shl ax, 1
.ride1:
    mov cx, [ffs_rides]
    call ffow_paid
    FFOW_SAY RIDING, 3, 5
.more:
    FFOW_PAID 1000, 1
    FFOW_SAY MORE, 3, 4
.fin:                           ; (the eighth is HANG EIGHT's to say)
    cmp word [ffs_got], 63
    je .r
    FFOW_PAID 25000, 1
    FFOW_SAY FIN, 5, 6
.sunend:
    cmp word [ffs_got], 63
    je .r
    FFOW_SAY CALM, 4, 5
.lit:
    mov al, [ffs_gulls]
    cmp al, 7
    je .r
    call ffow_bits
    jz .r
    mov [ffow_arg], al
    FFOW_SAY LIT, 3, 3
.r:
    ret
%ifdef FFO_THIEF
.caught:                        ; three make a ball: EXTRA says that
    mov al, 3
    sub al, [ffs_caught]
    je .r
    push ax
    FFOW_PAID [ffo_paid], 1
    pop ax
    or al, al
    js .cau4
    mov [ffow_arg], al
    FFOW_SAY CAUGHT, 4, 6
.cau4:
    FFOW_SAY CAUGHT4, 3, 6
%endif
.swell:
    cmp al, 2
    jne .r
    cmp word [ffs_sun_t], 0
    jne .r
    cmp byte [ffow_m + FFOW_PAGE], FFWP_MAIL1 ; (the letter has said so)
    je .r
    FFOW_SAY BIGONE, 6, 3
.breaks:
    cmp byte [ffow_m + FFOW_PAGE], FFWP_BIGONE
    jne .r
    mov byte [ffow_m + FFOW_PAGE], FFOW_NONE
    ret
.turn:
    cmp byte [ffow_m + FFOW_PAGE], FFOW_NONE
    jne .r
    cmp byte [ffs_state], FFST_PLAY
    jne .r
    FFOW_SAY CURRENT, 3, 1
.shoal:                         ; who is hungry: he first, then the boy
    mov al, [ffs_fed]
    not al
    test al, 3
    jz .up
    and al, 1
    xor al, 1
    mov [ffow_arg], al
    FFOW_SAY SHOAL, 4, 2
.up:
    FFOW_PAID 10000, 1
    FFOW_SAY SHOALUP, 4, 2
.fed:
    cmp al, 2
    ja .r1
    je .full
    add al, FFWP_FED0
    mov ah, 4
    mov bl, 4
    jmp ffow_say
.full:
    FFOW_PAID 10000, 1
    FFOW_SAY FED2, 3, 4
.letter:
    push ax
    FFOW_PAID 50000, 1
    pop ax
    add al, FFWP_MAIL0
    mov ah, 5
    mov bl, 4
    jmp ffow_say
.scoop:                         ; (said when its clip is over: ffow_tell)
    add al, FFWP_GOODBIRD
    mov [ffow_then], al
.r1:
    ret
.over:
    mov ax, [ffs_score]
    mov dx, [ffs_score + 2]
    mov byte [ffow_beat], 0
    cmp dx, [ffe_hi + 2]
    jne .ov1
    cmp ax, [ffe_hi]
.ov1:
    jbe .flat
    inc byte [ffow_beat]
.flat:                          ; (these two clips' clock begins)
    mov ax, [ffs_t]
    mov [ffow_at], ax
    jmp ffow_clear
.lost:
    call ffow_clear
    add al, FFWP_LOST0
    mov ah, 8
    mov bl, 4
    ; falls into ffow_say
%if FFWP_ABITE != FFWP_GOODBIRD + 1 || FFWP_LOST0 + FFOL_FLAT != FFWP_BREATH || FFWP_FED2 != FFWP_FED0 + 2 || FFWP_MAIL4 != FFWP_MAIL0 + 4
 %error "ffow_event adds an argument to a page's number"
%endif

; ffow_say - AL = a page, AH its rank, BL its half seconds, [ffow_pts], [ffow_arg]: a
; message. The newest takes the place of the one that is up, unless that ranks higher and
; has not been up a second. Clobbers AX, BX, DX
ffow_say:
    cmp byte [ffow_m + FFOW_PAGE], FFOW_NONE
    je .set
    cmp [ffow_m + FFOW_RANK], ah
    jbe .set
    mov dx, [ffow_m + FFOW_UP]
    cmp dx, [ffe_rate]
    jb .r
.set:
    mov [ffow_m], ax
    mov al, bl
    xor ah, ah
    mul word [ffe_rate]
    shr ax, 1
    mov [ffow_m + FFOW_LEFT], ax
    xor ax, ax
    mov [ffow_m + FFOW_UP], ax
    mov [ffow_m + FFOW_WAIT], ax
    mov ax, [ffow_pts]
    mov [ffow_m + FFOW_PTS], ax
    mov ax, [ffow_pts + 2]
    mov [ffow_m + FFOW_PTS + 2], ax
    mov al, [ffow_arg]
    mov [ffow_m + FFOW_ARG], al
.r:
    ret

; ffow_paid - [ffow_pts] = AX x CX, five times that in HANG EIGHT; .keep, DX:AX as it is.
; Clobbers AX, DX
ffow_paid:
    mul cx
    call ffo_five
.keep:
    mov [ffow_pts], ax
    mov [ffow_pts + 2], dx
    ret

; ffow_bits - AL = the bits that are set in AL; ZF. Clobbers AH
ffow_bits:
    xor ah, ah
.b:
    shr al, 1
    adc ah, 0
    or al, al
    jnz .b
    mov al, ah
    or al, al
    ret

; ffow_clip - AL = the clip the model holds the ball for (FFOH_*), 0 none, and DX = the steps
; it has gone: a hold's by the hold, the sinking's and the game's end's since they began,
; and that last one is over with its last frame. Clobbers BX
ffow_clip:
    mov al, [ffs_clip]
    or al, al
    jz .r
    mov bx, [ffs_hold]
    cmp byte [ffs_state], FFST_HOLD
    jne .at
    call .steps
    sub dx, [ffs_timer]
    ret
.at:
    cmp byte [ffs_state], FFST_OVER
    jne .go
    mov bx, FFOH_GAMEOVER
    call .steps
    mov bx, [ffs_t]
    sub bx, [ffow_at]
    cmp bx, dx
    jb .go
    xor al, al
    ret
.go:
    mov dx, [ffs_t]
    sub dx, [ffow_at]
.r:
    ret
.steps:                         ; DX = the steps of hold BX
    shl bx, 1
    add bx, [ffe_l + FFL_KONST]
    mov dx, [bx + FFQ_HOLD]
    ret

; ffow_ask - FFTH_ASK: none. (Half of the holds begin with no event: ffow_start asks)
ffow_ask:
    mov al, 0FFh
    ret

; ffow_start - an image, before its camera: a clip that is to be up is asked for. Keeps SI
ffow_start:
    cmp word [ffs_clip], 0      ; (most images: one compare)
    je .r
    cmp word [ffe_clipq], 0FFFFh ; ([ffe_clipq] and [ffe_clip], side by side)
    jne .r
    call ffow_clip
    dec al
    js .r
    mov [ffe_clipq], al
    mov ax, [ffs_t]
    sub ax, dx
    mov [ffow_t0], ax
.r:
    ret

; ffow_clipq - a clip shows (FFTH_CLIPQ): CF = 1, it is over; ZF = 1, its last frame stays. How
; far it is, is the model's own count, so none begins late and none is cut
ffow_clipq:
    call ffow_clip
    dec al
    js .end
    mov byte [ffow_end], 0
    cmp byte [ffe_dheld], 2     ; (one that plays over a ball that sinks: its rows go as a page's that was begun)
    jne .n2
    mov byte [ffe_dhalf], 1
.n2:
    mov bx, [ffs_t]
    sub bx, dx                  ; BX = the step it began in
    mov [ffe_clipt0], bx
    cmp bx, [ffow_t0]
    jne .anew
    cmp al, [ffe_clip]
    je .same
.anew:                          ; ANOTHER HOLD'S, with this one's last picture still there: from its first, whatever
    mov [ffow_t0], bx           ; clip it is. (The same one's did not: the module stood at its end)
    mov [ffe_clip], al
    xor ah, ah
    FFE_VCALL FFV_DCLIP
    mov [ffe_clipn], ax
    mov word [ffe_clipkd], 0
.same:
    cmp al, al                  ; (ZF = 1, CF = 0)
    ret
.end:                           ; IT IS OVER. On a VGA its last picture is on the glass whole, and stands a
    test byte [ffe_k + FFK_FLAGS], FFKF_PRE ; third of a second, and what is to come after it is ready behind it
    jz .over                    ; (FLIPPER-SPEC 126.4). The game goes on meanwhile
    mov al, [ffs_state]         ; (a ball moves: ffo_held has said that none does)
    or al, al
    jz .moves
    cmp al, FFST_CARRY
    jne .still
.moves:
    mov byte [ffe_dheld], 0
.still:
    mov ax, [ffs_t]
    cmp byte [ffow_end], 0
    jne .e1
    inc byte [ffow_end]
    mov [ffow_et], ax
    mov [ffow_ew], ax
.e1:
    mov dx, ax
    sub dx, [ffow_et]
    cmp dx, FFOW_ENDMAX         ; (no longer than that: the display may be out of the view, or a ball lie on it)
    jae .over
    cmp byte [ffow_end], 1
    jne .e2
    mov dx, [ffe_clipk]         ; all of it there? (as the last image had it)
    cmp dx, [ffe_clipn]
    jb .came
    cmp byte [ffe_dwait], 0
    jne .came
    inc byte [ffow_end]
.came:
    mov [ffow_ew], ax
.e2:
    mov dx, ax
    sub dx, [ffow_ew]
    cmp dx, FFOW_ENDS
    jb .stays
    mov dl, [ffow_pg]
    cmp dl, [ffg_pg]
    jne .stays
    cmp byte [ffg_st], FFG_LIVE
    je .over
.stays:
    sub ax, 2047                ; (past its last frame, however many it has)
    mov [ffe_clipt0], ax
    cmp al, al
    ret
.over:
    mov byte [ffow_end], 0
    mov byte [ffe_dhalf], 1     ; (and the page goes on as one that was begun: no row of it waits long)
    stc
    ret
FFOW_ENDS   equ 48              ; steps the last picture of a clip stands (a third of a second)...
FFOW_ENDMAX equ 168             ; ...and from its end to the page behind it at the most
ffow_end:   db 0                ; 0: no clip is ending; 1: its last picture is on its way; 2: it stands
    align 2, db 0
ffow_t0:    dw 0                ; the step the clip that shows began in
ffow_et:    dw 0                ; since when, ...
ffow_ew:    dw 0                ; ...and since when whole

; ffow_going - ZF = 0: ...and it is waited for: so many looks and no more, for a ball may lie on it. Clobbers
; nothing
ffow_going:
    call ffow_halved
    jz .no
    inc byte [ffow_gone]
    cmp byte [ffow_gone], FFOW_GOING
    jb .r
.no:
    mov byte [ffow_gone], 0
    cmp al, al
.r:
    ret
FFOW_GOING  equ 8
ffow_gone:  db 0

; ffow_halved - ZF = 0: a display that is in the view has a page half new. Clobbers nothing
ffow_halved:
    cmp byte [ffe_dhalf], 0
    je .r
    push ax
    push bx
    push cx
    push dx
    mov bx, [ffe_l + FFL_DESC]
    mov ax, [ffe_cam]
    mov cx, [bx + FFP_DISP + 2] ; (the upper one's last line, the lower one's first)
    add cx, [bx + FFP_DLINES]
    mov dx, [bx + FFP_DISP + 6]
    sub dx, [bx + FFP_VIEW]
    cmp ax, cx
    jl .in
    cmp ax, dx
    jg .in
    cmp al, al
    jmp short .out
.in:
    or sp, sp                   ; (ZF = 0)
.out:
    pop dx
    pop cx
    pop bx
    pop ax
.r:
    ret

; =============================================================================
; THE VIEW
; =============================================================================
; ffow_dline - AX = the line of display AX (0, 1), DX = the first view line that has it
; whole, its frame round it, and CX the last. BX = the card's FFC_DESC. Keeps BX, SI, DI
ffow_dline:
    push si
    mov si, ax
    shl si, 1
    shl si, 1
    mov ax, [bx + si + FFP_DISP + 2]
    pop si
    mov cx, ax
    sub cx, [bx + FFP_ART]
    cmp cx, [bx + FFP_MAXLINE]
    jle .c
    mov cx, [bx + FFP_MAXLINE]
.c:
    mov dx, ax
    add dx, [bx + FFP_DLINES]
    add dx, [bx + FFP_ART]
    sub dx, [bx + FFP_VIEW]
    jns .r
    xor dx, dx
.r:
    ret

; ffow_clippl - FFTH_CLIPPL, a clip's camera: THE DISPLAY IT IS ON, whole, and with it the
; place the ball will come out of; where no view has both, the display alone, and back for
; the ball in the time the view takes to come to it. BX = FFC_DESC, DI = the ball's line,
; SI = the speeds. Keeps BX, DI
ffow_clippl:
    cmp word [ffs_clip], 0
    jne .go
    cmp byte [ffs_state], FFST_WAIT ; (the last picture of the one before a ball that is served now: it stands)
    jne .none
    cmp word [ffs_charge], 0
    jne .none
    cmp byte [ffe_clip], 0FFh
    jne .go
.none:
    stc
    ret
.go:
    push di
    mov ax, [ffs_clipon]
    call ffow_dline             ; AX = its line, DX..CX the views that have it
    push ax
    mov ax, di
    sub ax, [bx + FFP_VIEW]
    add ax, [bx + FFP_KEEP]
    inc ax
    cmp ax, cx                  ; the ball in the lowest of them?
    pop ax
    jg .no
    push di
    sub di, [bx + FFP_KEEP]
    cmp di, dx                  ; ...and in the highest?
    pop di
    jge .to
.no:
    mov dx, [bx + FFP_DLINES]   ; (its own middle, which any view of it has)
    shr dx, 1
    add ax, dx
    xchg ax, di                 ; DI = that, AX = the ball's
    cmp byte [ffs_state], FFST_HOLD
    jne .to
    sub ax, [ffe_cam]           ; how far the view has to go till it has the ball in its
    cmp ax, [bx + FFP_ZB]       ; zone
    jle .up
    sub ax, [bx + FFP_ZB]
    jmp short .far
.up:
    sub ax, [bx + FFP_ZT]
    neg ax
    jns .far
    xor ax, ax
.far:
    xor dx, dx                  ; (its images, and three)
    div word [si + FFPC_UP]
    add ax, 3
    mul word [ffq + FFQ_STEPS]
    cmp ax, [ffs_timer]
    jae .back
.to:
    mov [ffe_ctp], di
    mov word [ffe_ctn], 2
    pop di
    clc
    ret
.back:
    pop di
    stc
    ret

; ffow_view - [ffe_camh]: DI = the ball's line, BX = FFC_DESC. A ball that is carried is
; followed as a loose one, by the step it takes; ON THE PELICAN the view has the whole of
; the blimp's display over him, whose bars are his breath; the game over, it stands on the
; display it ended on; any other ball is where it is. Keeps BX, SI
ffow_view:
    mov al, [ffs_state]
    cmp al, FFST_CARRY
    jne .n1
    mov ax, [ffs_dy]
    stc
    ret
.n1:
    cmp al, FFST_WAIT
    jne .n2
    xor ax, ax
    jmp short .on
.n2:
    cmp al, FFST_OVER
    jne .r
    mov ax, [ffs_clipon]
.on:
    call ffow_dline
    mov ax, [ffe_cam]           ; the nearest line that has it whole
    cmp ax, cx
    jle .a
    mov ax, cx
.a:
    cmp ax, dx
    jge .to
    mov ax, dx
.to:
    FSW_TOLINE
.r:
    clc
    ret

; =============================================================================
; ffow_tell - AN IMAGE'S CLOCKS, once (whoever asks first): the blink, what is said when a
; clip is over, which display, the message's time, the turns. [ffow_dt] = its steps.
; Clobbers all but DS
; =============================================================================
ffow_tell:
    mov ax, [ffs_t]
    mov cx, ax
    xchg cx, [ffow_t]
    sub ax, cx
    jnz .go
    ret
.go:
    mov cx, ax                  ; CX = the steps since the last image's
    mov dx, [ffow_blk]          ; THE BLINK (FSW_BLINK, its time worked out once: ffow_sums)
    mov bx, [ffow_blt]
    add bx, cx
    cmp bx, dx
    jb .bl
    xor byte [ffg_lit], 1
    sub bx, dx
    cmp bx, dx
    jb .bl
    xor bx, bx
.bl:
    mov [ffow_blt], bx
    mov [ffow_dt], cx
    push cx
    call ffow_clip
    pop cx
    mov ah, al
    xchg ah, [ffow_was]         ; AL = the clip that is up, AH = the last image's
    mov dl, [ffow_then]
    cmp dl, FFOW_NONE
    je .t0
    cmp byte [ffs_state], FFST_HOLD
    je .t0
    or ah, ah
    jz .t0
    push ax
    push cx
    mov byte [ffow_then], FFOW_NONE
    mov al, dl
    mov ah, 5
    mov bl, 3
    call ffow_say
    pop cx
    pop ax
.t0:
    push ax
    mov si, [ffow_vlo]          ; SI = the first view with a frame's worth of the lower one
    mov di, [ffow_vhi]          ; DI = the last with as much of the upper
    mov dx, [ffe_cam]           ; THE SIDE: half way between, and six either way it stays
    mov ax, [ffow_vmid]
    cmp dx, ax
    mov bl, 1
    ja .side
    sub ax, 12
    cmp dx, ax
    jae .s1
    dec bx
.side:
    mov [ffow_side], bl
.s1:
    pop ax
    or al, al                   ; (behind a clip nothing's time runs)
    jnz .r
    ; THE MESSAGE: so much less left, when there is a display in the view, or when it has
    ; waited long enough for one
    cmp byte [ffow_m + FFOW_PAGE], FFOW_NONE
    je .turn
    cmp byte [ffow_then], FFOW_NONE
    je .m0
    cmp byte [ffs_state], FFST_CARRY
    je .turn
.m0:
    cmp dx, di
    jle .m1
    cmp dx, si
    jge .m1
    mov al, FFOW_GRACE
    mul byte [ffe_rate]
    cmp [ffow_m + FFOW_WAIT], ax
    jae .m1
    add [ffow_m + FFOW_WAIT], cx
    jmp short .m2
.m1:
    sub [ffow_m + FFOW_LEFT], cx
.m2:
    add [ffow_m + FFOW_UP], cx
    cmp word [ffow_m + FFOW_LEFT], 0
    jg .turn
    mov byte [ffow_m + FFOW_PAGE], FFOW_NONE
    mov word [ffow_turn], 0
.turn:                          ; THE TURNS, 360 seconds round (what divides it: 10, 8 and
    mov ax, [ffow_turn]         ; 7.2); and each time the hints come up, another
    mov dx, ax
    add ax, cx
    cmp ax, [ffow_nxt]          ; (WHEN THAT IS, or the round is over, is kept: seconds are a division each)
    jae .look
    cmp dx, [ffow_nx0]
    jb .look
    mov [ffow_turn], ax
    ret
.look:
    call ffow_sec
    mov bl, ah
    add [ffow_turn], cx
    call ffow_sec
    cmp ah, 7
    jb .t1
    cmp bl, 7
    jae .t1
    inc byte [ffow_hint]
    cmp byte [ffow_hint], 6
    jb .t1
    mov byte [ffow_hint], 0
.t1:
    mov ax, 360
    mul word [ffe_rate]
    mov bx, ax
    cmp [ffow_turn], ax
    jb .t2
    sub [ffow_turn], ax
.t2:
    call ffow_sec               ; the next time: when the unit of the seconds is 7 again, or the round's end
    mov al, 7
    cmp ah, al
    jb .t3
    mov al, 17
.t3:
    sub al, ah
    cbw
    add ax, dx
    mul word [ffe_rate]
    cmp ax, bx
    jbe .t4
    mov ax, bx
.t4:
    mov [ffow_nxt], ax
    mov ax, [ffow_turn]
    mov [ffow_nx0], ax
.r:
    ret

; ffow_sums - what an image's clocks go by and no image changes. Clobbers AX, BX, CX, DX, SI
ffow_sums:
    mov ax, 21
    mul word [ffe_rate]
    mov cl, 7                   ; (/ 128)
    shr ax, cl
    mov [ffow_blk], ax
    mov bx, [ffe_l + FFL_DESC]  ; half way between the last line with any of the blimp's display and the first
    mov ax, 1                   ; with the television's, and six down
    call ffow_dline
    add ax, [bx + FFP_ART]
    sub ax, [bx + FFP_VIEW]
    mov [ffow_vlo], ax
    mov si, ax
    xor ax, ax
    call ffow_dline
    add ax, [bx + FFP_DLINES]
    sub ax, [bx + FFP_ART]
    mov [ffow_vhi], ax
    add ax, si
    shr ax, 1
    add ax, 6
    mov [ffow_vmid], ax
    ret

; ffow_sec - DX = the turns' seconds, AH = the unit of them (0 to 9), AL = of eight
ffow_sec:
    mov ax, [ffow_turn]
    xor dx, dx
    div word [ffe_rate]
    push ax
    mov dl, 10
    div dl
    pop dx
    mov al, dl
    and al, 7
    ret

; ffow_pageq - an image (FFTH_PAGEQ): the display is always the table's own: CF = 1, AH = 6
ffow_pageq:
    call ffow_tell
    call ffow_page
    mov [ffow_pg], al
    mov ah, 6
    stc
    ret

ffow_draw:                      ; FFTH_PAGE
    call .draw                  ; (behind a clip no page is on its way to the glass: the rows that go are
    cmp al, 2                   ; the clip's)
    jne .r
    cmp byte [ffe_clip], 0FFh
    je .r
    dec ax
.r:
    ret
.draw:                          ; A PAGE ON ITS WAY goes on with whatever there is, a piece at a time, and has the time for
    mov al, [ffow_pg]           ; one in every FFOW_TURNS images it had none in: a display cannot be put off for ever
    cmp al, [ffg_pg]
    jne .way
    cmp byte [ffg_st], FFG_LIVE
    jne .way
    mov byte [ffe_owns], 0
    FSW_DRAW ffow_pg, ffow_over, FFOW_LEAST
.way:
    mov byte [ffe_owns], FFE_OWNWAIT - FFOW_TURNS
    cmp word [ffe_dleft], FFE_OWNLEAST
    je .given
    inc byte [ffow_over + 1]
    cmp byte [ffow_over + 1], FFOW_TURNS
    jb .on_
    cmp word [ffe_dleft], FFOW_ONE
    jae .has
.given:
    mov word [ffe_dleft], FFOW_ONE
.has:
    mov byte [ffow_over + 1], 0
.on_:
    jmp ffg_run

; -----------------------------------------------------------------------------
; ffow_page - AL = the page (oshow.py's which()). Clobbers all but DS
; -----------------------------------------------------------------------------
ffow_page:
    cmp byte [ffe_attr], 0      ; (ATTRACT: the show's, as the engine turns them)
    je .n0
    mov bl, [ffa_pgi]
    xor bh, bh
    mov al, [ffoq_pages + bx]
    cmp al, FFWP_HIGH           ; (no best yet: the name again)
    jne .r
    mov bx, [ffe_hi]
    or bx, [ffe_hi + 2]
    jnz .r
    mov al, FFWP_ATITLE
.r:
    ret
.wait:                          ; THE BALL WAITS. While he takes a breath, that
    mov bx, [ffs_charge]
    mov al, FFWP_LETGO
    cmp bx, [ffq + FFQ_PULL_MAX]
    jae .r
    mov al, FFWP_BREATHE
    or bx, bx
    jnz .r
    mov al, [ffow_m + FFOW_PAGE] ; ...what is said of the one before it
    cmp al, FFWP_SAVED
    jb .w1
    cmp al, FFWP_WHATRIDE
    jbe .r
.w1:
    mov al, FFWP_HOLD
    cmp word [ffs_ball], 1
    ja .r
    mov bx, [ffs_score]
    or bx, [ffs_score + 2]
    or bx, [ffs_saved]
    jnz .r
    mov ax, 5                   ; ...the opening by turns, 2.4 s each: x 5 / (12 x rate)
    mul word [ffow_turn]
    div word [ffe_rate]
    xor dx, dx
    mov cx, 12 * 3
    div cx
    mov ax, dx
    mov cl, 12
    div cl
    add al, FFWP_OPEN1
    ret
%if FFWP_WHATRIDE != FFWP_SAVED + 5 || FFWP_OPEN3 != FFWP_OPEN1 + 2
 %error "ffow_page: what is said over a ball that waits, and the opening's three"
%endif
.over:                          ; the new best if it is one, the score, the best
    mov dx, [ffs_t]
    sub dx, [ffow_at]
    FSW_ENDS dx, ffow_beat, ffow_ends
.n0:
    mov ah, [ffs_state]
    cmp ah, FFST_OVER
    je .over
    cmp ah, FFST_WAIT
    je .wait
    cmp ah, FFST_HOLD
    jne .m
    mov al, FFWP_CLAM
    cmp byte [ffs_hold], FFOH_SHUT
    je .r2
.m:
    mov al, [ffow_m + FFOW_PAGE]
    cmp al, FFOW_NONE
    je .stand
    cmp byte [ffow_then], FFOW_NONE
    je .r2
    cmp ah, FFST_CARRY
    jne .r2
.stand:                         ; NOTHING IS SAID: what stands, by turns
    call ffow_sec               ; AH = the second of ten, AL = of eight
    mov cl, [ffow_side]
    cmp word [ffs_hang_t], 0
    je .nh
    mov ah, 5                   ; HANG EIGHT: the blimp five of eight, and that the door is
    mov bx, FFWP_HANGING | FFWP_BOARD << 8 ; open
    or cl, cl
    jz .two
    mov ah, 3                   ; the television three, and its own face
    mov bh, FFWP_STAND
.two:                           ; BL for the first AH seconds, then BH
    cmp al, ah
    mov al, bl
    jb .r2
    mov al, bh
.r2:
    ret
.nh:
    or cl, cl
    jz .ns
    cmp byte [ffs_state], FFST_PLAY ; the breath is nearly out, deep down
    jne .ns
    cmp byte [ffs_wet], 2
    jne .ns
    call ffow_deep
    jbe .ns
    mov bx, [ffe_rate]
    mov dx, bx
    shl bx, 1
    add bx, dx
    cmp [ffs_air], bx
    ja .ns
    mov al, FFWP_LOWAIR
    ret
.ns:
    cmp word [ffs_sun_t], 0
    je .nsun
    mov ah, 6
    mov bx, FFWP_SUNDAY | FFWP_STAND << 8
    or cl, cl
    jz .two
    mov ah, 3
    jmp short .two
.nsun:
    or cl, cl
    jnz .down
%ifdef FFO_THIEF
    mov al, FFWP_THIEF
    cmp word [ffs_th], FFOT_FLIES
    ja .up
    cmp word [ffs_th], FFOT_NONE
    jne .r2
%endif
.up:                            ; THE BLIMP'S: what to do four seconds of ten, how it stands
    mov bl, [ffs_got]           ; three, and a hint, another each time
    not bl
    xor bh, bh                  ; BH = the first that is not won
.f:
    shr bl, 1
    jc .f1
    inc bh
    jmp short .f
.f1:
    mov al, FFWP_GO0
    add al, bh
    cmp ah, 4
    jb .r2
    mov al, FFWP_STAND
    cmp ah, 7
    jb .r2
    mov di, ffow_h              ; [ffow_h] = the hints there are now, CL how many
    xor cl, cl
    mov al, FFWP_HOW2 - 2
    add al, bh
    cmp bh, 1
    ja .h1
    jmp short .h2
.h1:
    call .put
.h2:
    mov al, FFWP_GULLS
    call .put
    mov al, FFWP_BLIMP
    test byte [ffs_got], 1 << FFOF_DIVER | 1 << FFOF_BOAT ; (a top fin)
    jnz .last
.pick:
    mov al, [ffow_hint]
    xor ah, ah
    div cl
    mov bl, ah
    xor bh, bh
    mov al, [ffow_h + bx]
    ret
.last:
    call .put
    jmp short .pick
.put:
    mov [di], al
    inc di
    inc cx
    ret
.down:                          ; THE TELEVISION'S: its own face seven, and a hint
    mov al, FFWP_STAND
    cmp ah, 7
    jb .r3
    mov di, ffow_h
    xor cl, cl
    mov bl, [ffs_got]           ; the first of the deep ones not won
    not bl
    shr bl, 1
    shr bl, 1
    mov al, FFWP_GO0 + 2
    and bl, 0Fh
    jz .d2
.d:
    shr bl, 1
    jc .d1
    inc ax
    jmp short .d
.d1:
    call .put
.d2:
    mov al, FFWP_WRECK
    test byte [ffs_got], 1 << FFOF_BOAT
    jz .d3
    call .put
.d3:
    mov al, FFWP_SLEEPS
    cmp word [ffs_whale], 0
    je .last
    mov al, FFWP_STIR
    jmp short .last
.r3:
    ret

; ffow_deep - the flags of the ball's line against the line under which its breath counts:
; above, it is under it. Clobbers DX
ffow_deep:
    mov dx, [ffs_y + 2]
    cmp dx, [ffo + FFO_BREATH + 2]
    jne .r
    mov dx, [ffs_y]
    cmp dx, [ffo + FFO_BREATH]
.r:
    ret

; =============================================================================
; THE FIGURES: ffow_val - AL = FFWV_* -> DX:AX, or from FFWV_FIN SI = a word
; =============================================================================
ffow_val:
    xor bh, bh
    mov bl, al
    shl bx, 1
    xor dx, dx
    jmp [.tab - 2 * FFWV_SCORE + bx]
.tab:
    dw .score, .high, .points, .ball, .balls, .fins, .secs, .left, .n, .air, .breath
    dw .fin, .push, .way, .flow, .plus, .who
.score:
    mov ax, [ffs_score]
    mov dx, [ffs_score + 2]
    ret
.high:                          ; (the game's own score is among the best before this is read)
    mov ax, [ffe_hi]
    mov dx, [ffe_hi + 2]
    ret
.points:
%ifdef FFO_THIEF
    cmp byte [ffow_pg], FFWP_THIEF
    je .thief
%endif
    mov ax, [ffow_m + FFOW_PTS]
    mov dx, [ffow_m + FFOW_PTS + 2]
    ret
%ifdef FFO_THIEF
.thief:                         ; what it would pay now
    xor ax, ax
    cmp word [ffs_th], FFOT_FLIES
    jne .th1
    mov ax, [ffs_thk]
.th1:
    jmp ffo_thief_pays
%endif
.ball:
    mov ax, [ffs_ball]          ; (a game that is over has gone one past)
    cmp ax, [ffe_balls]
    jbe .r
.balls:
    mov ax, [ffe_balls]
.r:
    ret
.fins:
    mov ax, 8
    cmp word [ffs_hang_t], 0
    jne .r
    mov al, [ffs_got]
    call ffow_bits
    add al, 2
.byte:
    xor ah, ah
    ret
.secs:                          ; a mode's tenths, up to a second
    cmp byte [ffow_pg], FFWP_LOWAIR
    je .air
    mov ax, [ffs_hang_t]
    or ax, ax
    jnz .s1
    mov ax, [ffs_sun_t]
.s1:
    add ax, 9
    mov cx, 10
    jmp short .div
.air:
    mov ax, [ffs_air]
    mov cx, [ffe_rate]
    add ax, cx
    dec ax
.div:
    div cx
    xor dx, dx
    ret
.left:                          ; (the first three want two)
    mov bl, [ffow_pg]
    sub bl, FFWP_GO0
    xor bh, bh
    shl bx, 1
    mov ax, 2
    sub ax, [ffs_blows + bx]
    ret
.n:
    mov al, [ffow_m + FFOW_ARG]
    jmp short .byte
.breath:                        ; 1 + six times what he has of it, 6 at the most
    mov ax, 6
    mul word [ffs_charge]
    div word [ffq + FFQ_PULL_MAX]
    xor dx, dx
    inc ax
    cmp al, 6
    jbe .r
    dec ax
    ret
.fin:
    mov si, ffow_fins
    jmp short .nth
.push:                          ; PUSH, or when: IN 1 to 5
    mov ax, [ffs_push_t]
    add ax, 9
    mov bl, 10
    div bl
    xor ah, ah
    mov si, ffow_push
    jmp short .word
.way:
    mov si, ffow_way
    jmp short .side
.flow:
    mov si, ffow_flow
.side:                          ; (the current: 1 to the right, -1)
    mov ax, [ffs_side]
    inc ax
    shr ax, 1
    jmp short .word
.plus:
    mov si, ffow_plus
    mov ax, [ffs_extra]
    jmp short .word
.who:
    mov si, ffow_who
.nth:
    mov al, [ffow_m + FFOW_ARG]
    xor ah, ah
.word:                          ; SI = the AXth of the words there
    shl ax, 1
    add si, ax
    mov si, [si]
ffow_slot:                      ; (no page here has a slot)
    ret

ffow_fins:  dw .0, .1, .2, .3, .4, .5
.0:         db "BLUE FIN", 0
.1:         db "ORANGE FIN", 0
.2:         db "RED FIN", 0
.3:         db "DUCK FIN", 0
.4:         db "GREEN FIN", 0
.5:         db "A PADDLE", 0
ffow_push:  dw .0, .1, .2, .3, .4, .5
.0:         db "PUSH", 0
.1:         db "IN 1", 0
.2:         db "IN 2", 0
.3:         db "IN 3", 0
.4:         db "IN 4", 0
.5:         db "IN 5", 0
ffow_way:   dw .0, .1
.0:         db "<<<", 0
.1:         db ">>>", 0
ffow_flow:  dw .0, .1
.0:         db "< < < <", 0
.1:         db "> > > >", 0
ffow_plus:  dw .0, .1
.1:         db "+"
.0:         db 0
ffow_who:   dw .0, .1
.0:         db "PELICAN", 0
.1:         db "BOY", 0

ffow_ends:  db FFWP_NEWHIGH, FFWP_OVER, FFWP_HIGH
ffow_clips: db 10, 0FFh         ; (FFTH_CLIPS: how many, none waits)
ffow_h:     db 0, 0, 0          ; the hints there are
    align 2, db 0
ffow_over:  db 0, 0             ; turns put off for want of time; images a page on its way has gone without
ffow_pts:   dw 0, 0             ; what is being said, its figure
ffow_arg:   db 0, 0             ; ...and what else
ffow_blk:   dw 0                ; ffow_sums: a blink's steps...
ffow_vlo:   dw 0                ; ...the first view with a frame's worth of the lower display, the last with as
ffow_vhi:   dw 0                ; much of the upper, and half way with six more
ffow_vmid:  dw 0
ffow_z0:                        ; zeroed by a new game
ffow_m:     times FFOW_SIZE db 0 ; the message that is up, or none
ffow_t:     dw 0                ; the model's clock, an image ago
ffow_dt:    dw 0                ; the image's steps
ffow_blt:   dw 0
ffow_turn:  dw 0                ; the turns' clock, steps
ffow_at:    dw 0                ; the step the ball went flat on, or the game ended
ffow_then:  db 0                ; the page for when the friend's clip is over
ffow_side:  db 0                ; the display the canvas is: 0 the blimp's, 1 the television
ffow_hint:  db 0                ; hints so far, six round
ffow_was:   db 0                ; the last image's clip
ffow_beat:  db 0                ; the game's score is a new best
ffow_pg:    db 0
ffos_puff:  dw 0                ; ffocs.inc's: the pelican's breath, an image ago,
ffos_air:   dw 0                ; the ball's,
ffos_nip:   dw 0                ; an edge's hold,
ffos_secs:  dw 0                ; a mode's clock,
ffos_frame: dw 0                ; the clip and its frame,
ffos_deep:  dw 0                ; steps the ball has been under
ffow_nxt:   dw 0                ; [ffow_turn] at which it is to be looked at again; and as it was then
ffow_nx0:   dw 0
ffow_z1:
%if (ffow_z1 - ffow_z0) & 1
 %error "ffow_z1: whole words"
%endif
