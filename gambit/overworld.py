"""The overworld's screens as the game stores them, the two vanilla quests, and the Gambit overworld's base.

LevelBlockOW (bank 6 $8400) holds six 128-byte tables, one byte a screen (A1 = $00 ... H16 = $7F):
  A  bits 0-1 outer palette, 2 sea sound, 3 Zora, 4-7 the column Link leaves a cave at
  B  bits 0-1 inner palette, 2-7 the entrance's destination (0 none, 1-9 a level, $10-$23 a cave)
  C  monsters (bits 0-5 the list, 6-7 the count)
  D  bits 0-6 the screen's layout, 7 the monster list's bit 6
  F  bits 0-2 the row Link leaves a cave at, 3 monsters from the edges, 4-5 shortcut / stairs position,
     6-7 the quest its secret belongs to (0 both, 1 first only, 2 second only)
The second quest is the first plus a few writes the game makes when it loads the overworld (bank 6 $812D): eight
bytes (seven destinations and A12's monsters) and D13's, A12's and H5's layouts and exits. The recorder's secret
screens are a list in bank 7 ($EF66): its first (E3's lake) works in the first quest, the other ten in the second.

The Gambit overworld's base (owner 2026-12-01), played from a first-quest file:
  - the second quest's overworld, except H5 and A12, which stay as the first quest's;
  - a screen with a first-quest entrance and no second-quest one keeps its first-quest entrance;
  - so every screen's secret is on whatever the file's quest, and all eleven recorder screens work.
Dungeons are not touched."""
from . import rom as R

LEVEL_BLOCK = R.off(6, 0x8400)          # (file $18410)
A, B, C, D, E, F = (LEVEL_BLOCK + 0x80 * i for i in range(6))
Q2_LIST = R.off(6, 0x815F)              # eight offsets from table B, then their eight values
Q2_OFFSETS = (0x0E, 0x0F, 0x22, 0x34, 0x3C, 0x45, 0x74, 0x8B)
Q2_VALUES = (0x7B, 0x83, 0x84, 0x0F, 0x0B, 0x12, 0x7A, 0x2F)
# the second quest's other writes (bank 6 $813B, immediates): (table, screen, value)
Q2_WRITES = ((D, 11, 0x7B), (D, 60, 0x7B), (D, 116, 0x5A), (A, 60, 0x72), (A, 116, 0x72), (F, 60, 0x01),
             (F, 116, 0x00))
RECORDER_LIST = R.off(7, 0xEF66)        # eleven screens; index 0 first quest only, the rest second only
RECORDER_SCREENS = (0x42, 0x06, 0x29, 0x2B, 0x30, 0x3A, 0x3C, 0x58, 0x60, 0x6E, 0x72)
ARMOS_SCREENS = R.off(4, 0x8CB2)        # seven screens (the first hides the item), then their seven Xs
LAYOUTS = R.off(5, 0x9418)              # 121 screen layouts, then 3 cave layouts: 16 column codes each
COLUMN_DIRECTORY = 0x19D0F + R.HEADER   # 16 heap pointers (bank 5)
A12, H5, E3, D13 = 0x0B, 0x74, 0x42, 0x3C
FIRST_QUEST_SCREENS = (H5, A12, D13)    # the Gambit base keeps these screens as the first quest has them (owner;
                                        # D13 2026-12-02: its open door, not the second quest's recorder lake)
NO_SECRET = (E3,)                       # (owner 2026-12-02) the second quest's lake, no entrance (the first's
                                        # recorder lake and its Level 7 door are gone)
# squares (indexes into the game's square table) that are a way in
SQ_OPEN, SQ_ROCK, SQ_BOMB, SQ_TREE, SQ_GRAVE, SQ_ARMOS = 0x0C, 0x26, 0x27, 0x28, 0x29, 0x2C
SQ_STAIRS = 0x12                        # (owner 2026-12-08) stairs always in sight (the East Island's; no vanilla
                                        # screen has them: a secret's stairs show only once found)
WATER_SQUARES = (0x05, 0x06, 0x07, 0x08, 0x09)
GROUND = 0x0E                           # (plain ground)
WATERFALL = 0x1A                        # B11: the way in is through the waterfall


def name(s: int) -> str:
    return "ABCDEFGH"[s // 16] + str(s % 16 + 1)


def screen(n: str) -> int:
    return "ABCDEFGH".index(n[0]) * 16 + int(n[1:]) - 1


def check(rom: bytes) -> None:
    """The tables and code this module reads or changes are the vanilla game's."""
    R.expect(rom, Q2_LIST, bytes(Q2_OFFSETS + Q2_VALUES), "the second quest's eight writes")
    R.expect(rom, RECORDER_LIST, bytes(RECORDER_SCREENS), "the recorder's screens")
    R.expect(rom, R.off(7, 0xEF98), bytes.fromhex("c000d00568d01bf00368f016"), "the recorder's quest check")
    R.expect(rom, R.off(6, 0x813B), bytes.fromhex("a97b8d096aa97b8d3a6aa95a8d726a"), "the second quest's layouts")


def second_quest_option(rom: bytearray) -> bytearray:
    """(2026-12-02) The second quest's overworld for a first-quest save file: its tables, every second-quest-only
    secret on (quest bits 0), the first-quest-only entrances gone, and the recorder's list its own (not E3)."""
    from . import space
    out = second_quest(rom)
    space.reset(out)
    from .enemies2 import keep_wbeam
    keep_wbeam(out)                     # (owner 2026-12-10: the wand trampoline's WRAM room, before the recorder's stub)
    for s in range(128):
        q = out[F + s] >> 6
        if q == 1:
            out[B + s] &= 0x03
        out[F + s] &= 0x3F
    recorder(out, tuple(x for x in RECORDER_SCREENS if x != E3))
    return out


def second_quest(rom: bytes) -> bytearray:
    """The tables as the game has them in the second quest (the recorder list is not a table write)."""
    out = bytearray(rom)
    for o, v in zip(Q2_OFFSETS, Q2_VALUES):
        out[B + o] = v
    for t, s, v in Q2_WRITES:
        out[t + s] = v
    return out


def column(rom: bytes, code: int) -> list:
    """A column code's eleven squares (top to bottom)."""
    d = rom[COLUMN_DIRECTORY + 2 * (code >> 4)] | rom[COLUMN_DIRECTORY + 2 * (code >> 4) + 1] << 8
    p = R.off(5, d) - 1
    for _ in range((code & 15) + 1):
        p += 1
        while not rom[p] & 0x80:
            p += 1
    out, again = [], False
    while len(out) < 11:
        out.append(rom[p] & 0x3F)
        if rom[p] & 0x40:
            again = not again
            if again:
                continue
        p += 1
    return out


def layout(rom: bytes, s: int) -> list:
    """Screen s as 16 columns of 11 squares."""
    n = rom[D + s] & 0x7F
    return [column(rom, c) for c in rom[LAYOUTS + 16 * n:LAYOUTS + 16 * n + 16]]


def push_screens(rom: bytes, quest: int) -> set:
    """(owner 2026-12-03) The screens with a rock or a gravestone to push (in their layout, a way in or not): the
    screen's draw keeps its type for the pushed block (object slot 11, $035A: $62 a rock, $65 / $66 a gravestone),
    and the fixed bank's $EA9A then sends sprite palette 3 the block's colors (a palette-3 enemy's would change;
    gambit.mix, gambit.enemies)."""
    return {n for n in range(128) if {x for col in layout(rom, n) for x in col} & {SQ_ROCK, SQ_GRAVE}}


def ways_in(rom: bytes, s: int, quest: int, recorder_all: bool = False) -> list:
    """How the screen's entrance is reached in a quest (1 or 2): any of open, waterfall, bomb, candle, bracelet
    (a rock to push), grave (a gravestone to push), armos, recorder. Empty: no entrance."""
    q = rom[F + s] >> 6
    if not rom[B + s] >> 2 or q not in (0, quest):
        return []
    sq = {x for col in layout(rom, s) for x in col}
    out = [k for k, v in (("open", SQ_OPEN), ("bomb", SQ_BOMB), ("candle", SQ_TREE), ("bracelet", SQ_ROCK),
                          ("grave", SQ_GRAVE), ("stairs", SQ_STAIRS)) if v in sq]
    if s == WATERFALL:
        out.append("waterfall")
    arm = list(rom[ARMOS_SCREENS:ARMOS_SCREENS + 14])
    if s in arm[1:7] and SQ_ARMOS in layout(rom, s)[arm[7 + arm.index(s)] >> 4]:
        out.append("armos")
    if recorder_all:
        n = rom[R.off(7, 0xEF87)] + 1
        rec = rom[R.off(7, 0xEF92):R.off(7, 0xEF92) + n] if rom[R.off(7, 0xEF84)] == 0xA5 else RECORDER_SCREENS
    if (s in rec if recorder_all else s in RECORDER_SCREENS and (s == E3) == (quest == 1)):
        out.append("recorder")
    return out


GAMBIT, Q1, Q2 = "gambit", "1q", "2q"


def flags(van: bytes) -> dict:
    """(Owner 2026-12-02) Each screen's entrance, flagged by where it comes from: "1q" (the screen has an entrance
    and secret in the first quest), "2q" (in the second), "gambit" (the Gambit overworld's: the ones we designed,
    which are neither 1q nor 2q, and the OPEN and BRACELET screens, which are 1q/2q too). Screen -> frozenset; none: empty."""
    q2 = second_quest(van)
    out = {}
    for s in range(128):
        f = set()
        if ways_in(van, s, 1):
            f.add(Q1)
        if ways_in(q2, s, 2):
            f.add(Q2)
        if name(s) in DESIGNED:
            assert not f, (name(s), "designed on a screen with a quest's entrance")
            if name(s) not in GAMBIT_SWAP:
                f.add(GAMBIT)
        if name(s) in OPEN or name(s) in BRACELET or name(s) in RECORDER or name(s) in BOMB or \
                name(s) in REWORKED or name(s) in GAMBIT_SWAP.values() and name(s) not in GAMBIT_DROPPED:  # (the open and bracelet screens: Gambit's too)
            f.add(GAMBIT)
        out[s] = frozenset(f)
    return out


PLAIN = {SQ_BOMB: 0x1B, SQ_TREE: 0x19, SQ_ROCK: 0x13, SQ_GRAVE: 0x14}     # a secret's square -> its plain look


def palette_at(rom, s: int, col: int, row: int) -> int:
    """A square's palette: the border's (2 squares wide: table A bits 0-1) or the inside's (table B's)."""
    ring = col < 2 or col > 13 or row < 2 or row > 8
    return rom[(A if ring else B) + s] & 3


def marks(rom, quest: int = 0) -> list:
    """The secrets to mark: (screen, column, row, icon, the square's plain look); a grave that pushes needs no item. quest 0: the Gambit
    overworld; 1 / 2: a quest's. A green bush needs the red candle (the candle rule, when it is in)."""
    out = []
    rule = candles_on(rom)
    for s in range(128):
        w = ways_in(rom, s, quest or 1, recorder_all=not quest)
        if not w:
            continue
        L = layout(rom, s)
        for k, sq, icon in (("bomb", SQ_BOMB, "bomb"), ("candle", SQ_TREE, None), ("bracelet", SQ_ROCK, "bracelet"),
                            ("grave", SQ_GRAVE, "grave")):   # (owner 2026-12-04: the grave that pushes, no item)
            if k in w:
                for c in range(16):
                    for r in range(11):
                        if L[c][r] == sq:
                            ic = icon or ("red candle" if palette_at(rom, s, c, r) == 2 and rule else "blue candle")
                            out.append((s, c, r, ic, PLAIN[sq]))
        if "recorder" in w:
            out.append((s, 6, 5, "recorder", L[6][5]))
    return out


def candles_on(rom: bytes) -> bool:
    """The candle rule is in (Blue/Red Candle Changes: brown_and_candles)."""
    return rom[R.off(4, BURN_CALL) + 1:R.off(4, BURN_CALL) + 3] != b"\x3F\x8F"


def brown_and_candles(rom: bytearray, on: bool = True) -> None:
    """(Owner 2026-12-02: every overworld, the quests' too) the brown screens (INNER_PALETTE, BORDER_PALETTE) and
    the candle rule (the blue burns only brown and white bushes). (Owner 2026-12-03) Blue/Red Candle Changes off
    (on: False): neither, the candles and the colors as vanilla."""
    if not on:
        return
    for n, p in INNER_PALETTE.items():
        rom[B + screen(n)] = rom[B + screen(n)] & 0xFC | p
    for n, p in BORDER_PALETTE.items():
        rom[A + screen(n)] = rom[A + screen(n)] & 0xFC | p
    candle_rule(rom)


def gambit_plan(van: bytes) -> dict:
    """The Gambit overworld's plan (see build_overworld): its 75 screens, as the owner placed everything."""
    fl = flags(van)
    drawn = {name(s) for s in range(128) if GAMBIT in fl[s]}
    dest = {n: level for level, n in DUNGEONS.items()}
    for d, ns in CAVES.items():
        for n in ns:
            dest[GAMBIT_SWAP.get(n, n)] = d
    return {"first_quest": set(FIRST_QUEST_SCREENS) | {screen(n) for n in GAMBIT_FIRST},
            "designed": {n: d for n, d in DESIGNED.items() if n not in GAMBIT_SWAP}, "reworked": dict(REWORKED),
            "drawn": drawn, "dest": dest, "no_zora": list(NO_ZORA), "variants": dict(GAMBIT_VARIANTS),
            "recorder": [s for s in RECORDER_SCREENS if s != D13 and name(s) in drawn and name(s) not in
                         GAMBIT_VARIANTS] +
                        [screen(n) for n, d in DESIGNED.items() if d[0] == "recorder" and n not in GAMBIT_SWAP]}


ANY_ROADS = "B14 C4 E10 H10".split()
WATERFALL_SCREEN = "B11"
CHAOS_SCREENS = 75


def chaos_plan(van: bytes, rng, shuffle: str = "all", srng=None, extra: int = 0) -> dict:
    """(Owner 2026-12-02) Chaos: 75 screens. A12 a coin flip (the first quest's open door, or the second's fairy
    fountain: no entrance); the four Any roads, the waterfall and every screen open in any overworld (an Armos's
    stairs too); then the other screens with an entrance in any overworld, shuffled, drawn to 75. D13 a coin flip
    between its versions (the first quest's open door / the second's recorder lake); G8: Gambit's boulder, always. H5 a coin flip
    too (owner 2026-12-03: the first quest's open cave / the second's candle bush). C3 a coin flip (owner
    2026-12-03): its own screen (the open door and the Armos), or the second quest's D13 lake with the graveyard's
    colors and a recorder secret as D13's (C3_LAKE). Never more recorder screens than the recorder's list holds
    (RECORDER_MAX): a recorder screen past it is not drawn. The Gambit caves' counts dealt at random over them, but
    the wood sword at H8."""
    q2 = second_quest(van)
    ways = {s: set(ways_in(van, s, 1)) | set(ways_in(q2, s, 2)) for s in range(128)}
    fixed = set(ANY_ROADS) | {WATERFALL_SCREEN}
    fixed |= {name(s) for s in range(128) if ways[s] & {"open", "armos", "waterfall"}}
    fixed.discard("A12")
    first = set()
    if rng.random() < 0.5:
        fixed.add("A12")
        first.add(A12)
    d13_first = rng.random() < 0.5
    if d13_first:
        first.add(D13)
    if rng.random() < 0.5:                         # (owner 2026-12-03) H5: either quest's
        first.add(H5)
    variants = {"C3": "lake"} if rng.random() < 0.5 else {}     # (owner 2026-12-03) C3: its own, or the lake
    # (owner 2026-12-08) the East Island (Legend of Link's): C16, C15 and D15 come as one card - dealt one of them
    # (C16, the magic sword cave's open door, always is), a coin flip: the island's path (C16's west wall open, land
    # through C15 and down into D15's lake) to stairs, D15's way in; C15 no secret; Link back out on D15's shore
    island = any(n in fixed for n in ISLAND) and rng.random() < 0.5
    if island:
        fixed.add("D15")
        variants["D15"] = "island"
    # (owner 2026-12-08) the raft isle: D8, E8, D9 as one card - dealt one (D8's door always is), a coin flip: D8 shut
    # in (its east wall closed, no bridge, D9's bridge gone too), reached by raft from a dock on E8's shore (column 6:
    # the game's raft); E8 and D9 each a coin flip, with their bush's secret or none
    # (owner 2026-12-08) C10 a coin flip: the second quest's recorder screen, or open - level 6's mouth (C3's) in the
    # desert, brown trees for its Armos; open, so always dealt (and the wood sword's, a start, may be there)
    if rng.random() < 0.5:
        variants["C10"] = "mouth"
        fixed.add("C10")
    if rng.random() < 0.5:                          # (owner 2026-12-08) A5: its cave, or Gambit's (C16's opening)
        variants["A5"] = "a5door"
    raft_out = set()
    if any(n in fixed for n in RAFT_ISLE) and rng.random() < 0.5:
        variants["D8"] = "raft"
        for n in RAFT_ISLE[1:]:
            # (2026-12-12, bug: E8's bush never burnt) E8's raft takes the object slot its bush's secret needs
            # (slot 11): with the raft, E8 has no secret
            if rng.random() < 0.5 and n != "E8":
                fixed.add(n)
            else:
                raft_out.add(n)
    # (owner 2026-12-08) Overworld Shuffle: Vanilla - the levels where a map (Gambit, 1st or 2nd quest, one picked)
    # has them; Dungeons Only - the 9 levels on 9 of the three maps' level screens (any level on any of them);
    # each screen as the map it comes from has it. (Open 1-8: below, once the screens are drawn.)
    targets = {}
    if shuffle in ("vanilla", "dungeons"):
        spots = level_spots(van)
        if shuffle == "vanilla":                    # (owner 2026-12-08) each level rolls its map (1Q, 2Q or
            maps = ("1q", "2q", "gambit")           #  Gambit): first the levels whose three screens no other level
            used = {}                               #  has on any map, then the one with the fewest left, and so on
            for k in range(1, 10):
                for m in maps:
                    used.setdefault(spots[m][k], set()).add(k)
            alone = [k for k in range(1, 10) if all(used[spots[m][k]] == {k} for m in maps)]
            for _ in range(100):
                targets, src = {}, {}
                for k in alone:
                    m = srng.choice(maps)
                    targets[k], src[spots[m][k]] = spots[m][k], m
                left = [k for k in range(1, 10) if k not in alone]
                while left:
                    free = {k: [m for m in maps if spots[m][k] not in targets.values()] for k in left}
                    k = min(left, key=lambda k: (len(set(spots[m][k] for m in free[k])), k))
                    if not free[k]:
                        break
                    m = srng.choice(free[k])
                    targets[k], src[spots[m][k]] = spots[m][k], m
                    left.remove(k)
                if not left:
                    break
            assert len(targets) == 9 and len(set(targets.values())) == 9, targets
        else:
            low = {}                                # (owner 2026-12-08: Level 9 shuffled with the rest)
            for m, lv in sorted(spots.items()):
                for k, n in lv.items():
                    low.setdefault(n, []).append(m)
            names = srng.sample(sorted(low, key=screen), 9)
            targets = {k + 1: n for k, n in enumerate(names)}
            src = {n: srng.choice(low[n]) for n in targets.values()}
        for n, m in sorted(src.items()):
            if n == "A12":
                first.add(A12)
            elif n == "D13":
                d13_first = m != "2q"
                (first.add if d13_first else first.discard)(D13)
            elif n == "H5":
                (first.add if m != "2q" else first.discard)(H5)
            elif n == "C10":
                variants["C10"] = "mouth"
            elif n == "A5":
                if m == "gambit":
                    variants["A5"] = "a5door"
                else:
                    variants.pop("A5", None)
            elif n == "C3" and variants.get("C3") == "lake":
                del variants["C3"]
            elif n == "E8" and variants.get("D8") == "raft":
                del variants["D8"]                  # (a level's way in on E8: no raft there, above)
            fixed.add(n)
            raft_out.discard(n)
    pool = sorted(({name(s) for s in range(128) if ways[s]} | set(DESIGNED) | set(REWORKED)) - fixed - {"A12"}
                  - ({"C15"} if island else set()) - raft_out, key=screen)
    rng.shuffle(pool)

    def is_rec(n):                                  # (a recorder secret: the list's room is RECORDER_MAX)
        s = screen(n)
        return (s in RECORDER_SCREENS and (s != D13 or not d13_first) and variants.get(n) != "mouth") or \
            (n in DESIGNED and DESIGNED[n][0] == "recorder" and not (island and n == "D15")) or \
            variants.get(n) == "lake"
    nrec = sum(map(is_rec, fixed))
    assert nrec <= RECORDER_MAX
    drawn = set(fixed)
    for n in pool:
        if len(drawn) == CHAOS_SCREENS + extra:     # (owner 2026-12-11: the rare seed's 3 more, gambit.rare)
            break
        if is_rec(n):
            if nrec == RECORDER_MAX:
                continue
            nrec += 1
        drawn.add(n)
    reworked = {n: d for n, d in REWORKED.items() if n in drawn and rng.random() < 0.5}
    designed = {n: d for n, d in DESIGNED.items() if n in drawn}
    if island:
        designed["D15"] = ("stairs",) + ISLAND_STAIRS + (DESIGNED["D15"][3],)
    rec = [s for s in RECORDER_SCREENS if name(s) in drawn and (s != D13 or not d13_first) and
           variants.get(name(s)) != "mouth"]
    rec += [screen(n) for n, d in designed.items() if d[0] == "recorder"]
    rec += [screen(n) for n, v in variants.items() if v == "lake"]
    assert len(rec) <= RECORDER_MAX, len(rec)
    gp = gambit_plan(van)
    contents = sorted(gp["dest"].values())
    contents.remove(0x10)                           # the wood sword: H8's
    from .rare import RARE_DEST
    contents += [RARE_DEST] * extra
    others = sorted(drawn - {"H8"}, key=screen)
    rng.shuffle(contents)
    dest = dict(zip(others, contents))
    dest["H8"] = 0x10
    if shuffle == "open":                           # (owner 2026-12-08) Open 1-8: levels 1-8 on open screens
        def opens(n):                               # (a door, an Armos, a grave to push, the waterfall: no item)
            if n == "H8" or (n == "D13" and not d13_first) or (n == "C3" and variants.get("C3") == "lake") or \
                    (n == "D8" and variants.get("D8") == "raft"):
                return False
            return n == "C10" and variants.get("C10") == "mouth" or bool(ways[screen(n)] & OPEN_KINDS)
        cands = [n for n in sorted(drawn, key=screen) if opens(n)]
        targets = {k + 1: n for k, n in enumerate(srng.sample(cands, 8))}
    for k, t in sorted(targets.items()):           # each level onto its screen (the screens' contents swapped)
        x = next(n for n, d in dest.items() if d == k)
        dest[x], dest[t] = dest[t], dest[x]
    assert len(drawn) == CHAOS_SCREENS + extra and len(dest) == CHAOS_SCREENS + extra
    return {"first_quest": first, "designed": designed, "reworked": reworked, "drawn": drawn, "dest": dest,
            "no_zora": [n for n in NO_ZORA if n in designed], "recorder": rec, "variants": variants}


OW_SHUFFLES = ("all", "vanilla", "dungeons", "open")   # (owner 2026-12-08) Overworld Shuffle
OPEN_KINDS = {"open", "armos", "grave", "waterfall"}    # (Open 1-8: ways in that need no item)


def level_spots(van: bytes) -> dict:
    """The three maps' level screens: {"gambit" / "1q" / "2q": {level: screen name}}."""
    q2 = second_quest(van)
    out = {"gambit": dict(DUNGEONS)}
    for m, r, q in (("1q", van, 1), ("2q", q2, 2)):
        out[m] = {r[B + s] >> 2: name(s) for s in range(128) if ways_in(r, s, q) and 1 <= r[B + s] >> 2 <= 9}
        assert sorted(out[m]) == list(range(1, 10)), m
    return out


def place_levels(rom: bytearray, quest: int, mode: str, rng) -> None:
    """(Owner 2026-12-08) Overworld Shuffle, not Chaos: Dungeons Only - the levels shuffled among their own screens
    (the caves as the map has them); Open 1-8 - after the deal, levels 1-8 onto 8 screens with a way in that needs no
    item (the screens' contents swapped)."""
    screens = [s for s in range(128) if ways_in(rom, s, quest, True)]
    at = {rom[B + s] >> 2: s for s in screens if 1 <= rom[B + s] >> 2 <= 9}
    assert sorted(at) == list(range(1, 10)), sorted(at)
    if mode == "dungeons":
        ss, ls = sorted(at.values()), sorted(at)
        rng.shuffle(ls)
        for s, k in zip(ss, ls):
            rom[B + s] = k << 2 | rom[B + s] & 3
        return
    assert mode == "open", mode
    # (owner 2026-12-10: "raft spots aren't open") and Link walks to its way in from the start, on foot - no raft,
    # ladder or recorder (H8's land: every start option's reaches the wood sword cave, on it)
    w = walk(rom)
    land = reach(w, start_node(w, H8, 8))
    cands = [s for s in screens if s != H8 and set(ways_in(rom, s, quest, True)) & OPEN_KINDS
             and entrance_nodes(rom, w, s) & land]
    assert len(cands) >= 8, f"Open 1-8: only {len(cands)} screens Link walks to"
    for k, t in zip(range(1, 9), rng.sample(cands, 8)):
        x = next(s for s in screens if rom[B + s] >> 2 == k)
        dx, dt = rom[B + x] >> 2, rom[B + t] >> 2
        rom[B + x] = dt << 2 | rom[B + x] & 3
        rom[B + t] = dx << 2 | rom[B + t] & 3


def gambit_base(rom: bytearray, markers: str = "none", plan: dict = None, candles: bool = True) -> None:
    """Change a vanilla ROM's overworld into the Gambit overworld (plan None) or another plan's (Chaos):
      first_quest  screens that keep the first quest's tables (the rest: the second quest's)
      designed / reworked  the designed secrets to build (DESIGNED / REWORKED entries)
      drawn        the screens with an entrance; every other screen's secret is plain and leads nowhere
      dest         each drawn screen's destination (dungeon level, or $10 + cave index)
      recorder     the recorder's screens;  no_zora  screens with no Zora
    markers: the item markers' mode (gambit.markers)."""
    check(rom)
    gambit = plan is None
    plan = plan or gambit_plan(bytes(rom))
    fq = plan["first_quest"]
    for o, v in zip(Q2_OFFSETS, Q2_VALUES):         # the second quest's writes, but the first-quest screens'
        if o % 0x80 not in fq:
            rom[B + o] = v
    for t, s, v in Q2_WRITES:
        if s not in fq:
            rom[t + s] = v
    for s in range(128):                            # every secret on in either quest (the first-quest screens: as the first)
        if s in fq and rom[F + s] >> 6 == 2:
            continue
        rom[F + s] &= 0x3F
    for n, (door, walls) in TREES.items():         # (owner 2026-12-08) a door in a big tree for a cave mouth
        ts = screen(n)
        L = layout(rom, ts)
        dc, dr = door
        assert all(L[c][r] == 0x0E for c in range(dc - 1, dc + 2) for r in (dr - 1, dr)), (n, "no room for the tree")
        sq = [(c, r, 0x1B) for c, r in walls]
        sq += [(dc - 1 + k, dr - 1, t) for k, t in enumerate(TREE_DOOR[0])]
        sq += [(dc - 1 + k, dr, t) for k, t in enumerate(TREE_DOOR[1])]
        # (owner 2026-12-08: a screen that shares the layout - Chaos' second-quest H5 is F15's - gets the tree too:
        # the overworld has only 3 new layouts' room)
        lay = rom[D + ts] & 0x7F
        mates = [x for x in range(128) if rom[D + x] & 0x7F == lay]
        paint(rom, ts, sq, shared=True)
        for x in mates:
            rom[A + x] = dc << 4 | rom[A + x] & 0x0F     # (Link comes out of the door)
            rom[F + x] = rom[F + x] & 0xF8 | (dr - 1)
    for n, v in plan.get("variants", {}).items():   # (Chaos) a screen's second version
        VARIANTS[v](rom, screen(n))
    for n, (kind, col, row, dst) in list(plan["designed"].items()) + \
            [(n, d + (None,)) for n, d in plan["reworked"].items()]:
        s = screen(n)
        if dst is not None:                             # a new entrance (a reworked one keeps its own)
            assert not rom[B + s] >> 2, n
            rom[B + s] = dst << 2 | rom[B + s] & 3
        if kind == "recorder":                          # (col, row): where Link comes back out
            ex, ey = col, row
        else:                                           # (col, row): the secret's square; Link comes out on it
            square = {"bomb": SQ_BOMB, "candle": SQ_TREE, "bracelet": SQ_ROCK, "grave": SQ_GRAVE,
                      "open": SQ_OPEN, "stairs": SQ_STAIRS}[kind]
            if n in REWORKED:                           # the reworked screen's old secret: plain
                L = layout(rom, s)
                old = [(c, r, PLAIN[L[c][r]]) for c in range(16) for r in range(11) if L[c][r] in PLAIN]
            else:
                old = []
            paint(rom, s, old + [(col, row, square)] + PAINT.get(n, []))
            col, row = STAIRS.get(n, (col, row))       # a push's stairs may come up beside the rock
            ex, ey = col, row - 1                       # (a bomb wall, a door: Link comes out of it)
            if kind not in ("bomb", "open"):            # stairs: beside them, as the game's own (ground, $0E)
                L = layout(rom, s)
                ex = next((c for c in (col - 1, col + 1) if 0 <= c < 16 and L[c][row] == 0x0E), None)
                if ex is None and row < 10 and L[col][row + 1] == 0x0E:     # no ground beside: below them
                    ex, ey = col, row
                elif ex is None:                                            # or above them
                    assert row > 1 and L[col][row - 1] == 0x0E, (n, "no ground beside, below or above the stairs")
                    ex, ey = col, row - 2
        if kind == "stairs":                            # (the East Island: out on D15's south shore)
            ex, ey = ISLAND_EXIT
        rom[A + s] = ex << 4 | rom[A + s] & 0x0F
        rom[F + s] = rom[F + s] & 0xF8 | ey
        if kind in ("grave", "bracelet"):               # a push's stairs: one of the level's 4 spots (F bits 4-5)
            spots = list(rom[STAIR_SPOTS:STAIR_SPOTS + 4])
            assert col << 4 | 4 + row in spots, (n, "no stair spot there", [hex(x) for x in spots])
            rom[F + s] = rom[F + s] & 0xCF | spots.index(col << 4 | 4 + row) << 4
    drawn = plan["drawn"]
    for n, d in plan["dest"].items():               # where each drawn screen leads
        assert n in drawn and rom[B + screen(n)] >> 2, (n, "no entrance")
        rom[B + screen(n)] = d << 2 | rom[B + screen(n)] & 3
    brown_and_candles(rom, candles)
    for n in plan["no_zora"]:
        rom[A + screen(n)] &= 0xF7
    # (owner 2026-12-02) only the drawn screens have a way in: every other screen's entrance goes, and its secret's
    # square looks as the plain one (a bomb wall rock, a bush, a boulder, a grave); off the recorder's list
    gone = [s for s in range(128) if rom[B + s] >> 2 and name(s) not in drawn]
    for s in gone:
        L = layout(rom, s)
        sq = [(c, r, PLAIN[L[c][r]]) for c in range(16) for r in range(11) if L[c][r] in PLAIN]
        sharers = [x for x in range(128) if rom[D + x] & 0x7F == rom[D + s] & 0x7F]
        if sq:
            paint(rom, s, sq, shared=all(x in gone for x in sharers))   # (else a layout of its own)
        rom[B + s] &= 0x03
    quiet_graves(rom, [(screen(n), d[1], d[2]) for n, d in list(plan["designed"].items()) +
                       list(plan["reworked"].items()) if d[0] == "grave"])
    recorder(rom, tuple(plan["recorder"]))
    if markers is not None:                         # (None: the caller marks, gambit.build: after the shrines)
        from . import markers as M                  # (after the recorder's list: its screens are marked too)
        M.apply(rom, marks(rom), markers)
    assert {name(s) for s in range(128) if ways_in(rom, s, 1, recorder_all=True)} == drawn, \
        "the drawn screens, and only they, have a way in"
    if not gambit:
        return
    for n in OPEN:                                  # (owner 2026-12-02) the open screens: in with no item
        assert set(ways_in(rom, screen(n), 1, recorder_all=True)) & {"open", "waterfall", "armos"}, (n, "not open")
    for n in BRACELET:
        assert "bracelet" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no rock to push")
    for n in BOMB:
        assert "bomb" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no bomb wall")
    for n in RECORDER + RECORDER_Q:
        assert "recorder" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "not a recorder screen")
    for n in BOMB_Q:
        assert "bomb" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no bomb wall")
    for n in CANDLE_Q:
        assert "candle" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no bush to burn")


def paint(rom: bytearray, s: int, squares, shared: bool = False) -> None:
    """Change squares (column 0-15, row 0-10, square) of screen s's layout, giving it a layout of its own first
    if other screens share it (shared: change the shared one, for every screen that has it)."""
    from . import columns
    lay = rom[D + s] & 0x7F
    if not shared and [x for x in range(128) if rom[D + x] & 0x7F == lay] != [s]:
        lay = columns.new_layout(rom, rom[LAYOUTS + 16 * lay:LAYOUTS + 16 * lay + 16])
        rom[D + s] = rom[D + s] & 0x80 | lay
    for col in sorted({c for c, _, _ in squares}):
        sq = column(rom, rom[LAYOUTS + 16 * lay + col])
        for c, r, v in squares:
            if c == col:
                sq[r] = v
        rom[LAYOUTS + 16 * lay + col] = columns.add(rom, sq)


LADDER = 0x0A                           # (the ladder square: C3's to D3)
# Squares: dock / bridge planks $0B; a big tree's six (the level 1 screen D8's), its door the open square $0C
DOCK = 0x0B
TREE_DOOR = ((0x1C, 0x1D, 0x1E), (0x1F, SQ_OPEN, 0x20))     # rows top, bottom; columns left, door, right
# More squares a designed secret needs (owner): screen: [(column 0-15, row 0-10, square), ...]
# (owner 2026-12-08) a big tree with a door (D8's, TREE_DOOR) in place of a cave mouth: screen: ((the door's column,
# row), [the old mouth's squares, rock again]); every overworld built from the Gambit base (Gambit, Chaos)
TREES = {"F15": ((7, 5), [(7, 1)])}     # (between its four bushes, the mouth in the north wall closed; Chaos' second-
                                        # quest H5 shares its layout: the tree too)
PAINT = {
    "G8": [(7, 1, 0x1B)],               # (2026-12-02) the bomb wall at 8-B: plain rock again
    # (2026-12-02) D16 and F16 stay as they are, no secret (owner); D16's bridge-and-tree design was tried and dropped
}

# A quest's entrance given a new way in for the Gambit overworld (owner): screen: (kind, column, row); it keeps
# its destination. Flagged gambit (and its quests').
REWORKED = {
    "G8": ("bracelet", 5, 5),           # (2026-12-02) "6F moveable, stairs at 5F" in place of the bomb wall at 8-B
}

# A push whose stairs come up beside the rock, not under it (one of the level's 4 stair spots): (column, row)
STAIRS = {"G6": (9, 5), "G8": (4, 5)}                 # (2026-12-02) "move rock back but keep staircase there": 10-F

# The Gambit overworld's open screens (owner 2026-12-02): a way in that needs no item (a door, the waterfall, an
# Armos to touch). Every other entrance is behind a secret.
OPEN = ("A5 A11 C10 A12 A13 A15 A16 B11 B13 B16 C3 C6 C16 D5 D8 D13 D14 E5 E6 E11 E15 F15 G5 G7 G16 H1 H5 H6 "
        "H8").split()

# The Gambit overworld's power bracelet screens from the quests (owner 2026-12-02): a rock to push
BRACELET = "A10 B2 B12 B14 C4 E10 H10".split()
# ... and its recorder screens from the second quest (owner 2026-12-02)
RECORDER = "D11 F9".split()
# ... and bomb screens from both quests (owner 2026-12-02)
BOMB = "A2 B1 B5 C14".split()

# (owner 2026-12-03) The Gambit quest's cards: designed ones it leaves out (they stay in the library: Chaos draws
# them) and the quests' cards it takes in their places (each takes the left-out one's cave), never a level, a
# take-any or the white or magic sword's cave. The quests' cards keep their quest's tables (1q: first_quest).
GAMBIT_SWAP = {
    "B8": "B9", "D3": "A3",             # bomb walls: two the second quest only has
    "D7": "C8", "H15": "H12",           # ... two the first quest only has
    "D2": "C9", "F11": "E12", "F8": "F7",   # bushes: three both quests have
    "F13": "G12", "F10": "E8",          # ... two the first quest only has
    "F5": "F4", "G10": "G13",           # ... two the second quest only has
    "F6": "E3",                         # recorder: the first quest's lake (Level 7's there)
    "D12": "C12",                       # ... and one of the second quest's
}
GAMBIT_DROPPED = ("C12",)            # (owner 2026-12-08: C10 in, C12 out - D12 stays left out too)
GAMBIT_FIRST = ("C8", "H12", "G12", "E8", "E3")      # (the first quest's only)
# (owner 2026-12-03, Gambitomize on) the second quest's three candle shops the first quest hasn't: secrets ($22 the
# large, 100 in the vanilla game; $21 the medium, 30)
Q2_CANDLE_SECRETS = {"A15": 0x22, "B6": 0x22, "H5": 0x21}
CANDLE_Q = "C9 E12 F7 G12 E8 F4 G13".split()          # Gambit's bushes from the quests
BOMB_Q = "B9 A3 C8 H12".split()                     # ... bomb walls from one quest
RECORDER_Q = "E3".split()                           # (C12: GAMBIT_DROPPED)                       # ... recorder screens

# Recorder screens whose stair comes up in water without draining it (owner)
NO_DRAIN = ("F6",)                      # (2026-12-02) the stair in the river's mouth, Link steps on from the bank

# A screen's inner palette (table B bits 0-1; the border's is table A's): 0 white, 2 green, 3 brown (owner)
INNER_PALETTE = {"C9": 3, "E12": 3}     # (2026-12-02) "turn all bushes brown on C9"; E12 "turn them all brown"
BORDER_PALETTE = {"E12": 3}             # (table A bits 0-1)

def c3_lake(rom: bytearray, s: int) -> None:
    """(Owner 2026-12-03, Chaos) The second quest's D13 lake (layout $7B) on a screen, in the graveyard's colors
    (palette 0, border and inside) and the screen's own ladder, its entrance a recorder secret as D13's (the stair under the lake's middle:
    the water drains; Link comes out where D13's puts him). Its monsters and destination stay its own; the Armos
    table's entry for it finds no Armos (C3 is never the item's: ARMOS_SWAPS)."""
    from . import columns
    own = rom[D + s] & 0x7F
    old = layout(rom, s)
    rom[D + s] = rom[D + s] & 0x80 | 0x7B
    new = layout(rom, s)                            # (owner 2026-12-03) the screen's own ladder stays (C3's to D3)
    codes = list(rom[LAYOUTS + 16 * 0x7B:LAYOUTS + 16 * 0x7B + 16])
    for c in range(16):
        if any(old[c][r] == LADDER and new[c][r] == 0x0E for r in range(11)):
            codes[c] = columns.add(rom, [LADDER if old[c][r] == LADDER and new[c][r] == 0x0E else new[c][r]
                                         for r in range(11)])
    if codes != list(rom[LAYOUTS + 16 * 0x7B:LAYOUTS + 16 * 0x7B + 16]):
        # (its own old layout's room, when no other screen has it: the overworld has only 3 new layouts' room)
        assert [x for x in range(128) if rom[D + x] & 0x7F == own] == [], name(s)
        rom[LAYOUTS + 16 * own:LAYOUTS + 16 * own + 16] = bytes(codes)
        rom[D + s] = rom[D + s] & 0x80 | own
    rom[A + s] = 0x70 | rom[A + s] & 0x0C           # (D13's exit column 7; palette 0)
    rom[B + s] &= 0xFC
    rom[F + s] = rom[F + s] & 0xF8 | 0x01           # (D13's exit row)
    assert rom[B + s] >> 2, (name(s), "no entrance")


# (owner 2026-12-08, Chaos) the East Island, Legend of Link's (lol_island): squares (screen, column, row, square)
# over C16's rock wall, C15's sea and D15's lake: 0E sand, 05-09 water (06-09 with land above / below / left /
# right), 15 water with land above and left. The stairs at the path's end are D15's designed way in (ISLAND_STAIRS),
# Link back out at ISLAND_EXIT (column, the game's row: one above the shore's)
ISLAND = ("C16", "C15", "D15")
ISLAND_STAIRS, ISLAND_EXIT = (12, 2), (12, 4)
_IX = 12
ISLAND_SQUARES = ([("C16", 0, 6, 0x0E, 0x1B)] +
                  [("C15", _IX - 1, r, 0x09, 0x05) for r in range(6, 11)] +
                  [("C15", c, 5, 0x07, 0x05) for c in range(_IX, 16)] +
                  [("C15", c, 6, 0x0E, 0x05) for c in range(_IX, 16)] +
                  [("C15", _IX, r, 0x0E, 0x05) for r in range(7, 11)] +
                  [("C15", _IX + 1, 7, 0x15, 0x05)] + [("C15", c, 7, 0x06, 0x05) for c in range(_IX + 2, 16)] +
                  [("C15", _IX + 1, r, 0x08, 0x05) for r in range(8, 11)] +
                  [("D15", _IX - 1, r, 0x09, 0x05) for r in range(0, 3)] +
                  [("D15", _IX, 0, 0x0E, 0x05), ("D15", _IX, 1, 0x0E, 0x05), ("D15", _IX, 3, 0x06, 0x05)] +
                  [("D15", _IX + 1, r, 0x08, 0x05) for r in range(0, 3)])     # (the last: the square it covers)


def east_island(rom: bytearray, s: int) -> None:
    """(Owner 2026-12-08, Chaos) the East Island's path on C16, C15 and D15 (s: D15); D15's stairs come with its
    designed way in."""
    for n in ISLAND:
        sq = [(c, r, v) for m, c, r, v, was in ISLAND_SQUARES if m == n]
        L = layout(rom, screen(n))
        for m, c, r, v, was in ISLAND_SQUARES:
            if m == n:
                assert L[c][r] == was, (n, c, r, hex(L[c][r]), "not as the island expects")
        paint(rom, screen(n), sq)


# (owner 2026-12-08, Chaos) the raft isle: D8 shut in, reached by raft from E8 (as D16's dock to C16: the dock at
# column 6, row 4; the lane's two squares in D8's south wall); D8's east wall whole (as its west: the same column);
# D9's bridge gone (water, the shore on its east)
RAFT_ISLE = ("D8", "E8", "D9")
RAFT_SQUARES = [("D8", 14, 5, 0x1B, 0x0E), ("D8", 14, 6, 0x1B, 0x1A), ("D8", 15, 5, 0x05, DOCK), ("D8", 6, 9, LADDER, 0x1A),
                ("D8", 6, 10, LADDER, 0x1B), ("E8", 6, 4, DOCK, 0x07)] + \
               [("D9", c, 5, 0x05, DOCK) for c in range(6)] + [("D9", 6, 5, 0x09, DOCK)]


def raft_isle(rom: bytearray, s: int) -> None:
    """(Owner 2026-12-08, Chaos) the raft isle's squares on D8, E8 and D9 (s: D8)."""
    for n in RAFT_ISLE:
        L = layout(rom, screen(n))
        sq = []
        for m, c, r, v, was in RAFT_SQUARES:
            if m == n:
                assert L[c][r] == was, (n, c, r, hex(L[c][r]), "not as the raft isle expects")
                sq.append((c, r, v))
        paint(rom, screen(n), sq)
    # the raft's object is made only on D16 and F6 (bank 5 $8941: LDA $EB; CMP #$3F; BEQ; CMP #$55; BNE): E8 too,
    # through a stub (Z: one of the three)
    from . import space
    at = R.off(5, RAFT_SCREENS)
    R.expect(rom, at, bytes([0xA5, 0xEB, 0xC9, 0x3F, 0xF0, 0x04, 0xC9, 0x55, 0xD0, 0x05, 0xA9, 0x61]), "the raft's screens")
    stub = bytes([0xC9, 0x3F, 0xF0, 0x06, 0xC9, 0x55, 0xF0, 0x02, 0xC9, screen("E8"), 0x60])
    to = space.best_fit(rom, ("bank5d", "bank5e", "bank5", "bank5b"), {"raft": stub})["raft"]
    rom[at + 2:at + 10] = bytes([0x20, to & 0xFF, to >> 8, 0xD0, 0x08, 0xEA, 0xEA, 0xEA])


# (owner 2026-12-08, Chaos) C10 open: level 6's mouth (C3's squares) on its sand, the Armos' places brown trees
MOUTH = [(6, 3, 0x21), (7, 3, 0x2D), (8, 3, 0x2D), (9, 3, 0x23), (6, 4, 0x24), (7, 4, SQ_OPEN), (8, 4, SQ_OPEN),
         (9, 4, 0x25)] + [(c, r, 0x19) for r in (4, 6) for c in (3, 4, 5, 10, 11, 12)]
MOUTH_EXIT = (7, 3)                     # (as C3: out of the door's left half)


def c10_mouth(rom: bytearray, s: int) -> None:
    """(Owner 2026-12-08, Chaos) C10 open: level 6's mouth, as MOUTH; Link comes out of it."""
    L = layout(rom, s)
    assert all(L[c][r] == 0x37 for c, r, _ in MOUTH), "C10 not the desert MOUTH expects"
    assert [x for x in range(128) if rom[D + x] & 0x7F == rom[D + s] & 0x7F] == [s], "C10's layout shared"
    paint(rom, s, MOUTH)
    rom[A + s] = MOUTH_EXIT[0] << 4 | rom[A + s] & 0x0F
    rom[F + s] = rom[F + s] & 0xF8 | MOUTH_EXIT[1]


# (owner 2026-12-08, Gambit) A5: C16's dungeon opening on its open ground, its cave in the cliff walled over
A5_DOOR = [(12, 1, 0x1B), (11, 4, 0x21), (12, 4, 0x22), (13, 4, 0x23), (11, 5, 0x24), (12, 5, SQ_OPEN), (13, 5, 0x25)]


def a5_door(rom: bytearray, s: int) -> None:
    """(Owner 2026-12-08, Gambit) A5's entrance: C16's opening, as A5_DOOR; Link comes out of it."""
    L = layout(rom, s)
    assert L[12][1] == SQ_OPEN and all(L[c][r] == 0x0E for c, r, _ in A5_DOOR[1:]), "A5 not as A5_DOOR expects"
    assert [x for x in range(128) if rom[D + x] & 0x7F == rom[D + s] & 0x7F] == [s], "A5's layout shared"
    paint(rom, s, A5_DOOR)
    rom[A + s] = 12 << 4 | rom[A + s] & 0x0F
    rom[F + s] = rom[F + s] & 0xF8 | 4


GAMBIT_VARIANTS = {"C10": "mouth", "A5": "a5door"}   # (owner 2026-12-08: the Gambit map's own)
RAFT_SCREENS = 0x8941                   # bank 5 (both ROMs): the screens the raft's object is made on
VARIANTS = {"lake": c3_lake, "island": east_island, "raft": raft_isle, "mouth": c10_mouth, "a5door": a5_door}


# The Gambit overworld's dungeons (owner 2026-12-02): level: screen. Every other screen that led to a level leads
# to a placeholder (TAKE_ANY) until the caves are dealt.
# (owner 2026-12-08) moved: 1 H5, 3 C10 (level 6's mouth), 4 D13, 6 E6, 7 A12, 8 A16, 9 C16; 5 A5 with C16's
# opening; C12 no entrance (its recorder secret off; D12's cave to A11)
DUNGEONS = {1: "H5", 2: "D8", 3: "C10", 4: "D13", 5: "A5", 6: "E6", 7: "A12", 8: "A16", 9: "C16"}
TAKE_ANY = 0x11
PLACEHOLDER = 0x23
# The Gambit overworld's caves, as the owner places them: destination ($10 + the cave's index): screens. Every other
# gambit screen leads to PLACEHOLDER (a 10 rupee secret) until it's placed.
CAVES = {
    TAKE_ANY: "H16 F1 D5 H11".split(),          # (2026-12-02) the four take-any caves
    0x14: "B14 C4 E10 H10".split(),             # (2026-12-02) the four Any roads, where the quests have them
    0x10: ["H8"],                               # (2026-12-02) the wood sword cave
    0x18: ["G6"],                               # (2026-12-02) the letter ("show this to the old woman")
    0x1E: "A13 F15 G7".split(),                 # (2026-12-02) the candle shop (shield 160, key 100, candle 60),
                                                # where the first quest has its three
    0x1D: "D6 G16 D11 G2".split(),              # (2026-12-02) shop A (shield 130, bombs 20, arrows 80)
    0x1F: "D7 E13 A10 C11".split(),             # (2026-12-08: H5's to C11)              # (2026-12-02) shop C (shield 90, bait 100, heart 10)
    0x20: ["G10"],                              # (2026-12-02) shop D (key 80, blue ring 250, bait 60)
    0x22: "F14 B2 H15 E2".split(),              # (2026-12-08: A16's to F14, E6's to E2)              # (2026-12-02) the secrets: 100, 10, 30 rupees (the first: where
    0x23: "E15 C15 A11 F8".split(),          # a quest has it on a gambit screen; the rest the owner's)
    0x21: "C14 D14 C3 F9 A9 C6 D2 F13".split(),
    0x17: "A2 B5 D3 D15 F5 F3 F10 H4 B8 F11".split(),   # (2026-12-02) door repair (B8, F11: picked; F5 for E5)
    0x1A: "A15 B12 E4 E1 E5 E16 G5".split(),    # (2026-12-08: D13's to E4)   # (2026-12-02) the potion shop (with the letter), spread out
    0x16: "G8 B1 B16 E11 F6".split(),           # (2026-12-08: A12's to G8)          # (2026-12-02) the money-making game, spread out
    0x15: ["B13"],                              # (2026-12-02) the free hints, the pay-me hints: where they are
    0x19: ["H6"],
    0x1B: ["B11"],
    0x1C: ["H1"],
    0x12: ["D9"],                               # (2026-12-02) the white sword cave
    0x13: ["D10"],                              # (2026-12-02) the magic sword cave (2026-12-08: C16's to D10)
}

# Screens with no Zora (owner): table A bit 3 off
NO_ZORA = ("G6",)                       # (2026-12-02)

# The secrets designed for the screens that had none (owner): screen: (kind, column, row, destination).
# bomb / candle / bracelet / grave: the secret's square, column 0-15 (the pictures' 1-16) and row 0-10 (A-K).
# recorder: the stair always comes up on the game's one square (column 6, row 5); column 0-15 and row 0-7 here are
# where Link comes back out (the game's row: one less than the picture's).
DESIGNED = {
    "A9": ("recorder", 7, 4, 0x11),     # (2026-12-01) "have a recorder open a stair like A7" (A7's cave for now)
    "B8": ("bomb", 11, 3, 0x21),        # (2026-12-01) "bomb wall cave on the E row ... one on the east ... needing
                                        #  ladder": 12-D, the rock over the river (Link bombs it from the ladder)
    "C11": ("bomb", 4, 1, 0x21),        # (2026-12-01) "a bomb wall somewhere on the B row": 5-B
    "C15": ("recorder", 7, 4, 0x11),    # (2026-12-01) a recorder stair on the beach; the sea must not drain
    "D2": ("candle", 14, 2, 0x11),      # (2026-12-01) "one of the middle two bushes north or south" by column 14:
                                        #  15-C, the lower middle one of the north four
    "D3": ("bomb", 6, 4, 0x21),         # (2026-12-01) "could we bomb E7": 7-E, beside the waterfall
    "D6": ("bomb", 9, 3, 0x21),         # (2026-12-01) "D9, 10, 11, 14 or 15 bomb wall": 10-D
    "D7": ("bomb", 5, 3, 0x21),         # (2026-12-01) "D6": 6-D (a bomb wall, as the ones before it)
    "D9": ("candle", 12, 6, 0x11),      # (2026-12-01) "bush at G13": 13-G
    "D10": ("bomb", 7, 1, 0x21),        # (2026-12-02) "bomb wall row B": 8-B (D10's own layout: E3 and E4 share it)
    "D12": ("recorder", 7, 4, 0x11),    # (2026-12-02) "recorder"
    "D15": ("recorder", 7, 4, 0x11),    # (2026-12-02) "recorder" (the sea stays: the stair is on sand)
    "F6": ("recorder", 7, 4, 0x11),     # (2026-12-02) "recorder on F6": stair in the river's mouth, no drain (NO_DRAIN)
    "G2": ("candle", 7, 3, 0x11),       # (2026-12-02) "G2 burn D8": 8-D (out below it, on the wide path)
    "H16": ("bomb", 3, 3, 0x21),        # (2026-12-02) "bomb wall": 4-D, the rock face
    "H15": ("bomb", 8, 3, 0x21),        # (2026-12-02) "bomb wall": 9-D, the rock face over the beach
    "H11": ("recorder", 7, 4, 0x11),    # (2026-12-02) "recorder": on the sand
    "H4": ("candle", 10, 5, 0x11),      # (2026-12-02) "burn lone bush": the lone tree at 11-F
    "G10": ("candle", 5, 5, 0x11),      # (2026-12-02) "bush at F6": 6-F
    "G6": ("bracelet", 10, 5, 0x11),    # (2026-12-02) push the boulder at 11-F: stairs at 10-F (STAIRS); no Zora
    "F14": ("candle", 9, 7, 0x11),      # (2026-12-02) "H10": 10-H (out above it, on the wide path)
    "F13": ("candle", 5, 8, 0x11),      # (2026-12-02) "I6": the bush at 6-I, the row I path's end
    "F11": ("candle", 13, 6, 0x11),     # (2026-12-02) "one of the 2 lone bushes": 14-G
    "F10": ("candle", 13, 3, 0x11),     # (2026-12-02) "burn D14": 14-D (out below it, on the row E path)
    "F8": ("candle", 11, 5, 0x11),      # (2026-12-02) "burn F12": the bush at 12-F
    "F5": ("candle", 5, 5, 0x11),       # (2026-12-02) "burn F6": the lone bush at 6-F
    "F3": ("candle", 11, 7, 0x11),      # (2026-12-02) "burn H12": 12-H (out below it, on the row I path)
    "F1": ("bomb", 11, 4, 0x21),        # (2026-12-02) "bomb wall E12": 12-E
    "E16": ("recorder", 7, 4, 0x11),    # (2026-12-02) "recorder here no drain": the stair is on sand, the sea stays
    "E13": ("bomb", 9, 4, 0x21),        # (2026-12-02) "E10 bomb": 10-E, the forest's edge
    "E4": ("candle", 3, 6, 0x11),       # (2026-12-02) "burn bush G4": 4-G (E4's own layout: E3 shares it)
    "E2": ("candle", 14, 4, 0x11),      # (2026-12-02) "E15 burn": the tree at 15-E
    "E1": ("grave", 6, 5, 0x11),        # (2026-12-02) "F7 push and remove the ghini spawn from that one"
}
# Decided, not built yet (owner):
#   Shrines (2026-12-03): each at a set screen, not dealt (the letter cave is shrine C: built 2026-12-05, the
#   screens dealt now):
#            1q   A C8   B G5   C A15 (the letter's)   D D4
#            2q   A C10  B G5   C B2 (the letter's)    D D4
#        Gambit   A E16  B G5   C G6 (the letter's)    D E1
#        Shrines on: the letter isn't dealt by the deck (no Level 9 bribe). Gambitomize on: no letter at all;
#        Gambitomize off: the letter is a shrine prize only, 1 in 100 when the prize table is rolled
#        Shrines and Gambitomize on: the potion shops left over become free hint caves (once the hint list is made)
#   Relics on (2026-12-03): the relic shops take 2 potion shops the shrines don't, the book old man's cave a third
#   C5   keeps the power bracelet's Armos, and gets a stair under an Armos when the Armos spots are changed
#        (2026-12-01)
RECORDER_MAX = 18
STAIR_SPOTS = 0x19339              # (file) LevelInfo_ShortcutOrItemPosArray: a push's stairs, column << 4 | row + 4
GHINI_CALL = 0xA271                 # bank 1: the tile object's spawn, JSR FindEmptyMonsterSlot ($FEBB; Z: none)


BURN_CALL = 0x8F2D                   # bank 4: UpdateTree's JSR CheckTileObjWeaponCollision ($8F3F; Z: no hit)
CANDLE = 0x065B                     # 1 blue, 2 red


def candle_rule(rom: bytearray) -> None:
    """(Owner 2026-12-02) The red candle burns every bush; the blue one only brown and white ones, not green. A
    secret bush's colour is its screen's palette there: the border's (table A bits 0-1, the outer ring 2 squares
    wide) or the inside's (table B's), as WRAM's copies $687E / $68FE hold them; 2 is green. (As LoL's v2.02.)
    It runs only while a fire touches a secret bush: no cost a frame."""
    from . import space
    from .asm import Asm
    from .relics import GATE, extend
    from .enemies2 import RES, ESLOT
    R.expect(rom, R.off(4, BURN_CALL), b"\x20\x3F\x8F", "UpdateTree's collision check")

    def cand8(org):     # (owner 2026-12-06, 0.216: bank 4 all but full) the test in bank 8: RES 1 it burns, 0 not
        a = Asm(org)
        a.label("cand8").b(0xA9, 0x00).abs(0x8D, RES).abs(0xAE, ESLOT)
        a.abs(0xAD, CANDLE).b(0xC9, 0x02).br(0xB0, "c_b")                       # the red candle: as the game
        a.b(0x98, 0x48)                                                          # TYA / PHA
        a.b(0xB5, 0x70, 0xC9, 0x20).br(0x90, "c_o").b(0xC9, 0xE0).br(0xB0, "c_o")   # x outside $20-$DF: the border
        a.b(0xB5, 0x84, 0xC9, 0x60).br(0x90, "c_o").b(0xC9, 0xD0).br(0xB0, "c_o")   # y outside $60-$CF: the border
        a.b(0xA4, 0xEB).abs(0xB9, 0x68FE).br(0xD0, "c_p").br(0xF0, "c_p")          # the inside's palette
        a.label("c_o").b(0xA4, 0xEB).abs(0xB9, 0x687E)                           # the border's
        a.label("c_p").b(0x29, 0x03, 0xC9, 0x02).br(0xF0, "c_g").abs(0xEE, RES)   # not green: burns
        a.label("c_g").b(0x68, 0xA8, 0x60)
        a.label("c_b").abs(0xEE, RES).b(0x60)
        return a
    extend(rom, {FN_CANDLE: "cand8"}, cand8)
    # bank 4: X kept in ESLOT (the gate loses it); green: no hit (Z, A 0), else CheckTileObjWeaponCollision
    stub = lambda org: bytes([0x8E, ESLOT & 0xFF, ESLOT >> 8, 0xA2, FN_CANDLE, 0x20, GATE & 0xFF, GATE >> 8,
                              0xAE, ESLOT & 0xFF, ESLOT >> 8, 0xAD, RES & 0xFF, RES >> 8, 0xD0, 0x01, 0x60,
                              0x4C, 0x3F, 0x8F])
    a = space.alloc(rom, "bank4", stub(0))
    rom[R.off(4, BURN_CALL + 1):R.off(4, BURN_CALL + 3)] = bytes([a & 0xFF, a >> 8])


def quiet_graves(rom: bytearray, graves) -> None:
    """(Owner 2026-12-02) A designed grave calls up no Ghini when Link touches it: bank 1's tile object spawn
    asks FindEmptyMonsterSlot through a routine that answers "none" (Z) on a listed screen for a square within
    16 px across / 24 down of the grave (as LoL's secret grave). Y only (FindEmptyMonsterSlot sets it anyway).
    It runs only when Link touches a rock or grave: no cost a frame."""
    if not graves:
        return
    from . import space
    from .asm import Asm
    from .relics import GATE, extend
    from .enemies2 import RES
    R.expect(rom, R.off(1, GHINI_CALL), b"\x20\xBB\xFE", "the tile object's FindEmptyMonsterSlot")
    table = b"".join(bytes([s, c * 16, 0x40 + r * 16]) for s, c, r in graves) + b"\xFF"

    def grave8(org):                    # (owner 2026-12-05: bank 1 all but full) the test in bank 8: RES 0 a quiet
        a = Asm(org)                    #  grave's (no Ghini), else 1
        a.label("grave8").b(0xA9, 0x00).abs(0x8D, RES).b(0xA0, 0x00)
        a.label("g_lp").abs(0xB9, "g_t").b(0xC9, 0xFF).br(0xF0, "g_go").b(0xC5, 0xEB).br(0xD0, "g_nx")
        a.b(0xA5, 0x00, 0x38).abs(0xF9, "g_t1").br(0xB0, "g_x").b(0x49, 0xFF, 0x69, 0x01)
        a.label("g_x").b(0xC9, 0x10).br(0xB0, "g_nx")                    # |x - grave x| >= 16: next
        a.b(0xA5, 0x01, 0x38).abs(0xF9, "g_t2").br(0xB0, "g_y").b(0x49, 0xFF, 0x69, 0x01)
        a.label("g_y").b(0xC9, 0x18).br(0xB0, "g_nx").b(0x60)            # |y - grave y| >= 24: next; else quiet
        a.label("g_nx").b(0xC8, 0xC8, 0xC8).br(0xD0, "g_lp")
        a.label("g_go").abs(0xEE, RES).b(0x60)
        a.label("g_t").b(*table[:1])
        a.labels["g_t1"] = a.labels["g_t"] + 1
        a.labels["g_t2"] = a.labels["g_t"] + 2
        a.b(*table[1:])
        return a
    extend(rom, {FN_GRAVE: "grave8"}, grave8)
    # bank 1: X kept (the gate loses it), Y set by the game's own; quiet: Z (A 0)
    stub = lambda org: bytes([0x8A, 0x48, 0xA2, FN_GRAVE, 0x20, GATE & 0xFF, GATE >> 8, 0x68, 0xAA,
                              0xAD, RES & 0xFF, RES >> 8, 0xD0, 0x01, 0x60, 0x4C, 0xBB, 0xFE])
    at = space.alloc(rom, "bank1", stub(0))     # (bank1b-d: the words that need them later)
    rom[R.off(1, at):R.off(1, at) + len(stub(0))] = stub(at)
    rom[R.off(1, GHINI_CALL + 1):R.off(1, GHINI_CALL + 3)] = bytes([at & 0xFF, at >> 8])


FN_GRAVE = 0x23                         # (gambit.relics' gate)
FN_CANDLE = 0x2C                        # (gambit.relics' gate: the candle rule's test, owner 2026-12-06)


def recorder(rom: bytearray, screens) -> None:
    """The recorder's secret screens: the list given (up to 18), in any quest. The game's routine ($EF71) scans
    eleven screens at $EF66 and then checks the quest; here the scan (from $EF84) drops the quest check, and the
    list sits in the room that frees ($EF92-$EFA3). $EF66-$EF70 (the old list) is left as it was, unused."""
    assert len(screens) <= RECORDER_MAX and len(set(screens)) == len(screens)
    at, tab = R.off(7, 0xEF84), 0xEF92
    R.expect(rom, at, bytes.fromhex("a416b92d0648a5eba00ad966eff005"), "the recorder's scan")
    code = bytes([0xA5, 0xEB,                           # LDA RoomId
                  0xA0, len(screens) - 1,               # LDY #n - 1
                  0xD9, tab & 0xFF, tab >> 8,           # CMP list,Y
                  0xF0, 0xEFA4 - 0xEF8D,                # BEQ the stairs
                  0x88, 0x10, 0xF8,                     # DEY / BPL
                  0x30, 0xEFBA - 0xEF92])               # BMI the whirlwind (no quest on the stack any more)
    assert len(code) == 14
    rom[at:at + 14] = code
    rom[at + 14:at + 14 + RECORDER_MAX] = bytes(screens) + bytes([0xFF] * (RECORDER_MAX - len(screens)))
    # (owner 2026-12-01) the water drains only where the stair is under it. The recorder's secret ($5E, $FEF4)
    # fades the water's color in eleven steps and makes water walkable on every screen it works on - C15's whole
    # sea would drain and Link could walk off across it. Now the fade's steps (and their undoing when Link leaves,
    # $FF34) run only on the screens whose stair square is water: E3's lake and D13's. Elsewhere the stair still
    # comes up when it always did.
    from . import space
    drain = [s for s in screens if layout(rom, s)[6][5] in WATER_SQUARES and s not in map(screen, NO_DRAIN)]
    hook = R.off(7, 0xFF0A)
    R.expect(rom, hook, bytes.fromhex("9848a007b9e0fe"), "the recorder's water fade")
    code = bytes([0xA5, 0xEB])                          # LDA RoomId
    for i, s in enumerate(drain):                       # CMP #screen / BEQ go
        code += bytes([0xC9, s, 0xF0, 4 * (len(drain) - 1 - i) + 1])
    code += bytes([0x60,                                # RTS (no fade here)
                   0x98, 0x48, 0xA0, 0x07,              # go: TYA / PHA / LDY #7 (the four bytes replaced)
                   0x4C, 0x0E, 0xFF])                   # JMP back
    cpu = space.alloc(rom, "fixed", code)
    rom[hook:hook + 4] = bytes([0x4C, cpu & 0xFF, cpu >> 8, 0xEA])
    return drain


# (owner 2026-12-02) with leveling on (its heart containers), the overworld's four take-any caves become a medium
# secret, two small secrets and a money making game (in an order the seed shuffles)
TAKE_ANY_SWAP = (0x21, 0x23, 0x23, 0x16)


SHOP_A, SHOP_C, POTION, SECRET_MED = 0x1D, 0x1F, 0x1A, 0x21


TRIMMED = {}                            # (the last build's trim_shops: {screen: (old kind, new kind)})


def trim_shops(rom: bytearray, quest: int, rng) -> tuple:
    """(owner 2026-12-11, Relics on) Shops A and C down to 3 each: one shop A cave becomes a medium secret, one shop
    C cave a potion shop (gambit.relics.place makes it the third relic shop). Their screens."""
    out = []
    TRIMMED.clear()
    for kind, to in ((SHOP_A, SECRET_MED), (SHOP_C, POTION)):
        caves = sorted(s for s in range(128) if rom[B + s] >> 2 == kind and ways_in(rom, s, quest, True))
        if len(caves) <= 3:
            out.append(None)
            continue
        s = rng.choice(caves)
        rom[B + s] = (rom[B + s] & 0x03) | (to << 2)
        TRIMMED[s] = (kind, to)
        out.append(s)
    return tuple(out)


# (owner 2026-12-12) Item Shop Decks: the shops down to A 3, B 2, C 2, D 1; the caves taken off: one door repair,
# the rest small and medium secrets (at least one of each when there are three or more)
SHOP_B, SHOP_D, DOOR_REPAIR, SECRET_SMALL = 0x1E, 0x20, 0x17, 0x23
DECK_SHOPS = {SHOP_A: 3, SHOP_B: 2, SHOP_C: 2, SHOP_D: 1}


def deck_shops(rom: bytearray, quest: int, rng) -> list:
    """(owner 2026-12-12, Item Shop Decks) Each shop kind down to DECK_SHOPS (after Relics' trim_shops); the caves
    taken off become one door repair, then small / medium secrets. Their screens."""
    gone = []
    for kind, keep in DECK_SHOPS.items():
        caves = sorted(s for s in range(128) if rom[B + s] >> 2 == kind and ways_in(rom, s, quest, True))
        rng.shuffle(caves)
        gone += [(s, kind) for s in caves[keep:]]
    rng.shuffle(gone)
    to = [DOOR_REPAIR] + ([SECRET_SMALL, SECRET_MED] if len(gone) > 2 else [])
    to += [rng.choice((SECRET_SMALL, SECRET_MED)) for _ in range(len(gone) - len(to))]
    for (s, kind), d in zip(gone, to):
        rom[B + s] = (rom[B + s] & 0x03) | (d << 2)
        TRIMMED[s] = (kind, d)
    return [s for s, _ in gone]


def swap_take_anys(rom: bytearray, quest: int, rng) -> dict:
    """The take-any caves (destination $11) the overworld's quest reaches -> TAKE_ANY_SWAP. Returns {screen: dest}."""
    screens = [s for s in range(128) if rom[B + s] >> 2 == 0x11 and ways_in(rom, s, quest, True)]
    assert len(screens) == len(TAKE_ANY_SWAP), [name(s) for s in screens]
    dests = list(TAKE_ANY_SWAP)
    rng.shuffle(dests)
    for s, dst in zip(screens, dests):
        rom[B + s] = (rom[B + s] & 0x03) | (dst << 2)
    return {name(s): dst for s, dst in zip(screens, dests)}


LARGE_SECRET, DOOR_REPAIR, LARGE_MIN = 0x22, 0x17, 4


def top_up_large(rom: bytearray, quest: int) -> list:
    """(owner 2026-12-07) The overworld's own caves, before the deal: with fewer than LARGE_MIN large secrets the quest
    reaches, door repairs become large secrets until it has them (the first ones by screen: the deal moves them all
    anyway) - the first quest one, the second two; the Gambit and Chaos overworlds have four. Returns the screens."""
    reach = [s for s in range(128) if ways_in(rom, s, quest, True)]
    large = [s for s in reach if rom[B + s] >> 2 == LARGE_SECRET]
    doors = [s for s in reach if rom[B + s] >> 2 == DOOR_REPAIR]
    out = doors[:max(0, LARGE_MIN - len(large))]
    for s in out:
        rom[B + s] = (rom[B + s] & 0x03) | (LARGE_SECRET << 2)
    return out


def deal_entrances(rom: bytearray, quest: int, rng) -> None:
    """(owner 2026-12-02) The overworld picks only the entrance screens: its dungeons and caves (its own counts) are
    dealt over them at random, but the wood sword cave stays at H8."""
    screens = [s for s in range(128) if ways_in(rom, s, quest, True)]
    h8 = screen("H8")
    keep = [s for s in screens if s == h8 and rom[B + s] >> 2 == 0x10]
    rest = [s for s in screens if s not in keep]
    dests = [rom[B + s] >> 2 for s in rest]
    rng.shuffle(dests)
    for s, d in zip(rest, dests):
        rom[B + s] = (rom[B + s] & 0x03) | (d << 2)


WOOD_SWORD = 0x10
ANY_ROAD = 0x14
ANY_ROAD_SCREENS = 0x19344              # (file) the overworld's level information + $34: the four Any road screens


# (2026-12-09, seed 830604917: A2's bomb wall shut) Coming out of an Any road, the game marks the screen's shortcut seen;
# its load (bank 5 CheckShortcut, $ABA4) then draws stairs at the screen's stair spot - a spot on a rock wall where no
# rock is to push writes a black square and clears the screen's tile object (its secret: the bomb wall dead, a hole
# elsewhere). That branch returns now: nothing drawn, the secret kept.
SHORTCUT_ROCK, SHORTCUT_ROCK_BYTES = 0xABAF, bytes.fromhex("a9008d2b05a90c850d")


# (owner 2026-12-09) every Any road screen whose way in isn't open (a door, the waterfall, stairs in sight): stairs
# Link comes out on, on a square he walks off the screen from. Arriving marks the screen's shortcut seen, and its load
# (bank 5 CheckShortcut) draws stairs at the screen's stair spot (table F bits 4-5): now on a gravestone too (the
# grave's BEQ out, $ABA2, to the stairs) and on a rock wall (a bomb wall's square: $ABAF's branch to the stairs).
# The square: a bush's, a bomb wall's, an Armos's, a push's own (a rock's, a grave's) - or, for the recorder, its own
# stairs' spot, a draining lake's a dry square at one of its corners.
SHORTCUT_GRAVE, SHORTCUT_GRAVE_BYTES = 0xABA2, bytes.fromhex("f017")
SHORTCUT_TO_STAIRS = ((0xAB9E, 0xF0), (0xABA6, 0xD0), (0xABAD, 0xF0))   # (0.251: CheckShortcut's other branches to
#  its stairs, $ABBC: now by $ABAF, the tile object cleared first)


OW_FOUND_TEST = 0xAB73                  # (bank 5, a screen's load: JSR $E6CE - its flags, then the 0x20 bit: found)
ROOM_FLAGS_AT = 0xE6CE                  # (the room's flags: ($00),Y, $EB's)


def boxed_pushes(rom: bytes, quest: int) -> list:
    """(2026-12-11, a level on H10) A push (bracelet or grave) whose stairs come up beside the pushed square, every
    other side of them solid: the quests' C4 and H10 diamonds. Once found, the game draws the stairs, puts the rock
    back and never lets it move again: the stairs boxed in. The screens."""
    out = []
    spots = list(rom[STAIR_SPOTS:STAIR_SPOTS + 4])
    for s in range(128):
        if not set(ways_in(rom, s, quest, True)) & {"bracelet", "grave"}:
            continue
        L = layout(rom, s)
        sp = spots[rom[F + s] >> 4 & 3]
        c, r = sp >> 4, (sp & 15) - 4
        if not (0 <= c < 16 and 0 <= r < 11) or L[c][r] in (SQ_ROCK, SQ_GRAVE):
            continue
        sides = [(c + dc, r + dr) for dc, dr in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= c + dc < 16 and 0 <= r + dr < 11]
        if not any(L[x][y] == GROUND for x, y in sides):
            out.append(s)
    return out


def push_again(rom: bytearray, quest: int) -> list:
    """(owner 2026-12-12: the rock stays, it moves every time) On boxed_pushes' screens, as each loads, its found bit
    ($20) off: the stairs under the game's own look again, the rock to push again. The screens."""
    from . import space
    from .asm import Asm
    boxed = boxed_pushes(rom, quest)
    if not boxed:
        return []
    at = R.off(5, OW_FOUND_TEST)
    R.expect(rom, at, bytes([0x20, ROOM_FLAGS_AT & 0xFF, ROOM_FLAGS_AT >> 8]), "a screen's found test")
    a = Asm(0)
    a.b(0xA5, 0xEB)
    for s in boxed:
        a.b(0xC9, s).br(0xF0, "c")
    a.abs(0x4C, ROOM_FLAGS_AT)
    a.label("c").abs(0x20, ROOM_FLAGS_AT).b(0x29, 0xDF, 0x91, 0x00, 0x60)
    org = space.best_fit(rom, ("bank5e", "bank5d", "bank5b"), {"push": a.bytes()})["push"]
    rom[at + 1:at + 3] = bytes([org & 0xFF, org >> 8])
    return boxed


def _leaves(rom: bytes, s: int):
    """The screen's squares (column, row) Link walks off the screen from."""
    rg = regions(rom, s)
    out = {r for side in rg.edges.values() for r in side.values() if r is not None}
    return {(c, r) for c in range(16) for r in range(11)
            if any(rg.positions.get((2 * r + dr, 2 * c + dc)) in out for dr in (0, 1) for dc in (0, 1))}


def road_squares(rom: bytes, s: int, quest: int) -> list:
    """The squares an Any road's stairs may go on, best first ([] : its own way out, nothing drawn)."""
    w = set(ways_in(rom, s, quest, True))
    if w & {"open", "waterfall", "stairs"}:
        return []
    L = layout(rom, s)
    walk = _leaves(rom, s)
    def near_walk(c, r):                # (stairs Link steps off onto a square he walks away from)
        return (c, r) in walk or any((c + dc, r + dr) in walk for dc, dr in ((0, 1), (-1, 0), (1, 0), (0, -1)))
    k = rom[F + s] >> 4 & 3
    own = rom[STAIR_SPOTS + k]
    own = (own >> 4, (own & 0x0F) - 4)
    out = []
    if "candle" in w:
        out += [(c, r) for c in range(16) for r in range(11) if L[c][r] == SQ_TREE]
    if "bomb" in w:
        out += [(c, r) for c in range(16) for r in range(11) if L[c][r] == SQ_BOMB]
    if "armos" in w:
        arm = list(rom[ARMOS_SCREENS:ARMOS_SCREENS + 14])
        col = arm[7 + arm.index(s)] >> 4 if s in arm[1:7] else None
        out += [(col, r) for r in range(11) if col is not None and L[col][r] == SQ_ARMOS]
    if "bracelet" in w:                 # (owner 2026-12-09: the push's own stairs' spot; in water, the rock's square)
        out += [own] + [(c, r) for c in range(16) for r in range(11) if L[c][r] == SQ_ROCK]
    if "grave" in w:
        out += [(c, r) for c in range(16) for r in range(11) if L[c][r] == SQ_GRAVE] + [own]
    if "recorder" in w:
        water = lambda c, r: 0 <= c < 16 and 0 <= r < 11 and (c, r) not in walk and L[c][r] not in (SQ_TREE, SQ_BOMB,
                                                                                                  SQ_ROCK, SQ_GRAVE)
        lake = water(6, 5) and not near_walk(6, 5)
        if not lake:
            out.append(own)             # (no lake to drain: its own stairs' spot)
        else:                           # (a draining lake: a dry square at a corner of it)
            seen, todo = {(6, 5)}, [(6, 5)]
            while todo:
                c, r = todo.pop()
                for dc, dr in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    n = (c + dc, r + dr)
                    if n not in seen and water(*n):
                        seen.add(n); todo.append(n)
            c0, c1 = min(c for c, _ in seen), max(c for c, _ in seen)
            r0, r1 = min(r for _, r in seen), max(r for _, r in seen)
            for cc, rr in ((c0 - 1, r1 + 1), (c1 + 1, r1 + 1), (c0 - 1, r0 - 1), (c1 + 1, r0 - 1),
                           (c0 - 1, r1), (c1 + 1, r1), (c0, r1 + 1), (c1, r1 + 1)):
                if (cc, rr) in walk and 1 <= rr <= 8:
                    out.append((cc, rr))
    if "bracelet" in w and 0 <= own[0] < 16 and 1 <= own[1] <= 8 and L[own[0]][own[1]] not in WATER_SQUARES:
        return [own]                    # (owner 2026-12-09: a push's own spot, even one only the bracelet reaches)
    raw = [p for p in dict.fromkeys(out) if p and p[0] is not None]
    # (a recorder screen hangs Link coming out of a cave on stairs in its own spot's column but not on that spot)
    fits = (lambda c, r: c != own[0] or (c, r) == own) if "recorder" in w else (lambda c, r: True)
    good = [p for p in raw if 1 <= p[1] <= 8 and near_walk(*p) and fits(*p)]
    if good or not raw:
        return good
    # (none Link walks off from - a bomb wall over a river, a recorder's spot in the sea: the nearest square he does)
    c0, r0 = raw[0]
    ground = [(c, r) for c, r in walk if 1 <= r <= 8 and 0 < c < 15 and fits(c, r)]
    return [min(ground, key=lambda p: (abs(p[0] - c0) + abs(p[1] - r0), p[1]))] if ground else []


def _own_spot(rom: bytes, s: int) -> tuple:
    v = rom[STAIR_SPOTS + (rom[F + s] >> 4 & 3)]
    return v >> 4, (v & 0x0F) - 4


def road_appear(rom: bytes, s: int, p: tuple, quest: int = 1):
    """(owner 2026-12-09) Where Link appears coming out of an Any road with stairs at p: beside them, on the side
    he can step back on from - a gravestone's or a bush's stairs from the left, the right or above (walking up he
    walks over them), any other's from below only - on ground he walks. A recorder screen: never in its own spot's
    column (coming out there hangs the game). None: no such square."""
    walk = {q for q in _leaves(rom, s) if 1 <= q[1] <= 8}
    L = layout(rom, s)
    c, r = p
    avoid = _own_spot(rom, s)[0] if "recorder" in ways_in(rom, s, quest, True) else None
    sides = ((-1, 0), (1, 0), (0, -1)) if L[c][r] in (SQ_TREE, SQ_GRAVE) else ((0, 1),)
    for dc, dr in sides:
        q = (c + dc, r + dr)
        if q in walk and q[0] != avoid:
            return q
    return None


def road_plan(rom: bytes, s: int, quest: int):
    """The square (column, row) of an Any road screen's stairs; () its own way out (nothing drawn); None: none.
    The first square from road_squares Link can step back onto from where he appears; a push's own spot whatever
    (the bracelet's way); else the nearest plain ground square with ground below it."""
    sq = road_squares(rom, s, quest)
    if not sq:
        return () if set(ways_in(rom, s, quest, True)) & {"open", "waterfall", "stairs"} else None
    for p in sq:
        if road_appear(rom, s, p, quest):
            return p
    if "bracelet" in ways_in(rom, s, quest, True) and sq[0] == _own_spot(rom, s):
        return sq[0]
    L = layout(rom, s)
    walk = {q for q in _leaves(rom, s) if 1 <= q[1] <= 8}
    c0, r0 = sq[0]
    ground = [q for q in walk if 0 < q[0] < 15 and L[q[0]][q[1]] not in (SQ_TREE, SQ_GRAVE)
              and road_appear(rom, s, q, quest)]
    return min(ground, key=lambda q: (abs(q[0] - c0) + abs(q[1] - r0), q[1])) if ground else sq[0]


# (owner 2026-12-09) the Any roads' own stairs positions: CheckShortcut's JSR GetShortcutOrItemXY ($AB82, WRAM $718A,
# the four shared stair spots - the pushes' and the coast's own) becomes JSR ROAD_XY (bank 5): the room's place in
# the Any road list (WRAM $6BB2, LevelInfo + $34) picks its own position from ROAD_TAB (column << 4 | row + 4; 0:
# nothing drawn - out of CheckShortcut too); a room not on the list, the game's.
ROAD_XY_AT, ROAD_XY_BYTES, GET_XY, ROAD_LIST = 0xAB82, bytes.fromhex("208a71"), 0x718A, 0x6BB2


def _road_xy(org: int, tab: list):
    from .asm import Asm
    a = Asm(org)
    a.label("rxy").b(0xA0, 0x03)
    a.label("rx_l").abs(0xB9, ROAD_LIST).b(0xC5, 0xEB).br(0xF0, "rx_f").b(0x88).br(0x10, "rx_l").abs(0x4C, GET_XY)
    a.label("rx_f").abs(0xB9, "tab").br(0xD0, "rx_d").b(0x68, 0x68, 0x60)      # (0: nothing - CheckShortcut out)
    a.label("rx_d").b(0x48, 0x29, 0x0F, 0x0A, 0x0A, 0x0A, 0x0A, 0xA8, 0x68, 0x29, 0xF0, 0x60)
    a.label("tab").b(*tab)
    return a


# Mode 4's step 1 (LDA $E9 / BMI past it / JSR the walk out, $AC16: carry when done) becomes JSR ROAD_STILL: on a
# room of the Any road list (not the start screen) done at once (carry) - no walk; else as it was.
ROAD_STILL_AT, ROAD_STILL_BYTES, WALK_OUT = 0x8782, bytes.fromhex("a5e930052016ac"), 0xAC16


def _road_still(org: int):
    from .asm import Asm
    a = Asm(org)
    a.label("rst").b(0xA0, 0x03)
    a.label("rs_l").abs(0xB9, ROAD_LIST).b(0xC5, 0xEB).br(0xF0, "rs_f").b(0x88).br(0x10, "rs_l")
    a.label("rs_o").b(0xA5, 0xE9).br(0x30, "rs_d").abs(0x4C, WALK_OUT)
    a.label("rs_f").b(0xA5, 0xEB).abs(0xCD, 0x6BAD).br(0xF0, "rs_o")
    a.label("rs_d").b(0x38, 0x60)
    return a


# (owner 2026-12-09) Out of an Any road: mode 4's first step puts Link at the exit (ADC #$4D / STA $84, $87FE);
# JSR ROAD_DOOR puts him where he appears on a room of the Any road list (a door's a square below the doorway - the
# exit itself stays the doorway: going in, Link walks to it), whatever way he went in; ROAD_STILL: no walk out.
ROAD_DOOR_AT, ROAD_DOOR_BYTES = 0x87FE, bytes.fromhex("694d8584")


def _road_door(org: int, tab: list):
    from .asm import Asm
    a = Asm(org)
    a.label("rdo").b(0x69, 0x4D, 0x85, 0x84, 0xA0, 0x03)
    a.label("rd_l").abs(0xB9, ROAD_LIST).b(0xC5, 0xEB).br(0xF0, "rd_f").b(0x88).br(0x10, "rd_l")
    a.label("rd_x").b(0xA5, 0x84, 0x60)
    a.label("rd_f").b(0xA5, 0xEB).abs(0xCD, 0x6BAD).br(0xF0, "rd_x")
    a.abs(0xB9, "tab").b(0x85, 0x00, 0xA4, 0xEB)
    a.abs(0xB9, 0x6AFE).b(0x29, 0x07, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x00, 0x85, 0x84)
    a.b(0xA9, 0x00, 0x85, 0x65)                         # ($65 not the stairs tile: no rising out of stairs)
    a.b(0xA5, 0x84, 0x60)
    a.label("tab").b(*tab)
    return a


def _install_road_appear(rom: bytearray, tab: list) -> None:
    o = R.off(5, ROAD_DOOR_AT)
    if rom[o:o + 4] == ROAD_DOOR_BYTES:
        from . import space
        size = len(_road_door(0x8000, tab).bytes())
        at = space.best_fit(rom, ("bank5e", "bank5d", "bank5b"), {"rdo": bytes(size)})["rdo"]
        rom[R.off(5, at):R.off(5, at) + size] = _road_door(at, tab).bytes()
        rom[o:o + 4] = bytes([0x20, at & 0xFF, at >> 8, 0xEA])
    else:                               # (made already: its table again)
        at = rom[o + 1] | rom[o + 2] << 8
        t = _road_door(at, tab).labels["tab"]
        rom[R.off(5, t):R.off(5, t) + 4] = bytes(tab)
    o = R.off(5, ROAD_STILL_AT)
    if rom[o:o + 7] == ROAD_STILL_BYTES:
        from . import space
        size = len(_road_still(0x8000).bytes())
        at = space.best_fit(rom, ("bank5e", "bank5d", "bank5b"), {"rst": bytes(size)})["rst"]
        rom[R.off(5, at):R.off(5, at) + size] = _road_still(at).bytes()
        rom[o:o + 7] = bytes([0x20, at & 0xFF, at >> 8, 0xEA, 0xEA, 0xEA, 0xEA])


def _install_road_xy(rom: bytearray, tab: list) -> None:
    o = R.off(5, ROAD_XY_AT)
    if rom[o:o + 3] == ROAD_XY_BYTES:
        from . import space
        size = len(_road_xy(0x8000, tab).bytes())
        at = space.best_fit(rom, ("bank5e", "bank5d", "bank5b"), {"rxy": bytes(size)})["rxy"]
        code = _road_xy(at, tab)
        rom[R.off(5, at):R.off(5, at) + size] = code.bytes()
        rom[o:o + 3] = bytes([0x20, at & 0xFF, at >> 8])
    else:                               # (made already: its table again)
        at = rom[o + 1] | rom[o + 2] << 8
        t = _road_xy(at, tab).labels["tab"]
        rom[R.off(5, t):R.off(5, t) + 4] = bytes(tab)


def fix_any_roads(rom: bytearray, quest: int) -> list:
    """(2026-12-02) The overworld's table of the Any road screens, from where the caves are now. Taking a stair in
    an Any road, the game looks for its screen in the table (with no end): a cave dealt off the table froze it.
    Then each one's stairs (any_road_stairs); an Any road whose stairs have no spot on its screen changes places
    with a plain cave behind a door (a shop, a secret, door repair, the money game). Returns the screens."""
    def roads():
        return [s for s in range(128) if rom[B + s] >> 2 == ANY_ROAD and ways_in(rom, s, quest, True)]
    def stairs(s):
        w = set(ways_in(rom, s, quest, True))
        return bool(w & {"candle", "recorder"}) and not w & {"bomb", "open", "waterfall", "armos", "grave", "bracelet"}

    def safe(s):                        # (2026-12-08) Link can walk off the screen from where he comes out: below a
        if "recorder" in ways_in(rom, s, quest, True):   #  door or a bomb wall, or beside the stairs (B10's bomb wall
            return False                                 #  over water stranded him); never a recorder screen (C15's
        rg = regions(rom, s)                             #  stairs on the beach froze the game coming out of one)
        leaves = {r for side in rg.edges.values() for r in side.values() if r is not None}
        ex, ey = rom[A + s] >> 4, rom[F + s] & 7
        return any(rg.positions.get((2 * (ey + d) + 1, 2 * ex)) in leaves for d in (1, 2))
    for _ in range(16):
        rs = roads()
        assert len(rs) == 4, [name(s) for s in rs]
        used = {rom[F + s] >> 4 & 3 for s in range(128) if (s in rs or rom[B + s] >> 2) and
                set(ways_in(rom, s, quest, True)) & {"grave", "bracelet"}} | {rom[F + COAST] >> 4 & 3}
        plans, bad = {}, None
        for s in rs:                    # (owner 2026-12-09: stairs on every Any road but the open ones)
            p = road_plan(rom, s, quest)
            if p is None or p == () and not safe(s):
                bad = s
                break
            plans[s] = p
        if bad is None:
            break
        doors = [t for t in range(128) if rom[B + t] >> 2 in PLAIN_CAVES and
                 set(ways_in(rom, t, quest, True)) & {"open"} and safe(t)]
        assert doors, "Any roads: no cave to change places with"
        t = doors[0]
        rom[B + bad], rom[B + t] = rom[B + bad] & 3 | rom[B + t] & 0xFC, rom[B + t] & 3 | rom[B + bad] & 0xFC
    else:
        raise AssertionError("Any roads: no stairs")
    from . import rom as R
    o = R.off(5, SHORTCUT_ROCK)
    if rom[o:o + len(SHORTCUT_ROCK_BYTES)] == SHORTCUT_ROCK_BYTES:
        # (owner 2026-12-09: a rock wall - a bomb wall's - the stairs) (0.251: every way to the stairs comes here
        #  first and clears the screen's tile object, $052B - its pushable block: a gravestone drawn as stairs was
        #  still there to push, Link's way down blocked till it slid off; ThePirateSheep / owner 2026-12-09, seed
        #  998235580's C2; CheckShortcut runs after the layout set it)
        rom[o:o + 8] = bytes([0xA9, 0x00, 0x8D, 0x2B, 0x05, 0x4C, 0xBC, 0xAB])
        for at, op in SHORTCUT_TO_STAIRS:                # (the armos', the not-a-rock's, the pushable rock's)
            if rom[R.off(5, at)] == op:
                rom[R.off(5, at) + 1] = SHORTCUT_ROCK - (at + 2)
    o = R.off(5, SHORTCUT_GRAVE)
    if rom[o:o + 2] == SHORTCUT_GRAVE_BYTES:
        rom[o + 1] = SHORTCUT_ROCK - (SHORTCUT_GRAVE + 2)    # (a gravestone: the stairs too, not out - by the rock
        #  wall's, above)
    rom[ANY_ROAD_SCREENS:ANY_ROAD_SCREENS + 4] = bytes(rs)
    for s, p in plans.items():
        if p:                           # (Link comes out beside the stairs: they are for going back in)
            q = road_appear(rom, s, p, quest)
            if q is None:               # (a push's stairs the bracelet alone reaches: the nearest ground to them)
                walk = {w for w in _leaves(rom, s) if 1 <= w[1] <= 8 and w != p}
                q = min(walk, key=lambda w: (abs(w[0] - p[0]) + abs(w[1] - p[1]), w[1])) if walk else p
            rom[A + s] = q[0] << 4 | rom[A + s] & 0x0F
            rom[F + s] = rom[F + s] & 0xF8 | (q[1] - 1)
    _install_road_xy(rom, [p[0] << 4 | (p[1] + 4) if p else 0 for p in (plans[s] for s in rs)])
    _install_road_appear(rom, [0x4D if plans[s] else 0x5D for s in rs])   # (a doorway's: a square below it)
    return rs


COAST = 0x5F                            # the coast's heart container: its place is a stair spot too
PLAIN_CAVES = (0x16, 0x17, 0x1D, 0x1E, 0x1F, 0x20, 0x21, 0x22, 0x23)


def any_road_stairs(rom: bytes, s: int, used: set, bush: bool = True):
    """(owner 2026-12-02) Coming out of an Any road on a screen whose way in is stairs (a bush, the recorder; a push's
    stairs have their spot already), the game draws the stairs at one of the overworld's four stair spots
    (LevelInfo $29-$2C, the screen's table F bits 4-5), not at the secret's square: on the quests' own Any road
    screens they are the same; dealt elsewhere, the stairs came up in water (E7, E9). The screen's spot: one on its
    secret's square; else a spot no push, the coast or another Any road needs, moved there; else the nearest spot on
    plain ground (Link coming out beside it). Returns (spot, its value, Link's exit column and row or None), None:
    no spot."""
    L = layout(rom, s)
    vals = list(rom[STAIR_SPOTS:STAIR_SPOTS + 4])
    spots = [(v >> 4, (v & 0x0F) - 4) for v in vals]
    secret = [(c, r) for c in range(16) for r in range(11) if L[c][r] == SQ_TREE] if bush else []
    sc, sr = secret[0] if secret else (6, 5)            # (the recorder's stairs' square: its lake stays till played)
    def beside(c, r):
        for dc, dr in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            x, y = c + dc, r + dr
            if 0 <= x < 16 and 1 <= y <= 8 and L[x][y] == 0x0E:
                return x, y
        return None
    ground = [(c, r) for c in range(16) for r in range(1, 9) if L[c][r] == 0x0E and beside(c, r)]
    near = lambda p: abs(p[0] - sc) + abs(p[1] - sr)
    k = next((k for k, p in enumerate(spots) if p in secret), None)
    if k is not None:
        return k, vals[k], None, None
    free = [k for k in range(4) if k not in used]
    if free and secret:
        return free[0], sc << 4 | (sr + 4), None, None
    if free and ground:
        c, r = min(ground, key=near)
        return (free[0], c << 4 | (r + 4)) + beside(c, r)
    good = [k for k, p in enumerate(spots) if p in ground]
    if not good:
        return None
    k = min(good, key=lambda k: near(spots[k]))
    return (k, vals[k]) + beside(*spots[k])


def open_from_start(rom: bytes, s: int, quest: int) -> bool:
    """The screen's entrance needs nothing: an open door, an Armos's stairs or the waterfall."""
    return bool(set(ways_in(rom, s, quest)) & {"open", "armos", "waterfall"})


ARMOS_HOME = 0x24                       # C5: the item's Armos in both quests
ARMOS_SWAPS = (0, 2, 4, 5, 6)           # ZORA's OW-CAVE-05: the table places the item may go to (C5, B13, D5, D14,
                                        #  E15; not A12 or C3, whose caves have an open door too)


def shuffle_armos(rom: bytearray, quest: int, rng) -> tuple:
    """(owner 2026-12-03: ZORA's Shuffle Armos, B13, always) The item under the secret Armos moves: the table's entry
    0 (bank 4 $8CB2: seven screens, then their Xs; entry 0 hides the item) changes places with one of ARMOS_SWAPS,
    each of the two at a random Armos of its screen. The item's new screen's stairs (its cave) move to C5 (owner
    2026-12-01: "C5 ... gets a stair under an Armos when the Armos spots are changed"), which comes out as ZORA's
    does (exit X 4, row 3, in both quests). Before the deal, so the deal deals C5's cave too. Returns (the item's
    screen, its X)."""
    arm = list(rom[ARMOS_SCREENS:ARMOS_SCREENS + 14])
    assert arm[0] == ARMOS_HOME, hex(arm[0])
    cols = lambda s: [c for c in range(16) if layout(rom, s)[c][4] == SQ_ARMOS]     # (the game's: Y $80, row 4)
    ok = [k for k in ARMOS_SWAPS if cols(arm[k])]
    k = ok[rng.randrange(len(ok))]
    arm[0], arm[k] = arm[k], arm[0]
    arm[7], arm[7 + k] = arm[7 + k], arm[7]
    for i in {0, k}:
        arm[7 + i] = rng.choice(cols(arm[i])) << 4
    rom[ARMOS_SCREENS:ARMOS_SCREENS + 14] = bytes(arm)
    a = arm[0]
    if a != ARMOS_HOME:                 # (A's cave to C5; A keeps none)
        rom[B + ARMOS_HOME] = rom[B + ARMOS_HOME] & 0x03 | rom[B + a] & 0xFC
        rom[B + a] &= 0x03
        rom[A + ARMOS_HOME] = 0x40 | rom[A + ARMOS_HOME] & 0x0F
        rom[F + ARMOS_HOME] = 0x03      # (both quests, stair spot 0, no monsters from the sides, row 3)
    return a, arm[7]


def shuffle_wood_sword(rom: bytearray, quest: int, rng, keep_levels: bool = False) -> int:
    """(owner 2026-12-02, as Legend of Link's) Wood sword shuffle: the wood sword cave changes places with a random
    entrance that is open from the start (Armos stairs included) and that Link walks to from H8 (no ladder or raft);
    what was there goes to the wood sword's old screen.
    Returns the wood sword's screen."""
    wood = [s for s in range(128) if rom[B + s] >> 2 == WOOD_SWORD and ways_in(rom, s, quest, True)]
    assert len(wood) == 1, [name(s) for s in wood]
    w = wood[0]
    wk = walk(rom)
    home = reach(wk, start_node(wk, H8, 8))
    spots = [s for s in range(128) if s != w and ways_in(rom, s, quest, True) and open_from_start(rom, s, quest)
             and entrance_nodes(rom, wk, s) & home and not (keep_levels and 1 <= rom[B + s] >> 2 <= 9)]
    t = rng.choice(spots)
    dw, dt = rom[B + w] >> 2, rom[B + t] >> 2
    rom[B + w] = (rom[B + w] & 0x03) | (dt << 2)
    rom[B + t] = (rom[B + t] & 0x03) | (dw << 2)
    return t


RECORDER_PREV = 0x6020                  # (file) bank 1 $A010: per level 1-8, the screen the whirlwind scrolls in from
RECORDER_Y = 0x6129                     # (file) bank 1 $A119: per level 1-8, the Y it sets Link down at (X $80)
RECORDER_COLUMN = 16                    # X $80: his left foot's tile
RECORDER_BELOW = {0x0E: 0x1E}           # (owner 2026-12-05) a level at A15: the whirlwind sets Link down at B15


def _secret_nodes(rom: bytes, w: dict, s: int) -> set:
    """The (screen, region)s beside the screen's entrance square, whatever opens it (a bomb wall, a bush, a rock, a
    grave, an open door, an Armos)."""
    rg = w["regions"][s]
    out = set(entrance_nodes(rom, w, s))
    for c, squares in enumerate(layout(rom, s)):
        for r, sq in enumerate(squares):
            if sq in (SQ_BOMB, SQ_TREE, SQ_ROCK, SQ_GRAVE):
                for dr in range(2 * r - 1, 2 * r + 4):
                    for dc in range(2 * c - 2, 2 * c + 3):
                        if (dr, dc) in rg.positions:
                            out.add((s, rg.positions[(dr, dc)]))
    return out


def fix_recorder(rom: bytearray, quest: int, w: dict = None) -> dict:
    """(2026-12-02) The recorder's whirlwind takes Link to levels 1-8 where the deal put them: it scrolls in from the
    screen before (screen - 1) and sets him down at X $80, Y = 16 * row + 13: the game's row if he can stand there
    and walk to the entrance (or, when the model has no way to it, off the screen), else the nearest such row. A level
    at A15 (RECORDER_BELOW): B15 instead, the row one he can walk to it from. Returns {level: (screen, row)}."""
    w = w or walk(rom)
    out = {}
    for lv in range(1, 9):
        at = [s for s in range(128) if rom[B + s] >> 2 == lv and ways_in(rom, s, quest, True)]
        assert len(at) == 1, (lv, [name(s) for s in at])
        s = at[0]
        d = RECORDER_BELOW.get(s, s)                   # (the screen he's set down on)
        rg = w["regions"][d]
        target = _secret_nodes(rom, w, s)
        leaves = {r for side in rg.edges.values() for r in side.values() if r is not None}
        want = (rom[RECORDER_Y + lv - 1] - 13) // 16
        def ok(row, need_target):
            r = rg.positions.get((2 * (row - 3) + 1, RECORDER_COLUMN))
            if r is None:
                return False
            return bool(reach(w, (d, r)) & target) if need_target else r in leaves
        rows = sorted(range(3, 14), key=lambda r: (abs(r - want), r))
        row = next((r for r in rows if ok(r, True)), None) if target else None
        if row is None:
            row = next((r for r in rows if ok(r, False)), want)
        rom[RECORDER_PREV + lv - 1] = (d - 1) & 0xFF
        rom[RECORDER_Y + lv - 1] = (16 * row + 13) & 0xFF
        out[lv] = (d, row)
    return out


def wood_sword_screen(rom: bytes, quest: int) -> int:
    return next(s for s in range(128) if rom[B + s] >> 2 == WOOD_SWORD and ways_in(rom, s, quest, True))


# Start screen (owner 2026-12-02, as Legend of Link's and ZORA's): normal (H8), easy (one of ZORA's 51 start screens),
# full (one of its 90) or wood (the wood sword cave's screen; on a screen with no room to start, the screen below).
STARTS = ("normal", "easy", "full", "wood", "level9")   # (owner 2026-12-08: Level 9's screen)
LEVELINFO = 0x19310                     # (file) the overworld's LevelInfo
START_Y, START_SCREEN = LEVELINFO + 0x28, LEVELINFO + 0x2F
H8 = 0x77
START_SCREENS = (
    24, 28, 29, 39, 40, 41, 43, 44, 45, 58, 59, 61, 66, 70, 71, 72, 73, 74, 75,
    77, 78, 81, 83, 86, 88, 91, 94, 96, 99, 100, 102, 103, 104, 106, 107, 108,
    109, 110, 111, 112, 113, 114, 116, 117, 118, 119, 120, 121, 123, 124, 125)
FULL_START_SCREENS = (
    0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22,
    24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 41, 43, 44,
    45, 48, 49, 51, 52, 55, 58, 59, 60, 61, 66, 68, 70, 71, 72, 73, 74, 75, 77,
    78, 81, 83, 86, 88, 91, 94, 96, 99, 100, 102, 103, 104, 106, 107, 108, 109,
    110, 111, 112, 113, 114, 116, 117, 118, 119, 120, 121, 123, 124, 125)
REDIRECTED = (14, 35, 47, 69, 98)       # (ZORA) a wood sword cave here: start on the screen below
START_ROWS = {9: 7, 10: 10, 11: 10, 16: 7, 17: 7, 44: 10, 57: 10, 60: 10, 66: 10, 67: 10, 82: 5, 92: 5,
              109: 5, 110: 7, 114: 5, 117: 7, 118: 7, 121: 7}
START_COLUMN = 15                       # Link's X $78: his left foot's tile


def _zora():
    import os
    import sys
    z = os.environ.get("ZORA_PATH", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))), "zora"))   # (the page's: /g/zora, as gambit.dungeons)
    if z not in sys.path:
        sys.path.insert(0, z)
    from zora.rom.vanilla_overworld import walkability
    return walkability


def regions(rom: bytes, s: int):
    """ZORA's walkable regions of the screen as this ROM draws it (its own layouts: the second quest's too)."""
    W = _zora()
    from zora.rom.vanilla_overworld.layouts import square_tiles
    tiles = [[0] * W.COLUMNS for _ in range(W.ROWS)]
    for col, squares in enumerate(layout(rom, s)):
        for row, sq in enumerate(squares):
            tl, bl, tr, br = square_tiles(bytes(rom), sq)
            tiles[2 * row][2 * col], tiles[2 * row + 1][2 * col] = tl, bl
            tiles[2 * row][2 * col + 1], tiles[2 * row + 1][2 * col + 1] = tr, br
    if s == W.FALSE_WALL_SCREEN:
        for row in W.FALSE_WALL_ROWS:
            for col in W.FALSE_WALL_COLUMNS:
                tiles[row][col] = W.OPEN_TILE
    return W.screen_regions(tiles, False)


def walk(rom: bytes) -> dict:
    """Every screen's regions and where Link walks between them (on foot: no ladder, raft or recorder)."""
    W = _zora()
    regs = {s: regions(rom, s) for s in range(128)}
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


def reach(w: dict, start: tuple) -> set:
    """The (screen, region)s Link walks to from one."""
    seen, todo = {start}, [start]
    while todo:
        for n in w["exits"].get(todo.pop(), ()):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    return seen


def entrance_nodes(rom: bytes, w: dict, s: int) -> set:
    """The (screen, region)s Link walks into the screen's entrance from: by an open door's square, beside an Armos
    of the Armos column, or anywhere on the waterfall's screen."""
    rg = w["regions"][s]
    if s == WATERFALL:
        return {(s, r) for r in range(rg.count)}
    lay = layout(rom, s)
    arm = list(rom[ARMOS_SCREENS:ARMOS_SCREENS + 14])
    armos_col = arm[7 + arm.index(s)] >> 4 if s in arm[1:7] else None
    out = set()
    for c, squares in enumerate(lay):
        for r, sq in enumerate(squares):
            if sq in (SQ_OPEN, SQ_GRAVE) or (sq == SQ_ARMOS and c == armos_col):   # (a gravestone: Link pushes it)
                for dr in range(2 * r - 1, 2 * r + 4):
                    for dc in range(2 * c - 2, 2 * c + 3):
                        if (dr, dc) in rg.positions:
                            out.add((s, rg.positions[(dr, dc)]))
    return out


def start_node(w: dict, s: int, row: int) -> tuple:
    return s, w["regions"][s].positions.get((2 * (row - 3) + 1, START_COLUMN))


def start_row(rom: bytes, s: int, w: dict = None, target: set = None):
    """The row (Y = 16 * row + 13) Link can start at on the screen as this ROM draws it: ZORA's row if he can stand
    there and walk off the screen from it (and, given a target, walk to one of its (screen, region)s), else the
    nearest such row; None: nowhere in his column."""
    rg = w["regions"][s] if w else regions(rom, s)
    leaves = {r for side in rg.edges.values() for r in side.values() if r is not None}
    want = START_ROWS.get(s, 8)
    for row in sorted(range(3, 14), key=lambda r: (abs(r - want), r)):
        r = rg.positions.get((2 * (row - 3) + 1, START_COLUMN))
        if r is not None and r in leaves and (target is None or reach(w, (s, r)) & target):
            return row
    return None


def pick_start(rom: bytes, start: str, quest: int, rng) -> tuple:
    """(screen, row) for the start option: a screen Link can start on and walk to the wood sword cave from."""
    if start == "normal":
        return H8, 8
    w = walk(rom)
    wood = wood_sword_screen(rom, quest)
    target = entrance_nodes(rom, w, wood)
    if start == "level9":                       # (owner 2026-12-08) on Level 9's screen (H8 if he can't start there)
        for s9 in [s for s in range(128) if rom[B + s] >> 2 == 9 and ways_in(rom, s, quest, True)]:
            for t in ((s9 + 16,) if s9 in REDIRECTED else (s9, s9 + 16)):
                if t < 128 and start_row(rom, t, w, target) is not None:
                    return t, start_row(rom, t, w, target)
        return H8, 8
    if start == "wood":
        for t in ((wood + 16,) if wood in REDIRECTED else (wood, wood + 16)):
            if t < 128 and start_row(rom, t, w, target) is not None:
                return t, start_row(rom, t, w, target)
        return H8, 8
    pool = [s for s in (START_SCREENS if start == "easy" else FULL_START_SCREENS)
            if start_row(rom, s, w, target) is not None]
    s = rng.choice(pool)
    return s, start_row(rom, s, w, target)


def set_start(rom: bytearray, s: int, row: int) -> None:
    """The start screen and Link's start Y; the start screen's monsters change places with H8's, then the start
    screen has no enemies (no monsters, no Zora)."""
    assert rom[START_SCREEN] == H8, hex(rom[START_SCREEN])
    rom[START_SCREEN] = s
    rom[START_Y] = (16 * row + 13) & 0xFF
    if s == H8:
        return
    rom[C + s], rom[C + H8] = rom[C + H8], rom[C + s]
    bs, bh = rom[D + s] & 0x80, rom[D + H8] & 0x80
    rom[D + s] = (rom[D + s] & 0x7F) | bh
    rom[D + H8] = (rom[D + H8] & 0x7F) | bs
    rom[C + s] = 0
    rom[D + s] &= 0x7F
    rom[A + s] &= 0xF7
