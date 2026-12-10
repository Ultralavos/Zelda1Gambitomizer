"""The stats card (owner 2026-12-10, the big update): each file's record of its run, shown after the credits.

The cards: the third save file's room (gambit.slots.FILE3_ROOM, save RAM $6392-$6511): file 1's at CARD, file 2's
CARD_SIZE on. A card (offsets):
  0 MAGIC   $A5 while the card is the file's (set as the file is registered, cleared as it is erased: a file
            from before the update has none, and shows no card)
  1 FLAGS   bit 7: the run is done (Link touched Zelda: the clock stops)
  2 SUB     the frame of the second (0-59; the tenth second of ten 0-60: 601 frames per 10 seconds, as NTSC's
            60.0988 frames a second)
  3 PHASE   the second of the ten (0-9)
  4-6       seconds, minutes, hours (the hours stop at 255)

The clock (owner 2026-12-10: "as close to a live split timer as possible"): every frame (the NMI, in place of its
JSR DriveAudio with bank 0 in: TICK, which jumps on to it) while the game runs a file: modes 2-$0D and $10-$12
(loading, play, the item screen and pause, the continue menu, deaths, the cellars). Not in the title, the file
menus ($00, $01, $0E, $0F) or with the game off. Mode $13 (Link has touched Zelda) sets FLAGS' done bit: the clock
stops there for good. It starts as the new file's first play begins (its card is set up empty at registration)."""
from . import rom as R, space
from .asm import Asm
from .slots import FILE3_ROOM

CARD, CARD_SIZE = FILE3_ROOM[0], 0xC0
MAGIC_V = 0xA5
MAGIC, FLAGS, SUB, PHASE, SECS, MINS, HOURS = range(7)
DONE = 0x80
NMI_AUDIO = (0xE561, bytes.fromhex("202598"))   # bank 7: IsrNmi's JSR DriveAudio ($9825, bank 0)
DRIVE_AUDIO = 0x9825
REG_ARM = (0x9F6E, bytes.fromhex("68aaa9018d2604"))   # bank 2: register's END, a new file's B (PLA / TAX / LDA #1 /
                                                      # STA $0426: FileBReadyToSave)
DEL = (0xA007, bytes.fromhex("a007a924"))             # bank 2: elimination, the name cleared (LDY #7 / LDA #$24)
assert CARD + 2 * CARD_SIZE <= FILE3_ROOM[1]


def _tick(org) -> Asm:
    a = Asm(org)
    a.label("tick").b(0xA5, 0x12, 0xC9, 0x02).br(0x90, "out").b(0xC9, 0x0E).br(0x90, "run")
    a.b(0xC9, 0x10).br(0x90, "out").b(0xC9, 0x13).br(0x90, "run").br(0xD0, "out")
    # mode $13: the run is done
    a.b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "dn").b(0xA2, CARD_SIZE)
    a.label("dn").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "out")
    a.abs(0xBD, CARD + FLAGS).b(0x09, DONE).abs(0x9D, CARD + FLAGS)
    a.label("out").abs(0x4C, DRIVE_AUDIO)
    a.label("run").b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "rn").b(0xA2, CARD_SIZE)
    a.label("rn").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "out")
    a.abs(0xBD, CARD + FLAGS).br(0x30, "o2")
    a.abs(0xFE, CARD + SUB).b(0xA0, 60).abs(0xBD, CARD + PHASE).b(0xC9, 9).br(0xD0, "lim").b(0xA0, 61)
    a.label("lim").b(0x98).abs(0xDD, CARD + SUB).br(0xD0, "o2")
    a.b(0xA9, 0x00).abs(0x9D, CARD + SUB).abs(0xFE, CARD + PHASE).abs(0xBD, CARD + PHASE).b(0xC9, 10)
    a.br(0xD0, "sec").b(0xA9, 0x00).abs(0x9D, CARD + PHASE)
    a.label("sec").abs(0xFE, CARD + SECS).abs(0xBD, CARD + SECS).b(0xC9, 60).br(0xD0, "o2")
    a.b(0xA9, 0x00).abs(0x9D, CARD + SECS).abs(0xFE, CARD + MINS).abs(0xBD, CARD + MINS).b(0xC9, 60)
    a.br(0xD0, "o2").b(0xA9, 0x00).abs(0x9D, CARD + MINS).abs(0xBD, CARD + HOURS).b(0xC9, 0xFF)
    a.br(0xF0, "o2").abs(0xFE, CARD + HOURS)
    a.label("o2").abs(0x4C, DRIVE_AUDIO)
    return a


def _menus(org) -> Asm:
    a = Asm(org)
    # ARM (X: the file being registered): its card empty, MAGIC set; then the game's LDA #1 / STA $0426.
    a.label("arm").b(0x8A).br(0xF0, "ar0")
    a.b(0xA0, CARD_SIZE, 0xA9, 0x00)
    a.label("ar1").b(0x88).abs(0x99, CARD + CARD_SIZE).br(0xD0, "ar1")
    a.b(0xA9, MAGIC_V).abs(0x8D, CARD + CARD_SIZE + MAGIC).abs(0x4C, "ar_r")
    a.label("ar0").b(0xA0, CARD_SIZE, 0xA9, 0x00)
    a.label("ar2").b(0x88).abs(0x99, CARD).br(0xD0, "ar2")
    a.b(0xA9, MAGIC_V).abs(0x8D, CARD + MAGIC)
    a.label("ar_r").b(0xA9, 0x01).abs(0x8D, 0x0426).b(0x60)
    # ERASE ($16: the file erased): its card's MAGIC cleared; then the game's LDY #7 / LDA #$24.
    a.label("erase").b(0xA9, 0x00, 0xA4, 0x16).br(0xF0, "er0").abs(0x8D, CARD + CARD_SIZE + MAGIC).abs(0x4C, "er_r")
    a.label("er0").abs(0x8D, CARD + MAGIC)
    a.label("er_r").b(0xA0, 0x07, 0xA9, 0x24, 0x60)
    return a


def apply(rom: bytearray) -> dict:
    """The clock and the cards' set up and clearing. Returns the routines' addresses."""
    R.expect(rom, R.off(7, NMI_AUDIO[0]), NMI_AUDIO[1], "stats: the NMI's audio call")
    R.expect(rom, R.off(2, REG_ARM[0]), REG_ARM[1], "stats: register's new file")
    R.expect(rom, R.off(2, DEL[0]), DEL[1], "stats: elimination")
    t = _tick(space.next_free(rom, "bank0"))
    assert space.alloc(rom, "bank0", t.bytes()) == t.org
    m = _menus(space.next_free(rom, "bank2b"))
    assert space.alloc(rom, "bank2b", m.bytes()) == m.org
    L = {**t.labels, **m.labels}
    j = lambda op, lab: bytes([op, L[lab] & 0xFF, L[lab] >> 8])
    rom[R.off(7, NMI_AUDIO[0]):R.off(7, NMI_AUDIO[0]) + 3] = j(0x20, "tick")
    at = R.off(2, REG_ARM[0]) + 2
    rom[at:at + 5] = j(0x20, "arm") + b"\xEA\xEA"
    at = R.off(2, DEL[0])
    rom[at:at + 4] = j(0x20, "erase") + b"\xEA"
    return L
