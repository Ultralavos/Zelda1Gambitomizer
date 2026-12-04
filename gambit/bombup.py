"""The bomb upgrade (owner 2026-12-04): an item (code CODE) that raises the bombs Link can carry by the seed's
amount (2-6, rolled once: every bomb upgrade gives it) to at most 32, and fills them. Its picture is the game's own bomb
with a plus over its lower right.

Where:
  old men   Legend of Link's odds (gambit.offers' table: no longer left out); once Link takes one from an old man,
            the old men offer no more (FLAGS bit 0)
  shops     the same (Legend of Link's shop odds), at the seed's price (75 +-20%, every shop the same); once Link
            buys one in a shop, the shops offer no more (FLAGS bit 1)
  deck      one card, always (gambit.deck)
  shrines   a shrine whose line has nothing left for Link: a bomb upgrade, before the red potion
  levels    the people who sell bomb upgrades: the seed's amount, at the seed's price (the price shown too); with
            32 bombs they sell nothing
None offered (and the sellers sell nothing) once Link carries 32.

How:
  picture   common background tiles PAIR / PAIR + 1 (blank in both ROMs, the markers stay below): drawn as 8x16
            sprite tile PAIR + 1 (bit 0: the $1000 table), the bombs' palette
  draw      (gambit.relics' gate: codes $24 and up) the bombs drawn with their tile entry (WRAM ENTRY) at the
            picture for the call
  take      (gambit.relics' TAKE) the most bombs raised (to 32), the bombs filled; an old man's or a shop's: its
            FLAGS bit
  sellers   bank 1's bomb seller (InitUnderworldPerson's): its price test LDA #100 / CMP $066D becomes JSR SELL
            (32 already: out), its LDA $067C / CLC / ADC #4 JSR ADD (to 32)"""
import random

from . import rom as R, space
from .asm import Asm

CODE = 0x28                             # (gambit.relics' pictures are $24-$27)
FLAGS = 0x0673                          # saved (an inventory byte the game never uses): bit 0 an old man's, 1 a shop's
OLD_MAN_BIT, SHOP_BIT = 0x01, 0x02
MOST = 32
MAX_BOMBS, BOMBS = 0x067C, 0x0658
PAIR = 0x54                             # common background tiles $54 / $55 (gambit.markers.FREE_TILES ends before)
TILE = PAIR + 1
ENTRY = 0x78DF                          # WRAM: the bombs' tile entry ($78DC + $78B7[ItemIdToSlot[0]])
ENTRY_FILE = 0x10 + 0x4000 + (ENTRY + 0x3870 - 0x8000)   # (its power-on copy in bank 1)
DRAW_ITEM = 0xE71D
COMMON_BG = 0x878F
SPR = 0x808F
PRICE = 75
SELL_PRICE, SELL_ADD = 0x8B71, 0x8B86   # bank 1: LDA #100 / CMP $066D; LDA $067C / CLC / ADC #4
SELL_PRICE_BYTES, SELL_ADD_BYTES = bytes.fromhex("a964cd6d06"), bytes.fromhex("ad7c06186904")
SELL_SHOWN = 0xA2A2                     # bank 6: the price shown (hundreds, tens, ones)
BLANK = 0x24
REGIONS = ("bank1", "bank1b", "bank1c", "bank1d", "bank1e", "q01", "q07")
# (owner 2026-12-04) the game's own bomb (sprite tiles $34 / $35), a plus in white over its lower right
PLUS = ((10, 6), (11, 5), (11, 6), (11, 7), (12, 6))


def amount(seed) -> int:
    return random.Random(f"gambitomizer {seed} bomb upgrade").randint(2, 6)


def price(seed) -> int:
    return random.Random(f"gambitomizer {seed} bomb upgrade price").randint(round(PRICE * 0.8), round(PRICE * 1.2))


def _rows(b):
    return ["".join(".123"[((b[y] >> (7 - x)) & 1) | (((b[y + 8] >> (7 - x)) & 1) << 1)] for x in range(8))
            for y in range(8)]


def _bytes(rows) -> bytes:
    lo, hi = bytearray(8), bytearray(8)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            v = 0 if c == "." else int(c)
            lo[y] |= (v & 1) << (7 - x)
            hi[y] |= (v >> 1) << (7 - x)
    return bytes(lo + hi)


def picture_rows(rom) -> list:
    rows = [list(r) for r in _rows(rom[SPR + 16 * 0x34:SPR + 16 * 0x35]) + _rows(rom[SPR + 16 * 0x35:SPR + 16 * 0x36])]
    for y, x in PLUS:
        rows[y][x] = "3"
    return ["".join(r) for r in rows]


def picture(rom: bytearray) -> None:
    rows = picture_rows(rom)
    for k, t in enumerate((PAIR, PAIR + 1)):
        at = COMMON_BG + 16 * t
        assert not any(rom[at:at + 16]), hex(t)
        rom[at:at + 16] = _bytes(rows[8 * k:8 * k + 8])
    assert rom[ENTRY_FILE] == 0x34, hex(rom[ENTRY_FILE])


def bank8(a: Asm, n: int, prize=None) -> None:
    """(gambit.relics' routines, bank 8) bdraw (FN CODE) and btake (TAKE's start: the argument CODE; Y kept). prize:
    gambit.shrines' PRIZE (a shrine's prize taken: out as the triforce, its fixed-bank $ED94: nothing banked)."""
    a.label("bdraw").abs(0xAD, ENTRY).b(0x48, 0xA9, TILE).abs(0x8D, ENTRY)
    a.b(0xA9, 0x00).abs(0x20, DRAW_ITEM).b(0x68).abs(0x8D, ENTRY).b(0x60)
    a.label("btake")
    if prize is not None:
        a.abs(0xAD, prize).b(0xC9, CODE).br(0xD0, "bt_p").abs(0x20, 0xED94)
        a.label("bt_p")
    a.abs(0xAD, MAX_BOMBS).b(0x18, 0x69, n, 0xC9, MOST + 1).br(0x90, "bt_n").b(0xA9, MOST)
    a.label("bt_n").abs(0x8D, MAX_BOMBS).abs(0x8D, BOMBS)
    a.b(0xA5, 0x10).br(0xD0, "bt_lv").abs(0xAD, 0x0350).b(0xC9, 0x77).br(0x90, "bt_x").b(0xC9, 0x7B).br(0xB0, "bt_x")
    a.b(0xA9, SHOP_BIT).br(0xD0, "bt_set")
    a.label("bt_lv").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xD0, "bt_x").b(0xA9, OLD_MAN_BIT)
    a.label("bt_set").abs(0x0D, FLAGS).abs(0x8D, FLAGS)
    a.label("bt_x").b(0x60)


def sellers(rom: bytearray, n: int, cost: int) -> None:
    """The levels' bomb sellers: the seed's amount and price, nothing with 32 bombs."""
    b1 = lambda x: R.off(1, x)
    R.expect(rom, b1(SELL_PRICE), SELL_PRICE_BYTES, "the bomb seller's price test")
    R.expect(rom, b1(SELL_ADD), SELL_ADD_BYTES, "the bomb seller's add")
    # (bank 1 is all but full: two position-free blobs (relative branches only), each in the smallest room that
    # holds it; after the letter's and the relics' words)
    a = Asm(0)
    a.label("sell").abs(0xAD, MAX_BOMBS).b(0xC9, MOST).br(0x90, "s_ok").b(0x68, 0x68, 0x60)   # (out of the seller)
    a.label("s_ok").b(0xA9, cost).abs(0xCD, 0x066D).b(0x60)
    c = Asm(0)
    c.label("add").abs(0xAD, MAX_BOMBS).b(0x18, 0x69, n, 0xC9, MOST + 1).br(0x90, "a_n").b(0xA9, MOST)
    c.label("a_n").b(0x60)
    at = space.best_fit(rom, REGIONS, {"sell": a.bytes(), "add": c.bytes()})
    s, d = at["sell"], at["add"]
    rom[b1(SELL_PRICE):b1(SELL_PRICE) + 5] = bytes([0x20, s & 0xFF, s >> 8, 0xEA, 0xEA])
    rom[b1(SELL_ADD):b1(SELL_ADD) + 6] = bytes([0x20, d & 0xFF, d >> 8, 0xEA, 0xEA, 0xEA])
    o = R.off(6, SELL_SHOWN)
    R.expect(rom, o, bytes([1, 0, 0]), "the bomb seller's price shown")
    rom[o:o + 3] = bytes([cost // 100 or BLANK, (cost // 10) % 10, cost % 10])
