# Making games

## Each game

* Has a folder of its own with everything it needs to run, so it can be copied to
  an SD card as it is: the program (`NAME.BAS`, plain text, CR LF or LF line ends)
  and its data files. Sources of the art and `DESIGN.md` live there too.
* Is for D32BASIC 2.1, and [says so](#before-the-first-line) to someone with an older one. If something can't be done well, do
  the best that can be done and add it to [wanted](wanted.md), with what the game
  needs it for.
* Is written to be read: a `REM` before each part, one idea a line, the main loop
  short and near the top, and a table of the parts in `DESIGN.md`.
* Comes with a how-it-works page (in `DESIGN.md`) for someone who knows a little
  BASIC and has never written a game.
* Plays with a joystick and with keys.
* Shows how to play and which keys to use without being asked, and explains each new thing when it first comes.
* Has our own graphics, sounds and words, or ones we have permission to pass on.
  List those in `CREDITS.md` with who made them and their terms.
* Is finished when it has been played on a real Next.

## Before the first line

Start with this, before any statement that an older D32BASIC doesn't know:

    10 IF ZXVER<2.1 THEN PRINT "THIS GAME NEEDS D32BASIC 2.1":END

An older one takes `ZXVER` for a variable, `ZX`, which is 0.

## Things to watch in the language

* Only the first two letters of a variable's name count, and a name can't have a
  keyword in it (`TO`, `ON`, `OR`, `IF`, `FN` and so on).
* A program line can be 250 characters. A string can be 255.
* `RND(n)` drops the fraction of n: `RND(3.5)` gives 1 to 3.
* `CLEAR` more string space at the start. It is only 200 bytes otherwise.
* Colours 1 to 8 are the Dragon's in PMODE 5 and 6. Leave them out of pictures.
* The card can be full, protected or missing. Save as [shared/SAVE.BAS](../shared/README.md#savebas-lines-8000-to-8150) does,
  with `ZXERROR`, so the game goes on, and say so if it went wrong. `play.py --card full` and `--card protected` try it.
* Any other error, even one that `ERROR GOTO` catches, brings back the text screen and turns tiles and sprites off.
  Put them back with `SCREEN 1` and `ZXTILE ON`.
* `INKEY$` waits before repeating. Use `ZXKEY` for held keys.
* `TIMER` goes back to 0 after 65535, which is 22 minutes. `IF TIMER<T` can then wait for ever, so put it to 0
  at the start of each level and after a pause.
* Fire buttons are `JOYSTK(7)`. `JOYSTK(0)` and `(1)` only give 0, 31 or 63.

## How fast it is

How many of each statement fit in one frame, a fiftieth of a second
([tools/speed](../tools/speed/SPEED.BAS)). The first column is the jnext 1.5.46
emulator, and the second a real KS3 Next. jnext's `--speed` gives the KS3's numbers but
for the three it puts a little higher: 19, 20 and 1.7 for the 32x32 copies and
`PCOPY`. So it is a good guide to speed.

| Statement | Core before 3.03 (jnext) | Core 3.03 (KS3) | D32BASIC 2.1, core 3.03 (jnext) |
|---|---|---|---|
| X=X+Y | 250 | 333 | 333 |
| X(A)=X(A)+Y | 53 | 67 | 111 |
| IF X=Y THEN | 500 | 1000 | 500 |
| MOVE A SPRITE | 33 | 42 | 200 |
| ZXHIT | 13 | 16 | 34 |
| ZXMAP | 42 | 53 | 250 |
| ZXTILE ONE CELL | 37 | 48 | 200 |
| JOYSTK | 83 | 100 | 200 |
| ZXKEY | 45 | 59 | 59 |
| ZXCOPY 16X16 SEE-THROUGH | 11 | 20 | 71 |
| ZXCOPY 32X32 SEE-THROUGH | 7 | 18 | 50 |
| ZXCOPY 32X32 SOLID | 7 | 19 | 56 |
| ZXPRINT 8 LETTERS | 2.7 | 3.3 | 3.3 |
| SHORTEST PLAY | 1 | 1 | 1 |
| PCOPY PMODE 6 | 0.6 | 1.3 | 1.7 |
| ZXPALETTE | 32 | 40 | 48 |
| GOSUB AND RETURN | 500 | 1000 | 500 |

The first two columns are from D32BASIC before 2.1. `IF` and `GOSUB` are too quick to measure well: 500 and 1000 are one step apart.

What that means (the figures below were measured before 2.1, which leaves more room):

* **Never count on the loop taking a certain time.** Tansy's creatures took at least one step each time round, and ran much too fast when 2.1 made the loop quicker.
  Go by `TIMER`, and if it is too early for a step, take none.
* If a loop can overrun, move things by the frames that went by: `S=T:GOSUB 8400:S=T-S`, where 8400 waits for the next frame and puts it in `T`. Then
  [Quiver's](../arrows/DESIGN.md) arrows fly as fast with sixteen in the air as with one.
* Or let the pictures come more slowly when much is going on, and multiply every step by the time the last one took.
  [Lantern](../lightship/DESIGN.md#a-busy-sky) does, and needs nothing special for older cores.
* If only what can be hit is drawn on the picture, and all else is sprites and tiles, one `PPOINT` under a shot says if it
  [hit something](../lightship/DESIGN.md#what-did-the-flare-hit).
* Aim for 25 pictures a second, two frames each. `TIMER` keeps the time:
  `100 IF TIMER<T THEN 100 ELSE T=TIMER+2`. Put `TIMER=0:T=2` at the start of each
  level: it goes back to 0 after 65535, about 22 minutes, and the line would wait for ever.
* The `ZX` statements cost much more than sums. A sprite move costs about as
  much as 8 to 15 sums, so only move what has moved.
* When many things move together, copy them as one block. One `ZXCOPY` of a whole
  256x224 board takes half a frame on 3.03 and 1.3 on an older core; its 56 pieces one by
  one take 4.2 and 9. Put what mustn't move behind the picture, as tiles
  (`ZXTILE ON,0`): [Trinket](../match3/DESIGN.md#falling-quickly) does this.
* Don't look at everything on a map in each step. A thing at rest stays so until something next to it changes, so
  put only the neighbours of a change on a list, and look at the list. In [Brock](../digger/DESIGN.md#many-falling-rocks) that is .04 of a
  frame in place of 2.05, with 2.1 on a KS3.
* Work that takes longer than a frame can be done while the pictures of the last step are shown: keep each list twice,
  one to show and one to write, and change them over ([how](../digger/DESIGN.md#think-while-it-moves)).
* A sprite whose place comes from arrays takes twice as long as one from plain variables, and sums inside the
  statement make it worse still.
* `ZXHIT` is dear, but one costs less than comparing a sprite with ten others. Ask it
  once, and compare positions only when it finds something.
* For words and scores that change during play, make tiles of the letters and
  use `ZXTILE (x,y),a$`: 25 words of 8 letters a frame, against 3. Talking Android Attack's listing shows how.
* `ZXCOPY` cuts boxes at the edges of the screen, but not at a box of your own. If a picture is much wider than the piece you need, cut it
  yourself first: behind a wide tree, Tansy took 1.01 frames without that and .62 with it, on an older core. Draw in the bottom left
  corner of a spare screen, and two edges are cut for nothing.
* Software sprites (`ZXCOPY`) work: about 10 small ones in two frames on an older
  core besides the rest of the game, and about 20 on 3.03. Size matters
  little there. Copying the whole background back with `PCOPY` takes a frame,
  so copy back only the parts that changed.
* 50 pictures a second, one frame each, can be done with five characters. Cinder does it with
  little to decide in most frames, plain variables for what happens every time (`X1` is
  about five times as quick as `X(1)`), and small jobs that take turns. Its
  [how-it-works page](../maze/DESIGN.md#fifty-pictures-a-second) shows how.

## Colours

* **One picture, many colours.** `ZXSPRITE s,(x,y),p,f,b` moves every colour of the picture on by 16 times `b`. So draw the sprite in one block of 16 and
  put its other sets of colours one or more blocks further on. The sprite keeps its block, so it costs nothing in play. [Cinder](../maze/DESIGN.md) has four knights from 6
  pictures and a crest each, [Brock](../digger/DESIGN.md) four sets of creatures, and in [Wren](../runner/DESIGN.md) a coat says how many blows a man takes.
* Nothing else may use the blocks you take. Find some that the title and the backgrounds hardly touch, and no colours need changing back and forth.
* `ZXTILE (x,y),a$,f,b` does the same for words, so one set of letters is enough: [Android Attack](../android/DESIGN.md) writes white, yellow and red with it.
* **Fades:** `ZXPALETTE c,a$` sets many colours at once. With 32 or more it stops the Copper for a frame and bands on the screen jump, so send them in parts of
  less than 32. A string has only 256 of the Next's 512 colours, so finish with `ZXPALETTE c,r,g,b` for each. [Hollow Moon](../shooter/DESIGN.md) does both.

## Files

* Ask `ZXERROR(0)` straight after `OPEN`. If that failed, the next `PRINT #-1` is `?NO ERROR`, which `ZXERROR ON` doesn't catch.
* Reading past the end is caught with `FLREAD` (error 154), but not with `LINE INPUT #-1` (`?IE ERROR`).
* `X=LOF(F$)` leaves `X` as it was if there is an error. Put `X=0` first.
* To change a few letters of a file, write only those: `FWRITE F$,FROM p,FOR n;a$`. If it goes wrong the rest is still safe.

## Sound

`ZXPLAY` and `ZXSAMPLE` play while the program carries on.
[Talking Android Attack](../android/ANDROID.BAS) uses all of this.

| Statement | Frames, core before 3.03 | Core 3.03 |
|---|---|---|
| `ZXPLAY` with 1 note | 0.03 | 0.02 |
| 4 notes | 0.06 | 0.05 to 0.06 |
| 15 notes | 0.16 to 0.20 | 0.14 to 0.16 |
| `ZXSAMPLE n` | 0.04 | 0.03 |
| `ZXBUSY(n)` | 0.02 | 0.02 |

* **Speech costs little.** A sound at 8,000 samples a second slows sums by 5 to 7%. In Android Attack with 16 androids, 1.2% of the loops
  are late with nobody speaking on core 3.03, and 2.0% with speech all the time. On older cores it is 6.7% and 9.2%.
* **Keep effects short.** Eight notes are plenty, and a long string costs more to start.
* **Give each voice a job.** Two voices of music leave one for effects. Android Attack has a
  heartbeat on one, shots on another and the rest on the third.
* **Rank the effects that share a voice.** Number them by how much they matter, and

      970 IF Z>=EQ OR ZXBUSY(3)=0 THEN EQ=Z:ZXPLAY ,,S$(Z)

  A higher one cuts off a lower one, a lower one is left out while a higher one plays.
* **Start every effect with `S`, `T`, `L`, `V` and `O`.** They are kept from one `ZXPLAY`
  to the next, `T` for all the voices, so an effect that leaves one out changes with
  whatever came before it.
* **Music while the card is busy.** The tune plays on while a file is read or written. `TIMER` stands still meanwhile, and recorded sound pauses.
  If a load takes long enough to notice, put up a sign, or it seems like a crash.
* **Look after music that `R` repeats** by asking `ZXBUSY(1)` now and then, and start it if it
  has stopped. A tune that plays once can then use the voice first.
* **Cut a tune into phrases** if it must change speed, or be picked up again later. Start each phrase
  when it is due, at the speed of the moment. [Cinder](../maze/DESIGN.md#music-and-effects) does.
* **Choose tempos at which two voices stay together,** if the game should sound right before 2.1, which keeps them in step at any tempo. There a note lasts a whole number of frames,
  rounded up, so at `T5` two eighths take 14 frames and a quarter 13. With `T1`, notes of `L22`, `L26` and
  `L32` take 12, 10 and 8 frames, and notes of half those numbers exactly twice as long.
* **Start an effect only when the frame has time left,** else in the next one:
  `200 IF SN>0 THEN IF TIMER<T THEN ZXPLAY ,,S$(SN):SN=0`.
* **Speech and memory:** 8,000 samples a second is clear enough and takes 8K a second. Each sound
  takes whole 8K pages, so one of 8,100 bytes takes 8K and one of 8,300 takes 16K. Android
  Attack's eight phrases are 7.5 seconds and take 72K. The pool is about 220K on a Next with
  1 MB and 1,200K with 2 MB, less the program, big arrays, and 48K or 80K each for screens 3
  and 4. So allow about 15 to 20 seconds of speech if the game should run on 1 MB.
* **One recording, several voices:** play it at another rate, `ZXSAMPLE 1,7000` to 9000.
* **Load every sound before play starts,** as speech pauses while the card is read.
* Older versions of D32BASIC have no `ZXPLAY`, so the [first line](#before-the-first-line) checks for 2.1.

`python3 tools/play.py FOLDER --sound DIR` saves what a game sounds like as `.WAV` files, the whole
mix and each chip by itself.

Big figures: one of 32x48, moved and with a new picture, takes this much of a frame
([runner/test/FIGURE.BAS](../runner/test/FIGURE.BAS)):

| | Core before 3.03 | Core 3.03 |
|---|---|---|
| Six sprites side by side | .31 | .26 |
| `ZXCOPY`: put the background back, then the figure | .38 | .16 |

So with core 3.03 software sprites are quicker for big figures, and have room for many more pictures. Use them where the
background keeps still. Over a picture that scrolls, above all one that the Copper scrolls in bands, use sprites:
[Wren](../runner/DESIGN.md) says why. `ZXSPRITE p,(x,y),GET` manages only about 3 a frame, so pictures can't be changed during play.

A trap in a loop with jobs that take turns: don't choose the job by the frame number if something else that comes
round regularly can take its place, or some jobs may never get their turn. Count the jobs instead.

Another, when the Copper scrolls a picture in bands: use `ZXCOPPER 0,ZXSCROLL` for the top band and the tiles as well. A plain
`ZXSCROLL` acts at once, on both layers. In a frame that runs late it cuts the picture part-way down.
[runner/test/tear.py](../runner/test/tear.py) finds such pictures.

* **Do sums before a `ZX` statement, not in it.** Sums become machine code the first time they run. A `ZX` statement is
  read again every time, numbers and names too, and is slow to make whole numbers of fractions. In frames, on an
  older core and with `--speed`:

  | | Older | 3.03 |
  |---|---|---|
  | `Q=ZXMAP(X*.125,Y*.125)` | .18 | .15 |
  | `C=INT(X*.125):R=INT(Y*.125):Q=ZXMAP(C,R)` | .05 | .04 |
  | `C=X/8` | .018 | .014 |
  | `C=X*.125` | .007 | .006 |

  `ZXSPRITE` with a position that isn't whole is as slow. In `ZX` statements and strings, variables
  that the program used first are found first, so use the busy ones once at the very start.
* **Scrolling:** a tile map as wide as the screen, `ZXSCROLL (X,0),1`, and a clip window that hides the column being
  drawn at each side. `SCREEN` and `ZXTILE ON` open the tiles' window again, so set it after them. Hollow Moon's [how-it-works page](../shooter/DESIGN.md#land-without-end) has it all. While the Copper runs, each `ZXSCROLL`
  costs about .05 of a frame, and a little more for each change in the Copper's list.
* Shade a picture that scrolls in whole rows, not in a chequered pattern. A pattern of single points looks the same moved
  one point left as one right, and seems to run backwards, or to flicker. Hollow Moon's did, on a KS3.
* A frame that took too long should wait for the start of the next one before it scrolls, or the picture breaks in two.

* **Stay clear of the TV.** If a big part of the picture changes while it is being drawn, you see the top of the old one and the bottom of the new.
  `ZXREG(31)` is the line being drawn, 0 at the top in PMODE 6. A frame has 312 lines at 50 Hz, and `TIMER` changes at about line 280. The number only has 8 bits, so lines 256 to 311
  read as 0 to 55. Copying a board of 256x224 takes about 140 lines on core 3.03, and there are only 88 from its bottom to its top. So
  [Trinket](../match3/DESIGN.md) copies it in two halves, each when the TV is past it.

## Testing

    sh tools/setup.sh                                  # once
    python3 tools/play.py android --shot 500,1500      # run it, take pictures
    python3 tools/play.py android --script moves.jds   # with a joystick
    python3 tools/play.py android --speed              # as core 3.03
    python3 tools/tunes.py                             # every tune of Quiver and Trinket, to its end

Each game has tests of its own, `FOLDER/test/run.py`, in which a pilot plays it. [Android Attack's](../android/test/run.py) is a good one to start from.

`play.py` prints what BASIC prints and fails if there was an error. Look at the
pictures: a program can run without errors and still look wrong. Run both with
and without `--speed`. The emulator can't tell you how it sounds or feels, so a
game's last check is on a real Next.
