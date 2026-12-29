# Quiver: design

An arrows puzzle, in the manner of the ones on phones, with its own name, art and
levels. `RUN "QUIVER"`.

It runs on D32BASIC 2.0. The music, and the better effects, need a newer one, with `ZXPLAY`; on 2.0 it has the simple
sounds it always had. The program finds out by itself.

## Rules

* The board is full of arrows. Choose one, and it flies off the way it points.
* If another arrow is in its way, it bumps into it and comes back, and you lose one
  of your three hearts. With none left, you start the level again.
* A long arrow follows its own head out, round all its bends.
* Clear the board to win. The hearts you have left are your stars, but only two at
  most if you asked for a hint.
* There are 60 levels. Three more than you have finished are open, so one hard level
  doesn't stop you. Your best stars are kept on the SD card in `QUIVER.SAV`; delete
  it to start afresh.

## Controls

| | Mouse | Joystick | Keys |
|---|---|---|---|
| Move | point | stick, a cell at a time | arrows or QAOP |
| Choose | left button | fire | space or ENTER |
| Hint, again, levels | click them | go right to them | H, R, M |
| The tune on or off, all sound on or off | | | T, S |

You can choose the next arrow while others are still flying, up to eight at once.

## Files

| On the SD card | |
|---|---|
| `QUIVER.BAS` | the program |
| `QUIVER.LEV` | the levels, as text |
| `QUIVART.SL2` | the arrows in pieces, and the sprites |
| `QUIVBRD.SL2` | the empty board |
| `QUIVTTL.SL2` | the title picture |

| To make them | |
|---|---|
| `make/levels.py`, `make/shapes.txt` | makes the levels and proves they can be cleared |
| `make/art.py` | draws the three pictures |
| `test/run.py`, `test/autoplay.txt` | plays every level in the emulator |
| `test/inputs.py` | plays level 1 by mouse, by joystick and by keys |

## The parts of the program

| Lines | |
|---|---|
| 10-130 | start, then the whole game in five lines |
| 200-300 | the main loop |
| 600-650 | the letter keys |
| 1000-1140 | what the button was pressed on |
| 1200-1250 | is an arrow's way clear? |
| 1300-1440 | let it fly |
| 1500-1630 | bump |
| 1700-1790 | hint |
| 2000-2200 | move everything that is flying |
| 2500-2910 | level won, level lost, and their message box |
| 3000-3280 | read a level and draw it |
| 3500-3730 | the panel: buttons, arrows left, hearts |
| 4000-4160 | choose a level |
| 5000-5205 | arrays and tables |
| 5208-5230 | effects for D32BASIC 2.0 |
| 5300-5470 | effects and tunes for `ZXPLAY` |
| 5500-5610 | title and loading |
| 6000-6220 | shared: [grid](../shared/README.md#gridbas-lines-6000-to-6220) |
| 7000-7420 | shared: [pointer](../shared/README.md#pointerbas-lines-7000-to-7420) |
| 8000-8110 | shared: [save](../shared/README.md#savebas-lines-8000-to-8110) |
| 8200-8686 | shared: [sound](../shared/README.md#soundbas-lines-8200-to-8686), and the wait for the next frame |

The main variables:

| | |
|---|---|
| `L`, `NL` | the level, and how many there are |
| `HE`, `HU` | hearts, and 1 if a hint was used |
| `LE`, `NF` | arrows left on the board, and arrows in flight |
| `AN(c)`, `DR(c)`, `CF(c)` | for each cell: its arrow's number, the way it leads, the way the arrow comes in |
| `HC(n)`, `HD(n)`, `TC(n)`, `LN(n)`, `AL(n)` | for each arrow: its head's cell and direction, its tail's cell, its length, and 1 while it is on the board |
| `FA(f)` and the other arrays of 8 | for each flight: its arrow, or 0, and where its two ends are |

# How it works

For someone who knows a little BASIC and hasn't written a game.

## The board is a list of numbers

The computer doesn't look at the picture to find out what is where. It keeps a map, an
array called `AN`, with one number for each cell: 0 for empty, or the number of the
arrow that is there.

The map is really one long row. It is 20 cells wide, so the cell at `X,Y` is number
`Y*20+X`. The cell on the right is 1 more, and the one below is 20 more. So each
direction is just a number to add: -20 up, 1 right, 20 down, -1 left.

## Is the way clear?

That makes the most important question in the game very short:

    1230 C=C+D:W=W+1:Q=AN(C):IF Q=0 THEN 1230

Start at the arrow's head, and keep adding its direction for as long as the cells are
empty. What stops us? Either another arrow, so `Q` is its number, or the edge. All
round the board the map has cells with -1 in them, so that the loop always stops and
never has to ask if it has gone too far.

## A long arrow only moves at its ends

A long arrow slides out like a snake, and might be 20 cells long. Drawing all of it
again at every step would be slow. But look at a snake moving: its middle always
looks the same. Only two things change. There is a bit more behind the head, and a
bit less at the tail.

So that is all the program does (lines 2000 to 2200). The head is a sprite, which the
Next draws over the picture. Each time round, the sprite moves on 8 points. Every
second time, a straight piece of body is put down behind it. At the other end, half a
cell of the tail is wiped away, following the arrow's old path round its bends. An
arrow of 20 cells costs no more than one of two.

## Wiping something away

To wipe out a bit of arrow you need to know what was behind it: the board, the frame, a
button, or some words. So there are two pictures. Screen 1 is the one you see. Screen 2
is just the same, but without any arrows. To wipe out a cell, copy it from screen 2.
When the number of arrows left changes, the program prints it on screen 2 and copies it
to screen 1, so that arrows can fly over it and it will still come back.

## Doing several things at once

The main loop (lines 220 to 290) goes round up to 50 times a second. Each time it does a
little of everything: look at the mouse and keys, move each flying arrow one step. Nothing waits for anything else to finish, so you can choose an arrow while
three others are still on their way. The bump is the exception. Everything stops
for it on purpose.

## Music under the arrows

`ZXPLAY` starts a sound and carries straight on, and it has three voices. The tune has voices 1 and 2,
and the effects have voice 3, so an arrow never makes a hole in the tune.

A tune is built like a song, from phrases of 4 bars. `Q$(1)` and `Q$(2)` are the first part, `Q$(3)` and `Q$(4)` the same changed a
little, and `Q$(5)` and `Q$(6)` something else. `X` in a string plays another string, so line 5440 only has to say which comes when. `R` at the end
means round and round. The second voice does the same with its own phrases, the chords. Each voice repeats by itself, so
the two must be exactly as long as each other: `python3 tools/tunes.py` plays them to the end and says.

There are two tunes. The title and the page of levels have a jig, and it goes on from one to the other. The levels' own
is slow and quiet, as you may be thinking for a long time.

While the SD card is read, everything else stands still, the tune too, and the note that is playing hangs until it's done. So the
game doesn't read the card between levels. It reads all 60 at the start, while the title shows (line 5524), into a string for each,
`L$`. That takes under two seconds, because the file is opened once and read straight through. Then a level is there
at once, and the tune never stops for it. Your stars still have to be written when you win. The tune fades out first.

Effects are numbered by how much they matter, from an arrow being drawn (1) to the last star (11). A new one
doesn't cut off one with a higher number.

D32BASIC 2.0 has only `PLAY`, which always waits until its note has ended. There, a sound is a row of very short notes,
and each time round the loop plays one of them. A note lasts one frame, which is
the time the loop would have waited anyway.

Not waiting pays. With three or four arrows always in flight, level 40 takes 350 frames with `ZXPLAY`, music and all, and 387
with `PLAY`. On core 3.03 it is 272 and 311.

## Every level can be cleared

The levels are made backwards. Start with an empty board. Put down an arrow with nothing
between its head and the edge. Put down another in the same way, and another. The last one
put down can certainly fly off, because its way was clear when it was put there. Then so
can the one before it, and so on to the first.

Can you go wrong by taking them in another order? No, and it is worth thinking about why.
Taking an arrow away only ever makes room. It never blocks anything. So an arrow that can
fly now will still be able to fly later, and you can't get stuck. Hearts are the
only way to lose.

It also makes checking easy. `make/levels.py` reads the finished file, takes off any arrow
that can go, and does it again until none are left. If a level could not be cleared, it
would say so.

## What makes a level hard

A level where any arrow will do is no puzzle. The first 20 levels teach the game, and
the ones after that get steadily harder. `make/levels.py` makes a board backwards, as above.
Then, over and over, it takes out two or three arrows that touch, fills the space
another way, and keeps the change if the level can still be cleared and is harder. What
it likes is:

* few arrows that can go at any one time, so that a guess usually costs a heart. In the
  last levels there is mostly just one;
* long arrows with plenty of bends, that go round others;
* arrows that many others are waiting for;
* few arrows of the same colour side by side, so that you can see which is which.

It prints these numbers for each level: `bends` is the average for an arrow, `wrapped`
how many arrows have another one round at least three of their sides, `waiting` the most
arrows any one is in the way of, `gone-in` how many turns it takes if everything that can
go does, `free` how many can go at the start, and `luck` how often a guess would be right.

## Make your own levels

`QUIVER.LEV` is a text file. Each level is a line with its name, then 14 lines of 14
letters, spaces and dots included:

    ....RRD.......
    ....U.v.......

`^ > v <` is an arrow's head. `U R D L` is a piece of body, and says which way to go
for the next piece towards the head. A dot is empty. So this arrow starts at `U`, goes
up, then right twice, then down to its head, which points down. A head must point the
way the last piece led. `python3 arrows/make/levels.py` finds
mistakes, and says if your level can be cleared. Keep every line to 14 characters
and every level to 15 lines, because the program finds things by counting.
If you add levels, change `NL` in line 5180. The save file must then be longer, so the
stars start again.
