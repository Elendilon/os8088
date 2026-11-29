# BONANZA's real courses after the second speed pass (2026-11-29)

A measurement of one tree: `bounce-bonanza` at 3c193ca, which carries the
second speed pass's merged work (docs/plans/BONANZA-SPEED-SIZE-PASS-2.md
section 2: the scheduler's pre-step, the see-saw, archway and glass, the
physics step, the props walk, compose, the kit and the packer) plus the exit
check and the whole-row refill (3c193ca). The previous measurement is
docs/reports/BONANZA-COURSE-PERF-2026-11-28.md, taken on the same
instrument; this file does not edit it.

## How

`docs/plans/bonanza-pass2-patches/bzprof.py` on MartyPC (the cycle-exact
4.77 MHz 8088): the BZDEV=1 build, each course's shipped ROUTE DEMO loaded
and replayed through R under logged breakpoints, which cost the guest no
cycle. Sound on. One run per course and card; the three cards ran at once
on one host, which cannot move an emulated cycle count. LATE is a frame held
past 1.5 targets (one refresh on CGA and Hercules, two on VGA). Two runs of
one build differ by about 1.5 points of on time from the run's phase against
the retrace.

## Result

On time, then late frames of all frames, before (2026-11-28) and now:

| course | CGA before | CGA now | Hercules before | Hercules now | VGA before | VGA now |
|---|---|---|---|---|---|---|
| ROLL | 99.6% | 99.9% (2 of 1857) | 99.9% | 100.0% (0 of 1578) | 100.0% | 100.0% (0 of 1147) |
| HOP | 98.9% | 99.5% (7 of 1525) | 100.0% | 100.0% (0 of 1301) | 100.0% | 100.0% (0 of 987) |
| DOWN | 94.2% | 96.7% (87 of 2631) | 96.1% | 98.4% (36 of 2271) | 99.2% | 99.3% (12 of 1608) |
| KITE | 93.2% | 97.1% (55 of 1884) | 97.1% | 99.2% (13 of 1633) | 98.2% | 99.6% (5 of 1158) |
| MILL | 91.0% | 97.7% (74 of 3237) | 95.5% | 99.0% (29 of 2782) | 97.4% | 99.6% (7 of 1958) |
| CASTL | 92.2% | 98.6% (47 of 3361) | 96.0% | 99.5% (14 of 2879) | 98.0% | 99.7% (7 of 2019) |
| LODE | 95.7% | 98.4% (33 of 2106) | 98.9% | 99.6% (8 of 1807) | 99.8% | 99.7% (4 of 1279) |
| KEEP | 71.6% | 88.3% (204 of 1750) | 73.4% | 89.8% (154 of 1508) | 86.9% | 94.0% (67 of 1117) |

Frames a second now (target CGA 59.9, Hercules 50.8, VGA 35.0):

| course | CGA | Hercules | VGA |
|---|---|---|---|
| ROLL | 59.9 | 50.9 | 37.0 |
| HOP | 59.6 | 50.8 | 38.5 |
| DOWN | 58.0 | 50.1 | 35.4 |
| KITE | 58.2 | 50.4 | 35.8 |
| MILL | 58.6 | 50.3 | 35.4 |
| CASTL | 59.1 | 50.6 | 35.5 |
| LODE | 59.0 | 50.6 | 35.8 |
| KEEP | 52.9 | 45.6 | 33.8 |

KEEP's longest late run is now 5 frames on CGA, 4 on Hercules, 2 on VGA.
The game keeps 53.6 to 54.4 physics steps a second on every course and card
(54.6 is the clock's rate).

## Read

- Every real course is at least 96.7% on time on CGA, 98.4% on Hercules and
  99.3% on VGA, except KEEP.
- KEEP moved most: 71.6% to 88.3% on CGA, 73.4% to 89.8% on Hercules, 86.9%
  to 94.0% on VGA. It is still the one course that drops frames you would
  notice.
- The VGA keeps the old wait rule (the pre-step measured worse there), so its
  gain is the other pieces' work alone.
- **Busy means are not comparable with 2026-11-28's on CGA and Hercules.**
  The pre-step moves steps out of the frame's busy span into the retrace wait,
  so busy fell more than the work did. On time and late frames are the
  comparable figures.

## What is left

KEEP's late frames are the window-refill step: 80.9k clocks on average at
3ab8de3, more than a whole CGA frame. The plan's section 5 is the work on it.
The dispatcher, wind and see-saw refill changes now being built are aimed
there.

The raw logs and per-frame JSON for this run were in the session's scratch
directory and are not kept.
