"""(Owner 2026-12-08) Race ROM: the levels' and the overworld's data scrambled in the file with the seed's key, so map
viewers and hex editors can't read where anything is; the game unscrambles it as it loads it.

Everything a level or the overworld is made of reaches WRAM through one routine, bank 6 $80D7 (LDY #0; LDA ($00),Y;
STA ($02),Y; ... a byte at a time, $00/$01 the source): the level blocks ($687E, $300 bytes: tables $8000 and
$802A, the quests' ten each), the level information ($6B7E, $100: table $8014) and the common data ($67F0, $8E: $8028),
and the shrines' grid (gambit.shrines' load wrapper calls it too). Its LDA / STA become JSR LOAD: the byte EOR the
seed's table at the source's low byte, EOR its high byte. The build scrambles those sources the same way, last."""
import random

from . import rom as R

COPY, COPY_BYTES = 0x80D9, bytes.fromhex("b1009102")     # bank 6: LDA ($00),Y / STA ($02),Y
TABLES = ((0x8000, 10, 0x300), (0x802A, 10, 0x300), (0x8014, 10, 0x100), (0x8028, 1, 0x8E))   # (pointers, size)
ORG = 0xBE00                                             # bank 6's free run's end ($ACC9-$BF2E): the key and LOAD


def key(seed) -> bytes:
    return bytes(random.Random(f"gambitomizer {seed} race key").randrange(256) for _ in range(256))


def apply(rom: bytearray, seed, extra=(), keep=()) -> None:
    """extra: more (CPU address, size) sources in bank 6 (the shrines' grid); keep: (CPU address, size) never
    scrambled (the shrines' code and records, in a slot no level reads: the second quest's table may still name it)."""
    b6 = lambda a: R.off(6, a)
    R.expect(rom, b6(COPY), COPY_BYTES, "bank 6's copy loop")
    k = key(seed)
    load = bytes([0xB1, 0x00, 0xA4, 0x00, 0x59, ORG & 0xFF, ORG >> 8, 0x45, 0x01, 0xA0, 0x00, 0x91, 0x02, 0x60])
    at = ORG + 256
    R.expect(rom, b6(ORG), b"\xFF" * (256 + len(load)), "bank 6's room for the race key")
    rom[b6(ORG):b6(ORG) + 256] = k
    rom[b6(at):b6(at) + len(load)] = load
    rom[b6(COPY):b6(COPY) + 4] = bytes([0x20, at & 0xFF, at >> 8, 0xEA])
    spans = set(extra)
    for t, n, size in TABLES:
        for i in range(n):
            p = rom[b6(t) + 2 * i] | rom[b6(t) + 2 * i + 1] << 8
            if 0x8000 <= p and p + size <= 0xC000 and not any(q <= p < q + n for q, n in keep):
                spans.add((p, size))
    done = set()
    for p, size in sorted(spans):
        for a in range(p, p + size):
            if a in done:
                continue
            assert not (ORG <= a < at + len(load)), hex(a)
            done.add(a)
            rom[b6(a)] ^= k[a & 0xFF] ^ (a >> 8)
