"""Dungeon Room Shuffle (owner 2026-12-02): vanilla, own (each level's rooms dealt over its own cells), all
(the layouts mixed between the levels first: mix()).

Own: every room of a level is a card (its layout and push block, monsters, item and trigger, palettes); the cells
(the level's place on the map) stay. The entrance card goes to a cell whose south side isn't the level's own (the
map's edge or another level's room), the rest are dealt at random. Level 9: Zelda first, to a cell with one of the
level's below it for Ganon (who keeps his walls); the old man at the gate right above the entrance. A push block that
opens shutters keeps them (they move with its room); every other shutter becomes an open door. The doors between
the level's cells are dealt again (each axis keeps the level's own mix: open, locked, bomb, walk-through, solid),
with: a narrow stair room's east side solid; Zelda's north, west and east solid; Level 9's way in: east and west
solid, an open door north to the gate's old man (owner 2026-12-04). Then every room must be reachable
from the entrance, as the owner's rules walk it (a horizontal chute joins east and west only, a vertical one north
and south, a T room east, north and west; a transport stairway joins its two rooms); else deal the doors again
(and after a while the rooms). The stairways keep their pairs and cellars follow their rooms.

The levels are read and written with ZORA (its model and level writer), from the clean ROM."""
import os
import random
import sys

ZORA = os.environ.get("ZORA_PATH", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "zora"))
if ZORA not in sys.path:
    sys.path.insert(0, ZORA)

from zora.model.enums import Enemy, Item, ItemPosition, RoomAction, RoomType, Side, WallType  # noqa: E402
from zora.model.rooms import SecretInfo                                   # noqa: E402
from zora.generate.drop_squares import drop_squares as _zora_drops        # noqa: E402
from zora.generate.shapes.enemies import monster_barred                   # noqa: E402
from zora.generate.shapes.bosses import boss_barred                       # noqa: E402
from zora.model.room_grid import neighbor                                 # noqa: E402

MODES = ("vanilla", "own", "all")
SETS = ("1q", "2q", "shapes")                         # (owner 2026-12-02) the dungeons: the first quest's or the second's
BLOCK_POINTERS = 0x18010                    # (file) bank 6 $8000: the first quest's level block pointers (level * 2)
BLOCK_HIGH = (0x87, 0x8A, 0x8D, 0x90)       # 1Q 1-6, 1Q 7-9, 2Q 1-6, 2Q 7-9 ($8700 ...)
QUEST_BRANCHES = (0x112DC, 0x1135D, 0x1139D)   # (file) the rope's and the Stalfos' quest tests: BEQ; BNE = 2Q's
OPEN, SOLID, SHUTTER = WallType.OPEN_DOOR, WallType.SOLID_WALL, WallType.SHUTTER_DOOR
N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
CHUTE_H, CHUTE_V = RoomType.HORIZONTAL_CHUTE_ROOM, RoomType.VERTICAL_CHUTE_ROOM


def parse(src: bytes):
    from zora.rom.parse.rom_file import parse_rom
    return parse_rom(src)               # (the player's own: the levels' palettes, Link's colors in them, are written back)


def prepare(world, dset: str):
    """The set's levels as world.levels / world.blocks (2Q: copies of the second quest's, as ZORA's Dungeon quest
    makes them: its level information with the second quest's replacement bytes). Returns the blocks' slots."""
    assert dset in SETS, dset
    if dset != "2q":
        return (0, 1)
    from zora.generate.steps.dungeon_quest import SetSource, vanilla_set
    blocks, levels = [], []
    for i in range(2):
        b, lv = vanilla_set(world, i, SetSource.SECOND_QUEST)
        blocks.append(b)
        levels += lv
    world.blocks, world.levels = blocks, levels
    return (2, 3)


CHOICE_MEN = (Enemy.MUGGER,)          # (and each level's choice old man, gambit.oldman: a door behind them may be)
ELDERS = (Enemy.ELDER, Enemy.ELDER_2, Enemy.ELDER_3, Enemy.ELDER_4, Enemy.ELDER_5, Enemy.ELDER_6)


def old_men(world, rng) -> dict:
    """(owner 2026-12-02) The second quest's levels: each level's old man for the choice ({level: cell}): its hint
    old man nearest the entrance (Level 9: not the gatekeeper above it); a level with none gets one, in a room of
    its own (an ordinary room with no item, stairs, push block, shutter or boss made a black room with an old man)."""
    out = {}
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
        e = level.entrance_room
        gate = e - 16 if level.level_num == 9 else None
        dist = lambda c: abs(c % 16 - e % 16) + abs(c // 16 - e // 16)
        have = sorted((c for c, r in rooms.items() if r.is_person and r.enemy in ELDERS and c != gate), key=dist)
        if have:
            out[level.level_num] = have[0]
            continue
        ends = _ends(level)
        ok = [c for c, r in rooms.items() if c != e and c not in ends and c != level.boss_room
              and not r.is_person and r.item_info.item == Item.NOTHING and r.room_action in (RoomAction.NONE,
              RoomAction.ALL_DEAD) and r.room_type not in (RoomType.TRIFORCE_ROOM, RoomType.ENTRANCE_ROOM,
              RoomType.NARROW_STAIR_ROOM, RoomType.ZELDA_ROOM, RoomType.GANON_ROOM)]
        c = rng.choice(sorted(ok))
        r = rooms[c]
        for side in Side:                       # (nothing left to beat: its shutters open)
            if r.walls[side] == SHUTTER:
                r.walls[side] = OPEN
        r.enemy_info = type(r.enemy_info)(enemy=Enemy.ELDER, count_index=0)
        r.layout_info = type(r.layout_info)(room_type=RoomType.BLACK_ROOM, movable_block=False)
        r.palette_0, r.palette_1 = 2, 0
        r.secret_info = SecretInfo(RoomAction.NONE, r.item_position)
        out[level.level_num] = c
    return out


def slots(dset: str):
    return (2, 3) if dset == "2q" else (0, 1)


def block_address(slot: int) -> int:
    from zora.rom.layout import LEVEL_1_6_DATA_ADDRESS
    return LEVEL_1_6_DATA_ADDRESS + 0x300 * slot


WALK = set(".:_")                       # (zora.generate.item_spots.FLOORS: floor, sand, black)


def _walk(layout: int, spot: int) -> bool:
    from zora.generate.item_spots import square_at
    return square_at(layout, spot) in WALK


def drop_squares(layout: int) -> frozenset:
    """(2026-12-08) zora's drop squares of a layout that are floor: its table counts a water layout's water (a key
    stood in Level 1's moat ring, $14, at $C9)."""
    return frozenset(s for s in _zora_drops(layout) if _walk(layout, s))


SPLIT = {}                              # (layout id: {square: the doors' sides its land reaches})
SPLIT_TYPES = (RoomType.T_ROOM, CHUTE_H, CHUTE_V)
DOOR_SQUARES = {N: ((5, 0), (6, 0)), S: ((5, 6), (6, 6)), W: ((0, 3),), E: ((11, 3),)}   # (column, row)


def land_sides(layout: int) -> dict:
    """(owner 2026-12-04) A split room's land (floor, sand, black: not water, blocks, statues or stairs), each square
    -> the sides whose doors its piece of land reaches."""
    from zora.generate.item_spots import FLOORS, LAYOUT_ID_MASK
    lid = layout & LAYOUT_ID_MASK
    if lid not in SPLIT:
        rows = FLOORS[lid]
        land = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in WALK}
        out, seen = {}, set()
        for start in sorted(land):
            if start in seen:
                continue
            piece, todo = set(), [start]
            while todo:
                x, y = todo.pop()
                if (x, y) in piece or (x, y) not in land:
                    continue
                piece.add((x, y))
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            seen |= piece
            sides = frozenset(sd for sd, sqs in DOOR_SQUARES.items() if any(q in piece for q in sqs))
            out.update({q: sides for q in piece})
        SPLIT[lid] = out
    return SPLIT[lid]


def _land_ok(layout: int, spot: int, arrive) -> bool:
    """(owner 2026-12-04: T rooms and chutes) An item square whose land Link reaches from a side he arrives by: a T
    room's south land from the south, its east / west / north land from those; a chute's inside from its two ends,
    each outside from that side. Arriving up stairs (None): any land."""
    from zora.generate.item_spots import FIRST_COLUMN_X, FIRST_ROW_Y, SPOT_X_SHIFT, SPOT_Y_MASK
    q = ((spot >> SPOT_X_SHIFT) - FIRST_COLUMN_X, (spot & SPOT_Y_MASK) - FIRST_ROW_Y)
    sides = land_sides(layout).get(q)
    return sides is not None and (None in arrive or bool(sides & set(arrive)))


def arrivals(rooms: dict, links: dict, entrance, start=S) -> dict:
    """The sides Link comes into each room by (None: up stairs), walking as _reach does."""
    seen, todo, out = set(), [(entrance, start)], {}
    while todo:
        c, a = todo.pop()
        if (c, a) in seen:
            continue
        seen.add((c, a))
        out.setdefault(c, set()).add(a)
        r = rooms[c]
        for b in Side:
            if not passes(r.room_type, a, b) or r.walls[b] == SOLID or (c == entrance and b == S and start == S):
                continue
            n = neighbor(c, b)
            if n in rooms:
                todo.append((n, b.opposite))
        for t in links.get(c, ()):
            todo.append((t, None))
    return out


def spot_for(layout: int, table: list, now: int, room_type=None, arrive=None):
    """(owner 2026-12-02: a rule per room layout for where items stand) A room's item position: its own if it is one
    of the layout's drop squares (zora.generate.drop_squares: floor Link reaches from every door the layout takes),
    else the first of the level's four that is; else one not on a block, statue or stairs (item_spots); None: none.
    (Owner 2026-12-04) A T room or chute (room_type) with the sides Link arrives by (arrive): only land he reaches
    from one of them (_land_ok); not reached at all (arrive empty): none."""
    from zora.generate.item_spots import is_item_spot
    if room_type in SPLIT_TYPES and arrive is not None:
        ok = [k for k in range(4) if _land_ok(layout, table[k], arrive)]
        sq = drop_squares(layout)
        drops = [k for k in ok if table[k] in sq]
        return next(iter(([now] if now in drops else []) + drops + ([now] if now in ok else []) + ok), None)
    sq = drop_squares(layout)
    for good in (sq & _open_land(layout), sq):      # (2026-12-08) first floor Link walks to from the doors, not an
        if table[now] in good:                      #  island in a moat (the ladder's)
            return now
        k = next((k for k in range(4) if table[k] in good), None)
        if k is not None:
            return k
    if is_item_spot(layout, table[now]) and _walk(layout, table[now]):
        return now
    return next((k for k in range(4) if is_item_spot(layout, table[k]) and _walk(layout, table[k])), None)


def _open_land(layout: int) -> set:
    """(owner 2026-12-05) The squares (spot numbers) Link can walk to from the room's edges: not a pocket walled in by
    blocks (the diamond's middle, around its stairs)."""
    land = {xx << 4 | yy for xx in range(0x2, 0xE) for yy in range(0x6, 0xD) if _walk(layout, xx << 4 | yy)}
    todo = [s for s in land if (s >> 4) in (0x2, 0xD) or (s & 15) in (0x6, 0xC)]
    seen = set(todo)
    while todo:
        s = todo.pop()
        for n in (s - 16, s + 16, s - 1, s + 1):
            if n in land and n not in seen:
                seen.add(n)
                todo.append(n)
    return seen


DIAMOND_EXIT = (6, 9)                   # (the game's own: left of the diamond, outside it)


def exit_for(layouts, x: int, y: int, diamond: bool = False) -> tuple:
    """(owner 2026-12-02) Where Link comes up out of stairs into their rooms (one place for both a transport's
    rooms): the stairs' own if it is floor in each (not a block, statue, the stairs or water) that he can walk away
    from (owner 2026-12-05: not inside the diamond), else the nearest such square. diamond: a diamond stair room's
    stairs: its own place first, left of the diamond (owner 2026-12-05: a moved stairway kept its old room's)."""
    lands = [_open_land(lay) for lay in layouts]
    ok = lambda xx, yy: all((xx << 4 | (yy + 1)) in land for land in lands)        # (Link at X * 16, Y * 16 + $0D
    if diamond:                                                                     #  (bank 5 $8F0A): his feet in
        x, y = DIAMOND_EXIT                                                         #  the square below Y's)
    if ok(x, y):
        return x, y
    cand = [(xx, yy) for xx in range(0x2, 0xE) for yy in range(0x5, 0xC) if ok(xx, yy)]
    assert cand, ("stairs: no square to come up on", [hex(v) for v in layouts])
    return min(cand, key=lambda p: (abs(p[0] - x) + abs(p[1] - y), p))


def _move_item(level, own: dict, arr: dict, c):
    """(Owner 2026-12-04) A T room's or chute's item with no square on land Link reaches (the level's four item
    positions all elsewhere): to the nearest empty room that can hold an item, on a square it may stand on (a room
    that drops it still drops it there; the old room stops dropping). Returns the new room or None."""
    from dataclasses import replace
    from .items import BARRED_TYPES
    r = own[c]
    table = level.item_position_table
    dist = lambda d: abs((d & 15) - (c & 15)) + abs((d >> 4) - (c >> 4))
    for d in sorted(own, key=lambda d: (dist(d), d)):
        t = own[d]
        if d == c or d == level.entrance_room or d not in arr or t.item_info.item != Item.NOTHING or t.is_person \
                or t.room_type in BARRED_TYPES or t.room_action in (RoomAction.BLOCK_STAIRS, RoomAction.MONEY_OR_LIFE):
            continue
        k = spot_for(t.layout_code, table, t.item_position, t.room_type, arr[d])
        if k is None:
            continue
        t.item_info = replace(t.item_info, item=r.item_info.item)
        t.item_position = ItemPosition(k)
        if r.item_info.item == Item.TRIFORCE:
            level.triforce_room_ptr = None      # (the compass: derived again as the level is written)
        r.item_info = replace(r.item_info, item=Item.NOTHING)
        if r.room_action == RoomAction.ALL_DEAD_ITEM:   # (owner 2026-12-04: with a shutter, still opened when cleared)
            shut = SHUTTER in [r.walls[sd] for sd in Side]
            r.secret_info = replace(r.secret_info, trigger=RoomAction.ALL_DEAD if shut else RoomAction.NONE)
        return d
    return None


def fix_spots(world) -> list:
    """Every level room's item on a square that holds one, every stairway's way out on floor. Returns the rooms
    whose item has nowhere to stand (none expected)."""
    bad = []
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms}
        table = level.item_position_table
        own = {c: rooms[c] for c in level.room_nums if c in rooms}
        arr = arrivals(own, _dlinks(level, own), level.entrance_room)
        for c in level.room_nums:
            r = rooms.get(c)
            if r is None or r.item_info.item == Item.NOTHING:
                continue
            k = spot_for(r.layout_code, table, r.item_position, r.room_type, arr.get(c, set()))
            if k is None and r.room_type in SPLIT_TYPES:
                to = _move_item(level, own, arr, c)     # (owner 2026-12-04: no land Link reaches holds it)
                if to is None:
                    bad.append((level.level_num, c))
            elif k is None:
                bad.append((level.level_num, c))
            elif k != r.item_position:
                r.item_position = ItemPosition(k)
        for st in level.staircase_rooms:
            ends = [st.return_dest] if st.room_type == RoomType.ITEM_STAIRCASE else [st.left_exit, st.right_exit]
            lays = [rooms[e].layout_code for e in ends if e is not None and e in rooms]
            dia = any(rooms[e].room_type == RoomType.DIAMOND_STAIR_ROOM for e in ends if e is not None and e in rooms)
            if lays:
                st.exit_x, st.exit_y = exit_for(lays, st.exit_x, st.exit_y, dia)
    return bad


def write(out: bytearray, world, dset: str = "1q") -> None:
    """The set's two level blocks (in their own slots), the levels' block pointers and the nine levels' information
    blocks; with 2Q, the monsters' quest tests take the second quest's way."""
    from zora.rom.layout import LEVEL_INFO_ADDRESS, LEVEL_INFO_SIZE
    from zora.rom.serialize.levels import encode_level_block, _serialize_level_info
    fix_spots(world)
    # (owner 2026-12-04) Ganon's room must stay dark: lit, the game never ends Link's Triforce hold as the fight
    # starts (Link frozen; Random Shapes' lit rooms did it before 0.168)
    for lv in world.levels:
        for r in lv.rooms:
            if r.enemy == Enemy.THE_BEAST and r.room_num in lv.room_nums:
                assert r.item_info.is_dark, "Ganon's room lit"
            if r.enemy == Enemy.HUNGRY_GORIYA and r.room_num in lv.room_nums:   # (owner 2026-12-05)
                assert SHUTTER not in [r.walls[sd] for sd in Side], ("a shutter in the bait room", lv.level_num)
    code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
    for slot, block in zip(slots(dset), world.blocks):
        enc = encode_level_block(block, code)
        out[block_address(slot):block_address(slot) + len(enc)] = enc
    for lv in range(1, 10):
        out[BLOCK_POINTERS + 2 * lv] = 0x00
        out[BLOCK_POINTERS + 2 * lv + 1] = BLOCK_HIGH[slots(dset)[0 if lv <= 6 else 1]]
    for a in QUEST_BRANCHES:
        assert out[a] in (0xF0, 0xD0) and out[a - 5:a] == bytes.fromhex("a416b92d06"), hex(a)
        out[a] = 0xD0 if dset == "2q" else 0xF0
    exit_hook(out)
    for lv in world.levels:
        o = LEVEL_INFO_ADDRESS + lv.level_num * LEVEL_INFO_SIZE
        blk = bytearray(out[o:o + LEVEL_INFO_SIZE])
        _serialize_level_info(lv, blk)
        out[o:o + LEVEL_INFO_SIZE] = blk


def _sides(room) -> dict:
    return {side: room.walls[side] for side in Side}


def _links(level) -> dict:
    """Transport stairways: room -> the room at the other end."""
    out = {}
    for st in level.staircase_rooms:
        if st.room_type == RoomType.TRANSPORT_STAIRCASE and st.left_exit is not None:
            out[st.left_exit], out[st.right_exit] = st.right_exit, st.left_exit
    return out


STAIR_TYPES = (RoomType.NARROW_STAIR_ROOM, RoomType.SPIRAL_STAIR_ROOM)


def has_stairs(room) -> bool:
    """A room Link can go down from: a stair room (the diamond one with its block), or a push block that shows
    stairs."""
    return room.room_type in STAIR_TYPES or (room.room_type == RoomType.DIAMOND_STAIR_ROOM and room.movable_block) \
        or room.room_action == RoomAction.BLOCK_STAIRS


def _dlinks(level, rooms) -> dict:
    """Transport stairways as Link takes them: room -> [rooms], from an end with stairs (2Q has one-way ones: an end
    with none is only arrived at)."""
    out = {}
    for a, b in _links(level).items():
        if a in rooms and b in rooms and has_stairs(rooms[a]):    # (gambit.omb: Zelda's hidden room, no level's)
            out.setdefault(a, []).append(b)
    return out


def passes(room_type, a, b) -> bool:
    """Can Link go from side a (None: up the stairs) to side b inside a room of this layout (the owner's rules)?"""
    if a is None:
        return True
    if room_type == CHUTE_H:
        return {a, b} <= {E, W}
    if room_type == CHUTE_V:
        return {a, b} <= {N, S}
    if room_type == RoomType.T_ROOM:
        return {a, b} <= {N, E, W} or a == b
    return True


def reachable(level, rooms: dict, entrance: int) -> set:
    """The level's cells Link reaches from the entrance (arriving from the south)."""
    return _reach(rooms, _dlinks(level, rooms), entrance)


def _bomb_repair(trial, links, e, walls, fixed, rooms, most=3) -> bool:
    """(owner 2026-12-02, second quest; 2026-12-04 Random Shapes too) A room left out: up to `most` solid walls
    between a room Link reaches and one he doesn't become bomb walls (both sides; never a forced one: the old man's
    north, the narrow stair room's east, Zelda's). True if every room is then reached and left."""
    cells = set(trial)
    for _ in range(most):
        got = _reach(trial, links, e)
        if got == cells and _back(trial, links, e):
            return True
        spots = sorted((c, sd) for c in sorted(got) for sd in Side
                       if (n := neighbor(c, sd)) in cells and n not in got and walls[c][sd] == SOLID
                       and walls[n][sd.opposite] == SOLID and (c, sd) not in fixed and (n, sd.opposite) not in fixed)
        if not spots:
            return False
        c, sd = spots[0]
        n = neighbor(c, sd)
        walls[c][sd] = walls[n][sd.opposite] = WallType.BOMB_HOLE
    return _reach(trial, links, e) == cells and _back(trial, links, e)


def own(world, level_num: int, rng, shutters: dict = None, bombs: bool = False, pools: dict = None,
        anywhere: bool = True, choice: int = None) -> dict:
    """Shuffle one level's rooms over its own cells. Returns {old cell: new cell}. shutters: {cell: sides} for the
    push-block door rooms whose shutters are not their cell's (the All Dungeons mix)."""
    level = world.levels[level_num - 1]
    cells = sorted(level.room_nums)
    rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
    cards = {c: dict(enemy_info=r.enemy_info, layout_info=r.layout_info, item_info=r.item_info,
                     secret_info=r.secret_info, palette_0=r.palette_0, palette_1=r.palette_1)
             for c, r in rooms.items()}
    walls0 = {c: _sides(r) for c, r in rooms.items()}
    entrance0 = level.entrance_room
    zelda0 = next((c for c, r in rooms.items() if r.room_type == RoomType.ZELDA_ROOM), None)
    ganon0 = next((c for c, r in rooms.items() if r.room_type == RoomType.GANON_ROOM), None)
    gate0 = None
    if level_num == 9:
        gate0 = entrance0 - 16 if rooms.get(entrance0 - 16) is not None and rooms[entrance0 - 16].is_person else None
    carried = {c: {s: t for s, t in walls0[c].items() if t == SHUTTER}
               for c, r in rooms.items() if r.room_action == RoomAction.BLOCK_DOOR}
    if shutters is not None:
        carried = {c: {s: SHUTTER for s in sides} for c, sides in shutters.items()}
    if ganon0 is not None:                  # (Random Shapes, owner 2026-12-04: only his door to Zelda; his others are
        carried[ganon0] = dict(walls0[ganon0]) if pools is None else {N: walls0[ganon0][N]}   # dealt, shutters his side)
    if zelda0 is not None:
        carried[zelda0] = dict(walls0[zelda0])
    given, pools = pools, {E: [], S: []}
    for c in cells:
        for side in (E, S):
            n = neighbor(c, side)
            if n in rooms and given is None:
                pools[side].append((walls0[c][side], walls0[n][side.opposite]))   # (2Q's one-way pairs too)
    budget = None
    if given is not None:                   # (Random Shapes: the level's own pairs, from its first-quest cells)
        # (owner 2026-12-04) solid walls dealt between rooms: the first-quest level's share of its pairs, never
        # more than its count; the forced ones below (north of an old man not a choice one, east of a narrow stair
        # room, Zelda's north, east and west) on top. A solid pair over it: EXTRA (a bomb wall, a shutter or a
        # locked door 30% each, open 10%)
        vsol = sum(SOLID in p for side in (E, S) for p in given[side])
        vpairs = sum(len(given[side]) for side in (E, S))
        shape_pairs = sum(1 for c in cells for side in (E, S) if neighbor(c, side) in rooms)
        target = min(vsol, round(vsol * shape_pairs / vpairs)) if vpairs else 0
        if vsol and shape_pairs:            # (owner 2026-12-04: a level with a solid wall keeps one - Level 4 exactly 1)
            target = max(target, 1)
        given = {side: list(given[side]) or [(OPEN, OPEN)] for side in (E, S)}
        pools = {side: list(given[side]) for side in (E, S)}
    # the way in (owner 2026-12-02): any cell whose south isn't one of the level's own rooms (exit_hook: south out of
    # the way in leaves the level; the game itself only leaves south off the map's bottom row)
    edge = [c for c in cells if (neighbor(c, S) not in rooms if anywhere else c >= 0x70)]
    # a level in pieces (joined only by transport stairways, as the second quest's): the stairway rooms stay put, so
    # each piece keeps its way in
    pinned = set(_links(level)) if len(_pieces(cells)) > 1 else set()
    dlinks = _dlinks(level, rooms)
    for attempt in range(400):
        # place the cards
        free = [c for c in cells if c not in pinned]
        where = {c: c for c in pinned}
        if zelda0 is not None:
            spots = [c for c in free if neighbor(c, S) in rooms and neighbor(c, S) in free]
            z = rng.choice(spots)
            where[zelda0], where[ganon0] = z, neighbor(z, S)
            free.remove(z), free.remove(neighbor(z, S))
        ents = [c for c in edge if c in free and (gate0 is None or (neighbor(c, N) in free))
                and (not pinned or _piece_of(cells, c) == _piece_of(cells, entrance0))]
        if not ents:
            continue
        e = rng.choice(ents)
        where[entrance0] = e
        free.remove(e)
        if gate0 is not None:
            where[gate0] = neighbor(e, N)
            free.remove(neighbor(e, N))
        rest = [c for c in cells if c not in where]
        rng.shuffle(free)
        where.update(zip(rest, free))
        new = {where[c]: c for c in cells}           # new cell -> its card's old cell
        for tries in range(60):
            walls = {c: {s: SOLID for s in Side} for c in cells}
            fixed = set()
            for c in cells:                         # carried walls; the ones they face
                old = new[c]
                for side, t in carried.get(old, {}).items():
                    walls[c][side] = t
                    fixed.add((c, side))
                    n = neighbor(c, side)
                    if n in rooms:
                        walls[n][side.opposite] = OPEN if t == SHUTTER else t
                        fixed.add((n, side.opposite))
            clash = False
            for c in cells:                         # forced solid sides
                rt = cards[new[c]]["layout_info"].room_type
                forced = [E] if rt == RoomType.NARROW_STAIR_ROOM else ([N, E, W] if new[c] == zelda0 else [])
                if (rooms[new[c]].is_person and rooms[new[c]].enemy not in CHOICE_MEN and new[c] != gate0
                        and new[c] != choice and N not in forced):  # (owner 2026-12-03: no door behind an old
                    forced = forced + [N]           #  man; the muggers and Gambit's choice old men may have one)
                if gate0 is not None and new[c] == entrance0:
                    forced = forced + [E, W]        # (owner 2026-12-04) Level 9's way in: only the door north
                for side in forced:
                    n = neighbor(c, side)
                    if ((c, side) in fixed and walls[c][side] != SOLID) or \
                            (n in rooms and (n, side.opposite) in fixed and walls[n][side.opposite] != SOLID):
                        clash = True
                    walls[c][side] = SOLID
                    fixed.add((c, side))
                    n = neighbor(c, side)
                    if n in rooms:
                        walls[n][side.opposite] = SOLID
                        fixed.add((n, side.opposite))
            if gate0 is not None:                   # (owner 2026-12-04) ... to the gate's old man: an open door
                g = neighbor(e, N)
                if ((e, N) in fixed and walls[e][N] != OPEN) or ((g, S) in fixed and walls[g][S] != OPEN):
                    clash = True
                walls[e][N] = walls[g][S] = OPEN
                fixed.update({(e, N), (g, S)})
            # deal the doors between the cells, per axis: first a random tree of the level's passable pairs (so a
            # maze-like level, few doors to spare, still joins up), then the rest of each axis's pairs
            free_edges = [(c, side) for c in cells for side in (E, S)
                          if (n := neighbor(c, side)) in rooms and (c, side) not in fixed
                          and (n, side.opposite) not in fixed]
            pool = {side: list(pools[side]) for side in (E, S)}
            for side in pool:
                rng.shuffle(pool[side])
            passable = {side: [p for p in pool[side] if SOLID not in p] for side in pool}
            solid = {side: [p for p in pool[side] if SOLID in p] for side in pool}
            up = {c: c for c in cells}

            def root(c):
                while up[c] != c:
                    up[c] = up[up[c]]
                    c = up[c]
                return c
            for c in cells:                         # the fixed doors already join their rooms
                for side in (E, S):
                    n = neighbor(c, side)
                    if n in rooms and ((c, side) in fixed or (n, side.opposite) in fixed) and \
                            SOLID not in (walls[c][side], walls[n][side.opposite]):
                        up[root(c)] = root(n)
            rng.shuffle(free_edges)
            later = []
            for c, side in free_edges:
                n = neighbor(c, side)
                if root(c) != root(n) and (passable[side] or given is not None):
                    walls[c][side], walls[n][side.opposite] = passable[side].pop() if passable[side] else (OPEN, OPEN)
                    up[root(c)] = root(n)
                else:
                    later.append((c, side))
            for side in (E, S):
                pool[side] = passable[side] + solid[side]
                rng.shuffle(pool[side])
            if given is not None:                   # (the solid walls' room; the forced ones come on top)
                budget = target
                spare = {side: [p for p in given[side] if SOLID not in p] or [(OPEN, OPEN)] for side in (E, S)}
            extra, shut = [], []
            for c, side in later:
                n = neighbor(c, side)
                if not pool[side] and given is not None and given[side]:
                    # (owner 2026-12-04, Random Shapes) a shape with more neighbors than the level's own cells
                    # had: its own pairs again, never a solid wall for want of pairs
                    pool[side] = list(given[side])
                    rng.shuffle(pool[side])
                pair = pool[side].pop() if pool[side] else (SOLID, SOLID)
                if budget is not None and SOLID in pair:
                    if budget > 0:
                        budget -= 1
                    else:                           # (over the level's count: an extra wall, EXTRA's door)
                        pair = None
                        extra.append((c, side))
                if pair is not None:
                    walls[c][side], walls[n][side.opposite] = pair
            if budget:                              # (short of the level's share: plain doors become solid)
                plain = [(c, side) for c, side in later if (c, side) not in extra
                         and (walls[c][side], walls[neighbor(c, side)][side.opposite]) == (OPEN, OPEN)]
                for c, side in rng.sample(plain, min(budget, len(plain))):
                    walls[c][side] = walls[neighbor(c, side)][side.opposite] = SOLID
            walls[e][S] = walls0[entrance0][S]      # the way out
            if neighbor(e, S) in rooms:
                walls[neighbor(e, S)][N] = SOLID
                fixed.add((neighbor(e, S), N))      # (no bomb wall: the way out)
            for c in cells:                         # shutters open, but the carried ones
                for side in Side:
                    if walls[c][side] == SHUTTER and side not in carried.get(new[c], {}):
                        walls[c][side] = OPEN
            for c, side in extra:                   # (owner 2026-12-04) EXTRA: a bomb wall, a shutter or a locked
                n = neighbor(c, side)               # door 30% each, open 10% (a shutter only on a room whose
                k = rng.random()                    # monsters' deaths open it, the other side open)
                rc, rn = cards[new[c]], cards[new[n]]
                sh = [x for x, r in ((c, rc), (n, rn)) if rooms[new[x]].room_action == RoomAction.ALL_DEAD
                      and r["enemy_info"].enemy != Enemy.NOTHING]
                if k < 0.3 or (0.6 <= k < 0.9 and not sh):
                    t = (WallType.BOMB_HOLE, WallType.BOMB_HOLE) if k < 0.3 or rng.random() < 0.5 else \
                        (WallType.LOCKED_DOOR_1, WallType.LOCKED_DOOR_1)
                elif k < 0.6:
                    t = (WallType.LOCKED_DOOR_1, WallType.LOCKED_DOOR_1)
                elif k < 0.9:
                    x = rng.choice(sh)
                    shut.append((x, side if x == c else side.opposite))
                    t = (OPEN, OPEN)
                else:
                    t = (OPEN, OPEN)
                walls[c][side], walls[n][side.opposite] = t
            for x, sd in shut:
                walls[x][sd] = SHUTTER
            if gate0 is not None:                   # (owner 2026-12-02) Level 9's guard: shutters past him (his
                g = where[gate0]                    #  bribe or 8 pieces open them), the way in below him open
                for side in (N, E, W):
                    n = neighbor(g, side)
                    if walls[g][side] != SOLID and n in rooms:
                        walls[g][side] = SHUTTER
                        walls[n][side.opposite] = OPEN
            if ganon0 is not None and given is not None:   # (owner 2026-12-04) Ganon's doors: shutters his side (the
                gc = where[ganon0]                         #  other side as dealt: a bomb wall, a key door ...)
                for side in Side:
                    if neighbor(gc, side) in rooms and walls[gc][side] != SOLID:
                        walls[gc][side] = SHUTTER
            for c in cells:                         # (owner 2026-12-05) no shutter in a bait (hungry Goriya) room:
                if cards[new[c]]["enemy_info"].enemy == Enemy.HUNGRY_GORIYA:   # its own doors open
                    for side in Side:
                        if walls[c][side] == SHUTTER:
                            walls[c][side] = OPEN
            if clash:
                continue                            # a carried door against a forced wall
            if any(walls[c][sd] != SOLID and neighbor(c, sd) not in rooms and not (c == e and sd == S)
                   for c in cells for sd in Side):
                continue                            # a carried door out of the level
            trial = {c: _Trial(cards[new[c]]["layout_info"].room_type, walls[c]) for c in cells}
            mlinks = {where[a]: [where[b] for b in bs] for a, bs in dlinks.items()}
            if _reach(trial, mlinks, e) == set(cells) and _back(trial, mlinks, e):
                break
            if bombs and _bomb_repair(trial, mlinks, e, walls, fixed, rooms):
                break
        else:
            continue
        # write it: the rooms, the walls, the level's entrance and boss room, the cellars
        for c in cells:
            r = rooms[c]
            for k, v in cards[new[c]].items():
                setattr(r, k, v)
            for side in Side:
                r.walls[side] = walls[c][side]
        level.entrance_room = e
        if level.boss_room in where:
            level.boss_room = where[level.boss_room]
        level.triforce_room_ptr = None
        for st in level.staircase_rooms:
            for f in ("return_dest", "return_dest_b", "left_exit", "right_exit"):
                v = getattr(st, f)
                if v is not None and v in where:
                    setattr(st, f, where[v])
        return where
    raise RuntimeError(f"level {level_num}: no deal reached every room")


def _pieces(cells) -> list:
    """The cells' 4-connected pieces on the grid."""
    left, out = set(cells), []
    while left:
        todo, piece = [left.pop()], set()
        while todo:
            c = todo.pop()
            piece.add(c)
            for sd in Side:
                n = neighbor(c, sd)
                if n in left:
                    left.discard(n)
                    todo.append(n)
        out.append(piece)
    return out


def _piece_of(cells, c) -> frozenset:
    return frozenset(next(p for p in _pieces(cells) if c in p))


PUSH = (RoomAction.BLOCK_DOOR, RoomAction.BLOCK_STAIRS)


def _ends(level) -> set:
    """The rooms the level's stairways go down from."""
    out = set()
    for st in level.staircase_rooms:
        if st.room_type == RoomType.TRANSPORT_STAIRCASE:
            out |= {st.left_exit, st.right_exit}
        elif st.return_dest is not None:
            out.add(st.return_dest)
    return out


def _kept(level, rooms) -> set:
    """The rooms that stay whole: the entrance, Zelda and Ganon, and the people (the old men, the bomb upgrade,
    the hungry Goriya, Level 9's gate)."""
    return {c for c, r in rooms.items() if r.room_type in (RoomType.ENTRANCE_ROOM, RoomType.ZELDA_ROOM,
            RoomType.GANON_ROOM) or c == level.entrance_room or r.is_person or r.enemy == Enemy.HUNGRY_GORIYA}


def _fits(layout, part, table) -> bool:
    """Can this enemy and item part go on this layout (ZORA's bars; the item on one of its drop squares)?"""
    code = layout["layout_info"].layout_code
    rt = layout["layout_info"].room_type
    if monster_barred(part["enemy_info"].monster_value, int(rt)):
        return False
    if boss_barred(int(rt), layout["layout_info"].movable_block, part["enemy_info"].enemy.value):
        return False
    item = part["item_info"].item
    if item not in (Item.NOTHING, Item.TRIFORCE_OF_POWER) and not any(sq in drop_squares(code) for sq in table):
        return False
    return True


def mix(world, rng) -> dict:
    """All Dungeons: the layouts dealt between the levels (the stair rooms' by the levels' stair counts, the rest
    to fill each level to its room count); each level's enemies and items dealt over the layouts it gets. Returns
    {level: shutters} for own()."""
    stairs, landings, general, per = [], [], [], {}
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
        kept, ends = _kept(level, rooms), _ends(level)
        parts, slots = [], []
        for c in sorted(set(rooms) - kept):
            r = rooms[c]
            lay = dict(layout_info=r.layout_info, palette_0=r.palette_0, palette_1=r.palette_1,
                       push=r.room_action if r.room_action in PUSH else None,
                       shutters=[sd for sd in Side if r.walls[sd] == SHUTTER] if r.room_action == RoomAction.BLOCK_DOOR
                       else [])
            if c in ends:                   # (an end Link goes down from needs stairs: 2Q's arrival-only ends don't)
                (stairs if has_stairs(r) else landings).append(lay)
            else:
                general.append(lay)
            trig = RoomAction.NONE if r.room_action in PUSH else r.room_action
            parts.append(dict(enemy_info=r.enemy_info, item_info=r.item_info, trigger=trig,
                              position=r.item_position, old=c))
            slots.append(c)
        per[level.level_num] = (rooms, ends, parts, slots)
    for attempt in range(200):
        rng.shuffle(stairs)
        rng.shuffle(landings)
        rng.shuffle(general)
        si = li = gi = 0
        plan = {}
        for lv, (rooms, ends, parts, slots) in per.items():
            lays = {}
            for c in slots:
                if c in ends and has_stairs(rooms[c]):
                    lays[c], si = stairs[si], si + 1
                elif c in ends:
                    lays[c], li = landings[li], li + 1
                else:
                    lays[c], gi = general[gi], gi + 1
            plan[lv] = lays
        deal = {}
        for lv, (rooms, ends, parts, slots) in per.items():
            table = world.levels[lv - 1].item_position_table
            lays = plan[lv]
            tri = [c for c in slots if lays[c]["layout_info"].room_type == RoomType.TRIFORCE_ROOM]
            if not any(p["item_info"].item == Item.TRIFORCE for p in parts):
                tri = []
            best = None
            for tries in range(3000):
                order = list(parts)
                rng.shuffle(order)
                d = dict(zip(slots, order))
                if not all(_fits(lays[c], d[c], table) for c in slots):
                    continue
                if tri and not any(d[c]["item_info"].item == Item.TRIFORCE for c in tri):
                    continue                    # the triforce on a triforce room's layout, if the level has one
                soft = sum(1 for c in slots if lays[c]["push"] and d[c]["trigger"] != RoomAction.NONE)
                if best is None or soft < best[0]:
                    best = (soft, d)
                if soft == 0 or tries > 600:
                    break
            if best is None:
                break
            deal[lv] = best[1]
        else:
            break
    else:
        raise RuntimeError("All Dungeons: no deal fits")
    out = {}
    for lv, (rooms, ends, parts, slots) in per.items():
        level = world.levels[lv - 1]
        table = level.item_position_table
        shutters = {}
        boss = level.boss_room
        for c in slots:
            lay, part, r = plan[lv][c], deal[lv][c], rooms[c]
            r.layout_info, r.palette_0, r.palette_1 = lay["layout_info"], lay["palette_0"], lay["palette_1"]
            r.enemy_info, r.item_info = part["enemy_info"], part["item_info"]
            squares = drop_squares(lay["layout_info"].layout_code)
            pos = part["position"]
            if part["item_info"].item not in (Item.NOTHING, Item.TRIFORCE_OF_POWER) and table[pos] not in squares:
                pos = ItemPosition(rng.choice([i for i in range(4) if table[i] in squares]))
            r.secret_info = SecretInfo(lay["push"] or part["trigger"], pos)
            if lay["shutters"]:
                shutters[c] = lay["shutters"]
            if part["old"] == boss:
                level.boss_room = c
        for c, r in rooms.items():              # (the kept rooms' own push-block shutters: none, but keep the rule)
            if c not in slots and r.room_action == RoomAction.BLOCK_DOOR:
                shutters[c] = [sd for sd in Side if r.walls[sd] == SHUTTER]
        out[lv] = shutters
    return out


class _Trial:
    def __init__(self, room_type, walls):
        self.room_type = room_type
        self.walls = walls


def _reach(rooms, links, entrance, start=S):
    """The cells reached from a cell (arriving from side start). A side's door takes Link out whatever the next
    room's side is (2Q's one-way walls); links: {cell: [cells]} (stairways, from an end with stairs)."""
    seen, todo, cells = set(), [(entrance, start)], set()
    while todo:
        c, a = todo.pop()
        if (c, a) in seen:
            continue
        seen.add((c, a))
        cells.add(c)
        r = rooms[c]
        for b in Side:
            if not passes(r.room_type, a, b) or r.walls[b] == SOLID or (c == entrance and b == S and start == S):
                continue
            n = neighbor(c, b)
            if n in rooms:
                todo.append((n, b.opposite))
        for t in links.get(c, ()):
            todo.append((t, None))
    return cells


def _back(rooms, links, entrance) -> bool:
    """Link gets back to the entrance from every room (no room he can't leave the way he came)."""
    return all(entrance in _reach(rooms, links, c, None) for c in rooms)


def shuffle(src: bytes, out: bytearray, mode: str, rng, dset: str = "1q", items=None, gz: str = "no",
            omb: bool = False) -> tuple:
    """Apply the set and the mode to out (levels parsed from src). Returns ({level: {old cell: new cell}}, the old
    men's cells before the shuffle: {level: cell}, None for the first quest's own). items: (the shrines' plan or
    None, a Random): Shuffle Dungeon Items (gambit.items), after the rooms."""
    assert mode in MODES, mode
    if dset == "shapes":
        return _shapes(src, out, mode, rng, items, gz, omb)
    global LAST
    if mode == "vanilla" and dset == "1q" and items is None and gz == "no":
        LAST = _sounds(src, out)
        return {}, None
    for attempt in range(20):           # (a deal that can't reach every room: the whole set again)
        world = parse(src)
        prepare(world, dset)
        men = old_men(world, rng) if dset == "2q" else None
        moved = {}
        try:
            if mode != "vanilla":
                shutters = mix(world, rng) if mode == "all" else {}
                ch = men or _choice_rooms()
                moved = {lv: own(world, lv, rng, shutters.get(lv), bombs=dset == "2q", choice=ch.get(lv))
                         for lv in range(1, 10)}
            ganon_zelda(world, rng, gz)
            break
        except RuntimeError:
            if attempt == 19:
                raise
    from . import roar
    roar.set_levels(world)              # (every set: roars only in Level 9 and the shrines)
    if items is not None:
        from . import items as IT
        IT.shuffle(world, items[0], items[1])
    write(out, world, dset)
    LAST = world                        # (tests; gambit.majors)
    return moved, men


def _choice_rooms() -> dict:
    """The first quest's choice old men's cells (gambit.oldman.ROOMS)."""
    from .oldman import ROOMS, room_num
    return {lv: room_num(n) for lv, n in ROOMS.items()}


def _sounds(src: bytes, out: bytearray) -> None:
    """The vanilla first quest, untouched but its rooms' boss sounds (gambit.roar.set_levels): only the level blocks'
    bytes that change are written."""
    from zora.rom.serialize.levels import encode_level_block
    from . import roar
    world = parse(src)
    roar.set_levels(world)
    code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
    for slot, block in zip(slots("1q"), world.blocks):
        enc = encode_level_block(block, code)
        at = block_address(slot)
        for i, v in enumerate(enc):
            if out[at + i] != v:
                assert (out[at + i] ^ v) & ~0x60 == 0, f"level block {slot}: byte {i} (only the sounds change)"
                out[at + i] = v
    return world


def _shapes(src: bytes, out: bytearray, mode: str, rng, items=None, gz: str = "no", omb: bool = False) -> tuple:
    """Random Shapes (gambit.shapes), then the room shuffle's own rules over the shapes (All Dungeons: the mix
    first). Returns as shuffle: the moves from the first quest's cells, and the old men's first-quest cells."""
    from . import shapes as SH
    from .oldman import ROOMS, room_num
    for attempt in range(20):
        world = parse(src)
        try:
            from . import omb as OB
            reloc, pools = SH.make(world, rng, OB.RESERVE if omb else 0)   # (owner 2026-12-08: a piece's stairway
                                                                            #  end may find no room)
            shutters = mix(world, rng) if mode == "all" else {}
            ch = _choice_rooms()
            moved = {lv: own(world, lv, rng, shutters.get(lv), pools=pools[lv], anywhere=True, bombs=True,
                             choice=reloc[lv].get(ch.get(lv))) for lv in range(1, 10)}
            ganon_zelda(world, rng, gz)
            if omb:                     # (owner 2026-12-12: the old man boss's Level 9, gambit.omb)
                OB.setup(world, rng)
        except RuntimeError:
            continue
        both = {lv: {old: moved[lv].get(mid, mid) for old, mid in reloc[lv].items()} for lv in reloc}
        from . import roar
        roar.set_levels(world, dark=False)
        if items is not None:
            from . import items as IT
            IT.shuffle(world, items[0], items[1])
        write(out, world, "shapes")
        global LAST
        LAST = world
        return both, {lv: room_num(n) for lv, n in ROOMS.items()}
    raise RuntimeError("Random Shapes: no shapes dealt")


EXIT_HOOK = 0xB543                      # bank 5: a room change's "LDA $EC / BPL" (past the map: leave the level)
EXIT_BYTES = bytes.fromhex("a5ec1012")
START_ROOM = 0x6BAD                     # the level information's way in (RAM)


def exit_hook(out: bytearray) -> None:
    """(Random Shapes) South out of a level's way in leaves the level, wherever on the map it is (the game leaves
    only south off the bottom row). Runs at a room change only."""
    from . import rom as R, space
    from .asm import Asm
    if out[R.off(5, EXIT_HOOK)] == 0x4C:   # (written already: gambit.majors writes the levels again)
        return
    a = Asm(space.next_free(out, "bank5"))
    a.b(0xA5, 0x10).br(0xF0, "van").b(0xE0, 0x01).br(0xD0, "van")             # a level, going south (X 1)
    a.b(0xA5, 0xEB).abs(0xCD, START_ROOM).br(0xD0, "van").abs(0x4C, 0xB547)    # from the way in: leave
    a.label("van").b(0xA5, 0xEC).br(0x10, "ret").abs(0x4C, 0xB547)
    a.label("ret").abs(0x4C, 0xB559)
    assert space.alloc(out, "bank5", a.bytes()) == a.org
    R.expect(out, R.off(5, EXIT_HOOK), EXIT_BYTES, "the room change's level exit")
    out[R.off(5, EXIT_HOOK):R.off(5, EXIT_HOOK) + 4] = bytes([0x4C, a.org & 0xFF, a.org >> 8, 0xEA])


# (owner 2026-12-07) The room's load ($EA11, bank 7): the overworld's way back ($0526, $FF none: the start screen) is
# taken as the overworld loads - and the game also cleared it when a level's way in had the number of the overworld
# screen Link came from (a shrine's or a Random Shapes level's can): out of it, Link stood at the start screen. Now
# only the overworld's load takes it.
RETURN_AT = 0xEA11
RETURN_BYTES = bytes.fromhex("a510d007ad2605c9ffd003adad6b85ebcd2605d005a9ff8d2605")


def return_fix(out: bytearray) -> None:
    from . import rom as R
    R.expect(out, R.off(7, RETURN_AT), RETURN_BYTES, "the room's load: the way back")
    new = bytes.fromhex("a510d010ad2605c9fff00985eba9ff8d2605d006adad6b85ebea")
    assert len(new) == len(RETURN_BYTES) == 26
    out[R.off(7, RETURN_AT):R.off(7, RETURN_AT) + 26] = new


GZ_MODES = ("no", "linked", "unlinked")     # (owner 2026-12-04) Shuffle Ganon and Zelda


def _passable(walls, c, side, rooms) -> bool:
    n = neighbor(c, side)
    return n in rooms and walls[c][side] != SOLID


ZELDA_SQUARES = ((5, 3), (6, 3), (5, 4), (6, 4))    # (where Link stands to reach her: x $70-$80, y $95; bank 4 $A98E)


def zelda_sides(layout: int) -> frozenset:
    """The sides whose doors lead (over land, the ladder over one square of water: owner 2026-12-04, the chevron
    room's moat) to the squares Link must stand on to reach Zelda; none if they aren't all land of one piece."""
    from zora.generate.item_spots import FLOORS, LAYOUT_ID_MASK
    rows = FLOORS[layout & LAYOUT_ID_MASK]
    land = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in WALK}
    water = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "~"}
    land |= {(x, y) for x, y in water if {(x - 1, y), (x + 1, y)} <= land or {(x, y - 1), (x, y + 1)} <= land}
    piece, todo = set(), [ZELDA_SQUARES[0]]
    while todo:
        q = todo.pop()
        if q in piece or q not in land:
            continue
        piece.add(q)
        x, y = q
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    if not set(ZELDA_SQUARES) <= piece:
        return frozenset()
    return frozenset(sd for sd, sqs in DOOR_SQUARES.items() if any(q in piece for q in sqs))


def ganon_zelda(world, rng, mode: str) -> None:
    """(owner 2026-12-04; ZORA's Shuffle Ganon and Zelda and Ganon Must Be Beaten, B33 / B18) Level 9's Ganon and Zelda
    each go to a room of the level (their monsters, item and trigger: the room's own go to theirs), anywhere but the
    way in, the gate, a person's room, a push block's or a stair room (or a stairway's end), on a layout ZORA allows
    them:
      Ganon     not on GANON_BAD_LAYOUTS; his room keeps its dark, his Triforce of Power and his trigger (LAST_BOSS):
                every door of his is a shutter on his side, opened by the Triforce of Power
      linked    Zelda not on ZELDA_BAD_LAYOUTS; each door into her room: her side open, the room before it a shutter
                (its only one, its trigger LAST_BOSS: open once the Triforce of Power is taken); Ganon's own room may
                be that room (his shutters)
      unlinked  Zelda only off ZELDA_BARRED_WITHOUT_FIGHT (ZORA's Force Ganon Fight off); her doors open; Ganon need not
                die
    Every room but his (and, linked, hers) reached before he dies: through his room only by a bomb wall of his
    (owner 2026-12-04: kept, his other doors shutters); every room left again with everything open. The rooms they leave: their shutters open."""
    from zora.generate.steps.shuffle_dungeon_monsters import (GANON_BAD_LAYOUTS, ZELDA_BAD_LAYOUTS,
                                                              ZELDA_BARRED_WITHOUT_FIGHT, PUSH_BLOCK_BIT)
    from zora.model.rooms import SecretInfo
    if mode == "no":
        return
    assert mode in GZ_MODES, mode
    level = world.levels[8]
    rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
    links = _dlinks(level, rooms)
    ends = _ends(level)
    e = level.entrance_room
    gate = e - 16 if e - 16 in rooms and rooms[e - 16].is_person else None
    g0 = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_BEAST)
    z0 = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_KIDNAPPED)

    def part(r):
        return dict(enemy_info=r.enemy_info, item_info=r.item_info, secret_info=r.secret_info)

    def free(c) -> bool:
        r = rooms[c]
        return (c not in (e, gate) and not (r.is_person and c not in (g0, z0)) and r.room_action not in PUSH
                and not has_stairs(r) and c not in ends and r.enemy != Enemy.HUNGRY_GORIYA)
    table = level.item_position_table
    lay = {c: dict(layout_info=rooms[c].layout_info) for c in rooms}
    for attempt in range(400):
        parts = {c: part(r) for c, r in rooms.items()}
        walls = {c: _sides(r) for c, r in rooms.items()}
        gs = [c for c in rooms if free(c) and rooms[c].room_type not in GANON_BAD_LAYOUTS - {RoomType.GANON_ROOM}]
        g = rng.choice(gs)
        if mode == "linked":
            zs = [c for c in rooms if free(c) and c != g and rooms[c].room_type not in ZELDA_BAD_LAYOUTS
                  and not rooms[c].movable_block]
        else:
            zs = [c for c in rooms if free(c) and c != g
                  and (rooms[c].layout_code | (PUSH_BLOCK_BIT if rooms[c].movable_block else 0))
                  not in ZELDA_BARRED_WITHOUT_FIGHT]
        if not zs:
            continue
        z = rng.choice(zs)
        # the swaps: Ganon's part to g (g's to his old room), then Zelda's to z (z's to wherever she was)
        for who, to in ((g0, g), (None, z)):
            src = who if who is not None else next(c for c, p in parts.items() if p["enemy_info"].enemy
                                                     == Enemy.THE_KIDNAPPED)
            if src != to:
                parts[src], parts[to] = parts[to], parts[src]
        moved = [c for c in (g0, z0) if c not in (g, z)]
        if any(not _fits(lay[c], dict(parts[c]), table) for c in moved):
            continue
        for c in moved:                     # (the rooms they left: plain doors)
            for sd in Side:
                if walls[c][sd] == SHUTTER:
                    walls[c][sd] = OPEN
        for sd in Side:                     # Ganon's doors: shutters, his side (owner 2026-12-04: a bomb wall stays
            if _passable(walls, g, sd, rooms) and walls[g][sd] != WallType.BOMB_HOLE:   # one: a way past him alive)
                walls[g][sd] = SHUTTER
        for sd in Side:                     # Zelda's: open, her side
            if walls[z][sd] == SHUTTER:
                walls[z][sd] = OPEN
        gated, ok = [], True
        if mode == "linked":
            for sd in Side:
                n = neighbor(z, sd)
                if n not in rooms or walls[z][sd] == SOLID and walls[n][sd.opposite] == SOLID:
                    continue
                if n == g:
                    walls[z][sd] = OPEN
                    continue
                if not free(n):
                    walls[z][sd] = walls[n][sd.opposite] = SOLID       # (a room that can't hold the gate: a wall)
                    continue
                walls[z][sd] = OPEN
                walls[n][sd.opposite] = SHUTTER
                for s2 in Side:
                    if s2 != sd.opposite and walls[n][s2] == SHUTTER:
                        walls[n][s2] = OPEN
                gated.append((n, sd.opposite))
        # (her room: a door of hers on land that reaches her)
        if not any(walls[z][sd] != SOLID and neighbor(z, sd) in rooms for sd in zelda_sides(rooms[z].layout_code)):
            continue
        # Link's walks: before Ganon dies (his room a dead end, the gates shut), then with everything open
        before = {c: _Trial(rooms[c].room_type, dict(walls[c])) for c in rooms}
        for sd in Side:
            if before[g].walls[sd] != WallType.BOMB_HOLE:
                before[g].walls[sd] = SOLID
        for n, sd in gated:
            before[n].walls[sd] = SOLID
        got = _reach(before, links, e)
        want = set(rooms) - ({z} if mode == "linked" else set())
        if got != want:
            continue
        after = {c: _Trial(rooms[c].room_type, walls[c]) for c in rooms}
        if _reach(after, links, e) != set(rooms) or not _back(after, links, e):
            continue
        if mode == "linked" and not gated and not any(neighbor(z, sd) == g and walls[g][sd] != SOLID for sd in Side):
            continue
        # write it
        for c, r in rooms.items():
            for k, v in parts[c].items():
                setattr(r, k, v)
            for sd in Side:
                r.walls[sd] = walls[c][sd]
        for n, sd in gated:
            rooms[n].secret_info = SecretInfo(RoomAction.LAST_BOSS, rooms[n].item_position)
        level.boss_room = g
        level.triforce_room_ptr = None
        return
    raise RuntimeError("Shuffle Ganon and Zelda: no deal")
