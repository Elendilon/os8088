; =============================================================================
; os8088 - apps/dos/dosdiag.inc
;
; DOSDIAG=1 - WHERE DOES A DOS PROGRAM FREEZE? (SPEC.md 96.57, FIELD-NOTES 74)
;
; A DIAGNOSTIC BUILD AND NOT AN ARM: no shipped image carries a byte of this.
; It exists for a machine nobody here can watch - a 5155 with an XT-IDE and a
; PicoMEM 2 that freezes on every DOS program - so everything it learns goes
; where a PHOTOGRAPH can read it, and where the next boot can:
;
;   THE BLACK BOX, 0000:04F0..04FF - the BIOS's "intra-application
;   communication area", which no BIOS, no DOS and nothing in os8088 writes.
;   Sixteen bytes any code can reach from any segment, so the kernel, DOS.O88
;   and kern_dos all stamp the SAME place, and the line and the page print
;   it. It does NOT survive a reboot on an IBM machine: POST writes every
;   byte of RAM (parity), Ctrl+Alt+Del included (SPEC.md 96.57.5):
;
;     04F0 dw 'DG'    signature            04F6 dw caller IP of that call
;     04F2 db last checkpoint (DDCHK)      04F8 dw caller CS
;     04F3 db last hooked vector           04FA dw IP the timer last sampled
;     04F4 db AH of that call              04FC dw CS ...
;     04F5 db 1 = inside it, 2 = returned  04FE db FRZPROBE's step
;                                          04FF db heartbeat (+1 a tick)
;
;   THE TRAIL, text row 1 - every checkpoint appended as two hex digits, so
;   the launch path is a line of numbers on the glass (hbmark.inc's idea).
;   On a CGA graphics screen (os8088's desktop) the same codes are drawn as
;   bit-bars at the foot of the screen - see DDCHK.
;
;   THE LINE, text row 0 columns 40..75 - the last call into a hooked
;   vector, whether it came back, from where, and what the timer interrupted:
;       Dxx 21:4C>1234:5678 T1234:5678 |0123
;   painted SYNCHRONOUSLY on every hooked call, so a machine that dies with
;   interrupts off still shows the call it died in.
;
;   THE PAGE - after DD_STALL ticks with no hooked call at all, or while
;   both Shift keys are held, the timer hook paints a whole screen: the call ring, recent samples, the code bytes
;   at the sampled CS:IP, the vectors against what they were at launch, and
;   the PIC.  Refreshed every DD_REFRESH ticks while the stall lasts.
;
; Two halves.  DDCHK is a self-contained macro for any assembly (the kernel's
; included) and needs no state.  The hooks (DD_HOOKS) need a CS-relative
; data block and live in whatever module runs the program.
; =============================================================================
%ifndef DOSDIAG_INC
%define DOSDIAG_INC 1

DD_BOX      equ 0x04F0
DD_TRAILCUR equ 0x1FFE          ; past every visible byte: page 1 of a CGA
                                ; text page, the unused tail of a CGA graphics
                                ; bank, and 0FFEh of an MDA's mirrored 4KB
DD_GBAND    equ 92 * 80         ; scanline 184's offset in bank 0
DD_TRAILROW equ 160             ; row 1
DD_LINE     equ 80              ; row 0, column 40, in bytes
DD_ATTR     equ 0x70            ; black on white
DD_STALL    equ 273             ; 15 s of ticks with no hooked call
DD_REFRESH  equ 36              ; ~2 s between repaints of the page

; dd_hexc - assemble-time hex digit
%define dd_hexc(n) ((n) + '0' + (((n) > 9) * 7))

; --- DDCHK_BODY - a checkpoint, code in AL, from anywhere -----------------------------
; Preserves every register and the flags; needs no DS, no data, no proc, so it
; is safe in an ISR, in a carved module, in a stub.  Stamps the box, then
; puts the code where a photograph can read it:
;   text mode (BDA 0049h = 0..3 or 7): "Dxx" at row 0 column 40, and the
;     trail on row 1, newest marked '<'.
;   CGA graphics (0049h = 4..6): EIGHT BLOCKS at the foot of the screen,
;     scanlines 184..191, most significant bit LEFT - a solid block is a 1,
;     a hollow one a 0 - in eight slots of ten bytes, the slot after the
;     newest blanked.  On os8088's 640x200 desktop that is the dock's row.
; The cursor for both is the word at DD_TRAILCUR, outside every visible page.
%macro DDCHK_BODY 0
    pushf
    push ax
    push bx
    push cx
    push dx
    push di
    push es
    mov dl, al                  ; DL = the code, for the rest
    xor ax, ax
    mov es, ax
    mov word [es:DD_BOX], 'DG'
    mov [es:DD_BOX + 2], dl
    mov al, [es:0x0449]
    mov bx, 0xB000
    cmp al, 7
    je %%txt
    mov bx, 0xB800
    cmp al, 3
    jbe %%txt
    cmp al, 6
    ja %%out
    mov es, bx                  ; --- CGA graphics: the bars
    mov di, [es:DD_TRAILCUR]
    cmp di, 70
    jbe %%gok
    xor di, di
%%gok:
    mov bx, DD_GBAND
    add bx, di
    xor ch, ch                  ; CH = scanline 0..7 of the band
%%gl:
    push bx
    test ch, 1
    jz %%geven
    add bx, 0x2000              ; odd scanlines are the second bank
%%geven:
    mov ah, dl
    mov cl, 8
%%gb:
    xor al, al                  ; lines 0 and 7: the gap
    cmp ch, 0
    je %%gw
    cmp ch, 7
    je %%gw
    mov al, 0x7E                ; lines 1 and 6: every block's lid
    cmp ch, 1
    je %%gw
    cmp ch, 6
    je %%gw
    shl ah, 1                   ; lines 2..5: solid for a 1, hollow for a 0
    jc %%gw
    mov al, 0x42
%%gw:
    mov [es:bx], al
    inc bx
    dec cl
    jnz %%gb
    mov word [es:bx], 0         ; the two gap bytes after the slot
    add bx, 2                   ; ...and the next slot blank, so the newest
    cmp di, 70                  ; is the one before the hole
    jae %%gnb
    mov word [es:bx], 0
    mov word [es:bx + 2], 0
    mov word [es:bx + 4], 0
    mov word [es:bx + 6], 0
    mov word [es:bx + 8], 0
%%gnb:
    pop bx
    test ch, 1
    jz %%gnx
    add bx, 80                  ; after an odd line, the next pair
%%gnx:
    inc ch
    cmp ch, 8
    jb %%gl
    add di, 10
    cmp di, 70
    jbe %%gput
    xor di, di
%%gput:
    mov [es:DD_TRAILCUR], di
    jmp %%out
%%txt:
    mov es, bx
    mov al, dl                  ; DX = the code as two hex digits, low
    mov cl, 4                   ; byte first
    shr al, cl
    add al, '0'
    cmp al, '9'
    jbe %%h1
    add al, 7
%%h1:
    mov ah, dl
    and ah, 15
    add ah, '0'
    cmp ah, '9'
    jbe %%h2
    add ah, 7
%%h2:
    mov dx, ax
    mov word [es:DD_LINE], 0x7000 | 'D'
    mov ah, 0x70
    mov al, dl
    mov [es:DD_LINE + 2], ax
    mov al, dh
    mov [es:DD_LINE + 4], ax
    mov bx, [es:DD_TRAILCUR]
    cmp bx, 154
    ja %%home
    test bl, 1
    jz %%cur
%%home:
    xor bx, bx
%%cur:
    or bx, bx
    jz %%first
    mov word [es:DD_TRAILROW + bx - 2], 0x0720  ; the last arrow goes
%%first:
    mov ah, 0x1F
    mov al, dl
    mov [es:DD_TRAILROW + bx], ax
    mov al, dh
    mov [es:DD_TRAILROW + bx + 2], ax
    mov word [es:DD_TRAILROW + bx + 4], 0x0F00 | '<' ; ...and points here
    add bx, 6
    mov [es:DD_TRAILCUR], bx    ; past 154 it starts the row again
%%out:
    pop es
    pop di
    pop dx
    pop cx
    pop bx
    pop ax
    popf
%endmacro

; --- DDCHK code - the call site: five bytes and a near call to dd_chk, which
; DD_CHKPROC emits once per assembly.  Preserves every register and flag.
%macro DDCHK 1
    push ax
    mov al, %1
    call dd_chk
    pop ax
%endmacro

; --- DDCHKI code - the same, INLINE, for code that cannot reach a dd_chk:
; a carved kernel module, a stub copied somewhere else.  ~170 bytes a site.
%macro DDCHKI 1
    push ax
    mov al, %1
    DDCHK_BODY
    pop ax
%endmacro

; --- HDDCHK code - the call site for kernel/hiber.inc, whose module has a
; dd_chk of its own (hbm_ddchk)
%macro HDDCHK 1
    push ax
    mov al, %1
    call hbm_ddchk
    pop ax
%endmacro

; --- DD_CHKPROC - emit dd_chk here (AL = code; preserves everything)
%macro DD_CHKPROC 0
dd_chk:
    DDCHK_BODY
    ret
%endmacro



%endif ; DOSDIAG_INC

; =============================================================================
; DD_HOOKS - the half that needs a home.  %include this file a second time
; with DD_HOOKS defined, inside the CODE of the module that runs the program
; (CS-relative data, so the module's image must be writable RAM - a package's
; is, kern_dos's is).  Every routine preserves every register and the flags
; but its documented outputs, and none of them assumes DS.
;
;   dd_install   hook the timer and the BIOS services, snapshot the vectors.
;                Call with the machine as the program is about to get it.
;   dd_remove    put back every vector that still points at us.
;   DD_NOTE21    inline at the top of an INT 21h handler: the stack must be
;                the INT's own frame (IP, CS, FLAGS) and nothing else.
; =============================================================================
%ifdef DD_HOOKS
%ifndef DD_HOOKS_DONE
%define DD_HOOKS_DONE 1

    DD_CHKPROC                  ; dd_chk, for this assembly's DDCHKs

DD_NRING    equ 64              ; call ring entries, 10 bytes each
DD_RSZ      equ 10
DD_NSAMP    equ 16              ; timer samples, 4 bytes each

%macro DD_STUB 2                ; vector, index into dd_old
dd_h%1:
    push ax
    push bx
    push cx
    push dx
    push bp
    mov bp, sp
    mov cl, 0x%1
    call dd_note
    pop bp
    pop dx
    pop cx
    pop bx
    pop ax
    push ax                         ; the CALLER'S flags go under the far call,
    push bp                         ; not ours: an INT left IF=0 here, and a
    mov bp, sp                      ; handler that IRETs would hand that IF=0
    mov ax, [bp+8]                  ; back to the program - which is the very
    xchg ax, [bp+2]                 ; freeze this diag hunts. A handler that
    pop bp                          ; RETF 2s returns its own flags, as ever
    call far [cs:dd_old + (%2) * 4]
    pushf
    push cx
    mov cl, 0x%1
    call dd_ret
    pop cx
    popf
    retf 2
%endmacro

%macro DD_NOTE21 0
    push ax
    push bx
    push cx
    push dx
    push bp
    mov bp, sp
    mov cl, 0x21
    call dd_note
    pop bp
    pop dx
    pop cx
    pop bx
    pop ax
%endmacro

; the hooked set: index order is dd_old's.  67h is NOT here and must not be:
; an EMS program finds its manager by the NAME at vector-segment:000Ah, and a
; stub of ours in front of it would hide the EMS it is looking for.
dd_vtab     db 0x08, 0x10, 0x13, 0x15, 0x16, 0x1A, 0x2F, 0x33, 0x21
DD_NV       equ 9
dd_stubs    dw dd_h08, dd_h10, dd_h13, dd_h15, dd_h16, dd_h1A, dd_h2F, dd_h33
            dw dd_h21
dd_svtab    db 0x08, 0x09, 0x10, 0x13, 0x15, 0x16, 0x1A, 0x1C, 0x21, 0x28
            db 0x2F, 0x33, 0x67, 0x00, 0x00
DD_NSV      equ 13
dd_old      times DD_NV dd 0
dd_snap     times DD_NSV dd 0
dd_ring     times DD_NRING * DD_RSZ db 0
dd_samp     times DD_NSAMP * 4 db 0
dd_rpos     dw 0                ; next ring slot, in bytes
dd_spos     dw 0                ; next sample slot, in bytes
dd_ncalls   dw 0
dd_ticks    dw 0                ; timer interrupts seen
dd_lastnote dw 0                ; dd_ticks at the last hooked call
dd_lastpage dw 0
dd_on       db 0
dd_vseg     dw 0

; --- dd_install -------------------------------------------------------------
dd_install:
    pushf
    push ax
    push bx
    push cx
    push si
    push di
    push es
    cli
    xor ax, ax
    mov es, ax
    xor si, si                  ; the snapshot, for the page's '*'
.snap:
    mov bl, [cs:dd_svtab + si]
    xor bh, bh
    shl bx, 1
    shl bx, 1
    mov di, si
    shl di, 1
    shl di, 1
    mov ax, [es:bx]
    mov [cs:dd_snap + di], ax
    mov ax, [es:bx + 2]
    mov [cs:dd_snap + di + 2], ax
    inc si
    cmp si, DD_NSV
    jb .snap
    xor si, si
.hook:
    mov bl, [cs:dd_vtab + si]
    xor bh, bh
    shl bx, 1
    shl bx, 1
    mov di, si
    shl di, 1
    shl di, 1
    mov ax, [es:bx]
    mov cx, [es:bx + 2]
    mov [cs:dd_old + di], ax
    mov [cs:dd_old + di + 2], cx
    or ax, cx
    jz .next                    ; NULL stays null: a program tests for it
    shr di, 1
    mov ax, [cs:dd_stubs + di]
    mov [es:bx], ax
    mov [es:bx + 2], cs
.next:
    inc si
    cmp si, DD_NV
    jb .hook
    mov ax, [cs:dd_ticks]
    mov [cs:dd_lastnote], ax
    mov byte [cs:dd_on], 1
    pop es
    pop di
    pop si
    pop cx
    pop bx
    pop ax
    popf
    ret

; --- dd_remove --------------------------------------------------------------
dd_remove:
    pushf
    push ax
    push bx
    push si
    push di
    push es
    cli
    xor ax, ax
    mov es, ax
    xor si, si
.v:
    mov bl, [cs:dd_vtab + si]
    xor bh, bh
    shl bx, 1
    shl bx, 1
    mov di, si
    shl di, 1
    mov ax, [cs:dd_stubs + di]
    cmp ax, [es:bx]
    jne .n
    mov ax, cs
    cmp ax, [es:bx + 2]
    jne .n                      ; somebody chained after us: leave theirs
    shl di, 1
    mov ax, [cs:dd_old + di]
    mov [es:bx], ax
    mov ax, [cs:dd_old + di + 2]
    mov [es:bx + 2], ax
.n:
    inc si
    cmp si, DD_NV
    jb .v
    mov byte [cs:dd_on], 0
    pop es
    pop di
    pop si
    pop bx
    pop ax
    popf
    ret

; --- the stubs --------------------------------------------------------------
    DD_STUB 10, 1
    DD_STUB 13, 2
    DD_STUB 15, 3
    DD_STUB 16, 4
    DD_STUB 1A, 5
    DD_STUB 2F, 6
    DD_STUB 33, 7
    DD_STUB 21, 8

; --- dd_note: CL = vector, BP = the stub's frame ---------------------------
;   [bp+2] DX  [bp+8] AX  [bp+10] IP  [bp+12] CS
dd_note:
    pushf
    cli                         ; an IRQ's own call must not tear the ring
    push ax
    push bx
    push es
    mov bx, [cs:dd_rpos]
    mov [cs:dd_ring + bx], cl
    mov byte [cs:dd_ring + bx + 1], 1
    mov ax, [ss:bp + 8]
    mov [cs:dd_ring + bx + 2], ax
    mov ax, [ss:bp + 2]
    mov [cs:dd_ring + bx + 4], ax
    mov ax, [ss:bp + 10]
    mov [cs:dd_ring + bx + 6], ax
    mov ax, [ss:bp + 12]
    mov [cs:dd_ring + bx + 8], ax
    add bx, DD_RSZ
    cmp bx, DD_NRING * DD_RSZ
    jb .w
    xor bx, bx
.w:
    mov [cs:dd_rpos], bx
    inc word [cs:dd_ncalls]
    mov ax, [cs:dd_ticks]
    mov [cs:dd_lastnote], ax
    xor ax, ax
    mov es, ax
    mov [es:DD_BOX + 3], cl
    mov al, [ss:bp + 9]
    mov [es:DD_BOX + 4], al
    mov byte [es:DD_BOX + 5], 1
    mov ax, [ss:bp + 10]
    mov [es:DD_BOX + 6], ax
    mov ax, [ss:bp + 12]
    mov [es:DD_BOX + 8], ax
    call dd_line
    pop es
    pop bx
    pop ax
    popf
    ret

; --- dd_ret: CL = vector, just come back ------------------------------------
; Marks the newest open entry for this vector among the last eight.
dd_ret:
    pushf
    cli
    push ax
    push bx
    push es
    mov bx, [cs:dd_rpos]
    mov ah, 8
.f:
    sub bx, DD_RSZ
    jnc .c
    add bx, DD_NRING * DD_RSZ
.c:
    cmp [cs:dd_ring + bx], cl
    jne .nx
    cmp byte [cs:dd_ring + bx + 1], 1
    jne .nx
    mov byte [cs:dd_ring + bx + 1], 2
    jmp .box
.nx:
    dec ah
    jnz .f
.box:
    xor ax, ax
    mov es, ax
    cmp [es:DD_BOX + 3], cl
    jne .p
    mov byte [es:DD_BOX + 5], 2
.p:
    call dd_line
    pop es
    pop bx
    pop ax
    popf
    ret

; --- dd_vid: ES = the text page, CF set if the mode is not a text mode -----
dd_vid:
    push ax
    xor ax, ax
    mov es, ax
    mov al, [es:0x0449]
    mov ax, 0xB000
    cmp byte [es:0x0449], 7
    je .t
    mov ax, 0xB800
    cmp byte [es:0x0449], 3
    ja .no
.t:
    mov es, ax
    pop ax
    clc
    ret
.no:
    pop ax
    stc
    ret

; --- painting: ES:DI the cell, attribute in DH ------------------------------
dd_pc:                          ; AL
    mov ah, dh
    stosw
    ret
dd_p2:                          ; AL as two hex digits
    push ax
    push cx
    push ax
    mov cl, 4
    shr al, cl
    call dd_px
    pop ax
    call dd_px
    pop cx
    pop ax
    ret
dd_px:
    and al, 15
    add al, '0'
    cmp al, '9'
    jbe .d
    add al, 7
.d:
    jmp dd_pc
dd_p4:                          ; AX
    xchg al, ah
    call dd_p2
    xchg al, ah
    jmp dd_p2
dd_ps:                          ; CS:SI, zero-terminated
    push ax
.l:
    mov al, [cs:si]
    inc si
    or al, al
    jz .d
    call dd_pc
    jmp .l
.d:
    pop ax
    ret
; --- dd_line: the status line, row 0 columns 40..75 -------------------------
dd_line:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push ds
    push es
    xor ax, ax
    mov ds, ax                  ; DS = 0: the box, through the default segment
    call dd_vid
    jc .out
    cld
    mov dh, DD_ATTR
    mov di, DD_LINE
    mov al, 'D'
    call dd_pc
    mov al, [DD_BOX + 2]
    call dd_p2
    mov al, ' '
    call dd_pc
    mov al, [DD_BOX + 3]
    call dd_p2
    mov al, ':'
    call dd_pc
    mov al, [DD_BOX + 4]
    call dd_p2
    mov al, '>'
    cmp byte [DD_BOX + 5], 1
    je .in
    mov al, '<'
.in:
    call dd_pc
    mov ax, [DD_BOX + 8]
    call dd_p4
    mov al, ':'
    call dd_pc
    mov ax, [DD_BOX + 6]
    call dd_p4
    mov al, ' '
    call dd_pc
    mov al, 'T'
    call dd_pc
    mov ax, [DD_BOX + 12]
    call dd_p4
    mov al, ':'
    call dd_pc
    mov ax, [DD_BOX + 10]
    call dd_p4
    mov al, ' '
    call dd_pc
    mov al, [DD_BOX + 15]
    and al, 3
    mov bx, dd_spin
    add bl, al
    adc bh, 0
    mov al, [cs:bx]
    call dd_pc
    mov ax, [cs:dd_ncalls]
    call dd_p4
.out:
    pop es
    pop ds
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret
dd_spin db '|/-\'

; --- dd_h08: the timer - sample, heartbeat, and the page when stalled -----
dd_h08:
    push bp
    mov bp, sp                  ; [bp+2] IP  [bp+4] CS  [bp+6] FLAGS
    push ax
    push bx
    push es
    xor ax, ax
    mov es, ax
    mov ax, [ss:bp + 2]
    mov [es:DD_BOX + 10], ax
    mov bx, [cs:dd_spos]
    mov [cs:dd_samp + bx], ax
    mov ax, [ss:bp + 4]
    mov [es:DD_BOX + 12], ax
    mov [cs:dd_samp + bx + 2], ax
    add bx, 4
    and bx, DD_NSAMP * 4 - 1
    mov [cs:dd_spos], bx
    inc byte [es:DD_BOX + 15]
    inc word [cs:dd_ticks]
    mov ax, [cs:dd_ticks]
    sub ax, [cs:dd_lastnote]
    cmp ax, DD_STALL
    jae .page
    mov al, [es:0x0417]         ; ...or BOTH SHIFT KEYS held: the page on
    and al, 3                   ; demand, for a program that spins while
    cmp al, 3                   ; still calling (the BIOS's int 09h keeps
    jne .live                   ; 0417h; the kernel's hook chains to it)
.page:
    mov ax, [cs:dd_ticks]
    sub ax, [cs:dd_lastpage]
    cmp ax, DD_REFRESH
    jb .done
    mov ax, [cs:dd_ticks]
    mov [cs:dd_lastpage], ax
    call dd_page
    jmp .done
.live:
    test byte [cs:dd_ticks], 3
    jnz .done
    call dd_line
.done:
    pop es
    pop bx
    pop ax
    pop bp
    jmp far [cs:dd_old + 0]

; --- dd_page: the whole screen, from inside the timer (BP = its frame) -----
dd_page:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push ds
    push es
    call dd_vid
    jc .out
    cld
    xor di, di                  ; row 0
    mov dh, 0x4F
    mov si, dd_s_stall
    call dd_ps
    mov ax, [cs:dd_ticks]
    sub ax, [cs:dd_lastnote]
    call dd_p4
    mov si, dd_s_photo
    call dd_ps
    call .eol
    mov dh, 0x07
    mov si, dd_s_box            ; row 1: the box, the counts
    call dd_ps
    xor ax, ax
    mov ds, ax
    mov bx, DD_BOX
.b:
    mov al, [bx]
    call dd_p2
    inc bx
    cmp bx, DD_BOX + 16
    jb .b
    mov si, dd_s_calls
    call dd_ps
    mov ax, [cs:dd_ncalls]
    call dd_p4
    mov si, dd_s_ticks
    call dd_ps
    mov ax, [cs:dd_ticks]
    call dd_p4
    call .eol
    mov si, dd_s_samp           ; rows 2-3: timer samples, newest first
    call dd_ps
    mov bx, [cs:dd_spos]
    mov cx, 14                  ; the newest 14 of DD_NSAMP: two rows of
.s:                                 ; seven inside 80 columns
    sub bx, 4
    and bx, DD_NSAMP * 4 - 1
    mov ax, [cs:dd_samp + bx + 2]
    call dd_p4
    mov al, ':'
    call dd_pc
    mov ax, [cs:dd_samp + bx]
    call dd_p4
    mov al, ' '
    call dd_pc
    cmp cx, 8
    jne .s1
    call .eol
    mov al, ' '
    call dd_pc
    call dd_pc
    call dd_pc
    call dd_pc
    call dd_pc
    call dd_pc
    call dd_pc
    call dd_pc
.s1:
    loop .s
    call .eol
    mov si, dd_s_code           ; row 4: the bytes at the newest sample
    call dd_ps
    xor ax, ax
    mov ds, ax
    lds bx, [DD_BOX + 10]       ; DS:BX = sampled CS:IP
    mov cx, 22
.c:
    mov al, [bx]
    call dd_p2
    mov al, ' '
    call dd_pc
    inc bx
    loop .c
    call .eol
    mov si, dd_s_stack          ; row 5: the interrupted stack
    call dd_ps
    mov ax, ss
    mov ds, ax
    lea bx, [bp + 8]            ; past IP, CS, FLAGS
    mov ax, bx
    call dd_p4
    mov al, ' '
    call dd_pc
    mov cx, 14
.k:
    mov ax, [bx]
    call dd_p4
    mov al, ' '
    call dd_pc
    add bx, 2
    loop .k
    call .eol
    mov si, dd_s_pic            ; row 6: the PIC
    call dd_ps
    in al, 0x21
    call dd_p2
    mov al, 0x0A
    out 0x20, al
    in al, 0x20
    mov ah, al
    mov al, 0x0B
    out 0x20, al
    in al, 0x20
    xchg al, ah
    push ax
    mov si, dd_s_irr
    call dd_ps
    pop ax
    push ax
    call dd_p2
    mov si, dd_s_isr
    call dd_ps
    pop ax
    mov al, ah
    call dd_p2
    mov al, 0x0A
    out 0x20, al
    call .eol
    xor ax, ax                  ; rows 7-9: the vectors, '*' = moved since
    mov ds, ax                  ; launch
    xor si, si
.vv:
    mov al, [cs:dd_svtab + si]
    call dd_p2
    mov bl, al
    xor bh, bh
    shl bx, 1
    shl bx, 1
    mov al, '='
    call dd_pc
    mov ax, [bx + 2]
    call dd_p4
    mov al, ':'
    call dd_pc
    mov ax, [bx]
    call dd_p4
    push si
    shl si, 1
    shl si, 1
    mov ax, [bx]
    cmp ax, [cs:dd_snap + si]
    jne .mv
    mov ax, [bx + 2]
    cmp ax, [cs:dd_snap + si + 2]
    jne .mv
    mov al, ' '
    jmp .same
.mv:
    mov al, '*'
.same:
    pop si
    call dd_pc
    mov al, ' '
    call dd_pc
    inc si
    mov ax, si
    mov bl, 5                   ; five to a row: 5 x 14 columns fits 80
    div bl
    or ah, ah
    jnz .vn
    call .eol
.vn:
    cmp si, DD_NSV
    jb .vv
    call .eol
    ; rows 10-24: the call ring, newest first, three to a row:
    ;   vv aaaa dddd ssss:oooo>
    mov bx, [cs:dd_rpos]
    mov cx, 45
.r:
    sub bx, DD_RSZ
    jnc .r1
    add bx, DD_NRING * DD_RSZ
.r1:
    mov al, [cs:dd_ring + bx]
    call dd_p2
    mov al, ' '
    call dd_pc
    mov ax, [cs:dd_ring + bx + 2]
    call dd_p4
    mov al, ' '
    call dd_pc
    mov ax, [cs:dd_ring + bx + 4]
    call dd_p4
    mov al, ' '
    call dd_pc
    mov ax, [cs:dd_ring + bx + 8]
    call dd_p4
    mov al, ':'
    call dd_pc
    mov ax, [cs:dd_ring + bx + 6]
    call dd_p4
    mov al, '>'
    cmp byte [cs:dd_ring + bx + 1], 1
    je .r2
    mov al, ' '
.r2:
    call dd_pc
    mov al, ' '
    call dd_pc
    mov ax, cx
    dec ax
    mov dl, 3
    div dl
    or ah, ah
    jnz .r3
    call .eol
.r3:
    cmp di, 4000
    jae .out
    loop .r
.out:
    pop es
    pop ds
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret
.eol:                           ; blank to the end of this row
    push ax
    push dx
    mov ax, di
    xor dx, dx
    push bx
    mov bx, 160
    div bx
    pop bx
    or dx, dx
    jz .e2
    mov ax, 0x0720
.e1:
    stosw
    push ax
    mov ax, di
    xor dx, dx
    push bx
    mov bx, 160
    div bx
    pop bx
    pop ax
    or dx, dx
    jnz .e1
.e2:
    pop dx
    pop ax
    ret

dd_s_stall  db 'DOSDIAG PAGE - idle ', 0     ; under column 40: the line
dd_s_photo  db ' ticks', 0                  ; repaints there on every call
dd_s_box    db 'BOX ', 0
dd_s_calls  db ' calls ', 0
dd_s_ticks  db ' ticks ', 0
dd_s_samp   db 'SAMPLE ', 0
dd_s_code   db 'CODE ', 0
dd_s_stack  db 'STACK ', 0
dd_s_pic    db 'PIC mask ', 0
dd_s_irr    db ' IRR ', 0
dd_s_isr    db ' ISR ', 0

%endif ; DD_HOOKS_DONE
%endif ; DD_HOOKS
