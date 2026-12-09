"""Item markers (owner 2026-12-02): the icon of the item a secret needs, drawn into the secret's square.

  none  no markers
  have  a marker only once Link has that item (bombs: at least one; the red candle for a green bush)
  on    every marker, always
  random  one of the three, picked when the patch is built

What needs what: a bomb wall bombs; a burnable bush the red candle if green (palette 2), else the blue (either
candle burns it: gambit.overworld.candle_rule); a push rock the power bracelet; a recorder screen the recorder (its
marker on the stair's square, column 7 row F). A grave that pushes (owner 2026-12-04): the bracelet's icon, with
no item needed - "have" marks it from the start, as "on". Armos: no marker.

How (background tiles, no cost a frame): the art is the square's own four tiles with the item's sprite (8x16) laid
over its middle with a black outline, in the screen's palette there; the tiles go in the common background
patterns' blank $31-$60. LayoutRoomOrCaveOW (bank 5)'s loop end ($AABA: BCS / JMP next column) jumps to a stub that,
once the screen's squares are in PlayAreaTiles ($6530), looks the screen up: if it has a marker, Link has the item
(the table's minimum; 0 for "on"), the square still shows its plain look (not opened) and the layout is not a
cave's (mode $0B), its four tiles become the marker's. An opened secret draws its own tiles over it."""
import random

from . import rom as R, space

MODES = ("none", "have", "on")
PLAY = 0x6530                           # PlayAreaTiles: 22 tiles a column, column-major
COMMON_BG = 0x878F                      # (file) CommonBackgroundPatterns tile 0
OW_BG = 0xC94B                          # (file) the overworld's background patterns, tile $70
SPR = 0x808F                            # (file) Link's and the items' sprite patterns tile 0
FREE_TILES = range(0x31, 0x54)          # blank in both ROMs, never drawn ($54-$55: gambit.bombup's picture; $56-$5D: gambit.relics' pictures; $5F: gambit.leveling's icon; $60-$61: the scroll's sprite 0, keep blank)
LAYOUT_END = 0xAABA                     # bank 5: BCS RTS / JMP $AA2E
SQ_PRIMARY, SQ_SECONDARY = 0xA97C, 0xA9B4
BOMBS, CANDLE, BRACELET, RECORDER = 0x0658, 0x065B, 0x0665, 0x065C
# icon: (sprite tile, its colours 1-3 -> the background's 0-3)
ICONS = {
    "bomb": (0x34, {1: 3, 2: 2, 3: 0}),
    "red candle": (0x26, {1: 2, 2: 0, 3: 2}),
    "blue candle": (0x26, {1: 2, 2: 0, 3: 3}),
    "bracelet": (0x4E, {1: 3, 2: 2, 3: 0}),
    "recorder": (0x24, {1: 2, 2: 3, 3: 0}),
}
ICONS["grave"] = ICONS["bracelet"]      # (a grave that pushes: the bracelet's picture)
# where the icon's 8 columns sit in the square (x 0-15): the middle, but the recorder's (3 pixels wide, columns 3-5)
# 2 pixels right, so it and its outline lie in the square's right tiles alone: its left tiles stay the square's own
# (owner 2026-12-04: room for the grave's marker - 4 tiles a combo but the recorder's 2)
AT = {"recorder": 6}
NEED = {"bomb": (BOMBS, 1), "red candle": (CANDLE, 2), "blue candle": (CANDLE, 1), "bracelet": (BRACELET, 1),
        "recorder": (RECORDER, 1), "grave": (BRACELET, 0)}


def _tile(rom, o):
    b = rom[o:o + 16]
    return [[((b[y] >> (7 - x)) & 1) | (((b[8 + y] >> (7 - x)) & 1) << 1) for x in range(8)] for y in range(8)]


def _bytes(px):
    lo = bytes(sum(((px[y][x] & 1) << (7 - x)) for x in range(8)) for y in range(8))
    hi = bytes(sum((((px[y][x] >> 1) & 1) << (7 - x)) for x in range(8)) for y in range(8))
    return lo + hi


def _bg(rom, t):
    return _tile(rom, (COMMON_BG + 16 * t) if t < 0x70 else (OW_BG + 16 * (t - 0x70)))


def quad(rom, sq):
    """A square's four tiles: top-left, bottom-left, top-right, bottom-right."""
    if sq < 0x10:
        o = R.off(5, SQ_SECONDARY) + 4 * sq
        return tuple(rom[o:o + 4])
    t = rom[R.off(5, SQ_PRIMARY) + sq]
    return (t, t + 1, t + 2, t + 3)


def art(rom, base, icon):
    """16x16 pixels (colour indexes): the base square's tiles with the icon over its middle, outlined in black."""
    tl, bl, tr, br = (_bg(rom, t) for t in base)
    px = [tl[y] + tr[y] for y in range(8)] + [bl[y] + br[y] for y in range(8)]
    t, cmap = ICONS[icon]
    ic = _tile(rom, SPR + 16 * t) + _tile(rom, SPR + 16 * (t + 1))
    mask = [[ic[y][x] != 0 for x in range(8)] for y in range(16)]
    at = AT.get(icon, 4)
    for y in range(16):                 # the outline: around the icon, inside the square
        for x in range(-1, 9):
            near = any(0 <= y + dy < 16 and 0 <= x + dx < 8 and mask[y + dy][x + dx]
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if near and not (0 <= x < 8 and mask[y][x]) and 0 <= x + at < 16:
                px[y][x + at] = 0
    for y in range(16):
        for x in range(8):
            if mask[y][x]:
                px[y][x + at] = cmap[ic[y][x]]
    return px


def _split(px):
    """16x16 -> the four tiles' bytes (top-left, bottom-left, top-right, bottom-right)."""
    return [_bytes([row[x0:x0 + 8] for row in px[y0:y0 + 8]]) for x0, y0 in ((0, 0), (0, 8), (8, 0), (8, 8))]


def pick(mode, seed=None):
    if mode == "random":
        mode = random.Random(seed).choice(MODES)
    assert mode in MODES, mode
    return mode


USED = {}                               # (tests: the tiles made, by rom)


def apply(rom: bytearray, marks, mode: str, extra=()) -> dict:
    """marks: [(screen, column, row, icon, base square)]. extra: [(screen, column, row, icon, base square, address,
    least)]: drawn whatever the mode, once the byte at address (page $06) is at least least (gambit.secret's spot).
    Returns {screen: icon} drawn (none: {})."""
    UNMARK.pop(id(rom), None)
    if mode == "none":
        marks = []
        if not extra:
            return {}
    need = {}
    for s, c, r, icon, sq, addr, least in extra:
        marks = [m for m in marks if m[0] != s] + [(s, c, r, icon, sq)]
        need[s] = (addr, least)
    combos = sorted({(icon, quad(rom, sq)) for _, _, _, icon, sq in marks})
    tiles, free, made = {}, list(FREE_TILES), {}
    USED[id(rom)] = made
    for icon, base in combos:           # (a tile the art leaves as the square's own: that tile, no new one)
        ts = []
        parts = list(zip(base, _split(art(rom, base, icon))))
        new = {d for t0, d in parts if d != _bytes(_bg(rom, t0)) and d not in made}
        if len(new) > len(free):        # (owner 2026-12-04, custom graphics: no room left: that marker isn't drawn)
            continue
        for t0, data in parts:
            if data == _bytes(_bg(rom, t0)):
                ts.append(t0)
                continue
            if data in made:            # (owner 2026-12-04: the same picture made already: that tile)
                ts.append(made[data])
                continue
            assert free, "marker tiles: no room"
            t = free.pop(0)
            assert not any(rom[COMMON_BG + 16 * t:COMMON_BG + 16 * t + 16]), hex(t)
            rom[COMMON_BG + 16 * t:COMMON_BG + 16 * t + 16] = data
            made[data] = t
            ts.append(t)
        tiles[(icon, base)] = ts
    marks = [m for m in marks if (m[3], quad(rom, m[4])) in tiles]
    n = len(marks)
    idx = bytearray([0xFF] * 128)
    cols = [bytearray(n) for _ in range(13)]          # item, min, ptr lo, ptr hi, expected, t0-t3, base 1-3
    for i, (s, c, r, icon, sq) in enumerate(sorted(marks)):
        assert idx[s] == 0xFF, s
        idx[s] = i
        addr, least = NEED[icon]
        if mode == "on":
            least = 0
        addr, least = need.get(s, (addr, least))
        p = PLAY + 44 * c + 2 * r
        base = quad(rom, sq)
        for k, v in enumerate((addr & 0xFF, least, p & 0xFF, p >> 8, base[0],
                               *tiles[(icon, base)], *base[1:])):
            cols[k][i] = v
    data = b"".join(bytes(c) for c in cols)
    # (2026-12-08) the columns' table and the routines where bank 5 has room: the columns' run first (Chaos' new
    # columns can fill it: then another of bank 5's runs); the screens' index (128 bytes) in the smallest run it fits
    room = lambda r: space.REGIONS[r][2] - space.next_free(rom, r)
    reg = next((r for r in ("columns", "bank5h", "bank5", "bank5d", "bank5e", "bank5b") if room(r) >= len(data) + 160),
               None)
    assert reg, f"bank 5: no room for the markers ({len(data)} bytes)"
    ctab = space.alloc(rom, reg, data)
    col = lambda k: ctab + k * n
    ireg = min((r for r in ("bank5d", "bank5e", "bank5", "columns", "bank5h", "bank5b")
                if room(r) >= 128 + (160 if r == reg else 0)),
               key=room)
    tab = space.alloc(rom, ireg, bytes(idx))
    from .asm import Asm
    a = Asm(space.next_free(rom, reg))
    a.b(0xB0, 0x03, 0x4C, 0x2E, 0xAA)                                  # BCS end / JMP next column (as the game)
    a.b(0xA5, 0x10).br(0xD0, "x")                                      # end: the overworld only (level 0)
    a.b(0xA5, 0x12, 0xC9, 0x0B).br(0xF0, "x")                          # not a cave's layout (mode $0B: going in)
    a.b(0xA4, 0xEB).abs(0xB9, tab).b(0xC9, 0xFF).br(0xF0, "x").b(0xAA)  # X = the screen's marker, or RTS
    a.abs(0xBC, col(0)).b(0xB9, 0x00, 0x06).abs(0xDD, col(1)).br(0x90, "x")   # Link's item below the minimum: RTS
    a.abs(0xBD, col(2)).b(0x85, 0x0C).abs(0xBD, col(3)).b(0x85, 0x0D)
    a.b(0xA0, 0x00, 0xB1, 0x0C).abs(0xDD, col(4)).br(0xD0, "x")        # not the plain look (opened): RTS
    a.abs(0xBD, col(5)).b(0x91, 0x0C, 0xC8).abs(0xBD, col(6)).b(0x91, 0x0C)
    a.b(0xA0, 22).abs(0xBD, col(7)).b(0x91, 0x0C, 0xC8).abs(0xBD, col(8)).b(0x91, 0x0C)
    a.label("x").b(0x60)
    code = a.bytes()
    at = space.alloc(rom, reg, code)
    assert at == a.org
    R.expect(rom, R.off(5, LAYOUT_END), b"\xB0\x34\x4C\x2E\xAA", "the layout loop's end")
    rom[R.off(5, LAYOUT_END):R.off(5, LAYOUT_END) + 5] = bytes([0x4C, at & 0xFF, at >> 8, 0xEA, 0xEA])
    # UNMARK (owner 2026-12-02: a marked bush or rock stays solid): once the screen is drawn (the room hook, mode 5,
    # gambit.leveling.room_hook) its square's plain tiles go back into PlayAreaTiles, which Link's moves test (the
    # first unwalkable tile, $89: the marker's tiles are below it); the screen keeps showing the marker
    u = Asm(space.next_free(rom, reg))
    u.b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "x").b(0xA5, 0x10).br(0xD0, "x")
    u.b(0xA4, 0xEB).abs(0xB9, tab).b(0xC9, 0xFF).br(0xF0, "x").b(0xAA)
    u.b(0xA5, 0x0C, 0x48, 0xA5, 0x0D, 0x48)
    u.abs(0xBD, col(2)).b(0x85, 0x0C).abs(0xBD, col(3)).b(0x85, 0x0D)
    u.b(0xA0, 0x00, 0xB1, 0x0C).abs(0xDD, col(5)).br(0xD0, "p")      # (the marker there)
    u.abs(0xBD, col(4)).b(0x91, 0x0C, 0xC8).abs(0xBD, col(10)).b(0x91, 0x0C)
    u.b(0xA0, 22).abs(0xBD, col(11)).b(0x91, 0x0C, 0xC8).abs(0xBD, col(12)).b(0x91, 0x0C)
    u.label("p").b(0x68, 0x85, 0x0D, 0x68, 0x85, 0x0C)
    u.label("x").b(0x60)
    assert space.alloc(rom, reg, u.bytes()) == u.org
    UNMARK[id(rom)] = u.org
    return {s: icon for s, _, _, icon, _ in marks}


UNMARK = {}                             # (id of the ROM: UNMARK's address, for gambit.leveling.room_hook)


def _w(a):
    return a & 0xFF, a >> 8
