; =============================================================================
; os8088 - apps/fireside/fiload.inc - THE SCENES, off the disk and onto the card
; (docs/FIRESIDE-SPEC.md 7, 9)
;
; %included by fireside.asm. A scene's file is read into a claim of its own, still packed, and stays there while there is
; room; one that is not there is read when it is its turn, in the place of the one that is
; left (fi_room). A file's chunks are run in their order (fi_enter): the head and the colours, the first view's plate, SHOW, what
; moves in it (fimake.inc), GO, and the rest while the first view already plays.
; =============================================================================

FI_CYL      equ 18 * 512        ; a cylinder of a 360KB disk
FI_BLOCK    equ 2 * FI_CYL      ; a read: from a cylinder's beginning on, two of them
FI_FMAX     equ 9               ; scenes
FL_NAME     equ 0               ; a scene's file: its name, 8.3 and a 0
FL_SIZE     equ 14              ; dword
FL_SEG      equ 18              ; word: its claim, 0 none
FL_HAVE     equ 20              ; dword: bytes of it that are there
FL_CLU      equ 24              ; its first cluster
FL_SIZEOF   equ 26

; fi_filerec - AL = a file: BX = its record. Clobbers AX
fi_filerec:
    mov ah, FL_SIZEOF
    mul ah
    add ax, fi_files
    mov bx, ax
    ret

; fi_named - ES:SI = eight characters, spaces behind: AL = the file of that name, CF = 1 none
fi_named:
    xor cx, cx
.f:
    cmp cl, [fi_nfile]
    jae .no
    mov al, cl
    call fi_filerec
    xor di, di
.c:
    mov al, [es:si]
    cmp al, ' '
    je .e
    cmp al, [bx + di]
    jne .n
    inc si
    inc di
    cmp di, 8
    jb .c
.e:
    cmp byte [bx + di], '.'
    jne .n
    sub si, di
    mov al, cl
    clc
    ret
.n:
    sub si, di
    inc cx
    jmp .f
.no:
    stc
    ret

; -----------------------------------------------------------------------------
; fi_block - the next FI_BLOCK bytes of the file at BX - the first time as many as end where a cylinder of a
; 360KB disk does. The colours and the clips go on meanwhile (fi_hook). CF = 1: the disk would not. Keeps BX
; -----------------------------------------------------------------------------
fi_block:
    push bx
    cmp bx, [fi_rfile]
    je .go
    mov [fi_rfile], bx          ; (another file: a cursor of its own)
    push ds
    pop es
    mov di, fi_cur
    mov cx, FSEQ_SIZE / 2
    xor ax, ax
    cld
    rep stosw
    mov ax, [bx + FL_HAVE]
    mov dx, [bx + FL_HAVE + 2]
    mov [fi_cur + FSEQ_OFF], ax
    mov [fi_cur + FSEQ_OFF + 2], dx
.go:
    mov ax, [bx + FL_HAVE]
    mov dx, [bx + FL_HAVE + 2]
    call fi_seg                 ; DX = where, SI = 0
    jc .r
    mov cx, FI_BLOCK
    mov ax, [bx + FL_HAVE]
    or ax, [bx + FL_HAVE + 2]
    jnz .size
    push dx
    mov ax, [bx + FL_CLU]       ; its first sector: 12 + 2 x (cluster - 2)
    add ax, 4
    xor dx, dx
    mov cx, 9
    div cx
    mov ah, dl
    xor al, al
    shl ax, 1
    shl ax, 1                   ; AX = bytes of the cylinder that are before it
    mov cx, FI_BLOCK
    sub cx, ax
    pop dx
.size:
    mov si, bx
    xor bx, bx
    push ds
    pop es
    mov di, fi_cur
    mov al, [fi_lit]
    mov [fi_hon], al
..@fi_t_read0:
    call OSAPI_FILE_READ_SEQ
..@fi_t_read1:
    mov byte [fi_hon], 0
    pop bx
    push bx
    jc .r
    add [bx + FL_HAVE], ax
    adc [bx + FL_HAVE + 2], dx
    or ax, dx                   ; (nothing more, and it was asked for: a file cut short)
    jnz .ok
    stc
    jmp short .r
.ok:
    clc
.r:
    pop bx
    ret

; fi_seg - DX:AX = a place in the file at BX: DX = a segment over it, SI = the offset in that, 0 to
; 15. CF = 1: refused. Keeps BX
fi_seg:
    mov si, ax
    and si, 15
    mov cx, 4
.s:
    shr dx, 1
    rcr ax, 1
    loop .s
    mov dx, [bx + FL_SEG]
    push bx
    push si
    xor cx, cx
    mov bl, SEG_SUB
    call OSAPI_SEG
    pop si
    pop bx
    ret

; fi_need - the file at BX is there up to its byte DX:AX. Between two reads the picture is
; seen to. CF = 1: the disk would not
fi_need:
    cmp dx, [bx + FL_HAVE + 2]
    jb .r
    ja .read
    cmp ax, [bx + FL_HAVE]
    jbe .r
.read:
    push ax
    push dx
    call fi_block
    jc .bad
    push bx                     ; (a refresh between two reads looks at the keys once in four)
    call fi_keysnow
    pop bx
    cmp byte [fi_quit], 0
    jne .left
    push bx
    inc word [fi_done]          ; the light comes up by what has been read
    cmp byte [fi_glow], 16
    jae .full
    mov ax, 11
    mul word [fi_done]
    div word [fi_blocks]
    add al, 5
    cmp al, 15
    jbe .g
    mov al, 15
.g:
    mov [fi_glow], al
    cmp byte [fi_lit], 0
    je .full
    mov dx, 50
    call fi_setfade
.full:
    call fi_look
    pop bx
    pop dx
    pop ax
    jmp fi_need
.left:                          ; (Esc)
    mov byte [fi_err], FIE_NONE
.bad:
    pop dx
    pop ax
    stc
    ret
.r:
    clc
    ret

; -----------------------------------------------------------------------------
; fi_ahead - one read of the next scene's file, if it wants one and nothing moves that a second's pause would
; stop: the camera. CF = 1: there was none to make
; -----------------------------------------------------------------------------
fi_ahead:
    mov al, [fi_next]
    cmp al, 0FFh
    je .no
    mov ah, [fi_cact]
    or ah, [fi_man]
    or ah, [fi_stand]
    jnz .no
    call fi_filerec
    call fi_whole
    jnc .no
    cmp word [bx + FL_SEG], 0
    jne .rd
    mov ax, [fi_file]           ; (what is on the card is not wanted packed any more)
    mov [fi_was], ax
    call fi_room
    jc .no
.rd:
    call fi_block
    pushf
    call fi_again
    popf
    jc .no                      ; (it is asked again at the change, where a refusal is an answer)
    ret
.no:
    stc
    ret

; fi_whole - is the file at BX in memory, all of it? CF = 1: no. Keeps BX
fi_whole:
    cmp word [bx + FL_SEG], 1
    jc .r
    mov ax, [bx + FL_HAVE]
    mov dx, [bx + FL_HAVE + 2]
    sub ax, [bx + FL_SIZE]
    sbb dx, [bx + FL_SIZE + 2]
.r:
    ret

; fi_look - between two reads: nobody has looked at the clock for longer than it goes, so it
; begins again, and a refresh is made of the picture that is up
fi_look:
    call fi_again
    cmp byte [fi_lit], 0
    je .r
    call fi_frame
    jmp fi_start
.r:
    ret

; -----------------------------------------------------------------------------
; fi_poll - called between a loader's pieces, a piece about 9,000 clocks: the refresh whose
; blank is near is made. While the screen is dark, the sound alone. Keeps every
; register
; -----------------------------------------------------------------------------
FI_PIECE    equ 2600            ; PIT counts
fi_poll:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    push es
    call fi_clock
    cmp byte [fi_lit], 0
    je .dark
.look:
    cmp ax, [fi_near]
    jb .unit
    call fi_frame
.more:                          ; (a step may have taken all there was: the blank's work comes before the caller's, then)
    call fi_clock
    jmp .look
.unit:
    call fi_unit
    or al, al
    jnz .more
    jmp short .r
.dark:
    cmp ax, FT_REF
    jb .r
    mov ax, [fi_clk]
    mov [fi_base], ax
    call fi_sound
.r:
    pop es
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; -----------------------------------------------------------------------------
; fi_enter - the scene AL, from black: its file's chunks run. CF = 1: it could not be read, or
; is not one. On the way out everything is on the card, the clips may move
; and the script stands at its first command
; -----------------------------------------------------------------------------
fi_enter:
%ifdef FI_CARDS                 ; (the show goes on, with another: pcshow.inc)
    call pc_deck
    mov byte [fi_err], FIE_DISK
    mov word [fi_near], FT_REF - FI_PIECE
%else
    mov [fi_scene], al
    call fi_filerec
    mov [fi_file], bx
    mov byte [fi_err], FIE_DISK
    mov byte [fi_lit], 0
    mov byte [fi_clips], 0
    mov byte [fi_play], 0
    mov byte [fi_made], 0
    mov byte [fi_plated], 0
    mov word [fi_near], FT_REF - FI_PIECE
    mov word [fi_sleft], 0
%endif
    call fi_room                ; (its claim, if it has none)
    jc .bad0
    mov ax, 1024
    xor dx, dx
    call fi_need
    jc .bad1
    xor ax, ax
    xor dx, dx
    call fi_seg
    jc .bad1
    mov es, dx
    cmp word [es:0], 'FS'
    jne .bad1
    cmp word [es:2], 'C1'
    jne .bad1
    cmp byte [es:4], 1
    jne .bad1
    mov cl, [es:FF_NCHUNK]
    mov [fi_nch], cl
    cmp cl, 40
    ja .bad1
    push bx
    call fi_scroom              ; (and the scene's, as large as this one wants it)
%ifdef FI_CARDS
    call pc_keep
%endif
    pop bx
    jc .bad0
    xor ax, ax                  ; (the file may have moved for it)
    xor dx, dx
    call fi_seg
    mov es, dx
    mov al, FE_SIZE
    mul byte [fi_nch]
    mov cx, ax
    push ds                     ; the table comes here
    push es
    pop ds
    pop es
    push es
    mov si, FF_HDR
    mov di, fi_table
    cld
    rep movsb
    pop ds
    mov word [fi_ent], fi_table
.chunk:
    cmp byte [fi_nch], 0
    je .done
    call fi_chunk
    jc .bad1
    dec byte [fi_nch]
    add word [fi_ent], FE_SIZE
    jmp .chunk
.done:
%ifndef FI_CARDS
    cmp byte [fi_lit], 0
    je .bad1                    ; (never shown)
    mov byte [fi_made], 1       ; (every clip may be drawn now, and the camera go anywhere)
    mov es, [fi_sc]
    mov byte [fi_next], 0FFh    ; the scene that follows, if the script names one and it is here
    mov si, [es:FH_NEXT]
    or si, si
    jz .nn
    call fi_named
    jc .nn
    cmp al, [fi_scene]
    je .nn
    mov [fi_next], al
.nn:
%endif
    clc
    ret
.bad0:
    mov byte [fi_err], FIE_MEM
.bad1:
    stc
    ret

; -----------------------------------------------------------------------------
; fi_room - the file at BX has a claim: its own, or one it gets now; when there is no room for it, that
; of another file is given up - the one that was on the card, first. CF = 1: none. Keeps BX
; -----------------------------------------------------------------------------
fi_room:
    cmp word [bx + FL_SEG], 0
    jne .r
.try:
    call fi_paras
    jc .r
    call fi_want
    jc .less
    mov [bx + FL_SEG], dx
    xor ax, ax
    mov [bx + FL_HAVE], ax
    mov [bx + FL_HAVE + 2], ax
    mov [fi_rfile], ax
    clc
.r:
    ret
.less:
    call fi_shed
    jnc .try
    ret

; fi_shed - a file's claim given up, not that of the one at BX. CF = 1: there is none. Keeps BX
%ifdef FI_CARDS
fi_shed equ pc_shed
%else
fi_shed:
    mov si, [fi_was]
    or si, si
    jz .walk
    cmp si, bx
    je .walk
    cmp word [si + FL_SEG], 0
    jne .it
.walk:
    mov si, fi_files + (FI_FMAX - 1) * FL_SIZEOF    ; (the last ones first)
.l:
    cmp si, bx
    je .n
    cmp word [si + FL_SEG], 0
    jne .it
.n:
    sub si, FL_SIZEOF
    cmp si, fi_files
    jae .l
    stc
    ret
.it:
    xor dx, dx
    xchg dx, [si + FL_SEG]
    call OSAPI_MEM_FREE
    clc
    ret
%endif

; fi_want - AX = paragraphs: DX = a claim of them, that may move (SPEC.md 66: the heap is too full for holes).
; CF = 1: refused. Keeps BX. Whoever has a segment of ours in a register asks for it anew after this
fi_want:
    push bx
    mov bl, MEMP_CLAIM
    call OSAPI_MEM_P
    jc .r
    mov ax, fi_moved
    call OSAPI_MEM_MOVABLE
    clc
.r:
    pop bx
    ret

; fi_moved - the kernel moved a claim of ours, from BX to DX: every word that is it, or that lies in it
fi_moved:
    push ax
    push cx
    push si
    mov si, fi_files + FL_SEG
    mov cx, FI_FMAX
.f:
    cmp [si], bx
    jne .fn
    mov [si], dx
.fn:
    add si, FL_SIZEOF
    loop .f
    cmp [fi_work], bx
    jne .w
    mov [fi_work], dx
.w:
    mov ax, dx
    sub ax, bx                  ; AX = how far (real mode: a selector does not change)
%ifdef FI_CARDS
    mov si, dk_sc
    call .deck
    mov si, dk_sc + 2
    call .deck
    cmp [ld_sc], bx
    jne .shown
    mov [ld_sc], dx
    mov si, ld_rseg
    mov cx, FT_RSEGS
    call .all
.shown:
%endif
    cmp [fi_sc], bx
    jne .s
    mov [fi_sc], dx
    mov si, fi_rseg
    mov cx, FT_RSEGS
    call .all
.s:
    cmp [fi_sndc], bx
    jne .r
    mov [fi_sndc], dx
    mov si, fi_bank
    mov cx, FI_SONGMAX + 1
    call .all
    mov si, fs_pseg             ; (and what the sound has of them)
    mov cx, 2
    call .all
    mov si, fs_cseg
    mov cx, 3
    call .all
.r:
    pop si
    pop cx
    pop ax
    ret
.all:
    cmp word [si], 0
    je .an
    add [si], ax
.an:
    inc si
    inc si
    loop .all
    ret
%ifdef FI_CARDS
.deck:
    cmp [si], bx
    jne .dn
    mov [si], dx
.dn:
    ret
%endif
    times -(fs_mseg != fs_pseg + 2 || fs_hseg != fs_cseg + 2 || fs_nseg != fs_cseg + 4) db 0

; fi_scroom - the scene's claim holds what the header at ES:0 asks for, the head's bytes and the cels'
; behind them: [ld_sc], and a segment a piece of 65,024 bytes in [fi_rseg]. It never shrinks. CF = 1: no
; room. BX = the scene's file, whose claim stays
fi_scroom:
    mov ax, [es:FF_RAM]
    mov dx, [es:FF_RAM + 2]
    cmp dx, 4
    cmc
    jc .r
    add ax, 15
    adc dx, 0
    mov cx, 4
.s:
    shr dx, 1
    rcr ax, 1
    loop .s
    mov dx, [es:FF_STORE]
    mov cl, 4
    shr dx, cl
    mov [ld_store], dx          ; paragraphs of head
    add ax, dx
    cmp ax, [ld_scp]
    jbe .have
.try:
    push ax
    xor dx, dx                  ; (nothing in it is wanted: given back and claimed anew)
    mov [ld_scp], dx
    xchg dx, [ld_sc]
    or dx, dx
    jz .new
    call OSAPI_MEM_FREE
.new:
    call fi_want
    pop ax
    jnc .got
    push ax
    call fi_shed
    pop ax
    jnc .try
    ret
.got:
    mov [ld_sc], dx
    mov [ld_scp], ax
.have:
    mov di, ld_rseg
    mov ax, [ld_store]
    mov cx, FT_RSEGS
.p:
    push ax
    push cx
    push di
    push es
    mov word [di], 0
    cmp ax, [ld_scp]
    jae .none
    mov dx, [ld_sc]
    xor cx, cx
    mov bl, SEG_SUB
    call OSAPI_SEG
    pop es
    pop di
    push di
    push es
    mov [di], dx
.none:
    pop es
    pop di
    pop cx
    pop ax
    inc di
    inc di
    add ax, FT_RSEGP
    loop .p
    clc
.r:
    ret

; fi_begins - what is seen first is made: the clips begin, and the script, while the rest is still to come
fi_begins:
    mov es, [fi_sc]
    mov si, [fi_oclip]
    mov cl, [fi_nclip]
    or cl, cl
    jz .c0
.cl:
    mov al, [es:si + CL_HOLD0]
    mov [es:si + CL_HOLD], al
    mov bx, si
    call fi_wake
    add si, CL_SIZE
    dec cl
    jnz .cl
.c0:
    mov byte [fi_clips], 1
    mov byte [fi_play], 1
..@fi_t_go:
    clc
    ret

; fi_chunk - the chunk at [fi_ent]. CF = 1: no
fi_chunk:
    mov di, [fi_ent]
    cmp byte [fi_quit], 0       ; (Esc, while the first view is up)
    je .stay
    mov byte [fi_err], FIE_NONE
    stc
    ret
.stay:
%ifdef FI_CARDS
    call pc_other               ; (another card was asked for)
    jc .r
    cmp byte [di + FE_KIND], FK_GO
    jne .ngo
    cmp byte [pc_now], 0
    je .hid
    jmp fi_begins
.hid:                           ; (nobody sees it: pc_run shows it when its time has come)
    clc
    ret
.ngo:
%else
    cmp byte [di + FE_KIND], FK_GO
    je fi_begins
%endif
    cmp byte [di + FE_KIND], FK_PLATED
    jne .npl
    mov byte [fi_plated], 1
    clc
    ret
.npl:
    cmp byte [di + FE_KIND], FK_SHOW
    jne .data
%ifdef FI_CARDS
    cmp byte [pc_now], 0
    je .hid
    jmp pc_shown
%else
    jmp fi_first
%endif
.data:
    mov bx, [fi_file]
    mov ax, [di + FE_OFF]
    mov dx, [di + FE_OFF + 2]
    add ax, [di + FE_PLEN]
    adc dx, 0
    push di
    call fi_need
    pop di
    jc .r
    mov ax, [di + FE_OFF]
    mov dx, [di + FE_OFF + 2]
    call fi_seg
    jc .r
    mov cx, [di + FE_PLEN]
    mov ax, [di + FE_ULEN]
    push si
    mov es, [fi_work]           ; where to: the head to its place, the lists and the pixels to theirs in the buffer
    mov bl, [di + FE_KIND]
    mov bh, [di + FE_PACKED]
    xor di, di
    cmp bl, FK_HEAD
    jne .w
    mov es, [ld_sc]             ; (its room is what its file's header said)
.w:
    cmp bl, FK_PLATE
    je .go
    mov si, [fi_ent]
    mov di, [si + FE_ARG]
.go:
    pop si
    push di                     ; (is there room? A file may be anybody's)
    add di, ax
    pop di
    jc .bad
    push bx
    push ax
    push di
    or bh, bh
    jz .raw
    mov bp, dx
    mov dx, ax
    push bp
    push ax
    mov ax, 32000               ; (its tables are made before it looks at the clock)
    call mk_pay
    pop ax
..@fi_t_unz0:
    call fpk_unpack
..@fi_t_unz1:
    pop bp
    jmp short .got
.raw:
    push ds
    mov ds, dx
    cld
    rep movsb
    pop ds
    clc
.got:
    pop di
    pop ax
    pop bx
    jc .r
    cmp bl, FK_PLATE
    je fi_plate
    cmp bl, FK_PAL
    je fi_pal
    cmp bl, FK_BUILD
    je .build
    cmp bl, FK_PIX
    clc
    jne .r                      ; (the head: when the colours are there; a list: when all of them are)
    mov [mk_pix], di
    jmp fi_program
.build:                         ; the program, behind three words: where the other lists will be
    mov es, [fi_work]
    mov ax, [es:0]
    mov [mk_skip], ax
    mov ax, [es:2]
    mov [mk_cnt], ax
    mov word [mk_ctl], 6
    clc
    ret
.bad:
    stc
.r:
    ret

; -----------------------------------------------------------------------------
; fi_pal - the colours are in the buffer, as fspack.py's `colours` coded them: a block of so many moods, frames, colours and three
; after another, its four counts run through in an order of its own, and maybe as differences to the frame
; before, or the mood. They go to their place behind the head
; -----------------------------------------------------------------------------
fi_pal:
    mov es, [ld_sc]
    mov bx, [es:FH_OPAL]
    mov cx, [es:FH_NPAL]
    mov di, [es:FH_OCOL]
    xor si, si                  ; SI = the next byte
.b:
    push cx
    mov ax, 3                   ; how far a step of each of the four is
    mov word [fi_pst + 6], 1
    mov [fi_pct + 6], ax
    mov [fi_pst + 4], ax
    mov dl, [es:bx + 2]
    xor dh, dh
    mov [fi_pct + 4], dx
    mul dl
    mov [fi_pst + 2], ax        ; (a frame)
    mov dl, [es:bx + 1]
    mov [fi_pct + 2], dx
    mul dx
    mov [fi_pst], ax            ; (a mood)
    mov dl, [es:bx]
    xor dh, dh
    mov [fi_pct], dx
    mul dx
    mov [fi_psz], ax
    mov al, [es:bx + 3]         ; the order, the outermost first, two bits each
    mov dx, [es:bx + 4]
    push dx
    push bx
    push di
    mov bp, fi_pn1
    mov cx, 4
.o:
    push cx
    mov bl, al
    and bx, 3
    shl bx, 1
    mov dx, [fi_pct + bx]
    mov [ds:bp], dx
    mov dx, [fi_pst + bx]
    mov [ds:bp + 2], dx
    add bp, 4
    shr al, 1
    shr al, 1
    pop cx
    loop .o
    mov cx, [fi_pn1]
.l1:
    push cx
    push di
    mov cx, [fi_pn1 + 4]
.l2:
    push cx
    push di
    mov cx, [fi_pn1 + 8]
.l3:
    mov ax, [fi_pn1 + 12]
    mov dl, 48
    mul dl
    add ax, 220
    call mk_pay
    push cx
    push di
    mov cx, [fi_pn1 + 12]
    mov dx, [fi_pn1 + 14]
    push ds
    mov ds, [fi_work]
.l4:
    mov al, [si]
    inc si
    mov [es:di], al
    add di, dx
    loop .l4
    pop ds
    pop di
    add di, [fi_pn1 + 10]
    pop cx
    loop .l3
    pop di
    add di, [fi_pn1 + 6]
    pop cx
    loop .l2
    pop di
    add di, [fi_pn1 + 2]
    pop cx
    loop .l1
    pop di
    pop bx
    pop dx
    test dl, 2                  ; differences to the frame before...
    jz .nf
    push di
    mov cx, [fi_pct]
.m:
    push cx
    push di
    mov ax, [fi_pst + 2]
    mov cx, [fi_pst]
    call .sum
    pop di
    add di, [fi_pst]
    pop cx
    loop .m
    pop di
.nf:
    test dl, 1                  ; ...or to the mood
    jz .nm
    push di
    mov ax, [fi_pst]
    mov cx, [fi_psz]
    call .sum
    pop di
.nm:
    add di, [fi_psz]
    add bx, 5
    pop cx
    dec cx
    jnz .b
    jmp short fi_head
.sum:                           ; CX bytes at DI, each from AX on the sum of it and the one AX before it
    sub cx, ax
    jbe .sr
    push bx
    mov bx, ax
.s:
    test cl, 127
    jnz .sn
    call fi_poll
.sn:
    mov al, [es:di]
    add [es:di + bx], al
    inc di
    loop .s
    pop bx
.sr:
    ret

; -----------------------------------------------------------------------------
; fi_head - the head is in the scene's segment: its words here, the flicker's tables made (every level of
; every colour that follows the fire: 8 b + (g - b) x level, + 4, / 8), everything at its start
; -----------------------------------------------------------------------------
fi_head:
    mov es, [ld_sc]
    cmp word [es:0], 'FS'
    jne fi_chunk.bad
    mov ax, [es:FH_OLIST]       ; (what fimake.inc fills)
    mov [mk_list], ax
%ifdef FI_CARDS
    mov ax, [ld_vat]
%else
    mov ax, 80
    mul word [es:FH_LINES]
%endif
    mov [mk_vat], ax
    xor ax, ax
    mov [mk_rat], ax
    mov [mk_rs], al
    mov [mk_ncel], ax
    mov di, [es:FH_OCEL]        ; (a step that is not made yet has no cels' list: fi_plan)
    mov cx, [es:FH_OCOL]
    sub cx, di
    shr cx, 1
    cld
    rep stosw
%ifdef FI_CARDS                 ; (what the show has of it waits until it is shown: .show)
    mov ax, [es:FH_OCLIP]
    mov [ld_oclip], ax
    jmp .flick
%endif
.show:
    mov ax, [es:FH_LINES]
    sub ax, FI_VIEW
    mov [fi_last], ax
    mov ax, [es:FH_OSEG]
    mov [fi_oseg], ax
    mov ax, [es:FH_OCLIP]
    mov [fi_oclip], ax
    mov [fi_uclip], ax
    mov al, CL_SIZE
    mul byte [es:FH_NCLIP]
    add ax, [fi_oclip]
    mov [fi_eclip], ax
    mov al, [es:FH_NSEG]
    mov [fi_nseg], al
    mov al, [es:FH_NCLIP]
    mov [fi_nclip], al
    mov ax, [es:FH_OSCR]
    mov [fi_scr0], ax
    mov [fi_scr], ax
    mov ax, [es:FH_SA]
    mov [fi_sa], ax
    mov ax, [es:FH_SB]
    sub ax, FI_VIEW
    mov [fi_sb200], ax
%ifdef FI_CARDS
    mov bx, [pc_line]
%else
    mov bx, [es:FH_LINE0]
%endif
    mov [fi_cam], bx
    mov [fi_scam], bx
    mov dl, [es:FH_SPLIT]
    mov [fi_split], dl
    or dl, dl
    jz .z                       ; (no split: no zone)
    add ax, [fi_sa]
    shr ax, 1
    mov dl, 1
    cmp bx, ax
    jb .z
    inc dx
.z:
    mov [fi_zone], dl
    xor ax, ax
    mov [fi_zwait], al
    mov [fi_ma], ax
    mov [fi_mb], ax
    mov [fi_mix], al
    mov [fi_blk], al
    mov [fi_cact], al
    mov [fi_man], al
    mov [fi_qn], al             ; (the queue, the lists: empty)
    mov [fi_qh], al
    mov [fi_dn], al
    mov [fi_pn], al
%ifdef FI_CARDS
    jmp .segs
.flick:
%endif
    ; the flicker
    cld
    mov si, [es:FH_OFLK]
    mov cx, [es:si]
    inc si
    inc si
    jcxz .flx
.fl:
    push cx
    push si
    mov cx, [es:si + 6]         ; bytes a level
    mov bp, cx
    mov di, [es:si]
    mov bx, [es:si + 4]
    mov si, [es:si + 2]
.ch:
    push di
    push cx
    mov ax, 900
    call mk_pay
    mov al, [es:si]
    mov dl, [es:bx]
    sub dl, al
    mov ah, al
    mov al, 128                 ; AX = the value, a half more
    mov dh, dl
    xor dl, dl
    sar dx, 1
    sar dx, 1
    sar dx, 1                   ; DX = an eighth of the way
    mov cx, 9
.lv:
    mov [es:di], ah
    add di, bp
    add ax, dx
    loop .lv
    inc si
    inc bx
    pop cx
    pop di
    inc di
    loop .ch
    pop si
    pop cx
    add si, 8
    loop .fl
.flx:
%ifdef FI_CARDS
    clc
    ret
%endif
.segs:
    mov si, [fi_oseg]
    mov cl, [fi_nseg]
.s:
    mov ax, [es:si + SG_PHASE]
    add ax, [fi_now]
    mov [es:si + SG_DUE], ax
    xor ax, ax
    mov [es:si + SG_POS], al
    mov [es:si + SG_FRESH], ax  ; (and SG_Q)
    cmp byte [es:si + SG_KIND], 1
    jne .cur
    mov bx, [es:si + SG_OSEQ]
    mov al, [es:bx]
    mul word [es:si + SG_STRIDE] ; (over 255 where a stretch has over 85 colours)
.cur:
    mov [es:si + SG_CUR], ax
    add si, SG_SIZE
    dec cl
    jnz .s
    call fi_dlist
    mov si, [fi_oclip]
    mov cl, [fi_nclip]
    or cl, cl
    jz .r
    xor bx, bx
.c:
    mov [es:si + CL_NO], bx
    mov ax, [fi_now]
    mov [fi_ct + bx], ax
    inc bx
    inc bx
    xor ax, ax
    mov [es:si + CL_PEND], al
    mov [es:si + CL_G], ax      ; (and CL_T)
    mov [es:si + CL_QN], ax     ; (and CL_ONE)
    mov byte [es:si + CL_SEQ], 0FFh
    mov byte [es:si + CL_HOLD], 0FFh
    add si, CL_SIZE
    dec cl
    jnz .c
.r:
    clc
    ret

; -----------------------------------------------------------------------------
; fi_first - the first view and what moves in it are on the card: it is shown, and the light comes up
; ([fi_glow]: all the way, or as far as the disk has been read)
; -----------------------------------------------------------------------------
fi_first:
%ifdef FI_CARDS
    call pc_deal
%endif
    mov es, [fi_sc]
    mov byte [fi_fade], 0
    call fi_tables
    call fi_touch
    call fi_vwait
    call fi_sync
    mov ax, [fi_cam]
    not ax
    mov [fi_camwr], ax
    call fi_sound
    call fi_start
    call fi_vwait
    call fi_sync
    call fi_sound
    mov byte [fi_lit], 1
    mov al, [fi_glow]
    mov dx, 50
    call fi_setfade
..@fi_t_shown:
%ifndef FI_CARDS                ; (pc_shown has that)
    cmp byte [fi_begun], 0      ; THE FIRST SCENE: all that is wanted of the disk is read now, by the first view,
    jne .r                      ; alive already; then the music begins, and goes on while the rest is made
    mov byte [fi_begun], 1
    mov bx, [fi_file]
    mov ax, [bx + FL_SIZE]
    mov dx, [bx + FL_SIZE + 2]
    call fi_need
    jc .no
    call fi_loadsongs
    call fi_again
    call fi_music
    mov byte [fi_glow], 16
    mov al, 16
    mov dx, 73
    call fi_setfade
..@fi_t_music:
%endif
.r:
    clc
.no:
    ret

; -----------------------------------------------------------------------------
; fi_plate - AX bytes of picture at the work buffer's start, a byte a pixel, to the four planes, the first
; line the chunk's
; -----------------------------------------------------------------------------
fi_plate:
    mov cl, 6
    shr ax, cl
    mov bl, 5
    div bl                      ; (320 bytes a line)
    xor ah, ah
    mov [fi_pln], ax
    mov di, [fi_ent]
    mov ax, [di + FE_ARG]
    mov dx, 80
    mul dx
%ifdef FI_CARDS
    add ax, [ld_page]
%endif
    mov [fi_pto], ax
    mov byte [fi_pmsk], 1
    mov word [fi_pfrom], 0
.plane:
    mov cx, [fi_pln]
    mov si, [fi_pfrom]
    mov di, [fi_pto]
    jcxz .r
.line:
    test cl, 3
    jnz .same
    call fi_poll
.same:
    push cx
    mov dx, 3C4h                ; (each time: the poll may have used them)
    mov al, 2
    mov ah, [fi_pmsk]
    out dx, ax
    mov es, [fi_vseg]
    push ds
    mov ds, [fi_work]
    mov cx, 10
.px:
%rep 8
    movsb
    add si, 3
%endrep
    loop .px
    pop ds
    pop cx
    loop .line
    inc word [fi_pfrom]
    shl byte [fi_pmsk], 1
    cmp byte [fi_pmsk], 16
    jb .plane
.r:
    clc
    ret
