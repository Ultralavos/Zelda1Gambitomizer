"""Level enemy sets (owner 2026-12-09; with Enemy Mix): each level's enemy set (its sprite bank: A, B or C) dealt,
every set in two levels at least.

The deal: Level 9 keeps C (its Wizzrobes, the hard fight's helpers); levels 1-8 take A, A, A, B, B, C and two
drawn at random, shuffled (ZORA's Shuffle Monsters Between Levels' deal, Level 9 left out): A at least 3 levels,
B 2, C 2 with Level 9. Shrines then host in a level of their own set (gambit.shrines' plan, sets_of).

How (on the built game, as gambit.mix: ZORA's parser and serializer, only the bytes that differ written): a level
whose set changed has its sprite set written and every ordinary monster room redrawn from its new set's pool (ZORA's
PS-MONLV pools: each distinct monster value of the levels whose vanilla set it is; never a layout the monster is
barred from); the hungry Goriya's tile is Enemy Mix's, by its level's new set. A shrine's rooms (from the other quest's level of its
host's number) redrawn the same way when that level's vanilla set isn't the shrine's. Runs before Enemy Mix, which
then deals the sets' members."""
import random

from . import rom as R

SETS = "ABC"
VANILLA = {1: 0, 2: 0, 7: 0, 3: 1, 5: 1, 8: 1, 4: 2, 6: 2, 9: 2}


def deal(seed) -> dict:
    """{level: tier 0-2} (A, B, C)."""
    rng = random.Random(f"gambitomizer {seed} level enemy sets")
    tiers = [0, 0, 0, 1, 1, 2, rng.randrange(3), rng.randrange(3)]
    rng.shuffle(tiers)
    out = {lv + 1: t for lv, t in enumerate(tiers)}
    out[9] = 2
    assert all(sum(1 for t in out.values() if t == k) >= 2 for k in range(3))
    return out


def sets_of(tiers: dict) -> dict:
    """{"A": (levels), ...} as gambit.shrines' ENEMY_SETS."""
    return {SETS[k]: tuple(lv for lv in sorted(tiers) if tiers[lv] == k) for k in range(3)}


def own_rooms(gw, owned) -> None:
    """Each parsed level's rooms set to Gambit's own (owned: {level: rooms}), where given."""
    for lv in gw.levels:
        if owned and lv.level_num in owned:
            lv.room_nums = sorted(owned[lv.level_num])


def owned_of(world) -> dict:
    """{level: its rooms} from Gambit's dungeon world (gambit.dungeons.LAST)."""
    return {lv.level_num: sorted(lv.room_nums) for lv in world.levels}


def apply(out: bytearray, src: bytes, seed, tiers: dict, shrines=None, shrine_slot=None, owned=None) -> dict:
    """owned: {level: its rooms} from Gambit's own dungeons (gambit.dungeons.LAST; owner 2026-12-10: ZORA's flood
    fill on the built game runs into the next level's rooms - Level 8's Pols Voices in Level 7's, set A's, pool)."""
    from . import dungeons as _D        # noqa: F401 (ZORA on the path)
    from .mix import _lenient, _Rng
    from zora.generate.ship import ENEMY_BANKS
    from zora.generate.shapes.enemies import monster_barred
    from zora.generate.steps.monster_lists import MonsterShuffleResult, RoomLists
    from zora.generate.steps.shuffle_monsters_between_levels import _redraw_level, build_pools, pool_excluded
    from zora.model.enums import RoomType
    from zora.model.rooms import EnemyInfo, RoomPlace
    from zora.rom.base_rom import remember_base_rom
    from zora.rom.parse.rom_file import parse_rom
    from zora.rom.serialize.rom_file import serialize_to_rom
    remember_base_rom(R.for_zora(src))
    snap = bytearray(out[:R.HEADER + 8 * R.BANK_SIZE])
    snap[4] = 8
    snap = bytes(snap)
    rng = _Rng(f"gambitomizer {seed} level enemy sets' rooms")
    with _lenient():
        base = serialize_to_rom(parse_rom(snap), snap)
        gw = parse_rom(snap)
        own_rooms(gw, owned)
        lists = RoomLists()
        blocks = list(gw.blocks) + list(getattr(gw, "blocks_2q", None) or [])   # (a 2Q set's levels: the second's)
        for lv in gw.levels:
            bi = next(i for i, b in enumerate(blocks) if b is lv.block)
            places = [RoomPlace(bi, c) for c in sorted(lv.room_nums)]
            lists.rooms[lv.level_num] = places
            lists.values.update({p: lv.block.room(p.room_number).monster_value for p in places})
        pools = build_pools(lists)
        state = MonsterShuffleResult(enemy_tiers=dict(tiers))
        changed_levels = []
        for lv in gw.levels:
            n = lv.level_num
            if n == 9 or tiers[n] == VANILLA[n]:
                continue
            changed_levels.append(n)
            places = lists.rooms[n]
            before = {p: lists.values[p] for p in places}
            _redraw_level(blocks, lists, places, pools[tiers[n]], state, rng)
            for p in places:
                if lists.values[p] != before[p]:
                    blocks[p.block].room(p.room_number).enemy_info = EnemyInfo.from_monster_value(lists.values[p])
            lv.enemy_sprite_set = ENEMY_BANKS[tiers[n]]     # (the hungry Goriya's tile: Enemy Mix's, by it)
        new = serialize_to_rom(gw, snap)
    changed = [i for i in range(len(snap)) if new[i] != base[i]]
    clash = [i for i in changed if (i - R.HEADER) // R.BANK_SIZE not in (3, 6) and out[i] != src[i]]
    assert not clash, ("level enemy sets over Gambit's bytes", [hex(i) for i in clash[:8]])
    for i in changed:
        out[i] = new[i]
    shrine_rooms = 0
    if shrines and shrine_slot is not None:
        from .dungeons import block_address
        b = block_address(shrine_slot)
        for sh in shrines:
            tier = SETS.index(sh["enemy_set"])
            if VANILLA[sh["host"]] == tier:
                continue
            for c in sh["cells"]:
                t2, t3 = out[b + 0x100 + c], out[b + 0x180 + c]
                value = t2 | (0x100 if t3 & 0x80 else 0)
                if pool_excluded(value) or not pools[tier]:
                    continue
                try:
                    layout = RoomType(t3 & 0x3F)
                except ValueError:
                    continue
                for _ in range(200):
                    pick = pools[tier][rng.below(len(pools[tier]))]
                    if not monster_barred(pick, layout):
                        break
                else:
                    continue
                out[b + 0x100 + c] = pick & 0xFF
                out[b + 0x180 + c] = t3 & 0x7F | (0x80 if pick & 0x100 else 0)
                shrine_rooms += 1
    return dict(tiers={n: SETS[t] for n, t in sorted(tiers.items())}, levels=changed_levels, rooms=state.redrawn,
                shrine_rooms=shrine_rooms, bytes=len(changed))
