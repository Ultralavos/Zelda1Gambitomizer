# Zelda 1 Gambitomizer

A seeded randomizer for The Legend of Zelda (USA, PRG0 and PRG1), rebuilt from the ground up after Legend of Link.

Rules of the build:

- Everything is decided when the ROM is built. The game only reads tables.
- Not a frame of lag more than the vanilla game.
- Both ROM versions from the start. No ROM is ever committed: the build makes a patch from the player's own ROM.

## Now

`python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit]`

- `gambit` (the default): the Gambit overworld's base. The second quest's overworld (H5 and A12 as the first
  quest's), plus every first-quest entrance the second quest lacks: 105 screens with an entrance so far (92 from the two quests, plus the designed ones), 23 still without.
- `2q`: the second quest's overworld in a first-quest file's tables. `1q`: the ROM unchanged.

`docs/overworld.md` lists every screen (`python3 -m gambit.report ROM.nes`). Dungeons are not touched yet.

Tests: `GAMBIT_PRG0=... GAMBIT_PRG1=... python3 tests/test_overworld.py`
