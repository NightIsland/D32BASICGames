# Brock: design

A digging game with a level editor. You are Brock, a badger, and the lamp at home burns
amber. Dig for it under four parts of the hill, mind the boulders, and be out of the door
before your own lamp goes out. It owes much to Boulder Dash, Dig Dug and Mr Do!, but the name, rules,
levels and art are its own. `RUN "BROCK"`.

**It needs D32BASIC 2.1.** On an older one it says so and ends.

## Rules

* Brock digs through earth, and climbs anywhere. He pushes a boulder, a puffball or loose amber
  sideways if there is a tunnel behind it. The first push takes a moment, then it rolls along.
* **Boulders, amber and puffballs fall** when there is nothing under them, and roll off
  each other if the side is clear. Something at rest on Brock's head is safe. Something that
  has started to fall is not.
* **A puffball bursts** when it lands or is hit. It clears the nine cells round it of earth, roots,
  boulders, creatures and badgers. Amber, stone and the door stay. It sets off other puffballs.
* **Roots** can't be dug, and **stone** can't be moved by anything.
* **A beetle** keeps the wall on its left, so you can work out where it will go. Squash
  one and it turns into amber.
* **A weasel** follows Brock's scent along the tunnels, at half his speed. Touch either, and you are caught.
* Take the amber the level asks for and the door opens.

| | Points |
|---|---|
| Amber | 10, or 20 once the door is open |
| A beetle squashed | 50, and the amber it leaves |
| A weasel squashed | 100 |
| Each second left in the lamp | 2 |

There are 20 levels: 1 to 5 are about earth and boulders, 6 to 10 bring the creatures, 11 to 15 puffballs,
roots and stone, and 16 to 20 have it all. You can go three further than you have finished.
Each level's best score is kept in `BROCK.SAV`; delete it to start afresh. If the card is full or protected, the
box at the door says NOT SAVED! and the strip at the bottom says why. The game goes on, and knows the score until you switch off.

## Controls

| | Joystick | Keys |
|---|---|---|
| Move, dig, push | stick | arrows or QAOP |
| Reach out and dig or take, but stay put | hold fire | hold space |
| Start the level again, leave it, hold | | R, M, H |
| Music on or off | | S |

The mouse works in the menu and the editor. On the title and in the menu, H tells you how to play and E goes to the
level editor. How to play comes by itself until you have a score, and a level that brings something new says what it does
until you have finished it once.

## The level editor

Press E on the title or in the menu for a new level. To change one you have made, choose its number under YOUR OWN LEVELS, then EDIT.

* Point at a cell and press to draw. Hold and move to draw a line. The right mouse button draws
  tunnel.
* The row at the top has what to draw with, and the buttons. Each has a key too, shown at the bottom when
  you point at it.

| Key | |
|---|---|
| 0 to 7 | tunnel, earth, amber, boulder, puffball, root, stone, door |
| 8, 9, W | Brock, beetle, weasel. There is only one Brock and one door: drawing another moves it |
| N, L | how much amber is needed, up to 99, and how long the lamp lasts |
| E, C | the level's name, and which part of the hill its colours come from |
| T | try it at once. Afterwards M goes back to drawing |
| V | save it on the SD card |
| K, X | clear it, and leave. Press twice if it would lose something |

If the card has no room, or can't be written to, V says THE CARD IS FULL: NOT SAVED. The level is still there to go on
with or to play, until you leave the editor. If the card was only protected, V works as soon as it isn't.

**To share a level**, copy its file from the card. Levels are text: `BROCK1.TXT` for place 1, to `BROCK10.TXT`.
To play a friend's, give it the name of a free place. You can write one in any text editor too:

    BROCK LEVEL
    The Larder
    NEED 008 LAMP 120 HILL 1 BEST 0000
    ::::::::::::::::::
    :@::O::::*::::::::

and so on, 13 rows of 18 letters:

| | | | | | |
|---|---|---|---|---|---|
| `.` | tunnel | `*` | amber | `#` | stone |
| `:` | earth | `O` | boulder | `D` | door |
| `@` | Brock | `P` | puffball | `B` | beetle |
| | | `=` | root | `W` | weasel |

Keep the line with `NEED` in just that form, with three figures, three, one and four. `BEST` is the best
score on it, and a file without all of that line can't keep one. Short or missing rows are filled with earth.

## Files

| On the SD card | |
|---|---|
| `BROCK.BAS` | the program |
| `BROCK.LEV` | the 20 levels, as text |
| `BROCK.PAL` | the colours of the four parts of the hill, of the things in them, and of the creatures in parts 2 to 4 |
| `BROCKTTL.SL2`, `BROCKBG.SL2`, `BROCKART.SL2` | the title, a screen full of earth, and all the rest |
| `BROCK1.WAV` to `BROCK3.WAV` | a thud, a burst and a grunt |

| To make them | |
|---|---|
| `make/art.py`, `make/sprites.txt` | the pictures. The small ones are drawn in letters in `sprites.txt` |
| `make/sounds.py` | the samples, worked out from noise and falling tones |
| `make/levels.txt`, `make/levels.py` | the levels, and what makes `BROCK.LEV` from them |
| `make/solve.cpp`, `make/ways.txt` | finds a way through each level, and the ways it found |
| `test/run.py` | the [tests](#testing) |

## The parts of the program

| Lines | |
|---|---|
| 10-90 | what the numbers in the map mean |
| 100-270 | the main loop: one step of the game |
| 500-596 | show a picture, read the stick and keys |
| 600-840 | lost, won, and leaving a level |
| 850-890 | [keep a best score](#a-full-card) |
| 900-980 | all sound |
| 1000-1190 | Brock's step |
| 1200-1270 | dig a cell, take amber |
| 1300-1330 | draw one cell |
| 1400-1460 | what might fall now that a cell is empty |
| 1500-1880 | falling, rolling, bursting |
| 1900-1930 | a creature is squashed |
| 2000-2160 | beetles and weasels |
| 2500-2870 | small jobs: lamp, score, sparks, keys, words |
| 2900-2990 | the box for messages, wait for fire |
| 3000-3690 | read a level, set it out, and keep a copy for another try |
| 3700-3730 | what is new in this level |
| 3900-3960 | [the colours](#one-picture-many-colours) of a part of the hill |
| 4000-4510 | the menu |
| 4600-4980 | how to play |
| 5000-5760 | your own levels: menu, read, [write](#a-full-card) |
| 6000-6930 | the editor |
| 7000-7420 | shared: [pointer](../shared/README.md#pointerbas-lines-7000-to-7420) |
| 8000-8150 | shared: [save](../shared/README.md#savebas-lines-8000-to-8150) |
| 9000-9600 | set-up. It looks for your own levels (9350) while it shows the title |

The main variables:

| | |
|---|---|
| `M(c)` | the map: what is in cell c. The cell to the right is c+1, the one below c+20 |
| `K(c)` | which sides of cell c have earth, for the edges of its picture |
| `CB`, `AM`, `ND`, `LT` | Brock's cell, amber he has, amber needed, seconds left in the lamp |
| `N1`, `CM()`, `XM()`, `YM()`, `UM()`, `VM()` | how many things are moving, and for each its cell, where it is on the screen and how far it goes in a frame |
| `WQ()`, `DQ()`, `BQ()` | lists of cells: to look at, to draw, and of puffballs to burst |
| `NE`, `EC()`, `ED()` | creatures: how many, their cells, which way they face |
| `SN(c)` | the step when Brock was last in cell c: his scent |
| `BK` | how many blocks of 16 the creatures' colours are moved on in this part of the hill |
| `BP` | where in the file of one of your own levels its best score is |
| `SJ$` | what went wrong with the card, or nothing |
| `DE`, `WI` | not 0 when Brock is lost, or through the door |

# How it works

For someone who knows a little BASIC and hasn't written a game.

## Steps, and pictures between them

Nothing in the game is ever half in a cell. In each step, eight frames of a fiftieth of a second,
Brock goes from one cell to the next, and so does everything that falls. The rules need only whole cells, which keeps
them short: is the cell below empty? Then go there.

To make it look smooth, each thing is a sprite that slides from its old cell to its new one. A cell is
16 points, so that is 2 points a frame:

    520 ... X=PX+PU*O

`PX` is where he was, `PU` is 2, 0 or -2, and `O` is how many frames of the step have gone.
It takes the time from `TIMER`, so if a picture is late the next is still in the right place.

A cell where nothing moves isn't a sprite. It is drawn in the picture and costs nothing until it changes.

## Many falling rocks

This was the first thing to settle. The plain way is to look at every cell of the map in each step, to see
if something there can fall. In frames, measured in jnext on D32BASIC 2.1:

| | Core before 3.03 | Core 3.03 |
|---|---|---|
| look at all 234 cells | 2.55 | 2.05 |
| look at the five round one empty cell | 0.05 | 0.04 |

A step has eight frames, and that would take up to a third of them when nothing happens at all. (Before 2.1 it was over half.)

But a boulder that lies still goes on lying still until something near it changes. So nothing
is looked at until a cell becomes empty. Only five things could start to move then: the one above,
the two beside that, which could roll in, and the two at the sides. Those cells go on a list (line 1400), and the next
step looks at the list and nothing else. If one of them falls, it leaves an empty cell too, and so an avalanche works itself out.

If you make a game where things rest on each other, this is the idea to take from it.

## One screen, not a scrolling cave

A cave that scrolls would have to be drawn anew at its edges: before 2.1 a column of tiles took 0.9 of a frame, and the whole
picture copied across 1.4 on the older core. That is possible, but one screen lets you see the
whole puzzle, and lets the editor show all of a level. 18 by 13 cells turned out to be plenty.

## Think while it moves

Working out where 20 boulders go takes longer than a frame. If the game stopped to think, everything
would jerk at each step. So while the pictures of this step are shown, the program works out the next one, and
breaks off for a picture whenever it is time for one:

    1510 FOR J=...: IF TIMER>=TF THEN GOSUB 500

It has eight frames to do it in. The lists have two halves for this: the half that is being shown, and
the half being written for the next step. At the start of a step, `SWAP` changes them over (lines 110 and 150).
With very many things moving, there are fewer pictures and not a slower game (line 170).

## A moving thing has two numbers

A boulder at rest is 3 in the map, and one on the move is 13. Without that, a thing above a falling
boulder would think it had something solid under it, or two things would fall into one cell. With it, the
rule for "what is under me is itself moving" is: wait and see (line 1720).

As soon as something is given its next cell, the map says so. So the order in which the list is read can never
put two things in one place.

## Trying again at once

You lose often in a game like this, so the next try mustn't keep you waiting. Setting out a level means turning 234 letters into
numbers and drawing every cell that isn't earth, and that takes over a second. So when it has been done once, the program
keeps a copy: the map in `MC()` and `KC()`, the things that may fall in `WC()`, the creatures in `EK()`, and the picture on screen 4
(line 3600). Another try copies all that back (line 3650).

| Frames until you can move | Core before 3.03 | Core 3.03 |
|---|---|---|
| set out from the letters | 89 to 100 | 70 to 79 |
| again, after losing | 5 to 6 | 4 |
| again, by R | 20 to 21 | 14 to 16 |

After losing it is quickest because the map is put back while you read the box. By R there is no box to hide behind,
but the picture is there at once. A new level, and TRY IT in the editor, always go through line 3200, which makes a new copy.

## Beetles and weasels

The beetle has the oldest trick for a maze: keep a hand on the wall. Turn left if you can, else go straight on, else turn
right (lines 2030-2060). It looks clever, goes round rooms by itself, and you can plan for it.

The weasel smells. Each time Brock enters a cell, the number of the step is written in `SN()` for that cell. The weasel
looks at the four cells round it and goes to the one with the highest number, which is the way Brock went. So
it needs no search of the maze, only four array reads.

## One picture, many colours

There is one weasel in `sprites.txt`, in two steps of its walk, and one beetle. But in the clay the weasel is pink, in the blue cave scarlet
and at the bottom of the hill cream, and the beetle is green, pale blue and dark blue.

![Clay, the blue cave, and the bottom of the hill twice](make/creatures.png)

A picture is only numbers. Where the weasel is brown it has a 57, and `ZXPALETTE` says what colour 57 is. The last number
in this statement moves all of that on by blocks of 16 while the sprite is drawn:

    3540 ... ZXSPRITE 60+NE,(UX(C),UY(C)),EP(NE),FE(NE),BK

With `BK=4`, 57 becomes 57+4*16=121, and 121 is pink. The creatures use the colours 54 to 64, so each of the three new sets is eleven
colours: 118 to 128, 134 to 144 and 150 to 160 (line 9400). `BK` is set along with the colours of the earth, in line 3910.

* **It costs nothing in play.** A sprite keeps `BK` until it is given another, so only the line that puts a creature in the level says it.
  Line 570, which moves them many times a second, didn't change.
* **It saves pictures.** The Next has room for 64. Three more colours of four pictures would have been twelve more.
* **Why not change 54 to 64 themselves,** as is done with the earth? That would do here. But with blocks, creatures of different
  colours can be in one level: give each its own `BK`. Try `BK+(NE AND 1)` in line 3540, in the clay or the cave.
* **Weasels are warm colours and beetles cold ones** in every part, so you still know which is which when you come to a new one.
* `ZXCOPY` doesn't have such a number. The editor and HOW TO PLAY draw creatures with it, so the sheet has a pair in the colours of each
  part, made by `art.py`, and line 3910 copies the right pair to the place that is drawn from.

## A full card

Your own level is the one thing here that can't be had again, so the program is careful with it. Without `ZXERROR`, a full card would
stop the game with an error, and the level would be gone. After `ZXERROR ON` only the statement with the error is given up,
and `ZXERROR(0)` tells you which error it was. Lines 5700 to 5760 write a level:

1. `OPEN`, and ask at once. If the card is protected, stop there: `PRINT #-1` to a file that isn't open is a mistake in the
   program, and `ZXERROR` doesn't help with those.
2. `PRINT #-1` the lines, and count the letters in `V`.
3. `CLOSE`, and ask again. Only now does it really go to the card: up to then D32BASIC collects it, 512 letters at a time.
4. Look at the file: is it `V` long? The emulator with a full card sometimes said that all was well when nothing had been written.
5. If not, `KILL` the piece, or it would look like a level next time. The level is still in `L$()` and on the screen, and the
   editor says NOT SAVED and asks twice before you leave.

A new best score on one of your own levels used to write the whole file again. Now line 885 writes only the four digits, in their place in
the file. If that goes wrong the level is still whole, and it works on a full card, as the file doesn't grow.

![A best score and a level on a full card, and scores and a level that can't be read](make/bad-card.png)

Reading (line 5500) uses `ZXERROR` too. Error 160 is no such file, and 154 the end of the file, which only means that
the rest is earth. If `BROCK.SAV` is there but can't be read, the title says so and nothing is written over it.

## The edges of the tunnels

A tunnel has a ragged edge where it meets earth. Its four sides can each have earth or not, so there
are 16 pictures. Give the sides the numbers 1, 2, 4 and 8, add up those with earth, and the sum is
the number of the picture. `K()` keeps that sum, and digging a cell takes one number from each of its four neighbours (line 1200).

## Knowing that a level can be finished

`make/solve.cpp` has the same rules, written again in C++, and tries thousands of ways through a level at a time,
keeping the most promising at each step. Because nothing in the rules is left to chance, the moves it finds
work in the real game too, and the tests play all 20 in the emulator. The lamp of each level was set from the length of that way,
with plenty to spare.

It also has a careless player, who runs for the nearest amber. That one finishes level 1 always and level 17 never, which helped
to put the levels in order. How hard they are for people is for people to say.

## Speed

| In frames, on D32BASIC 2.1 | Core before 3.03 | Core 3.03 |
|---|---|---|
| a 16x16 `ZXCOPY`, solid or see-through | 0.05 | 0.02 |
| a sprite, with plain variables | 0.013 | 0.01 |
| the same, with colours moved on | 0.013 | 0.01 |
| a sprite, from arrays | 0.021 | 0.017 |
| a sprite, from arrays with sums | 0.039 | 0.032 |
| read one number from an array | 0.005 | 0.004 |

On 2.0 a sprite took two to three times as long. `TIMER` paces the steps, so the game is no faster for it, but fewer steps are late. In play, each of
the 20 levels keeps to eight frames a step but for one or two, when much moves at once: the longest takes 14 frames on an older core
and 12 on 3.03. A level of your own can ask for more than that. In the worst of the test maps, full of
things that fall in the same moment, 8 steps are late, and the longest takes 35 frames on an older core and 28 on 3.03. It stays right, only slow.
No more than 48 things move at once; the rest wait their turn.

With quicker sprites, could there be more pictures when many things move? Line 170 decides that, with `FS` from line 9212. Tried: with .06 in
place of .25 and .17, the 20 levels were no different, and on the worst map the longest step grew from 36 to 127 frames on an older core and from 30
to 59 on 3.03. So it stayed as it was.

# Testing

    python3 digger/make/levels.py                # makes the levels again, and build/solve
    python3 digger/test/run.py                   # everything: about 8 minutes
    python3 digger/test/run.py --only WAY7 --core new

| | |
|---|---|
| `WAY1` to `WAY20` | each level is played to its door, and has to take just the steps and make just the points that `solve.cpp` says |
| `RETRY3`, `8`, `12`, `17` | begin again by R, then after losing, then play to the door. Map, lists, creatures and picture have to be the same at each start |
| `RULES1` to `RULES8` | maps full of everything at random, and random moves. The whole map has to be the same in the game and in `solve.cpp` every tenth step |
| `EDIT`, `MOUSE` | draw a level, try it, save it, leave, and play it from the card. The file has to say what was drawn |
| `FRIEND` | levels typed on another machine. After a new best, only its four digits may have changed in the file |
| `WHOLE` | title, how to play, a level lost, and out again |
| `TITLE` | the title stays while it waits for fire, and the editor when the card can't be written |
| `FULL`, `NOWRITE` | a [full card](#a-full-card), and a protected one: a best score and a new level can't be saved. It has to say so and play on, the level still there. `FULL` needs root |
| `NOREAD` | scores and a level that can't be read |
| `OLD` | on D32BASIC 2.0 it says that it is too old. It needs `D32_OLD=` and the path of a 2.0 test build |

Each runs at the speed of both cores. What an emulator can't tell is how it sounds, how the stick feels, and if it is too hard.
