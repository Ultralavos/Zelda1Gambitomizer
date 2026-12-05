"""The two ROMs the build takes (The Legend of Zelda, USA: PRG0 and PRG1, with their iNES headers), file offsets,
and IPS patches. Every table and routine the build touches is checked against the ROM before it is changed
(`expect`), so a wrong or already-changed ROM stops the build instead of producing a broken game."""
import hashlib

HEADER = 0x10
GAME_HEADER = bytes.fromhex("4e45531a080012000000000000000000")    # (iNES: 8 PRG banks, MMC1, battery)
BANK_SIZE = 0x4000
SHA1 = {"dab79c84934f9aa5db4e7dad390e5d0c12443fa2": "PRG0",
        "3701381a82fc7d52b2dd3e8892047b30a114ab43": "PRG1"}
DATA_SHA1 = {"a12d74c73a0481599a5d832361d168f4737bbcf6": "PRG0",     # (the ROM data, its header left out: web/app.js'
             "be2f5dc8c5ba8ec1a344a71f9fb204750af24fe7": "PRG1"}     # KNOWN; a header's other bytes don't matter)


# (owner 2026-12-04, as Legend of Link's lol_seedcode) Custom graphics: a ROM whose only changes are in the sprite
# pattern blocks (Link and the items, the enemies, the bosses), the background pattern blocks (the common one, the
# dungeons' and the overworld's; the title screen's two) and Link's colors (the tunic colors' two copies, his colors
# 2 and 3 in the palettes) is taken too (file offsets, header included). web/app.js checks the same.
SPRITE_BLOCKS = tuple((16 + o, n) for o, n in ((32895, 1792), (53595, 1824), (55419, 544), (55963, 544), (56507, 256),
                                               (56763, 544), (57307, 1024), (58331, 1024), (59355, 1024)))
BG_BLOCKS = ((16 + 0x877F, 0x700), (16 + 0xC11B, 0x820), (16 + 0xC93B, 0x820), (16 + 0x4DB4, 0x900),
             (16 + 0x56B4, 0x810))           # (the title's last tile: $FF, bank 1's free run where gambit.space's bank1b starts)
TUNIC_COPIES = (41623, 27557)           # the three tunic colors (no ring, blue ring, red ring), twice
LINK_COLOR_BYTES = tuple((o, 3) for o in TUNIC_COPIES) + tuple(     # (owner 2026-12-05: the palettes' tunic too)
    (o - 1, 3) for o in (103205, 103457, 103709, 103961, 104213, 104465, 104717, 104969, 105221, 105473, 38260,
                     105725, 105729, 105733))
# (owner 2026-12-05, as ZORA's graphics_free) the look-only data a graphics hack may change too: CommonMiscPatterns,
# the dungeon door faces (four directions of five faces of 12 tile numbers) and Zelda's thank-you; the build writes none
LOOK_BYTES = ((16 + 36479, 224), (16 + 0x15FEE, 240), (16 + 0xA959, 38))
MASKED_SHA1 = {"02fd3de86a0d37981ef535b05d01a27dd50ed575": "PRG0",    # (the ROM data with those bytes zeroed,
               "f008141f40563355bd33963222d93b35560e0cab": "PRG1"}    # header left out; web/app.js MASKED)
# the tiles blank in the clean ROMs in the sprite blocks and the common background (the build puts its pictures
# there; a custom ROM's are blanked first: the game never draws them): (block's file offset, ((tile, count), ...))
BLANK_TILES = {v: ((32911, ((28, 2), (63, 1))), (53611, ((46, 1), (48, 1))), (55435, ((0, 2),)), (57323, ((8, 1),)),
                   (59371, ((42, 1), (44, 1))), (34703, ((36, 1),) + common))
               for v, common in (("PRG0", ((48, 49),)), ("PRG1", ((49, 48),)))}


def _masked(rom: bytes) -> bytes:
    m = bytearray(rom)
    for o, n in SPRITE_BLOCKS + BG_BLOCKS + LINK_COLOR_BYTES + LOOK_BYTES:
        m[o:o + n] = bytes(n)
    return bytes(m[HEADER:])


# (owner 2026-12-05) the palettes' Link colors as both clean ROMs have them: ZORA (gambit.mix, gambit.bossgroups) reads
# the game from a ROM its own check takes, which a ROM with Link recolored in the palettes isn't
VANILLA_LINK_PALETTES = {103204: bytes.fromhex("292717"), 103456: bytes.fromhex("292717"), 103708: bytes.fromhex("292717"), 103960: bytes.fromhex("293717"), 104212: bytes.fromhex("292717"), 104464: bytes.fromhex("292717"), 104716: bytes.fromhex("292717"), 104968: bytes.fromhex("292717"), 105220: bytes.fromhex("292717"), 105472: bytes.fromhex("292717"), 38259: bytes.fromhex("293717"), 105724: bytes.fromhex("292707"), 105728: bytes.fromhex("222707"), 105732: bytes.fromhex("262707")}


def for_zora(rom: bytes) -> bytes:
    """The ROM ZORA is told is the player's: the game's header, the palettes' Link colors the clean ROM's (look only)."""
    m = bytearray(GAME_HEADER + bytes(rom[HEADER:]))
    for o, b in VANILLA_LINK_PALETTES.items():
        m[o:o + len(b)] = b
    return bytes(m)


def version(rom: bytes) -> str:
    """'PRG0' or 'PRG1' for a clean ROM (or one with custom graphics / Link's colors only); raises otherwise."""
    if len(rom) != HEADER + 8 * BANK_SIZE:
        v = None
    else:
        v = DATA_SHA1.get(hashlib.sha1(bytes(rom[HEADER:])).hexdigest()) or \
            MASKED_SHA1.get(hashlib.sha1(_masked(rom)).hexdigest())
    if v is None:
        raise ValueError("not a clean Legend of Zelda (USA) PRG0 or PRG1 ROM with its header (custom graphics, door "
                         "faces, Link's colors and the thank-you are fine)")
    return v


def custom(rom: bytes) -> bool:
    return DATA_SHA1.get(hashlib.sha1(bytes(rom[HEADER:])).hexdigest()) is None


def blank_unused(rom: bytes) -> bytes:
    """(a custom ROM) the tiles blank in the clean ROM blank again."""
    out = bytearray(rom)
    for o, runs in BLANK_TILES[version(rom)]:
        for t, c in runs:
            out[o + t * 16:o + (t + c) * 16] = bytes(c * 16)
    return bytes(out)


def off(bank: int, cpu: int) -> int:
    """The file offset of a CPU address in a bank (bank 7 is the fixed bank at $C000)."""
    base = 0xC000 if bank == 7 else 0x8000
    assert base <= cpu < base + BANK_SIZE, (bank, hex(cpu))
    return HEADER + bank * BANK_SIZE + cpu - base


BANKS = 16                              # (owner 2026-12-03) the built game: 256 KB of PRG (MMC1, as SNROM's largest)
NEW_BANKS = range(8, 15)                # banks 8-14: new code and data, empty but for the reset stub
STUB = 0xBF50                           # every switchable bank's reset stub and bank switch ($BF50-$BFFF), as banks 0-6


def expand(rom: bytes) -> bytearray:
    """The 128 KB ROM grown to 256 KB for the build: banks 0-7 where they were (so every offset stays: off(7, x) is
    the fixed bank's), banks 8-14 new (all $FF but the stub), bank 15 the fixed bank again (finish() copies the
    built bank 7 there: the game's fixed bank is the last). The header says 16 banks."""
    assert len(rom) == HEADER + 8 * BANK_SIZE, len(rom)
    out = bytearray(rom) + bytearray(b"\xFF" * (8 * BANK_SIZE))
    out[4] = BANKS
    stub = rom[off(0, STUB):off(0, 0xBFFF) + 1]
    for b in NEW_BANKS:
        out[off(b, STUB):off(b, STUB) + len(stub)] = stub
    return out


def finish(out: bytearray) -> bytearray:
    """Bank 15 (the fixed bank the game runs) := the built bank 7 (kept at 7 as well: a copy nothing maps)."""
    if len(out) == HEADER + BANKS * BANK_SIZE:
        out[HEADER + 15 * BANK_SIZE:HEADER + 16 * BANK_SIZE] = out[HEADER + 7 * BANK_SIZE:HEADER + 8 * BANK_SIZE]
    return out


def expect(rom: bytes, at: int, want: bytes, what: str) -> None:
    got = bytes(rom[at:at + len(want)])
    if got != bytes(want):
        raise ValueError(f"{what}: expected {bytes(want).hex()} at {at:#x}, found {got.hex()}")


def make_ips(src: bytes, dst: bytes) -> bytes:
    """The patch from src to dst (dst may be longer: its rest is written past src's end, every byte, runs of a
    byte as IPS's RLE records)."""
    n0, n = len(src), len(dst)
    assert n0 <= n
    out = bytearray(b"PATCH")
    i = 0
    while i < n0:
        if src[i] == dst[i]:
            i += 1
            continue
        if i == 0x454F46:               # ("EOF" as an offset ends a patch: start one byte earlier)
            i -= 1
        j = i
        while j < n0 and j - i < 0xFFFF and (src[j] != dst[j] or (j + 1 < n0 and src[j + 1] != dst[j + 1])):
            j += 1
        out += i.to_bytes(3, "big") + (j - i).to_bytes(2, "big") + dst[i:j]
        i = j
    i = n0
    while i < n:                        # (the grown part)
        j = i
        while j < n and dst[j] == dst[i] and j - i < 0xFFFF:
            j += 1
        if j - i >= 16:
            out += i.to_bytes(3, "big") + b"\0\0" + (j - i).to_bytes(2, "big") + dst[i:i + 1]
        else:
            j = i
            while j < n and j - i < 0xFFFF and not (j + 16 <= n and len(set(dst[j:j + 16])) == 1):
                j += 1
            j = max(j, i + 1)
            out += i.to_bytes(3, "big") + (j - i).to_bytes(2, "big") + dst[i:j]
        i = j
    return bytes(out + b"EOF")


def apply_ips(src: bytes, ips: bytes) -> bytes:
    assert ips[:5] == b"PATCH"
    out = bytearray(src)
    p = 5
    while ips[p:p + 3] != b"EOF":
        at = int.from_bytes(ips[p:p + 3], "big")
        n = int.from_bytes(ips[p + 3:p + 5], "big")
        p += 5
        if n == 0:
            n = int.from_bytes(ips[p:p + 2], "big")
            out[at:at + n] = bytes([ips[p + 2]]) * n
            p += 3
        else:
            out[at:at + n] = ips[p:p + n]
            p += n
    return bytes(out)
