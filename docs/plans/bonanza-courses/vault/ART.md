# TREASURE VAULT: art (2026-12-03, in the course; the owner may strike any piece)

*The course is the owner's own layout, drawn in the Builder: the hidden room behind CLOCKWORK KEEP's treasury
(its exit 1, `hidden`). Nothing of it moved: no floor, wall, prop, route, clock or heart. This step added FOUR
`art` lines at the END of `apps/bonanza/courses/vault.bbc`, under a comment, a line a piece: deleting a line
strikes its piece. [art.py](art.py) is the artwork's SOURCE, with [../artkit.py](../artkit.py) the kit; the
`vault_*.bba` files it writes are committed. Looked at in the tool's own picture on both cards, never on an
emulator.*

    python3 docs/plans/bonanza-courses/vault/art.py              # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/vault/art.py --check      # ...compile, and check the lines and the clear places
    python3 docs/plans/bonanza-courses/vault/art.py --png DIR    # ...and write DIR/art-pieces.png and picture-*.png

![the course, the tool's own picture](picture-cga.png)

[picture-herc.png](picture-herc.png) is the Hercules.

## The pieces

![the door, the alcoves, the hoard, the crown - CGA over Hercules](art-pieces.png)

The vault is CGA palette 0: red walls (solid on the left faces, a red and black dither on the right), a yellow
and green chequered floor. GOLD is the yellow, its shade the red, and every form has a black edge. On the
Hercules green and red are one grey checker and yellow is white, so each piece reads there as white gold with
black lines on the walls' grey; colour carries nothing a piece needs.

Every line is in the WORLD form (SPEC.md 141.58.89), so the pieces stay on the course whatever the picture's
origin does; at this tree the course compiles at X0 288, Y0 92.

| piece | file | where | why it earned its place |
|---|---|---|---|
| the STRONGROOM DOOR | `vault_door.bba`, 38 x 42 | painted on the back-right wall of pillars - the +y faces of the row `wall tile 3..11 4`, centred on the joint of (7, 4) and (8, 4) at height 11.75 (9.4 - 14.1), above the high platform (7 - 9, 7) and below the lowest pillar top (15) | the one thing that says VAULT at a glance: a round door, gold, a bolted rim, a red bevel, a four-spoked wheel and two hinges. It is drawn ON the face's plane (sheared as the faces are), so it reads as set into the wall. The leaf is gold rather than steel because a green or red leaf is the wall's own grey on the Hercules |
| the ALCOVES | `vault_alcoves.bba`, 110 x 76 (four alcoves, one file) | painted on the back-left wall - the +x faces of pillars (3, 6), (3, 8), (3, 10) and (3, 12), their sills at height 9.5; the clock at (10, 14) is far below them | four arched niches in the wall, black inside with a gold lip and sill: a pyramid of gold bars (3, 2, 1) in two, a heap of coins in the other two. They turn a blank wall of pillars into the vault's shelving |
| the HOARD | `vault_hoard.bba`, 42 x 42 | stands ON (18, 13) (`on 18 13`, SPEC.md 141.58.88), the arena's east corner under the walkway (17 - 18, 12): no heart, prop, way or route uses it | an open chest heaped with coins against the walkway's face, coins and a green gem spilled before it, glints over it: CLOCKWORK KEEP's treasury chest (keep/treasure.py) in this palette, so the room the secret exit leads to is the same treasure. KEEP's heap of coins round the chest's foot was tried and dropped: on one cell the box hides it and what showed read as a face |
| the CROWN | `vault_crown.bba`, 30 x 24 | on the top of the corner pillar (4, 4), height 16: the vault's highest point, the void behind it, no ball near it | a small gold crown with red and green jewels, two glints: the thing on top of the room, as the castle's pennant is |

Art has no depth of its own (SPEC.md 141.23.2): the door and the alcoves are part of the faces they are
painted on, the hoard part of its floor cell (the cells in front of it keep their own pixels), and the ball is
drawn over the crown and the glints.

**The places the play needs are left bare**, and `art.py --check` says so: no art pixel lies on the top of a
heart's cell ((12, 14), (14, 14), (12, 16), (14, 16), the hidden (9, 11) and (7, 15), and (8, 7)), the clock's
(10, 14), the spring's (7, 14), the jump pickup's (13, 7), the start's (16, 18) or the goal's four.

**Nothing moved.** The clock and the four centre hearts are where the owner put them; no piece needed them
elsewhere.

## What it costs (MEASURED: compiles of the course in this step)

Without the song, so that the rows compare with castle's (the song and the clocks' frames are other steps of
the same day, made in parallel):

| | part in RAM | blocks | masks (of 256) | LZ4 | LZB |
|---|---|---|---|---|---|
| as it came (no art) | 16,241 | 231 | 57 | 3,820 | 3,139 |
| + the door alone | 16,625 (+384) | 255 | 57 | 4,174 (+354) | 3,453 |
| + the alcoves alone | 16,449 (+208) | 244 | 57 | 4,005 (+185) | 3,288 |
| + the hoard alone | 16,529 (+288) | 249 | 57 | 4,074 (+254) | 3,355 |
| + the crown alone | 16,353 (+112) | 238 | 57 | 3,905 (+85) | 3,215 |
| **+ the four pieces** | **17,217 (+976)** | **292** | **57** | **4,713 (+893)** | **3,902** |

The step is **+976 bytes of RAM, no mask, +893 bytes of LZ4**: 61 new picture blocks (16 bytes of RAM each).
No occluder record or mask moved (267 records, 57 masks, before and after). The door is the dearest and the
first to strike if bytes are wanted; it was drawn at radius 22 first (+499 LZ4) and cut to 19 (+354), which
still reads on both cards.

The whole course as `bbcourse.py -o` builds it, song included (`music fairway`, as the course came):

| | part in RAM | LZ4 (budget 6,275 for a 30 s course) | route demo |
|---|---|---|---|
| before | 17,095 | 4,351 | 18 bytes, 35 steps, COMPLETE |
| after | 18,071 | 5,244: **1,031 under** the budget | 18 bytes, 35 steps, COMPLETE |

A song of its own and framed clocks will spend some of that 1,031 (CASTLE CLIMB's beacon clocks were +660 LZ4,
its song +561); the budget is reported, not refused (SPEC.md 141.27.5).

## The warnings (the same before and after)

No new warning and no new refusal. The one report is the layout's: the spring at (7, 14) is BELOW
(136 px, 0 seen; accepted), under (8, 15) and (8, 16). The route: the ball over half hidden on 0 steps.

## Not done, and why

- **A vault-door motif on more faces, gold bars along the pillars' feet**: the pillars' feet stand in the void
  behind the floor's edge, so a heap there floats; and a second door says nothing the first does not.
- **Coins on the open floor**: the arena is play space and the hearts are in it; one dead corner carries the
  hoard.
- **Words** ("VAULT"): the door is the word.
