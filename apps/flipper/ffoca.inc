; =============================================================================
; os8088 - apps/flipper/ffoca.inc - EIGHT WAYS' half of ffabi.inc
; (docs/FLIPPER-SPEC.md 120). Its FF_TABINC (ffoc.asm): the PLACES of the constants
; and the props its code reads, its states, its events.
;
; NOTHING HERE IS A TUNED VALUE. tools/ffsurf.py reads these lines as
; tools/fftable.py reads ffabi.inc's and fills each place from the model -
; docs/plans/floppy-flipper/surf/model/osim.py build_constants(rate, table) and
; eightways.table.json - at every build. The numbers that ARE here (region ids,
; states, holds, events) are formats, and the tool refuses a table when the
; model's differ.
; =============================================================================

; --- FFC_KONST ------------------------------------------------------------------
%macro FFQA 2                   ; an array: a name and its words
FFQ_%1 equ FFQ_N
 %assign FFQ_N FFQ_N + 2 * (%2)
%endmacro
    FFQ TENTH
    FFQ LIFT, WET_K, BOB_V, DRIFT, FLOW, SPLASH_V, KICK_AT
    FFQ K_GONDOLA, K_GULL, K_THIEF, K_MORAY, K_EYE, AWAY_V, AWAY_DN, BOOM_V, BOOM_DN
    FFQ PUSH_V, DUNK_V, DUNK_K, DUNK_N, PUSH_T, SMACK_T
    FFQ PULL_MAX, LAUNCH_VX, PULL_KX, LAUNCH_VY, PULL_KY
    FFQ COME, HERE, OVER, TOSS_V, TOSS_X
    FFQ RIDE_V, RIDE_K, RIDE_N, RIDE_R, RIDE_VX, RIDE_VY, RIDE_Y, RIDE_LEAST
    FFQ AIR, AIR_IN, NIP
    FFQ LAP, THIRD, GO, GO_R, FLY, FLY_X, FLY_A, FLY_B, FLY_RA, FLY_RB, FLY_PAY, HOME, HOME_R
    FFQ STAY, REACH, REACH_K, SWAY, SWAY_R, SHOAL_X, SHOAL_Y, DIVE_N
    FFQ DROP_G, DROP_V, DROP_END, BOTTLE_V, BOTTLE_EVERY
    FFQ SAFE_T, FIN_SAFE, HANG_T, SUN_T, SUN_SET, SUN_REST, SET_FIRST, TURN_T, TOSS_T, BOAT_T
    FFQ DIVE_T, DIRT_T, SPLAT_T, SPLAT_WET, SHOAL_FIRST, SHOAL_ATE, SHOAL_NOT, THIEF_FIRST, THIEF_T
    FFQA STROKE, 8 * 2          ; a flipper: its rate out, above its home and below; back
FFQ_SIZE    equ FFQ_N
; ...and behind what the engine copies, read where the chunk is (FFL_KONST)
    FFQ ROLL_V, JACK_X, JACK_Y, GOLD_X, GOLD_Y, CLAM_X, CLAM_R, CLAM_Y, SCOOP_X, SCOOP_Y, HOOK_X, HOOK_Y
    FFQA D_AIR, 3               ; A DRAG IS A SUM OF SHIFTS of the speed's word, other
    FFQA D_TOP, 3               ; ones at each rate: ffp_setup's end writes each as
    FFQA D_SEA, 3               ; code (ffoc.inc ffoc_setup). Down the list the shifts
    FFQA BOB, 3                 ; rise, one to the left under 0; FFOC_NOSH ends it
    FFQA HOLD, 12               ; the steps of each hold, by FFOH_*
    FFQA SET_T, 3
    FFQA DIVE, 6 * 2            ; the diver's leg: x and y a move
    FFQA SHOAL_W, 22            ; the shoal's half width, a unit of its height each
    FFQA WAYAT, 9               ; a carried path's first leg, and the end of the last's
    FFQA WAYS, 27 * 4           ; [steps, x, y, 65,536 / steps] a leg
    FFQA SHOW, 4 * 3            ; the VGA's: what a run of colours turns in a step, a
                                ; 65,536th of a frame, by the look (ffocp.inc)
FFOC_NOSH   equ 127
FFOC_LEGSZ  equ 8

; --- FFC_PROPS -------------------------------------------------------------------
    FFO FIN, 8 * 40             ; (ffabi.inc FFIN_*, FFIB_*, FFTN_*)
    FFO FINB, 4 * 10
    FFO TURN, FFTN_SIZE
    FFO WET0, 4                 ; the ball's line at the sea's top, and 16 units under
    FFO WETH, 2                 ; (those 16, 8.8)
    FFO GONDOLA, 8              ; a place is a pair of dwords, 16.8
    FFO GONDOLA_R, 2
    FFO MORAY, 8
    FFO MORAY_R, 2
    FFO GULL_R, 2
    FFO THIEF_R, 2
    FFO DIVER_R, 2
    FFO EDGE, 2 * 4             ; x: an edge has the ball left of the one, right of the other
    FFO DUNK, 2 * 4             ; x: what his two fins can smack
    FFO BREATH, 4               ; y: it breathes out under this
    FFO GULLX, 2                ; 64ths: the round's middle and its radii,
    FFO GULLY, 2
    FFO GULLRX, 2
    FFO GULLRY, 2
    FFO PIER, 4                 ; the ice creams, and where a thief is gone
    FFO OFF, 4
    FFO PAD, FFO_N & 1
FFO_SIZE    equ FFO_N
; ...and behind it, read where the chunk is (FFL_PROPS)
    FFO WAIT, 8
    FFO LAUNCH, 8
    FFO GONDOLA_IN, 8
    FFO GONDOLA_OUT, 8
    FFO PELICAN_OUT, 8
    FFO BOY_OUT, 8
    FFO GOLD_OUT, 8
    FFO CLAM_IN, 8
    FFO CLAM_OUT, 8
    FFO RIDES, 2 * 8
    FFO DIVEP, 6 * 4            ; the diver's points, 64ths
FFO_ALL     equ FFO_N

; --- the regions' ids (otable.py's) -------------------------------------------------
FFOR_BOAT   equ 1               ; (to EYE: only what a move hit)
FFOR_BOOML  equ 2
FFOR_BOOMR  equ 3
FFOR_PELICAN equ 4
FFOR_BOY    equ 5
FFOR_EYE    equ 6
FFOR_CLAM   equ 7
FFOR_GONDOLA equ 8              ; from here up a round body is there, asked every step
FFOR_MORAY  equ 9

; --- the states, beside FFST_PLAY and FFST_OVER ----------------------------------------
FFST_WAIT   equ 1               ; on the pelican
FFST_CARRY  equ 2               ; along a path
FFST_HOLD   equ 5               ; in somebody's keeping...

; --- ...why: the clips by the same numbers (osim.py H_*) --------------------------------
FFOH_NONE   equ 0
FFOH_GONDOLA equ 1
FFOH_HANG   equ 2
FFOH_SUNSET equ 3
FFOH_SPOUT  equ 4
FFOH_GOLD   equ 5
FFOH_PEARL  equ 6
FFOH_SCOOP  equ 7
FFOH_HOOK   equ 8
FFOH_FLAT   equ 9
FFOH_GAMEOVER equ 10
FFOH_SHUT   equ 11              ; (no clip: the clock runs)

; --- the paths (P_*), who has a fin (PELICAN ..), how a ball is lost, a wave's flags, the thief's
FFOP_URCHIN equ 0
FFOP_CRAB   equ 1
FFOP_TOSSL  equ 2
FFOP_TOSSR  equ 3
FFOP_SPOUTL equ 4
FFOP_SPOUTR equ 5
FFOP_HOLE   equ 6
FFOP_FLAT   equ 7
FFOP_RIDE   equ 8
FFOF_PELICAN equ 0
FFOF_BOY    equ 1
FFOF_DIVER  equ 2
FFOF_BOAT   equ 3
FFOF_CLAM   equ 4
FFOF_MORAY  equ 5
FFOL_URCHIN equ 0
FFOL_CRAB   equ 1
FFOL_FLAT   equ 2
FFOW_BIG    equ 1
FFOW_RIGHT  equ 2
FFOW_HIT    equ 4
FFOT_NONE   equ 0
FFOT_GOES   equ 1
FFOT_FLIES  equ 2
FFOT_HOME   equ 3
FFOB_GONDOLA_ equ 1 << 0        ; what can be bumped (B_*), a bit each
FFOB_GULL_  equ 1 << 1          ; (three)
FFOB_THIEF_ equ 1 << 4
FFOB_PELICAN_ equ 1 << 5
FFOB_BOY_   equ 1 << 6
FFOB_BOOM_  equ 1 << 7
FFOB_EYE_   equ 1 << 8
FFOB_BOAT_  equ 1 << 9
FFOB_MORAY_ equ 1 << 10
FFOB_DIVER_ equ 1 << 11
FFOC_MANY   equ 99              ; no count that is paid by goes past this
FFOC_SCOREMAX equ 9999999

; --- its events, from 41 (osim.py EV; LAUNCH, SERVE, FLIP, SAVED and OVER are the base's) ---
%assign FFEK_N 40
%macro FFEK 1-*
 %rep %0
FFEV_%1 equ FFEK_N
  %assign FFEK_N FFEK_N + 1
  %rotate 1
 %endrep
%endmacro
    FFEK NOBODYS, PUSH, DUNK, SMACK, SPLASH, DIVE, SURFACE, SWELL, BREAKS, WAVE, RIDE, TURN, GULL
    FFEK GONDOLA, PELICAN, BOY, DIVER, BOOM, EYE, BOAT, MORAY, SHUT, THROW, LIT, AGAIN, SUN
    FFEK SUNEND, KNOCK, ABOARD, JACKPOT_, MORE, FIN, HANG, HANGEND, TOSS, GOLD, PEARL, STIR
    FFEK SPOUT, STEAL, AWAY, CAUGHT, EXTRA, SHOAL, FED, SCOOP, BOTTLE, LETTER, DROP_, SPLAT, CLEAN
    FFEK FLAT, LOST, BALL
FFEV_LAST   equ FFEV_BALL
