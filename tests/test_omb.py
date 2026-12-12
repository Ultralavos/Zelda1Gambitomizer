"""python3 tests/test_omb.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). The old man boss (gambit.omb):
his room where Zelda's was (shut, the compass's, his person and no item), Zelda's hidden room (her layout, every wall
solid, no level's), the stairway from his room to hers, his words, his code in bank 10 behind bank 9's TO10; only
with Random Shapes, New Enemies and Ganon and Zelda not shuffled or linked."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import omb as OB, dungeons as DG, rom as R
from gambit.build import build
from zora.model.enums import RoomType, Enemy

assert not OB.chosen(5, "1q", "no", True) and not OB.chosen(5, "shapes", "unlinked", True)
assert not OB.chosen(5, "shapes", "no", False)
assert 0 < sum(OB.chosen(s, "shapes", "no", True) for s in range(3000)) < 90      # (about 1 in 100)
OB.FORCE["on"] = True
for var, gz in (("GAMBIT_PRG1", "no"), ("GAMBIT_PRG0", "linked")):
    src = open(os.environ[var], "rb").read()
    for seed in (3, 8):
        out = build(src, "gambit", "none", seed, "all", "on", dungeonset="shapes", enemies=True, ganonzelda=gz,
                    shrines=True, items=True)
        L = dict(OB.LAST)
        lv = DG.LAST.levels[8]
        o, h, t = lv.block.room(L["room"]), lv.block.room(L["zelda"]), lv.block.staircase(L["stair"])
        assert int(o.enemy) == OB.PERSON and o.item_info.item.name == "NOTHING" and o.room_type == RoomType.PLAIN_ROOM
        assert all(getattr(o.walls, sd).name in ("SOLID_WALL", "SHUTTER_DOOR") for sd in ("north", "south", "east", "west"))
        assert h.enemy == Enemy.THE_KIDNAPPED and h.room_type == RoomType.ZELDA_ROOM, (var, gz, seed, h.enemy, h.room_type, h.layout_info)
        assert all(getattr(h.walls, sd).name == "SOLID_WALL" for sd in ("north", "south", "east", "west"))
        assert L["zelda"] not in lv.room_nums and L["stair"] in lv.staircase_nums
        assert (t.left_exit, t.right_exit) == (L["room"], L["zelda"]) and (t.exit_x, t.exit_y) == L["exit"]
        assert lv.triforce_room_ptr == L["room"]
        assert not any(r.enemy == Enemy.THE_KIDNAPPED for r in lv.rooms), "Zelda in a level room"
        b10 = out[R.off(10, 0x8000):R.off(10, 0x8000) + 0x100]
        assert any(b10), "bank 10's code"
        print(var, gz, seed, "his room", hex(L["room"]), "hers", hex(L["zelda"]), "stairway", hex(L["stair"]))
OB.FORCE["on"] = None
print("ok")
