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

## SAVE.BAS, lines 8000 to 8110

Keeps one string on the SD card: a digit for each level, a high score table, anything
up to 255 characters.

| Call | Set | Does |
|---|---|---|
| `GOSUB 8000` | `FL$` the file's name, `SZ` the string's length | gives `SV$`, or `""` if there is no file yet, or it is shorter |
| `GOSUB 8100` | the same, and `SV$` | writes it |

## SOUND.BAS, lines 8200 to 8686

Music that goes on under the effects, with `ZXPLAY`. On D32BASIC 2.0, which has no `ZXPLAY`, there is no music, and an
effect is a row of short notes played one a frame. All the game's sound starts here, so nothing else has to know
which it is.

| Call | Set | Does |
|---|---|---|
| `GOSUB 8230` | | once, at the start. `HS` is then -1 if there is `ZXPLAY`, or 0. Sound and tune are on |
| `GOSUB 8300` | `Z` | starts effect `Z`, unless one with a higher number is still playing |
| `GOSUB 8400` | | waits for the next frame. Use it in place of any other wait: on 2.0 it plays the notes. `T` is the time of the last frame |
| `GOSUB 8440` | | the same, without the notes |
| `GOSUB 8470` | `J` | waits `J` frames |
| `GOSUB 8500` | `TN` | plays tune `TN` round and round. If it is playing already it just goes on |
| `GOSUB 8540` | | stops the tune |
| `GOSUB 8640` | | the card is to be read or written soon, when notes stand still and one would hang: fades the tune out |
| `GOSUB 8660` | | waits until that is over. Call it just before the card |
| `GOSUB 8670` | `TN` | call it after the card. The same tune goes on from the nearest phrase; another one starts from its beginning |
| `GOSUB 8570` | `N` | plays tune `N` once, with all three voices, in place of the other one |
| `GOSUB 8600` | `A$`, from `INKEY$` | S turns all sound on or off, T the tune |

After the first call, make the strings:

| | With `ZXPLAY` | On 2.0 |
|---|---|---|
| `S$(z)` | effect `z`. 1 matters least. Start each with `S`, `T`, `L`, `V` and `O` | notes of three letters each, `O3CO3E`, or empty for none |
| `U$(n,0)` and `U$(n,1)` | the two voices of tune `n`, the same length, ending in `R` | |
| `U$(n,0)` to `U$(n,2)` | three voices to play once, without `R` | the same, for `PLAY` |
| `ZL(n)` | the frames that one phrase of tune `n` takes | |

For 8670, make each tune only of phrases, equally long in both voices, each written with 7 letters, such as `XP$(1);`, and nothing
else after the first but the `R`. Each phrase sets its own `O` and `L`. What 8670 plays has no `R`, so call `GOSUB 8500` in the main loop: when it ends,
the whole tune starts. Start an effect after 8640, not before, or it is cut off. Best of all is
not to need this: Quiver and Trinket read all their levels while the title shows, and have only stars and scores to write.

`python3 tools/tunes.py` plays them all to the end, and says if the voices of a tune are not the same length.

How does it find out if there is `ZXPLAY`? To D32BASIC 2.0, `ZXBUSY(3)` is an array like any other, and only the first two
letters count, so it is `ZX(3)`. Put a 1 there and look: 2.0 gives back the 1. A newer one says that voice 3 is not
playing, 0. `ERROR GOTO` would do too, but an error clears the screen and forgets every `GOSUB`.

It uses `A$`, `EQ`, `HS`, `J`, `MU`, `N`, `SO`, `SP`, `SQ$`, `T`, `TN`, `TP`, `Z`, `ZA`, `ZB`, `ZE`, `ZK`, `ZF$`, `ZL()`, `ZN`, `ZQ`, `ZS`, `ZT` and `ZX()`, and `B$`.
