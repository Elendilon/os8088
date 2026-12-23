# RasterRoll - a platformer engine for a 286 and a VGA

**Status (2026-12-23): a plan. No engine code exists.** Two ideas it stands on
have been checked by a host model (`rasterroll/rasmodel.py`); nothing has run
on a machine. Branch `rasterroll`, cut from `floppy-flipper` at `21a92bb6`
because that game is this tree's nearest reference for a scrolled VGA picture
and palette animation. This is not Floppy Flipper work, and it is not a game:
it is the engine other people's games are built on.

**How to read the numbers.** *[measured]* names its source. *[model]* is the
host model's. *[estimate]* is measured unit costs times counted bytes, plus
guessed loop overhead; section 13's probes replace those before anything
depends on them.

![One painted world at two camera positions, and its raw indices](rasterroll/parallax.png)

*Left and middle: the same painted world, the camera 32 pixels apart. The
columns have moved half as far as the platforms, and only the palette changed.
Right: the indices underneath. `rasterroll/parallax.gif` is it moving.*

## 1. The answer on one screen

- **The target sets the design.** On the owner's real 286 (16 MHz, PVGA1A) a
  byte to video memory costs 1.15 to 1.22 us whether it goes as a byte or half
  a word, and a latch copy moves 4 pixels in 2.13 us *[measured:
  VIDBENCH-PVGA286-2026-10-08]*. Redrawing the view would take 69 ms from RAM or
  30 by the latches; a frame at 35 a second is 28.5. So **the picture is scrolled
  by the card, and only what changed is drawn.**
- **Parallax is mostly palette.** The background is painted once, in colours
  that say where in its pattern each pixel is. Rotating those colours moves it
  at any fraction of the camera's speed. In the model 160 colours move 29,429
  of the view's 56,320 pixels, with none wrong in 700 frames *[model]*.
- **Three windows drift through video memory together**: the one on the glass,
  the one being drawn, and a clean one with no sprites on it. A world pixel's
  address never changes, so scrolling draws only the entering strip, erasing is
  one copy from the clean window, and **an object that stands still costs
  nothing, even while the view scrolls.**
- **A game is an ordinary package.** Its own segment holds its code and its
  objects. The engine is one prebuilt part, the same bytes in every game. They
  meet at a few batched calls a frame, never one inside a loop.
- **Speed**: 35 frames a second held on the 16 MHz 286, 70 on faster machines,
  the game running at the same speed on both. A fast scroll, a hero, eight
  enemies and eight shots come to 12.8 ms of drawing out of 28.5 *[estimate]*.

## 2. What a sidescroller wants

*First* is what the sample game needs before the engine can be called usable.
*Next* follows without changing the contract. *Later* is reserved, so that
adding it breaks nothing.

| area | first | next | later |
|---|---|---|---|
| **scrolling** | 1-pixel scrolling both ways; levels about 8,000 px long and 1.8 screens tall with a fixed HUD | levels of any size, with an overlaid HUD (4.3) | auto-scroll stages |
| **camera** | dead zone, look-ahead, vertical moves only on landing or near an edge, bounds | locked arenas, rails, shake | cutscene moves |
| **background** | palette parallax, several layers at different speeds; still gradients | large slow objects behind the scenery (clouds, a moon) | a true tile layer, for fast machines |
| **tiles** | solid, jump-through, slopes, ladder, hazard, water, trigger, breakable | ice, conveyor, crumbling, switches | - |
| **scenery that moves** | water, falls, lava, torches, coins, signs: all palette, no drawing | foreground tiles that cover the hero | - |
| **objects** | 32 live at once, any number placed; spawn near the view, sleep when far | moving platforms, carrying, linked parts | multi-part bosses |
| **the hero** | run, jump of variable height, forgiving edges (coyote time, buffered jump), climb, crouch | swim, dash, wall jump, ledge grab | two players |
| **fights** | touch, hurt and shot boxes; classes that say who hits whom; blink after a hit | knock-back, hit pause | - |
| **palette effects** | cycles, pulses, hit flash, fade, whole-scene mood | glowing or shimmering hero, palette poses (5.4), day to night | - |
| **levels** | rooms joined by doors with a fade, checkpoints, things that stay collected | stage select, secret exits | - |
| **sound** | music, effects by priority; Sound Blaster, AdLib, speaker | music that changes by room | - |
| **input** | keyboard and joystick, remappable | recorded demos for attract mode | - |
| **shell** | windowed title and options, pause, HUD, saved progress | - | - |
| **for the author** | a level editor's files in, a build that refuses mistakes, an in-game overlay of costs and boxes | a browser preview of a level | a C interface for game logic |

What makes a platformer feel good is mostly in the camera and hero rows, so
those are written as data an author can tune, not as code to rewrite.

## 3. Machines and modes

- **A 286 or better with a VGA.** The gate asks `OSAPI_CPU_INFO` and
  `OSAPI_FSX_CAPS`, and refuses with a sentence saying which is missing.
- **320x200 in 256 colours, unchained**: `FSXM_MODEX`, then the 400-line timing
  written back, as the Video Player's `vp_scrset` does. 70.07 Hz.
- **kern_big and kern_mega are both first-class.** On kern_mega a claim is a
  selector, so the engine never adds to a segment and never writes through CS.
  kern_small has no VGA modes and is refused.
- **The code is 8086 instructions all the same.** The tree allows a package no
  286 or 386 code of its own (SPEC.md 1 rule 1). It costs little here, since the
  time goes to the video bus, and it buys a test: MartyPC emulates only an 8088,
  and a build with the gate lifted runs there, where every finished frame can be
  compared with the model. The gate is about speed, not opcodes.
- **Not planned:** CGA, Hercules, EGA. The renderer sits behind one table of
  entries, so another card is possible, but nothing here is bent to suit one.

## 4. The picture

### 4.1 Three windows

Video memory is 65,536 addresses of 4 pixels. A line is 84 of them (336
pixels), and a window is 194 lines.

| addresses | holds |
|---|---|
| 0 to 2,015 | the HUD, 24 lines, shown by the split; it neither scrolls nor pans |
| from 2,016 | **front**, **back**, **clean**: 16,296 each, one after another |
| the rest, 14,632 | the room they drift into as the camera moves |

The address of world line *y*, column *x* in a window is `base + 84y + x/4`. A
frame of play:

1. The columns and lines that entered the view are drawn from the tiles in RAM
   into the **clean** window, once.
2. The same strips are copied by the latches into the **back** window, which is
   two frames old.
3. Objects that moved are erased by copying their old boxes from clean to back,
   then drawn in their new places.
4. Back and front change places: the start address, the pan and the palette.

Checked with a plane of real addresses under random cameras *[model]*: 194
lines a window is the least that never damages the view on the glass at 16
lines a frame. Nothing is ever moved to make room.

### 4.2 Why this and not the others

| instead | why not |
|---|---|
| redraw or copy the view each frame | 69 or 30 ms of a 28.5 ms frame *[estimate]* |
| one page, sprites composed off the glass (Flipper, Lemmings) | right for one ball; with ten objects it writes each box three times and races the beam |
| tiles kept in video memory, two windows | tiles draw about twice as fast, but only some 200 fit, and erasing has to walk the tile map |

Keeping tiles in RAM costs a little more per scrolled column. In return the art
is limited by RAM, and any box can be erased by one copy.

### 4.3 How tall a level can be

The HUD's split always starts at address 0, so the windows may not drift past
the end of memory. With a 24-line HUD, a level 8,192 pixels long can be 326
lines tall, one 4,096 long 338, one 16,384 long 302 *[model]*.

**Without the split the windows can wrap round the 64K plane, and a level has no
size limit** *[model: 5,000 frames through 60,320 x 4,176]*. The HUD is then
drawn as a few objects. A game chooses per room. The real PVGA1A was seen to
wrap in the 16-colour mode, and has not been asked in this one: probe R1.

### 4.4 Showing a frame

Bonanza worked out an order that suits every card met so far, and it is taken
whole: the start address at least 12 scan lines before the display ends, then
the sync's rising edge, then the pan, with interrupts off for the last two. The
palette follows at once, so **the background's colours always change with the
view they belong to**. A frame that runs late is late whole, never torn.

### 4.5 Objects on the picture

- One copy of a sprite serves all four pixel alignments: its columns are stored
  by plane, and the alignment only says which plane each goes to. Mirrored
  copies are made at load for the kinds that ask.
- Sprites are lists of runs, not compiled code, which kern_mega cannot run.
- Each window remembers what was last drawn on it. An object with the same
  picture in the same place is skipped, unless a neighbour's erase touched it.
- A word written at address FFFFh faults on a 286, so anything that can cross
  the wrap goes by bytes. On this card that costs almost nothing.

## 5. The palette is the animation budget

### 5.1 Parallax

A layer is a **signal**: a pattern *N* colours long, in *R* kinds of row, using
*N x R* entries. Any shape may be cut into it by the scenery in front, and its
area costs nothing. Suited to it: colonnades, forests, brick, lattices, stars,
rain, rock strata. Not suited: a skyline that never repeats.

**Pattern cells are one pixel wide.** Two-pixel cells look tempting, giving
twice the period for the same entries, but at slow camera speeds the layer steps
*backwards* on the glass, which reads as shimmer. One-pixel cells never do, and
are perfectly even whenever the layer's own step is a whole pixel *[model]*. The
level tool warns about the wide ones.

### 5.2 What a blank holds

From the sync to the first line is about 1.17 ms *[measured on two emulators,
Bonanza V0]*. A colour is three bytes to the DAC. At an assumed 1.3 us a byte, 160 colours take
0.62 ms *[estimate]*. **Nobody has priced this on the real 286**, and the whole
approach leans on it: probe R2.

### 5.3 The map

Shares are the game's to change; these are the defaults.

| entries | for |
|---|---|
| 0-15 | HUD and fixed colours |
| 16-79 | scenery |
| 80-95 | cycles and pulses |
| 96-191 | parallax signals |
| 192-255 | objects: eight banks of eight, one of them the hero's alone |

### 5.4 The director

A level lists **tracks**, and the engine runs them:

| track | does | example |
|---|---|---|
| signal | follows the camera | parallax |
| cycle | turns a run of colours on a clock | water, lava, coins, conveyor |
| pulse | moves between two sets | torchlight, a warning lamp |
| pose | swaps a set at once | an enemy's treads or eyes |
| flash | sets a bank for a few frames, then restores it | a hit |
| mood | scales everything toward a colour | fades, night, lightning, underwater |

Signals are written with every flip. The rest join a queue, which is served from
what the blank has left and never drops a step. Flipper's `ffvpal.inc` is the
ancestor: groups that say where their colours stand, written once each, first
come first served.

**What palette poses cannot do.** Changing a colour never uncovers what is
behind a sprite, so an outline cannot change this way. Wheels, treads, wings
inside a disc, eyes and glows work, and every copy on screen moves together for
nothing. Walking legs need drawing. A bank is shared by everything using it, so
flashing *one* enemy of several takes a bank to itself.

## 6. Time

- **One step of the game is one refresh, 70 a second.** A frame shows one, two
  or three steps, and the engine holds the smallest number the machine can keep.
  A jump is therefore the same jump on every machine, and a recorded demo
  replays exactly.
- Two steps a frame also keeps the camera's step even, which is what makes a
  half-speed layer move evenly (5.1).
- Thinking may run every step or every few; moving and colliding run every step.
- A late frame slows the game for that frame. It does not skip.

## 7. Segments and parts

| segment | holds | who writes it | lifetime |
|---|---|---|---|
| **the game** (primary) | identity, window, title and options; the game's code, its objects, its data; every kernel call | the game, plus `rasgame.inc` | always |
| **the engine** (`RASENG`) | windows, strips, sprites, palette director, camera, movement and collision, the room's collision map | the engine | play |
| **the loader** (`RASLOAD`) | unpacking a room, mirroring sprites, checking the file | the engine | dropped after each load |
| **a kind pack** | code for one world's enemies or a boss | the game, optional | the rooms that name it |
| tiles; sprites (one or more); room; music; sound ring | data | the level tool | a room, or the game |

- **Everything the author writes sits in one 64KB segment**, objects included, so
  game code reads `[si + O_X]` with nothing to set up. The engine reaches the
  objects through ES. When a game outgrows the segment, kind packs are the way
  out, and the build warns at 40KB.
- **The engine is one binary for every game.** It is assembled once and packed as
  a part, so a fix reaches every game at its next build and the tests run on the
  bytes that ship. Options are data, never assembly switches.
- **The engine and the renderer share a segment.** Regulus split a module only
  because it was full, and paid to merge it back. The seam is a table, so a split
  stays possible.
- **The engine makes no kernel calls.** The game's segment holds all of them, in
  `rasgame.inc`.
- **Eight claims is the most a package may hold**; the table above uses seven or
  eight, so kind packs share the parts' claim. The contract pins the count.
- One number, `RAS_ABI`, covers the module header, the object record and the
  level file. A mismatch is refused at load with a sentence.

Memory *[estimate]*: engine about 45KB with its map, tiles 64KB for 256, sprites
64 to 128KB, room and music 30KB, game up to 64KB: roughly 270 to 330KB. The
floor is stated once a room loads.

## 8. How a game ties in

### 8.1 What an author writes

```nasm
%include "rasterroll.inc"

    RAS_GAME  "CAVERN", cavern_window       ; identity, window, the bracket

    RAS_HOOK  RASH_ROOM,  room_ready        ; a room has loaded
    RAS_HOOK  RASH_STEP,  my_step           ; once a step, before the objects
    RAS_HOOK  RASH_FRAME, my_hud            ; once a frame

    RAS_KIND  K_HERO,  hero_think,  hero_touch,  HERO_BOX,  C_HERO
    RAS_KIND  K_BAT,   bat_think,   bat_touch,   BAT_BOX,   C_FOE
    RAS_KIND  K_COIN,  0,           coin_touch,  COIN_BOX,  C_ITEM

bat_think:                                  ; SI = the object. A near proc
    mov ax, [si + O_X]
    ...
    ret
```

The names are a sketch. The shape is the point: **near procs, one register, the
author's own segment.** No far calls, segment loads or video ports appear in
game code.

### 8.2 A step, and who runs it

| | runs | in |
|---|---|---|
| 1 | read the controls | game segment |
| 2 | `RASH_STEP`, then every live object's *think* | game segment, one near loop |
| 3 | move all, collide with tiles, note floor, wall, slope, water | **one call** into the engine |
| 4 | find overlaps between classes that care; list them | the same call |
| 5 | every listed pair's *touch* | game segment, one near loop |

Then once a frame: wake what is near and park what is far, move the camera, and
draw, in one more engine call. The loops of 2 and 5 are source from
`rasgame.inc` assembled into the game, so an object costs no far call unless its
own code asks for a service.

**Services** a think may ask for: make or remove an object, play a sound, probe a
tile, change a tile, start a palette track, shake or lock the camera, go to a
room.

### 8.3 Extending it

From the least work to the most:

1. **Data.** Tunables for the hero and camera, tracks, tile behaviours, classes.
2. **A kind.** One line and one or two procs. A shelf of stock kinds ships as
   source to include or copy: walker, flyer, shooter, platform, spring, door,
   pickup, spawner.
3. **A tile behaviour.** Codes from 128 up belong to the game, and call its hook
   when touched.
4. **A palette track of its own**: a proc that fills a set of colours, given the
   camera and the clock.
5. **A draw hook**, between scenery and objects, in world coordinates on the back
   window, held to a budget the overlay shows.
6. **A kind pack**, for more code than a segment holds.
7. **The hero's controller**, which is source (`rasplay.inc`) with a block of
   tunables. A game about something other than jumping replaces it.

What a game may not do is write to video memory or the DAC outside 4 and 5. The
windows and the queue are only right if nobody goes round them.

## 9. Levels and tools

- **Levels are drawn in Tiled**, a free editor many people already know. Layers
  hold tiles and scenery; objects hold kinds with their settings; the room's
  properties hold tracks, music and camera bounds. Pictures are ordinary PNGs.
- **`tools/rasroll.py` builds one file per world** from those: rooms, tiles,
  sprites, palette, tracks. Same input, same bytes, no network, nothing generated
  on the guest.
- **It refuses what would look wrong**: a colour outside its share of the map; a
  room too tall for its HUD; a pattern that does not come round; a palette pose
  that changes an outline; a kind the game does not define; more tracks than a
  blank can hold; two flashes that need one bank.
- **It assigns palette entries itself.** The artist paints with colours and names
  a layer's speed. Making people count indices by hand is what would stop anyone
  using this.
- A browser preview of a room, running its palette, comes next. The model already
  does most of it.

## 10. What is ported, and from where

The owner's standing rule: port a proven routine with its optimisations, name
its ancestor, and treat its figure as the bar.

| need | ancestor |
|---|---|
| the mode | `vp_scrset`, `apps/video/video.asm` |
| drifting windows, the order of a flip, the 64K wrap | Bonanza's VGA arm and its plan's 2.1 to 2.4 (branch `bounce-bonanza`) |
| the split, and a HUD that does not pan | `apps/lemmings/lemblit.inc` |
| narrow latch copies | `xv_chain`, `apps/excitebike/vga.inc` |
| sprites as run streams | the ball in `apps/flipper/ffvga.asm` |
| the palette queue | `apps/flipper/ffvpal.inc` |
| module header, one ABI number, size and duplicate checks | `apps/flipper/ffabi.inc`, `tools/ffsize.py`; docs/REGULUS-SPEC.md section 3 |
| sound, sticks, saved files | `os88sbmix.inc`, the FM claim (SPEC.md 34.12), `os88joy.inc`, `os88data.inc` |

New, with nothing to port: parallax by palette, the clean window, the object and
collision passes, the level tool.

## 11. Testing

- **The picture against a model.** A host model composes each frame from the room
  file, camera and objects; the emulator's finished frame has to equal it. It is
  the check that has found most of Flipper's faults.
- **Evenness.** Over a held run, every layer's step on the glass is asked for, and
  no frame may show a view with another view's palette.
- **Steps against a model**, for movement and collision, from recorded input.
- **Cost** on 86Box's 286 as a guide, and on the owner's Victory 286 as the
  figure. MartyPC's VGA is right about pictures and is no judge of time.
- **86Box's PVGA1A is not the real chip**: at this pin it neither pans nor wraps
  *[measured, Bonanza V0]*. Use a profile with the OTI-067 (`vm/286`,
  `vm/286-mega`), not `vm/286-victory`. A scroll in whole 4-pixel steps is a
  setting, for any card like that.
- **A sample game** lives in `tests/`, small and complete, one of everything in
  the *first* column. It is the engine's test and an adopter's starting point.

## 12. Files

| | |
|---|---|
| `docs/RASTERROLL-SPEC.md` | the contract, written before the code (outside SPEC.md, as C64 and Weave are) |
| `apps/rasterroll/` | the engine: `rasabi.inc`, `rasterroll.inc`, `rasgame.inc`, `rasplay.inc`, `raseng.asm`, `rasload.asm`, `kinds/` |
| `tools/rasroll.py` | worlds from Tiled files and PNGs |
| `tests/rasdemo/` | the sample game and its art |
| `docs/RASTERROLL-GUIDE.md` | "your first room", for adopters |

Names start `ras_` and `RAS_`. `RR_` is Regulus Run's.

## 13. Probes first

One small package answers these before the contract is pinned. R1 to R4 want the
owner's 286, in one sitting.

| | question | if the answer is bad |
|---|---|---|
| **R1** | in this mode, do start address and pan land together, and does 64K wrap, on the real PVGA1A? | 4-pixel steps; split HUD only |
| **R2** | how many colours fit a blank on the real 286, and does the DAC sparkle? | fewer and shorter signals; the map in 5.3 shrinks |
| **R3** | what do an entering column, an erase and a sprite really cost? | fewer objects, or a smaller view |
| **R4** | **does palette parallax look right on a real monitor**, at walking and running speed? | it is the owner's eye that decides this one |
| **R5** | does the bracket run the same on kern_mega? | fix before the contract |

## 14. Waves

Each ends with something to look at.

- [ ] **W0 - probes.** R1 to R5, reported with their figures. *See: the picture at
      the top of this file, scrolling on the real 286.*
- [ ] **W1 - contract, and a room that scrolls.** The spec; the level tool with
      tiles and signals; the windows; the split HUD. *See: fly a camera round a
      room drawn in Tiled.*
- [ ] **W2 - a hero.** Objects, sprites, tile collision, the controller, the
      camera. *See: run and jump through it.*
- [ ] **W3 - a world that answers.** Kinds, touches, spawning, doors, checkpoints,
      the palette director whole. *See: a level with enemies, pickups and an end.*
- [ ] **W4 - sound, sticks, shell, saving.** *See: a complete small game.*
- [ ] **W5 - for other people.** The guide, stock kinds, a kind pack, the overlay,
      the browser preview, a size and speed pass. *Test: somebody who did not
      write it adds an enemy from the guide alone.*

Suite rows are named as each wave lands and run once, after the last.

## 15. For the owner to decide

Each has a working answer, and work can start on W0 without any of them.

1. **35 frames a second on the 16 MHz 286, 70 where the machine can.** The other
   way is a smaller view or fewer objects at 70 everywhere.
2. **A fixed HUD strip as the default**, with levels up to about 1.8 screens
   tall, and the overlaid HUD where a room must be taller.
3. **Tiled as the level editor**, against writing one of our own.
4. **Assembly first, C later.** Kinds in C would widen who can adopt it, but the
   interface should settle in one language before it is promised in two.
5. **The sample game's look.** It will be what people judge the engine by.
