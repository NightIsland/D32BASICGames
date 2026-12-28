# Tansy: The Bell Under the Hill

A small adventure in painted rooms, seen from a corner. The bell under the hill has rung for a thousand
years and kept the wood awake. Now it has stopped, and everything is nodding off. Tansy goes to find out why.
There is nothing to fight. `RUN "TANSY"`.

**So far there are three rooms and one task**: the cottage, the wood, and the door in the hill. Twelve rooms are planned.

It runs on D32BASIC 2.0, without sound. With a newer one, which has `ZXPLAY`, there are sound effects.

## Rules

* Where a bubble shows, SPACE talks, looks, or uses what you carry. Some things happen just by walking there.
* **A nod** goes to and fro on one line, half as fast as you. If it touches you, you doze off, and wake where you came
  into the room. You lose nothing.
* Your place is kept each time you enter a room and each time something changes, in `TANSY.SAV`. The title offers to go on from there.

| | Joystick | Keys |
|---|---|---|
| Walk | stick | arrows or QAOP. Two together go along the paths, 2 across and 1 down |
| Talk, look, use, next page | fire | SPACE or ENTER |
| How to play, title, sound | | H, M, S |

## Where things are in TANSY.BAS

| Lines | |
|---|---|
| 100-210 | the main loop: move, draw, one creature, one place, wait |
| 1000-1290 | keys and stick, and walking, with sliding along things |
| 2000-2360 | draw one figure |
| 3000-3060 | a nod |
| 3300-3740 | places, bubbles, what happens there, and being caught |
| 4000-4750 | title, panel, talk, how to play |
| 5000-5810 | read a room, show it, and change it |
| 6000, 8000-8110 | keep your place ([shared](../shared/README.md)) |
| 8200-8630 | sound (shared) |
| 9000-9120 | set up |

## How it works

**Four screens** of `PMODE 6`, 320x256 in 256 colours. Screen 1 is on show. Screen 3 is the room with nobody in it. Screen
2 is the *front*: only the things you could walk behind, on nothing. Screen 4 has all the figures, side by side.

**A hidden map.** The Next's tile map has a character for each 8x8 points. We fill it, but never show it. `ZXMAP`
tells us what is under Tansy's feet: `#` can't be walked on, `.` is open, a figure is a way out, and a letter
means "you are behind something, and box A, or B, of the front covers you".

**Drawing somebody (line 2000).** Copy the piece of empty room round the figure to a spare corner of screen 3. Copy the figure over it, leaving
out colour 0. If the map gave a letter, copy that box of the front over that. Then copy the finished piece to the screen. What is
on show is never half drawn, so nothing flickers. The piece is a bit bigger than the figure, so it also wipes where she was.
Others who are close by are drawn into the same piece, those with higher feet first.

**Time.** `TIMER` counts frames, 50 a second. The loop measures how many frames each picture took, and moves that
much further in the next. So an older core shows fewer pictures, but everybody walks as fast.

**Things that happen.** The whole story is a row of flags, `FL`, each 0 or 1. Numbers 1 to 16 are things you
carry. A place in a room has a list of rules, such as "needs the key: open the door", and the first that fits is the one that holds.
So all the story is in the rooms' files, and there is none in the program.

**Changes.** If a flag changes what a room looks like, the changed piece of picture waits on the bottom rows of screen 2, and is copied
in when the flag is set (line 5600).

### What it costs

In jnext, playing the whole story: on core 3.03, 4 of 517 pictures were late. An empty room runs at 50 pictures a second and
one with a creature at 25. On older cores more than half take a frame or two longer. More timings are with the [experiment](trial/README.md).

## Make a room of your own

The rooms are written in [make/rooms.txt](make/rooms.txt). This is a whole room:

    room 4 | The clearing
      ground wood
      path 15 -10,184 160,150
      put oak 172 88
      put rock 240 170
      drop gem 200 160
      exit 0 168 15 199 to 2 at 290 158 facing left
      start 30 184 facing right
      when gem
        take gem
      nod 120 120 to 200 160
      spot 184 148 216 172 auto
        unless gem sets gem : You find a red gem.

* Points are counted from the top left, 0 to 319 and 0 to 207. A thing stands at the point where it touches the ground.
* `put` takes any picture in `art`. `ground` is `wood` or `cottage`. `water` is written like `path`: how wide, then where it goes.
* `shut` and `clear` close and open a part of the map, `x1 y1 x2 y2`.
* A nod walks straight across, or along the paths, 2 across for 1 down.
* A `spot` is a box and its rules. A rule has `needs`, `unless`, `sets` and `clears`, each with names of flags, then `:` and what is said.
  `+` starts another page. `auto` needs no button, and `bubble x y` says where the bubble goes.
* New flags are named at the top of the file: `items` can be carried, `events` can't.

Give some other room an `exit` to the new one, and then

    python3 adventure/make/rooms.py --look build/rooms

makes the game's files and pictures of each room and its map. It needs Python with Pillow and numpy. It also plays every order in which things can be
done, and stops if you could get stuck, or if a room can't be reached. It says too where a thing
might be drawn in front of you by mistake, because two boxes of the front overlap. Moving one of the two a little helps.

At most: 111 boxes, 30 changes, 9 ways out, 12 spots, 40 pages of talk and 3 nods in a room.
Nobody may walk in the top 42 points, as the figures need room to stand up in.

## The files

`Tnn.SL2` and `TnnF.SL2` are a room and its front, and `Tnn.TXT` its map, ways out, places and talk, in lines with everything at a fixed place. `TANSYART.SL2` has the figures,
`TANSYTTL.SL2` the title and `TANSY.PAL` the colours. `make/parts.py` cut the pictures in `art` out of the packs in [CREDITS](CREDITS.md),
`make/draw.py` drew the cottage and the nod, and `make/title.py` the title. The packs aren't needed to change a room.

**The art isn't under the MIT licence** of the rest. See [CREDITS](CREDITS.md).

## Testing

    python3 adventure/test/run.py

plays the story from start to end at the speeds of both cores, gets caught, leaves and comes back, and tries things in the wrong order.
