# Wren: design

A running game in the manner of Ninja Warrior on the Dragon and the TRS-80 Color Computer, with
its own story, people, art and music. The Marrow King is coming by night. Wren, the
valley's runner, must get to the Grey Tower and light each beacon on the way.

It needs a D32BASIC newer than 2.0, as it uses `ZXPLAY` for music and effects.

## How the original played

Ninja Warrior is by Charles Forsythe, The Programmer's Guild, 1983. We have not run it. This is what
three pages say of it: [L. Curtis Boyle's list](https://lcurtisboyle.com/nitros9/ninjawarrior.html),
[MobyGames](https://mobygames.com/game/27654/ninja-warrior) and
[Giant Bomb](https://giantbomb.com/wiki/Games/Ninja_Warrior).

* The land scrolls by itself, as in Moon Patrol. You jump, and you strike with a kick or a trident.
* Levels are the colours of karate belts. Each brings something new and mixes it with what came before.
* White: rocks to kick to pieces, and holes to jump. Yellow: fires that stand on the ground, to
  jump. Second yellow: fires thrown at you. Later: arrows, other ninjas and rocks piled two high. The last is black.
* A joystick, or keys.

The pages do not say these things, so we chose. Ian can change any of them:

| Not clear | Wren |
|---|---|
| What a hit costs | one of five hearts, then nothing hurts you for a second and a half. The run goes on from there. You get a heart back at each beacon |
| What a hole costs | the same, and you come back over it |
| Whether you can change your speed | you can move back or forward on the screen, for more time or less |
| Kick and trident, or one way to strike | one, with a long staff |
| Whether fires can be struck | on the ground no, in the air yes |
| Rocks piled two high | too high to jump. Strike: the top one drops further on. Then strike it or jump it |
| How long a jump is | it depends on how long you push |
| Scores, bonus, going on after the end | ours, below. You can start from any scene you have reached |

Crows are new: they only hurt you if you jump into them.

## Rules

| | Do | Points |
|---|---|---|
| Rock | strike, or jump | 50 |
| Two rocks | strike, then strike or jump | 50 each |
| Fire on the ground | jump | 30 |
| Hole | jump | 20 |
| Arrow, thrown fire, crow | strike. Or jump the first two, and stay down for a crow | 100, an arrow 150 |
| The King's men | strike before they do | 200 |
| The last of them in a scene, from scene 3 | he takes two blows | 100, then 200 |

A beacon gives 100 for each heart, and 500 for a scene without a scratch. The Grey Tower's gives 2000 more.
The best score and the furthest scene are kept in `WREN.DAT`.

| Scene | | New | Points of ground a frame |
|---|---|---|---|
| 1 | The Low Fields | rocks, holes | 2 |
| 2 | The Mill Lane | fires on the ground | 2 |
| 3 | The Tangle Wood | the King's men | 2.5 |
| 4 | The Hollow Oaks | rocks two high, thrown fires | 2.5 |
| 5 | The High Pass | arrows | 2.5 |
| 6 | The Snow Stair | crows | 3 |
| 7 | The Outer Wall | everything | 3 |
| 8 | The Grey Tower | everything, closer | 3 |

## Controls

| | Stick | Keys |
|---|---|---|
| Jump: let go early for a short one | up, or the second button | Q or up |
| Strike | fire | space or ENTER |
| Hang back, press on | left, right | O and P, or left and right |
| Pause | | H, and H again |

On the title left and right choose the scene, once you have reached a second one.

## What is here

* `WREN.BAS`: the game. `RUN "WREN"`, with all the `.SL2` files in the same folder.
* [make/figures.py](make/figures.py): Wren and the King's men, as jointed figures.
* [make/art.py](make/art.py): makes every `.SL2` file. It needs Python's Pillow and NumPy.
* [test/run.py](test/run.py): plays the game by itself in jnext.
* [test/tear.py](test/tear.py): looks for pictures whose view is cut in the wrong place.
* [test/FIGURE.BAS](test/FIGURE.BAS): times a figure made of sprites against one made with `ZXCOPY`.

Art, words, tunes and effects were all made for this game.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing
beside you.

| Lines | Part |
|---|---|
| 50 to 60 | start |
| 100 to 280 | the main loop |
| 600 to 740 | game over, a beacon reached |
| 900 to 960 | starting an effect or a tune |
| 1000 to 1110 | stick and keys |
| 1300 to 1620 | landing, running, striking, in the air |
| 1700 to 1730 | hurt |
| 2000 to 2270 | what stands on the ground |
| 2300 to 2400 | what flies |
| 2600 to 2790 | the King's men |
| 3000 to 3410 | new land, and reading the scene |
| 3500 to 3950 | jobs that take turns, pause |
| 4500 to 4520 | score and hearts |
| 5000 to 5410 | a new game, setting a scene up |
| 6000 to 6910 | falling, lighting a beacon, the end, waiting for a frame |
| 7000 to 7410 | title and instructions |
| 8000 to 8900 | loading, and the best score |
| 9000 to 9384 | the words, tunes, effects, colours and scenes |

## The land runs, Wren doesn't

Wren stays near the left of the screen, and the land goes by. `W` says how far it has gone. It is all
`ZXTILE` tiles: one `ZXCOPPER 0,ZXSCROLL (W,0),1` moves everything on the ground at once, rocks, fires and
all, however many there are.

The tile map is just as wide as the screen, so the column that leaves on the left is the one that
comes in on the right. Every 8 points line 3000 draws it again as the next bit of land.
`M()` remembers what is in each column, and most of the time it is already right: plain
ground follows plain ground, and nothing needs drawing.

You must not see a column change. So 8 points at each side are covered with black, by four sprites. Their
picture is black in one point out of 16 across, and at eight times the size that is a strip 8 points wide
(line 5370).

## Four speeds in one picture

Far things seem to move slowly. The view behind is one picture in three parts, one above another, and
`ZXCOPPER` gives each part its own scrolling: a sixteenth of the land's speed for the sky, about a fifth for the
middle and three eighths for what is near. Wherever two parts meet, the picture is one plain colour of mist
right across, or you would see the cut. The score stays still in the same way, from line 240 down.

The top part and the land are the Copper's work too, from line 0. A plain `ZXSCROLL` acts at once, wherever the screen
has got to, and sets the scrolling of the picture as well as the tiles. The first Wren used it. Most of the time it
happened above the view, but whenever a frame ran late it came part-way down, and the windmills jumped to where the
sky was for one picture. The Copper only ever changes things at the line you name.

It has a price: the land is seen two frames after `W` moves. So line 170 adds `V+V`, two frames of running, to how
far away things are, and what hits Wren is what you see hit her. [test/tear.py](test/tear.py) goes
through hundreds of pictures and checks that each part has moved as one piece.

## A big figure from small sprites

Wren is 32 points wide and 48 high: six sprites in three rows, head, body and legs. The rows are
drawn so that any body goes with any legs. So she can strike while running, or in the air, without a
picture of each. There are 6 pictures of the body running, 6 of the legs, and only two more bodies for
striking. All of her takes 40 of the 64 sprite pictures.

While she runs line 1400 changes the picture for every 11 points of ground, not every so many frames.
So her feet don't slide, at any speed. `B0()` is how far each step is off the ground.

**Software sprites** (`ZXCOPY`) would do too. One 32 by 48 figure, moved, with a new picture, takes this
much of a frame, by [test/FIGURE.BAS](test/FIGURE.BAS):

| | Core before 3.03 | Core 3.03 |
|---|---|---|
| Six sprites | .31 | .26 |
| `ZXCOPY`: put the view back, then the figure | .38 | .16 |
| `ZXCOPY` where the figure crosses the picture's edge | .56 | .29 |

So on a Next with core 3.03 `ZXCOPY` is quicker, and it has room for hundreds of pictures. For a game with a
still background it is the better way. Here the picture behind her scrolls in three parts at once. A
figure drawn in it would be cut in three, and would have to be drawn again each time a part moves.
Sprites cost nothing in the frames when she doesn't move, and changing only her legs is two
statements.

## A jump that answers at once

`YH` is Wren's height and `VY` her speed, in eighths of a point, so that sums with whole
numbers will do. Each frame adds `VY` to `YH`, and 2 to `VY`, which is gravity (line 140). Four
things make it feel right:

* The jump starts in the frame that you push. There is no crouching first.
* If you let go early the rest of the way up is cut short (line 1080). A full jump is 41 points high, a tap about 18.
* A push up to 7 frames before landing is remembered, in `JB`, and she jumps as she lands. The same goes for
  a strike pressed during a strike, in `SB`.
* You fall only when the middle of Wren is well past the edge of a hole (line 2170).

## Fair hits

What hurts is always smaller than it looks. A rock is 24 points high, and feet 19 points up are over it. A fire's
flames only count up to 15. The staff is the other way: it reaches 60 points, and is out for 10
frames, from the frame that you press.

None of this uses `ZXHIT`. What stands on the ground is in a queue, `QX()`, and only the first one, `OX`,
can matter. So line 170 is one sum, `D=OX-W-X`, how far off it is, and nothing more happens until it is near.

## The scenes are strings

Lines 9310 to 9384 are the scenes. Each letter is 32 points of road:

    ....r.....r......_.....r.....__......r....r

A string is easy to read and to change. Line 3200 takes the next letter when it is time for it. A foe or an arrow
comes towards you, so it reaches you before the ground that it started on does: an arrow meets you about where the
letter four places before it is. Leave four or five dots between things, and run `python3 runner/test/run.py --only STRIKE3`
to see if scene 3 can still be done.

## Jobs that take turns

Not everything has to be done in every frame. Line 200 does one small job a frame: part of the view, the score, the
pause key. When a new column has to be drawn, that is the job, and the others wait. They have a counter
of their own, `J`. The first version used the frame number, and it had a nice bug: at three points
a frame new columns came in exactly the same frames out of every eight, so the score's turn never came.

## Sound

`ZXPLAY` plays while the game goes on. Voices 1 and 2 have a tune that ends in `R`, so it repeats for ever, and voice 3 has
the effects. Every effect starts in line 900: `Q` says how much it matters, and a jump can't cut off a hurt. `S` in the
strings makes noise, for rocks and the staff.

`ZXPALETTE` waits for the next frame while the Copper is on. So line 260 uses it as the wait, and the
fires flicker for nothing.

## How fast it is

In the jnext 1.5.46 emulator, playing each scene to its beacon by itself, striking everything. A picture is late
when its work took more than a fiftieth of a second.

| Scene | Frames | Late, core before 3.03 | Late, core 3.03 |
|---|---|---|---|
| 1 | 2499 | 1.0% | 0.8% |
| 2 | 2499 | 0.7% | 0.5% |
| 3 | 2281 | 2.1% | 1.1% |
| 4 | 2370 | 2.9% | 1.6% |
| 5 | 2332 | 1.6% | 1.1% |
| 6 | 2253 | 1.8% | 0.9% |
| 7 | 2327 | 1.8% | 1.0% |
| 8 | 2381 | 2.6% | 1.3% |

A late picture stays for two fiftieths of a second. It has been played to the end on a KS3 Next.

## Things to change

* How she jumps: the -35 in line 1060 and the 2 in line 140.
* How far the staff reaches: 60 in line 170, 56 in 2350, 54 in 2660. How long it is out: the 11s in lines 1500 to 1540.
* The speed of each scene: line 5340.
* The scenes: lines 9310 to 9384.
* A new pose or another foe: the angles in `make/figures.py`.

## A challenge: make it hard

Wren is easy on purpose. Its first player finished it on the first run. Its dangers come one at a time, and the best runners don't let you off so
lightly: you get over a fire, smash a stacked rock and duck a crow all at once, and have to choose
when to jump, when to strike, and when to hang back or press on. Can you make it do that?

**Start with the strings.** The game can already have three dangers near you at once: what is on the ground, one foe, and one thing in
the air. Only the dots keep them apart. Put these in place of the first strings of scene 6, line 9362, one at a time:

    ....r.n......r.n......r.n......r.n......
    ....2.c......2.c......2.c......2.c......
    ....f...2.c....n....r.c.....f...n.....2.c....f....2.a......

A foe or a crow comes to meet you, so a letter two places after a rock reaches you at about the same time as the rock. Watch the
crow over the stacked rocks: the jump that saves you from one takes you into the other. Our bot, which only ever
does one thing at a time, got through all three without a scratch, so a person can too. It lost every heart
on `f.c`, a crow over a fire. Is there a way through that one?

**Then change the program.** There is only one foe, `FO`, and one thing in the air, `MS`, and a new one takes the place of the old. For
two crows at once, lines 2300 to 2400 need a second set of variables, or arrays. Keep an eye on the time: with a stacked rock and
a foe together, up to 9 pictures in 100 were late on core 3.03, against 1 in the scenes as they are.
