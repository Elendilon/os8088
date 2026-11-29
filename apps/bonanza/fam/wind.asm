; =============================================================================
; apps/bonanza/fam/wind.asm - BONANZA's WIND FAMILY (SPEC.md 137.34): the
; BLOWER, a fan grate on a flat floor that PUSHES the ball while the ball's
; cell is in the element's REGION, along its FACE, by its STRENGTH weighted by
; the ball - glass S << BZ_WD_GSH, rubber S, steel S >> BZ_WD_SSH.  Facing UP
; (an UPDRAFT) it pushes an AIRBORNE ball below its TOP while gvz <
; BZ_WD_LIFT, and with `lift` LAUNCHES a grounded one the push out-lifts
; gravity on.  Steady, or in GUSTS off the step counter: blowing on step n
; while ((n + seed) AND mask) < ON.  Its state is a BYTE, the fan's SPIN
; counter: WD_SPIN while it blows with the ball in its region, one less a step
; after, the fan's lane turning (a frame every 4 steps) while it is not 0.  A
; blower with `flag` has its pennant as the lane instead, and its fan does not
; spin.  A gusting blower without a flag has a WISP, a second element the tool
; makes: its lane is the region's squiggles, there while the gust blows.
; bbcourse.WindFamily is the model, step for step.
;
; A blower's record (137.34.3): +16 its byte's FSB, +18 the face (0 +x, 1 -x,
; 2 +y, 3 -y, 4 up) OR the flags WD_FLIFT (8), WD_FFLAG (16), +19 S, +20 - +23 the
; region X0 Y0 X1 Y1 (inclusive), +24 ON (0 steady), +26 the period's MASK,
; +28 the SEED, +30 an updraft's TOP (whole px).  A wisp's: +18 its blower.
; The SLOT (+0 the count, +1 on the elements, record order) is RESET's.
;
; THE FORCE-FIELD CORE is wd_field: one element's push given its record, for
; a cell STEP found in its region.  A family that PULLS (magnets) is the same
; routine with the push's sign and weighting from its own record (SPEC.md
; 137.34.9).
;
; THE WAKE (SPEC.md 137.34.16, 137.25.6.11): STEP visits only what a step can
; change.  An element is BUSY while the window's centre is in its region or
; its fan spins; a gust's turn (a wisp's or a flag's mark) is due only on a
; TURN step, the nearest of every gust's.  With nothing busy STEP sleeps to
; the next turn step (bz_fwk = that step); with something busy it is called
; every step and keeps, in the same word, a CODE the next step reads back as
; n - bz_fwk: bits 0 - 6 the steps to the next turn step, bits 7 - 13 the
; busy elements (the slot's list's places), bit 14 the window moved since
; (CELL sets it: every blower's region is tested again).  0 is "not known":
; every element, the turn tests, the turn step found again.
;
; A FAMILY PART (SPEC.md 137.25.6.2), linked against the package's bss
; (bzlink.inc: no code label).  Entered by `call far` with DS = ES = the
; package, AL = the slot, AH = the argument, BX = the element; `retf`.
; =============================================================================
cpu 8086
org 0
%include "os88api.inc"
%include "bzcourse.inc"
%include "bzlink.inc"

WD_FSB      equ 16              ; the record's fields (SPEC.md 137.34.3)
WD_DIR      equ 18
WD_STR      equ 19
WD_X0       equ 20
WD_Y0       equ 21
WD_X1       equ 22
WD_Y1       equ 23
WD_ON       equ 24
WD_MASK     equ 26
WD_SEED     equ 28
WD_TOP      equ 30
WD_FLIFT    equ 8               ; +18's flags over the face (bzcourse.inc's BZ_WD_FLIFT, BZ_WD_FFLAG)
WD_FFLAG    equ 16
WD_NMAX     equ 7               ; the slot's list: its count, then this many elements (bbcourse.WD_NMAX)
WD_KMAX     equ 127             ; the code's steps to a turn step: 7 bits

    db 'BF'
    db BZ_FID_WIND              ; (bzcourse.inc's: the ID is FAMILIES' alone)
    db BZ_FAMV_WIND
    dw BZL_IMAGE, BZL_BSS
    db BZ_FH_RESET | BZ_FH_STEP | BZ_FH_POSE | BZ_FH_CELL
    db 2, BZ_FK_BLOWER          ; two kinds, the blower and its wisp
    db 0
    dw wd_reset, 0, 0, wd_step, wd_pose, wd_cell
%if $ - $$ != BZF_HDR
 %error "the family part's header is BZF_HDR bytes (SPEC.md 137.25.6.2)"
%endif
%if BZ_WD_GSH != 1 || BZ_WD_SSH != 2
 %error "wd_field's weighting is one shift left for glass and two right for steel"
%endif
%if BZF_SLOT != 8 || WD_NMAX != BZF_SLOT - 1
 %error "the slot's three shifts are BZF_SLOT = 8 (bbcourse.FSLOT); wd_step's code keeps the busy elements in 7 bits"
%endif
%if BZ_FK_WISP != BZ_FK_BLOWER + 1 || BZ_WD_FANP != 4 || WD_FLIFT != BZ_WD_FLIFT || WD_FFLAG != BZ_WD_FFLAG
 %error "the kinds are blower, wisp; a fan's frame is (n >> 2) AND 3; the flags bzcourse.inc's"
%endif

; RESET (either class): the slot's list of the course's wind elements, record
; order.  Over bz_nprop, not bz_nlane: a play's RESET (bz_pinit) runs before
; bz_pread counts the lanes.  No lane is marked: a respawn leaves the step
; counter and the spin bytes (ATTEMPT) as they were, and a play's start draws
; every lane at its true pose (bz_lfull)
wd_reset:
    xor ah, ah
    mov di, ax
    shl di, 1
    shl di, 1
    shl di, 1
    add di, bz_fsl              ; DI = its slot
    mov byte [di], 0
    mov cl, [bz_nprop]
    xor ch, ch
    jcxz .out
    mov es, [bz_cseg]
    mov si, [bz_poff]
    xor bx, bx
.l:
    mov al, [es:si]
    sub al, BZ_FK_BLOWER
    cmp al, 2
    jae .n
    inc byte [di]
    mov al, [di]
    cbw                         ; (the count: at most 7)
    xchg ax, bp
    mov [ds:di + bp], bl
.n:
    add si, 32
    inc bx
    loop .l
.out:
    retf

; STEP at its wake (the head's THE WAKE): the elements this step can change,
; each in turn.  On a TURN step every element is visited: a WISP's blower's
; gust and a flagged blower's own (wd_gust: its lane MARKED when the gust
; turns on this step, and the next turn step found), and a blower's BODY
; when it was busy or the window moved.  Off one, the busy elements alone
; (every element when the window moved), each its body.  A blower's body:
; with the window's centre (bz_nwin) in its region it is busy, and while it
; blows this step - never on a ball in a tube, holed out or shattering - its
; push (wd_field); and without a flag its SPIN byte - WD_SPIN while it blows
; with the cell in its region, else one less (not under 0), busy while not 0 -
; its fan's lane marked where the frame it shows moves.
; In the loop: CL the elements still to visit (bit 0 the next), BP that
; element's bit, DL bit 7 a turn step and bits 0 - 6 the elements busy after
; this step, DH the steps to the next turn step less 1 (on a turn step: the
; elements whose body runs), DI its place in the slot's list, ES:SI its
; record, BX its number (BH 0).
wd_step:
    xor ah, ah
    mov bx, ax
    shl bx, 1                   ; BX = 2 slot: its wake
    mov di, bx
    shl di, 1
    shl di, 1
    add di, bz_fsl              ; DI = its slot
    mov es, [bz_cseg]
    mov dx, [bz_nstep]
    mov ax, [bz_fwk + bx]
    push bx
    or ax, ax
    jz .full                    ; not known: everything
    sub dx, ax                  ; DX = n - the wake: the code; under 0 a
    js .asleep                  ; call before its turn step - nothing is due
    mov al, dl
    shl dx, 1                   ; DH = the busy elements, bit 7 the window moved
    and al, WD_KMAX
    jz .turn                    ; a turn step
    dec al
    mov cl, dh
    mov dh, al                  ; DH = the steps to the next turn step, less 1
    mov dl, 0
    or cl, cl
    jns .go                     ; the busy ones alone
    jmp short .all
.turn:
    mov dl, 80h                 ; (DH: the bodies are the busy elements', or
    or dh, dh                   ; with the window moved every one's)
    jns .tk
.full:
    mov dx, 7f80h
.tk:
    mov word [bz_fwkk], WD_KMAX ; the nearest turn step so far (wd_gust)
.all:
    mov cl, [di]                ; every element: (1 << the count) - 1
    mov ch, 1
    shl ch, cl
    dec ch
    mov cl, ch
.go:
    mov bp, 1
    xor bx, bx
    jmp short .l
.asleep:
    pop bx
    retf
.nx:
    shl bp, 1
.l:
    inc di
    shr cl, 1
    jc .el
    jnz .nx
    pop bx                      ; THE WAKE: on a turn step the next one found
    mov al, dl
    and al, 7fh                 ; AL = the busy elements
    or dl, dl
    jns .nk
    mov dh, [bz_fwkk]           ; (1 - WD_KMAX on, less 1)
    dec dh
.nk:
    mov cx, [bz_nstep]
    inc cx
    mov dl, dh
    xor dh, dh
    or al, al
    jz .slp
    mov ah, al                  ; busy: every step, a code step n + 1 reads back
    xor al, al
    shr ax, 1
    or ax, dx
    sub cx, ax
    jmp short .w
.slp:
    add cx, dx                  ; nothing busy: asleep to the turn step
.w:
    mov [bz_fwk + bx], cx
    retf
.el:
    mov ah, [di]                ; SI = its record (wd_recs, in line)
    xor al, al
    shr ax, 1
    shr ax, 1
    shr ax, 1
    add ax, [bz_poff]
    xchg ax, si
    mov ch, [es:si + WD_DIR]    ; CH = its face and flags (a wisp: its blower)
    cmp byte [es:si], BZ_FK_WISP
    je .wisp
    or dl, dl
    js .tb                      ; (a turn step: out of the line)
.reg:
    mov ax, [bz_nwin]           ; AL wx, AH wy: the window's centre
    cmp al, [es:si + WD_X0]
    jb .out
    cmp al, [es:si + WD_X1]
    ja .out
    cmp ah, [es:si + WD_Y0]
    jb .out
    cmp ah, [es:si + WD_Y1]
    ja .out
    mov ax, bp                  ; in its region: busy
    or dl, al
    mov al, [bz_tube]           ; (a ball in a tube, holed out or shattering
    or al, [bz_hid]             ; is in no wind)
    jnz .out
    cmp byte [bz_mst], BZ_ST_SHAT
    je .out
    cmp word [es:si + WD_ON], 0 ; (wd_on, in line: steady, or its gust on)
    je .blow
    mov ax, [bz_nstep]
    add ax, [es:si + WD_SEED]
    and ax, [es:si + WD_MASK]
    cmp ax, [es:si + WD_ON]
    jae .out
.blow:
    call wd_field               ; its push
    test ch, WD_FFLAG
    jnz .nx
    call wd_fsb                 ; THE FAN: its byte, old in AH -> new in CH
    mov ch, BZ_WD_SPIN
    jmp short .spw
.out:
    test ch, WD_FFLAG
    jnz .nx
    mov bl, [es:si + WD_FSB]    ; (wd_fsb, in line)
    shr bl, 1
    shr bl, 1
    shr bl, 1
    mov ah, [bz_fst + bx]
    or ah, ah
    jz .nx                      ; at rest and not blown: nothing
    mov ch, ah
    dec ch
.spw:
    mov [bz_fst + bx], ch
    mov bl, [di]
    or ch, ch
    jz .fr
    xchg ax, bp                 ; still spinning: busy
    or dl, al
    xchg ax, bp
    or ah, ah
    jz .fr
    mov al, [bz_nstep]          ; spinning before and after: its frame, (n >> 2)
    inc al                      ; AND 3, moves when n + 1 is a multiple of 4 -
    test al, 3                  ; three steps of four, no more to do
    jnz .nx
    call wd_vis
    jc .mk
    jmp .nx
.fr:
    call wd_vis                 ; (the frames compared only for a lane that
    jnc .nx                     ; can be marked)
    mov al, [bz_nstep]
    call wd_fp                  ; the frame it showed (AH the old byte, n)
    mov ah, ch
    mov ch, al
    mov al, [bz_nstep]
    inc al
    call wd_fp                  ; ...and the one it shows (the new, n + 1)
    cmp al, ch
    je .nx
.mk:
    call far [bz_fmkp]          ; its lane MARKED, the next walk made (bz_fmark)
    jmp .nx
.wisp:
    or dl, dl
    jns .nx
    mov bl, [di]
    mov ah, ch                  ; (a wisp: its blower's gust)
    call wd_vis                 ; CH: can its lane be marked (off the slice a
    sbb ch, ch                  ; mark is dropped, 137.34.14)
    call wd_recs
    call wd_gust
    jmp .nx
.tb:                            ; A BLOWER ON A TURN STEP: a flag's gust, then
    test ch, WD_FFLAG           ; its body if it was busy
    jz .tq
    mov bl, [di]
    call wd_vis
    sbb ch, ch
    call wd_gust
    mov ch, WD_FFLAG
.tq:
    mov ax, bp
    test dh, al
    jnz .reg
    jmp .nx

; CELL: the window moved, so every blower's region is tested again by this
; step's STEP, which runs: a wake that was a turn step ahead made a code (its
; distance the code's steps), and the code's bit 14 set.  A wake of 0 stays:
; that STEP tests everything.
wd_cell:
    mov bl, al
    xor bh, bh
    shl bx, 1
    mov cx, [bz_fwk + bx]
    jcxz .x
    mov ax, [bz_nstep]
    mov dx, ax
    sub ax, cx                  ; AX = the code, or under 0 asleep: the steps
    jns .c                      ; to its turn step
    neg ax
.c:
    or ah, 40h
    sub dx, ax
    mov [bz_fwk + bx], dx
    mov byte [bz_fwd], 1        ; (a wake written outside bz_fstp's walk:
.x:                             ; 137.25.6.11.1)
    retf

; A GUST on a turn step: ES:SI the record whose gust it is (ON, MASK, SEED; q
; its phase on n), BX the element whose lane it decides, CH not 0 when that
; lane can be marked.  The gust turns OFF at the step ((ON - q - 2) AND MASK)
; + 1 on, and ON at ((MASK - q - 1) AND MASK) + 1: the nearer lowers
; bz_fwkk, and a whole period (MASK + 1) says that turn is this step's (its
; state on n is not its state on n + 1) - the lane MARKED.  Steady: nothing.
; Clobbers AX.
wd_gust:
    mov ax, [es:si + WD_ON]
    or ax, ax
    jz .r
    push dx
    mov dx, [bz_nstep]
    add dx, [es:si + WD_SEED]
    and dx, [es:si + WD_MASK]   ; DX = q
    sub ax, dx
    dec ax
    dec ax
    and ax, [es:si + WD_MASK]   ; AX = the steps to its turn off, less 1
    not dx
    dec dx
    and dx, [es:si + WD_MASK]   ; DX = to its turn on, less 1
    cmp ax, dx
    jbe .a
    xchg ax, dx                 ; AX the nearer, DX the other
.a:
    inc ax
    cmp ax, [bz_fwkk]
    jae .b
    mov [bz_fwkk], ax
.b:
    cmp dx, [es:si + WD_MASK]   ; (the other a whole period on: it turns now)
    pop dx
    jne .r
    or ch, ch
    jz .r
    call far [bz_fmkp]          ; its lane MARKED, the next walk made (bz_fmark)
.r:
    ret

; POSE: a wisp 1 while its blower blows on step bz_nstep (the next step's); a
; flagged blower the same of its own; a fan its frame
wd_pose:
    mov es, [bz_cseg]
    mov ah, bl
    call wd_recs
    cmp byte [es:si], BZ_FK_WISP
    jne .b
    mov ah, [es:si + WD_DIR]
    call wd_recs
    jmp short .on
.b:
    test byte [es:si + WD_DIR], WD_FFLAG
    jz .fan
.on:
    mov ax, [bz_nstep]
    call wd_on
    mov al, 0
    adc al, al
    retf
.fan:
    call wd_fsb                 ; (BH 0: an element's number)
    mov al, [bz_nstep]
    call wd_fp
    retf

; AH = a fan's spin byte, AL = n's low byte -> AL its frame: (n >> 2) AND 3,
; 0 at rest
wd_fp:
    or ah, ah
    jz .z
    shr al, 1
    shr al, 1
    and al, 3
    ret
.z:
    mov al, 0
    ret

; wd_field - THE FORCE-FIELD CORE: element ES:SI, blowing, the ball's cell in
; its region (STEP's test) -> its push added to the ball's velocity along its
; face; an updraft's below its TOP to an airborne ball while gvz <
; BZ_WD_LIFT, or with `lift` a grounded ball LAUNCHED when the push beats
; BZ_G: airborne, gvz the push, its take-off z its own.  Clobbers AX.
wd_field:
    push bx
    mov al, [es:si + WD_STR]    ; AX = the push: glass S x 2, rubber S, steel S / 4
    xor ah, ah
    mov bl, [bz_mat]
    cmp bl, BZ_MAT_GLASS
    jne .ng
    shl ax, 1
.ng:
    cmp bl, BZ_MAT_STEEL
    jne .w
    shr ax, 1
    shr ax, 1
.w:
    mov bl, [es:si + WD_DIR]
    and bl, 7
    cmp bl, BZ_WD_UP
    je .up
    shr bl, 1                   ; BL 0 x, 1 y; CF the minus sign
    jnc .pos
    neg ax
.pos:
    xor bh, bh
    shl bx, 1
    add [bz_gvx + bx], ax       ; (bz_gvy follows bz_gvx)
.in:
    pop bx
    ret
.up:
    mov bx, [bz_gz + 1]         ; whole px
    cmp bx, [es:si + WD_TOP]
    jge .in
    cmp byte [bz_air], 0
    je .gnd
    cmp word [bz_gvz], BZ_WD_LIFT
    jge .in
    add [bz_gvz], ax
    jmp short .in
.gnd:
    test byte [es:si + WD_DIR], WD_FLIFT
    jz .in
    cmp ax, BZ_G
    jbe .in
    mov byte [bz_air], 1        ; LAUNCHED (the take-off's own z: bz_toff's)
    mov [bz_gvz], ax
    mov [bz_ztop], bx
    mov [bz_zoff], bx
    jmp short .in
%if bz_gvy != bz_gvx + 2
 %error "wd_field indexes bz_gvx by the axis: bz_gvy must follow it"
%endif

; CF = 1 while element ES:SI blows on step AX: steady (ON 0), or ((AX + seed)
; AND mask) < ON.  Preserves every register.
wd_on:
    cmp word [es:si + WD_ON], 0
    je .yes
    push ax
    add ax, [es:si + WD_SEED]
    and ax, [es:si + WD_MASK]
    cmp ax, [es:si + WD_ON]     ; (CF: under ON)
    pop ax
    ret
.yes:
    stc
    ret

; ES:SI element BX's record (BH 0) -> CF set when its lane can be MARKED: in
; the walk's slice [bz_lr0, bz_lr1) (a lone element's lane is its index) and
; not held OUT of the column band (bz_lout), or a
; GROUP MEMBER (bz_fmark tests its lanes).  Off it, bz_fmark drops the mark,
; so a test that decides only a mark is skipped (SPEC.md 137.34.14).
; Preserves all but the flags.
wd_vis:
    test byte [es:si + BZP_FLAGS], BZ_PF_GRP
    jnz .y
    cmp bl, [bz_lr0]
    jb .n
    cmp bl, [bz_lr1]
    jae .n
    cmp byte [bz_lout + bx], 0  ; (OUT of the column band: dropped too,
    jne .n                      ; 137.19.10 item 12)
.y:
    stc
    ret
.n:
    clc
    ret

; ES:SI a fan's record, BH 0 -> BX = its SPIN byte's place in bz_fst, AH the
; byte.  Preserves all else.
wd_fsb:
    mov bl, [es:si + WD_FSB]
    shr bl, 1
    shr bl, 1
    shr bl, 1
    mov ah, [bz_fst + bx]
    ret

; AH = an element -> SI = its record's offset in [bz_cseg].  Clobbers AX.
wd_recs:
    xor al, al
    shr ax, 1
    shr ax, 1
    shr ax, 1
    add ax, [bz_poff]
    xchg ax, si
    ret

%if $ - $$ > BZ_FAMP_WIND * 16
 %error "the wind part passes its FAMILIES paras ceiling: raise it there"
%endif
