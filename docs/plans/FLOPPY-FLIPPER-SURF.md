# The surf table - six designs, and what became of them

**The owner's answer to the first pass (2026-12-25):** the water of OUT THE BACK and the
water and beach of HIGH TIDE are liked; "humans don't twist well to become our
'flippers'"; the flipper paddles are loved, and "Hang Eight works - an octopus can bend
that way". So: another round, on one idea made of those three. Section 13 is it.

**The owner chose EIGHT WAYS (2026-12-25)**, with three notes: make the upper display part of
the picture ("a blimp maybe?"), a quality pass on "the stork and guy sitting, and anything
else you think is weak", and then a playable table. Section 14 is that.

**Status: blue sky, for argument.** The owner asked for the next table to be a
surf table: a sunny beach, waves, a surfboard and, this being Floppy Flipper, a
character with swim fins; ideas for mechanics and storyboards first, not held to
the engine as it stands, at the quality of Event Horizon, 640K and ESCAPEMENT,
with a lot of palette animation, and copying none of them. All six are painted,
with storyboards that play (section 12). Nothing here is decided, no layout has been played, and no engine work has started. Section 9
says what each would ask of the engine.

| | in one line | what is new in the *play* | who wears the fins |
|---|---|---|---|
| **OUT THE BACK** | the waterline runs across the middle, and under it the ball falls *up* | one pair of flippers in the middle of the table, kicking up into the sky or down into the reef | Juno, sitting on her board, feet in the water |
| **HIGH TIDE** | a beach from the air, and the sea is coming in | the shoreline moves; every wave pushes the ball down the beach and its backwash carries it up again | Floyd, face down on a towel, reading |
| **THE GREEN ROOM** | inside one enormous wave, and you have a camera | you steer the surfer who is up in the wave, and the picture you take of him is the score | Dutch, the photographer in the water |
| **LONGBOARD** | the table *is* a surfboard, afloat, with no side walls | the swell tips it; a ball over the side is a race between the sea and your dog | Biscuit, a dog in four fins |
| **HANG EIGHT** | an octopus wants to surf, and is short of six fins | every fin you find is another flipper: the table starts with two and ends with eight | Ocho |
| **RIPTIDE** | the currents are the table, and you can move them | three sandbars you shift re-route the water that carries the ball; after sundown only your own wake shows it | Mabel, who swims a mile before breakfast |

## 1. What they were held to

- **A screen at a time.** The player sees 200 lines of 640. The owner said of an
  earlier table that it "looks good as a whole table, and we only see small parts
  of it at once". So every 200 lines has one thing with character, something the
  player works, moving water, and a way to read the state of the game without
  going to look for it.
- **Something to do on every screen.** Event Horizon was measured at 66% of play
  with the ball touching nothing. No table here has a stretch with no flipper,
  paddle or current in it.
- **Not the shapes we have.** No arch with top lanes, no orbits round a centre
  toy, no ramp round the back (Event Horizon); no slots, wall of bricks, captive
  ball or parts to buy (640K); no rail with points, no pendulum, no turning
  wheels, no creature that asks for things in turn, no time running back
  (ESCAPEMENT). A whirlpool is a black hole with a tan: none of them has one.
- **One idea each that only the sea would give you**: buoyancy; a tide; the
  inside of a wave; a hull that rolls; something with eight legs; a rip.
- **The finned character does the flipping.** The flippers are always somebody's
  feet.

## 2. The trick underneath: water is a two-axis canvas

Every pixel of water is numbered by two things: its **phase**, how far along the
way the water is going, and its **level**, its own texture (glass, ripple, glint,
foam). Sixteen phases by five levels is 80 colours, 33 writes a frame on average.
The picture's texture stands still and light and foam pass through it, which is
what water does. No pixel is drawn. `floppy-flipper/surf/surfkit.py` has it.

What falls out of it, and is used below:

1. **A wave you can see is a wave that can push.** The phase that lights the crest
   is one number; the same number is the force on the ball. The picture and the
   physics cannot disagree, and neither costs more than the other did alone.
2. **A tide is a threshold.** Number the beach by height and one number says how
   far up it the sea has come, with a foam edge.
3. **A set is a program.** Small, small, big; a lull; a rogue. The timing is data.
4. **Direction is free.** Up the face of a wave, round an island, out through a
   gap: the phase is whatever shape is painted.
5. **Weather is art colours.** Noon, a squall, gold, dusk and night are 64 writes.
6. **Glow.** A cell of water is one colour; the rules can light it. A ball can
   leave a wake that stays.

## 3. OUT THE BACK

*Past the breakers, where you sit and wait for one.*

**The idea.** The table is cut through the sea like an aquarium. The top half is
sky, headland and pier; the bottom half is the reef; the waterline runs across the
middle, and Juno sits on her board in it, bored, with her feet in the water. Her
two big yellow fins are your flippers and they are **in the middle of the table**.

**The hook: two gravities.** Above the water the ball falls. Below it the ball is a
beach ball, and beach balls *float*: it falls **up**. Everything comes back to
Juno. A ball bobbing over her fins is kicked up into the sky; a ball rising
beneath them is kicked **down**, deep, into the reef. The same two keys, the same
two fins, two tables. Going through the gap between them is not a loss; it is a
change of world.

**So what loses a ball?** Two things you can see coming.
- **The sides.** The surface drifts. A ball left bobbing is carried off toward the
  rocks (left) or the shore (right). Kick it before it goes.
- **Breath.** Under water a string of bubbles runs out, and Juno's cheeks go from
  pink to blue. Out of air, the ball goes flat and sinks to whatever lives in the
  dark. Clams and air pockets give more.

**The layout** (640 lines). Shape: an hourglass on its side walls, narrow at the
waterline, two wide rooms.

| y | zone | what is there |
|---|---|---|
| 0-70 | the sky | a biplane tows **display 1** as its banner, at (104, 14). Sun with turning rays, top left. Three gulls glide to and fro as bumpers, about (70, 84), (160, 96), (226, 72) |
| 70-200 | the headland and the pier | left, a cliff with a striped lighthouse whose beam sweeps; the **pelican** on a post at (50, 176): his beak is a flipper (left key) and his pouch holds balls (the lock). Right, a pier on legs from x 236: a boy's fishing line hangs from it with a hook (a capture that reels the ball up), three pilings as targets |
| 200-300 | the swell | hills of water in three depths, a set walking toward you. A buoy at (252, 262), its bell a bumper, that rocks with each wave |
| 300-340 | **the waterline** | y 320. Juno faces us astride the board, head and body behind the play. Fins: pivots (108, 330) and (212, 330), tips (147, 330) and (173, 330) at rest; they sweep up *or* down 40 degrees. Rocks to x 40 on the left, a sandbank to x 280 on the right, with the drift-off gaps between |
| 340-430 | the shallows | shafts of light, a net of sun on everything, the board's shadow; a shoal of silver fish that wheels as one (a moving target) |
| 430-480 | the wreck | **display 2** at (96, 432), the glass of a sunken television. Kelp to the left that slows a ball and hides things |
| 480-640 | the reef | a giant clam at (74, 560) that opens and shuts (scoop: a pearl, or air); anemones as soft bumpers; a moray with three holes; coral lamps; and across the whole foot, in the dark, **an eye** |

**The rules.**
- **Sets.** Every 40 seconds three waves come. The waterline itself lifts as each
  passes. Kick a ball onto the shoulder of the third and it **rides**: carried along
  the crest to the pier, and paid by how late you left it. That is the shot of the
  table and it needs no target, only patience.
- **Juno's list** is a surf log: *a gull, a pearl, a ride, the eel, the bell.* Any
  order; a full page is a better board (longboard, fish, thruster), and a better
  board rides a bigger wave.
- **Pelican:** three balls in the pouch and he takes off across the sky and drops
  them one at a time.
- **The Big One.** The eye at the bottom opens a little more with every ball that
  goes flat. Fully open, he comes up: a whale lifts the waterline sixty lines, the
  drift stops, everything pays five times, and Juno, for once, stands up.

**The look.** The only table in cross-section. Hard sun and white cloud over
aquarium blue going down to ink. *Noon, a squall, gold, and the deep.*

## 4. HIGH TIDE

*It was a perfectly good spot when he put the towel down.*

**The idea.** Straight down on a beach, from a gull's height. The sea is at the
top, the boardwalk at the bottom, and between them everything people bring to a
beach. Floyd is at the foot of it, face down on his towel with a paperback, his
feet up behind him in blue swim fins, waggling. They are the flippers.

**The hook: the sea comes in, and goes out.** The shoreline is not where it was.
There are four heights of tide, and what is under water plays differently: rock
pools flood, sand that was a wall is gone, a wreck and starfish appear at low
water, the river changes its mind. And every ten seconds **a wave runs up the
beach**. Its front shoves the ball down toward Floyd. Then it drains, and the
**backwash carries the ball up the table** with it, for nothing, if you can keep it
in the wet. You learn to wait for the wave.

**The second hook: the castle.** In the middle of the beach you are building a sand
castle and the sea is coming for it. Buckets of sand (shots) raise four towers, a
wall and a flag. High water eats what is not behind the wall. It is the only thing
on the table that is yours, and you can see it from both flipper screens.

**The layout** (640 lines). Shape: open and wide, no top; soft sand banks and
driftwood for walls, a shore that slants down to the right.

| y | zone | what is there |
|---|---|---|
| 0-110 | the sea | lines of breakers coming down the screen, surfers in them (one falls off, always the same one), a moored **swim raft** at (90, 62) that bobs, and is a trampoline; **display 1** at (176, 20), painted on a barge advertising ice cream. A jet of a hire boat's wake |
| 110-220 | the break | the **pier** from the right-hand side, planks you roll on, over the water, ending in a drop at (150, 128). A flipper at its root, right key, (292, 206): a lifeguard's paddle. The sandbank |
| 220-330 | the wet | the swash. **Rock pools** on the left at (56, 276): an anemone, a hermit crab, a starfish, each a lamp under water that moves; the crab runs sideways along the tide line, carrying things off |
| 300-420 | the sand | **the castle**, centre (176, 360), 70 across: four towers, a keep, a moat the water really fills. **Three beach umbrellas** as bumpers, seen from above: striped discs that spin when hit, (62, 372), (262, 330), (276, 402) |
| 420-470 | the dry | **display 2** at (96, 420): the screen of a transistor television on a picnic rug, aerial up. An upside-down cool box is a scoop on the right |
| 470-640 | the towel | Floyd's calves and fins: pivots (110, 588), (210, 588). On the left **the creek**, down a gully from the boardwalk to the sea: at low tide it *runs up the table* and an outlane is a free ride; at high tide it backs up, and is just a hole. On the right a long bank of sand with a deck chair for a slingshot. His head, his hat and his book are the apron |

**The rules.**
- **Low, half, high, spring.** The tide turns with the score and the clock, and the
  lifeguard's flag says which way it is going.
- **At low water** you collect: pools, wreck, castle sand, all lit. **At high water**
  you defend: each wave is announced, and a ball that meets it in the moat breaks it.
  A castle standing when the tide turns pays, and gets a storey higher.
- **The seventh wave** is the big one. It takes the ball right to the towel and
  right back out to sea.
- **Things float off.** Floyd's sandals, book, lunch, in that order. Hit them back
  out of the wash or he is that much sadder. When the hat goes he gets up.
- **Spring tide**, the final mode: the whole beach goes under, umbrellas and all,
  Floyd floats off on his towel, and the entire table is one sheet of sea with the
  castle standing in it. Hold it for seven waves.

**The look.** The brightest: coral sand, striped cloth, turquoise glass. Long blue
shadows. *Low water, high water, evening, spring tide.*

## 5. THE GREEN ROOM

*What surfers call the inside of the wave.*

**The idea.** One wave, the wave of the decade, standing up and curling over the
whole table, for ever. You are not the surfer. You are Dutch: moustache, helmet,
swim fins, floating on his back in the impact zone with a camera in a yellow
housing, as the people who take those pictures really do. His fins are the flippers.
His shutter is the third key.

**The hook: get the shot.** In pinball you make shots. Here you *take* them. A
**press of the shutter freezes the table** for a blink, white, and what was
happening goes on the display as a photograph: where the ball was, what the Kid was
doing, how close, how much spray. Thirty-six on a roll. Ten thousand for a ball in
an empty sea; a quarter of a million for ball, board and lip in one frame. The
roll's contact sheet is the bonus. Five keepers are a magazine cover.

**The second hook: you steer the Kid.** Up in the wave a surfer is trimming across
the face, and he is under the same two keys. Left, he drops and cuts back; right, he
climbs. His board **is the upper flipper, and it moves**: the ball bounces off it.
So while the ball is up there you are surfing, and you are lining up a picture.

**The layout** (640 lines). Shape: a nautilus. The face is a slope that runs up the
left, over the top and down the inside of the lip on the right.

| y | zone | what is there |
|---|---|---|
| 0-60 | the lip | the crest throwing forward, spray blowing back off it into blue sky; a helicopter; the ball rides over here from left to right if it was hit hard enough |
| 60-250 | **the tube** | an almond of daylight seen down the barrel, centre (196, 150), 130 wide: the beach, palms and a headland in it, bright. Round it the roof and the face, green glass with the sun coming through. The Kid's track is an arc across the face from (70, 236) to (232, 206), one board long at a time. The curtain falls on the right, a sheet of water a ball can burst through |
| 170-218 | on the face | **display 1** at (8, 176): the prints drying, the picture just taken |
| 250-360 | the pocket | the steepest water. Everything streams up and to the left here, and takes the ball with it. A side flipper on the left, (26, 330): the rail of an abandoned board. Three rubber **buoys** as bumpers in the foam |
| 360-430 | the foam ball | the white explosion, which throws a ball anywhere. The rescue ski crosses it (moving target; hit it and he tows the ball back up to the lip) |
| 430-480 | **display 2** at (96, 432) | the back of Dutch's camera: viewfinder, frames left, light meter as the timer |
| 480-640 | the impact zone | Dutch on his back, fins up: pivots (110, 590), (210, 590). Reef heads show through the water when it draws back; between two of them on the right, the channel, a way out to the lip again. A current runs across the flippers from left to right as the wave draws |

**The rules.**
- **Assignments.** The editor wires what he wants: *COVER: MAN AND BALL. TWO PAGES:
  INSIDE THE LIP. BACK: WIPEOUT.* You choose which to try.
- **A wipeout is a picture too.** Drain and you are **held down**: the camera goes
  under with Dutch, into the dark and the bubbles, and you **kick, left, right, left,
  right**, with the fins, to the light. Get there before his air is gone and the ball
  is still yours. Everybody mashes the flippers when the ball is lost. Here it works.
- **The light goes.** Noon is flat; the pictures are worth most in the last gold
  minutes of a ball, so you keep film back.
- **The Kid gets better** with every keeper: he stands, trims, crouches, hangs ten,
  goes over the falls and comes out.
- **The final mode, the cover:** one frame left, the wave goes twice the height,
  everything slows. One press.

**The look.** Bottle green lit from behind, gold and white. The most *moving* of the
six: the whole wall streams. *Morning glass, noon, gold, and held down.*

## 6. LONGBOARD

*Nine foot six of polished balsa, and nothing round the edge.*

**The idea.** A longboard fills the table: a long pointed oval, seen from above,
honey wood and red stripes under gloss, with a day out lashed to its deck. All round
it is the sea, going by. The flippers are a pair of swim fins strapped across the
tail. Biscuit is in the water. Biscuit is a dog, with a swim fin on each foot.

**The hook: there are no side walls.** The rails are low. A ball that reaches them
slowly rolls along; a ball that hits them hard goes **over the side**. It floats
there. Biscuit has seen it. He is off, paddling round the board, ears back: if he
gets to it before it drops astern, he noses it back on, *where you want it*: at the
rail he comes in by. **So you watch your dog.** He is on one side of the board at a
time; a ball lost on his side is a free throw, one lost on the other is a race.

**The second hook: the deck tips.** Swells pass under, seen as a bar of light
crossing the water and then the wood. As it lifts one rail, the ball rolls to the
other. Lean against it (the nudge keys are your weight, and there is no tilt for
leaning well), or use it: some shots only exist while the deck is tipped.

**The layout** (640 lines). Shape: the board itself, widest 252 at y 330, nose at
(160, 14), square tail at y 628. Water outside it, 24 to 130 wide.

| y | zone | what is there |
|---|---|---|
| 0-120 | the nose | **ten toes**: ten lamps in two curves where they would hang. A ball that rolls off the tip goes round under the nose and is thrown back on by the bow wave. A flying-fish shoal. **Display 1** at (96, 84), inlaid in the deck as the maker's plate |
| 120-250 | forward | wax: rough patches that slow a ball, and hold it. A **tiki mug** tower (bash: it slops), a row of leaning paperback-size **surf wax tins** as stand-ups. A flipper on each rail that belongs to a crab in one odd fin: left (62, 232), left key; right (258, 212), right key |
| 250-400 | amidships | the **stringer**, a dark spline of wood down the middle, standing proud, with two gaps in it: the board is two halves until you find the way through. Left, a **cool box** whose lid lifts (scoop). Right, a wind-up gramophone in its case, horn up: it swallows the ball and blows it out |
| 400-450 | **display 2** at (96, 402) | a portable radio, lashed down |
| 450-640 | the tail | the fins: pivots (112, 584), (208, 584), on a strap. No outlanes: the *water* is the outlane, both sides, and Biscuit's. A leash trails astern with a rubber duck on it |
| outside | the sea | bow wave, wake, two dolphins that keep pace, a turtle; a **grey fin** that circles the other way from Biscuit, and is as fast as he is |

**The rules.**
- **Paddle, catch, ride.** Shots paddle the board: the water goes by faster. Fast
  enough when a swell comes and you have **caught it**: spray, wind, the tail lifts,
  the ball now rolls *toward the nose*, and for twenty seconds you play uphill side
  down, off the crabs' fins, for the toes. Ten toes over is **hang ten**.
- **Tricks for Biscuit.** Each fetch in a ball is worth more. Three without a miss
  and he shakes himself, and everything on deck lights. He gets tired: his ears tell
  you.
- **The grey fin** turns out, at the end of its story, to want to play fetch too.
- **The final mode, big Sunday:** six waves in a row, each tips the deck further, the
  day out slides about, and Biscuit rides on the nose.

**The look.** Warm varnish on moving blue; stripes, inlay, wood grain, gloss that
slides as the deck tips. *Flat calm, swell, on the wave, evening.*

## 7. HANG EIGHT

*He has the board. He has the wave. He has two fins, and eight feet.*

**The idea.** At the foot of a sunlit tide pool lives Ocho, an octopus who has
watched the surfers go over for years. Now he has found a surfboard, and a pair of
swim fins. You need a full set. He lies at the bottom of the table and his **arms go
all the way up it**, over the rocks, through the holes, round the corals, so there is
an arm of his on every screen.

**The hook: find a fin, get a flipper.** You begin with the two at the bottom. Six
odd fins are in the pool: pink, lime, orange, one a child's, one a frogman's. Knock
one loose and an arm feels its way to it, pulls it on, and from then on **there is
another flipper there**, on your left or right key. Two become four, then six, then
eight. Shots that were luck become shots. The table does not get redecorated as you
play; *you* get bigger. Lose a ball and a crab may make off with one.

**The second hook: he wears his heart on his skin.** Octopuses change colour, and
palette animation was made for it. Calm, he is freckled rust. He blushes when you
score, goes white when the ball nears the drain, runs with stripes when he is
hunting, flashes blue rings when he means it, and when he wants to hide he is the
rock. His arms do it too, wave after wave, from his head to their tips, *toward the
thing worth hitting*: he is pointing.

**The layout** (640 lines). Shape: four rounded pools, one above another, joined by
gaps; reef rock for walls, no straight line anywhere.

| y | zone | what is there |
|---|---|---|
| 0-150 | the surf | the sea coming in over the reef's edge in white steps, and running down into the first pool. The **surfboard**, jammed in a cleft at (226, 56), loosened a bit by every hit. **Display 1** at (24, 30), a holed enamel beach sign |
| 150-300 | the urchin pool | three urchins as bumpers, their spines rippling. A **sea-star** at (92, 214) with five arms to touch. Arms 7 and 8: (30, 262) left, (290, 244) right. A blowhole that fires the ball up the table when a wave has filled it |
| 300-430 | the garden | anemone meadow (soft, slows and sways, clownfish in it); a **moray's** cave on the right, where a fin is guarded; a glass bottle on the sand, a ball lock, three to fill it. Arms 5 and 6: (24, 404), (296, 380) |
| 430-480 | **display 2** at (96, 432) | an old brass diving helmet's window |
| 480-640 | Ocho's hole | Ocho himself, head at (160, 604), two eyes, looking at the ball; arms 1 and 2 are the main flippers, pivots (108, 578), (212, 578). Arms 3 and 4 higher up, (38, 520), (284, 508), and once they have fins they close the outlanes. Shells, a teapot, a wrench: his collection is the apron |

**The rules.**
- **Six fins, six small stories:** dig one out of the sand with a wave's help, win one
  from the moray, ransom one from the crab, untangle one from a net, find one under
  the star, and one is on somebody's foot.
- **Two fins at once** is a handshake: an arm that has caught the ball can pass it to
  the next. With eight, a ball can go from the drain to the top hand over hand, and
  that chain is the table's big score.
- **Camouflage:** press nothing for three seconds and he vanishes; what swims by is
  worth more while it does not know.
- **Ink** is the save: one a ball, a black cloud over the drain, and the ball bobs out.
- **The final mode, hang eight:** all eight fins and the board free. The pool floods,
  the board goes over the falls and he is on it, a fin on every edge, and for forty
  seconds every flipper on the table is a foot on the board.

**The look.** Clear green water over pink and orange reef, sun netted across all of
it. *Low water, noon, moonlight, and whatever Ocho is feeling.*

## 8. RIPTIDE

*Never swim against it. Swim across.*

**The idea.** A lagoon behind a reef, from the air: palms, white bars, a wooden jetty,
and water that is always going somewhere. It comes in over the reef, winds between
the islets, and goes out again by one deep gap. The current **is** the table's lanes.
There are no rails and hardly any walls.

**The hook: you move the water.** You can see the streams, long bright threads
sliding through the shallows, and a ball in one is carried along. Three **sandbars**
lie across the places where the streams part. Hit a bar's marker and it shifts: the
gap it stood in opens, the other closes, and the whole river of light on that part of
the table **swings round to a new course** and stays there. Three bars, eight
lagoons. One takes everything straight out to sea. **Not solved:** as painted, every
stream runs down the table. The long ride from the fins to the reef needs a current
that runs up, an eddy along one shore, and there is no room drawn for it yet.

**The second hook: sundown.** The sun crosses the table as you play. After it sets the
water is black, and the streams cannot be seen, except where something moves: the
ball leaves a **wake of blue light** that stays and drifts off *with the current*. So
the way to see the table in the dark is to play it. Every patch lit scores, and a
lagoon lit from shore to shore is the dawn.

**The layout** (640 lines). Shape: a long S of water round two islets; irregular
shores, no straight wall.

| y | zone | what is there |
|---|---|---|
| 0-120 | the reef | surf along the top, breaking white on coral; the pass at top left, where the water comes in; a moored outrigger as a bumper; **display 1** at (176, 34), the sail of a beached catamaran |
| 120-280 | the upper lagoon | **the north islet** at (196, 196), palms, a monkey who throws the ball back. Bar A at (90, 170). A flipper on the jetty's end, left key, (34, 262). A turtle that rides the stream round and round: a moving target, and a tide table |
| 280-400 | the narrows | bar B at (150, 306), across the middle: this one decides everything. **The south islet** at (96, 366) with a hut: the scoop. Mabel's rival, a pelican on a post. A flipper on the right shore, right key, (290, 372) |
| 400-460 | **display 2** at (96, 412) | a lifeguard's tower, seen from above, with its board |
| 460-640 | the beach end | bar C at (232, 480). **The rip**: a dark channel down the right side, out through a gap at the foot; it is the drain and it *pulls*. Mabel lies on her back in a rubber ring, flowered cap, toes up, fins on: pivots (110, 586), (206, 586) |

**The rules.**
- **Across, not against.** A ball in the rip cannot be flipped out of it. But nudge it
  *sideways* twice and it slides off into slack water: which is how you live through a
  real one. The table teaches it, and lifeguards would thank us.
- **Mabel's mile:** sixteen lengths, one for each time a stream takes the ball right
  round. She does not stop for anything.
- **The rounds:** the turtle, the monkey, the hut, the canoe, each only on the way of
  one particular course, so the bars are how you choose what to go for.
- **Gather:** things float in on the tide and go wherever the water goes. Send them
  past the ball.
- **The final mode, moonrise:** all three streams at once, the whole lagoon alight, and
  your wake writes itself across it.

**The look.** Postcard blue, white and green; then violet; then black and electric
blue. *Morning, afternoon, sundown, after dark.*

## 9. What they would ask of the engine

Not a plan: a list for the owner and the engine track to argue with. Costs are
arithmetic from the plan's measured 114 clocks a colour, not measurements. ESCAPEMENT's
engine already has a split palette, runs played by state, solids that move, four
flippers, a ball that is carried, and walls that come and go.

| ask | wanted by | rough cost, and the hard part |
|---|---|---|
| **a wave that pushes**: a force whose place is a phase the palette shares | all but LONGBOARD, which wants it as a tilt | one table look-up and two adds a step. Hard part: keeping the picture's phase and the model's one number |
| water that is a wide run, 64 to 80 colours | all | 7 to 9k clocks a step of the wave, at 12 to 14 steps a second: a third of the palette window on average, most of it on the frames it falls in. It wants to be spread over two |
| **gravity that depends on where the ball is** | OUT THE BACK | a sign, by the waterline. The hard part is the feel of the crossing: too little damping and it bobs for ever |
| a flipper that swings **either way** | OUT THE BACK | a second set of poses, and the sweep test the other way round |
| a **shoreline**: a height for each part of the table, and one threshold | HIGH TIDE | a small map (one byte for each 8 x 8 cell is 3,200 bytes) read once a step |
| solids that wear away (the castle, sand banks) | HIGH TIDE | the drop targets' patches, more of them |
| a **flipper that moves** along a path | THE GREEN ROOM | the hardest single thing here: a moving solid that also kicks, and a sprite of about 40 x 40 redrawn as it goes |
| a **frame kept**: the picture at the shutter | THE GREEN ROOM | the display shows prepared pictures picked by what was true at that moment, not a real grab. 12 or so |
| a table with **no side wall** | LONGBOARD | none in the physics: a ball over the rail is a held ball. The dog is one sprite, only ever drawn while he is in view |
| a view that is **wider than the solid part** | LONGBOARD | none |
| **eight flippers**, two or three in view | HANG EIGHT | four today. The test is the same for each and only those near the ball need it. Sprites: eight sets of five poses is the tightest item for VGA memory, so fins would have to share shapes and differ by colour |
| a **flow map**: a push with a direction for each cell of water, and three switches in it | RIPTIDE | 3,200 bytes a course, or one for each branch and the switches choose. Read once a step |
| patches of water that light where the ball has been, and drift | RIPTIDE | 32 to 48 lamps written by the rules: 5k clocks if all change, and few do |

**On CGA and Hercules** water is the hard part: no palette, so a wave is pixels. A
crest as a moving broken line a few rows deep is what those cards can do, on the one
or two waves in view, with the rest a still texture. Section 10 rates them.

## 10. Side by side

| | OUT THE BACK | HIGH TIDE | THE GREEN ROOM | LONGBOARD | HANG EIGHT | RIPTIDE |
|---|---|---|---|---|---|---|
| says "surf" at a glance | strong | strong, as a beach | strongest | strong | middling: a reef, with a surfer in it | middling: a lagoon |
| new idea in the *play* | two gravities, one pair of flippers | the table's shape moves, and pushes | aim a camera, steer the upper flipper | no walls; a race with a dog | you grow flippers | you move the lanes |
| can be explained in a sentence | yes | yes | needs two | yes | yes | yes |
| what a new player does in the first ten seconds | kicks it up, kicks it down | gets hit by a wave | sees the Kid, wants to steer him | loses one over the side, meets Biscuit | wants the pink fin | gets carried round an island |
| what a good player does | waits for the third wave | plays the backwash | saves film for the last light | throws it over on purpose | hand over hand | sets three bars for one long ride |
| the risk | the bobbing may be fiddly | too much going on | two things to watch at once, and little solid in the top 250 lines | the middle may play like any table | eight fins may make it too easy | the player may feel carried, not playing; no way up yet |
| engine work asked for | small, odd | middling | most | least | middling | middling |
| CGA and Hercules | good: a hard line across the middle, silhouettes above | middling: the tide is a drawn edge | weak: the wall of moving water is the table | good: solid board, plain sea, a sprite of a dog | middling: moods become patterns | weak by day, good by night |

**The recommendation is HIGH TIDE.** It is the table that was asked for: a sunny beach,
waves, somebody's feet in swim fins. Its hook touches every ball, not one mode, because
a wave comes whether or not you are ready and hands the ball back up the table if you
are. The castle gives you something of your own to lose. And a missed ball lands on
Floyd's sunburn, so even the drain is a joke. Its gap is the surfboard: it has surfers, not a board you
use. The pier could end in one, with the ball riding in on the wave it catches.

**OUT THE BACK is the boldest** and runs it close: nobody has played that pinball table.
It should be proved in a grey box before anyone paints more, since all of it rests on
how the ball feels at the waterline. **LONGBOARD** asks least of the engine and has the
best character. If the dog is what stays with you, he can move: a dog who fetches a lost
ball works on Floyd's beach as well.

THE GREEN ROOM is the best single picture and the most engine work. HANG EIGHT has the
best sense of growing stronger, and is a reef more than a beach. RIPTIDE has the best
night, and a hole in its design (section 8).

## 11. Thought of, and left

Whole tables:
- **Water park:** slides that carry the ball in coloured tubes, a lazy river, and a
  great bucket that fills with every shot and tips a flood down the table. The best of
  those left out; it lost to the beach because the owner asked for a beach.
- **The road trip:** a van, a coast road, seven beaches, a new palette at each. The
  finding-the-perfect-wave story, but the table itself would never do anything new.
- **Surf shack:** building a board, shaping, glassing, fins, and then riding it. That
  is 640K with resin.
- **The heat:** a contest with judges holding up cards, best two waves count. A good
  scoring rule for any of these.
- **Seals:** a colony who already have flippers. One joke, but a good attract mode.

Mechanics that could go in any of the six:
- **The seventh wave**: every seventh event of any kind is worth more, and everybody
  can count.
- **Kick for the surface**: the drain as a last chance, both flippers alternately
  (THE GREEN ROOM has it, any table could).
- **Wax**: a rough patch that stops a ball dead for a moment.
- **Leash**: a ball lost comes back once on the end of a string, dragged up the table
  to wherever the surfboard is.
- **Sun cream**: a shot that must be repeated every minute or everything goes pinker
  and pays less.
- **Gulls that steal**: a ball left still for three seconds is taken, and dropped
  somewhere else.

## 12. What painting them changed

The pictures are `floppy-flipper/surf/out/`, one script each beside it.
`python3 floppy-flipper/surf/mkpage.py` builds `site/`, a page where every storyboard panel
plays with its palette running, and each table can be looked round, in each of its moods.
**The ball follows drawn paths. No layout has been played and no shot has been proved.**

![OUT THE BACK](floppy-flipper/surf/out/outtheback-story.png)
![HIGH TIDE](floppy-flipper/surf/out/hightide-story.png)
![THE GREEN ROOM](floppy-flipper/surf/out/greenroom-story.png)
![LONGBOARD](floppy-flipper/surf/out/longboard-story.png)
![HANG EIGHT](floppy-flipper/surf/out/hangeight-story.png)
![RIPTIDE](floppy-flipper/surf/out/riptide-story.png)

- **OUT THE BACK:** Juno ducks her head under and looks at you upside down when the ball
  is below, or the lower half of the table has no face. Drift needed something to drift
  *into*: urchins on the left, a crab on the right. She takes the middle 110 pixels
  behind the ball, so the ball will need an outline. The third wave and the whale are
  large sprites, about 200 x 85 and nearly the width of the screen: dear, and rare.
- **HIGH TIDE:** the wet sand sells the hook, because it shows where the wave has been. The
  moat is only low ground, so it fills by itself. A wave wants 90 lines of open beach,
  and the ball a clear column beside the castle to ride it. The design still does not say
  how a ball is served, and at spring tide the umbrellas sit on the sea, not under it.
- **THE GREEN ROOM:** the display is now the back of the camera Dutch holds up. The tube takes
  200 clear lines, so the table splits into a picture half and a pinball half. The flash is a
  change of all the art's colours, not an effect.
- **LONGBOARD:** the board is 216 wide, not 252: Biscuit needs 50 pixels of sea on each
  side. One bar of light crosses water, wood and water from one number, which is the
  same number that would push the ball. The four middle screens show one set of toys.
- **HANG EIGHT:** arms work as rails, at 25 to 40 pixels of width a side. A bare curling
  tip beside an arm with a fin on explains the table without a word. With all eight there
  is a fin on every screen but the top one.
- **RIPTIDE:** the streams read as roads, and moving one costs no pixels. The upper
  flippers became canoe paddles. A ball between the fins lands on Mabel, and the rules
  should say what then: it drifts into the rip.

| | OUT THE BACK | HIGH TIDE | THE GREEN ROOM | LONGBOARD | HANG EIGHT | RIPTIDE |
|---|---|---|---|---|---|---|
| moving colours: common, top, low (of 96, 64, 64) | 96, 64, 64 | 96, 64, 54 | 91, 64, 64 | 95, 58, 60 | 96, 64, 58 | 96, 60, 56 |
| share of the table's pixels that move | 19% | 55% | 55% | 67% | 61% | 42% |
| colour writes per 35 Hz frame, on average, camera at the top and at the foot (about 98 fit) | 39, 28 | 50, 46 | 58, 47 | 43, 45 | 45, 34 | 49, 45 |
| the plate, zlib level 9 (ESCAPEMENT's is about 76KB) | 39,630 | 61,097 | 78,102 | 80,414 | 77,215 | 83,895 |

Averages in each table's first state, by the scripts that painted them; LONGBOARD's ride
state is 76 and 80. No frame's worst case has been scheduled, and nothing here has run on
the engine or in an emulator. The characters are sprites, and what they cost in video
memory has not been counted: it is the first thing to price for whichever is chosen.

## 13. The second pass: HANG EIGHT, at the beach

What was liked, and where it goes:

| liked | what it becomes |
|---|---|
| the octopus, whose arms can really do it | Ocho does all the flipping. **Nobody else's body is ever a flipper** |
| the flipper paddles | an arm holds one at its tip: seven odd swim fins and a canoe paddle, which he says is close enough |
| OUT THE BACK's water: the cut edge, the shafts of light, blue going down to ink | where he lives |
| HIGH TIDE's water and beach: waves that run up the sand, wet it, and drain | where the fins are |
| Floyd, Juno, Dutch, Mabel | they stay, as people at the beach, and as victims |

**The story is a heist.** Ocho has watched the surfers for years. He has two fins and eight
feet. The other six are on the beach, *on somebody's foot*. Each is won with the ball, each
from somebody who is looking the other way, and each goes on another arm, which is
another flipper from then on. With all eight, and the board, he surfs, and the whole beach
stands up to look.

Two takes. The cast, the fins and the story are the same; what differs is where he is,
and what the sea does to the ball.

### 13.1 Take A: OVER AND UNDER

*The picture divers take with half the lens in the water.*

Above the waterline, a beach climbing away from you in the sun. Below it, the sea cut
open like a tank, and him at the bottom of it. His arms go up the sides, through the
rocks, **out of the water and on to the sand**.

**The hook: the ball surfs.** This beach is the right way up for pinball: the sand is the
top of the table and slopes down to the sea, so a ball on it rolls down to the water, as
it would. And the waves **run up**. A ball at the surface when a wave comes is picked up
and carried, up over the wet sand as far as that wave goes, among the towels and the
umbrellas. Then it drains, and the ball comes back down with it. You are not waiting for
a wave to happen to you, as on HIGH TIDE: you are down there with a fin, **timing a kick to
the surface to catch one**. Small, small, big: the third one goes all the way.

**The second hook: two speeds.** On the sand the ball is quick. When it drops through the
surface it is slow, with bubbles behind it (it has a slow puncture), and there is time to look and aim.
Fast, slow; loud, quiet; every ball goes through both.

**The layout** (640 lines).

| y | zone | what is there |
|---|---|---|
| 0-70 | the front | a boardwalk, palms, striped awnings; **display 1** is the board over the surf shop, at (96, 12). The surfboard he wants stands in its window |
| 70-215 | **the beach** | seen steeply from the sea. Umbrellas (bumpers); Floyd face down on his towel in blue fins, asleep; Mabel in a deck chair, in green ones; a child with a castle, a bucket and duck fins; the lifeguard's chair with an orange pair hung on it. Arms 7 and 8 lie up the edges of the sand, left (30, 176), right (290, 162): when they are still they are the colour of sand |
| 215-300 | **the swash** | waves run up it, wet it dark, leave a line of foam and drain. A crab. A flip-flop that goes up and down with every one. Arms 5 and 6 at the surface, (34, 292), (286, 292): **these are the two that put the ball on a wave** |
| 300-320 | the waterline | the sea's surface, a bright cut edge across the whole table |
| 320-430 | the blue | shafts of light, a shoal, the underside of a swimmer (Dutch, treading water, one red fin half off) and of a paddling board (Juno's feet, yellow). Kelp on the left, a ledge on the right. Arms 3 and 4, (30, 410), (292, 398) |
| 430-480 | **display 2** at (96, 432) | the sunken television |
| 480-640 | the den | the reef, a clam (the lock), a moray who has the frogman's black fin; Ocho. The two main fins, about 19 between their resting tips |

**The rules.**
- **Six fins, six people, six small jokes.** Floyd's come off when a wave reaches his towel.
  Mabel does not notice; she is reading. The lifeguard must be facing the other way. Dutch's is
  pulled from below. The child swaps hers for the bucket, fairly. The moray's is the hard one.
- **The arms on the sand** hide: still, they are sand; flipped, they flash orange and
  somebody drops an ice cream.
- **Tide:** the water comes higher with every fin, so the third wave goes further up, and
  the last people, and the shop, come within reach.
- **Ink**, once a ball, over the drain.
- **The final mode, hang eight.** The board floats out of the shop on the biggest wave of the day. Ocho comes
  up out of the water on it, a fin on every edge, and rides it up the beach through the lot.
  People hold up numbers.

**The look.** Half the screen's worth of sun and half of blue, and one view, the waterline's, that has both.
*Morning, high tide, gold, moonlight* (when the beach is empty and his arms go shopping).

### 13.2 Take B: EIGHT WAYS

*He got the board first. Nobody told him about standing up.*

OUT THE BACK, with somebody in the middle who can do it. The waterline crosses the
middle of the table and Ocho lies on his board in it, on his stomach, four arms up in
the air and four down in the sea.

**The hook: two gravities, eight arms.** Above the water the ball falls; below, it floats up. Everything
comes back to him from both sides, and the two big fins at the surface kick either way,
which an octopus's arm does without wincing. Every fin he finds goes on an arm **up there
or down there**, so the player builds the table's two halves: more sky, or more reef.

**The layout:** OUT THE BACK's (section 3), with these changes. Ocho on the board, head and eyes
above the water, at (160, 280): he looks up for the ball, and **ducks under to look down**.
The main fins at the surface, pivots about (106, 336) and (214, 336). Arms up: one round the cliff's foot to (52, 176),
one up the pier's leg to (274, 170), two more reaching the sky's middle. Arms down: (44, 424), (282, 424), and two at the reef.
Fins to find: on the boy fishing on the pier, under the pelican, on a diver, in the clam, on the wreck, in the moray's cave.

**The look.** The hard sun, white cloud and aquarium blue of the first pass. *Noon, squall, gold, deep.*

### 13.3 What was settled before painting

- **The opening between the resting main fins is about 19**, as 640K's now is
  (`floppy-flipper/k640/TUNING.md`) and Event Horizon's always was. The first pass had 16 to 26.
- **A paddle must look held, or worn.** Every flipper's root is an arm's last curl of suckers.
- **Eight flippers, two keys.** The left key works the arms on the left. Never more than
  four in one view.
- **The ball gets a dark outline** where it crosses anything busy (OUT THE BACK's lesson).
- **Each material keeps to its own colours** (three of the six painters had to work round the kit's
  habit of borrowing sand for skin).

### 13.4 Can the ball catch a wave? (take A)

Worked out in one dimension with the game's own gravity (306 units a second a second) and top
speed (860), by `floppy-flipper/surf/catch.py`. **A calculation, not play.**

- **Without a rule the waves would be pointless.** A middling kick from the den, 600, goes
  through the surface and to the top of the beach by itself. So **the splash costs the ball
  speed**: it keeps 45% of it. Then a middling kick comes up as far as the wet sand, the hardest there is
  gets half way up the beach (line 151), and only a wave goes to the top.
- **The timing is kind.** With a wave every three seconds and every third one big, a kick from the den
  at no particular moment catches the big one 17 times in 100, a small one 42, and nothing 40. To mean it, there is
  a window of about 1.5 seconds in every nine from the den, and 2 from the fins at the surface.
- **Sinking is the quiet part, and must be short.** At 160 units a second the ball takes 1.8 s from the surface to the main
  fins; at 120, 2.4. Event Horizon was found wanting for stretches of over 1.5 s with nothing
  touched, so 160 is the slowest it should be, and arms 3 and 4 half way down are not decoration.
- The water slows a ball only on its way **down**. A kick is a kick.

### 13.5 Side by side, painted

| | OVER AND UNDER | EIGHT WAYS |
|---|---|---|
| liked water | both: the beach's above, the cut blue below | the cut blue, with OUT THE BACK's sky |
| a beach | the top 300 lines | a sandbank and a pier |
| new idea in the *play* | the ball surfs: time a kick to catch a wave | two gravities, fins that kick either way |
| the story | a heist, with a victim on every screen of sand | he is lying on the board he cannot stand on |
| where he is | at the foot; his arms are on every screen | in the middle, over the play |
| in the first ten seconds | a wave takes the ball up the beach | the ball falls up |
| what a good player does | waits for the third wave, plays the fins at the surface | plays one half to set up the other |
| the risk | sinking is slow, and the open blue is empty as drawn | the feel at the waterline, and a hero in the ball's way |
| engine work asked for | a wave that pushes, and carries; water that slows | gravity by place; a flipper that swings two ways |
| CGA and Hercules | middling: the beach is strong, the wave a drawn edge | good: silhouettes, one hard line |

**The recommendation is OVER AND UNDER** (the owner chose EIGHT WAYS: section 14). It is a pinball table before it is anything else: down is
down, the fins are at the foot, and the wave is something a player learns to catch. The
beach is the right way up for once, so the hook explains itself. And every
fin is a small theft with a face on it. EIGHT WAYS is the better single picture of Ocho and the
odder game. Its standing pose, on the wave with all eight paddles out, could end either of them.

**What painting them settled, or did not:**

- **Bodies:** no person flips. An arm winds round a fin's foot pocket as one tapering coil and its
  tip sticks out; the first try, stacked rolls, read as fingers.
- **OVER AND UNDER, still open: the blue from line 320 to 420 has nothing in it to hit** but
  the walls. It wants two or three things: jellyfish for bumpers, a mooring chain, a
  lobster pot that takes a ball. The sand is full: five people, two umbrellas and two arms leave one
  clear channel, about 24 wide near x 146, which is the one the big wave needs. Nobody else goes on it.
- **EIGHT WAYS, still open:** he is about 105 wide in the middle of the play, his arms cross behind
  it at the surface, and the rules must say which stretches are solid.
- **He is dear.** Ocho is sprites wherever he moves: EIGHT WAYS has 103 of them, some 740,000 pixels
  unpacked. In OVER AND UNDER he stays in his den as part of the plate, and what moves is
  eyes, tips and fins, except in the last mode. Price that before anything else is built.

| | OVER AND UNDER | EIGHT WAYS |
|---|---|---|
| moving colours: common, top, low (of 96, 64, 64) | 94, 61, 48 | 96, 64, 64 |
| share of the table's pixels that move | 45% | 22% |
| colour writes per 35 Hz frame, on average, top and foot (about 98 fit) | 44, 37 | 40, 28 |
| the plate, zlib level 9 | 44,960 | 45,367 |

As in section 12: averages in the first state, and nothing here has been played or run on
the engine.

![OVER AND UNDER](floppy-flipper/surf/out/overunder-story.png)
![EIGHT WAYS](floppy-flipper/surf/out/eightways-story.png)

## 14. EIGHT WAYS, chosen: the layout that plays

`floppy-flipper/surf/play/`: `oengine.js` (the grey-box engine of the retro and clockwork
rounds, with a sea in it), `otable.js` (the layout and the rules), `ocheck.js` (plays it by script),
`play.src.html` (the page; `mkplay.py` builds `site/`). `export.js` writes `layout.json`, which the painting
script reads and `overlay.py` draws over the picture. **Where section 13.2 and this differ, this is right.**

### 14.1 What playing it changed

| as designed | as it plays | why |
|---|---|---|
| the surface drifts outward, from the middle to both sides | it runs **one way at a time**, and turns after each set of waves | drifting outward, a ball lasted 8 seconds. Now it crosses both fins, only the side it is running to is dangerous, and reading the current is a skill |
| the opening between the main fins about 19 | 40 | here it is not the drain. It is the way down to the reef, and wants to be used |
| the main pivots at line 335 | 324 | a floating ball has to lie within a kick of them |
| the edges take the ball | the urchins, or the crab, need 1.1 s to get hold of it | a wave, or the turn of the current, can take it out of their hands |
| waves from the left, a ride to the pier | they come the way the current runs, and throw the ball off the top at the far side | the crab took twice as many balls as the urchins |
| the television 170 wide | 148 | each side of it has a paddle in the lane and the ball must still get by |
| a pelican whose bill is a flipper; the banner | he throws the ball to start play. Hold for further: a gull is lit for the first throw | a table wants a serve, and he had the pouch for it |
| breath, about 13 s | 8 bubbles, 8 seconds | at 13 nobody ever ran out |
| two keys | a third, the table's own: **the dunk**. Space smacks a floating ball under water. From the middle it goes at the diver, from over the left fin down to the clam, from over the right to the moray and the wreck | there was no way to *choose* the reef. A script that knew where to kick from still got the last two fins in one game in ten |

### 14.2 The rules, as built for trying

- **Fins:** the pelican (blue), the boy (orange), the diver (red), the wreck (the duck), the moray (the
  paddle). Two blows each for the first three, one for the two deep ones; the clam (green) wants a ball in it. A fin won is a flipper from then on, and
  eight seconds of ball save. They are kept from ball to ball.
- **All eight:** HANG EIGHT, 40 seconds, everything five times. Then everybody takes their own back.
- **Waves:** a set every 25 seconds or so: small, small, big. A small one tosses a floating ball back into
  the air. The big one carries it, for 10,000 more each time, and the current turns behind it.
- **Lost:** to the urchins, to the crab, or flat. Each opens the eye a little.

**The owner's first find (2026-12-25): the ball loops on the boy.** It landed on the hut's roof, rolled down to him, and
he knocked it back up on to the roof, over and over. `ocheck.js` had looked only for a ball that stopped. It now also
reports a ball that stays inside 45 x 45 for five seconds with no fin touched, and the same thing struck four times
running with none. That found three faults, all mended: the boy's loop (over 60 an hour); a pocket behind the pelican in
which one touch counted as dozens, and gave his fin away; and a rally between the boy and the gull beside
him. Both of them now bat the ball outward and down, to the water, and one bump counts once.

### 14.3 Measured by script

The script flips when a ball is over or under a fin and aims at nothing. Two more play as well: they know within
4 pixels where on a fin each thing is kicked from, and dunk for what is below. An hour of table time each. `ocheck.js`, `AIM=1 ocheck.js`.

| | aims, misses none | aims, misses 15% | aims, misses 30% | aims at nothing, misses 15% | Event Horizon |
|---|---|---|---|---|---|
| nothing touched for over 1.5 s | 22% | 26% | 30% | 28% | 66% |
| no flipper for over 3 s | 25% | 31% | 37% | 26% | 58% |
| a ball lasts, median | 36 s | 26 s | 21 s | 22 s | 71 s |
| time in the sky, at the surface, in the sea | 47, 18, 35% | 43, 21, 36% | 39, 26, 36% | 47, 25, 28% | |
| paddles held at a game's end | 7 | 6 | 6 | 6 | |
| **HANG EIGHT, a game** | 0.8 | 0.8 | 0.5 | 0.3 | |
| stuck, looping, escaped | none | none | none | none | |

Event Horizon's column is its own model and player (the retro table's section 9.4): large against small
is a fair reading, the exact percent is not. The fins come in a good order by themselves: blue and orange inside half a
minute or so, the paddle last, at a minute and a half.

**It proves the layout holds together, not that it is fun, and not the 8088.**

### 14.4 The quality pass

![EIGHT WAYS, repainted](floppy-flipper/surf/out/eightways-story.png)

`eightways.py` reads `play/layout.json` on every run, so the walls, paddles and circles are drawn where the ball meets them;
the arms' paths are drawn by hand to today's pivots and want looking at if a paddle moves more than a few pixels.

- **The upper display is the sign on an airship's flank**, and the airship is the lid of the table. One of Ocho's arms
  holds its mooring rope. The pilot looks down; the gondola is something to hit.
- **Drawn again from nothing:** the pelican (his neck was an egg laid on his body, his eye an empty square), the boy (his
  nose floated off his face, he had no eye and no line on his rod), the gulls (no eyes; now one is cross, one startled, one half
  asleep), the clam (a broken outline), the moray (a ghost of him was smeared into the plate), the diver, the hut and pier,
  the television, the wreck, the kelp.
- **Numbers:** common 94, top 63 and low 62 moving colours; 38 and 31 colour writes a 35 Hz frame on average; the plate
  44,516 bytes at zlib level 9. **150 sprites, about 954,000 pixels unpacked**: most of it is the storyboard's big poses,
  but the paddles, faces and people the game needs have not been priced, and must be before the engine.

### 14.5 Still open

- **Whether it is fun**, which only playing says. First things to ask of it: does a ball falling through the gap
  and floating back up feel right; is the turn of the current seen in time; is the dunk used.
- The current shows as foam moving on the surface, arrows on the lower display and a word on the upper one. The waves could show it too.
- Nudge and tilt are not in it.
- The final mode is a score and a light. The picture of him standing on the wave is painted and not used in play.

### 14.6 The music: chosen

[SURF-MUSIC.md](floppy-flipper/surf/music/SURF-MUSIC.md). The owner chose from five (2026-12-25): *Eight Feet* for the table, *Third Wave* for
HANG EIGHT, *Sunday Set* for another mode (14.7). Six stings lie over them: a fin won, each mode's start, a mode's end, a ball lost, the game over.

**The music dives with the ball.** Each song has a dress for above the water, the band, and one for under it: the same tune,
slow and soft, with bubbles for drums. The change falls within about a second, and the engine can do it already.

### 14.7 The push, and the SUNDAY SET

**The push.** The owner, playing: a floating ball "just falls to one side, and dies". So it did: the fins at the surface reach
from x 80 to 240, and past a fin's shoulder no key did anything. Now a fin's key, when the ball floats where that fin is not, kicks water at it: it
goes AWAY from that side, left key to the right. The first push from the very edge brings it back over the fin against the
current. Each is weaker than the last (125, 105, 85, 65, 45) until a fin or a fall takes the ball off the surface. The goal line says which key when the ball is out there.

| scripted, an hour each, aiming, missing 30% | without | with |
|---|---|---|
| a ball, median | 16 s | 47 to 52 s |
| lost to the urchins or the crab, a game | 2.6 | 2.6 |

(Three balls a game either way, so it is the length of a ball that moves.) A script that misses little now plays seven minutes and more: if that is so of people too, weaken the later pushes first.

**The SUNDAY SET.** A light on each gull. All three lit, and the waves come one after another for thirty seconds, every other one big,
and a ride pays double. After the first the gulls want lighting twice. HANG EIGHT ends it. A mode's clock stands while no ball is in play, and in HANG EIGHT a lost ball comes back.

### 14.8 All eight fins have work

The owner, playing: nearly every shot was from the two main fins, the top pair could not be reached, most balls drowned held under the
television, and the push pointed the wrong way. Measured before anything moved: the main fins 8 hits a minute, the top pair 0.4, the bottom 0.1 to
0.9; a ball at rest under the set took up to 4.0 s to slide out, half its air; and in 25 minutes no ball got into the pit.

- **The push goes the way the key points**, and only when that key's own fin cannot reach the ball. So the far fin moves and the near one stays down. Replaces 14.7's direction. Three to a float (120, 85, 50).
- **One way.** A fin that swings one way only lets a ball by from its back. All six but the main pair: they no longer block the way to themselves.
- **The bottom pair is a pair, upside down**, across the two lanes beside the set at line 494. The ball floats up to them and they fire down across
  the reef. By when the key goes: the clam or the moray, the wreck, then the pit.
- **What sleeps in the pit** fills its mouth now. Two knocks and it blows: the ball goes up a column of water to a top fin.
- **The top pair** is out at the sides, and is fed: by the spout, and by the pelican and the boy, who put the ball upstairs when their fin and the one over them are won
  (each rests 15 s after). Off a top fin the blimp pays 5,000 and the gondola a growing jackpot.
- **The set** lost its keel. Its loudspeaker is underneath and throws the ball out to its nearer side. The six lamps are between the knobs.
- **Breath** counts only below line 352, so a ball under the yellow fins costs none.
- **The hole in the wreck** was only painted. With the duck fin won, a ball that lands by it drops in and comes out with gold.
- The edges hold the ball 0.8 s, not 1.1: more is saved now, and something has to be lost.

| scripted, aiming | missing 15% | missing 30% |
|---|---|---|
| hits a minute of having it: main pair | 3.2, 4.5 | 3.4, 3.5 |
| second pair | 3.3, 3.7 | 2.4, 2.3 |
| top pair | 5.3, 2.7 | 3.2, 2.7 |
| bottom pair | 2.7, 4.6 | 1.6, 3.2 |
| a ball, median | 76 s | 42 s |
| under the set, longest | 1.3 s | 0.8 s |

(A script that dunks often; one that never dunks hardly meets the bottom pair.) The page has a button for each pair, to try it at once.

### 14.9 An open sky, three things more to do, and deaths

The owner: the blimp and three gulls 74 pixels across filled the sky; a gull hit from above should now and then let something go on him; two or three mechanics more; the push once every few seconds.

**The blimp is a picture.** The ball goes in front of her; only the gondola is solid, and off a top fin it is the jackpot. The gulls are redrawn at half the size (47
across, 18 sitting) and there are **three skies to choose from, on the page** (`eightways(B, sky)`):

| `sky` | the gulls | gull hits a minute | what it is like |
|---|---|---|---|
| `perch` | sit on the lighthouse, the awning and his head. One that is hit takes a turn round the sky, not solid, and comes back | 5.3 | the middle is always clear |
| `pass` | cross together in a V, 7.5 s; then nothing for as long | 2.5 | the emptiest; a Sunday Set is rare |
| `round` | go round the edge, a third of the way apart | 8.6 | the busiest |

**What a gull lets go.** Hit from above, about one in three and never twice in 80 s, it waits until it is over his head. It lands, it sits, it runs down, and
is gone in 14 s; the big wave, or the ball well under so that he puts his head down to look, washes it off at once for 2,500. He has two faces for it. It costs the player nothing.

**One thing more in each part of the table.**
- **The shoal** (under the board). The ball through it feeds the pelican, and the next one baits the boy's hook; what each has got is drawn on him. Fed, he takes one
  ball off his side's edge and puts it back in the sky. This is the save the push used to be, and it is earned.
- **A message in a bottle** (on the surface). It comes in as the current turns, after every second big wave, and crosses with it (until 2026-12-27 it was put in at the edge it was carried off, and was gone in half a second). The ball opens it: fish for both, the big wave, 50,000, a Sunday Set, or a knock on what sleeps.
- **Stop thief** (in the sky). A gull in a mask takes an ice cream off the pier and has nine seconds to the cliff. 20,000 down to 5,000; the third one back is an extra ball, once a game.

**Deaths.** The push is one, 110, and then nothing for 4.5 s; PUSH on the television is lit when he has it. With the friends' saves that alone made the scripts all
but immortal (a ball 107 to 127 s), so the edges begin at 60 and 260, not 52 and 268, and have the ball in 0.5 s, not 0.8; and a shoal comes 26 s after the last was fed on.

| scripted, aiming, missing 30% | `perch` | `pass` | `round` |
|---|---|---|---|
| a ball, median | 49 to 96 s | 36 s | 28 s |
| lost at the edges, a game | 3.4 | 3.1 | 3.0 |
| saved by a friend, a minute | 0.7 | 0.6 | 0.6 |

(45 minutes of play each, so five to ten games: the medians move by half from run to run.)

### 14.10 `round` is chosen, and what may move

The owner took `round`: it gives the SUNDAY SET a moving target. The push stays as it is. `perch` and `pass` are still on the page.

**Can it be drawn?** By what is measured of the finished tables, not by a run of this one. 640K's loose things go 16k to 32k clocks a move on the VGA (FLIPPER-SPEC 81) for a
bug of 32 x 21, about 190 addresses; a frame at half refresh is 136k, and Event Horizon's parts come to 58k in the mean and near all of it in the worst 5%.

| what may be anywhere | pixels | VGA addresses | against the bug | a move, by area |
|---|---|---|---|---|
| a gull | 48 x 23 | 299 | 1.6 | 25k to 50k |
| the thief | 48 x 28 | 364 | 1.9 | 30k to 60k |
| the shoal, redrawn | 50 x 35 | 490 | 2.6 | 40k to 80k |
| **the diver** | 96 x 39 | 975 | 5.1 | **80k to 165k** |
| **the big wave** | 132 x 55 | 1,870 | 9.8 | **more than a frame** |

- **The gulls: yes, one an image, in turn**, as 640K's are, and none in an image that scrolls or moves a flipper. Each then steps 11.7 times a second. The page does this now (`turn()`), and
  the ball meets them where they are drawn. A smaller gull is the first cut if it is late.
- **The thief is one of the three**: it goes for the ice cream, puts its mask on, and finds its place again after. There is never a fourth.
- **The shoal** is nine fish, not seventeen, and comes out of the rocks into the lane beside the set, one side or the other, where the diver never is.
- **The diver and the big wave are not affordable as they are drawn.** Not solved. The diver wants to be smaller, or to move only his fins and go by in steps; the wave wants to be colours, as the water is.
  This comes before the table is built, and so does a measurement of a gull's move on the emulated XT: every figure in the last column is a sum.

### 14.11 The wave is colours, the gondola has a door, and what the rest costs

**The wave** was the weakest thing on the table and the dearest. What was drawn of it is gone. The far sea was twelve swells' worth of bands that repeated; now each of twelve
bands is one place between the horizon and the board (24 colours, as before), so one wave can be seen to come:

1. A white line with a dark back walks in from the horizon, 2.65 s. The display says which it is.
2. The view draws down a little, then lifts and falls with it: 13 lines for the big one, 5 for a small one. It is the camera.
3. The waterline goes white from end to end and the light goes down after it.

It is here **along the whole surface at once**, for half a second. So the rule is one line: watch the horizon, and be floating when it gets here. A small one tosses the
ball; on the big one it rides, and what it rides on, 49 x 19, is all of a wave that is drawn. The three runs it moves are 59 colours ten times a second, inside the 98 a frame.

**The gondola is shut.** Off a top fin it is a knock, and each puts 25,000 more behind the door, from 50,000. **In HANG EIGHT its doors hang open and it takes the ball**: three seconds
on the blimp's display (`clips/gondola`), HANG EIGHT's clock standing, and then the ball comes out with the pot, at five times. This replaces 14.8's jackpot off a top fin.

**His eyes are not a palette flip, and need not be.** A look is a pose, as a flipper's is. From one look about to another 200 to 367 VGA addresses change, 299 in the
mean, of the face's 960; a flipper's pose is 588. All eighteen faces kept as what differs from the calm one are 5,894 addresses of store. The palette has no room: 94 of the 96 common colours are taken.

**The diver** is 62 x 26, 0.64 of what he was: 442 addresses to 975. He and the shoal take turns. So 14.10's table now reads: a gull 299, the thief 364, the curl under a
ridden ball 247, the diver 442, the shoal 490; and nothing over that may be anywhere.

**Still not priced:** his head under water (`duck-look`, 119 x 112, a place and not a loose thing, but 3,472 addresses at once), the spout, and a move timed on the emulated XT.

### 14.12 The displays' clips, and the throw

**Eleven clips** for the two 64 x 24 displays, 220 frames, 22,317 bytes packed: [SCLIPS.md](floppy-flipper/surf/clips/SCLIPS.md); `clips/reel.html` plays them all. Ten are on the page. A clip
plays only while the ball is held, so its length is the hold, and every clock of the game stands with it (`t.play`, `t.pause` in `otable.js`):

| clip | s | display | when |
|---|---|---|---|
| `gondola` | 3.0 | blimp | the ball goes in, in HANG EIGHT |
| `hang` | 2.0 | the nearer | the eighth fin |
| `sunset` | 1.5 | the nearer | a SUNDAY SET begins |
| `spout` | 1.5 | television | the second knock, before it blows |
| `gold`, `pearl` | 1.25, 1.33 | television | in the wreck; in the clam, once its fin is won |
| `scoop`, `hook` | 1.0 | blimp | the pelican, the boy, has the ball off an edge |
| `flat` | 2.42 | television | as it sinks |
| `gameover` | 1.83 | the nearer | the last ball |

`ride` is made and not used: nothing holds a ball that is on a wave. Twelve pages of words are made too, and are not on the page.

**The camera frames the display.** This is the engine's, for every table (FLIPPER-SPEC 43), and the page follows it now: the whole display with six lines round it and the place the ball will come
out of, the nearest line that has both; where none has, the display, and back to the ball for the last half second. Measured in a browser: every clip whole in view within
0.22 s of its start, and the ball in view at each release. `hang` has the furthest to go and is whole for 68% of its length.

**The pelican's throw** went into the gondola at 18 of 21 strengths. It is flatter now, `30 + 120p` across and `190 + 30p` up: none meets it, the nearest by 11. A soft one comes down in the
middle, a harder one further right, 0.65 to 0.9 of the pull is on the boy, and a full one mostly goes by him.

### 14.13 The pelican takes a breath

How long the key has been held is how much breath he has: his pouch fills in six steps (`pel-puff0` to `5`), a balloon on his chest and his face red at the last, a tone and a breath higher at each,
and six bars climb on the blimp's display, which is in view above him. Then he blows, and the ball goes out on it.

**The layout is done, by the owner's word (2026-12-26): next is the engine.** What that takes is [FLOPPY-FLIPPER-SURF-ENGINE.md](FLOPPY-FLIPPER-SURF-ENGINE.md).

