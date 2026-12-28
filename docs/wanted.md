# What D32BASIC needs

What the games have found missing in D32BASIC 2.0. This is the list to build the
"Game Creator" edition from. Add to it whenever a game has to work round something:
say what, which game, and what you did instead.

## Sound

The games need sound that goes on while the program runs.

| Need | For | Now |
|---|---|---|
| Start an effect and carry on at once | every game | `PLAY` and `SOUND` wait until the sound ends. Quiver plays one shortest note each time round its loop, so a second sound cuts off the first, there is one voice, and no music |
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

### What Cinder, the maze chase, would use

This is one game's whole list, to try a design against. Now it has a tune before the game, and in play only the
one-note-a-frame effects, with no music.

| Music | Voices | Length | When |
|---|---|---|---|
| Title | 3 | 20 to 30 s, repeats | on the title and the instructions, till fire |
| Before a game | 3 | 2.5 s, once | the game waits for it |
| Chase | 2 | 8 bars, repeats | in play. Faster at half the coins and again at the last 50, without starting again |
| Pepper | 2 | 1 or 2 bars, repeats | instead of the chase, for 1.5 to 7.3 s. Then the chase goes on from where it was |
| Castle emptied, game over | 3 | 1.5 to 2 s, once | the game waits |

| Effect | Length | How often | Matters |
|---|---|---|---|
| Coin, two sorts in turn | 0.06 s | up to 9 a second, for seconds on end | least. A new one replaces the last |
| An empty suit running | repeats | while there is one, up to 4 s | little |
| Pepper eaten | 0.3 s | 4 a castle | more |
| Treasure, extra life | 0.3 s | 2 a castle | more |
| Knight caught | 0.5 s | up to 4 for each pepper | more. The game stops for it, the music should too |
| You are caught | 1.5 s | | most. Everything else stops |

* **The most at once:** two voices of music, a coin, a running suit, and one of the more important
  ones: five voices. The Next's three AY chips have nine, so music could have one chip and
  effects another, and an effect need never steal a voice from the tune.
* **Starting a sound has to be cheap.** The loop is one frame long, and a coin comes in the frame that has the
  most else to do. About a thirtieth of a frame, what a sprite move costs, would be all right. A long string to
  read each time would not: sounds should be made ready once and started by number.
* **Needed:** start by number, stop, pause and go on, change the tempo of what is playing, and an importance for each effect.
  Asking whether a sound has ended is not needed here.
* **Keep time by themselves,** from the interrupt, so a late loop doesn't make the tune limp.
* **Samples** would be nice for a roar and a clank of armour, 0.3 to 0.5 s, about 4K each at 8,000 bytes a second.

Notes played one a frame, as now, sound only in the part of the frame that the program has left
over. The tone is broken up 50 times a second, more so when there is much to do.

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

## Input

* **The mouse as a pointer:** Quiver moves a sprite to `JOYSTK(4),JOYSTK(5)` each time
  round, so the pointer is only as smooth as the loop, and it stops during a bump. A
  sprite that follows the mouse by itself would fix that for every mouse game.
* **Presses:** `JOYSTK(6)` and `(7)` only say what is down now, so a quick click during a
  long statement is lost. One that remembers a press until it is asked would do.
* **Mouse wheel:** not read.

## Drawing

* `ZXCOPY` and `PCOPY` can name their screens. `ZXPRINT`, `LINE` and `PPOINT` can't, so
  Quiver changes `PMODE 6,2` and back to keep its hidden picture up to date.
* `ZXPRINT` has one size of letter. Quiver's title is a picture for that reason.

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
