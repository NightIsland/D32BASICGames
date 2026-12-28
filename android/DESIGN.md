# Talking Android Attack: design

A new version of Android Attack (Spectral Associates, 1982, TRS-80 Color
Computer), which Microdeal sold for the Dragon 32 as Talking Android Attack. It is
the Dragon's Berzerk. The rules stay, and the graphics, sounds and words are our own.

## Rules

* You start with four units of energy. You are alone in an endless complex of rooms with electric walls. Touching a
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

| Where the stick is when fire goes down | Then | You |
|---|---|---|
| fire is up | push the stick | walk, eight ways |
| pushed | keep fire held | stand still and shoot that way, eight ways. Move the stick to turn |
| centred | push up | jump over shots |
| centred | pull down | duck under shots until the stick or fire comes up |
| centred | push left, right or slanting | shoot that way |

So to shoot straight up, push up and then fire. To jump, press fire and then push
up. When both change within a twenty-fifth of a second, it is a shot.

Jump and duck are the Dragon original's: centre the stick, hold fire, and move
the stick a little up or down. A Next stick has no "a little", so here the order
decides. With MOUSE AS JOYSTICK in D32BASIC's settings a small movement is
enough, as it was on the Dragon.

A jump clears any shot. A duck goes under every shot but those coming straight up or
down. Neither saves you from an android.

The second fire button, or B, blows the hole in the wall you are facing. The original's
button for that is not written down anywhere we have found, so this one is a guess.

## The room

PMODE 6, with the walls as tiles over the floor and everything that moves as
sprites. Wall collisions are then just `ZXMAP`.

* Tile columns 2 to 37 and rows 4 to 28 are the room: five cells across, 7 tiles apart
  (walls at 2, 9, 16, 23, 30, 37), and three down, 8 apart (4, 12, 20, 28). The
  score and energy go above, and the time bar and what the androids say go below.
* The openings are the middle cell of each side. The one you came in by shuts.
* As in Berzerk, a wall grows from each of the eight inside corners, in a direction
  picked by random numbers that start from the room's position (`RND(-n)`). The
  same room is always the same, and no map is stored. The lower four corners must
  not grow upwards: then no cell can be closed off.

## What is here

* `ANDROID.BAS`: the game. `RUN "ANDROID"`, with the two pictures in the same folder.
* [art/sprites.txt](art/sprites.txt): the sprites, as letters. Change them and run
  `python3 tools/makesheet.py`.
* `ANDROID.SL2`: the sprite sheet, 16 to a row, with four tiles at the bottom left:
  wall, shut door, a unit of energy and a piece of the time bar. Colours 48 to 51 are
  the android's and 17 to 20 the walls', for `ZXPALETTE` to change from room to room.
* `ANDTITLE.SL2`: the title picture.

## What they say

"Intruder alert!", "Get the intruder!", "The intruder must not escape!", "Got the
intruder!", "Coward!", "Crown stolen!", "Danger!", "Room clear!"

Shown as words until D32BASIC can play samples, with a row of notes made from the
letters.

# How it works

For someone who knows a little BASIC and has never written a game. Have the listing
beside you.

| Lines | Part |
|---|---|
| 50 to 60 | start |
| 100 to 230 | the main loop |
| 600 to 740 | what happens when you are hit, and when you leave the room |
| 900 to 970 | words and sounds |
| 1000 to 1550 | the stick, and you |
| 2000 to 2630 | the androids think |
| 3000 to 3430 | shots, and blowing up |
| 3500 to 3580 | the hole in the wall |
| 4000 to 4620 | touching things, the clock, the score |
| 5000 to 5500 | a new game, a new room |
| 5600 to 5770 | walking from room to room |
| 6000 to 6020 | being electrocuted |
| 7000 to 7210 | title and instructions |
| 8000 to 8400 | loading, and all the `DATA` |

## One loop that never waits

A game looks as if many things happen at once. Really the program does a little of
each, over and over, 25 times a second. Lines 110 to 230 are that loop: read the
stick, move you, move the androids, let one android think, move the shots, see what
touches you, look after the clock, play a note.

Nothing in the loop may stop and wait for something. "Wait until the jump is over"
would freeze the androids. Instead a number remembers it: `JP` is 14 when a jump
starts, and each time round the loop takes one off and moves you to the next
height in `JH()`. The same trick runs the blasts, the scrap, the words and
the time bar. `L` counts loops, so "in five loops" is `AK(K)=L+5`, and later
`IF L>AK(K)`.

## Keeping time

`TIMER` goes up 50 times a second. Line 220 waits until it reaches `T`, and line 230
sets `T` two further on, so the game runs at the same speed whether a loop
had much to do or little. `TIMER` goes back to 0 after 65535, so each
room starts it again (line 5500); otherwise line 220 could one day wait for ever.

## Three layers

The floor is a picture that never changes. The walls, the score and the words are
tiles, and everything that moves is a sprite. Moving a sprite needs no
rubbing out, and nobody has to draw the floor again.

The letters are tiles too. `ZXPRINT` draws each letter once at the start, on a screen out of
sight, and the tile it becomes gets the number of its character (line 8090). After that
`ZXTILE (17,1),"ROOM"` writes a word, ten times as fast as `ZXPRINT`.

## Walls

`ZXMAP(x,y)` says which tile is in a cell. A tile is 8 points, so the cell at a
point is its x and y divided by 8. Floor is tile 0, and anything else stops
you. Lines 1360 to 1380 feel only along the edge that goes first. Three points on
your side are enough, and it costs less than looking all round.

Outside the room every cell holds tile 32, a space, which looks like
nothing but isn't 0. So the test for walls also finds shots that have left the room, and
you when you walk out of it.

## A room from a number

No room is stored. `RND` with a negative number starts the random numbers from a
fixed place, and line 5300 makes that number from the room's position. The eight
throws after it are then always the same, and each says which way one wall
grows. Go back and you find the same walls.

## Androids that think in turn

Thinking is dear: where are you, is there a wall, shall I shoot? So every android
keeps walking the way it was going, but only one a loop thinks again (line 140). `AS()`
says what each one is: android, blast, scrap or ghost, and line 2030 goes to the
part for it.

An android heads for you, left or right and up or down by itself. A careful one looks
18 points ahead and stops at a wall. Now and then one turns careless
for a while (`AP(J)=1`), doesn't look, and blows up. That is what makes them fun to
lure.

A crowd takes longer to go round, so each android walks further between two thoughts.
Line 3410 slows a crowd down so that none goes more than about 12 points
without thinking. The nice thing is what follows: shoot some, and the rest speed
up, just as in Berzerk. With more than six, half of them move in each loop, twice as far
(line 120), which saves time and hardly shows.

## Who touches whom

Comparing every shot with every android, every loop, would be too slow. `ZXHIT` is one
question for all of them: is any sprite near this one? Mostly the answer is no,
and that is the end of it (line 3030). Only when it is yes does the program compare
positions one by one, with boxes a bit smaller than the sprites, so that a near miss
is a miss.

## Sounds without stopping

`PLAY` waits until its notes end. But the loop has to wait anyway, so line 190 plays one
very short note, a fiftieth of a second, in place of part of the wait. An effect is a
string of such notes, three characters each, played one a loop. If a loop has already used its
time the note is left out. `Z` in line 960 says how much a sound matters, so
the androids' chatter doesn't cut off a blast.

## How fast it is

In the jnext 1.5.46 emulator, 900 loops of each, with you shooting all the time and nobody
able to hurt you. A loop is late when it takes longer than its two frames.

| Room | Androids | Late, core before 3.03 | Late, core 3.03 |
|---|---|---|---|
| 1 | 4 | 2% | under 1% |
| 4 | 7 | 3% | under 1% |
| 10 | 11 | 10% | 3% |

A late loop takes three frames, so that is 24 to 25 loops a second. The game has not been
measured on a real Next yet.

## Things to change

* The rules for how hard a room is are lines 5320 to 5342.
* The rooms' colours are the `DATA` in line 8360: red, green and blue from 0 to 7, for the walls and
  then the androids.
* The jump is as long as the 14 in line 1460 and as high as the 10 in line 8030.
* You walk 3 points a loop: `SP` in line 1330.
