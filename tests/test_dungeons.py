"""python3 tests/test_dungeons.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import dungeons as D, oldman as OM, rom as R
from gambit.build import build
from zora.model.enums import RoomType, WallType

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
    g = build(van, dungeons="own", seed=3)                  # the old men's stubs look for their moved rooms
    assert R.apply_ips(van, R.make_ips(van, g)) == g
    print(var, "ok")
