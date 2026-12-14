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
FREE_QUOTE = 0x17                       # (owner 2026-12-07, Normal: the free ones' words, CHOOSE WISELY, where
                                        # "SECRET POWER IS SAID TO BE IN THE ARROW." was: no person says it any more)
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


def takers(seed) -> dict:
    """(owner 2026-12-07) {level: True if he takes a heart}: Casual none, Hardcore all, Normal each a 50/50 of the
    seed's (his words to match: PICK ONE AND GIVE ME A HEART! / CHOOSE WISELY)."""
    import random
    from . import hard as HD
    rng = random.Random(f"gambitomizer {seed} old men's hearts")
    draws = {lv: rng.random() < 0.5 for lv in ROOMS}
    if not HD.HARD["on"]:
        return {lv: False for lv in ROOMS}
    return {lv: True for lv in ROOMS} if HD.HARD["core"] else draws


# (owner 2026-12-09, bug: a ring from a level's old man left Link's tunic as it was) a person's take: TakeItem's ring
# asks for every palette ($14 = $18) and the take's next step at once asks for the words' and wares' erasing ($14 =
# $1E, bank 1 $8921) over it: in a cave the overworld's palettes come back on the way out, in a level not till it is
# left. The person gone ($8937: STA $0350, the take's timer run out) becomes JSR TUNIC: Link's three colors (LevelInfo's
# sprite palette 0, WRAM $6B92) sent through the empty tile buffer.
TUNIC_AT, TUNIC_BYTES = 0x8937, bytes.fromhex("8d5003")


def tunic(org: int, relics: bool = False) -> Asm:
    a = Asm(org)
    a.label("tunic").abs(0x8D, 0x0350)
    if relics:              # (owner 2026-12-13) a relic he showed, not taken: out of the line now (gambit.relics' RGONE)
        from .relics import FN_RGONE, GATE, OFFER, RELIC_SLOT
        a.b(0x8A, 0x48, 0x98, 0x48).abs(0xAE, OFFER + RELIC_SLOT).b(0xE8).br(0xF0, "tu_r")      # (X, Y kept)
        a.b(0xA2, FN_RGONE).abs(0x20, GATE)
        a.label("tu_r").b(0x68, 0xA8, 0x68, 0xAA).b(0xA5, 0x14).br(0xD0, "tu_x").abs(0xAD, 0x0301).br(0xD0, "tu_x")
    for k, v in enumerate((0x3F, 0x11, 0x03)):
        a.b(0xA9, v).abs(0x8D, 0x0302 + k)
    for k in range(3):
        a.abs(0xAD, 0x6B92 + k).abs(0x8D, 0x0305 + k)
    a.b(0xA9, 0xFF).abs(0x8D, 0x0308).b(0xA9, 0x06).abs(0x8D, 0x0301)
    a.label("tu_x").b(0x60)
    return a


def tunic_fix(rom: bytearray, relics: bool = False) -> None:
    R.expect(rom, R.off(1, TUNIC_AT), TUNIC_BYTES, "the person gone (STA $0350)")
    t = tunic(space.next_free(rom, "bank1"), relics)
    assert space.alloc(rom, "bank1", t.bytes()) == t.org
    rom[R.off(1, TUNIC_AT):R.off(1, TUNIC_AT) + 3] = bytes([0x20, t.org & 0xFF, t.org >> 8])


def apply(rom: bytearray, moved: dict = None, eng: dict = None, men: dict = None, takes: dict = None) -> None:
    """moved: the dungeon shuffle's {level: {old cell: new cell}} (the old men move with their rooms); men: {level:
    cell} the old men (the second quest's dungeons: gambit.dungeons.old_men), else ROOMS; takes: {level: he takes a
    heart} (takers; none given: as Hard Mode, all or none)."""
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
    takes = takes if takes is not None else {lv: HD.HARD["on"] for lv in ROOMS}
    new = OF.words(HD.WORDS) if HD.HARD["on"] else words(WORDS)    # (gambit.hard: the hearts' words)
    assert len(new) <= old_end + 1 - p, (len(new), old_end + 1 - p)
    rom[b1(p):b1(p) + len(new)] = new
    if HD.HARD["on"] and not all(takes.values()):                     # (Normal: the free ones' words too)
        fp = rom[b1(QUOTES) + 2 * FREE_QUOTE] | rom[b1(QUOTES) + 2 * FREE_QUOTE + 1] << 8
        fe = fp
        while not (rom[b1(fe)] & 0xC0) == 0xC0:
            fe += 1
        fw = words(WORDS)
        assert len(fw) <= fe + 1 - fp, (len(fw), fe + 1 - fp)
        rom[b1(fp):b1(fp) + len(fw)] = fw
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv in ROOMS}

    mixed = len(set(takes.values())) > 1             # (Normal's coin flips: two kinds of old man; else one, the
                                                     #  game's own words for all - bank 1 is all but full)

    def build(org):
        a = Asm(org)
        for lv, c in men.items():
            room = moved.get(lv, {}).get(c, c)
            a.label(f"lv{lv}").b(0xA4, 0x16).abs(0xB9, 0x062D).br(0xD0, f"v{lv}")       # a second-quest file
            a.b(0xA5, 0xEB, 0xC9, room).br(0xD0, f"v{lv}")                              # not his room
            a.abs(0x4C, "choice_h" if mixed and takes.get(lv) else "choice")
            a.label(f"v{lv}").abs(0x4C, vanilla[lv])
        # the choice: the old men's line for Link's level (gambit.offers' PICK): two items, none: a red potion
        # (owner 2026-12-07) CHOICE_H: he takes a heart (his first ware's $40, quote QUOTE: gambit.hard's TAKEALL
        # takes one only then); CHOICE: free (FREE_QUOTE in Hard Mode's seeds, else QUOTE's own CHOOSE WISELY)
        if mixed:
            a.label("choice_h").b(0xA9, 2 * QUOTE).br(0xD0, "c_q")
            a.label("choice").b(0xA9, 2 * FREE_QUOTE)
            a.label("c_q").b(0x48)
        else:
            a.label("choice")
        a.abs(0x8E, SAVE_X)
        HD.level_hi(a)
        a.b(0xC9, 0x03).br(0x90, "b0").b(0xE9, 0x02).br(0xB0, "bd")
        a.label("b0").b(0xA9, 0x00)
        a.label("bd").b(0xA2, 0x02).abs(0x20, eng["pick"])
        a.b(0xA9, RED_POTION, 0x85, T0, 0xA9, NONE, 0x85, T1)
        a.abs(0xAD, OF.N).br(0xF0, "d_go").abs(0xAE, OF.P).abs(0xBD, eng["code"]).b(0x85, T0)
        a.abs(0xAD, OF.N).b(0xC9, 0x02).br(0x90, "d_go").abs(0xAE, OF.P + 1).abs(0xBD, eng["code"]).b(0x85, T1)
        # the take-any old man with our two wares (no prices), InitCave, cave 1's wares back; his words
        a.label("d_go")
        if mixed:
            a.b(0x68, 0x48, 0xC9, 2 * QUOTE).br(0xD0, "d_f").b(0xA5, T0, 0x09, 0x40, 0x85, T0)
        a.label("d_f").b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.b(0xA5, T0, *((0x09, 0x40) if HD.HARD["on"] and not mixed else ())).abs(0x8D, WARES).b(0xA9, NONE).abs(0x8D, WARES + 1).b(0xA5, T1, 0x09, 0x40).abs(0x8D, WARES + 2)
        a.abs(0xAE, SAVE_X).abs(0x20, INIT_CAVE)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").b(*((0x68,) if mixed else (0xA9, 2 * QUOTE))).abs(0x8D, 0x0415).abs(0xAE, SAVE_X).b(0x60)
        return a

    a = build(space.next_free(rom, "bank1"))
    assert space.alloc(rom, "bank1", a.bytes()) == a.org
    for lv in men:
        t = a.labels[f"lv{lv}"]
        rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([t & 0xFF, t >> 8])
