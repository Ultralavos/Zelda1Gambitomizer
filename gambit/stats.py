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
  8-29      MAJ_SRC: where each of MAJORS was first taken (a SOURCES code; 0: never taken)
  30-47     REL_SRC: where each of the seed's 18 relics was taken (by its place in the seed's relics)
  48-54     KILLS: the bosses slain, by family (BOSSES; at most 255 each)
  64-69     ENEMIES, UPA, BDROP: the enemies slain (not the bosses; a Lanmola's or Moldorm's last piece), Up + A on
            the item screen, the forced bomb drops (the 10th kill unhurt by a bomb; not a Dodongo's) (16 bits each)
  72-87     OWB: the overworld's 128 screens, a bit each (bit 7 of byte 0 screen 0), set as Link stands on one
  96-104    SHOPW: gambit.relics' three relic shops' locked wares, shop x 3 + tier (1 + the relic; 0 none)
  56-63     SPENT: the rupees paid (16 bits each, low first): the shops (the potion shop, bomb upgrades too), the
            relic shops, door repair, the Keese's bites (owner 2026-12-10)

Sources (TAKE, bank 9 through the gate - every item Link takes, in front of TakeItem's own hooks: a major or a
relic not yet recorded gets the place it came from): a shrine (gambit.shrines' SHRINE), a level ($10), the open
overworld (mode 5), else a cave: the relic shops and the book old man (gambit.relics' CURSH), the smuggler's
hideout (its screen), the white and magic sword caves (person types $6C, $6D), the wood sword cave (or its shop),
shops A-D, any other cave.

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
QUEST2 = (0xABB5, bytes.fromhex("4c5aaf"))            # bank 2: the ending's JMP SwitchProfileToSecondQuest (owner
                                                      # 2026-12-10: none - the file saved as it is, to explore on)
DEL = (0xA007, bytes.fromhex("a007a924"))             # bank 2: elimination, the name cleared (LDY #7 / LDA #$24)
MAJ_SRC, REL_SRC, N_RELICS = 8, 30, 18  # (owner 2026-12-11: 18 relics - from 30, before KILLS)
SPENT = 56
SHOPW = 96                              # (owner 2026-12-11) gambit.relics: the three relic shops' locked wares, 3 x 3
ENEMIES, UPA, BDROP, OWB = 64, 66, 68, 72   # (owner 2026-12-10, for the credits: the enemies slain, Up + A's, the
                                            # forced bomb drops (16 bits each), the overworld screens entered (bits)
UPA_AT = (0x80E2, bytes.fromhex("20a3eb85e1"))      # bank 5: Up + A held on the item screen: JSR EndGameMode
BDROP_AT = (0xB0C9, bytes.fromhex("a90fa451f002a9008500"))   # bank 4: the help drop: 5 rupees, or a bomb ([$51])
SP_SHOP, SP_REL, SP_DOOR, SP_KEESE = 0, 2, 4, 6
PREVR, PSUB, CAT, DR, DR2 = 0x608E, 0x608F, 0x6090, 0x6091, 0x606B   # (save RAM, the third file's items: free;
                                            # DR, DR2 ACCT's scratch) the rupees and the debt last
                                            # frame, the debt's kind (an SP_ offset; $FF none: the money game)
DOOR_MAN, MONEY_GAME = 0x71, 0x20       # (the door charge man; CaveFlags' bit)
MAJORS = (("wood sword", 0x01), ("white sword", 0x02), ("magical sword", 0x03), ("boomerang", 0x1D),
          ("magic boomerang", 0x1E), ("bow", 0x0A), ("arrows", 0x08), ("silver arrows", 0x09), ("blue candle", 0x06),
          ("red candle", 0x07), ("recorder", 0x05), ("bait", 0x04), ("letter", 0x15), ("wand", 0x10), ("raft", 0x0C),
          ("book", 0x11), ("blue ring", 0x12), ("red ring", 0x13), ("ladder", 0x0D), ("magic key", 0x0B),
          ("power bracelet", 0x14), ("magic shield", 0x1C))
SOURCES = {**{f"Level {n}": n for n in range(1, 10)}, **{f"Shrine {n}": 9 + n for n in range(1, 5)},
           "White sword cave": 14, "Magic sword cave": 15, "Shop": 16, "Relic shop": 17, "Book old man": 18,
           "Smuggler's hideout": 19, "Wood sword cave": 20, "Cave": 21, "Overworld": 22}
FN_TAKE, FN_KILL, FN_BD = 0x48, 0x49, 0x50   # (the gate: bank 9's TAKE, KILL and BD)
KILLS = 48
SCRATCH = 0x606A                        # (save RAM: the third file's items, free: gambit.slots) KILL's two bytes
# (owner 2026-12-10) each family's object types; a family of parts (Manhandla's, the Gleeok's heads, the Digdoggers
# a big one split into) counts once, as its last part dies
BOSSES = (("aquamentus", (0x3D,), False), ("dodongo", (0x31, 0x32), False), ("manhandla", (0x3C,), True),
          ("gleeok", (0x42, 0x43, 0x44, 0x45, 0x46), True), ("digdogger", (0x18, 0x38, 0x39), True),
          ("gohma", (0x33, 0x34), False), ("patra", (0x47, 0x48), False))
OLD_LIST = 0xEF66                       # bank 7: the recorder's old list (11 bytes), free once gambit.overworld rewrote it
TAKE_SRC = 0x6C11                       # (file) bank 1's copy of TakeItem's $7391 (gambit.relics' hook there)
assert CARD + 2 * CARD_SIZE <= FILE3_ROOM[1] and MAJ_SRC + len(MAJORS) <= REL_SRC
assert MAJ_SRC + len(MAJORS) <= REL_SRC and REL_SRC + N_RELICS <= KILLS and OWB + 16 <= SHOPW and SHOPW + 9 <= CARD_SIZE and KILLS + len(BOSSES) <= SPENT and SPENT + 8 <= ENEMIES and OWB + 16 <= CARD_SIZE


def _tick(org) -> Asm:
    a = Asm(org)
    from .statscreen import PAGE        # (outside the win mode no page is shown)
    a.label("tick").b(0xA5, 0x12, 0xC9, 0x13).br(0xF0, "t13").b(0xA9, 0xFF).abs(0x8D, PAGE)
    a.label("t13").b(0xA5, 0x12, 0xC9, 0x02).br(0x90, "out").b(0xC9, 0x0E).br(0x90, "run")
    a.b(0xC9, 0x10).br(0x90, "out").b(0xC9, 0x13).br(0x90, "run").br(0xD0, "out")
    # mode $13: the run is done
    a.b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "dn").b(0xA2, CARD_SIZE)
    a.label("dn").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "out")
    a.abs(0xBD, CARD + FLAGS).b(0x09, DONE).abs(0x9D, CARD + FLAGS)
    a.label("out").abs(0x4C, DRIVE_AUDIO)
    a.label("run").b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "rn").b(0xA2, CARD_SIZE)
    a.label("rn").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "out")
    a.abs(0xBD, CARD + FLAGS).br(0x30, "o2")
    a.abs(0x20, "acct")
    a.abs(0xFE, CARD + SUB).b(0xA0, 60).abs(0xBD, CARD + PHASE).b(0xC9, 9).br(0xD0, "lim").b(0xA0, 61)
    a.label("lim").b(0x98).abs(0xDD, CARD + SUB).br(0xD0, "o2")
    a.b(0xA9, 0x00).abs(0x9D, CARD + SUB).abs(0xFE, CARD + PHASE).abs(0xBD, CARD + PHASE).b(0xC9, 10)
    a.br(0xD0, "sec").b(0xA9, 0x00).abs(0x9D, CARD + PHASE)
    a.label("sec").abs(0xFE, CARD + SECS).abs(0xBD, CARD + SECS).b(0xC9, 60).br(0xD0, "o2")
    a.b(0xA9, 0x00).abs(0x9D, CARD + SECS).abs(0xFE, CARD + MINS).abs(0xBD, CARD + MINS).b(0xC9, 60)
    a.br(0xD0, "o2").b(0xA9, 0x00).abs(0x9D, CARD + MINS).abs(0xBD, CARD + HOURS).b(0xC9, 0xFF)
    a.br(0xF0, "o2").abs(0xFE, CARD + HOURS)
    a.label("o2").abs(0x4C, DRIVE_AUDIO)
    # (owner 2026-12-10) ACCT (X the card): the rupees paid. In play (mode 5): a new debt ($067E up) - its kind by
    # where Link is (the door charge man, a relic shop, the money game: none, else a shop - a bomb upgrade too); the rupees gone down while a debt is paid off - to its kind; gone down with none,
    # Link hurt - a Keese's bite (an arrow's: not counted)
    from .relics import CURSH
    a.label("acct").b(0xA5, 0x12, 0xC9, 0x05).br(0xF0, "ac_go").abs(0x4C, "ac_u")
    a.label("ac_go").b(0xA5, 0x10).br(0xD0, "ac_ow").abs(0xAD, 0x00EB).b(0x29, 0x07, 0xA8).abs(0xB9, "owbit")
    a.abs(0x8D, DR).abs(0xAD, 0x00EB).b(0x4A, 0x4A, 0x4A, 0x29, 0x0F).abs(0x8E, DR2).b(0x18).abs(0x6D, DR2).b(0xA8)
    a.abs(0xB9, CARD + OWB).abs(0x0D, DR).abs(0x99, CARD + OWB)       # (the overworld: its screen's bit)
    a.label("ac_ow")
    a.abs(0xAD, 0x067E).abs(0xCD, PSUB).br(0xF0, "ac_r").br(0x90, "ac_r")
    a.b(0xA0, SP_DOOR).abs(0xAD, 0x0350).b(0xC9, DOOR_MAN).br(0xF0, "ac_c")
    a.b(0xA0, SP_REL).abs(0xAD, CURSH).b(0xC9, 0xFF).br(0xD0, "ac_c")
    a.b(0xA0, SP_SHOP, 0xA5, 0x10).br(0xD0, "ac_c")
    a.b(0xA0, 0xFF).abs(0xAD, 0x0413).b(0x29, MONEY_GAME).br(0xD0, "ac_c").b(0xA0, SP_SHOP)
    a.label("ac_c").abs(0x8C, CAT)
    a.label("ac_r").abs(0xAD, PREVR).b(0x38).abs(0xED, 0x066D).br(0xF0, "ac_u").br(0x90, "ac_u").abs(0x8D, DR)
    a.abs(0xAC, CAT).abs(0xAD, PSUB).abs(0x0D, 0x067E).br(0xD0, "ac_d")
    a.b(0xA0, SP_KEESE).abs(0xAD, 0x04F0).br(0xF0, "ac_u")
    a.label("ac_d").b(0x98).br(0x30, "ac_u").abs(0x8E, DR2).b(0x18).abs(0x6D, DR2).b(0xA8)
    a.abs(0xB9, CARD + SPENT).b(0x18).abs(0x6D, DR).abs(0x99, CARD + SPENT).br(0x90, "ac_u")
    a.abs(0xB9, CARD + SPENT + 1).b(0x69, 0x00).abs(0x99, CARD + SPENT + 1)
    a.label("ac_u").abs(0xAD, 0x066D).abs(0x8D, PREVR).abs(0xAD, 0x067E).abs(0x8D, PSUB).b(0x60)
    a.label("owbit").b(0x80, 0x40, 0x20, 0x10, 0x08, 0x04, 0x02, 0x01)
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


def _take9(org, relics: bool, shrines: bool, smuggler, woodsword: bool) -> Asm:
    """TAKE (bank 9; the argument the item's code, at $0106 + S): its source into the file's card (Y kept)."""
    from . import relics as RL, offers as O
    from .shrines import SHRINE
    a = Asm(org)
    a.label("take").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0107)
    if relics:
        a.b(0xC9, RL.RELIC).br(0x90, "tk_m").b(0xC9, RL.RELIC + RL.SLOTS).br(0xB0, "tk_x2")
        a.b(0x38, 0xE9, RL.RELIC, 0xA8).abs(0xB9, RL.OFFER).b(0xC9, N_RELICS).br(0xB0, "tk_x2")
        a.b(0x18, 0x69, REL_SRC, 0xA8).abs(0x4C, "tk_c")
    a.label("tk_m").b(0xA0, len(MAJORS) - 1)
    a.label("tk_l").abs(0xD9, "majors").br(0xF0, "tk_f").b(0x88).br(0x10, "tk_l")
    a.label("tk_x2").abs(0x4C, "tk_x")
    a.label("tk_f").b(0x98, 0x18, 0x69, MAJ_SRC, 0xA8)
    a.label("tk_c").b(0xA5, 0x16).br(0xF0, "tk_0").b(0x98, 0x18, 0x69, CARD_SIZE, 0xA8).abs(0xAD, CARD + CARD_SIZE)
    a.abs(0x4C, "tk_k")
    a.label("tk_0").abs(0xAD, CARD)
    a.label("tk_k").b(0xC9, MAGIC_V).br(0xD0, "tk_x").abs(0xB9, CARD).br(0xD0, "tk_x")
    # the source
    if shrines:
        a.abs(0xAD, SHRINE).br(0xF0, "sr_l").b(0x18, 0x69, 9).abs(0x4C, "sr_st")
    a.label("sr_l").b(0xA5, 0x10).br(0xD0, "sr_st")
    a.b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "sr_cv").b(0xA9, SOURCES["Overworld"]).br(0xD0, "sr_st")
    a.label("sr_cv")
    if relics:
        a.abs(0xAD, RL.CURSH).b(0xC9, RL.BOOK_I).br(0xB0, "sr_nr").b(0xA9, SOURCES["Relic shop"]).br(0xD0, "sr_st")
        a.label("sr_nr").br(0xD0, "sr_sm").b(0xA9, SOURCES["Book old man"]).br(0xD0, "sr_st")
    a.label("sr_sm")
    if smuggler is not None:
        a.b(0xA5, 0xEB, 0xC9, smuggler).br(0xD0, "sr_ty").b(0xA9, SOURCES["Smuggler's hideout"]).br(0xD0, "sr_st")
    a.label("sr_ty")
    if woodsword:
        a.abs(0xAD, O.WOOD).br(0xD0, "sr_wd")
    a.abs(0xAD, 0x0350).b(0xC9, O.WOOD_CAVE).br(0xF0, "sr_wd")
    for t, name in zip(O.TRI_TYPES, ("White sword cave", "Magic sword cave")):
        a.b(0xC9, t).br(0xD0, f"sr_t{t}").b(0xA9, SOURCES[name]).br(0xD0, "sr_st").label(f"sr_t{t}")
    a.b(0xC9, O.SHOP_TYPES[0]).br(0x90, "sr_o").b(0xC9, O.SHOP_TYPES[-1] + 1).br(0xB0, "sr_o")
    a.b(0xA9, SOURCES["Shop"]).br(0xD0, "sr_st")
    a.label("sr_wd").b(0xA9, SOURCES["Wood sword cave"]).br(0xD0, "sr_st")
    a.label("sr_o").b(0xA9, SOURCES["Cave"])
    a.label("sr_st").abs(0x99, CARD)
    a.label("tk_x").b(0x68, 0xA8, 0x60)
    a.label("majors").b(*[c for _, c in MAJORS])
    return a


def _bd9(org) -> Asm:
    """BD (bank 9, FN_BD from bank 4's help drop, a bomb: the object's type the argument): a forced bomb drop counted
    in the file's card - not a Dodongo's (owner 2026-12-10)."""
    from .enemies2 import DODONGOS
    a = Asm(org)
    a.label("bd9").b(0xBA).abs(0xBD, 0x0106).b(0xC9, DODONGOS[0]).br(0xF0, "b9_x").b(0xC9, DODONGOS[1]).br(0xF0, "b9_x")
    _card_x(a, "b9_x")
    a.abs(0xFE, CARD + BDROP).br(0xD0, "b9_x").abs(0xFE, CARD + BDROP + 1)
    a.label("b9_x").b(0x60)
    return a


def _card_x(a, lab):
    """X: the file's card - or out to lab (no card, or the run done)."""
    a.b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, lab + "b").b(0xA2, CARD_SIZE)
    a.label(lab + "b").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, lab).abs(0xBD, CARD + FLAGS).br(0x30, lab)


def _kill9(org) -> Asm:
    """KILL (bank 9, from gambit.enemies2's DEATH8 through TO9; the object gambit.enemies2.ESLOT): a boss's death
    counted in the file's card (X, Y kept). SCRATCH: the family (save RAM, the third file's items: free)."""
    from .enemies2 import ESLOT
    LO = 0x18
    fam = [0xFF] * (0x49 - LO)
    for k, (_, types, parts) in enumerate(BOSSES):
        for t in types:
            fam[t - LO] = k | (0x80 if parts else 0)
    a = Asm(org)
    a.label("kill").b(0x98, 0x48, 0x8A, 0x48).abs(0xAE, ESLOT).abs(0xBD, 0x034F).abs(0x20, "kfam")
    a.br(0x90, "kl_b0").abs(0x4C, "kl_e")
    a.label("kl_b0").abs(0x8D, SCRATCH).abs(0xAD, SCRATCH).br(0x10, "kl_c")
    # (a family of parts: no other slot holds one of the family)
    a.b(0xA2, 0x0B)
    a.label("kl_p").abs(0xEC, ESLOT).br(0xF0, "kl_n").abs(0xBD, 0x034F).abs(0x20, "kfam").br(0xB0, "kl_n")
    a.abs(0xCD, SCRATCH).br(0xF0, "kl_x")
    a.label("kl_n").b(0xCA).br(0xD0, "kl_p")
    a.label("kl_c").b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "kl_b").b(0xA2, CARD_SIZE)
    a.label("kl_b").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "kl_x")
    a.b(0x8A, 0x18, 0x69, KILLS).abs(0x8D, SCRATCH + 1).abs(0xAD, SCRATCH).b(0x29, 0x7F, 0x18).abs(0x6D, SCRATCH + 1)
    a.b(0xA8).abs(0xB9, CARD).b(0xC9, 0xFF).br(0xF0, "kl_x").b(0x18, 0x69, 0x01).abs(0x99, CARD)
    a.label("kl_x").b(0x68, 0xAA, 0x68, 0xA8, 0x60)
    # (owner 2026-12-10) not a boss: an enemy (a type under $49), a Lanmola's or Moldorm's only as its last piece
    # (none other of its type in its half of the slots, 1-5 or 6-10) - ENEMIES + 1
    a.label("kl_e").abs(0xAE, ESLOT).abs(0xBD, 0x034F).b(0xC9, 0x49).br(0xB0, "kl_x").b(0xC9, 0x3A).br(0xF0, "ke_s")
    a.b(0xC9, 0x3B).br(0xF0, "ke_s").b(0xC9, 0x41).br(0xD0, "ke_c")
    a.label("ke_s").b(0xA0, 0x01, 0xE0, 0x06).br(0x90, "ke_lo").b(0xA0, 0x06)
    a.label("ke_lo").abs(0x8C, SCRATCH + 1).b(0x98, 0x18, 0x69, 0x05).abs(0x8D, SCRATCH).abs(0xBD, 0x034F)
    a.abs(0xAC, SCRATCH + 1)
    a.label("ke_l").abs(0xCC, ESLOT).br(0xF0, "ke_n").abs(0xD9, 0x034F).br(0xF0, "kl_x")
    a.label("ke_n").b(0xC8).abs(0xCC, SCRATCH).br(0x90, "ke_l")
    a.label("ke_c").b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, "ke_b").b(0xA2, CARD_SIZE)
    a.label("ke_b").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, "kl_x").abs(0xBD, CARD + FLAGS).br(0x30, "kl_x")
    a.abs(0xFE, CARD + ENEMIES).br(0xD0, "kl_x").abs(0xFE, CARD + ENEMIES + 1).abs(0x4C, "kl_x")
    # KFAM: A = an object type -> A = its family (bit 7: of parts), carry clear; or carry set (not a boss). Y lost.
    a.label("kfam").b(0x38, 0xE9, LO).br(0x90, "kf_n").b(0xC9, len(fam)).br(0xB0, "kf_x").b(0xA8)
    a.abs(0xB9, "fam").b(0xC9, 0xFF).br(0xF0, "kf_n").b(0x18, 0x60)
    a.label("kf_n").b(0x38)
    a.label("kf_x").b(0x60)
    a.label("fam").b(*fam)
    return a


def prepare(rom: bytearray, relics: bool, shrines: bool, smuggler, woodsword: bool, enemies: bool = False,
            credits=None) -> None:
    """Before gambit.relics' install: TAKE (and, New Enemies on, KILL) into bank 9 (their gate entries). smuggler:
    the hideout's screen, or None. credits: (Levels 1-9's rooms, Shrines A-D's cells or None) - the credits' stats,
    gambit.statscreen's CRED (owner 2026-12-10)."""
    from . import relics as RL, statscreen as SS
    RL.extend9(rom, {FN_TAKE: "take"}, lambda org: _take9(org, relics, shrines, smuggler, woodsword))
    if enemies:
        RL.extend9(rom, {FN_KILL: "kill"}, _kill9)
    rooms, scells = credits or ([[] for _ in range(9)], None)
    RL.extend9(rom, {SS.FN_CRED: "cred"}, lambda org: SS.credits9(org, rom, rooms, scells))
    RL.extend9(rom, {SS.FN_RPIC: "rpic"}, lambda org: SS.rpic9(org, [n for n in RL.SEED if n]))   # (RL.SEED: the seed's, by then)
    RL.extend9(rom, {FN_BD: "bd9"}, _bd9)


def apply(rom: bytearray) -> dict:
    """The clock and the cards' set up and clearing. Returns the routines' addresses."""
    R.expect(rom, R.off(7, NMI_AUDIO[0]), NMI_AUDIO[1], "stats: the NMI's audio call")
    R.expect(rom, R.off(2, REG_ARM[0]), REG_ARM[1], "stats: register's new file")
    R.expect(rom, R.off(2, DEL[0]), DEL[1], "stats: elimination")
    R.expect(rom, R.off(2, QUEST2[0]), QUEST2[1], "stats: the second quest's switch")
    rom[R.off(2, QUEST2[0]):R.off(2, QUEST2[0]) + 3] = b"\x60\xEA\xEA"     # (RTS: the save mode next, as before)
    # (owner 2026-12-10) Up + A (bank 5) and the forced bomb drop (bank 4): each counted, then on as before
    R.expect(rom, R.off(5, UPA_AT[0]), UPA_AT[1], "stats: Up + A")
    R.expect(rom, R.off(4, BDROP_AT[0]), BDROP_AT[1], "stats: the help drop")
    def card_x(a, lab):                 # X: the file's card - or out to lab (no card, or the run done)
        a.b(0xA2, 0x00, 0xA5, 0x16).br(0xF0, lab + "b").b(0xA2, CARD_SIZE)
        a.label(lab + "b").abs(0xBD, CARD + MAGIC).b(0xC9, MAGIC_V).br(0xD0, lab).abs(0xBD, CARD + FLAGS).br(0x30, lab)
    u = Asm(space.next_free(rom, "bank5b"))
    u.label("upa")
    card_x(u, "ua_x")
    u.abs(0xFE, CARD + UPA).br(0xD0, "ua_x").abs(0xFE, CARD + UPA + 1)
    u.label("ua_x").abs(0x4C, 0xEBA3)
    assert space.alloc(rom, "bank5b", u.bytes()) == u.org
    rom[R.off(5, UPA_AT[0]):R.off(5, UPA_AT[0]) + 3] = bytes([0x20, u.org & 0xFF, u.org >> 8])
    from . import relics as RL0
    b = Asm(space.next_free(rom, "bank4"))      # (bank 4 tight: the count bank 9's, BD through the gate)
    b.label("bd").b(0xA4, 0x51).br(0xF0, "bd_r").b(0x8A, 0x48).abs(0xBD, 0x034F).b(0xA2, FN_BD).abs(0x20, RL0.GATE)
    b.b(0x68, 0xAA, 0xA9, 0x00)
    b.label("bd_r").b(0x60)
    assert space.alloc(rom, "bank4", b.bytes()) == b.org
    at = R.off(4, BDROP_AT[0]) + 2
    rom[at:at + 6] = bytes([0x20, b.org & 0xFF, b.org >> 8, 0xEA, 0xEA, 0xEA])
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
    # TakeItem: TAKE first (A the item), then on as before - in gambit.relics' take stub, or (no stub: relics off)
    # a stub of ours: TAKE, then the game's TAX / LDA $72A4,X
    from . import relics as RL
    old = bytes(rom[TAKE_SRC:TAKE_SRC + 4])
    # (the fixed bank's room: the recorder's old list, $EF66-$EF70, once gambit.overworld.recorder has freed it -
    # its scan at $EF84 rewritten - else the "fixed" region, which the recorder's drain code didn't take then)
    freed = rom[R.off(7, 0xEF84)] == 0xA5
    t = Asm(OLD_LIST if freed else space.next_free(rom, "fixed"))
    t.label("tk").b(0xA2, FN_TAKE).abs(0x20, RL.GATE)      # (the gate gives back A: TAKE leaves its argument)
    if old[0] == 0x20:
        t.abs(0x4C, old[1] | old[2] << 8)
    else:
        assert old == RL.TAKE_BYTES, old.hex()
        t.b(0xAA).abs(0xBD, 0x72A4).b(0x60)
    if freed:
        assert len(t.bytes()) <= 11
        rom[R.off(7, OLD_LIST):R.off(7, OLD_LIST) + len(t.bytes())] = t.bytes()
    else:
        assert space.alloc(rom, "fixed", t.bytes()) == t.org
    rom[TAKE_SRC:TAKE_SRC + 4] = bytes([0x20, t.org & 0xFF, t.org >> 8, 0xEA])
    return L
