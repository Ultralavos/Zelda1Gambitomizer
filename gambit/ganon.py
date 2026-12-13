"""Ganon's guards and his hard fight (owner 2026-12-04: Legend of Link's, on the New Enemies option; bank 8 through
gambit.relics' gate, as gambit.enemies2).

Guards (LoL's): from Link's Lv14 (owner 2026-12-04; was 16), Ganon calls up Level 9's strongest ordinary monster (by the XP
  table, from the monsters Level 9's rooms have: no bosses, Lanmolas, Patras, traps or Vires; a tie not a
  Wallmaster) in a cloud of smoke FIRST frames into the fight and every PERIOD after while fewer than MAX are alive.
  They drop nothing, and they die when he does.
The hard fight (LoL's): with the magical sword and the red ring, in Ganon's own room (its monster $3E), he fights
  alone (no guards), drawn in one pose (the front one, tiles $E0-$E7). Each sword hit that doesn't turn him brown
  sends him away (his health kept) after LEAVE frames and calls a helper into slot 1: a blue Lanmola pair (owner
  2026-12-05: not in a room Lanmolas are barred from, NSU and the rest of ZORA's; owner 2026-12-06: there five
  stand-ins in his colors, Darkernuts or Bomber Wizzrobes, the seed's 50/50: standin() - else the other, else Darkernut
  Lynels, the first whose tiles are in a dungeon set: pick_standin(); their set's tiles streamed), then
  the seed's second (owner 2026-12-04: Aquamentus or the three-headed Gleeok, 50/50: second()), and so on (Enemy Mix too, owner 2026-12-04: ZORA's groups keep the Lanmola's tiles at $9E-$A1 and its
  frames the game's; a helper waits until its tiles are all in). While it
  lives, and HOLD frames after it dies, he can't be hit and doesn't hurt Link (his fireballs still do). Out of his
  room (owner 2026-12-06: left, or a death: the continue starts at the level's entrance), the fight is forgotten (DRV
  clears HRM): back in, it starts over, his health full, the first helper first. Helpers give
  no XP and drop nothing, and don't count as kills.
  Their tiles: the room's sprite patterns don't have them; the driver sends them a tile a frame (the tile buffer,
  when it is free: 16 bytes), from copies in bank 8 (the Lanmola's 4 at $9E, Aquamentus' 20 at $C0: Ganon's one pose
  uses neither); anywhere else in Level 9 the level's own go back the same way ($9E-$A9 the level's enemy set, $C0-$DD
  Ganon's).

Hooks: Ganon's update (UpdateObject's $3E, bank 4: GAN to bank 8 each frame in his room, then his own); his
  collision check ($ACE9's JSR $AEE4: skipped while he can't be touched); the driver (gambit.enemies2's FRAME, ARMed:
  while GFLAG, DRV every frame); the death's kill count (gambit.enemies2's DEATH: a
  called-up monster drops nothing)."""
from . import rom as R
from .asm import Asm

FN_GAN = 0x18
GFLAG = 0x012B                          # 1: the driver runs (Level 9: the hard fight's room, or its tiles out)
HRM, HST, HTM, HCN = 0x012C, 0x012D, 0x012E, 0x012F   # the hard fight's room; 0 hittable, 1 helper, 2 hold, 3 leaving
GHP, GCNT, GKILL, CP, CM = 0x014C, 0x014D, 0x014E, 0x014F, 0x0150   # his health; the room's counts; the tiles
GROOM, TL, TH, SPT = 0x0151, 0x0152, 0x0153, 0x0154   # the guards' room, timer, kind
MK = 0x0110                             # per slot (12): a called-up monster / a helper
GANON, LANMOLA, AQUA = 0x3E, 0x3B, 0x3D
GLEEOK, GLEEOK_HEAD = 0x44, 0x46        # (owner 2026-12-04) the three-headed Gleeok (its heads: $46)
GLEEOK_TILES = ((0xC0, 0, 32), (0xEE, 46, 2))   # (its block's tiles: dest, first, count; BOSS_B's)
GUARDS_AT, FIRST, PERIOD, MAX = 13, 60, 580, 3   # (LVL: Link's level - 1; owner 2026-12-04: Lv14, was Lv16)
LEAVE, HOLD = 32, 30
DARKNUT, DK_COUNT = 0x0B, 5             # (owner 2026-12-06) Lanmolas barred: five stand-ins (standin()) in his colors
DK_SPOTS = ((0x30, 0x6D), (0xC0, 0x6D), (0x30, 0xBD), (0xC0, 0xBD), (0x40, 0xBD))   # (the fifth by a corner: the
                                                                                        #  middle is blocks in some)
SETS, SET_TILES = (0x9DBB, 0x987B, 0x9A9B), 34   # bank 3: the three dungeon enemy sets (tiles $9E-$BF)
DK_FIRST = 0x987B + 16 * (0xAC - 0x9E)  # (the game's red Darknut's first tile: set B's $AC)
WIZ_FIRST = 0x9A9B + 352                # (the game's Wizzrobes' first tile: set C's, ZORA's ENEMY_OBJECTS)
LYN_FIRST = 0x915B + 1024               # (the game's Lynels' first tile: the overworld's, ZORA's ENEMY_OBJECTS)
SI_FIRST = {"bomber": WIZ_FIRST, "darkernut": DK_FIRST, "lynel": LYN_FIRST}


def standin(seed) -> str:
    """(owner 2026-12-06) the seed's stand-in for the Lanmolas where his room bars them: five Darkernuts or five
    Bomber Wizzrobes, 50/50 (as second())."""
    import random
    return "bomber" if random.Random(f"gambitomizer {seed} ganon stand-in").random() < 0.5 else "darkernut"


def has_set(rom, src, first: int) -> bool:
    """(2026-12-09) The stand-in's tiles are in one of the dungeon enemy sets (Enemy Mix can deal it to the overworld's
    group alone: its frames then name the overworld's tiles, $CA-$DD and $F0-$FF, which the fight can't stream)."""
    want = _tiles(src, 3, first, 1)
    return any(_tiles(rom, 3, st + 16 * k, 1) == want for st in SETS for k in range(SET_TILES))


def pick_standin(rom, src, seed) -> str:
    """(2026-12-09: garbled Bomber Wizzrobes) The seed's stand-in (standin()), else the other, else (owner 2026-12-09)
    Darkernut Lynels: the first whose tiles are in a dungeon set (Enemy Mix); none: the seed's."""
    kind = standin(seed)
    other = "darkernut" if kind == "bomber" else "bomber"
    return next((k for k in (kind, other, "lynel") if has_set(rom, src, SI_FIRST[k])), kind)


def dk_set(rom, src, first: int = DK_FIRST) -> int:
    """(owner 2026-12-06) The dungeon enemy set the stand-in's tiles are in (first: its first tile in the game; Enemy
    Mix deals it into any one: its tiles copied whole, the frames renumbered for that set); the game's own without."""
    want = _tiles(src, 3, first, 1)
    for st in SETS:
        if any(_tiles(rom, 3, st + 16 * k, 1) == want for k in range(SET_TILES)):
            return st
    return max(st for st in SETS if st <= first)
NODROP = 0x5D                           # (a type the death code doesn't count: no XP, no drops)
FIND_EMPTY, SET_TYPE = 0xFEBB, 0xFEB3
SPOTS = ((0x30, 0x6D), (0xC0, 0x6D), (0x30, 0xBD), (0xC0, 0xBD))
PAL_NORMAL = (0x0F, 0x16, 0x2C, 0x3C)   # his sprite palette (3) as his own code sends it
HP = {LANMOLA: 0x20, GANON: 0xF0}
ATTR = {LANMOLA: 0x41, GANON: 0x81}
SKIP_AT, SKIP_BYTES = 0xACE9, bytes.fromhex("20e4ae")   # bank 4: Ganon's collision check
SET_B, BOSS_A, BOSS_B, BOSS_C = 0x9A9B, 0x9FDB, 0xA3DB, 0xA7DB   # bank 3: enemy set B (the Lanmola's), the boss
                                                                # blocks: Aquamentus', the Gleeok's, Ganon's


def second(seed) -> int:
    """(owner 2026-12-04) the seed's second helper: Aquamentus or the three-headed Gleeok, 50/50."""
    import random
    return GLEEOK if random.Random(f"gambitomizer {seed} ganon helper").random() < 0.5 else AQUA
def bad_layouts() -> bytes:
    """(owner 2026-12-05) ZORA's layouts Lanmolas are barred from (NSU among them), as a bitmap: 8 bytes, layout n
    at byte n >> 3, bit n & 7."""
    from zora.generate.shapes.tables import LANMOLA_BAD_LAYOUTS
    m = bytearray(8)
    for t in LANMOLA_BAD_LAYOUTS:
        m[int(t) >> 3] |= 1 << (int(t) & 7)
    return bytes(m)


LEVEL_SETS = 0x8000                     # bank 3: each level's enemy set (2 bytes a level)
UPDATE_TABLE = 0xFBB4
STRONG_EXCL = (0x12, 0x27)              # Vires never; Wallmasters last


def _tiles(rom, bank, addr, n) -> bytes:
    o = R.off(bank, addr)
    return bytes(rom[o:o + 16 * n])


# (owner 2026-12-07: garbled guards) Level 9's rooms share their room table with Levels 7 and 8, whose monsters'
# tiles (with Enemy Mix, other sprite groups) aren't loaded in Level 9: the guard is picked when the seed is built,
# from Level 9's own rooms (GUARD: its room numbers and the level set, gambit.build), as the game's scan ranked them
GUARD = {"rooms": None, "dset": "1q"}


def guard_kind(rom) -> int:
    """The strongest ordinary monster of Level 9's own rooms (rank_table; the game's scan: room $7F down, a strictly
    higher rank replaces), a red Wizzrobe when none; None when the rooms aren't known (the game's scan then)."""
    from . import dungeons as D
    if GUARD["rooms"] is None:
        return None
    base = D.block_address(D.slots(GUARD["dset"])[1])
    rank, best, kind = rank_table(), 0, 0
    for c in sorted(GUARD["rooms"], reverse=True):
        if rom[base + 3 * 0x80 + c] & 0x80:
            continue
        t = rom[base + 2 * 0x80 + c] & 0x3F
        if t < 0x31 and rank[t] > best:
            best, kind = rank[t], t
    return kind or 0x24


def rank_table() -> list:
    """A rank for each ordinary monster type below $31 (0: never a guard)."""
    from .leveling import VALUES
    from . import enemies as EN, enemies2 as E2
    v = {t: x & 0x7F for t, x in VALUES.items() if t < 0x31}
    for t, x in ((EN.RED, VALUES[EN.BLUE] + EN.BROWN_XP), (EN.GIBDO, VALUES[EN.GIBDO] + EN.GIB_XP),
                 (EN.WIZ, EN.WIZ_XP), (E2.GORIYA, E2.GOR_XP), (E2.RED_MOBLIN, E2.MOB_XP), (E2.KEESE, E2.KEESE_XP),
                 (E2.KEESE2, E2.KEESE_XP), (EN.OCT_SLOW, EN.OCT_XP), (EN.OCT_FAST, EN.OCT_XP)):
        v[t] = max(v.get(t, 0), x)
    out = [0] * 0x31
    for t, x in v.items():
        if t in (0x12,) or t == 0:
            continue
        out[t] = 2 * x + (0 if t == 0x27 else 1)            # (a tie: not a Wallmaster)
    return out


def tile_lists(rom, src: bytes, lanmola: bool, helper: int = AQUA, groups: bool = False,
               standin: str = "darkernut") -> tuple:
    """The fight's tiles' runs: (normal, hard, dark), each [(dest tile, data)]."""
    from . import enemies as E1
    si_tile = SI_FIRST[standin]
    lvl9 = rom[R.off(3, LEVEL_SETS + 18)] | rom[R.off(3, LEVEL_SETS + 19)] << 8
    normal = [(0x9E, _tiles(rom, 3, lvl9, 12)), (0xC0, _tiles(rom, 3, BOSS_C, 32))]
    if lanmola:                         # (owner 2026-12-06: the whole set back, the Darkernuts' set streamed over it)
        normal[0] = (0x9E, _tiles(rom, 3, lvl9, SET_TILES))
    if groups:
        second = []
    elif helper == GLEEOK:              # (its fireballs' two at $EE: Ganon's own back after)
        normal.append((0xEE, _tiles(rom, 3, BOSS_C + 16 * 46, 2)))
        second = [(d, _tiles(src, 3, BOSS_B + 16 * f, n)) for d, f, n in GLEEOK_TILES]
    else:
        second = [(0xC0, _tiles(src, 3, BOSS_A, 20))]
    hard = ([(0x9E, _tiles(src, 3, SET_B, 4))] if lanmola else []) + second
    dark = ([(0x9E, _tiles(rom, 3, dk_set(rom, src, si_tile), SET_TILES))] if lanmola else []) + second
    return normal, hard, dark


FN_GTILE = 0x40                         # (owner 2026-12-08: bank 9's GTILE - bank 8 full; past the gate's first 64)


def tiles9(org: int, rom, src: bytes, lanmola: bool, helper: int = AQUA, groups: bool = False,
           standin: str = "darkernut") -> Asm:
    """(owner 2026-12-08: from bank 8, full) GTILE (FN_GTILE, bank 9, DRV's): the buffer free, tile CP of list CM
    into it (its run: dest, count, data), CP on; the list done: CP $FF. The runs and the tiles' data."""
    normal, hard, dark = tile_lists(rom, src, lanmola, helper, groups, standin)
    a = Asm(org)
    a.label("gtile").abs(0xAD, BUF).br(0xF0, "Gd_go").b(0x60)                          # (the buffer busy)
    a.label("Gd_go").abs(0xAD, CP).b(0x85, 0x04).abs(0xAC, CM).abs(0xB9, "Gstart").b(0xA8)
    a.label("Gd_l").abs(0xB9, "Gruns").br(0xF0, "Gd_done")
    a.b(0xA5, 0x04).abs(0xD9, "runs1").br(0x90, "Gd_in")
    a.abs(0xF9, "runs1").b(0x85, 0x04, 0xC8, 0xC8, 0xC8, 0xC8).br(0xD0, "Gd_l")
    a.label("Gd_done").b(0xA9, 0xFF).abs(0x8D, CP).b(0x60)
    a.label("Gd_in").abs(0xB9, "Gruns").b(0x18, 0x65, 0x04, 0x85, 0x02)                 # $02 the tile
    a.abs(0xB9, "runs2").b(0x85, 0x00).abs(0xB9, "runs3").b(0x85, 0x01)
    a.b(0xA5, 0x04, 0x4A, 0x4A, 0x4A, 0x4A, 0x18, 0x65, 0x01, 0x85, 0x01)
    a.b(0xA5, 0x04, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x00, 0x85, 0x00).br(0x90, "Gd_nc").b(0xE6, 0x01)
    a.label("Gd_nc").b(0xA2, 0x00, 0xA5, 0x02, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x9D, BUF + 1)
    a.b(0xA5, 0x02, 0x0A, 0x0A, 0x0A, 0x0A).abs(0x9D, BUF + 2).b(0xA9, 0x10).abs(0x9D, BUF + 3).b(0xA0, 0x00)
    a.label("Gd_cp").b(0xB1, 0x00).abs(0x9D, BUF + 4).b(0xE8, 0xC8, 0xC0, 0x10).br(0xD0, "Gd_cp")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 4).b(0xA9, 0x13).abs(0x8D, BUF)
    a.abs(0xEE, CP).b(0x60)
    blobs, tab, starts = [], [], []
    for lst in (normal, hard, dark):
        starts.append(4 * len(tab))
        for d, data in lst:
            k = len(blobs)
            blobs.append(data)
            tab.append((d, len(data) // 16, f"Gtile{k}"))
        tab.append(None)
    a.label("Gstart").b(*starts)
    a.label("Gruns")
    for k, r in enumerate(tab):
        if r is None:
            a.b(0, 0, 0, 0)
        else:
            a.b(r[0], r[1]).out += [("lo", r[2]), ("hi", r[2])]
    a.labels["runs1"] = a.labels["Gruns"] + 1
    a.labels["runs2"] = a.labels["Gruns"] + 2
    a.labels["runs3"] = a.labels["Gruns"] + 3
    for k, data in enumerate(blobs):
        a.label(f"Gtile{k}").b(*data)
    return a


def code8(a, rom: bytearray, src: bytes, lanmola: bool, helper: int = AQUA, groups: bool = False,
          standin: str = "darkernut") -> None:
    """Into gambit.enemies2's bank 8 code (its LVL, ARM and FRAME: the driver DRV is called from FRAME). groups:
    gambit.bossgroups on - the helper's tiles are the levels' common block's (no streaming)."""
    from . import enemies2 as E2, enemies as E1, scaling as SC
    if standin == "bomber":             # (owner 2026-12-06: the seed's stand-in, Darkernuts or Bomber Wizzrobes)
        SI, si_flag, si_hp, si_first, si_dmg = E1.WIZ, E1.WIZF, SC.hp(E1.WIZ, E1.WIZ_HP), E1._wram(rom, E1.FRAMES + E1.WIZ + 1), None
        si_n, si_tile = 4, WIZ_FIRST
    elif standin == "lynel":            # (owner 2026-12-09: third, Darkernut Lynels - no flag: Link's level makes them)
        SI, si_flag, si_hp, si_first, si_dmg = E1.LYNEL, None, SC.hp(E1.LYNEL, E1.LYN_HP), E1._wram(rom, E1.FRAMES + E1.LYNEL + 1), E1.LYN_DMG
        si_n, si_tile = 4, LYN_FIRST
    else:
        SI, si_flag, si_hp, si_first, si_dmg = DARKNUT, E1.BRN, SC.hp(DARKNUT, E1.BROWN_HP), E1._wram(rom, E1.FRAMES + DARKNUT + 1), E1.BROWN_DMG
        si_n, si_tile = E1._wram(rom, E1.FRAMES + E1.BLUE + 1) - si_first, DK_FIRST
    # GAN (Ganon's update, E2.ESLOT his slot): the hard fight, else the guards
    a.label("gan").abs(0xAE, E2.ESLOT).abs(0x20, "Ghard").br(0x90, "Gguards").b(0x60)
    a.label("Gguards").abs(0x20, "lvl").b(0xC9, GUARDS_AT).br(0xB0, "Gg_on").b(0x60)
    a.label("Gg_on").b(0xA5, 0xEB).abs(0xCD, GROOM).br(0xF0, "Gg_same").abs(0x8D, GROOM)
    a.b(0xA9, FIRST & 0xFF).abs(0x8D, TL).b(0xA9, FIRST >> 8).abs(0x8D, TH)
    a.b(0xA9, 0x00, 0xA0, 0x0B)
    a.label("Gg_c0").abs(0x99, MK).b(0x88).br(0x10, "Gg_c0")
    # (his kind: the strongest of Level 9's rooms' monsters, ranked: the seed's - guard_kind - or, rooms unknown,
    # the room table's, once a visit)
    gk = guard_kind(rom)
    if gk is not None:                  # (the seed's: no scan, no rank table in bank 8)
        a.b(0xA9, gk)
    else:
        a.b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0F, 0xA0, 0x7F)
        a.label("Gg_k").abs(0xB9, 0x69FE).br(0x30, "Gg_kn").abs(0xB9, 0x697E).b(0x29, 0x3F, 0xC9, 0x31).br(0xB0, "Gg_kn")
        a.b(0xAA).abs(0xBD, "Grank").b(0xC5, 0x0F).br(0x90, "Gg_kn").br(0xF0, "Gg_kn").b(0x85, 0x0F, 0x86, 0x0E)
        a.label("Gg_kn").b(0x88).br(0x10, "Gg_k")
        a.b(0xA5, 0x0E).br(0xD0, "Gg_kk").b(0xA9, 0x24)                   # (none: a red Wizzrobe)
    a.label("Gg_kk").abs(0x8D, SPT).abs(0xAE, E2.ESLOT)
    a.label("Gg_same").abs(0xAD, 0x0445).b(0xC9, 0x02).br(0xD0, "Gg_r")                   # (phase 2: the fight)
    a.abs(0xBD, 0x042C).br(0xD0, "Gg_kill")                                               # (his dying count)
    a.b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("Gg_cl").abs(0xB9, MK).br(0xF0, "Gg_cn").abs(0xB9, 0x034F).abs(0xCD, SPT).br(0xF0, "Gg_al")
    a.b(0xA9, 0x00).abs(0x99, MK).br(0xF0, "Gg_cn")
    a.label("Gg_al").b(0xE6, 0x0E)
    a.label("Gg_cn").b(0x88).br(0xD0, "Gg_cl")
    a.b(0xA5, 0x0E, 0xC9, MAX).br(0xB0, "Gg_r")
    a.abs(0xAD, TL).br(0xD0, "Gg_dl").abs(0xCE, TH)
    a.label("Gg_dl").abs(0xCE, TL).abs(0xAD, TL).abs(0x0D, TH).br(0xD0, "Gg_r")
    a.b(0xA9, PERIOD & 0xFF).abs(0x8D, TL).b(0xA9, PERIOD >> 8).abs(0x8D, TH)
    a.abs(0x20, FIND_EMPTY).br(0xF0, "Gg_r")
    a.b(0x8A, 0x48, 0x98, 0xAA).abs(0xAD, SPT).abs(0x20, SET_TYPE)
    a.b(0xA5, 0x18, 0x29, 0x03, 0xA8).abs(0xB9, "Gsx").b(0x95, 0x70).abs(0xB9, "Gsy").b(0x95, 0x84)
    a.b(0xA9, 0x01).abs(0x9D, 0x0405).abs(0x9D, MK).b(0xA9, 0xFF).abs(0x9D, 0x0492)
    a.b(0x68, 0xAA)
    a.label("Gg_r").b(0x60)
    a.label("Gg_kill").b(0xA0, 0x0B)
    a.label("Gg_kl").abs(0xB9, MK).br(0xF0, "Gg_kn2").abs(0xB9, 0x034F).abs(0xCD, SPT).br(0xD0, "Gg_kn2")
    a.abs(0xB9, 0x0405).b(0x29, 0x10).br(0xD0, "Gg_kn2").b(0xA9, 0x11).abs(0x99, 0x0405)
    a.label("Gg_kn2").b(0x88).br(0xD0, "Gg_kl").b(0x60)
    a.label("Gbad").b(*bad_layouts())
    a.label("Gbit").b(*[1 << i for i in range(8)])
    a.label("Gsx").b(*[x for x, _ in SPOTS])
    a.label("Gsy").b(*[y for _, y in SPOTS])
    if gk is None:
        a.label("Grank").b(*rank_table())
    # HARD (X Ganon): C set in the hard fight (no guards); a hit that doesn't turn him brown starts his leaving
    a.label("Ghard").abs(0xAD, E2.SWORD).b(0xC9, 0x03).br(0xD0, "Gh_no").abs(0xAD, E2.RING).b(0xC9, 0x02).br(0xD0, "Gh_no")
    a.b(0xA4, 0xEB).abs(0xB9, 0x69FE).br(0x30, "Gh_no")
    a.abs(0xB9, 0x697E).b(0x29, 0x3F, 0xC9, GANON).br(0xD0, "Gh_no")
    a.b(0xA5, 0xEB).abs(0xCD, HRM).br(0xD0, "Gh_new")
    a.abs(0xAD, GHP).abs(0xDD, 0x0485).br(0xB0, "Gh_same")                            # (owner 2026-12-06: his health
    a.b(0xA5, 0xEB)                                                                   #  over GHP: the game made him
    a.label("Gh_new").abs(0x8D, HRM)                                                  #  anew - Up+A, a reset: a new
                                                                                      #  visit too)
    a.b(0xA9, 0xF0).abs(0x8D, GHP).b(0xA9, 0x00).abs(0x8D, HST).abs(0x8D, HCN).b(0xA0, 0x0B)
    a.label("Gh_c0").abs(0x99, MK).b(0x88).br(0x10, "Gh_c0")
    a.label("Gh_same").abs(0x20, "arm").b(0xA9, 0x01).abs(0x8D, GFLAG).b(0xA5, 0xEB).abs(0x8D, GROOM)
    a.b(0xA9, 0x04).abs(0x9D, 0x046B)                                                 # (one pose)
    a.abs(0xAD, HST).br(0xD0, "Gh_ok").abs(0xAD, 0x0445).b(0xC9, 0x02).br(0xD0, "Gh_ok")
    a.abs(0xBD, 0x042C).br(0xD0, "Gh_ok").b(0xB5, 0xAC).br(0xD0, "Gh_ok")
    a.abs(0xBD, 0x0485).abs(0xCD, GHP).abs(0x8D, GHP).br(0xB0, "Gh_ok")
    a.b(0xA9, LEAVE).abs(0x8D, HTM).b(0xA9, 0x03).abs(0x8D, HST)
    a.label("Gh_ok").b(0x38, 0x60)
    a.label("Gh_no").b(0x18, 0x60)
    # DRV (every frame while GFLAG): out of Level 9 all done; the tiles (the hard ones in the fight's room, else
    # the level's own), and in the fight's room the fight
    a.label("drv").b(0xA5, 0x10, 0xC9, 0x09).br(0xF0, "Gd9")
    a.b(0xA9, 0x00).abs(0x8D, GFLAG).abs(0x8D, HRM).abs(0x8D, CM).b(0xA9, 0xFF).abs(0x8D, CP).b(0x60)
    a.label("Gd9").b(0xA0, 0x00).abs(0xAD, HRM).br(0xF0, "Gd_d").b(0xC5, 0xEB).br(0xD0, "Gd_out")
    a.abs(0xAD, 0x0350).b(0xC9, GANON).br(0xD0, "Gd_hp")   # (2026-12-08: a helper in slot 1 - the Gleeok's necks
    a.abs(0xAD, 0x0445).b(0xC9, 0x02).br(0xD0, "Gd_d")       #  use $0445 - the fight goes on; owner 2026-12-07:
    a.label("Gd_hp").abs(0x20, "Gbar").br(0xF0, "Gd_1").b(0xA0, 0x02).br(0xD0, "Gd_d")   #  Ganon's entrance, his own tiles
                                                                                      #  yet; list 2: the stand-ins')
    a.label("Gd_1").b(0xA0, 0x01).br(0xD0, "Gd_d")
    # (owner 2026-12-06) out of the fight's room (left, or a death: the continue starts at the level's entrance):
    # the fight forgotten, so it starts over (full health, the first helper) as he comes back
    a.label("Gd_out").b(0xA9, 0x00).abs(0x8D, HRM)
    a.label("Gd_d").b(0x98).abs(0xCD, CM).br(0xF0, "Gd_s").abs(0x8D, CM).b(0xA9, 0x00).abs(0x8D, CP)
    a.label("Gd_s").b(0xC0, 0x00).br(0xF0, "Gd_t").abs(0x20, "Ghframe")
    a.label("Gd_t").abs(0xAD, CP).b(0xC9, 0xFF).br(0xD0, "Gd_go")
    a.abs(0xAD, CM).br(0xD0, "Gd_r").b(0xA9, 0x00).abs(0x8D, GFLAG)                   # (the level's own back: done)
    a.label("Gd_r").b(0x60)
    from .relics import TO9
    a.label("Gd_go").b(0xA2, FN_GTILE).abs(0x4C, TO9)                                 # (bank 9's GTILE: the tile)
    # HFRAME (the fight's room, every frame): helpers marked (a dying one: no XP, not counted); the states
    a.label("Ghframe").b(0xA0, 0x0B)
    a.label("Gh_m").abs(0xB9, 0x034F).b(0xC9, LANMOLA).br(0xF0, "Gh_my").b(0xC9, helper).br(0xF0, "Gh_my")
    a.b(0xC9, GLEEOK_HEAD).br(0xF0, "Gh_my").b(0xC9, SI).br(0xD0, "Gh_mn")   # (the Gleeok's heads, the stand-ins)
    a.label("Gh_my").b(0xA9, 0x01).abs(0x99, MK).abs(0xB9, 0x0405).b(0x29, 0x10).br(0xF0, "Gh_mn")
    a.b(0xA9, NODROP).abs(0x99, 0x034F)
    a.label("Gh_mn").b(0x88).br(0xD0, "Gh_m")
    a.abs(0xAD, HST).b(0xC9, 0x03).br(0xF0, "Gf_lv").b(0xC9, 0x01).br(0xF0, "Gf_al").b(0xC9, 0x02).br(0xD0, "Gf_r")
    a.abs(0xCE, HTM).br(0xD0, "Gf_r").b(0xA9, 0x00).abs(0x8D, HST).abs(0xAD, GKILL).abs(0x8D, 0x034F)
    a.label("Gf_r").b(0x60)
    a.label("Gf_lv").abs(0xAD, CP).b(0xC9, 0xFF).br(0xD0, "Gf_r")      # (owner 2026-12-04: its tiles all in first)
    a.abs(0xCE, HTM).br(0xD0, "Gf_r")
    a.abs(0xAD, 0x034F).abs(0x8D, GKILL).abs(0xAD, 0x034E).abs(0x8D, GCNT)
    if lanmola:                         # (owner 2026-12-05: never in a room Lanmolas are barred from: NSU and the
        a.abs(0xAD, HCN).b(0x4A).br(0xB0, "Gf_h")                      #  rest of ZORA's LANMOLA_BAD_LAYOUTS: five
        a.abs(0x20, "Gbar").br(0xF0, "Gf_ln").b(0xA9, SI).br(0xD0, "Gf_t")   #  Darkernuts or Bombers, his colors)
        a.label("Gf_ln").b(0xA9, LANMOLA).br(0xD0, "Gf_t")
    a.label("Gf_h").b(0xA9, helper)
    a.label("Gf_t").abs(0x20, "Gsp").b(0xA9, 0x01).abs(0x8D, MK + 1).abs(0xEE, HCN).abs(0x8D, HST).b(0x60)
    a.label("Gf_al").abs(0xAD, HTM).br(0xD0, "Gf_a0").abs(0xAD, 0x0350).b(0xC9, SI).br(0xD0, "Gf_a1")
    a.abs(0xAD, 0x0406).br(0xD0, "Gf_a0").abs(0x20, "Gdk").br(0xF0, "Gf_a2")         # (Gdk: Z set)
    a.label("Gf_a1").b(0xC9, helper).br(0xD0, "Gf_a0").abs(0xAD, 0x0406).br(0xD0, "Gf_a0")
    a.label("Gf_a2").abs(0xEE, HTM).abs(0x20, "Gf_pal")
    a.label("Gf_a0").b(0xA0, 0x0B)
    a.label("Gf_l").abs(0xB9, MK).br(0xF0, "Gf_n").abs(0xB9, 0x034F).br(0xD0, "Gf_r")
    a.label("Gf_n").b(0x88).br(0xD0, "Gf_l")
    a.b(0xA9, GANON).abs(0x20, "Gsp")
    a.b(0xA9, 0x02).abs(0x8D, 0x0445).abs(0xAD, GHP).abs(0x9D, 0x0485)
    a.b(0xA9, 0x00, 0x95, 0xAC).abs(0x9D, 0x042C).abs(0x9D, 0x04F0).b(0xA9, 0x01, 0x95, 0x28)
    a.abs(0xAD, GCNT).abs(0x8D, 0x034E).abs(0xAD, GKILL).abs(0x8D, 0x034F)
    a.b(0xA9, 0x00, 0xA0, 0x0B)
    a.label("Gf_mc").abs(0x99, MK).b(0x88).br(0x10, "Gf_mc")
    a.b(0xA9, 0xF8, 0xA0, 0x00)
    a.label("Gf_oam").b(0x99, 0x00, 0x02, 0xC8, 0xC8, 0xC8, 0xC8).br(0xD0, "Gf_oam")
    a.abs(0x20, "Gf_pal")
    a.b(0xA9, HOLD).abs(0x8D, HTM).b(0xA9, 0x02).abs(0x8D, HST).b(0x60)
    # SP: A = a type into slot 1 (Aquamentus: called up, its own set-up; the Lanmola: set up here, as bank 4 $A8E4
    # does, a pair along the bottom; Ganon: no set-up)
    a.label("Gsp").b(0xA2, 0x01, 0xC9, LANMOLA).br(0xF0, "Gsp_l").b(0xC9, SI).br(0xD0, "Gsp_n").abs(0x4C, "Gsp_d")
    a.label("Gsp_n").b(0xC9, GANON).br(0xD0, "Gsp_t").abs(0x4C, "Gsp_g")
    a.label("Gsp_t")
    a.abs(0x4C, SET_TYPE)
    a.label("Gsp_l").abs(0x20, SET_TYPE).b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA9, HP[LANMOLA]).abs(0x9D, 0x0485)
    a.b(0xA9, ATTR[LANMOLA]).abs(0x9D, 0x04BF)
    a.b(0xA0, 0x09)                                                      # (bank 4 $A8E4's set-up)
    a.label("Gsp_s").b(0xA9, 0x40).abs(0x99, 0x0071).b(0xA9, 0x8D).abs(0x99, 0x0085).b(0xA9, 0x00).abs(0x99, 0x0099)
    a.abs(0x99, 0x0406).abs(0x99, 0x0493).abs(0xAD, 0x04C0).abs(0x99, 0x04C0).abs(0xAD, 0x0486).abs(0x99, 0x0486)
    a.abs(0xAD, 0x0350).abs(0x99, 0x0350).b(0x88).br(0x10, "Gsp_s")
    a.b(0xA9, 0x08, 0x85, 0x9D).abs(0x8D, 0x0385).b(0x85, 0xA2).abs(0x8D, 0x038A)
    a.abs(0xAD, 0x0350).abs(0x8D, 0x04E7).b(0x38, 0xE9, 0x39).abs(0x8D, 0x04E6).b(0xA9, 0x08).abs(0x8D, 0x034E)
    a.b(0xA0, 0x09)
    a.label("Gsp_ll").abs(0xB9, "Glx").abs(0x99, 0x0071).b(0xA9, 0xBD).abs(0x99, 0x0085).b(0xA9, 0x01)
    a.abs(0x99, 0x0099).b(0x88).br(0x10, "Gsp_ll").b(0x60)
    a.label("Glx").b(0xA4, 0xAC, 0xB4, 0xBC, 0xC2, 0x44, 0x4C, 0x54, 0x5C, 0x62)
    a.label("Gsp_g").abs(0x20, SET_TYPE).b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA9, 0xFA).abs(0x9D, 0x04B2)
    a.b(0xA9, ATTR[GANON]).abs(0x9D, 0x04BF).b(0xA9, 0x00).abs(0x9D, 0x0492).b(0x60)
    # SP_D (owner 2026-12-06): five Darknuts in clouds of smoke (as his guards), slots 5-1
    a.label("Gsp_d").b(0xA2, DK_COUNT)
    a.label("Gsd_l").b(0xA9, SI).abs(0x20, SET_TYPE).abs(0xBD, "Gdx").b(0x95, 0x70).abs(0xBD, "Gdy").b(0x95, 0x84)
    a.b(0xA9, 0x01).abs(0x9D, 0x0405).abs(0x9D, MK).b(0xA9, 0xFF).abs(0x9D, 0x0492).b(0xCA).br(0xD0, "Gsd_l")
    a.b(0xA9, DK_COUNT).abs(0x8D, 0x034E).b(0x60)
    a.label("Gdx").b(0, *[x for x, _ in DK_SPOTS])
    a.label("Gdy").b(0, *[y for _, y in DK_SPOTS])
    # DK (once they're made): Darkernuts whatever Link's level (gambit.enemies' own: health, damage, palette 3), his
    # colors after (Gf_pal); Z set on return
    a.label("Gdk")
    if si_flag is not None:
        a.b(0xA9, 0x01).abs(0x8D, si_flag)
    if si_dmg is not None:
        a.b(0xA9, si_dmg).abs(0x8D, E1.DMG + SI)
    a.b(0xA2, DK_COUNT)
    a.label("Gdk_h").abs(0xBD, 0x034F).b(0xC9, SI).br(0xD0, "Gdk_n").b(0xA9, si_hp).abs(0x9D, 0x0485)
    a.label("Gdk_n").b(0xCA).br(0xD0, "Gdk_h").b(0xA2, si_n - 1)
    a.label("Gdk_p").abs(0xBD, E1.PALT + si_first).b(0x09, 0x03).abs(0x9D, E1.PALT + si_first).b(0xCA).br(0x10, "Gdk_p")
    a.b(0xA9, 0x00, 0x60)
    # BAR (owner 2026-12-05): A nonzero (Z clear) when this room's layout bars Lanmolas; Y and $00 used
    a.label("Gbar").b(0xA4, 0xEB).abs(0xB9, 0x69FE).b(0x29, 0x3F, 0x48, 0x4A, 0x4A, 0x4A, 0xA8)
    a.abs(0xB9, "Gbad").b(0x85, 0x00, 0x68, 0x29, 0x07, 0xA8).abs(0xB9, "Gbit").b(0x25, 0x00, 0x60)
    # F_PAL: his colors into sprite palette 3
    a.label("Gf_pal").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1C, 0x04) + PAL_NORMAL + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x07).abs(0x8D, BUF).b(0x60)


BUF = 0x0301


def bank4_stubs(org: int, old_update: int) -> Asm:
    from . import enemies2 as E2
    from .relics import GATE
    a = Asm(org)
    a.label("gan").abs(0x8E, E2.ESLOT).b(0xA2, FN_GAN).abs(0x20, GATE).abs(0xAE, E2.ESLOT).abs(0x4C, old_update)
    a.label("skip").abs(0xAD, HST).br(0xF0, "go").b(0xA5, 0xEB).abs(0xCD, HRM).br(0xD0, "go").b(0x60)
    a.label("go").abs(0x4C, 0xAEE4)
    return a


# (owner 2026-12-04) the Triforce of Power: his shutters start opening the first frame of Link's fanfare, and are
# drawn through it. The game opens them only once the fanfare is over (its end sets $0672, which his room's trigger,
# LAST_BOSS, waits for), and through the fanfare the NMI sends its palette record ($14) every frame, so the tile
# buffer (a door's tiles) never goes. Bank 1: the fanfare's frame ($A185: LDY #$18 / LDA $28 ... STY $14, while its
# timer runs) becomes JMP TOPHOLD: bank 8's TOP8 (through gambit.relics' gate; bank 1 is full) sets the room's
# open-shutters request ($04CE: the game's own opener, bank 5 $8AAD, opens them one at a time and clears it when
# none is left) and the door animation's wait ($27) to 0, and picks the record: the tile buffer (0) while it holds
# something, else the fanfare's palette as the game picks it; then the game's own STY $14 (which Reduce Flashing
# takes out).
FN_TOP = 0x1C
TOP_HOLD, TOP_HOLD_BYTES = 0xA185, bytes.fromhex("a018a528")
TOP_STY = 0xA193                        # (STY $14 / RTS)
OPEN_REQ = 0x04CE
DOOR_WAIT = 0x27
TOP_REGIONS = ("bank1", "bank1b", "bank1c", "bank1d", "bank1e", "q01", "q07", "q0a", "fixed")   # (q0a: after the hints)


def top_bank8(rom: bytearray) -> None:
    """Before gambit.relics.install: TOP8 in bank 8."""
    from . import relics as RL
    from .enemies2 import RES

    def make(org):
        a = Asm(org)
        a.label("top8").b(0xA9, 0x01).abs(0x8D, OPEN_REQ).b(0xA9, 0x00, 0x85, DOOR_WAIT).abs(0xAD, 0x0302)
        a.b(0xC9, 0xFF).br(0xD0, "t8_z").b(0xA5, 0x28, 0x29, 0x07, 0xC9, 0x04, 0xA9, 0x18).br(0x90, "t8_s")
        a.b(0xA9, 0x78)
        a.label("t8_s").b(0xA8, 0x60)                  # (Y: the gate keeps it - the bank switch is A's only)
        a.label("t8_z").b(0xA0, 0x00, 0x60)
        return a
    RL.extend(rom, {FN_TOP: "top8"}, make)


def top_shutters(rom: bytearray) -> None:
    """After gambit.relics.install: the fanfare's hook in bank 1."""
    from . import space
    from .relics import GATE
    from .enemies2 import RES
    b1 = lambda x: R.off(1, x)
    R.expect(rom, b1(TOP_HOLD), TOP_HOLD_BYTES, "the Triforce of Power's fanfare")
    stub = Asm(0)
    stub.label("hold").b(0xA2, FN_TOP).abs(0x20, GATE).abs(0x4C, TOP_STY)   # (owner 2026-12-08: TOP8 answers in
                                                                           #  Y - 8 bytes, the fixed bank's room)
    h = space.best_fit(rom, TOP_REGIONS, {"hold": stub.bytes()}, spare=("fixed",))["hold"]   # (owner 2026-12-10:
                                                                           #  the fixed bank's room last: gambit.stats')
    rom[b1(TOP_HOLD):b1(TOP_HOLD) + 4] = bytes([0x4C, h & 0xFF, h >> 8, 0xEA])
