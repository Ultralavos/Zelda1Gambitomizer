"""Hard Mode (owner 2026-12-04; Gambitomize only). Difficulty (owner 2026-12-06): Casual (Hard Mode off), Normal
(Hard Mode on; the shops hold back only the magical sword and the silver arrows, for all 8 pieces) and Hardcore
(Hard Mode on as below; a new file has 1 heart container; the Choose wisely old men take one from 2 containers (Normal:
4); after a death 3 full hearts, fewer only with fewer containers).

  old men   the Choose wisely old men say "PICK ONE AND / GIVE ME A HEART!": taking either item costs Link a heart
            container for good (never below one). Everything that reads his level still counts it: LOST (the
            hearts given, saved) is added back wherever the build reads his heart containers for a level - the
            level enemies see, leveling's XP and its sixteen, the old men's and shops' lines, the shrines' prizes,
            the book's level, the deck's heart containers, the wood shop's nine
  shops     the white sword and the blue ring only once Link holds 4 triforce pieces; the red ring, the magical
            sword and the silver arrows only with all 8 (gambit.offers' OK8 and EOL8; the old men, the shrines and
            the secret caves as before)

How: LOST is bits 4-7 of gambit.bombup's FLAGS byte ($0673, saved: bombup keeps bits 0-2), the hearts given times
$10, so a level read is $066F + LOST (to $FF at most). Bank 8 and bank 4 code reads it inline (EFF); bank 1, all but
full, through gambit.relics' gate (FN_EFF: RES = the containers - 1, as $066F >> 4). The heart is taken in TakeItem:
gambit.relics' fixed-bank check sends every item through the gate (FN_TAKEALL: a relic or a bomb upgrade to TAKE as
before; else, in a level from the take-any old man ($0350 $6B, the Choose wisely old men), the heart)."""
from .asm import Asm

HARD = {"on": False, "core": False}     # (owner 2026-12-06: Difficulty - Casual (off), Normal (on), Hardcore (on, core))
NEW_HEARTS = (bytes.fromhex("a9228d6f06"), bytes.fromhex("a018a92291c0"))   # bank 2: a new file's 3 containers,
                                        # 3 hearts (the name's registration: file B's $18; the items' clearing)
CONTINUE = bytes.fromhex("ad6f0629f009028d6f06")         # bank 5: after a death, 3 full hearts (PRG0 / PRG1 differ)
LOST = 0x0673                           # (bits 4-7; gambit.bombup's FLAGS keeps bits 0-2)
HEARTS = 0x066F
FN_EFF, FN_TAKEALL = 0x1D, 0x1E
WORDS = ["PICK ONE AND", "GIVE ME A HEART!"]
TAKE_ANY = 0x6B


def apply(rom: bytearray) -> None:
    """(owner 2026-12-06) Hardcore: a new file starts with 1 heart container (and its heart); after a death (Continue,
    Save, Retry) 3 full hearts, or as many as the containers when fewer (the game's 3 would overfill them)."""
    from . import rom as R
    from .shrines import _alloc5
    if not HARD["core"]:
        return
    b2 = bytes(rom[R.off(2, 0x8000):R.off(2, 0x8000) + 0x4000])
    for pat in NEW_HEARTS:
        i = b2.find(pat)
        assert i >= 0 and b2.find(pat, i + 1) < 0, "a new file's hearts"
        k = pat.index(0x22)
        rom[R.off(2, 0x8000 + i + k)] = 0x00
    def fill(org):
        a = Asm(org)
        a.abs(0xAD, HEARTS).b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x03).br(0x90, "f_k").b(0xA9, 0x02)
        a.label("f_k").b(0x85, 0x00).abs(0xAD, HEARTS).b(0x29, 0xF0, 0x05, 0x00).abs(0x8D, HEARTS).b(0x60)
        return a
    b5 = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
    from .relics import FN_HRET, GATE
    if b5.find(bytes([0xA2, FN_HRET, 0x20, GATE & 0xFF, GATE >> 8])) >= 0:
        return                          # (owner 2026-12-09: the Heart Retainer's hook has it, Hardcore's rule in it)
    at = _alloc5(rom, fill).org
    b5 = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
    i = b5.find(CONTINUE)
    assert i >= 0 and b5.find(CONTINUE, i + 1) < 0, "the continue's 3 hearts"
    rom[R.off(5, 0x8000 + i):R.off(5, 0x8000 + i) + 10] = bytes([0x20, at & 0xFF, at >> 8]) + b"\xEA" * 7


def eff(a: Asm) -> None:
    """A = Link's heart byte with the hearts he gave counted (high nibble), $FF at most."""
    a.abs(0xAD, LOST).b(0x29, 0xF0, 0x18).abs(0x6D, HEARTS).b(0x90, 0x02, 0xA9, 0xFF)


def hearts(a: Asm) -> None:
    """LDA $066F, or with Hard Mode the level's byte (EFF)."""
    if HARD["on"]:
        eff(a)
    else:
        a.abs(0xAD, HEARTS)


def level_hi(a: Asm) -> None:
    """(Bank 1) A = $066F >> 4, with Hard Mode the hearts given counted (X lost, Y kept: bank 8 through the gate)."""
    if HARD["on"]:
        from .relics import GATE
        from .enemies2 import RES
        a.b(0xA2, FN_EFF).abs(0x20, GATE).abs(0xAD, RES)
    else:
        a.abs(0xAD, HEARTS).b(0x4A, 0x4A, 0x4A, 0x4A)


def bank8(a: Asm, hard: bool = True, ring: bool = False, pouch: bool = False) -> None:
    """EFF8 (FN_EFF) and TAKEALL (FN_TAKEALL), with gambit.relics' routines (its 'take' label). hard: Hard Mode's
    heart; ring: the Ring of Bargaining's purchases counted (gambit.relics)."""
    from .enemies2 import RES
    from . import relics as RL
    from .offers import SHOP_TYPES, WOOD
    a.label("eff8")
    eff(a)
    a.b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, RES).b(0x60)
    # TAKEALL: the argument the item. Hard Mode: from the Choose wisely old man (in a level, the take-any old man), a
    # heart container given first (any item: a relic, a bomb upgrade too). The Ring of Bargaining (owned): a regular
    # shop's (the overworld, shops A-D, not the wood shop nor a relic shop: CURSH $FF) one purchase more (9 at most).
    # Then a relic or a bomb upgrade: RES 1, on to TAKE (TakeItem left); else RES 0 (TakeItem goes on)
    a.label("takeall")
    if hard:
        a.b(0xA5, 0x10).br(0xF0, "ta_r").abs(0xAD, 0x0350).b(0xC9, TAKE_ANY).br(0xD0, "ta_r")
        from .oldman import QUOTE                                            # (owner 2026-12-07: Normal's free ones
        a.abs(0xAD, 0x0415).b(0xC9, 2 * QUOTE).br(0xD0, "ta_r")              #  say CHOOSE WISELY: no heart)
        a.abs(0xAD, HEARTS).b(0xC9, 0x10).br(0x90, "ta_r")                  # (one container: none to give)
        a.b(0x38, 0xE9, 0x10).abs(0x8D, HEARTS)                              # a container fewer
        a.b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, RES)                           # (RES: the new containers - 1)
        a.abs(0xAD, HEARTS).b(0x29, 0x0F).abs(0xCD, RES).br(0x90, "ta_l").br(0xF0, "ta_l")
        a.abs(0xAD, HEARTS).b(0x29, 0xF0).abs(0x0D, RES).abs(0x8D, HEARTS)  # (the hearts filled: no more than them)
        a.b(0xA9, 0xFF).abs(0x8D, 0x0670)
        a.label("ta_l").abs(0xAD, LOST).b(0xC9, 0xF0).br(0xB0, "ta_r").b(0x18, 0x69, 0x10).abs(0x8D, LOST)
    a.label("ta_r")
    if ring:
        a.abs(0xAD, RL.BARGAIN).br(0xF0, "ta_x").b(0xA5, 0x10).br(0xD0, "ta_x").abs(0xAD, 0x0350)
        a.b(0xC9, SHOP_TYPES[0]).br(0x90, "ta_x").b(0xC9, SHOP_TYPES[-1] + 1).br(0xB0, "ta_x")
        a.abs(0xAD, WOOD).br(0xD0, "ta_x").abs(0xAD, RL.CURSH).br(0x10, "ta_x")
        a.b(0xA6, 0x16).abs(0xBD, "ta_f").b(0xAA).abs(0xBD, RL.BARGAIN_SAVE).b(0xC9, 0x90).br(0xB0, "ta_x")
        a.b(0x18, 0x69, 0x10).abs(0x9D, RL.BARGAIN_SAVE)
    a.label("ta_x").b(0xBA).abs(0xBD, 0x0104)
    if pouch:       # (owner 2026-12-06: the Pouch of Extra Potions, gambit.relics' POUCH in bank 9: a potion)
        a.b(0xC9, 0x1F).br(0x90, "ta_n").b(0xC9, 0x21).br(0xB0, "ta_p").b(0xA2, RL.FN_POUCH).abs(0x4C, RL.TO9)
        a.label("ta_p")
    a.b(0xC9, 0x24).br(0x90, "ta_n").b(0xA9, 0x01).abs(0x8D, RES)
    a.abs(0x4C, "take")
    a.label("ta_n").b(0xA9, 0x00).abs(0x8D, RES).b(0x60)
    if ring:
        a.label("ta_f").b(*RL.BARGAIN_FILE)
