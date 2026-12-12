"""The old man boss (owner 2026-12-12): Level 9 in about 1 seed in 100 with Random Shapes and Ganon and Zelda not
shuffled or linked (never unlinked).

The level (setup, after gambit.dungeons.ganon_zelda): Zelda's room becomes his - a plain layout, no monsters, no
item; every door of his a shutter on his side that never opens (Link is shut in), each room before one a shutter
too, opened by the Triforce of Power (LAST_BOSS: only once Ganon is dead; a room that can't hold it: a wall). The
compass points to him. Zelda goes to a hidden room of her own on a free cell of the levels 7-9 grid: her layout,
every wall solid, no level's room (never on the map); a new transport stairway (another free cell) joins his room
(its left end) to hers (its right end)
(the stairway's exit, shared by both ends, is the top right corner square: in his room the stairs appear there once
he is dead, and Link comes up on the same square in hers).
Random Shapes leaves the grid RESERVE free cells more for the two."""
import copy
import random

from .dungeons import (OPEN, S, SHUTTER, SOLID, Enemy, Item, RoomAction, RoomType, Side, WallType, _Trial, _dlinks,
                       _back, _reach, has_stairs, neighbor)

CHANCE = 0.01
GZ = ("no", "linked")
RESERVE = 2
EXIT = (13, 5)                          # (owner 2026-12-12: the stairs in his room's top right corner - x $D0, y $5D;
                                        #  both ends share it, so Link comes up on the same square in hers; where her
                                        #  layout walls that corner in, the nearest open square: LAST["exit"])
FORCE = {"on": None}                    # (tests: True / False over the draw)
LAST = {}                               # (the last setup: his room, hers, the stairway's)


def chosen(seed, dungeonset: str, ganonzelda: str, enemies: bool = True) -> bool:
    """(owner 2026-12-12: New Enemies on too - the fight is built on gambit.enemies2's hooks)"""
    if dungeonset != "shapes" or ganonzelda not in GZ or not enemies:
        return False
    if FORCE["on"] is not None:
        return FORCE["on"]
    return random.Random(f"gambitomizer old man boss {seed}").random() < CHANCE


def _free_gate(r) -> bool:
    """A room before his that can take a Triforce-of-Power shutter: no person, stairs, push block or item."""
    return (not r.is_person and not has_stairs(r) and r.item_info.item == Item.NOTHING
            and r.room_action in (RoomAction.NONE, RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM, RoomAction.LAST_BOSS)
            and r.room_type not in (RoomType.ZELDA_ROOM, RoomType.GANON_ROOM, RoomType.ENTRANCE_ROOM))


def setup(world, rng) -> dict:
    from zora.model.rooms import EnemyInfo, ItemInfo, LayoutInfo, SecretInfo, StaircaseRoom
    level = world.levels[8]
    block = level.block
    rooms = {r.room_num: r for r in level.rooms}
    z = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_KIDNAPPED)
    g = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_BEAST)
    e = level.entrance_room
    zr = rooms[z]
    gated = []
    for sd in Side:
        n = neighbor(z, sd)
        if n not in rooms or (zr.walls[sd] == SOLID and rooms[n].walls[sd.opposite] == SOLID):
            zr.walls[sd] = SOLID
            continue
        nr = rooms[n]
        if n == g and nr.walls[sd.opposite] == SHUTTER:
            zr.walls[sd] = SHUTTER
        elif n != g and _free_gate(nr) and n != e:
            zr.walls[sd] = SHUTTER
            nr.walls[sd.opposite] = SHUTTER
            for s2 in Side:
                if s2 != sd.opposite and nr.walls[s2] == SHUTTER:
                    nr.walls[s2] = OPEN
            nr.secret_info = SecretInfo(RoomAction.LAST_BOSS, nr.secret_info.item_position)
            gated.append((n, sd.opposite))
        else:
            zr.walls[sd] = nr.walls[sd.opposite] = SOLID
    if not any(zr.walls[sd] == SHUTTER for sd in Side):
        raise RuntimeError("old man boss: no way into his room")
    # Link's walks: before Ganon dies (his room and the gates shut), then after (all but his room left again)
    links = _dlinks(level, rooms)
    before = {c: _Trial(r.room_type, {sd: r.walls[sd] for sd in Side}) for c, r in rooms.items()}
    for sd in Side:
        if before[g].walls[sd] != WallType.BOMB_HOLE:
            before[g].walls[sd] = SOLID
    for n, sd in gated:
        before[n].walls[sd] = SOLID
    if z in _reach(before, links, e):
        raise RuntimeError("old man boss: his room reached before Ganon dies")
    after = {c: _Trial(r.room_type, {sd: r.walls[sd] for sd in Side}) for c, r in rooms.items()}
    if set(_reach(after, links, e)) != set(rooms):
        raise RuntimeError("old man boss: his room not reached")
    rest = {c: t for c, t in after.items() if c != z}
    for c, t in rest.items():           # (his room a dead end: the walks back leave it out)
        for sd in Side:
            if neighbor(c, sd) == z:
                t.walls[sd] = SOLID
    if not _back(rest, links, e):
        raise RuntimeError("old man boss: a room not left again")
    # the free cells of the grid: Zelda's hidden room and the stairway
    used = {c for lv in block.levels for c in list(lv.room_nums) + list(lv.staircase_nums)}
    free = [c for c in range(128) if c not in used]
    if len(free) < RESERVE:
        raise RuntimeError("old man boss: no free cells")
    h, t = rng.sample(free, 2)
    hr = copy.deepcopy(zr)
    hr.room_num = h
    for sd in Side:
        hr.walls[sd] = SOLID
    hr.layout_info = LayoutInfo(RoomType.ZELDA_ROOM, False)      # (her own layout: linked, she may be on any)
    hr.secret_info = SecretInfo(RoomAction.NONE, zr.secret_info.item_position)
    hr.item_info = ItemInfo(Item.NOTHING)
    block[h] = hr
    # his room: plain, empty, shut
    zr.layout_info = LayoutInfo(RoomType.PLAIN_ROOM, False)
    zr.enemy_info = EnemyInfo(Enemy(PERSON), 0)
    zr.item_info = ItemInfo(Item.NOTHING)
    zr.secret_info = SecretInfo(RoomAction.NONE, zr.secret_info.item_position)
    # the stairway: his room to hers
    model = next(st for st in level.staircase_rooms if st.room_type == RoomType.TRANSPORT_STAIRCASE)
    st = copy.deepcopy(model)
    st.room_num = t
    st.left_exit, st.right_exit = z, h
    from .dungeons import exit_for     # (owner 2026-12-12: her layout's corner may be walled in by its blocks - then
    ex = exit_for([hr.layout_code, zr.layout_code], *EXIT)   # the nearest open square, as the square SW of it)
    st.exit_x, st.exit_y = ex
    block[t] = st
    stairs = sorted(list(level.staircase_nums) + [t])
    if len(stairs) > 10:
        raise RuntimeError("old man boss: no stairway left")
    level.staircase_nums = stairs
    level.staircase_room_pool = list(stairs)
    level.stairway_data_raw = bytes(stairs) + b"\xFF" * (10 - len(stairs))
    level.triforce_room_ptr = z
    LAST.clear()
    LAST.update(room=z, zelda=h, stair=t, gates=[n for n, _ in gated], exit=ex)
    return dict(LAST)




# ---- the fight (owner 2026-12-12; New Enemies' hooks: gambit.enemies2's armed play frame, bank 9 through TO9) ----
# His room's monster is an old man (PERSON, Level 9's last type: his words set over the type's at his first frame,
# $0415: WORDS). His words done (the person's state 2), WAIT frames, then the words gone (their rows' tiles back from
# PlayAreaTiles) and the old man and his flames gone: a Patra (PATRA) where he stood. The sprite tiles it uses are
# made his (CHR RAM through the tile buffer, 32 bytes a frame: its center's $F8/$FA the old man and his mirror image;
# its eyes' $FC/$FE what they are by turns), and its eyes' frames name the tiles they need:
#   1. 4 of its 8 eyes (every other one, once all 8 are out: its state $AD) his flames (an 8-wide flame, FLAME8,
#      and its mirror image by turns: an eye is one sprite), FLAME_HP health each. Every SHOT_T frames (not on the clock) the red Wizzrobe's beam: 1 (at Link, the way he
#      is nearer to lined up) while 3 or 4 flames are up, 2 (across and up or down, Link's way) with 1 or 2, 4 (all four
#      ways) with none. With his flames gone the sword hurts him: OM_HP health, kept here (OHP: his own set back to
#      OM_HP each frame, the hit taken off ours - a hit never kills him).
#   2. At 0, a red potion over his head (an eye, still: its speed 0, its tile the potion's), Link stunned (STUN held at
#      HOLD_STUN: never the frost bosses' ice blue) and he still (his speed 0) POT_T frames, the potion's sound (the
#      refill's beeps). Then a new Patra in his place: 6 of its 8 eyes single fairies (FAIRY_HP each); his shots
#      fairy twins going the beams' ways (BATs in TWIN_ST: gambit.enemies2's FYDR flies and draws them; TWIN_SPD;
#      FAIRY_PAL; BAT_DMG): 1 while 5 or 6 fairies are up, 2 with 1-4, 4 with none; a twin's hit (Link hurt, a twin by him the
#      frame before) turns his pad round (up/down, left/right) REV_T frames (the blue Bubble's $10 tens). Then OM_HP
#      again; at 0 a blue potion (palette 1), still, POT_T frames.
#   3. Ganon (his own fight, in slot 1: his health, his colors sent), and the old man (the Patra's center moved to
#      slot 2, never hurt, still) that shows on a random square away from Link every HIDE_T frames for SHOW_T,
#      firing 4 ways as he shows: beams and fairy twins (TWIN_SPD) by turns. Ganon dying ($042C counting: his burst
#      takes slots 2-9) the old man gone; GANON_DIE frames on (no Triforce of Power: the room has no item) the stairs
#      on EXIT's square (PlayAreaTiles and the tile buffer): the stairway down.
OMBF = 0x0100
FN_OMIN, FN_OMFR = 0x5A, 0x5B
PERSON, PATRA, EYE, GANON, BEAM = 0x4E, 0x47, 0x25, 0x3E, 0x59
PAT_FRAME, EYE_FRAMES = 200, (144, 145)
CENTER_T, EYE_T = 0xF8, 0xFC
WORDS = ["ZELDA IS MINE!"]
WAIT, SHOT_T, FLAME_HP, FAIRY_HP, OM_HP, POT_T, REV_T = 60, 90, 0xA0, 0x80, 0xF0, 120, 160
RING_R = 28                             # (the flames' and fairies' ring round him, px)
TWIN_ST, TWIN_SPD, HOLD_STUN = 14, 0x200, 100   # (a BAT state past the rose ones: bank 9's FYDR flies
                                        #  and draws it; HOLD_STUN over FREEZE_T: the frost bosses' ice blue never)
FLAME8 = ["...1....", "...1....", "..11....", "..121...", ".1221...", ".12221..", "1222221.", "1223221.",
          "1223321.", "1233321.", "12333321", "12333321", ".123321.", ".122221.", "..1111..", "........"]
SHOW_T, HIDE_T, GANON_DIE = 60, 120, 0xC0   # (his death: $042C counts up - his burst at $50, his ashes at $A0)
TEXT_ROWS, TEXT_COLS = (13, 14), (4, 28)
OT, OHP, OBT = 0x017B, 0x0178, 0x011F   # (his room has no Digdogger or Aquamentus: D1ROOM, D1SAVE, AQK)
OSPD, REV, OLDI = 0x0140, 0x0130, 0x0110   # (slot 0's ZMARK, KMARK, MK: Link's, unused) his speed; the pad; Link's
                                           #  invincibility last frame
GANON_PAL = (0x0F, 0x16, 0x2C, 0x3C)
FAIRY_PAL = (0x0F, 0x05, 0x25, 0x35)    # (the twins' palette 3 in his second phase: the rose fairies' Rose A)
POT_SND = 0x10                          # ($0604: the potion's sound - the heart refill's beep, every 4th frame a
                                        #  while, as bank 5's refill $B1E6 sounds it)
SLOT_ARRAYS = (0x28, 0x70, 0x84, 0x98, 0xAC, 0x034F, 0x0380, 0x0394, 0x03BC, 0x03D0, 0x03E4, 0x0405, 0x0412, 0x041F,
               0x042C, 0x0437, 0x0444, 0x0451, 0x045E, 0x046B, 0x0478, 0x0485, 0x0492, 0x04B2, 0x04BF)
SPR_FILE, OLD_MAN_FILE = 0x808F, 0xDD6B   # (file) the common sprites' tile 0; the old man's tile $98
EXIT_SQ = (EXIT[0], EXIT[1] - 3)        # (the stairs' square: column 13, row 2 - Link's feet at Y * 16 + $0D)
ITEM_ST = 0xAC + 0x13                   # (the room item's state: $FF hidden - Ganon's death shows it, the level's
                                        #  "nothing" a magical sword)


def _tile(src: bytes, at: int) -> bytes:
    return bytes(src[at:at + 32])


def _art(rows) -> bytes:
    """An 8x16 sprite's two tiles from 16 rows of 8 (. 1 2 3)."""
    from .relics import picture
    return picture(rows)


def _mirror(t: bytes) -> bytes:
    return bytes(int(f"{b:08b}"[::-1], 2) for b in t)


def bank9(org: int, room: int, quote: int, src: bytes) -> "Asm":
    from .asm import Asm
    from . import scaling as SC
    from .enemies2 import FRAME_WRAM, FRAME_STUB, TILES, PALT, PATF, STUN, BAT, BAT_DMG, DMG
    from .markers import PLAY
    oldman = _tile(src, OLD_MAN_FILE)
    assert oldman[:4] == bytes.fromhex("000a0800"), "the old man's tile"
    flame = _art(FLAME8)
    pat = {"oml": oldman, "omr": _mirror(oldman), "pot": _tile(src, SPR_FILE + 16 * 0x40),
           "fay": _tile(src, SPR_FILE + 16 * 0x50), "blk": bytes(32), "fl8": flame, "fl8m": _mirror(flame)}
    ups = {"oml": (CENTER_T, "oml"), "omr": (CENTER_T + 2, "omr"), "pot": (EYE_T, "pot"), "blk": (EYE_T + 2, "blk"),
           "fay": (EYE_T, "fay"), "fla": (EYE_T, "fl8"), "flb": (EYE_T + 2, "fl8m")}
    uk = list(ups)
    phases = [("talk", None), ("wait", None), ("erase", 0), ("erase", 1), ("up", "oml"), ("up", "omr"),
              ("up", "fla"), ("up", "flb"), ("swap", None), ("eyes", 4), ("fight", 1),
              ("freeze", 2), ("up", "pot"), ("up", "blk"), ("potion", None), ("hold", None),
              ("up", "fay"), ("up", "blk"), ("swap", None), ("eyes", 6), ("fight", 2),
              ("freeze", 1), ("up", "pot"), ("up", "blk"), ("potion", None), ("hold", None),
              ("ganon", None), ("gfight", None), ("gwait", None), ("stairs", None), ("done", None)]
    P = {}
    for i, (k, arg) in enumerate(phases, 1):
        P.setdefault(k, i)
    a = Asm(org)
    # OMIN (gambit.leveling's room hook, every room loaded): his room in Level 9 - the talk, the frame armed
    a.label("omin").b(0xA9, 0x00).abs(0x8D, OMBF).abs(0x8D, REV).b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "oi_r")
    a.b(0xA5, 0xEB, 0xC9, room).br(0xD0, "oi_r").b(0xA9, 0x01).abs(0x8D, OMBF)
    a.b(0xA9, 0x4C).abs(0x8D, FRAME_WRAM).b(0xA9, FRAME_STUB & 0xFF).abs(0x8D, FRAME_WRAM + 1)
    a.b(0xA9, FRAME_STUB >> 8).abs(0x8D, FRAME_WRAM + 2)
    a.label("oi_r").b(0x60)
    # OMFR (the armed play frame while OMBF, before the pad's copy): out of his room, off; the pad turned round; the
    # phase's step
    a.label("omfr").b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "of_x").b(0xA5, 0xEB, 0xC9, room).br(0xF0, "of_1")
    a.label("of_x").b(0xA9, 0x00).abs(0x8D, OMBF).abs(0x8D, REV)
    a.label("of_r").b(0x60)
    a.label("of_1").abs(0xAD, REV).br(0xF0, "of_j").abs(0xCE, REV)
    for z in (0xF8, 0xFA):
        a.b(0xA5, z, 0x29, 0x0F, 0xAA).abs(0xBD, "revt").b(0x85, 0x00, 0xA5, z, 0x29, 0xF0, 0x05, 0x00, 0x85, z)
    a.label("of_j").abs(0xAC, OMBF).abs(0xB9, "jt_hi").b(0x48).abs(0xB9, "jt_lo").b(0x48, 0x60)
    names = ["of_r"] + [f"ph{i}" for i in range(1, len(phases) + 1)]
    a.label("jt_lo").out += [("lo", n + "_1") for n in names]
    a.label("jt_hi").out += [("hi", n + "_1") for n in names]
    # REVT: a pad's low nibble turned round (R<->L, D<->U)
    a.label("revt").b(*[((v & 1) << 1) | ((v >> 1) & 1) | ((v & 4) << 1) | ((v >> 1) & 4) for v in range(16)])
    for i, (k, arg) in enumerate(phases, 1):
        a.label(f"ph{i}")
        if k == "talk":
            a.abs(0xAD, 0x0350).b(0xC9, PERSON).br(0xD0, f"t{i}r")
            a.b(0xA9, 2 * quote).abs(0x8D, 0x0415).b(0xA5, 0xAD, 0xC9, 0x02).br(0xD0, f"t{i}r")
            a.b(0xA9, WAIT).abs(0x8D, OT).abs(0xEE, OMBF)
            a.label(f"t{i}r").b(0x60)
        elif k == "gwait":   # (Ganon dying: the room item hidden - his death shows it)
            a.b(0xA9, 0xFF, 0x85, ITEM_ST).abs(0xCE, OT).br(0xD0, f"w{i}r").abs(0xEE, OMBF)
            a.label(f"w{i}r").b(0x60)
        elif k == "wait":
            a.abs(0xCE, OT).br(0xD0, f"w{i}r").abs(0xEE, OMBF)
            a.label(f"w{i}r").b(0x60)
        elif k == "erase":
            row = TEXT_ROWS[arg]
            at = 0x2000 + 32 * row + TEXT_COLS[0]
            n = TEXT_COLS[1] - TEXT_COLS[0]
            a.abs(0xAD, 0x0301).br(0xF0, f"e{i}g").b(0x60)
            a.label(f"e{i}g").b(0xA9, at >> 8).abs(0x8D, 0x0302).b(0xA9, at & 0xFF).abs(0x8D, 0x0303)
            a.b(0xA9, n).abs(0x8D, 0x0304).b(0xA0, 0x00)
            a.label(f"e{i}l").abs(0xB9, f"e{i}p").b(0x85, 0x00).abs(0xB9, f"e{i}h").b(0x85, 0x01)
            a.b(0x84, 0x02, 0xA0, 0x00, 0xB1, 0x00, 0xA4, 0x02).abs(0x99, 0x0305)
            a.b(0xC8, 0xC0, n).br(0x90, f"e{i}l")
            a.b(0xA9, 0xFF).abs(0x99, 0x0305).b(0xA9, n + 3).abs(0x8D, 0x0301).abs(0xEE, OMBF).b(0x60)
            ps = [PLAY + 22 * c + (row - 8) for c in range(*TEXT_COLS)]
            a.label(f"e{i}p").b(*[p & 0xFF for p in ps])
            a.label(f"e{i}h").b(*[p >> 8 for p in ps])
        elif k == "up":
            a.b(0xA9, uk.index(arg)).abs(0x20, "upl").br(0x90, f"u{i}r").abs(0xEE, OMBF)
            a.label(f"u{i}r").b(0x60)
        elif k == "swap":   # (every object but Link gone, a Patra where he stood - its work arrays as a room's load
            #  leaves them: the words' box used them, $045F its ring's size, ...)
            a.abs(0xAD, 0x0071).b(0x85, 0x0C).abs(0xAD, 0x0085).b(0x85, 0x0D).abs(0x20, "clr")
            a.b(0xA2, 0x01, 0xA9, PATRA).abs(0x20, 0xFEB3).b(0xA5, 0x0C).abs(0x8D, 0x0071).b(0xA5, 0x0D)
            a.abs(0x8D, 0x0085).b(0xA9, 0x00)
            for base in (0x0412, 0x041F, 0x042C, 0x0437, 0x0444, 0x0451, 0x045E, 0x046B, 0x0478):
                a.abs(0x8D, base + 1)
            a.abs(0xEE, OMBF).b(0x60)
        elif k == "eyes":   # (all 8 out: arg of them kept, evenly as can be; their health, frames; his)
            keep = {4: (2, 4, 6, 8), 6: (2, 3, 4, 6, 7, 8)}[arg]
            hp = SC.hp(EYE, FLAME_HP if arg == 4 else FAIRY_HP)
            a.b(0xA5, 0xAD).br(0xD0, f"y{i}g").b(0x60)
            a.label(f"y{i}g").b(0xA0, 0x0B)
            a.label(f"y{i}l").abs(0xB9, 0x034F).b(0xC9, EYE).br(0xF0, f"y{i}e").b(0xC9, EYE + 1).br(0xD0, f"y{i}n")
            a.label(f"y{i}e").abs(0xB9, f"y{i}k").br(0xD0, f"y{i}h").b(0xA9, 0x00).abs(0x99, 0x034F).br(0xF0, f"y{i}n")
            a.label(f"y{i}h").b(0xA9, hp).abs(0x99, 0x0485)
            a.label(f"y{i}n").b(0x88).br(0xD0, f"y{i}l")
            for f, t in zip(EYE_FRAMES, (EYE_T, EYE_T + 2) if arg == 4 else (EYE_T, EYE_T)):
                a.b(0xA9, t).abs(0x8D, TILES + f)
            a.b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT)
            if arg == 6:
                a.abs(0x20, "fpal")                         # (the twins' colors: sprite palette 3)
            a.b(0xA9, CENTER_T).abs(0x8D, TILES + PAT_FRAME).b(0xA9, 0x02).abs(0x8D, PALT + PAT_FRAME)
            a.b(0xA9, OM_HP).abs(0x8D, 0x0486).abs(0x8D, OHP).b(0xA9, SHOT_T).abs(0x8D, OBT).abs(0xEE, OMBF).b(0x60)
            a.label(f"y{i}k").b(*[1 if s in keep else 0 for s in range(12)])
        elif k == "fight":  # (arg 1: flames, beams; 2: fairies, twins)
            a.b(0xA9, 0x02).abs(0x8D, PATF).abs(0x20, "eyes").b(0x85, 0x0E).abs(0x20, "ring")
            if arg == 2:
                a.abs(0x20, "twhit")
            a.b(0xA5, 0x0E).br(0xD0, f"f{i}s")
            a.b(0xA9, OM_HP, 0x38).abs(0xED, 0x0486).b(0x85, 0x0F).abs(0xAD, OHP).b(0x38, 0xE5, 0x0F)
            a.br(0xB0, f"f{i}h").b(0xA9, 0x00)
            a.label(f"f{i}h").abs(0x8D, OHP).b(0xA9, OM_HP).abs(0x8D, 0x0486).abs(0xAD, OHP).br(0xD0, f"f{i}s")
            a.abs(0xEE, OMBF).b(0x60)
            a.label(f"f{i}s").abs(0xAD, 0x066C).br(0xD0, f"f{i}r").abs(0xCE, OBT).br(0xD0, f"f{i}r")
            a.b(0xA9, SHOT_T).abs(0x8D, OBT).b(0xA9, arg - 1, 0x85, 0x07)        # ($07: 0 beams, 1 twins)
            a.b(0xA5, 0x0E).br(0xF0, f"f{i}4").b(0xC9, 0x03 if arg == 1 else 0x05)
            a.br(0x90, f"f{i}2").abs(0x4C, "shot1")
            a.label(f"f{i}2").abs(0x4C, "shot2")
            a.label(f"f{i}4").abs(0x4C, "shot4")
            a.label(f"f{i}r").b(0x60)
        elif k == "freeze":  # (arg: the potion's palette; the shots gone; Link stunned, he still)
            a.b(0xA9, arg).abs(0x8D, PATF).b(0xA9, HOLD_STUN).abs(0x8D, STUN)
            a.abs(0xAD, 0x03BD).br(0xF0, f"z{i}s").abs(0x8D, OSPD)
            a.label(f"z{i}s").b(0xA9, 0x00).abs(0x8D, 0x03BD).b(0xA0, 0x0B)
            a.label(f"z{i}l").abs(0xB9, 0x034F).b(0xC9, BEAM).br(0xF0, f"z{i}k").b(0xC9, BAT).br(0xD0, f"z{i}n")
            a.label(f"z{i}k").b(0xA9, 0x00).abs(0x99, 0x034F)
            a.label(f"z{i}n").b(0x88).br(0xD0, f"z{i}l").abs(0x8D, 0x034C).abs(0xEE, OMBF).b(0x60)
        elif k == "potion":  # (an eye still over his head, its tile the potion's; the sound)
            a.abs(0x20, 0xFEBB).br(0xD0, f"p{i}g").b(0x60)
            a.label(f"p{i}g").b(0x98, 0xAA, 0xA9, EYE).abs(0x20, 0xFEB3).b(0xA9, 0x01, 0x95, 0xAC, 0xA9, 0x00)
            a.abs(0x9D, 0x03BC).abs(0x9D, 0x0405).b(0xA9, 0xFF).abs(0x9D, 0x04B2).abs(0x9D, 0x0485)
            a.abs(0xAD, 0x0071).b(0x95, 0x70).abs(0xAD, 0x0085).b(0x38, 0xE9, 0x12, 0x95, 0x84)
            for f in EYE_FRAMES:
                a.b(0xA9, EYE_T).abs(0x8D, TILES + f)
            a.b(0xA9, HOLD_STUN).abs(0x8D, STUN)
            a.b(0xA9, POT_SND).abs(0x8D, 0x0604).b(0xA9, POT_T).abs(0x8D, OT).abs(0xEE, OMBF).b(0x60)
        elif k == "hold":    # (the potion out: it gone, his speed back)
            a.b(0xA9, HOLD_STUN).abs(0x8D, STUN)
            a.b(0xA9, 0x00).abs(0x8D, 0x03BD).abs(0xAD, OT).b(0x29, 0x03).br(0xD0, f"h{i}s").abs(0xAD, OT)
            a.b(0xC9, POT_T - 64).br(0x90, f"h{i}s").b(0xA9, POT_SND).abs(0x8D, 0x0604)    # (the refill's beeps)
            a.label(f"h{i}s").abs(0xCE, OT).br(0xD0, f"h{i}r")
            a.b(0xA9, 0x00).abs(0x8D, STUN).abs(0xAD, OSPD).abs(0x8D, 0x03BD).b(0xA0, 0x0B)
            a.label(f"h{i}l").abs(0xB9, 0x034F).b(0xC9, EYE).br(0xD0, f"h{i}n").b(0xA9, 0x00).abs(0x99, 0x034F)
            a.label(f"h{i}n").b(0x88).br(0xD0, f"h{i}l").abs(0xEE, OMBF)
            a.label(f"h{i}r").b(0x60)
        elif k == "ganon":   # (the old man - the Patra's center, set up already - to slot 2, every other object gone;
            #  Ganon in slot 1, his colors; the old man never hurt, still, away)
            a.b(0xA0, 0x0B, 0xA9, 0x00)
            a.label(f"n{i}c").abs(0x99, 0x034F).abs(0x99, 0x00AC).b(0x88, 0xC0, 0x02).br(0xB0, f"n{i}c")
            a.abs(0x8D, 0x034C)
            for base in SLOT_ARRAYS:
                a.abs(0xAD, base + 1).abs(0x8D, base + 2)
            a.b(0xA2, 0x01, 0xA9, GANON).abs(0x20, 0xFEB3)
            a.b(0xA9, 0x00).abs(0x8D, 0x0406).abs(0x8D, 0x0493).b(0xA9, 0xFA).abs(0x8D, 0x04B3)
            a.b(0xA9, 0x81).abs(0x8D, 0x04C0).b(0xA9, SC.hp(GANON, 0xF0)).abs(0x8D, 0x0486)
            a.b(0xA9, 0x78).abs(0x8D, 0x0071).b(0xA9, 0x6D).abs(0x8D, 0x0085)
            a.b(0xA9, 0x02).abs(0x8D, 0x0445).b(0xA9, 0x00).abs(0x8D, 0x042C + 1).abs(0x8D, 0x04F0 + 1)
            a.b(0xA9, 0x01, 0x85, 0x29)                     # (as gambit.ganon's hard fight brings him back)
            a.b(0xA9, 0x00).abs(0x8D, 0x03BE).b(0xA9, 0xFF).abs(0x8D, 0x04B4).abs(0x8D, 0x0487)
            a.b(0xA9, 0xF8, 0x85, 0x86).abs(0x8D, OLDI).b(0xA9, 0x78, 0x85, 0x72).abs(0x8D, OSPD)
            a.b(0xA9, HIDE_T).abs(0x8D, OT).b(0xA9, 0x00).abs(0x8D, OBT).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT)
            a.abs(0x20, "gpal").abs(0xEE, OMBF).b(0x60)
        elif k == "gfight":  # (Ganon gone: the stairs; the old man's turns: away HIDE_T, the next shot's tiles sent,
            #  then on a square SHOW_T, firing 4 ways as he comes; pinned where he is each frame: OSPD x, OLDI y;
            #  OBT bit 0 the shot's kind, bits 1 / 2 its tiles sent, bit 3 shown)
            a.abs(0xAD, 0x0350).b(0xC9, GANON).br(0xD0, f"g{i}d").abs(0xAD, 0x042C + 1).br(0xF0, f"g{i}a")
            a.label(f"g{i}d").b(0xA9, 0x00).abs(0x8D, 0x0351).b(0xA9, GANON_DIE).abs(0x8D, OT).abs(0xEE, OMBF).b(0x60)
            a.label(f"g{i}a").abs(0xAD, 0x034F + 2).b(0xC9, PATRA).br(0xF0, f"g{i}b").b(0x60)
            a.label(f"g{i}b").b(0xA9, 0x00).abs(0x8D, 0x03BE).abs(0xAD, OSPD).b(0x85, 0x72).abs(0xAD, OLDI)
            a.b(0x85, 0x86).abs(0xCE, OT).br(0xF0, f"g{i}t")
            a.label(f"g{i}r").b(0x60)
            a.label(f"g{i}t").abs(0xAD, OBT).b(0x29, 0x08).br(0xD0, f"g{i}h")
            a.abs(0x20, "spot").b(0xA5, 0x72).abs(0x8D, OSPD).b(0xA5, 0x86).abs(0x8D, OLDI)
            a.abs(0xAD, OBT).b(0x09, 0x08).abs(0x8D, OBT).b(0xA9, SHOW_T).abs(0x8D, OT)
            a.b(0xA9, 0x00, 0x85, 0x07).abs(0xAD, OBT).b(0x4A).br(0x90, f"g{i}w").abs(0x4C, "shot4")
            a.label(f"g{i}w").abs(0x4C, "twinx")
            a.label(f"g{i}h").b(0xA9, 0xF8, 0x85, 0x86).abs(0x8D, OLDI).b(0xA9, HIDE_T).abs(0x8D, OT)
            a.abs(0xAD, OBT).b(0x49, 0x01, 0x29, 0x01).abs(0x8D, OBT).b(0x60)   # (the other kind next)
        elif k == "stairs":  # (the old man gone; the stairs on EXIT_SQ - their four tiles, the room's and the screen's)
            a.abs(0xAD, 0x0301).br(0xF0, f"s{i}g").b(0x60)
            a.label(f"s{i}g").b(0xA9, 0x00).abs(0x8D, 0x0351).b(0xA9, 0xFF, 0x85, ITEM_ST)
            c, r = LAST.get("exit", EXIT)
            r -= 3                  # (EXIT_SQ's way: the stairs' square, Link's feet below it)
            p = PLAY + 44 * c + 2 * r
            for off, t in ((0, 0x70), (1, 0x71), (22, 0x72), (23, 0x73)):
                a.b(0xA9, t).abs(0x8D, p + off)
            nt = 0x2100 + 64 * r + 2 * c
            rec = [nt >> 8, nt & 0xFF, 2, 0x70, 0x72, (nt + 32) >> 8, (nt + 32) & 0xFF, 2, 0x71, 0x73, 0xFF]
            for j, v in enumerate(rec):
                a.b(0xA9, v).abs(0x8D, 0x0302 + j)
            a.b(0xA9, len(rec) - 1).abs(0x8D, 0x0301).abs(0xEE, OMBF).b(0x60)
        else:               # done (the room item kept hidden)
            a.b(0xA9, 0xFF, 0x85, ITEM_ST, 0x60)
    # RING ($0E the eyes up): the eyes on a ring round him, evenly (their own orbit off: speed 0; the ring turns, OT
    # its angle; RING_R px) - the Patra's own orbit swings wide and out of the room
    a.label("ring").abs(0xEE, OT).b(0xA5, 0x0E).br(0xF0, "rg_r").b(0x0A, 0x85, 0x0C, 0x0A, 0x65, 0x0C, 0x85, 0x0C)   # ($0C: n * 6)
    a.b(0xA0, 0x0B)
    a.label("rg_l").abs(0xB9, 0x034F).b(0xC9, EYE).br(0xF0, "rg_e").b(0xC9, EYE + 1).br(0xD0, "rg_n")
    a.label("rg_e").b(0xA9, 0x00).abs(0x99, 0x03BC).b(0xA6, 0x0C).abs(0xAD, OT).b(0x4A, 0x4A).abs(0x7D, "rg_off")
    a.b(0x29, 0x1F, 0xAA).abs(0xBD, "rg_cos").b(0x18).abs(0x6D, 0x0071).b(0x69, 0x04).abs(0x99, 0x0070)
    a.abs(0xBD, "rg_sin").b(0x18).abs(0x6D, 0x0085).abs(0x99, 0x0084).b(0xE6, 0x0C)
    a.label("rg_n").b(0x88).br(0xD0, "rg_l")
    a.label("rg_r").b(0x60)
    import math
    a.label("rg_off").b(*[round(32 * k / n) & 0x1F if k < n else 0 for n in range(0, 8) for k in range(6)])
    a.label("rg_cos").b(*[round(RING_R * math.cos(2 * math.pi * i / 32)) & 0xFF for i in range(32)])
    a.label("rg_sin").b(*[round(RING_R * math.sin(2 * math.pi * i / 32)) & 0xFF for i in range(32)])
    # EYES: A = the Patra's eyes up
    a.label("eyes").b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("ey_l").abs(0xB9, 0x034F).b(0xC9, EYE).br(0xF0, "ey_o").b(0xC9, EYE + 1).br(0xD0, "ey_n")
    a.label("ey_o").b(0xE6, 0x0E)
    a.label("ey_n").b(0x88).br(0xD0, "ey_l").b(0xA5, 0x0E, 0x60)
    # CLR: every object but Link gone (their states 0: a new Patra's eyes start from it), the shots' count 0
    a.label("clr").b(0xA0, 0x0B, 0xA9, 0x00)
    a.label("cl_l").abs(0x99, 0x034F).abs(0x99, 0x00AC).abs(0x99, 0x0028).abs(0x99, 0x003D).abs(0x99, 0x0405)
    a.b(0x88).br(0xD0, "cl_l").abs(0x8D, 0x034C).b(0x60)
    # TWHIT: Link hurt last frame (his invincibility up since) with a twin by him then (OLDI: bit 7 a twin by him,
    # bits 0-6 his invincibility, as last frame) - the pad round REV_T frames ($0C / $0D used)
    a.label("twhit").abs(0xAD, OLDI).b(0x29, 0x80, 0x85, 0x0C).abs(0xAD, OLDI).b(0x29, 0x7F, 0x85, 0x0D)
    a.b(0xA2, 0x00, 0xA0, 0x0B)
    a.label("th_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "th_n").abs(0xB9, 0x00AC).b(0xC9, TWIN_ST).br(0xD0, "th_n")
    a.abs(0xB9, 0x0070).b(0x38, 0xE5, 0x70, 0x18, 0x69, 0x18, 0xC9, 0x30).br(0xB0, "th_n")
    a.abs(0xB9, 0x0084).b(0x38, 0xE5, 0x84, 0x18, 0x69, 0x18, 0xC9, 0x30).br(0xB0, "th_n").b(0xA2, 0x80)
    a.label("th_n").b(0x88).br(0xD0, "th_l")
    a.abs(0xAD, 0x04F0).b(0x29, 0x7F, 0x86, 0x0B, 0x05, 0x0B).abs(0x8D, OLDI)
    a.abs(0xAD, 0x04F0).b(0x29, 0x7F, 0xC5, 0x0D).br(0xF0, "th_r").br(0x90, "th_r")
    a.b(0xA5, 0x0C).br(0xF0, "th_r").b(0xA9, REV_T).abs(0x8D, REV)
    a.label("th_r").b(0x60)
    # SHOT1/2/4: the shots from him (slot 1, or the eye in slot 2 while Ganon is out): 1 at Link (the way he's nearer
    # to lined up), 2 (across and up or down, his way), 4 (every way)
    a.label("shot1").abs(0x20, "ways").b(0xA5, 0x09, 0xA6, 0x0A, 0xE4, 0x0B).br(0x90, "s1_v").b(0xA5, 0x08)
    a.label("s1_v").abs(0x4C, "beam")
    a.label("shot2").abs(0x20, "ways").b(0xA5, 0x08).abs(0x20, "beam").b(0xA5, 0x09).abs(0x4C, "beam")
    a.label("shot4").b(0xA9, 0x01).abs(0x20, "beam").b(0xA9, 0x02).abs(0x20, "beam").b(0xA9, 0x04).abs(0x20, "beam")
    a.b(0xA9, 0x08).abs(0x4C, "beam")
    # WAYS: $08 across at Link, $09 up/down at Link, $0A |dx|, $0B |dy| (from the shooter, SRC)
    a.label("ways").abs(0x20, "src").b(0xA5, 0x70, 0x38).abs(0xF9, 0x0070).b(0xA2, 0x01).br(0xB0, "wa_x")
    a.b(0x49, 0xFF, 0x69, 0x01, 0xA2, 0x02)
    a.label("wa_x").b(0x85, 0x0A, 0x86, 0x08, 0xA5, 0x84, 0x38).abs(0xF9, 0x0084).b(0xA2, 0x04).br(0xB0, "wa_y")
    a.b(0x49, 0xFF, 0x69, 0x01, 0xA2, 0x08)
    a.label("wa_y").b(0x85, 0x0B, 0x86, 0x09, 0x60)
    # SRC: Y = the shooter (Ganon out: the eye in slot 2)
    a.label("src").b(0xA0, 0x01).abs(0xAD, 0x0350).b(0xC9, GANON).br(0xD0, "sr_r").b(0xA0, 0x02)
    a.label("sr_r").b(0x60)
    # BEAM (A the way): the red Wizzrobe's beam from the shooter (bank 4's MakeBeam)
    a.label("beam").b(0x85, 0x0C, 0xA6, 0x07).br(0xF0, "bm_b").abs(0x4C, "tdir")    # ($07 set: a twin that way)
    a.label("bm_b").abs(0x20, 0xFEBB).br(0xF0, "bm_r").abs(0xAD, 0x034C).b(0xC9, 0x04).br(0xB0, "bm_r")
    a.abs(0xEE, 0x034C).b(0x84, 0x0D).abs(0x20, "src").b(0xA6, 0x0D, 0xA9, BEAM).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x10, 0x95, 0xAC, 0xA9, 0x00, 0x95, 0x28, 0xA5, 0x0C, 0x95, 0x98)
    a.abs(0xB9, 0x0070).b(0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84).b(0xA9, 0x04).abs(0x8D, 0x0604)
    a.label("bm_r").b(0x60)
    # TW_MK (X the slot): a BAT (TWIN_ST, no cloud, untouchable by weapons); TW_ST: its state, its way's flip, the sound
    a.label("tw_st").b(0xA9, TWIN_ST, 0x95, 0xAC, 0xA9, 0x01).abs(0xBC, 0x0412).br(0x10, "tw_d").b(0xA9, 0x02)
    a.label("tw_d").b(0x95, 0x98, 0xA9, 0x04).abs(0x8D, 0x0604).b(0x60)
    a.label("tw_mk").b(0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00, 0x95, 0x28).abs(0x9D, 0x0492).abs(0x9D, 0x0405)
    a.b(0x95, 0x3D).abs(0x9D, 0x0485).abs(0x9D, 0x0451).abs(0x9D, 0x045E).b(0xA9, 0xFF).abs(0x9D, 0x04B2)
    a.b(0xA9, 0xA9).abs(0x9D, 0x04BF).b(0x60)
    # TDIR (A the way, as a beam's: 1 R, 2 L, 4 D, 8 U): a twin from him that way, as the Wizzrobe's beam goes
    a.label("tdir").b(0xA2, 0x00)
    a.label("td_l").b(0x4A).br(0xB0, "td_g").b(0xE8).br(0xD0, "td_l")
    a.label("td_g").b(0x86, 0x0B).abs(0x4C, "txone")
    # TWINX: 4 twins from him, one each way; TXONE: one, the way $0B (0 R, 1 L, 2 D, 3 U; TWIN_SPD)
    a.label("twinx").b(0xA9, 0x00, 0x85, 0x0B)
    a.label("tx_l").abs(0x20, "txone").b(0xE6, 0x0B, 0xA5, 0x0B, 0xC9, 0x04).br(0x90, "tx_l").b(0x60)
    a.label("txone").abs(0x20, 0xFEBB).br(0xF0, "tx_r").b(0x84, 0x0D).abs(0x20, "src").abs(0xB9, 0x0070).b(0x85, 0x04)
    a.abs(0xB9, 0x0084).b(0x85, 0x05, 0xA6, 0x0D).abs(0x20, "tw_mk").b(0xA5, 0x04, 0x95, 0x70, 0xA5, 0x05, 0x95, 0x84)
    a.b(0xA4, 0x0B)
    for arr, tab in ((0x0412, "txh"), (0x041F, "txl"), (0x0437, "tyh"), (0x0444, "tyl")):
        a.abs(0xB9, tab).abs(0x9D, arr)
    a.abs(0x4C, "tw_st")
    a.label("tx_r").b(0x60)
    sp = TWIN_SPD
    vx = [sp, -sp, 0, 0]
    vy = [0, 0, sp, -sp]
    a.label("txh").b(*[(v >> 8) & 0xFF for v in vx])
    a.label("txl").b(*[v & 0xFF for v in vx])
    a.label("tyh").b(*[(v >> 8) & 0xFF for v in vy])
    a.label("tyl").b(*[v & 0xFF for v in vy])
    # SPOT: the eye in slot 2 on a random floor square ($74: PlayAreaTiles' square tile) 48 px or more from Link
    a.label("spot").b(0xA9, 0x10, 0x85, 0x0F)
    a.label("sp_l").b(0xC6, 0x0F).br(0xF0, "sp_r").b(0xA5, 0x18, 0x45, 0x19, 0x65, 0x0F, 0x85, 0x18)
    a.b(0x29, 0x0F, 0xC9, 0x0C).br(0xB0, "sp_l").b(0x18, 0x69, 0x02, 0x85, 0x00)          # (column 2-13)
    a.b(0xA5, 0x19, 0x65, 0x0F, 0x85, 0x19, 0x29, 0x07).br(0xF0, "sp_l").b(0xC9, 0x08).br(0xB0, "sp_l")
    a.b(0x18, 0x69, 0x01, 0x85, 0x01)                                                     # (row 2-8)
    a.b(0xA5, 0x00, 0x0A, 0x0A, 0x0A, 0x0A, 0x85, 0x02, 0x38, 0xE5, 0x70).br(0xB0, "sp_a").b(0x49, 0xFF, 0x69, 0x01)
    a.label("sp_a").b(0x85, 0x03, 0xA5, 0x01, 0x0A, 0x0A, 0x0A, 0x0A, 0x69, 0x3D, 0x85, 0x04, 0x38, 0xE5, 0x84)
    a.br(0xB0, "sp_b").b(0x49, 0xFF, 0x69, 0x01)
    a.label("sp_b").b(0x18, 0x65, 0x03, 0xC9, 0x30).br(0x90, "sp_l")
    a.b(0xA5, 0x02).abs(0x8D, 0x0072).b(0xA5, 0x04).abs(0x8D, 0x0086)
    a.label("sp_r").b(0x60)
    # GPAL / FPAL: Ganon's colors, the fairies', into sprite palette 3 (the tile buffer)
    for lab, cols in (("gpal", GANON_PAL), ("fpal", FAIRY_PAL)):
        a.label(lab).abs(0xAE, 0x0301)
        for j, v in enumerate([0x3F, 0x1C, 4, *cols, 0xFF]):
            a.b(0xA9, v).abs(0x9D, 0x0302 + j)
        a.b(0x8A, 0x18, 0x69, 0x07).abs(0x8D, 0x0301).b(0x60)
    # UPL (A the upload): its 32 bytes to its tile through the empty tile buffer; C set when sent
    a.label("upl").b(0xAA).abs(0xAD, 0x0301).br(0xF0, "up_g").b(0x18, 0x60)
    a.label("up_g").abs(0xBD, "u_hi").abs(0x8D, 0x0302).abs(0xBD, "u_lo").abs(0x8D, 0x0303).b(0xA9, 0x20)
    a.abs(0x8D, 0x0304).abs(0xBD, "u_pl").b(0x85, 0x00).abs(0xBD, "u_ph").b(0x85, 0x01, 0xA0, 0x1F)
    a.label("up_l").b(0xB1, 0x00).abs(0x99, 0x0305).b(0x88).br(0x10, "up_l")
    a.b(0xA9, 0xFF).abs(0x8D, 0x0325).b(0xA9, 0x23).abs(0x8D, 0x0301).b(0x38, 0x60)
    a.label("u_hi").b(*[(16 * ups[k][0]) >> 8 for k in uk])
    a.label("u_lo").b(*[(16 * ups[k][0]) & 0xFF for k in uk])
    a.label("u_pl").out += [("lo", "pt_" + ups[k][1]) for k in uk]
    a.label("u_ph").out += [("hi", "pt_" + ups[k][1]) for k in uk]
    for name, data in pat.items():
        a.label("pt_" + name).b(*data)
    for n in names:
        a.labels[n + "_1"] = a.labels[n] - 1
    return a


def install(rom: bytearray, quote: int, src: bytes) -> None:
    """The fight's code in bank 10 (bank 9 has no room for it: the 256 KB build's banks 10-14 are free), reached from
    bank 9's OMIN / OMFR (the gate's FNs, before gambit.relics.install places the extensions) by TO10: LDA #10 /
    JSR SWITCH goes on in bank 10 at the next address - the same bytes there: JSR GO10 / LDA #9 / JSR SWITCH - and
    back in bank 9 at the RTS after them (Y: 0 OMIN, 1 OMFR)."""
    from . import relics as RL, rom as R, space
    from .asm import Asm
    room = LAST["room"]
    ten = bank9(space.next_free(rom, "bank10"), room, quote, src)
    ten.label("go10").b(0xC0, 0x00).br(0xD0, "g10f").abs(0x4C, "omin")
    ten.label("g10f").abs(0x4C, "omfr")
    assert space.alloc(rom, "bank10", ten.bytes()) == ten.org
    go10 = ten.labels["go10"]

    def make(org):
        a = Asm(org)
        a.label("omin").b(0xA0, 0x00).br(0xF0, "to10")
        a.label("omfr").b(0xA0, 0x01)
        a.label("to10").b(0xA9, 10).abs(0x20, RL.SWITCH)
        mid = a.org + len(a.out)
        tail = Asm(mid).abs(0x20, go10).b(0xA9, 0x09).abs(0x20, RL.SWITCH).bytes()
        a.b(*tail).b(0x60)
        assert mid > space.next_free(rom, "bank10"), "TO10 over bank 10's code"
        rom[R.off(10, mid):R.off(10, mid) + len(tail)] = tail
        return a
    RL.extend9(rom, {FN_OMIN: "omin", FN_OMFR: "omfr"}, make)
