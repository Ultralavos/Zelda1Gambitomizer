"""New enemies (owner 2026-12-02; Legend of Link's, one at a time; the "New Enemies" option). No cost on an ordinary
frame: an enemy changes as it is made (InitObject), never in a routine that runs every frame for it.

Brown Darknut (LoL's): every red Darknut ($0B) once Link has 9 heart containers (HeartValues' high nibble $80; the
containers enemies see, as Leveling counts them):
  - 10 health (red: 4), the blue Darknut's speed step up ($30; red $20, blue $28), 2 hearts on touch (red: 1; the
    blue's 2), XP: the blue's + 2 (gambit.leveling);
  - drawn brown: the red Darknut's six frames ($64-$69, its own) use sprite palette 3, which is sent as dark brown
    $17, tan $27 and Link's tunic color (palette 3 is the bosses': a boss room sends its own; no room has both).
Below 9 containers each red Darknut's init puts the red ones back (frames palette 2, 1 heart).

How:
  init     InitObject's STA ObjHP,X (bank 7 $FD67, bank 4 in) becomes JSR INIT (bank 4): the health stored, then for a
           red Darknut ([$00] = $0B) the health, the damage table's entry (WRAM $7A4A + type), its frames' palettes
           (WRAM $76DF + frame) and the colors (the tile buffer, once a frame: PALF);
  speed    the Darknut's first update (bank 4 $9B25: LDA #$20 / LDY type / CPY #$0B / BEQ / LDA #$28 / STA $03BC,X)
           becomes JSR SPEED: red $20 or $30 (brown), blue $28 - once per Darknut."""
from . import rom as R, space
from .asm import Asm

HEARTS = 0x066F                         # HeartValues: containers - 1 in the high nibble
INIT_AT, INIT_BYTES = 0xFD67, bytes.fromhex("9d8504")      # bank 7: InitObject's STA ObjHP,X
SPEED_AT = 0x9B25                       # bank 4: the Darknut's first update
SPEED_BYTES = bytes.fromhex("a920bc4f03c00bf002a9289dbc03")
DMG, PALT = 0x7A4A, 0x76DF              # WRAM: damage by type; each sprite frame's palette (bit 7: the flip)
FRAMES = 0x7594                         # WRAM: each type's first frame at + type + 1
LEVEL = 0x6B7E                          # WRAM: the level information (its palettes from + 3)
TUNIC = LEVEL + 3 + 16 + 1              # sprite palette 0's color 1: Link's tunic
BUF = 0x0301                            # the tile buffer's length; its data from $0302
PALF = 0x0195                           # gambit.ram
RED, BLUE = 0x0B, 0x0C
BROWN_AT, BROWN_HP, BROWN_SPEED, BROWN_DMG = 0x80, 0xA0, 0x30, 2
BROWN_XP = 2                            # (on the blue Darknut's)
BROWN_COLORS = (0x17, 0x27)             # dark brown, tan; then Link's tunic


def _wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def init_code(org, rom) -> Asm:
    first = _wram(rom, FRAMES + RED + 1)
    n = _wram(rom, FRAMES + BLUE + 1) - first
    red_dmg = _wram(rom, DMG + RED)
    red_pal = _wram(rom, PALT + first) & 0x03
    a = Asm(org)
    a.label("init").abs(0x9D, 0x0485).b(0xA5, 0x00, 0xC9, RED).br(0xF0, "dk").b(0x60)
    a.label("dk").b(0x48, 0x8A, 0x48, 0x98, 0x48)
    a.abs(0xAD, HEARTS).b(0xC9, BROWN_AT).br(0x90, "red")
    a.b(0xA9, BROWN_HP).abs(0x9D, 0x0485)                               # (X: the object)
    a.b(0xA9, BROWN_DMG).abs(0x8D, DMG + RED).b(0xA2, n - 1)
    a.label("pb").abs(0xBD, PALT + first).b(0x09, 0x03).abs(0x9D, PALT + first).b(0xCA).br(0x10, "pb")
    a.b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "out").abs(0x8D, PALF)         # (the colors: once a frame)
    a.abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + BROWN_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.abs(0xAD, TUNIC).abs(0x9D, BUF + 6).b(0xA9, 0xFF).abs(0x9D, BUF + 7)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).br(0xD0, "out")
    a.label("red").b(0xA9, red_dmg).abs(0x8D, DMG + RED).b(0xA2, n - 1)
    a.label("pr").abs(0xBD, PALT + first).b(0x29, 0xFC, 0x09, red_pal).abs(0x9D, PALT + first).b(0xCA).br(0x10, "pr")
    a.label("out").b(0x68, 0xA8, 0x68, 0xAA, 0x68, 0x60)
    # SPEED (the Darknut's first update; X the object): red $20 / brown $30, blue $28
    a.label("speed").b(0xA9, 0x28).abs(0xBC, 0x034F).b(0xC0, RED).br(0xD0, "sp")
    a.abs(0xAD, HEARTS).b(0xC9, BROWN_AT, 0xA9, 0x20).br(0x90, "sp").b(0xA9, BROWN_SPEED)
    a.label("sp").abs(0x9D, 0x03BC).b(0x60)
    return a


def apply(rom: bytearray) -> dict:
    a = init_code(space.next_free(rom, "bank4"), rom)
    assert space.alloc(rom, "bank4", a.bytes()) == a.org
    L = a.labels
    R.expect(rom, R.off(7, INIT_AT), INIT_BYTES, "InitObject's STA ObjHP,X")
    rom[R.off(7, INIT_AT):R.off(7, INIT_AT) + 3] = bytes([0x20, L["init"] & 0xFF, L["init"] >> 8])
    R.expect(rom, R.off(4, SPEED_AT), SPEED_BYTES, "the Darknut's first update")
    rom[R.off(4, SPEED_AT):R.off(4, SPEED_AT) + len(SPEED_BYTES)] = (
        bytes([0x20, L["speed"] & 0xFF, L["speed"] >> 8]) + b"\xEA" * (len(SPEED_BYTES) - 3))
    return L
