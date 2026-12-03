; =============================================================================
; apps/bonanza/bztest.asm - BONANZA's TEST PART, BZTEST.BIN (SPEC.md 141.26.6.2)
;
; The BZDEV=1 build's code that only a row reaches and that needs nothing of
; the package but its bss - the AUTOPILOT (bz_auto, bz_want, bz_abs) and the
; SCRIPTED camera's step (bz_camera's .script and .sax) - out of the resident
; image, whose 64KB the measuring build had all but spent (SPEC.md 141.26.6.1),
; and since SPEC.md 141.25.4.5 that build's copy of the BALL GENERATOR
; (bzballgen.inc, run once at the open: its one table, bg_nib, read through CS),
; and into a lazy, compressed OP_SEG row of that build alone, fetched by
; bz_entry before anything else and HELD for the instance.  The shell part's
; shape (SPEC.md 141.19.2), taken whole:
;   1. ITS OWN CODE THROUGH CS: nothing here is WRITTEN through CS, and it reads
;      no table of its own (the script's cycle, bz_scyc, stays in the package,
;      where a row pokes it, and comes in SI), so on kern_mega, where CS is the
;      claim's code alias (op_cseg), it is plain.
;   2. THE PACKAGE THROUGH DS: every vector is entered with DS = the package,
;      and its bss is named by bzlink.inc, which names NO code label.
;   3. IT NEVER CLAIMS: no OSAPI_MEM_*, no fetch, no task.
; The code is the package's as it stood (bzgame.inc, 3c193ca), moved whole:
; only bz_auto's return is far, .script's `jmp .moved` a far return (the
; package's stub jumps there) and bz_scyc read through SI.
; =============================================================================
cpu 8086
org 0
%include "os88api.inc"
%include "bzcourse.inc"         ; the course tables' macros (identical equates)
%include "bzlink.inc"           ; the package's constants and bss (pxlink)
%include "bztest.inc"

    dw BZT_SIG0, BZT_SIG1
    dw BZL_IMAGE, BZL_BSS
    times BZT_VEC - ($ - $$) db 0   ; (a negative count fails: the head is BZT_VEC bytes)
    times ($ - $$) - BZT_VEC db 0
bzt_v0: jmp near bz_auto            ; BZT_AUTO (each entered from outside, by far call)
bzt_v1: jmp near bzt_script         ; BZT_SCRIPT
bzt_v2: jmp near bzt_ballgen        ; BZT_BALLGEN
    times BZT_VEC + BZT_VECB * BZT_NVEC - ($ - $$) db 0
    times ($ - $$) - BZT_VEC - BZT_VECB * BZT_NVEC db 0

bz_auto:
    push ax
    push cx
    push dx
    push si
    push di
    push es
    mov es, [bz_cseg]           ; the route is the course part's (141.10.5.2)
.again:
    mov si, [bz_wp]
    shl si, 1
    shl si, 1
    add si, [bz_wayoff]
    mov ax, [es:si]             ; AX = the way's x
    mov di, [es:BZC_GRID]
    mov di, [es:di + BZG_X0]
    xor di, ax
    and di, 1                   ; DI = 1 a FIELD way (141.28.10)
    jz .plane
    xor ax, 1                   ; (its own x)
    mov cx, [bz_by]             ; the ball's GROUND point: (by + gz) >> 8
    mov dx, [bz_by + 2]
    add cx, [bz_gz]
    adc dx, [bz_gz + 2]
    mov cl, ch
    mov ch, dl
    neg cx
    add cx, [es:si + 2]         ; CX = dy
    jmp short .dx
.plane:
    mov cx, [es:si + 2]
    sub cx, [bz_by + 1]         ; CX = dy
.dx:
    sub ax, [bz_bx + 1]         ; AX = dx, px
    mov dx, [bz_wp]
    inc dx
    cmp dx, [bz_nway]
    jae .steer                  ; the last one is held
    mov dx, ax
    call bz_abs
    cmp dx, BZ_REACH
    jae .steer
    mov dx, cx
    call bz_abs
    cmp dx, BZ_REACH
    jae .steer
    inc word [bz_wp]            ; reached: the next
    jmp .again
.steer:
    xor bl, bl
    call bz_want                ; the velocity wanted in x
    xchg ax, cx                 ; CX = it, AX = dy
    call bz_want                ; AX = the velocity wanted in y
    mov dx, [bz_vy]             ; DX = the velocity compared in y
    or di, di
    jz .cmp
    mov dx, [bz_gvx]            ; a FIELD way: the ground's, no dz
    add dx, [bz_gvy]
    sar dx, 1
    mov si, [bz_wp]             ; the cruise floor, unless the last way or
    inc si                      ; nothing wanted
    cmp si, [bz_nway]
    jae .cmp
    mov si, ax
    or si, cx
    jz .cmp
.dbl:
    mov si, ax
    add si, BZ_FVMIN - 1
    cmp si, 2 * BZ_FVMIN - 1
    jae .cmp
    mov si, cx
    add si, BZ_FVMIN - 1
    cmp si, 2 * BZ_FVMIN - 1
    jae .cmp
    shl ax, 1
    shl cx, 1
    jmp short .dbl
.cmp:
    sub cx, [bz_vx]
    cmp cx, BZ_ACC / 2
    jle .notr
    or bl, BZ_K_R
    jmp short .y
.notr:
    cmp cx, -(BZ_ACC / 2)
    jge .y
    or bl, BZ_K_L
.y:
    sub ax, dx
    cmp ax, BZ_ACC / 2
    jle .notd
    or bl, BZ_K_D
    jmp short .out
.notd:
    cmp ax, -(BZ_ACC / 2)
    jge .out
    or bl, BZ_K_U
.out:
    pop es
    pop di
    pop si
    pop dx
    pop cx
    pop ax
    retf                        ; (far: the package called through BZT_AUTO)

; DX -> |DX| (the autopilot's alone: bz_camera tests a range unsigned)
bz_abs:
    or dx, dx
    jns .out
    neg dx
.out:
    ret

; AX = a distance, px (|AX| < 4096) -> AX = 8 x it, clamped to +-BZ_VMAX
bz_want:
    shl ax, 1
    shl ax, 1
    shl ax, 1
    cmp ax, BZ_VMAX
    jle .lo
    mov ax, BZ_VMAX
.lo:
    cmp ax, -BZ_VMAX
    jge .out
    mov ax, -BZ_VMAX
.out:
    ret


; -----------------------------------------------------------------------------
; bz_camera's SCRIPTED step (BZT_SCRIPT): SI = bz_scyc, CL = bz_lsh
; -----------------------------------------------------------------------------
bzt_script:
    ; --- bz_camscr's SCRIPTED camera (SPEC.md 141.17.6.7, bbcourse.Glide.
    ; _script): the cycle's (row, column) step, each held BZ_SCR_HOLD frames;
    ; an axis whose step would leave the ball's footprint (141.4's, from
    ; px & ~3) less than BZ_SCR_MX px / BZ_SCR_MY lines inside steps one unit
    ; toward the ball instead.  No heavy rule; LATTICE's state is not touched.
    ; bz_camera's .moved clamps it to the course (a cut step is lost) ---
    mov al, [bz_scnt]
    mov bl, al
    inc ax
    or al, 80h                  ; (bit 7: the script ran, 141.17.6.7's cut)
    mov [bz_scnt], al
    and bx, 38h                 ; (count >> 3) & 7, two bytes an entry
    shr bx, 1
    shr bx, 1
    mov ax, [si + bx]           ; AL = its row step, AH = its column's (SI = bz_scyc)
    push ax
    mov si, bz_R0               ; rows: the footprint's top line, kept
    mov dx, [bz_py]             ; BZ_SCR_MY inside
    sub dx, BZ_SCR_MY
    mov bx, BZ_LINES - BZ_BAL_ROWS - 2 * BZ_SCR_MY
    call .sax                   ; (CL = bz_lsh)
    mov [bz_R0n], ax
    pop ax
    mov al, ah
    mov si, bz_c0               ; columns: its left px (px & ~3), kept
    mov dx, [bz_px]             ; BZ_SCR_MX inside
    and dl, 0fch
    sub dx, BZ_SCR_MX
    mov bx, [bz_W]
    shl bx, 1
    shl bx, 1
    shl bx, 1
    sub bx, BZ_FOOTW + 2 * BZ_SCR_MX
    mov cl, 3
    call .sax
    mov [bz_c0n], ax
    retf                        ; (bz_camera's .moved clamps it)
; one axis: AL = its scripted step, SI -> its position P, CL = log2 of its
; unit, DX = the footprint's first px or line less the margin, BX = the most
; DX may lie past the window's first after the step -> AX: P + the step, or
; one unit toward the ball when that would leave the footprint less than the
; margin inside
.sax:
    cbw
    add ax, [si]
    push ax
    shl ax, cl
    sub dx, ax
    pop ax
    jl .sdec
    cmp dx, bx
    jle .sret
    mov ax, [si]
    inc ax
    ret
.sdec:
    mov ax, [si]
    dec ax
.sret:
    ret

; BZT_BALLGEN - THE BALL GENERATOR (SPEC.md 141.25.5, 141.26.6.2): bzballgen.inc
; whole, the shipped build's resident routine, here in the BZDEV=1 build alone -
; whose image had grown past APP_MAX_SIZE (SPEC.md 141.25.4.4).  It runs ONCE,
; at the open (bz_bget), so the far call costs nothing a measurement sees.  Its
; one table, bg_nib, is read through CS here (BG_INPART); everything else is
; the package's bss (bz_boxbuf) and the part's ES.  It never claims.
bzt_ballgen:
    call bz_ballgen
    retf
%define BG_INPART
%include "bzballgen.inc"
