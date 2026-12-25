; =============================================================================
; os8088 - apps/postcard/pcshow.inc - THE CARDS, one after another (docs/POSTCARD-SPEC.md 8.6)
;
; %included by apps/postcard/fimain.inc under FI_CARDS. There are two DECKS, each a page of video memory (0 and 19,200), half of what lies behind
; both pages for its cels, and a claim for its head and the rest of its cels. One is shown: its words are Fireside's, fi_sc, fi_rseg and what
; fi_head.show reads out of its head. The other is the loader's: ld_*. pc_deal turns the page: the loader's deck is the shown one's from then on.
;
; Under a song nothing is read, for a read stops the music (fiload.inc fi_hook). So, a card at a time:
;   while its song plays    the next card is unpacked and made on the other page (fi_enter, with [pc_now] = 0)
;   the song is over        in that silence the file of the card after the next is read, if it is not in memory yet, by the card that is up;
;                           then the light goes
;   it is dark              the page is turned, the light comes up, the next song begins
; =============================================================================

PC_DARK     equ 50              ; units a sixteenth of the light, as fast as the colours can follow: 1.1 s
PC_QUIET    equ 5400            ; refreshes a card has when there is no music: 90 s

; pc_after - AL = a card: AL = the one that follows it
pc_after:
    inc al
    cmp al, [fi_nfile]
    jb .r
    xor al, al
.r:
    ret

; pc_deck - AL = the card that is to be made: the deck that is not shown is the loader's, and that card's file its file. BX = the file
pc_deck:
    mov [ld_scene], al
    call fi_filerec
    mov [fi_file], bx
    push bx
    mov byte [pc_ready], 0FFh
    mov al, [pc_deckno]
    xor al, 1
    mov [ld_deck], al
    mov word [ld_page], 0
    mov word [ld_vat], 2 * PC_PAGE
    mov bx, 0
    or al, al
    jz .d
    mov word [ld_page], PC_PAGE
    mov word [ld_vat], 2 * PC_PAGE + PC_CELS
    inc bx
    inc bx
.d:
    xor ax, ax                  ; (while the loader may change it, it is the loader's alone)
    xchg ax, [dk_sc + bx]
    mov [ld_sc], ax
    xor ax, ax
    xchg ax, [dk_scp + bx]
    mov [ld_scp], ax
    call pc_keep                ; (but it is known to fi_unclaim at once)
    pop bx
    ret

; pc_keep - the loader's claim into the decks' list, that it is moved and given back like the others. Keeps the flags, and BX
pc_keep:
    pushf
    push bx
    xor bx, bx
    cmp byte [ld_deck], bl
    je .d
    inc bx
    inc bx
.d:
    mov ax, [ld_sc]
    mov [dk_sc + bx], ax
    mov ax, [ld_scp]
    mov [dk_scp + bx], ax
    pop bx
    popf
    ret

; pc_deal - the loader's deck is the shown one from here on: its words, and all of it at its start
pc_deal:
    mov ax, [ld_sc]
    mov [fi_sc], ax
    push ds
    pop es
    mov si, ld_rseg
    mov di, fi_rseg
    mov cx, FT_RSEGS
    cld
    rep movsw
    xor ax, ax
    mov [fi_clips], al
    mov [fi_play], al
    mov [fi_sleft], ax          ; (a step that was under way is nobody's)
    mov [fi_uclip], ax
    mov al, [ld_scene]
    mov [fi_scene], al
    mov al, [ld_deck]
    mov [pc_deckno], al
    or al, al
    jz .p
    mov ax, 240
.p:
    mov [pc_line], ax
    mov byte [pc_ready], 0FFh
    mov ax, [fi_refs]
    mov [pc_since], ax
    mov es, [fi_sc]
    jmp fi_head.show

; pc_other - is a card asked for that is not the one that is being made? CF = 1: it is, and the making of this one ends. Clobbers AL
pc_other:
    mov al, [fi_goto]
    cmp al, 0FFh
    je .no
    cmp al, [ld_scene]
    je .no
    stc
    ret
.no:
    clc
    ret

; -----------------------------------------------------------------------------
; pc_shed - a file's claim given up for the one at BX: that of the card that is wanted latest. The last one that was made is shown
; next and read again in a whole round's time: it, then the one before it, and so on back. Never the one that is being
; unpacked. CF = 1: there is none. Keeps BX
; -----------------------------------------------------------------------------
pc_shed:
    mov cl, [fi_nfile]
    mov al, [ld_scene]
.l:
    push ax
    push bx
    push cx
    call fi_filerec
    mov si, bx
    pop cx
    pop bx
    pop ax
    cmp si, bx
    je .n
    cmp byte [pc_now], 0
    je .has
    cmp si, [fi_file]
    je .n
.has:
    cmp word [si + FL_SEG], 0
    jne .it
.n:
    or al, al
    jnz .d
    mov al, [fi_nfile]
.d:
    dec al
    dec cl
    jnz .l
    stc
    ret
.it:
    xor dx, dx
    xchg dx, [si + FL_SEG]
    call OSAPI_MEM_FREE
    clc
    ret

; pc_fetch - the file of the card AL is in memory, all of it. CF = 1: there is no room ([fi_err]), the disk would not, or Esc
pc_fetch:
    call fi_filerec
    call fi_whole
    jnc .r
    mov byte [fi_err], FIE_MEM
    call fi_room
    jc .r
    mov byte [fi_err], FIE_DISK
    mov ax, [bx + FL_SIZE]
    mov dx, [bx + FL_SIZE + 2]
    call fi_need
    jc .r
    mov byte [fi_err], FIE_NONE
.r:
    ret

; pc_shown - (fi_chunk's SHOW, for a card nobody waits to see made) its picture is there: up with the light; all that is wanted of the disk is
; read now, by the living picture; and then the music. CF = 1: no
pc_shown:
    call fi_first
    push word [fi_file]
    mov al, [ld_scene]
    call pc_fetch
    jc .no
    mov al, [ld_scene]
    call pc_after
    call pc_fetch
    jc .no
    pop word [fi_file]
    cmp byte [fi_begun], 0
    jne .on
    mov byte [fi_begun], 1
    call fi_loadsongs
    call fi_again
    call fi_music
..@fi_t_music:
    clc
    ret
.on:
    call fi_again
    call fi_goon
    clc
    ret
.no:
    pop ax
    stc
    ret

; pc_hush - no song: the one that plays ends here
pc_hush:
    xor dx, dx
    call fs_song
    call fi_sound               ; (its keys up)
    mov byte [fi_sil], 1
    ret

; pc_fall - the light goes
pc_fall:
    xor al, al
    mov dx, PC_DARK
    jmp fi_setfade

; pc_black - until it is dark, all of it. CF = 1: Esc
pc_black:
    call fi_run
    cmp byte [fi_quit], 0
    jne .q
    mov al, [fi_fade]
    cmp al, [fi_fadeto]
    jne pc_black
    cmp byte [fi_owed], 0
    jne pc_black
    call fi_run                 ; (the last of it is staged: it goes to the card)
    clc
    ret
.q:
    stc
    ret

; -----------------------------------------------------------------------------
; pc_run - THE SHOW, from the first card until the player leaves
; -----------------------------------------------------------------------------
pc_run:
    mov byte [pc_deckno], 1
    mov byte [pc_ready], 0FFh
    mov byte [fi_glow], 16
    xor al, al
    jmp short .dark
.asked:                         ; --- A CARD IS ASKED FOR, by its number, that does not lie ready
    call pc_hush
    call pc_fall
    call pc_black
    jc .r
    mov al, [fi_goto]
.dark:                          ; the card AL, from the dark: shown as soon as there is a picture, and the rest of it made by that
    mov byte [fi_goto], 0FFh
    mov byte [fi_lit], 0
    mov byte [fi_clips], 0
    mov byte [fi_play], 0
    mov word [fi_sleft], 0
    mov byte [pc_now], 1
    call fi_enter
    mov byte [pc_now], 0
    jnc .next
    cmp byte [fi_goto], 0FFh    ; (another one was asked for meanwhile)
    je .r
    cmp byte [fi_quit], 0
    je .asked
.r:
    ret
.next:                          ; --- THE NEXT ONE IS MADE, by the one that is shown
..@fi_t_ready:
    mov byte [fi_err], FIE_NONE
    mov al, [fi_scene]
    call pc_after
    cmp al, [fi_scene]
    je .wait                    ; (there is but one)
    call fi_enter
    jnc .made
    cmp byte [fi_goto], 0FFh
    je .r
    cmp byte [fi_quit], 0
    jne .r
    jmp .choice
.made:
    mov byte [fi_err], FIE_NONE
    mov al, [ld_scene]
..@fi_t_made:
    mov [pc_ready], al
.wait:                          ; --- and its song is listened to
    call fi_run
    cmp byte [fi_quit], 0
    jne .r
    cmp byte [fi_goto], 0FFh
    jne .choice
    cmp byte [fi_stand], 0
    jne .wait
    cmp byte [pc_skip], 0
    jne .turn
    cmp byte [fi_sil], 0
    jne .over
    call fi_heard
    jnc .wait
    mov ax, [fi_refs]           ; (no music: a while)
    sub ax, [pc_since]
    cmp ax, PC_QUIET
    jb .wait
.over:
    cmp byte [pc_ready], 0FFh
    jne .turn
    call fi_goon                ; (there is but one card)
    mov ax, [fi_refs]
    mov [pc_since], ax
    jmp .wait
.choice:
    cmp byte [fi_stand], 0
    je .going
    mov byte [fi_stand], 0
    call fs_resume
.going:
    mov al, [fi_goto]
    cmp al, [pc_ready]
    je .turn
    cmp al, [fi_scene]
    jne .asked
    mov byte [fi_goto], 0FFh    ; (it is there)
    cmp byte [pc_ready], 0FFh
    jne .wait
    jmp .next
.turn:                          ; --- THE PAGE IS TURNED
..@fi_t_turn:
    mov byte [pc_skip], 0
    mov byte [fi_goto], 0FFh
    call pc_hush
    mov al, [pc_ready]
    call pc_after
    call pc_fetch               ; (by the card that is up, alive still: the dark is no longer than the light's going and coming)
    jc .left
    call fi_again
..@fi_t_fall:
    call pc_fall
    call pc_black
    jc .left
    call fi_first
    call fi_begins
    call fi_goon
    jmp .next
.left:
    ret
