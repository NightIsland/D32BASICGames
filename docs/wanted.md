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
  need the other half.

`ZXPLAY` and `ZXSAMPLE`, which came after 2.0, do nearly all of this. What
[Brock](../digger/DESIGN.md) found with them:

* **One voice for effects:** the tune has two of the three voices, so all effects share the third, and the
  program has to say which effect matters more (lines 900-920). `ZXBUSY(3)` makes that easy. Six voices, as the
  Next's three AY chips allow, would leave room for a full tune.
* **One sample at a time:** a thud cuts off a grunt. The game starts a thud only if nothing is playing.
* **A dotted pause, `P4.`, is `?FC ERROR`,** though a dotted length `L4.` is fine. The documentation
  doesn't say. The game writes `P4P8`.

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

* **Moving things in arrays:** in Quiver one flying arrow (a sprite move, one or two
  `ZXCOPY`s and about 20 array sums) takes nearly a frame with the rest of the loop, and
  four take 2.3 to 3.2. `DIM` for whole numbers only, quicker to reach, would help
  every game that keeps its things in arrays.
* **Many sprites from arrays:** with 20 boulders falling, Brock spends over a frame on every picture just giving them to
  `ZXSPRITE` one by one, and so shows fewer pictures. One statement for "sprites 1 to n are at `X()`, `Y()`, with pictures
  `P()`", or one that moves a sprite by itself for some frames, is what this game would gain most from.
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
* There is no way for a program to list the files on the card. Brock's editor has ten places with fixed names for that
  reason, and tries to open each at the start. Opening one that isn't there, or asking its `LOF`, is error 160.
* An error that `ERROR GOTO` catches still brings back the text screen and turns off tiles and sprites, so Brock's title vanished when it
  looked for level files that weren't there. It now looks before it shows the title, and after other errors it puts the
  screen back. An error that is caught could leave the screen alone.
* Because of that `GOSUB` stack, Brock's editor and menu are written with `GOTO`, and a number says which part was
  running when an error came. That is the least readable thing in its listing.

## Sprites and tiles

* **`ZXCOPPER` with `ZXPALETTE` changes only the picture's colours,** not those of
  tiles or sprites, and the documentation doesn't say so. Talking Android Attack wanted
  the words below the room in another colour, and has a second set of letter tiles
  for it instead.
* **`ZXTILE (x,y),a$` has no colour.** With `ZXTILE`'s b after the string, one set of letters
  would do for every colour.
* **Another set of colours for a sprite:** Brock's four parts of the hill change the picture's colours, not the
  creatures'. The Next can shift the colours of each sprite by a number, so one picture could serve for several kinds of creature.

The rest are read from the documentation. No game has needed them yet.

* Groups of sprites that move as one. A 32x32 character is four sprites now.
* More than 64 sprite pictures. A 32x32 character uses four for each frame of its
  animation, so 16 frames fill them.
* Sprites that move or animate by themselves.
* Loading the Next's own sprite, tile and map files.
* Tile maps bigger than the screen's 40x32, for the scrolling games.

## Small things

* `PLAY` with a string of nothing but spaces is `?FC ERROR`. The game uses a short pause, `P99`.
  It may be what a Dragon does too; not checked.
