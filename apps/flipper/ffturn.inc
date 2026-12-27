; =============================================================================
; os8088 - apps/flipper/ffturn.inc - TWO PAIRS OF FLIPPERS THAT TAKE TURNS in one place of
; the VGA's pose store (FLIPPER-SPEC 119.5), a pair at each end of a tall table and never
; both in a view. Source for a table's own code, as fffin.inc is.
;
; Each pair's part of the store lies in RAM, in FFL_BALL1's segment (a table with a palette
; of two ends has its block at the front of it, and no second ball), as RUNS: 64
; addresses, 64 bytes a plane, plane after plane, TURN_RUN bytes. As the view crosses the
; line half way between the two, the pair it goes to is written over the other's,
; TURN_N runs an image, by FFV_PUT.
;
; A PAIR THAT STANDS AS THE GLASS HAS IT WANTS NOTHING OF THE STORE: it is read when one
; of the two is to change pose in the view, or comes into it in another pose than it went.
; Then all that is still to come is written in that image, late or not - a flipper is never drawn from
; what is not its own. So a ball sent the length of the table brings the view to
; them with a third of it there, and the rest comes while it climbs. The module knows
; nothing of it but that the first picture has them as the plate does (FFBK_NB's
; high half): what changes out of the view waits for the view.
;
; THE TABLE HAS: TURN, FFTN_SIZE bytes in its FFO list (its tool writes them), and TURN_PL,
; the pose of theirs that is the plate; it calls turn_init from its FFTH_INIT, and
; turn_image in every image, behind the poses asked for in it (FFTH_PROPS). The two
; pairs are its last four flippers, the top one's first. The file's store has the BOTTOM
; pair in it, where a game begins.
; =============================================================================
TURN_RUN    equ 256
TURN_N      equ 3               ; runs an image: 13.5k clocks
TURN_F      equ 2 * (FFT_NFL - 4)

; turn_init - the four are in the pose the plate has, WHERE THE MODULE LEFT THEM SO: the VGA's.
; A ring card's lays every box's first pose in its picture (FFV_SHOW), and is asked for the other
; as for anybody's (fin_show). Told here that they were there already, none was, and all four
; fins stood on arms that had won none. Clobbers AX, CX, DI, ES
turn_init:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    push ds
    pop es
    mov ax, TURN_PL
    mov di, ffe_pose + TURN_F
    mov cx, 4
    rep stosw
.r:
    ret

; turn_image - Clobbers all but DS
turn_image:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    mov dx, [ffe_cam]           ; the image's view: which pair it is nearer to. Within 8
    mov ax, [ffo + FFO_TURN + FFTN_MID] ; lines of the middle, the one that is there
    add ax, 8
    cmp dx, ax
    mov bx, FFTN_END            ; (BX = the bottom pair's two words; 0: the top's)
    ja .want
    sub ax, 16
    cmp dx, ax
    jae .same
    xor bx, bx
.want:
    cmp bx, [turn_at]
    je .same
    mov [turn_at], bx           ; THE OTHER: from its first run
    mov ax, [ffo + FFO_TURN + bx + FFTN_SRC]
    mov [turn_src], ax
    mov ax, [ffo + FFO_TURN + bx + FFTN_RUNS]
    mov [turn_left], ax
    mov ax, [ffo + FFO_TURN + FFTN_DST]
    mov [turn_dst], ax
.same:
    mov cx, TURN_N              ; CX = the runs this image may have: one, if its steps took long
    cmp byte [ffe_long], 0      ; (the view goes off after a ball just struck: FLIPPER-SPEC 123.6)
    je .runs
    mov cl, 1
.runs:
    mov si, [ffe_l + FFL_FLIP]
    add si, FFJ_FLIP + (FFT_NFL - 4) * FFJF_SIZE
    mov di, TURN_F              ; SI, DI = its first flipper's record, 2 x its number
    cmp word [turn_at], 0
    je .two
    add si, 2 * FFJF_SIZE
    add di, 4
.two:
    call .one
    add si, FFJF_SIZE
    inc di
    inc di
    call .one
    cmp cx, [turn_left]
    jbe .l
    mov cx, [turn_left]
.l:
    jcxz .r
.n:
    push cx
    mov si, [turn_src]
    mov di, [turn_dst]
    add word [turn_src], TURN_RUN
    add word [turn_dst], TURN_RUN / 4
    dec word [turn_left]
    mov es, [ffe_l + FFL_BALL1]
    mov cx, TURN_RUN / 8
    mov ax, FFV_PUT << 8
    FFE_VCALL FFV_POSE
    pop cx
    loop .n
.r:
    ret
.one:                           ; in the view, in another pose than the glass has of it:
    mov ax, [si + FFJF_Y]       ; every run there is. Clobbers AX
    sub ax, dx
    cmp ax, 200
    jge .o
    add ax, [si + FFJF_H]
    jle .o
    mov ax, [ffe_pose + di]
    cmp ax, [turn_was + di - TURN_F]
    je .o
    mov [turn_was + di - TURN_F], ax
    mov cx, 0FFFFh
.o:
    ret
turn_at:    dw FFTN_END         ; whose turn it is, 0 or FFTN_END...
turn_left:  dw 0                ; ...its runs that are still to come...
turn_src:   dw 0                ; ...and the next one
turn_dst:   dw 0
turn_was:   dw TURN_PL, TURN_PL, TURN_PL, TURN_PL ; the pose the glass has of each
