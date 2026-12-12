"""Shuffle Dungeon Items (owner 2026-12-02): after the rooms are shuffled, each level's items move.

Level by level (1-9), then the shrines:
  1. out: its map, compass and triforce (Ganon keeps his: Level 9's Triforce of Power stays), and its item deck
     placeholders that aren't in a cellar (the heart container rooms', Level 1's boomerang's, Level 2's magical
     boomerang's: gambit.deck finds them again by their items);
  2. out: its 5 rupees, keys and bomb packs (its pool);
  3. the items of 1. each into an eligible room (not the way in, an old man's or any person's, a turnstile, circle
     wall or single block room, nor a room whose push block makes stairs, nor a hungry Goriya's; nor Level 9's
     Ganon or Zelda rooms);
  4. each eligible room left, in a random order: 50/50 an item, if so one of its pool's, at random.
Then, while items are left from the pools, the 50/50 pass again over every level's and shrine's empty eligible
rooms. A room keeps its own rule: an item it drops when its monsters die still drops then; else it lies on the
floor. (Owner 2026-12-02) A dropping room (trigger 7) left without an item stops dropping (trigger 0): with the
no-item code it would drop a magical sword; (owner 2026-12-04) one with a shutter trigger 1, its shutters still
opening when it is cleared. The boss sound and darkness stay with the room (they share the item's
byte)."""
from dataclasses import replace

from . import dungeons as D
from .dungeons import Enemy, Item, RoomAction, RoomType

MOVE = (Item.MAP, Item.COMPASS, Item.TRIFORCE, Item.HEART_CONTAINER, Item.WOOD_BOOMERANG, Item.MAGICAL_BOOMERANG)
POOL = (Item.FIVE_RUPEES, Item.KEY, Item.BOMBS)
BARRED_TYPES = (RoomType.TURNSTILE_ROOM, RoomType.CIRCLE_WALL, RoomType.SINGLE_BLOCK_ROOM, RoomType.ENTRANCE_ROOM,
                RoomType.ZELDA_ROOM, RoomType.GANON_ROOM)


def _eligible(rooms: dict, entrance, table=None) -> list:
    from .dungeons import spot_for
    arr = ARRIVE.get(id(rooms), {})
    return [c for c, r in sorted(rooms.items()) if c != entrance and not r.is_person
            and (table is None or spot_for(r.layout_code, table, r.item_position, r.room_type,
                                           arr.get(c, set())) is not None)
            and r.room_type not in BARRED_TYPES
            and r.enemy not in (Enemy.THE_BEAST, Enemy.THE_KIDNAPPED, Enemy.HUNGRY_GORIYA)   # (2026-12-12: no bait room)
            and r.room_action not in (RoomAction.BLOCK_STAIRS,
                                                                          RoomAction.MONEY_OR_LIFE)]


TABLES = {}                             # (id of a room dict: its level's item positions)
ARRIVE = {}                             # (id of a room dict: the sides Link comes into each room by, gambit.dungeons)


def _set(r, item, table=None, arrive=None) -> None:
    r.item_info = replace(r.item_info, item=item)
    if table is not None and item != Item.NOTHING:      # (owner 2026-12-02) on a square the layout holds an item on
        from .dungeons import spot_for
        from zora.model.enums import ItemPosition
        r.item_position = ItemPosition(spot_for(r.layout_code, table, r.item_position, r.room_type, arrive))


def _pass(places, pool, rng) -> None:
    """The 50/50 pass: places [(rooms, cell)] in a random order; each empty one, 50/50, an item of the pool's."""
    places = list(places)
    rng.shuffle(places)
    for rooms, c in places:
        if not pool:
            return
        if rooms[c].item_info.item == Item.NOTHING and rng.random() < 0.5:
            _set(rooms[c], pool.pop(rng.randrange(len(pool))), TABLES.get(id(rooms)),
                 ARRIVE.get(id(rooms), {}).get(c, set()))


def shuffle(world, shrines, rng) -> dict:
    """world's levels 1-9, then shrines (gambit.shrines.plan's, their rooms changed in place). Returns
    {"left": items no room took (none, unless no room was empty)}."""
    areas = []
    for level in sorted(world.levels, key=lambda lv: lv.level_num):
        rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
        areas.append((rooms, level.entrance_room, level))
        TABLES[id(rooms)] = level.item_position_table
        ARRIVE[id(rooms)] = D.arrivals(rooms, D._dlinks(level, rooms), level.entrance_room)
    for sh in shrines or ():
        areas.append((sh["rooms"], sh["entrance"], None))
        TABLES[id(sh["rooms"])] = sh["item_positions"]
        ARRIVE[id(sh["rooms"])] = D.arrivals(sh["rooms"], {}, sh["entrance"])
    left = []
    every = []
    for rooms, entrance, level in areas:
        movers, pool = [], []
        table = TABLES[id(rooms)]
        ok = _eligible(rooms, entrance, table)
        shrine = level is None
        for c, r in sorted(rooms.items()):
            it = r.item_info.item
            if it in MOVE and not shrine:          # (a shrine's prize room holds its triforce: it stays)
                movers.append(it)
                _set(r, Item.NOTHING)
            elif it in POOL:
                pool.append(it)
                _set(r, Item.NOTHING)
        if level is not None and Item.TRIFORCE in movers:
            level.triforce_room_ptr = None          # (the compass: derived again as the level is written)
        free = [c for c in ok if rooms[c].item_info.item == Item.NOTHING]
        rng.shuffle(free)
        assert len(free) >= len(movers), (level.level_num if level else "shrine", movers)
        for it, c in zip(movers, free):
            _set(rooms[c], it, table, ARRIVE[id(rooms)].get(c, set()))
        _pass([(rooms, c) for c in ok], pool, rng)
        left += pool
        every += [(rooms, c) for c in ok]
    for _ in range(100):
        if not left or not any(rooms[c].item_info.item == Item.NOTHING for rooms, c in every):
            break
        _pass(every, left, rng)
    for rooms, _, _ in areas:                       # (no item, no drop; owner 2026-12-04: a room with a shutter still
        for r in rooms.values():                    #  opens it when cleared - NONE left it shut for good)
            if r.item_info.item == Item.NOTHING and r.room_action == RoomAction.ALL_DEAD_ITEM:
                shut = D.SHUTTER in [r.walls[s] for s in D.Side]
                r.secret_info = replace(r.secret_info, trigger=RoomAction.ALL_DEAD if shut else RoomAction.NONE)
    TABLES.clear()
    ARRIVE.clear()
    return {"left": left}
