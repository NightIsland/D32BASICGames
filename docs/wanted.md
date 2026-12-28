# What D32BASIC needs

What the games have found missing in D32BASIC 2.0. This is the list to build the
"Game Creator" edition from. Add to it whenever a game has to work round something:
say what, which game, and what you did instead.

## Sound

The games need sound that goes on while the program runs.

| Need | For | Now |
|---|---|---|
| Start an effect and carry on at once | every game | `PLAY` and `SOUND` wait until the sound ends. Quiver plays one shortest note each time round its loop, so a second sound cuts off the first, there is one voice, and no music. Trinket does the same while trinkets fall |
| Music that repeats by itself, with effects over it | maze game, shooter, runner | none |
| Samples, for speech over the effects | Talking Android Attack | none |
| Stop one sound, or all | losing a life, leaving a room | none |
| Ask if a sound is still playing | not cutting off speech | none |
| Let an important sound replace a lesser one | explosions over footsteps | none |
| Samples and tunes loaded from the SD card | all | none |

Talking Android Attack's phrases are one to two seconds each. At 8,000 bytes a
second, eight of them take about 100K, so samples need to be in the Next's
extra memory, not in the program's.

What Talking Android Attack does instead: each effect is a string of the shortest
notes, and the main loop plays one a loop in place of its wait, if there is time left.
It works, but

* every effect is a warble at 25 notes a second, with no noise for shots and
  blasts, though the AY chip has it. `PLAY` has no way to ask for noise.
* only one sound can go on at a time, so a shot cuts off what an android is saying.
* a note takes a whole frame, half the time the loop has. Eleven androids already
  need the other half. (Measured since: it ends with the frame, so it only takes what is left of one.)

### What Cinder, the maze chase, found

It has a title tune in three voices, a chase tune and a pepper tune in two, and eight effects on the third, all
with `ZXPLAY`. It drops fewer pictures than the version for 2.0 without music did. What it had to work round, or leave out:

* **Changing the tempo of a tune that is playing.** The chase should get quicker as the coins run out. Cinder's tune is
  four strings, and the program starts each when it is due, with the lengths of the notes in a variable. That works well,
  but the program has to count frames, and the change waits up to four seconds for the end of a phrase.
* **Stopping a tune and going on from the same place,** for the pepper's tune, and for pause. The same four strings help:
  the chase goes on with the next phrase, not the same note.
* **Only some tempos keep two voices together.** A note lasts a whole number of frames, rounded up, so eighths and quarters can drift
  apart: at `T5` two eighths are 14 frames and a quarter is 13. Cinder uses lengths where the sums come out: 12, 10 and 8 frames.
  Carrying the part of a frame over to the next note would let any tempo work.
* **One voice for effects.** Coins come up to nine times a second, so while you eat, a running suit isn't heard, and
  a coin after a pepper's sound waits for it. The third AY chip would give effects three voices of their own.

## Speed

Measured with [tools/speed](../tools/speed/SPEED.BAS), see
[making games](making-games.md#how-fast-it-is).

* **`ZX` statements are slow beside sums:** a frame has room for about 33 sprite
  moves, against 250 sums. Converting them, as sums already are, or moving many
  sprites with one statement from arrays, would help every game.
* **`ZXHIT`** manages about 13 a frame. One statement that checks a sprite against
  a range of sprites would do for most games. Talking Android Attack asks `ZXHIT`
  first and compares positions only when it says yes. But it gives only the
  lowest sprite, so the program still has to go through them all then.
* **Arrays** are about five times as slow as plain variables. Cinder has four lines that differ
  only in a number, one for each knight, to keep out of arrays. Quicker arrays of whole
  numbers would let that be one line in a loop, and better to read.

* **Moving things in arrays:** in Quiver one flying arrow (a sprite move, one or two
  `ZXCOPY`s and about 20 array sums) takes nearly a frame with the rest of the loop, and
  four take 2.3 to 3.2. `DIM` for whole numbers only, quicker to reach, would help
  every game that keeps its things in arrays.
* **Searching arrays:** looking for rows of three in Trinket's 56 cells takes about two frames, after
  every fall. The same whole-number arrays would help here.
* **Many copies at once:** 14 trinkets vanishing are 14 `ZXCOPY`s for each picture, 1 frame on 3.03
  and over 2 before. One statement that copies a list of boxes from arrays would do it.
* **Wait for the frame:** games wait with `IF TIMER=T THEN` that line again. A statement that waits
  for the next frame, or for a line of the picture, would be easier to read. It would also let
  Trinket keep its copies clear of the line the TV is drawing: now and then a falling
  column shows a tear for one frame.

## Input

* **The mouse as a pointer:** Quiver moves a sprite to `JOYSTK(4),JOYSTK(5)` each time
  round, so the pointer is only as smooth as the loop, and it stops during a bump. A
  sprite that follows the mouse by itself would fix that for every mouse game.
* **Presses:** `JOYSTK(6)` and `(7)` only say what is down now, so a quick click during a
  long statement is lost. One that remembers a press until it is asked would do. In Trinket, a
  click while things fall is lost.
* **Mouse wheel:** not read.

## Drawing

* `ZXCOPY` and `PCOPY` can name their screens. `ZXPRINT`, `LINE` and `PPOINT` can't, so
  Quiver changes `PMODE 6,2` and back to keep its hidden picture up to date.
* `ZXPRINT` has one size of letter. Quiver's title is a picture for that reason, and
  Trinket's big numbers are copied from its sheet.

## Files

* Quiver finds out if its save file is there by writing nothing to it and asking its
  `LOF`. A plain "is there a file?" would be easier to read and to teach.
* `ERROR GOTO` clears the `GOSUB` stack, so a subroutine can't handle its own errors
  and return. A full or protected SD card stops the game when it saves.

## Sprites and tiles

* **`ZXCOPPER` with `ZXPALETTE` changes only the picture's colours,** not those of
  tiles or sprites, and the documentation doesn't say so. Talking Android Attack wanted
  the words below the room in another colour, and has a second set of letter tiles
  for it instead.
* **`ZXTILE (x,y),a$` has no colour.** With `ZXTILE`'s b after the string, one set of letters
  would do for every colour.

The rest are read from the documentation. No game has needed them yet.

* Groups of sprites that move as one. A 32x32 character is four sprites now.
* More than 64 sprite pictures. A 32x32 character uses four for each frame of its
  animation, so 16 frames fill them.
* Sprites that move or animate by themselves.
* Loading the Next's own sprite, tile and map files.
* Tile maps bigger than the screen's 40x32, for the scrolling games.

* **Sprites in other colours.** Cinder's knights are four sets of six pictures that differ mostly in
  colour. The hardware can move a sprite's colours by 16, 32 and so on, but `ZXSPRITE` can't ask for it, as `ZXTILE`
  can. With that, 24 of its 60 pictures could be 6, plus the crests.
* **Order of sprites:** a higher number is in front, which the documentation doesn't say. Cinder's gate towers depend on it.

## Small things

* `PLAY` with a string of nothing but spaces is `?FC ERROR`. The game uses a short pause, `P99`.
  It may be what a Dragon does too; not checked.
