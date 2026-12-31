# Lantern: design

A battle in the manner of the starship games of the 1980s in which your ship stays in the middle of the screen and the whole sky turns round
it. Its story, characters, art, rules and music are its own. You keep a lightship. Boats are lost in the dark, and moths want your light.

## Rules

* Sail over a lost boat to bring it in. Green signs at the edge of the screen point to the boats, and red dots to the moths.
* Your light is your life. A moth that touches you, or its dust, takes some of it. It comes back slowly by itself, a boat brings 15 and a moth you hit 3.
* Flares cost a little light, and so does the lamp while it is on.
* A dusk moth is only two red eyes in the dark, and a flare goes through what you can't see. In the light of the lamp, or very
  near, you see all of it. The lamp also slows it.
* All boats in, and the watch is kept. There are five watches. In the fifth the queen must be beaten as well, and then it is morning.
* A boat is 500 points, a grey moth 50, a dusk moth 150, the queen 2000, and what is left of your light five for each hundredth.
* The best score is kept on the SD card, in `LANTERN.DAT`.

## Controls

| | Keys | Joystick |
|---|---|---|
| Turn | left and right, or O and P | left and right |
| Faster, slower | up and down, or Q and A | up and down |
| Flare | space | fire |
| Lamp | ENTER | second fire |

H is hold, S all sound, T the tune.

## What is here

* `LANTERN.BAS`: the game. `RUN "LANTERN"`, with the four pictures in the same folder. It needs D32BASIC 2.1, and line 10 says so to an older one.
* [make/art.py](make/art.py): draws all four pictures. It needs Python's Pillow, and the DejaVu font for the title.
* [test/run.py](test/run.py): a pilot plays the game by itself in jnext.

Art, words, tunes and sounds were all made for this game. Loading, saving and the start of each sound are in [shared](../shared/README.md) parts.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing beside you.

| Lines | Part |
|---|---|
| 50 to 70 | start |
| 100 to 230 | the main loop |
| 1000 to 1330 | stick and keys, a flare, the lamp |
| 2000 to 2495 | the stars |
| 3000 to 3190 | moths and boats: move, draw, touch |
| 3600 to 3890 | your flares, and the moths' dust |
| 4000 to 4310 | what a moth does next |
| 4500 to 4720 | something touches you, a moth bursts, light is lost |
| 5000 to 5600 | small jobs that take turns |
| 6000 to 6990 | a new game, a watch, its end, the morning, the best score |
| 7000 to 7080 | title and instructions |
| 8000 to 8630 | shared parts: saving and sound |
| 9000 to 9595 | pictures, tables, tunes, and the stars' first places |

## The sky turns, not the ship

The ship is four sprites that never move. When you turn right, everything else goes round it to the left. So each thing keeps its place as `X` and `Y`, how far it
is from the ship, right and down, and in every picture that place has to turn.

The schoolbook way needs `SIN` and `COS` and four multiplications. This needs two:

    X=X+A*Y
    Y=Y-A*X

`A` is how far you turned. The second line uses the *new* X, and that matters: with the old one, everything would creep outwards a little each time. This way
things stay on their circle for ever. It is a very slightly squashed circle, and nobody can see that.

Then the ship's speed is added to `Y`, as sailing ahead looks the same as everything else coming down the screen.

## Why 32 pictures of each moth?

Because the sky turns, you see a moth from every side, all the time. Half of its turning is your own: hold a key, and every moth on the screen goes round together, smoothly. With 8 ways
each picture has to do for 45 degrees, and a moth would stand still and then jump while the stars behind it glide. With 32 a step is 11 degrees, and it looks like turning.

Couldn't fewer be drawn, and the rest made by turning and mirroring? With hardware sprites, yes, and it was the other good way to do it. Draw the 8 ways from up to nearly
right, and quarter turns make the other 24. Mirror them as well, and 5 pictures are enough. What it comes to, with 64 sprite pictures to spend:

| A moth 32 points wide is 4 sprites | Sprite pictures |
|---|---|
| 8 ways, turned | 32 for each place of its wings |
| 5 ways, turned and mirrored | 20 for each place of its wings |
| The grey moth, with two places, and the dusk moth, with one, 5 ways each | 60, and then come the ship, the boats and the queen |

So it doesn't fit at this size. With moths 16 points wide it would, easily: 5 pictures in place of 20. That would be a game of smaller, quicker moths, and
nothing to wipe out. Two more things spoke for copies:

* **The light.** All the moths are lit from the top left of the screen. Turn or mirror a picture, and its light comes from another side.
* **There is room.** `ZXCOPY` can't turn or mirror, so all 32 ways must be drawn, but they fit on the spare screens 3 and 4. More pictures cost memory, not time.

32 was a choice made at the start, not the result of trying 8 and 16 first. With 16 there would be room for another kind of moth. To see the
difference, put `Q=INT(Q/4)*4` before `P=Q` in line 3070 for 8 ways, or `INT(Q/2)*2` for 16.

`H(I)` is the way a moth faces in the world, and `PH` the way you face, both 0 to 32. The picture to show is the difference (line 3020). The same number finds the way to
move in the tables `SN()` and `CS()`.

## Sprites for small things, copies for big ones

The Next's own sprites are quicker to move and never need wiping out, so why not use them for the moths?

* A sprite is 16 points wide, so a moth takes four, and there is room for only 64 sprite pictures. One kind of moth with 5 ways and two places of its wings needs 40.
  There are three kinds, and boats.
* On a KS3 a copy is cheap: a picture of 32x32 takes about a fortieth of a frame. On an older core it takes a tenth.
* What is copied is really in the picture, and that turned out to be [very useful](#what-did-the-flare-hit).

So stars, flares, dust and signs are sprites. Moths, boats and bursts are copies. As a copy has to be wiped out again, there are two screens: one is shown while the other is
drawn. `EX()` and `EY()` remember what was drawn on each, and line 130 copies an empty square over it.

## What did the flare hit?

The usual way is to compare each flare with each moth: up to 6 times 5, in every picture. But only moths, boats and bursts are drawn on the screen. Everything else is sprites and tiles.
So line 3640 asks with `PPOINT` what colour is under the flare. If it is 0, there is nothing, and that is all. Only if there is something does line 3650 look which moth it is.

And it gave the game its best rule for nothing. In the dark a dusk moth is drawn as two eyes, so a flare finds nothing where the rest of it is, and flies on. You can't hit what you can't see.

## A busy sky

The first version made every step the same size and hoped to be ready in two frames. With few moths it was. With five moths, dust and flares it took three or four, and the whole
game went into slow motion.

Making it quicker helped only a little. What cured it was line 200. It measures how long the last picture took, `DT`: 1 for two frames, 1.5 for three. Everything that moves multiplies its step
by that. So a busy sky has fewer pictures, but nothing slows down. Past three frames it does slow, as steps that are too big would let a star jump further than a sprite may go.
An older core just has more pictures of three frames. The game has no special lines for it.

What each part takes, on core 3.03, in frames:

| | |
|---|---|
| 18 stars | .73 |
| 5 moths, all in sight | 1.05 |
| wiping them out | .22 |
| 6 flares | .64 |
| 8 specks of dust | about .6 |
| the small jobs | .21 |

## How a moth thinks

Every fourth picture (line 3040), and it needs only two answers: is the ship to my right or my left, and is it in front of me? Two short sums in line 4030 give both,
with no angles. More than 0 in `J` is right. It turns a little that way.

If it did only that it would sit on top of you. So once it is close it flies straight on for a while, `N(I)`, and then comes round again. That one line, 4050, is what makes it
swoop.

If the ship is in front and not too far, it may spit dust. In the first version moths hung behind the ship and spat all the time, where a flare can't reach them, so grey ones now do it less often.

## How fast it is

A pilot in jnext, D32BASIC 2.1. Pictures a second, 25 at most:

| Watch | Core 3.03 | Core before 3.03 |
|---|---|---|
| 1 | 23 | 22 |
| 2 | 23 | 18 |
| 3 | 22 | 15 |
| 4 | 21 | 15 |
| 5, with the queen | 19 | 16 |

In a test where five moths, flares and dust never stop, it is 14 on core 3.03. Ian has played it on a KS3. Its speed has not been measured on one.

The pilot flies to the boats and shoots what happens to be in front. It gets through the first four watches with its light still on. In the test of the fifth its light can't go out.

## Things to change

* Each watch: line 9200 and 9210. Boats, moths at once, dusk moths in a hundred, pictures between two moths, and the words at the start.
* The moths: line 9190. Speed, turn, hits, points, and how seldom they spit, for each kind.
* How quickly you turn, and your top speed: `RM` and `VM` in line 9040.
* How fast light comes back: the .14 in line 5010. What the lamp costs: the .12 in line 1110.
* How long a moth flies on before it turns: line 4050.
