; =============================================================================
; apps/bonanza/fam/seesaw.asm - BONANZA's SEE-SAW FAMILY (SPEC.md 137.42, the
; props round's P9), held equal to bbcourse.TiltFamily at every step.
;
; A see-saw is a TILT PLATE of NX x NY cells (2, 4 or 6 along its axis, 1 - 2
; across) on a pivot at its middle, in three POSES: 0 its rest, 1 FLAT, 2 its
; other end down.  Pose P's slope is s = (1 - P), negated when its REST has
; the plus end down; its cell k along the axis is a slope cell at
; z0 = PZ + 2 s (k - L / 2) quarter units (SPEC.md 137.48.4), its slopes byte
; s along the axis.
;   the PLATE's record: +16 FSB (a BYTE of bz_fst, the pose: RESPAWN class, so
;          a respawn puts it at rest), +18 NX, +19 NY, +20 TLF_AXY (its axis
;          is y) | TLF_PLUS (its rest has the plus end down), +21 PZ; its
;          anchor (+2, +3) its first cell.  No OBS: no owner.
;   a LANE's record (the second kind): +18 its plate's record.
; Hooks: RESET (the slot zeroed, every lane MARKED: the engine has put every
; plate at rest), CELL (every plate cell in the window written from its pose:
; +0 z0 and +1 the slopes, kind, surface and flags kept; idempotent), STEP (the
; WEIGHT: the ball grounded and whole on a plate's cell, on one half for
; BZ_TL_DW<ball> steps - BZ_TL_TS from FLAT - moves the pose one toward that
; half down: its byte written, the refill asked, its lanes marked, and the ball
; CARRIED, z the new floor at its point), POSE (a lane: its plate's pose).
; The slot (bz_fsl + BZF_SLOT AL): +0 the plate the count is for (its element
; + 1, 0 none), +1 the COUNT.
;
; A FAMILY PART (SPEC.md 137.25.6.2), linked against the package's bss as the
; probe is (bzlink.inc: no code label).  Every hook: `call far`, DS = ES = the
; package, AL = the slot, AH = the argument, BX = the element; `retf`.
; =============================================================================
cpu 8086
org 0
%include "os88api.inc"
%include "bzcourse.inc"
%include "bzlink.inc"
%include "fam/bzfwalk.inc"

TL_NX       equ 18              ; the plate's record
TL_NY       equ 19
TL_FL       equ 20
TL_PZ       equ 21
TL_PLATE    equ 18              ; a lane's: its plate
TLF_AXY     equ 1               ; +20's flags: the axis is y,
TLF_PLUS    equ 2               ; ...the rest has the plus end down,
TLF_TIME    equ 4               ; ...it is TIMED (SPEC.md 137.42.11):
TL_MASK     equ 22              ; +22 its period less 1,
TL_FLAT     equ 23              ; +23 its steps FLAT each half period,
TL_SEED     equ 24              ; +24 its seed
%if TLF_AXY != BZ_TL_FAXY || TLF_PLUS != BZ_TL_FPLUS || TLF_TIME != BZ_TL_FTIME
 %error "the plate's +20 flags are bbcourse's TL_FAXY and TL_FPLUS"
%endif
%if BZ_FK_SEESAWLANE != BZ_FK_SEESAW + 1
 %error "the see-saw family's kinds are consecutive: the plate, its lane"
%endif

    db 'BF'
    db BZ_FID_SEESAW
    db BZ_FAMV_SEESAW
    dw BZL_IMAGE, BZL_BSS
    db BZ_FH_RESET | BZ_FH_STEP | BZ_FH_POSE | BZ_FH_CELL
    db 2, BZ_FK_SEESAW          ; two kinds: the plate, its lane
    db 0
    dw tl_reset, 0, 0, tl_step, tl_pose, tl_cell
%if $ - $$ != BZF_HDR
 %error "the family part's header is BZF_HDR bytes (SPEC.md 137.25.6.2)"
%endif

; RESET: the slot zeroed; each TIMED plate's byte its pose on this step (the
; engine has just put it at rest) and +2 their count; every lane marked
tl_reset:
    call tl_slot
    xor ax, ax
    mov [di], ax
    mov [di + 2], al
    call tl_pwalk               ; (the family's own records: 137.25.6.10)
.r:
    call tl_pnext
    jc .m
    test byte [es:si + TL_FL], TLF_TIME
    jz .r
    mov al, [bz_nstep]
    call tl_tpose
    call tl_sbyte
    mov [bx], al
    inc byte [di + 2]
    jmp short .r
.m:
    mov al, 0ffh                ; (every plate's lanes)
    call tl_mark
    retf

; CELL: every plate cell in the window written from its plate's pose.  A plate
; whose box is not within a cell of the window's centre (tl_box) has no cell
; there and is passed; one that has, and that the WEIGHT moves, WAKES the STEP
; (SPEC.md 137.42.16: bz_fwk 0, every step from this one's)
tl_cell:
    call tl_slot
    call tl_pwalk               ; ES = the course, the plates from the last
.r:
    call tl_pnext               ; ES:SI = a plate
    jc .x
    mov dx, [bz_nwin]           ; DL = wx, DH = wy
    mov ah, 1
    call tl_box
    jnc .r
    test byte [es:si + TL_FL], TLF_TIME
    jnz .in
    xor ax, ax                  ; (DI the slot)
    call tl_setwk
.in:
    push cx
    push di
    call tl_sbyte
    mov ch, [bx]                ; CH = its pose
    xor di, di                  ; DI = the window cell's offset in bz_nbr
    mov dh, [bz_nwin + 1]       ; DH = wy, DL = wx: the window's rows, by
    dec dh                      ; wy then wx (bz_nbr's order)
    mov bh, 3
.wy:
    mov dl, [bz_nwin]
    dec dl
    mov bl, 3
.wx:
    call tl_on                  ; one of the plate's cells?
    jae .no
    mov al, ch
    push cx
    call tl_cellz
    pop cx
    mov [bz_nbr + di], ax       ; +0 z0, +1 the slopes
.no:
    add di, 4
    inc dl
    dec bl
    jnz .wx
    inc dh
    dec bh
    jnz .wy
    pop di
    pop cx
    jmp short .r
.x:
    retf

; STEP, one walk of the plates.  Each TIMED plate to its pose on the next step
; (SPEC.md 137.42.11): on a change its byte, the refill (only with a cell of it
; in the window, 137.42.17), its lanes MARKED, and
; a ball grounded on it CARRIED.  Then the ball's WEIGHT - looked at only with
; the ball within TL_NEAR cells of a plate the weight moves; anywhere else it
; is the weight's "on no plate", +0 = 0.  Then its WAKE (137.42.16): every step
; while the ball is that near, or in a tube (its ghost crosses cells no window
; follows); else the step of the nearest timed plate's next change of pose
; (bz_fwkk: 4000h none, 0 the ball near)
tl_step:
    call tl_slot                ; DI = the slot
    call tl_bcell               ; DL, DH = the ball's cell
    mov word [bz_fwkk], 4000h
    call tl_pwalk
.t:
    call tl_pnext               ; ES:SI = a plate, BX its element
    jc .s
    test byte [es:si + TL_FL], TLF_TIME
    jnz .tm
    mov ah, TL_NEAR             ; the weight's: is the ball near it?
    call tl_box
    jnc .t
    mov word [bz_fwkk], 0
    jmp short .t
.tm:
    call tl_tnext               ; (its next change: the wake's)
    mov al, [bz_nstep]          ; AL = its pose on n + 1
    inc ax
    call tl_tpose
    push bx
    call tl_sbyte
    cmp [bx], al
    mov [bx], al
    pop bx
    je .t
    push ax                     ; its window refilled - when a cell of it
    push bx                     ; is in the window (SPEC.md 137.42.17: the
    push dx                     ; owner's, 2026-11-29; a change off it asks
    mov dx, [bz_nwin]           ; nothing)
    mov ah, 1
    call tl_box
    pop dx
    pop bx
    jnc .nf
    mov byte [bz_fref], 1
.nf:
    mov al, bl
    call tl_mark                ; ...its lanes drawn
    pop ax
    cmp byte [bz_air], 0        ; ...and a grounded ball on it CARRIED
    jne .t
    push cx
    push dx
    call tl_on
    jae .tc
    call tl_carry
.tc:
    pop dx
    pop cx
    jmp short .t
.s:
    mov ax, [bz_fwkk]           ; AX = the wake:
    or ax, ax
    jz .nr
    mov byte [di], 0            ; near no weight plate: the weight on none,
    cmp byte [bz_tube], 0       ; and the step of the next timed change ...
    jne .z
    add ax, [bz_nstep]
    jmp short .w
.nr:
    call tl_weigh               ; near one: its weight ...
.z:
    xor ax, ax                  ; ... and 0, every step
.w:
    call tl_setwk
    retf

; the WEIGHT (a near proc of STEP's, DI the slot): the ball grounded and whole
; on a plate's cell - not a timed one's - for BZ_TL_DW<ball> steps tips it.
; Preserves DI.
tl_weigh:
    cmp byte [bz_air], 0        ; airborne or shattering: no weight
    jne .off
    cmp byte [bz_mst], BZ_ST_SHAT
    je .off
    call tl_bcell               ; DL, DH = the ball's cell
    call tl_pwalk
.f:
    call tl_pnext               ; ES:SI = a plate, BX its element
    jc .off
    call tl_on
    jae .f
    test byte [es:si + TL_FL], TLF_TIME
    jz .on                      ; (on a TIMED plate: no weight)
.off:
    mov byte [di], 0
    ret
.on:                            ; ES:SI the plate, BX its element
    inc bx
    cmp [di], bl
    je .same
    mov [di], bl                ; a new plate: its count from 0
    mov byte [di + 1], 0
.same:
    dec bx
    push bx
    mov ax, [bz_gx + 1]         ; AX = the ball's place along the axis, gu;
    mov bl, [es:si + 2]         ; BL its anchor, CL its length
    mov cl, [es:si + TL_NX]
    test byte [es:si + TL_FL], TLF_AXY
    jz .a
    mov ax, [bz_gy + 1]
    mov bl, [es:si + 3]
    mov cl, [es:si + TL_NY]
.a:
    xor bh, bh                  ; BX = the pivot, 8 (2 anchor + L)
    xor ch, ch
    shl bx, 1
    add bx, cx
    mov cl, 3
    shl bx, cl
    cmp ax, bx
    pop bx
    je .x                       ; on the pivot: no way down
    mov ah, 0                   ; AH = the TARGET: the pose with the ball's
    jb .t                       ; half down (0 below the pivot at a minus
    mov ah, 2                   ; rest, 2 above it; the other way round at
.t:                             ; a plus rest)
    test byte [es:si + TL_FL], TLF_PLUS
    jz .t2
    xor ah, 2
.t2:
    push bx
    call tl_sbyte               ; BX = the pose's byte
    mov al, [bx]
    cmp al, ah
    jne .go
    mov byte [di + 1], 0        ; at the target: the count 0
    pop bx
.x:
    ret
.go:
    inc byte [di + 1]
    mov cl, BZ_TL_TS            ; CL = the steps it takes: from FLAT any ball's,
    cmp al, 1                   ; from an end the ball's weight
    je .thr
    mov cl, BZ_TL_DWR
    cmp byte [bz_mat], BZ_MAT_STEEL
    jne .g
    mov cl, BZ_TL_DWS
.g:
    cmp byte [bz_mat], BZ_MAT_GLASS
    jne .thr
    mov cl, BZ_TL_DWG
.thr:
    cmp [di + 1], cl
    jb .wait
    mov byte [di + 1], 0        ; TIPPED: the pose one toward the target
    inc ax
    cmp ah, al
    jae .w
    dec ax
    dec ax
.w:
    mov [bx], al
    pop bx
    mov byte [bz_fref], 1       ; the window refilled
    push ax
    mov al, bl
    call tl_mark                ; ...its lanes drawn
    pop ax
    call tl_carry               ; ...and the ball CARRIED
    ret
.wait:
    pop bx
    ret

; ES:SI = a plate, AL = its new pose, DL, DH = the ball's cell (one of the
; plate's) -> the ball CARRIED.  Preserves SI, DI, BP.
tl_carry:
    call tl_cellz               ; the ball CARRIED: z = the new floor
    mov bl, [bz_gx + 1]         ; at its point, 8 z0 + s w (w its gu in the
    test byte [es:si + TL_FL], TLF_AXY   ; cell along the axis), h4 in
    jz .w2                      ; quarter px
    mov bl, [bz_gy + 1]
.w2:
    and bx, 15
    cbw
    mov dl, cl                  ; (DL = s)
    mov cl, 3                   ; (8 z0: z0 quarter units, SPEC.md 137.48.4)
    shl ax, cl
    or dl, dl
    jz .h
    jns .hp
    sub ax, bx
    jmp short .h
.hp:
    add ax, bx
.h:
    mov bl, al                  ; z: the fraction (h4 AND 3) << 6, the whole
    and bl, 3                   ; px h4 >> 2, signed
    mov cl, 6
    shl bl, cl
    mov [bz_gz], bl
    sar ax, 1
    sar ax, 1
    mov [bz_gz + 1], ax
    cwd
    mov [bz_gz + 3], dl
    ret

; POSE: BX = a lane -> AL its plate's pose (the lane's record, its plate's,
; the plate's byte, in line)
tl_pose:
    mov es, [bz_cseg]
    mov cl, 5
    shl bx, cl
    add bx, [bz_poff]
    mov bl, [es:bx + TL_PLATE]
    xor bh, bh
    shl bx, cl
    add bx, [bz_poff]
    mov bl, [es:bx + BZP_FSB]
    xor bh, bh
    mov cl, 3
    shr bx, cl
    mov al, [bz_fst + bx]
    retf

; ES:SI = a plate, AL = a pose, DL, DH = one of its cells -> AL its z0, AH its
; slopes byte, CL its slope s (-1, 0, 1).  Preserves all else.
tl_cellz:
    push bx
    mov ah, 1                   ; AH = s = 1 - the pose, negated at a plus
    sub ah, al                  ; rest
    test byte [es:si + TL_FL], TLF_PLUS
    jz .s
    neg ah
.s:
    mov bl, dl                  ; BL = k, BH = L, along the axis
    sub bl, [es:si + 2]
    mov bh, [es:si + TL_NX]
    test byte [es:si + TL_FL], TLF_AXY
    jz .k
    mov bl, dh
    sub bl, [es:si + 3]
    mov bh, [es:si + TL_NY]
.k:
    shr bh, 1
    sub bl, bh                  ; BL = k - L / 2
    shl bl, 1                   ; ...in quarter units (SPEC.md 137.48.4)
    mov al, [es:si + TL_PZ]     ; AL = PZ + 2 s (k - L / 2)
    or ah, ah
    jz .z
    jns .p
    sub al, bl
    jmp short .z
.p:
    add al, bl
.z:
    mov cl, ah                  ; CL = s; AH = its nibble, the high one for y
    and ah, 15
    test byte [es:si + TL_FL], TLF_AXY
    jz .y
    shl ah, 1
    shl ah, 1
    shl ah, 1
    shl ah, 1
.y:
    pop bx
    ret

; AL = a plate's element (0FFh: every plate) -> each of its lanes MARKED
; (bz_fmark, which marks nothing outside the walk's slice [bz_lr0, bz_lr1):
; SPEC.md 137.19.10 item 11).  A lane record that is a GROUP MEMBER (SPEC.md
; 137.32.12: no lane of its own, its group lanes at +8) is past every lane in
; record order, so the walk does not stop at bz_lr1; the tool puts every such
; record before every plate, so the list is lanes, members, then plates, and
; the first plate ends the walk.  DI = the slot.  Preserves all but ES.
tl_mark:
    push ax
    push bx
    push cx
    push si
    push bp
    mov ah, al
    call tl_walk
.l:
    jcxz .x
    mov bl, [ds:bp]
    xor bh, bh                  ; BX = the lane, SI its record (32 a record)
    mov si, bx
    shl si, 1
    shl si, 1
    shl si, 1
    shl si, 1
    shl si, 1
    add si, [bz_poff]
    cmp byte [es:si], BZ_FK_SEESAWLANE
    jne .x
    cmp ah, 0ffh
    je .m
    cmp [es:si + TL_PLATE], ah
    jne .n
.m:
    call far [bz_fmkp]
.n:
    inc bp
    dec cx
    jmp short .l
.x:
    pop bp
    pop si
    pop cx
    pop bx
    pop ax
    ret

; -> DL, DH = the ball's cell.  Preserves all else.
tl_bcell:
    push ax
    push cx
    mov cl, 4
    mov ax, [bz_gx + 1]
    shr ax, cl
    mov dl, al
    mov ax, [bz_gy + 1]
    shr ax, cl
    mov dh, al
    pop cx
    pop ax
    ret

; ES:SI = a plate, DL, DH = a cell -> CF set when it is one of the plate's.
; Preserves all but the flags.
tl_on:
    push ax
    mov al, dl
    sub al, [es:si + 2]
    cmp al, [es:si + TL_NX]
    jae .x
    mov al, dh
    sub al, [es:si + 3]
    cmp al, [es:si + TL_NY]
.x:
    pop ax
    ret

; ES:SI = a plate, DL, DH = a cell, AH = a margin in cells -> CF set when the
; cell is within the margin of the plate's box: cell + margin - its anchor
; under N + 2 margins, each way (a far cell wraps to a byte past it).  CELL
; asks it of the window's centre with 1 (the 3 x 3 window holds one of its
; cells), STEP's wake of the ball's cell with TL_NEAR.  Clobbers AL, BL.
TL_NEAR     equ 2
tl_box:
    mov al, dl
    add al, ah
    sub al, [es:si + 2]
    mov bl, [es:si + TL_NX]
    add bl, ah
    add bl, ah
    cmp al, bl
    jae .x
    mov al, dh
    add al, ah
    sub al, [es:si + 3]
    mov bl, [es:si + TL_NY]
    add bl, ah
    add bl, ah
    cmp al, bl
.x:
    ret

; ES:SI = a TIMED plate -> bz_fwkk lowered to the steps from n to the STEP that
; next sees its pose change (SPEC.md 137.42.16): the pose changes into phase 0
; and into phase h + 1 - FLAT of each half period (h + 1 steps, h = MASK / 2;
; FLAT is 1 - h, the tool's), so with v = (n + 1 + SEED) AND h it is 1 + the
; lesser of h - v and (h - v - FLAT) AND h.  Preserves all.
tl_tnext:
    push ax
    push cx
    mov ch, [es:si + TL_MASK]
    shr ch, 1                   ; CH = h
    mov al, [bz_nstep]
    inc ax
    add al, [es:si + TL_SEED]
    and al, ch                  ; AL = v
    mov cl, ch
    sub cl, al                  ; CL = h - v
    mov al, cl
    sub al, [es:si + TL_FLAT]
    and al, ch
    cmp al, cl
    jb .m
    mov al, cl
.m:
    xor ah, ah
    inc ax
    cmp ax, [bz_fwkk]
    jae .x
    mov [bz_fwkk], ax
.x:
    pop cx
    pop ax
    ret

; ES:SI = a TIMED plate, AL = a step's low byte n -> AL its pose: t = (n +
; SEED) AND MASK, 1 when (t AND MASK / 2) + FLAT > MASK / 2 (the last FLAT
; steps of each half), else 0 in the first half, 2 in the second.  Preserves
; all else.
tl_tpose:
    push cx
    add al, [es:si + TL_SEED]
    and al, [es:si + TL_MASK]
    mov ch, [es:si + TL_MASK]
    shr ch, 1                   ; CH = the half period less 1
    mov cl, al
    and cl, ch
    add cl, [es:si + TL_FLAT]
    cmp cl, ch
    mov cl, 1
    ja .r
    dec cx
    cmp al, ch
    jbe .r
    mov cl, 2
.r:
    mov al, cl
    pop cx
    ret

; ES:SI = a plate -> BX its byte of bz_fst (FSB / 8).  Preserves all else.
tl_sbyte:
    mov bl, [es:si + BZP_FSB]
    xor bh, bh
    push cx
    mov cl, 3
    shr bx, cl
    pop cx
    add bx, bz_fst
    ret

; THE PLATES' WALK (SPEC.md 137.42.16).  A course's lane records are its first
; (137.12.3.1), so in the slot's list (record order, 137.25.6.10) every lane
; comes before every plate - and the tool puts a lane that is a group MEMBER
; (137.32.12: a non-lane record) before every plate too: the plates are read
; from the list's END and the first lane met ends the walk - a hook that wants
; plates passes no lane.
; tl_pwalk: DI = the slot -> ES = the course, BP = past the list's last index,
; CX the count.  tl_pnext: -> CF = 0, ES:SI = the next plate (toward the
; list's start), BX its element; CF = 1 none left.  They preserve AX, DX, DI.
tl_pwalk:
    call tl_walk
    add bp, cx
    ret
tl_pnext:
    jcxz .none
    dec cx
    dec bp
    mov bl, [ds:bp]
    xor bh, bh
    mov si, bx                  ; (32 a record)
    shl si, 1
    shl si, 1
    shl si, 1
    shl si, 1
    shl si, 1
    add si, [bz_poff]
    cmp byte [es:si], BZ_FK_SEESAW
    je .x                       ; (CF = 0)
    xor cx, cx
.none:
    stc
.x:
    ret

; DI = the slot -> ES = the course, BP = the slot's list of its records
; (DS, bz_flist's: 137.25.6.10), CX their count.  Preserves all else.
tl_walk:
    mov es, [bz_cseg]
    mov bp, di
    sub bp, bz_fsl
    shr bp, 1
    shr bp, 1
    mov cx, [ds:bp + bz_fls]    ; CL = the list's start, CH its count
    mov bp, cx
    and bp, 0ffh
    add bp, bz_flst
    mov cl, ch
    xor ch, ch
    ret
    BZ_FSETWK tl_setwk

; AL = the slot -> DI = its bytes, bz_fsl + BZF_SLOT AL.  Preserves all else.
%if BZF_SLOT != 8
 %error "tl_slot's three shifts are BZF_SLOT = 8 (bbcourse.FSLOT)"
%endif
tl_slot:
    push ax
    xor ah, ah
    mov di, ax
    shl di, 1
    shl di, 1
    shl di, 1
    add di, bz_fsl
    pop ax
    ret

%if $ - $$ > BZ_FAMP_SEESAW * 16
 %error "the see-saw part passes its FAMILIES paras ceiling: raise it there"
%endif
