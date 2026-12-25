# The Christmas table - six designs to choose from

**Status: blue sky, for argument (2026-12-25).** The owner asked for a Christmas table: cozy
dark wood, a fireplace, a tree, Santa, a cat; new ideas for mechanics first, and storyboards;
not held to the engine as it stands; at the quality of Event Horizon, 640K and ESCAPEMENT, with
a lot of palette animation, and copying none of them. Nothing here is decided, no layout has
been played, and no engine work has started. All six are painted, with storyboards that play (section 12, which also has
the recommendation). Where a picture and the numbers in sections 4 to 9 differ, the picture is later. Section 10 says what each would ask of the engine.

| | in one line | what is new in the *play* | the flippers | the cat |
|---|---|---|---|---|
| **THE CAT DID IT** | trim the tree; the cat is watching | the ball you *hang up* stays there, and when the cat goes for the tree every one of them comes down at once | the boughs of the tree, hinged at the trunk | Figgy, ginger, enormous |
| **STUCK** | Santa is wedged in the chimney of a sleeping house | the toy travels the whole table: he starts on the roof and you work him down, a floor at a time, to the hearth | two iron fire dogs, dachshunds | Soot, who was white this morning |
| **SNOWBALL** | outside it is snowing, inside there is a fire | the ball *grows* as it rolls in snow and *melts* in the warm, and size decides everything | the paws of a cat on her back on the rug | Hob, grey, does not like snow |
| **DO NOT SHAKE** | a village inside a snow globe on the mantelpiece | nudging is the game: you shake the globe, the snow flies and settles, and something outside notices | a pair of old skis | the Duchess, seen only as an eye |
| **NO PEEKING** | an Advent calendar as tall as the table | twenty-four doors to open, and the ball goes in at one, down the stairs *behind the picture*, and out at another | the arms of a cardboard jumping jack | in a different window every day |
| **PASS THE SPROUTS** | Christmas dinner from above, and the ball is a sprout | you must get rid of it, on to somebody's plate, *while they are not looking* | a fork and a knife | Dickens, already in evening dress |

## 1. What they were held to

- **A screen at a time.** The player sees 200 lines of 640. Every 200 lines has one thing with
  character, something the player works, light that moves, and a way to read the state of the game.
- **Something to do on every screen.** Event Horizon was measured at 66% of play with the ball
  touching nothing but wall. Every screen here has a flipper, or a thing that moves the ball.
- **Humans do not flip.** The owner on the surf table: "humans don't twist well to become our
  'flippers'". Boughs, iron dogs, paws, skis, cardboard and cutlery do.
- **Not the shapes we have.** No arch with top lanes, no orbits round a centre toy, no ramp round
  the back, no moon (Event Horizon); no slots, wall of bricks, captive ball or parts to buy (640K);
  no rail with points, pendulum, turning wheels, music box, creature that asks for things in turn,
  or time running back (ESCAPEMENT). Nor the prototypes' main ideas: no noise that wakes the house
  (NO CARRIER), no waterline (the surf tables), no thief with eight arms.
- **One idea each that only Christmas would give you:** the tree, the chimney, snow, a globe, the
  calendar, dinner. And a joke in each, because the best of Christmas is things going wrong.
- **All of the brief in every one:** dark wood, a fire, a tree, Santa and a cat are on all six,
  each time doing something different.

## 2. New mechanics, for any table

The designs were built from these. Those not used are free.

| | what the player does | where |
|---|---|---|
| **leave the ball there** | a ball brought to a hook stays, and the next is served; what you left is on the table for the rest of the game | THE CAT DID IT |
| **a multiball you built** | the balls you left all come back together, when something you can see coming decides | THE CAT DID IT |
| **losing at the sides** | the flippers hinge in the middle and point outward: the centre is safe and the edges are not | THE CAT DID IT |
| **a save that keeps a timetable** | a train goes round under the drains; whether it catches the ball is a question of when | THE CAT DID IT |
| **the toy that travels** | the thing you are hitting moves down the table as you succeed, and changes every screen it is on | STUCK |
| **heat that lifts** | the hotter the fire, the higher a free ride goes; and the fire is also the thing in your way | STUCK |
| **a ball that changes size** | big: slow, heavy, safe, breaks things, fits nowhere. Small: quick, fits everywhere, is lost everywhere | SNOWBALL |
| **a ball that is running out** | it melts while you hold it: no stalling | SNOWBALL |
| **the ball becomes the scenery** | deliver it and it is part of what you are building | SNOWBALL |
| **nudge as the main verb** | three shakes, no tilt, and a price | DO NOT SHAKE |
| **ground that lies where it falls** | snow settles in drifts that slow the ball and bury the targets; the next shake lays it otherwise | DO NOT SHAKE |
| **down is somewhere else for a while** | the whole table rolls on to its side | DO NOT SHAKE |
| **the ball behind the picture** | it goes in at a door and you follow its shadow from window to window | NO PEEKING |
| **a table you uncover** | it starts as a flat picture with every door shut | NO PEEKING |
| **a temptation** | open tomorrow's door today: it pays now, and it is remembered | NO PEEKING |
| **a target that must not see you** | it only counts while they are looking the other way | PASS THE SPROUTS |
| **everything moves one place along** | the targets change places round the table each time one is used | PASS THE SPROUTS |
| **both flippers at once** | is a third button: pull the cracker | PASS THE SPROUTS |
| **a breath** | something asleep draws the ball in and blows it away, slowly, all the time | PASS THE SPROUTS |
| **frost** | the ball wipes a path through it and one sees what is under the glass; it grows back | free |
| **a footprint trail** | the ball leaves tracks, and crossing your own scores | free |
| **the string with one dead bulb** | a whole string is dark until you find the one that is loose | THE CAT DID IT |
| **naughty or nice** | every target can be hit two ways: breaking it pays now, ringing it pays at dawn | free |
| **a wish list** | the player chooses three shots before the ball is served, and they pay five times | free |

## 3. What the palette does here

A pinball table is busy. Event Horizon has 56 colours that turn; these use up to 224 (the split
palette, FLIPPER-SPEC 111). `floppy-flipper/xmas/xmaskit.py` has the parts.

1. **Firelight on real wood.** A patch of still art is given colours of its own, some twenty, grouped
   by shade and by how far from the fire they are. The grain stays; the light on it moves. It is
   the coziest thing a palette can do and it draws nothing.
2. **Fire** is drawn frame by frame and compiled (clockkit's compiler): 24 to 28 colours.
3. **Snow falls** by numbering places along each flake's path: 12 colours for each tone of sky.
   Two or three places lit at once is a blizzard; the run stopped is a held breath.
4. **Fairy lights have eight functions,** as the box they come in says. Four hues by three or four phases, a
   bulb and its glow each: 24 to 32 colours, and *in waves, sequential, slo-glo, chasing, slow fade,
   twinkle, steady on* and *combination* are eight programs for the same bulbs.
5. **Glints.** A band of light that runs over still art, along tinsel, round a glass, across silver.
6. **The room as a mood.** Lamps out, fire low, only the tree; dawn on the snow; a door opened: 64
   to 80 writes.
7. **A threshold** fills, drains, melts or settles: snow lying deeper, a drip down an icicle, the
   sky getting light, soot creeping up a cat.

## 4. THE CAT DID IT

*What you hang up, she brings down.*

**The idea.** A panelled room, late, a fire going, and one very tall tree in the middle of it. It is bare, and the
box of decorations is open. Every ball you play is a glass bauble. Under the tree, among the
parcels, is Figgy, who has been told.

**The hook: hang it up.** The tree has twelve loops of ribbon on it. Bring the ball gently to a lit loop and
it **stays there**, swinging, shining, for the rest of the game, and another is served. The higher, the
more it pays. So a ball is not only something you keep alive; it is something you *put* somewhere.
Every one you hang is also one more thing for the cat to look at. **Her ears, her pupils, her tail
and her behind tell you how long you have.** Then she goes. The tree rocks, and everything you
ever hung on it comes down at once: a multiball of exactly the size you had the nerve to build.
Each one you catch and hang again counts double.

**The second hook: the tree is the table.** The boughs are the flippers, in pairs, one pair above
another all the way up, hinged **at the trunk** and pointing **outward**. One key lifts every bough
on its side, shedding needles. A ball rolls out along a bough and off its tip to the one below. So the
middle is safe, and has the cat in it; the ball is lost **at the edges**, left and right, past the tips. A
ball held up on a raised bough rolls in to the trunk and waits. Good players climb it: tier, tier, star.

**The layout** (640 lines). Shape: a fir, narrow at the top, as wide as the table at the foot, with
the room showing on either side of it.

| y | zone | what is there |
|---|---|---|
| 0-110 | the top | oak beams; the **star** at (160, 34), unlit until it is earned. Left, **display 1** at (8, 24), a sampler in a carved frame. Right, a high shelf, x 236 to 304, y 86: Figgy sits here between balls and, looking at you, **pushes the next bauble off the edge with one paw.** That is the launch |
| 110-215 | tier one | boughs hinged at (150, 158) and (170, 158), 46 long. Left, a tall window with snow falling and frost in its corners. Right, Christmas cards on a string: five, that flap when hit |
| 215-330 | tier two | hinges (149, 262), (171, 262), 56 long. Left, three glass **bells** as bumpers on the window ledge. Right, the back of Santa's armchair, tartan |
| 330-430 | tier three | hinges (148, 366), (172, 366), 64 long. Right, **the fireplace**: mantel, clock, stockings, y 330 to 470, x 236 to 312; the fire lights this whole side of the tree. Left, a garland, and the **light box** on the wall with its eight buttons: a scoop |
| 432-480 | **display 2** at (96, 432) | the label of the largest parcel, tied to the trunk |
| 480-600 | the bottom tier | the two main boughs, hinges (146, 540) and (174, 540), 58 long, tips about x 92 and 228 when at rest. Sideboards of dark wood bring the ball in from the walls to y 560, x 62 and 258; the two gaps past the tips are the drains, **19 wide, no more** (section 11). Every pair of hinges has a pointed cap of bark, or a ball balances there |
| 560-640 | the rug | **Figgy**, curled round the foot of the tree, face to us at (160, 596), 100 wide, looking at the ball. Parcels. **The train**, on an oval of track at y 618: five cars, one of them open and full of straw |

**The rules.**
- **The train** goes round every nine seconds and **stops at two stations, one under each drain**. A ball that falls into the
  straw is carried round and thrown back up. You can see it coming and you cannot hurry it, but a ball held up on
  a bough will wait for a train.
- **Her mood** has five faces: *asleep, one ear, staring, wiggling, airborne.* Every bauble hung adds to it, every bell
  rung adds a little. A shot to the ball of wool settles her. Pull her tail (it hangs in the way) and she goes
  *now*: six balls may be better than waiting for eight.
- **The light box** has eight functions and they are the modes. *In Waves*: light runs up the tree
  and a shot pays if the light is on it. *Sequential*: red, gold, green, blue, in that order. *Slo-Glo*: worth
  most at the top of each long breath. *Chasing*: one bulb runs round the tree and you cut it off. *Twinkle*: anything
  lit, quickly. *Combination*: she has sat on the box.
- **The dead bulb.** Now and then a string goes out, all of it, because one bulb is loose. Nobody knows
  which. Every bulb you knock is one fewer to try.
- **Trimmed:** all twelve loops filled and no cat. Santa, who has been asleep in the armchair, wakes and lights the
  star. **The final mode, Steady On:** every light on the tree, every loop paying, and Figgy on the very top, wearing it.

**The look.** Deep fir green, black-brown panelling, gold and red glass, firelight from the right and blue
snow light from the left. *Lamplight, lights on, only the tree* (the room out), *the cat did it* (tree
aslant, half the strings dead, one eye).

## 5. STUCK

*He has done this for seventeen hundred years. It had to be your chimney.*

**The idea.** A tall old house cut open like a doll's house, on Christmas Eve, snow on the roof and a
fire in the hearth. The chimney runs down the right-hand side from the pot to the grate. Santa
is in it. He does not go up and he does not go down.

**The hook: the toy travels.** He is 64 wide in a flue 68 wide, and where he is *is* the score. He starts
with his head and arms out of the pot and his boots in the attic. Get him loose and he drops with a grunt, one floor, and is
stuck again: attic, bedroom, landing, parlour, six places over 640 lines. Whatever screen you are on,
the chimney shows some of him: a beard and two worried eyes, a belly with a buckle, or a pair of boots, kicking. **Each
floor needs a different idea:** push him from above; grease him; tickle his feet; and at the bottom, put the fire out.

**The second hook: the stove.** The iron stovepipe runs up the left-hand side, and hot air goes up
it. Drop the ball in at the bottom and it *rides*: the hotter the fire, the further up it gets out,
first floor, attic, roof. It is the best lift on any table and it is free. But the stove and the grate are one
fire, and he is above it. Stoke it to get up there and his trousers smoke, and with a yell he goes **up**. So the same
bellows that make everything easy undo what you did. The good player rides on a low fire, and lets it die at the end.

**The layout** (640 lines). Shape: lopsided. Pipe x 16 to 44, rooms x 50 to 228, flue x 236 to 304.

| y | zone | what is there |
|---|---|---|
| 0-116 | the roof | a snowy night, chimney pots, a slope of slates and snow down to the left. The sleigh, parked badly, and **three reindeer looking down the chimney**; only one nose is any use as a lamp. Santa from the armpits up at (270, 52). The **weathercock** at (106, 92): his arrow is a flipper, right key |
| 116-236 | the attic | rafters, a skylight with snow on it, **display 1** at (72, 130) in the lid of a steamer trunk. A rocking horse that kicks. A tin of goose fat on a shelf at (206, 190). An old tennis racket is a flipper, left key, (56, 214). The floor is beams, y 232, with a trapdoor |
| 236-356 | the bedroom | a child asleep in an iron bed under patchwork, a night light turning stars round the walls, a stocking on the bedpost. A pillow is a soft bumper. A feather duster on the wall by the flue. A wooden sword is a flipper, right key, (224, 336) |
| 356-428 | the stairs | twelve steps down from right to left: a ball falls down them one at a time, a note each. Portraits, crooked, that straighten when hit |
| 428-476 | **display 2** at (80, 428) | a framed motto over the parlour door |
| 440-640 | the parlour | dark panelling. Left, the **stove**, its door glowing, bellows beside it. The tree, at (92, 520), behind the play. The hearth takes x 232 to 308, y 500 to 640, with the grate, the fire and, sooner or later, the boots. The fire dogs, two long cast-iron **dachshunds**, are the flippers: pivots (88, 588) and (188, 588). **Soot** on the rug between hearth and flippers |

**The rules.**
- **An iron soot door** opens on to the flue on every floor. Where he is, it is lit; a ball through it finds him.
- **On the roof:** land on his hat three times. **In the attic:** knock the goose fat down and roll the ball through it;
  a greasy ball, twice, does it. **In the bedroom:** his boots; *gently*, with the feather duster lit. **On the landing:** he breathes in when you ring
  the bell. **In the parlour:** kill the fire. The bucket, the snow off the boots, and Soot, who can close the damper by
  lying on it.
- **Ho.** What he says is a gauge of how he is: a small ho, three hos, a word the display will not print.
- **Dawn** is the clock. The sky behind the skylight, the window on the stairs and the roof goes from ink to
  violet to gold over the whole game. He must be out by sunrise.
- **Out:** he lands in the hearth with everything that was behind him. Parcels bounce down the whole house, floor by floor, and every
  one you flip is delivered.
- **The final mode, back up:** he has to leave the way he came. Everything on the fire, both bellows, and he goes up past
  every floor like a cork, with the ball under him.

**The look.** Tudor brown, brick, soot and brass, and one warm window of light on each floor against a blue night.
*Midnight, a roaring fire, embers, first light.*

## 6. SNOWBALL

*It gets bigger. It gets smaller. It gets on the cat.*

**The idea.** A log cabin at the foot of a snowy hill, at night. The top half of the table is outdoors and blue; the
bottom half is indoors and amber; the front door is in the middle. The ball is a snowball.

**The hook: size.** Every yard it rolls in snow it **grows**. Every second it is in the warm it
**melts**. There are four sizes, and each is a different game:

| | across | on the paws | what it can do |
|---|---|---|---|
| marble | 10 | falls between them | through the letter box, the keyhole, the bird box; quick as anything |
| snowball | 16 | the usual ball | everything ordinary |
| lump | 24 | **too big to be lost** | knocks things over: buckets, barrels, Santa's cocoa |
| boulder | 34 | rests on both | through the log pile, the fence and the front door, whether or not it is open; slow, and falls short |

So the table saves you by itself, and takes it back: a boulder that comes in by the door cannot be drained,
and it has about eight seconds until it can, and fifteen until there is nothing left. **You cannot hold the ball and think**, because
it is dripping. And the paws cannot throw a boulder further than the tree: **it has to melt a little before you can get it out.**
Wait too long and it goes between them; not long enough and it falls short. A lump reaches the yard, a snowball the top of the hill.

**The second hook: build him.** There is a place in the yard for a snowman and he takes a boulder, then a lump, then a snowball, and a marble
for a nose. They must go on in order, so you *grow* what you need: how long a run, how
long indoors. The ball you deliver **stays there and is his body.** Finished, he opens his eyes and walks in
through the front door and stands between the paws, as a goalkeeper, until he melts.

**The layout** (640 lines). Shape: a hill that winds; then a room, straight and square.

| y | zone | what is there |
|---|---|---|
| 0-120 | the ridge | night sky, big stars, firs bowed with snow. **Display 1** at (176, 20), a trail map on two posts. The run starts top left: a groomed track in an S, x 24 to 296, the long way down, and the way to grow |
| 120-230 | the hill | three **firs** as bumpers: each drops its snow *on the ball*, which grows. The **pond** on the left at (84, 176): ice, where nothing grows but nothing slows; a skater going round. The owl box (marble only). A snowplough blade is a flipper on the right, (292, 214), right key |
| 230-330 | the yard | the snowman's place at (96, 270), three rings trodden in the snow. The log pile on the right (boulder only), with the shortcut behind it. A barrel, a sledge. A shovel is a flipper on the left, (28, 318), left key |
| 330-372 | the wall of the cabin | logs, seen thick, right across. Three ways in: **the front door**, x 136 to 184, two leaves that swing; the **letter box** at x 84; the **chimney** at x 262, which drops it straight in the fire. Icicles along the eaves are the drop targets, and really drop |
| 372-480 | the room | dark logs, lamplight. The tree in the left corner (52, 420), with its lights. **Santa** in an armchair on the right at (262, 420), work done, feet in a steaming tub: the tub takes a ball, and gives it back a size smaller. **Display 2** at (96, 412), a slate in a wooden frame |
| 480-640 | the hearth rug | the fire is in the right wall, y 470 to 560: near it a ball melts twice as fast, and the glow reaches the paws. **Hob** lies on her back on the rug, face at (160, 616), all four feet up; her forepaws are the flippers, pivots (110, 588) and (210, 588). She hates this. Every touch, she shakes the paw |

**The rules.**
- **What the ball is worth is what it weighs.** Same shot, four prices.
- **Boots by the fire, socks on the line, the kettle:** the warm things, for small balls. **The barrels, the pile,
  the plough:** for big ones. Every shot is on somebody's list and it is up to you to be the right size.
- **It drips.** A trail of water follows the ball indoors, and dries. Cross it and Hob sneezes.
- **Down to nothing** is how a ball is lost if she does not miss it first: a puddle, a hat, one carrot.
- **Snowed in:** a storm. It snows indoors for thirty seconds through the hole in the door; nothing melts.
- **He comes in:** the snowman, once built. Three of him and he stays: he sits down by the fire on purpose, with
  a cocoa, and it is the only sad part of the table until spring.
- **The final mode, the big one:** the boulder does not stop growing. It takes the firs, the plough, the log pile, the door,
  the chair and Santa, and there are arms and legs sticking out of it. Flip it out through the far wall.

**The look.** Two tables in two palettes: moon-blue above, amber below, and through the door each
shines into the other. *Moonlight, blizzard, fire high, morning.*

## 7. DO NOT SHAKE

*The label is on the bottom. You are about to find out why.*

**The idea.** On a dark oak mantelpiece, between a clock and a candle, stands a snow globe: a tall glass dome on a turned
wooden foot, and in it the village of Lower Wobbling, population 31, with a church, an inn, a steep street
and a frozen pond. You are in there. The room outside is there too, bent by the glass: a fire, a tree, both out of
focus, and now and then something large and soft going by.

**The hook: shake it.** Every pinball table punishes you for shoving it. On this one it is what the
table is *for*. Three keys, three shakes: left, right, up. The glass is full of water, so a shake sends the
ball off with a swirl, and it sends up **the snow**. While snow is in the air everything pays, more for
each shake. Then it comes down, and it **lies where it falls**: drifts on the roofs and in the street, slowing the
ball, stopping it, burying the very doors you need. You shake to dig out, to score, to save a ball that was gone. There is no tilt.

**The second hook: she saw that.** There is the Duchess. Each shake is a movement in the corner of a white cat's
eye. Nothing; then an ear at the edge of the glass; then **the eye**, green, taller than the church, and the pupil opening.
Then the paw. The globe goes over on its side, and down is now *left*: the snow falls to the wall, the people of Lower Wobbling
hang on to the lamp posts, the ball lands among the chimneys. She rolls it back when she is bored. Each time, it is a
little nearer the edge of the mantelpiece.

**The layout** (640 lines). Shape: a bell jar, round at the top, straight sides x 12 to 308, on a wooden foot.

| y | zone | what is there |
|---|---|---|
| 0-150 | the sky | the dome; nothing solid but the church steeple coming up to (160, 104), with its bell and weathercock. The back of the glass, and the Duchess in it: her eye at (160, 84), 150 across. A tin **sleigh** on an arc of wire swings over from side to side: Santa, two reindeer, a moving target |
| 150-300 | the hill | the church's roof, a stair of house roofs down each side, every one a slope and a place for snow to lie: they are the walls. Lit windows. **Display 1** at (96, 168), the church's hymn board. A gate on the left, a flipper, left key, (52, 262) |
| 300-430 | the square | the village tree at (160, 340), with lights. Three **street lamps** as bumpers. The inn, right, (264, 356): its door is a scoop, and its sign swings. The baker, left. A shop's awning is a flipper, right key, (276, 408). Thirty-one tiny people, each with a face |
| 432-480 | **display 2** at (96, 432) | the front of the bandstand |
| 480-602 | the pond | ice, with everything reflected in it. The two **skis**, stuck in the snow by their bindings: pivots (110, 566), (210, 566). The hole in the ice between them, with a man fishing, is the drain. He fishes the ball out once a game |
| 602-640 | the foot | turned oak, a brass plate: DO NOT SHAKE. The edge of the mantel, and how far it is |

**The rules.**
- **Flurry, squall, blizzard, whiteout:** one shake, two, three, four before it settles. Pays 2, 3, 5, 10.
- **The drifts** are six depths in eight places. A buried door is dug out by hits or thrown clear by a shake, and what comes down next covers something else.
- **The people** have a day to get through and the shakes are weather. Get the skaters home, the vicar to church, the goose to the
  inn. Between shakes they go about; when you shake they grab something, and whoever had nothing to grab floats.
- **The Duchess** loses interest if nothing moves. Five quiet seconds buys back a shake. Ring the church bell and she
  looks away. She likes the bell.
- **On its side:** twelve seconds. The roofs become a staircase, the awning and the gate the only flippers. The
  shots that are hopeless upright are easy.
- **The edge:** four inches of mantelpiece. The fourth time, it goes over, and everything floats, and somebody
  catches it: a red sleeve, a white cuff. Once. Next time there is nobody there.
- **The final mode, whiteout:** he picks it up, the real one, and shakes it, properly, and looks in.

**The look.** The village in toy colours, clean and tiny, blue shadow and yellow windows; behind it a dark
warm blur, and the eye. *A still night, a flurry, she is looking, on its side.*

## 8. NO PEEKING

*One a day. That is the rule.*

**The idea.** An Advent calendar stands on the mantelpiece: a printed card, glitter on the snow, a tall merry house
cut with twenty-four numbered doors. It is the first of December, every door is shut, and the table is as flat as
the card it is printed on. The ball is a chocolate in red and gold foil. At the foot stands a cardboard
Santa, the kind with a string: pull it and his arms fly up. He would like the chocolate.

**The hook: behind the picture.** Every door opens on a small lit room, and some are only that. But the house
is *hollow*, with a staircase in it, and a ball that goes in at one door comes out at another. Between, you
see it: the windows are oiled paper with a lamp behind, and **its shadow** goes by, down a stair, across
a landing, past somebody pouring tea, and out at number 9. Two open doors make a way through; with ten
open the house is a warren, and it is one that you dug.

**The second hook: a table you uncover.** What is behind a door may be a thing that plays: a drum (a
bumper), a candy cane (a flipper), a robin (steals the ball, and brings it back), an oven door that blows hot, a
coal hole at the end of an outlane, a sledge down the roof. They are never where they were last time. By the middle
of the month the flat card is a pinball table, and you chose the order.

**And: peeking.** Today's door is lit. The others *can* be opened. It pays three times, now, and the cardboard Santa
lowers his eyebrows, and it goes on the list, and on the twenty-fourth the list is read out.

**The layout** (640 lines). Shape: a house front, gabled, in a carved frame of dark wood; the ball falls down the
front of it over sills, ledges, shutters and gutters.

| y | zone | what is there |
|---|---|---|
| 0-110 | the roof | thick glitter snow, two gables, chimneys with smoke, a sleigh on the ridge. Doors 6, 17, 23, 3. **Display 1** at (96, 60), a banner hung between the gables |
| 110-230 | the nursery floor | four windows, balconies, a washing line of stockings (targets). Doors 11, 20, 8, 1, 14. A window box on brackets each side. If the candy cane is found it hooks on the drainpipe at (40, 214), left key |
| 230-340 | the drawing room floor | a bay window, the largest: the household round a tree, in shadow play. Doors 16, 5, 22, 10, 2. The gutter: a channel that carries a ball across to the right |
| 340-440 | the street floor | the **double door, 24**, at (160, 380), with a wreath. A lamp post left, a snowy hedge. Doors 13, 7, 19, 12, 4 |
| 440-488 | **display 2** at (96, 440) | the shop window next door |
| 480-640 | the pavement | snow, footprints, carol singers. Doors 9, 15, 18 low in the wall; 21 is the coal hole, by the left outlane. **The jumping jack**: elbows on brass split pins at (110, 588) and (210, 588), cardboard forearms and mittens as flippers, his face at (160, 620). **His mouth is the drain** |

**The rules.**
- **A day** is a door. The lit one opens, the date changes, the sky behind the house goes dark and light again, more
  snow lies, one more window is lit, and the next number lights somewhere else. Finding it is part of it: they are out of order, as always.
- **The cat** has been painted on the card once, at the printers. She is behind a different door every day. Nobody can
  explain it. Nine sightings is a mode, played by the cat.
- **Rooms that are only rooms** pay, and hold a joke: a goose asleep, the plumber, a door with a door in it (23), the back of Santa.
- **Chocolate:** every ball he swallows shows. His eyes get rounder.
- **It remembers.** The calendar is kept on the disk with the high scores. A machine that knows the date opens today's
  door for nothing, and in December that is a reason to turn it on.
- **The final mode, the twenty-fourth:** the double doors, and the real thing: a hall in dark oak, a roaring fire, the tree, and all twenty-four
  doors banging open and shut while the list is read. Every peek on it is a door that shuts for good.

**The look.** Printed card: flat warm inks, a slight misregister, glitter; and behind each door a room that is
*not* flat, deep and lamplit. *The first, the twelfth, a night with every window lit, the twenty-fourth.*

## 9. PASS THE SPROUTS

*Somebody has to eat it.*

**The idea.** Christmas dinner, from straight above. A long dark oak table, a red runner down the middle, candles,
silver, a goose, a pudding, crackers, and family down both sides: the tops of their heads, their paper crowns, their hands. The
fire is behind Santa, who has the head of the table, has finished work, has had sherry, and is asleep with his head back. You are at the foot. The
ball is a Brussels sprout, and it is on your plate.

**The hook: not while they are looking.** Your fork and knife are the flippers. Get the sprout on to somebody *else's* plate and it is theirs.
But they are looking. From above you see it at once: a **crown** is somebody busy, a **face** is somebody watching. Heads go
up and down on their own time; a shot into a watched plate comes straight back with another one. So every shot
at this table is also a question of when. Miss them all and it rolls home to your plate. Three on your plate and
you eat them.

**The second hook: pass it along.** Everything on this table gets passed. Six dishes stand at eight places round the sides, and
whenever one is used **they all move one place round**, hand to hand. What stands at the two places by your own elbows decides what your
outlanes are: the gravy boat catches the ball and pours it back, the bread basket throws it, the bowl of
sprouts gives you another. A ball that lands in a dish goes round with it.

**The layout** (640 lines). Shape: a long table, x 34 to 286, rounded at the corners; chairs, elbows and floorboards beyond it.

| y | zone | what is there |
|---|---|---|
| 0-120 | the head | firelight and the edge of the hearth along the top. **Santa**, leaning back asleep, face up, at (160, 44), crown askew, beard rising and falling: **his snore** draws the sprout in and blows it away. The arms of his chair, and his hands with a glass in one, are walls. The tree comes in at the top right corner, baubles and all |
| 120-210 | the starters | **display 1** at (96, 136), a silver tray, engraved. Three **candles** as bumpers, (62, 164), (258, 160), (160, 214): each flame gutters when hit and throws light round it. Gran on the left (62, 210), holly in her bun |
| 210-330 | the goose | on its dish, centre (160, 268), 100 long, on a bed of potatoes: bash it and it loses a leg. Uncle on the right (290, 250), bald: the best bumper on the table. **Dickens**, on a chair on the left at (30, 290): two ears, two eyes, and an arm in a black sleeve and white glove, reaching. A cake slice is a flipper on the right, (270, 330), right key |
| 330-430 | the afters | **the pudding**, (214, 376), alight: blue flames that wander. **The mash**, (104, 380), a mountain with a crater of gravy; hit it enough and the river runs, down the runner to your end, slow and brown. A ladle is a flipper on the left, (46, 402), left key. A cousin in a booster seat, right, who *likes* sprouts, and will be spotted |
| 432-480 | **display 2** at (96, 432) | the lid of the cracker box |
| 480-640 | your place | a woven mat, the **fork** on the left and the **knife** on the right, pivots (110, 588) and (210, 588); your plate, x 90 to 230, below them, with what you have been given on it. A dish at each elbow. Napkin, glass, your own paper crown |

**The rules.**
- **You cannot just wait.** Hold the sprout on your fork for more than two seconds and the talk stops, and heads
  come up, one after another.
- **Six people, six habits.** Gran looks up often and forgives. Uncle never looks up, but he talks with his fork. The aunt looks when a
  *candle* is hit. The teenager is not looking at anything. The cousin eats it. Grandad is asleep, or is he.
- **Both flippers at once pulls a cracker.** One a ball: a bang, a flash, the sprout goes up the table, somebody gets a crown, and the
  display tells the joke. The joke is terrible. There are forty.
- **The goose** goes, by degrees, to Dickens. When there is only the bone he brings it back.
- **The gravy** spreads on the cloth where it was spilled, and a sprout in it is slow and leaves a track.
- **Seconds:** a sprout that is passed on successfully three times comes back as a *bigger* helping: two sprouts at once.
- **The final mode, the tablecloth.** Everybody stops. Hands on the end of the runner, both keys, and **pull**: if the time is
  right everything stays standing and there is nothing under it but bare black oak, and every shot on the table is open. If not,
  there is dinner everywhere, which also scores.

**The look.** The only one from straight above, and the richest table: oak, linen, silver, goose brown, candle gold, holly.
*Candlelight, the pudding* (lights out, blue flame only), *gravy, the tablecloth.*

## 10. What they would ask of the engine

Not a plan: a list to argue with. ESCAPEMENT's engine already has a split palette, runs played by state, solids that
move, four flippers, a ball that is carried, and walls that come and go; 640K's has a second ball.

| ask | wanted by | rough cost, and the hard part |
|---|---|---|
| **eight flippers on two keys**, two to four in view | THE CAT DID IT | four today. The test is the same for each and only those near the ball need it. Sprites: four shapes of bough, mirrored, five poses |
| **balls that stay**, up to twelve, hanging | THE CAT DID IT | props, not balls, until she jumps |
| **up to six balls loose at once** | THE CAT DID IT | the hardest single thing in the six. A step is 13.5k clocks a ball in free flight (FLIPPER-SPEC 12.4), so on a 4.77 MHz machine six cannot all be stepped in full. A way out: two real balls and the rest falling on drawn paths, which can be caught only at the bottom tier |
| gravity that leans | THE CAT DID IT, DO NOT SHAKE | one number |
| **a tall sprite at six heights** | STUCK | he moves only between shots, so he can be drawn into the plate, one floor at a time, while the ball is held |
| a ride on a path, how far by a level | STUCK | there: a carried ball with another end |
| **a ball of four sizes** | SNOWBALL | walls are met at the ball's radius, so four sets of distances or a radius in the test; four ball sprites (34 across is 4.5 times the pixels of 16, and slow, which helps). The boulder's compose on a CGA or a Hercules must be priced first |
| **depth of snow** by place | DO NOT SHAKE | eight places, six depths: a drag, a few lamps, and the drift itself drawn by a threshold in the palette |
| gravity from another side for twelve seconds | DO NOT SHAKE | a sign and a swap. Hard part: the solids must make sense both ways |
| a ball with no ball: **a shadow on lit windows** | NO PEEKING | a hold with a path; the shadow is a palette flip-book in each window, no sprite at all |
| **twenty-four patches of picture**, about 40 x 40 | NO PEEKING | 1,600 bytes each before packing, and one shown at a time. The most art of the six |
| state kept on the disk between games | NO PEEKING | as the high scores are |
| **walls and bumpers that are there by turn** | NO PEEKING, PASS THE SPROUTS | ESCAPEMENT's solids by state |
| both keys pressed together, as one | PASS THE SPROUTS | reading, not work |

**On CGA and Hercules** the light goes and the drawing stays. THE CAT DID IT, STUCK and PASS THE SPROUTS are shapes and faces and
survive. NO PEEKING is line art to begin with, the best of the six there. SNOWBALL loses its two palettes (cyan and white above, red and white
below, if the CGA's were split) but not its idea. DO NOT SHAKE needs flying snow over everything, which there is pixels: the worst.

## 11. What was tried in a grey box

`floppy-flipper/xmas/hooks.py`: a circle, lines and capsules with the game's gravity and top speed, and a player who flips when the ball is well
out along a flipper, a little early or late. **Sums, not play**, and only for the ideas that looked most likely to fail.

- **Flippers hinged in the middle work.** With the player 45 ms out, a ball on the tree lasts 44 s, against 80 on an ordinary
  pair in the same room. The ball is untouched for more than 1.5 s at a time during 33% of play, against 66%.
- **But the side gaps must be 19,** as between Event Horizon's flippers. The first drawing had 28; at 24 a ball lasts 26 s.
- **And a ball balances on the trunk** between a pair of hinges, for minutes. Each pair needs a pointed cap.
- **The train cannot simply pass.** One wagon on a six second round is under a lost ball 8 times in 100, a joke rather than a
  save. Stopping 1.5 s under each drain makes it 22, and a player who holds the ball up can wait for it.
- **The snowball has a rhythm nobody designed.** If the paws give up speed to weight, a boulder rises 134 lines, a lump 372, a snowball
  667. So a boulder cannot be thrown out of the door, a lump reaches the yard, and a snowball the top of the hill: melt, but not too much.
- **Growing takes the whole run:** 900 units of it, five to eight seconds, is two to three sizes. At a size lost every five
  seconds indoors, half that by the fire, a boulder is safe for some 7 s and gone in 15.
- **"Not while they are looking" fails if waiting is free.** Heads down three seconds and up two: a shot at any time goes unseen 61
  times in 100, but one made just after a head goes down always does. Hence the rule that they look up when you dawdle.

## 12. Side by side

| | THE CAT DID IT | STUCK | SNOWBALL | DO NOT SHAKE | NO PEEKING | PASS THE SPROUTS |
|---|---|---|---|---|---|---|
| the brief: dark wood, fire, tree, Santa, cat | all of it, in one room | all of it, in one house | all, with a hill of snow above | wood and fire are outside the glass | behind the doors, and in the frame | all, seen from above |
| the new idea in the *play* | a ball you leave behind comes back with all the others | the toy travels down the table | the ball grows and melts | shaking is the game | the ball goes behind the picture | a target must not see you |
| how much of a ball it touches | every shot: hang it, or keep it | where he is changes one screen at a time | every second | whenever you dare | more each day | every shot |
| what a new player does in the first ten seconds | meets the cat, loses one at the side, looks for the train | laughs, then hits him on the hat | rolls down the hill and through a door | shakes it | opens a door | gets one back in the face |
| what a good player does | hangs eleven, and knows when to stop | keeps the fire low | is the right size at the right door | shakes once, and rings the bell | digs the warren that suits them | watches heads, not the ball |
| the risk | the middle is full: the ball lives in two sides, 60 to 80 wide | little room: rooms 170 wide, an attic 46 lines tall | a boulder is slow, and slow can be dull | two lanes 36 wide past the church | thin at the start, by design | hands hold the cutlery; 150 clear between the plates |
| engine work asked for | the most, if six balls must be real | the least | middling: ball sizes | middling | middling, and the most art | little |
| CGA and Hercules | good | good | middling | poor | good | good |

**The recommendation is THE CAT DID IT.** It is the table that was asked for: one warm dark room with the tree, the fire,
Santa and the cat in it, and it could be no other table. Its hook is a decision on every shot, how greedy to be, and the player can see the
answer coming in a cat's face. The odd geometry held up in a grey box. Its price is the multiball: six real balls
are too much for a 4.77 MHz machine, so two would be real and the rest would fall on drawn paths (section 10).

**SNOWBALL is the best new idea for a ball** and runs it close: nothing else here changes the game every second, and the sums gave it a rhythm nobody
had designed. If what is wanted is the boldest play, it is this one. **PASS THE SPROUTS** is the funniest, looks like no other pinball table, and asks
little of the engine. Any of the three is worth a playable grey box next.

DO NOT SHAKE has the best single picture, the eye behind the steeple, and needs its village laid out again before it is a table. STUCK tells the best story and has the
least room to play in. NO PEEKING is the one to come back to every day, and asks for the most painting.

**What painting them settled, or did not:**

- **THE CAT DID IT:** the boughs vanished against the tree until each had snow on its needles and a red bow: **snow means it moves**. The cat fills the safe
  middle of the bottom view, so nothing else may. The tree bursts when she jumps but does not lean: that would take a second plate.
- **STUCK:** he is 153 lines tall, so nearly every view shows nearly all of him, and "how far down" needs no words. Six places are really five. The second display
  leaves the stairs 60 lines, not enough to fall down.
- **SNOWBALL:** the paws are at line 534, not 588, so that her whole face shows below them. The run sheds the ball between the pond and the firs, straight at the snowman's
  place. Three of the eight panels share a framing.
- **DO NOT SHAKE:** the Duchess, her paw, the drifts and the hand are sprites as large as the screen, though few and rare; only the pupil, the
  snow in the air and the lights are palette. The displays are the church's front and the bandstand.
- **PASS THE SPROUTS:** a crown seen truly from above looked like a cupcake: the heads tilt. Each plate has a ring, gold for safe, red for caught. The pudding
  is the best mode: everybody looks one way. The gravy runs down the left side to your fork, not down the runner.
- **NO PEEKING:** the rooms are only a reward when the card is dark, so the table should get darker as the month goes on. The shadow needed a bright rim and a
  little of its red foil. The doors take both sides, which leaves the middle, about 140 wide, flat: the upper half wants a flipper of its own.
  Three of the eight panels share a framing.

| | THE CAT DID IT | STUCK | SNOWBALL | DO NOT SHAKE | NO PEEKING | PASS THE SPROUTS |
|---|---|---|---|---|---|---|
| moving colours: common, top, low (of 96, 64, 64) | 96, 59, 58 | 96, 57, 64 | 93, 61, 62 | 92, 62, 64 | 96, 61, 57 | 96, 64, 58 |
| share of the table's pixels that move | 29% | 16% | 21% | 21% | 26% | 31% |
| colour writes per 35 Hz frame, on average, top and foot (about 98 fit) | 48, 50 | 47, 51 | 44, 51 | 45, 50 | 59, 55 | 42, 36 |
| the plate, zlib level 9 (ESCAPEMENT's is about 76KB) | 55,286 | 44,355 | 54,058 | 52,954 | 40,082 | 46,916 |

Averages in each table's first state, by the scripts that painted them. No frame's worst case has been scheduled, nothing here has run on
the engine or in an emulator, and what the characters cost in video memory has not been counted: price that first for whichever is chosen.

`python3 floppy-flipper/xmas/mkpage.py` builds `site/`, a page where every storyboard panel plays with its palette running, and each table can be looked round, in
each of its moods. **The ball follows drawn paths. No layout has been played and no shot has been proved.**

![THE CAT DID IT](floppy-flipper/xmas/out/catdid-story.png)
![STUCK](floppy-flipper/xmas/out/stuck-story.png)
![SNOWBALL](floppy-flipper/xmas/out/snowball-story.png)
![DO NOT SHAKE](floppy-flipper/xmas/out/shake-story.png)
![NO PEEKING](floppy-flipper/xmas/out/nopeek-story.png)
![PASS THE SPROUTS](floppy-flipper/xmas/out/sprouts-story.png)

## 13. Thought of, and left

- **Midnight:** the Nutcracker's battle on the parlour floor, two armies of toys and a front line your shots push up or down the table. The best of
  those left out. It lost to PASS THE SPROUTS because a battle is a tug of war, and a dinner is funnier.
- **Unwrapping:** the table is one enormous parcel; the ball tears the paper off in strips and finds out what table it is on. NO PEEKING has its idea, with better manners.
- **The night shift:** Santa's workshop at four in the morning, belts, paint, one elf awake. It is a factory, and 640K already builds things.
- **Rooftops:** the sleigh crosses the table and drops the ball down one chimney of nine. A good mode for STUCK.
- **The nine o'clock train:** a toy railway as the table. ESCAPEMENT has the rail; the train that stops under the drains is what was worth keeping.
- **The shop window:** the table behind glass, a crowd of noses in front of it. A good attract mode.
- **Naughty or nice:** not a table but a scoring rule for any of them (section 2).
