; =============================================================================
; os8088 - apps/flipper/ffocv.inc - EIGHT WAYS' CAST AND LOOSE THINGS ON A VGA (FLIPPER-SPEC
; 120.17, 120.18): what ffocc.inc says, asked of the module. The boxes are the cast's writer's
; (ffcastq.inc; tools/ffsurfcast.py parts() has them in this order), written in what an image
; has left; ONE loose thing is made again in an image, and none in one that has a flipper at
; work, is long, or has spent its time. tests/flipper/ffo7.py holds the glass to it.
; =============================================================================
CAST_N      equ 8               ; face, pelican, boy, clam, moray, wreck, gondola, what a gull let go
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
FFOV_FAR    equ 15              ; lines a thing may move and its cell hold both places
FFOV_LEAST  equ 16500           ; PIT counts a thing's making and what comes after it want

; ffov_init - every box and thing as the plate has them. Clobbers AX, CX, DI, ES
ffov_init:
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

; ffov_wait - every image, first: while the writer has pieces to come it is told that one begins,
; till none has. Clobbers all but DS
ffov_wait:
    mov byte [cast_hit], 0
    cmp byte [ffov_busy], 0
    je ffov_boxes.r
    call cast_image
    mov es, [ffe_l + FFL_VDS]
    mov di, [cast_cnt]
    xor ax, ax
    mov cx, CAST_N / 2
    repe scasw
    push ds
    pop es
    jne ffov_boxes.r
    mov [ffov_busy], al
    ret

; -----------------------------------------------------------------------------
; ffov_loose - an image of the loose things': THE ONE THAT WAS PICKED in the image before is
; made again, if there is the time; ffov_pick, at the end of the cast's image, which has the
; time to look: his head under the board and what goes with the ball first, the others in
; turn, and none of whose lines the view is far from. [ffov_next] = its slot, 0FFh none.
; Clobbers all but DS
; -----------------------------------------------------------------------------
ffov_loose:
..@ffo_t_ov2:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne ffov_pick.r
    cmp byte [cast_hit], 0      ; (the writer has had one made again)
    jne ffov_pick.r
    mov al, [ffe_hot]
    or al, [ffe_long]
    jnz ffov_pick.r
    call ffe_wnow
    jc ffov_pick.r
    mov dx, [ffe_k + FFK_REFP]
    test byte [ffe_set], FFS_RATE2
    jnz .one
    shl dx, 1
.one:
    sub dx, FFOV_LEAST
    jbe ffov_pick.r
    cmp ax, dx
    jae ffov_pick.r
    mov bl, [ffov_next]
    cmp bl, 0FFh
    je ffov_pick.r
    xor bh, bh
    mov byte [ffov_go], 1
    jmp short ffov_try
ffov_pick:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    mov byte [ffov_go], 0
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
    mov byte [ffov_next], 0FFh
.r:
    ret
; ffov_try - slot BX: what it is to show, and CF = 1 if that is not what it does: it is asked for
; ([ffov_go]) or picked
ffov_try:
    mov si, bx
    shl si, 1
    shl si, 1
    mov ax, [ffe_cam]           ; is the view near its lines?
    cmp ax, [ffov_view + si]
    jb .r1
    cmp ax, [ffov_view + si + 2]
    ja .r1
    push bx
    cmp bl, FFOV_PEEK
    jne .goes
    mov al, [ffo_ps + FFOX_PEEK]
    mov cx, 144
    mov dx, 322
    add al, FFOVP_PEEK - 1
    cmp al, FFOVP_PEEK
    jae .have
.away:
    mov al, 0FFh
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
    cmp cx, byte 21             ; (going over the edge: the half of him)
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
    cmp cx, 275
    jg .left
    cmp cx, byte 49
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
    je .same
    cmp ah, 0FFh                ; (it was away: wherever)
    je .ask
    cmp al, 0FFh
    je .ask
    call .far
    jbe .ask
    mov al, 0FFh                ; TOO FAR FOR ITS CELL TO HOLD BOTH: away, and there in its next
    jmp short .ask
.same:
    cmp al, 0FFh
    je .r1
    call .far
    or di, di
    jnz .same1
    cmp bp, byte 1              ; (a pixel to one side is not worth it)
    jbe .r1
.same1:
    cmp di, byte FFOV_FAR
    ja .gone
    cmp bp, [ffov_wide + si]
    jbe .ask
.gone:
    mov al, 0FFh
.ask:
    mov [ffov_next], bl
    cmp byte [ffov_go], 0
    je .picked
    mov [ffov_pic + bx], al
    mov [ffov_x + si], cx
    mov [ffov_y + si], dx
    mov si, dx
    mov dl, al
    xor dh, dh
    mov al, bl
    mov ah, FFV_LOOSE
..@ffo_t_lo0:
    FFE_VCALL FFV_POSE
..@ffo_t_lo1:
.picked:
    stc
    ret
.r1:
    clc
    ret
.far:                           ; BP, DI = how far across and down it is from where it was; CF or
    mov bp, cx                  ; ZF: its cell holds both
    sub bp, [ffov_x + si]
    jns .f1
    neg bp
.f1:
    mov di, dx
    sub di, [ffov_y + si]
    jns .f2
    neg di
.f2:
    cmp di, byte FFOV_FAR
    ja .f3
    cmp bp, [ffov_wide + si]
.f3:
    ret

    align 2, db 0
ffov_view:                      ; the views a slot's things may be in, or come into: from, to
    dw 0, 235, 0, 235, 0, 235, 110, 440, 160, 440, 50, 350, 0, 440, 80, 400
ffov_wide:                      ; pixels it may move and its cell hold both places
    dw 23, 23, 23, 8, 12, 30, 12, 0
ffov_x:     times FFOV_N dw 0   ; where each is, and what it shows
ffov_y:     times FFOV_N dw 0
ffov_turn:  dw 0
ffov_busy:  db 0                ; the writer has pieces to come,
ffov_next:  db 0FFh             ; the slot that is to be made again
ffov_go:    db 0
    align 2, db 0
ffov_want:  times CAST_N db 0   ; the boxes' poses, as the writer numbers them
ffov_pic:   times FFOV_N db 0FFh
    align 2, db 0
