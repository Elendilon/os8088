# BONANZA disk size pass, phase 1: research and priced prototypes (2026-11-28)

A measurement of one tree: `bounce-bonanza` at `3ab8de3`, `make bonanzadisk` in a worktree. Host only. No
guest code, shipped tool, course or SPEC.md byte changed, no emulator ran, no suite row ran. The scripts and
their outputs are in this directory (section 9 lists them).

How the figures are marked:
- **MEASURED**: the shipped tool's own compile (`bbcourse.compile_course`, its encoder and stored forms), packed
  by `lzbx`, a C copy of `os88lz.lzb_compress`'s parse. With no option it reproduces `os88pkg`'s packed size of
  all 14 course-shaped parts to the byte (140,807 = 140,807 over the twelve). It charges each symbol's bits to
  the section its output lands in, takes a preset dictionary, and has an optimal-parse mode.
- **PRICED**: from 8088 instruction timings for routines sketched and not written. 4,770 clk = 1 ms. Disk: 35.6
  ms a sector (SPEC.md 141.15.4.6), so 1,000 packed bytes = 70 ms of reading. LZB decode: about 191 clk an
  output byte, LZ4 63.8.
- **PREDICTED**: an extrapolation, its model stated.

Every idea below keeps the RAM form the frame reads byte for byte (map words, 16-byte blocks, 4-byte records,
16-byte masks), so its **frame cost is 0 clk** unless the row says otherwise in bold. Two ideas do cost frame
time; both are marked and neither is recommended.

## 0. Numbers first

| | bytes | mark |
|---|---|---|
| `BONANZA.O88` | **236,838** | MEASURED |
| `bonanza360.img` | **235 of 354 clusters** (1,024 bytes each). The file is 232 of them. 119 free = 121.9KB | MEASURED |
| the twelve course parts | 669,516 raw, **140,807 packed (59.5% of the file)** | MEASURED |
| ...the real eight (DOWN MILL ROLL HOP KITE LODE KEEP CASTL) | 106,352 packed, 13.3KB a course | MEASURED |
| ...the four prototypes (FIRST MOON PEAK PLAY) | 34,455 packed (36,131 with their demos and the probe family) | MEASURED |
| the resident image (code and tables) | 53,665 raw, **45,803 on the disk (LZ4), 19.3%** | MEASURED |
| the kit | 29,969 raw, 8,031 packed. About 4.0KB of that is the F library | MEASURED |
| everything else (pathway, title, shell, VGA part, bundle, demos, rows, padding) | 42,197 packed | MEASURED |
| Where a course's packed bytes go (the twelve) | blocks **34.2%**, map 20.4%, records 16.7%, props and their pose maps 8.6%, cells 7.7%, **song 5.3%**, masks 3.4%, directory and header 1.5%, the rest 2.2% | MEASURED |
| The cheap stack, measured together (optimal LZB parse, kit re-cut at MIN 2, F library stored predicted, demos as a bit stream) | **-9,369** (4.0% of the file) | MEASURED |
| ...plus the kit's blocks and masks as an LZ prefix | **-14,131** (6.0%) | MEASURED |
| ...plus LZB for the image (the owner's call: about +1.1 s at each window open) | **-19,118** (8.1%): 236,838 -> about 217,700, 213 clusters for the file | MEASURED, the load PRICED |
| ...and the four prototypes dropped (the owner's call) | about **-55KB**: about 182KB, 178 clusters | PREDICTED (the kit not re-cut for it) |
| A NEW real course under the cheap stack with the prefix | about **-1.0KB** of 13.7KB (course and demo), 7.5% | MEASURED leave-one-out for the kit, the rest by ratio |
| Courses the free space holds | today 8.9 more real courses (20.9 in all). With the stack and the prefix 10.7 more. With the prototypes dropped as well 13.5 more (21.5 real courses) | PREDICTED at today's 13.7KB a course |
| A guest tile renderer at load (the only large structural lever found) | -21,700 over the twelve, **-13,514 over the real eight (12.7%)**, about -1.7KB a new course, for 1.2 - 1.8KB of code and **+1.1 to +3.5 s a launch** | bytes MEASURED, code and load PRICED |

**The answer in four lines.**
1. There is no cheap 30% here. LZB already takes what an LZ-class coder can from these parts: every transform,
   token form, block recipe and format extension tried came back between -1.6% and +14% (section 6). The
   packed bytes that remain are content: art, geometry combinations, occlusion.
2. About 14KB (6%) is available at 0 clk a frame and almost no load time, in five small items. With the image
   under LZB it is 19KB (8%).
3. A better-cut whole-block kit is nearly exhausted: 4,632 of the 5,800 distinct blocks are in ONE course.
   MIN 2 is worth 3.1KB; the ceiling for a new course is 0.8KB beyond today's kit.
4. The "render tiles on the guest" rework pays much less than the 2026-11-14 report predicted, because the kit
   already covers the plain-tile blocks and the real courses' bytes are in props, shapes and art. It is a
   12.7% lever at seconds of load. Not recommended before the cheap stack and an owner decision.

## 1. Attribution: the package (MEASURED)

`os88pkg`'s own lines for the build, grouped. "padded" is the part's bytes on its paragraphs.

| piece | rows | raw | packed | share of the file |
|---|---|---|---|---|
| resident image (`bonanza.bin`, LZ4 with the call filter; 128 bytes clear) | - | 53,665 | 45,803 | 19.3% |
| the twelve courses (`BZ0` - `BZ11`, songs inside) | 12 | 669,516 | 140,807 | 59.5% |
| the pathway (`BZPATH`) | 1 | 35,711 | 10,630 | 4.5% |
| the resident bundle (`bzfbun.bin`: three balls, sound, two songs, 15 families' code) | 1 | 36,128 | 8,694 | 3.7% |
| the kit (`BZKIT`: 572 blocks, 158 masks, 49 tables, the 4,096-byte log tail) | 1 | 29,969 | 8,031 | 3.4% |
| the title (`BZTITLE`) | 1 | 29,221 | 6,293 | 2.7% |
| the shell part (`bzshell.bin`, code) | 1 | 10,574 | 5,365 | 2.3% |
| the twelve course demos | 12 | 8,724 | 5,210 | 2.2% |
| the VGA part (`bzvga.bin`, code) | 1 | 5,457 | 4,358 | 1.8% |
| the title's demos | 1 | 1,190 | 728 | 0.3% |
| the probe family | 1 | 363 | 309 | 0.1% |
| 22 reserved rows (`BZRES`, 8 bytes each, a paragraph each) | 22 | 176 | 110 (352 padded) | 0.1% |
| paragraph padding, all rows | | | 505 | 0.2% |

The image by source file (`bonanza.lst`, bytes emitted): `bzphys.inc` 8,284, `bonanza.asm` 7,801,
`bzwheel.inc` 7,632, `bzvideo.inc` 6,287, `bzgame.inc` 5,729, `bzsound.inc` 3,253, `os88partsbody.inc` 1,275,
`bzmenu.inc` 1,164, `bzballgen.inc` 1,089, `bzcard.inc` 941, `bzfam.inc` 843, SDK includes 490, and 8,688
emitted by `bzcourse.inc`'s table macros (course metadata, physics and octant tables). Image plus bss is
63,353 of the 65,024 a segment may be: **1,671 bytes free**, so any new guest code over a few hundred bytes
lives in a part.

Inside the bundle (packed alone): rubber ball 752, steel 177, glass 1,225 (the balls are already generated at
the open from BZB3 seeds), `BZSND` 1,098, the fifteen family code parts 193 - 812 each, about 7.5KB together.
Code packs at 80 - 95%.

The disk: `bonanza360.img` holds `BONANZA.O88` (232 clusters) and the empty `SYSTEM\APPDATA` (2 folders).
Nothing else is on it since the README came off (2026-11-28).

## 2. Attribution: the courses, section by section (MEASURED)

LZB bytes charged to each section. Sections under 0.5% (O, Y, G, D, F's bitmap, A, T, W, padding) are summed
as "small".

| course | raw | packed | M map | B blocks | R records | K masks | I | C cells | P props | S song | dir + hdr | small |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FIRST | 10,031 | 1,830 | 312 | 436 | 111 | 63 | 19 | 128 | 114 | 436 | 156 | 55 |
| DOWN | 129,388 | 14,894 | 3,744 | 4,564 | 2,672 | 460 | 123 | 1,285 | 740 | 681 | 207 | 418 |
| MILL | 72,330 | 18,666 | 3,957 | 6,971 | 2,774 | 619 | 91 | 1,316 | 898 | 482 | 187 | 1,371 |
| MOON | 35,908 | 6,726 | 1,729 | 1,882 | 931 | 117 | 87 | 812 | 268 | 551 | 168 | 181 |
| PEAK | 40,230 | 8,153 | 1,983 | 2,164 | 1,293 | 110 | 107 | 900 | 648 | 616 | 163 | 169 |
| PLAY | 76,151 | 17,746 | 3,330 | 5,716 | 3,430 | 542 | 82 | 1,474 | 1,098 | 438 | 203 | 1,433 |
| ROLL | 42,730 | 8,444 | 2,187 | 2,208 | 1,610 | 255 | 108 | 918 | 196 | 615 | 179 | 168 |
| HOP | 37,517 | 9,295 | 2,132 | 3,942 | 1,041 | 296 | 50 | 676 | 252 | 633 | 164 | 109 |
| KITE | 57,885 | 12,518 | 2,658 | 4,288 | 2,179 | 429 | 105 | 892 | 1,021 | 599 | 167 | 180 |
| LODE | 55,948 | 13,081 | 2,285 | 5,034 | 2,300 | 737 | 82 | 852 | 838 | 660 | 172 | 121 |
| KEEP | 51,337 | 14,814 | 1,738 | 5,750 | 3,107 | 752 | 55 | 548 | 1,748 | 866 | 154 | 96 |
| CASTL | 60,061 | 14,640 | 2,694 | 5,255 | 2,051 | 459 | 75 | 1,040 | 1,701 | 903 | 172 | 290 |
| **the twelve** | 669,516 | **140,807** | **28,749** | **48,211** | **23,500** | **4,839** | 983 | **10,840** | **9,523** | **7,479** | 2,093 | 4,590 |
| share | | | 20.4% | 34.2% | 16.7% | 3.4% | 0.7% | 7.7% | 6.8% | 5.3% | 1.5% | 3.3% |

"small" on the three multi-piece courses is mostly section `L`, the lanes' pose maps, which a one-part course
carries inside `P`: DOWN 231, MILL 1,144, PLAY 1,226 (2,601 in all, 1.8%). So props with their pose maps are
12,124 bytes, 8.6% of the twelve.

RAM against stored against packed, the twelve: map 264,560 / 168,998 / 28,749; blocks 152,736 / 102,904 /
48,211; records 68,388 / 68,388 / 23,500; cells 84,520 / 84,520 / 10,840; masks 32,288 / 17,572 / 4,839.
**An own block costs about 7.6 packed bytes of its 16; a record about 1.4 of its 4.** Blocks are the section
LZ does worst on.

The pathway (10,630): blocks 6,088, props 2,396, map 1,130, cells 398, song 428. The title (6,293): blocks
3,487, map 1,127, props 449, song 338.

### What comes from the kit today (MEASURED)

| course | blocks, kit / all | masks, kit / all | tables, kit / all |
|---|---|---|---|
| FIRST | 107 / 140 | 21 / 26 | - |
| DOWN | 305 / 854 | 92 / 187 | 13 / 13 |
| MILL | 352 / 1,176 | 83 / 209 | - |
| MOON | 196 / 415 | 38 / 55 | - |
| PEAK | 221 / 455 | 41 / 58 | - |
| PLAY | 266 / 999 | 101 / 225 | 16 / 16 |
| ROLL | 256 / 534 | 76 / 133 | 6 / 6 |
| HOP | 149 / 668 | 46 / 103 | - |
| KITE | 304 / 848 | 89 / 172 | - |
| LODE | 204 / 823 | 81 / 244 | 14 / 14 |
| KEEP | 195 / 810 | 87 / 240 | - |
| CASTL | 313 / 970 | 89 / 179 | - |
| **the twelve** | **2,868 / 8,692 (33%)** | **844 / 1,831 (46%)** | 49 / 49 |

- Without any kit the twelve pack to 159,503. With the shipped kit they are 140,807 and the kit 8,031: the kit
  nets **10,665**.
- The 8,692 blocks are 5,800 distinct. By the number of courses holding a block: 1 course 4,632; 2 courses
  596; 3 or more 572 (the kit). **80% of the distinct blocks are in one course.**
- **The F library saves the disk nothing as a library.** 13 + 16 + 6 + 14 = 49: no table is in two courses.
  With the tables plain in their courses the total is 149,125 against 148,838 (287 bytes). It holds 14.2KB of
  RAM for the session.
- 1,214 of the 8,692 blocks are named by no map cell: they are the animated props' POSE blocks. They cost
  **9,898 packed bytes** over the twelve (MILL 2,112, PLAY 1,833, CASTL 1,830, KEEP 1,573, KITE 746, PEAK 609).

## 3. The ideas that pay, each priced

Bytes are packed LZB deltas over the twelve courses unless the row says "all parts". "New course" is the
figure for a course the kit was not cut from (leave-one-out), or the same ratio applied to a 13.3KB course.
Frame cost is 0 clk on every row of this table.

| # | idea | saved, the twelve | a new course | guest code | RAM | load at 4.77 MHz | risk | mark |
|---|---|---|---|---|---|---|---|---|
| A1 | **The packer: a deeper, optimal LZB parse.** Same format, same decoder. Today `lzb_compress` takes the ONE longest match of a depth-128 chain walk and costs shorter lengths at that offset only. Walk deeper and cost every longer-and-farther candidate | **-2,058** (courses); **-2,481 all parts** at unbounded depth; -2,259 at depth 2,048; -1,813 at 512 | -1.5%, about -200 | 0 | 0 | none (fewer symbols: MILL 11,962 -> 11,746) | low | MEASURED |
| A2 | **Kit re-cut at MIN 2** (`bbcourse.py kit --min 2`: a block or mask two courses hold) | **-3,095**: courses -7,548, kit +4,453 (8,031 -> 12,484; 1,168 blocks, 275 masks) | **-316** more than today's kit (LOO: -1,190 against -874) | 0 (the same form 8; bitmap 146 bytes of `bz_boxbuf`'s 512) | **+11.4KB held** (kit 29,969 -> 41,377) | open: **+0.77 s once** (9 more sectors, 11.4KB more to decode). Launch: about -40 ms | low. Every play course's identity moves once; demos re-stamp | bytes MEASURED, load PRICED |
| A3 | **The F library stored 2-D predicted** (each height less left, up, plus up-left), summed back once after the kit's fetch | **-1,880** (kit 8,031 -> 6,151). Row-above differences alone: -1,515 | -39 a FIELD table it adds | about 45 bytes (row-above alone: about 22) | 0 | open: +0.12 s once (14,161 bytes at about 40 clk) | low | bytes MEASURED, rest PRICED |
| A4 | **Demos as a bit stream**: one static Huffman code over the key byte (17 keys in all twelve demos, lengths in `bzcourse.inc`) and Elias gamma for the count, expanded to BZR1 pairs at the copy into the log | **-1,804** (5,210 -> 3,406, -35%) | about -150 | about 90 bytes | 0 | about +40 ms when a demo loads (600 runs at 300 clk) | low. Users' `.BZR` files stay BZR1 | bytes MEASURED (entropy of the real streams, 6-byte headers), rest PRICED |
| A5 | **LZB for the image** (`LZBPKGS += bonanza`) | **-4,849 all parts** (45,354 -> 40,505; 40,367 with A1) | 0 | 0 | 0 | **+1.1 s at each window open** (53.5KB at 191 against 63.8 clk: +1.43 s, less 0.34 s of reading) | low. The owner's call, as in 2026-11-14 | bytes MEASURED, load PRICED |
| A6 | **The kit's blocks and masks as an LZ prefix** (a preset dictionary in front of each course's decode) | -3,428 on the shipped kit and parse; **-4,213** with A1; **-4,762** on top of A1 + A2 + A3 | about -290 (MIN 3) to -400 (MIN 2) | about 60 - 100 bytes in BONANZA. No kernel code: `lz_match` already allows an offset back to 0. The `OSAPI_DECOMP` contract (DI = 0) and `op_fetch` need an amendment | the prefix beside the course during the fetch: 11.7KB (MIN 3) or 23.1KB (MIN 2) of transient peak | +31 to +60 ms a fetch (the prefix copied at 12.5 clk a byte), +0.1 s if the course is slid down after | medium: a parts-standard change, and offsets reach 64KB so the far end of a 60KB part sees less of it | bytes MEASURED (whole file given the prefix: an upper bound for multi-piece parts), rest PRICED |
| A7 | **The 22 reserved rows share one paragraph** (or take none) | -352 all parts | 0 | 0 | 0 | 0 | low; needs `os88pkg` to alias identical parts | MEASURED |
| B1 | **A guest tile renderer at load**, with a residual: plain tiles (two front faces, a top, outline; flat tiles, ramps, goals, surfaces) drawn from the grid at load, deduplicated into the block table; the part ships only the blocks no generated cell covers and a map with zeros in the generated cells | **-21,700**; the real eight **-13,514 (12.7%)**. Flat tiles only: -10,355. All tile geometry: -23,004 | **about -1.7KB** (real eight: -520 KEEP to -3,144 MILL) | 1.2 - 1.8KB, in a part | 5 - 20KB of band buffer during the load | **+1.1 s (LODE) to +3.5 s (PLAY) a launch** on today's about 4 s | high: a second renderer. Exact by construction only if the tool mirrors the guest's integer rules | bytes MEASURED with the tool's own renderer on an op subset (section 5), code and load PRICED (+-50%) |

Notes on the rows:
- **A1** is a host change only. The Python packer takes 1.3 CPU-s for MILL's 72KB part today and 5.5 s at
  depth 1,024, so a deep parse is best made a parts option of `os88pkg` and left off the twenty `LZBPKGS`
  images in `all`.
- **A2, other cuts** (MEASURED): MIN 4 +2,144 worse than today; MIN 6 +4,910 worse; blocks MIN 2 with masks
  MIN 3 -2,874; blocks MIN 3 with masks MIN 2 -354; blocks MIN 2 with masks MIN 1 -3,702 for 23.5KB more RAM.
  **The ceiling of a whole-block kit for a new course is -1,710** (every piece of the other eleven in the
  kit), 836 more than today's -874. Kit-of-kits and per-class pools cannot beat that ceiling.
- **A2, leave-one-out per course at MIN 2** (the kit cut from the other eleven, F left out of both sides):
  FIRST -549, DOWN -1,965, MILL -1,806, MOON -783, PEAK -1,156, PLAY -1,452, ROLL -1,289, HOP -593,
  KITE -1,423, LODE -1,072, KEEP -866, CASTL -1,321. The real eight: -1,292 a course (MIN 3: -942).
- **A3 against generating the tables**: the whole library is 4,005 packed, so generation saves at most 2.1KB
  more than A3. The profiles are float quadratics and radial corners; a guest mirror is 300 - 500 bytes of
  fixed-point code and moves every shape course's physics identity. Only 7 of the 49 tables are 1-D. Not
  worth it over A3.
- **A4** grows with the course count: each new demo is about 430 packed bytes today.
- **B1 overlaps A2 and A6** almost entirely: the blocks a tile renderer generates are the common ones the kit
  and the prefix already carry. Do not add them.

## 4. The combined figure (MEASURED together where stated)

`stack.py` re-cuts the kit, re-encodes every course with the shipped encoder and packs course and kit, so
nothing is counted twice.

| stack | courses | kit | together | against today's 148,838 |
|---|---|---|---|---|
| today | 140,807 | 8,031 | 148,838 | |
| A1 | 138,749 | 7,924 | 146,673 | -2,165 |
| A1 + A3 | 138,749 | 5,994 | 144,743 | -4,095 |
| A2 | 133,259 | 12,484 | 145,743 | -3,095 |
| A1 + A2 + A3 | 131,255 | 10,331 | **141,586** | **-7,252** |
| A1 + A3 + A6 (the shipped kit as the prefix) | 134,536 | 5,994 | 140,530 | -8,308 |
| A1 + A2 + A3 + A6 | 126,493 | 10,331 | **136,824** | **-12,014** |

The rest of the file: A1 on the other parts -313 (pathway -179, title -67, bundle -37, shell -30); A4 -1,804;
A7 -352; A5 -4,987 with A1.

| | saved | `BONANZA.O88` | clusters for the file |
|---|---|---|---|
| A1 + A2 + A3 + A4 (no parts-standard change, no owner call) | **-9,369** | about 227,470 | 223 |
| ...+ A6 | **-14,131** | about 222,700 | 218 |
| ...+ A7 | -14,483 | about 222,350 | 218 |
| ...+ A5 (the owner's) | **-19,470** | about 217,370 | 213 |
| ...+ the four prototypes dropped (the owner's; restated from the perf report, 36,131) | about -55KB | about 182KB | about 178 |

The last row is PREDICTED: the kit was not re-cut for the eight in the stack. Measured apart: with the
prototypes gone, a kit cut from the eight at MIN 2 gives 112,549 for the eight and their kit, against 114,383
with today's kit kept. A MIN 3 kit cut from the eight alone (114,767) is worse than keeping today's.

A new real course under A1 + A2 + A4 + A6: about -200, -316, -150 and -290 to -400: **about -1.0KB** of its
13.7KB.

## 5. The larger rework: tiles rendered on the guest (B1), measured

**What was measured.** `rresid.py` takes each course's own drawing ops (`c.ops`), keeps a subset, runs
`bbcourse.render` on it and compares the result with the shipped picture block cell by block cell. A cell
whose 8 x 8 block is identical is "generated". The part is then re-encoded with the shipped encoder: generated
cells' map words 0, and only the blocks some non-generated cell or pose map names. That prices what a guest
mirror of exactly that op subset would leave on the disk. The guest would redraw the generated cells and
rebuild their blocks and map words, so the RAM form is today's.

| course | packed today | non-black map cells | flat tiles only | + ramps, goals, surfaces (B1) | all tile geometry | every op (the tool's whole renderer) |
|---|---|---|---|---|---|---|
| FIRST | 1,830 | 387 | -69 | -376 | -376 | -376 |
| DOWN | 14,894 | 6,429 | -642 | -1,442 | -1,845 | -3,774 |
| MILL | 18,666 | 5,500 | -512 | -3,144 | -3,144 | -5,636 |
| MOON | 6,726 | 3,634 | -1,060 | -2,279 | -2,439 | -3,237 |
| PEAK | 8,153 | 4,200 | -1,267 | -2,604 | -2,604 | -3,056 |
| PLAY | 17,746 | 6,147 | -1,575 | -2,927 | -3,125 | -6,294 |
| ROLL | 8,444 | 3,510 | -1,141 | -2,012 | -2,170 | -3,171 |
| HOP | 9,295 | 2,954 | -1,466 | -2,510 | -2,510 | -2,932 |
| KITE | 12,518 | 3,642 | -551 | -1,229 | -1,268 | -3,287 |
| LODE | 13,081 | 3,182 | -304 | -850 | -850 | -4,672 |
| KEEP | 14,814 | 2,000 | -407 | -520 | -520 | -1,931 |
| CASTL | 14,640 | 4,935 | -1,361 | -1,807 | -2,153 | -3,623 |
| **the twelve** | 140,807 | 46,520 | **-10,355** | **-21,700** | -23,004 | -41,989 |
| the real eight | 106,352 | | -6,384 | **-13,514** | -14,460 | -29,026 |
| cells generated | | | 29,936 | 35,880 (77%) | 37,167 | 42,567 |
| blocks still shipped (of 8,692) | | | 7,560 | **6,189** | 6,042 | 3,915 |

**Why it is small.** B1 redraws 77% of the picture's cells and removes only 29% of the blocks. The cells it
redraws repeat a few hundred common blocks, which the kit already supplies. The blocks that cost bytes are
where props, posts, rails, FIELD facets (DOWN 1,248 facet ops, PLAY 2,268, LODE 1,632) and painted art touch
the picture, and the pose blocks. KEEP, the heaviest real course for its size, gains 520 bytes. The last
column is not buildable: it is the whole of `render` on the guest.

**Its price (PRICED, +-50%).**
- Pixels the guest paints (plain tiles, with overdraw; MEASURED off the ops): LODE 181K, HOP 206K, KITE 252K,
  KEEP 266K, ROLL 296K, CASTL 313K, PEAK 379K, DOWN 450K, MILL 455K, PLAY 624K.
- A 16 px run with its edge arithmetic, masked ends and two outline pixels: about 350 clk. So about 22 clk a
  painted pixel: 4.0M clk (LODE) to 13.7M (PLAY).
- Clearing the band buffers: 0.4 - 1.1M clk. Cutting, hashing and matching the generated cells: about 500
  clk a cell, 1.0 - 2.6M clk.
- **Total +1.1 s (LODE), +1.3 s (HOP), +2.3 s (PEAK), +2.7 s (DOWN), +3.5 s (PLAY) a launch.**
- Code: a 4-vertex span generator that mirrors `spans`, a pattern fill, the outline rule, a tile's polygons
  from the grid (faces to the neighbour or the ground plane, floats), band scheduling, the block hash:
  **1.2 - 1.8KB**, in the resident bundle as a far-called member. The resident segment has 1,671 bytes free.
- The tool: its plain-tile path redefined as the guest's integer rules, and the residual computed against
  that. Any pixel the guest gets differently lands in the residual, so a mismatch costs bytes, never
  correctness. The identity is taken over the RAM form and does not move.
- It conflicts with nothing in the frame. It does make a launch 30 - 90% longer.

**Verdict.** 13.5KB on the real eight, about 1.7KB a new course, 34KB over a 20-course disk, for the largest
tool-and-guest change in this report and seconds of every launch. It overlaps A2 and A6. Keep it as the
lever to pull if the disk binds after the cheap stack and the owner's two calls. If it is ever built, build
the guest's span rule first and re-run `rresid.py` against it.

## 6. Refuted, with the number (MEASURED unless marked)

All over the twelve courses, whole part re-packed with the shipped parse. A plus sign is a LOSS.

| idea | result | why |
|---|---|---|
| Blocks: each line XOR the line above / two above | +5,139 / +11,779 | destroys the repeats LZ was matching |
| Blocks: left bytes then right bytes of each block | -528 | noise level |
| Blocks: by line over the whole section (SoA) | +12,915 | |
| Blocks as LINE TOKENS ("the line K back", else a new word); six alphabets, byte and nibble tokens | +5,037 to +19,240 | a 2-byte line is cheaper as an LZ match than as a token |
| A kit of LINES or half blocks | not built | only 3,478 distinct lines make all 5,800 distinct blocks, and 68 - 96% of a new course's blocks are made wholly of lines other courses hold. But a line is 2 bytes: naming it costs what storing it costs. The information is the combination |
| Blocks as COMPOSITES (block A where an iso half-plane mask, block B elsewhere; 188-mask library) | -2,228; 2,508 of 6,373 own blocks composed | the blocks it covers are the ones LZ already packs well. About 90 bytes of code and a 1.5KB mask library for 1.6% |
| Masks: line XOR above / two above | +1,573 / +1,270 | |
| Records: byte differences instead of word differences | -136 | noise |
| Records: by field (SoA), any variant | +667 to +1,968 | |
| Records raw (no WDIFF) | +19,372 | (WDIFF is doing its job) |
| Cells: by field, by row planes, cell differences, XOR the cell two rows up | +2,853 to +4,063 | |
| Map: XOR with (r-1, c-2), (r-2, c) or (r, c-4), the isometric lattice's predictors | +8,499 to +12,833 | LZ already finds the lattice's period |
| Map: whole low and high planes | -823 | cannot expand in place (141.15.4.3's own finding) |
| Map: a reserved index for "the next new block" (own blocks are numbered in first-use order) | -497 (-142 to -227 on six courses, worse on four) | about 15 bytes of code a map form. Marginal |
| A per-course picture alignment (HOP, 58% of whose tiles sit at odd quarter units, at each even alignment) | best -115 (9,180 against 9,295) | the kit's share went DOWN (139 against 149 blocks). HOP's own blocks are its ramps and art, not its phase |
| The 141.47 look switched off (`nolook`), HOP and KEEP | +18, -46 | the look costs nothing |
| The F library as a shared library | 287 bytes | no table is in two courses |
| A REP-OFFSET symbol in LZB (a format and kernel decoder change), single-arrival optimal parse | MILL -167 (-0.9%), HOP -54 (-0.6%), KEEP -179 (-1.2%) | not worth a format |
| A Huffman stage behind LZ (zlib -9 as the proxy) | MILL -2.2%, HOP -3.0%; DOWN +57% (its 32KB window) | a 600 - 900 byte decoder for 2 - 3% |
| An LZMA-class coder (xz as the ceiling proxy) | -17% (courses 117,030; all parts 158,313) | PRICED: a range decoder is a MUL (118 - 133 clk) a bit on the 8088, over 1,500 clk a byte: a 60KB part takes 20 s. Not decodable |
| The previous course as a dictionary | -1,858 | less than the kit prefix (A6) |
| Kit thresholds MIN 4, MIN 6 | +2,144, +4,910 | |
| Occlusion records recomputed at load | not built; ceiling R + K + I + O + Y = 29.6KB (21%) | A record exists because of the REACH (where the ball can be, at what height), which is the compile's physics closure and is not derivable on the guest. The grid's `OCC` flags give the cells but not the heights. Generating masks needs each pixel's drawing cell and top height, which only a guest renderer (B1) has. PRICED: about 600 pixel tests for each reach cell and band, 1,500 cells, 5 s or more of load, 1.5 - 2.5KB of code, and a record count that would no longer meet the window's price bound |
| **A4R** (the AV model at every position, residual records) | -9,862 LZB over the then seven courses (BOUNCE-BONANZA-OCCLUSION.md's table) | **costs the frame: +0.4k to +3.1k clk in `bz_occ` / `bz_amodel`** on a pass that is already over budget on DOWN, MILL, CASTL and KEEP. Excluded by the brief |
| Referencing the kit in place | (the kit report's 3.1) | **+40 - 55% on `bz_row` / `bz_col` / the box fill's word.** Still refused |

## 7. What is not a course

| item | packed today | finding | mark |
|---|---|---|---|
| The image | 45,803 | A5: -4,849 under LZB. Code is 85% under LZ4, 75% under LZB. The test-only code is already behind `BZDEV` (SPACE plan, wave 4); the earlier survey found no dead code and this pass did not re-audit labels. 8,688 bytes are `bzcourse.inc`'s tables | MEASURED |
| The songs | 7,479 in the twelve courses, 428 in the pathway, 338 in the title | 14 songs, 13,810 raw. Alone they pack to 7,823; as ONE stream 7,233 (-590). They are 5.3% of a course and pack at 56%. A denser event encoding is `bbmusic.py`'s to price; LZ has no more to give | MEASURED |
| The demos | 5,210 + 728 | A4: -35% | MEASURED |
| The kit | 8,031 | A3: the F library is half of it | MEASURED |
| The pathway | 10,630 | 830 blocks, 8 of them kit blocks: its art is its own. A1 gives -179 | MEASURED |
| The title | 6,293 | 99 of its 480 blocks are kit blocks already, at its own alignment. KITREF for the title would save about 0.7KB (PREDICTED: 99 blocks at 7.3 bytes) and makes the title need the kit before it draws | MEASURED count |
| The balls | 2,154 in the bundle | already generated at the open (141.25.5). Nothing left | MEASURED |
| The families' code | about 7.5KB in the bundle | 15 parts of 201 - 904 bytes, 80 - 95% incompressible | MEASURED |
| The shell and VGA parts | 5,365 + 4,358 | code. A1: -30, 0 | MEASURED |
| The 22 reserved rows | 352 with padding, and 176 bytes of image for their table rows | A7 | MEASURED |
| The directory and header of each part | 2,093 over the twelve (1.5%) | every entry's offset and length is implied by header fields (141.15.4.2), so 4 of its 8 bytes are redundant. About -0.5KB for a change to every reader. Not worth it | PREDICTED |

**Authoring prices** (what a feature costs a course today, MEASURED, for the owner's designs):
- an animated prop's poses: 1,214 pose blocks, 9,898 bytes over the twelve; MILL 2.1KB, PLAY 1.8KB, CASTL
  1.8KB, KEEP 1.6KB;
- a song: 440 - 900 bytes;
- a demo: 225 - 663 bytes (about 290 under A4);
- a FIELD table: about 82 bytes in the kit (about 43 under A3);
- blocks a tile: MOON 0.92, PEAK 0.94, PLAY 1.31, ROLL 1.52, DOWN 1.67, HOP 1.90, MILL 2.46, KITE 2.79, KEEP
  2.91, LODE 3.11, CASTL 3.24. The newer, art-rich courses make three times the blocks a tile of the
  prototypes, at about 7.6 packed bytes an own block. That ratio, not the format, is what sets a course's size.

## 8. Ranked recommendation

| rank | build | saved | cost |
|---|---|---|---|
| 1 | **A1, the packer's parse** | -2,481 all parts | host only; about 2 CPU-min more of `make bonanzadisk` at depth 2,048 |
| 2 | **A2 + A3, the kit re-cut at MIN 2 with the F library stored predicted** (one kit change, one identity re-stamp) | -4,976 (shipped parse), -5,087 on top of A1 | 0 + about 45 bytes of code; +11.4KB of RAM held; +0.9 s at the open, once |
| 3 | **A4, demos as a bit stream** | -1,804, and -150 a course to come | about 90 bytes of code |
| 4 | **A6, the kit as an LZ prefix** | -4,762 on top of 1 - 3 | 60 - 100 bytes; a parts-standard amendment; 23KB of transient peak; +60 ms a fetch |
| 5 | **A5, LZB for the image** (the owner's call) | -4,987 | +1.1 s at each window open |
| | **the five together** | **-19,118 MEASURED** (-19,470 with A7) | |
| | then, the owner's decisions | the four prototypes: -36,131 (the perf report's figure, restated). B1, the tile renderer: -13.5KB on the real eight at +1 to +3.5 s a launch | |

Ranks 1 - 3 are 9.4KB at no risk to the frame, the parts standard or the launch. Rank 4 is the largest single
measured item but the only one that touches a shared contract; it should follow the re-cut because its gain
depends on the kit's size. Rank 5 is one Makefile word and an owner's sentence.

### Sketch 1: the parse (rank 1)

- `tools/os88lz.py`, `Chains`: add `frontier(pos, maxoff, maxlen, depth)`: the same walk as `find`, returning
  every candidate that is LONGER than all nearer ones, `[(length, offset)]`, nearest first. `find` stays (LZ4
  and `lzb_compress_machine` use it).
- `lzb_compress(src, depth=128, frontier=False)`: when set, for each frontier entry `(L, off)` cost the
  lengths `prev L + 1 .. L` (`_lzb_lengths`' bracket rule above 34) at that offset. The DP, the bit writer and
  `_cut` do not change. Default off, so every caller packs the bytes it packs today.
- `tools/os88pkg.py`: `--part-depth N` (and `--part-frontier`), passed by `compress_part`. The Makefile's
  `$(BUILD)/bonanza.o88` rule adds them (2,048). `bbcourse.py`'s `packed_len` takes the same arguments so
  `--sizes` reports what ships; the course budget stays LZ4's.
- Gates: `python3 tools/os88lz.py --selfcheck` and `tests/unit/t_lzfmt.py` (round trip through the reference
  decoder); `os88pkg`'s own round trip and in-place-margin refusal a part; `tests/lzcomp.py` is untouched (it
  compares the machine's stream with `lzb_compress_machine`). Row to name: `bonanzaexit` (every part
  decodes on the guest). `lzbx.c` in this directory is the reference for the frontier walk (mode 1).
- 0 guest bytes, 0 RAM, 0 load, 0 frame.

### Sketch 2: the kit at MIN 2, F predicted (rank 2)

- SPEC.md 141.37.1 and 141.37.2 first: `KIT_MIN` 2; the kit's STORED form is no longer its RAM form (class F
  predicted); 141.37.9's figures.
- `tools/bbcourse.py`: `KIT_MIN = 2` (line 296). `kit_part` keeps the RAM form; a new `kit_stored` writes
  class F as `h[v][u] - h[v][u-1] - h[v-1][u] + h[v-1][u-1]` mod 256 (zeros outside the table); `kit_file`
  ships the stored form; `kit_expand` is its model. `BZ_KIT_CLAIM` and `BZ_KIT_BMB` follow by themselves
  (146-byte bitmap against `KIT_BMMAX` 512).
- The owner runs `python3 tools/bbcourse.py kit` (141.37.12: the re-cut is the owner's). Every play course's
  identity moves; the route demos re-stamp themselves and `bbcourse.py author` rewrites the three authored
  ones.
- `apps/bonanza/bonanza.asm`: `bz_kget`, after a fetch that DECODED (the row was not here: `bz_kseg` was 0),
  calls a new `bz_kxf`: for each of class F's pieces (count and offset from the kit's header entry), 17 rows of
  17: `al = [si-1] + [si-17] - [si-18]`, `add [si], al`, with the first row and column taking zeros. About 45
  bytes. It must run exactly once a decoding fetch, as `bz_cexp` must (141.15.4.5); the kit is fetched once
  and held, and the kern_small give-back and the refused-at-open path fetch afresh.
- Gates: `--selfcheck --only kit` (item 17): add "the kit's stored form expands to its RAM form" and a red
  arm (the predictor one row off); `make bonanza-course-check`. `tests/bonanza_dsplit.py`'s unicorn `Guest`
  places the kit's RAM form. Rows to name for the final pass: `bonanzacourse`, `bonanzaexit` (the claim
  compare and the held rows), `bonanzapath` (`bz_phrel` with the larger `BZ_KIT_CLAIM`), `bonanzademo`,
  `bonanzamega`.
- RAM: the kit's claim 29,969 -> 41,377. On the 256KB machine that is the kit report's open question again.

### Sketch 3: the demos (rank 3)

- SPEC.md 141.14.7 first: a shipped demo part is `BZR2`: BZR1's header trimmed to what the copy needs, then a
  bit stream, MSB first: the key by a canonical Huffman code (the lengths of the 17 keys the shipped demos
  use, plus an escape of 8 raw bits), the count as Elias gamma of `count + 1`.
- `tools/bbcourse.py`: `encode_log` / `decode_log` / `check_log` gain the BZR2 pair; the code lengths are
  computed over the build's demos and emitted into `bzcourse.inc` (`BZ_DEMO_HUFF`); `bzdemo.lst` rows unchanged.
- `apps/bonanza/bonanza.asm`: where a shipped demo's part is copied into the log's runs in the kit's tail
  (`bz_vkey`, `bz_tdemo`), decode instead of `rep movsb`: a bit reader (the tag byte in a register behind a
  guard bit, as `kernel/lz.inc`'s GETBIT), a canonical decode by length (first-code table, 17 symbols), the
  gamma loop. About 90 bytes. A user's `.BZR` file (`bz_lfile`) stays BZR1.
- Gates: the build's demo checks (each demo replays to its recorded end in `bbcourse.Physics`), a
  `--selfcheck` round trip with a red arm (one code length off); rows to name: `bonanzademo`,
  `bonanzareplay`.

## 9. Scripts (this directory)

| script | what |
|---|---|
| `lzbx.c` | the LZB parse in C: mode 0 the shipped parse (byte-exact), mode 1 the frontier parse, mode 2 a rep-offset model; `-p` a prefix; `-c` bits charged a byte |
| `attrib.py`, `summ.py` | sections 1 and 2 (`attrib.json`) |
| `parse.py`, `depth.py` | A1, A5, the zlib and xz proxies (`parse.out`, `depth.out`) |
| `courses.py` | the twelve compiled models, checked equal to the built `BZ<K>.BIN` byte for byte (`courses.pickle`) |
| `kitx.py`, `stack.py`, `dictx.py` | A2, A3, A6, the leave-one-out figures, the combined table (`kitx.out`, `stack.out`, `dictx.out`) |
| `rresid.py`, `rsumm.py` | B1 (`rresid.json`) |
| `xform.py`, `linetok.py`, `compose.py`, `compose2.py`, `mapmark.py`, `align.py`, `look.py`, `ftab.py` | section 6 |
| `blockstat.py`, `poses.py`, `phase.py`, `other.py`, `demo.py`, `imgfiles.py` | the block census, pose blocks, heights, the non-course parts, the demos, the image by file |

Not done, said plainly:
- No guest routine was written or run; every code size and load time is PRICED.
- A6's figure gives the whole file the prefix. A multi-piece part (DOWN, MILL, PLAY) would give it to each
  piece or to the first; the per-piece figure was not taken.
- A4 is the entropy of the real streams under a real code, not a written encoder.
- B1's guest rules were taken to be the tool's `render` on the op subset. A simpler guest rule set would leave
  a larger residual.
- The four prototypes' removal is restated from the perf report, not re-measured in a private tree.
- The image was not re-audited for dead code label by label.
