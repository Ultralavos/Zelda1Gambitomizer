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


def expect(rom: bytes, at: int, want: bytes, what: str) -> None:
    got = bytes(rom[at:at + len(want)])
    if got != bytes(want):
        raise ValueError(f"{what}: expected {bytes(want).hex()} at {at:#x}, found {got.hex()}")


def make_ips(src: bytes, dst: bytes) -> bytes:
    assert len(src) == len(dst)
    out = bytearray(b"PATCH")
    i, n = 0, len(dst)
    while i < n:
        if src[i] == dst[i]:
            i += 1
            continue
        if i == 0x454F46:               # ("EOF" as an offset ends a patch: start one byte earlier)
            i -= 1
        j = i
        while j < n and j - i < 0xFFFF and (src[j] != dst[j] or (j + 1 < n and src[j + 1] != dst[j + 1])):
            j += 1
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
