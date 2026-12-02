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
WATER_SQUARES = (0x05, 0x06, 0x07, 0x08, 0x09)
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


def ways_in(rom: bytes, s: int, quest: int, recorder_all: bool = False) -> list:
    """How the screen's entrance is reached in a quest (1 or 2): any of open, waterfall, bomb, candle, bracelet
    (a rock to push), grave (a gravestone to push), armos, recorder. Empty: no entrance."""
    q = rom[F + s] >> 6
    if not rom[B + s] >> 2 or q not in (0, quest):
        return []
    sq = {x for col in layout(rom, s) for x in col}
    out = [k for k, v in (("open", SQ_OPEN), ("bomb", SQ_BOMB), ("candle", SQ_TREE), ("bracelet", SQ_ROCK),
                          ("grave", SQ_GRAVE)) if v in sq]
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
            f.add(GAMBIT)
        if name(s) in OPEN or name(s) in BRACELET or name(s) in RECORDER or name(s) in BOMB or \
                name(s) in REWORKED:  # (owner 2026-12-02) the open and bracelet screens: Gambit's too
            f.add(GAMBIT)
        out[s] = frozenset(f)
    return out


PLAIN = {SQ_BOMB: 0x1B, SQ_TREE: 0x19, SQ_ROCK: 0x13, SQ_GRAVE: 0x14}     # a secret's square -> its plain look


def palette_at(rom, s: int, col: int, row: int) -> int:
    """A square's palette: the border's (2 squares wide: table A bits 0-1) or the inside's (table B's)."""
    ring = col < 2 or col > 13 or row < 2 or row > 8
    return rom[(A if ring else B) + s] & 3


def marks(rom, quest: int = 0) -> list:
    """The secrets that need an item: (screen, column, row, icon, the square's plain look). quest 0: the Gambit
    overworld; 1 / 2: a quest's. A green bush needs the red candle (the candle rule, every overworld)."""
    out = []
    for s in range(128):
        w = ways_in(rom, s, quest or 1, recorder_all=not quest)
        if not w:
            continue
        L = layout(rom, s)
        for k, sq, icon in (("bomb", SQ_BOMB, "bomb"), ("candle", SQ_TREE, None), ("bracelet", SQ_ROCK, "bracelet")):
            if k in w:
                for c in range(16):
                    for r in range(11):
                        if L[c][r] == sq:
                            ic = icon or ("red candle" if palette_at(rom, s, c, r) == 2 else "blue candle")
                            out.append((s, c, r, ic, PLAIN[sq]))
        if "recorder" in w:
            out.append((s, 6, 5, "recorder", L[6][5]))
    return out


def brown_and_candles(rom: bytearray) -> None:
    """(Owner 2026-12-02: every overworld, the quests' too) the brown screens (INNER_PALETTE, BORDER_PALETTE) and
    the candle rule (the blue burns only brown and white bushes)."""
    for n, p in INNER_PALETTE.items():
        rom[B + screen(n)] = rom[B + screen(n)] & 0xFC | p
    for n, p in BORDER_PALETTE.items():
        rom[A + screen(n)] = rom[A + screen(n)] & 0xFC | p
    candle_rule(rom)


def gambit_base(rom: bytearray, markers: str = "none") -> None:
    """Change a vanilla ROM's overworld into the Gambit overworld's base (see the module's text); markers: the
    item markers' mode (gambit.markers)."""
    check(rom)
    fl = flags(bytes(rom))
    for o, v in zip(Q2_OFFSETS, Q2_VALUES):         # the second quest's writes, but the first-quest screens'
        if o % 0x80 not in FIRST_QUEST_SCREENS:
            rom[B + o] = v
    for t, s, v in Q2_WRITES:
        if s not in FIRST_QUEST_SCREENS:
            rom[t + s] = v
    for s in NO_SECRET:
        rom[B + s] &= 0x03                          # no destination: no entrance
    for s in range(128):                            # every secret on in either quest (the first-quest screens: as the first)
        if s in FIRST_QUEST_SCREENS and rom[F + s] >> 6 == 2:
            continue
        rom[F + s] &= 0x3F
    from . import columns
    for n, (kind, col, row, dst) in list(DESIGNED.items()) + [(n, d + (None,)) for n, d in REWORKED.items()]:
        s = screen(n)
        if dst is not None:                             # a new entrance (a reworked one keeps its own)
            assert not rom[B + s] >> 2, n
            rom[B + s] = dst << 2 | rom[B + s] & 3      # where it leads (until the seed deals the entrances)
        if kind == "recorder":                          # (col, row): where Link comes back out
            ex, ey = col, row
        else:                                           # (col, row): the secret's square; Link comes out on it
            square = {"bomb": SQ_BOMB, "candle": SQ_TREE, "bracelet": SQ_ROCK, "grave": SQ_GRAVE,
                      "open": SQ_OPEN}[kind]
            paint(rom, s, [(col, row, square)] + PAINT.get(n, []))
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
        rom[A + s] = ex << 4 | rom[A + s] & 0x0F
        rom[F + s] = rom[F + s] & 0xF8 | ey
        if kind in ("grave", "bracelet"):               # a push's stairs: one of the level's 4 spots (F bits 4-5)
            spots = list(rom[STAIR_SPOTS:STAIR_SPOTS + 4])
            assert col << 4 | 4 + row in spots, (n, "no stair spot there", [hex(x) for x in spots])
            rom[F + s] = rom[F + s] & 0xCF | spots.index(col << 4 | 4 + row) << 4
    for s in range(128):                            # the dungeons: where DUNGEONS puts them
        if 1 <= rom[B + s] >> 2 <= 9:
            rom[B + s] = TAKE_ANY << 2 | rom[B + s] & 3
    for level, n in DUNGEONS.items():
        assert rom[B + screen(n)] >> 2, (n, "no entrance for a dungeon")
        rom[B + screen(n)] = level << 2 | rom[B + screen(n)] & 3
    placed = set(DUNGEONS.values()) | {n for ns in CAVES.values() for n in ns}
    for s in range(128):
        if rom[B + s] >> 2 and name(s) not in placed:
            rom[B + s] = PLACEHOLDER << 2 | rom[B + s] & 3
    for dest, names in CAVES.items():
        for n in names:
            assert rom[B + screen(n)] >> 2 and n not in DUNGEONS.values(), n
            rom[B + screen(n)] = dest << 2 | rom[B + screen(n)] & 3
    brown_and_candles(rom)
    for n in NO_ZORA:
        rom[A + screen(n)] &= 0xF7
    # (owner 2026-12-02) only the 75 gambit screens have a way in: every other screen's entrance goes, and its
    # secret's square looks as the plain one (a bomb wall rock, a bush, a boulder, a grave); off the recorder's list
    gone = [s for s in range(128) if rom[B + s] >> 2 and GAMBIT not in fl[s]]
    for s in gone:
        L = layout(rom, s)
        sq = [(c, r, PLAIN[L[c][r]]) for c in range(16) for r in range(11) if L[c][r] in PLAIN]
        assert not any(L[c][r] in (SQ_OPEN, SQ_ARMOS) for c in range(16) for r in range(11)) or s not in [
            screen(n) for n in OPEN], name(s)
        sharers = [x for x in range(128) if rom[D + x] & 0x7F == rom[D + s] & 0x7F]
        if sq:
            assert all(x in gone for x in sharers), (name(s), "shares a layout with a gambit screen")
            paint(rom, s, sq, shared=True)
        rom[B + s] &= 0x03
    quiet_graves(rom, [(screen(n), d[1], d[2]) for n, d in list(DESIGNED.items()) + list(REWORKED.items())
                       if d[0] == "grave"])
    recorder(rom, tuple(s for s in RECORDER_SCREENS if s not in (E3, D13) and GAMBIT in fl[s]) + tuple(screen(n) for n, d in DESIGNED.items() if d[0] == "recorder"))
    from . import markers as M                      # (after the recorder's list: its screens are marked too)
    M.apply(rom, marks(rom), markers)
    assert [s for s in range(128) if ways_in(rom, s, 1, recorder_all=True)] == \
        [s for s in range(128) if GAMBIT in fl[s]], "the gambit screens, and only they, have a way in"
    for n in OPEN:                                  # (owner 2026-12-02) the open screens: in with no item
        assert set(ways_in(rom, screen(n), 1, recorder_all=True)) & {"open", "waterfall", "armos"}, (n, "not open")
    for n in BRACELET:
        assert "bracelet" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no rock to push")
    for n in BOMB:
        assert "bomb" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "no bomb wall")
    for n in RECORDER:
        assert "recorder" in ways_in(rom, screen(n), 1, recorder_all=True), (n, "not a recorder screen")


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


# Squares: dock / bridge planks $0B; a big tree's six (the level 1 screen D8's), its door the open square $0C
DOCK = 0x0B
TREE_DOOR = ((0x1C, 0x1D, 0x1E), (0x1F, SQ_OPEN, 0x20))     # rows top, bottom; columns left, door, right
# More squares a designed secret needs (owner): screen: [(column 0-15, row 0-10, square), ...]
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
OPEN = ("A5 A11 A12 A13 A15 A16 B11 B13 B16 C3 C6 C16 D5 D8 D13 D14 E5 E6 E11 E15 F15 G5 G7 G16 H1 H5 H6 "
        "H8").split()

# The Gambit overworld's power bracelet screens from the quests (owner 2026-12-02): a rock to push
BRACELET = "A10 B2 B12 B14 C4 E10 H10".split()
# ... and its recorder screens from the second quest (owner 2026-12-02)
RECORDER = "D11 F9".split()
# ... and bomb screens from both quests (owner 2026-12-02)
BOMB = "A2 B1 B5 C14".split()

# Recorder screens whose stair comes up in water without draining it (owner)
NO_DRAIN = ("F6",)                      # (2026-12-02) the stair in the river's mouth, Link steps on from the bank

# A screen's inner palette (table B bits 0-1; the border's is table A's): 0 white, 2 green, 3 brown (owner)
INNER_PALETTE = {"C9": 3, "E12": 3}     # (2026-12-02) "turn all bushes brown on C9"; E12 "turn them all brown"
BORDER_PALETTE = {"E12": 3}             # (table A bits 0-1)

# The Gambit overworld's dungeons (owner 2026-12-02): level: screen. Every other screen that led to a level leads
# to a placeholder (TAKE_ANY) until the caves are dealt.
DUNGEONS = {1: "A11", 2: "D8", 3: "C11", 4: "E4", 5: "A5", 6: "E2", 7: "G8", 8: "F14", 9: "D10"}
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
    0x1F: "D7 E13 A10 H5".split(),              # (2026-12-02) shop C (shield 90, bait 100, heart 10)
    0x20: ["G10"],                              # (2026-12-02) shop D (key 80, blue ring 250, bait 60)
    0x22: "A16 B2 H15 E6".split(),              # (2026-12-02) the secrets: 100, 10, 30 rupees (the first: where
    0x23: "E15 C15 D12 F8".split(),          # a quest has it on a gambit screen; the rest the owner's)
    0x21: "C14 D14 C3 F9 A9 C6 D2 F13".split(),
    0x17: "A2 B5 D3 D15 F5 F3 F10 H4 B8 F11".split(),   # (2026-12-02) door repair (B8, F11: picked; F5 for E5)
    0x1A: "A15 B12 D13 E1 E5 E16 G5".split(),   # (2026-12-02) the potion shop (with the letter), spread out
    0x16: "A12 B1 B16 E11 F6".split(),          # (2026-12-02) the money-making game, spread out
    0x15: ["B13"],                              # (2026-12-02) the free hints, the pay-me hints: where they are
    0x19: ["H6"],
    0x1B: ["B11"],
    0x1C: ["H1"],
    0x12: ["D9"],                               # (2026-12-02) the white sword cave
    0x13: ["C16"],                              # (2026-12-02) the magic sword cave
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
    R.expect(rom, R.off(4, BURN_CALL), b"\x20\x3F\x8F", "UpdateTree's collision check")
    code = bytes([
        0xAD, CANDLE & 0xFF, CANDLE >> 8, 0xC9, 0x02, 0xB0, 0x31,     # the red candle: as the game
        0x98, 0x48,                                                    # TYA / PHA
        0xB5, 0x70, 0xC9, 0x20, 0x90, 0x17, 0xC9, 0xE0, 0xB0, 0x13,   # x outside $20-$DF: the border
        0xB5, 0x84, 0xC9, 0x60, 0x90, 0x0D, 0xC9, 0xD0, 0xB0, 0x09,   # y outside $60-$CF: the border
        0xA4, 0xEB, 0xB9, 0xFE, 0x68, 0xD0, 0x07, 0xF0, 0x05,         # the inside's palette
        0xA4, 0xEB, 0xB9, 0x7E, 0x68,                                  # the border's
        0x29, 0x03, 0xC9, 0x02, 0xD0, 0x05,                            # not green: burns
        0x68, 0xA8, 0xA9, 0x00, 0x60,                                  # green: no hit (Z)
        0x68, 0xA8, 0x4C, 0x3F, 0x8F])                                 # JMP CheckTileObjWeaponCollision
    assert len(code) == 0x3B
    a = space.alloc(rom, "bank4", code)
    rom[R.off(4, BURN_CALL + 1):R.off(4, BURN_CALL + 3)] = bytes([a & 0xFF, a >> 8])


def quiet_graves(rom: bytearray, graves) -> None:
    """(Owner 2026-12-02) A designed grave calls up no Ghini when Link touches it: bank 1's tile object spawn
    asks FindEmptyMonsterSlot through a routine that answers "none" (Z) on a listed screen for a square within
    16 px across / 24 down of the grave (as LoL's secret grave). Y only (FindEmptyMonsterSlot sets it anyway).
    It runs only when Link touches a rock or grave: no cost a frame."""
    if not graves:
        return
    from . import space
    R.expect(rom, R.off(1, GHINI_CALL), b"\x20\xBB\xFE", "the tile object's FindEmptyMonsterSlot")
    table = b"".join(bytes([s, c * 16, 0x40 + r * 16]) for s, c, r in graves) + b"\xFF"
    code = lambda a, t: bytes([
        0xA0, 0x00,                                  # LDY #0
        0xB9, t & 0xFF, t >> 8, 0xC9, 0xFF, 0xF0, 0x2C,      # loop: LDA T,Y / CMP #$FF / BEQ none
        0xC5, 0xEB, 0xD0, 0x23,                      # CMP $EB (the screen) / BNE next
        0xA5, 0x00, 0x38, 0xF9, (t + 1) & 0xFF, (t + 1) >> 8, 0xB0, 0x04, 0x49, 0xFF, 0x69, 0x01,
        0xC9, 0x10, 0xB0, 0x13,                      # |x - grave x| >= 16: next
        0xA5, 0x01, 0x38, 0xF9, (t + 2) & 0xFF, (t + 2) >> 8, 0xB0, 0x04, 0x49, 0xFF, 0x69, 0x01,
        0xC9, 0x18, 0xB0, 0x03,                      # |y - grave y| >= 24: next
        0xA9, 0x00, 0x60,                            # LDA #0 / RTS: no slot, no Ghini
        0xC8, 0xC8, 0xC8, 0xD0, 0xCD,                # next: INY x3 / BNE loop
        0x4C, 0xBB, 0xFE])                           # none listed: JMP FindEmptyMonsterSlot
    n = len(code(0, 0))
    a = space.alloc(rom, "bank1", code(0, 0) + table)
    rom[R.off(1, a):R.off(1, a) + n] = code(a, a + n)
    rom[R.off(1, GHINI_CALL + 1):R.off(1, GHINI_CALL + 3)] = bytes([a & 0xFF, a >> 8])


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
