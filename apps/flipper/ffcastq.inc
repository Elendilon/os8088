; =============================================================================
; os8088 - apps/flipper/ffcastq.inc - A TABLE'S SIDE OF ITS CAST (FLIPPER-SPEC 121): what
; stands in one place and changes its picture, on a VGA. Source for a table's own code, as
; fffin.inc is; the poses are tools/ffcast.py's, in the table file's FFC_CAST, and the
; writer is the video module's (ffcast.inc).
;
; THE TABLE HAS: CAST_N, how many boxes. IT CALLS, on a VGA (they do nothing on another card):
;   cast_init    from its FFTH_INIT
;   cast_image   in every image, from its FFTH_PROPS and BEFORE it asks for a loose thing:
;                [cast_hit] = the bit of a slot that has been made again in it, where it was. It is
;                not to be moved in this image, nor is one that shares its cell
;   cast_ask     AL = a box, DL = the pose it is to show, as often as it likes -> AL = its pieces
;                that do not show it yet (0: it is there). What was asked before is dropped
; A FLIPPER THAT IS WON OR LOST (119.7) is a box of two poses, 0 without it and 1 with it as it
; rests, with the flipper's number as the box's sprite; its poses in the store are those of one
; that is always there. cast_fin says when its strokes may be shown.
; The labels are cast_*. Nothing here writes through CS.
; =============================================================================

cast_init:
    push ds
    pop es
    mov di, cast_p              ; (every box in its pose 0, as the plate has it)
    mov cx, CAST_N
    xor ax, ax
    rep stosb
%ifdef CAST_REST
    mov di, cast_h
    mov cx, CAST_N
    rep stosb
%endif
    ret

; cast_image - Clobbers all but DS
cast_image:
    mov byte [cast_hit], 0
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .r
    call ffe_wnow               ; DX = the counts since the refresh on the glass began
    xchg ax, dx
.m:
    mov ax, dx
    sub ax, [ffe_k + FFK_REFP]
    jb .in
    xchg ax, dx
    jmp short .m
.in:
%ifmacro CAST_SOFT 0
    CAST_SOFT                   ; (AL = 0FFh, or 0FEh: nothing with care)
    mov ah, FFV_CAST
%else
    mov ax, FFV_CAST << 8 | 0FFh
%endif
    FFE_VCALL FFV_POSE
    mov [cast_hit], al
    mov [cast_cnt], cx
.r:
    ret

; cast_ask - Clobbers all but DS
cast_ask:
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .none
    xor bh, bh
    mov bl, al
    cmp dl, [cast_p + bx]
    jne .go
    mov es, [ffe_l + FFL_VDS]   ; (as asked: how much of it is there, the module's own count)
    add bx, [cast_cnt]
    mov al, [es:bx]
    push ds
    pop es
    ret
.go:
    mov [cast_p + bx], dl
    mov ah, FFV_CAST
    FFE_VCALL FFV_POSE
    ret
.none:
    xor al, al
    ret

; cast_fin - AL = the box of a flipper that is won or lost, AH = 1 it is there, BX = 2 x the
; flipper: in every image, behind the engine's own look at the places. While the glass has it not,
; or not whole, it is in pose CAST_REST, whatever its place is: its strokes' pictures are of one
; that is there. It is taken away when it has come to rest. Clobbers all but DS
; (CAST_POSES, FFJ_NPOSE's number.)
%ifdef CAST_REST
cast_fin:
    push bx
    push ax
    mov dl, ah
    call cast_ask
    mov cl, al
    pop ax
    pop bx
    mov di, ax
    and di, 0FFh                ; DI = the box
    or cl, cl
    jnz .rest
    or ah, ah
    jz .rest
    cmp byte [cast_h + di], 0   ; there, and all of it: the engine's own pose stands -
    je .r                       ; but it was at rest till now, and one held up has not
    mov byte [cast_h + di], 0   ; moved since (ffe_poses' rounding)
    mov ax, [ffs_fp + bx]
    mov dx, CAST_POSES - 1
    mul dx
    mov di, [ffq + FFQ_SWING0 + bx]
    mov dx, di
    shr dx, 1
    add ax, dx
    xor dx, dx
    div di
    jmp short .set
.rest:
    mov byte [cast_h + di], 1
    mov ax, CAST_REST
.set:
    call ffe_setpose
.r:
    ret
cast_h:     times CAST_N db 0
    align 2, db 0
%endif
cast_p:     times CAST_N db 0   ; a box's pose, as asked
cast_hit:   db 0
    align 2, db 0
cast_cnt:   dw 0                ; where the module counts the pieces that are to come (cast_image)
