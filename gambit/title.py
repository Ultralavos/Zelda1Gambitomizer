"""(owner 2026-12-07) The title screen and the file code.

Title: under "(c)1986 NINTENDO" the title screen's rows (bank 6's title rows, $2240-$22A0: each a PPU record of 32
  tiles, the cliffs at the ends kept) read LINK'S GAMBIT / A ZELDA 1 GAMBITOMIZER / BETA <version> / SEED <seed>, in
  place of PUSH START BUTTON.
File code: four of the game's own item pictures (CODE_ICONS: 28, its sprite tiles, palette 3 - the file select's cursor
  heart's red, orange and white) above the first file, where "- S E L E C T -" was (its text blanked: bank 6's record
  at $20A8), drawn every frame of the file select (bank 2 $A5D9's JMP $A638, the cursor's draw done, becomes JMP
  FSEL: the icons into OAM entries FIRST.., then $A638). The four come from a hash of the version, the seed and
  every option of the game (not the player's own), so two players with the same code play the same game; the
  website shows the same four (code())."""
import hashlib
from . import VERSION, rom as R, space
from .asm import Asm

# (name, sprite tile) - each a picture of its own (owner 2026-12-07: no two that are one sprite in other colors -
# one sword for the wood and white, one ring, one candle...; the magical sword's sprite is its own). The game draws
# a tile under $20 or in $62-$7B as a mirrored pair, $7C up as two tiles (t, t + 2), the rest one narrow sprite.
CODE_ICONS = (("Ring", 0x46), ("Wand", 0x4A), ("Sword", 0x20), ("Magic Sword", 0x48), ("Candle", 0x26),
              ("Heart", 0xF3), ("Heart Container", 0x68), ("Bomb", 0x34), ("Fairy", 0x50), ("Potion", 0x40),
              ("Beam", 0x7C), ("Raft", 0x6C), ("Ladder", 0x76), ("Triforce", 0x6E), ("Compass", 0x6A),
              ("Map", 0x42), ("Key", 0x2E), ("Magic Key", 0x2C), ("Book", 0x4C), ("Recorder", 0x24),
              ("Boomerang", 0x36), ("Bait", 0x22), ("Magic Shield", 0x56), ("Clock", 0x66), ("Bow", 0x2A),
              ("Arrow", 0x28), ("Rupee", 0x32), ("Bracelet", 0x4E))
N_ICONS, FIRST, ICON_Y, ICON_GAP = 4, 40, 35, 24
FSEL_AT, FSEL_BYTES = 0xA5D9, bytes.fromhex("4c38a6")      # bank 2: the file select's frame, on to $A638
SELECT_REC = bytes.fromhex("20a80f62241c240e2415240e240c241d2462")   # bank 6: "- S E L E C T -" at $20A8
TITLE_ANCHOR = bytes.fromhex("f001090806241712171d0e170d18")      # bank 6: (c)1986 NINTENDO's row
ROWS = {0x2240: (4, 28), 0x2260: (4, 28), 0x2280: (6, 28), 0x22A0: (7, 28)}   # each row's text room (columns)
CHARS = {" ": 0x24, ".": 0x2C, "'": 0x2A, "-": 0x2F, ",": 0x28, "!": 0x29, "?": 0x2E}


def code(seed, options) -> list:
    """The file code: N_ICONS indexes into CODE_ICONS, from the version, the seed and the game's options (a dict)."""
    key = f"{VERSION}|{seed}|" + "|".join(f"{k}={options[k]}" for k in sorted(options))
    h = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")
    out = []
    for _ in range(N_ICONS):
        h, i = divmod(h, len(CODE_ICONS))
        out.append(i)
    return out


def sprites(t: int) -> list:
    """An icon's two sprites as the game draws its item: (dx, tile, flip bits, dy); a narrow one's second off screen."""
    if t == 0xF3:                       # (the heart: its 8 high in a 16 high sprite's top, down to the middle)
        return [(4, t, 0x00, 4), (None, t, 0x00, 0)]
    if 0x20 <= t < 0x62:
        return [(4, t, 0x00, 0), (None, t, 0x00, 0)]
    if t < 0x7C:
        return [(0, t, 0x00, 0), (8, t, 0x40, 0)]
    return [(0, t, 0x00, 0), (8, t + 2, 0x00, 0)]


def _enc(s: str) -> bytes:
    out = []
    for c in s.upper():
        if c.isdigit():
            out.append(ord(c) - 48)
        elif "A" <= c <= "Z":
            out.append(ord(c) - 55)
        else:
            out.append(CHARS.get(c, 0x24))
    return bytes(out)


def _find(rom, bank: int, pat: bytes, what: str) -> int:
    lo = R.off(bank, 0x8000)
    i = bytes(rom[lo:lo + 0x4000]).find(pat)
    assert i >= 0, what
    return lo + i


def apply(rom: bytearray, seed, icons) -> None:
    """The title's words (the version, the seed) and the file code's icons (icons: code()'s indexes)."""
    a0 = _find(rom, 6, TITLE_ANCHOR, "the title's (c)1986 NINTENDO")
    lines = {0x2240: "LINK'S GAMBIT", 0x2260: "A ZELDA 1 GAMBITOMIZER", 0x2280: f"BETA {VERSION}",
             0x22A0: f"SEED {seed}"}
    for at, text in lines.items():
        i = bytes(rom[a0:a0 + 0x100]).find(bytes([at >> 8, at & 0xFF, 0x20]))
        assert i >= 0, hex(at)
        row = a0 + i + 3
        lo, hi = ROWS[at]
        t = _enc(text)[:hi - lo]
        assert all(v == 0x24 for v in rom[row + lo:row + hi]) or at == 0x2280, hex(at)   # (PUSH START BUTTON's row)
        rom[row + lo:row + hi] = b"\x24" * (hi - lo)
        start = lo if at == 0x22A0 else lo + (hi - lo - len(t)) // 2     # (owner 2026-12-07: the seed from the left,
                                                                            #  under ZELDA: room for a long one)
        rom[row + start:row + start + len(t)] = t
    s = _find(rom, 6, SELECT_REC, "the file select's - S E L E C T -")
    rom[s + 3:s + len(SELECT_REC)] = b"\x24" * (len(SELECT_REC) - 3)
    # FSEL (bank 2): the icons into OAM, then the game's $A638
    a = Asm(space.next_free(rom, "bank2"))
    x0 = 128 - (N_ICONS * ICON_GAP - ICON_GAP + 16) // 2
    a.label("fsel").b(0xA2, 8 * N_ICONS - 1)
    a.label("fs_l").abs(0xBD, "tbl").abs(0x9D, 0x0200 + 4 * FIRST).b(0xCA).br(0x10, "fs_l").abs(0x4C, 0xA638)
    tbl = []
    for k, i in enumerate(icons):
        for dx, t, fl, dy in sprites(CODE_ICONS[i][1]):
            tbl += [ICON_Y + dy if dx is not None else 0xF8, t, 0x03 | fl, x0 + k * ICON_GAP + (dx or 0)]
    a.label("tbl").b(*tbl)
    assert space.alloc(rom, "bank2", a.bytes()) == a.org
    R.expect(rom, R.off(2, FSEL_AT), FSEL_BYTES, "the file select's frame")
    rom[R.off(2, FSEL_AT):R.off(2, FSEL_AT) + 3] = bytes([0x4C, a.org & 0xFF, a.org >> 8])
