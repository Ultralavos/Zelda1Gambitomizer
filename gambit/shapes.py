"""Random Shapes (owner 2026-12-02): every level of the first quest gets a new shape on its grid (levels 1-6 on
one, 7-9 on the other), built from the first quest's rooms by the first quest's rules.

Room counts (Legend of Link's ranges, rolled per seed until a grid holds its shapes and its cellars):
  levels 1-3 12-20, 4-5 15-30, 6-8 20-45, 9 30-60.
Shapes: each grows from a cell anywhere on the grid in a style of its own, at random: blob, snake, branch (a tree)
or arms (straight lines); no wider than 8 columns (the map's window); one piece. The way in can be anywhere
(owner 2026-12-02: south out of it leaves the level, gambit.dungeons.exit_hook). Level 9's shape has the cell above
its first cell (the gate's old man).

Rooms: a level keeps its own rooms; one with more than its count puts its plain ones (no item, person, stairs, push
block or special room) on a pile; one with fewer takes layouts from the pile (its own monsters on them, as the
All Dungeons mix deals a level's monsters over other levels' layouts). Stairways and cellars go with their rooms;
the cellars take free cells of the grid. Then the room shuffle's own rules deal the rooms and doors over the shape
(gambit.dungeons.own; first the All Dungeons mix when chosen)."""
import copy

from .dungeons import (E, N, OPEN, S, SOLID, W, Enemy, Item, RoomAction, RoomType, Side, _ends, _sides,
                       neighbor, monster_barred, boss_barred)

RANGES = {1: (12, 20), 2: (12, 20), 3: (12, 20), 4: (15, 30), 5: (15, 30), 6: (20, 45), 7: (20, 45), 8: (20, 45),
          9: (30, 60)}
STYLES = ("blob", "snake", "branch", "arms")
GRIDS = ((1, 2, 3, 4, 5, 6), (7, 8, 9))
WIDTH = 8
SPECIAL = (RoomType.ENTRANCE_ROOM, RoomType.ZELDA_ROOM, RoomType.GANON_ROOM, RoomType.TRIFORCE_ROOM)


def _rooms(level) -> dict:
    return {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}


def essential(level) -> set:
    """The rooms a level never gives to the pile."""
    rooms, ends = _rooms(level), _ends(level)
    return {c for c, r in rooms.items() if r.is_person or r.room_type in SPECIAL or c == level.entrance_room
            or c == level.boss_room or c in ends or r.item_info.item != Item.NOTHING
            or r.room_action in (RoomAction.BLOCK_DOOR, RoomAction.BLOCK_STAIRS)}


def roll_counts(world, rng) -> dict:
    out = {}
    for grid in GRIDS:
        cellars = sum(len(world.levels[lv - 1].staircase_nums) for lv in grid)
        need = {lv: len(essential(world.levels[lv - 1])) for lv in grid}
        for _ in range(5000):
            n = {lv: max(need[lv], rng.randint(*RANGES[lv])) for lv in grid}
            if sum(n.values()) + cellars <= 128 - 4:
                break
        else:
            raise RuntimeError("Random Shapes: no room counts fit")
        out.update(n)
    return out


def _nbrs(c):
    return [n for n in (neighbor(c, s) for s in Side) if n is not None]


def grow(n: int, start: int, taken: set, style: str, rng, lo: int, up: bool = False):
    """A shape of n cells from start, inside columns lo..lo+7, off the taken cells; None if it can't."""
    ok = lambda c: c not in taken and c not in cells and lo <= c % 16 < lo + WIDTH
    cells = [start]
    if up:
        if not ok(start - 16):
            return None
        cells.append(start - 16)
    head = cells[-1]
    stuck = 0
    while len(cells) < n and stuck < 400:
        stuck += 1
        if style == "blob":
            front = [c for x in cells for c in _nbrs(x) if ok(c)]
            if not front:
                return None
            c = rng.choice(front)              # (a cell with more of the shape around it comes up more often)
        elif style == "snake":
            opts = [c for c in _nbrs(head) if ok(c)]
            if not opts:
                head = rng.choice(cells)
                continue
            c = rng.choice(opts)
        elif style == "branch":
            tips = [x for x in cells if sum(1 for y in _nbrs(x) if y in cells) <= 2
                    and any(ok(y) for y in _nbrs(x))]
            if not tips:
                return None
            x = rng.choice(tips)
            c = rng.choice([y for y in _nbrs(x) if ok(y)])
        else:                                  # arms: a straight run of 2-4 from a cell of the shape
            x = rng.choice(cells)
            side = rng.choice(list(Side))
            run = []
            y = x
            for _ in range(rng.randint(2, 4)):
                y = neighbor(y, side)
                if y is None or not ok(y) or y in run:
                    break
                run.append(y)
            for y in run[:n - len(cells)]:
                cells.append(y)
            continue
        cells.append(c)
        head = c
    return cells if len(cells) == n else None


def geometry(counts: dict, grid: tuple, cellars: int, rng):
    """{level: cells} for one grid, or None."""
    taken, out = set(), {}
    for lv in sorted(grid, key=lambda lv: -counts[lv]):
        style = rng.choice(STYLES)
        starts = [c for c in range(16 if lv == 9 else 0, 128) if c not in taken and (lv != 9 or c - 16 not in taken)]
        rng.shuffle(starts)
        got = None
        for st in starts[:12]:
            col = st % 16
            lo = rng.randint(max(0, col - WIDTH + 1), min(col, 16 - WIDTH))
            for _ in range(6):
                got = grow(counts[lv], st, taken, style, rng, lo, up=lv == 9)
                if got:
                    break
            if got:
                break
        if not got:
            return None
        out[lv] = got
        taken |= set(got)
    if 128 - len(taken) < cellars:
        return None
    return out


def _pools(level) -> dict:
    """The level's door pairs per axis, as its own cells have them."""
    rooms = _rooms(level)
    pools = {E: [], S: []}
    from .dungeons import CHOICE_MEN
    for c, r in rooms.items():
        for side in (E, S):
            n = neighbor(c, side)
            if n in rooms:
                pair = (r.walls[side], rooms[n].walls[side.opposite])
                rn = rooms[n]
                # (owner 2026-12-04) the forced kinds' solid walls aren't the level's to deal: they come on top
                if SOLID in pair and ((side == E and r.room_type == RoomType.NARROW_STAIR_ROOM)
                                      or RoomType.ZELDA_ROOM in (r.room_type, rn.room_type)
                                      or (side == S and rn.is_person and rn.enemy not in CHOICE_MEN)):
                    continue
                pools[side].append(pair)
    return pools


def make(world, rng) -> tuple:
    """Reshape world's first-quest levels. Returns ({level: {old cell: new cell}}, {level: door pools})."""
    from zora.generate.shapes.minimap import command_block, synthesize_minimap
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, WallSet, SecretInfo, ItemInfo
    counts = roll_counts(world, rng)
    pools = {lv.level_num: _pools(lv) for lv in world.levels}
    # the cards: each level's own, its plain ones over its count to the pile; then the short ones from the pile
    cards, pile = {}, []
    for level in world.levels:
        rooms = _rooms(level)
        keep = essential(level)
        plain = sorted(set(rooms) - keep)
        rng.shuffle(plain)
        room_n = counts[level.level_num]
        cut = max(0, len(rooms) - room_n)
        for c in plain[:cut]:
            pile.append(rooms[c])
        cards[level.level_num] = [rooms[c] for c in sorted(rooms) if c not in plain[:cut]]
    rng.shuffle(pile)
    extra = {}
    for level in world.levels:
        lv = level.level_num
        short = counts[lv] - len(cards[lv])
        mine = [r for r in cards[lv] if not r.is_person and r.room_type not in SPECIAL and r.room_num != level.boss_room
                and r.enemy_info.enemy.value < 0x30 and r.enemy_info.enemy != Enemy.NOTHING] or \
               [r for r in cards[lv] if not r.is_person and r.room_type not in SPECIAL]
        extra[lv] = []
        for _ in range(short):
            for tries in range(200):
                lay = pile[0] if pile and tries < 100 else rng.choice(cards[lv])
                mon = rng.choice(mine)
                if not monster_barred(mon.enemy_info.monster_value, int(lay.room_type)) and \
                        not boss_barred(int(lay.room_type), lay.movable_block, mon.enemy.value):
                    break
                if pile and tries < 100:
                    pile.append(pile.pop(0))
            if pile and lay is pile[0]:
                pile.pop(0)
            extra[lv].append((lay, mon))
    # the shapes
    for _ in range(400):
        shapes = {}
        for grid in GRIDS:
            cellars = sum(len(world.levels[lv - 1].staircase_nums) for lv in grid)
            g = geometry(counts, grid, cellars, rng)
            if g is None:
                break
            shapes.update(g)
        else:
            break
    else:
        raise RuntimeError("Random Shapes: no shapes fit")
    # the new blocks
    reloc = {}
    for bi, grid in enumerate(GRIDS):
        old_block = world.blocks[bi]
        block = LevelBlock([Room.blank(n) for n in range(128)])
        used = {c for lv in grid for c in shapes[lv]}
        free = [c for c in range(128) if c not in used]
        for lv in grid:
            level = world.levels[lv - 1]
            cells = list(shapes[lv])
            mine = list(cards[lv])
            where = {}
            ent = next(r for r in mine if r.room_num == level.entrance_room)
            where[ent.room_num] = cells[0]
            if lv == 9:
                gate = next((r for r in mine if r.room_num == level.entrance_room - 16 and r.is_person), None)
                if gate is not None:
                    where[gate.room_num] = cells[1]
            rest_cells = [c for c in cells if c not in where.values()]
            rest_cards = [r for r in mine if r.room_num not in where]
            new_rooms = {}
            for r, c in zip(rest_cards, rest_cells):
                where[r.room_num] = c
            for r in mine:
                nr = copy.deepcopy(r)
                nr.room_num = where[r.room_num]
                new_rooms[nr.room_num] = nr
            for (lay, mon), c in zip(extra[lv], rest_cells[len(rest_cards):]):
                new_rooms[c] = Room(room_num=c, walls=WallSet(north=SOLID, east=SOLID, south=SOLID, west=SOLID),
                                    enemy_info=copy.deepcopy(mon.enemy_info), layout_info=copy.deepcopy(lay.layout_info),
                                    item_info=ItemInfo(Item.NOTHING), secret_info=SecretInfo(RoomAction.NONE),
                                    palette_0=lay.palette_0, palette_1=lay.palette_1)
            assert len(new_rooms) == len(cells) == counts[lv], (lv, len(new_rooms), len(cells))
            for c, r in new_rooms.items():
                block[c] = r
            stairs = []
            for st in level.staircase_rooms:
                ns = copy.deepcopy(st)
                ns.room_num = free.pop(0)
                for f in ("return_dest", "return_dest_b", "left_exit", "right_exit"):
                    v = getattr(ns, f)
                    if v is not None:
                        setattr(ns, f, where[v])
                block[ns.room_num] = ns
                stairs.append(ns.room_num)
            level.block = block
            block.levels.append(level)
            level.room_nums = sorted(cells)
            level.staircase_nums = sorted(stairs)
            level.staircase_room_pool = list(stairs)
            level.stairway_data_raw = bytes(stairs) + b"\xFF" * (10 - len(stairs))
            level.entrance_room = where[level.entrance_room]
            if level.boss_room in where:
                level.boss_room = where[level.boss_room]
            md, cmds, ms, mc = synthesize_minimap(set(cells))
            level.map_data, level.map_start, level.map_cursor_offset = md, ms, mc
            level.map_ppu_commands = command_block(cmds, level.map_ppu_commands)
            level.triforce_room_ptr = None
            reloc[lv] = where
        world.blocks[bi] = block
    return reloc, pools
