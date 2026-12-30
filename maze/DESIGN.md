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
* A magpie likes gold too. She comes after 12 seconds, takes up to five coins, and flies away with them; 16 seconds later she may be
  back. Touch her and you get 100 points for each coin she has, or 100 for giving her a fright. She does no harm. She leaves you the last 20 coins.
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

* `CINDER.BAS`: the game. `RUN "CINDER"`, with the two pictures in the same folder. It needs
  D32BASIC 2.1, and line 10 says so to an older one.
* [art/sprites.txt](art/sprites.txt): the sprites, as letters.
* [make/art.py](make/art.py): makes `CINDER.SL2`, the sprites and tiles, and
  `CINTITLE.SL2`, the title. It needs Python's Pillow.
* [make/check.py](make/check.py): proves that every coin and pepper can be reached, and
  looks for other mistakes in the castles.
* [test/run.py](test/run.py): plays the game by itself in jnext.

Art, words, tunes and sounds were all made for this game.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing
beside you.

| Lines | Part |
|---|---|
| 50 to 60 | start |
| 100 to 230 | the main loop |
| 600 to 710 | a life lost, a castle emptied |
| 950 to 988 | effects and music |
| 1200 to 1290 | stick and keys |
| 1400 to 1450 | is a knight touching you? |
| 1500 to 1840 | you, in the middle of a cell: corners, coins, peppers |
| 2000 to 2380 | a knight, in the middle of a cell: which way now? |
| 2600 to 2660 | you touch a knight |
| 2700 to 2820 | the magpie, when she has something to decide, and when you catch her |
| 3000 to 3950 | jobs that take turns |
| 4500 to 4620 | score and lives |
| 5000 to 5830 | a new game, building a castle, everyone to their places |
| 6000 to 6420 | being caught, an empty castle, the tune before one |
| 7000 to 7200 | title and instructions |
| 8000 to 8940 | loading, and the best score |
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

## Four knights from one set of pictures

The Next has room for 64 sprite pictures, and four knights with six each would take 24. But they differ only in
colour and in what they wear on their heads. So there is one knight, pictures 16 to 21, and four crests,
22 to 29, one from the side and one for front and back.

**The colours.** A sprite can move its picture's colours on by whole blocks of 16. That is the last number in

    ZXSPRITE I,A(I)+(L AND 8)/8,M(I),KB(I)

in line 3210. The knight is drawn in colours from block 4: his tunic is colour 67, and his steel 70 and 71. Rush shows him as he is. Vesper
has 2 in `KB()`, so her 67 becomes 67+32, which is 99. Basil has 4 and Plod 6. Line 8296 gives all four blocks their colours at the start: pink in 99, blue in
131, yellow in 163, and the same steel for everyone, as that has moved on too. The blocks aren't next to each other because the title picture uses many of
the colours between them.

`ZXPALETTE Z+2,CHR$(C)+CHR$(R)` sets two colours in one go, the first `Z+2`. Each character is one colour.

**The crests** are sprites 5 to 8, each at the same place as its knight in 1 to 4 (lines 160 and 165). That is four more sprites to move in every frame, which takes
about a fiftieth of it. A crest has the upper four rows of its picture and a knight the lower twelve, so they never cover each other.
A frightened knight and an empty suit have no crest: `CR()` is then 15, a picture with nothing in it.

**What didn't change.** The frightened look has pictures of its own, 13 and 14, as a shape is easier to see than a colour. When the pepper wears off
they all blink at once with one `ZXPALETTE 38`. Another block for each knight would take four `ZXSPRITE`s for the same.

A fifth knight costs two pictures for the crest and a line of colours in `DATA`.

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

## The magpie

She breaks all the rules the knights live by: she flies over the walls, and in a straight line at any slant. That makes her simpler, not harder, as there are no
corners and no ways out to look up.

**A flight is three sums a frame.** To get from where she is to a coin, line 2770 takes the distance across and down, and chooses how many frames
it should take, `C5`. Then `U5` and `V5` are the distance divided by the frames. Line 155 adds them to her place in every frame
and counts `C5` down, and when it is 0 she is there. Squares and square roots aren't needed: across plus down, divided by 2.5, is near enough for a bird.

**She is always in one of five states,** `M5`: 0 away, 1 flying to a coin, 2 sitting, 3 flying home, 4 caught and flying home. Each lasts `C5` frames,
and then line 2710 goes to the part for that state, which chooses the next. Sitting is a flight that goes nowhere for 40 frames. Most things in most games can be written like this.

**She finds a coin by looking about.** Going through the whole map would take several frames. So line 2750 looks at 8 cells chosen by chance, 4 of them near her,
and if none has a coin she looks again 4 frames later. Nobody can tell that she is guessing: she seems to be making up her mind.

**She must play by the book-keeping.** `DN` is how many coins are left, and a castle is empty when it is 0. So she takes one from it for each coin, and goes through line 1730,
which looks if it is time for the treasure, just as you do. She also asks the map again when she lands, as you may have been there first.

Her two flying pictures have a twin each with a coin in her beak, 30 to 33, and she sits and pecks in 34 and 35.
The pictures saved by the knights made room for them.

## The tunnels

Each end is under a tower, which is a sprite drawn in front. When you are hidden by one,
line 1610 moves you 312 points across, under the other.

When the knights change their minds they turn round, but one who is just coming out from under a tower must not: he would go back over the edge
of the map. Line 2040 lets him wait until the next cell. That mistake was in the game for a while, and showed only when a test happened to
hit the one frame in thousands.

## Music and effects

`ZXPLAY` starts a sound and carries on, and it has three voices. The music has two and the effects the
third, so a coin never makes a hole in the tune.

**The chase tune gets faster.** A tune that is playing can't be made quicker, and can't be stopped and picked up
again later. So it isn't one tune but four phrases of 16 notes, in `G$()` with their bass in `H$()`. Line 988
starts one, and works out from its length when the next is due, `TN`. All that line 210 has to do in each frame is
look at that number. The notes have no length of their own: the strings say `L=LN;`, and line 986 sets `LN` for each
phrase. When half the coins are gone the next phrase is quicker, and for the last 50 quicker still. The change
always comes at the end of a phrase, which is where a band would do it.

A pepper brings its own short tune, which repeats by itself (`R`). When it wears off, the
chase goes on with the phrase that was due.

**Effects have a rank.** They are numbered by how much they matter: coin, pepper, treasure, life, knight caught,
you caught. Line 960 plays one if it matters as much as the last, or if that has ended. Coins come so quickly that
each just replaces the one before (line 1720). An empty suit clatters only when nothing else is playing.

**Coins don't change the tune.** `T`, the tempo, belongs to all the voices, but the lengths of a tune's notes are
worked out when it starts. So an effect can use its own, as long as every string starts by setting everything it needs.

**A sound waits for a frame with time left.** Eating a coin is already the busiest thing in the loop, so line 1720
only writes down which sound it wants, in `SN`. Line 200 starts it, or leaves it for the next frame.

## A best score, whatever the card does

An SD card can be full or protected. An error with a file usually stops a program. After `ZXERROR ON` it only gives up that one statement, and
`ZXERROR(0)` says what happened, once: 0 is nothing, 148 a full card and 152 a protected one. Line 8910 asks before it starts, to forget any older error, then saves the score and asks again.
It also looks with `LOF` how long the file is, because a full card may say that all is well when nothing was written. If something is wrong, `SJ$` says so, line 630 shows it at the bottom of
the screen, and the game goes on. The best score then lasts until you switch off.

Reading it, line 8810, has the same care: no file, or one that is too short, is a best score of 0.

## How fast it is

In the jnext 1.5.46 emulator with D32BASIC 2.1, playing each castle to the last coin by itself. A picture is
late when its work took more than a fiftieth of a second.

| Castle | Frames to empty it | Late, core before 3.03 | Late, core 3.03 |
|---|---|---|---|
| 1 | 2700 | 6 | 5 |
| 2 | 2960 | 7 | 5 |
| 3 | 2664 | 8 | 5 |
| 4 | 2603 | 8 | 6 |

That is at most 0.3%. Without the magpie it was 4 or 5 in each castle, at both speeds. The knights' crests made no difference. Before D32BASIC 2.1 it was up to 1.2% and 0.3%.

A late picture stays for two fiftieths, so that is over 49 a second.

Ian has played it on a KS3, and it runs well there. Late pictures have not been counted on one.

## Things to change

* The chase tune is lines 9582 to 9588, a phrase a line: tune, bass, and a third voice that only the title uses.
  A phrase is 16 notes, or 8 of the bass.
* How hard a castle is: lines 5672 to 5682.
* How long a push is remembered: the 12 in line 1260, in fiftieths of a second.
* What each knight goes for: lines 3030 and 3420 to 3440. Try 0 for Vesper's 56.
* When the magpie comes: the 600 in line 5760 and the 800 in line 2790, in fiftieths of a second. How long she sits: the 40 in line 2725.
* The knights' own colours are line 9672, dark and light.
* The castles' colours are line 9570: red, green and blue from 0 to 7, for the walls and then
  the floor.
