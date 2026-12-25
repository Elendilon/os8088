; =============================================================================
; os8088 - apps/postcard/postcard.asm - POSTCARDS, seven animated Christmas cards for a 4.77 MHz 8088
; with a VGA (docs/POSTCARD-SPEC.md)
;
; FIRESIDE's engine (apps/fireside, docs/FIRESIDE-SPEC.md), assembled for cards: FI_CARDS. The mode is 320 x 240, and there
; are two pictures in video memory: one is shown and lives, and beside it the loader makes the next one, whole; when the song is over the
; light goes, the page is turned and the light comes up. What is a card's alone:
;
;   pcshow.inc    the two decks, the order of things, the reads between two songs
;   pcwords.inc   the header, the icon and what is said
; =============================================================================
    cpu 8086
%define FI_CARDS
%include "fireside.asm"
