"""The two ROMs the build takes (The Legend of Zelda, USA: PRG0 and PRG1, with their iNES headers), file offsets,
and IPS patches. Every table and routine the build touches is checked against the ROM before it is changed
(`expect`), so a wrong or already-changed ROM stops the build instead of producing a broken game."""
import hashlib

HEADER = 0x10
BANK_SIZE = 0x4000
SHA1 = {"dab79c84934f9aa5db4e7dad390e5d0c12443fa2": "PRG0",
        "3701381a82fc7d52b2dd3e8892047b30a114ab43": "PRG1"}


def version(rom: bytes) -> str:
    """'PRG0' or 'PRG1' for a clean ROM; raises otherwise."""
    v = SHA1.get(hashlib.sha1(bytes(rom)).hexdigest())
    if v is None:
        raise ValueError("not a clean Legend of Zelda (USA) PRG0 or PRG1 ROM with its header")
    return v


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
