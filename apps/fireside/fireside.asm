; =============================================================================
; os8088 - apps/fireside/fireside.asm - FIRESIDE, a Christmas demo for a 4.77 MHz 8088
; with a VGA (docs/FIRESIDE-SPEC.md)
;
; The engine is POSTCARDS' (apps/postcard/fimain.inc, docs/POSTCARD-SPEC.md), assembled without FI_CARDS: 320 x 200, scenes taller than the
; glass, a camera that goes over them, and one scene in memory at a time.
; =============================================================================
    cpu 8086
%include "fimain.inc"
