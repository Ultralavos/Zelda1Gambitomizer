"""The rare gold Aquamentus' seed (owner 2026-12-11; gambit.enemies2's GAQ: 1 seed in 100 with shrines on).

Where: a room of its own in one of the four shrines (where(): the seed's shrine, A-D), a dead end off another of its
rooms (gambit.shrines' _rare_room); that room's door to it a shutter that opens only once Link is at the seed's level
(LEVELS: "LV-N" 3-10; RROOM, from gambit.leveling's room hook, as each room loads). The shrine's guardian is its own.

The old men: three more caves, on screens that overworld doesn't use (Gambit: drawn as some quest's map has them;
Chaos: 78 screens instead of 75; the first or second quest: screens with a way in on the other quest's map), each an
old man, each marked whatever the markers' mode (settle: each on a screen with a marker's way in). Until the gold
Aquamentus is slain (the file's flags $067B bit 4, SLAIN: set as it dies) the first says "THERE IS A RARE AQUAMENTUS.
SLAY HIM AND RETURN TO ME.", the second "A RARE BEAST IS IN SHRINE N.", the third "A RARE BEAST MAY APPEAR AT LEVEL
N OR HIGHER."; then the first gives the letter ("SHOW THIS TO THE OLD MAN IN LEVEL 9."), the second the bow (a red
potion if Link has it), the third the silver arrows (a red potion if he has them) - each "YOU SLEW IT! TAKE THIS." -
once (the screen's own item-taken bit, the game's).

How: the three screens lead to RARE_DEST (no cave's) while the overworld is dealt, then become the letter cave's
type (finish: their order the old men's). gambit.offers' SHOP (a cave's start, bank 1) asks bank 9's RCAVE first
(stub's): on one of them, the old man, his words (gambit.hints' text: quotes past the hints', words()) and his ware
(the cave table in RAM, as SHOP writes the shops'). No shrine secret on a rare seed (bank 1's room)."""
from .asm import Asm

RARE_DEST = 0x24                        # (no cave's: the three screens' while the overworld is dealt)
LETTER_CAVE = 0x18                      # (their cave: an old man, one ware, taken once)
SLAIN, SLAIN_BIT = 0x067B, 0x10         # the file's flags (saved; gambit.deck.FLAG): bit 4 the gold one slain
FN_RCAVE = 0x57
EXTRA = 3
OLD_MAN = 0x6A
ROOM_FLAGS, TAKEN = 0x067F, 0x10        # the overworld's screens' flags (gambit.deck): the item taken
WARES, PRICES = 0x6A7E, 0x6ABA          # the cave table in RAM (3 a cave)
LETTER, BOW_ITEM, SILVER, RED_POTION = 0x15, 0x0A, 0x09, 0x20
HAS_BOW, ARROW_KIND = 0x065A, 0x0659    # (Link's bow; his arrows: 2 silver)
WORDS = (["THERE IS A RARE", "AQUAMENTUS. SLAY HIM", "AND RETURN TO ME."],
         ["SHOW THIS TO THE OLD", "MAN IN LEVEL 9."],
         ["YOU SLEW IT!", "TAKE THIS."])
FN_RROOM = 0x58
OPEN_REQ = 0x04CE                       # (the room's shutters open: gambit.ganon's)
LEVELS = (3, 10)                        # (owner 2026-12-11: the level its shutter opens at, Link's "LV-N")
SCREENS = []                            # (the last build's, in the old men's order)


def where(seed) -> tuple:
    """(owner 2026-12-11) The rare seed's shrine (0-3: A-D) and the level (LEVELS) its room's shutter opens at."""
    import random
    r = random.Random(f"gambitomizer {seed} rare room")
    return r.randrange(4), r.randint(*LEVELS)


def words(shrine: int, level: int) -> list:
    """The old men's words: WORDS, then the bow one's and the silver arrows one's before it's slain (owner
    2026-12-11): its shrine, the level it may appear at."""
    return [list(w) for w in WORDS] + [["A RARE BEAST IS IN", f"SHRINE {'ABCD'[shrine]}."],
                                       ["A RARE BEAST MAY", f"APPEAR AT LEVEL {level}", "OR HIGHER."]]


def room9(org: int, shrine: int, frm: int, level: int) -> Asm:
    """RROOM (FN_RROOM, gambit.leveling's room hook: every room and screen loaded): in the shrine (SHRINE = shrine + 1),
    the room the rare one's is off, Link at the level (LVL + 1 >= level): its shutter opens (OPEN_REQ)."""
    from . import scaling as SC
    from .enemies2 import LVT, SWORD, RING, HEARTS
    from .shrines import SHRINE
    a = Asm(org)
    a.label("rroom").abs(0xAD, SHRINE).b(0xC9, shrine + 1).br(0xD0, "rr_x").b(0xA5, 0xEB, 0xC9, frm).br(0xD0, "rr_x")
    a.abs(0x20, "lvl").b(0xC9, level - 1).br(0x90, "rr_x")
    a.b(0xA9, 0x01).abs(0x8D, OPEN_REQ)
    a.label("rr_x").b(0x60)
    SC.lvl_code(a, LVT, SWORD, RING, HEARTS, False)
    return a


def pool(van: bytes, drawn, skip=()) -> list:
    """The screens with a way in on the first or second quest's map that a plan leaves out: no recorder's, none of
    the Chaos cards' (A12, the East Island, the raft isle), none in skip. Their names, in screen order."""
    from . import overworld as OW
    q2 = OW.second_quest(van)
    out = []
    for s in range(128):
        n = OW.name(s)
        if n in drawn or n in skip or n in ("A12",) + OW.ISLAND + OW.RAFT_ISLE or s in OW.RECORDER_SCREENS:
            continue
        if n in OW.DESIGNED and OW.DESIGNED[n][0] == "recorder":
            continue
        w = set(OW.ways_in(van, s, 1)) | set(OW.ways_in(q2, s, 2))
        if w and "recorder" not in w:
            out.append(n)
    return out


def gambit_plan(van: bytes, rng) -> dict:
    """The Gambit overworld's plan with EXTRA more screens (drawn as their map has them: a first quest's only way in
    keeps the first quest's tables), each to RARE_DEST."""
    from . import overworld as OW
    plan = OW.gambit_plan(van)
    q2 = OW.second_quest(van)
    picks = rng.sample(pool(van, plan["drawn"], plan["variants"]), EXTRA)
    for n in picks:
        s = OW.screen(n)
        plan["drawn"].add(n)
        plan["dest"][n] = RARE_DEST
        if OW.ways_in(van, s, 1) and not OW.ways_in(q2, s, 2):
            plan["first_quest"].add(s)
    return plan


MARKABLE = ("bomb", "candle", "bracelet", "grave", "recorder")   # (ways in with a marker's icon)


def quest_screens(rom: bytearray, van: bytes, quest: int, rng) -> list:
    """(owner 2026-12-11) The first or second quest's overworld: EXTRA screens with a way in on the other quest's map
    and none on this one (a marker's way: MARKABLE; none the second quest's table writes touch, no recorder's, not
    A12 / H5) get theirs, each to RARE_DEST. Their numbers."""
    from . import overworld as OW
    other, oq = (OW.second_quest(van), 2) if quest == 1 else (bytearray(van), 1)
    touched = {o % 0x80 for o in OW.Q2_OFFSETS} | {s for _, s, _ in OW.Q2_WRITES} | {OW.A12, OW.H5} | \
        set(OW.RECORDER_SCREENS)
    cands = [s for s in range(128) if s not in touched and not OW.ways_in(rom, s, quest, True)
             and rom[OW.D + s] == other[OW.D + s]
             and set(OW.ways_in(other, s, oq)) & set(MARKABLE[:4])
             and not set(OW.ways_in(other, s, oq)) & {"recorder", "armos", "waterfall"}]
    picks = sorted(rng.sample(cands, EXTRA))
    for s in picks:
        rom[OW.B + s] = RARE_DEST << 2 | rom[OW.B + s] & 3
        rom[OW.F + s] &= 0x3F
        assert OW.ways_in(rom, s, quest), OW.name(s)
    return picks


def _markable(rom, quest: int) -> set:
    from . import overworld as OW
    return {m[0] for m in OW.marks(rom, quest)}


def settle(rom: bytearray, quest: int, rng) -> None:
    """(owner 2026-12-11: their markers always drawn) After the deal: a RARE_DEST screen with no marker's way in
    trades its cave for that of a screen with one (an ordinary cave's: no level, not the wood sword's, no Any road).
    quest 0: the Gambit / Chaos overworld."""
    from . import overworld as OW
    mk = _markable(rom, quest)
    dest = lambda s: rom[OW.B + s] >> 2
    for s in [s for s in range(128) if dest(s) == RARE_DEST and s not in mk]:
        cands = [x for x in sorted(mk) if dest(x) >= 0x10 and dest(x) not in (RARE_DEST, OW.WOOD_SWORD, OW.ANY_ROAD)]
        x = rng.choice(cands)
        d = dest(x)
        rom[OW.B + x] = RARE_DEST << 2 | rom[OW.B + x] & 3
        rom[OW.B + s] = d << 2 | rom[OW.B + s] & 3


def marks(rom, screens, quest: int) -> list:
    """The three screens' markers, drawn whatever the markers' mode (gambit.markers' extra: least 0)."""
    from . import overworld as OW, markers as M
    out = []
    for s in screens:
        m = next(m for m in OW.marks(rom, quest) if m[0] == s)
        out.append(m + (M.NEED[m[3]][0], 0))
    return out


def finish(rom: bytearray) -> list:
    """The three screens (wherever the deal put RARE_DEST) become the letter cave's; their numbers, in order."""
    from . import overworld as OW
    out = [s for s in range(128) if rom[OW.B + s] >> 2 == RARE_DEST]
    assert len(out) == EXTRA, out
    for s in out:
        rom[OW.B + s] = LETTER_CAVE << 2 | rom[OW.B + s] & 3
    SCREENS[:] = out
    return out


def stub(rom: bytearray, at: int) -> int:
    """SHOP's JSR at at (bank 1) -> RCAVE's stub, where bank 1 has room (after gambit.hints: q0a's free): the cave
    (Y) the gate's argument, Y kept (RCAVE puts it back); 1: done (SHOP's caller's return), 0: SHOP goes on."""
    from . import rom as R, space
    from .relics import GATE
    st = Asm(0)
    st.b(0x98, 0xA2, FN_RCAVE).abs(0x20, GATE).br(0xF0, "n").b(0x68, 0x68).label("n").b(0x60)
    org = space.best_fit(rom, ("bank1e", "bank1c", "q01", "q07", "q0a", "bank1d", "bank1b", "bank1"),
                         {"rcave stub": st.bytes()})["rcave stub"]
    R.expect(rom, R.off(1, at), b"\x20\x00\x00", "SHOP's JSR to RCAVE's stub")
    rom[R.off(1, at) + 1:R.off(1, at) + 3] = bytes([org & 0xFF, org >> 8])
    return org


def bank9(org: int, screens, q0: int) -> Asm:
    """RCAVE (FN_RCAVE, from gambit.offers' SHOP; the gate's argument the cave): on one of the screens, 1 back (done):
    the old man, his words (quote q0 + 0-4: gambit.hints' text, words' order) and his one ware; else 0."""
    a = Asm(org)

    def answer(v, tag):
        a.label(tag).b(0xA9, v, 0xBA).abs(0xBC, 0x0106).abs(0x9D, 0x0106).b(0x60)   # (Y back: the cave)

    a.label("rcave").b(0xA5, 0xEB, 0xA2, EXTRA - 1)
    a.label("rc_l").abs(0xDD, "scr").br(0xF0, "rc_y").b(0xCA).br(0x10, "rc_l")
    answer(0, "rc_no")
    a.label("rc_y").b(0x86, 0x0C, 0xBA).abs(0xBD, 0x0106).b(0x85, 0x0D, 0x0A, 0x18, 0x65, 0x0D, 0x85, 0x0E)
    a.b(0xA9, OLD_MAN).abs(0x8D, 0x0350)
    a.b(0xA4, 0x0E, 0xA2, 0x02)                                     # (the three wares none, free)
    a.label("rc_e").abs(0xB9, WARES).b(0x29, 0xC0, 0x09, 0x3F).abs(0x99, WARES).b(0xA9, 0x00).abs(0x99, PRICES)
    a.b(0xC8, 0xCA).br(0x10, "rc_e")
    a.abs(0xAD, SLAIN).b(0x29, SLAIN_BIT).br(0xD0, "rc_s").b(0xA6, 0x0C).abs(0xBD, "pre").abs(0x8D, 0x0415)
    answer(1, "rc_ok")
    # (slain: his words; his ware unless taken - the bow / silver arrows a red potion when Link has them)
    a.label("rc_s").b(0xA6, 0x0C).abs(0xBD, "qid").abs(0x8D, 0x0415)
    a.b(0xA4, 0xEB).abs(0xB9, ROOM_FLAGS).b(0x29, TAKEN).br(0xD0, "rc_ok")
    a.abs(0xBD, "item").b(0x85, 0x0F, 0xE0, 0x01).br(0xD0, "rc_3").abs(0xAD, HAS_BOW).br(0xF0, "rc_p")
    a.b(0xA9, RED_POTION, 0x85, 0x0F).br(0xD0, "rc_p")
    a.label("rc_3").b(0xE0, 0x02).br(0xD0, "rc_p").abs(0xAD, ARROW_KIND).b(0xC9, 0x02).br(0x90, "rc_p")
    a.b(0xA9, RED_POTION, 0x85, 0x0F)
    a.label("rc_p").b(0xA4, 0x0E, 0xC8).abs(0xB9, WARES).b(0x29, 0xC0, 0x05, 0x0F).abs(0x99, WARES)
    a.abs(0x4C, "rc_ok")
    a.label("scr").b(*screens)
    a.label("qid").b(2 * (q0 + 1), 2 * (q0 + 2), 2 * (q0 + 2))
    a.label("pre").b(2 * q0, 2 * (q0 + 3), 2 * (q0 + 4))        # (before: the bow one's its shrine, the third its level)
    a.label("item").b(LETTER, BOW_ITEM, SILVER)
    return a
