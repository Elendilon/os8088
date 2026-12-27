; =============================================================================
; os8088 - tests/flipper/ff8fins.inc - THE EIGHT-FLIPPER TEST TABLE's half of ffabi.inc
; (FLIPPER-SPEC 119.6): tests/flipper/ff8table.py reads these lines, as tools/ffesc.py does
; ESCAPEMENT's, and fills each place from its model, ff8sim.py.
; =============================================================================
%macro FFQA 2                   ; an array: a name and its words
FFQ_%1 equ FFQ_N
 %assign FFQ_N FFQ_N + 2 * (%2)
%endmacro
    FFQ T_G, T_L, T_STAY, DUNK_N
    FFQA STROKE, 8 * 2          ; a flipper: its rate out, above its home and below; back
FFQ_SIZE    equ FFQ_N
F8_N        equ 8
F8_NB       equ 4
F8_PLACES   equ 24              ; where a ball is put, in turn...
F8P_SIZE    equ 14              ; ...x, y (dwords), vx, vy, and the flippers that are there
    FFO FIN, 8 * 40
    FFO FINB, 4 * 10
    FFO TURN, FFTN_SIZE
    FFO WET, 4                  ; the line the pull turns at
    FFO PAD, FFO_N & 1
FFO_SIZE    equ FFO_N           ; (and behind it, read where it is: the places)
F8_BOXES    equ 9               ; (F8_CAST) five of the cast, and four flippers
F8_SLOTS    equ 5
FFEV_LAST   equ 40
