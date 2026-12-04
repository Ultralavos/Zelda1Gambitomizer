"""python3 tests/test_mix.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. Enemy Mix (gambit.mix): every overworld and level
set builds with it, the same seed the same game; no blue Moblin on a screen with a rock or gravestone to push (its
own or in a mixed list); none of the five that stay in the dungeons on the overworld; off, nothing changes."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import mix as MX, rom as R, overworld as O, dungeons as _D   # noqa: F401 (ZORA on the path)
from gambit.build import build
from zora.rom.base_rom import remember_base_rom
from zora.rom.parse.rom_file import parse_rom
from zora.generate.steps.shuffle_overworld_monsters import mixed_list

STAY = {0x13, 0x12, 0x27, 0x3A, 0x3B, 0x17}           # Zol, Vire, Wallmaster, the Lanmolas, Like Like
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    remember_base_rom(van)
    assert build(van, "gambit", "none", 3, mix="off") == build(van, "gambit", "none", 3)
    for k, (ow, dset) in enumerate((("gambit", "1q"), ("chaos", "shapes"), ("1q", "2q"), ("2q", "1q"))):
        out = build(van, ow, "none", 30 + k, "own", "on", dungeonset=dset, enemies=True, shrines=k % 2 == 0, mix="on")
        assert out == build(van, ow, "none", 30 + k, "own", "on", dungeonset=dset, enemies=True,
                            shrines=k % 2 == 0, mix="on")
        assert out != build(van, ow, "none", 30 + k, "own", "on", dungeonset=dset, enemies=True, shrines=k % 2 == 0)
        assert R.apply_ips(van, R.make_ips(van, out)) == out
        snap = bytearray(out[:R.HEADER + 8 * R.BANK_SIZE])
        snap[4] = 8
        with MX._lenient():
            gw = parse_rom(bytes(snap))
        push = O.push_screens(out, 2 if ow == "2q" else 1)
        for s in gw.overworld.screens:
            v = s.enemy_spec.enemy.value
            members = mixed_list(gw, v) if v in gw.enemies.mixed_group_offsets else bytes([v & 0x3F])
            assert not (s.screen_num in push and 3 in members), (ow, s.screen_num)
            assert not (set(members) & STAY), (ow, s.screen_num, members.hex())
    print(var, "ok")
