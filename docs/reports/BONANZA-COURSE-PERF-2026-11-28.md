# BONANZA's real courses on CGA, Hercules and VGA, 2026-11-28

A MEASUREMENT of one tree: the package of commit 40fee47a3 (the kit re-cut on the twelve pathway courses, KITE
the owner's edit), the BZDEV=1 build, on MartyPC's `os8088_5150_cga_gla`, `os8088_5150_herc_gla` and
`os8088_xt_vga`. Each course's shipped ROUTE DEMO replayed through R (a play's cost), the speaker at S's AUTO
(the song playing), every frame's flip logged by `bonanza_perf.measure(key="KeyR")` - the instrument of
`--baseline`'s R table. ONE run each. The script was a by-hand scratch run, not a row.

ON TIME is a frame shown at the card's target: one refresh on the CGA (59.9 Hz) and the Hercules (50.8 Hz), two on
the VGA (35 Hz latched, SPEC.md 142.46.10); LATE is a frame held past 1.5 targets; LONGEST the longest run of late
frames. BUSY is a frame's clocks less the retrace wait; the BUDGET one target period (CGA 79.6k, Hercules 93.9k,
VGA 136k clocks). STEPS/S is the physics rate, 54.6 real time. MartyPC models no real card's wait states.
LODE and KEEP are not finished courses; they are measured for the record.

| course | card | on time | fps | target | late of frames | longest | busy mean | busy p95 | busy max | steps/s |
|---|---|---|---|---|---|---|---|---|---|---|
| ROLL | CGA | 99.6% | 59.7 | 59.9 | 7 of 1852 | 2 | 42,438 | 64,479 | 100,458 | 54.6 |
| ROLL | Hercules | 99.9% | 50.8 | 50.8 | 2 of 1576 | 2 | 44,103 | 66,148 | 99,230 | 54.6 |
| ROLL | VGA | 100.0% | 36.9 | 35.0 | 0 of 1146 | 0 | 58,237 | 86,176 | 106,039 | 54.6 |
| HOP | CGA | 98.9% | 59.3 | 60.0 | 16 of 1517 | 3 | 43,151 | 65,450 | 99,992 | 54.6 |
| HOP | Hercules | 100.0% | 50.9 | 50.8 | 0 of 1302 | 0 | 45,478 | 66,773 | 91,632 | 54.6 |
| HOP | VGA | 100.0% | 38.4 | 35.0 | 0 of 983 | 0 | 61,082 | 93,190 | 122,213 | 54.5 |
| DOWN | CGA | 94.2% | 56.6 | 59.9 | 149 of 2571 | 7 | 48,338 | 82,325 | 138,278 | 54.6 |
| DOWN | Hercules | 96.1% | 48.9 | 50.8 | 87 of 2221 | 9 | 51,195 | 89,005 | 155,935 | 54.6 |
| DOWN | VGA | 99.2% | 35.2 | 35.0 | 12 of 1599 | 2 | 70,689 | 117,120 | 166,310 | 54.6 |
| KITE | CGA | 93.2% | 56.1 | 59.9 | 124 of 1815 | 6 | 52,153 | 84,338 | 125,900 | 54.6 |
| KITE | Hercules | 97.1% | 49.4 | 50.8 | 46 of 1600 | 4 | 54,128 | 89,143 | 128,788 | 54.6 |
| KITE | VGA | 98.2% | 35.2 | 35.0 | 20 of 1141 | 2 | 76,114 | 123,155 | 174,680 | 54.6 |
| MILL | CGA | 91.0% | 54.9 | 59.9 | 273 of 3033 | 12 | 50,949 | 88,269 | 187,667 | 54.6 |
| MILL | Hercules | 95.5% | 48.6 | 50.8 | 122 of 2688 | 15 | 52,494 | 90,638 | 185,338 | 54.6 |
| MILL | VGA | 97.4% | 34.6 | 35.0 | 49 of 1911 | 2 | 76,980 | 128,386 | 261,920 | 54.6 |
| CASTL | CGA | 92.2% | 55.6 | 59.9 | 246 of 3163 | 10 | 49,793 | 87,878 | 161,401 | 54.6 |
| CASTL | Hercules | 96.0% | 48.9 | 50.8 | 112 of 2780 | 6 | 51,813 | 89,704 | 155,750 | 54.6 |
| CASTL | VGA | 98.0% | 34.7 | 35.0 | 39 of 1974 | 2 | 73,914 | 122,860 | 222,819 | 54.6 |
| LODE | CGA | 95.7% | 57.4 | 59.9 | 89 of 2051 | 5 | 46,479 | 79,291 | 123,731 | 54.5 |
| LODE | Hercules | 98.9% | 50.3 | 50.8 | 20 of 1796 | 3 | 48,556 | 79,938 | 115,482 | 54.6 |
| LODE | VGA | 99.8% | 36.7 | 35.0 | 3 of 1309 | 1 | 65,264 | 106,545 | 163,281 | 54.6 |
| KEEP | CGA | 71.6% | 44.7 | 59.9 | 429 of 1508 | 31 | 64,611 | 140,344 | 285,951 | 53.4 |
| KEEP | Hercules | 73.4% | 39.0 | 50.8 | 350 of 1316 | 27 | 72,067 | 158,952 | 297,354 | 53.4 |
| KEEP | VGA | 86.9% | 30.5 | 35.0 | 135 of 1029 | 8 | 96,814 | 196,355 | 346,691 | 53.5 |

## Read

- ROLL and HOP hold the refresh on every card (99 - 100%).
- DOWN, KITE, MILL and CASTL: at least 91% on the CGA, 95% on the Hercules, 97% on the VGA. On the CGA their p95
  frame is 103 - 111% of the 60 Hz budget, so the late frames are the busiest 5 - 9%, singly or in short runs
  (MILL's longest 12, CASTL's 10).
- KEEP is the outlier: 72% on the CGA, 73% on the Hercules, runs of 31 and 27 late frames, p95 176% / 169% of the
  budget, and its step rate falls to 53.4 (the game clock slips about 2%).

## Size: the prototype courses (MEASURED on the same BONANZA.O88, 236,838 bytes)

| | course part | demo | total |
|---|---|---|---|
| FIRST | 1,830 | 41 | 1,871 |
| MOON | 6,726 | 418 | 7,144 |
| PEAK (summit) | 8,153 | 536 | 8,689 |
| PLAY (playground) | 17,746 | 372 | 18,118 |
| the probe family, PLAYGROUND's alone | | | 309 |
| **the four** | 34,455 | 1,367 | **36,131** |

Without them BONANZA.O88 is about 200,700 bytes (about 200 of `bonanza360.img`'s 354 clusters, from 235); with
the kit cut from the eight real courses alone (`KIT_POOL` of those eight, built in a private tree) about 199,700:
that kit packs 2,615 bytes smaller (5,416 against 8,031) and the eight carry 1,629 bytes more of their own pieces,
a net 986. The empty course and demo rows stay (BZ_CRS_MAX reserves them), and page 2 of the pathway map, which
holds the stand-ins' pads, is not counted.

