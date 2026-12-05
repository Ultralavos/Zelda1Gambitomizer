"""The "Choose wisely" old man (owner 2026-12-02): in each first-quest level, the hint old man closest to the
entrance offers two items; Link takes one, the other vanishes (the take-any cave's way).

  Level  1 E2   2 B16   3 C12   4 A1   5 G8   6 G11   7 F12 (the only hint old man)   8 D14   9 A7 (not the gatekeeper)

His two items are the old men's line for Link's level (gambit.offers: Legend of Link's odds, rolled per seed;
the first two Link can get), worked out again at each visit (no saving of the offer yet: it changes as Link levels
up). With one left he offers one; with none, a red potion.

How: InitUnderworldPerson's jump table (bank 1 $8A07 + 2 * level) goes to a stub per level: in the first quest, in
the old man's room, the choice; else the level's own routine. The choice takes the two (gambit.offers' PICK), makes the person the take-any old man ($6B) with cave 1's wares put in for the call
(InitCave; then put back) and his words quote $13 (in the first quest only Level 1's old man said it; now
"CHOOSE WISELY")."""
from . import rom as R, space
from .asm import Asm

ROOMS = {1: "E2", 2: "B16", 3: "C12", 4: "A1", 5: "G8", 6: "G11", 7: "F12", 8: "D14", 9: "A7"}
TABLE = 0x8A07                          # bank 1: InitUnderworldPerson's jump table (entry = level)
INIT_CAVE = 0x85D0
WARES, PRICES = 0x6A81, 0x6ABD          # cave 1's three items and prices (RAM), as InitCave reads them
TAKE_ANY = 0x6B
QUOTE = 0x13                            # ("EASTMOST PENNINSULA IS THE SECRET.": now ours)
QUOTES = 0x8000                         # bank 1: the quotes' pointer table
WORDS = "CHOOSE WISELY"
SAVE_X = 0x0170                         # RAM (the stack page's unused bottom)
T0, T1 = 0x00, 0x01
RED_POTION, NONE = 0x20, 0x3F
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}


def words(text: str) -> bytes:
    """One centred line, as the game's quotes are written."""
    out = [0x25] * ((24 - len(text)) // 2) + [CHARS[c] for c in text]
    out[-1] |= 0xC0
    return bytes(out)


def room_num(name: str) -> int:
    return "ABCDEFGH".index(name[0]) * 16 + int(name[1:]) - 1


def apply(rom: bytearray, moved: dict = None, eng: dict = None, men: dict = None) -> None:
    """moved: the dungeon shuffle's {level: {old cell: new cell}} (the old men move with their rooms); men: {level:
    cell} the old men (the second quest's dungeons: gambit.dungeons.old_men), else ROOMS."""
    moved = moved or {}
    men = men or {lv: room_num(n) for lv, n in ROOMS.items()}
    from . import offers as OF
    from . import hard as HD
    b1 = lambda a: R.off(1, a)
    # the words: in place of quote $13's
    p = rom[b1(QUOTES) + 2 * QUOTE] | rom[b1(QUOTES) + 2 * QUOTE + 1] << 8
    old_end = p
    while not (rom[b1(old_end)] & 0xC0) == 0xC0:
        old_end += 1
    new = OF.words(HD.WORDS) if HD.HARD["on"] else words(WORDS)    # (gambit.hard: the hearts' words)
    assert len(new) <= old_end + 1 - p, (len(new), old_end + 1 - p)
    rom[b1(p):b1(p) + len(new)] = new
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv in ROOMS}

    def build(org):
        a = Asm(org)
        for lv, c in men.items():
            room = moved.get(lv, {}).get(c, c)
            a.label(f"lv{lv}").b(0xA4, 0x16).abs(0xB9, 0x062D).br(0xD0, f"v{lv}")       # a second-quest file
            a.b(0xA5, 0xEB, 0xC9, room).br(0xD0, f"v{lv}").abs(0x4C, "choice")         # not his room
            a.label(f"v{lv}").abs(0x4C, vanilla[lv])
        # the choice: the old men's line for Link's level (gambit.offers' PICK): two items, none: a red potion
        a.label("choice").abs(0x8E, SAVE_X)
        HD.level_hi(a)
        a.b(0xC9, 0x03).br(0x90, "b0").b(0xE9, 0x02).br(0xB0, "bd")
        a.label("b0").b(0xA9, 0x00)
        a.label("bd").b(0xA2, 0x02).abs(0x20, eng["pick"])
        a.b(0xA9, RED_POTION, 0x85, T0, 0xA9, NONE, 0x85, T1)
        a.abs(0xAD, OF.N).br(0xF0, "d_go").abs(0xAE, OF.P).abs(0xBD, eng["code"]).b(0x85, T0)
        a.abs(0xAD, OF.N).b(0xC9, 0x02).br(0x90, "d_go").abs(0xAE, OF.P + 1).abs(0xBD, eng["code"]).b(0x85, T1)
        # the take-any old man with our two wares (no prices), InitCave, cave 1's wares back; his words
        a.label("d_go").b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.b(0xA5, T0, *((0x09, 0x40) if HD.HARD["on"] else ())).abs(0x8D, WARES).b(0xA9, NONE).abs(0x8D, WARES + 1).b(0xA5, T1, 0x09, 0x40).abs(0x8D, WARES + 2)
        a.abs(0xAE, SAVE_X).abs(0x20, INIT_CAVE)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").b(0xA9, 2 * QUOTE).abs(0x8D, 0x0415).abs(0xAE, SAVE_X).b(0x60)
        return a

    a = build(space.next_free(rom, "bank1"))
    assert space.alloc(rom, "bank1", a.bytes()) == a.org
    for lv in men:
        t = a.labels[f"lv{lv}"]
        rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([t & 0xFF, t >> 8])
