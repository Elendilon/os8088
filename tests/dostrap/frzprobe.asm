; FRZPROBE.COM - WHERE DOES A DOS PROGRAM STOP?  MIT with the tree.
;
; A FIELD PROBE (docs/FIELD-NOTES.md 74): a 5155 with an XT-IDE and a PicoMEM
; 2 freezes on EVERY DOS program under os8088's DOS while the same programs
; run under a real DOS.  One binary, two DOSes - dosref.asm's shape and
; docs/DOS-DEBUGGING.md's method - but built for a machine nobody here can
; watch, so every step is ANNOUNCED before it is taken:
;
;   [17] INT 67h AH=40h  EMS status ...
;
; is printed, the step number is stamped straight into the text page's top
; right corner and into the black box at 0000:04F0 (DOSDIAG=1, SPEC.md
; 96.57), and only then is the call made.  A machine that stops leaves the
; step it stopped IN on the glass; a photograph is the whole report.
;
; Run to the end it writes everything it printed to PROBEn.TXT (the first
; free n) in the current directory, so a run under a real DOS and a run
; under os8088's are two files to diff.  Nothing it does writes anything but
; that file and one EMS page it allocates and frees again.
;
; Every vector is checked for 0000:0000 before it is called (vecs.asm's
; lesson: an `int` through a null vector executes the vector table).
    org 0x100
    cpu 8086

LOGMAX  equ 0x6000                  ; 24KB of report

; STEP n, msg - announce, stamp, then the caller does it
%macro STEP 2
    mov al, %1
    mov si, %2
    call step
%endmacro

; VCALL v - INT v, unless the vector is 0000:0000 (then CF=1, AX=0xDEAD)
%macro VCALL 1
    push ax
    mov al, %1
    call vnull
    pop ax
    jc %%skip
    int %1
    jmp %%done
%%skip:
    mov ax, 0xDEAD
    stc
%%done:
%endmacro


start:
    ; --- 0. the machine exactly as the program was handed it -------------
    ; FIRST, before any instruction that moves a register or a flag: a DOS
    ; that starts a program with IF clear, or with a stack it did not mean,
    ; is the difference between two DOSes that nothing later can see.
    pushf
    mov [cs:e_ax], ax
    pop ax
    mov [cs:e_fl], ax
    mov [cs:e_bx], bx
    mov [cs:e_cx], cx
    mov [cs:e_dx], dx
    mov [cs:e_si], si
    mov [cs:e_di], di
    mov [cs:e_bp], bp
    mov [cs:e_sp], sp
    mov [cs:e_ds], ds
    mov [cs:e_es], es
    mov [cs:e_ss], ss
    mov [cs:e_cs], cs
    cld
    push cs
    pop ds
    push cs
    pop es
    mov word [logp], logbuf
    mov byte [nfail], 0

    ; which page the stamp goes in: the BIOS's own idea of the mode
    xor ax, ax
    mov es, ax
    mov al, [es:0x0449]
    mov word [vseg], 0xB800
    cmp al, 7
    jne .vs
    mov word [vseg], 0xB000
.vs:
    push cs
    pop es

    mov si, s_head
    call puts

    ; --- 1. the black box a diagnostic os8088 leaves behind ----------------
    STEP 1, s_st1
    call box_show

    ; --- 2. what we were handed --------------------------------------------
    STEP 2, s_st2
    mov si, s_rega
    call puts
    mov si, regtab
.rg:
    lodsw
    or ax, ax
    jz .rgd
    push si
    mov si, ax
    call puts                       ; "AX="
    pop si
    lodsw
    mov bx, ax
    mov ax, [bx]
    call hex4
    mov al, ' '
    call putc
    jmp .rg
.rgd:
    call crlf
    mov ax, [e_fl]
    mov si, s_ifon
    test ax, 0x0200
    jnz .if1
    mov si, s_ifoff
    inc byte [nfail]
.if1:
    call puts
    mov si, s_dfon
    test ax, 0x0400
    jnz .df1
    mov si, s_dfoff
.df1:
    call puts
    call crlf

    ; --- 3. the machine: BIOS, BDA, PIC ------------------------------------
    STEP 3, s_st3
    call machine

    ; --- 4. the PSP and the environment -------------------------------------
    STEP 4, s_st4
    call pspdump

    ; --- 5. the vector table -------------------------------------------------
    STEP 5, s_st5
    mov si, s_rponly
    call puts
    mov byte [quiet], 1
    call vecdump
    mov byte [quiet], 0

    ; --- 6. the key vectors, and the first bytes each one runs -------------
    STEP 6, s_st6
    call vecbytes

    ; --- 7. option ROMs between C000 and F800 -------------------------------
    STEP 7, s_st7
    call romscan

    ; --- 8. is the clock ticking? -------------------------------------------
    STEP 8, s_st8
    call tickchk

    ; --- 9..: the BIOS services a program calls at start --------------------
    STEP 9, s_st9
    mov ah, 0x0F
    VCALL 0x10
    call p_ax
    STEP 10, s_st10
    mov ah, 0x03
    mov bh, 0
    VCALL 0x10
    call p_dx
    STEP 11, s_st11
    VCALL 0x11
    call p_ax
    STEP 12, s_st12
    VCALL 0x12
    call p_ax
    STEP 13, s_st13
    mov ah, 0x01
    VCALL 0x16
    pushf
    call p_ax
    popf
    mov si, s_zf1
    jz .k0
    mov si, s_zf0
.k0:
    call puts
    STEP 14, s_st14
    mov ah, 0x02
    VCALL 0x16
    call p_ax
    STEP 15, s_st15
    mov ah, 0x00
    VCALL 0x1A
    call p_cxdx
    STEP 16, s_st16
    mov ah, 0x08
    mov dl, 0x00
    VCALL 0x13
    call p_cf
    call p_cxdx
    STEP 17, s_st17
    mov ah, 0x08
    mov dl, 0x80
    VCALL 0x13
    call p_cf
    call p_cxdx
    STEP 18, s_st18
    mov ah, 0xC0
    VCALL 0x15
    call p_cf
    call p_ax
    STEP 19, s_st19
    mov ah, 0x88
    VCALL 0x15
    call p_cf
    call p_ax

    ; --- 20..: the DOS calls a program makes before its first screen --------
    STEP 20, s_st20
    mov ah, 0x30
    int 0x21
    call p_ax
    call p_bx
    STEP 21, s_st21
    mov ah, 0x19
    int 0x21
    call p_ax
    STEP 22, s_st22
    mov ah, 0x47
    mov dl, 0
    mov si, scratch
    mov byte [si], 0
    int 0x21
    call p_cf
    mov si, scratch
    call putsq
    STEP 23, s_st23
    mov ax, 0x3300
    int 0x21
    call p_dx
    STEP 24, s_st24
    mov ax, 0x3521
    int 0x21
    call res_bx
    STEP 25, s_st25
    mov ax, 0x3800
    mov dx, scratch
    int 0x21
    call p_cf
    call p_bx
    STEP 26, s_st26
    mov ah, 0x2A
    int 0x21
    call p_cxdx
    STEP 27, s_st27
    mov ah, 0x2C
    int 0x21
    call p_cxdx
    STEP 28, s_st28
    mov ah, 0x62
    int 0x21
    call p_bx
    STEP 29, s_st29
    mov ax, 0x4400
    mov bx, 0
    int 0x21
    call p_cf
    call p_dx
    STEP 30, s_st30
    mov ax, 0x4400
    mov bx, 1
    int 0x21
    call p_cf
    call p_dx
    STEP 31, s_st31
    mov ah, 0x48
    mov bx, 0xFFFF
    int 0x21
    call p_cf
    call p_ax
    call p_bx
    STEP 32, s_st32
    mov ah, 0x4A                    ; shrink to 64KB, as a .COM that wants
    mov bx, 0x1000                  ; to EXEC or allocate does
    int 0x21
    call p_cf
    call p_ax
    STEP 33, s_st33
    mov ah, 0x48
    mov bx, 0x0100                  ; 4KB, and give it back
    int 0x21
    call p_cf
    call p_ax
    jc .nofree
    mov es, ax
    mov ah, 0x49
    int 0x21
    push cs
    pop es
    call p_cf
.nofree:
    STEP 34, s_st34
    mov ah, 0x36
    mov dl, 0
    int 0x21
    call p_ax
    call p_bx
    call p_cxdx
    STEP 35, s_st35
    mov ah, 0x1A
    mov dx, dta
    int 0x21
    mov ah, 0x4E
    mov cx, 0x0010
    mov dx, s_star
    int 0x21
    call p_cf
    call p_ax
    jc .nof
    mov si, dta + 0x1E
    call putsq
.nof:
    STEP 36, s_st36
    mov ax, 0x3D00                  ; a program reading itself, or its own
    mov dx, s_me                    ; data file, is the first disk call
    int 0x21
    call p_cf
    call p_ax
    jc .noopen
    mov [fh], ax
    mov bx, ax
    mov ah, 0x3F
    mov cx, 128
    mov dx, scratch
    int 0x21
    call p_cf
    call p_ax
    mov ax, 0x4202
    mov bx, [fh]
    xor cx, cx
    xor dx, dx
    int 0x21
    call p_cf
    call p_ax
    mov ah, 0x3E
    mov bx, [fh]
    int 0x21
    call p_cf
.noopen:

    ; --- 37..: EMS - LIM, as Lotus 1-2-3 and WordPerfect 5.1 look for it ----
    STEP 37, s_st37
    call emsprobe

    ; --- 50..: the multiplex, XMS, and the mouse ----------------------------
    STEP 50, s_st50
    mov ax, 0x1600
    VCALL 0x2F
    call p_ax
    STEP 51, s_st51
    mov ax, 0x4300
    VCALL 0x2F
    call p_ax
    STEP 52, s_st52
    xor ax, ax
    VCALL 0x33
    call p_ax
    call p_bx
    STEP 53, s_st53
    mov ax, 0x0003
    VCALL 0x33
    call p_bx
    call p_cxdx
    STEP 54, s_st54
    mov ax, 0x0002                  ; hide again: reset left it hidden, and
    VCALL 0x33                      ; a second hide is harmless
    call p_ax

    ; --- 55: the PIC again, after all of that ------------------------------
    STEP 55, s_st55
    call picshow
    call crlf

    ; --- 56: a key, through INT 16h, with a timeout off the clock ----------
    STEP 56, s_st56
    call keywait

    ; --- 57: the report -------------------------------------------------------
    STEP 57, s_st57
    call writelog

    STEP 58, s_st58
    mov si, s_done
    call puts
    mov ah, 0x00                    ; a key before leaving: os8088's bracket
    VCALL 0x16                      ; ends with the program
    mov ax, 0x4C00
    int 0x21

; =============================================================================
step:
    mov [curstep], al
    push ax
    push es
    xor bx, bx
    mov es, bx
    mov [es:0x04FE], al             ; the black box's probe byte
    mov es, [vseg]
    push ax
    mov cl, 4
    shr al, cl
    call hexch
    mov ah, 0x4F                    ; white on red: unmissable
    mov [es:0x009A], ax             ; row 0, columns 77..79
    pop ax
    and al, 0x0F
    call hexch
    mov ah, 0x4F
    mov [es:0x009C], ax
    mov ax, 0x4F50                  ; 'P', the probe's own stamp
    mov [es:0x0098], ax
    pop es
    call crlf
    mov al, '['
    call putc
    pop ax
    push ax
    call dec2
    mov al, ']'
    call putc
    mov al, ' '
    call putc
    call puts
    mov si, s_dots
    call puts
    pop ax
    ret

; vnull: AL = vector; CF set (and a line printed) if it is 0000:0000
vnull:
    push bx
    push es
    xor bx, bx
    mov es, bx
    mov bl, al
    shl bx, 1
    shl bx, 1
    mov ax, [es:bx]
    or ax, [es:bx + 2]
    pop es
    pop bx
    jnz .ok
    push si
    mov si, s_null
    call puts
    pop si
    inc byte [nfail]
    stc
    ret
.ok:
    clc
    ret

; --- results --------------------------------------------------------------
p_ax:
    push si
    mov si, s_ax
    jmp p_pr
p_bx:
    push si
    push ax
    mov ax, bx
    mov si, s_bx
    call puts
    call hex4
    pop ax
    pop si
    ret
p_dx:
    push si
    push ax
    mov ax, dx
    mov si, s_dx
    call puts
    call hex4
    pop ax
    pop si
    ret
p_cxdx:
    push si
    push ax
    mov ax, cx
    mov si, s_cx
    call puts
    call hex4
    pop ax
    pop si
    jmp p_dx
p_pr:
    call puts
    call hex4
    pop si
    ret
p_cf:
    push si
    mov si, s_cf0
    jnc .p
    mov si, s_cf1
.p:
    call puts
    pop si
    ret
res_bx:                             ; ES:BX, a vector
    push ax
    mov al, ' '
    call putc
    mov ax, es
    call hex4
    mov al, ':'
    call putc
    mov ax, bx
    call hex4
    push cs
    pop es
    pop ax
    ret

; --- 1. the black box -----------------------------------------------------
; Layout (SPEC.md 96.57.2): 04F0 'D' 'G', 04F2 last checkpoint, 04F3 vector,
; 04F4 AH, 04F5 state (1 in, 2 out), 04F6 caller IP, 04F8 caller CS,
; 04FA sampled IP, 04FC sampled CS, 04FE probe step, 04FF heartbeat.
box_show:
    push es
    xor ax, ax
    mov es, ax
    mov si, 0x04F0
    mov cx, 16
.b:
    mov al, [es:si]
    call hex2
    mov al, ' '
    call putc
    inc si
    loop .b
    mov si, s_box
    cmp word [es:0x04F0], 'DG'
    je .p
    mov si, s_boxseen               ; 'Dg': the diag kernel showed it at boot
    cmp word [es:0x04F0], 'Dg'
    je .p
    mov si, s_nobox
.p:
    pop es
    call puts
    ret

; --- 3. the machine ------------------------------------------------------
machine:
    push es
    mov ax, 0xF000
    mov es, ax
    mov si, s_bdate
    call puts
    mov bx, 0xFFF5
    mov cx, 8
.d:
    mov al, [es:bx]
    call putc
    inc bx
    loop .d
    mov si, s_model
    call puts
    mov al, [es:0xFFFE]
    call hex2
    xor ax, ax
    mov es, ax
    mov si, s_mem
    call puts
    mov ax, [es:0x0413]
    call dec5
    mov si, s_equip
    call puts
    mov ax, [es:0x0410]
    call hex4
    mov si, s_vmode
    call puts
    mov al, [es:0x0449]
    call hex2
    mov si, s_crtc
    call puts
    mov ax, [es:0x0463]
    call hex4
    mov si, s_kflag
    call puts
    mov al, [es:0x0417]
    call hex2
    mov si, s_kbuf
    call puts
    mov ax, [es:0x041A]
    call hex4
    mov al, '/'
    call putc
    mov ax, [es:0x041C]
    call hex4
    mov al, '/'
    call putc
    mov ax, [es:0x0480]
    call hex4
    mov al, '/'
    call putc
    mov ax, [es:0x0482]
    call hex4
    mov si, s_com
    call puts
    mov ax, [es:0x0400]
    call hex4
    mov al, ' '
    call putc
    mov ax, [es:0x0402]
    call hex4
    mov si, s_lpt
    call puts
    mov ax, [es:0x0408]
    call hex4
    mov si, s_tick
    call puts
    mov ax, [es:0x046E]
    call hex4
    mov ax, [es:0x046C]
    call hex4
    pop es
    call picshow
    ret

picshow:
    mov si, s_pic
    call puts
    pushf
    cli
    in al, 0x21
    mov ah, al
    mov al, 0x0A                    ; OCW3: read IRR
    out 0x20, al
    in al, 0x20
    mov bl, al
    mov al, 0x0B                    ; OCW3: read ISR
    out 0x20, al
    in al, 0x20
    mov bh, al
    mov al, 0x0A                    ; leave it reading IRR, the BIOS default
    out 0x20, al
    popf
    mov al, ah
    call hex2
    mov si, s_irr
    call puts
    mov al, bl
    call hex2
    mov si, s_isr
    call puts
    mov al, bh
    call hex2
    or bh, bh
    jz .r
    mov si, s_isrbad                ; something still in service with the
    call puts                       ; probe at task level: an EOI was lost
    inc byte [nfail]
.r:
    ret

; --- 4. PSP ------------------------------------------------------------------
pspdump:
    mov si, s_psp
    call puts
    mov ax, [e_ds]
    call hex4
    push es
    mov es, [e_ds]
    mov si, s_top
    call puts
    mov ax, [es:0x0002]
    call hex4
    mov si, s_envs
    call puts
    mov ax, [es:0x002C]
    call hex4
    mov si, s_par
    call puts
    mov ax, [es:0x0016]
    call hex4
    mov si, s_tail
    call puts
    mov cl, [es:0x0080]
    xor ch, ch
    mov bx, 0x0081
    jcxz .te
.t:
    mov al, [es:bx]
    call putc
    inc bx
    loop .t
.te:
    mov al, '"'
    call putc
    ; the environment, one string a line, at most 1KB of it
    mov ax, [es:0x002C]
    or ax, ax
    jz .noenv
    mov es, ax
    xor bx, bx
.e:
    cmp bx, 1024
    jae .noenv
    cmp byte [es:bx], 0
    je .noenv
    call crlf
    mov al, ' '
    call putc
    call putc
.c:
    mov al, [es:bx]
    inc bx
    or al, al
    jz .e
    call putc
    cmp bx, 1024
    jb .c
.noenv:
    pop es
    ret

; --- 5. 00h..FFh -------------------------------------------------------------
vecdump:
    push es
    xor ax, ax
    mov es, ax
    xor dx, dx                      ; DL = vector
.v:
    test dl, 3
    jnz .s
    call crlf
.s:
    mov al, dl
    call hex2
    mov al, '='
    call putc
    mov bl, dl
    xor bh, bh
    shl bx, 1
    shl bx, 1
    mov ax, [es:bx + 2]
    call hex4
    mov al, ':'
    call putc
    mov ax, [es:bx]
    call hex4
    mov al, ' '
    call putc
    call putc
    call putc
    call putc
    inc dl
    jnz .v
    pop es
    ret

; --- 6. the handlers' first bytes ------------------------------------------
vecbytes:
    mov si, keyvecs
.k:
    lodsb
    cmp al, 0xFF
    je .d
    push si
    call crlf
    push ax
    call hex2
    mov al, ':'
    call putc
    pop ax
    push es
    xor bx, bx
    mov es, bx
    mov bl, al
    shl bx, 1
    shl bx, 1
    les bx, [es:bx]
    mov ax, es
    call hex4
    mov al, ':'
    call putc
    mov ax, bx
    call hex4
    mov al, ' '
    call putc
    mov cx, 16
.b:
    mov al, [es:bx]
    call hex2
    inc bx
    loop .b
    pop es
    pop si
    jmp .k
.d:
    ret

; --- 7. option ROMs --------------------------------------------------------
romscan:
    push es
    mov dx, 0xC000
.r:
    mov es, dx
    cmp word [es:0], 0xAA55
    jne .n
    call crlf
    mov ax, dx
    call hex4
    mov si, s_rsz
    call puts
    mov al, [es:2]
    xor ah, ah
    shr ax, 1                       ; 512-byte blocks -> KB
    call dec5
    mov si, s_kb
    call puts
    call romname
    mov al, [es:2]                  ; skip the ROM's own length, in 2KB steps
    xor ah, ah
    add ax, 3
    mov cl, 2
    shr ax, cl
    or ax, ax
    jnz .sk
    inc ax
.sk:
    mov cl, 7
    shl ax, cl
    add dx, ax
    jmp .c
.n:
    add dx, 0x0080
.c:
    cmp dx, 0xF800
    jb .r
    pop es
    ret

; romname: the first run of >= 6 printable bytes in ES:0006..ES:0200
romname:
    mov bx, 6
.s:
    cmp bx, 0x0200
    jae .no
    xor cx, cx
    mov di, bx
.l:
    mov al, [es:di]
    cmp al, 0x20
    jb .e
    cmp al, 0x7E
    ja .e
    inc cx
    inc di
    cmp cx, 48
    jb .l
.e:
    cmp cx, 6
    jae .p
    inc di
    mov bx, di
    jmp .s
.p:
    mov al, '"'
    call putc
.q:
    mov al, [es:bx]
    call putc
    inc bx
    loop .q
    mov al, '"'
    call putc
.no:
    ret

; --- 8. the clock ----------------------------------------------------------
; 0040:006C has to MOVE on its own.  ~65536 x 3 loop laps is several seconds
; on a 4.77MHz 8088, far longer than one 55ms tick, so "did not move" is a
; dead IRQ 0 (or IF clear, or the PIC masking it), not a slow machine.
tickchk:
    push es
    xor ax, ax
    mov es, ax
    mov si, s_ifnow
    call puts
    pushf
    pop ax
    call hex4
    mov bx, [es:0x046C]
    mov dx, 3
    xor cx, cx
.w:
    cmp bx, [es:0x046C]
    jne .moved
    loop .w
    dec dx
    jnz .w
    mov si, s_tdead
    call puts
    inc byte [nfail]
    sti                             ; try again with IF set - is it IF, or
    mov dx, 3                       ; the timer itself?
    xor cx, cx
.w2:
    cmp bx, [es:0x046C]
    jne .moved2
    loop .w2
    dec dx
    jnz .w2
    mov si, s_tdead2
    call puts
    pop es
    ret
.moved2:
    mov si, s_tmoved2
    call puts
    pop es
    ret
.moved:
    mov si, s_tok
    call puts
    mov ax, 3
    sub ax, dx
    call hex4
    mov al, ':'
    call putc
    mov ax, cx
    neg ax
    call hex4
    pop es
    ret

; --- 37..49. EMS -----------------------------------------------------------
emsprobe:
    xor ax, ax
    mov es, ax
    les bx, [es:0x67 * 4]
    mov ax, es
    call hex4
    mov al, ':'
    call putc
    mov ax, bx
    call hex4
    mov ax, es
    or ax, bx
    jnz .nn
    push cs
    pop es
    mov si, s_emsnull
    jmp puts
.nn:
    mov si, s_emsname
    call puts
    mov bx, 10                      ; the device header's name, at seg:000A
    mov cx, 8
.nm:
    mov al, [es:bx]
    call putc
    inc bx
    loop .nm
    mov al, '"'
    call putc
    push ds
    mov ax, es
    mov ds, ax                      ; DS:SI = the handler's segment:000A
    push cs
    pop es                          ; ES:DI = ours
    mov si, 10
    mov di, s_emm
    mov cx, 8
    repe cmpsb
    pop ds
    je .named
    mov si, s_emsnoname             ; a vector that is not an EMM: a program
    call puts                       ; checking the name would stop here too
    ret
.named:
    STEP 38, s_st38
    mov ax, 0x3D00                  ; the documented check (LIM 4.0 1.1)
    mov dx, s_emm0
    int 0x21
    call p_cf
    call p_ax
    jc .noopen
    mov [fh], ax
    STEP 39, s_st39
    mov ax, 0x4407                  ; IOCTL output status: FF = ready
    mov bx, [fh]
    int 0x21
    call p_cf
    call p_ax
    mov ah, 0x3E
    mov bx, [fh]
    int 0x21
.noopen:
    STEP 40, s_st40
    mov ah, 0x40
    int 0x67
    call p_ax
    STEP 41, s_st41
    mov ah, 0x46
    int 0x67
    call p_ax
    STEP 42, s_st42
    mov ah, 0x41
    int 0x67
    call p_ax
    call p_bx
    mov [emsframe], bx
    STEP 43, s_st43
    mov ah, 0x42
    int 0x67
    call p_ax
    call p_bx
    call p_dx
    STEP 44, s_st44
    mov ah, 0x4B
    int 0x67
    call p_ax
    call p_bx
    STEP 45, s_st45
    mov ah, 0x43
    mov bx, 1
    int 0x67
    call p_ax
    call p_dx
    or ah, ah
    jnz .noalloc
    mov [emsh], dx
    STEP 46, s_st46
    mov ax, 0x4400                  ; logical page 0 -> physical page 0
    xor bx, bx
    mov dx, [emsh]
    int 0x67
    call p_ax
    or ah, ah
    jnz .nomap
    STEP 47, s_st47
    push es
    mov es, [emsframe]
    mov word [es:0], 0x5AA5
    mov word [es:0x3FFE], 0xC33C
    mov ax, [es:0]
    mov bx, [es:0x3FFE]
    pop es
    call p_ax
    call p_bx
    cmp ax, 0x5AA5
    jne .bad
    cmp bx, 0xC33C
    je .nomap
.bad:
    mov si, s_emsbad
    call puts
    inc byte [nfail]
.nomap:
    STEP 48, s_st48
    mov ah, 0x45
    mov dx, [emsh]
    int 0x67
    call p_ax
.noalloc:
    ret

; --- 56. a key --------------------------------------------------------------
keywait:
    mov si, s_key
    call puts
    push es
    xor ax, ax
    mov es, ax
    mov bx, [es:0x046C]
    add bx, 182                     ; ten seconds of ticks
    mov dx, 6                       ; ...or six big laps if the clock is dead
    xor cx, cx
.w:
    push cx
    mov ah, 0x01
    int 0x16
    pop cx
    jnz .got
    mov ax, [es:0x046C]
    sub ax, bx
    jns .to
    loop .w
    dec dx
    jnz .w
.to:
    pop es
    mov si, s_keyto
    jmp puts
.got:
    pop es
    mov ah, 0x00
    int 0x16
    mov si, s_keygot
    call puts
    jmp hex4

; --- 57. the report -------------------------------------------------------
writelog:
    mov byte [s_fn + 5], '1'
.try:
    mov ax, 0x3D00                  ; does PROBEn.TXT exist?
    mov dx, s_fn
    int 0x21
    jc .free
    mov bx, ax
    mov ah, 0x3E
    int 0x21
    inc byte [s_fn + 5]
    cmp byte [s_fn + 5], '9'
    jbe .try
    mov byte [s_fn + 5], '9'        ; nine runs: overwrite the last
.free:
    mov si, s_fn
    call puts
    mov si, s_summ
    call puts
    mov al, [nfail]
    call hex2
    call crlf
    mov ah, 0x3C
    xor cx, cx
    mov dx, s_fn
    int 0x21
    jc .err
    mov bx, ax
    mov ah, 0x40
    mov cx, [logp]
    sub cx, logbuf
    mov dx, logbuf
    int 0x21
    jc .err
    mov ah, 0x3E
    int 0x21
    jc .err
    mov si, s_wrote
    jmp puts
.err:
    mov si, s_werr
    call puts
    jmp hex4

; --- output: every character to the screen AND to the report --------------
putc:
    push ax
    push bx
    push dx
    mov bx, [logp]
    cmp bx, logbuf + LOGMAX
    jae .full
    mov [bx], al
    inc word [logp]
.full:
    cmp byte [quiet], 0
    jne .q
    mov dl, al
    mov ah, 0x02
    int 0x21
.q:
    pop dx
    pop bx
    pop ax
    ret

puts:
    push ax
.l:
    lodsb
    or al, al
    jz .d
    call putc
    jmp .l
.d:
    pop ax
    ret

putsq:                              ; a string out of a buffer, quoted
    push ax
    mov al, ' '
    call putc
    mov al, '"'
    call putc
    mov cx, 64
.l:
    lodsb
    or al, al
    jz .d
    cmp al, 0x20
    jb .d
    call putc
    loop .l
.d:
    mov al, '"'
    call putc
    pop ax
    ret

crlf:
    push ax
    mov al, 13
    call putc
    mov al, 10
    call putc
    pop ax
    ret

hexch:
    and al, 0x0F
    add al, '0'
    cmp al, '9'
    jbe .d
    add al, 7
.d:
    ret

hex2:
    push ax
    push cx
    push ax
    mov cl, 4
    shr al, cl
    call hexch
    call putc
    pop ax
    call hexch
    call putc
    pop cx
    pop ax
    ret

hex4:
    push ax
    xchg al, ah
    call hex2
    xchg al, ah
    call hex2
    pop ax
    ret

dec2:
    push ax
    xor ah, ah
    mov bl, 10
    div bl
    add ax, 0x3030
    push ax
    call putc
    pop ax
    mov al, ah
    call putc
    pop ax
    ret

dec5:                               ; AX, unsigned, no leading zeros
    push ax
    push bx
    push cx
    push dx
    xor cx, cx
    mov bx, 10
.d:
    xor dx, dx
    div bx
    push dx
    inc cx
    or ax, ax
    jnz .d
.p:
    pop ax
    add al, '0'
    call putc
    loop .p
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; =============================================================================
s_head  db 13, 10, 'FRZPROBE 1 - os8088 field probe (FIELD-NOTES 74)', 13, 10
        db 'Every step is printed BEFORE it runs. If the machine stops,', 13, 10
        db 'photograph the screen: the last [nn] line is where it stopped.', 0
s_dots  db ' ... ', 0
s_st1   db 'black box at 0000:04F0', 0
s_nobox db ' (no os8088 diag box)', 0
s_box   db ' (os8088 DIAG BOX - a diagnostic os8088 ran here)', 0
s_boxseen db ' (os8088 DIAG BOX - already shown at an os8088 boot)', 0
s_st2   db 'registers at entry', 0
s_rega  db 13, 10, ' ', 0
s_ifon  db ' IF=1 (interrupts on)', 0
s_ifoff db ' IF=0 !! INTERRUPTS WERE OFF AT ENTRY', 0
s_dfon  db ' DF=1 !!', 0
s_dfoff db ' DF=0', 0
s_st3   db 'machine', 0
s_bdate db 13, 10, ' BIOS date ', 0
s_model db ' model ', 0
s_mem   db ' memKB ', 0
s_equip db ' equip ', 0
s_vmode db 13, 10, ' vmode ', 0
s_crtc  db ' crtc ', 0
s_kflag db ' kflag ', 0
s_kbuf  db ' kbuf h/t/s/e ', 0
s_com   db 13, 10, ' COM1/2 ', 0
s_lpt   db ' LPT1 ', 0
s_tick  db ' ticks ', 0
s_pic   db 13, 10, ' PIC mask ', 0
s_irr   db ' IRR ', 0
s_isr   db ' ISR ', 0
s_isrbad db ' !! AN IRQ IS STILL IN SERVICE', 0
s_st4   db 'PSP and environment', 0
s_psp   db 13, 10, ' PSP ', 0
s_top   db ' top ', 0
s_envs  db ' env ', 0
s_par   db ' parent ', 0
s_tail  db ' tail "', 0
s_st5   db 'interrupt vectors 00-FF', 0
s_rponly db '(into the report file only) ', 0
quiet   db 0
s_st6   db 'key vectors: first 16 bytes of each handler', 0
s_st7   db 'option ROMs C000-F7FF', 0
s_rsz   db ' ROM ', 0
s_kb    db 'KB ', 0
s_st8   db 'is the timer ticking?', 0
s_ifnow db 'flags ', 0
s_tdead db ' !! 0040:006C DID NOT MOVE with IF as found', 0
s_tdead2 db ' and NOT with IF=1 either: IRQ0 is dead', 0
s_tmoved2 db ' - but it moves with IF=1: interrupts were OFF', 0
s_tok   db ' ok, moved after laps:count ', 0
s_st9   db 'INT 10h AH=0Fh video mode', 0
s_st10  db 'INT 10h AH=03h cursor', 0
s_st11  db 'INT 11h equipment', 0
s_st12  db 'INT 12h memory size', 0
s_st13  db 'INT 16h AH=01h key waiting?', 0
s_zf1   db ' (none)', 0
s_zf0   db ' (a key is waiting)', 0
s_st14  db 'INT 16h AH=02h shift state', 0
s_st15  db 'INT 1Ah AH=00h clock', 0
s_st16  db 'INT 13h AH=08h DL=00h floppy params', 0
s_st17  db 'INT 13h AH=08h DL=80h hard disk params', 0
s_st18  db 'INT 15h AH=C0h system config', 0
s_st19  db 'INT 15h AH=88h extended memory', 0
s_st20  db 'INT 21h AH=30h DOS version', 0
s_st21  db 'INT 21h AH=19h current drive', 0
s_st22  db 'INT 21h AH=47h current directory', 0
s_st23  db 'INT 21h AX=3300h Ctrl-Break', 0
s_st24  db 'INT 21h AX=3521h get vector 21h', 0
s_st25  db 'INT 21h AH=38h country', 0
s_st26  db 'INT 21h AH=2Ah date', 0
s_st27  db 'INT 21h AH=2Ch time', 0
s_st28  db 'INT 21h AH=62h PSP', 0
s_st29  db 'INT 21h AX=4400h IOCTL handle 0', 0
s_st30  db 'INT 21h AX=4400h IOCTL handle 1', 0
s_st31  db 'INT 21h AH=48h BX=FFFF largest block', 0
s_st32  db 'INT 21h AH=4Ah shrink to 64KB', 0
s_st33  db 'INT 21h AH=48h/49h 4KB alloc+free', 0
s_st34  db 'INT 21h AH=36h free space', 0
s_st35  db 'INT 21h AH=4Eh find *.*', 0
s_st36  db 'INT 21h open/read/seek/close FRZPROBE.COM', 0
s_st37  db 'EMS: INT 67h vector', 0
s_st38  db 'EMS: open device EMMXXXX0', 0
s_st39  db 'EMS: IOCTL 4407h', 0
s_st40  db 'EMS: INT 67h AH=40h status', 0
s_st41  db 'EMS: INT 67h AH=46h version', 0
s_st42  db 'EMS: INT 67h AH=41h page frame', 0
s_st43  db 'EMS: INT 67h AH=42h pages', 0
s_st44  db 'EMS: INT 67h AH=4Bh handles', 0
s_st45  db 'EMS: INT 67h AH=43h allocate 1 page', 0
s_st46  db 'EMS: INT 67h AH=44h map page 0', 0
s_st47  db 'EMS: write+read the page frame', 0
s_st48  db 'EMS: INT 67h AH=45h free', 0
s_emsnull db ' no EMS (vector is null)', 0
s_emsname db ' name "', 0
s_emsnoname db ' - not an EMM, no calls made', 0
s_emsbad db ' !! PAGE FRAME DID NOT HOLD THE PATTERN', 0
s_emm   db 'EMMXXXX0'
s_emm0  db 'EMMXXXX0', 0
s_st50  db 'INT 2Fh AX=1600h Windows?', 0
s_st51  db 'INT 2Fh AX=4300h XMS?', 0
s_st52  db 'INT 33h AX=0000h mouse reset', 0
s_st53  db 'INT 33h AX=0003h mouse position', 0
s_st54  db 'INT 33h AX=0002h hide cursor', 0
s_st55  db 'PIC after the calls', 0
s_st56  db 'keyboard through INT 16h', 0
s_key   db 'press a key within 10 seconds', 0
s_keyto db ' - no key (timed out)', 0
s_keygot db ' - got key ', 0
s_st57  db 'writing the report ', 0
s_summ  db ' - warnings: ', 0
s_wrote db 'written.', 0
s_werr  db '!! could not write the report, AX=', 0
s_st58  db 'finished', 0
s_done  db 13, 10, 'DONE. Press a key.', 13, 10, 0
s_null  db ' !! VECTOR IS 0000:0000 - NOT CALLED', 0
s_ax    db ' AX=', 0
s_bx    db ' BX=', 0
s_cx    db ' CX=', 0
s_dx    db ' DX=', 0
s_cf0   db ' ok', 0
s_cf1   db ' CF=1', 0
s_star  db '*.*', 0
s_me    db 'FRZPROBE.COM', 0
s_fn    db 'PROBE1.TXT', 0

r_ax db 'AX=', 0
r_bx db 'BX=', 0
r_cx db 'CX=', 0
r_dx db 'DX=', 0
r_si db 'SI=', 0
r_di db 'DI=', 0
r_bp db 'BP=', 0
r_sp db 'SP=', 0
r_ds db 'DS=', 0
r_es db 'ES=', 0
r_ss db 'SS=', 0
r_cs db 'CS=', 0
r_fl db 'FL=', 0
regtab  dw r_ax, e_ax, r_bx, e_bx, r_cx, e_cx, r_dx, e_dx, r_si, e_si
        dw r_di, e_di, r_bp, e_bp, r_sp, e_sp, r_ds, e_ds, r_es, e_es
        dw r_ss, e_ss, r_cs, e_cs, r_fl, e_fl, 0

keyvecs db 0x08, 0x09, 0x10, 0x13, 0x15, 0x16, 0x19, 0x1C, 0x20, 0x21
        db 0x28, 0x2F, 0x33, 0x40, 0x67, 0xFF

align 2
e_ax dw 0
e_bx dw 0
e_cx dw 0
e_dx dw 0
e_si dw 0
e_di dw 0
e_bp dw 0
e_sp dw 0
e_ds dw 0
e_es dw 0
e_ss dw 0
e_cs dw 0
e_fl dw 0
vseg dw 0
logp dw 0
fh   dw 0
emsh dw 0
emsframe dw 0
curstep db 0
nfail db 0

scratch times 128 db 0
dta     times 64 db 0
logbuf:                             ; the report, up to LOGMAX bytes - the
                                    ; .COM's own segment holds it
