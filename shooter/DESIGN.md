# Hollow Moon: design

A sideways scrolling shooter in the manner of the arcade games of 1981, with its own
story, art, land and music. Machines have dug a moon hollow, and now they dig on towards our
town. Fly in, all the way down, and put out the heart that drives them.

It needs D32BASIC 2.1.

## Rules

* The land never stops. Touch it, or anything on it or in the air, and the ship is lost.
* Fuel runs out in 26 seconds. Hit a green tank with a shot or a bomb and you take in what
  was in it, four seconds' worth. With none left you fall.
* Five stages, 38 seconds each, run into each other without a stop. A lost ship starts its
  stage again with a full tank.
* The heart stands in a hall at the end of the fifth. It takes three hits. Miss it, and the hall comes
  round again. Put it out for 5,000 and 10 for each point of fuel left. Then there is
  another moon, where the machines are giants, twice or four times the size, and quicker, and rockets that
  stood still now fly.
* You start with four ships, and get another for every 10,000 points. The best score is kept
  on the SD card, in `HOLLOW.DAT`. If the card is full or protected the game says so and goes on.

| Stage | Land | What is new |
|---|---|---|
| 1 The Ridge | hills under the stars | rockets that go up as you come, saucers before long |
| 2 The Caverns | a roof as well | saucers all the way |
| 3 The Works | towers | guns that aim at you, the first two meteors, and saucers in rows of three |
| 4 The Vault | a winding way through crystal | meteors all the way, which can't be shot, and saucers in rows of four |
| 5 The Heart | a tunnel cut in steps | saucers in rows of five, and the heart |

| Points | | | |
|---|---|---|---|
| Rocket flying | 100 | Rocket standing | 50 |
| Saucer | 150 | Fuel tank | 150 |
| Gun | 200 | Dish | 300 |
| Gun's shell | 20 | The heart, each hit | 500 |

## Controls

Joystick, arrow keys or QAOP to fly. Left or right on the title chooses one button or two. With one, the
classic way, every button shoots and bombs at once. With two, the first button or space shoots, and
the second, B or M drops a bomb. You can hold them. H is pause.

## What is here

* `HOLLOW.BAS`: the game. `RUN "HOLLOW"`, with the `.SL2`, `.PAL` and `.MAP` files in the same folder.
* `HOLLOW.MAP`: the stages, as text. [make/stages.py](make/stages.py) grows them and says what the letters
  are; [make/check.py](make/check.py) proves that each can be flown.
* [make/art.py](make/art.py) draws all the pictures and chooses their colours. It needs Python's Pillow
  and numpy.
* [test/run.py](test/run.py): flies the game by itself in jnext.

Art, words, music and sounds were all made for this game.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing
beside you.

| Lines | Part |
|---|---|
| 50 to 60 | start |
| 100 to 290 | the main loop |
| 600 to 710 | a ship lost, the heart out |
| 950 to 985 | sounds and tunes |
| 1000 to 1488 | the eight jobs that take turns: the next column of land, fuel, score |
| 1500 to 1660 | stick, keys, shooting |
| 1700 to 1897 | is anything touching you? |
| 2000 to 2190 | enemies think |
| 2200 to 2652 | what shots and bombs hit |
| 3000 to 3570 | from one stage into the next, and the fades |
| 4500 to 4720 | score, ships, fuel bar |
| 5000 to 5540 | a new game, the start of a stage |
| 5600 to 5622 | hiding the edges |
| 6000 to 6250 | a crash, the end of the heart |
| 7000 to 7200 | title and instructions |
| 8000 to 8930 | loading, with the title on show meanwhile, and the best score |
| 9000 to 9150 | sounds, tunes and the other `DATA` |
| 9900 to 9920 | the busiest variables |

## Land without end

The land is a map of tiles, 40 across, exactly as wide as the screen. `ZXSCROLL (SX,0),1`
says which point of the map is at the left of the screen, and what goes off at the
left comes back on at the right. Add 1 to `SX` in every frame and the land moves. Nothing is drawn
again: the Next does it all.

But what comes back has to be new. When a column has gone off the left, there are eight frames before it is needed
at the right, and in those the program draws the next piece of land over the old one. You mustn't see
that, so 8 points at each side of the screen are hidden, with a **clip window**: the Next shows a layer only inside a box
that you give it. The box for the tiles is register 27, and it takes four numbers one after the other: left, right, top, bottom. Left
and right count in twos in PMODE 6. `ZXREG 28,8` first says that the next number is "left" (line 5620):

    ZXREG 28,8:ZXREG 27,4:ZXREG 27,155:ZXREG 27,0:ZXREG 27,255

Line 5610 does the same for the picture behind, with register 24, so that the edges are black. `SCREEN` and `ZXTILE ON` open the tiles' window
again, so 5620 is called after them: at the start of a stage, and when the picture changes.

Until D32BASIC 2.1 each `ZXSCROLL` opened the window too. Then 16 black sprites stood over the edges, eight a side, each twice its size:

    FOR I=0 TO 7:ZXSPRITE 100+I,(-24,I*32),24,8:ZXSPRITE 108+I,(312,I*32),24,8:NEXT

Sprites have a window of their own, and it is left alone, so a saucer shows for a moment on the black edge as it comes and goes. Nothing puts
that window back after BREAK, and the next program's sprites would be cut off.

A column is a few boxes: sky, rock and the top of the rock. `F()` and `R()` say how high floor and roof are, and if the
next column is one higher or lower, the top is a slope.

## Eight jobs that take turns

A frame is a fiftieth of a second, and everything has to fit in it. A column is needed only every eighth
frame, so its work is cut into four jobs. With the fuel, the score, the rockets' queue and old blasts that makes
eight, and `ON (L AND 7)+1 GOSUB` in line 150 does one of them in each frame.

Shots, the stick, bombs and the land take turns too (line 210), in frames of four. Something that moves 7 points a frame and is
looked at every second frame has moved 14, and no target is narrower than 16, so nothing slips through.

Bombs did slip through at first. Each is looked at every fourth frame, and after a long fall it moved 20 points in that time. Now it
stops getting quicker at 3.4 points a frame. And one that lands beside a thing sets it off too (line 2640), as you would expect of a bomb.

## Depth

The picture behind has three bands: far, middle and near. The nearer, the faster they go: one point for every 8,
4 and 2 of the land. The Copper does it. It is a part of the Next that changes
things while the picture is being drawn, so `ZXCOPPER 168,ZXSCROLL (S2,0)` means "from line 168 down, scroll the
picture to here". The same trick keeps the fuel and the score still at line 232.

In the first version these pictures seemed to run backwards at times. They were shaded with a fine
chequered pattern, and moved a point at a time. A pattern that repeats every two points looks the same moved one to the
left as one to the right, so the eye may choose either, like the wheels of a wagon in a film. Now
the shading is in whole rows (`STRIPES` in `make/art.py`), which show no sideways movement of their own.

A band has to end in plain rows, or you would see its edge slide along the next one.

## Things that stand on the land

Rockets, tanks, dishes and guns are tiles too, so they move with the land and cost
nothing. `ZXMAP` asks which tile is at the point of a shot. Its number says what was hit and which quarter
of it, so line 2510 knows where the rest is, and puts a blast in its place.

A rocket becomes a sprite only when it takes off. Each one, as it is drawn, joins the end of a queue (line 1350). They reach you in the
same order, so only the first in the queue has to be looked at.

## The giants

They began as a mistake. A sprite keeps its flags, and the blasts that end the first moon were drawn at twice and four times the size, so
the next moon's rockets and saucers were too. The first player loved them, so they stayed.

`X` and `Y` are still those of a small enemy, in the middle of the giant, and lines 161 to 164 draw it `OA` or `OB` points further
up and left. So nothing else had to change but how near is a hit (line 5446). A shot counts anywhere on a giant, but only its
middle hurts you.

## More machines at once

There are places for eight machines, each with plain variables of its own: `K1` to `K8` say what they are, 0 for nobody. Before stage 3 only the first
four are used (line 2345), so the beginning is as gentle as it was. In each frame one of the first four thinks and one of the second (line 2010).

In the map, a row of saucers is only the letter `S` or `s` again every four columns. `trains` in `make/stages.py` puts them there.

## Saucers that know the cave

A saucer sways round the height at which it came in. At first that was all, and as the cave bends, some flew on inside the rock, where no shot could reach them. The first
player called them sneaky devils.

Now `TM()` and `BM()` say how high and how low a saucer may go in each column of the map (line 1080), and one that has gone too far turns back (line 2134). The limits
come from roof and floor, but behind a tower they open only 6 points a column. So they make a ramp up to each tower, and a saucer, which comes from the right, starts to climb
before it gets there.

It could also have followed the middle of the cave. That was tried, and was worse: then saucers were always at the height where you have to fly, and a simple pilot
no longer got through.

## Slopes

A cell with a slope is half rock and half sky. `Z1` and `Z2` (line 1870) are how far across the cell and how
far down the point is, from 0 to 1. On a slope that goes up to the right it is rock if they add up to 1 or more.

## From one stage into the next

There is no stop. The tiles of all five lands are there all the time, so the new land simply follows
the old. The picture behind can't do that. So it fades to black, the screen changes to the next picture, whose colours are black already, and that fades in
(line 3500).

A fade is the same colours again and again, each time a little darker. `ZXPALETTE C,A$` sets many in one statement: the first character of `A$`
is for colour `C`, the second for `C+1` and so on. A character's code is the colour, `RED*32+GREEN*4+BLUE`, with red and green 0 to 7 and blue 0 to 3. So all the
sums are done while the game loads (line 8110): `CO$(J,K)` is all 48 colours of stage `J`'s picture, at brightness `K`, from 0, black, to 7. During the game a step of the
fade is only a string to send. `ZXPALETTE` waits for the end of the frame while the Copper runs, and at the end of the loop that is just what is wanted.

Two things to know:

* **32 colours or more at once stop the Copper for a frame.** All 48 together made the score line jump at each of the 14 steps, as the Copper keeps it still. So
  line 3530 sends one half, and the other half four frames later. No jumps.
* **A character holds one of 256 colours, and the Next has 512.** These dark pictures need the others: with strings alone the green caverns turned
  blue. So after the fade, line 3550 sets each colour exactly, one every second frame, with `ZXPALETTE C,R,G,B`.

When the heart goes out the sky turns white and then slowly dark, in the same way (line 6240). There every colour is the same grey, so `STRING$` makes the string.

Four pictures make five stages: the Vault is the Caverns in blue.

## If a frame takes too long

Then line 235 waits for the start of another one. The land stands still for a fiftieth of a second, which you hardly
see. To go on at once would be worse: the land would move while it is being drawn, and break in two across the
screen.

## What makes it quick

* **Sums first, then the `ZX` statement.** D32BASIC turns sums into machine code the first time it does them, but reads a `ZX`
  statement again each time. `ZXMAP(X*.125,Y*.125)` takes 0.18 of a frame. `C=INT(X*.125):R=INT(Y*.125)` and then
  `ZXMAP(C,R)` takes 0.05.
* **Whole numbers** in `ZXSPRITE` and `ZXMAP`, for the same reason.
* **`*.125`, not `/8`**: 0.007 of a frame against 0.018.
* **The busiest variables first.** `ZX` statements look for a variable in the order they were first used, so line 9910 uses the busy ones before
  anything else.
* **Numbers in arrays, not letters in strings,** for the land: `F1=F(W1)` against `ASC(MID$(F$,W1,1))`.

## How fast it is

In the jnext 1.5.46 emulator with D32BASIC 2.1, flown by `test/run.py`, shooting and bombing all the time. A
frame is late when its work took more than a fiftieth of a second. The land then stands still for
one more. The brackets are the game as it was before 2.1, with four machines at most, on D32BASIC 2.1 as well.

| Stage | Frames | Most machines at once | Late, core before 3.03 | Late, core 3.03 |
|---|---|---|---|---|
| 1 | 1862 | 4 | 19 (19) | 17 (17) |
| 2 | 1862 | 4 | 15 (16) | 13 (13) |
| 3 | 1862 | 4 | 15 (13) | 11 (10) |
| 4 | 1862 | 6 | 19 (13) | 14 (11) |
| 5 | 2339 | 6 | 22 (16) | 16 (13) |
| all five in one go | 10017 | 6 | 40 (27) | 23 (23) |

So about 1% are late. On D32BASIC 2.0's statements it was up to 22%. (The single stages count part of
the change to the next one, and their pilot's own work differs a little.) A pilot that doesn't shoot meets seven at once in the Works and the Heart and eight in the Vault,
with no more late frames.

On an older core the picture behind used to move half as often, to save time. That isn't needed any more, so it is gone.

The same tests fly each stage with everything able to hit the ship. A simple pilot got through the last three stages
without losing a ship, lost one on the Ridge and four in the Caverns. Another test lets every saucer fly its whole way, on both moons, and none
may be in the rock. For a giant that is its middle: the rest is too big for the tunnels.

The first version was played on a KS3 as far as the Vault, where the meteors won. Stages 1 to 3 have had
more rockets, saucers and guns since then, and stages 3 to 5 the rows of saucers.

## Things to change

* How many machines: the letters `S`, `s`, `M` and `m` in `HOLLOW.MAP`. From which stage on there can be eight: line 2345.
* The land: `HOLLOW.MAP`, by hand, or the limits in `make/stages.py`. Run `make/check.py` afterwards.
* How much is in a tank: the 24 in line 2540. How fast it is used: `FU=FU-1` in line 1460.
* How near you have to be before a rocket goes: `TD` in line 1420.
* Hits to put the heart out: `HH` in line 5450.
* The music: lines 9011 to 9018.
