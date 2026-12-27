# EIGHT WAYS on a CGA and a Hercules

`python3 scards.py` paints and cuts everything (about 50 s; the same bytes each time) and writes this file's tables; `python3 scards.py plate` is the two plates alone (7 s);
`python3 sfit.py` prices it. Positions are `../model/olayout.py`'s, and how his arms run is `../eightways.py`'s `ARMS`, read from there: if either changes, run it again.
**Nothing here has run in the engine or been timed.** Stills only, at a tube's shape.

![the CGA](out/ew-cga-play.png)
![the Hercules](out/ew-herc-play.png)

| file | what |
|---|---|
| `spen.py` | the pens: shapes as distances, one fill for each card |
| `scards.py` | what stands still, the palettes; runs the rest |
| `sprops.py` | all that changes: the poses, the loose things, and `DROP`, what goes first |
| `sbuild.py` | cuts, checks, packs, writes, prices; the sheets |
| `out/ew-cga-plate.png`, `ew-herc-plate.png` | 320 x 640 in four colours, 640 x 1000 in one bit: every prop in its first pose, the displays blank |
| `out/ew-props.json`, `out/props/<id>-<card>.png` | a record a prop and its strip, `tools/ffesc.py` `card_prop`'s form; loose things as `tools/ffk640.py` `loose_pics` wants them (a hole is 4 on the CGA, 2 on the Hercules), but for `origin`, which says a picture's two offsets outright. `props/CONTACT-<card>.png` is all of them |
| `out/ew-*-play.png`, `ew-*-ball.png`, `ew-faces.png`, `ew-cga-sets.png` | to look at: four views in play, a ball at sixteen places, ten of his faces, the CGA's six moods |

There is no cover layer: nothing on this table lies over a ball.

## The two pictures

**CGA: cyan, red and white on BLUE** (3D8h 2Eh, 3D9h 31h). Event Horizon has the same three on black. The background is the low four bits of 3D9h, and here it is blue: so the deep sea, which is half the table, is
colour 0, costs not a pixel, and every dark line is navy. Cyan is the sky and the shallows, red is his skin, and white is cloud, foam, paper and fins. What was looked at and left: green, red and yellow, which gives a real
orange but a green sky and no white; and black, on which the sea is a hole.

**Hercules: a grey day over a black sea.** The sky is one dot in four, on a slant so that it makes no stripes; clouds, birds, fins and ball are solid on it. He is half tone in a black line, and only his eyes, the lids and the suckers are lighter. White sky
was tried and is prettier as a still, but everything that moves there is white too.

| material | CGA | Hercules |
|---|---|---|
| him | 2, a chequer of 2 and 0 along the side from the sun | half tone, a quarter there |
| cliff, hat | a chequer of 3 and 2: sand | half tone, lit edges |
| cloud, pelican, gulls, fins | 3 in a line of 0 | solid in a black line |
| sky; deep sea | 1; 0 | one dot in four; black |
| what the ball meets under water | a clean line of 1, sand's of 3 | a clean white line |
| wood, cabinet, wreck | 2 | half tone |

**The light in the water** is in four steps down to line 354 and four shafts; under those the sea is empty. The fins are whichever of eight liveries four colours allow; his own two are the plainest and the whitest.

| plate | raw | zlib-9 | LZ4, `tools/os88lz.py` | ESCAPEMENT's zlib-9 / LZ4 |
|---|---|---|---|---|
| CGA | 51,200 | **15,152** | 19,438 | 18,437 / 23,890 |
| Hercules, in two halves | 80,000 | **23,352** | 29,837 | 32,588 / 41,333 |

**The Hercules's two claims can part at line 808** and nowhere else under 819: every box is whole there. Only the spout crosses it, and is drawn a length at a time.

## The ball must be found

![the ball](out/ew-cga-ball.png)

It crosses his head all game, and white clouds, a cyan sky and a blue sea. A dozen were tried at the same sixteen places. A beach ball of red and white is lost on him, over his eye above all; so is
anything with one ring. **What works is a light line outside, a dark line inside it, and a face half light and half dark**: over white one sees the dark, over the sea the light, over his skin both. The red band is for company. The table has no ball yet;
the one in these pictures is a stand-in of that kind, and the rule is what matters. The plate helps: his freckles are small, six and not nine, for a big ring of them looked like a ball.

## The parts that change

![him](out/ew-faces.png)

Forty-seven boxes and ten loose things, 198 pictures. The first pose is the plate; it is the state a game begins in: no fin won but his own two, a full breath, every other lamp dark.

- **His eyes are two boxes and his mouth a third**, so 14 pictures an eye and 6 mouths make some thousand faces, and he can wink. It is two thirds of what 14 whole faces would be, and a look writes only the eyes. `none` is all three while he is under the board.
- **Under the board** (`peek`): two steps down, then his face, looking left or right.
- **Every one who can be struck has a picture for it**: the pelican's goes to his pouch, the boy's hat jumps, the moray is wide-eyed, the diver throws up his hands, a gull has one wing up and one down.
- **The pelican** stands in the plate, body and all; head, neck and pouch are the box. Three sizes of breath, the last with a red cheek. `pelfin` is the fin on his foot.
- **The boy's legs** are a box of their own: two poses of a swing, with two fins and with one.
- **The clam**'s lower half never moves. `half` is on its way shut.
- **The gulls** are 32 across, wings first: three heights of a beat, dark ends (on the Hercules a bar, for its sky is dark). There is one face for all three; which is lit is said by three lamps on the airship's flank, and not on the birds.
- **The thief** is the gull in a mask with the ice cream under him.
- **The diver** is 32 across, not 54: his fins and mask are what carries him. `x` is with one fin left.

**Loose things stand on a whole byte, four pixels**, as every loose thing on these cards. A gull goes 33 pixels a second in some 12 moves, so it would go by 4 or by none. A second copy of the gulls and the thief two pixels on is 2,464
bytes on the CGA and 3,792 on the Hercules; it is not in the set. **Wider than 32**: `ffloose.inc`'s writer has room for four words a line (`FFLO_MAXW`) and `loose_pics` takes 16, 24 or 32 pixels. A gull of 48 in two pieces is half as many bytes again and six slots
where the engine has five for everything (`FFLO_MAX`). So all of it is drawn in 32.

**Slots at once**: three gulls (one may be the thief), the diver or the shoal, and one between the bottle, the crest, the spray, the jet, the cone and the drop. Five, which is what there is.

### What it takes

Budgets by [FLIPPER-MEMORY-2026-12-27](../../../../reports/FLIPPER-MEMORY-2026-12-27.md): a CGA 65,535 bytes, one claim; a Hercules 102,400 if its ball is shifted as it is drawn (its change C), 33,792 if not. Loose things are picture and mask.

<!-- sets: scards.py writes it -->
| what it is in | room | kept | boxes, loose | what goes, in this order |
|---|---|---|---|---|
| `cga`: CGA, each pose its own | 65535 | **62210** | 53402, 8808 | **nothing: the full set** |
| `cga-whole`: CGA, whole boxes | 65535 | **65178** | 56370, 8808 | sun (all), clam half, swell in1, fin_left4 down1, fin_right4 down1, fin_left3 up1, fin_right3 up1, pelican puff2, boatfin glint, splat land, peek b, eyes downleft, eyes downright, fin_left2 up1, fin_right2 up1, eye e1 |
| `herc`: Hercules, each pose its own | 102400 | **99808** | 86056, 13752 | **nothing: the full set** |
| `herc-whole`: Hercules, whole boxes | 102400 | **102352** | 88600, 13752 | sun (all), clam half, swell in1, fin_left4 down1, fin_right4 down1, fin_left3 up1, fin_right3 up1, pelican puff2, boatfin glint, splat land, peek b, eyes downleft, eyes downright, fin_left2 up1, fin_right2 up1, eye e1, eyes sour |
| `herc33`: Hercules, each pose its own | 33792 | **31252** | 29424, 1828 | sun (all), clam half, swell in1, fin_left4 down1, fin_right4 down1, fin_left3 up1, fin_right3 up1, pelican puff2, boatfin glint, splat land, peek b, eyes downleft, eyes downright, fin_left2 up1, fin_right2 up1, eye e1, eyes sour, shoal l1, shoal r1, boy fed, thief thief1, pelican fed, crab (all), legs twob, legs oneb, surf_l b, surf_r b, eyes cross, bulbs_top (all), bulbs_foot (all), spray s1, jet j1, bottle b1, crest (all), mouth grit, eyes upleft, eyes upright, swell in2, fin_left up1, fin_right up1, fin_left down1, fin_right down1, pelican puff1, moray in, splat run, clam pearl, swell (all), eye (all), splat (all), drop (all), cone (all), boy nod, peek a, diver l1x, diver r1x, diver l1, diver r1, mouth o, eyes shut, jet (all), surf_m (all), thief thief2, gull g1, legs (all), shoal (all), peek (all), eyes wide, pelican puff3, spray (all), surf_l (all), surf_r (all), boy cheer, bottle (all), thief (all), clam bare, boatfin (all), mouth (all), pelican throw, eyes (all), clam (all), diver (all), moray (all), boy (all), pelican (all) |
| `herc33-whole`: Hercules, whole boxes | 33792 | **34504** | 34324, 180 | sun (all), clam half, swell in1, fin_left4 down1, fin_right4 down1, fin_left3 up1, fin_right3 up1, pelican puff2, boatfin glint, splat land, peek b, eyes downleft, eyes downright, fin_left2 up1, fin_right2 up1, eye e1, eyes sour, shoal l1, shoal r1, boy fed, thief thief1, pelican fed, crab (all), legs twob, legs oneb, surf_l b, surf_r b, eyes cross, bulbs_top (all), bulbs_foot (all), spray s1, jet j1, bottle b1, crest (all), mouth grit, eyes upleft, eyes upright, swell in2, fin_left up1, fin_right up1, fin_left down1, fin_right down1, pelican puff1, moray in, splat run, clam pearl, swell (all), eye (all), splat (all), drop (all), cone (all), boy nod, peek a, diver l1x, diver r1x, diver l1, diver r1, mouth o, eyes shut, jet (all), surf_m (all), thief thief2, gull g1, legs (all), shoal (all), peek (all), eyes wide, pelican puff3, spray (all), surf_l (all), surf_r (all), boy cheer, bottle (all), thief (all), clam bare, boatfin (all), mouth (all), pelican throw, eyes (all), clam (all), diver (all), moray (all), boy (all), pelican (all), gull (all), breath (all), push (all) |
<!-- end of the sets -->

**"Each pose its own" is one change to the engine, and it is what lets every state in.** A box's first pose is kept whole, and of every other only the scroll rows it changes; the engine has a pose's first and last line already
(FLIPPER-SPEC 13, "a pair of bytes a pose"), and uses it for what is copied, not for what is kept. A change is then the first pose's rows over the last one's, and the new one's rows. It saves 14KB on a CGA and 21KB on a Hercules, most of it in the fins. Section 16.4 says the same of Event Horizon's.

**Without it** a CGA gives up the sun's turning, the fins' half way places but for his own two, two of the looks downward, and a few steps of others: no one who reacts stops doing so. A Hercules the same and the eye's half way.

**33KB is not this table.** The eight fins alone are most of it: what is left is who is won and lost, the pelican and the gulls, and Ocho never moves his eyes. For a Hercules at 454KB the ball's change C has to come first.

### The set

<!-- table: scards.py writes it -->
| part | what moves it | poses | box | CGA | Hercules | how often it changes |
|---|---|---|---|---|---|---|
| `fin_left` | the fin's place, the nearest | rest up1 up2 down1 down2 | 84, 289: 60 x 78 | 5700 | 9000 | every stroke |
| `fin_right` | the fin's place, the nearest | rest up1 up2 down1 down2 | 176, 289: 60 x 78 | 5700 | 9000 | every stroke |
| `fin_left2` | the fin's place, the nearest; bare till it is won | bare rest up1 up2 | 52, 179: 64 x 55 | 3456 | 5376 | every stroke |
| `fin_right2` | the fin's place, the nearest; bare till it is won | bare rest up1 up2 | 204, 179: 64 x 55 | 3456 | 5376 | every stroke |
| `fin_left3` | the fin's place, the nearest; bare till it is won | bare rest up1 up2 | 60, 82: 52 x 47 | 2392 | 3744 | every stroke |
| `fin_right3` | the fin's place, the nearest; bare till it is won | bare rest up1 up2 | 224, 61: 52 x 50 | 2392 | 3952 | every stroke |
| `fin_left4` | the fin's place, the nearest; bare till it is won | bare rest down1 down2 | 8, 466: 60 x 52 | 2880 | 4800 | every stroke |
| `fin_right4` | the fin's place, the nearest; bare till it is won | bare rest down1 down2 | 252, 469: 64 x 47 | 2816 | 4608 | every stroke |
| `eye_l` | where the ball is; how he takes it | calm left right up upleft upright downleft downright shut wide cross sour glad none | 116, 243: 40 x 32 | 4200 | 6720 | a look when the ball is somewhere else: 1 to 4 a second |
| `eye_r` | where the ball is; how he takes it | calm left right up upleft upright downleft downright shut wide cross sour glad none | 164, 243: 40 x 32 | 4200 | 6720 | a look when the ball is somewhere else: 1 to 4 a second |
| `mouth` | with his eyes | wry smile grin o grit none | 140, 276: 40 x 14 | 840 | 1200 | with a feeling |
| `pelican` | EV PELICAN, the pull, LAUNCH | idle puff1 puff2 puff3 throw flinch fed | 20, 130: 80 x 50 | 7000 | 10640 | a serve; when he is hit |
| `pelfin` | his fin is won | on off | 12, 194: 28 x 30 | 364 | 616 | once a round |
| `boy` | EV BOY; HANG EIGHT | idle nod hit cheer fed | 208, 112: 64 x 46 | 3680 | 5100 | nods every 9 s; when he is hit |
| `legs` | his fin is won; he swings them | two twob one oneb | 224, 156: 36 x 24 | 792 | 1296 | every second or so |
| `clam` | EV SHUT; the fin is won; the pearl is there | fin bare pearl half shut | 12, 522: 88 x 43 | 4620 | 7040 | when something falls in |
| `moray` | EV MORAY; the paddle is won | out in hit bare | 252, 517: 68 x 45 | 2856 | 4624 | ducks every 7 s; when he is hit |
| `boatfin` | the duck fin is won; gold | fin gold glint none | 244, 566: 32 x 32 | 840 | 1536 | now and then |
| `finlamp0` | fin 2 is won | off on | 112, 484: 16 x 11 | 80 | 128 | now and then |
| `finlamp1` | fin 3 is won | off on | 128, 484: 16 x 11 | 80 | 128 | now and then |
| `finlamp2` | fin 4 is won | off on | 144, 484: 16 x 11 | 80 | 128 | now and then |
| `finlamp3` | fin 5 is won | off on | 160, 484: 16 x 11 | 80 | 128 | now and then |
| `finlamp4` | fin 6 is won | off on | 176, 484: 16 x 11 | 80 | 128 | now and then |
| `finlamp5` | fin 7 is won | off on | 192, 484: 16 x 11 | 80 | 128 | now and then |
| `breath0` | breath left > 0 | on off | 112, 535: 12 x 14 | 72 | 120 | one a second under water |
| `breath1` | breath left > 1 | on off | 124, 538: 12 x 12 | 72 | 96 | one a second under water |
| `breath2` | breath left > 2 | on off | 136, 538: 12 x 11 | 60 | 96 | one a second under water |
| `breath3` | breath left > 3 | on off | 148, 535: 12 x 12 | 60 | 96 | one a second under water |
| `breath4` | breath left > 4 | on off | 160, 533: 12 x 14 | 48 | 120 | one a second under water |
| `breath5` | breath left > 5 | on off | 172, 535: 12 x 12 | 60 | 96 | one a second under water |
| `breath6` | breath left > 6 | on off | 184, 538: 12 x 11 | 60 | 96 | one a second under water |
| `breath7` | breath left > 7 | on off | 196, 538: 12 x 11 | 60 | 96 | one a second under water |
| `gull0` | gull 0 is lit | off on | 240, 17: 16 x 12 | 64 | 128 | when one is hit |
| `gull1` | gull 1 is lit | off on | 240, 30: 16 x 12 | 80 | 128 | when one is hit |
| `gull2` | gull 2 is lit | off on | 240, 41: 16 x 11 | 80 | 128 | when one is hit |
| `push` | the push is ready | off on | 148, 494: 24 x 12 | 96 | 192 | when it is used and when it is back |
| `peek` | the ball is deep | none a b l r | 144, 323: 32 x 34 | 1200 | 2080 | a step every other image |
| `splat` | a gull let go | none land sit run | 140, 210: 36 x 34 | 1024 | 1872 | once in 80 s at most |
| `swell` | a wave: how far it has come | calm in1 in2 in3 | 12, 269: 52 x 34 | 1664 | 2704 | three steps in 2.6 s, every 25 s |
| `surf_l` | always; a wave is here | a b white | 44, 302: 20 x 11 | 96 | 240 | 1 a second |
| `surf_m` | always; a wave is here | a white | 144, 305: 32 x 8 | 96 | 192 | 1 a second |
| `surf_r` | always; a wave is here | a b white | 256, 302: 20 x 11 | 96 | 240 | 1 a second |
| `sun` | always | r0 r1 | 12, 12: 52 x 53 | 1248 | 2080 | 2 a second |
| `bulbs_top` | HANG EIGHT, a SUNDAY SET | b0 b1 | 96, 5: 148 x 6 | 288 | 592 | 6 a second then |
| `bulbs_foot` | HANG EIGHT, a SUNDAY SET | b0 b1 | 96, 61: 120 x 6 | 240 | 480 | 6 a second then |
| `car` | HANG EIGHT; the ball is in it | shut open in | 148, 74: 40 x 24 | 660 | 1080 | a mode |
| `crab` | the ball is at his edge | c0 c1 | 272, 282: 36 x 8 | 128 | 216 | now and then |
| `eye` | EV KNOCK; the spout | e0 e1 e2 | 132, 598: 68 x 28 | 1428 | 2040 | when it is knocked |
| `gull` | the three of them; EV GULL | g0 g1 g2 hit | loose, 32 x 30 | 1328 | 2048 | one of the three an image, in turn |
| `thief` | one of the three, in a mask | thief0 thief1 thief2 | loose, 32 x 27 | 1136 | 1744 | the same |
| `diver` | the diver; x: he has one fin left | l0 l1 l0x l1x r0 r1 r0x r1x hitl hitr | loose, 32 x 24 | 2880 | 4576 | 4 kicks a second, 17 moves |
| `shoal` | the shoal, when there is no diver in the lane | l0 l1 r0 r1 | loose, 32 x 27 | 1632 | 2560 | the same |
| `bottle` | a message | b0 b1 | loose, 24 x 13 | 288 | 420 | as it drifts |
| `crest` | under a ridden ball | r l | loose, 32 x 14 | 448 | 704 | a ride |
| `spray` | SPLASH, SURFACE, DUNK | s0 s1 | loose, 32 x 14 | 384 | 608 | 0.2 s as the ball goes through |
| `jet` | the spout | j0 j1 | loose, 16 x 26 | 408 | 624 | half a second |
| `cone` | stop thief: dropped | cone | loose, 16 x 14 | 112 | 176 | once |
| `drop` | let go | drop | loose, 16 x 9 | 72 | 112 | once |
| `flat` | out of breath | flat | loose, 24 x 10 | 120 | 180 | all the way down |
| **all, boxes whole** | | | | **76452** | **121076** | |
<!-- end of the table -->

## What stands for the palette

A VGA moves the water, the waves and the lamps by its colours. Here:

| what | CGA | Hercules | rows of the view |
|---|---|---|---|
| **a wave comes in**: the far sea left of him, a white line at three places (`swell`) | 1,664 bytes | 2,704 | 16; 13 |
| **it is here**: the waterline goes white in three places, by the rocks, over his board, by the sand (`surf_l`, `m`, `r`) | 288 | 672 | 4 |
| ...and the light goes down after it: the sea's own colour goes from blue to light blue, half a second | two OUTs | - | none |
| ...and the view lifts, as on the VGA | - | - | the camera's |
| **the surface drifts**: `surf_l` and `surf_r`, a pose a second | in the above | | 4 |
| **the sun**: long rays and short change places, twice a second | 1,248 | 2,080 | 24; 20 |
| **HANG EIGHT**: he is pink, and the sea blue and purple by turns with the beat | two OUTs a beat | - | none |
| ...and on both: his `glad` eyes and `grin`, the boy's `cheer`, the bulbs round the sign two by two (`bulbs_top`, `bulbs_foot`), the six fins' lamps blinking | 528 | 1,072 | 2 each |
| **SUNDAY SET**: a purple sea; the gulls' three lamps going round | two OUTs | - | |
| **flat, the game over**: the dark set | two OUTs | - | |
| lamps: six fins; eight breaths; three gulls; PUSH | 480, 492, 224, 96 | 768, 816, 384, 192 | 3 to 6 |

![the moods](out/ew-cga-sets.png)

| mood (`cga_sets`) | 3D8h | 3D9h |
|---|---|---|
| day | 2Eh | 31h |
| a wave is here | 2Eh | 39h |
| SUNDAY SET | 2Eh | 35h |
| HANG EIGHT, its two beats | 2Ah | 31h, 35h |
| flat, the game over | 2Eh | 21h |

**The far sea at his right cannot be seen**, for his board's end is in front of it, so a wave comes in on the left alone. On a Hercules, with no colour to help, the line, the white water and the camera's lift are all there is.

## What the engine and the table's tool have to give

1. **Each pose its own rows**, above, or the shorter set: `sets` in the JSON has both, pose by pose.
2. **A background that is not black.** `FFV_CSET` writes the whole of 3D9h, so on a CGA it is there now. **On an EGA it is not**: `ff6845.inc` `ffv_epal` writes registers 1 to 3, always cyan, red and white. It has to write register 0 as well, and
   take the mood's colours. The CGA module's start writes 30h before the table's own pair is told: a black sea for an image or so.
3. The displays are drawn on colour 0, so on a CGA their glass is blue.
4. The three boxes of a face are to be told in one image. No box is told while its place is under a fin's: none meet, on either card.
5. `tools/ffesc.py`'s `boxed` was given every box and says the same bytes as here. Loose things want `loose_pics`' five values from `origin` and the strip.

## Checked in every run

A box's first pose is the plate, exactly; every other pose is the table painted again with the thing in it, so what lies over it does so in all of them and nothing of another pose can stay; two poses of a thing differ by six pixels or more; **no two boxes meet**, on either
card; no loose picture is wider than 32 pixels; no more than 104 sprites. `sfit.py` fails if the full set is over its room.

## What is weak

- **The busiest screen is the shoulder of the cliff**: pelican, arm, coil and blue fin within 60 pixels.
- **The duck fin** and the one in the wreck are a white fin with a red mark. In the wreck it is small.
- On the Hercules the thief's mask is a black bar across a head of 7 pixels; the ice cream under him says it.
- A struck gull is known by its shape and not by its face.
- `crab` is only his claws, and the urchins stand still: neither shows that it has hold of a ball.
- The breaths are round, 11 pixels to the ball's 16, in a row where the ball often is. They do not move, and the ball does.
- The Hercules's gulls over a white cloud are a black line alone.
- How strong a red mass that size is on a real tube, and how a quarter tone sky scrolls on one, no still can say.
