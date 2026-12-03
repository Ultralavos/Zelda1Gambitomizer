"""The shrine prizes' cave (owner 2026-12-02; with shrines, 1 seed in 3), and the smuggler's hint.

The spot: a screen with no way in on this seed's overworld that has a secret (a bomb wall, a bush to burn, a rock to
push) on another overworld: Gambit's for the quests' overworlds, the quests' for Gambit's, any for Chaos; its square
shows the plain look here. The build keeps the screen as it is and adds its secret version as a layout of its own
(the secret's square painted in). Once Link has all four shrine prizes, the overworld's load (gambit.shrines' bank 6
wrapper) puts that version in: the screen's layout, its way in (destination: the take-any cave, $11), where Link
comes out, and the file's flags ($067B) bit 7 (ON), which shows the spot's marker (gambit.markers, with Markers
off too: the byte at least $80). (Until 0.093 ON was $067C: the game's own most bombs, set to 0 or 1 at each
overworld load.)

The cave: the take-any old man: "A TURNCOAT DODONGO NAMED DONGO HELPED ME SMUGGLE THESE." Take one of three: silver
arrows, red ring, magic key; each one Link has gives way to the next of bow, then a red potion. The seed's triforce
sale (none, 1, 2 or 3 pieces, each a quarter): in the magic key's place, the pieces Link lacks (at most the seed's),
50 rupees a piece; bought, those pieces are his.

The hint: a fifth potion shop becomes a hint old man (destination $15): with the cave, where to head (ZORA's
regions); without, "THE OLD SMUGGLER IS ON VACATION." """
import random

from . import overworld as O, rom as R, space
from .asm import Asm

CHANCE = 1 / 3
SALES = (0, 1, 2, 3)
SALE_PRICE = 50
TAKE_ANY, HINT_DEST = 0x11, 0x15
ON, ON_BIT = 0x067B, 0x80              # the file's flags' bit 7 once the four prizes are taken (the marker's "item": the
                                        #  byte at least $80; set again at each overworld load)
SALE_N = 0x0169                         # RAM: the pieces this visit sells
DONGO = ["A TURNCOAT DODONGO NAMED", "DONGO HELPED ME SMUGGLE", "THESE."]
VACATION = ["THE OLD SMUGGLER IS", "ON VACATION."]
DONGO_QUOTE, HINT_QUOTE = 0x1D, 0x1A    # (quotes no person says in this game: gambit.offers.SPARE_QUOTES' study)
# ZORA's regions (zora.generate.steps.hint_text.REGION_TABLE), as where to head
REGION = (
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 5, 9, 9, 9, 7, 7,
    1, 1, 1, 1, 1, 1, 1, 6, 6, 6, 6, 9, 9, 9, 7, 7,
    2, 2, 2, 2, 2, 2, 5, 6, 10, 10, 10, 10, 10, 7, 7, 7,
    2, 2, 2, 2, 5, 5, 5, 5, 5, 5, 10, 10, 8, 8, 7, 7,
    2, 2, 5, 5, 5, 5, 5, 5, 5, 10, 10, 10, 8, 8, 8, 7,
    2, 3, 3, 3, 5, 5, 5, 4, 4, 5, 5, 8, 8, 8, 8, 7,
    2, 3, 3, 3, 3, 6, 4, 4, 4, 5, 5, 8, 8, 8, 8, 7,
    3, 3, 3, 3, 3, 6, 4, 4, 4, 4, 4, 7, 7, 7, 7, 7)
HEAD = {1: "UP ON DEATH MOUNTAIN.", 2: "OVER NEAR THE GRAVEYARD.", 3: "IN THE DEAD WOODS.",   # (owner 2026-12-02)
        4: "BACK BY VANILLA START.", 5: "IN A LAKESIDE PROPERTY.", 6: "ALONG THE RIVER.",
        7: "OUT NEAR THE COAST.", 8: "IN THE LUSH EAST FOREST.", 9: "UP IN THE LOST HILLS.",
        10: "IN THE ARID DESERT."}
KIND_SQ = {"bomb": O.SQ_BOMB, "red candle": O.SQ_TREE, "blue candle": O.SQ_TREE, "bracelet": O.SQ_ROCK}
_VARIANTS = {}


def variants(src: bytes) -> dict:
    """{name: marks} of the three overworlds (seed-independent: kept)."""
    key = hash(bytes(src))
    if key not in _VARIANTS:
        q2 = O.second_quest(src)
        g = bytearray(src)
        space.reset(g)
        O.gambit_base(g, None)
        _VARIANTS[key] = {"1q": O.marks(src, 1), "2q": O.marks(q2, 2), "gambit": O.marks(g, 0)}
        _VARIANTS[key]["_keep"] = g             # (its id stays taken: gambit.space keys on it)
    return _VARIANTS[key]


def others(ow: str):
    return {"1q": ("gambit",), "2q": ("gambit",), "gambit": ("1q", "2q"), "chaos": ("1q", "2q", "gambit")}[ow]


def _exit(L, kind, col, row):
    """Where Link comes out (A's column, F's row: the row - 1), as gambit.overworld.gambit_base places it; None:
    nowhere."""
    if kind == "bomb":
        return col, row - 1
    ex = next((c for c in (col - 1, col + 1) if 0 <= c < 16 and L[c][row] == 0x0E), None)
    if ex is not None:
        return ex, row - 1
    if row < 10 and L[col][row + 1] == 0x0E:
        return col, row
    if row > 1 and L[col][row - 1] == 0x0E:
        return col, row - 2
    return None


def choose(out: bytes, src: bytes, ow: str, quest: int, rng):
    """The spot: {screen, col, row, icon, base, kind} or None."""
    spots = list(out[O.STAIR_SPOTS:O.STAIR_SPOTS + 4])
    cands = []
    var = variants(src)
    for v in others(ow):
        for s, c, r, icon, base in var[v]:
            if icon not in KIND_SQ or O.ways_in(out, s, quest, True):
                continue
            L = O.layout(out, s)
            if L[c][r] != base or base != O.PLAIN[KIND_SQ[icon]]:
                continue
            if icon == "bracelet" and (c << 4 | 4 + r) not in spots:
                continue
            if _exit(L, "bomb" if icon == "bomb" else "stairs", c, r) is None:
                continue
            ic = icon if icon in ("bomb", "bracelet") else (
                "red candle" if O.palette_at(out, s, c, r) == 2 else "blue candle")
            cands.append((s, c, r, ic, base))
    cands = sorted(set(cands))
    if not cands:
        return None
    s, c, r, icon, base = rng.choice(cands)
    return dict(screen=s, col=c, row=r, icon=icon, base=base)


def build(out: bytearray, spot: dict):
    """The secret version's layout and table values; returns the spot with on = (A, B, D, F), or None when the
    overworld has no layout left for it (Chaos with every new layout taken: no cave this seed)."""
    from . import columns
    if not columns.free_layouts(out):
        return None
    s, c, r, icon = spot["screen"], spot["col"], spot["row"], spot["icon"]
    lay = out[O.D + s] & 0x7F
    codes = list(out[O.LAYOUTS + 16 * lay:O.LAYOUTS + 16 * lay + 16])
    sq = O.column(out, codes[c])
    sq[r] = KIND_SQ[icon]
    codes[c] = columns.add(out, sq)
    new = columns.new_layout(out, codes)
    L = O.layout(out, s)
    ex, ey = _exit(L, "bomb" if icon == "bomb" else "stairs", c, r)
    a = ex << 4 | out[O.A + s] & 0x0F
    b = TAKE_ANY << 2 | out[O.B + s] & 0x03
    d = out[O.D + s] & 0x80 | new
    f = out[O.F + s] & 0x38 | ey
    if icon == "bracelet":
        spots = list(out[O.STAIR_SPOTS:O.STAIR_SPOTS + 4])
        f = f & 0xCF | spots.index(c << 4 | 4 + r) << 4
    spot.update(on=(a, b, d, f), layout=new)
    return spot


def hint_text(spot) -> list:
    if spot is None:
        return VACATION
    rows = ["CLEAR ALL 4 SHRINES,", "YOUR PRIZE AWAITS", HEAD[REGION[spot["screen"]]]]
    assert all(len(r) <= 24 for r in rows), rows
    return rows


def place_hint(rom: bytearray, quest: int, rng) -> int:
    """A fifth potion shop: the hint old man. Its screen."""
    from .shrines import POTION_SHOP
    shops = [s for s in range(128) if rom[O.B + s] >> 2 == POTION_SHOP and O.ways_in(rom, s, quest, True)]
    s = rng.choice(shops)
    rom[O.B + s] = HINT_DEST << 2 | rom[O.B + s] & 0x03
    return s
