# Making games

## Each game

* Has a folder of its own with everything it needs to run, so it can be copied to
  an SD card as it is: the program (`NAME.BAS`, plain text, CR LF or LF line ends)
  and its data files. Sources of the art and `DESIGN.md` live there too.
* Is for D32BASIC 2.0 as released. If something can't be done well in 2.0, do
  the best that can be done and add it to [wanted](wanted.md), with what the game
  needs it for.
* Is written to be read: a `REM` before each part, one idea a line, the main loop
  short and near the top, and a table of the parts in `DESIGN.md`.
* Comes with a how-it-works page (in `DESIGN.md`) for someone who knows a little
  BASIC and has never written a game.
* Plays with a joystick and with keys.
* Has our own graphics, sounds and words, or ones we have permission to pass on.
  List those in `CREDITS.md` with who made them and their terms.
* Is finished when it has been played on a real Next.

## Things to watch in the language

* Only the first two letters of a variable's name count, and a name can't have a
  keyword in it (`TO`, `ON`, `OR`, `IF`, `FN` and so on).
* A program line can be 250 characters. A string can be 255.
* `RND(n)` drops the fraction of n: `RND(3.5)` gives 1 to 3.
* `CLEAR` more string space at the start. It is only 200 bytes otherwise.
* Colours 1 to 8 are the Dragon's in PMODE 5 and 6. Leave them out of pictures.
* `INKEY$` waits before repeating. Use `ZXKEY` for held keys.
* Fire buttons are `JOYSTK(7)`. `JOYSTK(0)` and `(1)` only give 0, 31 or 63.

## How fast it is

How many of each statement fit in one frame, a fiftieth of a second
([tools/speed](../tools/speed/SPEED.BAS)). The first column is the jnext 1.5.46
emulator, and the second a real KS3 Next. jnext's `--speed` gives the KS3's numbers but
for the three it puts a little higher: 19, 20 and 1.7 for the 32x32 copies and
`PCOPY`. So it is a good guide to speed.

| Statement | Core before 3.03 (jnext) | Core 3.03 (KS3) |
|---|---|---|
| X=X+Y | 250 | 333 |
| X(A)=X(A)+Y | 53 | 67 |
| IF X=Y THEN | 500 | 1000 |
| MOVE A SPRITE | 33 | 42 |
| ZXHIT | 13 | 16 |
| ZXMAP | 42 | 53 |
| ZXTILE ONE CELL | 37 | 48 |
| JOYSTK | 83 | 100 |
| ZXKEY | 45 | 59 |
| ZXCOPY 16X16 SEE-THROUGH | 11 | 20 |
| ZXCOPY 32X32 SEE-THROUGH | 7 | 18 |
| ZXCOPY 32X32 SOLID | 7 | 19 |
| ZXPRINT 8 LETTERS | 2.7 | 3.3 |
| SHORTEST PLAY | 1 | 1 |
| PCOPY PMODE 6 | 0.6 | 1.3 |
| ZXPALETTE | 32 | 40 |
| GOSUB AND RETURN | 500 | 1000 |

What that means:

* Aim for 25 pictures a second, two frames each. `TIMER` keeps the time:
  `100 IF TIMER<T THEN 100 ELSE T=TIMER+2`. Put `TIMER=0:T=2` at the start of each
  level: it goes back to 0 after 65535, about 22 minutes, and the line would wait for ever.
* The `ZX` statements cost much more than sums. A sprite move costs about as
  much as 8 to 15 sums, so only move what has moved.
* When many things move together, copy them as one block. One `ZXCOPY` of a whole
  256x224 board takes half a frame on 3.03 and 1.3 on an older core; its 56 pieces one by
  one take 4.2 and 9. Put what mustn't move behind the picture, as tiles
  (`ZXTILE ON,0`): [Trinket](../match3/DESIGN.md#falling-quickly) does this.
* `ZXHIT` is dear, but one costs less than comparing a sprite with ten others. Ask it
  once, and compare positions only when it finds something.
* For words and scores that change during play, make tiles of the letters and
  use `ZXTILE (x,y),a$`: 25 words of 8 letters a frame, against 3. Talking Android Attack's listing shows how.
* Software sprites (`ZXCOPY`) work: about 10 small ones in two frames on an older
  core besides the rest of the game, and about 20 on 3.03. Size matters
  little there. Copying the whole background back with `PCOPY` takes a frame,
  so copy back only the parts that changed.
* `PLAY "T255L255..."` is the shortest sound. It ends with the frame, so it takes what is
  left of this frame and no more. Play one in place of the loop's wait, if there is
  time left, and an effect is a row of them, one each time round the loop. This works
  even in a loop of one frame.
* 50 pictures a second, one frame each, can be done with five characters. Cinder does it with
  little to decide in most frames, plain variables for what happens every time (`X1` is
  about five times as quick as `X(1)`), and small jobs that take turns. Its
  [how-it-works page](../maze/DESIGN.md#fifty-pictures-a-second) shows how.
* Music with `ZXPLAY`, in D32BASIC newer than 2.0, as [Cinder](../maze/DESIGN.md#music-and-effects) does it:
  * A tune that must change speed, or be picked up again, is best cut into short phrases. Start each when it is due.
  * A note lasts a whole number of frames, rounded up, so at some tempos two voices drift apart. Choose lengths
    that come out even: with `T1`, `L22`, `L26` and `L32` are 12, 10 and 8 frames, and half of each is twice as long.
  * Start an effect only when the frame has time left, else in the next one. Nobody hears the difference.

## Testing

    sh tools/setup.sh                                  # once
    python3 tools/play.py android --shot 500,1500      # run it, take pictures
    python3 tools/play.py android --script moves.jds   # with a joystick
    python3 tools/play.py android --speed              # as core 3.03

`play.py` prints what BASIC prints and fails if there was an error. Look at the
pictures: a program can run without errors and still look wrong. Run both with
and without `--speed`. The emulator can't tell you how it sounds or feels, so a
game's last check is on a real Next.
