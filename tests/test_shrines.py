"""python3 tests/test_shrines.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). Shrines A-D."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import dungeons as D, shrines as SR, overworld as O, rom as R
from gambit.build import build
from zora.model.enums import WallType, RoomType
from zora.model.room_grid import neighbor

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for dset in ("1q", "2q", "shapes"):
        for seed in range(8):
            plan, block = SR.plan(D.parse(van), dset, random.Random(f"test shrines {seed}"))
            assert len(plan) == 4 and sum(len(sh["cells"]) for sh in plan) <= SR.CELLS
            assert len({sh["host"] for sh in plan}) == 4 and all(h in SR.SOURCES[dset] for h in (sh["host"] for sh in plan))
            used = set()
            for sh in plan:
                assert sh["host"] in SR.ENEMY_SETS[sh["enemy_set"]] and sh["guardian_from"] in SR.BOSS_SETS[sh["boss_set"]]
            for sh in plan:
                cells, rooms = set(sh["cells"]), sh["rooms"]
                assert 12 <= len(cells) <= 16 and max(cells) < SR.CELLS and not cells & used
                used |= cells
                cols = {c % 16 for c in cells}
                assert max(cols) - min(cols) < 8 and len(D._pieces(cells)) == 1
                e, g, p = sh["entrance"], sh["guardian"], sh["prize"]
                assert neighbor(e, D.S) not in cells and rooms[e].walls[D.S] == WallType.OPEN_DOOR
                assert rooms[g].enemy in SR.GUARDS
                pn = [sd for sd in D.Side if neighbor(p, sd) in cells and rooms[p].walls[sd] != WallType.SOLID_WALL]
                assert len(pn) == 1 and neighbor(p, pn[0]) == g and rooms[g].walls[pn[0].opposite] == WallType.SHUTTER_DOOR
                kinds = {}
                for c in cells:
                    for sd in (D.E, D.S):
                        n = neighbor(c, sd)
                        if n in cells:
                            a, b = rooms[c].walls[sd], rooms[n].walls[sd.opposite]
                            assert WallType.WALK_THROUGH_WALL_1 not in (a, b) and WallType.WALK_THROUGH_WALL_2 not in (a, b)
                            if p in (c, n) or (a, b) == (WallType.SOLID_WALL,) * 2:
                                continue
                            kinds[(c, sd)] = (a, b)
                assert sum(1 for v in kinds.values() if v == (WallType.OPEN_DOOR,) * 2) <= 2
                assert sum(1 for v in kinds.values() if WallType.BOMB_HOLE in v) <= 2
                assert all(set(v) <= {WallType.SHUTTER_DOOR, WallType.OPEN_DOOR} or v[0] == v[1] for v in kinds.values())
                assert not any(r.room_type in D.STAIR_TYPES for r in rooms.values())
                tr = {c: D._Trial(r.room_type, D._sides(r)) for c, r in rooms.items()}
                assert D._reach(tr, {}, e) == cells and D._back(tr, {}, e)
        for ow in ("gambit", "1q", "2q", "chaos"):
            q = 2 if ow == "2q" else 1
            plain = build(van, ow, seed=4, dungeonset=dset, relics="off")     # (relics off: their potion shops
            out = build(van, ow, seed=4, dungeonset=dset, shrines=True, relics="off")   #  out of the count)
            assert R.apply_ips(van, R.make_ips(van, out)) == out
            dest = lambda rom: [rom[O.B + s] >> 2 for s in range(128) if O.ways_in(rom, s, q, True)]
            assert sorted(d for d in dest(out) if d in SR.DESTS) == list(SR.DESTS)
            # (owner 2026-12-05) the letter cave is shrine C (a second one a potion shop): no letter cave left
            lt = dest(plain).count(SR.LETTER_CAVE)
            assert lt and SR.LETTER_CAVE not in dest(out)
            assert dest(out).count(SR.POTION_SHOP) == dest(plain).count(SR.POTION_SHOP) - 4 + (lt - 1)   # (and the smuggler's hint)
    print(var, "ok")
