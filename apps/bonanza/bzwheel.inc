; bzwheel.inc - BONANZA's LANES and its WHEEL (SPEC.md 137.12.4, 137.12.5,
; 137.12.7's bz_heavy, 137.12.15), wave 3.  The wheel is ADAPTED from TITHE's
; pacing wheel (branch tithe-new, its SPEC.md 125.5 and apps/tithe/tithe.asm:
; ti_frame, ti_credit, ti_calibrate, ti_overran); nothing of it is %included.
;
; A LANE is a rectangle of the course's block MAP (at most 4 words x 3 block
; rows) whose POSES are sets of map words, in the course part after the grid
; (the prop table, SPEC.md 137.12.3.1: the records with a lane come first,
; sorted by first block row, so lane i is record i).  The MAP HOLDS THE DRAWN
; POSE (bz_ldrw): a commit copies a pose's words into the map through the
; course part's own segment - its selector on kern_mega, nothing through CS,
; no segment arithmetic - and every writer that reads the map (rows, columns,
; boxes, the occluder pass's lay) draws that pose with no change of its own.
; A pose reaches the glass four ways (137.12.4.2): a WHEEL commit in the
; retrace wait's time, the LEAD after the flip, the CONTACT box, and an
; ENTERING strip.
;
; =============================================================================
; GUEST STATE A HARNESS READS (beside bzgame.inc's head)
; =============================================================================
;   bz_hold     byte   a harness's: the next frame's bz_t0 spins bz_hold x 256
;                      PIT counts before its steps, then clears it (a late
;                      frame on demand, bonanzawheel)
;   bz_hvoff    byte   a harness's: 1 forces bz_heavy to 0 (wave 2's camera,
;                      the BENCH A/B, SPEC.md 137.12.9)
;   bz_camscr   byte   a harness's: nonzero makes GLIDE a SCRIPT, the eight
;                      directions in turn (wave 6b, SPEC.md 137.17.6.7; bzgame.inc
;                      bz_camera); 0 in play.  Clearing it is a cut
;   bz_heavy    byte   this frame's level (137.12.7, 137.13.6): 2 a contact
;                      group, 1 the slab near an edge, 0
;   bz_hedr,bz_hedc byte the edge clause: the ball's new footprint near the top
;                      or bottom (releases the rows), the left or right (the
;                      column), the window as it stood before the camera
;   bz_ctype    byte   the contact group: 0 none, 1 a lane (bz_cln), 2 the slab
;   bz_crect    4 words its rect, words x lines inclusive (x0 x1 y0 y1)
;   bz_ldrw     16 bytes each lane's DRAWN pose: the map's (display state, never
;                      read by physics);  bz_lage 16 bytes the frames each has
;                      been due while shown;  bz_ltru 16 bytes its TRUE pose,
;                      as the walk last computed it
;   bz_lr0,bz_lr1 byte the walk's slice [lr0, lr1) of the lanes
;   bz_wcn      byte   this frame's wheel candidates, bz_wcl their lanes in
;                      raster order (bit 7 set once committed)
;   bz_wld      byte   the lane (+ 1) the last wheel marked for the LEAD
;   bz_wcal     byte   1 once this launch's calibration ran
;   bz_wlw,bz_wcw,bz_warr word the calibration (SPEC.md 137.13.5.2): a word-line
;                      and a column in 1/16 PIT counts, the commit's fixed part
;                      in counts;  bz_cT 3 words its means T1, T3, T3n;
;                      bz_lcf 16 words each lane's WHOLE commit's cost, counts
;                      bz_lxw 16 bytes 1: the lane's columns cross the
;                      ring's end (bz_wcalib, bz_lwrp)
;   bz_lnext    16 words each rotor's next pose change, a bz_nstep value (the
;                      walk's skip, SPEC.md 137.13.5.3)
;   bz_trim     word   the trim, 30 - 100 (cost' = cost x 100 / trim)
;   bz_pline    word   the platform's DRAWN line (8000h: not on the card),
;                      bz_ptru its true one this frame
;   the counters are bzgame.inc's (bz_wcom .. bz_wtmin, in the results copy)
; =============================================================================

BZ_WMARG    equ 1600            ; PIT counts: what runs between a commit's closing
                                ; latch and bz_vr's first read, at most (SPEC.md
                                ; 137.12.5.3's table, PROVISIONAL, O26)
BZ_WGRD     equ 2               ; the beam guard, lines
BZ_WLAG     equ 8               ; frames due and shown before bz_wlate counts it
BZ_LCM      equ 2               ; wave 7 (SPEC.md 137.18.2): the walk's column band's margin, block columns
BZ_WPRO     equ 3               ; frames a WHEEL candidate waits before it takes
                                ; the contact slot on a frame that allows a
                                ; contact lane, BZ_WPRF on any frame (the final
BZ_WPRF     equ 5               ; pass: MILL's heavy frames starve the wait)
BZ_TRIMMIN  equ 30              ; TITHE's trim: the floor, ...
BZ_TRIMDN   equ 12              ; ...the fall on an overrun (a fit adds 1)
BZ_HEDGE    equ 16              ; the edge clause's zone, lines (and 24 px across)
BZ_CALN     equ 8               ; the calibration's samples a size
BZ_PWHEEL   equ 6               ; the wheel's part (bz_tw .. bz_tv), appended
BZ_WKN      equ 7               ; bz_vinit's per-card words, bz_wb0 .. bz_warr
BZ_PLNONE   equ 8000h           ; bz_pline: the slab is not on the card
BZ_LA_PEND  equ 2               ; bz_latt: the walk's own mark of a lane left DUE and
                                ; SHOWN whose true pose only an EVENT can change (a
                                ; family's or a group's, a post's with no lit frame):
                                ; every writer outside the walk marks with 1 (or FFh),
                                ; so while the mark reads PEND bz_ltru IS the true
                                ; pose and bz_ltrue is not called (137.19.10 item 15)
BZ_PLTE     equ 10              ; a lift table entry (bz_plt): its record, pad,
                                ; and its track's four words
%if BZ_LIFTLCM != BZ_LCM || BZ_LIFTMAX < 1
 %error "the tool's lift bound widens a window by BZ_LIFTLCM: bz_psel's band is BZ_LCM (SPEC.md 137.12.4.7)"
%endif
BZ_FOOTW    equ BZ_BAL_RB * 4   ; the ball's footprint, px (SPEC.md 137.4)
BZ_WBLK     equ 19              ; a wheel slot: the lane state bz_lbr .. bz_lq1,
BZ_WSLOT    equ 2 * BZ_WBLK + 4 ; ...then its AHEAD bound and BEHIND time
BZ_WCSTO    equ 28              ; a slot's cost' (bz_wcst's place in the block)
BZ_WRB      equ 345             ; PIT counts: the pass's set-up of a second
                                ; rectangle (the entering rows'), which the
                                ; calibration's commits never run: bz_wprect's
                                ; .go to .col and its exit, less the empty
                                ; rectangle's early return the calibration does
                                ; run - PRICED from the instructions at the
                                ; fetch floor, 1,300 clk, x 1.05 (SPEC.md
                                ; 137.13.5.2)
BZ_WMF      equ 155             ; PIT counts: a commit that is not the WHOLE
BZ_WMR      equ 15              ; lane copies the pose first (bz_lmap, SPEC.md
BZ_WMW      equ 13              ; 137.13.5.1): its fixed part, a block row and
                                ; a word - PRICED, 590 clk fixed and 56 a row,
                                ; and the word raised to 47 clk so that wave 3's
                                ; MEASURED rotor (3 x 3, 1,179 clk) is covered,
                                ; all x 1.05 (the 2 x 3 post's 852 is then priced
                                ; 1,112)
BZ_WXR      equ 34              ; PIT counts: a column's row and block on
BZ_WXB      equ 21              ; bz_wprect's ROW-AT-A-TIME path (.slow: a column
                                ; crossing the ring's end) over the unrolled one
                                ; - PRICED, 127 and 77 clk, x 1.05 (bz_lwrp)
BZ_WPATH    equ 50              ; PIT counts: a wheel commit's path from its
                                ; test's clock sample to bz_wcore that the
                                ; calibration's span (bz_wspan) does not run -
                                ; bz_wtest's arithmetic and return, the pass's
                                ; bound tests, the slot's lane, bz_wcommit's
                                ; entry: about 200 clk with the margin, added
                                ; to bz_warr (SPEC.md 137.13.16: the final
                                ; pass measured whole rotors 0.9 - 1.5% over
                                ; their price, and one overrun a run)
BZ_WPRP     equ 1360            ; PIT counts: one candidate's preparation
                                ; (bz_wprep, bz_lrect, bz_wboxm, the slot and its
                                ; two bounds): MEASURED about 5.1k clk (wave 3b's
                                ; look boots, MILL's benchmark: bz_wprep 2.8k, the
                                ; rest 2.3k; wave 3's was 7.2k), padded to 5.4k
BZ_WLBUD    equ 3               ; the LEAD's budget: it ends by BZ_WLBUD / 8 of
                                ; a refresh after the wait's sample (PROVISIONAL)
%if BZ_PROPREC != 32
 %error "bz_lrecsi scales a record's index by 32 = BZ_PROPREC"
%endif
%if (BZ_PROPMAX & 1) || BZ_PROPMAX < 2 || BZ_PROPMAX > 254 || BZ_PROPALL > 255
 %error "the per-lane tables are BZ_PROPMAX lanes, even (rep stosw), 2 - 254; the props a byte's (137.19.10)"
%endif

%macro BZ_WHEEL_VARS 0
%ifdef BZDEV                    ; the harness's bytes: a BZDEV build's (SPEC.md 137.26.6.1)
VAR bz_hold,1
VAR bz_hvoff,1
VAR bz_camscr,1                 ; a harness's: the SCRIPTED camera (137.17.6.7)
VAR bz_nphand,2                 ; a harness's: the lift hand-overs (bz_psel, 137.12.4.7)
%else
VAR bz_hpad,1                   ; (the three's place: the wheel's VARs stay even)
%endif
VAR bz_cln,1
VAR bz_wcal,1
VAR bz_wvok,1                   ; 1: the last bz_vr saw a rise, no time-out
VAR bz_wld,1
; (the twelve bytes bz_props zeroes a frame, as six words - and .choose reads
; bz_must with bz_mustp, bz_ccnt with bz_wbage, as two)
VAR bz_must,1                   ; a must-draw ROTOR (lane + 1, 0 none), and a
VAR bz_mustp,1                  ; must-draw POST (lane + 1)
VAR bz_ccnt,1                   ; bz_props: contact candidates this frame
VAR bz_wbage,1                  ; ...and the wheel candidate due longest's age
                                ; (0: none)
VAR bz_mcnt,1                   ; the must-draw lanes seen (those not chosen
                                ; wait: bz_ndef)
VAR bz_pflag,1                  ; bit 0 the slab's box, bit 1 the slab near an edge,
                                ; bit 2 the slab's box is bz_crect2 (beside a post),
                                ; bit 3 its TRUE footprint is out of the shown
                                ; window and its drawn one in it (leaving: it
                                ; cannot wait, SPEC.md 137.13.4.3); bits 4 - 7
                                ; the shown slab near the left, right, top,
                                ; bottom edge, no ball-side gate (wave 6b's
                                ; heavy rule, 137.17.6.3: BZ_PF_NEAR*)
VAR bz_ctype,1
VAR bz_wcn,1
VAR bz_heavy,1
VAR bz_pyld,1                   ; the slab's box WAITED this frame (a crowded
                                ; frame or a promoted lane)
VAR bz_hedr,1
VAR bz_hedc,1
%if bz_mustp != bz_must + 1 || bz_wbage != bz_ccnt + 1 || bz_hedc != bz_must + 11
 %error "bz_props zeroes six words from bz_must and reads two of them: the bytes moved"
%endif
VAR bz_lr0,1
VAR bz_lr1,1
VAR bz_nlane,1                  ; the records with a lane (the first ones)
VAR bz_pidx,1                   ; the platform's record, FFh none
VAR bz_lmode,1                  ; bz_lclip: 1 the entering rows' cells too
VAR bz_cbest,1                  ; the contact candidate due longest and its age
VAR bz_cbage,1
VAR bz_mrank,1                  ; the must-draw rotor's IN cell's rank (bz_lmust)
VAR bz_pov,1                    ; the slab this frame: 1 OVER the ball, 0 under,
                                ; FFh not on the card (bz_povr)
VAR bz_cold,1                   ; the contact lane's drawn pose before its sync,
VAR bz_cage,1                   ; ...and its age (bz_csync zeroes it: drawn)
VAR bz_pany,1                   ; bz_pstrip: a strip met the slab
VAR bz_wbest,1                  ; bz_props: the wheel candidate due longest
VAR bz_pylp,1                   ; the slab's box waited LAST frame (bz_pyld's:
                                ; never two running, SPEC.md 137.13.4.3)
VAR bz_wcl,6
VAR bz_ldrw,BZ_PROPMAX
VAR bz_lage,BZ_PROPMAX
VAR bz_ltru,BZ_PROPMAX
VAR bz_lhold,BZ_PROPMAX         ; a kicked post's lit frames left on the glass
VAR bz_lkick,2 * BZ_PROPMAX     ; ...and the kick (bz_pkick) it last saw
VAR bz_wb0,2                    ; BZ_WKN words a card (bz_vinit, bz_wkc/bz_wkh):
VAR bz_wla,2                    ; the blank before window line 0, lines; a line,
VAR bz_wlb,2                    ; counts, AHEAD's (short) and BEHIND's (long);
VAR bz_wrefp,2                  ; the refresh, counts, rounded down; and the
VAR bz_wlw,2                    ; calibration's three, PREDICTED until
VAR bz_wcw,2                    ; bz_wcalib replaces them
VAR bz_warr,2
VAR bz_trim,2
VAR bz_wlo,2                    ; the reckoning: the rise between lo and hi
VAR bz_whi,2                    ; after S, and the deadline
VAR bz_wdl,2
VAR bz_poff,2                   ; PROPOFF
VAR bz_pline,2
VAR bz_ptru,2
VAR bz_pox,2                    ; the slab's left px, its line at offset 0 and
VAR bz_poy,2                    ; the foot of its rise (bz_pread): the line
VAR bz_pyb,2                    ; at its low top, its sprite's last line + 1
VAR bz_pyt,2                    ; there, and its line at its high top
VAR bz_pwy,2                    ; the window the slab is tested against: its
VAR bz_pwc,2                    ; top line and first word column
VAR bz_pspr,2                   ; the slab's sprite (its record's +22), its top
VAR bz_php,2                    ; hP (whole px) and its home cell's s, Awx + Awy
VAR bz_psa,2
VAR bz_prc,8                    ; bz_pstrip: the strips' meets with the slab
VAR bz_pra,2                    ; the walk's range: block rows [ra, rb)
VAR bz_prb,2
VAR bz_ora,2                    ; ...and the LAST one, while the range moved (137.19.10)
VAR bz_orb,2
VAR bz_crect,8
VAR bz_crect2,8                 ; the lift's box beside a lighting post (bz_pflag bit 2)
VAR bz_cgr,2                    ; bz_mkboxes: the contact's rect in bz_gr (0 none)
VAR bz_cgr2,2                   ; ...and the lift's beside it
VAR bz_lbr,2                    ; THE LANE being worked on: its first block row,
VAR bz_lcl,2                    ; first word column, words, block rows, the
VAR bz_lw,2                     ; commit's source and its row stride,
VAR bz_lh,2
VAR bz_lsrc,2
VAR bz_lsst,2
VAR bz_lra,8                    ; bz_lclip: the shown window's cells (card rows
VAR bz_lrb,8                    ; r0 r1, words x0 x1) and the entering rows',
VAR bz_wcst,2                   ; its cost' (bz_wprep), and the first and last
VAR bz_lF,2                     ; shown window lines - BZ_WBLK words a slot
VAR bz_lL,2
VAR bz_lq0,2                    ; ...and its card rows [lq0, lq1): the slot's
VAR bz_lq1,2                    ; last two (bz_lwhole judges a loaded lane by
                                ; them: its OWN rows, not the last prepared's)
VAR bz_lpm,2                    ; ...its pose maps and a pose's bytes
VAR bz_lsz,2
VAR bz_wct,6 * BZ_WSLOT         ; bz_wheel's candidates, prepared once: each
                                ; slot BZ_WBLK words of the lane's state from
                                ; bz_lbr (bz_wsave), its AHEAD bound, its
                                ; BEHIND time (137.12.5.3)
VAR bz_wmin,2                   ; ...the cheapest cost' among them
VAR bz_wnp,1                    ; ...and how many were prepared (the clock's room)
VAR bz_wgcn,2                   ; THE CLOCK GROUP (bz_wclk, a finish's only): the
VAR bz_wgca,2                   ; clock digits due and shown this frame (a byte,
VAR bz_wgcb,2                   ; bz_props's), the group's AHEAD bound (the least)
                                ; and BEHIND time (the most)
VAR bz_lrw,2 * BZ_PROPMAX       ; each lane's first block row, its block rows
VAR bz_lhh,BZ_PROPMAX           ; and its record's kind (bz_pread: the walk
VAR bz_lknd,BZ_PROPMAX          ; reads no record for its range or a post);
VAR bz_ltcl,BZ_PROPMAX          ; and its first word column, its words, a
VAR bz_ltw,BZ_PROPMAX           ; pose's bytes and its pose maps (bz_ldesc
VAR bz_ltsz,BZ_PROPMAX          ; reads no record either: SPEC.md 137.13.5.2)
VAR bz_ltpm,2 * BZ_PROPMAX
VAR bz_ltq0,2 * BZ_PROPMAX      ; ...its card rows [q0, q1) (bz_lq's, once a
VAR bz_ltq1,2 * BZ_PROPMAX      ; play) and its rect, words x lines inclusive
VAR bz_ltrc,8 * BZ_PROPMAX      ; (bz_lrect's): bz_lshown and bz_lfoot read
                                ; the tables, no descriptor
VAR bz_ltmo,2 * BZ_PROPMAX      ; ...and its first map word's offset in the
                                ; course part (bz_lsync's)
VAR bz_ltsd,BZ_PROPMAX          ; ...and its clock: the seed's low byte, P - 1
VAR bz_ltmk,BZ_PROPMAX          ; and the shift (a rotor's true pose reads no
VAR bz_ltsh,BZ_PROPMAX          ; record: bz_ltrue)
VAR bz_lcf,2 * BZ_PROPMAX       ; each lane's WHOLE commit's cost (bz_wcalib)
VAR bz_lxw,BZ_PROPMAX           ; 1: a column of the lane crosses the ring's end
VAR bz_lnext,2 * BZ_PROPMAX     ; each rotor's next pose change (bz_ltrue)
VAR bz_lnsk,1                   ; 1: the walk's range moved, no lane skipped
VAR bz_lcks,1                   ; bz_cksn as the last walk read it (a flag's skip)
VAR bz_lqt,1                    ; 1: the last walk SKIPPED every lane (the quiet
VAR bz_lwake,2                  ; walk), until step bz_lwake (the rotors' first
                                ; bz_lnext), a flag, or a writer outside the
                                ; walk clears it (137.19.10 item 10: a kick,
                                ; bz_fmark, bz_nset, bz_lfull, a harness's mark)
VAR bz_latt,BZ_PROPMAX          ; 137.19.10: nonzero, the walk VISITS the lane: a rotor
                                ; always; a SLOW lane when an event marked it (a kick,
                                ; a first touch, a second, entering the range or the
                                ; band, a full write) and while it is still pending
VAR bz_lout,BZ_PROPMAX          ; wave 7 (SPEC.md 137.18.2): 1 while a lane in
                                ; the row slice lay outside the column band at
                                ; the last walk (not walked: its re-entry walks)
VAR bz_pc0,2                    ; bz_c0 as the last walk read it (the quiet walk)
VAR bz_lcsec,2                  ; wave 7 (137.18.5): bz_tsec as the last walk
                                ; read it (a clock's skip, the quiet walk's)
VAR bz_pcl,2                    ; ...and that walk's column band [pcl, pch),
VAR bz_pch,2                    ; c0 - BZ_LCM to c0 + W + BZ_LCM
VAR bz_pR0,2                    ; bz_R0 as the walk last read it (8000h: none):
                                ; bz_pwy and the range are that window's
VAR bz_plt,BZ_PLTE * BZ_LIFTMAX ; THE LIFT TABLE (bz_psel, SPEC.md 137.12.4.7): a
VAR bz_plp,2                    ; lift's record and its track's pxlo, pxhi, pyt,
                                ; pyb, BZ_PLTE bytes a lift; and its end
VAR bz_pin,1                    ; 1: the lift's rise meets the walk's range
VAR bz_pxlo,2                   ; the slab's columns against a window's first
VAR bz_pxhi,2                   ; word c: met when c <= pxhi and c + W > pxlo
VAR bz_pyh,2                    ; the slab's line at its high top (I = PMAX)
VAR bz_ppv,2                    ; the lift's record (bz_pcache): v, PMAX, and
VAR bz_ppmax,2                  ; seed (its low byte), P - 1, P / 2 - 1, W, and
VAR bz_pseed,1                  ; the last q - W whose rise is under PMAX
VAR bz_pmask,1                  ; (bz_ptrue reads no record and multiplies
VAR bz_phalf,1                  ; only while the slab moves)
VAR bz_ppw,1
VAR bz_pqt,1
VAR bz_lrc,8                    ; the lane's rect, words x lines inclusive
VAR bz_kr,8                     ; the calibration corner, px (x0 y0 x1 y1)
VAR bz_kt,8                     ; ...what it must not meet
VAR bz_cals,4
VAR bz_cT,6
%if bz_lq1 != bz_lbr + 2 * (BZ_WBLK - 1) || bz_lq0 != bz_lq1 - 2 || bz_wcst != bz_lbr + BZ_WCSTO || bz_lra != bz_lbr + 12
 %error "bz_wsave/bz_wload copy BZ_WBLK words from bz_lbr: bz_lbr .. bz_lq1 moved"
%endif
%if bz_wla != bz_wb0 + 2 || bz_wlb != bz_wb0 + 4 || bz_wrefp != bz_wb0 + 6 || bz_wlw != bz_wb0 + 8 || bz_wcw != bz_wb0 + 10 || bz_warr != bz_wb0 + 12
 %error "bz_vinit copies BZ_WKN words to bz_wb0: their order moved"
%endif
%endmacro

; bz_vinit's per card: the beam (SPEC.md 137.12.5.3: window line F is reached
; 38 + F lines after a CGA rise, 98 + F after a Hercules one; a line 76 counts
; on the CGA, on the Hercules 63 where shorter is safe and 64 where longer
; is), the measured refresh rounded down, and the calibration's PREDICTED
; values (137.13.5.2: about 71 clk a word-line, 250 a column, 1.2k the fixed
; part, on both cards) - the wheel's until the launch's first full write
; measures them
bz_wkc: dw 38, 76, 76, 19880, 285, 1000, 300
bz_wkh: dw 98, 63, 64, 23420, 280, 1000, 300

; -----------------------------------------------------------------------------
; bz_pread - a play's start (bz_play, after bz_pinit): the prop table's place,
; its lanes (the first records: their rows, columns, sizes and pose maps into
; the per-lane tables bz_ldesc reads, SPEC.md 137.13.5.2) and its platform,
; the slab's columns and track; every lane brought to its true pose in the
; map (137.12.4.1), the slice empty, the wheel uncalibrated with the trim at
; 100.  Preserves nothing.
; -----------------------------------------------------------------------------
bz_pread:
    push ds
    pop es
    xor ax, ax
    mov [bz_lr0], al
    mov [bz_lr1], al
    mov [bz_wcal], al
    mov [bz_wvok], al
    mov [bz_wld], al
    mov [bz_heavy], al
    mov [bz_hedr], ax
    mov word [bz_trim], 100
    mov word [bz_wtmin], 100
    mov word [bz_pra], 8000h    ; (the walk's range unknown: its first scan,
    mov word [bz_prb], 8000h    ; and an EMPTY one, met by no lane)
    mov word [bz_pR0], 8000h
    mov byte [bz_pidx], 0ffh
    mov word [bz_plp], bz_plt   ; (no lift in the table yet)
%ifdef BZDEV
    mov word [bz_nphand], 0     ; (a launch's hand-overs: the first is bz_pfull's)
%endif
    mov di, bz_ldrw             ; every lane unknown: bz_lfull syncs them all
    mov cx, BZ_PROPMAX / 2
    mov ax, 0ffffh
    rep stosw
    mov di, bz_latt             ; ...and every lane MARKED (137.19.10)
    mov cx, BZ_PROPMAX / 2
    rep stosw
    mov di, bz_lhold            ; no post lit, every kick seen (bz_pinit's)
    mov cx, BZ_PROPMAX / 2
    inc ax
    rep stosw
    mov si, bz_pkick
    mov di, bz_lkick
    mov cx, BZ_PROPMAX
    rep movsw
    push es
    mov es, [bz_cseg]
    mov si, [es:BZC_PROPOFF]
    mov [bz_poff], si
    mov cx, [es:BZC_NPROP]
    xor bx, bx                  ; BL = the record, BH = the lanes
    jcxz .done
    jmp short .rec
.done:
    jmp .done2
.rec:
    mov al, [es:si + BZP_KIND]  ; (a LANE's kind and rows, where the walk reads
    mov di, bx                  ; them: bz_lknd, bz_lrw, bz_lhh - a lane's
    and di, 0ffh                ; alone, the lanes being the first records and
    test byte [es:si + BZP_FLAGS], BZ_PF_LANE ; at most BZ_PROPMAX of up to
    jz .nl                      ; BZ_PROPALL, SPEC.md 137.14.4.2)
    mov [bz_lknd + di], al
    inc bh
    mov al, [es:si + BZP_SEED]
    mov [bz_ltsd + di], al
    mov al, [es:si + BZP_MASK]
    mov [bz_ltmk + di], al
    mov al, [es:si + BZP_SHIFT]
    mov [bz_ltsh + di], al
    mov al, [es:si + BZP_LCOL]
    mov [bz_ltcl + di], al
    mov al, [es:si + BZP_LH]
    mov [bz_lhh + di], al
    mov ah, al
    mov al, [es:si + BZP_LW]
    mov [bz_ltw + di], al
    shl al, 1
    mul ah                      ; 2 w h, a pose's bytes (at most 24)
    mov [bz_ltsz + di], al
    shl di, 1
    mov ax, [es:si + BZP_LROW]
    mov [bz_lrw + di], ax
    mov ax, [es:si + BZP_LMAPS]
    mov [bz_ltpm + di], ax
    push bx                     ; its card rows (8 brow) >> lsh to (8 (brow +
    push cx                     ; h)) >> lsh, and its rect: words lcl to lcl +
    push dx                     ; w - 1, lines 8 brow to 8 (brow + h) - 1
    mov bx, di
    shl bx, 1
    shl bx, 1                   ; BX = 8 x the lane
    mov dx, [es:si + BZP_LROW]
    mov cl, 3
    shl dx, cl
    mov [bz_ltrc + bx + 4], dx
    mov al, [es:si + BZP_LH]
    xor ah, ah
    shl ax, cl
    push ax
    add ax, dx
    dec ax
    mov [bz_ltrc + bx + 6], ax
    pop ax
    mov cl, [bz_lsh]
    shr dx, cl
    mov [bz_ltq0 + di], dx
    shr ax, cl
    add ax, dx
    mov [bz_ltq1 + di], ax
    mov al, [es:si + BZP_LCOL]
    xor ah, ah
    mov [bz_ltrc + bx], ax
    mov dl, [es:si + BZP_LW]
    xor dh, dh
    add ax, dx
    dec ax
    mov [bz_ltrc + bx + 2], ax
    mov cx, bx                  ; its map words: bz_mrow[brow] + 2 lcl
    mov bx, [es:si + BZP_LROW]
    shl bx, 1
    mov ax, [bz_mrow + bx]
    mov bx, cx
    add ax, [bz_ltrc + bx]
    add ax, [bz_ltrc + bx]
    mov [bz_ltmo + di], ax
    pop dx
    pop cx
    pop bx
.nl:
    cmp byte [es:si + BZP_KIND], BZ_PK_PLATFORM
    jne .np
    call bz_pload               ; a LIFT: its cache (the last one read stays
    mov di, [bz_plp]            ; tracked until bz_pfull's bz_psel), and its
    mov [di], bl                ; TRACK in the lift table (SPEC.md 137.12.4.7)
    mov ax, [bz_pxlo]
    mov [di + 2], ax
    mov ax, [bz_pxhi]
    mov [di + 4], ax
    mov ax, [bz_pyt]
    mov [di + 6], ax
    mov ax, [bz_pyb]
    mov [di + 8], ax
    add word [bz_plp], BZ_PLTE
.np:
    inc bl
    add si, BZ_PROPREC
    dec cx
    jz .done2
    jmp .rec
.done2:
    pop es
    mov [bz_nlane], bh
    ; (bz_lfull clears the wheel's and the contact's state too)

; -----------------------------------------------------------------------------
; bz_lfull - EVERY lane at its TRUE pose in the map, its age 0: the play's
; start and a full write (which draws every lane from its synced map, 137.12.4.1,
; 137.12.5.3), so nothing is due, no wheel runs and no contact box is needed.
; The slab is not in the map: after a full write it is not on the card either
; (bz_pline 8000h) until bz_pfull draws its box.  Preserves nothing.
; -----------------------------------------------------------------------------
bz_lfull:
    mov byte [bz_lqt], 0        ; (the next walk looks at every lane)
    mov al, [bz_cksn]           ; SPEC.md 137.19.10: only the SHOWN window's
    not al                      ; lanes are synced, so no skip of a flag or a
    mov [bz_lcks], al           ; clock may hold - values none matches, and
    mov ax, [bz_tsec]           ; the next walk reads every flag and clock in
    not ax                      ; its range (a lane outside the window is
    mov [bz_lcsec], ax          ; brought true there, two rows before it shows)
    push es
    push ds
    pop es
    mov di, bz_lage             ; every lane's age 0
    mov cx, BZ_PROPMAX / 2
    xor ax, ax
    rep stosw
    mov di, bz_latt             ; ...and every lane MARKED: the next walk
    mov cx, BZ_PROPMAX / 2      ; reads each in its range once
    dec ax
    rep stosw
    pop es
    mov ax, [bz_R0n]            ; THE NEW WINDOW'S block rows [AX, DX)
    mov cl, [bz_lsh]
    shl ax, cl
    mov dx, ax
    add dx, BZ_LINES - 1
    mov cl, 3
    shr ax, cl
    shr dx, cl
    inc dx
    xor bx, bx
.l:
    cmp bl, [bz_nlane]
    jae .d
    push bx
    shl bx, 1
    mov cx, [bz_lrw + bx]       ; the lane's first block row: the lanes are
    pop bx                      ; sorted by it, so the first past the window
    cmp cx, dx                  ; ends the loop
    jae .d
    push ax
    mov al, [bz_lhh + bx]
    xor ah, ah
    add cx, ax
    pop ax
    cmp cx, ax                  ; ...and one ending above it is skipped
    jbe .s
    push ax
    push dx
    call bz_ltrue
    cmp al, [bz_ldrw + bx]
    je .s0
    call bz_lsync
.s0:
    pop dx
    pop ax
.s:
    inc bx
    jmp short .l
.d:
    xor ax, ax
    mov [bz_wcn], al
    mov [bz_wld], al
    mov [bz_ctype], al
    mov word [bz_pline], BZ_PLNONE
    ret

; bz_pload - THE TRACKED LIFT is record BL, ES:SI (bz_pread for each lift,
; bz_psel at a hand-over, SPEC.md 137.12.4.7): its sprite (SPEC.md 137.12.6.4)
; and columns, 16 (Awx - Awy - 1) + X0, its line 8 (Awx + Awy) - (hP + I) + Y0,
; I = 0 .. 8 L, its rise's top and foot - then bz_pcache, which it falls into.
; Clobbers AX, DX.
bz_pload:
    mov [bz_pidx], bl
    mov ax, [es:si + BZP_PSPR]  ; columns 16 (Awx - Awy - 1) + X0, its line
    mov [bz_pspr], ax           ; 8 (Awx + Awy) - (hP + I) + Y0, I = 0 .. 8 L
    mov ax, [es:si + BZP_PHP]
    mov [bz_php], ax
    mov al, [es:si + BZP_WX]
    mov dl, [es:si + BZP_WY]
    xor ah, ah
    xor dh, dh
    push ax
    add ax, dx
    mov [bz_psa], ax            ; (sP's base, bz_povr)
    pop ax
    push ax
    sub ax, dx
    dec ax
    shl ax, 1
    shl ax, 1
    shl ax, 1
    shl ax, 1
    add ax, [bz_x0]
    mov [bz_pox], ax
    pop ax
    add ax, dx
    shl ax, 1
    shl ax, 1
    shl ax, 1
    sub ax, [es:si + BZP_PHP]
    add ax, [bz_y0]
    mov [bz_poy], ax
    mov dl, [es:si + BZP_PL]    ; ...its rise's top line, - 8 L, and its
    shl dx, 1                   ; foot, + the sprite
    shl dx, 1
    shl dx, 1
    sub ax, dx
    mov [bz_pyt], ax
    add ax, dx
    add ax, BZ_PLH
    mov [bz_pyb], ax

; bz_pcache - the LIFT's record ES:SI where bz_ptrue and the slab's window
; tests read it (bz_pload): the clock's bytes, v, PMAX, the line at its high
; top, the last q - W the rise is still under PMAX at (bz_pqt = min(255,
; PMAX / v); 255, every q - W multiplied, when v is 0 or its product could
; pass a word), and its columns as word bounds - the slab [pox, pox + PLW)
; meets a window's words [c, c + W) when c <= pxhi = (pox + PLW - 1) >> 3 and
; c + W > pxlo = pox >> 3 (floors: 8 c < pox + PLW, pox < 8 (c + W)).
; Clobbers AX, DX.
bz_pcache:
    mov al, [es:si + BZP_SEED]
    mov [bz_pseed], al
    mov al, [es:si + BZP_MASK]
    mov [bz_pmask], al
    shr al, 1
    mov [bz_phalf], al
    mov al, [es:si + BZP_PW]
    mov [bz_ppw], al
    mov ax, [es:si + BZP_PMAX]
    mov [bz_ppmax], ax
    mov dl, ah                  ; PMAX >> 8, whole px
    xor dh, dh
    neg dx
    add dx, [bz_poy]
    mov [bz_pyh], dx
    mov dx, [es:si + BZP_PV]
    mov [bz_ppv], dx
    mov byte [bz_pqt], 0ffh
    or dx, dx
    jz .x
    cmp dx, 257                 ; (255 v fits a word up to here)
    ja .x
    push bx
    mov bx, dx
    xor dx, dx
    div bx
    pop bx
    or ah, ah
    jnz .x
    mov [bz_pqt], al
.x:
    mov ax, [bz_pox]
    mov dx, ax
    sar ax, 1
    sar ax, 1
    sar ax, 1
    mov [bz_pxlo], ax
    add dx, BZ_PLW - 1
    sar dx, 1
    sar dx, 1
    sar dx, 1
    mov [bz_pxhi], dx
    ret

; BX = a record's index -> SI = its offset in the course part.  Preserves all
; else.
bz_lrecsi:
    mov si, bx                  ; (five single shifts: cheaper than CL's
    shl si, 1                   ; count, and nothing to save - the step's
    shl si, 1                   ; prop path calls it often)
    shl si, 1
    shl si, 1
    shl si, 1
    add si, [bz_poff]
    ret

; -----------------------------------------------------------------------------
; bz_ltrue - lane BX's TRUE pose -> AL and [bz_ltru + BX].  A ROTOR (a
; windmill's): ((n_last + seed) AND (P - 1)) >> shift, n_last the starting n of
; the frame's LAST step - the n its gate was judged at (SPEC.md 137.12.15 item
; 1: bz_nstep - 1, the low word; 0FFFFh before the first step, as the model's
; (nstep - 1) AND 0FFFFh).  A POST (a bumper's): LIT while it has lit frames
; left on the glass (bz_lhold, SPEC.md 137.12.6.3 as the owner's preview
; amended it): a kick it has not seen (bz_pkick against bz_lkick) gives it its
; record's lit frames, and bz_props counts them off only on frames it was
; DRAWN lit.  A rotor's bz_lnext with it (the walk's skip).  Reads physics
; state; physics never reads this.  Preserves all but AX and the flags.
; -----------------------------------------------------------------------------
bz_ltrue:
    mov ah, [bz_lknd + bx]      ; AH = the lane's kind
    cmp ah, BZ_PK_WINDMILL
    jne .post
    push cx
    push dx
    push si
    mov al, [bz_nstep]          ; (the clock's bytes from bz_pread's tables:
    dec al                      ; the low byte alone is read)
    add al, [bz_ltsd + bx]
    and al, [bz_ltmk + bx]      ; AL = m = (n_last + seed) AND (P - 1)
    mov cl, [bz_ltsh + bx]
    mov dl, 1                   ; ITS NEXT CHANGE (SPEC.md 137.13.5.3): a pose
    shl dl, cl                  ; holds B = 1 << shift steps, so the step
    dec dl                      ; count n' = n + (B - 1 - (m AND (B - 1))) + 1
    mov ah, al                  ; is the first whose m crosses into the next
    not ah                      ; pose: bz_lnext
    and ah, dl
    shr al, cl                  ; AL = the pose
    mov dl, ah
    xor dh, dh
    inc dx
    add dx, [bz_nstep]
    mov si, bx
    shl si, 1
    mov [bz_lnext + si], dx
    pop si
    pop dx
    pop cx
    jmp short .out
.post:                          ; (no record read but a new kick's)
    cmp ah, BZ_PK_CKPT
    je .flag
    cmp ah, BZ_PK_CLOCK
    je .clock
    cmp ah, BZ_PK_SIGN
    je .sign
    cmp ah, BZ_FK0              ; wave 9 (137.25.6.3): a FAMILY kind's POSE
    jae .fam                    ; (or a GROUP's, 137.32.5: past BZ_FK0)
    push bx
    shl bx, 1
    mov ax, [bz_pkick + bx]
    cmp ax, [bz_lkick + bx]
    mov [bz_lkick + bx], ax
    pop bx
    je .held
    push si
    push es
    call .rec
    mov al, [es:si + BZP_BLIT]  ; a new kick: its lit frames
    mov [bz_lhold + bx], al
    pop es
    pop si
.held:
    cmp byte [bz_lhold + bx], 1
    sbb al, al
    inc ax                      ; 1 lit (frames left), 0 dark
.out:
    mov [bz_ltru + bx], al
    ret
.rec:                           ; ES:SI = lane BX's record (the callers save both)
    mov es, [bz_cseg]
    jmp bz_lrecsi
.fam:
    push dx
    mov dl, ah                  ; DL the kind, BX the element (a lane's index is
    cmp dl, BZ_PK_GROUP         ; its record's), AH the kind
    jne .fam1
    jmp .grp
.fam1:
    mov al, BZ_HK_POSE
    call bz_fone                ; -> AL the pose
    pop dx
    jmp short .out
; a FLAG (wave 4, SPEC.md 137.14.4.2): FLYING (1) from the step it is first
; touched - its bit of bz_cksn, physics state - and FURLED (0) before
.flag:
    push cx
    push si
    push es
    call .rec
    mov cl, [es:si + BZP_CNUM]
    pop es
    pop si
    mov al, [bz_cksn]
    shr al, cl
    and al, 1
    pop cx
    jmp short .out
; a CLOCK's digit (wave 7, SPEC.md 137.18.5): its PLACE's pose of the seconds
; left, bz_tdig's (written once a second by the step, bz_tdset); a SIGN's
; (wave 8R, SPEC.md 137.22.4.1): bz_nst's byte for its number (+28) - the pose
; is the only state a sign has, written by bz_nset
.clock:
    push bx
    push si
    push es
    call .rec
    mov bl, [es:si + BZP_CPLACE] ; (+26: the digit's place; +16 - +25 are its
    xor bh, bh                  ; post's fields, 137.18.5.3)
    jmp short .cdig
.sign:
    push bx
    push si
    push es
    call .rec
    mov bl, [es:si + BZP_SNUM]
    xor bh, bh
    add bx, bz_nst - bz_tdig
.cdig:
    pop es
    pop si
    mov al, [bz_tdig + bx]
    pop bx
    jmp short .out
; a GROUP lane (SPEC.md 137.32.5): the sum over its entries (+16, four bytes
; each: the member, its kind - 0 no more -, its CLASS MAP, its MULT) of the
; member's POSE's class x MULT
.grp:
    push bx
    push cx
    push si
    push es
    call .rec
    mov cx, BZ_GRP_MMAX         ; CH the sum (0), CL the entries left
.ge:
    mov dl, [es:si + BZP_GENT + 1]
    or dl, dl
    jz .gd
    mov bl, [es:si + BZP_GENT]  ; (BH 0: a lane's index is a byte)
    mov ah, dl
    mov al, BZ_HK_POSE
    call bz_fone                ; -> AL the member's pose
    push cx
    mov cl, al
    shl cl, 1
    mov al, [es:si + BZP_GENT + 2]
    shr al, cl
    and al, 3                   ; its class
    mul byte [es:si + BZP_GENT + 3]
    pop cx
    add ch, al
    add si, 4
    dec cl
    jnz .ge
.gd:
    mov al, ch
    pop es
    pop si
    pop cx
    pop bx
    pop dx
    mov [bz_ltru + bx], al      ; (.out's, out of a short jump's reach)
    ret

; -----------------------------------------------------------------------------
; bz_nset - SIGN BL's pose AL (wave 8R, SPEC.md 137.22.4.1): bz_nst[BL]
; written and every lane of that sign MARKED (137.19.10 item 6), so the pose
; change costs that lane's walk and nothing else; the next walk is made (not
; quiet).  The lanes' kinds are bz_pread's: a play's (before one, bz_nst is
; written directly - bz_pread marks every lane).  Preserves all.
; -----------------------------------------------------------------------------
bz_nset:
    push bx
    push cx
    push si
    push es
    xor bh, bh
    mov [bz_nst + bx], al
    mov cl, bl
    mov es, [bz_cseg]
    xor bx, bx
.l:
    cmp bl, [bz_nlane]
    jae .d
    cmp byte [bz_lknd + bx], BZ_PK_SIGN
    jne .n
    call bz_lrecsi
    cmp [es:si + BZP_SNUM], cl
    jne .n
    mov byte [bz_latt + bx], 1
.n:
    inc bx
    jmp short .l
.d:
    mov byte [bz_lqt], 0
    pop es
    pop si
    pop cx
    pop bx
    ret

; -----------------------------------------------------------------------------
; bz_ldesc - lane BX's descriptor from the per-lane tables bz_pread filled (no
; record read, no MUL, no shift by CL: SPEC.md 137.13.5.2): bz_lbr, bz_lcl,
; bz_lw, bz_lh, its pose maps (bz_lpm, bz_lsz bytes a pose, bz_lsst = 2 w
; their row stride) and its card rows (bz_lq0, bz_lq1: bz_lq's, from
; bz_ltq0 and bz_ltq1).  Preserves all but the flags.
; -----------------------------------------------------------------------------
bz_ldesc:
    push ax
    push si
    mov si, bx
    shl si, 1
    mov ax, [bz_lrw + si]
    mov [bz_lbr], ax
    mov ax, [bz_ltpm + si]
    mov [bz_lpm], ax
    mov ax, [bz_ltq0 + si]
    mov [bz_lq0], ax
    mov ax, [bz_ltq1 + si]
    mov [bz_lq1], ax
    xor ah, ah
    mov al, [bz_ltcl + bx]
    mov [bz_lcl], ax
    mov al, [bz_lhh + bx]
    mov [bz_lh], ax
    mov al, [bz_ltsz + bx]
    mov [bz_lsz], ax
    mov al, [bz_ltw + bx]
    mov [bz_lw], ax
    shl ax, 1
    mov [bz_lsst], ax
    pop si
    pop ax
    ret
; bz_lq - a rectangle's card rows [lq0, lq1) from bz_lbr and bz_lh: (8 brow)
; >> lsh to (8 (brow + h)) >> lsh (the calibration's pseudo-lane: a lane's are
; bz_pread's).  Preserves all but the flags.
bz_lq:
    push ax
    push cx
    mov ax, [bz_lbr]
    mov cl, 3
    shl ax, cl
    mov cl, [bz_lsh]
    shr ax, cl
    mov [bz_lq0], ax
    mov ax, [bz_lh]
    mov cl, 3
    shl ax, cl
    mov cl, [bz_lsh]
    shr ax, cl
    add ax, [bz_lq0]
    mov [bz_lq1], ax
    pop cx
    pop ax
    ret

; AL = a pose -> bz_lsrc, its map words in the course part (a pose's bytes
; are at most 24: a byte MUL).  Preserves all but the flags.
bz_lsrcp:
    push ax
    mul byte [bz_lsz]
    add ax, [bz_lpm]
    mov [bz_lsrc], ax
    pop ax
    ret

; bz_lsync - lane BX's map words to pose AL, in RAM (no card write), and
; bz_ldrw = AL: bz_lmap's copy, from the per-lane tables alone - no
; descriptor is made or left (a lane's pose rows are 2 w bytes apart: no
; source step).  Through DS = ES = the course part's own segment, as bz_lmap.
; Preserves all but the flags.
bz_lsync:
    mov [bz_ldrw + bx], al
    call bz_ltog
    push ax
    push cx
    push dx
    push si
    push di
    push ds
    push es
    mul byte [bz_ltsz + bx]     ; the pose's words (a pose's bytes at most 24)
    mov si, bx
    shl si, 1
    add ax, [bz_ltpm + si]
    mov di, [bz_ltmo + si]
    mov si, ax
    mov al, [bz_ltw + bx]
    xor ah, ah
    mov dx, [bz_rowb]
    sub dx, ax
    sub dx, ax                  ; the map's step past a row's words
    xor cx, cx
    mov ah, [bz_lhh + bx]       ; AL = the words, AH = the block rows
    mov es, [bz_mseg]           ; (the PICTURE part: L and M, 137.30.5)
    push es
    pop ds
.r:
    mov cl, al
    rep movsw
    add di, dx
    dec ah
    jnz .r
    pop es
    pop ds
    pop di
    pop si
    pop dx
    pop cx
    pop ax
    ret

; bz_ltog - SPEC.md 137.42.15: lane BX is now DRAWN in pose AL (its map words
; just written, or about to be, with nothing between): a SEE-SAW lane's
; OCCLUDER TOGGLES written into the course part's records, so the occluder
; pass lays the records of the pose the map shows.  The toggles follow the
; lane's three pose maps: a count of RUNS, each its block row, its first
; record's place in that row and its record count, then a byte a record -
; bits 0 - 4 its s', bit 5 + P set when it is laid in pose P.  A record not
; laid in AL's pose gets s' 0, which no key is under (bz_occ's `ks < s'`).
; Every other lane: the kind's compare.  Through DS = the course part (its
; selector on kern_mega, as bz_lsync).  DS = ours.  Preserves all.
bz_ltog:
    cmp byte [bz_lknd + bx], BZ_FK_SEESAWLANE
    je .go
    ret
.go:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push ds
    mov dl, al                  ; DL = the pose
    mov al, [bz_ltsz + bx]      ; three poses' maps past the first
    mov ah, 3
    mul ah
    shl bx, 1
    mov si, [bz_ltpm + bx]
    add si, ax                  ; SI = the toggles
    mov cl, dl
    mov dh, 20h
    shl dh, cl                  ; DH = the pose's bit
    push es
    push ds
    pop es                      ; ES = ours (bz_osum)
    mov ds, [bz_mseg]           ; (the PICTURE part: L and R, 137.30.5)
    cld
    lodsb
    mov cl, al
    xor ch, ch
    jcxz .out
.run:
    push cx
    lodsw                       ; AL = the block row, AH = the place
    mov bl, al
    xor bh, bh
    shl bx, 1
    cmp bx, 2 * BZ_OSROWS       ; the row's summary (bz_osmake's, made from
    jae .ns                     ; the records as they sat): its greatest s'
    mov byte [es:bz_osum + bx], 0ffh    ; no more, so no row is left early
.ns:
    add bx, [BZC_OCCIDX]
    mov di, [bx]
    mov al, ah
    xor ah, ah
    shl ax, 1
    shl ax, 1
    add di, ax                  ; DI = the run's first record
    lodsb
    mov cl, al                  ; (CH 0)
.rec:
    lodsb
    mov dl, al
    and dl, 1fh                 ; its s'...
    test al, dh
    jnz .on
    xor dl, dl                  ; ...or 0: not laid in this pose
.on:
    mov [di + 1], dl
    add di, BZ_REC
    loop .rec
    pop cx
    loop .run
.out:
    pop es
    pop ds
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; -----------------------------------------------------------------------------
; bz_lmap - THE MAP WRITE: bz_lh block rows of bz_lw words from the course
; part's bz_lsrc (row stride bz_lsst) into the map's rectangle at (bz_lbr,
; bz_lcl), row stride ROWB.  Through DS = ES = the course part's own segment
; (its selector on kern_mega, as the fetch and the Hercules translation
; write it, SPEC.md 137.12.12): offsets under the part's length, nothing
; through CS.  Clobbers AX - DI and BP (bz_wpass's alone: bz_lsync copies
; from the per-lane tables).
; -----------------------------------------------------------------------------
bz_lmap:
    push ds
    push es
    mov di, [bz_lbr]
    shl di, 1
    mov di, [bz_mrow + di]      ; MAP + brow x ROWB
    add di, [bz_lcl]
    add di, [bz_lcl]
    mov si, [bz_lsrc]
    mov ax, [bz_lw]
    mov bx, [bz_lsst]
    sub bx, ax
    sub bx, ax                  ; the source's step past a row's words
    mov dx, [bz_rowb]
    sub dx, ax
    sub dx, ax                  ; ...and the map's
    mov bp, [bz_lh]
    mov es, [bz_mseg]           ; (the PICTURE part: L and M, 137.30.5)
    push es
    pop ds
.r:
    mov cx, ax
    rep movsw
    add si, bx
    add di, dx
    dec bp
    jnz .r
    pop es
    pop ds
    ret

; AX = a0, DX = a1, BX = b0, CX = b1 -> AX = max(a0, b0), DX = min(a1, b1):
; [a0, a1) cut to [b0, b1) (empty when AX >= DX).  Preserves all else.
bz_span:
    cmp ax, bx
    jge .a
    mov ax, bx
.a:
    cmp dx, cx
    jle .b
    mov dx, cx
.b:
    ret

; -----------------------------------------------------------------------------
; bz_lclip - WHERE A COMMIT WRITES (SPEC.md 137.12.4.4 rule 1a): the lane's
; cells inside the SHOWN window (bz_R0, bz_c0: the old start address before the
; flip, the new one after it - the LEAD's) -> bz_lra, card rows and words, and
; their first and last window lines bz_lF, bz_lL; and with bz_lmode 1 (the
; wheel's) the cells rule 1 writes - this frame's entering rows (bz_dr from
; the new window's edge) less the entering column (bz_dc's) - in the slack and
; not on the glass -> bz_lrb.  No other cell: one in the entering COLUMN
; aliases a shown cell (137.2 rule 3), and any other outside the window may.
; Preserves all but the flags.
; -----------------------------------------------------------------------------
bz_lclip:
    push ax
    push bx
    push cx
    push dx
    mov ax, [bz_lq0]
    mov dx, [bz_lq1]
    mov bx, [bz_R0]
    mov cx, bx
    add cx, [bz_H]
    call bz_span
    mov [bz_lra], ax
    mov [bz_lra + 2], dx
    sub ax, bx
    sub dx, bx
    mov cl, [bz_lsh]
    shl ax, cl
    shl dx, cl
    dec dx
    mov [bz_lF], ax
    mov [bz_lL], dx
    mov ax, [bz_lcl]
    mov dx, ax
    add dx, [bz_lw]
    mov bx, [bz_c0]
    mov cx, bx
    add cx, [bz_W]
    call bz_span
    mov [bz_lra + 4], ax
    mov [bz_lra + 6], dx
    xor ax, ax
    mov [bz_lrb], ax            ; (none: r0 = r1)
    mov [bz_lrb + 2], ax
    cmp byte [bz_lmode], 0
    je .out
    mov cx, [bz_dr]
    jcxz .out
    mov bx, [bz_R0n]            ; the entering rows: moving down, the new
    or cx, cx                   ; window's bottom dr; up, its top -dr
    js .up
    add bx, [bz_H]
    sub bx, cx
    add cx, bx
    jmp short .rows
.up:
    neg cx
    add cx, bx
.rows:
    mov ax, [bz_lq0]
    mov dx, [bz_lq1]
    call bz_span
    mov [bz_lrb], ax
    mov [bz_lrb + 2], dx
    mov bx, [bz_c0n]            ; ...and their words: the new window's but the
    mov cx, bx                  ; entering column's (bz_rows's own)
    add cx, [bz_W]
    mov ax, [bz_dc]
    or ax, ax
    jz .cols
    js .left
    dec cx
    jmp short .cols
.left:
    inc bx
.cols:
    mov ax, [bz_lcl]
    mov dx, ax
    add dx, [bz_lw]
    call bz_span
    mov [bz_lrb + 4], ax
    mov [bz_lrb + 6], dx
.out:
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; -----------------------------------------------------------------------------
; bz_wpass - THE COMMIT'S WRITER (SPEC.md 137.13.5.1): bz_lclip's cells - the
; shown window's (bz_lra), then the entering rows' (bz_lrb) - in ONE
; COLUMN-MAJOR pass from the POSE MAP: each block's pose word read once
; through DS (the course part: its selector on kern_mega, nothing through
; CS), stored into the map's word for that cell, and its lines in the column
; written from it by bz_col's own unrolled row macros (BZ_CROW four a block,
; BZ_HROW two).  A commit that is not the WHOLE lane (bz_lwhole) first copies
; the whole pose into the map (bz_lmap), so the map holds the pose when the
; span ends, its cells outside the rectangles included, and the pass's own
; stores are idempotent there.  The order inside the span is free: the beam
; bounds the whole span (137.13.5.1).  Interrupts shut by the caller.  DS =
; ES = ours.  Preserves all but the flags.
; -----------------------------------------------------------------------------
bz_wpass:
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    call bz_lwhole
    je .w
    call bz_lmap
.w:
    mov si, bz_lra
    call bz_wprect
    mov si, bz_lrb
    call bz_wprect
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    ret

; ZF = 1 when bz_lra is the lane's WHOLE rectangle (bz_lq0, bz_lq1, bz_lcl,
; bz_lw): every cell shown, so no entering row meets it either.  Clobbers AX.
bz_lwhole:
    mov ax, [bz_lra]
    cmp ax, [bz_lq0]
    jne .x
    mov ax, [bz_lra + 2]
    cmp ax, [bz_lq1]
    jne .x
    mov ax, [bz_lra + 4]
    cmp ax, [bz_lcl]
    jne .x
    neg ax
    add ax, [bz_lra + 6]
    cmp ax, [bz_lw]
.x:
    ret

; bz_wprect - rectangle SI (card rows [r0, r1), words [x0, x1)) of the lane
; whose pose is at bz_lsrc (row stride bz_lsst), column by column.  Its FRAME
; is on the stack (SS), the same for every column but the three words a
; column steps: [+0] the columns left, [+2] the column's first pose word, [+4]
; its first map entry, [+6] its first row's card address, [+8] that row's
; line word in its block, [+10] the HEAD's rows (the first block entered
; below its top, else 0), [+12] the WHOLE blocks (low byte) and the TAIL's
; rows (high), [+14] (rows - 1) rb, [+16] the card's column writer, [+18]
; its one-row writer; [+11] holds the rows a block.  A column whose rows
; cross the ring's end (once at most: rare) is written a row at a time, each
; row's address masked (.slow).  DS = ES = ours.  Clobbers AX - DI, BP.
BZ_WPF      equ 20                  ; the frame's bytes
%if BZ_WPF != 20
 %error "bz_wprect's ADD SP, 20 is the frame's bytes (tools/stkbalance.py reads the number)"
%endif
bz_wprect:
    cmp byte [bz_vga], 0        ; THE VGA's commit (SPEC.md 137.46.6): no ring
    je .c                       ; end to cross, the part's
    BZ_VCALL BZV_WPRECT
    ret
.c:
    mov cx, [si + 2]
    sub cx, [si]                ; CX = the rows
    jle .x
    mov ax, [si + 6]
    sub ax, [si + 4]            ; AX = the words
    jg .go
.x:
    ret
.go:
    push ds
    push es
    mov bp, ax                  ; BP = the words
    mov ax, bz_wpc1
    mov bx, bz_wpc
    cmp byte [bz_herc], 0
    je .wr
    mov ax, bz_wph1
    mov bx, bz_wph
.wr:
    push ax                     ; [+18]
    push bx                     ; [+16]
    mov al, cl
    dec ax
    mul byte [bz_rb]
    push ax                     ; [+14] (rows - 1) rb (the rows at most 12)
    mov dl, cl                  ; DL = the rows
    mov cl, [bz_lsh]
    mov bx, [si]
    shl bx, cl                  ; BX = L0, the first row's line
    mov di, bx
    and di, 7                   ; DI = its line in its block
    mov ax, di
    shr al, cl                  ; AL = j, its row in its block
    mov ch, 8
    shr ch, cl                  ; CH = RB, the rows a block
    mov ah, ch
    sub ah, al                  ; AH = those left in its block
    cmp ah, ch
    jne .hd
    xor ah, ah                  ; (entered at its top: no head)
.hd:
    cmp ah, dl
    jbe .hd2
    mov ah, dl                  ; AH = the head's rows
.hd2:
    mov al, dl
    sub al, ah                  ; AL = the rows after it
    mov dl, ah
    mov dh, ch                  ; DH = RB
    neg cl
    add cl, 3                   ; RB = 1 << CL
    dec ch
    mov ah, al
    and ah, ch                  ; AH = the tail's rows
    shr al, cl                  ; AL = the whole blocks
    push ax                     ; [+12]
    push dx                     ; [+10] the head's rows, RB
    shl di, 1
    push di                     ; [+8]
    mov ax, [si]
    mul word [bz_rb]
    mov di, [si + 4]
    shl di, 1                   ; DI = 2 x0
    add ax, di
    and ah, 1fh
    push ax                     ; [+6] (rb r0 + 2 x0) mod 8192
    mov cl, 3
    shr bx, cl                  ; BX = the first block's row
    shl bx, 1
    mov ax, [bz_mrow + bx]      ; MAP + its row x ROWB
    shr bx, 1
    add ax, di
    push ax                     ; [+4]
    sub bx, [bz_lbr]            ; BX = the first block's row in the lane
    sub di, [bz_lcl]
    sub di, [bz_lcl]
    mov ax, [bz_lsrc]
    add ax, di
    mov dx, [bz_lsst]           ; DX = the pose map's row stride (kept)
    jmp short .br
.brl:
    add ax, dx
.br:
    dec bx
    jns .brl
    push ax                     ; [+2]
    push bp                     ; [+0]
    mov es, [bz_vseg]
    mov ds, [bz_mseg]           ; (the PICTURE part: L, M and B, 137.30.5)
.col:                           ; A COLUMN: its first block's pose word read
    mov bp, sp                  ; and stored, then the card's writer, told
    mov di, [bp + 6]            ; by CF = 0 that the column's rows cross the
    mov bx, [bp + 4]            ; ring's end (once at most: then each row's
    mov si, [bp + 2]            ; address is masked)
    mov si, [si]                ; the first block's pose word (DS = the part)
    mov [bx], si                ; ...into the map
    add si, [bp + 8]            ; SI = the first row's line
    mov ax, di
    add ax, [bp + 14]
    cmp ax, 2000h
    mov cx, [bp + 12]
    mov al, [bp + 10]
    jae .slow
    call word [bp + 16]
.cn:
    mov bp, sp
    add word [bp + 2], 2
    add word [bp + 4], 2
    mov ax, [bp + 6]
    inc ax
    inc ax
    and ah, 1fh
    mov [bp + 6], ax
    dec word [bp]
    jnz .col
    add sp, 20                  ; (the frame: BZ_WPF)
    pop es
    pop ds
    ret
.slow:                          ; ACROSS THE RING'S END: the same blocks a row
    push word [bp + 2]          ; at a time, each row's address masked, by
    or al, al                   ; the card's one-row writer (the pose word's
    jnz .s1                     ; address on the stack, walked here)
    mov al, ch
    or cl, cl
    jz .s0
    mov al, [bp + 11]
    jmp short .s2
.s0:
    mov ch, cl
.s1:
    inc cx
.s2:
    push ax
    and di, 1fffh
    call word [bp + 18]
    pop ax
    dec al
    jnz .s2
    pop si
    add si, dx
    push si
    add bx, [BZC_ROWB]
    dec cl
    jz .st
    mov al, [bp + 11]
.sl:
    pop si
    push si
    mov si, [si]
    mov [bx], si
    jmp short .s2
.st:
    mov al, ch
    or al, al
    jz .sx
    mov ch, cl
    inc cx
    jmp short .sl
.sx:
    pop si
    jmp short .cn

; the column writers, called from bz_wprect.col: DS = the part, ES = the
; card, BP = the frame, BX = the first block's map entry, SI = its first
; row's line (that block's pose word read and stored), DI = that row's card
; address, DX = the pose map's stride, CL = the whole blocks, CH = the tail's
; rows, AL = the head's rows.  Clobber AX, BX, CX, SI, DI, BP.  And each
; card's ONE-ROW writer (bz_wpc1, bz_wph1: bz_wprect.slow's).
bz_wpc:                         ; THE CGA: four rows a block, two lines each
    mov bp, [bp + 2]            ; BP = the first block's pose word
    or al, al
    jnz .one                    ; a head: the block loaded, AL rows of it
    mov al, ch
    or cl, cl
    jnz .c4                     ; else a whole block, loaded
    mov ch, cl                  ; else the tail is the block loaded
.one:
    inc cx                      ; (one block more for the loop to count)
.disp:                          ; AL = 1 - 3 rows of the block loaded
    cmp al, 2
    jb .c1
    je .c2
    jmp short .c3
.blk:
    mov si, [ds:bp]             ; the block's pose word (BP would be SS's)
    mov [bx], si                ; ...into the map
.c4:
    BZ_CROW
.c3:
    BZ_CROW
.c2:
    BZ_CROW
.c1:
    BZ_CROW
    add bp, dx
    add bx, [BZC_ROWB]
    dec cl
    jnz .blk
    mov al, ch                  ; the tail
    or al, al
    jz .x
    mov ch, cl
    inc cx
    mov si, [ds:bp]
    mov [bx], si
    jmp short .disp
.x:
    ret
bz_wpc1:
    BZ_CROW
    ret

bz_wph:                         ; THE HERCULES: two rows a block, four lines each
    mov bp, [bp + 2]
    or al, al
    jnz .one
    or cl, cl
    jnz .c2
    mov ch, cl
.one:
    inc cx
    jmp short .c1
.blk:
    mov si, [ds:bp]
    mov [bx], si
.c2:
    BZ_HROW
.c1:
    BZ_HROW
    add bp, dx
    add bx, [BZC_ROWB]
    dec cl
    jnz .blk
    or ch, ch
    jz .x
    mov ch, cl
    inc cx
    mov si, [ds:bp]
    mov [bx], si
    jmp short .c1
.x:
    ret
bz_wph1:
    BZ_HROW
    ret

; -----------------------------------------------------------------------------
; bz_lcost - lane BX's commit's cost' in PIT counts (SPEC.md 137.13.5.2): a
; WHOLE commit's (bz_lwhole) from bz_lcf, which bz_wcalib filled, else
; bz_lcraw's; cost' = cost x 100 / trim only while the trim is under 100.
; -> AX (FFFFh when it does not fit a word: never takes the wheel).
; Preserves all else.
; -----------------------------------------------------------------------------
bz_lcost:
    call bz_lwhole
    jne .f
    push bx
    shl bx, 1
    mov ax, [bz_lcf + bx]
    pop bx
    jmp short .t
.f:
    call bz_lcraw
.t:
    cmp word [bz_trim], 100
    jae .out
    cmp ax, 0ffffh
    je .out
    push cx
    push dx
    mov cx, 100
    mul cx
    mov cx, [bz_trim]
    cmp dx, cx
    jae .big
    div cx
    jmp short .o2
.big:
    mov ax, 0ffffh
.o2:
    pop dx
    pop cx
.out:
    ret

; bz_lcraw - the commit's cost in PIT counts, the model (SPEC.md 137.13.5.2):
;   warr + (sum over bz_lra and bz_lrb of words (wcw + lines wlw)) >> 4
;        [+ BZ_WRB: a second rectangle]
;        [+ BZ_WMF + (BZ_WMR + BZ_WMW w) h: not the whole lane]
;        [+ bz_lwrp's, each rectangle: lane BX's columns cross the ring's end]
; BX = the lane.  -> AX, FFFFh when it does not fit a word.  Preserves all
; else.
bz_lcraw:
    push bx
    push cx
    push dx
    push si
    push di
    xor si, si
    xor di, di                  ; SI:DI = the sum, 1/16 counts
    cmp byte [bz_lxw + bx], 0
    je .nx
    mov bx, bz_lra              ; (a lane whose columns cross the ring's end:
    call bz_lwrp                ; the pass's row-at-a-time path, priced)
    mov bx, bz_lrb
    call bz_lwrp
.nx:
    mov bx, bz_lra
    call .rect
    mov bx, bz_lrb
    call .rect
    jnc .nb
    add di, BZ_WRB * 16         ; (a second rectangle: its set-up, which no
    adc si, 0                   ; calibration commit runs)
.nb:
    call bz_lwhole
    je .wh
    mov al, BZ_WMW              ; (not the whole lane: the pose copied first,
    mul byte [bz_lw]            ; a block row at a time)
    add ax, BZ_WMR
    mul word [bz_lh]
    add ax, BZ_WMF
    mov dx, 16
    mul dx
    add di, ax
    adc si, dx
.wh:
    mov ax, di
    mov dx, si
    mov cx, 4
.sh:
    shr dx, 1
    rcr ax, 1
    loop .sh
    add ax, [bz_warr]
    adc dx, 0
    jz .out
    mov ax, 0ffffh
.out:
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret
.rect:                          ; BX = a rect: its words (wcw + lines wlw)
    mov ax, [bx + 2]            ; into SI:DI; CF = 1 when it has cells
    sub ax, [bx]
    jle .rn
    mov cx, [bx + 6]
    sub cx, [bx + 4]
    jle .rn
    push cx
    mov cl, [bz_lsh]
    shl ax, cl                  ; the lines
    pop cx
    mul word [bz_wlw]
    add ax, [bz_wcw]
    adc dx, 0
    jz .ok
    mov ax, 0ffffh
.ok:
    mul cx
    add di, ax
    adc si, dx
    stc
    ret
.rn:
    clc
    ret

; bz_lwrp - rectangle BX's (card rows [r0, r1), words [x0, x1)) price on
; bz_wprect's ROW-AT-A-TIME path (.slow, SPEC.md 137.13.5.1) when a column of
; it crosses the ring's end - bz_wprect's own test (a column's last row's
; offset at 2000h or past), made for its LAST column - every column charged
; (an upper bound) rows x BZ_WXR and the blocks it visits x BZ_WXB, PIT
; counts, added x 16 into SI:DI.  Whether a lane crosses is fixed (card
; offsets are absolute, rb R + 2 x mod 8K), so bz_wcalib flags the lanes
; (bz_lxw) and bz_lcraw asks only for those.  Preserves all but SI, DI.
bz_lwrp:
    cmp byte [bz_vga], 0        ; (the VGA's ring is 64 KB: no column of a lane
    jne bz_lwrp.r               ; ever crosses it, 137.46.3)
    push ax
    push bx
    push cx
    push dx
    push bp
    mov cx, [bx + 2]
    sub cx, [bx]                ; CX = the rows
    cmp cx, 2
    jl .x                       ; (one row never crosses)
    mov bp, [bx + 6]
    sub bp, [bx + 4]            ; BP = the words
    jle .x
    mov al, cl
    dec ax
    mul byte [bz_rb]
    push ax                     ; (rows - 1) rb
    mov ax, [bx]
    mul word [bz_rb]
    add ax, [bx + 4]
    add ax, [bx + 4]
    and ah, 1fh                 ; the first row's offset (bz_wprect's [+6])
    pop dx
    add ax, dx
    add ax, bp
    add ax, bp                  ; the last column's last row's, + 2
    cmp ax, 2000h + 2
    jb .x
    mov ax, [bx + 2]
    mov dx, [bx]
    push cx
    mov cl, [bz_lsh]
    shl ax, cl
    dec ax
    shl dx, cl
    mov cl, 3
    shr ax, cl
    shr dx, cl
    pop cx
    sub ax, dx
    inc ax                      ; the blocks a column visits
    mov dx, BZ_WXB
    mul dx
    xchg ax, cx                 ; CX = their price, AX = the rows
    mov dx, BZ_WXR
    mul dx
    add ax, cx                  ; a column's
    mul bp
    mov cx, 16
    mul cx
    add di, ax
    adc si, dx
.x:
    pop bp
    pop dx
    pop cx
    pop bx
    pop ax
.r:
    ret

; -----------------------------------------------------------------------------
; the clock, the wheel's way (SPEC.md 137.12.5.3).  bz_elap: BX = a sample's
; bz_subs, CX = its count -> DX:AX = the PIT counts from it to the last sample.
; Preserves all else.  bz_wnow: AX = the counts from the last wait's sample S
; (bz_vsubs, bz_vpit) to the last sample, CF = 1 when that is past a word (no
; reckoning reaches that far).  Clobbers DX.
; -----------------------------------------------------------------------------
bz_elap:
    mov ax, [bz_subs]
    sub ax, bx
    xor dx, dx                  ; (0 or 1 sub-tick, nearly always: no MUL,
    or ax, ax                   ; as bz_mark)
    jz .ph
    cmp ax, 1
    jne .mul
    mov ax, BZ_SUB
    jmp short .ph
.mul:
    mov dx, BZ_SUB
    mul dx
.ph:
    add ax, cx
    adc dx, 0
    sub ax, [bz_pitl]
    sbb dx, 0
    ret

bz_wnow:
    push bx
    push cx
    mov bx, [bz_vsubs]
    mov cx, [bz_vpit]
    call bz_elap
    pop cx
    pop bx
    or dx, dx
    jz .ok
    stc
    ret
.ok:
    clc
    ret

; bz_wreck - the rise between lo and hi after S, and the deadline: bz_vedge 1
; (the wait saw it) lo = -BZ_VLAT, hi = 0; 0 (already high) lo = -16 lines,
; hi = +BZ_VLAT; deadline = lo + REFP - BZ_WMARG.  Preserves all but the flags.
bz_wreck:
    push ax
    push cx
    cmp byte [bz_vedge], 0
    je .high
    mov word [bz_wlo], -BZ_VLAT
    mov word [bz_whi], 0
    jmp short .dl
.high:
    mov ax, [bz_wlb]
    mov cl, 4
    shl ax, cl
    neg ax
    mov [bz_wlo], ax
    mov word [bz_whi], BZ_VLAT
.dl:
    mov ax, [bz_wlo]
    add ax, [bz_wrefp]
    sub ax, BZ_WMARG
    mov [bz_wdl], ax
    pop cx
    pop ax
    ret

; AX = AHEAD's bound for bz_lF: lo + (B0 + F - BZ_WGRD) x the short line, the
; latest the beam reaches the lane's first shown line.  bz_wbehind: AX = its
; pass time, hi + (B0 + L + 1 + BZ_WGRD) x the long line.  Preserve all else.
bz_wahead:
    push dx
    mov ax, [bz_lF]
    add ax, [bz_wb0]
    sub ax, BZ_WGRD
    mul word [bz_wla]
    add ax, [bz_wlo]
    pop dx
    ret

bz_wbehind:
    push dx
    mov ax, [bz_lL]
    add ax, [bz_wb0]
    add ax, 1 + BZ_WGRD
    mul word [bz_wlb]
    add ax, [bz_whi]
    pop dx
    ret

; bz_wprep - lane AL ready to commit at its true pose: its descriptor, its
; pose's source, bz_lclip's cells (by bz_lmode), and its cost' in bz_wcst.
; Preserves all but the flags.
bz_wprep:
    push ax
    push bx
    mov bl, al
    xor bh, bh
    call bz_ldesc
    mov al, [bz_ltru + bx]
    call bz_lsrcp
    call bz_lclip
    call bz_lcost
    mov [bz_wcst], ax
    pop bx
    pop ax
    ret

; -----------------------------------------------------------------------------
; bz_wcommit - THE COMMIT of lane AL, bz_wprep'd: interrupts SHUT for the
; pass (the map's words and the card's) and a closing clock sample (TITHE's span: one commit,
; no tick ISR - a FASTTICK sub-tick held pending by it is late by about a
; tenth of a sub-tick and never lost, 137.12.5.3); then bz_ldrw = the true
; pose (a change, always: the lane was due), its age 0, bz_wcom, and THE TRIM
; against the deadline bz_wdl: past it, trim = max(30, trim - 12) and
; bz_wover; else trim = min(100, trim + 1).  Preserves all but the flags.
; -----------------------------------------------------------------------------
bz_wcommit:
    push ax
    push bx
    push dx
    mov bl, al
    xor bh, bh
    call bz_wcore
    mov al, [bz_ltru + bx]
    mov [bz_ldrw + bx], al
    call bz_ltog                ; (SPEC.md 137.42.15: a see-saw lane's occluders)
    mov byte [bz_lage + bx], 0
    inc word [bz_wcom]
    call bz_wnow
    jc .over
    cmp ax, [bz_wdl]
    ja .over
    cmp word [bz_trim], 100
    jae .out
    inc word [bz_trim]
    jmp short .out
.over:
    inc word [bz_wover]
    mov ax, [bz_trim]
    sub ax, BZ_TRIMDN
    cmp ax, BZ_TRIMMIN
    jge .t
    mov ax, BZ_TRIMMIN
.t:
    mov [bz_trim], ax
    cmp ax, [bz_wtmin]
    jae .out
    mov [bz_wtmin], ax
.out:
    pop dx
    pop bx
    pop ax
    ret

; bz_wcore - a commit's timed span: interrupts shut, the pass (the map's words
; and the card's, SPEC.md 137.13.5.1), the closing clock sample.  Preserves
; all but the flags.
bz_wcore:
    pushf
    cli
    call bz_wpass
    call bz_clk_sample
    popf
    ret

; -----------------------------------------------------------------------------
; bz_wheel - THE WHEEL (SPEC.md 137.12.5.3), at bz_tw after the rows: the
; candidates bz_props listed (due, shown), in raster order, committed in the
; time before the NEXT sync, reckoned from the last wait's sample.  Skipped
; (bz_wskip, the candidates staying due: late, never slowed) when the last
; wait timed out or followed a full write, or the frame is already past its
; first sync's deadline - it presents at a later sync anyway, across a refresh
; known only to a few counts.  Each candidate is PREPARED ONCE, before any
; test - while the clock leaves room to prepare it and commit it (bz_wroom;
; none prepared is a skip), and after the first while it leaves room to
; commit the cheapest prepared one too: its lane state, cost', AHEAD bound and BEHIND time into a slot
; (bz_wct), and one whose rect meets one of the frame's boxes is DROPPED -
; the box composed its drawn pose from the map before the wheel and is
; written after the flip, so it stays due (137.12.4.2).  Every test is then a
; clock sample and the arithmetic, and it and its commit are ONE critical
; section (no tick between the decision and the commit's start); and every
; test first STOPS the wheel when not even the cheapest candidate (bz_wmin)
; would end by the deadline.  Pass 1, AHEAD: each candidate whose commit ends
; before the latest beam reaches its first shown line and before the
; deadline.  Pass 2, BEHIND: each left as the earliest beam passes its last
; line, SPINNING on the clock until then (idle: the wait's time, interrupts
; open between the turns) when the commit still ends by the deadline, judged
; again at the sample it starts on; one that does not fit after the beam but
; would now is the beam's, marked for the LEAD (the first such); one that
; does not fit at all STOPS the walk - the credit is the contract.
; Preserves nothing.
; -----------------------------------------------------------------------------
bz_wheel:
    mov byte [bz_wld], 0
    cmp byte [bz_wcn], 0
    je .out
    call bz_wclk                ; a finish's clock digits: one group, first,
    cmp byte [bz_wcn], 0        ; whatever the room (and out of the list)
    je .out
    cmp byte [bz_wvok], 0
    je .skip
    push ds
    pop es
    call bz_wreck
    mov byte [bz_lmode], 1      ; the shown cells and the entering rows'
    mov word [bz_wmin], 0ffffh
    xor bx, bx
.pr:                            ; EACH CANDIDATE PREPARED ONCE, while the
    cmp bl, [bz_wcn]            ; clock leaves room to prepare it and commit
    jae .p1                     ; it (bz_wroom: a preparation is real time,
    call bz_wroom               ; and on a frame already past its deadline
    jc .p1                      ; it is what makes the frame miss) - and,
    cmp word [bz_wmin], 0ffffh  ; once one is prepared, while it leaves room
    je .pp                      ; to commit the cheapest prepared one after
    sub ax, [bz_warr]           ; it (a commit, not another preparation)
    add ax, [bz_wmin]
    jc .p1
    cmp [bz_wdl], ax
    jb .p1
.pp:
    mov al, [bz_wcl + bx]
    call bz_wprep
    call bz_lrect
    call bz_wboxm               ; meeting a box: never the wheel's
    jnc .pk
    or byte [bz_wcl + bx], 80h
    jmp short .pn
.pk:
    call bz_wslot
    call bz_wsave
    call bz_wahead
    mov [si + 2 * BZ_WBLK], ax
    call bz_wbehind
    mov [si + 2 * BZ_WBLK + 2], ax
    mov ax, [bz_wcst]
    cmp ax, [bz_wmin]
    jae .pn
    mov [bz_wmin], ax
.pn:
    inc bx
    jmp short .pr
.p1:
    mov [bz_wnp], bl            ; the candidates the passes walk
    or bl, bl                   ; none prepared: no room, skipped
    jz .skip
    call bz_clk_sample          ; past the deadline already: skipped
    call bz_wnow
    jc .skip
    cmp ax, [bz_wdl]
    ja .skip
    xor bx, bx
.a:                             ; PASS 1: AHEAD of the beam
    cmp bl, [bz_wnp]
    jae .p2
    test byte [bz_wcl + bx], 80h
    jnz .an
    call bz_wslot
    pushf
    cli
    call bz_wtest               ; DX = now; CF = 1: nothing fits, STOP
    jc .stop
    add dx, [si + BZ_WCSTO]
    jc .anf
    cmp dx, [si + 2 * BZ_WBLK]
    ja .anf
    cmp dx, [bz_wdl]
    ja .anf
    call bz_wload
    mov al, [bz_wcl + bx]
    call bz_wcommit
    or byte [bz_wcl + bx], 80h
.anf:
    popf
.an:
    inc bx
    jmp short .a
.stop:
    popf
    ret
.p2:                            ; PASS 2: BEHIND it, as it passes each
    xor bx, bx
.b:
    cmp bl, [bz_wnp]
    jae .out
    test byte [bz_wcl + bx], 80h
    jnz .bn
    call bz_wslot
.bs:
    pushf
    cli
    call bz_wtest
    jc .stop
    mov ax, [si + 2 * BZ_WBLK + 2] ; AX = t, the beam past its last line
    cmp dx, ax
    jae .now
    add ax, [si + BZ_WCSTO]     ; t + cost' by the deadline: SPIN until
    jc .bnf                     ; the beam is past it
    cmp ax, [bz_wdl]
    ja .bnf
    popf
    jmp short .bs
.now:
    mov ax, dx                  ; past it: now + cost' by the deadline,
    add ax, [si + BZ_WCSTO]     ; judged at the sample the commit starts on,
    jc .stop                    ; or STOP
    cmp ax, [bz_wdl]
    ja .stop
    call bz_wload
    mov al, [bz_wcl + bx]
    call bz_wcommit
    popf
    jmp short .bn
.bnf:
    mov ax, dx                  ; now + cost' past the deadline: STOP; else
    add ax, [si + BZ_WCSTO]     ; the beam keeps it from this wait: the
    jc .stop                    ; LEAD's, the first such
    cmp ax, [bz_wdl]
    ja .stop
    popf
    cmp byte [bz_wld], 0
    jne .bn
    mov al, [bz_wcl + bx]
    inc ax
    mov [bz_wld], al
.bn:
    inc bx
    jmp short .b
.skip:
    inc word [bz_wskip]
.out:
    ret

; bz_wclk - THE CLOCK GROUP (SPEC.md 137.22.6.1), in a finish (bz_fcnt > 1),
; at the wheel's top: the flash's digits reach the glass in ONE frame - the
; first after they change - and are taken out of the list.  When every clock
; digit due and shown (bz_wgcn) is a candidate and none meets one of the
; frame's boxes, each is PREPARED (whatever the clock's room: the finish's
; frames are not paced by the wheel's credit) and they commit back to back
; with interrupts shut: AHEAD of the beam when the whole group ends before it
; reaches the group's first line, else once it has passed the group's last
; (spinning, interrupts open between turns, as pass 2) - past the deadline if
; it must: that frame presents a refresh later, with the camera held.  With
; no rise to reckon from (bz_wvok 0) they commit at once.  Otherwise they all
; stay due for the next frame.  A commit here is bz_wcommit's without the
; trim (an overrun of choice is not the calibration's).  Preserves nothing.
bz_wclk:
    cmp byte [bz_fcnt], 1
    jbe .r
    push ds
    pop es
    xor bx, bx
    xor cx, cx                  ; CL the clock candidates
.l:
    cmp bl, [bz_wcn]
    jae .e
    call .clk
    jne .n
    inc cl
.n:
    inc bx
    jmp short .l
.e:
    or cl, cl
    jz .r
    cmp cl, [bz_wgcn]           ; (one due and shown is not listed: wait)
    jne .drop
    call bz_wreck
    mov byte [bz_lmode], 1
    xor dx, dx                  ; DX the group's cost'
    mov word [bz_wgca], 0ffffh
    mov [bz_wgcb], dx
    xor bx, bx
.p:
    cmp bl, [bz_wcn]
    jae .t
    call .clk
    jne .pn
    call bz_wprep
    call bz_lrect
    call bz_wboxm               ; (a box composed its drawn pose: wait)
    jc .drop
    call bz_wslot
    call bz_wsave
    call bz_wahead
    cmp ax, [bz_wgca]
    jae .p1
    mov [bz_wgca], ax
.p1:
    call bz_wbehind
    cmp ax, [bz_wgcb]
    jbe .p2
    mov [bz_wgcb], ax
.p2:
    add dx, [bz_wcst]
    jnc .pn
    mov dx, 0ffffh
.pn:
    inc bx
    jmp short .p
.t:
    pushf
    cli
    cmp byte [bz_wvok], 0       ; (no rise known: now)
    je .go
    call .now
    jc .go
    add ax, dx
    jc .sp
    cmp ax, [bz_wgca]           ; AHEAD of the beam
    jbe .go
.sp:
    popf                        ; BEHIND it: spin until it has passed
    pushf
    cli
    call .now
    jc .go
    cmp ax, [bz_wgcb]
    jb .sp
.go:
    xor bx, bx
.g:
    cmp bl, [bz_wcn]
    jae .gx
    call .clk
    jne .gn
    call bz_wslot
    call bz_wload
    push bx
    mov bl, al
    xor bh, bh
    call bz_wcore
    mov al, [bz_ltru + bx]
    mov [bz_ldrw + bx], al
    call bz_ltog                ; (SPEC.md 137.42.15: a see-saw lane's occluders)
    mov byte [bz_lage + bx], 0
    inc word [bz_wcom]
    pop bx
.gn:
    inc bx
    jmp short .g
.gx:
    popf
.drop:                          ; every clock out of the wheel's list
    xor bx, bx
.d:
    cmp bl, [bz_wcn]
    jae .r
    call .clk
    je .dd
    inc bx
    jmp short .d
.dd:
    push bx
    mov bl, al
    call bz_wdrop
    pop bx
    jmp short .d
.r:
    ret
; candidate BX: AL = its lane, ZF = 1 when that lane is a clock's digit
.clk:
    push bx
    mov al, [bz_wcl + bx]
    and al, 7fh
    mov bl, al
    xor bh, bh
    cmp byte [bz_lknd + bx], BZ_PK_CLOCK
    pop bx
    ret
; AX = now (bz_wnow), CF = 1 past a word
.now:
    call bz_clk_sample
    jmp bz_wnow

; bz_wroom - CF = 1 when the clock leaves no room before the deadline to
; PREPARE one more candidate (BZ_WPRP) and commit it at the commit's fixed part
; (bz_warr) - the wheel stops preparing there, and with none prepared it is
; skipped.  Clobbers AX, DX.
bz_wroom:
    call bz_clk_sample
    call bz_wnow
    jc .x
    add ax, BZ_WPRP
    jc .x
    add ax, [bz_warr]
    jc .x
    cmp [bz_wdl], ax            ; (CF = 1: the deadline is before it)
    ret
.x:
    stc
    ret

; bz_wtest - a wheel test's clock, interrupts shut by the caller: DX = now
; (bz_wnow), CF = 1 when it is past a word or not even the cheapest
; candidate's commit (bz_wmin) would end by the deadline.  Clobbers AX.
bz_wtest:
    call bz_clk_sample
    call bz_wnow
    jc .x
    mov dx, ax
    add ax, [bz_wmin]
    jc .x
    cmp [bz_wdl], ax            ; (CF = 1: the deadline is before it)
    ret
.x:
    stc
    ret

; BX = a candidate's index -> SI = its slot in bz_wct.  Preserves all else.
bz_wslot:
    push ax
    mov ax, bx
    shl ax, 1
    mov si, ax                  ; 2i
    shl ax, 1
    shl ax, 1
    add si, ax                  ; 10i
    shl ax, 1
    shl ax, 1
    add si, ax                  ; x BZ_WSLOT (42)
    add si, bz_wct
    pop ax
    ret
%if BZ_WSLOT != 42
 %error "bz_wslot scales a candidate's index by 42 = BZ_WSLOT"
%endif

; bz_wsave - the lane state (BZ_WBLK words from bz_lbr) into slot SI;
; bz_wload - back from it.  ES = ours.  Preserve all but the flags.
bz_wsave:
    push cx
    push si
    push di
    mov di, si
    mov si, bz_lbr
    jmp short bz_wload.cp
bz_wload:
    push cx
    push si
    push di
    mov di, bz_lbr
.cp:
    mov cx, BZ_WBLK
    rep movsw
    pop di
    pop si
    pop cx
    ret

; CF = 1 when bz_lrc (words x lines, inclusive) meets one of this frame's
; boxes (bz_boxes: x0, y0, w, h).  Preserves all but the flags.
bz_wboxm:
    push ax
    push cx
    push si
    mov si, bz_boxes
    mov cx, [bz_nbox]
    jcxz .no
.b:
    mov ax, [si]
    cmp ax, [bz_lrc + 2]
    jg .n
    add ax, [si + 4]
    cmp ax, [bz_lrc]
    jle .n
    mov ax, [si + 2]
    cmp ax, [bz_lrc + 6]
    jg .n
    add ax, [si + 6]
    cmp ax, [bz_lrc + 4]
    jle .n
    stc
    jmp short .out
.n:
    add si, BZ_BOXD
    loop .b
.no:
    clc
.out:
    pop si
    pop cx
    pop ax
    ret

; -----------------------------------------------------------------------------
; bz_lead - RULE 5, THE LEAD (SPEC.md 137.12.5.3), after the column and the
; boxes: at most one commit - the lane the frame's wheel marked, when the frame
; is LIGHT (bz_heavy 0 and no contact group: the capture frame's rotor has
; bz_heavy 0) and its wait saw the rise without a time-out, the lane still
; due, its cells in the NEW window only (bz_R0, bz_c0 since bz_tf), ending
; before its AHEAD bound for its first line there and before its BUDGET -
; BZ_WLBUD / 8 of a refresh after this frame's wait - whichever is earlier
; (the lead's time is the next frame's: it is busy).  The preparation is
; billed with the commit: BX = the part the next mark closes, and a lead first
; closes it and bills itself to the box write's (BX = 5 x 4 out).  The test
; and the commit are one critical section; the commit's trim judges it against
; that deadline.  Preserves nothing but BX's meaning.
; -----------------------------------------------------------------------------
bz_lead:
    mov al, [bz_wld]
    or al, al
    jz .out
    cmp byte [bz_heavy], 0
    jne .out
    cmp byte [bz_ctype], 0
    jne .out
    cmp byte [bz_wvok], 0
    je short .out               ; (SHORT: .out is 124 bytes on, 127 with BZDEV's
                                ; marks - NASM's passes made it a jump round a
                                ; near one, 12 clk more a frame, when code
                                ; elsewhere moved: SPEC.md 137.30.12.6)
    dec ax
    mov cl, al                  ; CL = the lane
    push bx
    mov bl, al
    xor bh, bh
    mov ah, [bz_ltru + bx]
    cmp ah, [bz_ldrw + bx]
    pop bx
    je .out
    cmp bx, 5 * 4
    je .m
    BZ_MARKM
    mov bx, 5 * 4
.m:
    push ds
    pop es
    mov byte [bz_lmode], 0
    mov al, cl
    call bz_wprep
    mov dx, [bz_lra]
    cmp dx, [bz_lra + 2]
    jge .out
    mov dx, [bz_lra + 4]
    cmp dx, [bz_lra + 6]
    jge .out
    call bz_wreck
    call bz_wahead
    mov si, ax                  ; SI = AHEAD's bound
    mov ax, [bz_wrefp]
    shr ax, 1
    shr ax, 1
    shr ax, 1
    mov dx, BZ_WLBUD
    mul dx                      ; AX = the budget
    cmp ax, si
    jbe .dl
    mov ax, si
.dl:
    mov [bz_wdl], ax
    pushf
    cli
    call bz_clk_sample
    call bz_wnow
    jc .no
    add ax, [bz_wcst]
    jc .no
    cmp ax, [bz_wdl]
    ja .no
    mov al, cl
    call bz_wcommit
    popf
    inc word [bz_wlead]
    ret
.no:
    popf
.out:
    ret

; -----------------------------------------------------------------------------
; bz_wcalib - THE CALIBRATION (SPEC.md 137.12.5.4, 137.13.5.2), once a launch,
; at the end of its first full write and before its sub-ticks are discarded:
; the COMMIT path itself - the pass, the closing clock sample - on a
; pseudo-lane whose pose map is its own map words, over 1 block row x 4
; words, 3 x 4 and 3 x 2, eight times each, one commit a span, interrupts
; shut inside each.  Idempotent: the words are stored onto themselves and the
; full write has just put exactly those bytes on the card from the same map.
; The rectangle is the first of the window's four corners holding no lane, no
; track and none of the ball's footprint (bz_wcorner; the tool refuses a
; course without one).  With T1, T3, T3n the three means, in PIT counts:
;   wlw = 16 (T3 - T1) / (16 x 4), wcw = 16 (T3 - T3n) / 2 - 24 wlw
;   (1/16 counts), warr = T1 - (4 (wcw + 8 wlw)) >> 4, each at least 1.
; Then (with or without a corner) bz_lcf: each lane's WHOLE commit's cost
; by the model (bz_lcraw), which bz_lcost takes for a whole-lane commit.
; Preserves nothing.
; -----------------------------------------------------------------------------
bz_wcalib:
    cmp byte [bz_wcal], 0
    je .go
    ret
.go:
    mov byte [bz_wcal], 1
    call bz_wcorner
    jc .lcf
    mov byte [bz_lmode], 0
    mov ax, [bz_rowb]
    mov [bz_lsst], ax           ; the pose map is the map itself
    mov word [bz_lw], 4
    mov word [bz_lh], 1
    call bz_wspan
    mov [bz_cT], ax             ; T1
    mov word [bz_lh], 3
    call bz_wspan
    mov [bz_cT + 2], ax         ; T3
    mov word [bz_lw], 2
    call bz_wspan
    mov [bz_cT + 4], ax         ; T3n
    mov ax, [bz_cT + 2]
    sub ax, [bz_cT]             ; T3 - T1: 16 word-lines x 4 words
    jae .w
    xor ax, ax
.w:
    shr ax, 1
    shr ax, 1
    call .min1
    mov [bz_wlw], ax
    mov ax, [bz_cT + 2]
    sub ax, [bz_cT + 4]         ; T3 - T3n: two columns of 24 lines
    jae .c
    xor ax, ax
.c:
    mov cx, 8
    mul cx
    mov bx, ax
    mov si, dx                  ; SI:BX = 8 (T3 - T3n)
    mov ax, [bz_wlw]
    mov cx, 24
    mul cx
    sub bx, ax
    sbb si, dx                  ; less their 48 word-lines
    mov ax, bx
    js .c0
    jz .c1
    mov ax, 0ffffh
    jmp short .c1
.c0:
    xor ax, ax
.c1:
    call .min1
    mov [bz_wcw], ax
    mov ax, [bz_wlw]
    mov cx, 8
    mul cx
    add ax, [bz_wcw]
    adc dx, 0                   ; DX:AX = wcw + 8 wlw, a column of a block row
    shr dx, 1
    rcr ax, 1
    shr dx, 1
    rcr ax, 1                   ; ...x 4 words >> 4
    mov cx, [bz_cT]
    sub cx, ax                  ; T1 less it: below 0 (a borrow, or DX
    xchg ax, cx                 ; not 0) is 0, and then 1
    jc .a0
    or dx, dx
    jz .a
.a0:
    xor ax, ax
.a:
    add ax, BZ_WPATH            ; + the wheel's own path to bz_wcore (137.13.16)
    call .min1
    mov [bz_warr], ax
.lcf:
    xor bx, bx                  ; EACH LANE'S WHOLE COMMIT, priced once
.lf:
    cmp bl, [bz_nlane]
    jae .out
    call bz_ldesc
    mov ax, [bz_lq0]
    mov [bz_lra], ax
    mov ax, [bz_lq1]
    mov [bz_lra + 2], ax
    mov ax, [bz_lcl]
    mov [bz_lra + 4], ax
    add ax, [bz_lw]
    mov [bz_lra + 6], ax
    xor ax, ax
    mov [bz_lrb], ax
    mov [bz_lrb + 2], ax
    xor si, si
    xor di, di
    push bx
    mov bx, bz_lra
    call bz_lwrp
    pop bx
    or si, di                   ; (a column of it crosses the ring's end:
    mov byte [bz_lxw + bx], 0   ; bz_lcraw prices its rows, here and in
    jz .nc                      ; every clipped commit of it)
    inc byte [bz_lxw + bx]
.nc:
    call bz_lcraw
    mov si, bx
    shl si, 1
    mov [bz_lcf + si], ax
    inc bx
    jmp short .lf
.out:
    ret
.min1:
    or ax, ax
    jnz .m1
    inc ax
.m1:
    ret

; bz_wspan - the mean of BZ_CALN timed commits of the rectangle (bz_lbr,
; bz_lcl, bz_lw x bz_lh) onto itself (a whole lane: no copy) -> AX, PIT
; counts.  Clobbers BX, CX, DX,
; SI.  (bz_wnow inside a span spends DX: BX, CX hold the opening sample.)
bz_wspan:
    mov bx, [bz_lbr]
    shl bx, 1
    mov ax, [bz_mrow + bx]
    add ax, [bz_lcl]
    add ax, [bz_lcl]
    mov [bz_lsrc], ax
    call bz_lq
    call bz_lclip
    push ds
    pop es
    mov si, bz_wct              ; the pseudo-lane in a wheel slot, loaded
    call bz_wsave               ; inside each span as a wheel commit's is
    xor ax, ax
    mov [bz_cals], ax
    mov [bz_cals + 2], ax
    mov si, BZ_CALN
.s:
    pushf                       ; ONE SPAN: from a clock sample, through the
    cli                         ; reckoning the wheel makes from it (bz_wnow,
    call bz_clk_sample          ; its result unused here), to the commit's own
    mov bx, [bz_subs]           ; closing sample - what a commit costs after
    mov cx, [bz_pitl]           ; the sample its test is made on
    call bz_wnow
    push si
    mov si, bz_wct
    call bz_wload
    pop si
    call bz_wcore
    popf
    call bz_elap
    add [bz_cals], ax
    adc [bz_cals + 2], dx
    dec si
    jnz .s
    mov ax, [bz_cals]
    mov dx, [bz_cals + 2]
    mov cx, 3
.d:
    shr dx, 1
    rcr ax, 1
    loop .d
    or dx, dx
    jz .o
    mov ax, 0ffffh
.o:
    ret

; bz_wcorner - the calibration's rectangle: the window's four corners of 4
; words x 3 WHOLE block rows - top-left, top-right, bottom-left, bottom-right,
; bbcourse.check_bounds's order - the first free of lanes, the slab's track
; and the ball's footprint, none of its columns crossing the ring's end
; (bz_lwrp) -> bz_lbr, bz_lcl; CF = 1 none.  Clobbers AX, BX,
; CX, DX, SI, DI.
bz_wcorner:
    mov ax, [bz_R0]
    mov cl, [bz_lsh]
    shl ax, cl                  ; the window's top line
    mov dx, ax
    add ax, 7
    mov cl, 3
    shr ax, cl
    mov si, ax                  ; SI = the first whole block row
    add dx, BZ_LINES
    shr dx, cl
    sub dx, 3
    mov di, dx                  ; DI = the last three's first
    mov bx, [bz_c0]
    mov cx, bx
    add cx, [bz_W]
    sub cx, 4
    mov ax, bx
    mov dx, si
    call bz_wctry
    jnc .ok
    mov ax, cx
    call bz_wctry
    jnc .ok
    mov ax, bx
    mov dx, di
    call bz_wctry
    jnc .ok
.br:
    mov ax, cx
    call bz_wctry
.ok:
    ret

; AX = a word column, DX = a block row: CF = 1 when the corner there meets a
; lane, the slab's track or the ball's footprint, or a column of it crosses
; the ring's end; else bz_lcl, bz_lbr = it (bz_lra its card rectangle).
; Preserves BX, CX, SI, DI.
bz_wctry:
    push bx
    push cx
    push si
    push di
    push ax
    push dx
    mov cl, 3
    shl ax, cl
    mov [bz_kr], ax
    add ax, 32
    mov [bz_kr + 4], ax
    shl dx, cl
    mov [bz_kr + 2], dx
    add dx, 24
    mov [bz_kr + 6], dx
    mov si, bz_kt
    mov ax, [bz_px]             ; the ball's footprint (SPEC.md 137.4)
    and al, 0fch
    mov [si], ax
    add ax, BZ_FOOTW
    mov [si + 4], ax
    mov ax, [bz_py]
    mov [si + 2], ax
    add ax, BZ_BAL_ROWS
    mov [si + 6], ax
    call bz_kmeet
    jc .out
    cmp byte [bz_pidx], 0ffh    ; the slab's rise
    je .lanes
    mov ax, [bz_pox]
    mov [si], ax
    add ax, BZ_PLW
    mov [si + 4], ax
    mov ax, [bz_pyt]
    mov [si + 2], ax
    mov ax, [bz_pyb]
    mov [si + 6], ax
    call bz_kmeet
    jc .out
.lanes:
    xor bx, bx
.l:
    cmp bl, [bz_nlane]
    jae .free
    call bz_ldesc
    mov cl, 3
    mov ax, [bz_lcl]
    shl ax, cl
    mov [si], ax
    mov ax, [bz_lcl]
    add ax, [bz_lw]
    shl ax, cl
    mov [si + 4], ax
    mov ax, [bz_lbr]
    shl ax, cl
    mov [si + 2], ax
    mov ax, [bz_lbr]
    add ax, [bz_lh]
    shl ax, cl
    mov [si + 6], ax
    call bz_kmeet
    jc .out
    inc bx
    jmp short .l
.free:
    pop dx                      ; ...and none of its columns crossing the
    pop ax                      ; ring's end (the pass's row-at-a-time path
    push ax                     ; would be timed as the model's columns,
    push dx                     ; bz_lwrp's price twice over)
    mov cl, 3
    shl dx, cl
    mov cl, [bz_lsh]
    shr dx, cl
    mov [bz_lra], dx            ; its card rows ...
    mov bx, 24
    shr bx, cl
    add bx, dx
    mov [bz_lra + 2], bx
    mov [bz_lra + 4], ax        ; ...and words
    add ax, 4
    mov [bz_lra + 6], ax
    xor si, si
    xor di, di
    mov bx, bz_lra
    call bz_lwrp
    or si, di
    stc
    jnz .out
    pop dx
    pop ax
    mov [bz_lcl], ax
    mov [bz_lbr], dx
    clc
    jmp short .ret
.out:
    pop dx
    pop ax
.ret:
    pop di
    pop si
    pop cx
    pop bx
    ret

; SI = a px rect (x0 y0 x1 y1, ends exclusive): CF = 1 when it meets bz_kr.
; Preserves all but the flags.
bz_kmeet:
    push ax
    mov ax, [si]
    cmp ax, [bz_kr + 4]
    jge .no
    mov ax, [bz_kr]
    cmp ax, [si + 4]
    jge .no
    mov ax, [si + 2]
    cmp ax, [bz_kr + 6]
    jge .no
    mov ax, [bz_kr + 2]
    cmp ax, [si + 6]
    jge .no
    pop ax
    stc
    ret
.no:
    pop ax
    clc
    ret

; -----------------------------------------------------------------------------
; bz_props - THE WALK (SPEC.md 137.12.5.2), once a frame in bz_t0 after the
; steps and bz_foot, before the camera; nothing is written to the card.  The
; lanes kept are a SLICE [bz_lr0, bz_lr1) of those meeting the RANGE - the
; shown window's block rows widened by two on each side, the whole width
; (lanes are sorted by first block row, so the slice is contiguous and moves
; by a compare or two, and is not looked at when the range has not moved); a
; lane outside it costs nothing, and the walk reads no record for a lane's
; range, its clock, its window test or its footprint test (bz_pread's per-lane
; tables; no descriptor).  A lane that nothing about can change this frame is SKIPPED
; after its range test (SPEC.md 137.13.5.3): a rotor drawn at its true pose
; until its next change (bz_lnext), a post drawn dark with no lit frames and
; no kick it has not seen - except on a frame whose range moved, when every
; lane is walked.  A walk that skipped EVERY lane is not made again (THE QUIET
; WALK, bz_lqt) while the window's rows stand (bz_pR0) and nothing a skip
; reads has moved: no rotor's next change reached (bz_lwake, the nearest), no
; flag touched, and bz_lqt still 1 - which EVERY writer outside the walk of
; what a skip reads (a kick's bz_pkick, a hook's or a sign's mark, a full
; write, a harness's poke of bz_ldrw or bz_lhold) clears (SPEC.md 137.19.10
; item 10: the slice is never compared).  For each lane walked:
;   0. a POST's lit frames: one counted off when it begins the frame drawn
;      lit, all of them when it is wholly out of the shown window;
;   1. its TRUE pose (bz_ltrue);
;   2. wholly outside the shown window and true != drawn: its map words now,
;      in RAM (bz_lsync) - which also syncs a lane entering the slice, two
;      block rows before any strip can reach it;
;   3. due and shown: its age + 1, bz_wlate at BZ_WLAG frames;
;   4. MUST-DRAW: a windmill whose IN cell is on bz_wol (the ball's 3 x 3) and
;      whose true gate state differs from its drawn one (bz_must: of two, the
;      IN cell nearer the ball's centre, then the first), or a post LIGHTING
;      (bz_mustp, the first); else meeting the ball's or the shadow's old or
;      new footprint, a CONTACT candidate; else a WHEEL candidate (bz_wcl,
;      raster order; bz_wheel drops one meeting a box).
; THE PLATFORM (137.12.15 item 3): its whole rise outside the walk's range,
; not on the card (bz_pline 8000h) and not computed; else its true line from
; n; its drawn and its true footprint both outside the shown window, its drawn
; line follows in RAM; else, its line changed, its box - which WAITS one frame
; (SPEC.md 137.13.4.3: never two running, never while it carries the ball,
; never LEAVING - its drawn footprint shown and its true one not) on a
; CROWDED frame (the ball's and the shadow's groups two boxes, bz_bsone: a
; post lighting then is the group and lights on its kick's frame), or for a
; promoted wheel lane on a frame with no post lighting.
; THE CONTACT GROUP, at most one: a must-draw rotor, else the slab's box (a
; post lighting beside it is the group and the box a second rect, which may
; yet make the post wait in bz_mkboxes), else a post lighting, else the
; contact candidate due longest (the highest
; bz_lage, then the lowest index) - on a frame whose ball and shadow are ONE
; box between them, with no occluder pass and the ball outside the edge zone,
; or on any frame once it has been due BZ_WPRF frames - else the WHEEL
; candidate due longest once it has been due BZ_WPRO frames on such a frame,
; or BZ_WPRF on any (bz_wpro: PROMOTED; the slab's box waits for it).  Every other contact
; candidate and must-draw lane WAITS, its map unsynced (bz_ndef): display
; only.  bz_heavy (137.12.7) from those choices and the ball before the
; camera.  Preserves nothing.
; -----------------------------------------------------------------------------
bz_props:
    mov al, [bz_pyld]
    mov [bz_pylp], al
    xor ax, ax                  ; (bz_must, bz_mustp; bz_ccnt, bz_wbage;
    mov [bz_must], ax           ; bz_mcnt, bz_pflag; bz_ctype, bz_wcn;
    mov [bz_must + 2], ax       ; bz_heavy, bz_pyld; bz_hedr, bz_hedc)
    mov [bz_must + 4], ax
    mov [bz_must + 6], ax
    mov [bz_must + 8], ax
    mov [bz_must + 10], ax
    mov [bz_wgcn], ax           ; (the clock group's count, bz_wclk)
    cmp [bz_first], al          ; the first frame is a centred full write:
    jne .ret                    ; bz_lfull's
    cmp [bz_nlane], al          ; no lane and no lift (BENCH, FIRST, TRIAL):
    jne .go2                    ; nothing to walk, only the level (MEASURED,
    cmp byte [bz_pidx], 0ffh    ; the final pass: the walk's ranges and the
    jne .go2                    ; choice cost 1.1k clk a BENCH frame)
    jmp .level
.ret:
    ret
.go2:
    xor bp, bp                  ; BP = 0 while THE WINDOW STANDS as the last walk
                                ; made read it (bz_R0, bz_c0): .top and .walk count
    mov cx, [bz_c0]             ; the shown window's first column (the slab's
    mov [bz_pwc], cx            ; tests)
    mov dx, [bz_R0]             ; ITS ROWS AS THE LAST WALK READ THEM: the top
    cmp dx, [bz_pR0]            ; line, the range and the slice stand
    jne .top
    cmp [bz_lqt], al            ; THE QUIET WALK: the last walk skipped every
    je .walk0                   ; lane (asked first: a walk that walked one is
                                ; the commonest reason for the next), and
    cmp cx, [bz_pc0]            ; wave 7 (137.18.2): its COLUMNS stand, or a
    jne .walk0                  ; lane outside the band may be coming back,
    mov dx, [bz_tsec]           ; wave 7 (137.18.5): and its clocks' SECOND,
    cmp dx, [bz_lcsec]          ; and nothing a lane's skip reads has
    jne .walk0
    mov dx, [bz_lwake]          ; moved since - no rotor's next change is
    sub dx, [bz_nstep]          ; reached (bz_lwake, the first of them: a
    or dx, dx                   ; 16-bit difference, as the skip's), no flag
    jle .walk0                  ; touched, and bz_lqt still 1: a kick, a mark
    mov dl, [bz_cksn]           ; or a poke would have cleared it (137.19.10
    cmp dl, [bz_lcks]           ; item 10) - so this walk would skip every
    jne .walk0                  ; lane again, and is not made
.plat0:
    jmp .plat
.top:
    inc bp                      ; (the rows moved: a walk is made, here or at .rng)
    mov [bz_pR0], dx
    mov ax, dx
    mov cl, [bz_lsh]
    shl ax, cl
    mov [bz_pwy], ax            ; the shown window's top line
    mov cl, 3                   ; THE RANGE: block rows [ra, rb)
    mov dx, ax
    shr dx, cl
    sub dx, 2
    add ax, BZ_LINES - 1
    shr ax, cl
    add ax, 3
    cmp dx, [bz_pra]            ; the last frame's: the slice stands
    jne .rng
    cmp ax, [bz_prb]
    je .walk0
.rng:
    push word [bz_lr0]          ; (the slice before: 137.25.6.11, at .b1d)
    mov byte [bz_lnsk], 1       ; (moved: a lane that has just ENTERED it is
    mov si, [bz_pra]            ; walked whatever its skip says - one whose
    mov [bz_ora], si            ; rows met the last range keeps its skip:
    mov si, [bz_prb]            ; SPEC.md 137.19.10, the walk's cost a frame no
    mov [bz_orb], si            ; longer every slow lane in it; CL is 3 below)
    mov [bz_pra], dx
    mov [bz_prb], ax
    mov byte [bz_pin], 0        ; THE LIFT's whole rise [pyt, pyb) against the
    cmp byte [bz_pidx], 0ffh    ; range's lines [8 ra, 8 rb), once a range
    je .rs                      ; (CL = 3): outside, it is not on the card
    mov bx, dx                  ; and no strip can reach it
    shl bx, cl
    cmp [bz_pyb], bx
    jle .rs
    mov bx, ax
    shl bx, cl
    cmp [bz_pyt], bx
    jge .rs
    inc byte [bz_pin]
.rs:
    xor bx, bx                  ; lr0 on while that lane cannot reach ra (its
    mov bl, [bz_lr0]            ; brow + 3 <= ra: h is at most 3), back while
    mov cx, dx                  ; the one before it can: the first lane whose
    dec cx                      ; first row is ra - 2 or more
    dec cx
    call .sl
    mov [bz_lr0], bl
    mov bl, [bz_lr1]            ; lr1 on while that lane starts above rb, back
    mov cx, ax                  ; while the one before it does not: the first
    call .sl                    ; whose first row is rb or more
    mov [bz_lr1], bl
    pop ax                      ; 137.25.6.11: the SLICE moved (a lane entered
    cmp ax, [bz_lr0]            ; or left it, not merely the range) - every
    je .rsl                     ; family's STEP runs next and schedules the
    mov byte [bz_fwall], 1      ; turns of the lanes now in it
.rsl:
    xor bx, bx                  ; 137.19.10: every lane of the new slice whose
    mov bl, [bz_lr0]            ; rows did not meet the LAST range has ENTERED:
.mk:                            ; marked - and only the slice's two ENDS can
    cmp bl, [bz_lr1]            ; hold one (137.19.10 item 13: the lanes are
    jae .walk                   ; sorted by first row, so a lane starting at
    mov si, bx                  ; or past ora that is above orb met the last
    shl si, 1                   ; range): THE TOP, forward while brow < ora -
    mov ax, [bz_lrw + si]       ; entered when brow + h <= ora ...
    cmp ax, [bz_ora]
    jge .mkb
    mov cl, [bz_lhh + bx]
    xor ch, ch
    add ax, cx
    cmp ax, [bz_ora]
    jg .mk2
    mov byte [bz_latt + bx], 1
.mk2:
    inc bx
    jmp short .mk
.mkb:                           ; ... THE BOTTOM, back from lr1 - 1 while
    mov dl, bl                  ; brow >= orb (not into the top's): entered
    mov bl, [bz_lr1]
.mkl:
    cmp bl, dl
    jbe .walk
    dec bx
    mov si, bx
    shl si, 1
    mov ax, [bz_lrw + si]
    cmp ax, [bz_orb]
    jl .walk
    mov byte [bz_latt + bx], 1
    jmp short .mkl
.walk0:
    mov byte [bz_lnsk], 0
.walk:
    mov byte [bz_lqt], 1        ; (quiet until a lane is walked: .w0)
    push es                     ; ES = ours through the walk (the marks' scans:
    push ds                     ; .cm's and .lane's; every call in it keeps ES)
    pop es
    mov ax, [bz_c0]             ; wave 7 (137.18.2): THE COLUMN BAND, this
    sub ax, BZ_LCM              ; walk's [c0 - BZ_LCM, c0 + W + BZ_LCM): the
    mov [bz_pcl], ax            ; camera moves at most a column a frame, so a
    add ax, [bz_W]              ; lane outside it is synced before its column
    add ax, 2 * BZ_LCM          ; can enter
    mov [bz_pch], ax
    xor bx, bx                  ; 137.19.10: the band MOVED - every lane of the
    mov bl, [bz_lr0]            ; slice that was OUT and is IN it now is marked
    mov ax, [bz_c0]             ; (.l1's band test, here: one still out would
    cmp ax, [bz_pc0]            ; be walked only to be unmarked again, about
    je .cm0                     ; 0.7k clk a lane - 137.19.10 item 7)
    inc bp                      ; (the columns moved)
.cm:                            ; (137.19.10 item 13: the next OUT lane by a
    mov cl, [bz_lr1]            ; byte scan, as .lane's next mark - a lane in
    sub cl, bl                  ; the band costs about 15 clk, not a test)
    jbe .cm0
    xor ch, ch
    lea di, [bz_lout + bx]
.cmn:
    xor al, al
    jcxz .cmx
    repe scasb
    je .cmx                     ; (none OUT left)
    lea bx, [di - 1 - bz_lout]  ; BX = that lane (BH 0: under 256)
    mov al, [bz_ltcl + bx]
    xor ah, ah
    cmp ax, [bz_pch]
    jge .cmn
    add al, [bz_ltw + bx]
    adc ah, 0
    cmp ax, [bz_pcl]
    jle .cmn
    mov byte [bz_latt + bx], 1
    jmp short .cmn
.cmx:
    xor bx, bx
.cm0:
    mov bl, [bz_lr0]            ; ...and a new SECOND marks the clocks' digits
    mov ax, [bz_tsec]
    cmp ax, [bz_lcsec]
    je .ck0
.ck:                            ; (the slice's next clock digit by a byte scan of
    mov cl, [bz_lr1]            ; the kinds, about 15 clk a lane passed over: a
    sub cl, bl                  ; compare a lane was about 75, 2.4 - 5.7k of the
    jbe .ck0                    ; second's frame on KEEP's 32 - 76 lane slice)
    xor ch, ch
    lea di, [bz_lknd + bx]
    mov al, BZ_PK_CLOCK
.ckn:
    jcxz .ck0
    repne scasb
    jne .ck0
    mov byte [di - 1 - bz_lknd + bz_latt], 1
    jmp short .ckn
.ck0:
    mov ax, [bz_c0]             ; (the band's columns: .walk's)
    mov [bz_pc0], ax
    mov dx, 7fffh               ; DX = the skipped rotors' nearest change, steps
    xor bx, bx
    mov bl, [bz_lr0]
.lane:
    mov cl, [bz_lr1]            ; 137.19.10: the next MARKED lane - a byte
    sub cl, bl                  ; scan, about 15 clk a lane passed over, where
    jbe .ldone                  ; a skip cost about 800 (ES = ours: .walk's)
    xor ch, ch
    lea di, [bz_latt + bx]
    xor al, al
    repe scasb
    je .ldone                   ; (none left)
    lea bx, [di - 1 - bz_latt]
    cmp byte [di - 1], BZ_LA_PEND ; A PENDING LANE WHILE THE WINDOW STANDS
    jne .l1                     ; (137.19.10 item 15): the last walk left it in
    or bp, bp                   ; the range and the band, due and SHOWN, and no
    jnz .l1                     ; event has marked it since - so it is all of
    mov al, [bz_ldrw + bx]      ; those still, at the true pose bz_ltru holds,
    cmp al, [bz_ltru + bx]      ; unless a commit or the contact group drew it
    je .pdc                     ; (drawn = true: .pdc)
    sbb ch, ch                  ; CH = bz_lmust's answer (.aged1): FFh drawn <
    mov byte [bz_lqt], 0        ; true, 0 not (a lane walked)
    jmp .shown
.pdc:
    mov ah, [bz_lknd + bx]      ; drawn since: a family's or a group's lane is
    cmp ah, BZ_FK0              ; walked to be unmarked (.pdn), a post takes its
    jb .pdp                     ; skip's tests as ever (.skb: AL its drawn pose,
    jmp .pdn                    ; SI twice its index)
.pdp:
    mov si, bx
    shl si, 1
    jmp .skb
.ldone:
    pop es
    add dx, [bz_nstep]          ; (the quiet walk's wake: read while bz_lqt
    mov [bz_lwake], dx          ; is 1)
    mov al, [bz_cksn]           ; (every flag in the slice has read the
    mov [bz_lcks], al           ; touches: a flag's skip holds again)
    mov ax, [bz_tsec]           ; (wave 7: and every clock the second)
    mov [bz_lcsec], ax
    jmp .plat
.l1:
    mov si, bx                  ; in the range exactly
    shl si, 1
    mov ax, [bz_lrw + si]
    cmp ax, [bz_prb]
    jge .nxo
    mov cl, [bz_lhh + bx]
    xor ch, ch
    add ax, cx
    cmp ax, [bz_pra]
    jle .nxo
    mov al, [bz_ltcl + bx]      ; wave 7 (137.18.2): a lane wholly OUTSIDE
    xor ah, ah                  ; the column band is not walked (marked OUT);
    cmp ax, [bz_pch]            ; one that was OUT and is back in it is
    jge .cout                   ; walked whatever its skip says
    add al, [bz_ltw + bx]
    adc ah, 0
    cmp ax, [bz_pcl]
    jle .cout
    cmp byte [bz_lout + bx], 0
    je .cin
    mov byte [bz_lout + bx], 0
    jmp .w0
.cout:
    mov byte [bz_lout + bx], 1
    jmp .nxo
.cin:
    cmp byte [bz_lnsk], 0       ; THE SKIP (SPEC.md 137.13.5.3): nothing about
    je .sk0                     ; the lane can change this frame - it is not
    mov ax, [bz_lrw + si]       ; (the range moved: a lane whose rows did NOT
    cmp ax, [bz_orb]            ; meet the last one has entered - walked)
    jge .w0
    add ax, cx
    cmp ax, [bz_ora]
    jle .w0
.sk0:
    mov al, [bz_ldrw + bx]      ; due, no candidate, its age 0 - while it is
    cmp al, [bz_ltru + bx]      ; drawn at its true pose and ...
    jne .w0p
    mov ah, [bz_lknd + bx]
    cmp ah, BZ_PK_WINDMILL
    jne .skp
    mov ax, [bz_lnext + si]     ; ...a ROTOR's next pose change is past this
    sub ax, [bz_nstep]          ; frame's last step (a 16-bit difference:
    or ax, ax                   ; it tolerates the wrap), ...
    jle .w0
    cmp ax, dx                  ; (the nearest of them: the quiet walk's wake)
    jae .nx
    mov dx, ax
    jmp short .nx
.skp:                           ; (AH = the lane's kind)
    cmp ah, BZ_PK_CKPT
    je .skf
    cmp ah, BZ_PK_CLOCK
    je .skc
    cmp ah, BZ_PK_SIGN          ; (a SIGN is marked only when its pose
    je .w0                      ; was written, bz_nset: walked)
    cmp ah, BZ_FK0              ; (wave 9, 137.25.18: so is a FAMILY lane,
    jae .w0f                    ; by its hooks - never a post's skip)
.skb:
    or al, al                   ; ...or a POST is drawn dark, its lit frames
    jnz .w0                     ; none, every kick seen
    cmp [bz_lhold + bx], al
    jne .w0
    mov ax, [bz_pkick + si]
    cmp ax, [bz_lkick + si]
    jne .w0
.nx:
    jmp .nxd
.skf:                           ; ...or a FLAG, no flag touched since the
    mov al, [bz_cksn]           ; last walk read them (bz_lcks)
    cmp al, [bz_lcks]
    je .nx
    jmp short .w0
.skc:                           ; ...or (wave 7) a CLOCK's digit, the second
    mov ax, [bz_tsec]           ; the last walk read (bz_lcsec)
    cmp ax, [bz_lcsec]
    je .nx
    jmp short .w0
.w0f:                           ; a family's or a group's lane DRAWN at the pose
    cmp byte [bz_latt + bx], BZ_LA_PEND ; bz_ltru holds: PENDING until now, that
    jne .w0                     ; pose is its true one still - not due, and
.pdn:                           ; unmarked at .next (the walk it was always
    mov byte [bz_lqt], 0        ; given: bz_ltrue's answer is known)
    mov byte [bz_lage + bx], 0
    jmp short .nx
.w0p:                           ; DUE at the pose bz_ltru holds: a PENDING lane's
    sbb ch, ch                  ; true pose still (the window moved, so its
    cmp byte [bz_latt + bx], BZ_LA_PEND ; window test is made again: .due; CH
    jne .w0                     ; as the stands path's, .sk0's compare's borrow)
    mov byte [bz_lqt], 0
    mov al, [bz_ltru + bx]
    jmp short .due
.w0:
    mov ch, 1                   ; (CH = 1: bz_lmust is asked, .aged1)
    mov byte [bz_lqt], 0        ; (a lane walked: the next walk is made)
    cmp byte [bz_lhold + bx], 0 ; 0. a lit post's frames ON THE GLASS: one
    je .t                       ; counted off each frame that begins with it
    call bz_lshown              ; drawn lit; none left once it is wholly
                                ; out of the shown window
    jnc .h0
    cmp byte [bz_ldrw + bx], 1
    jne .t
    dec byte [bz_lhold + bx]
    jmp short .t
.h0:
    mov byte [bz_lhold + bx], 0
.t:
    call bz_ltrue               ; 1. the true pose
    cmp al, [bz_ldrw + bx]
    jne .due
    mov byte [bz_lage + bx], 0
    jmp short .nx
.due:
    call bz_lshown
    jc .shown
    call bz_lsync               ; 2. wholly outside: the map now, in RAM
    mov byte [bz_lage + bx], 0
    jmp .nxd
.shown:
    mov al, [bz_lage + bx]      ; 3. its age
    inc al
    jz .aged
    mov [bz_lage + bx], al
    cmp al, BZ_WLAG
    jne .aged
    inc word [bz_wlate]
.aged:
    cmp byte [bz_fcnt], 1       ; (in a finish: a clock's digit, .agf)
    ja .agf
.aged1:
    cmp ch, 1                   ; (a PENDING lane's answer is the walk's own,
    jb .cont                    ; CH: 0 not, FFh a post lighting - its poses
    mov al, ch                  ; stood since bz_lmust last compared them)
    jne .mc
    call bz_lmust               ; 4. a must-draw rotor or post ...
    jnc .cont
.mc:
    inc byte [bz_mcnt]
    cmp al, 0ffh
    je .mp
    cmp byte [bz_must], 0       ; (a rotor: of two, the IN cell nearer the
    je .mr                      ; ball's centre, then the first)
    cmp al, [bz_mrank]
    jae .next
.mr:
    mov [bz_mrank], al
    lea ax, [bx + 1]
    mov [bz_must], al
    jmp short .next
.mp:
    cmp byte [bz_mustp], 0      ; (a post: the first)
    jne .next
    lea ax, [bx + 1]
    mov [bz_mustp], al
    jmp short .next
.cont:
    call bz_lfoot               ; ...a contact candidate ...
    jnc .wheel
    inc byte [bz_ccnt]
    mov al, [bz_lage + bx]
    cmp byte [bz_ccnt], 1
    je .best
    cmp al, [bz_cbage]          ; (due longer than the best so far; the lower
    jbe .next                   ; index wins a tie: it came first)
.best:
    mov [bz_cbest], bl
    mov [bz_cbage], al
    jmp short .next
.wheel:
    mov al, [bz_wcn]            ; ...or the wheel's (at most six meet a
    cmp al, 6                   ; window, 137.12.4.6)
    jae .next
    cbw
    mov di, ax
    mov [bz_wcl + di], bl
    inc byte [bz_wcn]
    mov al, [bz_lage + bx]      ; (the one due longest: the first of a tie)
    cmp al, [bz_wbage]
    jbe .next
    mov [bz_wbage], al
    mov [bz_wbest], bl
.next:                          ; (a lane left DUE and SHOWN:)
    cmp byte [bz_latt + bx], BZ_LA_PEND ; PENDING stays PENDING - no event
    je .nn                      ; marked it, and it was not lit
.nxd:
    mov ah, [bz_lknd + bx]
    cmp ah, BZ_PK_WINDMILL
    je .nn                      ; (a rotor stays marked: its own clock)
    cmp byte [bz_lhold + bx], 0 ; 137.19.10: a SLOW lane stays marked while it
    jne .n1                     ; is lit (1: its frames are the walk's to count)
    mov al, [bz_ldrw + bx]      ; or pending - drawn not true (a candidate not
    xor al, [bz_ltru + bx]      ; yet committed): PEND where only an event
    jz .nw                      ; changes its true pose (item 15: a family's or
    mov al, BZ_LA_PEND          ; a group's lane, a post), 1 where the walk
    cmp ah, BZ_FK0              ; reads it each time (a flag, a clock's digit, a
    jae .nw                     ; sign)
    cmp ah, BZ_PK_BUMPER
    je .nw
.n1:
    mov al, 1
.nw:
    mov [bz_latt + bx], al
.nn:
    inc bx
    jmp .lane
.agf:
    cmp byte [bz_lknd + bx], BZ_PK_CLOCK ; IN A FINISH a clock's digit is the
    je .agc                     ; WHEEL's alone, counted for its group (bz_wclk:
    jmp .aged1                  ; the flash's digits on the glass at once) -
.agc:                           ; never a contact lane, never the one due
    inc byte [bz_wgcn]          ; longest (no promotion draws one alone)
    mov al, [bz_wcn]
    cmp al, 6
    jae .agx
    cbw
    mov di, ax
    mov [bz_wcl + di], bl
    inc byte [bz_wcn]
.agx:
    jmp .next
.nxo:                           ; out of the range or the band: unmarked until
    mov byte [bz_latt + bx], 0  ; entering one marks it again - and its TRUE
    mov al, [bz_ldrw + bx]      ; pose its drawn one: neither is read until
    mov [bz_ltru + bx], al      ; that entry walks it (.w0, bz_ltrue first),
    jmp short .nn               ; and the QUIET WALK's compare over the slice
                                ; must not wait on a lane no walk will sync
                                ; (an unknown 0FFh, never true: SPEC.md
                                ; 137.19.10 item 7)
.plat:
    cmp byte [bz_pidx], 0ffh    ; (no lift on the course - most have none - and
    je .choose                  ; so none in the range: bz_pin is 0, .rng's)
    cmp word [bz_plp], bz_plt + 2 * BZ_PLTE ; a second lift: the TRACKED one is
    jb .plat1                   ; the window's (SPEC.md 137.12.4.7)
    call bz_psel
.plat1:
    cmp byte [bz_pin], 0        ; THE PLATFORM: its whole rise outside the
    jne .pin                    ; range (bz_pin, .rng's), not on the card, and
    mov word [bz_pline], BZ_PLNONE ; no strip can reach it this frame
    jmp short .choose
.pin:
    call bz_ptrue
    mov dx, ax
    mov cx, [bz_pwc]            ; (its columns out of the window's, the test
    cmp cx, [bz_pxhi]           ; both footprints share, bz_pshown's: neither
    jg .pout                    ; is shown, and drawn = true in RAM)
    add cx, [bz_W]
    cmp cx, [bz_pxlo]
    jle .pout
    call bz_pshowny
    jc .pshown
    mov ax, [bz_pline]          ; the TRUE footprint outside the window ...
    cmp ax, dx                  ; (drawn where it is true: nothing to follow)
    je .choose
    cmp ax, BZ_PLNONE
    je .pout
    call bz_pshowny             ; ...and the DRAWN one: drawn = true, in RAM
    jnc .pout                   ; (the drawn one shown: its box erases it,
    or byte [bz_pflag], 8       ; LEAVING, and it does not wait)
    jmp short .pbox
.pout:
    mov [bz_pline], dx
    jmp short .choose
.pshown:
    cmp ax, [bz_pline]
    je .pnear
.pbox:
    or byte [bz_pflag], 1       ; shown and its line changed: its box
    mov ax, [bz_ptru]
.pnear:
    call bz_pnear
    jnc .choose
    or byte [bz_pflag], 2
.choose:
    mov ax, [bz_must]           ; NOTHING TO CHOOSE (most frames): no must-draw
    or ax, [bz_ccnt]            ; lane, no contact candidate, no wheel
    jnz .ch                     ; candidate (bz_wbage 0) and no slab box -
    mov al, [bz_pflag]          ; the choice below falls through to .level
    test al, 3                  ; with nothing waiting; and with the slab not
    jz .ret2                    ; near an edge either (bit 1, bz_hv1's ONE
    test al, 1                  ; clause) the frame is light whatever
    jz .lvq                     ; bz_hvoff and bz_tube say: bz_heavy stays 0
.ch:
    mov al, [bz_must]           ; THE CONTACT GROUP: a must-draw rotor, ...
    or al, al
    jnz .mlane
    test byte [bz_pflag], 1     ; ...the slab's box, ...
    jz .nopl
    mov al, [bz_pylp]           ; (which WAITS a frame - never two running,
    or al, [bz_onp]             ; never under a ball the lift carries, never
    jnz .pkeep                  ; leaving the window - SPEC.md 137.13.4.3:
    test byte [bz_pflag], 8     ; its drawn line holds, and the drawn line is
    jnz .pkeep                  ; what every writer draws, so the card stays
    call bz_bsone               ; the map's - (a) when the ball's and the
    jnc .pwait                  ; shadow's groups are two boxes, (b) a post
    cmp byte [bz_mustp], 0      ; lighting then too; (c) for a wheel lane
    jne .pkeep                  ; promoted, bz_wpro, on any other frame
    call bz_wpro                ; without a post lighting)
    jnc .pkeep
    call .pwt
    jmp short .promo
.pwait:
    call .pwt                   ; (a) and (b): the post is the group and
    jmp short .nopl             ; lights on its kick's frame
.pwt:
    and byte [bz_pflag], 0feh
    mov byte [bz_pyld], 1
    inc word [bz_npwt]
    inc word [bz_ndef]
    ret
.pkeep:
    cmp byte [bz_mustp], 0      ; (with a post lighting: the post is the
    je .slab                    ; group and the box a SECOND rect, which
    or byte [bz_pflag], 4       ; bz_mkboxes keeps when the frame has room -
    mov di, bz_crect2           ; else the post waits a frame: the box
    call bz_cslabr              ; cannot)
    mov al, [bz_mustp]
    jmp short .mlane
.slab:
    call bz_cslab
    jmp short .chosen
.nopl:
    mov al, [bz_mustp]          ; ...a post lighting, ...
    or al, al
    jz .nomust
.mlane:
    dec byte [bz_mcnt]
    dec ax
    mov bl, al
    xor bh, bh
    call bz_csync
    jmp short .chosen
.nomust:
    cmp byte [bz_ccnt], 0       ; ...a contact candidate, on a frame that
    je .wp                      ; allows one or once it has waited BZ_WLAG
    call bz_conok               ; frames - BZ_WPRF as built, the final pass:
    jc .cand                    ; a rotor's pose can change again in 5 (it
    cmp byte [bz_cbage], BZ_WPRF ; would otherwise wait for as long as the
    jae .cand                   ; ball rests on it), ...
.wp:
    call bz_wpro                ; ...else a WHEEL lane due BZ_WPRO frames
    jnc .level                  ; (the wait could not take it: PROMOTED)
.promo:
    mov bl, [bz_wbest]
    xor bh, bh
    call bz_wdrop
    call bz_csync
    jmp short .chosen
.cand:
    mov bl, [bz_cbest]
    xor bh, bh
    call bz_csync
    dec byte [bz_ccnt]
.chosen:
    inc word [bz_ncon]
    mov byte [bz_heavy], 2
.level:
    mov al, [bz_ccnt]           ; the contact candidates and must-draw lanes
    add al, [bz_mcnt]           ; that wait
    xor ah, ah
    add [bz_ndef], ax
.lvq:
%ifdef BZDEV
    mov al, [bz_hvoff]          ; a harness's A/B, or a hidden ball: none
    or al, [bz_tube]
%else
    cmp byte [bz_tube], 0       ; a hidden ball: none
%endif
    jz .lv
    mov byte [bz_heavy], 0
    ret
.lv:
    cmp byte [bz_heavy], 0
    jne .edge
    call bz_hv1
    jnc .out
    mov byte [bz_heavy], 1
.edge:
    call bz_pedge               ; a heavy frame's edge clause, for the camera
.out:
.ret2:
    ret

; BX = a lane (0 - bz_nlane), CX = a block row -> BX = the first lane whose
; first row is CX or more (the lanes are sorted by it): on while this one's
; is less, back while the one before's is not.  Clobbers SI
; (bz_props's .rs).
.sl:
    cmp bl, [bz_nlane]
    jae .slb
    mov si, bx
    shl si, 1
    cmp [bz_lrw + si], cx
    jge .slb
    inc bx
    jmp short .sl
.slb:
    or bx, bx
    jz .sld
    dec bx
    mov si, bx
    shl si, 1
    cmp [bz_lrw + si], cx
    jge .slb
    inc bx
.sld:
    ret

; bz_wpro - CF = 1 when the wheel candidate due longest (bz_wbest) is
; PROMOTED to the contact slot (the final pass, SPEC.md 137.12.4.3): due
; BZ_WPRO frames on a frame that allows a contact lane (bz_conok), or
; BZ_WPRF on any frame - so no lane reaches bz_wlate while a box can take it,
; and a rotor skips no pose it holds for BZ_WPRF frames.  Clobbers AX, BX, SI.
bz_wpro:
    cmp byte [bz_wbage], BZ_WPRO
    jb .no
    cmp byte [bz_wbage], BZ_WPRF
    jae .yes
    jmp bz_conok
.yes:
    stc
    ret
.no:
    clc
    ret

; bz_wdrop - lane BL out of the wheel's list (bz_wcl, bz_wcn): the contact
; group draws it.  Clobbers AX, CX, SI.
bz_wdrop:
    xor cx, cx
    mov cl, [bz_wcn]
    mov si, bz_wcl
.f:
    jcxz .x
    lodsb
    dec cx
    cmp al, bl
    jne .f
.s:
    jcxz .d
    lodsb
    mov [si - 2], al
    dec cx
    jmp short .s
.d:
    dec byte [bz_wcn]
.x:
    ret

; CF = 1 when lane BX meets the SHOWN window (bz_R0, bz_c0): its card rows
; and columns from the per-lane tables, no descriptor.  Preserves all but the
; flags.
bz_lshown:
    push ax
    push si
    mov si, bx
    shl si, 1
    mov ax, [bz_R0]
    cmp ax, [bz_ltq1 + si]
    jge .no
    add ax, [bz_H]
    cmp ax, [bz_ltq0 + si]
    jle .no
    shl si, 1
    shl si, 1
    mov ax, [bz_c0]             ; (its words x0, x1 inclusive: bz_ltrc)
    cmp ax, [bz_ltrc + si + 2]
    jg .no
    add ax, [bz_W]
    cmp ax, [bz_ltrc + si]
    jle .no
    stc
    db 0b0h                     ; (MOV AL, the CLC: AX is popped)
.no:
    clc
    pop si
    pop ax
    ret

; CF = 1 when lane BX is MUST-DRAW (SPEC.md 137.12.5.2): a windmill whose prop
; index is on bz_wol (its IN cell in the ball's 3 x 3) and whose TRUE pose's
; gate state - closed for poses c0 >> shift .. c1 >> shift - 1 - differs from
; its DRAWN pose's, AL = its IN cell's RANK (0 the window's centre, 1 a side,
; 2 a corner: the nearer to the ball wins a frame with two); or a post
; LIGHTING, true lit and drawn dark (the owner's preview: a hit always shows,
; whatever the wheel's credit), AL = FFh.  Preserves all but AL and the flags.
bz_lmust:
    mov al, [bz_lknd + bx]
    cmp al, BZ_PK_WINDMILL
    je .mill
    cmp al, BZ_PK_CKPT          ; (a FLAG is never must-draw: an ordinary due
    je .pno                     ; lane, SPEC.md 137.14.4.2; nor a SIGN,
    cmp al, BZ_PK_SIGN          ; 137.22.4.1)
    je .pno
    mov al, [bz_ldrw + bx]      ; a POST LIGHTING: true lit over drawn dark (the
    cmp al, [bz_ltru + bx]      ; owner's preview: a hit always shows) - CF = 1
    mov al, 0ffh                ; when drawn < true, and no register was spent
    ret
.pno:
    clc
    ret
.mill:
    push cx
    push dx
    push si
    push di
    mov cl, [bz_wol]            ; (a count, then (cell, index) pairs)
    xor ch, ch
    jcxz .no
    mov di, bz_wol + 1
.w:
    cmp [di + 1], bl
    je .on
    inc di
    inc di
    loop .w
    jmp short .no
.on:
    mov dl, [di]                ; DL = the IN cell
    push es
    mov es, [bz_cseg]
    call bz_lrecsi
    mov cl, [es:si + BZP_SHIFT]
    mov ah, [es:si + BZP_TC0]
    shr ah, cl                  ; AH = the first closed pose
    mov ch, [es:si + BZP_TC1]
    pop es
    shr ch, cl
    sub ch, ah                  ; CH = the closed poses
    mov al, [bz_ltru + bx]
    sub al, ah
    cmp al, ch
    sbb cl, cl                  ; CL = FFh: the true pose's gate is closed
    mov al, [bz_ldrw + bx]
    sub al, ah
    cmp al, ch
    sbb al, al
    xor al, cl
    jz .no
    mov al, 0                   ; its rank
    cmp dl, 4
    je .yes
    inc ax
    test dl, 1
    jnz .yes
    inc ax
    jmp short .yes
.no:
    clc
    jmp short .out
.yes:
    stc
.out:
    pop di
    pop si
    pop dx
    pop cx
    ret

; bz_lrect - lane AL's rect into bz_lrc: words x lines, inclusive (bz_pread's,
; bz_ltrc).  ES = ours (bz_wheel's).  Preserves all but the flags.
bz_lrect:
    push ax
    push si
    push di
    xor ah, ah
    mov si, ax
    shl si, 1
    shl si, 1
    shl si, 1
    add si, bz_ltrc
    mov di, bz_lrc
    movsw
    movsw
    movsw
    movsw
    pop di
    pop si
    pop ax
    ret

; CF = 1 when lane BX meets the ball's or the shadow's old or new footprint
; (bz_ofx0, bz_sox0, bz_nfx0, bz_snx0: words x lines, inclusive) - a hidden
; ball (bz_tube) has no new one.  Its rect is bz_pread's (bz_ltrc), held in
; AX, CX (its words) and DI, SI (its lines) for the four tests: no call, and
; a footprint it misses costs the one or two compares that say so.  Preserves
; BX, DX, BP; clobbers AX, CX, SI, DI (the walk's alone, which keeps none).
%macro BZ_LFMEET 2              ; the lane meets the rect at %1: .yes; else on to %2
    cmp ax, [%1 + 2]
    jg %2
    cmp cx, [%1]
    jl %2
    cmp di, [%1 + 6]
    jg %2
    cmp si, [%1 + 4]
    jge bz_lfoot.yes
%endmacro
bz_lfoot:
    mov si, bx
    shl si, 1
    shl si, 1
    shl si, 1
    mov ax, [bz_ltrc + si]
    mov cx, [bz_ltrc + si + 2]
    mov di, [bz_ltrc + si + 4]
    mov si, [bz_ltrc + si + 6]
    cmp byte [bz_oldv], 0
    je .new
    BZ_LFMEET bz_ofx0, .os
.os:
    cmp byte [bz_sov], 0
    je .new
    BZ_LFMEET bz_sox0, .new
.new:
    cmp byte [bz_tube], 0
    jne .no
    BZ_LFMEET bz_nfx0, .ns
.ns:
    cmp byte [bz_shc], 0
    je .no
    BZ_LFMEET bz_snx0, .no
.no:
    clc
    ret
.yes:
    stc
    ret

; bz_csync - lane BX is the CONTACT group: its map words synced now (drawn =
; true), its rect (words x lines, inclusive) the group's.  Clobbers AX, CX,
; SI, DI (bz_props's choice alone, which keeps none of them).
bz_csync:
    mov al, [bz_ldrw + bx]      ; (its drawn pose and its age, should a strip
    mov [bz_cold], al           ; meeting the slab take the slot back:
    mov al, [bz_lage + bx]      ; bz_pstrip, bz_pyield)
    mov [bz_cage], al
    mov byte [bz_lage + bx], 0  ; drawn this frame: a pose due NEXT frame
                                ; ages from 1, as after a wheel commit
    mov al, [bz_ltru + bx]
    call bz_lsync
    mov byte [bz_ctype], 1
    mov [bz_cln], bl
    mov si, bx                  ; (its rect: bz_pread's, bz_ltrc)
    mov cl, 3
    shl si, cl
    add si, bz_ltrc
    mov di, bz_crect
bz_cr4:                         ; four words DS:SI to DS:DI, ES kept
    push es
    push ds
    pop es
    movsw
    movsw
    movsw
    movsw
    pop es
    ret

; bz_pyield - bz_mkboxes found no room for the lift's box beside a lighting
; post (bz_pflag bit 2: the box could not wait, SPEC.md 137.13.4.3, or the
; frame was not crowded and still had no room): the post WAITS a frame - its map words back to its
; drawn pose, bz_ndef - and the box is the contact group (bz_crect2 to
; bz_crect, bz_ctype 2).  Clobbers AX, BX.
bz_pyield:
    mov bl, [bz_cln]
    xor bh, bh
    mov al, [bz_cold]
    call bz_lsync
    mov al, [bz_cage]
    mov [bz_lage + bx], al
    inc word [bz_ndef]
    and byte [bz_pflag], 0fbh
    mov byte [bz_ctype], 2
    push si
    push di
    mov si, bz_crect2
    mov di, bz_crect
    call bz_cr4
    pop di
    pop si
    ret

; bz_cslab - the PLATFORM's box is the contact group (SPEC.md 137.12.4.3): its
; drawn and true footprints, one box (the slab moves at most 6 lines in an
; 8-step frame: 18 + 6 lines, 18 + 12 after a waited frame, inside BZ_BOXL,
; 137.13.4.3), BZ_BOXW words from its columns; then its drawn line is the
; true one (bz_pline).  Preserves all but the flags.
bz_cslab:
    mov byte [bz_ctype], 2
    push di
    mov di, bz_crect
    call bz_cslabr
    pop di
    ret
; bz_cslabr - the same, the rect into DI (bz_crect, or bz_crect2 beside a
; lighting post: SPEC.md 137.12.5.2), bz_ctype untouched.
bz_cslabr:
    push ax
    push cx
    push dx
    inc word [bz_npbx]
    mov ax, [bz_pox]
    mov cl, 3
    shr ax, cl
    mov [di], ax
    add ax, BZ_BOXW - 1
    mov [di + 2], ax
    mov ax, [bz_ptru]
    mov dx, ax
    mov cx, [bz_pline]
    cmp cx, BZ_PLNONE
    je .one
    cmp cx, ax
    jge .lo
    mov ax, cx
.lo:
    cmp cx, dx
    jle .one
    mov dx, cx
.one:
    mov [di + 4], ax
    add dx, BZ_PLH - 1
    mov [di + 6], dx
    mov ax, [bz_ptru]
    mov [bz_pline], ax
    pop dx
    pop cx
    pop ax
    ret

; bz_ptrue - the TRACKED LIFT's TRUE line at n = bz_nstep -> AX and
; bz_ptru: its rise bbcourse.plat_pos's way (SPEC.md 137.12.6.4) - m = (n +
; seed) AND (P - 1), q = m in the first half of the period and P - 1 - m in
; the second, I = min(PMAX, max(0, q - W) v) - and the line poy - (I >> 8).
; Preserves all but AX and the flags.
bz_ptrue:
    mov al, [bz_nstep]          ; (the record's bytes from bz_pcache: the
    add al, [bz_pseed]          ; clock reads the low byte alone)
    and al, [bz_pmask]          ; AL = m
    cmp al, [bz_phalf]
    jbe .q
    neg al
    add al, [bz_pmask]          ; q = P - 1 - m
.q:
    sub al, [bz_ppw]
    jbe .lo                     ; q <= W, the low dock's dwell: I = 0
    cmp al, [bz_pqt]
    ja .hi                      ; (q - W) v over PMAX, the high dock's: PMAX
    push dx
    xor ah, ah
    mul word [bz_ppv]
    pop dx
    cmp ax, [bz_ppmax]
    jbe .pm
    mov ax, [bz_ppmax]
.pm:
    mov al, ah
    xor ah, ah                  ; I >> 8, whole px
    neg ax
    add ax, [bz_poy]
.st:
    mov [bz_ptru], ax
    ret
.lo:
    mov ax, [bz_poy]
    jmp short .st
.hi:
    mov ax, [bz_pyh]
    jmp short .st

; AX = the slab's line: CF = 1 when its sprite (bz_pox, BZ_PLW x BZ_PLH) meets
; the window bz_pwy, bz_pwc (bz_props: the shown one; bz_pfull: a full
; write's new one).  Clobbers CX.
bz_pshown:
    mov cx, [bz_pwc]            ; its columns the window's words (bz_pcache's
    cmp cx, [bz_pxhi]           ; bounds) ...
    jg bz_pshowny.no
    add cx, [bz_W]
    cmp cx, [bz_pxlo]
    jle bz_pshowny.no
; ...and its lines the window's: bz_pshowny, the lines alone (bz_props's
; .plat makes the columns' test once for its two footprints)
bz_pshowny:
    mov cx, [bz_pwy]
    add cx, BZ_LINES
    cmp ax, cx
    jge .no
    sub cx, BZ_LINES + BZ_PLH   ; (line + PLH > pwy)
    cmp ax, cx
    jle .no
    stc
    ret
.no:
    clc
    ret

; AX = the shown slab's TRUE line: CF = 1 when it is NEAR the window's edge ON
; THE BALL'S SIDE (137.12.7: within two card rows of its top or bottom, a word
; column of its left or right - the top only while the ball's footprint is in
; the window's upper half, the bottom only in its lower half, the left only
; in its left half, the right only in its right half), so an entering strip
; may meet it.  Wave 6b (SPEC.md 137.17.6.3): the four edges' facts are
; bz_pflag bits 4 - 7 with NO ball-side gate - the heavy rule's level 1
; reads the bit of the edge a pan heads for - and the clause is those bits
; masked by the ball's side.  Preserves all but the flags.
bz_pnear:
    push ax
    push cx
    push dx
    xor cx, cx                  ; CL = the near-edge bits
    mov dx, [bz_rl]
    shl dx, 1                   ; two card rows
    add dx, [bz_pwy]
    cmp ax, dx
    jge .b
    or cl, BZ_PF_NEART
.b:
    neg dx                      ; DX = pwy + BZ_LINES - 2 rl: the window's
    add dx, BZ_LINES            ; foot less two card rows
    add dx, [bz_pwy]
    add dx, [bz_pwy]
    add ax, BZ_PLH
    cmp ax, dx
    jle .l
    or cl, BZ_PF_NEARB
.l:
    mov ax, [bz_pwc]
    inc ax
    shl ax, 1
    shl ax, 1
    shl ax, 1
    cmp [bz_pox], ax
    jge .r
    or cl, BZ_PF_NEARL
.r:
    mov ax, [bz_pwc]
    add ax, [bz_W]
    dec ax
    shl ax, 1
    shl ax, 1
    shl ax, 1
    mov dx, [bz_pox]
    add dx, BZ_PLW
    cmp dx, ax
    jle .side
    or cl, BZ_PF_NEARR
.side:
    or [bz_pflag], cl
    mov ch, BZ_PF_NEARB | BZ_PF_NEARR ; CH = the ball's side's edges (2 x its
    mov dx, [bz_py]             ; centre against 2 x the window's): the
    shl dx, 1                   ; bottom or the top ...
    add dx, BZ_BAL_ROWS
    mov ax, [bz_pwy]
    shl ax, 1
    add ax, BZ_LINES
    cmp dx, ax
    jge .lr
    xor ch, BZ_PF_NEARB | BZ_PF_NEART
.lr:
    mov dx, [bz_px]             ; ...the right or the left
    and dl, 0fch
    shl dx, 1
    add dx, BZ_FOOTW
    mov ax, [bz_pwc]
    shl ax, 1
    add ax, [bz_W]
    shl ax, 1
    shl ax, 1
    shl ax, 1
    cmp dx, ax
    jge .t
    xor ch, BZ_PF_NEARR | BZ_PF_NEARL
.t:
    test cl, ch                 ; (CF = 0)
    jz .out
    stc
.out:
    pop dx
    pop cx
    pop ax
    ret

; bz_pedge - THE EDGE CLAUSE's facts (SPEC.md 137.12.7), the window as it
; stands before the camera (asked only where they are read: a contact lane's
; frame, and a heavy one's camera): bz_hedr = 1 when the ball's new footprint is within
; BZ_HEDGE lines of its top or bottom, bz_hedc = 1 within 24 px of its left or
; right.  A hidden ball (bz_tube) has no footprint and releases both (the
; ghost's GLIDE).  Clobbers AX, BX, DX.
bz_pedge:
    mov bx, 0101h               ; (BL the rows' fact, BH the columns')
    cmp byte [bz_tube], 0
    jne .out
    xor bx, bx
    mov ax, [bz_py]
    mov dx, [bz_pwy]
    add dx, BZ_HEDGE
    cmp ax, dx
    jl .r
    add ax, BZ_BAL_ROWS
    add dx, BZ_LINES - 2 * BZ_HEDGE
    cmp ax, dx
    jle .c
.r:
    inc bx
.c:
    mov dx, [bz_c0]
    shl dx, 1
    shl dx, 1
    shl dx, 1                   ; DX = the window's left px
    mov ax, [bz_px]
    and al, 0fch
    add dx, 24
    cmp ax, dx
    jl .cc
    add ax, BZ_FOOTW
    mov dx, [bz_c0]
    add dx, [bz_W]
    shl dx, 1
    shl dx, 1
    shl dx, 1
    sub dx, 24                  ; ...its right less 24
    cmp ax, dx
    jle .out
.cc:
    inc bh
.out:
    mov [bz_hedr], bx
    ret

; -> AL nonzero (ZF = 0) when this frame runs the OCCLUDER PASS: the centre's
; cell has OCC airborne or OCCG grounded, or a harness poked the ball (bz_mkboxes's
; gate, SPEC.md 137.11.10.2).  Clobbers AX.
bz_passon:
    mov ah, BZ_FOCC
    cmp byte [bz_air], 0
    jne .a
    mov ah, BZ_FL_OCCG
.a:
    mov al, [bz_nbr + BZN_C + 3]
    and al, ah
    or al, [bz_pokd]
    ret

; CF = 1 when a contact LANE may be drawn this frame (SPEC.md 137.12.4.3): no
; occluder pass, the ball's new footprint outside the edge zone, and the
; ball's and the shadow's footprints - old and new - ONE box between them
; (bz_bsone), so the contact frame is at most two boxes.  A hidden ball's
; frame has none of these.  Clobbers AX, BX, SI.
bz_conok:
    cmp byte [bz_tube], 0
    jne bz_bsone.yes
    call bz_pedge
    call bz_passon
    jnz bz_bsone.no
    cmp word [bz_hedr], 0
    jne bz_bsone.no
; bz_bsone - CF = 1 when the ball's and the shadow's footprints, old and new,
; are ONE box between them (bz_union's BZ_BOXW x BZ_BOXH); CF = 0 when the
; two groups are two boxes or more - a CROWDED frame, on which the platform's
; box waits (SPEC.md 137.13.4.3 (a)).  A hidden ball's is one.  Clobbers AX,
; BX, SI.
bz_bsone:
    cmp byte [bz_tube], 0
    jne .yes
    push di                     ; the union, from the ball's new footprint
    mov si, bz_nfx0
    mov di, bz_ur
    call bz_cr4
    pop di
    mov si, bz_ur
    cmp byte [bz_oldv], 0
    je .ns
    mov bx, bz_ofx0
    call bz_union
    jc .no
    cmp byte [bz_sov], 0
    je .ns
    mov bx, bz_sox0
    call bz_union
    jc .no
.ns:
    cmp byte [bz_shc], 0
    je .yes
    mov bx, bz_snx0
    call bz_union
    jc .no
.yes:
    stc
    ret
.no:
    clc
    ret

; CF = 1 when a frame with no contact group is HEAVY at level 1 (SPEC.md
; 137.13.6): it shows the slab near the window's edge on the ball's side
; (bz_pnear, bz_pflag bit 1) - the clause alone: wave 3's occluder-pass and
; two-box clauses are gone, MEASURED to buy nothing on MILL and to cost
; TRIAL (137.13.3.3, 137.13.3.4).  A hidden ball's is not, and is never
; asked: bz_props' .level makes a frame with a tube in transit light before
; it calls here.  (bz_props's .choose leaves the call out on a frame with
; nothing to choose and bz_pflag's bits 0 and 1 clear: a clause added here is
; one to add there.)  Clobbers nothing but the flags.
bz_hv1:
    test byte [bz_pflag], 2     ; (CF = 0)
    jz .x
    stc
.x:
    ret

%ifdef BZDEV
; bz_hspin - a harness's LATE FRAME (bz_hold, SPEC.md 137.12.5.6): a spin on
; the clock for bz_hold x 256 PIT counts, then bz_hold = 0.  Preserves all but
; the flags.
bz_hspin:
    push ax
    push bx
    push cx
    push dx
    call bz_clk_sample
    mov bx, [bz_subs]
    mov cx, [bz_pitl]
.l:
    call bz_clk_sample
    call bz_elap
    or dx, dx
    jnz .d
    cmp ah, [bz_hold]
    jb .l
.d:
    mov byte [bz_hold], 0
    pop dx
    pop cx
    pop bx
    pop ax
    ret

%endif
; =============================================================================
; THE SLAB ON THE CARD (SPEC.md 137.12.4.3, 137.12.4.5, 137.12.6.4).  The
; platform is not in the map: every box that meets its drawn footprint
; (bz_pline) is composed with it - under the ball, or over it by ONE decision a
; frame (bz_povr) - and three things put it on the card: its BOX when its drawn
; line changes while it is shown (bz_props's contact, bz_cslab; merged with
; the ball's group up to BZ_BOXL lines, THE RIDE BOX, SPEC.md 137.13.4.1, and
; one frame late on a crowded frame, 137.13.4.3), its box after a FULL WRITE
; (bz_pfull), and its box CLIPPED to the cells a strip brings in (bz_pstrip).
; Nothing else writes it, so nothing else needs to know.
; =============================================================================
BZ_PLB      equ BZ_PLW / 4      ; the slab's bytes a line (4 px a byte)
%if BZ_PLSPR != 4 * BZ_PLH * BZ_PLB || (BZ_PLH & 1) || BZ_PLB != 2 * BZ_BOXW
 %error "the slab's sprite: two parity copies of an 18-line mask and frame, a box wide (SPEC.md 137.12.6.4)"
%endif

; bz_pfull - a FULL WRITE's slab, after bz_lfull: the write puts the course
; alone on the card, so a slab SHOWN in the new window is drawn by its box
; after it (a full write's boxes follow it, 137.12.6.4), and one outside it
; follows n in RAM (137.12.15 item 3).  Preserves nothing.
bz_pfull:
    cmp byte [bz_pidx], 0ffh
    je .out
    mov word [bz_pR0], 8000h    ; (bz_pwy is the new window's: the next walk
    mov ax, [bz_R0n]            ; reads its own again)
    mov cl, [bz_lsh]
    shl ax, cl
    mov [bz_pwy], ax
    mov ax, [bz_c0n]
    mov [bz_pwc], ax
    cmp word [bz_plp], bz_plt + 2 * BZ_PLTE ; (a second lift: the new window's,
    jb .one                     ; SPEC.md 137.12.4.7 - a respawn, a tube or the
    call bz_psel                ; launch's first frame lands beside either)
.one:
    call bz_ptrue
    call bz_pshown
    jc .box
    mov [bz_pline], ax
.out:
    ret
.box:
    call bz_cslab               ; (bz_pline 8000h: its true footprint alone)
    inc word [bz_ncon]
    ret

; bz_psel - THE TRACKED LIFT (SPEC.md 137.12.4.7), on a course with two: the
; first in the lift table (bz_plt) whose TRACK - its slab over its whole rise,
; [pyt, pyb) x words [pxlo, pxhi] - meets the window bz_pwy, bz_pwc WIDENED
; as the walk widens it: the range's lines [8 ra, 8 rb) (137.12.5.2) and the
; column band [c0 - BZ_LCM, c0 + W + BZ_LCM) (137.18.2).  The tool refuses
; two tracks in one widened window (137.12.4.6), so the lift handed over from
; is outside it: neither shown nor on the card, its display state n's alone.
; The one handed to is loaded (bz_pload), not on the card (bz_pline 8000h),
; and in the range (bz_pin 1); none meeting it leaves the tracked one as it
; stands.  Clobbers AX, BX, CX, DX, SI, DI.
bz_psel:
    mov ax, [bz_pwy]
    mov cl, 3
    mov dx, ax
    shr dx, cl                  ; DX = 8 ra, AX = 8 rb: bz_props's .rng
    sub dx, 2
    shl dx, cl
    add ax, BZ_LINES - 1
    shr ax, cl
    add ax, 3
    shl ax, cl
    mov cx, [bz_pwc]            ; CX, DI: the band [lo, hi)
    sub cx, BZ_LCM
    mov di, cx
    add di, [bz_W]
    add di, 2 * BZ_LCM
    mov si, bz_plt
.e:
    cmp si, [bz_plp]
    jae .x                      ; none: the tracked one stands
    cmp [si + 8], dx            ; pyb > 8 ra
    jle .n
    cmp [si + 6], ax            ; pyt < 8 rb
    jge .n
    cmp [si + 4], cx            ; pxhi >= lo
    jl .n
    cmp [si + 2], di            ; pxlo < hi
    jl .hit
.n:
    add si, BZ_PLTE
    jmp short .e
.hit:
    mov bl, [si]
    cmp bl, [bz_pidx]
    je .x
    xor bh, bh
    push es
    mov es, [bz_cseg]
    call bz_lrecsi
    call bz_pload
    pop es
    mov word [bz_pline], BZ_PLNONE
    mov byte [bz_pin], 1
%ifdef BZDEV
    inc word [bz_nphand]        ; (the hand-overs: a harness's count)
%endif
.x:
    ret

; bz_pstrip - A STRIP MEETING THE SLAB (SPEC.md 137.12.4.3), after the camera
; (the strips are its), bz_wtop set: the entering rows and column bring course
; cells from the map, which does not hold the slab.  On a frame whose slab box
; was not chosen, the slab's box CLIPPED to those cells - the bounding rect of
; its footprint's meets with the rows and with the column, inside the
; footprint and so one box - is the contact group (bz_ctype 3).  A contact
; LANE yields it the slot: its map words go back to its drawn pose and it
; waits (display only, 137.12.5.2) - a post LIGHTING too, a frame late; a
; must-draw rotor cannot meet this case (the tool keeps a windmill and a
; track out of one window, 137.12.4.6), and there the slab's strip cells
; wait for its next box.  It does not feed
; bz_heavy (137.12.7: the slab NEAR the edge does).  Clobbers AX, BX, CX, DX.
bz_pstrip:
    cmp byte [bz_pidx], 0ffh
    je .out
    cmp byte [bz_full], 0
    jne .out
    cmp byte [bz_ctype], 2      ; its box: the whole footprint, drawn and true
    je .out                     ; (its own group, or beside a post's)
    test byte [bz_pflag], 4
    jnz .out
    cmp word [bz_pline], BZ_PLNONE
    je .out
    mov ax, [bz_dr]
    or ax, [bz_dc]
    jnz .go
.out:
    ret
.go:
    mov byte [bz_pany], 0
    mov ax, [bz_pox]            ; the footprint, words x lines inclusive
    mov cl, 3
    shr ax, cl
    mov [bz_lrc], ax
    add ax, BZ_BOXW - 1
    mov [bz_lrc + 2], ax
    mov ax, [bz_pline]
    mov [bz_lrc + 4], ax
    add ax, BZ_PLH - 1
    mov [bz_lrc + 6], ax
    mov ax, [bz_dr]             ; THE ROWS: the new window's bottom dr (top -dr)
    or ax, ax
    jz .col
    mov cl, [bz_lsh]
    mov bx, [bz_wtop]
    jns .down
    neg ax
    shl ax, cl                  ; -dr rows' lines:
    mov cx, bx                  ; [top, top + lines - 1]
    mov dx, bx
    add dx, ax
    dec dx
    jmp short .rows
.down:
    shl ax, cl                  ; dr rows' lines:
    mov dx, bx                  ; [top + LINES - lines, top + LINES - 1]
    add dx, BZ_LINES - 1
    mov cx, bx
    add cx, BZ_LINES
    sub cx, ax
.rows:
    mov ax, [bz_c0n]
    mov bx, ax
    add bx, [bz_W]
    dec bx
    call bz_pmeet
.col:
    mov ax, [bz_dc]             ; THE COLUMN: the new window's left (right)
    or ax, ax
    jz .done
    mov ax, [bz_c0n]
    js .left
    add ax, [bz_W]
    dec ax
.left:
    mov bx, ax
    mov cx, [bz_wtop]
    mov dx, cx
    add dx, BZ_LINES - 1
    call bz_pmeet
.done:
    cmp byte [bz_pany], 0
    je .out
    cmp byte [bz_ctype], 1
    jne .take
    cmp byte [bz_must], 0       ; (a must-draw ROTOR keeps the slot - bz_must
    jne .out                    ; is one only when it was chosen; a post
                                ; lighting yields it as a contact lane does
                                ; and lights next frame, its lit frames
                                ; counted only once it is on the glass)
    mov bl, [bz_cln]            ; a contact lane waits: its drawn pose back
    xor bh, bh
    mov al, [bz_cold]
    call bz_lsync
    mov al, [bz_cage]
    mov [bz_lage + bx], al
    inc word [bz_ndef]
    dec word [bz_ncon]
.take:
    mov ax, [bz_prc]
    mov [bz_crect], ax
    mov ax, [bz_prc + 2]
    mov [bz_crect + 2], ax
    mov ax, [bz_prc + 4]
    mov [bz_crect + 4], ax
    mov ax, [bz_prc + 6]
    mov [bz_crect + 6], ax
    mov byte [bz_ctype], 3
    inc word [bz_ncon]
    inc word [bz_npbx]
    ret

; AX = x0, BX = x1 (words), CX = y0, DX = y1 (lines), inclusive: a strip's meet
; with the slab's footprint (bz_lrc), unioned into bz_prc (bz_pany 1 once one
; is found).  Clobbers AX, BX, CX, DX.
bz_pmeet:
    cmp ax, [bz_lrc]
    jge .a
    mov ax, [bz_lrc]
.a:
    cmp bx, [bz_lrc + 2]
    jle .b
    mov bx, [bz_lrc + 2]
.b:
    cmp ax, bx
    jg .no
    cmp cx, [bz_lrc + 4]
    jge .c
    mov cx, [bz_lrc + 4]
.c:
    cmp dx, [bz_lrc + 6]
    jle .d
    mov dx, [bz_lrc + 6]
.d:
    cmp cx, dx
    jg .no
    cmp byte [bz_pany], 0
    jne .u
    mov byte [bz_pany], 1
    mov [bz_prc], ax
    mov [bz_prc + 2], bx
    mov [bz_prc + 4], cx
    mov [bz_prc + 6], dx
    ret
.u:
    cmp ax, [bz_prc]
    jge .u1
    mov [bz_prc], ax
.u1:
    cmp bx, [bz_prc + 2]
    jle .u2
    mov [bz_prc + 2], bx
.u2:
    cmp cx, [bz_prc + 4]
    jge .u3
    mov [bz_prc + 4], cx
.u3:
    cmp dx, [bz_prc + 6]
    jle .no
    mov [bz_prc + 6], dx
.no:
    ret

; bz_povr - the slab's ONE DECISION a frame (SPEC.md 137.12.4.5): bz_pov FFh
; when no slab is on the card, else 1 - OVER the ball - when
;     z_b + m < its top   and   s_b <= sP
; (z_b the ball's whole px, m BZ_CLIMB grounded and 0 airborne, as the
; occluder rule's; its top hP + I at the DRAWN line, hP + poy - line; sP its
; shaft's cell row Awx + Awy, bbcourse.slab_s), and 0 under it.  A hidden ball
; draws nothing, so under.  Clobbers AX, CX.
bz_povr:
    mov byte [bz_pov], 0ffh
    cmp byte [bz_pidx], 0ffh
    je .out
    mov ax, [bz_pline]
    cmp ax, BZ_PLNONE
    je .out
    mov byte [bz_pov], 0
    cmp byte [bz_tube], 0
    jne .out
    mov cx, [bz_poy]            ; its top: hP + poy - line
    sub cx, ax
    add cx, [bz_php]
    mov ax, [bz_psa]            ; sP
    cmp [bz_sb], ax
    jg .out
    mov ax, [bz_gz + 1]         ; z_b + m
    cmp byte [bz_air], 0
    jne .a
    add ax, BZ_CLIMB
.a:
    cmp ax, cx
    jge .out
    mov byte [bz_pov], 1
.out:
    ret

; bz_pover - after the occluder pass: the slab OVER the ball (bz_pov 1) laid
; into every box it meets, last (137.12.4.5's order).  Preserves nothing.
bz_pover:
    cmp byte [bz_pov], 1
    jne .out
    push ds
    pop es
    mov si, bz_boxes
    mov cx, [bz_nbox]
    jcxz .out
.b:
    push cx
    call bz_pblit
    pop cx
    add si, BZ_BOXD
    loop .b
.out:
    ret

; bz_pblit - THE SLAB at its drawn line (bz_pline) into box SI, clipped to it:
; parity copy (bz_pline AND 1) of its sprite - the Hercules's mid level is a
; checker tied to the line, so the fetch translated copy p's row r through
; table (p + r) AND 1 (bonanza.asm bz_hxlat) - mask AND, frame OR, BZ_PLB bytes
; a line from world byte bz_pox / 4 (a 16 px column: no shift).  The mask and
; the frame are read through the course part's own segment.  DS = ES = ours.
; Preserves all but AX, BX, CX, DX, DI, BP.
bz_pblit:
    push si
    mov ax, [bz_pline]
    mov cx, [si + 2]            ; rows i in [imin, imax): pline + i in the box
    sub cx, ax
    jge .i0
    xor cx, cx
.i0:
    mov dx, [si + 2]
    add dx, [si + 6]
    sub dx, ax
    cmp dx, BZ_PLH
    jle .i1
    mov dx, BZ_PLH
.i1:
    sub dx, cx                  ; DX = the rows, CX = imin
    jle .out
    mov bx, [bz_pox]
    shr bx, 1
    shr bx, 1                   ; BX = the slab's first world byte
    mov ax, [si]                ; bytes k in [kmin, kmax): bx + k in the box
    shl ax, 1
    sub ax, bx
    jge .k0
    xor ax, ax
.k0:
    mov bp, [si]
    add bp, [si + 4]
    shl bp, 1
    sub bp, bx
    cmp bp, BZ_PLB
    jle .k1
    mov bp, BZ_PLB
.k1:
    sub bp, ax                  ; BP = the bytes a row, AX = kmin
    jle .out
    mov di, [bz_pline]          ; the destination: buf + (pline + imin - y0) 8
    add di, cx                  ; + (bx + kmin - 2 x0)
    sub di, [si + 2]
    shl di, 1
    shl di, 1
    shl di, 1
    add di, [si + 8]
    add di, bx
    add di, ax
    mov bx, [si]
    shl bx, 1
    sub di, bx
    mov si, cx                  ; the source: the copy's mask + 8 imin + kmin
    shl si, 1
    shl si, 1
    shl si, 1
    add si, ax
    add si, [bz_pspr]
    test byte [bz_pline], 1
    jz .p0
    add si, 2 * BZ_PLH * BZ_PLB
.p0:
    cmp bp, BZ_PLB              ; WHOLE ROWS (the slab's own box, the ball's
    jne .bytes                  ; box riding it at the same columns): the
    mov cx, dx                  ; buffer's and the sprite's lines are both 8
    push ds                     ; bytes, so the rows are ONE run of words,
    mov ds, [bz_cseg]           ; a row's four an iteration
.w:
%rep BZ_PLB / 2
    lodsw
    and ax, [es:di]
    or ax, [si + BZ_PLH * BZ_PLB - 2]
    stosw
%endrep
    loop .w
    pop ds
    jmp short .out
.bytes:
    mov cx, bp
    mov bx, BZ_BOXW * 2
    sub bx, cx                  ; BX = the buffer's step after a row's bytes
    mov bp, BZ_PLB
    sub bp, cx                  ; BP = the sprite's
    mov dh, cl                  ; a row's bytes: its words (CX), then an odd
    and dh, 1                   ; byte (DH; the rows are DL's, at most BZ_PLH)
    shr cx, 1
    push ds
    mov ds, [bz_cseg]
.r:
    push cx
    jcxz .b
.bw:
    lodsw                       ; the mask (a set bit keeps the box)...
    and ax, [es:di]
    or ax, [si + BZ_PLH * BZ_PLB - 2] ; ...and the frame, BZ_PLH rows on
    stosw
    loop .bw
.b:
    or dh, dh
    jz .bn
    lodsb
    and al, [es:di]
    or al, [si + BZ_PLH * BZ_PLB - 1]
    stosb
.bn:
    pop cx
    add si, bp
    add di, bx
    dec dl
    jnz .r
    pop ds
.out:
    pop si
    ret
