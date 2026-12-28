# The experiment before Tansy: walking behind things

This is the experiment that comes before the game. A painted forest, a figure, and trees it can walk behind.

    python3 adventure/trial/trial.py RESOURCES build/trial      # makes the pictures, colours and map from the art packs
    cp adventure/trial/*.BAS build/trial
    python3 tools/play.py build/trial --name TRIO --speed

The art packs aren't in this repository, and neither are the trial's pictures.

## How it works

* **Four screens** of `PMODE 6`: the one on show, the painted picture, the *front* (only the things
  you could be behind, on nothing), and the sheet of figures.
* **A hidden map** is kept in the tile map, a tile for each 8x8 points, and never shown. `#` can't be walked on. `.` is open. A letter
  says that someone standing here is behind something, and which box of the front covers them.
* **To draw a figure:** copy the picture behind it to a spare corner of the sheet, the figure over that, the box of the front over that if
  the map gives a letter, and then the lot to the screen in one copy. Nothing on show is ever half drawn, so it can't flicker.
* **Figures that touch** are drawn into each other's boxes, the one with the higher feet first.
* `trial.py` works out the map from where each thing stands. It says in how many cells a thing that is
  really behind you would be drawn in front of you, because two things' boxes overlap: 10 in the forest. Move the things apart.

## What it costs

In frames, in jnext ([TIMING.BAS](TIMING.BAS), and TRIAL and TRIO with `FZ=1`). The figure is 24x40, in a box of 28x44.

| | Core before 3.03 | Core 3.03 |
|---|---|---|
| six sprites (32x48) | .23 | .19 |
| two copies on the screen on show, which can flicker | .31 | .14 |
| three copies, out of sight first | .48 | .24 |
| four copies, with what is in front | .64 | .31 |
| ask the hidden map | .05 | .04 |
| 88 tiles put in front of a sprite | .40 | .35 |
| one figure, whole loop with keys | .94 | .54 |
| you and one of two creatures, whole loop | 2.1 | 1.3 |

Sprites are cheaper on an older core, but 64 pictures hold only ten poses of a figure of six, and tiles in front of them have only 15
colours. So the figures are copies.

One figure keeps to 50 pictures a second on core 3.03 (1 late in 1,100), and nearly does on an older core (23 late). With
two creatures and 25 pictures a second, 35 of 900 were late on 3.03 and 854 on an older core.

Keys: two arrows together walk 2 points across and 1 down, which is just the way the paths go. One arrow walks
straight. If something is in the way you slide along it.
