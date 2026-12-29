# What D32BASIC needs

What eight games found missing in D32BASIC, most useful first. It is the list to build the "Game Creator" edition from.

Checked on 29 December 2026 against D32BASIC's main (`b19ba47`): version 2.0 with background sound, music that goes on while
files load, the loading marker and faster text loading. What can be tried in a line or two was tried in jnext. The rest comes from the games
and the documentation. Times are for core 3.03, which is a KS3's speed.

Where a line of BASIC is given for something new, it only shows what a game would like to write. The real
statement may be better in another shape. As always, it should be something a Dragon refuses.

Found something else? Add it here: what is missing, which game, and what you did instead.

## The list

| | Wanted | Who would gain |
|---|---|---|
| [1](#1-many-sprites-at-once-and-quicker-zx-statements) | Many sprites moved by one statement, and quicker `ZX` statements | every game with action, Brock most |
| [2](#2-quick-arrays-of-whole-numbers) | Quick arrays of whole numbers | Quiver, Trinket, Cinder, Brock |
| [3](#3-more-voices-for-effects) | More voices for effects | Cinder, Brock, Wren, Hollow Moon |
| [4](#4-errors-a-program-can-deal-with) | Errors a program can deal with | Brock, and every game that saves |
| [5](#5-sprites-in-other-colours-and-in-groups) | Sprites in other colours, and in groups | Cinder, Brock, Wren, Tansy |
| [6](#6-zxcopy-lists-and-edges) | `ZXCOPY`: a list of copies, and boxes cut at the edges | Tansy, Trinket, Quiver |
| [7](#7-tunes-that-pause-fade-and-change-speed) | Tunes that pause, fade and change speed | Cinder, Hollow Moon, Tansy, Quiver, Trinket |
| [8](#8-scrolling-that-runs-by-itself) | Scrolling that runs by itself | Hollow Moon, Wren |
| [9](#9-recorded-sound) | Recorded sound: volume, and two at once | Talking Android Attack, Brock |
| [10](#10-the-mouse) | A mouse pointer that moves by itself, and clicks that aren't lost | Quiver, Trinket |

There are also [small things](#small-things), each worth a line or two in several games, and [gaps in the documentation](#documentation).

## 1. Many sprites at once, and quicker ZX statements

A frame has room for 333 sums, or 1,000 `IF`s, but only 42 sprite moves, 53 `ZXMAP`s, 48 `ZXTILE`s or 16 `ZXHIT`s. Much of that
seems to be reading the statement, not doing it. The `ZX` lines are among the dearest in every game.

* **One statement to move many sprites from arrays:** "sprites 1 to n are at `X()`, `Y()`, with pictures `P()`". With 20 boulders falling, Brock spends over a
  frame on every picture just giving them to `ZXSPRITE` one by one. It is what that game would gain most from.
* **Converting `ZX` statements to code,** as sums already are. `ZXSPRITE` and `ZXMAP` first.
* **Fractions** in `ZXSPRITE` and `ZXMAP` cost about .08 of a frame for each number. Hollow Moon moves everything in fractions, and would
  gain more from this than from anything else.
* **`ZXHIT` for a range:** does sprite s touch any of sprites a to b, and which? `ZXHIT(s)` gives only the lowest one it touches, so Android Attack
  still has to go through the others.
* **Several map cells at once:** "is there a wall in any of these cells?" Tansy asks four `ZXMAP`s for each step she takes.
* **A sprite that moves by itself** for some frames, so far each time. Falling rocks, arrows and shots would need no attention on the way.

## 2. Quick arrays of whole numbers

`X(A)=X(A)+Y` is five times as slow as `X=X+Y`: 67 a frame against 333. A `DIM` for whole numbers only, quicker to reach, would help every game that
keeps its things in arrays.

* **Quiver:** one flying arrow, with about 20 array sums, takes nearly a frame. Four take 2.3 to 3.2.
* **Trinket:** looking for rows of three in 56 cells takes about two frames, after every fall.
* **Cinder** has four lines that differ only in a number, one for each knight, to keep out of arrays. They could be one line in a loop, which is
  easier to read as well.

## 3. More voices for effects

Music on two voices leaves one for all the effects. The third AY chip is free.

* **Cinder:** coins come up to nine times a second, so while you eat, an empty suit running can't be heard.
* **Hollow Moon:** there is a shot every quarter of a second, and each cuts off the end of a blast. It would also like an engine: a
  quiet noise that goes on, whose pitch follows the ship.
* **Wren:** a hit cuts off the swing that made it. Footsteps were left out, as they would always be cutting off something else.
* **Brock** has eight effects on the one voice.

Three more voices would be right. Two things would go well with them. They are conveniences, as BASIC can do both today:

* **How much an effect matters,** so that a lesser one doesn't cut it off. Each game now does this in
  [two lines](making-games.md#sound) with `ZXBUSY(3)`.
* **Effects made ready once** and started by number. Now the string is read each time, in just the frames that have most to do.

## 4. Errors a program can deal with

* **Keep the picture.** After an error that `ERROR GOTO` catches, D32BASIC still prints an empty line, brings back the text screen and turns off tiles and
  sprites. Brock's title vanished that way when it looked for files that weren't there.
* **Keep the `GOSUB`s.** `ERROR GOTO` forgets them, so a subroutine can't deal with its own error and `RETURN` (`?RG ERROR`). Brock's editor is
  written with `GOTO`, and a number that says which part was running. That is the least readable thing in any of the games.
* **Because of these two, a full or protected card stops most games when they save.** With both, the shared save routine could cure it for all of them.
* **Is there a file?** Asking `LOF` of a file that isn't there is error 160. The games write nothing to it first, which makes it, and
  then ask. A function that says yes or no would be plain to read.
* **Which files are there?** A program can't find out. Brock's editor has ten places with fixed names for that reason.
* **Reading many lines.** `FLREAD` opens and closes the file for every line. `OPEN "I"` opens it once, but then `ZXLOAD` is `?AO ERROR` until `CLOSE`, so
  a picture can't be loaded part-way through. Tansy packs each room into a few very long lines instead.

## 5. Sprites in other colours, and in groups

* **Other colours for a sprite.** The Next can shift a sprite's colours by 16, 32 and so on. `ZXTILE` can ask for that, but `ZXSPRITE` can't. 24 of
  Cinder's 60 pictures are the same knights in four colours, and could be 6, plus the crests. Brock's creatures could differ in each part of the hill.
* **Groups.** Wren is six sprites, eight with her staff, and a foe is seven. Moving a figure as one would be one statement in place of
  six or more, in the dearest lines of the game.
* **More pictures.** Wren uses 61 of the 64, and `GET` takes a third of a frame, so new ones can't be fetched during play. Sprites
  of 16 colours would make room for 128.

## 6. ZXCOPY: lists and edges

* **A list of copies** from arrays, in one statement. 14 trinkets vanishing are 14 `ZXCOPY`s for each picture, a whole frame. Tansy puts each figure
  together from three or four, and reading the statements takes longer than the copying.
* **Boxes cut at the edges.** The place copied *to* can be partly off the screen, but a box copied *from* can't begin before 0: `?FC ERROR`. Tansy cuts every box itself,
  in six lines for each figure.

## 7. Tunes that pause, fade and change speed

* **Pause and go on.** After a pause, Hollow Moon's tune starts from its beginning. Cinder goes on with the next phrase, and Quiver and Trinket
  work out from `TIMER` where they were. "Hold the music" and "go on" would replace all of that.
* **Notes that fade.** Every note is as loud at its end as at its start, like an organ. It is heard most in slow, quiet tunes such as Tansy's. In effects, a dying blast is a row of
  notes with falling volumes. A letter in the string that makes each note die away would do for both.
* **Notes that slide.** A falling shot is now a row of short notes.
* **A tempo that can change** while a tune plays. Cinder's chase gets quicker as the coins run out. It has to start each phrase itself, and
  the change waits up to four seconds.
* **Voices that stay in step at any tempo.** Each note is rounded up to a whole number of frames, so voices with notes of different lengths drift apart. Eight
  quarters, sixteen eighths and thirty-two sixteenths should take the same time:

  | Tempo | as `L4` | as `L8` | as `L16` |
  |---|---|---|---|
  | `T2`, `T4`, `T8` | 257, 129, 65 frames | the same | the same |
  | `T3` | 177 | 177 | 193 |
  | `T5` | 105 | 113 | 129 |
  | `T7` | 81 | 81 | 97 |

  So our tunes keep to `T2` and `T4`, or to lengths that come out even. Carrying what is left of a frame over to the next note would cure it. For
  `ZXPLAY` only, perhaps, as `PLAY` should keep a Dragon's times.

## 8. Scrolling that runs by itself

* **So many points a frame, from the interrupt,** for the tiles or for a band of the picture. If Hollow Moon's loop is late, the land stands still for a moment. That is the
  only thing ever uneven in that game. It would also save a tenth of each frame.
* **Several Copper changes at once.** Every `ZXSCROLL` and `ZXCOPPER` makes the whole Copper list again, a twentieth of a frame each time. Making it once for two or
  three changes, or changing only the value, would let Wren move all three of its bands in every frame.
* **`ZXSCROLL (x,y),1` leaves the picture alone.** Now it sets the picture's scrolling again as well as the tiles'. While the Copper is
  scrolling bands, that made Wren's sky jump for one frame every few seconds on a KS3. `ZXCOPPER 0,ZXSCROLL (x,y),1` avoids it.
* **A tile map wider than the screen,** or a way to hide the points at the sides. A new column can only be drawn where nobody sees it, so Hollow Moon covers the edges
  with 16 sprites. `ZXREG` can set the hardware's clip window, but each `ZXSCROLL` sets it back.

## 9. Recorded sound

* **A volume for `ZXSAMPLE`.** The balance between speech and effects can only be set by making the files again.
* **Two at once.** Speech and a recorded explosion can't overlap, so Android Attack's blasts are made with `ZXPLAY`. In Brock a thud would cut off a burst, so
  it is left out if anything is playing.
* **Going on while the card is busy,** as `ZXPLAY` now does. A sound pauses until the file is done.

## 10. The mouse

* **A pointer that follows the mouse by itself.** Quiver moves a sprite to `JOYSTK(4),JOYSTK(5)` each time round, so the pointer is only as
  smooth as the loop, and it stops while an arrow bumps.
* **Clicks that wait to be asked for.** `JOYSTK(6)` and `(7)` only say what is down now. In Trinket a quick click while things fall is lost.
* **The wheel.** No game needs it yet.

## Small things

Perhaps little work, and each would tidy up several games:

* **Which D32BASIC is this?** A number to ask for, such as 210. Tansy, Quiver and Trinket play on 2.0 without music, and need
  [a trick](../shared/README.md#soundbas-lines-8200-to-8686) to find out. This one helps most if it is there from the next release on.
* **Wait for the next frame,** or for a line of the picture. Every game waits with `100 IF TIMER<T THEN 100`, which stops for ever when
  `TIMER` goes back to 0 after 22 minutes. Four games did just that after a long pause. Waiting for a line would also cure a tear that Trinket sometimes shows in a
  falling column.
* **`ZXTILE (x,y),a$` with a block of colours,** as `ZXTILE (x,y),t,f,b` has. Android Attack keeps a second set of letters only to have them in yellow.
* **A column of tiles from a string,** for games that scroll sideways.
* **Many colours in one `ZXPALETTE`,** from a string. Hollow Moon and Brock set 32 to 48 at a time. While the Copper runs each one waits for a frame, so a fade of 48
  colours takes 48 frames.
* **`ZXPRINT`, `LINE` and `PPOINT` on a named screen,** as `ZXCOPY` has. Quiver changes `PMODE 6,2` and back to draw out of sight.
* **Bigger letters in `ZXPRINT`.** Titles and big numbers are pictures now.
* **`P4.`,** a dotted pause, in `ZXPLAY`. It is `?FC ERROR`, though `L4.` is fine. Brock's tune has `P4P8`.
* **A string of spaces** in `PLAY` or `ZXPLAY` is `?FC ERROR`. An empty one is fine. A Dragon may do the same with `PLAY`: not checked.

## Documentation

True today, but not said in [next-extensions.md](https://github.com/NightIsland/D32BASIC/blob/main/docs/next-extensions.md):

* A sprite with a higher number is in front of one with a lower number. Cinder's gate towers depend on it.
* `ZXCOPPER` with `ZXPALETTE` changes the picture's colours only, not those of tiles or sprites.
* `ZXSCROLL (x,y),1` sets the picture's scrolling again too (see [8](#8-scrolling-that-runs-by-itself)).
* What `ERROR GOTO` does to the screen and to `GOSUB` (see [4](#4-errors-a-program-can-deal-with)).

## For later

No game has needed these yet: loading the Next's own sprite, tile and map files, and sprites that change their pictures by themselves.

## What the games would do with them

| Game | With | It could |
|---|---|---|
| Talking Android Attack | 9 | have recorded blasts under the speech |
| Quiver | 2, 10 | fly several arrows smoothly, with a pointer that never stops |
| Trinket | 2, 6, 10 | fall and vanish without a pause, and take a click at any time |
| Cinder | 3, 5, 7 | be heard in full, have more kinds of creature, and quicken its tune smoothly |
| Hollow Moon | 1, 3, 7, 8 | never stumble, and have an engine that you hear climb |
| Wren | 3, 5, 8, 9 | have footsteps, shouts, more foes, and a sky whose bands all move in every frame |
| Brock | 1, 4, 5 | drop twenty boulders smoothly, list your levels by name, and get through a full card |
| Tansy | 1, 6, 7 | show more pictures a second, and have notes that fade like a harp's |

## Done since 2.0

The games asked for these, and use them. They are in D32BASIC's main, but not in a release yet.

| Wanted | Now |
|---|---|
| Effects and music while the program runs, that repeat | `ZXPLAY`, with `R` |
| Noise, for shots and blasts | `S` in a `ZXPLAY` string |
| Speech and other recorded sound | `ZXSAMPLE` |
| Stopping one sound, or asking if it has ended | an empty string, `ZXSAMPLE OFF`, `ZXBUSY` |
| Music that goes on while files are read or written | `ZXPLAY` does. On a KS3 there are very small hiccups while a picture is saved. `TIMER` still stands still while the card is busy |
