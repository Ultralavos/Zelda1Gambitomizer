"""The stats card's screen (owner 2026-12-10): after the credits, Start shows the file's card, a page at a time.

UpdateMode13WinGame_Sub4 (bank 2 $AB7F: the triforce drawn, Start awaited) calls FRAME first, in place of its JSR
HideAllSprites. While no page is shown it runs on as the game's (Start, once its wait is over, shows page 1
instead). While one is shown, Start shows the next; after the last, the game's own Start path ($ABA5: save, on to
the second quest). Each page is drawn whole in one frame with rendering off (as ZORA's statistics screen does).

The page: the header (LINK'S GAMBIT STATS, the page), then 24 rows of the card's list from row 24 * page, then
"PRESS START". The list is the seed's PROGRAM (made at build time) run each draw; only the rows inside the page's
window are written:
  1 ptr     a static row (28 tiles)
  2 ptr     the time: the row, then H:MM:SS.CC at column 15
  3 ptr     Link's level: the row, then the level last shown on the status bar (LVS) at column 15
  4         the inventory: each of gambit.stats.MAJORS held now (its inventory byte at its value), two a row
  5         where found: by source (SRC_ORDER), each major and relic taken there - its name, the source; then the
            majors held that were never taken (START)
  6 f ptr   a boss family: the row (its form's name), then x and the family's kills at column 22
  7 s       a sword cave's take: TOOK and the first major taken there, or NOTHING
  0         the end
A file without a card (from before the update): one row, NO STATS FOR THIS FILE."""
from . import rom as R, space
from .asm import Asm
from . import stats as ST

FRAME_AT, FRAME_BYTES = 0xAB7F, bytes.fromhex("20f7e5")   # bank 2: JSR HideAllSprites
START_PATH = 0xABA5
HIDE, TOV = 0xE5F7, 0xE625
PAGE, LVS, TOTAL = 0x606D, 0x606C, 0x608A            # save RAM (the third file's items, free: gambit.slots)
ROWBUF = 0x606E                                       # 28 tiles ($606E-$6089)
ROWS, TOP = 27, 2                                     # the window: screen rows 2-28
COLON = 0x70                                          # a background tile the levels load again (as ZORA's)
COLON_PATTERN = bytes([0x00, 0x18, 0x18, 0x00, 0x00, 0x18, 0x18, 0x00]) + bytes(8)
BG_PAL = bytes([0x0F, 0x30, 0x30, 0x30, 0x0F, 0x27, 0x27, 0x27, 0x0F, 0x21, 0x21, 0x21, 0x0F, 0x30, 0x30, 0x30])
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F, ":": COLON, "/": 0x2F}
NAME_W, SRC_W = 18, 10
SHORT = {"Blue Candle Charger": "CANDLE CHARGER", "Stone of Bombsmithing": "BOMBSMITH STONE",
         "Glasses of True Sight": "TRUE SIGHT GLASSES", "Stone of the Broken Shield": "SHIELD BREAK STONE",
         "Symbol of Holy Fire": "HOLY FIRE SYMBOL", "Stone of the Dueling Wizard": "DUELING WIZ STONE",
         "Power Potion Powder": "POWER POWDER", "Defense Potion Powder": "DEFENSE POWDER",
         "Pouch of Extra Potions": "EXTRA POTION POUCH", "Amulet of Blast Protection": "BLAST AMULET",
         "Bomb Bag of Replenishment": "REFILL BOMB BAG", "Stone of Aquamentus": "AQUAMENTUS STONE"}
SRC_NAMES = {0: "START", **{n: f"LEVEL {n}" for n in range(1, 10)}, **{9 + n: f"SHRINE {n}" for n in range(1, 5)},
             14: "WHITE CAVE", 15: "MAGIC CAVE", 16: "SHOP", 17: "RELIC SHOP", 18: "BOOK MAN", 19: "SMUGGLER",
             20: "WOOD CAVE", 21: "CAVE", 22: "OVERWORLD"}
SRC_ORDER = list(range(1, 23))
INVENTORY = 23                                        # (the inventory group's label)
SRC_NAMES[INVENTORY] = "INVENTORY"
RELICS = 24
SRC_NAMES[RELICS] = "RELICS"
# (owner 2026-12-10) the item screen's top: the passive row, the B box's two rows, the sword and shield; each slot
# the first held of its candidates
EXTRAS = (("bombs", 0x58, 0, 0x00), ("blue potion", 0x5E, 1, 0x1F), ("red potion", 0x5E, 2, 0x20))   # (any: 0)
INV_ROWS = ((("raft",), ("book",), ("red ring", "blue ring"), ("ladder",), ("magic key",), ("power bracelet",)),
            (("magic boomerang", "boomerang"), ("bombs",), ("bow",), ("silver arrows", "arrows"),
             ("red candle", "blue candle")),
            (("recorder",), ("bait",), ("red potion", "blue potion", "letter"), ("wand",)),
            (("magical sword", "white sword", "wood sword"), ("magic shield",)))
SPENT_NAMES = ("SHOPS", "RELICS", "DOOR FIX", "KEESE")   # (the card's SPENT, in its order; one by each inventory row)
SPENT_COL, SPENT_NUM = 14, 23                         # (its name's column; its number's, 5 digits)
ICONS = 6                                             # pictures a row (8 sprites a line at most: raft, ladder 2)
RELIC_TILE = 0x72                                     # the relics' pictures: background tiles $72-$95 (18)
SPRITE_PAL = 0x6B91                                   # the loaded level's palette record's sprite colors
TMPX, LABEL, FIRST, NICON, ICX, ICT, ICA, ICD = range(0x6012, 0x601A)
ALWAYS, PEND, ICB = 0x608B, 0x608C, 0x608D          # (a group's label shown with no pictures; its blank row after, waiting)
# each major's sprites as the game draws it (dx, tile, attributes; captured from the game, 2026-12-10)
SPRITES = {0x01: [(4, 0x20, 0)], 0x02: [(4, 0x20, 1)], 0x03: [(4, 0x48, 2)], 0x1D: [(4, 0x36, 0)],
           0x1E: [(4, 0x36, 1)], 0x0A: [(4, 0x2A, 0)], 0x08: [(4, 0x28, 0)], 0x09: [(4, 0x28, 1)],
           0x06: [(4, 0x26, 1)], 0x07: [(4, 0x26, 2)], 0x05: [(4, 0x24, 2)], 0x04: [(4, 0x22, 2)],
           0x15: [(4, 0x4C, 1)], 0x10: [(4, 0x4A, 1)], 0x0C: [(8, 0x6C, 0x40), (0, 0x6C, 0)],
           0x11: [(4, 0x42, 2)], 0x12: [(4, 0x46, 1)], 0x13: [(4, 0x46, 2)], 0x0D: [(8, 0x76, 0x40), (0, 0x76, 0)],
           0x0B: [(4, 0x2C, 2)], 0x14: [(4, 0x4E, 2)], 0x1C: [(4, 0x56, 0)],
           0x00: [(4, 0x34, 1)], 0x1F: [(4, 0x40, 1)], 0x20: [(4, 0x40, 2)]}
# each major: its inventory byte (offset from $0600) and the value it is held at; the inventory's names (13 at most)
OWN = {"wood sword": (0x57, 1), "white sword": (0x57, 2), "magical sword": (0x57, 3), "boomerang": (0x74, 1),
       "magic boomerang": (0x75, 1), "bow": (0x5A, 1), "arrows": (0x59, 1), "silver arrows": (0x59, 2),
       "blue candle": (0x5B, 1), "red candle": (0x5B, 2), "recorder": (0x5C, 1), "bait": (0x5D, 1),
       "letter": (0x66, 0), "wand": (0x5F, 1), "raft": (0x60, 1), "book": (0x61, 1), "blue ring": (0x62, 1),
       "red ring": (0x62, 2), "ladder": (0x63, 1), "magic key": (0x64, 1), "power bracelet": (0x65, 1),
       "magic shield": (0x76, 1)}
MAJ_NAMES = {"magical sword": "MAGIC SWORD", "magic boomerang": "MAGIC BOOMER.", "power bracelet": "BRACELET"}
assert [n for n, _ in ST.MAJORS] == list(OWN)
IDX = {**{n: k for k, (n, _) in enumerate(ST.MAJORS)}, **{e[0]: len(ST.MAJORS) + k for k, e in enumerate(EXTRAS)}}


def tiles(text: str, width: int) -> bytes:
    text = text.upper()
    assert len(text) <= width, text
    return bytes(CHARS[c] for c in text.ljust(width))


# (owner 2026-12-10) the forms' names on the card: X the boss
FORM_TITLES = {"grey": "{} BOMBER", "dark": "DARK {}", "plum": "FIREBAT {}", "purple": "FIREBAT {}",
               "firebat": "FIREBAT {}", "frost": "FROST {}", "rose": "PINK DEVIL {}", "jade": "SPIKE {}",
               "gold": "GOLD {}"}
BOSS_WORDS = {"aquamentus": "AQUAMENTUS", "dodongo": "DODONGO", "manhandla": "MANHANDLA", "gleeok": "GLEEOK",
              "digdogger": "DIGDOGGER", "gohma": "GOHMA", "patra": "PATRA"}


def boss_title(fam, form) -> str:
    parts = form.split("/")
    if len(parts) == 2 and parts[0] != parts[1]:        # (the two Gohmas, the two Patras: each its own)
        return ", ".join(FORM_TITLES[p].format("").strip() for p in parts) + " " + BOSS_WORDS[fam] + "S"
    return FORM_TITLES[parts[0]].format(BOSS_WORDS[fam])


def labels(tri=None) -> dict:
    """The groups' labels (10 tiles): the sources', INVENTORY; the Triforce caves' their costs (Gambitomize)."""
    out = dict(SRC_NAMES)
    for n in range(1, 5):
        out[9 + n] = f"SHRINE {'ABCD'[n - 1]}"
    if tri:
        for s, (count, *_) in zip((14, 15), tri):
            out[s] = f"{count} TRIFORCE"
    return out


def program(seed_relics, forms=None, tri=None, seed=None, shrines=True) -> tuple:
    """(the PROGRAM's commands, the static rows): forms {family: form} of the upgraded bosses (New Enemies on),
    tri [(count, ...), (count, ...)] the sword caves' Triforce costs (Gambitomize on). (owner 2026-12-10) Page 1:
    the time, Levels 1-9; page 2: Shrines A-D, the Triforce caves, the shops, the relic shops, the book man (and
    any other place an item came from); page 3: the inventory, the seed, Link's level, the bosses slain."""
    rows, prog = [], []

    def static(text, cmd=1, extra=()):
        prog.append((cmd, *extra, ("row", len(rows))))
        rows.append(tiles(text, 28))

    def group(source, always=True, mode=0, label=None, tight=False):
        # (the last byte: bit 0 the label even with no pictures; bit 1 no blank row after - owner 2026-12-10: page 2
        #  tight, its places all on the one page)
        prog.append((9, mode, source, source if label is None else label, (1 if always else 0) | (2 if tight else 0)))
    static("TOTAL TIME", 2)
    for lv in range(1, 10):
        group(lv)
    prog.append((8,))
    if shrines:
        for n in range(1, 5):
            group(9 + n, tight=True)
    group(14, bool(tri), tight=True)
    group(15, bool(tri), tight=True)
    group(16, tight=True)
    group(17, bool(seed_relics), tight=True)
    group(18, bool(seed_relics), tight=True)
    for src in (19, 20, 21, 22):
        group(src, False, tight=True)
    prog.append((8,))
    # (owner 2026-12-10: as the item screen's top: its rows, the counts, the relics; on the right the rupees paid)
    static("INVENTORY".ljust(14) + "RUPEES SPENT")
    for k, row in enumerate(INV_ROWS):
        prog.append((10, ("spec", row), k if k < len(SPENT_NAMES) else 0xFF))
    static("RUPEES     KEYS     BOMBS", 11)
    if seed_relics:
        static("")
        group(0, True, 3, RELICS)
    static("")
    static((f"SEED {seed}" if seed is not None else "")[:12].ljust(12) + "LINK'S LEVEL", 3)
    if forms:
        static("BOSSES SLAIN")
        for k, (fam, _, _) in enumerate(ST.BOSSES):
            f = forms.get(fam)
            if f is not None:
                static(boss_title(fam, f)[:21], 6, (k,))
    prog.append((0,))
    return prog, rows


# ---- (owner 2026-12-10) the credits: stats among the staff's names ----
CR_MASK = (0xAE60, bytes.fromhex("bd22ac"))           # DrawCredits: the row's text mask -> JMP CLINE
CR_NEXT = 0xAEE2                                      # (on: the next VRAM line)
CR_WALL = (0xAE26, bytes.fromhex("c92e"))            # the frame's last row ($2E)
CR_ATTR = (0xAF1A, bytes.fromhex("b9faad"))          # the rows' attributes: LDA CreditsAttrs, Y
CR_END = (0xABC0, bytes.fromhex("02037800"))         # the scroll's last screen, its last V-scroll (quests 1, 2)
CR_PAGES = (0xAF00, bytes.fromhex("c00c"))           # the VRAM pages' wrap: 12 ($28-$2B, $20-$23, $28-$2B) -> 8:
                                                      # (the scroll past 3 screens: each its nametable in turn)
CR_RECS = 0xAC2E                                      # the credits' text records (lo, then hi at + 23)
CR_DELTA = 25                                         # (the lines more: the frame's last row the game's $2E + 25)


def cr_row(line: int) -> int:
    """A line (the scroll's Nth) as CreditsRow counts: 0-29, 32-61, 64-93 (its low 5 bits a nametable's row)."""
    return line + 2 * (line // 30)


CR_FRAME = cr_row(44 + CR_DELTA)
DEATHS = 0x0630                                       # the files' death counts
LV_FLAGS = (0x06FF, 0x077F)                           # the levels' room flags (1-6, 7-9) in RAM; $20: entered
SHRINE_MEM, SHRINE_CELLS = 0x7F45, 62                 # the shrines' room memory (gambit.shrines), a file's
# the lines (the scroll's Nth, cr_row): the game's (its record number: 0 STAFF ... 15 (C)1986), ours ("t", text)
# and the stats ("s", k); the game's frame ends at line 44 (row $2E), ours 25 lines on
CR_ROWS = {1: 0, 4: ("t", "LINK'S JOURNEY"), 6: ("s", 0), 7: ("s", 1), 10: 1, 11: 2, 15: 3, 18: ("s", 2),
           19: ("s", 3), 22: 4, 25: 5, 28: ("s", 4), 29: ("s", 5), 32: 6, 35: ("s", 6), 38: 7, 41: 8, 44: 9,
           **{48 + k: ("s", 7 + k) for k in range(9)}, **{57 + k: ("s", 16 + k) for k in range(4)}, 64: 10, 65: 11,
           77: ("t", "A BIG THANK YOU TO"), 79: ("t", "EVERYONE WHO HAS PLAYED"),   # (owner 2026-12-11: the end)
           82: ("t", "PRESS START TO VIEW"), 84: ("t", "YOUR SCORECARDS"), 91: 15}
CR_GAME_PAL = {0: 0, 1: 2, 2: 2, 3: 3, 4: 1, 5: 1, 6: 2, 7: 3, 8: 3, 9: 3, 10: 1, 11: 1, 13: 0, 14: 0, 15: 0}
CR_STATS = [("TOTAL TIME", 1, 0), ("DEATHS", 2, 0), ("ENEMIES SLAIN", 3, ST.ENEMIES), ("BOSSES SLAIN", 4, 0),
            ("UP AND A USED", 3, ST.UPA), ("FORCED BOMB DROPS", 3, ST.BDROP), ("OVERWORLD", 5, 0),
            *[(f"LEVEL {k}", 6, k - 1) for k in range(1, 10)], *[(f"SHRINE {c}", 7, k) for k, c in enumerate("ABCD")]]


FN_CRED = 0x4F                                        # (the gate: bank 9's CRED)
FN_RPIC = 0x51                                        # (owner 2026-12-11: bank 9's RPIC, the relics' pictures)
T = 0x0305                                            # the row's tiles (DynTileBuf + 3: column 0)


def _rows():
    """(rows (CreditsRow) in all, each row's palette)"""
    nrows = cr_row(max(CR_ROWS)) + 1
    pal = [0] * (nrows + 4)
    for line, what in CR_ROWS.items():
        pal[cr_row(line)] = CR_GAME_PAL.get(what, 0) if isinstance(what, int) else 0
    return nrows, pal


def credits9(org, rom, rooms, scells) -> Asm:
    """CRED (bank 9, FN_CRED from bank 2's CLINE through the gate): the credits' row CreditsRow ($050A) - the game's
    line, ours, or a stat (the file's card's: no card, no line) - into its tiles (T + column). rooms: [the rooms of
    Levels 1-9]; scells: [the cells of Shrines A-D] (None: no shrine lines)."""
    C = ST.CARD
    nrows, _ = _rows()
    scr, recs = [0] * nrows, []
    for line, what in CR_ROWS.items():
        row = cr_row(line)
        if isinstance(what, int):           # (the game's record, as it is: its length, column, tiles)
            at = R.off(2, rom[R.off(2, CR_RECS) + what] | rom[R.off(2, CR_RECS + 23) + what] << 8)
            recs.append(bytes(rom[at:at + 2 + rom[at]]))
            scr[row] = len(recs)
        elif what[0] == "t":
            t = tiles(what[1], len(what[1]))
            recs.append(bytes([len(t), (32 - len(t)) // 2]) + t)
            scr[row] = len(recs)
        elif what[0] == "s" and not (CR_STATS[what[1]][1] == 7 and not scells):
            scr[row] = 0x80 | what[1]
    a = Asm(org)
    a.label("cred").abs(0xAC, 0x050A).b(0xC0, nrows).br(0xB0, "cd_x").abs(0xB9, "cscr").br(0xF0, "cd_x")
    a.br(0x30, "cd_s").b(0xA8).abs(0xB9, "crlo").b(0x85, 0x00).abs(0xB9, "crhi").b(0x85, 0x01)
    # REC: the record at ($00) - its length, column, tiles
    a.label("rec").b(0xA0, 0x00, 0xB1, 0x00, 0x85, 0x02, 0xC8, 0xB1, 0x00, 0xAA, 0xC8)
    a.label("rc_l").b(0xB1, 0x00).abs(0x9D, T).b(0xC8, 0xE8, 0xC6, 0x02).br(0xD0, "rc_l")
    a.label("cd_x").b(0x60)
    # (a stat: the card ($09) - none, no line; its name, its number)
    a.label("cd_s").b(0x29, 0x7F, 0x85, 0x0F, 0xA0, 0x00, 0xA5, 0x16).br(0xF0, "cs_b").b(0xA0, ST.CARD_SIZE)
    a.label("cs_b").b(0x84, 0x09).abs(0xB9, C + ST.MAGIC).b(0xC9, ST.MAGIC_V).br(0xD0, "cd_x")
    a.b(0xA4, 0x0F).abs(0xB9, "cslo").b(0x85, 0x00).abs(0xB9, "cshi").b(0x85, 0x01).abs(0x20, "rec")
    a.b(0xA4, 0x0F).abs(0xB9, "csp").b(0x85, 0x0E).abs(0xB9, "csk")
    a.b(0xC9, 1).br(0xD0, "ck2")                    # (the time: 2H 13M 47S)
    a.b(0xA2, 17, 0xA9, ST.HOURS).abs(0x20, "cy").abs(0x20, "dec").b(0xA9, CHARS["H"]).abs(0x9D, T)
    a.b(0xE8, 0xE8, 0xA9, ST.MINS).abs(0x20, "cy").abs(0x20, "dec2").b(0xA9, CHARS["M"]).abs(0x9D, T)
    a.b(0xE8, 0xE8, 0xA9, ST.SECS).abs(0x20, "cy").abs(0x20, "dec2").b(0xA9, CHARS["S"]).abs(0x9D, T).b(0x60)
    a.label("ck2").b(0xC9, 2).br(0xD0, "ck3").b(0xA4, 0x16).abs(0xB9, DEATHS).b(0x85, 0x0B, 0xA9, 0x00, 0x85, 0x0C)
    a.label("cs_n").b(0xA2, 22).abs(0x4C, "d16")
    a.label("ck3").b(0xC9, 3).br(0xD0, "ck4").b(0xA5, 0x0E).abs(0x20, "cy").b(0x85, 0x0B).abs(0xB9, C + 1)
    a.b(0x85, 0x0C).abs(0x4C, "cs_n")
    a.label("ck4").b(0xC9, 4).br(0xD0, "ck5").b(0xA9, 0x00, 0x85, 0x0B, 0x85, 0x0C, 0xA2, 0x00)   # (the bosses: the sum)
    a.label("cb_l").b(0x8A, 0x18, 0x69, ST.KILLS).abs(0x20, "cy").b(0x18, 0x65, 0x0B, 0x85, 0x0B)
    a.br(0x90, "cb_n").b(0xE6, 0x0C)
    a.label("cb_n").b(0xE8, 0xE0, len(ST.BOSSES)).br(0x90, "cb_l").br(0xB0, "cs_n")
    a.label("ck5").b(0xC9, 5).br(0xD0, "ck6").b(0xA9, 0x00, 0x85, 0x0B, 0xA2, 0x00)   # (the overworld: its bits)
    a.label("co_l").b(0x8A, 0x18, 0x69, ST.OWB).abs(0x20, "cy")
    a.label("co_b").b(0x0A).br(0x90, "co_z").b(0xE6, 0x0B)
    a.label("co_z").br(0xD0, "co_b").b(0xE8, 0xE0, 16).br(0x90, "co_l").b(0xA9, 128).br(0xD0, "cs_of")
    # (a level's or shrine's rooms: those entered ($20) of its list)
    a.label("ck6").b(0xC9, 6).br(0xD0, "ck7").b(0xA6, 0x0E).abs(0xBD, "lvblk").b(0xA8).abs(0xB9, "lvflo").b(0x85, 0x00)
    a.abs(0xB9, "lvfhi").b(0x85, 0x01).abs(0xBD, "lvst").b(0xA8).abs(0xBD, "lvn")
    a.b(0x85, 0x0D, 0x48, 0xA9, 0x00, 0x85, 0x0B, 0x98, 0xAA)
    a.label("cc_l").abs(0xBC, "rlist").b(0xB1, 0x00, 0x29, 0x20).br(0xF0, "cc_n").b(0xE6, 0x0B)
    a.label("cc_n").b(0xE8, 0xC6, 0x0D).br(0xD0, "cc_l").b(0x68).br(0xD0, "cs_of")
    a.label("ck7").b(0xA9, SHRINE_MEM & 0xFF, 0x85, 0x00, 0xA9, SHRINE_MEM >> 8, 0x85, 0x01, 0xA5, 0x16)
    a.br(0xF0, "c7b").b(0xA9, (SHRINE_MEM + SHRINE_CELLS) & 0xFF, 0x85, 0x00)
    a.label("c7b").b(0xA6, 0x0E).abs(0xBD, "shst").b(0xA8).abs(0xBD, "shn")
    a.b(0x85, 0x0D, 0x48, 0xA9, 0x00, 0x85, 0x0B, 0x98, 0xAA)
    a.label("cs_l").abs(0xBC, "slist").b(0xB1, 0x00, 0x29, 0x20).br(0xF0, "cs_m").b(0xE6, 0x0B)
    a.label("cs_m").b(0xE8, 0xC6, 0x0D).br(0xD0, "cs_l").b(0x68)
    # (A of B: the count at 15-19, OF at 21, the total at 24)
    a.label("cs_of").b(0x48, 0xA9, 0x00, 0x85, 0x0C, 0xA2, 15).abs(0x20, "d16").b(0xA9, CHARS["O"]).abs(0x8D, T + 21)
    a.b(0xA9, CHARS["F"]).abs(0x8D, T + 22).b(0x68, 0xA2, 24).abs(0x4C, "dec")
    # CY: A = the card's byte A (Y its offset)
    a.label("cy").b(0x18, 0x65, 0x09, 0xA8).abs(0xB9, C).b(0x60)
    # DEC: A (0-255) at column X, no leading 0s (X past it); DEC2: A (0-99), two digits
    a.label("dec").b(0xA0, 0x00, 0x84, 0x0D)
    a.label("dc_h").b(0xC9, 100).br(0x90, "dc_t").b(0xE9, 100, 0xC8).br(0xD0, "dc_h")
    a.label("dc_t").b(0x48, 0x98).br(0xF0, "dc_t2").abs(0x9D, T).b(0xE8, 0xE6, 0x0D)
    a.label("dc_t2").b(0x68, 0xA0, 0x00)
    a.label("dc_tl").b(0xC9, 10).br(0x90, "dc_o").b(0xE9, 10, 0xC8).br(0xD0, "dc_tl")
    a.label("dc_o").b(0x48, 0x98, 0x05, 0x0D).br(0xF0, "dc_o2").b(0x98).abs(0x9D, T).b(0xE8)
    a.label("dc_o2").b(0x68).abs(0x9D, T).b(0xE8, 0x60)
    a.label("dec2").b(0xA0, 0x00)
    a.label("d2_l").b(0xC9, 10).br(0x90, "d2_o").b(0xE9, 10, 0xC8).br(0xD0, "d2_l")
    a.label("d2_o").b(0x48, 0x98).abs(0x9D, T).b(0xE8, 0x68).abs(0x9D, T).b(0xE8, 0x60)
    # D16: $0B-$0C at column X, 5 digits (no leading 0s)
    a.label("d16").b(0xA0, 0x00, 0x84, 0x0D)
    a.label("d16p").b(0xA9, 0x00, 0x85, 0x0A)
    a.label("d16s").b(0xA5, 0x0B, 0x38).abs(0xF9, "plo").b(0x85, 0x06, 0xA5, 0x0C).abs(0xF9, "phi").br(0x90, "d16e")
    a.b(0x85, 0x0C, 0xA5, 0x06, 0x85, 0x0B, 0xE6, 0x0A).br(0xD0, "d16s")
    a.label("d16e").b(0xA5, 0x0A, 0x05, 0x0D).br(0xD0, "d16w").b(0xC0, 0x04).br(0xD0, "d16n")
    a.label("d16w").b(0xA5, 0x0A).abs(0x9D, T).b(0xE6, 0x0D)
    a.label("d16n").b(0xE8, 0xC8, 0xC0, 0x05).br(0xD0, "d16p").b(0x60)
    a.label("plo").b(*[p & 0xFF for p in (10000, 1000, 100, 10, 1)])
    a.label("phi").b(*[p >> 8 for p in (10000, 1000, 100, 10, 1)])
    # data
    a.label("cscr").b(*scr)
    a.label("crlo").b(0)
    for k in range(len(recs)):
        a.out.append(("lo", f"crec{k}"))
    a.label("crhi").b(0)
    for k in range(len(recs)):
        a.out.append(("hi", f"crec{k}"))
    for k, r in enumerate(recs):
        a.label(f"crec{k}").b(*r)
    for name, key in (("cslo", "lo"), ("cshi", "hi")):
        a.label(name)
        for k in range(len(CR_STATS)):
            a.out.append((key, f"csname{k}"))
    a.label("csk").b(*[kind for _, kind, _ in CR_STATS])
    a.label("csp").b(*[p for _, _, p in CR_STATS])
    for k, (n, _, _) in enumerate(CR_STATS):
        a.label(f"csname{k}").b(len(n), 5, *tiles(n, len(n)))
    a.label("lvflo").b(LV_FLAGS[0] & 0xFF, LV_FLAGS[1] & 0xFF)
    a.label("lvfhi").b(LV_FLAGS[0] >> 8, LV_FLAGS[1] >> 8)

    def lists(groups):
        lst, st, n = [], [], []
        for rs in groups:
            st.append(len(lst)); n.append(len(rs) or 1); lst += list(rs) or [0]
        assert len(lst) <= 256, len(lst)
        return lst, st, n
    lst, st, n = lists(rooms)
    a.label("lvblk").b(*[0 if k < 6 else 1 for k in range(9)])
    a.label("lvst").b(*st)
    a.label("lvn").b(*n)
    a.label("rlist").b(*lst)
    lst, st, n = lists(scells or [[]] * 4)
    a.label("shst").b(*st)
    a.label("shn").b(*n)
    a.label("slist").b(*lst)
    return a


def _bank2_credits(org) -> Asm:
    """(over the game's own lines' logic, $AE63-$AEE1, which CLINE skips) CLINE: bank 9's CRED, then on; CATTR: the
    rows' attributes, a byte each 4 rows (CreditsRow / 4) - the palette of rows 0-1 (bits 0-3), of 2-3 (bits 4-7)."""
    nrows, pal = _rows()
    a = Asm(org)
    from .relics import GATE
    a.label("cline").b(0xA2, FN_CRED).abs(0x20, GATE).abs(0x4C, CR_NEXT)
    a.label("cattr")
    for g in range((nrows + 3) // 4):
        a.b((pal[4 * g] or pal[4 * g + 1]) * 5 + (pal[4 * g + 2] or pal[4 * g + 3]) * 80)
    assert a.org + len(a.bytes()) <= CR_NEXT, hex(a.org + len(a.bytes()))
    return a


def _code(org, prog, rows, seed_relics, nrel) -> Asm:
    """The screen's code and data (bank 2). Zero page within the frame (every mode's scratch): $00-$01 the
    program, $02 the list's row, $03 the window's first row, $04-$05 a text, $06-$07 an index and a source, $08 the
    window's rows written, $09 the card's offset, $0A a count, $0B-$0D scratch."""
    from .relics import NAMES as RN
    C = ST.CARD
    a = Asm(org)
    W = 0x2007
    # ---- FRAME ----
    a.label("frame").abs(0xAD, PAGE).b(0xC9, 0xFF).br(0xD0, "f_sh")
    a.b(0xA5, 0x28).br(0xD0, "f_as").b(0xA5, 0xF8, 0x29, 0x10).br(0xF0, "f_as")
    a.b(0xA9, 0x00).abs(0x8D, PAGE).abs(0x20, "draw").b(0x68, 0x68, 0x60)
    a.label("f_as").abs(0x4C, HIDE)
    a.label("f_sh").b(0x68, 0x68, 0xA5, 0xF8, 0x29, 0x10).br(0xF0, "f_w")
    a.abs(0xEE, PAGE).abs(0x20, "win").abs(0xCD, TOTAL).br(0x90, "f_nx")
    a.b(0xA9, 0xFF).abs(0x8D, PAGE).abs(0x4C, START_PATH)
    a.label("f_nx").abs(0x20, "draw")
    a.label("f_w").b(0x60)
    # WIN: A = PAGE * ROWS (X lost)
    a.label("win").b(0xA9, 0x00).abs(0xAE, PAGE).br(0xF0, "wn_x")
    a.label("wn_l").b(0x18, 0x69, ROWS, 0xCA).br(0xD0, "wn_l")
    a.label("wn_x").b(0x60)
    # ---- DRAW ----
    a.label("draw").b(0xA9, 0x00).abs(0x8D, 0x2001).b(0x85, 0xFE).abs(0x20, HIDE)   # (the video off: not
                                                                                  #  $E625, gambit.relics' TOV)
    a.b(0xA9, 0x00, 0x85, 0xFC, 0x85, 0xFD, 0x85, 0x5C, 0x85, 0x14, 0xA9, 0xFF).abs(0x8D, 0x0302)
    a.b(0xA5, 0xFF, 0x29, 0xF8, 0x85, 0xFF, 0x29, 0x7F).abs(0x8D, 0x2000)
    a.b(0xA9, 0x3F, 0xA0, 0x00).abs(0x20, "addr").b(0xA2, 0x00)
    a.label("d_p").abs(0xBD, "bgpal").abs(0x8D, W).b(0xE8, 0xE0, 0x10).br(0xD0, "d_p")
    a.b(0xA9, 0x0F).abs(0x8D, W).b(0xA2, 0x01)         # (the sprites' colors: the level's, as the game's)
    a.label("d_s").abs(0xBD, SPRITE_PAL).abs(0x8D, W).b(0xE8, 0xE0, 0x10).br(0xD0, "d_s")
    a.b(0xA9, 0x10 + (COLON >> 4), 0xA0, (COLON & 0x0F) << 4).abs(0x20, "addr").b(0xA2, 0x00)
    a.label("d_g").abs(0xBD, "colon").abs(0x8D, W).b(0xE8, 0xE0, 0x10).br(0xD0, "d_g")
    if nrel:                            # (the relics' pictures: background tiles RELIC_TILE.., drawn as sprites)
        a.b(0xA9, 0x10 + (RELIC_TILE >> 4), 0xA0, (RELIC_TILE & 0x0F) << 4).abs(0x20, "addr")
        # (owner 2026-12-11: 18 relics - their pictures in bank 9, RPIC writes them on through the gate)
        from .relics import GATE as G9
        a.b(0xA9, nrel, 0xA2, FN_RPIC).abs(0x20, G9)
    a.b(0xA9, 0x00, 0x85, 0x0E)          # ($0E: the next sprite's place)
    a.b(0xA9, (2 + 11) * 8).abs(0x8D, ICB)
    a.b(0xA9, 0x20, 0xA0, 0x00).abs(0x20, "addr")
    # rows 0-1 blank, 2 the header, 3 blank
    a.abs(0x20, "blank").abs(0x20, "outf").abs(0x20, "hdr").abs(0x20, "outf")
    # rows 4-27: the list's window
    a.b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "d_b").b(0xA2, ST.CARD_SIZE)
    a.label("d_b").b(0xA9, 0x00).abs(0x8D, PEND).b(0x86, 0x09).abs(0x20, "win").b(0x85, 0x03, 0xA9, 0x00, 0x85, 0x02, 0x85, 0x08, 0xA6, 0x09)
    a.abs(0xBD, C + ST.MAGIC).b(0xC9, ST.MAGIC_V).br(0xF0, "d_ok")
    a.abs(0x20, "nocard").abs(0x4C, "d_end")
    a.label("d_ok").abs(0x20, "run")
    a.label("d_end").b(0xA5, 0x02).abs(0x8D, TOTAL)
    a.label("d_pad").b(0xA5, 0x08, 0xC9, ROWS).br(0xB0, "d_ft").abs(0x20, "blank").abs(0x20, "outf").b(0xE6, 0x08)
    a.abs(0x4C, "d_pad")
    # rows 28 (PRESS START) and 29, the attributes
    a.label("d_ft").abs(0x20, "blank").abs(0x20, "outf")
    a.b(0xA2, 0x40, 0xA9, 0x00)
    a.label("d_at").abs(0x8D, W).b(0xCA).br(0xD0, "d_at")
    a.b(0xA9, 0x1E, 0x85, 0xFE, 0x60)
    # ADDR: the PPU address A:Y
    a.label("addr").abs(0xAE, 0x2002).abs(0x8D, 0x2006).abs(0x8C, 0x2006).b(0x60)
    # BLANK: the row buffer all spaces (X kept)
    a.label("blank").b(0x8A, 0x48, 0xA2, 27, 0xA9, 0x24)
    a.label("bl_l").abs(0x9D, ROWBUF).b(0xCA).br(0x10, "bl_l").b(0x68, 0xAA, 0x60)
    # OUTF: the row written (2 blanks, the 28, 2 blanks); OUT: written if inside the window, the row counted
    a.label("outf").b(0xA9, 0x24).abs(0x8D, W).abs(0x8D, W).b(0xA2, 0x00)
    a.label("of_l").abs(0xBD, ROWBUF).abs(0x8D, W).b(0xE8, 0xE0, 28).br(0xD0, "of_l")
    a.b(0xA9, 0x24).abs(0x8D, W).abs(0x8D, W).b(0x60)
    a.label("out").b(0xA5, 0x02, 0x38, 0xE5, 0x03).br(0x90, "ou_x").b(0xC9, ROWS).br(0xB0, "ou_x")
    a.abs(0x20, "outf").b(0xE6, 0x08)
    a.label("ou_x").b(0xE6, 0x02, 0x60)
    # HDR / FTR / NOCARD: a text into the buffer (the header with the page's number at its end)
    a.label("hdr").b(0xA2, 27)
    a.label("hd_l").abs(0xBD, "htext").abs(0x9D, ROWBUF).b(0xCA).br(0x10, "hd_l")
    a.abs(0xAD, PAGE).b(0x18, 0x69, 0x01).abs(0x8D, ROWBUF + 27).b(0x60)
    a.label("ftr").b(0xA2, 27)
    a.label("ft_l").abs(0xBD, "ftext").abs(0x9D, ROWBUF).b(0xCA).br(0x10, "ft_l").b(0x60)
    a.label("nocard").b(0xA2, 27)
    a.label("nc_l").abs(0xBD, "nctext").abs(0x9D, ROWBUF).b(0xCA).br(0x10, "nc_l").abs(0x4C, "out")
    # COPY: 28 tiles from ($04) into the buffer
    a.label("copy").b(0xA0, 27)
    a.label("cp_l").b(0xB1, 0x04).abs(0x99, ROWBUF).b(0x88).br(0x10, "cp_l").b(0x60)
    # PUTN: $0A tiles from ($04) at column X (X advanced)
    a.label("putn").b(0xA0, 0x00)
    a.label("pn_l").b(0xB1, 0x04).abs(0x9D, ROWBUF).b(0xE8, 0xC8, 0xC4, 0x0A).br(0xD0, "pn_l").b(0x60)
    # MNAME / RNAME / SNAME: ($04) = the name of major A / relic A / source A
    for lab, tab in (("sname", "s"),):
        a.label(lab).b(0xA8).abs(0xB9, tab + "lo").b(0x85, 0x04).abs(0xB9, tab + "hi").b(0x85, 0x05, 0x60)
    # DEC: A (0-255) in decimal at column X (no leading zeros; X advanced). DEC2: two digits (X advanced).
    a.label("dec").b(0xA0, 0x00, 0x84, 0x0B)
    a.label("dc_h").b(0xC9, 100).br(0x90, "dc_t").b(0xE9, 100, 0xC8).br(0xD0, "dc_h")
    a.label("dc_t").b(0x48, 0x98).br(0xF0, "dc_t2").abs(0x9D, ROWBUF).b(0xE8, 0xE6, 0x0B)
    a.label("dc_t2").b(0x68, 0xA0, 0x00)
    a.label("dc_tl").b(0xC9, 10).br(0x90, "dc_o").b(0xE9, 10, 0xC8).br(0xD0, "dc_tl")
    a.label("dc_o").b(0x48, 0x98, 0x05, 0x0B).br(0xF0, "dc_o2").b(0x98).abs(0x9D, ROWBUF).b(0xE8)
    a.label("dc_o2").b(0x68).abs(0x9D, ROWBUF).b(0xE8, 0x60)
    a.label("dec2").b(0xA0, 0x00)
    a.label("d2_l").b(0xC9, 10).br(0x90, "d2_o").b(0xE9, 10, 0xC8).br(0xD0, "d2_l")
    a.label("d2_o").b(0x48, 0x98).abs(0x9D, ROWBUF).b(0xE8, 0x68).abs(0x9D, ROWBUF).b(0xE8, 0x60)
    # OWNED: Y = a major: Z set when it is held now (X kept)
    a.label("owned").abs(0x8E, TMPX).abs(0xBE, "oslot").abs(0xB9, "oval").br(0xF0, "ow_a")
    a.abs(0xBD, 0x0600).abs(0xAE, TMPX).abs(0xD9, "oval").b(0x60)
    a.label("ow_a").abs(0xBD, 0x0600).abs(0xAE, TMPX).b(0xC9, 0x00).br(0xF0, "ow_n").b(0xA9, 0x00, 0x60)   # (any)
    a.label("ow_n").b(0xA9, 0x01, 0x60)
    # CARDY: Y = the card byte at offset A (+ $09); A = it
    a.label("cardy").b(0x18, 0x65, 0x09, 0xA8).abs(0xB9, C).b(0x60)
    # ---- RUN: the program ----
    a.label("run").b(0xA9).out.append(("lo", "prog"))
    a.b(0x85, 0x00, 0xA9).out.append(("hi", "prog"))
    a.b(0x85, 0x01)
    a.label("r_l").b(0xA0, 0x00, 0xB1, 0x00).br(0xD0, "r_p").b(0x60)
    # (a group's blank row after it waits: written before the next row, dropped at a new page)
    a.label("r_p").b(0xC9, 8).br(0xF0, "r_pc").abs(0xAD, PEND).br(0xF0, "r_ld").abs(0x20, "blank").abs(0x20, "out")
    a.label("r_pc").b(0xA9, 0x00).abs(0x8D, PEND)
    a.label("r_ld").b(0xA0, 0x00, 0xB1, 0x00)
    a.label("r_1").b(0xC9, 1).br(0xD0, "r_2").abs(0x20, "ptr12").abs(0x20, "copy").abs(0x20, "out").b(0xA9, 3)
    a.abs(0x4C, "adv")
    a.label("r_2").b(0xC9, 2).br(0xD0, "r_3").abs(0x20, "ptr12").abs(0x20, "copy").abs(0x20, "time")
    a.abs(0x20, "out").b(0xA9, 3).abs(0x4C, "adv")
    a.label("r_3").b(0xC9, 3).br(0xD0, "r_4").abs(0x20, "ptr12").abs(0x20, "copy").b(0xA2, 25).abs(0xAD, LVS)
    a.abs(0x20, "dec").abs(0x20, "out").b(0xA9, 3).abs(0x4C, "adv")
    a.label("r_4").b(0xC9, 9).br(0xD0, "r_8").b(0xC8, 0xB1, 0x00, 0x85, 0x0F, 0xC8, 0xB1, 0x00, 0x85, 0x07)
    a.b(0xC8, 0xB1, 0x00, 0x48, 0xC8, 0xB1, 0x00).abs(0x8D, ALWAYS).b(0x68).abs(0x20, "group")
    a.b(0xA9, 5).abs(0x4C, "adv")
    a.label("r_8").b(0xC9, 8).br(0xD0, "r_6").b(0xA5, 0x02)    # (a new page: the row on to the next ROWS)
    a.label("r8_l").b(0xC9, ROWS).br(0x90, "r8_m").b(0xE9, ROWS).br(0xB0, "r8_l")
    a.label("r8_m").b(0xC9, 0x00).br(0xF0, "r8_x").b(0x49, 0xFF, 0x38, 0x69, ROWS, 0x18, 0x65, 0x02, 0x85, 0x02)
    a.label("r8_x").b(0xA9, 1).abs(0x4C, "adv")
    a.label("r_6").b(0xC9, 6).br(0xD0, "r_10").b(0xC8, 0xB1, 0x00, 0x85, 0x07, 0xC8, 0xB1, 0x00, 0x85, 0x04)
    a.b(0xC8, 0xB1, 0x00, 0x85, 0x05).abs(0x20, "copy").b(0xA9, CHARS["X"]).abs(0x8D, ROWBUF + 22)
    a.b(0xA5, 0x07, 0x18, 0x69, ST.KILLS).abs(0x20, "cardy").b(0xA2, 24).abs(0x20, "dec")
    a.abs(0x20, "out").b(0xA9, 4).abs(0x4C, "adv")
    a.label("r_10").b(0xC9, 10).br(0xD0, "r_11").abs(0x20, "ptr12").abs(0x20, "invrow").b(0xA9, 4).abs(0x4C, "adv")
    a.label("r_11").b(0xC9, 11).br(0xD0, "r_x").abs(0x20, "ptr12").abs(0x20, "copy")
    for col, addr in ((7, 0x066D), (16, 0x066E), (26, 0x0658)):
        a.b(0xA2, col).abs(0xAD, addr).abs(0x20, "dec")
    a.abs(0x20, "out").b(0xA9, 3).abs(0x4C, "adv")
    a.label("r_x").b(0x60)
    a.label("adv").b(0x18, 0x65, 0x00, 0x85, 0x00).br(0x90, "adv2").b(0xE6, 0x01)
    a.label("adv2").abs(0x4C, "r_l")
    a.label("ptr12").b(0xC8, 0xB1, 0x00, 0x85, 0x04, 0xC8, 0xB1, 0x00, 0x85, 0x05, 0x60)
    # TIME: H:MM:SS.CC from column 15
    a.label("time").b(0xA2, 15, 0xA9, ST.HOURS).abs(0x20, "cardy").abs(0x20, "dec")
    for part, sep in ((ST.MINS, COLON), (ST.SECS, COLON), (ST.SUB, CHARS["."])):
        a.b(0xA9, sep).abs(0x9D, ROWBUF).b(0xE8, 0xA9, part).abs(0x20, "cardy")
        if part == ST.SUB:
            a.b(0xA8).abs(0xB9, "csec")
        a.abs(0x20, "dec2")
    a.b(0x60)
    # GROUP (A: its label - a source, or 23 INVENTORY; $0F: 0 the items from source $07, 1 the majors held never
    # taken, 2 the majors held): its pictures, ICONS a row, the label on the first; a blank row after. None: no rows.
    a.label("group").abs(0x8D, LABEL).b(0xA9, 0x00, 0x85, 0x06).abs(0x8D, FIRST).abs(0x8D, NICON)
    a.label("gp_l").abs(0x20, "match").br(0xD0, "gp_n")
    a.abs(0xAD, NICON).br(0xD0, "gp_i")
    # a new row: the label on the first, where its pictures go
    a.abs(0x20, "blank").abs(0xAD, FIRST).br(0xD0, "gp_y").abs(0xEE, FIRST).abs(0xAD, LABEL).abs(0x20, "sname")
    a.b(0xA2, 0x00, 0xA9, SRC_W, 0x85, 0x0A).abs(0x20, "putn")
    a.label("gp_y").abs(0x20, "vis")
    a.label("gp_i").abs(0x20, "icon").abs(0xEE, NICON).abs(0xAD, NICON).b(0xC9, ICONS).br(0x90, "gp_n")
    a.abs(0x20, "gp_f")
    a.label("gp_n").b(0xE6, 0x06, 0xA5, 0x06, 0xC9, len(ST.MAJORS) + nrel).br(0x90, "gp_l")
    a.abs(0xAD, NICON).br(0xF0, "gp_e").abs(0x20, "gp_f")
    a.label("gp_e").abs(0xAD, FIRST).br(0xD0, "gp_sp").abs(0xAD, ALWAYS).b(0x29, 0x01).br(0xF0, "gp_x")
    a.abs(0x20, "blank").abs(0xAD, LABEL).abs(0x20, "sname").b(0xA2, 0x00, 0xA9, SRC_W, 0x85, 0x0A).abs(0x20, "putn")
    a.abs(0x20, "gp_f")                                             # (ALWAYS: the label, no pictures)
    a.label("gp_sp").abs(0xAD, ALWAYS).b(0x29, 0x02).br(0xD0, "gp_x")   # (tight: none)
    a.b(0xA9, 0x01).abs(0x8D, PEND).b(0x60)                         # (a blank row after the group, waiting)
    a.label("gp_x").b(0x60)
    a.label("gp_f").abs(0x20, "out").abs(0x20, "blank").abs(0x20, "out").b(0xA9, 0x00).abs(0x8D, NICON).b(0x60)
    # INVROW (($04) the row: slots, each its candidates then $FE; $FF the end): each slot's first held, in place
    a.label("invrow").abs(0x20, "blank").b(0xA9, 0x00).abs(0x8D, NICON).b(0x85, 0x0C).abs(0x20, "vis")
    a.b(0xA9, 2 * 8).abs(0x8D, ICB)
    a.label("ir_s").b(0xA4, 0x0C, 0xB1, 0x04, 0xC9, 0xFF).br(0xF0, "ir_x")
    a.label("ir_c").b(0xA4, 0x0C, 0xB1, 0x04, 0xE6, 0x0C, 0xC9, 0xFE).br(0xF0, "ir_n")
    a.b(0x85, 0x06, 0xA8).abs(0x20, "owned").br(0xD0, "ir_c").abs(0x20, "iconm")
    a.label("ir_k").b(0xA4, 0x0C, 0xB1, 0x04, 0xE6, 0x0C, 0xC9, 0xFE).br(0xD0, "ir_k")
    a.label("ir_n").abs(0xEE, NICON).abs(0x4C, "ir_s")
    a.label("ir_x").b(0xA9, (2 + 11) * 8).abs(0x8D, ICB).b(0xA0, 0x03, 0xB1, 0x00).br(0x30, "ir_o").abs(0x20, "spent")
    a.label("ir_o").abs(0x20, "out").abs(0x20, "blank").abs(0x4C, "out")
    # SPENT (A: k): SPENT_NAMES[k] at SPENT_COL, the card's SPENT + 2k (16 bits) at SPENT_NUM (5 digits, no leading 0s)
    a.label("spent").b(0x0A, 0x48, 0x0A, 0x0A, 0xA8, 0xA2, SPENT_COL)
    a.label("sp_l").abs(0xB9, "spnames").abs(0x9D, ROWBUF).b(0xE8, 0xC8, 0xE0, SPENT_COL + 8).br(0xD0, "sp_l")
    a.b(0x68, 0x48, 0x18, 0x69, ST.SPENT).abs(0x20, "cardy").b(0x85, 0x0B).abs(0xB9, ST.CARD + 1).b(0x85, 0x0C, 0x68)
    a.b(0xA2, SPENT_NUM)
    a.label("d16").b(0xA0, 0x00, 0x84, 0x0D)       # D16: $0B-$0C at column X, 5 digits (no leading 0s)
    a.label("d16p").b(0xA9, 0x00, 0x85, 0x0A)
    a.label("d16s").b(0xA5, 0x0B, 0x38).abs(0xF9, "plo").b(0x85, 0x06, 0xA5, 0x0C).abs(0xF9, "phi").br(0x90, "d16e")
    a.b(0x85, 0x0C, 0xA5, 0x06, 0x85, 0x0B, 0xE6, 0x0A).br(0xD0, "d16s")
    a.label("d16e").b(0xA5, 0x0A, 0x05, 0x0D).br(0xD0, "d16w").b(0xC0, 0x04).br(0xD0, "d16n")
    a.label("d16w").b(0xA5, 0x0A).abs(0x9D, ROWBUF).b(0xE6, 0x0D)
    a.label("d16n").b(0xE8, 0xC8, 0xC0, 0x05).br(0xD0, "d16p").b(0x60)
    a.label("plo").b(*[p & 0xFF for p in (10000, 1000, 100, 10, 1)])
    a.label("phi").b(*[p >> 8 for p in (10000, 1000, 100, 10, 1)])
    a.label("spnames").b(*[t for n in SPENT_NAMES for t in tiles(n, 8)])
    # VIS: $0D = the Y of the pictures of a row starting now (both its rows in the window), else $FF
    a.label("vis").b(0xA9, 0xFF, 0x85, 0x0D, 0xA5, 0x02, 0x38, 0xE5, 0x03).br(0x90, "vs_x").b(0xC9, ROWS - 1)
    a.br(0xB0, "vs_x").b(0x18, 0x69, TOP, 0x0A, 0x0A, 0x0A, 0x38, 0xE9, 0x01, 0x85, 0x0D)
    a.label("vs_x").b(0x60)
    # MATCH ($06 an item: a major, then the relics): Z set when it belongs in the group
    a.label("match").b(0xA5, 0x0F, 0xC9, 3).br(0xD0, "mt_2").b(0xA5, 0x06, 0xC9, len(ST.MAJORS)).br(0x90, "mt_x")
    a.b(0x38, 0xE9, len(ST.MAJORS), 0x18, 0x69, ST.REL_SRC).abs(0x20, "cardy").br(0xF0, "mt_x").b(0xA9, 0x00, 0x60)
    a.label("mt_2").b(0xC9, 2).br(0xF0, "mt_o").b(0xA5, 0x06, 0xC9, len(ST.MAJORS)).br(0xB0, "mt_r")
    a.b(0x18, 0x69, ST.MAJ_SRC).abs(0x20, "cardy").b(0xA6, 0x0F).br(0xD0, "mt_s").b(0xC5, 0x07, 0x60)
    a.label("mt_s").b(0xC9, 0x00).br(0xD0, "mt_x")                  # (START: never taken, and held)
    a.label("mt_o").b(0xA5, 0x06, 0xC9, len(ST.MAJORS)).br(0xB0, "mt_x").b(0xA8).abs(0x4C, "owned")
    a.label("mt_r").b(0xA6, 0x0F).br(0xD0, "mt_x").b(0x38, 0xE9, len(ST.MAJORS), 0x18, 0x69, ST.REL_SRC)
    a.abs(0x20, "cardy").b(0xC5, 0x07, 0x60)
    a.label("mt_x").b(0xA9, 0x01, 0x60)                              # (Z clear)
    # ICON (item $06, NICON its place in the row; $0D its sprites' Y or $FF): its sprites, if there's room
    a.label("icon").b(0x38).br(0xB0, "ic_0")
    a.label("iconm").b(0x18)                                          # (an item screen entry: never a relic)
    a.label("ic_0").b(0x08, 0xA5, 0x0D, 0xC9, 0xFF).br(0xD0, "ic_1").b(0x28, 0x60)
    a.label("ic_1").abs(0xAD, NICON).b(0x0A, 0x0A, 0x0A, 0x0A, 0x18).abs(0x6D, ICB).abs(0x8D, ICX)
    a.b(0x28, 0xA5, 0x06).br(0x90, "ic_m").b(0xC9, len(ST.MAJORS)).br(0xB0, "ic_r")
    a.label("ic_m").b(0x0A, 0x0A, 0x0A, 0xA8, 0xA2, 0x02)           # (a major: SPR, 8 bytes - two sprites: dx, tile, attr, used)
    a.label("ic_l").abs(0xB9, "spr").b(0xC9, 0xFF).br(0xF0, "ic_n").abs(0x20, "oam")
    a.label("ic_n").b(0xC8, 0xC8, 0xC8, 0xC8, 0xCA).br(0xD0, "ic_l")
    a.label("ic_x").b(0x60)
    a.label("ic_r").b(0x38, 0xE9, len(ST.MAJORS), 0xA8)            # (a relic j: its picture's tiles, its colors)
    a.b(0x98, 0x0A, 0x18, 0x69, RELIC_TILE + 1).abs(0x8D, ICT).abs(0xB9, "rpal").abs(0x8D, ICA)
    a.b(0xA9, 4).abs(0x8D, ICD).abs(0x4C, "oam2")
    # OAM (Y: an SPR entry - dx, tile, attr): the sprite at ICX + dx, row $0D
    a.label("oam").abs(0xB9, "spr").abs(0x8D, ICD).abs(0xB9, "spr1").abs(0x8D, ICT).abs(0xB9, "spr2")
    a.abs(0x8D, ICA)
    a.label("oam2").b(0x8A, 0x48, 0xA6, 0x0E, 0xE0, 0xFC).br(0xB0, "om_x")
    a.b(0xA5, 0x0D).abs(0x9D, 0x0200).abs(0xAD, ICT).abs(0x9D, 0x0201).abs(0xAD, ICA).abs(0x9D, 0x0202)
    a.abs(0xAD, ICX).b(0x18).abs(0x6D, ICD).abs(0x9D, 0x0203).b(0xE8, 0xE8, 0xE8, 0xE8, 0x86, 0x0E)
    a.label("om_x").b(0x68, 0xAA, 0x60)
    # ---- data ----
    a.label("bgpal").b(*BG_PAL)
    a.label("colon").b(*COLON_PATTERN)
    a.label("htext").b(*tiles("LINK'S GAMBIT STATS   PAGE", 28))
    a.label("ftext").b(*tiles("PRESS START", 28))
    a.label("nctext").b(*tiles("NO STATS FOR THIS FILE", 28))
    a.label("nothing").b(*tiles("NOTHING", 13))
    a.label("csec").b(*[min(99, f * 100 // 60) for f in range(61)])
    a.label("oslot").b(*[OWN[n][0] for n, _ in ST.MAJORS], *[e[1] for e in EXTRAS])
    a.label("oval").b(*[OWN[n][1] for n, _ in ST.MAJORS], *[e[2] for e in EXTRAS])
    a.label("sorder").b(*SRC_ORDER, 0xFF)
    spr = []
    for code in [c for _, c in ST.MAJORS] + [e[3] for e in EXTRAS]:
        es = [(dx & 0xFF, t, at, 0) for dx, t, at in SPRITES[code]] + [(0xFF, 0, 0, 0)] * 2
        spr += [x for e in es[:2] for x in e]
    a.label("spr").b(*spr)
    for k in (1, 2):
        a.labels[f"spr{k}"] = a.labels["spr"] + k
    from .relics import CATALOG, picture, PICTURES
    a.label("rpal").b(*([CATALOG[n][2] for n in seed_relics[:nrel]] or [0]))
    lab = labels(TRI[0])
    names = [("s", lab[s], SRC_W) for s in range(RELICS + 1)]
    for t in "s":
        labs = [f"n{k}" for k, (tt, _, _) in enumerate(names) if tt == t] or ["names_end"]
        a.label(t + "lo").out += [("lo", l) for l in labs]
        a.label(t + "hi").out += [("hi", l) for l in labs]
    for k, (_, text, w) in enumerate(names):
        a.label(f"n{k}").b(*tiles(text, w))
    a.label("names_end")
    for k, r in enumerate(rows):
        a.label(f"srow{k}").b(*r)
    for k, row in enumerate(INV_ROWS):
        a.label(f"ispec{k}").b(*[x for slot in row for x in [IDX[n] for n in slot] + [0xFE]], 0xFF)
    a.label("prog")
    for c in prog:
        for x in c:
            if isinstance(x, tuple) and x[0] == "spec":
                k = INV_ROWS.index(x[1])
                a.out += [("lo", f"ispec{k}"), ("hi", f"ispec{k}")]
            elif isinstance(x, tuple):
                a.out += [("lo", f"srow{x[1]}"), ("hi", f"srow{x[1]}")]
            else:
                a.b(x)
    return a


TRI = [None]


def rpic9(org: int, seed_relics) -> Asm:
    """RPIC (bank 9, FN_RPIC from the card's draw, the PPU's address set; the argument: how many): the seed's relics'
    pictures (32 bytes each) on to $2007."""
    from .relics import picture, PICTURES
    nrel = min(len(seed_relics), ST.N_RELICS)
    a = Asm(org)
    a.label("rpic").b(0xA9).out.append(("lo", "rp_t"))
    a.b(0x85, 0x04, 0xA9).out.append(("hi", "rp_t"))
    a.b(0x85, 0x05, 0xA2, max(nrel, 1))
    a.label("rp_r").b(0xA0, 0x00)
    a.label("rp_l").b(0xB1, 0x04).abs(0x8D, 0x2007).b(0xC8, 0xC0, 32).br(0xD0, "rp_l")
    a.b(0xA5, 0x04, 0x18, 0x69, 32, 0x85, 0x04).br(0x90, "rp_c").b(0xE6, 0x05)
    a.label("rp_c").b(0xCA).br(0xD0, "rp_r").b(0x60)
    a.label("rp_t").b(*(b"".join(picture(PICTURES[n]) for n in seed_relics[:nrel]) or bytes(32)))
    return a


def apply(rom: bytearray, seed_relics, forms=None, tri=None, seed=None, shrines=True) -> dict:
    """The screen (bank 2) and its hook. seed_relics: the seed's relics (gambit.relics' order), or (). (owner
    2026-12-10) the credits' stats: CLINE (bank 2, over the game's line logic) to bank 9's CRED (gambit.stats.prepare
    registers it: credits9)."""
    R.expect(rom, R.off(2, FRAME_AT), FRAME_BYTES, "statscreen: the ending's last submode")
    for at, old in (CR_MASK, CR_WALL, CR_ATTR, CR_END, CR_PAGES):
        R.expect(rom, R.off(2, at), old, f"statscreen: the credits ({at:04X})")
    prog, rows = program(seed_relics, forms, tri, seed, shrines)
    TRI[0] = tri
    nrel = min(len(seed_relics), ST.N_RELICS)
    a = _code(space.next_free(rom, "bank2b"), prog, rows, seed_relics, nrel)
    assert space.alloc(rom, "bank2b", a.bytes()) == a.org
    L = a.labels
    rom[R.off(2, FRAME_AT):R.off(2, FRAME_AT) + 3] = bytes([0x20, L["frame"] & 0xFF, L["frame"] >> 8])
    c = _bank2_credits(CR_MASK[0] + 3)
    rom[R.off(2, c.org):R.off(2, c.org) + len(c.bytes())] = c.bytes()
    C = c.labels
    j = lambda op, lab: bytes([op, C[lab] & 0xFF, C[lab] >> 8])
    rom[R.off(2, CR_MASK[0]):R.off(2, CR_MASK[0]) + 3] = j(0x4C, "cline")
    rom[R.off(2, CR_WALL[0]) + 1] = CR_FRAME
    rom[R.off(2, CR_PAGES[0]) + 1] = 8
    rom[R.off(2, CR_ATTR[0]):R.off(2, CR_ATTR[0]) + 3] = j(0xB9, "cattr")
    end = 2 * 240 + 0x78 + 8 * CR_DELTA         # (the scroll: the game's, and the frame's rows more)
    rom[R.off(2, CR_END[0]):R.off(2, CR_END[0]) + 4] = bytes([end // 240, end // 240, end % 240, end % 240])
    return L
