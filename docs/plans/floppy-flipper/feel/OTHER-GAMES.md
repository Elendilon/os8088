# What other pinball games do about "how hard", with a key that is only up or down (lead, 2026-12-24)

Primary sources are beside this file (fetched from GitHub): Visual Pinball X's `hitflipper.cpp`
(vpinball/vpinball), the Space Cadet decompilation's `TFlipperEdge.cpp` / `TFlipper.cpp`
(k4zmu2a/SpaceCadetPinball), and the VPin Workshop example table's script with nFozzy's and
Rothbauer's flipper code (`vpw-example-script.vbs`).

## 1. A real machine (measured; the comment at the top of VPX's hitflipper.cpp, by Paul Stevens)

- WPC-95 Monster Bash, right flipper: coil energised to end-of-stroke switch, the WHOLE upswing:
  **19 to 24 ms**. Coil off to the switch open again, the fall: **89 ms**.
- "Flicking the flipper button to simulate a tap pass": button press to release **0.9 to 13.6 ms**
  in 16 of 17 tries (most about 10 ms); the one "hard" flick, 22.9 ms, "was still not a full-on
  power flip". Button to coil 0.3 to 4 ms.
- Its conclusion: "flipper button presses for tricks, tap passes, etc, have to be very short ...
  the button press has to be sampled at as high a rate as possible (1 ms = 1000 Hz, or faster)".

So a real tap pass is a coil pulse of a few ms: a PARTIAL stroke, cut short. It is made with a flick
of a leaf switch, which a finger can close for 1 to 13 ms. A keyboard key cannot be pressed for less
than about 60 to 120 ms (the owner's figure: 80 to 120), which is three to five whole real strokes,
and this game looks at its keys every 28.5 ms. **On a real machine the tap IS a matter of time, but
on a scale no keyboard reaches: to the player it is pressure.** The owner's reading is right.

## 2. Space Cadet (1995), the PC pinball most people have played: THE LEVER, and nothing else

`TFlipperEdge::EdgeCollision`: the flipper turns at one fixed speed. A ball met by its front gets

    boost = CollisionMult x dot(face normal, collision direction) x |MoveSpeed| x sqrt(distanceSq / DistanceDivSq)

- the flipper's speed times HOW FAR FROM THE PIVOT the ball is, as a fraction of the flipper's
  length. No boost inside the base circle. A flipper that is not moving has an elasticity that
  falls from the base to the tip (`(1 - distance/length) x Elasticity`). No press length anywhere,
  no cap, no slow stroke: the same flip every time, weak at the base and strong at the tip. No tap
  pass exists there.

## 3. Visual Pinball X: a flipper with mass and a coil that ramps, keys read 1000 times a second

- The flipper is a body with inertia; a torque turns it; the ball's weight on it and its impulse
  slow it (a ball near the tip loads it more). The ball leaves with what the contact gives: the
  lever falls out of the physics.
- `UpdateVelocities`: the torque goes LINEARLY up to the coil's strength at a rate set by "Coil Ramp
  Up" ("simple model for coil hysteresis"; at 3 about 30 ms to full force). A press let go early
  leaves a stroke that never got to full torque: a partial, soft stroke. That is its tap pass.
- The community script (nFozzy, Rothbauer; `vpw-example-script.vbs` 2352-2445): at the START of a
  stroke the ramp-up is made slower on purpose - `FlipperCoilRampupMode` 0 fast (2.5), 1 medium (6),
  **2 slow (8.5) "tap passes should work"** - and fast again at the end. I.e. to make a tap pass
  possible for a person at a keyboard they SLOW THE BEGINNING OF EVERY STROKE, and offer it as a
  setting because it costs feel: forum posts say a higher ramp-up "adds more latency between
  pressing the flipper button, and seeing the flipper move" and many players set it to 0.
- The same script corrects the ball's leaving speed BY WHERE IT WAS ALONG THE FLIPPER (`AddPt
  "Velocity"`: x0.85 at the base to 15% along, 0.95 from 23%, 1.0 at 62%, 0.945 past the tip) and
  scales corrections by `PartialFlipCoef`, how far the flipper had turned when it met the ball.
- Staged flipper keys exist for tables with an upper flipper: on the real cabinet the button has
  two leaf switches, a light press works the lower flipper alone and a full press both; the
  simulators map the second stage to a SECOND KEY or to an analog trigger.

## 4. The commercial simulations

Pinball FX (Zen): reviewers and players say that in the current game a tap pass cannot be made at
all ("you can't pass the ball"); its "realistic physics" is argued over. The Pinball Arcade's
"flipper physics 3.0" threads are the same argument. What digital players use instead are the moves
that need no pressure: the post pass, the bounce (dead) pass, the drop catch, the live catch, the
cradle and a shot chosen by WHERE the ball is when the key goes down.

## 5. What was not found

No game that gives the keyboard a "soft flip" key was found. The nearest things are the staged
second key (3) and a real cabinet's flick (1), which a soft key would be the honest equivalent of.

## 6. What it says to us

- The owner's physics - the flipper at its own speed, the ball going less far from the base - is
  what Space Cadet does outright and what VPX's physics gives. It is the common answer.
- A tap pass by the LENGTH of a key press needs a stroke slower than a person's tap. VPX slows the
  start of every stroke, as an option; our model slows the whole stroke when the ball is near the
  base. Both pay for it in the flipper's feel. With a stroke of 60 to 90 ms and taps of 80 ms and
  up, the length of a tap cannot meter anything on a flipper that moves at its own speed.
- So with a fast flipper the pass has to come by another channel: WHERE the ball is (a curve that
  makes a ball at one place hop to the other flipper), or A SECOND KEY PAIR for a soft flick (the
  owner's idea: a partial stroke, as a real 5 to 10 ms flick gives - the flipper rises part of the
  way at its own speed and falls back).
