# Shared parts

Subroutines that more than one game uses, written for the arrows game and match-3.
Each is a small program with line numbers of its own, so `MERGE` adds it to yours:

    LOAD "MYGAME"
    MERGE "GRID"
    MERGE "POINTER"
    MERGE "SAVE"
    MERGE "SOUND"

A game's program on the SD card already has them in it. If you change one, change
it here and `MERGE` it into every game that uses it. `python3 tools/shared.py`
says if a copy is different.

They need D32BASIC 2.1. Start your game with this, before anything that an older one doesn't know:

    10 IF ZXVER<2.1 THEN PRINT "THIS GAME NEEDS D32BASIC 2.1":END

An older D32BASIC takes `ZXVER` for a variable, which is 0.

They need PMODE 6, but for SAVE and SOUND. Besides the variables below they use `B`, `BH`, `LX`, `LY`, `MM`,
`MX`, `MY`, `RT`, `U`, `V`, `X` and `Y`.

## GRID.BAS, lines 6000 to 6220

Puts pieces in the cells of a grid and takes them out again. Cell `X,Y` is `GW`
points wide and high, and cell 0,0 has its top left corner at the point `GX,GY`.

| Screen | |
|---|---|
| 1 | on show |
| 2 | the same picture with no pieces on it |
| 3 | the sheet: pieces side by side, `GW` points each way, in rows |

| Call | Set | Does |
|---|---|---|
| `GOSUB 6100` | `X,Y`, `P` across, `K` down | puts piece `P` of row `K` in the cell. Colour 0 is see-through |
| `GOSUB 6200` | `X,Y` | empties the cell |

## POINTER.BAS, lines 7000 to 7420

One pointer for mouse, joystick and keys. The mouse points at a cell. The stick, the
arrow keys and QAOP move a box from cell to cell, and repeat when held. Left
click, fire, space and ENTER all count as the button. Whichever moved last is in
charge.

| | |
|---|---|
| Set first | `GX,GY,GW` as for the grid; `GL,GT` to `GR,GB`, the first and last cells across and down; `CX,CY`, where to start; `BO` and `BF`, how far the box is from the cell's corner, and its flags (8 for twice the size) |
| `GOSUB 7050` | once, and again whenever any of those change |
| `GOSUB 7100` | each time round the main loop |
| Gives | `CX,CY`, the cell, with `CX=-1` when the mouse is outside; `PB`, 1 if the button has just gone down |

Sprite 126 is the box, with picture 16, and sprite 127 the mouse pointer, with picture
17. The program must have made those pictures. MOUSE AS JOYSTICK in the settings
should be NO, or the mouse moves the box twice.

## SAVE.BAS, lines 8000 to 8150

Keeps one string on the SD card: a digit for each level, a high score table, anything
up to 255 characters. If the card is full, protected or missing, the game goes on, with its picture and
its music, and can say so.

| Call | Set | Does |
|---|---|---|
| `GOSUB 8000` | `FL$` the file's name, `SZ` the string's length | gives `SV$`, or `""` if there is no file yet, or it is shorter |
| `GOSUB 8100` | the same, and `SV$` | writes it |

After both, `SJ$` is empty if all went well, or else says what is wrong in up to 21 letters, such as `THE CARD IS FULL`. No
file yet is nothing wrong. So: `GOSUB 8100:IF SJ$<>"" THEN ZXPRINT (8,8),SJ$+": NOT SAVED",224`.

* Without `ZXERROR ON` a file error stops the program or, with `ERROR GOTO`, hides the sprites, stops the sound and forgets
  every `GOSUB`. With it, only the statement with the error is given up. Then `ZXERROR(0)` says which error it was, once.
* `ZXERROR OFF` at the end is for your other files: if the game's pictures are missing, it should stop and say so.
* `IF LOF(FL$)>=SZ THEN` counts as false if there is no file.
* After writing, 8110 also looks how long the file is. Too short means a full card, whatever the error was: jnext
  reports a full card as another error, or says that all is well.
* `SJ=ZXERROR(0)` at the start forgets an error from earlier, which would be taken for this one.
* A save that was there before fits in its old place, even on a full card.
* After a failed save, `SV$` still holds what should have been saved. Don't load again over it: Tansy's title (4010) looks first.

To try it: `python3 tools/play.py FOLDER --card full` (as root), or `--card protected`.

It uses `SJ` and `SJ$`.

## SOUND.BAS, lines 8200 to 8630

Music that goes on under the effects, with `ZXPLAY`. All the game's sound starts here. It goes on while files are
read and written, too.

| Call | Set | Does |
|---|---|---|
| `GOSUB 8230` | | once, at the start. Sound and tune are on |
| `GOSUB 8300` | `Z` | starts effect `Z`, unless one with a higher number is still playing |
| `GOSUB 8400` | | waits for the next frame. `T` is the time of the last one |
| `GOSUB 8470` | `J` | waits `J` frames |
| `GOSUB 8500` | `TN` | plays tune `TN` round and round. If it is playing already it just goes on |
| `GOSUB 8540` | | stops the tune |
| `GOSUB 8570` | `N` | plays tune `N` once, with all three voices, in place of the other one |
| `GOSUB 8600` | `A$`, from `INKEY$` | S turns all sound on or off, T the tune |

After the first call, make the strings:

| | |
|---|---|
| `S$(z)` | effect `z`. 1 matters least. Start each with `S`, `T`, `L`, `V` and `O` |
| `U$(n,0)` and `U$(n,1)` | the two voices of tune `n`, the same length, ending in `R` |
| `U$(n,0)` to `U$(n,2)` | three voices to play once, without `R` |

`python3 tools/tunes.py` plays them all to the end, and says if the voices of a tune are not the same length.

It uses `A$`, `EQ`, `J`, `MU`, `N`, `SO`, `T`, `TN`, `TP` and `Z`.
