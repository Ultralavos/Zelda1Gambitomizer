"""Player options (owner 2026-12-02): choices that don't change the seed's game, only how it plays for this player.

  fast text      (always) a person's words print 2 frames a letter, not 6 (bank 1 $881E: ZORA's speed-up text)
  reduce flash   the bomb's grey flash, the Triforce of Power's flash, the ending's flashing colors and a level's
                 end flash off (ZORA's reduce flashing, the vanilla game's own places as Legend of Link has them)
  up + A         the item screen's Up + A (Continue / Save / Retry) on controller 1, not 2 (bank 5 $80DA reads
                 $FA, controller 1's held buttons, for $FB)
  select swap    Select moves the B item to the next one Link can use (the item screen's own cursor routine,
                 bank 5 $B7C8, silently), instead of pausing (bank 7 $EC3C: the pause toggle becomes the call)
  tunic          (owner 2026-12-04, as Legend of Link's) "tunic=AA,BB,CC": Link's tunic with no ring, the blue ring
                 and the red ring (NES colors; both copies of the game's table, gambit.rom.TUNIC_COPIES); the page
                 sends the ROM's own for any left at "From your ROM"."""
from . import rom as R, space
from .asm import Asm

TEXT_DELAY = (0x482D, 0x06, 0x02)                     # (file) LDA #$06 / STA $29: the letter delay
FLASH = ((0x06A5B, "85fe", "eaea"), (0x061A3, "8414", "eaea"), (0x0AA2F, "0f12162a", "0f0f0f0f"),
         (0x16895, "8414", "eaea"))
CTRL1 = (0x140EA, "a5fb", "a5fa")
PAUSE = 0xEC3C                                         # bank 7: LDA $E0 / EOR #1 / STA $E0 / BNE / LDA #$0F / STA $4015
PAUSE_BYTES = bytes.fromhex("a5e0490185e0d005a90f8d1540")
CURSOR, SWITCH, AFTER = 0xB7C8, 0xFFAC, 0xEC49
OPTIONS = ("noflash", "ctrl1", "selectswap")


def _swap(rom, at, old, new):
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    R.expect(rom, at, old, hex(at))
    rom[at:at + len(new)] = new


def fast_text(rom: bytearray) -> None:
    at, old, new = TEXT_DELAY
    assert rom[at] == old and rom[at - 1] == 0xA9
    rom[at] = new


def apply(rom: bytearray, options=()) -> None:
    options = set(options)
    for o in [o for o in options if o.startswith("tunic=")]:
        options.discard(o)
        colors = [int(c, 16) for c in o[6:].split(",")]
        assert len(colors) == 3 and all(0 <= c < 0x40 for c in colors), o
        for at in R.TUNIC_COPIES:
            rom[at:at + 3] = bytes(colors)
    assert options <= set(OPTIONS), options - set(OPTIONS)
    if "noflash" in options:
        for at, old, new in FLASH:
            _swap(rom, at, old, new)
    if "ctrl1" in options:
        _swap(rom, *CTRL1)
    if "selectswap" in options:
        a = Asm(space.next_free(rom, "bank5b"))
        a.b(0xA5, 0xEF, 0x48)                                               # (the menu's last direction: kept)
        a.abs(0xAC, 0x0656).b(0xC0, 0x0F).br(0xD0, "y").b(0xA0, 0x07)      # the letter's slot: the potion's
        a.label("y").b(0xA9, 0x01).abs(0x20, CURSOR).b(0x68, 0x85, 0xEF, 0x60)
        sel = space.alloc(rom, "bank5b", a.bytes())
        R.expect(rom, R.off(7, PAUSE), PAUSE_BYTES, "the pause toggle")
        new = bytes([0xA9, 0x05, 0x20, SWITCH & 0xFF, SWITCH >> 8, 0x20, sel & 0xFF, sel >> 8,
                     0x4C, AFTER & 0xFF, AFTER >> 8])
        rom[R.off(7, PAUSE):R.off(7, PAUSE) + len(PAUSE_BYTES)] = new + b"\xEA" * (len(PAUSE_BYTES) - len(new))
