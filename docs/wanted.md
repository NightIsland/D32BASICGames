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
  need the other half.

### What Wren, the runner, uses and would use

Wren is written for the new `ZXPLAY`: a tune in voices 1 and 2 that repeats, and effects in voice 3, some of them
noise. That covers most of what it needs. Not tried on a real Next yet.

| Music | Voices | Length | When |
|---|---|---|---|
| Title | 3 | 8 s, repeats | till fire |
| One for each of four places | 2 | 8 bars, repeats | in play |
| Beacon, game over, the end | 3 | 2 to 8 s, once | the game waits |

| Effect | How often | Matters |
|---|---|---|
| Footsteps, one sort for grass, snow and stone | 4 or 5 a second, all the time | least. Left out: they would always be cutting off or losing to the others |
| Jump, swing of the staff | up to 2 a second | little |
| Rock breaking, arrow or foe struck | every second or two | more |
| Hurt, falling | now and then | most |

* **More voices for effects.** A swing and what it hits come within a few frames of each other, and the hit cuts off the swing.
  With footsteps, three voices of effects would be right beside two of music.
* **Priority:** the game keeps its own note of how much the sound now playing matters, with `ZXBUSY(3)`. It is one line, so this is only a convenience.
* **Samples:** shouts for Wren and for each sort of foe, a blow on wood, stone breaking: 0.2 to 0.5 s each, about 25K in all at
  8,000 bytes a second. Not made yet. One sample at a time is enough.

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

* **Copper scrolling:** each `ZXCOPPER y,ZXSCROLL` is a twentieth of a frame, as the whole Copper list is made again. Wren moves one of its
  three bands a frame. Changing only the value would let every band move every frame.

## Sprites and tiles

* **Big figures:** Wren is six sprites, eight with her staff, and a foe seven. Moving one as a group would be one
  statement in place of six, for the two dearest lines in the game.
* **More pictures:** the runner uses 61 of the 64. New ones can't be fetched during play, as `GET` takes a third of a frame.
  Sprites of 16 colours would give 128.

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

## Small things

* `PLAY` with a string of nothing but spaces is `?FC ERROR`. The game uses a short pause, `P99`.
  It may be what a Dragon does too; not checked.
