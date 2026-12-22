#!/usr/bin/env python3
"""t_bbedit - the course builder's model and the compiler's warning tier
(SPEC.md 148.58.3 - 148.58.5), on the host, no emulator:

 1. ROUND TRIP: every course under apps/bonanza/courses/ read and written by
    tools/bbedproj.py is byte-identical, and moving every statement that has
    a position and then undoing every move is byte-identical too;
 2. MOVE: every course moved one cell (+1, +1) lays the same cells at the
    same heights, one cell over - so coord_slots names every position each
    statement has (a `half` prefix, a ramp's span, water's ripple cell, ...);
 3. WARNINGS: a flag wholly behind a wall is a WARNING without --strict, a
    REFUSAL with it, no warning when it is `hidden`, an accepted one with
    `accept hidden X Y`, and a refusal in the plain build once the course
    says `strict`;
 4. USES: placing a family's element (a magnet) adds its `uses` line;
 5. ONE LAYER: a ramp cut into a floor moves no other cell and undoes in one step; a floor past the
    picture gets the narrowest `width` and `origin` that hold it (80 and 224, the compiler's own
    minimum), and one past 160 columns is left refused (auto_band);
 6. REJOIN: the ramp made floor again rejoins into the one rectangle (tidy), as one undo step (group),
    and a route point is the last thing a click at its cell reaches;
 7. DIAGONALS: PLAY's split cells report their pieces and a click picks the piece under it; a boost pad,
    magnet or membrane wholly behind a wall builds, with a warning;
 9. SHAPES (148.58.19): every chute, pit and hump of the shipped courses reads and writes back as it was
    (bbedshape.parse / code); on a constructed plate a chute made from nothing, dragged by an end and a
    corner, given a left turn and run the other way still compiles, a pit and a ridge too - and the ride
    readout (bbedjob.rides, the game's Physics) takes each ball through the steered chute and over the
    ridge at full speed.
 10. THE MAP (148.58.20): every pad, route, icon and lives statement of the shipped pathway reads and writes
    back to the same meaning (bbedmap.parse_map / *_code); a route step bridged is legal; pad 1 dragged a cell
    takes its routes with it and the map compiles; a pad dropped on another's cell is refused; a course of
    the author's (`# builder-course:`) put on the map from pad 7, one of the three pads whose course has an exit free,
    at (7, 6) - pad, route, icon - compiles.
 11. EDITS KEEP THE ROUTE (148.58.22): a floor cut back from under two route points leaves them moved to the
    nearest floor (relocate_ways), folded into the edit's one undo step (merge_since), and the course lays out;
    a ramp reshaped longer keeps its slope (reshape: 4 to 9 over 10 cells at half a unit a cell); ways_in
    finds the start, the flag and the route points on a floor.
 12. THE GAME'S RULES IN THE FULL CHECK (148.58.23): a course with no `music` compiles and is refused by the
    check job naming the song; the builder's New course template passes it; with TRAP_CHECK off (the builder's
    default, 148.58.24) a 3-cell gap a jump pickup carries glass over compiles.
 13. TUBES (148.58.26, 148.12.3.3): a KEEP tube made from nothing on a plain floor, an end dragged, a right
    turn added and made a DROP compiles, the tube laying its own body along both legs.
    13d (148.12.3.5, 148.58.39): a pipe's height a leg - set_leg_height writes `body 6 4`, read back the same,
    kept through a point added and a corner axis_path inserts, each leg's walls laid at its height - and a
    `column 1` over a gap floating the body one unit deep, one over floor refused (`column hangs nothing`).
    13e (148.12.3.6, 148.58.40): `body 5 column 1` over the floor a pipe the ball passes under - its cells the
    floor with the slab over it, each an archway element, `uses archway` added by the builder - and `body 4.5`
    (1.5 units of room) refused.
    13f (148.12.3.7): a tube's `top` (the Walkable top) read and written by the shape editor, `uses archway` added
    by the builder, its passable cells archway elements with a TOP and its walls walkable ones; none without it.
 14. DRAFTS AND TRACES (148.58.27): a drafted path made axis-legged (a corner where two points differ along both
    axes, a point mid-run dropped), a Ctrl-click past the end a new end, and a tube traced through three cells
    compiles with its body laid.
 8. GAP BANDS (148.58.21): (and a mark an edit left with nothing to band is dropped by the picture job,
    which draws the picture rather than refusing it) a ledge's faces over the lower floor are the detector's candidates; marking two
    neighbours folds them into one `gap rect`, unmarking one of a statement's faces rewrites it to the rest
    (and drops a piece that would band nothing), unmarking the last deletes the line - and the compiler's
    `marked` agrees after every step.

 16. THE OCCLUDER VIEW (148.58.32): on FLAG's floor a record the wall cuts hides a floor cell behind it, named by
    bbedjob.occ_data (owner, the cells it hides, its cells flagged); set_noocclude over every cell it hides
    and the compiler cuts it no more; taken out, the course is the text it was; the start is refused.

 18. WHAT ONLY MADE SENSE ON THE GROUND, AND ERRORS BY IDENTITY (148.58.38): MILL's deadlock - a float left on
    deleted ground and a launch tube landing off a floor, both already there - the float deletes even with the
    shape editor's Try it on the tube pending (its picture killed), the picture then refusing on the tube's
    landing; the tube deletes with the float still refused; an edit renumbering the float is kept, one adding
    a NEW error is not; a floor deleted takes its exact float and paint in one undo step; paint_in finds a
    floor's inner paint; FIXES offers "Remove this overhang" and it clears the refusal; the Source tab's Apply
    is one undo step and is kept with an error.

 17. EVERY OPTION HAS A CONTROL (148.58.37): every clause of tools/bbedopts.py's GRAMMAR list (the audit,
    docs/plans/BONANZA-BUILDER-OPTIONS.md) has its row in OPTIONS and every row is in GRAMMAR; on a statement
    with every clause written (FULL) each row reads its value, and cleared then set back to it the statement
    is legal again with the same value - so a clause the grammar wants in one place goes back there (the
    see-saw's `rest` after its pivot, a clock's `frame` before `digits`, water's `open` before `ripple`); on
    the bare statement each row's default writes a legal clause and clearing it gives the bare statement back.

 19. A MOUTH HEIGHT THE BUILDER CHOSE (148.58.41): the compiler's MouthFit names the height that fits (2.5 on a
    4-unit wall); the palette's drop's `height 3` and the kind switch's 2 are fitted on the picture's refusal, in
    the placement's undo step; a height typed in the Mouth height field is never changed, its row's fix button
    "Use height 2.5" builds; a drop traced onto a wall comes out on the floor past it, as one traced past it
    does, and no traced end writes a floor over a cell the course has (an empty one still gets one).

 20. A FLAG'S BLANK BALL IS THE BALL YOU HAD (SPEC.md 148.14.4.5, the owner 2026-11-23): the flag's "Ball here"
    row names its blank "as when touched" and its hint says a fall returns as the ball that touched the flag;
    cleared it writes the bare `checkpoint`, which compiles AS TOUCHED (+17 = CK_TOUCH), while `ball glass`
    compiles glass; and a blank flag a steel pad can bring steel to, past a gap steel cannot hop, is refused
    with words naming the flag, its missing Ball here and the steel ball.

 21. THE OCCLUDERS AS SHIPPED (SPEC.md 148.58.44): on item 16's floor occ_data's `shipped` is the part's records
    (c.records, after AV and the merge) pixel for pixel, fewer than the rule's, each naming the cells that need it
    and the rule's records sharing its pixels; bbedocc.OccView shows them by default, the rule's under "as cut",
    its status "N records shipped (M before AV)"; a noocclude over a shipped record's cells
    leaves no shipped record over its pixels needed by them alone. Red by hand: occ_data's `shipped` made the
    rule's rows ("304 records for the part's 215"), or OccView.shipped() False ("does not show the shipped records
    by default").  SPEC.md 148.58.85: the overlay bbedocc.derive makes at once from the first cut for that
    noocclude agrees with the real cut - the shipped record gone, no pixel of the rule's the real cut has taken out
    (AV's residual may differ: the real cut wins), the same noocclude cells. Red by hand: derive's `gone` always False ("still shows record").
 22. OVER 256 MASKS (SPEC.md 148.58.45): the 256 masks' refusal explained and its fix button writing `masks banded`
    once; a band over its 256 explained with no button; the Course tab's box reading and writing the line. Red by
    hand: the WHOLE_FIXES row's pattern changed, or _apply_course without its `masks` row.
 23. THE CUT SHOWN ON A REFUSAL (SPEC.md 148.58.46): REC_ROW_MAX lowered to 1, the refused course's occ.json still
    written (both lists, needs, flags, the refusal) and the overlay saying REFUSED. Red by hand: partial_course
    returning None.
 24. SEVERAL AT ONCE (SPEC.md 148.58.47): a rectangle selects every shipped record, Ctrl-click in and out, the
    union of their cells made noocclude in ONE edit that one Undo takes back, several noocclude cells taken out in
    one. Red by hand: toggle only adding, or noocclude split into two edits.
 25. THE ROUTE'S WARNINGS (SPEC.md 148.58.49): on constructed courses, a way next to / on a see-saw's plate, a leg
    across an L's inside corner the arrows fall off, a tube mouth the route passes two cells off and a windmill
    doorway's cell left by its -x face are each named on the right way's line - and none is named for the way two
    cells clear, a way in the L's corner, a gap across the whole leg, a way on the mouth, the doorway left -y or by
    its corner; the plate's way on a leg the arrows really take is not named (the proof). The check job (strict)
    carries them as warnings; each has its explanation; the mouth's and doorway's buttons add the way after the
    named one in its branch, the plate's removes it, the gap's offers none. The toolbar's Autopilot names the
    picker's branch (148.58.50). Red by hand (2026-11-23): _lint_exit's corner (None) counted as a miss ("left by
    the corner ... got [('door' ..."), the detour test removed ("a gap across the whole leg"), _lint_proven made
    empty ("its leg taken by the arrows (the proof)").

 26. COURSE STATS (SPEC.md 148.58.51): the check job's stats for FIRST - its records, masks, blocks, part and
    picture the compile's own, each with its bound, the floppy's bytes os88pkg.compress_part's LZB of the part with
    its song, nothing past a bound - and DOWN, past 1,024 px and in SHEETS (and nothing else), its width at its
    bound. Red by hand (2026-11-23): course_stats's wide test made `c.cols > 160` ("DOWN goes past ['sheets'],
    not ['wide', 'sheets']").

 28. KIT VISIBILITY (SPEC.md 148.58.52): on MILL the Kit overlay's B and F (bbedjob.kit_overlay) and K (kit_masks on
    the occluder compile) are the shipped compile's c.kit_use, each class's account its counts; the block map, `dy`
    lines up, puts each kit piece over the picture pixels that ARE it (98% or more: a few pixels differ between the
    two alignments) and occ.json is the compile's records moved up those lines; the summary line and the tint read
    the same figures; the Kit tab's job (kit_lib) counts MILL using exactly c.kit_use, its block places the map's,
    its staleness its own counts'. Red arms, run every time: the map placed at dy 0 fits under 90% of the kit
    blocks, and a stubbed kit_use (one block fewer) changes the overlay's data. Red by hand (2026-11-24): occluders'
    shift dropped ("occ.json's shipped record 0 is not the compile's moved up 6 lines"); kit_overlay without its
    aligned compile ("named B ... for the compile's").

 29. DIAGONALS AND CORNERS SELECTED AND EDITED (SPEC.md 148.58.53): the palette's Diagonals and corners group
    names Half tile, Quarter tile, Cut a corner, Diagonal strip and Box, each with its Add choices; Half tile on a
    2 x 2 area of a floor writes `floor half left rect ...` at the floor's height and the course lays the left
    halves; on an empty cell it brings floor; one Undo takes it back. The Piece row (bbedopts) set to quarter n,
    whole and back to half left on that statement lays exactly those pieces each time; Box on an area writes the
    screen rectangle through its corner cells' centres and lays out; on a compiled course an Iso click in a TB, an LR
    and a quartered cell picks the piece whose top the pixel shows (bbedit.iso_frac): the left half's every pixel
    left of the cell's centre column, the up half's every top pixel above its diagonal. Red by hand (2026-11-24):
    iso_frac returning None ("an Iso click in the TB cell picked"), the Piece row's apply not taking the old piece
    out ("the Piece row set to 'quarter n'"), or the Piece row dropped from OPTIONS (item 17: "no row for
    floor's half|quarter").

Red arms, by hand: drop the `half`/`quarter` skip from bbedproj.coord_slots
(item 2 goes red on DOWN), make bbcourse._visual raise again (item 3), or
make toggle_gap's `codes` keep the pieces no face is in (item 8: "gap bands
nothing"), make occ_data add no cell to a record's `needs` (item 16: "no record
of the wall hides a cell behind it"), or cut with `rcut = reach` in
compile_course (item 16: "noocclude ... left record(s)"); delete crack's `hole` row from bbedopts.OPTIONS
(item 17: "no row for prop crack's hole"), or give the see-saw's `rest` row `at=None` (item 17: "rest ...
not legal again"); for item 18, drop the `text != tried` test from bbedshape.picture_refused ("undid the float's
delete") or make bbedit.App._edit compare `after != before` again ("an edit above the float was refused");
for item 19, keep `fit = None` in bbcourse's mouth refusal ("MouthFit line 12 fit None"), drop the palette's
`auto_mouth.add` ("the palette's drop was not fitted"), set_kind's `mouth_auto` ("the kind switch's drop was
not fitted"), _fit_mouth's is_auto_mouth test ("a typed height was changed"), the FIXES row's "Use height {0}"
words, _add_traced's wall extension ("a drop traced onto the wall laid []") or its `d is None` ("wrote a floor
over it").
"""

import glob
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B  # noqa: E402
import bbedproj as E  # noqa: E402
import bbedshape as S  # noqa: E402
import bbedjob as J  # noqa: E402
import bbedmap as M  # noqa: E402
import bbedopts as OPT  # noqa: E402
import bbedit as W  # noqa: E402
import tempfile  # noqa: E402

FLAG = """course HFLAG "Hidden flag"
width 64
ball rubber
floor rect 3 3 13 8 flat 4
wall rect 7 6 10 8 flat 20
start 4 4
checkpoint 6 5%s
goal rect 12 3 13 5 flat 4
clock 11 3
target 30
way 4 4
way 12 4
%s"""

# item 17: each statement kind bbedopts answers for, bare and with every clause it may take written (one form)
OPT_BARE = {
    ("art", None): "art down_sign.bba 8 16", ("teleport", None): "teleport keep 4 4 6 6 to 9 4",
    ("goal", None): "goal rect 4 4 6 6 flat 2", ("floor", None): "floor rect 4 4 6 6 flat 2",
    ("wall", None): "wall tile 4 4 flat 3", ("hole", None): "hole rect 4 4 6 6",
    ("water", None): "water rect 4 4 6 6 top 4 bed 0",
    ("arch", None): "arch 4 4 +x", ("float", None): "float rect 4 4 6 6", ("gap", None): "gap rect 4 4 6 6",
    ("guard", None): "guard rect 4 4 8 8", ("seesaw", None): "seesaw 4 4 6 5 along x pivot 3",
    ("archway", None): "archway rect 4 4 6 5 along x", ("cup", None): "cup 4 4",
    ("checkpoint", None): "checkpoint 4 4", ("clock", None): "clock 4 4", ("spring", None): "spring 4 4 768",
    ("pad", None): "pad rubber 4 4", ("label", None): 'label 1 2 3 glyphs "HI"', ("way", None): "way 4 4",
    ("prop", "windmill"): "prop windmill 4 4", ("prop", "bumper"): "prop bumper 4 4",
    ("prop", "platform"): "prop platform 4 4 4", ("prop", "turntable"): "prop turntable 4 4 size 2 fill oo/..",
    ("prop", "bridge"): "prop bridge 4 4 6 6 channel ring", ("prop", "boost"): "prop boost 4 4 face +x",
    ("prop", "magnet"): "prop magnet 4 4 face -x", ("prop", "blower"): "prop blower 4 4 face +y region 4 5 6 7",
    ("prop", "popspikes"): "prop popspikes 4 4 period 128 on 64", ("prop", "crack"): "prop crack 4 4",
    ("prop", "gate"): "prop gate 4 4 channel ring", ("prop", "plate"): "prop plate 4 4 channel ring",
    ("prop", "key"): "prop key 4 4 channel ring", ("prop", "speed"): "prop speed 4 4",
    ("prop", "jump"): "prop jump 4 4", ("prop", "life"): "prop life 4 4"}
OPT_FULL = {
    ("goal", None): ("goal quarter e rect 4 4 6 6 flat 2 exit 1 hidden", "goal box -3 3 7 15 chamfer 1 flat 2"),
    ("floor", None): ("floor half left rect 4 4 6 6 flat 2", "floor quarter n tile 4 4 ramp x 4 5 1 1.5",
                      "floor box -3 3 7 15 chamfer flat 2"),
    ("wall", None): ("wall half up tile 4 4 flat 3", "wall box -3 3 7 15 chamfer 1 flat 3"),
    ("hole", None): ("hole half right rect 4 4 6 6", "hole box -3 3 7 15 chamfer 1"),
    ("water", None): "water rect 4 4 6 6 top 4 bed 0 open ripple 4 4",
    ("arch", None): "arch 4 4 +y guard height 2.5", ("float", None): "float rect 4 4 6 6 thick 1",
    ("gap", None): "gap rect 4 4 6 6 sw", ("guard", None): "guard rect 4 4 8 8 side +x -y height 2.5",
    ("seesaw", None): ("seesaw 4 4 6 5 along x pivot 3 rest + period 64 flat 6 seed 3 base 1.5",
                       "seesaw 4 4 6 5 along x pivot 3 base ground"),
    ("archway", None): "archway rect 4 4 6 5 along y under 3 top",
    ("cup", None): "cup 4 4 capture 200 exit 1 hidden", ("checkpoint", None): "checkpoint 4 4 ball steel",
    ("clock", None): "clock 4 4 frame pin digits 1 2 ink white", ("spring", None): "spring 4 4 500",
    ("art", None): ("art down_sign.bba 8 16 behind rails", "art down_sign.bba 8 16 on 5 6",
                    "art down_sign.bba -8 16 world on 5 6", "art down_sign.bba 8 -16 world behind rails"),
    ("pad", None): "pad steel 4 4", ("label", None): 'label 1 2 3 glyphs "HI" ink 2',
    ("way", None): "way 4 4 branch AB from 1",
    ("teleport", None): ("teleport launch 4 4 6 6 to 9 4 out +y speed 128 0 200 height 2 at 1.5 contact",
                         "teleport drop 4 4 to 9 4 out +x height 3"),
    ("prop", "windmill"): "prop windmill 4 4 period 32 closed 12 20 seed 5",
    ("prop", "bumper"): "prop bumper 4 4 kick 200",
    ("prop", "platform"): "prop platform 4 4 3 period 64 dwell 4 seed 3",
    ("prop", "turntable"): "prop turntable 4 4 size 3 fill oo./.o./.oo quarter 32 turn ccw seed 9 warn 8",
    ("prop", "bridge"): ("prop bridge 4 4 6 6 period 64 on 20 seed 3 style picket",
                         "prop bridge 4 4 6 6 channel cross style grille"),
    ("prop", "boost"): "prop boost 4 4 face +y strength 30 flat",
    ("prop", "magnet"): ("prop magnet 4 4 face -x range 4 strength 48", "prop magnet 4 4 face down -x strength 9"),
    ("prop", "blower"): "prop blower 4 4 face up region 4 4 6 6 strength 9 top 4 lift gust 16 16 seed 3 flag",
    ("prop", "popspikes"): "prop popspikes 4 4 period 64 on 20 seed 3", ("prop", "crack"): "prop crack 4 4 hole wide",
    ("prop", "gate"): ("prop gate 4 4 channel plus along y style picket", "prop gate 4 4 channel plus art door"),
    ("prop", "plate"): "prop plate 4 4 channel box",
    ("prop", "key"): "prop key 4 4 channel box", ("prop", "speed"): "prop speed 4 4 for 4 overwrite respawn",
    ("prop", "jump"): "prop jump 4 4 for 4 overwrite respawn", ("prop", "life"): "prop life 4 4 once"}


def options_check():
    """item 17 (SPEC.md 148.58.37): every option the grammar has, a row; each row round-trips -> [problems]"""
    bad = []
    for key, ids in OPT.GRAMMAR.items():
        have = [OPT.option_id(o) for o in OPT.OPTIONS.get(key, [])]
        bad += ["options: no row for %s's %s" % (" ".join(k for k in key if k), w) for w in ids if w not in have]
    for key, rows in OPT.OPTIONS.items():
        bad += ["options: %s's row %s is not in GRAMMAR" % (key, OPT.option_id(o)) for o in rows
                if OPT.option_id(o) not in OPT.GRAMMAR.get(key, ())]
        if key not in OPT_FULL or key not in OPT_BARE:
            bad.append("options: no sample statement for %r" % (key,))
            continue
        fulls = OPT_FULL[key] if isinstance(OPT_FULL[key], tuple) else (OPT_FULL[key],)
        bare = E.tokens(OPT_BARE[key])
        for t in [E.tokens(f_) for f_ in fulls] + [bare]:
            if OPT.statement_error(E.join_tokens(t)):
                bad.append("options: the sample %r is refused: %s" % (E.join_tokens(t),
                                                                     OPT.statement_error(E.join_tokens(t))))
        read = set()
        for full in [E.tokens(f_) for f_ in fulls]:
            for o in OPT.options_for(full):
                oid, v = OPT.option_id(o), OPT.value(full, o)
                if v in (None, False, set()) and o["t"] != "mode":
                    continue
                read.add(oid)
                if o["req"] or o["t"] == "mode" or o["w"] is None and o["t"] != "bare":
                    continue
                blank = {"flag": False, "sides": set()}.get(o["t"], "")
                back = OPT.apply(OPT.apply(full, o, blank), o, v)
                err = OPT.statement_error(E.join_tokens(back))
                if err or OPT.value(back, o) != v:
                    bad.append("options: %s's %s cleared and set back to %r: %r, not legal again (%s)" % (
                        key, oid, v, E.join_tokens(back), err))
        bad += ["options: %s's %s reads no value from any of %r" % (key, OPT.option_id(o), fulls) for o in rows
                if OPT.option_id(o) not in read and not (o["t"] == "choice" and not o["vals"])]
        for o in OPT.options_for(bare):
            oid = OPT.option_id(o)
            if o["t"] == "mode":
                vals = [m[0] for m in o["modes"]]
            elif o["req"]:
                continue
            else:
                vals = [True if o["t"] == "flag" else {"+x", "-y"} if o["t"] == "sides" else o["vals"][0]
                        if o["t"] == "bare" else o["vals"][-1] if o["t"] == "choice" else o["d"]]
            for v in vals:
                t2 = OPT.apply(bare, o, v)
                err = OPT.statement_error(E.join_tokens(t2))
                if err:
                    bad.append("options: %s's %s set to %r: %r refused (%s)" % (key, oid, v, E.join_tokens(t2),
                                                                               err[:120]))
                elif o["t"] != "mode" and OPT.apply(t2, o, {"flag": False, "sides": set()}.get(o["t"], "")) != bare:
                    bad.append("options: %s's %s set and cleared is not the bare %r" % (key, oid, OPT_BARE[key]))
    return bad


class _StubApp(object):
    """the window's checked edit (bbedit.App._edit, delete, do_fix's FIXES) and what the shape editor calls, with
    no Tk - for item 18"""
    _edit = W.App._edit
    delete = W.App.delete
    undo, _undo_banner, _new_warnings = W.App.undo, W.App._undo_banner, W.App._new_warnings

    def __init__(self, text):
        self.doc = E.Document(text, "d.bbc")
        self.sel, self.sels, self.keep, self._note, self.pic_err = None, [], None, "", None
        self.banner, self.msgs = None, []

    def _msg(self, t):
        self.msgs.append(t)

    def _banner(self, t, keep=False):
        self.banner = t

    def select(self, ln, **kw):
        self.sel = ln

    def _fill_inspector(self):
        pass

    def _redraw(self):
        pass


def _full_error(text):
    held, B.BLK_MAX = B.BLK_MAX, 1 << 30
    try:
        B.compile_course(text, "d.bbc", occluders=False)
        return None
    except B.CourseError as e:
        return str(e)
    finally:
        B.BLK_MAX = held


class _DiagApp(_StubApp):
    """the window's diagonal tools (SPEC.md 148.58.53) with no Tk"""
    piece_area = W.App.piece_area
    add_box = W.App.add_box
    add_diagonal = W.App.add_diagonal
    cut_corner = W.App.cut_corner
    _heights = W.App._heights
    _flat_heights = W.App._flat_heights

    class _H(object):
        def get(self):
            return "4"

    def __init__(self, text):
        _StubApp.__init__(self, text)
        self.height, self.area = self._H(), None


DIAG = """course DIAGT "Diagonals"
width 64
ball rubber
floor rect 3 3 13 9 flat 4
start 4 4
goal rect 12 3 13 5 flat 4
clock 11 3
target 30
music fairway
way 4 4
way 12 4
"""

DIAG_ISO = DIAG.replace("start 4 4", """floor half left tile 6 5 flat 4
wall half right tile 6 5 flat 6
floor half up tile 8 5 flat 4
floor half down tile 8 5 flat 3
floor quarter n tile 6 7 flat 4
wall quarter e tile 6 7 flat 6
start 4 4""")


class _CopyApp(_StubApp):
    """the window's multi-move, copy and paste (SPEC.md 148.58.57) with no Tk"""
    move_multi = W.App.move_multi
    _selected = W.App._selected
    _reselect = W.App._reselect
    _companions = W.App._companions
    _surface_of = W.App._surface_of
    _float_of = W.App._float_of
    _shape = W.App._shape
    copy_sel = W.App.copy_sel
    cut_sel = W.App.cut_sel
    paste = W.App.paste

    class _Root(object):
        def clipboard_clear(self):
            raise RuntimeError("no Tk")

        def clipboard_get(self):
            raise RuntimeError("no Tk")

    def __init__(self, text):
        _StubApp.__init__(self, text)
        self.root, self.clip, self._status_full = self._Root(), None, ""

    def _error(self, t):
        self.msgs.append(t)
        self.banner = t

    def select(self, ln, add=False, **kw):
        if add and ln:
            self.sels.append(ln)
        else:
            self.sels = [ln] if ln else []
        self.sel = ln


class _CutApp(_CopyApp):
    """the window's move of ground and its Cut out (SPEC.md 148.58.14, 148.58.97) with no Tk"""
    move_sel = W.App.move_sel
    cut_out = W.App.cut_out
    _cut_host = W.App._cut_host


def cutout_check():
    """SPEC.md 148.58.97: a raised piece dragged inside a lower floor keeps its height and stays a piece of its
    own; a same-height piece still rejoins; Cut out lays the expected statements and undoes in one step
    -> [problems]"""
    bad = []
    base = ('course CUT "Cut"\nwidth 64\nball rubber\n\nfloor rect 4 4 14 12 flat 4\nstart 5 5\n'
            'goal rect 12 10 14 12 flat 4\ntarget 30\nway 5 5\nway 13 11\n')
    floors = lambda d: sorted(l_ for l_ in d.lines if l_.startswith("floor"))
    ring = ["floor rect 4 4 14 6 flat 4", "floor rect 4 6 7 8 flat 4", "floor rect 4 8 14 12 flat 4",
            "floor rect 7 6 9 8 flat 6", "floor rect 9 6 14 8 flat 4"]
    # (1) Cut out: the cells (7, 6) to (8, 7) at 6 - four pieces round the hole and the piece, one undo step
    app = _CutApp(base)
    if app._cut_host((7, 6, 8, 7)) != 5 or app._cut_host((3, 6, 8, 7)) is not None:
        bad.append("cutout: the host of an area inside the floor is %r, of one reaching past it %r" % (
            app._cut_host((7, 6, 8, 7)), app._cut_host((3, 6, 8, 7))))
    app.cut_out(5, (7, 6, 8, 7), "6")
    if floors(app.doc) != ring or len(app.doc.undo_stack) != 1 or \
            app.doc.statement(app.sel).code != "floor rect 7 6 9 8 flat 6":
        bad.append("cutout: %r in %d step(s), selected %r" % (floors(app.doc), len(app.doc.undo_stack), app.sel))
    elif app.doc.analysis()["cells"][(7, 6)]["h"] != 6 or app.doc.analysis()["cells"][(6, 6)]["h"] != 4:
        bad.append("cutout: the piece's cells are not at 6 and the rest at 4")
    app.doc.undo()
    if app.doc.text() != base:
        bad.append("cutout: one Undo does not take the cut out back")
    # ...red: the pieces round the hole left out - the statements differ
    held = E._rect_minus
    try:
        E._rect_minus = lambda g, r: []
        app = _CutApp(base)
        app.cut_out(5, (7, 6, 8, 7), "6")
        if floors(app.doc) == ring:
            bad.append("cutout: with no pieces round the hole the statements still match (the check is blind)")
    finally:
        E._rect_minus = held
    # (2) the raised piece dragged two cells right, still inside the floor at 4 (its old cells left empty, as a
    # move leaves them): it keeps its 6 and stays a statement of its own
    def holder(d, cell):
        ln = d.analysis()["cells"].get(cell, {}).get("line")
        return d.statement(ln).code if ln else None
    app = _CutApp(base)
    app.cut_out(5, (7, 6, 8, 7), "6")
    app.move_sel(2, 0)
    if holder(app.doc, (9, 6)) != "floor rect 9 6 11 8 flat 6" or holder(app.doc, (12, 6)) != \
            "floor rect 11 6 14 8 flat 4":
        bad.append("cutout: the raised piece dragged inside the floor is %r (swallowed?)" % floors(app.doc))
    # ...red: a piece at the floor's own height (what the move made of a raised one before: it took the height it
    # landed on) rejoins the floor round it - the check above would find no piece of its own
    app = _CutApp(base)
    app.cut_out(5, (7, 6, 8, 7), "4")
    app.move_sel(2, 0)
    h = holder(app.doc, (9, 6))
    if h in ("floor rect 9 6 11 8 flat 4", None) or h != holder(app.doc, (12, 6)) or len(floors(app.doc)) != 4:
        bad.append("cutout: a same-height piece dragged inside the floor does not rejoin: %r" % floors(app.doc))
    return bad


def _norm(doc):
    return [" ".join(s.toks) for s in doc.statements()]


def _course(name):
    return open(os.path.join(ROOT, "apps", "bonanza", "courses", name), encoding="ascii").read()


class _HeightApp(_StubApp):
    """the window's area selection and its height change (SPEC.md 148.58.62), no Tk"""
    _parts_in_area, select_area, multi_height, height_plan, _walls_kept_up, _shape = (
        W.App._parts_in_area, W.App.select_area, W.App.multi_height, W.App.height_plan, W.App._walls_kept_up,
        W.App._shape)

    def __init__(self, text, path="d.bbc"):
        _StubApp.__init__(self, text)
        self.doc.path, self.doc._analysis, self.area = path, None, None


# item 31's constructed courses: a floor with its back wall 2 over it (raised 3, the wall is sunk), and a floor railed
# on its +x side toward a wall 1 under it, a floor under that (the wall raised 2, the rail has nothing to rail)
SUNK = 'course S "s"\nwidth 64\nfloor rect 4 4 10 10 flat 4\nwall rect 4 3 10 4 flat 6\nstart 6 6\n'
GUARDW = ('course G "g"\nwidth 64\nfloor rect 4 4 8 8 flat 4\nwall rect 8 4 9 8 flat 3\nguard rect 4 4 8 8 side +x\n'
          'floor rect 9 4 12 8 flat 2\nstart 5 5\n')
RIDE = 'course R "r"\nwidth 64\nfloor rect 4 4 10 10 flat 4\nwall tile 6 6 flat 6\nstart 5 5\n'


def _warn_kinds(a):
    return sorted({w["kind"] for w in a.get("warnings", []) if not w["accepted"]})


def refusals_check():
    """item 31 (SPEC.md 148.58.62): nothing the builder does is undone behind the author's back, and what the build
    only warns about never refuses an edit"""
    bad = []
    # (1) the owner's case on LODE: the SIRENS' bridge and the slag gallery selected (every part touching the area)
    # and lowered by 1 and by 0.5, and raised by 1 - each ONE edit, kept, nothing refused, every selected floor's
    # height moved by exactly that, one Undo the text it was
    lode = _course("lode.bbc")
    for what, area in (("the SIRENS' bridge", (26, 17, 43, 21)), ("the slag gallery", (30, 37, 36, 41))):
        for by in (-1, -0.5, 1):
            app = _HeightApp(lode, "lode.bbc")
            app.area = area
            app.select_area(False)
            sel = list(app.sels)
            was = {ln: app.doc.statement(ln).toks for ln in sel}
            app.multi_height(by=by)
            a = app.doc.analysis()
            moved = [ln for ln in sel if was[ln][0] in ("floor", "wall", "goal")]
            wrong = [ln for ln in moved if app.doc.statement(ln).toks != E.raised_toks(was[ln], by)]
            if app.doc.text() == lode or app.banner or a["error"] or len(app.doc.undo_stack) != 1 or wrong or \
                    not moved:
                bad.append("refusals: LODE's %s by %+g: %s, banner %r, error %r, %d step(s), %d of %d floors wrong"
                           % (what, by, "changed" if app.doc.text() != lode else "NOT changed", app.banner,
                              a["error"], len(app.doc.undo_stack), len(wrong), len(moved)))
            app.doc.undo()
            if app.doc.text() != lode:
                bad.append("refusals: LODE's %s by %+g undone is not the text it was" % (what, by))
    # (2) the smart half: a floor raised past the wall that walls it off takes that wall up with it (it would be
    # sunk under every floor it touches); the wall alone lowered under its floor is KEPT, a `wall` WARNING naming
    # its cell, no error - and the compile warns too, refusing only under --strict
    app = _HeightApp(SUNK)
    app.sels = [3]
    app.multi_height(by=3)
    if app.doc.lines[2:4] != ["floor rect 4 4 10 10 flat 7", "wall rect 4 3 10 4 flat 9"] or \
            app.doc.analysis()["error"] or _warn_kinds(app.doc.analysis()) or len(app.doc.undo_stack) != 1:
        bad.append("refusals: a floor raised past its wall: lines %r, error %r, warnings %r" % (
            app.doc.lines[2:4], app.doc.analysis()["error"], _warn_kinds(app.doc.analysis())))
    app = _HeightApp(SUNK)
    app.sels = [4]
    app.multi_height(by=-3)
    a = app.doc.analysis()
    ws = [w for w in a.get("warnings", []) if w["kind"] == "wall"]
    if "wall rect 4 3 10 4 flat 3" not in app.doc.lines or a["error"] or app.banner or not ws or \
            ws[0]["cell"] != (4, 3):
        bad.append("refusals: a wall lowered under its floor: lines %r, error %r, banner %r, warnings %r" % (
            app.doc.lines[2:4], a["error"], app.banner, [w["msg"] for w in a.get("warnings", [])]))
    elif not any("warning" in m_ for m_ in app.msgs):
        bad.append("refusals: the sunk wall's warning is not named in the status line: %r" % app.msgs[-2:])
    try:
        c = B.compile_course(app.doc.text(), "s.bbc", occluders=False)
        if "wall" not in [w["kind"] for w in c.warnings]:
            bad.append("refusals: the compile of the sunk wall carries no `wall` warning: %r" % c.warnings)
    except B.CourseError as e:
        bad.append("refusals: the sunk wall is refused by the compile: %s" % str(e)[:120])
    try:
        B.compile_course(app.doc.text(), "s.bbc", occluders=False, strict=True)
        bad.append("refusals: the sunk wall compiles under --strict")
    except B.CourseError as e:
        if "is not above any floor beside it" not in str(e):
            bad.append("refusals: the sunk wall under --strict: %s" % str(e)[:120])
    # (3) a rail whose side no longer faces a drop (its wall raised over the floor): KEPT, a `guard` warning, the
    # fix "Remove this guard rail" offered and taking the warning away
    app = _HeightApp(GUARDW)
    if app.doc.analysis()["error"] or _warn_kinds(app.doc.analysis()):
        bad.append("refusals: the railed floor beside a lower wall: %r %r" % (app.doc.analysis()["error"],
                                                                          _warn_kinds(app.doc.analysis())))
    app.sels = [4]
    app.multi_height(by=2)
    a = app.doc.analysis()
    gw = [w for w in a.get("warnings", []) if w["kind"] == "guard"]
    if "wall rect 8 4 9 8 flat 5" not in app.doc.lines or a["error"] or app.banner or not gw:
        bad.append("refusals: a rail with nothing to rail: lines %r, error %r, banner %r, warnings %r" % (
            app.doc.lines[3:5], a["error"], app.banner, _warn_kinds(a)))
    else:
        fx = W.fix_for(gw[0]["msg"], gw[0]["line"], app.doc)
        if not fx or fx[0] != "Remove this guard rail":
            bad.append("refusals: no fix offered for %r" % gw[0]["msg"])
        else:
            app._edit(fx[1], app.doc)
            if any(l_.startswith("guard") for l_ in app.doc.lines) or _warn_kinds(app.doc.analysis()):
                bad.append("refusals: the guard's fix left %r" % _warn_kinds(app.doc.analysis()))
    # (4) what stands on a selected floor moves with it: a wall tile laid over it rides the raise
    app = _HeightApp(RIDE)
    app.sels = [3]
    app.multi_height(by=1)
    if "wall tile 6 6 flat 7" not in app.doc.lines or "floor rect 4 4 10 10 flat 5" not in app.doc.lines or \
            not any("1 more with them" in m_ for m_ in app.msgs):
        bad.append("refusals: the wall on a raised floor did not ride: %r, %r" % (app.doc.lines[2:4], app.msgs[-1:]))
    # (5) every ABSOLUTE height a statement writes, and none of the relative ones (bbedproj.raised_toks)
    for code, by, want in (("floor rect 1 1 4 2 ramp x 1 4 2 3.5", -0.5, "floor rect 1 1 4 2 ramp x 1 4 1.5 3"),
                           ("water rect 3 3 5 5 top 4 bed 2", -1, "water rect 3 3 5 5 top 3 bed 1"),
                           ("pit 10 10 4 radius 3 depth 16", 0.5, "pit 10 10 4.5 radius 3 depth 16"),
                           ("hump 5 5 2 along x 3", 1, "hump 5 5 3 along x 3"),
                           ("chute 2 round depth 5 way 3 3 6 way 3 9", 1, "chute 2 round depth 5 way 3 3 7 way 3 9"),
                           ("tube keep 3 3 6 6 via 3 6 body 5 4", 1, "tube keep 3 3 6 6 via 3 6 body 6 5"),
                           ("prop magnet 3 3 face down +x", 1, None), ("guard rect 1 1 2 2 height 2", 1, None),
                           ("float rect 1 1 2 2 thick 0.5", 1, None)):
        got = E.raised_toks(E.tokens(code), by)
        if (E.join_tokens(got) if got else None) != want:
            bad.append("refusals: raised_toks(%r, %g) = %r, not %r" % (code, by, got and E.join_tokens(got), want))
    # (6) what CANNOT be built - LODE's gantry raised past the hanging magnets' signed byte - is KEPT and marked: the
    # banner names the cell, its Undo takes it back
    app = _HeightApp(lode, "lode.bbc")
    app.sels = [s.line for s in app.doc.statements() if "the gantry's post" in app.doc.lines[s.line - 1]]
    app.multi_height(by=1)
    err = app.doc.analysis()["error"] or ""
    if app.doc.text() == lode or "ceiling" not in err or "(29, 32)" not in err or "Kept" not in (app.banner or ""):
        bad.append("refusals: the gantry raised past the byte: %s, error %r, banner %r" % (
            "changed" if app.doc.text() != lode else "NOT kept", err[:100], (app.banner or "")[:80]))
    app._undo_banner()
    if app.doc.text() != lode:
        bad.append("refusals: the banner's Undo did not take the gantry back")
    # (6b) a course the compile bands itself (the owner's LODE needs 290 - 296 masks at every cut; here the
    # compile's own switch on a small course): src.mbands 0, a `masks` warning, the part's O stored banded, and the
    # warning's fix writing `masks banded` - after which the course is banded by its own line and does not warn
    c = B.compile_course(SUNK.replace("flat 6", "flat 8"), "m.bbc", occluders=False, _hack={"automband": True})
    mw = [w for w in c.warnings if w["kind"] == "masks"]
    if getattr(c.src, "mbands", None) != 0 or not mw:
        bad.append("refusals: a course banded by the compile: mbands %r, warnings %r" % (
            getattr(c.src, "mbands", None), [w["kind"] for w in c.warnings]))
    else:
        d = E.Document(SUNK.replace("flat 6", "flat 8"), "m.bbc")
        fx = W.fix_for(mw[0]["msg"], None, d)
        if not fx or "masks banded" not in fx[0]:
            bad.append("refusals: no fix for the compile's banding: %r" % (fx and fx[0]))
        else:
            fx[1](d)
            c2 = B.compile_course(d.text(), "m.bbc", occluders=False)
            if "masks banded" not in d.text() or not c2.src.mbands or any(w["kind"] == "masks" for w in c2.warnings):
                bad.append("refusals: `masks banded` written: %r" % [w["kind"] for w in c2.warnings])
    # (7) the shape editor's Try it the full rules refuse is KEPT (it was undone a few seconds later)
    base = B._W3W + "wall tile 7 13 flat 17\nfloor tile 7 14 flat 16\ntube launch 7 12 7 14 speed 0 384 300\n"
    tube_ln = B._W3W.count("\n") + 3
    app = _StubApp(base)
    se = S.ShapeEditor(app, None, None, None, None)
    se.line = tube_ln
    se.draft = S.parse("tube launch 7 12 7 14 speed 0 380 300".split())
    se.try_draft()
    tried = app.doc.text()
    if not se.picture_refused("d.bbc:%d: a refusal the picture's compile made" % tube_ln, tried) or \
            app.doc.text() != tried or "speed 0 380 300" not in tried or "Kept" not in (app.banner or ""):
        bad.append("refusals: a shape's Try it the picture refused was undone (banner %r)" % app.banner)
    return bad


def telemove_check():
    """SPEC.md 148.58.93: moving a teleport moves its pads and leaves its exit, unless the moved block holds the
    floor under the exit; a whole-course shift still moves both -> [problems]"""
    bad = []
    text = ("course t\nfloor rect 4 4 12 8 flat 4\nfloor rect 20 4 26 8 flat 4\n"
            "teleport keep 5 5 to 22 6 out +x\n")
    d = E.Document(text, "t.bbc")
    tl = next(s_.line for s_ in d.statements() if s_.kind == "teleport")
    fl = [s_.line for s_ in d.statements() if s_.kind == "floor"]
    if d.moved_code(tl, 1, 0) != "teleport keep 6 5 to 22 6 out +x":
        bad.append("telemove: a drag moved the exit: %s" % d.moved_code(tl, 1, 0))
    if d.block_codes([fl[0], tl], 1, 0).get(tl) != "teleport keep 6 5 to 22 6 out +x":
        bad.append("telemove: a block without the exit's floor moved the exit")
    if d.block_codes([fl[0], fl[1], tl], 1, 0).get(tl) != "teleport keep 6 5 to 23 6 out +x":
        bad.append("telemove: a block holding the exit's floor left the exit behind")
    held = E.part_slots                         # (red: part_slots as coord_slots - the exit moves with the pads)
    try:
        E.part_slots = E.coord_slots
        if d.block_codes([fl[0], tl], 1, 0).get(tl) == "teleport keep 6 5 to 22 6 out +x":
            bad.append("telemove: the red arm (exit slots kept) still leaves the exit - the check is blind")
    finally:
        E.part_slots = held
    d.shift_course(2, 0)
    if "teleport keep 7 5 to 24 6 out +x" not in d.text():
        bad.append("telemove: a whole-course shift left the teleport's exit behind")
    return bad


def copymove_check():
    """item 30 (SPEC.md 148.58.57): the whole course moved over (every kind of world cell, the picture the same),
    an addition past the grid's edge moving it in the same undo step or refused when there is no room, several
    parts moved as one, Copy leaving the course's own statements, Paste one cell over and renamed branches
    -> [problems]"""
    bad = []
    first = _course("first.bbc")
    # (1) every kind of world cell shifts, and the course compiles the same but for its position: a stop's span
    # and an accept's cell (world_slots' own), water's ripple cell, a wind region (coord_slots'), the origin
    cases = [("first + stop over", first + "stop down over 11 4 13 6\n", (2, 4)),
             ("flag + accept", FLAG % ("", "accept hidden 6 5\n"), (4, 0)),
             ("water.bbc", _course("water.bbc"), (2, 4)),
             ("wind.bbc", _course("wind.bbc"), (0, 2))]
    for name, text, (dx, dy) in cases:
        d = E.Document(text, "s.bbc")
        d.shift_course(dx, dy)
        try:
            diff = E.shift_same(B.compile_course(text, "s.bbc"), B.compile_course(d.text(), "s.bbc"), dx, dy)
        except B.CourseError as e:
            bad.append("copymove: %s shifted (%d, %d) is refused: %s" % (name, dx, dy, str(e)[:120]))
            continue
        if diff:
            bad.append("copymove: %s shifted (%d, %d) differs in %s" % (name, dx, dy, ", ".join(diff)))
        d.undo()
        if d.text() != text:
            bad.append("copymove: one Undo does not take %s's shift back" % name)
    # ...red: a kind of cell left where it was - the stop's span, the accept's cell - and the compile differs
    held = E.world_slots
    try:
        E.world_slots = E.coord_slots
        for name, text, (dx, dy) in cases[:2]:
            d = E.Document(text, "s.bbc")
            d.shift_course(dx, dy)
            if not E.shift_same(B.compile_course(text, "s.bbc"), B.compile_course(d.text(), "s.bbc"), dx, dy):
                bad.append("copymove: %s with its own cells left unshifted compiles the same (the proof is blind)"
                           % name)
    finally:
        E.world_slots = held
    # ...red: an ODD shift swaps the floor's checker (by cell parity), so shift_needed asks an even one
    d = E.Document(first, "s.bbc")
    d.shift_course(1, 0)
    if not E.shift_same(B.compile_course(first, "s.bbc"), B.compile_course(d.text(), "s.bbc"), 1, 0):
        bad.append("copymove: an odd shift compiles the same - the parity rule is not needed?")
    # (2) an addition past the grid's edge: the whole course moved over in the same undo step, and the
    # course without the addition is the same course
    app = _CopyApp(first)
    app._edit(app.doc.insert, "floor rect 1 4 3 7 flat 4", label="add a floor")
    sh = getattr(app.doc, "last_shift", None)
    if sh != (2, 0) or len(app.doc.undo_stack) != 1 or app.doc.analysis()["error"]:
        bad.append("copymove: a floor at x 1 moved the course by %r in %d step(s) (%s)" % (
            sh, len(app.doc.undo_stack), app.doc.analysis()["error"]))
    elif "moved the whole course 2 cells right" not in getattr(app, "edit_note", ""):
        bad.append("copymove: the shift is not said: %r" % getattr(app, "edit_note", None))
    else:
        rest = [ln for ln in app.doc.lines if ln.strip() != "floor rect 3 4 5 7 flat 4"]
        diff = E.shift_same(B.compile_course(first, "s.bbc"), B.compile_course("\n".join(rest) + "\n", "s.bbc"), 2, 0)
        if diff:
            bad.append("copymove: the course moved over for an addition differs in %s" % ", ".join(diff))
        app.doc.undo()
        if app.doc.text() != first:
            bad.append("copymove: one Undo does not take the addition AND the shift back")
    # ...and no room: a course from 3 to 252 already, a floor at x 2 refused in plain words, nothing changed
    wide = ('course WIDE "Wide"\nwidth 64\nball rubber\nfloor rect 3 3 6 6 flat 4\nfloor rect 250 250 253 253 '
            'flat 4\nstart 4 4\n')
    app = _CopyApp(wide)
    app._edit(app.doc.insert, "floor tile 2 4 flat 4", label="add")
    if app.doc.text() == wide or not app.banner or "no room" not in app.banner or "Kept" not in app.banner:
        bad.append("copymove: an addition with no room to move the course (kept, marked): %r, banner %r" % (
            app.doc.text() != wide, app.banner))
    # (3) several parts moved together: one checked edit, one undo, the moved set still selected
    app = _CopyApp(first)
    lines = [s.line for s in app.doc.statements() if " ".join(s.toks) in ("clock 3 6", "clock 11 4", "hole tile 12 5")]
    for ln in lines:
        app.select(ln, add=True)
    app.move_multi(1, 0)
    got = _norm(app.doc)
    if not {"clock 4 6", "clock 12 4", "hole tile 13 5"} <= set(got) or len(app.doc.undo_stack) != 1:
        bad.append("copymove: three parts moved (1, 0) leave %r in %d step(s)" % (
            [g for g in got if g.startswith(("clock", "hole"))], len(app.doc.undo_stack)))
    elif sorted(" ".join(app.doc.statement(ln).toks) for ln in app.sels) != ["clock 12 4", "clock 4 6",
                                                                             "hole tile 13 5"]:
        bad.append("copymove: after the move the selection is %r" % app.sels)
    app.doc.undo()
    lines = [s.line for s in app.doc.statements() if " ".join(s.toks) in ("clock 3 6", "clock 11 4")]
    app.sels, app.sel = list(lines), lines[-1]
    app.move_multi(0, -3)                           # a clock onto the back wall, the other into the void
    if app.doc.text() == first or "Kept" not in (app.banner or ""):
        bad.append("copymove: a refused move of several was not KEPT with the banner (SPEC.md 148.58.62)")
    app._undo_banner()
    if app.doc.text() != first:
        bad.append("copymove: the banner's Undo did not take the refused move back")
    # ...a floor moved with others carries what stands on it and is laid over what it lands on
    app = _CopyApp(first)
    for code in ("floor rect 3 4 7 7 flat 4", "wall rect 3 3 7 4 flat 6"):
        app.select(next(s.line for s in app.doc.statements() if " ".join(s.toks) == code), add=True)
    app.move_multi(0, 1)
    got = _norm(app.doc)
    if "start 4 6" not in got or "clock 3 7" not in got or "floor rect 3 5 7 8 flat 4" not in got:
        bad.append("copymove: a floor moved with its wall leaves the start and clock behind: %r" % got[4:12])
    # (4) copy: settings and the start left out, said; paste one cell over (never exactly on a copy), renamed
    # branches, one undo step, the pasted set selected
    app = _CopyApp(first)
    for s in app.doc.statements():
        if s.kind in ("course", "start", "width") or " ".join(s.toks) in ("floor rect 3 4 7 7 flat 4", "clock 3 6"):
            app.select(s.line, add=True)
    codes = app.copy_sel()
    if sorted(codes or []) != ["clock 3 6", "floor rect 3 4 7 7 flat 4"] or \
            "left out" not in app.msgs[-1] or "`start`" not in app.msgs[-1]:
        bad.append("copymove: Copy took %r and said %r" % (codes, app.msgs[-1:]))
    have = set(_norm(app.doc))
    pcodes, off, _n = app.doc.paste_plan(app.clip)
    if off != (1, 1) or set(pcodes) & have:
        bad.append("copymove: a paste lands %r over, on %r" % (off, set(pcodes) & have))
    on_top, _o, _n = app.doc.paste_plan(app.clip, at=(3, 4))     # ...red: at the originals' own corner
    if not set(on_top) & have:
        bad.append("copymove: a paste at the originals' corner is not seen to lie on them (the check is blind)")
    app.paste(app.clip, at=None)
    got = _norm(app.doc)
    if not {"floor rect 4 5 8 8 flat 4", "clock 4 7"} <= set(got) or len(app.doc.undo_stack) != 1:
        bad.append("copymove: the paste wrote %r in %d step(s)" % (got[-6:], len(app.doc.undo_stack)))
    elif sorted(" ".join(app.doc.statement(ln).toks) for ln in app.sels) != ["clock 4 7", "floor rect 4 5 8 8 flat 4"]:
        bad.append("copymove: the pasted set is not what is selected: %r" % app.sels)
    app.paste(app.clip, at=None)                    # again: one more over, not on the first paste
    if "floor rect 5 6 9 9 flat 4" not in _norm(app.doc):
        bad.append("copymove: a second paste does not go one more over: %r" % _norm(app.doc)[-6:])
    # ...text from another course: its singletons left out, a branch renamed when this course has it
    app = _CopyApp(first + "way 11 5 branch B\n")
    codes, _o, notes = app.doc.paste_plan('course OTHER "x"\nwidth 64\nmusic fairway\nstart 4 5\nway 12 5 branch B\n')
    if codes != ["way 13 6 branch B2"] or not any("B2" in n for n in notes) or not any("`start`" in n for n in notes):
        bad.append("copymove: another course's text pastes as %r (%r)" % (codes, notes))
    if app.doc.paste_plan("course X \"y\"\nwidth 64\n")[0]:
        bad.append("copymove: a paste of settings alone pasted something")
    return bad


def diag_check():
    """item 29 (SPEC.md 148.58.53): the diagonal parts from the palette, a piece edited, a box, an Iso click
    -> [problems]"""
    bad = []
    grp = dict(W.PALETTE).get("Diagonals and corners", [])
    names = [it[0] for it in grp]
    for nm in ("Half tile", "Quarter tile", "Cut a corner", "Diagonal strip", "Box"):
        if nm not in names or not W.DIAG_CHOICES.get(nm):
            bad.append("diagonals: the palette has no %s with its choices" % nm)
    app = _DiagApp(DIAG)
    app.add_diagonal("Half tile", "half left", (5, 5, 6, 6))
    code = "floor half left rect 5 5 7 7 flat 4"
    st = next((s_ for s_ in app.doc.statements() if s_.code == code), None)
    a = app.doc.analysis()
    if st is None or a["error"]:
        bad.append("diagonals: Half tile wrote %r (%s), not %r" % (
            [s_.code for s_ in app.doc.statements() if "half" in s_.toks], a["error"], code))
        return bad
    if app.sel != st.line:
        bad.append("diagonals: Half tile left line %s selected, not its own %d" % (app.sel, st.line))
    for c in ((5, 5), (6, 6)):
        ps = a["cells"][c].get("pieces") or []
        if [p["poly"] for p in ps] != [E.PIECE_POLY[(B.KIND_TB, 0)]]:
            bad.append("diagonals: the half-left cell %r lays %r" % (c, [p["poly"] for p in ps]))
    app.doc.undo()
    if app.doc.text() != DIAG:
        bad.append("diagonals: one Undo does not take the half tile back")
    app.add_diagonal("Half tile", "half right", (14, 6, 14, 6))      # an empty cell beside the floor
    if "floor half right tile 14 6 flat 4" not in app.doc.text() or app.doc.analysis()["error"]:
        bad.append("diagonals: Half tile on an empty cell: %r" % [s_.code for s_ in app.doc.statements()
                                                                  if "half" in s_.toks])
    app.doc.undo()
    # the Piece row on the statement: quarter n, whole, half left again
    app = _DiagApp(DIAG)
    app.add_diagonal("Half tile", "half left", (5, 5, 6, 6))
    o = OPT.OPTIONS[("floor", None)][0]
    for val, want in (("quarter n", [E.PIECE_POLY[(B.KIND_Q, 0)]]), ("", None),
                      ("half left", [E.PIECE_POLY[(B.KIND_TB, 0)]])):
        st = app.doc.statement(app.sel)
        app._edit(app.doc.set_tokens, st.line, OPT.apply(st.toks, o, val), label="piece")
        a = app.doc.analysis()
        d = a["cells"].get((5, 5))
        got = [p["poly"] for p in d.get("pieces") or []] or None if d else "void"
        if a["error"] or got != want or OPT.value(app.doc.statement(app.sel).toks, o) != (val or None):
            bad.append("diagonals: the Piece row set to %r: %r lays %r (%s)" % (
                val, app.doc.statement(app.sel).code, got, a["error"]))
    # a box
    app = _DiagApp(DIAG)
    app.add_diagonal("Box", "floor", (5, 5, 7, 7))
    if "floor box -2 2 11 15 flat 4" not in app.doc.text() or app.doc.analysis()["error"]:
        bad.append("diagonals: Box wrote %r (%s)" % ([s_.code for s_ in app.doc.statements() if "box" in s_.toks],
                                                    app.doc.analysis()["error"]))
    # Cut a corner from the palette
    app = _DiagApp(DIAG)
    app.add_diagonal("Cut a corner", "se", (10, 7, 12, 8))
    if not any("half" in s_.toks for s_ in app.doc.statements()) or app.doc.analysis()["error"]:
        bad.append("diagonals: Cut a corner from the palette halved nothing (%s)" % app.doc.analysis()["error"])
    # an Iso click picks the piece the pixel shows
    held, B.BLK_MAX = B.BLK_MAX, 1 << 30
    try:
        c = B.compile_course(DIAG_ISO, "d.bbc", occluders=False)
    finally:
        B.BLK_MAX = held
    ob = B.owners_canvas(c)
    a = E.analyse(DIAG_ISO, "d.bbc")
    meta = {"x0": c.x0, "y0": c.y0}
    lines = {s_.toks[1] + s_.toks[2]: s_.line for s_ in E.Document(DIAG_ISO).statements()
             if len(s_.toks) > 3 and s_.toks[1] in ("half", "quarter")}
    for cell, test in (((6, 5), lambda x, y, cx, cy: lines["halfleft"] if x < cx else lines["halfright"]),
                       ((8, 5), lambda x, y, cx, cy: lines["halfup"] if y < cy else lines["halfdown"])):
        own = 256 * cell[0] + cell[1]
        cx = 16 * (cell[0] - cell[1]) + c.x0
        tops = [(x, y) for y, row in enumerate(ob) for x, o_ in enumerate(row) if o_ == own]
        cy = (min(y for _x, y in tops) + max(y for _x, y in tops) + 1) / 2.0
        miss = [(x, y) for x, y in tops if (E.at_cell(a, cell, W.iso_frac(a, cell, x, y, meta)) or [None])[0]
                != test(x, y, cx, cy)]
        if not tops or miss:
            bad.append("diagonals: an Iso click in the %s cell %r picked the wrong piece at %d of %d pixels %r" % (
                "TB" if cell == (6, 5) else "LR", cell, len(miss), len(tops), miss[:3]))
    q = [(x, y) for y, row in enumerate(ob) for x, o_ in enumerate(row) if o_ == 256 * 6 + 7]
    got = {(E.at_cell(a, (6, 7), W.iso_frac(a, (6, 7), x, y, meta)) or [None])[0] for x, y in q}
    if not {lines["quartern"], lines["quartere"]} <= got:
        bad.append("diagonals: Iso clicks in the quartered cell pick only %r" % sorted(got))
    return bad


def stranded_check():
    """item 18 (SPEC.md 148.58.38)"""
    bad = []
    base = B._W3W
    land = "wall tile 7 13 flat 17\nfloor tile 7 14 flat 16\ntube launch 7 12 7 14 speed 0 384 300\n"
    flt = "float rect 30 30 32 31 thick 0.5\n"
    two = base + land + flt                         # MILL's deadlock: a float on deleted ground, and a launch
    nl = base.count("\n")                           # tube landing off a floor, both already there
    tube_ln, float_ln = nl + 3, nl + 4
    if "floats nothing" not in (E.analyse(two, "d.bbc")["error"] or ""):
        bad.append("stranded: the cheap check does not see the float that floats nothing")
    # (1) the shape editor's Try it on the tube, its picture killed by the next edit; then the float deleted;
    # the picture of THAT text refuses on the tube's landing - which must not undo the delete
    app = _StubApp(two)
    app.pic_err = (two, _full_error(two))
    se = S.ShapeEditor(app, None, None, None, None)
    se.line = tube_ln
    se.draft = S.parse("tube launch 7 12 7 14 speed 0 380 300".split())
    se.try_draft()
    app.sel = float_ln
    app.delete()
    if flt.strip() in app.doc.lines:
        bad.append("stranded: deleting the stranded float was refused: %s" % app.banner)
    err = _full_error(app.doc.text())
    se.picture_refused(err, app.doc.text())
    if flt.strip() in app.doc.lines:
        bad.append("stranded: the tube's landing (%s) undid the float's delete" % (err or "")[:80])
    # (2) the tube deleted while the float floats nothing: kept
    app = _StubApp(two)
    app.sel = tube_ln
    app.delete()
    if any(l_.startswith("tube launch") for l_ in app.doc.lines):
        bad.append("stranded: deleting the tube was refused by the float: %s" % app.banner)
    # (3) an unrelated edit that renumbers the float's line: kept (the error is the same error)
    app = _StubApp(two)
    fc = min(c for c, d_ in app.doc.analysis()["cells"].items() if d_["kind"] == "floor")
    paint = "surface sand tile %d %d" % fc
    app._edit(app.doc.insert, paint, after=nl)
    if paint not in app.doc.lines:
        bad.append("stranded: an edit above the float was refused: %s" % app.banner)
    # (4) a NEW error is KEPT and marked (SPEC.md 148.58.62), never undone: a statement the parser refuses, the
    # banner saying so, its Undo taking it back
    app = _StubApp(two)
    app._edit(app.doc.insert, "floor rect 1 1", after=nl)
    if "floor rect 1 1" not in app.doc.lines or "Kept" not in (app.banner or ""):
        bad.append("stranded: an edit adding a new error was undone (banner %r)" % app.banner)
    app._undo_banner()
    if app.doc.text() != two:
        bad.append("stranded: the banner's Undo did not take the new error's edit back")
    # (5) a floor deleted takes its float and its paint (one undo step); undone, all three are back
    own = "floor rect 30 30 32 32 flat 4\nfloat rect 30 30 32 32 thick 0.5\nsurface sand rect 30 30 32 32\n"
    app = _StubApp(base + own)
    if app.doc.analysis()["error"]:
        bad.append("stranded: the floor with its float refused: %s" % app.doc.analysis()["error"])
    n0 = len(app.doc.undo_stack)
    app.sel = nl + 1
    app.delete()
    left = [l_ for l_ in app.doc.lines if "30 30 32" in l_]
    if left or app.doc.analysis()["error"] or len(app.doc.undo_stack) != n0 + 1:
        bad.append("stranded: a floor deleted left %r (%s), %d undo steps" % (
            left, app.doc.analysis()["error"], len(app.doc.undo_stack) - n0))
    app.doc.undo()
    if app.doc.text() != base + own:
        bad.append("stranded: the floor's delete undone is not the text it was")
    # (6) a moved floor's paint inside it rides: paint_in finds the sub-rect paint, not the paint outside
    d = E.Document(base + own + "surface ice tile 31 31\nsurface ice tile 40 40\n")
    if [d.statement(l_).code for l_ in d.paint_in((30, 30, 32, 32))] != [
            "float rect 30 30 32 32 thick 0.5", "surface sand rect 30 30 32 32", "surface ice tile 31 31"]:
        bad.append("stranded: paint_in %r" % [d.statement(l_).code for l_ in d.paint_in((30, 30, 32, 32))])
    # (7) the error row's fix: FIXES offers "Remove this overhang" and it clears the refusal
    app = _StubApp(base + flt)
    e0 = app.doc.analysis()["error"]
    fx = W.fix_for(e0, app.doc.analysis()["error_line"], app.doc)
    if not fx or "Remove" not in fx[0]:
        bad.append("stranded: no fix offered for %r" % e0)
    else:
        app._edit(fx[1], app.doc)
        if app.doc.analysis()["error"] or flt.strip() in app.doc.lines:
            bad.append("stranded: the fix left %s" % app.doc.analysis()["error"])
    if W.explain(e0) == e0 or "deleted" not in W.explain(e0):
        bad.append("stranded: the float's refusal is not explained")
    # (8) the Source tab's Apply: one undo step, never undone even when it adds an error
    app = _StubApp(base)
    t2 = base.replace("start ", "#start ", 1) if "start " in base else base + "way 60 60\n"
    app._edit(app.doc.set_text, t2, label="edit the source", _allow=True)
    if app.doc.text() != t2 or len(app.doc.undo_stack) != 1:
        bad.append("source apply: %d undo steps, text %s" % (len(app.doc.undo_stack),
                                                             "as typed" if app.doc.text() == t2 else "changed"))
    return bad


# item 19 (SPEC.md 148.58.41): the owner's case on _W3W - a wall 4 units over the floor OUT is on, so the palette's
# `height 3` mouth (its sill 24 px up, 9 px tall) does not fit its face; the compiler names the most that does
MOUTH = B._W3W + "wall tile 7 13 flat 20\nfloor rect 6 14 9 17 flat 16\n"


class _Var(object):
    def __init__(self, v):
        self.v = v

    def get(self):
        return self.v


class _PaletteApp(_StubApp):
    """add_part's own helpers, no Tk"""
    add_part, _fit_mouth, _add_traced = W.App.add_part, W.App._fit_mouth, W.App._add_traced
    _target, _heights, _flat_heights, _lowest_beside = (W.App._target, W.App._heights, W.App._flat_heights,
                                                        W.App._lowest_beside)
    _is_path_part = staticmethod(W.App._is_path_part)
    GROUND, PAINT, ON_GROUND = W.App.GROUND, W.App.PAINT, W.App.ON_GROUND

    def __init__(self, text):
        _StubApp.__init__(self, text)
        self.part, self.path_pick, self.area, self.height, self.shapes = None, [], None, _Var("4"), None

    def _show_shape(self, ln):
        self.sel = ln


class _SetVar(_Var):
    def set(self, v):
        self.v = v


class _RouteApp(_StubApp):
    """the route's branch picker and Ctrl-click (SPEC.md 148.58.43), no Tk"""
    _ways, _br_shown, _br_target, _branches, route_add, _route_ctrl, route_fork = (
        W.App._ways, W.App._br_shown, W.App._br_target, W.App._branches, W.App.route_add, W.App._route_ctrl,
        W.App.route_fork)
    root = None

    def __init__(self, text, br):
        _StubApp.__init__(self, text)
        self.route_branch, self.show_route, self.view = _SetVar(br), _Var(True), _Var("plan")


def route_check():
    """item 20 (SPEC.md 148.58.43): a branch chosen shows and takes only its points; Ctrl-click lays a point in
    it, after the selected one of its own; with All branches and nothing selected Ctrl-click still selects"""
    bad = []
    base = ("course RT \"Route\"\nwidth 64\nfloor rect 0 0 12 4 flat 2\nstart 1 1\nclock 0 0\nclock 11 3\n"
            "way 2 1\nway 9 1\nway 3 2 branch B\nway 8 2 branch B\n")
    a = _RouteApp(base, "B")
    if [w[3] for w in a._ways() if a._br_shown(w[3])] != ["B", "B"]:
        bad.append("route: branch B chosen does not show only B's points")
    if a._br_shown(None):
        bad.append("route: branch B chosen still shows the main route")
    if not a._route_ctrl():
        bad.append("route: with a branch chosen Ctrl-click does not lay a route point")
    a.route_add((5, 2))
    ws = a._ways()
    if ws[-1][1:] != (5, 2, "B"):
        bad.append("route: Ctrl-click in branch B laid %r, not 'way 5 2 branch B' after B's last" % (ws[-1],))
    a.sel = ws[2][0]                    # B's first point selected: the next goes right after it
    a.route_add((4, 3))
    bw = [w[1:3] for w in a._ways() if w[3] == "B"]
    if bw != [(3, 2), (4, 3), (8, 2), (5, 2)]:
        bad.append("route: a point Ctrl-clicked with B's first selected is not after it: %r" % bw)
    m = _RouteApp(base, W.MAIN_ROUTE)
    m.route_add((6, 1))
    if [w[1:] for w in m._ways() if w[3] is None] != [(2, 1, None), (9, 1, None), (6, 1, None)]:
        bad.append("route: Main route chosen, Ctrl-click did not join the main route")
    al = _RouteApp(base, W.ALL_BRANCHES)
    if al._route_ctrl():
        bad.append("route: All branches with nothing selected took Ctrl-click from the selection")
    al.sel = al._ways()[3][0]
    if not al._route_ctrl() or al._br_target() != "B":
        bad.append("route: All branches with B's point selected does not lay into B")
    if True:
        f = _RouteApp(base, W.ALL_BRANCHES)
        f.route_fork(f._ways()[1][0], "gl")    # main point (9, 1): a branch GL forking exactly there
        g = [w[1:] for w in f._ways() if w[3] == "GL"]
        if g != [(9, 1, "GL")] or f.route_branch.v != "GL":
            bad.append("route: Branch from here on main (9, 1) gave %r, picker %r" % (g, f.route_branch.v))
        f.route_add((10, 2))
        if [w[1:3] for w in f._ways() if w[3] == "GL"] != [(9, 1), (10, 2)]:
            bad.append("route: the forked branch's next Ctrl-click does not follow its fork point")
    return bad


def course_tab_check():
    """item 26: the Course tab's Apply writes every field typed, though each edit refills the tab from the course
    (the medals vanished once `limit` was written first) -> [problems]"""
    bad = []

    class _C(_StubApp):
        _apply_course, _fill_course = W.App._apply_course, W.App._fill_course
        _fill_course_now, _cv_mark = W.App._fill_course_now, W.App._cv_mark      # (SPEC.md 148.58.55)

        def __init__(self, text):
            _StubApp.__init__(self, text)
            self.cv_dirty = self.cv_filling = False
            for k in ("cv_title", "cv_name", "cv_width", "cv_ball", "cv_music", "cv_pal", "cv_ground", "cv_gstyle",
                      "cv_target", "cv_limit", "cv_gold", "cv_silver", "cv_cstrict", "cv_mbanded", "cv_lock", "cv_over",
                      "cv_overc"):
                setattr(self, k, _SetVar(""))
            self.cv_stops = {e: _SetVar("") for e in B.STOP_EDGES}
            self._fill_course()
            self.doc.listeners.append(lambda *a: self._fill_course())   # (the window's _changed refills the tab)
    base = "course CT \"Course tab\"\nwidth 64\nfloor rect 0 0 4 4 flat 2\nstart 1 1\n"
    a = _C(base)
    a.cv_limit.set("120")
    a.cv_gold.set("70")
    a.cv_silver.set("90")
    a._apply_course()
    got = [l for l in a.doc.text().split("\n") if l.startswith(("limit", "medals"))]
    if sorted(got) != ["limit 120", "medals 70 90"]:
        bad.append("item 26: the Course tab's limit 120, medals 70 90 applied as %r" % got)
    # SPEC.md 148.45.5: the camera's flags - the four stop ticks one `stop` statement, read back; none, taken out
    a.cv_stops["down"].set(True)
    a.cv_stops["left"].set(True)
    a.cv_lock.set(True)
    a._apply_course()
    got = [l for l in a.doc.text().split("\n") if l.startswith(("stop", "lock"))]
    if sorted(got) != ["lock across", "stop down left"]:
        bad.append("item 26: the Course tab's lock and stops down, left applied as %r" % got)
    b = _C(base + "stop up right\n")
    if [e for e in B.STOP_EDGES if b.cv_stops[e].get()] != ["up", "right"] or b.cv_lock.get() or b.cv_over.get():
        bad.append("item 26: the Course tab does not read `stop up right`")
    # SPEC.md 148.45.6: the span - `over` alone, then two cells - written after the edges and read back
    a.cv_lock.set(False)
    a.cv_stops["left"].set(False)
    a.cv_over.set(True)
    a._apply_course()
    got = [l for l in a.doc.text().split("\n") if l.startswith("stop")]
    a.cv_overc.set("24 52 24 46")
    a._apply_course()
    got += [l for l in a.doc.text().split("\n") if l.startswith("stop")]
    if got != ["stop down over", "stop down over 24 52 24 46"]:
        bad.append("item 26: the Course tab's span (over, then two cells) applied as %r" % got)
    b = _C(base + "stop down up over 3 4 5 6\n")
    if [e for e in B.STOP_EDGES if b.cv_stops[e].get()] != ["down", "up"] or not b.cv_over.get() or \
            b.cv_overc.get() != "3 4 5 6":
        bad.append("item 26: the Course tab does not read `stop down up over 3 4 5 6`")
    a.cv_over.set(False)
    a.cv_overc.set("")
    for e in B.STOP_EDGES:
        a.cv_stops[e].set(False)
    a.cv_lock.set(False)
    a._apply_course()
    if any(l.startswith(("stop", "lock")) for l in a.doc.text().split("\n")):
        bad.append("item 26: the Course tab's stops cleared leave %r" % a.doc.text()[-80:])
    bad += _ground_case(_C, base)
    return bad


def _ground_case(_C, base):
    """SPEC.md 148.58.96: the Course tab's Background - one checked edit writes `palette 0 dim ground 9`, the
    compile's byte carries the ground (09h), the picture's colour 0 is light blue, the tab reads it back, one undo
    takes it out; a Background on the default palette is palette 1's. Red arm, run every time: palette_code
    stubbed to drop the ground must fail the same read"""
    import bbedjob as J
    bad = []

    def run(code_fn):
        held, W.palette_code = W.palette_code, code_fn
        try:
            a = _C(base)
            a.cv_pal.set("0 dim")
            a.cv_ground.set(W.GROUND_CHOICES[1 + 9])
            a._edit(a._apply_course)
            got = [l for l in a.doc.text().split("\n") if l.startswith("palette")]
            src = B.parse(a.doc.text(), "d.bbc")        # (the statement's byte, as the compile takes it)
            back = (a.cv_pal.get(), a.cv_ground.get())
            a.undo()
            return got, src.palette and src.palette[0], J.palette(src)[0], back, a.doc.text()
        finally:
            W.palette_code = held
    got, pal, c0, back, after = run(W.palette_code)
    if got != ["palette 0 dim ground 9"] or pal != 0x09 or c0 != (85, 85, 255) or back != ("0 dim", "9 light blue"):
        bad.append("148.58.96: the Background 9 on palette 0 dim wrote %r, byte %r, colour 0 %r, read back %r" % (
            got, pal, c0, back))
    if after != base:
        bad.append("148.58.96: one undo after the Background left %r" % after)
    if W.palette_code("(default)", W.GROUND_CHOICES[2]) != "palette 1 ground 1" or \
            W.palette_code("2", W.GROUND_CHOICES[0]) != "palette 2" or W.palette_code("(default)", "") is not None:
        bad.append("148.58.96: palette_code on the default palette or the default Background is wrong")
    red = run(lambda p, g: "palette %s" % p)
    if red[0] == got or red[1] == pal:
        bad.append("148.58.96: the red arm (the ground dropped) still reads as written - the check is blind")
    return bad


def stats_check():
    """26. COURSE STATS (SPEC.md 148.58.51): the check job's stats for FIRST (one part, nothing past a bound) and
    DOWN (1,280 px and SHEETS) - each figure the compile's own, the floppy's bytes os88pkg's LZB of the part"""
    import io
    import contextlib
    import json
    import os88pkg
    bad = []
    got = {}
    for nm in ("first", "down"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = J.check(os.path.join(ROOT, "apps", "bonanza", "courses", nm + ".bbc"), False)
        res = json.loads(out.getvalue().strip().splitlines()[-1])
        st = res.get("stats")
        if rc or not st:
            bad.append("item 27: %s's check gave rc %d and no stats: %s" % (nm, rc, str(res)[:150]))
            continue
        got[nm] = st
    if len(got) < 2:
        return bad
    rows = {r["key"]: r for r in got["first"]["rows"]}
    c = B.compile_course(os.path.join(ROOT, "apps", "bonanza", "courses", "first.bbc"))
    B.attach_song(c, B._music()[1][B.course_song(c)])
    with contextlib.redirect_stdout(io.StringIO()):
        lzb = os88pkg.compress_part(0, bytes(c.stored), "lzb", deep=True)[1]   # (--part-deep: the shipped parse)
    want = {"records": (len(c.model["recs"]), None), "masks": (len(c.masks), 256), "blocks": (len(c.blocks), 1024),
            "picture": (len(c.cga), B.PARTMAX), "disk": (lzb, None), "width": (512, 1280)}
    for k, (n, mx) in want.items():
        if k not in rows or (rows[k]["n"], rows[k]["max"]) != (n, mx):
            bad.append("item 27: FIRST's %s row is %r, not %r" % (k, rows.get(k) and (rows[k]["n"], rows[k]["max"]),
                                                                   (n, mx)))
    if "world" in rows or "sheet0" in rows or "time" not in rows or "limit 15 s" not in rows["time"]["text"]:
        bad.append("item 27: FIRST's parts or time rows: %r" % sorted(rows))
    for nm, keys in (("first", []), ("down", ["wide", "sheets"])):
        ab = [a["key"] for a in got[nm]["above"]]
        if ab != keys or any("148." not in a["spec"] for a in got[nm]["above"]):
            bad.append("item 27: %s goes past %r, not %r" % (nm.upper(), ab, keys))
    dr = {r["key"]: r for r in got["down"]["rows"]}
    if not {"sheet0", "sheet1", "world"} <= set(dr) or "picture" in dr or dr["width"]["state"] != "near" \
            or "Sheets" not in got["down"]["summary"]:
        bad.append("item 27: DOWN's rows %r, width %r, summary %r" % (sorted(dr), dr.get("width"),
                                                                      got["down"]["summary"]))
    return bad


def _kit_fit(c_pic, kd, kit, dy):
    """item 28: of the overlay's kit blocks (0 left out) inside the picture, how many have the kit piece's bytes at
    the picture's own pixels when the map is placed DY lines down -> (matched, counted)"""
    from bonanza_assets import cga_bytes
    ok = n = 0
    nb = len(kd["use"]["B"])
    for i, j in enumerate(kd["map"]):
        if 0 < j < nb:
            bx, by = i % kd["cols"], i // kd["cols"]
            y0 = 8 * by - dy
            if y0 < 0 or y0 + 8 > c_pic.lines:
                continue
            n += 1
            ok += b"".join(cga_bytes(c_pic.pic[y][8 * bx:8 * bx + 8]) for y in range(y0, y0 + 8)) == \
                kit[kd["use"]["B"][j]]
    return ok, n


def kit_view_check():
    """28. KIT VISIBILITY (SPEC.md 148.58.52) on MILL: the overlay's B and F (bbedjob.kit_overlay, a compile at the
    kit's alignment) and its K (kit_masks on the occluder compile) are the shipped compile's c.kit_use; its block
    map, placed its `dy` lines up, puts each kit piece over the picture pixels that ARE that piece; occ.json is moved
    into the picture's lines; the Kit tab's job (kit_lib) counts MILL as using exactly c.kit_use, its staleness
    follows from its own counts; the summary line and the tint read the same figures. Red arms: a stubbed kit_use
    makes the overlay's data differ; the map placed 4 lines off (another alignment) misses the pieces; the play-only picture IS at the kit's
    alignment since SPEC.md 148.58.68, so its dy is 0"""
    import copy
    import io
    import contextlib
    import json
    import bbedkit as K
    bad = []
    p = os.path.join(ROOT, "apps", "bonanza", "courses", "mill.bbc")
    with open(p, encoding="ascii", newline="") as f:
        text = f.read()
    name = "mill.bbc"
    kit = B.kit_load()
    held = B.BLK_MAX
    B.BLK_MAX = 1 << 30                             # (as the picture job)
    try:
        c_pic = B.compile_course(text, name, occluders=False)
        kd = J.kit_overlay(c_pic, text, name)
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "m.bbc")
            with open(src, "w", encoding="ascii", newline="") as f:
                f.write(text)
            with contextlib.redirect_stdout(io.StringIO()):
                J.occluders(src, td, name, pic_y0=c_pic.y0)
            with open(os.path.join(td, "occ.json")) as f:
                od = json.load(f)
        c = B.compile_course(text, name)            # (the shipped compile: the occluder job's, from the cache)
    finally:
        B.BLK_MAX = held
    if not kd.get("play") or kd["use"] != {"B": c.kit_use["B"], "F": c.kit_use["F"]} or od.get("kit") is None \
            or od["kit"]["use"] != c.kit_use["K"]:
        return ["item 28: MILL's overlay names B %r, F %r, K %r for the compile's %r" % (
            kd.get("use", {}).get("B", [])[:5], kd.get("use", {}).get("F"), (od.get("kit") or {}).get("use", [])[:5],
            {t: v[:5] for t, v in c.kit_use.items()})]
    for t, n in (("B", len(c.blocks)), ("F", len(c.ftabs))):
        a = kd["classes"][t]
        if (a["kit"], a["all"]) != (len(c.kit_use[t]), n):
            bad.append("item 28: the overlay's %s account %r for %d of %d" % (t, a, len(c.kit_use[t]), n))
    a = od["kit"]
    if (a["kit"], a["all"]) != (len(c.kit_use["K"]), len(c.masks)) or a["ref"] != (c.model["kit"].get("K") is not None):
        bad.append("item 28: the K account %r for %d of %d masks" % (a, len(c.kit_use["K"]), len(c.masks)))
    named = {r["kmask"] for r in od["shipped"] if r.get("kmask") is not None and r["kmask"] >= 0}
    if named != set(c.kit_use["K"]):
        bad.append("item 28: the shipped records' kit masks %d, the compile names %d" % (len(named),
                                                                                          len(c.kit_use["K"])))
    if kd["dy"] or c.y0 != c_pic.y0 or od.get("dy") != kd["dy"]:      # (SPEC.md 148.58.68: the play-only picture
        bad.append("item 28: dy %r (occ.json %r), the pictures' Y0 %d and %d: wanted 0, the play-only picture at "
                   "the kit's alignment" % (kd["dy"], od.get("dy"), c_pic.y0, c.y0))    # is at the kit's alignment)
    else:                                            # occ.json in the picture's lines: the compile's runs moved up
        r0 = c.records[0]
        want = sorted((y - kd["dy"], x) for (x, y) in r0["pix"])
        got = sorted((y, x) for y, a_, b_ in od["shipped"][0]["runs"] for x in range(a_, b_ + 1))
        if got != want:
            bad.append("item 28: occ.json's shipped record 0 is not the compile's moved up %d lines" % kd["dy"])
    ok, n = _kit_fit(c_pic, kd, kit["B"], kd["dy"])
    if n < 100 or ok < 0.98 * n:
        bad.append("item 28: %d of %d kit blocks are the picture's pixels at dy %d" % (ok, n, kd["dy"]))
    ok0, n0 = _kit_fit(c_pic, kd, kit["B"], kd["dy"] + 4)  # red arm: another alignment misses them
    if ok0 >= 0.9 * n0:
        bad.append("item 28: placed 4 lines off the map still fits %d of %d: the alignment test proves nothing"
                   % (ok0, n0))
    ca = copy.copy(c_pic if not kd["dy"] else B.compile_course(text, name, occluders=False,
                                                              _hack={"y0add": kd["dy"]}))
    real = J.kit_data(ca, kd["dy"])
    ca.kit_use = dict(ca.kit_use, B=ca.kit_use["B"][:-1])     # red arm: a stubbed kit_use
    stub = J.kit_data(ca, kd["dy"])
    if real != kd or stub["classes"]["B"] == kd["classes"]["B"] or stub["use"] == kd["use"]:
        bad.append("item 28: a stubbed kit_use leaves the overlay's data as it was (or kit_data is not the job's)")
    # the summary line and the tint, off the same figures
    line = K.summary(kd, od["kit"])
    want = "blocks %s of %s from the kit" % (format(len(c.kit_use["B"]), ","), format(len(c.blocks), ","))
    saved = kd["classes"]["B"]["saved"] + od["kit"]["saved"] + kd["classes"]["F"]["saved"]
    if want not in line or ("saves it %s bytes" % format(saved, ",")) not in line \
            or "masks %d of %d" % (len(c.kit_use["K"]), len(c.masks)) not in line:
        bad.append("item 28: the summary reads %r" % line[:200])
    v = K.KitView.__new__(K.KitView)
    from PIL import Image
    pic = Image.new("RGB", (c_pic.width, c_pic.lines), (170, 170, 170))
    v.app = _OccApp(text)
    v.app.pic["meta"].update(width=c_pic.width, lines=c_pic.lines)
    v.app.pic["owners"] = [-1] * (c_pic.width * c_pic.lines)
    v.data, v.kmask, v.cache, v.show, v.own = kd, None, None, _Var(True), _Var(True)
    img = v.composite(pic, False)
    nb = len(kd["use"]["B"])
    seen = set()
    for i, j in enumerate(kd["map"]):
        y = 8 * (i // kd["cols"]) - kd["dy"] + 4
        if j and 0 <= y < c_pic.lines and ("kit" if j < nb else "own") not in seen:
            r, g, b_ = img.getpixel((8 * (i % kd["cols"]) + 4, y))
            cls = "kit" if j < nb else "own"
            if (cls == "kit") != (g > r):
                bad.append("item 28: a %s block is tinted %r" % (cls, (r, g, b_)))
            seen.add(cls)
    if seen != {"kit", "own"}:
        bad.append("item 28: the tint test met %r" % sorted(seen))
    # the Kit tab's job: MILL among the pool, counted as using exactly c.kit_use
    with contextlib.redirect_stdout(io.StringIO()):
        lib = J.kit_lib((text, name, True))
    if "MILL" not in lib["pool"] or lib["course"] is None or lib["course"].get("use") != c.kit_use:
        return bad + ["item 28: the kit job's pool %r, this course %r" % (lib["pool"], (lib["course"] or {}).get(
            "use", {}).keys())]
    k = lib["pool"].index("MILL")
    for t in B.KIT_TAGS:
        mine = sorted(i for i, us in enumerate(lib["uses"][t]) if k in us)
        if mine != sorted(c.kit_use[t]):
            bad.append("item 28: the Kit tab counts MILL using %d %s pieces, the compile names %d" % (
                len(mine), t, len(c.kit_use[t])))
        if lib["unused"][t] != [i for i, us in enumerate(lib["uses"][t]) if not us] or len(lib["pieces"][t]) != \
                len(kit[t]) or any(q in {x.hex() for x in kit[t]} for q, _ks in lib["missing"][t]):
            bad.append("item 28: the Kit tab's %s staleness does not follow from its counts" % t)
    pl = lib["course"]["places"]["B"]
    if sum(pl.values()) != sum(1 for j in c.map if j < len(c.kit_use["B"])):
        bad.append("item 28: the Kit tab's MILL block places %d, the map's %d" % (
            sum(pl.values()), sum(1 for j in c.map if j < len(c.kit_use["B"]))))
    if lib["totals"]["part"] != len(B.kit_part(kit)):
        bad.append("item 28: the Kit tab's part %d, kit_part %d" % (lib["totals"]["part"], len(B.kit_part(kit))))
    return bad


def _lint(text, noproof=False):
    """item 25: bbcourse.route_lint on TEXT's play-only compile -> [(what, line, cell)], or the refusal"""
    held, B.BLK_MAX = B.BLK_MAX, 1 << 30
    B._LINT_NOPROOF = noproof
    try:
        c = B.compile_course(text, "rl.bbc", occluders=False)
        return [(w["what"], w["line"], tuple(w["cell"])) for w in B.route_lint(c)]
    except B.CourseError as e:
        return "REFUSED " + str(e)[:150]
    finally:
        B.BLK_MAX = held
        B._LINT_NOPROOF = False


class _AutoApp(_StubApp):
    """the toolbar's Autopilot (SPEC.md 148.58.50): its command line, no Tk"""
    autopilot_argv, _ways, _branches, _name = W.App.autopilot_argv, W.App._ways, W.App._branches, W.App._name
    replay_argv, _roll_trap = W.App.replay_argv, W.App._roll_trap

    def __init__(self, text, br):
        _StubApp.__init__(self, text)
        self.route_branch = _SetVar(br)
        self.check = None


def route_lint_check():
    """item 25 (SPEC.md 148.58.49): the route's warnings - each named on a constructed course, with its negative
    control; the leg a real run takes is not named (the proof); the check job carries them; their explanations
    and fix buttons. And the toolbar's Autopilot names the picker's branch (148.58.50)"""
    bad = []

    def want(what, got, exp):
        if got != exp:
            bad.append("item 25: %s: got %r, wanted %r" % (what, got, exp))

    # 1. A WAY ON OR NEXT TO A SEE-SAW'S PLATE (the geometry alone; MILL's (23, 21) was next to its plate)
    S_ = ('course S "s"\nwidth 64\nuses seesaw\nfloor rect 4 6 8 10 flat 4\nseesaw 8 7 10 9 along x pivot 4\n'
          'floor rect 10 6 16 10 flat 4\nstart 5 7\nway 5 7\n')
    want("a way next to the plate", _lint(S_ + "way 7 7\nway 14 7\n", True), [("seesaw", 9, (7, 7))])
    want("a way on the plate", _lint(S_ + "way 9 7\nway 14 7\n", True), [("seesaw", 9, (9, 7))])
    want("a way two cells clear (negative)", _lint(S_ + "way 6 7\nway 14 7\n", True), [])
    want("next to the plate, its leg taken by the arrows (the proof)", _lint(S_ + "way 7 7\nway 14 7\n"), [])
    # 2. A STRAIGHT LEG OVER NO FLOOR: an L of floor, the leg across its inside corner - the arrows fall there
    L_ = 'course V "v"\nwidth 64\nfloor rect 4 4 12 7 flat 4\nfloor rect 9 7 12 16 flat 4\nstart 5 5\nway 5 5\n'
    want("a leg across the L's corner", _lint(L_ + "way 10 14\n"), [("void", 6, (5, 5))])
    want("a way in the L's corner (negative)", _lint(L_ + "way 10 5\nway 10 14\n"), [])
    G_ = 'course V "v"\nwidth 64\nfloor rect 4 4 12 7 flat 4\nfloor rect 4 9 12 12 flat 4\nstart 5 5\nway 5 5\n'
    want("a gap across the whole leg (the design's: no way goes round)", _lint(G_ + "way 5 10\n"), [])
    # 3. A TUBE'S MOUTH THE ROUTE PASSES AND NEVER ENTERS, and 4. A WINDMILL'S DOORWAY THE LEG LEAVES SIDEWAYS
    W_ = B._W3W                                     # (a KEEP tube in at (9, 9), its windmill's doorway the +y face)
    want("the mouth passed two cells off", _lint(W_ + "way 9 12\nway 7 10\nway 6 12\n", True), [("mouth", 10, (9, 12))])
    want("a way on the mouth (negative)", _lint(W_ + "way 9 12\nway 9 9\nway 12 5\n", True), [])
    want("the doorway's cell left by its -x face", _lint(W_ + "way 9 12\nway 9 9\nway 6 10\n", True),
         [("door", 11, (9, 9))])
    want("...left through the doorway, -y (negative)", _lint(W_ + "way 9 12\nway 9 9\nway 12 5\n", True), [])
    want("...left by the corner (MILL's first windmill: pressed in too)",
         _lint(W_ + "way 9 12\nway 9 9\nway 12 6\n", True), [])
    # the check job carries them, never as a refusal
    import io
    import contextlib
    import json
    with tempfile.TemporaryDirectory() as td:
        p_ = os.path.join(td, "rl.bbc")
        with open(p_, "w", encoding="ascii") as f:     # (a test course, and a finish: the full check owes one)
            f.write(L_.replace("width 64\n", "test\nwidth 64\n").replace(
                "9 7 12 16 flat 4\n", "9 7 12 14 flat 4\ngoal rect 9 14 12 16 flat 4\n") + "way 10 14\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = J.check(p_, True)
        res = json.loads(out.getvalue().strip().splitlines()[-1])
        if res.get("route") == "pending":          # (SPEC.md 148.58.92: the route's warnings come with the ROUTE
            if [w for w in res.get("warnings", []) if w["kind"] == "route"]:    # job, never before its route)
                bad.append("item 25: the check job gave route warnings with its route still pending")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = J.check(p_, True, route=True)
            res = json.loads(out.getvalue().strip().splitlines()[-1])
        rw = [w for w in res.get("warnings", []) if w["kind"] == "route"]
        if rc or not res.get("ok") or [(w["line"], tuple(w["cell"])) for w in rw] != [(8, (5, 5))] or \
                res.get("route") != "done":
            bad.append("item 25: the check job (strict) gave rc %d, ok %r, route %r, route warnings %r" % (
                rc, res.get("ok"), res.get("route"), rw))
    # the window's words and buttons
    msgs = {
        "seesaw": "rl.bbc:9: route: way (7, 7) is next to the see-saw of line 5: the autopilot counts ...",
        "void": "rl.bbc:6: route: the straight line from way (5, 5) to way (10, 14) (the main route) passes over "
                "(7, 8), which has no floor, and ...",
        "mouth": "rl.bbc:10: route: the keep tube of line 7 goes in at (9, 9), and no way sits on that cell and no "
                 "leg crosses it: the autopilot passes 2 cells from it and never goes in - put a way on (9, 9)",
        "door": "rl.bbc:11: route: the windmill of line 8 is entered through its +y face at (9, 9), and the leg from "
                "way (9, 9) to way (6, 10) leaves that cell by its -x face: the ball is never pushed into the "
                "doorway - add a way past the doorway at (9, 4), -y of it, after way (9, 9)"}
    for what, m in msgs.items():
        if W.explain(m) == m:
            bad.append("item 25: the %s warning has no plain explanation" % what)
    d = E.Document(W_ + "way 9 12\nway 7 10 branch B\nway 6 12 branch B\n")
    fx = W.fix_for(msgs["mouth"], 11, d)                 # (line 11: B's first point)
    if not fx or fx[0] != "Add a route point on (9, 9)":
        bad.append("item 25: the mouth warning offers %r" % (fx,))
    else:
        fx[1](d)
        if "way 7 10 branch B\nway 9 9 branch B\nway 6 12 branch B\n" not in d.text():
            bad.append("item 25: the mouth's fix did not lay 'way 9 9 branch B' after line 10: %r" % d.text()[-60:])
    d = E.Document(S_ + "way 7 7\nway 14 7\n")
    fx = W.fix_for(msgs["seesaw"], 9, d)
    if not fx or fx[0] != "Remove this route point":
        bad.append("item 25: the see-saw warning offers %r" % (fx,))
    else:
        fx[1](d)
        if "way 7 7" in d.text():
            bad.append("item 25: the see-saw's fix left the way")
    fx = W.fix_for(msgs["door"], 11, E.Document(W_ + "way 9 12\nway 9 9\nway 6 10\n"))
    if not fx or fx[0] != "Add a route point on (9, 4)":
        bad.append("item 25: the doorway warning offers %r" % (fx,))
    if W.fix_for(msgs["void"], 6, E.Document(L_ + "way 10 14\n")):
        bad.append("item 25: the void warning offers a fix (where the way goes is the author's)")
    # the toolbar's Autopilot: the picker's branch, else the main route
    base = ("course RT \"Route\"\nwidth 64\nfloor rect 0 0 12 4 flat 2\nstart 1 1\nway 2 1\nway 9 1\n"
            "way 3 2 branch B\nway 8 2 branch B\n")
    for br, tail in (("B", ["--autopilot", "--branch", "B"]), (W.ALL_BRANCHES, ["--autopilot"]),
                     (W.MAIN_ROUTE, ["--autopilot"]), ("GONE", ["--autopilot"])):
        av = _AutoApp(base, br).autopilot_argv("x.bbc")
        if av[-len(tail):] != tail or (br != "B" and "--branch" in av):
            bad.append("item 25: Autopilot with %r chosen runs %r" % (br, av[2:]))
    # SPEC.md 148.58.86: Test Roll's full compile is the full check's - NO TRAP's only when the last check of the
    # text as it stands ran it (its cache entry), never after an edit or a check without it
    ap = _AutoApp(base, W.MAIN_ROUTE)
    for chk, want_trap in ((None, False), ({"text": base, "trap": False}, False), ({"text": base, "trap": True}, True),
                           ({"text": base + "# edited\n", "trap": True}, False)):
        ap.check = chk
        for av in (ap.autopilot_argv("x.bbc"), ap.replay_argv("x.bbc", "r.bbrun")):
            if ("--trap" in av) != want_trap:
                bad.append("item 25: Test Roll after the check %r runs %r" % (chk and chk["trap"], av[2:]))
    return bad


def _refusal(text):
    """the picture job's `done` event for TEXT: {ok, error, mouth}"""
    held, B.BLK_MAX = B.BLK_MAX, 1 << 30
    try:
        B.compile_course(text, "d.bbc", occluders=False)
        return {"stage": "done", "ok": True}
    except B.CourseError as e:
        return dict({"stage": "done", "ok": False, "error": str(e)}, **J.refusal(e))
    finally:
        B.BLK_MAX = held


def mouth_check():
    """item 19 (SPEC.md 148.58.41) -> [problems]"""
    bad = []
    # (1) the compiler: the refusal names the height that fits, as a MouthFit carrying the line and h2
    try:
        B.compile_course(MOUTH + "tube drop 7 12 7 14 height 3\n", "d.bbc")
        bad.append("mouth: a 3-unit mouth on a 4-unit face compiled")
    except B.MouthFit as e:
        if e.line != MOUTH.count("\n") + 1 or e.fit != 5 or "height 2.5 fits; a taller wall" not in str(e):
            bad.append("mouth: MouthFit line %r fit %r: %s" % (e.line, e.fit, e))
    except B.CourseError as e:
        bad.append("mouth: refused, but not a MouthFit: %s" % e)
    # (2) the palette's Tube (drop) on the strip (7, 12) - (7, 14): its `height 3` the builder's, fitted
    app = _PaletteApp(MOUTH)
    app.area = (7, 12, 7, 14)
    app.add_part("Tube (drop)")
    ln = next((st.line for st in app.doc.statements() if st.kind == "tube" and st.toks[1] == "drop"), None)
    n1 = len(app.doc.undo_stack)
    e = _refusal(app.doc.text())
    if not ln or "height 3" not in app.doc.lines[ln - 1] or e.get("mouth") != [ln, 5]:
        bad.append("mouth: the palette's drop at line %r: %r, its picture %r" % (
            ln, ln and app.doc.lines[ln - 1], {k: e.get(k) for k in ("error", "mouth")}))
    elif not app._fit_mouth(e, app.doc.text()):
        bad.append("mouth: the palette's drop was not fitted (%s)" % app.msgs[-1:])
    else:
        if "height 2.5" not in app.doc.lines[ln - 1] or (_refusal(app.doc.text()).get("mouth")):
            bad.append("mouth: the palette's drop fitted to %r" % app.doc.lines[ln - 1])
        if len(app.doc.undo_stack) != n1 or not any("Mouth height set to 2.5" in m for m in app.msgs):
            bad.append("mouth: the fit is not folded into the placement (%d undo steps), or not said: %r" % (
                len(app.doc.undo_stack) - n1 + 1, app.msgs[-1:]))
        app.doc.move(ln, 1, 0)                  # (still the builder's after a move, which keeps the height)
        if not app.doc.is_auto_mouth(ln):
            bad.append("mouth: the fitted height moved is no longer the builder's")
        app.doc.set_clause(ln, "height", ["2"])  # (and not once it is changed)
        if app.doc.is_auto_mouth(ln):
            bad.append("mouth: a height written over the builder's is still the builder's")
    # (3) the shape editor's kind switch: a KEEP tube made a DROP, Try it, the builder's 2 units refused on a
    # 2.5-unit face (a wall 2.5 over the floor) - fitted to 1.5
    low = B._W3W + "wall tile 7 13 flat 18.5\nfloor rect 6 14 9 17 flat 16\ntube keep 7 12 7 14\n"
    app = _StubApp(low)
    tl = low.count("\n")
    se = S.ShapeEditor(app, None, None, None, None)
    app.shapes = se
    app._fit_mouth = lambda e, t: W.App._fit_mouth(app, e, t)
    se.load(tl)
    se.draft = S.set_kind(se.sh, "drop")
    se.try_draft()
    e = _refusal(app.doc.text())
    if app.doc.statement(tl).code != "tube drop 7 12 7 14 height 2" or not e.get("mouth") or e["mouth"][0] != tl:
        bad.append("mouth: the kind switch wrote %r, its picture %r" % (app.doc.statement(tl).code, e))
    elif not app._fit_mouth(e, app.doc.text()):
        bad.append("mouth: the kind switch's drop was not fitted")
    elif _refusal(app.doc.text()).get("mouth") or se.pending[1] != app.doc.statement(tl).code:
        bad.append("mouth: the kind switch's drop fitted to %r, still refused or not pending" %
                   app.doc.statement(tl).code)
    # (4) a height the author TYPED is never changed: the Mouth height field's draft, refused, fit refused too;
    # the error row offers "Use height N", which makes it build
    app = _StubApp(MOUTH + "tube drop 7 12 7 14 height 2\n")
    se = S.ShapeEditor(app, None, None, None, None)
    app.shapes = se
    tl = MOUTH.count("\n") + 1
    se.load(tl)
    se.draft = dict(se.sh, height=3.0, mouth_auto=False)   # (what the field's setter writes)
    se.try_draft()
    text = app.doc.text()
    e = _refusal(text)
    if W.App._fit_mouth(app, e, text) or app.doc.text() != text:
        bad.append("mouth: a typed height was changed: %r" % app.doc.statement(tl).code)
    fx = W.fix_for(e.get("error") or "", E._line_of(e.get("error") or ""), app.doc)
    if not fx or fx[0] != "Use height 2.5" or "2.5 is the most" not in W.explain(e.get("error") or ""):
        bad.append("mouth: the typed height's error row offers %r, explained %r" % (
            fx and fx[0], W.explain(e.get("error") or "")[:120]))
    else:
        app._edit(fx[1], app.doc)
        if app.doc.statement(tl).code != "tube drop 7 12 7 14 height 2.5" or _refusal(app.doc.text()).get("mouth"):
            bad.append("mouth: Use height 2.5 left %r" % app.doc.statement(tl).code)
    # (5) a DROP TRACED (Ctrl-click) onto the wall (7, 13), the floor (7, 14) past it: OUT goes on that floor, the
    # wall its last body cell - and no floor tile is written over the wall; traced on to the floor, the same tube
    for trace, what in (([(7, 12), (7, 13)], "onto the wall"), ([(7, 12), (7, 13), (7, 14)], "past the wall")):
        app = _PaletteApp(MOUTH)
        app.path_pick = list(trace)
        app.add_part("Tube (drop)")
        tubes = [st.code for st in app.doc.statements() if st.kind == "tube" and st.toks[1] == "drop"]
        if tubes != ["tube drop 7 12 7 14 height 3"] or "wall tile 7 13 flat 20" not in app.doc.lines or \
                any(l_.startswith("floor tile") for l_ in app.doc.lines):
            bad.append("mouth: a drop traced %s laid %r, the lines %r" % (what, tubes, app.doc.lines[-3:]))
            continue
        e = _refusal(app.doc.text())
        if not app._fit_mouth(e, app.doc.text()) or "tube drop 7 12 7 14 height 2.5" not in app.doc.lines:
            bad.append("mouth: a drop traced %s was not fitted: %r" % (what, e.get("error")))
    # (6) a traced end on a wall with no floor past it (_W3W's wall at (7, 8), wall again at (7, 7)): the wall
    # stays a wall - never a floor tile over a cell the course has; an EMPTY end still gets one
    app = _PaletteApp(B._W3W)
    app.path_pick = [(7, 10), (7, 8)]
    app.add_part("Tube (keep)")
    if any(l_.startswith("floor tile 7 8") for l_ in app.doc.lines) or "OUT cell (7, 8) is not a FLOOR" not in (
            app.banner or ""):                  # (refused, saying why, rather than the wall quietly made floor)
        bad.append("mouth: a tube traced onto a wall wrote a floor over it: %r" % app.doc.lines)
    app = _PaletteApp(B._W3W)
    app.path_pick = [(7, 12), (7, 18)]
    app.add_part("Tube (launch)")
    if "floor tile 7 18 flat 16" not in app.doc.lines:
        bad.append("mouth: a tube traced to an empty cell got no floor under it: %r (%s)" % (app.doc.lines,
                                                                                           app.banner))
    return bad


_CKT = ('course H "h"\nwidth 64\norigin 224\n'
        'floor rect 4 5 9 8 flat 4\nwall rect 4 4 9 5 flat 5\nfloor rect 11 5 15 8 flat 4\nwall rect 11 4 15 5 flat 5\n'
        'start 5 6\ncup 13 6\ncheckpoint 5 7%s\n%s')


def flag_ball_check():
    """item 20 (SPEC.md 148.14.4.5): a flag's blank ball is the ball you had -> [problems]"""
    bad = []
    row = [o for o in OPT.OPTIONS[("checkpoint", None)] if o["w"] == "ball"]
    if len(row) != 1 or row[0]["blank"] != "as when touched" or "touched this flag" not in row[0]["hint"]:
        bad.append("item 20: the flag's Ball here row does not say blank is the ball you had: %s" % (
            [(o["blank"], o["hint"]) for o in row],))

    def balls(text):
        try:
            c = B.compile_course(text, "ckt.bbc")
        except B.CourseError as e:
            return str(e)
        ws = [w["msg"] for w in c.warnings if w["kind"] == "notrap"]
        if ws:                                  # (SPEC.md 148.14.4.1.6: NO TRAP WARNS - its words, as the refusal's)
            return ws[0]
        return [r["ball"] for r in c.part["props"] if r["kind"] == B.PK_CHECKPOINT]
    got = (balls(_CKT % ("", "")), balls(_CKT % (" ball glass", "")))
    if got != ([B.CK_TOUCH], [B.MAT_GLASS]):
        bad.append("item 20: a blank flag and a glass one compile to %s, wanted [%d] and [%d]" % (
            got, B.CK_TOUCH, B.MAT_GLASS))
    err = balls(_CKT % ("", "pad steel 13 7\n"))
    words = W.explain(err) if isinstance(err, str) else ""
    if not isinstance(err, str) or not words.startswith("Flag 0 has no Ball here") or "a steel ball" not in words:
        bad.append("item 20: a blank flag steel can reach but not leave: %s" % ((words or err)[:200],))
    return bad


class _OccApp(object):
    """what bbedocc.OccView reads of the window, no Tk"""
    def __init__(self, text, secs=1.5):
        self.doc = E.Document(text)
        self.pic = {"meta": {"occ": {"secs": secs}}}


def occ_ship_check(c, od, text):
    """item 21 (SPEC.md 148.58.44): the occluder view shows what SHIPS - occ_data's `shipped` is the part's records
    (c.records, after AV and the merge), each named back to the rule's records it was cut as and to the cells
    that need it; OccView shows them by default and the rule's with *as cut*, its status gives both counts, and
    noocclude over a shipped record's cells leaves no shipped record over its pixels -> [problems]"""
    import bbedocc as O
    bad = []
    sh, rl = od.get("shipped"), od["records"]
    if sh is None or len(sh) != len(c.records) or od.get("av") != bool(c.av):
        return ["item 21: occ_data's shipped list is %s records for the part's %d (av %r)" % (
            None if sh is None else len(sh), len(c.records), od.get("av"))]
    if len(sh) >= len(rl):
        bad.append("item 21: %d shipped against %d as cut - AV and the merge took nothing on FLAG" % (len(sh),
                                                                                                    len(rl)))
    rpix = {}
    for r in rl:
        for y, x0, x1 in r["runs"]:
            for x in range(x0, x1 + 1):
                rpix.setdefault((x, y), set()).add(r["id"])
    for r in sh:
        px = {(x, y) for y, x0, x1 in r["runs"] for x in range(x0, x1 + 1)}
        if px != {(x, y) for (x, y) in c.records[r["id"]]["pix"]}:
            bad.append("item 21: shipped record %d's pixels are not the part's record's" % r["id"])
            break
        if not r["needs"] or not r["rule"] or set(r["rule"]) != {k for p in px for k in rpix.get(p, ())}:
            bad.append("item 21: shipped record %d names needs %r, cut as %r" % (r["id"], r["needs"], r["rule"]))
            break
    v = O.OccView.__new__(O.OccView)
    v.app, v.data, v.flags = _OccApp(text), od, {(x, y): f for x, y, f in od["cells"]}
    v.show, v.which = _Var(True), _Var("shipped")
    said = []
    v._say = said.append
    v.wanted = lambda: True
    if v.recs() is not sh:
        bad.append("item 21: the Occluders overlay does not show the shipped records by default")
    v._counts()
    want = "%s records shipped (%s before AV)" % (format(len(sh), ","), format(len(rl), ","))
    if not said or not said[-1].startswith(want):
        bad.append("item 21: the status reads %r, not %r" % (said[-1:] or None, want))
    k = max(range(len(sh)), key=lambda i: len(sh[i]["needs"]))
    if not v.describe(k).startswith("shipped occluder %d (cut as the rule's" % k):
        bad.append("item 21: a shipped record is described %r" % v.describe(k)[:120])
    v.which = _Var("cut")
    if v.recs() is not rl or "showing the rule's" not in (v._counts() or said[-1]):
        bad.append("item 21: *as cut* does not show the rule's records")
    do = E.Document(text)
    play = do.in_play()                 # (the start's and the route points' cells: noocclude refuses them)
    free = [i for i in range(len(sh)) if not {tuple(n) for n in sh[i]["needs"]} & play]
    if not free:
        return bad + ["item 21: every shipped record is needed by the start or a route point"]
    k = max(free, key=lambda i: len(sh[i]["needs"]))
    r0 = sh[k]
    pix0 = {(x, y_) for y_, x0_, x1_ in r0["runs"] for x in range(x0_, x1_ + 1)}
    do.set_noocclude(add=r0["needs"])
    c2 = B.compile_course(do.text(), "occ.bbc", occluders=True)
    still = [r for r in J.occ_data(c2)["shipped"]
             if pix0 & {(x, y_) for y_, x0_, x1_ in r["runs"] for x in range(x0_, x1_ + 1)}
             and set(map(tuple, r["needs"])) <= set(map(tuple, r0["needs"]))]
    if still:
        bad.append("item 21: noocclude over shipped record %d's cells %r left shipped record(s) %r over its pixels" % (
            k, r0["needs"], [r["id"] for r in still]))
    # SPEC.md 148.58.85: the overlay DERIVED at once from the first cut agrees with the real one - the record gone,
    # nothing the real cut ships taken out, the same noocclude cells
    src0 = E.Document(text).analysis()["src"]
    own0 = frozenset(k_ for cs, _l in src0.noocc for k_ in cs)
    own1 = frozenset(k_ for cs, _l in do.analysis()["src"].noocc for k_ in cs)
    d2 = J.occ_data(c2)
    dv, pv = O.derive(od, own0, own1, O.line_map(text, do.text()))
    ppx = lambda rs: {(x, y_) for r in rs for y_, x0_, x1_ in r["runs"] for x in range(x0_, x1_ + 1)}  # noqa: E731
    kept = [r for r in dv["shipped"] if (r["runs"], r["s"], r["top"]) == (r0["runs"], r0["s"], r0["top"])]
    if pv is None or kept or ppx(d2["records"]) - ppx(dv["records"]) or \
            set(map(tuple, dv["noocc"])) != set(map(tuple, d2["noocc"])):
        bad.append("item 21 (148.58.85): the provisional overlay %s - %d derived rule records against the real "
                   "cut's %d, %d of its pixels taken out, noocclude cells %s" % (
                       "still shows record %d" % k if kept else "disagrees", len(dv["records"]), len(d2["records"]),
                       len(ppx(d2["records"]) - ppx(dv["records"])),
                       "the same" if set(map(tuple, dv["noocc"])) == set(map(tuple, d2["noocc"])) else "differ"))
    # SPEC.md 148.58.90: the record's DRAWERS `nohide`d - one edit; the real cut has no pixel they drew in either
    # list, the overlay derived at once drops every record they alone drew, and keeps the real cut's pixels
    # (2026-12-02, 148.53.2: the DRAWERS - each cell with the PART of its drawing - not the whole cells)
    dn = E.Document(text)
    dcells = {O._drw(o) for o in r0["own"]}
    dn.set_nohide(add=dcells)
    nh_lines = [ln for ln in dn.text().split("\n") if ln.startswith("nohide")]
    if not nh_lines or B.nh_src_drawers(dn.analysis()["src"]) != dcells:
        bad.append("item 21 (148.58.90): set_nohide wrote %r for %r" % (nh_lines, sorted(dcells)))
    d3 = J.occ_data(B.compile_course(dn.text(), "occ.bbc", occluders=True))
    drew = [r["id"] for r in d3["records"] + d3["shipped"] if {O._drw(o) for o in r["own"]} & dcells]
    dv3, pv3 = O.derive(od, own0, own0, O.line_map(text, dn.text()), frozenset(), dcells)
    alone = [r["id"] for r in dv3["shipped"] if r["own"] and all(O._drw(o) in dcells for o in r["own"])]
    if drew or pv3 is None or alone or ppx(d3["records"]) - ppx(dv3["records"]) or \
            set(map(tuple, dv3["nohide"])) != dcells or len(d3["shipped"]) >= len(sh):
        bad.append("item 21 (148.58.90): nohide on %r - the real cut keeps %d record(s) they drew, the derived "
                   "view %s, %d of the real cut's rule pixels taken out, %d shipped of %d" % (
                       sorted(dcells), len(drew), "is the real cut" if pv3 is None else
                       "keeps %d record(s) they alone drew" % len(alone),
                       len(ppx(d3["records"]) - ppx(dv3["records"])), len(d3["shipped"]), len(sh)))
    bad += nohide_parts_check()
    bad += unocclude_check()
    return bad


def unocclude_check():
    """item 21 (SPEC.md 148.53.3, 148.58.95): *Leave out exactly these records* - OccView.uo_windows over some shipped
    records of bbcourse._NOHIDE_P (every other one a guard rail drew, so the rail is only partly selected, and one a
    face drew), Document.set_unocclude writes them as ONE undo step; the view derived at once (148.58.85) has no
    record with a left-out pixel and every other pixel as it was; the real cut of the edited text the same; the hatch
    (uo_pixels) is exactly those pixels; the same windows again change nothing; Undo puts the text back; put back by
    key takes the lines out"""
    import bbedocc as O
    from array import array
    bad = []
    text = B._NOHIDE_P
    c0 = B.compile_course(text, "uo.bbc", occluders=True)
    od = J.occ_data(c0)
    ow = array("i")
    for row in B.owners_canvas(c0):
        ow.extend(row)
    W = c0.width
    app = _OccApp(text)
    app.pic = {"meta": {"occ": {"secs": 1}, "width": W, "lines": c0.lines, "x0": c0.x0, "y0": c0.y0}, "owners": ow,
               "text": text}
    v = O.OccView.__new__(O.OccView)
    v.app, v.data, v.show, v.which = app, od, _Var(True), _Var("shipped")
    sh = od["shipped"]
    rail = [r["id"] for r in sh if any(O._drw(o)[:2] in ((8, 6), (8, 7)) and O._drw(o)[2] >= B.NHP_RAIL
                                       for o in r["own"])]
    face = [r["id"] for r in sh if r["own"] and all(O._drw(o)[2] == B.NHP_FACES for o in r["own"])]
    if len(rail) < 2 or not face:
        return ["item 21 (148.58.95): _NOHIDE_P ships %d rail and %d face records" % (len(rail), len(face))]
    ks = rail[::2] + face[:1]
    ppx = lambda rs: {(x, y_) for r in rs for y_, x0_, x1_ in r["runs"] for x in range(x0_, x1_ + 1)}  # noqa: E731
    spx = ppx([sh[k] for k in ks])
    win = v.uo_windows(ks)
    d = app.doc
    n0 = len(d.undo_stack)
    added, removed, _r = d.set_unocclude(add=win)
    lines = [ln for ln in d.text().split("\n") if ln.startswith("unocclude ")]
    if len(d.undo_stack) != n0 + 1 or len(lines) != len(win) or len(added) != len(win) or removed:
        bad.append("item 21 (148.58.95): set_unocclude over %d windows wrote %d lines in %d undo steps" % (
            len(win), len(lines), len(d.undo_stack) - n0))
    hatch = {(i % W, i // W) for i in v.uo_pixels()}
    if hatch != spx:
        bad.append("item 21 (148.58.95): the left-out hatch is %d px, the selection's %d (%d differ)" % (
            len(hatch), len(spx), len(hatch ^ spx)))
    uo1 = v.uo_keys()
    dv, pv = O.derive(od, frozenset(), frozenset(), O.line_map(text, d.text()), frozenset(), frozenset(),
                      frozenset(), uo1, lambda ks_: {(i % W, i // W) for i in v.uo_pixels(ks_)})
    c1 = B.compile_course(d.text(), "uo.bbc", occluders=True)
    od1 = J.occ_data(c1)
    for name, dd in (("the derived view", dv), ("the real cut", od1)):
        lo = [r["id"] for r in dd["shipped"] + dd["records"] if ppx([r]) & spx]
        if lo or ppx(dd["records"]) != ppx(od["records"]) - spx:
            bad.append("item 21 (148.58.95): %s keeps %d record(s) with a left-out pixel, %d rule pixels of %d" % (
                name, len(lo), len(ppx(dd["records"])), len(ppx(od["records"]) - spx)))
    if pv is None or "unocclude" not in pv["said"]:
        bad.append("item 21 (148.58.95): the derived view is not provisional, or says %r" % (pv or {}).get("said"))
    t1 = d.text()
    if d.set_unocclude(add=win)[0] or d.text() != t1:
        bad.append("item 21 (148.58.95): the same windows again changed the text")
    d.undo()
    if d.text() != text:
        bad.append("item 21 (148.58.95): Undo does not put the text back")
    d.set_unocclude(add=win)
    _a, rm, _r = d.set_unocclude(remove=set(uo1))
    if d.text() != text or rm != set(uo1):
        bad.append("item 21 (148.58.95): put back every unocclude leaves %r" % d.text()[-160:])
    return bad


def nohide_parts_check():
    """item 21 (SPEC.md 148.53.2, 148.58.90, 2026-12-02): set_nohide writes the PARTS it is handed - a face's drawers
    `nohide ... faces`, a rail's added to the same cells merged onto that line (`faces rails -x`), a bare cell every
    part (no word), one cell's parts taken out leaving its others; and the owner's report - two parts of one cell's
    drawing, the faces nohided, keep the rail's records in the real cut and in the derived view (no compile here
    but the bbcourse --selfcheck course's own)"""
    import bbedocc as O
    bad = []
    d = E.Document(B._NOHIDE_P)
    f_ = {(8, 6, B.NHP_FACES), (8, 7, B.NHP_FACES)}
    r_ = {(8, 6, B.NHP_RAIL), (8, 7, B.NHP_RAIL)}
    steps = ((dict(add=f_), ["nohide rect 8 6 9 8 faces"]),
             (dict(add=r_), ["nohide rect 8 6 9 8 faces rails -x"]),
             (dict(add={(3, 3)}), ["nohide tile 3 3", "nohide rect 8 6 9 8 faces rails -x"]),
             (dict(remove={(8, 7, B.NHP_RAIL)}), ["nohide tile 3 3", "nohide tile 8 7 faces",
                                                 "nohide tile 8 6 faces rails -x"]),
             (dict(remove={(3, 3), (8, 6), (8, 7)}), []))
    for kw, want in steps:
        d.set_nohide(**kw)
        got = [ln for ln in d.text().split("\n") if ln.startswith("nohide")]
        if got != want:
            bad.append("item 21 (148.53.2): set_nohide(%r) wrote %r, not %r" % (kw, got, want))
            break
    c0 = B.compile_course(B._NOHIDE_P, "nh.bbc", occluders=True)
    od = J.occ_data(c0)
    rail = sum(o[2] for r in od["records"] for o in r["own"] if O._drw(o) in r_)     # (pixels: the records'
    # grouping by band can move when the faces' pixels go, the rail's pixels may not)
    face = [r["id"] for r in od["records"] if r["own"] and all(O._drw(o) in f_ for o in r["own"])]
    d = E.Document(B._NOHIDE_P)
    d.set_nohide(add=f_)
    od1 = J.occ_data(B.compile_course(d.text(), "nh.bbc", occluders=True))
    dv, _pv = O.derive(od, frozenset(), frozenset(), O.line_map(B._NOHIDE_P, d.text()), frozenset(), f_)
    for name, dd in (("the real cut", od1), ("the derived view", dv)):
        rl = sum(o[2] for r in dd["records"] for o in r["own"] if O._drw(o) in r_)
        fc = [r for r in dd["records"] if any(O._drw(o) in f_ for o in r["own"])] if dd is od1 else \
            [r for r in dd["records"] if r["own"] and all(O._drw(o) in f_ for o in r["own"])]
        if not rail or not face or rl != rail or fc:
            bad.append("item 21 (148.53.2): `nohide ... faces` on (8, 6) - (8, 7): %s keeps %d of the rail's %d "
                       "pixels and %d records of the faces' (the faces' alone: %d)" % (name, rl, rail, len(fc),
                                                                               len(face)))
    return bad


class _SVar(_Var):
    def set(self, v):
        self.v = v


class _CourseApp(object):
    """the Course tab's variables and its two methods, no Tk"""
    _fill_course, _apply_course = W.App._fill_course, W.App._apply_course
    _fill_course_now, _cv_mark = W.App._fill_course_now, W.App._cv_mark      # (SPEC.md 148.58.55)

    def __init__(self, text):
        self.doc = E.Document(text)
        self.cv_dirty = self.cv_filling = False
        for n in ("title", "name", "width", "ball", "music", "pal", "ground", "target", "limit", "gold", "silver",
                  "gstyle", "cstrict", "mbanded", "lock", "over", "overc"):
            setattr(self, "cv_" + n, _SVar(""))
        self.cv_stops = {e: _SVar("") for e in B.STOP_EDGES}
        self.msgs = []

    def _msg(self, m):
        self.msgs.append(m)


def masks_check(text):
    """item 22 (SPEC.md 148.58.45): over 256 masks - the refusal explained, its fix button writing `masks banded`
    (once), the Course tab's box reading and writing it, and a band over its 256 explained as past what banding
    does -> [problems]"""
    bad = []
    e256 = "occ.bbc: 301 occluder masks, over the 256 a 4-byte record's mask byte names (SPEC.md 148.15.5)"
    eband = ("occ.bbc: band 1 (block rows 16 - 31) names 270 occluder masks, over the 256 a record's mask byte "
             "names in its band (SPEC.md 148.52)")
    if "masks banded" not in W.explain(e256) or "301" not in W.explain(e256):
        bad.append("item 22: the 256 masks' refusal is not explained: %r" % W.explain(e256)[:160])
    if "as far as the game goes" not in W.explain(eband) or "band 1" not in W.explain(eband):
        bad.append("item 22: a band over its 256 is not explained as past masks banded: %r" % W.explain(eband)[:160])
    fx = W.fix_for(e256, None, E.Document(text))
    if not fx or fx[0] != "Give each band its own mask table (masks banded)":
        return bad + ["item 22: the 256 masks' refusal offers no fix: %r" % (fx,)]
    d = E.Document(text)
    fx[1](d)
    fx[1](d)
    if d.text().count("masks banded\n") != 1:
        bad.append("item 22: the fix wrote %d `masks banded` lines" % d.text().count("masks banded"))
    try:
        B.compile_course(d.text(), "mb.bbc", occluders=False)
    except B.CourseError as e:
        bad.append("item 22: the fixed course is refused: %s" % str(e)[:150])
    if W.fix_for(eband, None, E.Document(text)):
        bad.append("item 22: a band over its 256 offers a fix that cannot help")
    ca = _CourseApp(d.text())
    ca._fill_course()
    if ca.cv_mbanded.get() is not True:
        bad.append("item 22: the Course tab's box does not read `masks banded`")
    ca.cv_mbanded.set(False)
    ca._apply_course()
    if "masks" in ca.doc.text() or ca.doc.text() != text:
        bad.append("item 22: the Course tab's box cleared leaves %r" % ca.doc.text()[-80:])
    ca.cv_mbanded.set(True)
    ca._apply_course()
    if ca.doc.text().count("masks banded\n") != 1:
        bad.append("item 22: the Course tab's box set writes no `masks banded`")
    return bad


def partial_check(text):
    """item 23 (SPEC.md 148.58.46): a course the full rules refuse for a bound AFTER the cut (a block row's records,
    REC_ROW_MAX lowered) still writes occ.json - the rule's records and the shipped ones, needs, flags, the
    refusal - and the overlay loads it and says it was refused -> [problems]"""
    import bbedocc as O
    import json
    bad = []
    text = text + "# (item 23)\n"               # (its own compile: never a cached one)
    held = B.REC_ROW_MAX
    out = tempfile.mkdtemp()
    try:
        B.REC_ROW_MAX = 1
        p = os.path.join(out, "part.bbc")
        with open(p, "w") as f:
            f.write(text)
        _ws, err = J.occluders(p, out, "part.bbc")
    finally:
        B.REC_ROW_MAX = held
    if not err or "occluder records, over 1" not in err:
        return ["item 23: the lowered bound did not refuse: %r" % err]
    if not os.path.exists(os.path.join(out, "occ.json")):
        return ["item 23: a refusal after the cut wrote no occ.json (%s)" % err[:100]]
    with open(os.path.join(out, "occ.json")) as f:
        d = json.load(f)
    if d.get("refused") != err or not d["records"] or not d.get("shipped") or not d["cells"] or \
            not all(r["needs"] for r in d["shipped"]):
        bad.append("item 23: the partial occ.json holds %d rule, %d shipped records, %d cells, refused %r" % (
            len(d["records"]), len(d.get("shipped") or ()), len(d["cells"]), d.get("refused")))
    v = O.OccView.__new__(O.OccView)
    meta = {"width": 1, "lines": 1, "occ": {"error": err, "partial": True, "secs": 1.0}}
    v.app = _OccApp(text)
    v.app.pic = {"meta": meta}
    v.show, v.which, v.sel = _Var(True), _Var("shipped"), None
    said = []
    v._say = said.append
    v.wanted = lambda: True
    v.loaded(out, meta)
    if v.data is None or not said or not said[-1].startswith("REFUSED, shown as cut") or "over 1" not in said[-1]:
        bad.append("item 23: the overlay on a refused cut says %r" % (said[-1:] or None))
    return bad


class _SelApp(_OccApp):
    """what the overlay's selection touches of the window, no Tk"""
    def __init__(self, text, c):
        _OccApp.__init__(self, text)
        ob = B.owners_canvas(c)
        self.pic["meta"].update(width=c.width, lines=c.lines)
        self.pic["owners"] = [o for row in ob for o in row]
        self.sel, self.sels, self.area, self.edits, self.msgs = None, [], None, 0, []

    def _edit(self, fn, *a, **kw):
        self.edits += 1
        return fn(*a, **kw)

    def _fill_inspector(self):
        pass

    def _redraw(self):
        pass

    def _msg(self, m):
        self.msgs.append(m)


def multi_check(c, od, text):
    """item 24 (SPEC.md 148.58.47): several occluder records selected - a rectangle, Ctrl-click in and out - and
    the union of the cells they hide made `noocclude` as ONE edit (one undo step); several noocclude cells selected
    and taken out as one -> [problems]"""
    import bbedocc as O
    bad = []
    v = O.OccView.__new__(O.OccView)
    v.app = _SelApp(text, c)
    v.data, v.flags = od, {(x, y): f for x, y, f in od["cells"]}
    v.noocc = set()
    v.show, v.which, v.sel, v.drag = _Var(True), _Var("shipped"), None, None
    sh = od["shipped"]
    v.pick_rect(0, 0, c.width - 1, c.lines - 1)
    if not v.sel or v.sel[0] != "recs" or len(v.sel[1]) != len(sh):
        return ["item 24: a rectangle over the picture selected %r, not the %d shipped records" % (
            v.sel and (v.sel[0], len(v.sel[1]) if v.sel[0] == "recs" else v.sel[1]), len(sh))]
    if v.app.msgs[-1:] != ["%d occluder records selected" % len(sh)]:
        bad.append("item 24: the selection's count is not shown: %r" % v.app.msgs[-1:])
    ks = sorted(v.sel[1])[:3]
    v._set_sel("recs", {ks[0]})
    v.toggle("recs", ks[1])
    v.toggle("recs", ks[2])
    v.toggle("recs", ks[2])
    if v.sel != ("recs", frozenset(ks[:2])):
        bad.append("item 24: Ctrl-click in and out leaves %r, not records %r" % (v.sel, ks[:2]))
    v.pick_rect(0, 0, c.width - 1, c.lines - 1)
    cells, ok, back = v.sel_cells()
    want = {tuple(n) for r in sh for n in r["needs"]} - v.app.doc.in_play()
    if ok != want or back:
        bad.append("item 24: the selection offers %d cells to noocclude, not the union's %d" % (len(ok), len(want)))
    before = v.app.doc.text()
    v.noocclude(add=ok)
    have = set()
    for cs, _ln in v.app.doc.analysis()["src"].noocc:
        have |= set(cs)
    if v.app.edits != 1 or have != ok:
        bad.append("item 24: noocclude over the selection took %d edits, wrote %d of %d cells" % (
            v.app.edits, len(have), len(ok)))
    v.app.doc.undo()
    if v.app.doc.text() != before:
        bad.append("item 24: one Undo does not take the selection's noocclude back out")
    v.app.doc.redo()
    v.noocc = set(have)
    some = sorted(have)[:3]
    for cl in some:
        v.toggle("noocs", cl)
    if v.sel != ("noocs", frozenset(some)) or "%d noocclude cells selected" % len(some) not in v.app.msgs[-1]:
        bad.append("item 24: three noocclude cells Ctrl-clicked leave %r" % (v.sel,))
    v.noocclude(remove=set(some))
    left = set()
    for cs, _ln in v.app.doc.analysis()["src"].noocc:
        left |= set(cs)
    if v.app.edits != 2 or left != have - set(some):
        bad.append("item 24: the noocclude cells selected were not taken out in one edit")
    return bad


class _TpApp(_PaletteApp):
    """the teleport's add and its exit's pick (SPEC.md 148.58.77), no Tk"""
    _tp_code, tp_pick_exit, _tp_set_exit = W.App._tp_code, W.App.tp_pick_exit, W.App._tp_set_exit


def teleport_check():
    """the teleport item (SPEC.md 148.58.77): the palette's Teleport pad over a holeless pit's bottom - its pads the
    area, its exit a guess, the pick ARMED; a click names the exit; the course compiles; a one-cell pad has no rectangle
    -> [problems]"""
    bad = []
    src = open(os.path.join(ROOT, "apps", "bonanza", "courses", "teleport.bbc")).read()
    text = "".join(ln_ for ln_ in src.splitlines(True) if not ln_.startswith("teleport "))
    app = _TpApp(text)
    app.area = (10, 20, 11, 21)
    app.add_part("Teleport pad")
    st = next((st for st in app.doc.statements() if st.kind == "teleport"), None)
    if st is None or st.toks[:6] != ["teleport", "keep", "10", "20", "12", "22"] or app.tp_pick != st.line:
        bad.append("teleport: the palette's add made %r, the pick %r" % (st and st.code, getattr(app, "tp_pick", None)))
        return bad
    app._tp_set_exit((19, 8))
    st = app.doc.statement(st.line)
    if st.toks[st.toks.index("to") + 1:st.toks.index("to") + 3] != ["19", "8"] or app.tp_pick is not None:
        bad.append("teleport: a click at (19, 8) made %r" % st.code)
    if [n for n, _a in E.coord_slots(st.toks)] != [2, 3, 4, 5, 7, 8]:
        bad.append("teleport: its coordinate slots %r" % E.coord_slots(st.toks))
    err = _full_error(app.doc.text().replace("teleport keep 10 20 12 22 to 19 8", "teleport keep 10 20 12 22 to 19 8 "
                                             "out +x"))
    if err:
        bad.append("teleport: the course with the builder's teleport is refused: %s" % err[:200])
    app2 = _TpApp(text)
    app2.area = (8, 6, 8, 6)
    app2.add_part("Teleport pad")
    st2 = next((st for st in app2.doc.statements() if st.kind == "teleport"), None)
    if st2 is None or st2.toks[4] != "to":
        bad.append("teleport: a one-cell add made %r" % (st2 and st2.code))
    return bad


def _heart_seen(c, roll, pic):
    """-> (the heart's icon pixels in PIC, of how many; its Test Roll pose; the lives after a frame on it)"""
    pr = next(p for p in c.props if p["kind"] == B.K_LIFE)
    ink = B.PU_INK[B.K_LIFE]
    pts = [(x, y + c.y0) for (x, y), v in pr["fly"].items() if v == ink]
    r = next(r for r in roll.p.props if r["kind"] == B.K_LIFE)
    q = P.pose(roll, r)
    for _ in range(4):
        roll.frame(0)
    return sum(1 for x, y in pts if pic[y][x] == ink), len(pts), q, roll.p.lives


def heart_check():
    """SPEC.md 148.58.98: THE LIFE's heart is in the builder's Iso picture (bbedjob.pickup_icons over the compiled
    picture, which holds a pickup's lane at pose 0, the bare ground) and Test Roll draws and takes it (bbplay.Roll
    plays a GAME's course: bz_lfx bit 0). Red arm, run here: the bare picture and a Roll with bit 0 cleared (the
    old builder) must both miss it"""
    import bbplay as P_
    globals()["P"] = P_
    bad = []
    c = B.compile_course(B._W4C + "uses pickups life\nprop speed 7 6\nprop life 10 6\n", "heart.bbc",
                         occluders=False)
    pic = [bytearray(r) for r in c.pic]
    for (x, y), v in J.pickup_icons(c).items():
        pic[y][x] = v
    got, n, q, lives = _heart_seen(c, P_.Roll(c, start=(10, 6)), pic)
    if not n or got < n or q != 1 or lives != 1:
        bad.append("heart: the Iso picture shows %d of its %d icon pixels, Test Roll's pose %d, lives %d after a "
                   "roll from its cell (want all, 1, 1)" % (got, n, q, lives))
    red = P_.Roll(c, start=(10, 6))
    red.p.lfx = 0                               # (the red arm: the builder before 148.58.98)
    got0, _n, q0, lives0 = _heart_seen(c, red, c.pic)
    if got0 >= n or q0 or lives0:
        bad.append("heart: the red arm (the bare picture, bit 0 clear) still shows it: %d px, pose %d, lives %d"
                   % (got0, q0, lives0))
    return bad


def main():
    bad = []
    bad += heart_check()
    bad += options_check()
    bad += teleport_check()
    bad += cutout_check()
    bad += flag_ball_check()
    courses = sorted(glob.glob(os.path.join(ROOT, "apps", "bonanza", "courses", "*.bbc")))
    if not courses:
        bad.append("no courses found")
    for f in courses:
        nm = os.path.basename(f)
        with open(f, "r", encoding="ascii", newline="") as fh:
            text = fh.read()
        d = E.Document(text, f)
        if d.text() != text:
            bad.append("%s: read and written is not byte-identical" % nm)
            continue
        a = d.analysis()
        moved = 0
        for st in d.statements():
            if E.coord_slots(st.toks):
                d.move(st.line, 1, 1)
                moved += 1
        b = d.analysis()
        if a["cells"]:
            exp = {(x + 1, y + 1): v["h"] for (x, y), v in a["cells"].items()}
            got = {k: v["h"] for k, v in b["cells"].items()}
            if exp != got:
                bad.append("%s: moved (+1, +1), %d cells differ (%s)" % (
                    nm, len(set(exp.items()) ^ set(got.items())), (b["error"] or "")[:100]))
        while d.undo():
            pass
        if d.text() != text:
            bad.append("%s: %d moves undone are not byte-identical" % (nm, moved))
    cases = (("", "", False, "warn"), ("", "", True, "refuse"), (" hidden", "", True, "none"),
             ("", "accept hidden 6 5", True, "accepted"), ("", "strict", False, "refuse"))
    for suf, extra, strict, want in cases:
        try:
            c = B.compile_course(FLAG % (suf, extra), "hflag.bbc", strict=strict)
            ws = [w for w in c.warnings if w["kind"] == "hidden"]
            got = "none" if not ws else "accepted" if all(w["accepted"] for w in ws) else "warn"
        except B.CourseError as e:
            got = "refuse" if "HIDDEN" in str(e) else "error: %s" % e
        if got != want:
            bad.append("hidden flag%s%s%s: %s, wanted %s" % (suf, " + " + extra if extra else "",
                                                             " --strict" if strict else "", got, want))
    d = E.Document(FLAG % ("", ""))
    d.insert("prop magnet 4 7 face +x range 4 strength 48")
    if d.auto_uses() != ["magnet"] or not any(s.kind == "uses" and "magnet" in s.toks for s in d.statements()):
        bad.append("placing a magnet did not add `uses magnet`")
    # 5. THE GROUND AS ONE LAYER (SPEC.md 148.58.13): a ramp cut into the middle of a floor leaves every
    # other cell where it was, the ramp's cells on its plane, and one undo; and the picture's band fixed
    base = ('course NEW "New course"\nwidth 64\nball rubber\n\nfloor rect 4 4 14 12 flat 4\nstart 5 5\n'
            'goal rect 12 10 14 12 flat 4\ntarget 30\nway 5 5\nway 13 11\n')
    d = E.Document(base)
    a0 = d.analysis()["cells"]
    d.replace_area((7, 6, 9, 8), ["floor rect 7 6 10 9 ramp x 7 10 4 5.5"])
    a1 = d.analysis()
    moved = [c for c in a0 if not (7 <= c[0] <= 9 and 6 <= c[1] <= 8) and a1["cells"].get(c, {}).get("h") != a0[c]["h"]]
    ramp = [a1["cells"][(x, 7)]["h"] for x in (7, 8, 9)]
    if a1["error"] or moved or ramp != [4.25, 4.75, 5.25] or len(d.undo_stack) != 1:
        bad.append("replace_area: error %r, %d cells moved, ramp %r, %d undo steps" % (
            a1["error"], len(moved), ramp, len(d.undo_stack)))
    d.undo()
    if d.text() != base:
        bad.append("replace_area: undone is not the text it was")
    d = E.Document(base)
    d.insert("floor rect 15 4 24 12 flat 4")
    did = d.auto_band()
    # the narrowest picture that holds it: 80 columns, origin 224 - and the compiler agrees, refusing 72
    # (MEASURED: SPEC.md 148.58.13)
    if did is None or d.analysis()["error"] or "width 80" not in d.lines or "origin 224" not in d.lines:
        bad.append("auto_band: %r, %r, %r" % (did, d.analysis()["error"], [l for l in d.lines if l[:5] in
                                                                         ("width", "origi")]))
    d = E.Document(base)
    d.insert("floor rect 15 4 80 12 flat 4")
    did = d.auto_band()
    if did is not None or not d.analysis()["error"]:
        bad.append("auto_band: a course past 160 columns was 'fixed': %r" % did)
    # 6. REJOIN (SPEC.md 148.58.14): a ramp cut into the floor and made floor again rejoins into the one
    # rectangle it was, every cell as it was; a group of edits is one undo; a route point is under the ground
    d = E.Document(base)
    with d.group("ramp and back"):
        d.replace_area((7, 6, 9, 8), ["floor rect 7 6 10 9 ramp x 7 10 4 5.5"])
        d.replace_area((7, 6, 9, 8), ["floor rect 7 6 10 9 flat 4"])
        d.tidy((7, 6, 9, 8))
    floors = [l_ for l_ in d.lines if l_.startswith("floor")]
    if floors != ["floor rect 4 4 14 12 flat 4"] or len(d.undo_stack) != 1:
        bad.append("tidy: %r, %d undo steps" % (floors, len(d.undo_stack)))
    an = d.analysis()
    if E.at_cell(an, (5, 5))[-1] != [st.line for st in d.statements() if st.code == "way 5 5"][0]:
        bad.append("at_cell: the route point is not last at (5, 5): %r" % E.at_cell(an, (5, 5)))
    # 7. DIAGONALS (SPEC.md 148.58.15): a split cell's pieces are reported and picked by the point; a WHOLLY
    # hidden boost pad, magnet and membrane build with a warning (refused only under --strict)
    an = E.Document.load(os.path.join(ROOT, "apps", "bonanza", "courses", "playground.bbc")).analysis()
    sp = [c for c, d in an["cells"].items() if d.get("pieces")]
    if not sp:
        bad.append("diagonals: PLAY's split cells report no pieces")
    else:
        lanes = {E.at_cell(an, c, (0.15, 0.85))[0] != E.at_cell(an, c, (0.85, 0.15))[0] for c in sp}
        if True not in lanes:
            bad.append("diagonals: no split cell of PLAY picks a different piece at its two corners")
    for nm, (use, part) in (("boost pad", ("uses boost", "prop boost 6 5 face +x")),
                            ("magnet", ("uses magnet", "prop magnet 6 5 face -x range 4 strength 48")),
                            ("membrane", ("uses spike", "prop membrane 6 5 7 6"))):
        t = (FLAG % ("", "")).replace("checkpoint 6 5\n", "").replace("ball rubber", "ball rubber\n" + use) + part + "\n"
        try:
            c = B.compile_course(t, "hid.bbc")
            if not any(w["kind"] == "hidden" for w in c.warnings):
                bad.append("%s wholly hidden: built with no warning" % nm)
        except B.CourseError as e:
            bad.append("%s wholly hidden: refused (%s)" % (nm, str(e)[:100]))
    # 8. GAP BANDS (SPEC.md 148.58.21, 148.57): mark, fold, split, unmark, as the compiler sees each step
    gt = ('course GAPT "Gap test"\nwidth 64\nball rubber\nfloor rect 3 3 9 9 flat 4\nfloor rect 3 10 9 14 flat 0\n'
          'floor rect 10 3 14 9 flat 0\nstart 4 4\ngoal rect 12 4 13 5 flat 0\ntarget 30\nway 4 4\nway 12 4\n')
    d = E.Document(gt)

    def marked():
        B.GAP_DETECT = True
        try:
            gf = B.compile_course(d.text(), "gapt.bbc", occluders=False).gap_faces
        except B.CourseError as e:
            return str(e)[:100], []
        finally:
            B.GAP_DETECT = False
        return {(tuple(g["cell"]), g["side"]) for g in gf if g["marked"]}, gf
    _, gf = marked()
    F = [(g["cell"], g["side"]) for g in gf]
    gaps = lambda: [l_ for l_ in d.lines if l_.startswith("gap")]   # noqa: E731
    steps = ((((8, 3), "se"), "marked", ["gap tile 8 3 se"]),
             (((8, 4), "se"), "marked", ["gap rect 8 3 9 5 se"]),
             (((3, 8), "sw"), "marked", ["gap rect 8 3 9 5 se", "gap tile 3 8 sw"]),
             (((8, 3), "se"), "unmarked", ["gap tile 8 4 se", "gap tile 3 8 sw"]),
             (((8, 4), "se"), "unmarked", ["gap tile 3 8 sw"]))
    want = set()
    if len(F) != 10:
        bad.append("gap: the ledge has %d candidate faces, wanted 10" % len(F))
    for face, r_want, lines in steps:
        r = d.toggle_gap(face[0], face[1], F)
        want ^= {face}
        got, _ = marked()
        if r != r_want or gaps() != lines or got != want:
            bad.append("gap %r %s: %s, lines %r, compiler %r" % (face, r_want, r, gaps(), got))
    d = E.Document(gt.replace("start 4 4", "gap rect 3 8 9 9\nstart 4 4"))    # both sides named, sw only real
    d.toggle_gap((3, 8), "sw", F)
    d.toggle_gap((4, 8), "sw", F)                # (4, 8)'s se, a face of nothing, is dropped with it
    got, _ = marked()
    if gaps() != ["gap rect 5 8 9 9"] or got != {((x, 8), "sw") for x in range(5, 8)}:
        bad.append("gap: a both-sides rect unmarked at its ends is %r (compiler %r)" % (gaps(), got))
    for f_ in [(x, 8) for x in range(5, 8)]:
        d.toggle_gap(f_, "sw", F)
    if gaps() or len(d.undo_stack) != 5:
        bad.append("gap: every mark taken off leaves %r, %d undo steps" % (gaps(), len(d.undo_stack)))
    # ... and a mark an edit left banding nothing is dropped by the picture job, not a refused picture
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "g.bbc")
        with open(src, "w", encoding="ascii") as f:
            f.write(gt.replace("floor rect 3 3 9 9 flat 4", "floor rect 3 3 8 9 flat 4") + "gap tile 8 3 se\n")
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            rc = J.picture(src, os.path.join(td, "pic"))
        import json as _json
        meta = _json.load(open(os.path.join(td, "pic", "meta.json"))) if rc == 0 else {}
        if rc != 0 or meta.get("dropped_gaps") != [len(gt.split("\n"))]:
            bad.append("gap: a stale mark: picture rc %r, dropped %r" % (rc, meta.get("dropped_gaps")))
    # 9. SHAPES (SPEC.md 148.58.19)
    for f in courses:
        for st in E.Document.load(f).statements():
            if st.kind in ("chute", "pit", "hump"):
                sh = S.parse(st.toks)
                if not sh or S.parse(E.tokens(S.code(sh))) != sh:
                    bad.append("shapes: %s:%d reads back as %r" % (os.path.basename(f), st.line,
                                                                  sh and S.code(sh)))
    plate = ('course SHP "Shapes"\nwidth 96\nball rubber\nfloor rect 4 4 24 20 flat 2\nstart 5 5\n'
             'goal rect 22 18 24 20 flat 2\ntarget 60\nway 5 5\nway 23 19\n')
    d = E.Document(plate)
    d.auto_band()                                   # (the window's own fix: the picture's width and origin)
    plate = d.text()
    ch = S.new_shape("chute", 8, 15, 2.0)
    steps = [("made", ch)]
    ch = dict(ch, ways=S.drag_way(ch["ways"], 1, 16, 15))
    steps.append(("an end dragged", ch))
    ch = dict(ch, ways=S.add_leg(ch["ways"], "left"))
    steps.append(("a left turn added", ch))
    ch = dict(ch, ways=S.drag_way(ch["ways"], 1, 17, 14))
    steps.append(("a corner dragged", ch))
    steps.append(("run the other way", dict(ch, ways=S.reverse(ch["ways"]))))
    if ch["ways"] != [[8, 14, 2.0], [17, 14, None], [17, 11, None]]:
        bad.append("shapes: the dragged chute's ways are %r" % ch["ways"])
    hump = dict(S.new_shape("hump", 16, 6, 2.0), along="x", n=3)
    steps += [("a pit", S.new_shape("pit", 6, 6, 2.0)), ("a ridge", hump)]
    held = B.BLK_MAX
    B.BLK_MAX = 1 << 30
    try:
        for what, sh in steps:
            try:
                c = B.compile_course(plate + S.code(sh) + "\n", "shp.bbc", occluders=False)
            except B.CourseError as e:
                bad.append("shapes: %s (%s) refused: %s" % (what, S.code(sh), str(e)[:120]))
                continue
            if what == "a left turn added":
                r = J.rides(c, S.code(sh).split())
                if not r or not all(x["result"] == "through" for x in r if x["test"] == "steered along it"):
                    bad.append("shapes: the steered chute: %r" % [x["words"] for x in r])
            if what == "a ridge":
                r = J.rides(c, S.code(sh).split())
                if not all(x["result"] == "through" for x in r if x["test"] == "at full speed"):
                    bad.append("shapes: the ridge at full speed: %r" % [x["words"] for x in r])
    finally:
        B.BLK_MAX = held
    # 10. THE MAP (SPEC.md 148.58.20)
    pp = os.path.join(ROOT, "apps", "bonanza", "courses", "path.bbc")
    d = E.Document.load(pp)
    m = M.parse_map(d.statements())
    for st in d.statements():
        code = {"pad": lambda: M.pad_code(m["pads"][int(st.toks[1])]),
                "route": lambda: M.route_code([r for r in m["routes"] if r["line"] == st.line][0]),
                "icon": lambda: M.icon_code(m["icons"][int(st.toks[1])]),
                "lives": lambda: M.lives_code([v for v in m["lives"] if v["line"] == st.line][0])}.get(st.kind)
        if code and M.parse_map([E.Statement(st.line, code())]) != M.parse_map([st]):
            bad.append("map: line %d reads back as %r" % (st.line, code()))
    if not all(M.legal(p, q) for p, q in zip(*(lambda t: (t, t[1:]))(M.tidy_points([[0, 0, 0], [5, 2, 0], [5, 9, 1]])))):
        bad.append("map: tidy_points left an illegal step: %r" % M.tidy_points([[0, 0, 0], [5, 2, 0], [5, 9, 1]]))

    def mapc(text, where):
        try:
            M.compile_map(text, where)
            return None
        except B.CourseError as e:
            return str(e)
    p1 = m["pads"][1]
    codes = {p1["line"]: M.pad_code(dict(p1, at=(38, 37)))}
    for r in m["routes"]:
        if 1 in (r["a"], r["b"]):
            pts = [list(q) for q in r["pts"]]
            pts[0 if r["a"] == 1 else -1][:2] = (38, 37)
            codes[r["line"]] = M.route_code(dict(r, pts=M.tidy_points(pts)))
    d.set_many(codes)
    if mapc(d.text(), pp):
        bad.append("map: pad 1 moved with its routes is refused: %s" % mapc(d.text(), pp))
    d.set_statement(p1["line"], M.pad_code(dict(p1, at=m["pads"][0]["at"])))
    if "share a cell" not in (mapc(d.text(), pp) or ""):
        bad.append("map: a pad on another's cell is not refused (%r)" % mapc(d.text(), pp))
    with tempfile.TemporaryDirectory() as td:
        xt = open(os.path.join(ROOT, "apps", "bonanza", "courses", "first.bbc"), encoding="ascii").read()
        with open(os.path.join(td, "xtra.bbc"), "w", encoding="ascii") as f:
            f.write(xt.replace('course FIRST "First Roll"', 'course XTRA "Extra Roll"'))
        tp = os.path.join(td, "path.bbc")
        d = E.Document(open(pp, encoding="ascii").read() + "# builder-course: xtra.bbc\n", tp)
        m = M.parse_map(d.statements())
        ends = [n for n in m["pads"] if M.free_exit(m, n, M.pad_exits(m, n, d.text(), tp)) is not None]
        if sorted(ends) != [5, 6, 7, 12]:       # (the map's ends - MOONLIT GREEN, PLAYGROUND, BOUNCE TRIAL - and
            bad.append("map: the pads with an exit free are %r, not [5, 6, 7, 12]" % ends)     # TREASURE VAULT, a SIDE
                                                # pad: every other pad's exits open a route)
        # (from pad 5, where two roads MERGE: the new road up-left leaves each its arrow, SPEC.md 148.22.13)
        for code in M.place_course(m, "XTRA", (7, 6), 5, ("icons/first32x24.bba", os.path.join(
                B.COURSE_DIR, "icons", "first32x24.bba")), exits=M.pad_exits(m, 5, d.text(), tp)):
            d.insert(code)
        if mapc(d.text(), tp) or 16 not in M.parse_map(d.statements())["pads"]:
            bad.append("map: XTRA put on the map at (7, 6) from pad 5 is refused: %s" % mapc(d.text(), tp))
    # 11. EDITS KEEP THE ROUTE (SPEC.md 148.58.22)
    wt = ('course WAYT "Way test"\nwidth 96\nball rubber\nfloor rect 4 4 12 10 flat 4\n'
          'floor rect 12 4 20 7 ramp x 12 20 4 8\nstart 5 5\ncheckpoint 6 8\ngoal rect 18 4 20 7 flat 8\ntarget 30\n'
          'way 5 5\nway 10 8\nway 11 5\nway 16 5\nway 19 5\n')
    d = E.Document(wt)
    n0 = len(d.undo_stack)
    fl = [st.line for st in d.statements() if st.code.startswith("floor rect 4 4")][0]
    d.set_statement(fl, "floor rect 4 4 10 10 flat 4")
    moved = d.relocate_ways()
    d.merge_since(n0)
    ways = [l_ for l_ in d.lines if l_.startswith("way")]
    if d.analysis()["error"] or len(moved) != 2 or len(d.undo_stack) != n0 + 1 or "way 10 8" in ways:
        bad.append("route kept: error %r, moved %r, %d undo steps, %r" % (d.analysis()["error"], moved,
                                                                         len(d.undo_stack) - n0, ways))
    rp = [st for st in E.Document(wt).statements() if "ramp" in st.toks][0]
    got = E.reshape(rp.toks, 1, 5, (12, 4, 22, 7))
    if got != "floor rect 12 4 22 7 ramp x 12 22 4 9":
        bad.append("reshape: a ramp made longer is %r" % got)
    kinds = sorted(c.split()[0] for _l, c in E.Document(wt).ways_in((4, 4, 12, 10), ("way", "start", "checkpoint")))
    if kinds != ["checkpoint", "start", "way", "way", "way"]:
        bad.append("ways_in: %r on the first floor" % kinds)
    # 12. THE GAME'S RULES IN THE FULL CHECK (SPEC.md 148.58.23)
    import io
    import contextlib
    nm = ('course NEW "New course"\nwidth 64\nball rubber\nmusic fairway\n\nfloor rect 4 4 14 12 flat 4\n'
          'start 5 5\ngoal rect 12 10 14 12 flat 4\nclock 13 9\ntarget 30\nway 5 5\nway 13 11\n')
    with tempfile.TemporaryDirectory() as td:
        for what, text, want in (("the template", nm, True), ("no music", nm.replace("music fairway\n", ""), False)):
            p_ = os.path.join(td, "n.bbc")
            with open(p_, "w", encoding="ascii") as f:
                f.write(text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = J.check(p_, False)
            if (rc == 0) != want or (not want and "music" not in out.getvalue()):
                bad.append("full check, %s: rc %d, %s" % (what, rc, out.getvalue().strip().splitlines()[-1][:150]))
    # ... and NO TRAP only when asked (SPEC.md 148.58.24): a 3-cell gap a jump pickup carries glass over
    gap3 = ('course T12 "gap"\nmusic fairway\nwidth 128\nball rubber\nuses pickups\nfloor rect 4 8 10 14 flat 4\n'
            'floor rect 10 8 30 14 flat 4\nstart 5 10\ngoal rect 30 8 32 14 flat 4\nclock 4 8\ntarget 60\n'
            'way 5 10\nway 31 10\npad glass 6 12\nprop jump 12 10 for 3\nhole rect 18 8 21 14\n')
    got = []
    for on in (False, True):
        B.TRAP_CHECK = on
        try:
            B.compile_course(gap3, "gap3.bbc")
            got.append("compiles")
        except B.CourseError as e:
            got.append("NO TRAP" if "NO TRAP" in str(e) else str(e)[:80])
    B.TRAP_CHECK = True
    if got[0] != "compiles" or got[1] not in ("NO TRAP", "compiles"):
        bad.append("NO TRAP off / on: %r" % got)
    # 13. TUBES (SPEC.md 148.58.26): drawn over a plain floor, the tube lays its own body
    tt = ('course TUB "Tubes"\nwidth 96\nball rubber\nmusic fairway\nuses tube\nfloor rect 4 4 24 20 flat 2\n'
          'start 5 5\ngoal rect 22 18 24 20 flat 2\nclock 21 17\ntarget 60\nway 5 5\nway 23 19\n')
    tb = S.new_shape("tube", 8, 8, 2.0)
    tb = dict(tb, ways=S.drag_way(tb["ways"], 1, 14, 8))
    tb = dict(tb, ways=S.add_leg(tb["ways"], "right", 3))
    tb = dict(tb, sub="drop", height=2.0, out="+y")
    if S.code(tb) != "tube drop 8 8 14 11 via 14 8 out +y height 2" or S.parse(S.code(tb).split()) != tb:
        bad.append("tube: %r" % S.code(tb))
    B.BLK_MAX, held = 1 << 30, B.BLK_MAX
    try:
        dt = E.Document(tt + S.code(tb) + "\n")
        dt.auto_band()                          # (the window's own fix: the picture's width and origin)
        c = B.compile_course(dt.text(), "tub.bbc", occluders=False)
        body = sorted(k for k, v in c.tiles.items() if v.kind == B.KIND_WALL)
        if body != [(9, 8), (10, 8), (11, 8), (12, 8), (13, 8), (14, 8), (14, 9), (14, 10)]:
            bad.append("tube: its body is %r" % body)
    except B.CourseError as e:
        bad.append("tube: refused: %s" % str(e)[:150])
    finally:
        B.BLK_MAX = held
    tl = dict(S.new_shape("tube", 8, 8, 2.0), sub="launch", speed=[192, 0, 300], height=2.5)    # a RAISED
    if S.code(tl) != "tube launch 8 8 12 8 speed 192 0 300 height 2.5" or S.parse(S.code(tl).split()) != tl \
            or S.code(dict(tl, height=None)) != "tube launch 8 8 12 8 speed 192 0 300":       # launch (148.12.3.3)
        bad.append("launch tube: %r" % S.code(tl))
    # 13b. a tube's pipe height (`body`, SPEC.md 148.58.33): the author's, and a drop's automatic one the lowest
    B.BLK_MAX, held = 1 << 30, B.BLK_MAX
    try:
        for tl_, want in (("tube keep 8 8 14 8 body 6", 12), ("tube drop 8 8 14 8 out +x height 2", 4 + 4 + 3),
                          ("tube launch 8 8 14 8 speed 64 0 100 height 2", 4 + 4 + 3)):   # (a RAISED launch's, as a
                                                                                       # drop's: 148.12.3.3)
            dt = E.Document(tt + tl_ + "\n")
            dt.auto_band()
            c = B.compile_course(dt.text(), "tb.bbc", occluders=False)
            zs = sorted({v.z0 for k, v in c.tiles.items() if v.kind == B.KIND_WALL})
            if zs != [want]:
                bad.append("tube body: %s laid at %r half units, wanted %d" % (tl_, zs, want))
    except B.CourseError as e:
        bad.append("tube body: refused: %s" % str(e)[:150])
    finally:
        B.BLK_MAX = held
    # 13d. a pipe's height a LEG and its column's depth (SPEC.md 148.12.3.5, 148.58.39)
    tl = dict(S.new_shape("tube", 8, 8, 2.0), ways=[[8, 8, None], [14, 8, None], [14, 11, None]])
    tl = S.set_leg_height(dict(tl, body=6.0), 1, 4.0)
    want = "tube keep 8 8 14 11 via 14 8 body 6 4"
    if S.code(tl) != want or S.parse(want.split()) != tl or S.leg_heights(tl) != [6.0, 4.0]:
        bad.append("leg heights: %r %r" % (S.code(tl), S.leg_heights(tl)))
    tl2 = dict(tl, ways=S.insert_point(tl["ways"], (11, 8)))        # (a point on leg 1: both its halves keep 6)
    if S.leg_heights(tl2) != [6.0, 6.0, 4.0] or S.code(dict(tl2, ways=S.axis_path(tl2["ways"]))) != want:
        bad.append("leg heights through a point added: %r" % S.code(tl2))
    ta = dict(tl, ways=S.axis_path([[8, 8, None], [14, 11, 4.0]]))   # (a corner axis_path inserts: leg 2 inherits)
    if S.leg_heights(dict(ta, body=6.0)) != [6.0, 6.0]:
        bad.append("leg heights through axis_path: %r" % S.leg_heights(ta))
    if S.code(dict(tl, body=5.0, ways=[[x, y, None] for x, y, _z in tl["ways"]])) != \
            "tube keep 8 8 14 11 via 14 8 body 5":
        bad.append("pipe height for every leg")
    B.BLK_MAX, held = 1 << 30, B.BLK_MAX
    try:
        dt = E.Document(tt + S.code(tl) + "\n")
        dt.auto_band()
        c = B.compile_course(dt.text(), "tl.bbc", occluders=False)
        zs = sorted((k, v.z0) for k, v in c.tiles.items() if v.kind == B.KIND_WALL)
        if zs != [((x, 8), 12) for x in range(9, 15)] + [((14, 9), 8), ((14, 10), 8)]:
            bad.append("leg heights laid: %r" % zs)
        gap = tt.replace("floor rect 4 4 24 20 flat 2\n", "floor rect 4 4 10 20 flat 2\nfloor rect 14 4 24 20 flat 2\n"
                         "floor rect 10 14 14 20 flat 2\n")
        for tl_, ok in (("tube keep 8 8 15 8 column 1", True), ("tube keep 8 8 14 11 via 14 8 column 1", False)):
            sh = S.parse(tl_.split())
            if S.code(sh) != tl_ or sh.get("column") != 1.0:
                bad.append("column: %r" % S.code(sh))
            dt = E.Document((gap if ok else tt) + tl_ + "\n")
            dt.auto_band()
            try:
                c = B.compile_course(dt.text(), "tc.bbc", occluders=False)
                got = c.floats.get((11, 8)) == 8
            except B.CourseError as e:
                got = "column hangs nothing" in str(e) and None
            if (got is True) != ok or (not ok and got is not None):
                bad.append("column %s: %r" % (tl_, got))
        # 13e (SPEC.md 148.12.3.6, 148.58.40): a column that stops two units or more over the floor is a pipe the
        # ball passes UNDER - the builder adds `uses archway` for it; one that stops under two units is refused
        dt = E.Document(tt + "tube keep 8 8 15 8 body 5 column 1\n")
        dt.auto_band()
        added = dt.auto_uses()
        c = B.compile_course(dt.text(), "tp.bbc", occluders=False)
        sl = c.tiles[(11, 8)]
        arc = sorted(p["at"] for p in c.props if p["kind"] == B.FK_ARCH)
        if "archway" not in added or sl.kind != B.KIND_FLOOR or sl.slab is None or sl.slab[0].z0 != 10 \
                or sl.slab[1] != 32 or arc != [(x, 8) for x in range(9, 15)]:
            bad.append("pipe under: %r %r %r" % (added, (sl.kind, sl.slab), arc))
        try:
            B.compile_course(tt.replace("uses tube", "uses tube archway") + "tube keep 8 8 15 8 body 4.5 column 1\n",
                             "tl.bbc", occluders=False)
            bad.append("pipe 1.5 units over the floor: compiled")
        except B.CourseError as e:
            if "a ball needs 2 units" not in str(e):
                bad.append("pipe 1.5 units over the floor: %s" % str(e)[:150])
        # 13f (SPEC.md 148.12.3.7): the tube's Walkable top - `top` read and written back by the shape editor, the
        # builder adding `uses archway` for it, every body cell an archway element with a TOP (the passable ones
        # two-level, +20 the pipe's top; the walls walkable, clearance -32768); without it no TOP anywhere
        tl_ = "tube keep 8 8 15 8 via 10 8 via 13 8 body 3 5 3 column 1 top"
        sh = S.parse(E.tokens(tl_))
        if sh is None or not sh.get("top") or S.code(sh) != tl_ or "top" in S.code(dict(sh, top=None)):
            bad.append("walkable top: %r" % (sh and S.code(sh)))
        dt = E.Document(tt + tl_ + "\n")
        dt.auto_band()
        added = dt.auto_uses()
        c = B.compile_course(dt.text(), "tw.bbc", occluders=False)
        tops = sorted((p["at"], p["clr"], p["top"]) for p in c.props if p["kind"] == B.FK_ARCH and "top" in p)
        want = sorted([((x, 8), 16, 20) for x in (11, 12, 13)] + [((x, 8), -32768, 12) for x in (9, 10, 14)])
        if "archway" not in added or tops != want:
            bad.append("walkable top: %r %r" % (added, tops))
        c = B.compile_course(dt.text().replace(" top\n", "\n"), "tn.bbc", occluders=False)
        if any("top" in p for p in c.props):
            bad.append("no walkable top: a TOP laid")
    except B.CourseError as e:
        bad.append("leg heights: refused: %s" % str(e)[:150])
    finally:
        B.BLK_MAX = held
    # 13c. what stands on ground rides with it (SPEC.md 148.58.34): wholly-on statements, and a rail split
    dr = E.Document('course T "t"\nwidth 64\nfloor rect 3 3 9 9 flat 4\nfloor rect 9 3 14 9 flat 4\n'
                    'guard rect 3 3 14 4 side -y\nprop bumper 5 5\nstart 4 4\ntube keep 4 6 11 6\n')
    whole, split = dr.riders((3, 3, 9, 9))
    if [c for _l, c in whole] != ["prop bumper 5 5", "start 4 4"] or \
            [(i, o) for _l, i, o in split] != [("guard rect 3 3 9 4 side -y", ["guard rect 9 3 14 4 side -y"])]:
        bad.append("riders: %r %r" % (whole, split))
    # 14. DRAFTS AND TRACES (SPEC.md 148.58.27)
    ap = S.axis_path([[6, 6, None], [9, 6, None], [12, 6, None], [12, 12, None], [15, 14, None]])
    if ap != [[6, 6, None], [12, 6, None], [12, 12, None], [15, 12, None], [15, 14, None]]:
        bad.append("axis_path: %r" % ap)
    ip = S.insert_point([[8, 8, None], [15, 8, None]], (15, 12))
    if ip != [[8, 8, None], [15, 8, None], [15, 12, None]]:
        bad.append("insert_point past the end: %r" % ip)
    tr = dict(S.new_shape("tube", 6, 6, 2.0), ways=S.axis_path([[6, 6, None], [12, 12, None]]))
    try:
        dt = E.Document(tt + S.code(tr) + "\n")
        dt.auto_band()
        B.BLK_MAX, held = 1 << 30, B.BLK_MAX
        try:
            B.compile_course(dt.text(), "tr.bbc", occluders=False)
        finally:
            B.BLK_MAX = held
    except B.CourseError as e:
        bad.append("a traced tube: %s" % str(e)[:150])
    # 15. A GUARD RAIL is one of the parts on the cells along its edge (SPEC.md 148.58.28, 148.35): MILL's start floor
    an = E.Document.load(os.path.join(ROOT, "apps", "bonanza", "courses", "mill.bbc")).analysis()
    md = E.Document.load(os.path.join(ROOT, "apps", "bonanza", "courses", "mill.bbc"))
    if not any(md.statement(l_).kind == "surface" for l_ in E.at_cell(an, (13, 16))):
        bad.append("at_cell: MILL's bounce paint at (13, 16) is not offered: %r" % E.at_cell(an, (13, 16)))
    if not any(md.statement(l_).kind == "guard" for l_ in E.at_cell(an, (12, 12))):   # (whichever rail the
        bad.append("at_cell: MILL's start-floor rail is not offered at (12, 12): %r" % (   # owner's MILL has there)
            E.at_cell(an, (12, 12)),))
    # 16. THE OCCLUDER VIEW (SPEC.md 148.58.32): a wall in front of a floor cuts a record over the floor behind it,
    # which the job names (its owner the wall, the cells whose ball it hides, the flags it sets); a noocclude over
    # every cell it hides (set_noocclude) and it is not cut; taken out again, it is
    occ_course = (FLAG % ("", "")).replace("checkpoint 6 5\n", "")
    try:
        B.BLK_MAX, held = 1 << 30, B.BLK_MAX
        try:
            c = B.compile_course(occ_course, "occ.bbc", occluders=True)
            od = J.occ_data(c)
            wall = [r for r in od["records"] if r["own"] and 7 <= r["own"][0][0] <= 9 and 6 <= r["own"][0][1] <= 7
                    and r["needs"]]
            behind = [r for r in wall if any(3 <= x <= 12 and 3 <= y <= 7 and x + y < 7 + 6 for x, y in r["needs"])
                      and not {tuple(n) for n in r["needs"]} & {(4, 4), (12, 4)}]   # (a FLOOR cell behind it)
            if not behind:
                bad.append("occ view: no record of the wall hides a cell behind it (%d records)" % len(od["records"]))
            else:
                r0 = behind[0]
                if not set(map(tuple, r0["needs"])) <= {(x, y) for x, y, _f in od["cells"]}:
                    bad.append("occ view: a cell record %d hides is not flagged: %r" % (r0["id"], r0["needs"]))
                pix0 = {(x, y_) for y_, x0_, x1_ in r0["runs"] for x in range(x0_, x1_ + 1)}
                do = E.Document(occ_course)
                added, _rm, refused = do.set_noocclude(add=r0["needs"])
                if not added or refused or "noocclude" not in do.text():
                    bad.append("occ view: set_noocclude wrote nothing: %r" % do.text()[-120:])
                c2 = B.compile_course(do.text(), "occ.bbc", occluders=True)
                still = [r for r in J.occ_data(c2)["records"]
                         if pix0 & {(x, y_) for y_, x0_, x1_ in r["runs"] for x in range(x0_, x1_ + 1)}
                         and set(map(tuple, r["needs"])) & set(map(tuple, r0["needs"]))]
                if still:
                    bad.append("occ view: noocclude over %r left record(s) %r over its pixels" % (
                        r0["needs"], [r["id"] for r in still]))
                do.set_noocclude(remove=r0["needs"])
                if "noocclude" in do.text() or do.text() != occ_course:
                    bad.append("occ view: noocclude taken out leaves %r" % do.text()[-120:])
                if (4, 4) not in do.set_noocclude(add=[(4, 4)])[2]:
                    bad.append("occ view: noocclude on the start was not refused")
            bad += occ_ship_check(c, od, occ_course)     # 21. what ships (SPEC.md 148.58.44)
            bad += masks_check(occ_course)               # 22. over 256 masks (148.58.45)
            bad += partial_check(occ_course)             # 23. the cut shown on a refusal (148.58.46)
            bad += multi_check(c, od, occ_course)        # 24. several at once (148.58.47)
        finally:
            B.BLK_MAX = held
    except B.CourseError as e:
        bad.append("occ view: refused: %s" % str(e)[:150])
    bad += stranded_check()
    bad += mouth_check()
    bad += route_check()
    bad += course_tab_check()
    bad += route_lint_check()
    bad += stats_check()
    bad += kit_view_check()
    bad += diag_check()                             # 29. diagonals and corners (148.58.53)
    bad += copymove_check()                         # 30. the course moved over, several moved, copy and paste
    bad += telemove_check()                         # 148.58.93: a teleport's pads move, its exit stays
    bad += refusals_check()                         # 31. nothing undone behind the author's back (148.58.62)
    for b_ in bad:
        print("FAIL " + b_)
    print("t_bbedit: %d courses, %s" % (len(courses), "%d problem(s)" % len(bad) if bad else "ok"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
