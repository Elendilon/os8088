; =============================================================================
; os8088 - apps/postcard/fimain.inc - THE CHRISTMAS DEMOS' ENGINE (docs/POSTCARD-SPEC.md), for a 4.77 MHz 8088
; with a VGA: the window, the launch, the bracket, the bss
;
; %included by postcard.asm with FI_CARDS defined: POSTCARDS. Without it this is FIRESIDE, an earlier demo by the same engine that is
; developed apart: 320 x 200, scenes taller than the glass and a camera. What is under %ifndef FI_CARDS is that one's.
;
; A small window with a button; Play - and the launch itself - takes the whole
; screen (SPEC.md 53) and runs the scenes that lie beside this program (*.FSC, tools/fspack.py) with
; the songs (SONGS.FSM) over them.
;
; WHAT IS TAKEN FROM FLOPPY FLIPPER, as source: the unpacker (ffunz.inc) and the sound
; (ffsnd.inc) are its files, included. The mode, the retrace wait, the order of the start
; address and the unrolled palette writer are ffvga.asm's and ffeng.asm's.
;
;   fimain.inc    this: the window, the launch, the bracket, the bss
;   fishow.inc    a refresh: the clock, the colours, the camera, the script, the sound, the keys
;   ficlip.inc    the clips
;   fiload.inc    the files, the chunks, the colours, the plate
;   fimake.inc    the clips' making: poses, steps and cels
;   fidefs.inc    the records tools/fspack.py writes
;
; Everything is in one segment: no parts, no worker, no word that names our own region.
; =============================================================================

%include "os88api.inc"

%ifdef FI_CARDS
%include "pcwords.inc"          ; (the header, the icon and the words are its own)
%else
    OS88_HEADER 'Fireside', fi_entry, OS88_F_ICON, OS88_HIGH
    OS88_ICON16                 ; a fire in its hearth (mask, then lines)
    dw 0xffff, 0xffff, 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe
    dw 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe, 0x7ffe, 0xffff, 0xffff
    dw 0xffff, 0x8001, 0x7ffe, 0x4002, 0x5ffa, 0x5012, 0x518a, 0x514a
    dw 0x5242, 0x53ca, 0x57e2, 0x566a, 0x5c32, 0x5ffa, 0xffff, 0xffff
    OS88_ICON16_END
%endif

%define OP_BSS 0                ; (ffunz.inc puts its tables by it: our bss's first)
%include "drivers/sound/sndpkg.inc"
%include "fidefs.inc"

FI_WORKP    equ 4096 - 32       ; paragraphs: the loader's buffer (fspack.py's WORK)
FI_SONGMAX  equ 40
FI_CW       equ 238             ; the window's content
FI_CH       equ 76              ; (the About card's five lines)
%ifdef FI_CARDS
FI_LEAST    equ 384             ; KB free, or it does not begin
%else
FI_LEAST    equ 256
%endif

; what is said instead of a show
FIE_NONE    equ 0
FIE_DISP    equ 1
FIE_FILES   equ 2
FIE_MEM     equ 3
FIE_MODE    equ 4
FIE_DISK    equ 5

fi_entry:
    mov di, fi_kmap             ; the map of the keys, armed - and refused by kern_small,
    call OSAPI_KEY_MAP          ; which has no reads in a stream either
    jc .small
    mov si, fi_tpl
    call OSAPI_WM_CREATE
    jc .out
    OS88_REGION_MOVABLE
    mov [fi_win], bx
    mov ax, bx
    push bx
    mov bx, fi_btrec
    xor dx, dx
    call os88ui_btninit
    pop bx
    mov byte [fi_auto], 1       ; the show begins by itself, once the window is up
    mov ax, 1
    call OSAPI_WM_TIMER
    clc
.out:
    ret
.small:
    mov si, fi_t_small
    push es
    push ds
    pop es
    xor cx, cx
    call OSAPI_TOAST
    pop es
    stc
    ret

fi_ontimer:
    cmp byte [fi_auto], 0
    je .r
    mov byte [fi_auto], 0
    jmp fi_launch
.r:
    ret

; -----------------------------------------------------------------------------
; the window
; -----------------------------------------------------------------------------
fi_geom:                        ; [fi_wx], [fi_wy], and the button's rect from them
    mov bx, [fi_win]
    call OSAPI_WM_CONTENT
    mov [fi_wx], ax
    mov [fi_wy], dx
    add ax, (FI_CW - 96) / 2
    mov [fi_brects], ax
    add ax, 95
    mov [fi_brects + 4], ax
    add dx, FI_CH - 26
    mov [fi_brects + 2], dx
    add dx, 19
    mov [fi_brects + 6], dx
    ret

fi_place:
    push ax
    push bx
    push dx
    call fi_geom
    pop dx
    pop bx
    pop ax
    ret

fi_paint:
    push si
    call fi_geom
    mov cx, [fi_wx]
    mov dx, [fi_wy]
    add cx, (FI_CW - 8 * FI_LINE1) / 2
    add dx, 14
    mov si, fi_line1
    call .line
    mov cx, [fi_wx]
    add cx, (FI_CW - 8 * FI_LINE2) / 2
    add dx, 13
    mov si, fi_line2
    call .line
    mov bx, fi_btrec
    mov al, 1
    call os88ui_btn
    pop si
    cmp byte [fi_abon], 0
    je .out
    push si
    mov bx, si
    mov si, fi_ablines
    call os88ui_about_d
    pop si
.out:
    ret
.line:
    push dx
    mov ax, CWHITE << 8 | CBLACK
    call OSAPI_FONT_RUN
    pop dx
    ret

fi_repaint:                     ; (os88ui_abdismiss's)
    push ax
    push bx
    push cx
    push dx
    mov al, CWHITE
    call OSAPI_SET_COLOR
    call fi_geom
    mov ax, [fi_wx]
    mov bx, [fi_wy]
    mov cx, ax
    add cx, FI_CW - 1
    mov dx, bx
    add dx, FI_CH - 1
    call OSAPI_GFX_FILL
    call fi_paint
    pop dx
    pop cx
    pop bx
    pop ax
    ret

fi_about:
    mov byte [fi_abon], 1
    mov bx, si
    mov si, fi_ablines
    jmp os88ui_about

fi_undo:                        ; the card is taken down: CF = 1, it was up
    mov bx, fi_abon
    mov ax, fi_repaint
    jmp os88ui_abdismiss

fi_click:                       ; (a card that is up takes the click)
    push cx
    push dx
    call fi_undo
    pop dx
    pop cx
    jc .r
    jmp os88ui_btnclick
.r:
    ret

fi_onkey:                       ; AL = the character
    push ax
    call fi_undo
    pop ax
    jc .r
    cmp al, 13
    je fi_launch
    cmp al, ' '
    je fi_launch
.r:
    ret

fi_onup:
    mov bx, fi_btrec
    call os88ui_btnup
    or ax, ax
    jnz fi_launch
    ret

fi_ondrag:
    mov bx, fi_btrec
    jmp os88ui_btndrag

; -----------------------------------------------------------------------------
; fi_launch - the display, the files, the memory, and the bracket; everything given back. SI = the
; window, the graphics lock held
; -----------------------------------------------------------------------------
fi_launch:
    push si
    push es
    mov byte [fi_err], FIE_DISP
    mov byte [fi_abon], 0
    mov bx, [fi_win]
    mov dx, 1 << FSXM_MODEX
    call fsxw_pick              ; DL = the kind, CH = the display
    jc .say
    cmp dl, VID_MCGA            ; (no start address there)
    je .say
    mov [fi_disp], ch
    mov byte [fi_err], FIE_FILES
    call fi_find
    jc .say
    mov byte [fi_err], FIE_MEM
    call fi_claim
    jc .free
    mov byte [fi_err], FIE_MODE
    mov byte [fi_hon], 0
    mov ax, fi_main
    mov bx, [fi_win]
    mov cl, FSXF_RATE           ; (IRQ0 at a rate of ours, for its hook: fi_hook)
    mov ch, [fi_disp]
    mov dx, FT_DIV
    mov di, fi_hook
    call OSAPI_FSX_RUN
.free:
    call fi_unclaim
..@fi_t_over:
.say:
    mov bl, [fi_err]
    xor bh, bh
    shl bx, 1
    mov si, [fi_says + bx]
    or si, si
    jz .r
    push ds
    pop es
    xor cx, cx
    call OSAPI_TOAST
.r:
    pop es
    pop si
    ret

; fi_find - the scenes that lie beside us, in the disk's order: [fi_files], [fi_nfile]. CF = 1: none
fi_find:
    push ds
    pop es
    xor cx, cx
    mov [fi_nfile], cl
    mov [fi_song0], cl
.l:
    mov di, fi_fnd
    xor al, al
    call OSAPI_FILE_FIND_SEQ
    jc .end
    cmp word [fi_fnd + 14], OSAPI_FT_DIR
    jae .l
    mov si, fi_fnd
    call .ext                   ; AX = its type's first two letters, DL the last
%ifdef FI_CARDS
    cmp ax, 'CR'
    je .sc
%endif
    cmp ax, 'FS'
    jne .l
    cmp dl, 'M'
    jne .sc
    mov byte [fi_song0], 1
    jmp .l
.sc:
%ifdef FI_CARDS
    cmp dl, 'D'
%else
    cmp dl, 'C'
%endif
    jne .l
    cmp byte [fi_nfile], FI_FMAX
    jae .l
    push cx
    mov al, [fi_nfile]
    inc byte [fi_nfile]
    call fi_filerec
    lea di, [bx + FL_NAME]
    mov si, fi_fnd
    mov cx, 13
    cld
    rep movsb
    mov ax, [fi_fnd + 18]
    mov [bx + FL_SIZE], ax
    mov ax, [fi_fnd + 20]
    mov [bx + FL_SIZE + 2], ax
    mov ax, [fi_fnd + 16]
    mov [bx + FL_CLU], ax
    xor ax, ax
    mov [bx + FL_HAVE], ax
    mov [bx + FL_HAVE + 2], ax
    mov [bx + FL_SEG], ax
    pop cx
    jmp .l
.end:
    cmp byte [fi_nfile], 1      ; (CF = 1: 0 of them)
    ret
.ext:
    lodsb
    or al, al
    jz .none
    cmp al, '.'
    jne .ext
    lodsw
    mov dl, [si]
    ret
.none:
    xor ax, ax
    ret

; fi_paras - the file at BX: AX = the paragraphs it takes in the pool, whole kilobytes. CF = 1: over a
; megabyte. Clobbers CL, DX
fi_paras:
    mov ax, [bx + FL_SIZE]
    mov dx, [bx + FL_SIZE + 2]
    add ax, 1023
    adc dx, 0
    cmp dx, 16
    cmc
    jc .r
    mov al, ah
    mov ah, dl
    mov cl, 2
    shr ax, cl                  ; kilobytes
    mov cl, 6
    shl ax, cl
    clc
.r:
    ret

; -----------------------------------------------------------------------------
; fi_claim - the loader's buffer, and room for the first file. The rest is claimed as it is known what there
; is: the scene's as its header says, the songs', and every other file's while they fit. CF = 1: there
; is not even that much, 256KB in all
; -----------------------------------------------------------------------------
fi_claim:
    mov bl, MEMP_AVAIL
    call OSAPI_MEM_P            ; BX = all there is
    cmp bx, FI_LEAST * 64
    jb .r
    mov ax, FI_WORKP
    call fi_want
    jc .r
    mov [fi_work], dx
    mov bx, fi_files
    call fi_room
.r:
    ret

; fi_unclaim - all of it back
fi_unclaim:
%ifdef FI_CARDS
    mov si, dk_sc
    mov cx, 4                   ; dk_sc's two, fi_work, fi_sndc
%else
    mov si, fi_sc
    mov cx, 3                   ; fi_sc, fi_work, fi_sndc
%endif
.l:
    call .one
    inc si
    inc si
    loop .l
    mov si, fi_files + FL_SEG
    mov cl, FI_FMAX
.f:
    call .one
    add si, FL_SIZEOF
    loop .f
%ifdef FI_CARDS
    mov [dk_scp], cx
    mov [dk_scp + 2], cx
%else
    mov [fi_scp], cx
%endif
    ret
.one:
    xor dx, dx
    xchg dx, [si]
    or dx, dx
    jz .n
    call OSAPI_MEM_FREE
.n:
    ret

; =============================================================================
; fi_main - THE BRACKET (SPEC.md 53): DS = CS = ours, SI = the window, ES = KERNEL_SEG
; =============================================================================
fi_main:
    push es
    cld
    mov cx, 9                   ; the key that launched us comes up before the mode set can lose
.rel:                           ; its break (bounded)
    mov al, KSC_ENTER
    call OSAPI_KEY_DOWN
    jnc .mode
    mov al, FSXW_TICK
    call OSAPI_FSX_WAIT
    loop .rel
.mode:
    push ds
    pop es
    mov al, FSXM_MODEX
    mov di, fi_fsi
    call OSAPI_FSX_MODE
    jnc .set
    jmp .out
.set:
    mov ax, [fi_fsi + FSI_SEG]
    mov [fi_vseg], ax
%ifndef FI_CARDS
    call fi_mode200
%endif
    mov dx, 3C8h                ; the DAC black, until there is a picture
    xor al, al
    out dx, al
    inc dx
    mov cx, 768
.blk:
    out dx, al
    loop .blk
    mov di, fi_zero             ; everything that has to begin at 0
    mov cx, (fi_zeroend - fi_zero + 1) / 2
    xor ax, ax
    rep stosw
    dec ax
    mov [fi_goto], al
    call OSAPI_GET_TICKS
    or al, 1
    mov [fi_seed], ax
    call fi_again
    mov bx, fi_files            ; the reads of the first scene's file: the light's measure
    mov ax, [bx + FL_SIZE + 1]  ; (its size / 18,432, and one)
    shr ax, 1
    shr ax, 1
    shr ax, 1
    xor dx, dx
    mov cx, FI_BLOCK / 2048
    div cx
    inc ax
    mov [fi_blocks], ax
..@fi_t_begin:
    ; --- the first scene, shown as soon as its first view is there, in little light
%ifdef FI_CARDS
    call pc_run
%else
    mov byte [fi_glow], 5
    xor al, al
    call fi_enter
    jc .out
    mov byte [fi_err], FIE_NONE
    mov byte [fi_play], 1
..@fi_t_ready:
    call fi_run
%endif
    call fs_close
.out:
    pop es
    ret

; -----------------------------------------------------------------------------
; fi_run - the show, until the player leaves
; -----------------------------------------------------------------------------
fi_run:
    call fi_frame
.unit:
    call fi_clock
    cmp ax, FT_REF - FT_GUARD
    jae .next
    call fi_unit
    or al, al
    jz .rest
    cmp byte [fi_idle], 0
    je .unit
    mov byte [fi_idle], 0
..@fi_t_idle1:
    jmp .unit
.rest:                          ; (nothing now: the beam, or the clock, is waited for)
    cmp byte [fi_idle], 0
    jne .unit
    inc byte [fi_idle]
..@fi_t_idle0:
    jmp .unit
.next:
    cmp byte [fi_idle], 0
    je ..@fi_t_end
    mov byte [fi_idle], 0
..@fi_t_idle2:
..@fi_t_end:
%ifdef FI_CARDS                 ; (one refresh: pc_run has the rest)
    ret
%else
    cmp byte [fi_quit], 0
    je .stay
    ret
.stay:
    cmp word [fi_sleft], 0
    jne fi_run
    cmp byte [fi_stand], 0
    jne .same
    call fi_silence
.same:
    cmp byte [fi_goto], 0FFh
    je .run
    ; --- ANOTHER SCENE: the light goes, it is unpacked, and the music goes on. When not all of its file has been
    ; read, the song's end is waited for (or it is ended: a key was pressed), and the rest is read by what
    ; little light is left; then the next song begins, and with it the unpacking
    cmp byte [fi_leaving], 0
    jne .dark
    mov al, [fi_goto]
    call fi_filerec
    call fi_whole
    mov al, 1
    jnc .leave
    cmp byte [fi_sil], 0
    jne .wait
    call fi_heard
    jc .wait
    cmp byte [fi_force], 0
    je .run                     ; (the song plays: the scene goes on until it ends)
.wait:
    mov al, 2
.leave:
    mov [fi_leaving], al
    mov byte [fi_play], 0
    cmp byte [fi_stand], 0
    je .fade
    mov byte [fi_stand], 0
    call fs_resume
.fade:
    xor al, al
    cmp byte [fi_leaving], 2
    jne .to
    mov al, 3
.to:
    mov dx, 46                  ; (0.6 s)
    call fi_setfade
.run:
    jmp fi_run
.dark:
    mov al, [fi_fade]
    cmp al, [fi_fadeto]
    jne .run
    cmp byte [fi_owed], 0
    jne .run
    cmp byte [fi_leaving], 2
    jne .black
    mov byte [fi_leaving], 1
    xor dx, dx
    call fs_song                ; (silence, and its keys up)
    call fi_sound
    mov byte [fi_sil], 1
    mov al, [fi_goto]
    call fi_filerec
    mov ax, [fi_file]
    mov [fi_was], ax
    mov byte [fi_err], FIE_MEM
    call fi_room
    jc .r
    mov byte [fi_err], FIE_DISK
    mov ax, [bx + FL_SIZE]
    mov dx, [bx + FL_SIZE + 2]
    call fi_need
    jc .r
    mov byte [fi_err], FIE_NONE
    xor al, al
    mov dx, 20
    call fi_setfade
    jmp fi_run
.black:
    cmp byte [fi_sil], 0        ; (the silence has its time, in the dark)
    je .now
    mov ax, [fi_now]
    sub ax, [fi_silt]
    cmp ax, FI_SILENCE
    jb .run
.now:
    call fi_frame               ; (the last of the black is staged: it goes to the card)
    call fi_vwait
    call fi_blast
    call fi_sound
    call fi_sync
    cmp byte [fi_sil], 0        ; (between two songs: the next one is the next scene's)
    je .on
    call fi_goon
.on:
    mov ax, [fi_file]
    mov [fi_was], ax
    mov al, 0FFh
    xchg al, [fi_goto]
    mov byte [fi_leaving], 0
    call fi_enter
    jc .r                       ; ([fi_err] says why)
    mov byte [fi_err], FIE_NONE
    mov byte [fi_play], 1
    jmp fi_run
.r:
    ret
%endif

; -----------------------------------------------------------------------------
; fi_frame - what every refresh has, from its blank on (fishow.inc has the order and why)
; -----------------------------------------------------------------------------
fi_frame:
    call fi_vwait
%ifdef FI_CARDS                 ; (a blank that was met too late for all its colours: they wait for the next one)
    pushf                       ; (by the clock, once no tick's handler can come between it and the last of them)
    cli
    call fi_clock
    mov dx, ax
    sub dx, [pc_lag]
    cmp dx, FT_REF + PC_LATE
    jb .intime
    xor byte [pc_held], 1       ; ...but never twice running: a card whose refresh is a little longer than FT_REF is late at every one, and
    jnz .held                   ; how late, [pc_lag], is learnt then - and forgotten, a count a refresh
    cmp word [pc_lag], 3000
    jae .blast
    add word [pc_lag], 100
    jmp short .blast
.intime:
    mov byte [pc_held], 0
    cmp word [pc_lag], 0
    je .blast
    dec word [pc_lag]
.blast:
%endif
    push ax
    call fi_blast
    pop ax
%ifdef FI_CARDS
.held:
    popf
%endif
    call fi_tick
    cmp word [fi_sleft], 0      ; a step that the blank came into goes on at once: the beam is behind it
    je .own
    cmp byte [fi_slong], 0      ; (but one that takes several refreshes does not keep the rest from its own)
    jne .own
    mov word [fi_lim], 11000    ; (and what a refresh has to do fits behind that)
    call fi_cont
.own:
    mov word [fi_lim], FT_REF - FT_GUARD
    call fi_camera
%ifdef FI_CARDS
    cmp byte [pc_held], 0
    jne ..@fi_t_prep
%endif
    call fi_prep
..@fi_t_prep:                   ; (the colours are staged as the state is here: the script has not been on)
    cmp byte [fi_stand], 0
    jne .keys
    cmp byte [fi_play], 0
    je .noscr
    cmp byte [fi_goto], 0FFh
    jne .noscr
    call fi_script
.noscr:
    cmp byte [fi_clips], 0
    je .noclip
    call fi_sequence
    call fi_plan
.noclip:
    inc byte [fi_sowed]
.keys:
    jmp fi_keys

%ifndef FI_CARDS
; fi_mode200 - FSXM_MODEX made 320x200 (apps/flipper/ffvga.asm ffv_mode200): mode 13h's 400-line
; vertical timing, 80 addresses a line
fi_mode200:
    mov dx, 3D4h
    mov al, 11h                 ; CR0-7 unprotected (CR11 bit 7)
    out dx, al
    inc dx
    in al, dx
    and al, 7Fh
    out dx, al
    dec dx
    mov ax, 2813h               ; the Offset: 40 words, 80 bytes a row
    out dx, ax
    mov dx, 3C4h                ; the sync polarities, under a synchronous
    mov ax, 0100h               ; reset of the sequencer
    out dx, ax
    mov dx, 3C2h
    mov al, 63h
    out dx, al
    mov dx, 3C4h
    mov ax, 0300h
    out dx, ax
    mov dx, 3D4h
    mov si, fi_vt200
.vt:
    lodsw                       ; AL = the register, AH = its value
    or al, al
    jz .r
    out dx, ax
    jmp short .vt
.r:
    ret
fi_vt200:   db 0x06, 0xBF, 0x07, 0x1F, 0x10, 0x9C, 0x12, 0x8F
            db 0x15, 0x96, 0x16, 0xB9, 0x11, 0x8E, 0, 0
%endif

; -----------------------------------------------------------------------------
; the songs: SONGS.FSM (tools/fspack.py songs), a head of whole paragraphs and one stream. No file of it, or one
; that is not ours: a show without a sound
; -----------------------------------------------------------------------------
fi_loadsongs:
    cmp byte [fi_song0], 0
    je .x
    mov si, fi_songs_name
    mov es, [fi_work]
    xor bx, bx
    mov cx, FI_WORKP * 16
    xor dx, dx
    mov al, [fi_lit]
    mov [fi_hon], al
    call OSAPI_FILE_READ
    mov byte [fi_hon], 0
    jc .x
    push ax
    call fi_look
    pop ax
    mov es, [fi_work]
    cmp word [es:0], 'FS'
    jne .x
    cmp word [es:2], 'M1'
    jne .x
    mov cx, [es:4]              ; how many, and the head: ten bytes and four each
    shl cx, 1
    shl cx, 1
    add cx, 10 + 15
    and cx, 0FFF0h
    mov [fi_fnd], cx
    add cx, [es:6]              ; packed bytes
    jc .x
    cmp cx, ax
    ja .x
    mov ax, [es:8]
    add ax, 15
    mov cl, 4
    shr ax, cl
    jmp short .c
.x:
    ret
.c:
    call fi_want
    jc .x
    mov [fi_sndc], dx
    mov es, [fi_work]           ; (it may have moved)
    mov cx, [es:6]
    mov ax, [es:8]
    mov es, dx
    xor di, di
    mov dx, ax                  ; DX = bytes there
    mov bp, [fi_work]
    mov si, [fi_fnd]
    call fpk_unpack
    jc .x
    ; a segment over the bank, and over every song
    mov es, [fi_work]
    mov cx, [es:4]
    cmp cx, 2
    jb .r
    cmp cx, FI_SONGMAX + 1
    jbe .n
    mov cx, FI_SONGMAX + 1
.n:
    dec cx
    mov [fi_nsong], cl
    inc cx
    mov si, 10
    mov di, fi_bank
.s:
    push cx
    push si
    push di
    push es
    mov ax, [es:si]
    mov dx, [fi_sndc]
    xor cx, cx
    mov bl, SEG_SUB
    call OSAPI_SEG
    pop es
    pop di
    pop si
    pop cx
    jc .none
    mov [di], dx
    inc di
    inc di
    add si, 4
    loop .s
.r:
    ret
.none:
    mov word [fi_bank], 0
    ret

; fi_music - the sound's device, and the first song. Inside the bracket
fi_music:
    mov ax, [fi_bank]
    or ax, ax
    jz .r
    mov byte [fs_mode], FS_M_AUTO
    call fs_open
    mov byte [fi_snd], 1
    xor al, al
    call fi_songat
    jmp fi_playsong
.r:
    ret

%include "fishow.inc"
%include "ficlip.inc"
%include "fiload.inc"
%include "fimake.inc"
%ifdef FI_CARDS
%include "pcshow.inc"
%endif
%define FPK_HOOK call fi_poll   ; (ffunz.inc: between two of its legs)
FPK_LEG     equ 80              ; bytes made a leg: some 9,000 clocks
%include "ffunz.inc"
%include "ffsnd.inc"

%define OS88UI_ARM
%define OS88UI_ABOUT
%define OS88UI_ABDISMISS
%include "os88ui.inc"
%include "os88fsxw.inc"

; -----------------------------------------------------------------------------
fi_tpl:
    dw 200, 90, FI_CW + 2, FI_CH + 19
    dw fi_title, fi_cls
    OS88_CLASS fi_cls, 0, PAINT, fi_paint, ONKEY, fi_onkey, ONCLICK, fi_click, ABOUT, fi_about, \
               ONMOUSEUP, fi_onup, ONTIMER, fi_ontimer, ONDRAG, fi_ondrag
%ifndef FI_CARDS
fi_title:   db 'Fireside', 0
%endif
fi_labels:  dw fi_l_play
fi_l_play:  db 'Play', 0
fi_flags:   dw OS88UI_FILL | OS88UI_DEF
    OS88UI_BTNREC fi_btrec, fi_brects, fi_labels, fi_flags, 1, fi_place
fi_ablines: dw fi_a1, fi_a2, fi_a3, fi_a4, fi_a5, 0
%ifndef FI_CARDS
fi_a1:      db 'Fireside for os8088', 0
fi_a2:      db 'A Christmas demo', 0
fi_a3:      db 'N P song  M music  Space pause', 0
fi_a4:      db 'Arrows look round  Esc leaves', 0
fi_a5:      db 'Contributed by Elendilon', 0
%endif
fi_songs_name: db 'SONGS.FSM', 0
fi_says:    dw 0, fi_t_disp, fi_t_files, fi_t_mem, fi_t_mode, fi_t_disk
%ifndef FI_CARDS
    TOASTSTR fi_t_disp, 'Fireside needs a VGA'
    TOASTSTR fi_t_files, 'No scenes beside it'
%endif
    TOASTSTR fi_t_mem, 'Not enough memory'
    TOASTSTR fi_t_mode, 'The mode was refused'
%ifndef FI_CARDS
    TOASTSTR fi_t_disk, 'A scene will not read'
    TOASTSTR fi_t_small, 'Fireside needs 640K'
fi_line1:   db 'Christmas by the fire,', 0
FI_LINE1    equ $ - fi_line1 - 1
fi_line2:   db 'with sixteen songs', 0
FI_LINE2    equ $ - fi_line2 - 1
%endif

; --- bss --------------------------------------------------------------------------
%assign FI_NBSS 0
%macro FIVAR 2
    %1 equ os88_image_end + FI_NBSS
    %assign FI_NBSS FI_NBSS + (%2)
%endmacro
FIVAR fpk_room, FPK_ROOM        ; the unpacker's tables, FIRST (ffunz.inc)
FIVAR fi_win, 2
FIVAR fi_wx, 2
FIVAR fi_wy, 2
FIVAR fi_brects, 8
FIVAR fi_abon, 1
FIVAR fi_auto, 1
FIVAR fi_err, 1
FIVAR fi_disp, 1
%ifdef FI_CARDS
FIVAR fi_sc, 2                  ; (the one of the two decks' that is shown)
FIVAR dk_sc, 4                  ; THE CLAIMS, in fi_unclaim's order: the two decks',
%else
FIVAR fi_sc, 2                  ; THE CLAIMS, in fi_unclaim's order: the scene's,
%endif
FIVAR fi_work, 2                ; the loader's buffer,
FIVAR fi_sndc, 2                ; the songs (and the files' are in their records)
%ifdef FI_CARDS
FIVAR dk_scp, 4                 ; ...their paragraphs
FIVAR ld_sc, 2                  ; THE LOADER'S DECK: its claim, that one's paragraphs and segments, its head's paragraphs,
FIVAR ld_scp, 2
FIVAR ld_rseg, 2 * FT_RSEGS
FIVAR ld_store, 2
FIVAR ld_oclip, 2
FIVAR ld_page, 2                ; ...where its picture is, and where its cels begin
FIVAR ld_vat, 2
FIVAR ld_deck, 1
FIVAR ld_scene, 1
%else
FIVAR fi_scp, 2                 ; the scene's paragraphs
%endif
FIVAR fi_rseg, 2 * FT_RSEGS     ; a segment over each piece of its cels
FIVAR fi_nfile, 1
FIVAR fi_song0, 1               ; there is a songs' file
FIVAR fi_files, FI_FMAX * FL_SIZEOF
FIVAR fi_was, 2                 ; the file that was on the card last
FIVAR fi_rfile, 2               ; the file the cursor is in
FIVAR fi_cur, FSEQ_SIZE
FIVAR fi_fnd, OSAPI_FIND_SZ
FIVAR fi_fsi, FSI_SIZE
FIVAR fi_vseg, 2
FIVAR fi_kmap, 16
FIVAR fi_hon, 1                 ; a disk is being read: the hook has the show
FIVAR fi_pit, 2                 ; the clock's last look
FIVAR fi_clk, 4                 ; ...and what it has counted
FIVAR fi_zero, 0                ; --- cleared as the bracket begins, from here
FIVAR fi_base, 2                ; the blank's start, on [fi_clk]
FIVAR fi_sclk, 4                ; ...and the sound's last call
FIVAR fi_n, 2                   ; refreshes since the last frame
FIVAR fi_refs, 2                ; ...since the beginning
FIVAR fi_miss, 2                ; ...and those that had no frame
FIVAR fi_show, 4                ; the show's clock: refreshes, in PIT counts
FIVAR fi_now, 2                 ; ...and in units of 1,024
FIVAR fi_camwr, 2               ; the line the start address asks for...
FIVAR fi_camsh, 2               ; ...and the one that is displayed
FIVAR fi_cam, 2
FIVAR fi_scam, 2                ; the script's
FIVAR fi_cfrom, 2
FIVAR fi_cto, 2
FIVAR fi_cu, 4
FIVAR fi_cinc, 4
FIVAR fi_mp, 4                  ; the player's, 16.8, its speed, and how long idle
FIVAR fi_mv, 2
FIVAR fi_mi, 2
FIVAR fi_mu, 2
FIVAR fi_last, 2                ; the camera's last line
FIVAR fi_sa, 2
FIVAR fi_sb200, 2
FIVAR fi_oseg, 2
FIVAR fi_oclip, 2
FIVAR fi_eclip, 2
FIVAR fi_uclip, 2               ; the clip whose step is, or was last, under way
%ifdef FI_CARDS
FIVAR pc_line, 2                ; the line of video memory the shown picture begins at
FIVAR pc_since, 2               ; the refresh it was shown at
FIVAR pc_deckno, 1              ; the deck that is shown
FIVAR pc_ready, 1               ; the card that lies ready, 0FFh none
FIVAR pc_now, 1                 ; the one that is being made is shown as soon as its picture is there
FIVAR pc_lag, 2                 ; by how much every blank is late here
FIVAR pc_held, 1                ; this blank's colours are still staged
FIVAR pc_skip, 1                ; N: as if the song were over
%else
FIVAR fi_store, 2
%endif
FIVAR fi_scr, 2
FIVAR fi_scr0, 2
FIVAR fi_until, 2
FIVAR fi_wclip, 2
FIVAR fi_sleft, 2               ; cels left of the step under way...
FIVAR fi_slist, 2               ; ...the next one...
FIVAR fi_torn, 2                ; steps that waited for the beam in vain
FIVAR fi_ma, 2                  ; the mood, twice its number, and the one it is mixed with
FIVAR fi_mb, 2
FIVAR fi_mixt, 2
FIVAR fi_mixp, 2
FIVAR fi_fadet, 2
FIVAR fi_fadep, 2
FIVAR fi_owed, 1                ; stretches still owed whole...
FIVAR fi_zowed, 1               ; ...and the zone's of them
FIVAR fi_mix, 1                 ; 0: one mood; 1 to 17 the other's share, + 1
FIVAR fi_fade, 1                ; the light, 0 to 16
FIVAR fi_fadeto, 1
FIVAR fi_plain, 1               ; the colours are as they lie in memory
FIVAR fi_bud, 1
FIVAR fi_dn, 1                  ; THE COLOURS THAT PLAY: how many,
FIVAR fi_qn, 1                  ; those in the queue,
FIVAR fi_qh, 1                  ; and its head, twice its place
FIVAR fi_pn, 1                  ; the clips that are behind
FIVAR fi_zone, 1
FIVAR fi_zwait, 1
FIVAR fi_split, 1
FIVAR fi_cact, 1                ; the script's camera moves
FIVAR fi_man, 1                 ; 1: the player's camera, 2: on its way back
FIVAR fi_nseg, 1
FIVAR fi_nclip, 1
FIVAR fi_blk, 1                 ; what the script waits for: its command
FIVAR fi_ops, 1
FIVAR fi_sto, 1                 ; the pose the step under way comes to
FIVAR fi_sowed, 1
FIVAR fi_idle, 1
FIVAR fi_edge, 1                 ; the blank's start was seen
FIVAR fi_lit, 1                 ; there is a picture
FIVAR fi_clips, 1               ; the clips move
FIVAR fi_made, 1                ; the scene is all there
FIVAR fi_play, 1                ; the script runs
FIVAR fi_stand, 1               ; the pause
FIVAR fi_quit, 1
FIVAR fi_goto, 1                ; a scene that is asked for, 0FFh none
FIVAR fi_leaving, 1
FIVAR fi_force, 1               ; ...and at once
FIVAR fi_next, 1                ; the scene that follows, 0FFh: nobody knows
FIVAR fi_begun, 1               ; the first scene's reads have been made
FIVAR fi_scene, 1
FIVAR fi_glow, 1                ; the light while the disk is read
FIVAR fi_blocks, 2
FIVAR fi_done, 2
FIVAR fi_sil, 1                 ; a song is over and the next not begun,
FIVAR fi_silt, 2                ; ...since then
FIVAR fi_times, 4               ; the script's counts, by their depth
FIVAR fi_slong, 1
FIVAR fi_lim, 2                 ; no cel ends later than this
FIVAR fi_snd, 1                 ; there is a sound
FIVAR fi_nomus, 1
FIVAR fi_nsong, 1
FIVAR fi_song, 1
FIVAR fi_kn, 1
FIVAR fi_bank, 2                ; a segment over the bank, and one over every song
FIVAR fi_songs, 2 * FI_SONGMAX
FIVAR fi_seed, 2
FIVAR fi_file, 2
FIVAR fi_ent, 2
FIVAR fi_nch, 1
FIVAR fi_near, 2                ; the counts from which on a loader's piece might not end before the blank
FIVAR fi_plated, 1              ; the picture is all on the card
FIVAR fi_pct, 8                 ; fi_pal's: a block's four counts and steps, them in the order they are run through, its bytes
FIVAR fi_pst, 8
FIVAR fi_pn1, 16
FIVAR fi_psz, 2
FIVAR mk_ctl, 2                 ; fimake.inc's: the four lists
FIVAR mk_skip, 2
FIVAR mk_cnt, 2
FIVAR mk_pix, 2
FIVAR mk_list, 2                ; the next step's list, its record, the next cel, and its place in either memory
FIVAR mk_st, 2
FIVAR mk_ncel, 2
FIVAR mk_said, 2
FIVAR mk_vat, 2
FIVAR mk_rat, 2
FIVAR mk_rs, 1                  ; (twice the segment's number)
FIVAR mk_made, 1                ; the pose that was made last, and its place
FIVAR mk_now, 2
FIVAR mk_oth, 2
FIVAR mk_ad, 2                  ; the clip: its first cell's address, cells, words and bytes a line, lines, of a band
FIVAR mk_wide, 2
FIVAR mk_words, 2
FIVAR mk_rowb, 2
FIVAR mk_h, 2
FIVAR mk_attr, 2
FIVAR mk_band, 1
FIVAR mk_ways, 1                ; twice how many: a step, or it and the one back
FIVAR mk_ext, 2
FIVAR mk_yext, 2
FIVAR mk_top, 64                ; ...and of every place's pose the first line that has something, and the last + 1
FIVAR mk_bot, 64
FIVAR mk_ntop, 2
FIVAR mk_nbot, 2
FIVAR mk_from0, 2
FIVAR mk_to0, 2
FIVAR mk_yend, 2
FIVAR mk_pa, 2
FIVAR mk_pb, 2
FIVAR mk_pcost, 2
FIVAR mk_bud, 2
FIVAR mk_nmask, 1
FIVAR mk_masks, 16
FIVAR mk_slot, 64               ; the poses' places, and which pose is there
FIVAR mk_hold, 32
FIVAR mk_a, 2
FIVAR mk_b, 2
FIVAR mk_y, 2
FIVAR mk_off, 2
FIVAR mk_lo, 1
FIVAR mk_hi, 1
FIVAR mk_dx, 1
FIVAR mk_dy, 1
FIVAR mk_x0, 1
FIVAR mk_nc, 2                  ; the step's cels
FIVAR mk_dto, 4                 ; the pose it goes to, and of the way back; where that is
FIVAR mk_src, 4
FIVAR mk_mi, 1
FIVAR mk_m, 1
FIVAR mk_v, 1
FIVAR mk_gap, 1
FIVAR mk_mixed, 1
FIVAR mk_cum, 4                 ; ...and its times
FIVAR mk_m1, 4
FIVAR mk_m2, 4
FIVAR mk_ye, 2
FIVAR mk_rad, 2
FIVAR mk_nr, 2                  ; the cel that is gathered
FIVAR mk_cells, 2
FIVAR mk_di, 2
FIVAR mk_last, 2
FIVAR mk_r0, 2
FIVAR mk_r1, 2
FIVAR mk_left, 2
FIVAR fi_pln, 2
FIVAR fi_pto, 2
FIVAR fi_pfrom, 2
FIVAR fi_pmsk, 2
FIVAR fi_zeroend, 0             ; --- to here
FIVAR fi_dt, 64                 ; ...when each steps
FIVAR fi_ds, 64                 ; ...and which it is
FIVAR fi_q, 64
FIVAR fi_ct, 32                 ; when each clip's sequence goes on
FIVAR fi_pd, 32                 ; the clips that are behind, and fi_plan's words for them
FIVAR fi_ps, 32
FIVAR fi_pa, 32
FIVAR fi_pb, 32
FIVAR fi_pc, 32                 
FIVAR fi_ta, 64
FIVAR fi_tb, 64
FIVAR mk_runs, 2 * MK_RUNS
FIVAR mk_from, 2 * MK_RUNS
FIVAR mk_back, 512
FIVAR fi_table, 40 * FE_SIZE
FIVAR fi_stage, 2 * 32 + 3 * FT_BUDGET + 2
%define FSVAR FIVAR
    FS_VARS
    OS88_BSS FI_NBSS
    OS88_IMAGE_END
