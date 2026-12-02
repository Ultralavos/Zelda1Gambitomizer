# Zelda 1 Gambitomizer

A seeded randomizer for The Legend of Zelda (USA, PRG0 and PRG1), rebuilt from the ground up after Legend of Link.

Rules of the build:

- Everything is decided when the ROM is built. The game only reads tables.
- Not a frame of lag more than the vanilla game.
- Both ROM versions from the start. No ROM is ever committed: the build makes a patch from the player's own ROM.

## Now

`python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit|chaos|random] [--markers none|have|on|random]
[--dungeons vanilla|own|all] [--leveling off|on] [--seed N]`

Every option: in each first-quest level, the hint old man closest to the entrance (Level 7: F12; Level 9: A7, not
the gatekeeper) says "CHOOSE WISELY" and offers two items, each equally likely from what Link can still get: candle,
ring, sword, boomerang and arrows (the next tier), raft, recorder, ladder, power bracelet, magic key, bow, bait,
wand, book; Link takes one, the other vanishes (none left: a red potion). Drawn again each visit until one is taken.

`--markers` (any overworld; on the overworld only, never in caves or dungeons): the icon of the item a secret needs drawn on its square (bomb, red candle on a
green bush, blue candle on a brown or white one; power bracelet, recorder): none (the default), have (once Link has
the item), on, or random (one of the three). Drawn as the screen loads: no cost a frame.

- `gambit` (the default): the Gambit overworld. The second quest's screens (H5, A12 and D13 as the first
  quest's), with 75 entrances, the screens flagged `gambit` (docs/overworld.md): 33 secrets designed for it, 28 open
  screens, and 14 bomb, power bracelet and recorder screens from the quests. Every other screen's secret is gone (plain
  squares). Dungeons 1-9 at A11, D8, C11, E4, A5, E2, G8, F14, D10; every cave placed (gambit.overworld.CAVES). The blue candle burns
  only brown and white bushes, the red any.
- `chaos`: 75 screens drawn at random (`--seed`): A12 a coin flip (the first quest's open door or the second's fairy
  fountain), the four Any roads, the waterfall and every screen open in any overworld (Armos stairs too), then the
  other screens with an entrance in any overworld shuffled and drawn to 75 (D13 and G8 a coin flip between their
  versions); the Gambit overworld's caves and dungeons dealt over them at random, but the wood sword at H8.
- `random`: one of 1q, 2q, gambit, chaos (by the seed).
- `2q`: the second quest's overworld, played in a first-quest save file (its secrets all on, the first quest's own
  gone). `1q`: the first quest's. Both also get the Gambit overworld's brown screens (C9, E12) and its candle rule.

`--dungeons` (Dungeon Room Shuffle, first-quest levels):
- `vanilla` (the default): every room where it is.
- `own`: each level's rooms dealt over its own cells, with their enemies, drops, items and push blocks. The entrance
  goes to a bottom-row cell (the game leaves a level only south off the map's bottom row). The doors and bomb walls
  are dealt again, each axis keeping the level's own mix; shutters open, except those a push block opens (they move
  with the room) and Ganon's. A narrow stair room keeps its east side solid; Zelda is walled north, east and west,
  with Ganon right below her. Level 9's gate old man stands above the entrance. Every room must be reachable (a
  horizontal chute joins east and west only, a vertical one north and south, a T room east, north and west; the
  stairways keep their pairs at their rooms' new cells). The Choose wisely old men move with their rooms.
  `python3 scripts/dungeon_map.py ROM.nes OUT.png --dungeons own --seed N` draws the levels.
- `all`: the room layouts mixed between the levels, then each level shuffled as `own`. The stair rooms' layouts
  are dealt by each level's stairway count (1, 0, 1, 1, 3, 3, 3, 4, 14), the rest to fill each level to its room
  count; a push block's stairs or shutters go with its layout. The entrance, Zelda and Ganon and the people (the
  old men, the bomb upgrade, the hungry Goriya, Level 9's gate) keep their whole rooms in their own level. Each
  level's enemies, items and drops are dealt over the layouts it gets: no enemy on a layout ZORA bars it from, the
  item on a square Link can reach (its level's spot), the triforce on a triforce room's layout when the level has
  one. The stairways keep their pairs, at whichever rooms get those layouts.

`--leveling on` (the basics of Legend of Link's experience hearts): a kill gives XP, the enemy's value (5 an
octorok, 9 a blue lynel, 15 a blue wizzrobe...) less Link's heart containers; a boss's value counts whole (15
Aquamentus, 20 Manhandla, 30 Patra...). Every 50 XP is a heart container and a heart, up to 16 (then no more XP).
The XP is saved with the file and shown under the rupees ("XP 37"). No lag: the status bar's digits are written
only when the XP changes (and every 32nd frame), 15-30 CPU cycles a frame more than vanilla (a frame has ~29,780);
a level-up's frame measured 17,414. The heart containers in the levels and caves are kept.

`docs/overworld.md` lists every screen (`python3 -m gambit.report ROM.nes`).

Tests: `GAMBIT_PRG0=... GAMBIT_PRG1=... python3 tests/test_overworld.py` and `tests/test_dungeons.py`
