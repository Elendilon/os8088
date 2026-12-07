#!/usr/bin/env python3
"""BONANZA: the two-way ring on MartyPC's CGA and Hercules (SPEC.md 142.2, 142.8, 142.10.11, 142.11.17.2).

    make bonanzadisk && python3 tests/bonanza_ring.py [--adapter cga|herc|both] [--part glass|bench|trial|mill|play|probe|w4|ground|camera]
    python3 tests/bonanza_ring.py --red NAME        (a red arm, below)

THE ORACLE is tools/bbcourse.py and tools/bonanza_assets.py (SPEC.md
142.10.4, 142.11.9, 142.11.10.2): the course's picture as the compiler
rendered it, and over it, in the guest's order, the SHADOW (an AND-only mask
of the ball part, 142.11.9.4) when the frame draws one, the BALL - the
MATERIAL's sprite (roll frame f = PHY * 8 + (px & 7) with its vertical phase
off the GROUND line, a squash, a shatter: bbcourse.sprite, 142.11.9.2) as
mask AND, frame OR out of the ball part's own bytes - and the occluder
records laid back by 142.10.4.4's rule at the guest's s_b, z_b and air flag
over the footprint's lines and columns (so a record in front of the ball
hides the shadow under it too).  On the Hercules the course and the ball
are the CGA bytes THROUGH bbcourse.htab() (the table bz_hgen builds, 142.11.3)
and the ball part through bonanza_assets.herc_translate_ball - so the guest's
BUILT table and its in-place translation are checked by their picture.  The
guest's card memory is decoded through the ring exactly as the 6845 scans it
- bank by line, `+ 2*S` bytes, mod 8,192 - at the package's own shown start
address bz_S, and compared PIXEL FOR PIXEL (2-bit inks on the CGA, 2-bit
card-pixel pairs on the Hercules).

What the oracle takes from the guest is the physics state the frame was drawn
from (gx, gy, gz, px, py, the material, mst, mct, sqf, the floor under an
airborne ball) - bonanzaphys holds that state to bbcourse.Physics - and
whether the frame DREW its shadow ([bz_snv]), which is a choice of the box
layout (142.11.9.4: under an occluder pass, only inside the ball's box).  That
choice is checked rather than trusted: no shadow where the model has none, a
shadow wherever the model has one and the pass is off, and its line the
model's (`spy`).

  1  THE GLASS (m.fbuf): play mode on FIRST (Enter), no key held, so the ball
     rests and every frame re-presents one picture; the card's own
     rasterisation is then the same picture - a 320 x 200 field on the CGA, a
     200-line field of 360 pixel pairs on the Hercules with nothing lit
     outside it.  Its control: the picture one word column over must NOT
     match the glass.
  2  THE BENCHMARK on BENCH (B, the autopilot, 1,200 frames) stopped at bz_tf
     (the card at the OLD bz_S must still be the last frame's picture, rules 1
     and 3's ORDER) and bz_presented (the card at the NEW bz_S this frame's
     picture) on chosen frames: the first full write, the first few of each of
     the eight scroll directions, the first few where the oracle hides part of
     the ball behind a record, then one moving frame in 97.  Every direction
     must appear and a checked frame must hide some ball behind a record.
     After it bz_rlate must equal the boxes counted late at bz_wbox (a
     breakpoint on its count), none of them a frame's FIRST box (142.9 item
     6); a later box of a multi-box frame - TMIL's lift box above the ball's -
     is 142.11.10.3's counted exception, REPORTED.  Negative controls on a diagonal frame: the
     decode at S + 1 and a poked wrong camera must mismatch.
  3  THE TRIAL LEG (SPEC.md 142.11.17.2): the benchmark on TRIAL ([bz_crs]
     poked at bz_launch's entry; the rubber ball off H's lip, over the gap) -
     at every checked frame the card equals the oracle at bz_tf and
     bz_presented, with at least one checked frame whose SHADOW is in a box
     of its own and one with THREE OR MORE boxes; and on EVERY frame, from
     breakpoints on bz_col (BX its first row, CX its rows) and bz_boxw (SI
     the box), the column's rows and the boxes in RASTER ORDER (142.11.10.3):
     the boxes by first line, and before box j exactly the column rows that
     end above its first line (the first box at window row 0: down to its
     last line; a box holding a cell of the column, or no box: the whole
     column first); and the occluder pass's walk (bz_occ.gate) entered at
     most once a frame.
  4  THE ROW-0 PROBE (SPEC.md 142.10.11.2) and its MULTI-BOX case: play mode
     on BENCH at the top clamp in GLIDE (since 8R.13 the probe's own first
     frames pull the window up there from the start's R0 3 / 1, LEAD-IN frames
     that are not judged); at bz_t0 of every probe frame the
     ball is poked airborne at window row 0, at least 16 px over a floor cell
     whose OCC and OCCG flags are clear - so its SHADOW is drawn, in a box of
     its own below the ball's - drifting right so a column enters.  At least
     five frames take 142.9 item 6's path (row 0, an entering column) and at
     least five are multi-box (a shadow box apart from the ball's); the card
     equals the oracle at bz_tf and bz_presented on every probe frame; on the
     multi-box frames interrupts are back ON (a breakpoint after bz_tb's
     POPF) before the second box is written, and bz_latechk's verdict on
     EVERY box (DL at bz_wbox's end) agrees with MartyPC's cycle counter:
     the beam reaches window line n at the sync's rise (the breakpoint where
     bz_vr saw it) + (16 + 22 + n) x 304 clocks on the CGA (mode 4: 262
     lines, the sync at line 224), against the cycles at which the box write
     started and ended.  Agreement is asserted on the CGA, the card whose
     boxes can be late (the Hercules' 98 lines of sync and blank hold every
     box ahead of the beam, 142.10.11.2); bz_latechk rounds toward LATE by
     contract, so a guest LATE the cycle model calls on time by less than
     that rounding (BZ_VLAT counts and a line) is reported, not failed.  The
     Hercules' verdicts are reported.  [bz_late] over the probe must be 0 on
     frames that are not multi-box.

  5  WAVE 3 (SPEC.md 142.12.13.2).  The oracle's MAP holds each lane's DRAWN
     pose ([bz_ldrw]; at bz_tf the contact lane is still at [bz_cold] on the
     card) and the platform is on the card at its drawn line ([bz_pline]),
     OVER or under the ball by the oracle's own rule (z_b + m < hP and s_b <=
     sP), never read off the guest's [bz_pov].  BENCH's leg pokes [bz_hvoff] 1
     (wave 2's camera: its eight directions).  THE MILL LEG, the benchmark on
     MILL with the heavy rule, checks the card at bz_tf and bz_presented on
     the frames that have (FEAT_EACH of each): a wheel commit AHEAD of the beam
     and one BEHIND it (where bz_wcommit returns to), a LEAD (the CGA's; the
     Hercules' reaches every line from a wait that saw the rise, so there it
     is reported), a contact rotor and a contact post, a deferred contact lane,
     the platform's box and its clipped box, a lane entering by a row and by a
     column, a transit (the ball not drawn) - and EVERY frame whose wheel
     commit meets the ball's old footprint, which also FAILS by the rule
     itself (wnear_check, on the MILL leg and the MILL play: never one in a
     right build) - and at each tube's exit the
     ball's footprint inside the window.  THE MILL PLAY: the ball poked onto
     the slab and ridden (the slab's layer in the riding ball's box), then
     poked under it in its shaft (the slab OVER the ball).
  6  The row-0 probe's frames are HEAVY now (a poke runs the occluder pass:
     level 1, no column), so its ball sits within the edge clause's 24 px of
     the right edge (PROBE_EDGE), and the frame BEFORE each split frame puts
     it 40 px back.
  7  WAVE 3B (SPEC.md 142.13.12).  On the MILL leg and the MILL play every
     frame's boxes are read at the frame's first bz_boxc (bz_ts + 9, after
     bz_mkboxes, before any compose): each at most BZ_BOXW x BZ_BOXL (4 x
     32), each PLATFORM box at most 30 lines (18 + 2 x 6), and the
     platform's own rect (bz_crect when bz_ctype is 2, bz_crect2 beside a
     lighting post) at most 30 before any clip.  ORACLE CHECK 5:
     after every wheel commit (at bz_tf; the LEAD's at bz_presented) the
     committed lane's map words in the course part are its DRAWN pose's.
     THE RING'S END: every frame of any leg whose 3- or 4-word box has a
     whole card row, not the whole-row path's first, crossing 2000h, and no
     band (`wrapbox`) is checked at bz_presented, at least one a card; and
     every frame with a WHEEL COMMIT whose rectangle's columns cross it
     (`wrapcommit`: the pass's row-at-a-time path) at FEAT_EACH, required on
     the Hercules (MILL's post 4), reported on the CGA.  The PWAIT scene
     asserts the one-wait rule itself: no two frames running with bz_pyld.  The MILL
     play adds: THE RIDE BOX (`ridebox`: the platform's box merged into the
     riding ball's group, bz_ctype 2 with no rect of its own) - at least
     FEAT_EACH checked a card; THE DEFER SCENE (142.13.7 item 1: a post
     kicked so it is really drawn lit, its lit frames poked to 0, the ball
     then two boxes every frame for four frames, one of them meeting the
     post's corner - it WAITS with lit cells outside every box, card =
     oracle, at least one such frame); and THE PWAIT SCENE (the ball
     airborne at two points 48 px apart while the lift rises from its dock,
     the window's bottom edge through the slab, HELD (cam_hold): every WAITED frame
     and the frame after it checked - `pwait`, at least FEAT_EACH a card -
     at least 20 lift steps inside it, and a waited frame on which an
     entering row meets the slab's drawn footprint, bz_ctype 3, by the ball
     poked across the band's foot; ended at one point, so the slab's box is
     drawn and sized).
  8  WAVE 4 (SPEC.md 142.14.14).  The oracle's hidden ball is bz_hidn (in a
     tube, or HOLED OUT: its capture frame draws the course where it was).
     THE W4 PART (`w4`): MOON's shipped demo replayed (R) - a
     fall, a RETURN, its three pads, its flags, its cup - then
     bonanzaphys's model-proved `cup-128` and `cup-lip` (PEAK's cup: a
     capture, a lip-out's pop), each under the frame loop: the card equal
     to the oracle at bz_presented on every full write (the first and every
     respawn's cut), the capture frame, every lip-out's frame, every frame
     a FLAG's drawn pose changed (raised, committed or promoted), every pad
     swap's, and one frame in W4_EVERY; and THE BLANK (142.14.5.6) from an
     `io` breakpoint on 3D8h / 3B8h: the video-enable bit CLEAR before
     every full write's first row and at its bz_presented, SET again by the
     next frame's.  (Wave 4's HUD part and its lane scene went in wave 5a
     with the HUD, which was not built: SPEC.md 142.14.26, 142.15.3.)
  9  WAVE 5B (SPEC.md 142.15.10.3, 142.15.13).  The parts are BZC2's, held in
     RAM as the tool's RAM form (D's 4-byte records, SPEC.md 142.15.5; C's
     8-byte arm was deleted at 142.15.5.4's verdict), and every record mask carries the ghost checker: the oracle (Ref.foot) lays each
     record's pixels LESS the checker's (bbcourse.ghost), the card's model.
     MILL's lift frames (the MILL play's `ride` and `pover`: the slab whole,
     under and over the ball) are checked card = oracle on the dithered masks
     as before.  The W4 part adds PEAK's shipped demo, replayed with EVERY
     frame inside its hidden stretches checked - the stretches bbcourse's
     visibility audit finds in the demo (vis_run, vis_stretches: the moat
     corridor among them) - at least W4_STRETCH such frames and at least one
     on which the oracle draws a GHOST (ball pixels kept through a laid record
     by the checker).  Every private tree packs its parts in the shipped
     build's format (part_fmt: build/bonanza.o88's table, SPEC.md 142.15.9).
 10  WAVE 6 (SPEC.md 142.16.14): THE GROUND LEG (`ground`), the ground line
     and its latch, replayed in GLIDE (TRICKLE's replays deleted with it) (ground_check proves each
     scenario and arm on the model; `ringcy` is RETIRED by wave 6b: LATTICE's
     rows never read the ring and the guest deleted its y half; `nolatch`'s
     model signature under LATTICE is the void fall's row pan HALTING, its
     window parting from the shipped camera's on the CGA before the kill).
 11  WAVE 6B (SPEC.md 142.17.6, 142.17.10).  BENCH's leg pokes [bz_camscr] 1:
     its eight directions are the scroll engine's under the SCRIPTED camera
     (142.17.6.7; LATTICE's own directions on BENCH are bbcourse item 8's to
     REPORT), and pokes it back to 0 after.  THE CAMERA LEG (`camera`, its
     own part), in GLIDE (LATTICE), both cards, each replay FOUND on the model
     and every check its replay makes proved on the shipped model first
     (camera_check, --check-reds): MILL's ramp bottom from RAMP_POKE (`brake
     and ease 8`, `climb tries`; and 8R.13's `dither`, a dither map branch
     off PLAY's demo, camhyst's), MILL's route demo (two keeps, the chute, the
     cannon; the lift stretch where the uncapped model locks), PEAK's demo
     (the lift stretch, CGA frames 1723 - 1780 on the model), PEAK's autopilot
     to its cannon's exit and 90 frames past (a log of the autopilot's own
     key bytes), TRIAL's 6-unit drop (bonanzaphys's `bounce`) and the
     constructed SIDE scenario (bbcourse.SIDE_SCEN).  At every bz_presented
     the SEMANTIC checks run first, on the guest's own state: the footprint
     inside the window (outside tubes); no axis's held (bz_lax / bz_lay +4)
     over LAT_H2, nor over LAT_H1 after a level-1 withhold; level 1
     withholding (bz_nwc / bz_nwr moved) only toward the edge whose bit is set
     in bz_pflag bits 4 - 7; for CAM_EXIT frames after a tube exit no pan born
     fast, no pan's rate rising, and the pans running at the exit never
     withheld until they end (guarantee 5); on the drop no two-row frame the
     model does not take.  THEN the window against bbcourse.Glide fed the
     guest's heavy inputs (GuestHeavy: bz_heavy, bz_hedr, bz_hedc, the near
     bits - a lane PROMOTED by the beam race, bz_wpro, is not in Heavy): a
     parting is recorded once and the replay runs on, so an arm goes red at
     the check it names.  At the end the ramp bottom's reversals from the
     green (bbcourse.cam_reversals: none), and bz_camera's worst CLEAN span
     (entry to its return, no sch_isr inside) at most LAT_PRICE + 25%.
 12  PHASE 3 (docs/plans/BOUNCE-BONANZA-SOAK.md): every part above runs on a
     TEST course (SPEC.md 142.54), found by name, and no prototype course or
     shipped prototype demo is named.  GLASS: F's own course, pad 0's (ROLL),
     nothing poked.  BENCH: TMIL under the scripted camera.  TRIAL and MILL:
     ONE run of TMIL's route (its drop's bounces - the shadow's own box, inside
     the ball's, THREE boxes with the lift's beside them, from the route on both
     cards, no poke - and its props, the ring's end on the route); both
     benchmarks STOP (bench_end) at the first frame by which every check their
     verdict needs is made, or two steps short of the route's goal (past it
     the route shows nothing new: B's autopilot is the model's play=False,
     whose goal ends nothing).  PLAY and PROBE: on TMIL (the lift (18, 22),
     its posts, its top).  TPLY (new): a stopped run of TPLY laying records
     over the ball - `nodither`'s leg, its art TPLY's undithered compile alone
     (PLAYGROUND's 292 masks are over the tool's 256).  W4: w4_scenarios(),
     made from the model on TPLY and TCUP.  GROUND: on TPLY
     (tply_geom).  CAMERA: on TMIL and TPLY; GROUND's `trialdrop` is replayed
     by the CAMERA leg alone - the two legs are ONE replay list.  The VGA's
     vcam: TPLY's and TMIL's autopilot routes as logs.

--red NAME is the row's red arm (docs/WRITING-TESTS.md 1): it copies
apps/bonanza/ to a temporary directory, breaks one thing there, builds that
package and its 360KB floppy into the same temporary directory (never
build/), runs the parts that can see it and PASSES only if they FAIL at
their own check:
  colright   the entering column moving right is the window's column W, not
             W - 1 (a content error: the right edge is left stale)
  colfirst   the entering column written BEFORE the retrace wait and the flip
             (the same bytes in the end: only the bz_tf check sees it)
  late       every frame counts a late box: the bz_rlate assertion's plumbing
  row0       item 6's order undone (the whole column before a row-0 box):
             [bz_late] above 0 on the probe - the CGA only (RED_TAGS)
  occ        the occluder pass skipped: a checked frame behind a record differs
  shadow     the shadow composed into ITS OWN box only (group 1): where the
             ball's box covers it - a Hop, a flight's last lines - the card
             differs (the TRIAL leg)
  boxfirst   every box before any column row: the raster-order check fails
  htab       one bit of bz_hgen's output flipped (BZ_HTAB[55h], a cyan byte
             on an even line): the Hercules picture differs
  late2      bz_latechk on the first box only: on the CGA the cycle counter
             disagrees on a multi-box frame (the probe)
  pass2      the occluder pass run once per box: its walk entered twice on a
             two-box frame (the TRIAL leg)
  contact    the contact choice and the wheel's box test taken out: a due
             lane beside the ball is the wheel's, which writes it over the
             ball still on the glass - at bz_tf, by the rule itself (a wheel
             commit meeting the ball's or the shadow's OLD footprint inside
             the windows, wnear_check) or the card.  OPEN (SPEC.md 142.14.27
             item 3): no scene yet gives the broken wheel ROOM to commit such
             a lane - the DEFER scene's post is its candidate but is promoted
             (BZ_WPRF) before it loads - so the arm goes red at the DEFER
             scene's coverage instead
  defer      a WAITING contact lane's map words synced anyway: its new pose in
             the box, the old outside it - a `defer` frame (the MILL leg)
  padfront   the platform never over the ball: a `pover` frame (the MILL play)
  hidden     the ball boxed and drawn in a transit: a `transit` frame
  ridebox    (3b) the RIDE BOX composed without the slab's layer under the
             ball: a `ridebox` frame of the MILL play
  pwait2     (3b) the wait's "never two running" taken out: the slab waits on
             every crowded frame - two PWAIT frames running with bz_pyld set,
             caught at bz_tf by the rule itself (the box-size check sees it
             only when the lift rose far enough during the scene)
  fastwrap   (3b) bz_boxw's block-tail ring test taken out: a crossing row written down
             the unrolled block - a `wrapbox` frame (the MILL play's
             ring's-end scene)
  mapskip    (3b) the pass's map stores left out: oracle check 5 (MILL)
  wrapmask   (3b review) the pass's row-at-a-time path across the ring's end
             without its mask: a `wrapcommit` frame (MILL's post 4, Hercules)
  (and `defer` is judged on the DEFER scene now: the MILL play)
  noblank    (wave 4) the blank left out: a full write with the video enabled
             - the W4 replays' blank check
  nodither   (5b.6) made at the DATA, not the source: a copy of
             build/bonanza-art whose every BZ<K>.BIN is the tool's
             UNDITHERED compile of the course (_hack no_dither) with the shipped identity word stamped in, so the demos
             still play, packed by build_tree: the shipped build less the
             dither and nothing else (SPEC.md 142.15.10.6).
             The card lays the records' checker pixels the oracle keeps for
             the ghost: card != oracle on the first frame laying a record over
             a ball pixel where bbcourse.ghost holds (SPEC.md 142.15.13)
  recstep    (5b, 142.15.5.3) the occluder walk steps 8 over the 4-byte
             records, so it skips every second record of a block word:
             card != oracle on the first frame whose pass should lay a record
             it skips - on the W4 part (MOON's demo, every frame checked,
             then PEAK's hidden stretches): BENCH's six such frames on the
             CGA never met a skipped record, so its first emulator run there
             stayed green; on W4 it went red at MOON's demo on both cards
  (wave 6: camz, nosafe, nolatch, nostretch, campad on the GROUND leg)
  camhyst    (6b) Hr 0 in bz_lband: the reversal check reverses - since
             8R.13 on `dither` (DITHER_SCEN: the dither map's branch off
             PLAY's demo at step 14, taps of 60), both cards; the climb tries
             at MILL's ramp bottom stopped reversing with round 3b's reach
             (SPEC.md 142.17.17.4), so the arm's model was green there
  camcap     (6b) no cap in bz_lhv: PEAK's CGA demo holds an axis past LAT_H2 (6b's final pass: MILL's does not on the guest's pacing)
             beside the lift - the lift stretch's held check
  campreaim  (6b) no pre-aim (bz_lexit not called): PEAK's cannon run on the
             Hercules leaves more pan for after its exits (41 steps against
             15, the model's) - red at the window's parity with the shipped
             model (until SPEC.md 142.25.3 it went red at guarantee 5,
             through the heavy rule, which no longer withholds a pre-aimed pan)
  camprex    (9.0) a pre-aimed pan withheld like any other (bz_lhv's BZL_PRE
             test gone): PEAK's cannon run on the CGA withholds the running
             row pan at its exit, frame 1350 - guarantee 5
  camring    (6b) the rows read the travel ring: its y half put back in the
             arm as bbcourse.Glide's `_ringy` keeps it - TRIAL's drop takes a
             two-row frame the model does not (the two-row check)
  camside    (6b) level 1 side-blind: the SIDE scenario withholds a column
             heading right with only the BOTTOM bit set - the side check
  latpad     (6b) bz_lattice padded by a ~5k-clock loop: the camera's span
  Each camera arm's guest was run under unicorn against the arm's model
  (Glide's _nohyst, _nocap, _nopreaim, _noprex, _ringy, _side0) on its scenario at
  the nominal rate, equal on every frame, before the row was registered;
  `camprex`'s (9.0) and `campreaim`'s new verdict were proved on the model
  only (`--check-reds`), and the row's final pass is their first guest run.

The module is also the LIBRARY the other BONANZA rows share (bonanza_perf,
bonanza_phys, bonanza_exit, bonanza_mega, bonanza_replay, bonanza_wheel):
`symbols`, `Bz`, `Ref`, `Walker`, `poke_ball`, `make_log` (a log stamped with
its course's identity, SPEC.md 142.12.8), `build_tree` and the course cache.
"""
import argparse
import collections
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import os88marty as M          # noqa: E402
import os88ui                  # noqa: E402
import os88geom as G           # noqa: E402
import os88build               # noqa: E402
import bonanza_assets as A     # noqa: E402
import bbcourse as BB          # noqa: E402

MACHINE = {"cga": "os8088_5150_cga_gla", "herc": "os8088_5150_herc_gla", "vga": "os8088_xt_vga"}
W = {"cga": 320, "herc": 360, "vga": 42 * 8}    # game pixels across the window (the VGA's ENGINE window,
RL = {"cga": 2, "herc": 4, "vga": 1}            # 42 columns: SPEC.md 142.46.10); lines a card row
RB = {"cga": 80, "herc": 90, "vga": 44}         # bytes a line (the VGA's P)
FILES = ("bonanza.asm", "bzvideo.inc", "bzgame.inc", "bzwheel.inc", "bzphys.inc", "bzsound.inc", "bzcard.inc",
         "bzmenu.inc", "bzfam.inc")
EXTRA_SYMS = ("op_table",)          # os88parts.inc's: the part rows (bonanza_exit)
EXTRA_EQUS = ("op_arena", "op_arsz", "op_artop", "op_arres")   # ...and the ARENA's words (SPEC.md
                                    # 20.12.16, 142.25.4: bonanza_exit, bonanza_mega), equs of the bss
# NASM local labels a row breakpoints (proc, local): resolved by the same
# assembly when the source has them (a red tree, or an older wave, may not)
LOCAL_SYMS = (("bz_shcall", "fc"), ("bz_tb", "first"), ("bz_wbox", "wr"), ("bz_wbox", "out"), ("bz_vr", "rose"),
              ("bz_vr", "high"), ("bz_occ", "gate"),
              # wave 3 (SPEC.md 142.12.5.3): where a bz_wcommit RETURNS to says which way
              # the pose reached the glass - pass 1 (AHEAD) returns before .an, pass 2
              # (BEHIND) between .p2 and .nofit, the LEAD inside bz_lead
              ("bz_wheel", "an"), ("bz_wheel", "p2"), ("bz_wheel", "nofit"), ("bz_wheel", "out"),
              ("bz_lead", "no"), ("bz_props", "choose"), ("bz_props", "mlane"),
              ("bz_exitchk", "leave"),
              # wave 3b (SPEC.md 142.13.4.3, 142.13.12): the platform's box WAITED and a lane
              # PROMOTED (bz_props's two entries), and the sound's span a frame (142.20.7)
              ("bz_props", "pwt"), ("bz_props", "promo"), ("bzs_frame", "fend"),
              # wave 4 (SPEC.md 142.14.14): a demo file's read (bonanzademo: the disk is touched
              # there, and FERR_BIG lands in .rerr) and the respawn's blank
              ("bz_lfile", "read"), ("bz_lfile", "rerr"),
              # wave 6 (SPEC.md 142.16.14): the camera's GROUND LINE block, bracketed for its span
              ("bz_camera", "gline"), ("bz_camera", "cyd"),
              # ...and the CGA's colour select, the one `out` to 3D9h (142.16.6; bonanzaexit)
              ("bz_vinit", "vpal"))
DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]
FIRST_EACH = 3                      # frames checked per direction, first ones
LAY_EACH = 6                        # ...and the first frames that laid a record
SHD_EACH = 4                        # ...and (TRIAL) the first with a shadow box of its own
B3_EACH = 3                         # ...and the first with three boxes or more
EVERY = 97                          # ...and then one moving frame in this many
PROBE_MIN = 5                       # row-0 probe frames a card (SPEC.md 142.10.11.2)
PROBE_MAX = 30                      # probe frames run at most
PROBE_LEAD = 6                      # lead-in frames at most (8R.13): the start's window is not at the top
                                    # clamp any more (BENCH's start ball at line 99 centres it at R0 3 on the
                                    # CGA, 1 on the Hercules), so the ball is first poked with its top on
                                    # world line 0, above the window, at the window's CENTRE column - the
                                    # urgent edge pans up to the clamp and no column is spent - and only
                                    # then the probe begins as it always did, at c0 0; not judged
PROBE_SPLIT = 7                     # from this probe frame, every other one SPLIT: the ball poked 40 px
                                    # back, so its old and new footprints are two boxes at row 0 and the
                                    # second is behind the beam on the CGA - the later-box verdict judged
BZ_BOXD = 20                        # bzvideo.inc: a box descriptor
BZ_VLAT = 56                        # bzvideo.inc: PIT counts, the rise to the sample at most
CGA_LINE = 304                      # clocks a CGA line (76 PIT counts, 912 dots / 3)
CGA_TO0 = 16 + 22                   # CGA lines from the sync's rise to window line 0
SPIN_TOL = 60                       # clocks: bz_vr's tight spin turn (the rise to its stop)


class _CourseTable(dict):
    """name -> K or name -> the .bbc path, read on first use out of the GENERATED
    bzcourse.inc (its `BZ_CRS_<NAME> equ K ; file.bbc, "title"` lines), which
    bbcourse.py writes from the Makefile's BZ_COURSES - the one authority on
    the courses and their order - so a course added or reordered there needs
    no edit here.  (Lazy, so the module imports with nothing built.)"""

    def __init__(self, which):
        dict.__init__(self)
        self.which = which

    def __missing__(self, key):
        if dict.__len__(self):
            raise KeyError(key)
        inc = os.path.join(ROOT, at("build/bonanza-art"), "bzcourse.inc")
        with open(inc) as f:
            txt = f.read()
        for m in re.finditer(r"^BZ_CRS_([A-Z0-9_]+)\s+equ\s+(\d+)\s*;\s*(\S+\.bbc)\b", txt, re.M):
            name = m.group(1).lower()
            self[name] = int(m.group(2)) if self.which == "k" else "apps/bonanza/courses/" + m.group(3)
        if not dict.__len__(self):
            raise SystemExit("bonanza rows: %s names no course (`make bonanzadisk`)" % inc)
        return dict.__getitem__(self, key)


COURSES = _CourseTable("path")      # bzcourse.inc's names -> the course file
CRS_K = _CourseTable("k")           # ...and -> K, BZ_COURSES's order
LUT = [bytes(((b >> 6) & 3, (b >> 4) & 3, (b >> 2) & 3, b & 3)) for b in range(256)]
_COURSE = {}
_BALL = {}


def at(p):
    return os88build.at(p)


# THE TEST BUILD (SPEC.md 142.26.6.1): the instruments' keys and face, the benchmark, the autopilot, the
# measured marks, the scripted camera and every harness byte (bz_dev, bz_apilot, bz_hold, bz_hvoff,
# bz_tpoke, bz_phforce, bz_camscr) are assembled only with -DBZDEV - `make BZDEV=1`, never the shipped
# BONANZA.O88.  A row that drives any of them calls dev() first: it builds (or reuses) the BZDEV=1 private
# tree (os88build.tree, docs/WRITING-TESTS.md 5) and APPLIES it, so every `build/...` this process names
# through at() - the floppies, build/bonanza-art, build/bzf-*.bin, build/bzshell.bin - is the tree's, and
# every package assembly a row makes itself (symbols, shell_symbols, assemble, the red trees' parts) passes
# NASM's -DBZDEV, so the symbol map describes the package the row boots.  A row ABOUT the shipped game
# (bonanzatitle, bonanzaav) never calls it and reads the shipped build.
DEV_TARGETS = ("os8088-360.img", "bonanza360.img", "bonanza.img")
DEV = False
NASM = ["nasm"]                     # every package assembly's command: + -DBZDEV once dev() ran
LOAD_SRCS = ("bzload.asm", "bzcexp.inc", "bzherc.inc", "bzdat.inc", "bzballgen.inc")   # the LOAD PART's sources (SPEC.md 142.60)


def dev():
    """this process's BONANZA is the BZDEV=1 build (above): its tree built once and applied.  -> the Tree"""
    global DEV
    t = os88build.tree("BZDEV=1", targets=DEV_TARGETS).apply()
    if not DEV:
        DEV = True
        NASM.append("-DBZDEV")
    return t


def pxdefs():
    """tools/pxlink.py's defines for this process's package (its link map: SPEC.md 142.19.2)"""
    return ["-D", "BZDEV"] if DEV else []


def prefetch(names):
    """the shipped courses NAMES compiled at once, a core each (BB.par_map), into course()'s table: what
    course() would compile one at a time later (a refusal is left for course() to raise where it did)"""
    todo = [n for n in names if os.path.join(ROOT, COURSES[n]) not in _COURSE]
    for n, (c, e) in zip(todo, BB.par_map(lambda n: BB.compile_course(os.path.join(ROOT, COURSES[n])), todo)):
        if e is None:                   # (with its song, as course() attaches it: a songless compile here was
            _COURSE[os.path.join(ROOT, COURSES[n])] = _songed(c, n)    # every later course()'s, 142.50.3)


def course(name, src=None, art=None):
    """bbcourse's compile of a course, once a process (a few seconds each),
    its RAM form (c.cga, c.part's offsets).
    SRC: a course file other than the shipped one (a red tree's)."""
    path = src or os.path.join(ROOT, COURSES[name])
    if path not in _COURSE:
        _COURSE[path] = _songed(BB.compile_course(path), name)
    return _COURSE[path]


def _songed(c, name):
    """compile C of course NAME with its song attached, as the build's (SPEC.md 142.50.3: the part carries its
    course's song).  K is the song rule's input - a red tree's patched file is the same course, and its
    tree's build gives it the same song"""
    songs = BB._music()[1]
    try:
        k = CRS_K[name]
    except KeyError:
        k = None
    if songs and k is not None:
        BB.attach_song(c, songs[BB.course_song(c, k)])
    return c


def crs_fill():
    """both course tables (COURSES, CRS_K) filled from the build's bzcourse.inc - never by asking for one
    course's name, which a build may not carry (BENCH is the BZDEV=1 build's alone, SPEC.md 142.10.11.1)"""
    for t in (COURSES, CRS_K):
        if not dict.__len__(t):
            try:
                t[""]                            # (fills the table: no course is named "")
            except KeyError:
                pass


def inc_equ(name, art=None):
    """bzcourse.inc's NAME equ, a number (None: not in this build's inc)"""
    t = open(os.path.join(ROOT, art or at("build/bonanza-art"), "bzcourse.inc")).read()
    m = re.search(r"^%s\s+equ\s+(\d+)" % name, t, re.M)
    return int(m.group(1)) if m else None


def crs_rows(art=None):
    """the course part rows (and as many demo rows after them): BZ_CRS_MAX since SPEC.md 142.58.36, whatever
    the list (an older build's: its BZ_NCRS)"""
    t = open(os.path.join(ROOT, art or at("build/bonanza-art"), "bzcourse.inc")).read()
    return inc_equ("BZ_CRS_MAX", art) if "%macro BZ_CRS_COUNTS" in t else inc_equ("BZ_NCRS", art)


def crs_all():
    """{name: K} of every course of the build (CRS_K, filled): BZ_COURSES's order is the K, never a
    literal"""
    crs_fill()
    return dict(dict.items(CRS_K))


def crs_default():
    """BZ_CRS_DEFAULT: the course F starts on (the BZDEV build's bz_crsel), pathway pad 0's - by the map,
    never a literal K (SPEC.md 142.14.7.4)"""
    t = open(os.path.join(ROOT, at("build/bonanza-art"), "bzcourse.inc")).read()
    return int(re.search(r"^BZ_CRS_DEFAULT\s+equ\s+(\d+)", t, re.M).group(1))


def crs_name(k):
    """course K's NAME, upper case as its `course` statement spells it"""
    return [n for n, v in crs_all().items() if v == k][0].upper()


def demo_name(k):
    """course K's SHIPPED DEMO's part file (SPEC.md 142.14.7.4): BZD<NAME>.BIN, named by the course, never
    by K"""
    return "BZD%s.BIN" % crs_name(k)


def demo_ks(art=None):
    """the courses with a shipped demo, K in the demo rows' order: bbcourse's bzdemo.lst (V's cycle, the
    title's draw)"""
    with open(os.path.join(art or at("build/bonanza-art"), "bzdemo.lst")) as f:
        names = f.read().split()
    kt = crs_all()
    return [kt[n[3:-4].lower()] for n in names]


def crs_name_of(k):
    """course K's name, upper case - or "course K" for a K the build does not name"""
    try:
        return crs_name(k)
    except IndexError:
        return "course %d" % k


def course_k(k):
    """course K's compile (BZ_COURSES's order)"""
    return course(crs_name(k).lower())


def ball_part(mat, tag, art=None):
    """the material's BZB2 part as the card holds it: the CGA's bytes, or on
    the Hercules those bytes through htab() (bonanza_assets.herc_translate_ball,
    the translation bz_hxlat makes at the fetch, SPEC.md 142.11.3)"""
    art = art or at("build/bonanza-art")
    key = (mat, tag, art)
    if key not in _BALL:
        with open(os.path.join(ROOT, art, A.BALL_FILES[mat]), "rb") as f:
            part = f.read()
        # wave 9 (SPEC.md 142.25.5): the file is the STORED form BZB3 - BZB2's header, zeros, a
        # block - and the card holds what bz_ballgen expands it to at the fetch.  Read raw, the
        # frames are zeros and every resting ball is drawn as a hole.  BZB3 is told by its mask
        # rows (zeros there; BZB2's first mask row is never empty) and expanded through the
        # tool's host model of the generator, which --selfcheck proves equal to build_ball2.
        if not any(part[A.B2_MASKOFF:A.B2_MASKOFF + A.RB]):
            part = A.model_ball3(part)
        _BALL[key] = A.herc_translate_ball(part, BB.htab()) if tag == "herc" else part
    return _BALL[key]


def _has_local(text, proc, local):
    """does PROC (a `bz_x:` line) have the local label `.local:` before the next proc?"""
    m = re.search(r"^%s:" % re.escape(proc), text, re.M)
    if not m:
        return False
    nxt = re.search(r"^bzs?_\w+:", text[m.end():], re.M)     # (the next proc: a bz_ or a bzs_ one)
    body = text[m.end():m.end() + nxt.start()] if nxt else text[m.end():]
    return re.search(r"^\.%s:" % re.escape(local), body, re.M) is not None


_SYMS = {}


def _tree_key(*dirs, deep=()):
    """an honest key for an assembly over DIRS (the art, the SDK's includes: their top-level files) and DEEP
    (the package's source, whose fam/ it includes: every file under it) - each file's path and content
    digest, so a red arm's tree, a patched copy, another art tree or a file edited since the last call is
    a different key, never the shipped tree's answer"""
    h = hashlib.sha1()

    def one(p):
        h.update(p.encode() + b"\0")
        with open(p, "rb") as f:
            h.update(hashlib.sha1(f.read()).digest())
    for d in dirs:
        d = os.path.abspath(d)
        try:
            names = sorted(os.listdir(d))
        except OSError:
            continue
        for n in names:
            if os.path.isfile(os.path.join(d, n)):
                one(os.path.join(d, n))
    for d in deep:
        for base, subs, files in os.walk(os.path.abspath(d)):
            subs.sort()
            for n in sorted(files):
                one(os.path.join(base, n))
    return h.hexdigest()


def symbols(src=None, art=None):
    """Every bz_ label and VAR of the package (and EXTRA_SYMS, and LOCAL_SYMS as
    'proc.local'), by assembling it with a table of `dw label` on the end (the
    guest's own offsets, no listing parsing).  A file of FILES a source does not
    have is skipped: an earlier wave's package (bonanza_perf's A/B leg).

    ONCE A PROCESS for a given tree (BOUNCE-BONANZA-SOAK principle 5): keyed on
    the source dir, the art dir, the SDK include dir and NASM's command (its
    -DBZDEV), each dir by its files' CONTENT (_tree_key), so a red tree or a
    different art never gets the shipped tree's map.  A fresh dict each call."""
    d = os.path.abspath(src or os.path.join(ROOT, "apps", "bonanza"))
    art = os.path.abspath(art or at("build/bonanza-art"))
    apps = os.path.join(os.path.dirname(d), "") if os.path.exists(
        os.path.join(os.path.dirname(d), "os88api.inc")) else os.path.join(ROOT, "apps") + "/"
    key = (d, art, apps, tuple(NASM),           # (drivers/sound: bonanza.asm's sndpkg.inc, from the root)
           _tree_key(art, apps, os.path.join(ROOT, "drivers", "sound"), deep=(d,)))
    if key not in _SYMS:
        _SYMS[key] = _symbols(d, art, apps)
    return dict(_SYMS[key])


def _symbols(d, art, apps):
    """symbols()'s assembly, uncached"""
    names = []
    for f in FILES:
        p = os.path.join(d, f)
        if not os.path.exists(p):
            continue
        t = open(p).read()
        names += re.findall(r"^VAR (bzs?_\w+),", t, re.M)      # (bzs_: the sound's, 142.20)
        names += re.findall(r"^(bzs?_\w+):", t, re.M)
        names += re.findall(r"^(bzs?_\w+)\s+equ\s+bzs?_", t, re.M)   # a VAR shared by an alias
                                                # (bz_lbuf on bz_boxbuf, bz_dmine on bz_font: the room trim)
        names += [n for n in EXTRA_SYMS if re.search(r"^%s:" % n, t, re.M)]
        names += ["%s.%s" % (pr, lo) for pr, lo in LOCAL_SYMS if _has_local(t, pr, lo)]
    inc = os.path.join(ROOT, "apps", "os88parts.inc")
    names += [n for n in EXTRA_SYMS if re.search(r"^%s:" % n, open(inc).read(), re.M)]
    names += [n for n in EXTRA_EQUS if re.search(r"^%s\s+equ\b" % n, open(inc).read(), re.M)]
    names = sorted(set(names))
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "probe.asm")
        b = os.path.join(td, "probe.bin")
        for _ in range(2):                      # a name inside an arm this build leaves out (wave 5b's
            open(p, "w").write(open(os.path.join(d, "bonanza.asm")).read() + "\n" +     # `%if BZ_REC = 4`:
                               "\n".join("dw " + n for n in names))                    # a C build's) is
            r = subprocess.run(NASM + ["-f", "bin", "-I", apps, "-I", d + "/", "-I", art + "/", "-o", b, p],
                               cwd=ROOT, capture_output=True, text=True)              # not this build's:
            gone = set(re.findall(r"symbol `([\w.]+)' not defined", r.stderr))       # dropped, once
            if not r.returncode or not gone:
                break
            names = [n for n in names if n not in gone]
        if r.returncode:
            raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
        raw = open(b, "rb").read()
        return dict(zip(names, struct.unpack("<%dH" % len(names), raw[-2 * len(names):])))


_SHELL = {}


def shell_symbols(src=None, art=None):
    """{label: offset in the SHELL PART} (SPEC.md 142.19.2): every bz_ label
    of bzface.inc and bzshell.asm, by assembling the part with a table of `dw
    label` on its end, as symbols() does for the package.  {} for a tree with
    no shell part (an earlier wave's)."""
    d = src or os.path.join(ROOT, "apps", "bonanza")
    art = art or at("build/bonanza-art")
    key = (d, art)
    if key in _SHELL:
        return _SHELL[key]
    asm = os.path.join(d, "bzshell.asm")
    if not os.path.exists(asm) or not os.path.exists(os.path.join(art, "bzlink.inc")):
        _SHELL[key] = {}
        return {}
    names = []
    for f in ("bzshell.asm", "bzface.inc"):
        names += re.findall(r"^(bzh?_\w+):", open(os.path.join(d, f)).read(), re.M)
    names = sorted(set(names))
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "probe.asm")
        b = os.path.join(td, "probe.bin")
        for _ in range(2):                      # (a label of the instruments' face is the BZDEV build's
            open(p, "w").write(open(asm).read() + "\n" + "\n".join("dw " + n for n in names))   # alone:
            r = subprocess.run(NASM + ["-f", "bin", "-I", os.path.join(ROOT, "apps") + "/", "-I", d + "/",
                                       "-I", art + "/", "-o", b, p], cwd=ROOT, capture_output=True, text=True)
            gone = set(re.findall(r"symbol `([\w.]+)' not defined", r.stderr))   # dropped, once)
            if not r.returncode or not gone:
                break
            names = [n for n in names if n not in gone]
        if r.returncode:
            raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
        raw = open(b, "rb").read()
    _SHELL[key] = dict(zip(names, struct.unpack("<%dH" % len(names), raw[-2 * len(names):])))
    return _SHELL[key]


class FaceLines:
    """The face's lines as bz_line draws them, across the SHELL PART's moves
    (SPEC.md 142.19.2): bz_line is in the part, which a launch drops and the
    next paint fetches again, perhaps elsewhere - so the breakpoint is the
    resident door's far call (bz_shcall.fc), where the part is held, and from
    there bz_line's address in it, re-armed at every door.  arm() before the
    run; next() -> ("line", text, regs) at each drawn line (DI = its end, the
    margin cell first), ("extra", address, regs) at one of EXTRA, None when
    the machine runs on past WAIT seconds.  The caller m.run()s after each."""

    def __init__(self, g, extra=(), wait=20):
        self.g, self.extra, self.wait = g, tuple(extra), wait
        self.door = g.a("bz_shcall.fc")

    def arm(self):
        g = self.g
        al = [self.door] + list(self.extra)
        try:
            al.append(g.shell_base() + shell_symbols()["bz_line"])
        except AssertionError:
            pass                                # (not held: the door re-arms when it is)
        g.m.bp_exec(*al)

    def next(self):
        g, m = self.g, self.g.m
        while True:
            if m.wait_stop(self.wait) != "breakpoint":
                return None
            r = m.regs()
            a = ((r["cs"] << 4) + r["ip"]) & 0xFFFFF
            if a == self.door:
                self.arm()
                m.run()
                continue
            if a in self.extra:
                return ("extra", a, r)
            n = (r["di"] - g.sym["bz_lbuf"]) & 0xFFFF
            return ("line", m.read(g.a("bz_lbuf"), min(n, 88)).decode("latin-1").strip(), r)


def mark(g, lane):
    """MARK a lane (SPEC.md 142.19.10, bz_latt): a poke of display or kick
    state is an event the walk would otherwise not see - the guest's own
    writers (a kick, a flag touched, a second, a lane entering) mark it -
    and MAKE the next walk (bz_lqt 0, item 10: the quiet walk compares no
    lane's state, so every writer outside the walk clears it, as a kick
    and bz_fmark do)"""
    if "bz_latt" in g.sym:
        g.m.write(g.a("bz_latt") + lane, b"\1")
    if "bz_lqt" in g.sym:
        g.m.write(g.a("bz_lqt"), b"\0")


def guest_propmax(art=None):
    """the guest's per-lane tables' size (SPEC.md 142.19.10): BZ_PROPMAX, the
    build's largest course's lanes - not the tool's ceiling, bbcourse.PROP_MAX"""
    t = open(os.path.join(art or at("build/bonanza-art"), "bzcourse.inc")).read()
    return int(re.search(r"^BZ_PROPMAX\s+equ\s+(\d+)", t, re.M).group(1))


def medals(crs):
    """a course's (G, S) in STEPS (wave 8c, SPEC.md 142.19.8.3): BZ_CRS_MEDALS's pair,
    out of the generated bzcourse.inc"""
    t = open(os.path.join(at("build/bonanza-art"), "bzcourse.inc")).read()
    m = re.search(r"^%macro BZ_CRS_MEDALS 0\n\s+dw ([^\n]+)", t, re.M)
    v = [int(x) for x in m.group(1).split(",")]
    k = CRS_K[crs]
    return v[2 * k], v[2 * k + 1]


def path_ident():
    """the PATHWAY's identity (wave 8b, SPEC.md 142.19.5): BZ_CRS_IDS's entry
    BZ_CRS_PATH (= BZ_NCRS; the title's follows it, SPEC.md 142.23), out of
    the generated bzcourse.inc - a save slot's +6 (142.19.6)"""
    t = open(os.path.join(at("build/bonanza-art"), "bzcourse.inc")).read()
    m = re.search(r"^%macro BZ_CRS_IDS 0\n\s+dw ([^\n]+)", t, re.M)
    k = int(re.search(r"^BZ_CRS_PATH\s+equ\s+(\d+)", t, re.M).group(1))
    return int(m.group(1).split(",")[k].strip().rstrip("h"), 16)


def make_log(keys, k, mat, ident=None):
    """bbcourse.encode_log's bytes for course K, stamped with that course's
    IDENTITY at +14 (SPEC.md 142.12.8: a replay REFUSES a log whose identity is
    not its course part's), unless IDENT is given (a row's refusal case)"""
    return BB.encode_log(keys, course=k, mat=mat, ident=course_k(k).ident if ident is None else ident)


# ---- the TEST COURSES (SPEC.md 142.54; docs/plans/BOUNCE-BONANZA-SOAK.md phase 3) ------------------------
# The rows' legs run on courses built for them, in the BZDEV=1 tree, found by NAME (CRS_K): TMIL (the wheel and
# the ring), TPLY (physics and replays), TQUIK and TCUP (exits and the save), BENCH (the A/B benchmark).  A
# scenario's log is MADE from the model (make_log of autopilot_keys or of a searched key script), never a
# shipped demo, so when the prototype courses leave the build no row notices.
TEST_CRS = ("bench", "tquik", "tcup", "tmil", "tply")
SHIPPED_CRS = ("roll", "hop")       # the shipped courses (the pathway's pads 0 and 1): their shipped demos are
                                    # the only shipped demos a row about shipped content plays
BZ_BENCH = 1200                     # bzgame.inc: the benchmark's frames
_AUTO = {}


def autopilot_keys(name, steps=6000, lead=0):
    """course NAME's autopilot, run on the model IN PLAY (bbcourse.Physics.auto, play=True: B's play=False
    model's goal ends nothing) to its goal or STEPS: -> (its key bytes, a step, and the step the goal came at or
    None) - once a process.  LEAD: that many idle steps first (no key), the autopilot from there - the same
    route at another phase of the course's clocked props (a windmill's gate, a lift).  make_log() of the keys is a log
    the guest's R replays to the same goal (the autopilot's own keys, as _peak_cannon recorded PEAK's)"""
    if (name, lead) not in _AUTO:
        c = course(name)
        p = BB.Physics(c, play=True, mat=c.ball)
        keys, goal = [], None
        for _ in range(lead):
            p.step(0)
            keys.append(0)
        for _ in range(steps):
            k = p.auto()
            p.step(k)
            keys.append(k)
            if p.goal:
                goal = len(keys)
                break
            if p.nfall:
                break
        _AUTO[(name, lead)] = (keys, goal)
    keys, goal = _AUTO[(name, lead)]
    return list(keys), goal


def auto_log(name, lead=0):
    """course NAME's autopilot route as a log (make_log, the course's identity stamped); LEAD: autopilot_keys'"""
    keys, _goal = autopilot_keys(name, lead=lead)
    return make_log(keys, CRS_K[name], course(name).ball)


def bench_end(g):
    """at a STOP on bz_presented of a benchmark (B): end it after this frame or within three more, WITH its
    results (bz_rcopy), by poking bz_frames to BZ_BENCH - 1 less what keeps its low two bits (bzphys reads
    them: `every 4th frame`).  A leg that has checked everything it needs stops here rather than at frame
    1,200 - a test course's route reaches its GOAL before 1,200 (TMIL's at ~795 CGA frames) and shows nothing
    new past it (B's autopilot runs on: the model's play=False, whose goal ends nothing).  -> the frames the run will have presented (bz_rframes then reads 1,200:
    a stopped run's frame count is this, not that)"""
    k = g.w("bz_frames")
    v = BZ_BENCH - 1 - ((BZ_BENCH - 1 - k) % 4)
    g.put("bz_frames", v)
    return k + 1 + (BZ_BENCH - 1 - v)


# TPLY's PLAYGROUND elements (tply.bbc's header): bbcourse's PLAY_* name the PLAYGROUND's cells; the plan's
# homes for the GROUND scenarios were PROVED on the model with these given TPLY's (BOUNCE-BONANZA-SOAK.md,
# TPLAY's table: the void fall's CGA kill 213, Hercules 181) - tply_geom() puts them in for a search and back
TPLY_GEOM = {"PLAY_RUNGS": ((1.5, (10, 9, 13, 12)), (1, (13, 9, 16, 12)), (0.5, (16, 9, 19, 12)), (2, (7, 9, 10, 12))),
             "PLAY_FRONT": 17, "PLAY_GAPROW": 12, "PLAY_LANE": 12, "PLAY_STRIP": (18, 21)}


class tply_geom(object):
    """`with tply_geom():` bbcourse's PLAY_* constants TPLY's for the block (host searches only)"""

    def __enter__(self):
        self.old = {k: getattr(BB, k) for k in TPLY_GEOM}
        for k, v in TPLY_GEOM.items():
            setattr(BB, k, v)
        return self

    def __exit__(self, *a):
        for k, v in self.old.items():
            setattr(BB, k, v)
        return False


def lane_rects(crs):
    """{record: (first word column, first block row, words, block rows, poses)}
    of every lane of a compiled course, the prop table's own (SPEC.md 142.12.3.1)"""
    return {r["i"]: (r["lane"]["col"], r["lane"]["brow"], r["lane"]["w"], r["lane"]["h"], r["lane"]["poses"])
            for r in crs.part["props"] if r["lane"]}


def true_pose(rec, nstep, pkick=None, hold=None, tsec=None):
    """a lane's TRUE pose after the frame's steps (bz_ltrue, SPEC.md 142.12.3.4,
    142.12.15 item 1): a rotor's from the LAST step's n (nstep - 1, the low
    word); a post's LIT while it has lit frames left on the glass ([bz_lhold],
    HOLD - display state, 142.12.6.3 as the owner's preview amended it: a kick
    gives it its record's lit frames, counted off only on frames it began
    drawn lit)"""
    if rec["kind"] == BB.PK_WINDMILL:
        return (((nstep - 1) + rec["seed"]) & rec["mask"] & 0xFFFF) >> rec["shift"]
    if rec["kind"] == BB.PK_CLOCK:              # wave 7 (SPEC.md 142.18.5): its digit of the seconds left
        return BB.clock_pose(tsec or 0, rec["place"])
    return 1 if hold is not None and hold[rec["i"]] else 0


def unpack_ball(tag):
    return A.ball_herc_pairs if tag == "herc" else A.ball_frame_indices


def _row_pix(data, o, n=A.RB):
    """N bytes at O as their 4N 2-bit pixels, leftmost first"""
    out = []
    for b in data[o:o + n]:
        out += LUT[b]
    return out


class Look(object):
    """what a frame was drawn from: the guest's physics state, read at a stop
    (Bz.look), shaped as bbcourse.sprite and bbcourse.shadow read a Physics"""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    @property
    def G8(self):
        return (self.gx + self.gy) >> 9

    def cell(self, wx, wy):
        return self.grid.cell(wx, wy)

    def key(self):
        return (self.px, self.py, self.sb, self.zb, self.air, self.spr, self.spy, self.gate)


class Ref:
    """The host's picture of one course on one card: bbcourse's render, the
    shadow, the material's sprite and the records laid back over it."""

    def __init__(self, tag, crs, art=None):
        self.tag, self.c, self.art = tag, crs, art
        pic = crs.pic
        self._ht = BB.htab() if tag == "herc" else None
        if tag == "cga":
            self.rows = [bytes(r) for r in pic]
        else:                       # the CGA's bytes through htab(), the table bz_hgen builds
            self.rows = [self._hrow(r, L) for L, r in enumerate(pic)]
        # wave 3 (SPEC.md 142.12.4.1): the MAP holds each lane's DRAWN pose, so the
        # course the card shows is the picture with every lane at the pose the
        # guest's bz_ldrw names; and the platform is on the card at its drawn line
        self._lanes = {r["i"]: BB._lane_of(crs, r) for r in crs.part["props"] if r["lane"]} \
            if crs.part.get("props") else {}
        self._plats = [r for r in crs.part.get("props") or () if r["kind"] == BB.PK_PLATFORM]
        self._plat = self._plats[0] if self._plats else None    # (two lifts, SPEC.md 142.12.4.7: rule() takes
                                                                # the one the card's slab is, by its columns)
        self._vcache = {}
        self.ghosted = 0            # foot()'s last count of ball pixels drawn through a laid record (a ghost)
        self.view = None            # (lanes {record: pose}, slab (x_l, y_t, over) or None), or None

    def rule(self, view, lk):
        """VIEW with the slab's over-or-under decided by the ORACLE, not read off
        the guest's [bz_pov]: OVER the ball when z_b + m < hP and s_b <= sP
        (SPEC.md 142.12.4.5; m 0 airborne, BZ_CLIMB grounded; sP the cell row of
        the square's centre at the drawn line), and never over a hidden ball"""
        if not view or not view[1] or self._plat is None:
            return view
        x_l, y_t = view[1][0], view[1][1]
        g = self.c.part["grid"]
        P = next((q for q in self._plats if BB.slab_xy(q, 0, g["x0"], g["y0"])[0] == x_l), self._plat)
        top = P["hP"] + BB.slab_rise(P, y_t, self.c.part["grid"]["x0"], self.c.part["grid"]["y0"])
        sP = BB.slab_s(P)
        over = not getattr(lk, "tube", 0) and lk.zb + (0 if lk.air else BB.CLIMB) < top and lk.sb <= sP
        return (view[0], (x_l, y_t, over))

    def _hrow(self, r, L):
        """a row of CGA inks (4-aligned) as the Hercules shows it on line L"""
        out = []
        for x in range(0, len(r), 4):
            b = (r[x] << 6) | (r[x + 1] << 4) | (r[x + 2] << 2) | r[x + 3]
            out += LUT[self._ht[256 * (L & 1) + b]]
        return bytes(out)

    def lane_rows(self, lanes):
        """the course's rows with each lane at the pose LANES names ({record: pose},
        a pose not in the lane - bz_pread's FFh - leaves the picture's)"""
        if not lanes:
            return self.rows
        key = tuple(sorted(lanes.items()))
        if key in self._vcache:
            return self._vcache[key]
        rows = list(self.rows)
        for i, q in lanes.items():
            L = self._lanes.get(i)
            if L is None or q not in L["pics"]:
                continue
            bx, by = L["rect"][0], L["rect"][1]
            for y, row in enumerate(L["pics"][q]):
                Ly = 8 * by + y
                seg = bytes(row) if self.tag == "cga" else self._hrow(row, Ly)
                r = bytearray(rows[Ly])
                r[8 * bx:8 * bx + len(seg)] = seg
                rows[Ly] = bytes(r)
        if len(self._vcache) > 256:
            self._vcache.clear()
        self._vcache[key] = rows
        return rows

    def slab_pix(self, x_l, y_t, under):
        """{(x, y): card value} of the platform's sprite at (x_l, y_t) over the
        values UNDER ({(x, y): value}, or a rows list): mask AND, frame OR byte
        by byte (SPEC.md 142.12.6.4; on the Hercules the frame's row r through
        htab's table (y_t + r) AND 1, 142.11.3)"""
        out = {}
        slab = self.c.slab
        for r in range(BB.PL_H):
            y = y_t + r
            for x in range(BB.PL_W):
                ink = slab.get((x, r))
                if ink is None:
                    continue
                if self.tag == "cga":
                    v = ink
                else:
                    b = ink << (6 - 2 * (x & 3))
                    v = LUT[self._ht[256 * (y & 1) + b]][x & 3]
                out[(x_l + x, y)] = v
        return out

    def base(self, view):
        """(the rows the card shows under the ball - lanes at their drawn poses,
        the slab at its drawn line - , the rows the occluder records lay back
        from: the MAP's, lanes but no slab)"""
        if not view:
            return self.rows, self.rows
        lanes, slab = view
        lrows = self.lane_rows(lanes)
        if not slab:
            return lrows, lrows
        rows = list(lrows)
        for (x, y), v in self.slab_pix(slab[0], slab[1], None).items():
            if 0 <= y < len(rows) and 0 <= x < len(rows[y]):
                r = bytearray(rows[y])
                r[x] = v
                rows[y] = bytes(r)
        return rows, lrows

    def foot(self, lk, view=None):
        """-> ({(x, y): card value} over the shadow's and the ball's footprints,
        ball pixels the records hid).  LK: a Look; VIEW: Bz.view()'s (the
        lanes' drawn poses and the slab), or None for a course without props.
        A HIDDEN ball (in a tube, SPEC.md 142.12.6.1) draws nothing."""
        view = view if view is not None else self.view
        if getattr(lk, "tube", 0):
            return {}, 0
        rows, lay = self.base(view)
        part = ball_part(lk.mat, self.tag, self.art)
        x4 = lk.px & ~3
        s = lk.px & 3
        out = {}
        if lk.spy is not None:                   # the shadow: AND only (142.11.9.4)
            mo = A.B2_SHDOFF + ((lk.spy & 1) * A.SHIFTS + s) * A.SHD_ROWS * A.RB
            for r in range(A.SHD_ROWS):
                y = lk.spy + r
                if not 0 <= y < len(rows):
                    continue
                for j, mp in enumerate(_row_pix(part, mo + r * A.RB)):
                    out[(x4 + j, y)] = rows[y][x4 + j] & mp
        kind, k = lk.spr                         # the sprite: mask AND, frame OR
        if kind == "roll":
            mo, fo = A.B2_MASKOFF + s * A.D * A.RB, A.B2_FRMOFF + k * A.D * A.RB
        else:                                    # (SPEC.md 142.38.10: the entry as DRAWN - B's one copy,
            base = A.B2_SQOFF if kind == "squash" else A.B2_SHAOFF      # A's shift made at the draw)
            em, ef = A.ent_rows(part, base, k, s, lk.py & 1)
            mo = len(part)
            part = bytes(part) + em + ef
            fo = mo + A.ENT // 2
        ball = {}
        for r in range(A.D):
            y = lk.py + r
            mrow, frow = _row_pix(part, mo + r * A.RB), _row_pix(part, fo + r * A.RB)
            for j in range(A.RB * 4):
                v = out.get((x4 + j, y), rows[y][x4 + j] if 0 <= y < len(rows) else 0)
                nv = (v & mrow[j]) | frow[j]
                out[(x4 + j, y)] = nv
                if mrow[j] != 3:
                    ball[(x4 + j, y)] = nv
        hidden = ghosted = 0
        if lk.gate:                              # the records (142.10.4.4's rule) over the
            m = 0 if lk.oair else BB.CLIMB      # footprint's lines and the ball's columns,
            for br in range(lk.py >> 3, ((lk.py + BB.FOOT_H - 1) >> 3) + 1):    # each laying its pixels
                for bc in range(x4 >> 3, ((x4 + BB.FOOT_W - 1) >> 3) + 1):     # LESS the checker's: the
                    for rec in self.c.by_block.get((br, bc), ()):              # card's model, the ghost
                        if lk.sb < rec["s"] and lk.zb + m < rec["top"]:        # dither (SPEC.md 142.15.10.3)
                            for (x, y) in rec["pix"]:
                                if not (lk.py <= y < lk.py + BB.FOOT_H and x4 <= x < x4 + BB.FOOT_W
                                        and (x, y) in out):
                                    continue
                                if BB.ghost(x, y):              # the checker keeps the buffer: a
                                    if (x, y) in ball and out[(x, y)] != lay[y][x]:     # GHOST pixel
                                        ghosted += 1
                                    continue
                                if (x, y) in ball and out[(x, y)] != lay[y][x]:
                                    hidden += 1
                                out[(x, y)] = lay[y][x]
            # SPEC.md 142.29: in a VOID cell of a GF_ANA part the guest's model lays too, after the records
            # (bbcourse.amodel_pix reads the same RAM form), its mask ORed with the checker as a record's is
            for (x, y) in BB.amodel_pix(self.c, (lk.gx >> 12, lk.gy >> 12), lk.zb, lk.oair, lk.px, lk.py):
                if (x, y) not in out:
                    continue
                if BB.ghost(x, y):
                    if (x, y) in ball and out[(x, y)] != lay[y][x]:
                        ghosted += 1
                    continue
                if (x, y) in ball and out[(x, y)] != lay[y][x]:
                    hidden += 1
                out[(x, y)] = lay[y][x]
        if view and view[1] and view[1][2]:     # the slab OVER the ball: last (142.12.4.5)
            for xy, v in self.slab_pix(view[1][0], view[1][1], None).items():
                if xy in out:
                    out[xy] = v
        self.ghosted = ghosted                  # (the ball's pixels the dither left showing through a laid
        return out, hidden                      # record: a ghost DRAWN, SPEC.md 142.15.10.1 - w4_replay's)

    def picture(self, R0, c0, lk, view=None):
        """200 rows (bytes) of the window whose top card row is R0 and left word
        column c0, drawn from LK (a Look) under VIEW (Bz.view's: the lanes'
        drawn poses and the slab; None: self.view, then the bare course)"""
        view = view if view is not None else self.view
        top, left, w = R0 * RL[self.tag], c0 * 8, W[self.tag]
        rows = self.base(view)[0]
        fp, _ = self.foot(lk, view)
        out = []
        for y in range(200):
            L = top + y
            row = rows[L][left:left + w]
            if any((x, L) in fp for x in range(lk.px & ~3, (lk.px & ~3) + BB.FOOT_W)):
                row = bytearray(row)
                for x in range(max(left, lk.px & ~3), min(left + w, (lk.px & ~3) + BB.FOOT_W)):
                    v = fp.get((x, L))
                    if v is not None:
                        row[x - left] = v
                row = bytes(row)
            out.append(row)
        return out


class Bz:
    """One guest with BONANZA's window open; every read is of a paused machine."""

    def __init__(self, ui, tag, sym, live=False):
        """LIVE: every address re-reads the window's W_SEG first (a row whose
        launches claim and drop, and so may see the movable region compacted
        under it, bonanza_exit); otherwise the base is banked once and
        check_base() says if it moved."""
        self.ui, self.m, self.tag, self.sym, self.live = ui, ui.m, tag, sym, live
        self.pre = None                         # the ball's state AT bz_tv (Walker): see look()
        self.win = ui.window("Bounce Bonanza")
        self.base = self.wseg() << 4
        assert self.base, "the window has no package segment"
        if "bz_dev" in sym:                     # SPEC.md 142.26.6: the instruments' keys and face,
            self.putb("bz_dev", 1)              # which every row drives (the window's own are a player's)

    def wseg(self):
        raw = self.m.read(self.m.sym("wm_wins"), G.MAX_WIN * G.WIN_SIZE)
        return struct.unpack_from("<H", raw, self.win.i * G.WIN_SIZE + G.W_SEG)[0]

    def check_base(self):
        """The region is OS88_REGION_MOVABLE: a compaction during a fetch could
        have moved it under every address banked from the old base."""
        now = self.wseg() << 4
        assert now == self.base, ("BONANZA's region moved from %05X to %05X (a compaction during op_fetch): "
                                  "the banked addresses are stale" % (self.base, now))

    def a(self, n):
        if self.live:
            self.base = self.wseg() << 4
        if n not in self.sym and n in shell_symbols():
            return self.shell_base() + shell_symbols()[n]
        return self.base + self.sym[n]

    def shell_base(self):
        """the SHELL PART's linear base (SPEC.md 142.19.2): its row's segment,
        the last row of the package's table, which must be FETCHED - a label
        of the face is in the part, never in the package"""
        if self.live:
            self.base = self.wseg() << 4
        t = self.base + self.sym["op_table"]
        n = self.m.read(t + 8, 1)[0]
        k = n - 1 - after_shell()
        row = self.m.read(t + 10 + 8 * k, 8)     # (the shell's row: before the pathway's and the title's)
        assert row[1] & 32, "the shell part (row %d) is not fetched: its labels have no address" % k
        return struct.unpack_from("<H", row, 6)[0] << 4

    def b(self, n):
        return self.m.read(self.a(n), 1)[0]

    def w(self, n):
        return struct.unpack("<H", self.m.read(self.a(n), 2))[0]

    def s(self, n):
        return struct.unpack("<h", self.m.read(self.a(n), 2))[0]

    def d(self, n):
        return struct.unpack("<I", self.m.read(self.a(n), 4))[0]

    def sd(self, n):
        return struct.unpack("<i", self.m.read(self.a(n), 4))[0]

    def put(self, n, v):
        self.m.write(self.a(n), struct.pack("<H", v & 0xFFFF))

    def putb(self, n, v):
        self.m.write(self.a(n), bytes([v & 0xFF]))

    def putd(self, n, v):
        self.m.write(self.a(n), struct.pack("<I", v & 0xFFFFFFFF))

    def state(self):
        """(S, R0, c0, px, py) as the package holds them now."""
        return (self.w("bz_S"), self.w("bz_R0"), self.w("bz_c0"), self.w("bz_px"), self.w("bz_py"))

    def bank_pre(self):
        """at bz_tv (the loop's marks): the ball as the frame's boxes drew it, before bz_early's step"""
        lo = self.sym["bz_phs"]
        self.pre = (self.m.read(self.base + lo, self.sym["bz_phe"] - lo), self.w("bz_px"), self.w("bz_py"),
                    self.b("bz_mat"), self.b("bz_hidn") if "bz_hidn" in self.sym else None)

    def nd(self):
        """bz_nstep AS THE FRAME WAS DRAWN, at bz_tf or bz_presented: less the steps bz_estp COUNTS as run in the wait
        (SPEC.md 142.4: a due step, the pre-step, or on a long wait several)"""
        return self.d("bz_nstep") - self.b("bz_estp")

    def dpx(self):
        """(bz_px, bz_py) as drawn: the bank at bz_tv, else live"""
        return (self.pre[1], self.pre[2]) if self.pre else (self.w("bz_px"), self.w("bz_py"))

    def drawn(self, n, k=0):
        """a byte of the ball's state (bz_phs .. bz_phe) as the frame DREW it: the bank at bz_tv when a loop made
        one, else the live byte"""
        if self.pre is None:
            return self.m.read(self.a(n) + k, 1)[0]
        return self.pre[0][self.sym[n] - self.sym["bz_phs"] + k]

    def vroll(self, lk):
        """The VGA's SHOWN roll frame (SPEC.md 142.46.11): the guest's, which
        bbcourse.vroll must give from the last frame's shown phases whenever
        this guest was looked at on the frame before (a skipped frame, or the
        first, leaves the rule unchecked: the guest's phases are its own)."""
        fr = self.w("bz_frames")
        shown = (self.w("bz_vG"), self.b("bz_vpy"), self.b("bz_vpxd"), self.b("bz_vpxp"))
        last = getattr(self, "_vroll", None)
        if last and last[0] == fr:
            return last[2]
        f = lk.spr[1]
        if last and last[0] == fr - 1:
            G = ((lk.gx + lk.gy) >> 9) & 0xFFFF       # (a full write last frame cleared bz_vrv: the true phases)
            want = BB.vroll(None if last[3] else last[1], f >> 3, f & 7, G, lk.px)
            assert want == shown[1:3], ("BZV_ROLL showed phases %s, the model %s (frame %d; last %s, true %d %d, "
                                        "G %d px %d; live px %d frm %d pre %s)"
                                        % (shown[1:3], want, fr, last[1], f >> 3, f & 7, G, lk.px,
                                           self.w("bz_px"), self.w("bz_frm"), self.pre is not None))
        assert shown[2] & 3 == f & 3, ("the shown x phase is not the sprite's shift", shown, f)
        spr = ("roll", shown[1] * 8 + shown[2])
        self._vroll = (fr, shown, spr, self.b("bz_full"))
        return spr

    def look(self, crs):
        """The Look the frame the guest holds now was drawn from (at bz_tf or
        bz_presented), CRS the host's course (its cells: the OCC gate and OCCG):
        the physics state, the sprite bbcourse.sprite chooses from it, and the
        shadow - drawn when [bz_snv] says the box layout drew it, which is
        CHECKED against the model's candidate (bbcourse.shadow): -> (Look, a
        complaint or None)."""
        grid = getattr(crs, "_grid", None)
        if grid is None:
            grid = crs._grid = BB.Grid(crs.cga, crs.wcga)
        lo = self.sym["bz_phs"]
        # THE EARLY STEP (SPEC.md 142.4) runs at bz_tv, AFTER the frame's boxes were composed: the live ball is
        # a step ahead of the picture on such a frame.  A Walker stopped at bz_tv banks the state as drawn.
        raw, px, py, mat, hidn = self.pre or (self.m.read(self.base + lo, self.sym["bz_phe"] - lo),
                                              self.w("bz_px"), self.w("bz_py"), self.b("bz_mat"),
                                              self.b("bz_hidn") if "bz_hidn" in self.sym else None)

        def f(n, fmt):
            return struct.unpack_from(fmt, raw, self.sym[n] - lo)[0]
        lk = Look(grid=grid, gx=f("bz_gx", "<I"), gy=f("bz_gy", "<I"), gz=f("bz_gz", "<i"), air=f("bz_air", "B"),
                  mst=f("bz_mst", "B"), mct=f("bz_mct", "B"), sqf=f("bz_sqf", "B"), ghv=f("bz_ghv", "B"),
                  gh=f("bz_gh", "<h"), sb=f("bz_sb", "<H"), pokd=f("bz_pokd", "B"),
                  mat=mat, px=px, py=py, y0=grid.y0,
                  stf=f("bz_stf", "B") if "bz_stf" in self.sym else 0)    # (wave 6: the stretch, 142.16.4.4)
        lk.zb = lk.gz >> 8
        # SPEC.md 142.49: the rule's air state - a LOW FLIGHT over a floor takes the grounded margin (bz_occ's key)
        lk.oair = 1 if lk.air and not (lk.ghv and lk.zb < (lk.gh >> 2) + BB.CLIMB) else 0
        # the HIDDEN ball (SPEC.md 142.14.19 item 4): bz_hidn, in a tube or HOLED OUT - its capture frame
        # restores its footprint; an earlier wave's build has bz_tube alone
        lk.tube = hidn if hidn is not None else f("bz_tube", "B") if "bz_tube" in self.sym else 0
        lk.spr = BB.sprite(lk, self.tag == "herc")
        if self.tag == "vga" and lk.spr[0] == "roll":
            lk.spr = self.vroll(lk)
        if lk.tube:                              # hidden in a tube: no sprite, no shadow
            lk.gate, lk.spy = False, None
            return lk, ("the guest drew a shadow ([bz_snv] 1) for a hidden ball (a tube, or holed)"
                        if self.b("bz_snv") else None)
        centred = not lk.pokd
        cell = grid.cell(lk.gx >> 12, lk.gy >> 12)
        # bz_occ's gate (bz_mkboxes: the centre's OCC airborne, its OCCG grounded,
        # or a harness's poke): with no poke since the last step the window is
        # centred on the ball's cell, whose flag is read from the HOST's course,
        # so a wrong flag still shows
        lk.gate = not centred or bool(cell[4] & (BB.FL_OCC if lk.air else BB.FL_OCCG))
        cand = BB.shadow(lk)                     # (spy, px) or None
        drawn = self.b("bz_snv")
        why = None
        if drawn and cand is None:
            why = "the guest drew a shadow ([bz_snv] 1) where the model has none"
        elif cand is not None and not drawn and not lk.gate and not self.fifth():
            why = "the guest drew no shadow where the model has one and no occluder pass runs"
        elif drawn and cand is not None and self.s("bz_spy") != cand[0]:
            why = "the guest's shadow line [bz_spy] %d is not the model's %d" % (self.s("bz_spy"), cand[0])
        lk.spy = cand[0] if (drawn and cand is not None) else None
        return lk, why

    def fifth(self):
        """a frame with a CONTACT group may leave the shadow's new footprint out
        (SPEC.md 142.12.4.3: the contact group would be a fifth box) - the one
        other frame that draws no shadow where the model has one"""
        return "bz_ctype" in self.sym and self.b("bz_ctype") != 0

    def lanes(self):
        """{record: DRAWN pose} of the course's lanes ([bz_ldrw], SPEC.md
        142.12.4.1), or {} for a build or course without them"""
        if "bz_ldrw" not in self.sym:
            return {}
        n = self.b("bz_nlane")
        return dict(enumerate(self.m.read(self.a("bz_ldrw"), n))) if n else {}

    def slab(self):
        """(x_l, y_t, over) of the platform as the card holds it ([bz_pox],
        [bz_pline], [bz_pov] 1), or None: no platform, or none on the card"""
        if "bz_pidx" not in self.sym or self.b("bz_pidx") == 0xFF:
            return None
        pl = self.w("bz_pline")
        if pl == 0x8000:
            return None
        return (self.w("bz_pox"), pl, self.b("bz_pov") == 1)

    def view(self, at_tf=False, prev=None):
        """what the course on the card is drawn from: (lanes, slab).  At bz_tf
        (AT_TF) the card still shows the LAST frame's slab (PREV's: bz_props has
        already moved [bz_pline] to its new line, drawn by this frame's box after
        the flip) and the contact lane at its pose BEFORE its sync ([bz_cold]):
        the old window, untouched but for the wheel's commits"""
        lanes = self.lanes()
        if not at_tf:
            return (lanes, self.slab())
        if lanes and self.b("bz_ctype") == 1:
            lanes[self.b("bz_cln")] = self.b("bz_cold")
        return (lanes, prev[1] if prev else None)

    def phys(self):
        """(nstep, gx, gy, gz, gvx, gvy, gvz, air): bbcourse.Physics.state()'s shape"""
        return (self.d("bz_nstep"), self.d("bz_gx"), self.d("bz_gy"), self.sd("bz_gz"),
                self.s("bz_gvx"), self.s("bz_gvy"), self.s("bz_gvz"), self.b("bz_air"))

    def boxes(self):
        """[(x0, y0, w, h, group)] of the frame's boxes, in their write order"""
        n = self.w("bz_nbox")
        raw = self.m.read(self.a("bz_boxes"), 4 * BZ_BOXD)
        return [struct.unpack_from("<HhHH", raw, i * BZ_BOXD) + (raw[i * BZ_BOXD + 18],) for i in range(min(n, 4))]

    def log_runs(self):
        """the linear address of the replay log's RUNS (SPEC.md 142.11.12.1): the log is two pieces - its
        16-byte header resident at bz_rlog, its runs in THE KIT's zero tail ([bz_kseg]:BZ_KIT_RLOG + 16).
        Asserts the kit is here (a log with no kit has no runs)"""
        ks = self.w("bz_kseg")
        assert ks, "the kit is not here ([bz_kseg] 0): the log has no runs"
        return (ks << 4) + BB.kit_rlog_off() + BB.RLOG_HDR

    def read_log(self, n=None):
        """the session's log, its first N bytes (all 4,096 by default) as one run of bytes: bz_rlog's
        header, then the runs out of the kit's tail"""
        n = BB.RLOG_SIZE if n is None else n
        hdr = bytes(self.m.read(self.a("bz_rlog"), min(n, BB.RLOG_HDR)))
        return hdr + (bytes(self.m.read(self.log_runs(), n - BB.RLOG_HDR)) if n > BB.RLOG_HDR else b"")

    def write_log(self, log):
        """a log (bbcourse.encode_log's bytes) into the session's - the header into bz_rlog, the runs into
        the kit's tail, the rest zeroed"""
        assert BB.RLOG_HDR <= len(log) <= BB.RLOG_SIZE
        log = bytes(log) + bytes(BB.RLOG_SIZE - len(log))
        self.m.write(self.log_runs(), log[BB.RLOG_HDR:])
        self.m.write(self.a("bz_rlog"), log[:BB.RLOG_HDR])

    def decode(self, S):
        """The card memory as the 6845 scans it from start address S (words)."""
        tag = self.tag
        raw = self.m.read(0xB8000, 0x4000) if tag == "cga" else self.m.read(0xB0000, 0x8000)
        rb, nb = RB[tag], RL[tag]
        out = []
        for y in range(200):
            bank = (y % nb) * 0x2000
            o = ((y // nb) * rb + 2 * S) % 8192
            line = raw[bank + o:bank + min(o + rb, 8192)]
            if len(line) < rb:
                line += raw[bank:bank + rb - len(line)]
            out.append(b"".join(LUT[c] for c in line))
        return out

    def key(self, name):
        """A press the package sees: down, 40 ms of guest time, up (the launch waits for the release)."""
        self.m.key(name, up=False)
        M.pace(self.m, .04)
        self.m.key(name, down=False)


def diff(got, exp):
    """-> (pixels that differ, their box) for two lists of rows."""
    n, ys, xs = 0, [], []
    for y, (g, e) in enumerate(zip(got, exp)):
        if g != e:
            bad = [x for x in range(len(e)) if g[x] != e[x]]
            n += len(bad)
            ys.append(y)
            xs += [bad[0], bad[-1]]
    return n, (min(ys), max(ys), min(xs), max(xs)) if n else None


class Walker:
    """The frame loop under breakpoints: bz_tf and bz_presented (and bz_t0, and
    EXTRA: more names of the package's to stop on, each returned by its name)."""

    def __init__(self, g, t0=False, extra=()):
        self.g, self.m = g, g.m
        self.tf, self.pr = g.a("bz_tf"), g.a("bz_presented")
        self.tv = g.a("bz_tv")                  # (the ball as drawn, before the early step: Bz.look)
        g.pre = None
        self.t0 = g.a("bz_t0") if t0 else None
        self.extra = {}
        for n in extra:
            if isinstance(n, tuple):             # (name, offset): an address past a label
                self.extra[g.a(n[0]) + n[1]] = "%s+%d" % n
            else:
                self.extra[g.a(n)] = n

    def arm(self):
        self.m.bp_exec(*([a for a in (self.t0, self.tv, self.tf, self.pr) if a is not None] + list(self.extra)))

    def next(self):
        """Run to the next mark; -> 't0', 'tf', 'pr' or an EXTRA name."""
        m, g = self.m, self.g
        while True:
            m.run()
            st = m.wait_stop(60)
            assert st == "breakpoint", "the frame loop stopped reaching its marks (state %r)" % st
            r = m.regs()
            flat = ((r["cs"] << 4) + r["ip"]) & 0xFFFFF
            if flat == self.tv:                 # bank the ball as drawn: bz_early runs next
                g.bank_pre()
                continue
            break
        self.r = r
        if flat == self.t0:
            g.pre = None
        if flat == self.tf:
            return "tf"
        if flat == self.t0:
            return "t0"
        if flat in self.extra:
            return self.extra[flat]
        assert flat == self.pr, "stopped at %05X, none of the marks" % flat
        return "pr"


def pic_now(g, ref, st=None):
    """The host picture of the frame the guest holds now (at bz_presented)."""
    st = st or g.state()
    lk, _ = g.look(ref.c)
    return ref.picture(st[1], st[2], lk)


def glass(g, ref, crs_name="first"):
    """Part 1: the card's own rasterisation of a resting ball's frame (FIRST; phase 3: CRS_NAME None, F's own
    course BZ_CRS_DEFAULT - pad 0's, ROLL - with nothing poked)."""
    m, tag = g.m, g.tag
    kc = CRS_K[crs_name] if crs_name else crs_default()
    if crs_name:
        m.pause()                   # (F plays [bz_crsel], pad 0's course at the entry: CRS_NAME poked)
        g.putb("bz_crsel", kc)
        m.run()
    g.key("KeyF")                   # (F: a free play - Enter is the game since wave 8b)
    M.until(m, lambda _: g.b("bz_fs") == 1 and g.w("bz_frames") > 20, "play mode runs", guest=60)
    m.pause()
    g.check_base()
    assert g.b("bz_mode") == 0, "Enter started the benchmark, not play"
    assert g.b("bz_crs") == kc, "F played course %d, not %s" % (g.b("bz_crs"), crs_name_of(kc))
    m.bp_exec(g.a("bz_presented"))
    seen, same, ball = None, 0, None
    for _ in range(200):                # four presents with nothing moving: every refresh since
        m.run()                         # the first of them scanned the one picture
        assert m.wait_stop(60) == "breakpoint", "play mode stopped presenting"
        st = g.state()
        assert ball in (None, st), ("the ball moved with no key held", ball, st)
        ball = st
        # (FIRST's CLOCKS count in free play, wave 7: a digit lane redrawn on the last present is in card
        # memory but not yet on the refresh already scanned - the glass a second's digit behind, 21 pairs on
        # the Hercules.  So the LANES as drawn are part of "nothing moving", and the stop waits a change out)
        nl = g.b("bz_nlane")
        st = st + (bytes(g.m.read(g.a("bz_ldrw"), nl)) if nl else b"",)
        same = same + 1 if st == seen else 1
        seen = st
        if same == 4:
            break
    assert same == 4, "no four presents running with the picture still (the lanes as drawn: %r)" % (seen[5],)
    m.bp_exec()
    S, R0, c0, px, py = seen[:5]
    lk, why = g.look(ref.c)
    assert why is None, "play mode's resting frame: %s" % why
    # (wave 7, SPEC.md 142.18.5: FIRST has clocks - the lanes as the guest DREW them, its digits the seconds left)
    nl = g.b("bz_nlane")
    view = ref.rule((dict(enumerate(g.m.read(g.a("bz_ldrw"), nl))), g.slab()), lk) if nl else None
    exp = ref.picture(R0, c0, lk, view)
    n, box = diff(g.decode(S), exp)
    assert n == 0, "play mode's resting frame: card memory != the course (%d px, box %s)" % (n, box)
    fw, fh, fd = m.fbuf(0)
    wrong = ref.picture(R0, c0 + 1, lk, view)
    res = glass_cga(fw, fh, fd, exp, wrong) if tag == "cga" else glass_herc(fw, fh, fd, exp, wrong)
    print("%s glass (%s, the %s ball at rest at %d,%d): framebuffer %dx%d; %s" % (
        tag, crs_name_of(kc), A.MAT_NAMES[lk.mat], px, py, fw, fh, res), flush=True)
    m.run()
    g.key("Escape")
    M.until(m, lambda _: g.b("bz_fs") == 0, "play mode ends on Esc", guest=60)
    dropped(g, "the glass's play")


def dropped(g, what):
    """Wait for the LAUNCH to return, not only the play: bz_launch's .drop
    writes bz_cseg and bz_bseg 0 last, after both op_drop calls."""
    M.until(g.m, lambda _: g.w("bz_cseg") == 0 and g.w("bz_bseg") == 0,
            "the launch to drop its parts after %s" % what, guest=30)


def _px(fd, fw, x, y):
    o = (y * fw + x) * 3
    return fd[o:o + 3]


def glass_cga(fw, fh, fd, exp, wrong):
    """The CGA's rendering: 320 x 200 inks, each at (x0 + sx*x, y0 + sy*y).  Aligned by
    black/not-black on a sample, then every pixel through a palette that must be a bijection."""
    sx, sy = max(1, fw // 320), max(1, fh // 200)
    blk = b"\0\0\0"
    best = None
    for y0 in range(0, fh - 200 * sy + 1):
        for x0 in range(0, fw - 320 * sx + 1):
            bad = 0
            for y in range(0, 200, 9):
                for x in range(0, 320, 5):
                    bad += (_px(fd, fw, x0 + sx * x, y0 + sy * y) == blk) != (exp[y][x] == 0)
            if best is None or bad < best[0]:
                best = (bad, x0, y0)
    _, x0, y0 = best
    cols = [[_px(fd, fw, x0 + sx * x, y0 + sy * y) for x in range(320)] for y in range(200)]
    pal = {}
    for y in range(200):
        for x in range(320):
            pal.setdefault(cols[y][x], set()).add(exp[y][x])
    assert all(len(v) == 1 for v in pal.values()) and len(pal) == len(set().union(*pal.values())), \
        ("the CGA glass is not the expected 320 x 200 picture under one palette", x0, y0,
         {k.hex(): sorted(v) for k, v in pal.items()})
    inv = {next(iter(v)): k for k, v in pal.items()}
    nwrong = sum(1 for y in range(200) for x in range(320) if inv.get(wrong[y][x]) != cols[y][x])
    assert nwrong > 1000, "the glass check cannot fail: the picture one column over matches it too (%d px)" % nwrong
    border = set()
    for y in range(fh):
        for x in range(fw):
            if not (y0 <= y < y0 + 200 * sy and x0 <= x < x0 + 320 * sx):
                border.add(_px(fd, fw, x, y))
    assert len(border) <= 1, ("more than a border colour outside the 320 x 200 field", len(border))
    return ("the 320 x 200 field at (%d,%d), scale %dx%d, equals the picture under palette %s; "
            "one column over differs in %d px (the control)" % (
                x0, y0, sx, sy, {i: inv[i].hex() for i in sorted(inv)}, nwrong))


def glass_herc(fw, fh, fd, exp, wrong):
    """The Hercules' rendering: 720 card pixels a line as 360 pairs, 200 lines, nothing lit
    elsewhere.  Aligned by search (the framebuffer crops and offsets the field)."""
    lit = [y for y in range(fh) if any(fd[(y * fw + x) * 3] for x in range(fw))]
    assert lit, "the Hercules shows nothing"
    top, bot = lit[0], lit[-1]
    assert bot - top + 1 <= 200, ("the Hercules lights %d lines, more than the 200-line field" % (bot - top + 1),
                                  top, bot)

    def pair(x, y, gx0, gy0):
        X = 2 * x + gx0
        o = ((y + gy0) * fw + X) * 3
        return ((fd[o] != 0) << 1) | (fd[o + 3] != 0)

    best = None
    for gy0 in range(max(0, bot - 199), min(fh - 199, top + 1)):
        for gx0 in range(-32, 33):
            bad = 0
            for y in range(0, 200, 9):
                for x in range(20, 340, 5):
                    X = 2 * x + gx0
                    if 0 <= X and X + 1 < fw:
                        bad += pair(x, y, gx0, gy0) != exp[y][x]
            if best is None or bad < best[0]:
                best = (bad, gx0, gy0)
    _, gx0, gy0 = best
    xs = [x for x in range(360) if 0 <= 2 * x + gx0 and 2 * x + gx0 + 1 < fw]
    n = sum(1 for y in range(200) for x in xs if pair(x, y, gx0, gy0) != exp[y][x])
    assert n == 0, "the Hercules glass differs from the picture in %d of %d pairs" % (n, 200 * len(xs))
    assert len(xs) >= 340, ("the framebuffer shows only %d of the 360 pairs" % len(xs), gx0)
    elit = [y for y in range(200) if any(exp[y])]
    assert (top, bot) == (gy0 + elit[0], gy0 + elit[-1]), \
        ("lines lit outside the picture's own lit lines", (top, bot), (gy0 + elit[0], gy0 + elit[-1]))
    nwrong = sum(1 for y in range(200) for x in xs if pair(x, y, gx0, gy0) != wrong[y][x])
    assert nwrong > 1000, "the glass check cannot fail: the picture one column over matches it too"
    return ("the 200-line field is lines %d-%d; lit lines %d-%d are exactly the picture's own (nothing lit "
            "outside it); %d of 360 pairs on the framebuffer (field offset %d card px), all equal to the "
            "picture; one column over differs in %d (the control)" % (
                gy0, gy0 + 199, top, bot, len(xs), gx0, nwrong))


def bench(g, ref, trial=False, mill=False, hvoff=None, camscr=None, crs=None, stop=False, tpokes=True):
    """Parts 2 and 3: a benchmark (BENCH, or TRIAL or MILL poked into [bz_crs]
    at bz_launch's entry), stopped at bz_tf and bz_presented on chosen frames;
    on TRIAL and MILL also at bz_col, bz_boxw and bz_occ.gate on every frame
    (the order), and on MILL at every bz_wcommit (which way each pose reached
    the glass, SPEC.md 142.12.4.2).  HVOFF: [bz_hvoff] poked at the launch
    (BENCH's leg: 1, wave 2's camera, so it steps the eight directions as
    wave 2's did, SPEC.md 142.12.13.2).  CAMSCR: [bz_camscr] poked at the launch
    (wave 6b, SPEC.md 142.17.6.7: BENCH's leg 1, the SCRIPTED camera, so the
    eight directions are the scroll engine's under a fixed cycle; LATTICE's
    own directions on BENCH are REPORTED by bbcourse's item 8; the other legs
    0).
    Phase 3 (BOUNCE-BONANZA-SOAK.md): CRS names the course poked into [bz_crs]
    (default: BENCH's own, or TRIAL / MILL for those legs), so TRIAL and MILL
    together are ONE run of a test course (TMIL); STOP ends the run (bench_end,
    with its results) at the first bz_presented by which every frame the leg's
    verdict needs is checked - or two steps short of the route's goal (the
    route's last feature, B's autopilot running on past it); TPOKES False leaves the TRIAL leg's three-box
    poke out (a route that makes its own three-box frames: TMIL's)."""
    m, tag = g.m, g.tag
    leg = crs.upper() if crs else "MILL" if mill else "TRIAL" if trial else "BENCH"
    kcrs = CRS_K[crs] if crs else CRS_K["tmil" if mill else "trial"] if (trial or mill) else None
    goal = autopilot_keys(crs)[1] if crs and stop else None
    order = trial or mill
    extra = ("bz_col", "bz_boxw", "bz_occ.gate") if order else ()
    if mill:
        extra += ("bz_wcommit", box_point(g))
    extra += (LATE_AT,)                         # (every late box, by index: bz_wbox's `inc word [bz_late]`)
    wk = Walker(g, t0=trial, extra=extra)
    if kcrs is not None or hvoff is not None or camscr is not None:
        m.bp_exec(g.a("bz_launch"))
        g.key("KeyB")
        assert m.wait_stop(60) == "breakpoint", "B did not reach bz_launch"
        if kcrs is not None:                    # the benchmark on its course, with its ball
            g.putb("bz_crs", kcrs)
        if hvoff is not None and "bz_hvoff" in g.sym:
            g.putb("bz_hvoff", hvoff)
        if camscr is not None and "bz_camscr" in g.sym:
            g.putb("bz_camscr", camscr)
        wk.arm()
    else:
        wk.arm()                                # the desktop never runs these: armed before B
        g.key("KeyB")
    done = {d: 0 for d in DIRS}
    checks, tfchecks, fails, full_checked, controls = 0, 0, [], 0, None
    laid_checked, hid_checked, hid_px, glaid = 0, 0, 0, 0
    shd_checked, b3_checked, nbox_seen = 0, 0, {}
    shdin_checked = 0
    order_frames, order_bad, walk_max = 0, 0, 0
    prev = None                             # the last presented frame's (S, R0, c0, px, py) + Look
    want = False
    moving = 0
    nlay0 = 0
    first = True
    ev, ngate = [], 0
    fr = 0
    tpokes, tpoke_next = [], TPOKE_AT
    feat = {k: 0 for k in MILL_FEATS}       # MILL: the frames checked with each feature
    seen = {k: 0 for k in MILL_FEATS}       # ...and the frames that had it at all
    commits, exits, ndef0, tube0 = [], [], 0, 0
    cwrap = False                           # a wheel commit across the ring's end since the last bz_presented
    npwt0 = 0
    fview = None
    wraps, tallest = 0, [0, 0]
    lates = []                              # [(frame, box index, boxes, (x0, y0, w, h))]: bz_late's every count
    while True:
        k = wk.next()
        if first:
            g.check_base()
            first = False
        if k == LATE_NAME:
            lates.append(late_hit(g, wk.r))
            continue
        if k == "t0":
            # TRIAL's route makes no frame of three boxes (its shadow jumps a
            # line only over OCC cells, where the gate drops a box of its own),
            # so the leg MAKES one: the ball poked airborne across the window
            if trial and tpokes and not b3_checked and fr >= tpoke_next and len(tpokes) < TPOKE_MAX \
                    and 0 < ((g.w("bz_subs") - g.w("bz_lsubs")) & 0xFFFF) < 0x8000:   # (a step DUE at this top:
                                                # not the wait's pre-step's lead, bz_lsubs one ahead, SPEC.md 142.4)
                tpoke_next = fr + TPOKE_EVERY
                got = tpoke(g, ref.c)
                if got:
                    tpokes.append((fr + 1,) + got)
            continue
        if k == "bz_col":
            r = wk.r
            ev.append(("col", r["ax"], r["bx"], r["cx"]))
            continue
        if k == "bz_boxw":
            si = wk.r["si"]
            x0, y0, w, h = struct.unpack("<HhHH", m.read(g.base + si, 8))
            ev.append(("box", (si - g.sym["bz_boxes"]) // BZ_BOXD, y0, h, x0, w))
            continue
        if k == "bz_occ.gate":
            ngate += 1
            continue
        if k == "bz_wcommit":
            commits.append(commit_kind(g, wk.r))
            cwrap = cwrap or commit_wraps(g)
            continue
        if k == "bz_ts+9":
            bad, tl, ptl = box_check(g, "%s frame %d" % (leg, g.w("bz_frames") + 1))
            fails += bad
            tallest = [max(tallest[0], tl), max(tallest[1], ptl)]
            continue
        if k == "tf":
            if mill:                            # ORACLE CHECK 5: the wheel's commits' map words
                fails += ["%s frame %d at bz_tf: %s" % (leg, g.w("bz_frames") + 1, x) for x in map_check(
                    g, ref.c, [c[1] for c in commits if c[0] in ("ahead", "behind")])]
                fails += wnear_check(g, ref.c, commits, "%s frame %d" % (leg, g.w("bz_frames") + 1))
            if g.b("bz_mode") != 1:
                raise AssertionError("B did not start the benchmark")
            if kcrs is not None and g.b("bz_crs") != kcrs:
                raise AssertionError("the %s leg runs course %d, not %s" % (leg, g.b("bz_crs"), leg))
            full = g.b("bz_full")
            dr, dc = g.s("bz_dr"), g.s("bz_dc")
            dk = ((dr > 0) - (dr < 0), (dc > 0) - (dc < 0))
            moving += dk != (0, 0)
            lk, why = g.look(ref.c)
            if why:
                fails.append("%s frame %d at bz_tf: %s" % (leg, g.w("bz_frames") + 1, why))
            # does the ORACLE hide part of this frame's ball behind a record? (decided on the host,
            # not off [bz_nlay]: a build whose pass never runs must still have these frames checked)
            _, hid = ref.foot(lk)
            laid = hid > 0
            nlay = g.w("bz_nlay")
            glaid += nlay != nlay0
            nlay0 = nlay
            bxs = g.boxes()
            nbox_seen[len(bxs)] = nbox_seen.get(len(bxs), 0) + 1
            shd_own = bool(g.b("bz_snv")) and any(b[4] == 1 for b in bxs)
            shd_in = bool(g.b("bz_snv")) and bool(bxs) and not shd_own    # the shadow in the ball's box
            three = len(bxs) >= 3
            fview = None
            if mill:                            # what this frame shows of the props (142.12.13.2)
                fview = mill_feats(g, ref, commits, ndef0, dk, npwt0)
                ndef0 = g.w("bz_ndef")
                npwt0 = g.w("bz_npwt") if "bz_npwt" in g.sym else 0
                for f in fview:
                    seen[f] = seen.get(f, 0) + 1
            want = bool(full and not full_checked) or (dk in done and done[dk] < FIRST_EACH) or \
                (laid and laid_checked < LAY_EACH) or (dk != (0, 0) and moving % EVERY == 0) or \
                (trial and shd_own and shd_checked < SHD_EACH) or (trial and three and b3_checked < B3_EACH) or \
                (trial and shd_in and shdin_checked < SHD_EACH) or \
                bool(fview and (any(feat.get(f, 0) < FEAT_EACH for f in fview) or "wnear" in fview))
            if want and prev is not None and not full:
                assert g.w("bz_S") == prev[0][0], "bz_S moved before bz_tf"
                n, box = diff(g.decode(prev[0][0]), ref.picture(prev[0][1], prev[0][2], prev[1],
                                                                g.view(True, prev[2])))
                tfchecks += 1
                if n:
                    fails.append("%s frame %d (%+d,%+d) at bz_tf: the shown window (S %d) is not the last "
                                 "frame's picture, card != oracle: %d px, lines %d-%d, x %d-%d" % (
                                     leg, g.w("bz_frames") + 1, dr, dc, prev[0][0], n, *box))
            wk.dk, wk.full, wk.laid, wk.shd, wk.three, wk.shdin = dk, full, laid, shd_own, three, shd_in
            wk.frame = (full, g.w("bz_wtop"), g.w("bz_H"), dc, bxs)
            wk.feats = fview or ()
            ev = []                             # (the pass ran before bz_tf: ngate is this frame's)
            continue
        # bz_presented
        st = g.state()
        lk, _ = g.look(ref.c)
        view = ref.rule(g.view(), lk)
        fr = g.w("bz_frames")
        # THE RING'S END (SPEC.md 142.13.4.4): a 2- to 4-word box whose block rows cross 2000h - every such
        # frame checked (the `fastwrap` red writes its crossing row down the unrolled block)
        if not g.b("bz_full") and wrap_boxes(g, st, g.boxes()):
            wraps += 1
            want = True
            wk.feats = tuple(getattr(wk, "feats", ())) + ("wrapbox",)
        if mill:
            fails += ["%s frame %d at bz_presented: %s" % (leg, fr, x) for x in map_check(
                g, ref.c, [c[1] for c in commits if c[0] == "lead"])]
            if any(c[0] == "lead" for c in commits):        # the LEAD is after bz_tf
                wk.feats = tuple(wk.feats) + ("lead",)
                seen["lead"] += 1
                want = want or feat["lead"] < FEAT_EACH
            if lk.tube:
                wk.feats = tuple(wk.feats) + ("transit",)
                seen["transit"] += 1
                want = want or feat["transit"] < FEAT_EACH
            if cwrap:                           # (a commit's rectangle crossing the ring's end: `wrapmask`)
                wk.feats = tuple(wk.feats) + ("wrapcommit",)
                seen["wrapcommit"] += 1
                want = want or feat["wrapcommit"] < FEAT_EACH
            if tube0 and not lk.tube:           # a tube's exit: the ball's footprint in the window
                x4, top, left = lk.px & ~3, st[1] * RL[tag], st[2] * 8
                inside = left <= x4 and x4 + BB.FOOT_W <= left + W[tag] and top <= lk.py and \
                    lk.py + BB.FOOT_H <= top + 200
                exits.append((fr, x4, lk.py, inside))
                if not inside:
                    fails.append("MILL frame %d: the ball came out of tube %d at %d,%d, its footprint not inside "
                                 "the window (R0 %d c0 %d): GLIDE did not keep the ghost in it (SPEC.md 142.12.6.1)"
                                 % (fr, tube0, x4, lk.py, st[1], st[2]))
            tube0 = lk.tube
            commits = []
            cwrap = False
        if order:
            walk_max = max(walk_max, ngate)
            if ngate > 1:
                fails.append("%s frame %d: the occluder pass's walk entered %d times (once a frame at most, "
                             "SPEC.md 142.11.10.2)" % (leg, fr, ngate))
            full, wtop, H, dc, bxs = wk.frame
            if not full:
                order_frames += 1
                why = order_check(ev, H, RL[tag], wtop, g.w("bz_ccol"), dc)
                if why:
                    order_bad += 1
                    if order_bad <= 3:
                        fails.append("%s frame %d: the column and the boxes not in RASTER ORDER (142.11.10.3): "
                                     "%s; events %s" % (leg, fr, why, ev))
            ngate = 0
        if want:
            n, box = diff(g.decode(st[0]), ref.picture(st[1], st[2], lk, view))
            checks += 1
            for f in getattr(wk, "feats", ()) if mill else ():
                feat[f] = feat.get(f, 0) + 1
            if "wrapbox" in getattr(wk, "feats", ()) and not mill:
                feat["wrapbox"] = feat.get("wrapbox", 0) + 1
            if wk.full:
                full_checked += 1
            elif wk.dk in done:
                done[wk.dk] += 1
            if wk.laid:
                laid_checked += 1
                _, hid = ref.foot(lk)
                if hid:
                    hid_checked += 1
                    hid_px += hid
            if trial and wk.shd:
                shd_checked += 1
            if trial and wk.three:
                b3_checked += 1
            if trial and wk.shdin:
                shdin_checked += 1
            if n:
                fails.append("%s frame %d (%+d,%+d)%s%s%s at bz_presented, card != oracle: S %d R0 %d c0 %d ball "
                             "%d,%d (s_b %d z_b %d air %d, sprite %s, shadow %s): %d px, lines %d-%d, x %d-%d" % (
                                 leg, fr, wk.dk[0], wk.dk[1], " FULL" if wk.full else "",
                                 " LAID" if wk.laid else "",
                                 " [%s]" % "+".join(getattr(wk, "feats", ())) if getattr(wk, "feats", ()) else "",
                                 *st, lk.sb, lk.zb, lk.air, lk.spr, lk.spy, n, *box))
            elif controls is None and wk.dk[0] and wk.dk[1] and not wk.full:
                ref.view = view
                try:
                    controls = negative_controls(g, ref, st, lk)
                finally:
                    ref.view = None
            want = False
        wk.feats = () if not mill else wk.feats
        prev = (st, lk, view)
        if fr >= 1199 or len(fails) >= 4:
            break
        if stop and ((full_checked and laid_checked >= LAY_EACH) if stop == "laid" else
                     bench_done(tag, trial, mill, done, full_checked, laid_checked, controls, shd_checked,
                                b3_checked, shdin_checked, order_frames, feat, exits)
                     or (goal is not None and g.d("bz_nstep") + 2 >= goal)):
            nend = bench_end(g)                 # (its results, bz_rcopy, after this frame or three more)
            print("%s %s: the leg STOPS at frame %d (%s), its run ends at %d" % (
                tag, leg, fr, "every check it owes made" if not (goal and g.d("bz_nstep") + 2 >= goal)
                else "two steps short of the goal", nend), flush=True)
            break
    late = None
    if not fails:
        la = g.a(LATE_AT[0]) + LATE_AT[1]       # (a stopped run's last frames: their late boxes counted too)
        m.bp_exec(la)
        while True:
            m.run()
            if m.wait_stop(guest=5) != "breakpoint":
                break
            lates.append(late_hit(g, m.regs()))
    m.bp_exec()
    m.run()
    if not fails:
        M.until(m, lambda _: g.b("bz_fs") == 0, "the benchmark ends", guest=120)
        assert g.b("bz_res") == 1, "the benchmark left no results"
        late = g.w("bz_rlate")
        if not trial and stop != "laid":        # (the BENCH leg's - SPEC.md 142.11.10.3, 142.9 item 6)
            fails += late_verdict(late, lates)
        dropped(g, "the %s benchmark" % leg)
    print("%s %s benchmark to frame %d: %d frames checked at bz_presented and %d at bz_tf (the old window "
          "intact at the latch); the full write %d" % (tag, leg, fr, checks, tfchecks, full_checked), flush=True)
    print("%s %s occluders: %d checked frames where the oracle hides part of the ball behind a record (%d of "
          "them still at bz_presented, %d ball px); frames whose compose laid one ([bz_nlay] moved) %d; records "
          "laid over the run %s, frames the pass ran %s" % (
              tag, leg, laid_checked, hid_checked, hid_px, glaid, g.w("bz_rnlay") if late is not None else "-",
              g.w("bz_rnocf") if late is not None else "-"), flush=True)
    print("%s %s boxes a frame %s; late boxes (bz_rlate) %s; frames with a 3- or 4-word box across the ring's end "
          "(wrapbox) %d, checked %d%s" % (
              tag, leg, ", ".join("%d: %d" % kv for kv in sorted(nbox_seen.items())), late, wraps,
              feat.get("wrapbox", 0),
              "; the tallest box %d lines, the tallest platform box %d (at most %d, %d)" % (
                  tallest[0], tallest[1], BZ_BOXL, PBOX_MAX) if mill else ""), flush=True)
    if mill:
        print("%s MILL: frames checked (of frames seen) with each feature: %s" % (
            tag, ", ".join("%s %d/%d" % (f, feat[f], seen[f]) for f in MILL_FEATS)), flush=True)
        print("%s MILL: tube exits %s; the column and boxes in raster order on %d of %d frames that are not a full "
              "write; the pass's walk entered at most %d times a frame" % (
                  tag, ", ".join("frame %d at %d,%d %s" % (e[0], e[1], e[2], "inside" if e[3] else "OUTSIDE")
                                 for e in exits) or "none", order_frames - order_bad, order_frames, walk_max),
              flush=True)
    if trial:
        print("%s TRIAL: the ball poked across the window for a frame of three boxes on frames %s" % (
            tag, ", ".join("%d (%+d,%+d px)" % t for t in tpokes) or "none"), flush=True)
        print("%s TRIAL: %d checked frames with the shadow in a box of its own, %d with it inside the ball's box, "
              "%d with three boxes or more; the column and boxes in raster order on %d of %d frames that are not a "
              "full write; the pass's walk entered at most %d times a frame" % (
                  tag, shd_checked, shdin_checked, b3_checked, order_frames - order_bad, order_frames, walk_max),
              flush=True)
    else:
        print("%s directions checked (dr,dc): %s" % (
            tag, "  ".join("%+d%+d x%d" % (d[0], d[1], done[d]) for d in DIRS)), flush=True)
    if controls:
        print("%s negative controls: %s" % (tag, controls), flush=True)
    return {"fails": fails, "done": done, "full": full_checked, "controls": controls, "checks": checks,
            "hid": hid_checked, "shd": shd_checked, "b3": b3_checked, "orders": order_frames,
            "shdin": shdin_checked, "feat": feat, "seen": seen, "exits": exits, "wraps": wraps,
            "wrapck": feat.get("wrapbox", 0)}


def bench_done(tag, trial, mill, done, full, laid, controls, shd, b3, shdin, orders, feat, exits):
    """has a STOPPING benchmark (bench(stop=True)) checked every frame its verdict needs?  BENCH's (no TRIAL or
    MILL): every direction FIRST_EACH times, the full write, LAY_EACH frames laying a record, the negative
    controls; TRIAL's: SHD_EACH own-box shadows, B3_EACH three-box frames, SHD_EACH shadows inside, an order
    checked; MILL's: FEAT_EACH of every required feature (the LOW scenario's and the card's optional ones
    are the MILL play's) and the route's three tube exits"""
    if not (trial or mill):
        return all(done[d] >= FIRST_EACH for d in DIRS) and full and laid >= LAY_EACH and controls is not None
    ok = True
    if trial:
        ok = ok and shd >= SHD_EACH and b3 >= B3_EACH and shdin >= SHD_EACH and orders > 0
    if mill:
        need = [f for f in MILL_FEATS if f not in LOW_FEATS and f not in FEAT_OPTIONAL[tag]]
        ok = ok and all(feat.get(f, 0) >= FEAT_EACH for f in need) and len(exits) >= 3
    return ok


def order_check(ev, H, rl, wtop, ccol, dc):
    """SPEC.md 142.11.10.3 on one frame's writes, EV in time order: ('col', AX,
    first row, rows) and ('box', index, y0, h, x0, w).  -> None, or what is wrong."""
    cols = [e for e in ev if e[0] == "col"]
    bxs = [e for e in ev if e[0] == "box"]
    ys = [b[2] for b in bxs]
    if ys != sorted(ys):
        return "the boxes written at first lines %s, not in their order" % ys
    if [b[1] for b in bxs] != list(range(len(bxs))):
        return "the boxes written as %s, not 0, 1, ... in turn" % [b[1] for b in bxs]
    if not dc:
        return "a column written on a frame with none entering" if cols else None
    nxt = 0
    for c in cols:
        if c[1] != ccol:
            return "a column call for word column %d, the entering column is %d" % (c[1], ccol)
        if c[2] != nxt:
            return "the column's rows from %d where %d were done (not top first)" % (c[2], nxt)
        nxt += c[3]
    if nxt != H:
        return "the column's rows written %d of %d" % (nxt, H)
    whole = not bxs or any(0 <= ((ccol - b[4]) & 0xFFFF) < b[5] for b in bxs)
    exp, last = [], 0
    for j, b in enumerate(bxs):
        y0w = b[2] - wtop
        if whole:
            e = H
        elif j == 0 and y0w // rl == 0:
            e = (y0w + b[3] - 1) // rl + 1
        else:
            e = y0w // rl
        e = min(max(e, last), H)
        last = e
        exp.append(e)
    got, n = [], 0
    for e in ev:
        if e[0] == "col":
            n += e[3]
        else:
            got.append(n)
    if got != exp:
        return "the column rows written before each box %s, raster order says %s%s" % (
            got, exp, " (a box holds a column cell: the whole column first)" if whole else "")
    return None


LATE_AT = ("bz_wbox.out", -4)              # bz_wbox's `inc word [bz_late]` (4 bytes, FF 06): a box counted late
LATE_NAME = "%s+%d" % LATE_AT


def late_hit(g, r):
    """at LATE_AT (bz_wbox's count of a late box, SI the box, DI twice its index): -> (frame, box index,
    boxes this frame, (x0, window line, words, lines))"""
    x0, y0, w, h = struct.unpack("<HhHH", g.m.read(g.base + r["si"], 8))
    return (g.w("bz_frames") + 1, r["di"] // 2, g.w("bz_nbox"), (x0, y0 - g.w("bz_wtop"), w, h))


def late_verdict(late, lates):
    """the benchmark's late boxes against SPEC.md 142.11.10.3 and 142.9 item 6: the FIRST box (the one at
    window row 0 when there is one, whose column rows went first) is never late; a LATER box of a multi-box
    frame is the documented exception, counted and finished, and REPORTED here (a test course's props make
    multi-box frames - TMIL's lift box above the ball's - where BENCH made none).  bz_rlate must be exactly
    the boxes seen counted at bz_wbox (so a count from anywhere else, the `late` red's, still fails)
    -> fails"""
    out = []
    if late != len(lates):
        out.append("bz_rlate = %d, but %d box(es) were counted late at bz_wbox: the count is not the boxes' "
                   "(SPEC.md 142.11.10.3)" % (late, len(lates)))
    for fr, i, n, (x0, wl, w, h) in lates:
        if i == 0 or n < 2:
            out.append("bz_rlate: frame %d's FIRST box (of %d; word %d, window lines %d-%d) was not ahead of the "
                       "beam (SPEC.md 142.9 item 6)" % (fr, n, x0, wl, wl + h - 1))
        else:
            print("  late box (REPORTED, SPEC.md 142.11.10.3's counted exception): frame %d, box %d of %d, word "
                  "%d, %d words, window lines %d-%d" % (fr, i, n, x0, w, wl, wl + h - 1), flush=True)
    return out


def negative_controls(g, ref, st, lk):
    """The same decode must FAIL at S + 1, and after a poked wrong camera."""
    S, R0, c0, px, py = st
    n1, _ = diff(g.decode((S + 1) % 4096), ref.picture(R0, c0, lk))
    assert n1 > 1000, "decode at S + 1 matches too (%d px differ): the check cannot fail" % n1
    out = ["S+1 differs in %d px" % n1]
    for name, v in (("bz_c0", c0 + 1), ("bz_R0", R0 + 1)):
        g.put(name, v)
        try:
            st2 = g.state()
            n2, _ = diff(g.decode(g.w("bz_S")), ref.picture(st2[1], st2[2], lk))
        finally:
            g.put(name, c0 if name == "bz_c0" else R0)
        assert n2 > 1000, "a poked %s still matches (%d px differ): the check cannot fail" % (name, n2)
        out.append("%s+1 poked differs in %d px" % (name, n2))
    assert g.state() == st, "the poked camera was not put back"
    return ", ".join(out)


# ---- MILL (SPEC.md 142.12.13.2): the props on the glass ----------------------
# the frames the MILL leg must check, at least one of each (FEAT_EACH at most):
# a wheel commit AHEAD of the beam and one BEHIND it, a LEAD, the contact group
# a rotor and a post, a deferred contact lane, the platform's box and its
# clipped box, a lane entering in a row and in a column, a transit - and in the
# poked play (mill_play) the slab's layer in a RIDING ball's box and the slab
# OVER a ball under it
MILL_FEATS = ("ahead", "behind", "lead", "crotor", "cpost", "defer", "pbox", "pclip", "enter_row", "enter_col",
              "transit", "wrapcommit")
PLAY_FEATS = ("ride", "pover", "ridebox", "pwait")     # (wave 3b's: the RIDE BOX, the slab's WAITED box)
LOW_FEATS = ("ahead", "behind", "lead")     # the play's LOW scenario's: they count for the MILL leg's
FEAT_EACH = 3
# the LEAD on the Hercules: a wheel reckoned from a wait that SAW the rise
# reaches every window line there, so a lead follows only a wait that found
# the sync already high (SPEC.md 142.12.5.3) - reported on that card, required
# on the CGA
# and a lane entering in a COLUMN on the Hercules: its 45-word window holds every MILL lane's columns
# whatever c0 (cmax 19, the lanes in columns 21 - 35), so no column ever brings one in there (the final
# pass) - reported on that card
# and a wheel commit whose columns cross the ring's end (`wrapcommit`, the pass's row-at-a-time path,
# SPEC.md 142.13.5.1): card offsets are absolute, so it is a property of the lane - MILL's post 4 crosses
# on the Hercules (card rows 88 - 93 at word 23), no MILL lane on the CGA - required on the Hercules,
# reported on the CGA
FEAT_OPTIONAL = {"herc": ("lead", "enter_col"), "cga": ("wrapcommit",)}

# THE LOW SCENARIO (the final pass): MILL's route keeps its lanes high in the window and its frames
# heavy, so a wheel commit AHEAD of the beam (and on the CGA the LEAD) never happens on the benchmark.
# A POST is put at window lines LOW_F - LOW_F + 23 by a centred full write round a ball HELD above it
# (poked to the one point at every bz_t0), and after LOW_SETTLE frames, every LOW_CYCLE frames its lit
# frames are poked (bz_lhold 1: display state, physics untouched): it LIGHTS as the frame's must-draw
# lane, and goes dark the frame after, a WHEEL candidate low in the window.  That frame starts late (the
# lit box's write): on the CGA the beam keeps the lane from the wait and the wheel marks it for the
# frame's LEAD; on the Hercules the wait reaches it BEHIND the beam (SPEC.md 142.12.5.3).  Every other
# cycle that frame is made late with bz_hold (LOW_HOLD x 256 PIT counts) past the wheel's room: it skips,
# and the next, LIGHT frame commits the lane AHEAD of the beam (the final pass's traces)
LOW_F = 160
LOW_SETTLE = 10                     # the full write and a few held frames before the cycles
LOW_CYCLE = 6
LOW_CYCLES = 6
LOW_HOLD = {"cga": 16, "herc": 24}  # x 256 PIT counts: the held dark frame past the wheel's room (skipped)
# ...and on the CGA (the MILL play's LOW, not bonanzawheel's LOW leg) the DARK cycles' own lateness, one hold
# a dark cycle, and as many cycles again as LOW_CYCLES: the lit box's write alone made the dark frame late
# enough for the LEAD once (3 of 3 dark cycles in wave 8R's round 2), but as the guest got faster that fell to
# 1 and then 0 on 7a644820e (an AHEAD commit instead), and the frame's phase against the rise moves run to run
# (the play's start is not pinned to it) - so the frame is made late on purpose, as the held cycles and
# bonanzawheel's BEAM sweep make theirs.  Measured on 7a644820e, LEADs of three dark cycles: hold 0 -> 0 and
# 1, 2 - 6 -> 2, 8 -> 2, 10 -> 3, 8/10/12 -> 3 and 1, 12 and 14 -> 0 (past the room: skipped, 16 always).
# The Hercules' dark frames as they were (its LEAD is reported, its BEHIND comes from them)
LOW_DARK = {"cga": (8, 10, 9, 10, 8, 11), "herc": None}
# (wave 6's final pass: the held ball RESTS on a level floor, rest_in_window - held 186 px over its floor it
# put the GROUND line, the camera's since 142.16.7, off the window, GLIDE panned 44 rows and no wheel commit
# came; grounded, the camera's line is the ball's own as in wave 2)


# a CROSSING post's window line may stand off LOW_F by up to LOW_NEAR px (nearest first) where none fits at
# LOW_F itself: the Hercules' post 4 has no level floor in the rest band (window lines 70 - 112) with the post
# at line 160 - so since the rest_in_window hold (wave 6's final pass) the LOW scenario had fallen to post 6,
# which crosses nothing, and the `wrapcommit` the plan below orders first came only from the MILL benchmark's
# one commit of post 4 a run or none - none since 7a644820e's pacing (SPEC.md 142.13.5.1).  Post 4 rests at
# line 144.  bonanzawheel's LOW leg keeps LOW_F alone (near 0)
LOW_NEAR = {"cga": 0, "herc": 24}


def low_plan(g, crs, near=0):
    """-> (the post's lane, R0, c0, the ball's contact point, the resting
    point) for THE LOW SCENARIO, or None; low_plan.line the post's window
    line (LOW_F, or for a post crossing the ring's end within NEAR px of it)"""
    tag = g.tag
    lsh, rl = (1 if tag == "cga" else 2), RL[tag]
    Wc, rmax, cmax = g.w("bz_W"), g.w("bz_rmax"), g.w("bz_cmax")
    grid = BB.Grid(crs.cga, crs.wcga)
    rects = lane_rects(crs)
    # a post whose columns cross the ring's end first (the Hercules' post 4, MILL's only one on either
    # card): every LOW commit of it is then a `wrapcommit` (bz_wprect's row-at-a-time path, the
    # `wrapmask` red's) - the MILL benchmark's own commits of it are one a run or none (the final pass)
    herc = tag == "herc"

    def crosses(i):
        q = lane_cells(rects[i], lsh)
        return BB.ring_cross(q[0], q[1], q[2], q[3], herc)
    cands = []
    for i in sorted(rects, key=lambda j: (not crosses(j), j)):
        if crs.part["props"][i]["kind"] != BB.PK_BUMPER:
            continue
        lines = sorted(range(LOW_F - near, LOW_F + near + 1, rl), key=lambda f: (abs(f - LOW_F), f)) \
            if crosses(i) else [LOW_F]
        cands += [(i, f) for f in lines]
    for i, line in cands:
        col, brow, w = rects[i][:3]
        top = 8 * brow - line
        top -= top % rl
        R0 = top >> lsh
        if not 0 <= R0 <= rmax:
            continue
        for c0 in sorted(range(1, cmax + 1), key=lambda c: abs(c - (col - Wc // 2 + 6))):
            if not (c0 + 1 <= col and col + w <= c0 + Wc - 1):
                continue
            left, pt = 8 * c0, None
            for dy in range(rl):
                for dx in range(8):
                    pt = pt or probe_ground(crs, left + 4 * Wc - 8 + dx, top + 92 + dy, grid, 1, clear=16,
                                            flags=BB.FL_OCC | BB.FL_OCCG)
            # ...and from the frame after it, HELD resting in the window's band and dead zone (wave 6's
            # final pass: an airborne ball's camera line is the GROUND line, SPEC.md 142.16.7, and the old
            # hold 186 px over its floor panned GLIDE 44 rows; grounded, it moves no camera)
            rest = pt and rest_in_window(crs, grid, top, left, Wc, range(70, 112), flags=BB.FL_OCC | BB.FL_OCCG)
            if pt and rest:
                low_plan.line = line
                return i, R0, c0, pt, rest
    return None


low_plan.line = LOW_F


def low_poke(g, plan, k, dark=None):
    """THE LOW SCENARIO's pokes at its K-th bz_t0 (0 the first): -> 'lit', 'dark', 'held' or None.
    DARK: the dark (not held) cycles' own [bz_hold], one a dark cycle (LOW_DARK) - 2 x len(DARK) cycles
    then, not LOW_CYCLES - or None"""
    lane, _, _, pt, rest = plan
    if k == 0:                                  # the centred full write's point (airborne: the cut centres
        poke_ball(g, pt[0], pt[1], pt[2], 0, 0, 0, air=1)       # the window on the BALL)...
        g.putb("bz_first", 1)
        return None
    poke_ball(g, rest[0], rest[1], rest[2], 0, 0, 0, air=0, same_cell=k > 1)  # ...then HELD at rest every
    if k < LOW_SETTLE:                                                        # frame: MILL's ground near the
        return None                                                           # green slopes, and a rolling
                                                                              # ball scrolls the window
    j, r = divmod(k - LOW_SETTLE, LOW_CYCLE)
    if j >= (2 * len(dark) if dark else LOW_CYCLES):
        return None
    if r == 0:
        g.m.write(g.a("bz_lhold") + lane, bytes([1]))
        mark(g, lane)
        return "lit"
    if r == 1:
        if j % 2:
            g.putb("bz_hold", LOW_HOLD[g.tag])
            return "held"
        if dark and dark[j // 2]:
            g.putb("bz_hold", dark[j // 2])
        return "dark"
    return None


LOW_FRAMES = LOW_SETTLE + LOW_CYCLE * LOW_CYCLES + 2


def low_frames(dark=None):
    """the LOW scenario's frames with DARK's cycles (low_poke)"""
    return LOW_SETTLE + LOW_CYCLE * (2 * len(dark) if dark else LOW_CYCLES) + 2


def commit_kind(g, r):
    """at bz_wcommit's entry (REGS R): which way this commit reaches the glass,
    from where it RETURNS - pass 1 of bz_wheel (AHEAD of the beam), pass 2
    (BEHIND it) or bz_lead (the LEAD) - and its lane (AL).  -> (kind, lane)"""
    ret = struct.unpack("<H", g.m.read(((r["ss"] << 4) + r["sp"]) & 0xFFFFF, 2))[0]
    s = g.sym
    if s["bz_wheel"] < ret <= s["bz_wheel.p2"]:
        kind = "ahead"
    elif s["bz_wheel.p2"] < ret <= s["bz_wheel.out"]:
        kind = "behind"
    elif s["bz_lead"] < ret <= s["bz_lead.no"]:
        kind = "lead"
    else:
        kind = "other@%04X" % ret
    return kind, r["ax"] & 0xFF


def commit_wraps(g):
    """at bz_wcommit's entry: does a column of the loaded commit's rectangles
    (bz_lra, bz_lrb: card rows r0 r1, words x0 x1) cross the ring's end -
    bz_wprect's `.slow` path (SPEC.md 142.13.5.1), bbcourse.ring_cross's test"""
    herc = g.tag == "herc"
    for name in ("bz_lra", "bz_lrb"):
        r0, r1, x0, x1 = struct.unpack("<4H", g.m.read(g.a(name), 8))
        if r1 > r0 and x1 > x0 and BB.ring_cross(r0, r1, x0, x1, herc):
            return True
    return False


def lane_cells(rect, lsh):
    """a lane's (first card row, end card row, first word column, end column)"""
    col, brow, w, h = rect[:4]
    return (8 * brow) >> lsh, (8 * (brow + h)) >> lsh, col, col + w


def entering(g):
    """this frame's entering strips, at bz_tf (the new window in bz_R0n, bz_c0n):
    -> ((rows r0, r1), (the column, or None)) - rows [R0n + H - dr, R0n + H)
    moving down, [R0n, R0n - dr) up; the column the new window's right or left"""
    dr, dc, R0n, c0n, H, Wc = (g.s("bz_dr"), g.s("bz_dc"), g.w("bz_R0n"), g.w("bz_c0n"), g.w("bz_H"),
                               g.w("bz_W"))
    rows = (R0n + H - dr, R0n + H) if dr > 0 else (R0n, R0n - dr) if dr < 0 else None
    col = (c0n + Wc - 1) if dc > 0 else c0n if dc < 0 else None
    return rows, col, (R0n, c0n, H, Wc)


def wnear_lanes(g, crs, commits):
    """at bz_tf: the lanes a WHEEL commit of this frame (ahead of the beam or
    behind it - not the LEAD's, after the flip) wrote over the ball's or the
    shadow's OLD footprint where it is in the shown window and the new one -
    the ball still on the glass there until its box restores it.  Never one
    in a right build: such a lane is a contact candidate, and the wheel's box
    filter drops every lane meeting a box (SPEC.md 142.12.4.2, 142.12.13.2).
    A full write's frame has no old footprint on the glass to erase."""
    if not commits or not g.b("bz_oldv") or g.b("bz_full"):
        return []
    olds = [struct.unpack("<4H", g.m.read(g.a("bz_ofx0"), 8))]
    if g.b("bz_sov"):
        olds.append(struct.unpack("<4H", g.m.read(g.a("bz_sox0"), 8)))
    lsh = 1 if g.tag == "cga" else 2
    H, Wc = g.w("bz_H"), g.w("bz_W")
    wins = [(g.w(r), g.w(c)) for r, c in (("bz_R0", "bz_c0"), ("bz_R0n", "bz_c0n"))]
    rects = lane_rects(crs)
    out = []
    for kind, lane in commits:
        if kind not in ("ahead", "behind") or lane not in rects or lane in out:
            continue
        col, brow, w, h = rects[lane][:4]
        for x0, x1, y0, y1 in olds:
            a0, a1 = max(col, x0), min(col + w - 1, x1)           # words
            l0, l1 = max(8 * brow, y0), min(8 * (brow + h) - 1, y1)   # lines
            for R0, c0 in wins:                                     # ...inside both windows
                a0, a1 = max(a0, c0), min(a1, c0 + Wc - 1)
                l0, l1 = max(l0, R0 << lsh), min(l1, ((R0 + H) << lsh) - 1)
            if a0 <= a1 and l0 <= l1:
                out.append(lane)
                break
    return out


def wnear_check(g, crs, commits, where):
    """THE RULE ITSELF at bz_tf (wnear_lanes): -> failures"""
    return ["%s at bz_tf: the wheel committed lane %d over the ball's or the shadow's OLD footprint, still on "
            "the glass (a contact candidate is never the wheel's: SPEC.md 142.12.4.2)" % (where, lane)
            for lane in wnear_lanes(g, crs, commits)]


def mill_feats(g, ref, commits, ndef0, dk, npwt0=0):
    """at bz_tf: the features of SPEC.md 142.12.13.2's MILL leg this frame has
    (a DEFERRED contact lane: bz_ndef moved by more than the slab's waits, which
    it counts too since wave 3b, 142.13.4.3)"""
    out = set(c[0] for c in commits if c[0] in ("ahead", "behind"))
    ct = g.b("bz_ctype")
    if ct == 1:
        kind = ref.c.part["props"][g.b("bz_cln")]["kind"]
        out.add("crotor" if kind == BB.PK_WINDMILL else "cpost")
    elif ct == 2:
        out.add("pbox")
    elif ct == 3:
        out.add("pclip")
    if (g.w("bz_ndef") - ndef0) & 0xFFFF > ((g.w("bz_npwt") - npwt0) & 0xFFFF if "bz_npwt" in g.sym else 0):
        out.add("defer")
    # a wheel commit meeting the ball's or the shadow's OLD footprint, still on the
    # glass at bz_tf: never one in a right build (such a lane is a contact candidate,
    # SPEC.md 142.12.4.2), and the frame the `contact` red erases the ball on - so
    # every such frame is checked, not FEAT_EACH of them (and wnear_check FAILS it)
    if wnear_lanes(g, ref.c, commits):
        out.add("wnear")
    if dk != (0, 0) and not g.b("bz_full"):
        rows, col, (R0n, c0n, H, Wc) = entering(g)
        lsh = 1 if g.tag == "cga" else 2
        for rect in lane_rects(ref.c).values():
            q0, q1, a0, a1 = lane_cells(rect, lsh)
            if rows and q0 < rows[1] and rows[0] < q1 and a0 < c0n + Wc and c0n < a1:
                out.add("enter_row")
            if col is not None and a0 <= col < a1 and q0 < R0n + H and R0n < q1:
                out.add("enter_col")
    return tuple(sorted(out))


def plat_rec(crs):
    return next((r for r in crs.part["props"] if r["kind"] == BB.PK_PLATFORM), None)


# ---- wave 3b (SPEC.md 142.13.12): the box sizes, the ring's end, the map's words --------
BZ_BOXW, BZ_BOXL, PBOX_MAX = 4, 32, 30   # bzvideo.inc; the platform's box: 18 + 2 x 6 lines (142.13.4.3)
# bonanza.asm's BZC_MAP and BZC_ROWB, read out of the source (BZC2 moved the map from +32 to +48, SPEC.md
# 142.15.4.1: a constant here would have read the header's new fields as map words)
HDR_MAP, HDR_ROWB = (int(re.search(r"^%s\s+equ\s+(\d+)" % n_, open(os.path.join(
    ROOT, "apps", "bonanza", "bonanza.asm")).read(), re.M).group(1)) for n_ in ("BZC_MAP", "BZC_ROWB"))


def box_point(g):
    """bz_ts + 9: the instruction after `call bz_mkboxes` - the frame's boxes
    laid out, none composed (the frame's first bz_boxc is the next call)"""
    a = g.a("bz_ts")
    code = g.m.read(a, 12)
    tgt = (g.sym["bz_ts"] + 9 + struct.unpack_from("<h", code, 7)[0]) & 0xFFFF
    assert code[0] == 0xBB and code[3] == 0xE8 and code[6] == 0xE8 and tgt == g.sym["bz_mkboxes"], \
        "bz_ts is not MOV BX, CALL bz_mark, CALL bz_mkboxes: the box check's point moved (%s)" % code.hex()
    return ("bz_ts", 9)


def box_check(g, where):
    """at box_point: every box at most BZ_BOXW words x BZ_BOXL lines, and every
    PLATFORM box (group 2 at the slab's first word, the frame's contact the
    platform's or the lift's rect beside a post) at most PBOX_MAX lines (SPEC.md
    142.13.12).  A box past BZ_BOXL would overrun its buffer, so a failing frame
    has its boxes TAKEN AWAY ([bz_nbox] 0) before any compose: the harness keeps
    the guest's memory whole so the row can end and report.  -> (failures, the
    tallest box, the tallest platform box)"""
    bxs = g.boxes()
    plat = g.sym.get("bz_pidx") is not None and g.b("bz_pidx") != 0xFF
    pw = (g.w("bz_pox") >> 3) if plat else None
    ct, c2 = g.b("bz_ctype"), g.w("bz_cgr2")
    bad, tall, ptall = [], 0, 0
    for (x0, y0, w, h, grp) in bxs:
        tall = max(tall, h)
        isp = plat and grp == 2 and x0 == pw and (ct == 2 or c2)
        if isp:
            ptall = max(ptall, h)
        if w > BZ_BOXW or h > BZ_BOXL or (isp and h > PBOX_MAX):
            bad.append("%s: the box-size check at the frame's first bz_boxc: a %sbox of %d words x %d lines at line "
                       "%d (at most %d x %d, a platform box %d lines: SPEC.md 142.13.12)" % (
                           where, "PLATFORM " if isp else "", w, h, y0, BZ_BOXW, BZ_BOXL, PBOX_MAX))
    # the platform's rect itself, before bz_addbox clips it: bz_crect when the contact group is the slab's
    # box (bz_ctype 2), bz_crect2 when it is the lift's rect beside a lighting post (bz_pflag bit 2) - a
    # box clipped at the window's left edge, or merged into the post's rect, is not found by its x0 above
    for name, on in (("bz_crect", ct == 2), ("bz_crect2", plat and bool(g.b("bz_pflag") & 4))):
        if not on:
            continue
        _, _, ya, yb = struct.unpack("<4h", g.m.read(g.a(name), 8))
        ph = yb - ya + 1
        ptall = max(ptall, ph)
        if ph > PBOX_MAX:
            bad.append("%s: the box-size check at the frame's first bz_boxc: the PLATFORM's rect %s is %d lines "
                       "(lines %d - %d), past %d (SPEC.md 142.13.4.3: one wait, never two running)" % (
                           where, name, ph, ya, yb, PBOX_MAX))
    if bad:
        g.put("bz_nbox", 0)
    return bad, tall, ptall


def wrap_boxes(g, st, bxs):
    """the frame's boxes the BLOCKS write across the ring's end (SPEC.md
    142.13.4.4): no band (bz_boxw's own gate), 2 to 4 words, a card row after
    the run's first (the box's first row, whole or entered mid-row: the gate
    tested it) and up to its last WHOLE row, whose offset - counted on from the
    first row's, unmasked, as the blocks' DI is - crosses 2000h or lies past it:
    the row the block tail sends to .fx and the gate (`fastwrap` removes that
    test).  ST: (S, R0, c0, ...) of the window the boxes were written to.
    -> [(x0, y0, w, h, the crossing row's offset)]"""
    tag = g.tag
    rl, rb = RL[tag], RB[tag]
    S, R0, c0 = st[:3]
    top = R0 * rl
    out = []
    raw = g.m.read(g.a("bz_boxes"), 4 * BZ_BOXD)
    for i, (x0, y0, w, h, grp) in enumerate(bxs):
        if w not in (2, 3, 4) or x0 < c0:
            continue
        if struct.unpack_from("<H", raw, i * BZ_BOXD + 10)[0]:
            continue                # a BANDED box: bz_boxw's per-line loop, never the blocks (fastwrap's)
        first = (y0 - top) // rl                       # the run's first card row (the gate's)
        last = (y0 + h - top) // rl - 1                # the last whole one
        d0 = (first * rb + 2 * S + 2 * (x0 - c0)) & 0x1FFF
        if d0 + 2 * w > 0x2000:
            continue                # the first row crosses: the gate's, and the rows after it start low
        for r in range(first + 1, last + 1):
            dx = d0 + (r - first) * rb
            if dx + 2 * w > 0x2000:
                out.append((x0, y0, w, h, dx & 0x1FFF))
                break
    return out


def map_check(g, crs, lanes):
    """ORACLE CHECK 5 (SPEC.md 142.13.11): each of LANES' map words in the course
    part (bz_cseg, BZC_MAP, a row BZC_ROWB) are its DRAWN pose's ([bz_ldrw]),
    read after its commit - a store that never reached the map (the pass's,
    `mapskip`) is seen here.  -> [what is wrong]"""
    if "bz_ldrw" not in g.sym or not lanes:
        return []
    cs = g.w("bz_cseg") << 4
    rowb = struct.unpack("<H", g.m.read(cs + HDR_ROWB, 2))[0]
    rects = lane_rects(crs)
    recs = {r["i"]: r for r in crs.part["props"]}
    drawn = g.lanes()
    out = []
    for i in sorted(set(lanes)):
        if i not in rects or i not in drawn:
            continue
        col, brow, w, h, poses = rects[i]
        q = drawn[i]
        if q >= poses:
            continue
        sz = 2 * w * h
        pm = g.m.read(cs + recs[i]["lane"]["off"] + q * sz, sz)
        mp = b"".join(g.m.read(cs + HDR_MAP + (brow + r) * rowb + 2 * col, 2 * w) for r in range(h))
        if pm != mp:
            bad = [k // 2 for k in range(0, sz, 2) if pm[k:k + 2] != mp[k:k + 2]]
            out.append("oracle check 5: lane %d's map words are not its DRAWN pose %d's (%d of %d words differ, "
                       "the first at block row %d word %d): a commit's map store never reached the course part"
                       % (i, q, len(bad), w * h, brow + bad[0] // w, col + bad[0] % w))
    return out


def slab_ball(g, P, n, z_off, air, onp):
    """the ball poked at the LIFT's shaft's centre with the slab as it stands
    at step N: on it (z_off 0, grounded, carried: onp) or under it (z_off < 0,
    airborne in the shaft, not carried) - bz_onp and bz_ps's bit 2 with it"""
    gx = (16 * P["at"][0] + 8) << 8
    gy = (16 * P["at"][1] + 8) << 8
    gz = (P["hP"] << 8) + BB.plat_pos(P, n & 0xFFFF) + (z_off << 8)
    poke_ball(g, gx, gy, gz, 0, 0, 0, air=air, ztop=gz >> 8)
    g.putb("bz_onp", P["i"] + 1 if onp else 0)
    ps = g.b("bz_ps")
    g.putb("bz_ps", (ps | 4) if onp else (ps & ~4))


RIDE_FRAMES = 150                   # a rise and its dock (P 256: 64 steps moving, 64 docked)
OVER_FRAMES = 12

# THE DEFER SCENE (SPEC.md 142.13.7 item 1): a post of the cluster made REALLY drawn lit and then due while
# the ball's every frame is two boxes - so its contact candidacy waits (bz_ndef) and its cells outside the
# boxes stay lit on the glass, as its map and bz_ldrw say.  At its K-th bz_t0 (cam_hold, the window centred
# on DF_Q1 by a full write): held at Q1 to DF_KICK, the KICK poked there (it lights as the must-draw), then
# from DF_KICK + 1 its lit frames poked to 0 (DUE) and the ball alternately at Q2, Q1 for DF_ALT frames -
# under BZ_WPRF (5) - then held at Q1 to DF_END (one box: it goes dark as the contact group)
DF_KICK, DF_ALT, DF_END = 5, 4, 12
# THE PWAIT SCENE (SPEC.md 142.13.12): the ball held airborne alternately at two points 48 px apart (every
# frame's ball group two boxes: a CROWDED frame, 142.13.4.3 (a)) while the lift RISES from its low dock,
# the window's bottom edge through the slab (cam_hold), for PW_FRAMES frames; on a frame after one that did
# not wait, the ball poked across the band's FOOT instead (the camera steps down a row, the entering row
# meeting the slab's drawn footprint on a waited frame: bz_ctype 3), PW_TRIES times at most; then held at one
# point PW_END frames (one box: the slab's is drawn - 18 + 2 x 6 lines at most)
PW_FRAMES = {"cga": 24, "herc": 21}
PW_END, PW_TRIES, PW_STEPS, PW_RUNS = 3, 8, 20, 4
PW_DX = 24                          # px either side of the window's centre


def defer_plan(g, crs):
    """-> (the post, Q1, Q2) for THE DEFER SCENE, or None: Q1 a point whose
    footprint meets the post's lane rectangle at a CORNER (some of its cells
    outside it) with the ball's centre clear of every post by 16 gu and over a
    floor by 16 px (no kick), Q2 the same 48 px across (its footprint clear of
    every lane)"""
    grid = BB.Grid(crs.cga, crs.wcga)
    rects = lane_rects(crs)
    recs = {r["i"]: r for r in crs.part["props"]}
    posts = [i for i in sorted(rects) if recs[i]["kind"] == BB.PK_BUMPER]

    def clear(gp):
        return all((gp[0] / 256.0 - recs[j]["cx"]) ** 2 + (gp[1] / 256.0 - recs[j]["cy"]) ** 2 >= 16 ** 2
                   for j in posts)

    def meets(px, py, i):
        col, brow, w, h = rects[i][:4]
        return px >> 3 <= col + w - 1 and col <= (px + BB.FOOT_W - 1) >> 3 and py <= 8 * (brow + h) - 1 and \
            8 * brow <= py + BB.FOOT_H - 1
    for i in posts:
        col, brow, w, h = rects[i][:4]
        for dy in range(-BB.FOOT_H + 4, 2, 2):          # its top-left corner: the footprint's foot over the
            for dx in range(-BB.FOOT_W + 4, 2, 2):      # lane's first lines and first word only
                px, py = 8 * col + dx, 8 * brow + dy
                if (px + BB.FOOT_W - 1) >> 3 != col or not meets(px, py, i):
                    continue
                q1 = probe_ground(crs, px, py, grid, 1, clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
                if not q1 or not clear(q1):
                    continue
                for ox in (-48, 48, -56, 56):
                    if any(meets(px + ox, py, j) for j in rects):
                        continue
                    q2 = probe_ground(crs, px + ox, py, grid, 1, clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
                    if q2 and clear(q2):
                        return i, q1, q2
    return None


def defer_poke(g, plan, k):
    """THE DEFER SCENE's pokes at its K-th bz_t0: -> 'kick', 'due', 'alt' or None"""
    lane, q1, q2 = plan
    if DF_KICK < k <= DF_KICK + DF_ALT:
        q = q2 if (k - DF_KICK) % 2 else q1
        poke_ball(g, q[0], q[1], q[2], 0, 0, 0, air=1)
    else:
        poke_ball(g, q1[0], q1[1], q1[2], 0, 0, 0, air=1, same_cell=k > 0)
    if k == 0:
        cam_hold(g)                             # the window HELD while the ball moves (the zeroed script)
        g.putb("bz_first", 1)                   # the next frame: a full write centred on Q1
        return None
    if k == DF_KICK:                            # the KICK (bz_pkick + 1, 142.13.14 item 10): drawn lit
        a = g.a("bz_pkick") + 2 * lane
        g.m.write(a, struct.pack("<H", (struct.unpack("<H", g.m.read(a, 2))[0] + 1) & 0xFFFF))
        mark(g, lane)
        return "kick"
    if k == DF_KICK + 1:                        # true dark, drawn lit: DUE, on a two-box frame
        g.m.write(g.a("bz_lhold") + lane, b"\0")
        mark(g, lane)
        return "due"
    return "alt" if DF_KICK < k <= DF_KICK + DF_ALT else None


def pwait_plan(g, crs, n_now):
    """-> (n0, R0, c0, the full write's point, P1, P2) for THE PWAIT SCENE, or
    None: n0 the step the lift next leaves its low dock (at least 12 on), R0 the
    window whose bottom edge is 8 lines above the slab's foot at its dock, c0
    the slab's columns centred; P1 and P2 PW_DX px either side of the centre,
    airborne over floors (the shadow's box apart)"""
    tag = g.tag
    P = plat_rec(crs)
    if P is None:
        return None
    lsh, rl = (1 if tag == "cga" else 2), RL[tag]
    Wc, H, rmax, cmax = g.w("bz_W"), g.w("bz_H"), g.w("bz_rmax"), g.w("bz_cmax")
    x0g, y0g = crs.part["grid"]["x0"], crs.part["grid"]["y0"]
    n0 = next(n for n in range(n_now + 12, n_now + 12 + 2 * (P["mask"] + 1))
              if BB.plat_pos(P, n) == BB.plat_pos(P, n - 1) and BB.plat_pos(P, n + 1) > BB.plat_pos(P, n))
    x_l, y_t = BB.slab_xy(P, BB.plat_pos(P, n0) >> 8, x0g, y0g)
    R0 = ((y_t + BB.PL_H - 8) >> lsh) - H
    c0 = max(0, min((x_l >> 3) + 2 - Wc // 2, cmax))
    if not (0 <= R0 <= rmax and c0 <= x_l >> 3 and (x_l >> 3) + 4 <= c0 + Wc):
        return None
    grid = BB.Grid(crs.cga, crs.wcga)
    top, left = R0 << lsh, 8 * c0
    cen = p1 = p2 = None
    for dy in range(rl):
        for dx in range(8):
            cen = cen or probe_ground(crs, left + 4 * Wc - 8 + dx, top + 92 + dy, grid, 1, clear=16,
                                      flags=BB.FL_OCC | BB.FL_OCCG)
    for dy in range(0, 8, 2):
        p1 = p1 or probe_ground(crs, left + 4 * Wc - 8 - PW_DX, top + 92 + dy, grid, 1, clear=16,
                                flags=BB.FL_OCC | BB.FL_OCCG)
        p2 = p2 or probe_ground(crs, left + 4 * Wc - 8 + PW_DX, top + 92 + dy, grid, 1, clear=16,
                                flags=BB.FL_OCC | BB.FL_OCCG)
    if not (cen and p1 and p2):
        return None
    return n0, R0, c0, cen, p1, p2


def lift_steps(P, n0, n1):
    """the steps in [n0, n1) on which the lift's rise changes"""
    return sum(1 for n in range(n0, n1) if BB.plat_pos(P, n + 1) != BB.plat_pos(P, n))


def mill_play(g, ref, crs_name="tmil"):
    """the MILL leg's POKED play (SPEC.md 142.12.13.2, 142.13.12): Enter on MILL
    ([bz_crs] poked at bz_launch), the ball poked onto the platform's slab at
    the first bz_t0 (the frame's centred full write puts the window round it)
    and left to RIDE with no key held - every riding frame whose ball box meets
    the slab checked (its layer in the ball's box), and every frame the ride
    merges the slab's box with the ball's (THE RIDE BOX: bz_ctype 2, no rect of
    its own) - then poked UNDER the slab, in its shaft, at each frame's bz_t0
    for OVER_FRAMES frames: the slab drawn OVER it ([bz_pov] 1), checked; then
    THE LOW SCENARIO; then THE DEFER SCENE and THE PWAIT SCENE (above).  The
    card equals the oracle at bz_tf and bz_presented on every checked frame,
    and every frame's boxes pass the box-size check at its first bz_boxc.
    CRS_NAME: the course (phase 3: TMIL's lift (18, 22), its posts and its
    ring's-end spots - every scene's plan is searched on the course given).
    -> (failures, {feature: frames checked})"""
    m, tag, crs = g.m, g.tag, ref.c
    P = plat_rec(crs)
    fails, cnt = [], {f: 0 for f in PLAY_FEATS + ("wrapcommit",)}
    if P is None:
        return ["%s has no platform" % crs_name.upper()], cnt
    m.bp_exec(g.a("bz_launch"))
    g.key("KeyF")
    assert m.wait_stop(60) == "breakpoint", "F did not reach bz_launch"
    g.putb("bz_crs", CRS_K[crs_name])
    g.putb("bz_hvoff", 0)
    wk = Walker(g, t0=True, extra=("bz_wcommit", box_point(g)))
    wk.arm()
    frames, prev, phase = 0, None, "ride"
    plan, commits = None, []
    for f in LOW_FEATS:
        cnt[f] = 0
    # the scenes' state: the phase's own bz_t0 count, its plans and what each saw
    sc = {"k": 0, "df": None, "pw": None, "pwj": 0, "pwend": 0, "pwn0": None, "pwn1": None, "tries": 0, "pwrun": 0,
          "strip": 0, "waits": 0, "dframes": 0, "tall": 0, "ptall": 0, "rideb": 0, "tfwait": False,
          "wfr": set()}
    low_end = RIDE_FRAMES + OVER_FRAMES + low_frames(LOW_DARK[tag])
    df_end = low_end + DF_END + 1
    nmax = df_end + 600 + 3 * (PW_FRAMES[tag] + PW_END + 40)                        # (the pwait scene waits for the lift's next rise: at most a
    tag_pw = PW_FRAMES[tag]                     # period, 256 steps)
    while frames < nmax and phase != "done":
        k = wk.next()
        if k == "bz_wcommit":
            commits.append(commit_kind(g, wk.r))
            sc["cwrap"] = sc.get("cwrap") or commit_wraps(g)
            continue
        if k == "bz_ts+9":
            bad, tl, ptl = box_check(g, "MILL play frame %d (%s)" % (frames + 1, phase))
            fails += bad
            sc["tall"], sc["ptall"] = max(sc["tall"], tl), max(sc["ptall"], ptl)
            if bad:
                phase = "done"                  # (the boxes taken away: end the play here)
            continue
        if k == "t0":
            n = g.d("bz_nstep")
            if frames == 0:
                slab_ball(g, P, n, 0, 0, True)
            elif phase == "ringend":
                a_, b_ = sc["re"]
                q = a_ if sc["k"] % 2 == 0 else b_
                poke_ball(g, q[0], q[1], q[2], 0, 0, 0, air=1, same_cell=sc["k"] > 0)
                if sc["k"] == 0:
                    g.putb("bz_first", 1)           # the next frame: a full write centred on it
                sc["k"] += 1
                if sc["k"] > RE_HOLD + 1:
                    phase, sc["k"] = "entercol", 0
                    sc["ec"] = entercol_plan(g, crs)
                    if sc["ec"] is None:
                        if tag == "cga":
                            fails.append("MILL play: no window puts a rotor's or a post's columns just outside its "
                                         "left or right edge with its rows inside (the entering-column scene)")
                        phase = "done"
            elif phase == "entercol":
                entercol_poke(g, sc["ec"], sc["k"])
                sc["k"] += 1
                if sc["k"] > EC_END:
                    phase = "done"
            elif frames >= df_end:
                if phase != "pwait":
                    phase, sc["k"] = "pwait", 0
                    sc["pw"] = pwait_plan(g, crs, n & 0xFFFF)
                    sc["crs"] = crs
                    if getattr(crs, "_grid", None) is None:
                        crs._grid = BB.Grid(crs.cga, crs.wcga)
                    if sc["pw"] is None:
                        fails.append("MILL play: no window puts the lift's slab across its bottom edge with the ball "
                                     "held in the band (the PWAIT scene)")
                        phase = "done"
                        continue
                pwait_step(g, sc, n, tag_pw)
                if sc["pwend"] > PW_END and not sc["strip"] and sc["pwrun"] < PW_RUNS - 1:
                    # no entering row met the slab on a waited frame this run (whether a frame waits is the
                    # machine's load, and a lighter frame waits less): the scene starts again at the lift's
                    # NEXT rise, a different start phase, up to PW_RUNS runs - the check is unchanged
                    sc["pwrun"] += 1
                    sc.update(k=0, pwj=0, pwend=0, pwn0=None, pwn1=None, tries=0)
                    sc["pw"] = pwait_plan(g, crs, n & 0xFFFF)
                    if sc["pw"] is None:
                        fails.append("MILL play: no window puts the lift's slab across its bottom edge with the "
                                     "ball held in the band (the PWAIT scene, run %d)" % (sc["pwrun"] + 1))
                        phase = "done"
                    continue
                if sc["pwend"] > PW_END:
                    phase, sc["k"] = "ringend", 0
                    sc["re"] = ringend_plan(g, crs)
                    if sc["re"] is None:
                        fails.append("MILL play: no point of MILL puts a 3- or 4-word footprint's whole row "
                                     "across the ring's end (the ring's-end scene)")
                        phase = "done"
                    continue
                sc["k"] += 1
            elif frames >= low_end:
                if phase != "defer":
                    phase, sc["k"] = "defer", 0
                    sc["df"] = defer_plan(g, crs)
                    if sc["df"] is None:
                        fails.append("MILL play: no point meets a post's rectangle at a corner clear of it (the "
                                     "DEFER scene)")
                        phase = "done"
                        continue
                defer_poke(g, sc["df"], sc["k"])
                sc["kcur"] = sc["k"]
                sc["k"] += 1
            elif frames >= RIDE_FRAMES + OVER_FRAMES:
                if phase != "low":
                    phase = "low"
                    plan = low_plan(g, crs, LOW_NEAR[tag])
                    if plan is None:
                        fails.append("MILL play: no post the LOW scenario can put low in a centred window")
                        break
                low_poke(g, plan, frames - RIDE_FRAMES - OVER_FRAMES, LOW_DARK[tag])
            elif frames >= RIDE_FRAMES:
                phase = "over"
                slab_ball(g, P, n + 1, -12, 1, False)
            continue
        if k == "tf":
            sc["tfwait"] = phase == "pwait" and "bz_pyld" in g.sym and bool(g.b("bz_pyld"))
            # THE RULE ITSELF (SPEC.md 142.13.4.3): the slab's box waits a frame, never two running -
            # bz_pyld (cleared at every bz_props) set on this frame and the last; the box-size check
            # sees the same fault only when the lift rose far enough during the scene (`pwait2`)
            if sc["tfwait"] and sc.get("tfw_prev"):
                fails.append("MILL play frame %d (pwait) at bz_tf: the slab's box waited two frames running "
                             "(bz_pyld on this frame and the last; SPEC.md 142.13.4.3)" % (frames + 1))
            sc["tfw_prev"] = sc["tfwait"]
            if phase == "entercol" and not g.b("bz_full"):
                _rows, col, (R0n, _c0n, H_, _Wc) = entering(g)
                q0, q1, a0, a1 = lane_cells(lane_rects(crs)[sc["ec"][0]], 1 if tag == "cga" else 2)
                sc["ecol"] = col is not None and a0 <= col < a1 and q0 < R0n + H_ and R0n < q1
            sc["tfct"] = g.b("bz_ctype")
            sc["tfcgr"] = g.w("bz_cgr")
            sc["tfnd"] = g.w("bz_ndef")
            sc["tfbx"] = g.boxes()
            fails += ["MILL play frame %d (%s) at bz_tf: %s" % (frames + 1, phase, x) for x in map_check(
                g, crs, [c[1] for c in commits if c[0] in ("ahead", "behind")])]
            fails += wnear_check(g, crs, commits, "MILL play frame %d (%s)" % (frames + 1, phase))
            if prev is not None and not g.b("bz_full") and (phase in ("over", "low", "defer", "pwait", "ringend", "entercol") or
                                                            frames % 10 == 0 or sc.get("ridebox_last")):
                n_, box = diff(g.decode(prev[0][0]), ref.picture(prev[0][1], prev[0][2], prev[1],
                                                                 g.view(True, prev[2])))
                if n_:
                    fails.append("MILL play frame %d (%s) at bz_tf: the shown window is not the last frame's "
                                 "picture, card != oracle: %d px, lines %d-%d, x %d-%d" % (frames + 1, phase, n_, *box))
            continue
        frames += 1
        st = g.state()
        lk, why = g.look(crs)
        view = ref.rule(g.view(), lk)
        if why:
            fails.append("MILL play frame %d: %s" % (frames, why))
        if view[1] and view[1][2] != (g.b("bz_pov") == 1):
            fails.append("MILL play frame %d (%s): the guest's [bz_pov] %d is not the rule's %s (z_b %d air %d s_b "
                         "%d, SPEC.md 142.12.4.5)" % (frames, phase, g.b("bz_pov"), "OVER" if view[1][2] else "under",
                                                      lk.zb, lk.air, lk.sb))
        slab = view[1]
        x4 = lk.px & ~3
        meets = slab and x4 < slab[0] + BB.PL_W and slab[0] < x4 + BB.FOOT_W and lk.py < slab[1] + BB.PL_H \
            and slab[1] < lk.py + BB.FOOT_H
        feats = []
        if phase == "ride" and meets and g.b("bz_onp"):
            feats.append("ride")
        # THE RIDE BOX (SPEC.md 142.13.4.1): the platform's box merged into the riding ball's group
        if phase == "ride" and sc["tfct"] == 2 and sc["tfcgr"] == 0 and g.b("bz_onp") and sc["tfbx"]:
            feats.append("ridebox")
        sc["ridebox_last"] = "ridebox" in feats
        # wave 6b's final pass: THE PLATFORM'S BOX and ITS CLIPPED BOX (MILL_FEATS' pbox and pclip, SPEC.md
        # 142.12.13.2) counted on the play's checked frames too - the slab's own box as the contact group
        # (bz_ctype 2 with a rect of its own: not the ride box, which merges it into the ball's group) and
        # its box clipped to an entering strip (bz_ctype 3).  Under LATTICE the MILL benchmark's window never
        # holds the moving slab (0 frames with either), so the PWAIT scene's waited frames carry them
        if phase not in ("ride",) and sc["tfct"] == 2 and sc["tfcgr"] != 0:
            feats.append("pbox")
        if sc["tfct"] == 3:
            feats.append("pclip")
        if phase == "over" and meets and slab[2]:
            feats.append("pover")
        if phase == "low":
            feats += sorted(set(c[0] for c in commits if c[0] in LOW_FEATS))
        if sc.get("cwrap"):
            feats.append("wrapcommit")
            sc["cwrap"] = False
        if phase == "defer" and DF_KICK < sc.get("kcur", -1) <= DF_KICK + DF_ALT:
            # the post's cells outside EVERY box, and bz_ndef moved: it WAITED with lit cells on the glass
            lane = sc["df"][0]
            col, brow, w, h = lane_rects(crs)[lane][:4]
            out = [(x, y) for x in range(col, col + w) for y in range(8 * brow, 8 * (brow + h))
                   if not any(b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3] for b in sc["tfbx"])]
            if out and (sc["tfnd"] - sc.get("nd0", sc["tfnd"])) & 0xFFFF and g.lanes().get(lane) == 1:
                feats.append("defer")
                sc["dframes"] += 1
        sc["nd0"] = sc["tfnd"]
        if phase == "ringend" and not g.b("bz_full") and wrap_boxes(g, st, g.boxes()):
            sc["rewraps"] = sc.get("rewraps", 0) + 1
            feats.append("wrapbox")             # (last: `fastwrap` wants "wrapbox) at bz_presented")
        if phase == "pwait" and sc["pwn0"] is not None:
            if sc["tfwait"] or (frames - 1) in sc["wfr"]:   # a WAITED frame, and the frame after it
                feats.append("pwait")
            if sc["tfwait"]:
                sc["wfr"].add(frames)
                sc["waits"] += 1
                if sc["tfct"] == 3:
                    sc["strip"] += 1
        commits = []
        if phase == "entercol" and sc.pop("ecol", False):
            feats.append("enter_col")
            sc["ecn"] = sc.get("ecn", 0) + 1
        if feats or frames % 10 == 0 or phase in ("low", "defer", "pwait", "ringend", "entercol"):
            n_, box = diff(g.decode(st[0]), ref.picture(st[1], st[2], lk, view))
            for f in feats:
                cnt[f] = cnt.get(f, 0) + 1
            if n_:
                fails.append("MILL play frame %d (%s%s) at bz_presented, card != oracle: S %d R0 %d c0 %d ball "
                             "%d,%d (z_b %d air %d, slab %s): %d px, lines %d-%d, x %d-%d" % (
                                 frames, phase, " " + "+".join(feats) if feats else "", *st, lk.zb, lk.air, slab,
                                 n_, *box))
        prev = (st, lk, view)
        if len(fails) >= 4:
            break
    m.bp_exec()
    cam_release(g)
    m.run()
    g.key("Escape")
    M.until(m, lambda _: g.b("bz_fs") == 0, "the MILL play ends on Esc", guest=60)
    dropped(g, "the MILL play")
    nlift = lift_steps(P, sc["pwn0"], sc["pwn1"]) if sc["pwn0"] is not None and sc["pwn1"] is not None else 0
    if sc["df"] and not fails and sc["dframes"] < 1:
        fails.append("MILL play: the DEFER scene had no frame on which post %d WAITED drawn lit with a cell outside "
                     "every box (bz_ndef moved): the defer case was never in front of the check (SPEC.md 142.13.7 "
                     "item 1)" % sc["df"][0])
    if sc["pw"] and not fails:
        if nlift < PW_STEPS:
            fails.append("MILL play: the PWAIT scene saw %d lift steps, at least %d asserted (SPEC.md 142.13.12)" % (
                nlift, PW_STEPS))
        if not sc["strip"]:
            fails.append("MILL play: the PWAIT scene had no WAITED frame on which an entering row met the slab's "
                         "drawn footprint (bz_ctype 3) in %d runs (SPEC.md 142.13.12)" % (sc["pwrun"] + 1))
    print("%s MILL play: the ball poked onto the slab and ridden %d frames, then under it %d: frames checked with "
          "the slab's layer in the riding ball's box %d, THE RIDE BOX %d, the slab OVER the ball %d; then THE LOW "
          "SCENARIO (post %s at window line %d, %d frames): checked frames with a wheel commit AHEAD %d, BEHIND %d, "
          "a LEAD %d, a commit across the ring's end (wrapcommit) %d; THE DEFER SCENE (post %s): %d frames waiting drawn lit with cells outside every box; THE PWAIT "
          "SCENE (the lift from step %s): %d lift steps, %d waited frames, %d with an entering row meeting the slab "
          "(%d tries), %d checked; THE RING'S-END SCENE: %d frames with a 3- or 4-word box's whole row across "
          "2000h checked; THE ENTERING-COLUMN SCENE (lane %s): %d frames bringing it in by a column checked; the tallest box %d lines, the tallest platform box %d; card = oracle: %s" % (
              tag, RIDE_FRAMES, OVER_FRAMES, cnt["ride"], cnt.get("ridebox", 0), cnt["pover"],
              plan[0] if plan else None, low_plan.line, low_frames(LOW_DARK[tag]), cnt["ahead"], cnt["behind"], cnt["lead"],
              cnt["wrapcommit"], sc["df"][0] if sc["df"] else None, sc["dframes"], sc["pwn0"], nlift, sc["waits"], sc["strip"],
              sc["tries"], cnt.get("pwait", 0), cnt.get("wrapbox", 0),
              sc["ec"][0] if sc.get("ec") else None, sc.get("ecn", 0), sc["tall"], sc["ptall"],
              "yes" if not fails else "NO"), flush=True)
    return fails, cnt


def pwait_step(g, sc, n, nfr):
    """THE PWAIT SCENE's pokes at its bz_t0 (sc["k"] the scene's count, N bz_nstep)"""
    n0, R0, c0, cen, p1, p2 = sc["pw"]
    k = sc["k"]
    if k == 0:
        cam_hold(g)                             # the window HELD; it steps a row on a crossing (below)
        g.putb("bz_first", 1)                   # the next frame: a full write centred on CEN
        poke_ball(g, cen[0], cen[1], cen[2], 0, 0, 0, air=1)
        return
    if (n & 0xFFFF) < n0 and sc["pwn0"] is None:
        poke_ball(g, p1[0], p1[1], p1[2], 0, 0, 0, air=1, same_cell=True)   # held, idle, until the rise
        return
    if sc["pwn0"] is None:
        sc["pwn0"] = n & 0xFFFF
    j = sc["pwj"]
    if j < nfr:
        sc["pwj"] += 1
        S, R0n, c0n = g.state()[:3]
        P = None
        if sc["tries"] < PW_TRIES and j >= 2 and not sc["strip"] and not g.b("bz_pyld"):
            # ACROSS THE BAND'S FOOT on a frame that may wait (the last one did not): the centre 2 lines past
            # 2L/3 of the window as it stands - the held camera steps it down a row (cam_hold's step, as
            # TRICKLE's band did until it was deleted), the row entering at the foot
            lsh = 1 if g.tag == "cga" else 2
            top, left = R0n << lsh, 8 * c0n
            crs = sc["crs"]
            # the centre px first, then outward a px at a time to 16 either side (the band's foot, 2 lines
            # past it, held: only the across moves - TRICKLE's row step is the line's, its column a word's
            # band away): the CGA's centre over the slab's shaft has no floor clear of OCC (the final pass)
            # (each try starts its search 5 px further across than the last: a try that met no waited frame at
            # one offset - the faster the frame, the likelier - is not repeated at the same one)
            # (and when no floor is clear at 2 lines past the foot at ANY offset - the window has stepped over
            # the slab's shaft - the row is looked for 4, 8 and 12 lines further down: still across the foot)
            dxs = [0] + [s_ * d_ for d_ in range(1, 17) for s_ in (-1, 1)]
            rot = (5 * sc["tries"]) % len(dxs)
            for dy in (2, 6, 10, 14):
                for dx in dxs[rot:] + dxs[:rot]:
                    P = probe_ground(crs, left + 4 * g.w("bz_W") - 8 + dx, top + 2 * 200 // 3 - 8 + dy, crs._grid, 1,
                                     clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
                    if P:
                        break
                if P:
                    break
        if P:
            sc["tries"] += 1
            poke_ball(g, P[0], P[1], P[2], 0, 0, 0, air=1)
            cam_hold(g, (1, 0))                 # this frame: one row down
        else:
            cam_hold(g)
            q = p1 if j % 2 == 0 else p2
            poke_ball(g, q[0], q[1], q[2], 0, 0, 0, air=1)
        return
    if sc["pwn1"] is None:
        sc["pwn1"] = n & 0xFFFF
    sc["pwend"] += 1                            # ENDED at one point: one box, the slab's drawn
    cam_hold(g)                                 # (held: no try's row step)
    poke_ball(g, p1[0], p1[1], p1[2], 0, 0, 0, air=1, same_cell=sc["pwend"] > 1)


# ---- the row-0 probe (SPEC.md 142.10.11.2) ----------------------------------
def cam_hold(g, step=(0, 0)):
    """THE WINDOW HELD (or stepped by STEP = (rows, columns) THIS frame), where a
    scene needs the camera still: the SCRIPTED camera ([bz_camscr] 1, SPEC.md
    142.17.6.7, a BZDEV build's) with every entry of its cycle bz_scyc poked to
    STEP - so (0, 0) holds the window while the ball's footprint stays
    BZ_SCR_MX px / BZ_SCR_MY lines inside it.  It replaced TRICKLE (bz_cmode 1),
    which these scenes poked for the same hold until TRICKLE was deleted
    (142.11.11.1).  Call it at a bz_t0, every frame whose step differs; the
    shipped cycle is banked on the first call and put back by cam_release."""
    a = g.a("bz_scyc")
    if getattr(g, "_scyc", None) is None:
        g._scyc = g.m.read(a, 16)
    g.m.write(a, bytes((step[0] & 255, step[1] & 255)) * 8)
    g.putb("bz_camscr", 1)


def cam_release(g):
    """cam_hold undone: the shipped cycle back, [bz_camscr] 0 (its clearing is a cut)"""
    if getattr(g, "_scyc", None) is not None:
        g.m.write(g.a("bz_scyc"), g._scyc)
        g._scyc = None
    g.putb("bz_camscr", 0)


def poke_ball(g, gx, gy, gz, gvx=0, gvy=0, gvz=0, same_cell=False, air=None, ztop=None, lvl=None):
    """The position and the velocities (SPEC.md 142.10.7.1), 24.8 values, and
    what a poke owes besides: bz_pokd = 1, so the next step refills the window
    round the ball's cell itself, and the SCREEN state derived from the poked
    position with a zero velocity - bbcourse.Physics.poke's _derive(True) -
    so that a frame which runs no step (about 9% of the CGA's) draws the ball
    where it was poked, not where the last step left it.  AIR, ZTOP (whole
    px) and LVL (the arrows' four levels, 142.11.7.1) are poked when given.

    SAME_CELL: leave bz_pokd as it is when the poke stays in the cell the
    window is centred on ([bz_wgx], [bz_wgy] are 16 wx, 16 wy) - the window
    then already holds that cell's neighbours, exactly as after a step that
    stayed in it, so the refill (a step's costliest part, ~4k clk) is one
    play would not pay.  The row-0 probe pokes every frame and is a timing
    row, so it pokes this way; a flag a 0-step frame left set stays set."""
    g.putd("bz_gx", gx)
    g.putd("bz_gy", gy)
    g.putd("bz_gz", gz)
    g.put("bz_gvx", gvx)
    g.put("bz_gvy", gvy)
    g.put("bz_gvz", gvz)
    if air is not None:
        g.putb("bz_air", air)
    if ztop is not None:
        g.put("bz_ztop", ztop)
    if lvl is not None:
        g.m.write(g.a("bz_lvl"), bytes(lvl))
    kx, ky = g.sd("bz_kx"), g.sd("bz_ky")       # (X0 - 8) << 8, (Y0 - 13) << 8
    g.putd("bz_bx", gx - gy + kx)
    g.putd("bz_by", ((gx + gy) >> 1) - gz + ky)
    g.put("bz_vx", 0)
    g.put("bz_vy", 0)
    if not same_cell or (gx >> 12) << 4 != g.w("bz_wgx") or (gy >> 12) << 4 != g.w("bz_wgy"):
        g.putb("bz_pokd", 1)


def probe_ground(crs, px, py, grid, sx=1, clear=16, flags=0):
    """A contact point (24.8 gx, gy, gz) whose derived picture top-left is (px, py)
    with the by fraction at 0x80, high over a FLOOR cell (at least CLEAR px above
    its floor, and none of FLAGS set in the cell: the multi-box probe asks for
    OCC and OCCG clear, so the shadow is drawn in a box of its own), placed so
    that its drift (gvx 64 SX, gvy -64 SX: at most 2 gu
    each way over a catch-up's 8 steps; SX +1 drifts right on the screen, -1
    left) keeps it in the cell, and no neighbour its circle can test over that
    drift is a WALL, OPEN, or a floor reaching within 16 px of it: an airborne
    ball that neither lands, nor meets a wall or a floor's edge, nor respawns
    within a frame.  The lowest."""
    kx, ky = (grid.x0 - 8) << 8, (grid.y0 - 13) << 8
    a8 = (px << 8) - kx                         # gx - gy, 24.8 (bx's fraction 0)
    by8 = (py << 8) | 0x80
    best = None
    for d in range(0, 8190):                    # gx + gy, whole gu
        d8 = d << 8
        gx8, gy8 = (d8 + a8) >> 1, (d8 - a8) >> 1
        if gx8 < 0 or gy8 < 0 or gx8 >= 4096 << 8 or gy8 >= 4096 << 8:
            continue
        wx, wy, u, v = gx8 >> 12, gy8 >> 12, (gx8 >> 8) & 15, (gy8 >> 8) & 15
        c = grid.cell(wx, wy)
        if c[3] != BB.KIND_FLOOR or c[4] & flags:   # (not a GOAL: play would end on it)
            continue
        gz8 = (d8 >> 1) + ky - by8
        z4 = (gz8 >> 6) - 4 * clear             # quarter px, CLEAR px under the ball
        if gz8 >= 600 << 8 or BB.Physics.h4(c, u, v) > z4:
            continue
        ulo, uhi = (u, u + 2) if sx > 0 else (u - 2, u)     # u and v over the drift (u +- 2, v -+ 2
        vlo, vhi = (v - 2, v) if sx > 0 else (v, v + 2)     # over 8 steps): it stays in the cell
        if ulo < 0 or uhi > 15 or vlo < 0 or vhi > 15:
            continue
        # the neighbours the circle can test over the drift: across an edge it comes within BZ_RAD of
        xs = [0] + ([-1] if ulo < BB.RAD else []) + ([1] if uhi > 16 - BB.RAD else [])
        ys = [0] + ([-1] if vlo < BB.RAD else []) + ([1] if vhi > 16 - BB.RAD else [])
        ok = True                               # none of them a WALL, OPEN, or a floor within
        for i in xs:                            # 16 px of the ball anywhere
            for j in ys:
                n = grid.cell(wx + i, wy + j)
                if n[3] == BB.KIND_WALL or (n[3] == BB.KIND_VOID and n[0] == BB.Z_OPEN):
                    ok = False
                elif n[3] in (BB.KIND_FLOOR, BB.KIND_GOAL) and \
                        max(BB.Physics.h4(n, p, q) for p in (0, 16) for q in (0, 16)) > z4:
                    ok = False
        if ok and (best is None or gz8 < best[2]):
            best = (gx8, gy8, gz8)
    return best


def rest_in_window(crs, grid, top, left, Wc, lines, flags=0, slopes=False, xzone=None):
    """a RESTING point (24.8 gx, gy, gz): the ball GROUNDED on a level FLOOR
    cell (or, SLOPES, any floor: re-poked every frame, a step's roll is a
    fraction of a pixel), none of FLAGS set, its circle wholly inside the cell, its picture
    top on one of the window lines LINES (from TOP, the window's first world
    line) and its centre in the dead zone ([2W, 6W] px from
    LEFT), nearest the window's centre first.  A ball held there moves no
    camera: grounded, its line is the camera's (wave 6, SPEC.md 142.16.7),
    where a ball held AIRBORNE puts the camera on the GROUND line under it.
    XZONE (lo, hi): the ball's centre px (world, px + 8) in [lo, hi] instead of
    the dead zone, nearest its middle first (a point the camera MOVES to reach).
    -> the point, or None"""
    kx, ky = (grid.x0 - 8) << 8, (grid.y0 - 13) << 8
    lo, hi = min(lines), max(lines)
    xlo, xhi = (left + 2 * Wc, left + 6 * Wc) if xzone is None else xzone
    best = None
    for r in range(grid.nrows):
        for k in range(grid.kw):
            for par in (0, 1):
                d = r + grid.smin
                a = 2 * k + grid.amin + par
                if (d + a) & 1:
                    continue
                wx, wy = (d + a) >> 1, (d - a) >> 1
                c = grid.cell(wx, wy)
                if c[3] != BB.KIND_FLOOR or c[4] & flags or (not slopes and (c[1] or c[2])):
                    continue
                for u in range(BB.RAD, 17 - BB.RAD):
                    for v in range(BB.RAD, 17 - BB.RAD):
                        gz8 = BB.Physics.h4(c, u, v) << 6
                        gx8, gy8 = (wx << 12) | (u << 8) | 0x80, (wy << 12) | (v << 8) | 0x80
                        px = (gx8 - gy8 + kx) >> 8
                        py = (((gx8 + gy8) >> 1) - gz8 + ky) >> 8
                        y = py - top
                        if not lo <= y <= hi or not xlo <= px + 8 <= xhi:
                            continue
                        dist = abs(2 * (px + 8) - xlo - xhi) // 2 + abs(y - (lo + hi) // 2)
                        if best is None or dist < best[0]:
                            best = (dist, (gx8, gy8, gz8))
    return best and best[1]


def tpoke(g, crs):
    """The TRIAL leg's frame of THREE boxes (SPEC.md 142.11.10.1, 142.11.17.2):
    at bz_t0 of a frame that runs a step, the ball poked AIRBORNE 40 - 56 px
    across the screen, inside the window with its shadow, over a floor cell
    with OCC and OCCG clear (probe_ground's search) - so the ball's old and new
    footprints are two boxes (their union wider than BZ_BOXW) and the shadow,
    the gate clear, a third.  -> (dx, dy) poked, or None where no cell fits."""
    tag = g.tag
    S, R0, c0, px, py = g.state()
    top, left = R0 * RL[tag], c0 * 8
    grid = getattr(crs, "_grid", None) or BB.Grid(crs.cga, crs.wcga)
    for dx in (40, -40, 48, -48, 56, -56):
        tpx = px + dx
        if tpx < left + 8 or tpx + 24 > left + W[tag] - 8:
            continue
        for dy in (0, -8, 8, -16, 16, -24, 24):
            tpy = py + dy
            if tpy < top + 8 or tpy + 16 + 48 > top + 192:
                continue
            sx = 1 if dx > 0 else -1
            gp = probe_ground(crs, tpx, tpy, grid, sx, clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
            if gp:
                poke_ball(g, gp[0], gp[1], gp[2], 64 * sx, -64 * sx, 36, air=1)
                return dx, dy
    return None


TPOKE_AT, TPOKE_EVERY, TPOKE_MAX = 300, 40, 12


# THE RING'S-END SCENE (the final pass of wave 3b): BENCH's, TRIAL's and MILL's routes met no box whose
# whole rows cross the ring's end on either card (0 frames in two runs) - the ring is WORLD-anchored (a card
# row's offset is (rb R + 2 c) mod 8192 for world card row R and word column c, whatever the window), so
# only a few world spots put a box's whole row past the path's first across 2000h, and no route passes
# one.  The last scene of the MILL play: the ball poked (airborne, still, over a floor with OCC and OCCG
# clear) to such a spot with a full write centred on it, then held there a line up and down for RE_HOLD
# frames - each frame's box the union of the two footprints, 3 or 4 words, every frame checked
RE_HOLD = 8

# THE ENTERING-COLUMN SCENE (the final pass of wave 4): MILL's benchmark brings a lane in by a
# COLUMN on a frame or two a run on the CGA, or on none - wave 4's heavier frames moved which frames
# step a column, and two runs saw 0 - so the `enter_col` feature gets a scene of its own, the MILL
# play's last: a centred full write with the window's left (right) edge just right (left) of a rotor's
# or a post's columns, the ball HELD there; then on the dead zone's edge (cam_hold: the
# window held), held; then 2 px across it, and the window steps one column (cam_hold's step)
# and the column it brings in is the lane's.  The Hercules' 45-word window holds every MILL lane's
# columns whatever c0, so the scene has no window there (FEAT_OPTIONAL: reported)
EC_STEP = 3                         # the centred full write and two held frames, then the dead zone's edge
EC_END = EC_STEP + 6                # held one frame, then the step and the frames after it


def entercol_plan(g, crs):
    """-> (lane, R0, c0, the centre's contact point, the edge's, side) or None"""
    tag = g.tag
    lsh, rl = (1 if tag == "cga" else 2), RL[tag]
    H, Wc, rmax, cmax = g.w("bz_H"), g.w("bz_W"), g.w("bz_rmax"), g.w("bz_cmax")
    grid = getattr(crs, "_grid", None) or BB.Grid(crs.cga, crs.wcga)
    rects = lane_rects(crs)
    for side in (-1, 1):
        for i in sorted(rects):
            if crs.part["props"][i]["kind"] not in (BB.PK_WINDMILL, BB.PK_BUMPER):
                continue
            q0, q1, a0, a1 = lane_cells(rects[i], lsh)
            c0 = a1 if side < 0 else a0 - Wc      # the lane wholly outside, its nearest column the next in
            R0 = max(0, min(rmax, (q0 + q1) // 2 - H // 2))
            if not (1 <= c0 <= cmax - 1 and q0 >= R0 and q1 <= R0 + H):
                continue
            top, left = R0 << lsh, 8 * c0
            cen = None
            for dy in range(rl):
                for dx in range(8):
                    cen = cen or probe_ground(crs, left + 4 * Wc - 8 + dx, top + 92 + dy, grid, 1, clear=16,
                                              flags=BB.FL_OCC | BB.FL_OCCG)
            hx = left + 2 * Wc - 8 if side < 0 else left + 6 * Wc - 8
            hold = None
            for dy in range(0, 24, rl):             # (the band's middle: no row step on the way)
                hold = hold or probe_ground(crs, hx, top + 92 - dy, grid, side, clear=8,
                                            flags=BB.FL_OCC | BB.FL_OCCG)
            if cen and hold:
                return i, R0, c0, cen, hold, side
    return None


def entercol_poke(g, plan, k):
    """THE ENTERING-COLUMN SCENE's pokes at its K-th bz_t0"""
    _lane, _R0, _c0, cen, hold, side = plan
    if k == 0:
        cam_hold(g)                             # the window HELD until the step (EC_STEP + 2)
        g.putb("bz_first", 1)                   # the next frame: a full write centred on CEN
        poke_ball(g, cen[0], cen[1], cen[2], 0, 0, 0, air=1)
    elif k < EC_STEP:
        poke_ball(g, cen[0], cen[1], cen[2], 0, 0, 0, air=1, same_cell=True)
    elif k == EC_STEP:
        poke_ball(g, hold[0], hold[1], hold[2], 0, 0, 0, air=1)
    elif k == EC_STEP + 1:
        poke_ball(g, hold[0], hold[1], hold[2], 0, 0, 0, air=1, same_cell=True)
    else:                                       # 2 px across the edge, in the cell: one column step
        poke_ball(g, hold[0] + 256 * side, hold[1] - 256 * side, hold[2], 0, 0, 0, air=1, same_cell=True)
        cam_hold(g, (0, side) if k == EC_STEP + 2 else (0, 0))   # (TRICKLE stepped on the crossing frame alone)


def ringend_plan(g, crs):
    """-> (A, B): two contact points a line apart whose ball footprints
    (BB.FOOT_W x BB.FOOT_H at the picture's top-left) span 3 or 4 words and
    both have a WHOLE card row other than their first whose offset plus 2w
    passes 2000h (wrap_boxes's test, world-anchored); or None.  Of those, the
    spots that let `fastwrap` show first: two words past the end rather than
    one, the crossing row among the ball's quickly changing lines (its upper
    or lower quarter, not its middle or its edge), and the footprint's first
    word holding only its first 4 px (the crossing words then the ball's) -
    the red writes the crossing words of a CGA row's two lines into each
    other's places (its 16KB mirrored), which only lines that differ show
    (the final pass of wave 3b: the first spot found was the ball's last two
    lines, near alike, and the red stayed green)"""
    tag = g.tag
    rl, rb = RL[tag], RB[tag]
    grid = getattr(crs, "_grid", None) or BB.Grid(crs.cga, crs.wcga)
    ylim, xlim = crs.brows * 8 - BB.FOOT_H - 8, crs.cols * 8 - BB.FOOT_W - 8

    def crosses(px, y):
        x4 = px & ~3                            # the footprint's left edge (a byte: 4 px, SPEC.md 142.4)
        x0 = x4 >> 3
        w = ((x4 + BB.FOOT_W - 1) >> 3) - x0 + 1
        if w not in (3, 4):
            return None
        first = (y + rl - 1) // rl
        last = (y + BB.FOOT_H) // rl - 1
        for r in range(first + 1, last + 1):
            o = (r * rb + 2 * x0) & 0x1FFF
            if o + 2 * w > 0x2000:
                return r, o, w
        return None
    cands = []
    for y in range(8 + 8 * 4, ylim, 1):
        for px in range(8 * 2, xlim, 2):
            a, b = crosses(px, y), crosses(px, y + 1)
            if not (a and b):
                continue
            r, o, w = a
            ln = r * rl - y                     # the crossing row's first line, in the footprint
            past = w - (0x2000 - o) // 2         # the words written past 2000h
            score = 4 * past + 2 * (2 <= ln <= 5 or 9 <= ln <= 12) + ((px & 7) >= 4)
            cands.append((-score, y, px))
    for _, y, px in sorted(cands)[:400]:
        a = probe_ground(crs, px, y, grid, 1, clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
        b = a and probe_ground(crs, px, y + 1, grid, 1, clear=16, flags=BB.FL_OCC | BB.FL_OCCG)
        if a and b:
            return a, b
    return None


PROBE_CLEAR = 10    # px over the floor: z - h about 10, so the shadow (spy = py + 10 + (z - h),
                    # 142.11.9.4) is a box of its own just below the ball's (their union 26 lines,
                    # over BZ_BOXH's 24) - the CGA's late case of 142.11.10.3


PROBE_SHADOW_H = 8  # lines: the probe's shadow box at most this tall where the window ends (MEASURED)


def probe_shadow_top(grid, gp):
    """the window line of the probe's shadow box's first line, for a ball poked
    at GP with its picture's top on window line 0: z - h + 7 (MEASURED on
    BENCH at wave 6's final pass: the probe's frames 2 - 4 put the box at lines
    168, 172, 176 on the CGA and 188, 192, 196 on the Hercules, this formula's
    figures at their window positions)"""
    gx8, gy8, gz8 = gp
    c = grid.cell(gx8 >> 12, gy8 >> 12)
    return ((gz8 >> 6) - BB.Physics.h4(c, (gx8 >> 8) & 15, (gy8 >> 8) & 15)) // 4 + 7


def win_lines(g):
    """the window's picture lines: bz_H rows of 2 lines (the CGA) or 4 (the Hercules)"""
    return g.w("bz_H") * (2 if g.tag == "cga" else 4)


PROBE_EDGE = 40     # px: the probe's ball 40 px left of the window's right edge - its 20 px footprint
                    # ends 20 px from it, inside the edge clause's 24 (SPEC.md 142.12.7), and its centre
                    # is right of GLIDE's dead zone (6W: 240 of 320 px, 270 of 360)


def cycles(m):
    return int(m.status()["cycles"])


def probe(g, ref, crs_name="bench"):
    """Part 4: the POKED row-0 probe, play mode on BENCH in GLIDE, every frame a
    multi-box frame (the ball at window row 0, its shadow in a box below)."""
    m, tag = g.m, g.tag
    crs = ref.c
    grid = BB.Grid(crs.cga, crs.wcga)
    for nm, op in (("bz_tb.first", 0x9D), ("bz_wbox.wr", 0xE8)):
        got = m.read(g.a(nm), 1)[0]
        assert got == op, "%s is not the instruction the probe breakpoints after (%02X, not %02X)" % (nm, got, op)
    m.bp_exec(g.a("bz_launch"))
    g.key("KeyF")
    assert m.wait_stop(60) == "breakpoint", "F did not reach bz_launch"
    g.putb("bz_crs", CRS_K[crs_name])           # play mode, on the probe's course (BENCH; phase 3 TMIL)
    if "bz_hvoff" in g.sym:                     # the shipped camera: a poked frame is HEAVY
        g.putb("bz_hvoff", 0)                   # (level 1, SPEC.md 142.12.7)
    g.putb("bz_tpoke", 1)                       # time play's boxes: only a benchmark's are
                                                # (bz_wbox, SPEC.md 142.11.10.3)
    m.bp_exec()
    m.run()
    M.until(m, lambda _: g.b("bz_fs") == 1 and g.w("bz_frames") > 5, "play mode on BENCH runs", guest=60)
    m.pause()
    g.check_base()
    # 1. the window at the course's TOP: play starts on BENCH's start plateau
    # and the camera settles; the probe then needs the window clamped at
    # R0 = 0 - the one place play can put a box at window row 0 (a flight's
    # apex over the top's back edge, 142.10.4.1) - and pans RIGHT from there.
    # (8R.13: under LATTICE the start's ball, its top on world line 99,
    # centres the window at R0 3 on the CGA and 1 on the Hercules, below the
    # clamp, and this setup's assertion aborted the row on every card since
    # round 3b.  The probe's own first frames now bring the window there - the
    # ball poked with its top on world line 0, above the window, is outside it,
    # and the urgent edge pans up to the clamp - as LEAD-IN frames, not judged.)
    wk = Walker(g, t0=True, extra=("bz_vr.rose", "bz_vr.high", ("bz_wbox.wr", 0), ("bz_wbox.wr", 3),
                                   "bz_wbox.out", ("bz_tb.first", 1)))
    m.bp_exec(wk.pr)
    still, last = 0, None
    for _ in range(2000):
        assert wk.next() == "pr"
        cur = (g.w("bz_R0"), g.w("bz_c0"))
        still = still + 1 if cur == last else 0
        last = cur
        if still >= 8:
            break
    assert still >= 8, "the camera never settled on the course's start (last %r)" % (last,)
    wk.arm()
    R0, c0 = last
    cmax = g.w("bz_cmax")
    print("%s probe: the window settled at R0 %d c0 %d on the start (cmax %d)" % (tag, R0, c0, cmax), flush=True)
    assert c0 + PROBE_LEAD + PROBE_MIN + 2 <= cmax, \
        "the probe's window has no room to pan right: c0 %d, cmax %d" % (c0, cmax)
    # 2. the probe frames.  The FIRST is a lead-in whose timing is not judged:
    # its poke moves the ball from the start to the window's first line, a
    # teleport play cannot make; and so is every frame that began with the
    # window still below the top clamp (PROBE_LEAD at most).  Their pictures
    # are checked like every frame's.
    frames, hit, multi, fails, prev = 0, 0, 0, [], None
    nlead, leading = 1, True                    # lead-in frames (at least the first); still leading in
    alt, lastback = False, False                # the back / split alternation begun; the last frame a back
    agree, pess, unjudged, verd = 0, 0, 0, []
    late_agree = 0                              # later boxes LATE by both bz_latechk and the counter
    fe = None
    while frames < PROBE_MAX:
        k = wk.next()
        if k == "t0":
            R0, c0 = g.w("bz_R0"), g.w("bz_c0")
            centre = R0 != 0 and leading and frames < PROBE_LEAD
            if centre:                          # a lead-in frame: the window still below the clamp, the
                nlead = frames + 1              # ball poked at its CENTRE column (no column pan: the room
            elif R0 != 0 or c0 >= cmax:         # to the right is the probe's) with its top on world line 0
                break
            elif leading:                       # the first frame at the clamp: the ball teleported to the
                leading = False                 # right edge (from the start, or from the centre) - a
                nlead = frames + 1              # lead-in too, as the first frame always was
            # the ball's top on the window's first line (world line 0: the window stays clamped) and
            # its centre RIGHT of the dead zone ([2W, 6W] px), so GLIDE steps a column at the right edge
            # each frame, clear of the footprint - and, wave 3, its footprint within the edge clause's
            # 24 px of the right edge: a poked frame is HEAVY (level 1, SPEC.md 142.12.7), which
            # withholds the column unless the ball is that near the edge
            tpx = c0 * 8 + W[tag] - PROBE_EDGE
            f1 = frames + 1 - (nlead - 1)       # the probe's own frame count (its first the last lead-in)
            flags = BB.FL_OCC | BB.FL_OCCG
            if centre:
                tpx = c0 * 8 + W[tag] // 2 - 8
                gp = probe_ground(crs, tpx, 0, grid, 1, clear=PROBE_CLEAR, flags=flags)
                split = back = False
            else:
                # from PROBE_SPLIT on - and, 8R.13, from the first frame whose shadow would fall off the
                # window at the edge - the frames ALTERNATE: a BACK frame, the ball poked at the right-most
                # x at least 40 px back from the edge whose shadow box lies on the window (a MULTI-BOX
                # frame; a column enters while that x is right of the dead zone), then a SPLIT frame at the
                # edge (the column enters; the ball's old and new footprints two boxes at row 0, the second
                # behind the beam on the CGA - the later-box verdict judged).  BENCH's world line 0 has been
                # 25 lines higher above its floor since round 3b (its grid's y0 159 -> 184), so at the edge
                # the shadow falls off the window's 200 lines from the CGA's second frame and the Hercules'
                # first: the multi-box frames are the BACK frames there
                gp = probe_ground(crs, tpx, 0, grid, 1, clear=PROBE_CLEAR, flags=flags)
                fits = gp is not None and probe_shadow_top(grid, gp) + PROBE_SHADOW_H <= win_lines(g)
                alt = alt or f1 >= PROBE_SPLIT - 1 or (f1 > 1 and not fits)
                split = alt and lastback
                back = alt and not split
                if split and gp is None:        # no ground at the edge: back again (wave 6's clause)
                    split, back = False, True
                if back:
                    gb = None
                    for d in range(40, W[tag] - PROBE_EDGE - 16, 8):   # (the ball kept on the window)
                        q = probe_ground(crs, tpx - d, 0, grid, 1, clear=PROBE_CLEAR, flags=flags)
                        if q is not None and probe_shadow_top(grid, q) + PROBE_SHADOW_H <= win_lines(g):
                            gb, tpx = q, tpx - d
                            break
                    if gb is None:              # no x back there puts its shadow on the window: 40 px back
                        gb = probe_ground(crs, tpx - 40, 0, grid, 1, clear=PROBE_CLEAR, flags=flags)
                        tpx -= 40
                    gp = gb
                lastback = back
            if gp is None:              # the ball's screen column has left the course: the probe is over
                break
            poke_ball(g, gp[0], gp[1], gp[2], 64, -64, 36, same_cell=True)
            fe = {"rise": None, "vedge": None, "box": [], "if": None, "late0": g.w("bz_late"), "split": split}
            continue
        if fe is None:
            continue
        if k in ("bz_vr.rose", "bz_vr.high"):
            fe["rise"], fe["vedge"] = cycles(m), k == "bz_vr.rose"
            continue
        if k == "bz_wbox.wr+0":
            fe["box"].append({"i": (wk.r["si"] - g.sym["bz_boxes"]) // BZ_BOXD, "c0": cycles(m)})
            continue
        if k == "bz_wbox.wr+3":
            fe["box"][-1]["c1"] = cycles(m)
            continue
        if k == "bz_wbox.out":
            fe["box"][-1]["dl"] = wk.r["dx"] & 0xFF
            continue
        if k == "bz_tb.first+1":
            fe["if"] = (bool(wk.r["flags"] & 0x200), len(fe["box"]))
            continue
        if k == "tf":
            if prev is not None and not g.b("bz_full"):
                n, box = diff(g.decode(prev[0][0]), ref.picture(prev[0][1], prev[0][2], prev[1]))
                if n:
                    fails.append("probe frame %d at bz_tf: the shown window is not the last frame's picture, "
                                 "card != oracle: %d px, lines %d-%d, x %d-%d" % (frames + 1, n, *box))
            fe["boxes"], fe["wtop"], fe["full"] = g.boxes(), g.w("bz_wtop"), g.b("bz_full")
            continue
        # bz_presented
        frames += 1
        st = g.state()
        lk, why = g.look(crs)
        if why:
            fails.append("probe frame %d: %s" % (frames, why))
        n, box = diff(g.decode(st[0]), ref.picture(st[1], st[2], lk))
        r0, dc = g.b("bz_row0"), g.s("bz_dc")
        bxs = fe["boxes"]
        is_multi = len(bxs) >= 2 and g.b("bz_snv") and any(b[4] == 1 for b in bxs)
        if n:
            fails.append("probe frame %d at bz_presented, card != oracle: S %d R0 %d c0 %d ball %d,%d (row0 %d, "
                         "dc %d, %d boxes): %d px, lines %d-%d, x %d-%d" % (frames, *st, r0, dc, len(bxs), n, *box))
        if frames > nlead and not fe["full"]:   # (the lead-in frames: not judged)
            hit += bool(r0 and dc)
            multi += bool(is_multi and r0)
            tm = fe["box"]
            if tm and tm[0].get("dl"):
                fails.append("probe frame %d: the FIRST box, at window row 0, is late by bz_latechk (DL %d): "
                             "142.9 item 6's order did not hold it ahead of the beam" % (frames, tm[0]["dl"]))
            # (8R.13: a frame of ONE box is never late - item 6's order and bz_vr's next rise hold the
            # row-0 box ahead of the beam.  A frame of two ball boxes and no shadow box - a split frame,
            # or the back frame after one, where the edge's shadow is off the window - counts its later
            # box late as 142.11.10.3 says it may, and is JUDGED below like a multi-box frame: the
            # verdict against the cycle counter, interrupts on before the second box.  Until round 3b
            # moved BENCH's floor down, every two-box frame of the probe had a shadow box too, so the
            # old "one box GROUP" wording never met one.)
            two = len(bxs) >= 2
            if len(bxs) == 1 and g.w("bz_late") != fe["late0"]:
                fails.append("probe frame %d: bz_late counted %d on a frame of one box" % (
                    frames, g.w("bz_late") - fe["late0"]))
            if is_multi or two:
                ifon, at_box = fe["if"] if fe["if"] else (None, None)
                if not ifon or at_box != 1:
                    fails.append("probe frame %d: interrupts %s after bz_tb's POPF, with %s boxes started "
                                 "(on, after the FIRST box and before the second, 142.11.10.3)" % (
                                     frames, "ON" if ifon else "OFF", at_box))
                for j, b in enumerate(tm):
                    x0, y0, w, h, grp = bxs[b["i"]]
                    y0w = y0 - fe["wtop"]
                    fl = 0 if (j == 0 and r0) else y0w
                    rec = (frames, j, grp, y0w, h, bool(b.get("dl")))
                    if tag != "cga" or not fe["vedge"]:
                        unjudged += 1
                        verd.append(rec + (None,))
                        continue
                    ms = fe["rise"] + (CGA_TO0 + fl) * CGA_LINE - b["c0"]
                    me = fe["rise"] + (CGA_TO0 + y0w + h - 1) * CGA_LINE - b["c1"]
                    margin = min(ms, me)
                    verd.append(rec + (margin,))
                    if bool(b.get("dl")) == (margin < 0):
                        agree += 1
                        late_agree += j > 0 and margin < 0
                    elif b.get("dl") and margin < BZ_VLAT * 4 + CGA_LINE:
                        pess += 1               # the documented rounding toward LATE
                    elif not b.get("dl") and -margin <= SPIN_TOL:
                        agree += 1              # within bz_vr's spin turn of the beam
                    else:
                        fails.append("probe frame %d box %d (group %d, window lines %d-%d): bz_latechk says %s, the "
                                     "cycle counter %s by %d clocks (the sync's rise at cycle %d)" % (
                                         frames, j, grp, y0w, y0w + h - 1, "LATE" if b.get("dl") else "on time",
                                         "on time" if margin >= 0 else "LATE", abs(margin), fe["rise"]))
        prev = (st, lk)
        fe = None
        if len(fails) >= 6:
            break
    m.bp_exec()
    m.run()
    g.key("Escape")
    M.until(m, lambda _: g.b("bz_fs") == 0, "the probe's play ends on Esc", guest=60)
    dropped(g, "the probe")
    g.putb("bz_tpoke", 0)                       # (the package's bss persists: later legs untimed)
    nlate = sum(1 for v in verd if v[5])
    if leading:
        fails.append("the probe's lead-in did not bring the window to the top clamp in %d frames (R0 %d)" % (
            PROBE_LEAD, g.w("bz_R0")))
    print("%s probe: %d frames (the first %d a lead-in, the window then at the top clamp), %d with the boxes at window row 0 and an entering column "
          "(142.9 item 6's path), %d MULTI-BOX (a shadow box below the ball's); card = picture on every one at "
          "bz_tf and bz_presented: %s" % (tag, frames, nlead, hit, multi, "yes" if not fails else "NO"), flush=True)
    print("%s probe boxes timed: %d, late by bz_latechk %d; against the cycle counter %d agree, %d late within the "
          "documented rounding, %d not judged (%s)" % (
              tag, len(verd), nlate, agree, pess, unjudged,
              "the Hercules: its blank holds every box" if tag != "cga" else "the sync already high"), flush=True)
    for v in verd[:12]:
        print("    frame %d box %d group %d lines %d+%d: guest %s, margin %s" % (
            v[0], v[1], v[2], v[3], v[4], "LATE" if v[5] else "on time", v[6]), flush=True)
    if hit < PROBE_MIN:
        fails.append("only %d probe frames took item 6's path (row 0 and an entering column); %d needed" % (
            hit, PROBE_MIN))
    if multi < PROBE_MIN:
        fails.append("only %d probe frames were multi-box (the shadow in a box of its own); %d needed" % (
            multi, PROBE_MIN))
    if tag == "cga" and multi and not agree:
        fails.append("no box of the probe was judged against the cycle counter")
    print("%s probe: later boxes LATE by bz_latechk and by the cycle counter alike: %d (the split frames, %d on)" % (
        tag, late_agree, PROBE_SPLIT), flush=True)
    if tag == "cga" and not late_agree:
        fails.append("no LATER box of the probe was late by the cycle counter and judged so: the split frames "
                     "(the ball's old and new footprints two boxes at row 0) did not reach bz_latechk's later-box "
                     "verdict")
    return fails


# ---- wave 6 (SPEC.md 142.16.7, 142.16.14): THE GROUND LEG ------------------------------
CAM_PRICE = 527             # the ground-line block's as-built price at WORST, clocks: a latched ball released by a
                            # contact while airborne and re-tripped on that frame, Hercules (the fetch floor, x 1.05:
                            # SPEC.md 142.16.7's per-path table; airborne over a floor unlatched is 384/388) - a COST,
                            # not a retunable
CAM_SLACK = 1.25            # ...and the span assertion's 25% (SPEC.md 142.16.14)
MODES = ((0, "GLIDE"),)         # (TRICKLE, mode 1, deleted with the camera mode: SPEC.md 142.11.11.1)


_GROUND = {}


def ground_scenarios():
    """ground_scenarios_() once a process (they read only the SHIPPED courses and the host's model, never a
    red tree's: course() with no SRC): -> fresh copies of the dicts"""
    if "scen" not in _GROUND:
        _GROUND["scen"] = ground_scenarios_()
    return [dict(s) for s in _GROUND["scen"]]


def tply_shot(mat):
    """bonanzaphys's `shot()` TURNED onto TPLY (the plan's TPLAY table: TRIAL's cell (Tx, Ty) is TPLY's (Ty + 8,
    Tx + 9)): on the apron 20 gu before H's lip (the apron's front edge, wy 18) in the column wx 19, along +wy at
    the cap, the chord's levels full - rubber off the lip onto F, over the gap onto G.  -> the poke dict"""
    import bonanza_phys as P
    p = BB.Physics(course("tply"), play=True, mat=mat).poke(19, 17)
    p.gx = ((19 * BB.TILE + 8) << 8)
    p.gy = ((18 * BB.TILE) << 8) - (20 << 8)
    p.gvx, p.gvy = 0, BB.VMAXG
    p.lvl = [BB.LVL_MAX, 0, 0, BB.LVL_MAX]       # (+wy is Left and Down, _PLAY_DIRK)
    p._derive(True)
    return P.poke_of(p)


def ground_scenarios_():
    """the GROUND leg's replays, each a log on its course and a poke, PROVED on
    the model: -> [dict(name, crs, mat, poke, keys, fall, stretch)].  Phase 3
    (BOUNCE-BONANZA-SOAK.md): every one on TPLY, found here by bonanzaphys's own
    recipes pointed at TPLY's cells (tply_geom) - the bounce chain onto the
    1.5-unit rung (`boostclimb`: a Hop and its boost at the cap from the apron's
    front row, the stretch drawn) and the Hop off the 1-unit rung onto the apron
    (`boostdrop`, a boost at an impact past SQTHR), the 6-unit drop off H's lip
    (`trialdrop`, tply_shot: rubber onto F, over the gap) and the brake strip's
    fall into the void over the well (bbcourse.play_fall's run, the chord down
    the lane wx 12 from the apron's back row, no Grip) to its respawn"""
    import bonanza_phys as P
    out = []
    R_ = BB.MAT_RUBBER
    with tply_geom():
        pc = course("tply")
        top, r = P.play_rect(1.5)              # boostclimb (bonanzaphys's w6_replays recipe)
        st_ = ((r[0] + r[2] - 1) // 2, BB.PLAY_FRONT)
        found = None
        for a in range(BB.LAD_PTS):
            land = BB._play_contact(pc, R_, st_, (0, -1), a)
            if land is None or land - 2 <= a:
                continue
            ok, _q = BB._play_run(pc, R_, st_, (0, -1), top, a, land - 2)
            if ok:
                found = (a, land)
                break
        if found:
            a, land = found
            pk = P.pl_poke("tply", st_, R_, (0, -1))
            keys = P.with_space([BB._PLAY_DIRK[(0, -1)]] * (land + 30), a, land - 2) + [BB.K_GRIP] * 40
            p = P.model("tply", R_, pk)
            on = None
            for i, k_ in enumerate(keys):
                p.step(k_)
                if on is None and not p.air and (p.gx >> 12, p.gy >> 12) in top:
                    on = i
            if on is not None and p.nboost == 1 and not p.nfall:
                out.append({"name": "boostclimb", "crs": "tply", "mat": R_, "poke": pk, "keys": keys, "fall": False,
                            "stretch": True})
        t1, r1 = P.play_rect(1)                 # boostdrop
        apron = {(x, y) for x in range(r1[0] - 2, r1[2] + 2) for y in range(r1[3], BB.PLAY_FRONT + 1)}
        hd = P.hop_off("tply", R_, ((r1[0] + r1[2] - 1) // 2, r1[1]), (0, 1), apron, 2)
        if hd:
            pk, keys, c_ = hd
            q = P.model("tply", R_, pk)
            for i in range(c_ + 1):
                q.step(keys[i])
            bev = [e for e in q.events if e[0] == "boost"]
            if bev and bev[0][2] >= BB.SQTHR and q.sqf == 0 and q.stf == BB.BZ_STRS and q.nboost == 1:
                out.append({"name": "boostdrop", "crs": "tply", "mat": R_, "poke": pk, "keys": keys, "fall": False,
                            "stretch": True})
        pk = tply_shot(R_)                      # trialdrop: the 6-unit drop
        keys = [BB._PLAY_DIRK[(0, 1)]] * 150
        p = P.model("tply", R_, pk)
        for k_ in keys:
            p.step(k_)
        if "bounce" in [e[0] for e in p.events] and not p.nfall:
            out.append({"name": "trialdrop", "crs": "tply", "mat": R_, "poke": pk, "keys": keys, "fall": False,
                        "stretch": False})
        c = pc                                  # voidfall: the brake strip into the void
        pk = P.pl_poke("tply", (BB.PLAY_LANE, BB.PLAY_GAPROW + 1), c.ball)
        dk = BB._PLAY_DIRK[(0, 1)]
        q = P.model("tply", c.ball, pk)
        n = None
        for i in range(1200):
            q.step(dk)
            if q.nfall:
                n = i + 1
                break
        if n:
            # (to the step BEFORE the kill: the respawn's cut re-centres the window on the ball, which
            # bbcourse.Glide does not model - the fallback's case is the fall, not the respawn)
            out.append({"name": "voidfall", "crs": "tply", "mat": c.ball, "poke": pk, "keys": [dk] * (n - 1),
                        "fall": True, "stretch": False})
    return out


def ground_glide(s, herc, kind=None):
    """the GLIDE model's windows over scenario S at the card's nominal rate:
    -> [(R0, c0)] a frame (KIND: a red arm's model, Glide's 'camz', 'nosafe' or 'nolatch')"""
    import bonanza_phys as P
    c = course(s["crs"])
    p = P.model(s["crs"], s["mat"], s["poke"])
    g = BB.Glide(p, herc, c.brows, c.cols, heavy=BB.Heavy(p), **({"_" + kind: True} if kind else {}))
    spf = (BB.PIT_HZ / BB.CARD_HZ[herc]) / BB.STEP_PIT
    acc, out, i = 0.0, [], 0
    keys = s["keys"]
    while i < len(keys):
        acc += spf
        n = int(acc)
        acc -= n
        for _ in range(n):
            if i < len(keys):
                p.step(keys[i])
                i += 1
        g.camera()
        out.append((g.R0, g.c0))
    return out


def ground_check():
    """ground_check_() once a process - ground_part runs it per card, and it is the scenarios, GLIDE three
    times and play_fall six times over the SHIPPED courses and the host's model (nothing a red tree's
    package can move): -> (fails, lines), fresh lists"""
    if "check" not in _GROUND:
        _GROUND["check"] = ground_check_()
    bad, say = _GROUND["check"]
    return list(bad), list(say)


def ground_check_():
    """the host half of the GROUND leg (SPEC.md 142.16.14, 142.17.10): each
    scenario proved, and each arm's model PARTING where its check is - `camz`
    on the PLAYGROUND's bounce chain, `nosafe` and `nolatch` on the void fall
    (bbcourse.play_fall; under LATTICE a pan cannot reverse inside the band, so
    `nolatch`'s signature is the row pan's HALT - the unlatched tracked point
    coming back inside its lead - and its window parting from the shipped
    camera's, the CGA's, before the kill).  `ringcy` is retired (wave 6b:
    rows never read the ring).  -> (fails, lines)"""
    bad, say = [], []
    S = {s["name"]: s for s in ground_scenarios()}
    for name in ("boostclimb", "boostdrop", "trialdrop", "voidfall"):
        if name not in S:
            bad.append("GROUND: the model proves no `%s` scenario" % name)
    if bad:
        return bad, say
    for name, kind, cards in (("boostclimb", "camz", (0, 1)), ("voidfall", "nolatch", (0,))):
        for herc in cards:
            a, b = ground_glide(S[name], herc), ground_glide(S[name], herc, kind)
            at = next((i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
            say.append("GROUND %s on the %s: the `%s` arm's camera parts at frame %s" % (
                name, ("CGA", "Hercules")[herc], kind, at))
            if at is None:
                bad.append("GROUND %s: the `%s` arm's model never parts from GLIDE on the %s" % (
                    name, kind, ("CGA", "Hercules")[herc]))
    c = course("tply")
    for herc in (0, 1):
        with tply_geom():                       # (play_fall reads PLAY_LANE / PLAY_GAPROW: TPLY's lane wx 12)
            on, off, nol = BB.play_fall(c, herc), BB.play_fall(c, herc, _nosafe=True), BB.play_fall(c, herc,
                                                                                                   _nolatch=True)
        say.append("GROUND voidfall on the %s: the kill at frame %s; `nosafe` loses the footprint at %s; `nolatch` "
                   "halts the row pan at %s (its kill at %s)" % (("CGA", "Hercules")[herc], on["kill"], off["lost"],
                                                                 nol["halt"], nol["kill"]))
        if not (on["kill"] and on["lost"] is None and not on["rev"] and on["halt"] is None and off["lost"]):
            bad.append("GROUND voidfall on the %s: the model's fall is not the fallback's case" % (
                ("CGA", "Hercules")[herc]))
        if not herc and not (nol["halt"] and nol["kill"] and nol["halt"] < nol["kill"]):
            bad.append("GROUND voidfall: `nolatch` does not halt the CGA's row pan before the kill")
    for s in S.values():
        say.append("GROUND %s: %s, %s, %d steps%s" % (s["name"], s["crs"], BB.MAT_NAMES[s["mat"]], len(s["keys"]),
                                                     ", a fall into the void" if s["fall"] else ""))
    return bad, say


GROUND_VIS = 15                 # the most a footprint may be outside on a missed retrace: one line short of the
                                # ball's 16, so some of it is always on the glass (SPEC.md 142.16.8)


def ground_margin(px, py, R0, c0, Wc, rl):
    """bz_outwin's test as a MARGIN in pixels: the least distance from the footprint (142.4's 20 x 16 from
    px & ~3) to a window edge; negative is how far outside it is (a column is 8 px)"""
    first = px >> 3
    last = ((px >> 2) + 4) >> 1
    top = R0 * rl
    return min((first - c0) * 8, (c0 + Wc - 1 - last) * 8, py - top, top + 200 - 16 - py)


def ground_replay(g, s, mode, art=None):
    """one GROUND replay in MODE (0, GLIDE: the one camera): every frame the guest's
    window equals Glide's off the same log (GLIDE), the footprint inside the
    window, no row reversal while airborne on a void fall; the stretch's frames
    card = oracle; the ground-line block's span.  -> (fails, tallies)"""
    import bonanza_phys as P
    tag = g.tag
    c = course(s["crs"], art=art)
    ref = Ref(tag, c, art)
    m = g.m
    label = "%s GROUND %s %s" % (tag, s["name"], dict(MODES)[mode])
    start_replay(g, make_log(s["keys"], CRS_K[s["crs"]], s["mat"]), s["poke"])
    p = P.model(s["crs"], s["mat"], s["poke"])
    # (the heavy rule's INPUTS as the guest decided them, as the CAMERA leg's: a level-2 frame can be a wheel
    # lane promoted by the beam race, bz_wpro, which Heavy does not model - SPEC.md 142.17.10 - and under
    # LATTICE level 2 withholds every axis on the CGA, so Heavy's own levels can part the window spuriously)
    gl = BB.Glide(p, tag == "herc", c.brows, c.cols, heavy=GuestHeavy(p, g), **GROUND_ONLY.get("glide", {}))
    Wc, rl = g.w("bz_W"), RL[tag]
    # (the review's C2: an int 08h - sch_isr, 54.6 Hz under FSXF_FASTTICK - inside a span adds its whole cost,
    # bonanzaperf's lesson; such a span is counted apart and only the CLEAN spans are held to the price)
    lp = Loop(g, ("bz_t0", "bz_presented", "bz_camera.gline", "bz_camera.cyd"), kernel=("sch_isr",))
    lp.arm()
    fails, tal = [], {"frames": 0, "stretch": 0, "spans": [], "ticked": 0, "rows": 0, "rev": False,
                      "nprev": 0, "missed": 0, "debt": 0, "pstep": 0, "worst": None, "warn": 0, "ppx": None, "ppy": None}
    t0, dirs, R0p, dirty = None, set(), None, False
    while not fails:
        k = lp.next()
        cyc = m.status()["cycles"]
        if k == "sch_isr":
            dirty = t0 is not None
            continue
        if k == "bz_t0":
            if replay_end(g):
                break
            continue
        if k == "bz_camera.gline":
            t0, dirty = cyc, False
            continue
        if k == "bz_camera.cyd":
            if t0 is not None:
                if dirty:
                    tal["ticked"] += 1
                else:
                    tal["spans"].append(cyc - t0)
            t0, dirty = None, False
            continue
        tal["frames"] += 1                      # bz_presented
        fr = tal["frames"]
        n = g.nd()
        P.advance(p, n, s["keys"])
        R0, c0 = g.w("bz_R0"), g.w("bz_c0")
        if mode == 0:
            gl.camera()
            if (R0, c0) != (gl.R0, gl.c0):
                fails.append("%s frame %d (step %d): the window (bz_R0, bz_c0) = (%d, %d), bbcourse.Glide's (%d, %d) "
                             "off the same log" % (label, fr, n, R0, c0, gl.R0, gl.c0))
                break
        px, py = g.dpx()
        # (PACING: the window is Glide's every frame, so a ball outside it is the guest running k > 1 steps for
        # one pan - a MISSED RETRACE, one frame with the work of two.  SPEC.md 142.17.6.7 guarantee 3 holds per
        # pan at the nominal rate, so such a frame is allowed the ball's travel over its k-1 extra steps, and
        # no more; a frame at the nominal rate, or outside by more, FAILS.  Every missed frame, the worst
        # margin and each frame accepted only for it are REPORTED, so the pacing loss is seen every run.)
        k = n - tal["nprev"]
        tal["nprev"] = n
        dpx_, dpy_ = (abs(px - tal["ppx"]), abs(py - tal["ppy"])) if tal["ppx"] is not None else (0, 0)
        if k >= 1:
            tal["pstep"] = max(tal["pstep"], (max(dpx_, dpy_) + k - 1) // k) if k >= 2 else max(dpx_, dpy_)
        # (the DEBT: a 2-step frame pans once, so the camera stays a step behind until a 0-step frame - the
        # CGA's refresh outruns the 54.6 Hz step - pays it back; the debt is the frames' extra steps still owed)
        tal["debt"] = max(0, tal["debt"] + k - 1)
        if k >= 2:
            tal["missed"] += 1
        if not p.nfall:
            mg = ground_margin(px, py, R0, c0, Wc, rl)
            tal["worst"] = mg if tal["worst"] is None else min(tal["worst"], mg)
            if mg < 0:
                # (capped at GROUND_VIS: missed retraces never excuse a ball wholly off the glass - the cap is
                # what keeps `nosafe` red, whose footprint leaves by 23 - 47 px on the model at the CGA's misses
                # where the shipped camera's is out by 0 - 9; the owed steps' allowance alone swallowed it)
                allow = min(tal["debt"] * tal["pstep"], GROUND_VIS)
                if -mg > allow:
                    fails.append("%s frame %d (step %d, %d step(s) this frame, %d owed): the ball's footprint (%d, %d) "
                                 "is not inside the window (R0 %d, c0 %d) by %d px, the missed-step allowance %d px" % (
                                     label, fr, n, k, tal["debt"], px, py, R0, c0, -mg, allow))
                    break
                tal["warn"] += 1
                print("WARNING %s frame %d (step %d): %d step(s) this frame, %d owed from missed retraces; the "
                      "footprint is %d px outside the window, accepted within the missed-step allowance of %d px" % (
                          label, fr, n, k, tal["debt"], -mg, allow), flush=True)
        tal["ppx"], tal["ppy"] = px, py
        if R0p is not None and R0 != R0p:
            tal["rows"] += abs(R0 - R0p)
            if s["fall"] and p.air and not p.nfall:
                dirs.add(R0 > R0p)
                if len(dirs) > 1:
                    tal["rev"] = True
                    fails.append("%s frame %d (step %d): the row direction REVERSED while the ball falls into the "
                                 "void (SPEC.md 142.16.7's latch)" % (label, fr, n))
                    break
        R0p = R0
        if s["stretch"] and g.drawn("bz_stf"):
            S_, R0_, c0_ = g.state()[:3]
            lk, why = g.look(ref.c)
            if why:
                fails.append("%s frame %d (the stretch) at bz_presented: %s" % (label, fr, why))
                break
            nd, box = diff(g.decode(S_), ref.picture(R0_, c0_, lk, g.view()))
            tal["stretch"] += 1
            if lk.spr != ("stretch", 0):
                fails.append("%s frame %d: bz_stf %d with the model's sprite %s, not the stretch" % (
                    label, fr, g.drawn("bz_stf"), lk.spr))
            elif nd:
                fails.append("%s frame %d (the stretch) at bz_presented: card != oracle: %d px, lines %d-%d, x %d-%d"
                             % (label, fr, nd, *box))
        if fr > len(s["keys"]) * 5 // 4 + 50:
            fails.append("%s: the replay ran %d frames past its %d steps" % (label, fr, len(s["keys"])))
    end_replay(g, label)
    sp = tal["spans"]
    bound = int(CAM_PRICE * CAM_SLACK)
    if not fails and sp and max(sp) > bound:
        fails.append("%s: the ground-line block's span: the worst %d cycles, over its price %d + 25%% (%d; SPEC.md "
                     "142.16.7)" % (label, max(sp), CAM_PRICE, bound))
    print("%s: PACING %d frame(s) with 2+ steps (missed retraces), %d accepted only for it, the footprint's worst "
          "margin %s px (negative: outside)" % (label, tal["missed"], tal["warn"], tal["worst"]), flush=True)
    print("%s: %d frames, the window %s, the footprint inside, %d row(s) panned, %d stretch frame(s) card = oracle; "
          "the ground line's span worst %s, mean %s cycles over %d clean frames (%d with a tick inside, left out; "
          "bound %d): %s" % (
              label, tal["frames"], "bbcourse.Glide's every frame" if mode == 0 else "TRICKLE's", tal["rows"],
              tal["stretch"], max(sp) if sp else None, "%.0f" % (sum(sp) / len(sp)) if sp else None, len(sp),
              tal["ticked"], bound,
              "yes" if not fails else "NO"), flush=True)
    return fails, tal


def ground_part(g, art=None, only=None, modes=(0,)):
    """the GROUND leg (SPEC.md 142.16.14 bonanzaring): every scenario under
    the one camera (its TRICKLE replays went with TRICKLE).  -> (fails, tallies)"""
    fails, out = [], {}
    pre, _say = ground_check()
    if pre:
        return pre, out
    for s in ground_scenarios():
        if only and s["name"] not in only:
            continue
        if not only and s["name"] in CAM_SCEN:  # (ONE replay list: the camera leg replays it, once)
            continue
        for mode, mn in MODES:
            if mode not in modes:
                continue
            f, out[(s["name"], mn)] = ground_replay(g, s, mode, art)
            fails += f
            if fails:
                return fails, out
    return fails, out


def ground_verdict(tag, out):
    bad = []
    st = sum(t["stretch"] for (nm, _md), t in out.items() if nm in ("boostclimb", "boostdrop"))
    if out and not st:
        bad.append("GROUND: no stretch frame checked card = oracle (the boost's cue, SPEC.md 142.16.4.4)")
    if out and not any(t["spans"] for t in out.values()):
        bad.append("GROUND: the ground-line block's span was never measured")
    return bad


# ---- wave 6b (SPEC.md 142.17.6, 142.17.10): THE CAMERA LEG, LATTICE on the glass ----------------------
LAT_PRICE = 5760            # bz_camera's as-built price at WORST, clocks: a frame in a tube (the pre-aim's exit
                            # point and the pre-aimed pan), the whole call priced instruction by instruction off
                            # the executed path over every demo and autopilot (SPEC.md 142.17.11) - a COST, not
                            # a retunable
LAT_SLACK = 1.25            # ...and the span assertion's 25% (SPEC.md 142.17.10)
CAM_ONLY = {}               # a red arm's run: its scenario and cards alone (set by main)


class GuestHeavy(BB.Heavy):
    """the heavy rule's INPUTS as the guest's bz_props decided them this frame
    (bz_heavy, bz_hedr, bz_hedc, bz_pflag bits 4 - 7), read at bz_presented:
    a level-2 frame can be a wheel lane PROMOTED by the beam race (bz_wpro),
    which Heavy does not model (SPEC.md 142.17.10).  In a tube the camera's
    rule is off (the pre-aimed pan runs at its rate, 142.17.6.2)"""

    def __init__(self, p, g):
        BB.Heavy.__init__(self, p)
        self.gg = g

    def frame(self, gl):
        g = self.gg
        self.near = g.b("bz_pflag") & 0xF0
        if self.p.tube:
            return 0, True, True
        return g.b("bz_heavy"), bool(g.b("bz_hedr")), bool(g.b("bz_hedc"))

    def full_sync(self, gl):
        pass


# TMIL's ramp bottom (the plan's TMIL table: RAMP_POKE / RAMP_GREEN re-found - MILL's B ends at wx 15, TMIL's at
# wx 14, and B's descent along +y ends on W at wy 13, where MILL's ended on F at wy 18)
T_RAMP_POKE, T_RAMP_GREEN = (14, 7), 13


def _ramp_keys(pname, crs="tmil"):
    """TMIL's ramp bottom (142.17.6.5 item 4; MILL's, re-found): rubber poked at T_RAMP_POKE, down B's
    ramp to the green (T_RAMP_GREEN, W), then RAMP_PATTERNS' pattern -> (poke, keys, the pattern's first step)"""
    import bonanza_phys as P
    poke, green = T_RAMP_POKE, T_RAMP_GREEN
    q = BB.Physics(course(crs), play=True).poke(*poke)
    pk = P.poke_of(q)
    keys = []
    while (q.gy >> 12) < green:
        q.step(BB._RDN)
        keys.append(BB._RDN)
    n0 = len(keys)
    keys += [k for k, n in dict(BB.RAMP_PATTERNS)[pname] for _ in range(n)]
    return pk, keys, n0


# camhyst's scenario (8R.13, SPEC.md 142.17.10): round 3b's larger reach moved MILL's heavy frames and with Hr 0
# no RAMP_PATTERNS pattern from the green reverses any more (142.17.17.4: about 50 searched), so the arm's model
# stayed green at the climb try and --check-reds failed.  bbcourse's own `nohyst` control moved to the DITHER MAP
# then (cam_dither: a branch off the demo brakes, taps against the ball's travel, along it, against it), and
# so does this arm: DITHER_SCEN is one of that map's samples, made a log.  Re-anchored (wave 9: the pickups
# yard, glass tiles and grounded faces moved PLAY's demo, and the old fork, step 14 at taps of 60, reversed
# nowhere): PLAY's demo for its first 1028 steps (the ball grounded, rolling down the column at tile
# (28, 19)), then the map's branch with taps of 60 steps.  On the model the branch is CLEAN (no fall, no
# RETURN, no goal, no tube frame, never airborne), the shipped camera never reverses on it and Hr 0 reverses
# 1 - 4 times on both cards at every pacing from 0.8x to 1.25x the nominal step rate (CGA 1, 3, 3, 4, 4;
# Hercules 2, 2, 3, 3, 3 at 0.8, 0.9, 1.0, 1.1, 1.25), and forks 1010 - 1042 all reverse on both cards at the
# nominal rate, so the arm does not ride on one frame's timing.  bbcourse's `nohyst` control reads the same
# map (taps of 60, both cards).
# Phase 3 (BOUNCE-BONANZA-SOAK.md): the fork is SEARCHED on a TEST course's autopilot route (no shipped demo),
# every 8 steps and taps of 60 and 40, TPLY, TMIL, TCUP and TQUIK: on TPLY no fork's branch reverses under Hr 0
# with the shipped camera clean; on TMIL the forks 648 - 672 do at both tap lengths, on both cards, the shipped
# model never (a band of eight, so the arm does not ride on one fork; TQUIK's 128 and 136 at taps of 60 alone).
# DITHER_SCEN is that band's middle - what --check-reds' camera_check proves
DITHER_SCEN = ("tmil", 656, 60)


def _dither_scen(scen=None):
    """camhyst's scenario (DITHER_SCEN): PLAY's demo to the fork - phase 3: a
    TEST course's AUTOPILOT route (autopilot_keys), no shipped demo - then the
    dither map's branch, as a TILT log -> the scenario"""
    crs, nfork, t = scen or DITHER_SCEN
    if crs in TEST_CRS:
        akeys, _goal = autopilot_keys(crs)
        mat, kt = course(crs).ball, [(k, BB.TILT_KEYS) for k in akeys]
    else:
        log = open(os.path.join(ROOT, at("build/bonanza-art"), demo_name(CRS_K[crs])), "rb").read()
        _k, mat, kt, _fl = BB.decode_log_t(log)
    p = BB.Physics(course(crs), play=True, mat=mat)
    for k, tt in kt[:nfork]:
        p.step(k, tt)
    back, fwd = BB._dither_keys(p.gvx, p.gvy, -1), BB._dither_keys(p.gvx, p.gvy, 1)
    pat = [(BB.K_GRIP, 30), (back, t), (0, 50), (fwd, t), (0, 50), (back, t), (0, 70)]
    keys = [k for k, _t in kt[:nfork]] + [k for k, n in pat for _ in range(n)]
    tilts = [tt for _k, tt in kt[:nfork]] + [BB.TILT_KEYS] * (len(keys) - nfork)
    return {"name": "dither", "crs": crs, "mat": mat, "poke": None, "keys": keys, "tilts": tilts,
            "log": BB.encode_log(keys, course=CRS_K[crs], mat=mat, ident=course(crs).ident, tilts=tilts),
            "ramp": nfork}


def _route_scen(name, crs, lead=0):
    """course CRS's AUTOPILOT route (autopilot_keys, LEAD idle steps first) as a camera scenario: a log made
    from the model, the phase-3 replacement for a shipped demo's"""
    keys, _goal = autopilot_keys(crs, lead=lead)
    return {"name": name, "crs": crs, "mat": course(crs).ball, "poke": None, "keys": keys, "tilts": None,
            "log": auto_log(crs, lead=lead)}


# TMIL's route for the CAMERA leg: the autopilot after ROUTE_LEAD idle steps - the phase of the windmills'
# gates and the lift at which, at the nominal step rate (camera_check, both cards searched over leads 0 -
# 40): `camprex`'s model breaks guarantee 5 at a tube exit on the CGA (4 failures; none at leads 0 - 4),
# `campreaim`'s leaves more pan after the exits on the Hercules (48 steps against 42) and `camcap`'s holds an
# axis 5 steps on the Hercules (the cap 3) - one replay for the three arms (PEAK's demo and cannon run)
ROUTE_LEAD = 12


def _demo_scen(name, crs):
    log = open(os.path.join(ROOT, at("build/bonanza-art"), demo_name(CRS_K[crs])), "rb").read()
    _k, mat, kt, _fl = BB.decode_log_t(log)
    return {"name": name, "crs": crs, "mat": mat, "poke": None, "keys": [k for k, _t in kt],
            "tilts": [t for _k, t in kt], "log": log}


def cam_model(s, herc, G=None, **gkw):
    """scenario S through the model at the card's NOMINAL step rate, the camera
    once a frame (bbcourse.CamRun's rows; G a Glide subclass, gkw its broken
    part) -> the CamRun"""
    import bonanza_phys as P
    c = course(s["crs"])
    p = P.model(s["crs"], s["mat"], s["poke"])
    r = BB.CamRun.__new__(BB.CamRun)
    r.c, r.herc, r.p = c, herc, p
    r.g = (G or BB.Glide)(p, herc, c.brows, c.cols, heavy=BB.Heavy(p), **gkw)
    r.spf = (BB.PIT_HZ / BB.CARD_HZ[herc]) / BB.STEP_PIT
    r.acc, r.fr, r.rows = 0.0, 0, []
    r.g.camera()
    keys, tilts = s["keys"], s.get("tilts")
    it = [0]

    def st():
        i = it[0]
        if i >= len(keys) or p.goal:
            return False
        p.step(keys[i], tilts[i] if tilts else BB.TILT_KEYS)
        it[0] += 1
    while r.frame(st):
        pass
    return r


def _ramp_revs(rows, herc, n0, spf):
    """reversals on either axis from the frame the ramp pattern began (step N0)"""
    f0 = int(n0 / spf)
    return sum(1 for ax in "cr" for _a, b in BB.cam_reversals(rows, herc, ax) if b["start"] >= f0 - 1)


def _held_max(rows):
    return max([f[ax]["held"] for f in rows for ax in ("x", "y") if f[ax] is not None] or [0])


CAM_SCEN = ("ramp-ease", "ramp-climb", "dither", "tmil-route", "trialdrop", "side")
_CAM = {}                   # camera_scenarios() and camera_check(), once a process (both cards' parts read them)


def camera_scenarios():
    """(cached) the CAMERA leg's scenarios: _camera_scenarios()'s"""
    if "scen" not in _CAM:
        _CAM["scen"] = _camera_scenarios()
    return _CAM["scen"]


# THE SIDE scenario on TMIL (bbcourse.SIDE_SCEN is MILL's (21, 17), which is no floor on TMIL): a poke, a
# held key and its steps, searched where level 1 decides a side on both cards and `camside`'s model
# (Glide _side0) breaks the side check on both - proved by camera_check
T_SIDE = {"at": (18, 14), "keys": BB.K_L, "steps": 240}     # (W, back toward B's ramp past the posts: level 1
                                                            # decides a side on 13 / 8 frames; (17, 14) and (19, 13)
                                                            # do too - the search's neighbours)


def _camera_scenarios():
    """the CAMERA leg's replays (SPEC.md 142.17.10 bonanzaring), each a log on its
    course, FOUND on the model - phase 3 (BOUNCE-BONANZA-SOAK.md), every one on a
    TEST course: TMIL's ramp bottom (B's descent onto W: brake and ease; the
    climb tries), the dither map's branch off TPLY's autopilot route (camhyst's,
    DITHER_SCEN), TMIL's autopilot ROUTE as a log (`tmil-route`: its two keeps,
    the drop, the lift beside F and the cannon's exit - MILL's route demo's,
    PEAK's demo's and PEAK's cannon run's subjects, one replay), TPLY's 6-unit
    drop (the GROUND leg's `trialdrop`: replayed HERE only - the ground and
    camera legs are ONE replay list, a scenario replayed once) and the SIDE
    scenario (T_SIDE).  -> [dict(name, crs, mat, poke, keys, tilts, log, checks)]"""
    import bonanza_phys as P
    out = []
    for name, pname in (("ramp-ease", "brake and ease 8"), ("ramp-climb", "climb tries")):
        pk, keys, n0 = _ramp_keys(pname, "tmil")
        out.append({"name": name, "crs": "tmil", "mat": course("tmil").ball, "poke": pk, "keys": keys,
                    "ramp": n0})
    out.append(_dither_scen())
    out.append(_route_scen("tmil-route", "tmil", ROUTE_LEAD))
    sc = {s_["name"]: s_ for s_ in ground_scenarios()}
    if "trialdrop" in sc:
        s_ = sc["trialdrop"]
        out.append({"name": "trialdrop", "crs": s_["crs"], "mat": s_["mat"], "poke": s_["poke"], "keys": s_["keys"],
                    "drop": True})
    q = BB.Physics(course("tmil"), play=True).poke(*T_SIDE["at"])
    out.append({"name": "side", "crs": "tmil", "mat": q.mat, "poke": P.poke_of(q),
                "keys": [T_SIDE["keys"]] * T_SIDE["steps"], "side": True})
    for s_ in out:
        s_.setdefault("tilts", None)
        s_.setdefault("log", None)
    return out


CAM_RED = {"camhyst": {"only": ("dither",)},     # 8R.13: both cards (the climb try no longer reverses)
           # (wave 6b's final pass: on the guest's own pacing MILL's CGA demo has 26 heavy frames and holds an
           # axis at most 1 step - the model's lock at frame 591 is the nominal rate's - so the uncapped arm
           # stayed green there; PEAK's CGA demo holds at the cap, 3, on the glass, and its model uncapped 12)
           # (phase 3: PEAK's demo and cannon run -> TMIL's route, the lift beside F and the cannon's exit; the
           # cards each arm's MODEL goes red on, camera_check's - the guest's first run is the lead's soak)
           "camcap": {"only": ("tmil-route",), "tags": ("herc",)},
           "campreaim": {"only": ("tmil-route",), "tags": ("herc",)},
           "camprex": {"only": ("tmil-route",), "tags": ("cga",)},
           "camring": {"only": ("trialdrop",)},
           "camside": {"only": ("side",)},
           "latpad": {"only": ("trialdrop",)}}


def camera_check():
    """(cached) _camera_check()'s"""
    if "check" not in _CAM:
        _CAM["check"] = _camera_check()
    return _CAM["check"]


def _camera_check():
    """the host half of the CAMERA leg (SPEC.md 142.17.10): every scenario found,
    the SHIPPED model holding each check its replay makes, and each arm's model
    going red AT ITS CHECK on its card: `camhyst` (Hr 0) reverses on the
    dither map's branch (DITHER_SCEN) on both cards, `camcap` (no cap) holds a step past
    LAT_H2 on TMIL's route on the Hercules, `campreaim` (no pre-aim) leaves more pan after
    the route's tube exits on the Hercules, `camprex` (a pre-aimed pan
    withheld) breaks guarantee 5 on its CGA run, `camring` (rows read the ring) takes two
    rows on TPLY's drop where the model takes one, `camside` (level 1
    side-blind) withholds against its bit on the SIDE scenario.  (Phase 3: every
    scenario on a test course - BOUNCE-BONANZA-SOAK.md.)  -> (fails, lines)"""
    bad, say = [], []
    S = {s["name"]: s for s in camera_scenarios()}
    for name in CAM_SCEN:
        if name not in S:
            bad.append("CAMERA: the model finds no `%s` scenario" % name)
    if bad:
        return bad, say
    if not any(e[0] == "exit" and e[3] == "launch" for e in cam_model(S["tmil-route"], 1).p.events):
        bad.append("CAMERA tmil-route: TMIL's autopilot route makes no cannon exit")
    cn = ("CGA", "Hercules")
    for herc in (0, 1):
        spf = (BB.PIT_HZ / BB.CARD_HZ[herc]) / BB.STEP_PIT
        for name, s in sorted(S.items()):
            r = cam_model(s, herc)
            rows = r.rows
            lat = [f for f in rows if f["x"] is not None]
            g = BB.cam_guarantees(lat, herc, "%s %s" % (name, cn[herc]))
            nx, ge = BB.cam_exits(lat, "%s %s" % (name, cn[herc]))
            ns, gs = BB.side_check(lat, "%s %s" % (name, cn[herc]))
            rv = _ramp_revs(rows, herc, s["ramp"], spf) if "ramp" in s else None
            say.append("CAMERA %s on the %s (the shipped model, %d frames): guarantees %s; %d tube exit(s) %s; the "
                       "most steps held %d; side decided %d frame(s)%s" % (
                           name, cn[herc], len(rows), "hold" if not g else g[:1], nx,
                           "smooth" if not ge else ge[:1], _held_max(lat), ns,
                           "; ramp reversals %d" % rv if rv is not None else ""))
            bad += g + ge + gs
            if rv:
                bad.append("CAMERA %s on the %s: the shipped model reverses %d time(s) at the ramp bottom" % (
                    name, cn[herc], rv))
    # the arms' models, each red at its own check
    s = S["dither"]
    for herc in (0, 1):
        spf = (BB.PIT_HZ / BB.CARD_HZ[herc]) / BB.STEP_PIT
        rv = _ramp_revs(cam_model(s, herc, _nohyst=True).rows, herc, s["ramp"], spf)
        say.append("CAMERA `camhyst` (Hr 0): the dither map's branch (DITHER_SCEN %s) on the %s reverses %d "
                   "time(s)" % (DITHER_SCEN, cn[herc], rv))
        if not rv:
            bad.append("CAMERA: `camhyst`'s model does not reverse on the dither map's branch on the %s" % cn[herc])
    rows = [f for f in cam_model(S["tmil-route"], 1, _nocap=True).rows if f["x"] is not None]
    hm = _held_max(rows)
    say.append("CAMERA `camcap` (no cap): TMIL's route on the Hercules holds an axis %d step(s) running (cap %d)" % (
        hm, BB.LAT_H2))
    if hm <= BB.LAT_H2:
        bad.append("CAMERA: `camcap`'s model never holds an axis past LAT_H2 on TMIL's route on the Hercules")
    # campreaim (SPEC.md 142.25.3): since a pre-aimed pan is never withheld, no pre-aim no longer breaks
    # guarantee 5; what it breaks is the pre-aim's own work - the pan left for after the exits rises - and the
    # guest's arm goes red at the window's parity with the shipped model
    w0 = BB.cam_exit_work([f for f in cam_model(S["tmil-route"], 1).rows if f["x"] is not None])
    w1 = BB.cam_exit_work([f for f in cam_model(S["tmil-route"], 1, _nopreaim=True).rows if f["x"] is not None])
    say.append("CAMERA `campreaim` (no pre-aim): TMIL's route on the Hercules leaves %d step(s) after its "
               "exits, against the shipped camera's %d" % (w1, w0))
    if w1 <= w0:
        bad.append("CAMERA: `campreaim`'s model leaves no more pan after TMIL's exits on the Hercules")
    for herc in (0, 1):                         # camprex: the exemption removed (142.25.3)
        rows = [f for f in cam_model(S["tmil-route"], herc, _noprex=True).rows if f["x"] is not None]
        _n, ge = BB.cam_exits(rows, "tmil-route %s (noprex)" % cn[herc])
        say.append("CAMERA `camprex` (a pre-aimed pan withheld): %s" % (ge[:1] or "guarantee 5 holds"))
        if ge:
            break
    else:
        bad.append("CAMERA: `camprex`'s model keeps guarantee 5 on TMIL's route on both cards")
    for herc in (0, 1):
        a, b = cam_model(S["trialdrop"], herc).rows, cam_model(S["trialdrop"], herc, _ringy=True).rows
        at = next((f["fr"] for f, h in zip(a, b) if abs(h["dr"]) >= 2 and abs(f["dr"]) < 2), None)
        say.append("CAMERA `camring` (rows read the ring): TPLY's drop on the %s, the first frame taking two rows "
                   "where the model takes one: %s" % (cn[herc], at))
        if at is None:
            bad.append("CAMERA: `camring`'s model takes no extra two-row frame on TPLY's drop on the %s" % cn[herc])
        rows = [f for f in cam_model(S["side"], herc, _side0=True).rows if f["x"] is not None]
        _n, gs = BB.side_check(rows, "side %s (side0)" % cn[herc])
        say.append("CAMERA `camside` (side-blind): %s" % (gs[:1] or "the side check holds"))
        if not gs:
            bad.append("CAMERA: `camside`'s model keeps the side check on the %s" % cn[herc])
    for s in S.values():
        say.append("CAMERA %s: %s, %s, %d steps" % (s["name"], s["crs"], BB.MAT_NAMES[s["mat"]], len(s["keys"])))
    return bad, say


def _axis(g, n):
    raw = g.m.read(g.a(n), 8)
    s, last = struct.unpack_from("<bb", raw, 0)
    return {"s": s, "last": last, "fast": raw[2], "since": raw[3], "held": raw[4],
            "tgt": struct.unpack_from("<H", raw, 6)[0]}


def camera_replay(g, s, art=None):
    """one CAMERA replay in GLIDE (LATTICE): at every bz_presented the frame's
    SEMANTIC checks on the guest's own state FIRST - the footprint inside the
    window, no axis's `held` over its cap, level 1 withholding only on the side
    its bit says, guarantee 5 for 90 frames after each tube exit, on the drop
    no two-row frame the model does not take - and THEN the window against
    bbcourse.Glide fed the guest's heavy inputs (a parting is recorded once and
    the replay runs on, its semantic checks too, so an arm goes red at the
    check it names); at the end the ramp bottom's reversals; and bz_camera's
    worst CLEAN span (no sch_isr inside) against LAT_PRICE + 25%%.  -> (fails, tallies)"""
    import bonanza_phys as P
    tag, m = g.tag, g.m
    c = course(s["crs"], art=art)
    label = "%s CAMERA %s" % (tag, s["name"])
    log = s["log"] or make_log(s["keys"], CRS_K[s["crs"]], s["mat"])
    start_replay(g, log, s["poke"])
    p = P.model(s["crs"], s["mat"], s["poke"])
    gl = BB.Glide(p, tag == "herc", c.brows, c.cols, heavy=GuestHeavy(p, g))
    Wc, rl = g.w("bz_W"), RL[tag]
    lp = Loop(g, ("bz_t0", "bz_presented", "bz_camera"), kernel=("sch_isr",))
    lp.arm()
    fails, sync = [], True
    tal = {"frames": 0, "spans": [], "ticked": 0, "exits": 0, "heavy": 0, "withheld": 0, "side": 0, "rows": 0,
           "cols": 0, "held": 0}
    rows, t0, dirty, ret = [], None, False, None
    prev = {"x": None, "y": None}
    wprev = None
    tube_prev, live, after = False, {}, 0
    lim = {1: BB.LAT_H1, 2: BB.LAT_H2}
    n0 = s.get("ramp")
    f0 = None
    while True:
        k = lp.next()
        cyc = m.status()["cycles"]
        if k == "sch_isr":
            dirty = t0 is not None
            continue
        if k == "bz_t0":
            if replay_end(g):
                break
            continue
        if k == "bz_camera":
            r = lp.r
            a = ((r["cs"] << 4) + struct.unpack("<H", bytes(m.read(((r["ss"] << 4) + r["sp"]) & 0xFFFFF, 2)))[0]) \
                & 0xFFFFF
            if ret is None:
                ret = a
                lp.ex[ret] = "camret"
                lp.arm()
            t0, dirty = cyc, False
            continue
        if k == "camret":
            if t0 is not None:
                if dirty:
                    tal["ticked"] += 1
                else:
                    tal["spans"].append(cyc - t0)
            t0, dirty = None, False
            continue
        if k != "bz_presented":
            continue
        tal["frames"] += 1
        fr = tal["frames"]
        n = g.nd()
        P.advance(p, n, s["keys"], s.get("tilts"))
        R0m = gl.R0
        gl.camera()
        mdr = gl.R0 - R0m
        R0, c0 = g.w("bz_R0"), g.w("bz_c0")
        full, tube = g.b("bz_full"), g.b("bz_tube")
        lvl, near = g.b("bz_heavy"), g.b("bz_pflag") & 0xF0
        wnow = (g.w("bz_nwc"), g.w("bz_nwr"))
        ax = {"x": _axis(g, "bz_lax"), "y": _axis(g, "bz_lay")}
        resp = g.w("bz_nfall") + g.w("bz_nret")
        dr = R0 - rows[-1]["R0"] if rows else 0
        dc = c0 - rows[-1]["c0"] if rows else 0
        rows.append({"fr": fr, "R0": R0, "c0": c0, "dr": dr if not full else 0, "dc": dc if not full else 0,
                     "full": bool(full), "resp": resp})
        if n0 is not None and f0 is None and n >= n0:
            f0 = len(rows) - 1
        tal["rows"] += abs(dr) if not full else 0
        tal["cols"] += abs(dc) if not full else 0
        dw = {"x": wnow[0] - wprev[0], "y": wnow[1] - wprev[1]} if wprev is not None and not full else {"x": 0, "y": 0}
        wprev = wnow
        tal["heavy"] += bool(lvl)
        tal["withheld"] += dw["x"] + dw["y"]
        what = "%s frame %d (step %d)" % (label, fr, n)
        # 1. the footprint inside the window (outside tubes; a holed-out ball is not drawn)
        px, py = g.dpx()
        if not tube and not g.b("bz_hid") and P.outwin(px, py, R0, c0, Wc, rl):
            fails.append("%s: the ball's footprint (%d, %d) is not inside the window (R0 %d, c0 %d; SPEC.md "
                         "142.17.6.5 item 3)" % (what, px, py, R0, c0))
        if tube_prev and not tube:              # a tube EXIT on this frame: guarantee 5 watches CAM_EXIT
            tal["exits"] += 1                   # frames from it, and the pans running at its last tube frame
            after = BB.CAM_EXIT
            live = {a: prev[a]["s"] for a in ("x", "y") if prev[a] is not None and prev[a]["s"]}
        if full:
            after = 0
        for a in ("x", "y"):
            st = ax[a]
            nm = "columns" if a == "x" else "rows"
            tal["held"] = max(tal["held"], st["held"])
            # 2. no axis's held over its cap (H2; H1 after a level-1 withhold)
            if st["held"] > BB.LAT_H2 or (dw[a] and lvl in lim and st["held"] > lim[lvl]):
                fails.append("%s: the %s' held is %d after a level-%d frame, over its cap (the lift stretch's held "
                             "check, SPEC.md 142.17.6.3)" % (what, nm, st["held"], lvl))
            # 3. level 1 withholds only toward the edge its bit names
            if lvl == 1 and dw[a] > 0:
                tal["side"] += 1
                bit = (BB.NEAR_L, BB.NEAR_R)[st["s"] > 0] if a == "x" else (BB.NEAR_T, BB.NEAR_B)[st["s"] > 0]
                if not near & bit:
                    fails.append("%s: level 1 withheld %d %s heading %s with that edge's bit clear (bz_pflag bits "
                                 "4 - 7 %02Xh; the side check, SPEC.md 142.17.6.3)" % (
                                     what, dw[a], nm, ("left", "right", "up", "down")[(a == "y") * 2 + (st["s"] > 0)],
                                     near))
            # 4. guarantee 5 after a tube exit: no pan born fast, no rate rising, the pans running at the exit
            # taking every step their rate allows (none withheld) until they end
            pv = prev[a]
            if after and pv is not None:
                if st["s"] and st["s"] != pv["s"] and st["fast"]:
                    fails.append("%s: the tube exit's guarantee 5, a %s pan born fast" % (what, nm))
                elif st["s"] and st["s"] == pv["s"] and st["fast"] and not pv["fast"]:
                    fails.append("%s: the tube exit's guarantee 5, a %s pan's rate rose" % (what, nm))
                if a in live:
                    if pv["s"] != live[a]:
                        live.pop(a)
                    else:
                        if dw[a]:
                            fails.append("%s: the tube exit's guarantee 5, the pre-aimed %s pan's step withheld" % (
                                what, nm))
                        if st["s"] != live[a]:
                            live.pop(a)
            prev[a] = st
        if after:
            after -= 1
        tube_prev = bool(tube)
        # 5. on the drop, no two-row frame the model does not take
        if s.get("drop") and sync and abs(dr) >= 2 and not full and abs(mdr) < 2:
            fails.append("%s: a two-row frame (%+d) where the model takes %+d (the drop's two-row check, SPEC.md "
                         "142.17.10)" % (what, dr, mdr))
        # 6. then the window, bbcourse.Glide's off the same log
        if sync and (R0, c0) != (gl.R0, gl.c0):
            sync = False
            fails.append("%s: the window (bz_R0, bz_c0) = (%d, %d), bbcourse.Glide's (%d, %d) off the same log, fed "
                         "the guest's heavy inputs (level %d, near %02Xh)" % (what, R0, c0, gl.R0, gl.c0, lvl, near))
        if fr > len(s["keys"]) * 5 // 4 + 50:
            fails.append("%s: the replay ran %d frames past its %d steps" % (label, fr, len(s["keys"])))
            break
    end_replay(g, label)
    if n0 is not None:
        rv = sum(1 for ax_ in "cr" for _a, b in BB.cam_reversals(rows, tag == "herc", ax_)
                 if f0 is not None and b["start"] >= f0 - 1)
        tal["revs"] = rv
        if rv:
            fails.append("%s: the reversal check (from frame %s, the ramp's green or the dither's fork): REVERSED "
                         "%d time(s) (SPEC.md 142.17.6.5 item 4)" % (
                label, f0, rv))
    sp = tal["spans"]
    bound = int(LAT_PRICE * LAT_SLACK)
    if sp and max(sp) > bound:
        fails.append("%s: the camera's span: bz_camera's worst clean call %d cycles, over its price %d + 25%% (%d; "
                     "SPEC.md 142.17.11)" % (label, max(sp), LAT_PRICE, bound))
    print("%s: %d frames, the window %s, %d row(s) and %d column(s) panned, %d tube exit(s), %d heavy frame(s), %d "
          "step(s) withheld (%d on level 1), held at most %d%s; bz_camera's span worst %s, mean %s cycles over %d "
          "clean frames (%d with a tick inside; bound %d): %s" % (
              label, tal["frames"], "= bbcourse.Glide's every frame" if sync else "PARTED", tal["rows"], tal["cols"],
              tal["exits"], tal["heavy"], tal["withheld"], tal["side"], tal["held"],
              "; ramp reversals %d" % tal["revs"] if "revs" in tal else "", max(sp) if sp else None,
              "%.0f" % (sum(sp) / len(sp)) if sp else None, len(sp), tal["ticked"], bound,
              "yes" if not fails else "NO"), flush=True)
    return fails, tal


def camera_part(g, art=None):
    """the CAMERA leg (SPEC.md 142.17.10 bonanzaring): every scenario in GLIDE.  -> (fails, tallies)"""
    fails, out = [], {}
    pre, _say = camera_check() if not CAM_ONLY else ([], [])
    if pre:
        return pre, out
    only = CAM_ONLY.get("only")
    for s in camera_scenarios():
        if only and s["name"] not in only:
            continue
        f, out[s["name"]] = camera_replay(g, s, art)
        fails += f
        if fails:
            break
    return fails, out


def camera_verdict(tag, out):
    bad = []
    if out and not any(t["spans"] for t in out.values()):
        bad.append("CAMERA: bz_camera's span was never measured clean")
    if "tmil-route" in out and not out["tmil-route"]["exits"]:
        bad.append("CAMERA tmil-route: no tube exit replayed (guarantee 5 never checked)")
    if "tmil-route" in out and not out["tmil-route"]["heavy"]:
        bad.append("CAMERA tmil-route: no heavy frame (the held check never ran)")
    return bad


PARTS = ("glass", "bench", "trial", "mill", "play", "probe", "tply", "w4", "ground", "camera", "vbench", "vcam")
# PHASE 3 (docs/plans/BOUNCE-BONANZA-SOAK.md): every part on a TEST course, one boot a card - glass on F's own
# course (ROLL, nothing poked); bench on TMIL under the scripted camera, STOPPED at its last needed frame;
# trial and mill ONE stopped run of TMIL's route (its drop's bounces and three boxes, its props); play and
# probe on TMIL; tply a stopped run of TPLY (records laid over the ball: `nodither`'s leg, its 95 undithered
# masks under the tool's 256); w4, ground and camera off scenarios made from the model on TPLY, TCUP, TMIL
TEST_ROUTE = "tmil"                     # the wheel and the ring's course (SPEC.md 142.54)


# ---- the VGA's card (SPEC.md 142.46; plan V3) ----------------------------------------------------------
VGA_PARTS = ("vbench", "vcam")
VGA_BENCH_FRAMES = 400                  # BENCH under the scripted camera: every direction, columns both ways
VGA_GLASS_EVERY = 20                    # ...the rendered frame compared one present in this many
VGA_DEMOS = ("tply", "tmil")           # the camera's motion over the test courses' autopilot routes, logs made
                                        # from the model (142.46.14; phase 3 - TRIAL's and MILL's shipped demos)
VGA_MINMOVE = 5                         # no move of the display shorter than this (the inching, 142.46.14)


def vdecode(g, S):
    """the ENGINE's window in card memory (planes 0 and 1, P = 44, from start S, 64 KB ring): rows of
    2-bit indices, 42 x 8 px a line"""
    p0, p1 = g.m.planes(0, 65536, planes=(0, 1))
    out = []
    for y in range(200):
        row = bytearray(W["vga"])
        for b in range(42):
            o = (RB["vga"] * y + S + b) & 0xFFFF
            a0, a1 = p0[o], p1[o]
            for k in range(8):
                bit = 7 - k
                row[8 * b + k] = ((a0 >> bit) & 1) | (((a1 >> bit) & 1) << 1)
        out.append(bytes(row))
    return out


def vglass(m):
    """MartyPC's last FINISHED frame (the card's own panning applied), 320 x 200 of its 640 x 400 doubled"""
    Wd, Hd, d = m.fbuf()
    return [[bytes(d[((2 * y) * Wd + 2 * x) * 3:((2 * y) * Wd + 2 * x) * 3 + 3]) for x in range(320)]
            for y in range(200)]


def vga_bench(g, ref):
    """BENCH on the VGA under the scripted camera: every presented frame's engine window in card memory
    against the host picture (the roll's SHOWN phases checked against bbcourse.vroll by look()); the glass
    one present in VGA_GLASS_EVERY against the display's 320 px slice at x0 of one of the last three
    frames' pictures; the display inside the window's slack; a NEGATIVE control (the window decoded one
    byte off differs) and a POSITIVE one (the panning took values other than 0) -> (fails, tallies)"""
    m, fails = g.m, []
    m.bp_exec(g.a("bz_launch"))
    g.key("KeyB")
    assert m.wait_stop(60) == "breakpoint", "B did not launch the benchmark"
    g.putb("bz_hvoff", 1)
    g.putb("bz_camscr", 1)
    wk = Walker(g)
    wk.arm()
    t = {"frames": 0, "bad": 0, "glass": 0, "glass_ok": 0, "pans": collections.Counter(), "ctl": 0}
    recent = collections.deque(maxlen=3)
    pal = {}
    while t["frames"] < VGA_BENCH_FRAMES:
        if wk.next() != "pr":
            continue
        S, R0, c0 = g.state()[:3]
        x0, pan = g.w("bz_vx0"), g.b("bz_vpan")
        if pan != x0 & 7 or not c0 * 8 <= x0 <= c0 * 8 + 16:
            fails.append("frame %d: the display x0 %d (pan %d) outside the window's slack at c0 %d" % (
                t["frames"], x0, pan, c0))
        t["pans"][pan] += 1
        got = vdecode(g, S)
        exp = pic_now(g, ref)
        n, box = diff(got, exp)
        t["frames"] += 1
        if n:
            t["bad"] += 1
            if t["bad"] <= 3:
                fails.append("frame %d (S %04X R0 %d c0 %d): %d px of the engine window differ, box %s" % (
                    t["frames"], S, R0, c0, n, box))
        elif not t["ctl"] and t["frames"] > 20 and diff(vdecode(g, S + 1), exp)[0]:
            t["ctl"] = 1                # the negative control: the same window one byte on is NOT the picture
        off = x0 - c0 * 8
        recent.append([r[off:off + 320] for r in exp])
        if t["frames"] % VGA_GLASS_EVERY == 0 and len(recent) == 3:
            gr = vglass(m)
            best = None
            for e in recent:
                if not pal:             # the colours, by majority against the first slice
                    votes = collections.defaultdict(collections.Counter)
                    for y in range(200):
                        for x in range(320):
                            votes[gr[y][x]][e[y][x]] += 1
                    pal.update({c: v.most_common(1)[0][0] for c, v in votes.items()})
                nd = sum(1 for y in range(200) for x in range(320) if pal.get(gr[y][x], 9) != e[y][x])
                best = nd if best is None else min(best, nd)
            t["glass"] += 1
            t["glass_ok"] += best == 0
            if best and t["glass"] - t["glass_ok"] <= 3:
                fails.append("the glass at frame %d: %d px off the nearest of the last three slices (x0 %d)" % (
                    t["frames"], best, x0))
    m.bp_exec()
    g.putb("bz_camscr", 0)              # (stopped at the last present: the poke, then on)
    m.run()
    g.key("Escape")                     # (the benchmark's other 800 frames are not this part's: Esc, the
    vga_home(g, "the benchmark")        # bracket down and its parts dropped)
    return fails, t


def vga_home(g, what):
    """a launch over: the bracket down, its parts dropped, the held-key guard clear"""
    m = g.m
    M.until(m, lambda _: g.b("bz_fs") == 0, "%s: the bracket to end" % what, guest=60)
    M.until(m, lambda _: g.w("bz_cseg") == 0, "%s: its parts dropped" % what, guest=30)
    M.until(m, lambda _: g.b("bz_dkk") == 0, "%s: the held-key guard clear" % what, guest=5)


def vga_cam(g, art=None):
    """THE VGA's CAMERA (SPEC.md 142.46.14) over VGA_DEMOS' shipped demos (V, D: the play's camera, not the
    benchmark's LATTICE): the display's moves - runs of frames it moved - none shorter than VGA_MINMOVE
    (the inching), its step never changing by more than one between two frames but at a full write, and
    every demo to its end -> (fails, tallies)"""
    m, fails, t = g.m, [], {}
    for crs in VGA_DEMOS:
        demo = auto_log(crs)                    # (phase 3: written into bz_rlog, no V)
        m.pause()
        g.write_log(demo)
        m.run()
        M.until(m, lambda _: g.b("bz_dkk") == 0, "the held-key guard", guest=5)
        g.key("KeyD")
        M.until(m, lambda _: g.b("bz_fs") == 1, "%s's demo runs" % crs, guest=60)
        m.pause()
        m.bp_exec(g.a("bz_presented"))
        rows = []
        while True:
            m.run()
            if m.wait_stop(150) != "breakpoint" or (len(rows) > 5 and g.b("bz_fs") == 0):
                break
            rows.append((g.w("bz_vx0"), g.w("bz_R0"), g.b("bz_full"), g.b("bz_vcxm"), g.b("bz_vcym"),
                         g.w("bz_px"), g.w("bz_py"), g.w("bz_vemax"), g.b("bz_mode")))
            if len(rows) > 4000:
                fails.append("%s: the demo did not end in 4,000 frames" % crs)
                break
        m.bp_exec()
        m.run()
        vga_home(g, "%s's demo" % crs)
        moves = []
        for ax, nm in ((0, "across"), (1, "down")):
            d = [rows[i][ax] - rows[i - 1][ax] for i in range(1, len(rows))]
            cur, runs = 0, []
            for i, x in enumerate(d):
                if x:
                    cur += 1
                elif cur:
                    runs.append(cur)
                    cur = 0
            if cur:
                runs.append(cur)
            short = [r for r in runs if r < VGA_MINMOVE]
            if short and os.environ.get("VCAM_DEBUG"):
                ends, cur = [], 0               # (where each short move ends: frame index, and the rows round it)
                for i, x in enumerate(d + [0]):
                    if x:
                        cur += 1
                    elif cur:
                        if cur < VGA_MINMOVE:
                            ends.append(i)
                        cur = 0
                for j in ends[:4]:
                    print("  %s %s short move ending at frame %d of %d: steps %s rows %s" % (
                        crs, nm, j, len(rows), d[max(0, j - 4):j + 3], rows[max(0, j - 2):j + 3]))
            jerks = [i for i in range(1, len(d)) if abs(d[i] - d[i - 1]) > 1
                     and not rows[i + 1][2] and not rows[i][2]]
            if short:
                fails.append("%s %s: %d move(s) shorter than %d frames: %s (the camera inched)" % (
                    crs, nm, len(short), VGA_MINMOVE, short[:8]))
            if jerks:
                fails.append("%s %s: the step changed by more than one at %d frame(s), e.g. frame %d (%+d to %+d)"
                             % (crs, nm, len(jerks), jerks[0], d[jerks[0] - 1], d[jerks[0]]))
                if os.environ.get("VCAM_DEBUG"):
                    for j in jerks[:4]:
                        print("  %s %s jerk at %d: steps %s rows %s" % (crs, nm, j, d[j - 4:j + 3], rows[j - 2:j + 3]))
            moves.append(runs)
        t[crs] = {"frames": len(rows), "across": moves[0], "down": moves[1]}
    return fails, t


def vga_verdict(r):
    bad = list(r["fails"])
    b = r.get("vbench")
    if b and not r["fails"]:
        if b["frames"] < VGA_BENCH_FRAMES:
            bad.append("vbench: %d frames checked, %d wanted" % (b["frames"], VGA_BENCH_FRAMES))
        if not b["ctl"]:
            bad.append("vbench: the negative control never ran (no frame where the window one byte on differed)")
        if not sum(v for k, v in b["pans"].items() if k):
            bad.append("vbench: the panning was 0 on every frame (the pel pan never exercised)")
        if not b["glass"]:
            bad.append("vbench: the glass was never compared")
    c = r.get("vcam")
    if c and not r["fails"]:
        for crs in VGA_DEMOS:
            if crs not in c or not (c[crs]["across"] or c[crs]["down"]):
                bad.append("vcam: %s's demo moved the camera not at all (nothing judged)" % crs)
    return bad


def run(tag, apps=None, src=None, art=None, parts=PARTS):
    """-> {"parts": the parts run, "fails": [...], and the benchmarks' tallies}"""
    sym = symbols(src, art)
    out = {"parts": parts, "fails": []}
    with os88ui.boot(at("build/os8088-360.img"), apps=apps or at("build/bonanza360.img"),
                     machine=MACHINE[tag]) as ui:
        ui.open_drive("B")
        ui.open("BONANZA.O88")
        g = Bz(ui, tag, sym)
        ui.settle()
        if tag == "vga":                        # the VGA's card (SPEC.md 142.46): its own parts
            if "vbench" in parts:
                ref = Ref("cga", course("bench", art=art), art)
                ref.tag = "vga"                 # (the CGA's bytes: the VGA's art is their planar form)
                f, out["vbench"] = vga_bench(g, ref)
                out["fails"] += f
            if "vcam" in parts and not out["fails"]:
                f, out["vcam"] = vga_cam(g, art)
                out["fails"] += f
            return out
        tc = TEST_ROUTE
        if "glass" in parts:                    # (F's own course, pad 0's: ROLL - nothing poked)
            glass(g, Ref(tag, course(crs_name_of(crs_default()).lower()), art), crs_name=None)
        scr = "bz_camscr" in sym                # wave 6b: the eight directions under the scripted camera
        if "bench" in parts:                    # [bz_hvoff] 1 (no heavy rule), [bz_camscr] 1 (SPEC.md 142.17.6.7)
            out["bench"] = bench(g, Ref(tag, course(tc), art), hvoff=1 if "bz_hvoff" in sym else None,
                                 camscr=1 if scr else None, crs=tc, stop=True)
            out["fails"] += out["bench"]["fails"]
            if scr:                             # (the harness byte back to play's 0: its clearing is a cut)
                g.m.pause()
                g.putb("bz_camscr", 0)
                g.m.run()
        if ("trial" in parts or "mill" in parts) and not out["fails"]:
            # ONE run of TMIL's route for both legs (phase 3): its drop's bounces are TRIAL's (the shadow's
            # own box, inside the ball's, THREE boxes - the lift's beside them, on both cards from the route,
            # no poke), its props MILL's; stopped when both legs' frames are checked
            r = bench(g, Ref(tag, course(tc), art), trial=True, mill=True, hvoff=0,
                      camscr=0 if scr else None, crs=tc, stop=True, tpokes=False)
            out["trial"] = out["mill"] = r
            out["fails"] += r["fails"]
        if "play" in parts and not out["fails"]:
            f, out["play"] = mill_play(g, Ref(tag, course(tc), art), tc)
            out["fails"] += f
        if "probe" in parts and not out["fails"]:
            # (on BENCH, a test course since SPEC.md 142.54: its start leaves the window 3 rows under the top
            # clamp, which the lead-in's six frames climb; TMIL's leaves it 51 under, and its windmills' poses
            # sit where the probe's frames are judged - the first soak of phase 3 failed every probe frame there)
            out["fails"] += probe(g, Ref(tag, course("bench"), art), "bench")
        if "tply" in parts and not out["fails"]:     # `nodither`'s leg: records laid over the ball, on TPLY
            out["tply"] = bench(g, Ref(tag, course("tply"), art), hvoff=0 if "bz_hvoff" in sym else None,
                                camscr=0 if scr else None, crs="tply", stop="laid")
            out["fails"] += out["tply"]["fails"]
        if "w4" in parts and not out["fails"]:  # wave 4 (SPEC.md 142.14.14): the props, the blank
            f, out["w4"] = w4_part(g, art)
            out["fails"] += f
        if "ground" in parts and not out["fails"]:    # wave 6 (SPEC.md 142.16.14): the ground line
            f, out["ground"] = ground_part(g, art, only=GROUND_ONLY.get("only"), modes=GROUND_ONLY.get("modes",
                                                                                                    (0,)))
            out["fails"] += f
        if "camera" in parts and not out["fails"]:    # wave 6b (SPEC.md 142.17.10): LATTICE
            f, out["camera"] = camera_part(g, art)
            out["fails"] += f
    return out


def verdict(tag, r):
    if tag == "vga":
        return vga_verdict(r)
    bad = list(r["fails"])
    if "bench" in r:
        b = r["bench"]
        missing = [d for d in DIRS if not b["done"][d]]
        if missing:
            bad.append("directions never checked: %s" % missing)
        if not b["full"]:
            bad.append("the first frame's full write was not checked")
        if not b["controls"] and not b["fails"]:
            bad.append("no diagonal frame for the negative controls")
        if not b["hid"] and not b["fails"]:
            bad.append("no checked frame hid any of the ball behind an occluder record (SPEC.md 142.10.11.3)")
    if "tply" in r and not r["tply"]["fails"]:
        if not r["tply"]["hid"]:
            bad.append("TPLY: no checked frame hid any of the ball behind an occluder record (the `nodither` "
                       "arm's leg, SPEC.md 142.15.13)")
    if "trial" in r and not r["trial"]["fails"]:
        t = r["trial"]
        if not t["shd"]:
            bad.append("TRIAL: no checked frame had the shadow in a box of its own (SPEC.md 142.11.17.2)")
        if not t["b3"]:
            bad.append("TRIAL: no checked frame had three boxes or more (SPEC.md 142.11.17.2)")
        if not t["shdin"]:
            bad.append("TRIAL: no checked frame had the shadow drawn inside the ball's box (SPEC.md 142.11.10.2)")
        if not t["orders"]:
            bad.append("TRIAL: no frame's raster order was checked")
    if "mill" in r and not r["mill"]["fails"]:
        mm = r["mill"]
        for f in MILL_FEATS:
            if f in LOW_FEATS and f not in ("behind",) and "play" not in r:
                continue                        # (the LOW scenario's: judged when the play part runs)
            if not mm["feat"][f] and not (r.get("play") or {}).get(f) and f not in FEAT_OPTIONAL[tag]:
                bad.append("MILL: no checked frame with %s (%d frames had it; SPEC.md 142.12.13.2)" % (
                    f, mm["seen"][f]))
        if not mm["exits"]:
            bad.append("MILL: no tube exit on the route: the footprint-in-the-window check never ran")
        if not mm["orders"]:
            bad.append("MILL: no frame's raster order was checked")
    if "play" in r and not r["fails"]:
        for f in PLAY_FEATS:
            need = FEAT_EACH if f in ("ridebox", "pwait") else 1
            if r["play"].get(f, 0) < need:
                bad.append("MILL play: %d checked frames with %s, at least %d (SPEC.md 142.12.13.2, 142.13.12)" % (
                    r["play"].get(f, 0), f, need))
    # THE RING'S END (SPEC.md 142.13.12): a 3- or 4-word box whose whole rows cross 2000h, checked at least
    # once a card - on BENCH, TRIAL or MILL's benchmarks
    # - on BENCH, TRIAL or MILL's benchmarks, or the MILL play's ring's-end scene (whose spot is the
    # world's: no route passes one, the final pass of wave 3b)
    legs = [r[x] for x in ("bench", "trial", "mill") if x in r]
    legs = [x for i, x in enumerate(legs) if all(x is not y for y in legs[:i])]    # (trial IS mill: one run)
    if (legs or "play" in r) and not r["fails"] and ("bench" in r or "play" in r) and \
            not sum(x.get("wrapck", 0) for x in legs) + (r.get("play") or {}).get("wrapbox", 0):
        bad.append("the ring's end: no checked frame wrote a 3- or 4-word box's whole rows across it "
                   "(%d frames had one; SPEC.md 142.13.12)" % sum(x.get("wraps", 0) for x in legs))
    if "w4" in r and not r["fails"]:
        bad += w4_verdict(tag, r["w4"])
    if "ground" in r and not r["fails"]:
        bad += ground_verdict(tag, r["ground"])
    if "camera" in r and not r["fails"]:
        bad += camera_verdict(tag, r["camera"])
    return bad


# ---- wave 4 (SPEC.md 142.14.14): the props on the glass, and the respawn's blank -------------------
W4_EVERY = 41                       # the W4 replays: one presented frame in this many checked besides the rest
W4_STRETCH = 20                     # PEAK's demo: frames checked inside its hidden stretches, at least (five
                                    # stretches over 0.5 s each, 142.15.10.5: far more frames than this)
MODE_PORT = {"cga": 0x3D8, "herc": 0x3B8}
VBASE = {"cga": 0xB8000, "herc": 0xB0000}


class Loop:
    """The frame loop under breakpoints: EXEC names of the package's (each
    returned by its name) and the card's MODE port (an `io` breakpoint:
    returned 'io', AL the value an OUT wrote).  An io stop is reported at the
    start of the next step (os88marty.breakpoints), so whatever is not an exec
    address is the io one."""

    def __init__(self, g, names, io=None, kernel=()):
        self.g, self.m = g, g.m
        self.ex = {g.a(n): n for n in names}
        self.names = names
        self.tv = g.a("bz_tv")                   # (banks the ball as drawn, before the early step: Bz.look)
        self.ex.setdefault(self.tv, "bz_tv")
        g.pre = None
        self.ex.update({g.m.sym(n): n for n in kernel})     # (KERNEL names: the int 08h handler's sch_isr)
        self.io = io

    def arm(self):
        bps = [{"type": "exec", "addr": a} for a in self.ex]
        if self.io is not None:
            bps.append({"type": "io", "addr": self.io})
        self.m.breakpoints(bps)

    def next(self):
        m = self.m
        while True:
            m.run()
            st = m.wait_stop(60)
            assert st == "breakpoint", "the frame loop stopped reaching its marks (state %r)" % st
            self.r = r = m.regs()
            flat = ((r["cs"] << 4) + r["ip"]) & 0xFFFFF
            if flat == self.tv and self.ex.get(flat) == "bz_tv" and "bz_tv" not in self.names:
                self.g.bank_pre()
                continue
            if flat in self.ex:
                return self.ex[flat]
            return "io"


def load_demo(g, kd):
    """V with [bz_vk] poked to KD - 1: the shipped demo BZD<KD>.BIN in the log (142.14.22 item 7)"""
    m = g.m
    demo = open(os.path.join(ROOT, at("build/bonanza-art"), demo_name(kd)), "rb").read()
    m.pause()
    g.putb("bz_vk", kd - 1)
    m.run()
    M.until(m, lambda _: g.b("bz_dkk") == 0, "the held-key guard", guest=5)
    g.key("KeyV")
    M.until(m, lambda _: bytes(g.read_log(len(demo))) == demo, "V to load BZD%d.BIN" % kd, guest=20)
    return demo


def start_replay(g, log=None, poke=None):
    """R on the held log (LOG written into bz_rlog first when given), stopped at
    the first bz_t0 with POKE (bonanza_phys's poke dict) applied there"""
    m = g.m
    m.pause()
    if log is not None:
        g.write_log(log)
    m.bp_exec(g.a("bz_t0"))
    m.run()
    g.key("KeyR")
    assert m.wait_stop(60) == "breakpoint", "R did not start the replay"
    g.check_base()
    if poke:
        poke_ball(g, poke["gx"], poke["gy"], poke["gz"], poke["gvx"], poke["gvy"], poke["gvz"], air=poke["air"],
                  ztop=poke["ztop"], lvl=poke["lvl"])
        if "bz_onp" in g.sym:
            g.putb("bz_onp", poke.get("onp", 0))
            g.putb("bz_ps", (g.b("bz_ps") & ~4) | (4 if poke.get("onp") else 0))
        for k_, v in (poke.get("extra") or {}).items():
            g.putb("bz_" + k_, v)


def end_replay(g, what):
    m = g.m
    m.bp_exec()
    m.run()
    M.until(m, lambda _: g.b("bz_fs") == 0, "%s to end" % what, guest=60)
    dropped(g, what)


def replay_end(g):
    """at bz_t0: the replay's end (this bz_t0 leaves the bracket)"""
    # (an early step's frame is presented first, bz_t0's `bz_estp` test: the step that ended the run drew its frame)
    return (g.b("bz_goal") or g.b("bz_tout") or not (g.b("bz_rn") or g.w("bz_rruns"))) and not g.b("bz_estp")


def w4_replay(g, ref, label, log=None, poke=None, windows=()):
    """One REPLAY on a wave-4 course, every frame under the
    loop: the card equal to the oracle at bz_presented on every frame that
    FULL-writes (the first and each respawn's cut), the CAPTURE frame (the ball
    holed: gone, its footprint restored, bz_hidn), every lip-out's frame
    (bz_nlip moved: the pop), every frame on which a FLAG's drawn pose changed
    (raised, committed or promoted: [bz_ldrw]), every PAD swap's (bz_mat
    moved) and one frame in W4_EVERY; and THE BLANK (142.14.5.6): the card's
    mode port written with its video-enable bit (08h) CLEAR before every full
    write's first row (bz_row after bz_fullw's entry), still clear at its
    bz_presented, and set again by the next frame's bz_presented.  WINDOWS:
    [(first step, last step)] - wave 5b (SPEC.md 142.15.13): EVERY frame whose
    step ([bz_nstep]) lies in one is checked (`stretch`), and one where the
    oracle draws a GHOST (ball pixels kept through a laid record by the
    checker, Ref.ghosted) counts as `ghost`.  -> (fails, tallies)"""
    tag = g.tag
    start_replay(g, log, poke)
    flags = [r["i"] for r in ref.c.part["props"] if r["kind"] == BB.PK_CHECKPOINT and r["lane"]]
    lp = Loop(g, ("bz_t0", "bz_tf", "bz_presented", "bz_fullw", "bz_row"), io=MODE_PORT[tag])
    lp.arm()
    fails, tal = [], {"frames": 0, "checked": 0, "full": 0, "respawn": 0, "blank": 0, "capture": 0, "lip": 0,
                      "flag": 0, "pad": 0, "stretch": 0, "ghost": 0}
    dark, infull, rowseen, fullfr, lastfull = None, False, False, False, False
    nlip0 = g.w("bz_nlip") if "bz_nlip" in g.sym else 0
    mat0, flags0, hid0 = g.b("bz_mat"), None, 0
    while not fails:
        k = lp.next()
        if k == "io":
            dark = not (lp.r["ax"] & 0x08)
            continue
        if k == "bz_t0":
            if replay_end(g):
                break
            continue
        if k == "bz_fullw":
            infull, rowseen, fullfr = True, False, True
            continue
        if k == "bz_row":
            if infull and not rowseen:
                rowseen = True
                if dark is not True:
                    fails.append("%s frame %d: the full write's first row with the card's video ENABLED (the "
                                 "blank, SPEC.md 142.14.5.6: %s)" % (label, tal["frames"] + 1,
                                                                      "never written" if dark is None else "lit"))
            continue
        if k == "bz_tf":
            continue
        tal["frames"] += 1                    # bz_presented
        fr = tal["frames"]
        why = []
        if fullfr:
            tal["full"] += 1
            tal["respawn"] += fr > 1
            if dark is not True:
                fails.append("%s frame %d: the full write's frame presented with the video ENABLED (the blank, "
                             "SPEC.md 142.14.5.6)" % (label, fr))
            else:
                tal["blank"] += 1
            why.append("full")
        elif lastfull and dark:
            fails.append("%s frame %d: the frame after a full write presented still DARK (bz_unblank, SPEC.md "
                         "142.14.5.6)" % (label, fr))
        lastfull, fullfr, infull = fullfr, False, False
        hid = g.drawn("bz_hid") if "bz_hid" in g.sym else 0
        if hid and not hid0:
            why.append("capture")
        hid0 = hid
        nlip = g.drawn("bz_nlip") + 256 * g.drawn("bz_nlip", 1) if "bz_nlip" in g.sym else 0
        if nlip != nlip0:
            why.append("lip")
        nlip0 = nlip
        lanes = g.lanes()
        fl = tuple(lanes.get(i) for i in flags)
        if flags0 is not None and fl != flags0:
            why.append("flag")
        flags0 = fl
        matd = g.pre[3] if g.pre else g.b("bz_mat")      # (as drawn: the early step may have swapped it since)
        if matd != mat0:
            why.append("pad")
        mat0 = matd
        if windows:
            n_ = g.nd()
            if any(a_ <= n_ <= b_ for a_, b_ in windows):
                why.append("stretch")
        if not why and fr % W4_EVERY:
            continue
        S, R0, c0 = g.state()[:3]
        lk, bad = g.look(ref.c)
        if bad:
            fails.append("%s frame %d (%s) at bz_presented: %s" % (label, fr, "+".join(why) or "every", bad))
            break
        if "capture" in why and not lk.tube:
            fails.append("%s frame %d: the capture frame draws the ball (bz_hidn 0, SPEC.md 142.14.19 item 4)" % (
                label, fr))
        ref.ghosted = 0
        n, box = diff(g.decode(S), ref.picture(R0, c0, lk, g.view()))
        tal["checked"] += 1
        for w in why:
            if w in tal and w not in ("full",):
                tal[w] += 1
        if "stretch" in why and ref.ghosted:
            tal["ghost"] += 1
        if n:
            fails.append("%s frame %d (%s) at bz_presented: card != oracle: %d px, lines %d-%d, x %d-%d" % (
                label, fr, "+".join(why) or "every", n, *box))
    end_replay(g, label)
    return fails, tal


_W4 = {}


def w4_scenarios():
    """THE W4 PART's replays (phase 3, BOUNCE-BONANZA-SOAK.md: no shipped demo and no prototype course), each
    FOUND on the model by bonanzaphys's own wave-4 recipes pointed at a TEST course, once a process:
      tply-route  TPLY's autopilot route as a log (auto_log): both FLAGS raised on the route (MOON's demo's
                  flags), the first full write and its blank, every frame of its w4_windows checked;
      tply-flag   off flag 0 (26, 26) and into a hole FAR from it (w4_cuts): a fall, the RESPAWN on the flag
                  outside the window - a CUT, the respawn's full write, blanked (MOON's demo's pit).  (The
                  hole beside the flag respawns INSIDE the window: no cut, 142.10.8 item 3, no full write);
      tply-pad-N  a ball of another material rolled onto each of TPLY's three pads: the PAD swap;
      cup-128     TCUP's cup from a neighbour at 128: the CAPTURE (PEAK's cup's);
      cup-lip     across TCUP's mouth at the fastest speed under VMAXG that LIPS OUT: the pop;
      (and on tply-route every frame of its w4_windows - no test course hides the ball over a stretch
      past VIS_STEPS, so its runs laying records over the ball, 51 steps: the GHOST's frames.)
    -> {name: dict(name, crs, mat, poke, keys, log, windows, ok, what)}"""
    if _W4:
        return _W4
    import bonanza_phys as P

    def evs(p, *kinds):
        return [e for e in p.events if e[0] in kinds]
    out = {}

    def add(name, crs, mat, poke, keys, what, ok, windows=()):
        out[name] = {"name": name, "crs": crs, "mat": mat, "poke": poke, "keys": keys, "what": what, "ok": bool(ok),
                     "windows": list(windows), "log": make_log(keys, CRS_K[crs], mat) if poke is not None else
                     auto_log(crs)}
    keys, goal = autopilot_keys("tply")
    win, what = w4_windows("tply", keys)
    nwin = sum(b_ - a_ + 1 for a_, b_ in win)
    add("tply-route", "tply", course("tply").ball, None, keys, "TPLY's route, goal at step %s; its %s %s (%d steps)"
        % (goal, what, win, nwin), goal and nwin >= W4_STRETCH, windows=win)
    F0 = P.w4_rec("tply", BB.PK_CHECKPOINT, num=0)[0]
    found = None
    for d in P.DIR8:
        for v in (0, 192, BB.VMAXG):
            for mat in (0, 1, 2):
                ux = (1 if d & BB.K_R else -1 if d & BB.K_L else 0)
                uy = (1 if d & BB.K_D else -1 if d & BB.K_U else 0)
                pk = P.w4_poke("tply", *F0["at"], mat=mat, gvx=ux * v, gvy=uy * v)
                ks = [d] * 400
                p = P.run_keys("tply", mat, pk, ks)
                r = evs(p, "respawn")
                if evs(p, "flag") and r and r[0][2] == tuple(F0["at"]) and p.nfall >= 1:
                    ks = ks[:r[0][1] + 30]
                    if w4_cuts("tply", mat, pk, ks):
                        found = (pk, ks, r[0][1], mat)
                        break
            if found:
                break
        if found:
            break
    add("tply-flag", "tply", found[3] if found else 0, found[0] if found else {}, found[1] if found else [0],
        "off flag 0 %s: a fall FAR from it, respawned ON it at step %s - outside the window, so a CUT (142.10.8 "
        "item 3) on both cards at every pace W4_CUTPACE tries" % (F0["at"], found and found[2]), found)
    for pd in P.w4_rec("tply", BB.PK_PAD):
        mat = (pd["mat"] + 1) % 3
        best = None
        for d in P.DIR8:
            pk = P.w4_poke("tply", *pd["at"], mat=mat)
            ks = [0] * 3 + [d] * 24 + [0] * 12
            p = P.run_keys("tply", mat, pk, ks)
            if p.npad == 1 and not p.nfall and not p.nshat and not p.nstun and p.mat == pd["mat"]:
                best = (pk, ks)
                break
        add("tply-pad-%d" % pd["i"], "tply", mat, best[0] if best else {}, best[1] if best else [0],
            "%s onto the %s pad %s: swapped once" % (BB.MAT_NAMES[mat], BB.MAT_NAMES[pd["mat"]], pd["at"]), best)
    CU = P.w4_rec("tcup", BB.PK_CUP)[0]
    cx, cy = CU["at"]
    c0 = course("tcup")
    cap, lip = None, None
    for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dist in (1, 2):
            if BB.Grid(c0.cga, c0.wcga).cell(cx - ux * dist, cy - uy * dist)[3] != BB.KIND_FLOOR:
                continue
            if cap is None:
                pk = P.w4_poke("tcup", cx - ux * dist, cy - uy * dist, mat=0, gvx=128 * ux, gvy=128 * uy)
                p = P.run_keys("tcup", 0, pk, [0] * 80)
                if evs(p, "cup") and not p.nlip:
                    cap = (pk, [0] * (evs(p, "cup")[0][1] + 4), evs(p, "cup")[0][1])
            if lip is None:
                for v in (256, 240, 224, 208, 192):
                    pk = P.w4_poke("tcup", cx - ux * dist, cy - uy * dist, mat=0, gvx=v * ux, gvy=v * uy)
                    p = P.run_keys("tcup", 0, pk, [0] * 60)
                    lp = evs(p, "lip")
                    if lp and not evs(p, "cup") and p.events[p.events.index(lp[0])][2] > CU["capture"]:
                        lip = (pk, [0] * 60, lp[0][1], v)
                        break
    add("cup-128", "tcup", 0, cap[0] if cap else {}, cap[1] if cap else [0],
        "into TCUP's cup %s at 128: holed out at step %s" % (CU["at"], cap and cap[2]), cap)
    add("cup-lip", "tcup", 0, lip[0] if lip else {}, lip[1] if lip else [0],
        "across TCUP's mouth: LIPPED OUT at step %s (at %s)" % (lip and lip[2], lip and lip[3]), lip)
    _W4.update(out)
    return _W4


W4_CUTPACE = (0.7, 1.0, 1.4)            # tply-flag: the paces (bbcourse.CamRun's SLOW) its respawn must CUT at


def w4_cuts(crs, mat, poke, keys):
    """does the run of KEYS (course CRS, ball MAT, POKE as the replay pokes it) respawn OUTSIDE the window, so
    the respawn's frame is a CUT - 142.10.8 item 3's full write, blanked (142.14.5.6) - on both cards, by
    bbcourse.CamRun's camera at every pace in W4_CUTPACE?  A respawn INSIDE the window is no cut (the boxes
    draw it, 142.10.8 item 3), and the guest's pace is not the model's to the frame, so a respawn the model
    cuts only at one pace is no scenario for W4's `respawn` tally (a full write after the first frame)"""
    import bonanza_phys as P
    c = course(crs)
    for herc in (0, 1):
        for slow in W4_CUTPACE:
            p = P.model(crs, mat, poke)
            r = BB.CamRun(c, herc, p, slow)
            it = iter(keys)

            def st():
                k = next(it, None)
                if k is None:
                    return False
                p.step(k, BB.TILT_KEYS)
            cut = None
            while cut is None and r.frame(st):
                if r.rows[-1]["resp"]:
                    cut = r.rows[-1]["full"]
            if not cut:
                return False
    return True


def w4_windows(crs, keys):
    """the W4 part's every-frame windows on course CRS's run of KEYS: bbcourse's HIDDEN stretches (vis_run +
    vis_stretches, PEAK's demo's moat corridor's subject) - or, on a course that hides the ball over no
    stretch past VIS_STEPS (no test course does), its runs of steps laying records over the ball (vis_run's
    laid pixels): where a ghost can be drawn.  -> ([(first step, last step)], what they are)"""
    c = course(crs)
    vr = BB.vis_run(c, [(k, BB.TILT_KEYS) for k in keys], c.ball)
    win = [(h["a"], h["b"]) for h in BB.vis_stretches(vr)]
    if win:
        return win, "hidden stretches"
    for n_, kind, _op, laid, *_r in vr:
        if laid and kind in ("ground", "air"):
            if win and win[-1][1] == n_ - 1:
                win[-1] = (win[-1][0], n_)
            else:
                win.append((n_, n_))
    return win, "runs of steps laying records over the ball"


def w4_check():
    """the W4 part's host half (--check-reds): every replay found on the model -> (fails, lines)"""
    S = w4_scenarios()
    bad = ["W4 %s: not found on the model (%s)" % (n, s_["what"]) for n, s_ in sorted(S.items()) if not s_["ok"]]
    return bad, ["W4 %s: %s, %s, %d steps: %s" % (n, s_["crs"], BB.MAT_NAMES[s_["mat"]], len(s_["keys"]), s_["what"])
                 for n, s_ in sorted(S.items())]


def w4_part(g, art=None):
    """THE W4 PART (phase 3: w4_scenarios' replays, every one on a TEST course, a log made from the model -
    MOON's and PEAK's shipped demos and PEAK's cup are gone), each through w4_replay: TPLY's route (the
    flags raised), off flag 0 into the hole (the respawn's blanked full write), TPLY's pads (the swaps),
    TCUP's capture and lip-out; TPLY's route with every frame of its w4_windows checked (the ghosts)
    -> (fails, tallies by replay)"""
    fails, out = [], {}
    for name, s_ in sorted(w4_scenarios().items()):
        if fails:
            break
        if not s_["ok"]:
            fails.append("W4 %s: the model found no such replay (bonanza_ring --check-reds)" % name)
            continue
        f, out[name] = w4_replay(g, Ref(g.tag, course(s_["crs"]), art), "%s W4 %s" % (g.tag, name), log=s_["log"],
                                 poke=s_["poke"] or None, windows=s_["windows"])
        print("%s W4 %s: %s" % (g.tag, name, ", ".join("%s %d" % kv for kv in sorted(out[name].items()) if kv[1])),
              flush=True)
        fails += f
    return fails, out


def w4_verdict(tag, out):
    """the W4 part's coverage: every kind it exists to see, seen and checked (phase 3: summed over its
    replays - the route's flags, the hole's respawn, the pads, the cup's capture and lip-out, TMIL's
    stretches and a ghost in them)"""
    bad = []
    if not out:
        return bad
    tot = {}
    for t in out.values():
        for k, v in t.items():
            tot[k] = tot.get(k, 0) + v
    for k, need in (("capture", 1), ("lip", 1), ("flag", 1), ("pad", 1), ("full", 1), ("respawn", 1)):
        if tot.get(k, 0) < need:
            bad.append("W4: %d %s frame(s) checked over its replays, at least %d (SPEC.md 142.14.14 bonanzaring)" % (
                tot.get(k, 0), k, need))
    if tot.get("blank", 0) < tot.get("full", 0):
        bad.append("W4: %d of %d full writes blanked" % (tot.get("blank", 0), tot.get("full", 0)))
    p = out.get("tply-route")                   # wave 5b: the windows, and a ghost drawn in them
    if p is not None:
        if p.get("stretch", 0) < W4_STRETCH:
            bad.append("W4 TPLY's route: %d frame(s) checked inside its windows, at least %d (SPEC.md "
                       "142.15.13 bonanzaring)" % (p.get("stretch", 0), W4_STRETCH))
        if not p.get("ghost"):
            bad.append("W4 TPLY's route: no checked frame in its windows drew a GHOST (the ball's pixels "
                       "kept through a laid record by the checker, SPEC.md 142.15.10.1)")
    return bad


# ---- the red arms and their private trees ----------------------------------------
def part_fmt(o88=None):
    """the format the SHIPPED build's parts are packed in, 'lz4' or 'lzb': the
    parts TABLE's format byte (OP_T_FMT, os88pkg's PART_FMT_AT) read out of
    build/bonanza.o88 (O88 another package).  Every private tree a row builds
    packs its parts in it (SPEC.md 142.15.9), never in os88pkg's default, so a
    red arm runs the decoder the shipped package runs (LZB, or the
    format a single-format COMPRESS= kernel forces)"""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import os88pkg
    with open(o88 or os.path.join(ROOT, at("build/bonanza.o88")), "rb") as f:
        img = os88pkg.image_unwrap(f.read())
    t, _gran = os88pkg.part_table(img)
    if t is None:
        raise SystemExit("bonanza rows: %s carries no part table (`make bonanzadisk`)" % (o88 or "build/bonanza.o88"))
    return "lz4" if img[t + os88pkg.PART_FMT_AT] == 0 else "lzb"


def dict_args(art, fmt):
    """the Makefile's BZPARTDEEP (SPEC.md 20.12.7.6) and BZPARTDICT (SPEC.md 142.37.16, 20.12.7.7): LZB's
    deep parse, and course rows 0 .. (each BZ<K>.BIN in ART) packed against THE KIT's BZKDICT.BIN - so an
    unpatched red tree's package is build/bonanza.o88 byte for byte (both were missing until 2026-11-29)"""
    if fmt != "lzb":
        return []
    d = os.path.join(art, "BZKDICT.BIN")
    out, k = ["--part-deep"], 0
    if not os.path.exists(d):
        return out
    while os.path.exists(os.path.join(art, "BZ%d.BIN" % k)):
        out += ["--part-dict", "%d=%s" % (k, d)]
        k += 1
    return out


def build_tree(td, patches, size=360, src0=None, art=None, name="bonanza", appdata=True, extra=(), fmt=None):
    """apps/bonanza/ copied into TD, PATCHES [(file, old, new), ...] applied
    (each OLD must occur exactly once - a red arm whose anchor moved says so),
    and the package and a floppy of SIZE KB built there from the current art -
    with SYSTEM\\APPDATA as the Makefile's bonanza*.img recipes build it
    ($(APPDATAFOLDER), SPEC.md 142.14.3.3) unless APPDATA is False (the
    `noappdata` red arm's image), and EXTRA more os88disk.py operands
    ('[DIR/..:]PATH').  The parts are packed in FMT, by default the shipped
    build's (part_fmt, SPEC.md 142.15.9).  -> (source dir, image)."""
    src = os.path.join(td, name)
    shutil.copytree(src0 or os.path.join(ROOT, "apps", "bonanza"), src)
    patch_tree(src, patches)
    art = art or at("build/bonanza-art")
    binp, o88, img = (os.path.join(td, n) for n in ("bonanza.bin", "BONANZA.O88", "%s%d.img" % (name, size)))
    assemble(src, art, binp)
    shell = shell_part(td, src, art, binp)      # wave 8a (142.19.2): LINKED against this tree's package
    fams = fam_parts(td, src, art)              # wave 9 (142.25.6.2): ...and so is every family part
    vga = vga_part(td, src, art)                # SPEC.md 142.46.6: ...and the VGA's part
    ld = load_part(td, src, art)                # SPEC.md 142.60: ...and the load part
    tst = test_part(td, src, art)               # SPEC.md 142.26.6.2: ...and the BZDEV build's test part
    subprocess.run(["python3", "tools/os88pkg.py", "--compress-if=lz4", binp, "-o", o88]
                   + part_args(art, src, shell, fams, vga, tst, ld)
                   + ["--part-compress", fmt or part_fmt()] + dict_args(art, fmt or part_fmt())
                   + (["--part-alias"] if "--part-alias" in open(
                       os.path.join(ROOT, "tools", "os88pkg.py")).read() else []), cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run(["python3", "tools/os88disk.py", "-o", img, "--size", str(size), o88] + list(extra)
                   + (["--folder", "SYSTEM/APPDATA"] if appdata else []), cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    return src, img


def disk(td, files=(), size=360, appdata=True, name="bz", o88=None):
    """a floppy of SIZE KB holding the SHIPPED build/bonanza.o88 (the same
    package bonanzadisk ships; O88 another, a red tree's), FILES more os88disk.py operands
    ('[DIR/..:]PATH': a row's hostile BONANZA.DAT or demo files), and
    SYSTEM\\APPDATA unless APPDATA is False.  -> its path"""
    img = os.path.join(td, "%s%d.img" % (name, size))
    subprocess.run(["python3", "tools/os88disk.py", "-o", img, "--size", str(size), o88 or at("build/bonanza.o88")]
                   + list(files) + (["--folder", "SYSTEM/APPDATA"] if appdata else []), cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    return img


def disk_b(ui):
    """B:'s Disk window, raised: the ACTING one when [fm_vinst] still names a
    live instance, else the newest visible file window showing drive B.
    After W and L the chooser leaves [fm_vinst] naming BONANZA's instance, and
    once that window closes os88ui.disk_window() raises (the final pass of
    wave 4: bonanzaexit and bonanzademo's double-click legs)"""
    try:
        return ui.raise_window(ui.disk_window())
    except os88ui.UIError:
        pass
    for w in reversed(ui.windows()):
        fs = ui.fs_of(w)
        if fs is not None and fs[0] == 1 and w.visible:
            return ui.raise_window(w)
    raise os88ui.UIError("no Disk window shows B: (open: %r)" % (ui.titles(),))


def patch_tree(src, patches):
    for f, old, new in patches:
        p = os.path.join(src, f)
        t = open(p).read()
        assert t.count(old) == 1, "the red anchor in %s moved (%d matches): re-anchor the red arm" % (
            f, t.count(old))
        open(p, "w").write(t.replace(old, new))


def assemble(src, art, binp):
    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                    "-I", art + "/", "-o", binp, os.path.join(src, "bonanza.asm")], cwd=ROOT, check=True)


def shell_part(td, src, art, binp):
    """wave 8a (SPEC.md 142.19.2): a tree's SHELL PART, linked against ITS
    package (tools/pxlink.py against BINP: the part's stamp is that package's
    image and bss, so a red arm that moves a byte gets a part that fits it)
    and assembled from the tree's bzshell.asm.  -> its path, or None for a
    tree with no shell part (an earlier wave's)"""
    if not os.path.exists(os.path.join(src, "bzshell.asm")):
        return None
    inc = os.path.join(td, "bzlink-inc")
    os.makedirs(inc, exist_ok=True)
    subprocess.run(["python3", "tools/pxlink.py", binp, "--src", os.path.join(src, "bonanza.asm"), "-I",
                    os.path.join(ROOT, "apps") + "/", "-I", src + "/", "-I", art + "/"] + pxdefs() + ["--prefix", "BZL", "--consts",
                    "BZ", "-o", os.path.join(inc, "bzlink.inc")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    out = os.path.join(td, "bzshell.bin")
    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                    "-I", inc + "/", "-I", art + "/", "-o", out, os.path.join(src, "bzshell.asm")], cwd=ROOT, check=True)
    return out


def vga_part(td, src, art):
    """SPEC.md 142.46.6: a tree's VGA PART, BZVGA.BIN, assembled from the tree's
    bzvga.asm against the bzlink.inc shell_part wrote for the tree's package.
    -> its path, or None for a tree with none (an earlier wave's)"""
    inc = os.path.join(td, "bzlink-inc")
    if not os.path.exists(os.path.join(src, "bzvga.asm")) or not os.path.exists(os.path.join(inc, "bzlink.inc")):
        return None
    out = os.path.join(td, "bzvga.bin")
    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                    "-I", inc + "/", "-I", art + "/", "-o", out, os.path.join(src, "bzvga.asm")], cwd=ROOT, check=True)
    return out


def load_part(td, src, art):
    """SPEC.md 142.60: a tree's LOAD PART, BZLOAD.BIN, assembled from the tree's
    bzload.asm (with its bzcexp.inc, bzherc.inc, bzdat.inc and bzballgen.inc: a red arm
    that patches one of them gets a part that carries it) against the
    bzlink.inc shell_part wrote for the tree's package.  -> its path, or None
    for a tree with none (an earlier one's)"""
    inc = os.path.join(td, "bzlink-inc")
    if not os.path.exists(os.path.join(src, "bzload.asm")) or not os.path.exists(os.path.join(inc, "bzlink.inc")):
        return None
    out = os.path.join(td, "bzload.bin")
    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                    "-I", inc + "/", "-I", art + "/", "-o", out, os.path.join(src, "bzload.asm")], cwd=ROOT, check=True)
    return out


def after_shell(src=None):
    """the part rows AFTER the shell's (SPEC.md 142.19.2): the pathway's (wave
    8b, 142.19.5), the title's two (SPEC.md 142.23), (wave 9, 142.25.6.2)
    one a family, (SPEC.md 142.46.6) the VGA part's, and in the BZDEV=1 build
    (SPEC.md 142.26.6.2) the TEST part's, the last, where SRC's package carries
    them"""
    asm = open(os.path.join(src or os.path.join(ROOT, "apps", "bonanza"), "bonanza.asm")).read()
    if "BZ_P_FBUN" in asm:                      # 142.25.6.9: a row a FETCH family, and the bundle's
        nf = BB.fam_nrows()
    else:
        nf = ("BZ_P_FAM" in asm) * len(BB.FAMILIES)
    return ("BZ_P_PATH" in asm) + 2 * ("BZ_P_TITLE" in asm) + ("BZ_P_KIT" in asm) + nf \
        + ("BZ_P_VGA" in asm) + ("BZ_P_LOAD" in asm) \
        + (DEV and "BZ_P_TEST" in asm)          # (142.37: the kit; 142.46.6: the VGA's part; 142.26.6.2)


def test_part(td, src, art):
    """SPEC.md 142.26.6.2: a BZDEV tree's TEST PART, BZTEST.BIN, assembled from the
    tree's bztest.asm against the bzlink.inc shell_part wrote for the tree's
    package.  -> its path, or None (a shipped-build process, or a tree with none)"""
    inc = os.path.join(td, "bzlink-inc")
    if not DEV or not os.path.exists(os.path.join(src, "bztest.asm")) or not os.path.exists(os.path.join(inc, "bzlink.inc")):
        return None
    out = os.path.join(td, "bztest.bin")
    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                    "-I", inc + "/", "-I", art + "/", "-o", out, os.path.join(src, "bztest.asm")], cwd=ROOT, check=True)
    return out


def fam_parts(td, src, art):
    """wave 9 (SPEC.md 142.25.6.2): a tree's FAMILY PARTS, bbcourse.FAMILIES' order,
    each assembled from the tree's fam/<name>.asm against the bzlink.inc
    shell_part wrote for the tree's package (its stamp that package's).  -> the
    paths, or None for a tree with no family rows (an earlier wave's); a tree
    with the RESIDENT BUNDLE (SPEC.md 142.25.6.9) gets the ROWS' files instead,
    the fetch families' parts and the bundle (bbcourse.fam_bundle)"""
    inc = os.path.join(td, "bzlink-inc", "bzlink.inc")
    if not os.path.exists(os.path.join(src, "bzfam.inc")) or not os.path.exists(inc):
        return None
    out = []
    for f in BB.FAMILIES:
        o = os.path.join(td, "bzf-%s.bin" % f["name"])
        subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I", src + "/",
                        "-I", os.path.dirname(inc) + "/", "-I", art + "/", "-o", o,
                        os.path.join(src, "fam", f["name"] + ".asm")], cwd=ROOT, check=True)
        out.append(o)
    if "BZ_P_FBUN" in open(os.path.join(src, "bonanza.asm")).read():
        byname = dict((f["name"], open(p, "rb").read()) for f, p in zip(BB.FAMILIES, out))
        bun = os.path.join(td, BB.FBUN_FILE)
        with open(bun, "wb") as fo:             # (the balls at its head, SPEC.md 142.25.5.2)
            fo.write(BB.fam_bundle(byname, BB.fam_balls(art)) if "BZ_BALB" in open(os.path.join(src, "bonanza.asm")).read()
                     else BB.fam_bundle(byname, None))
        out = [p for f, p in zip(BB.FAMILIES, out) if f in BB.FAM_FETCH] + [bun]
    return out


def part_args(art, src=None, shell=None, fams=None, vga=None, tst=None, ld=None):
    """The --part list in the Makefile's BZ_PARTS order (SPEC.md 142.11.3.1):
    rows 0 - 2 the rubber, steel and glass balls (before SPEC.md 142.25.5.2:
    the bundle carries them since), then course K's one part
    (bzcourse.inc's BZ_NCRS of them), then - where SRC's package carries
    them - the sound part and one part a song (SPEC.md 142.20.3)."""
    n = int(re.search(r"^BZ_NCRS\s+equ\s+(\d+)", open(os.path.join(art, "bzcourse.inc")).read(), re.M).group(1))
    asm = open(os.path.join(src or os.path.join(ROOT, "apps", "bonanza"), "bonanza.asm")).read()
    files = ([] if "BZ_BALB" in asm else list(A.BALL_FILES)) + ["BZ%d.BIN" % k for k in range(n)]  # (the balls
                                                # ride the bundle since SPEC.md 142.25.5.2)
    lst = os.path.join(art, "bzcrs2.lst")       # SPEC.md 142.30.4.4: the two-part courses' WORLD parts (an
    if os.path.exists(lst):                     # older art's: none since 142.30.5's one part, no file)
        files += open(lst).read().split()
    if "%rep BZS_NSONG" in asm:                 # (the song rows, until SPEC.md 142.50.3 put each song in its
        ns = int(re.search(r"^BZS_NSONG\s+equ\s+(\d+)", open(os.path.join(art, "bzsnd.inc")).read(),
                           re.M).group(1))      # course part; the sound part's row until 142.50.2's bundle)
        files += (["BZSND.BIN"] if "BZ_P_SND: BZSND.BIN" in asm else []) + ["BZM%d.BIN" % i for i in range(ns)]
    if os.path.exists(os.path.join(art, "bzdemo.lst")):     # the shipped demos named by course (SPEC.md
        files += open(os.path.join(art, "bzdemo.lst")).read().split()   # 142.14.7.4), bbcourse's row order
    elif "BZ_NDEMO" in asm:                     # wave 4: one shipped demo a course but BENCH, after the
        files += ["BZD%d.BIN" % k for k in range(1, n)]     # songs (an older tree's: by K, 142.14.22 item 7)
    if os.path.exists(os.path.join(art, "bzparts.lst")):   # SPEC.md 142.58.36: BZ_CRS_MAX course rows and
        files = open(os.path.join(art, "bzparts.lst")).read().split()   # BZ_CRS_MAX demo rows, RESERVED past
    out = []                                                            # the list's (BZRES.BIN)
    zs = "BZR_ZPAD" in asm                      # SPEC.md 142.14.7.7: the demos ship as STREAMS, bbdemoz's .BZZ
    if zs:                                      # beside the art's BZR1 logs (written here when the art is
        import bbdemoz                          # newer than them: idempotent, a rename a file)
        bbdemoz.write_art(art)
        dl = set(open(os.path.join(art, "bzdemo.lst")).read().split())
        files = [bbdemoz.zname(f) if f in dl else f for f in files]
    for p in files:
        out += ["--part", os.path.join(art, p)]
    if "BZ_P_SHELL" in asm:                     # wave 8a (142.19.2): the shell part, the tree's own link
        out += ["--part", shell or at("build/bzshell.bin")]
    if "BZ_P_PATH" in asm:                      # wave 8b (142.19.5): the pathway
        out += ["--part", os.path.join(art, "BZPATH.BIN")]
    if "BZ_P_TITLE" in asm:                     # SPEC.md 142.23: the title and its demos, the last rows
        out += ["--part", os.path.join(art, "BZTITLE.BIN"), "--part", os.path.join(art, "BZTDEMO.BZZ" if zs
                                                                                    else "BZTDEMO.BIN")]
    if "BZ_P_KIT" in asm:                       # SPEC.md 142.37: the kit, after the title's rows
        out += ["--part", os.path.join(art, "BZKIT.BIN")]
    if "BZ_P_FBUN" in asm:                      # 142.25.6.9: the family ROWS - the fetch families' and
        for p in fams or BB.fam_partfiles(at("build")):     # the RESIDENT BUNDLE, the last
            out += ["--part", p]
    elif "BZ_P_FAM" in asm:                     # wave 9 (142.25.6.2): the family parts, the last rows
        for i, f in enumerate(BB.FAMILIES):
            out += ["--part", fams[i] if fams else at("build/bzf-%s.bin" % f["name"])]
    if "BZ_P_VGA" in asm:                       # SPEC.md 142.46.6: the VGA's part, the last row
        out += ["--part", vga or at("build/bzvga.bin")]
    if "BZ_P_LOAD" in asm:                      # SPEC.md 142.60: the load part, after the VGA's
        out += ["--part", ld or at("build/bzload.bin")]
    if DEV and "BZ_P_TEST" in asm:              # SPEC.md 142.26.6.2: ...but the BZDEV build's last is its
        out += ["--part", tst or at("build/bztest.bin")]    # TEST part (code: no --part-data)
    return out + data_parts(out, art)


def data_parts(parts, art):
    """the --part-data marks the Makefile gives (os88pkg, SPEC.md 20.3.3): every part out of the ART tree -
    the courses, their world parts, the demos, the pathway, the title and the kit - is DATA, whose bytes can
    spell a far call into the kernel by chance (ROLL's did); the shell, the families, the bundle and the VGA
    part are code, and the gate keeps them.  [] for an os88pkg without the flag"""
    if "--part-data" not in open(os.path.join(ROOT, "tools", "os88pkg.py")).read():
        return []
    art = os.path.realpath(art)
    out = []
    for i in range(0, len(parts), 2):
        if parts[i] == "--part" and os.path.dirname(os.path.realpath(parts[i + 1])) == art:
            out += ["--part-data", parts[i + 1]]
    return out


def check_reds(reds, label):
    """the HOST half of a red arm: every patch's anchor is still there once, and
    the broken copy ASSEMBLES (nasm -w+error into a temporary file).  -> lines
    (in the arms' order; the arms are independent - each its own copy of the
    tree - so they run BB.jobs_default() at once, threads over nasm; the first
    arm in that order that fails is the one raised)"""
    import concurrent.futures
    art = at("build/bonanza-art")

    def one(item):
        name, patches = item
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "bonanza")
            shutil.copytree(os.path.join(ROOT, "apps", "bonanza"), src)
            try:
                patch_tree(src, patches)
            except AssertionError as e:
                raise AssertionError("%s --red %s: %s" % (label, name, e))
            assemble(src, art, os.path.join(td, "bonanza.bin"))
            if any(f == "bztest.asm" for f, _o, _n in patches):     # SPEC.md 142.26.6.2: an arm in the
                shell_part(td, src, art, os.path.join(td, "bonanza.bin"))   # TEST PART assembles it too,
                assert test_part(td, src, art), "%s --red %s: the test part is the BZDEV build's" % (label, name)
            if any(f in LOAD_SRCS for f, _o, _n in patches):        # SPEC.md 142.60: ...and one in the
                shell_part(td, src, art, os.path.join(td, "bonanza.bin"))   # LOAD PART assembles that
                assert load_part(td, src, art), "%s --red %s: no load part" % (label, name)
            fp = sorted({f for f, _o, _n in patches if f.startswith("fam/")})
            for f in fp:                        # story 9.8: an arm whose code is a FAMILY PART's - each
                fams = [n["name"] for n in BB.FAMILIES]     # part that includes the patched file assembled,
                for nm in fams:                 # against this build's bzlink.inc (the package is the same)
                    pa = os.path.join(src, "fam", nm + ".asm")
                    if f != "fam/%s.asm" % nm and '"%s"' % f not in open(pa).read():
                        continue
                    subprocess.run(NASM + ["-f", "bin", "-w+error", "-I", os.path.join(ROOT, "apps") + "/", "-I",
                                    src + "/", "-I", art + "/", "-o", os.path.join(td, "part.bin"), pa],
                                   cwd=ROOT, check=True)
            return "%s --red %s: anchors found, the broken copy assembles (%d bytes%s)" % (
                label, name, os.path.getsize(os.path.join(td, "bonanza.bin")),
                ", and its family part" if fp else "")
    with concurrent.futures.ThreadPoolExecutor(max_workers=BB.jobs_default()) as ex:
        futs = [ex.submit(one, it) for it in sorted(reds.items())]
        return [f.result() for f in futs]


# the pass's six map stores (bz_wprect.col and .sl, the CGA's and the Hercules' column writers' block heads
# and tails): `mapskip` leaves each out
MAPSKIP = [
    ("    mov [bx], si                ; ...into the map\n    add si, [bp + 8]            ; SI",
     "    nop                         ; RED mapskip\n    nop\n    add si, [bp + 8]            ; SI"),
    ("    mov si, [si]\n    mov [bx], si\n    jmp short .s2\n",
     "    mov si, [si]\n    nop                         ; RED mapskip\n    nop\n    jmp short .s2\n"),
    ("    mov si, [ds:bp]             ; the block's pose word (BP would be SS's)\n"
     "    mov [bx], si                ; ...into the map\n",
     "    mov si, [ds:bp]             ; the block's pose word (BP would be SS's)\n"
     "    nop                         ; RED mapskip\n    nop\n"),
    ("    inc cx\n    mov si, [ds:bp]\n    mov [bx], si\n    jmp short .disp\n",
     "    inc cx\n    mov si, [ds:bp]\n    nop                         ; RED mapskip\n    nop\n    jmp short .disp\n"),
    (".blk:\n    mov si, [ds:bp]\n    mov [bx], si\n.c2:\n",
     ".blk:\n    mov si, [ds:bp]\n    nop                         ; RED mapskip\n    nop\n.c2:\n"),
    ("    inc cx\n    mov si, [ds:bp]\n    mov [bx], si\n    jmp short .c1\n",
     "    inc cx\n    mov si, [ds:bp]\n    nop                         ; RED mapskip\n    nop\n    jmp short .c1\n"),
]
COLFIRST_TV = ("    mov bx, BZ_PWHEEL * 4       ; (the wheel's part: appended, so the wave-2\n"
               "bz_tv:                          ; parts keep their numbers)\n    call bz_mark\n")
COLFIRST_COL = (".lit:\n    cmp byte [bz_vga], 0        ; (the VGA's column went with its rows)\n    jne bz_tb\n"
                "    mov ax, [bz_dc]\n    or ax, ax\n    jz bz_tb\n")
REDS = {
    # the entering column moving right: the window's column W (not W - 1)
    "colright": [("bzgame.inc", "    add ax, [bz_W]              ; moving right: the right edge's\n    dec ax\n",
                  "    add ax, [bz_W]              ; moving right: the right edge's\n")],
    # the entering column before the retrace and the flip: the same bytes in the end
    "colfirst": [("bzgame.inc", COLFIRST_TV, COLFIRST_TV +
                  "    cmp byte [bz_full], 0\n    jne .redskip\n    mov ax, [bz_dc]\n    or ax, ax\n"
                  "    jz .redskip\n    mov ax, [bz_c0n]\n    js .redl\n    add ax, [bz_W]\n    dec ax\n"
                  ".redl:\n    xor bx, bx\n    mov cx, [bz_H]\n    call bz_col\n.redskip:\n"),
                 ("bzgame.inc", COLFIRST_COL, ".lit:\n    jmp bz_tb\n")],
    # every frame counted late: the bz_rlate assertion's own red
    "late": [("bzgame.inc", "bz_presented:\n    call bz_mark\n",
              "bz_presented:\n    call bz_mark\n    inc word [bz_late]\n")],
    # SPEC.md 142.9 item 6's order undone: a box at window row 0 takes the WHOLE column first
    # (still flagged a row-0 box, so bz_latechk times it from line 0 and sees the beam overtake it)
    "row0": [("bzgame.inc", "    inc ax\n    mov byte [bz_row0], 1\n.mono:\n",
              "    inc ax\n    mov byte [bz_row0], 1\n    mov ax, [bz_H]              ; RED row0: the whole column first\n"
              ".mono:\n")],
    # the occluder pass skipped: the ball is drawn over what should hide it
    "occ": [("bzvideo.inc", "bz_occ:\n    cmp byte [bz_ogate], 0\n",
             "bz_occ:\n    ret                         ; RED occ\n    cmp byte [bz_ogate], 0\n")],
    # the shadow composed into its own box only (group 1), never into the ball's
    "shadow": [("bzvideo.inc", "    cmp byte [bz_snv], 0\n    je .ball\n    mov ax, [bz_spy]\n",
                "    cmp byte [bz_snv], 0\n    je .ball\n    cmp byte [si + 18], 1       ; RED shadow: its own box only\n"
                "    jne .ball\n    mov ax, [bz_spy]\n")],
    # every box before any column row (the splits all 0, the column after the last box)
    "boxfirst": [("bzgame.inc", "    mov cx, [bz_csp]\n    ret\n.whole:\n",
                  "    xor cx, cx                  ; RED boxfirst: no column row before any box\n"
                  "    mov [bz_csp], cx\n    mov [bz_csp + 2], cx\n    mov [bz_csp + 4], cx\n"
                  "    mov [bz_csp + 6], cx\n    ret\n.whole:\n")],
    # one bit of bz_hgen's output flipped: BZ_HTAB[0][55h], solid cyan on an even line
    "htab": [("bzherc.inc", "    xor al, bh                  ; AL = b ^ ((b ^ P) & m)\n    mov [di], al\n",
              "    xor al, bh                  ; AL = b ^ ((b ^ P) & m)\n    cmp di, bz_boxbuf + 55h     ; RED htab\n"
              "    jne .redh\n    xor al, 1\n.redh:\n    mov [di], al\n")],
    # bz_latechk on the first box only (both of its checks skipped for every later box)
    "late2": [("bzgame.inc", ".t:\n    inc dh\n",
               ".t:\n    or di, di                   ; RED late2: the first box only\n    jnz .wr\n    inc dh\n")],
    # the occluder pass run once per box (inside the compose loop) instead of once a frame
    "pass2": [("bzgame.inc", "    call bz_boxc                ; the course, the shadow, the sprite\n"
               "    add si, BZ_BOXD\n    loop .comp\n    call bz_occ ",
               "    call bz_boxc                ; the course, the shadow, the sprite\n"
               "    call bz_occ                 ; RED pass2: a walk a box\n"
               "    add si, BZ_BOXD\n    loop .comp\n    nop                         ;")],
    # wave 3 (SPEC.md 142.12.13.2).  The contact choice and the wheel's box test both taken
    # out: a due lane beside the ball is the wheel's, committed over the ball's box
    "contact": [("bzwheel.inc", "    call bz_lfoot               ; ...a contact candidate ...\n    jnc .wheel\n",
                 "    call bz_lfoot               ; ...a contact candidate ...\n"
                 "    jmp .wheel                  ; RED contact: never a contact, always the wheel's\n"),
                # ...and the wheel's box filter (SPEC.md 142.12.4.2, the review's W1) gone with it, or
                # the wheel would drop every such candidate and the arm stay green
                ("bzwheel.inc", "    call bz_wboxm               ; meeting a box: never the wheel's\n    jnc .pk\n",
                 "    jmp short .pk               ; RED contact: no box filter\n")],
    # a WAITING contact lane's map words synced anyway: a box draws its new pose
    # inside, and the old stays on the card outside it
    "defer": [("bzwheel.inc", "    jnc .wheel\n    inc byte [bz_ccnt]\n",
               "    jnc .wheel\n    push ax                     ; RED defer: every contact candidate synced\n"
               "    mov al, [bz_ltru + bx]\n    call bz_lsync\n    pop ax\n    inc byte [bz_ccnt]\n")],
              # (the finish clock's block, whose `jmp short .next` these 9 bytes once put past the short
              # reach, is out of line since the 2026-11-28 speed pass: no second patch)
    # wave 3b (SPEC.md 142.13.12).  The RIDE BOX composed without the slab's layer under the ball (bz_pblit
    # skipped when the platform's box merged into the ball's group): the card loses the slab under the ball
    "ridebox": [("bzvideo.inc", "    cmp byte [bz_pov], 0\n    jne .shadow\n    call bz_pblit\n",
                 "    cmp byte [bz_pov], 0\n    jne .shadow\n    cmp byte [bz_ctype], 2       ; RED ridebox: no slab "
                 "under a ride box\n    jne .rpb\n    cmp word [bz_cgr], 0\n    je .shadow\n.rpb:\n    call bz_pblit\n")],
    # the wait's "never two running" taken out: the slab waits on EVERY crowded frame, its drawn line falls
    # behind, and the box drawn at the PWAIT scene's end is past 30 lines (past BZ_BOXL: the box-size check)
    "pwait2": [("bzwheel.inc", "    mov al, [bz_pylp]           ; (which WAITS a frame - never two running,\n",
                "    xor al, al                  ; RED pwait2: it waits two running\n")],
    # the whole-row path taken on a row that crosses the ring's end (bz_boxw's block tail no longer stops
    # there): the crossing row written down the unrolled block, past 2000h
    "fastwrap": [("bzvideo.inc", "    cmp di, bp\n    ja .fx                      ; (it crosses the ring's end, or is past it)\n",
                  "    nop                         ; RED fastwrap: no crossing test\n")],
    # the pass's map store left out (every `mov [bx], si` of bz_wprect and its column writers): a whole
    # commit's map keeps the old pose - oracle check 5
    "mapskip": [("bzwheel.inc", o, n) for o, n in MAPSKIP],
    # the pass's row-at-a-time path (a column across the ring's end) without its mask: the rows past 2000h
    # land in the wrong bank (the review of wave 3b, P1) - a `wrapcommit` frame, MILL's post 4 on the Hercules
    "wrapmask": [("bzwheel.inc", "    push ax\n    and di, 1fffh\n    call word [bp + 18]\n",
                  "    push ax                     ; RED wrapmask: no mask\n    call word [bp + 18]\n")],
    # the platform (the lift) always UNDER the ball
    "padfront": [("bzwheel.inc", "    cmp ax, cx\n    jge .out\n    mov byte [bz_pov], 1\n",
                  "    cmp ax, cx\n    jge .out\n    mov byte [bz_pov], 0        ; RED padfront: never over\n")],
    # the blank left out: the mode port written with its enable bit SET at a full write (the W4 replays)
    "noblank": [("bzgame.inc", "    mov al, 22h\n    mov byte [bz_blk], 1\n",
                 "    mov al, 2ah                 ; RED noblank: the video left enabled\n    mov byte [bz_blk], 1\n")],
    # wave 5b (SPEC.md 142.15.13): the walk steps 8 over the 4-byte records - every second record of
    # a block word skipped, so the pass leaves a record the rule lays unlaid
    "recstep": [("bzvideo.inc", ".skip:\n    add si, BZ_REC\n",
                 ".skip:\n    add si, 8                   ; RED recstep: the 8-byte record's stride\n")],
    # the ball DRAWN in a transit: its new footprint boxed and its sprite composed
    "hidden": [("bzgame.inc", "    cmp byte [bz_hidn], 0       ; a HIDDEN ball (in a tube, or holed) has no\n"
                "    jne .hid                    ; new footprint: its old one alone, restored\n",
                "    nop                         ; RED hidden: a hidden ball boxed as any\n"),
               ("bzvideo.inc", "    cmp byte [bz_hidn], 0       ; hidden: nothing\n    jne .nob\n",
                "    nop                         ; RED hidden: its sprite composed in a tube\n")],
}
# wave 6 (SPEC.md 142.16.14): the camera's ground line broken five ways, and the stretch never drawn
REDS["camz"] = [("bzgame.inc", ".cgl:\n    add bp, ax                  ; BP = cy + 8\n",
                 ".cgl:\n    nop                         ; RED camz: the ball's own line, wave 2's\n")]
REDS["nosafe"] = [("bzgame.inc", "    jb .cgl                     ; trips too): the ground line\n",
                   "    jmp short .cgl              ; RED nosafe: no edge fallback\n")]
REDS["nolatch"] = [("bzgame.inc", "    mov dh, 1                   ; ball's own line\n",
                    "    mov dh, 0                   ; RED nolatch: the fallback not latched\n")]
# (`ringcy`, wave 6's TRIAL-drop arm on the ring's y half, is RETIRED by wave 6b: LATTICE's rows never read
# the ring and the guest deletes its y half, so no code is left for it to break; `camring` replaces it on the
# CAMERA leg, SPEC.md 142.17.10)
REDS["nostretch"] = [("bzgame.inc", "    mov al, BZ_SPR_STR\n    mov dx, BZ_BAL_STROFF\n    jmp short .ent\n",
                      "    jmp .roll                   ; RED nostretch: bz_sprite ignores stf\n")]
REDS["campad"] = [("bzgame.inc", ".gline:\n    mov ax, [bz_gz + 1]         ; AX = z, whole px\n",
                   ".gline:\n    push cx                     ; RED campad: the block padded by a ~430-clk loop\n"
                   "    mov cx, 24\n.rpad:\n    loop .rpad\n    pop cx\n"
                   "    mov ax, [bz_gz + 1]         ; AX = z, whole px\n")]
GROUND_ONLY = {}                    # a red arm's run: its scenario and mode alone (set by main)
# `nosafe` compares the window against ITS OWN model (Glide's `_nosafe`, the arm's model), so the window
# check holds and the arm goes red at ITS check, the footprint (wave 6's final pass: against the shipped
# model the window parted first, 16 frames early).  `nolatch` goes red at the window check against the
# SHIPPED model, where it parts at the trip (CGA frame 223, step 203): on the guest's own frame pacing the
# unlatched camera reaches the kill before it reverses a row (its model, paced at the card's mean rate,
# reverses 2 frames before the kill; paced as the guest ran, against `_nolatch`, never), so the row's
# reversal check cannot be its own (142.16.14 as built)
GROUND_RED = {"camz": {"only": ("boostclimb",), "modes": (0,)},
              "nosafe": {"only": ("voidfall",), "modes": (0,), "glide": {"_nosafe": True}},
              "nolatch": {"only": ("voidfall",), "modes": (0,)},
              "nostretch": {"only": ("boostclimb",), "modes": (0,)},
              "campad": {"only": ("boostclimb",), "modes": (0,)}}

# wave 6b (SPEC.md 142.17.10): LATTICE broken six ways on the CAMERA leg, each red at its own check
REDS["camhyst"] = [("bzgame.inc", "    sub ax, [di + BZK_HR]\n.lo:\n", "                                ; RED camhyst: Hr 0\n.lo:\n"),
                   ("bzgame.inc", "    add bx, [di + BZK_HR]\n.hi:\n", "                                ; RED camhyst: Hr 0\n.hi:\n")]
REDS["camcap"] = [("bzgame.inc", "    cmp byte [si + BZL_HELD], BZ_LAH2\n    jae .go", "    nop                         ; RED camcap: no cap\n    nop"),
                  ("bzgame.inc", "    cmp byte [si + BZL_HELD], BZ_LAH1\n    jae .go", "    nop                         ; RED camcap: no cap\n    nop")]
REDS["campreaim"] = [("bzgame.inc", "    call bz_lexit               ; a tube in transit: its exit (BX, BP)\n",
                      "                                ; RED campreaim: the ball's own point in a tube\n")]
REDS["camprex"] = [("bzgame.inc", "    cmp byte [si + BZL_PRE], 0  ; a PRE-AIMED pan is never withheld (guarantee\n"
                    "    jne .go                     ; 5 by construction, SPEC.md 142.25.3)\n",
                    "                                ; RED camprex: a pre-aimed pan withheld like any other\n")]
# camring: the rows read the travel ring - its y half, which wave 6b deleted, put back in the arm exactly as
# bbcourse.Glide's `_ringy` keeps it (four words of bz_by's low word, the slot read four frames ago, 2 lines a
# frame over four: GLIDE_FY), its verdict OR'd into the rows' rate as the x half's is into the columns'
REDS["camring"] = [("bzgame.inc", "    mov [bz_trx + bx], ax\n",
                    "    mov [bz_trx + bx], ax\n    push ax                     ; RED camring: the y ring filled too\n"
                    "    mov ax, [bz_by]\n    mov [bz_rtry + bx], ax\n    pop ax\n"),
                   ("bzgame.inc", "    mov [bz_gfast], al\n",
                    "    mov [bz_gfast], al\n    mov ax, [bz_by]             ; RED camring: the y half's verdict\n"
                    "    mov dx, ax\n    xchg ax, [bz_rtry + bx]\n    sub dx, ax\n    or dx, dx\n    jns .rfya\n    neg dx\n.rfya:\n"
                    "    cmp dx, 4 * 2 * 256 + 1\n    sbb al, al\n    inc ax\n    mov [bz_rfy], al\n"),
                   ("bzgame.inc", "bz_scyc:", "bz_rtry: dw 0, 0, 0, 0           ; RED camring's ring and verdict\n"
                    "bz_rfy: db 0\nbz_scyc:"),
                   ("bzgame.inc", "    je .cz\n    or al, [bz_gfast]\n.cz:\n",
                    "    jne .cx                     ; RED camring: the rows read the y ring\n    or al, [bz_rfy]\n"
                    "    jmp short .cz\n.cx:\n    or al, [bz_gfast]\n.cz:\n")]
REDS["camside"] = [("bzgame.inc", "    test [bz_pflag], ch\n    jz .go\n",
                    "                                ; RED camside: level 1 side-blind\n")]
REDS["latpad"] = [("bzgame.inc", "bz_lattice:\n    mov bx, [bz_px]\n",
                   "bz_lattice:\n    push cx                     ; RED latpad: bz_lattice padded past its bound (~5k clk)\n"
                   "    mov cx, 300\n.rpad:\n    loop .rpad\n    pop cx\n    mov bx, [bz_px]\n")]
RED_CAM_WANT = {"camhyst": "the reversal check", "camcap": "the lift stretch's held check", "campreaim": "off the same log", "camprex": "guarantee 5",
                "camring": "two-row check", "camside": "the side check", "latpad": "the camera's span"}


def nodither_art(td, names=None):
    """`nodither`'s data (SPEC.md 142.15.13): build/bonanza-art copied into TD
    with every BZ<K>.BIN replaced by the TOOL'S UNDITHERED compile of the same
    course (`_hack no_dither`), its identity word
    stamped with the shipped part's so the demos and BONANZA.DAT still match.
    So the arm differs from the shipped build in exactly the dither: each
    record lays its undithered mask, and the records the dither leaves out of
    the part (those laying nothing once dithered, 142.15.10.1) are back.  Not
    the shipped masks with the checker ANDed out: that also clears lattice
    bits a record's own mask kept, laying geometry BEHIND the ball over it
    (the review's P2), and one dithered mask can stand for several undithered
    ones.  NAMES: only those courses undithered (phase 3: TPLY's 95 masks - a
    course over the tool's 256 undithered, PLAYGROUND's 292, cannot be).
    -> the copy's directory"""
    art = os.path.join(td, "art-nodither")
    shutil.copytree(at("build/bonanza-art"), art)
    order = sorted([kv for kv in crs_all().items() if names is None or kv[0] in names], key=lambda kv: kv[1])
    # (the undithered compiles, independent of each other: a core each, BB.par_map; a refusal raised below)
    und = dict(zip([n for n, _k in order], BB.par_map(
        lambda n: BB.compile_course(os.path.join(ROOT, COURSES[n]), _hack={"no_dither": True}),
        [n for n, _k in order])))
    for name, k in order:
        f = os.path.join(art, "BZ%d.BIN" % k)
        c = course(name)
        if open(f, "rb").read() != (c.bstored or c.stored):
            raise AssertionError("nodither: %s is not this tree's %s as stored (`make bonanzadisk`)" % (f, name))
        u, e = und[name]
        if e is not None:
            raise e
        if u.split != c.split:
            raise AssertionError("nodither: %s is %s undithered and %s shipped" % (
                name, "two parts" if u.split else "one part", "two" if c.split else "one"))
        # (a TWO-PART course, SPEC.md 142.30: the masks are its picture part's, the identity word its world
        # part's, and both parts are written into its ONE part, BZ<K>.BIN, each from a paragraph: 142.30.5)
        ram = bytearray(u.cga)
        wram = bytearray(u.wcga) if u.split else None
        idp = wram if u.split else ram
        g = struct.unpack_from("<H", idp, 26)[0]
        struct.pack_into("<H", idp, g + 18, c.ident)
        out = [(f, ram)] + ([(f, wram)] if u.split else [])
        sts = []
        for fn, r in out:
            st = BB.stored_form(u.model, BB.REC, bytes(r), u.fname)
            if BB.expand(st) != bytes(r):
                raise AssertionError("nodither: %s's undithered stored form does not expand to its RAM form (%s)"
                                     % (name, os.path.basename(fn)))
            sts.append((fn, st))
        und_m = BB.decode_parts(bytes(ram), bytes(wram)) if u.split else BB.decode_part(bytes(ram))
        shp_m = BB.decode_parts(c.cga, c.wcga) if c.split else BB.decode_part(c.cga)
        if c.masks and und_m["masks"] == shp_m["masks"]:
            raise AssertionError("nodither: %s's undithered masks are the shipped ones" % name)
        if u.split:                             # (one file: BB.one_part's layout, as the tool's - at the
            if BB.one_part_layout([st for _fn, st in sts])[0] != c.oplan["paras"]:    # package's BZ_CRS_WPARA)
                raise AssertionError("nodither: %s's undithered world part is not at the shipped paragraphs (the "
                                     "package's BZ_CRS_WPARA, SPEC.md 142.30.5)" % name)
            sts = [(f, BB.one_part([st for _fn, st in sts]))]
        for fn, st in sts:
            with open(fn, "wb") as fo:
                fo.write(st)
    return art


RED_DATA = {"nodither": lambda td: nodither_art(td, ("tply",))}   # red arms made at the data, not the source
                                    # (phase 3: TPLY's undithered compile alone - the tply leg's course)
RED_PARTS = {"colright": ("bench",), "colfirst": ("bench",), "late": ("bench",), "row0": ("probe",),
             "occ": ("bench",), "shadow": ("trial",), "boxfirst": ("trial",), "htab": ("glass",),
             "late2": ("probe",), "pass2": ("trial",), "contact": ("mill", "play"), "defer": ("play",),
             "ridebox": ("play",), "pwait2": ("play",), "fastwrap": ("play",), "mapskip": ("mill",),
             "wrapmask": ("mill", "play"),
             "padfront": ("play",), "hidden": ("mill",),
             "noblank": ("w4",), "nodither": ("tply",), "recstep": ("w4",)}
RED_PARTS.update({k: ("ground",) for k in GROUND_RED})
RED_PARTS.update({k: ("camera",) for k in CAM_RED})
# ...the cards each CAN go red on: the Hercules has 16 + 82 lines of sync and
# blank (~24.7k clocks) before its window's line 0, so the WHOLE column (at
# most ~22k on the benchmark) fits ahead of a row-0 box there and item 6's
# order is the CGA's alone to need (the final pass of wave 1 measured row0 at
# 11 late boxes of 11 on the CGA, 0 of 7 on the Hercules); a later box is late
# on the CGA alone for the same reason; and the table is the Hercules's
RED_TAGS = {"row0": ("cga",), "late2": ("cga",), "htab": ("herc",), "wrapmask": ("herc",),
            # wave 6: `nolatch` reverses the rows on the CGA's fall alone (the Hercules' rows are 4 lines and
            # the ball's own line stays inside the band there, SPEC.md 142.16.8)
            "nolatch": ("cga",),
            # wave 6's final pass: the Hercules' MILL route under the new drag brings no contact candidate
            # under the wheel on a checked frame, so there `contact` goes red only at the DEFER scene (the
            # candidate committed rather than deferred), not at its own check; the CGA's frame 91 is its case
            "contact": ("cga",)}
RED_TAGS.update({k: v["tags"] for k, v in CAM_RED.items() if "tags" in v})
# ...and what each must go red FOR: a red arm that fails for another reason
# proves nothing about the check it is the arm of
RED_WANT = {"colright": "at bz_presented", "colfirst": "at bz_tf", "late": "bz_rlate", "row0": "FIRST box",
            "occ": " LAID ", "shadow": "card != oracle", "boxfirst": "RASTER ORDER",
            "htab": "card memory != the course", "late2": "cycle counter", "pass2": "walk entered",
            "contact": "at bz_tf", "defer": "(defer", "padfront": "pover", "hidden": "transit",
            "ridebox": "ridebox) at bz_presented", "pwait2": "waited two frames running", "fastwrap": "wrapbox) at bz_presented",
            "mapskip": "oracle check 5", "wrapmask": "wrapcommit",
            "noblank": "blank", "nodither": "card != oracle", "recstep": "card != oracle",
            "camz": "bbcourse.Glide's", "nosafe": "footprint", "nolatch": "bbcourse.Glide's",
            "nostretch": "card != oracle", "campad": "ground-line block's span"}
RED_WANT.update(RED_CAM_WANT)

# THE VGA's CARD (SPEC.md 142.46, plan V3): its red arms, each on the VGA alone
REDS.update({
    # the column's chain entered a line late (its entry .k0 + BZV_CKB j made .k1 + BZV_CKB j): a column from
    # a block's line j enters at line j + 1
    "vcolent": [("bzvga.asm", "    add si, .k0\n", "    add si, .k1                 ; RED vcolent\n")],
    # the row's entry table with its first two swapped: a whole row (k0 = 42 - CX = 0) enters at its second cell
    "vrowent": [("bzvga.asm", "    dw .r0, .r1, .r2", "    dw .r1, .r0, .r2")],
    # the pel pan never set: the display's x0 kept, the card showing whole columns
    "vpan": [("bzgame.inc", "    mov al, [bz_vpan]           ; the display's panning (142.46.10)\n",
              "    xor al, al                  ; RED vpan: the panning always 0\n")],
    # BZV_ROLL's rule gone: the shown phases the true ones
    "vroll": [("bzvga.asm", "bzv_roll:\n    cmp byte [bz_vrv], 0\n",
               "bzv_roll:\n    retf                        ; RED vroll\n    cmp byte [bz_vrv], 0\n")],
    # TRACK's step two up a frame: the display's step jumps
    "vjerk": [("bzvga.asm", ".up:\n    mov al, [di + 4]\n    inc ax\n",
               ".up:\n    mov al, [di + 4]\n    inc ax\n    inc ax                      ; RED vjerk\n")],
})
RED_PARTS.update({"vcolent": ("vbench",), "vrowent": ("vbench",), "vpan": ("vbench",), "vroll": ("vbench",),
                  "vjerk": ("vcam",)})
RED_TAGS.update({k: ("vga",) for k in ("vcolent", "vrowent", "vpan", "vroll", "vjerk")})
RED_WANT.update({"vcolent": "of the engine window differ", "vrowent": "of the engine window differ",
                 "vpan": "the glass at frame", "vroll": "BZV_ROLL showed phases",
                 "vjerk": "the step changed by more than one"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", choices=("cga", "herc", "vga", "both", "all"), default="all")
    ap.add_argument("--part", choices=PARTS, action="append",
                    help="run only these parts (default all)")
    ap.add_argument("--red", choices=sorted(list(REDS) + list(RED_DATA)))
    ap.add_argument("--check-reds", action="store_true",
                    help="the host half only: every red arm's anchors found and its broken copy assembles")
    a = ap.parse_args()
    dev()                               # the BZDEV=1 build (SPEC.md 142.26.6.1)
    if a.check_reds:
        crs_fill()                              # (fills the table)
        prefetch([n for n in TEST_CRS if n in COURSES])     # (the host half reads the test courses alone)
        for line in check_reds(REDS, "bonanza_ring"):
            print(line)
        gbad, gsay = ground_check()             # wave 6: the GROUND leg's host half
        for line in gsay:
            print("bonanza_ring %s" % line)
        for line in gbad:
            print("FAIL bonanza_ring %s" % line)
        assert not gbad, "%d GROUND scenario(s) not proved on the model" % len(gbad)
        cbad, csay = camera_check()             # wave 6b: the CAMERA leg's host half
        for line in csay:
            print("bonanza_ring %s" % line)
        for line in cbad:
            print("FAIL bonanza_ring %s" % line)
        assert not cbad, "%d CAMERA check(s) not proved on the model" % len(cbad)
        wbad, wsay = w4_check()                 # phase 3: the W4 part's replays, found on the test courses
        for line in wsay:
            print("bonanza_ring %s" % line)
        for line in wbad:
            print("FAIL bonanza_ring %s" % line)
        assert not wbad, "%d W4 replay(s) not found on the model" % len(wbad)
        for name, mk in sorted(RED_DATA.items()):
            with tempfile.TemporaryDirectory() as td:
                art = mk(td)
                assemble(os.path.join(ROOT, "apps", "bonanza"), art, os.path.join(td, "bonanza.bin"))
                print("bonanza_ring --red %s: the data copy made (TPLY the tool's undithered compile, the "
                      "shipped identity stamped in) and the package assembles over it (%d bytes)" % (
                          name, os.path.getsize(os.path.join(td, "bonanza.bin"))))
        return
    tags = {"both": ("cga", "herc"), "all": ("cga", "herc", "vga")}.get(a.adapter, (a.adapter,))
    if a.red:
        tags = tuple(t for t in tags if t in RED_TAGS.get(a.red, tags)) or RED_TAGS.get(a.red, tags)
        GROUND_ONLY.update(GROUND_RED.get(a.red, {}))
        CAM_ONLY.update(CAM_RED.get(a.red, {}))
        with tempfile.TemporaryDirectory() as td:
            if a.red in RED_DATA:
                src, img = build_tree(td, [], art=RED_DATA[a.red](td))
            else:
                src, img = build_tree(td, REDS[a.red])
            for tag in tags:
                try:
                    r = run(tag, apps=img, src=src, parts=RED_PARTS[a.red])
                    bad = verdict(tag, r)
                except AssertionError as e:
                    bad = ["assertion: %s" % e]
                for b in bad:
                    print("  red %s %s: %s" % (a.red, tag, b))
                assert bad, "RED ARM %s on %s: the row stayed GREEN against a broken package" % (a.red, tag)
                assert any(RED_WANT[a.red] in b for b in bad), \
                    "RED ARM %s on %s went red, but not at its own check (%r): %s" % (
                        a.red, tag, RED_WANT[a.red], bad)
                print("bonanza_ring --red %s (%s): went red as it must" % (a.red, tag), flush=True)
        print("bonanza_ring --red %s: PASS (the row fails against the broken package)" % a.red)
        return
    parts = tuple(a.part) if a.part else PARTS
    allbad = []
    for tag in tags:
        bad = verdict(tag, run(tag, parts=parts))
        for b in bad:
            print("FAIL %s: %s" % (tag, b))
        allbad += bad
    assert not allbad, "%d ring failure(s)" % len(allbad)
    print("bonanza_ring (%s): PASS" % ", ".join(tags))


if __name__ == "__main__":
    main()
