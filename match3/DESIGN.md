# Trinket: design

A match-3 puzzle with its own name, art and levels: you are sorting a dragon's hoard.
`RUN "TRINKET"`.

It needs D32BASIC 2.1, and says so if it finds an older one.

## Rules

* Swap two neighbours to make a row of three or more of a kind, across or down. They
  vanish, the ones above fall, and new ones drop in. A swap that makes nothing goes back.
* If the fall makes more rows, they go too. Each trinket is worth 10 points, times 2 for
  the second lot in a chain, times 3 for the third, and so on.
* Some rows leave a special trinket behind:

| Row | Leaves | Which, when it is cleared |
|---|---|---|
| four | a blazing trinket | takes the eight round it as well |
| two rows that cross | a crossed trinket | takes its whole row and column |
| five | the dragon's eye | takes every trinket of one kind. Swap it with a neighbour to say which. Two eyes take the lot |

* A level asks you to lift all its gold plates, by clearing trinkets that are on them,
  or to reach a score, or both, in a number of moves. A thick plate has to be lifted twice.
* You get one star for winning, two if a tenth of your moves are left, and three
  if a quarter are, but only two at most if you asked for a hint.
* There are 40 levels. Three more than you have finished are open. Five of the first
  ones each explain something.
* The endless game has no goal and no limit. It starts with five kinds of trinket, and has six
  from 5,000 points and seven from 20,000.
* If there is no move left, the board shuffles itself.
* Stars and the endless game's best score are kept on the SD card in `TRINKET.SAV`; delete it to
  start afresh. A new best is written every 1,000 points or so, and when you start again or leave. If the card is full or protected,
  the game says so and plays on.

## Controls

| | Mouse | Joystick | Keys |
|---|---|---|---|
| Move | point | stick, a cell at a time | arrows or QAOP |
| Swap | click one, then its neighbour, or drag | fire, then push towards the neighbour | space or ENTER, then a direction |
| Hint, again, levels | click them | go right to them | H, R, M |
| The tune on or off, all sound on or off | | | T, S |

## Files

| On the SD card | |
|---|---|
| `TRINKET.BAS` | the program |
| `TRINKET.LEV` | the levels, as text |
| `TRINKART.SL2` | the trinkets, the sprites, the big numbers and the tiles |
| `TRINKBRD.SL2` | the frame, with a see-through hole for the board |
| `TRINKTTL.SL2` | the title picture |

| To make them | |
|---|---|
| `make/levels.py` | has the levels' plates and goals, and works out the moves |
| `make/art.py` | draws the three pictures |
| `test/run.py`, `test/autoplay.txt` | plays every level in the emulator |
| `test/rules.py`, `test/rules.txt` | tries each rule on a board set up for it |
| `test/best.txt` | shows when the endless game's best score is kept: `tools/play.py match3 --type` it |
| `test/inputs.py` | plays by mouse, by dragging, by joystick and by keys |
| `test/tear.py` | looks at every picture of a level for columns that are cut |

## The parts of the program

| Lines | |
|---|---|
| 10-130 | start, then the whole game in five lines |
| 200-300 | the main loop |
| 600-650 | the letter keys |
| 1000-1140 | choose a trinket and its neighbour |
| 1300-1490 | swap them |
| 1600-1690 | shuffle |
| 1700-1730 | hint |
| 1800-1900 | look for a move |
| 1950-1994 | is a cell part of a row? |
| 2000-2198 | clear rows, again and again |
| 2200-2380 | find the rows |
| 2400-2480 | what special trinkets do |
| 2500-2592 | is the level over? Keep a new best score |
| 2600-2670 | work out the fall |
| 2700-2960 | level won, level lost, and their message box |
| 3000-3530 | read a level, set it out and fill it |
| 3700-3840 | the panel: moves, score, plates |
| 3860-3962 | show the fall |
| 3965-3975 | wait till the board has been drawn |
| 4000-4170 | choose a level |
| 5000-5120 | arrays and tables |
| 5200-5390 | effects and tunes |
| 5500-5600 | title and loading |
| 6000-6220 | shared: [grid](../shared/README.md#gridbas-lines-6000-to-6220) |
| 7000-7420 | shared: [pointer](../shared/README.md#pointerbas-lines-7000-to-7420) |
| 8000-8150 | shared: [save](../shared/README.md#savebas-lines-8000-to-8150) |
| 8200-8630 | shared: [sound](../shared/README.md#soundbas-lines-8200-to-8630), and the wait for the next frame |

The main variables:

| | |
|---|---|
| `L`, `NL` | the level, 0 for the endless game, and how many there are |
| `MV`, `SC`, `TG`, `PL` | moves left, score, score to reach, plates left |
| `KI(c)`, `PI(c)`, `MA(c)` | for each cell: the kind of trinket, its picture, and the plates under it |
| `QU`, `NQ` | the list of cells to clear, and how many are in it |
| `MK(c)`, `NW(c)` | for each cell: not 0 if it is in the list, and the special trinket to leave there |
| `CN(x)`, `HB`, `NC(x)` | for each column: how many cells it falls, how far down it moves each time, and its first new cell |

## Speed

How to show the fall was the first thing to settle. In frames of a fiftieth of a second,
measured in jnext, before D32BASIC 2.1:

| | Core before 3.03 | Core 3.03 |
|---|---|---|
| 15 trinkets, a see-through `ZXCOPY` each | 2.45 | 1.1 |
| the same 15 in one block, one `ZXCOPY` | 0.48 | 0.18 |
| 56 trinkets, a `ZXCOPY` each | 9.1 | 4.2 |
| 8 whole columns, a `ZXCOPY` each | 1.9 | 0.95 |
| the whole board, one `ZXCOPY` | 1.3 | 0.5 |
| 15 sprites moved | 0.48 | 0.4 |

2.1 makes many small copies much quicker, but a block is still far less work.
Sprites are quick for a few, but they are 16 by 16. A trinket is 32 by 32, so a full board
would need 224 sprites, and there are 128. Copying blocks is as quick and has no limit.

In play, with everything else it does, on D32BASIC 2.1:

| | Before, older core | Now, older core | Before, core 3.03 | Now, core 3.03 |
|---|---|---|---|---|
| Frames for each step of a fall | 1.27 | 1.23 | 1.08 | 1.02 |
| Steps that came late | 13.8% | 13.0% | 6.6% | 1.4% |
| Pictures with a cut column, on level 1 | 56 of 212 | 27 of 239 | 28 of 266 | 0 of 279 |

The first two lines are levels 1 to 12 played by `test/run.py`, the last is `test/tear.py`, which can miss a cut that hardly shows. So on core 3.03 a fall
now has a new picture nearly every frame. An older core copies too slowly to keep ahead of the TV when most of the board falls.

# How it works

For someone who knows a little BASIC and hasn't written a game.

## The board is a list of numbers

The computer doesn't look at the picture to see what is where. It keeps a map, an array
called `KI`, with a number for each cell: 1 for a heart, 2 for an emerald and so on. The map
is one long row, 10 cells to a line. The cell to the right is 1 more, and the one below is 10
more. The board is only 8 wide, so there is always a 0 on each side of it. A 0 never
matches anything, so the program needn't ask if it has gone over the edge.

## Finding a row of three

For each cell, is the next one the same, and the one after that?

    2220 IF K=KI(C+1) THEN IF K=KI(C+2) THEN ...

It is written as two `IF`s because most cells fail the first one, and BASIC then skips the
second. With `AND` it would always work out both. The end of the line asks if the cell
before is the same too: if so, this row has been found already.

The program doesn't clear a row when it finds it. It puts the cells in a list, `QU`, and
goes on looking, as a trinket can be in two rows at once. Only when it has them all does it
clear the list.

## One thing sets off another

A blazing trinket takes the eight round it, and one of those may be special as well. That
sounds hard, but the list does it all. Start at the top of the list. If a cell there is
special, add the cells it takes to the end of the list. Go on to the next. When you catch up
with the end, that is everything. `MK` remembers what is in the list already, so that nothing
goes in twice and it always ends.

## Falling, quickly

Suppose three trinkets vanish near the bottom of the board. Fifteen or more have to fall. Moving
them one by one is too slow. But look at a column that is falling: everything in it moves together, gaps
and all. So the program doesn't move trinkets. It moves a piece of picture.

It copies the falling part of the column to screen 4, which you can't see, with the next new trinket on
top. Then it copies it back again and again, each time from a little higher up. What you see
is the column sliding down, and the new trinket coming in at the top. When it has gone one cell,
it starts again with the part that still has a gap below it. Columns side by side that fall
from the same depth go in one copy, so three cost the same as one.

But there are squares and gold plates behind the trinkets, and those must not
move. They aren't in the picture at all. They are tiles, which the Next draws behind it, and the
picture is colour 0, see-through, wherever there is no trinket. So the trinkets slide over
the board, and nothing has to be drawn again.

The program knows where everything will end before anything moves (lines 2600 to 2670). It
changes the map first and shows the fall afterwards.

When the board is filled at the start of a level there is nothing under the trinkets that has to move, so the
first step copies one row, the next two, and so on (line 3420).

## Ahead of the TV

The TV draws the picture from top to bottom, 50 times a second. If the program changes a column while the TV
is drawing it, you see the top of the old picture and the bottom of the new one, and the trinkets look cut.
So it has to keep out of the TV's way. `ZXREG(31)` says which line is being drawn at this moment. The board is
lines 24 to 247. After that come the bottom of the picture and some lines with nothing to see, and it is 88 lines
until the TV is at the top of the board again.

That isn't enough for a full board, which takes about 140. So the board is copied in two halves (lines 3910 to 3932). When the TV
is past line 135, it has finished with the top half, and won't be back for 200 lines. Copy that. When
it is past 247, copy the bottom half. Both are then ready before the TV gets to them, and the next picture has all of the step.

    3910 IF ZXREG(31)<136 THEN 3910

`ZXREG(31)` can only count to 255, and there are 312 lines. After 255 it starts from 0 again, and that is a small number, so this line
waits for the next picture, as it should.

Swapping and vanishing are small, so they only wait for the end of the board (line 3970).

## Use the time while you wait

Every time the trinkets have gone down one cell, there is more to do: find out which columns still fall, and draw the next new trinkets.
That used to come all at once, and the fall stopped for a frame or two each time. Now there are two sets of lists. While one
cell of the fall is on show, the program fills the other set for the next cell, in the time between the two halves if there is some, or else after them (lines 3920 and 3935): four columns in the first
step, four in the second. The new trinkets are put in a row on an empty part of the sheet, screen 3. When the cell is done,
that row goes to the strip in one copy, and the lists change places (line 3870).

## The same speed on every Next

An older core takes longer to copy. If each step were 8 points, the fall would be slower there.
So the program looks at `TIMER` to see how many frames went by since the last step, and moves that
many times 8. A slower machine shows fewer steps, but the fall takes about as long.

## Music, and a sound for everything

The tune has two of `ZXPLAY`'s three voices, and the effects share the third. [Quiver's page](../arrows/DESIGN.md#music-under-the-arrows)
says how a tune is put together from phrases. Here the title has a musical box, and play a slow waltz: 40 bars, a minute and a quarter, before it comes round.

A move can set off a lot at once, and there is one voice for all of it. So the effects are in order, the least
important first: things landing, choosing, swapping, the chain, then what the special trinkets do. An effect never cuts off one with
a higher number. Each part of a chain starts on a higher note than the one before, so you can hear how
long it is. A thud when things land is the lowest of all, and is only heard if nothing else is playing.

`ZXPLAY` doesn't wait, so sound never holds up the fall. The tune plays on while your stars are written to the card, too.
If the card is full or protected, [Quiver's page](../arrows/DESIGN.md#when-the-card-is-no-good) says what happens.

## Is there a move left?

To find out, try every swap on the map, see if it makes a row, and swap back. That is about a
hundred swaps, and doing them all at once would stop the game for a moment after every move. So the
program does it while you think: one cell each time round the main loop. It nearly always finds
a move among the first few cells. It stops there and remembers it, and that is the hint. If
it gets through all 56 cells without finding one, there is none, and it shuffles the board.

## How many moves is fair?

`make/levels.py` has the rules of the game too, and a made-up player that takes the best swap it
can see and never looks ahead. It plays each level 120 times. The first levels give enough
moves for that player to win nearly always, and the last ones about half the time. You can plan,
so you should do better.

## Make your own levels

Add a line to `SHAPES` in `make/levels.py` with a name, how many kinds of trinket, a score to
reach or 0, and the plates, and run it. Or change `TRINKET.LEV` yourself. Each level is 9
lines: a name of 14 letters, then a line of 14 with the moves in the first 3, the score in the next
6 and the kinds in the next 2, and 7 lines of 8 for the plates: 1, 2 for a thick one, or a dot.
Every line must keep its length, because the program finds things by
counting. It reads the whole file at the start, while the title shows, so a level is there at once. If you add levels, change `NL` in line 5090. The save file must then be longer, so the
stars start again. The page that chooses a level has room for 40.
