# Tansy: The Bell Under the Hill

A small adventure in painted rooms, seen from a corner. The bell under the hill has rung for a thousand
years and kept the wood awake. Now it has stopped, and everything is nodding off. Tansy goes to find out why.
There is nothing to fight. `RUN "TANSY"`.

There are twelve rooms: a cottage, six in the wood, and five under the hill.

It needs D32BASIC 2.1, and line 10 says so on an older one.

## Rules

* Where a bubble shows, SPACE talks, looks, or uses what you carry. Some things happen just by walking there.
* **A huno** goes to and fro on one line, half as fast as you. If it touches you, you doze off, and wake where you came
  into the room. You lose nothing.
* **A glim** is a moth, slower than you. It comes after you when you are near, but it would rather have a lamp: light one.
* **A grumm** stares, then runs along its line at whoever is on it. Step aside, or find out what would calm it.
* Nothing can reach you where you come into a room.
* Your place is kept each time you enter a room and each time something changes, in `TANSY.SAV`. The title offers to go on from there. If the card is full or protected, the panel says so, and you play on.

| | Joystick | Keys |
|---|---|---|
| Walk | stick | arrows or QAOP. Two together go along the paths, 2 across and 1 down |
| Talk, look, use, next page | fire | SPACE or ENTER |
| How to play, title, all sound, tune | | H, M, S, T |

## Where things are in TANSY.BAS

| Lines | |
|---|---|
| 100-210 | the main loop: move, draw, one creature, one place, wait |
| 1000-1290 | keys and stick, and walking, with sliding along things |
| 2000-2420 | draw one figure, or take it away |
| 3000-3225 | creatures: a huno, a glim, a grumm |
| 3300-3750 | places, bubbles, what happens there, and being caught |
| 4000-4750 | title, panel, talk, how to play |
| 5000-5810 | read a room, show it, and change it |
| 6100-6290 | the end, and ringing the bell |
| 6300-6430 | which tune to play |
| 6000, 8000-8150 | keep your place ([shared](../shared/README.md)) |
| 8200-8630 | sound (shared) |
| 9000-9120 | set up |
| 9130-9250 | the tunes |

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

**Over the edge.** The piece can hang over the edge of the screen, and others can hang over the edge of the piece. Since D32BASIC 2.1 `ZXCOPY`
copies only what is on both screens, so numbers below 0 or past the far edge are fine. Before, the program had to cut every box itself:

    2010 U=X-18:IF U<0 THEN U=0 ELSE IF U>284 THEN U=284
    2020 V=Y-41:IF V<0 THEN V=0 ELSE IF V>160 THEN V=160
    ...
    2210 K=PF(J):SX=HX(K):SY=HY(K):A1=XF(J)-12-U:B1=YF(J)-37-V:A2=23:B2=39
    2220 IF A1<0 THEN SX=SX-A1:A2=A2+A1:A1=0
    2230 IF B1<0 THEN SY=SY-B1:B2=B2+B1:B1=0
    2240 IF A1+A2>35 THEN A2=35-A1
    2250 IF B1+B2>47 THEN B2=47-B1
    2260 IF A2>=0 THEN IF B2>=0 THEN S2=SX+A2:S3=SY+B2:B1=B1+208:ZXCOPY 4,(SX,SY)-(S2,S3) TO 3,(A1,B1),0
    ...
    2310 K=Q-65:A1=X1(K):B1=Y1(K):A2=X2(K):B2=Y2(K):IF A1<U THEN A1=U
    2320 IF B1<V THEN B1=V
    2330 IF A2>U2 THEN A2=U2
    2340 IF B2>V2 THEN B2=V2

Now it is one line for each figure (2220). As the piece is never pushed back from an edge, the figure is always at the same place in it, which saves
sums too. The spare corner is chosen for this: it is at the bottom left of screen 3, so the screen's own edges cut off what sticks out to the left and below.
Three cuts are still ours, because `ZXCOPY` knows the edges of the screen, not of the game:

* at the top of the spare corner, as the picture of the room is just above it (2210, 2310)
* at the foot of the room, as the panel is just below it (2010, 2410)
* at the right of a box of the front (2315). Nothing would be spoilt there, but a box can be 270 points wide, and copying all of it was slow:
  1.01 pictures' time in place of .62 on an older core.

**Time.** `TIMER` counts frames, 50 a second. The loop measures how many frames each picture took, and moves that
much further in the next. So an older core shows fewer pictures, but everybody walks as fast.

**Things that happen.** The whole story is a row of flags, `FL`, each 0 or 1. Numbers 1 to 16 are things you
carry. A place in a room has a list of rules, such as "needs the key: open the door", and the first that fits is the one that holds.
So all the story is in the rooms' files, and there is none in the program.

**Changes.** If a flag changes what a room looks like, the changed piece of picture waits on the bottom rows of screen 2, and is copied
in when the flag is set (line 5600).

**Music.** All of it comes from one song, *Suo Gân*, an old Welsh lullaby. It was first printed around 1800, and nobody knows who made
it. The sleeping wood has only bits of it, with a slow, soft harp between them: real rests sounded as if the music had broken. When the brook runs again there is a harp under it. When old Wil
wakes, it is a dance. Under the hill it is low and in a minor key. The ringers' tune, which calms the grumm, is the song itself on a
flute. At the end all three voices play it. Each tune is made of phrases, `P$`, that `X` plays, so the same notes are written only once.

**Music while loading.** The tune plays on through a change of room. D32BASIC 2.1 sees to that by itself.

**A bad card.** With `ZXERROR ON`, trouble with a file doesn't stop the program: the shared line 8110 tries to save, and `SJ$` says what went
wrong, if anything did. Line 4120 shows it in the panel, in place of the keys. The next save tries again. Your place is still in `SV$`,
so if you go to the title and back, line 4010 takes it from there and not from the card. It is lost only when you switch off. If the card can't be read at the start, the title says so (4022) and you can begin anyway.

![The panel on a full card, and on a protected one](test/bad-card.png)

**A pause that is meant.** A sudden silence and a still picture look like a crash. So the dark closes in from the edges
(5430), the new room's name comes up, and Tansy walks on the spot. Nothing can move during a read, so line 5480 gives her one step
between two reads. `FLREAD` opens the file again for every line, up to 94 times a room, so the lines are now few and as long as a string can be:
14 to 20 a room.

**The bell** is `CLOCH.WAV`. `make/cloch.py` makes it from eleven plain tones, each fading at its own speed. It is in G, like the
tunes. It takes 32K, and if there is no room for it the game goes on without it (line 34). On screen the bell has three pictures: hanging straight, which is
the room itself, and both ends of its swing, on screen 4 with what is behind them.

### What it costs

In jnext, playing the whole story: on core 3.03, 3 of 4,110 pictures were late, by a frame or two, and on older cores 25 of 3,043 (39 of 2,990 before
`ZXCOPY` did the cutting). An empty room runs at 50 pictures a second and one with a creature at 25.

Drawing Tansy once (line 2000), in frames of 1/50 second, with the cutting done by hand and by `ZXCOPY`:

| | Older core, by hand | `ZXCOPY` | Core 3.03, by hand | `ZXCOPY` |
|---|---|---|---|---|
| in the open | .44 | .43 | .15 | .14 |
| at the left edge | .51 | .35 | .31 | .13 |
| behind a tree | .64 | .62 | .23 | .21 |
| a creature beside her | .65 | .62 | .28 | .24 |
| both | .81 | .79 | .33 | .30 |

More timings are with the [experiment](trial/README.md).

## Make a room of your own

The rooms are written in [make/rooms.txt](make/rooms.txt). This is a whole room:

    room 13 | The clearing
      ground wood
      path 15 -10,184 160,150
      put oak 172 88
      put rock 240 170
      drop gem 200 160
      exit 0 168 15 199 to 2 at 290 158 facing left
      start 30 184 facing right
      when gem
        take gem
      huno 120 120 to 200 160
      spot 184 148 216 172 auto
        unless gem sets gem : You find a red gem.

* Points are counted from the top left, 0 to 319 and 0 to 207. A thing stands at the point where it touches the ground.
* `put` takes any picture in `art`, and `hang` one on a wall, with how high. `ground` is `wood`, `cottage` or `hall`. `water` is written like `path`: how wide, then where it goes.
* `shut` and `clear` close and open a part of the map, `x1 y1 x2 y2`.
* `door x y up to 2 at 72 114 facing down-right` is a way out only along the foot of a wall, so you must walk right up to it.
* `when` a flag is set, `put`, `take`, `swap`, `shut` and `clear` change the room.
* A huno walks straight across, or along the paths, 2 across for 1 down.
* `glim 104 132 range 96 lamp lamp-glade 232 140` has a home, how far it looks, and the flag and place of its lamp.
  `grumm 236 140 range 130 calm calm 282 156` has the same, but for where it curls up when the flag is set.
* A `spot` is a box and its rules. A rule has `needs`, `unless`, `sets` and `clears`, each with names of flags, then `:` and what is said.
  `+` starts another page. `*play*` at the start of a page plays the ringers' tune, and `*ring*` rings the bell. `auto` needs no button, and `bubble x y` says where the bubble goes.
* New flags are named at the top of the file: `items` can be carried, `events` can't.

Give some other room an `exit` to the new one, and then

    python3 adventure/make/rooms.py --look build/rooms

makes the game's files and pictures of each room and its map. It needs Python with Pillow and numpy. It also plays every order in which things can be
done, and stops if you could get stuck, if a room can't be reached, or if a creature can reach you where you come in. It says too where a thing
might be drawn in front of you by mistake, because two boxes of the front overlap. Moving one of the two a little helps.

At most: 111 boxes, 60 changes, 9 ways out, 12 spots, 40 pages of talk and 3 creatures in a room.
Nobody may walk in the top 42 points, as the figures need room to stand up in.

## The files

`Tnn.SL2` and `TnnF.SL2` are a room and its front, and `Tnn.TXT` its map, ways out, places and talk, several to a line: things of one length side by side, and others with their length in front. `TANSYART.SL2` has the figures,
`TANSYTTL.SL2` the title and `TANSY.PAL` the colours. `make/parts.py` cut the pictures in `art` out of the packs in [CREDITS](CREDITS.md),
`make/draw.py` drew the cottage, the creatures, the lamps and the bell, and `make/title.py` the title. The packs aren't needed to change a room.

**The art isn't under the MIT licence** of the rest. See [CREDITS](CREDITS.md).

## Testing

    python3 adventure/test/run.py

plays the story from start to end at the speeds of both cores, gets caught by each creature, leaves and comes back, presses right up
against a door, tries it without the key, and plays on while `TIMER` goes back to 0, as it does every 22 minutes.
It does the same with a card that is full, and one that is protected. It also plays each tune to its end and checks that its voices finish together.

## The Welsh in it

The Dragon was made in Wales, so there is a little Welsh, and what it means is always clear from the talk.

| | |
|---|---|
| cloch | bell. Cloch is the name of the one under the hill |
| Cloch dan y bryn | the bell under the hill, as in the title |
| huno | to sleep, in a slightly poetic way |
| Mam-gu | Gran, as they say in the south |
| bore da | good morning |
| nos da | good night |
| Suo Gân | lullaby: the song that all the music comes from |
| diolch | thank you |
| Botymau Euraid | golden buttons: the tansy, the flower. So Tansy has them on her shirt |

