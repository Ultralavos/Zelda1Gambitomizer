"""python3 tests/test_dungeons.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import dungeons as D, oldman as OM, rom as R
from gambit.build import build
from collections import Counter
from zora.model.enums import RoomAction, RoomType, WallType
from zora.generate.drop_squares import misplaced_drops
from zora.generate.shapes.enemies import monster_barred
from zora.generate.shapes.bosses import boss_barred

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    assert build(van, dungeons="vanilla", seed=1) == build(van, seed=1)    # vanilla: the levels as they were
    for seed in range(12):
        world0, world = D.parse(van), D.parse(van)
        rng = random.Random(f"test {seed}")
        for lv in range(1, 10):
            a, b = world0.levels[lv - 1], world.levels[lv - 1]
            where = D.own(world, lv, rng)
            rooms = {r.room_num: r for r in b.rooms if r.room_num in b.room_nums}
            assert sorted(where) == sorted(a.room_nums) == sorted(where.values())   # each card once, own cells
            assert b.entrance_room >= 0x70, (lv, b.entrance_room)                     # the way out: the bottom row
            assert D.reachable(b, rooms, b.entrance_room) == set(b.room_nums), (seed, lv)
            for c, r in rooms.items():
                if r.room_type == RoomType.NARROW_STAIR_ROOM:
                    assert r.walls[D.E] == WallType.SOLID_WALL, (lv, hex(c))
                if r.room_type == RoomType.ZELDA_ROOM:
                    assert all(r.walls[s] == WallType.SOLID_WALL for s in (D.N, D.E, D.W))
                    assert rooms[c + 16].room_type == RoomType.GANON_ROOM
            if lv == 9:
                assert rooms[b.entrance_room - 16].is_person                          # the gate's old man
    # All Dungeons: the layouts dealt between the levels; each level's enemies and items over its own
    lays = lambda w: Counter((r.layout_info, r.room_action if r.room_action in D.PUSH else None)
                             for lv in w.levels for r in lv.rooms if r.room_num in lv.room_nums)
    ens = lambda w: {lv.level_num: Counter((r.enemy_info, r.item_info.item) for r in lv.rooms if r.room_num in lv.room_nums)
                     for lv in w.levels}
    w0 = D.parse(van)
    for seed in range(12):
        w = D.parse(van)
        rng = random.Random(f"test all {seed}")
        sh = D.mix(w, rng)
        for lv in range(1, 10):
            D.own(w, lv, rng, sh.get(lv))
        assert lays(w) == lays(w0) and ens(w) == ens(w0)
        assert not misplaced_drops(w.levels)
        for b in w.levels:
            rooms = {r.room_num: r for r in b.rooms if r.room_num in b.room_nums}
            assert D.reachable(b, rooms, b.entrance_room) == set(b.room_nums), (seed, b.level_num)
            for c in D._ends(b):        # every stairway goes down from a stair layout
                r = rooms[c]
                assert r.room_type in (RoomType.NARROW_STAIR_ROOM, RoomType.SPIRAL_STAIR_ROOM) or \
                    (r.room_type == RoomType.DIAMOND_STAIR_ROOM and r.movable_block) or \
                    r.room_action == RoomAction.BLOCK_STAIRS, (b.level_num, hex(c))
            for r in rooms.values():
                assert not monster_barred(r.enemy_info.monster_value, int(r.room_type))
                assert not boss_barred(int(r.room_type), r.movable_block, r.enemy.value)
            boss0 = next(r for r in w0.levels[b.level_num - 1].rooms if r.room_num == w0.levels[b.level_num - 1].boss_room)
            assert rooms[b.boss_room].enemy == boss0.enemy
    for mode in ("own", "all"):
        g = build(van, dungeons=mode, seed=3)
        assert R.apply_ips(van, R.make_ips(van, g)) == g
    print(var, "ok")
