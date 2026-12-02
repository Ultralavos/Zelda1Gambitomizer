"""Leveling (owner 2026-12-02; the basics of Legend of Link's experience hearts): Link earns XP for kills and every 50
XP is a heart container (and a heart), up to 16.

XP for a kill = the enemy's value - Link's heart containers (nothing when that is 0 or less); a boss's value is
flat (no containers taken off). With 16 containers Link earns no more. The XP is kept at $0677, an inventory byte the
game never uses, so it is saved with the file. The status bar shows "XP" and the two digits under the rupees.

How:
  the kill   the death routine's kill-count step (bank 7 $FCBD, bank 4 in: LDA ObjType,X / CMP #$11 / BEQ /
             INC $034F) becomes JSR KILL (bank 4): the value from the table (object types below $4B), the XP added,
             each 50 a heart container (TakeItem, $7370 in RAM: the jingle, the container and a heart); then the
             vanilla step.
  the digits World_ChangeRupees' LDA FrameCounter / LSR (bank 1 code run from RAM, bank 5 in) becomes JSR SHOW
             (bank 5): on the odd frames (the game's status bar work is on the even ones) it adds "XP" and the
             digits to the end of the game's tile buffer ($0302, its length at $0301, $FF at the end) when the XP changed since they were last written, or every 32nd
             frame, and on the first odd frame after play was paused (a level, a cave or a screen loaded: the
             frame counter moved more than one since the last call); carry comes back as the frame's low bit, as
             the LSR left it. An even frame costs 15 cycles more than vanilla, an odd one ~30 (a frame has ~29,780).
  the icon   "XP" in one tile: the common background patterns' $60 (blank; the markers use $31-$5F)."""
from . import rom as R, space
from .asm import Asm

XP = 0x0677                             # the XP (saved with the file)
TMP, SHOWN, LAST = 0x0174, 0x0175, 0x0176   # RAM (the stack page's unused bottom; gambit.oldman has $0160-$0170)
PER_HEART = 50
HEART_CONTAINER = 0x1A
TAKE_ITEM = 0x7370
KILL_HOOK = 0xFCBD                      # bank 7
KILL_BYTES = bytes.fromhex("bd4f03c911f003ee4f03")
SHOW_HOOK = 0xA54B                      # bank 1 (copied to RAM; World_ChangeRupees)
SHOW_BYTES = bytes.fromhex("a5154a")
HEARTS = 0x066F                         # HeartValues: containers - 1 in the high nibble
ICON_TILE = 0x60
HUD_COLUMN = bytes.fromhex("206b84f724f961ff")   # the template's record: PPU $206B, 4 tiles down (PRG0 / PRG1 differ)
COMMON_BG = 0x878F                      # (file) CommonBackgroundPatterns tile 0
TABLE_SIZE = 0x4B
BOSS = 0x80
VALUES = {                              # Legend of Link's (seeded, 2026-12-01)
    0x07: 5, 0x08: 5, 0x09: 5, 0x0A: 5,         # octoroks
    0x0D: 5, 0x0E: 5,                           # tektites
    0x14: 4, 0x15: 4, 0x1B: 4, 0x1C: 4, 0x1D: 4,  # gels, keese
    0x13: 6,                                    # zol
    0x28: 5,                                    # rope
    0x10: 6, 0x03: 6, 0x04: 6,                  # red leever, moblins
    0x0F: 7, 0x1A: 7, 0x11: 7,                  # blue leever, peahat, zora
    0x01: 9, 0x02: 8,                           # lynels
    0x2A: 6,                                    # stalfos
    0x06: 6, 0x05: 7,                           # goriyas
    0x27: 5,                                    # wallmaster
    0x0B: 7, 0x0C: 11,                          # darknuts
    0x30: 7, 0x17: 8, 0x16: 7,                  # gibdo, like like, pols voice
    0x24: 7, 0x23: 15,                          # wizzrobes
    0x3A: 10, 0x3B: 12,                         # lanmolas
    0x12: 8,                                    # vire
    0x41: 7,                                    # moldorm
    0x31: BOSS | 8, 0x32: BOSS | 15,            # dodongos (triple: each)
    0x3D: BOSS | 15,                            # aquamentus
    0x18: BOSS | 10,                            # digdogger's babies
    0x34: BOSS | 15, 0x33: BOSS | 20,           # gohmas
    0x42: BOSS | 5, 0x43: BOSS | 10, 0x44: BOSS | 15, 0x45: BOSS | 20,   # gleeoks
    0x3C: BOSS | 20,                            # manhandla
    0x47: BOSS | 30, 0x48: BOSS | 30,           # patra
}
ICON = ("........",
        "3.3.333.",
        "3.3.3.3.",
        ".3..333.",
        "3.3.3...",
        "3.3.3...",
        "........",
        "........")


def kill_code(org: int) -> Asm:
    a = Asm(org)
    a.b(0x98, 0x48)                                             # TYA / PHA
    a.abs(0xBD, 0x034F).b(0xC9, TABLE_SIZE).br(0x90, "known").abs(0x4C, "orig")
    a.label("known").b(0xA8)                                    # TAY
    a.abs(0xAD, HEARTS).b(0xC9, 0xF0).br(0x90, "val").abs(0x4C, "orig")   # sixteen containers: no XP
    a.label("val").abs(0xB9, "table").br(0xF0, "orig")          # LDA table,Y: nothing
    a.br(0x10, "calc")                                          # not a boss
    a.b(0x29, 0x7F).br(0x10, "add")                             # a boss: flat
    a.label("calc").abs(0x8D, TMP).abs(0xAD, HEARTS).b(0x4A, 0x4A, 0x4A, 0x4A)   # n = containers - 1
    a.b(0x49, 0xFF, 0x18).abs(0x6D, TMP)                        # value + ~n = value - containers
    a.br(0x90, "orig").br(0xF0, "orig")                         # 0 or less: nothing
    a.label("add").b(0x18).abs(0x6D, XP).abs(0x8D, XP)
    a.label("again").abs(0xAD, XP).b(0xC9, PER_HEART).br(0x90, "orig")
    a.b(0xE9, PER_HEART).abs(0x8D, XP)                          # (carry set) XP -= 50
    a.b(0x8A, 0x48, 0xA9, HEART_CONTAINER).abs(0x20, TAKE_ITEM).b(0x68, 0xAA)   # a heart container
    a.abs(0xAD, HEARTS).b(0xC9, 0xF0).br(0x90, "again")         # (a boss's 30 can be more than one)
    a.b(0xA9, 0x00).abs(0x8D, XP)                               # sixteen: XP stays 0
    a.label("orig").b(0x68, 0xA8)                               # PLA / TAY
    a.abs(0xBD, 0x034F).b(0xC9, 0x11).br(0xF0, "ret").abs(0xEE, 0x034F)   # the vanilla step
    a.label("ret").b(0x60)
    a.label("table").b(*[VALUES.get(t, 0) for t in range(TABLE_SIZE)])
    return a


def show_code(org: int) -> Asm:
    a = Asm(org)
    # a frame skipped since the last call (a level, cave or screen loaded: the status bar drawn again): draw at once
    a.b(0xA5, 0x15, 0x38).abs(0xED, LAST).b(0xC9, 0x02).br(0x90, "same").b(0xA9, 0xFF).abs(0x8D, SHOWN)
    a.label("same").b(0xA5, 0x15).abs(0x8D, LAST)
    a.b(0xA5, 0x15, 0x4A).br(0x90, "ret")                       # even frame: carry clear, as vanilla
    a.abs(0xAD, XP).abs(0xCD, SHOWN).br(0xD0, "draw")
    a.b(0xA5, 0x15, 0x29, 0x3E).br(0xD0, "odd")                 # every 32nd odd frame anyway
    a.label("draw").abs(0xAD, XP).abs(0x8D, SHOWN)
    # added to the end of the game's tile buffer ($0302 + its length at $0301; $FF ends it), as the game adds
    # (X used, as before; Y kept: the caller's)
    a.abs(0xAE, 0x0301)
    for k, v in enumerate((0x20, 0x8B, 0x04, ICON_TILE, 0x24)):                # PPU $208B, 4 tiles: XP, a space
        a.b(0xA9, v).abs(0x9D, 0x0302 + k)
    a.b(0xA9, 0x00).abs(0x8D, TMP).abs(0xAD, XP)
    a.label("tens").b(0xC9, 0x0A).br(0x90, "ones").b(0xE9, 0x0A).abs(0xEE, TMP).br(0xD0, "tens")
    a.label("ones").abs(0x9D, 0x0308).abs(0xAD, TMP).abs(0x9D, 0x0307)       # the digits
    a.b(0x8A, 0x18, 0x69, 0x07, 0xAA, 0xA9, 0xFF).abs(0x9D, 0x0302).abs(0x8E, 0x0301)   # the end, the length
    a.label("odd").b(0x38)                                      # odd frame: carry set, as vanilla
    a.label("ret").b(0x60)
    return a


def _icon() -> bytes:
    lo, hi = bytearray(8), bytearray(8)
    for y, row in enumerate(ICON):
        for x, px in enumerate(row):
            c = 0 if px == "." else int(px)
            lo[y] |= (c & 1) << (7 - x)
            hi[y] |= (c >> 1) << (7 - x)
    return bytes(lo + hi)


def apply(rom: bytearray) -> None:
    def put(region, make):
        a = make(space.next_free(rom, region))
        assert space.alloc(rom, region, a.bytes()) == a.org
        return a.org
    kill = put("bank4", kill_code)
    show = put("bank5", show_code)
    R.expect(rom, R.off(7, KILL_HOOK), KILL_BYTES, "the death routine's kill count")
    rom[R.off(7, KILL_HOOK):R.off(7, KILL_HOOK) + 10] = bytes([0x20, kill & 0xFF, kill >> 8]) + b"\xEA" * 7
    R.expect(rom, R.off(1, SHOW_HOOK), SHOW_BYTES, "World_ChangeRupees' frame check")
    rom[R.off(1, SHOW_HOOK):R.off(1, SHOW_HOOK) + 3] = bytes([0x20, show & 0xFF, show >> 8])
    # the status bar's template (bank 6: column 11 drawn down: the rupee, a blank, the key, the bomb icons): the icon
    # in the blank, so it comes back with the others when a level, cave or screen is drawn
    at = rom.find(HUD_COLUMN)
    assert at > 0 and rom.find(HUD_COLUMN, at + 1) < 0, "the status bar's icon column"
    rom[at + 4] = ICON_TILE
    t = COMMON_BG + 16 * ICON_TILE
    assert not any(rom[t:t + 16]), "the XP icon's tile is not blank"
    rom[t:t + 16] = _icon()
