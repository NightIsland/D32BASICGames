# Talking Android Attack: design

A new version of Android Attack (Spectral Associates, 1982, TRS-80 Color
Computer), which Microdeal sold for the Dragon 32 as Talking Android Attack. It is
the Dragon's Berzerk. The rules stay, and the graphics, sounds and words are our own.

## Rules

* You are alone in an endless complex of rooms with electric walls. Touching a
  wall, an android, scrap, a ghost or a shot costs an energy unit. With none
  left the game is over.
* Shoot an android for 50. It becomes scrap, and after a while the scrap becomes a
  ghost that comes for you through the walls. Shoot the ghost for 100.
* Androids walk into walls and into each other, and blow up. Those count too.
* There is one crown in each room, for 100.
* Leave by an opening in the middle of a side. If every android is gone and you
  have the crown, you get a bonus for the time left. If androids are left, they
  call you a coward.
* When the time runs out, you die.
* An extra energy unit for every 10,000 points.
* With at least three energy units you can give one up to blow a hole in an inside
  wall.
* The further you go, the more androids there are, the faster they come and the
  more they shoot. In the first rooms they don't.

## Controls

One stick and one button, as in Berzerk. Keys: arrows or QAOP, and space.

| Stick | Fire | You |
|---|---|---|
| pushed | up | walk, eight ways |
| pushed | held | stand still and shoot that way, eight ways |
| centred | tapped | jump over shots |
| centred | held | duck under shots until you let go |

The second fire button, or B, blows the hole in the wall you are facing. The original's
exact button presses for jump and duck, and for the hole, are not written down
anywhere we have found, so these are a guess to try on a real joystick.

## The room

PMODE 6, with the walls as tiles over the floor and everything that moves as
sprites. Wall collisions are then just `ZXMAP`.

* Tile columns 2 to 37 and rows 4 to 28 are the room: five cells across, 7 tiles apart
  (walls at 2, 9, 16, 23, 30, 37), and three down, 8 apart (4, 12, 20, 28). The
  score goes above and what the androids say goes below.
* The openings are the middle cell of each side. The one you came in by shuts.
* As in Berzerk, a wall grows from each of the eight inside corners, in a direction
  picked by random numbers that start from the room's position (`RND(-n)`). The
  same room is always the same, and no map is stored. The lower four corners must
  not grow upwards: then no cell can be closed off.

## What is here

* [art/sprites.txt](art/sprites.txt): the sprites, as letters. Change them and run
  `python3 tools/makesheet.py`.
* `ANDROID.SL2`: the sprite sheet, 16 to a row, with the wall and door tiles at 0,184
  and 8,184. Colours 48 to 51 are the android's and 17 to 20 the walls', for
  `ZXPALETTE` to change from room to room.
* `ANDTITLE.SL2`: the title picture.

## What they say

Shown as words until D32BASIC can play samples: "Intruder alert!", "Get the
intruder!", "The intruder must not escape!", "Got the intruder!", "Coward!", "Crown
stolen!", "Danger!", "Room clear!"
