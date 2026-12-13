"""(Owner 2026-12-08) The spoiler log: a text file with the seed's start screen, every entrance and what is there, the
secret amounts, the item deck and the relics (owner: no tables). gambit.build makes it (SPOILER) from the finished ROM and the seed's own draws; the page offers it when Spoiler Log is on."""
from . import overworld as O

DEST = {0x10: "Wood sword cave", 0x11: "Take any", 0x12: "White sword cave", 0x13: "Magical sword cave",
        0x14: "Any road", 0x15: "Hint cave", 0x16: "Money-making game", 0x17: "Door repair", 0x18: "Letter cave",
        0x19: "Hint cave", 0x1A: "Potion shop", 0x1B: "Hint cave", 0x1C: "Hint cave", 0x1D: "Shop A",
        0x1E: "Shop B", 0x1F: "Shop C", 0x20: "Shop D", 0x21: "Secret (medium)", 0x22: "Secret (large)",
        0x23: "Secret (small)", 0x0A: "Shrine A", 0x0B: "Shrine B", 0x0C: "Shrine C", 0x0D: "Shrine D"}
SECRET_CAVES = ((0x23, 0x13, "Small"), (0x21, 0x11, "Medium"), (0x22, 0x12, "Large"))   # (destination, cave, name)
VANILLA_SECRETS = {0x13: 10, 0x11: 30, 0x12: 100}
FILLER = ("Blue potion", "Bomb pack", "Key", "5 rupees")
CARDS = {"sword": "Sword upgrade", "candle": "Candle upgrade", "ring": "Ring upgrade", "arrows": "Arrow upgrade",
         "boomerang": "Boomerang upgrade", "bracelet": "Power bracelet", "shield": "Magic shield", "book": "Book"}


SKIP = {"NOTHING", "OVERWORLD_NO_ITEM"}
ORDER = ("Wood sword", "White sword", "Magical sword", "Boomerang", "Magical boomerang", "Bow", "Arrows",
         "Silver arrows", "Blue candle", "Red candle", "Recorder", "Bait", "Letter", "Wand", "Book", "Raft", "Ladder",
         "Power bracelet", "Magic key", "Blue ring", "Red ring", "Magic shield", "Blue potion", "Red potion",
         "Heart container")
MINOR = ("Triforce piece", "Triforce of power", "Map", "Compass", "Key", "Bombs", "5 rupees")


def _item_name(it) -> str:
    n = getattr(it, "name", None) or f"item ${int(it):02X}"
    return {"FIVE_RUPEES": "5 rupees", "MAP": "Map", "COMPASS": "Compass", "KEY": "Key", "MAGICAL_KEY": "Magic key",
            "WOOD_BOOMERANG": "Boomerang", "MAGICAL_BOOMERANG": "Magical boomerang", "TRIFORCE": "Triforce piece",
            "MAGICAL_SHIELD": "Magic shield", "WOOD_ARROWS": "Arrows"}.get(n, _title(n.lower().replace("_", " ")))


def _items(rom: bytes) -> list:
    """Gambitomize off: every level's items (its rooms' and cellars', not MINOR's), the coast's, the Armos's and the
    white sword cave's, from the finished game."""
    from collections import Counter
    from zora.model.enums import Item, RoomType
    from . import dungeons as D, majors as MJ, rom as R
    w = getattr(D, "LAST", None)        # (the build's own levels, as written; else the finished game's)
    try:
        w = w if w is not None and getattr(w, "levels", None) else D.parse(bytes(rom))
    except Exception:                   # (never the build's undoing: the log says so)
        return ["ITEMS (where they are)", "  (not available for this seed)", ""]
    out = ["ITEMS (where they are)"]
    for lv in sorted(w.levels, key=lambda v: v.level_num):
        found = []
        for c in sorted(lv.room_nums):
            it = lv.block.room(c).item_info.item
            if it.name not in SKIP:
                found.append(_item_name(it))
        for st in lv.block.staircases:
            if st.room_type == RoomType.ITEM_STAIRCASE and st.return_dest in lv.room_nums and st.item.name not in SKIP:
                found.append(_item_name(st.item))
        n = Counter(k for k in found if k not in MINOR)   # (owner 2026-12-09: the items only - no triforce, map,
        rank = lambda k: (ORDER.index(k) if k in ORDER else len(ORDER), k)   # (owner 2026-12-09: one fixed order -
        out.append(f"  Level {lv.level_num}: " + (", ".join(f"{k} x{v}" if v > 1 else k        #  nothing told by it)
                                                            for k, v in sorted(n.items(), key=lambda kv: rank(kv[0])))
                                                  or "nothing"))                                  #  compass, keys, bombs, rupees)
    for name, bank, at in (("Coast", 5, MJ.COAST_HOOK), ("Armos", 4, MJ.ARMOS_HOOK)):
        out.append(f"  {name}: {_item_name(Item(rom[R.off(bank, at) + 1]))}")
    out.append(f"  White sword cave: {_item_name(Item(rom[MJ.WS_ITEM] & 0x3F))}")
    return out + [""]


MAP_LEGEND = ("  * a room; - and | the way between two rooms (any door: its kind not shown); the same letter: the two ends",
              "  of one staircase (an item cellar: the room with its stairs, and where the cellar lies on the grid);",
              "  v ^ < > off a room: the way in.")


def _maps(rom: bytes) -> list:
    """(owner 2026-12-13: Spoiler Log "with maps", in the style of the owner's example log) each level on its block's
    whole 16 x 8 grid: * a room, - and | a way between neighbors (any door - open, key, bomb, shutter, walk-through -
    open from either side; its kind not told), the way in (an arrow off the entrance room) and the staircases by
    letter: a transport staircase's two rooms the same letter; an item cellar's room and the cellar's own grid spot."""
    from zora.model.enums import RoomType, Direction, WallType
    from . import dungeons as D
    w = getattr(D, "LAST", None)        # (the build's own levels, as written: the finished game won't parse back)
    if w is None or not getattr(w, "levels", None):
        return ["LEVEL MAPS", "  (not available for this seed)", ""]
    out = ["LEVEL MAPS"] + list(MAP_LEGEND)
    for lv in sorted(w.levels, key=lambda v: v.level_num):
        rooms = set(lv.room_nums)
        tags = {}
        letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        for n in sorted(lv.staircase_nums):
            st = lv.block.staircase(n)
            if st.room_type == RoomType.TRANSPORT_STAIRCASE:
                ends = [r for r in (st.left_exit, st.right_exit) if r in rooms]
                if ends:
                    k = next(letters)
                    for r in ends:
                        tags[r] = k
            elif st.room_type == RoomType.ITEM_STAIRCASE and st.return_dest in rooms:
                k = next(letters)
                tags[st.return_dest] = k
                if n not in rooms:
                    tags[n] = k         # (the cellar's own spot)
        open_ = lambda n, d: n in rooms and lv.block.room(n).walls[d] != WallType.SOLID_WALL
        grid = [[" "] * 34 for _ in range(17)]      # (a margin row and column: the way in off the edge)
        for n in rooms | set(tags):
            r, c = n >> 4, n & 15
            y, x = 2 * r + 1, 2 * c + 1
            grid[y][x] = tags.get(n, "*")
            if n not in rooms:
                continue
            if c < 15 and n + 1 in rooms and (open_(n, Direction.EAST) or open_(n + 1, Direction.WEST)):
                grid[y][x + 1] = "-"
            if r < 7 and n + 16 in rooms and (open_(n, Direction.SOUTH) or open_(n + 16, Direction.NORTH)):
                grid[y + 1][x] = "|"
        e, side = lv.entrance_room, lv.entrance_direction
        y, x = 2 * (e >> 4) + 1, 2 * (e & 15) + 1
        dy, dx, ch = {Direction.SOUTH: (1, 0, "v"), Direction.NORTH: (-1, 0, "^"), Direction.WEST: (0, -1, "<"),
                      Direction.EAST: (0, 1, ">")}.get(side, (1, 0, "v"))
        grid[y + dy][x + dx] = ch
        lines = ["".join(row).rstrip() for row in grid]
        if not lines[0]:
            lines = lines[1:]
        while lines and not lines[-1]:
            lines.pop()
        out += ["", f"LEVEL {lv.level_num} MAP"] + lines
    return out + [""]

def _title(t: str) -> str:
    return t[:1].upper() + t[1:]


def make(rom: bytes, seed, quest: int, opts: dict, special: dict) -> str:
    """opts: the seed's options (as drawn); special: {screen: name} the caves gambit.build put on potion shops (the
    relic shops, the book old man, the smuggler's hint)."""
    from . import offers as OF, deck as DK, relics as RL
    out = [f"GAMBITOMIZER SPOILER LOG", f"Seed {seed}", ""]
    out += [f"  {k}: {v}" for k, v in opts.items() if not k.startswith("_")] + [""]
    gz, rel = opts.get("gambitomize"), opts.get("relics")
    draw = opts.get("_seed", seed)      # (the seed with its flagset: every draw's - the one shown only titles it)
    st = rom[O.START_SCREEN]
    out += ["START SCREEN", f"  {O.name(st)}", ""]
    out += ["ENTRANCES (screen: what is there - the way in)"]
    for s in range(128):
        w = O.ways_in(rom, s, quest, True)
        if not w:
            continue
        d = rom[O.B + s] >> 2
        what = special.get(s) or (f"Level {d}" if 1 <= d <= 9 else DEST.get(d, f"cave ${d:02X}"))
        out.append(f"  {O.name(s):4} {what} - {', '.join(w)}")
    out.append("")
    amounts = OF.secrets(draw) if gz else VANILLA_SECRETS
    out += ["SECRET AMOUNTS"] + [f"  {n}: {amounts[c]} rupees" for _, c, n in SECRET_CAVES] + [""]
    if gz:
        d = DK.make(draw, opts.get("_hearts", 0), rel)
        names = []
        for k in d["deck"]:
            if k < len(DK.KINDS):
                names.append(CARDS.get(DK.KINDS[k], _title(DK.KINDS[k])))
            elif k == DK.BU_KIND:
                names.append("Bomb upgrade")
            elif k == DK.RL_KIND:
                names.append("Relic")
            elif k == DK.HC_KIND:
                names.append("Heart container")
            else:
                names.append(FILLER[k - DK.FILL_KIND])
        out += ["ITEM DECK (in the order it deals)"] + [f"  {i + 1:2}. {n}" for i, n in enumerate(names)] + [""]
    if gz and opts.get("item shop decks"):   # (owner 2026-12-12: Item Shop Decks)
        out.append("SHOP DECKS (in the order they deal: a visit offers the first three Link can still get)")
        for k, d in enumerate(OF.shop_decks(draw)):
            out.append(f"  Shop {'ABCD'[k]}: " + ", ".join(_title(n) for n in d))
        out.append("")
    if not gz:                          # (owner 2026-12-09: Gambitomize off - no deck: where the items are;
        items = _items(rom)             #  Leveling on: the containers left are blue potions, gambit.leveling)
        if opts.get("leveling") == "on":
            items = [l.replace("Heart container", "Blue potion") for l in items]
        out += items
    if opts.get("_maps"):                # (owner 2026-12-13: Spoiler Log "with maps")
        out += _maps(rom)
    if rel and any(RL.SEED):
        out.append("RELICS (tier: name - price)")
        for i, n in enumerate(RL.SEED):
            if n:
                out.append(f"  Tier {i // RL.PER_TIER + 1}: {RL.NAMES.get(n, _title(n))} - {RL.SEED_PRICES[i]} rupees")
        out.append("")
    return "\n".join(out) + "\n"
