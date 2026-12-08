"""python3 tests/test_dungeons.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import dungeons as D, oldman as OM, rom as R, space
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
            assert D.neighbor(b.entrance_room, D.S) not in b.room_nums, (lv, b.entrance_room)   # the way out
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
    # (2026-12-02) the second quest's dungeons: its blocks in their own slots, the levels pointing at them, the
    # monsters' quest tests its way; one-way walls and stairs kept; every room reached and left; an old man each
    for mode in ("vanilla", "own", "all"):
        for seed in range(6):
            out = bytearray(van)
            space.reset(out)        # (a new bytearray can reuse a freed one's id: gambit.space keys by it)
            moved, men = D.shuffle(van, out, mode, random.Random(f"test 2q {seed}"), "2q")
            assert out[D.BLOCK_POINTERS + 2:D.BLOCK_POINTERS + 20] == bytes([0, 0x8D] * 6 + [0, 0x90] * 3)
            assert all(out[a] == 0xD0 for a in D.QUEST_BRANCHES)
            assert out[D.block_address(0):D.block_address(2)] == van[D.block_address(0):D.block_address(2)]
            for b in D.LAST.levels:
                rooms = {r.room_num: r for r in b.rooms if r.room_num in b.room_nums}
                tr = {c: D._Trial(r.room_type, D._sides(r)) for c, r in rooms.items()}
                dl = D._dlinks(b, rooms)
                assert D._reach(tr, dl, b.entrance_room) == set(rooms), (mode, seed, b.level_num)
                assert D._back(tr, dl, b.entrance_room), (mode, seed, b.level_num)
                man = moved.get(b.level_num, {}).get(men[b.level_num], men[b.level_num])
                if b.level_num == 9:            # (owner 2026-12-04) the way in: only the open door north
                    ew = rooms[b.entrance_room].walls
                    assert (ew[D.E], ew[D.W], ew[D.N]) == (D.SOLID, D.SOLID, D.OPEN), (mode, seed)
                assert rooms[man].is_person and rooms[man].enemy in D.ELDERS, (mode, seed, b.level_num)
        g = build(van, dungeons=mode, seed=3, dungeonset="2q")
        assert R.apply_ips(van, R.make_ips(van, g)) == g
    # (2026-12-02) Random Shapes: counts in range, at most 3 pieces no wider than 8 columns, the way in on the bottom row,
    # cellars on free cells, every room reached and left, the old men moved with their rooms
    from gambit import shapes as SH
    for mode in ("vanilla", "own", "all"):
        for seed in range(5):
            out = bytearray(van)
            space.reset(out)        # (a new bytearray can reuse a freed one's id: gambit.space keys by it)
            moved, men = D.shuffle(van, out, mode, random.Random(f"test shapes {seed}"), "shapes")
            w = D.LAST
            for bi, grid in enumerate(SH.GRIDS):
                cells = [c for lv in grid for c in w.levels[lv - 1].room_nums]
                stairs = [c for lv in grid for c in w.levels[lv - 1].staircase_nums]
                assert len(set(cells)) == len(cells) and not set(cells) & set(stairs)
            for b in w.levels:
                lo, hi = SH.RANGES[b.level_num]
                assert len(b.room_nums) <= hi and (len(b.room_nums) >= lo or len(b.room_nums) == len(SH.essential(b)))
                cols = {c % 16 for c in b.room_nums}
                ps = D._pieces(b.room_nums)     # (owner 2026-12-08: up to 3 pieces, 3 rooms each at least, joined by
                assert max(cols) - min(cols) < 8 and len(ps) <= SH.MAX_PIECES   # stairways - the reach below)
                assert all(len(p) >= SH.MIN_PIECE for p in ps)
                assert D.neighbor(b.entrance_room, D.S) not in b.room_nums
                rooms = {r.room_num: r for r in b.rooms if r.room_num in b.room_nums}
                tr = {c: D._Trial(r.room_type, D._sides(r)) for c, r in rooms.items()}
                dl = D._dlinks(b, rooms)
                assert D._reach(tr, dl, b.entrance_room) == set(rooms) and D._back(tr, dl, b.entrance_room)
                assert rooms[moved[b.level_num][men[b.level_num]]].is_person
            # (owner 2026-12-04) Level 9's compass: Zelda's room
            from zora.rom.serialize.levels import derive_triforce_room_ptr
            l9 = next(x for x in w.levels if x.level_num == 9)
            zr = next(x.room_num for x in l9.rooms if x.enemy == D.Enemy.THE_KIDNAPPED and x.room_num in l9.room_nums)
            assert (l9.triforce_room_ptr if l9.triforce_room_ptr is not None else derive_triforce_room_ptr(l9)) == zr
            # (owner 2026-12-04) his room: dark until the Triforce of Power, its shutters opened by it (LAST_BOSS)
            gr = next(x for x in l9.rooms if x.enemy == D.Enemy.THE_BEAST and x.room_num in l9.room_nums)
            assert gr.item_info.is_dark and gr.secret_info.trigger == RoomAction.LAST_BOSS
            ew = next(x for x in l9.rooms if x.room_num == l9.entrance_room).walls
            assert (ew[D.E], ew[D.W], ew[D.N]) == (D.SOLID, D.SOLID, D.OPEN), (mode, seed)
            # (owner 2026-12-04) a T room's or chute's item: on land Link reaches (not always a drop square)
            for lv, rn in misplaced_drops(w.levels):
                r = next(x for x in lv.rooms if x.room_num == rn)
                rs = {x.room_num: x for x in lv.rooms if x.room_num in lv.room_nums}
                arr = D.arrivals(rs, D._dlinks(lv, rs), lv.entrance_room)
                assert r.room_type in D.SPLIT_TYPES, (lv.level_num, hex(rn))
                assert D._land_ok(r.layout_code, lv.item_position_table[r.item_position], arr[rn]), (lv.level_num, hex(rn))
        g = build(van, dungeons=mode, seed=3, dungeonset="shapes")
        assert R.apply_ips(van, R.make_ips(van, g)) == g
    print(var, "ok")

# (owner 2026-12-04) Shuffle Ganon and Zelda: Linked / Unlinked, over every set and mode
from zora.model.enums import Enemy
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for gz in ("linked", "unlinked"):
        for dset in ("1q", "2q", "shapes"):
            for mode in ("vanilla", "own", "all"):
                for seed in range(2):
                    out = bytearray(van)
                    space.reset(out)
                    D.shuffle(van, out, mode, random.Random(f"test gz {seed}"), dset, gz=gz)
                    l9 = D.LAST.levels[8]
                    rs = {r.room_num: r for r in l9.rooms if r.room_num in l9.room_nums}
                    g = next(c for c, r in rs.items() if r.enemy == Enemy.THE_BEAST)
                    z = next(c for c, r in rs.items() if r.enemy == Enemy.THE_KIDNAPPED)
                    gr, zr = rs[g], rs[z]
                    assert gr.item_info.is_dark and gr.room_action == RoomAction.LAST_BOSS and l9.boss_room == g
                    assert all(gr.walls[sd] in (D.SOLID, D.SHUTTER, WallType.BOMB_HOLE) for sd in D.Side)
                    assert all(zr.walls[sd] != D.SHUTTER for sd in D.Side)
                    assert any(zr.walls[sd] != D.SOLID and D.neighbor(z, sd) in rs for sd in D.zelda_sides(zr.layout_code))
                    gates = [(c, sd) for c, r in rs.items() if c != g for sd in D.Side
                             if r.walls[sd] == D.SHUTTER and D.neighbor(c, sd) == z]
                    if gz == "linked":      # each way into her: a shutter of a LAST_BOSS room, its only one
                        assert all(rs[c].room_action == RoomAction.LAST_BOSS and
                                   sum(rs[c].walls[x] == D.SHUTTER for x in D.Side) == 1 for c, _ in gates)
                        for sd in D.Side:
                            n = D.neighbor(z, sd)
                            if n in rs and n != g and rs[n].walls[sd.opposite] != D.SOLID:
                                assert rs[n].walls[sd.opposite] == D.SHUTTER and rs[n].room_action == RoomAction.LAST_BOSS
                    else:
                        assert not [c for c, r in rs.items() if c != g and r.room_action == RoomAction.LAST_BOSS]
                    before = {c: D._Trial(r.room_type, dict(D._sides(r))) for c, r in rs.items()}
                    for sd in D.Side:
                        if before[g].walls[sd] != WallType.BOMB_HOLE:
                            before[g].walls[sd] = D.SOLID
                    for c, r in rs.items():
                        if c != g and r.room_action == RoomAction.LAST_BOSS:
                            for sd in D.Side:
                                if r.walls[sd] == D.SHUTTER:
                                    before[c].walls[sd] = D.SOLID
                    links = D._dlinks(l9, rs)
                    got = D._reach(before, links, l9.entrance_room)
                    assert got == set(rs) - ({z} if gz == "linked" else set()), (var, gz, dset, mode, seed)
    print(var, "Ganon and Zelda ok")
