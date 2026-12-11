"""python3 tests/test_bossgroups.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. Boss Mix (gambit.bossgroups): off changes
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


def rl(world, bd, t, seed, gz):
    n = orig_levels(world, bd, t, seed, gz)
    seen["levels"] = (world, bd, t, gz)
    return n


def rs(plan, bd, seed, gold=False):
    n = orig_shrines(plan, bd, seed, gold)
    seen["shrines"] = plan
    return n


BG.redraw_levels, BG.redraw_shrines = rl, rs
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    assert build(van, "gambit", "none", 5, "all", "on", enemies=True, bossmix="off") == \
        build(van, "gambit", "none", 5, "all", "on", enemies=True)
    for k, (ow, dset, dg, gz, mix) in enumerate((("gambit", "1q", "all", "on", "on"), ("chaos", "2q", "own", "off", "off"),
                                                 ("1q", "shapes", "vanilla", "off", "on"), ("gambit", "1q", "vanilla", "on", "off"))):
        seed = 40 + k
        seen.clear()
        out = build(van, ow, "none", seed, dg, "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                    gambitomize=gz, mix=mix, bossmix="on")
        assert out == build(van, ow, "none", seed, dg, "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                            gambitomize=gz, mix=mix, bossmix="on")
        assert R.apply_ips(van, R.make_ips(van, out)) == out
        world, bd, t, g = seen["levels"]
        from gambit import build as B
        assert t == BG.tiers(B.SEED[0], [sh["boss_set"] for sh in seen["shrines"]]) and t[9] == 2
        places = [BG.SET_BLOCK[sh["boss_set"]] for sh in seen["shrines"]] + [t[lv] for lv in range(1, 9)]
        assert all(places.count(k) >= 3 for k in (0, 1, 2)), places and set(t) == set(range(1, 10))
        o = R.off(3, BG.BOSS_SETS_AT)
        assert [out[o + 2 * lv] | out[o + 2 * lv + 1] << 8 for lv in range(1, 10)] == [BG.BLOCK_PTR[t[lv]] for lv in range(1, 10)]
        assert bd.blocks[2] == [RBG.E.PATRA_1]
        assert bd.blocks[BG.COMMON] == [RBG.E.AQUAMENTUS if GN.second(B.SEED[0]) == 0x3D else RBG.E.GLEEOK_2]
        n = 0
        for lv in world.levels:
            if lv.level_num == 9:       # (its own rooms stay; its extra bosses from block C and the common block)
                assert all(lv.block.room(c).enemy.value not in RBG.OLD_BOSS_GROUPS or lv.block.room(c).enemy.name.startswith("PATRA")
                           or (c in BG.LAST_EXTRA.get(9, []) and lv.block.room(c).enemy in set(bd.widened(2)))
                           for c in lv.room_nums), "Level 9 redrawn"
                assert len(BG.LAST_EXTRA.get(9, [])) <= BG.EXTRA[9]
                continue
            assert len(BG.LAST_EXTRA.get(lv.level_num, [])) <= BG.EXTRA[lv.level_num]
            ok = set(bd.widened(t[lv.level_num]))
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
tally = [0, 0, 0]
for s in range(300):
    sets = [("A", "B", "C")[s % 3]] * (1 + s % 4)
    t = BG.tiers(s, sets)
    pl = [BG.SET_BLOCK[x] for x in sets] + [t[lv] for lv in range(1, 9)]
    assert all(pl.count(k) >= 3 for k in (0, 1, 2)), (s, sets, t)
    t0 = BG.tiers(s)                    # (shrines off: 8 places, A and B 3, C 2)
    v = [t0[lv] for lv in range(1, 9)]
    assert v.count(0) >= 3 and v.count(1) >= 3 and v.count(2) >= 2, (s, t0)
    for lv, k in t.items():
        if lv < 9:
            tally[k] += 1
assert tally[2] and tally[2] >= 300, tally
print("tiers over 300 seeds", tally)
print("ok")
