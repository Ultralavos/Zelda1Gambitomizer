"""Roars (owner 2026-12-02): the rooms next to a boss roar while it lives, and the status bar says so.

The game's own boss sound: a dungeon room's sound (LevelBlockAttrsE bits 6-5) plays when Link comes in while the
level's boss (its level information's boss room) lives (bank 5 $9328, CheckBossSoundEffectUW, once per room).
  rooms   (owner 2026-12-02) roars only for the guardians: none in levels 1-8 (any dungeon set, vanilla too), the
          rooms next to Ganon's in Level 9 roar his; a shrine's guardian's neighbours its (gambit.shrines). (The
          sounds share their rooms' item bytes: set again after every shuffle.)
  -ROAR-  (for players who can't hear it) while a room roars, the status bar's -LIFE- reads -ROAR-: as a dungeon
          room's item is set up (gambit.deck's room routine, once per room) the game's own test is made again and
          ROAR (or LIFE back) goes into the tile buffer - (owner 2026-12-05) from the room item setup's taken-bit
          test, every room (the deck's routine is skipped in a room whose item bit is set: one come back to, or
          out of stairs: no -ROAR- there before). A level's status bar is drawn from its template (-LIFE-) as
          it starts and ends. Nothing on an ordinary frame."""
from dataclasses import replace

from . import rom as R, space
from .asm import Asm

ROARF = 0x0168                          # RAM: ROAR is up
HUD_AT = 0x2078
ROAR, LIFE = (0x1B, 0x18, 0x0A, 0x1B), (0x15, 0x12, 0x0F, 0x0E)


def sound_of(enemy):
    from zora.model.enums import BossSound
    n = enemy.name
    if n in ("AQUAMENTUS", "THE_BEAST") or n.startswith("GLEEOK"):
        return BossSound(1)
    if "DODONGO" in n or "GOHMA" in n:
        return BossSound(2)
    if "DIGDOGGER" in n or n == "MANHANDLA" or n.startswith("PATRA"):
        return BossSound(3)
    return BossSound(0)


def set_levels(world, dark: bool = True) -> None:
    """Every level: no sounds but next to Level 9's boss room (Ganon's). dark False: no dark rooms either (Random
    Shapes, owner 2026-12-02), but Ganon's: his stays dark until Link holds up the Triforce of Power, as in the game
    (owner 2026-12-04; lit, the game never ends Link's Triforce hold as his fight starts: Link frozen)."""
    from zora.model.enums import BossSound, Enemy, Side
    from zora.model.room_grid import neighbor
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
        for r in rooms.values():
            if r.item_info.boss_sound != BossSound.NONE:
                r.item_info = replace(r.item_info, boss_sound=BossSound.NONE)
            if not dark and r.item_info.is_dark and r.enemy != Enemy.THE_BEAST:
                r.item_info = replace(r.item_info, is_dark=False)
        if level.level_num != 9:
            continue
        boss = rooms.get(level.boss_room)
        if boss is None:
            continue
        snd = sound_of(boss.enemy)
        for sd in Side:
            n = neighbor(level.boss_room, sd)
            if n in rooms:
                rooms[n].item_info = replace(rooms[n].item_info, boss_sound=snd)


def apply(rom: bytearray) -> int:
    """The check (bank 5): Y = the room being set up (gambit.deck's room routine calls it); X, Y kept. The game's
    own test (CheckBossSoundEffectUW): the level's boss room's memory not cleared (bits 7-6) and the room's sound
    bits: ROAR, else LIFE back if ROAR is up. Returns its address."""
    def make(org):
        a = Asm(org)
        # (owner 2026-12-05) from the room's item setup (bank 5 $B842: JSR $7314, the item's taken bit), every room:
        # gambit.deck's room routine is skipped where the item bit is set (a room come back to, out of stairs)
        a.label("boss").b(0xA4, 0xEB).abs(0x20, "chk").abs(0x4C, 0x7314)
        a.label("chk").b(0xA5, 0x10).br(0xD0, "lv").b(0x60)
        a.label("lv").b(0x98, 0x48, 0x8A, 0x48, 0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
        a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01)
        a.abs(0xAC, 0x6BBC).b(0xB1, 0x00, 0x29, 0xC0, 0xC9, 0xC0).br(0xF0, "no")
        a.b(0xBA).abs(0xBD, 0x0104).b(0xA8).abs(0xB9, 0x6A7E).b(0x29, 0x60).br(0xF0, "no")   # (Y from the stack)
        a.b(0xA9, 0x01).abs(0x8D, ROARF).b(0xA0, 0x00).br(0xF0, "wr")
        a.label("no").abs(0xAD, ROARF).br(0xF0, "end").b(0xA9, 0x00).abs(0x8D, ROARF).b(0xA0, 0x04)
        a.label("wr").abs(0xAE, 0x0301)
        for k, v in enumerate((HUD_AT >> 8, HUD_AT & 0xFF, 4)):
            a.b(0xA9, v).abs(0x9D, 0x0302 + k)
        a.label("wl").abs(0xB9, "words").abs(0x9D, 0x0305).b(0xE8, 0xC8, 0x98, 0x29, 0x03).br(0xD0, "wl")
        a.b(0xA9, 0xFF).abs(0x9D, 0x0305).b(0xE8, 0xE8, 0xE8).abs(0x8E, 0x0301)
        a.label("end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x68, 0xAA, 0x68, 0xA8, 0x60)
        a.label("words").b(*ROAR, *LIFE)
        return a
    from .shrines import _alloc5
    labels = _alloc5(rom, make).labels
    b5 = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
    k = b5.find(ITEM_SETUP)
    assert k >= 0 and b5.count(ITEM_SETUP) == 1, "the room's item setup"
    at = R.off(5, 0x8000) + k + 4
    rom[at:at + 3] = bytes([0x20, labels["boss"] & 0xFF, labels["boss"] >> 8])
    return labels["chk"]


ITEM_SETUP = bytes.fromhex("a510f047201473d01ca4eb")   # (bank 5 $B83E: LDA $10 / BEQ / JSR $7314 / BNE / LDY $EB)
