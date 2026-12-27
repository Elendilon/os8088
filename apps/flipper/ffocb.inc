; =============================================================================
; os8088 - apps/flipper/ffocb.inc - EIGHT WAYS' SHOW BY NUMBER (FLIPPER-SPEC 120.11):
; its displays' pages and the values they have, its songs, the effects no event makes, its
; lamps as attract counts them. Included by ffoc.asm; tools/ffsurfshow.py reads these
; lines and packs the pages, the songs and the effects in this order, and refuses when a
; name here is not in their sources (surf/clips/owords.json, osfx.py's SONGS, sfx.map).
; =============================================================================

; --- the pages (owords.json's, by its names), in the order the file has them. Whoever adds
; an argument to one of them has its run here: GO0 to 5, FED0 to 2, MAIL0 to 4, OPEN1 to 3;
; HOW2 to 5; LOST0, LOST1, BREATH by FFOL_*; and SAVED to WHATRIDE are still said over a
; ball that waits
%assign FFWP_K 0
%macro FFWP 1-*
 %rep %0
FFWP_%1 equ FFWP_K
  %assign FFWP_K FFWP_K + 1
  %rotate 1
 %endrep
%endmacro
    FFWP STAND, GO0, GO1, GO2, GO3, GO4, GO5, HOW2, HOW3, HOW4, HOW5, GULLS, BOARD
    FFWP BLIMP, WRECK, SLEEPS, STIR, LOWAIR, OPEN1, OPEN2, OPEN3, HOLD, BREATHE, LETGO
    FFWP SAVED, LOST0, LOST1, BREATH, XBALL, WHATRIDE
    FFWP THROW, MORE, CLAM, FIN, UPSTAIRS, LIT, AGAIN, CALM, KNOCK, LOOKOUT, SPLAT, CLEAN
    FFWP THIEF, AWAY, CAUGHT, CAUGHT4, EXTRA, BIGONE, CURRENT, SHOAL, SHOALUP
    FFWP FED0, FED1, FED2, BOTTLE, MAIL0, MAIL1, MAIL2, MAIL3, MAIL4
    FFWP OVERBORD, HANGING, BLOWS, SUNDAY, RIDING, TREASURE, APEARL, GOODBIRD, ABITE
    FFWP OVER, HIGH, NEWHIGH, ATITLE, ATPLAY, ATHELP

; --- the values they show: long numbers, then short ones, then words
FFWV_SCORE  equ 080h
FFWV_HIGH   equ 081h
FFWV_POINTS equ 082h
FFWV_BALL   equ 083h            ; (no comma from here)
FFWV_BALLS  equ 084h            ; a game's: the options
FFWV_FINS   equ 085h            ; his feet that have one
FFWV_SECS   equ 086h            ; a mode's, or the breath's
FFWV_LEFT   equ 087h            ; blows a fin still wants
FFWV_N      equ 088h
FFWV_AIR    equ 089h            ; the breath left, whole seconds
FFWV_BREATH equ 08Ah            ; the pelican's, 1 to 6
FFWV_FIN    equ 08Bh            ; (words from here)
FFWV_PUSH   equ 08Ch
FFWV_WAY    equ 08Dh
FFWV_FLOW   equ 08Eh
FFWV_PLUS   equ 08Fh
FFWV_WHO    equ 090h

; --- its songs (osfx.py's SONGS). The three that play have an order table for each of two
; FITTINGS, the band and under the water, and [ffe_fit] is 0 or 1 and never more: the
; tool refuses a song with another number of them
FFOZ_TABLE  equ 0               ; the table's own; attract's and the game's end's, in the sea
FFOZ_HANG   equ 1
FFOZ_SUN    equ 2
FFOZ_NFIT   equ 2

; --- the effects of sfx.map's rows with no event: FFC_SFX's pairs behind the events',
; the engine's three first (FFSO_FLIPL, _FLIPR, _FLIPDN)
FFOX_BREATH equ 3               ; six: a step of the pelican's breath
FFOX_AIR    equ 9               ; three: so many seconds of breath are left, 1 to 3
FFOX_EDGE   equ 12
FFOX_LAST   equ 13              ; a mode's last seconds
FFOX_CLIP   equ 14              ; the clips' own, at a frame each (ffocs.inc ffos_at)

; --- attract's lamps (FFC_ATTRACT; tools/ffsurfshow.py's groups), a byte each in
; [ffoq_lit]: 1, lit. In the order of ffocp.inc's FFOM_*
FFOL_FINS   equ 0               ; 6: his fins, by the television
FFOL_AIR    equ 6               ; 8: the breath
FFOL_BULBS  equ 14              ; 8: the airship's
FFOL_GULLS  equ 22              ; 3: a light a gull
FFOL_N      equ 25
