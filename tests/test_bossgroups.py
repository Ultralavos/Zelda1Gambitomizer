"""python3 tests/test_bossgroups.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. Boss Groups (gambit.bossgroups): off changes
nothing; on, every level's boss room and every shrine guardian is a boss of its block or the common one, never on a
layout its boss can't have; Level 9's block keeps Patra and the common block is the seed's Ganon helper; Gambitomize
off, Levels 1 and 2 have no boss whose item is in them; the same seed the same game."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import bossgroups as BG, dungeons as DG, ganon as GN, rom as R
from gambit.build import build
from zora.generate.shapes.bosses import boss_barred
import zora.generate.steps.randomize_boss_groups as RBG

seen = {}
orig_levels, orig_shrines = BG.redraw_levels, BG.redraw_shrines


def rl(world, bd, seed, gz):
    n = orig_levels(world, bd, seed, gz)
    seen["levels"] = (world, bd, gz)
    return n


def rs(plan, bd, seed):
    n = orig_shrines(plan, bd, seed)
    seen["shrines"] = plan
    return n


BG.redraw_levels, BG.redraw_shrines = rl, rs
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    assert build(van, "gambit", "none", 5, "all", "on", enemies=True, bossgroups="off") == \
        build(van, "gambit", "none", 5, "all", "on", enemies=True)
    for k, (ow, dset, dg, gz, mix) in enumerate((("gambit", "1q", "all", "on", "on"), ("chaos", "2q", "own", "off", "off"),
                                                 ("1q", "shapes", "vanilla", "off", "on"), ("gambit", "1q", "vanilla", "on", "off"))):
        seed = 40 + k
        seen.clear()
        out = build(van, ow, "none", seed, dg, "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                    gambitomize=gz, mix=mix, bossgroups="on")
        assert out == build(van, ow, "none", seed, dg, "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                            gambitomize=gz, mix=mix, bossgroups="on")
        assert R.apply_ips(van, R.make_ips(van, out)) == out
        world, bd, g = seen["levels"]
        assert bd.blocks[2] == [RBG.E.PATRA_1]
        assert bd.blocks[BG.COMMON] == [RBG.E.AQUAMENTUS if GN.second(seed) == 0x3D else RBG.E.GLEEOK_2]
        n = 0
        for lv in world.levels:
            ok = set(bd.widened(BG.LEVEL_BLOCK[lv.level_num]))
            items = {lv.block.room(c).item_info.item.name for c in lv.room_nums}
            for c in lv.room_nums:
                room = lv.block.room(c)
                if room.enemy.value in RBG.OLD_BOSS_GROUPS:
                    n += 1
                    assert room.enemy in ok, (lv.level_num, room.enemy)
                    assert not boss_barred(int(room.room_type), room.movable_block, room.enemy.value)
                    if gz == "off" and lv.level_num in (1, 2):
                        assert not any(room.enemy.name in BG.BEATEN_BY[i] for i in items if i in BG.BEATEN_BY)
        for sh in seen["shrines"]:
            assert sh["rooms"][sh["guardian"]].enemy in set(bd.widened(BG.SET_BLOCK[sh["boss_set"]]))
        print(var, ow, dset, dg, "gambitomize", gz, "mix", mix, "boss rooms", n,
              {b: [e.name for e in v] for b, v in bd.blocks.items()})
print("ok")
