"""Boss Groups (owner 2026-12-05: on / off / random): ZORA's Randomize Boss Groups (B40), done in Gambit's own build.

The boss families (Dodongos, Gleeoks, Aquamentus, Gohmas, Manhandla, Digdoggers, Patras) are dealt into the boss
pattern blocks (A: levels 1, 2, 5, 7; B: 3, 4, 6, 8; C: 9) and a common block, their tiles copied in and their frames
renumbered (ZORA's packing: zora.generate.steps.randomize_boss_groups' pack_bosses), and every boss room - the
levels' and the shrines' guardians - redrawn from its block's bosses and the common one, never on a layout its
boss can't have (zora's boss_barred). Gambit's rules (owner 2026-12-05):
  - Level 9 (block C): Patra and Ganon stay; the common block's boss is the seed's Ganon helper (gambit.ganon.second:
    Aquamentus or the 3-headed Gleeok), so its tiles are in Level 9 (no streaming in the hard fight: gambit.ganon);
  - the common block is loaded in the levels only: background patterns $30-$53 (36 tiles, the overworld markers'
    there) take its tiles as a level loads, and the markers' come back as the overworld loads (bank 3 $805E: LOAD);
    a boss in it is drawn from the background table (an 8x16 sprite's odd tile);
  - Gambitomize off: Levels 1 and 2 never get a boss whose item (bow: Gohmas, recorder: Digdoggers, wand: Gleeoks) is
    in the level (ZORA's rule for its planted items; the Major Item Shuffle's walk checks the rest);
  - Gambitomize on: no item rule (every item can be had anywhere).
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
LEVEL_BLOCK = {1: 0, 2: 0, 5: 0, 7: 0, 3: 1, 4: 1, 6: 1, 8: 1, 9: 2}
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


def _pick(bd, block, room, rng, barred=()):
    from zora.generate.shapes.bosses import boss_barred
    choices = [v for v in bd.widened(block) if v.name not in barred]
    for _ in range(200):
        p = rng.choice(choices)
        if not boss_barred(int(room.room_type), room.movable_block, p.value):
            return p
    return None


def redraw_levels(world, bd, seed, gambitomize: bool) -> int:
    """Every level's boss rooms (a boss of the old groups) redrawn from its block; returns the count."""
    import zora.generate.steps.randomize_boss_groups as RBG
    from zora.model.rooms import EnemyInfo
    rng = random.Random(f"gambitomizer {seed} boss rooms")
    n = 0
    for lv in world.levels:
        block = LEVEL_BLOCK[lv.level_num]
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
    return n


def redraw_shrines(plan, bd, seed) -> int:
    """Each shrine's guardian from its boss group's block (gambit.shrines' plan)."""
    from zora.model.rooms import EnemyInfo
    rng = random.Random(f"gambitomizer {seed} shrine guardians")
    n = 0
    for sh in plan:
        room = sh["rooms"][sh["guardian"]]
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
    remember_base_rom(bytes(src))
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
