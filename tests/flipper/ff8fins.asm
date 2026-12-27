; =============================================================================
; os8088 - tests/flipper/ff8fins.asm - A TEST TABLE WITH EIGHT FLIPPERS of its own kind
; (FLIPPER-SPEC 119.6; tests/flipper/ff8.py), for apps/flipper/fffin.inc and ffturn.inc and
; what the engine and the VGA's module have for them. Not in the package, on no disk.
;
; EIGHT WAYS' map, plate and flippers (docs/plans/floppy-flipper/surf/), and a step that
; stands in: a ball that falls over the sea and rises under it, put at another place
; every T_STAY steps, some of the flippers there and some not. Its model is ff8sim.py,
; whose flippers are osim.py's own.
;
; F8_CAST (ff8cast.asm): THE SAME WITH A CAST (121.7; tests/flipper/ff8cast.py) - EIGHT WAYS' own faces, pelican,
; boy, clam and moray, asked for by the host a byte a box ([f8_want]), the last four flippers
; put there and taken away by it, and five loose things the host moves ([f8_loose]).
; =============================================================================
    cpu 8086
%define FF_TABINC "ff8fins.inc"
%include "fftbegin.inc"
FFT_NFL     equ F8_N
FFT_NFIB    equ F8_NB
FFT_REGO    equ 0
FFT_NTSZ    equ 0               ; (no normals)
%ifdef F8_CAST
TURN_PL     equ 0               ; (they are on the plate the store is made of, at rest; the cast takes them off it)
CAST_N      equ F8_BOXES
%define CAST_REST 0
CAST_POSES  equ 5
%else
%define FIN_AWAY 3              ; the pose of one that is not there: the plate
FIN_POSES   equ 5
TURN_PL     equ FIN_AWAY
%endif
%define FFT_Z0 f8_z0
%define FFT_Z1 f8_z1
%define FFT_HOOKS f8_init, f8_none, f8_reset, f8_step, f8_cell, f8_none, f8_none, \
    f8_none, f8_props, f8_ride, f8_where, f8_none, ffe_ownfx, f8_none, f8_held, \
    0, f8_none, f8_none, f8_none, f8_none, f8_none, f8_none, f8_none, \
    f8_none, f8_none, f8_none, f8_none, f8_clips, 0, 0
%include "ffthead.inc"

f8_init:
%ifdef FF_TEST
    mov word [ffe_tlist], f8_tlist
%endif
%ifdef F8_CAST
    call cast_init
%endif
    jmp turn_init
f8_none:
    ret
f8_cell:                        ; (nothing over the map)
    xor al, al
    ret
f8_held:
    xor cl, cl
    ret
f8_where:
    mov si, ffs_x
    mov byte [ffe_hide], 0
    ret
f8_ride:
%ifdef FF_TEST
    mov ax, [ffe_bcy]
    mov [ffe_bmy], ax
%endif
    ret
%ifdef F8_CAST
f8_props:
    call cast_image
    xor si, si                  ; what the host asked for
.b:
    mov ax, si
    mov dl, [f8_want + si]
    push si
    call cast_ask
    pop si
    inc si
    cmp si, F8_BOXES - 4
    jb .b
    mov bx, 8                   ; the last four flippers
    mov ax, F8_BOXES - 4
    mov cl, [fin_on]
    shr cl, 1
    shr cl, 1
    shr cl, 1
    shr cl, 1
.f:
    xor ah, ah
    shr cl, 1
    adc ah, 0
    push ax
    push bx
    push cx
    call cast_fin
    pop cx
    pop bx
    pop ax
    inc ax
    inc bx
    inc bx
    cmp bl, 16
    jb .f
    cmp word [ffe_k + FFK_KIND], FFK_VGA
    jne .t
    xor si, si                  ; the loose things: a picture (0FFFFh: as it is), its x, its line
.l:
    mov bx, si
    shl bx, 1
    add bx, si
    shl bx, 1
    mov dx, [f8_loose + bx]
    cmp dx, 0FFFFh
    je .ln
    mov ax, si
    mov cl, al
    mov ah, [cast_hit]
    shr ah, cl
    test ah, 1                  ; (it has had its move of this image)
    jnz .ln
    mov word [f8_loose + bx], 0FFFFh
    mov cx, [f8_loose + bx + 2]
    push si
    mov si, [f8_loose + bx + 4]
    mov ah, FFV_LOOSE
    FFE_VCALL FFV_POSE
    pop si
.ln:
    inc si
    cmp si, F8_SLOTS
    jb .l
.t:
    jmp turn_image
%else
f8_props:
    call fin_show
    jmp turn_image
%endif

f8_reset:
    mov al, 0Fh
    call fin_reset
    mov word [f8_left], 1       ; (the first step puts the ball)
    mov word [f8_at], F8_PLACES - 1
    ret

f8_step:
..@f8_t_0:
    inc word [ffs_t]
    jnz .t
    inc word [ffs_t + 2]
.t:
    mov word [ffs_nev], 0
    mov ah, al
    xchg ah, [f8_last]
    not ah
    and ah, al                  ; AH = what went down
    push ax
    xor cx, cx                  ; SPACE: his own two are held down out of the ball's way
    cmp cx, [f8_dunk]
    je .d0
    dec word [f8_dunk]
.d0:
    cmp cx, [f8_dunk]
    jne .d1
    test ah, FFI_PLUNGE
    jz .d1
    mov ax, [ffq + FFQ_DUNK_N]
    mov [f8_dunk], ax
    mov [fin_side], cx
    mov [fin_side + 2], cx
.d1:
    mov al, cl
    cmp cx, [f8_dunk]
    je .d2
    mov al, 3
.d2:
    cmp al, [fin_held]
    je .d3
    mov [fin_held], al
    mov byte [fin_new], 0FFh
.d3:
    dec word [f8_left]
    jnz .put9
    mov ax, [ffq + FFQ_T_STAY]  ; ANOTHER PLACE, and which of them are there
    mov [f8_left], ax
    mov ax, [f8_at]
    inc ax
    cmp ax, F8_PLACES
    jb .p1
    xor ax, ax
.p1:
    mov [f8_at], ax
    mov dx, F8P_SIZE
    mul dx
    add ax, [ffe_l + FFL_PROPS]
    add ax, FFO_SIZE
    mov si, ax
    push ds
    pop es
    mov di, ffs_x
    mov cx, 6
    rep movsw
    lodsw
    mov [fin_on], al
    mov byte [fin_new], 0FFh
.put9:
    pop ax
    call fin_move
..@f8_t_1:
    mov ax, [ffq + FFQ_T_G]     ; the pull: down over the sea, up under it
    mov dx, [ffs_y + 2]
    mov bx, [ffs_y]
    cmp dx, [ffo + FFO_WET + 2]
    jne .w
    cmp bx, [ffo + FFO_WET]
.w:
    jbe .g
    mov ax, [ffq + FFQ_T_L]
.g:
    add [ffs_vy], ax
    call ffp_clamp
    cmp ax, [ffq + FFQ_SUB_V]
    mov ax, [ffs_vx]
    mov dx, [ffs_vy]
    jg .two
    xor cl, cl
    call ffp_move
    jmp short .fins
.two:
    sar ax, 1
    sar dx, 1
    mov cl, 1
    call ffp_move
    mov ax, [ffs_vx]
    mov bx, ax
    sar bx, 1
    sub ax, bx
    mov dx, [ffs_vy]
    mov bx, dx
    sar bx, 1
    sub dx, bx
    mov cl, 1
    call ffp_move
.fins:
    mov si, ffs_x
    mov di, f8_x0
    call .copy
..@f8_t_2:
    call fin_ball
..@f8_t_3:
    call ffp_clamp
    call ffp_here
    jz .free
    mov si, f8_x0               ; pinched: where the move left it
    mov di, ffs_x
    call .copy
    call fin_forget
.free:
..@f8_t_4:
    ret
.copy:
    push ds
    pop es
    mov cx, 4
    rep movsw
    ret

%include "fffin.inc"
%include "ffturn.inc"
%ifdef F8_CAST
%include "ffcastq.inc"
f8_want:    times F8_BOXES db 0
    align 2, db 0
f8_loose:   times 3 * F8_SLOTS dw 0FFFFh
%endif

f8_clips:   db 0, 0FFh
    align 2, db 0
f8_z0:
f8_left:    dw 0                ; steps until the next place
f8_at:      dw 0                ; ...and which it is at
f8_dunk:    dw 0
f8_last:    db 0, 0             ; the last step's inputs
f8_z1:
f8_x0:      dd 0, 0
%ifdef FF_TEST
f8_tlist:                       ; a step's snapshot: places and bytes
    dw ffs_x, 14, ffs_fp, 16, fin_side, 16, fin_band, 4, fin_on, 1, f8_left, 6
    dw ffs_t, 4, ffs_nev, 18
    dw 0, 0
%endif
%include "fftend.inc"
