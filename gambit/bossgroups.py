"""Boss Mix (owner 2026-12-05: on / off / random; one option for ZORA's Randomize Boss Groups (B40) and Shuffle
Bosses (B34)), done in Gambit's own build.

The boss families (Dodongos, Gleeoks, Aquamentus, Gohmas, Manhandla, Digdoggers, Patras) are dealt into the boss
pattern blocks (A: levels 1, 2, 5, 7; B: 3, 4, 6, 8; C: 9) and a common block, their tiles copied in and their frames
renumbered (ZORA's packing: zora.generate.steps.randomize_boss_groups' pack_bosses), and every boss room - the
levels' and the shrines' guardians - redrawn from its block's bosses and the common one, never on a layout its
boss can't have (zora's boss_barred). Gambit's rules (owner 2026-12-05):
  - Level 9 (block C) stays as it is (owner 2026-12-05): its rooms untouched, Patra and Ganon; the common block's boss is the seed's Ganon helper (gambit.ganon.second:
    Aquamentus or the 3-headed Gleeok), so its tiles are in Level 9 (no streaming in the hard fight: gambit.ganon);
  - the common block is loaded in the levels only: background patterns $30-$53 (36 tiles, the overworld markers'
    there) take its tiles as a level loads, and the markers' come back as the overworld loads (bank 3 $805E: LOAD);
    a boss in it is drawn from the background table (an 8x16 sprite's odd tile);
  - Gambitomize off: Levels 1 and 2 never get a boss whose item (bow: Gohmas, recorder: Digdoggers, wand: Gleeoks) is
    in the level (ZORA's rule for its planted items; the Major Item Shuffle's walk checks the rest);
  - Gambitomize on: no item rule (every item can be had anywhere).
Each of Levels 1-8 then draws which block it loads (ZORA's Shuffle Bosses, PS-BOSS-01's odds: with w = 4, 4, 8, 8,
9, 9, 27, 27 for levels 1-8, A and B each w/(2w+1), C - Patra's - 1/(2w+1)); Level 9 keeps C, and the shrines keep their own
boss sets (owner 2026-12-05; a shrine's guardian is still drawn from its set's new bosses). The draw is written to
bank 3's boss-set pointers ($8014, the level's entry; the shrines' getter reads it for a level).
Blocks A and B take 64 tiles each, C Patra's 8, the common 36 (Dodongos 36, Gleeoks 34, Aquamentus 20, Gohmas 16,
Manhandla 14, Digdoggers 8, Patras 8): the five others are dealt into A and B at random as they fit."""
import random

from . import rom as R, space
from .asm import Asm

COMMON = 3                              # (zora's OVERWORLD block number: here the levels' common block)
FIRST, COUNT = 0x30, 36                 # background patterns $30-$53
COMMON_BG = 0x878F                      # (file) CommonBackgroundPatterns tile 0
PPU = 0x1000 + 16 * FIRST
LOAD_AT, LOAD_BYTES = 0x805E, bytes.fromhex("a9008d1d0560")   # bank 3: the level's patterns' end (LDA #0 / STA / RTS)
LEVEL_BLOCK = {1: 0, 2: 0, 5: 0, 7: 0, 3: 1, 4: 1, 6: 1, 8: 1, 9: 2}   # (vanilla)
TIER_WEIGHT = {1: 4, 2: 4, 3: 8, 4: 8, 5: 9, 6: 9, 7: 27, 8: 27}      # (ZORA's BOSS_TIER_WEIGHT)
BLOCK_PTR = (0x9FDB, 0xA3DB, 0xA7DB)    # bank 3: the boss pattern blocks A, B, C
BOSS_SETS_AT = 0x8014                   # bank 3: the boss-set pointers (0 the overworld, 1-9 the levels)
SET_BLOCK = {"A": 0, "B": 1, "C": 2}
FREE = {0: 64, 1: 64}
BEATEN_BY = {"RECORDER": ("SINGLE_DIGDOGGER", "TRIPLE_DIGDOGGER"), "BOW": ("BLUE_GOHMA", "RED_GOHMA"),
             "WAND": ("GLEEOK_1", "GLEEOK_2", "GLEEOK_3", "GLEEOK_4")}


def deal(seed, helper: int):
    """The seed's deal (zora's BossDeal): the helper ($3D Aquamentus or $42 the Gleeok) the common block's, Patra C's."""
    from . import dungeons as _D        # noqa: F401 (ZORA on the path)
    import zora.generate.steps.randomize_boss_groups as RBG
    E = RBG.E
    special = E.AQUAMENTUS if helper == 0x3D else E.GLEEOK_2
    rng = random.Random(f"gambitomizer {seed} boss groups")
    rest = [b for b in RBG.BOSS_ORDER if b not in (special, E.PATRA_1)]
    while True:
        free, blocks = dict(FREE), {0: [], 1: [], 2: [E.PATRA_1], COMMON: [special]}
        for b in rest:
            fits = [k for k in (0, 1) if RBG.BOSSES[b].cost <= free[k]]
            if not fits:
                break
            k = rng.choice(fits)
            free[k] -= RBG.BOSSES[b].cost
            blocks[k].append(b)
        else:
            return RBG.BossDeal(special, blocks)


MIN_PLACES = 3                          # (owner 2026-12-05) each block in at least 3 of Levels 1-8 and the shrines


def tiers(seed, shrine_sets=()) -> dict:
    """Each level's block (ZORA's Shuffle Bosses draw: tier = r mod (2w+1) div w); then, while a block (A, B, C) is in
    fewer than MIN_PLACES of Levels 1-8 and the shrines (shrine_sets: their "A"/"B"/"C"), a level of a block with
    places to spare is moved to it at random. Shrines off (8 places), C's minimum is 2. Level 9 keeps C."""
    rng = random.Random(f"gambitomizer {seed} boss tiers")
    base = [SET_BLOCK[s] for s in shrine_sets]
    t = {lv: rng.randrange(2 * w + 1) // w for lv, w in sorted(TIER_WEIGHT.items())}
    need = {0: MIN_PLACES, 1: MIN_PLACES, 2: min(MIN_PLACES, len(base) + 8 - 2 * MIN_PLACES)}
    count = lambda k: base.count(k) + list(t.values()).count(k)
    for k in (2, 0, 1):
        while count(k) < need[k]:
            spare = [lv for lv, j in t.items() if j != k and count(j) > need[j]]
            t[rng.choice(spare)] = k
    t[9] = 2
    return t


def set_tiers(out: bytearray, t: dict) -> None:
    """The levels' boss-set pointers (bank 3 $8014)."""
    for lv, k in t.items():
        o = R.off(3, BOSS_SETS_AT) + 2 * lv
        assert out[o + 1] in (0x9F, 0xA3, 0xA7), hex(o)
        out[o], out[o + 1] = BLOCK_PTR[k] & 0xFF, BLOCK_PTR[k] >> 8


def _pick(bd, block, room, rng, barred=()):
    from zora.generate.shapes.bosses import boss_barred
    choices = [v for v in bd.widened(block) if v.name not in barred]
    for _ in range(200):
        p = rng.choice(choices)
        if not boss_barred(int(room.room_type), room.movable_block, p.value):
            return p
    return None


def redraw_levels(world, bd, t, seed, gambitomize: bool) -> int:
    """Every level's boss rooms (a boss of the old groups) redrawn from its block (t: tiers()); returns the count."""
    import zora.generate.steps.randomize_boss_groups as RBG
    from zora.model.rooms import EnemyInfo
    rng = random.Random(f"gambitomizer {seed} boss rooms")
    n = 0
    for lv in world.levels:
        if lv.level_num == 9:           # (owner 2026-12-05: Level 9 stays as it is)
            continue
        block = t[lv.level_num]
        barred = set()
        if not gambitomize and lv.level_num in (1, 2):
            items = {lv.block.room(c).item_info.item.name for c in lv.room_nums}
            barred = {e for it, es in BEATEN_BY.items() if it in items for e in es}
        for c in sorted(lv.room_nums):
            room = lv.block.room(c)
            if room.enemy.value not in RBG.OLD_BOSS_GROUPS:
                continue
            p = _pick(bd, block, room, rng, barred)
            if p is not None:
                room.enemy_info = EnemyInfo(p)
                n += 1
            else:                       # (2026-12-08) no boss of the block fits the room's layout: its old boss
                own = [lv.block.room(x).enemy_info for x in sorted(lv.room_nums)    #  isn't loaded here, so one
                       if lv.block.room(x).enemy.value not in RBG.OLD_BOSS_GROUPS   #  of the level's own enemies
                       and lv.block.room(x).enemy.value != 0]                       #  instead (the room keeps
                if own:                                                             #  its item)
                    room.enemy_info = rng.choice(own)
    n += extras(world, bd, t, seed, gambitomize)
    shutters(world, seed)
    return n


# (owner 2026-12-07) Boss Mix: the seed's extra bosses - up to 2 in each of Levels 1-4, up to 3 in each of 5-9 - over
# ordinary monster rooms (not the entrance, a staircase, Zelda's, Ganon's, the Triforce's, a person's, a ringleader's),
# from the level's block (Level 9: Patra and the common block's), on layouts they can have.
EXTRA = {1: 2, 2: 2, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 3, 9: 3}
NOT_ORDINARY = ("TRAP", "FLAME", "BEAST", "KIDNAP", "MOLDORM", "LANMOLA", "PATRA", "GLEEOK", "GOHMA", "DIGDOGGER",
                "DODONGO", "AQUAMENTUS", "MANHANDLA", "ELDER", "MUGGER", "BOMB_UPGRADER", "HUNGRY", "RUPEE",
                "GANON", "ZELDA", "NOTHING")


def ordinary(room) -> bool:
    from zora.model.enums import RoomAction, RoomType
    name = room.enemy.name
    return (room.enemy.value != 0 and not room.is_person and not any(k in name for k in NOT_ORDINARY)
            and room.room_action != RoomAction.RINGLEADER
            and room.room_type not in (RoomType.ENTRANCE_ROOM, RoomType.TRANSPORT_STAIRCASE, RoomType.ITEM_STAIRCASE,
                                       RoomType.ZELDA_ROOM, RoomType.GANON_ROOM, RoomType.TRIFORCE_ROOM,
                                       RoomType.NARROW_STAIR_ROOM, RoomType.BLACK_ROOM))


LAST_EXTRA = {}                         # ({level: [cells]}: the last build's extra bosses, for tests)


def extras(world, bd, t, seed, gambitomize: bool) -> int:
    from zora.model.rooms import EnemyInfo
    rng = random.Random(f"gambitomizer {seed} extra bosses")
    LAST_EXTRA.clear()
    n = 0
    for lv in world.levels:
        k = rng.randint(0, EXTRA[lv.level_num])
        barred = set()
        if not gambitomize and lv.level_num in (1, 2):
            items = {lv.block.room(c).item_info.item.name for c in lv.room_nums}
            barred = {e for it, es in BEATEN_BY.items() if it in items for e in es}
        cells = [c for c in sorted(lv.room_nums) if c != lv.entrance_room and ordinary(lv.block.room(c))]
        rng.shuffle(cells)
        for c in cells:
            if k <= 0:
                break
            room = lv.block.room(c)
            p = _pick(bd, 2 if lv.level_num == 9 else t[lv.level_num], room, rng, barred)
            if p is not None:
                room.enemy_info = EnemyInfo(p)
                LAST_EXTRA.setdefault(lv.level_num, []).append(c)
                n += 1
                k -= 1
    return n


# (owner 2026-12-07) Boss Mix: in Levels 1-8 a boss room with no push block (BLOCK_STAIRS, BLOCK_DOOR) most likely
# (SHUT_ODDS) has its door on the boss's side a shutter, opened as the boss dies (ALL_DEAD; ALL_DEAD_ITEM kept):
# Aquamentus' the east, the Gleeoks' and Gohmas' the north, a roaming boss's one of the room's open doors.
SHUT_ODDS = 0.75
HOME = {"AQUAMENTUS": 1, "GLEEOK": 0, "GOHMA": 0}


def shutters(world, seed) -> int:
    import zora.generate.steps.randomize_boss_groups as RBG
    from zora.model.enums import RoomAction, Side, WallType
    rng = random.Random(f"gambitomizer {seed} boss shutters")
    n = 0
    for lv in world.levels:
        if lv.level_num == 9:
            continue
        for c in sorted(lv.room_nums):
            room = lv.block.room(c)
            if room.enemy.value not in RBG.OLD_BOSS_GROUPS or room.room_action not in (
                    RoomAction.NONE, RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM):
                continue
            doors = [s for s in Side if room.walls[s] == WallType.OPEN_DOOR]
            home = next((v for k, v in HOME.items() if k in room.enemy.name), None)
            side = Side(home) if home is not None else (rng.choice(doors) if doors else None)
            roll = rng.random()
            if side not in doors or roll >= SHUT_ODDS:
                continue
            room.walls[side] = WallType.SHUTTER_DOOR
            if room.room_action == RoomAction.NONE:
                room.room_action = RoomAction.ALL_DEAD
            n += 1
    return n


def redraw_shrines(plan, bd, seed, gold=None) -> int:
    """Each shrine's guardian from its boss group's block (gambit.shrines' plan). gold (owner 2026-12-11, the rare
    gold Aquamentus' seed): that shrine's number - its boss group the block that has an Aquamentus (its rare room's)."""
    from zora.model.rooms import EnemyInfo
    rng = random.Random(f"gambitomizer {seed} shrine guardians")
    n = 0
    for k, sh in enumerate(plan):
        room = sh["rooms"][sh["guardian"]]
        if gold is not None and k == gold:
            has = [b for b, i in sorted(SET_BLOCK.items()) if any(v.name == "AQUAMENTUS" for v in bd.widened(i))]
            assert has, "no boss block has Aquamentus"
            if sh["boss_set"] not in has:
                sh["boss_set"] = has[0]
        p = _pick(bd, SET_BLOCK[sh["boss_set"]], room, rng)
        if p is not None:
            room.enemy_info = EnemyInfo(p, room.enemy_info.count_index)
            n += 1
    return n


def pack(out: bytearray, src: bytes, bd) -> dict:
    """The tiles copied and the frames renumbered (zora's pack_bosses on the built game: only the bytes it changes go
    in); the common block's tiles kept for LOAD. Returns {"common": 576 bytes, "bytes": n}."""
    from .mix import _lenient
    import zora.generate.steps.randomize_boss_groups as RBG
    from zora.generate.steps.group_banks import Staged
    from zora.model.sprites import PatternBlock
    from zora.rom.base_rom import remember_base_rom
    from zora.rom.parse.rom_file import parse_rom
    from zora.rom.serialize.rom_file import serialize_to_rom
    remember_base_rom(R.for_zora(src))     # (a ROM ZORA's check takes: gambit.rom)
    snap = bytearray(out[:R.HEADER + 8 * R.BANK_SIZE])
    snap[4] = 8
    snap = bytes(snap)
    common = bytearray(16 * COUNT)
    tiles = RBG.BOSS_BLOCK_TILES
    saved = tiles[COMMON]
    tiles[COMMON] = range(48, 48 + COUNT)
    try:
        with _lenient():
            base = serialize_to_rom(parse_rom(snap), snap)
            gw = parse_rom(snap)
            staged = Staged()
            RBG.pack_bosses(gw, bd, staged)
            for block, offset, data in staged.tiles:
                if block == PatternBlock.COMMON_BACKGROUND:
                    t = (offset - RBG.COMMON_BLOCK_OFFSET) // 16
                    common[16 * t:16 * t + 16] = data
                else:
                    gw.sprites.write_tile(block, offset, data)
            en = gw.enemies
            for offset, value in sorted(staged.frames.items()):
                en.set_frame_bytes(offset, [value])
            if staged.aquamentus_tiles is not None:
                en.aquamentus_tile_layout_table = staged.aquamentus_tiles
                en.aquamentus_sprite_ptr = staged.aquamentus_open_mouth
            if staged.gleeok_body_tiles is not None:
                en.gleeok_body_tiles = staged.gleeok_body_tiles
                en.gleeok_head_sprite_ptr_a = staged.gleeok_neck
                en.gleeok_head_sprite_ptr_b = staged.gleeok_head
                en.gleeok_head_sprite_ptr_c = staged.frames[RBG.GLEEOK_HEAP_OFFSET]
            new = serialize_to_rom(gw, snap)
    finally:
        tiles[COMMON] = saved
    changed = [i for i in range(len(snap)) if new[i] != base[i]]
    clash = [i for i in changed if (i - R.HEADER) // R.BANK_SIZE not in (1, 3, 4, 6) and out[i] != src[i]]
    assert not clash, ("Boss Groups over Gambit's bytes", [hex(i) for i in clash[:8]])
    for i in changed:
        out[i] = new[i]
    return dict(common=bytes(common), bytes=len(changed))


def load(out: bytearray, common: bytes) -> None:
    """Bank 3 LOAD (the end of a level's or the overworld's patterns, screen off): a level, the common block's tiles
    to background patterns $30-$53; the overworld, the game's own (the markers) back."""
    marks = bytes(out[COMMON_BG + 16 * FIRST:COMMON_BG + 16 * (FIRST + COUNT)])
    a = Asm(space.next_free(out, "bank3"))
    a.label("ld").b(0xAD, 0x02, 0x20, 0xA9, PPU >> 8).abs(0x8D, 0x2006).b(0xA9, PPU & 0xFF).abs(0x8D, 0x2006)
    a.b(0xA5, 0x10).br(0xF0, "ow")
    a.label("lvs").b(0xA9, 0, 0x85, 0x00, 0xA9, 0, 0x85, 0x01)      # (the source, set below: the common block)
    a.label("go").b(0xA0, 0x00)
    a.label("l1").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8).br(0xD0, "l1").b(0xE6, 0x01)
    a.label("l2").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8).br(0xD0, "l2").b(0xE6, 0x01)
    a.label("l3").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8, 0xC0, len(common) - 512).br(0xD0, "l3")
    a.b(0xA9, 0x00).abs(0x8D, 0x051D).b(0x60)
    a.label("ow").b(0xA9, 0, 0x85, 0x00, 0xA9, 0, 0x85, 0x01).abs(0x4C, "go")
    a.label("cb").b(*common)
    a.label("mk").b(*marks)
    # (the sources' operands, now the labels are known)
    code = a
    lv_src, ow_src = code.labels["cb"], code.labels["mk"]
    raw = bytearray(code.bytes())
    org = code.org
    i = code.labels["lvs"] - org                        # (the level's LDA #lo / STA $00 / LDA #hi / STA $01)
    assert raw[i] == 0xA9 and raw[i + 4] == 0xA9, raw[i:i + 8].hex()
    raw[i + 1], raw[i + 5] = lv_src & 0xFF, lv_src >> 8
    j = code.labels["ow"] - org
    raw[j + 1], raw[j + 5] = ow_src & 0xFF, ow_src >> 8
    assert space.alloc(out, "bank3", bytes(raw)) == org
    R.expect(out, R.off(3, LOAD_AT), LOAD_BYTES, "bank 3's patterns' end")
    out[R.off(3, LOAD_AT):R.off(3, LOAD_AT) + 3] = bytes([0x4C, org & 0xFF, org >> 8])
