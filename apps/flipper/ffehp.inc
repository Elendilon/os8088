; =============================================================================
; os8088 - apps/flipper/ffehp.inc - EVENT HORIZON'S model (FLIPPER-SPEC 84): Sim's held states,
; ball_step, step and reset. Moved out of ffphys.inc whole
; =============================================================================
FFX_CASES   equ 78h             ; bits of a region's class: which of the floor's
                                ; cases it is, 1 to 6 (ffx_setup, .floor)
; THE GATE, for a fast move (FP_MFAST): the columns its patch is on begin at
; [ffp_sg0], and with the gate open there is no patch and there are none
%macro FFX_GATE 1
    mov word [ffs_gate], %1
 %if %1
    mov word [ffp_sg0], 0FFFFh
 %else
    push word [ffo + FFO_GATE + FFH_CX0]
    pop word [ffp_sg0]
 %endif
%endmacro
; ffp_plplace - the ball put where a serve puts it: plunger.x, plunger.rest_y
; - 512 (a serve's place and a launch's). Clobbers AX, DX
ffp_plplace:
    mov ax, [ffo + FFO_PL_X]
    mov [ffs_x], ax
    mov ax, [ffo + FFO_PL_X + 2]
    mov [ffs_x + 2], ax
    mov ax, [ffo + FFO_PL_RESTY]
    mov dx, [ffo + FFO_PL_RESTY + 2]
    sub ax, 512
    sbb dx, 0
    mov [ffs_y], ax
    mov [ffs_y + 2], dx
    ret

; =============================================================================
; ffp_serve - Sim.serve()
; =============================================================================
ffp_serve:
    call ffp_plplace
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_vy], ax
    mov [ffs_fin], ax           ; (the Singularity's total has been read)
    FFX_GATE 1
    mov [ffs_charge], ax
    mov [ffs_bonus_hold], ax
    call ffp_place0
    FP_EMIT FFEV_SERVE
    ret
; ffp_place0 - a ball put somewhere (AX = 0): on the floor, in play, and nothing of
; where it was is remembered. Clobbers BL
ffp_place0:
    mov [ffs_level], ax
    mov word [ffs_state], FFST_PLAY
    mov [ffs_reg], ax
    mov word [ffp_rkey], 0FFFEh
    mov bl, [ffp_rcl]           ; (region 0's class)
    mov [ffp_rc], bl
    mov [ffs_fside], ax
    mov [ffs_fside + 2], ax
    mov [ffs_fside + 4], ax
    ret

; ffp_free - Sim.free_probe(): THE SINGULARITY's next probe is let go from where it
; is drawn, the right-hand one first. (And what the model's rules do of its event,
; in the same step: the hole's pay from the start again, the kickback, the tilt)
ffp_free:
    mov bx, 3
    sub bx, [ffs_fin]           ; BX = the probe's place, 2 to 0
    mov [ffs_locks], bx
    mov ax, 5120                ; 20 pixels apart...
    mul bx
    sub ax, 5120
    sbb dx, 0
    add ax, [ffo + FFO_HOLE_X]
    adc dx, [ffo + FFO_HOLE_X + 2]
    mov [ffs_x], ax
    mov [ffs_x + 2], dx
    mov ax, [ffo + FFO_HOLE_Y]  ; ...and 20 lines under the hole
    mov dx, [ffo + FFO_HOLE_Y + 2]
    add ax, 6144
    adc dx, 0
    mov [ffs_y], ax
    mov [ffs_y + 2], dx
    xor ax, ax
    cmp bx, 1
    jne .out
    sub ax, [ffq + FFQ_FREE_VX] ; (the middle one would fall between the flippers)
.out:
    mov [ffs_vx], ax
    mov ax, [ffq + FFQ_FREE_VY]
    mov [ffs_vy], ax
    mov ax, [ffq + FFQ_HOLE_COOL]
    mov [ffs_cool_hole], ax
    mov byte [ffp_busy], 1
    mov word [ffs_fin_v], 20000
    mov word [ffs_kickback], 1
    xor ax, ax
    mov [ffs_fin_v + 2], ax
    mov [ffs_tilted], ax
    mov [ffs_tilt_m], ax
    call ffp_place0
    FP_EMIT FFEV_EJECT
    mov al, [ffs_fin]
    FP_EMIT FFEV_FINALE, al
    ret

; ffp_fint - the Singularity: no ball for a beat, or while its total shows (the rules'
; drain comes here too). Clobbers AX
ffp_fint:
    mov ax, [ffq + FFQ_FIN_T]
    cmp word [ffs_fin], 4
    jne .t
    FP_EMIT FFEV_FINALE
    mov ax, [ffq + FFQ_FIN_TOT]
.t:
    mov [ffs_timer], ax
    ret

; =============================================================================
; ffp_held - Sim.held(): the ball is in the hole, a wormhole, or waiting
; =============================================================================
ffp_held:
    dec word [ffs_timer]
    cmp word [ffs_bonus_hold], 0
    jne .bh
    cmp word [ffs_fin], 4       ; (the Singularity's total, the same)
    jne .t
    cmp word [ffs_state], FFST_DRAINED
    jne .t
.bh:
    mov ax, [ffq + FFQ_BONUS_T]
    sub ax, [ffq + FFQ_BONUS_MIN]
    cmp [ffs_timer], ax
    jge .t
    mov al, [ffs_lastkeys]
    not al
    and al, [ffs_keys]
    test al, FFI_LEFT | FFI_RIGHT | FFI_PLUNGE
    jz .t
    mov word [ffs_timer], 0     ; a key cuts the end-of-ball count short
.t:
    cmp word [ffs_timer], 0
    jg .r
    mov ax, [ffs_state]
    cmp ax, FFST_HOLE
    jne .worm
    cmp word [ffs_fin], 0       ; THE SINGULARITY: a beat, or the total
    je .nofin
    mov word [ffs_state], FFST_DRAINED
    jmp ffp_fint
.nofin:
    cmp word [ffs_hole_serve], 0
    je .eject
    xor ax, ax
    mov [ffs_hole_serve], ax
    mov [ffs_tilted], ax        ; (the ball served after a lock is a new one: no
    mov [ffs_tilt_m], ax        ; tilt on it)
    jmp ffp_serve
.eject:
    inc word [ffs_ejects]
    mov ax, [ffq + FFQ_EJECT_VX]
    test byte [ffs_ejects], 1
    jnz .e1
    neg ax
.e1:
    mov [ffs_vx], ax
    mov ax, [ffq + FFQ_EJECT_VY]
    mov [ffs_vy], ax
    mov ax, [ffq + FFQ_HOLE_COOL]
    mov [ffs_cool_hole], ax
    mov byte [ffp_busy], 1
    mov word [ffs_state], FFST_PLAY
    FP_EMIT FFEV_EJECT
    ret
.worm:
    cmp ax, FFST_WORM
    jne .drained
    mov ax, [ffs_worm_to]
    mov bx, 12
    mul bx
    add ax, ffo + FFO_WORM
    mov bx, ax
    mov si, bx
    call ffp_at
    call ffp_take
    mov ax, [bx + 8]
    imul word [ffq + FFQ_WORM_V]
    call ffp_r14
    mov [ffs_vx], ax
    mov ax, [bx + 10]
    imul word [ffq + FFQ_WORM_V]
    call ffp_r14
    mov [ffs_vy], ax
    mov ax, [ffq + FFQ_WORM_COOL]
    mov [ffs_cool_worm], ax
    mov byte [ffp_busy], 1
    mov word [ffs_state], FFST_PLAY
    mov al, [ffs_worm_to]
    inc al
    FP_EMIT FFEV_EJECT, al
    ret
.drained:
    cmp ax, FFST_DRAINED
    jne .r
    mov ax, [ffs_fin]           ; 1 to 3: the next probe
    dec ax
    cmp ax, 3
    jae .srv
    jmp ffp_free
.srv:
    jmp ffp_serve
.r:
    ret

; -----------------------------------------------------------------------------
; what ffp_step's first lines seldom take, a short jump back from them
; -----------------------------------------------------------------------------
ffx_stepi:
.nplay:
    jmp ffx_step2.nplay
.count:
    jmp ffx_step2.count
.nudge:
    jmp ffx_step2.nudge
.dil:
    jmp ffx_step2.dil
.fslow:
    jmp ffp_ball_step.fslow

; =============================================================================
; ffp_step - Sim.step(keys): AL = the step's input byte (FFI_*)
;
; THE USUAL STEP IS ONE RUN OF LINES (FLIPPER-SPEC 118.4): from here through the
; ball's step to the rules' three tests and the return, with one call in it - the
; move - when no flipper moves, and every jump of it not taken but the move's. What
; a step seldom does is ffx_step2's, behind the ball's step, and what the ball's
; step seldom does is behind the return. ffp_ball_step is fallen into and leaves by
; .rules (FX_OUT): it is no proc any more
; =============================================================================
%if FFST_PLAY
 %error "ffp_step tests the state for 0"
%endif
%define FX_OUT jmp ffp_ball_step.rules
ffp_step:
..@ffp_t_step0:
    inc word [ffs_t]
    jnz .t
    inc word [ffs_t + 2]
.t:
    mov word [ffs_nev], 0
    mov [ffs_keys], al
    call ffp_flippers_move
..@ffp_t_fm1:
    mov dx, [ffs_state]
    or dx, dx                   ; in play, with NOTHING COUNTING ([ffp_busy], kept
    jnz ffx_stepi.nplay         ; at .st): the usual step
    cmp byte [ffp_busy], 0
    jne ffx_stepi.count
.play:
    test byte [ffs_keys], FFI_NL | FFI_NR | FFI_NU
    jnz ffx_stepi.nudge
.slow:
    cmp word [ffs_mode], 1      ; time dilation: in the slow zone the ball
    je ffx_stepi.dil            ; takes every other step
.go:
..@ffp_t_ball0:
; =============================================================================
; ffp_ball_step - Sim.ball_step(keys)
;
; [ffp_vdirty] IS 0 WHEN A STEP BEGINS: whoever raises it has .cl after it, which
; puts it down. [ffp_clean] is the move's, and every step has a move. So the usual
; step writes neither, and reads neither: FP_MFAST's free cell with no flipper's
; lines and no moon's is clean and not dirty, and goes from the bands to the
; regions' cell with it in AX
; =============================================================================
ffp_ball_step:
    ; --- 2. forces: ONE TEST of the class of the region the ball is in, [ffp_rc]
    ; (ffx_setup; on the ramp it is FFRC_UP): most of the table is none of the five
    ; this part of the step knows, and for those it is plain gravity, the drag and
    ; the limit - and one compare ([ffp_vlim]) says that a speed has none of
    ; either and moves whole: nearly every step. Else the long way (nothing is
    ; written yet)
    test byte [ffp_rc], FFRC_FORCE | FFRC_UP
    jnz ffx_stepi.fslow
    mov si, [ffs_vx]
    mov di, [ffs_vy]
    add di, [ffq + FFQ_G]
    FP_SIZE
    cmp ax, [ffp_vlim]
    ja .f0sj
    mov [ffs_vy], di
    mov [ffp_m], ax
.mvq:
    call ffp_mfastw             ; (AX = the regions' cell, BP = the ball's line)
    jc .mvhitj
.flf:
..@ffp_t_flip0f:
    cmp bp, strict word 0       ; THE FLIPPERS' LINES and the moon's, which
..@ffx_i_fa0 equ $ - 2          ; ffx_setup writes here ([ffp_fany], [ffp_mband]:
    jb .fnone                   ; a constant is 14 clocks under a word of memory)
    cmp bp, strict word 0
..@ffx_i_fa1 equ $ - 2
    jbe .fbandj
.fnone:
    cmp byte [ffp_fsz], 0       ; (the three sides are 0 already: the usual
    je .fzeroj                  ; step writes nothing)
.fdoneq:
..@ffp_t_flip1f:
    cmp bp, strict word 0
..@ffx_i_mb0 equ $ - 2
    jb .ckq1
    cmp bp, strict word 0
..@ffx_i_mb1 equ $ - 2
    jbe .moonj
.ckq1:                          ; AX = the regions' cell of a free place
..@ffp_t_clf:
    cmp ax, [ffp_rkey]          ; the cell it was in: no lookup at all, and
    jne .rnew                   ; nothing to enter
    test byte [ffp_rc], FFRC_FLOOR
    jnz .rsamej
.gateq:
    cmp word [ffs_gate], 0      ; (the plunger's gate, open: .gate)
    jne .gatej
    ; --- THE RULES (ffrules.inc), the usual step's three tests of them in line: no
    ; clock due, no event raised, no flipper key pressed, and the whole of
    ; ffp_rules would change nothing but its four clocks, which are owed
.rules:
..@ffp_t_ball1:
    dec word [ffp_tleft]
    jz .rfull
    mov ax, [ffs_nev]
    or ax, ax
    jnz .rev
.rusual:
    mov al, [ffs_keys]
    test al, FFI_LEFT | FFI_RIGHT
    jnz .rkeys
.last:
    mov [ffs_lastkeys], al
..@ffp_t_step1:
    ret
.f0sj:                          ; (what those lines seldom take, a short jump on)
    jmp .f0s
.mvhitj:
    jmp .mvhit
.fbandj:
    mov dx, bp
    jmp .fl1b
.fzeroj:
    jmp .fzero
.moonj:
    jmp .moon
.rsamej:
    jmp .rsame
.gatej:
    jmp .gate
.rkeys:                         ; (held is not pressed)
    mov ah, [ffs_lastkeys]
    not ah
    and ah, al
    test ah, FFI_LEFT | FFI_RIGHT
    jz .last
.rfull:
    call ffp_rules
.lastk:
    mov al, [ffs_keys]
    jmp short .last
.rev:                           ; A FLIPPER'S STRIKE ALONE is the usual step too: the
    cmp ax, 2                   ; rules have no line for it (.tab), and a ball
    jne .rfull                  ; cradled or struck raises one a step
    cmp byte [ffs_ev + 1], FFEV_FLIP
    je .rusual
    jmp short .rfull
.rnew:                          ; another cell of the regions' grid
    mov [ffp_rkey], ax
    cmp ah, 150
    jae .roff
    mov bl, ah                  ; (row >> 1) x 80 + (column >> 1)
    xor bh, bh
    shl bx, 1
    mov bx, [ffp_r160 + bx]
    shr bx, 1
    xor ah, ah
    add bx, ax
    mov es, [ffe_l + FFL_MAP1]
    mov al, [es:bx + FFT_MAPB]
.rq:
    cmp al, [ffs_reg]           ; another cell of the region it was in, on
    jne .over1j                 ; the floor (FFRC_UP: the class is not the
    test byte [ffp_rc], FFRC_UP | FFRC_FLOOR ; floor's): the same as the same cell
    jnz .rq1j
    cmp word [ffs_gate], 0
    jne .gatej2
    jmp .rules
.gatej2:
    jmp .gate
.roff:
    xor al, al
    jmp short .rq
.fzero:
    xor ax, ax
    mov [ffs_fside], ax
    mov [ffs_fside + 2], ax
    mov [ffs_fside + 4], ax
    mov byte [ffp_fsz], 1
    mov ax, [ffp_ckey]
    jmp .fdoneq
.over1j:
    jmp .over1
.rq1j:
    jmp .rq1
.fslow:
    cmp word [ffs_level], 0
    je .f0s
    mov ax, [ffq + FFQ_G_RAMP]
    add [ffs_vy], ax
    mov ax, [ffs_y]             ; y < the ramp's crossing: its own slope
    mov dx, [ffs_y + 2]
    sub ax, [ffo + FFO_RAMP_CROSSY]
    sbb dx, [ffo + FFO_RAMP_CROSSY + 2]
    jge .drag0
    mov ax, [ffq + FFQ_RAMP_AX]
    sub [ffs_vx], ax
.drag0:
    jmp .drag
.f0s:
    mov al, [ffs_reg]
    cmp al, [ffo + FFO_R_ORBIT_L]
    je .lane
    cmp al, [ffo + FFO_R_ORBIT_R]
    jne .open
.lane:
    mov ax, [ffq + FFQ_G]
    cmp word [ffs_vy], 0
    jge .l1
    mov ax, [ffq + FFQ_G_LANE]
.l1:
    add [ffs_vy], ax
    jmp .drag
.open:
    mov bx, [ffq + FFQ_G]
    add [ffs_vy], bx
    cmp al, [ffo + FFO_R_WELL]
    jne .drag
    cmp word [ffs_cool_hole], 0
    jne .drag
    mov ax, [ffo + FFO_HOLE_X]  ; the hole's pull
    sub ax, [ffs_x]
    mov [ffp_dx], ax
    mov dx, [ffo + FFO_HOLE_Y]
    sub dx, [ffs_y]
    mov [ffp_dy], dx
    call ffp_dir64
    call ffp_norm
    mov cx, [ffq + FFQ_WELL_G]
    mov ax, [ffp_dx]
    or ax, ax
    jns .w1
    neg ax
.w1:
    cmp ax, [ffq + FFQ_DISK_R]
    jge .w3
    mov ax, [ffp_dy]
    or ax, ax
    jns .w2
    neg ax
.w2:
    cmp ax, [ffq + FFQ_DISK_R]
    jge .w3
    mov cx, [ffq + FFQ_WELL_G_IN]
.w3:
    cmp word [ffs_mode], 2
    jne .w4
    mov ax, cx                  ; Gravity Shift: three times as hard
    shl cx, 1
    add cx, ax
.w4:
    mov ax, [ffp_nx]
    imul cx
    call ffp_r14
    add [ffs_vx], ax
    mov ax, [ffp_ny]
    imul cx
    call ffp_r14
    add [ffs_vy], ax
.drag:
    mov si, [ffs_vx]            ; (the usual speed, here too)
    mov di, [ffs_vy]
    FP_SIZE
    cmp ax, [ffp_vlim]
    jbe .held1
    mov cl, [ffq + FFQ_DRAG_SH]
    mov ax, [ffs_vx]
    FP_SHRZ
    sub [ffs_vx], ax
    mov ax, [ffs_vy]
    FP_SHRZ
    sub [ffs_vy], ax
    call ffp_clamp
.held1:
    mov [ffp_m], ax
    mov bl, [ffs_reg]           ; the scoop at an orbit's foot is sprung
    cmp bl, [ffo + FFO_R_FOOT_L]
    je .foot
    cmp bl, [ffo + FFO_R_FOOT_R]
    jne .mv
.foot:
    cmp word [ffs_vy], 0
    jle .mv
    cmp ax, [ffq + FFQ_FOOT_V]
    jle .mv
    cmp word [ffs_level], 0
    jne .mv
    mov cl, 2
    mov ax, [ffs_vx]
    FP_SHRZ
    sub [ffs_vx], ax
    mov ax, [ffs_vy]
    FP_SHRZ
    sub [ffs_vy], ax
.mv:
    cmp word [ffs_level], 0
    je .mv0
    mov ax, [ffs_x]             ; the ramp: the long way, as it was. x0, y0
    mov [ffp_x0], ax
    mov ax, [ffs_x + 2]
    mov [ffp_x0 + 2], ax
    mov ax, [ffs_y]
    mov [ffp_y0], ax
    mov ax, [ffs_y + 2]
    mov [ffp_y0 + 2], ax
    mov ax, [ffp_m]
    cmp ax, [ffq + FFQ_SUB_V]
    jle .gone
    mov ax, [ffs_vx]
    sar ax, 1
    mov dx, [ffs_vy]
    sar dx, 1
    mov cl, 1
    call ffp_move
    jmp short .ghalf
.gone:
    mov ax, [ffs_vx]
    mov dx, [ffs_vy]
    xor cl, cl
    call ffp_move
    jmp .clu                    ; (no flipper and no moon up there)
.mv0:
    mov si, [ffs_vx]
    mov di, [ffs_vy]
    mov ax, [ffp_m]
..@ffp_t_mv:
    ; --- 3. move: FP_MFAST's way first, ffp_move's when that will not do ------
    cmp ax, [ffq + FFQ_SUB_V]
    jg .two
    jmp .mvq
.mvhit:                         ; (FP_MFAST would not; ZF = 1: the move is made)
    jz .fl
    mov ax, [ffs_vx]
    mov dx, [ffs_vy]
    xor cl, cl
    call ffp_move
    jmp short .fl
.two:
    sar si, 1
    sar di, 1
    call ffp_mfast0
    jnc .half
    jz .half
    mov ax, [ffs_vx]
    sar ax, 1
    mov dx, [ffs_vy]
    sar dx, 1
    mov cl, 1
    call ffp_move
.half:
    cmp word [ffs_level], 0
    jne .ghalf
    mov si, [ffs_vx]            ; the second half, on the velocity as the
    mov bx, si                  ; first left it
    sar bx, 1
    sub si, bx
    mov di, [ffs_vy]
    mov bx, di
    sar bx, 1
    sub di, bx
    call ffp_mfast1
    jnc .fl
    jz .fl
.ghalf:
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
.fl:
    ; --- 4. flippers, 5. the moon ------------------------------------------------
    cmp word [ffs_level], 0
    je .fl0
    jmp .clu
.fl0:
..@ffp_t_flip0:
    mov al, [ffs_x + 3]         ; THE FLIPPERS' BOXES, in whole units first
    or al, [ffs_y + 3]          ; (ffp_setup's bands; a place whose whole
    jz .fl1                     ; part is not a word goes the long way)
    jmp .fall
.fl1:
    mov dx, [ffs_y + 1]
    cmp dx, [ffp_fany]          ; outside every box's lines: all three are
    jb .fnones                  ; away, which is what the test would say
    cmp dx, [ffp_fany + 2]
    ja .fnones
.fl1b:
%macro FFX_FBE 2
.fbe_%1_%2:
    mov si, 2 * %1
    call .fbedge
    jmp .fbb_%1_%2
%endmacro
; flipper %1: its box asked, or (%2) its side forgotten. INSIDE ITS BAND AND AT NO
; END OF IT, lines and columns, the ball is in its box and the box is not asked
; (ffp_flipper_hiti): the four compares here are the ones there were. At an end
; of a band (.fbe_, FFX_FBE below) the band is asked again and the box with it
; (%2: the band's four words are CONSTANTS in the lines, which ffx_setup writes
; there from [ffp_fband] - ffx_fbi lists the places: these are the lines of a
; stroke with the ball on the flipper, a side known)
%macro FFX_FBC 3                ; cmp %1, the band's word %2 (of 12), in memory or (%3) in the line
 %if %3
  %assign ffx_k_ %2
    cmp %1, strict word 0
..@ffx_fbi_%[ffx_k_] equ $ - 2
 %else
    cmp %1, [ffp_fband + 2 * (%2)]
 %endif
%endmacro
%macro FFX_FB 2
    FFX_FBC dx, 4 * %1, %2
    jb %%away
    je .fbe_%1_%2
    FFX_FBC dx, 4 * %1 + 1, %2
    ja %%away
    je .fbe_%1_%2
    mov cx, [ffs_x + 1]
    FFX_FBC cx, 4 * %1 + 2, %2
    jb %%away
    je .fbe_%1_%2
    FFX_FBC cx, 4 * %1 + 3, %2
    ja %%away
    je .fbe_%1_%2
    mov si, 2 * %1
    call ffp_flipper_hiti
.fbb_%1_%2:
    mov dx, [ffs_y + 1]         ; (it may have moved the ball)
%if %2
    jmp short %%n
    FFX_FBE %1, %2
%%away:
    mov word [ffs_fside + 2 * %1], 0
%%n:
%else
%%away:
%endif
%endmacro
    cmp byte [ffp_fsz], 0       ; (with every side known to be 0 there is none to
    je .fbw                     ; forget: the usual step of these lines)
    FFX_FB 0, 0
    FFX_FB 1, 0
    FFX_FB 2, 0
    jmp .fdone
    FFX_FBE 0, 0
    FFX_FBE 1, 0
    FFX_FBE 2, 0
; .fbedge - flipper SI / 2, the ball at an end of its band (DX = its line): the
; band again, and in it the box by its own test; out of it no side (which is 0
; already where nobody forgets one)
.fbedge:
    mov bx, si
    shl bx, 1
    shl bx, 1
    cmp dx, [ffp_fband + bx]
    jb .fbea
    cmp dx, [ffp_fband + bx + 2]
    ja .fbea
    mov cx, [ffs_x + 1]
    cmp cx, [ffp_fband + bx + 4]
    jb .fbea
    cmp cx, [ffp_fband + bx + 6]
    ja .fbea
    jmp ffp_flipper_hitb        ; (its own test is the exact one)
.fbea:
    mov word [ffs_fside + si], 0
    ret
.fbw:
    mov byte [ffp_fsz], 1       ; (ffp_flipper_hitb says when that is not so)
    FFX_FB 0, 1
    FFX_FB 1, 1
    FFX_FB 2, 1
    jmp short .fdone
.fall:
    xor ax, ax
    call ffp_flipper_hit
    mov ax, 1
    call ffp_flipper_hit
    mov ax, 2
    call ffp_flipper_hit
..@ffp_t_flip1a:
    jmp short .moon
.fnones:
    cmp byte [ffp_fsz], 0       ; (the three sides are 0 already)
    jne .fdone
    xor ax, ax
    mov [ffs_fside], ax
    mov [ffs_fside + 2], ax
    mov [ffs_fside + 4], ax
    mov byte [ffp_fsz], 1
.fdone:
..@ffp_t_flip1:
    cmp dx, [ffp_mband + 2]     ; THE MOON'S LINES (DX = the ball's): off
    ja .cl                      ; them it is not near, whichever of its
    cmp dx, [ffp_mband]         ; places it is at. (Their last line first: the
    jb .cl                      ; flippers', which were just asked, are under it)
.moon:
    mov bx, [ffs_moon]
    mov cl, 3
    shl bx, cl
    add bx, ffo + FFO_MOON_POS
    mov cx, [ffo + FFO_MOON_R]
    call ffp_near
    jnc .cl
    mov ax, [ffp_dx]
    mov dx, [ffp_dy]
    call ffp_dir64
    mov [ffp_mn], ax
    mov byte [ffp_vdirty], 1
    mov byte [ffp_clean], 0
    mov bx, [ffq + FFQ_E_KICK]
    mov cx, [ffq + FFQ_MOON_V]
    call ffp_bounce
    FP_DOT [ffp_dx], word [ffp_nx], [ffp_dy], word [ffp_ny]
    call ffp_r14
    neg ax
    add ax, [ffo + FFO_MOON_R]  ; d = r - r14(dx nx + dy ny)
    jle .mo
    mov cx, ax
    imul word [ffp_nx]
    call ffp_r14
    cwd
    add [ffs_x], ax
    adc [ffs_x + 2], dx
    mov ax, cx
    imul word [ffp_ny]
    call ffp_r14
    cwd
    add [ffs_y], ax
    adc [ffs_y + 2], dx
.mo:
    FP_EMIT FFEV_MOON
.cl:
..@ffp_t_cl:
    mov ax, [ffp_vdirty]        ; THE USUAL STEP: nothing touched the velocity
    cmp ax, 0100h               ; after the limit (AL), and the ball is where the
    je .ckq                     ; move found a free cell (AH)
    or al, al
    jz .cl1
    mov byte [ffp_vdirty], 0    ; (put down for the next step: the header)
    push ax
    call ffp_clampq             ; a flipper or a kicker may have passed the limit
    pop ax
.cl1:
    or ah, ah
    jnz .ckq
    call ffp_look               ; (put off a face or the moon: the floor's cell
    jc .clh                     ; by the short way, when that will do)
    jmp .ckq1
.clu:                           ; (the ramp's step ends here: its cell by the long way)
    cmp byte [ffp_vdirty], 0
    je .clu1
    mov byte [ffp_vdirty], 0
    call ffp_clampq
.clu1:
    cmp byte [ffp_clean], 0
    je .clh
.ckq:                           ; where the move found a free cell. The pinch
    mov ax, [ffp_ckey]          ; test would find that cell free again: the
    jmp .ckq1                   ; usual step's lines from there
.rsame:
    mov ax, [ffs_reg]
    mov [ffp_was], ax
    mov [ffp_r], ax
    jmp .floor
.rq1:
    js .over1
    jmp short .rsame
.clh:
    call ffp_here
    jnz .pinch
    call ffp_key                ; (free: its cell is the regions' as well)
    jmp .ckq
.pinch:
    mov ax, [ffp_x0]            ; pinched: it stays put
    mov [ffs_x], ax
    mov ax, [ffp_x0 + 2]
    mov [ffs_x + 2], ax
    mov ax, [ffp_y0]
    mov [ffs_y], ax
    mov ax, [ffp_y0 + 2]
    mov [ffs_y + 2], ax
    inc word [ffs_reverts]
.over:
    ; --- 5. what the ball is over -------------------------------------------------
    mov word [ffp_rkey], 0FFFEh ; (the long way: no cell is remembered)
    mov si, ffs_x
    call ffp_at
    call ffp_region
.over1:
    xor ah, ah
    mov bx, [ffs_reg]
    mov [ffp_was], bx
    mov [ffs_reg], ax
    mov [ffp_r], ax
    cmp word [ffs_level], 0
    jne .up
    mov bx, ax                  ; the region's class: most are none of the
    mov bl, [ffp_rcl + bx]      ; seven the floor knows, and when the ball
    mov [ffp_rc], bl            ; has not crossed into another the step is
    test bl, FFRC_FLOOR         ; over but for the gate
    jz .edge
    jmp .floor
.up:                            ; on the ramp: back out of its mouth, or off its end
    mov word [ffp_rkey], 0FFFEh ; (the class below is the floor's alone)
    mov byte [ffp_rc], FFRC_UP
    cmp al, [ffo + FFO_R_RAMP_IN]
    jne .end
    FP_DOT [ffs_vx], word [ffo + FFO_RAMP_DX], [ffs_vy], word [ffo + FFO_RAMP_DY]
    or dx, dx
    jns .end
    xor al, al
    call ffp_herel
    jnz .upr
    mov word [ffs_level], 0
    FP_EMIT FFEV_RAMP_BACK
.upr:
    FX_OUT
.end:
    mov ax, [ffo + FFO_RAMP_ENDY] ; y > the ramp's end and x < 80
    mov dx, [ffo + FFO_RAMP_ENDY + 2]
    sub ax, [ffs_y]
    sbb dx, [ffs_y + 2]
    jge .upr
    cmp word [ffs_x + 2], 0
    jne .upr
    cmp word [ffs_x], 80 * 256
    jae .upr
    xor al, al
    call ffp_herel
    jnz .upr
    mov word [ffs_level], 0
    mov cl, 1
    mov ax, [ffs_vx]
    FP_SHRZ
    mov [ffs_vx], ax
    mov ax, [ffs_vy]
    FP_SHRZ
    mov [ffs_vy], ax
    FP_EMIT FFEV_RAMP_DONE
    FX_OUT
.floor:                         ; (the class says which of its six: ffx_setup)
    mov bl, [ffp_rc]
    and bx, FFX_CASES
    shr bx, 1
    shr bx, 1
    jmp [.cases + bx]
    align 2, db 0
.cases:
    dw .edge, .well, .wormq, .rampin, .drain, .kickb, .plung
.well:
    cmp word [ffs_cool_hole], 0
    jne .edge0
    mov bx, ffo + FFO_HOLE_X
    mov cx, [ffq + FFQ_CAP_R]
    call ffp_near
    jnc .edge0
    mov ax, [ffp_m]
    cmp ax, [ffq + FFQ_CAP_V]
    jge .edge0
    mov si, ffo + FFO_HOLE_X
    call ffp_at
    call ffp_take
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_vy], ax
    mov word [ffs_state], FFST_HOLE
    mov ax, [ffq + FFQ_HOLE_HOLD]
    mov [ffs_timer], ax
    FP_EMIT FFEV_HOLE
    FX_OUT
.edge0:
    jmp .edge
.wormq:
    cmp word [ffs_cool_worm], 0
    jne .edge0
    sub al, [ffo + FFO_R_WORM_A]
    xor ah, ah
    mov [ffp_kk], ax            ; k
    mov bx, 12
    mul bx
    add ax, ffo + FFO_WORM
    mov bx, ax
    mov cx, [ffq + FFQ_WORM_R]
    call ffp_near
    jnc .edge0
    mov si, bx
    call ffp_at
    call ffp_take
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_vy], ax
    mov word [ffs_state], FFST_WORM
    mov ax, 1
    sub ax, [ffp_kk]
    mov [ffs_worm_to], ax
    mov ax, [ffq + FFQ_WORM_HOLD]
    mov [ffs_timer], ax
    mov al, [ffp_kk]
    FP_EMIT FFEV_WORM, al
    FX_OUT
.rampin:
    FP_DOT [ffs_vx], word [ffo + FFO_RAMP_DX], [ffs_vy], word [ffo + FFO_RAMP_DY]
    call ffp_r14
    cmp ax, [ffq + FFQ_RAMP_VMIN]
    jle .edge0
    mov al, 1
    call ffp_herel
    jnz .edge0
    mov word [ffp_rkey], 0FFFEh
    mov byte [ffp_rc], FFRC_UP
    mov word [ffs_level], 1
    FP_EMIT FFEV_RAMP_IN
    jmp .edge
.drain:
    mov word [ffs_state], FFST_DRAINED
    mov ax, [ffq + FFQ_SERVE_T]
    mov [ffs_timer], ax
    FP_EMIT FFEV_DRAIN
    FX_OUT
.kickb:
    cmp word [ffs_kickback], 0
    je .edge1
    cmp word [ffs_vy], 0
    jle .edge1
    mov word [ffs_kickback], 0
    mov ax, [ffq + FFQ_KB_VY]
    neg ax
    mov [ffs_vy], ax
    mov ax, [ffq + FFQ_KB_VX]
    mov [ffs_vx], ax
    FP_EMIT FFEV_KICKBACK
.edge1:
    jmp .edge
.plung:
    mov ax, [ffo + FFO_PL_RESTY] ; y > rest_y - PL_REST, and nearly still
    mov dx, [ffo + FFO_PL_RESTY + 2]
    sub ax, [ffq + FFQ_PL_REST]
    sbb dx, 0
    sub ax, [ffs_y]
    sbb dx, [ffs_y + 2]
    jge .edge
    mov ax, [ffs_vy]
    cmp ax, -64
    jle .edge
    cmp ax, 64
    jge .edge
    test byte [ffs_keys], FFI_PLUNGE
    jz .rel
    mov ax, [ffs_charge]
    cmp ax, [ffq + FFQ_PL_MAX]
    jge .edge
    inc word [ffs_charge]
    jmp short .edge
.rel:
    mov ax, [ffs_charge]
    or ax, ax
    jz .edge
    ; the PLACE the pull reached (0..15, four to a notch) picks the speed,
    ; and the launch starts where a serve puts the ball: the same sixteen
    ; flights every time (sim/CHANGES.md, "sixteen launches")
    mov [ffe_plrel], ax         ; (the picture's: the cap's way back,
    mov dx, [ffs_t]             ; FLIPPER-SPEC 58.3; not the model's state)
    mov [ffe_plt], dx
    dec ax
    xor dx, dx
    div word [ffq + FFQ_PL_SUB]
    shl ax, 1
    mov bx, ax
    mov ax, [ffq + FFQ_PL_V0 + bx]
    neg ax
    mov [ffs_vy], ax
    call ffp_plplace
    xor ax, ax
    mov [ffs_vx], ax
    mov [ffs_charge], ax
    mov word [ffp_rkey], 0FFFEh ; (the ball was put somewhere: no cell is remembered)
    FP_EMIT FFEV_PLUNGE
.edge:
    ; --- entering a region ----------------------------------------------------------
    mov ax, [ffp_r]
    mov bx, [ffp_was]
    cmp ax, bx
    jne .ed0
    jmp .gate
.ed0:
    test byte [ffp_rc], FFRC_EDGE
    jnz .ed1
    jmp .gate
.ed1:
    cmp al, [ffo + FFO_R_TOPLANE1]
    jb .nlane
    cmp al, [ffo + FFO_R_TOPLANE3]
    ja .nlane
    sub al, [ffo + FFO_R_TOPLANE1]
    FP_EMIT FFEV_TOPLANE, al
    jmp .gate
.nlane:
    cmp al, [ffo + FFO_R_SPIN_L]
    je .spin
    cmp al, [ffo + FFO_R_SPIN_R]
    jne .nspin
.spin:
    sub al, [ffo + FFO_R_SPIN_L]
    xor ah, ah
    mov si, ax
    shl si, 1
    mov ax, [ffs_vy]
    or ax, ax
    jns .sp1
    neg ax
.sp1:
    cmp ax, [ffs_spin_v + si]
    jle .gate0
    mov [ffs_spin_v + si], ax
    mov byte [ffp_busy], 1
.gate0:
    jmp .gate
.nspin:
    cmp al, [ffo + FFO_R_ORBIT_L]
    je .orb
    cmp al, [ffo + FFO_R_ORBIT_R]
    jne .norb
.orb:
    cmp word [ffs_vy], 0
    jge .norb
    cmp bl, [ffo + FFO_R_SPIN_L]
    je .orb1
    cmp bl, [ffo + FFO_R_SPIN_R]
    jne .norb
.orb1:
    sub al, [ffo + FFO_R_ORBIT_L]
    FP_EMIT FFEV_ORBIT, al
    jmp short .gate
.norb:
    mov ax, [ffp_r]
    cmp al, [ffo + FFO_R_ARCH_TOP]
    jne .narch
    xor al, al
    cmp word [ffs_vx], 0
    jle .ar1
    inc al
.ar1:
    FP_EMIT FFEV_ARCH, al
    jmp short .gate
.narch:
    cmp al, [ffo + FFO_R_INLANE_L]
    je .inl
    cmp al, [ffo + FFO_R_INLANE_R]
    jne .ninl
.inl:
    sub al, [ffo + FFO_R_INLANE_L]
    FP_EMIT FFEV_INLANE, al
    jmp short .gate
.ninl:
    cmp al, [ffo + FFO_R_OUTLANE_L]
    je .outl
    cmp al, [ffo + FFO_R_OUTLANE_R]
    jne .noutl
.outl:
    sub al, [ffo + FFO_R_OUTLANE_L]
    FP_EMIT FFEV_OUTLANE, al
    jmp short .gate
.noutl:
    cmp al, [ffo + FFO_R_FEED]
    jne .gate
    cmp word [ffs_vy], 0
    jle .gate
    FP_EMIT FFEV_FEED
.gate:
    ; --- the plunger gate shuts behind the ball -------------------------------------
    cmp word [ffs_gate], 0
    je .r
    mov ax, [ffs_reg]
    cmp al, [ffo + FFO_R_PLUNGER]
    je .r
    mov si, ffs_x
    call ffp_at
    call ffp_cxrow
    jc .shut
    mov bx, ffo + FFO_GATE
    call ffp_patch
    jnz .r
.shut:
    FFX_GATE 0
    FP_EMIT FFEV_LAUNCH
.r:
    FX_OUT

; -----------------------------------------------------------------------------
; ffx_step2 - WHAT A STEP SELDOM DOES (ffp_step's lines, behind the ball's): the
; game over, the counters, a held ball, a nudge, time dilation's slow zone. DX =
; the state at .nplay
; -----------------------------------------------------------------------------
ffx_step2:
.nplay:
    cmp dx, FFST_OVER
    jne .live
    jmp ffp_ball_step.lastk
.live:
    cmp byte [ffp_busy], 0      ; NOTHING IS COUNTING ([ffp_busy], kept at
    jne .count                  ; .st)
    jmp .held
.count:
    cmp word [ffs_cool_hole], 0
    je .c1
    dec word [ffs_cool_hole]
.c1:
    cmp word [ffs_cool_worm], 0
    je .c2
    dec word [ffs_cool_worm]
.c2:
    cmp word [ffs_nudge_cool], 0
    je .c3
    dec word [ffs_nudge_cool]
.c3:
    xor si, si                  ; the spinners turn on their own
.spin:
    mov ax, [ffs_spin_v + si]
    or ax, ax
    jz .sn
    add [ffs_spin_a + si], ax
    mov dx, [ffs_spin_a + si]
    cmp dx, [ffq + FFQ_SPIN_UNIT]
    jl .s1
    sub dx, [ffq + FFQ_SPIN_UNIT]
    mov [ffs_spin_a + si], dx
    push ax
    mov ax, si
    shr al, 1
    FP_EMIT FFEV_SPIN, al
    pop ax
.s1:
    mov dx, ax                  ; v -= (v >> SPIN_DECAY) + 1, not under 0
    mov cl, [ffq + FFQ_SPIN_DECAY]
    sar dx, cl
    inc dx
    sub ax, dx
    jg .s2
    xor ax, ax
.s2:
    mov [ffs_spin_v + si], ax
.sn:
    inc si
    inc si
    cmp si, 4
    jb .spin
    cmp word [ffs_drop_t], 0    ; the bank resets once the ball is clear of it
    je .st
    dec word [ffs_drop_t]
    jnz .st
    mov si, ffs_x
    call ffp_at
    call ffp_cxrow
    jc .dclearj
    mov ax, [ffo + FFO_BANK]
    sub ax, 2
    cmp si, ax
    jl .dclearj
    mov ax, [ffo + FFO_BANK + 2]
    sub ax, 2
    cmp di, ax
    jl .dclearj
    mov ax, [ffo + FFO_BANK + 4]
    add ax, 2
    cmp si, ax
    jge .dclearj
    mov ax, [ffo + FFO_BANK + 6]
    add ax, 2
    cmp di, ax
    jge .dclearj
    mov word [ffs_drop_t], 1
.st:
    mov ax, [ffs_cool_hole]     ; [ffp_busy]: one of the five is still running
    or ax, [ffs_cool_worm]      ; (whatever sets one after this raises it)
    or ax, [ffs_nudge_cool]
    or ax, [ffs_spin_v]
    or ax, [ffs_spin_v + 2]
    or ax, [ffs_drop_t]
    jz .st1
    mov al, 1
.st1:
    mov [ffp_busy], al
    cmp word [ffs_state], FFST_PLAY
    jne .held
    jmp ffp_step.play
.held:
    call ffp_held
    mov ax, [ffs_state]         ; the state as the rules find it: still in
    dec ax                      ; the hole or a wormhole is a HOLD's step,
    cmp ax, FFST_WORM - FFST_HOLE ; whose play clocks stand (ffrules.inc);
    jbe .hold                   ; served, let out or drained is a step as ever
    jmp ffp_ball_step.rules
.hold:
    call ffp_rules_hold
    jmp ffp_ball_step.lastk
.dclearj:
    jmp ffp_step.dclear
.nudge:
    mov al, [ffs_lastkeys]      ; a nudge, on its press
    not al
    and al, [ffs_keys]
    mov bl, al
    test al, FFI_NL | FFI_NR | FFI_NU
    jz .nslow
    cmp word [ffs_nudge_cool], 0
    jne .nslow
    cmp word [ffs_level], 0
    jne .nslow
    mov ax, [ffq + FFQ_NUDGE_COOL]
    mov [ffs_nudge_cool], ax
    mov byte [ffp_busy], 1
    mov ax, [ffq + FFQ_NUDGE]
    test bl, FFI_NL
    jz .n1
    sub [ffs_vx], ax
.n1:
    test bl, FFI_NR
    jz .n2
    add [ffs_vx], ax
.n2:
    test bl, FFI_NU
    jz .n3
    sub [ffs_vy], ax
.n3:
    FP_EMIT FFEV_NUDGE
.nslow:
    jmp ffp_step.slow
.dil:
    test byte [ffs_t], 1
    jz .dgo
    cmp word [ffs_level], 0
    jne .dgo
    mov bx, ffo + FFO_SLOW
    mov ax, [ffs_x]
    mov dx, [ffs_x + 2]
    sub ax, [bx]
    sbb dx, [bx + 2]
    jl .dgo
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, [bx + 4]
    sbb dx, [bx + 6]
    jl .dgo
    mov ax, [ffs_x]
    mov dx, [ffs_x + 2]
    sub ax, [bx + 8]
    sbb dx, [bx + 10]
    jge .dgo
    mov ax, [ffs_y]
    mov dx, [ffs_y + 2]
    sub ax, [bx + 12]
    sbb dx, [bx + 14]
    jge .dgo
    jmp ffp_ball_step.rules
.dgo:
    jmp ffp_step.go
ffp_step.dclear:                ; (by ffp_step's name: tests/flipper/ffstage.py breaks it there)
    mov word [ffs_drops], 7Fh
    jmp ffx_step2.st

; -----------------------------------------------------------------------------
; ffx_setup - ffp_setup's end: the class of each region its step asks about, and
; the lines the moon can be on. ES = DS
; -----------------------------------------------------------------------------
ffx_setup:
    mov di, ffp_rcl
    mov cx, 128
    xor ax, ax
    rep stosw
    mov si, .cls
.c:
    lodsw                       ; the id's place in the props, then its class
    mov bx, ax
    lodsw
    or ax, ax
    jz .c9
    mov bl, [ffo + bx]
    xor bh, bh
    or [ffp_rcl + bx], al
    jmp short .c
.c9:
    mov bl, [ffo + FFO_R_TOPLANE1] ; the top lanes are a run of ids
    xor bh, bh
.tl:
    cmp bl, [ffo + FFO_R_TOPLANE3]
    ja .tl9
    or byte [ffp_rcl + bx], FFRC_EDGE
    inc bl
    jnz .tl
.tl9:
    ; the moon's lines, all eight of its places
    mov word [ffp_mband], 0FFFFh
    mov word [ffp_mband + 2], 0
    mov si, ffo + FFO_MOON_POS
    mov cx, 8
.mb:
    mov ax, [si + 4]
    mov dx, [si + 6]
    sub ax, [ffo + FFO_MOON_R]
    sbb dx, 0
    js .mboff
    mov al, ah
    mov ah, dl
    cmp ax, [ffp_mband]
    jae .mb1
    mov [ffp_mband], ax
.mb1:
    mov ax, [si + 4]
    mov dx, [si + 6]
    add ax, [ffo + FFO_MOON_R]
    adc dx, 0
    or dh, dh
    jnz .mboff
    mov al, ah
    mov ah, dl
    cmp ax, [ffp_mband + 2]
    jbe .mb2
    mov [ffp_mband + 2], ax
.mb2:
    add si, 8
    loop .mb
    jmp short .rf
.mboff:
    mov word [ffp_mband], 0     ; (a place the band cannot hold: no band)
    mov word [ffp_mband + 2], 0FFFFh
.rf:
    mov ax, [ffp_fany]          ; the flippers' lines and the moon's, into the usual
    mov [..@ffx_i_fa0], ax      ; step's own lines (ffp_ball_step.flf)
    mov ax, [ffp_fany + 2]
    mov [..@ffx_i_fa1], ax
    mov ax, [ffp_mband]
    mov [..@ffx_i_mb0], ax
    mov ax, [ffp_mband + 2]
    mov [..@ffx_i_mb1], ax
    mov si, ffp_fband           ; and the three flippers' bands (FFX_FB)
    mov bx, ffx_fbi
    mov cx, 12
.fb:
    lodsw
    mov di, [bx]
    mov [di], ax
    inc bx
    inc bx
    loop .fb
    ret
.cls:
    dw FFO_R_ORBIT_L, FFRC_FORCE | FFRC_EDGE
    dw FFO_R_ORBIT_R, FFRC_FORCE | FFRC_EDGE
    dw FFO_R_WELL, FFRC_FORCE | FFRC_FLOOR | 1 << 3
    dw FFO_R_FOOT_L, FFRC_FORCE
    dw FFO_R_FOOT_R, FFRC_FORCE
    dw FFO_R_WORM_A, FFRC_FLOOR | 2 << 3
    dw FFO_R_WORM_B, FFRC_FLOOR | 2 << 3
    dw FFO_R_RAMP_IN, FFRC_FLOOR | 3 << 3
    dw FFO_R_DRAIN, FFRC_FLOOR | 4 << 3
    dw FFO_R_KICKBACK, FFRC_FLOOR | 5 << 3
    dw FFO_R_PLUNGER, FFRC_FLOOR | 6 << 3
    dw FFO_R_SPIN_L, FFRC_EDGE
    dw FFO_R_SPIN_R, FFRC_EDGE
    dw FFO_R_ARCH_TOP, FFRC_EDGE
    dw FFO_R_INLANE_L, FFRC_EDGE
    dw FFO_R_INLANE_R, FFRC_EDGE
    dw FFO_R_OUTLANE_L, FFRC_EDGE
    dw FFO_R_OUTLANE_R, FFRC_EDGE
    dw FFO_R_FEED, FFRC_EDGE
    dw 0, 0

ffx_fbi:                        ; where FFX_FB's constants are
%assign ffx_i_ 0
%rep 12
    dw ..@ffx_fbi_%[ffx_i_]
 %assign ffx_i_ ffx_i_ + 1
%endrep

; =============================================================================
; ffx_reset - Sim.reset(): a new game
; =============================================================================
ffx_reset:
    xor ax, ax
    mov word [ffs_state], FFST_DRAINED
    inc ax
    mov [ffs_timer], ax         ; serve on the first step
    FFX_GATE 1
    mov [ffs_ball], ax
    mov [ffs_mult], ax
    mov [ffs_next_mode], ax
    mov [ffs_kickback], ax
    mov [ffs_hawk], ax
    mov word [ffs_drops], 7Fh
    mov word [ffs_moon], 3
    mov word [ffs_hitdrop], -1
    mov word [ffs_last_orbit], -1
    ret

; -----------------------------------------------------------------------------
; ffx_cell - what stands on a free cell of the floor: the plunger's gate, a drop
; target. SI, DI its column and row; AL, ZF of it
; -----------------------------------------------------------------------------
ffx_cell:
    cmp word [ffs_gate], 0
    jne .drops
    mov bx, ffo + FFO_GATE
    call ffp_patch
    jnz .ret
.drops:
    cmp word [ffs_drops], 0
    je .zero
    cmp si, [ffo + FFO_BANK]
    jb .zero
    cmp di, [ffo + FFO_BANK + 2]
    jb .zero
    cmp si, [ffo + FFO_BANK + 4]
    jae .zero
    cmp di, [ffo + FFO_BANK + 6]
    jae .zero
    mov bx, ffo + FFO_DROPS
    xor cx, cx                  ; CL = i, CH = 1 << i
    mov ch, 1
.d:
    test [ffs_drops], ch
    jz .dn
    call ffp_patch
    jz .dn
    xor ch, ch
    mov [ffs_hitdrop], cx
    or al, al
    ret
.dn:
    add bx, FFH_SIZE
    shl ch, 1
    inc cl
    cmp cl, 7
    jb .d
.zero:
    xor al, al
.ret:
    ret

; ffx_dropdn, ffx_dropq - drop target AL goes down; is it down (ZF = 1)?
; Keep AX. Clobber BX, CX
ffx_dropdn:
    mov cl, al
    mov bl, 1
    shl bl, cl
    not bl
    and [ffs_drops], bl
    ret
ffx_dropq:
    mov cl, al
    mov bl, 1
    shl bl, cl
    test [ffs_drops], bl
    ret
