; =============================================================================
; os8088 - apps/flipper/ffocv.inc - EIGHT WAYS' CAST AND LOOSE THINGS ON A VGA (FLIPPER-SPEC
; 120.17, 120.18): what ffocc.inc says, asked of the module. The boxes are the cast's writer's
; (ffcastq.inc; tools/ffsurfcast.py parts() has them in this order), written in what an image
; has left; ONE loose thing is made again in an image, and none in one that has a flipper at
; work, is long, or has spent its time. tests/flipper/ffo1.py --story holds the glass to it.
; =============================================================================
CAST_N      equ 8               ; face, pelican, boy, clam, moray, wreck, gondola, what a gull let go
%macro CAST_SOFT 0              ; NO PIECE IS WRITTEN UNDER WHAT LIES ON IT: with care it is 60k clocks,
    mov al, 0FEh                ; for the beam is waited for. The birds move on; and the ball is in
    sub al, [ffov_eyes]         ; the pelican's pouch while he fills it (ffo_where). (0FDh: his face
%endmacro                       ; before all others)
%include "ffcastq.inc"
FFOVP_THIEF equ 12              ; the module's pictures (tools/ffsurfcast.py FIRST): a gull's
FFOVP_EDGE  equ 15              ; are four a bird; what of the thief is not over the edge;
FFOVP_DIVER equ 16
FFOVP_SHOAL equ 28
FFOVP_LEAD  equ 32              ; the half of a shoal that is out of the rocks, the left's, the
FFOVP_BOTTLE equ 40             ; right's
FFOVP_PUFF  equ 42
FFOVP_PEEK  equ 52
FFOV_PEEK   equ FFOG_N          ; ...and his head under the board, the last slot
FFOV_N      equ FFOG_N + 1
FFOV_STAYS  equ 18              ; images his head stays under the board, once it is there: half a second
FFOV_QUIET  equ 12              ; images from a stroke that have nothing of these in them
; PIT counts to the sync that a piece of work wants, with what comes after it in the image (10,000 to
; 12,000: the ball composed, the sound, a display's few dots, the frame's end):
FFOV_AFTER  equ 12200           ; ...the writer, for one ask
FFOV_LOOK   equ 15000           ; ...who looks how
FFOV_COLS   equ 17000           ; ...what the colours do: 5k to 6k of them
FFOV_WHOLE  equ 20500           ; ...a thing's making: all of it; the first half; the other
FFOV_CELL   equ 13000
FFOV_REST   equ 16000
FFOV_DISP   equ 9000            ; ...and as many more while a clip shows or a page is being drawn

; ffov_init - every box and thing as the plate has them. Clobbers AX, CX, DI, ES
ffov_init:
    mov byte [ffe_ahq], 1
    call cast_init
    mov di, ffov_pic
    mov cx, FFOV_N
    mov al, 0FFh
    rep stosb
    ret

; -----------------------------------------------------------------------------
; ffov_boxes - an image of the cast's: the pose of each, asked for if it is another. Clobbers
; all but DS
; -----------------------------------------------------------------------------
ffov_boxes:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    je .vga
.r:
    ret
.vga:
    push ds
    pop es
    mov di, ffov_want
    mov si, ffo_ps
    mov al, [si + FFOX_FACE]
    cmp al, FFOX_FACE_NONE      ; (and has them till he is to be seen there)
    jne .face
    cmp byte [ffov_pic + FFOV_PEEK], 0FFh
    jne .face
    mov al, [cast_p]
.face:
    stosb
    mov al, [si + FFOX_PELICAN] ; (a first puff is no other picture; by five, his fin gone;
    sub al, 1                   ; and as he rests, a fish on his bill)
    adc al, 0
    mov ah, [si + FFOX_PELFIN]
    mov dx, 10 << 8 | 5
    jnz .pel
    test byte [si + FFOX_FED], 1
    jz .pel
    mov dl, 1
    add al, dh
.pel:
    or ah, ah
    jz .pel1
    add al, dl
.pel1:
    stosb
    mov al, [si + FFOX_BOY]     ; (by four; and with a fish, two of his poses)
    mov ah, [si + FFOX_BOYFIN]
    shl ah, 1
    cmp al, FFOX_BOY_HIT
    jae .boy
    test byte [si + FFOX_FED], 2
    jz .boy
    add al, 8
    jmp short .boy1
.boy:
    shl ah, 1
.boy1:
    add al, ah
    stosb
    add si, byte FFOX_CLAM      ; the clam, the moray, the wreck, the gondola, what a gull let go:
    movsw                       ; as they are called
    movsw
    movsb
    mov si, ffov_want
    mov di, cast_p
    lodsb                       ; HIS EYES COME BACK before all else, and in a flip's images too
    cmp al, FFOX_FACE_NONE
    mov al, 0
    je .e
    cmp byte [di], FFOX_FACE_NONE
    jne .e1
    mov byte [ffov_shy], 0
    inc ax
.e:
    mov [ffov_eyes], al
.e1:
    dec si
    mov cx, CAST_N / 2
    repe cmpsw
    je .r
    cmp byte [ffov_busy], 0     ; (told already that an image begins: ffov_wait)
    jne .told
    inc byte [ffov_busy]
    call cast_image
.told:
    xor bx, bx
.p:
    mov al, [ffov_want + bx]
    cmp al, [cast_p + bx]
    je .n
    push bx
    mov dl, al
    mov al, bl
    call cast_ask
    pop bx
.n:
    inc bx
    cmp bl, CAST_N
    jb .p
    ret
%if FFOX_SPLAT - FFOX_CLAM != 4 || CAST_N != 8 || FFOX_PELICAN_FLINCH != 4 || FFOX_BOY_CHEER != 3
 %error "ffov_boxes: the boxes are not as it goes through them"
%endif

; ffov_quiet - every image: a Shift that has gone down over a ball in play keeps the next third of
; a second clear, as a strike does (ffo_event). Clobbers AX
ffov_quiet:
    cmp byte [ffe_quiet], 0
    je .k
    dec byte [ffe_quiet]
.k:
    cmp byte [ffov_seen], FFOV_STAYS
    adc byte [ffov_seen], 0
    mov ah, [ffs_keys]
    mov al, ah
    xchg al, [ffov_keys]
    not al
    and al, ah
    test al, FFI_LEFT | FFI_RIGHT
    jz .view
    cmp byte [ffs_state], FFST_PLAY
    jne .view
    mov byte [ffe_quiet], FFOV_QUIET
    cmp byte [ffo_age], 3       ; (nor do the colours go in its first six)
    jbe .r
    mov byte [ffo_age], 3
.r:
    ret
.view:                          ; (AND THE IMAGE IN WHICH THE VIEW LEAVES AN END, or goes from one to the other:
    mov ax, [ffe_cam]           ; the module puts the next one's colours together, 14k clocks)
    cmp ax, FFZ_LOW0 - 200 + 1
    sbb ah, ah                  ; AH = 0: the low end; AL is not what it was
    cmp word [ffe_cam], FFZ_TOP1
    sbb al, al                  ; AX = 0FFFFh the top end, 0FF00h the gap, 0 the low
    xchg ax, [ffov_end]
    cmp ax, [ffov_end]
    je .r
    cmp byte [ffe_quiet], 1
    adc byte [ffe_quiet], 0
    ret

; ffov_fins - every image, first: A FLIPPER THAT CHANGES POSE writes its own addresses, and what lies
; over them would have holes, and keep a plate that is no more: it goes, in the same image (what is
; taken away is paid before the flippers), and is back when the images are clear again. Clobbers all
; but DS
ffov_fins:
    push ds
    pop es
    mov si, ffe_pose
    mov di, ffov_poses
    mov cx, 8
    repe cmpsw
    je .r
    mov si, ffe_pose
    mov di, ffov_poses
    xor cx, cx
.f:
    cmpsw
    je .n
    push si
    push di
    push cx
    mov ax, [si - 2]
    mov [di - 2], ax
    mov byte [ffov_half], 0FFh  ; (what is half made is dropped)
    mov si, cx                  ; SI = its record, 12 bytes: its box
    shl si, 1
    add si, cx
    shl si, 1
    shl si, 1
    add si, [ffe_l + FFL_FLIP]
    add si, byte FFJ_FLIP
%if FFJF_SIZE != 12 || FFJ_FLIP > 127
 %error "ffov_fins: a flipper's record is not where it reckons"
%endif
    mov bx, FFOG_PUFF
.s:
    cmp byte [ffov_pic + bx], 0FFh
    je .sn
    mov di, bx
    shl di, 1
    mov ax, [si + FFJF_X]       ; (addresses: four pixels)
    mov cx, [si + FFJF_W]
    shl ax, 1
    shl ax, 1
    shl cx, 1
    shl cx, 1
    mov dl, [ffov_halves + di]
    sub ax, [ffov_x + di]
    call .in
    jae .sn
    mov ax, [si + FFJF_Y]
    mov cx, [si + FFJF_H]
    mov dl, [ffov_halves + 1 + di]
    sub ax, [ffov_y + di]
    call .in
    jae .sn
.meet:
    push si
    call .gone
    pop si
.sn:
    dec bx
    jns .s
    pop cx
    pop di
    pop si
.n:
    inc cx
    cmp cx, byte 8
    jb .f
.r:
    ret
.in:                            ; CF = 1: a thing DL to either side of its place meets the box that begins AX
    neg ax                      ; from it and is CX long. Clobbers AX, CX, DX
    xor dh, dh
    add ax, dx
    add cx, dx
    add cx, dx
    cmp ax, cx
    ret
.gone:                          ; slot BX's is taken away, and nothing else is made in this image: the
    cmp byte [ffe_quiet], 1     ; cell is wanted for that, and what goes would go before its image
    adc byte [ffe_quiet], 0
    push bx
    mov byte [ffov_half], 0FFh
    mov byte [ffov_pic + bx], 0FFh
    mov ax, bx
    mov ah, FFV_LOOSE
    mov dx, 0FFh
    FFE_VCALL FFV_POSE
    pop bx
    push ds
    pop es
    ret

; ffov_wait - every image, first: while the writer has pieces to come it is told that one begins,
; till none has. Clobbers all but DS
ffov_wait:
    cmp byte [ffov_busy], 0
    je ffov_boxes.r
    mov al, [ffe_quiet]         ; (none is written in these, but his eyes)
    or al, [ffe_long]
    jz .on
    cmp byte [ffov_eyes], 0
    je ffov_boxes.r
.on:
    call cast_image
    mov es, [ffe_l + FFL_VDS]
    mov bx, [cast_cnt]
    cmp byte [es:bx], 0         ; (his face is whole)
    jne .f
    mov byte [ffov_eyes], 0
.f:
    xor ax, ax
    mov cx, CAST_N
.c:
    add al, [es:bx]
    inc bx
    loop .c
    push ds
    pop es
    or al, al
    jnz ffov_boxes.r
    mov [ffov_busy], al
    ret

; ffov_write - THE WRITER, in the middle of an image and not in what it leaves alone: what has begun
; to change is whole in some images more, and nothing else that can wait is done till it is. As
; long as the image has the time, or till every piece left lies under something. CF = 1: none
; was written. Clobbers all but DS
ffov_write:
..@ffo_t_wr0:
    mov cx, 9                   ; (asks at the most, three of them that write. A ball at rest has every
    xor si, si                  ; image begin with the beam at one place: with three asks what stood
.l:                             ; there was never written, and he had two heads till the ball went)
    push si
    push cx
    call ffov_time
    sub dx, FFOV_AFTER
    jbe .e
    xchg ax, dx                 ; AX = the counts it has, DX = those since the refresh on the
    cmp dx, [ffe_k + FFK_REFP]  ; glass began
    jb .b
    sub dx, [ffe_k + FFK_REFP]
.b:
    mov cx, 4
    FFE_VCALL FFV_HALF
    jc .e
    pop cx
    pop si
    xor ah, ah
    add si, ax                  ; (0: the beam is on one)
    cmp si, byte 3
    jae .d
    loop .l
    jmp short .d
.e:
    pop cx
    pop si
.d:
..@ffo_t_wr1:
    cmp si, 1                   ; (CF = 1: 0)
    ret

; ffov_time - DX = the PIT counts there are to this frame's sync, 0 if none; AX = those gone since
; the last. Clobbers nothing else
ffov_time:
    call ffe_wnow
    mov dx, 0
    jc .r
    mov dx, [ffe_k + FFK_REFP]
    test byte [ffe_set], FFS_RATE2
    jnz .one
    shl dx, 1
.one:
    cmp word [ffe_clipq], 0FFFFh ; (a clip or a page that is being drawn is still to have its part
    jne .less                   ; of the image)
    cmp byte [ffg_st], FFG_LIVE
    je .all
.less:
    sub dx, FFOV_DISP
.all:
    sub dx, ax
    jae .r
    xor dx, dx
.r:
    ret

; -----------------------------------------------------------------------------
; ffov_loose - an image of the loose things', two in three: ONE IS MADE AGAIN, as the image has
; the time: whole, or its cell in this one and the rest in the next. His head under the board
; and what goes with the ball first, the others in turn, and none of whose lines the view is
; far from. Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_loose:
..@ffo_t_ov2:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    call ffov_time
    mov bl, [ffov_half]
    cmp bl, 0FFh
    je .new
    cmp dx, FFOV_REST           ; THE REST of the one begun
    jb .r
    mov byte [ffov_half], 0FFh
    push bx
    mov ax, FFV_LOOSE << 8 | FFLO_REST
..@ffo_t_ro0:
    FFE_VCALL FFV_POSE
..@ffo_t_ro1:
    pop bx
    or al, al
    jz .r                       ; (it was dropped: what is there is as it was)
    xor bh, bh
    mov si, bx
    shl si, 1
    mov al, [ffov_next]
    mov cx, [ffov_next + 2]
    mov dx, [ffov_next + 4]
.is:                            ; slot BX, SI = 2 BX, shows picture AL at CX, DX
    mov [ffov_pic + bx], al
    mov [ffov_x + si], cx
    mov [ffov_y + si], dx
.r:
    ret
.new:
    cmp dx, FFOV_CELL
    jb .r
    mov al, 0
    cmp dx, FFOV_WHOLE
    jae .try
    mov al, FFLO_HALF
.try:
    mov [ffov_go], al
    mov bx, FFOV_PEEK
    call ffov_try
    jc .r
    mov bx, FFOG_PUFF
    call ffov_try
    jc .r
    mov cx, FFOG_PUFF
.next:
    mov bx, [ffov_turn]
    inc bx
    cmp bx, byte FFOG_PUFF
    jb .t
    xor bx, bx
.t:
    mov [ffov_turn], bx
    push cx
    call ffov_try
    pop cx
    jc .r
    loop .next
    ret
; ffov_try - slot BX: what it is to show, and CF = 1 if that is not what it does: it was asked for
ffov_try:
    mov si, bx
    shl si, 1
    shl si, 1
    mov ax, [ffe_cam]           ; is the view near its lines?
    cmp ax, [ffov_view + si]
    jb .out
    cmp ax, [ffov_view + si + 2]
    jbe .near
.out:                           ; ONE THAT IS LEFT BEHIND GOES: it lies on his face, or the pelican, and
    push bx                     ; what is under it waits for it to be gone; and he would be under the
    jmp short .away             ; board yet when the view comes back
.near:
    cmp bl, FFOV_PEEK
    jne .go
    cmp byte [ffov_eyes], 0     ; (he stays under the board till his face above has its eyes)
    jne .r1
.go:
    push bx
    cmp bl, FFOV_PEEK
    jne .goes
    mov ah, [ffov_pic + FFOV_PEEK]
    mov al, [ffo_ps + FFOX_PEEK]
    mov cx, 144
    mov dx, 322
    add al, FFOVP_PEEK - 1
    cmp ah, 0FFh                ; (HE COMES ONLY ON THE WAY DOWN: an image that had no time for it may
    je .comes                   ; have been that of his way back; and seen, he stays half a second)
    cmp al, FFOVP_PEEK
    jae .have
    cmp byte [ffov_seen], FFOV_STAYS
    jb .stands
.away:
    mov al, 0FFh
    jmp short .have
.comes:
    cmp byte [ffo_back], 0
    jne .away
    mov byte [ffov_seen], 0
    cmp al, FFOVP_PEEK
    jae .have
    jmp short .away
.stands:
    mov al, ah
    jmp short .have
.goes:
    mov al, bl
    call ffo_goes
    pop bx
    push bx
    cmp al, 0FFh
    je .have
    cmp bl, FFOG_DIVER
    ja .n4
    je .n3
    cmp al, FFOG_GULL_THIEF_UP  ; a gull, or the thief
    jb .bird
    add al, FFOVP_THIEF - FFOG_GULL_THIEF_UP
    cmp cx, byte 16             ; (going over the edge: the half of him)
    jge .have
    mov al, FFOVP_EDGE
    jmp short .have
.bird:
    shl bl, 1
    shl bl, 1
    add al, bl
    jmp short .have
.n3:
    add al, FFOVP_DIVER
    jmp short .have
.n4:
    cmp bl, FFOG_BOTTLE
    ja .n6
    je .n5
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
    jmp short .have
.n5:
    add al, FFOVP_BOTTLE
    jmp short .have
.n6:
    add al, FFOVP_PUFF
.have:                          ; AL = the picture (0FFh: away), CX, DX its place
    pop bx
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
    push bx
    push si
    push ax
    push cx
    push dx
    mov si, dx
    mov dl, al
    xor dh, dh
    mov ah, FFV_LOOSE
    cmp al, 0FFh
    mov al, bl
    je .now                     ; (one that goes is one asking)
    or al, [ffov_go]
.now:
..@ffo_t_lo0:
    FFE_VCALL FFV_POSE
..@ffo_t_lo1:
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
    cmp al, 0FFh
    je .is
    cmp byte [ffov_go], 0
    je .is
    mov [ffov_half], bl
    mov [ffov_next], al
    mov [ffov_next + 2], cx
    mov [ffov_next + 4], dx
    stc
    ret
.is:
    call ffov_loose.is
    stc
    ret
.held:                          ; TWO MEET: this one stays where it is, till the other is by; its
    cmp cx, [ffov_x + si]       ; wings do not
    jne .stay
    cmp dx, [ffov_y + si]
    je .r1
.stay:
    cmp al, [ffov_pic + bx]
    je .r1
    cmp byte [ffov_pic + bx], 0FFh
    je .r1
    mov cx, [ffov_x + si]
    mov dx, [ffov_y + si]
    jmp short .ask
.r1:
    clc
    ret

    align 2, db 0
ffov_view:                      ; the views a slot's things may be in, or come into: from, to
    dw 0, 235, 0, 235, 0, 235, 110, 440, 160, 440, 50, 350, 0, 440, 80, 400
ffov_halves:                    ; ...and as much of a slot's things, from their places, or more
    db 18, 15, 18, 15, 18, 15, 29, 10, 27, 19, 18, 7, 27, 32
ffov_poses: times 8 dw 0
ffov_x:     times FFOV_N dw 0   ; where each is, and what it shows
ffov_y:     times FFOV_N dw 0
ffov_turn:  dw 0
ffov_busy:  db 0                ; the writer has pieces to come,
ffov_eyes:  db 0                ; 1: his face above is to have its eyes back, and has not all of them
ffov_shy:   db 0                ; ...and is not asked for them for so many images more
ffov_go:    db 0                ; FFLO_HALF: by halves
ffov_keys:  db 0
ffov_seen:  db 0                ; images since his head came under the board, to FFOV_STAYS
    align 2, db 0
ffov_end:   dw 0                ; which end the last image's view was in
ffov_next:  dw 0, 0, 0          ; what the one half made is to show, and where
ffov_half:  db 0FFh             ; the slot whose cell is made and not yet shown
    align 2, db 0
ffov_want:  times CAST_N db 0   ; the boxes' poses, as the writer numbers them
ffov_pic:   times FFOV_N db 0FFh
    align 2, db 0
