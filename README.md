# D32BASICGames

Sample games for [D32BASIC](https://github.com/NightIsland/D32BASIC), the
Dragon BASIC interpreter for the ZX Spectrum Next. They are here to show that
D32BASIC 2.0 is a real platform for making Next games, to be read and changed
by anyone who wants to make their own, and to find out what it still needs.

| Game | Folder | State |
|---|---|---|
| Quiver, an arrows puzzle | [arrows](arrows/DESIGN.md) | played on a KS3 Next. The new music is not heard on one yet, and needs D32BASIC newer than 2.0 |
| Trinket, a match-3 puzzle | [match3](match3/DESIGN.md) | played on a KS3 Next. The new music is not heard on one yet, and needs D32BASIC newer than 2.0 |
| Talking Android Attack | [android](android/DESIGN.md) | played on a Next. Needs D32BASIC newer than 2.0, for the speech |
| Wren, a runner | [runner](runner/DESIGN.md) | played on a Next. Needs D32BASIC newer than 2.0, for the music |
| Cinder, a maze chase | [maze](maze/DESIGN.md) | played on a Next. Needs D32BASIC newer than 2.0, for the music |
| Brock, a digging game with a level editor | [digger](digger/DESIGN.md) | played on a KS3 Next. Needs D32BASIC newer than 2.0, for the sound |
| Hollow Moon, a scrolling shooter | [shooter](shooter/DESIGN.md) | played on a Next. Needs D32BASIC newer than 2.0, for the music |
| Tansy, a small adventure | [adventure](adventure/DESIGN.md) | twelve rooms and one story. Music and the bell need D32BASIC newer than 2.0, with its [PR 37](https://github.com/NightIsland/D32BASIC/pull/37). Its art has [its own terms](adventure/CREDITS.md) |

The [plan](docs/plan.md) has the games to come.

## Playing

Put a game's files in your D32BASIC files folder on the SD card, start
D32BASIC 2.0 and type `RUN "NAME"`.

## Making and testing

* [Making games](docs/making-games.md): how these games are written, how fast
  D32BASIC's statements are, and how to test without a Next.
* [What D32BASIC needs](docs/wanted.md): what the games found missing.

`sh tools/setup.sh` gets the [jnext](https://github.com/jorgegv/jnext) emulator
on Linux, and `python3 tools/play.py FOLDER` runs a game in it.

Parts that several games use are in [shared](shared/README.md).

## Licence

MIT, see [LICENSE](LICENSE). Any art or sound that came from somewhere else is
listed with its own terms in its game's folder.
