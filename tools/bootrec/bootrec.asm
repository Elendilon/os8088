; =============================================================================
; tools/bootrec/bootrec.asm - the FREEZE RECORDER (SPEC.md 127.6)
;
; A freeze, in the boot or in the OS, on a machine we do not have, reported by
; a user with no debugger and a camera. This is loaded BEFORE the disk's own
; boot sector and watches the SHIPPED kernel, unmodified on the disk:
;
;   1. a page of hardware tests, before a byte of os8088 is read;
;   2. a menu of variants, each a few bytes patched in RAM at the handoff;
;   3. a one-shot INT 3 on every label of the boot code and, once the desktop
;      runs, on the resident kernel's routines again and again: the last ones
;      reached are DRAWN, on a 1bpp screen, even with interrupts off;
;   4. int 13h logged with its result, every other BIOS service marked in/out;
;   5. IRQ0 sampled in front of the kernel's own handler: CS:IP, registers;
;   6. no progress for STALL_S seconds, a CPU fault, or both Shifts + Ctrl:
;      the machine is taken over and the report is paged on a text screen,
;      then written to BOOTLOG.TXT on the disk.
;
; tools/os88bootrec.py wraps a system image with it, appends the tables (the
; labels, the patches, the kernel's checksums) out of the kernel's own map, and
; decodes a report's numbers back into names.
;
; CS = DS = the recorder's segment, at the top of conventional memory. Its own
; stack; IF = 0 whenever SS is its own, except in the takeover.
; =============================================================================
cpu 8086
bits 16
org 0

%ifndef MON_KB
%define MON_KB 56
%endif
BSS         equ 0x8000          ; the image and its tables end under here
MON_TOP     equ MON_KB * 1024

STALL_S     equ 30              ; seconds without a sign of life in the boot
LOOP_S      equ 180             ; ...or this long with BIOS calls but no label
DESK_S      equ 120             ; ...and after the desktop, no int 16h poll
NLAB        equ 35              ; labels kept
NDSK        equ 12              ; int 13h calls kept
NSMP        equ 28              ; CS:IP samples kept
NTRC        equ 14              ; steps kept by the slow trace
NEVT        equ 128             ; row 1's marks kept, a power of two
NPAGE       equ 4
NEVX        equ 512             ; interrupt edges kept whole, for the dump
NTEST       equ 14              ; the automatic session's tests (atab)
AL_HDR      equ 84              ; AUTOLOG.TXT's first sector: a heading this
AL_LN       equ 27              ; long, then a line this long a test
AL_DMP      equ 500             ; ...and how many dumps are written, a digit
NREP        equ 9               ; reports AUTOLOG.TXT has room for
DLOW        equ 224             ; a dump: this many sectors from 0000:0000,
PGSZ        equ 2000            ; 25 x 80 characters
KSEG        equ 0x0060
VTXT        equ 0xB800

    jmp near start
    align 4, db 0
; --- the header tools/os88bootrec.py fills in (offsets are its contract) -----
hdr:
h_magic:    db 'BREC'           ; 4
h_ntab:     dw 0                ; 8   labels in the table
h_tab:      dw 0                ; 10  -> 6 bytes each: seg, off, opcode, LF_*
h_npat:     dw 0                ; 12  patches
h_pat:      dw 0                ; 14  -> 14 bytes each: mask, seg, off, n,
                                ;        old[3], new[3]
h_nvar:     dw 0                ; 16
h_var:      dw 0                ; 18  -> 10 bytes each: seg, off, name[6]
h_nsum:     dw 0                ; 20  512-byte blocks of the kernel at 0060:0
h_sum:      dw 0                ; 22  -> a word sum each
h_boot:     dw 0                ; 24  -> the disk's own boot sector
h_bseg:     dw 0                ; 26  stage 2's segment...
h_bjmp:     dw 0                ; 28  ...and its `jmp 0060:0000`
h_vkind:    dw 0                ; 30  [vid_kind], in KSEG
h_desk:     dw 0                ; 32  the label index that means "desktop"
h_log:      dw 0                ; 34  -> BOOTLOG.TXT's sectors, an LBA each
            dw BSS              ; 36  the image and its tables end under it
h_name:     times 40 db 0       ; 38  what was wrapped, NUL-terminated
h_hlt:      dw 0                ; 78  the idle task's `hlt`, in KSEG
h_cold:     dw 0                ; 80  [api_coldseg], in KSEG
h_coldhome: dw 0                ; 82  ...and what the table says for it
h_cur:      dw 0                ; 84  [sch_cur]
h_lock:     dw 0                ; 86  [sch_lock]
h_gfx:      dw 0                ; 88  [gfx_lock_flag]
h_fsx:      dw 0                ; 90  [fsx_task]: a program that took the screen
h_stamp:    dd 0                ; 92  ...and this disk's own number (brboot.asm)
h_desks:    dw DESK_S * 18      ; 96  DESK_S, in ticks (wrap --desk-secs)
h_auto:     dw 0                ; 98  1 = this disk carries the three files of
h_alog:     dw 0                ; 100 the automatic session: AUTOLOG.TXT's first
h_dump:     dw 0, 0             ; 102 sector, DUMP1.BIN's and DUMP2.BIN's
h_ash:      dw 0                ; 106 TEST ONLY: every test's length, >> this
LF_BOOT     equ 1               ; planted at the handoff, once
LF_ROLL     equ 2               ; planted again and again once ui_task runs

; =============================================================================
; Text: everything goes into an 80x25 character page at ES:DI = DS:page, and
; `flush` puts a page on the text screen
; =============================================================================
%macro AT 2                     ; row, column -> DI in the current page
    mov di, [pg]
    add di, (%1) * 80 + (%2)
%endmacro
%macro SAY 1+
    call saycs
    db %1, 0
%endmacro

saycs:                          ; print the string after the call
    push bp
    mov bp, sp
    push si
    push ax
    mov si, [ss:bp+2]
.n: lodsb
    or al, al
    jz .e
    stosb
    jmp short .n
.e: mov [ss:bp+2], si
    pop ax
    pop si
    pop bp
    ret

hex4:                           ; AX
    push ax
    mov al, ah
    call hex2
    pop ax
hex2:                           ; AL
    push ax
    push cx
    mov cl, 4
    shr al, cl
    call hex1
    pop cx
    pop ax
hex1:
    push ax
    and al, 0x0F
    add al, 0x90
    daa
    adc al, 0x40
    daa
    stosb
    pop ax
    ret

dec5:                           ; AX in decimal, no padding
    push ax
    push bx
    push cx
    push dx
    mov bx, 10
    xor cx, cx
.d: xor dx, dx
    div bx
    push dx
    inc cx
    or ax, ax
    jnz .d
.p: pop ax
    add al, '0'
    stosb
    loop .p
    pop dx
    pop cx
    pop bx
    pop ax
    ret

clrpage:                        ; AX = the page's offset: made current, blank
    mov [pg], ax
    mov di, ax
    mov cx, PGSZ / 2
    mov ax, '  '
    rep stosw
    ret

flush:                          ; the current page -> the text screen, and only
    push ax                     ; the cells that changed, each in a horizontal
    push bx                     ; retrace: a CGA snows on any other write, and
    push cx                     ; a photograph is the whole point of the screen
    push dx
    push si
    push di
    push es
    mov si, [pg]
    mov ax, 0x0040
    mov es, ax
    mov ax, VTXT
    cmp byte [es:0x49], 7
    jne .c
    mov ah, 0xB0
.c: mov es, ax
    xor di, di                  ; the cell, in bytes
    mov bx, shad
    mov cx, PGSZ
.l: lodsb
    cmp al, [bx]
    je .s
    mov [bx], al
    mov ah, 0x07
    push cx
    push ax
    mov cx, 200                 ; (bounded: a card with no 3DAh still draws)
    mov dx, 0x3DA
    cli
.w1: in al, dx
    test al, 1
    loopnz .w1
    mov cx, 200
.w0: in al, dx
    test al, 1
    loopz .w0
    pop ax
    stosw
    sti
    pop cx
    jmp short .n
.s: inc di
    inc di
.n: inc bx
    loop .l
    pop es
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret

textmode:                       ; an 80-column text screen, no cursor. A
    int 0x11                    ; monochrome card keeps mode 7
    and al, 0x30
    cmp al, 0x30
    mov ax, 0x0003
    jne .m
    mov al, 7
.m: int 0x10
    mov ah, 1
    mov cx, 0x2000
    int 0x10
    cld
    mov di, shad                ; the mode set blanked it
    mov cx, PGSZ / 2
    mov ax, '  '
    rep stosw
    ret

; =============================================================================
; Entry: from brboot.asm, DL = the drive, IF = 1
; =============================================================================
start:
    cli
    mov ax, cs
    mov ds, ax
    mov es, ax
    mov ss, ax
    mov sp, MON_TOP
    sti
    cld
    mov di, BSS                 ; the bss is ours to clear
    mov cx, (bss_end - BSS + 1) / 2
    xor ax, ax
    rep stosw
    mov [drive], dl
    push ds                     ; what a restart of the automatic session puts
    mov ax, 0x0040              ; back: the BIOS's data as the ROM left it
    mov ds, ax
    xor si, si
    mov di, bda
    mov cx, 128
    rep movsw
    pop ds
    add word [bda+0x13], MON_KB ; (brboot.asm took it)
    in al, 0x21
    mov [imr0], al
    call textmode
    mov ax, page0
    call clrpage
    call hwtests
    call autochk                ; an automatic session under way goes on
    jnc .go
    call menu
.go:
    call install

    ; --- the disk's own boot sector, where the BIOS would have put it --------
    xor ax, ax
    mov es, ax
    mov si, [h_boot]
    mov di, 0x7C00
    mov cx, 256
    rep movsw
    mov dl, [drive]
    cli
    mov ds, ax
    mov ss, ax
    mov sp, 0x7C00
    sti
    jmp 0x0000:0x7C00

; =============================================================================
; The hardware page. Each line is flushed BEFORE the thing it asks, so a test
; that stops the machine is the last line on the screen.
; =============================================================================
%macro ROMCALL 2                ; the result of a BIOS call: CF, AX BX CX DX
    call flush
    mov ax, %2
    call romcall
%endmacro

romcall:                        ; AX, DX in; prints 'c AX BX CX DX'
    push bp
    push di
    push es
    mov bx, 0xBBBB              ; known values, not junk
    stc
    mov cx, 0xCCCC
    call [romvec]
    pop es
    pop di
    pop bp
    push ax
    mov al, '0'
    adc al, 0
    stosb
    mov al, ' '
    stosb
    pop ax
    call hex4
    mov al, ' '
    stosb
    mov ax, bx
    call hex4
    mov al, ' '
    stosb
    mov ax, cx
    call hex4
    mov al, ' '
    stosb
    mov ax, dx
    call hex4
    sti
    cld
    ret
do13: int 0x13
    ret
do15: int 0x15
    ret
do1a: int 0x1A
    ret

ticksnow:                       ; AX = the BIOS tick's low word
    push es
    xor ax, ax
    mov es, ax
    mov ax, [es:0x046C]
    pop es
    ret

%macro PORT 2                   ; label, port
    SAY %1
    mov dx, %2
    in al, dx
    call hex2
%endmacro

hwtests:
    AT 0, 0
    SAY 'os8088 BOOT RECORDER - HARDWARE PAGE.  PLEASE PHOTOGRAPH THIS SCREEN.'
    AT 1, 0
    mov si, h_name
.nm: lodsb
    or al, al
    jz .nmd
    stosb
    jmp short .nm
.nmd:
    ; --- the CPU, the ROM ----------------------------------------------------
    AT 2, 0
    SAY 'CPU '
    pushf
    pop ax
    and ax, 0x0FFF
    push ax
    popf
    pushf
    pop ax
    and ax, 0xF000
    cmp ax, 0xF000
    mov al, '0'
    je .cpu
    mov ax, 0xF000
    push ax
    popf
    pushf
    pop ax
    and ax, 0xF000
    mov al, '2'
    jz .cpu
    mov al, '3'
.cpu:
    stosb
    SAY '86  ROM date '
    push ds
    mov ax, 0xF000
    mov ds, ax
    mov si, 0xFFF5
    mov cx, 8
    rep movsb
    pop ds
    SAY ' model '
    push es
    mov ax, 0xF000
    mov es, ax
    mov al, [es:0xFFFE]
    pop es
    call hex2
    SAY '  int11 '
    int 0x11
    call hex4
    SAY ' int12 '
    int 0x12
    call dec5
    SAY '+', '0' + MON_KB / 10, '0' + MON_KB % 10, 'K  drive '
    mov al, [drive]
    call hex2

    ; --- option ROMs ---------------------------------------------------------
    AT 3, 0
    SAY 'ROMs'
    mov bx, 0xC000
    mov cx, 8
.rom:
    push ds
    mov ds, bx
    cmp word [0], 0xAA55
    mov al, [2]
    pop ds
    jne .romn
    push ax
    mov al, ' '
    stosb
    mov ax, bx
    call hex4
    mov al, ':'
    stosb
    pop ax
    call hex2
    dec cx
    jz .romd
.romn:
    add bx, 0x0080
    cmp bx, 0xF600
    jb .rom
.romd:

    ; --- ports, read only ----------------------------------------------------
    AT 4, 0
    SAY 'ports'
    PORT ' 20=', 0x20
    PORT ' 21=', 0x21
    PORT ' A1=', 0xA1
    PORT ' 60=', 0x60
    PORT ' 61=', 0x61
    PORT ' 62=', 0x62
    PORT ' 64=', 0x64
    PORT ' 71=', 0x71
    PORT ' 92=', 0x92
    PORT ' 3F2=', 0x3F2
    PORT ' 3F4=', 0x3F4

    ; --- the ROM's answers to what the kernel asks ---------------------------
    mov word [romvec], do15
    AT 5, 0
    SAY 'int15 C0: '
    ROMCALL 15, 0xC000
    AT 5, 40
    SAY 'int15 88: '
    ROMCALL 15, 0x8800
    mov word [romvec], do1a
    AT 6, 0
    SAY 'int1A 02: '
    ROMCALL 1A, 0x0200
    mov word [romvec], do13
    ; a PicoMEM counts its reads of port 2A3h, and the kernel asks its BIOS
    ; two questions in the phase the splash calls 'Looking for Drives'
    ; (disk.inc's dsk_fdd_pmemu, drv_sniff's DSK_PMHD). Asked only of a
    ; machine whose port counts, as the kernel does
    AT 6, 40
    SAY '2A3:'
    mov dx, 0x2A3
    mov cx, 4
    in al, dx
    mov ah, al
    xor bx, bx
.ramp:
    mov al, ' '
    stosb
    in al, dx
    call hex2
    inc ah
    cmp al, ah
    je .rg
    inc bx
    mov ah, al
.rg:
    loop .ramp
    or bx, bx
    jz .pm
    SAY ' no PicoMEM'
    jmp .nopm
.pm:
    SAY ' PicoMEM'
    AT 15, 0
    SAY 'int13 6000: '
    mov dx, 0x1234
    ROMCALL 13, 0x6000
    AT 15, 40
    SAY 'int13 6003: '
    mov dx, 0x1234
    ROMCALL 13, 0x6003
.nopm:
                                ; rows 7-9: AH=08h and 15h for three units
    mov byte [tmp], 0
.unit:
    mov bl, [tmp]
    xor bh, bh
    mov al, [bx+units]
    mov [tmp+1], al
    mov ax, 80
    mul bx
    add ax, 7 * 80
    add ax, [pg]
    mov di, ax
    push di
    SAY 'int13 08 dl='
    mov al, [tmp+1]
    call hex2
    mov al, ' '
    stosb
    mov dl, [tmp+1]
    ROMCALL 13, 0x0800
    pop di
    add di, 40
    SAY 'int13 15 dl='
    mov al, [tmp+1]
    call hex2
    mov al, ' '
    stosb
    mov dl, [tmp+1]
    ROMCALL 13, 0x1500
    inc byte [tmp]
    cmp byte [tmp], 3
    jb .unit

    ; --- interrupts and time -------------------------------------------------
    AT 10, 0
    SAY 'LOOPs a tick '
    call flush
    call ticksnow
    mov bx, ax
.sync:
    call ticksnow
    cmp ax, bx
    je .sync
    mov bx, ax
    xor dx, dx                  ; DX = passes of 256 loops in one tick
.spd:
    mov cx, 256
    loop $
    inc dx
    call ticksnow
    cmp ax, bx
    je .spd
    mov ax, dx
    call dec5
    SAY '*256   HLT wakes: '
    call flush
    call ticksnow
    mov bx, ax
    mov cx, 5
.hlt:
    sti
    hlt
    loop .hlt
    call ticksnow
    sub ax, bx
    SAY 'yes, 5 HLTs = '
    call dec5
    SAY ' ticks'

    ; the 8253 counting, and the 8259's idea of IRQ0
    AT 11, 0
    SAY 'PIT latches '
    mov cx, 6
.pit:
    push cx
    mov al, 0
    out 0x43, al
    in al, 0x40
    mov ah, al
    in al, 0x40
    xchg al, ah
    call hex4
    mov al, ' '
    stosb
    mov cx, 200
    loop $
    pop cx
    loop .pit
    SAY ' self-modifying code: '
    mov al, 0
    mov byte [cs:.smc+1], 0x5A
.smc:
    mov al, 0xA5                ; 5A = saw the write, A5 = ran the old byte
    mov byte [cs:.smc+1], 0xA5
    call hex2

    ; --- memory: every 64KB block written, then every block verified ---------
    AT 12, 0
    SAY 'memory 1000 up: '
    call flush
    mov bx, 0x1000
.mw:
    call memfill
    add bx, 0x1000
    call memlast
    jbe .mw
    mov bx, 0x1000
.mr:
    call memtest                ; CX = words wrong
    or cx, cx
    jz .mg
    mov ax, bx
    call hex4
    SAY ' BAD:'
    mov ax, cx
    call hex4
    mov al, ' '
    stosb
    jmp short .mn
.mg:
    SAY 'ok '
.mn:
    add bx, 0x1000
    call memlast
    jbe .mr

    call disktests
    call flush
    ret
units: db 0, 1, 0x80

memlast:                        ; CF/ZF of BX against the last whole block
    push ax
    mov ax, cs
    sub ax, 0x1000
    cmp bx, ax
    pop ax
    ret
memfill:                        ; a word in every 16 bytes: its own paragraph
    push di
    push es
    mov es, bx
    xor di, di
    mov ax, bx
    mov cx, 4096
.l: mov [es:di], ax
    add di, 16
    inc ax
    loop .l
    pop es
    pop di
    ret
memtest:
    push es
    push dx
    push si
    mov es, bx
    xor si, si
    mov ax, bx
    mov cx, 4096
    xor dx, dx
.l: cmp [es:si], ax
    je .g
    inc dx
.g: add si, 16
    inc ax
    loop .l
    mov cx, dx
    pop si
    pop dx
    pop es
    ret

; --- the disk, and the cache over DMA ----------------------------------------
; A CPU card with a cache of its own must notice the 8237 writing memory
; behind it. Buffer A is read, summed (so it is IN the cache), read again with
; ANOTHER track, and compared with buffer B, which the CPU has never touched.
; Our own copy of the diskette table, EOT = this disk's, as stage 1 makes it.
BUFA equ 0x1000                 ; 16KB apart: the same lines of any small
BUFB equ 0x1400                 ; direct-mapped cache, and all under 128KB
BUFC equ 0x1800
rdtrk:                          ; CH = cylinder, DH = head, AL = sectors,
    push es                     ; ES:0 <- BX; out CF, AH; [rdt] = ticks
    mov es, bx
    mov [rda], ax
    call ticksnow
    mov [rdt], ax
    mov ax, [rda]
    xor bx, bx
    mov cl, 1
    mov dl, [drive]
    mov ah, 2
    int 0x13
    mov [rda], ax
    pushf
    call ticksnow
    sub ax, [rdt]
    mov [rdt], ax
    mov ax, [rda]
    popf
    pop es
    sti
    cld
    ret
rdsay:                          ; 'AX tN ' or 'ERR AX '
    jnc .o
    SAY 'ERR '
.o: call hex4
    SAY ' t'
    mov ax, [rdt]
    call dec5
    mov al, ' '
    stosb
    ret
cmpbuf:                         ; segments SI, BX; CX words -> AX = differing
    push ds
    push es
    push di
    push dx
    mov ds, si
    mov es, bx
    xor si, si
    xor di, di
    xor dx, dx
.l: cmpsw
    je .s
    inc dx
.s: loop .l
    mov ax, dx
    pop dx
    pop di
    pop es
    pop ds
    ret
touch:                          ; read CX words of segment BX with the CPU
    push ds
    push si
    push ax
    mov ds, bx
    xor si, si
    rep lodsw
    pop ax
    pop si
    pop ds
    ret

disktests:
    AT 13, 0
    int 0x12
    cmp ax, 112
    jae .room
    SAY 'disk tests skipped: too little memory'
    ret
.room:
    push ds                     ; the diskette table, EOT patched
    push es
    push di
    xor ax, ax
    mov es, ax
    mov ax, [es:0x78]
    mov [dpt], ax
    mov ax, [es:0x7A]
    mov [dpt+2], ax
    lds si, [es:0x78]
    mov di, 0x0580
    mov cx, 11
    rep movsb
    pop di
    pop es
    pop ds
    push es
    xor ax, ax
    mov es, ax
    mov bx, [h_boot]
    mov al, [bx+24]             ; sectors a track, from the disk's own BPB
    mov [spt], al
    mov [es:0x0584], al
    mov word [es:0x78], 0x0580
    mov word [es:0x7A], 0
    pop es

    SAY 'disk: track 0 -> A '
    call flush
    mov bx, BUFA
    mov ch, 0
    mov dh, 0
    mov al, [spt]
    call rdtrk
    call rdsay
    mov bx, BUFA                ; into the cache
    call trkwords
    call touch
    SAY ' track 1 -> A '
    call flush
    mov bx, BUFA
    mov ch, 1
    mov dh, 0
    mov al, [spt]
    call rdtrk
    call rdsay
    SAY ' track 1 -> B '
    call flush
    mov bx, BUFB
    mov ch, 1
    mov dh, 0
    mov al, [spt]
    call rdtrk
    call rdsay
    AT 14, 0
    SAY 'CACHE/DMA words of A that are stale: '
    mov si, BUFA
    mov bx, BUFB
    call trkwords
    call cmpbuf
    call hex4
    or ax, ax
    jnz .bad
    SAY ' (good)'
    jmp short .one
.bad:
    SAY ' **** BAD ****'
.one:
    ; one sector at a time against the whole track
    AT 14, 52
    SAY 'by sector: '
    call flush
    mov byte [tmp], 1
.sec:
    push es
    mov ax, BUFC
    mov es, ax
    mov cl, [tmp]
    mov ch, 1
    mov dh, 0
    mov dl, [drive]
    mov bh, cl
    dec bh
    shl bh, 1
    xor bl, bl
    mov ax, 0x0201
    int 0x13
    pop es
    sti
    cld
    inc byte [tmp]
    mov al, [tmp]
    cmp al, [spt]
    jbe .sec
    mov si, BUFC
    mov bx, BUFB
    call trkwords
    call cmpbuf
    call hex4
    SAY ' differ'
    push es                     ; the ROM's table back: the disk's own boot
    xor ax, ax                  ; sector makes its own copy
    mov es, ax
    mov ax, [dpt]
    mov [es:0x78], ax
    mov ax, [dpt+2]
    mov [es:0x7A], ax
    pop es
    ret
trkwords:
    mov ch, [spt]
    xor cl, cl
    ret

; =============================================================================
; The menu
; =============================================================================
menu:
    AT 16, 0
    SAY '1  NORMAL - start with this one'
    AT 17, 0
    SAY '2  treat the CPU as an 8088'
    AT 18, 0
    SAY '3  never use HLT'
    AT 19, 0
    SAY '4  keep IRQ 3 switched off'
    AT 16, 40
    SAY '5  no sound/disk drivers by default'
    AT 17, 40
    SAY '6  flush the CPU cache after disk reads'
    AT 18, 40
    SAY '7  skip the drive B: test'
    AT 19, 40
    SAY '8  all of 2 to 7 together'
    AT 20, 0
    SAY '9  SLOW TRACE: very slow, only if we ask for it'
    cmp byte [h_auto], 0
    je .drain
    AT 21, 0
    SAY 'A  AUTOMATIC: every test by itself, about 30 minutes. START WITH THIS'
.drain:                         ; nothing typed before the menu counts
    mov ah, 1
    int 0x16
    jz .drained
    xor ah, ah
    int 0x16
    jmp short .drain
.drained:
    AT 22, 0
    SAY 'PHOTOGRAPH THIS SCREEN, then press 1.   (1 starts by itself in      s)'
    cmp byte [h_auto], 0
    je .said
    AT 22, 0
    SAY 'Press A and leave it alone.             (A starts by itself in      s)'
.said:
    call flush
    call ticksnow
    mov [t0], ax
.w:
    call ticksnow
    sub ax, [t0]
    xor dx, dx
    mov bx, 18
    div bx
    mov bx, 90
    sub bx, ax
    jbe .one
    mov ax, bx
    AT 22, 63
    push ax
    mov ax, '  '
    stosw
    sub di, 2
    pop ax
    call dec5
    call flush
    mov ah, 1
    int 0x16
    jz .w
    xor ah, ah
    int 0x16
    cmp byte [h_auto], 0
    je .dig
    mov ah, al
    and ah, 0xDF
    cmp ah, 'A'
    je .auto
.dig:
    sub al, '1'
    cmp al, 8
    ja .w
    jmp short .got
.one:
    xor al, al
    cmp byte [h_auto], 0
    je .got
    cmp byte [adone], 0         ; finished: its results are not written over
    je .nd                      ; because nobody was there
    call ticksnow
    mov [t0], ax
    jmp .w
.nd:
    cmp byte [asess], 0
    je .auto
    call autorun                ; half done: on with it
    jmp short .ar
.auto:
    call autonew
.ar:
    jc .no
    ret
.no:
    jmp menu
.got:
    mov [var], al
    xor ah, ah
    mov bx, ax
    shl bx, 1
    mov ax, [bx+masks]
    mov [mask], ax
    AT 22, 0
    SAY 'VARIANT '
    mov al, [var]
    add al, '1'
    stosb
    SAY ' - starting os8088. If it stops, photograph it, wait 4 minutes.'
    call flush
    ret
; bit 0 tier, 1 hlt, 2 fdd probe, 3 sniff, 4 cache flush, 6 IRQ3 off, 7 trace
masks: dw 0, 0x01, 0x02, 0x40, 0x08, 0x10, 0x04, 0x5F, 0x80

%macro HOOK 3                   ; vector, handler, where the old one goes
    mov ax, [es:(%1)*4]
    mov [%3], ax
    mov ax, [es:(%1)*4+2]
    mov [%3+2], ax
    mov word [es:(%1)*4], %2
    mov [es:(%1)*4+2], cs
%endmacro

; =============================================================================
; THE AUTOMATIC SESSION (SPEC.md 127.6.1): every test there is, one after
; another, with nobody at the machine, each result on the disk before the next
;
; AUTOLOG.TXT's first sector is the state, one line a test, and is written
; BEFORE a test starts ('>') and after it ends. So a machine that hangs hard is
; switched off and on by the user, the disk boots, finds a test that started
; and never ended, calls it 'H' and goes on with the next. A test that ends in
; a fault, or os8088's time being up, writes its four pages to AUTOLOG.TXT,
; the first two faults in os8088 a memory dump each, and restarts the PC itself.
;
; Two kinds. BARE: os8088 is not loaded and the loop is ours, each change of
; its shape one step nearer to what the idle task and sch_isr do. OS: os8088,
; AUTO_S seconds of desktop, with one thing about the idle `hlt` changed.
; =============================================================================
BF_NOP  equ 0x01                ; a `nop` for the `hlt`: the control
BF_F16  equ 0x02                ; 291 ticks a second...
BF_F64  equ 0x04                ; ...or 1165, and not the 18.2
BF_M2   equ 0x08                ; the 8253 in mode 2, as os8088 has it
BF_OWN  equ 0x10                ; our int 08h: looks at the frame the CPU pushed
BF_CHN  equ 0x20                ; ...and calls the ROM's from a stack of its own
BF_LOW  equ 0x40                ; on os8088's stacks: the same words of memory
BF_TMR  equ 0x80                ; every line but the timer's masked
MF_TMR  equ 0x0100              ; [mask]: the same, round os8088's `hlt`
MF_CF   equ 0x0200              ; the CPU's cache flushed either side of it
MF_NOROM equ 0x0400             ; the ROM's int 08h never entered
AUTO_S  equ 120
LOWSEG  equ 0x0C79              ; kern_big's LOW_SEG, and where its idle task's
LOWSP   equ 0x084E              ; `hlt` and sch_isr's chain have SP
LOWCH   equ 0x07D6
atab:                           ; flags; ticks (bare, at the test's own rate),
    dw 0, 1638                  ; a  or 0 = os8088 with that [mask]
    dw BF_F16 | BF_M2, 17476    ; b
    dw BF_F64 | BF_M2 | BF_OWN, 58250 ; c
    dw BF_M2 | BF_OWN | BF_CHN | BF_LOW, 2184 ; d
    dw BF_F16 | BF_M2 | BF_OWN | BF_CHN | BF_LOW, 17476 ; e
    dw BF_F16 | BF_M2 | BF_OWN | BF_CHN | BF_LOW | BF_TMR, 17476 ; f
    dw BF_F16 | BF_M2 | BF_OWN | BF_CHN | BF_LOW | BF_NOP, 17476 ; g
    dw 0, 0                     ; h  os8088 as it is
    dw 0x01, 0                  ; i  the CPU as an 8088
    dw 0x40, 0                  ; j  IRQ3 masked
    dw MF_TMR, 0                ; k
    dw MF_NOROM, 0              ; l
    dw MF_CF, 0                 ; m
    dw 0, 0                     ; n  as h, with somebody on the arrow keys
%if ($ - atab) != NTEST * 4
%error "atab is not NTEST long"
%endif

autochk:                        ; CF = 0: a session goes on, start os8088 now
    cmp byte [h_auto], 0
    je .menu
    call stread
    jc .menu
    xor dx, dx                  ; DL = not run yet, DH = run or started
    mov bx, stbuf + AL_HDR + 2
    mov cx, NTEST
.l: cmp byte [bx], '.'
    jne .r
    inc dx
    jmp short .n
.r: inc dh
    cmp byte [bx], '>'          ; started, and the machine came back by itself
    jne .n                      ; or by its switch, with no report written
    mov byte [bx], 'H'
.n: add bx, AL_LN
    loop .l
    or dh, dh
    jz .menu                    ; never started
    mov byte [asess], 1
    push dx
    call stwrite
    pop dx
    or dl, dl
    jz .done
    AT 16, 0
    SAY 'AUTOMATIC TESTS: going on with the next one in 10 seconds.'
    AT 17, 0
    SAY 'Leave the PC alone. (A key now = the menu instead.)'
    call flush
    mov cx, 10 * 18
    call wkey
    jnz .menu
    jmp near autorun
.done:
    mov byte [adone], 1
    AT 15, 0
    SAY '** TESTS FINISHED. Send us AUTOLOG.TXT, DUMP1.BIN, DUMP2.BIN off this disk **'
    call flush
.menu:
    stc
    ret

wkey:                           ; CX ticks or a key: ZF = 0 a key (taken)
    call ticksnow
    mov [t0], ax
.w: mov ah, 1
    int 0x16
    jnz .k
    call ticksnow
    sub ax, [t0]
    cmp ax, cx
    jb .w
    xor ax, ax
    ret
.k: xor ah, ah
    int 0x16
    or ax, 1
    ret

autonew:                        ; a new session, from the menu. CF as autorun
    call stread
    jc .bad
    mov bx, stbuf + AL_HDR + 2
    mov cx, NTEST
.l: mov byte [bx], '.'
    mov byte [bx+AL_LN-5], '-'
    add bx, AL_LN
    loop .l
    mov byte [stbuf+AL_DMP], '0'
    call stwrite
    jnc autorun
.bad:
    call nowrite
    stc
    ret
nowrite:
    AT 23, 0
    SAY 'CANNOT WRITE TO THIS DISK. Take its write protection off. Any key = again'
    call flush
    mov cx, 60 * 18
    call wkey
    AT 23, 0
    mov cx, 40
    mov ax, '  '
    rep stosw
    ret

; autorun - the next test, and the one after it, until one is os8088's.
; CF = 0: start os8088. 1: the menu
autorun:
    mov bx, stbuf + AL_HDR + 2
    xor si, si                  ; SI = the test
.f: cmp byte [bx], '.'
    je .got
    add bx, AL_LN
    inc si
    cmp si, NTEST
    jb .f
    stc                         ; (only os8088's tests are last, and they end
    ret                         ; in a restart: autochk says it is finished)
.got:
    mov [atest], si
    mov [aline], bx
    mov byte [bx], '>'
.wr:
    call stwrite
    jnc .ok
    call nowrite
    jmp short .wr
.ok:
    mov ax, [atest]
    add al, 'a' - '1'           ; (everything that prints [var] adds the '1')
    mov [var], al
    mov byte [auto], 1
    mov ax, page0 + 16 * 80     ; over the menu: the hardware page stays up
    mov di, ax
    mov cx, 9 * 40
    mov ax, '  '
    rep stosw
    AT 16, 0
    SAY 'AUTOMATIC TEST '
    mov al, [var]
    add al, '1'
    stosb
    SAY ' of a to n. Leave the PC alone; it restarts by itself.'
    AT 17, 0
    SAY 'If NOTHING on the screen changes for 5 minutes, switch the PC off and on'
    AT 18, 0
    SAY 'with this disk in the drive, and it goes on with the next test.'
    call flush
    mov si, [atest]
    shl si, 1
    shl si, 1
    mov ax, [si+atab]
    mov dx, [si+atab+2]
    or dx, dx
    jz .os
    mov cl, [h_ash]
    shr dx, cl
    call bare
    call stread                 ; it ended: nothing was wrong
    jc .menu
    mov bx, [aline]
    mov byte [bx], 'P'
    mov ax, [htn+2]
    mov dx, [htn]
    call stval
    call stwrite
    jmp near autorun
.menu:
    stc
    ret
.os:
    mov [mask], ax
    mov ax, AUTO_S * 18
    mov cl, [h_ash]
    shr ax, cl
    mov [alim], ax
    cmp word [atest], NTEST - 1
    jne .go
    AT 20, 0
    SAY 'LAST TEST: when the desktop comes up, MOVE THE POINTER WITH THE ARROW KEYS'
    AT 21, 0
    SAY 'without stopping until the PC restarts by itself (2 minutes). A key = start'
    call flush
    mov ax, 0x0E07
    int 0x10
    mov cx, 60 * 18
    mov al, [h_ash]
    or al, al
    jz .lw
    mov cx, 18
.lw:
    call wkey
.go:
    clc
    ret

stval:                          ; AX:DX in hex into [aline]'s value
    mov di, [aline]
    add di, 2
    call hex4
    mov ax, dx
    jmp near hex4

; --- the state sector, and the disk -------------------------------------------
stread:
    mov ah, 2
    jmp short stio
stwrite:
    mov ah, 3
stio:
    push cs
    pop es
    mov bx, stbuf
    mov dx, [h_alog]
    mov al, 1
; secio - AH = 2 read / 3 write, AL sectors from LBA DX (one track's worth),
; ES:BX. CF = 1 it failed three times
secio:
    push si
    mov si, 3
.t: push ax
    push bx
    push dx
    push si
    push ax
    mov ax, dx
    mov si, [h_boot]
    xor dx, dx
    div word [si+24]
    inc dx
    mov cl, dl
    xor dx, dx
    div word [si+26]
    mov ch, al
    mov dh, dl
    mov dl, [drive]
    pop ax
    int 0x13
    sti
    cld
    pop si
    pop dx
    pop bx
    jnc .ok
    mov [werr], ah
    xor ah, ah
    push dx
    mov dl, [drive]
    int 0x13
    pop dx
    pop ax
    dec si
    jnz .t
    pop si
    stc
    ret
.ok:
    pop ax
    pop si
    clc
    ret

; wrrun - CX sectors at ES:0 to LBA DX, in runs that cross neither a track nor
; a 64KB page. ES must be 512-aligned. CF as secio
wrrun:
    jcxz .e
    push cx
    push dx
    mov ax, dx                  ; to the track's end
    xor dx, dx
    mov si, [h_boot]
    div word [si+24]
    mov ax, [si+24]
    sub ax, dx
    cmp ax, cx
    jbe .a
    mov ax, cx
.a: mov dx, es                  ; to the page's
    and dx, 0x0FFF
    neg dx
    add dx, 0x1000
    mov cl, 5
    shr dx, cl
    cmp ax, dx
    jbe .b
    mov ax, dx
.b: pop dx
    push ax
    mov ah, 3
    xor bx, bx
    call secio
    pop ax
    pop cx
    jc .e
    add dx, ax
    sub cx, ax
    push cx
    mov cl, 5
    shl ax, cl
    pop cx
    mov si, es
    add si, ax
    mov es, si
    jmp short wrrun
.e: ret

; autoend - a test ended in `snap`: its pages are built, the machine is ours
autoend:
    mov ax, page1
    mov [pg], ax
    AT 24, 0
    SAY 'SAVING TO THE DISK - leave it alone, the PC restarts by itself  '
    call flush
.again:
    call ismine
    jc .other
    call stread
    jnc .rd
.other:
    AT 24, 0
    SAY 'PUT THE TEST DISK BACK IN THE DRIVE, write protection off, press a key'
    call flush
    mov cx, 60 * 18
    call wkey
    jmp short .again
.rd:
    mov bx, [aline]
    mov al, 'X'
    cmp byte [why], WHY_TIME
    jne .x
    mov al, 'P'
.x: mov [bx], al
    mov ax, [htn+2]
    mov dx, [htn]
    cmp byte [bare_on], 0
    jne .v
    xor ax, ax                  ; os8088: ticks since the desktop came up, or
    mov dx, [mt]                ; FFFF0000 + ticks, in the boot
    sub dx, [deskt]
    cmp byte [desk], 0
    jne .v
    dec ax
.v: call stval
    add di, 5                   ; ' why='
    mov al, [why]
    call hex2
    xor cx, cx                  ; the next report nobody has
    mov si, stbuf + AL_HDR + 2
    mov dx, NTEST
.c: cmp byte [si+AL_LN-5], '-'
    je .cn
    inc cx
.cn:
    add si, AL_LN
    dec dx
    jnz .c
    push cx
    cmp cx, NREP
    jae .st
    add di, 5                   ; ' rep='
    mov al, cl
    add al, '1'
    stosb
.st:
    call stwrite
    pop cx
    jc .other
    cmp cx, NREP
    jae .dump
    ; --- the four pages ---------------------------------------------------
    mov ax, 16                  ; (8,000 bytes of text in sixteen sectors)
    mul cx
    inc ax
    add ax, [h_alog]
    mov [lba], ax
    call crlf
    mov si, page0
    mov cx, (PGSZ * NPAGE + 511) / 512
.sec:
    push cx
    push cs
    pop es
    mov di, bounce
    mov cx, 256
    rep movsw
    push si
    mov bx, bounce
    mov dx, [lba]
    mov ax, 0x0301
    call secio
    pop si
    inc word [lba]
    pop cx
    loop .sec
.dump:
    cmp byte [bare_on], 0
    jne .re
    cmp byte [why], WHY_TIME
    je .re
    mov bl, [stbuf+AL_DMP]
    sub bl, '0'
    cmp bl, 2
    jae .re
    inc byte [stbuf+AL_DMP]
    xor bh, bh
    shl bx, 1
    mov dx, [bx+h_dump]
    push ds                     ; whole tracks: the ROM's table, but with the
    push cs                     ; disk's own last sector in it (an XT's says 8)
    pop es
    xor ax, ax
    mov ds, ax
    lds si, [0x0078]
    mov di, dptb
    mov cx, 11
    rep movsb
    pop ds
    mov si, [h_boot]
    mov al, [si+24]
    mov [dptb+4], al
    xor ax, ax
    mov es, ax
    mov word [es:0x0078], dptb
    mov [es:0x007A], cs
    mov cx, DLOW
    call wrrun
    jc .re
    mov ax, cs                  ; ...and everything the recorder holds
    add ax, BSS / 16
    mov es, ax
    mov cx, (MON_TOP - BSS) / 512
    call wrrun
    call stwrite                ; (only now: a dump that is there)
.re:
    ; --- and round again, by int 19h: the vectors, the BIOS's data, the timer
    ; and the line masks as the ROM had them when it loaded us. Not FFFF:0000 -
    ; the XT's ROM can fail its own timer test (101, and it halts) when it is
    ; entered warm with the 8253 and the 8259 running
    call textmode
    cli
    xor ax, ax
    mov es, ax
    mov si, ivt
    xor di, di
    mov cx, 512
    rep movsw
    mov ax, 0x0040
    mov es, ax
    mov si, bda
    xor di, di
    mov cx, 128
    rep movsw
    mov al, 0x36
    out 0x43, al
    xor al, al
    out 0x40, al
    out 0x40, al
    mov al, [imr0]
    out 0x21, al
    mov ax, 0x0003              ; (the mode the data area says it is in)
    cmp byte [bda+0x49], 7
    jne .vm
    mov al, 7
.vm:
    sti
    int 0x10
    mov dl, [drive]
    int 0x19
    jmp $

crlf:                           ; a line end in the pages' last two columns
    mov cx, 25 * NPAGE
    mov di, page0 + 78
.l: mov word [di], 0x0A0D
    add di, 80
    loop .l
    ret

; =============================================================================
; bare - one of atab's tests without os8088. AX = BF_*, DX = ticks to run for.
; Comes back only if nothing was wrong; [htn] is how many wakes that was
;
; The stack above SP is filled before each `hlt` and every register loaded, and
; both are checked after it. IF = 0 but for the one instruction, so every
; interrupt lands on the thing being tested. With BF_OWN the handler also looks
; at the frame the CPU pushed, and with BF_CHN at SP and BX across the ROM.
; =============================================================================
HT_BP equ 0x5A01
bare:
    mov [bfl], al
    mov [htlim], dx
    mov cl, 6
    shr dx, cl
    inc dx
    mov [htstep], dx
    mov byte [bare_on], 1
    xor ax, ax
    mov [htn], ax
    mov [htn+2], ax
    mov [htl], ax
    mov [htnest], ax
    mov [htbusy], al
    mov [htin], al
    mov ax, labs                ; (a report walks the rings)
    mov [labp], ax
    mov word [dskp], dsk
    mov word [smpp], smp
    mov word [trp], trc
    mov ax, cs
    mov [htss], ax
    mov word [htt], MON_TOP - 1024 - 64
    test byte [bfl], BF_LOW
    jz .nl
    mov word [htss], LOWSEG
    mov word [htt], LOWSP
.nl:
    cli
    push es
    xor ax, ax
    mov es, ax
    push ds
    push es
    pop ds
    pop es
    xor si, si
    mov di, ivt
    mov cx, 512
    rep movsw
    push es
    pop ds
    mov es, ax
    mov [es:0x046C], ax         ; the ROM's own count is the test's clock
    mov [es:0x046E], ax
    HOOK 0x00, f00, old00
    HOOK 0x03, hs03, old03
    HOOK 0x06, f06, old06
    HOOK 0x07, f07, old07
    HOOK 0x0D, f0D, old0D
    test byte [bfl], BF_OWN
    jz .rom8
    HOOK 0x08, bt08, old08
.rom8:
    pop es
    in al, 0x21
    mov [htimr], al
    test byte [bfl], BF_TMR
    jz .im
    mov al, 0xFE
    out 0x21, al
.im:
    mov al, 0x36
    test byte [bfl], BF_M2
    jz .m3
    mov al, 0x34
.m3:
    out 0x43, al
    xor bl, bl                  ; the divisor's high byte: 0 = 65,536
    test byte [bfl], BF_F16
    jz .d1
    mov bl, 0x10
.d1:
    test byte [bfl], BF_F64
    jz .d2
    mov bl, 0x04
.d2:
    xor al, al
    out 0x40, al
    mov al, bl
    out 0x40, al
.round:
    mov cx, 16                  ; wakes between two looks at the clock
.wake:
    push cx
    mov es, [htss]              ; the words that must not change: ABOVE SP
    mov di, [htt]
    mov cx, 32
    mov ax, 0xA55A
.fill:
    stosw
    inc ax
    loop .fill
    push cs
    pop es
    mov [htsp], sp
    mov ss, [htss]
    mov sp, [htt]
    mov byte [htin], 1
    mov ax, 0x1111
    mov bx, 0x2222
    mov cx, 0x3333
    mov dx, 0x4444
    mov si, 0x5555
    mov di, 0x6666
    mov bp, HT_BP
    test byte [bfl], BF_NOP
    jnz .nop
    stc
    sti
    hlt
.hltd:
    cli
    jmp short .back
.nop:
    stc
    sti
    nop
.nopd:
    cli
.back:
    jnc .bad
    cmp sp, [cs:htt]
    jne .bad
    cmp ax, 0x1111
    jne .bad
    cmp bx, 0x2222
    jne .bad
    cmp cx, 0x3333
    jne .bad
    cmp dx, 0x4444
    jne .bad
    cmp si, 0x5555
    jne .bad
    cmp di, 0x6666
    jne .bad
    cmp bp, HT_BP
    jne .bad
    mov ax, ds
    mov bx, cs
    cmp ax, bx
    jne .bad
    mov ax, es
    cmp ax, bx
    jne .bad
    mov ax, ss
    cmp ax, [htss]
    jne .bad
    mov ax, cs
    mov ss, ax
    mov sp, [htsp]
    mov byte [htin], 0
    mov es, [htss]
    mov di, [htt]
    mov cx, 32
    mov ax, 0xA55A
.chk:
    scasw
    jne .badm
    inc ax
    loop .chk
    push cs
    pop es
    add word [htn], 1
    adc word [htn+2], 0
    pop cx
    dec cx
    jz .look
    jmp .wake
.look:
    sti                         ; (the ROM's keyboard, and the screen's turn)
    mov ah, 1
    int 0x16
    jz .nokey
    xor ah, ah
    int 0x16
.nokey:
    call ticksnow
    cmp ax, [htlim]
    jae .end
    mov dx, ax
    sub dx, [htl]
    cmp dx, [htstep]
    jb .same
    mov [htl], ax
    AT 20, 0
    SAY 'without os8088: ticks '
    mov ax, [htl]
    call dec5
    SAY ' of '
    mov ax, [htlim]
    call dec5
    SAY ', wakes '
    mov ax, [htn+2]
    call hex4
    mov ax, [htn]
    call hex4
    SAY '  ALL GOOD SO FAR   '
    call flush
.same:
    cli
    jmp .round
.badm:                          ; AX = what should be there, DI = past it
    push cs
    pop es
    mov byte [why], WHY_HLTM
    jmp short .take
.bad:
    mov byte [cs:why], WHY_HLT
.take:                          ; the registers as they came back, in the
    pushf                       ; report's own frame
    push cs
    call near snap
.end:
    cli                         ; as the ROM had it, for the disk and the next
    push es
    xor ax, ax
    mov es, ax
    mov si, ivt
    xor di, di
    mov cx, 512
    rep movsw
    mov [es:0x046C], ax
    pop es
    mov al, [htimr]
    out 0x21, al
    mov al, 0x36
    out 0x43, al
    xor al, al
    out 0x40, al
    out 0x40, al
    sti
    mov byte [bare_on], 0
    ret

; the bare tests' int 08h, in sch_isr's shape: nine pushes, and the ROM called
; on a second stack with the first one's SP in BX
bt08:
    push ax
    push cx
    push dx
    push bx
    push si
    push di
    push bp
    push es
    push ds
    push cs
    pop ds
    mov bp, sp
    cmp byte [htbusy], 0        ; a tick inside the ROM's: counted, no chain
    jne .nest
    cmp byte [htin], 0
    je .okf
    mov ax, [ss:bp+18]
    mov bx, cs
    cmp [ss:bp+20], bx
    jne .badf
    cmp ax, bare.hltd
    je .okf
    cmp ax, bare.nopd
    je .okf
.badf:
    mov byte [why], WHY_ISRF    ; the frame the CPU pushed is not the `hlt`'s
.bad:
    pushf
    push cs
    call near snap
.okf:
    test byte [bfl], BF_CHN
    jz .nochain
    mov bx, sp
    mov [htbx], bx
    inc byte [htbusy]
    mov sp, LOWCH
    pushf
    call far [old08]
    mov byte [cs:why], WHY_CHSP
    cmp sp, LOWCH
    jne .bad
    mov byte [cs:why], WHY_CHBX
    cmp bx, [cs:htbx]
    jne .bad
    mov sp, bx
    mov byte [why], 0
    mov byte [htbusy], 0
    jmp short .out
.nest:
    inc word [htnest]
.nochain:
    xor ax, ax
    mov es, ax
    inc word [es:0x046C]
    mov al, 0x20
    out 0x20, al
.out:
    pop ds
    pop es
    pop bp
    pop di
    pop si
    pop bx
    pop dx
    pop cx
    pop ax
    iret

hs03:                           ; a stray INT 3
    mov byte [cs:why], 0x83
    jmp near snap
WHY_HLT  equ 6
WHY_HLTM equ 7
WHY_TIME equ 8
WHY_RET  equ 9
WHY_ISRF equ 10
WHY_CHSP equ 11
WHY_CHBX equ 12

; evx - one interrupt edge, whole, into the big ring (the dump carries it):
; AL = its mark, ES:BX -> the frame. 12 bytes: mark, depth of IRQ0's chain;
; CS, IP, FLAGS; SS, SP
evx:
    push di
    push ax
    mov di, [evxp]
    mov ah, [irqd+7]
    mov [di], ax
    mov ax, [es:bx+2]
    mov [di+2], ax
    mov ax, [es:bx]
    mov [di+4], ax
    mov ax, [es:bx+4]
    mov [di+6], ax
    mov ax, es
    mov [di+8], ax
    mov [di+10], bx
    add di, 12
    cmp di, evxr + NEVX * 12
    jb .n
    mov di, evxr
.n: mov [evxp], di
    pop ax
    pop di
    ret

; =============================================================================
; Hooks
; =============================================================================
install:
    cli
    push es
    xor ax, ax
    mov es, ax
    push ds                     ; the vectors as the ROM left them: the report
    push es                     ; puts them back before it calls the BIOS
    pop ds
    pop es
    xor si, si
    mov di, ivt
    mov cx, 512
    rep movsw
    push es
    pop ds
    xor ax, ax
    mov es, ax
    HOOK 0x08, i08, old08
    HOOK 0x13, i13, old13
    HOOK 0x10, w10, old10
    HOOK 0x11, w11, old11
    HOOK 0x12, w12, old12
    HOOK 0x15, w15, old15
    HOOK 0x16, w16, old16
    HOOK 0x1A, w1A, old1A
    HOOK 0x00, f00, old00
    HOOK 0x01, i01, old01
    HOOK 0x03, i03, old03
    HOOK 0x06, f06, old06
    HOOK 0x07, f07, old07
    HOOK 0x0D, f0D, old0D
    pop es
    mov si, svn
    mov di, svs + SV_NUM
    mov cx, NSV
.sn:
    lodsb
    mov [di], al
    add di, SV_SZ
    loop .sn
    mov ax, labs                ; the rings start empty at their bases
    mov [labp], ax
    mov word [dskp], dsk
    mov word [smpp], smp
    mov word [trp], trc
    mov word [evxp], evxr
    mov byte [armed], 1
    sti
    ret
svn: db 0x10, 0x11, 0x12, 0x13, 0x15, 0x16, 0x1A

; --- the interrupt hooks' own stack -------------------------------------------
; The kernel's task stacks are sized to its own interrupts, so nothing of ours
; beyond the CPU's frame may stand on one. IF = 0 and TF = 0 from the CPU, and
; no hook that uses this enters another, so one stack and one set of cells do.
; After ENTER: DS = ours, ES:BX -> the interrupted IP, CS, FLAGS
%macro ENTER_ 0
    mov [cs:x_ax], ax
    mov [cs:x_ss], ss
    mov [cs:x_sp], sp
    mov ax, cs
    mov ss, ax
    mov sp, MON_TOP - 1200
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    push ds
    push es
    mov ds, ax
    les bx, [x_sp]
    cld
%endmacro
%macro LEAVE_ 0
    pop es
    pop ds
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    mov ss, [cs:x_ss]
    mov sp, [cs:x_sp]
    mov ax, [cs:x_ax]
%endmacro

; --- a BIOS service, marked in and out ---------------------------------------
; The caller's FLAGS go in the frame the ROM sees and the ROM's come back with
; `retf 2`, so CF, ZF and IF cross exactly as they would without us.
SV_IN  equ 0
SV_NUM equ 1
SV_AX  equ 2
SV_CS  equ 4
SV_IP  equ 6
SV_N   equ 8
SV_SZ  equ 10
%macro WRAP 3                   ; label, slot, old
%1:
    ENTER_
    mov ax, [es:bx]
    mov [%2+SV_IP], ax
    mov ax, [es:bx+2]
    mov [%2+SV_CS], ax
    mov ax, [es:bx+4]
    mov [wfl], ax
    mov ax, [x_ax]
    mov [%2+SV_AX], ax
    inc word [%2+SV_N]
    mov byte [%2+SV_IN], 1
    mov si, %2
    call svmark
    LEAVE_
    push word [cs:wfl]
    call far [cs:%3]
    pushf
    cli
    ENTER_
    mov byte [%2+SV_IN], 0
    mov si, %2
    call svmark
    LEAVE_
    popf
    retf 2
%endmacro
    WRAP w10, s10, old10
    WRAP w11, s11, old11
    WRAP w12, s12, old12
    WRAP w1A, s1A, old1A
w15:                            ; int 15h AH=4Fh/90h/91h come from the ROM's
    cmp ah, 0x4F                ; own handlers: not a call anybody made
    je .far
    cmp ah, 0x90
    je .far
    cmp ah, 0x91
    jne w15b
.far:
    jmp far [cs:old15]
    WRAP w15b, s15, old15
w16:                            ; every poll is a sign of life...
    mov word [cs:quiet], 0
    test ah, 0x0F               ; (..and only a WAIT, AH = 0 or 10h, is worth
    jz w16b                     ; a mark: the desktop polls a thousand times
    jmp far [cs:old16]          ; a second)
    WRAP w16b, s16, old16

; --- int 13h -----------------------------------------------------------------
DK_AX  equ 0
DK_BX  equ 2
DK_CX  equ 4
DK_DX  equ 6
DK_ES  equ 8
DK_CS  equ 10
DK_IP  equ 12
DK_RAX equ 14
DK_T   equ 16
DK_DT  equ 18
DK_ST  equ 20                   ; 0 = still in, 1 = back, 2 = back with CF
DK_SZ  equ 22
i13:
    push bp
    mov bp, sp
    push ds
    push cs
    pop ds
    push ax
    push bx
    mov byte [s13+SV_IN], 1
    inc word [s13+SV_N]
    mov [s13+SV_AX], ax
    mov bx, [dskp]
    mov [bx+DK_AX], ax
    pop ax                      ; (the caller's BX)
    push ax
    mov [bx+DK_BX], ax
    mov [bx+DK_CX], cx
    mov [bx+DK_DX], dx
    mov [bx+DK_ES], es
    mov ax, [bp+2]
    mov [bx+DK_IP], ax
    mov [s13+SV_IP], ax
    mov ax, [bp+4]
    mov [bx+DK_CS], ax
    mov [s13+SV_CS], ax
    mov ax, [bp+6]
    mov [wfl], ax
    mov ax, [mt]
    mov [bx+DK_T], ax
    mov byte [bx+DK_ST], 0
    mov word [quiet], 0
    mov ax, [bp+4]
    cmp byte [patched], 0
    jne .go
    cmp ax, [h_bseg]            ; STAGE 2 IS READING: its blob is aboard and
    jne .go                     ; stage 1 has summed it, so its last jump can
    call patchjmp               ; be aimed at us
.go:
    call lv13in
    pop bx
    pop ax
    pop ds
    pop bp
    push word [cs:wfl]
    call far [cs:old13]
    pushf
    push bp
    mov bp, sp
    push ds
    push cs
    pop ds
    push ax
    push bx
    mov byte [s13+SV_IN], 0
    mov word [quiet], 0
    mov bx, [dskp]
    mov [bx+DK_RAX], ax
    mov ax, [mt]
    sub ax, [bx+DK_T]
    mov [bx+DK_DT], ax
    mov al, [bp+2]
    and al, 1
    inc ax
    mov [bx+DK_ST], al
    add bx, DK_SZ
    cmp bx, dsk + NDSK * DK_SZ
    jb .nw
    mov bx, dsk
.nw:
    mov [dskp], bx
    call lv13out
    test byte [mask], 0x10
    jz .nf
    call cflush
.nf:
    pop bx
    pop ax
    pop ds
    pop bp
    popf
    retf 2

cflush:                         ; 32KB of reads: any small cache is all ours
    push cx
    push si
    push ax
    push ds
    pushf
    cld
    mov ax, 0x1000
    mov ds, ax
    xor si, si
    mov cx, 16384
    rep lodsw
    popf
    pop ds
    pop ax
    pop si
    pop cx
    ret

patchjmp:                       ; the blob's `EA 00 00 60 00` -> handoff
    push es
    push bx
    mov es, [h_bseg]
    mov bx, [h_bjmp]
    cmp word [es:bx], 0x00EA
    jne .no
    cmp word [es:bx+3], KSEG
    jne .no
    mov word [es:bx+1], handoff
    mov [es:bx+3], cs
    mov byte [patched], 1
.no:
    pop bx
    pop es
    ret

; =============================================================================
; The handoff: the kernel is expanded, and nothing of it has run
; =============================================================================
handoff:
    mov [cs:hs_ss], ss
    mov [cs:hs_sp], sp
    pushf
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    push ds
    push es
    mov [cs:hs_sp2], sp
    cli
    push cs
    pop ds
    push cs
    pop ss
    mov sp, MON_TOP - 1024      ; not the interrupt hooks' top
    cld
    ; --- did the kernel arrive, and expand, right? ---------------------------
    mov si, [h_sum]
    mov cx, [h_nsum]
    mov ax, KSEG
    xor bx, bx                  ; BX = the block, DI = how many are wrong
    xor di, di
    jcxz .sumd
.blk:
    push cx
    push si
    push ds
    mov ds, ax
    push ax
    xor si, si
    xor dx, dx
    mov cx, 256
.s: lodsw
    add dx, ax
    loop .s
    pop ax
    pop ds
    pop si
    pop cx
    cmp dx, [si]
    je .bok
    cmp di, NBAD
    jae .bcnt
    push di
    shl di, 1
    mov [di+badb], bx
    pop di
.bcnt:
    inc di
.bok:
    inc si
    inc si
    inc bx
    add ax, 32
    loop .blk
.sumd:
    mov [nbad], di
    ; --- the variant's patches, each only over the bytes it expects -----------
    mov si, [h_pat]
    mov cx, [h_npat]
    jcxz .patd
.pat:
    push cx
    mov ax, [mask]
    or ax, 0x4000               ; (os88bootrec.py --hang: every variant)
    test ax, [si]
    jz .pn
    mov es, [si+2]
    mov di, [si+4]
    mov cx, [si+6]
    push si
    push di
    add si, 8
    repe cmpsb
    pop di
    pop si
    jne .pbad
    mov cx, [si+6]
    push si
    add si, 11
    rep movsb
    pop si
    inc byte [npat]
    jmp short .pn
.pbad:
    inc byte [npbad]
.pn:
    add si, 14
    pop cx
    loop .pat
.patd:
    ; --- INT 3 on every step of the boot -------------------------------------
    mov si, [h_tab]
    mov cx, [h_ntab]
    jcxz .tabd
.tab:
    test byte [si+5], LF_BOOT
    jz .tabn
    mov es, [si]
    mov di, [si+2]
    mov al, [es:di]             ; (as it is NOW: a variant may have patched it)
    mov [si+4], al
    mov byte [es:di], 0xCC
.tabn:
    add si, 6
    loop .tab
.tabd:
    ; --- ...and on the idle task's hlt, for good -------------------------------
    test byte [mask], 0x02
    jnz .nohlt
    mov ax, KSEG
    mov es, ax
    mov di, [h_hlt]
    cmp byte [es:di], 0xF4
    jne .nohlt
    mov byte [es:di], 0xCC
.nohlt:
    mov byte [handed], 1
    mov ax, [mt]
    mov [labt], ax
    mov word [quiet], 0
    mov ss, [hs_ss]
    mov sp, [cs:hs_sp2]
    pop es
    pop ds
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    popf
    jmp KSEG:0x0000

; =============================================================================
; INT 3: a label, once
; =============================================================================
i03:
    ENTER_
    mov ax, [es:bx+2]           ; the segment...
    mov dx, [es:bx]
    dec dx                      ; ...and the offset of the 0CCh
    cmp ax, KSEG
    jne .nh
    cmp dx, [h_hlt]
    je .halt
.nh:
    ; the table is sorted by (segment, offset): halve it
    xor bx, bx                  ; low
    mov cx, [h_ntab]            ; high
.bs:
    cmp bx, cx
    jae .stray
    mov si, bx
    add si, cx
    shr si, 1                   ; SI = the middle
    mov di, si
    shl di, 1
    add di, si
    shl di, 1
    add di, [h_tab]
    cmp ax, [di]
    jne .d
    cmp dx, [di+2]
    je .hit
.d: jb .lo
    lea bx, [si+1]
    jmp short .bs
.lo:
    mov cx, si
    jmp short .bs
.stray:                         ; no label of ours: an INT 3 out of nowhere is
    mov byte [why], 0x83        ; a machine executing the wrong bytes
    LEAVE_
    jmp near snap
.hit:                           ; SI = its index, DI -> its row
    mov es, ax
    mov bx, dx
    mov al, [di+4]
    mov [es:bx], al
    les bx, [x_sp]
    mov [es:bx], dx             ; back over it
    mov ax, [mt]
    mov [labt], ax
    cmp byte [desk], 0          ; a step is a sign of life in the BOOT alone:
    jne .alive                  ; after it the tick's own routines are steps,
    mov word [quiet], 0         ; and a hung desktop went on looking busy
.alive:
    mov di, [labp]
    mov [di], si
    mov [di+2], ax
    add di, 4
    cmp di, labs + NLAB * 4
    jb .nw
    mov di, labs
.nw:
    mov [labp], di
    inc word [nhit]
    cmp si, [h_desk]
    jne .nd
    cmp byte [desk], 0
    jne .nd
    mov byte [desk], 1
    mov ax, [mt]
    mov [deskt], ax
    call coldfix
    les bx, [x_sp]
.nd:
    test byte [mask], 0x80
    jz .nt
    or word [es:bx+4], 0x0100   ; the slow trace: single-step from here
.nt:
    call lvlab
    LEAVE_
    iret
; THE HLT, OURS: 'H' while the CPU is in it, 'r' (running) after. On the
; interrupted stack, because the tick that ends it may switch tasks from here,
; and `sti` / `hlt` as the kernel has them: nothing can land between the two
.halt:
    inc word [hlts]
    mov al, 'H'
    call evx
    call hmark
    test byte [mask+1], MF_TMR >> 8
    jz .ha
    in al, 0x21                 ; only the tick may end this one; the line
    mov [hlimr], al             ; masks go back at IRQ0's front, before the
    or al, 0xFE                 ; kernel can switch tasks
    out 0x21, al
    mov byte [hlon], 1
.ha:
    test byte [mask+1], MF_CF >> 8
    jz .hb
    call cflush
.hb:
    LEAVE_
    sti
    hlt
    cli
    ENTER_
    call hlback
    test byte [mask+1], MF_CF >> 8
    jz .hc
    call cflush
.hc:
    les bx, [x_sp]
    mov al, 'r'
    call evx
    call hmark
    LEAVE_
    iret
hlback:                         ; the masks the test `k` took, back
    cmp byte [hlon], 0
    je .r
    mov byte [hlon], 0
    mov al, [hlimr]
    out 0x21, al
.r: ret

coldfix:                        ; the table's `.cold` rows name the segment it
    mov ax, KSEG                ; was built at; a CGA machine slid it down
    mov es, ax
    mov bx, [h_cold]
    mov ax, [es:bx]
    mov dx, [h_coldhome]
    mov si, [h_tab]
    mov cx, [h_ntab]
.l: cmp [si], dx
    jne .n
    mov [si], ax
.n: add si, 6
    loop .l
    ret

roll:                           ; a few labels re-planted a tick: which kernel
    mov cx, 8                   ; routines ran lately, for ever
    mov si, [rollp]
.l: cmp si, 0
    je .top
    add si, 6
    dec word [rolln]
    jnz .t
.top:
    mov si, [h_tab]
    mov ax, [h_ntab]
    mov [rolln], ax
.t: test byte [si+5], LF_ROLL
    jz .n
    mov es, [si]
    mov di, [si+2]
    mov al, [es:di]
    cmp al, [si+4]              ; only over the byte it was built with
    jne .n
    mov byte [es:di], 0xCC
.n: loop .l
    mov [rollp], si
    ret

; =============================================================================
; IRQ1-7: a mark while each is inside its handler
;
; `irqhook`, every tick, puts a front on any vector that is not ours. A handler
; that hooked over a front saved THAT front as its old vector, so each front
; keeps its own next and a new hook gets a new front (four a line).
;
; Nothing extra stands on the interrupted stack: the CPU's own frame is kept
; here and its CS:IP replaced by ours, so the handler's iret comes to `back`,
; which puts the frame back. LIFO a line, a line that nests within itself too.
; =============================================================================
NGEN  equ 4
NBK   equ 6
BKSZ  equ 10                    ; IP, CS, FLAGS, and the frame's own offset, SS
istubs:
%rep 7 * NGEN
    call irqc                   ; three bytes: the return address says which
%endrep
bstubs:
%rep 8
    call backc
%endrep

irqhook:
    xor ax, ax
    mov es, ax
    xor bx, bx                  ; BX = the line less one
.l:
    mov di, bx
    shl di, 1
    shl di, 1
    add di, 0x24                ; int 09h's vector
    mov ax, cs
    cmp [es:di+2], ax
    je .n
    mov al, [irqg+bx]
    cmp al, NGEN
    jae .n
    inc byte [irqg+bx]
    xor ah, ah
    mov si, bx
    shl si, 1
    shl si, 1
    add si, ax                  ; SI = line * NGEN + this front
    mov dx, si
    shl si, 1
    shl si, 1
    mov ax, [es:di]
    mov [inxt+si], ax
    mov ax, [es:di+2]
    mov [inxt+si+2], ax
    mov ax, dx
    shl ax, 1
    add ax, dx
    add ax, istubs
    mov [es:di], ax
    mov [es:di+2], cs
.n: inc bx
    cmp bx, 7
    jb .l
    ret

irqc:
    ENTER_
    mov ax, [es:bx]
    sub ax, istubs + 3
    xor dx, dx
    mov cx, 3
    div cx
    mov si, ax
    shl si, 1
    shl si, 1
    mov cx, [inxt+si]
    mov [jv], cx
    mov cx, [inxt+si+2]
    mov [jv+2], cx
    mov cl, 2
    shr ax, cl                  ; AX = the line less one
    add bx, 2                   ; ES:BX -> the CPU's frame
    push ax
    add al, '1'
    call evx
    pop ax
    call frameout
    mov bx, ax
    inc bx
    inc bx                      ; row 1, column 1 + the line
    add al, '1'
    call mark1
    LEAVE_
    add sp, 2
    jmp far [cs:jv]

frameout:                       ; AX = the slot, ES:BX -> IP, CS, FLAGS: kept,
    push ax                     ; and `back` in its place, IF and TF clear.
    push dx                     ; A slot six deep passes through unmarked
    mov si, ax
    cmp byte [irqd+si], NBK
    jae .full
    mov dl, [irqd+si]
    inc byte [irqd+si]
    push ax
    mov ah, NBK
    mul ah                      ; AL = slot
    xor dh, dh
    add ax, dx
    mov dx, BKSZ
    mul dx
    mov di, ax
    add di, bk
    pop ax
    mov [di+6], bx
    mov dx, es
    mov [di+8], dx
    mov dx, [es:bx]
    mov [di], dx
    mov dx, [es:bx+2]
    mov [di+2], dx
    mov dx, [es:bx+4]
    mov [di+4], dx
    and dx, 0xFCFF
    mov [es:bx+4], dx
    mov [es:bx+2], cs
    mov dx, ax
    shl dx, 1
    add dx, ax
    add dx, bstubs
    mov [es:bx], dx
.full:
    pop dx
    pop ax
    ret

backc:                          ; IF = 0: our own flags came back with the iret
    ENTER_
    mov ax, [es:bx]
    sub ax, bstubs + 3
    xor dx, dx
    mov cx, 3
    div cx                      ; AX = the slot
    ; WHOSE RETURN IS IT? The one whose frame stood exactly here: the handler's
    ; iret took six bytes and our own call put two back. The newest first, and
    ; a task switch may have put them out of order. NONE = A HANDLER CAME BACK
    ; WITH SP WHERE IT WAS NOT, which is the fault itself, caught at the iret
    ; and not at whatever the next return runs into
    mov si, ax
    push ax
    mov dl, [irqd+si]
    xor dh, dh                  ; DX = how deep
    mov ah, NBK
    mul ah
    add ax, dx
    push dx
    mov dx, BKSZ
    mul dx
    pop dx
    mov di, ax
    add di, bk                  ; DI = past the newest
    mov cx, dx
    jcxz .lost
    mov ax, bx
    sub ax, 4
    mov bp, es
.find:
    sub di, BKSZ
    cmp [di+6], ax
    jne .fn
    cmp [di+8], bp
    je .found
.fn:
    loop .find
.lost:
    pop ax
    mov [rtslot], ax
    mov byte [why], WHY_RET
    mov al, '!'
    call evx
    LEAVE_
    pushf
    push cs
    call near snap
.found:                         ; CX = its place, counted from 1
    dec byte [irqd+si]
    push word [di]
    push word [di+2]
    push word [di+4]
    sub dx, cx                  ; the newer ones down over it
    jz .last
    push es
    push cs
    pop es
    lea si, [di+BKSZ]
    mov cx, dx
.mv:
    push cx
    mov cx, BKSZ / 2
    rep movsw
    pop cx
    loop .mv
    pop es
.last:
    pop word [es:bx]            ; over our return address and below it, so the
    pop word [es:bx-2]          ; iret leaves the stack as the CPU found it
    pop word [es:bx-4]
    sub word [x_sp], 4
    sub bx, 4
    pop ax                      ; the slot: 0-6 are IRQ1-7, 7 is IRQ0's ROM
    push ax
    add al, 'A'
    call evx
    pop bx
    mov dl, [irqd+bx]
    or dl, dl
    jnz .q
    inc bx
    inc bx
    mov al, '-'
    cmp bx, 9
    jne .m
    mov bx, 1
.m: call mark1
.q: LEAVE_
    iret

; --- INT 1: the slow trace. Works with IF = 0 and with a dead IRQ0 ------------
i01:
    ENTER_
    mov di, [trp]
    mov ax, [es:bx]
    mov [t_ip], ax
    mov [di], ax
    mov ax, [es:bx+2]
    mov [t_cs], ax
    mov [di+2], ax
    add di, 4
    cmp di, trc + NTRC * 4
    jb .nw
    mov di, trc
.nw:
    mov [trp], di
    inc word [stepl]
    jnz .n
    inc word [steph]
.n:
    test word [stepl], 0x03FF
    jnz .o
    mov ax, [mt]                ; IRQ0 dead? then the steps are the clock
    cmp ax, [trmt]
    mov [trmt], ax
    jne .alive
    inc word [trdead]
    cmp word [trdead], 500      ; half a million steps with no tick at all
    jb .draw
    mov byte [why], WHY_DEAD
    LEAVE_
    jmp near snap
.alive:
    mov word [trdead], 0
.draw:
    call lvstep
.o:
    LEAVE_
    iret

; =============================================================================
; CPU faults. 0Dh is also IRQ5: the 8259 says which
; =============================================================================
%macro FAULT 2
%1:
    mov byte [cs:why], %2
    jmp near snap
%endmacro
    FAULT f00, 0x80
    FAULT f06, 0x86
    FAULT f07, 0x87
f0D:
    push ax
    mov al, 0x0B
    out 0x20, al
    in al, 0x20
    test al, 0x20
    pop ax
    jz .cpu
    jmp far [cs:old0D]
.cpu:
    mov byte [cs:why], 0x8D
    jmp near snap

; =============================================================================
; IRQ0. Two ways in: i08 is what the ROM's vector became, and once the kernel
; has hooked int 08h over it, i08f is put IN FRONT of the kernel's handler, so
; the frame sampled is the interrupted code's and not the kernel's chain
; =============================================================================
i08:
    ENTER_
    cmp byte [handed], 0
    je .self
    xor ax, ax
    mov es, ax
    mov ax, cs
    cmp [es:0x22], ax
    je .in                      ; already ours (this one, or the front)
    mov ax, [es:0x20]
    mov [nxt], ax
    mov ax, [es:0x22]
    mov [nxt+2], ax
    mov word [es:0x20], i08f
    mov [es:0x22], cs
    mov byte [front], 1
.in:
    les bx, [x_sp]
    cmp byte [front], 0
    jne .rom                    ; the front has done this tick's work
.self:
    call tick
    or al, al
    jnz take
.rom:
    cmp byte [front], 0
    je .plain
    les bx, [x_sp]
    mov al, 'R'
    call evx
    test byte [mask+1], MF_NOROM >> 8
    jnz .norom
    mov ax, 7
    call frameout
    mov bx, 1
    mov al, 'R'                 ; in the ROM's int 08h
    call mark1
.plain:
    LEAVE_
    jmp far [cs:old08]
.norom:                         ; the test `l`: the count and the EOI are ours,
    xor ax, ax                  ; and nothing opens the interrupts
    mov es, ax
    add word [es:0x046C], 1
    adc word [es:0x046E], 0
    mov al, 0x20
    out 0x20, al
    LEAVE_
    iret
i08f:
    ENTER_
    call hlback
    les bx, [x_sp]
    mov al, '0'
    call evx
    mov bx, 1
    mov al, '0'                 ; in the kernel's
    call mark1
    les bx, [x_sp]
    call tick
    or al, al
    jnz take
    LEAVE_
    jmp far [cs:nxt]
take:
    mov [why], al
    LEAVE_
    jmp near snap

; tick - one sample of the frame at ES:BX. AL = why the machine is to be taken
; over, 0 = it is not
tick:
    inc word [mt]
    inc word [quiet]
    mov di, [smpp]
    mov ax, [es:bx]
    mov [r_ip], ax
    mov [di], ax
    mov ax, [es:bx+2]
    mov [r_cs], ax
    mov [di+2], ax
    add di, 4
    cmp di, smp + NSMP * 4
    jb .nw
    mov di, smp
.nw:
    mov [smpp], di
    mov ax, [es:bx+4]
    mov [r_fl], ax
    cmp byte [handed], 0
    je .nohk
    call irqhook
    test byte [mask], 0x40
    jz .no3
    in al, 0x21
    or al, 0x08
    out 0x21, al
.no3:
    cmp byte [desk], 0
    je .nohk
    call roll
.nohk:
    ; --- both Shifts and Ctrl: the user asks ----------------------------------
    xor ax, ax
    mov es, ax
    mov al, [es:0x0417]
    and al, 7
    cmp al, 7
    mov al, WHY_KEYS
    je .take
    ; --- the watch ------------------------------------------------------------
    test byte [mask], 0x80      ; single-stepping is some fifty times slower
    jz .full
    mov al, WHY_QUIET
    cmp word [quiet], 600 * 18
    jae .take
    jmp short .live
.full:
    cmp byte [desk], 0
    jne .dk
    mov al, WHY_QUIET
    cmp word [quiet], STALL_S * 18
    jae .take
    mov cx, [mt]
    sub cx, [labt]
    mov al, WHY_LOOP
    cmp cx, LOOP_S * 18
    jae .take
    jmp short .live
.dk:
    cmp byte [auto], 0
    je .dk1
    mov cx, [mt]
    sub cx, [deskt]
    mov al, WHY_TIME
    cmp cx, [alim]
    jae .take
.dk1:
    mov al, WHY_DESK
    mov cx, [quiet]
    cmp cx, [h_desks]
    jae .take
.live:
    call lvtick
    xor al, al
.take:
    ret

WHY_QUIET equ 1
WHY_LOOP  equ 2
WHY_DESK  equ 3
WHY_KEYS  equ 4
WHY_DEAD  equ 5

; =============================================================================
; The live rows: the bottom 16 scan lines of a CGA's or a Hercules's graphics
; screen, which the kernel does not know it has (os88bootrec.py patches the
; height in the blob's vid_tab), written straight into the frame buffer. A
; planar screen (VGA, EGA) gets none: its registers are the kernel's.
;
;   L017B 017A 0179  D0209=0201 0021 T01F3 0060:1234 F0246 MBC 1
;   I0------- H 03568A   C0100 G00 K0C79:16D2 P0100 Q0012 N0042
;
; row 0: the last steps, the last int 13h, and the last tick's sample
; row 1: IRQ0-7, a digit while that line is inside its handler ('R' = IRQ0 in
;   the ROM's int 08h); H = the CPU is in the idle task's HLT, r = it is not;
;   a digit while int 10h 11h 12h 13h 15h 16h 1Ah is inside the BIOS; sch_cur
;   and sch_lock; the drawing lock; the interrupted SS:SP; the 8259's ISR and
;   IRR at the tick; ticks since the desktop polled the keyboard; HLTs
; =============================================================================
lvgo:                           ; CF = 1: no live line here. ES = the screen
    cmp byte [handed], 0
    je .no
    push bx
    mov bx, [h_vkind]
    mov ax, KSEG
    mov es, ax
    mov al, [es:bx]
    pop bx
    mov [vk], al
    push bx
    mov bx, [h_fsx]
    cmp byte [desk], 0
    je .nf
    cmp byte [es:bx], 0xFF      ; a program has the screen in a mode of its own
.nf:
    pop bx
    jne .no
    mov word [lvoff], 184 / 2 * 80
    cmp byte [vk], 2
    mov ax, 0xB800
    je .ok
    mov word [lvoff], 332 / 4 * 90
    cmp byte [vk], 1
    mov ax, 0xB000
    je .ok
.no:
    stc
    ret
.ok:
    mov es, ax
    clc
    ret

lvch:                           ; AL = the character, BX = the column (kept +1)
    push ax
    push cx
    push si
    push di
    push ds
    xor ah, ah
    mov cl, 3
    shl ax, cl
    add ax, 0xFA6E              ; the ROM's own 8x8 set
    mov si, ax
    cmp byte [vk], 2
    mov di, [lvoff]
    mov ax, 0xF000
    mov ds, ax
    lea di, [bx+di]
    mov cx, 4
    jne .herc
.cga:
    lodsb
    mov [es:di], al
    lodsb
    mov [es:di+0x2000], al
    add di, 80
    loop .cga
    jmp short .e
.herc:
    mov cl, 2
.h: lodsb
    mov [es:di], al
    lodsb
    mov [es:di+0x2000], al
    lodsb
    mov [es:di+0x4000], al
    lodsb
    mov [es:di+0x6000], al
    add di, 90
    loop .h
.e: pop ds
    pop di
    pop si
    pop cx
    pop ax
    inc bx
    ret
lvh4:                           ; AX in hex at BX
    push ax
    mov al, ah
    call lvh2
    pop ax
lvh2:
    push ax
    push cx
    mov cl, 4
    shr al, cl
    call lvh1
    pop cx
    pop ax
lvh1:
    push ax
    and al, 0x0F
    add al, 0x90
    daa
    adc al, 0x40
    daa
    call lvch
    pop ax
    ret

lvlab:                          ; the newest label and the two before it
    call lvgo
    jc .r
    mov bx, 0
    mov al, 'L'
    call lvch
    mov si, [labp]
    mov cx, 3
.l:
    cmp si, labs
    ja .k
    mov si, labs + NLAB * 4
.k: sub si, 4
    mov ax, [si]
    call lvh4
    inc bx
    loop .l
.r: ret

lv13in:                         ; 'AX>' : in the BIOS
    push es
    call lvgo
    jc .r
    push bx
    mov bx, 17
    mov al, 'D'
    call lvch
    mov ax, [s13+SV_AX]
    call lvh4
    mov al, '>'
    call lvch
    pop bx
.r: pop es
    ret
lv13out:                        ; ...back, with AH and how many so far
    push es
    call lvgo
    jc .r
    push bx
    push si
    mov si, [dskp]
    cmp si, dsk
    ja .k
    mov si, dsk + NDSK * DK_SZ
.k: sub si, DK_SZ
    mov bx, 22
    mov al, '='
    call lvch
    mov ax, [si+DK_RAX]
    call lvh4
    mov al, ' '
    cmp byte [si+DK_ST], 2
    jne .nc
    mov al, '!'
.nc: call lvch
    mov ax, [s13+SV_N]
    call lvh4
    pop si
    pop bx
.r: pop es
    ret

row1:                           ; after lvgo: the second row
    add word [lvoff], 320
    cmp byte [vk], 2
    je .r
    sub word [lvoff], 320 - 180
.r: ret
mark1:                          ; AL at column BX of the second row, and in the
    push di                     ; report's list of events, whatever the screen
    mov di, [evp]
    mov [evr+di], al
    inc di
    and di, NEVT - 1
    mov [evp], di
    pop di
    push es
    push ax
    call lvgo
    pop ax
    jc .r
    call row1
    call lvch
.r: pop es
    ret
hmark:                          ; AL = 'H' or 'r'
    mov bx, 10
    jmp short mark1
svmark:                         ; SI = a service's slot: its digit, or '-'
    mov ax, si
    sub ax, svs
    mov bl, SV_SZ
    div bl
    xor ah, ah
    mov bx, ax
    mov al, '-'
    cmp byte [si+SV_IN], 0
    je .m
    mov al, [bx+.d]
.m: add bx, 12
    jmp short mark1
.d: db '012356A'                 ; 10h 11h 12h 13h 15h 16h 1Ah

lvtick:                         ; the sample whole every tick, the rest in turn
    push es
    call lvgo
    jnc .go
    jmp .r
.go:
    mov bx, 33
    mov al, 'T'
    call lvch
    mov ax, [mt]
    call lvh4
    mov bx, 39
    mov ax, [r_cs]
    call lvh4
    mov al, ':'
    call lvch
    mov ax, [r_ip]
    call lvh4
    mov bx, [lvphase]
    inc bx
    and bx, 3
    mov [lvphase], bx
    jnz .n0
    mov bx, 49
    mov al, 'F'
    call lvch
    mov ax, [r_fl]
    call lvh4
    inc bx
    mov al, 'M'
    call lvch
    in al, 0x21
    call lvh2
    inc bx
    mov al, [var]
    add al, '1'
    call lvch
.n0:
    call row1
    mov bx, 31                  ; SS:SP as it was before the interrupt
    mov al, 'K'
    call lvch
    mov ax, [x_ss]
    call lvh4
    mov al, ':'
    call lvch
    mov ax, [x_sp]
    add ax, 6
    call lvh4
    mov al, [lvphase]
    cmp al, 1
    jne .n1
    mov bx, 20
    mov al, 'C'
    call lvch
    mov si, [h_cur]
    call .kb
    mov si, [h_lock]
    call .kb
    inc bx
    mov al, 'G'
    call lvch
    mov si, [h_gfx]
    call .kb
    jmp short .r
.n1:
    cmp al, 2
    jne .n2
    mov bx, 42
    mov al, 'P'
    call lvch
    mov al, 0x0B
    out 0x20, al
    in al, 0x20
    call lvh2
    mov al, 0x0A
    out 0x20, al
    in al, 0x20
    call lvh2
    jmp short .r
.n2:
    cmp al, 3
    jne .r
    mov bx, 48
    mov al, 'Q'
    call lvch
    mov ax, [quiet]
    call lvh4
    inc bx
    mov al, 'N'
    call lvch
    mov ax, [hlts]
    call lvh4
    mov bx, 0
    mov al, 'I'
    call lvch
.r: pop es
    ret
.kb:                            ; the kernel's byte at SI
    push ds
    mov ax, KSEG
    mov ds, ax
    mov al, [si]
    pop ds
    jmp near lvh2

lvstep:                         ; the trace: CS:IP, and the step count's top
    call lvgo
    jc .r
    mov bx, 61
    mov al, 'S'
    call lvch
    mov ax, [t_cs]
    call lvh4
    mov al, ':'
    call lvch
    mov ax, [t_ip]
    call lvh4
    inc bx
    mov ax, [steph]
    call lvh2
.r: ret

; =============================================================================
; snap - take the machine over. The stack holds the interrupted IP, CS, FLAGS
; and nothing of ours; every other register is the interrupted code's
; =============================================================================
snap:
    cli
    cmp byte [cs:taken], 0
    jne snap                    ; a fault inside the report: leave it up
    mov byte [cs:taken], 1
    mov [cs:r_ds], ds
    push cs
    pop ds
    mov [r_ax], ax
    mov [r_bx], bx
    mov [r_cx], cx
    mov [r_dx], dx
    mov [r_si], si
    mov [r_di], di
    mov [r_bp], bp
    mov [r_es], es
    mov [r_ss], ss
    pop ax
    mov [r_ip], ax
    pop ax
    mov [r_cs], ax
    pop ax
    mov [r_fl], ax
    mov [r_sp], sp
    mov ax, cs
    mov ss, ax
    mov sp, MON_TOP
    mov es, ax
    cld

    ; --- the hardware as it stands, before anything is acknowledged ----------
    in al, 0x21
    mov [p_imr], al
    mov al, 0x0A
    out 0x20, al
    in al, 0x20
    mov [p_irr], al
    mov al, 0x0B
    out 0x20, al
    in al, 0x20
    mov [p_isr], al
    in al, 0x61
    mov [p_61], al
    mov dx, 0x3F4
    in al, dx
    mov [p_msr], al
    xor al, al
    out 0x43, al
    in al, 0x40
    mov ah, al
    in al, 0x40
    xchg al, ah
    mov [p_pit], ax
    ; the vectors as they stand, and then the ROM's back
    push ds
    xor ax, ax
    mov ds, ax
    xor si, si
    mov di, ivt2
    mov cx, 128 * 2
    rep movsw
    pop ds

    ; --- the pages, while memory is still what it was -------------------------
    call pagea
    call pageb
    call pagec

    ; --- and now the machine is ours ------------------------------------------
    xor ax, ax
    mov es, ax
    mov si, ivt
    xor di, di
    mov cx, 512
    rep movsw
    push cs
    pop es
    mov cx, 9                   ; every interrupt left in service, ended
.eoi:
    mov al, 0x20
    out 0x20, al
    loop .eoi
    mov al, [p_imr]
    and al, 0xBC                ; the timer, the keyboard and the diskette
    out 0x21, al
    mov al, 0x34                ; channel 0 counting by one, 18.2 a second:
    out 0x43, al                ; `pause` reads it
    xor al, al
    out 0x40, al
    out 0x40, al
    sti
    call textmode
    cmp byte [auto], 0
    je .rotate
    jmp near autoend

.rotate:
    mov byte [cur], 0
.page:
    mov al, [cur]
    xor ah, ah
    mov bx, ax
    shl bx, 1
    mov ax, [bx+pages]
    mov [pg], ax
    call flush
    call pause
    inc byte [cur]
    cmp byte [cur], NPAGE
    jb .page
    cmp byte [saved], 0
    jne .rotate
    mov byte [saved], 1
    call save
    jmp short .rotate
pages: dw page1, page2, page3, page0

pause:                          ; ~20 s, or a key. By the 8253 and not [046C],
    push cx                     ; so pages turn even if IRQ0 never comes back
    xor bx, bx                  ; BX = whole periods seen
    mov dx, 0xFFFF
.l:
    xor al, al
    out 0x43, al
    in al, 0x40
    mov ah, al
    in al, 0x40
    xchg al, ah
    cmp ax, dx                  ; it counts DOWN: up again is a reload
    mov dx, ax
    jbe .n
    inc bx
    cmp bx, 20 * 18
    jae .e
.n:
    mov ah, 1
    int 0x16
    jz .l
    xor ah, ah
    int 0x16
.e: pop cx
    ret

; --- BOOTLOG.TXT: the four pages, a CR LF in the last two columns -------------
; ONTO THIS DISK AND NO OTHER: the sectors are named by number, and by now the
; user may have another floppy in the drive. So its boot sector is read and must
; carry the number ours was stamped with; otherwise nothing is written, the
; screen says so, and the next time round asks again
save:
    call ismine
    jnc .ours
    mov byte [saved], 0
    mov di, page1 + 24 * 80
    SAY 'To save this report, put the RECORDER DISK back in the drive.       '
    ret
.ours:
    mov di, page1 + 24 * 80
    SAY 'writing BOOTLOG.TXT ...'
    mov ax, page1
    mov [pg], ax
    call flush
    call crlf                   ; (the pages lie one after another)
    xor ah, ah
    mov dl, [drive]
    int 0x13
    mov ax, [h_log]
    mov [lba], ax
    mov word [tmp], page0
    mov cx, (PGSZ * NPAGE + 511) / 512
.sec:
    push cx
    mov si, [tmp]               ; a 512-aligned bounce: no 64KB page crossed
    mov di, bounce
    mov cx, 256
    rep movsw
    mov bp, 3
.try:
    mov bx, [lba]
    mov ax, [bx]
    mov bx, [h_boot]
    xor dx, dx
    div word [bx+24]
    inc dx
    mov cl, dl
    xor dx, dx
    div word [bx+26]
    mov ch, al
    mov dh, dl
    mov dl, [drive]
    mov bx, bounce
    mov ax, 0x0301
    push bp
    int 0x13
    pop bp
    sti
    cld
    jnc .ok
    mov [werr], ah
    xor ah, ah
    int 0x13
    dec bp
    jnz .try
    pop cx
    stc
    jmp short .done
.ok:
    add word [tmp], 512
    add word [lba], 2
    pop cx
    loop .sec
    clc
.done:
    pushf
    mov di, page0 + 78          ; the pages' own blanks back
    mov cx, 25 * NPAGE
.un:
    mov word [di], '  '
    add di, 80
    loop .un
    mov di, page1 + 24 * 80
    popf
    jc .bad
    SAY 'SAVED on this disk as BOOTLOG.TXT - send that file too if you can.'
    ret
.bad:
    SAY 'BOOTLOG.TXT could not be written (status '
    mov al, [werr]
    call hex2
    SAY ') - the photographs are enough.'
    ret

ismine:                         ; CF = 1: not the disk we came from
    xor ah, ah
    mov dl, [drive]
    int 0x13
    push cs
    pop es
    mov bx, bounce
    xor dx, dx
    mov ax, 0x0201
    call secio
    jc .r
    mov ax, [bounce+376]
    cmp ax, [h_stamp]
    jne .no
    mov ax, [bounce+378]
    cmp ax, [h_stamp+2]
    je .r
.no:
    stc
.r: ret

; =============================================================================
; The report's pages
; =============================================================================
%macro VAL 2                    ; label, word in our segment
    SAY %1
    mov ax, [%2]
    call hex4
%endmacro
%macro VALB 2
    SAY %1
    mov al, [%2]
    call hex2
%endmacro

title:                          ; AL = the page's digit
    AT 0, 0
    push ax
    SAY 'os8088 BOOT REPORT '
    pop ax
    stosb
    SAY '/4  PHOTOGRAPH ALL 4 (20 s each, a key = next) variant '
    mov al, [var]
    add al, '1'
    stosb
    ret

pagea:
    mov ax, page1
    call clrpage
    mov al, '1'
    call title
    AT 1, 0
    SAY 'WHY: '
    mov al, [why]
    cmp al, 0x80
    jb .nf
    SAY 'CPU FAULT, vector '
    mov al, [why]
    and al, 0x7F
    call hex2
    jmp .wd
.nf:
    cmp al, WHY_QUIET
    jne .n1
    SAY 'the boot stopped: 30 s with no progress'
    jmp .wd
.n1:
    cmp al, WHY_LOOP
    jne .n2
    SAY 'the boot is going round: 3 minutes of BIOS calls, no new step'
    jmp .wd
.n2:
    cmp al, WHY_DESK
    jne .n3
    SAY 'the desktop came up and then stopped'
    jmp .wd
.n3:
    sub al, WHY_HLT
    cmp al, WHY_CHBX - WHY_HLT
    ja .n6
    xor ah, ah
    mov bx, ax
    shl bx, 1
    mov si, [bx+.whyt]
.wt:
    lodsb
    or al, al
    jz .wte
    stosb
    jmp short .wt
.wte:
    cmp byte [why], WHY_RET
    jne .wd0
    VAL ' slot ', rtslot
.wd0:
    jmp .wd
.whyt: dw .w6, .w7, .w8, .w9, .w10, .w11, .w12
.w6:  db 'BARE: a register or SP was not what it was before the HLT', 0
.w7:  db 'BARE: memory above the stack pointer changed (ES:DI-2, want AX)', 0
.w8:  db 'the time was up: it ran', 0
.w9:  db 'AN INTERRUPT HANDLER CAME BACK WITH A WRONG SP', 0
.w10: db 'BARE: the frame the CPU pushed at the HLT is wrong (SS:BP+18)', 0
.w11: db 'BARE: the ROM int 08h came back with a wrong SP', 0
.w12: db 'BARE: the ROM int 08h came back with another BX', 0
.n6:
    mov al, [why]
    cmp al, WHY_KEYS
    jne .n4
    SAY 'asked for with Shift+Shift+Ctrl'
    jmp .wd
.n4:
    SAY 'slow trace: the timer interrupt has stopped'
.wd:
    AT 2, 0
    VAL 'CS:IP ', r_cs
    VAL ':', r_ip
    VAL ' FL ', r_fl
    VAL ' SS:SP ', r_ss
    VAL ':', r_sp
    VAL ' DS ', r_ds
    VAL ' ES ', r_es
    AT 3, 0
    VAL 'AX ', r_ax
    VAL ' BX ', r_bx
    VAL ' CX ', r_cx
    VAL ' DX ', r_dx
    VAL ' SI ', r_si
    VAL ' DI ', r_di
    VAL ' BP ', r_bp
    AT 4, 0
    SAY 'code -8: '
    push ds
    mov si, [r_ip]
    sub si, 8
    mov ds, [r_cs]
    mov cx, 22
.cb:
    lodsb
    call hex2
    mov al, ' '
    stosb
    loop .cb
    pop ds
    ; --- which BIOS services never came back ----------------------------------
    AT 5, 0
    SAY 'inside BIOS: '
    mov si, svs
    mov cx, NSV
.sv:
    cmp byte [si+SV_IN], 0
    je .svn
    mov al, [si+SV_NUM]
    call hex2
    SAY '(AX='
    mov ax, [si+SV_AX]
    call hex4
    SAY ' from '
    mov ax, [si+SV_CS]
    call hex4
    mov al, ':'
    stosb
    mov ax, [si+SV_IP]
    call hex4
    SAY ') '
.svn:
    add si, SV_SZ
    dec cx
    jz .svx
    jmp .sv
.svx:
    AT 6, 0
    VALB 'IMR ', p_imr
    VALB ' IRR ', p_irr
    VALB ' ISR ', p_isr
    VALB ' 61 ', p_61
    VALB ' FDC ', p_msr
    VAL ' PIT ', p_pit
    VAL ' tick ', mt
    VAL ' quiet ', quiet
    VAL ' lab@ ', labt
    VALB ' d', desk
    AT 7, 0
    VALB 'handoff ', handed
    VALB ' jump ', patched
    VALB ' front ', front
    VALB ' patches ', npat
    VALB '/bad ', npbad
    VAL ' labels hit ', nhit
    VAL ' int13s ', s13+SV_N
    ; --- the labels, newest first ---------------------------------------------
    AT 8, 0
    SAY 'steps, newest first (step@tick):'
    mov si, [labp]
    mov cx, NLAB
    mov bx, 9 * 80
    xor dx, dx
.lb:
    cmp si, labs
    ja .lk
    mov si, labs + NLAB * 4
.lk:
    sub si, 4
    mov di, [pg]
    add di, bx
    mov ax, [si]
    call hex4
    mov al, '@'
    stosb
    mov ax, [si+2]
    call hex4
    add bx, 11
    inc dx
    cmp dl, 7
    jb .ln
    xor dl, dl
    add bx, 80 - 77
.ln:
    loop .lb
    ; --- the int 13h calls, newest first --------------------------------------
    AT 14, 0
    SAY 'int 13h, newest first  AX   CX   DX   ES:BX     from      =AX  ticks'
    mov si, [dskp]
    mov cx, 9
    mov bx, 15 * 80
.dk:
    cmp si, dsk
    ja .dkk
    mov si, dsk + NDSK * DK_SZ
.dkk:
    sub si, DK_SZ
    push cx
    mov di, [pg]
    add di, bx
    add bx, 80
    mov ax, [si+DK_T]
    call hex4
    add di, 19
    mov ax, [si+DK_AX]
    call hex4
    inc di
    mov ax, [si+DK_CX]
    call hex4
    inc di
    mov ax, [si+DK_DX]
    call hex4
    inc di
    mov ax, [si+DK_ES]
    call hex4
    mov al, ':'
    stosb
    mov ax, [si+DK_BX]
    call hex4
    inc di
    mov ax, [si+DK_CS]
    call hex4
    mov al, ':'
    stosb
    mov ax, [si+DK_IP]
    call hex4
    inc di
    cmp byte [si+DK_ST], 0
    jne .dkb
    SAY 'NOT BACK'
    jmp short .dkn
.dkb:
    mov ax, [si+DK_RAX]
    call hex4
    inc di
    mov ax, [si+DK_DT]
    call hex4
    cmp byte [si+DK_ST], 2
    jne .dkn
    SAY ' ERR'
.dkn:
    pop cx
    dec cx
    jz .dkx
    jmp .dk
.dkx:
    ret

; row BX, a dump of [bp] bytes a row
dumprow:                        ; DS:SI -> CX words at the page's row/col in DI
    push ax
.l: lodsw
    call hex4
    inc di
    loop .l
    pop ax
    ret

pageb:                          ; the stack, the samples, the BIOS data area
    mov ax, page2
    call clrpage
    mov al, '2'
    call title
    AT 1, 0
    SAY 'stack: 30 words BELOW SS:SP (spent frames), then up from it'
    mov dx, 7
    mov si, [r_sp]
    sub si, 60
    AT 2, 0
.st:
    mov cx, 15
    push ds
    mov ds, [r_ss]
    call dumprow
    pop ds
    add di, 80 - 75
    dec dx
    jnz .st
    AT 9, 0
    SAY 'CS:IP a tick apart, newest first'
    mov si, [smpp]
    mov bp, smp
    mov cx, NSMP
    mov bx, 10 * 80
    call ring
    AT 14, 0
    SAY 'BIOS data 0040:0000'
    AT 15, 0
    push ds
    mov ax, 0x40
    mov ds, ax
    xor si, si
    mov dx, 5
.bd:
    mov cx, 15
    call dumprow
    add di, 80 - 75
    dec dx
    jnz .bd
    pop ds
    AT 20, 0
    VAL 'trace steps ', steph
    VAL ' ', stepl
    mov si, [trp]
    mov bp, trc
    mov cx, NTRC
    mov bx, 21 * 80
; ring - CX off:seg pairs, newest first from SI down, the ring's base BP and
; its end BP + CX * 4; seven a row from the page offset BX
ring:
    mov ax, cx
    shl ax, 1
    shl ax, 1
    add ax, bp
    mov [tmp], ax
    xor dx, dx
.l:
    cmp si, bp
    ja .k
    mov si, [tmp]
.k:
    sub si, 4
    mov di, [pg]
    add di, bx
    call segoff
    add bx, 11
    inc dx
    cmp dl, 7
    jb .n
    xor dl, dl
    add bx, 80 - 77
.n:
    loop .l
    ret
segoff:                         ; the off:seg pair at SI, as seg:off
    mov ax, [si+2]
    call hex4
    mov al, ':'
    stosb
    mov ax, [si]
    jmp near hex4

pagec:                          ; the vectors, the kernel's variables, its sums
    mov ax, page3
    call clrpage
    mov al, '3'
    call title
    AT 1, 0
    SAY 'vectors 00-1F, seven a row; then 40-46'
    AT 2, 0
    mov si, ivt2
    mov cx, 32
    call vecs
    AT 7, 0
    mov si, ivt2 + 0x40 * 4
    mov cx, 7
    call vecs
    AT 8, 0
    SAY 'kernel image: blocks wrong at the handoff '
    mov ax, [nbad]
    call dec5
    SAY ' of '
    mov ax, [h_nsum]
    call dec5
    mov al, ':'
    stosb
    mov cx, [nbad]
    cmp cx, NBAD
    jbe .nb
    mov cx, NBAD
.nb:
    jcxz .nbd
    mov si, badb
    AT 9, 0
.bl:
    lodsw
    call hex2
    mov al, ' '
    stosb
    loop .bl
.nbd:
    AT 11, 0
    SAY 'kernel variables'
    mov si, [h_var]
    mov cx, [h_nvar]
    mov bx, 12 * 80
    xor dx, dx
    jcxz .vd
.v:
    push cx
    mov di, [pg]
    add di, bx
    add bx, 13
    inc dx
    cmp dx, 6
    jb .vs
    xor dx, dx
    add bx, 80 - 78
.vs:
    push si
    add si, 4
    mov cx, 6
    rep movsb
    pop si
    mov al, '='
    stosb
    push es
    mov es, [si]
    push bx
    mov bx, [si+2]
    mov ax, [es:bx]
    pop bx
    pop es
    call hex4
    add si, 10
    pop cx
    loop .v
.vd:
    ; --- row 1's marks in order, the newest LAST: 0 = a tick, R = into the
    ; ROM's int 08h, 1-7 = another line, - = its return, H = into the hlt,
    ; r = out of it. What the machine was doing, event by event
    AT 21, 0
    SAY 'events, newest last (H hlt r out, 0 tick R rom, 1-7 irq, - return)'
    mov si, [evp]
    mov cx, NEVT
    mov bx, [pg]
    add bx, 22 * 80
.ev:
    mov di, bx
    mov al, [evr+si]
    or al, al
    jnz .evk
    mov al, '.'
.evk:
    mov [di], al
    inc bx
    inc si
    and si, NEVT - 1
    cmp cx, NEVT / 2 + 1
    jne .evn
    add bx, 80 - NEVT / 2
.evn:
    loop .ev
    AT 24, 0
    SAY 'irq depths 1-7,0:'
    mov si, irqd
    mov cx, 8
.id:
    mov al, ' '
    stosb
    lodsb
    call hex2
    loop .id
    VAL '  hlts ', hlts
    VAL '  nxt4 ', inxt + (3 * NGEN + 1) * 4 + 2
    ret
vecs:                           ; CX vectors at SI, seven a row from DI
    xor dx, dx
.l:
    call segoff
    inc di
    inc di
    add si, 4
    inc dx
    cmp dl, 7
    jb .n
    xor dl, dl
    add di, 80 - 77
.n:
    loop .l
    ret

    align 2, db 0
; --- initialised state the bss cannot hold: it is past the tables -------------
img_end:

%if (img_end - $$) > BSS
%error "bootrec: the code runs into its bss"
%endif

; =============================================================================
absolute BSS
bounce:  resb 512               ; 512-aligned: BSS is
stbuf:   resb 512               ; AUTOLOG.TXT's first sector
evxp:    resw 1                 ; the next slot of evxr - AND THESE TWO STAY
evxr:    resb NEVX * 12         ; HERE: os88bootrec.py finds them in a dump
page0:   resb PGSZ              ; the hardware page; in the file's order
page1:   resb PGSZ
page2:   resb PGSZ
page3:   resb PGSZ
shad:    resb PGSZ              ; what the text screen shows
ivt:     resb 1024
ivt2:    resb 512
bda:     resb 256
old00: resd 1
old01: resd 1
old03: resd 1
old06: resd 1
old07: resd 1
old08: resd 1
old0D: resd 1
old10: resd 1
old11: resd 1
old12: resd 1
old13: resd 1
old15: resd 1
old16: resd 1
old1A: resd 1
nxt: resd 1
svs:
s10: resb SV_SZ
s11: resb SV_SZ
s12: resb SV_SZ
s13: resb SV_SZ
s15: resb SV_SZ
s16: resb SV_SZ
s1A: resb SV_SZ
NSV      equ ($ - svs) / SV_SZ
labs:    resb NLAB * 4
dsk:     resb NDSK * DK_SZ
smp:     resb NSMP * 4
inxt:    resb 7 * NGEN * 4
bk:      resb 8 * NBK * BKSZ
irqg:    resb 7
irqd:    resb 8
         resb 1
trc:     resb NTRC * 4
NBAD     equ 25
badb:    resw NBAD
nbad:    resw 1
labp:    resw 1
dskp:    resw 1
smpp:    resw 1
trp:     resw 1
pg:      resw 1
mt:      resw 1                 ; our ticks
quiet:   resw 1                 ; ...since the last sign of life
labt:    resw 1                 ; ...at the last label
nhit:    resw 1
stepl:   resw 1
steph:   resw 1
trmt:    resw 1
trdead:  resw 1
romvec:  resw 1
wfl:     resw 1
mask:    resw 1
t0:      resw 1
tmp:     resw 1
rda:     resw 1
rdt:     resw 1
dpt:     resd 1
lba:     resw 1
lvphase: resw 1
lvoff:   resw 1
hlts:    resw 1
rollp:   resw 1
rolln:   resw 1
jv:      resd 1
evp:     resw 1
htsp:    resw 1
htn:     resd 1
htl:     resw 1
htlim:   resw 1
htstep:  resw 1
htss:    resw 1
htt:     resw 1
htbx:    resw 1
htnest:  resw 1
atest:   resw 1
aline:   resw 1
alim:    resw 1
deskt:   resw 1
rtslot:  resw 1
evr:     resb NEVT
x_sp:    resw 1                 ; (les bx, [x_sp]: SP then SS)
x_ss:    resw 1
x_ax:    resw 1
hs_ss:   resw 1
hs_sp:   resw 1
hs_sp2:  resw 1
t_cs: resw 1
t_ip: resw 1
r_ax: resw 1
r_bx: resw 1
r_cx: resw 1
r_dx: resw 1
r_si: resw 1
r_di: resw 1
r_bp: resw 1
r_ds: resw 1
r_es: resw 1
r_ss: resw 1
r_sp: resw 1
r_cs: resw 1
r_ip: resw 1
r_fl: resw 1
p_pit:   resw 1
p_imr:   resb 1
p_irr:   resb 1
p_isr:   resb 1
p_61:    resb 1
p_msr:   resb 1
drive:   resb 1
bfl:     resb 1
bare_on: resb 1
htbusy:  resb 1
htin:    resb 1
htimr:   resb 1
hlimr:   resb 1
hlon:    resb 1
auto:    resb 1
adone:   resb 1
imr0:    resb 1
asess:   resb 1
dptb:    resb 12
spt:     resb 1
var:     resb 1
vk:      resb 1
why:     resb 1
armed:   resb 1
handed:  resb 1
patched: resb 1
front:   resb 1
desk:    resb 1
taken:   resb 1
saved:   resb 1
cur:     resb 1
npat:    resb 1
npbad:   resb 1
werr:    resb 1
bss_end:
%if (bss_end - bounce) + BSS + 2048 > MON_TOP
%error "bootrec: the bss runs into the stacks"
%endif
