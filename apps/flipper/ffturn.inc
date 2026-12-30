; =============================================================================
; os8088 - apps/flipper/ffturn.inc - TWO PAIRS OF FLIPPERS THAT TAKE TURNS in one place of
; the VGA's pose store (FLIPPER-SPEC 119.5), a pair at each end of a tall table and never
; both in a view. Source for a table's own code, as fffin.inc is.
;
; Each pair's part of the store lies in RAM, in the segment TURN_SEG names - FFL_BALL1's when the
; table does not say (one with a palette of two ends has its block at the front of it, and
; no second ball) - as RUNS: 64
; addresses, 64 bytes a plane, plane after plane, TURN_RUN bytes. A run of the place is one pair's
; or the other's ([turn_own]), so what is there of a pair is not written again.
;
; IT IS WRITTEN WHILE NEITHER IS SEEN, IN IMAGES THAT HAVE THE TIME (TURN_TIME, or TURN_N runs in one that is not
; long): the way the view goes says for whom - the top pair's from its first run up, the bottom one's from
; the last down, so a view that turns back has what it wrote to put back and no more.
;
; ONE THAT COMES INTO THE VIEW IN ANOTHER PICTURE than it went out in is not told before that picture's
; runs are there ([ffe_hold]), TURN_COMES an image: two or three images, with the view at 8 to 24 lines each
; and a box of 46 to come in.
;
; A PAIR THAT STANDS AS THE GLASS HAS IT WANTS NOTHING OF THE STORE: it is read when one
; of the two OWES THE GLASS LINES in the view, and only the module knows that (FFV_PUT with
; no words asks it). The engine kept the pose it had last seen of each and compared: one
; asked again before it was paid, with a box of the ball's patched to it, is owed whole
; though its pose is the old one, and was drawn from three runs of its own store and the
; other pair's rest (FLIPPER-SPEC 120.20).
; Then what THAT PICTURE is read from is written in that image, late or not - the clean copy's runs and
; its pose's own, FFTN_NEED - for a flipper is never drawn from what is not its own. It was all that was still to
; come: 100k to 190k clocks in one image, 86 ms (123.9). The module knows
; nothing of it but that the first picture has them as the plate does (FFBK_NB's
; high half): what changes out of the view waits for the view.
;
; THE TABLE HAS: TURN, FFTN_SIZE bytes in its FFO list (its tool writes them: fffins.turn_list), and TURN_PL,
; the pose of theirs that is the plate; it calls turn_init from its FFTH_INIT, and
; turn_image in every image, behind the poses asked for in it (FFTH_PROPS). The two
; pairs are its last four flippers, the top one's first. The file's store has the BOTTOM
; pair in it, where a game begins.
; =============================================================================
%ifndef TURN_SEG
 %define TURN_SEG FFL_BALL1
%endif
TURN_RUN    equ 256
TURN_N      equ 3               ; runs an image: 13.5k clocks...
TURN_COMES  equ 5               ; ...and for one that comes into the view
TURN_BACK   equ 40              ; lines a view has to come back before it is on its way there
TURN_COST   equ 1700            ; PIT counts a run, on a card that holds the bus
TURN_REST   equ 14000           ; ...and what an image has to have left for the rest of it
TURN_MAX    equ 8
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
    je .vga
    ret
.vga:
    mov dx, [ffe_cam]           ; FOR WHOM. One that is in the view, or about to be:
    mov al, 0
    cmp dx, [ffo + FFO_TURN + FFTN_LOW]
    jae .want
    inc ax
    cmp dx, [ffo + FFO_TURN + FFTN_TOP]
    jbe .want
    mov al, [turn_for]          ; neither: the way the view goes. [turn_ref] is how far it has come
    mov bx, dx
    sub bx, [turn_ref]
    or al, al
    jz .down
    neg bx
.down:                          ; (BX = lines on its way since; under 0: back)
    cmp bx, -TURN_BACK
    jg .on
    xor al, 1
    jmp short .want
.on:
    or bx, bx
    jle .same
.want:
    mov [turn_ref], dx
    cmp al, [turn_for]
    je .same
    mov [turn_for], al          ; THE OTHER'S: every run that is not is to come
    mov ax, FFTN_MOST
    sub ax, [turn_left]
    mov [turn_left], ax
    mov word [turn_next], 0
    cmp byte [turn_for], 0
    jne .same
    mov word [turn_next], FFTN_MOST - 1
.same:
    cmp word [turn_left], 0
    jne .some
    mov byte [ffe_hold], 0
.r:
    ret
.some:
    mov si, [ffe_l + FFL_FLIP]
    add si, FFJ_FLIP + (FFT_NFL - 4) * FFJF_SIZE
    mov di, TURN_F              ; SI, DI = its first flipper's record, 2 x its number; BP = what it needs
    mov bp, ffo + FFO_TURN + FFTN_NEED
    mov byte [turn_bit], 1 << (FFT_NFL - 4)
    cmp byte [turn_for], 0
    jne .two
    add si, 2 * FFJF_SIZE
    add di, 4
    add bp, 2 * FFTN_NSIZE
    mov byte [turn_bit], 1 << (FFT_NFL - 2)
.two:
    mov word [turn_n], 0
    mov word [turn_may], TURN_COMES
    call .one
    mov ax, TURN_COMES          ; (both of them together, and one at the least)
    sub ax, [turn_n]
    ja .may
    mov ax, 1
.may:
    mov [turn_may], ax
    add si, FFJF_SIZE
    inc di
    inc di
    add bp, FFTN_NSIZE
    shl byte [turn_bit], 1
    call .one
    cmp word [turn_n], 0        ; (enough for this one)
    jne .r
    cmp byte [ffe_long], 0
    jne .r
%ifdef TURN_TIME
    mov al, [ffe_quiet]
    or al, [ffe_owe]
    jnz .r
    call TURN_TIME              ; DX = the counts this image has left
    mov cx, -1
.t:
    inc cx
    sub dx, TURN_COST
    jb .runs
    cmp dx, TURN_REST
    jb .runs
    cmp cl, TURN_MAX
    jb .t
.runs:
    jcxz .none
%else
    mov cx, TURN_N
%endif
    mov dx, 1                   ; the top pair's from the first on; the bottom's from the last
    cmp byte [turn_for], 0
    jne .n
    neg dx
.n:
    cmp word [turn_left], 0
    je .none
    mov bx, [turn_next]
    mov al, [turn_for]
.f:
    cmp al, [turn_own + bx]
    jne .w
    add bx, dx
    jmp short .f
.w:
%ifdef TURN_FROM
    cmp bx, FFTN_MOST           ; (they may have begun in the middle: TURN_TIME's)
    jb .in
    xor bx, bx
    jmp short .f
.in:
%endif
    mov [turn_next], bx
    call turn_put               ; (CF = 1: the pair has no such run, and it cost nothing)
    jc .n
    loop .n
.none:
    ret
.away:
    mov al, [turn_bit]
    or [ffe_hold], al
.o:
    ret
.one:                           ; one of the pair. Clobbers AX, BX, CX, DX
    mov ax, [si + FFJF_Y]
    sub ax, [ffe_cam]
    cmp ax, 200
    jge .away
    add ax, [si + FFJF_H]
    jle .away
    mov ax, di                  ; DOES IT OWE LINES IN THE VIEW? Then all of what its picture is read from
    shr ax, 1
    mov ah, FFV_PUT
    xor cx, cx
    push bp
    FFE_VCALL FFV_POSE          ; -> AL
    pop bp
    mov bx, [ffe_pose + di]
    test byte [ffe_nr + di], 8
    jz .stays
%ifdef FIN_AWAY
    cmp bx, FIN_AWAY            ; (one that is not there: nothing comes but the plate)
    je .plate
%endif
    mov bx, [ffe_wpo + di]      ; IT COMES IN, and is held: some of what its picture is to be read from.
    or al, al                   ; But one that went out with lines owed has them written now, so it is
    jz .comes                   ; told now, and one picture is all it takes
    push si
    push di
    push bp
    xchg ax, bx
    mov bx, di
    push bx
    call ffe_step               ; (by the picture between, if that is due)
    pop bx
    push ax
    call ffe_setpose
    pop bx
    pop bp
    pop di
    pop si
    mov al, 1
.comes:
    push ax
    or al, al
    jz .c1
    mov word [turn_may], FFTN_MOST
.c1:
    call .need
    pop ax
    jc .o                       ; (more to come)
    mov al, [turn_bit]
    not al
    and [ffe_hold], al
    ret
%ifdef FIN_AWAY
.plate:
    mov ah, [turn_bit]
    not ah
    and [ffe_hold], ah
%endif
.stays:
    or al, al
    jz .o
    mov word [turn_may], FFTN_MOST
.need:                          ; pose BX's: the clean copy's and its own. CF = 1: [turn_may] was not enough
    push bp
    push bx
    call .part
    pop bx
    jc .nd
    inc bx
    shl bx, 1
    add bp, bx
    call .part
.nd:
    pop bp
    ret
.part:
    xor bh, bh
    mov bl, [ds:bp]
.p:
    cmp bl, [ds:bp + 1]
    jae .all
    call turn_put
    jc .had
    dec word [turn_may]
    jz .out
.had:
    inc bx
    jmp short .p
.out:
    stc
    ret
.all:
    clc
    ret

; turn_put - run BX of the place is the pair's it is written for, if it was not. CF = 1: nothing was
; written. Clobbers AX, ES
turn_put:
    mov al, [turn_for]
    cmp al, [turn_own + bx]
    je .c
    mov [turn_own + bx], al
    dec word [turn_left]
    push si
    push di
    push bx
    push cx
    push dx
    push bp
    xor si, si
    or al, al
    jnz .top
    mov si, 4
.top:
    cmp bx, [ffo + FFO_TURN + si + FFTN_RUNS]
    cmc
    jc .x
    inc word [turn_n]
    mov si, [ffo + FFO_TURN + si + FFTN_SRC]
    mov ax, bx
    mov cl, 6
    shl ax, cl
    mov di, ax
    add di, [ffo + FFO_TURN + FFTN_DST]
    shl ax, 1
    shl ax, 1
    add si, ax
    mov es, [ffe_l + TURN_SEG]
    mov cx, TURN_RUN / 8
    mov ax, FFV_PUT << 8
    FFE_VCALL FFV_POSE
    clc
.x:
    pop bp
    pop dx
    pop cx
    pop bx
    pop di
    pop si
    ret
.c:
    stc
    ret

turn_left:  dw 0                ; the runs that are still to come
turn_next:  dw FFTN_MOST - 1    ; ...from this one on
turn_n:     dw 0                ; those of this image...
turn_may:   dw 0                ; ...and how many one that is in the view may have yet
turn_ref:   dw 7FFFh
turn_bit:   db 0                ; [ffe_hold]'s, of the flipper at hand
turn_for:   db 0                ; for whom: 1 the top pair, 0 the bottom one...
turn_own:   times FFTN_MOST db 0 ; ...and whose each is: the file's store has the bottom pair's
            align 2, db 0
