"""python3 tests/test_items.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). Shuffle Dungeon Items
(gambit.items)."""
import collections, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import dungeons as D, items as IT, rom as R
from gambit.dungeons import Item, RoomAction
from gambit.build import build


def tally(world):
    return collections.Counter(r.item_info.item for lv in world.levels for r in lv.rooms if r.room_num in lv.room_nums)


for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    got = []
    orig = IT.shuffle
    drops = []                                  # (the rooms that dropped an item before the shuffle)

    def wrap(w, s, r):
        drops[:] = [rm for lv in w.levels for rm in lv.rooms if rm.room_action == RoomAction.ALL_DEAD_ITEM] + \
                   [rm for sh in s or () for rm in sh["rooms"].values() if rm.room_action == RoomAction.ALL_DEAD_ITEM]
        x = orig(w, s, r)
        got.append((w, s, x))
        return x
    IT.shuffle = wrap
    for dset in ("1q", "2q", "shapes"):
        for mode in ("vanilla", "own", "all"):
            for seed in range(3):
                for shrines in (False, True):
                    got.clear()
                    if dset == "shapes":
                        before = None
                    else:
                        w0 = D.parse(van)
                        D.prepare(w0, dset)
                        before = tally(w0)
                    out = build(van, "gambit", "none", seed, mode, "off", (), shrines=shrines, dungeonset=dset,
                                items=True)
                    (world, plan, res), = got
                    assert not res["left"]
                    after = tally(world)
                    for it in (Item.MAP, Item.COMPASS, Item.TRIFORCE, Item.HEART_CONTAINER, Item.TRIFORCE_OF_POWER):
                        if before is not None:
                            assert after[it] == before[it], (dset, mode, seed, it)
                    for lv in world.levels:
                        rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
                        ok = set(IT._eligible(rooms, lv.entrance_room))
                        for c, r in rooms.items():
                            if r.item_info.item in IT.MOVE + IT.POOL and r.item_info.item != Item.TRIFORCE_OF_POWER:
                                assert c in ok, (dset, mode, seed, lv.level_num, hex(c), r.item_info.item)
                            assert not (r.item_info.item == Item.NOTHING and r.room_action == RoomAction.ALL_DEAD_ITEM)
                    for r in drops:             # (owner 2026-12-04) one with a shutter still opens it when cleared
                        if D.SHUTTER in [r.walls[sd] for sd in D.Side]:
                            assert r.room_action in (RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM), (dset, mode, seed)
                    assert R.apply_ips(van, R.make_ips(van, out)) == out
    IT.shuffle = orig
    print(var, "ok")
