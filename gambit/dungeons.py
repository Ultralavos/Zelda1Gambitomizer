"""Dungeon Room Shuffle (owner 2026-12-02): vanilla, own (each level's rooms dealt over its own cells), all (later).

Own: every room of a level is a card (its layout and push block, monsters, item and trigger, palettes); the cells
(the level's place on the map) stay. The entrance card goes to a cell whose south side isn't the level's own (the
map's edge or another level's room), the rest are dealt at random. Level 9: Zelda first, to a cell with one of the
level's below it for Ganon (who keeps his walls); the old man at the gate right above the entrance. A push block that
opens shutters keeps them (they move with its room); every other shutter becomes an open door. The doors between
the level's cells are dealt again (each axis keeps the level's own mix: open, locked, bomb, walk-through, solid),
with: a narrow stair room's east side solid; Zelda's north, west and east solid. Then every room must be reachable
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

from zora.model.enums import RoomAction, RoomType, Side, WallType       # noqa: E402
from zora.model.room_grid import neighbor                                 # noqa: E402

MODES = ("vanilla", "own", "all")
OPEN, SOLID, SHUTTER = WallType.OPEN_DOOR, WallType.SOLID_WALL, WallType.SHUTTER_DOOR
N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
CHUTE_H, CHUTE_V = RoomType.HORIZONTAL_CHUTE_ROOM, RoomType.VERTICAL_CHUTE_ROOM


def parse(src: bytes):
    from zora.rom.parse.rom_file import parse_rom
    return parse_rom(src)


def write(out: bytearray, world) -> None:
    """The two first-quest level blocks and the nine levels' information blocks."""
    from zora.rom.layout import LEVEL_1_6_DATA_ADDRESS, LEVEL_7_9_DATA_ADDRESS, LEVEL_INFO_ADDRESS, LEVEL_INFO_SIZE
    from zora.rom.serialize.levels import encode_level_block, _serialize_level_info
    code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
    for addr, block in ((LEVEL_1_6_DATA_ADDRESS, world.blocks[0]), (LEVEL_7_9_DATA_ADDRESS, world.blocks[1])):
        enc = encode_level_block(block, code)
        out[addr:addr + len(enc)] = enc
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
    links = _links(level)
    seen, todo, cells = set(), [(entrance, S)], set()
    while todo:
        c, a = todo.pop()
        if (c, a) in seen:
            continue
        seen.add((c, a))
        cells.add(c)
        r = rooms[c]
        for b in Side:
            if not passes(r.room_type, a, b) or r.walls[b] == SOLID:
                continue
            n = neighbor(c, b)
            if n in rooms and rooms[n].walls[b.opposite] != SOLID:
                todo.append((n, b.opposite))
        if c in links:
            todo.append((links[c], None))
    return cells


def own(world, level_num: int, rng) -> dict:
    """Shuffle one level's rooms over its own cells. Returns {old cell: new cell}."""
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
    if ganon0 is not None:
        carried[ganon0] = dict(walls0[ganon0])
    if zelda0 is not None:
        carried[zelda0] = dict(walls0[zelda0])
    pools = {E: [], S: []}
    for c in cells:
        for side in (E, S):
            n = neighbor(c, side)
            if n in rooms:
                pools[side].append((walls0[c][side], walls0[n][side.opposite]))
    edge = [c for c in cells if c >= 0x70]  # (the game leaves a level only south off the map's bottom row)
    for attempt in range(400):
        # place the cards
        free = list(cells)
        where = {}
        if zelda0 is not None:
            spots = [c for c in free if neighbor(c, S) in rooms and neighbor(c, S) in free]
            z = rng.choice(spots)
            where[zelda0], where[ganon0] = z, neighbor(z, S)
            free.remove(z), free.remove(neighbor(z, S))
        ents = [c for c in edge if c in free and (gate0 is None or (neighbor(c, N) in free))]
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
            for c in cells:                         # forced solid sides
                rt = cards[new[c]]["layout_info"].room_type
                forced = [E] if rt == RoomType.NARROW_STAIR_ROOM else ([N, E, W] if new[c] == zelda0 else [])
                for side in forced:
                    walls[c][side] = SOLID
                    fixed.add((c, side))
                    n = neighbor(c, side)
                    if n in rooms:
                        walls[n][side.opposite] = SOLID
                        fixed.add((n, side.opposite))
            for side in (E, S):                     # deal the doors between the cells, per axis
                pool = list(pools[side])
                rng.shuffle(pool)
                for c in cells:
                    n = neighbor(c, side)
                    if n not in rooms or (c, side) in fixed or (n, side.opposite) in fixed:
                        continue
                    a, b = pool.pop() if pool else (SOLID, SOLID)
                    walls[c][side], walls[n][side.opposite] = a, b
            walls[e][S] = walls0[entrance0][S]      # the way out
            for c in cells:                         # shutters open, but the carried ones
                for side in Side:
                    if walls[c][side] == SHUTTER and side not in carried.get(new[c], {}):
                        walls[c][side] = OPEN
            trial = {c: _Trial(cards[new[c]]["layout_info"].room_type, walls[c]) for c in cells}
            links = _links(level)
            mlinks = {where[a]: where[b] for a, b in links.items()}
            if _reach(trial, mlinks, e) == set(cells):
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


class _Trial:
    def __init__(self, room_type, walls):
        self.room_type = room_type
        self.walls = walls


def _reach(rooms, links, entrance):
    seen, todo, cells = set(), [(entrance, S)], set()
    while todo:
        c, a = todo.pop()
        if (c, a) in seen:
            continue
        seen.add((c, a))
        cells.add(c)
        r = rooms[c]
        for b in Side:
            if not passes(r.room_type, a, b) or r.walls[b] == SOLID:
                continue
            n = neighbor(c, b)
            if n in rooms and rooms[n].walls[b.opposite] != SOLID:
                todo.append((n, b.opposite))
        if c in links:
            todo.append((links[c], None))
    return cells


def shuffle(src: bytes, out: bytearray, mode: str, rng) -> dict:
    """Apply the mode to out (levels parsed from src). Returns {level: {old cell: new cell}}."""
    assert mode in MODES, mode
    if mode == "vanilla":
        return {}
    if mode == "all":
        raise NotImplementedError("All Dungeons: not yet")
    world = parse(src)
    moved = {lv: own(world, lv, rng) for lv in range(1, 10)}
    write(out, world)
    return moved
