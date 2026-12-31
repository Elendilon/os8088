; =============================================================================
; os8088 - apps/flipper/ffocs.inc - WHAT EIGHT WAYS SOUNDS LIKE (FLIPPER-SPEC 120.12): which
; effect an event has, the noises no event makes, which song plays, and in which of its two
; dresses. The music and the map are surf/music's (SFX.md); the stings are the file's (FFU_EVM).
;
; THE SONG IS THE STATE'S, as 640K's is (FLIPPER-SPEC 28): one number a change, and the spine
; cuts away from the table's own and comes back to where it was. THE MUSIC DIVES WITH THE
; BALL: under the water, a fifth of a second and more, the other dress, heard at the next bar.
; =============================================================================
; ffos_sfx - FFTH_SFX: event AH, argument AL; DX = its effect and priority. sfx.map's NAME<k>+
; is the argument's (bit 7), and its after=NAME waits till the channel is idle (bit 6)
ffos_sfx:
    test dh, 0C0h
    jz .r
    test dh, 40h
    jnz .after
    add dl, al
    and dh, 3Fh
.r:
    ret
.after:
    mov [ffe_fxl], dl
    mov dl, 0FFh
    ret

; ffos_event - AH = an event (FFTH_EVENT): THE EXTRA BALL IS PLAYED, so the one that was lost
; has no sting (its event is the step before last). Keeps every register
ffos_event:
    cmp ah, FFEV_BALL
    jne .r
    mov byte [ffe_mus], FFUC_NONE
.r:
    ret

; ffos_flip - FFTH_FLIPDN: a flipper's key went down, BX = 2 x FFSO_*, AH the keys that did.
; Both at once: the right one's
ffos_flip:
    test ah, FFI_RIGHT
    jz .r
    mov bx, 2 * FFSO_FLIPR
.r:
    jmp ffe_ownfx

; -----------------------------------------------------------------------------
; ffos_sound - FFTH_MUSWANT, once a frame, behind all its events said (oshow.py's ears() and
; music()): a step of the pelican's breath; three seconds of the ball's own, two, one; an edge
; that has nearly got it; a mode's last five seconds; a clip's own at its frame; the song and
; its dress. Clobbers all but DS
; -----------------------------------------------------------------------------
ffos_sound:
    cmp byte [ffe_attr], 0
    je .game
    mov byte [ffe_fit], 1       ; (attract: the table's own, as it is heard from below)
    jmp ffoq_image
.game:
    cmp byte [ffe_long], 0      ; (a long image: the next one's. All of it goes by the model's clock)
    je .tell
    ret
.tell:
    call ffow_tell              ; (the displays' part had no time for its look)
    xor cx, cx                  ; THE PELICAN: 1 to 6, 0 none
    cmp byte [ffs_state], FFST_WAIT
    jne .p1
    cmp [ffs_charge], cx
    je .p1
    call ffow_val.breath
    xchg cx, ax
.p1:
    mov ax, cx
    xchg cx, [ffos_puff]
    cmp ax, cx
    jbe .air
    mov bx, FFOX_BREATH - 1
    add bx, ax
    call .fx
.air:
    mov ax, 9                   ; THE BALL'S: the seconds begun, 9 where it does not count
    cmp byte [ffs_state], FFST_PLAY
    jne .a1
    cmp byte [ffs_wet], 2
    jne .a1
    call ffow_deep
    jbe .a1
    xor dx, dx
    call ffow_val.air
.a1:
    mov cx, ax
    xchg cx, [ffos_air]
    cmp ax, cx
    jae .edge
    cmp al, 3
    ja .edge
    mov bx, FFOX_AIR - 1
    add bx, ax
    call .fx
.edge:
    mov ax, [ffq + FFQ_NIP]     ; AN EDGE has had it a quarter of what it wants
    shr ax, 1
    shr ax, 1
    mov dx, [ffs_nip]
    mov cx, dx
    xchg cx, [ffos_nip]
    cmp dx, ax
    jbe .last
    cmp cx, ax
    ja .last
    mov bx, FFOX_EDGE
    call .fx
.last:
    mov ax, [ffs_hang_t]        ; A MODE'S LAST SECONDS, each as it begins
    or ax, ax
    jnz .l1
    mov ax, [ffs_sun_t]
.l1:
    mov cx, ax
    xchg cx, [ffos_secs]
    cmp ax, cx
    je .clip
    dec ax
    cmp ax, 50
    jae .clip
    inc ax
    mov cl, 10
    div cl
    or ah, ah
    jnz .clip
    mov bx, FFOX_LAST
    call .fx
.clip:
    xor ax, ax
    cmp [ffs_clip], ax
    je .c1
    call ffow_clip              ; A CLIP'S OWN: AH = its frame, AL = which it is
    or al, al
    jz .c0
    push ax
    mov ax, 12
    mul dx
    div word [ffe_rate]
    pop dx
    mov ah, al
    mov al, dl
    jmp short .c1
.c0:
    xor ah, ah
.c1:
    cmp ax, [ffos_frame]
    je .song
    mov [ffos_frame], ax
    or al, al
    jz .song
    mov si, ffos_at
    mov cx, FFOS_NAT
.c:
    cmp ax, [si]
    je .c2
    inc si
    inc si
    loop .c
    jmp short .song
.c2:
    sub si, ffos_at
    shr si, 1
    lea bx, [si + FFOX_CLIP]
    call .fx
.song:
    ; THE DRESS: deep, by a loose ball, a held one or one that sinks, for 0.18 s and more
    mov al, [ffs_state]
    cmp al, FFST_OVER           ; (over: the tide has gone out)
    je .out
    cmp al, FFST_PLAY
    jne .d1
    cmp byte [ffs_wet], 2
    je .deep
    jmp short .dry
.d1:
    cmp al, FFST_CARRY
    jne .d2
    cmp byte [ffs_path], FFOP_FLAT
    je .deep
    jmp short .dry
.d2:
    cmp al, FFST_HOLD
    jne .dry
    cmp word [ffs_y + 2], FFOS_LOW >> 16
    jb .dry
    ja .deep
    cmp word [ffs_y], FFOS_LOW & 0FFFFh
    ja .deep
.dry:
    mov word [ffos_deep], 0
    xor al, al
    jmp short .fit
.deep:
    mov ax, [ffos_deep]
    cmp ax, 200                 ; (as long as it likes)
    jae .low
    add ax, [ffow_dt]
    mov [ffos_deep], ax
    mov dx, ax                  ; 18 hundredths of a second: tenths x 9 / 5
    mov al, 9
    mul byte [ffq + FFQ_TENTH]
    mov cl, 5
    div cl
    xor ah, ah
    cmp dx, ax
    mov al, 0
    jbe .fit
.low:
    mov al, 1
.fit:
    mov [ffe_fit], al
    mov al, FFOZ_HANG
    cmp word [ffs_hang_t], 0
    jne .cut
    mov al, FFOZ_SUN
    cmp word [ffs_sun_t], 0
    jne .cut
.own:
    mov al, FFOZ_TABLE
.cut:
    cmp al, [ffe_mwl]
    je .r
    mov [ffe_mwl], al
    mov [ffe_mus + 1], al
.r:
    ret
.out:
    mov word [ffos_deep], 0
    mov byte [ffe_fit], 1
    jmp short .own
.fx:                            ; the effect BX of the ones no event has
    shl bx, 1
    jmp ffe_ownfx
FFOS_LOW    equ 320 * 307       ; line 320 (oshow.py's own)

; a clip and its frame, from 0: sfx.map's rows with an @, in its order (tools/ffsurfshow.py)
%macro FFOS_AT 2-*
 %assign ffos_c FFOH_%1
 %rep %0 - 1
  %rotate 1
    db ffos_c, %1
 %endrep
%endmacro
    align 2, db 0
ffos_at:
    FFOS_AT GONDOLA, 6, 18, 21, 27
    FFOS_AT SPOUT, 8
    FFOS_AT GOLD, 2, 6
    FFOS_AT PEARL, 5, 6, 7, 11
    FFOS_AT SCOOP, 6
    FFOS_AT HOOK, 6, 11
    FFOS_AT FLAT, 27
FFOS_NAT    equ ($ - ffos_at) / 2
