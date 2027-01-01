"""Shrines A-D (owner 2026-12-02): four small dungeons on the grid the chosen dungeons leave free.

The grid: the second quest's levels 1-6 slot (first quest or Random Shapes dungeons), or the first quest's (second
quest dungeons). The shrines take its top four rows (cells 0-61: each cell's room memory is one save byte).
Their rooms come from the other quest's levels 1-9. Each shrine rolls an enemy set (no set more than twice, owner
2026-12-09) (A: levels 1, 2, 7; B: 3, 5, 8;
C: 4, 6, 9) and a boss group (A: levels 1, 2, 5, 7; B: 3, 4, 6, 8; C: 9) when the seed is built: its host is a level
of that enemy set (its rooms and monsters, palettes, level code: Link is "in" that level), its guardian a boss room of
a level of that boss group (its graphics: bank 3's boss-set getter, $80BC, gives a shrine its group's).

A shrine (12-16 rooms, the four at most 62):
  - a shape like Random Shapes' (gambit.shapes.grow: blob, snake, branch or arms), at most 8 columns;
  - the way in any room whose south isn't the shrine's (south out of it leaves: gambit.dungeons.exit_hook);
  - always a guardian (owner 2026-12-02: any boss, Patra too: Aquamentus, Dodongos, Digdoggers (group A); Manhandla,
    a Gleeok, Gohma (B); Patra (C); some want an item: bombs, the recorder, arrows), and the prize in a triforce
    room (a host with none, Level 9: a plain room of its own, emptied) behind the guardian's shutter, a dead end;
  - no transports or stairs, no walk-through walls, at most 2 bomb walls and 2 open doors; every other door a
    shutter (on the side of a room with monsters a sword can beat) or locked (no key logic, owner 2026-12-02:
    keys can be bought);
  - the rooms next to the guardian roar while it lives (the game's own boss sound: gambit.roar).
The prize: Legend of Link's shrine odds (gambit.offers' shrine lines, picked as Link takes it in: PICK); nothing left
for Link: a bomb upgrade below 32 bombs (owner 2026-12-04, gambit.bombup), else a red potion).

In the game (no cost in play: everything runs as a level or room loads):
  entry   bank 5 $B49F (the overworld's door: LSR / LSR / STA $10) becomes JSR ENTRY: destinations $0A-$0D are
          shrines A-D: SHRINE = 1-4, the level number the host's; any other level: SHRINE = 0.
  load    bank 6's two level-load steps (its jump table at $8043: the block, the level information) go to wrappers:
          a shrine's block from the shrine grid; the host's information, then the shrine's own (its way in, guardian,
          prize room, item places, map, no stairs) and its room memory: save RAM $7F45 + 62 * file (cleared for a new
          file: the inventory's unused $067B bit 1).
  label   bank 5 $B02A (the level label) writes SHRINE-A..D into the tile buffer for a shrine.
  prize   gambit.deck's room routine: in a shrine's prize room, the prize (bank 1, through the fixed bank).
  taken   (owner 2026-12-02) TakeItem (WRAM $7391) with the prize: Link leaves as with a triforce (the fanfare,
          the hearts filled, out to the overworld; mode $12), holding the prize up (bank 5 $A850 holds the room's
          item, the triforce's own in a level).
The overworld: four of its potion shops (destination $1A) become the shrines."""
import copy
from dataclasses import replace

from . import rom as R, space
from .asm import Asm
from .dungeons import (E, N, OPEN, S, SOLID, SHUTTER, W, Enemy, Item, RoomAction, RoomType, Side, WallType,
                       STAIR_TYPES, _Trial, _reach, _back, neighbor)

DESTS = (0x0A, 0x0B, 0x0C, 0x0D)
POTION_SHOP = 0x1A
LETTER_CAVE = 0x18                      # (the old man who gives the letter)
SHRINE, PRIZE = 0x0166, 0x0167          # RAM (the stack page's unused bottom)
NO_PRIZE = 0xFF                         # PRIZE's "none": no item's code (0 is the bombs': a bomb pack taken was the prize)
FLAGS_BASE, CELLS = 0x7F45, 62          # each file's shrine room memory (save RAM, after gambit.deck's $7F00-$7F44)
NEWFILE_BIT = 0x02                      # gambit.deck.FLAG ($067B) bit 1: this file's shrine memory is cleared
GUARDS = (Enemy.AQUAMENTUS, Enemy.SINGLE_DODONGO, Enemy.TRIPLE_DODONGO, Enemy.MANHANDLA, Enemy.GLEEOK_1,
          Enemy.GLEEOK_2, Enemy.GLEEOK_3, Enemy.GLEEOK_4, Enemy.SINGLE_DIGDOGGER, Enemy.TRIPLE_DIGDOGGER,
          Enemy.RED_GOHMA, Enemy.BLUE_GOHMA, Enemy.PATRA_1, Enemy.PATRA_2)
HARD = {Enemy.NOTHING, Enemy.THREE_PAIRS_OF_TRAPS, Enemy.CORNER_TRAPS, Enemy.BUBBLE, Enemy.BLUE_BUBBLE,
        Enemy.RED_BUBBLE, Enemy.SINGLE_DIGDOGGER, Enemy.TRIPLE_DIGDOGGER, Enemy.RED_GOHMA, Enemy.BLUE_GOHMA,
        Enemy.SINGLE_DODONGO, Enemy.TRIPLE_DODONGO}
KEEP_ITEMS = (Item.KEY, Item.BOMBS, Item.FIVE_RUPEES)
SOURCES = {d: tuple(range(1, 10)) for d in ("1q", "shapes", "2q")}   # the hosts: any level
# (owner 2026-12-02) each shrine rolls an enemy set and a boss group: its host a level of that enemy set (its
# rooms, monsters, palettes and level code), its guardian a boss of a level of that boss group (its graphics: the
# boss group's, through bank 3's boss-set getter). Sprite sets go by the level number in both quests.
ENEMY_SETS = {"A": (1, 2, 7), "B": (3, 5, 8), "C": (4, 6, 9)}
BOSS_SETS = {"A": (1, 2, 5, 7), "B": (3, 4, 6, 8), "C": (9,)}
BOSS_PTR = {"A": 0x9FDB, "B": 0xA3DB, "C": 0xA7DB}       # bank 3: the boss pattern blocks
BOSS_GET, BOSS_GET_BYTES = 0x80BC, bytes.fromhex("a5100aaabd14808500e8bd1480850160")   # bank 3
BLOCK_LOAD, INFO_LOAD, LOAD_TABLE = 0x8047, 0x8070, 0x8043   # bank 6
ENTRY_HOOK, ENTRY_BYTES = 0xB49F, bytes.fromhex("4a4a8510")  # bank 5
LABEL_HOOK, LABEL_BYTES = 0xB02A, bytes.fromhex("adb16bf0eb")
LETTER_TILES = (0x0A, 0x0B, 0x0C, 0x0D)
WORD = (0x1C, 0x11, 0x1B, 0x12, 0x17, 0x0E)                  # SHRINE
DASH = 0x62
TAKE_SRC, TAKE_BYTES = 0x6C11, bytes.fromhex("aabda472")   # (file) bank 1's copy of WRAM's TakeItem: $7391
HELD = 0xA850                           # bank 5: the triforce's exit: LDA #$1B / STA HeldItem


def _rooms(level):
    return {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}


_PIECES = {}


def _pieces(layout: int) -> set:
    """(2026-12-11) The sides each piece of a room's floor reaches, the ladder over one square of water (a moat's,
    a chevron's) - not over two (the second quest's Level 6 lava moat): frozensets of sides."""
    from zora.generate.item_spots import FLOORS, LAYOUT_ID_MASK
    from .dungeons import DOOR_SQUARES, WALK
    lid = layout & LAYOUT_ID_MASK
    if lid not in _PIECES:
        rows = FLOORS[lid]
        land = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in WALK}
        water = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "~"}
        land |= {(x, y) for x, y in water if {(x - 1, y), (x + 1, y)} <= land or {(x, y - 1), (x, y + 1)} <= land}
        out, seen = set(), set()
        for start in sorted(land):
            if start in seen:
                continue
            piece, todo = set(), [start]
            while todo:
                q = todo.pop()
                if q in piece or q not in land:
                    continue
                piece.add(q)
                x, y = q
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            seen |= piece
            sides = frozenset(sd for sd, sqs in DOOR_SQUARES.items() if any(q in piece for q in sqs))
            if sides:
                out.add(sides)
        _PIECES[lid] = out
    return _PIECES[lid]


def _whole(r) -> bool:
    """(2026-12-11) Link crosses the room, the ladder his at most (T rooms and chutes: their own rule, gambit.dungeons'
    passes): not the lava moat (two squares wide), not the turnstile (its push block's off in a shrine)."""
    from .dungeons import SPLIT_TYPES
    return r.room_type in SPLIT_TYPES or len(_pieces(r.layout_code)) <= 1


def _usable(r) -> bool:
    return _whole(r) and not r.is_person and r.room_type not in STAIR_TYPES and r.room_type not in (
        RoomType.ZELDA_ROOM, RoomType.GANON_ROOM, RoomType.DIAMOND_STAIR_ROOM) and \
        r.room_action not in (RoomAction.BLOCK_DOOR, RoomAction.MONEY_OR_LIFE) and \
        r.enemy not in (Enemy.THE_BEAST, Enemy.THE_KIDNAPPED)


def _spots(rooms: dict, ent, table) -> None:
    """(owner 2026-12-04) Each item on a square it may stand on, in a T room or chute on land Link reaches from the
    sides he comes in by (gambit.dungeons.spot_for); none: the item goes (a drop room just opens)."""
    from . import dungeons as D
    from zora.model.enums import ItemPosition
    arr = D.arrivals(rooms, {}, ent)
    for c, r in rooms.items():
        if r.item_info.item == Item.NOTHING:
            continue
        k = D.spot_for(r.layout_code, table, r.item_position, r.room_type, arr.get(c, set()))
        if k is not None:
            r.item_position = ItemPosition(k)
        elif r.item_info.item != Item.TRIFORCE:
            r.item_info = ItemInfo(Item.NOTHING)
            if r.room_action == RoomAction.ALL_DEAD_ITEM:
                r.secret_info = SecretInfo(RoomAction.ALL_DEAD, r.item_position)


def plan(world, dset: str, rng, sets=None, gold=None):
    """The four shrines: [{letter, host, cells, rooms {cell: Room}, entrance, guardian, prize, item_positions}] and
    the grid's LevelBlock. world: a fresh parse (both quests' levels); sets: {set: its levels} when the levels' sets
    are dealt (gambit.levelsets), else ENEMY_SETS. gold (owner 2026-12-11, the rare gold Aquamentus' seed): that
    shrine's number (0-3): its boss group A (an Aquamentus' graphics) and one more room, the gold Aquamentus' (GAQ),
    a dead end off a room by its shutter (gambit.rare's RROOM opens it at the seed's level): "rare", "rare_from"."""
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, ItemInfo, SecretInfo
    from .shapes import grow, STYLES
    levels = world.levels if dset == "2q" else world.levels_2q
    picks, used = [], set()
    ess = rng.sample("AABBCC", 4)       # (owner 2026-12-09: no enemy set more than twice among the four)
    for k in range(4):
        es, bs = ess[k], rng.choice("ABC")
        if gold is not None and k == gold:
            bs = "A"
        sets_now = sets or ENEMY_SETS
        opts = [lv for lv in sets_now[es] if lv not in used] or list(sets_now[es])
        host = rng.choice(opts)
        used.add(host)
        picks.append((host, es, bs))
    for _ in range(1000):
        counts = [rng.randint(12, 16) for _ in range(4)]
        if sum(counts) <= CELLS - (gold is not None):   # (the rare room's cell)
            break
    for attempt in range(60):
        try:
            out, block = _plan(levels, picks, counts, rng, gold)
        except RuntimeError:
            counts = [max(12, c - 1) for c in counts]
            continue
        if dset == "shapes":            # (owner 2026-12-02: Random Shapes, no dark rooms)
            for sh in out:
                for r in sh["rooms"].values():
                    r.item_info = replace(r.item_info, is_dark=False)
        return out, block
    raise RuntimeError("shrines: no plan")


def _guardian(levels, bs, rng, kind=None):
    """(level, room) of a boss of the boss group bs: one of its bosses (alike), then one of its rooms. kind: that
    boss family (its name: "AQUAMENTUS") if the group has one."""
    rooms = [(lv, r) for lv in BOSS_SETS[bs] for r in _rooms(levels[lv - 1]).values()
             if r.enemy in GUARDS and _usable(r)]
    fam = lambda e: e.name.split("_")[-1] if e.name.startswith(("SINGLE", "TRIPLE")) else e.name.split("_")[0]
    kinds = sorted({fam(r.enemy) for _, r in rooms})
    kind = kind if kind in kinds else rng.choice(kinds)
    return rng.choice(sorted(((lv, r) for lv, r in rooms if fam(r.enemy) == kind), key=lambda x: (x[0], x[1].room_num)))


def _plan(levels, picks, counts, rng, gold=None):
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, ItemInfo, SecretInfo, EnemyInfo
    from .shapes import grow, STYLES
    block = LevelBlock([Room.blank(n) for n in range(128)])
    out = []
    taken = set(range(CELLS, 128))
    for letter, ((host, es, bs), n) in enumerate(zip(picks, counts)):
        level = levels[host - 1]
        src = dict(_rooms(level))
        glv, groom = _guardian(levels, bs, rng)
        g0 = 0x100                                                    # (the guardian's room: a key of its own)
        groom = copy.deepcopy(groom)
        q_src = levels[glv - 1].qty_table[groom.enemy_info.count_index]
        if q_src in level.qty_table:                                  # (its count, in the host's count table)
            groom.enemy_info = EnemyInfo(groom.enemy, level.qty_table.index(q_src))
        src[g0] = groom
        cards = {c: r for c, r in src.items() if _usable(r) and (c == g0 or r.enemy not in GUARDS)}
        ent0 = level.entrance_room
        tri0 = next((c for c, r in cards.items() if r.room_type == RoomType.TRIFORCE_ROOM), None)
        if tri0 is None:
            tri0 = next((c for c, r in src.items() if r.item_info.item == Item.TRIFORCE), None)
        if tri0 is None:                                              # (Level 9: a room of its own, emptied)
            tri0 = rng.choice(sorted(c for c, r in cards.items() if r.enemy not in GUARDS and c != ent0
                                     and r.room_type in (RoomType.PLAIN_ROOM, RoomType.SINGLE_BLOCK_ROOM,
                                                         RoomType.FOUR_SHORT_ROOM, RoomType.FOUR_TALL_ROOM)))
        others = [c for c in sorted(cards) if c not in (g0, ent0, tri0)]
        rng.shuffle(others)
        others.sort(key=lambda c: cards[c].enemy in HARD)            # (monsters a sword can beat first)
        while 3 + len(others) < n:                                    # (a small host: some rooms twice)
            others.append(rng.choice(others[:max(1, len(others))]))
        for _ in range(300):
            style = rng.choice(STYLES)
            free = [c for c in range(CELLS) if c not in taken]
            st = rng.choice(free)
            col = st % 16
            lo = rng.randint(max(0, col - 7), min(col, 8))
            cells = grow(n, st, taken, style, rng, lo)
            if not cells:
                continue
            got = _lay(cells, rng)
            if got:
                break
        else:
            raise RuntimeError(f"shrine {'ABCD'[letter]}: no shape")
        taken |= set(cells)
        ent, guard, prize, tree = got
        order = [c for c in cells if c not in (ent, guard, prize)]
        assign = {ent: ent0, guard: g0, prize: tri0}
        assign.update(zip(order, others))
        rooms = {}
        for c, old in assign.items():
            r = copy.deepcopy(src[old])
            r.room_num = c
            item = r.item_info.item
            keep = item if item in KEEP_ITEMS and c not in (guard, prize) else Item.NOTHING
            r.item_info = ItemInfo(keep)
            act = r.room_action if r.room_action in (RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM) else RoomAction.NONE
            if act == RoomAction.ALL_DEAD_ITEM and keep == Item.NOTHING:
                act = RoomAction.ALL_DEAD
            r.secret_info = SecretInfo(act, r.item_position)
            if r.movable_block:         # (owner 2026-12-04: its push did nothing here - no stairs, no block shutters)
                r.layout_info = replace(r.layout_info, movable_block=False)
            rooms[c] = r
        rooms[prize].item_info = ItemInfo(Item.TRIFORCE)            # (the prize: shown by gambit.deck's routine)
        rooms[prize].enemy_info = EnemyInfo(Enemy.NOTHING)          # (no monsters with it)
        rooms[prize].secret_info = SecretInfo(RoomAction.NONE, rooms[prize].item_position)
        rooms[guard].secret_info = SecretInfo(RoomAction.ALL_DEAD, rooms[guard].item_position)
        if not _doors(rooms, tree, ent, guard, prize, rng):
            raise RuntimeError(f"shrine {'ABCD'[letter]}: no doors")
        extra = {}
        if gold == letter:              # (owner 2026-12-11: the rare gold Aquamentus' room)
            rare, frm = _rare_room(levels, level, rooms, cells, taken, ent, guard, prize, rng)
            taken.add(rare)
            cells = list(cells) + [rare]
            extra = dict(rare=rare, rare_from=frm)
        _spots(rooms, ent, list(level.item_position_table))
        for c, r in rooms.items():
            block[c] = r
        out.append(dict(letter=letter, host=host, enemy_set=es, boss_set=bs, guardian_from=glv,
                        cells=sorted(cells), rooms=rooms, entrance=ent, guardian=guard,
                        prize=prize, item_positions=list(level.item_position_table), **extra))
    return out, block


def _rare_room(levels, level, rooms, cells, taken, ent, guard, prize, rng):
    """(owner 2026-12-11) The gold Aquamentus' room: a free cell beside a room of the shrine (not the guardian's or
    the prize's; no item to drop), an Aquamentus' room (boss group A's) with its one door open to it; that room's
    side a shutter, its only one (its others open, its monsters no longer open shutters): gambit.rare's RROOM opens
    it at the seed's level. Returns (the cell, the room it's off)."""
    from zora.model.rooms import ItemInfo, SecretInfo, EnemyInfo
    cs = set(cells)
    opts = [(c, sd, n) for c in sorted(cells) if c not in (guard, prize) and
            rooms[c].room_action != RoomAction.ALL_DEAD_ITEM and rooms[c].room_type not in STAIR_TYPES
            for sd in Side if not (c == ent and sd == S)
            and (n := neighbor(c, sd)) is not None and n < CELLS and n not in taken and n not in cs
            and any(_crosses(rooms[c], o, sd) for o in Side if o != sd and rooms[c].walls[o] != SOLID)]
    #   (its door on land Link reaches from one of the room's own, the ladder his at most)
    if not opts:
        raise RuntimeError("shrine: no room for the rare one")
    c, sd, n = rng.choice(opts)
    glv, groom = _guardian(levels, "A", rng, "AQUAMENTUS")
    r = copy.deepcopy(groom)
    q_src = levels[glv - 1].qty_table[r.enemy_info.count_index]
    if q_src in level.qty_table:
        r.enemy_info = EnemyInfo(r.enemy, level.qty_table.index(q_src))
    r.room_num = n
    r.item_info = ItemInfo(Item.NOTHING)
    r.secret_info = SecretInfo(RoomAction.NONE, r.item_position)
    if r.movable_block:
        r.layout_info = replace(r.layout_info, movable_block=False)
    for s in Side:
        r.walls[s] = SOLID
    r.walls[sd.opposite] = OPEN
    rooms[n] = r
    p = rooms[c]
    for s in Side:
        if p.walls[s] == SHUTTER:
            p.walls[s] = OPEN
    p.walls[sd] = SHUTTER
    if p.room_action == RoomAction.ALL_DEAD:
        p.secret_info = SecretInfo(RoomAction.NONE, p.item_position)
    return n, c


def _lay(cells, rng):
    """(way in, guardian, prize, tree edges) on a shape: the prize a leaf of a random tree, the guardian its one
    neighbour, the way in a room whose south isn't the shape's, as far from the guardian as can be."""
    cs = set(cells)
    for _ in range(40):
        edges = [(c, sd) for c in cells for sd in (E, S) if neighbor(c, sd) in cs]
        rng.shuffle(edges)
        up = {c: c for c in cells}

        def root(c):
            while up[c] != c:
                up[c] = up[up[c]]
                c = up[c]
            return c
        tree = []
        for c, sd in edges:
            n = neighbor(c, sd)
            if root(c) != root(n):
                up[root(c)] = root(n)
                tree.append((c, sd))
        deg = {c: 0 for c in cells}
        for c, sd in tree:
            deg[c] += 1
            deg[neighbor(c, sd)] += 1
        leaves = [c for c in cells if deg[c] == 1]
        rng.shuffle(leaves)
        for prize in leaves:
            guard = next(neighbor(c, sd) if c == prize else c for c, sd in tree if prize in (c, neighbor(c, sd)))
            if deg[guard] < 2:
                continue
            # distances in the tree from the guardian
            adj = {c: [] for c in cells}
            for c, sd in tree:
                adj[c].append(neighbor(c, sd))
                adj[neighbor(c, sd)].append(c)
            dist, todo = {guard: 0}, [guard]
            while todo:
                x = todo.pop(0)
                for y in adj[x]:
                    if y not in dist:
                        dist[y] = dist[x] + 1
                        todo.append(y)
            ents = [c for c in cells if c not in (prize, guard) and neighbor(c, S) not in cs]
            if not ents:
                continue
            ent = max(ents, key=lambda c: (dist[c], rng.random()))
            return ent, guard, prize, tree
    return None


def _crosses(r, a, b) -> bool:
    """(2026-12-11: a shrine's lava moat was crossed by a ladder clip) Link goes from side a (None: up stairs) to side
    b of the room: one piece of its floor (the ladder over one square of water: _pieces) reaches both doors."""
    from .dungeons import passes
    if a is None or a == b:
        return True
    if not passes(r.room_type, a, b):
        return False
    return any(a in sd and b in sd for sd in _pieces(r.layout_code))


def _on_land(rooms, entrance, start=S) -> set:
    """The cells Link walks to from a cell (arriving from side start), the ladder his at most (_crosses)."""
    seen, todo, cells = set(), [(entrance, start)], set()
    while todo:
        c, a = todo.pop()
        if (c, a) in seen:
            continue
        seen.add((c, a))
        cells.add(c)
        r = rooms[c]
        for b in Side:
            if r.walls[b] == SOLID or (c == entrance and b == S and start == S) or not _crosses(r, a, b):
                continue
            n = neighbor(c, b)
            if n in rooms:
                todo.append((n, b.opposite))
    return cells


def _doors(rooms, tree, ent, guard, prize, rng) -> bool:
    """The doors on the tree's edges (every other side a wall)."""
    for r in rooms.values():
        for sd in Side:
            r.walls[sd] = SOLID
    rooms[ent].walls[S] = OPEN                                        # the way out
    # (owner 2026-12-06: and never on a hungry Goriya's side, as in the levels: its own doors open)
    ok_shut = lambda c: rooms[c].enemy not in HARD and rooms[c].enemy != Enemy.HUNGRY_GORIYA and c != prize
    inner = [(c, sd) for c, sd in tree if prize not in (c, neighbor(c, sd))]
    for t in range(200):
        rng.shuffle(inner)
        inner.sort(key=lambda e: ok_shut(e[0]) or ok_shut(neighbor(*e)))   # (doors no shutter can go on first)
        kinds = {}
        n_open, n_bomb = rng.randint(0, 2), rng.randint(0, 2)
        slots = ["open"] * n_open + ["bomb"] * n_bomb
        rng.shuffle(slots)
        p_lock = 0.3 * (1 - t / 200)
        for e in inner:
            c, n = e[0], neighbor(*e)
            shut = ok_shut(c) or ok_shut(n)
            if not shut:
                kinds[e] = slots.pop() if slots else "lock"
            elif slots and rng.random() < 0.3:
                kinds[e] = slots.pop()
            else:
                kinds[e] = "lock" if rng.random() < p_lock else "shut"
        # walls
        for c, sd in inner:
            n = neighbor(c, sd)
            k = kinds[(c, sd)]
            if k == "open":
                a = b = OPEN
            elif k == "bomb":
                a = b = WallType.BOMB_HOLE
            elif k == "lock":
                a = b = WallType.LOCKED_DOOR_1
            else:
                a = SHUTTER if ok_shut(c) else OPEN
                b = SHUTTER if ok_shut(n) else OPEN
            rooms[c].walls[sd], rooms[n].walls[sd.opposite] = a, b
        pe = next(e for e in tree if prize in (e[0], neighbor(*e)))
        c, sd = pe
        n = neighbor(c, sd)
        g_side, p_side = (sd, sd.opposite) if c == guard else (sd.opposite, sd)
        rooms[guard].walls[g_side] = SHUTTER                          # the prize: behind the guardian's shutter
        rooms[prize].walls[p_side] = OPEN
        # (owner 2026-12-02) no key logic: keys can be bought (the wood sword cave's shop)
        full = {x: _Trial(r.room_type, {s: r.walls[s] for s in Side}) for x, r in rooms.items()}
        if _reach(full, {}, ent) != set(rooms) or not _back(full, {}, ent):
            continue
        if _on_land(rooms, ent) != set(rooms) or not all(ent in _on_land(rooms, c, None) for c in rooms):
            continue                    # (2026-12-11: never past what the ladder crosses)
        if sum(1 for e in inner if kinds[e] == "open") > 2 or sum(1 for e in inner if kinds[e] == "bomb") > 2:
            continue
        for c, r in rooms.items():                                    # a shutter: the room opens it when cleared
            if SHUTTER in [r.walls[s] for s in Side] and r.room_action == RoomAction.NONE:
                r.secret_info = type(r.secret_info)(RoomAction.ALL_DEAD, r.item_position)
            assert not (r.enemy == Enemy.HUNGRY_GORIYA and SHUTTER in [r.walls[s] for s in Side]), \
                "a shutter in a shrine's bait room"
        return True
    return False


def roars(shrines) -> None:
    """The rooms next to each guardian roar its sound (the game's boss sound, while it lives)."""
    from dataclasses import replace
    from .roar import sound_of
    for sh in shrines:
        g = sh["guardian"]
        snd = sound_of(sh["rooms"][g].enemy)
        for sd in Side:
            n = neighbor(g, sd)
            if n in sh["rooms"]:
                r = sh["rooms"][n]
                r.item_info = replace(r.item_info, boss_sound=snd)


def place(rom: bytearray, quest: int, rng) -> dict:
    """Shrines A-D: the letter cave (the old man who gives it: owner 2026-12-03, built 2026-12-05) becomes shrine C,
    the letter's only from the deck then; the rest are the overworld's potion shops (all four without a letter
    cave). {letter: screen}."""
    from .overworld import B, ways_in, name
    shops = [s for s in range(128) if rom[B + s] >> 2 == POTION_SHOP and ways_in(rom, s, quest, True)]
    letter = [s for s in range(128) if rom[B + s] >> 2 == LETTER_CAVE and ways_in(rom, s, quest, True)]
    assert len(shops) >= 4 - min(1, len(letter)), len(shops)
    picks = rng.sample(shops, 4 - min(1, len(letter)))
    if letter:
        picks.insert(2, rng.choice(letter))
        for s in letter[:]:             # (a dealt overworld can have two: the other a potion shop)
            if s != picks[2]:
                rom[B + s] = (rom[B + s] & 0x03) | (POTION_SHOP << 2)
    for k, s in enumerate(picks):
        rom[B + s] = (rom[B + s] & 0x03) | (DESTS[k] << 2)
    return {"ABCD"[k]: name(s) for k, s in enumerate(picks)}


def _alloc5(rom, a_make):
    """(owner 2026-12-04: bank 5 is all but full) the smallest region it fits, bank5b last (gambit.deck takes most
    of it later)."""
    room = lambda r: space.REGIONS[r][2] - space.next_free(rom, r)
    for reg in sorted(("bank5d", "bank5e", "bank5", "columns", "bank5h"), key=room) + ["bank5b"]:
        org = space.next_free(rom, reg)
        a = a_make(org)
        bank, lo, hi = space.REGIONS[reg]
        if org + len(a.bytes()) <= hi:
            assert space.alloc(rom, reg, a.bytes()) == org
            return a
    raise AssertionError("bank 5: no room")


def apply(rom: bytearray, shrines, block, dset: str, eng: dict, spot=None) -> dict:
    """The shrines in the game (see the module's docstring). Returns {"tramp": the prize's fixed-bank trampoline}."""
    from zora.rom.serialize.levels import encode_level_block
    from .dungeons import block_address, BLOCK_HIGH
    from .deck import FLAG
    from .offers import HEARTS, N, P, BANDS
    grid, data = (0, 1) if dset == "2q" else (2, 3)
    enc = encode_level_block(block, 0x03)
    rom[block_address(grid):block_address(grid) + len(enc)] = enc
    grid_cpu = BLOCK_HIGH[grid] << 8
    org = BLOCK_HIGH[data] << 8
    # bank 6: the load wrappers and the shrines' records (over the slot no level reads)
    a = Asm(org)
    # (the overworld's load, level 0: no shrine any more)
    a.label("blk").b(0xA5, 0x10).br(0xD0, "b_lv").abs(0x8D, SHRINE).abs(0x4C, "ow")
    a.label("b_lv").abs(0xAD, SHRINE).br(0xF0, "bv")
    a.b(0xA9, 0x00, 0x85, 0x00, 0xA9, grid_cpu >> 8, 0x85, 0x01).abs(0x20, 0x80A4).abs(0x4C, 0x80D7)
    a.label("bv").abs(0x4C, BLOCK_LOAD)
    a.label("ow")
    if spot:                            # (gambit.secret) the four prizes: the spot's secret version, its marker on
        from .secret import ON, ON_BIT
        a.abs(0x20, BLOCK_LOAD)
        for k, sh in enumerate(shrines):
            a.b(0xA4, 0x16).abs(0xB9, "soff").b(0x18, 0x69, sh["prize"], 0xA8)
            a.abs(0xB9, FLAGS_BASE).b(0x29, 0x10).br(0xF0, "o_off")
        a.abs(0xAD, ON).b(0x09, ON_BIT).abs(0x8D, ON).b(0xA2, spot["screen"])
        for at, v in zip((0x687E, 0x68FE, 0x69FE, 0x6AFE), spot["on"]):           # tables A, B, D, F
            a.b(0xA9, v).abs(0x9D, at)
        a.b(0x60)
        a.label("o_off").abs(0xAD, ON).b(0x29, 0xFF ^ ON_BIT).abs(0x8D, ON).b(0x60)
    else:
        a.abs(0x4C, BLOCK_LOAD)
    a.label("inf").abs(0x20, INFO_LOAD).b(0xA5, 0x10).br(0xF0, "i_x").abs(0xAD, SHRINE).br(0xD0, "is")
    a.label("i_x").b(0x60)
    a.label("is").abs(0xAD, FLAG).b(0x29, NEWFILE_BIT).br(0xD0, "mem")             # a new file: clear its memory
    a.b(0xA6, 0x16).abs(0xBC, "soff").b(0xA2, CELLS, 0xA9, 0x00)
    a.label("clr").abs(0x99, FLAGS_BASE).b(0xC8, 0xCA).br(0xD0, "clr")
    a.abs(0xAD, FLAG).b(0x09, NEWFILE_BIT).abs(0x8D, FLAG)
    a.label("mem").b(0xA6, 0x16).abs(0xBD, "flo").abs(0x8D, 0x6BAF).b(0xA9, FLAGS_BASE >> 8).abs(0x8D, 0x6BB0)
    a.abs(0xAE, SHRINE).abs(0xBD, "rlo").b(0x85, 0x00).abs(0xBD, "rhi").b(0x85, 0x01).b(0xA0, 0x00)
    for at in (0x6BAD, 0x6BAE, 0x6BBC, 0x6BAB, 0x6BAC):                           # way in, prize, guardian, map
        a.b(0xB1, 0x00).abs(0x8D, at).b(0xC8)
    for k, (at, n) in enumerate(((0x6BA7, 4), (0x6BBD, 16))):                      # item places, map bits
        a.b(0xA2, 0x00).label(f"c{k}").b(0xB1, 0x00).abs(0x9D, at).b(0xC8, 0xE8, 0xE0, n).br(0xD0, f"c{k}")
    a.b(0xB1, 0x00, 0x85, 0x02, 0xC8, 0xA2, 0x00)                                 # the map's drawing
    a.label("c2").b(0xB1, 0x00).abs(0x9D, 0x6BCD).b(0xC8, 0xE8, 0xE4, 0x02).br(0xD0, "c2")
    a.b(0xA9, 0xFF, 0xA2, 0x09).label("st").abs(0x9D, 0x6BB2).b(0xCA).br(0x10, "st")   # no stairs
    a.b(0x60)
    a.label("soff").b(*[CELLS * f for f in range(3)])
    a.label("flo").b(*[(FLAGS_BASE + CELLS * f) & 0xFF for f in range(3)])
    from zora.generate.shapes.minimap import synthesize_minimap
    recs = []
    for sh in shrines:
        md, cmds, ms, mc = synthesize_minimap(set(sh["cells"]))
        recs.append(bytes([sh["entrance"], sh["prize"], sh["guardian"], ms, mc]) + bytes(sh["item_positions"]) +
                    md + bytes([len(cmds)]) + cmds)
    a.label("rlo").b(0)
    a.out += [("lo", f"r{k}") for k in range(len(recs))]
    a.label("rhi").b(0)
    a.out += [("hi", f"r{k}") for k in range(len(recs))]
    for k, r in enumerate(recs):
        a.label(f"r{k}").b(*r)
    code = a.bytes()
    assert len(code) <= 0x300, len(code)
    rom[block_address(data):block_address(data) + 0x300] = bytes(code) + b"\xFF" * (0x300 - len(code))
    t = R.off(6, LOAD_TABLE)
    assert rom[t:t + 4] == bytes.fromhex("47807080"), rom[t:t + 4].hex()
    rom[t:t + 4] = bytes([a.labels["blk"] & 0xFF, a.labels["blk"] >> 8, a.labels["inf"] & 0xFF, a.labels["inf"] >> 8])
    # bank 5: the overworld's door into a level, the label
    hosts = [sh["host"] for sh in shrines]

    def entry(org):
        e = Asm(org)
        e.label("e").b(0x4A, 0x4A, 0xC9, DESTS[0]).br(0x90, "lv").b(0xE9, DESTS[0] - 1).abs(0x8D, SHRINE)
        e.b(0xAA).abs(0xBD, "host").b(0x85, 0x10, 0x60)
        e.label("lv").b(0x85, 0x10, 0xA9, 0x00).abs(0x8D, SHRINE).b(0x60)
        e.label("host").b(0, *hosts)
        # the label: SHRINE-A..D in the tile buffer, for a shrine (else the game's own)
        e.label("lab").abs(0xAD, SHRINE).br(0xD0, "shr").abs(0xAD, 0x6BB1).br(0xD0, "has").abs(0x4C, 0xB01A)
        e.label("has").abs(0x4C, 0xB02F)
        e.label("shr").abs(0xAE, 0x0301).b(0xA0, 0x00)
        e.label("cp").abs(0xB9, "rec").abs(0x9D, 0x0302).b(0xE8, 0xC8, 0xC0, 10).br(0xD0, "cp")
        e.abs(0xAD, SHRINE).b(0x18, 0x69, LETTER_TILES[0] - 1).abs(0x9D, 0x0302).b(0xE8)
        e.b(0xA9, 0xFF).abs(0x9D, 0x0302).abs(0x8E, 0x0301).b(0xA9, 0x00).abs(0x4C, 0xB018)
        e.label("rec").b(0x20, 0x42, 0x08, *WORD, DASH)
        return e
    e = _alloc5(rom, entry)
    # bank 3: the boss-set getter (A = the level * 2 -> $00/$01): in a shrine, its boss group's
    g = Asm(space.next_free(rom, "bank3"))
    g.label("bg").b(0xA5, 0x10, 0x0A, 0xAA).br(0xF0, "v").abs(0xAC, SHRINE).br(0xF0, "v")
    g.abs(0xB9, "blo").b(0x85, 0x00).abs(0xB9, "bhi").b(0x85, 0x01, 0x60)
    g.label("v").abs(0xBD, 0x8014).b(0x85, 0x00, 0xE8).abs(0xBD, 0x8014).b(0x85, 0x01, 0x60)
    g.label("blo").b(0, *[BOSS_PTR[sh["boss_set"]] & 0xFF for sh in shrines])
    g.label("bhi").b(0, *[BOSS_PTR[sh["boss_set"]] >> 8 for sh in shrines])
    assert space.alloc(rom, "bank3", g.bytes()) == g.org
    R.expect(rom, R.off(3, BOSS_GET), BOSS_GET_BYTES, "bank 3's boss-set getter")
    rom[R.off(3, BOSS_GET):R.off(3, BOSS_GET) + 3] = bytes([0x4C, g.labels["bg"] & 0xFF, g.labels["bg"] >> 8])
    R.expect(rom, R.off(5, ENTRY_HOOK), ENTRY_BYTES, "the overworld's level door")
    rom[R.off(5, ENTRY_HOOK):R.off(5, ENTRY_HOOK) + 4] = bytes([0x20, e.labels["e"] & 0xFF, e.labels["e"] >> 8, 0xEA])
    R.expect(rom, R.off(5, LABEL_HOOK), LABEL_BYTES, "the level label")
    L = e.labels["lab"]
    rom[R.off(5, LABEL_HOOK):R.off(5, LABEL_HOOK) + 5] = bytes([0x4C, L & 0xFF, L >> 8, 0xEA, 0xEA])
    # bank 1: the prize (Link's level: line L, 14-16 line 0), through the fixed bank
    p = Asm(space.next_free(rom, "bank1"))
    from .relics import GATE, FN_RSHR    # (owner 2026-12-04: a relic it keeps is its prize, gambit.relics' RSHR)
    from . import hard as HD
    p.label("p").b(0xA9, 0x00, 0xA2, FN_RSHR).abs(0x20, GATE).br(0xD0, "pn")
    HD.level_hi(p)
    p.b(0x18, 0x69, 0x01, 0xC9, 14).br(0x90, "pl").b(0xA9, 0x00)
    p.label("pl").b(0x18, 0x69, 5 * BANDS, 0xA2, 0x01).abs(0x20, eng["pick"])
    # (owner 2026-12-04) nothing left: a bomb upgrade below 32 bombs (gambit.bombup), else a red potion
    from . import bombup as BU
    p.abs(0xAE, N).br(0xD0, "ph").b(0xA9, 0x20).abs(0xAE, BU.MAX_BOMBS).b(0xE0, BU.MOST).br(0xB0, "pn")
    p.b(0xA9, BU.CODE).br(0xD0, "pn")
    p.label("ph").abs(0xAE, P).abs(0xBD, eng["code"])
    p.label("pn").abs(0x8D, PRIZE).b(0xA9, 0x05).abs(0x4C, 0xFFAC)              # (bank 5 back, to the caller)
    assert space.alloc(rom, "bank1", p.bytes()) == p.org
    # the fixed bank's free runs (both ROMs): the prize's trampoline, and TakeItem's (WRAM $7391: TAX /
    # LDA ItemIdToSlot,X) check: the prize taken -> out as the triforce (JSR $EBA3 / mode $12), Link holding it
    # (owner 2026-12-31 bug: leaving the lake's screen after the recorder drained it froze the game) not $FF42: that
    # $FF is the drain routine's JMP $FF0A's high byte - the free run starts at $FF43 (13 bytes, to $FF4F)
    TAKE_AT = 0xFF43
    tramp = 0xFAE4
    tr = bytes([0xA9, 0x01, 0x20, 0xAC, 0xFF, 0x4C, p.org & 0xFF, p.org >> 8])
    take = bytes([0xCD, PRIZE & 0xFF, PRIZE >> 8, 0xD0, 0x03, 0x20, 0x94, 0xED, 0xAA, 0xBD, 0xA4, 0x72, 0x60])
    out2 = bytes([0x48, 0xA9, NO_PRIZE, 0x8D, PRIZE & 0xFF, PRIZE >> 8, 0x20, 0xA3, 0xEB, 0x4C, 0x2A, 0xEB])
    out3 = bytes([0xA9, 0x12, 0x85, 0x12, 0x68, 0x60])
    for at, code in ((tramp, tr), (TAKE_AT, take), (0xED94, out2), (0xEB2A, out3)):
        R.expect(rom, R.off(7, at), b"\xFF" * len(code), f"the fixed bank's free room (${at:04X})")
        rom[R.off(7, at):R.off(7, at) + len(code)] = code
    R.expect(rom, TAKE_SRC, TAKE_BYTES, "TakeItem's slot lookup (its ROM copy)")
    rom[TAKE_SRC:TAKE_SRC + 4] = bytes([0x20, TAKE_AT & 0xFF, TAKE_AT >> 8, 0xEA])
    R.expect(rom, R.off(5, HELD), bytes.fromhex("a91b"), "the triforce's exit: the held item")
    rom[R.off(5, HELD):R.off(5, HELD) + 2] = bytes([0xA5, 0xAB])                # (the room's item: the prize too)
    letters(rom, shrines)
    from .dungeons import EXIT_HOOK, EXIT_BYTES, exit_hook
    if rom[R.off(5, EXIT_HOOK):R.off(5, EXIT_HOOK) + 4] == EXIT_BYTES:
        exit_hook(rom)                  # (a shrine's way in can be anywhere)
    recs_at = [block_address(data) + a.labels[f"r{k}"] - org for k in range(len(recs))]
    return dict(tramp=tramp, recs=recs_at, size=len(code) + len(e.bytes()) + len(p.bytes()) + 39)


ROW_SITE = 0xB28E                       # bank 5: LDA SubmenuTransferBufSelectorsOW,Y ($B225) / STA TileBufSelector
TRI_SEL, TRI_ROW = 0x5A, 0xA235         # the triforce frame's bottom row's selector; its record (bank 6)


def letters(rom: bytearray, shrines) -> None:
    """(owner 2026-12-02, as Legend of Link) The overworld item screen's TRIFORCE gets A B to its left and C D to
    its right, each shrine's letter once its prize is taken (its prize room's memory, bit $10). The submenu's row cue
    for the triforce frame's bottom row writes that row and the letters' row into the tile buffer instead
    (selector 0). Once per item screen."""
    enc = lambda c: 0x24 if c == " " else ord(c) - 55
    b6 = R.off(6, TRI_ROW)
    bottom = bytes(rom[b6:b6 + 15])
    assert bottom[:3] == bytes([0x2B, 0x6A, 0x0C]) and rom[b6 + 15] == 0xFF, bottom.hex()
    text = list(bottom) + [0x2B, 0xA9, 0x0E] + [enc(c) for c in "AB TRIFORCE CD"] + [0xFF]
    spots = tuple(15 + 3 + x for x in (0, 1, 12, 13))         # A B ... C D in the record
    R.expect(rom, R.off(5, ROW_SITE), bytes([0xB9, 0x25, 0xB2, 0x85, 0x14]), "the item screen's row cue")

    def build(org):
        a = Asm(org)
        a.label("row").b(0xB9, 0x25, 0xB2, 0xC9, TRI_SEL).br(0xF0, "t_go").b(0x60)
        a.label("t_go").b(0xA2, len(text) - 1)
        a.label("t_cp").abs(0xBD, "rec").abs(0x9D, 0x0302).b(0xCA).br(0x10, "t_cp")
        for k, sp in enumerate(spots):
            a.b(0xA4, 0x16).abs(0xB9, "soff").b(0x18, 0x69, shrines[k]["prize"], 0xA8)
            a.abs(0xB9, FLAGS_BASE).b(0x29, 0x10).br(0xD0, f"t_k{k}").b(0xA9, 0x24).abs(0x8D, 0x0302 + sp)
            a.label(f"t_k{k}")
        a.b(0xA9, len(text) - 1).abs(0x8D, 0x0301).b(0xA9, 0x00, 0x60)        # (selector 0: the tile buffer)
        a.label("soff").b(*[CELLS * f for f in range(3)])
        a.label("rec").b(*text)
        return a
    a = _alloc5(rom, build)
    r = a.labels["row"]
    rom[R.off(5, ROW_SITE):R.off(5, ROW_SITE) + 3] = bytes([0x20, r & 0xFF, r >> 8])
