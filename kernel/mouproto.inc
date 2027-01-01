; =============================================================================
; kernel/mouproto.inc - THE MICROSOFT SERIAL PACKET, ONCE (SPEC.md 9.5)
;
; Three bytes off a 1200-baud UART become a signed dx, a signed dy and two
; button bits. It is thirty lines of bit-shuffling with two sign extensions in
; it, and it has TWO readers for the same reason `apps/dos/doscall.inc` has
; two hosts: `kernel/mouse.inc` decodes it for the desktop's pointer, and
; `kerndos/kdmouse.inc` decodes it for INT 33h on a machine where the kernel
; is not running (SPEC.md 96.45). Neither can call the other - one is a kernel
; ISR and the other is 96.40's image with no kernel under it - so what they
; share, they share as SOURCE.
;
; **IT IS THE ARITHMETIC AND NOTHING ELSE.** The phase machine, the port
; contest, the hot-plug drain and what to do with the answer are all the
; HOST's: the kernel has per-port arrays because a modem on the other port
; decodes independently (9.5), and `kern_dos` has one port because os8088
; settled which one before it handed over. Putting any of that in here would
; make the macro a second copy of the thing that differs rather than one copy
; of the thing that does not.
;
; WHY A MACRO AND NOT A PROC: the kernel's copy is inside `mou_byte`, in an
; ISR, and reached by fall-through from the phase machine above it; a `call`
; there would cost a return address on the shared mouse stack SPEC.md 9.10
; exists to keep shallow. It emits identical bytes in both hosts, and the
; kernel building BYTE-IDENTICAL across the extraction is what says so.
; =============================================================================

%ifndef MOUPROTO_INC
%define MOUPROTO_INC 1

; -----------------------------------------------------------------------------
; MOU_DECODE_MS - one complete Microsoft three-byte packet
; in:  DH = byte 0 (the one with bit 6 set), DL = byte 1, BL = byte 2
; out: AX = dx, signed; BX = dy, signed and POSITIVE IS DOWN; CL = the buttons
;      in `mouse_btn`'s own two bits - bit 0 left, bit 1 right
; clobbers: flags. DH and BL are spent (DL is only read).
;
; The two `cbw`s are the whole of the sign extension and they are why the
; halves are assembled into AL rather than into a word: the protocol sends
; eight-bit deltas split 2+6 across two bytes, so the byte has to be whole
; before its top bit means anything.
;
; The buttons land in `mouse_btn`'s order here rather than in the host,
; because this is the whole of what THIS protocol has to say about them - and
; the PS/2 packet already carries them in that order (SPEC.md 9.9.3), so a
; shared back end never has to know which mouse it is serving.
; -----------------------------------------------------------------------------
%macro MOU_DECODE_MS 0
    ; EACH DELTA IS ONE WORD SHIFT (kernel size pass 25): with the header in
    ; AH and the data byte in AL, `shl al, 2` drops the data byte's top two
    ; bits and `shr ax, 2` brings the header's low two in above its six - no
    ; mask, no `or`, and a shift count of 2 where the old form shifted by 4
    ; and by 6. Thirty-two bytes for forty-two, and ~172 clocks a packet for
    ; ~220 on the 8088 (each instruction at max(its clocks, 4 x its bytes)).
    ; Every (header, X byte) and (header, Y byte) pair was checked against
    ; the old form: AX, BX, CL and the flags out are the same
    mov cl, 2

    ; --- dx = sign-extended {X7X6 from b0, X5..X0 from b1} -------------------
    ; FIRST, while DH is still the header whole: AH = b0, AL = b1
    mov ax, dx
    shl al, cl                  ; X5..X0 to the top: b1's bits 7:6 fall out
    shr ax, cl                  ; AL = X7X6 (b0's bits 1:0) over X5..X0
    cbw                         ; AX = dx, signed
    xchg ax, bx                 ; ...parked in BX for the dy half; AL = b2

    ; --- dy = sign-extended {Y7Y6 from b0, Y5..Y0 from b2}; positive = down --
    shl al, cl                  ; Y5..Y0 to the top
    shr dh, cl                  ; DH = 0001 LRYY: Y7Y6 are its bits 1:0 now
    mov ah, dh
    shr ax, cl                  ; AL = Y7Y6 over Y5..Y0
    cbw                         ; AX = dy, signed
    xchg ax, bx                 ; AX = dx, BX = dy

    ; --- buttons: b0 bit 5 = left, bit 4 = right -----------------------------
    ; The pair shifted down to bits 1:0 is RL - the right order's mirror - and
    ; the mirror of a two-bit value differs from it only when its bits differ,
    ; which is ODD parity in a byte holding nothing else: so `and` sets PF and
    ; an odd pair is swapped by `xor 3`. ONE conditional jump where the two
    ; `test / jz / or` arms were two (kernel size pass 18). The header has
    ; gone down two places for the dy half already, so two more is b0 >> 4
    shr dh, cl                  ; DH = 0000 01LR
    mov cl, dh
    and cl, 0x03                ; CL = 0000 00LR, PF = even when L = R
    jpe %%btn                   ; 00 and 11 are their own mirror
    xor cl, 0x03                ; 01 <-> 10
%%btn:
%endmacro

%endif                          ; MOUPROTO_INC
