# Cinder: design

A maze chase in the manner of the arcade games of 1980, with its own story, characters,
art and mazes. Cinder is a small dragon who likes gold. Four castles are full
of it, and four knights want it back.

## Rules

* Take every coin and pepper in the castle, and you go on to the next. There are four
  castles, which come round again in other colours. Each time the knights are faster, the
  peppers last less long, and the treasure is worth more.
* A knight who touches you costs a life. You start with four, and get another for every
  10,000 points.
* A hot pepper lets you breathe fire for a while. The knights outside turn and run. Touch
  one and he is an empty suit of armour, which runs to the guardroom to be filled
  again. The first is worth 200, then 400, 800 and 1600.
* The tunnels at the sides lead to each other. Knights are slow in them.
* A treasure appears under the guardroom twice in each castle, for nine seconds. It is
  worth 100 to 5000.
* A coin is 10 points and a pepper 50.
* The best score is kept on the SD card, in `CINDER.DAT`.

## The knights

They take turns of patrolling the corners (7 seconds, later 5) and hunting (20 seconds). When they
change their minds they turn round, so you can see it.

| | Crest | Hunting, goes for |
|---|---|---|
| Rush | red plume | where you are. When there are fewer than 50 coins left, a little faster |
| Vesper | pink wings | seven cells ahead of you, to cut you off |
| Basil | blue crown | the pepper nearest to you, so he is in the way when you need it. No peppers left: you |
| Plod | wide yellow hat | where you were two and a half seconds ago, along your footprints |

Afraid, they go any way at random.

## Controls

Joystick, arrow keys or QAOP. You keep going until there is a wall. Push the way
you want to turn at any time in the last quarter of a second before a corner, and you turn at the
corner, even if you have let go by then. H is pause. Fire, space or ENTER starts.

## What is here

* `CINDER.BAS`: the game. `RUN "CINDER"`, with the two pictures in the same folder.
* [art/sprites.txt](art/sprites.txt): the sprites, as letters.
* [make/art.py](make/art.py): makes `CINDER.SL2`, the sprites and tiles, and
  `CINTITLE.SL2`, the title. It needs Python's Pillow.
* [make/check.py](make/check.py): proves that every coin and pepper can be reached, and
  looks for other mistakes in the castles.
* [test/run.py](test/run.py): plays the game by itself in jnext.

Art, words and sounds were all made for this game.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing
beside you.

| Lines | Part |
|---|---|
| 50 to 60 | start |
| 100 to 230 | the main loop |
| 600 to 710 | a life lost, a castle emptied |
| 1200 to 1290 | stick and keys |
| 1400 to 1450 | is a knight touching you? |
| 1500 to 1840 | you, in the middle of a cell: corners, coins, peppers |
| 2000 to 2380 | a knight, in the middle of a cell: which way now? |
| 2600 to 2660 | you touch a knight |
| 3000 to 3950 | jobs that take turns |
| 4500 to 4620 | score and lives |
| 5000 to 5830 | a new game, building a castle, everyone to their places |
| 6000 to 6910 | being caught, an empty castle, music |
| 7000 to 7200 | title and instructions |
| 8000 to 8900 | loading, and the best score |
| 9000 to 9660 | the castles and all the other `DATA` |

## Fifty pictures a second

The loop goes round once for every picture the screen shows, and five characters move
each time. That leaves a fiftieth of a second for everything, about 250 short sums. Three
ideas make it fit.

**Think only in the middle of a cell.** Between the middles of two cells there is
nothing to decide. So `C` counts down how far it is to the next one, and until then moving is
three sums (line 110 for you, 120 to 150 for the knights). Six frames in seven, that is all
a knight costs.

**Use plain variables for what happens every time.** `X1` is about five times as quick to reach as
`X(1)`. So the four knights have a line each, which looks clumsy but is quick. What is only
needed when a knight thinks is in arrays, and one subroutine at 2000 thinks for all four:
the line hands it the knight's numbers in `XK`, `YK` and `CK`, and takes them back after.

**Take turns.** Line 180 does one of eight small jobs in each frame: the dragon's legs, two
knights' legs, the score, the clock. Each is done six times a second, which is plenty, and
no frame has to do them all.

## Speeds that aren't whole numbers

You move about 1.24 points a frame, so you don't land exactly on the middle of a cell. When `C`
goes below zero, line 1510 steps back to the middle, and line 1560 goes on from there by the
same bit, perhaps round a corner. Nothing is lost, so everyone keeps an even
speed and nobody drifts off the path.

## Corners

Nobody can push the stick at exactly the right fiftieth of a second. So line 1260 writes
down the way you pushed, `W`, and until when it counts, `WT`. In the middle of a cell line 1540 looks
at that note, not at the stick. If there is a way there, you turn; if not, you carry on.
Turning back needs no corner, so line 1280 does it at once.

A stick is easily pushed on a slant. Line 1255 then takes the way that is a turn.

## The castles

A castle is drawn in letters in lines 9010 to 9364: `#` wall, `.` coin, `O` pepper. Only the left half,
as the right half is its mirror image. Change them, then run `python3 maze/make/check.py`.
Paths need two cells of wall between them, and no dead ends.

Line 5400 and on turns the letters into tiles. The nice trick is the walls. Look at a corner
where four cells meet: if all four are wall, it is stone, or else it is floor. A cell has four corners, so there are
16 sorts of wall tile, and adding 1, 2, 4 and 8 for the corners that are stone gives the tile's
number (line 5530). The program puts in every edge and corner itself.

At the same time line 5580 notes in `E()` which ways out each cell has: 1 for right, 2 for
down, 4 for left, 8 for up. After that nobody needs to look at the map to know where they can go.

The coins are only on the map. `ZXMAP` asks what is in your cell, and `ZXTILE` takes
it away.

## Knights that choose without sums

A knight never turns back by himself, so in a corridor there is one way to go and `F()`
says which. At a junction he takes the way that points most towards his target. That is a
question with few answers: is it left or right, up or down, and is it further
up and down than across? Eight answers, times 16 sets of ways out, is 128 cases. Lines 8130 to 8150
work them all out once, at the start, and then `G=B(O+Z)` is all the thinking there is.

What makes the four different is only the target, `TX()` and `TY()`: lines 3030 and 3420 to 3440.
Plod's footprints are 16 places in a ring. Each time a new one is written over the oldest,
and the oldest is where he goes.

An empty suit must always get home, and always heading towards the gate isn't enough: he can go round
a block for ever. So when a castle is built, lines 5663 to 5667 put a sign in every cell, in `HM()`. They start at the
gate, give each cell next to it a sign pointing back, then each cell next to those, until all have one.
Following the signs is the shortest way home from anywhere.

`K()` says what a knight is doing: 0 hunting, 1 afraid, 2 an empty suit, 3 waiting in the
guardroom, and 4 to 8 the steps of going out of it and into it.

## The tunnels

Each end is under a tower, which is a sprite drawn in front. When you are hidden by one,
line 1610 moves you 312 points across, under the other.

## Sounds while everything moves

`PLAY` waits until its note ends, and a note ends with the frame. The loop has to wait for the end of
the frame anyway, so line 210 plays one shortest note as the wait, and costs nothing. An
effect is a row of such notes, three letters each. If a frame has already taken too
long, the note is left out.

When a knight is caught everything stops for half a second. That is a rest for the player,
and a chance to use `PLAY` as it is meant to be used.

## How fast it is

In the jnext 1.5.46 emulator, playing each castle to the last coin by itself. A picture is
late when its work took more than a fiftieth of a second.

| Castle | Frames to empty it | Late, core before 3.03 | Late, core 3.03 |
|---|---|---|---|
| 1 | 2700 | 1.9% | 0.8% |
| 2 | 2960 | 1.8% | 0.9% |
| 3 | 2664 | 1.5% | 0.8% |
| 4 | 2603 | 1.8% | 0.8% |

A late picture stays for two fiftieths, so that is 49 or more a second. Most are when you
eat a coin while two knights think.

Ian has played it on a KS3, and it runs well there. Late pictures have not been counted on one.

## Things to change

* How hard a castle is: lines 5672 to 5682.
* How long a push is remembered: the 12 in line 1260, in fiftieths of a second.
* What each knight goes for: lines 3030 and 3420 to 3440. Try 0 for Vesper's 56.
* The castles' colours are line 9570: red, green and blue from 0 to 7, for the walls and then
  the floor.
