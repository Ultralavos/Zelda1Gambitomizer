"""Enemy and boss health and levels (owner 2026-12-04, as Legend of Link's A.022): four options, each its own offset
for every enemy (or boss) kind, drawn by the seed.

  Enemy Health / Boss Health   normal, 2 (+/-2), 4 (+/-4), random (one of the three)
  Enemy Levels / Boss Levels   normal, 1 (+/-1), 2 (+/-2), random

Health: each kind's offset (-k..k) moves its health in the monsters' health table (bank 7 $FB4E, a nibble a type:
even types the high one; $10 a point, 0-15 points) and every health gambit.enemies / enemies2 give its leveled form.
Never the Dodongos (bombs, not health, beat them) nor Ganon (owner 2026-12-04). The slow and fast Octoroks roll
apart (owner 2026-12-04).
Levels: each New Enemies kind's offset (-k..k) moves the level it changes at (the level enemies see: LVL 0-15 =
Link's level - 1; kept to Lv3-16). The bosses with levels: Aquamentus, the Dodongos, the Gleeok (Ganon's guards and his fight never move).
Normal: every byte as before. Nothing runs in play: the values are the build's."""
import random

from . import rom as R

HP_MODES, LV_MODES = ("normal", "2", "4"), ("normal", "1", "2")
HP_TABLE = 0xFB4E                       # bank 7: InitObject's LDA $FB4E,Y (type / 2)

ENEMY_HP = {"lynel_blue": (0x01,), "lynel_red": (0x02,), "moblin_blue": (0x03,), "moblin_red": (0x04,),
            "goriya_blue": (0x05,), "goriya_red": (0x06,), "octorok_slow": (0x07,), "octorok_fast": (0x08,),
            "octorok_blue_slow": (0x09,), "octorok_blue_fast": (0x0A,), "darknut_red": (0x0B,), "darknut_blue": (0x0C,),
            "tektite_blue": (0x0D,), "tektite_red": (0x0E,), "leever_blue": (0x0F,), "leever_red": (0x10,),
            "zora": (0x11,), "vire": (0x12,), "zol": (0x13,), "gel": (0x14, 0x15), "pols": (0x16,),
            "likelike": (0x17,), "peahat": (0x1A,), "keese_blue": (0x1B,), "keese_red": (0x1C,),
            "keese_dark": (0x1D,), "armos": (0x1E,), "ghini": (0x21, 0x22), "wizzrobe_blue": (0x23,),
            "wizzrobe_red": (0x24,), "wallmaster": (0x27,), "rope": (0x28,), "stalfos": (0x2A,),
            "gibdo": (0x30,), "lanmola_red": (0x3A,), "lanmola_blue": (0x3B,), "moldorm": (0x41,)}
BOSS_HP = {"gohma_blue": (0x33,), "gohma_red": (0x34,), "digdogger_3": (0x38,), "digdogger_1": (0x39,),
           "digdogger_mini": (0x18,), "manhandla": (0x3C,), "aquamentus": (0x3D,), "gleeok": (0x42, 0x43, 0x44, 0x45),
           "gleeok_head": (0x46,), "patra": (0x47, 0x48), "patra_eye": (0x26,)}   # (no Dodongos $31 $32, no Ganon $3E)
ENEMY_LV = ("ropes_stalfos", "octorok_slow", "octorok_fast", "gibdo", "wizzrobe", "darknut", "moblin", "goriya", "keese", "zol")
BOSS_LV = ("aquamentus", "dodongo", "gleeok", "digdogger", "gohma", "digdogger1", "manhandla", "patra")     # (sorted: a new kind last keeps the others' draws)

CUR = {"hp": {}, "lv": {}, "prog": False}   # the build's offsets: type -> health points, kind -> levels; Progression


def _offsets(tag, seed, keys, k):
    if not k:
        return {key: 0 for key in keys}
    r = random.Random(f"gambitomizer {seed} {tag}")
    return {key: r.randint(-k, k) for key in sorted(keys)}


LEVEL_MODES = ("normal", "progression")
TRIFORCE = 0x0671                       # the triforce pieces Link holds (a bit each)


SHRINE_LV = 5                           # (owner 2026-12-09) a shrine's bosses see Link 5 levels higher


def lvl_code(a, lvt, sword, ring, hearts, boss: bool = False) -> None:
    """LVL: A = the level enemies see (0-15: Link's level - 1); X, Y kept; lvt a RAM byte for the sum. boss: BLVL
    too, the level a boss sees (in a shrine SHRINE_LV more, 15 at most; X, Y kept).
      Normal       heart containers, + 1 / + 2 for the white / magical sword, + 1 / + 2 for the blue / red ring
                   (owner 2026-12-09: the white sword and the blue ring count again; 0.156 - 2026-12-09 they didn't)
      Progression  (owner 2026-12-04, Enemy Level-Up) 3, + 1 for each sword (wood, white, magical), each ring and
                   each triforce piece Link holds (16 at most); heart containers don't count"""
    if CUR["prog"]:
        a.label("lvl").abs(0xAD, sword).b(0x18).abs(0x6D, ring).b(0x69, 0x02).abs(0x8D, lvt)
        a.abs(0xAD, TRIFORCE)
        a.label("l_t").b(0x0A).br(0x90, "l_n").abs(0xEE, lvt)
        a.label("l_n").b(0xC9, 0x00).br(0xD0, "l_t").abs(0xAD, lvt)
    else:
        from . import hard as HD
        a.label("lvl")
        if HD.HARD["on"] and hearts == HD.HEARTS:      # (gambit.hard: the hearts given still count)
            HD.eff(a)
        else:
            a.abs(0xAD, hearts)
        a.b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, lvt)
        a.abs(0xAD, sword).b(0xC9, 0x02).br(0x90, "l_s").abs(0xEE, lvt).b(0xC9, 0x03).br(0x90, "l_s").abs(0xEE, lvt)
        a.label("l_s").abs(0xAD, ring).b(0xC9, 0x01).br(0x90, "l_r").abs(0xEE, lvt).b(0xC9, 0x02).br(0x90, "l_r")
        a.abs(0xEE, lvt)
        a.label("l_r").abs(0xAD, lvt)
    a.label("l_c").b(0xC9, 0x10).br(0x90, "l1").b(0xA9, 0x0F)
    a.label("l1").b(0x60)
    if boss:    # (owner 2026-12-09) BLVL, the bosses' checks: in a shrine (SHRINE set) Link counts SHRINE_LV higher
        from .shrines import SHRINE     # (LVL's answer + SHRINE_LV through its own clamp, L_C; 14 bytes)
        a.label("blvl").abs(0xAD, SHRINE).br(0xF0, "lvl").abs(0x20, "lvl").b(0x18, 0x69, SHRINE_LV).abs(0x4C, "l_c")


def configure(seed, ehp="normal", elv="normal", bhp="normal", blv="normal", mode="normal") -> dict:
    """Every build sets them (normal: all 0). Returns the offsets for the log."""
    n = lambda v: 0 if v == "normal" else int(v)
    hp = {}
    for fams, tag, k in ((ENEMY_HP, "enemy health", n(ehp)), (BOSS_HP, "boss health", n(bhp))):
        for fam, o in _offsets(tag, seed, fams, k).items():
            hp.update({t: o for t in fams[fam]})
    lv = {**_offsets("enemy levels", seed, ENEMY_LV, n(elv)), **_offsets("boss levels", seed, BOSS_LV, n(blv)),
          **_offsets("lynel level", seed, ("lynel",), n(elv)), **_offsets("peahat level", seed, ("peahat",), n(elv)),
          **_offsets("boulder level", seed, ("boulder",), n(elv))}     # (owner 2026-12-09: its own draw, the others kept)
    CUR["hp"], CUR["lv"], CUR["prog"] = hp, lv, mode == "progression"
    return {"hp": {t: o for t, o in hp.items() if o}, "lv": {k: o for k, o in lv.items() if o}}


def hp(t, base: int) -> int:
    """A health value ($10 a point) for type t: base moved by t's offset, 0-15 points."""
    o = CUR["hp"].get(t, 0)
    return base if not o else max(0, min(15, (base >> 4) + o)) << 4


def lv(kind, base: int) -> int:
    """A level (LVL, 0-15: Link's level - 1) a kind changes at: base moved by its offset, Lv3-16."""
    o = CUR["lv"].get(kind, 0)
    return base if not o else max(2, min(15, base + o))


ROPE2_AT = 0x92C7                       # bank 4: the second quest's Rope: LDY $16 / LDA $062D,Y / BEQ / LDA #$40 / STA


def apply_table(rom: bytearray) -> list:
    """The health table's nibbles (after Enemy Mix: its world written back), and the second quest's Rope's 4."""
    o = R.off(4, ROPE2_AT)
    assert rom[o + 7] == 0xA9 and rom[o + 9:o + 12] == bytes.fromhex("9d8504"), "the second quest's Rope's health"
    rom[o + 8] = hp(0x28, rom[o + 8])
    at = R.off(7, HP_TABLE)
    out = []
    for t, o in sorted(CUR["hp"].items()):
        if not o:
            continue
        b = rom[at + t // 2]
        v = b >> 4 if t % 2 == 0 else b & 0x0F
        nv = max(0, min(15, v + o))
        rom[at + t // 2] = (nv << 4 | b & 0x0F) if t % 2 == 0 else (b & 0xF0 | nv)
        out.append((t, v, nv))
    return out
