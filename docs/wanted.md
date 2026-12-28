# What D32BASIC needs

What the games have found missing in D32BASIC 2.0. This is the list to build the
"Game Creator" edition from. Add to it whenever a game has to work round something:
say what, which game, and what you did instead.

## Sound

The games need sound that goes on while the program runs.

| Need | For | Now |
|---|---|---|
| Start an effect and carry on at once | every game | `PLAY` and `SOUND` wait until the sound ends |
| Music that repeats by itself, with effects over it | maze game, shooter, runner | none |
| Samples, for speech over the effects | Talking Android Attack | none |
| Stop one sound, or all | losing a life, leaving a room | none |
| Ask if a sound is still playing | not cutting off speech | none |
| Let an important sound replace a lesser one | explosions over footsteps | none |
| Samples and tunes loaded from the SD card | all | none |

Talking Android Attack's phrases are one to two seconds each. At 8,000 bytes a
second, eight of them take about 100K, so samples need to be in the Next's
extra memory, not in the program's.

## Speed

Measured with [tools/speed](../tools/speed/SPEED.BAS), see
[making games](making-games.md#how-fast-it-is).

* **`ZX` statements are slow beside sums:** a frame has room for about 33 sprite
  moves, against 250 sums. Converting them, as sums already are, or moving many
  sprites with one statement from arrays, would help every game.
* **`ZXHIT`** manages about 13 a frame. One statement that checks a sprite against
  a range of sprites would do for most games.

## Sprites and tiles

Read from the documentation. No game has needed them yet.

* Groups of sprites that move as one. A 32x32 character is four sprites now.
* More than 64 sprite pictures. A 32x32 character uses four for each frame of its
  animation, so 16 frames fill them.
* Sprites that move or animate by themselves.
* Loading the Next's own sprite, tile and map files.
* Tile maps bigger than the screen's 40x32, for the scrolling games.
