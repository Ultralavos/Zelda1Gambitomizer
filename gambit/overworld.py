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
RECORDER_QUEST_CHECK = R.off(7, 0xEF98)
RECORDER_QUEST_CODE = bytes.fromhex("c000d00568d01bf00368f016")   # CPY #0 / BNE / PLA / BNE no / BEQ / PLA / BEQ no
ARMOS_SCREENS = R.off(4, 0x8CB2)        # seven screens (the first hides the item), then their seven Xs
LAYOUTS = R.off(5, 0x9418)              # 121 screen layouts, then 3 cave layouts: 16 column codes each
COLUMN_DIRECTORY = 0x19D0F + R.HEADER   # 16 heap pointers (bank 5)
A12, H5, E3 = 0x0B, 0x74, 0x42
# squares (indexes into the game's square table) that are a way in
SQ_OPEN, SQ_ROCK, SQ_BOMB, SQ_TREE, SQ_GRAVE, SQ_ARMOS = 0x0C, 0x26, 0x27, 0x28, 0x29, 0x2C
WATERFALL = 0x1A                        # B11: the way in is through the waterfall


def name(s: int) -> str:
    return "ABCDEFGH"[s // 16] + str(s % 16 + 1)


def screen(n: str) -> int:
    return "ABCDEFGH".index(n[0]) * 16 + int(n[1:]) - 1


def check(rom: bytes) -> None:
    """The tables and code this module reads or changes are the vanilla game's."""
    R.expect(rom, Q2_LIST, bytes(Q2_OFFSETS + Q2_VALUES), "the second quest's eight writes")
    R.expect(rom, RECORDER_LIST, bytes(RECORDER_SCREENS), "the recorder's screens")
    R.expect(rom, RECORDER_QUEST_CHECK, RECORDER_QUEST_CODE, "the recorder's quest check")
    R.expect(rom, R.off(6, 0x813B), bytes.fromhex("a97b8d096aa97b8d3a6aa95a8d726a"), "the second quest's layouts")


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
    if s in RECORDER_SCREENS and (recorder_all or (s == E3) == (quest == 1)):
        out.append("recorder")
    return out


def gambit_base(rom: bytearray) -> None:
    """Change a vanilla ROM's overworld into the Gambit overworld's base (see the module's text)."""
    check(rom)
    first_only = [s for s in range(128) if ways_in(rom, s, 1) and not ways_in(second_quest(rom), s, 2)]
    for o, v in zip(Q2_OFFSETS, Q2_VALUES):         # the second quest's writes, but H5's and A12's
        if o not in (H5, 0x80 + A12):
            rom[B + o] = v
    for t, s, v in Q2_WRITES:
        if s not in (H5, A12):
            rom[t + s] = v
    for s in range(128):                            # every secret on in either quest (H5 and A12: as the first)
        if s in (H5, A12) and rom[F + s] >> 6 == 2:
            continue
        rom[F + s] &= 0x3F
    # the recorder: all eleven screens, whatever the quest (PLA, then straight on)
    rom[RECORDER_QUEST_CHECK:RECORDER_QUEST_CHECK + 12] = bytes([0x68] + [0xEA] * 11)
    assert all(ways_in(rom, s, 1, recorder_all=True) for s in first_only), "a first-quest entrance was lost"
