"""Major Item Shuffle (owner 2026-12-03; Gambitomize off only, the shops as vanilla): the major items move between
their spots, then a logic check makes sure Link can reach every one.

  items      the 15 majors (both boomerangs, the bow, raft, ladder, power bracelet, recorder, wand, red candle,
             magic key, book, red ring, silver arrows, the coast's heart and - owner 2026-12-09 - the white sword)
             are taken from their spots (the levels' rooms and cellars, the Armos, the coast, the white sword
             cave), shuffled and dealt back
  intra      as items; then each level 1-8, 50/50, its heart container changes places with one of its cellars'
  full       the 8 levels' heart containers join the 14 before the deal

The logic: from the start screen, with the wood sword and what the vanilla shops sell (bombs, the blue candle,
arrows, bait), Link walks the overworld (the ladder crosses a square of water; the raft goes north from a dock);
a screen's entrance needs what its secret needs (a green bush the red candle, a rock the bracelet, a lake the
recorder); inside a level ZORA's logic walk (gambit's levels are ZORA's model): Gohma needs the bow, Digdogger the
recorder, Ganon the bow and the silver arrows (his room reached with them: the end), moat rooms the ladder;
Level 9 needs the 8 triforces. Each
item Link reaches is his, and so on until nothing new. A spot he can't reach: its item changes places with another
spot's, at random, and the check runs again (a fresh deal after 200 tries).

The coast's spot needs the ladder (it lies past the water); the Armos's, its screen's Armos; the white sword cave's,
its screen and the hearts it asks for (3 and the heart containers Link has reached)."""
from . import overworld as O, rom as R

MODES = ("off", "items", "intra", "full")
ARMOS_HOOK, COAST_HOOK = 0x8CF4, 0xB889          # (bank 4 / bank 5) LDA #item / STA $AB: the Armos's, the coast's
ARMOS_BYTES, COAST_BYTES = bytes.fromhex("a91485ab"), bytes.fromhex("a91a85ab")
COAST_SCREEN = 0x5F
WS_CAVE = 0x12                                   # (owner 2026-12-09) the white sword cave: its item (the cave table's
WS_ITEM = 0x18600 + 16 + 3 * 2 + 1               #  cave 2, its middle ware; file) and its hearts (file $490D: (n-1) << 4)
WS_HEARTS = 0x490D
FIX_TRIES, DEALS = 200, 20


def _items():
    from zora.model.enums import Item as I
    majors = (I.WOOD_BOOMERANG, I.MAGICAL_BOOMERANG, I.BOW, I.RAFT, I.LADDER, I.POWER_BRACELET, I.RECORDER, I.WAND,
              I.RED_CANDLE, I.MAGICAL_KEY, I.BOOK, I.RED_RING, I.SILVER_ARROWS)
    base = (I.WOOD_SWORD, I.BOMBS, I.BLUE_CANDLE, I.WOOD_ARROWS, I.BAIT)
    return I, majors, base


# ---- the spots ------------------------------------------------------------------------------------------------------
def spots(world, rom: bytes):
    """[(kind, where)]: ("room", (level, cell)), ("cellar", (level, cell)), ("armos", None), ("coast", None); and
    {level: [its heart rooms]}, {level: [its cellars]} (levels 1-8)."""
    from zora.model.enums import RoomType
    I, majors, _ = _items()
    out, hearts, cellars = [], {}, {}
    for lv in world.levels:
        n = lv.level_num
        for c in sorted(lv.room_nums):
            it = lv.block.room(c).item_info.item
            if it in majors:
                out.append(("room", (n, c)))
            elif it == I.HEART_CONTAINER and n <= 8:
                hearts.setdefault(n, []).append(c)
        for st in lv.block.staircases:
            if st.room_type == RoomType.ITEM_STAIRCASE and st.return_dest in lv.room_nums:
                cellars.setdefault(n, []).append(st.room_num)
                if st.item in majors:
                    out.append(("cellar", (n, st.room_num)))
    out += [("armos", None), ("coast", None), ("wsword", None)]
    return out, hearts, cellars


def get(world, rom, spot):
    kind, w = spot
    if kind == "room":
        return world.levels[w[0] - 1].block.room(w[1]).item_info.item
    if kind == "cellar":
        return world.levels[w[0] - 1].block.staircase(w[1]).item
    from zora.model.enums import Item
    if kind == "wsword":
        return Item(rom[WS_ITEM] & 0x3F)
    return Item(rom[R.off(4 if kind == "armos" else 5, ARMOS_HOOK if kind == "armos" else COAST_HOOK) + 1])


def put(world, rom, spot, item) -> None:
    from dataclasses import replace
    kind, w = spot
    if kind == "room":
        r = world.levels[w[0] - 1].block.room(w[1])
        r.item_info = replace(r.item_info, item=item)
    elif kind == "cellar":
        world.levels[w[0] - 1].block.staircase(w[1]).item = item
    elif kind == "wsword":
        rom[WS_ITEM] = rom[WS_ITEM] & 0xC0 | int(item)
    else:
        rom[R.off(4 if kind == "armos" else 5, ARMOS_HOOK if kind == "armos" else COAST_HOOK) + 1] = int(item)


# ---- the overworld ----------------------------------------------------------------------------------------------------
class Overworld:
    """The overworld as the ROM has it: walk graphs on foot and with the ladder, each screen's entrance needs."""

    def __init__(self, rom: bytes):
        W = O._zora()
        self.W = W
        self.rom = rom
        self.graphs = {ladder: self._graph(ladder) for ladder in (False, True)}
        self.docks = [(s, c, r) for s in range(128) for c in range(16) for r in range(1, 11)
                      if O.layout(rom, s)[c][r] == O.DOCK and O.layout(rom, s)[c][r - 1] in O.WATER_SQUARES]

    def _graph(self, ladder):
        W = self.W
        from zora.rom.vanilla_overworld.layouts import square_tiles
        regs = {}
        for s in range(128):
            tiles = [[0] * W.COLUMNS for _ in range(W.ROWS)]
            for col, squares in enumerate(O.layout(self.rom, s)):
                for row, sq in enumerate(squares):
                    tl, bl, tr, br = square_tiles(bytes(self.rom), sq)
                    tiles[2 * row][2 * col], tiles[2 * row + 1][2 * col] = tl, bl
                    tiles[2 * row][2 * col + 1], tiles[2 * row + 1][2 * col + 1] = tr, br
            if s == W.FALSE_WALL_SCREEN:
                for row in W.FALSE_WALL_ROWS:
                    for column in W.FALSE_WALL_COLUMNS:
                        tiles[row][column] = W.OPEN_TILE
            regs[s] = W.screen_regions(tiles, ladder)
        exits = {}
        for s, rg in regs.items():
            for side, (_, _, opposite) in W.SIDES.items():
                o = W.neighbor(s, side)
                if o is None:
                    continue
                for pos, r in rg.edges[side].items():
                    arr = regs[o].arrival(opposite, pos)
                    if r is not None and arr is not None:
                        exits.setdefault((s, r), set()).add((o, arr))
        return {"regions": regs, "exits": exits}

    def near(self, g, s, squares) -> set:
        """The regions of screen s beside the squares (column, row)."""
        rg = g["regions"][s]
        out = set()
        for c, r in squares:
            for dr in range(2 * r - 1, 2 * r + 4):
                for dc in range(2 * c - 2, 2 * c + 3):
                    if (dr, dc) in rg.positions:
                        out.add((s, rg.positions[(dr, dc)]))
        return out

    def reach(self, held) -> set:
        """The (screen, region)s of the graph Link walks to (with the ladder's graph when held)."""
        I = _items()[0]
        g = self.graphs[I.LADDER in held]
        s0 = self.rom[O.START_SCREEN]
        row = (self.rom[O.START_Y] - 13) // 16
        start = O.start_node(g, s0, row)
        todo = [start] if start[1] is not None else [(s0, r) for r in range(g["regions"][s0].count)]
        seen = set(todo)
        rafts = {}
        if I.RAFT in held:
            for s, c, r in self.docks:
                a = self.near(g, s, [(c, r)])
                up = s - 16
                while up >= 0 and all(sq in O.WATER_SQUARES for sq in (O.layout(self.rom, up)[c][10],)):
                    land = {(up, x) for x in g["regions"][up].regions_in_columns(range(2 * c - 1, 2 * c + 3))}
                    if land:
                        break
                    up -= 16
                land = {(up, x) for x in g["regions"][up].regions_in_columns(range(2 * c - 1, 2 * c + 3))} \
                    if up >= 0 else set()
                for n in a:
                    rafts.setdefault(n, set()).update(land)
                for n in land:
                    rafts.setdefault(n, set()).update(a)
        while todo:
            n = todo.pop()
            for m in g["exits"].get(n, set()) | rafts.get(n, set()):
                if m not in seen:
                    seen.add(m)
                    todo.append(m)
        return seen

    def needs(self, s, kinds, held) -> bool:
        """Link can open the screen's way in one of its ways (a door, a bomb wall, ... a lake)."""
        I = _items()[0]
        for k in kinds:
            if k in ("open", "waterfall", "armos", "grave", "bomb", "stairs"):
                return True
            if k == "bracelet" and I.POWER_BRACELET in held:
                return True
            if k == "recorder" and I.RECORDER in held:
                return True
            if k == "candle":
                L = O.layout(self.rom, s)
                green = any(L[c][r] == O.SQ_TREE and O.palette_at(self.rom, s, c, r) == 2
                            for c in range(16) for r in range(11))
                if not green or I.RED_CANDLE in held or not O.candles_on(self.rom):
                    return True
        return False

    def entered(self, s, held, reached) -> bool:
        """Link reaches screen s's entrance with what he holds."""
        I = _items()[0]
        kinds = O.ways_in(self.rom, s, 1, True)
        if not kinds or not self.needs(s, kinds, held):
            return False
        g = self.graphs[I.LADDER in held]
        if set(kinds) <= {"recorder", "waterfall"}:
            return any((s, r) in reached for r in range(g["regions"][s].count))
        L = O.layout(self.rom, s)
        sq = [(c, r) for c in range(16) for r in range(11)
              if L[c][r] in (O.SQ_OPEN, O.SQ_BOMB, O.SQ_TREE, O.SQ_ROCK, O.SQ_GRAVE, O.SQ_STAIRS)]
        arm = list(self.rom[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
        if s in arm[1:7]:
            sq.append((arm[7 + arm.index(s)] >> 4, 4))
        nodes = self.near(g, s, sq) or {(s, r) for r in range(g["regions"][s].count)}
        return bool(nodes & reached)


# ---- the check --------------------------------------------------------------------------------------------------------
def check(world, rom, ow: Overworld, spot_list) -> list:
    """The spots Link can't reach (empty: the deal is good)."""
    from zora.generate.dungeon_walk import walk_level, is_family_blocked, LOGIC_WALK
    from zora.model.enums import Enemy, RoomType
    I, majors, base = _items()
    held = set(base)
    got = set()
    triforces = set()
    lv_of = {}                                       # level -> its entrance screens
    for s in range(128):
        d = rom[O.B + s] >> 2
        if 1 <= d <= 9 and O.ways_in(rom, s, 1, True):
            lv_of.setdefault(d, []).append(s)
    zelda = False
    full = _full(world, ow)                          # (what the walk reaches with every item: a spot it never
    while True:                                      #  reaches counts as its level's, once Link is in)
        reached = ow.reach(held)
        new = False
        open_levels = {n for n, ss in lv_of.items() if any(ow.entered(s, held, reached) for s in ss)}
        if len(triforces) < 8:
            open_levels.discard(9)
        walks = {}
        for lv in world.levels:
            n = lv.level_num
            if n not in open_levels:
                continue
            wk = walk_level(lv, frozenset(int(x) for x in held), is_last_boss_open=False, uses_families=True,
                            walk_rules=LOGIC_WALK)
            walks[n] = wk
            for c in wk.reached:
                if c in lv.room_nums:
                    room = lv.block.room(c)
                    if room.item_info.item == I.TRIFORCE and n <= 8:
                        triforces.add(n)
                    if room.enemy == Enemy.THE_BEAST and not is_family_blocked(room, frozenset(int(x) for x in held)):
                        zelda = True
            if n <= 8 and not full[n]["tri"]:
                triforces.add(n)
            if n == 9 and not full[n]["ganon"]:
                zelda = True
        hc = 3 + sum(1 for sp in got if get(world, rom, sp) == I.HEART_CONTAINER and sp[0] not in ("room", "cellar"))
        for n, wk in walks.items():                  # (the hearts Link has: 3, the heart containers reached)
            lv = world.levels[n - 1]
            hc += sum(1 for c in wk.reached if c in lv.room_nums and lv.block.room(c).item_info.item == I.HEART_CONTAINER)
            hc += sum(1 for st in lv.block.staircases if st.room_num in wk.cellars and st.item == I.HEART_CONTAINER)
        if len(triforces) == 8 and 9 not in walks and any(ow.entered(s, held, reached) for s in lv_of.get(9, ())):
            new = True                               # (Level 9 opens: walk again)
        for sp in spot_list:
            if sp in got:
                continue
            kind, w = sp
            ok = False
            if kind in ("room", "cellar"):
                wk = walks.get(w[0])
                if wk is not None:
                    lv = world.levels[w[0] - 1]
                    if w[1] not in full[w[0]]["cells"]:
                        ok = True
                    elif kind == "cellar":
                        ok = w[1] in wk.cellars
                    else:
                        ok = w[1] in wk.reached and not is_family_blocked(lv.block.room(w[1]),
                                                                          frozenset(int(x) for x in held))
            elif kind == "coast":
                ok = I.LADDER in held and any(n[0] == COAST_SCREEN for n in reached)
            elif kind == "armos":
                arm = list(rom[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
                s = arm[0]
                g = ow.graphs[I.LADDER in held]
                ok = bool(ow.near(g, s, [(arm[7] >> 4, 4)]) & reached) or \
                    not ow.near(g, s, [(arm[7] >> 4, 4)]) and any(n[0] == s for n in reached)
            elif kind == "wsword":
                ws = [s for s in range(128) if rom[O.B + s] >> 2 == WS_CAVE and O.ways_in(rom, s, 1, True)]
                ok = hc >= (rom[WS_HEARTS] >> 4) + 1 and any(ow.entered(s, held, reached) for s in ws)
            if ok:
                got.add(sp)
                held.add(get(world, rom, sp))
                new = True
        if not new:
            break
    left = [sp for sp in spot_list if sp not in got]
    if not left and not zelda:
        left = [sp for sp in spot_list if get(world, rom, sp) in (I.BOW, I.SILVER_ARROWS)] or spot_list[:1]
    return left


def _full(world, ow) -> dict:
    """Per level, what ZORA's walk reaches holding every item: {"cells": rooms and cellars, "tri": its triforce's
    room reached, "ganon": Ganon's room reached}. (Cached on the overworld object.)"""
    if getattr(ow, "full", None) is not None:
        return ow.full
    from zora.generate.dungeon_walk import walk_level, LOGIC_WALK
    from zora.model.enums import Enemy, RoomType
    I, majors, base = _items()
    held = frozenset(int(x) for x in set(majors) | set(base))
    out = {}
    for lv in world.levels:
        wk = walk_level(lv, held, is_last_boss_open=False, uses_families=True, walk_rules=LOGIC_WALK)
        cells = set(wk.reached) | set(wk.cellars)
        rooms = [lv.block.room(c) for c in cells if c in lv.room_nums]
        out[lv.level_num] = {"cells": cells, "tri": any(r.item_info.item == I.TRIFORCE for r in rooms),
                             "ganon": any(r.enemy == Enemy.THE_BEAST for r in rooms)}
    ow.full = out
    return out


def shuffle(world, rom: bytearray, mode: str, rng) -> dict:
    """Deal the majors (see the module's docstring) over the world's levels (written after) and the Armos's and
    the coast's code. Returns {spot: item} as dealt."""
    assert mode in MODES, mode
    if mode == "off":
        return {}
    I, majors, _ = _items()
    R.expect(rom, R.off(4, ARMOS_HOOK), ARMOS_BYTES, "the Armos's item")
    R.expect(rom, R.off(5, COAST_HOOK), COAST_BYTES, "the coast's item")
    spot_list, hearts, cellars = spots(world, rom)
    if mode == "full":
        spot_list += [("room", (n, c)) for n in sorted(hearts) for c in hearts[n]]
    pool = [get(world, rom, sp) for sp in spot_list]
    ow = Overworld(bytes(rom))
    for deal in range(DEALS):
        items = list(pool)
        rng.shuffle(items)
        for sp, it in zip(spot_list, items):
            put(world, rom, sp, it)
        live = list(spot_list)
        if mode == "intra":                         # (each level's heart, 50/50, with one of its cellars'; the
            for n in sorted(hearts):                #  heart's room holds the cellar's item now: it's checked)
                if rng.random() < 0.5 and cellars.get(n):
                    h = ("room", (n, hearts[n][0]))
                    c = ("cellar", (n, rng.choice(cellars[n])))
                    a, b = get(world, rom, h), get(world, rom, c)
                    put(world, rom, h, b)
                    put(world, rom, c, a)
                    live = [h if sp == c else sp for sp in live]
        for _ in range(FIX_TRIES):
            left = check(world, rom, ow, live)
            if not left:
                return {sp: get(world, rom, sp) for sp in live}
            a = rng.choice(left)
            b = rng.choice([sp for sp in live if sp != a])
            x, y = get(world, rom, a), get(world, rom, b)
            put(world, rom, a, y)
            put(world, rom, b, x)
    raise RuntimeError("major item shuffle: no deal passed the logic check")
