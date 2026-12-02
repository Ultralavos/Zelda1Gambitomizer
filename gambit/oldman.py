"""The "Choose wisely" old man (owner 2026-12-02): in each first-quest level, the hint old man closest to the
entrance offers two items; Link takes one, the other vanishes (the take-any cave's way).

  Level  1 E2   2 B16   3 C12   4 A1   5 G8   6 G11   7 F12 (the only hint old man)   8 D14   9 A7 (not the gatekeeper)

The two are drawn as he appears (no saving of the offer yet: each visit draws again until one is taken), each of
these equally likely, from those Link can still get, no two the same:
  candle (blue, then red)  ring (blue, then red)  sword (wood, white, magical)  boomerang (then magical)
  arrows (wood, then silver)  raft  recorder  ladder  power bracelet  magic key  bow  bait  wand  book
With one left he offers one; with none, a red potion.

How: InitUnderworldPerson's jump table (bank 1 $8A07 + 2 * level) goes to a stub per level: in the first quest, in
the old man's room, the choice; else the level's own routine. The choice counts what Link can still get, draws two
(the random bytes $18 / $19), makes the person the take-any old man ($6B) with cave 1's wares put in for the call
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
LIST, CNT, SAVE_X = 0x0160, 0x016F, 0x0170      # RAM (the stack page's unused bottom): what Link can get
T0, T1 = 0x00, 0x01
RED_POTION, NONE = 0x20, 0x3F
# (RAM $06xx, the items by its value: 0, 1, 2); the boomerang's value is $0674 + $0675
CHOICES = [
    ("candle", 0x5B, (0x06, 0x07)),
    ("ring", 0x62, (0x12, 0x13)),
    ("sword", 0x57, (0x01, 0x02, 0x03)),
    ("boomerang", 0x74, (0x1D, 0x1E)),
    ("arrows", 0x59, (0x08, 0x09)),
    ("raft", 0x60, (0x0C,)),
    ("recorder", 0x5C, (0x05,)),
    ("ladder", 0x63, (0x0D,)),
    ("power bracelet", 0x65, (0x14,)),
    ("magic key", 0x64, (0x0B,)),
    ("bow", 0x5A, (0x0A,)),
    ("bait", 0x5D, (0x04,)),
    ("wand", 0x5F, (0x10,)),
    ("book", 0x61, (0x11,)),
]
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}


def words(text: str) -> bytes:
    """One centred line, as the game's quotes are written."""
    out = [0x25] * ((24 - len(text)) // 2) + [CHARS[c] for c in text]
    out[-1] |= 0xC0
    return bytes(out)


def room_num(name: str) -> int:
    return "ABCDEFGH".index(name[0]) * 16 + int(name[1:]) - 1


def apply(rom: bytearray, moved: dict = None) -> None:
    """moved: the dungeon shuffle's {level: {old cell: new cell}} (the old men move with their rooms)."""
    moved = moved or {}
    b1 = lambda a: R.off(1, a)
    # the words: in place of quote $13's
    p = rom[b1(QUOTES) + 2 * QUOTE] | rom[b1(QUOTES) + 2 * QUOTE + 1] << 8
    old_end = p
    while not (rom[b1(old_end)] & 0xC0) == 0xC0:
        old_end += 1
    new = words(WORDS)
    assert len(new) <= old_end + 1 - p
    rom[b1(p):b1(p) + len(new)] = new
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv in ROOMS}

    def build(org):
        a = Asm(org)
        for lv, n in ROOMS.items():
            room = moved.get(lv, {}).get(room_num(n), room_num(n))
            a.label(f"lv{lv}").b(0xA4, 0x16).abs(0xB9, 0x062D).br(0xD0, f"v{lv}")       # a second-quest file
            a.b(0xA5, 0xEB, 0xC9, room).br(0xD0, f"v{lv}").abs(0x4C, "choice")         # not his room
            a.label(f"v{lv}").abs(0x4C, vanilla[lv])
        # the choice: what Link can still get -> LIST, CNT
        a.label("choice").abs(0x8E, SAVE_X).b(0xA9, 0x00).abs(0x8D, CNT).b(0xA2, len(CHOICES) - 1)
        a.label("c_lp").abs(0xBC, "t_addr").abs(0xB9, 0x0600)                       # A = the item's value
        a.b(0xE0, 3).br(0xD0, "c_v").b(0x18).abs(0x6D, 0x0675)                         # (the boomerang: + magical)
        a.label("c_v").abs(0xDD, "t_n").br(0xB0, "c_nx")                              # all had: not offered
        a.b(0x18).abs(0x7D, "t_off").b(0xA8).abs(0xB9, "t_items")
        a.abs(0xAC, CNT).abs(0x99, LIST).abs(0xEE, CNT)
        a.label("c_nx").b(0xCA).br(0x10, "c_lp")
        # draw two: the first at (random mod CNT), the second (random mod CNT - 1) past it
        a.abs(0xAD, CNT).br(0xD0, "d_some").b(0xA9, RED_POTION, 0x85, T0, 0xA9, NONE, 0x85, T1).br(0xD0, "d_go")
        a.label("d_some").b(0xA5, 0x18).abs(0x20, "mod").b(0x85, T1).b(0xA8).abs(0xB9, LIST).b(0x85, T0)
        a.b(0xA9, NONE).abs(0xAE, CNT).b(0xCA).br(0xF0, "d_one")                       # only one
        a.abs(0xCE, CNT).b(0xA5, 0x19).abs(0x20, "mod").abs(0xEE, CNT)
        a.b(0xC5, T1).br(0x90, "d_lo").b(0x18, 0x69, 0x01)                             # past the first
        a.label("d_lo").b(0xA8).abs(0xB9, LIST)
        a.label("d_one").b(0x85, T1)
        # the take-any old man with our two wares (no prices), InitCave, cave 1's wares back; his words
        a.label("d_go").b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.b(0xA5, T0).abs(0x8D, WARES).b(0xA9, NONE).abs(0x8D, WARES + 1).b(0xA5, T1, 0x09, 0x40).abs(0x8D, WARES + 2)
        a.abs(0xAE, SAVE_X).abs(0x20, INIT_CAVE)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").b(0xA9, 2 * QUOTE).abs(0x8D, 0x0415).abs(0xAE, SAVE_X).b(0x60)
        # mod: A mod CNT
        a.label("mod").label("m_lp").abs(0xCD, CNT).br(0x90, "m_r").abs(0xED, CNT).br(0xB0, "m_lp")
        a.label("m_r").b(0x60)
        a.label("t_addr").b(*[c[1] for c in CHOICES])
        a.label("t_n").b(*[len(c[2]) for c in CHOICES])
        offs, items = [], []
        for c in CHOICES:
            offs.append(len(items))
            items += c[2]
        a.label("t_off").b(*offs)
        a.label("t_items").b(*items)
        return a

    a = build(space.next_free(rom, "bank1"))
    assert space.alloc(rom, "bank1", a.bytes()) == a.org
    for lv in ROOMS:
        t = a.labels[f"lv{lv}"]
        rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([t & 0xFF, t >> 8])
