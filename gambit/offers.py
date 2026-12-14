"""Offers (owner 2026-12-02, from Legend of Link 1.0): the shops' wares and the Choose wisely old men's items by
Link's level, the seed's prices, and the secret caves' amounts.

Link's level is his heart containers (1-16). data/old_men_shops.tsv (Legend of Link's) gives, per level (1-3 as one,
then 4-16), every item's odds for the old men and for the shops. When the seed is built each list's odds for each
level are rolled into a line (weighted, no repeats: likelier items tend to come first): one line per level for the
old men, and for each of the four shop kinds (A-D) its own. An offer is the first items of the line Link can get:
an item he has (or can't use: silver arrows without the bow) is skipped; a higher tier whose lower one he lacks gives
the lower one (magical sword -> white -> wood, red candle -> blue, red ring -> blue, silver arrows -> arrows, magic
boomerang -> boomerang); no item twice. Nothing is saved: an offer is worked out again at each visit, so it changes
when Link levels up.

  old men   two items, free (take one, the other is gone; gambit.oldman); none left: a red potion
  shops     three, at the seed's prices (each item's Legend of Link price, +-20% per shop kind); Shop D (one on the
            Gambit overworld) offers one level higher (at most 16). Buy one and the others are gone, and the shop
            stays closed (as a take-any cave remembers its take). Each kind has its own words:
              A  YOU CAN ONLY BUY ONE.
              B  BUY ONE AND THE OTHERS / ARE GONE.
              C  IF YOU DON'T BUY NOW, / MY WARES MAY CHANGE / ONCE YOU LEVEL UP.
              D  I HAVE BETTER WARES / THAN THE OTHERS.
  decks     (owner 2026-12-12, Item Shop Decks: on / off / random, Gambitomize only) each shop kind a deck instead:
            SHOP_DECK_ODDS rolled once by the seed (lasting items only), the same line at every level (no level-up
            for Shop D either; the bomb upgrade offered by the shops till Link carries 32 less two upgrades, not just
            once - room for the deck's and an old man's; the old men still once), then the kind's fallback (SHOP_DECK_FALLBACK); an offer is still PICK's first three
            Link can get, and a purchase still closes the shop. No triforce hold-back in the shops (bank 8's HSHOP). gambit.overworld.deck_shops takes the shops down to A 3, B 2, C 2, D 1 (one door repair, the rest
            small and medium secrets); Shop C says IF YOU GET ONE OF THESE / ELSEWHERE, I'LL / REPLACE IT!
  secrets   each size's amount rolled once per seed (every cave of that size the same): small 1-20, medium 20-45,
            large 51-150.

Not in the vanilla game, so left out of Legend of Link's table: the blue book. The bomb upgrade (gambit.bombup) is
in, at its odds; its price the seed's (every shop the same).

How (bank 1; no cost in play: everything runs once, as a cave or the old man's room loads):
  the lines   5 bits an item, packed (70 lines, ~1,000 items in ~620 bytes), with a length per line.
  PICK        A = the line, X = how many: P = the items (indexes), N = how many found.
  shops       InitCave's STA $0415 (the quote, $8606) becomes JSR SHOP: for shop types $77-$7A, the quote (SHOP_QUOTES:
              written over four quotes no first-quest place says any more, so no room is used) and the three wares and prices written into the cave table in RAM ($6A7E / $6ABA + 3 * cave), their flag
              bits kept, before InitCave copies them. InitCave's take test (CMP #$7B at $85E2) becomes CMP #$77: the
              shops remember a purchase."""
import os
import random

from . import rom as R, space
from .asm import Asm

HERE = os.path.dirname(os.path.abspath(__file__))
SWORD, ARROWS, BOW, CANDLE, RECORDER, WAND, RAFT, BOOK, RING, LADDER, MAGIC_KEY, BRACELET = (
    0x57, 0x59, 0x5A, 0x5B, 0x5C, 0x5F, 0x60, 0x61, 0x62, 0x63, 0x64, 0x65)
BOOMERANG, MAGIC_BOOMERANG, SHIELD, BAIT, KEYS, BOMBS, MAX_BOMBS = 0x74, 0x75, 0x76, 0x5D, 0x6E, 0x58, 0x7C
POTION, LETTER = 0x5E, 0x66
ANY = (0, 0, 0)
# (name, item code, (address in page $06, lo, hi): offered while lo <= [addr] < hi (hi 0: no bound), lower tier)
ITEMS = [
    ("boomerang", 0x1D, (BOOMERANG, 0, 1), None),
    ("blue candle", 0x06, (CANDLE, 0, 1), None),
    ("bait", 0x04, (BAIT, 0, 1), None),
    ("power bracelet", 0x14, (BRACELET, 0, 1), None),
    ("raft", 0x0C, (RAFT, 0, 1), None),
    ("white sword", 0x02, (SWORD, 1, 2), "wood sword"),
    ("bow", 0x0A, (BOW, 0, 1), None),
    ("arrows", 0x08, (ARROWS, 0, 1), None),
    ("wand", 0x10, (WAND, 0, 1), None),
    ("ladder", 0x0D, (LADDER, 0, 1), None),
    ("recorder", 0x05, (RECORDER, 0, 1), None),
    ("red book", 0x11, (BOOK, 0, 1), None),
    ("blue ring", 0x12, (RING, 0, 1), None),
    ("red candle", 0x07, (CANDLE, 1, 2), "blue candle"),
    ("magic shield", 0x1C, (SHIELD, 0, 1), None),
    ("key", 0x19, (KEYS, 0, 1), None),
    ("bomb pack", 0x00, (BOMBS, 0, 5), None),
    ("pity heart", 0x22, ANY, None),
    ("magic boomer", 0x1E, (MAGIC_BOOMERANG, 0, 1), "boomerang"),
    ("silver arrows", 0x09, (ARROWS, 1, 2), "arrows"),
    ("magical sword", 0x03, (SWORD, 2, 3), "white sword"),
    ("red ring", 0x13, (RING, 1, 2), "blue ring"),
    ("magic key", 0x0B, (MAGIC_KEY, 0, 1), None),
    ("wood sword", 0x01, (SWORD, 0, 1), None),       # (no odds: the white sword's lower tier)
    ("bomb upgrade", 0x28, (MAX_BOMBS, 0, 32), None),   # (gambit.bombup: below 32 bombs; one from an old man / a
                                                     #  shop: no more from them, OK8)
    ("relic", 0x25, ANY, None),                      # (owner 2026-12-04, Relics on: gambit.relics' picture slot 1;
                                                     #  which relic, and whether any: OK8)
    # (owner 2026-12-12, Item Shop Decks: the fallbacks once a deck is dry - keys and bombs always, unlike the old
    # men's "key" and "bomb pack")
    ("blue potion", 0x1F, (POTION, 0, 2), None),     # (a blue potion over a blue one: red)
    ("letter", 0x15, (LETTER, 0, 1), None),
    ("keys", 0x19, ANY, None),
    ("bombs", 0x00, ANY, None),
]
NAMES = [i[0] for i in ITEMS]
# the second conditions (1-3): the magic boomerang (has the boomerang), the boomerang (no magic one), silver (the bow)
COND2 = {"boomerang": (MAGIC_BOOMERANG, 0, 1), "magic boomer": (BOOMERANG, 1, 0), "silver arrows": (BOW, 1, 0)}
LEFT_OUT = ("blue book",)            # (owner 2026-12-04: the bomb upgrade in, Legend of Link's odds)
PRICES = {"key": 20, "bomb pack": 5, "bait": 20, "pity heart": 10, "arrows": 40, "silver arrows": 150,
          "blue candle": 40, "red candle": 80, "boomerang": 40, "magic boomer": 50, "power bracelet": 50, "raft": 50,
          "ladder": 75, "recorder": 75, "bow": 80, "wand": 125, "white sword": 150, "magical sword": 225,
          "magic shield": 50, "blue ring": 150, "red ring": 225, "red book": 75, "magic key": 200, "wood sword": 50,
          "bomb upgrade": 75, "relic": 1, "blue potion": 40, "letter": 50, "keys": 20, "bombs": 5}   # (the relic: never in a shop's line)
BANDS = 14                              # levels 1-3, 4, 5, ..., 16
KINDS = 5                               # the old men, shops A-D
SHOP_TYPES = range(0x77, 0x7B)          # shops A-D ($6A + cave $0D-$10)
WORDS = [["YOU CAN ONLY BUY ONE."],
         ["BUY ONE AND THE OTHERS", "ARE GONE."],
         ["IF YOU DON'T BUY NOW,", "MY WARES MAY CHANGE", "ONCE YOU LEVEL UP."],
         ["I HAVE BETTER WARES", "THAN THE OTHERS."]]
QUOTES = 0x8000                         # bank 1: the quotes' pointers
# the shops' words over quotes no first-quest place says any more: $0E (the shops' old BUY SOMETHIN' WILL YA!),
# $15 / $18 / $20 (the Level 3 / 5 / 8 old men the Choose wisely old men replaced); each fits its old one
SHOP_QUOTES = (0x0E, 0x18, 0x15, 0x20)  # shops A-D
QUOTE_STORE = 0x8606                    # bank 1, InitCave: STA $0415
TAKE_TEST = 0x85E2                      # bank 1, InitCave: CMP #$7B
CAVE_PRICES = 0x1864C                   # (file) the cave table's prices (LevelBlockOW + $23C): 20 caves x 3
SECRETS = {0x13: (1, 20), 0x11: (20, 45), 0x12: (51, 150)}   # cave index: small (10), medium (30), large (100)
WARES, PRICE_RAM = 0x6A7E, 0x6ABA
HEARTS = 0x066F
# RAM: the picks and the shop's kind in the stack page's unused bottom ($0160-$0163; gambit.oldman $0170,
# gambit.leveling $0174-$0175); the rest the zero page's scratch $00-$0C (free while a cave or room starts: InitCave
# itself uses $00-$03 after the hook, and nothing it returns to keeps a value there)
P, KIND = 0x0160, 0x0163
N, WANT, BP, LEFT, CUR, T, TS, T1 = 0x04, 0x05, 0x06, 0x08, 0x09, 0x0A, 0x0B, 0x0C
FN_TRI, FN_OK, FN_EOL, FN_PRICE = 14, 15, 16, 17   # (bank 8, through gambit.relics' gate: bank 1 is full)
FN_TREQ = 0x1F                                     # (gambit.hard: the cave's take test in bank 8)
FN_DISC = 0x20                                     # (the Ring of Bargaining: the wood shop's prices)
SY, T3, T4, TP = 0x03, 0x06, 0x07, 0x08            # (the shop, after PICK: $03 is InitCave's, written after us)
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}


# (owner 2026-12-04) Relics on: a relic among the old men's odds (the column for Link's level: taken from these
# items, out of 100). 13-16: always first in the line (RELIC_TOP). 9-12: RELIC_EVEN taken evenly from the items
# above 5.
RELIC_ODDS = {"1-3": {"boomerang": -5}, "4": {"bait": -3, "bomb upgrade": -2},
              "5": {"power bracelet": -2, "raft": -2, "boomerang": -1}, "6": {"white sword": -5, "wand": -5},
              "7": {"recorder": -2, "ladder": -2, "bow": -2, "white sword": -3, "wand": -1},
              "8": {"white sword": -5, "bow": -5, "ladder": -5, "recorder": -5}}
RELIC_EVEN, RELIC_EVEN_AT, RELIC_TOP = 25, ("9", "10", "11", "12"), ("13", "14", "15", "16")


def table(relics: bool = False):
    """{level label: {item: (old men, shop)}}, Legend of Link's odds out of 100, without LEFT_OUT; the blue book's
    odds the red book's (owner 2026-12-04). relics: the old men's relic odds (RELIC_ODDS; "relic" 100 at RELIC_TOP:
    first in the line)."""
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, "data", "old_men_shops.tsv")) if l.strip()]
    head = rows[0][1:]
    out = {}
    for r in rows[1:]:
        cells = {n: tuple(int(x) for x in c.split("-")) for n, c in zip(head, r[1:])}
        assert sum(v[0] for v in cells.values()) == 100 and sum(v[1] for v in cells.values()) == 100, r[0]
        bb = cells["blue book"]
        cells["red book"] = (cells["red book"][0] + bb[0], cells["red book"][1] + bb[1])
        row = {n: v for n, v in cells.items() if n not in LEFT_OUT}
        if relics:
            lab, men = r[0], {n: v[0] for n, v in row.items()}
            if lab in RELIC_ODDS:
                for n, d in RELIC_ODDS[lab].items():
                    men[n] += d
                men["relic"] = -sum(RELIC_ODDS[lab].values())
            elif lab in RELIC_EVEN_AT:
                big = sorted((n for n, v in men.items() if v > 5), key=lambda n: (-men[n], n))
                for k, n in enumerate(big):
                    men[n] -= RELIC_EVEN // len(big) + (1 if k < RELIC_EVEN % len(big) else 0)
                men["relic"] = RELIC_EVEN
            else:
                men["relic"] = 100
            assert all(v >= 0 for v in men.values()) and (sum(men.values()) == 100 or lab in RELIC_TOP), lab
            row = {n: (men.get(n, 0), row.get(n, (0, 0))[1]) for n in list(row) + ["relic"]}
        out[r[0]] = row
    assert list(out) == ["1-3"] + [str(h) for h in range(4, 17)]
    assert set(n for row in out.values() for n in row) <= set(NAMES)
    return out


def roll(weights, r):
    """Every item with odds, drawn one at a time by the odds of those left (Legend of Link's lines)."""
    return sorted([k for k, w in weights.items() if w > 0], key=lambda k: -r.random() ** (1 / weights[k]))


def top(line, lab, relics=True):
    """(Relics on) at RELIC_TOP the relic first."""
    return ["relic"] + [n for n in line if n != "relic"] if relics and lab in RELIC_TOP else line


# (owner 2026-12-12) Item Shop Decks: each shop kind's deck, rolled once by the seed from its odds (out of 100; no
# repeats, likelier items tend to come first): lasting items only. A visit offers the first three Link can still get
# (an upgrade he can't have yet: its lower tier), whatever his level; buy one and that shop is closed, as before.
# The deck dry (Link has all it can give him), each kind's fallback fills the places left, in order (owner 2026-12-12;
# a fallback item the deck holds stays where the deck put it). The triforce hold-back (Normal / Hardcore: the
# magical sword, the silver arrows and the red ring for all 8) is off in the shops with the decks.
SHOP_DECK_ODDS = [
    {"boomerang": 15, "blue candle": 15, "bait": 15, "arrows": 15, "bomb upgrade": 10, "magic shield": 10,     # A
     "power bracelet": 5, "raft": 5, "ladder": 5, "recorder": 5},
    {"bow": 15, "magic boomer": 15, "wand": 10, "ladder": 10, "recorder": 10, "raft": 10, "power bracelet": 10,  # B
     "red candle": 10, "white sword": 5, "red book": 5},
    {"blue ring": 10, "recorder": 15, "magic shield": 10, "bow": 10, "wand": 10, "red candle": 10,               # C
     "magic boomer": 10, "red book": 10, "bomb upgrade": 10, "magic key": 5},
    {"red ring": 5, "magical sword": 5, "silver arrows": 5, "magic key": 10, "blue ring": 25, "white sword": 25,  # D
     "recorder": 20, "red book": 5},
]
_AB = ["bomb upgrade", "bait", "blue potion", "keys", "bombs", "pity heart"]
SHOP_DECK_FALLBACK = [_AB, _AB, ["white sword"] + _AB,
                      ["bow", "ladder", "red candle", "recorder", "raft", "power bracelet", "bomb upgrade", "letter"]
                      + [n for n in _AB if n != "bomb upgrade"]]
assert all(sum(o.values()) == 100 and set(o) <= set(NAMES) for o in SHOP_DECK_ODDS)
assert all(set(f) <= set(NAMES) and len(f) == len(set(f)) for f in SHOP_DECK_FALLBACK)
DECKS = {"on": False, "cap": 32}        # (the last apply's: bank 8's hold-back reads it; cap: the shops' bomb upgrade
                                        #  while Link carries fewer, 32 - 2 x the seed's amount)
DECK_WORDS_C = ["IF YOU GET ONE OF THESE", "ELSEWHERE, I'LL", "REPLACE IT!"]   # (owner 2026-12-12)


def shop_decks(seed):
    """[shop kind 0-3] -> item names, in the order the deck deals."""
    return [roll(o, random.Random(f"gambitomizer {seed} shop deck {k}")) for k, o in enumerate(SHOP_DECK_ODDS)]


def deck_line(seed, kind):
    """A shop kind's line with the decks: its deck, then its fallback."""
    d = shop_decks(seed)[kind]
    return d + [n for n in SHOP_DECK_FALLBACK[kind] if n not in d]


def lines(seed, relics: bool = False, decks: bool = False):
    """[kind][band] -> item names: kind 0 the old men, 1-4 shops A-D (decks: each shop's deck at every band)."""
    t = table(relics)
    out = []
    for kind in range(KINDS):
        if decks and kind:
            out.append([deck_line(seed, kind - 1) for _ in t])
            continue
        r = random.Random(f"gambitomizer {seed} offers {kind}")
        col = 0 if kind == 0 else 1
        out.append([top(roll({k: v[col] for k, v in t[lab].items()}, r), lab, relics) if col == 0 else
                    roll({k: v[col] for k, v in t[lab].items()}, r) for lab in t])
    return out


# (owner 2026-12-02) the shrines' prizes, Legend of Link's shrine odds (lol_v10.shrine_lines) without the books:
# Link at level L (1-13) gets the old men's row for L + 3, only these items, each raised to its top tier (PICK gives
# the lower tier he can have); at 14-16 its own table. Line L is level L's, line 0 levels 14-16's.
SHRINE_AS = {"blue candle": "red candle", "red candle": "red candle", "white sword": "magical sword",
             "magical sword": "magical sword", "blue ring": "red ring", "red ring": "red ring",
             "arrows": "silver arrows", "silver arrows": "silver arrows", "wand": "wand", "bow": "bow",
             "magic key": "magic key", "relic": "relic"}
SHRINE_TOP = {"red ring": 25, "magical sword": 25, "silver arrows": 25, "magic key": 25}


def shrine_lines(seed, relics: bool = False):
    """(owner 2026-12-04, Relics on) the relic by the old men's odds; in the top table (14-16) always first."""
    t, r = table(relics), random.Random(f"gambitomizer {seed} shrines")
    out = [(["relic"] if relics else []) + roll(SHRINE_TOP, r)]
    for h in range(1, 14):
        line = []
        lab = str(h + 3)
        for n in top(roll({k: v[0] for k, v in t[lab].items()}, r), lab) if relics else \
                roll({k: v[0] for k, v in t[lab].items()}, r):
            if n in SHRINE_AS and SHRINE_AS[n] not in line:
                line.append(SHRINE_AS[n])
        out.append(line)
    return out


def prices(seed):
    """[shop kind 0-3] {item: price}: +-20% of PRICES."""
    out = []
    for kind in range(4):
        r = random.Random(f"gambitomizer {seed} prices {kind}")
        out.append({n: max(1, min(255, r.randint(round(p * 0.8), round(p * 1.2)))) for n, p in PRICES.items()})
    from . import bombup as BU
    for kind in out:                    # (owner 2026-12-04: the bomb upgrade's one price, every shop)
        kind["bomb upgrade"] = BU.price(seed)
    return out


def secrets(seed):
    r = random.Random(f"gambitomizer {seed} secrets")
    return {c: r.randint(lo, hi) for c, (lo, hi) in SECRETS.items()}


# The triforce caves (owner 2026-12-02, Legend of Link 1.0): the white sword cave (person $6C) asks for 3-5
# triforces, the magic sword cave ($6D) 6-8 (the seed's picks); with that many, the first item of the seed's rolled
# list Link doesn't have (an upgrade's next tier); with all: a red potion. Taking it empties the cave for good.
TRI4_ODDS = {"blue ring": 1, "white sword": 25, "bow": 20, "wand": 15, "red book": 4, "ladder": 10, "recorder": 10,
             "power bracelet": 5, "raft": 5, "candle upgrade": 5}
TRI8_ODDS = {"arrow upgrade": 20, "magic key": 5, "book upgrade": 10, "ring upgrade": 5, "sword upgrade": 30, "bow": 30}
TRI_ENTRIES = {"blue ring": [(0x12, RING, 1)], "white sword": [(0x01, SWORD, 1), (0x02, SWORD, 2)],
               "bow": [(0x0A, BOW, 1)], "wand": [(0x10, WAND, 1)], "red book": [(0x11, BOOK, 1)],
               "ladder": [(0x0D, LADDER, 1)], "recorder": [(0x05, RECORDER, 1)],
               "power bracelet": [(0x14, BRACELET, 1)], "raft": [(0x0C, RAFT, 1)],
               "candle upgrade": [(0x06, CANDLE, 1), (0x07, CANDLE, 2)],
               "arrow upgrade": [(0x08, ARROWS, 1), (0x09, ARROWS, 2)], "magic key": [(0x0B, MAGIC_KEY, 1)],
               "book upgrade": [(0x11, BOOK, 1)],                 # (no blue book in the vanilla game)
               "ring upgrade": [(0x12, RING, 1), (0x13, RING, 2)],
               "sword upgrade": [(0x01, SWORD, 1), (0x02, SWORD, 2), (0x03, SWORD, 3)]}
TRI_TYPES = (0x6C, 0x6D)
TRI_QUOTES = (0x01, 0x0F)               # (the sword caves' MASTER USING IT..., the shops' old BOY, THIS IS REALLY
                                         #  EXPENSIVE!): pointed at the caves' own words
HEART_TEST = 0x88FC                     # bank 1: LDY #$40 / ... / CPY HeartValues / BEQ take / BCC take / RTS
HEART_BYTES = bytes.fromhex("a040ad5003c96cf002a0b0cc6f06f003900160")


def triforce_caves(seed):
    """[(count, names in order, entries)] for the 4- and 8-triforce caves."""
    r = random.Random(f"gambitomizer {seed} triforce caves")
    out = []
    for lo, odds in ((3, TRI4_ODDS), (6, TRI8_ODDS)):
        count = r.randint(lo, lo + 2)
        names = roll(odds, r)
        out.append((count, names, [e for n in names for e in TRI_ENTRIES[n]]))
    return out


def tri_prize(cave, inv):
    """The reference: what the cave offers (an item code)."""
    for code, addr, most in cave[2]:
        if inv.get(addr, 0) < most:
            return code
    return 0x20


def band(level: int) -> int:
    return 0 if level <= 3 else level - 3


def can(inv, name, kind=None):
    """Link may get this item now (the conditions; kind 0 the old men, 1-4 the shops: the bomb upgrade's flags)."""
    if name == "bomb upgrade" and kind is not None and not (DECKS["on"] and kind) and inv.get(0x73, 0) & (1 if kind == 0 else 2):
        return False
    if name == "bomb upgrade" and DECKS["on"] and kind and inv.get(MAX_BOMBS, 8) >= DECKS["cap"]:
        return False
    def ok(c):
        a, lo, hi = c
        return a == 0 or (lo <= inv.get(a, 0) and (hi == 0 or inv.get(a, 0) < hi))
    i = NAMES.index(name)
    return ok(ITEMS[i][2]) and ok(COND2.get(name, ANY))


def offer(ls, kind, level, inv, want):
    """The reference: what PICK gives (item names)."""
    got = []
    for name in ls[kind][band(level)]:
        n = name
        while n is not None and not can(inv, n, kind):
            n = ITEMS[NAMES.index(n)][3]
        if n is not None and n not in got:
            got.append(n)
            if len(got) == want:
                break
    return got


def pack(ls):
    """The lines: 5 bits an item (index into ITEMS), MSB first; the lengths."""
    bits, lens = [], []
    for kind in range(len(ls)):
        for b in range(BANDS):
            lens.append(len(ls[kind][b]))
            for name in ls[kind][b]:
                v = NAMES.index(name)
                bits += [(v >> (4 - k)) & 1 for k in range(5)]
    bits += [0] * (-len(bits) % 8 + 8)          # (a byte more: the reader reads two)
    data = bytes(sum(bits[i + k] << (7 - k) for k in range(8)) for i in range(0, len(bits), 8))
    return data, bytes(lens)


def words(rows) -> bytes:
    """The game's quote text: each row centred in 24 (skip $25), line ends $80 / $40, the last $C0."""
    out = []
    for k, row in enumerate(rows):
        line = [0x25] * ((24 - len(row)) // 2) + [CHARS[c] for c in row]
        last = len(rows) - 1
        line[-1] |= 0xC0 if k == last else (0x80 if k == 0 else 0x40)
        out += line
    return bytes(out)


def engine(org, ls, pr, tri=None, wood=None, secret=None, gambit=True, hcp=None, rare=False):
    from .relics import GATE, FN_RSHOP
    """PICK and its tables. Returns the Asm (labels: pick, shop, quotes)."""
    if DECKS["on"]:                     # (owner 2026-12-12, Item Shop Decks: a shop's line is band 0's, whatever Link's
        ls = [ls[0]] + [[k[0]] + [[] for _ in k[1:]] for k in ls[1:5]] + ls[5:]   # level - bank 1's room)
    data, lens = pack(ls)
    nt = len(NAMES) if DECKS["on"] else NAMES.index("relic") + 1   # (the fallbacks' items: only the decks' lines)
    lower = [NAMES.index(i[3]) if i[3] else 0x1F for i in ITEMS]
    c2names = list(COND2)
    ext = [lower[k] | ((c2names.index(n) + 1) << 5 if n in COND2 else 0) for k, n in enumerate(NAMES)]
    a = Asm(org)
    # PICK: A = line, X = how many
    a.label("pick").abs(0x8E, WANT).b(0xAA, 0xA9, 0x00).abs(0x8D, N).abs(0x8D, BP).abs(0x8D, BP + 1)
    a.abs(0xBD, "lens").abs(0x8D, LEFT)
    a.label("sum").b(0xCA).br(0x30, "x5").abs(0xBD, "lens").b(0x18).abs(0x6D, BP).abs(0x8D, BP)
    a.br(0x90, "sum").abs(0xEE, BP + 1).br(0xB0, "sum")                    # (INC leaves C set)
    a.label("x5").abs(0xAD, BP).abs(0x8D, T).abs(0xAD, BP + 1).abs(0x8D, T1)   # BP = 5 * entries before
    a.abs(0x0E, BP).abs(0x2E, BP + 1).abs(0x0E, BP).abs(0x2E, BP + 1)
    a.abs(0xAD, BP).b(0x18).abs(0x6D, T).abs(0x8D, BP).abs(0xAD, BP + 1).abs(0x6D, T1).abs(0x8D, BP + 1)
    a.label("next").abs(0xAD, LEFT).br(0xD0, "n1").b(0xA2, FN_EOL).abs(0x4C, GATE)   # (the line's end: EOL)
    a.label("n1").abs(0xAD, N).abs(0xCD, WANT).br(0x90, "n2").b(0x60)
    a.label("n2")
    a.abs(0xCE, LEFT)
    # the item at BP: (bytes BP>>3, +1) shifted left BP&7, the top 5 bits
    a.abs(0xAD, BP).b(0x29, 0x07).abs(0x8D, TS)
    a.abs(0xAD, BP + 1).b(0x85, 0x01).abs(0xAD, BP)
    a.b(0x46, 0x01, 0x6A, 0x46, 0x01, 0x6A, 0x46, 0x01, 0x6A)              # (LSR $01 / ROR A) x3
    a.b(0x18).label("dlo").b(0x69, 0).b(0x85, 0x00).b(0xA5, 0x01).label("dhi").b(0x69, 0).b(0x85, 0x01)
    a.b(0xA0, 0x00, 0xB1, 0x00, 0x85, 0x02, 0xC8, 0xB1, 0x00)
    a.abs(0xAE, TS).br(0xF0, "top").label("shl").b(0x0A, 0x26, 0x02, 0xCA).br(0xD0, "shl")
    a.label("top").b(0xA5, 0x02, 0x4A, 0x4A, 0x4A).abs(0x8D, CUR)
    a.abs(0xAD, BP).b(0x18, 0x69, 0x05).abs(0x8D, BP).br(0x90, "res").abs(0xEE, BP + 1)
    # the item: its conditions, else its lower tier
    a.label("res").abs(0xAE, CUR)
    a.label("chk").abs(0xBC, "a1").br(0xF0, "c2").abs(0xB9, 0x0600).abs(0xDD, "lo1").br(0x90, "low")
    a.abs(0xBD, "hi1").br(0xF0, "c2").abs(0xB9, 0x0600).abs(0xDD, "hi1").br(0xB0, "low")
    a.label("c2").abs(0xBD, "ext").b(0x29, 0x60).br(0xF0, "ok").abs(0x8E, T)
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0x4A, 0xAA)
    a.abs(0xBC, "a2").abs(0xB9, 0x0600).abs(0xDD, "lo2").br(0x90, "low2")
    a.abs(0xBD, "hi2").br(0xF0, "ok2").abs(0xB9, 0x0600).abs(0xDD, "hi2").br(0xB0, "low2")
    a.label("ok2").abs(0xAE, T).br(0x10, "ok")                                # (X < $80)
    a.label("low2").abs(0xAE, T)
    a.label("low").abs(0xBD, "ext").b(0x29, 0x1F, 0xC9, 0x1F).br(0xF0, "next0").b(0xAA).br(0x10, "chk")
    a.label("ok").b(0x8A, 0xA2, FN_OK).abs(0x20, GATE).br(0x30, "next0").abs(0xAC, N)   # (OK: $FF not here)
    a.label("dup").b(0x88).br(0x30, "new").abs(0xD9, P).br(0xF0, "next0").br(0xD0, "dup")
    a.label("new").abs(0xAC, N).abs(0x99, P).abs(0xEE, N)
    a.label("next0").abs(0x4C, "next")
    # SHOP (InitCave's STA $0415; Y = the cave; Y kept)
    a.label("shop").abs(0x8D, 0x0415)
    if rare:                            # (owner 2026-12-11: the rare seed's three old men, gambit.rare's RCAVE: 1 done)
        from .rare import FN_RCAVE
        a.label("rcj").abs(0x20, 0)     # (its stub: gambit.rare.stub, after the hints free q0a)
    if secret:                          # (gambit.secret: C set: done)
        a.abs(0x20, secret["labels"]["sx"]).br(0x90, "sx_c").b(0x60)
        a.label("sx_c")
    if wood:                            # the wood shop: its words, wares and prices (in shop A's cave place)
        a.abs(0xAD, WOOD).br(0xF0, "nw").b(0xA9, 2 * WOOD_QUOTE).abs(0x8D, 0x0415)
        a.b(0xA2, 3 * (WOOD_KEEPER - 0x6A), 0xA0, 0x00)                         # X: shop A's place, Y: the ware
        a.label("wl").abs(0xBD, WARES).b(0x29, 0xC0).abs(0x19, "w_it").abs(0x9D, WARES)
        a.abs(0xB9, "w_pr").abs(0x9D, PRICE_RAM).b(0xE8, 0xC8, 0xC0, 0x03).br(0xD0, "wl")
        a.b(0xA2, FN_DISC).abs(0x20, GATE)                                     # (the Ring of Bargaining's price)
        a.b(0xA0, WOOD_KEEPER - 0x6A, 0x60)                                      # (Y kept: the cave, shop A's)
        a.label("nw")
    a.abs(0xAD, 0x0350)
    if not gambit:                      # (Gambitomize off: the shops as vanilla; a relic shop or the book old man)
        a.b(0xC9, SHOP_TYPES[0]).br(0x90, "v_no").b(0xC9, SHOP_TYPES[-1] + 1).br(0xB0, "v_no")
        a.b(0xA2, FN_RSHOP).abs(0x4C, GATE)
        a.label("v_no").b(0x60)
    a.b(0xC9, TRI_TYPES[0]).br(0xF0, "tri").b(0xC9, TRI_TYPES[1]).br(0xF0, "tri")
    a.b(0xC9, SHOP_TYPES[0]).br(0x90, "s_no")
    a.b(0xC9, SHOP_TYPES[-1] + 1).br(0x90, "s_yes")
    a.label("s_no").b(0x60)
    # a triforce cave (Y = the cave; kept): TRI8 in bank 8
    a.label("tri").b(0xA2, FN_TRI).abs(0x4C, GATE)
    # TRI (the cave's take: C set when Link has the triforces it asks for; X kept)
    from . import hard as HD
    if HD.HARD["on"]:                   # (gambit.hard: bank 8's TREQ8, the Choose wisely old man's 4 hearts too)
        from .enemies2 import RES
        a.label("trireq").b(0x8A, 0x48, 0xA2, FN_TREQ).abs(0x20, GATE).b(0x68, 0xAA).abs(0xAD, RES).b(0xC9, 0x01, 0x60)
    else:
        a.label("trireq").b(0x8A, 0x48, 0xA2, 0x08, 0xA0, 0x00).abs(0xAD, 0x0671)
        a.label("tc").b(0x4A).br(0x90, "tn").b(0xC8)
        a.label("tn").b(0xCA).br(0xD0, "tc").b(0x68, 0xAA)
        a.abs(0xAD, 0x0350).b(0xC9, TRI_TYPES[0]).br(0xF0, "t4").b(0xC0, tri[1][0], 0x60)
        a.label("t4").b(0xC0, tri[0][0], 0x60)
    a.label("s_yes")                    # (gambit.relics: a relic shop's wares: A = 0, done; else the type to go on with)
    a.b(0xA2, FN_RSHOP).abs(0x20, GATE).br(0xD0, "s_go").b(0x60)
    a.label("s_go")
    a.b(0x38, 0xE9, SHOP_TYPES[0]).abs(0x8D, KIND)                           # kind 0-3
    a.b(0xAA).abs(0xBD, "qid").abs(0x8D, 0x0415)                             # its words
    a.abs(0x8C, SY)
    if DECKS["on"]:
        a.b(0xA9, 0x00)                                                      # (band 0: the deck)
    else:
        HD.level_hi(a)                                                       # level - 1
        a.abs(0xAE, KIND).b(0xE0, 0x03).br(0xD0, "s_lv").b(0xC9, 0x0F).br(0xB0, "s_lv").b(0x69, 0x01)   # D: + 1
        a.label("s_lv").b(0xC9, 0x03).br(0x90, "s_b0").b(0xE9, 0x02).br(0xB0, "s_bd")
        a.label("s_b0").b(0xA9, 0x00)
    a.label("s_bd").b(0x18).abs(0x7D, "base").b(0xA2, 0x03).abs(0x20, "pick")   # line = (kind + 1) * 14 + band
    a.abs(0xAD, SY).b(0x0A, 0x18).abs(0x6D, SY).abs(0x8D, T3)                # 3 * cave
    # (T is PICK's: the price goes in TP)
    a.b(0xA2, 0x00)
    a.label("s_w").b(0xA9, 0x3F).abs(0x8D, T4).b(0xA9, 0x00).abs(0x8D, TP)      # (empty: no item, no price)
    a.abs(0xEC, N).br(0xB0, "s_put")
    a.abs(0xBC, P).abs(0xB9, "code").abs(0x8D, T4)
    a.b(0x98).abs(0xAC, KIND).b(0x18).abs(0x79, "poff").b(0x86, 0x00, 0xA2, FN_PRICE).abs(0x20, GATE)   # (the price:
    a.abs(0x8D, TP).b(0xA6, 0x00)                                                   #  bank 8's PRICE8)
    a.label("s_put").abs(0xAC, T3).abs(0xB9, WARES).b(0x29, 0xC0).abs(0x0D, T4).abs(0x99, WARES)
    a.abs(0xAD, TP).abs(0x99, PRICE_RAM).abs(0xEE, T3).b(0xE8, 0xE0, 0x03).br(0xD0, "s_w")
    if hcp:                             # (Normal: nothing to offer at level 8 up - a heart container: bank 9's SHC9)
        a.b(0xA2, FN_SHC).abs(0x20, GATE)
    a.abs(0xAC, SY)
    a.label("s_out").b(0x60)
    # tables
    a.label("qid").b(*[2 * q for q in SHOP_QUOTES])
    a.label("base").b(*[(k + 1) * BANDS for k in range(4)])
    a.label("poff").b(*[k * len(NAMES) for k in range(4)])
    a.label("code").b(*[i[1] for i in ITEMS[:nt]])
    a.label("a1").b(*[i[2][0] for i in ITEMS[:nt]])
    a.label("lo1").b(*[i[2][1] for i in ITEMS[:nt]])
    a.label("hi1").b(*[i[2][2] for i in ITEMS[:nt]])
    a.label("ext").b(*ext[:nt])
    a.label("a2").b(0, *[COND2[n][0] for n in c2names])
    a.label("lo2").b(0, *[COND2[n][1] for n in c2names])
    a.label("hi2").b(0, *[COND2[n][2] for n in c2names])
    if wood:
        a.label("w_it").b(*[c for _, c, _ in WOOD_ITEMS])
        a.label("w_pr").b(*wood["prices"])
        # WCHK (InitCave's LDA $0350, before its take test): the wood sword cave as the wood shop (shop A's
        # keeper; past the take test: never closed): once its sword is taken, or (leveling) at 9 hearts
        a.label("wchk").b(0xA9, 0x00).abs(0x8D, WOOD).abs(0xAD, 0x0350).b(0xC9, WOOD_CAVE).br(0xD0, "wc_x")
        # (owner 2026-12-07: either way, its sword taken or Link at level WOOD_LEVEL - was: leveling 9 hearts only)
        a.abs(0x20, 0x7314).br(0xD0, "wc_o")                                     # (Z clear: taken)
        if HD.HARD["on"]:
            HD.level_hi(a)
            a.b(0xC9, WOOD_LEVEL - 1).br(0x90, "wc_n")
        else:                                                                    # (bank 1's room: the byte itself)
            a.abs(0xAD, HEARTS).b(0xC9, (WOOD_LEVEL - 1) << 4).br(0x90, "wc_n")
        a.label("wc_o").b(0xA9, WOOD_KEEPER).abs(0x8D, 0x0350).b(0xA9, 0x01).abs(0x8D, WOOD)
        a.b(0x68, 0x68).abs(0x4C, 0x85F9)
        a.label("wc_n").b(0xA9, WOOD_CAVE)
        a.label("wc_x").b(0x60)
    a.label("lens").b(*lens)
    a.label("data").b(*data)
    return a


def bank8(org, tri, pr=None):
    """(bank 8, through the gate) TRI8, OK8, EOL8. Gear a monster broke (gambit.enemies.BROKE: owner 2026-12-03, as
    Legend of Link): from then on only old men, shrines and shops give it back, past the end of their line (the red
    ring, then the magical sword); never a triforce cave."""
    from .enemies import BROKE, BROKE_RING, BROKE_SWORD
    i_rr, i_ms, i_bu = NAMES.index("red ring"), NAMES.index("magical sword"), NAMES.index("bomb upgrade")
    i_rl = NAMES.index("relic")
    from . import relics as RL
    from .shrines import SHRINE
    from . import bombup as BU
    a = Asm(org)
    # TRI8 (InitCave, a triforce cave; Y = the cave, kept): its words, its prize in the middle place
    a.label("tri8").abs(0xAD, 0x0350).abs(0x8C, SY).b(0x38, 0xE9, TRI_TYPES[0]).abs(0x8D, KIND).b(0xAA)
    a.abs(0xBD, "tq").abs(0x8D, 0x0415).abs(0xBC, "ts")
    a.label("t_lp").b(0x98).abs(0xAE, KIND).abs(0xDD, "te").br(0xB0, "t_none")
    a.abs(0xBE, "ea").abs(0xBD, 0x0600).abs(0xD9, "em").br(0x90, "t_got")
    a.label("t_sk").b(0xC8).br(0xD0, "t_lp")
    a.label("t_none").b(0xA9, 0x20).br(0xD0, "t_put")
    a.label("t_got").abs(0xB9, "ec").b(0xC9, 0x13).br(0xF0, "t_rr").b(0xC9, 0x03).br(0xD0, "t_put")
    a.abs(0xAD, BROKE).b(0x29, BROKE_SWORD).br(0xD0, "t_sk").b(0xA9, 0x03).br(0xD0, "t_put")
    a.label("t_rr").abs(0xAD, BROKE).b(0x29, BROKE_RING).br(0xD0, "t_sk").b(0xA9, 0x13)
    a.label("t_put").abs(0x8D, T4).abs(0xAD, SY).b(0x0A, 0x18).abs(0x6D, SY).b(0xA8)
    a.abs(0xB9, WARES + 1).b(0x29, 0xC0).abs(0x0D, T4).abs(0x99, WARES + 1)
    a.b(0xA9, 0x00).abs(0x99, PRICE_RAM + 1).abs(0xAC, SY).b(0x60)
    # OK8 (PICK's item found, the argument its index): broken gear: $FF (not in the line)
    # (the bomb upgrade: an old man's taken, no more from the old men (in a level); a shop's, from the shops)
    # (owner 2026-12-04, Relics on: the "relic": a shrine's the first of tier 3's line, kept in its prize room's
    # memory; an old man's tier 2's, none once Link took one from them; gone from the line once shown)
    from . import hard as HD
    if HD.HARD["on"]:
        from .enemies2 import RES
        # TREQ8 (gambit.hard; the cave's take test, bank 1's TRI): RES 1 when Link may take it: the Choose wisely
        # old man's (the take-any old man) with 4 heart containers or more; a triforce cave's with its pieces
        a.label("treq8").abs(0xAD, 0x0350).b(0xC9, HD.TAKE_ANY).br(0xD0, "tq_t").abs(0xAD, HEARTS)
        a.b(0xC9, 0x10 if HD.HARD["core"] else 0x30)        # (Hardcore: from 2 containers; Normal: 4)
        a.br(0xB0, "tq_y").br(0x90, "tq_s")
        a.label("tq_t").b(0xA2, 0x00).abs(0xAD, 0x0671).br(0xF0, "tq_c")
        a.label("tq_l").b(0x4A).br(0x90, "tq_n").b(0xE8)
        a.label("tq_n").b(0xC9, 0x00).br(0xD0, "tq_l")
        a.label("tq_c").abs(0xAD, 0x0350).b(0xC9, TRI_TYPES[0]).br(0xF0, "tq_4").b(0xE0, tri[1][0] if tri else 0)
        a.br(0xB0, "tq_y").br(0x90, "tq_s")
        a.label("tq_4").b(0xE0, tri[0][0] if tri else 0).br(0xB0, "tq_y")
        a.label("tq_s").b(0xA9, 0x00).br(0xF0, "tq_r")
        a.label("tq_y").b(0xA9, 0x01)
        a.label("tq_r").abs(0x8D, RES).b(0x60)
        # HSHOP (OK8's start, a shop's: the overworld, not a shrine): the white sword and the blue ring from 4
        # triforce pieces; the red ring, the magical sword and the silver arrows with all 8 ($FF: not here)
        a.label("hshop").b(0xA5, 0x10).br(0xD0, "hs_x").abs(0xAD, SHRINE).br(0xD0, "hs_x")
        a.abs(0xBD, 0x0104)
        core = HD.HARD["core"]          # (owner 2026-12-06: Normal holds back only the magical sword and the silvers)
        all8 = () if DECKS["on"] else (("red ring",) if core else ()) + ("magical sword", "silver arrows")
        for nm in all8:                 # (owner 2026-12-12: none with Item Shop Decks)
            a.b(0xC9, NAMES.index(nm)).br(0xF0, "hs_8")
        for nm in ("white sword", "blue ring") if core else ():
            a.b(0xC9, NAMES.index(nm)).br(0xF0, "hs_4")
        if all8 or core:
            a.br(0xD0, "hs_x")
        else:
            a.abs(0x4C, "hs_x")
        a.label("hs_8").abs(0xAD, 0x0671).b(0xC9, 0xFF).br(0xF0, "hs_x").br(0xD0, "hs_no")
        a.label("hs_4").b(0x98, 0x48, 0xA0, 0x00).abs(0xAD, 0x0671)
        a.label("hs_l").b(0x4A).br(0x90, "hs_n").b(0xC8)
        a.label("hs_n").b(0xC9, 0x00).br(0xD0, "hs_l").b(0xC0, 0x04, 0x68, 0xA8).br(0xB0, "hs_x")
        a.label("hs_no").b(0xA9, 0xFF).abs(0x9D, 0x0104)
        a.label("hs_x").b(0x60)
    a.label("ok8")
    if HD.HARD["on"]:
        a.b(0xBA).abs(0x20, "hshop").b(0xBA).abs(0xBD, 0x0104).b(0xC9, 0xFF).br(0xD0, "ok_go").b(0x60)
        a.label("ok_go")
    # (owner 2026-12-13: an old man's only looks - F1 0 - the relic stays in the line till Link chooses: gambit.relics'
    #  RGONE as he goes; a shrine's takes it out, kept in its room)
    a.b(0xBA).abs(0xBD, 0x0104).b(0xC9, i_rl).br(0xD0, "k_nr").b(0x98, 0x48, 0xA9, 0x00)
    a.abs(0x8D, RL.F1).abs(0xAD, SHRINE).br(0xD0, "k_rs").abs(0xAD, BU.FLAGS).b(0x29, RL.OLD_MAN_RELIC)
    a.br(0xD0, "k_rn").b(0xA9, 0x01).br(0xD0, "k_rg")
    a.label("k_rs").abs(0xEE, RL.F1).b(0xA9, 0x02)
    a.label("k_rg").b(0xA0, RL.RELIC_SLOT).abs(0x20, RL.LABELS["rget"]).b(0xC9, 0xFF).br(0xF0, "k_rn")
    # (a shrine's, kept: 1 + its place in tier 3 - owner 2026-12-13: 18 relics, 1 + the relic itself overran the
    #  nibble for relics 15-17 and set the room's "item taken" bit, the prize gone)
    a.abs(0xAE, SHRINE).br(0xF0, "k_rx").b(0x38, 0xE9, 2 * RL.PER_TIER - 1, 0x48)
    a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01).abs(0xAC, 0x6BAE)
    a.b(0xB1, 0x00, 0x29, 0xF0).abs(0x8D, RL.VAL).b(0x68).abs(0x0D, RL.VAL).b(0x91, 0x00)
    a.label("k_rx").b(0x68, 0xA8, 0x60)
    a.label("k_rn").b(0x68, 0xA8, 0xBA).abs(0x4C, "k_n")
    a.label("k_nr").b(0xC9, i_bu).br(0xD0, "k_nb")
    if DECKS["on"]:                     # (owner 2026-12-12, Item Shop Decks: the shops offer it again and again, till
        a.b(0xA5, 0x10).br(0xD0, "k_bo").abs(0xAD, BU.MAX_BOMBS).b(0xC9, DECKS["cap"]).br(0xB0, "k_n").b(0x60)
        # (Link carries 32 less two upgrades - owner 2026-12-12: room left for the deck's and the old men's; the old
        #  men still once)
        a.label("k_bo").b(0xA9, BU.OLD_MAN_BIT).abs(0x2D, BU.FLAGS).br(0xD0, "k_n").b(0x60)
    else:
        a.b(0xA5, 0x10).br(0xF0, "k_bs")
        a.b(0xA9, BU.OLD_MAN_BIT).br(0xD0, "k_bf")
        a.label("k_bs").b(0xA9, BU.SHOP_BIT)
        a.label("k_bf").abs(0x2D, BU.FLAGS).br(0xD0, "k_n").b(0x60)
    a.label("k_nb").b(0xC9, i_rr).br(0xF0, "k_r").b(0xC9, i_ms).br(0xD0, "k_x")
    a.abs(0xAD, BROKE).b(0x29, BROKE_SWORD).br(0xF0, "k_x").br(0xD0, "k_n")
    a.label("k_r").abs(0xAD, BROKE).b(0x29, BROKE_RING).br(0xF0, "k_x")
    a.label("k_n").b(0xA9, 0xFF).abs(0x9D, 0x0104)
    a.label("k_x").b(0x60)
    # EOL8 (PICK's line run out): the broken gear Link lacks, the red ring then the magical sword, while picks remain
    a.label("eol8")
    a.b(0x98, 0x48)
    for bit, inv, have, idx in ((BROKE_RING, 0x0662, 1, i_rr), (BROKE_SWORD, 0x0657, 2, i_ms)):
        if HD.HARD["on"] and (idx == i_ms or HD.HARD["core"]):   # (gambit.hard: a shop's broken gear only with
            a.b(0xA5, 0x10).br(0xD0, f"eo_g{idx}").abs(0xAD, SHRINE).br(0xD0, f"eo_g{idx}")  # all 8 pieces;
            a.abs(0xAD, 0x0671).b(0xC9, 0xFF).br(0xD0, f"e_{idx}")                           # Normal: the sword's)
            a.label(f"eo_g{idx}")
        a.b(0xA5, N, 0xC5, WANT).br(0xB0, "e_x").abs(0xAD, BROKE).b(0x29, bit).br(0xF0, f"e_{idx}")
        a.abs(0xAD, inv).b(0xC9, have).br(0xD0, f"e_{idx}").b(0xA9, idx, 0xA4, N).abs(0x99, P).b(0xE6, N)
        a.label(f"e_{idx}")
    a.label("e_x").b(0x68, 0xA8, 0x60)
    # PRICE8 (SHOP's wares, the argument kind * items + the item): its price (owner 2026-12-04: the table moved out
    # of bank 1 for room; Y kept)
    a.label("price8").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0105).b(0xA8).abs(0xB9, "price").abs(0x20, "bargain")
    a.b(0xBA).abs(0x9D, 0x0105)
    a.b(0x68, 0xA8, 0x60)
    # DISC8 (the wood shop's wares, after bank 1 put its prices in): each through BARGAIN (it counts no purchase)
    a.label("disc8").b(0x98, 0x48, 0xA0, 0x02)
    a.label("dc_l").abs(0xB9, PRICE_RAM + 3 * (WOOD_KEEPER - 0x6A)).abs(0x20, "bargain")
    a.abs(0x99, PRICE_RAM + 3 * (WOOD_KEEPER - 0x6A)).b(0x88).br(0x10, "dc_l").b(0x68, 0xA8, 0x60)
    # BARGAIN (A = a price -> A; X lost, Y kept; owner 2026-12-04): with the Ring of Bargaining, K purchases since
    # (gambit.relics' BARGAIN_SAVE nibble): the price * (10 - K) / 10, rounded up, 10 at least (one already 10 or
    # less as it is)
    from .relics import BARGAIN, BARGAIN_SAVE, BARGAIN_FILE
    BP0, BP1, BR, BK = 0x016C, 0x016D, 0x016E, 0x016F
    a.label("bargain").b(0x48).abs(0xAD, BARGAIN).br(0xF0, "bg_p").b(0x68, 0xC9, 0x0B).br(0xB0, "bg_go").b(0x60)
    a.label("bg_p").b(0x68, 0x60)
    a.label("bg_go").b(0x48).b(0xA6, 0x16).abs(0xBD, "bg_f").b(0xAA).abs(0xBD, BARGAIN_SAVE)
    a.b(0x4A, 0x4A, 0x4A, 0x4A).br(0xF0, "bg_p").b(0x49, 0xFF, 0x38, 0x69, 0x0A).abs(0x8D, BK)   # 10 - K
    a.b(0xA9, 0x09).abs(0x8D, BP0).b(0xA9, 0x00).abs(0x8D, BP1)                   # (+ 9: rounded up)
    a.label("bg_m").b(0x68, 0x48, 0x18).abs(0x6D, BP0).abs(0x8D, BP0).br(0x90, "bg_c").abs(0xEE, BP1)
    a.label("bg_c").abs(0xCE, BK).br(0xD0, "bg_m").b(0x68)
    a.b(0xA9, 0x00).abs(0x8D, BR).b(0xA2, 0x10)                                     # / 10 (16 shifts)
    a.label("bg_d").abs(0x0E, BP0).abs(0x2E, BP1).abs(0x2E, BR).abs(0xAD, BR).b(0x38, 0xE9, 0x0A).br(0x90, "bg_s")
    a.abs(0x8D, BR).abs(0xEE, BP0)
    a.label("bg_s").b(0xCA).br(0xD0, "bg_d").abs(0xAD, BP0).b(0xC9, 0x0A).br(0xB0, "bg_r").b(0xA9, 0x0A)
    a.label("bg_r").b(0x60)
    a.label("bg_f").b(*BARGAIN_FILE)
    a.label("price").b(*[pr[k][n] for k in range(4) for n in NAMES] if pr else [0])
    ents = tri[0][2] + tri[1][2]
    a.label("tq").b(*[2 * q for q in TRI_QUOTES])
    a.label("ts").b(0, len(tri[0][2]))
    a.label("te").b(len(tri[0][2]), len(ents))
    a.label("ec").b(*[e[0] for e in ents])
    a.label("ea").b(*[e[1] for e in ents])
    a.label("em").b(*[e[2] for e in ents])
    return a


# Quotes no person says in this game (the dungeons' persons' quotes by level and type, bank 1 $8A1B / $8A61 / $8A80,
# less the Choose wisely old men's: $1A, $1D and $1E; not $1C, a first-quest Level 6 old man's): the wood shop's
# words over $1E's; gambit.secret's quotes point at bank 1's free run
SPARE_QUOTES = (0x1A, 0x1D, 0x1E)
WOOD_QUOTE = 0x1E
WOOD_WORDS = ["KEYS, BOMBS AND POTIONS."]     # (owner 2026-12-08: a blue potion, not a heart)
# (owner 2026-12-02) the wood sword cave's shop: a key, a bomb pack and a blue potion (owner 2026-12-08; was a pity heart) (Legend of Link's prices
# 90 / 20 / 5, +-20% per seed): leveling off, once its sword is taken; leveling on, once Link has 9 heart
# containers. Shop A's keeper and flags; one buy a visit (as every shop), never closed.
WOOD_ITEMS = (("key", 0x19, 40), ("bomb pack", 0x00, 10), ("blue potion", 0x1F, 25))   # (owner 2026-12-07: was 90 / 20 / 5;
                                                                                        #  2026-12-08 a blue potion, not a heart)
WOOD_LEVEL = 8                          # (owner 2026-12-07) open at this level too, its sword taken or not
# (owner 2026-12-07) Normal: a shop with nothing to offer, Link at level SHOP_HC_LEVEL up: a heart container in its
# middle place, HC_PRICE +-20% (each shop kind its own, rolled per seed)
SHOP_HC_LEVEL, HC_PRICE, HEART_CONTAINER, FN_SHC = 8, 100, 0x1A, 0x3B   # (bank 1 is full: bank 9's SHC9)
WOOD_CAVE, WOOD_KEEPER = 0x6A, 0x77
WOOD = 0x0164                           # RAM: this cave is the wood shop (stack page)
TAKE_TEST_LDA = 0x85D7                  # bank 1, InitCave: LDA $0350 (before the take test)


CAVE_TAKE = 0x891E                      # bank 1: the cave's take: JSR TakeItem ($7370)
SECRET_FIRST = ((0x09, 0x59, 2), (0x13, 0x62, 2), (0x0B, 0x64, 1))   # silver arrows, red ring, magic key
SECRET_QUEUE = ((0x0A, 0x5A, 1),)                                    # then the bow; then a red potion


def _secret(a, secret, lib) -> None:
    """(gambit.secret) In InitCave's quote store (Y = the cave; Y kept): the hint old man's screen: its words; the
    spot's take-any: Dongo's words, the three wares (the triforce sale in the third's place)."""
    from . import secret as SC
    a.label("sx").b(0xA5, 0xEB, 0xC9, secret["hint"]).br(0xD0, "sx_h").b(0xA9, 2 * SC.HINT_QUOTE).abs(0x8D, 0x0415)
    a.b(0x38, 0x60)
    a.label("sx_h")
    spot = secret["spot"]
    if not spot:
        a.label("sx_n").b(0x18, 0x60)
        return
    a.b(0xA5, 0xEB, 0xC9, spot["screen"]).br(0xF0, "sx_g").abs(0x4C, "sx_n")
    a.label("sx_g").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xF0, "sx_g2").abs(0x4C, "sx_n")
    a.label("sx_g2")
    a.b(0xA9, 2 * SC.DONGO_QUOTE).abs(0x8D, 0x0415).b(0x98, 0x48)
    a.b(0xA9, 0x00).abs(0x8D, SC.SALE_N).abs(0x8D, T)                                # T: the queue's place
    for k, (code, addr, most) in enumerate(SECRET_FIRST):
        if k == 2 and spot["sale"]:
            # the pieces Link lacks, at most the seed's: in the third place, 50 a piece, the price shown
            a.abs(0xAD, 0x0671).b(0x49, 0xFF, 0xA0, 0x00)
            a.label("ts_c").b(0x0A).br(0x90, "ts_n").b(0xC8)
            a.label("ts_n").b(0xC9, 0x00).br(0xD0, "ts_c").b(0xC0, spot["sale"] + 1).br(0x90, "ts_k")
            a.b(0xA0, spot["sale"])
            a.label("ts_k").b(0x98).br(0xF0, "ts_no").abs(0x8D, SC.SALE_N)
            a.abs(0xB9, lib["ts_pr"]).abs(0x8D, PRICE_RAM + 3 + k)
            a.b(0xA9, 0x9B).abs(0x20, lib["sx_put2"])                                        # $1B | $80: priced
            a.b(0xBA).abs(0xBD, 0x0106).b(0x09, 0x80).abs(0x9D, 0x0106)                  # the pay bit (pushed)
            a.abs(0x4C, "sx_end")
            a.label("ts_no")
        if code == 0x13:                # (owner 2026-12-03: the red ring broken: never here; gambit.enemies.BROKE)
            from .enemies import BROKE, BROKE_RING
            a.abs(0xAD, BROKE).b(0x29, BROKE_RING).br(0xD0, f"sx_q{k}")
        a.abs(0xAD, 0x0600 + addr).b(0xC9, most).br(0xB0, f"sx_q{k}").b(0xA9, code).br(0xD0, f"sx_p{k}")
        a.label(f"sx_q{k}").abs(0x20, lib["sx_queue"])
        a.label(f"sx_p{k}").b(0xA2, k).abs(0x20, lib["sx_put"])
    a.label("sx_end").b(0x68, 0xA8, 0x38, 0x60)
    a.label("sx_n").b(0x18, 0x60)


def _secret_lib(a) -> None:
    """(gambit.secret) _secret's helpers and the cave's take, in a run of their own."""
    from . import secret as SC
    # sx_queue: A = the queue's next item Link lacks (T on past it), else a red potion
    a.label("sx_queue").abs(0xAE, T)
    for j, (code, addr, most) in enumerate(SECRET_QUEUE):
        a.b(0xE0, j).br(0xD0, f"sq_{j}").abs(0xEE, T).abs(0xAD, 0x0600 + addr).b(0xC9, most).br(0xB0, f"sq_{j}x")
        a.b(0xA9, code, 0x60)
        a.label(f"sq_{j}x").b(0xE8)
        a.label(f"sq_{j}")
    a.b(0xA9, 0x20, 0x60)
    # sx_put: X = the place (0-2), A = the item: the take-any's ware (its flag bits kept), no price
    a.label("sx_put").abs(0x8D, T1).abs(0xBD, WARES + 3).b(0x29, 0x40).abs(0x0D, T1).abs(0x9D, WARES + 3)
    a.b(0xA9, 0x00).abs(0x9D, PRICE_RAM + 3).b(0x60)
    a.label("sx_put2").abs(0x8D, T1).abs(0xAD, WARES + 5).b(0x29, 0x40).abs(0x0D, T1).abs(0x8D, WARES + 5).b(0x60)
    a.label("ts_pr").b(*[SC.SALE_PRICE * k for k in range(4)])
    # ctake (the cave's JSR TakeItem): the triforce bought there: the pieces Link lacks (SALE_N of them) are his
    a.label("ctake").b(0xC9, 0x1B).br(0xD0, "ct_go").abs(0xAC, SC.SALE_N).br(0xF0, "ct_go")
    a.b(0x8A, 0x48, 0xA2, 0x00)
    a.label("ct_l").abs(0xBD, "ct_m").abs(0x2D, 0x0671).br(0xD0, "ct_n")
    a.abs(0xBD, "ct_m").abs(0x0D, 0x0671).abs(0x8D, 0x0671).b(0x88).br(0xF0, "ct_d")
    a.label("ct_n").b(0xE8, 0xE0, 0x08).br(0xD0, "ct_l")
    a.label("ct_d").b(0xA9, 0x00).abs(0x8D, SC.SALE_N).b(0x68, 0xAA, 0xA9, 0x1B, 0x60)
    a.label("ct_m").b(0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80)
    a.label("ct_go").abs(0x4C, 0x7370)


def spare(rom: bytearray, q: int, text: bytes, n: int = 1, at=None) -> int:
    """Write text over spare quote q's room (and the next n - 1 quotes', which follow it; it must fit); its
    address. at: the room's address (q's pointer already moved)."""
    b1 = lambda x: R.off(1, x)
    p = at if at is not None else rom[b1(QUOTES) + 2 * q] | rom[b1(QUOTES) + 2 * q + 1] << 8
    end = p
    for _ in range(n):
        while rom[b1(end)] & 0xC0 != 0xC0:
            end += 1
        end += 1
    end -= 1
    assert len(text) <= end + 1 - p, (hex(q), len(text), end + 1 - p)
    rom[b1(p):b1(p) + len(text)] = text
    return p


# (owner 2026-12-02) the two hint old men (the grave's, dest $19; Level 8's tree, dest $15): where each triforce
# cave is: "WITH N TRIFORCE PIECES / A PRIZE AWAITS / <ZORA's region, gambit.secret.HEAD>". Their own quotes
# ($07, $03: $03 a Level 9 person's too) stay; the cave table points them at two spare quotes'.
CAVE_QUOTES = 0x85A2                    # bank 1: each cave's quote (x2, low 6 bits) and flags (high 2), by dest - $10
TRI_HINTS = ((0x19, 0x16, 0), (0x15, 0x14, 1))   # (hint dest, its new quote, triforce cave 0: 3-5, 1: 6-8)
TRI_DESTS = (0x12, 0x13)                # the triforce caves (the white and magic sword caves)


def alloc_words(rom, text: bytes) -> int:
    for region in ("bank1b", "bank1d", "bank1c"):
        if space.next_free(rom, region) + len(text) <= space.REGIONS[region][2]:
            return space.alloc(rom, region, text)
    raise AssertionError("bank 1: no room for words")


def tri_hints(rom: bytearray, tri) -> dict:
    """The hint old men's words (see TRI_HINTS); {hint dest: rows}."""
    from . import overworld as O, secret as SC
    b1 = lambda x: R.off(1, x)
    out = {}
    for dest, q, k in TRI_HINTS:
        at = [s for s in range(128) if rom[O.B + s] >> 2 == TRI_DESTS[k]]
        assert at, hex(TRI_DESTS[k])    # (gambit.letter: the grave's old quote $07 is the letter's now)
        open_ = [s for s in at if O.ways_in(rom, s, 1, True) or O.ways_in(rom, s, 2, True)]
        s = (open_ or at)[0]
        rows = [f"WITH {tri[k][0]} TRIFORCE PIECES", "A PRIZE AWAITS", SC.HEAD[SC.REGION[s]]]
        p = alloc_words(rom, words(rows))
        rom[b1(QUOTES) + 2 * q:b1(QUOTES) + 2 * q + 2] = bytes([p & 0xFF, p >> 8])
        c = b1(CAVE_QUOTES) + dest - 0x10
        rom[c] = rom[c] & 0xC0 | 2 * q
        out[dest] = rows
    return out


def _shc9(org, hcp):
    """(bank 9, from the shop's wares: Normal) SHC9: no item to offer (N 0) and Link at level SHOP_HC_LEVEL up (his
    hearts given counted): a heart container in the middle place (T3 - 2), at the kind's price."""
    from . import hard as HD
    a = Asm(org)
    a.label("shc9").abs(0xAD, N).br(0xD0, "sh_r")
    HD.eff(a)
    a.b(0xC9, (SHOP_HC_LEVEL - 1) << 4).br(0x90, "sh_r").abs(0xAC, T3).b(0x88, 0x88)
    a.abs(0xB9, WARES).b(0x29, 0xC0, 0x09, HEART_CONTAINER).abs(0x99, WARES)
    a.abs(0xAE, KIND).abs(0xBD, "hcp").abs(0x99, PRICE_RAM)
    a.label("sh_r").b(0x60)
    a.label("hcp").b(*hcp)
    return a


def hc_prices(seed):
    """(owner 2026-12-07, Normal) the shops' heart container price, each kind (A-D) its own: HC_PRICE +-20%."""
    r = random.Random(f"gambitomizer {seed} heart container price")
    return [r.randint(round(HC_PRICE * 0.8), round(HC_PRICE * 1.2)) for _ in SHOP_TYPES]


def wood_prices(seed):
    r = random.Random(f"gambitomizer {seed} wood shop")
    return [max(1, min(255, r.randint(round(p * 0.8), round(p * 1.2)))) for _, _, p in WOOD_ITEMS]


def apply(rom: bytearray, seed, shrines: bool = False, wood: str = "taken", secret=None, gambit: bool = True,
          relics: bool = False, rare: bool = False, decks: bool = False) -> dict:
    """The shops, the secret amounts and the engine; returns the engine's labels (gambit.oldman uses PICK). With
    shrines, their prize lines are kind 5 (lines 70-83). gambit False (Gambitomize off, owner 2026-12-03): the shops,
    the sword caves, the hint folk and the secret amounts as vanilla; the engine only for the shrines' prizes, the
    smuggler and the relic shops."""
    DECKS["on"] = decks and gambit
    from . import bombup as BU
    DECKS["cap"] = BU.MOST - 2 * BU.amount(seed)
    ls, pr = lines(seed, relics, decks and gambit), prices(seed)
    if not gambit:
        wood = "off"
    if shrines:
        ls.append(shrine_lines(seed, relics))
    b1 = lambda x: R.off(1, x)
    # the quotes: the four shops' words over the old ones
    for q, w in (zip(SHOP_QUOTES, WORDS[:2] + [DECK_WORDS_C if decks else WORDS[2]] + WORDS[3:]) if gambit else ()):
        p = rom[b1(QUOTES) + 2 * q] | rom[b1(QUOTES) + 2 * q + 1] << 8
        end = p
        while rom[b1(end)] & 0xC0 != 0xC0:
            end += 1
        t = words(w)
        assert len(t) <= end + 1 - p, (hex(q), len(t), end + 1 - p)
        rom[b1(p):b1(p) + len(t)] = t
    # the triforce caves' words (the two quotes pointed at them, in bank 1's room)
    tri = triforce_caves(seed)
    old = {q: rom[b1(QUOTES) + 2 * q] | rom[b1(QUOTES) + 2 * q + 1] << 8 for q in TRI_QUOTES}
    for q, (count, _, _) in (zip(TRI_QUOTES, tri) if gambit else ()):
        t = words([f"SHOW ME {count} TRIFORCES", "AND YOU CAN HAVE THIS."])
        if q == TRI_QUOTES[1]:          # (in spare quote $1A's old room: no one says it; gambit.secret moves $1A)
            at = spare(rom, 0x1A, t)
        else:                           # (in the guard's old room: gambit.letter gives him new words)
            at = spare(rom, 0x22, t)
        rom[b1(QUOTES) + 2 * q:b1(QUOTES) + 2 * q + 2] = bytes([at & 0xFF, at >> 8])
    # the engine
    wd = None if wood == "off" else dict(when=wood, prices=wood_prices(seed))
    if wd:                              # (its words in $0F's old room: $0F points at a triforce cave's words)
        at = spare(rom, TRI_QUOTES[1], words(WOOD_WORDS), at=old[TRI_QUOTES[1]])
        rom[b1(QUOTES) + 2 * WOOD_QUOTE:b1(QUOTES) + 2 * WOOD_QUOTE + 2] = bytes([at & 0xFF, at >> 8])
    if secret:                          # (gambit.secret) its words in bank 1's free run, two spare quotes at them
        from . import secret as SC
        at = space.alloc(rom, "bank1c", words(SC.hint_text(secret["spot"])))
        rom[b1(QUOTES) + 2 * SC.HINT_QUOTE:b1(QUOTES) + 2 * SC.HINT_QUOTE + 2] = bytes([at & 0xFF, at >> 8])
        if secret["spot"]:              # (Dongo's words over $1D's and $1E's old room: 75 bytes; $1E is the wood
            spare(rom, SC.DONGO_QUOTE, words(SC.DONGO), 2)   #  shop's, at $0F's old room)
        lib = Asm(space.next_free(rom, "bank1b"))
        _secret_lib(lib)
        assert space.alloc(rom, "bank1b", lib.bytes()) == lib.org
        sx = Asm(space.next_free(rom, "bank1d"))
        _secret(sx, secret, lib.labels)
        assert space.alloc(rom, "bank1d", sx.bytes()) == sx.org
        secret = dict(secret, labels=dict(sx.labels, **lib.labels))
    from . import hard as HD
    hcp = hc_prices(seed) if gambit and HD.HARD["on"] and not HD.HARD["core"] else None
    a = engine(space.next_free(rom, "bank1"), ls, pr, tri, wd, secret, gambit, hcp, rare)
    if hcp:
        from . import relics as RL
        RL.extend9(rom, {FN_SHC: "shc9"}, lambda org: _shc9(org, hcp))
    code = a.bytes()
    # the data's address in the reader's ADC #lo / ADC #hi
    d = a.labels["data"]
    code = bytearray(code)
    code[a.labels["dlo"] - a.org + 1] = d & 0xFF
    code[a.labels["dhi"] - a.org + 1] = d >> 8
    assert space.alloc(rom, "bank1", bytes(code)) == a.org
    from . import relics as RL         # (bank 8's part, placed with the gate's routines)
    from . import hard as HD
    fns = {FN_TRI: "tri8", FN_OK: "ok8", FN_EOL: "eol8", FN_PRICE: "price8", FN_DISC: "disc8",
           **({FN_TREQ: "treq8"} if HD.HARD["on"] else {})}
    RL.extend(rom, fns, lambda org: bank8(org, tri, pr))
    R.expect(rom, b1(QUOTE_STORE), b"\x8D\x15\x04", "InitCave's quote store")
    s = a.labels["shop"]
    rom[b1(QUOTE_STORE):b1(QUOTE_STORE) + 3] = bytes([0x20, s & 0xFF, s >> 8])
    R.expect(rom, b1(HEART_TEST), HEART_BYTES, "the sword caves' heart test")
    tr = a.labels["trireq"]
    if gambit:
        rom[b1(HEART_TEST):b1(HEART_TEST) + len(HEART_BYTES)] = (                # JSR TRI / BCS take / RTS
        bytes([0x20, tr & 0xFF, tr >> 8, 0xB0, 0x890F - (HEART_TEST + 5), 0x60]) + b"\xEA" * (len(HEART_BYTES) - 6))
    if secret and secret["spot"] and secret["spot"]["sale"]:
        R.expect(rom, b1(CAVE_TAKE), bytes([0x20, 0x70, 0x73]), "the cave's take (JSR TakeItem)")
        c = secret["labels"]["ctake"]
        rom[b1(CAVE_TAKE) + 1:b1(CAVE_TAKE) + 3] = bytes([c & 0xFF, c >> 8])
    if wd:
        R.expect(rom, b1(TAKE_TEST_LDA), b"\xAD\x50\x03", "InitCave's type before its take test")
        w = a.labels["wchk"]
        rom[b1(TAKE_TEST_LDA):b1(TAKE_TEST_LDA) + 3] = bytes([0x20, w & 0xFF, w >> 8])
    R.expect(rom, b1(TAKE_TEST), b"\xC9\x7B", "InitCave's take test")
    am = secrets(seed) if gambit else {}
    if gambit:
        rom[b1(TAKE_TEST) + 1] = SHOP_TYPES[0]
        tri_hints(rom, tri)
    # the secret caves' amounts
    for c, v in am.items():
        o = CAVE_PRICES + 3 * c + 1
        assert rom[o] in (10, 30, 100), (hex(c), rom[o])
        rom[o] = v
    return dict(labels=a.labels, lines=ls, prices=pr, secrets=am, tri=tri, wood=wd, size=len(code))
