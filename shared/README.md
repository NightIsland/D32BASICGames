# Shared parts

Subroutines that more than one game uses, written for the arrows game and match-3.
Each is a small program with line numbers of its own, so `MERGE` adds it to yours:

    LOAD "MYGAME"
    MERGE "GRID"
    MERGE "POINTER"
    MERGE "SAVE"

A game's program on the SD card already has them in it. If you change one, change
it here and `MERGE` it into every game that uses it. `python3 tools/shared.py`
says if a copy is different.

They need PMODE 6. Besides the variables below they use `B`, `BH`, `LX`, `LY`, `MM`,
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
