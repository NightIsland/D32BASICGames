# D32BASICGames

Sample games for [D32BASIC](https://github.com/NightIsland/D32BASIC), the
Dragon BASIC interpreter for the ZX Spectrum Next. They are here to show that
D32BASIC 2 is a real platform for making Next games, to be read and changed
by anyone who wants to make their own, and to find out what it still needs.

**Claude, Anthropic's AI model, developed these games as samples, so that people can learn how
D32BASIC works.** Claude Opus wrote the programs with Ian Wellock, who chose the games, steered their design
and tested them on a real Next. Every listing is commented, and each game has a page on how it works.

| Game | Folder | State |
|---|---|---|
| Quiver, an arrows puzzle | [arrows](arrows/DESIGN.md) | played on a KS3 Next |
| Trinket, a match-3 puzzle | [match3](match3/DESIGN.md) | played on a KS3 Next |
| Talking Android Attack | [android](android/DESIGN.md) | played on a Next |
| Wren, a runner | [runner](runner/DESIGN.md) | played on a Next |
| Cinder, a maze chase with a thieving magpie | [maze](maze/DESIGN.md) | played on a Next |
| Brock, a digging game with a level editor | [digger](digger/DESIGN.md) | played on a KS3 Next |
| Hollow Moon, a scrolling shooter | [shooter](shooter/DESIGN.md) | played on a Next |
| Tansy, a small adventure | [adventure](adventure/DESIGN.md) | played on a Next. Twelve rooms and one story. Its art has [its own terms](adventure/CREDITS.md) |
| Lantern, a lightship among moths, where the whole sky turns | [lightship](lightship/DESIGN.md) | finished in the jnext emulator, not yet played on a Next |

The [plan](docs/plan.md) has the games to come.

## Playing

Put a game's files in your D32BASIC files folder on the SD card, start
[D32BASIC 2.1](https://github.com/NightIsland/D32BASIC/releases) or later and type `RUN "NAME"`.

## Making and testing

* [Making games](docs/making-games.md): how these games are written, how fast
  D32BASIC's statements are, and how to test without a Next.
* [What D32BASIC needs](docs/wanted.md): what the games found missing.

`sh tools/setup.sh` gets the [jnext](https://github.com/jorgegv/jnext) emulator
on Linux, and `python3 tools/play.py FOLDER` runs a game in it.

Parts that several games use are in [shared](shared/README.md).

## Licence

Copyright (c) 2026 by Claude Opus and Ian Wellock, for Night Island Consulting.

MIT, see [LICENSE](LICENSE). Any art or sound that came from somewhere else is
listed with its own terms in its game's folder.
