"""Leveling (owner 2026-12-02; the basics of Legend of Link's experience hearts): Link earns XP for kills and every 50
XP is a heart container (and a heart), up to 16.

XP for a kill = the enemy's value - Link's heart containers (nothing when that is 0 or less); a boss's value is
flat (no containers taken off). With 16 containers Link earns no more. The XP is kept at $0677, an inventory byte the
game never uses, so it is saved with the file. The status bar shows "XP" and the two digits under the rupees, and
(owner 2026-12-06) "LV-N  A-N" over -LIFE-: the level enemies see + 1 (1-16) and the attack (the sword's damage)
(gambit.relics' LVDRAW in bank 9, each room or screen loaded and each heart container from XP).

How (no cost on an ordinary frame: the digits are written only when they change and when a room loads):
  the kill   the death routine's kill-count step (bank 7 $FCBD, bank 4 in: LDA ObjType,X / CMP #$11 / BEQ /
             INC $034F) becomes JSR KILL (bank 4): the value from the table (object types below $4B), the XP added,
             each 50 a heart container (TakeItem, $7370 in RAM: the jingle, the container and a heart), the digits
             written; then the vanilla step.
  the room   a room's or screen's item setup (bank 5 $B83A: LDA #$00 / STA $BF, once per room or screen loaded, in
             the overworld and the levels) becomes JSR ROOM: the digits written (a level or a cave drew the status
             bar again without them).
  writing    "XP", a space and the two digits added to the end of the game's tile buffer ($0302, its length at
             $0301, $FF at the end), as the game adds; X kept.
  the icon   "XP" in one tile: the common background patterns' $5F (blank in both ROMs, never drawn; the markers
             use $31-$5E; not $60: the overworld scroll's sprite 0 (8x16, tile $61) draws $60-$61 from the background
             patterns, and an icon there showed over the key and moved the status bar's split up, hiding its
             bottom)."""
from . import scaling as SC
from . import rom as R, space
from . import relics as RL
from .asm import Asm

XP = 0x0677                             # the XP (saved with the file)
TMP = 0x0174                            # RAM (the stack page's unused bottom; gambit.oldman has $0160-$0170)
PER_HEART = 50
HEART_CONTAINER = 0x1A
TAKE_ITEM = 0x7370
KILL_HOOK = 0xFCBD                      # bank 7
KILL_BYTES = bytes.fromhex("bd4f03c911f003ee4f03")
ROOM_HOOK = 0xB83A                      # bank 5: a room's / screen's item setup
ROOM_BYTES = bytes.fromhex("a90085bf")
HEARTS = 0x066F                         # HeartValues: containers - 1 in the high nibble
ICON_TILE = 0x5F
HUD_COLUMN = bytes.fromhex("206b84f724f961ff")   # the template's record: PPU $206B, 4 tiles down (PRG0 / PRG1 differ)
COMMON_BG = 0x878F                      # (file) CommonBackgroundPatterns tile 0
TABLE_SIZE = 0x4B
BOSS = 0x80
VALUES = {                              # Legend of Link's (seeded, 2026-12-01)
    0x07: 5, 0x08: 5, 0x09: 5, 0x0A: 5,         # octoroks
    0x0D: 5, 0x0E: 5,                           # tektites
    0x14: 4, 0x15: 4, 0x1B: 4, 0x1C: 4, 0x1D: 4,  # gels, keese
    0x13: 6,                                    # zol
    0x28: 5,                                    # rope
    0x10: 6, 0x03: 6, 0x04: 6,                  # red leever, moblins
    0x0F: 7, 0x1A: 7, 0x11: 7,                  # blue leever, peahat, zora
    0x01: 9, 0x02: 8,                           # lynels
    0x2A: 6,                                    # stalfos
    0x06: 6, 0x05: 7,                           # goriyas
    0x27: 5,                                    # wallmaster
    0x0B: 7, 0x0C: 11,                          # darknuts
    0x30: 7, 0x17: 8, 0x16: 7,                  # gibdo, like like, pols voice
    0x24: 7, 0x23: 15,                          # wizzrobes
    0x3A: 10, 0x3B: 12,                         # lanmolas
    0x12: 8,                                    # vire
    0x41: 7,                                    # moldorm
    0x31: BOSS | 8, 0x32: BOSS | 15,            # dodongos (triple: each)
    0x3D: BOSS | 15,                            # aquamentus
    0x18: BOSS | 10,                            # digdogger's babies
    0x34: BOSS | 15, 0x33: BOSS | 20,           # gohmas
    0x42: BOSS | 5, 0x43: BOSS | 10, 0x44: BOSS | 15, 0x45: BOSS | 20,   # gleeoks
    0x3C: BOSS | 20,                            # manhandla
    0x47: BOSS | 30, 0x48: BOSS | 30,           # patra
}
ICON = ("........",
        "3.3.333.",
        "3.3.3.3.",
        ".3..333.",
        "3.3.3...",
        "3.3.3...",
        "........",
        "........")


FN_XPD = 0x4E                           # (owner 2026-12-10: bank 9's XPD, the digits - bank 4 full)
FN_XPV = 0x06                           # (owner 2026-12-08: bank 9's XPV, bank 4 nearly full - through the gate)


def kill_code(org: int, enemies=None) -> Asm:
    """enemies: gambit.enemies' labels (its new enemies' XP). The kill's value is bank 9's XPV (xpv_code)."""
    from . import hard as HD
    from .enemies2 import ESLOT
    a = Asm(org)
    from .ganon import MK
    a.b(0x98, 0x48)                                             # TYA / PHA
    # (owner 2026-12-08) a Vire's split (MK 2): no XP; WDEATH after the XP, as it clears MK
    a.abs(0xBD, MK).b(0xC9, 0x02).br(0xD0, "nsplit").abs(0x4C, "orig")
    a.label("nsplit").abs(0xBD, 0x034F).b(0xC9, TABLE_SIZE).br(0x90, "known").abs(0x4C, "orig")
    a.label("known").b(0xA8)                                    # TAY
    HD.hearts(a)
    a.b(0xC9, 0xF0).br(0x90, "val").abs(0x4C, "orig")                    # sixteen containers: no XP
    a.label("val").abs(0x8E, ESLOT).b(0xA2, FN_XPV).abs(0x20, RL.GATE).abs(0xAE, ESLOT).b(0x09, 0x00)   # (Y the type)
    a.br(0xD0, "val2").abs(0x4C, "orig")                        # nothing
    a.label("val2")
    a.br(0x10, "calc")                                          # not a boss
    a.b(0x29, 0x7F).br(0x10, "add")                             # a boss: flat
    a.label("calc").abs(0x8D, TMP)
    HD.hearts(a)
    a.b(0x4A, 0x4A, 0x4A, 0x4A)                                         # n = containers - 1
    a.b(0x49, 0xFF, 0x18).abs(0x6D, TMP)                        # value + ~n = value - containers
    a.br(0x90, "orig").br(0xF0, "orig")                         # 0 or less: nothing
    a.label("add").b(0x18).abs(0x6D, XP).abs(0x8D, XP)
    a.label("again").abs(0xAD, XP).b(0xC9, PER_HEART).br(0x90, "done")
    a.b(0xE9, PER_HEART).abs(0x8D, XP)                          # (carry set) XP -= 50
    a.b(0x8A, 0x48, 0xA9, HEART_CONTAINER).abs(0x20, TAKE_ITEM)                 # a heart container,
    a.b(0xA2, RL.FN_LVDRAW).abs(0x20, RL.GATE).b(0x68, 0xAA)                    # "LV-N" again
    HD.hearts(a)
    a.b(0xC9, 0xF0).br(0x90, "again")                                   # (a boss's 30 can be more than one)
    a.b(0xA9, 0x00).abs(0x8D, XP)                               # sixteen: XP stays 0
    a.label("done").b(0x8A, 0xA2, FN_XPD).abs(0x20, RL.GATE).b(0xAA)   # (owner 2026-12-10: the digits bank 9's, XPD)
    a.label("orig").b(0x68, 0xA8)                               # PLA / TAY
    if enemies:                                                 # (gambit.enemies: a Bomber Wizzrobe's last bomb)
        a.abs(0x20, enemies["wdeath"])
    a.abs(0xBD, 0x034F).b(0xC9, 0x11).br(0xF0, "ret").abs(0xEE, 0x034F)   # the vanilla step
    a.label("ret").b(0x60)
    return a


def xpv_code(org: int, enemies=None) -> Asm:
    """(owner 2026-12-08: moved from bank 4's kill code - bank 4 nearly full) XPV (FN_XPV, bank 9: the argument and the
    answer at $0106 + S; Y the type, X the gate's): the kill's value (0 none; BOSS | n a boss's), by the table and
    gambit.enemies' new enemies."""
    from .enemies2 import ESLOT
    a = Asm(org)
    # (owner 2026-12-10) a Lanmola's or a Moldorm's pieces: its XP only as its last piece dies (another of its type in
    # its half of the slots, 1-5 or 6-10, still there: nothing)
    a.label("xpv").b(0xC0, 0x3A).br(0xF0, "x_seg").b(0xC0, 0x3B).br(0xF0, "x_seg").b(0xC0, 0x41).br(0xD0, "x_go")
    a.label("x_seg").abs(0xAE, ESLOT).b(0xA9, 0x01).b(0xE0, 0x06).br(0x90, "x_lo").b(0xA9, 0x06)
    a.label("x_lo").b(0x85, 0x00, 0x18, 0x69, 0x05, 0x85, 0x01, 0x98, 0xA6, 0x00)
    a.label("x_l").abs(0xEC, ESLOT).br(0xF0, "x_n").abs(0xDD, 0x034F).br(0xF0, "x_0")
    a.label("x_n").b(0xE8, 0xE4, 0x01).br(0x90, "x_l").br(0xB0, "x_go")
    a.label("x_0").b(0xA9, 0x00).abs(0x4C, "e_n")
    a.label("x_go").abs(0xB9, "table").br(0xD0, "val2").abs(0x4C, "e_n")    # (nothing: the answer 0)
    a.label("val2")
    if enemies:                                                 # (gambit.enemies: a Darkernut's, a blue
        from . import enemies as EN                             #  Aquamentus' own, by the level enemies see)
        a.b(0xC0, EN.ROPE).br(0xF0, "e_hd").b(0xC0, EN.STALFOS).br(0xF0, "e_hd")
        a.b(0xC0, EN.OCT_SLOW).br(0xF0, "e_oc").b(0xC0, EN.OCT_FAST).br(0xF0, "e_oc")
        a.b(0xC0, EN.GIBDO).br(0xF0, "e_gb").b(0xC0, EN.WIZ).br(0xF0, "e_wz")
        from . import enemies2 as E2
        a.b(0xC0, E2.RED_MOBLIN).br(0xD0, "e_1").abs(0xAD, E2.RMOB).br(0xF0, "e_t").b(0xA9, E2.MOB_XP).br(0xD0, "e_n")
        a.label("e_1").b(0xC0, E2.GORIYA).br(0xD0, "e_2").abs(0xAD, E2.GORF).br(0xF0, "e_t").b(0xA9, E2.GOR_XP).br(0xD0, "e_n")
        a.label("e_2").b(0xC0, E2.KEESE).br(0xF0, "e_k").b(0xC0, E2.KEESE2).br(0xD0, "e_3")
        a.label("e_k").abs(0xAD, E2.KEESEF).br(0xF0, "e_t").b(0xA9, E2.KEESE_XP).br(0xD0, "e_n")
        a.label("e_3").b(0xC0, E2.GOHMAS[0]).br(0xF0, "e_g").b(0xC0, E2.GOHMAS[1]).br(0xD0, "e_4")
        gx = (enemies or {}).get("goh_xp", E2.GOH_XP)    # (owner 2026-12-05: by the seed's Gohma forms)
        a.label("e_g").abs(0xAD, E2.GOHF).br(0xF0, "e_t").b(0xA9, BOSS | gx[E2.GOHMAS[1]]).b(0xC0, E2.GOHMAS[0])
        a.br(0xD0, "e_n").b(0xA9, BOSS | gx[E2.GOHMAS[0]]).br(0xD0, "e_n")
        a.label("e_4")
        a.b(0xC0, EN.RED).br(0xF0, "e_dk").b(0xC0, EN.AQUA).br(0xD0, "e_t")
        a.abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", (enemies or {}).get("aqua_at", EN.AQUA_AT))).br(0x90, "e_t")
        a.b(0xA9, VALUES[EN.AQUA] + EN.AQUA_XP).br(0xD0, "e_n")
        a.label("e_dk").abs(0x20, "lvl").b(0xC9, SC.lv("darknut", EN.BROWN_AT)).br(0x90, "e_t")
        a.b(0xA9, VALUES[EN.BLUE] + EN.BROWN_XP).br(0xD0, "e_n")
        a.label("e_hd").abs(0xAD, EN.HARD).br(0xF0, "e_t").b(0xA9, EN.HARD_XP).br(0xD0, "e_n")   # (second quest's)
        a.label("e_oc").abs(0xAD, EN.ROK).br(0xF0, "e_t").b(0xA9, EN.OCT_XP).br(0xD0, "e_n")
        a.label("e_gb").abs(0xAD, EN.GIBF).br(0xF0, "e_t").b(0xA9, VALUES[EN.GIBDO] + EN.GIB_XP).br(0xD0, "e_n")
        a.label("e_wz").abs(0xAD, EN.WIZF).br(0xF0, "e_t").b(0xA9, EN.WIZ_XP).br(0xD0, "e_n")
        a.label("e_t").abs(0x4C, "e_sp")          # (owner 2026-12-09: the Darkernut Lynel, the blue Peahat: below)
    else:
        a.label("e_t").abs(0xB9, "table")
    a.label("e_n").b(0xBA).abs(0x9D, 0x0106).b(0x60)           # (the answer)
    a.label("xpd")                                              # XPD (FN_XPD): the digits
    draw(a)
    a.b(0x60)
    if enemies:
        a.label("e_sp").b(0xC0, EN.LYNEL).br(0xF0, "e_ly").b(0xC0, EN.PEAHAT).br(0xF0, "e_ph")
        a.b(0xC0, EN.POLS).br(0xF0, "e_pv")     # (owner 2026-12-11: the Darkernut Pols Voice)
        a.label("e_tt").abs(0xB9, "table").abs(0x4C, "e_n")
        a.label("e_ly").abs(0x20, "lvl").b(0xC9, SC.lv("lynel", EN.LYN_AT)).br(0x90, "e_tt")
        a.b(0xA9, EN.LYN_XP).abs(0x4C, "e_n")
        a.label("e_ph").abs(0x20, "lvl").b(0xC9, SC.lv("peahat", EN.PEA_AT)).br(0x90, "e_tt")
        a.b(0xA9, EN.PEA_XP).abs(0x4C, "e_n")
        a.label("e_pv").abs(0x20, "lvl").b(0xC9, SC.lv("pols", EN.POLS_AT)).br(0x90, "e_tt")
        a.b(0xA9, EN.POLS_XP).abs(0x4C, "e_n")
    from . import enemies2 as E2l
    E2l.lvl_code(a)                                             # (its own LVL, gambit.enemies2's)
    a.label("table").b(*[VALUES.get(t, 0) for t in range(TABLE_SIZE)])
    return a


def draw(a: Asm) -> None:
    """The digits added to the end of the game's tile buffer (X kept; A used). (owner 2026-12-10, a bug report: a red
    Lanmola's segments all die in one frame, each kill wrote the digits again - the buffer ran on past $0340, the
    object loop's slot, and the game froze) the buffer long already: not written (the next kill or room writes
    them; bank 4 has no room for more)."""
    a.b(0x8A, 0x48).abs(0xAE, 0x0301).b(0xE0, 0x30).br(0xB0, "dr_x")
    for k, v in enumerate((0x20, 0x8B, 0x04, ICON_TILE, 0x24)):                # PPU $208B, 4 tiles: XP, a space
        a.b(0xA9, v).abs(0x9D, 0x0302 + k)
    a.b(0xA9, 0x00).abs(0x8D, TMP).abs(0xAD, XP)
    a.label("tens").b(0xC9, 0x0A).br(0x90, "ones").b(0xE9, 0x0A).abs(0xEE, TMP).br(0xD0, "tens")
    a.label("ones").abs(0x9D, 0x0308).abs(0xAD, TMP).abs(0x9D, 0x0307)       # the digits
    a.b(0x8A, 0x18, 0x69, 0x07, 0xAA, 0xA9, 0xFF).abs(0x9D, 0x0302).abs(0x8E, 0x0301)   # the end, the length
    a.label("dr_x").b(0x68, 0xAA)


LAVOS_NAME = (0x15, 0x0A, 0x1F, 0x18, 0x1C, 0x24)          # "LAVOS " (the file's name: $0638)
LAVOS_BIT = 0x08                                            # the file's flags ($067B) bit 3: LAVOS's items given
LAVOS_ITEMS = ((0x0657, 3), (0x0658, 8), (0x065B, 2), (0x065C, 1), (0x0660, 1), (0x0665, 1))
# (owner 2026-12-02, for testing, temporary) a file named LAVOS starts with the magical sword, 8 bombs, the red
# candle, the recorder, the raft and the power bracelet (given at its first room or screen load; once a file)
# (owner 2026-12-04, alpha) GANNON!: 250 rupees, 16 hearts (full), the 8 triforces, the red ring, the recorder, the
# bow and silver arrows, the magical sword, the power bracelet, the raft, 8 bombs, the red candle and the wand
GANNON_NAME = (0x10, 0x0A, 0x17, 0x17, 0x18, 0x17, 0x29, 0x24)   # "GANNON! "
GANNON_ITEMS = ((0x066D, 250), (0x066F, 0xFF), (0x0670, 0xFF), (0x0671, 0xFF), (0x0662, 2), (0x065C, 1),
                (0x065A, 1), (0x0659, 2), (0x0657, 3), (0x0665, 1), (0x0660, 1), (0x0658, 8), (0x065B, 2),
                (0x065F, 1))
NAMES = ((LAVOS_NAME, LAVOS_ITEMS), (GANNON_NAME, GANNON_ITEMS))


def lavos_code(org: int) -> Asm:
    """(bank 5) the test names' items (NAMES), once a file (X kept)."""
    a = Asm(org)
    a.abs(0xAD, 0x067B).b(0x29, LAVOS_BIT).br(0xF0, "go").b(0x60)
    a.label("go").abs(0xAD, 0x067B).b(0x09, LAVOS_BIT).abs(0x8D, 0x067B).b(0x8A, 0x48)
    for k, (name, items) in enumerate(NAMES):
        a.b(0xA2, len(name) - 1)
        a.label(f"l{k}").abs(0xBD, 0x0638).abs(0xDD, f"n{k}").br(0xD0, f"p{k}").b(0xCA).br(0x10, f"l{k}")
        for at, v in items:
            a.b(0xA9, v).abs(0x8D, at)
        if (0x0662, 2) in items:        # (the red ring's tunic, as TakeItem sets it: the file's palette copy, the
            a.b(0xA6, 0x16).abs(0xAC, 0x0662).abs(0xB9, 0x7325).abs(0xBC, 0xEA0E)   #  room's; then its write)
            a.abs(0x99, 0x6804).abs(0x8D, 0x6B92).b(0xA9, 0x18, 0x85, 0x14)
        a.label(f"p{k}")
    a.b(0x68, 0xAA, 0x60)
    for k, (name, _) in enumerate(NAMES):
        a.label(f"n{k}").b(*name)
    return a


def room_code(org: int, xp: bool = True, prize: bool = False, lavos=None, unmark=None) -> Asm:
    """lavos: lavos_code's address (bank 5), or None; unmark: gambit.markers' UNMARK (X, Y kept), or None."""
    a = Asm(org)
    a.b(0xA9, 0x00, 0x85, 0xBF)                                 # the vanilla step
    if unmark:
        a.b(0x8A, 0x48, 0x98, 0x48).abs(0x20, unmark).b(0x68, 0xA8, 0x68, 0xAA)
    if lavos:
        a.abs(0x20, lavos)
    if prize:                                                   # (gambit.shrines: no prize here until gambit.deck's
        from .shrines import PRIZE, NO_PRIZE                    #  room routine, just after, says so)
        a.b(0xA9, NO_PRIZE).abs(0x8D, PRIZE)
    if RARE_ROOM[0]:                                            # (owner 2026-12-11: gambit.rare's RROOM, the rare
        from .rare import FN_RROOM                              #  one's shutter at its level)
        a.b(0x8A, 0x48, 0xA2, FN_RROOM).abs(0x20, RL.GATE).b(0x68, 0xAA)
    from . import omb as OB
    if OB.LAST:                                                 # (owner 2026-12-12: gambit.omb's OMIN, his room)
        a.b(0x8A, 0x48, 0xA2, OB.FN_OMIN).abs(0x20, RL.GATE).b(0x68, 0xAA)
    if xp:
        draw(a)
        a.b(0x8A, 0x48, 0xA2, RL.FN_LVDRAW).abs(0x20, RL.GATE).b(0x68, 0xAA)    # "LV-N" (gambit.relics' LVDRAW)
    a.b(0x60)
    return a


RARE_ROOM = [False]                     # (the build's: a rare seed's - RROOM each room loaded)


def room_hook(rom: bytearray, xp: bool = True, prize: bool = False, lavos: bool = True) -> None:
    """Bank 5 $B83A (every room and screen loaded, before its item) -> JSR ROOM: the XP digits drawn (leveling), the
    shrine prize forgotten (shrines: else a prize seen and left stays in RAM, and any later heart container Link
    takes, a level's or leveling's own, ends the visit as a triforce), LAVOS's items."""
    from .shrines import _alloc5
    tr = None
    if lavos:
        tr = _alloc5(rom, lavos_code).org
    from .markers import UNMARK
    room = _alloc5(rom, lambda org: room_code(org, xp, prize, tr, UNMARK.get(id(rom)))).org      # (bank 5's first region with room)
    R.expect(rom, R.off(5, ROOM_HOOK), ROOM_BYTES, "a room's item setup")
    rom[R.off(5, ROOM_HOOK):R.off(5, ROOM_HOOK) + 4] = bytes([0x20, room & 0xFF, room >> 8, 0xEA])


def _icon() -> bytes:
    lo, hi = bytearray(8), bytearray(8)
    for y, row in enumerate(ICON):
        for x, px in enumerate(row):
            c = 0 if px == "." else int(px)
            lo[y] |= (c & 1) << (7 - x)
            hi[y] |= (c >> 1) << (7 - x)
    return bytes(lo + hi)


def apply(rom: bytearray, enemies=None, prize: bool = False) -> None:
    def put(region, make):
        a = make(space.next_free(rom, region))
        assert space.alloc(rom, region, a.bytes()) == a.org
        return a.org
    kill = put("bank4", lambda org: kill_code(org, enemies))
    RL.extend9(rom, {FN_XPV: "xpv", FN_XPD: "xpd"}, lambda org: xpv_code(org, enemies))     # (owner 2026-12-08: bank 4's room)
    room_hook(rom, True, prize)
    R.expect(rom, R.off(7, KILL_HOOK), KILL_BYTES, "the death routine's kill count")
    rom[R.off(7, KILL_HOOK):R.off(7, KILL_HOOK) + 10] = bytes([0x20, kill & 0xFF, kill >> 8]) + b"\xEA" * 7
    # the status bar's template (bank 6: column 11 drawn down: the rupee, a blank, the key, the bomb icons): the icon
    # in the blank, so it comes back with the others when a level, cave or screen is drawn
    at = rom.find(HUD_COLUMN)
    assert at > 0 and rom.find(HUD_COLUMN, at + 1) < 0, "the status bar's icon column"
    rom[at + 4] = ICON_TILE
    t = COMMON_BG + 16 * ICON_TILE
    assert not any(rom[t:t + 16]), "the XP icon's tile is not blank"
    rom[t:t + 16] = _icon()


def hearts_to_potions(rom: bytearray, src: bytes, dset: str = "1q") -> int:
    """(owner 2026-12-03) Leveling on, Gambitomize off (no item deck): every heart container left as an item (the
    levels' rooms and cellars, the coast's, the Armos's: gambit.majors may have moved them) is a blue potion
    (leveling gives the containers). After the dungeon shuffle. Returns how many."""
    from . import dungeons as D, deck as DK, majors as MJ
    world = getattr(D, "LAST", None) if dset == "shapes" else D.parse(src)
    if dset != "shapes":
        D.prepare(world, dset)
    n = 0
    seen = set()
    for lv in world.levels:
        base = D.block_address(D.slots(dset)[0 if lv.level_num <= 6 else 1]) + 4 * 0x80
        cells = set(lv.room_nums) | {st.room_num for st in lv.block.staircases}
        for c in sorted(cells):
            if (base, c) in seen:
                continue
            seen.add((base, c))
            if rom[base + c] & 0x1F == DK.HEART_CONTAINER:
                rom[base + c] = rom[base + c] & 0xE0 | DK.BLUE_POTION
                n += 1
    for bank, at in ((4, MJ.ARMOS_HOOK), (5, MJ.COAST_HOOK)):
        o = R.off(bank, at)
        R.expect(rom, o, b"\xA9", "the Armos's / the coast's item (LDA #)")
        if rom[o + 1] == DK.HEART_CONTAINER:
            rom[o + 1] = DK.BLUE_POTION
            n += 1
    if rom[MJ.WS_ITEM] & 0x3F == DK.HEART_CONTAINER:   # (owner 2026-12-09: the white sword cave, a majors spot)
        rom[MJ.WS_ITEM] = rom[MJ.WS_ITEM] & 0xC0 | DK.BLUE_POTION
        n += 1
    return n
