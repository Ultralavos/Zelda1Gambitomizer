"""More new enemies (owner 2026-12-04: Legend of Link's others, on the New Enemies option; gambit.enemies has the
first ones and its level LVL: heart containers - 1, + 1 magical sword, + 1 red ring, 15 at most: gambit.scaling).

Their code is mostly in bank 8 (gambit.relics' gate: bank 4 is nearly full), reached from InitObject (gambit.enemies'
INIT ends with MORE: STX ESLOT / LDX #FN_INIT / JSR GATE / LDX ESLOT), from Link's harm (HARM) and from small bank 4
hooks where an enemy's own update needs it every frame (only for the kinds named, and only when the room has them:
their flags, set by each one's init). Nothing runs on an ordinary frame but a flag's check.

Red Moblins (LoL's): from level 7 (8 containers' worth): 6 health, 2 on touch, the blue enemies' palette (1), XP 10;
  as the Ropes and grey Gibdos (owner 2026-12-04): when its walk turns it to face Link, lined up with him, it charges
  at MOB_CHARGE (owner 2026-12-04: $50, a step below the Rope's) until it turns, a wall is ahead, the room's edge or
  it stops moving (a block: MPOS); then it is set on the nearest square, its grid offset 0
  (its walk turns only on the squares: a charge's 1-2 px steps can pass them by). Hooks: gambit.enemies' FACE (the walkers' turn: MDIR), UpdateMoblin's
  UpdateObject's entry for $04 (the blue
  Moblins' stays: nothing for them): MOB, UpdateMoblin's start ($87BF) then the charge or its own.
Goriya Chargers (LoL's; owner 2026-12-04: the Darknut's colors): blue Goriyas ($05) in a level from level 11 (12
  containers' worth): 6 health, 4 on touch, XP 15, drawn in the Darkernut's colors (palette 3, sent as its). Its
  boomerang doesn't hurt Link: it stuns him for STUN_FRAMES (no buttons; no knockback, no flashing), and
  CHARGE_DELAY frames after the hit that Goriya charges at him (2 px a frame, straight along the axis he is nearer
  lined up on, until a wall, the room's edge, 16 px past him, touching him or CHARGE_MAX frames; it starts from a
  square, as its walk needs). Hooks: UpdateObject's entry for $05 (bank 7 $FBB4: GOR, only the charging slot goes
  on to bank 8), the play frame's JSR $6E1D (WRAM: while ARMed - a stun or gambit.ganon's driver - its first instruction a JMP to
  COMMON's FRAME: the buttons cleared while STUN; nothing a frame otherwise), Link's harm
  (WRAM $7B3A's JSR $7E26, the knockback, before the damage: HARM, a stub in every bank 0-6 at COMMON: the hit
  skipped for the boomerang).
Keese (LoL's): blue and black Keese in a level from level 5 (6 containers' worth): the blue ones' frames in palette
  3 (the level's, the black ones' already), each kill in the room (at most KEESE_CAP) speeds the rest up (a quarter
  of their own speed more a kill), a bite costs 1 heart and a rupee (none to take: 2 hearts), XP 7. Hooks: the
  Keese's flight (bank 4 $8489: JSR $84A1 -> KFLY), HARM.
Zols and Gels (LoL's): from level 8 (9 containers' worth; owner 2026-12-04): Zols 4 health, red (palette 2); Gels 2; a Gel a Zol
  splits into becomes a Zol after GEL_TIME frames, with 2 health gaining 1 every ZOL_REGEN frames up to 4; such a
  Zol's death doesn't count toward the room's kills (as split Zols never do). Hooks: the split (bank 4 $8520: its
  new Gel's state), the Gels' and Zols' updates (UpdateObject's entries for $13 and $14), the death's kill count
  (gambit.enemies' WDEATH first: DEATH).
Orange Vires (owner 2026-12-08): Vires in a level from Link's Lv11 (VIRE_AT): 5 health, drawn orange (the red
  enemies' palette, 2); hit but not killed, one splits (as the game's: two, where it stood) into the seed's pick from
  its level's enemy group (VIRE_PICKS, the first the group has; none: the game's red Keese) instead of the Keese:
  set on the nearest square (owner 2026-12-12: not while stunned - VH4, bank 4 $9DC4); no XP for them (MK 2: gambit.leveling's kill), counted as the Keese are (the game's
  split: the room's count one more). Hooks: the split's new Keese (bank 4 $9D75: VS4, then bank 9's VSPL); the
  init (bank 9's VINIT, from E2INIT)."""
from . import scaling as SC
from . import rom as R, space
from .asm import Asm

FN_INIT, FN_HARM, FN_GOR, FN_FRAME = 0x14, 0x15, 0x17, 0x16
FN_VINIT, FN_VSPL = 0x41, 0x42          # (owner 2026-12-08: the orange Vire, bank 9)
VIRE, VIRE_AT, VIRE_HP = 0x12, 10, 0x50   # (Link's Lv11; 5 health)
VIREF = 0x0175                          # 1: the room's Vires are orange (set by each one's init)
VHIT_AT, VHIT_BYTES = 0x9DC4, bytes.fromhex("bd0504d007")   # bank 4: a Vire's split check (LDA $0405,X / BNE: none)
VSPLIT_AT, VSPLIT_BYTES = 0x9D75, bytes.fromhex("a91c85002095b1")   # bank 4: the split's Keese (LDA #$1C / STA $00 /
                                                                    #  JSR the spawn)
# (owner 2026-12-08) the orange Vire's split: the first of these its level's enemy group has (the Darkernut, the
# Charger Moblin, the orange Gibdo, the Goriya Charger: those kinds' own forms at Link's level)
VIRE_PICKS = (0x23, 0x0B, 0x0C, 0x04, 0x30, 0x01, 0x05, 0x16, 0x2A, 0x28)   # (owner 2026-12-08: no red Goriyas)
FRAME_WRAM, FRAME_WRAM_BYTES = 0x6E1D, (0xA2, 0x60)  # WRAM: the play frame's JSR $6E1D: LDX #$60 / LDA #$F8
ESLOT = 0x0120                          # the object a bank 8 routine is for (X)
RMOB = 0x0121                           # 1: the room's red Moblins are leveled (set by each one's init)
LVT = 0x0122                            # (bank 8's LVL: its sum)
RES = 0x0123                            # a bank 8 routine's answer
STUN, CHG, CSLOT, CTIME = 0x0124, 0x0125, 0x0126, 0x0127   # the stun left; the charge's delay, slot, frames left
GORF = 0x0128                           # 1: the room's blue Goriyas are Chargers
KEESEF = 0x0129                         # 1: the room's Keese are leveled
ZOLF = 0x012A                           # 1: the room's Zols and Gels are leveled
KMARK = 0x0130                          # per slot (12): a Keese's step fraction
MPOS = 0x0154                           # per slot (1-11: $0155-$015F): a charging red Moblin's x ^ y last frame
STALL = 4                               # (frames meant to move and didn't: the charge ends)
MSTAMP, MBAR = 0x01BE, 0x01BF           # the frame the Moblins were last counted; 1: no new charge then
MOB_CROWD, MOB_CAP = 5, 2               # (owner 2026-12-04, lag) with 5+ Moblins on screen, MOB_CAP charge at once
ZMARK = 0x0140                          # per slot (12): a Gel's count / a Zol's ($80+: one a Gel became)
MDIR = 0x0100                           # per slot (12): a red Moblin's charge (its direction, bits 0-3; 0: none; bits 4-6 its stall count)
HEARTS, SWORD, RING, RUPEES = 0x066F, 0x0657, 0x0662, 0x066D
DMG, PALT, FRAMES = 0x7A4A, 0x76DF, 0x7594
UPDATE_TABLE = 0xFBB4                   # bank 7: UpdateObject's table
BUF = 0x0301
PALF = 0x0195                           # gambit.enemies' frame the colors were last queued
BROWN_COLORS = (0x0F, 0x1C, 0x16)       # (gambit.enemies' Darkernut's)
COMMON = 0xBF2F                         # banks 0-6: free in both ROMs (the switchable banks' common room)
FRAME_STUB = COMMON + 19                # (common_stubs' FRAME)

RED_MOBLIN = 0x04
MOB_AT, MOB_HP, MOB_DMG, MOB_XP, MOB_CHARGE = 7, 0x60, 2, 10, 0x50   # (owner 2026-12-04: a step below the Rope's $60)
MOB_HOOK, MOB_BYTES = 0x87C7, bytes.fromhex("a05b4cd187")   # bank 4: UpdateMoblin's shooter setup
MOB_WALK = 0x87D1                       # LDA #$20 / STA $01 (the speed), then the shooter walk at $87D5
MOB_SHOOT = 0x87E8                      # (the shooter walk past its type checks: $03, $01, $09, $0A)

GORIYA, BOOMERANG = 0x05, 0x5C
GOR_AT, GOR_HP, GOR_DMG, GOR_XP = 11, 0x60, 4, 15
STUN_FRAMES, CHARGE_DELAY, CHARGE_MAX = 30, 20, 64
GOR_UPDATE = 0x8119                     # bank 4: the Goriyas' update
HARM_AT, HARM_BYTES = 0x7B3A, bytes.fromhex("20267e")    # WRAM: Link hit: JSR the knockback, then the damage
KNOCK = 0x7E26
STUN_AT, STUN_BYTES = 0xEDBF, bytes.fromhex("209ab2")    # bank 7: Link's update, bank 5 in: JSR his input step
LINK_INPUT = 0xB29A
TILE_AT = 0xEDFA                        # bank 7: the tile ahead (Y, $0F the direction)

KEESE, KEESE_RED, KEESE2 = 0x1B, 0x1C, 0x1D
KEESE_AT, KEESE_CAP, KEESE_XP = 5, 7, 7
KFLY_AT, KFLY_BYTES = 0x8489, bytes.fromhex("20a184")   # bank 4: the Keese's flight
KFLY = 0x84A1

ZOL, GEL, GEL2 = 0x13, 0x14, 0x15
ZOL_AT, ZOL_HP, GEL_HP = 8, 0x40, 0x20     # (owner 2026-12-04: one level later, Lv9)
GEL_TIME, ZOL_REGEN = 240, 15
SPLIT_AT, SPLIT_BYTES = 0x8520, bytes.fromhex("a90099ac00")    # bank 4: the split's new Gel: state 0
SPAWN_MASK_AT, SPAWN_MASK_BYTES = 0xB1A1, bytes.fromhex("a91099ac00")   # bank 4: the spawn's new object: state $10
ZOL_UPDATE, GEL_UPDATE = 0x84CB, 0x8568
# (owner 2026-12-04, LoL's blue Dodongo) from level 9 (10 containers' worth; Boss Levels moves it): bone grey (owner
# 2026-12-05: the red bombs' family; palette 3, GREY's colors; was blue, palette 1),
# a red bomb (gambit.enemies' WBOMB; DOD_BOMBS out at a time: 2 lagged with 3 Dodongos and Link's sword) each time it turns; Link's bombs still stun it and it still eats
# them (two kill it), its own never stun it (the stun checks Link's bomb slot only); stunned, the sword can't hurt
# it, only the wand's stab (slot $12 at $30 and up: the rod) can. Hooks (bank 4, only Dodongos'): its state update
# ($98A9's JSR $98BD: DSTATE), its stunned hit check ($99A0: LDY #$0D / JMP $7D29, the sword's: DHIT), its draw's
# palette ($9A84, $9AF0: JSR $9AFB: DPAL).
DODONGOS, DOD_AT, DODF, DOD_BOMBS = (0x31, 0x32), 9, 0x01BD, 1
# (owner 2026-12-05) its Darkernut form, the seed's other pick (VARIANTS): DODF 2; the Darkernut's colors (palette 3);
# the red Wizzrobe's beam at Link each time it turns (gambit.enemies' HSHOT's, for the grey one's bomb); a bomb's blast
# doesn't stun it, Link's fire does (DSMK: slot $10 at $21/$22, the blast's own hit box); stunned, the sword's
# check (the game's own: no wand, no wand's shot). It still eats bombs as ever.
DSMK_AT, DSMK_BYTES = 0x99EB, bytes.fromhex("c920b00b")     # bank 4: the bomb check's CMP #$20 / BCS (no blast)
# (owner 2026-12-05) its plum form, the seed's third pick: the purple Gohma's colors (palette 3); each time it turns
# PD_TURN Gohma bats from random spots on the room's edge fly at Link, and each bomb Link sets down (the bomb count,
# $0658, down from PBOMB) PD_BOMB more (BAT_MAX out at most). Only Link's arrows stun it (one in slot $12 flying, $10, or
# its spark, $20-$2F, on it: the game's smoke stun, state 2, its own length; the arrow's hit spark, $20): a bomb's blast or fire
# doesn't (DSMK), nor can the sword hurt it stunned (DHIT); stunned, a bat's purple flame (a BAT in state 2) on it
# kills it as the game's own stab does after the smoke (the death, $50 / $51 $0A: the bomb drop). It still eats bombs:
# the third kills it (its first doesn't count: ZMARK, per slot, 1 once taken off). All in the armed play frame (PDFR).
PBOMB, PD_TURN, PD_BOMB, PD_CAP3 = 0x013F, 2, 3, 4   # (PD_CAP3: bats out at most with 3 Dodongos up: lag)
# (owner 2026-12-11) its rose form, the seed's fourth pick: from Lv9 (RDOD_AT; Boss Levels moves it), Rose A (palette
# 3). It never eats Link's bombs (RBOMB: the bomb check skipped while one sits unlit in slot $10); a bomb's blast stuns
# it, and so does either boomerang (its collision mask's boomerang bit off - BOOM_MASK_AT, the rose seeds'). Stunned (bank 9's DDOD, through the gate from its state update - DSTATE): a still fairy
# (BAT state DR_FAIRY, any weapon kills it) and a red bomb (DR_BOMB, untouchable) on random walkable squares, and it
# holds still DD_STUN frames - then both go and it wakes. The fairy hit first: Link stands frozen (bank 9's DDFR in
# the play frame takes his buttons - Start and Select kept) and the d-pad walks the Dodongo (the game's own walker,
# a turn on each square; over blocks and water too, owner 2026-12-11); its mouth on the red bomb: it eats it and dies, bloated, as the game's own second bomb
# kills it. Link hurt, or a fairy twin at its head: Link free, it wakes, the bomb gone. Stunned or ridden, every
# DD_LANE frames (the first at once) two fairy twins (ROSE_ST, 2 hearts) cross the room on two random rows none of
# the fairy, the bomb or it is on. Statues don't fire while one is up ($04E8-$04EB, their timers, held). Per slot
# (the bloat's own bytes, unused till it eats): DDP its phase (0, 1 stunned, 2 ridden), DDT the stun's time, DDW the
# twins' timer (the bloat's bomb count once it eats), DDPAD the d-pad (its turn timer's byte, the wander's).
RDOD_AT, DD_STUN, DD_LANE, DR_FAIRY, DR_BOMB, DD_BOOM = 8, 150, 150, 11, 12, 4
# (owner 2026-12-11, the red bomb: Link's touch sets it off - 4 hearts (DD_BOOM, its touch's damage), it's gone, and
# the stun ends with it)
DDP, DDT, DDW, DDPAD = 0x042C, 0x045E, 0x0437, 0x0478
DDFY = 0x041F                           # (owner 2026-12-11: the fairy's row, kept after it's gone - no twins on it;
                                        #  its walk's turn rate, set again each step once it's back to the game's)
FN_DDOD, FN_DDFR = 0x52, 0x53
DD_FLASH = 40                           # (owner 2026-12-11: ridden, its colors Rose A and Link's in turn, 40 frames each)
WALKER_MOVE, DOD_COLL, DOD_BOMB, DOD_DRAW = 0xEFD0, 0x995F, 0x99B9, 0x9A84
RBOMB_AT = 0x98AF                       # bank 4: UpdateDodongo's JSR Dodongo_CheckBombHit
BOOM_MASK_AT = 0x998A                   # bank 4: its collision check's LDA #$FF (the mask)
BOMB_TILE, PLAY_TILES, FIRST_SOLID = 0x34, 0x6530, 0x034A   # (the bomb's tile; the room's tiles, columns of $16)


FORMS = {"dodongo": ("grey", "dark", "plum", "rose"),      # (owner 2026-12-05) each boss's forms; the seed picks one (New Enemies on)
         "aquamentus": ("grey", "plum", "frost", "rose", "dark"),   # (owner 2026-12-09: rose, the fairy twins: ROSE below;
                                                                    #  owner 2026-12-11: dark, the beams: DAQ below)
         "digdogger": ("grey", "jade", "frost"),   # (owner 2026-12-06: frost, the ice family: FROST below)     # (the one that splits in 3, $38: grey DIGF/DFR above, jade JADE below)
         # (owner 2026-12-05) the two Gohmas, blue/red: two different of the purple (bats), Darkernut (beams), jade
         # (traps), either way round (the seed's one draw of the six)
         "gohma": ("purple/dark", "dark/purple", "purple/jade", "jade/purple", "dark/jade", "jade/dark",
                   "purple/rose", "rose/purple", "dark/rose", "rose/dark", "jade/rose", "rose/jade"),   # (PG below)
         "patra": ("dark", "jade", "rose"),   # (the first Patra's, $47; owner 2026-12-09: each its own draw;
         "patra2": ("dark", "jade", "rose"),  # (the second's, $48)        owner 2026-12-10: the Pink Devil, PR below)
         "gleeok": ("dark", "firebat", "frost"),   # (owner 2026-12-08: the frost Gleeok, FG below)
         "manhandla": ("plum", "grey", "rose", "frost"),   # (owner 2026-12-13: frost, FM below)
         "digdogger1": ("plum", "rose")}      # (owner 2026-12-10: the single Digdogger ($39): plum, or the Pink Devil)   # (owner 2026-12-07: the plum Manhandla or the bone grey one, GMAN below)   # (owner 2026-12-07: the dark Gleeok (gambit.enemies) or the firebat one, FB below)   # (owner 2026-12-06: the Darkernut Patra or the jade one, JPAT below)    # (grey: gambit.enemies' Bombamentus; plum: AQP below)
DEFAULT_FORMS = {b: f[0] for b, f in FORMS.items()}


def patra_jade(var) -> tuple:
    """(owner 2026-12-09) the jade Patras' types: each Patra ($47 "patra", $48 "patra2") its own form. Both forms in a
    seed: the code tells them apart by the center's type (slot 1: $0350, the room's first monster; never together)."""
    fv = {**DEFAULT_FORMS, **(var or {})}
    return tuple(t for t, k in zip(PATRA, ("patra", "patra2")) if fv[k] == "jade")


def patra_forms(var) -> dict:
    """Each Patra's type -> its form."""
    fv = {**DEFAULT_FORMS, **(var or {})}
    return {PATRA[0]: fv["patra"], PATRA[1]: fv["patra2"]}


def patra_of(var, form: str) -> tuple:
    """The Patras' types in the given form."""
    return tuple(t for t, f in patra_forms(var).items() if f == form)


def _pj(a, no: str, pj: tuple) -> None:
    """A mixed seed's test: on to `no` unless the room's Patra is the jade one (nothing when all its Patras are)."""
    if len(pj) == 1:
        a.abs(0xAD, 0x0350).b(0xC9, pj[0]).br(0xD0, no)


# (owner 2026-12-06) the frost family: the frost Aquamentus (from AQP_AT) and Digdogger (from JADE_AT): palette 3 ice
# (FROST_COLORS: theirs, their flames' and blasts'); every FROST_T frames (not on the clock) an ice flame (BAT state 2,
# the purple bats' flame: FROST_TOUCH hearts a touch) at a random spot of the room, FROST_MAX up at most; FROST_FUSE
# frames on it blasts as a red bomb does (gambit.enemies' BOOM: the clouds, the blast sound), in palette 3, FROST_BLAST
# hearts to Link within $18 and frozen FREEZE_T frames (STUN: his buttons cleared). Aquamentus' fireballs ($55) and
# the Digdoggers' touch ($38, the minis $18) FROST_HIT hearts. The damage table back as the game's when none is left.
# RAM: the frost fight's flag and timer (FRF, FRT: frost_flag) the plum Aquamentus' AQF / AQK (not in a frost
# Aquamentus' seed), else the grey Digdogger's DIGF / DFLUTE (a plum Aquamentus and a frost Digdogger).
FROST_COLORS = (0x11, 0x21, 0x30)       # (dark blue, ice blue, white)
ICE_LINK, LINK_REST = (0x21, 0x30, 0x11), (0x27, 0x17)   # (owner 2026-12-07) frozen Link: tunic, skin, the rest; his own
FROST_T, FROST_MAX, FROST_FUSE, FREEZE_T = 90, 3, 200, 90
FROST_TOUCH, FROST_BLAST, FROST_HIT = 1, 1, 4
FROST_X, FROST_Y = (0x20, 0xD0), (0x60, 0xC0)
# (owner 2026-12-07) the frost Aquamentus has 12 health; the frost bosses (the Aquamentus, the Digdogger and its minis)
# can't be hurt by the sword (its swing, its beams, the rod's swing: a clink), a swing that touches one or its body
# touching Link freezes him (FREEZE_T), and fire hurts them (the Aquamentus' arrows and bombs as the game's; the big
# Digdogger only fire - the recorder still splits it - its minis the game's but the sword). FRFR keeps their masks
# each frame (their own inits write them) and the swing's freeze (FF_SW: the sword's hit test as the game's, $7D29).
FROST_AQ_HP, SWORD_BIT, FIRE_BIT = 0xC0, 0x01, 0x20
# (owner 2026-12-09) the frost Aquamentus' rush: every RUSH_T frames (its timer $045E,X; its state $046B,X - 1 out,
# 2 back - both spare in its slot) it runs left RUSH_SPD a frame to RUSH_X and walks back to RUSH_HOME, a frame a
# pixel; its own pacing (bank 4 $97A2, AQ_MOVE_AT's call: its clamp at $88) not meanwhile; not Ganon's helper
AQ_MOVE_AT, AQ_MOVE_BYTES, AQ_MOVE = 0x978B, bytes.fromhex("20a297"), 0x97A2
RUSH_T, RUSH_SPD, RUSH_X, RUSH_HOME, RUSH_ROAR = 240, 2, 0x30, 0xB0, 0x10
PAL2 = 0x6B7E + 3 + 24 + 1              # WRAM: LevelInfo's sprite palette 2's colors (gambit.enemies' red bomb's)   # (where an ice flame may be: the room's floor; 24 px from Link at least)
# (owner 2026-12-09) the rose Aquamentus, the seed's fourth form: from Lv13 (ROSE_AT; Boss Levels moves it; in a
# shrine 5 levels sooner, gambit.scaling's BLVL), not with Ganon (his helper the game's), Rose A (ROSE_COLORS, palette
# 3: it and its fairies), 14 health; its fireballs the game's. Waves of the evil fairy twins (BAT state ROSE_ST: the
# fairy's two frames side by side, tiles $50 / $52, every dungeon's): ROSE_FIRST frames after it appears, then each
# wave the gap after the last one's gone (ROSE_GAPS by its health: over 10 two seconds, over 6 a second and a half,
# else one) 4 or 5 of them, each on a row of its own (ROSE_ROWS, a random walk round the 7) from a spawn puff (the
# game's cloud, $0405) at the left or right wall (ROSE_X), flying across ROSE_SPD a frame (the clock: still); a touch
# BAT_DMG hearts (2: $7AA7, the cave flame's own); weapons pass through them (BAT's attribute). RAM: ROF / ROT (the
# plum and frost Aquamentus' AQF / AQK: never in a rose seed; a frost Digdogger's flag is DIGF then).
ROSE_COLORS = (0x05, 0x25, 0x35)        # (Rose A: maroon, hot pink, pale pink)
ROSE_AT, ROSE_HP, ROSE_ST, ROSE_SPD, ROSE_FIRST = 12, 0xE0, 6, 3, 120
ROSE_GAPS = ((0xB0, 120), (0x70, 90), (0x00, 60))   # (its health at or over: the gap in frames)
ROSE_X, ROSE_ROWS = (0x20, 0xD0), (0x5D, 0x6D, 0x7D, 0x8D, 0x9D, 0xAD, 0xBD)
FAIRY_TILES = (0x50, 0x52)
FN_FYDR = 0x47                          # (bank 9: the fairy twins' draw - bank 4 full; the gate's last free FN)
# (owner 2026-12-10) the rose Manhandla, its third form: from Lv9 (ROSEM_AT; Boss Levels moves it; a shrine's sooner),
# Rose A (its draw's palette 3: MPAL, MANF 3), each head ROSEM_HP (5) health; its fireballs the game's. The rose
# Aquamentus' fairy twins (RWAVE, ROSE_SPD), each wave ROSEM_GAP frames after the last one's gone (the first that long
# after it appears: the rose Aquamentus' pace at full health): ROSEM_WAVES (4 or 3 heads 3 pairs, 2 or 1 heads 5); no
# fireballs (lag). RMFR the armed play frame (MANF); MPREV its timer (the plum's / grey's RAM).
ROSEM_AT, ROSEM_HP, ROSEM_GAP = 8, 0x50, 120
ROSEM_WAVES = (3, 5)
BOOM_BIT = 0x02                         # (an object's $04B2 weapon mask: the boomerang's bit)                    # (owner 2026-12-10, its fireballs gone: 3 heads or 4 up 3 pairs, 1 or 2 up 5)
ROF, ROT = 0x011E, 0x011F               # (AQF, AQK)
# (owner 2026-12-13) the frost Manhandla, its fourth form: from Lv10 (FM_AT; Boss Levels moves it; a shrine's sooner),
# ice colors (FROST_COLORS: its draw's palette 3, MPAL, MANF 3; its flames' too), each head FM_HP (10) health; its
# fireballs the game's, but one that hits Link freezes him too (FM_SHOT). The sword can't hurt it (a clink: its parts'
# masks each frame, its swing, its beam, the rod's swing) and a swing that touches a part freezes Link, as its body's
# touch does (the Fire Bracelet owned: the sword hurts, no swing's freeze); fire (the candles' flames, the Fire
# Bracelet's) deals double (gambit.relics' FIRE: FROST_MAN); the wand's beam, arrows and bombs as the game's. A head
# gone leaves the frost family's ice flame where it was (FROST_FUSE frames, then a blast: FROST_BLAST hearts, frozen
# within $18). Bank 9's FMFR (FN_FMFR: the armed play frame) and FTOUCH (FN_FGT, HARM's). RAM: MPREV its colors done,
# MBITE the heads whose flame is out (the plum's).
FM_AT, FM_HP, FM_DEAD, FM_SHOT, FN_FMFR = 9, 0xA0, 0x5D, 0x56, 0x5C


def frost_flag(var):
    """(owner 2026-12-06) the frost fight's flag's address (FRF), None without a frost form."""
    var = {**DEFAULT_FORMS, **(var or {})}
    if "frost" not in (var["aquamentus"], var["digdogger"]):
        return None
    return AQF if var["aquamentus"] not in ("plum", "rose", "dark") else 0x0172      # (DIGF: the Digdogger not the grey one then)


def gohma_forms(var) -> dict:
    """{type: form} for the seed's two Gohmas (blue $33, red $34)."""
    blue, red = {**DEFAULT_FORMS, **(var or {})}["gohma"].split("/")
    return {0x33: blue, 0x34: red}


def variants(seed) -> dict:
    """(owner 2026-12-05) the seed's boss forms, each boss its own draw (a new form or boss later changes no other's).
    Only the picked forms' code goes in (gambit.enemies2's blobs, bank8, apply): a seed's worst case is the largest
    form of each boss, not all of them."""
    import random
    return {b: random.Random(f"gambitomizer {seed} form {b}").choice(f) for b, f in FORMS.items()}
# (owner 2026-12-05, LoL's Bomb Digdogger as the owner made it) the Digdogger that splits in 3 ($38) from level 7 (8
# containers' worth; Boss Levels moves it): bone grey (Bombamentus' colors, sprite palette 3: its and its minis'),
# and while it or any of its minis ($18: 10 health, Link's bombs don't hurt them) is in the room, three red bombs
# (gambit.enemies' type $29: lit, then the blast, 4 to Link only) on the squares: Link's, two squares north or south
# of it, two east or west; on a statue's timer (the game's: 80, 96, 128 or 240 frames at random, $27, the room's own
# timer, idle in its fight) and each time the recorder is played (UsedFlute $051B set: its split as ever). How:
# its init (E2INIT) arms the play frame (FRAME: DFR, nothing a frame otherwise, gone with the last of them).
DIG, DMINI, DIG_AT, DIG_HP, DMINI_HP = 0x38, 0x18, 7, None, 0xA0
DIGF, DFLUTE, USED_FLUTE, DIG_MAX = 0x0172, 0x0173, 0x051B, 6
STATUE_TIMES = (0x50, 0x80, 0xF0, 0x60)  # (bank 4 $8639: the statues' reloads)
# (owner 2026-12-10, toned down) the grey Digdogger's bombs: none till it splits in 3; then one at a time - Link's
# square, then two random squares, round again - DIG_GAPS apart: (3 minis or more up: 2 s; 2 or 1: 1.5 s); the
# recorder no longer calls a volley (it splits it as ever). DFLUTE the turn then. (The note above: the old way.)
DIG_GAPS = ((3, 120), (0, 90))
# (owner 2026-12-05) its jade form, the seed's other pick (the trap family's colors): from Lv11 (JADE_AT; Boss Levels
# moves it), palette 3 jade (its, its minis' and its traps'; the traps' touch JADE_DMG hearts, the game's back when
# it's gone). Blade traps (the game's $49: its look, its touch, its block of
# weapons) come in pairs, JADE_GAP from Link above and below him, and slide in (JADE_SPD a frame) to where he stood
# as they came, gone there; a pair every JADE_T frames, more often the more of them are up (JADE_TIMES by how many:
# the big one, then each mini its own pair in the time). The recorder no longer splits the big one (its shrink undone
# the frame after); a trap on it does (UsedFlute set: the game's own shrink and split in 3). Its minis ($18) take no
# bomb's harm (traps never harm enemies). The traps are held charging at speed 0 (their own update: the touch and the draw,
# not the move; its turn at the room's middle undone each frame) and moved here, $0444 their stop, $0437 their way ($01
# down, $81 up, $02 right, $82 left; 0: not one of these); $0492 0 (its init done: the game's trap init would place a formation and
# take those), its attribute ($04BF) the type's (the init's: its draw, both halves). ($7AA7 from bank 8 isn't safe: its banks.)
# DIGF (the grey's flag; the forms are one a seed) JDF: 1 on, 2 the split under way; DFLUTE its timer. All bank 8.
JADE_AT, JADE_GAP, JADE_SPD, JADE_T, TRAP, JADE_DMG, TRAP_MAX = 10, 48, 2, 90, 0x49, 1, 4   # (TRAP_MAX: 6 lagged)   # (JADE_DMG: its traps' touch, 1 heart - owner 2026-12-11, was 2)
JADE_COLORS = (0x09, 0x1A, 0x3A)        # (owner 2026-12-05: dark green, green, pale green)
JADE_TIMES = (120, 90, 75, 60)          # (1, 2, 3, 4 up; owner 2026-12-07: was 90, 45, 30, 22 - too fast)
# (owner 2026-12-07) each trap first a jade puff (the game's spawn cloud from its first drawn step, $0405 $41: no
# touch, not moved) TRAP_PUFF frames that step (the game's 6 each of the two after: about 36 in all); the cloud's palette (fixed bank $FA2F: LDA #1)
# 3 for a trap (PUFF_PAL, a jade seed's)
TRAP_PUFF, PUFF_AT, PUFF_BYTES = 24, 0xFA2F, bytes.fromhex("a901208879")
JDF, JT = DIGF, DFLUTE
# (owner 2026-12-05) the Gohmas from Lv10 (GOH_AT; Boss Levels moves it): the blue ($33) purple, 10 health, 25 XP;
# each fireball it shoots sends BAT_N purple Keese (type BAT, unused in the game: no weapon touches them), one
# BAT_GAP frames after another, each from a random spot on the room's edge straight at where Link is then (1.5 px a
# frame); one reaching Link becomes a purple candle flame (BAT state 2) there, FLAME_T frames, 2 hearts a touch (the
# cave flame's own touch, $7AA7: Link's flashing between hits); BAT_MAX out at most. The red ($34) in the
# Darkernut's colors, 8 health, 20 XP: the red Wizzrobe's beam (4) at Link instead of a fireball (gambit.enemies'
# HSHOT's), and north or south a quicker walk (GOH_VSPD a frame for the game's $80).
# Hooks (bank 4, only Gohmas'): its shot ($A3BA: GSHOT), its walk's step ($A331: GSPD), its palette ($A419: GPAL);
# type BAT's update (UpdateObject's table); its frames the Keese's (WRAM $7594 + BAT + 1). Bank 8: the init
# (E2INIT), a bat's start (FN_BAT: BSPAWN, once a bat).
GOHMAS, GOH_AT, GOHF, BAT, FN_BAT = (0x33, 0x34), 9, 0x0176, 0x19, 0x29   # (0.194-0.200 $24: relic slot 0's draw!)
FN_GHP, FN_GX = 0x35, 0x36              # (owner 2026-12-07: the Gleeok's heads' health; the red ring broken)
FN_DOD, FN_DEATH = 0x2A, 0x2B           # (bank 4 room, owner 2026-12-05: a Dodongo's turn, a death, in bank 8)
GOH_HP, GOH_XP = {0x33: 0xA0, 0x34: 0x80}, {0x33: 25, 0x34: 20}   # (the game's way round: purple blue, dark red)
GFORM_HP = {"purple": 0xA0, "dark": 0x80, "jade": 0xA0, "rose": 0xA0}             # (owner 2026-12-05: by form, either Gohma)
GFORM_XP = {"purple": 25, "dark": 20, "jade": 30, "rose": 35}
# (owner 2026-12-05) the jade Gohma, from Lv12 (JGOH_AT; Boss Levels moves it), jade, 10 health: in place of each
# fireball two trap pairs at once (one above and below Link, one left and right: the jade Digdogger's traps, jade, 2
# hearts, sliding in to where he stood); each arrow in its eye (its health down) JG_BURST pairs more, one each JG_GAP
# frames, up-down and left-right by turns. Bank 8: its init (GJF, GPREV its health, the traps jade), its frame (GFR:
# the traps moved, the burst); FN_BAT from its shot (GTR). RAM: the plum Aquamentus' AQN/AQT/AQI and D1KILL, never in
# its room (GJF its flag, GPREV its health last frame, GBN the burst's pairs left, GBT their timer).
JGOH_AT, JG_BURST, JG_GAP = 11, 4, 24     # (owner 2026-12-07: was 10 pairs 12 apart)
GJF, GPREV, GBN, GBT = 0x013E, 0x017C, 0x013C, 0x013D
PURPLE_COLORS = (0x04, 0x14, 0x30)      # (Legend of Link's Hydra Gohma's: dark purple, purple, white)
BAT_N, BAT_GAP, BAT_MAX, FLAME_T, BAT_SPEED, BAT_DMG, GOH_VSPD = 3, 16, 6, 90, 0x180, 2, 0xE0
GSHOT_AT, GSHOT_BYTES = 0xA3BA, bytes.fromhex("a95620af82")
GSPD_AT, GSPD_BYTES = 0xA331, bytes.fromhex("bd1f04186980")
GPAL_AT, GPAL_BYTES = 0xA419, bytes.fromhex("bd4f0338e9324c8879")
# (owner 2026-12-05) the plum Digdogger: the single one ($39 at its init; $38 after, $0507 1) from Lv10 (DIG1_AT;
# Boss Levels moves it), the purple Gohma's colors. The recorder: its shrink as ever; then, as its one mini comes
# out, the room goes dark (the level's fade, LevelInfo +$7C, its last step) and 6 Keese appear at random squares of
# the room (owner 2026-12-12; not right by Link; were: burst from it) - real ones
# (Link's weapons kill them; plum: palette 3), their bite 2 hearts and a purple flame there (the bite's Keese
# becomes the Gohma bats' flame). The mini meanwhile waits (D1SLOT: a BAT in state 3, nothing a frame). The last
# Keese dead, the lights come back and the mini appears with 12 health; until it dies, every D1_SHOT frames one
# Gohma bat flies from it straight at Link (BAT_MAX out at most). In the dark the statues don't fire (gambit.relics'
# JAM; with relics off their fireballs are taken away: 6 Keese and 4 fireballs lag, as in the game's own such room).
# D1F the phase: 1 the big one, 2 the dark, 3 the
# mini. All in bank 8's armed play frame (D1FR) and E2INIT ($39); the bat's update keeps state 3 still.
DIG1, DIG1_AT, D1MINI_HP, D1_KEESE, D1_SHOT, D1_DARK = 0x39, 9, 0xC0, 6, 64, 11   # (11: the dark rooms' step)
# (owner 2026-12-10) the Pink Devil Digdogger (rose): the single one, its colors rose. The recorder: its shrink as
# ever; its mini, untouchable (ATTR $20) for RD_IMM frames while six fairies puff into a ring round it (BAT state
# RD_ORB, single fairies: bank 9's FYDR), then 10 health. Every RD_SHOT frames (not on the clock) one leaves the ring
# straight at Link (state RD_FLY, BAT_SPEED; 2 hearts, the twins' touch); RD_WAIT frames after the last is gone a
# new ring. D1F RD_PH (1: the big one, its mini not out yet), D1SLOT the mini, D1CNT its untouchable frames, D1SAVE
# the wait, D1ROOM the next shot, D1KILL the ring's turn. Bank 9's RDFR, the armed play frame.
RD_ORB, RD_FLY, RD_PH, RD_IMM, RD_SHOT, RD_WAIT, RD_N, RD_R, RD_HP = 7, 8, 4, 30, 90, 120, 6, 20, 0xA0
FN_RDFR = 0x4A
# (owner 2026-12-10) the Pink Devil Patra (rose; either Patra, from PR_AT): rose, its eyes PR_EYE_HP health each; its
# 2nd, 4th and 6th eye gone: 1, 2, 3 fairy twins across the room (the rose Aquamentus' waves), PR_GAP1 frames apart.
# All 8 gone: the dark, the Patra a fairy twin (its frame's tile the fairy's: TILES + PAT_FRAME) untouchable (its mask
# $FF); three waves of 5 (PR_GAP2 apart), then six single fairies (BAT state PR_ORB: weapons hurt them, PR_ORB_HP)
# round it as its eyes; a wave each PR_GAP2 frames - 1, 3 with 3 or fewer of them left; none left: 5 a wave and the
# Patra PR_HP health, the sword hurts it. It gone: the lights back, its tile the game's. PATF 3, PTIME the phase (0
# its first frame, 1 the eyes, 2 the dark's waves, 3 the ring, 4 the end); D1SAVE the waves due, D1ROOM their timer,
# D1CNT the eyes counted gone, D1SLOT 1 (the ring's center), D1KILL the ring's turn (no Digdogger in its room: D1F 0).
# Bank 9's PRFR (FN_PRFR), the armed play frame.
PR_ORB, PR_AT, PR_EYE_HP, PR_ORB_HP, PR_HP, PR_GAP1, PR_GAP2, PR_N, PR_R = 9, 13, 0x60, 0xC0, 0xA0, 120, 90, 6, 36
FN_PRFR = 0x4B
TILES = 0x7613                          # WRAM: each sprite frame's tile (ObjAnimFrameHeap; PALT its attributes)
# (owner 2026-12-10) the Pink Devil Gohma (rose; either Gohma, from JGOH_AT): rose, a single fairy (BAT state PG_FAIRY,
# PG_FHP health, weapons hurt them, no drops) hovering in each corner of the room (PG_CORNERS) and one in each of its
# four legs' places (its legs' draw: bank 9's PGLEG, from GPAL). Meanwhile it stands still, its eye shut, no shots. A
# corner one gone: its leg back, a wave of 5 fairy twins (PG_GAP apart if more are due). All four gone: its eye open
# for good, PG_HP health (arrows in the eye, as ever), twice its speed, its fireballs at Link; at PG_LOW health or
# under, every PG_BURST frames three twins, one on each of the room's bottom 3 rows. PTIME $80 its first frame (the
# corners made), $81 the corners, $82 the fight (bit 7: GSPD, GSHOT, GPAL and the frame see it); D1CNT the corners up
# (bits: PG_BITS), D1SAVE the waves due, D1ROOM their timer, D1KILL the bursts' (no Patra or Digdogger in its room).
PG_FAIRY, PG_FHP, PG_HP, PG_LOW, PG_GAP, PG_BURST = 10, 0x20, 0xA0, 0x40, 60, 120
PG_CORNERS = ((0x20, 0x60), (0x20, 0xBC), (0xD0, 0x60), (0xD0, 0xBC))   # (top left, bottom left, top right, bottom right)
PG_BITS = (0x01, 0x02, 0x08, 0x04)      # (each leg's corner: left outer, left inner, right inner, right outer)
FN_PGFR, FN_PGLEG = 0x4C, 0x4D
D1_IMMUNE = 75                          # (owner 2026-12-05) the Keese's first frames: no weapon touches them (ATTR $20)
D1F, D1SAVE, D1SLOT, D1CNT, D1ROOM, D1KILL = 0x0177, 0x0178, 0x0179, 0x017A, 0x017B, 0x017C
KILLS = 0x034F                          # (ObjType[0]: the room's kills; the room's memory keeps them as Link leaves)
ROOM_E = 0x6A7E                         # WRAM: the level's rooms' E bytes (bit 7: dark)
ROOM_C, ROOM_D = 0x697E, 0x69FE         # WRAM: their C bytes (bits 0-5: the monster, $3E Ganon), D's
FADE = 0x6B7E + 0x7C                    # WRAM LevelInfo's fade: 4 steps (full -> dark) of palettes 2, 3 (PPU $3F08)
KEESE_DIRS = 0xB24E                     # (bank 4: the Keese's init's directions; read at build time)
# (owner 2026-12-05) the plum Manhandla from Lv11 (MAN_AT; Boss Levels moves it): the purple Gohma's colors (its
# draw's palette 3: MPAL), each head 6 health; a head's fireball a purple bat at Link instead (MSHOT -> bank 8);
# a head dying lets out 2 Keese there (MDIE -> bank 8: plum, a bite 2 hearts and a flame, as the plum Digdogger's;
# immune their first D1_IMMUNE frames, MIMM: the newest's time, a new head's Keese restart it for all).
# The Keese's kills don't count in the room's memory (MFR, the armed play frame: the Keese gone that no bite took
# off the kills again). MANF 3 the fight on (0 not); MPREV the Keese last seen, MBITE the bites since.
MANH, MAN_AT, MAN_HP, MAN_KEESE = 0x3C, 10, 0x60, 2
MANF, MPREV, MBITE = 0x017D, 0x017E, 0x017F
# (owner 2026-12-07) the bone grey Manhandla (the seed's other Manhandla) from Lv11 (MAN_AT): Bombamentus' colors, each
# head 6 health; its heads shoot nothing; each volley (STATUE_TIMES, its own timer MPREV) a red bomb for each head
# still on, GM_GAP frames apart: the first on Link's square, the rest on random ones; bombs don't hurt it (its parts'
# masks, each frame), the wand's beam twice (owner 2026-12-13: gambit.relics' WDBL, every weapon's hit). MBITE the
# volley's bombs left, MIMM their gap (the plum's RAM: one Manhandla form a seed). GMFR: the armed play frame.
GM_GAP, GM_FIRST, BOMB_BIT, WAND_BIT, WBEAM_AT, WBEAM_BYTES = 16, 60, 0x08, 0x10, 0x7CCA, bytes.fromhex("9820867d")
# (owner 2026-12-10, a freeze: Level 9's guard) WRAM $6C90-$7EFF is the game's copy of bank 1 $A500-$B76F, so the
# hook's JSR (WRAM, run with whichever bank is in: 4 for the monsters, 1 for the people - the guard) goes to a
# trampoline there, bank 1 $B760 (WRAM $7EF0): Manhandla (bank 4's) to WBEAM, the rest the game's $7D86
WRAM_COPY, WRAM_DELTA = (0xA500, 0xB770), 0x3870
WBEAM_TRAMP = {}


WDBL_N = 15                             # (owner 2026-12-13) WDBL's trampoline: its bytes


def firebat_targets(var) -> list:
    """(owner 2026-12-13) The seed's firebat (plum / purple) bosses but the Dodongo, as (types, the flag that's on in
    its fight): gambit.relics' WDBL doubles the Frozen Wand Tip's shot and the wand's stab on them."""
    v = {**DEFAULT_FORMS, **(var or {})}
    out = []
    if v["aquamentus"] == "plum":
        out.append(((AQUA,), AQF))
    if v["manhandla"] == "plum":
        out.append(((MANH,), MANF))
    if v["digdogger1"] == "plum":
        out.append(((0x38, DIG1, 0x18), D1F))
    if v["gleeok"] == "firebat":
        out.append(((0x42, 0x43, 0x44, 0x45, 0x46), FBF))
    g = v["gohma"].split("/")
    purple = tuple(t for t, f in zip(GOHMAS, g) if f == "purple")
    if purple:
        out.append((purple, GOHF))
    return out


def reserve_wbeam(rom: bytearray, var=None, relics: bool = False) -> None:
    """Before anything else takes bank 1's room (right after space.reset): the WDBL trampoline's WDBL_N bytes (owner
    2026-12-13: every weapon's hit, WRAM $7C16: gambit.relics' WDBL - the bone grey Manhandla's wand beam twice, the
    Frozen Wand Tip on the firebat bosses; the bone grey's or, with relics on, a firebat boss's seeds; var None: New
    Enemies off, none). gambit.overworld.second_quest_option's new ROM: keep_wbeam."""
    WBEAM_TRAMP.pop("at", None)
    if var is None or not ({**DEFAULT_FORMS, **var}["manhandla"] == "grey" or (relics and firebat_targets(var))):
        return
    from . import space
    at = space.alloc(rom, "bank1", b"\xFF" * WDBL_N)
    assert at + WDBL_N <= WRAM_COPY[1], "the wand trampoline isn't in the WRAM copy"
    WBEAM_TRAMP["at"] = at                 # (the build's: its ROM may be a new object by apply)


def keep_wbeam(rom: bytearray) -> None:
    """A new ROM object (space.reset): the trampoline's room taken again, first, if this build has one."""
    if "at" in WBEAM_TRAMP:
        from . import space
        assert space.alloc(rom, "bank1", b"\xFF" * WDBL_N) == WBEAM_TRAMP["at"]
MIMM = D1SAVE                           # (never in the plum Digdogger's room) the newest Keese's immune frames left
MSHOT_AT, MSHOT_BYTES = 0xA217, bytes.fromhex("a95620af82")    # bank 4: a head's fireball
MDIE_AT, MDIE_BYTES = 0xA279, bytes.fromhex("ee830360")        # bank 4: a head gone (INC its speed-up / RTS)
MPAL_AT, MPAL_BYTES = 0xA2F6, bytes.fromhex("298009012088 79".replace(" ", ""))   # its draw: AND #$80 / ORA #1
# (owner 2026-12-05) the Darkernut Patra (both: $47, $48) from Lv13 (PAT_AT; Boss Levels moves it): the Darkernut's
# colors on its center (frame PAT_FRAME's palette: 3) and its eyes (their draw's palette: OPAL, 2 | PATF); every
# PAT_T frames (not on the clock) its center fires the red Wizzrobe's beam - one for each two of its 8 eyes gone: the
# first at Link (the way he's nearer to lined up), then the opposite way, then across (PAT_DIRS). The game's own
# MakeBeam ($B180, bank 4) done again in bank 8 (PFIRE); the timer in its center's update (PTICK: the armed play
# frame's own cost lagged its 8-eye phase, already at the game's limit).
PATRA, ORBIT, PAT_AT, PAT_T, PAT_FRAME = (0x47, 0x48), (0x25, 0x26), 12, 120, 200
PATF, PTIME = 0x011C, 0x011D
# (owner 2026-12-06) the jade Patra (the seed's other Patra form): JP_TICKS the bursts while it's away (1 a pair up and
# down, 2 left and right, 0 none: three pairs, a rest, four times), back at JP_BACK with JP_HP (15) health
JP_TICKS = tuple((1 if t % 2 else 2) if (t - 1) % 6 < 3 else 0 for t in range(1, 25))
JP_BACK, JP_HP = 25, 0xF0
OPAL_AT, OPAL_BYTES = 0xAC71, bytes.fromhex("208679")     # bank 4: an eye's draw (JSR $7986: palette 2)
PTICK_AT, PAT_UPD = 0xAB66, 0xABAE                         # bank 4: its center's update's JSR $ABAE
PAT_DIRS = (1, 2, 4, 8, 2, 1, 4, 8, 4, 8, 1, 2, 8, 4, 1, 2)   # (first R, L, D, U: then the opposite, then across)
CAVE_FLAME, FLAME_FRAME, KEESE_FRAME = 0x40, 8, 130   # (the cave flame's frame, the Keese's first)
DSTATE_AT, DSTATE = 0x98A9, 0x98BD
DHIT_AT, DHIT_BYTES = 0x99A0, bytes.fromhex("a00d4c297d")
DPAL_AT, LEVEL_PAL = (0x9A84, 0x9AF0), 0x9AFB
SWORD_HIT, ROD_HIT, ROD_SLOT = 0x7D29, 0x7D5F, 0x12
ATTR = 0xFAEF                           # bank 7: each type's attribute ($04BF)
# (owner 2026-12-05) the plum Aquamentus, the seed's other form (gambit.enemies' Bombamentus the grey), from Lv10
# (AQP_AT; Boss Levels moves it): the purple Gohma's colors, 12 health; each volley (its timer, the game's) 3 purple
# Gohma bats from its mouth at Link, fanned as its fireballs (+-AQ_FAN on y; BAT_MAX out at most). At half health
# (its health at or under AQP_HP / 2) it vanishes (its slot a still BAT, state 3, as the plum Digdogger's mini) and the
# room goes dark: AQ_KEESE real purple Keese one at a time (AQ_GAP frames apart, the first AQ_FIRST in) at random
# spots 48 px or more from Link (immune their first AQ_YOUNG frames), a bite 2 hearts and a flame, as the plum
# Digdogger's; each one killed speeds the rest up a quarter of their speed (KFLY: AQK, AQ_CAP kills at most: twice);
# their kills don't count in the room's memory. All dead: the lights back, it appears again with the health it had,
# and from then every AQ_EDGE frames one Gohma bat from a random spot on the room's edge flies at Link (the Gohma's
# own way). Link gone from the room in the dark: the lights back, off (the room's memory: it alive, full health).
# Not with Ganon (his helper: the game's). Hooks (bank 4, the plum seeds' only): its volley ($97F9's JSR $982F, the
# first of three: ASHOT -> bank 8's AQV), the Keese's speed-up count (KFLY's LDA $034F: KC). Bank 8: its init (AQP),
# the armed play frame (AFR).
AQF, AQK, AQN, AQT, AQI = 0x011E, 0x011F, 0x013C, 0x013D, 0x013E
AQUA, AQP_AT, AQP_HP, AQ_KEESE, AQ_CAP = 0x3D, 9, 0xC0, 6, 4
AQ_GAP, AQ_FIRST, AQ_YOUNG, AQ_EDGE, AQ_FAN, AQ_NEAR = 60, 30, 20, 120, 0x80, 0x30
ASHOT_AT, ASHOT_BYTES = 0x97F9, bytes.fromhex("202f98")   # bank 4: Aquamentus' volley's first shot
# (owner 2026-12-11) the dark Aquamentus, the seed's fifth form: from Lv12 (DAQ_AT; Boss Levels moves it), the
# Darkernut's colors (palette 3), 10 health; each volley one red Wizzrobe beam straight at Link (gambit.enemies'
# HS_B, the Beam Gleeok's) instead of its three fireballs. At half health it vanishes (its slot a still BAT, as the
# plum's) and the room goes dark: DAQ_ROUNDS rounds of DAQ_N flames (BAT state 2, palette 3: the Darkernut's), one
# each DAQ_STAG frames at a random square (DAQ_XS / DAQ_YS; not within DAQ_NEAR of Link on both axes), each burning
# FLAME_T frames (1.5 s), then gone in two beams, two different ways of the four, from where it burned; the next
# round DAQ_GAP frames after the last flame's gone. A flame's touch and a beam DAQ_DMG hearts (the flame: BAT's
# damage, back to BAT_DMG when the fight's off). All rounds done: the lights back, it again with the health it had,
# and from then DAQ_KEEP flames up (a new one DAQ_STAG frames after one's gone) until it's dead. Link gone from the
# room in the dark: the lights back, off (as the plum's). RAM: the plum's (AQF the phase, AQN the rounds, AQT the
# timer; never both in a seed) and D1CNT the round's flames still to make (not AQI: the jade Gohma's GJF). Bank 8: DAQ (its init), DAFR (the frame).
DAQ_AT, DAQ_HP, DAQ_DMG = 11, 0xA0, 4
DAQ_ROUNDS, DAQ_N, DAQ_KEEP, DAQ_STAG, DAQ_GAP, DAQ_FIRST, DAQ_NEAR = 4, 3, 2, 12, 30, 30, 0x20
DAQ_XS = (0x20, 0x30, 0x40, 0x50, 0x60, 0x70, 0x80, 0x90, 0xA0, 0xB0, 0xC0, 0xD0, 0x40, 0x60, 0x90, 0xB0)
DAQ_YS = (0x5D, 0x6D, 0x7D, 0x8D, 0x9D, 0xAD, 0xBD, 0x8D)
DAQ_DIRS = (0x01, 0x02, 0x04, 0x08)
# (owner 2026-12-11, stats) the gold Aquamentus, the seed's sixth form: from Lv14 (GAQ_AT; Boss Levels moves it; not
# Ganon's helper), 15 health, gold (GOLD_COLORS, palette 3: its own and its flames'). Its fireballs the game's. A red
# and a blue bubble ($2D, $2C: the game's walk) about the room from its start; touched, Link is immune for the room - the
# red to the flames and their bursts, the blue to the red bombs' blasts (each object harmless to him: its stun timer
# held, the game's Link check skipping it) - and his colors red (RED_LINK) or ice (gambit.enemies2's ICE_LINK) by the
# last touched; the sword never blocked by them (SwordBlocked $052E kept 0). Volleys every GV_GAP frames of 1, 2, 4,
# 1, 2, 4 ... (GV_SIZES), each one kind - red bombs (type $29, lit GV_FUSE frames, the blast's 4 to Link within $18)
# or flames (BAT state 2 in gold, GF_BURN frames, then a burst: a red bomb's blast where it burned, its touch 4) - the
# kind random each stretch; on random walkable squares not within GV_NEAR of Link. At 12, 8 and 4 health (GAQ_THR) it
# vanishes (a still BAT in its slot, the kills pinned, as the dark's) for GV_BIG_N volleys of GV_BIG, then, all gone,
# back with the health it had, the volleys from 1 again of a new random kind; back after 8, it charges as the frost
# one does (bank 4's AQMV; AQK on). Link gone: off. RAM: AQF the phase (1 up, 2 gone), AQK the charge, AQN the
# thresholds passed, AQT the timer, D1CNT the volley's place (gone: volleys left), D1SAVE / D1SLOT / D1KILL / D1ROOM
# as the dark's; its slot's ZMARK byte the flags (GQ_FIRE the kind, GQ_RED / GQ_BLUE the immunities, GQ_SHOW_* the
# colors shown). Bank 9: GAQ (its init), GAFR (the frame).
GAQ_AT, GAQ_HP, GAQ_THR, GOLD_COLORS, RED_LINK = 13, 0xF0, (0xC0, 0x80, 0x40), (0x07, 0x27, 0x38), (0x16, 0x36, 0x06)
GV_GAP, GV_FUSE, GF_BURN, GV_SIZES, GV_BIG, GV_BIG_N, GV_FIRST, GV_NEAR, GQ_DMG = 120, 90, 90, (1, 2, 4), 6, 5, 60, 0x20, 4
GQ_FIRE, GQ_RED, GQ_BLUE, GQ_SHOW_RED, GQ_SHOW_ICE = 0x01, 0x02, 0x04, 0x40, 0x80
GF_PAL, GF_COLORS = 0x01, (0x11, 0x21, 0x30)   # (owner 2026-12-11: its flames blue - sprite palette 1, these colors)
BUBBLE_BLUE, BUBBLE_RED, SWORD_BLOCKED, FN_GAQ, FN_GAFR = 0x2C, 0x2D, 0x052E, 0x55, 0x56
# (owner 2026-12-11) rare: 1 seed in 100 with shrines on (RARE_ODDS, its own draw - rare()), only in its shrine's rare
# room (gambit.rare; the shrine's boss group A's: gambit.shrines), active at any level; the seed's other Aquamentus its
# own form (FORMS), so the gold one keeps off their bytes: GQF its phase (ZMARK's Link entry - per slot, never slot 0),
# GQK its charge (KMARK's), the rest as above (the boss rooms one at a time). var["gold"] (SHRINE, the room) in a rare seed.
GQF, GQK, RARE_ODDS = 0x0140, 0x0130, 100


def rare(seed, shrines) -> bool:
    """(owner 2026-12-11) the rare gold Aquamentus' seed: 1 in RARE_ODDS with shrines on."""
    import random
    return bool(shrines) and random.Random(f"gambitomizer {seed} rare gold").randrange(RARE_ODDS) == 0


# (owner 2026-12-07) the firebat Gleeok, the seed's other Gleeok (gambit.enemies' dark one the first), from Lv13 or
# once Link has the magical sword (FB_AT; Boss Levels moves it; Ganon's helper always): the purple Gohma's colors (not
# with Ganon: his); its heads
# spit purple Gohma bats (BAT state 1: a flame at Link, 2 hearts each) instead of fireballs, the flying heads too.
# The first head 12 health, each after 10. A head cut (not the last; FB_PHASES at most): the dark - the Gleeok and its
# flying heads hidden (still BATs, state 3), the cut head's ghost (BAT state 5: the flying head's frame, every weapon
# clinks) at a random spot and FB_BATS purple bats (BAT state 4: weapons kill them) from the room's edge straight at
# it once its wait is over (FB_WAIT + 16 frames each, one after another); a bat at Link or at the ghost a flame (state 2); a flame at the ghost burns out there. FB_REACH of
# them burnt out: the bats and flames gone, the lights back, the Gleeok again, the head back at its full health. All
# gone first: the lights back, the Gleeok again, the head off as ever (its flying head where the ghost was), the next
# head 10. The Stone of Gleeok: no ghost, the dark's bats rush Link, no flying head after. The kills in the dark don't count (FBK). Hooks (bank 4, the firebat seeds'
# only): a neck's head's shot ($A52A) and the flying head's (gambit.enemies' HSHOT -> FN_FBS), BAT states 4-5
# (-> FN_FBU). A neck's death goes on as the game's (FBF 3: the dark next frame); the head kept, its neck's bit in
# DEAD_NECKS off again and its flying head gone. Bank 8: GHP8; bank 9: FBFR, FBU, FBS.
# RAM: MPOS's (a red Moblin never in a Gleeok's room; FBR the room, checked).
FB_AT, FB_HP1, FB_HP2, FB_PHASES, FB_BATS, FB_REACH = 12, 0xC0, 0xA0, 3, 6, 3
FB_NEAR, FB_BHP, FN_FBS, FN_FBU, FN_FBFR, FB_WAIT = 0x0C, 0x10, 0x38, 0x39, 0x3A, 40   # (FB_WAIT: a dark's bats' first wait, each 16 more)
FBF, FBN, FBH, FBS, FBI, FBX, FBY, FBP, FBK, FBQ, FBR = range(0x0155, 0x0160)   # (MPOS's 11; FBS the dark's bats to make)
FBSH_AT, FBSH_BYTES, A784, NECK_IX, DEAD_NECKS, NECK_BIT = 0xA52A, bytes.fromhex("a95620af82"), 0xA784, 0x04D7, 0x0511, 0xE6BE
GLEE_HEAD = 0x46
# (owner 2026-12-08) the frost Gleeok, the seed's third Gleeok: from Lv13 or once Link has the magical sword (FB_AT, as
# the firebat's; Ganon's helper always), ice colors (FROST_COLORS: it and its flying heads), the first head 12 health,
# each after 8 (FG_HP1, FG_HP2). A neck's head's shot ($A52A: gambit.enemies' HSHOT, FN_FGS) is an ice flame (the
# frost family's: BAT state 2, FROST_FUSE frames, then a red bomb's blast, frozen within $18) 16 px in front of it,
# FG_MAX up at most; a head cut drops one on a random square next to Link (any count). A head on its neck is hurt by
# fire only (slot 5's mask, the necks' head; the Fire Bracelet: the sword too); touching the Gleeok (slots 1-6) or a
# sword or wand swing at a head on its neck (no Fire Bracelet) freezes Link FREEZE_T frames; its body's touch
# FROST_HIT hearts (its types' damage; a head on its neck is slot 5, type 0: the game's). The flying heads are the game's (their fireballs, their
# touch). All bank 9 (bank 8 full): FGHP (FN_GHP: the heads' health and the fight's start; GHP8 not in its seeds),
# FGFR (the armed play frame: the mask, the fuses, the swing's freeze; the Gleeok gone, off), FGS (the head's shot),
# FGT (Link touched: bank 8's HARM). RAM: GLF the firebat's FBF (no firebat in its seed; a red Moblin's MPOS +1 may
# leave garbage there: each routine checks slot 1's type).
FG_HP1, FG_HP2, FG_MAX, FG_AHEAD = 0xC0, 0x80, 3, 0x10
GLF = FBF
FN_ICE, FN_THAW, FN_FGFR, FN_FGS, FN_FGT = 0x3C, 0x3D, 0x3E, 0x3F, 0x12
NECK_X, NECK_Y = 0xA4C6, 0xA4CE          # bank 4: the necks' x and y tables' pointers (lo 4, hi 4; the head 4th)


def _wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def lvl_code(a, boss: bool = True) -> None:
    """LVL (bank 8): A = the level enemies see (0-15); X, Y kept. boss: BLVL too (gambit.scaling: a shrine's)."""
    SC.lvl_code(a, LVT, SWORD, RING, HEARTS, boss)   # (Normal or Progression: gambit.scaling)


def _frames(rom, t):
    f = _wram(rom, FRAMES + t + 1)
    return f, _wram(rom, FRAMES + t + 2) - f


def _pals(a, tag, first, n, pal, keep=True):
    """Frames first..first+n-1 to palette pal (keep: the flip bits kept); Y used."""
    a.b(0xA0, n - 1)
    a.label(tag).abs(0xB9, PALT + first).b(0x29, 0xFC if keep else 0x00, 0x09, pal).abs(0x99, PALT + first)
    a.b(0x88).br(0x10, tag)


def bank8(org: int, rom, src: bytes, lanmola: bool, helper: int = 0x3D, var=None, groups: bool = False,
          standin: str = "darkernut") -> Asm:
    var = {**DEFAULT_FORMS, **(var or {})}
    plum = var["aquamentus"] == "plum"
    adark = var["aquamentus"] == "dark"    # (owner 2026-12-11: the dark Aquamentus, DAQ above)
    rose = var["aquamentus"] == "rose"     # (owner 2026-12-09: the rose Aquamentus, ROSE above)
    mrose = var["manhandla"] == "rose"     # (owner 2026-12-10: the rose Manhandla, ROSEM above)
    mfrost = var["manhandla"] == "frost"   # (owner 2026-12-13: the frost Manhandla, FM above: bank 9's)
    drose = var["digdogger1"] == "rose"    # (owner 2026-12-10: the Pink Devil Digdogger, RD above)
    dplum = var["dodongo"] == "plum"
    jade = var["digdogger"] == "jade"
    dgrey = var["digdogger"] == "grey"
    fr_aq, fr_dg = var["aquamentus"] == "frost", var["digdogger"] == "frost"
    pj = patra_jade(var)
    pjade = bool(pj)
    pr = patra_of(var, "rose")
    prose = bool(pr)                    # (owner 2026-12-10: the Pink Devil Patra, PR above)
    grose = "rose" in gohma_forms(var).values()   # (owner 2026-12-10: the Pink Devil Gohma, PG above)
    FRF = frost_flag(var)
    fg = var["gleeok"] == "frost"       # (owner 2026-12-08: the frost Gleeok, bank 9's FG9)
    frosty = True                       # (Link frozen: his ice colors, bank 9's ICE / THAW; owner 2026-12-09: the
                                        #  blue Peahats freeze him in every seed)
    from . import relics as RL
    gform = gohma_forms(var)
    gt = {f: t for t, f in gform.items()}   # (form -> its Gohma's type)
    gjade = "jade" in gt
    from . import ganon as G
    mf, mn = _frames(rom, RED_MOBLIN)
    # (owner 2026-12-05: the overworld's boulders, Peahats, Zoras and old men went blue) the next type's frames are
    # the levels' ($05, the Goriya: 92), so "up to the next" took 69 frames - every overworld object's after the
    # Moblin's. Its own are as many as the blue Moblin's (4)
    mn = _frames(rom, RED_MOBLIN - 1)[1]
    assert mn == 4 and mf == sum(_frames(rom, RED_MOBLIN - 1)), (mf, mn)
    mpal = [_wram(rom, PALT + mf + k) for k in range(mn)]
    mdmg = _wram(rom, DMG + RED_MOBLIN)
    gf, gn = _frames(rom, GORIYA)
    gpal = [_wram(rom, PALT + gf + k) for k in range(gn)]
    gdmg = _wram(rom, DMG + GORIYA)
    kf, kn = _frames(rom, KEESE)
    kpal = _wram(rom, PALT + kf)
    kdirs = list(rom[R.off(4, KEESE_DIRS):R.off(4, KEESE_DIRS) + 8])
    assert kdirs == [0x08, 0x09, 0x01, 0x05, 0x04, 0x06, 0x02, 0x0A], kdirs
    kdmg = _wram(rom, DMG + KEESE)
    assert kdmg == _wram(rom, DMG + KEESE2)
    zf, zn = _frames(rom, ZOL)
    gelf, geln = _frames(rom, GEL2)
    zpal, gelpal = _wram(rom, PALT + zf), _wram(rom, PALT + gelf)
    assert all(_wram(rom, PALT + kf + k) == kpal for k in range(kn))
    from . import enemies as EN
    a = Asm(org)
    lvl_code(a)
    agold = var.get("gold")                 # (owner 2026-12-11: the rare gold Aquamentus, GAQ above: (SHRINE, room))
    EN.init8_code(a, rom, plum, fr_aq, var["gleeok"], rose, adark, agold)  # (gambit.enemies' kinds first; the rest on to E2INIT)
    # E2INIT (ESLOT the object, $00 its type)
    a.label("e2init").abs(0xAE, ESLOT)
    a.abs(0xEC, CSLOT).br(0xD0, "i_0").b(0xA9, 0x00).abs(0x8D, CSLOT).abs(0x8D, CTIME).abs(0x8D, CHG)
    a.label("i_0").b(0xA5, 0x00)
    for t, lab in ((RED_MOBLIN, "mob"), (GORIYA, "gor"), (KEESE, "kee"), (KEESE2, "kee"), (ZOL, "zol"),
                   (GEL, "gel"), (GEL2, "gel"), (DODONGOS[0], "dod"), (DODONGOS[1], "dod"), (DIG, "dig"), (DMINI, "dmini"),
                   (GOHMAS[0], "goh"), (GOHMAS[1], "goh"), (DIG1, "dig1"), (MANH, "man"),
                   (PATRA[0], "pat"), (PATRA[1], "pat")):
        a.b(0xC9, t).br(0xD0, f"n_{t}").abs(0x4C, lab).label(f"n_{t}")
    a.b(0xC9, VIRE).br(0xD0, "n_vir").b(0xA2, FN_VINIT).abs(0x4C, RL.TO9).label("n_vir")   # (bank 9: VINIT)
    a.b(0x60)
    # (a red Moblin: RMOB, its health, damage and frames' palettes by the level)
    a.label("mob").b(0xA9, 0x00).abs(0x9D, MDIR).abs(0x20, "lvl").b(0xC9, SC.lv("moblin", MOB_AT)).br(0x90, "mb_n")
    a.b(0xA9, SC.hp(RED_MOBLIN, MOB_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, RMOB).b(0xA9, MOB_DMG).abs(0x8D, DMG + RED_MOBLIN)
    _pals(a, "mb_u", mf, mn, 0x01)
    a.b(0x60)
    a.label("mb_n").b(0xA9, 0x00).abs(0x8D, RMOB).b(0xA9, mdmg).abs(0x8D, DMG + RED_MOBLIN).b(0xA0, mn - 1)
    a.label("mb_v").abs(0xB9, "mpal").abs(0x99, PALT + mf).b(0x88).br(0x10, "mb_v").b(0x60)
    # (a blue Goriya: GORF, in a level at GOR_AT a Charger: health, damage, the Darkernut's colors)
    a.label("gor").b(0xA5, 0x10).br(0xF0, "go_n").abs(0x20, "lvl").b(0xC9, SC.lv("goriya", GOR_AT)).br(0x90, "go_n")
    a.b(0xA9, SC.hp(GORIYA, GOR_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, GORF).b(0xA9, GOR_DMG).abs(0x8D, DMG + GORIYA)
    _pals(a, "go_u", gf, gn, 0x03)
    a.abs(0x4C, "brown")
    a.label("go_n").b(0xA9, 0x00).abs(0x8D, GORF).b(0xA9, gdmg).abs(0x8D, DMG + GORIYA).b(0xA0, gn - 1)
    a.label("go_v").abs(0xB9, "gpal").abs(0x99, PALT + gf).b(0x88).br(0x10, "go_v").b(0x60)
    # (Keese: KEESEF, in a level at KEESE_AT the blue ones' frames in palette 3)
    a.label("kee").b(0xA9, 0x00).abs(0x9D, KMARK).b(0xA5, 0x10).br(0xF0, "ke_n").abs(0x20, "lvl")
    a.b(0xC9, SC.lv("keese", KEESE_AT)).br(0x90, "ke_n").b(0xA9, 0x01).abs(0x8D, KEESEF)
    _pals(a, "ke_u", kf, kn, 0x03)
    a.b(0x60)
    a.label("ke_n").b(0xA9, 0x00).abs(0x8D, KEESEF)
    _pals(a, "ke_v", kf, kn, kpal & 3)
    a.b(0x60)
    # (Zols and a room's Gels: ZOLF, at ZOL_AT their health and the Zols' frames red)
    a.label("zol").b(0xA9, 0x00).abs(0x9D, ZMARK).abs(0x20, "lvl").b(0xC9, SC.lv("zol", ZOL_AT)).br(0x90, "zo_n")
    a.b(0xA9, SC.hp(ZOL, ZOL_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, ZOLF)
    _pals(a, "zo_u", zf, zn, 0x02)
    a.b(0x60)
    a.label("zo_n").b(0xA9, 0x00).abs(0x8D, ZOLF)
    _pals(a, "zo_v", zf, zn, zpal & 3)
    a.b(0x60)
    a.label("gel").b(0xA9, 0x00).abs(0x9D, ZMARK).abs(0x20, "lvl").b(0xC9, SC.lv("zol", ZOL_AT)).br(0x90, "ge_n")
    a.b(0xA9, SC.hp(GEL, GEL_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, ZOLF).b(0x60)
    a.label("ge_n").b(0xA9, 0x00).abs(0x8D, ZOLF).b(0x60)
    # (a Dodongo: DODF, at DOD_AT bone grey (owner 2026-12-05: the red bombs' family, the grey Digdogger's colors))
    rdod = var["dodongo"] == "rose"     # (owner 2026-12-11: the rose Dodongo, RDOD above: from Lv9)
    a.label("dod").abs(0x20, "blvl").b(0xC9, SC.lv("dodongo", RDOD_AT if rdod else DOD_AT), 0xA9, 0x00, 0x2A)
    a.abs(0x8D, DODF).br(0xF0, "dd_r")
    if var["dodongo"] == "plum":        # (its first bomb not counted yet; the bombs; its colors; the frame armed)
        a.b(0xA9, 0x00).abs(0x9D, ZMARK).abs(0xAD, 0x0658).abs(0x8D, PBOMB).abs(0x20, "purple").abs(0x4C, "arm")
    elif rdod:                          # (its phase, timers clear; the twins' touch 2 hearts; Rose A; the frame armed)
        a.b(0xA9, 0x00).abs(0x9D, DDP).abs(0x9D, DDT).abs(0x9D, DDW).abs(0x9D, DDPAD)
        a.b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0x20, "rose").abs(0x4C, "arm")
    else:
        a.abs(0x4C, "brown" if var["dodongo"] == "dark" else "grey")   # (the seed's form: its colors)
    a.label("dd_r").b(0x60)
    if jade or gjade or pjade:
        _traps8(a, rom, jade)
    if pjade:
        _jpat8(a)
    if jade:
        _jade8(a, rom)
    if gjade:
        _jgoh8(a, gt["jade"])
    if FRF is not None:
        _frost8(a, rom, fr_aq, fr_dg, FRF)
    # (the grey Digdogger: DIGF, the first volley after the statues' shortest wait, its colors, the frame armed)
    a.label("dig" if dgrey else "dig_grey").b(0xA5, 0x10).br(0xF0, "dg_n").abs(0x20, "blvl").b(0xC9, SC.lv("digdogger", DIG_AT)).br(0x90, "dg_n")
    a.b(0xA9, 0x01).abs(0x8D, DIGF).b(0xA9, DIG_GAPS[0][1], 0x85, 0x27, 0xA9, 0x02).abs(0x8D, DFLUTE)   # (Link's first)
    a.abs(0x20, "grey").abs(0x4C, "arm")
    a.label("dg_n").b(0xA9, 0x00).abs(0x8D, DIGF).b(0x60)
    # (the plum Digdogger: D1F 1, its colors, the frame armed)
    a.label("dig1").b(0xA9, 0x00).abs(0x8D, D1F).b(0xA5, 0x10).br(0xF0, "d1_n").abs(0x20, "blvl")
    a.b(0xC9, SC.lv("digdogger1", DIG1_AT)).br(0x90, "d1_n").b(0xA9, 0x01).abs(0x8D, D1F)
    if drose:                           # (the Pink Devil: its colors, the fairies' 2 hearts)
        a.b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0x20, "rose").abs(0x4C, "arm")
    else:
        a.abs(0x20, "purple").abs(0x4C, "arm")
    a.label("d1_n").b(0x60)
    # (the plum Manhandla: MANF 3, the heads' health (its init copies it), its colors, the frame armed)
    a.label("man").b(0xA9, 0x00).abs(0x8D, MANF).abs(0x8D, MPREV).abs(0x8D, MBITE).abs(0x8D, MIMM).abs(0x20, "blvl")
    a.b(0xC9, SC.lv("manhandla", ROSEM_AT if mrose else FM_AT if mfrost else MAN_AT)).br(0x90, "mn_n").b(0xA9, 0x03).abs(0x8D, MANF)
    if var["manhandla"] == "grey":      # (owner 2026-12-07: the bone grey one, its first volley soon)
        a.b(0xA9, GM_FIRST).abs(0x8D, MPREV)
    if mrose:                           # (owner 2026-12-10: the rose one, its first wave ROSEM_GAP on: in 4s)
        a.b(0xA9, ROSEM_GAP // 4).abs(0x8D, MPREV)
    a.b(0xA9, SC.hp(MANH, ROSEM_HP if mrose else FM_HP if mfrost else MAN_HP)).abs(0x9D, 0x0485)
    if not mfrost:                      # (the frost one's colors: its frame's first, bank 9's FMFR)
        a.abs(0x20, "grey" if var["manhandla"] == "grey" else "rose" if mrose else "purple")
    a.abs(0x4C, "arm")
    a.label("mn_n").b(0x60)
    # (the Darkernut Patra: PATF 1, its center's frame in palette 3, its colors, the timer, the frame armed)
    ppal = _wram(rom, PALT + PAT_FRAME)
    # (owner 2026-12-06, the lag: PATF is the eyes' palette, 2 or 3 the Darkernut's - their draw stores it at once)
    pforms = patra_forms(var)
    ptile = _wram(rom, TILES + PAT_FRAME)
    plab = {"jade": "pat_j", "dark": "pat_d", "rose": "pat_r"}
    if pforms[PATRA[0]] != pforms[PATRA[1]]:   # (owner 2026-12-09: the seed's two Patras each its own form - A its type)
        a.label("pat").b(0xC9, PATRA[0]).br(0xD0, "pat_2").abs(0x4C, plab[pforms[PATRA[0]]])
        a.label("pat_2").abs(0x4C, plab[pforms[PATRA[1]]])
    else:
        a.label("pat").abs(0x4C, plab[pforms[PATRA[0]]])
    if pjade:   # (owner 2026-12-06: the jade Patra: PTIME its phase, 0; jade, its traps jade; armed at an eye's death)
        a.label("pat_j").b(0xA9, 0x02).abs(0x8D, PATF).b(0xA9, 0x00).abs(0x8D, PTIME).b(0xA9, ppal).abs(0x8D, PALT + PAT_FRAME)
        a.abs(0x20, "blvl").b(0xC9, SC.lv("patra", PAT_AT)).br(0x90, "pt_n").b(0xA9, 0x03).abs(0x8D, PATF)
        # (owner 2026-12-07: armed here - its eyes' deaths aren't kill-counted, DEATH8 never saw them: no traps ever)
        a.b(0xA9, (ppal & 0xFC) | 0x03).abs(0x8D, PALT + PAT_FRAME).abs(0x20, "tr_on").abs(0x20, "jade").abs(0x4C, "arm")
    if "dark" in pforms.values():
        a.label("pat_d").b(0xA9, 0x02).abs(0x8D, PATF).b(0xA9, ppal).abs(0x8D, PALT + PAT_FRAME).abs(0x20, "blvl")
        a.b(0xC9, SC.lv("patra", PAT_AT)).br(0x90, "pt_n").b(0xA9, 0x03).abs(0x8D, PATF).b(0xA9, PAT_T).abs(0x8D, PTIME)
        a.b(0xA9, (ppal & 0xFC) | 0x03).abs(0x8D, PALT + PAT_FRAME).abs(0x4C, "brown")
    if prose:   # (owner 2026-12-10: the Pink Devil Patra - its tile the game's (a fight left in the dark), PTIME 0)
        a.label("pat_r").b(0xA9, 0x02).abs(0x8D, PATF).b(0xA9, 0x00).abs(0x8D, PTIME).b(0xA9, ppal).abs(0x8D, PALT + PAT_FRAME)
        a.b(0xA9, ptile).abs(0x8D, TILES + PAT_FRAME)
        a.abs(0x20, "blvl").b(0xC9, SC.lv("patra", PR_AT)).br(0x90, "pt_n").b(0xA9, 0x03).abs(0x8D, PATF)
        a.b(0xA9, (ppal & 0xFC) | 0x03).abs(0x8D, PALT + PAT_FRAME).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT)
        a.abs(0x20, "rose").abs(0x4C, "arm")
    a.label("pt_n").b(0x60)
    if plum:
        _aqua8(a, G)
    if adark:
        _aquad8(a, G)
    if agold:   # (owner 2026-12-11) AQG: the gold Aquamentus' init - from GAQ_AT (not Ganon's helper) bank 9's GAQ, armed
        a.label("aqg").abs(0xAD, G.GFLAG).br(0xD0, "aqg_o")     # (GQF, GQK: GAQ's, its first slot's only)
        a.b(0xA2, FN_GAQ).abs(0x20, RL.TO9).abs(0xAE, ESLOT).abs(0x20, "arm")
        a.label("aqg_o").abs(0x4C, "out")
    if rose or mrose or drose or prose or grose or var["dodongo"] == "rose":
        _rose8(a, G, rose, mrose)
    if dplum:
        _dodo8(a)
    if plum or dplum:                   # EBAT: a Gohma bat from a random spot on the room's edge at Link (BAT_MAX)
        a.label("ebat").b(0xA9, BAT_MAX, 0x85, 0x0F)
        if dplum:                       # (3 plum Dodongos up: PD_CAP3 at most, lag)
            a.abs(0xAD, DODF).b(0xC9, 0x03).br(0x90, "eb_0").b(0xA9, PD_CAP3, 0x85, 0x0F)
        a.label("eb_0").b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
        a.label("eb_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "eb_n").b(0xE6, 0x0E)
        a.label("eb_n").b(0x88).br(0xD0, "eb_l").b(0xA5, 0x0E, 0xC5, 0x0F).br(0xB0, "eb_r")
        a.abs(0x20, 0xFEBB).br(0xF0, "eb_r").b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0405)
        a.abs(0x4C, "bs_go")
        a.label("eb_r").b(0x60)
    a.label("dmini" if dgrey else "dmini_grey").abs(0xAD, DIGF).br(0xF0, "dm_r")   # (its minis: 10 health, no bombs)
    a.b(0xA9, SC.hp(DMINI, DMINI_HP)).abs(0x9D, 0x0485).abs(0xBD, 0x04B2).b(0x09, 0x08).abs(0x9D, 0x04B2)
    a.label("dm_r").b(0x60)
    # DFR (the play frame, DIGF; owner 2026-12-10, toned down): none of them left: off; the clock: nothing; the
    # big one still whole: no bombs, the timer held at DIG_GAPS' first (the first bomb that long after the split);
    # else the timer out: one bomb - in turn Link's square, then two random squares - and the timer again by how
    # many minis are up (DFLUTE the turn, 0-2)
    a.label("dfr" if dgrey else "dfr_grey").b(0xA9, 0x00, 0x85, 0x0C, 0x85, 0x0D, 0xA0, 0x0B)   # ($0C minis, $0D big)
    a.label("df_l").abs(0xB9, 0x034F).b(0xC9, DIG).br(0xD0, "df_m").b(0xE6, 0x0D)
    a.label("df_m").b(0xC9, DMINI).br(0xD0, "df_n").b(0xE6, 0x0C)
    a.label("df_n").b(0x88).br(0xD0, "df_l").b(0xA5, 0x0C, 0x05, 0x0D).br(0xD0, "df_on")
    a.b(0xA9, 0x00).abs(0x8D, DIGF).b(0x60)
    a.label("df_on").abs(0xAD, 0x066C).br(0xD0, "df_r").b(0xA5, 0x0D).br(0xF0, "df_go")
    a.b(0xA9, DIG_GAPS[0][1], 0x85, 0x27, 0x60)                                    # (whole: held)
    a.label("df_go").b(0xA5, 0x27).br(0xD0, "df_r")
    a.b(0xA0, DIG_GAPS[1][1], 0xA5, 0x0C, 0xC9, DIG_GAPS[0][0]).br(0x90, "df_g").b(0xA0, DIG_GAPS[0][1])
    a.label("df_g").b(0x84, 0x27).abs(0xAE, DFLUTE).b(0xE8, 0xE0, 0x03).br(0x90, "df_t").b(0xA2, 0x00)
    a.label("df_t").abs(0x8E, DFLUTE).b(0x8A).br(0xD0, "df_rnd")
    a.b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x85, 0x02)                     # Link's square: x
    a.b(0xA5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x85, 0x03)   # and y
    a.abs(0x4C, "rb")
    a.label("df_rnd").b(0xA5, 0x18, 0x29, 0x0F)                                    # a random column 2-13
    a.label("df_c").b(0xC9, 0x0C).br(0x90, "df_c2").b(0xE9, 0x0C).br(0xB0, "df_c")
    a.label("df_c2").b(0x18, 0x69, 0x02, 0x0A, 0x0A, 0x0A, 0x0A, 0x85, 0x02)
    a.b(0xA5, 0x19, 0x29, 0x07, 0xC9, 0x07).br(0x90, "df_w").b(0xA9, 0x03)        # a random row 0-6
    a.label("df_w").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x5D, 0x85, 0x03).abs(0x4C, "rb")
    a.label("df_r").b(0x60)
    # RB: a red bomb on the square at $02 / $03 (DIG_MAX out at most; X, $06 / $07 kept)
    a.label("rb").b(0xA9, 0x00, 0x85, 0x04, 0xA0, 0x0B)
    a.label("rb_l").abs(0xB9, 0x034F).b(0xC9, 0x29).br(0xD0, "rb_n").b(0xE6, 0x04)
    a.label("rb_n").b(0x88).br(0xD0, "rb_l").b(0xA5, 0x04, 0xC9, DIG_MAX).br(0xB0, "rb_r")
    a.abs(0x20, 0xFEBB).br(0xF0, "rb_r").b(0x8A, 0x48, 0x98, 0xAA, 0xA9, 0x29).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x95, 0xAC, 0x95, 0x98)
    a.b(0xA5, 0x02, 0x18, 0x69, 0x04, 0x95, 0x70, 0xA5, 0x03, 0x95, 0x84, 0x68, 0xAA)
    a.label("rb_r").b(0x60)
    a.label("dtimes").b(*STATUE_TIMES)
    # (a Gohma: GOHF, from GOH_AT its health and colors)
    # (owner 2026-12-05: each Gohma its seed's form: its level, health, colors; the jade one's own init)
    a.label("goh")
    for k, t in enumerate(GOHMAS):
        f = gform[t]
        at = JGOH_AT if f in ("jade", "rose") else GOH_AT
        a.label(f"gh{k}").b(0xA5, 0x00, 0xC9, t).br(0xD0, f"gh{k}_x").abs(0x20, "blvl").b(0xC9, SC.lv("gohma", at))
        a.br(0xB0, f"gh{k}_y").b(0xA9, 0x00).abs(0x8D, GOHF).b(0x60)
        a.label(f"gh{k}_y").b(0xA9, 0x01).abs(0x8D, GOHF).b(0xA9, SC.hp(t, GFORM_HP[f])).abs(0x9D, 0x0485)
        a.abs(0x4C, {"purple": "purple", "dark": "brown", "jade": "gji", "rose": "pgi"}[f])
        a.label(f"gh{k}_x")
    a.b(0x60)
    if grose:   # (owner 2026-12-10: the Pink Devil Gohma - its corners next frame, its colors, the fairies' 2 hearts)
        a.label("pgi").b(0xA9, 0x80).abs(0x8D, PTIME).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0x20, "rose")
        a.abs(0x4C, "arm")
    _purple_code(a)
    # BSPAWN (FN_BAT, ESLOT the bat, its wait over): a random spot on the room's edge (the side away from Link when
    # he's near it), its velocity straight at him (BAT_SPEED along the longer axis, 8.8: $0412/$041F x, $0437/$0444
    # y), state 1
    # (FN_BAT for a Gohma, its shot just made: BAT_N bats waiting, in pairs BAT_GAP frames apart; BAT_MAX out at most)
    a.label("bspawn").abs(0xAE, ESLOT).abs(0xBD, 0x034F).b(0xC9, BAT).br(0xF0, "bs_b")
    if plum:
        a.b(0xC9, AQUA).br(0xD0, "bs_na").abs(0x4C, "aqv")
        a.label("bs_na")
    a.b(0xC9, PATRA[0]).br(0xF0, "bs_pa").b(0xC9, PATRA[1]).br(0xD0, "bs_np")
    a.label("bs_pa").abs(0x4C, "pfire")
    a.label("bs_np")
    if gjade:                           # (the jade Gohma's shot: its two pairs)
        a.b(0xC9, gt["jade"]).br(0xD0, "bs_nj").abs(0x4C, "gtr")
        a.label("bs_nj")
    a.b(0xC9, GOHMAS[0]).br(0xF0, "bs_gh").b(0xC9, GOHMAS[1]).br(0xF0, "bs_gh").b(0xC9, MANH).br(0xD0, "bs_mk")
    a.b(0x8A, 0xA8).abs(0x4C, "bfrom")                                      # (a Manhandla head's shot: a bat)
    a.label("bs_mk").b(0xB5, 0x70, 0x85, 0x02, 0xB5, 0x84, 0x85, 0x03)      # (a head gone: its Keese)
    a.b(0xA9, D1_IMMUNE).abs(0x8D, MIMM).b(0xA9, MAN_KEESE).abs(0x4C, "kspawn")
    a.label("bs_gh")
    a.b(0xA9, 0x00, 0x85, 0x0D, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("bm_c").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "bm_n").b(0xE6, 0x0E)
    a.label("bm_n").b(0x88).br(0xD0, "bm_c")
    a.label("bm_l").b(0xA5, 0x0E, 0xC9, BAT_MAX).br(0xB0, "bm_r").abs(0x20, 0xFEBB).br(0xF0, "bm_r")
    a.b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA4, 0x0D).abs(0xB9, "bm_d").b(0x95, 0x28).abs(0xAE, ESLOT).b(0xE6, 0x0E, 0xE6, 0x0D)
    a.b(0xA5, 0x0D, 0xC9, BAT_N).br(0x90, "bm_l")
    a.label("bm_r").b(0x60)
    a.label("bm_d").b(*[(k // 2) * BAT_GAP + 1 for k in range(BAT_N)])
    a.label("bs_b")
    if adark:                           # (owner 2026-12-11: the dark Aquamentus' fight on - its flame, started)
        a.abs(0xAD, AQF).br(0xF0, "bs_bg").abs(0x4C, "dqf")
        a.label("bs_bg")
    if agold:                           # (owner 2026-12-11: the gold one's fight on - its flame lit, GF_BURN frames)
        a.abs(0xAD, GQF).br(0xF0, "bs_gg").b(0xA9, 0x02, 0x95, 0xAC, 0xA9, GF_BURN, 0x95, 0x28, 0x60)
        a.label("bs_gg")
    a.b(0xA0, 0x0B)
    a.label("bs_g").abs(0xB9, 0x034F).b(0xC9, gt.get("purple", GOHMAS[0])).br(0xF0, "bs_go")   # (its purple Gohma).b(0x88).br(0xD0, "bs_g")
    a.b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)                                       # (its Gohma gone: none)
    a.label("bs_go").b(0xA5, 0x1A, 0x29, 0x7F, 0x18, 0x69, 0x30, 0x85, 0x02)   # along: x $30-$AF
    a.b(0xA5, 0x1B, 0x29, 0x3F, 0x18, 0x69, 0x60, 0x85, 0x03)                                       # or y $60-$9F
    a.b(0xA5, 0x18, 0x29, 0x03, 0xA8)
    a.label("bs_s").b(0xC0, 0x00).br(0xD0, "bs_1").b(0xA9, 0x5D, 0x85, 0x05, 0xA5, 0x02, 0x85, 0x04).br(0xD0, "bs_c")
    a.label("bs_1").b(0xC0, 0x01).br(0xD0, "bs_2").b(0xA9, 0xCD, 0x85, 0x05, 0xA5, 0x02, 0x85, 0x04).br(0xD0, "bs_c")
    a.label("bs_2").b(0xC0, 0x02).br(0xD0, "bs_3").b(0xA9, 0x20, 0x85, 0x04, 0xA5, 0x03, 0x85, 0x05).br(0xD0, "bs_c")
    a.label("bs_3").b(0xA9, 0xD0, 0x85, 0x04, 0xA5, 0x03, 0x85, 0x05)
    a.label("bs_c").b(0xA5, 0x04, 0x38, 0xE5, 0x70).abs(0x20, "babs").b(0xC9, 0x30).br(0xB0, "bs_ok")   # near him:
    a.b(0xA5, 0x05, 0x38, 0xE5, 0x84).abs(0x20, "babs").b(0xC9, 0x30).br(0xB0, "bs_ok")              # the other side
    a.b(0x98, 0x49, 0x01, 0xA8, 0x29, 0x80).br(0xF0, "bs_s")
    a.label("bs_ok")
    _aim_code(a)
    # D1FR (the play frame, D1F): the plum Digdogger's phases
    a.label("d1fr").abs(0xAD, D1F).b(0xC9, 0x01).br(0xF0, "d1_1").abs(0x4C, "d1_2")
    a.label("d1_1").b(0xA0, 0x0B)
    a.label("d1_s").abs(0xB9, 0x034F).b(0xC9, DMINI).br(0xF0, "d1_sp").b(0x88).br(0xD0, "d1_s")
    a.b(0xA0, 0x0B)
    a.label("d1_b").abs(0xB9, 0x034F).b(0xC9, DIG).br(0xF0, "d1_r").b(0x88).br(0xD0, "d1_b")
    a.label("d1_off").b(0xA9, 0x00).abs(0x8D, D1F)
    a.label("d1_r").b(0x60)
    # (its mini just out: it waits as a still BAT; D1_KEESE Keese at random squares (KSPAWNR), counted in the room's; the dark)
    a.label("d1_sp").b(0x98, 0xAA).abs(0x8E, D1SLOT).b(0xB5, 0xAC).abs(0x8D, D1SAVE)
    a.b(0xB5, 0x70, 0x85, 0x02, 0xB5, 0x84, 0x85, 0x03)
    a.b(0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA9, 0x03, 0x95, 0xAC)
    a.abs(0xAD, KILLS).abs(0x8D, D1KILL).b(0xA9, D1_KEESE).abs(0x20, "kspawnr")
    a.label("d1_kx").b(0xA9, 0x00).abs(0x8D, D1CNT).b(0xA5, 0xEB).abs(0x8D, D1ROOM).b(0xA9, 0x02).abs(0x8D, D1F).b(0xA9, D1_DARK).abs(0x4C, "dpal")
    # (the dark: Link gone from the room, the lights back, off; Keese left: the dark again every 32 frames)
    a.label("d1_2").b(0xC9, 0x02).br(0xF0, "d1_2y").abs(0x4C, "d1_3")
    a.label("d1_2y").b(0xA5, 0xEB).abs(0xCD, D1ROOM).br(0xF0, "d1_in")
    a.b(0xA9, 0x00).abs(0x8D, D1F).abs(0x4C, "dpal")
    a.label("d1_in").abs(0xAD, D1KILL).abs(0x8D, KILLS).b(0xA0, 0x0B)      # (the Keese's kills don't count)
    a.b(0xA9, 0x00, 0x85, 0x0E)                                                     # (Keese seen)
    a.b(0x85, 0x0D).abs(0xAD, D1CNT).b(0xC9, D1_IMMUNE).br(0xB0, "d1_kl")         # (D1CNT: frames in the dark;
    a.abs(0xEE, D1CNT).b(0xA9, 0x20, 0x85, 0x0D)                                      #  $0D: young, no weapons)
    a.label("d1_kl").abs(0xB9, 0x034F).b(0xC9, KEESE).br(0xD0, "d1_kf").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04BF).b(0x29, 0xDF, 0x05, 0x0D).abs(0x99, 0x04BF).b(0xA9, KEESE)
    a.label("d1_kf").b(0xC9, 0x55).br(0xD0, "d1_kn").b(0xA9, 0x00).abs(0x99, 0x034F)   # (lag: no statue fire in the dark)
    a.label("d1_kn").b(0x88).br(0xD0, "d1_kl").b(0xA5, 0x0E).br(0xD0, "d1_kh")
    # (none left: the mini, 12 health; the lights)
    a.abs(0xAE, D1SLOT).b(0xA9, DMINI).abs(0x9D, 0x034F).abs(0xAD, D1SAVE).b(0x95, 0xAC)
    a.b(0xA9, 0x01).abs(0x9D, 0x046B).b(0xA9, SC.hp(DMINI, D1MINI_HP)).abs(0x9D, 0x0485)
    a.abs(0xAD, ATTR + DMINI).abs(0x9D, 0x04BF)
    a.b(0xA9, 0x03).abs(0x8D, D1F).b(0xA9, D1_SHOT, 0x85, 0x27).abs(0x4C, "lite")
    a.label("d1_kh").b(0xA5, 0x15, 0x29, 0x1F).br(0xD0, "d1_r2").b(0xA9, D1_DARK).abs(0x4C, "dpal")
    a.label("d1_r2").b(0x60)
    # (the mini: gone, off; else every D1_SHOT frames (not on the clock) a bat from it at Link)
    a.label("d1_3").b(0xA0, 0x0B)
    a.label("d1_m").abs(0xB9, 0x034F).b(0xC9, DMINI).br(0xF0, "d1_mh").b(0x88).br(0xD0, "d1_m")
    a.abs(0x4C, "d1_off")
    a.label("d1_mh").abs(0xAD, 0x066C).br(0xD0, "d1_r2").b(0xA5, 0x27).br(0xD0, "d1_r2")
    a.b(0xA9, D1_SHOT, 0x85, 0x27)
    # BFROM: a bat from slot Y at Link (BAT_MAX out at most)
    a.label("bfrom").b(0x84, 0x0D, 0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("d1_bc").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "d1_bn").b(0xE6, 0x0E)
    a.label("d1_bn").b(0x88).br(0xD0, "d1_bc").b(0xA5, 0x0E, 0xC9, BAT_MAX).br(0xB0, "d1_r2")
    a.abs(0x20, 0xFEBB).br(0xF0, "d1_r2").b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA4, 0x0D).abs(0xB9, 0x0070).b(0x85, 0x04).abs(0xB9, 0x0084).b(0x85, 0x05)
    a.abs(0x4C, "baim")
    # MFR (the play frame, MANF): the Keese killed since (gone, not by a bite) off the room's kills; no Manhandla
    # and no Keese left: off
    a.label("mfr").b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0F, 0x85, 0x0D, 0xA0, 0x0B)
    a.abs(0xAD, MIMM).br(0xF0, "mf_l").abs(0xCE, MIMM).br(0xF0, "mf_l").b(0xA9, 0x20, 0x85, 0x0D)   # ($0D: young)
    a.label("mf_l").abs(0xB9, 0x034F).b(0xC9, KEESE).br(0xD0, "mf_m").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04BF).b(0x29, 0xDF, 0x05, 0x0D).abs(0x99, 0x04BF).b(0xA9, KEESE)
    a.label("mf_m").b(0xC9, MANH).br(0xD0, "mf_n").b(0xE6, 0x0F)
    a.label("mf_n").b(0x88).br(0xD0, "mf_l")
    a.abs(0xAD, MPREV).b(0x38, 0xE5, 0x0E).br(0x90, "mf_s").b(0x38).abs(0xED, MBITE).br(0x90, "mf_s").b(0x85, 0x0D)
    a.abs(0xAD, KILLS).b(0x38, 0xE5, 0x0D).br(0xB0, "mf_k").b(0xA9, 0x00)
    a.label("mf_k").abs(0x8D, KILLS)
    a.label("mf_s").b(0xA5, 0x0E).abs(0x8D, MPREV).b(0xA9, 0x00).abs(0x8D, MBITE)
    a.b(0xA5, 0x0E, 0x05, 0x0F).br(0xD0, "mf_r").abs(0x8D, MANF)
    a.label("mf_r").b(0x60)
    if var["manhandla"] == "grey":
        _gman8(a)
    # PFR (the play frame, PATF): no center, off; else (n = the eyes gone / 2, not 0; not on the clock) every PAT_T
    # frames n beams from it
    # PFIRE (FN_BAT from its center's update, ESLOT: PTIME out): n = its eyes gone / 2; not 0 (not on the clock): n
    # beams from it; the timer again
    a.label("pfire").b(0xA9, PAT_T).abs(0x8D, PTIME).abs(0xAE, ESLOT).b(0x86, 0x0D, 0xA9, 0x00, 0x85, 0x0F, 0xA0, 0x0B)
    a.label("pf_l").abs(0xB9, 0x034F).b(0xC9, ORBIT[0]).br(0xF0, "pf_o").b(0xC9, ORBIT[1]).br(0xD0, "pf_n")
    a.label("pf_o").b(0xE6, 0x0F)
    a.label("pf_n").b(0x88).br(0xD0, "pf_l")
    a.b(0xA9, 0x08, 0x38, 0xE5, 0x0F).br(0xB0, "pf_g").b(0xA9, 0x00)   # (gone: 8 - left)
    a.label("pf_g").b(0x4A, 0x85, 0x0F).br(0xD0, "pf_c1")
    a.label("pf_r0").b(0x60)
    a.label("pf_c1").abs(0xAD, 0x066C).br(0xD0, "pf_r0")
    # (the first way: at Link, the way he's nearer to lined up; $0E its row of PAT_DIRS)
    a.b(0xA6, 0x0D, 0xA5, 0x70, 0x38, 0xF5, 0x70, 0x08).abs(0x20, "babs").b(0x85, 0x0A, 0x28, 0xA9, 0x00)
    a.br(0xB0, "pf_x").b(0xA9, 0x04)
    a.label("pf_x").b(0x85, 0x0E, 0xA5, 0x84, 0x38, 0xF5, 0x84, 0x08).abs(0x20, "babs").b(0x85, 0x0B, 0x28, 0xA9, 0x08)
    a.br(0xB0, "pf_y").b(0xA9, 0x0C)
    a.label("pf_y").b(0x85, 0x09, 0xA5, 0x0A, 0xC5, 0x0B).br(0xB0, "pf_w").b(0xA5, 0x09, 0x85, 0x0E)
    a.label("pf_w")
    a.b(0xA9, 0x00, 0x85, 0x0B)                                                         # ($0B: k)
    a.label("pf_k").b(0xA5, 0x0E, 0x18, 0x65, 0x0B, 0xA8).abs(0xB9, "pdirs").b(0x85, 0x0C)
    a.abs(0x20, 0xFEBB).br(0xF0, "pf_r").abs(0xAD, 0x034C).b(0xC9, 0x04).br(0xB0, "pf_r").abs(0xEE, 0x034C)
    a.b(0x98, 0xAA, 0xA9, 0x59).abs(0x20, 0xFEB3).b(0xA9, 0x10, 0x95, 0xAC, 0xA9, 0x00, 0x95, 0x28)
    a.b(0xA5, 0x0C, 0x95, 0x98, 0xA4, 0x0D).abs(0xB9, 0x0070).b(0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84)
    a.b(0xA9, 0x04).abs(0x8D, 0x0604)                                                  # (the Wizzrobe's sound)
    a.b(0xE6, 0x0B, 0xA5, 0x0B, 0xC5, 0x0F).br(0x90, "pf_k")
    a.label("pf_r").b(0x60)
    a.label("pdirs").b(*PAT_DIRS)
    # KSPAWN: A Keese (the game's own, as its init makes them; leveled, plum: palette 3) at $02 / $03, each its own way
    # out (D1CNT counts down; X lost)
    # KSPAWNR (owner 2026-12-12, the plum Digdogger's dark): each at a random square of the room instead ($0F 1;
    # $0A the walk, from the frame's random bytes; not within a square and a half of Link)
    a.label("kspawn").b(0xA0, 0x00).br(0xF0, "ks_0")
    a.label("kspawnr").b(0x48, 0xA5, 0x18, 0x45, 0x15, 0x85, 0x0A, 0x68, 0xA0, 0x01)
    a.label("ks_0").b(0x84, 0x0F).abs(0x8D, D1CNT)
    a.label("ks_l").abs(0x20, 0xFEBB).br(0xF0, "ks_r").b(0x98, 0xAA, 0xA9, KEESE).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).abs(0x9D, 0x0485).abs(0x9D, 0x0412).abs(0x9D, 0x042C).abs(0x9D, 0x0437)
    a.abs(0x9D, 0x0444).abs(0x9D, 0x04F0).abs(0xAD, ATTR + KEESE).b(0x09, 0x20).abs(0x9D, 0x04BF)   # (young: immune)
    a.abs(0xAD, D1CNT).b(0x18, 0x65, 0x18, 0x29, 0x07, 0xA8).abs(0xB9, "kdirs").b(0x95, 0x98)       # (each its own way)
    a.b(0xA9, 0x1F).abs(0x9D, 0x041F).b(0xA9, 0xC0).abs(0x8D, 0x04D1).b(0x8A, 0x95, 0x28)
    a.b(0xA5, 0x0F).br(0xD0, "ks_rr").b(0xA5, 0x02, 0x95, 0x70, 0xA5, 0x03, 0x95, 0x84)
    a.label("ks_kk").abs(0x20, "kee")
    _pals(a, "ks_p", kf, kn, 0x03)
    a.abs(0xEE, MPREV).abs(0xCE, D1CNT).br(0xD0, "ks_l")           # (MPREV: gambit's Manhandla's count of them)
    a.label("ks_r").b(0x60)
    a.label("ks_rr").b(0xA5, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x0A, 0x69, 0x1B, 0x85, 0x0A)   # (x: $20 + 16 x 0-11)
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x0C).br(0x90, "ks_c").b(0xE9, 0x0C)
    a.label("ks_c").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x20, 0x95, 0x70)
    a.b(0xA5, 0x0A, 0x29, 0x07, 0xC9, 0x07).br(0x90, "ks_y").b(0xA9, 0x03)          # (y: $5D + 16 x 0-6)
    a.label("ks_y").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x5D, 0x95, 0x84)
    for c, lab in ((0x70, "ks_dx"), (0x84, "ks_dy")):
        a.b(0xB5, c, 0x38, 0xE5, c).br(0xB0, lab).b(0x49, 0xFF, 0x18, 0x69, 0x01)
        a.label(lab).b(0xC9, 0x18).br(0xB0, "ks_kk")
    a.abs(0x4C, "ks_rr")
    # DPAL: A = the fade's step (0 full, 8-11 into the dark: a dark room's look) to palettes 2, 3 (X kept)
    # LITE (owner 2026-12-07): the lights back as the room's own - a dark room back to the dark rooms' step, else
    # full; Ganon's room full (the triforce held up lit it for good)
    _lite_code(a)
    a.label("kdirs").b(*kdirs)
    # DODEC (FN_DOD: a leveled Dodongo ESLOT turned): the gate's answer 1 its shot (the seed's form's: a red bomb or a
    # beam), 0 nothing (DOD_BOMBS of them out already, or 3 Dodongos up: lag)
    shot = 0x59 if var["dodongo"] == "dark" else EN.BOMB          # (the seed's form: a beam or a red bomb)
    if var["dodongo"] == "plum":        # (plum: PD_TURN edge bats; the answer 0)
        a.label("dodec")
        for _ in range(PD_TURN):
            a.abs(0x20, "ebat")
        a.b(0xA9, 0x00).abs(0x4C, "dc_a")
        a.label("dodec2")
    else:
        a.label("dodec")
    a.abs(0xAE, ESLOT).b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0D, 0xA0, 0x0B)
    a.label("dc_l").abs(0xB9, 0x034F).b(0xC9, shot).br(0xD0, "dc_d").b(0xE6, 0x0E)
    a.label("dc_d").b(0xC9, DODONGOS[0]).br(0xF0, "dc_c").b(0xC9, DODONGOS[1]).br(0xD0, "dc_n")
    a.label("dc_c").b(0xE6, 0x0D)
    a.label("dc_n").b(0x88).br(0xD0, "dc_l").b(0xA9, 0x00, 0xA4, 0x0D, 0xC0, 0x03).br(0xB0, "dc_a")
    a.b(0xA4, 0x0E, 0xC0, DOD_BOMBS).br(0xB0, "dc_a").b(0xA9, 0x01)
    a.label("dc_a").b(0xBA).abs(0x9D, 0x0104).abs(0xAE, ESLOT).b(0x60)
    # DEATH8 (FN_DEATH: a death's kill count, ESLOT; gambit.enemies' WDEATH after, in bank 4): a Zol a Gel became
    # doesn't count; (gambit.ganon) one he called up, or a helper: drops nothing
    # GHP8 (gambit.enemies' GLEE_HP1 / GLEE_HP2, owner 2026-12-07; X ESLOT, the slot to write): the dark Gleeok's
    # head's health, else the game's (RES: the game's, $A0 the first head's - the init's STA $0486,X - $60 a later
    # one's, STA $0485,X; the gate's argument the slot)
    from . import enemies as EN
    if var["gleeok"] == "dark":         # (the firebat and frost Gleeoks': bank 9's FBGHP, FGHP)
        a.label("ghp8").b(0xBA).abs(0xBD, 0x0104).b(0xAA).abs(0xAD, RES).b(0xC9, 0xA0).br(0xD0, "gp_x").b(0xE8)
        a.label("gp_x")
        a.abs(0xAD, EN.GFLAG).br(0xD0, "gp_g").abs(0x20, "blvl").b(0xC9, SC.lv("gleeok", EN.GLEE_AT))
        a.br(0x90, "gp_v").label("gp_g").b(0xA9, SC.hp(0x42, EN.GLEE_HP2)).abs(0xAC, RES).b(0xC0, 0xA0).br(0xD0, "gp_s")
        a.b(0xA9, SC.hp(0x42, EN.GLEE_HP1)).br(0xD0, "gp_s")
        a.label("gp_v").abs(0xAD, RES)
        a.label("gp_s").abs(0x9D, 0x0485).b(0x60)
    EN.gx8(a)
    from .stats import FN_KILL          # (owner 2026-12-10: the stats card's boss count first, bank 9's KILL)
    a.label("death8").b(0xA2, FN_KILL).abs(0x20, RL.TO9).abs(0xAE, ESLOT)
    if var["gleeok"] == "firebat":      # (owner 2026-12-07: the firebat Gleeok's dark's bats drop nothing)
        a.abs(0xAD, FBF).b(0xC9, 0x02).br(0xD0, "d_fb").abs(0xBD, 0x034F).b(0xC9, BAT).br(0xD0, "d_fb")
        a.b(0xA9, G.NODROP).abs(0x9D, 0x0412).b(0x60)
        a.label("d_fb")
    if prose or grose:                  # (owner 2026-12-10: the Pink Devil Patra's ring fairies, the Gohma's corner ones
        a.abs(0xBD, 0x034F).b(0xC9, BAT).br(0xD0, "d_pr").b(0xB5, 0xAC, 0xC9, PR_ORB).br(0x90, "d_pr")   # drop nothing)
        a.b(0xA9, G.NODROP).abs(0x9D, 0x0412).b(0x60)
        a.label("d_pr")
    if pjade:                           # (an eye of the jade Patra: the frame armed, its traps')
        a.abs(0xBD, 0x034F).b(0xC9, ORBIT[0]).br(0xF0, "d_j").b(0xC9, ORBIT[1]).br(0xD0, "d_z")
        a.label("d_j").abs(0xAD, PATF).b(0xC9, 0x03).br(0xD0, "d_z")
        _pj(a, "d_z", pj)
        a.abs(0x20, "arm").abs(0xAE, ESLOT)
        a.label("d_z")
    a.abs(0xBD, 0x034F).b(0xC9, ZOL).br(0xD0, "d_o").abs(0xBD, ZMARK).br(0x10, "d_o")
    a.abs(0xCE, 0x034F)
    a.label("d_o").abs(0xBD, G.MK).b(0xC9, 0x02).br(0xD0, "d_o9").b(0xA9, 0x00).abs(0x9D, G.MK).b(0x60)   # (a Vire's split)
    a.label("d_o9").b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "d_w").abs(0xBD, G.MK).br(0xF0, "d_w")
    a.b(0xA9, 0x00).abs(0x9D, G.MK).b(0xA9, G.NODROP).abs(0x9D, 0x0412)
    a.label("d_w").b(0x60)
    # GREY: Bombamentus' colors to sprite palette 3 (once a frame; X kept)
    from .enemies import AQUA_COLORS
    a.label("grey").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "gy_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + AQUA_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("gy_r").b(0x60)
    # BROWN: the Darkernut's colors to sprite palette 3 (once a frame; X kept)
    a.label("brown").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "br_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + BROWN_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("br_r").b(0x60)
    a.label("mpal").b(*mpal)
    a.label("gpal").b(*gpal)
    # HARM (Link hit by the object ESLOT, before its knockback and damage): RES 1: no harm (a Charger's boomerang:
    # the stun); a leveled Keese's bite: 1 heart and a rupee, or 2; a Charger that touches him ends its charge
    a.label("harm").b(0xA9, 0x00).abs(0x8D, RES).abs(0xAE, ESLOT)
    if fg or mfrost:        # (owner 2026-12-08: the frost Gleeok's touch: bank 9's FGT; the frost Manhandla's FTOUCH)
        a.b(0xA2, FN_FGT).abs(0x20, RL.TO9).abs(0xAE, ESLOT)
    if FRF is not None:     # (owner 2026-12-07: a frost boss' body: frozen too)
        a.abs(0xAD, FRF).br(0xF0, "h_fn").abs(0xBD, 0x034F)
        if fr_aq:
            a.b(0xC9, AQUA).br(0xF0, "h_f")
        if fr_dg:
            a.b(0xC9, DIG).br(0xF0, "h_f").b(0xC9, DMINI).br(0xF0, "h_f")
        a.br(0xD0, "h_fn")
        a.label("h_f").abs(0xAD, STUN).br(0xD0, "h_fn").b(0xA9, FREEZE_T).abs(0x8D, STUN)
        a.label("h_fn")
    from . import enemies as EN    # (owner 2026-12-09: a blue Peahat's touch: frozen, as a frost boss')
    a.abs(0xBD, 0x034F).b(0xC9, EN.BOULDER).br(0xD0, "h_pb").abs(0x20, "lvl").b(0xC9, SC.lv("boulder", EN.BOULD_AT))
    a.br(0xB0, "h_pf").br(0x90, "h_pn")                        # (owner 2026-12-09: a blue Boulder's touch too)
    a.label("h_pb").b(0xC9, EN.PEAHAT).br(0xD0, "h_pn").abs(0x20, "lvl").b(0xC9, SC.lv("peahat", EN.PEA_AT))
    a.br(0x90, "h_pn")
    a.label("h_pf").abs(0xAD, STUN).br(0xD0, "h_pn").b(0xA9, FREEZE_T).abs(0x8D, STUN)
    a.label("h_pn")
    a.abs(0xEC, CSLOT).br(0xD0, "h_0").abs(0xAD, CTIME).br(0xF0, "h_0").b(0xA9, 0x01).abs(0x8D, CTIME)
    a.label("h_0").abs(0xBD, 0x034F).b(0xC9, BOOMERANG).br(0xD0, "h_k").abs(0xAD, GORF).br(0xF0, "h_r")
    a.abs(0xBC, 0x042C).abs(0xB9, 0x034F).b(0xC9, GORIYA).br(0xD0, "h_r")
    a.b(0xA9, 0x01).abs(0x8D, RES)
    a.abs(0xAD, STUN).br(0xD0, "h_r").b(0xA9, STUN_FRAMES).abs(0x8D, STUN)
    a.abs(0xAD, CTIME).br(0xF0, "h_s").abs(0xAC, CSLOT).abs(0xB9, 0x034F).b(0xC9, GORIYA).br(0xF0, "h_r")
    a.abs(0xBC, 0x042C)
    a.label("h_s").abs(0x8C, CSLOT).b(0xA9, CHARGE_DELAY).abs(0x8D, CHG).b(0xA9, 0x00).abs(0x8D, CTIME)
    a.label("h_r").abs(0xAD, STUN).br(0xF0, "h_x").abs(0x20, "arm")
    a.label("h_x")
    from . import relics as RL
    if "explosive charm" in RL.SEED:    # (owner 2026-12-06: hurt by a shot, the Explosive Charm's blast: bank 9)
        a.abs(0xAD, RES).br(0xD0, "h_xc").b(0xA2, RL.FN_CHARM).abs(0x20, RL.TO9)
        a.label("h_xc")
    a.b(0xBA).abs(0xAD, RES).abs(0x9D, 0x0104).b(0x60)     # (the answer: the gate's A)
    a.label("h_k").b(0xC9, KEESE).br(0xF0, "h_ky").b(0xC9, KEESE2).br(0xD0, "h_r")
    a.label("h_ky").abs(0xAD, D1F).b(0xC9, 0x02).br(0xF0, "h_kb")      # (the plum bosses': 2, a flame)
    if plum:
        a.abs(0xAD, AQF).b(0xC9, 0x02).br(0xF0, "h_kb")
    a.abs(0xAD, MANF).br(0xF0, "h_kz").abs(0xEE, MBITE)
    a.label("h_kb")
    a.b(0xA9, BAT).abs(0x9D, 0x034F).b(0xA9, 0x02, 0x95, 0xAC, 0xA9, FLAME_T, 0x95, 0x28)
    a.b(0xA0, 0x02).br(0xD0, "h_kd")
    a.label("h_kz").b(0xA0, kdmg).abs(0xAD, KEESEF).br(0xF0, "h_kd").b(0xA0, 0x02).abs(0xAD, RUPEES).br(0xF0, "h_kd")
    a.abs(0xCE, RUPEES).b(0xA0, 0x01)
    a.label("h_kd").abs(0x8C, DMG + KEESE).abs(0x8C, DMG + KEESE2).abs(0x4C, "h_x")
    # FRAME (WRAM $6E1D's start while ARMed: the play frame, before the buttons are copied): the stun (no buttons),
    # gambit.ganon's driver; neither: the WRAM routine back as it was
    a.label("frame").abs(0xAD, STUN).br(0xF0, "fr1").abs(0xCE, STUN).b(0xA9, 0x00, 0x85, 0xF8, 0x85, 0xFA)
    if frosty:                          # (owner 2026-12-07: frozen, Link ice blue; at the stun's end his own colors:
        a.abs(0xAD, STUN).b(0xC9, FREEZE_T - 1).br(0xD0, "fz_t").b(0xA2, FN_ICE).abs(0x20, RL.TO9).abs(0x4C, "fr1")
        a.label("fz_t").b(0xC9, 0x01).br(0xD0, "fr1").b(0xA2, FN_THAW).abs(0x20, RL.TO9)   # bank 9's ICE, THAW)
    a.label("fr1").abs(0xAD, G.GFLAG).br(0xF0, "fr1d").abs(0x20, "drv")
    a.label("fr1d").abs(0xAD, DIGF).br(0xF0, "fr1e").abs(0x20, "dfr")
    if drose:                           # (the Pink Devil's frame: bank 9's RDFR)
        a.label("fr1e").abs(0xAD, D1F).br(0xF0, "fr1f").b(0xA2, FN_RDFR).abs(0x20, RL.TO9)
    else:
        a.label("fr1e").abs(0xAD, D1F).br(0xF0, "fr1f").abs(0x20, "d1fr")
    a.label("fr1f").abs(0xAD, MANF).br(0xF0, "fr1g")
    if mfrost:                          # (owner 2026-12-13: the frost Manhandla's frame, bank 9's FMFR)
        a.b(0xA2, FN_FMFR).abs(0x20, RL.TO9)
    else:
        a.abs(0x20, {"grey": "gmfr", "rose": "rmfr"}.get(var["manhandla"], "mfr"))
    a.label("fr1g")
    if plum or adark:
        a.abs(0xAD, AQF).br(0xF0, "fr1h").abs(0x20, "afr" if plum else "dafr")
    if agold:                           # (owner 2026-12-11: the gold Aquamentus' frame, bank 9's GAFR)
        a.abs(0xAD, GQF).br(0xF0, "fr1h").b(0xA2, FN_GAFR).abs(0x20, RL.TO9)
    if rose:
        a.abs(0xAD, ROF).br(0xF0, "fr1h").abs(0x20, "rofr")
    a.label("fr1h")
    if gjade:
        a.abs(0xAD, GJF).br(0xF0, "fr1i").abs(0x20, "gfr")
    a.label("fr1i")
    if FRF is not None and FRF != DIGF:     # (DIGF's: fr1d's DFR is the frost frame then)
        a.abs(0xAD, FRF).br(0xF0, "fr1j").abs(0x20, "frfr")
    a.label("fr1j")
    if fg:                              # (owner 2026-12-08: the frost Gleeok's frame, bank 9's FGFR)
        a.abs(0xAD, GLF).br(0xF0, "fr1m").b(0xA2, FN_FGFR).abs(0x20, RL.TO9)
        a.label("fr1m")
    if pjade:
        a.abs(0xAD, PATF).b(0xC9, 0x03).br(0xD0, "fr1k")
        _pj(a, "fr1k", pj)
        a.abs(0x20, "jpfr")
    a.label("fr1k")
    if prose:                           # (owner 2026-12-10: the Pink Devil Patra's frame, bank 9's PRFR)
        a.abs(0xAD, PATF).b(0xC9, 0x03).br(0xD0, "fr1n")
        # (owner 2026-12-13: always - its own Patra's room or not, PRFR's gone path: Link out mid-dark, the lights back)
        a.b(0xA2, FN_PRFR).abs(0x20, RL.TO9)
        a.label("fr1n")
    if grose:                           # (owner 2026-12-10: the Pink Devil Gohma's frame, bank 9's PGFR)
        a.abs(0xAD, PTIME).br(0x10, "fr1o").b(0xA2, FN_PGFR).abs(0x20, RL.TO9)
        a.label("fr1o")
    if dplum:
        a.abs(0xAD, DODF).br(0xF0, "fr1l").abs(0x20, "pdfr")
    if var["dodongo"] == "rose":        # (owner 2026-12-11: the rose Dodongo's frame, bank 9's DDFR)
        a.abs(0xAD, DODF).br(0xF0, "fr1l").b(0xA2, FN_DDFR).abs(0x20, RL.TO9)
    a.label("fr1l")
    # (owner 2026-12-11, stats: the Darkernut Pols Voices' frame, bank 9's PVFR, while the arrow's case is off)
    a.abs(0xAD, EN.POLS_ARROW).b(0xC9, EN.POLS).br(0xF0, "fr1q").b(0xA2, EN.FN_PVFR).abs(0x20, RL.TO9)
    a.label("fr1q")
    from . import omb as OB
    omb = bool(OB.LAST)                 # (owner 2026-12-12: the old man boss's seed - his frame, bank 9's OMFR)
    if omb:
        a.abs(0xAD, OB.OMBF).br(0xF0, "fr1r").b(0xA2, OB.FN_OMFR).abs(0x20, RL.TO9)
        a.label("fr1r")
    if var["gleeok"] == "firebat":
        from . import relics as RL
        a.abs(0xAD, FBF).b(0xC9, 0x02).br(0x90, "fr2").b(0xA2, FN_FBFR).abs(0x20, RL.TO9)   # (bank 9's FBFR)
    a.label("fr2").abs(0xAD, STUN).abs(0x0D, G.GFLAG).abs(0x0D, DIGF).abs(0x0D, D1F).abs(0x0D, MANF)
    if omb:
        a.abs(0x0D, OB.OMBF)
    if plum or adark:
        a.abs(0x0D, AQF)
    if agold:
        a.abs(0x0D, GQF)
    if rose:
        a.abs(0x0D, ROF)
    if dplum or var["dodongo"] == "rose":
        a.abs(0x0D, DODF)
    if gjade:
        a.abs(0x0D, GJF)
    if var["gleeok"] in ("firebat", "frost"):     # (GLF is FBF)
        a.abs(0x0D, FBF)
    if FRF is not None and FRF != DIGF and not plum and not adark:
        a.abs(0x0D, FRF)
    a.br(0xD0, "fr3")
    a.abs(0xAD, EN.POLS_ARROW).b(0xC9, EN.POLS).br(0xD0, "fr3")     # (owner 2026-12-11: Darkernut Pols Voices)
    if grose:                           # (the Pink Devil Gohma's fight: PTIME bit 7)
        a.abs(0xAD, PTIME).br(0x30, "fr3")
    pkeep = pj + pr
    if pkeep:                           # (the jade Patra's fight, the Pink Devil's: PATF 3)
        a.abs(0xAD, PATF).b(0xC9, 0x03).br(0xD0, "fr3p")
        if len(pkeep) == 1:
            a.abs(0xAD, 0x0350).b(0xC9, pkeep[0]).br(0xF0, "fr3")
        else:
            a.br(0xF0, "fr3")
        a.label("fr3p")
    for k, v in enumerate(FRAME_WRAM_BYTES + (0xA9,)):
        a.b(0xA9, v).abs(0x8D, FRAME_WRAM + k)
    a.label("fr3").b(0x60)
    # ARM: WRAM $6E1D's start a JMP to FRAME's stub (nothing a frame otherwise)
    _arm_code(a)
    G.code8(a, rom, src, lanmola, helper, groups, standin)
    # GOR (the charging slot's update, ESLOT): RES 1 the charge has it (its own update skipped), 0 its own
    a.label("gor8").b(0xA9, 0x00).abs(0x8D, RES).abs(0xAE, ESLOT)
    a.abs(0xAD, 0x066C).b(0x15, 0x3D).br(0xD0, "g_r")                       # (the clock / stunned: still)
    a.abs(0xAD, CTIME).br(0xD0, "g_mv")
    a.abs(0xAD, CHG).br(0xF0, "g_n").b(0xC9, 0x01).br(0xD0, "g_dc")
    a.b(0xB5, 0x70, 0x29, 0x0F).br(0xD0, "g_n").b(0xB5, 0x84, 0x29, 0x0F, 0xC9, 0x0D).br(0xD0, "g_n")   # (a square)
    a.label("g_dc").abs(0xCE, CHG).br(0xD0, "g_n")
    a.b(0xA5, 0x70, 0x38, 0xF5, 0x70).br(0xB0, "g_a1").b(0x49, 0xFF, 0x69, 0x01)
    a.label("g_a1").b(0x85, 0x00)
    a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).br(0xB0, "g_a2").b(0x49, 0xFF, 0x69, 0x01)
    a.label("g_a2").b(0xC5, 0x00).br(0x90, "g_h")
    a.b(0xA0, 0x04, 0xA5, 0x84, 0xD5, 0x84).br(0xB0, "g_s").b(0xA0, 0x08).br(0xD0, "g_s")
    a.label("g_h").b(0xA0, 0x01, 0xA5, 0x70, 0xD5, 0x70).br(0xB0, "g_s").b(0xA0, 0x02)
    a.label("g_s").b(0x94, 0x98, 0xA9, CHARGE_MAX).abs(0x8D, CTIME)
    a.label("g_r").b(0xA9, 0x01).abs(0x8D, RES)
    a.label("g_n").b(0x60)
    a.label("g_mv").abs(0x20, "g_st").abs(0xAD, CTIME).br(0xF0, "g_r").abs(0x20, "g_st")
    a.abs(0xAD, CTIME).b(0xC9, 0x02).br(0x90, "g_r").abs(0xCE, CTIME).br(0xB0, "g_r")
    # one pixel; first: time up, the room's edge, 16 px past Link or a wall ahead end it
    a.label("g_st").abs(0xAD, CTIME).b(0xC9, 0x01).br(0xF0, "g_end")
    a.b(0xB5, 0x98, 0x4A).br(0x90, "g_nr")                                          # right
    a.b(0xB5, 0x70, 0xC9, 0xD0).br(0xB0, "g_end").b(0x38, 0xE5, 0x70).br(0x90, "g_t")
    a.b(0xC9, 0x10).br(0xB0, "g_end").br(0x90, "g_t")
    a.label("g_nr").b(0x4A).br(0x90, "g_nl")                                         # left
    a.b(0xB5, 0x70, 0xC9, 0x21).br(0x90, "g_end").b(0xA5, 0x70, 0x38, 0xF5, 0x70).br(0x90, "g_t")
    a.b(0xC9, 0x10).br(0xB0, "g_end").br(0x90, "g_t")
    a.label("g_nl").b(0x4A).br(0x90, "g_nd")                                         # down
    a.b(0xB5, 0x84, 0xC9, 0xBD).br(0xB0, "g_end").b(0x38, 0xE5, 0x84).br(0x90, "g_t")
    a.b(0xC9, 0x10).br(0xB0, "g_end").br(0x90, "g_t")
    a.label("g_nd").b(0xB5, 0x84, 0xC9, 0x5E).br(0x90, "g_end")                     # up
    a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).br(0x90, "g_t").b(0xC9, 0x10).br(0xB0, "g_end")
    a.label("g_t").b(0xB5, 0x98, 0x85, 0x0F).abs(0x20, TILE_AT).abs(0xCD, 0x034A).br(0xB0, "g_end")
    a.b(0xB5, 0x98, 0x4A).br(0x90, "g_m1").b(0xF6, 0x70, 0x60)
    a.label("g_m1").b(0x4A).br(0x90, "g_m2").b(0xD6, 0x70, 0x60)
    a.label("g_m2").b(0x4A).br(0x90, "g_m3").b(0xF6, 0x84, 0x60)
    a.label("g_m3").b(0xD6, 0x84, 0x60)
    # the end: back onto the square it last passed, so its own walk goes on
    a.label("g_end").b(0xA9, 0x00).abs(0x8D, CTIME).abs(0x8D, CSLOT)
    a.b(0xB5, 0x98, 0x4A).br(0x90, "e_1").b(0xB5, 0x70, 0x29, 0xF0, 0x95, 0x70, 0x60)              # right
    a.label("e_1").b(0x4A).br(0x90, "e_2").b(0xB5, 0x70, 0x18, 0x69, 0x0F, 0x29, 0xF0, 0x95, 0x70, 0x60)  # left
    a.label("e_2").b(0x4A).br(0x90, "e_3").b(0xB5, 0x84, 0x38, 0xE9, 0x0D, 0x29, 0xF0, 0x18, 0x69, 0x0D)  # down
    a.b(0x95, 0x84, 0x60)
    a.label("e_3").b(0xB5, 0x84, 0x18, 0x69, 0x02, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x95, 0x84, 0x60)     # up
    return a


def _purple_code(a) -> None:
    """PURPLE: the purple Gohma's colors to sprite palette 3 (once a frame; not with Ganon; X kept): bank 8's, and
    bank 9's own copy (the firebat Gleeok's)."""
    from . import ganon as G
    a.label("purple").abs(0xAD, G.GFLAG).br(0xD0, "pu_r").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "pu_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + PURPLE_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("pu_r").b(0x60)


def _aim_code(a) -> None:
    """BAIM (a bat X at $04 / $05, straight at Link: BAT_SPEED, state 1), BDIV, B15, BABS: bank 8's, and bank 9's
    own copy (the firebat Gleeok's)."""
    a.label("baim").b(0xA5, 0x04, 0x95, 0x70, 0xA5, 0x05, 0x95, 0x84)
    a.b(0xA9, 0x00).abs(0x9D, 0x0451).abs(0x9D, 0x045E)
    # dx = Link x - x, dy = Link y - y (signed: $06 / $07 the magnitudes, $08 bit 0 x < 0, bit 1 y < 0)
    a.b(0xA9, 0x00, 0x85, 0x08, 0xA5, 0x70, 0x38, 0xF5, 0x70).br(0xB0, "bs_x").b(0x49, 0xFF, 0x69, 0x01, 0xE6, 0x08)
    a.label("bs_x").b(0x85, 0x06, 0xA5, 0x84, 0x38, 0xF5, 0x84).br(0xB0, "bs_y").b(0x49, 0xFF, 0x69, 0x01, 0xA4, 0x08)
    a.b(0xC8, 0xC8, 0x84, 0x08)
    a.label("bs_y").b(0x85, 0x07)
    # the longer one: BAT_SPEED; the other: its share (d << 8 / m, then * 1.5)
    a.b(0xA5, 0x06, 0xC5, 0x07).br(0xB0, "bs_xm")
    a.b(0xA5, 0x07, 0x85, 0x0A, 0xA5, 0x06).abs(0x20, "bdiv")                       # y the longer
    a.abs(0x20, "b15").abs(0x9D, 0x041F).b(0x98).abs(0x9D, 0x0412)
    a.b(0xA9, BAT_SPEED & 0xFF).abs(0x9D, 0x0444).b(0xA9, BAT_SPEED >> 8).abs(0x9D, 0x0437).abs(0x4C, "bs_sg")
    a.label("bs_xm").b(0xA5, 0x06).br(0xD0, "bs_xn").b(0xE6, 0x06)
    a.label("bs_xn").b(0xA5, 0x06, 0x85, 0x0A, 0xA5, 0x07).abs(0x20, "bdiv")         # x the longer
    a.abs(0x20, "b15").abs(0x9D, 0x0444).b(0x98).abs(0x9D, 0x0437)
    a.b(0xA9, BAT_SPEED & 0xFF).abs(0x9D, 0x041F).b(0xA9, BAT_SPEED >> 8).abs(0x9D, 0x0412)
    # signs
    a.label("bs_sg").b(0xA5, 0x08, 0x4A).br(0x90, "bs_sy")
    a.b(0xA9, 0x00, 0x38).abs(0xFD, 0x041F).abs(0x9D, 0x041F).b(0xA9, 0x00).abs(0xFD, 0x0412).abs(0x9D, 0x0412)
    a.label("bs_sy").b(0xA5, 0x08, 0x29, 0x02).br(0xF0, "bs_st")
    a.b(0xA9, 0x00, 0x38).abs(0xFD, 0x0444).abs(0x9D, 0x0444).b(0xA9, 0x00).abs(0xFD, 0x0437).abs(0x9D, 0x0437)
    a.label("bs_st").b(0xA9, 0x01, 0x95, 0xAC, 0x60)
    # BDIV: A (the shorter, s) << 8 / $0A (the longer, m, not 0): A the quotient (s = m: $FF)
    a.label("bdiv").b(0xC5, 0x0A).br(0x90, "bd_0").b(0xA9, 0xFF, 0x60)
    a.label("bd_0").b(0x85, 0x0C, 0xA9, 0x00, 0x85, 0x0D, 0xA0, 0x08)             # $0C the remainder, $0D q
    a.label("bd_l").b(0x06, 0x0D, 0x06, 0x0C).br(0xB0, "bd_s").b(0xA5, 0x0C, 0xC5, 0x0A).br(0x90, "bd_n")
    a.label("bd_s").b(0xA5, 0x0C, 0x38, 0xE5, 0x0A, 0x85, 0x0C, 0xE6, 0x0D)
    a.label("bd_n").b(0x88).br(0xD0, "bd_l").b(0xA5, 0x0D, 0x60)
    # B15: A (low) * 1.5 -> A low, Y high (the quotient at most 256: the result at most $180)
    a.label("b15").b(0x85, 0x0E, 0x4A, 0x18, 0x65, 0x0E, 0x08, 0xA0, 0x00, 0x28).br(0x90, "b15r").b(0xC8)
    a.label("b15r").b(0x60)
    a.label("babs").br(0xB0, "bab_r").b(0x49, 0xFF, 0x69, 0x01)
    a.label("bab_r").b(0x60)


def _lite_code(a) -> None:
    """LITE and DPAL (bank 8's; bank 9's own copy)."""
    from . import ganon as G
    a.label("lite").b(0xA4, 0xEB).abs(0xB9, ROOM_D).br(0x30, "lt_e")                     # (his room: $3E, D's
    a.abs(0xB9, ROOM_C).b(0x29, 0x3F, 0xC9, G.GANON).br(0xF0, "lt_0")                    #  bit 7 clear)
    a.label("lt_e").abs(0xB9, ROOM_E).br(0x10, "lt_0")
    a.b(0xA9, D1_DARK).br(0xD0, "dpal")
    a.label("lt_0").b(0xA9, 0x00)
    a.label("dpal").b(0x0A, 0x0A, 0x0A, 0x85, 0x0E, 0x8A, 0x48).abs(0xAE, BUF)
    a.b(0xA9, 0x3F).abs(0x9D, BUF + 1).b(0xA9, 0x08).abs(0x9D, BUF + 2).abs(0x9D, BUF + 3)
    a.b(0xA4, 0x0E, 0xA9, 0x08, 0x85, 0x0F)
    a.label("dp_l").abs(0xB9, FADE).abs(0x9D, BUF + 4).b(0xE8, 0xC8, 0xC6, 0x0F).br(0xD0, "dp_l")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 4).b(0xE8, 0xE8, 0xE8).abs(0x8E, BUF).b(0x68, 0xAA, 0x60)


def _arm_code(a) -> None:
    a.label("arm").b(0xA9, 0x4C).abs(0x8D, FRAME_WRAM).b(0xA9, FRAME_STUB & 0xFF).abs(0x8D, FRAME_WRAM + 1)
    a.b(0xA9, FRAME_STUB >> 8).abs(0x8D, FRAME_WRAM + 2).b(0x60)


def _gman8(a) -> None:
    """GMFR (the armed play frame, MANF; the bone grey Manhandla): its parts' masks (bombs), no part left: off; the
    clock: nothing; a volley's next bomb each GM_GAP frames; MPREV out: a volley (one bomb each head on: its parts
    less the center), the first on Link's square at once."""
    a.label("gmfr").b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("gm_l").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "gm_n").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04B2).b(0x09, BOMB_BIT).abs(0x99, 0x04B2)
    a.label("gm_n").b(0x88).br(0xD0, "gm_l").b(0xA5, 0x0E).br(0xD0, "gm_on").abs(0x8D, MANF).b(0x60)
    a.label("gm_on").abs(0xAD, 0x066C).br(0xD0, "gm_r").abs(0xAD, MBITE).br(0xF0, "gm_t")
    a.abs(0xCE, MIMM).br(0xD0, "gm_r").b(0xA9, GM_GAP).abs(0x8D, MIMM).abs(0xCE, MBITE)
    a.b(0xA5, 0x1A, 0x29, 0x70, 0x18, 0x69, 0x30, 0x85, 0x02)                       # a random square: x $30-$A0
    a.b(0xA5, 0x1B, 0x29, 0x70, 0x18, 0x69, 0x5D, 0xC9, 0xBE).br(0x90, "gm_y").b(0xE9, 0x40)
    a.label("gm_y").b(0x85, 0x03).abs(0x4C, "rb")   #  y $5D-$BD
    a.label("gm_t").abs(0xCE, MPREV).br(0xD0, "gm_r")
    a.b(0xA5, 0x18, 0x29, 0x03, 0xA8).abs(0xB9, "dtimes").abs(0x8D, MPREV)
    a.b(0xA6, 0x0E, 0xCA, 0xCA).br(0x30, "gm_r").abs(0x8E, MBITE).b(0xA9, GM_GAP).abs(0x8D, MIMM)   # (heads - 1 more)
    a.b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x85, 0x02)                     # Link's square: x
    a.b(0xA5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x85, 0x03).abs(0x4C, "rb")   # and y
    a.label("gm_r").b(0x60)


def _fbhp8(a) -> None:
    """(owner 2026-12-08: bank 9's now, FBGHP - bank 8 full) FN_GHP for the firebat Gleeok (X the slot; RES $A0 the
    init's, $60 a neck's death): FBON at the init (the first head
    FB_HP1); at a neck's death (FBF on), not the last and FB_PHASES not yet: FBDARK, the gate's answer $FF (bank 4: on
    at $A784, the head kept); else the next head FB_HP2."""
    from . import enemies as EN
    a.abs(0xAD, RES).b(0xC9, 0xA0).br(0xD0, "fb_nk")
    a.abs(0xAD, EN.GFLAG).br(0xD0, "fb_on").abs(0x20, "blvl").b(0xC9, SC.lv("gleeok", FB_AT)).br(0xB0, "fb_on")
    a.abs(0xAD, SWORD).b(0xC9, 0x03).br(0xF0, "fb_on")
    a.b(0xA9, 0x00).abs(0x8D, FBF).abs(0x4C, "gp_v")
    a.label("fb_on").b(0xA9, 0x01).abs(0x8D, FBF).b(0xA9, 0x00).abs(0x8D, FBN).b(0xA5, 0xEB).abs(0x8D, FBR)
    a.abs(0x20, "purple").b(0xA9, SC.hp(0x42, FB_HP1)).abs(0x8D, FBQ).abs(0x4C, "gp_s")   # (plum: not with Ganon)
    a.label("fb_nk").abs(0xAD, FBF).br(0xD0, "fb_n1").abs(0x4C, "gp_v")
    a.label("fb_n1").abs(0xAD, FBN).b(0xC9, FB_PHASES).br(0xB0, "fb_l")
    a.abs(0xAD, DEAD_NECKS).b(0x85, 0x0E, 0xA0, 0x01)                         # (Y: the necks dead, this one too)
    a.label("fb_c").b(0x46, 0x0E).br(0x90, "fb_c0").b(0xC8)
    a.label("fb_c0").b(0xA5, 0x0E).br(0xD0, "fb_c").b(0x84, 0x0E)
    a.abs(0xAD, 0x0350).b(0x38, 0xE9, 0x41, 0xC5, 0x0E).br(0xF0, "fb_l").br(0x90, "fb_l")   # (the last head)
    a.b(0xA9, 0x03).abs(0x8D, FBF).abs(0xAD, NECK_IX).abs(0x8D, FBI).abs(0x20, "arm")   # (3: the dark next frame;
    a.abs(0xAD, FBQ).abs(0x4C, "gp_s")                                                   #  the game's cut goes on)
    a.label("fb_l").b(0xA9, SC.hp(0x42, FB_HP2)).abs(0x8D, FBQ).abs(0x4C, "gp_s")


def _fbat8(a, rom) -> None:
    """The firebat Gleeok's bank 9 code: FBDARK (FBFR's, FBF 3: the cut a frame before), FBFR (the armed play frame, FBF 2), FBU (FN_FBU: BAT
    states 4 its dark's bats, 5 the ghost), FBS (FN_FBS: a head's bat at Link)."""
    from .relics import BSTONE, STONE_BIT
    hf = _wram(rom, FRAMES + GLEE_HEAD + 1)
    stone = lambda br, lab: a.abs(0xAD, BSTONE).b(0x29, STONE_BIT["stone of gleeok"]).br(br, lab)
    # FBDARK: the Gleeok hidden (slot 1 a still BAT, its type FBP); its flying heads off (x, y in MDIR, ZMARK: no
    # Moblin nor Gel in its room) and every other object gone; the necks' sprites off; the ghost in slot 11; the dark.
    # (Slots 2-6 stay empty: the necks keep their segments in their arrays $0412-$047E - a bat's flight's there.)
    a.label("fbdark").b(0xA9, 0x02).abs(0x8D, FBF).b(0xA9, 0x00).abs(0x8D, FBH).b(0xA9, FB_BATS).abs(0x8D, FBS)
    a.abs(0xAD, KILLS).abs(0x8D, FBK)
    a.abs(0xAD, 0x0350).abs(0x8D, FBP).b(0xA9, BAT).abs(0x8D, 0x0350).b(0xA9, 0x03, 0x85, 0xAD)
    a.abs(0xAD, FBI).b(0x18, 0x69, 0x07, 0x85, 0x0F, 0xA0, 0x0B)                         # (the cut one's: $0F)
    a.label("fd_l").b(0xA9, 0x00).abs(0x99, MDIR).b(0xC4, 0x0F).br(0xF0, "fd_z").abs(0xB9, 0x034F).b(0xC9, GLEE_HEAD)
    a.br(0xD0, "fd_z")
    a.abs(0xB9, 0x0070).abs(0x99, MDIR).abs(0xB9, 0x0084).abs(0x99, ZMARK)
    a.label("fd_z").b(0xA9, 0x00).abs(0x99, 0x034F).b(0x88, 0xC0, 0x02).br(0xB0, "fd_l")
    a.b(0xA0, 0x00, 0xA9, 0xF8)                                                               # (the necks' sprites)
    a.label("fd_o").abs(0x99, 0x0200).abs(0x99, 0x0204).abs(0x99, 0x0220).abs(0x99, 0x0224)
    a.b(0xC8, 0xC8, 0xC8, 0xC8, 0xC8, 0xC8, 0xC8, 0xC8, 0xC0, 0x20).br(0xD0, "fd_o")
    a.b(0xA9, D1_DARK).abs(0x20, "dpal").abs(0x20, "arm")
    stone(0xF0, "fd_g0").b(0x60)                                              # (the Stone: no ghost)
    # the ghost's spot: x $30-$AF, y $68-$A7 (on 8s); near Link, the other side
    a.label("fd_g0").b(0xA5, 0x18, 0x29, 0x7F, 0x18, 0x69, 0x30, 0x29, 0xF8).abs(0x8D, FBX)
    a.b(0xA5, 0x19, 0x29, 0x3F, 0x18, 0x69, 0x68, 0x29, 0xF8).abs(0x8D, FBY)
    a.abs(0xAD, FBX).b(0x38, 0xE5, 0x70).abs(0x20, "babs").b(0xC9, 0x30).br(0xB0, "fd_g")
    a.abs(0xAD, FBY).b(0x38, 0xE5, 0x84).abs(0x20, "babs").b(0xC9, 0x30).br(0xB0, "fd_g")
    a.b(0xA9, 0xE0, 0x38).abs(0xED, FBX).abs(0x8D, FBX)
    a.label("fd_g").b(0xA2, 0x0B, 0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x05, 0x95, 0xAC)
    a.abs(0xAD, FBX).b(0x95, 0x70).abs(0xAD, FBY).b(0x95, 0x84).b(0xA9, 0xFF).abs(0x9D, 0x04B2)
    a.b(0xA9, 0xF0).abs(0x9D, 0x0485).b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x60)
    # FBSP (Y an empty slot 7-10): a bat of the dark from the room's edge (side FBS & 3, along it at random) at the
    # ghost (the Stone: at Link), waiting 24-48 frames (KMARK: no Keese in its room)
    a.label("fbsp").b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0405)
    a.abs(0xAD, FBS).b(0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x65, 0x1A, 0x29, 0x7F, 0x18, 0x69, 0x30, 0x85, 0x04, 0x85, 0x05)
    a.b(0xA5, 0x05, 0x29, 0x3F, 0x18, 0x69, 0x68, 0x85, 0x05)
    # (owner 2026-12-12: from further off) FBS & 2 its pair of sides (top / bottom, left / right), the one farther
    # from the ghost
    a.abs(0xAD, FBS).b(0x29, 0x02).br(0xD0, "fp_h").abs(0xAD, FBY).b(0xC9, 0x95, 0xA9, 0x00).br(0xF0, "fp_s")
    a.label("fp_h").abs(0xAD, FBX).b(0xC9, 0x78, 0xA9, 0x01)
    a.label("fp_s").b(0x2A, 0x49, 0x01).br(0xD0, "fp_e1").b(0xA9, 0x5D, 0x85, 0x05).br(0xD0, "fp_a")
    a.label("fp_e1").b(0xC9, 0x01).br(0xD0, "fp_e2").b(0xA9, 0xCD, 0x85, 0x05).br(0xD0, "fp_a")
    a.label("fp_e2").b(0xC9, 0x02).br(0xD0, "fp_e3").b(0xA9, 0x20, 0x85, 0x04).br(0xD0, "fp_a")
    a.label("fp_e3").b(0xA9, 0xD0, 0x85, 0x04)
    a.label("fp_a").b(0xA5, 0x70, 0x48, 0xA5, 0x84, 0x48)
    stone(0xD0, "fp_l").abs(0xAD, FBX).b(0x85, 0x70).abs(0xAD, FBY).b(0x85, 0x84)   # (BAIM's aim, the ghost in
    a.label("fp_l").abs(0x20, "baim").b(0x68, 0x85, 0x84, 0x68, 0x85, 0x70)        #  Link's place)
    for hi, lo in ((0x0412, 0x041F), (0x0437, 0x0444)):                          # (owner 2026-12-12: half speed)
        a.abs(0xBD, hi).b(0xC9, 0x80, 0x6A).abs(0x9D, hi).abs(0x7E, lo)
    a.abs(0xAD, FBS).b(0x29, 0x03, 0x0A, 0x0A, 0x0A, 0x18, 0x69, FB_WAIT).abs(0x9D, KMARK)
    a.b(0xA9, 0x04, 0x95, 0xAC).abs(0xCE, FBS).b(0x60)
    # FBFR: Link gone: off; the kills pinned; a bat more (FBS left, a slot 7-10 free); a flame at the ghost burnt out
    # (FBH); FB_REACH: back, the head kept; no bat nor flame left, none to make: back, the head off
    a.label("fbfr").b(0xA5, 0xEB).abs(0xCD, FBR).br(0xF0, "fq_in").b(0xA9, 0x00).abs(0x8D, FBF).b(0x60)
    a.label("fq_in").abs(0xAD, FBF).b(0xC9, 0x03).br(0xD0, "fq_go").abs(0x4C, "fbdark")
    a.label("fq_go").abs(0xAD, FBK).abs(0x8D, KILLS).abs(0xAD, FBS).br(0xF0, "fq_s")
    a.b(0xA0, 0x0B)
    a.label("fq_f").b(0x88, 0xC0, 0x07).br(0x90, "fq_s").abs(0xB9, 0x034F).br(0xD0, "fq_f").abs(0x20, "fbsp")
    a.label("fq_s").abs(0xAD, FBS).b(0x85, 0x0E, 0xA0, 0x0B)
    a.label("fq_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "fq_n").abs(0xB9, 0x00AC).b(0xC9, 0x04).br(0xF0, "fq_c")
    a.b(0xC9, 0x02).br(0xD0, "fq_n")
    stone(0xD0, "fq_c")
    a.abs(0xB9, 0x0070).b(0x38).abs(0xED, FBX).abs(0x20, "babs").b(0xC9, FB_NEAR).br(0xB0, "fq_c")
    a.abs(0xB9, 0x0084).b(0x38).abs(0xED, FBY).abs(0x20, "babs").b(0xC9, FB_NEAR).br(0xB0, "fq_c")
    a.b(0xA9, 0x00).abs(0x99, 0x034F).abs(0xEE, FBH).br(0xD0, "fq_n")
    a.label("fq_c").b(0xE6, 0x0E)
    a.label("fq_n").b(0x88).br(0xD0, "fq_l")
    a.abs(0xAD, FBH).b(0xC9, FB_REACH).br(0xB0, "fq_ok").b(0xA5, 0x0E).br(0xF0, "fq_no").b(0x60)
    # FBACK: slots 2-11 cleared, the flying heads again (MDIR: their x, 0 none), the Gleeok again, the lights
    a.label("fback").b(0xA0, 0x0B)
    a.label("fb_bl").b(0xA9, 0x00).abs(0x99, 0x034F).abs(0xB9, MDIR).br(0xF0, "fb_bn").abs(0x99, 0x0070)
    a.abs(0xB9, ZMARK).abs(0x99, 0x0084).b(0xA9, GLEE_HEAD).abs(0x99, 0x034F).b(0xA9, 0xFF).abs(0x99, 0x0492)
    a.b(0xA9, 0x00).abs(0x99, 0x00AC).abs(0x99, 0x0437).abs(0x99, 0x0444).abs(0x99, 0x0405)
    a.label("fb_bn").b(0x88, 0xC0, 0x02).br(0xB0, "fb_bl")
    a.abs(0xAD, FBP).abs(0x8D, 0x0350).b(0xA9, 0x00, 0x85, 0xAD, 0xA9, 0x01).abs(0x8D, FBF).abs(0xEE, FBN)
    a.abs(0x4C, "lite")
    a.label("fq_ok").abs(0x20, "fback").abs(0xAD, FBQ).abs(0x8D, 0x0485 + 5)
    a.abs(0xAC, FBI).abs(0xB9, NECK_BIT).b(0x49, 0xFF).abs(0x2D, DEAD_NECKS).abs(0x8D, DEAD_NECKS).b(0x60)   # (its neck
                                                                                                          #  back)
    a.label("fq_no").abs(0x20, "fback")
    stone(0xD0, "fn_s")                                                     # (the Stone: no flying head)
    a.abs(0xAD, FBI).b(0x18, 0x69, 0x07, 0xAA, 0xA9, 0xFF).abs(0x9D, 0x0492).abs(0xAD, FBX).b(0x95, 0x70)
    a.abs(0xAD, FBY).b(0x95, 0x84, 0xA9, GLEE_HEAD).abs(0x9D, 0x034F)
    a.label("fn_s").abs(0xAD, FBI).b(0x0A, 0x0A, 0x0A, 0xA8, 0xA9, 0xF8).abs(0x99, 0x0200).abs(0x99, 0x0220)
    a.abs(0xAC, FBI).abs(0xB9, NECK_BIT).abs(0x0D, DEAD_NECKS).abs(0x8D, DEAD_NECKS)
    a.b(0xA9, SC.hp(0x42, FB_HP2)).abs(0x8D, FBQ).abs(0x8D, 0x0485 + 5).b(0x60)
    # FBU (FN_FBU, the gate's argument the slot): 4 a bat of the dark - the clock: still; flying, out of the room
    # gone; at the ghost or at Link a flame (no weapon's checks); drawn as the Keese, weapons and Link checked; 5 the
    # ghost: drawn as the flying head, checked (every weapon clinks)
    a.label("fbu").b(0xBA).abs(0xBD, 0x0106).b(0xAA)
    # (the init's - InitObject, its first frame: the type's health $F0, no weapon's checks - undone: weapons checked,
    # a bat 1 health, nothing resisted; the ghost every weapon resisted)
    a.abs(0xBD, 0x04BF).b(0x29, 0xDF).abs(0x9D, 0x04BF).b(0xB5, 0xAC, 0xC9, 0x05).br(0xD0, "fu_4")
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2).abs(0x4C, "fu_g")
    a.label("fu_4").b(0xA9, 0x00).abs(0x9D, 0x04B2).abs(0xBD, 0x0485).b(0xC9, 0xF0).br(0xD0, "fu_5")
    a.b(0xA9, FB_BHP).abs(0x9D, 0x0485)
    a.label("fu_5").abs(0xAD, 0x066C).br(0xD0, "fu_dj").abs(0xBD, KMARK).br(0xF0, "fu_m").abs(0xDE, KMARK)   # (waiting)
    a.br(0xF0, "fu_m")
    a.label("fu_dj").abs(0x4C, "fu_d")
    a.label("fu_m")
    a.abs(0xBD, 0x0451).b(0x18).abs(0x7D, 0x041F).abs(0x9D, 0x0451).b(0xB5, 0x70).abs(0x7D, 0x0412).b(0x95, 0x70)
    a.b(0xC9, 0x08).br(0x90, "fu_xx").b(0xC9, 0xF1).br(0xB0, "fu_xx")
    a.abs(0xBD, 0x045E).b(0x18).abs(0x7D, 0x0444).abs(0x9D, 0x045E).b(0xB5, 0x84).abs(0x7D, 0x0437).b(0x95, 0x84)
    a.b(0xC9, 0x3E).br(0x90, "fu_xx").b(0xC9, 0xE0).br(0xB0, "fu_xx")
    a.br(0x90, "fu_in")
    a.label("fu_xx").abs(0x4C, "fu_x")
    a.label("fu_in")
    a.b(0xB5, 0x70, 0x38).abs(0xED, FBX).abs(0x20, "babs").b(0xC9, FB_NEAR).br(0xB0, "fu_l")
    a.b(0xB5, 0x84, 0x38).abs(0xED, FBY).abs(0x20, "babs").b(0xC9, FB_NEAR).br(0x90, "fu_f")
    a.label("fu_l").b(0xB5, 0x84, 0x38, 0xE5, 0x84).abs(0x20, "babs").b(0xC9, 0x0A).br(0xB0, "fu_d")
    a.b(0xB5, 0x70, 0x38, 0xE5, 0x70).abs(0x20, "babs").b(0xC9, 0x0A).br(0xB0, "fu_d")
    a.label("fu_f").b(0xA9, 0x02, 0x95, 0xAC, 0xA9, FLAME_T, 0x95, 0x28).abs(0xBD, 0x04BF).b(0x09, 0x20)
    a.abs(0x9D, 0x04BF).b(0x60)
    a.label("fu_d").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA5, 0x15, 0x4A, 0x4A, 0x4A, 0x29, 0x01).abs(0x20, 0x77DB)
    a.label("fu_c").b(0x8A, 0x09, 0x80, 0xBA).abs(0x9D, 0x0106).b(0x60)     # (the answer: the slot + $80 - bank 4's
                                                                            #  stub checks it, bank 4 in: Link's harm)
    a.label("fu_x").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)
    a.label("fu_g").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988).b(0xA9, (hf - KEESE_FRAME) & 0xFF)
    a.abs(0x20, 0x77DB).abs(0x4C, "fu_c")   # (the flying head's draw: its right half the left mirrored)
    # FBS (FN_FBS: a head's shot, the gate's argument the head's slot): a bat from it at Link, in a slot 7-11 (2-6
    # hold the necks' segments: a bat's flight's arrays are theirs)
    a.label("fbs").b(0xBA).abs(0xBC, 0x0106).b(0x84, 0x0D, 0xA0, 0x0C)
    a.label("fs_f").b(0x88, 0xC0, 0x07).br(0x90, "fs_r").abs(0xB9, 0x034F).br(0xD0, "fs_f")
    a.b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0405).b(0xA4, 0x0D)
    a.abs(0xB9, 0x0070).b(0x85, 0x04).abs(0xB9, 0x0084).b(0x85, 0x05).abs(0x4C, "baim")
    a.label("fs_r").b(0x60)


def fb9(org, rom) -> Asm:
    """The firebat Gleeok's bank 9 code (relics.extend9: the argument and the answer at $0106 + S): FBFR, FBU, FBS
    and their own BAIM, LITE, ARM."""
    a = Asm(org)
    _fbat8(a, rom)
    _aim_code(a)
    _lite_code(a)
    _arm_code(a)
    # FBGHP (FN_GHP, the argument the slot; owner 2026-12-08: bank 9, bank 8 full): the heads' health
    a.label("fbghp").b(0xBA).abs(0xBD, 0x0106).b(0xAA).abs(0xAD, RES).b(0xC9, 0xA0).br(0xD0, "gp_x").b(0xE8)
    a.label("gp_x")
    _fbhp8(a)
    a.label("gp_v").abs(0xAD, RES)
    a.label("gp_s").abs(0x9D, 0x0485).b(0x60)
    lvl_code(a)
    _purple_code(a)
    return a


def fg9(org, rom, var) -> Asm:
    """(owner 2026-12-08) The frost family's bank 9 code (relics.extend9: the argument and the answer at $0106 + S):
    ICE / THAW (Link frozen: his colors, bank 8's FRAME); the frost Gleeok's (FG above) FGHP, FGFR, FGS, FGT and their
    own LVL, ARM."""
    from .enemies import BOMB, ROCKB, LINK_PAL
    from .relics import BSTONE, FB_BIT
    from . import ganon as G
    var = {**DEFAULT_FORMS, **(var or {})}
    a = Asm(org)
    # ICE / THAW: sprite palette 0's colors 1-3 (Link's) through the tile buffer
    a.label("ice").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x11, 0x03) + ICE_LINK + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    a.label("thaw").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x11, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.abs(0xAD, LINK_PAL).abs(0x9D, BUF + 4)
    for k, v in enumerate(LINK_REST + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 5 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    fg = var["gleeok"] == "frost"
    fm = var["manhandla"] == "frost"    # (owner 2026-12-13: the frost Manhandla, FM above)
    if not (fg or fm):
        return a
    lvl_code(a)
    _arm_code(a)
    if fm:
        _fman9(a, fg)
    if not fg:
        _frost9(a)
        return a
    gtypes = (0x42, 0x43, 0x44, 0x45)       # (not type 0's, slot 5's - the necks' head: $7A4A is a routine's RTS too)
    gdmg = [_wram(rom, DMG + t) for t in gtypes]
    px = list(rom[R.off(4, NECK_X):R.off(4, NECK_X) + 8])
    py = list(rom[R.off(4, NECK_Y):R.off(4, NECK_Y) + 8])
    assert px == [0x38, 0x52, 0x6C, 0x95, 4, 4, 4, 3] and py == [0x45, 0x5F, 0x79, 0xBD, 4, 4, 4, 3], (px, py)
    # FGHP (FN_GHP, the argument the slot; RES $A0 the init's - STA $0486,X - $60 a neck's death's): at the init, from
    # FB_AT or the magical sword (Ganon's helper always) the fight on - GLF, the damage table's ice, its colors, the
    # frame armed - and the first head FG_HP1; at a neck's death (X 5) in the fight, the flying head's slot freed of a
    # flame, a flame by Link, the next head FG_HP2; else the game's
    a.label("fghp").b(0xBA).abs(0xBD, 0x0106).b(0xAA).abs(0xAD, RES).b(0xC9, 0xA0).br(0xD0, "fh_d").b(0xE8)
    a.abs(0xAD, G.GFLAG).br(0xD0, "fh_on").abs(0x20, "blvl").b(0xC9, SC.lv("gleeok", FB_AT)).br(0xB0, "fh_on")
    a.abs(0xAD, SWORD).b(0xC9, 0x03).br(0xF0, "fh_on")
    a.b(0xA9, 0x00).abs(0x8D, GLF)
    a.label("fh_v").abs(0xAD, RES)
    a.label("fh_s").abs(0x9D, 0x0485).b(0x60)
    a.label("fh_on").b(0xA9, 0x01).abs(0x8D, GLF)
    a.b(0xA9, FROST_TOUCH).abs(0x8D, DMG + BAT).b(0xA9, FROST_BLAST).abs(0x8D, DMG + BOMB).b(0xA9, FROST_HIT)
    for t in gtypes:
        a.abs(0x8D, DMG + t)
    a.abs(0x20, "fpal").abs(0x20, "arm").b(0xA9, SC.hp(0x42, FG_HP1)).br(0xD0, "fh_s")
    a.label("fh_d").abs(0xAD, GLF).br(0xF0, "fh_v")
    a.abs(0xAD, NECK_IX).b(0x18, 0x69, 0x07, 0xA8, 0x85, 0x02)      # (its flying head's slot fresh: a flame there,
    a.b(0xA9, 0x00).abs(0x99, 0x00AC).abs(0x99, 0x0028).abs(0x99, 0x04BF).abs(0x99, 0x0405)   # or one's attribute, gone)
    a.abs(0x20, "fcut").b(0xA2, 0x05, 0xA9, SC.hp(0x42, FG_HP2)).br(0xD0, "fh_s")
    # FCUT: a flame on a square next to Link's (one of 8 at random; the room's edge: the other side), not in slot $02
    a.label("fcut").b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x85, 0x00)
    a.b(0xA5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x85, 0x01)
    a.b(0xA5, 0x18, 0x29, 0x07, 0xA8)
    a.b(0xA5, 0x00, 0x18).abs(0x79, "cdx").b(0xC9, 0x20).br(0x90, "fc_x").b(0xC9, 0xD1).br(0x90, "fc_xo")
    a.label("fc_x").b(0xA5, 0x00, 0x38).abs(0xF9, "cdx")
    a.label("fc_xo").b(0x85, 0x00)
    a.b(0xA5, 0x01, 0x18).abs(0x79, "cdy").b(0xC9, 0x5D).br(0x90, "fc_y").b(0xC9, 0xBE).br(0x90, "fc_yo")
    a.label("fc_y").b(0xA5, 0x01, 0x38).abs(0xF9, "cdy")
    a.label("fc_yo").b(0x85, 0x01).abs(0x4C, "fsq")
    a.label("cdx").b(0x10, 0xF0, 0x00, 0x00, 0x10, 0x10, 0xF0, 0xF0)
    a.label("cdy").b(0x00, 0x00, 0x10, 0xF0, 0x10, 0xF0, 0x10, 0xF0)
    # FGS (FN_FGS: a neck's head's shot, the head in slot 5): a flame FG_AHEAD px in front of it (FG_MAX up at most)
    a.label("fgs").b(0xA5, 0x75, 0x85, 0x00, 0xA5, 0x89, 0x18, 0x69, FG_AHEAD, 0xC9, 0xC0).br(0x90, "fg_y").b(0xA9, 0xC0)
    a.label("fg_y").b(0x85, 0x01, 0xA9, 0x00, 0x85, 0x02)
    a.abs(0x4C, "fsp")
    # FGT (FN_FGT, bank 8's HARM: Link touched by ESLOT): the Gleeok (slot 1) or a head on its neck (slots 2-6) in the
    # fight: frozen (not already)
    a.label("fgt").abs(0xAD, GLF).br(0xF0, "ft_r").abs(0xAE, ESLOT).b(0xE0, 0x07).br(0xB0, "ft_r")
    a.abs(0x20, "fglee").br(0x90, "ft_r").abs(0x4C, "frz")
    a.label("ft_r").b(0x60)
    # FGLEE: C set: slot 1 is a Gleeok ($42-$45)
    a.label("fglee").abs(0xAD, 0x0350).b(0xC9, 0x46).br(0xB0, "fl_n").b(0xC9, 0x42).b(0x60)
    a.label("fl_n").b(0x18, 0x60)
    # FGFR (FN_FGFR, the armed play frame, GLF on): the Gleeok gone, off - the damage table the game's, palette 2 the
    # level's; else the necks' head's mask (fire only; the Fire Bracelet owned, the sword too), the flames' fuses
    # (a flame's time out: a red bomb's blast) and blasts (Link within $18: frozen), a swing's freeze
    a.label("fgfr").abs(0x20, "fglee").br(0xB0, "fg_on")
    a.b(0xA9, 0x00).abs(0x8D, GLF).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0xAD, DMG + ROCKB).abs(0x8D, DMG + BOMB)
    for t, v in zip(gtypes, gdmg):
        a.b(0xA9, v).abs(0x8D, DMG + t)
    a.abs(0x4C, "fr_back")
    a.label("fg_on").abs(0xAD, BSTONE).b(0x29, FB_BIT).br(0xF0, "fg_m0").b(0xA9, 0xFF ^ FIRE_BIT ^ SWORD_BIT).br(0xD0, "fg_m1")
    a.label("fg_m0").b(0xA9, 0xFF ^ FIRE_BIT)
    a.label("fg_m1").abs(0x8D, 0x04B2 + 5)
    a.abs(0x20, "ftick")
    # (the swing: the sword's (slot $0D, state 2) or the wand's ($12, $30 up), its center as FF_SW's; each head on
    # its neck, its center +4 / +8, within $0C x $10 (by Link's facing): frozen)
    a.abs(0xAD, BSTONE).b(0x29, FB_BIT).br(0xD0, "fk_q").abs(0xAD, STUN).br(0xD0, "fk_q")
    a.b(0xA2, 0x0D, 0xA5, 0xB9, 0xC9, 0x02).br(0xF0, "fk_w").b(0xA2, 0x12, 0xA5, 0xBE, 0xC9, 0x30).br(0xB0, "fk_w")
    a.label("fk_q").b(0x60)
    a.label("fk_w").b(0xA9, 0x06, 0x85, 0x02, 0xA9, 0x08, 0x85, 0x03, 0xA9, 0x0C, 0x85, 0x06, 0xA9, 0x10, 0x85, 0x07)
    a.b(0xA5, 0x98, 0x29, 0x0C).br(0xD0, "fk_v")
    a.b(0xA9, 0x08, 0x85, 0x02, 0xA9, 0x06, 0x85, 0x03, 0xA9, 0x10, 0x85, 0x06, 0xA9, 0x0C, 0x85, 0x07)
    a.label("fk_v").b(0xB5, 0x70, 0x18, 0x65, 0x02, 0x85, 0x02, 0xB5, 0x84, 0x18, 0x65, 0x03, 0x85, 0x03)
    a.abs(0xAD, 0x0350).b(0x38, 0xE9, 0x42, 0x85, 0x0C)                   # (the necks: $0C the last's)
    a.label("fk_l").b(0xA4, 0x0C).abs(0xB9, NECK_BIT).abs(0x2D, DEAD_NECKS).br(0xD0, "fk_n")
    a.abs(0xB9, "hxl").b(0x85, 0x08).abs(0xB9, "hxh").b(0x85, 0x09).abs(0xB9, "hyl").b(0x85, 0x0A).abs(0xB9, "hyh")
    a.b(0x85, 0x0B, 0xA0, 0x04)                                         # (the 5th of each: the head)
    a.b(0xB1, 0x08, 0x18, 0x69, 0x04, 0x38, 0xE5, 0x02).br(0xB0, "fk_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("fk_x").b(0xC5, 0x06).br(0xB0, "fk_n")
    a.b(0xB1, 0x0A, 0x18, 0x69, 0x08, 0x38, 0xE5, 0x03).br(0xB0, "fk_y").b(0x49, 0xFF, 0x69, 0x01)
    a.label("fk_y").b(0xC5, 0x07).br(0xB0, "fk_n").abs(0x4C, "frz")
    a.label("fk_n").b(0xC6, 0x0C).br(0x10, "fk_l")
    a.label("fk_r").b(0x60)
    a.label("hxl").b(*px[:4])
    a.label("hxh").b(*px[4:])
    a.label("hyl").b(*py[:4])
    a.label("hyh").b(*py[4:])
    _frost9(a)
    return a

def _frost9(a) -> None:
    """(owner 2026-12-13) The frost bosses' bank 9 helpers (fg9's: the frost Gleeok's, the frost Manhandla's): FRZ
    (Link frozen, not already), FSP / FSQ (an ice flame), FTICK (the flames' fuses and blasts), FPAL, FR_BACK."""
    from .enemies import BOMB
    from . import ganon as G
    a.label("frz").abs(0xAD, STUN).br(0xD0, "fz_r").b(0xA9, FREEZE_T).abs(0x8D, STUN)
    a.label("fz_r").b(0x60)
    a.label("fsp")
    # FSP: an ice flame at $00 / $01 (FG_MAX up at most; FSQ: any count) in a free slot 7-11, not $02
    a.b(0xA9, 0x00, 0x85, 0x03, 0xA0, 0x0B)
    a.label("fp_c").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "fp_n").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "fp_n")
    a.b(0xE6, 0x03)
    a.label("fp_n").b(0x88, 0xC0, 0x07).br(0xB0, "fp_c").b(0xA5, 0x03, 0xC9, FG_MAX).br(0xB0, "fp_r")
    a.label("fsq").b(0xA0, 0x07)
    a.label("fp_f").b(0xC4, 0x02).br(0xF0, "fp_x").abs(0xB9, 0x034F).br(0xF0, "fp_go")
    a.label("fp_x").b(0xC8, 0xC0, 0x0C).br(0x90, "fp_f")
    a.label("fp_r").b(0x60)
    a.label("fp_go").b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, FROST_FUSE).abs(0x99, 0x0028)
    a.b(0xA5, 0x00).abs(0x99, 0x0070).b(0xA5, 0x01).abs(0x99, 0x0084)
    a.b(0xA9, 0x00).abs(0x99, 0x0492).abs(0x99, 0x0405).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0xA9).abs(0x99, 0x04BF).b(0x60)                          # (BAT's attribute: no weapon's checks)
    # FTICK: the ice flames' fuses (slots 7-11: a flame's time out, a red bomb's blast) and blasts (Link within $18:
    # frozen)
    a.label("ftick")
    a.b(0xA0, 0x0B)
    a.label("ft_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "ft_m").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "ft_n")
    a.abs(0xB9, 0x0028).b(0xC9, 0x02).br(0xB0, "ft_n")
    a.b(0xA9, BOMB).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, 0x10).abs(0x99, 0x0028)
    a.abs(0x8D, 0x0603).b(0xA9, 0xFF).abs(0x99, 0x04B2).abs(0x99, 0x0098)
    a.abs(0xB9, 0x04BF).b(0x09, 0x20).abs(0x99, 0x04BF).br(0xD0, "ft_n")
    a.label("ft_m").b(0xC9, BOMB).br(0xD0, "ft_n").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "ft_n")
    a.b(0xA5, 0x70, 0x38).abs(0xF9, 0x0070).br(0xB0, "ft_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ft_x").b(0xC9, 0x18).br(0xB0, "ft_n")
    a.b(0xA5, 0x84, 0x38).abs(0xF9, 0x0084).br(0xB0, "ft_yy").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ft_yy").b(0xC9, 0x18).br(0xB0, "ft_n").abs(0x20, "frz")
    a.label("ft_n").b(0x88, 0xC0, 0x07).br(0xB0, "ft_l")
    a.b(0x60)
    # FPAL: palettes 3 (it, its flames) and 2 (the flying heads, the blasts) ice (once a frame; not with Ganon: his)
    a.label("fpal").abs(0xAD, G.GFLAG).br(0xD0, "fo_r").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "fo_r").abs(0x8D, PALF)
    a.b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + FROST_COLORS + (0x3F, 0x19, 0x03) + FROST_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 13).b(0x8A, 0x18, 0x69, 0x0C).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("fo_r").b(0x60)
    # FR_BACK: palette 2 the level's again (LevelInfo's, WRAM PAL2)
    a.label("fr_back").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x19, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    for k in range(3):
        a.abs(0xAD, PAL2 + k).abs(0x9D, BUF + 4 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)


def _fman9(a, fg: bool) -> None:
    """(owner 2026-12-13) The frost Manhandla's bank 9 code (FM above): FMFR (FN_FMFR, the armed play frame, MANF),
    FTOUCH (FN_FGT, bank 8's HARM: Link touched by ESLOT)."""
    from .enemies import BOMB, ROCKB
    from .relics import BSTONE, FB_BIT
    # FMFR: the first frame its colors, the damage table's ice (MPREV 1); each frame its parts' masks (the sword
    # clinks - not with the Fire Bracelet - fire hurts), a swing at a part (not with the Fire Bracelet): frozen; a
    # head gone (slots 1-4 its dying puff, FM_DEAD; the last one's when the body's is up): an ice flame there (MBITE
    # its bit); the flames' fuses; none of it left (parts, puffs, flames, blasts): off, the game's damage and colors
    a.label("fmfr").abs(0xAD, MPREV).br(0xD0, "fm_go").abs(0xEE, MPREV)
    a.b(0xA9, FROST_TOUCH).abs(0x8D, DMG + BAT).b(0xA9, FROST_BLAST).abs(0x8D, DMG + BOMB).abs(0x20, "fpal")
    a.label("fm_go").b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0F, 0xA9, SWORD_BIT, 0x85, 0x0D)
    a.abs(0xAD, BSTONE).b(0x29, FB_BIT).br(0xF0, "fm_nb").b(0xA9, 0x00, 0x85, 0x0D).br(0xF0, "fm_w0")
    a.label("fm_nb").abs(0xAD, STUN).br(0xD0, "fm_w0")
    a.b(0xA2, 0x0D, 0xA5, 0xB9, 0xC9, 0x02).br(0xF0, "fm_w1").b(0xA2, 0x12, 0xA5, 0xBE, 0xC9, 0x30).br(0x90, "fm_w0")
    a.label("fm_w1").b(0x86, 0x0F)
    a.label("fm_w0").b(0xA0, 0x0B)
    a.label("fm_l").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "fm_d").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04B2).b(0x29, 0xFF ^ FIRE_BIT ^ SWORD_BIT, 0x05, 0x0D).abs(0x99, 0x04B2)
    a.b(0xA6, 0x0F).br(0xF0, "fm_k").abs(0x20, "fmsw")
    a.label("fm_k").b(0xC0, 0x05).br(0xB0, "fm_n").abs(0xB9, 0x0405).br(0xF0, "fm_n")      # (a head dying, the body's
    a.abs(0xAD, 0x034F + 5).b(0xC9, FM_DEAD).br(0xF0, "fm_h").br(0xD0, "fm_n")             #  puff up: the last one)
    a.label("fm_d").b(0xC9, BAT).br(0xF0, "fm_c").b(0xC9, BOMB).br(0xF0, "fm_c").b(0xC9, FM_DEAD).br(0xD0, "fm_n")
    a.b(0xE6, 0x0E, 0xC0, 0x05).br(0xB0, "fm_n")
    a.label("fm_h").abs(0xB9, "fmbit").abs(0x2D, MBITE).br(0xD0, "fm_n").abs(0xB9, "fmbit").abs(0x0D, MBITE).abs(0x8D, MBITE)
    a.abs(0xB9, 0x0070).b(0x85, 0x00).abs(0xB9, 0x0084).b(0x85, 0x01, 0xA9, 0x00, 0x85, 0x02, 0x98, 0x48)
    a.abs(0x20, "fsq").b(0x68, 0xA8).br(0x10, "fm_n")
    a.label("fm_c").b(0xE6, 0x0E)
    a.label("fm_n").b(0x88).br(0xD0, "fm_l")
    a.abs(0x20, "ftick").b(0xA5, 0x0E).br(0xD0, "fm_r")
    a.abs(0x8D, MANF).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0xAD, DMG + ROCKB).abs(0x8D, DMG + BOMB)
    a.abs(0x4C, "fr_back")
    a.label("fm_r").b(0x60)
    a.label("fmbit").b(0x00, 0x01, 0x02, 0x04, 0x08)
    # FMSW (Y a part, X the swing's slot: the sword's $0D or the wand's $12): the game's hit test as FF_SW's (the
    # weapon's center +6/+8 by Link's facing, the part's +8 / +4 wide, within $0C x $10): frozen
    a.label("fmsw").b(0xA9, 0x06, 0x85, 0x02, 0xA9, 0x08, 0x85, 0x03, 0xA9, 0x0C, 0x85, 0x06, 0xA9, 0x10, 0x85, 0x07)
    a.b(0xA5, 0x98, 0x29, 0x0C).br(0xD0, "mw_v")
    a.b(0xA9, 0x08, 0x85, 0x02, 0xA9, 0x06, 0x85, 0x03, 0xA9, 0x10, 0x85, 0x06, 0xA9, 0x0C, 0x85, 0x07)
    a.label("mw_v").b(0xA9, 0x08, 0x85, 0x04).abs(0xB9, 0x04BF).b(0x29, 0x40).br(0xF0, "mw_n").b(0x46, 0x04)
    a.label("mw_n").b(0xB5, 0x70, 0x18, 0x65, 0x02, 0x85, 0x02).abs(0xB9, 0x0070).b(0x18, 0x65, 0x04, 0x38, 0xE5, 0x02)
    a.br(0xB0, "mw_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("mw_x").b(0xC5, 0x06).br(0xB0, "mw_r")
    a.b(0xB5, 0x84, 0x18, 0x65, 0x03, 0x85, 0x03).abs(0xB9, 0x0084).b(0x18, 0x69, 0x08, 0x38, 0xE5, 0x03)
    a.br(0xB0, "mw_y").b(0x49, 0xFF, 0x69, 0x01)
    a.label("mw_y").b(0xC5, 0x07).br(0xB0, "mw_r").abs(0x4C, "frz")
    a.label("mw_r").b(0x60)
    # FTOUCH: its parts or its heads' fireballs (FM_SHOT) in its fight: frozen; then the frost Gleeok's FGT if any
    a.label("ftouch").abs(0xAD, MANF).br(0xF0, "fx_g").abs(0xAE, ESLOT).abs(0xBD, 0x034F).b(0xC9, MANH).br(0xF0, "fx_f")
    a.b(0xC9, FM_SHOT).br(0xD0, "fx_g")
    a.label("fx_f").abs(0x20, "frz")
    if fg:
        a.label("fx_g").abs(0x4C, "fgt")
    else:
        a.label("fx_g").b(0x60)


def _fydr9(org):
    """(owner 2026-12-10) FYDR (bank 9, FN_FYDR: the gate's argument the slot): a fairy twin drawn - the fairy's two
    frames side by side (tiles $50 / $52; flying left both flipped), palette 3 (the item writer's two-tile entry)."""
    a = Asm(org)
    a.label("fydr").b(0xBA).abs(0xBD, 0x0106).b(0xAA)
    a.b(0xB5, 0xAC, 0xC9, RD_ORB).br(0xF0, "fy_o").b(0xC9, PR_ORB).br(0xF0, "fy_o")   # (the Pink Devil Patra's too)
    a.b(0xC9, DR_FAIRY).br(0xF0, "fy_f0").b(0xC9, DR_BOMB).br(0xF0, "fy_bm")   # (owner 2026-12-11: the rose Dodongo's)
    a.b(0xC9, PG_FAIRY).br(0xF0, "fy_f0").br(0xD0, "fy_f")          # (the Pink Devil Gohma's corners: still)
    # (owner 2026-12-11) the rose Dodongo's bomb: still, the bomb's tile in its square's middle, palette 3 (Rose A: pink)
    a.label("fy_bm").abs(0x20, 0xFA93).b(0xA5, 0x00, 0x18, 0x69, 0x04, 0x85, 0x00, 0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA9, BOMB_TILE, 0x85, 0x02, 0x85, 0x03, 0x86, 0x08)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x00, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    a.label("fy_o").abs(0x4C, "orb")
    a.label("fy_f0").abs(0x4C, "one")
    a.label("fy_f").b(0xC9, RD_FLY).br(0xD0, "fy_om").abs(0x4C, "fly")
    from .omb import TWIN_ST              # (owner 2026-12-12: the old man boss's twins - a bat's flight, drawn as twins)
    a.label("fy_om").b(0xC9, TWIN_ST).br(0xD0, "fy_t").abs(0x20, "fl_mv").br(0xB0, "fy_dr").b(0x60)
    a.label("fy_t")
    # (the move: ROSE_SPD a frame its way, the clock: still; past the far wall gone - its type 0, no draw)
    a.abs(0xAD, 0x066C).br(0xD0, "fy_dr").b(0xB5, 0x98, 0x4A, 0xA9, ROSE_SPD).br(0xB0, "fy_m").b(0xA9, (-ROSE_SPD) & 0xFF)
    a.label("fy_m").b(0x18, 0x75, 0x70, 0x95, 0x70, 0x38, 0xE9, ROSE_X[0] - 8, 0xC9, ROSE_X[1] - ROSE_X[0] + 16)
    a.br(0x90, "fy_dr").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)
    a.label("fy_dr").abs(0x20, 0xFA93).b(0xB5, 0x98, 0x4A).br(0xB0, "fy_n").b(0xE6, 0x0F)
    a.label("fy_n").b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA9, FAIRY_TILES[0], 0x85, 0x02, 0xA9, FAIRY_TILES[1], 0x85, 0x03, 0x86, 0x08)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    # (owner 2026-12-10) the Pink Devil's fairies: ORB - in the ring round its mini (D1SLOT; the ring's turn D1KILL,
    # its place k at $0412: k * 43 on); FLY - on its way ($041F / $0412, $0444 / $0437 as a bat's), out of the room
    # gone. The clock: still. Both drawn single (the fairy's two frames in turn), palette 3.
    # (owner 2026-12-10: the Pink Devil Patra's - D1F 0 - its own wider ring: the tables' second half)
    a.label("orb").abs(0x20, "o_ang").abs(0xAC, D1SLOT).b(0x84, 0x0C, 0xA8)
    a.abs(0xB9, "rcos").b(0x18, 0xA4, 0x0C).abs(0x79, 0x0070).b(0x18, 0x69, 0x04, 0x95, 0x70)
    a.abs(0x20, "o_ang").b(0xA8)
    a.abs(0xB9, "rsin").b(0x18, 0xA4, 0x0C).abs(0x79, 0x0084).b(0x95, 0x84).abs(0x4C, "one")
    a.label("fly").abs(0x20, "fl_mv").br(0xB0, "one").b(0x60)
    # FL_MV: the flight's step (the clock: none); out of the room gone - C set while it's on
    a.label("fl_mv").abs(0xAD, 0x066C).br(0xD0, "fl_k")
    a.abs(0xBD, 0x0451).b(0x18).abs(0x7D, 0x041F).abs(0x9D, 0x0451).b(0xB5, 0x70).abs(0x7D, 0x0412).b(0x95, 0x70)
    a.b(0xC9, 0x08).br(0x90, "fl_x").b(0xC9, 0xF1).br(0xB0, "fl_x")
    a.abs(0xBD, 0x045E).b(0x18).abs(0x7D, 0x0444).abs(0x9D, 0x045E).b(0xB5, 0x84).abs(0x7D, 0x0437).b(0x95, 0x84)
    a.b(0xC9, 0x3E).br(0x90, "fl_x").b(0xC9, 0xE0).br(0xB0, "fl_x")
    a.label("fl_k").b(0x38, 0x60)
    a.label("fl_x").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x18, 0x60)
    a.label("one").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA5, 0x15, 0x29, 0x08, 0x4A, 0x4A, 0x18, 0x69, FAIRY_TILES[0], 0x85, 0x02, 0x85, 0x03, 0x86, 0x08)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x00, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    a.label("o_ang").abs(0xAD, D1KILL).b(0x18).abs(0x7D, 0x0412).b(0x4A, 0x4A, 0x4A).abs(0xAC, D1F).br(0xD0, "oa_r")
    a.b(0x09, 0x20)
    a.label("oa_r").b(0x60)
    import math
    a.label("rcos").b(*[round(r * math.cos(2 * math.pi * i / 32)) & 0xFF for r in (RD_R, PR_R) for i in range(32)])
    a.label("rsin").b(*[round(r * math.sin(2 * math.pi * i / 32)) & 0xFF for r in (RD_R, PR_R) for i in range(32)])
    return a


def _ddod9(org):
    """(owner 2026-12-11) The rose Dodongo's bank 9 code (RDOD above): DDOD (FN_DDOD, through the gate from its state
    update; ESLOT it) its phases - the answer 0 the game's update, else drawn only; DDFR (FN_DDFR, the armed play
    frame) Link's buttons while one is ridden, the statues held, DODF off once none is up."""
    a = Asm(org)
    n = [0]

    def adiff(m):                       # A = |A - m| (m zero page)
        n[0] += 1
        a.b(0x38, 0xE5, m).br(0xB0, f"ad{n[0]}").b(0x49, 0xFF, 0x69, 0x01).label(f"ad{n[0]}")

    def answer(v, tag):
        a.label(tag).b(0xA9, v, 0xBA).abs(0x9D, 0x0106).b(0x60)

    a.label("ddod").abs(0xAE, ESLOT).abs(0xAD, DODF).br(0xF0, "dd_g")         # (not leveled: the game's)
    a.b(0xB5, 0xAC, 0xC9, 0x01).br(0xF0, "dd_g")              # (bloated: the game's - it dies)
    a.abs(0xBD, DDP).br(0xF0, "dd_0").abs(0x4C, "dd_ph")
    # (0: a stun - a boomerang's ($3D), a blast's (state 2) - starts the fairy and the bomb; one already stunned or
    #  ridden in the room: none)
    a.label("dd_0").b(0xB5, 0x3D).br(0xD0, "dd_st")             # (owner 2026-12-11: either boomerang)
    a.label("dd_c2").b(0xB5, 0xAC, 0xC9, 0x02).br(0xF0, "dd_st")
    answer(0, "dd_g")
    a.label("dd_st").abs(0x20, "busy").br(0x90, "dd_go").b(0xA9, 0x00, 0x95, 0xAC, 0x95, 0x3D).br(0xF0, "dd_g")
    a.label("dd_go").b(0xA9, 0x00, 0x95, 0x3D, 0xA9, 0x02, 0x95, 0xAC)
    a.b(0xA9, 0x01).abs(0x9D, DDP).b(0xA9, DD_STUN).abs(0x9D, DDT).b(0xA9, 0x01).abs(0x9D, DDW)
    a.b(0xA9, DR_FAIRY).abs(0x20, "spawn").b(0xA9, DR_BOMB).abs(0x20, "spawn")
    a.b(0xA9, 0x00).abs(0x9D, DDFY).b(0xA9, DR_FAIRY).abs(0x20, "find").br(0x90, "dd_1").abs(0xB9, 0x0084)
    a.abs(0x9D, DDFY)
    answer(1, "dd_1")
    # (1, stunned: the twins; the bomb set off (gone): it wakes; the fairy gone: ridden; its time out: it wakes)
    a.label("dd_ph").b(0xC9, 0x01).br(0xD0, "dd_p2").abs(0x20, "lanes").abs(0x20, "boom")
    a.b(0xA9, DR_BOMB).abs(0x20, "find").br(0x90, "dd_end")
    a.b(0xA9, DR_FAIRY).abs(0x20, "find").br(0x90, "dd_pos")
    a.abs(0xAD, 0x066C).br(0xD0, "dd_1").abs(0xDE, DDT).br(0xD0, "dd_1")
    a.label("dd_end").abs(0x20, "clear").b(0xA9, 0x00).abs(0x9D, DDP).b(0x95, 0xAC, 0x95, 0x3D).br(0xF0, "dd_1")
    a.label("dd_pos").b(0xA9, 0x02).abs(0x9D, DDP).b(0xA9, 0x00).abs(0x8D, 0x04F0).abs(0x9D, DDPAD).abs(0x9D, DDT)
    a.b(0x95, 0xAC, 0x95, 0x3D).br(0xF0, "dd_1")
    # (2, ridden: the twins; Link hurt: free; a twin at its head: free; the red bomb at its mouth: eaten - the
    #  game's bloat, its second bomb (it dies); else the d-pad's walk)
    a.label("dd_p2").abs(0x20, "lanes").abs(0xAD, 0x04F0).br(0xD0, "dd_end").abs(0x20, "head")
    a.b(0xA0, 0x0B)
    a.label("dd_tl").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "dd_tn").abs(0xB9, 0x00AC).b(0xC9, ROSE_ST)
    a.br(0xD0, "dd_tn").b(0xA9, 0x0C).abs(0x20, "near").br(0x90, "dd_tn")
    a.b(0xA9, 0x00).abs(0x99, 0x034F).abs(0x4C, "dd_end")
    a.label("dd_tn").b(0x88).br(0xD0, "dd_tl")
    a.b(0xA9, DR_BOMB).abs(0x20, "find").br(0x90, "dd_mv").b(0xA9, 0x0A).abs(0x20, "near").br(0x90, "dd_mv")
    a.b(0xA9, 0x00).abs(0x99, 0x034F).abs(0x20, "clear")
    a.b(0xA9, 0x01, 0x95, 0xAC, 0xA9, 0x00).abs(0x9D, DDP).abs(0x9D, DDT).b(0xA9, 0x01).abs(0x9D, DDW)
    a.b(0xA9, 0x20).abs(0x8D, 0x0604)                          # (the roar)
    answer(0, "dd_eat")
    a.label("dd_mv").abs(0x20, "pmove").abs(0xFE, DDT).abs(0xBD, DDT).b(0xC9, 2 * DD_FLASH).br(0x90, "dd_mx")
    a.b(0xA9, 0x00).abs(0x9D, DDT)                              # (its colors' count: Rose A, then Link's)
    a.label("dd_mx").abs(0x4C, "dd_1")
    # BOOM: Link hurt with the bomb at him (its touch): it blows up - gone, the blast's sound
    a.label("boom").abs(0xAD, 0x04F0).br(0xF0, "bo_r").b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x85, 0x00)
    a.b(0xA5, 0x84, 0x18, 0x69, 0x08, 0x85, 0x01)
    a.b(0xA9, DR_BOMB).abs(0x20, "find").br(0x90, "bo_r").b(0xA9, 0x14).abs(0x20, "near").br(0x90, "bo_r")
    a.b(0xA9, 0x00).abs(0x99, 0x034F).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.label("bo_r").b(0x60)
    # FIND (A: a BAT state): C set, Y a live one in it (not dying)
    a.label("find").b(0x85, 0x0B, 0xA0, 0x0B)
    a.label("fi_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "fi_n").abs(0xB9, 0x00AC).b(0xC5, 0x0B).br(0xD0, "fi_n")
    a.abs(0xB9, 0x0405).br(0xF0, "fi_y")
    a.label("fi_n").b(0x88).br(0xD0, "fi_l").b(0x18, 0x60)
    a.label("fi_y").b(0x38, 0x60)
    # NEAR (A: the reach; Y an object): C set if its middle ($70 + 8, $84 + 8) is within it of ($00, $01)
    a.label("near").b(0x85, 0x0C).abs(0xB9, 0x0070).b(0x18, 0x69, 0x08)
    adiff(0x00)
    a.b(0xC5, 0x0C).br(0xB0, "ne_n").abs(0xB9, 0x0084).b(0x18, 0x69, 0x08)
    adiff(0x01)
    a.b(0xC5, 0x0C).br(0xB0, "ne_n").b(0x38, 0x60)
    a.label("ne_n").b(0x18, 0x60)
    # CLEAR: the fairy and the bomb gone
    a.label("clear").b(0xA0, 0x0B)
    a.label("cl_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "cl_n").abs(0xB9, 0x00AC).b(0xC9, DR_FAIRY)
    a.br(0x90, "cl_n").b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("cl_n").b(0x88).br(0xD0, "cl_l").b(0x60)
    # BUSY: C set if another Dodongo is stunned or ridden
    a.label("busy").b(0x86, 0x0B, 0xA0, 0x0B)
    a.label("bu_l").b(0xC4, 0x0B).br(0xF0, "bu_n").abs(0xB9, 0x034F).b(0xC9, DODONGOS[0]).br(0xF0, "bu_c")
    a.b(0xC9, DODONGOS[1]).br(0xD0, "bu_n")
    a.label("bu_c").abs(0xB9, DDP).br(0xF0, "bu_n").abs(0xB9, 0x00AC).b(0xC9, 0x01).br(0xF0, "bu_n").b(0x38, 0x60)
    a.label("bu_n").b(0x88).br(0xD0, "bu_l").b(0x18, 0x60)
    # HEAD ($00, $01): its mouth's middle, by its facing
    a.label("head").b(0xB5, 0x98, 0xA0, 0x00)
    a.label("he_l").b(0x4A).br(0xB0, "he_f").b(0xC8, 0xC0, 0x03).br(0x90, "he_l")
    a.label("he_f").b(0xB5, 0x70, 0x18).abs(0x79, "hdx").b(0x85, 0x00, 0xB5, 0x84, 0x18).abs(0x79, "hdy")
    a.b(0x85, 0x01, 0x60)
    a.label("hdx").b(0x18, 0x08, 0x08, 0x08)     # (right, left, down, up)
    a.label("hdy").b(0x08, 0x08, 0x10, 0x00)
    # LANES: each DD_LANE frames (not on the clock) two fairy twins on two random rows clear of the fairy, the bomb
    #  (gone or not: DDFY) and it ($00-$02 those rows; $03-$09 the rows left, $0A how many)
    a.label("la_q").b(0x60)
    a.label("lanes").abs(0xAD, 0x066C).br(0xD0, "la_q").abs(0xDE, DDW).br(0xD0, "la_q")
    a.b(0xA9, DD_LANE).abs(0x9D, DDW)
    a.b(0xB5, 0x84, 0x85, 0x02, 0xA9, 0x00, 0x85, 0x00, 0x85, 0x01)
    a.abs(0xBD, DDFY).b(0x85, 0x00)                            # (the fairy's row, gone or not)
    a.b(0xA9, DR_BOMB).abs(0x20, "find").br(0x90, "la_2").abs(0xB9, 0x0084).b(0x85, 0x01)
    a.label("la_2").b(0xA9, 0x00, 0x85, 0x0A, 0xA0, len(ROSE_ROWS) - 1)
    a.label("la_l").abs(0xB9, "rrow").b(0x85, 0x0B)
    for k, m in enumerate((0x00, 0x01, 0x02)):
        a.b(0xA5, m).br(0xF0, f"la_k{k}")
        adiff(0x0B)
        a.b(0xC9, 0x10).br(0x90, "la_n")
        a.label(f"la_k{k}")
    a.b(0xA5, 0x0B, 0x84, 0x0C, 0xA4, 0x0A).abs(0x99, 0x0003).b(0xE6, 0x0A, 0xA4, 0x0C)
    a.label("la_n").b(0x88).br(0x10, "la_l")
    a.b(0xA5, 0x0A).br(0xF0, "la_r").b(0x85, 0x0B, 0xA5, 0x18).abs(0x20, "mod").b(0x85, 0x0C, 0xA8)
    a.abs(0xB9, 0x0003).abs(0x20, "twin")
    a.b(0xA5, 0x0A, 0xC9, 0x02).br(0x90, "la_r").b(0x38, 0xE9, 0x01, 0x85, 0x0B, 0xA5, 0x19).abs(0x20, "mod")
    a.b(0x38, 0x65, 0x0C, 0xC5, 0x0A).br(0x90, "la_s").b(0xE5, 0x0A)     # (i + 1 + r % (n - 1), round n)
    a.label("la_s").b(0xA8).abs(0xB9, 0x0003).abs(0x20, "twin")
    a.label("la_r").b(0x60)
    a.label("mod").b(0xC5, 0x0B).br(0x90, "mo_r").b(0xE5, 0x0B).br(0xB0, "mod")
    a.label("mo_r").b(0x60)
    # TWIN (A: its row): a fairy twin from a random wall (X kept)
    a.label("twin").b(0x85, 0x0B, 0x8A, 0x48).abs(0x20, 0xFEBB).br(0xF0, "tw_r")
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, ROSE_ST).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, 0xA9).abs(0x99, 0x04BF)
    a.b(0xA5, 0x0B).abs(0x99, 0x0084)
    a.b(0xA5, 0x1A, 0x45, 0x0B, 0x4A, 0xA9, 0x01, 0xA2, ROSE_X[0]).br(0xB0, "tw_d").b(0xA9, 0x02, 0xA2, ROSE_X[1])
    a.label("tw_d").abs(0x99, 0x0098).b(0x8A).abs(0x99, 0x0070)
    a.label("tw_r").b(0x68, 0xAA, 0x60)
    a.label("rrow").b(*ROSE_ROWS)
    # SPAWN (A: DR_FAIRY or DR_BOMB): on a random walkable square, 32 px or more from Link and it, not on the other
    #  (16 tries; X kept; $09 the state)
    a.label("spawn").b(0x85, 0x09, 0x8A, 0x48, 0xA9, 0x10, 0x85, 0x0C, 0xA5, 0x18, 0x45, 0x19, 0x85, 0x0A)
    a.label("sp_t").b(0xA5, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x0A, 0x69, 0x1B, 0x85, 0x0A)   # (x5 + 27)
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x0C).br(0x90, "sp_c").b(0xE9, 0x0C)
    a.label("sp_c").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x20, 0x85, 0x00)
    a.b(0xA5, 0x0A, 0x29, 0x07, 0xC9, 0x07).br(0x90, "sp_r").b(0xA9, 0x03)
    a.label("sp_r").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x5D, 0x85, 0x01)
    a.b(0xA0, 0x00).abs(0x20, "far").br(0x90, "sp_b")
    a.b(0x68, 0x48, 0xA8).abs(0x20, "far").br(0x90, "sp_b")
    a.b(0xA9, DR_FAIRY).abs(0x20, "find").br(0x90, "sp_o").abs(0x20, "far").br(0x90, "sp_b")
    a.label("sp_o").b(0xA9, DR_BOMB).abs(0x20, "find").br(0x90, "sp_w").abs(0x20, "far").br(0x90, "sp_b")
    a.label("sp_w").b(0xA5, 0x00).abs(0x20, "walk").br(0x90, "sp_b").b(0xA5, 0x00, 0x18, 0x69, 0x08)
    a.abs(0x20, "walk").br(0xB0, "sp_ok")
    a.label("sp_b").b(0xC6, 0x0C).br(0xD0, "sp_t")
    a.label("sp_ok").abs(0x20, 0xFEBB).br(0xF0, "sp_x")
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA5, 0x09).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D).abs(0x99, 0x0405)
    a.b(0xA9, 0x89).abs(0x99, 0x04BF).b(0xA9, 0x01).abs(0x99, 0x0485)    # (weapons touch it; one hit)
    a.b(0xA5, 0x00).abs(0x99, 0x0070).b(0xA5, 0x01).abs(0x99, 0x0084)
    a.label("sp_x").b(0x68, 0xAA, 0x60)
    # FAR (Y an object): C set if ($00, $01) is 32 px or more from it on either axis
    a.label("far").abs(0xB9, 0x0070)
    adiff(0x00)
    a.b(0xC9, 0x20).br(0xB0, "fa_r").abs(0xB9, 0x0084)
    adiff(0x01)
    a.b(0xC9, 0x20)
    a.label("fa_r").b(0x60)
    # WALK (A: x; $01 the square's y): C set if the room's tile there (its lower half) is walkable
    a.label("walk").b(0x4A, 0x4A, 0x4A, 0xA8).abs(0xB9, "colo").b(0x85, 0x04).abs(0xB9, "cohi").b(0x85, 0x05)
    a.b(0xA5, 0x01, 0x18, 0x69, 0x0B, 0x38, 0xE9, 0x40, 0x4A, 0x4A, 0x4A, 0xA8, 0xB1, 0x04).abs(0xCD, FIRST_SOLID)
    a.br(0xB0, "wa_n").b(0x38, 0x60)
    a.label("wa_n").b(0x18, 0x60)
    a.label("colo").b(*[(PLAY_TILES + c * 0x16) & 0xFF for c in range(32)])
    a.label("cohi").b(*[(PLAY_TILES + c * 0x16) >> 8 for c in range(32)])
    # PMOVE: ridden - the game's walker (its x as the game's own walk has it), a turn on each square: the d-pad's
    #  way (up or down first), none: it stops there; every tile walkable for its step (blocks, water), the room's walls
#  still its bounds
    a.label("pmove").b(0xA0, 0x00, 0xB5, 0x98, 0x29, 0x0D).br(0xF0, "pm_1")
    a.b(0xB5, 0x70, 0x18, 0x69, 0x10, 0x95, 0x70, 0xA0, 0xF0)
    a.label("pm_1").b(0x98, 0x48).abs(0xAD, FIRST_SOLID).b(0x48, 0xA9, 0xFF).abs(0x8D, FIRST_SOLID)   # (owner 2026-12-11:
    a.abs(0x20, WALKER_MOVE).b(0x68).abs(0x8D, FIRST_SOLID)        #  ridden, over blocks and water - the walls hold)
    a.b(0xB5, 0xC0).br(0xD0, "pm_d").abs(0xBD, 0x03BC).br(0xF0, "pm_c").abs(0xBD, 0x0394).b(0x29, 0x0F)
    a.br(0xD0, "pm_c").abs(0x9D, 0x0394)
    a.abs(0xBD, DDPAD).b(0x29, 0x0F).br(0xF0, "pm_s").b(0xA8, 0x29, 0x0C).br(0xF0, "pm_h").b(0x29, 0x08)
    a.br(0xD0, "pm_t").b(0xA9, 0x04).br(0xD0, "pm_t")
    a.label("pm_h").b(0x98, 0x29, 0x01).br(0xD0, "pm_t").b(0xA9, 0x02)
    a.label("pm_t").b(0x95, 0x98).abs(0x9D, 0x03F8).br(0xD0, "pm_d")
    a.label("pm_s").abs(0x9D, 0x03F8).br(0xF0, "pm_d")
    a.label("pm_c").b(0xB5, 0x98).abs(0x9D, 0x03F8)
    a.label("pm_d").b(0x68, 0x18, 0x75, 0x70, 0x95, 0x70, 0x60)
    # DDFR (the play frame): count them ($00); a ridden one gets the d-pad and Link none of A, B or the d-pad; the
    #  statues held; none up: off
    a.label("ddfr").b(0xA9, 0x00, 0x85, 0x00, 0xA0, 0x0B)
    a.label("df_l").abs(0xB9, 0x034F).b(0xC9, DODONGOS[0]).br(0xF0, "df_c").b(0xC9, DODONGOS[1]).br(0xD0, "df_n")
    a.label("df_c").b(0xE6, 0x00).abs(0xB9, DDP).b(0xC9, 0x02).br(0xD0, "df_n").abs(0xB9, 0x00AC).b(0xC9, 0x01)
    a.br(0xF0, "df_n").b(0xA5, 0xF8, 0x29, 0x0F).abs(0x99, DDPAD)
    a.b(0xA5, 0xF8, 0x29, 0x30, 0x85, 0xF8, 0xA5, 0xFA, 0x29, 0x30, 0x85, 0xFA)
    a.label("df_n").b(0x88).br(0xD0, "df_l")
    a.b(0xA5, 0x00).br(0xD0, "df_on").abs(0x8D, DODF).b(0x60)
    a.label("df_on").b(0xA9, 0x20)
    for k in range(4):
        a.abs(0x8D, 0x04E8 + k)
    a.b(0x60)
    return a


def _gaq9(org, flpal):
    """(owner 2026-12-11, stats) The gold Aquamentus' bank 9 code (GAQ above): GAQ (FN_GAQ, its init; ESLOT it) and
    GAFR (FN_GAFR, the armed play frame while GQF). flpal: the flame frame's own palette byte (PALT), put back as
    the fight ends; during it GF_PAL (owner 2026-12-11: blue flames - the volley's flames draw by their frame's
    palette, sprite palette 1 sent blue: GOLD)."""
    from .enemies import LINK_PAL, BOMB
    a = Asm(org)
    n = [0]

    def adiff(m):                       # A = |A - m| (m zero page)
        n[0] += 1
        a.b(0x38, 0xE5, m).br(0xB0, f"ga{n[0]}").b(0x49, 0xFF, 0x69, 0x01).label(f"ga{n[0]}")

    hp = SC.hp(AQUA, GAQ_HP)
    # GAQ: the fight on - its slot, health, kind, the flames' touch, its room, gold; the bubbles
    # (owner 2026-12-11: a level's Aquamentus room counts 3 - the game's own first slot is it, the others not ours)
    a.label("gaq").abs(0xAE, ESLOT).b(0xE0, 0x01).br(0xF0, "gq_1").b(0x60)
    a.label("gq_1").b(0xA9, 0x01).abs(0x8D, GQF).abs(0x8E, D1SLOT)
    a.b(0xA9, 0x00).abs(0x8D, GQK).abs(0x8D, AQN).abs(0x8D, D1CNT)
    a.b(0xA5, 0x18, 0x29, GQ_FIRE).abs(0x9D, ZMARK).b(0xA9, GV_FIRST).abs(0x8D, AQT)
    a.b(0xA9, GQ_DMG).abs(0x8D, DMG + BAT).b(0xA5, 0xEB).abs(0x8D, D1ROOM)
    a.b(0xA9, flpal & 0xFC | GF_PAL).abs(0x8D, PALT + FLAME_FRAME)
    a.abs(0x20, "gold")
    # (2026-12-11: the bubbles' SPOT writes $00-$01 - $00 is the type InitObject goes on with: kept, or a square's x
    # past $6A made it a person: InitUnderworldPerson, its health 0 and two flames)
    a.b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
    a.b(0xA9, BUBBLE_RED).abs(0x20, "bub").b(0xA9, BUBBLE_BLUE).abs(0x20, "bub")
    a.b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00)
    a.abs(0xAE, ESLOT).b(0xA9, hp).abs(0x9D, 0x0485).b(0x60)
    # BUB (A its type): a bubble on a random square away from Link (X kept)
    a.label("bub").b(0x85, 0x09, 0x8A, 0x48).abs(0x20, "seed").abs(0x20, "spot").br(0x90, "bu_x").abs(0x20, 0xFEBB).br(0xF0, "bu_x")
    a.b(0x98, 0xAA, 0xA5, 0x09).abs(0x20, 0xFEB3).b(0xA5, 0x00, 0x95, 0x70, 0xA5, 0x01, 0x95, 0x84)
    a.label("bu_x").b(0x68, 0xAA, 0x60)
    # GOLD: sprite palette 3's colors gold (the tile buffer, once a frame; X kept)
    a.label("gold").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "go_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    rec = (0x3F, 0x1D, 0x03) + GOLD_COLORS + (0x3F, 0x15, 0x03) + GF_COLORS     # (and palette 1: the blue flames)
    for k, v in enumerate(rec + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, len(rec)).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("go_r").b(0x60)
    # LINKC (A: 0 his own, 1 ice, 2 red): sprite palette 0's colors 1-3 (X kept)
    a.label("linkc").b(0xA8, 0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x11, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xC0, 0x01).br(0xF0, "lc_i").br(0xB0, "lc_r")
    a.abs(0xAD, LINK_PAL).abs(0x9D, BUF + 4)
    for k, v in enumerate(LINK_REST):
        a.b(0xA9, v).abs(0x9D, BUF + 5 + k)
    a.br(0xD0, "lc_e")
    for tag, cols in (("lc_i", ICE_LINK), ("lc_r", RED_LINK)):
        a.label(tag)
        for k, v in enumerate(cols):
            a.b(0xA9, v).abs(0x9D, BUF + 4 + k)
        if tag == "lc_i":
            a.br(0xD0, "lc_e")
    a.label("lc_e").b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA, 0x60)
    # SPOT: ($00, $01) a random walkable square, GV_NEAR or more from Link on an axis (C set; 12 tries; X kept; $0A
    #  the walk's seed, SEED's, on from the last)
    a.label("seed").b(0xA5, 0x18, 0x45, 0x19, 0x45, 0x15, 0x85, 0x0A, 0x60)    # (SEED: $0A, once a volley)
    a.label("spot").b(0xA9, 0x0C, 0x85, 0x0C)
    a.label("so_t").b(0xA5, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x0A, 0x69, 0x1B, 0x85, 0x0A)
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x0C).br(0x90, "so_c").b(0xE9, 0x0C)
    a.label("so_c").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x20, 0x85, 0x00)
    a.b(0xA5, 0x0A, 0x29, 0x07, 0xC9, 0x07).br(0x90, "so_r").b(0xA9, 0x03)
    a.label("so_r").b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x5D, 0x85, 0x01)
    a.b(0xA5, 0x70)
    adiff(0x00)
    a.b(0xC9, GV_NEAR).br(0xB0, "so_f").b(0xA5, 0x84)
    adiff(0x01)
    a.b(0xC9, GV_NEAR).br(0x90, "so_b")
    a.label("so_f").b(0xA5, 0x00).abs(0x20, "walk").br(0x90, "so_b").b(0xA5, 0x00, 0x18, 0x69, 0x08)
    a.abs(0x20, "walk").br(0x90, "so_b").b(0x60)
    a.label("so_b").b(0xC6, 0x0C).br(0xD0, "so_t").b(0x18, 0x60)
    # WALK (A x; $01 the square's y): C set if the room's tile there (its lower half) is walkable (Y lost)
    a.label("walk").b(0x4A, 0x4A, 0x4A, 0xA8).abs(0xB9, "colo").b(0x85, 0x04).abs(0xB9, "cohi").b(0x85, 0x05)
    a.b(0xA5, 0x01, 0x18, 0x69, 0x0B, 0x38, 0xE9, 0x40, 0x4A, 0x4A, 0x4A, 0xA8, 0xB1, 0x04).abs(0xCD, FIRST_SOLID)
    a.br(0xB0, "wa_n").b(0x38, 0x60)
    a.label("wa_n").b(0x18, 0x60)
    a.label("colo").b(*[(PLAY_TILES + c * 0x16) & 0xFF for c in range(32)])
    a.label("cohi").b(*[(PLAY_TILES + c * 0x16) >> 8 for c in range(32)])
    # VOLLEY (A how many): each on a SPOT - its kind (GQ_FIRE): a flame (a BAT, waiting: bank 8's BS_B lights it,
    # GF_BURN) or a red bomb (type $29 lit GV_FUSE frames); none made where no spot or slot ($0B the count left)
    a.label("volley").b(0x85, 0x0B).abs(0x20, "seed")
    a.label("vo_l").abs(0x20, "spot").br(0x90, "vo_n").abs(0x20, 0xFEBB).br(0xF0, "vo_r").b(0x98, 0xAA)
    a.abs(0xAC, D1SLOT).abs(0xB9, ZMARK).b(0x29, GQ_FIRE).br(0xD0, "vo_f")
    a.b(0xA9, BOMB).abs(0x20, 0xFEB3).b(0xA9, 0x01, 0x95, 0xAC, 0xA5, 0x0B, 0x0A, 0x0A, 0x69, GV_FUSE - 4, 0x95, 0x28)
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2)                                  # (the fuses 4 frames apart: fewer blasts at once)
    a.abs(0xAD, ATTR + BOMB).b(0x09, 0x20).abs(0x9D, 0x04BF).b(0xA9, 0x00).abs(0x9D, 0x0437).br(0xF0, "vo_p")
    a.label("vo_f").b(0xA9, BAT).abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0405).abs(0xAD, ATTR + BAT)
    a.b(0x29, 0xF7).abs(0x9D, 0x04BF).b(0xA9, 0x00, 0x95, 0xAC)   # (owner 2026-12-11: blue - bit 3 off: its frame's palette)
    a.label("vo_p").b(0xA5, 0x00, 0x95, 0x70, 0xA5, 0x01, 0x95, 0x84)
    a.label("vo_n").b(0xC6, 0x0B).br(0xD0, "vo_l")
    a.label("vo_r").abs(0xAE, D1SLOT).b(0x60)
    # LIVE: A = our volleys out (red bombs, BATs waiting or burning; Y lost)
    a.label("live").b(0xA9, 0x00, 0x85, 0x0F, 0xA0, 0x0B)
    a.label("li_l").abs(0xB9, 0x034F).b(0xC9, BOMB).br(0xF0, "li_y").b(0xC9, BAT).br(0xD0, "li_n")
    a.abs(0xB9, 0x00AC).br(0xF0, "li_y").b(0xC9, 0x02).br(0xD0, "li_n")
    a.label("li_y").b(0xE6, 0x0F)
    a.label("li_n").b(0x88).br(0xD0, "li_l").b(0xA5, 0x0F, 0x60)
    # BURST: each flame on its last frame (not on the clock) a red bomb's blast where it burned ($0437 1: a flame's)
    a.label("burst").abs(0xAD, 0x066C).br(0xD0, "bs_r").b(0xA0, 0x0B)
    a.label("bs_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "bs_n").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "bs_n")
    a.abs(0xB9, 0x04BF).b(0x29, 0xF7).abs(0x99, 0x04BF)             # (owner 2026-12-11: blue - its frame's palette)
    a.abs(0xB9, 0x0028).b(0xC9, 0x02).br(0xB0, "bs_n")
    a.b(0xA9, BOMB).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, 0x10).abs(0x99, 0x0028)
    a.b(0xA9, 0xFF).abs(0x99, 0x04B2).abs(0x99, 0x0098).abs(0xAD, ATTR + BOMB).b(0x09, 0x20).abs(0x99, 0x04BF)
    a.b(0xA9, 0x01).abs(0x99, 0x0437).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.label("bs_n").b(0x88).br(0xD0, "bs_l")
    a.label("bs_r").b(0x60)
    # IMMUN: the bubbles touched (Link's middle within $0C of one's): its immunity, his colors; then each object he's
    # immune to harmless (its stun timer 2); the sword not blocked; his colors again each 64 frames
    a.label("immun").b(0xA9, 0x00).abs(0x8D, SWORD_BLOCKED).abs(0xAE, D1SLOT).b(0xA0, 0x0B)
    a.label("im_l").abs(0xB9, 0x034F).b(0xC9, BUBBLE_BLUE).br(0x90, "im_n").b(0xC9, BUBBLE_RED + 1).br(0xB0, "im_n")
    a.abs(0xB9, 0x0070).b(0x85, 0x00, 0xA5, 0x70)
    adiff(0x00)
    a.b(0xC9, 0x0C).br(0xB0, "im_n").abs(0xB9, 0x0084).b(0x85, 0x00, 0xA5, 0x84)
    adiff(0x00)
    a.b(0xC9, 0x0C).br(0xB0, "im_n").abs(0xB9, 0x034F).b(0xC9, BUBBLE_RED).br(0xF0, "im_rd")
    a.abs(0xBD, ZMARK).b(0x29, 0xFF ^ GQ_SHOW_RED).b(0x09, GQ_BLUE | GQ_SHOW_ICE).abs(0xDD, ZMARK).br(0xF0, "im_n")
    a.abs(0x9D, ZMARK).b(0x98, 0x48, 0xA9, 0x01).br(0xD0, "im_c")
    a.label("im_rd").abs(0xBD, ZMARK).b(0x29, 0xFF ^ GQ_SHOW_ICE).b(0x09, GQ_RED | GQ_SHOW_RED).abs(0xDD, ZMARK)
    a.br(0xF0, "im_n").abs(0x9D, ZMARK).b(0x98, 0x48, 0xA9, 0x02)
    a.label("im_c").abs(0x20, "linkc").b(0x68, 0xA8)
    a.label("im_n").b(0x88).br(0xD0, "im_l")
    a.b(0xA5, 0x15, 0x29, 0x3F).br(0xD0, "im_a").abs(0xBD, ZMARK).b(0x29, GQ_SHOW_RED | GQ_SHOW_ICE).br(0xF0, "im_a")
    a.b(0x29, GQ_SHOW_RED).br(0xF0, "im_ic").b(0xA9, 0x02).br(0xD0, "im_ac")
    a.label("im_ic").b(0xA9, 0x01)
    a.label("im_ac").abs(0x20, "linkc")
    a.label("im_a").abs(0xBD, ZMARK).b(0x85, 0x0E, 0xA0, 0x0B)       # ($0E the flags)
    a.label("ia_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "ia_b").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "ia_n")
    a.b(0xA5, 0x0E, 0x29, GQ_RED).br(0xF0, "ia_n").br(0xD0, "ia_s")
    a.label("ia_b").b(0xC9, BOMB).br(0xD0, "ia_n").abs(0xB9, 0x0437).br(0xD0, "ia_bf")
    a.b(0xA5, 0x0E, 0x29, GQ_BLUE).br(0xF0, "ia_n").br(0xD0, "ia_s")
    a.label("ia_bf").b(0xA5, 0x0E, 0x29, GQ_RED).br(0xF0, "ia_n")
    a.label("ia_s").b(0xA9, 0x02).abs(0x99, 0x003D)
    a.label("ia_n").b(0x88).br(0xD0, "ia_l").b(0x60)
    # GAFR: Link gone - off; the bubbles, the bursts; 1 up (the thresholds, the volleys), 2 gone (the big volleys,
    #  then back)
    a.label("gafr").abs(0xAE, D1SLOT).b(0xA5, 0xEB).abs(0xCD, D1ROOM).br(0xF0, "gf_in").abs(0x4C, "gend")
    a.label("gf_in").abs(0x20, "immun").abs(0x20, "burst").abs(0xAE, D1SLOT)
    a.abs(0xAD, GQF).b(0xC9, 0x02).br(0xD0, "gf_1").abs(0x4C, "gf_2")
    a.label("gf_1").abs(0xBD, 0x034F).b(0xC9, AQUA).br(0xF0, "gf_up").abs(0x4C, "gdead")
    a.label("gf_up").abs(0xBD, 0x0485).br(0xF0, "gf_r").abs(0xAC, AQN).b(0xC0, len(GAQ_THR)).br(0xB0, "gf_v")
    a.abs(0xD9, "thr").br(0xF0, "gf_go").br(0xB0, "gf_v")
    # (gone: a still BAT in its slot, the kills pinned, the big volleys)
    a.label("gf_go").abs(0x8D, D1SAVE).b(0xA9, BAT).abs(0x9D, 0x034F).b(0xA9, 0x03, 0x95, 0xAC)
    a.abs(0xAD, KILLS).abs(0x8D, D1KILL).abs(0xEE, AQN).b(0xA9, GV_BIG_N).abs(0x8D, D1CNT)
    a.b(0xA9, GV_FIRST).abs(0x8D, AQT).b(0xA9, 0x02).abs(0x8D, GQF).abs(0x20, "kind")
    a.label("gf_r").b(0x60)
    # (up: a volley each GV_GAP frames, its size by D1CNT)
    a.label("gf_v").abs(0xAD, 0x066C).br(0xD0, "gf_r").abs(0xCE, AQT).br(0xD0, "gf_r").b(0xA9, GV_GAP).abs(0x8D, AQT)
    a.abs(0xAC, D1CNT).abs(0xB9, "sizes").abs(0x20, "volley").abs(0xEE, D1CNT).abs(0xAD, D1CNT)
    a.b(0xC9, len(GV_SIZES)).br(0x90, "gf_r").b(0xA9, 0x00).abs(0x8D, D1CNT).b(0x60)
    # (2, gone: the kills pinned; the big volleys; all out and gone: back)
    a.label("gf_2").abs(0xAD, D1KILL).abs(0x8D, KILLS).abs(0xAD, 0x066C).br(0xD0, "gf_r")
    a.abs(0xCE, AQT).br(0xD0, "gf_r").b(0xA9, GV_GAP).abs(0x8D, AQT).abs(0xAD, D1CNT).br(0xF0, "gf_bk")
    a.abs(0xCE, D1CNT).b(0xA9, GV_BIG).abs(0x4C, "volley")
    a.label("gf_bk").abs(0x20, "live").br(0xF0, "gf_ba").b(0xA9, 0x08).abs(0x8D, AQT).b(0x60)
    a.label("gf_ba").b(0xA9, AQUA).abs(0x9D, 0x034F).abs(0xAD, D1SAVE).abs(0x9D, 0x0485)
    a.b(0xA9, 0x00, 0x95, 0xAC).abs(0x9D, 0x046B).abs(0x8D, D1CNT).abs(0xAD, ATTR + AQUA).abs(0x9D, 0x04BF)
    a.b(0xA9, 0x40, 0x95, 0x28, 0xA9, RUSH_T).abs(0x9D, 0x045E).b(0xA9, 0x01).abs(0x8D, GQF)
    a.b(0xA9, GV_FIRST).abs(0x8D, AQT).abs(0x20, "kind")
    a.abs(0xAD, AQN).b(0xC9, 0x02).br(0x90, "gf_g").b(0xA9, 0x01).abs(0x8D, GQK)              # (after 8: it charges)
    a.label("gf_g").abs(0x4C, "gold")
    # KIND: a random kind for the stretch (X its slot)
    a.label("kind").abs(0xBD, ZMARK).b(0x29, 0xFF ^ GQ_FIRE, 0x85, 0x0E, 0xA5, 0x19, 0x45, 0x15, 0x29, GQ_FIRE)
    a.b(0x05, 0x0E).abs(0x9D, ZMARK).b(0x60)
    # GDEAD: it's dead (or not ours): the bubbles gone, off
    a.label("gdead").b(0xA0, 0x0B)
    a.label("gd_l").abs(0xB9, 0x034F).b(0xC9, BUBBLE_BLUE).br(0x90, "gd_n").b(0xC9, BUBBLE_RED + 1).br(0xB0, "gd_n")
    a.b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("gd_n").b(0x88).br(0xD0, "gd_l")
    # (owner 2026-12-11: slain - the file's flag for the rare seed's old men, gambit.rare's SLAIN; Link gone first
    #  never reaches here)
    from .rare import SLAIN, SLAIN_BIT
    a.abs(0xAD, SLAIN).b(0x09, SLAIN_BIT).abs(0x8D, SLAIN)
    # GEND: off - the flames' touch back, Link's own colors if changed, the flags clear
    a.label("gend").b(0xA9, 0x00).abs(0x8D, GQF).abs(0x8D, GQK).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT)
    a.b(0xA9, flpal).abs(0x8D, PALT + FLAME_FRAME)
    a.abs(0xAE, D1SLOT).abs(0xBD, ZMARK).b(0x29, GQ_SHOW_RED | GQ_SHOW_ICE).br(0xF0, "ge_c").b(0xA9, 0x00)
    a.abs(0x20, "linkc")
    a.label("ge_c").b(0xA9, 0x00).abs(0x9D, ZMARK).b(0x60)
    a.label("thr").b(*GAQ_THR)
    a.label("sizes").b(*GV_SIZES)
    return a


def _rdfr9(org):
    """(owner 2026-12-10) RDFR (bank 9, FN_RDFR through TO9): the Pink Devil Digdogger's play frame (RD above)."""
    from . import scaling as SC2
    a = Asm(org)
    a.label("rdfr").abs(0xAD, D1F).b(0xC9, 0x01).br(0xD0, "rd_2")
    # (the big one: its mini out - the ring; neither: off)
    a.b(0xA0, 0x0B)
    a.label("rd_m").abs(0xB9, 0x034F).b(0xC9, DMINI).br(0xF0, "rd_mo").b(0x88).br(0xD0, "rd_m")
    a.b(0xA0, 0x0B)
    a.label("rd_b").abs(0xB9, 0x034F).b(0xC9, DIG).br(0xF0, "rd_r").b(0xC9, DIG1).br(0xF0, "rd_r").b(0x88)
    a.br(0xD0, "rd_b")
    a.label("rd_off").b(0xA9, 0x00).abs(0x8D, D1F)
    a.label("rd_r").b(0x60)
    a.label("rd_mo").abs(0x8C, D1SLOT).abs(0xB9, 0x04BF).b(0x09, 0x20).abs(0x99, 0x04BF)
    a.b(0xA9, RD_PH).abs(0x8D, D1F).b(0xA9, RD_IMM).abs(0x8D, D1CNT).b(0xA9, RD_SHOT).abs(0x8D, D1ROOM)
    a.b(0xA9, 0x00).abs(0x8D, D1SAVE).abs(0x4C, "ring")
    # (the mini's fight: it gone - the ring gone, off)
    a.label("rd_2").b(0xC9, RD_PH).br(0xD0, "rd_r").abs(0xAC, D1SLOT).abs(0xB9, 0x034F).b(0xC9, DMINI).br(0xF0, "rd_al")
    a.b(0xA0, 0x0B)
    a.label("rd_g").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "rd_gn").abs(0xB9, 0x00AC).b(0xC9, RD_ORB).br(0xD0, "rd_gn")
    a.b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("rd_gn").b(0x88).br(0xD0, "rd_g").abs(0x4C, "rd_off")
    a.label("rd_al").abs(0xAD, 0x066C).br(0xD0, "rd_r")              # (the clock: still)
    # (untouchable: the frames left; then its 10 health)
    a.abs(0xAD, D1CNT).br(0xF0, "rd_t").abs(0xCE, D1CNT).br(0xD0, "rd_t")
    a.abs(0xB9, 0x04BF).b(0x29, 0xDF).abs(0x99, 0x04BF).b(0xA9, SC2.hp(DMINI, RD_HP)).abs(0x99, 0x0485)
    a.label("rd_t").abs(0xEE, D1KILL).abs(0xEE, D1KILL)
    # (the fairies: $0C in the ring - its first's slot $0D - $0E on their way)
    a.b(0xA9, 0x00, 0x85, 0x0C, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("rd_c").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "rd_cn").abs(0xB9, 0x00AC).b(0xC9, RD_ORB).br(0xD0, "rd_cf")
    a.b(0xE6, 0x0C, 0x84, 0x0D).br(0xD0, "rd_cn")
    a.label("rd_cf").b(0xC9, RD_FLY).br(0xD0, "rd_cn").b(0xE6, 0x0E)
    a.label("rd_cn").b(0x88).br(0xD0, "rd_c")
    a.b(0xA5, 0x0C, 0x05, 0x0E).br(0xD0, "rd_some")
    # (none: the wait, then a new ring)
    a.abs(0xAD, D1SAVE).br(0xD0, "rd_w").b(0xA9, RD_WAIT).abs(0x8D, D1SAVE).b(0x60)
    a.label("rd_w").abs(0xCE, D1SAVE).br(0xD0, "rd_r2").abs(0x4C, "ring")
    a.label("rd_some").b(0xA9, 0x00).abs(0x8D, D1SAVE).b(0xA5, 0x0C).br(0xF0, "rd_r2")
    # (the ring: every RD_SHOT frames one off at Link)
    a.abs(0xCE, D1ROOM).br(0xD0, "rd_r2").b(0xA9, RD_SHOT).abs(0x8D, D1ROOM)
    a.b(0xA6, 0x0D, 0xB5, 0x70, 0x85, 0x04, 0xB5, 0x84, 0x85, 0x05).abs(0x20, "baim")
    a.b(0xA9, RD_FLY, 0x95, 0xAC)
    a.label("rd_r2").b(0x60)
    # RING: RD_N fairies puff in round the mini (each its place k at $0412)
    a.label("ring").b(0xA9, 0x00, 0x85, 0x0C)
    a.label("rg_l").abs(0x20, 0xFEBB).br(0xF0, "rg_r")
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, RD_ORB).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, 0xA9).abs(0x99, 0x04BF)
    a.b(0xA5, 0x0C, 0x0A, 0x0A, 0x0A).b(0x85, 0x0B, 0x0A, 0x0A, 0x18, 0x65, 0x0B).abs(0x99, 0x0412)   # (k * 40)
    a.abs(0xAE, D1SLOT).b(0xB5, 0x70).abs(0x99, 0x0070).b(0xB5, 0x84).abs(0x99, 0x0084)
    a.b(0xE6, 0x0C, 0xA5, 0x0C, 0xC9, RD_N).br(0x90, "rg_l")
    a.label("rg_r").b(0x60)
    _aim_code(a)
    return a


def _prfr9(org, rom, pr=PATRA):
    """(owner 2026-12-10) PRFR (bank 9, FN_PRFR through TO9): the Pink Devil Patra's play frame (PR above)."""
    from . import scaling as SC2
    ptile = _wram(rom, TILES + PAT_FRAME)
    a = Asm(org)
    # (owner 2026-12-13: only its own Patra's room on - another Patra's, or none, the gone path: left mid-dark, the
    # lights back, its tile the game's, before the next room's Patra)
    a.label("prfr").abs(0xAD, 0x0350)
    for t in pr:
        a.b(0xC9, t).br(0xF0, "pr_on")
    for t in PATRA:                     # (another form's Patra's room: its own fight's PATF, nothing)
        if t not in pr:
            a.b(0xC9, t).br(0xF0, "pr_r")
    # (gone: after the dark the lights back, its tile the game's, the fairies gone; off)
    a.abs(0xAD, PTIME).b(0xC9, 0x02).br(0x90, "pr_of").b(0xA9, ptile).abs(0x8D, TILES + PAT_FRAME).abs(0x20, "lite")
    a.b(0xA0, 0x0B)
    a.label("pr_fl").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "pr_fn").abs(0xB9, 0x00AC).b(0xC9, ROSE_ST).br(0x90, "pr_fn")
    a.b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("pr_fn").b(0x88).br(0xD0, "pr_fl")
    a.label("pr_of").b(0xA9, 0x02).abs(0x8D, PATF).b(0xA9, 0x00).abs(0x8D, PTIME)
    a.label("pr_r").b(0x60)
    # (its first frame: its eyes' health; the eyes' phase)
    a.label("pr_on").abs(0xAD, PTIME).br(0xD0, "pr_1").b(0xA0, 0x0B)
    a.label("pr_el").abs(0xB9, 0x034F).b(0xC9, ORBIT[0]).br(0xF0, "pr_eh").b(0xC9, ORBIT[1]).br(0xD0, "pr_en")
    a.label("pr_eh").b(0xA9, SC2.hp(ORBIT[1], PR_EYE_HP)).abs(0x99, 0x0485)
    a.label("pr_en").b(0x88).br(0xD0, "pr_el")
    a.b(0xA9, 0x00).abs(0x8D, D1CNT).abs(0x8D, D1SAVE).abs(0x8D, D1ROOM).abs(0x8D, D1KILL)
    a.b(0xA9, 0x01).abs(0x8D, PTIME).abs(0x8D, D1SLOT).b(0x60)
    # (the clock: still; the waves' timer)
    a.label("pr_1").abs(0xAD, 0x066C).br(0xD0, "pr_r").abs(0xAD, D1ROOM).br(0xF0, "pr_t0").abs(0xCE, D1ROOM)
    a.label("pr_t0").abs(0xAD, PTIME).b(0xC9, 0x01).br(0xF0, "pr_e")
    a.abs(0x4C, "pr_2")
    # (the eyes: $0E up)
    a.label("pr_e").b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("pr_cl").abs(0xB9, 0x034F).b(0xC9, ORBIT[0]).br(0xF0, "pr_ce").b(0xC9, ORBIT[1]).br(0xD0, "pr_cn")
    a.label("pr_ce").b(0xE6, 0x0E)
    a.label("pr_cn").b(0x88).br(0xD0, "pr_cl")
    a.b(0xA5, 0x0E).br(0xD0, "pr_ew")
    # (all gone: the dark; it a fairy twin, untouchable; three waves of 5)
    a.b(0xA9, 0x02).abs(0x8D, PTIME).b(0xA9, 0x03).abs(0x8D, D1SAVE).b(0xA9, PR_GAP2 // 2).abs(0x8D, D1ROOM)
    a.b(0xA9, FAIRY_TILES[0]).abs(0x8D, TILES + PAT_FRAME).b(0xA9, 0xFF).abs(0x8D, 0x04B3)
    a.b(0xA9, D1_DARK).abs(0x4C, "dpal")
    # (each 2nd one gone - the 2nd, 4th, 6th - its count / 2 twins due)
    a.label("pr_ew").b(0xA9, 0x08, 0x38, 0xE5, 0x0E, 0x85, 0x0F)
    a.label("pr_k").abs(0xAD, D1CNT).b(0xC5, 0x0F).br(0xB0, "pr_kf").abs(0xEE, D1CNT).abs(0xAD, D1CNT).b(0x4A)
    a.br(0xB0, "pr_k").b(0x18).abs(0x6D, D1SAVE).abs(0x8D, D1SAVE).abs(0x4C, "pr_k")
    a.label("pr_kf").abs(0xAD, D1SAVE).br(0xF0, "pr_r2").abs(0xAD, D1ROOM).br(0xD0, "pr_r2")
    a.abs(0xCE, D1SAVE).b(0xA9, PR_GAP1).abs(0x8D, D1ROOM).b(0xA9, 0x01).abs(0x4C, "pr_w")
    a.label("pr_r2").b(0x60)
    # (the dark's waves, then the ring)
    a.label("pr_2").b(0xC9, 0x02).br(0xD0, "pr_3").abs(0xAD, D1ROOM).br(0xD0, "pr_r2").abs(0xAD, D1SAVE).br(0xF0, "pr_rg")
    a.abs(0xCE, D1SAVE).b(0xA9, PR_GAP2).abs(0x8D, D1ROOM).b(0xA9, 0x05).abs(0x4C, "pr_w")
    a.label("pr_rg").b(0xA9, 0x03).abs(0x8D, PTIME).b(0xA9, PR_GAP2).abs(0x8D, D1ROOM).b(0xA9, 0x00, 0x85, 0x0C)
    a.label("rg_l").abs(0x20, 0xFEBB).br(0xF0, "pr_r2")
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, PR_ORB).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, 0xA9 & ~0x20).abs(0x99, 0x04BF)     # (the cloud; weapons touch them)
    a.b(0xA9, SC2.hp(BAT, PR_ORB_HP)).abs(0x99, 0x0485)
    a.b(0xA5, 0x0C, 0x0A, 0x0A, 0x0A).b(0x85, 0x0B, 0x0A, 0x0A, 0x18, 0x65, 0x0B).abs(0x99, 0x0412)   # (k * 40)
    a.abs(0xAD, 0x0071).abs(0x99, 0x0070).abs(0xAD, 0x0085).abs(0x99, 0x0084)
    a.b(0xE6, 0x0C, 0xA5, 0x0C, 0xC9, PR_N).br(0x90, "rg_l").b(0x60)
    # (the ring: its turn; $0E of them up - none: the end (it the sword's, its health); a wave each PR_GAP2 frames)
    a.label("pr_3").abs(0xEE, D1KILL).abs(0xEE, D1KILL).b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("pr_ol").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "pr_on2").abs(0xB9, 0x00AC).b(0xC9, PR_ORB).br(0xD0, "pr_on2")
    a.b(0xE6, 0x0E)
    a.label("pr_on2").b(0x88).br(0xD0, "pr_ol")
    a.abs(0xAD, PTIME).b(0xC9, 0x03).br(0xD0, "pr_4").b(0xA5, 0x0E).br(0xD0, "pr_3v")
    a.b(0xA9, 0x04).abs(0x8D, PTIME).b(0xA9, 0xFE).abs(0x8D, 0x04B3).b(0xA9, SC2.hp(PATRA[0], PR_HP)).abs(0x8D, 0x0486)
    a.b(0xA9, 0x00).abs(0x8D, D1ROOM)
    a.label("pr_4").abs(0xAD, D1ROOM).br(0xD0, "pr_r3").b(0xA9, PR_GAP2).abs(0x8D, D1ROOM).b(0xA9, 0x05).br(0xD0, "pr_w")
    a.label("pr_3v").abs(0xAD, D1ROOM).br(0xD0, "pr_r3").b(0xA9, PR_GAP2).abs(0x8D, D1ROOM)
    a.b(0xA9, 0x01, 0xA4, 0x0E, 0xC0, 0x04).br(0xB0, "pr_w").b(0xA9, 0x03)
    a.label("pr_w").b(0x85, 0x0C).abs(0x4C, "rwave")
    a.label("pr_r3").b(0x60)
    _rwave_code(a)
    _lite_code(a)
    return a


def _pgfr9(org, rt):
    """(owner 2026-12-10) PGFR (bank 9, FN_PGFR through TO9): the Pink Devil Gohma's play frame; PGLEG (FN_PGLEG from
    GPAL, the gate's argument its slot; $00 / $01 the side's place): a side of its legs, a fairy where its corner's is
    up (PG above)."""
    from . import scaling as SC2
    a = Asm(org)
    a.label("pgfr").abs(0xAD, 0x0350).b(0xC9, rt).br(0xF0, "pg_on")
    # (gone: the twins and corners gone, off)
    a.b(0xA0, 0x0B)
    a.label("pg_fl").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "pg_fn").abs(0xB9, 0x00AC).b(0xC9, ROSE_ST).br(0x90, "pg_fn")
    a.b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("pg_fn").b(0x88).br(0xD0, "pg_fl").b(0xA9, 0x00).abs(0x8D, PTIME)
    a.label("pg_r").b(0x60)
    # (its first frame: the four corners)
    a.label("pg_on").abs(0xAD, PTIME).b(0xC9, 0x80).br(0xD0, "pg_1").b(0xA9, 0x00, 0x85, 0x0C)
    a.label("pc_l").abs(0x20, 0xFEBB).br(0xF0, "pc_d")
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, PG_FAIRY).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, 0xA9 & ~0x20).abs(0x99, 0x04BF)     # (the cloud; weapons touch them)
    a.b(0xA9, SC2.hp(BAT, PG_FHP)).abs(0x99, 0x0485)
    a.b(0xA6, 0x0C, 0x8A).abs(0x99, 0x0412).abs(0xBD, "pcx").abs(0x99, 0x0070).abs(0xBD, "pcy").abs(0x99, 0x0084)
    a.b(0xE6, 0x0C, 0xA5, 0x0C, 0xC9, 0x04).br(0x90, "pc_l")
    a.label("pc_d").b(0xA9, 0x0F).abs(0x8D, D1CNT).b(0xA9, 0x00).abs(0x8D, D1SAVE).abs(0x8D, D1ROOM).abs(0x8D, D1KILL)
    a.b(0xA9, 0x81).abs(0x8D, PTIME).b(0x60)
    # (the clock: still; the waves' timer)
    a.label("pg_1").abs(0xAD, 0x066C).br(0xD0, "pg_r").abs(0xAD, D1ROOM).br(0xF0, "pg_t0").abs(0xCE, D1ROOM)
    a.label("pg_t0").abs(0xAD, PTIME).b(0xC9, 0x81).br(0xF0, "pg_c")
    # (the fight: its eye open; low, the bursts)
    a.b(0xA9, 0x40).abs(0x8D, 0x0445).b(0xA9, 0xFF).abs(0x8D, 0x042D)
    a.abs(0xAD, 0x0486).b(0xC9, SC2.hp(rt, PG_LOW) + 1).br(0xB0, "pg_w")
    a.abs(0xCE, D1KILL).br(0xD0, "pg_w").b(0xA9, PG_BURST).abs(0x8D, D1KILL)
    a.b(0xA9, 0x04, 0x85, 0x0D, 0xA9, 0x01, 0x85, 0x0E, 0xA9, 0x03, 0x85, 0x0C, 0xA5, 0x1A, 0x85, 0x0B).abs(0x4C, "rf_w")
    # (the corners: its eye shut, no shot; $0E the corners up - each one gone a wave due; none: the fight)
    a.label("pg_c").b(0xA9, 0x00).abs(0x8D, 0x0445).b(0xA9, 0xFF).abs(0x8D, 0x042D).b(0xA9, 0x41).abs(0x8D, 0x0381)
    a.b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("pg_cl").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "pg_cn").abs(0xB9, 0x00AC).b(0xC9, PG_FAIRY).br(0xD0, "pg_cn")
    a.abs(0xBE, 0x0412).abs(0xBD, "pcb").b(0x05, 0x0E, 0x85, 0x0E)
    a.label("pg_cn").b(0x88).br(0xD0, "pg_cl")
    a.b(0xA5, 0x0E, 0x49, 0xFF).abs(0x2D, D1CNT)
    a.label("pg_dl").br(0xF0, "pg_dd").b(0x4A).br(0x90, "pg_dl").abs(0xEE, D1SAVE).abs(0x4C, "pg_dl")
    a.label("pg_dd").b(0xA5, 0x0E).abs(0x8D, D1CNT).br(0xD0, "pg_w")
    a.b(0xA9, 0x82).abs(0x8D, PTIME).b(0xA9, SC2.hp(rt, PG_HP)).abs(0x8D, 0x0486).b(0xA9, 0x01).abs(0x8D, D1KILL)   # (low: a burst at once)
    # (a wave due and its timer out: 5 twins)
    a.label("pg_w").abs(0xAD, D1SAVE).br(0xF0, "pg_r2").abs(0xAD, D1ROOM).br(0xD0, "pg_r2")
    a.abs(0xCE, D1SAVE).b(0xA9, PG_GAP).abs(0x8D, D1ROOM).b(0xA9, 0x05, 0x85, 0x0C).abs(0x4C, "rwave")
    a.label("pg_r2").b(0x60)
    a.label("pcx").b(*[c[0] for c in PG_CORNERS])
    a.label("pcy").b(*[c[1] for c in PG_CORNERS])
    a.label("pcb").b(*[1 << k for k in range(4)])
    # PGLEG: the side (right: $00 past its x) - $0D; its leg frame's tile $0E; each of its two sprites ($0C) a fairy
    # (its corner up: the fairy's frames in turn, facing out) or the leg's tile (the second's + 2), palette 3
    a.label("pgleg").b(0xBA).abs(0xBD, 0x0106).b(0xAA)
    a.b(0xA5, 0x00, 0xD5, 0x70, 0xA9, 0x00, 0x2A, 0x85, 0x0D)
    a.abs(0xBC, 0x034F).abs(0xB9, FRAMES + 1).b(0x18, 0x69, 0x04, 0x65, 0x0D, 0xA8).abs(0xB9, TILES).b(0x85, 0x0E)
    a.b(0xA9, 0x00, 0x85, 0x0C)
    a.label("pl_l").b(0xA5, 0x0D, 0x0A, 0x05, 0x0C, 0xA8).abs(0xB9, "plb").abs(0x2D, D1CNT).br(0xF0, "pl_g")
    a.b(0xA5, 0x15, 0x29, 0x08, 0x4A, 0x4A, 0x18, 0x69, FAIRY_TILES[0], 0x85, 0x02)
    a.b(0xA4, 0x0D).abs(0xB9, "pla").b(0x85, 0x04).br(0xD0, "pl_p")
    a.label("pl_g").b(0xA5, 0x0E, 0xA4, 0x0C).br(0xF0, "pl_g0").b(0x18, 0x69, 0x02)
    a.label("pl_g0").b(0x85, 0x02, 0xA9, 0x03, 0x85, 0x04)
    a.label("pl_p").b(0xA5, 0x00, 0x48)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x00, 0x85, 0x07, 0x85, 0x0F, 0x86, 0x08, 0xA9, 0x08, 0x85, 0x0A).abs(0x20, 0x784E)   # ($0F: no flip)
    a.b(0x68, 0x18, 0x69, 0x08, 0x85, 0x00)
    a.b(0xE6, 0x0C, 0xA5, 0x0C, 0xC9, 0x02).br(0x90, "pl_l").b(0x60)
    a.label("plb").b(*PG_BITS)
    a.label("pla").b(0x43, 0x03)
    _rwave_code(a)
    return a


def _rose8(a, G, aqua: bool = True, man: bool = False) -> None:
    """(owner 2026-12-09) The rose forms' bank 8 code (the rose seeds' only): ROSE their colors, RWAVE a wave of fairy
    twins ($0C of them); the rose Aquamentus' (aqua): AQRO its init (out to gambit.enemies' OUT), ROFR the armed play
    frame (ROF); the rose Manhandla's (man, owner 2026-12-10): RMFR the armed play frame (MANF)."""
    from .enemies import _colors
    a.label("rose")
    _colors(a, ROSE_COLORS, "ro")
    a.b(0x60)
    if aqua:
        a.label("aqro").abs(0xAD, G.GFLAG).br(0xD0, "ro_o").abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", ROSE_AT))
        a.br(0x90, "ro_o").b(0xA9, 0x01).abs(0x8D, ROF).b(0xA9, ROSE_FIRST).abs(0x8D, ROT)
        a.b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).b(0xA9, SC.hp(AQUA, ROSE_HP)).abs(0x9D, 0x0485)
        a.abs(0x20, "rose").abs(0x20, "arm")
        a.label("ro_o").abs(0x4C, "out")
        # ROFR: it gone, off; the clock or a fairy up: nothing; the timer out: a wave ($0C fairies, $0D it, $0E its
        # health)
        a.label("rofr").b(0xA9, 0x00, 0x85, 0x0C, 0x85, 0x0D, 0xA0, 0x0B)
        a.label("rf_l").abs(0xB9, 0x034F).b(0xC9, AQUA).br(0xD0, "rf_b").abs(0xB9, 0x0485).b(0x85, 0x0E, 0xE6, 0x0D)
        a.label("rf_b").b(0xC9, BAT).br(0xD0, "rf_n").abs(0xB9, 0x00AC).b(0xC9, ROSE_ST).br(0xD0, "rf_n").b(0xE6, 0x0C)
        a.label("rf_n").b(0x88).br(0xD0, "rf_l")
        a.b(0xA5, 0x0D).br(0xD0, "rf_on").b(0xA9, 0x00).abs(0x8D, ROF).b(0x60)
        a.label("rf_on").abs(0xAD, 0x066C).b(0x05, 0x0C).br(0xD0, "rf_q").abs(0xCE, ROT).br(0xF0, "rf_go")
        a.label("rf_q").b(0x60)
        a.label("rf_go")
        (h1, g1), (h2, g2), (_, g3) = ROSE_GAPS
        a.b(0xA0, g3, 0xA5, 0x0E, 0xC9, h2).br(0x90, "rf_g").b(0xA0, g2, 0xC9, h1).br(0x90, "rf_g").b(0xA0, g1)
        a.label("rf_g").abs(0x8C, ROT)
        a.b(0xA5, 0x18, 0x29, 0x01, 0x18, 0x69, 0x04, 0x85, 0x0C).abs(0x4C, "rwave")    # (4 or 5)
    if man:
        # RMFR: its parts ($0E: the center and heads) gone, off; the clock or a fairy up: nothing; MPREV out: a wave
        # (ROSEM_WAVES by its heads)
        # (lag: its room already at the game's limit with its volleys - the look only every 4th frame, MPREV in 4s)
        # (owner 2026-12-10: the boomerang hits it - its parts' mask's BOOM_BIT off while not stunned: it stuns, and
        #  hurts with the Boomerang Emblem only, the game's own boomerang damage, 0 without; stunned, on: one hit a
        #  throw, the boomerang turned back with the game's clink - its parts have no hurt time of their own)
        a.label("rmfr").b(0xA0, 0x0B)
        a.label("rk_l").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "rk_n").abs(0xB9, 0x04B2).b(0x29, 0xFF ^ BOOM_BIT)
        a.abs(0xBE, 0x003D).br(0xF0, "rk_s").b(0x09, BOOM_BIT)
        a.label("rk_s").abs(0x99, 0x04B2)
        a.label("rk_n").b(0x88).br(0xD0, "rk_l")
        a.b(0xA5, 0x15, 0x29, 0x03).br(0xF0, "rm_go0").b(0x60)
        a.label("rm_go0").b(0xA9, 0x00, 0x85, 0x0C, 0x85, 0x0E, 0xA0, 0x0B)
        a.label("rm_l").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "rm_b").b(0xE6, 0x0E)
        a.label("rm_b").b(0xC9, BAT).br(0xD0, "rm_n").abs(0xB9, 0x00AC).b(0xC9, ROSE_ST).br(0xD0, "rm_n").b(0xE6, 0x0C)
        a.label("rm_n").b(0x88).br(0xD0, "rm_l")
        a.b(0xA5, 0x0E).br(0xD0, "rm_on").abs(0x8D, MANF).b(0x60)
        a.label("rm_on").abs(0xAD, 0x066C).b(0x05, 0x0C).br(0xD0, "rm_q").abs(0xCE, MPREV).br(0xF0, "rm_go")
        a.label("rm_q").b(0x60)
        a.label("rm_go").b(0xA9, ROSEM_GAP // 4).abs(0x8D, MPREV)
        a.b(0xA0, ROSEM_WAVES[1], 0xA5, 0x0E, 0xC9, 4).br(0x90, "rm_c").b(0xA0, ROSEM_WAVES[0])   # (its parts: 4 or
        a.label("rm_c").b(0x84, 0x0C)                                                             #  5, 3 or 4 heads)
    _rwave_code(a)


def _rwave_code(a) -> None:
    """RWAVE: $0C fairy twins; a random row, then a random step of 1-4 round the 7; each a random wall (bank 8's; bank
    9's own copy, the Pink Devil Patra's)."""
    a.label("rwave").b(0xA5, 0x19, 0x29, 0x07, 0xC9, 0x07).br(0x90, "rf_0").b(0xA9, 0x00)
    a.label("rf_0").b(0x85, 0x0D, 0xA5, 0x18, 0x4A, 0x29, 0x03, 0x18, 0x69, 0x01, 0x85, 0x0E, 0xA5, 0x1A, 0x85, 0x0B)
    a.label("rf_w").abs(0x20, 0xFEBB).br(0xF0, "rf_r")                   # (an empty slot: Y)
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, ROSE_ST).abs(0x99, 0x00AC)
    a.b(0xA9, 0x00).abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, 0xA9).abs(0x99, 0x04BF)    # (the spawn cloud; BAT's attribute)
    a.b(0xA6, 0x0D).abs(0xBD, "rrows").abs(0x99, 0x0084)
    a.b(0x46, 0x0B, 0xA9, 0x01, 0xA2, ROSE_X[0]).br(0xB0, "rf_d").b(0xA9, 0x02, 0xA2, ROSE_X[1])
    a.label("rf_d").abs(0x99, 0x0098).b(0x8A).abs(0x99, 0x0070)
    a.b(0xA5, 0x0D, 0x18, 0x65, 0x0E, 0xC9, 0x07).br(0x90, "rf_s").b(0xE9, 0x07)
    a.label("rf_s").b(0x85, 0x0D, 0xC6, 0x0C).br(0xD0, "rf_w")
    a.label("rf_r").b(0x60)
    a.label("rrows").b(*ROSE_ROWS)


def _aqua8(a, G) -> None:
    """The plum Aquamentus' bank 8 code (the plum seeds' only): AQP its init, AQV its volley, AFR its phases."""
    half = SC.hp(AQUA, AQP_HP) // 2
    # AQP (gambit.enemies' init for Aquamentus, X it; out to its OUT): not with Ganon; from AQP_AT, 12 health, its
    # colors, the frame armed
    a.label("aqp").b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).b(0xA5, 0x10).br(0xF0, "aqp_o")
    a.abs(0xAD, G.GFLAG).br(0xD0, "aqp_g").abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", AQP_AT)).br(0x90, "aqp_o")
    a.label("aqp_g").b(0xA9, 0x01).abs(0x8D, AQF).abs(0x8E, D1SLOT).b(0xA9, SC.hp(AQUA, AQP_HP)).abs(0x9D, 0x0485)
    a.abs(0x20, "purple").abs(0x20, "arm")
    a.label("aqp_o").abs(0x4C, "out")
    # AQV (FN_BAT from its volley, ESLOT it): 3 bats from it at Link, the 2nd and 3rd fanned (+-AQ_FAN on y)
    a.label("aqv").b(0xA9, 0x00).abs(0x8D, AQI)
    a.label("av_l").abs(0xAE, ESLOT).abs(0xAC, ESLOT).abs(0x20, "bfrom").abs(0xEC, ESLOT).br(0xF0, "av_r")
    a.abs(0xAD, AQI).br(0xF0, "av_n").b(0xC9, 0x01).br(0xF0, "av_u")
    a.abs(0xBD, 0x0444).b(0x38, 0xE9, AQ_FAN).abs(0x9D, 0x0444).abs(0xBD, 0x0437).b(0xE9, 0x00).abs(0x9D, 0x0437)
    a.abs(0x4C, "av_n")
    a.label("av_u").abs(0xBD, 0x0444).b(0x18, 0x69, AQ_FAN).abs(0x9D, 0x0444).abs(0xBD, 0x0437).b(0x69, 0x00).abs(0x9D, 0x0437)
    from .relics import BSTONE, STONE_BIT         # (owner 2026-12-06: the Stone of Aquamentus, owned: one bat)
    a.label("av_n").abs(0xEE, AQI).b(0xA9, STONE_BIT["stone of aquamentus"]).abs(0x2D, BSTONE).br(0xD0, "av_r")
    a.abs(0xAD, AQI).b(0xC9, 0x03).br(0x90, "av_l")
    a.label("av_r").abs(0xAE, ESLOT).b(0x60)
    # AFR (the play frame, AQF): 1 the fight (half health: the dark), 2 the dark, 3 back (the edge bats)
    a.label("afr").abs(0xAE, D1SLOT).abs(0xAD, AQF).b(0xC9, 0x02).br(0xD0, "af_13").abs(0x4C, "af_2")
    a.label("af_13").abs(0xBD, 0x034F).b(0xC9, AQUA).br(0xF0, "af_on")
    a.label("af_off").b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).b(0x60)               # (gone: off)
    a.label("af_on").abs(0xAD, AQF).b(0xC9, 0x01).br(0xD0, "af_3")
    a.abs(0xBD, 0x0485).br(0xF0, "af_r").b(0xC9, half + 1).br(0xB0, "af_r")             # (dying; above half)
    a.abs(0x8D, D1SAVE).b(0xA9, BAT).abs(0x9D, 0x034F).b(0xA9, 0x03, 0x95, 0xAC)          # (vanished: a still BAT)
    a.abs(0xAD, KILLS).abs(0x8D, D1KILL).b(0xA5, 0xEB).abs(0x8D, D1ROOM)
    a.b(0xA9, 0x00).abs(0x8D, AQN).abs(0x8D, AQK).b(0xA9, AQ_FIRST).abs(0x8D, AQT).b(0xA9, 0x02).abs(0x8D, AQF)
    a.b(0xA9, D1_DARK).abs(0x4C, "dpal")
    a.label("af_r").b(0x60)
    a.label("af_3").abs(0xAD, 0x066C).br(0xD0, "af_r").abs(0xCE, AQT).br(0xD0, "af_r").b(0xA9, AQ_EDGE).abs(0x8D, AQT)
    a.abs(0x4C, "ebat")                                                                 # (an edge bat)
    # (the dark: Link gone, the lights back, off; the kills pinned; the Keese counted (young: immune), statue fire gone)
    a.label("af_2").b(0xA5, 0xEB).abs(0xCD, D1ROOM).br(0xF0, "af_in")
    a.b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).abs(0x4C, "lite")
    a.label("af_in").abs(0xAD, D1KILL).abs(0x8D, KILLS).b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0D)
    a.abs(0xAD, AQT).b(0xC9, AQ_GAP - AQ_YOUNG).br(0x90, "af_y").b(0xA9, 0x20, 0x85, 0x0D)
    a.label("af_y").b(0xA0, 0x0B)
    a.label("af_kl").abs(0xB9, 0x034F).b(0xC9, KEESE).br(0xD0, "af_kf").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04BF).b(0x29, 0xDF, 0x05, 0x0D).abs(0x99, 0x04BF).abs(0x4C, "af_kn")
    a.label("af_kf").b(0xC9, 0x55).br(0xD0, "af_kn").b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("af_kn").b(0x88).br(0xD0, "af_kl")
    a.abs(0xAD, AQN).b(0x38, 0xE5, 0x0E).br(0xB0, "af_d").b(0xA9, 0x00)                 # (killed: made - left)
    a.label("af_d").b(0xC9, AQ_CAP + 1).br(0x90, "af_c").b(0xA9, AQ_CAP)
    a.label("af_c").abs(0x8D, AQK)
    a.abs(0xAD, AQN).b(0xC9, AQ_KEESE).br(0xB0, "af_all")
    a.abs(0xAD, 0x066C).br(0xD0, "af_dk").abs(0xCE, AQT).br(0xD0, "af_dk")
    a.b(0xA5, 0x1A, 0x29, 0x7F, 0x18, 0x69, 0x30, 0x85, 0x02)                           # (x $30-$AF,
    a.b(0xA5, 0x1B, 0x29, 0x3F, 0x18, 0x69, 0x70, 0x85, 0x03)                           #  y $70-$AF)
    a.b(0xA5, 0x02, 0x38, 0xE5, 0x70).abs(0x20, "babs").b(0xC9, AQ_NEAR).br(0xB0, "af_sp")
    a.b(0xA5, 0x03, 0x38, 0xE5, 0x84).abs(0x20, "babs").b(0xC9, AQ_NEAR).br(0xB0, "af_sp")
    a.b(0xA9, 0x01).abs(0x8D, AQT).br(0xD0, "af_dk")                                     # (near Link: next frame)
    a.label("af_sp").b(0xA9, AQ_GAP).abs(0x8D, AQT).abs(0xEE, AQN).b(0xA9, 0x01).abs(0x20, "kspawn")
    a.label("af_dk").b(0xA5, 0x15, 0x29, 0x1F).br(0xD0, "af_r2").b(0xA9, D1_DARK).abs(0x4C, "dpal")
    a.label("af_r2").b(0x60)
    a.label("af_all").abs(0xAD, AQT).br(0xF0, "af_a0").abs(0xCE, AQT)   # (owner 2026-12-05: the last Keese's young
    a.label("af_a0").b(0xA5, 0x0E).br(0xD0, "af_dk")                      #  frames run out too: it was immune for good)
    # (all made and dead: it again, with the health it had; the lights)
    a.abs(0xAE, D1SLOT).b(0xA9, AQUA).abs(0x9D, 0x034F).abs(0xAD, D1SAVE).abs(0x9D, 0x0485).b(0xA9, 0x00, 0x95, 0xAC)
    a.abs(0xAD, ATTR + AQUA).abs(0x9D, 0x04BF).b(0xA9, 0x40, 0x95, 0x28)
    a.b(0xA9, 0x00).abs(0x8D, AQK).b(0xA9, 0x03).abs(0x8D, AQF).b(0xA9, AQ_EDGE).abs(0x8D, AQT)
    a.abs(0x4C, "lite")


def _aquad8(a, G) -> None:
    """(owner 2026-12-11) The dark Aquamentus' bank 8 code (the dark seeds' only): DAQ its init, DAFR its phases
    (DAQ above)."""
    half = SC.hp(AQUA, DAQ_HP) // 2
    # DAQ (gambit.enemies' init for Aquamentus, X it; out to its OUT): from DAQ_AT (or Ganon's), 10 health, the
    # Darkernut's colors, the flames' touch DAQ_DMG, the frame armed
    a.label("aqd").b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).b(0xA5, 0x10).br(0xF0, "aqd_o")
    a.abs(0xAD, G.GFLAG).br(0xD0, "aqd_g").abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", DAQ_AT)).br(0x90, "aqd_o")
    a.label("aqd_g").b(0xA9, 0x01).abs(0x8D, AQF).abs(0x8E, D1SLOT).b(0xA9, SC.hp(AQUA, DAQ_HP)).abs(0x9D, 0x0485)
    a.b(0xA9, DAQ_DMG).abs(0x8D, DMG + BAT).abs(0x20, "brown").abs(0x20, "arm")
    a.label("aqd_o").abs(0x4C, "out")
    # DAFR (the play frame, AQF): 1 the fight (half health: the dark), 2 the dark's rounds, 3 back (DAQ_KEEP flames)
    a.label("dafr").abs(0xAE, D1SLOT).abs(0xAD, AQF).b(0xC9, 0x02).br(0xD0, "dqa_13").abs(0x4C, "dqa_2")
    a.label("dqa_13").abs(0xBD, 0x034F).b(0xC9, AQUA).br(0xF0, "dqa_on")
    a.label("dqa_off").b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).b(0x60)
    a.label("dqa_on").abs(0xAD, AQF).b(0xC9, 0x01).br(0xD0, "dqa_3")
    a.abs(0xBD, 0x0485).br(0xF0, "dqa_r").b(0xC9, half + 1).br(0xB0, "dqa_r")             # (dying; above half)
    a.abs(0x8D, D1SAVE).b(0xA9, BAT).abs(0x9D, 0x034F).b(0xA9, 0x03, 0x95, 0xAC)          # (vanished: a still BAT)
    a.abs(0xAD, KILLS).abs(0x8D, D1KILL).b(0xA5, 0xEB).abs(0x8D, D1ROOM)
    a.b(0xA9, 0x00).abs(0x8D, AQN).abs(0x8D, D1CNT).b(0xA9, DAQ_FIRST).abs(0x8D, AQT).b(0xA9, 0x02).abs(0x8D, AQF)
    a.b(0xA9, D1_DARK).abs(0x4C, "dpal")
    a.label("dqa_r").b(0x60)
    # (3: back - the flames' beams, DAQ_KEEP up)
    a.label("dqa_3").abs(0x20, "dqb").abs(0x20, "dqc").b(0xC9, DAQ_KEEP).br(0xB0, "dqa_r")
    a.abs(0xAD, 0x066C).br(0xD0, "dqa_r").abs(0xCE, AQT).br(0xD0, "dqa_r").b(0xA9, DAQ_STAG).abs(0x8D, AQT)
    a.abs(0x4C, "dqs")
    # (2: the dark - Link gone, the lights back, off; the kills pinned; the beams; the rounds)
    a.label("dqa_2").b(0xA5, 0xEB).abs(0xCD, D1ROOM).br(0xF0, "dqa_in")
    a.b(0xA9, 0x00).abs(0x8D, AQF).abs(0x8D, AQK).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0x4C, "lite")
    a.label("dqa_in").abs(0xAD, D1KILL).abs(0x8D, KILLS).abs(0x20, "dqb").abs(0x20, "dqc").b(0x85, 0x0E)
    a.abs(0xAD, D1CNT).br(0xD0, "dqa_sp")                                                  # (the round's still made)
    a.b(0xA5, 0x0E).br(0xD0, "dqa_dk")                                                   # (its flames burning)
    a.abs(0xAD, AQN).b(0xC9, DAQ_ROUNDS).br(0xB0, "dqa_all")
    a.abs(0xAD, 0x066C).br(0xD0, "dqa_dk").abs(0xCE, AQT).br(0xD0, "dqa_dk")
    a.abs(0xEE, AQN).b(0xA9, DAQ_N).abs(0x8D, D1CNT).b(0xA9, 0x01).abs(0x8D, AQT)         # (the next round)
    a.label("dqa_sp").abs(0xAD, 0x066C).br(0xD0, "dqa_dk").abs(0xCE, AQT).br(0xD0, "dqa_dk")
    a.b(0xA9, 0x01).abs(0x8D, AQT).abs(0x20, "dqs").br(0x90, "dqa_dk")                   # (none made: next frame)
    a.b(0xA9, DAQ_STAG).abs(0x8D, AQT).abs(0xCE, D1CNT).br(0xD0, "dqa_dk")
    a.b(0xA9, DAQ_GAP).abs(0x8D, AQT)                                                   # (the round's all out)
    a.label("dqa_dk").b(0xA5, 0x15, 0x29, 0x1F).br(0xD0, "dqa_r2").b(0xA9, D1_DARK).abs(0x4C, "dpal")
    a.label("dqa_r2").b(0x60)
    # (all the rounds done and gone: it again, with the health it had; the lights)
    a.label("dqa_all").abs(0xAE, D1SLOT).b(0xA9, AQUA).abs(0x9D, 0x034F).abs(0xAD, D1SAVE).abs(0x9D, 0x0485)
    a.b(0xA9, 0x00, 0x95, 0xAC).abs(0xAD, ATTR + AQUA).abs(0x9D, 0x04BF).b(0xA9, 0x40, 0x95, 0x28)
    a.b(0xA9, 0x03).abs(0x8D, AQF).b(0xA9, DAQ_GAP).abs(0x8D, AQT).abs(0x4C, "lite")
    # DQC: A = our flames, burning or waiting to (BAT state 2 or 0 - not 3, it vanished; Y lost)
    a.label("dqc").b(0xA9, 0x00, 0x85, 0x0F, 0xA0, 0x0B)
    a.label("dqc_l").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "dqc_n").abs(0xB9, 0x00AC).br(0xF0, "dqc_y")
    a.b(0xC9, 0x02).br(0xD0, "dqc_n")
    a.label("dqc_y").b(0xE6, 0x0F)
    a.label("dqc_n").b(0x88).br(0xD0, "dqc_l").b(0xA5, 0x0F, 0x60)
    # DQS: a flame at a random square away from Link (C set: made; C clear: none this frame - too near, no slot)
    a.label("dqs").b(0xA5, 0x1A, 0x29, 0x0F, 0xA8).abs(0xB9, "dqt_x").b(0x85, 0x02)
    a.b(0xA5, 0x1B, 0x29, 0x07, 0xA8).abs(0xB9, "dqt_y").b(0x85, 0x03)
    a.b(0xA5, 0x02, 0x38, 0xE5, 0x70).abs(0x20, "babs").b(0xC9, DAQ_NEAR).br(0xB0, "dqs_ok")
    a.b(0xA5, 0x03, 0x38, 0xE5, 0x84).abs(0x20, "babs").b(0xC9, DAQ_NEAR).br(0xB0, "dqs_ok")
    a.label("dqs_no").b(0x18, 0x60)
    a.label("dqs_ok").abs(0x20, 0xFEBB).br(0xF0, "dqs_no").b(0x98, 0xAA, 0xA9, BAT).abs(0x20, 0xFEB3)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).abs(0xAD, ATTR + BAT).abs(0x9D, 0x04BF)
    a.b(0xA9, 0x00, 0x95, 0xAC, 0xA5, 0x02, 0x95, 0x70, 0xA5, 0x03, 0x95, 0x84)   # (waiting: the game's init
    a.b(0x38, 0x60)                                                                    #  sets the wait, $28)
    # DQF (FN_BAT's start for a BAT, X it; the fight on): the flame, FLAME_T frames
    a.label("dqf").b(0xA9, 0x02, 0x95, 0xAC, 0xA9, FLAME_T, 0x95, 0x28, 0x60)
    # DQB: each of our flames on its last frame (its timer 1 or 0; not on the clock): gone, in two beams two
    # different ways ($09 the scan, $0D the flame)
    a.label("dqb").abs(0xAD, 0x066C).br(0xD0, "dqb_r").b(0xA9, 0x0B, 0x85, 0x09)
    a.label("dqb_l").b(0xA4, 0x09).abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "dqb_n").abs(0xB9, 0x00AC).b(0xC9, 0x02)
    a.br(0xD0, "dqb_n").abs(0xB9, 0x0028).b(0xC9, 0x02).br(0xB0, "dqb_n")
    a.b(0x84, 0x0D, 0xA5, 0x1A, 0x29, 0x03, 0x85, 0x0A, 0xA8).abs(0xB9, "dqt_d").b(0x85, 0x0C).abs(0x20, "dqm")
    a.b(0xA5, 0x1B, 0x29, 0x01, 0x38, 0x65, 0x0A, 0x29, 0x03, 0xA8).abs(0xB9, "dqt_d").b(0x85, 0x0C).abs(0x20, "dqm")
    a.b(0xA4, 0x0D, 0xA9, 0x00).abs(0x99, 0x034F)                                       # (the flame gone)
    a.label("dqb_n").b(0xC6, 0x09).br(0xD0, "dqb_l")
    a.label("dqb_r").b(0x60)
    # DQM: a red Wizzrobe's beam from slot $0D, way $0C (counted in the game's $034C, its cap of 4 not ours; X, Y lost)
    a.label("dqm").abs(0x20, 0xFEBB).br(0xF0, "dqm_x").abs(0xEE, 0x034C)     # (counted, not capped: each flame's two)
    a.b(0x98, 0xAA, 0xA9, 0x59).abs(0x20, 0xFEB3).b(0xA9, 0x10, 0x95, 0xAC, 0xA9, 0x00, 0x95, 0x28)
    a.b(0xA5, 0x0C, 0x95, 0x98, 0xA4, 0x0D).abs(0xB9, 0x0070).b(0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84)
    a.b(0xA9, 0x04).abs(0x8D, 0x0604)                                                  # (the Wizzrobe's sound)
    a.label("dqm_x").b(0x60)
    a.label("dqt_x").b(*DAQ_XS)
    a.label("dqt_y").b(*DAQ_YS)
    a.label("dqt_d").b(*DAQ_DIRS)


def _traps8(a, rom, dig: bool) -> None:
    """The jade family's traps (bank 8; a jade seed's only): JADE its colors, TR_ON / JG_BACK the traps jade and 2
    hearts / the game's again, TR_OFF ours gone, TMOVE ours moved ($0D the big jade Digdogger's slot, $FF none: a trap
    on it, its split - dig only), TPAIR_V / TPAIR_H a pair above and below / left and right of Link, TSPAWN (A where,
    Y its way)."""
    tf, tn = _frames(rom, TRAP)[0], 1                              # (both trap types' one frame: $49 has none of its
    assert _frames(rom, TRAP + 1) == (tf, 1), _frames(rom, TRAP + 1)  #  own in the table, $4A's is it)
    tpal, tdmg = [_wram(rom, PALT + tf + k) for k in range(tn)], _wram(rom, DMG + TRAP)
    a.label("tr_on")
    _pals(a, "tr_p", tf, tn, 0x03)                                   # (owner 2026-12-05: the traps jade, JADE_DMG)
    a.b(0xA9, JADE_DMG).abs(0x8D, DMG + TRAP).b(0x60)
    a.label("jg_back")                                               # (the game's traps again: their palette, harm)
    for k, v in enumerate(tpal):
        a.b(0xA9, v).abs(0x8D, PALT + tf + k)
    a.b(0xA9, tdmg).abs(0x8D, DMG + TRAP)
    a.label("tr_off").b(0xA0, 0x0B)                                  # (ours gone)
    a.label("to_l").abs(0xB9, 0x034F).b(0xC9, TRAP).br(0xD0, "to_n").abs(0xB9, 0x0437).br(0xF0, "to_n")
    a.b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("to_n").b(0x88).br(0xD0, "to_l").b(0x60)
    a.label("jade").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "ja_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + JADE_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("ja_r").b(0x60)
    # TMOVE: charging at speed 0 (their own touch and draw, not their move), slid JADE_SPD a frame; at the stop gone
    a.label("tmove").b(0xA0, 0x0B)
    a.label("tm_l").abs(0xB9, 0x034F).b(0xC9, TRAP).br(0xD0, "tm_nj").abs(0xB9, 0x0405).br(0xD0, "tm_nj")
    a.abs(0xB9, 0x0437).br(0xD0, "tm_go")
    a.label("tm_nj").abs(0x4C, "tm_n")
    a.label("tm_go").b(0xA9, 0x01).abs(0x99, 0x00AC).b(0xA9, 0x00).abs(0x99, 0x03BC)
    a.abs(0xB9, 0x0437).b(0x29, 0x02).br(0xD0, "tm_hz")
    a.b(0xA9, 0x04).abs(0xBE, 0x0437).br(0x10, "tm_dw").b(0xA9, 0x08)
    a.label("tm_dw").abs(0x99, 0x0098).abs(0xB9, 0x0437).br(0x30, "tm_up")
    a.abs(0xB9, 0x0084).b(0x18, 0x69, JADE_SPD).abs(0x99, 0x0084).abs(0xD9, 0x0444).br(0xB0, "tm_del").br(0x90, "tm_h")
    a.label("tm_up").abs(0xB9, 0x0084).b(0x38, 0xE9, JADE_SPD).abs(0x99, 0x0084).abs(0xD9, 0x0444).br(0xF0, "tm_del")
    a.br(0x90, "tm_del").br(0xB0, "tm_h")
    a.label("tm_hz").b(0xA9, 0x01).abs(0xBE, 0x0437).br(0x10, "tm_rt").b(0xA9, 0x02)
    a.label("tm_rt").abs(0x99, 0x0098).abs(0xB9, 0x0437).br(0x30, "tm_lf")
    a.abs(0xB9, 0x0070).b(0x18, 0x69, JADE_SPD).abs(0x99, 0x0070).abs(0xD9, 0x0444).br(0xB0, "tm_del").br(0x90, "tm_h")
    a.label("tm_lf").abs(0xB9, 0x0070).b(0x38, 0xE9, JADE_SPD).abs(0x99, 0x0070).abs(0xD9, 0x0444).br(0xF0, "tm_del")
    a.br(0x90, "tm_del")
    a.label("tm_h")
    if dig:                             # (a trap on the big jade Digdogger: its split)
        a.b(0xA6, 0x0D).br(0x30, "tm_n").abs(0xAD, JDF).b(0xC9, 0x01).br(0xD0, "tm_n")
        a.abs(0xAD, USED_FLUTE).br(0xD0, "tm_n")
        a.abs(0xB9, 0x0070).b(0x38, 0xF5, 0x70, 0x18, 0x69, 0x10, 0xC9, 0x30).br(0xB0, "tm_n")
        a.abs(0xB9, 0x0084).b(0x38, 0xF5, 0x84, 0x18, 0x69, 0x10, 0xC9, 0x30).br(0xB0, "tm_n")
        a.b(0xA9, 0x01).abs(0x8D, USED_FLUTE).b(0xA9, 0x02).abs(0x8D, JDF)
    a.abs(0x4C, "tm_n")
    a.label("tm_del").b(0xA9, 0x00).abs(0x99, 0x034F)
    a.label("tm_n").b(0x88).br(0xF0, "tm_x").abs(0x4C, "tm_l")
    a.label("tm_x").b(0x60)
    # TPAIR_V / TPAIR_H (Link's JADE_GAP above and below / left and right, in the room)
    a.label("tpair_v").b(0xA5, 0x84, 0x38, 0xE9, JADE_GAP).br(0x90, "tv_b").b(0xC9, 0x5D).br(0x90, "tv_b")
    a.b(0xA0, 0x01).abs(0x20, "tspawn")
    a.label("tv_b").b(0xA5, 0x84, 0x18, 0x69, JADE_GAP).br(0xB0, "tv_r").b(0xC9, 0xC6).br(0xB0, "tv_r")
    a.b(0xA0, 0x81).abs(0x4C, "tspawn")
    a.label("tv_r").b(0x60)
    a.label("tpair_h").b(0xA5, 0x70, 0x38, 0xE9, JADE_GAP).br(0x90, "th_b").b(0xC9, 0x20).br(0x90, "th_b")
    a.b(0xA0, 0x02).abs(0x20, "tspawn")
    a.label("th_b").b(0xA5, 0x70, 0x18, 0x69, JADE_GAP).br(0xB0, "tv_r").b(0xC9, 0xD1).br(0xB0, "tv_r")
    a.b(0xA0, 0x82).abs(0x4C, "tspawn")
    # TSPAWN: its init done ($0492 0: the game's would place a formation), its attribute the type's (both halves)
    a.label("tspawn").b(0x48, 0x98, 0x48, 0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)             # (TRAP_MAX out at most: lag)
    a.label("ts_c").abs(0xB9, 0x034F).b(0xC9, TRAP).br(0xD0, "ts_cn").abs(0xB9, 0x0437).br(0xF0, "ts_cn").b(0xE6, 0x0E)
    a.label("ts_cn").b(0x88).br(0xD0, "ts_c").b(0xA5, 0x0E, 0xC9, TRAP_MAX).br(0xB0, "ts_f")
    a.abs(0x20, 0xFEBB).br(0xF0, "ts_f").b(0x98, 0xAA, 0xA9, TRAP)
    a.abs(0x20, 0xFEB3).b(0xA9, 0x00).abs(0x9D, 0x0492).b(0x95, 0xAC).b(0xA9, 0x41).abs(0x9D, 0x0405)
    a.b(0xA9, TRAP_PUFF, 0x95, 0x28)                                                       # (the jade puff first)
    a.abs(0xAD, ATTR + TRAP).abs(0x9D, 0x04BF)
    a.b(0x68).abs(0x9D, 0x0437).b(0x29, 0x02).br(0xD0, "ts_h")
    a.b(0x68, 0x95, 0x84, 0xA5, 0x70, 0x95, 0x70, 0xA5, 0x84).abs(0x9D, 0x0444).b(0x60)     # (up-down: Link's x)
    a.label("ts_h").b(0x68, 0x95, 0x70, 0xA5, 0x84, 0x95, 0x84, 0xA5, 0x70).abs(0x9D, 0x0444).b(0x60)   # (his y)
    a.label("ts_f").b(0x68, 0x68, 0x60)


def _jade8(a, rom) -> None:
    """The jade Digdogger's bank 8 code (the jade seeds' only): DIG its init, DMINI its minis', DFR its frame."""
    a.label("dig").b(0xA5, 0x10).br(0xF0, "jg_n").abs(0x20, "blvl").b(0xC9, SC.lv("digdogger", JADE_AT)).br(0x90, "jg_n")
    a.b(0xA9, 0x01).abs(0x8D, JDF).b(0xA9, JADE_TIMES[0]).abs(0x8D, JT).abs(0x20, "jade").abs(0x20, "tr_on")
    a.abs(0x4C, "arm")
    a.label("jg_n").b(0xA9, 0x00).abs(0x8D, JDF).b(0x60)
    a.label("dmini").abs(0xAD, JDF).br(0xF0, "jm_r").abs(0xBD, 0x04B2).b(0x09, 0x08).abs(0x9D, 0x04B2)  # (no bombs)
    a.label("jm_r").b(0x60)
    # DFR: $0C how many up, $0D the big one's slot ($FF none)
    a.label("dfr").b(0xA9, 0x00, 0x85, 0x0C, 0xA9, 0xFF, 0x85, 0x0D, 0xA0, 0x0B)
    a.label("jf_l").abs(0xB9, 0x034F).b(0xC9, DIG).br(0xD0, "jf_m").b(0xE6, 0x0C, 0x84, 0x0D).br(0xD0, "jf_n")
    a.label("jf_m").b(0xC9, DMINI).br(0xD0, "jf_n").b(0xE6, 0x0C)
    a.abs(0xB9, 0x04B2).b(0x09, 0x08).abs(0x99, 0x04B2)           # (a mini: no bomb's harm; the split makes them)
    a.label("jf_n").b(0x88).br(0xD0, "jf_l")
    a.b(0xA5, 0x0C).br(0xD0, "jf_on")
    a.abs(0x8D, JDF).abs(0x4C, "jg_back")                            # (none left: off, the game's traps', ours gone)
    # (the recorder: its shrink undone, unless a trap's; the split done: 1 again)
    a.label("jf_on").abs(0xAD, JDF).b(0xC9, 0x02).br(0xF0, "jf_2").abs(0xAD, USED_FLUTE).br(0xF0, "jf_t")
    a.b(0xA9, 0x00).abs(0x8D, USED_FLUTE).b(0xA6, 0x0D).br(0x30, "jf_t").b(0xA9, 0x00).abs(0x9D, 0x046B).b(0x95, 0x28)
    a.abs(0x4C, "jf_t")
    a.label("jf_2").b(0xA5, 0x0D).br(0x10, "jf_t").b(0xA9, 0x01).abs(0x8D, JDF)
    a.label("jf_t").abs(0x20, "tmove")
    # (a pair: the clock, nothing; the timer by how many are up)
    a.abs(0xAD, 0x066C).br(0xD0, "jt_r").abs(0xCE, JT).br(0xD0, "jt_r")
    a.b(0xA6, 0x0C, 0xE0, len(JADE_TIMES) + 1).br(0x90, "jt_c").b(0xA2, len(JADE_TIMES))
    a.label("jt_c").b(0xCA).abs(0xBD, "jtimes").abs(0x8D, JT).abs(0x4C, "tpair_v")
    a.label("jt_r").b(0x60)
    a.label("jtimes").b(*JADE_TIMES)


def _frost8(a, rom, aq: bool, dg: bool, FRF: int) -> None:
    """(owner 2026-12-06) The frost family's bank 8 code (a frost seed's only): AQFR the frost Aquamentus' init (out to
    gambit.enemies' OUT), DIG / DMINI the frost Digdogger's, FRFR the frame (DFR when FRF is DIGF), FROST its colors."""
    from .enemies import BOMB, BOMB_DMG, ROCKB
    FRT = AQK if FRF == AQF else DFLUTE
    fb_dmg = _wram(rom, DMG + 0x55)
    dg_dmg, dm_dmg = _wram(rom, DMG + DIG), _wram(rom, DMG + DMINI)
    from . import ganon as G
    if aq:      # (not with Ganon: his helper's the game's)
        a.label("aqfr").b(0xA9, 0x00).abs(0x9D, 0x046B).b(0xA9, RUSH_T).abs(0x9D, 0x045E)   # (its rush: AQMV)
        a.abs(0xAD, G.GFLAG).br(0xD0, "aqf_g").abs(0x20, "blvl").b(0xC9, SC.lv("aquamentus", AQP_AT))
        a.br(0x90, "aqf_o").label("aqf_g").abs(0x20, "fr_on").abs(0x20, "arm")
        a.b(0xA9, SC.hp(AQUA, FROST_AQ_HP)).abs(0x9D, 0x0485)
        a.label("aqf_o").abs(0x4C, "out")
    if dg:
        a.label("dig").b(0xA5, 0x10).br(0xF0, "dgf_o").abs(0x20, "blvl").b(0xC9, SC.lv("digdogger", JADE_AT))
        a.br(0x90, "dgf_o").abs(0x20, "fr_on").abs(0x4C, "arm")
        a.label("dgf_o").b(0x60)
        a.label("dmini").b(0x60)
        if FRF != DIGF:
            a.label("dfr").b(0x60)          # (fr1d's: never, DIGF stays 0)
    # FR_ON: the flag, the timer, its colors, the damage table's ice
    a.label("fr_on").b(0xA9, 0x01).abs(0x8D, FRF).b(0xA9, FROST_T).abs(0x8D, FRT)
    a.b(0xA9, FROST_TOUCH).abs(0x8D, DMG + BAT).b(0xA9, FROST_BLAST).abs(0x8D, DMG + BOMB)
    a.b(0xA9, FROST_HIT).abs(0x8D, DMG + 0x55).abs(0x8D, DMG + DIG).abs(0x8D, DMG + DMINI)
    # FROST: palettes 3 (theirs, the flames') and 2 (the blasts': gambit.enemies' red bomb draws in 2) ice
    a.label("frost").abs(0xAD, G.GFLAG).br(0xD0, "fo_r").b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, "fo_r").abs(0x8D, PALF).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + FROST_COLORS + (0x3F, 0x19, 0x03) + FROST_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 13).b(0x8A, 0x18, 0x69, 0x0C).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("fo_r").b(0x60)
    # FROST_BACK: palette 2 the level's again (LevelInfo's, WRAM PAL2)
    a.label("fr_back").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x19, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    for k in range(3):
        a.abs(0xAD, PAL2 + k).abs(0x9D, BUF + 4 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    # FRFR (the play frame, FRF): none of them left: off, the game's damage back; a blast by Link: frozen; the clock:
    # nothing more; the timer out: an ice flame ($0C the flames up)
    a.label("dfr" if FRF == DIGF else "frfr").b(0xA9, 0x00, 0x85, 0x0C, 0x85, 0x0D, 0xA0, 0x0B)
    a.label("ff_l").abs(0x20, "ff_one").b(0x88).br(0xD0, "ff_l")
    a.b(0xA5, 0x0D).br(0xD0, "ff_on")
    a.b(0xA9, 0x00).abs(0x8D, FRF).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT).abs(0xAD, DMG + ROCKB).abs(0x8D, DMG + BOMB)   # (ROCKB's: the Amulet of Blast Protection's half, as the game's)
    a.b(0xA9, fb_dmg).abs(0x8D, DMG + 0x55).b(0xA9, dg_dmg).abs(0x8D, DMG + DIG).b(0xA9, dm_dmg).abs(0x8D, DMG + DMINI)
    a.abs(0x4C, "fr_back")
    a.label("ff_q").b(0x60)
    a.label("ff_on").abs(0xAD, 0x066C).br(0xD0, "ff_q").abs(0xCE, FRT).br(0xD0, "ff_q")
    a.b(0xA9, 0x01).abs(0x8D, FRT).b(0xA5, 0x0C, 0xC9, FROST_MAX).br(0xB0, "ff_q")          # (full: try next frame)
    # (a spot: x FROST_X, y FROST_Y, on the 16 px grid; not within 24 px of Link: next frame again)
    a.b(0xA5, 0x18, 0x29, 0xF0, 0xC9, FROST_X[1] - FROST_X[0] + 1).br(0x90, "ff_sx").b(0xE9, 0x80)
    a.label("ff_sx").b(0x69, FROST_X[0], 0x85, 0x00)
    a.b(0xA5, 0x19, 0x29, 0x70, 0xC9, FROST_Y[1] - FROST_Y[0] + 1).br(0x90, "ff_sy").b(0xE9, 0x40)
    a.label("ff_sy").b(0x69, FROST_Y[0] - 3, 0x85, 0x01)
    a.b(0xA5, 0x70, 0x38, 0xE5, 0x00).br(0xB0, "ff_ax").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ff_ax").b(0xC9, 0x18).br(0xB0, "ff_go")
    a.b(0xA5, 0x84, 0x38, 0xE5, 0x01).br(0xB0, "ff_ay").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ff_ay").b(0xC9, 0x18).br(0x90, "ff_r")
    a.label("ff_go").abs(0x20, 0xFEBB).br(0xF0, "ff_r")                   # (an empty slot: Y)
    a.b(0xA9, BAT).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, FROST_FUSE).abs(0x99, 0x0028)
    a.b(0xA5, 0x00).abs(0x99, 0x0070).b(0xA5, 0x01).abs(0x99, 0x0084)
    a.b(0xA9, 0x00).abs(0x99, 0x0492).abs(0x99, 0x0405).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0xA9).abs(0x99, 0x04BF)                                    # (BAT's attribute: no weapon's checks)
    a.b(0xA9, FROST_T).abs(0x8D, FRT)
    a.label("ff_r").b(0x60)
    # FF_ONE (slot Y): a boss counted ($0D); a flame counted ($0C), or burnt out a red bomb blasting (as gambit.enemies'
    # BOOM makes it); a blast with Link within $18 (not frozen): frozen
    a.label("ff_one").abs(0xB9, 0x034F).b(0xC9, AQUA).br(0xF0, "ff_b").b(0xC9, DIG).br(0xF0, "ff_b")
    a.b(0xC9, DMINI).br(0xF0, "ff_b").b(0xC9, BAT).br(0xD0, "ff_m").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "ff_n")
    a.abs(0xB9, 0x0028).b(0xC9, 0x02).br(0x90, "ff_bm").b(0xE6, 0x0C, 0x60)
    a.label("ff_bm").b(0xA9, BOMB).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, 0x10).abs(0x99, 0x0028)
    a.abs(0x8D, 0x0603).b(0xA9, 0xFF).abs(0x99, 0x04B2).abs(0x99, 0x0098)
    a.abs(0xB9, 0x04BF).b(0x09, 0x20).abs(0x99, 0x04BF).b(0x60)
    a.label("ff_m").b(0xC9, BOMB).br(0xD0, "ff_n").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "ff_n")
    a.abs(0xAD, STUN).br(0xD0, "ff_n")
    a.b(0xA5, 0x70, 0x38).abs(0xF9, 0x0070).br(0xB0, "ff_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ff_x").b(0xC9, 0x18).br(0xB0, "ff_n")
    a.b(0xA5, 0x84, 0x38).abs(0xF9, 0x0084).br(0xB0, "ff_y").b(0x49, 0xFF, 0x69, 0x01)
    a.label("ff_y").b(0xC9, 0x18).br(0xB0, "ff_n").b(0xA9, FREEZE_T).abs(0x8D, STUN).b(0x60)
    # (a boss, A its type: owner 2026-12-07, the frost ones' masks - the big Digdogger only fire, weapons checked)
    a.label("ff_n").b(0x60)
    a.label("ff_b").b(0xE6, 0x0D)
    if not aq:
        a.b(0xC9, AQUA).br(0xF0, "ff_n")
    if not dg:
        a.b(0xC9, AQUA).br(0xD0, "ff_n")
    else:
        a.b(0xC9, DIG).br(0xD0, "ff_k")
        a.abs(0xB9, 0x04BF).b(0x29, 0xDF).abs(0x99, 0x04BF).b(0xA9, 0xFF ^ FIRE_BIT).br(0xD0, "ff_st")
    a.label("ff_k").abs(0xB9, 0x04B2).b(0x09, SWORD_BIT, 0x29, 0xFF ^ FIRE_BIT)
    a.label("ff_st").abs(0x99, 0x04B2)
    from . import relics as RL
    if "fire bracelet" in RL.SEED:      # (owner 2026-12-08: the Fire Bracelet owned - the sword hurts, no freeze)
        a.abs(0xAD, RL.BSTONE).b(0x29, RL.FB_BIT).br(0xF0, "ff_sw")
        a.abs(0xB9, 0x04B2).b(0x29, 0xFF ^ SWORD_BIT).abs(0x99, 0x04B2).b(0x60)
    # FF_SW (Y the boss): the sword's swing (slot $0D, state 2) or the rod's ($12, $30 up) on it, as the game's test
    # ($7D29: the weapon's center +6/+8 by Link's facing, the boss' +8 / +4 wide, within $0C x $10): Link frozen
    a.label("ff_sw").abs(0xAD, STUN).br(0xD0, "ff_n2").b(0xA2, 0x0D, 0xA5, 0xB9, 0xC9, 0x02).br(0xF0, "fs_w")
    a.b(0xA2, 0x12, 0xA5, 0xBE, 0xC9, 0x30).br(0x90, "ff_n2")
    a.label("fs_w").b(0xA9, 0x06, 0x85, 0x02, 0xA9, 0x08, 0x85, 0x03, 0xA9, 0x0C, 0x85, 0x06, 0xA9, 0x10, 0x85, 0x07)
    a.b(0xA5, 0x98, 0x29, 0x0C).br(0xD0, "fs_v")
    a.b(0xA9, 0x08, 0x85, 0x02, 0xA9, 0x06, 0x85, 0x03, 0xA9, 0x10, 0x85, 0x06, 0xA9, 0x0C, 0x85, 0x07)
    a.label("fs_v").b(0xA9, 0x08, 0x85, 0x04).abs(0xB9, 0x04BF).b(0x29, 0x40).br(0xF0, "fs_n").b(0x46, 0x04)
    a.label("fs_n").b(0xB5, 0x70, 0x18, 0x65, 0x02, 0x85, 0x02).abs(0xB9, 0x0070).b(0x18, 0x65, 0x04, 0x38, 0xE5, 0x02)
    a.br(0xB0, "fs_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("fs_x").b(0xC5, 0x06).br(0xB0, "ff_n2")
    a.b(0xB5, 0x84, 0x18, 0x65, 0x03, 0x85, 0x03).abs(0xB9, 0x0084).b(0x18, 0x69, 0x08, 0x38, 0xE5, 0x03)
    a.br(0xB0, "fs_y").b(0x49, 0xFF, 0x69, 0x01)
    a.label("fs_y").b(0xC5, 0x07).br(0xB0, "ff_n2").b(0xA9, FREEZE_T).abs(0x8D, STUN)
    a.label("ff_n2").b(0x60)


def _jpat8(a) -> None:
    """(owner 2026-12-06) The jade Patra's frame (JPFR; PATF 3, armed at an eye's death; PTIME its phase): 0 its eyes
    up - 2 gone a pair of traps every 128 frames (up-down or left-right at random), 6 gone both pairs; none left: 1, it
    away (PTICK skips its update) and the bursts, a tick every 16 frames to 24 (JP_TICKS: three pairs, then three
    ticks' rest, four times); JP_BACK (25): back with JP_HP health, a pair on a random 3 of 4 64-frame beats. It gone:
    PATF 2, PTIME 0, the traps the game's again ($0B its slot, $0C its eyes)."""
    a.label("jpfr").b(0xA9, 0x00, 0x85, 0x0C, 0xA9, 0xFF, 0x85, 0x0B, 0xA0, 0x0B)
    a.label("jp_l").abs(0xB9, 0x034F).b(0xC9, PATRA[0]).br(0xF0, "jp_c").b(0xC9, PATRA[1]).br(0xF0, "jp_c")
    a.b(0xC9, ORBIT[0]).br(0xF0, "jp_e").b(0xC9, ORBIT[1]).br(0xD0, "jp_n")
    a.label("jp_e").b(0xE6, 0x0C).br(0xD0, "jp_n")
    a.label("jp_c").b(0x84, 0x0B)
    a.label("jp_n").b(0x88).br(0xD0, "jp_l")
    a.b(0xA5, 0x0B).br(0x10, "jp_on")
    a.b(0xA9, 0x02).abs(0x8D, PATF).b(0xA9, 0x00).abs(0x8D, PTIME).abs(0x4C, "jg_back")
    a.label("jp_on").b(0xA9, 0xFF, 0x85, 0x0D).abs(0x20, "tmove").abs(0xAD, 0x066C).br(0xD0, "jp_r")
    a.abs(0xAD, PTIME).br(0xD0, "jp_h")
    a.b(0xA5, 0x0C).br(0xD0, "jp_e2").b(0xA9, 0x01).abs(0x8D, PTIME).b(0x60)            # (none left: away)
    a.label("jp_e2").b(0xC9, 0x07).br(0xB0, "jp_r").b(0xA5, 0x15, 0x29, 0x7F).br(0xD0, "jp_r")
    a.b(0xA5, 0x0C, 0xC9, 0x03).br(0xB0, "jp_1").abs(0x20, "tpair_v").abs(0x4C, "tpair_h")
    a.label("jp_1").b(0xA5, 0x18, 0x4A).br(0xB0, "jp_v").abs(0x4C, "tpair_h")
    a.label("jp_v").abs(0x4C, "tpair_v")
    a.label("jp_r").b(0x60)
    a.label("jp_h").b(0xC9, JP_BACK).br(0xB0, "jp_f").b(0xA5, 0x15, 0x29, 0x0F).br(0xD0, "jp_r")
    a.abs(0xAC, PTIME).abs(0xB9, "jptab").b(0x48).abs(0xEE, PTIME).abs(0xAD, PTIME).b(0xC9, JP_BACK).br(0xD0, "jp_s")
    a.b(0xA6, 0x0B, 0xA9, JP_HP).abs(0x9D, 0x0485)                       # (back: its health)
    a.label("jp_s").b(0x68).br(0xF0, "jp_r").b(0xC9, 0x01).br(0xF0, "jp_v").abs(0x4C, "tpair_h")
    a.label("jp_f").b(0xA5, 0x15, 0x29, 0x3F).br(0xD0, "jp_r").b(0xA5, 0x18, 0x29, 0x03).br(0xF0, "jp_r")
    a.b(0x4A).br(0xB0, "jp_v").abs(0x4C, "tpair_h")
    a.label("jptab").b(0, *JP_TICKS)


def _jgoh8(a, gt: int) -> None:
    """The jade Gohma's bank 8 code (gt its type; the seeds with one only): GJI its init (from gambit's GOH), GFR its
    frame, GTR its shot's two pairs (FN_BAT)."""
    a.label("gji").abs(0xBD, 0x0485).abs(0x8D, GPREV).b(0xA9, 0x00).abs(0x8D, GBN).b(0xA9, 0x01).abs(0x8D, GJF)
    a.abs(0x20, "jade").abs(0x20, "tr_on").abs(0x4C, "arm")
    # (owner 2026-12-07: one pair a shot, up-down and left-right by turns - two at once came too fast)
    a.label("gtr").b(0xA5, 0x15, 0x4A).br(0xB0, "gt_h").abs(0x20, "tpair_v").abs(0xAE, ESLOT).b(0x60)
    a.label("gt_h").abs(0x20, "tpair_h").abs(0xAE, ESLOT).b(0x60)
    a.label("gfr").b(0xA2, 0x0B)
    a.label("gf_l").abs(0xBD, 0x034F).b(0xC9, gt).br(0xF0, "gf_on").b(0xCA).br(0xD0, "gf_l")
    a.b(0xA9, 0x00).abs(0x8D, GJF).abs(0x4C, "jg_back")              # (gone: off, the game's traps', ours gone)
    a.label("gf_on").abs(0xBD, 0x0485).abs(0xCD, GPREV).br(0xB0, "gf_s")   # (its health down: an arrow, the burst)
    a.b(0xA9, JG_BURST).abs(0x8D, GBN).b(0xA9, 0x01).abs(0x8D, GBT)
    a.label("gf_s").abs(0xBD, 0x0485).abs(0x8D, GPREV)
    a.b(0xA9, 0xFF, 0x85, 0x0D).abs(0x20, "tmove")
    a.abs(0xAD, GBN).br(0xF0, "gf_r").abs(0xAD, 0x066C).br(0xD0, "gf_r").abs(0xCE, GBT).br(0xD0, "gf_r")
    a.b(0xA9, JG_GAP).abs(0x8D, GBT).abs(0xCE, GBN).abs(0xAD, GBN).b(0x29, 0x01).br(0xF0, "gf_h")
    a.abs(0x4C, "tpair_v")
    a.label("gf_h").abs(0x4C, "tpair_h")
    a.label("gf_r").b(0x60)


def _dodo8(a) -> None:
    """The plum Dodongo's armed play frame (PDFR, DODF; the plum seeds' only)."""
    a.label("pdfr").abs(0xAC, 0x0658).b(0x98).abs(0xCD, PBOMB).abs(0x8C, PBOMB).br(0xB0, "pd_0")   # (a bomb set down:
    for _ in range(PD_BOMB):                                                                       #  its bats)
        a.abs(0x20, "ebat")
    a.label("pd_0").b(0xA9, 0x00, 0x85, 0x0C, 0xA2, 0x0B)
    a.label("pd_l").abs(0xBD, 0x034F).b(0xC9, DODONGOS[0]).br(0xF0, "pd_d").b(0xC9, DODONGOS[1])
    a.br(0xF0, "pd_d").abs(0x4C, "pd_nj")
    a.label("pd_d").b(0xE6, 0x0C)
    a.abs(0xBD, 0x0437).b(0xC9, 0x01).br(0xD0, "pd_e").abs(0xBD, ZMARK).br(0xD0, "pd_e")     # (its first bomb: off)
    a.b(0xA9, 0x00).abs(0x9D, 0x0437).b(0xA9, 0x01).abs(0x9D, ZMARK)
    a.label("pd_e").abs(0xBD, 0x0405).br(0xD0, "pd_nj")
    a.b(0xA9, 0x14, 0x85, 0x0B, 0xB5, 0x98, 0xC9, 0x04).br(0xB0, "pd_w").b(0xA9, 0x24, 0x85, 0x0B)   # ($0B: its width + 4)
    a.label("pd_w").b(0xB5, 0xAC).br(0xD0, "pd_s")
    # (walking: an arrow flying on it, the stun)
    a.b(0xA5, 0xAC + 0x12, 0xC9, 0x10).br(0xF0, "pd_ar").b(0xC9, 0x20).br(0x90, "pd_nj").b(0xC9, 0x30).br(0xB0, "pd_nj")
    a.label("pd_ar")                    # (flying, or its hit's spark: the game's own block makes it one first)
    a.b(0xA5, 0x0B, 0x18, 0x69, 0x1C, 0x85, 0x0A)                                       # (within 16 px of it:
    a.b(0xA5, 0x70 + 0x12, 0x18, 0x69, 0x10, 0x38, 0xF5, 0x70, 0xC5, 0x0A).br(0xB0, "pd_nj")   #  the game's block
    a.b(0xA5, 0x84 + 0x12, 0x18, 0x69, 0x10, 0x38, 0xF5, 0x84, 0xC9, 0x30).br(0xB0, "pd_nj")   #  stops it short)
    a.b(0xA9, 0x02, 0x95, 0xAC, 0xA9, 0x00, 0x95, 0x3D, 0xA9, 0x20, 0x85, 0xAC + 0x12).abs(0x4C, "pd_n")
    a.label("pd_nj").abs(0x4C, "pd_n")
    # (stunned: a bat's flame on it, its death as the stab's after the smoke: the bomb drop)
    a.label("pd_s").b(0xC9, 0x02).br(0xD0, "pd_n").b(0xA0, 0x0B)
    # (owner 2026-12-10: a bat flying, state 1, on it bursts into its flame there - a stunned one's only)
    a.label("pd_f").abs(0xB9, 0x034F).b(0xC9, BAT).br(0xD0, "pd_fn").abs(0xB9, 0x00AC).br(0xF0, "pd_fn")
    a.b(0xC9, 0x03).br(0xB0, "pd_fn")
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x08, 0x38, 0xF5, 0x70, 0xC5, 0x0B).br(0xB0, "pd_fn")
    a.abs(0xB9, 0x0084).b(0x18, 0x69, 0x08, 0x38, 0xF5, 0x84, 0xC9, 0x20).br(0xB0, "pd_fn")
    a.abs(0xB9, 0x00AC).b(0xC9, 0x01).br(0xD0, "pd_k").b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, FLAME_T).abs(0x99, 0x0028)
    a.label("pd_k").b(0xA9, 0x20).abs(0x8D, 0x0602).b(0xA9, 0x10).abs(0x9D, 0x0405).b(0xA9, 0x02).abs(0x8D, 0x0601)
    a.b(0xA9, 0x80).abs(0x8D, 0x0603).b(0xA9, 0x00, 0x95, 0xAC).abs(0x9D, 0x042C).b(0xA9, 0x0A, 0x85, 0x50, 0x85, 0x51)
    a.abs(0x4C, "pd_n")
    a.label("pd_fn").b(0x88).br(0xD0, "pd_f")
    a.label("pd_n").b(0xCA).br(0xF0, "pd_x").abs(0x4C, "pd_l")
    a.label("pd_x").b(0xA5, 0x0C).abs(0x8D, DODF).b(0x60)            # (DODF: how many are up; none left: off)


def blobs(L: dict, L4=None, var=None) -> dict:
    """The bank 4 hooks, each its own blob (placed in bank 4's free runs): name -> make(org) -> Asm."""
    from .relics import GATE
    fb = {**DEFAULT_FORMS, **(var or {})}["gleeok"] == "firebat"
    mgrey = {**DEFAULT_FORMS, **(var or {})}["manhandla"] == "grey"
    mrose = {**DEFAULT_FORMS, **(var or {})}["manhandla"] == "rose"
    mfrost = {**DEFAULT_FORMS, **(var or {})}["manhandla"] == "frost"
    from . import ganon as G
    drose = {**DEFAULT_FORMS, **(var or {})}["digdogger1"] == "rose"
    prose = bool(patra_of(var, "rose"))
    grose = "rose" in gohma_forms(var).values()
    rdodb = {**DEFAULT_FORMS, **(var or {})}["dodongo"] == "rose"     # (owner 2026-12-11: the rose Dodongo)
    from . import omb as OB0
    rose = {**DEFAULT_FORMS, **(var or {})}["aquamentus"] == "rose" or \
        {**DEFAULT_FORMS, **(var or {})}["manhandla"] == "rose" or drose or prose or grose or rdodb or \
        bool(OB0.LAST)                  # (the fairy twins' state; owner 2026-12-12: the old man boss's twins too)

    def mob(org):
        # MOB (UpdateMoblin's shooter setup, X the Moblin): a leveled red one that turned to face Link (MDIR, set by
        # gambit.enemies' FACE) runs at MOB_CHARGE until it turns again (a wall, the walk's own turn); else the game's
        a = Asm(org)
        a.label("mob").b(0xA9, 0xA0).abs(0x9D, 0x041F).abs(0x20, 0x8094)          # (its update's start, $87BF)
        a.abs(0xAD, RMOB).br(0xD0, "m_g")
        # (its own: the shooter walk at its speed, straight past the walk's type checks - a red Moblin is none of
        # them - so a red Moblin's frame costs less than the game's)
        a.label("m_n0").b(0xA0, 0x5B, 0xA9, 0x20, 0x85, 0x01).abs(0x4C, MOB_SHOOT)
        a.label("m_g").abs(0xBD, MDIR).b(0x29, 0x0F).br(0xF0, "m_n0").b(0xD5, 0x98).br(0xD0, "m_e")      # (turned: done)
        # (owner 2026-12-04: stuck against a block) STALL frames running that it meant to move ($03BC: its speed then,
        # 0 while it stands to shoot) and didn't (x ^ y the same; MDIR bits 4-6 count them; on the overworld a
        # walker may move every other frame): done
        a.b(0xB5, 0x70, 0x55, 0x84).abs(0xDD, MPOS).br(0xD0, "m_p").abs(0xBC, 0x03BC).br(0xF0, "m_c")
        a.abs(0xBD, MDIR).b(0x18, 0x69, 0x10).abs(0x9D, MDIR).b(0xC9, STALL << 4).br(0xB0, "m_e").br(0x90, "m_c")
        a.label("m_p").abs(0x9D, MPOS).abs(0xBC, MDIR).b(0xC0, 0x10).br(0x90, "m_c")      # (a count to clear: rare)
        a.abs(0xBD, MDIR).b(0x29, 0x0F).abs(0x9D, MDIR)
        # (owner 2026-12-04, lag: no edge or tile checks - the room's edge, a wall or a block stops its walk, and the
        # stall ends the charge)
        a.label("m_c").b(0xA0, 0x5B, 0xA9, MOB_CHARGE, 0x85, 0x01).abs(0x4C, MOB_SHOOT)
        # the end: onto the nearest square (its walk turns on the squares)
        a.label("m_e").b(0xA9, 0x00).abs(0x9D, MDIR).abs(0x9D, 0x0394)       # (its grid offset 0 too: on a square)
        a.b(0xB5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x95, 0x70)
        a.b(0xB5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x95, 0x84)
        a.label("m_n").abs(0x4C, "m_n0")
        return a

    def gor(org):
        # GOR (UpdateObject's entry for $05): the charging slot to bank 8 (RES 1: done), else the Goriya's own
        a = Asm(org)
        a.label("gor").abs(0xEC, CSLOT).br(0xD0, "o").abs(0x8E, ESLOT).b(0xA2, FN_GOR).abs(0x20, GATE)
        a.abs(0xAE, ESLOT).abs(0xAD, RES).br(0xF0, "o").b(0x60)
        a.label("o").abs(0x4C, GOR_UPDATE)
        return a

    def kfly(org):
        # KFLY (the Keese's flight, X): a leveled one takes a quarter of its speed more for each kill in the room
        # (KEESE_CAP at most), then its own flight
        a = Asm(org)
        a.label("kfly").abs(0xAD, KEESEF).br(0xF0, "k_o").abs(0xBD, 0x034F).b(0xC9, KEESE_RED).br(0xF0, "k_o")
        a.abs(0x20, "kc") if aplum else a.abs(0xAD, 0x034F)    # (the plum Aquamentus' dark: its own count)
        a.br(0xF0, "k_o").b(0xC9, KEESE_CAP).br(0x90, "k_c").b(0xA9, KEESE_CAP)
        a.label("k_c").b(0x85, 0x02).abs(0xBD, 0x041F).b(0x29, 0xE0, 0x4A, 0x4A, 0x85, 0x03).br(0xF0, "k_o")
        a.label("k_lp").abs(0xBD, KMARK).b(0x18, 0x65, 0x03).abs(0x9D, KMARK).br(0x90, "k_nx")
        a.b(0xB5, 0x98, 0x4A).br(0x90, "k_1").b(0xF6, 0x70)
        a.label("k_1").b(0x4A).br(0x90, "k_2").b(0xD6, 0x70)
        a.label("k_2").b(0x4A).br(0x90, "k_3").b(0xF6, 0x84)
        a.label("k_3").b(0x4A).br(0x90, "k_nx").b(0xD6, 0x84)
        a.label("k_nx").b(0xC6, 0x02).br(0xD0, "k_lp")
        a.label("k_o").abs(0x4C, KFLY)
        if aplum:
            a.label("kc").abs(0xAD, AQK).br(0xD0, "kc_r").abs(0xAD, 0x034F)
            a.label("kc_r").b(0x60)
        return a

    def zol(org):
        a = Asm(org)
        # SPLIT (the split's new Gel, Y): its state as the game's; its count 0; leveled: 2 health
        # (owner 2026-12-13: none free - the game's Y 0 - only its own state write: ZMARK's slot 0 is another's)
        a.label("split").b(0xA9, 0x00).abs(0x99, 0x00AC).b(0xC0, 0x00).br(0xF0, "s_r").abs(0x99, ZMARK)
        a.abs(0xAD, ZOLF).br(0xF0, "s_r")
        a.b(0xA9, SC.hp(GEL, GEL_HP)).abs(0x99, 0x0485)
        a.label("s_r").b(0x60)
        # GEL (UpdateObject's entry for $14, the split ones, X): leveled, its count every other frame; at GEL_TIME a
        # Zol with 2 health, healing (ZMARK $80+)
        a.label("gel").abs(0xAD, ZOLF).br(0xF0, "ge_o").b(0xA5, 0x15, 0x4A).br(0xB0, "ge_o")
        a.abs(0xFE, ZMARK).abs(0xBD, ZMARK).b(0xC9, GEL_TIME // 2).br(0x90, "ge_o")
        a.b(0xA9, ZOL).abs(0x9D, 0x034F).b(0xA9, SC.hp(GEL, GEL_HP)).abs(0x9D, 0x0485).b(0xA9, 0x80).abs(0x9D, ZMARK)
        a.abs(0xAD, ATTR + ZOL).abs(0x9D, 0x04BF).b(0xA9, 0x00, 0x95, 0xAC)
        a.abs(0x4C, ZOL_UPDATE)
        a.label("ge_o").abs(0x4C, GEL_UPDATE)
        # ZOL (UpdateObject's entry for $13, X): one a Gel became heals 1 every ZOL_REGEN frames up to ZOL_HP
        a.label("zol").abs(0xBD, ZMARK).br(0x10, "zo_o").b(0xC9, 0x80 + ZOL_REGEN).br(0xB0, "zo_h").abs(0xFE, ZMARK)
        a.br(0xD0, "zo_o")
        a.label("zo_h").abs(0xBD, 0x0485).b(0xC9, SC.hp(ZOL, ZOL_HP)).br(0xB0, "zo_o").b(0x18, 0x69, 0x10).abs(0x9D, 0x0485)
        a.b(0xA9, 0x80).abs(0x9D, ZMARK)
        a.label("zo_o").abs(0x4C, ZOL_UPDATE)
        # DEATH (the death's kill count, X; gambit.enemies' WDEATH after): a Zol a Gel became doesn't count
        a.label("death").abs(0x8E, ESLOT).b(0xA2, FN_DEATH).abs(0x20, GATE).abs(0xAE, ESLOT).abs(0x4C, L["wdeath"])
        return a

    var = {**DEFAULT_FORMS, **(var or {})}
    dark = var["dodongo"] == "dark"
    aplum = var["aquamentus"] == "plum"
    adark = var["aquamentus"] == "dark"     # (owner 2026-12-11: its volley a beam, gambit.enemies' HS_B)
    dplum = var["dodongo"] == "plum"
    gt = {f: t for t, f in gohma_forms(var).items()}

    rdod = var["dodongo"] == "rose"

    def dod(org):
        from . import enemies as EN
        a = Asm(org)
        if rdod:    # (owner 2026-12-11) the rose one (RDOD above): DSTATE - leveled, bank 9's DDOD first (0: the
            #  game's update; else stunned or ridden: drawn only); RBOMB - its bomb check skipped while Link's bomb in
            #  slot $10 sits unlit ($12: no eating)
            a.label("dstate").abs(0x8E, ESLOT).b(0xA2, FN_DDOD).abs(0x20, GATE)      # (bank 9 checks DODF: bank 4's room)
            a.abs(0xAE, ESLOT).b(0xC9, 0x00).br(0xF0, "ds_g").b(0x68, 0x68).abs(0x4C, DOD_DRAW)
            a.label("ds_g").abs(0x4C, DSTATE)
            a.label("rbomb").abs(0xAD, DODF).br(0xF0, "rb_g").b(0xA5, 0xBC, 0xC9, 0x12).br(0xF0, "rb_r")
            a.label("rb_g").abs(0x4C, DOD_BOMB)
            a.label("rb_r").b(0x60)
            # DPAL: leveled, palette 3 (Rose A); ridden, Link's (0) every other DD_FLASH frames (DDT its count)
            a.label("dpal").abs(0x20, LEVEL_PAL).abs(0xAD, DODF).br(0xF0, "dq_r").abs(0xBD, DDP).b(0xC9, 0x02)
            a.br(0xD0, "dq_3").abs(0xBD, DDT).b(0xC9, DD_FLASH, 0xA9, 0x00).br(0xB0, "dq_s")
            a.label("dq_3").b(0xA9, 0x03)
            a.label("dq_s").b(0x85, 0x04, 0x85, 0x05)
            a.label("dq_r").b(0x60)
            return a
        # DSTATE (its state update, X): the game's; a blue one that turned drops a red bomb
        a.label("dstate").b(0xB5, 0x98, 0x48).abs(0x20, DSTATE).b(0x68).abs(0xAC, DODF).br(0xF0, "ds_r")
        a.b(0xD5, 0x98).br(0xF0, "ds_r").abs(0x8E, ESLOT).b(0xA2, FN_DOD).abs(0x20, GATE).abs(0xAE, ESLOT)
        a.b(0x4A).br(0x90, "ds_r").abs(0x4C, L["hs_b"] if dark else L["wbomb"])   # (bank 8's answer 1: the form's shot)
        a.label("ds_r").b(0x60)
        if dplum:               # DHIT (stunned, X; plum): the sword's check; a plum one's none (its stun the arrows')
            a.label("dhit").abs(0xAD, DODF).br(0xD0, "dp_x").b(0xA0, 0x0D).abs(0x4C, SWORD_HIT)
        if not dark and not dplum and not rdod:   # DHIT (stunned, X; grey only): the sword's check; a grey one's the wand's stab only
            a.label("dhit").abs(0xAD, DODF).br(0xD0, "dh_b").b(0xA0, 0x0D).abs(0x4C, SWORD_HIT)
            a.label("dh_b").b(0xA5, 0xAC + ROD_SLOT, 0xC9, 0x30).br(0x90, "dh_r").b(0xA0, ROD_SLOT).abs(0x4C, ROD_HIT)
            a.label("dh_r").b(0x60)
        # DPAL (its draw's palette): the level's; a grey one's palette 3 (its colors there)
        a.label("dpal").abs(0x20, LEVEL_PAL).abs(0xAD, DODF).br(0xF0, "dp_r").b(0xA9, 0x03, 0x85, 0x04, 0x85, 0x05)
        a.label("dp_r")
        a.label("dp_x").b(0x60)
        return a

    def goh(org):
        a = Asm(org)
        # GSHOT (a Gohma's shot, X): leveled, the Darkernut one the red Wizzrobe's beam (gambit.enemies' HSHOT's);
        # the purple one its fireball and BAT_N bats waiting (in pairs, BAT_GAP frames apart; BAT_MAX out at most)
        # (owner 2026-12-05: by the seed's forms: jade, no fireball - bank 8's two trap pairs)
        a.label("gshot").abs(0xAD, GOHF).br(0xF0, "gs_o")
        if "rose" in gt:                # (owner 2026-12-10: the Pink Devil's - PTIME bit 7 - its fireball)
            a.abs(0xAD, PTIME).br(0x30, "gs_o")
        a.abs(0xBD, 0x034F)
        if "dark" in gt:
            a.b(0xC9, gt["dark"]).br(0xD0, "gs_nd").abs(0x4C, L["hs_b"])
            a.label("gs_nd")
        if "purple" in gt:              # (no purple one: the jade one's the rest, straight to bank 8; 9 bytes)
            if "jade" in gt:
                a.b(0xC9, gt["jade"]).br(0xF0, "gs_g")
            a.label("gs_p").b(0xA9, 0x56).abs(0x20, 0x82AF)
        a.label("gs_g").abs(0x8E, ESLOT).b(0xA2, FN_BAT).abs(0x20, GATE).abs(0xAE, ESLOT).b(0x60)   # (bank 8: bats)
        a.label("gs_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
        # GSPD (its walk's step): leveled, the Darkernut one quicker north or south
        a.label("gspd")
        if "dark" in gt:                # (the Darkernut one's quicker walk north or south)
            a.abs(0xAD, GOHF).br(0xF0, "gp_n").abs(0xBD, 0x034F).b(0xC9, gt["dark"]).br(0xD0, "gp_n")
            a.b(0xB5, 0x98, 0x29, 0x0C).br(0xF0, "gp_n").abs(0xBD, 0x041F).b(0x18, 0x69, GOH_VSPD, 0x60)
        if "rose" in gt:                # (owner 2026-12-10: the Pink Devil's: still, then a step every frame)
            a.abs(0xAD, GOHF).br(0xF0, "gp_n").abs(0xAD, PTIME).br(0x10, "gp_n").b(0xC9, 0x82).abs(0xBD, 0x041F).b(0x60)
        a.label("gp_n").abs(0xBD, 0x041F).b(0x18, 0x69, 0x80, 0x60)
        # GPAL (its palette): leveled, palette 3 (its colors there)
        a.label("gpal").abs(0xAD, GOHF).br(0xF0, "gl_n")
        if "rose" in gt:                # (owner 2026-12-10: the Pink Devil's corners up, a side of legs: bank 9's PGLEG
            a.abs(0xAD, PTIME).b(0xC9, 0x81).br(0xD0, "gl_3").b(0xA5, 0x00, 0xD5, 0x70).br(0xF0, "gl_3")   # draws it)
            a.b(0x8A, 0xA2, FN_PGLEG).abs(0x20, GATE).b(0xAA, 0x68, 0x68, 0x60)
        a.label("gl_3").b(0xA9, 0x03).abs(0x4C, 0x7988)
        a.label("gl_n").abs(0xBD, 0x034F).b(0x38, 0xE9, 0x32).abs(0x4C, 0x7988)
        # BAT (UpdateObject's entry for BAT, X): 0 waiting ($28), then bank 8's start; 1 flying (the clock: still) -
        # out of the room gone, at Link a flame; 2 the flame ($28 its time), the cave flame's touch
        a.label("bat").b(0xB5, 0xAC).br(0xD0, "b_1").b(0xB5, 0x28).br(0xD0, "b_r")
        a.br(0xF0, "gs_g")
        a.label("b_r").b(0x60)
        if rose:    # (owner 2026-12-09) FYU, BAT state ROSE_ST: the rose Aquamentus' fairy twins - across ROSE_SPD a
            #  frame (the clock: still), at the far wall gone; the cave flame's touch; drawn as the fairy's two frames
            #  side by side (tiles $50 / $52; flying left both flipped), palette 3 (the item writer's two-tile entry)
            # (owner 2026-12-10, bank 4 full with the rose Manhandla: the move and the draw bank 9's, FYDR; here the
            #  touch only - $7AA7 needs bank 4 in - unless FYDR took it off, past the wall)
            a.label("b_fy").b(0x8A, 0xA2, FN_FYDR).abs(0x20, GATE).b(0xAA).abs(0xBD, 0x034F).br(0xF0, "fy_r")
            if prose or grose or rdodb:  # (owner 2026-12-10: the Pink Devil Patra's ring, the Gohma's corners - weapons
                a.b(0xB4, 0xAC)                                                     #  hurt them)
                if rdodb:               # (owner 2026-12-11: the rose Dodongo's red bomb: no weapon touches it; Link's
                    a.b(0xC0, DR_BOMB).br(0xD0, "fy_nb")    # touch 4 hearts - bank 9's DDOD then blows it up)
                    a.b(0xA9, DD_BOOM).abs(0x8D, DMG + BAT).abs(0x20, 0x7AA7).b(0xA9, BAT_DMG).abs(0x8D, DMG + BAT)
                    a.b(0x60)
                    a.label("fy_nb")
                a.b(0xC0, PR_ORB).br(0x90, "fy_k").abs(0x4C, 0x79D0)
                a.label("fy_k")
            a.abs(0x4C, 0x7AA7)
            a.label("fy_r").b(0x60)
        a.label("b_1")
        if rose:                        # (the fairy twins' state, ROSE_ST: FYU, just above)
            a.b(0xC9, ROSE_ST).br(0xB0, "b_fy")     # (owner 2026-12-10: and the Pink Devil's, RD_ORB / RD_FLY)
        a.b(0xC9, 0x01).br(0xD0, "b_fl").abs(0xAD, 0x066C).br(0xD0, "b_dr")
        a.abs(0xBD, 0x0451).b(0x18).abs(0x7D, 0x041F).abs(0x9D, 0x0451).b(0xB5, 0x70).abs(0x7D, 0x0412).b(0x95, 0x70)
        a.b(0xC9, 0x08).br(0x90, "b_x").b(0xC9, 0xF1).br(0xB0, "b_x")
        a.abs(0xBD, 0x045E).b(0x18).abs(0x7D, 0x0444).abs(0x9D, 0x045E).b(0xB5, 0x84).abs(0x7D, 0x0437).b(0x95, 0x84)
        a.b(0xC9, 0x3E).br(0x90, "b_x").b(0xC9, 0xE0).br(0xB0, "b_x")
        a.b(0x38, 0xE5, 0x84).br(0xB0, "b_y").b(0x49, 0xFF, 0x69, 0x01)
        a.label("b_y").b(0xC9, 0x0A).br(0xB0, "b_dr")
        a.b(0xB5, 0x70, 0x38, 0xE5, 0x70).br(0xB0, "b_xx").b(0x49, 0xFF, 0x69, 0x01)
        a.label("b_xx").b(0xC9, 0x0A).br(0xB0, "b_dr")
        a.b(0xA9, 0x02, 0x95, 0xAC, 0xA9, FLAME_T, 0x95, 0x28).br(0xD0, "b_fl2")      # at Link: the flame
        a.label("b_dr").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988)
        a.b(0xA5, 0x15, 0x4A, 0x4A, 0x4A, 0x29, 0x01).abs(0x4C, 0x77DB)
        a.label("b_x").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)
        if fb:                          # (owner 2026-12-07: 4-5 the firebat Gleeok's dark, bank 8's FBU)
            a.label("b_fl").b(0xC9, 0x04).br(0x90, "b_f3").b(0x8A, 0xA2, FN_FBU).abs(0x20, GATE).b(0xAA).br(0x10, "b_r2")
            a.b(0x29, 0x7F, 0xAA).abs(0x20, 0x79D0).abs(0x4C, 0xEEE4)        # (bank 8's answer + $80: checked here,
                                                                              #  bank 4 in - Link's harm's hook)
            a.label("b_r2").b(0x60)
            a.label("b_f3").b(0xC9, 0x03).br(0xF0, "b_r2")
        else:
            a.label("b_fl").b(0xC9, 0x03)
            if rose:                    # (b_r out of reach: an RTS of its own)
                a.br(0xD0, "b_f4").b(0x60).label("b_f4")
            else:
                a.br(0xF0, "b_r")
        a.b(0xB5, 0x28).br(0xF0, "b_x")   # (3: the plum mini waiting)
        a.label("b_fl2").abs(0x20, 0x7AA7).b(0xA9, 0x03).abs(0x20, 0x7988).b(0xA9, 0x08, 0x95, 0x98).abs(0x20, 0xFA4F)
        a.b(0xA9, (FLAME_FRAME - KEESE_FRAME) & 0xFF).abs(0x4C, 0x77DF)
        return a

    L4g = lambda: (L4 or {}).get("gs_g", 0x8000)     # (GSHOT's way into bank 8, once the Gohmas' blob is placed)

    def dsmk(org):
        a = Asm(org)
        # DSMK (its bomb check, A = slot $10's state): a Darkernut one: a blast nothing, Link's fire ($21, $22) the
        # stun; the game's: $20 and up nothing (out of the check: its RTS)
        if dplum:               # (plum: neither a blast nor fire stuns it)
            a.label("dsmk").abs(0xAC, DODF).br(0xD0, "dk_x").b(0xC9, 0x20).br(0xB0, "dk_x").b(0x60)
        else:
            a.label("dsmk").abs(0xAC, DODF).br(0xD0, "dk_d").b(0xC9, 0x20).br(0xB0, "dk_x").b(0x60)
            a.label("dk_d").b(0xC9, 0x21).br(0xF0, "dk_s").b(0xC9, 0x22).br(0xD0, "dk_x")
            a.label("dk_s").b(0x60)
        a.label("dk_x").b(0x68, 0x68, 0x60)
        return a

    def man(org):
        a = Asm(org)
        if mfrost:                      # (owner 2026-12-13) the frost Manhandla: its fireballs the game's (FTOUCH's
            #  freeze); MPAL 3 (MANF)
            a.label("mshot").b(0xA9, 0x56).abs(0x4C, 0x82AF)
            a.label("mpal").b(0x29, 0x80, 0x09, 0x01).abs(0x0D, MANF).b(0x60)
            return a
        if mrose:                       # (owner 2026-12-10) the rose Manhandla: no shot (lag: its fairies its attack, as
            #  the grey's and plum's); MPAL 3 (MANF)
            a.label("mshot").abs(0xAD, MANF).br(0xF0, "ms_o").b(0x60)
            a.label("ms_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
            a.label("mpal").b(0x29, 0x80, 0x09, 0x01).abs(0x0D, MANF).b(0x60)
            return a
        if mgrey:                       # (owner 2026-12-07) the bone grey Manhandla: no shot; WBEAM (WRAM $7CCA, the
            # beam's damage Y into $7D86: bank 4 in, as the monsters' collisions run) the wand's twice on it
            a.label("mshot").abs(0xAD, MANF).br(0xF0, "ms_o").b(0x60)
            a.label("ms_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
            a.label("mpal").b(0x29, 0x80, 0x09, 0x01).abs(0x0D, MANF).b(0x60)
            return a                    # (owner 2026-12-13: the wand's beam twice now gambit.relics' WDBL, bank 8)
        # MSHOT (a head's fireball): plum, a bat (bank 8); MDIE (a head gone): plum, its Keese (bank 8); MPAL (its
        # draw's palette): 1, plum 3 (MANF)
        a.label("mshot").abs(0xAD, MANF).br(0xF0, "ms_o").abs(0x4C, L4g())
        a.label("ms_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
        a.label("mdie").abs(0xEE, 0x0383).abs(0xAD, MANF).br(0xF0, "md_r").abs(0x4C, L4g())
        a.label("md_r").b(0x60)
        a.label("mpal").b(0x29, 0x80, 0x09, 0x01).abs(0x0D, MANF).b(0x60)
        return a

    def pat(org):      # (its own blob: two small ones pack into bank 4's small rooms)
        a = Asm(org)
        # (OPAL: the Patra's eyes' palette, PATF: 2, Darkernut 3; A 2 back, their animation's count as the game's)
        a.label("opal").abs(0xAD, PATF).b(0x85, 0x04, 0x85, 0x05, 0xA9, 0x02, 0x60)
        # PTICK (its center's update, X): Darkernut, its beams' timer; out: bank 8's PFIRE (lag: not armed a frame)
        pf = patra_forms(var)
        plab = {"jade": "pk_j", "dark": "pk_d", "rose": "pk_o"}    # (owner 2026-12-10: the Pink Devil's: the game's)
        a.label("ptick")
        if pf[PATRA[0]] != pf[PATRA[1]]:   # (owner 2026-12-09: each its own form - X the center: its type)
            a.abs(0xBD, 0x034F).b(0xC9, PATRA[0]).br(0xF0, plab[pf[PATRA[0]]]).br(0xD0, plab[pf[PATRA[1]]])
        if "jade" in pf.values():       # (owner 2026-12-06: the jade Patra away, PTIME 1-24: no update at all)
            a.label("pk_j").abs(0xAD, PTIME).br(0xF0, "pk_o").b(0xC9, JP_BACK).br(0xB0, "pk_o").b(0x68, 0x68, 0x60)
        if "dark" in pf.values():
            a.label("pk_d").abs(0xAD, PATF).b(0x4A).br(0x90, "pk_o").abs(0xCE, PTIME).br(0xD0, "pk_o").abs(0x20, L4g())
        a.label("pk_o").abs(0x4C, PAT_UPD)
        return a

    FRF0 = frost_flag(var)

    def aqr(org):
        # AQMV (UpdateAquamentus' move, X it; not with the clock out - its caller's test): the rush, else its pacing
        a = Asm(org)
        if FRF0 and var.get("gold"):    # (owner 2026-12-11: the frost one's, or the gold one's after 8: GQK)
            a.label("aqmv").abs(0xAD, FRF0).abs(0x0D, GQK).br(0xF0, "ar_v")
        else:
            a.label("aqmv").abs(0xAD, FRF0 or GQK).br(0xF0, "ar_v")
        a.abs(0xAD, G.GFLAG).br(0xD0, "ar_v")
        a.abs(0xBD, 0x046B).br(0xD0, "ar_go")
        a.abs(0xDE, 0x045E).br(0xD0, "ar_v").b(0xA9, 0x01).abs(0x9D, 0x046B).b(0xA9, RUSH_ROAR).abs(0x8D, 0x0601)
        a.b(0x60)
        a.label("ar_v").abs(0x4C, AQ_MOVE)
        a.label("ar_go").b(0xC9, 0x01).br(0xD0, "ar_bk")
        a.b(0xB5, 0x70, 0x38, 0xE9, RUSH_SPD, 0x95, 0x70, 0xC9, RUSH_X + 1).br(0xB0, "ar_r")
        a.b(0xA9, RUSH_X, 0x95, 0x70, 0xA9, 0x02).abs(0x9D, 0x046B).b(0x60)
        a.label("ar_bk").b(0xF6, 0x70, 0xB5, 0x70, 0xC9, RUSH_HOME).br(0x90, "ar_r")
        a.b(0xA9, 0x00).abs(0x9D, 0x046B).abs(0x9D, 0x0394).b(0xA9, RUSH_T).abs(0x9D, 0x045E)
        a.label("ar_r").b(0x60)
        return a

    def aq(org):
        a = Asm(org)
        # ASHOT (its volley's first shot, X it): plum, out of the volley (its other two shots too) to bank 8's AQV;
        # else the game's fireball
        a.label("ashot").abs(0xAD, AQF).br(0xF0, "as_o").b(0x68, 0x68).abs(0x4C, L["hs_b"] if adark else L4g())
        a.label("as_o").b(0xA9, 0x55).abs(0x4C, 0x82AF)
        return a

    FRF = frost_flag(var)

    def glee(org):
        # (owner 2026-12-07) the Gleeok's heads' health, X the part: GHP1 its init's (STA $0486,X: the first head's),
        # GHP a neck's death's (STA $0485,X: the next head's): bank 8's GHP8
        a = Asm(org)
        a.label("ghp1").b(0xA9, 0xA0).br(0xD0, "gh")
        a.label("ghp").b(0xA9, 0x60)
        a.label("gh").abs(0x8D, RES).b(0x8A, 0xA2, FN_GHP).abs(0x20, GATE).b(0xAA, 0x60)   # (the gate's argument: X)
        return a

    out = {"mob": mob, "gor": gor, "kfly": kfly, "zol": zol, "dod": dod, "goh": goh, "man": man, "pat": pat}
    out["glee"] = glee
    if dark or dplum:
        out["dsmk"] = dsmk      # (the Darkernut and plum Dodongos' only)
    if aplum or adark:
        out["aq"] = aq          # (the plum and dark Aquamentus' only; after the Gohmas': GSHOT's way into bank 8)
    if var["aquamentus"] == "frost" or var.get("gold"):
        out["aqr"] = aqr        # (owner 2026-12-09: the frost Aquamentus' rush; 2026-12-11 the gold one's after 8)
    return out


def common_stubs(org: int) -> Asm:
    """In every bank 0-6 at COMMON (WRAM code runs with any of them in). HARM (WRAM $7B3A's JSR; X the object):
    bank 8's HARM, its answer in A (the gate's PLA sets Z): not 0, the hit skipped. FRAME (WRAM $6E1D's JMP while
    ARMed): bank 8's FRAME, then $6E1D's own first two instructions."""
    from .relics import GATE
    a = Asm(org)
    a.label("harm").abs(0x8E, ESLOT).b(0xA2, FN_HARM).abs(0x20, GATE).br(0xD0, "skip").abs(0xAE, ESLOT)
    a.abs(0x4C, KNOCK)
    a.label("skip").b(0x68, 0x68, 0x60)                    # (out of the hit: nothing more)
    a.label("frame").b(0xA2, FN_FRAME).abs(0x20, GATE).b(*FRAME_WRAM_BYTES, 0xA9, 0xF8).abs(0x4C, FRAME_WRAM + 4)
    return a


REGIONS4 = ("bank4", "bank4b", "bank4c", "bank4d", "bank4e", "bank4f")


def vire_table(world, groups=None) -> bytes:
    """(owner 2026-12-08) Each level's (0-9) pick for the orange Vire's split: the first of VIRE_PICKS its enemy group
    has (groups: Enemy Mix's dealt groups, tier: member names; else the game's), 0 none."""
    import zora.generate.steps.shuffle_enemy_groups as SEG
    from zora.model.enums import Enemy
    if groups is None:
        groups = {}
        for e, g in SEG.OLD_ENEMY_GROUPS.items():
            groups.setdefault(g, []).append(e.name)
    # (owner 2026-12-10, a bug report: Level 6's Vires split into Wizzrobes drawn with the Goriyas' tiles) a Vire is
    # only ever where its own group's tiles are loaded, so its split comes from its own group - not the level's
    # recorded sprite set, which can differ from the one the game loads for it
    out = bytearray(10)
    vg = next((g for g, names in groups.items() if "VIRE" in names), None)
    if vg is None:
        return bytes(out)
    have = {Enemy[n].value for n in groups[vg]}
    pick = next((t for t in VIRE_PICKS if t in have), 0)
    for lv in world.levels:
        if 1 <= lv.level_num <= 9:
            out[lv.level_num] = pick
    return bytes(out)


def vire9(org: int, rom, vtab: bytes) -> Asm:
    """(owner 2026-12-08, bank 9) VINIT (a Vire's init, ESLOT) and VSPL (its split's new one, slot $59: the level's
    pick, RES 1; none, RES 0: the game's Keese)."""
    from . import ganon as G
    a = Asm(org)
    vf = _wram(rom, FRAMES + VIRE + 1)
    vn = _wram(rom, FRAMES + VIRE + 2) - vf
    vpal = _wram(rom, PALT + vf) & 0x03
    lvl_code(a, False)
    a.label("vinit").abs(0xAE, ESLOT).b(0xA5, 0x10).br(0xF0, "vi_n").abs(0x20, "lvl").b(0xC9, SC.lv("vire", VIRE_AT))
    a.br(0x90, "vi_n").b(0xA9, SC.hp(VIRE, VIRE_HP)).abs(0x9D, 0x0485).b(0xA9, 0x01).abs(0x8D, VIREF)
    _pals(a, "vi_o", vf, vn, 0x02)
    a.b(0x60)
    a.label("vi_n").b(0xA9, 0x00).abs(0x8D, VIREF)
    _pals(a, "vi_v", vf, vn, vpal)
    a.b(0x60)
    a.label("vspl").abs(0xAD, VIREF).br(0xF0, "vs_n").b(0xA4, 0x10).abs(0xB9, "vtab").br(0xF0, "vs_n")
    a.b(0xA6, 0x59).abs(0x20, 0xFEB3)                                             # (SET_TYPE: X the slot)
    # (owner 2026-12-13) its kind's weapon mask (the inits' own: the Darknuts' and Wizzrobes' $F6, the Pols' $FE; else 0)
    a.b(0xA6, 0x59).abs(0xBD, 0x034F).b(0xA0, 0xF6)
    for t in (0x0B, 0x0C, 0x23):
        a.b(0xC9, t).br(0xF0, "vs_m")
    a.b(0xA0, 0xFE, 0xC9, 0x16).br(0xF0, "vs_m").b(0xA0, 0x00)
    a.label("vs_m").b(0x98).abs(0x9D, 0x04B2)
    a.abs(0xAC, ESLOT)
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x08, 0x29, 0xF0, 0x95, 0x70)                # (the nearest square)
    a.abs(0xB9, 0x0084).b(0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x95, 0x84)
    a.abs(0xB9, 0x0098).b(0x95, 0x98)
    a.b(0xA9, 0x02).abs(0x9D, G.MK).b(0xA9, 0x01).abs(0x8D, RES).abs(0xAE, ESLOT).b(0x60)   # (X back: VS4's)
    a.label("vs_n").b(0xA9, 0x00).abs(0x8D, RES).abs(0xAE, ESLOT).b(0x60)
    a.label("vtab").b(*vtab)
    return a


def apply(rom: bytearray, L: dict, src: bytes, mix: bool = False, helper: int = 0x3D, var=None, groups: bool = False,
          standin: str = "darkernut", vtab: bytes = bytes(10)) -> dict:
    """L: gambit.enemies' labels; src the clean ROM (gambit.ganon's helpers' tiles); mix: Enemy Mix is on. The bank 8
    parts go in with gambit.relics.install (relics.extend)."""
    from . import relics as RL, ganon as G
    fv = {**DEFAULT_FORMS, **(var or {})}
    fg = fv["gleeok"] == "frost"
    RL.extend(rom, {FN_INIT: "init8", FN_HARM: "harm", FN_GOR: "gor8", FN_FRAME: "frame", G.FN_GAN: "gan", FN_BAT: "bspawn",
                   FN_DOD: "dodec", FN_DEATH: "death8", FN_GX: "gx8", **({FN_GHP: "ghp8"} if fv["gleeok"] == "dark" else {}),
                   },
              lambda org: bank8(org, rom, src, True, helper, var, groups, standin))   # (owner 2026-12-04: Lanmolas with Enemy Mix too: its
              #  groups keep the Lanmola's tiles at $9E-$A1, its frames the game's)
    if {**DEFAULT_FORMS, **(var or {})}["gleeok"] == "firebat":     # (owner 2026-12-07: bank 9, bank 8 full)
        RL.extend9(rom, {FN_FBS: "fbs", FN_FBU: "fbu", FN_FBFR: "fbfr", FN_GHP: "fbghp"}, lambda org: fb9(org, rom))
    RL.extend9(rom, {FN_VINIT: "vinit", FN_VSPL: "vspl"}, lambda org: vire9(org, rom, vtab))   # (the orange Vire)
    from . import omb as OB1
    if "rose" in (fv["aquamentus"], fv["manhandla"], fv["digdogger1"], fv["patra"], fv["patra2"], fv["dodongo"]) or \
            "rose" in gohma_forms(var).values() or OB1.LAST:   # (the fairies' draw; the old man boss's twins)
        RL.extend9(rom, {FN_FYDR: "fydr"}, lambda org: _fydr9(org))
    from . import enemies as ENp
    RL.extend9(rom, {ENp.FN_PVFR: "pvfr"}, lambda org: ENp.pvfr9(org))   # (owner 2026-12-11: Darkernut Pols Voices)
    if fv.get("gold"):                  # (owner 2026-12-11: the gold Aquamentus' init, its frame)
        RL.extend9(rom, {FN_GAQ: "gaq", FN_GAFR: "gafr"}, lambda org: _gaq9(org, _wram(rom, PALT + FLAME_FRAME)))
    if fv["dodongo"] == "rose":         # (owner 2026-12-11: the rose Dodongo's update, its frame)
        RL.extend9(rom, {FN_DDOD: "ddod", FN_DDFR: "ddfr"}, lambda org: _ddod9(org))
    if patra_of(var, "rose"):           # (owner 2026-12-10: the Pink Devil Patra's frame)
        RL.extend9(rom, {FN_PRFR: "prfr"}, lambda org: _prfr9(org, rom, tuple(patra_of(var, "rose"))))
    if "rose" in gohma_forms(var).values():   # (owner 2026-12-10: the Pink Devil Gohma's frame, its legs)
        rt = {f: t for t, f in gohma_forms(var).items()}["rose"]
        RL.extend9(rom, {FN_PGFR: "pgfr", FN_PGLEG: "pgleg"}, lambda org: _pgfr9(org, rt))
    if fv["digdogger1"] == "rose":      # (owner 2026-12-10: the Pink Devil Digdogger's frame)
        RL.extend9(rom, {FN_RDFR: "rdfr"}, lambda org: _rdfr9(org))
    RL.extend9(rom, {G.FN_GTILE: "gtile"},    # (owner 2026-12-08: the Ganon fight's tiles, bank 9 - bank 8 full)
               lambda org: G.tiles9(org, rom, src, True, helper, groups, standin))
    if True:        # (owner 2026-12-08: the frost family's bank 9 - ICE, THAW, the frost Gleeok; 2026-12-09: every seed's,
                    #  the blue Peahats')
        fm = fv["manhandla"] == "frost"     # (owner 2026-12-13: the frost Manhandla's FMFR, FTOUCH)
        RL.extend9(rom, {FN_ICE: "ice", FN_THAW: "thaw", **({FN_GHP: "fghp", FN_FGFR: "fgfr", FN_FGS: "fgs",
                                                             FN_FGT: "fgt"} if fg else {}),
                         **({FN_FMFR: "fmfr", FN_FGT: "ftouch"} if fm else {})},
                   lambda org: fg9(org, rom, var))
    out = {}
    makers = blobs(L, out, var)
    at = space.best_fit(rom, REGIONS4, {k: bytes(len(m(0x8000).bytes())) for k, m in makers.items()}, spare=("bank4",))
    for k, m in makers.items():
        h = m(at[k])
        rom[R.off(4, at[k]):R.off(4, at[k]) + len(h.bytes())] = h.bytes()
        out.update(h.labels)
    J = lambda op, lab: bytes([op, out[lab] & 0xFF, out[lab] >> 8])
    fv = {**DEFAULT_FORMS, **(var or {})}
    if "jade" in (fv["digdogger"], fv["patra"], fv["patra2"]) or "jade" in fv["gohma"]:   # (owner 2026-12-07: the traps' puff jade)
        R.expect(rom, R.off(7, PUFF_AT), PUFF_BYTES, "the spawn cloud's palette")
        pp = Asm(space.next_free(rom, "bank4"))     # (bank 4: the cloud's draw is the object dispatch's, bank 4 in -
        pp.b(0xA9, 0x01).abs(0xBC, 0x034F).b(0xC0, TRAP).br(0xD0, "pp_n").b(0xA9, 0x03)   # the fixed bank's room is full)
        pp.label("pp_n").abs(0x4C, 0x7988)
        at_pp = space.alloc(rom, "bank4", pp.bytes())
        rom[R.off(7, PUFF_AT):R.off(7, PUFF_AT) + 5] = bytes([0x20, at_pp & 0xFF, at_pp >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(4, MOB_HOOK - 8), bytes.fromhex("a9a09d1f04209480") + MOB_BYTES, "UpdateMoblin")
    R.expect(rom, R.off(4, MOB_SHOOT), bytes.fromhex("bd5104d006"), "the shooter walk past its type checks")
    R.expect(rom, R.off(4, VSPLIT_AT), VSPLIT_BYTES, "the Vire's split's Keese")   # (owner 2026-12-08: VS4)
    # (owner 2026-12-12) VS4 (the game's LDA #$1C / STA $00 kept, its JSR $B195 now JSR VS4; the orange check in
    # VSPL) and VH4 (an orange Vire hit while stunned - $3D, the boomerang's - takes the hit but doesn't split: its
    # stun ORed into the game's dying check, A $0405,X; not 0, no split - the game's BNE after it), one block: 28 bytes
    R.expect(rom, R.off(4, VHIT_AT), VHIT_BYTES, "a Vire's split check")
    def vs4(org):
        v = Asm(org)
        v.label("vs4").abs(0x8E, ESLOT).b(0xA2, FN_VSPL).abs(0x20, RL.GATE)   # (X: VSPL leaves it ESLOT)
        v.abs(0xAD, RES).br(0xF0, "vs_k").b(0x60)
        v.label("vs_k").abs(0x4C, 0xB195)
        v.label("vh4").abs(0xAD, VIREF).br(0xF0, "vh_n").b(0xB5, 0x3D)
        v.label("vh_n").abs(0x1D, 0x0405).b(0x60)
        return v
    vat = space.best_fit(rom, REGIONS4, {"vs4": bytes(len(vs4(0x8000).bytes()))}, spare=("bank4",))["vs4"]
    vs = vs4(vat)
    rom[R.off(4, vat):R.off(4, vat) + len(vs.bytes())] = vs.bytes()
    rom[R.off(4, VSPLIT_AT + 4):R.off(4, VSPLIT_AT) + 7] = bytes([0x20, vat & 0xFF, vat >> 8])
    hat = vs.labels["vh4"]
    rom[R.off(4, VHIT_AT):R.off(4, VHIT_AT) + 3] = bytes([0x20, hat & 0xFF, hat >> 8])
    if "aqmv" in out:       # (owner 2026-12-09: the frost Aquamentus' rush)
        R.expect(rom, R.off(4, AQ_MOVE_AT), AQ_MOVE_BYTES, "UpdateAquamentus' move")
        rom[R.off(4, AQ_MOVE_AT):R.off(4, AQ_MOVE_AT) + 3] = J(0x20, "aqmv")
    R.expect(rom, R.off(4, KFLY_AT), KFLY_BYTES, "the Keese's flight")
    rom[R.off(4, KFLY_AT):R.off(4, KFLY_AT) + 3] = J(0x20, "kfly")
    # (owner 2026-12-13) SPAWN_MASK: every object the game's spawn makes (bank 4 $B1A1, its LDA #$10 / STA $AC,Y: a
    # split's Gels, a Vire's Keese, shots) starts with no weapon mask ($04B2 0, as a room's start leaves it): the slot's
    # last one's stayed (a Wizzrobe's beam's $FF: Gels and the Zols they became immune to everything)
    R.expect(rom, R.off(4, SPAWN_MASK_AT), SPAWN_MASK_BYTES, "the spawn's state")
    sm = bytes([0xA9, 0x00, 0x99, 0xB2, 0x04]) + SPAWN_MASK_BYTES + b"\x60"
    smat = space.alloc(rom, "bank4", sm)
    rom[R.off(4, smat):R.off(4, smat) + len(sm)] = sm
    rom[R.off(4, SPAWN_MASK_AT):R.off(4, SPAWN_MASK_AT) + 5] = bytes([0x20, smat & 0xFF, smat >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(4, SPLIT_AT), SPLIT_BYTES, "the split's new Gel")
    rom[R.off(4, SPLIT_AT):R.off(4, SPLIT_AT) + 5] = J(0x20, "split") + b"\xEA\xEA"
    for t, lab, old in ((GORIYA, "gor", GOR_UPDATE), (GEL, "gel", GEL_UPDATE), (ZOL, "zol", ZOL_UPDATE),
                        (RED_MOBLIN, "mob", MOB_HOOK - 8)):
        o = R.off(7, UPDATE_TABLE) + 2 * t
        assert rom[o] | rom[o + 1] << 8 == old, (hex(t), hex(rom[o] | rom[o + 1] << 8))
        rom[o:o + 2] = bytes([out[lab] & 0xFF, out[lab] >> 8])
    # the Dodongos (grey: DSTATE, DHIT, DPAL)
    R.expect(rom, R.off(4, DSTATE_AT), bytes([0x20, DSTATE & 0xFF, DSTATE >> 8]), "the Dodongo's state update")
    rom[R.off(4, DSTATE_AT):R.off(4, DSTATE_AT) + 3] = J(0x20, "dstate")
    R.expect(rom, R.off(4, DHIT_AT), DHIT_BYTES, "the stunned Dodongo's sword check")
    R.expect(rom, R.off(4, DSMK_AT), DSMK_BYTES, "the Dodongo's bomb check")
    if "dhit" in out:                                   # (grey: the wand only; plum: nothing; the Darkernut's: the game's)
        rom[R.off(4, DHIT_AT):R.off(4, DHIT_AT) + 5] = J(0x4C, "dhit") + b"\xEA\xEA"
    if "rbomb" in out:                                  # (owner 2026-12-11: the rose one's - no eating; the boomerang
        R.expect(rom, R.off(4, RBOMB_AT), bytes([0x20, DOD_BOMB & 0xFF, DOD_BOMB >> 8]), "the Dodongo's bomb check")
        rom[R.off(4, RBOMB_AT):R.off(4, RBOMB_AT) + 3] = J(0x20, "rbomb")      #  hits it: its mask's boomerang bit off)
        R.expect(rom, R.off(4, BOOM_MASK_AT), b"\xA9\xFF\x9D\xB2\x04", "the Dodongo's collision mask")
        rom[R.off(4, BOOM_MASK_AT) + 1] = 0xFF ^ BOOM_BIT
    if "dsmk" in out:                                   # (the Darkernut form's: no blast stun, fire's)
        rom[R.off(4, DSMK_AT):R.off(4, DSMK_AT) + 4] = J(0x20, "dsmk") + b"\xEA"
    for at in DPAL_AT:
        R.expect(rom, R.off(4, at), bytes([0x20, LEVEL_PAL & 0xFF, LEVEL_PAL >> 8]), "the Dodongo's palette")
        rom[R.off(4, at):R.off(4, at) + 3] = J(0x20, "dpal")
    # the Gohmas (GSHOT, GSPD, GPAL) and their bats (BAT: its update, frames, damage)
    R.expect(rom, R.off(4, GSHOT_AT), GSHOT_BYTES, "the Gohma's shot")
    rom[R.off(4, GSHOT_AT):R.off(4, GSHOT_AT) + 5] = J(0x20, "gshot") + b"\xEA\xEA"
    R.expect(rom, R.off(4, GSPD_AT), GSPD_BYTES, "the Gohma's walk's step")
    rom[R.off(4, GSPD_AT):R.off(4, GSPD_AT) + 6] = J(0x20, "gspd") + b"\xEA\xEA\xEA"
    R.expect(rom, R.off(4, GPAL_AT), GPAL_BYTES, "the Gohma's palette")
    rom[R.off(4, GPAL_AT):R.off(4, GPAL_AT) + 3] = J(0x4C, "gpal")
    # (the bone grey Manhandla's wand beam twice: owner 2026-12-13, gambit.relics' WDBL - every weapon's hit, WRAM
    #  $7C16, through the trampoline reserve_wbeam keeps)
    for at_, old, new in ((MSHOT_AT, MSHOT_BYTES, J(0x20, "mshot") + b"\xEA\xEA"),
                          *(() if {**DEFAULT_FORMS, **(var or {})}["manhandla"] != "plum"
                            else ((MDIE_AT, MDIE_BYTES, J(0x4C, "mdie") + MDIE_BYTES[3:]),)),   # ($A27C's RTS stays: a branch's)
                          (MPAL_AT, MPAL_BYTES, J(0x20, "mpal") + b"\xEA" + MPAL_BYTES[4:]),
                          (OPAL_AT, OPAL_BYTES, J(0x20, "opal")),
                          (PTICK_AT, bytes([0x20, PAT_UPD & 0xFF, PAT_UPD >> 8]), J(0x20, "ptick"))):
        R.expect(rom, R.off(4, at_), old, "the Manhandla")
        rom[R.off(4, at_):R.off(4, at_) + len(old)] = new
    o = R.off(7, UPDATE_TABLE) + 2 * BAT
    assert rom[o:o + 2] == rom[R.off(7, UPDATE_TABLE) + 2 * 0x69:R.off(7, UPDATE_TABLE) + 2 * 0x69 + 2], "BAT unused"
    rom[o:o + 2] = bytes([out["bat"] & 0xFF, out["bat"] >> 8])
    R.expect(rom, R.off(4, ASHOT_AT), ASHOT_BYTES, "Aquamentus' volley")
    R.expect(rom, R.off(4, ASHOT_AT + 8), ASHOT_BYTES, "Aquamentus' volley")
    if "ashot" in out:                                  # (the plum form's)
        rom[R.off(4, ASHOT_AT):R.off(4, ASHOT_AT) + 3] = J(0x20, "ashot")
    from . import enemies as EN
    for at_, old, lab in ((EN.NECK_DIED_AT, EN.NECK_DIED_BYTES, "ghp"), (EN.GLEE_INIT_AT, EN.GLEE_INIT_BYTES, "ghp1")):
        R.expect(rom, R.off(4, at_), old, "the Gleeok's heads' health")
        rom[R.off(4, at_):R.off(4, at_) + 5] = J(0x20, lab) + b"\xEA\xEA"
    R.expect(rom, R.off(4, FBSH_AT), FBSH_BYTES, "a Gleeok neck's head's shot")
    if {**DEFAULT_FORMS, **(var or {})}["gleeok"] in ("firebat", "frost"):   # (the firebat Gleeok's: its heads' bats -
        rom[R.off(4, FBSH_AT):R.off(4, FBSH_AT) + 5] = bytes([0x20, L["hshot"] & 0xFF, L["hshot"] >> 8, 0xEA, 0xEA])
                                                    #  gambit.enemies' HSHOT, the flying heads' too; the frost
                                                    #  one's: its ice flames, the necks' heads only)
    assert _wram(rom, FRAMES + KEESE + 1) == KEESE_FRAME and _wram(rom, FRAMES + CAVE_FLAME + 1) == FLAME_FRAME
    rom[R.off(1, FRAMES + BAT + 1 + 0x3870)] = KEESE_FRAME
    rom[R.off(1, DMG + BAT + 0x3870)] = BAT_DMG
    assert rom[R.off(7, ATTR + BAT)] == 0x81, hex(rom[R.off(7, ATTR + BAT)])
    rom[R.off(7, ATTR + BAT)] |= 0x28            # (no weapon's checks; its palette its own, not its frames')
    # the death's kill count: DEATH before gambit.enemies' WDEATH (gambit.leveling's call: the caller's dict)
    k = R.off(4, L["kdeath"])
    if rom[k:k + 3] == bytes([0x20, L["wdeath"] & 0xFF, L["wdeath"] >> 8]):
        rom[k + 1:k + 3] = bytes([out["death"] & 0xFF, out["death"] >> 8])
    # Link's harm: a stub in every bank 0-6 (WRAM code runs with any in)
    hs = common_stubs(COMMON).bytes()
    assert COMMON + len(hs) <= 0xBF50 and common_stubs(COMMON).labels["frame"] == FRAME_STUB
    for b in range(7):
        R.expect(rom, R.off(b, COMMON), b"\xFF" * len(hs), f"bank {b}'s common room")
        rom[R.off(b, COMMON):R.off(b, COMMON) + len(hs)] = hs
    w = R.off(1, HARM_AT + 0x3870)
    R.expect(rom, w, HARM_BYTES, "Link's harm: the knockback's JSR")
    rom[w + 1:w + 3] = bytes([COMMON & 0xFF, COMMON >> 8])
    # gambit.ganon: his update, his collision check
    o = R.off(7, UPDATE_TABLE) + 2 * G.GANON
    gs = G.bank4_stubs(0x8000, rom[o] | rom[o + 1] << 8)
    gat = space.best_fit(rom, REGIONS4, {"g": bytes(len(gs.bytes()))}, spare=("bank4",))["g"]
    gs = G.bank4_stubs(gat, rom[o] | rom[o + 1] << 8)
    rom[R.off(4, gat):R.off(4, gat) + len(gs.bytes())] = gs.bytes()
    rom[o:o + 2] = bytes([gs.labels["gan"] & 0xFF, gs.labels["gan"] >> 8])
    R.expect(rom, R.off(4, G.SKIP_AT), G.SKIP_BYTES, "Ganon's collision check")
    rom[R.off(4, G.SKIP_AT) + 1:R.off(4, G.SKIP_AT) + 3] = bytes([gs.labels["skip"] & 0xFF, gs.labels["skip"] >> 8])
    return {**out, "death": out["death"]}
