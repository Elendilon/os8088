; =============================================================================
; os8088 - apps/flipper/ffocd.inc - EIGHT WAYS' MODEL STATE: OSim's fields, ffs_ in
; front (FLIPPER-SPEC 120.2); what every table has is the engine's (ffstate.inc), and what
; is a flipper's is fffin.inc's ([fin_side], [fin_band], [fin_down], [fin_on]). In its
; code's image. Words, but for two places in 32 bits and what is ours.
; =============================================================================
    align 2, db 0
ffo_z0:                         ; zeroed by a new game (FFTH_Z0)
ffs_fx:     dw 0                ; the low byte of each speed: a byte, and 0
ffs_fy:     dw 0
ffs_timer:  dw 0                ; FFST_HOLD: the steps left,
ffs_hold:   dw 0                ; why (FFOH_*),
ffs_clip:   dw 0                ; the clip on show, and on which display: 0 the
ffs_clipon: dw 0                ; blimp's, 1 the television
ffs_wet:    dw 0                ; 0 over the sea, 1 at the surface, 2 under
ffs_charge: dw 0                ; steps a key has been down on the pelican
ffs_path:   dw 0                ; FFST_CARRY: the path (FFOP_*), its leg, the steps left
ffs_leg:    dw 0                ; of it, where it ends (64ths), a step of it (8.8)
ffs_legn:   dw 0
ffs_tx:     dw 0
ffs_ty:     dw 0
ffs_dx:     dw 0
ffs_dy:     dw 0
ffs_dunk_n: dw 0                ; steps his own fins are still out of the ball's way
ffs_air:    dw 0                ; breath, steps
ffs_nip:    dw 0                ; steps an edge has had hold of the ball
ffs_wave:   dw 0, 0             ; steps since each was on the horizon, 0 none
ffs_wavef:  dw 0, 0             ; FFOW_*
ffs_bump0:  dw 0                ; what was bumped in this tenth, the last, the one
ffs_bump1:  dw 0                ; before
ffs_bump2:  dw 0
ffs_beat:   dw 0                ; images to the gulls' next hop
ffs_lap:    dw 0                ; the first one's place, 0 to 11
ffs_rush:   dw 0                ; images they go quicker for
ffs_gx:     dw 0, 0, 0          ; where they are, 64ths
ffs_gy:     dw 0, 0, 0
ffs_th:     dw 0                ; the thief (FFOT_*; none goes in this build: 0), which gull, its
ffs_thn:    dw 0                ; moves so far, where it set out from
ffs_thk:    dw 0
ffs_hx:     dw 0
ffs_hy:     dw 0
ffs_divek:  dw 0                ; the diver: moves into his leg, the leg, where he is
ffs_divel:  dw 0
ffs_dvx:    dw 0
ffs_dvy:    dw 0
ffs_shk:    dw 0                ; the shoal: moves since it came out, its side, where
ffs_shd:    dw 0
ffs_shx:    dw 0
ffs_shy:    dw 0
ffs_botx:   dw 0                ; the bottle, 0 none
ffs_dirt:   dw 0                ; 1 + the gull with something to let go
ffs_dropx:  dw 0                ; what it let go: 64ths, and lines 8.8
ffs_dropy:  dw 0
ffs_dropv:  dw 0
ffs_seed:   dw 0
ffs_tenth:  dw 0                ; steps to the end of this tenth of a second
ffs_ball:   dw 0
ffs_got:    dw 0                ; a bit a fin that is won
ffs_blows:  dw 0, 0, 0          ; of the three that need two
ffs_gulls:  dw 0                ; their lights, a bit each
ffs_sunlap: dw 0
ffs_suns:   dw 0
ffs_rides:  dw 0
ffs_pearls: dw 0
ffs_golds:  dw 0
ffs_spouts: dw 0
ffs_whale:  dw 0
ffs_pot:    dw 0
ffs_top:    dw 0
ffs_fed:    dw 0
ffs_caught: dw 0
ffs_extra:  dw 0
ffs_first:  dw 0
ffs_lit:    dw 0
ffs_saved:  dw 0
ffs_setn:   dw 0
ffs_side:   dw 0                ; the current: 1 to the right, -1
ffs_cool:                       ; nine clocks that only cool down, tenths of a second
ffs_safe_t: dw 0
ffs_push_t: dw 0
ffs_smack_t: dw 0
ffs_boat_t: dw 0
ffs_dive_t: dw 0
ffs_dirt_t: dw 0
ffs_thief_t: dw 0
ffs_toss_t: dw 0, 0
FFOC_NCOOL  equ ($ - ffs_cool) / 2
ffs_hang_t: dw 0
ffs_sun_t:  dw 0
ffs_turn_t: dw 0
ffs_splat_t: dw 0
ffs_set_t:  dw 0
ffs_shoal_t: dw 0
ffs_shoals: dw 0
ffs_letters: dw 0
ffs_botn:   dw 0
ffo_tl1:                        ; (to here the step's snapshot, for the host)
ffs_reverts: dw 0
ffo_z1:
; ours, not the model's
ffo_seed:   dw 1                ; what a game's chance begins with (ffo_reset)
ffo_x0:     dd 0, 0             ; where the step's move left the ball
ffo_at:     dd 0, 0             ; a place that moves, 16.8
ffo_vn:     dw 0                ; ffp_disc_hit's: the speed along the normal,
ffo_kick:   dw 0                ; the kick, the radius
ffo_rad:    dw 0
ffo_gline:  dw 0, 0, 0          ; the first of each gull's lines, whole units
ffo_paid:   dw 0                ; what the thief's gull paid, or 25,000s of the gondola's pot
ffo_was6:   dw 0                ; the ball's line, 64ths, before the first gull it met
ffo_kept:   db 0                ; [ffo_x0] is this step's
ffo_met:    db 0                ; ...and [ffo_was6] (behind it: ffp_ball_step)
ffo_still:  db 0                ; a clip holds the ball as the step begins
ffo_r:      db 0                ; the region the ball is over
ffs_keys:   db 0
ffs_lastkeys: db 0
    align 2, db 0
