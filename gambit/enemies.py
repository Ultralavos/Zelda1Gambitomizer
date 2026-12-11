"""New enemies (owner 2026-12-02; Legend of Link's, one at a time; the "New Enemies" option). No cost on an ordinary
frame: an enemy changes as it is made (InitObject), never in a routine that runs every frame for every enemy.

The level enemies see (LVL, 0-15): Link's heart containers - 1, + 1 for the magical sword, + 1 for the red ring
(owner 2026-12-04); 15 at most. Enemy Level-Up's Progression counts otherwise (gambit.scaling.lvl_code).

Darkernut (owner 2026-12-02; LoL's Brown Darknut): every red Darknut ($0B) from level 9 (10 containers' worth; owner 2026-12-04):
  - 10 health (red: 4), the red Darknut's speed, 2 on touch (red: 1, blue: 2), XP: the blue's + 2
    (gambit.leveling);
  - (owner 2026-12-02) when it turns to face Link (lined up with him: the walkers' own turn) it stops and throws a
    sword, as the second quest's Stalfos do (their pause: $30 frames standing, the sword (type $57) at $10); one
    sword in the room at a time, at most 2 stopping, and only with 3 monsters or fewer in the room (lag);
  - drawn in the overworld's blue Moblin's colors (owner 2026-12-02: black $0F, blue $1C, red $16; LoL's were
    dark brown, tan and Link's tunic, its name the Brown Darknut): the red Darknut's six frames ($64-$69, its own) use sprite palette 3, which
    its init sends those colors (palette 3 is the bosses': a boss room sends its own; no room has both); the walls
    are the background's palettes, untouched.
  Below that each red Darknut's init puts the red ones back (frames palette 2, its damage).
Ropes and Stalfos (owner 2026-12-03, LoL's): from level 5 (6 containers' worth) the second quest's: the Rope's 4
  health and flashing colors, the Stalfos' thrown swords; XP 8 (gambit.leveling).
Red Octoroks (owner 2026-12-03, LoL's): both speeds ($07, $08) from level 8 (9 containers' worth; owner 2026-12-04): 4 health, the
  overworld's blue Moblin's colors (owner: their frames $1B-$20 on sprite palette 3, the blue Moblin's and the Zora's
  there: no colors sent), XP 12; their rocks are red bombs (type $54, unused in the game: the rock's own update and
  moves, drawn as a bomb), blasting as Bombamentus' do on a wall, the room's edge, Link or his shield (its touch 4,
  the blast's). Hooks: the walkers' shot (bank 4 $8832, once a shot), a rock's draw ($832A: the game's loop of four
  INC $00 made an add, so a rock costs fewer cycles than the game's), a shot's end ($833B, once a shot).
Blue Boulders (owner 2026-12-09): every Boulder ($20) from Link's Lv12 (BOULD_AT): blue, its touch freezes Link.
Blue Peahats (owner 2026-12-09): every Peahat ($1A) from Link's Lv10 (PEA_AT): blue, a touch 2 hearts and Link
  frozen (FREEZE_T, the frost bosses'), XP 12, fire hurts it in flight too (PCOL).
Darkernut Lynels (owner 2026-12-09): every red Lynel ($02) from Link's Lv9 (LYN_AT): 8 health, 2 on touch (the
  blue's), XP 12 (gambit.leveling), drawn in the Darkernut's colors (its four frames on sprite palette 3, the colors
  sent; a push screen: red); with 3 monsters or fewer in the room its sword goes four ways at once (SHOT: three more
  from SPAWN, its way set to each other one and back).
Orange Gibdos (owner 2026-12-03, LoL's): from level 7 (8 containers' worth): 9 health, the red enemies' palette (2:
  the levels' red, orange and white), XP + 3; a quicker walk ($28, the Gibdo's $20) and, lined up with Link (the
  walkers' own turn to face him: FACE), a charge at $68 (owner: faster than the Rope's $60) until it turns. Hook: the
  Gibdo's update (bank 4 $9B36, 12 cycles a Gibdo a frame below the level).
Grey Gibdos (owner 2026-12-03): whenever Link has the red ring (any level) every Gibdo is grey (the Darkernut's
  colors, palette 3: no clash with one), with the orange ones' health, walk and charge. Charging into Link with the
  red ring on it explodes: its touch is the blast's 4 (the red ring's quarter: 1 heart), one of Link's own bombs
  blasts where it stood (enemies in range hurt as by Link's bombs: 4, the immune not), the red ring becomes the
  blue (the tunic sent alone: the game's own sends every palette and steps the mode), and it is gone: the room's
  kill count as a death's, no XP, no drop.
Sword-eater Like Likes (owner 2026-12-03): whenever Link has the magical sword (any level): the Darkernut's colors
  exactly, a walk of $30 (the game's $20); holding Link, on the frame a Like Like eats the magic shield (its $60th)
  it explodes as a grey Gibdo does instead (its touch the blast's 4, Link let go) and the magical sword becomes the
  white; the shield is kept. Hook: the shield's eating (bank 4 $9D34, once a hold).
Bomber Wizzrobes (owner 2026-12-03, LoL's): red Wizzrobes ($24, the teleporting ones) from level 12 (13 containers'
  worth): 12 health, the Darkernut's colors (owner: palette 3, sent as the Darkernut's), 16 XP; bombs don't hurt them, the candles' fire does
  (blue 4 a hit, red kills); DROP_AT into its visible time it leaves a red bomb where it stands, and one as it dies
  (at most 3 out, none within 16 px of another). Hooks: its visible time's count (bank 4 $A035) and its bomb / fire
  checks ($A052; the game's own below the level), the death's kill count (bank 7 $FCBD: gambit.leveling's, else
  KDEATH).
Palette 3 on the overworld (owner 2026-12-03, with Enemy Mix): an enemy that sends the Darkernut's colors (or a
  red Octorok taking the overworld's) keeps its own palette on a screen with a rock or gravestone to push (SPC: the
  pushed block's type, object slot 11, is a rock or a gravestone: the fixed bank's $EA9A gave palette 3 its colors).
  In a level a blue Moblin sends the Darkernut's colors (MB; moblins_only without New Enemies).
Broken gear (owner 2026-12-03, as Legend of Link): the red ring a grey Gibdo broke, the magical sword a sword-eater
  ate, are marked in the file's flags (BROKE, saved): from then on only old men, shrines and shops give them back,
  past the end of their line (the red ring, then the magical sword: gambit.offers' bank 8 part); never the deck,
  Level 9's cellar, a triforce cave or the secret's take-any.
Beam Gleeok (owner 2026-12-04): the Gleeok from level 11 (Lv12): the Darkernut's colors (its init; not while
  Ganon's fight runs), and a flying head (cut off) shoots the red Wizzrobe's
  beam (type $59, 4 damage) straight up, down, left or right at Link instead of a fireball; the heads on their necks
  keep their fireballs. Hook: the flying head's shot (bank 4 $A48F: HSHOT, once a shot).
Bombamentus (LoL's Blue Aquamentus, here bone gray): Aquamentus ($3D) from level 11 (12 containers' worth):
  - 8 health (vanilla 6), drawn bone gray (owner 2026-12-03: sprite palette 3, its own: $00 $10 $30), XP: + 5;
  - its fireballs are red bombs: drawn as a bomb, and on reaching Link (12 px) or the room's edge each blasts as
    Link's bombs do (type $29, unused in the game: lit clouds, the blast sound, 4 to Link within 24 px, the magic
    shield no help; it hurts nothing else).

How (bank 4, besides the hooks' own bytes):
  init     InitObject's STA ObjHP,X (bank 7 $FD67, bank 4 in) becomes JSR INIT: the health stored, then for a red
           Darknut ([$00] = $0B) the health, the damage table's entry (WRAM $7A4A + type), its frames' palettes (WRAM
           $76DF + frame) and the colors (the tile buffer, once a frame: PALF); for Aquamentus the health and the
           colors;
  turns    the walkers' turn to face Link (bank 4 $80F5: STY $98,X / LDA $18,X; only as one turns) becomes JSR FACE:
           a Darkernut (BRN: set by each red Darknut's init) starts the pause ($0451,X = $30);
  pause    the Darknut's walk (bank 4 $9B4D: JSR $806E, both Darknuts' update) becomes JSR WALK: a pausing one runs
           the Stalfos' own pause and throw (bank 4 $939A, $01 = the speed) after its walk; else straight on to the
           walk (9 cycles a Darknut a frame);
  shots    UpdateFireball's aim (bank 4 $83C5, the end of its state 0: once a shot) becomes JMP AIM: with a blue
           Aquamentus' own shot (within 32 px of it; the statues' stay fireballs) becomes type $29 in state $10, a
           flying bomb; an ordinary fireball's every frame is the game's own, untouched;
  bombs    type $29 in UpdateObject's table (bank 7 $FBB4): BOMB (state $10: FLY, UpdateFireball's moves, then
           the blast or the bomb drawn; 0-3: the blast); its damage (WRAM $7A4A + $29) 4."""
from . import scaling as SC
from . import rom as R, space
from .asm import Asm

HEARTS, SWORD, RING = 0x066F, 0x0657, 0x0662
INIT_AT, INIT_BYTES = 0xFD67, bytes.fromhex("9d8504")      # bank 7: InitObject's STA ObjHP,X
WALK_AT, WALK_BYTES = 0x9B4D, bytes.fromhex("206e80")     # bank 4: the Darknuts' update: JSR the walk
WALK, PAUSE, RED_SPEED = 0x806E, 0x939A, 0x20            # bank 4: the walk; the Stalfos' pause and throw
SWORD_SHOT = 0x57                       # the thrown sword's type
FACE_AT, FACE_BYTES = 0x80F5, bytes.fromhex("9498b518")    # bank 4: the walkers' turn to face Link
MAX_PAUSING = 2
MAX_MONSTERS, MONSTERS = 3, 0x50        # (owner 2026-12-02) throws only with 3 monsters or fewer (types below $50)
AIM_AT, AIM_BYTES = 0x83C5, bytes.fromhex("a91095ac952860")  # bank 4: UpdateFireball's aim, its end (once a shot)
UPDATE_TABLE = 0xFBB4                   # bank 7: UpdateObject's table (after its JSR TableJump)
DMG, PALT = 0x7A4A, 0x76DF              # WRAM: damage by type; each sprite frame's palette (bit 7: the flip)
FRAMES = 0x7594                         # WRAM: each type's first frame at + type + 1
LEVEL = 0x6B7E                          # WRAM: the level information (its palettes from + 3)
PAL1 = LEVEL + 3 + 20 + 1               # sprite palette 1's colors
BUF = 0x0301                            # the tile buffer's length; its data from $0302
PALF, LVT, BRN = 0x0195, 0x0196, 0x0197   # gambit.ram
WRITE_ITEM_SPRITES, CHECK_COLLISIONS = 0x7915, 0x79D0  # WRAM
RED, BLUE, AQUA, BOMB = 0x0B, 0x0C, 0x3D, 0x29
# (owner 2026-12-03, LoL's) Ropes and Stalfos from level 5 (6 containers' worth): the second quest's (the Rope's 4
# health and flashing colors, the Stalfos' thrown swords). The game's three quest checks for them (bank 4: LDY $16 /
# LDA $062D,Y / BEQ) read HARD instead (LDA HARD / BEQ, the old BEQ left after it: never more cycles than the
# game's), set by each Rope's and Stalfos' init: the quest's, or 1 at the level. XP: HARD_XP.
ROPE, STALFOS, HARD = 0x28, 0x2A, 0x01B8
HARD_AT, HARD_XP = 5, 8
HARD_CHECKS = (0x92C7, 0x9348, 0x9388)  # bank 4: the Rope's health, the Rope's colors, the Stalfos' throw
# (owner 2026-12-03, LoL's) Red Octoroks (both speeds) from level 8 (9 containers' worth; owner 2026-12-04): 4 health, the overworld's
# blue Moblin's colors (sprite palette 3 there: the Zora's too), their rocks red bombs (type ROCKB, unused in the
# game: the rock's own update, drawn as a bomb, blasting as the bombs above at a wall, at Link or on his shield).
OCT_SLOW, OCT_FAST, OCT_BLUE, ROCK, ROCKB, ROK = 0x07, 0x08, 0x09, 0x53, 0x54, 0x01B9
OCT_AT, OCT_HP, OCT_XP = 8, 0x40, 12           # (owner 2026-12-04: one level later, Lv9)
LYNEL, LYN_AT, LYN_HP, LYN_XP, LYN_DMG = 0x02, 8, 0x80, 12, 2    # (owner 2026-12-09) the Darkernut Lynel: red Lynels, Lv9
LYN_DIRS = (0x01, 0x02, 0x04, 0x08)     # (its swords' four ways: right, left, down, up)
# (owner 2026-12-09) blue Peahats: every Peahat ($1A) from Link's Lv10 (PEA_AT): blue (its two frames on sprite
# palette 1), its touch 2 hearts and Link frozen (gambit.enemies2's HARM: the frost bosses' freeze), XP 12; fire
# hurts it in flight too (PCOL, bank 4 $9051: UpdatePeahat's flying collision - the weapons' check with every weapon
# but fire blocked; landed, the game's)
PEAHAT, PEA_AT, PEA_DMG, PEA_XP = 0x1A, 9, 0x02, 12
PCOL_AT, PCOL_BYTES, LINK_COL, MON_COL = 0x9051, bytes.fromhex("4ca77a"), 0x7AA7, 0x79D0
# (owner 2026-12-09) blue Boulders: every Boulder ($20) from Link's Lv12 (BOULD_AT): blue (its frames on sprite
# palette 1), its touch freezes Link (gambit.enemies2's HARM); its damage the game's
BOULDER, BOULD_AT = 0x20, 11
# (owner 2026-12-11, stats) Darkernut Pols Voices: every Pols Voice ($16) from Link's Lv12 (POLS_AT): 8 health, the
# Darkernut's colors (its frames on sprite palette 3, the colors sent), XP 15 (gambit.leveling); arrows don't kill it
# (the arrow's own case for it, bank 1's copy in WRAM - POLS_ARROW, its type byte - made $FF while one's up: an arrow
# only sparks, its mask the game's), a bomb's blast takes 4 (bank 9's PVFR: the game's DealDamage); on each turn it
# throws a sword (the Stalfos', type $57) with 4 monsters or fewer in the room (POLS_MAX). Its last facing per slot:
# gambit.enemies2's ZMARK (a Gel's; per slot, its own). The frame runs while POLS_ARROW isn't $16 (back once none).
POLS, POLS_AT, POLS_HP, POLS_XP, POLS_MAX, POLS_ARROW = 0x16, 11, 0x80, 15, 4, 0x7D95
POLS_BOMB, POLS_REACH, DEAL_DAMAGE, FN_PVFR = 0x40, 0x18, 0x7C54, 0x54
SHOT_AT, SHOT_BYTES = 0x8832, bytes.fromhex("2079b1")       # bank 4: the walkers' shot (JSR the spawn; once a shot)
SPAWN = 0xB179
RDRAW_AT, RDRAW_BYTES = 0x832A, bytes.fromhex("a003e6008810fba900")   # bank 4: a rock's draw, x + 4 (a loop)
# (owner 2026-12-03, LoL's) Orange Gibdos from level 7 (8 containers' worth): 9 health, the red enemies' palette
# (2: the levels' red, orange, white), a quicker walk, and lined up with Link (the walkers' own turn to face him) a
# charge, faster than the Rope's, until it turns.
GIBDO, GIBF = 0x30, 0x01BA
GIB_AT, GIB_HP, GIB_XP = 7, 0x90, 3     # (XP on the Gibdo's)
GIB_WALK, GIB_CHARGE = 0x20, 0x60       # (owner 2026-12-07: a step down from $28, $68 - the Gibdo's own walk, the Rope's charge)
# (owner 2026-12-03) Grey Gibdos: whenever Link has the red ring (any level), the orange ones' health, walk and
# charge, in the Darkernut's colors (palette 3: no clash with a Darkernut); charging into Link (with the red ring
# still on) it explodes: its touch is the blast's (BOMB_DMG), one of Link's own bombs blasts where it stood (the
# enemies in range hurt as by Link's bombs), the red ring becomes the blue (Link's tunic too), and it is gone
# (the room's kill count as a death's; no XP, no drop).
GIB_GREY = 2                            # GIBF: 1 orange, 2 grey
# (owner 2026-12-03, as Legend of Link) gear a monster broke (the file's flags, saved): from then on only old men,
# shrines and shops give it back, after everything else on their line (gambit.offers); never the deck, Level 9's
# cellar, the triforce caves or the secret's take-any
BROKE, BROKE_RING, BROKE_SWORD = 0x067B, 0x20, 0x40
RING_TUNIC, RING_TUNIC_BYTES = 0x7492, bytes.fromhex("a616ac6206b92573bc0eea990468")   # WRAM (bank 1 $AD02):
# the game's tunic by the ring (its JMP $EA2B sends every palette and steps the mode: not called; its steps here)
TUNICS, SLOT_OFF, SAVE_TUNIC, LINK_PAL = 0x7325, 0xEA0E, 0x6804, 0x6B92   # by the ring; save slot; saved; in use
LINK_BOMBS = (0x10, 0x11)               # Link's bombs' object slots ($AC: $12 lit, $28 its fuse)
# (owner 2026-12-03) Sword-eater Like Likes: whenever Link has the magical sword (any level), the Darkernut's
# colors exactly, a faster walk; holding Link, at the moment a Like Like eats the magic shield (the game's $60th
# frame) it explodes as a grey Gibdo does instead (its touch the blast's 4, Link's own bomb where it stood, gone:
# the kill count, no XP, no drop) and the magical sword becomes the white; the shield is kept. Without the
# magical sword by then (one already eaten), it eats the shield as the game's.
LIKE, LKF = 0x17, 0x01BB
LIKE_SPEED = 0x30                       # (owner: 50% faster; the game's $20)
EAT_AT, EAT_BYTES = 0x9D34, bytes.fromhex("a9008d7606")    # bank 4: the Like Like's $60th frame: the shield eaten
# (owner 2026-12-03, LoL's) Bomber Wizzrobes: red Wizzrobes ($24, the teleporting ones) from level 12 (13
# containers' worth): 12 health, the Darkernut's colors (owner 2026-12-03: palette 3, sent as its), 16 XP; bombs don't hurt them, the
# candles' fire does (blue 4 a hit, red kills); DROP_AT into its visible time (4 frames before it fades) it leaves
# a red bomb (type $29: lit $30 frames, then the blast that hurts only Link) where it stands, and one as it dies;
# at most 3 red bombs out, none within 16 px of another.
WIZ, WIZF = 0x24, 0x01BC
WIZ_AT, WIZ_HP, WIZ_XP = 12, 0xC0, 16
DROP_AT, WIZ_MASK = 0x84, 0xDE          # (the game's mask $F6: fire now hurts ($20), bombs don't ($08))
WIZ_BLUE, WIZ_RED = 0x40, 0xFF          # the candles' fire
WDROP_AT, WDROP_BYTES = 0xA035, bytes.fromhex("b5acc9b0")                    # bank 4: its visible time's count
WCHK_AT, WCHK_BYTES = 0xA052, bytes.fromhex("a01020dc7ca01120dc7c")        # its bomb / fire checks
CHECK_BF, COLLIDE, HIT, KNOCK, CANDLE = 0x7CDC, 0x7DFB, 0x7C16, 0x7E26, 0x065B   # (WRAM; the candle)
FIND_EMPTY, SET_TYPE = 0xFEBB, 0xFEB3
KILL_AT, KILL_BYTES = 0xFCBD, bytes.fromhex("bd4f03c911f003ee4f03")      # bank 7: the death's kill count
GIB_AT_UPD, GIB_BYTES = 0x9B36, bytes.fromhex("a980206e80")   # bank 4: the Gibdo's update: LDA #$80 / JSR the walk
REND_AT, REND_BYTES = 0x833B, bytes.fromhex("bd4f03c955f007c956f003ce4c034cb1fe")  # a shot's end
BROWN_AT, BROWN_HP, BROWN_DMG = 9, 0xA0, 2      # (owner 2026-12-04: one level later, Lv10)
BROWN_XP = 2                            # (on the blue Darknut's)
BROWN_COLORS = (0x0F, 0x1C, 0x16)       # (owner 2026-12-02) the overworld's blue Moblin's: black, blue, red
AQUA_AT, AQUA_HP, AQUA_XP, BOMB_DMG = 11, 0x80, 5, 0x04
AQUA_COLORS = (0x00, 0x10, 0x30)        # (owner 2026-12-03) bone gray: shade, body, highlight (its bombs stay red)
# (owner 2026-12-04) the Gleeok from Link's Lv12: the Darkernut's colors (sprite palette 3: its body and the heads on
# their necks; a flying head keeps palette 2, other monsters'); a flying head (one cut off) shoots the red Wizzrobe's beam (type
# $59, its 4 damage) instead of a fireball, straight up, down, left or right at Link; the heads on their necks keep
# their fireballs. Hook: the flying head's shot (bank 4 $A48F, once a shot), the Ganon fight's Gleeok's too.
GLEE_AT = 11
GLEEOK_FIRST = 0x42                     # (types $42-$45: its 1-4 heads; drawn in sprite palette 3, as the Darkernut)
GFLAG = 0x012B                          # (gambit.ganon's: his fight's driver runs)
HEAD_SHOT_AT, HEAD_SHOT_BYTES = 0xA48F, bytes.fromhex("a95620af82")
GLEE_HP1, GLEE_HP2 = 0x80, 0xE0         # (owner 2026-12-07) the dark Gleeok's heads: the first 8, each after it 14 (the
                                        # game's 10 and 6: one health shared by the heads, set again as a neck dies)
NECK_DIED_AT, NECK_DIED_BYTES = 0xA724, bytes.fromhex("a9609d8504")   # bank 4: a neck died, the next head's 6
GLEE_INIT_AT, GLEE_INIT_BYTES = 0xA0B5, bytes.fromhex("a9a09d8604")   # bank 4: the Gleeok's init, its parts' 10
FIREBALL, BEAM, MAKE_SHOT, MAKE_BEAM, CLOCK = 0x56, 0x59, 0x82AF, 0xB180, 0x066C
CLOUD_Y = (0xF3, 0x00, 0x0E, 0, 0, 0, 0xF3, 0x00, 0x0E)    # the other three clouds' offsets (two sets, + 6)
CLOUD_X = (0xF9, 0x0E, 0x07, 0, 0, 0, 0x07, 0xF3, 0xF9)


def _wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def _colors(a, src, tag):
    """Queue sprite palette 3's colors (src: three bytes or addresses), once a frame; X used."""
    a.b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, f"q_{tag}").abs(0x8D, PALF)
    a.abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    for k, v in enumerate(src):
        if v > 0xFF:
            a.abs(0xAD, v)
        else:
            a.b(0xA9, v)
        a.abs(0x9D, BUF + 4 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF)
    a.label(f"q_{tag}")


MOBLIN = 0x03                           # (owner 2026-12-03, Enemy Mix) the blue Moblin: the Darkernut's colors in a level


PUSHED = 0x035A                         # object slot 11's type: the screen's pushable block (the screen's draw)
PUSH_TYPES = (0x62, 0x65, 0x66)         # a rock, gravestones: the fixed bank's $EA9A sends palette 3 their colors


def spc_code(a) -> None:
    """SPC: C set on an overworld screen with a rock or gravestone to push (its sprite palette 3 is the pushed
    block's, owner 2026-12-03: a palette-3 enemy keeps its own palette there); X, Y kept."""
    a.label("spc").b(0xA5, 0x10).br(0xD0, "sp_n").abs(0xAD, PUSHED)
    for k, t in enumerate(PUSH_TYPES):
        a.b(0xC9, t).br(0xF0, "sp_y")
    a.label("sp_n").b(0x18, 0x60)
    a.label("sp_y").b(0x38, 0x60)


def moblin_code(a) -> None:
    """MB (a blue Moblin's init, X): in a level, the Darkernut's colors to palette 3 (its own on the overworld)."""
    a.label("mb").b(0xA5, 0x10).br(0xF0, "mb_r").b(0x8A, 0x48)
    _colors(a, BROWN_COLORS, "mb")
    a.b(0x68, 0xAA)
    a.label("mb_r").b(0x60)


def init8_code(a, rom, plum: bool = False, frost: bool = False, gleeok: str = "dark", rose: bool = False,
               dark: bool = False, gold: bool = False) -> None:
    """INIT8 (bank 8, from INIT through gambit.relics' gate; E2.ESLOT the object, [00] its type): the kinds above
    as each is made; the rest go on to gambit.enemies2's (E2INIT). LVL, SPC and MB are bank 8's too."""
    from . import enemies2 as E2
    first = _wram(rom, FRAMES + RED + 1)
    n = _wram(rom, FRAMES + BLUE + 1) - first
    red_dmg = _wram(rom, DMG + RED)
    red_pal = _wram(rom, PALT + first) & 0x03
    ofirst = _wram(rom, FRAMES + OCT_SLOW + 1)
    on = _wram(rom, FRAMES + OCT_BLUE + 1) - ofirst
    assert ofirst == _wram(rom, FRAMES + OCT_FAST + 1) and on == 6, (ofirst, on)
    opal = _wram(rom, PALT + ofirst) & 0x03
    gfr = _wram(rom, FRAMES + GIBDO + 1)
    assert _wram(rom, FRAMES + GIBDO + 2) == gfr + 1, "one Gibdo frame"
    gpal = _wram(rom, PALT + gfr) & 0x03
    gdmg = _wram(rom, DMG + GIBDO)
    lfirst = _wram(rom, FRAMES + LIKE + 1)
    ln = _wram(rom, FRAMES + LIKE + 2) - lfirst
    assert ln == 4, ln
    lpal = _wram(rom, PALT + lfirst) & 0x03
    ldmg = _wram(rom, DMG + LIKE)
    wfirst = _wram(rom, FRAMES + WIZ + 1)
    assert _wram(rom, FRAMES + WIZ + 2) - wfirst == 4
    wpal = _wram(rom, PALT + wfirst) & 0x03
    yfirst = _wram(rom, FRAMES + LYNEL + 1)
    yn = _wram(rom, FRAMES + LYNEL + 2) - yfirst
    assert yn == 4, yn
    ypal = _wram(rom, PALT + yfirst) & 0x03
    ydmg = _wram(rom, DMG + LYNEL)
    hfirst = _wram(rom, FRAMES + PEAHAT + 1)
    hpal, hdmg = _wram(rom, PALT + hfirst) & 0x03, _wram(rom, DMG + PEAHAT)
    bfirst = _wram(rom, FRAMES + BOULDER + 1)
    bn = _wram(rom, FRAMES + BOULDER + 2) - bfirst
    assert 1 <= bn <= 4, bn
    bpal = _wram(rom, PALT + bfirst) & 0x03
    pfirst = _wram(rom, FRAMES + POLS + 1)
    pn = _wram(rom, FRAMES + POLS + 2) - pfirst
    assert 1 <= pn <= 4, pn
    ppal = _wram(rom, PALT + pfirst) & 0x03
    # INIT (InitObject's health store; X the object, [00] its type)
    a.label("init8").abs(0xAE, E2.ESLOT).b(0xA5, 0x00, 0xC9, RED).br(0xF0, "i_go").b(0xC9, AQUA).br(0xD0, "i_n")
    a.label("i_go").abs(0x4C, "go")
    a.label("i_n")
    a.b(0xC9, ROPE).br(0xF0, "i_hd").b(0xC9, STALFOS).br(0xD0, "i_1")
    a.label("i_hd").abs(0x4C, "hd")
    a.label("i_1").b(0xC9, OCT_SLOW).br(0xF0, "i_oc").b(0xC9, OCT_FAST).br(0xD0, "i_2")
    a.label("i_oc").abs(0x4C, "oc")
    a.label("i_2").b(0xC9, WIZ).br(0xD0, "i_2g").abs(0x4C, "wz")
    a.label("i_2g").b(0xC9, GIBDO).br(0xD0, "i_3").abs(0x4C, "gb")
    a.label("i_3").b(0xC9, LIKE).br(0xD0, "i_4").abs(0x4C, "lk")
    a.label("i_4").b(0xC9, MOBLIN).br(0xD0, "i_5").abs(0x4C, "mb")
    if gleeok == "dark":                # (owner 2026-12-07: the seed's other one, the firebat Gleeok, its own)
        a.label("i_5").b(0xC9, GLEEOK_FIRST).br(0x90, "i_6").b(0xC9, GLEEOK_FIRST + 4).br(0xB0, "i_6")
        # (owner 2026-12-04) the Gleeok from GLEE_AT: the Darkernut's colors (not with Ganon: his palette)
        a.b(0x48, 0x8A, 0x48).abs(0xAD, GFLAG).br(0xD0, "gl_n").abs(0x20, "blvl").b(0xC9, SC.lv("gleeok", GLEE_AT))
        a.br(0x90, "gl_n")
        _colors(a, BROWN_COLORS, "gl")
        a.label("gl_n").b(0x68, 0xAA, 0x68)
    else:
        a.label("i_5")
    a.label("i_6").b(0xC9, LYNEL).br(0xD0, "i_7").abs(0x4C, "ly")
    a.label("i_7").b(0xC9, PEAHAT).br(0xD0, "i_8").abs(0x4C, "ph")
    a.label("i_8").b(0xC9, BOULDER).br(0xD0, "i_8p").abs(0x4C, "bo")
    a.label("i_8p").b(0xC9, POLS).br(0xD0, "i_9").abs(0x4C, "pv")
    a.label("i_9").abs(0x4C, "e2init")
    # (a red Wizzrobe: WIZF, its health, its frames' palettes by the level)
    a.label("wz").abs(0x20, "lvl").b(0xC9, SC.lv("wizzrobe", WIZ_AT)).br(0x90, "wz_n")
    a.b(0xA9, SC.hp(0x24, WIZ_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, WIZF).b(0x8A, 0x48, 0xA2, 0x03)
    a.abs(0x20, "spc").br(0xB0, "wq")                                             # (a push screen: its own)
    a.label("wp").abs(0xBD, PALT + wfirst).b(0x09, 0x03).abs(0x9D, PALT + wfirst).b(0xCA).br(0x10, "wp")
    _colors(a, BROWN_COLORS, "wz")
    a.b(0x68, 0xAA, 0x60)
    a.label("wz_n").b(0xA9, 0x00).abs(0x8D, WIZF).b(0x8A, 0x48, 0xA2, 0x03)
    a.label("wq").abs(0xBD, PALT + wfirst).b(0x29, 0xFC, 0x09, wpal).abs(0x9D, PALT + wfirst).b(0xCA).br(0x10, "wq")
    a.b(0x68, 0xAA, 0x60)
    # (a Like Like: LKF, its speed, its frames' palettes and colors by the sword)
    a.label("lk").abs(0xAD, SWORD).b(0xC9, 0x03).br(0xD0, "lk_n")
    a.b(0xA9, 0x01).abs(0x8D, LKF).b(0xA9, LIKE_SPEED).abs(0x9D, 0x03BC).b(0x8A, 0x48).b(0xA2, ln - 1)
    a.label("lp").abs(0xBD, PALT + lfirst).b(0x09, 0x03).abs(0x9D, PALT + lfirst).b(0xCA).br(0x10, "lp")
    _colors(a, BROWN_COLORS, "lk")
    a.b(0x68, 0xAA, 0x60)
    a.label("lk_n").b(0xA9, 0x00).abs(0x8D, LKF).b(0x8A, 0x48).b(0xA2, ln - 1)
    a.label("lq").abs(0xBD, PALT + lfirst).b(0x29, 0xFC, 0x09, lpal).abs(0x9D, PALT + lfirst).b(0xCA).br(0x10, "lq")
    a.b(0x68, 0xAA, 0x60)
    # (a Gibdo: GIBF, its health and its frame's palette by the level)
    a.label("gb").abs(0xAD, RING).b(0xC9, 0x02).br(0xD0, "gb_o")
    a.b(0xA9, SC.hp(GIBDO, GIB_HP)).abs(0x9D, 0x0485).b(0xA9, GIB_GREY).abs(0x8D, GIBF)
    a.abs(0x20, "spc").br(0xB0, "gb_nat")                                         # (a push screen: its own)
    a.abs(0xAD, PALT + gfr).b(0x09, 0x03).abs(0x8D, PALT + gfr).b(0x8A, 0x48)
    _colors(a, BROWN_COLORS, "gy")
    a.b(0x68, 0xAA, 0x60)
    a.label("gb_o").abs(0x20, "lvl").b(0xC9, SC.lv("gibdo", GIB_AT)).br(0x90, "gb_n")
    a.b(0xA9, SC.hp(GIBDO, GIB_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, GIBF)
    a.abs(0xAD, PALT + gfr).b(0x29, 0xFC, 0x09, 0x02).abs(0x8D, PALT + gfr).b(0x60)
    a.label("gb_n").b(0xA9, 0x00).abs(0x8D, GIBF)
    a.label("gb_nat").abs(0xAD, PALT + gfr).b(0x29, 0xFC, 0x09, gpal).abs(0x8D, PALT + gfr).b(0x60)
    # (a red Octorok: ROK, its health and its frames' palettes by the level)
    # (owner 2026-12-04: the slow and fast ones each their own level and health, gambit.scaling)
    a.label("oc").b(0x8A, 0x48, 0xA5, 0x00, 0xC9, OCT_FAST).br(0xF0, "oc_f")
    a.abs(0x20, "lvl").b(0xC9, SC.lv("octorok_slow", OCT_AT)).br(0x90, "oc_n").b(0xA9, SC.hp(OCT_SLOW, OCT_HP))
    a.br(0xB0, "oc_h")                                                            # (C set: the CMP's)
    a.label("oc_f").abs(0x20, "lvl").b(0xC9, SC.lv("octorok_fast", OCT_AT)).br(0x90, "oc_n")
    a.b(0xA9, SC.hp(OCT_FAST, OCT_HP))
    a.label("oc_h").abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, ROK).b(0xA2, on - 1)
    a.abs(0x20, "spc").br(0xB0, "oq")                                             # (a push screen: red)
    a.label("op").abs(0xBD, PALT + ofirst).b(0x09, 0x03).abs(0x9D, PALT + ofirst).b(0xCA).br(0x10, "op")
    a.br(0x30, "oc_o")
    a.label("oc_n").b(0xA9, 0x00).abs(0x8D, ROK).b(0xA2, on - 1)
    a.label("oq").abs(0xBD, PALT + ofirst).b(0x29, 0xFC, 0x09, opal).abs(0x9D, PALT + ofirst).b(0xCA).br(0x10, "oq")
    a.label("oc_o").b(0x68, 0xAA, 0x60)
    # (owner 2026-12-09: a red Lynel - the Darkernut Lynel from LYN_AT: its health, touch, frames' palettes, colors)
    a.label("ly").b(0x8A, 0x48).abs(0x20, "lvl").b(0xC9, SC.lv("lynel", LYN_AT)).br(0x90, "ly_n")
    a.b(0xA9, SC.hp(LYNEL, LYN_HP)).abs(0x9D, 0x0485).b(0xA9, LYN_DMG).abs(0x8D, DMG + LYNEL).b(0xA2, yn - 1)
    a.abs(0x20, "spc").br(0xB0, "ly_q")                                           # (a push screen: red)
    a.label("ly_p").abs(0xBD, PALT + yfirst).b(0x09, 0x03).abs(0x9D, PALT + yfirst).b(0xCA).br(0x10, "ly_p")
    _colors(a, BROWN_COLORS, "ly")
    a.b(0x68, 0xAA, 0x60)
    a.label("ly_n").b(0xA9, ydmg).abs(0x8D, DMG + LYNEL).b(0xA2, yn - 1)
    a.label("ly_q").abs(0xBD, PALT + yfirst).b(0x29, 0xFC, 0x09, ypal).abs(0x9D, PALT + yfirst).b(0xCA).br(0x10, "ly_q")
    a.b(0x68, 0xAA, 0x60)
    # (owner 2026-12-09: a Boulder - blue from BOULD_AT, its frames' palette 1; else the game's)
    a.label("bo").b(0x8A, 0x48).abs(0x20, "lvl").b(0xC9, SC.lv("boulder", BOULD_AT)).b(0xA2, bn - 1).br(0x90, "bo_n")
    a.label("bo_b").abs(0xBD, PALT + bfirst).b(0x29, 0xFC, 0x09, 0x01).abs(0x9D, PALT + bfirst).b(0xCA).br(0x10, "bo_b")
    a.b(0x68, 0xAA, 0x60)
    a.label("bo_n").abs(0xBD, PALT + bfirst).b(0x29, 0xFC, 0x09, bpal).abs(0x9D, PALT + bfirst).b(0xCA).br(0x10, "bo_n")
    a.b(0x68, 0xAA, 0x60)
    # (owner 2026-12-11: a Pols Voice - the Darkernut one from POLS_AT: its health, the arrow's case off, its last
    #  facing none, its frames' palettes, colors; the frame armed. Else the arrow's case and its palettes the game's)
    a.label("pv").b(0x8A, 0x48, 0xA9, 0x00).abs(0x9D, 0x0140).abs(0x20, "lvl").b(0xC9, SC.lv("pols", POLS_AT))
    a.br(0x90, "pv_n").b(0xA9, SC.hp(POLS, POLS_HP)).abs(0x9D, 0x0485).b(0xA9, 0xFF).abs(0x8D, POLS_ARROW)
    a.abs(0x20, "arm").b(0xA2, pn - 1)
    a.abs(0x20, "spc").br(0xB0, "pv_q")                                           # (a push screen: its own)
    a.label("pv_p").abs(0xBD, PALT + pfirst).b(0x09, 0x03).abs(0x9D, PALT + pfirst).b(0xCA).br(0x10, "pv_p")
    _colors(a, BROWN_COLORS, "pv")
    a.b(0x68, 0xAA, 0x60)
    a.label("pv_n").b(0xA9, POLS).abs(0x8D, POLS_ARROW).b(0xA2, pn - 1)
    a.label("pv_q").abs(0xBD, PALT + pfirst).b(0x29, 0xFC, 0x09, ppal).abs(0x9D, PALT + pfirst).b(0xCA).br(0x10, "pv_q")
    a.b(0x68, 0xAA, 0x60)
    # (owner 2026-12-09: a Peahat - blue from PEA_AT: its touch, its two frames' palette 1; else the game's)
    a.label("ph").b(0x8A, 0x48).abs(0x20, "lvl").b(0xC9, SC.lv("peahat", PEA_AT)).br(0x90, "ph_n")
    a.b(0xA9, PEA_DMG).abs(0x8D, DMG + PEAHAT).b(0xA2, 0x01)         # ($00 not touched: the type, the init's)
    a.label("ph_b").abs(0xBD, PALT + hfirst).b(0x29, 0xFC, 0x09, 0x01).abs(0x9D, PALT + hfirst).b(0xCA).br(0x10, "ph_b")
    a.b(0x68, 0xAA, 0x60)
    a.label("ph_n").b(0xA9, hdmg).abs(0x8D, DMG + PEAHAT).b(0xA2, 0x01)
    a.label("ph_l").abs(0xBD, PALT + hfirst).b(0x29, 0xFC, 0x09, hpal).abs(0x9D, PALT + hfirst).b(0xCA).br(0x10, "ph_l")
    a.b(0x68, 0xAA, 0x60)
    # (a Rope or a Stalfos: HARD, the quest's or 1 at the level)
    a.label("hd").b(0x98, 0x48, 0xA4, 0x16).abs(0xB9, 0x062D).br(0xD0, "hd_s")
    a.abs(0x20, "lvl").b(0xC9, SC.lv("ropes_stalfos", HARD_AT), 0xA9, 0x00, 0x2A)
    a.label("hd_s").abs(0x8D, HARD).b(0x68, 0xA8, 0x60)
    a.label("go").b(0x48, 0x8A, 0x48, 0x98, 0x48)
    a.b(0xA5, 0x00, 0xC9, AQUA).br(0xF0, "aq")
    a.abs(0x20, "lvl").b(0xC9, SC.lv("darknut", BROWN_AT)).br(0x90, "red")
    a.b(0xA9, 0x01).abs(0x8D, BRN)
    a.b(0xA9, SC.hp(0x0B, BROWN_HP)).abs(0x9D, 0x0485)
    a.b(0xA9, BROWN_DMG).abs(0x8D, DMG + RED).b(0xA2, n - 1)
    a.abs(0x20, "spc").br(0xB0, "pr")                                             # (a push screen: red)
    a.label("pb").abs(0xBD, PALT + first).b(0x09, 0x03).abs(0x9D, PALT + first).b(0xCA).br(0x10, "pb")
    _colors(a, BROWN_COLORS, "dk")
    a.abs(0x4C, "out")
    a.label("red").b(0xA9, 0x00).abs(0x8D, BRN)
    a.b(0xA9, red_dmg).abs(0x8D, DMG + RED).b(0xA2, n - 1)
    a.label("pr").abs(0xBD, PALT + first).b(0x29, 0xFC, 0x09, red_pal).abs(0x9D, PALT + first).b(0xCA).br(0x10, "pr")
    a.abs(0x4C, "out")
    nm = "aq"
    if gold:                            # (owner 2026-12-11: the rare gold one, its shrine's rare room's only - gold:
        from .shrines import SHRINE     #  (SHRINE's value, the room): gambit.enemies2's AQG)
        a.label("aq").abs(0xAD, SHRINE).b(0xC9, gold[0]).br(0xD0, "aq0").b(0xA5, 0xEB, 0xC9, gold[1]).br(0xD0, "aq0")
        a.abs(0x4C, "aqg")
        nm = "aq0"
    if plum:                            # (owner 2026-12-05: the seed's plum form, gambit.enemies2's AQP)
        a.label(nm).abs(0x4C, "aqp")
    elif frost:                         # (owner 2026-12-06: the frost form, gambit.enemies2's AQFR)
        a.label(nm).abs(0x4C, "aqfr")
    elif rose:                          # (owner 2026-12-09: the rose form, gambit.enemies2's AQRO)
        a.label(nm).abs(0x4C, "aqro")
    elif dark:                          # (owner 2026-12-11: the dark form, gambit.enemies2's DAQ)
        a.label(nm).abs(0x4C, "aqd")
    else:
        a.label(nm)
    a.abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", AQUA_AT)).br(0x90, "aq_n")
    a.b(0xA9, SC.hp(0x3D, AQUA_HP)).abs(0x9D, 0x0485)
    _colors(a, AQUA_COLORS, "aq")
    a.abs(0x4C, "out")
    a.label("aq_n")
    a.label("out").b(0x68, 0xA8, 0x68, 0xAA, 0x68, 0x60)
    spc_code(a)
    moblin_code(a)


def _aim(a) -> None:
    a.label("aim").b(0xA9, 0x10, 0x95, 0xAC, 0x95, 0x28).b(0xA0, 0x0B)
    a.label("am_l").abs(0xB9, 0x034F).b(0xC9, AQUA).br(0xF0, "am_a").b(0x88).br(0xD0, "am_l").b(0x60)
    a.label("am_a").b(0xB5, 0x70, 0x38).abs(0xF9, 0x0070).abs(0x20, "abs").b(0xC9, 0x20).br(0xB0, "am_r")   # its own
    a.b(0xB5, 0x84, 0x38).abs(0xF9, 0x0084).abs(0x20, "abs").b(0xC9, 0x20).br(0xB0, "am_r")             # shot (32 px)
    a.abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", AQUA_AT)).br(0x90, "am_r")
    a.b(0xA9, BOMB).abs(0x9D, 0x034F).abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF)   # (no weapon checks)
    a.label("am_r").b(0x60)


def gx8(a) -> None:
    """(owner 2026-12-07, bank 8 through the gate: bank 4's room) GX8: a grey Gibdo broke the red ring - the ring
    gone (RING 1, BROKE's bit), Link's tunic blue (its save, LINK_PAL, sprite palette 0's color 1 through the tile
    buffer)."""
    a.label("gx8").b(0xA9, 0x01).abs(0x8D, RING).abs(0xAD, BROKE).b(0x09, BROKE_RING).abs(0x8D, BROKE)
    a.abs(0xAD, TUNICS + 1).b(0xA6, 0x16).abs(0xBC, SLOT_OFF).abs(0x99, SAVE_TUNIC).abs(0x8D, LINK_PAL)   # blue
    a.abs(0xAE, BUF)                                                              # (sprite palette 0's color 1 only)
    for k, v in enumerate((0x3F, 0x11, 0x01)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.abs(0xAD, LINK_PAL).abs(0x9D, BUF + 4).b(0xA9, 0xFF).abs(0x9D, BUF + 5).b(0x8A, 0x18, 0x69, 0x04).abs(0x8D, BUF)
    a.b(0x60)


def init_code(org, rom, plum: bool = False, gleeok: str = "dark") -> Asm:
    first = _wram(rom, FRAMES + RED + 1)
    n = _wram(rom, FRAMES + BLUE + 1) - first
    red_dmg = _wram(rom, DMG + RED)
    red_pal = _wram(rom, PALT + first) & 0x03
    ofirst = _wram(rom, FRAMES + OCT_SLOW + 1)
    on = _wram(rom, FRAMES + OCT_BLUE + 1) - ofirst
    assert ofirst == _wram(rom, FRAMES + OCT_FAST + 1) and on == 6, (ofirst, on)
    opal = _wram(rom, PALT + ofirst) & 0x03
    gfr = _wram(rom, FRAMES + GIBDO + 1)
    assert _wram(rom, FRAMES + GIBDO + 2) == gfr + 1, "one Gibdo frame"
    gpal = _wram(rom, PALT + gfr) & 0x03
    gdmg = _wram(rom, DMG + GIBDO)
    lfirst = _wram(rom, FRAMES + LIKE + 1)
    ln = _wram(rom, FRAMES + LIKE + 2) - lfirst
    assert ln == 4, ln
    lpal = _wram(rom, PALT + lfirst) & 0x03
    ldmg = _wram(rom, DMG + LIKE)
    wfirst = _wram(rom, FRAMES + WIZ + 1)
    assert _wram(rom, FRAMES + WIZ + 2) - wfirst == 4
    wpal = _wram(rom, PALT + wfirst) & 0x03
    a = Asm(org)
    # LVL: A = the level enemies see (0-15); X, Y kept
    SC.lvl_code(a, LVT, SWORD, RING, HEARTS, boss=True)   # (Normal or Progression: gambit.scaling; BLVL too)
    # INIT (InitObject's health store; X the object, [00] its type): the health stored, then bank 8's INIT8
    # (gambit.relics' gate: each kind's setup, as it is made; E2.ESLOT the object)
    from . import enemies2 as E2, relics as RL
    a.label("init").abs(0x9D, 0x0485).abs(0x8E, E2.ESLOT).b(0xA2, E2.FN_INIT).abs(0x20, RL.GATE).abs(0xAE, E2.ESLOT)
    a.b(0x60)
    # WALK (the Darknuts' update, A = $80, X the Darknut; Y free): a pausing one (a Darkernut only) the Stalfos'
    # pause after its walk; else straight on (9 cycles a Darknut a frame)
    a.label("walk").abs(0xBC, 0x0451).br(0xD0, "w_p").abs(0x4C, WALK)
    a.label("w_p").abs(0x20, WALK).b(0xA9, RED_SPEED, 0x85, 0x01).abs(0x4C, PAUSE)
    # FACE (the walkers' turn to face Link, lined up with him: STY ObjDir,X / LDA $18,X; any walker, only then):
    # a Darkernut stops to throw - no sword out, at most 2 pausing
    a.label("face").b(0x94, 0x98).abs(0xBD, 0x034F).b(0xC9, RED).br(0xD0, "f_g").abs(0xAD, BRN).br(0xF0, "f_r")
    a.abs(0xBD, 0x0451).br(0xD0, "f_r")                                           # (pausing already)
    a.b(0x98, 0x48, 0xA9, 0x00, 0x85, 0x0E).abs(0x8D, LVT).b(0xA0, 0x0B)       # ($0E: pausing; LVT: monsters)
    a.label("f_l").abs(0xB9, 0x034F).br(0xF0, "f_c").b(0xC9, SWORD_SHOT).br(0xF0, "f_n")
    a.b(0xC9, MONSTERS).br(0xB0, "f_c").abs(0xEE, LVT)
    a.b(0xC9, RED).br(0xD0, "f_c").abs(0xB9, 0x0451).br(0xF0, "f_c").b(0xE6, 0x0E)
    a.label("f_c").b(0x88).br(0xD0, "f_l")
    a.abs(0xAD, LVT).b(0xC9, MAX_MONSTERS + 1).br(0xB0, "f_n")                    # a crowded room: no
    a.b(0xA5, 0x0E, 0xC9, MAX_PAUSING).br(0xB0, "f_n").b(0xA9, 0x30).abs(0x9D, 0x0451)
    a.label("f_n").b(0x68, 0xA8)
    a.label("f_r").b(0xB5, 0x18, 0x60)
    # (an orange Gibdo charges: the speed + 1 marks the charge's first frame for GIB)
    a.label("f_g").b(0xC9, GIBDO).br(0xD0, "f_m").abs(0xAD, GIBF).br(0xF0, "f_r")
    a.b(0xA9, GIB_CHARGE + 1).abs(0x9D, 0x03BC).br(0xD0, "f_r")
    # (a leveled red Moblin charges: its direction in E2.MDIR, gambit.enemies2's MOB)
    from . import enemies2 as E2
    # (owner 2026-12-04, lag: in a dungeon with E2.MOB_CROWD Moblins or more, E2.MOB_CAP charge at once - on the overworld
    # held charges meant more arrows, more lag (tested 2026-12-04); counted at most once in 8 frames, E2.MSTAMP; a
    # charge started is counted again; one charging turns freely)
    a.label("f_m").b(0xC9, E2.RED_MOBLIN).br(0xD0, "f_r").abs(0xAD, E2.RMOB).br(0xF0, "f_r")
    a.abs(0xBD, E2.MDIR).b(0x29, 0x0F).br(0xD0, "f_go").b(0xA5, 0x10).br(0xF0, "f_go")   # (dungeons only: $10)
    a.b(0xA5, 0x15, 0x29, 0xF8).abs(0xCD, E2.MSTAMP).br(0xF0, "f_k").abs(0x8D, E2.MSTAMP)
    a.b(0x98, 0x48, 0xA9, 0x00, 0x85, 0x0E).abs(0x8D, LVT).b(0xA0, 0x0B)       # ($0E: Moblins; LVT: charging)
    a.label("f_ml").abs(0xB9, 0x034F).b(0xC9, E2.RED_MOBLIN).br(0xF0, "f_mr").b(0xC9, E2.RED_MOBLIN - 1)
    a.br(0xD0, "f_mc").br(0xF0, "f_mb")
    a.label("f_mr").abs(0xB9, E2.MDIR).b(0x29, 0x0F).br(0xF0, "f_mb").abs(0xEE, LVT)
    a.label("f_mb").b(0xE6, 0x0E)
    a.label("f_mc").b(0x88).br(0xD0, "f_ml")
    a.b(0xA0, 0x00, 0xA5, 0x0E, 0xC9, E2.MOB_CROWD).br(0x90, "f_ms").abs(0xAD, LVT).b(0xC9, E2.MOB_CAP)
    a.br(0x90, "f_ms").b(0xC8)
    a.label("f_ms").abs(0x8C, E2.MBAR).b(0x68, 0xA8)
    a.label("f_k").abs(0xAD, E2.MBAR).br(0xD0, "f_r").abs(0xCE, E2.MSTAMP)
    a.label("f_go").b(0x98).abs(0x9D, E2.MDIR).br(0xD0, "f_r")
    # GIB (the Gibdo's update, X): an orange one walks at GIB_WALK; charging (FACE), at GIB_CHARGE until it turns
    a.label("gib").abs(0xAD, GIBF).br(0xD0, "gi_o").b(0xA9, 0x80).abs(0x20, WALK).abs(0x4C, GIB_AT_UPD + 5)
    a.label("gi_o").b(0xB5, 0x98, 0x48).abs(0xBD, 0x03BC).b(0xC9, 0x20).br(0xD0, "gi_w")
    a.b(0xA9, GIB_WALK).abs(0x9D, 0x03BC)
    a.label("gi_w").b(0xA9, 0x80).abs(0x20, WALK).b(0x68).abs(0xBC, 0x03BC).b(0xC0, GIB_CHARGE + 1).br(0xF0, "gi_f")
    a.b(0xD5, 0x98).br(0xF0, "gi_e").b(0xA9, GIB_WALK).abs(0x9D, 0x03BC).br(0xD0, "gi_e")
    a.label("gi_f").b(0xA9, GIB_CHARGE).abs(0x9D, 0x03BC)
    # (a grey one charging, the red ring on: its touch the blast's; touching Link, it explodes)
    a.label("gi_e").abs(0xAD, GIBF).b(0xC9, GIB_GREY).br(0xD0, "gi_r").abs(0xAD, RING).b(0xC9, 0x02).br(0xD0, "gi_r")
    a.abs(0xBD, 0x03BC).b(0xC9, GIB_CHARGE).br(0xD0, "gi_r")
    a.abs(0xAD, DMG + ROCKB).abs(0x8D, DMG + GIBDO).abs(0xAD, HEARTS).b(0x48).abs(0x20, CHECK_COLLISIONS)
    a.b(0xA9, gdmg).abs(0x8D, DMG + GIBDO).b(0x68).abs(0xCD, HEARTS).br(0xD0, "gx")
    a.abs(0x4C, GIB_AT_UPD + 8)                                                   # (after its JSR CHECK_COLLISIONS)
    a.label("gi_r").abs(0x4C, GIB_AT_UPD + 5)
    # (the red ring broken: bank 8's GX8, gambit.enemies2; owner 2026-12-07, bank 4's room)
    from .relics import GATE
    a.label("gx").b(0x8A, 0xA2, E2.FN_GX).abs(0x20, GATE).b(0xAA)
    # EXPLODE (X the enemy): one of Link's bombs blasting where it stands (state $13 at once, the blast's sound: as
    # the Explosive Charm's, never through the lit bomb's end, gambit.relics' Bomb Emblem hook); the kill count; gone
    a.label("explode").b(0xA0, LINK_BOMBS[0]).abs(0xB9, 0x00AC).br(0xF0, "gx_b").b(0xA0, LINK_BOMBS[1])
    a.label("gx_b").b(0xB5, 0x70).abs(0x99, 0x0070).b(0xB5, 0x84).abs(0x99, 0x0084)
    a.b(0xA9, 0x13).abs(0x99, 0x00AC).b(0xA9, 0x18).abs(0x99, 0x0028).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.abs(0xEE, 0x034F).abs(0x4C, 0xFEB1)                                         # (the kill count; gone)
    # EAT (the Like Like's $60th frame holding Link, X): a sword-eater with the magical sword still Link's
    # explodes: Link let go (as the game's), its touch the blast's, the white sword; else the shield eaten
    a.label("eat").abs(0xAD, LKF).br(0xF0, "ea_s").abs(0xAD, SWORD).b(0xC9, 0x03).br(0xF0, "ea_x")
    a.label("ea_s").b(0xA9, 0x00).abs(0x8D, 0x0676).b(0x60)
    a.label("ea_x").b(0x68, 0x68, 0xA9, 0x00).abs(0x8D, 0x0512).abs(0x20, 0x828A)
    a.b(0xA9, 0x02).abs(0x8D, SWORD).abs(0xAD, BROKE).b(0x09, BROKE_SWORD).abs(0x8D, BROKE)
    a.abs(0xAD, DMG + ROCKB).abs(0x8D, DMG + LIKE).abs(0x20, CHECK_COLLISIONS).b(0xA9, ldmg).abs(0x8D, DMG + LIKE)
    a.abs(0x4C, "explode")
    # AIM (UpdateFireball's state 0, once a shot, X the fireball; its end as the game's): Bombamentus' own
    # shot (within 32 px of it as it aims; the statues' stay fireballs) is a red bomb flying (type $29, state $10:
    # BOMB moves it as UpdateFireball does)
    if not plum:                        # (the plum form's seeds: none, its room for the plum's hooks)
        _aim(a)

    # WDROP (a red Wizzrobe's visible time, X; the game's LDA $AC,X / CMP #$B0 after): a Bomber's red bomb at DROP_AT
    a.label("wdrop").abs(0xAD, WIZF).br(0xF0, "wd_r").b(0xB5, 0xAC, 0xC9, DROP_AT).br(0xD0, "wd_r")
    a.abs(0x20, "wbomb")
    a.label("wd_r").b(0xB5, 0xAC, 0xC9, 0xB0, 0x60)
    # WCHK (its bomb / fire checks, X): the game's; a Bomber's the fire only, blue 4, red kills
    # (owner 2026-12-07: a red one's only - WIZF, the stack page's, stale or never set, had the blue ones bomb-proof)
    a.label("wchk").abs(0xBD, 0x034F).b(0xC9, WIZ).br(0xD0, "wc_o").abs(0xAD, WIZF).br(0xD0, "wc_u")
    a.label("wc_o").b(0xA0, 0x10).abs(0x20, CHECK_BF).b(0xA0, 0x11).abs(0x4C, CHECK_BF)
    a.label("wc_u").b(0xA9, WIZ_MASK).abs(0x9D, 0x04B2).b(0xA0, 0x10).abs(0x20, "wfire").b(0xA0, 0x11)
    a.label("wfire").b(0x84, 0x00).abs(0xB9, 0x00AC).b(0xC9, 0x20).br(0x90, "wf_r")          # (a fire: $20 and up)
    a.b(0xA9, 0x20, 0x85, 0x09).abs(0xAD, CANDLE).b(0xC9, 0x02, 0xA9, WIZ_BLUE).br(0x90, "wf_d").b(0xA9, WIZ_RED)
    a.label("wf_d").b(0x85, 0x07, 0xA9, 0x0E, 0x85, 0x0D)
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x08, 0x85, 0x04).abs(0xB9, 0x0084).b(0x18, 0x69, 0x08, 0x85, 0x05)
    a.b(0xA5, 0x0D).abs(0x20, COLLIDE).br(0xF0, "wf_r").abs(0x20, HIT)
    a.abs(0xBD, 0x04B2).b(0x25, 0x09).br(0xD0, "wf_r").abs(0x20, KNOCK)
    a.label("wf_r").b(0x60)
    # WDEATH (the death's kill count, X): a Bomber leaves a red bomb as it dies
    a.label("wdeath").abs(0xBD, 0x034F).b(0xC9, WIZ).br(0xD0, "wb_r").abs(0xAD, WIZF).br(0xF0, "wb_r")
    # WBOMB (X the Wizzrobe): a red bomb at its feet; at most 3 out, none within 16 px of another (X, Y kept)
    a.label("wbomb").b(0x98, 0x48, 0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("wb_l").abs(0xB9, 0x034F).b(0xC9, BOMB).br(0xD0, "wb_n").b(0xE6, 0x0E)
    a.b(0xB5, 0x70, 0x18, 0x69, 0x04, 0x38).abs(0xF9, 0x0070).abs(0x20, "abs").b(0xC9, 0x10).br(0xB0, "wb_n")
    a.b(0xB5, 0x84, 0x38).abs(0xF9, 0x0084).abs(0x20, "abs").b(0xC9, 0x10).br(0x90, "wb_x")
    a.label("wb_n").b(0x88).br(0xD0, "wb_l")
    a.b(0xA5, 0x0E, 0xC9, 0x03).br(0xB0, "wb_x")
    a.abs(0x20, FIND_EMPTY).br(0xF0, "wb_x")                                        # (Y: an empty slot)
    a.b(0x8A, 0x48, 0x98, 0xAA, 0xA9, BOMB).abs(0x20, SET_TYPE)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x95, 0xAC)                                # (no spawn cloud; state 0)
    a.b(0x68, 0xA8, 0x94, 0x98)                                                    # (its owner)
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x04, 0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84)
    a.b(0x98, 0xAA)
    a.label("wb_x").b(0x68, 0xA8)
    a.label("wb_r").b(0x60)
    # KDEATH (leveling off: the death's own kill count after WDEATH)
    a.label("kdeath").abs(0x20, "wdeath").abs(0xBD, 0x034F).b(0xC9, 0x11).br(0xF0, "kd_r").abs(0xEE, 0x034F)
    a.label("kd_r").b(0x60)
    # SHOT (the walkers' shot, once a shot; X the shooter, the new shot's slot $59): a hard red Octorok's rock is
    # a red bomb (ROCKB)
    a.label("shot").abs(0x20, SPAWN).br(0x90, "sh_r").b(0xA4, 0x59).abs(0xB9, 0x034F).b(0xC9, ROCK).br(0xD0, "sh_s")
    a.abs(0xBD, 0x034F).b(0xC9, OCT_BLUE).br(0xB0, "sh_s").abs(0xAD, ROK).br(0xF0, "sh_s")
    a.b(0xA9, ROCKB).abs(0x99, 0x034F)
    # (owner 2026-12-09) a Darkernut Lynel's sword goes four ways: three more, with 3 monsters or fewer in the room
    a.label("sh_s").abs(0xBD, 0x034F).b(0xC9, LYNEL).br(0xD0, "sh_ok")
    a.abs(0x20, "lvl").b(0xC9, SC.lv("lynel", LYN_AT)).br(0x90, "sh_ok")
    a.b(0xA4, 0x59).abs(0xB9, 0x034F).b(0x85, 0x0A, 0xA9, 0x00, 0x85, 0x0B, 0xA0, 0x0B)   # ($0A the sword's type)
    a.label("sh_c").abs(0xB9, 0x034F).br(0xF0, "sh_cn").b(0xC9, MONSTERS).br(0xB0, "sh_cn").b(0xE6, 0x0B)
    a.label("sh_cn").b(0x88).br(0xD0, "sh_c")
    a.b(0xA5, 0x0B, 0xC9, MAX_MONSTERS + 1).br(0xB0, "sh_ok")                  # a crowded room: one sword
    a.b(0xB5, 0x98, 0x85, 0x0B, 0xA9, 0x03, 0x85, 0x0C)                         # ($0B its way; $0C the next)
    a.label("sh_d").b(0xA4, 0x0C).abs(0xB9, "lydirs").b(0xC5, 0x0B).br(0xF0, "sh_dn")
    a.b(0x95, 0x98, 0xA5, 0x0A).abs(0x20, SPAWN)                                # (X back: SPAWN's $0340)
    a.label("sh_dn").b(0xC6, 0x0C).br(0x10, "sh_d")
    a.b(0xA5, 0x0B, 0x95, 0x98)
    a.label("sh_ok").b(0x38)
    a.label("sh_r").b(0x60)
    a.label("lydirs").b(*LYN_DIRS)
    # PCOL (UpdatePeahat flying, X it): a blue one also takes the weapons' check, all but fire blocked, its mask back
    a.label("pcol").abs(0x20, "lvl").b(0xC9, SC.lv("peahat", PEA_AT)).br(0xB0, "pc_b").abs(0x4C, LINK_COL)
    a.label("pc_b").abs(0xBD, 0x04B2).b(0x48, 0xA9, 0xDF).abs(0x9D, 0x04B2).abs(0x20, MON_COL)
    a.b(0x68).abs(0x9D, 0x04B2).b(0x60)
    # RDRAW (a rock's draw, Y its type; the game's loop of four INC $00, faster): a red bomb is drawn as a bomb,
    # or on the shield blasts
    a.label("rdraw").b(0xA5, 0x00, 0x18, 0x69, 0x04, 0x85, 0x00, 0xC0, ROCKB).br(0xF0, "rd_b").b(0xA9, 0x00, 0x60)
    a.label("rd_b").b(0x68, 0x68, 0xB5, 0xAC, 0x29, 0xF0, 0xC9, 0x30).br(0xD0, "rd_d")
    a.abs(0xCE, 0x034C).abs(0x4C, "boom")
    a.label("rd_d").b(0xA9, 0x00).abs(0x4C, "draw")
    # REND (a shot's end: a wall, the room's edge, Link): a red bomb blasts
    a.label("rend").abs(0xBD, 0x034F).b(0xC9, ROCKB).br(0xF0, "re_b")
    a.b(0xC9, 0x55).br(0xF0, "re_k").b(0xC9, 0x56).br(0xF0, "re_k").abs(0x4C, REND_AT + 11)
    a.label("re_k").abs(0x4C, REND_AT + 14)
    a.label("re_b").abs(0xCE, 0x034C).abs(0x4C, "boom")
    # FLY (type $29, state $10: the shot): UpdateFireball's moves ($83CC-$83F9), then out of the room or at Link
    # (12 px) a blast, else drawn as a bomb
    a.label("fly").b(0xB5, 0x28).br(0xD0, "fb_b")
    a.b(0xB5, 0x98).abs(0x20, 0x6FB6).br(0xD0, "fl_m").abs(0x4C, "boom")
    a.label("fl_m").abs(0xBD, 0x0412).b(0x85, 0x0F).abs(0xBD, 0x041F).abs(0xBC, 0x0451).abs(0x20, 0x8407)
    a.abs(0x9D, 0x0451)
    a.abs(0xBD, 0x0437).b(0x85, 0x0F).abs(0xBD, 0x0444).abs(0xBC, 0x045E).abs(0x20, 0x8407).abs(0x9D, 0x045E)
    a.label("fb_b").b(0xA9, 0x00).abs(0x9D, 0x0394)                               # (as $8371 does)
    a.b(0xB5, 0x70, 0xC9, 0x1C).br(0x90, "fb_x").b(0xC9, 0xDC).br(0xB0, "fb_x")      # out of the room: blast
    a.b(0xB5, 0x84, 0xC9, 0x58).br(0x90, "fb_x").b(0xC9, 0xCC).br(0xB0, "fb_x")
    a.b(0xA5, 0x70, 0x18, 0x69, 0x04, 0x38, 0xF5, 0x70).abs(0x20, "abs").b(0xC9, 0x0C).br(0xB0, "fb_d")
    a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).abs(0x20, "abs").b(0xC9, 0x0C).br(0xB0, "fb_d")
    a.label("fb_x").abs(0x4C, "boom")
    a.label("fb_d").b(0xB5, 0x70, 0x85, 0x00, 0xB5, 0x84, 0x85, 0x01, 0xA9, 0x00).abs(0x4C, "draw")
    # BOOM: the object X becomes a red bomb, blasting (Z set)
    a.label("boom").b(0xA9, BOMB).abs(0x9D, 0x034F).b(0xA9, 0x02, 0x95, 0xAC, 0xA9, 0x10, 0x95, 0x28)
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2).b(0x95, 0x98).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF).b(0xA9, 0x00, 0x60)        # (no weapon checks)
    # BOMB (type $29's update, X): 0 set up, 1 lit, 2 big cloud (the blast), 3 small clouds, then gone
    a.label("bomb").b(0xB5, 0xAC, 0xC9, 0x10).br(0x90, "b_0").abs(0x4C, "fly")
    a.label("b_0").b(0xB5, 0xAC).br(0xD0, "b_1")
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2).b(0xA9, 0x30, 0x95, 0x28, 0xF6, 0xAC)
    a.abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF)
    a.label("b_1").b(0xB5, 0x28).br(0xD0, "b_draw")
    a.b(0xB5, 0xAC, 0xC9, 0x03).br(0x90, "b_next")
    a.b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x95, 0xAC, 0x60)                         # gone
    a.label("b_next").b(0xF6, 0xAC, 0xA9, 0x10, 0x95, 0x28)
    a.b(0xB5, 0xAC, 0xC9, 0x02).br(0xD0, "b_draw").b(0xA9, 0x10).abs(0x8D, 0x0603)   # the blast sound
    a.label("b_draw").b(0xB5, 0xAC, 0xC9, 0x02).br(0xD0, "b_nohit").abs(0x20, "hit")
    a.label("b_nohit").b(0xB5, 0x70, 0x85, 0x00, 0xB5, 0x84, 0x85, 0x01)
    a.b(0xB5, 0xAC, 0x38, 0xE9, 0x01).abs(0x20, "draw")                          # 0 the bomb, 1 big, 2 small
    a.b(0xB5, 0xAC, 0xC9, 0x02).br(0x90, "b_r").b(0xA0, 0x02)
    a.label("c_lp").b(0x98, 0x48, 0xA5, 0x15, 0x4A).br(0x90, "c_set").b(0x98, 0x18, 0x69, 0x06, 0xA8)
    a.label("c_set").b(0xB5, 0x84, 0x18).abs(0x79, "cy").b(0x85, 0x01)
    a.b(0xB5, 0x70, 0x18).abs(0x79, "cx").b(0x85, 0x00)
    a.b(0xB5, 0xAC, 0x38, 0xE9, 0x01).abs(0x20, "draw")
    a.b(0x68, 0xA8, 0x88).br(0x10, "c_lp")
    a.label("b_r").b(0x60)
    # the blast on Link: within $18 on both axes, the game's own contact check (the bomb moved onto Link for it)
    a.label("hit").b(0xA5, 0x70, 0x38, 0xF5, 0x70).abs(0x20, "abs").b(0xC9, 0x18).br(0xB0, "h_r")
    a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).abs(0x20, "abs").b(0xC9, 0x18).br(0xB0, "h_r")
    a.b(0xB5, 0x70, 0x48, 0xB5, 0x84, 0x48, 0xA5, 0x70, 0x95, 0x70, 0xA5, 0x84, 0x95, 0x84)
    a.abs(0x20, CHECK_COLLISIONS)
    a.b(0x68, 0x95, 0x84, 0x68, 0x95, 0x70)
    a.label("h_r").b(0x60)
    a.label("abs").br(0xB0, "a_r").b(0x49, 0xFF, 0x69, 0x01)
    a.label("a_r").b(0x60)
    # DRAW: frame A of the bomb item at [00] / [01], red
    a.label("draw").b(0x85, 0x0C, 0xA9, 0x00, 0x85, 0x0F, 0xA9, 0x02, 0x85, 0x04, 0x85, 0x05, 0xA0, 0x01)
    a.abs(0x4C, WRITE_ITEM_SPRITES)
    # HSHOT (a flying Gleeok head's shot, X the head): below GLEE_AT the game's fireball; from it the red
    # Wizzrobe's beam (none while the clock stops time), straight at Link along the longer of the two distances
    if gleeok == "firebat":             # (owner 2026-12-07: the firebat Gleeok's on, its bat - gambit.enemies2's FBS)
        from .enemies2 import FBF, FN_FBS
        from .relics import GATE
        a.label("hshot").abs(0xAD, FBF).br(0xF0, "hs_v").b(0x8A, 0xA2, FN_FBS).abs(0x20, GATE).b(0xAA, 0x60)
        a.label("hs_v").b(0xA9, FIREBALL).abs(0x4C, MAKE_SHOT)
    elif gleeok == "frost":             # (owner 2026-12-08: the frost Gleeok on, a neck's head's (X 5) ice flame -
        from .enemies2 import GLF, FN_FGS   #  gambit.enemies2's FGS; the flying heads' fireballs as the game's)
        from .relics import GATE
        a.label("hshot").b(0xE0, 0x05).br(0xD0, "hs_v").abs(0xAD, GLF).br(0xF0, "hs_v")
        a.b(0x8A, 0xA2, FN_FGS).abs(0x20, GATE).b(0xAA, 0x60)
        a.label("hs_v").b(0xA9, FIREBALL).abs(0x4C, MAKE_SHOT)
    else:
        a.label("hshot").abs(0x20, "blvl").b(0xC9, SC.lv("gleeok", GLEE_AT)).br(0xB0, "hs_b")
        a.b(0xA9, FIREBALL).abs(0x4C, MAKE_SHOT)
    a.label("hs_b").abs(0xAD, CLOCK).br(0xD0, "hs_r").b(0x8A, 0x48, 0xA9, BEAM, 0x85, 0x00).abs(0x20, MAKE_BEAM)
    a.b(0x68, 0xAA).br(0x90, "hs_r").b(0xA9, 0x04).abs(0x8D, 0x0604)                  # (the Wizzrobe's sound)
    a.b(0xA5, 0x70, 0x38, 0xF5, 0x70, 0x08).abs(0x20, "abs").b(0x85, 0x01, 0xA9, 0x01, 0x28).br(0xB0, "hs_x")
    a.b(0xA9, 0x02)
    a.label("hs_x").b(0x85, 0x02, 0xA5, 0x84, 0x38, 0xF5, 0x84, 0x08).abs(0x20, "abs").b(0x85, 0x03, 0xA9, 0x04, 0x28)
    a.br(0xB0, "hs_y").b(0xA9, 0x08)
    a.label("hs_y").b(0xA4, 0x01, 0xC4, 0x03).br(0x90, "hs_s").b(0xA5, 0x02)
    a.label("hs_s").b(0xA4, 0x59).abs(0x99, 0x0098)
    a.label("hs_r").b(0x60)
    a.label("cy").b(*CLOUD_Y)
    a.label("cx").b(*CLOUD_X)
    return a


def moblins_only(rom: bytearray) -> None:
    """(Enemy Mix without New Enemies) InitObject's health store: the blue Moblin's colors in a level, nothing else."""
    a = Asm(space.next_free(rom, "bank4"))
    a.label("init").abs(0x9D, 0x0485).b(0xA5, 0x00, 0xC9, MOBLIN).br(0xF0, "mb").b(0x60)
    moblin_code(a)
    assert space.alloc(rom, "bank4", a.bytes()) == a.org
    R.expect(rom, R.off(7, INIT_AT), INIT_BYTES, "InitObject's STA ObjHP,X")
    rom[R.off(7, INIT_AT):R.off(7, INIT_AT) + 3] = bytes([0x20, a.org & 0xFF, a.org >> 8])


def apply(rom: bytearray, kill: bool = True, plum: bool = False, gleeok: str = "dark", aqua_at=None) -> dict:
    """kill: hook the death's kill count here (leveling off; leveling's own hook calls WDEATH first); plum: the seed's
    Aquamentus not the grey one (plum or frost: gambit.enemies2; no Bombamentus' shot here)."""
    R.expect(rom, R.off(7, 0xEA9A), bytes([0xAD, PUSHED & 0xFF, PUSHED >> 8, 0xC9, PUSH_TYPES[1], 0xF0, 0x28, 0xC9,
                                          PUSH_TYPES[2], 0xF0, 0x06, 0xC9, PUSH_TYPES[0]]), "the pushed block's palette")
    a = init_code(space.next_free(rom, "bank4"), rom, plum, gleeok)
    assert space.alloc(rom, "bank4", a.bytes()) == a.org
    L = a.labels
    for at, old, lab in ((WDROP_AT, WDROP_BYTES, "wdrop"), (WCHK_AT, WCHK_BYTES, "wchk")):
        R.expect(rom, R.off(4, at), old, "the red Wizzrobe's " + lab)
        new = bytes([0x20, L[lab] & 0xFF, L[lab] >> 8])
        if len(old) > 4:                # (past it: a JMP to the game's next instruction)
            new += bytes([0x4C, (at + len(old)) & 0xFF, (at + len(old)) >> 8])
        new += b"\xEA" * (len(old) - len(new) if len(old) <= 4 else 0)
        rom[R.off(4, at):R.off(4, at) + len(new)] = new
    if kill:
        R.expect(rom, R.off(7, KILL_AT), KILL_BYTES, "the death's kill count")
        rom[R.off(7, KILL_AT):R.off(7, KILL_AT) + 10] = bytes([0x20, L["kdeath"] & 0xFF, L["kdeath"] >> 8]) + b"\xEA" * 7
    R.expect(rom, R.off(7, INIT_AT), INIT_BYTES, "InitObject's STA ObjHP,X")
    rom[R.off(7, INIT_AT):R.off(7, INIT_AT) + 3] = bytes([0x20, L["init"] & 0xFF, L["init"] >> 8])
    for at in HARD_CHECKS:              # LDA HARD / BEQ (the game's target), its old BEQ after it
        o = R.off(4, at)
        R.expect(rom, o, bytes.fromhex("a416b92d06"), "a second-quest check")
        if rom[o + 5] == 0xD0:          # (the 2Q level set: always the second quest's way, gambit.dungeons)
            continue
        assert rom[o + 5] == 0xF0, hex(rom[o + 5])
        target = at + 7 + (rom[o + 6] ^ 0x80) - 0x80
        rom[o:o + 5] = bytes([0xAD, HARD & 0xFF, HARD >> 8, 0xF0, (target - (at + 5)) & 0xFF])
    R.expect(rom, R.off(4, WALK_AT), WALK_BYTES, "the Darknuts' walk")
    rom[R.off(4, WALK_AT):R.off(4, WALK_AT) + 3] = bytes([0x20, L["walk"] & 0xFF, L["walk"] >> 8])
    R.expect(rom, R.off(4, FACE_AT), FACE_BYTES, "the walkers' turn to face Link")
    rom[R.off(4, FACE_AT):R.off(4, FACE_AT) + 4] = bytes([0x20, L["face"] & 0xFF, L["face"] >> 8, 0xEA])
    R.expect(rom, R.off(4, PAUSE), bytes.fromhex("a50148a000bdf004"), "the Stalfos' pause")
    R.expect(rom, R.off(4, AIM_AT), AIM_BYTES, "UpdateFireball's aim")
    if not plum:
        rom[R.off(4, AIM_AT):R.off(4, AIM_AT) + 3] = bytes([0x4C, L["aim"] & 0xFF, L["aim"] >> 8])
    from .enemies2 import AQP_AT                # (the threshold gambit.leveling's XP goes by)
    L["aqua_at"] = aqua_at if aqua_at is not None else AQP_AT if plum else AQUA_AT   # (the rose form's: its own)
    R.expect(rom, R.off(4, HEAD_SHOT_AT), HEAD_SHOT_BYTES, "the flying Gleeok head's shot")
    R.expect(rom, R.off(4, MAKE_BEAM), bytes.fromhex("20bbfef037a500"), "the Wizzrobe's beam made")
    assert rom[R.off(1, DMG + 0x3870 + BEAM)] == 4, "the beam's damage"
    rom[R.off(4, HEAD_SHOT_AT):R.off(4, HEAD_SHOT_AT) + 5] = bytes([0x20, L["hshot"] & 0xFF, L["hshot"] >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(4, GIB_AT_UPD), GIB_BYTES, "the Gibdo's walk")
    R.expect(rom, R.off(1, RING_TUNIC + 0x3870), RING_TUNIC_BYTES, "the tunic by the ring")
    R.expect(rom, R.off(4, EAT_AT), EAT_BYTES, "the Like Like's eating")
    R.expect(rom, R.off(4, 0x828A), bytes.fromhex("a9f88d40028d4402"), "the Like Like's letting go")
    rom[R.off(4, EAT_AT):R.off(4, EAT_AT) + 5] = bytes([0x20, L["eat"] & 0xFF, L["eat"] >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(7, 0xEA2B), bytes.fromhex("a616bc0eeab904688d926b"), "the tunic sent")
    rom[R.off(4, GIB_AT_UPD):R.off(4, GIB_AT_UPD) + 3] = bytes([0x4C, L["gib"] & 0xFF, L["gib"] >> 8])
    R.expect(rom, R.off(4, PCOL_AT), PCOL_BYTES, "UpdatePeahat's flying collision")
    rom[R.off(4, PCOL_AT):R.off(4, PCOL_AT) + 3] = bytes([0x4C, L["pcol"] & 0xFF, L["pcol"] >> 8])
    R.expect(rom, R.off(4, SHOT_AT), SHOT_BYTES, "the walkers' shot")
    rom[R.off(4, SHOT_AT):R.off(4, SHOT_AT) + 3] = bytes([0x20, L["shot"] & 0xFF, L["shot"] >> 8])
    R.expect(rom, R.off(4, RDRAW_AT), RDRAW_BYTES, "a rock's draw")
    rom[R.off(4, RDRAW_AT):R.off(4, RDRAW_AT) + 9] = bytes([0x20, L["rdraw"] & 0xFF, L["rdraw"] >> 8,
                                                             0x4C, (RDRAW_AT + 9) & 0xFF, (RDRAW_AT + 9) >> 8,
                                                             0xEA, 0xEA, 0xEA])
    R.expect(rom, R.off(4, REND_AT), REND_BYTES, "a shot's end")
    rom[R.off(4, REND_AT):R.off(4, REND_AT) + 3] = bytes([0x4C, L["rend"] & 0xFF, L["rend"] >> 8])
    t2 = R.off(7, UPDATE_TABLE) + 2 * ROCKB
    assert rom[t2:t2 + 2] == rom[R.off(7, UPDATE_TABLE) + 2 * ROCK:R.off(7, UPDATE_TABLE) + 2 * ROCK + 2]
    d2 = R.off(1, DMG + 0x3870 + ROCKB)
    assert rom[d2] == 0x80, hex(rom[d2])
    rom[d2] = BOMB_DMG                  # (its touch: the blast's)
    t = R.off(7, UPDATE_TABLE) + 2 * BOMB
    assert rom[t:t + 2] == rom[R.off(7, UPDATE_TABLE):R.off(7, UPDATE_TABLE) + 2], "type $29: DoNothing"
    rom[t:t + 2] = bytes([L["bomb"] & 0xFF, L["bomb"] >> 8])
    d = R.off(1, DMG + 0x3870 + BOMB)
    assert rom[d] == 0x80, hex(rom[d])
    rom[d] = BOMB_DMG
    return L


def pvfr9(org):
    """(owner 2026-12-11, stats) PVFR (bank 9, the armed play frame while POLS_ARROW isn't $16): the Darkernut Pols
    Voices - a bomb's blast within POLS_REACH takes POLS_BOMB (the game's DealDamage; its invincible time after);
    each turn a thrown sword (type $57, the game's Shoot: 4 shots at most) with POLS_MAX monsters or fewer in the room.
    None up: POLS_ARROW back ($16, the game's), and the frame off. ($0B Pols Voices, $0C monsters.)"""
    a = Asm(org)
    n = [0]

    def adiff(m):                       # A = |A - m| (m zero page)
        n[0] += 1
        a.b(0x38, 0xE5, m).br(0xB0, f"pd{n[0]}").b(0x49, 0xFF, 0x69, 0x01).label(f"pd{n[0]}")

    a.label("pvfr").b(0xA9, 0x00, 0x85, 0x0B, 0x85, 0x0C, 0xA0, 0x0B)
    a.label("pc_l").abs(0xB9, 0x034F).br(0xF0, "pc_n").b(0xC9, MONSTERS).br(0xB0, "pc_n").b(0xE6, 0x0C, 0xC9, POLS)
    a.br(0xD0, "pc_n").b(0xE6, 0x0B)
    a.label("pc_n").b(0x88).br(0xD0, "pc_l")
    a.b(0xA5, 0x0B).br(0xD0, "pv_on").b(0xA9, POLS).abs(0x8D, POLS_ARROW).b(0x60)
    a.label("pv_on").b(0xA2, 0x0B).br(0xD0, "pv_l")
    a.label("pv_s").abs(0x4C, "pv_x")
    a.label("pv_l").abs(0xBD, 0x034F).b(0xC9, POLS).br(0xD0, "pv_s").abs(0xBD, 0x0405).br(0xD0, "pv_s")
    # (a blast: Link's bombs, slots $10-$11, their blast's states $13-$1F; not while it's flashing)
    a.abs(0xBD, 0x04F0).br(0xD0, "pv_t").b(0xA0, 0x11)
    a.label("pb_l").abs(0xB9, 0x00AC).b(0xC9, 0x13).br(0x90, "pb_n").b(0xC9, 0x20).br(0xB0, "pb_n")
    a.abs(0xB9, 0x0070).b(0x85, 0x00, 0xB5, 0x70)
    adiff(0x00)
    a.b(0xC9, POLS_REACH).br(0xB0, "pb_n").abs(0xB9, 0x0084).b(0x85, 0x00, 0xB5, 0x84)
    adiff(0x00)
    a.b(0xC9, POLS_REACH).br(0xB0, "pb_n")
    a.b(0x8A, 0x48, 0xA9, POLS_BOMB, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x09).abs(0x20, DEAL_DAMAGE).b(0x68, 0xAA)
    a.b(0xA9, 0x10).abs(0x9D, 0x04F0).br(0xD0, "pv_s")
    a.label("pb_n").b(0x88, 0xC0, 0x10).br(0xB0, "pb_l")
    # (a turn: its facing not its last; none yet: only noted)
    a.label("pv_t").b(0xB5, 0x98).abs(0xDD, 0x0140).br(0xF0, "pv_x").abs(0xBC, 0x0140).abs(0x9D, 0x0140)
    a.b(0xC0, 0x00).br(0xF0, "pv_x").b(0xA5, 0x0C, 0xC9, POLS_MAX + 1).br(0xB0, "pv_x")
    a.abs(0xAD, 0x034C).b(0xC9, 0x04).br(0xB0, "pv_x").b(0x86, 0x0D).abs(0x20, 0xFEBB).b(0xA6, 0x0D).br(0xF0, "pv_x")
    a.abs(0xEE, 0x034C).b(0xA6, 0x59, 0xA9, SWORD_SHOT).abs(0x20, 0xFEB3).b(0xA6, 0x0D, 0xA4, 0x59)
    a.b(0xA9, 0x10).abs(0x99, 0x00AC).b(0xA9, 0x00).abs(0x99, 0x0028)
    a.b(0xB5, 0x98).abs(0x99, 0x0098).b(0xB5, 0x70).abs(0x99, 0x0070).b(0xB5, 0x84).abs(0x99, 0x0084)
    a.label("pv_x").b(0xCA).br(0xF0, "pv_r").abs(0x4C, "pv_l")
    a.label("pv_r").b(0x60)
    return a
