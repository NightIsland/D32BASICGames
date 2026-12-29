# What D32BASIC needs

What the games have found missing in D32BASIC 2.0. This is the list to build the
"Game Creator" edition from. Add to it whenever a game has to work round something:
say what, which game, and what you did instead.

## Sound

The games asked for sound that goes on while the program runs. The D32BASIC after 2.0 has it,
and Talking Android Attack was the first to use it.

| Need | For | Now |
|---|---|---|
| Start an effect and carry on at once | every game | `ZXPLAY`. On 2.0, Quiver and Trinket play one shortest note each time round the loop, so a second sound cuts off the first |
| Music that repeats by itself, with effects over it | maze game, shooter, runner | `ZXPLAY` with `R`, and a voice left over |
| Noise, for shots and blasts | every game | `S` in a `ZXPLAY` string |
| Samples, for speech over the effects | Talking Android Attack | `ZXSAMPLE` |
| Stop one sound, or all | losing a life, leaving a room | `ZXPLAY ,""` with an empty string for the voice, `ZXSAMPLE OFF` |
| Ask if a sound is still playing | not cutting off speech | `ZXBUSY` |
| Let an important sound replace a lesser one | explosions over footsteps | two lines of BASIC, see [making games](making-games.md#sound) |
| Tunes loaded from the SD card | all | strings in the program only |

Still missing, most useful first:

* **A volume for `ZXSAMPLE`.** The balance between speech and effects can only be set by
  making the files again.
* **Two samples at once.** Speech and a recorded explosion can't overlap, so Android Attack's
  blasts are made with `ZXPLAY`. In Brock a thud would cut off a burst, so it is left out if anything is playing.
* **Music that keeps playing while a file is read or written.** Interrupts are off for each call to the card, so most frames go
  uncounted, and the note that is sounding hangs until the file is done. Ian heard it in Tansy, Quiver and Trinket. Stopping the sound
  dead is no cure: with a still picture it seems like a crash. So each game has to end its tune gently, and show that it is loading.
  [D32BASIC PR 37](https://github.com/NightIsland/D32BASIC/pull/37) does it: after each call to the card the notes get the frames they missed.
  `TIMER` still stands still meanwhile, and `ZXSAMPLE` pauses.
* **Notes that fade or slide.** A falling shot is a row of short notes, and a dying blast a row of
  volumes. An envelope in the string would make them shorter, smoother and quicker to start.
* **More voices for effects.** Music on two voices leaves one. In Cinder coins come up to nine
  times a second, so while you eat, an empty suit running isn't heard. Brock has eight effects on that one voice. The third AY chip is free.
* **Changing the tempo of a tune that is playing.** Cinder's chase gets quicker as the coins run
  out. Its tune is four strings, and the program starts each when it is due, with the lengths of the notes
  in a variable. That works well, but the program has to count frames, and the change waits up to four
  seconds for the end of a phrase.
* **Stopping a tune and going on from the same place,** for Cinder's pepper tune and for pause. The
  same four strings help: the chase goes on with the next phrase, not the same note.
* **Any tempo with two voices.** A note lasts a whole number of frames, rounded up, so eighths and quarters
  can drift apart. Carrying the part of a frame over to the next note would stop that. Cinder keeps
  to lengths where the sums come out.
* **A dotted pause, `P4.`,** is `?FC ERROR`, though a dotted length `L4.` is fine. The documentation
  doesn't say. [Brock](../digger/DESIGN.md)'s tune has `P4P8`.

### What Wren, the runner, uses and would use

Wren is written for the new `ZXPLAY`: a tune in voices 1 and 2 that repeats, and effects in voice 3, some of them
noise. That covers most of what it needs, and sounds right on a real Next.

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

From Quiver and Trinket, which have a tune and effects and still run on 2.0, without the tune:

* **Which D32BASIC is this?** They find out if there is `ZXPLAY` with a trick, see [SOUND.BAS](../shared/README.md#soundbas-lines-8200-to-8686).
  A version number would be plain to read, and let a game use what is new and still run on what is old.
* **Notes that fade,** as above, for music too. Every note is as loud at its end as at its start, like an organ, and a slow, quiet
  tune is where that is heard most.

### What Hollow Moon, the scrolling shooter, uses and would use

It uses `ZXPLAY`: a tune of two voices for each stage and the title, and all effects on the third voice.
Starting an effect was quick enough for a loop of one frame. What it would still use:

| Need | For |
|---|---|
| Effects on a chip of their own, two or three at once | a shot cuts off the end of a blast, and there is a shot every quarter of a second |
| An importance for each effect | the program keeps it now, with `ZXBUSY(3)` |
| An engine: a quiet noise that goes on, whose pitch follows the ship | climbing and falling. It needs a voice, and a way to change a note that is playing |
| Sounds made ready once and started by number | the string is read each time, in the frames with most to do |
| Pause and go on | H starts the tune from the beginning |
| Change the tempo of what is playing | when fuel is low |
| Samples: a blast, a crash, about 0.5 s each | not tried yet; `ZXSAMPLE` can do it |

* **Quiet while a file is read.** `ZXPLAY`'s notes can't change while the card is read, so the last one hangs until the file is in. It was heard on
  a KS3 at each change of room in Tansy, and at each level in Quiver and Trinket. Some games fade the tune out first, and cut its strings to go on
  from the same phrase. If D32BASIC silenced the voices during a file and then went on, no game would need to. D32BASIC PR 37 goes further, and lets the music play on. Tansy uses it.
* **A file that stays open.** `FLREAD` opens and closes the file for every line, which is slow for many lines. `OPEN "I"` and `LINE INPUT #-1`
  open it once, but then `ZXLOAD` gives `?AO ERROR` until `CLOSE`, so a picture can't be loaded halfway through.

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
* An error that `ERROR GOTO` catches still prints an empty line, brings back the text screen and turns off tiles and sprites, so Brock's title vanished when it
  looked for level files that weren't there. It now looks before it shows the title, and after other errors it puts the
  screen back. An error that is caught could leave the screen alone.
* Because of that `GOSUB` stack, Brock's editor and menu are written with `GOTO`, and a number says which part was
  running when an error came. That is the least readable thing in its listing.

## Scrolling

From Hollow Moon, which scrolls land and three bands of picture at 50 pictures a second.

* **Scrolling that goes on by itself.** One statement to move the tiles, or a band of the picture, so many points a frame from
  the interrupt. A loop that is late would no longer make the land stand still, which is the only
  thing that is ever uneven in this game, and it would save a tenth of each frame.
* **Several Copper changes at once.** Each `ZXSCROLL` and `ZXCOPPER` makes the whole Copper program again. A way to give two or three and
  make it once would halve the cost.
* **A tile map wider than the screen,** or a way to hide the points at the sides. The game covers 8 points at each side with 16 sprites,
  and a new column can only be drawn while it is under them. `ZXREG` can set the hardware's clip window,
  but every `ZXSCROLL` sets it back.
* **A column of tiles from a string,** as `ZXTILE (x,y),a$` does for a row.
* **`ZXPALETTE` for many colours** at once, from a string or an array. While the Copper runs each one waits a frame, so a
  fade of 48 colours takes 48 frames.
* **Fractions in `ZXSPRITE` and `ZXMAP`** cost about .08 of a frame for each number. Converting them quickly, or converting these statements to
  code as sums are, would help every game more than anything else here.
* **Copper scrolling:** each `ZXCOPPER y,ZXSCROLL` is a twentieth of a frame, as the whole Copper list is made again. Wren moves one of its
  three bands a frame. Changing only the value would let every band move every frame.
* **`ZXSCROLL` while the Copper is scrolling** acts at once, and `ZXSCROLL (x,y),1` sets the picture's scrolling again too, not only
  the tiles'. If the screen is part-way down, a band jumps for one picture. It showed on the KS3 as a flicker every few seconds in
  Wren. `ZXCOPPER 0,ZXSCROLL (x,y),1` avoids it, two frames later. It would be better if `ZXSCROLL` waited for the frame, or left
  the other layer alone, and the documentation should say so.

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
* **Another set of colours for a sprite:** Brock's four parts of the hill change the picture's colours, not the
  creatures'. The Next can shift the colours of each sprite by a number, so one picture could serve for several kinds of creature.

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

## Pictures and files

* **`ZXCOPY` that cuts at the edges.** A box that is partly off its own screen is `?FC ERROR`, so Tansy cuts every
  box itself, in six lines for each figure.
* **`ZXCOPY` with a third picture,** or a list of copies: Tansy puts each figure together from three or four, and reading the statements costs more than the copying.
* **Several `ZXMAP` cells at once,** such as "is any of these # ", would make walking and sliding one question in place of four.

## Small things

* `PLAY` with a string of nothing but spaces is `?FC ERROR`. The game uses a short pause, `P99`.
  It may be what a Dragon does too; not checked.
