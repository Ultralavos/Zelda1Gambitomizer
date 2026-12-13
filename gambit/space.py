"""The build's one map of the room it uses in the ROM. Every region is free ($FF) in both PRG0 and PRG1 (checked
when it is first used); a region belongs to one purpose, and nothing is placed anywhere else.

  bank 5 $B8A0-$BE7F (1504 bytes)   the overworld's own columns (gambit.columns) and the markers
  bank 5 $BE80-$BF4F (208 bytes)    bank 5's routines ("bank5": gambit.leveling's status bar)
  bank 5 $AC2A-$AF8F (870 bytes)    more of bank 5's ("bank5b": gambit.deck; free in both ROMs, as Legend of Link
                                    found in play)
  bank 5 $AF90-$AFE8 (89 bytes)     the Bomb Emblem's stubs ("bombstubs": gambit.relics; the same in bank 2, as
                                    the rod's: the weapons' update runs with bank 5 in, or bank 2 with the whirlwind)
  bank 5 $AFE9-$AFFF (23 bytes)     the Divining Rod's stubs ("rodstubs": gambit.relics; the same in bank 2, the
                                    whirlwind's: its $AF90-$BF2F is free)
  bank 5 $9BD8-$9C07 (48 bytes)     layouts 124-126 (heap 0's old place, once it has moved: gambit.columns)
  bank 1 $B760-$BF4F (2032 bytes)  bank 1's routines ("bank1")
  bank 4 $B480-$BEFF (2688 bytes)  bank 4's routines ("bank4"; $BF00-$BF28: ZORA's overworld Wizzrobe code, gambit.mix)
  bank 4 $B46F-$B47F (17 bytes)     $FF after an RTS before "bank4", free in both ROMs ("bank4f": gambit.enemies2)
  bank 4 $AFBA-$AFF4 (59 bytes)     $FF after an RTS, free in both ROMs and never ZORA's ("bank4e": gambit.enemies2;
                                    owner 2026-12-06: Enemy Mix puts ZORA's Ganon move code at $AFF5-$AFFF;
                                    owner 2026-12-05, the Darkernut Patra)
  bank 4 $A895-$A8BF, $9B01-$9B1F, $9087-$909F  more of bank 4's ("bank4b"-"bank4d": gambit.enemies2; free in both
                                    ROMs and never ZORA's, checked 2026-12-04 over 36 Enemy Mix builds)
  banks 0-6 $BF2F-$BF4F (33 bytes)  the switchable banks' common room (gambit.enemies2's harm stub, in each: WRAM
                                    code runs with any of them in); banks 1, 3 and 5's regions end before it
  bank 7 $FFC0-$FFEA (43 bytes)     small routines that must be in the fixed bank ("fixed")
  bank 7 $FF43-$FF4F (13 bytes)     not used yet
  bank 1 $9EC4-$9FFF (316 bytes)    bank 1's free run, as Legend of Link found it ("bank1b")
  bank 1 $8CAE-$8CFF (82 bytes)     after InitUnderworldPerson's table's RTS ("bank1c": words)
  bank 1 $A423-$A4FF (221 bytes)    $FF fill before $A500's code ("bank1d": gambit.secret's cave code)
  bank 1 $BFC0-$BFCF (16 bytes)     after the bank's reset stub ("bank1e")
  bank 3 $AC00-$BF4F (4944 bytes)   after the boss pattern blocks ("bank3": gambit.shrines' boss-set getter)
  banks 4, 5 $BFC0-$BFCD            gambit.deck's Armos way into bank 5 (same address in both); $BFD0-$BFF8 in
                                    every switchable bank: gambit.relics' gate
  bank 5 $935C-$93FF (164 bytes)    $FF fill (PRG0 from $9352) ("bank5d": more of bank 5's)
  bank 5 $859D-$85FF (99 bytes)     $FF fill after an RTS ("bank5e": more of bank 5's)
  bank 2 $B000-$B0FF (256 bytes)    $FF fill ("bank2": gambit.title's file code; bank 2's $AF90-$AFFF mirrors bank 5's stubs)
  bank 2 $B100-$BF2E (3631 bytes)   $FF fill ("bank2b": gambit.slots' menus, the stats card)
  bank 0 $8000-$8D5F (3424 bytes)   $FF fill before the audio code ("bank0": gambit.stats' clock)
  bank 1 $8077-$80A0, $8152-$8178   quotes $01's and $07's old words ("q01", "q07": gambit.letter frees them;
                                    not free in a clean ROM)"""
from . import rom as R

REGIONS = {"q0a": (1, 0x81AE, 0x8241), "columns": (5, 0xB8A0, 0xBE80), "bank5": (5, 0xBE80, 0xBF2F), "bank5b": (5, 0xAC2A, 0xAF90), "rodstubs": (5, 0xAFE9, 0xB000), "bombstubs": (5, 0xAF90, 0xAFE9), "bank1": (1, 0xB760, 0xBF2F), "bank4": (4, 0xB480, 0xBF00), "fixed": (7, 0xFFC0, 0xFFEB),
           "bank4b": (4, 0xA895, 0xA8C0), "bank4c": (4, 0x9B01, 0x9B20), "bank4d": (4, 0x9087, 0x90A0), "bank4e": (4, 0xAFBA, 0xAFF5), "bank4f": (4, 0xB46F, 0xB480),
           "bank1b": (1, 0x9EC4, 0xA000), "bank1c": (1, 0x8CAE, 0x8D00),
           "bank1d": (1, 0xA423, 0xA500), "bank1e": (1, 0xBFC0, 0xBFD0),
           "q01": (1, 0x8077, 0x80A1), "q07": (1, 0x8152, 0x8179), "bank3": (3, 0xAC00, 0xBF2F),
           "bank5d": (5, 0x935C, 0x9400),
           "bank5e": (5, 0x859D, 0x8600),
           "bank2": (2, 0xB000, 0xB100),        # (owner 2026-12-07: gambit.title's file code)
           "bank2b": (2, 0xB100, 0xBF2F),       # (owner 2026-12-10: gambit.slots, the stats card)
           "bank0": (0, 0x8000, 0x8D60),        # (owner 2026-12-10: gambit.stats' clock, from the NMI with bank 0 in)
           **{f"bank{b}": (b, 0x8000, 0xBF50) for b in range(8, 15)},     # (the 256 KB build's new banks, gambit.rom)
           "bank8": (8, 0x8000, 0xBF42), "bank9": (9, 0x8000, 0xBF42),
           "bank5h": (5, 0x8000, 0x8000)}      # (gambit.columns.free_old: the moved heaps' old places, per build)   # ($BF42-$BF4F: gambit.relics' TO9 in both)
_next = {}


def reset(rom) -> None:
    """A new ROM to fill: forget what was allocated in one before at the same address (id)."""
    for k in [k for k in _next if k[0] == id(rom)]:
        del _next[k]


def close(rom, region: str) -> None:
    """The region holds nothing more (its room is in use)."""
    _next[(id(rom), region)] = REGIONS[region][2]


def best_fit(rom: bytearray, regions, blobs: dict, spare=()) -> dict:
    """Each blob (name: bytes) into the smallest room of the regions that holds it, largest first: {name: address}.
    spare: regions used only when no other holds it (bank 4's main run, which later code needs whole)."""
    out = {}
    for name, data in sorted(blobs.items(), key=lambda kv: -len(kv[1])):
        fit = [r for r in regions if next_free(rom, r) + len(data) <= REGIONS[r][2]]
        fit = [r for r in fit if r not in spare] or fit
        assert fit, f"no room for {name} ({len(data)} bytes)"
        r = min(fit, key=lambda r: REGIONS[r][2] - next_free(rom, r))
        out[name] = alloc(rom, r, data)
    return out


def next_free(rom, region: str) -> int:
    """Where the region's next alloc will go."""
    return _next.get((id(rom), region), REGIONS[region][1])


def alloc(rom: bytearray, region: str, data: bytes) -> int:
    """Put data in the region's next free bytes; its CPU address."""
    bank, lo, hi = REGIONS[region]
    key = (id(rom), region)
    at = _next.get(key, lo)
    assert at + len(data) <= hi, f"{region}: full"
    R.expect(rom, R.off(bank, at), b"\xFF" * len(data), f"{region}: free room")
    rom[R.off(bank, at):R.off(bank, at) + len(data)] = data
    _next[key] = at + len(data)
    return at
