# What D32BASIC needs

What nine games found missing in D32BASIC, most useful first. It is the list to build the "Game Creator" edition from.

Checked on 29 December 2026 against D32BASIC 2.1. What can be tried in a line or two was tried in jnext. The rest comes from the games
and the documentation. Times are for core 3.03, which is a KS3's speed. 2.1 has much of the first list: see [what is done](#done-since-20).

Where a line of BASIC is given for something new, it only shows what a game would like to write. The real
statement may be better in another shape. As always, it should be something a Dragon refuses.

Found something else? Add it here: what is missing, which game, and what you did instead.

## The list

| | Wanted | Who would gain |
|---|---|---|
| [1](#1-more-voices-for-effects) | More voices for effects | Cinder, Brock, Wren, Hollow Moon |
| [2](#2-tunes-that-pause-fade-and-change-speed) | Tunes that pause, fade and change speed | Cinder, Hollow Moon, Tansy, Quiver, Trinket |
| [3](#3-recorded-sound) | Recorded sound: volume, and two at once | Talking Android Attack, Brock |
| [4](#4-scrolling-that-runs-by-itself) | Scrolling that runs by itself | Hollow Moon, Wren |
| [5](#5-groups-of-sprites-and-more-pictures) | Groups of sprites, and more pictures | Wren, Tansy, Brock |
| [6](#6-the-mouse) | A mouse pointer that moves by itself, and clicks that aren't lost | Quiver, Trinket |
| [7](#7-files) | Listing the files, and reading many lines | Brock, Tansy |
| [8](#8-speed) | Many things in one statement, and arrays of whole numbers | Lantern, Quiver, Trinket, Brock, Cinder |

There are also [small things](#small-things), each worth a line or two in several games.

## 1. More voices for effects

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

## 2. Tunes that pause, fade and change speed

* **Pause and go on.** After a pause, Hollow Moon's tune starts from its beginning. Cinder goes on with the next phrase, and Quiver and Trinket
  work out from `TIMER` where they were. "Hold the music" and "go on" would replace all of that.
* **Notes that fade.** Every note is as loud at its end as at its start, like an organ. It is heard most in slow, quiet tunes such as Tansy's. In effects, a dying blast is a row of
  notes with falling volumes. A letter in the string that makes each note die away would do for both.
* **Notes that slide.** A falling shot is now a row of short notes.
* **A tempo that can change** while a tune plays. Cinder's chase gets quicker as the coins run out. It has to start each phrase itself, and
  the change waits up to four seconds.

## 3. Recorded sound

* **A volume for `ZXSAMPLE`.** The balance between speech and effects can only be set by making the files again.
* **Two at once.** Speech and a recorded explosion can't overlap, so Android Attack's blasts are made with `ZXPLAY`. In Brock a thud would cut off a burst, so
  it is left out if anything is playing.
* **Going on while the card is busy,** as `ZXPLAY` now does. A sound pauses until the file is done.
* **Steady speech while much is drawn.** On a KS3, Android Attack's speech stutters a little while one room is swept away for the next (lines 5600 to 5770). Jnext doesn't show it: a
  steady tone had no gaps there. The cause isn't known. To find it on a Next, play a tone with `ZXSAMPLE` and repeat one of `ZXTILE`, `ZXSPRITE` and `ZXPLAY` at a time.

## 4. Scrolling that runs by itself

* **So many points a frame, from the interrupt,** for the tiles or for a band of the picture. If Hollow Moon's loop is late, the land stands still for a moment. That is the
  only thing ever uneven in that game. It is rarer on 2.1: 10 to 17 late frames in a stage of 1,862.
* **A tile map wider than the screen.** On 2.1 a clip window can hide the edges where new tiles are drawn, so this matters less than it did.

## 5. Groups of sprites, and more pictures

* **Groups.** Wren is six sprites, eight with her staff, and a foe is seven. Moving a figure as one would be one statement in place of
  six or more. Since 2.1 that is for the sake of the listing, more than for speed.
* **More pictures.** Wren uses 61 of the 64, and `GET` took a third of a frame when we measured it, so new ones can't be fetched during play. Sprites
  of 16 colours would make room for 128.
* **Sprites that move by themselves** for some frames, so far each time: falling rocks, arrows and shots.

## 6. The mouse

* **A pointer that follows the mouse by itself.** Quiver moves a sprite to `JOYSTK(4),JOYSTK(5)` each time round, so the pointer is only as
  smooth as the loop, and it stops while an arrow bumps.
* **Clicks that wait to be asked for.** `JOYSTK(6)` and `(7)` only say what is down now. In Trinket a quick click while things fall is lost.
* **The wheel.** No game needs it yet.

## 7. Files

`ZXERROR ON` in 2.1 deals with missing files and full cards, and `LOF` then says whether a file is there. What is left:

* **Which files are there?** A program can't find out. Brock's editor has ten places with fixed names for that reason.
* **Reading many lines.** `FLREAD` opens and closes the file for every line. `OPEN "I"` opens it once, but then `ZXLOAD` is `?AO ERROR` until `CLOSE`, so
  a picture can't be loaded part-way through. Tansy packs each room into a few very long lines instead.

## 8. Speed

2.1 made the `ZX` statements two to five times as fast, so these matter much less than they did:

* **Many sprites from arrays,** in one statement: "sprites 1 to n are at `X()`, `Y()`, with pictures `P()`". Brock would use it for twenty falling boulders.
* **Turning and moving many points at once:** for points 1 to n in `X()` and `Y()`, `X=X+A*Y+P` and then `Y=Y-A*X+Q`. In Lantern the whole sky turns, so each star, shot and
  moth does those two sums in every picture. 20 points take .85 of a frame, and 1.22 if each also moves a sprite. With the statement above, a whole sky would be two statements.
* **A list of copies** from arrays, for Trinket's vanishing trinkets and Tansy's figures.
* **Arrays of whole numbers,** quicker to reach. `X(A)=X(A)+Y` is still a third as quick as `X=X+Y`: 111 a frame against 333. Quiver moves its arrows, and Trinket looks for rows of three, in arrays.
* **`ZXHIT` for a range:** does sprite s touch any of sprites a to b, and which? A frame has room for 34 `ZXHIT`s, and each gives only the lowest sprite it touches.

## Small things

* **`ZXPRINT`, `LINE` and `PPOINT` on a named screen,** as `ZXCOPY` has. Quiver changes `PMODE 6,2` and back to draw out of sight.
* **Bigger letters in `ZXPRINT`.** Titles and big numbers are pictures now.
* **`TIMER` that a wait can trust.** `100 IF TIMER<T THEN 100` stops for ever if `TIMER` goes back to 0 meanwhile, as it does after 22 minutes. Four games did that after a long
  pause. `WAIT 20` waits for the next frame, but a loop also has to know when it is late.
* **Waiting for a line of the picture** in one statement. Trinket does it with `100 IF ZXREG(31)<136 THEN 100`, which works, but has to know that the number starts again after 255.
* **`FWRITE` that looks if all of it was written.** It takes the card's word for it. Jnext says yes even when a full card took nothing, so the games look at `LOF`
  afterwards. Whether a real card ever does that is not known.
* **A string of spaces** in `PLAY` or `ZXPLAY` is `?FC ERROR`. An empty one is fine. A Dragon may do the same with `PLAY`: not checked.
* **All 512 colours in a `ZXPALETTE` string,** and one that doesn't stop the Copper from 32 colours on. Hollow Moon's fades go in halves, and finish colour by colour.
* **The sprites' clip window put back after BREAK,** as the others are. A game that sets it (`ZXREG 25`) could cut off the next program's sprites, so none does.
* **`ZXERROR` for `LINE INPUT #-1` past the end,** and for `PRINT #-1` when the file didn't open.

## For later

No game has needed these yet: loading the Next's own sprite, tile and map files, and sprites that change their pictures by themselves.

## Done since 2.0

The games asked for all of these. The first five came before 2.1, the rest with it.

| Wanted | Now |
|---|---|
| Effects and music while the program runs, that repeat | `ZXPLAY`, with `R` |
| Noise, for shots and blasts | `S` in a `ZXPLAY` string |
| Speech and other recorded sound | `ZXSAMPLE` |
| Stopping one sound, or asking if it has ended | an empty string, `ZXSAMPLE OFF`, `ZXBUSY` |
| Music that goes on while files are read or written | `ZXPLAY` does. On a KS3 there are very small hiccups while a picture is saved. `TIMER` still stands still while the card is busy |
| Quicker `ZX` statements | in a frame, 200 sprite moves (42 before), 250 `ZXMAP`s (53), 200 `ZXTILE`s (48), 71 small `ZXCOPY`s (20) and 34 `ZXHIT`s (16) |
| Quicker arrays | 111 sums a frame (67 before) |
| Errors that keep the picture and the `GOSUB`s, and "is there a file?" | `ZXERROR ON`, then `ZXERROR(0)`, for errors with files |
| Which D32BASIC is this? | `ZXVER` is 2.1. In 2.0 it reads as 0 |
| Sprites in other colours | `ZXSPRITE s,(x,y),p,f,b` |
| Copies from boxes partly off the screen | `ZXCOPY` cuts them |
| Voices in step at any tempo, and dotted rests | `ZXPLAY` does both |
| Colours for a string of tiles, and columns of tiles | `ZXTILE (x,y),a$,f,b` and `ZXTILE (x1,y1)-(x2,y2),a$` |
| Many colours in one statement | `ZXPALETTE c,a$` |
| Quicker Copper changes | a new value for something already set is changed in place |
| `ZXSCROLL` that leaves the rest alone, and hidden edges | it does. The documentation gives the `ZXREG` line for a clip window |
| Facts missing from the documentation | all four are there |
