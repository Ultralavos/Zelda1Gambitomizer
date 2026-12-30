"""Enemy Mix (owner 2026-12-03: on / off / random): ZORA's enemy group shuffle (its Shuffle Enemy Groups with the
overworld group and Level 9 in the deal) and its overworld monster shuffle, on the built game.

ZORA's rules, unchanged (zora.generate.steps.shuffle_enemy_groups / shuffle_overworld_monsters):
  - the sprite groups: dungeon groups 0 (levels 1, 2, 7), 1 (3, 5, 8), 2 (4, 6, 9) and the overworld's; the fifteen
    that move (Zol, Goriyas, Darknuts, Vire, Pols Voice, Like Like, Wizzrobes, Wallmaster, Rope, Stalfos, Gibdo,
    Lanmolas, Tektites, Lynels, Moblins: red and blue go together) are dealt into them, their tiles copied in;
  - Lanmola, Wallmaster, Vire, Zol and Like Like never on the overworld; Wallmaster and Lanmola never together;
    34 tiles a group (the overworld 36); each group a fighter (red Goriya, red Darknut, Gibdo, blue Wizzrobe, blue
    Lynel, blue Moblin; Vire too while Zols are weak); a seed enemy in groups 1 and 2, every Zol room its;
  - rooms, mixed lists and overworld screens redrawn from their groups; Lanmolas never in their barred layouts;
  - the overworld's screens' monsters re-dealt among the screens; no blue Moblin on a power bracelet screen, no
    Peahat or Leever on the screens ZORA bars, no Wizzrobe on its barred screens.
Gambit's (owner 2026-12-03): the power bracelet rule covers every screen with a rock or a gravestone to push (their
sprite palette 3 is the pushed block's: the blue Moblin's would change), found in the built game (gambit.overworld's
ways in); ZORA's other barred screens follow their layouts (wherever Gambit or Chaos put them).

How: the built game's first 128 KB read with ZORA's parser (codes it doesn't know read as a placeholder: written
back the same in both writes below), the shuffles run on that world, and the world written twice (as read, and
shuffled) with ZORA's serializer: only the bytes that differ go into the game. Nothing runs in play."""
import contextlib
import enum
import random

from . import rom as R


class _Rng:
    def __init__(self, tag):
        self.r = random.Random(tag)

    def below(self, n):
        return self.r.randrange(n)

    def choice(self, seq):
        return seq[self.below(len(seq))]

    def shuffle(self, items):
        self.r.shuffle(items)


@contextlib.contextmanager
def _lenient():
    """ZORA's enums read an unknown value as their first member (Gambit's own codes)."""
    from . import dungeons as _D        # noqa: F401 (ZORA on the path)
    import zora.model.enums as ZE
    saved = []
    for name in dir(ZE):
        c = getattr(ZE, name)
        if isinstance(c, type) and issubclass(c, enum.Enum) and c is not enum.Enum and len(c):
            saved.append((c, c.__dict__.get("_missing_")))
            first = list(c)[0]
            c._missing_ = classmethod(lambda cls, v, f=first: f)
    import zora.rom.parse.levels as ZL           # (a level whose flood fill misses its entrance, as Gambit's shuffles
    owned = ZL._owned_cells                     #  can leave one: its entrance counted in; the rooms are read whole)

    def lenient_owned(entrance, *args, **kw):
        rooms, slots = owned(entrance, *args, **kw)
        return (rooms if entrance in rooms else sorted([*rooms, entrance])), slots
    ZL._owned_cells = lenient_owned
    try:
        yield
    finally:
        ZL._owned_cells = owned
        for c, m in saved:
            if m is None:
                del c._missing_
            else:
                c._missing_ = m


def _runs(free: list, count: int):
    """The first run of `count` consecutive tiles in the free list (its index), or None."""
    for i in range(len(free) - count + 1):
        if free[i + count - 1] - free[i] == count - 1:
            return i
    return None


def _pack_contiguous(SEG, group: int, members: list):
    """(Z1RPG's SirLinkalot 2026-12-30: a red Darknut drawn split down the middle) ZORA's PS-SPR-03 packing, each
    monster's tiles one run: a monster's frame names its left half's tile and the game draws the right half two tiles
    on, so a monster packed around the Wallmaster's fixed tiles (or across the overworld bank's gap) drew the wrong
    tiles for some frames. Returns {enemy: tiles}, or None if the group can't be packed so."""
    E = SEG.E
    free = list(SEG.OVERWORLD_BANK_TILES if group == SEG.OVERWORLD else SEG.ENEMY_BANK_TILES)
    slots = {}
    if E.WALLMASTER in members:
        slots[E.WALLMASTER] = list(SEG.WALLMASTER_SLOTS)
        free = [t for t in free if t not in (*SEG.WALLMASTER_SLOTS, *SEG.WALLMASTER_BORROWED)]
    if E.RED_LANMOLA in members:
        slots[E.RED_LANMOLA] = list(SEG.LANMOLA_SLOTS)
        free = [t for t in free if t not in SEG.LANMOLA_SLOTS]
    if group in SEG.SEED_GROUPS and members:
        seed = members[0]                       # (the deal puts the seed enemy first in groups 1 and 2)
        size = SEG.ENEMY_OBJECTS[seed].tiles
        slots[seed] = list(range(SEG.SEED_END_TILE - size, SEG.SEED_END_TILE))
        free = [t for t in free if t not in slots[seed]]
    for enemy in members:
        if enemy in slots:
            continue
        count = SEG.ENEMY_OBJECTS[enemy].tiles
        i = _runs(free, count)
        if i is None:
            return None
        slots[enemy], free = free[i:i + count], free[:i] + free[i + count:]
    return slots


@contextlib.contextmanager
def _contiguous(SEG):
    """ZORA's deal allows a monster into a group only if every monster there still packs into one run of tiles
    (_pack_contiguous), and its packing places them so."""
    allows, pack = SEG._group_allows, SEG.pack_enemies

    def group_allows(members, total, group, enemy):
        return allows(members, total, group, enemy) and _pack_contiguous(SEG, group, [*members, enemy]) is not None

    def pack_enemies(gw, deal, staged):
        sources = {enemy: gw.sprites.read_tiles(*so.source, so.tiles) for enemy, so in SEG.ENEMY_OBJECTS.items()}
        tier0_first = gw.sprites.read_tiles(SEG.PatternBlock.UWSP127, 0, len(SEG.WALLMASTER_BORROWED))
        placed = {}
        for group in deal.groups:
            members = list(deal.groups[group])
            if group in SEG.SEED_GROUPS and deal.seed in members:
                members.remove(deal.seed)
                members.insert(0, deal.seed)
            slots = _pack_contiguous(SEG, group, members)
            assert slots is not None, ("Enemy Mix: a group not packable in runs", group, members)
            if SEG.E.WALLMASTER in members:
                for tile, data in zip(SEG.WALLMASTER_BORROWED, tier0_first, strict=True):
                    staged.tiles.append((*SEG._tile_destination(group, tile), data))
            for enemy, tiles in slots.items():
                for tile, data in zip(tiles, sources[enemy], strict=True):
                    staged.tiles.append((*SEG._tile_destination(group, tile), data))
            placed[group] = slots
        for enemy, so in SEG.ENEMY_OBJECTS.items():
            offset, count = so.frames
            home = deal.group_of(enemy)
            if count and home is not None:
                frames = gw.enemies.frame_bytes(offset, count)
                staged.frames.update(zip(range(offset, offset + count),
                                         SEG._renumber(frames, placed[home][enemy]), strict=True))
        SEG._copy_partner_frames(gw, staged)
        return placed
    SEG._group_allows, SEG.pack_enemies = group_allows, pack_enemies
    try:
        yield
    finally:
        SEG._group_allows, SEG.pack_enemies = allows, pack


@contextlib.contextmanager
def _constants(mods: dict):
    """ZORA's module constants (the barred screens) for the call."""
    old = {(m, k): getattr(m, k) for m, kv in mods.items() for k in kv}
    for m, kv in mods.items():
        for k, v in kv.items():
            setattr(m, k, v)
    try:
        yield
    finally:
        for (m, k), v in old.items():
            setattr(m, k, v)


def _by_layout(van_codes: dict, gw, screens) -> frozenset:
    """The built overworld's screens whose layout is one of the vanilla screens'."""
    want = {van_codes[s] for s in screens}
    return frozenset(s.screen_num for s in gw.overworld.screens if s.screen_code in want)


def _shrines(out: bytearray, slot: int, deal, rng) -> int:
    """(owner 2026-12-04: a shrine's Goriyas drawn garbled) The shrines' rooms are in a level block no level reads, so
    ZORA's redraw never saw them: each shrine room's monster redrawn as ZORA's redraw_rooms does a level room's (an
    old group's enemy: one of that group's new members, at random; a Zol: the seed enemy; the count bits kept, a Zol
    clears bit 7; a mixed list's room untouched: the lists are redrawn for every room). The shrine's host level has
    that group's tiles. Returns the rooms redrawn."""
    import zora.generate.steps.shuffle_enemy_groups as SEG
    from zora.model.enums import Enemy
    from .dungeons import block_address
    base = block_address(slot)
    n = 0
    for c in range(128):
        t2, t3 = out[base + 0x100 + c], out[base + 0x180 + c]
        if t3 & 0x80:
            continue                                    # (a mixed list)
        try:
            cur = Enemy(t2 & 0x3F)
        except ValueError:
            continue
        if cur == Enemy.ZOL:
            pick = deal.seed
        elif cur in SEG.OLD_ENEMY_GROUPS and SEG.OLD_ENEMY_GROUPS[cur] in deal.groups:
            members = deal.members(SEG.OLD_ENEMY_GROUPS[cur])
            pick = members[rng.below(len(members))]
            while pick in SEG.LANMOLAS and (t3 & 0x3F) in SEG.LANMOLA_BAD_LAYOUTS:
                pick = members[rng.below(len(members))]
        else:
            continue
        count = (t2 >> 6) & (0x01 if pick == Enemy.ZOL else 0x03)
        assert pick.value < 0x40, pick
        out[base + 0x100 + c] = count << 6 | pick.value
        n += 1
    return n


def apply(out: bytearray, src: bytes, seed, special, shrine_slot=None, owned=None) -> dict:
    """special: the screens with a rock or gravestone to push; shrine_slot: the shrines' level block (gambit.shrines),
    or None. Returns a report."""
    from . import dungeons as _D        # noqa: F401 (ZORA on the path)
    import zora.generate.steps.shuffle_enemy_groups as SEG
    import zora.generate.steps.shuffle_overworld_monsters as OWM
    from zora.generate.steps.group_banks import Staged
    from zora.model.enums import Enemy, EnemySpriteSet
    from zora.model.rooms import EnemySpec
    from zora.rom.base_rom import remember_base_rom
    from zora.rom.parse.rom_file import parse_rom
    from zora.rom.serialize.rom_file import serialize_to_rom
    remember_base_rom(R.for_zora(src))     # (a ROM ZORA's check takes: gambit.rom)
    snap = bytearray(out[:R.HEADER + 8 * R.BANK_SIZE])
    snap[4] = 8
    snap = bytes(snap)
    with _lenient():
        base = serialize_to_rom(parse_rom(snap), snap)
        gw = parse_rom(snap)
        van = parse_rom(bytes(src))
    from .levelsets import own_rooms
    own_rooms(gw, owned)                # (owner 2026-12-10: each level's own rooms, gambit.levelsets)
    van_codes = {s.screen_num: s.screen_code for s in van.overworld.screens}
    rng = _Rng(f"gambitomizer {seed} enemy mix")
    special = frozenset(special)
    consts = {SEG: dict(BRACELET_SCREENS=special,
                        WIZZROBE_BARRED_SCREENS=_by_layout(van_codes, gw, SEG.WIZZROBE_BARRED_SCREENS)),
              OWM: dict(BRACELET_SCREENS=special,
                        PEAHAT_BARRED_SCREENS=_by_layout(van_codes, gw, OWM.PEAHAT_BARRED_SCREENS),
                        LEEVER_BARRED_SCREENS=_by_layout(van_codes, gw, OWM.LEEVER_BARRED_SCREENS))}
    tiers = {EnemySpriteSet.A: 0, EnemySpriteSet.B: 1, EnemySpriteSet.C: 2}
    goriya = next((lv for lv in gw.levels if any(r.room_num in lv.room_nums and r.enemy == Enemy.HUNGRY_GORIYA
                                                  for r in lv.block.rooms)), None)
    tier = tiers.get(goriya.enemy_sprite_set, 0) if goriya else 0
    staged = Staged()
    with _lenient(), _constants(consts), _contiguous(SEG):
        moved = OWM.shuffle_overworld_monsters(gw, gw.overworld, rng)
        blocks = list(gw.blocks) + [b for b in (getattr(gw, "blocks_2q", None) or [])    # (owner 2026-12-10: a
                                    if any(lv.block is b for lv in gw.levels)]  #  2Q set's levels' blocks redrawn too)
        deal, gtile, redrawn = SEG.shuffle_enemy_groups(blocks, gw, tier, rng, gw.overworld,
                                                        gw.enemies.hp[Enemy.ZOL], staged, True, False)
        # (zora.generate.steps.shuffle_groups.apply_groups: the staged writes into the world)
        for block, offset, data in staged.tiles:
            gw.sprites.write_tile(block, offset, data)
        for offset, value in sorted(staged.frames.items()):
            gw.enemies.set_frame_bytes(offset, [value])
        if staged.mixed_lists is not None:
            gw.enemies.mixed_enemy_data = staged.mixed_lists
        for screen in gw.overworld.screens:
            if screen.screen_num in staged.overworld_monsters:
                screen.enemy_spec = EnemySpec(enemy=staged.overworld_monsters[screen.screen_num])
        if staged.item_carrier_operands is not None:
            gw.item_carrier_operands = staged.item_carrier_operands
        gw.overworld_wizzrobe_patch = staged.red_wizzrobe_overworld
        gw.object_type_operand_873d = SEG.OBJECT_TYPE_OPERAND
        new = serialize_to_rom(gw, snap)
    changed = [i for i in range(len(snap)) if new[i] != base[i]]
    # (never over a byte Gambit changed outside the levels' and the overworld's data (bank 6) and the sprites (bank
    # 3): ZORA's code runs, the frames, the mixed lists and the item carriers must be the game's own there)
    clash = [i for i in changed if (i - R.HEADER) // R.BANK_SIZE not in (3, 6) and out[i] != src[i]]
    assert not clash, ("Enemy Mix over Gambit's bytes", [hex(i) for i in clash[:8]])
    for i in changed:
        out[i] = new[i]
    shrine_rooms = 0
    if shrine_slot is not None:         # (a block ZORA's world holds - with 2Q dungeons, the first quest's - it redrew)
        from .dungeons import block_address
        t2 = block_address(shrine_slot) + 0x100
        if not any(t2 <= i < t2 + 0x80 for i in changed):
            shrine_rooms = _shrines(out, shrine_slot, deal, rng)
    groups = {g: [e.name for e in deal.members(g)] for g in sorted(deal.groups)}
    return dict(groups=groups, seed=deal.seed.name, rooms=redrawn, shrine_rooms=shrine_rooms, bytes=len(changed),
                special=sorted(special),
                overworld=[(s.screen_num, s.enemy_spec.enemy.name) for s in gw.overworld.screens
                           if s.screen_num in staged.overworld_monsters])
