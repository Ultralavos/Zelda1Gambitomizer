"""Random Shapes (owner 2026-12-02): every level of the first quest gets a new shape on its grid (levels 1-6 on
one, 7-9 on the other), built from the first quest's rooms by the first quest's rules.

Room counts (Legend of Link's ranges, rolled per seed until a grid holds its shapes and its cellars):
  levels 1-3 12-20, 4-5 15-30, 6-8 20-45, 9 30-60.
Shapes: each grows from a cell anywhere on the grid in a style of its own, at random: blob, snake, branch (a tree)
or arms (straight lines); no wider than 8 columns (the map's window); up to 3 pieces joined by transport stairways
(owner 2026-12-08: MAX_PIECES below). The way in can be anywhere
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
# (owner 2026-12-08) a level may come in pieces, joined only by transport stairways (as the second quest's): at most
# MAX_PIECES, each MIN_PIECE rooms at least, by PIECE_WEIGHTS (1, 2, 3 pieces); never touching each other (else a
# door could join them). The level's own transports join them first; past those a new one each: a stairway room on a
# free cell and, at each end, a plain room (no item, person or special) made a diamond stair room (the block shows
# the stairs). Shrines (gambit.shrines' own shapes) stay one piece.
MAX_PIECES, MIN_PIECE, PIECE_WEIGHTS = 3, 3, (50, 30, 20)
# (owner 2026-12-08) a new stairway's ends, each type as likely: the open stairs (diamond, spiral, the east-side
# corridor's) keep the room's item, standing or dropped, where the type has a place for it (ZORA's T5 rows); a room
# whose drop is minor (bombs, a key, rupees) may instead give it up for one of the second quest's push-block stairs
OPEN_STAIRS = ((RoomType.DIAMOND_STAIR_ROOM, True), (RoomType.SPIRAL_STAIR_ROOM, False),
               (RoomType.NARROW_STAIR_ROOM, False))
PUSH_STAIRS = (RoomType.FIVE_PAIR_ROOM, RoomType.REVERSE_C, RoomType.ZIGZAG_ROOM, RoomType.GOHMA_ROOM,
               RoomType.THREE_ROWS, RoomType.MAZE_ROOM, RoomType.SINGLE_BLOCK_ROOM, RoomType.DOUBLE_BLOCK,
               RoomType.SPIKE_TRAP_ROOM)
MINOR_DROPS = (Item.BOMBS, Item.KEY, Item.FIVE_RUPEES)
SPECIAL = (RoomType.ENTRANCE_ROOM, RoomType.ZELDA_ROOM, RoomType.GANON_ROOM, RoomType.TRIFORCE_ROOM)


def _rooms(level) -> dict:
    return {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}


def essential(level) -> set:
    """The rooms a level never gives to the pile."""
    rooms, ends = _rooms(level), _ends(level)
    return {c for c, r in rooms.items() if r.is_person or r.room_type in SPECIAL or c == level.entrance_room
            or c == level.boss_room or c in ends or r.item_info.item != Item.NOTHING
            or r.room_action in (RoomAction.BLOCK_DOOR, RoomAction.BLOCK_STAIRS)}


def roll_counts(world, rng, reserve: int = 0) -> dict:
    out = {}
    for grid in GRIDS:
        cellars = sum(len(world.levels[lv - 1].staircase_nums) for lv in grid) + (reserve if 9 in grid else 0)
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


def pieces_of(n: int, rng, most: int = MAX_PIECES) -> list:
    """(owner 2026-12-08) A level's piece sizes: 1-3 pieces by PIECE_WEIGHTS (most at most), each MIN_PIECE at least."""
    k = rng.choices(range(1, MAX_PIECES + 1), weights=PIECE_WEIGHTS)[0]
    k = max(1, min(k, n // MIN_PIECE, most))
    sizes = [MIN_PIECE] * k
    for _ in range(n - MIN_PIECE * k):
        sizes[rng.randrange(k)] += 1
    return sorted(sizes, reverse=True)


def geometry(counts: dict, grid: tuple, cellars: int, rng, trans: dict = None, most: dict = None):
    """{level: [piece cells, ...]} for one grid (the first piece holds the way in, its first cell), or None.
    trans: {level: its transport stairways} (a piece past them takes a stairway cell more)."""
    taken, out, more = set(), {}, 0
    for lv in sorted(grid, key=lambda lv: -counts[lv]):
        style = rng.choice(STYLES)
        sizes = pieces_of(counts[lv], rng, (most or {}).get(lv, MAX_PIECES))
        starts = [c for c in range(16 if lv == 9 else 0, 128) if c not in taken and (lv != 9 or c - 16 not in taken)]
        rng.shuffle(starts)
        got = None
        for st in starts[:12]:
            col = st % 16
            lo = rng.randint(max(0, col - WIDTH + 1), min(col, 16 - WIDTH))
            for _ in range(6):
                got = grow(sizes[0], st, taken, style, rng, lo, up=lv == 9)
                if got:
                    break
            if got:
                got = [got]
                for size in sizes[1:]:      # (each next piece off the level's cells and their neighbors)
                    mine = {c for p in got for c in p}
                    near = taken | mine | {y for x in mine for y in _nbrs(x)}
                    ps = [c for c in range(128) if c not in near and lo <= c % 16 < lo + WIDTH]
                    rng.shuffle(ps)
                    piece = None
                    for st2 in ps[:12]:
                        piece = grow(size, st2, near, rng.choice(STYLES), rng, lo)
                        if piece:
                            break
                    if not piece:
                        got = None
                        break
                    got.append(piece)
            if got:
                break
        if not got:
            return None
        out[lv] = got
        taken |= {c for p in got for c in p}
        more += max(0, len(got) - 1 - len((trans or {}).get(lv, ())))
    if 128 - len(taken) < cellars + more:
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


def make(world, rng, reserve: int = 0) -> tuple:
    """Reshape world's first-quest levels. Returns ({level: {old cell: new cell}}, {level: door pools}).
    reserve: free cells more on the levels 7-9 grid (owner 2026-12-12: gambit.omb's hidden room and stairway)."""
    from zora.generate.shapes.minimap import command_block, synthesize_minimap
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, WallSet, SecretInfo, ItemInfo, LayoutInfo
    from zora.model.enums import ItemPosition
    from zora.generate.shapes.t5_positions import item_slots_for
    counts = roll_counts(world, rng, reserve)
    from .dungeons import has_stairs
    trans = {lv.level_num: [st for st in lv.staircase_rooms if st.room_type == RoomType.TRANSPORT_STAIRCASE
                            and st.left_exit is not None] for lv in world.levels}
    t_room = copy.deepcopy(next(t for ts in trans.values() for t in ts))       # (a new stairway: the game's own)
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
    # (owner 2026-12-08) the pieces a level can have: its transports join some; a new stairway takes two plain rooms
    plain = lambda r: (not r.is_person and r.room_type not in SPECIAL and not has_stairs(r)
                       and r.room_action in (RoomAction.NONE, RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM))
    most = {lv.level_num: 1 + len(trans[lv.level_num]) + (sum(plain(r) for r in cards[lv.level_num])
                                                          + len(extra[lv.level_num]) - 2) // 2 for lv in world.levels}
    # the shapes
    for _ in range(400):
        shapes = {}
        for grid in GRIDS:
            cellars = sum(len(world.levels[lv - 1].staircase_nums) for lv in grid) + (reserve if 9 in grid else 0)
            g = geometry(counts, grid, cellars, rng, trans, most)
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
        used = {c for lv in grid for p in shapes[lv] for c in p}
        free = [c for c in range(128) if c not in used]
        for lv in grid:
            level = world.levels[lv - 1]
            pieces = shapes[lv]
            cells = [c for p in pieces for c in p]
            mine = list(cards[lv])
            where = {}
            ent = next(r for r in mine if r.room_num == level.entrance_room)
            where[ent.room_num] = cells[0]
            if lv == 9:
                gate = next((r for r in mine if r.room_num == level.entrance_room - 16 and r.is_person), None)
                if gate is not None:
                    where[gate.room_num] = cells[1]
            # (owner 2026-12-08) the pieces' joins: each next piece to one before it, the level's own transports'
            # ends first (one at each end), new ones after
            joins = [(rng.randrange(j), j) for j in range(1, len(pieces))]
            open_ = {j: [c for c in p if c not in where.values()] for j, p in enumerate(pieces)}
            for p in open_.values():
                rng.shuffle(p)
            for (pa, pb), st in zip(joins, trans[lv]):
                ends = [st.left_exit, st.right_exit]
                assert all(any(r.room_num == e for r in mine) for e in ends), (lv, ends)   # (its ends: essential)
                rng.shuffle(ends)
                where[ends[0]], where[ends[1]] = open_[pa].pop(), open_[pb].pop()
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
            new_ends = []
            pinned = {where[e] for st in trans[lv] for e in (st.left_exit, st.right_exit)}
            ends_old = {where.get(e) for e in _ends(level)}
            special = lambda c, r: (r.is_person or r.room_type in SPECIAL or c == cells[0] or has_stairs(r)
                                    or c == where.get(level.boss_room) or c in pinned or c in ends_old)
            ptab = list(level.item_position_table)

            def kinds(c, r, restyle=False):
                """(owner 2026-12-08) the stair rooms room r may become: [(type, block, trigger, item, position)].
                restyle: r is a stair room already (a stairway's end) - a push block's stairs then need no drop."""
                if special(c, r) if not restyle else (r.is_person or r.room_type in SPECIAL):
                    return []
                out = []
                it, trig = r.item_info.item, r.room_action
                if restyle and trig not in (RoomAction.NONE, RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM,
                                            RoomAction.BLOCK_STAIRS):
                    return []
                if restyle and it == Item.NOTHING:      # (no item: any stairs)
                    out += [(t, True, RoomAction.BLOCK_STAIRS, it, r.secret_info.item_position) for t in PUSH_STAIRS]
                if trig == RoomAction.BLOCK_STAIRS:
                    trig = RoomAction.NONE              # (open stairs need no push)
                if trig in (RoomAction.NONE, RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM):
                    for t, blk in OPEN_STAIRS:      # (open stairs: its item, standing or dropped, kept where the
                        pos = r.secret_info.item_position   #  room type has a place for it)
                        if it != Item.NOTHING:
                            slots = item_slots_for(int(t) | (0x40 if blk else 0), ptab, False)
                            if not slots:
                                continue
                            if int(pos) not in slots:
                                pos = ItemPosition(slots[0])
                        out.append((t, blk, trig, it, pos))
                if trig == RoomAction.ALL_DEAD_ITEM and it in MINOR_DROPS:   # (a minor drop given up for a
                    out += [(t, True, RoomAction.BLOCK_STAIRS, Item.NOTHING, r.secret_info.item_position)
                            for t in PUSH_STAIRS]                          #  push block's stairs)
                return [k for k in out if not monster_barred(r.enemy_info.monster_value, int(k[0]))
                        and not boss_barred(int(k[0]), k[1], r.enemy.value)]
            plain = lambda c, r: r.item_info.item == Item.NOTHING and kinds(c, r)
            for pa, pb in joins[len(trans[lv]):]:   # (new stairways: a room at each end made a stair room - of its
                pair = []                           #  piece, else a plain one brought in from the level)
                for j in (pa, pb):
                    spots = [(c, k) for c in pieces[j] if c not in pair for k in kinds(c, new_rooms[c])]
                    if spots:
                        t = rng.choice(sorted({k[0] for _, k in spots}))   # (each type as likely)
                        c, k = rng.choice([x for x in spots if x[1][0] == t])
                    else:
                        tos = [c for c in pieces[j] if not special(c, new_rooms[c]) and c not in pair]
                        donors = [c for c in cells if plain(c, new_rooms[c]) and c not in pair]
                        if not tos or not donors:
                            raise RuntimeError("Random Shapes: no room for a stairway's end")
                        c, d = rng.choice(tos), rng.choice(donors)
                        if c != d:
                            new_rooms[c], new_rooms[d] = new_rooms[d], new_rooms[c]
                            new_rooms[c].room_num, new_rooms[d].room_num = c, d
                            for kk, v in list(where.items()):
                                if v in (c, d):
                                    where[kk] = d if v == c else c
                        k = rng.choice(kinds(c, new_rooms[c]))
                    t, blk, trig, it, pos = k
                    r = new_rooms[c]
                    r.layout_info = LayoutInfo(t, blk)
                    r.secret_info = SecretInfo(trig, pos)
                    from dataclasses import replace as _rp
                    r.item_info = _rp(r.item_info, item=it)
                    pair.append(c)
                    pinned.add(c)
                new_ends.append(pair)
            # (owner 2026-12-08) every stairway's end - the item cellars', the level's own transports' - a stair room
            # of any kind as well, by the same rules (each type as likely)
            for c in sorted({where[e] for e in _ends(level) if e in where}):
                ks = kinds(c, new_rooms[c], restyle=True)
                if not ks:
                    continue
                t = rng.choice(sorted({k[0] for k in ks}))
                t, blk, trig, it, pos = rng.choice([k for k in ks if k[0] == t])
                r = new_rooms[c]
                r.layout_info = LayoutInfo(t, blk)
                r.secret_info = SecretInfo(trig, pos)
                from dataclasses import replace as _rp
                r.item_info = _rp(r.item_info, item=it)
                assert has_stairs(r)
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
            for a, b in new_ends:
                ns = copy.deepcopy(t_room)
                ns.room_num = free.pop(0)
                ns.left_exit, ns.right_exit = a, b
                block[ns.room_num] = ns
                stairs.append(ns.room_num)
            assert len(stairs) <= 10, (lv, len(stairs))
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
