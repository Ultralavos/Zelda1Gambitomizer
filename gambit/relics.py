"""Relics (owner 2026-12-03): the gate into the new banks, the seed's relics, their pictures and save state.

The gate. The new banks (8-14, gambit.rom) are reached from code that can run with any bank mapped (the item draw
is called with bank 1 in for a cave's wares, bank 5 for a room's item; TurnOffVideo from banks 1-3, 5 and the
fixed bank). So the way in is a block at the same address in every switchable bank (0-6 and 8-14), after each
bank's reset stub ($BFD0-$BFF8; the bank's number is its only difference):

  DRAW  the item draw's start ($E71D: TAX / LDA $72C8,X, now JMP DRAW): TAX / CMP #RELIC / BCS GATE / LDA $72C8,X
        / JMP $E721. An item below RELIC goes on as before (5 cycles more); a relic goes through the gate, X = its code.
  GATE  PHA (the argument) / LDA #this bank / PHA / LDA #8 / JSR $FFAC; then in bank 8: JSR DISPATCH (X = the
        routine) / PLA / JSR $FFAC (the caller's bank back); then in the caller's: PLA / RTS. A comes back as the
        argument, or what the routine left in its place ($0104 + S); X is the routine's, Y the routine keeps.
  TOV   TurnOffVideo ($E625: LDA #0 / STA $2001 / STA $FE / RTS, now LDA #0 / STA $2001 / JMP TOV): STA $FE / TXA /
        LDX #1 / JSR GATE / TAX / LDA #0 / RTS. (The reset's own call, $E473, comes after $E444 has bank 5 in.)

Pictures. Background patterns $56-$5D (blank in the overworld's, the caves' and the levels' common background;
gambit.markers stays below) hold four 8x16 pictures, slot k at $56+2k/$57+2k. An 8x16 sprite whose tile is odd takes
its pair from the background table, so a relic item is sprite tile $57+2k, and the submenu can draw the pair as
background. The draw borrows the item tile table's entry for slot 4 (WRAM $78E7) for the call to $790C, the
palette from PAL[k], and puts it back.

What a slot holds (WANT): with the submenu opening or open ($E1 1-8) slots 0-2 the relics Link owns, in the seed's order;
else OFFER[k] (set where a relic is offered). LOADED[k] is what the slot holds now ($FF none, $FD unknown). Loads:
  TOV       every TurnOffVideo (the screen is off for the rest of the frame): every slot not as wanted, straight
            to the PPU. Bank 3's call (the level patterns are about to be loaded over them) marks all unknown, and a new area offers
            nothing yet (OFFER all $FF; the stack page isn't cleared at power on).
  rows      the submenu's opening rows (bank 5 $B27A: the blank row's record ends): one slot's record after it.
  draw      a relic drawn whose slot isn't as wanted yet (the screen on: a cave's wares, a room's): that frame.
  closing   the submenu's closing frames ($E1 = 9; its step tables' $810F entry, OW and UW): one slot a frame when the buffer is free.
Nothing of this runs in play's ordinary frames.

Save state (with the file: unused inventory bytes, cleared for a new file by the game): 2 bits a relic, relic i at
PLACES[i] (its byte, its lowest bit; never bit 0 of $0669 / $066A, Level 9's compass and map): 0 in its line, 1 gone (seen), 2 owned, 3 a shop's ware. STATE[4] ($067A) bits 3, 4, 0:
shop 1, 2, 3 has locked its wares (VISITED); bit 5 the book traded. (owner 2026-12-11) Each shop's locked ware per tier:
the file's stats card (gambit.stats.SHOPW)."""
from . import rom as R, space
from .asm import Asm

RELIC = 0x24                            # item code of picture slot 0 (codes RELIC..RELIC+3: slots 0-3)
SLOTS = 4
FIRST_TILE = 0x56                       # background tile of slot 0's top half
PIC_PPU = 0x1000 + 16 * FIRST_TILE      # $1560
DRAW, GATE, TOV = 0xBFD0, 0xBFDB, 0xBFED
BLOCK_END = 0xBFF9
DRAW_HOOK = 0xE71D                      # (fixed bank) TAX / LDA $72C8,X
DRAW_BYTES = bytes.fromhex("aabdc872")
TOV_HOOK = 0xE625                       # (fixed bank) TurnOffVideo
TOV_BYTES = bytes.fromhex("a9008d012085fe60")
SWITCH = 0xFFAC
DRAW_TAIL = 0xE76A                      # LDX #0 / STX $0C / LDX #$0F / JMP $790C (A = palette, Y = slot)
TILE_ENTRY, TILE_SLOT = 0x78E7, 4       # $78DC + $78B7[4]: the entry slot 4's sprite comes from
ROW_HOOK = 0xB27A                       # bank 5: LDA #$FF / STA $0306 (the submenu's blank row record's end)
ROW_BYTES = bytes.fromhex("a9ff8d0603")
CLOSE_ENTRIES = (0x801F, 0x8036)        # bank 5: the submenu step tables' entry 8 (closing: $810F), OW and UW
CLOSING = 0x810F
SUBMENU = 0xE1                          # the submenu's step (0 closed, 1-7 opening, 8 open, 9 closing: seen in play)
CLOSING_STEP = 9
BUF = 0x0302                            # the tile buffer ($0301: its length so far)
BUF_ROOM = 0x01                         # a draw's picture record goes in only when the buffer is empty (then checked)
# RAM (the stack page's unused bottom, gambit.ram)
PAL, OFFER, LOADED = 0x0198, 0x019C, 0x01A0
TMPK, TMPS, SAVY, CNT, TMPO = 0x01A4, 0x01A5, 0x01A6, 0x01A7, 0x01A8
CURSH, VAL, MSK, TT, F1, F2, PEND, TMPX = 0x01A9, 0x01AA, 0x01AB, 0x01AC, 0x01AD, 0x01AE, 0x01AF, 0x01B0
DT = 0x01B1                             # RAM: the new room's four door types (N, S, W, E; X-ray Glasses)
XM = 0x01B5                             # RAM: X-ray Glasses' writes: 0 straight to the PPU, else the tile buffer
# save (the inventory's unused bytes; gambit.ram)
STATE = (0x066B, 0x0669, 0x0678, 0x0679, 0x067A)
# (owner 2026-12-04: Level 9's compass and map are bit 0 of $0669 / $066A, the game's - a relic there showed them)
# relic i's byte and lowest bit: 0-3 $066B (the fairy's slot, never kept); 4-6 $0669 bits 1-6; 7-9 $066A bits 1-6;
# 10-17 $0678-$0679
PLACES = ([(0x066B, 2 * i) for i in range(4)] + [(0x0669, 1 + 2 * i) for i in range(3)]
          + [(0x066A, 1 + 2 * i) for i in range(3)]     # (owner 2026-12-11: 18 relics - $066A bits 3-6 too)
          + [(0x0678 + (i >> 2), 2 * (i & 3)) for i in range(8)])
OWNED = 2
TIERS, PER_TIER = 3, 6                  # (owner 2026-12-11: 18 relics, 6 a tier)
NSHOPS, BOOK_I = 3, 3                   # (owner 2026-12-11: three relic shops; the book old man's index, CURSH 3)
NREL = TIERS * PER_TIER
BLANK = NREL                            # the blank picture's index (an empty RELICS box place)
FN_BOMB, FN_JAM, FN_XRAY, FN_XRAY2, FN_XRAY4, FN_FIRE, FN_BOOM = 7, 8, 9, 10, 11, 12, 13
SKULL, RODPAL = 0x01B6, 0x01B7          # RAM (WRAM_POKES): Skull Ring owned 1; the wand's palette bit (0: the rod)
HASTE, BARGAIN = 0x016A, 0x016B         # RAM (WRAM_POKES; 0 when not in the seed): Gem of Haste, Ring of Bargaining owned
SPEED_AT, SPEED_BYTES = 0xB366, bytes.fromhex("a9608500")   # bank 5 InitLinkSpeed: LDA #$60 / STA $00
BARGAIN_SAVE = 0x7F16                   # (+ 23 * the file) gambit.deck's last dealt-cards byte: its high nibble the
BARGAIN_FILE = (0, 23, 46)              #  ring's purchases (0-9; the deck's 20 cards use bits 0-3)
EMBER, REGEN = 0x0165, 0x0171         # RAM (WRAM_POKES; 0 when not in the seed): Ember Hourglass, Regeneration Stone
# (owner 2026-12-06) the boss stones' RAM (set by SWORD at each load and relic taken): BSTONE a bit each owned stone
# (bits 7, 6 read with BIT), PATRA_X 1, or 0 with the Stone of Patra (its maneuver's flip EORs it)
BSTONE, PATRA_X = 0x010C, 0x010D
# (owner 2026-12-07, bug: the stones were off after a room change) the game clears $010C at a room's load (bank 5
# $84D3: STA $010C, A 0; it never reads it): taken out, BSTONE kept
BSTONE_CLR, BSTONE_CLR_BYTES = 0x84D3, bytes.fromhex("8d0c01")
# (owner 2026-12-08, the Stone of the Dueling Wizard) the Wizzrobe's mask each frame, before the game's own beam check
# ($A04D): LDA #$F6 / STA $04B2,X (bank 4); WRAM's check of slot $12 (state $30 up: the wand's stab, as the sword's)
WMASK_AT, WMASK_BYTES, CHECK_STAB = 0xA040, bytes.fromhex("a9f69db204"), 0x7D5F
STONE_BIT = {"stone of aquamentus": 0x01, "stone of digdogger": 0x02, "stone of gleeok": 0x04,
             "stone of manhandla": 0x08, "stone of dodongo": 0x40, "stone of ganon": 0x80,
             "stone of the dueling wizard": 0x10}   # (owner 2026-12-08: the wand hurts Wizzrobes, gambit.enemies' WCHK)
# (owner 2026-12-08) the Fire Bracelet (power bracelet first; only in a seed with a frost boss, never with the
# Boomstick or the Anti-Magic Charm): BSTONE's last bit (FLAG_BITS: set as the stones' are). Link's own flames never
# hurt him (the fixed bank's flame touch, $F8D9's LDA $04F0: FB_TOUCH ORs the bit in - FB_STUB, WRAM); the frost bosses
# take the sword (its swing, its beam, the wand's swing) and its swing freezes Link no more (gambit.enemies2: FRFR's
# masks, the frost Gleeok's FGFR); the wand's shot ends in a flame (BOOM: the book's own flame, $F3DE) and so does the
# sword's beam ($F416, its spread: FN_BEND, bank 9's BEND - the book's flame made the same way).
FB_BIT = 0x20
FLAG_BITS = {"fire bracelet": FB_BIT}
# (owner 2026-12-09) the Doomsday Clock: a clock picked up kills the room's monsters (DOOM_TYPES: not the bosses, the
# Bubbles, the traps) instead of stopping them. The fixed bank's play frame ($EC7A: while the clock is on, Link's
# invincibility $04F0 + $10) becomes LDX #FN_DOOM / JSR GATE: bank 9's DOOM - owned, the clock off and each one
# through the game's DealDamage (WRAM $7C54: [07] $FF, [09] 1: the kill count, the drops, the XP as ever); else the
# game's step. The Heart Retainer: the continue (bank 5's mode 8: 3 hearts, $8B6D PRG0 / $8B77 PRG1) becomes LDX
# #FN_HRET / JSR GATE: bank 9's HRET - owned, every container full; else the game's 3.
FN_DOOM, FN_HRET = 0x43, 0x44
# (owner 2026-12-09) the potion powders (one a seed, MUTEX): a potion drunk (WieldPotion's DEC Potion: DRINK, then
# bank 9's POTFX through the gate) arms them until Link leaves the room (mode 4's last step, every room's entry: x4,
# then bank 9's POTOFF; a level's load makes bank 1's WRAM copy - and so the game's bytes - again too).
# Power Potion Powder: DealDamage's STA $0604 (WRAM $7C56, after LDA #2 - every weapon's hit comes through it)
# becomes JSR POW (bank 1's free $ADFA, WRAM $758A - the Fire Bracelet's FB_STUB, so never with it: MUTEX): STA $0604
# / LDA $07 / ADC #$20 / STA $07 / RTS - 2 damage more (and a carry's sixteenth). Defense Potion Powder: Link's damage's
# LDY Ring (WRAM $7B5B, the halving loop's count) reads DEFRING instead (bank 1's free $B75D, WRAM $7EED: the ring
# + 1 as the potion goes down) - one halving more.
FN_POTFX, FN_POTOFF = 0x45, 0x46
POWDERS = ("power potion powder", "defense potion powder")
DEAL_W, DEAL_W_BYTES = 0x7C56, bytes.fromhex("8d0406")
POW_BYTES = bytes.fromhex("8d0406a5076920850760")
RING_LDY_W, RING_LDY_BYTES = 0x7B5B, bytes.fromhex("ac6206")
DEFRING = 0x7EED                        # (bank 1 $B75D: past the Vampiric Boomerang's $B751-$B75B; copied to WRAM)
POW_STUB = [0x758A]                     # (WRAM: bank 1's $ADFA, FB_STUB's)
CLOCK_AT, CLOCK_BYTES = 0xEC7A, bytes.fromhex("ad6c06f009adf0041869108df004")
CONT_BYTES = bytes.fromhex("ad6f0629f009028d6f06")      # (bank 5: PRG0 $8B6D, PRG1 $8B77)
DEAL_DAMAGE = 0x7C54
DOOM_TYPES = (tuple(range(0x01, 0x18)) + (0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x21, 0x22, 0x23, 0x24, 0x27, 0x28, 0x2A,
              0x30))       # (Lynels to Like Likes, Peahats, Keese, Armos, Ghini, Wizzrobes, Wallmasters, Ropes, Stalfos, Gibdos)
FN_BEND = 0x13
# (owner 2026-12-12) the Frozen Wand Tip: 1 damage (WRAM_POKES); BOOM (the shot's hit) freezes the monster it hits
# (its stun $3D, FROST_T: one it can hurt - its mask's $10 bit clear - still alive, of DOOM_TYPES: no boss), the
# monster's slot the WRAM hit check's PHA ($0109 + S in BOOM, the return to $7CD8 under it: a hit, not a wall). The
# shot's flight ($F379: LDA $0394,X / BNE +0, the game's dead bytes) becomes LDX #FN_ICE / JSR GATE: bank 9's ICE -
# owned, in a level, the wand's shot ($AC bit 7): the square under its middle, water ($F4: the lava and blood are
# the level's colors), becomes ice - PlayAreaTiles' four $68 (sand: walkable, below the room's first solid $78; no
# water layout has sand) and the same through the tile buffer, its attribute quadrant palette 0 (white, grey, blue;
# the byte's other squares palette 2 unless ice too, or 3 if water - its blue). The room's next layout
# brings the water back. X back to the shot's $0E.
FN_ICE, FROST_T = 0x59, 0x18     # (FROST_T: the stun counts down once in 10 frames - 4 seconds)
ICE_AT, ICE_BYTES = 0xF379, bytes.fromhex("bd9403d000")
ICE_TILE, WATER_TILE = 0x68, 0xF4
FN_COUNT = 0x5F                           # (owner 2026-12-08: the gate's tables 72 long - $40-$47 past the first 64;
                                          #  2026-12-10: 79, gambit.stats' $48-$49, gambit.enemies2's $4A-$4D,
                                          #  gambit.leveling's $4E, gambit.statscreen's $4F, gambit.stats' BD $50,
                                          #  2026-12-11: gambit.statscreen's RPIC $51, gambit.enemies2's rose
                                          #  Dodongo $52-$53, gambit.enemies' Pols $54, the gold
                                          #  Aquamentus $55-$56, gambit.rare $57-$58, 2026-12-12: ICE $59, gambit.omb $5A-$5B,
                                          #  2026-12-13: the frost Manhandla's FMFR $5C, WDBL $5D, RGONE $5E)
FROST_MAN = [False]                       # (owner 2026-12-13: the seed's Manhandla the frost one - FIRE: fire double)
# (owner 2026-12-13) WDBL (FN_WDBL, bank 8): every weapon's hit (WRAM $7C16: LDA $04B2,X - its JSR to the trampoline
# gambit.enemies2.reserve_wbeam keeps in bank 1's WRAM copy, any bank in: the gate, A the monster) doubles $07, the
# damage: the bone grey Manhandla's parts (MANF) by the wand's shot (GREY_MAN); with the Frozen Wand Tip owned, the
# seed's firebat bosses (FIREBATS: gambit.enemies2.firebat_targets - types, the flag on in their fight) by its shot
# ($09 the wand's $10) and the wand's stab (slot $12, $09 1). The plum Dodongo instead: stunned, the shot kills it as
# the bats' flames do (BOOM: its bomb drop; PLUM_DOD)
FN_WDBL = 0x5D
GREY_MAN, FIREBATS, PLUM_DOD = [False], [], [False]
WDBL_HIT, WDBL_HIT_BYTES = 0x7C16, bytes.fromhex("bdb204")
BEAM_END, BEAM_END_BYTES = 0xF416, bytes.fromhex("f6aca9fe959860")   # (fixed) the sword's beam blocked: INC its state
FB_TOUCH, FB_TOUCH_BYTES = 0xF8D9, bytes.fromhex("adf004d03f")      # (fixed) Link's flame: LDA $04F0 / BNE (no touch)
MAKE_FIRE, CANDLE_USED = 0x714F, 0x0513                              # WRAM: the candle's flame; its once a screen
FB_STUB = 0xADFA                        # bank 1's free 10 bytes (WRAM $758A; once the Vampiric Boomerang's plan, unused)
# bank 4 (both ROMs): Aquamentus' volley's second shot (JSR ShootFireball55: the stone returns from the volley); the
# Dodongo's bloated jump table's Die (a pointer: the stone's help drop, a bomb, first); a little Digdogger's target
# speed's INC (the stone: half its fraction | $80, $00A0-$00C0 for $0140-$0180; the split's too, DIG_SPLIT); the Gleeok's flying head's type (the
# stone: none); Patra's maneuver flip (LDA / EOR #1 / STA / TYA, a dead TYA: EOR PATRA_X in place); Ganon's move
# (JSR the blue Wizzrobe's: the stone draws him after, Ganon_DrawBody)
STONE_HOOKS = {"stone of aquamentus": (0x9801, "202f98"), "stone of dodongo": (0x990C, "5299"),
               "stone of digdogger": (0x96E7, "fe4404"), "stone of gleeok": (0xA743, "a9469d4f03"),
               "stone of patra": (0xAB9F, "bd5e0449019d5e0498"), "stone of ganon": (0xAD1E, "201d9e")}
GANON_DRAW = 0xAEB5
DIG_SPLIT = 0x95C4                      # (bank 4) the split's own INC of each child's target (the same stub)
FLAG_RELICS = {"gem of haste": HASTE, "ring of bargaining": BARGAIN, "ember hourglass": EMBER, "regeneration stone": REGEN}
FN_HEAL, FN_QSEL = 0x21, 0x22                          # bank 8: a quarter heart (the Vampiric Boomerang, the Regeneration Stone)
# (owner 2026-12-05) the Vampiric Boomerang: HandleMonsterDied's INC WorldKillCount (bank 1 $B4E6, run from WRAM
# $7C76) becomes, while it's owned (WRAM pokes), JSR VAMP: bank 1's free $B751 (WRAM $7EE1): the INC, and with the
# boomerang's slot ($0F, Y) the heal, through bank 1's free $ADFA (WRAM $758A: LDX #FN_HEAL / JMP GATE), X kept
KILL_WRAM, VAMP, VAMP2 = 0x7C76, 0xB751, 0xADFA
# (owner 2026-12-06, 0.217) the six: Pouch of Extra Potions, Ghost Farmer Charm, Amulet of Blast Protection, Bomb Bag
# of Replenishment, Explosive Charm, Bomb Emblem. Their bank 8 routines are in bank 9 (bank 8 is all but full): TO9,
# the same bytes at the same address in banks 8 and 9 (LDA #9 / JSR SWITCH / JSR DISP9 / LDA #8 / JSR SWITCH / RTS:
# each JSR SWITCH goes on in the other bank), and DISP9 at bank 9's $8000 dispatches X as bank 8's does. A bank 9
# routine's argument is at $0106 + S (TO9's JSR), the others' $0104.
FN_DIED, FN_POUCH, FN_PFIX, FN_CHARM, FN_CYCLE, FN_BDET, FN_PART = 0x2D, 0x2E, 0x2F, 0x30, 0x31, 0x32, 0x33
FN_LVDRAW = 0x34                        # (owner 2026-12-06: gambit.leveling's "LV-N" over -LIFE-)
FNS9 = (FN_DIED, FN_POUCH, FN_PFIX, FN_CHARM, FN_CYCLE, FN_BDET, FN_PART, FN_LVDRAW, FN_BEND)
LV_PPU = 0x2056                         # the status bar's row 2, columns 22-30: "LV-N  A-N" over -LIFE- (row 3,
                                        # columns 23-28; column 21 is the white palette's)
TO9 = 0xBF42                            # banks 8 and 9 (gambit.space's bank8 / bank9 end before it)
POTION = 0x065E
POT_OFF = 0x72F3                        # WRAM: the potion's palette offset (ItemSlotToPaletteOffsetsOrValues[7], 0:
                                        # its count is its palette; $FF: 3 -> 2, $FD: 4 -> 1)
# (the potion's own sprite patterns $40-$41 take its picture by the count: the common sprite patterns are loaded once,
# never over again as levels load; a narrow object's tile must be $20-$61, and no free pair is there)
POT_DRINK = bytes.fromhex("ad5e06f00bce5e06")   # bank 5 WieldPotion: LDA Potion / BEQ / DEC Potion (PRG0 $8EB6, PRG1 $8EC0)
CYCLE_AT, CYCLE_BYTES = 0xFCAE, bytes.fromhex("ad2a05186901c90ad002a9008d2a05")   # (fixed) WorldKillCycle's step
CLOUD_AT, CLOUD_BYTES = 0xF9C2, bytes.fromhex("b5ac290f38e902850ca000840fc884048405a0014c1579")   # (fixed)
                                        # DrawBombOrCloudNoFlashing (Link's bombs only: banks 5 or 2 in) and DrawCloud
                                        # (an enemy's cloud too: bank 4), palette 1
BLAST_AT, BLAST_BYTES = 0xF950, bytes.fromhex("a91020806d")    # (fixed) UpdateBomb: the blast's sound (state $13)
BOMB_DMG_W = 0x7CFA                     # WRAM: CheckMonsterBombOrFireCollision's LDA #$40 (a bomb's damage)
LINK_HARMED, SHOVE, PLAY_EFFECT = 0x7B4F, 0x7E26, 0x6D80   # WRAM: Link_BeHarmed ([0D] hearts, [0E] partial), BeginShove
INVINCIBLE = 0x04F0                     # Link's invincibility timer
EMBLEM_HURT = 8                         # (owner 2026-12-06) hearts; 4 with the Amulet of Blast Protection
BOMB_RELICS = ("pouch of extra potions", "ghost farmer charm", "amulet of blast protection",
               "bomb bag of replenishment", "explosive charm", "bomb emblem")
SEED = []                               # (install: the seed's relics, for gambit.enemies2's bank 8 routines)
SEED_PRICES = []                        # (install: their prices, for gambit.spoiler)
POT_ART = [bytes(32)] * 3                # (install: the game's potion, the orange and white ones, from it)
BUBBLE_HIT, BUBBLE_BYTES = 0x845F, bytes.fromhex("a506f0")   # bank 4 UpdateBubble: LDA $06 / BEQ exit / LDA $034F,X
ROD_PAL_HOOK, ROD_PAL_BYTES = 0xF7E6, bytes.fromhex("09014cf2f7")   # (fixed, bank 5 in) the wand in the hand: ORA #1
ROD_SHOT_HOOK, ROD_SHOT_BYTES = 0xF816, bytes.fromhex("e012d040")   # (fixed, bank 5 in) the wand's stab: the shot
BOOM_HOOK, BOOM_BYTES = 0xF3D9, bytes.fromhex("ad6106f035")   # (fixed) the shot blocked: LDA $0661 / BEQ (the book's fire)
EXCLUSIVE = ("divining rod", "boomstick")
# (owner 2026-12-08) never in one seed (pick): the Anti-Magic Charm with the Beam Emblem or the Dueling Wizard's stone
MUTEX = {"anti-magic charm": ("sword beams", "stone of the dueling wizard", "boomstick"),   # (+ the Boomstick: its shot)
         "power potion powder": ("defense potion powder", "fire bracelet"),   # (owner 2026-12-09: one or the other;
                                                                          #  POW in the Fire Bracelet's FB_STUB)
         "fire bracelet": ("boomstick", "anti-magic charm"),
         "frozen wand tip": ("divining rod", "anti-magic charm")}    # (owner 2026-12-12: no wand shot with them)     # (owner 2026-12-08: its beams' flames)
# (owner 2026-12-03) The book old man: a third potion shop (shop A's cave, the old man drawn: $0350 $6A). "BRING ME A
# BOOK WHEN YOU'RE LEVEL N" (N 8-12 a seed; Link's level: his heart containers); at level N with the book: one relic
# of each tier not seen yet (in its line, Link may have it) at half price; one bought (Link may then hold 4), the
# others are gone, the book turns blue (it does nothing with relics on) and he thanks Link from then on.
# (owner 2026-12-05) He has his own list: the seed's relics of BOOK_RELICS, shuffled as the seed is made; at a visit
# he deals the first two in its order that Link doesn't own and may have (PREREQ), left and right, at half price;
# one bought, the book is his (the other stays wherever else it is).
# (owner 2026-12-06) and every boss stone: a new one goes in BOSS_STONES and so on his list
BOSS_STONES = ("stone of ghoma", "stone of aquamentus", "stone of dodongo", "stone of digdogger", "stone of gleeok",
               "stone of manhandla", "stone of patra", "stone of ganon")
ENEMY_STONES = ("stone of the dueling wizard",)   # (owner 2026-12-08) stones for monsters, not bosses (STONE_BIT too)
BOOK_RELICS = ("skull ring", "holy fire", "ember hourglass", "statue jammer", "mystical map", "gem of haste",
               "fire bracelet", "doomsday clock", "heart retainer") + BOSS_STONES     # (owner 2026-12-08: the Fire
                                                                       #  Bracelet too; 2026-12-09: the two new ones)
BOOK_N, BOOK_SLOTS = 2, (0, 2)
BOOK, BOOK_DONE, BOOK_PAL = 0x0661, 0x20, 0x72F6        # (STATE[4] bit 5; WRAM: the book's palette, 2 red / 1 blue)
OLD_MAN = 0x6A
BOOK_Q, THANKS_Q = 0x26, 0x27           # two quotes past the game's 38 (QUOTE_LDY)
INSCRIBE_Q = 0x28                       # (owner 2026-12-04) his words with the relics out: a third
RELIC_Q = 0x29                          # (owner 2026-12-09) the relic shops' own words (with the book old man's
RELIC_WORDS = (["YOU CAN ONLY BUY ONE", "OF MY RELICS.", "CHOOSE WISELY!"],   #  quotes; bank 1's room: the shorter
               ["ONLY ONE OF MY RELICS.", "CHOOSE WISELY!"])                 #  when the longer doesn't fit; none:
RELIC_Q_ON = [False]                                                        #  shop A's)
QUOTE_LDY = 0x8834                      # bank 1: LDY $0415 / LDA $8000,Y (the quote's pointer)
SHOT_DONE = 0xF411                      # (fixed) LDX #$0E / JMP: the shot ends
FIRE_HOOK = 0xB588                      # bank 1 (WRAM $7D18): a bomb's or flame's hit: JSR $7C16 (the damage, $07)
FIRE_BYTES = bytes.fromhex("20167cbdb2042509")   # / LDA $04B2,X / AND $09 (the weapon checks run with bank 4 in)
UNDEAD = (0x21, 0x22, 0x2A, 0x30, 0x16, 0x1A)   # (owner 2026-12-03) Ghini, Stalfos, Gibdo, Pols Voice; (2026-12-08)
                                                #  Peahats, the ghosts of flowers
CANDLE = 0x065B
ROOM4_HOOK = 0x87C2                     # bank 5: mode 4's last step (STA $13) / STA $051F / RTS: a room shown at once
XRAY_TAIL = bytes.fromhex("a22b20e1b0e61360")  # bank 5: LDX #$2B / JSR $B0E1 / INC $13 / RTS (a room change's step
                                        # after an attribute half; PRG0 $8CA4, PRG1 $8CAE): the hook at its INC


def xray_hook(rom) -> int:
    b = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
    i = b.find(XRAY_TAIL)
    assert i >= 0 and b.find(XRAY_TAIL, i + 1) < 0, "the room change's step"
    return 0x8000 + i + 5
DIRS = (0x08, 0x04, 0x02, 0x01)         # N, S, W, E (the room's door bits, $EE and its memory)
WALK1, WALK2 = 2, 3
# X-ray Glasses: a door side's attribute bytes in the level's room (nametable rows 8-29: attribute rows 2-7), as
# (attribute index, its own value (a room change writes $AA over rows 2-7), its quadrants' mask): the side's 16x16 squares take palette 0 (the status bar's
# grey) for a bomb hole not yet blown, 1 (its orange) for a walk-through wall
XRAY_SIDES = {
    0: [(2 * 8 + 3, 0xAA, 0xCC), (2 * 8 + 4, 0xAA, 0x33)],                    # N: cols 14-17, rows 8-11
    1: [(6 * 8 + 3, 0xAA, 0xC0), (6 * 8 + 4, 0xAA, 0x30), (7 * 8 + 3, 0xAA, 0x0C), (7 * 8 + 4, 0xAA, 0x03)],  # S
    2: [(4 * 8 + 0, 0xAA, 0xFF), (5 * 8 + 0, 0xAA, 0x0F)],                    # W: cols 0-3, rows 16-21
    3: [(4 * 8 + 7, 0xAA, 0xFF), (5 * 8 + 7, 0xAA, 0x0F)],                    # E: cols 28-31
}


def xray_records(side, pal, nt_hi) -> bytes:
    """The tile buffer records that color one door side (pal 0/1; 2: its own colors) in the nametable whose
    attributes start at nt_hi:$C0."""
    out, run = b"", []
    cells = XRAY_SIDES[side]
    k = 0
    while k < len(cells):                           # (runs of neighbouring bytes as one record)
        idx, own, mask = cells[k]
        group = [cells[k]]
        while k + len(group) < len(cells) and cells[k + len(group)][0] == idx + len(group):
            group.append(cells[k + len(group)])
        vals = [o if pal == 2 else (o & ~m & 0xFF) | ((pal * 0x55) & m) for _, o, m in group]
        out += bytes([nt_hi, 0xC0 + idx, len(vals)] + vals)
        k += len(group)
    return out
STATUE_HOOK = 0x86D2                    # bank 4, the statues: LDA #$55 / JSR $82AF (a fireball from one)
STATUE_BYTES = bytes.fromhex("a95520af82")
KEY_TABLE, KEY_VALUE = 0x72C8 + 0x19, 0x11      # WRAM: a small key's value (add, 1)
# The relics that change WRAM's copy of bank 1 (tables, and operands of its weapon code): (address, without, with).
# Set at each TurnOffVideo (bank 1's copy is made again as a level loads) and when a relic is taken.
WRAM_POKES = {
    "key hoarder": [(KEY_TABLE, KEY_VALUE, KEY_VALUE + 1)],
    "sword mastery": [(0x7D26, 0x10, 0x20), (0x7D27, 0x20, 0x30), (0x7D28, 0x40, 0x50),   # the swing (table)
                      (0x7CBA, 0x40, 0x50), (0x7CC3, 0x20, 0x30), (0x7CC9, 0x10, 0x20)],  # the beam (LDY #s)
    "boomerang mastery": [(0x7C0F, 0x00, 0x10)],                                          # LDA #0 / STA $07
    "unlimited blue candle": [(0x715E, 0x01, 0xFF)],     # (bank 1 $A9CE) the candle's once-a-screen test: CMP #1
    # (owner 2026-12-03: +2) an arrow: LDA #$20 / LDY $0659 / CPY #1 / BEQ +1 / ASL (bank 1 $B5E8) becomes
    # LDA #$40 / LDY $0659 / DEY / BEQ +2 / ORA #$20: wood $40, silver $60
    "bow mastery": [(0x7D79, 0x20, 0x40), (0x7D7D, 0xC0, 0x88), (0x7D7E, 0x01, 0xF0), (0x7D7F, 0xF0, 0x02),
                    (0x7D80, 0x01, 0x09), (0x7D81, 0x0A, 0x20)],
    # (owner 2026-12-04: it didn't work: the sword's own check passed, the hit's ($7C16, every weapon) still parried)
    "shield breaker": [(0x7DAE, 0x0B, 0xFF), (0x7DB2, 0x0C, 0xFF),   # (bank 1 $B61E, $B622) the sword's Darknut checks
                       (0x7C40, 0x0B, 0xFF), (0x7C44, 0x0C, 0xFF)],  # ($B4B0, $B4B4) the hit's: no parry
    # (the fixed bank's beam test, $F860: LDA $0529 / BNE: a beam, else full hearts only; the game only clears $0529,
    # the status bar's heart drawing ($A73E, WRAM $6ECE: STA $0529, as BIT with the relic) among it)
    "sword beams": [(0x6ECE, 0x8D, 0x2C), (0x0529, 0x00, 0x01)],
    "skull ring": [(SKULL, 0x00, 0x01)],
    "gem of haste": [(HASTE, 0x00, 0x01)],
    "ring of bargaining": [(BARGAIN, 0x00, 0x01)],
    "ember hourglass": [(EMBER, 0x00, 0x01)],
    "regeneration stone": [(REGEN, 0x00, 0x01)],
    # (owner 2026-12-06) a bomb's damage 8 ($80); the enemies' red bombs ($29, $54) 2 hearts, not 4
    "bomb emblem": [(BOMB_DMG_W, 0x40, 0x80)],
    "amulet of blast protection": [(0x7A4A + 0x29, 0x04, 0x02), (0x7A4A + 0x54, 0x04, 0x02)],
    # (the stab, WRAM $7D6D: LDA #$20 / STA $07, $10 with the rod; the wand in the hand in Link's colors)
    "divining rod": [(0x7D6D, 0x20, 0x10), (RODPAL, 0x01, 0x00)],
    # (owner 2026-12-08) Anti-Magic Charm: no wand shot (RODPAL 0, the Divining Rod's: the wand in Link's colors) and
    # no sword beam (WRAM $711F, the shot's start - the fixed bank's only call, $F82E, for the wand's or the sword's;
    # the wand's stopped already - JMP $F855: the slot cleared, RTS); the beams Link takes - the Lynel's sword ($57),
    # the Wizzrobes' spells ($58 blue, $59 red), $5A - a quarter (2 hearts: a half; 4: 1)
    "anti-magic charm": [(0x711F, 0xA0, 0x4C), (0x7120, 0xF0, 0x55), (0x7121, 0x85, 0xF8), (RODPAL, 0x01, 0x00),
                         (0x7A4A + 0x57, 0x02, 0x80), (0x7A4A + 0x58, 0x02, 0x80), (0x7A4A + 0x59, 0x04, 0x01),
                         (0x7A4A + 0x5A, 0x04, 0x01)],
    # (owner 2026-12-12) the Frozen Wand Tip: the wand's shot's damage (WRAM $7CB0, the shot's hit: LDY #$20) 1
    "frozen wand tip": [(0x7CB1, 0x20, 0x10)],
}
BOMB_HOOK = 0xF99F                      # (fixed bank) a bomb's blast by a wall: JSR $A3F6 (bank 5: the door's type)
DOOR_TYPE = 0xA3F6
BOMB_HOLE, LOCKED, LOCKED2 = 4, 5, 6
SWORD_DAMAGE, SWORD_BASE = 0x7D26, (0x10, 0x20, 0x40)   # WRAM: the swords' damage (bank 1's copy: $B596)
BOX_ROW0 = 14                           # the item screen's RELICS box: nametable rows 14-17, left of the B box
BANKS = [b for b in range(R.BANKS - 1) if b != 7]
FN_TOV, FN_PIC1, FN_SHOP, FN_TAKE, FN_RSHOP = 1, 2, 3, 4, 5
RESET_RET, RESET_RET2 = 0xE475, 0xE451                      # (the reset's JSR $E625 at $E473: its return address - 1)
FN_RGONE = 0x5E                         # (owner 2026-12-13) an old man's relic out of the line once Link chooses
FN_RDECK, FN_RSHR = 0x19, 0x1A          # (owner 2026-12-04) a relic for a deck spot / Level 9's stair; a shrine's prize
# (owner 2026-12-04) Relics beyond the shops (Relics on): the deck's relic card the first of tier 1's line Link may
# have (gone from the line as it is dealt: the spot keeps it); the levels' old men the first of tier 2's, a shrine's
# prize tier 3's (gambit.offers' "relic" odds; shown: gone from the line, a shrine's kept in its prize room's
# memory, the low nibble: its 3 solid sides' door bits, never set); Level 9's other stair tier 3's first (only
# shown). Never once Link holds 3 (the book's not counted); none from the old men once he took one from them.
RELIC_SLOT, FLOOR_SLOT = 1, 3           # the picture slots: an old man's or a shrine's relic; a deck spot's
OLD_MAN_RELIC = 0x04                    # gambit.bombup.FLAGS bit 2: a relic taken from an old man
LABELS = {}                             # (bank 8's routines' labels, for gambit.offers' OK8)
WARE, GONE = 3, 1
VISITED = (0x08, 0x10, 0x01)            # STATE[4]: shop 1, 2, 3 has locked its wares
TAKE_SRC, TAKE_BYTES = 0x6C11, bytes.fromhex("aabda472")   # (file) bank 1's copy of TakeItem's $7391: TAX / LDA $72A4,X
SHOP_QUOTE = 0x0E                       # shop A's words (gambit.offers.SHOP_QUOTES[0]): YOU CAN ONLY BUY ONE.
SHOP_DEST = 0x1D                        # a relic shop's destination: shop A's cave (its keeper, its take memory)
POTION_SHOP = 0x1A
PREREQ = {None: (0x57, 0), "sword": (0x57, 1), "bombs": (0x58, 1), "boomerang": (0x74, 1), "candle": (0x5B, 1),
          "bow": (0x5A, 1), "wand": (0x5F, 1), "bombup": (0x7C, 9), "bracelet": (0x65, 1)}   # (page $06 byte, at least; $067C the most bombs)
PREREQ2 = {"boomerang": (0x75, 1)}      # (or this one)


def block(bank: int) -> bytes:
    a = Asm(DRAW)
    a.label("draw").b(0xAA, 0xC9, RELIC).br(0xB0, "gate").abs(0xBD, 0x72C8).abs(0x4C, DRAW_HOOK + 4)
    a.label("gate").b(0x48, 0xA9, bank, 0x48, 0xA9, 0x08).abs(0x20, SWITCH)
    a.abs(0x20, "dispatch").b(0x68).abs(0x20, SWITCH)
    a.b(0x68, 0x60)
    a.label("tov").b(0x85, 0xFE, 0x8A, 0xA2, FN_TOV).abs(0x20, "gate").b(0xAA, 0xA9, 0x00, 0x60)
    a.labels["dispatch"] = 0x8000
    out = a.bytes()
    assert (a.labels["gate"], a.labels["tov"], DRAW + len(out)) == (GATE, TOV, BLOCK_END), \
        (hex(a.labels["gate"]), hex(a.labels["tov"]), hex(DRAW + len(out)))
    return out


# ---- the seed's relics -------------------------------------------------------------------------------------------
# A picture: 16 rows of 8 (. 1 2 3: the palette's colors), drawn here, original.
PICTURES = {
    # (owner 2026-12-03) a key over a 2
    "key hoarder": ["..33....", ".3..3...", ".3..3...", "..33....", "...3....", "...33...", "...3....", "...33...",
                    "........", ".22222..", ".....2..", ".22222..", ".2......", ".22222..", "........", "........"],
    # (owner 2026-12-03) +1 over a sword
    "sword mastery": [".3...3..", "333.33..", ".3...3..", ".....3..", "....333.", "...3....", "..323...", "..323...",
                      "..323...", "..323...", ".11111..", "...2....", "...2....", "..111...", "........", "........"],
    # (owner 2026-12-03) a bomb with a keyhole
    "bombsmith": ["......3.", ".....1..", "....1...", "...11...", ".222222.", "22222222", "222..222", "22....22",
                  "222..222", "222..222", "22....22", "22222222", ".222222.", "..2222..", "........", "........"],
    # (owner 2026-12-03, his pick) a no-fire sign: a fireball in a slashed ring
    "statue jammer": ["........", "..1111..", ".1....1.", "1..2..11", "1.232.11", "1.2321.1", "1.22.1.1", "1..21..1",
                      "1..1...1", "1.1....1", ".1....1.", "..1111..", "........", "........", "........", "........"],
    # (owner 2026-12-03, his drawing) the glasses on end: two lenses
    "x-ray glasses": ['..2.....', '...2....', '..222...', '.21312..', '.23132..', '.21312..', '..222...', '...2....', '...2....', '..222...', '.21312..', '.23132..', '.21312..', '..222...', '...2....', '..2.....'],
    # (2026-12-03) an infinity sign over a candle
    "unlimited blue candle": [".22.22..", "2..2..2.", ".22.22..", "........", "...3....", "..323...", "..333...", "...1....",
                              "..222...", "..222...", "..222...", "..222...", "..222...", ".22222..", "........", "........"],
    # (owner 2026-12-03) +2 over a bow
    "bow mastery": [".3..333.", "333...3.", ".3..333.", "....3...", "....333.", "..22....", ".2..1...", "2...1...",
                    "2...1...", "2...1...", "2...1...", ".2..1...", "..22....", "........", "........", "........"],
    # (owner 2026-12-03, his pick) a split shield
    "shield breaker": ["........", ".222.22.", ".222.22.", ".233.32.", ".232.22.", ".222..2.", ".22.2.2.", ".22.222.",
                       ".22.222.", "..2.22..", "...2.2..", "........", "........", "........", "........", "........"],
    # (2026-12-03) a flame with a cross
    "holy fire": ["...2....", "..222...", "..232...", ".22322..", ".23332..", "2223222.", "2223222.", ".22222..",
                  "..222...", "........", "...1....", "..111...", "...1....", "...1....", "........", "........"],
    # (2026-12-03) +1 over a wand
    # (owner 2026-12-03, his pick) Gohma: the eye between its claws
    "stone of ghoma": ["2......2", "2.1111.2", ".123321.", "21311312", "21333312", ".122221.", "2.1111.2", "2......2",
                       "........", "........", "........", "........", "........", "........", "........", "........"],
    # (owner 2026-12-03, his pick) a sword whose tip bursts
    "sword beams": ["3..3..3.", ".3.3.3..", "..333...", "3333333.", "..333...", ".3.2.3..", "3..2..3.", "...2....",
                    "...2....", "..121...", ".11111..", "...1....", "..111...", "........", "........", "........"],
    # (owner 2026-12-03, his pick) a skull over a ring
    "skull ring": ["..3333..", ".333333.", ".3.33.3.", ".3.33.3.", ".333333.", "..3..3..", "..2222..", ".2....2.",
                   "2......2", "2......2", "2......2", ".2....2.", "..2222..", "........", "........", "........"],
    # (owner 2026-12-03, his pick) a dowsing fork over a mound
    "divining rod": ["1.....1.", "2.....2.", "2.....2.", ".2...2..", "..2.2...", "...2....", "...2....", "...2....",
                     "...2....", "........", "...1....", "..111...", ".11111..", "........", "........", "........"],
    # (owner 2026-12-03, his pick) the wand's round top in a burst
    "boomstick": ["3..3..3.", ".3.3.3..", "3.111.3.", ".12221..", ".12111..", "3.111.3.", ".3.2.3..", "...2....",
                  "...2....", "...2....", "...2....", "...2....", "...2....", "........", "........", "........"],
    # (owner 2026-12-03, his drawing) +1 over a boomerang
    # (owner 2026-12-05) an hourglass, an ember glowing in its sand
    "ember hourglass": ["........", "22222222", ".233332.", ".233332.", "..2332..", "...32...", "...22...", "...22...",
                        "..2..2..", ".2....2.", ".2.11.2.", ".211312.", ".213112.", "22222222", "........", "........"],
    # (owner 2026-12-05) a heart-red stone
    # (owner 2026-12-06) the boss stones: a stone, its boss's sign on it (a horn, a bomb, an urchin, two necks, the
    # claws, an eye, the triangle)
    "stone of aquamentus": ["........", "..2222..", ".211112.", "21111132", "21111332", "21113312", "21133112", "21331112", "23311112", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of dodongo": ["........", "..2222..", ".211112.", "21111312", "21113112", "21133112", "21333312", "21333312", "21133112", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of digdogger": ["........", "..2222..", ".211112.", "23133132", "21333312", "23333332", "23333332", "21333312", "23133132", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of gleeok": ["........", "..2222..", ".211112.", "23111132", "21311312", "21133112", "21133112", "21333312", "23333332", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of manhandla": ["........", "..2222..", ".211112.", "23311332", "23133132", "21333312", "21333312", "23133132", "23311332", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of patra": ["........", "..2222..", ".211112.", "21133112", "21333312", "23311332", "23311332", "21333312", "21133112", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "stone of ganon": ["........", "..2222..", ".211112.", "21133112", "21133112", "21333312", "21333312", "23333332", "23333332", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    # (owner 2026-12-08) a charm on its cord, crossed
    "anti-magic charm": ["...22...", "..2..2..", "..2222..", ".231132.", "21311312", "21133112", "21133112", "21311312", ".231132.", "..2222..", "........", "........", "........", "........", "........", "........"],
    # (owner 2026-12-08) a flame over a bracelet
    # (owner 2026-12-09) an alarm clock, its hands at midnight; a heart in a ring
    "doomsday clock": ["3......3", ".3.33.3.", "..3113..", ".311113.", "31112113", "31112113", "31112113", "31122113",
                       "31111113", ".311113.", "..3333..", ".3....3.", "........", "........", "........", "........"],
    # (owner 2026-12-09) a corked vial of powder under sparkles; a vial with a shield's crest
    "power potion powder": ["3.....3.", ".3...3..", "...33...", "...11...", "..1221..", ".122221.", ".122221.",
                            ".122221.", "..1111..", "........", "........", "........", "........", "........",
                            "........", "........"],
    "defense potion powder": ["...33...", "...11...", "..1221..", ".123321.", ".123321.", ".122221.", "..1221..",
                              "...11...", "........", "........", "........", "........", "........", "........",
                              "........", "........"],
    # (owner 2026-12-12) an ice crystal on a wand's tip
    "frozen wand tip": ["...3....", ".3.3.3..", "..323...", "3332333.", "..323...", ".3.3.3..", "...3....", "...2....",
                        "..222...", "..121...", "..121...", "..121...", "..121...", "..121...", "..111...", "........"],
    "heart retainer": ["..3333..", ".3....3.", "3.2..2.3", "32222223", "32222223", "3.2222.3", "3..22..3", ".3....3.",
                       "..3333..", "........", "........", "........", "........", "........", "........", "........"],
    "fire bracelet": ["....2...", "...22...", "..2232..", "..2332..", ".233332.", ".233332.", "..2332..", "...22...",
                      "........", "..1111..", ".1....1.", "1..33..1", "1......1", ".1....1.", "..1111..", "........"],
    # (owner 2026-12-08) a wizard's hat
    "stone of the dueling wizard": ["........", "..2222..", ".211112.", "21113112", "21133112", "21333112", "21333312", "23333332", "21311312", ".211112.", "..2222..", "........", "........", "........", "........", "........"],
    "regeneration stone": ["........", "...22...", "..2222..", ".223322.", ".2331122", "23111112", "21111112",
                           "21111112", "21111112", "21111112", ".211112.", "..2112..", "...22...", "........",
                           "........", "........"],
    # (owner 2026-12-05) a heart over a boomerang
    "vampiric boomerang": [".1...1..", "111.111.", "1111111.", ".11111..", "..111...", "...1....", "........",
                           ".....22.", "....22..", "...22...", "...22...", "...22...", "...22...", "....22..",
                           ".....22.", "........"],
    # (owner 2026-12-04) a scroll map, its path to an X
    "mystical map": ["........", ".222222.", "21333312", ".233332.", ".231332.", ".233132.", ".231332.", ".213332.",
                     ".233312.", ".231312.", ".233132.", ".231312.", ".233332.", "21333312", ".222222.", "........"],
    # (owner 2026-12-04) a cut gem, speed streaks under it
    "gem of haste": ["........", "........", "..1111..", ".133221.", "13322221", "11111111", ".122221.", "..1221..",
                     "...11...", "........", "333.33..", "........", ".33.333.", "........", "33..33..", "........"],
    # (owner 2026-12-04) a ring with a rupee on top
    "ring of bargaining": ["...1....", "..131...", ".13311..", ".13111..", ".13111..", ".11111..", "..111...",
                           "...1....", "..222...", ".2...2..", "2.....2.", "2.....2.", "2.....2.", ".2...2..",
                           "..222...", "........"],
    # (owner 2026-12-06) a drawstring pouch, a potion's cross on it
    "pouch of extra potions": ["........", "..3..3..", "...33...", "..1221..", "...11...", "..1221..", ".122221.",
                               "12222221", "12233221", "12333321", "12333321", "12233221", "12222221", ".122221.",
                               "..1111..", "........"],
    # (owner 2026-12-06) a ghost over a rupee
    "ghost farmer charm": ["..111...", ".13331..", "1331331.", "1333331.", "1333331.", "1313131.", "........",
                           "...1....", "..121...", ".12321..", ".12321..", ".12221..", ".12221..", "..121...",
                           "...1....", "........"],
    # (owner 2026-12-06) an amulet on its chain, a bomb in it
    "amulet of blast protection": ["1......1", ".1....1.", "..1..1..", "...11...", "..3333..", ".322223.",
                                   "32211223", "32111123", "32111123", "32111123", "32211223", ".322223.",
                                   "..3333..", "........", "........", "........"],
    # (owner 2026-12-06) a bomb bag, a plus on it
    "bomb bag of replenishment": ["........", "...33...", "..3..3..", "...11...", "..1221..", ".122221.",
                                  "12222221", "12233221", "12333321", "12333321", "12233221", "12222221",
                                  ".122221.", "..1111..", "........", "........"],
    # (owner 2026-12-06) a burst over a bomb
    "explosive charm": ["3..3..3.", ".3.3.3..", "..333...", "333.333.", "..333...", ".3.3.3..", "3..1..3.",
                        "...1....", "..1111..", ".111111.", "11113111", "11131111", "11111111", ".111111.",
                        "..1111..", "........"],
    # (owner 2026-12-06) a shield-shaped emblem, a bomb in it
    "bomb emblem": ["33333333", "3......3", "3...2..3", "3..2...3", "3.1111.3", "31111113", "31131113",
                    "31311113", "31111113", "31111113", "3.1111.3", ".3....3.", "..3..3..", "...33...",
                    "........", "........"],
    "boomerang mastery": ['.2...2..', '222..2..', '.2...2..', '........', '.....22.', '....22..', '...22...', '...22...', '...22...', '...22...', '....22..', '.....22.', '........', '........', '........', '........'],
}
# name: (tier 1-3, base price, sprite palette, what Link needs before it is offered)
CATALOG = {
    "key hoarder": (1, 50, 2, None),
    "sword mastery": (2, 125, 1, "sword"),
    "bombsmith": (3, 200, 2, "bombs"),
    "statue jammer": (1, 40, 2, None),              # (Legend of Link's)
    "boomerang mastery": (2, 110, 1, "boomerang"),  # (Legend of Link's: either boomerang)
    "x-ray glasses": (3, 200, 1, None),             # (Legend of Link's)
    "skull ring": (1, 50, 1, None),                 # (Legend of Link's)
    "divining rod": (2, 100, 2, "wand"),            # (Legend of Link's; never with Boomstick)
    "boomstick": (3, 200, 1, "wand"),               # (Legend of Link's; never with the Divining Rod)
    "unlimited blue candle": (1, 60, 1, "candle"),  # (Legend of Link's)
    "bow mastery": (2, 120, 2, "bow"),              # (Legend of Link's)
    "shield breaker": (3, 180, 1, "sword"),         # (Legend of Link's)
    "holy fire": (1, 60, 2, "candle"),              # (Legend of Link's, owner's take: the undead)
    "stone of ghoma": (2, 110, 2, "bombs"),
    "sword beams": (3, 220, 1, "sword"),            # (Legend of Link's)
    "mystical map": (1, 75, 2, None),               # (owner 2026-12-04; Legend of Link's map master)
    "gem of haste": (2, 100, 1, None),              # (owner 2026-12-04; ZORA's rupee speed)
    "ring of bargaining": (3, 175, 2, None),        # (owner 2026-12-04)
    "ember hourglass": (1, 50, 2, None),            # (owner 2026-12-05; Legend of Link's slow fireballs)
    "vampiric boomerang": (2, 75, 2, "boomerang"),  # (owner 2026-12-05; Legend of Link's healerang: either boomerang)
    "regeneration stone": (3, 175, 2, None),        # (owner 2026-12-05)
    # (owner 2026-12-06) the boss stones (BOSS_STONES): each softens its boss (gambit.relics' STONE_HOOKS)
    "stone of aquamentus": (1, 50, 2, None),
    "stone of dodongo": (1, 50, 2, None),
    "stone of digdogger": (1, 65, 2, None),
    "stone of gleeok": (2, 125, 2, None),           # (the owner's price; its tier: ours)
    "stone of manhandla": (1, 50, 2, "candle"),     # (the owner's price; its tier: ours; flames need a candle)
    "stone of patra": (3, 170, 2, None),
    "stone of ganon": (1, 25, 2, None),
    # (owner 2026-12-06) six more (BOMB_RELICS below)
    "pouch of extra potions": (2, 125, 1, None),
    "ghost farmer charm": (2, 100, 1, None),
    "amulet of blast protection": (2, 150, 2, None),
    "bomb bag of replenishment": (3, 200, 1, "bombup"),    # (a bomb upgrade first: more than 8 bombs)
    "explosive charm": (3, 175, 2, None),
    "bomb emblem": (3, 200, 2, "bombs"),
    "stone of the dueling wizard": (2, 75, 2, "wand"),     # (owner 2026-12-08)
    "anti-magic charm": (2, 125, 2, None),                 # (owner 2026-12-08; never with MUTEX's)
    "fire bracelet": (2, 150, 2, "bracelet"),              # (owner 2026-12-08; a frost boss's seeds only, MUTEX)
    "doomsday clock": (3, 175, 2, None),                    # (owner 2026-12-09)
    "heart retainer": (3, 200, 2, None),                    # (owner 2026-12-09)
    "power potion powder": (2, 65, 2, None),                # (owner 2026-12-09; never with the other, MUTEX)
    "defense potion powder": (2, 65, 1, None),              # (owner 2026-12-09)
    "frozen wand tip": (2, 120, 1, "wand"),                 # (owner 2026-12-12; never with MUTEX's)
}
# (owner 2026-12-03) the relics' names (the keys above stay the working names the code uses)
NAMES = {
    "key hoarder": "Key Duplicator",
    "statue jammer": "Anti-Statue Charm",
    "unlimited blue candle": "Blue Candle Charger",
    "sword mastery": "Sword Emblem",
    "boomerang mastery": "Boomerang Emblem",
    "bow mastery": "Bow Emblem",
    "bombsmith": "Stone of Bombsmithing",
    "x-ray glasses": "Glasses of True Sight",
    "shield breaker": "Stone of the Broken Shield",
    "holy fire": "Symbol of Holy Fire",
    "stone of ghoma": "Stone of Ghoma",
    "stone of the dueling wizard": "Stone of the Dueling Wizard",
    "anti-magic charm": "Anti-Magic Charm",
    "fire bracelet": "Fire Bracelet",
    "sword beams": "Beam Emblem",
    "skull ring": "Skull Ring",
    "divining rod": "Divining Rod",
    "boomstick": "Boomstick",
    "doomsday clock": "Doomsday Clock",
    "heart retainer": "Heart Retainer",
    "power potion powder": "Power Potion Powder",
    "defense potion powder": "Defense Potion Powder",
    "frozen wand tip": "Frozen Wand Tip",
}
NAMES.update({"mystical map": "Mystical Map", "gem of haste": "Gem of Haste", "ring of bargaining": "Ring of Bargaining",
              "ember hourglass": "Ember Hourglass", "vampiric boomerang": "Vampiric Boomerang",
              "regeneration stone": "Regeneration Stone"})
NAMES.update({"pouch of extra potions": "Pouch of Extra Potions", "ghost farmer charm": "Ghost Farmer Charm",
              "amulet of blast protection": "Amulet of Blast Protection",
              "bomb bag of replenishment": "Bomb Bag of Replenishment", "explosive charm": "Explosive Charm",
              "bomb emblem": "Bomb Emblem"})
NAMES.update({f"stone of {b}": f"Stone of {b.title()}" for b in ("aquamentus", "dodongo", "digdogger", "gleeok",
                                                                   "manhandla", "patra", "ganon")})
# what each does (owner 2026-12-03; the effects come in their own steps)
EFFECTS = {
    "key hoarder": "each small key Link picks up counts as two",
    "sword mastery": "sword hits deal +1 damage",
    "bombsmith": "a bomb blast opens a locked door",
    "statue jammer": "the statues never fire",
    "boomerang mastery": "boomerang hits deal +1 damage (they hurt as well as stun)",
    "x-ray glasses": "in levels and shrines, an unblown bomb wall shows grey and a walk-through wall orange",
    "unlimited blue candle": "the blue candle burns as often as Link likes, not once a screen",
    "bow mastery": "arrows deal +2: wood 4, silver 6 (were 2 and 4)",
    "shield breaker": "Darknuts can't parry: they're hit from the front",
    "holy fire": "flames deal double damage to the undead (Ghini, Stalfos, Gibdos, Pols Voice, Peahats), and they don't resist them",
    "stone of ghoma": "bombs hurt Gohma, its eye open or shut",
    "stone of the dueling wizard": "the wand and its beam hurt Wizzrobes",
    "anti-magic charm": "beams hurt Link a quarter as much (Lynels' swords, Wizzrobes' spells); Link shoots no sword or wand beams",
    "sword beams": "the sword shoots its beam at any health",
    "mystical map": "every level's map, the shrines' too",
    "gem of haste": "Link walks faster the more rupees he carries",
    "ember hourglass": "fireballs fly at half speed (statues, bosses, Ganon; not a Bombamentus' bombs)",
    "vampiric boomerang": "each enemy a boomerang kills heals Link a quarter heart",
    "regeneration stone": "every new screen or room heals Link a quarter heart",
    "stone of aquamentus": "Aquamentus fires one shot, not three",
    "stone of dodongo": "every Dodongo drops a bomb pack",
    "stone of digdogger": "the little Digdoggers move at half speed",
    "stone of gleeok": "a Gleeok's head flies off no more once it's cut",
    "stone of manhandla": "flames hurt Manhandla, double",
    "stone of patra": "Patra's eyes only circle it: never swinging wide or out",
    "stone of ganon": "Ganon stays in sight as he moves",
    "pouch of extra potions": "Link carries up to 4 potions: an orange one at 3, a white one at 4",
    "ghost farmer charm": "every Ghini drops a blue rupee",
    "amulet of blast protection": "bomb blasts hurt Link half as much (his own red bombs and the enemies' bombs)",
    "bomb bag of replenishment": "a bomb every 10 kills (each time the drop cycle comes round to its start)",
    "explosive charm": "a shot that hits Link sets off a bomb blast around him (4 to the enemies in it; never him)",
    "bomb emblem": "Link's bombs are red and deal 8, but their blast hurts Link too: 8 hearts",
    "ring of bargaining": "each regular shop purchase after it takes 10% off every later one (to 10 rupees at least); the wood shop gets it too",
    "skull ring": "bubbles can't touch Link",
    "divining rod": "the wand only stabs (1 less damage), in Link's colors; every level's compass",
    "boomstick": "the wand's shot ends in a bomb's blast (walls, monsters)",
    "doomsday clock": "a clock Link picks up kills every monster in the room instead of stopping them (not bosses, Bubbles or traps)",
    "heart retainer": "Link starts again with every heart full after a continue",
    "power potion powder": "a potion Link drinks gives every weapon +2 damage until he leaves the room",
    "defense potion powder": "a potion Link drinks doubles his defense (half the damage) until he leaves the room",
    "frozen wand tip": "the wand's shot deals 1 damage and freezes what it can hurt (not bosses); the purple bosses take double from its shot and the wand's stab, a stunned purple Dodongo dies to its shot; in levels the water, lava or blood it flies over freezes into ice Link can walk on until he leaves the room",
    "fire bracelet": "Link's own flames never burn him; the sword hurts the frost bosses and swinging at them doesn't freeze him; sword and wand beams end in a flame",
}


def picture(rows) -> bytes:
    assert len(rows) == 16 and all(len(r) == 8 for r in rows)

    def tile(rs):
        v = [[0 if c == "." else int(c) for c in r] for r in rs]
        lo = bytes(sum((p & 1) << (7 - x) for x, p in enumerate(r)) for r in v)
        hi = bytes(sum(((p >> 1) & 1) << (7 - x) for x, p in enumerate(r)) for r in v)
        return lo + hi
    return tile(rows[:8]) + tile(rows[8:])


def pick(rng, exclude=()) -> list:
    """The seed's relics: index i = 5 * (tier - 1) + its place in the tier's line; None where the tier runs out.
    exclude: names left out (Gambitomize off: the Ring of Bargaining, whose shops aren't there)."""
    out = [None] * NREL
    clash = lambda n: any(n in MUTEX.get(o, ()) or o in MUTEX.get(n, ()) for o in out if o)
    for t in range(1, TIERS + 1):
        names = sorted(n for n, c in CATALOG.items() if c[0] == t and n not in exclude)
        rng.shuffle(names)
        k = 0
        for n in names:                 # (a clash with one picked already: the next one)
            if k == PER_TIER:
                break
            if not clash(n):
                out[PER_TIER * (t - 1) + k] = n
                k += 1
    return out


def price(rng, name) -> int:
    base = CATALOG[name][1]
    return max(1, min(255, round(base * rng.uniform(0.8, 1.2))))


# the RELICS box (nametable rows 14-17, left of the B box, the same frame; no label: "RELICS" would run into
# INVENTORY above it and change color halfway): the pictures inside
BOX = [(1, [0x69, 0x6A, 0x6A, 0x6A, 0x6B]),
       (1, [0x6C] + [FIRST_TILE + 2 * k for k in range(3)] + [0x6C]),
       (1, [0x6C] + [FIRST_TILE + 1 + 2 * k for k in range(3)] + [0x6C]),
       (1, [0x6E, 0x6A, 0x6A, 0x6A, 0x6D])]


# (the book old man's relic: Link may hold 4) four pictures
BOX4 = [(1, [0x69, 0x6A, 0x6A, 0x6A, 0x6A, 0x6B]),
        (1, [0x6C] + [FIRST_TILE + 2 * k for k in range(4)] + [0x6C]),
        (1, [0x6C] + [FIRST_TILE + 1 + 2 * k for k in range(4)] + [0x6C]),
        (1, [0x6E, 0x6A, 0x6A, 0x6A, 0x6A, 0x6D])]


BOX_ATTR = (0x2BD8, 0x05)                # (owner 2026-12-05) the box's top-left quarter: the submenu never writes
                                        # this attribute byte (the game's own left it blank), so after a vertical
                                        # scroll it kept the room's $AA (the map's colours): the B box's value


def box_record(r, box=None) -> bytes:
    col, tiles = (box or BOX)[r]
    at = 0x2800 + 32 * (BOX_ROW0 + r) + col
    extra = bytes([BOX_ATTR[0] >> 8, BOX_ATTR[0] & 0xFF, 1, BOX_ATTR[1]]) if r == 0 else b""
    return bytes([at >> 8, at & 0xFF, len(tiles)] + tiles) + extra


# ---- bank 8 --------------------------------------------------------------------------------------------------------
def routines(org: int, seed_relics, prices=None, shops=(), book_level=8, red2: bool = True, bombs: int = 4,
             prize=None, book_list=()) -> Asm:
    from . import bombup as BU
    a = Asm(org)
    a.label("dispatch").abs(0xBD, "fhi").b(0x48).abs(0xBD, "flo").b(0x48, 0x60)
    fns = {FN_RDECK: "rdeck", FN_RSHR: "rshr", FN_TOV: "tov", FN_PIC1: "pic1", FN_SHOP: "shop", FN_TAKE: "take", FN_RSHOP: "rshop", FN_BOMB: "bomb", FN_JAM: "jam", FN_XRAY: "xray", FN_XRAY2: "xray2", FN_XRAY4: "xray4", FN_FIRE: "fire", FN_BOOM: "boom", **{RELIC + k: "draw" for k in range(SLOTS)}, BU.CODE: "bdraw", FN_HEAL: "heal"}
    if wdbl_on(seed_relics):
        fns[FN_WDBL] = "wdbl"
    fns[FN_RGONE] = "rgone"
    names = [fns.get(i, "none") for i in range(FN_COUNT)]
    a.label("flo").out += [("lo", f + "_1") for f in names]
    a.label("fhi").out += [("hi", f + "_1") for f in names]
    a.label("none").b(0x60)
    # HEAL (owner 2026-12-05): a quarter heart ($40 of the partial heart; a full one more when it overflows, at most
    # Link's containers; Y kept)
    a.label("heal").abs(0xAD, 0x0670).b(0x18, 0x69, 0x40).br(0x90, "hl_s").b(0x48).abs(0xAD, 0x066F).b(0x29, 0x0F)
    a.abs(0x8D, VAL).abs(0xAD, 0x066F).b(0x4A, 0x4A, 0x4A, 0x4A).abs(0xCD, VAL).br(0xF0, "hl_f")
    a.abs(0xEE, 0x066F).b(0x68).abs(0x4C, "hl_s")
    a.label("hl_f").b(0x68, 0xA9, 0xFF)
    a.label("hl_s").abs(0x8D, 0x0670).b(0x60)
    # draw: picture slot k = argument - RELIC; tile $57 + 2k, palette PAL[k]
    # (its picture not in place yet: one picture's record into the tile buffer, when it is free; the screen is on)
    # (the last record a draw put there, PEND, once the buffer has gone out ($0302 $FF again): if what went out
    # wasn't it (another record written over it that frame), its slot is unknown again)
    a.label("draw").abs(0xAC, PEND).br(0x30, "d_ck").b(0xC0, SLOTS).br(0xB0, "d_ok").abs(0xAD, BUF).b(0xC9, 0xFF).br(0xD0, "d_ck")
    a.abs(0xAD, BUF + 2).b(0xC9, 0x20).br(0xD0, "d_bad").b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x69, PIC_PPU & 0xFF)
    a.abs(0xCD, BUF + 1).br(0xF0, "d_ok")
    a.label("d_bad").b(0xA9, 0xFD).abs(0x99, LOADED)
    a.label("d_ok").b(0xA9, 0xFF).abs(0x8D, PEND)
    a.label("d_ck").b(0xBA).abs(0xBD, 0x0104).b(0x38, 0xE9, RELIC, 0xA8).abs(0x20, "want")
    a.b(0xC9, 0xFE).br(0xF0, "d_go").abs(0xD9, LOADED).br(0xF0, "d_go").abs(0xAD, PEND).br(0x10, "d_go")
    a.b(0xA2, 0x00).abs(0x20, "pic1x")
    a.label("d_go").b(0xBA).abs(0xBD, 0x0104).b(0x38, 0xE9, RELIC, 0xAA)
    a.abs(0xAD, TILE_ENTRY).b(0x48)
    a.b(0x8A, 0x0A, 0x69, FIRST_TILE + 1).abs(0x8D, TILE_ENTRY)
    a.abs(0xBD, PAL).b(0xA0, TILE_SLOT).abs(0x20, DRAW_TAIL)
    a.b(0x68).abs(0x8D, TILE_ENTRY).b(0x60)
    # state: A = relic Y's 2 bits (X lost)
    a.label("state").abs(0xBE, "sat").abs(0xBD, 0x0600).abs(0xBE, "ssh").br(0xF0, "s_done")
    a.label("s_sh").b(0x4A, 0xCA).br(0xD0, "s_sh")
    a.label("s_done").b(0x29, 0x03, 0x60)
    a.label("sat").b(*[at & 0xFF for at, _ in PLACES])
    a.label("ssh").b(*[sh for _, sh in PLACES])
    # want: Y = slot k -> A = the relic it should hold, $FF none, $FE as it is (Y kept, X lost)
    a.label("want").b(0xA5, SUBMENU).br(0xF0, "w_off").b(0xC9, CLOSING_STEP).br(0xB0, "w_off")
    a.abs(0x8C, TMPK).b(0xA9, 0x00).abs(0x8D, CNT).b(0xA0, 0x00)
    a.label("w_l").abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "w_n")
    a.abs(0xAD, CNT).abs(0xCD, TMPK).br(0xF0, "w_f").abs(0xEE, CNT)
    a.label("w_n").b(0xC8, 0xC0, NREL).br(0xD0, "w_l")
    a.b(0xA9, BLANK).abs(0xAC, TMPK).b(0x60)
    a.label("w_f").b(0x98).abs(0xAC, TMPK).b(0x60)
    a.label("w_off").abs(0xB9, OFFER).b(0x60)
    a.label("w_keep").b(0xA9, 0xFE, 0x60)
    # setptr: A = relic, Y = slot: $00/$01 = its picture, PAL[Y] = its palette
    a.label("setptr").b(0xAA).abs(0xBD, "palt").abs(0x99, PAL)
    a.b(0x8A, 0x4A, 0x4A, 0x4A, 0x18, 0x69).out.append(("hi", "pics"))
    a.b(0x85, 0x01, 0x8A, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69).out.append(("lo", "pics"))
    a.b(0x85, 0x00).br(0x90, "sp_r").b(0xE6, 0x01)
    a.label("sp_r").b(0x60)
    # next: Y = slot to look at (counting down) -> C clear and A = the relic to load into slot Y (LOADED set),
    # or C set: none left (Y < 0)
    a.label("next").abs(0x20, "want").b(0xC9, 0xFE).br(0xF0, "n_n").abs(0xD9, LOADED).br(0xF0, "n_n")
    a.abs(0x99, LOADED).b(0xC9, 0xFF).br(0xF0, "n_n").b(0x18, 0x60)
    a.label("n_n").b(0x88).br(0x10, "next").b(0x38, 0x60)
    # tov: the screen is off: every slot as wanted, to the PPU ($00/$01 and Y kept). Bank 3's call: all unknown, no offers.
    # (first the WRAM pokes: bank 1's copy into WRAM comes again with a level's load)
    # (owner 2026-12-07) the reset's call ($E473 in $E45E: its return $E475 at $0107+S; $E45E's from the reset's
    # $E440, $E451 at $0109+S - a level's load calls $E45E too, from $E9FD): the stack page's bottom
    # ($0110-$01BF, gambit.ram: the build's flags) cleared - at power on it holds anything (a stun left, a Bomber's flag)
    a.label("tov").b(0xBA).abs(0xBD, 0x0108).b(0xC9, RESET_RET >> 8).br(0xD0, "t_s").abs(0xBD, 0x0107)
    a.b(0xC9, RESET_RET & 0xFF).br(0xD0, "t_s").abs(0xBD, 0x010A).b(0xC9, RESET_RET2 >> 8).br(0xD0, "t_s")
    a.abs(0xBD, 0x0109).b(0xC9, RESET_RET2 & 0xFF).br(0xD0, "t_s").b(0xA9, 0x00, 0xA0, 0xB0)
    a.label("t_z").abs(0x99, 0x010F).b(0x88).br(0xD0, "t_z").br(0xF0, "t_un")   # (then as bank 3's: all unknown)
    a.label("t_s").abs(0x20, "sword").b(0xBA).abs(0xBD, 0x0103).b(0xC9, 0x03).br(0xD0, "t_go")
    a.label("t_un").b(0xA2, SLOTS - 1)
    a.label("t_u").b(0xA9, 0xFD).abs(0x9D, LOADED).b(0xA9, 0xFF).abs(0x9D, OFFER).b(0xCA).br(0x10, "t_u")
    a.abs(0x8D, CURSH).abs(0x8D, PEND).b(0x60)
    a.label("t_go").abs(0x8C, SAVY).b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48, 0xA0, SLOTS - 1)
    a.label("t_l").abs(0x20, "next").br(0xB0, "t_end")
    a.abs(0x20, "setptr")
    a.b(0xA5, 0xFF, 0x29, 0x7A).abs(0x8D, 0x2000).abs(0xAD, 0x2002)
    a.b(0xA9, PIC_PPU >> 8).abs(0x8D, 0x2006).b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, PIC_PPU & 0xFF)
    a.abs(0x8D, 0x2006).abs(0x8C, TMPK).b(0xA0, 0x00)
    a.label("t_c").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8, 0xC0, 0x20).br(0xD0, "t_c")
    a.abs(0xAC, TMPK).b(0x88).br(0x10, "t_l")
    a.label("t_end")
    if "pouch of extra potions" in seed_relics:     # (owner 2026-12-06) the potion's picture at 3 or 4
        a.b(0xA2, FN_PART).abs(0x20, TO9)
    a.abs(0x20, "xrload").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00).abs(0xAC, SAVY).b(0x60)
    # pic1: argument = where in the tile buffer (0: after what it holds): one slot not as wanted, as a record there
    a.label("pic1").b(0xBA).abs(0xBD, 0x0104).b(0xAA)
    a.label("pic1x").b(0xE0, 0x00).br(0xD0, "p_box").b(0xA5, 0x14).br(0xD0, "p_no")   # ($14: another record this frame)
    a.abs(0xAE, BUF - 1).b(0xE0, BUF_ROOM).br(0x90, "p_go")
    a.label("p_no").b(0x60)             # (0: after what the buffer holds ($0301: its length), if there is room)
    # (the submenu's row: the blank row just put in the buffer is a RELICS box row: the box's part of it after)
    a.label("p_box").abs(0xAD, BUF).b(0x29, 0x03, 0x0A, 0x0A, 0x0A).abs(0x8D, TMPS)
    a.abs(0xAD, BUF + 1).b(0x4A, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x0D, TMPS).b(0x38, 0xE9, BOX_ROW0, 0xC9, len(BOX))
    a.br(0xB0, "p_go").b(0xA8).abs(0xAD, STATE[4]).b(0x29, BOOK_DONE).br(0xF0, "p_b3").b(0xC8, 0xC8, 0xC8, 0xC8)
    a.label("p_b3").abs(0xB9, "boxoff1").abs(0x8D, TMPS).abs(0xB9, "boxoff").b(0xA8)
    a.label("b_c").abs(0xB9, "boxrec").abs(0x9D, BUF).b(0xE8, 0xC8).abs(0xCC, TMPS).br(0xD0, "b_c")
    a.b(0xA9, 0xFF).abs(0x9D, BUF)
    a.label("p_go").abs(0x8E, TMPO).b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48, 0xA0, SLOTS - 1)
    a.abs(0x20, "next").br(0xB0, "p_none")
    a.abs(0x20, "setptr").abs(0xAE, TMPO).br(0xD0, "p_rec").abs(0x8C, PEND)   # (a draw's: checked when it has gone)
    a.label("p_rec")
    a.b(0xA9, PIC_PPU >> 8).abs(0x9D, BUF).b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, PIC_PPU & 0xFF)
    a.abs(0x9D, BUF + 1).b(0xA9, 0x20).abs(0x9D, BUF + 2).b(0xA0, 0x00)
    a.label("p_c").b(0xB1, 0x00).abs(0x9D, BUF + 3).b(0xE8, 0xC8, 0xC0, 0x20).br(0xD0, "p_c")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 3).b(0x8A, 0x18, 0x69, 0x03).abs(0x8D, BUF - 1)
    a.br(0xD0, "p_end")
    a.label("p_none").abs(0xAE, TMPO).b(0xA9, 0xFF).abs(0x9D, BUF)
    a.label("p_end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x60)
    RELIC_Q_ON[0] = len(shops) > BOOK_I     # (the quote selector is there with the book old man)
    _shop_take(a, seed_relics, book_level, bombs, prize, book_list)
    # RCAP: C set when Link holds 3 relics, the book's not counted (Y kept, X lost)
    a.label("rcap").b(0x98, 0x48, 0xA9, 0x00).abs(0x8D, CNT).b(0xA0, NREL - 1)
    a.label("rc_l").abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "rc_n").abs(0xEE, CNT)
    a.label("rc_n").b(0x88).br(0x10, "rc_l").abs(0xAD, STATE[4]).b(0x29, BOOK_DONE).br(0xF0, "rc_b").abs(0xCE, CNT)
    a.label("rc_b").b(0x68, 0xA8).abs(0xAD, CNT).b(0xC9, 0x03, 0x60)
    # RGET: A = tier (0-2), Y = picture slot, F1: 0 only look, else take it out of the line -> A = the first of the
    # tier's line (in it, Link may have it) and OFFER[slot] it, or $FF (Link holds 3; none) (X lost, Y kept)
    a.label("rget").abs(0x8C, F2).abs(0x8D, TT).abs(0x20, "rcap").br(0xB0, "rg_none")
    a.abs(0xAE, TT).abs(0xBD, "tfirst").b(0xA8, 0xA9, PER_TIER).abs(0x8D, TMPK)
    a.label("rg_l").abs(0x20, "state").br(0xD0, "rg_n").abs(0x20, "preq").br(0x90, "rg_n")
    a.b(0x98).abs(0xAE, F2).abs(0x9D, OFFER).abs(0xAD, F1).br(0xF0, "rg_r").b(0xA9, GONE).abs(0x20, "setst")
    a.label("rg_r").b(0x98).abs(0xAC, F2).b(0x60)
    a.label("rg_n").b(0xC8).abs(0xCE, TMPK).br(0xD0, "rg_l")
    a.label("rg_none").b(0xA9, 0xFF).abs(0xAC, F2).b(0x60)
    # RDECK (gate; argument: the tier, + $80 to take it out of the line): the relic for the floor slot, or $FF
    a.label("rdeck").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0105).b(0x29, 0x80).abs(0x8D, F1).abs(0xBD, 0x0105)
    a.b(0x29, 0x03, 0xA0, FLOOR_SLOT).abs(0x20, "rget").b(0xBA).abs(0x9D, 0x0105).b(0x68, 0xA8, 0x60)
    # RGONE (gate; owner 2026-12-13: a person gone, his take done - gambit.oldman's TUNIC): the relic an old man
    # showed (OFFER's RELIC_SLOT) out of the line if Link didn't take it (still in it), the slot cleared (Y kept)
    a.label("rgone").b(0x98, 0x48).abs(0xAC, OFFER + RELIC_SLOT).b(0xC0, NREL).br(0xB0, "rx_c")    # ($FF: none shown)
    a.abs(0x20, "state").br(0xD0, "rx_c").b(0xA9, GONE).abs(0x20, "setst")
    a.label("rx_c").b(0xA9, 0xFF).abs(0x8D, OFFER + RELIC_SLOT).b(0x68, 0xA8, 0x60)
    # RSHR (gate, a shrine's prize room loading): the relic it keeps (its memory's low nibble: 1 + its place in tier
    # 3, always a tier 3 relic - owner 2026-12-13, 18 relics: 1 + the relic overran the nibble) as its prize:
    # RELIC + RELIC_SLOT back, else 0
    a.label("rshr").b(0x98, 0x48, 0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48).abs(0xAD, 0x6BAF).b(0x85, 0x00)
    a.abs(0xAD, 0x6BB0).b(0x85, 0x01).abs(0xAC, 0x6BAE).b(0xB1, 0x00, 0x29, 0x0F).br(0xF0, "rs_0")
    a.b(0x18, 0x69, 2 * PER_TIER - 1).abs(0x8D, OFFER + RELIC_SLOT).b(0xA9, RELIC + RELIC_SLOT)
    a.label("rs_0").b(0xBA).abs(0x9D, 0x0107).b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x68, 0xA8, 0x60)
    # SWORD (each TurnOffVideo: after bank 1's WRAM copy, which a level's load makes again; a relic taken): the WRAM
    # tables the owned relics change: the swords' damage, +1 ($10) each with Sword Mastery
    a.label("sword")
    a.abs(0x8C, SAVY)
    a.b(0xA0, 0x02).abs(0xAD, STATE[4]).b(0x29, BOOK_DONE).br(0xF0, "sw_bk").b(0x88)   # (the book: blue once traded)
    a.label("sw_bk").abs(0x8C, BOOK_PAL)
    # (owner 2026-12-08) the seed's poke relics: every one's "off" values first, then the owned ones' "on" - two that
    # share an address (RODPAL: the Divining Rod and the Anti-Magic Charm) can't undo each other
    mine = {n: p for n, p in WRAM_POKES.items() if n in seed_relics}
    for name, pokes in mine.items():
        for at, off, on in pokes:
            a.b(0xA9, off).abs(0x8D, at)
    for name, pokes in mine.items():
        a.b(0xA0, seed_relics.index(name)).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, f"wp_x_{name}")
        for at, off, on in pokes:
            a.b(0xA9, on).abs(0x8D, at)
        a.label(f"wp_x_{name}")
    for name, flag in FLAG_RELICS.items():                  # (not in the seed: the flag 0, the stack page uncleared)
        if name not in seed_relics:
            a.b(0xA9, 0x00).abs(0x8D, flag)
    used = {at for p in mine.values() for at, _o, _n in p}  # (owner 2026-12-08: never an address the seed's own set)
    for name, pokes in WRAM_POKES.items():                  # (owner 2026-12-07: not in the seed, its RAM flags off
        if name not in seed_relics:                         #  - the Divining Rod's RODPAL 0 had the wand in Link's
            for at, off, on in pokes:                       #  colors and made no shot)
                if at < 0x0800 and at not in used:
                    a.b(0xA9, off).abs(0x8D, at)
                    used.add(at)
    # (owner 2026-12-06) the boss stones: BSTONE's bits, PATRA_X
    a.b(0xA9, 0x00).abs(0x8D, BSTONE).b(0xA9, 0x01).abs(0x8D, PATRA_X)
    for name, bit in [*STONE_BIT.items(), *FLAG_BITS.items(), ("stone of patra", None)]:
        if name not in seed_relics:
            continue
        a.b(0xA0, seed_relics.index(name)).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, f"bs_{bit}")
        if bit is None:
            a.b(0xA9, 0x00).abs(0x8D, PATRA_X)
        else:
            a.abs(0xAD, BSTONE).b(0x09, bit).abs(0x8D, BSTONE)
        a.label(f"bs_{bit}")
    if "pouch of extra potions" in seed_relics:     # (owner 2026-12-06) the potion's look, bank 1's copy made again
        a.b(0xA2, FN_PFIX).abs(0x20, TO9)
    a.abs(0xAC, SAVY).b(0x60)
    # BOMB (a bomb's blast by a locked door, gambit.relics' bank 5 check): with Bombsmith, the door's type comes
    # back as a bomb hole's (the blast opens it; the door opens as a key opens it: its type is still locked)
    # JAM (a statue about to fire, bank 4's check): with Statue Jammer, the argument back 0: it doesn't
    sj = seed_relics.index("statue jammer") if "statue jammer" in seed_relics else None
    a.label("jam")
    from .enemies2 import D1F                               # (gambit.enemies2: the plum Digdogger's dark, no fire)
    a.abs(0xAD, D1F).b(0xC9, 0x02).br(0xD0, "jm_d").b(0xBA, 0xA9, 0x00).abs(0x9D, 0x0104).b(0x60)
    a.label("jm_d")
    if sj is not None:
        a.abs(0x8C, SAVY).b(0xA0, sj).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "jm_x")
        a.b(0xBA, 0xA9, 0x00).abs(0x9D, 0x0104)
        a.label("jm_x").abs(0xAC, SAVY)
    a.b(0x60)
    # XRAY (a room change, gambit.relics' bank 5 check: the tile buffer holds the level's last attribute record for
    # the new room; DT its doors' types): with X-ray Glasses, records after it coloring its special walls.
    # XRAY2 (a bomb hole blown, argument = its side): its side's colors back, in both nametables.
    xr = seed_relics.index("x-ray glasses") if "x-ray glasses" in seed_relics else None
    a.label("xray")
    a.label("xray2")
    a.label("xr2y")
    a.label("xrload")
    a.label("xray4")
    if xr is not None:
        a.labels.pop("xray"); a.labels.pop("xray2"); a.labels.pop("xr2y"); a.labels.pop("xrload"); a.labels.pop("xray4")
        a.label("xray").b(0xA5, 0x10).br(0xF0, "xr_q").abs(0xAD, BUF + 1).b(0xC9, 0xE8).br(0xD0, "xr_q")
        a.abs(0xAD, BUF).b(0x29, 0xF7, 0xC9, 0x23).br(0xD0, "xr_q").abs(0x20, "xr_own").br(0xF0, "xr_go")
        a.label("xr_q").b(0x60)
        a.label("xr_go").abs(0x8C, SAVY).b(0xA6, 0xEC, 0xA0, 0x03)       # (the new room's doors: DT)
        a.label("xr_dt").abs(0x20, "dtype").abs(0x99, DT).b(0x88).br(0x10, "xr_dt").b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
        a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01).b(0xA4, 0xEC, 0xB1, 0x00).abs(0x8D, VAL)
        a.b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00)
        a.abs(0xAD, BUF).b(0x29, 0x08, 0x4A, 0x4A, 0x4A).abs(0x8D, F1)                  # the nametable: 0 $23, 1 $2B
        a.b(0xA0, 0x03)
        a.label("xr_s").abs(0x8C, TT).abs(0xB9, DT).b(0xC9, BOMB_HOLE).br(0xD0, "xr_w")
        a.abs(0xB9, "xdir").abs(0x2D, VAL).br(0xD0, "xr_nx").b(0xA9, 0x00).br(0xF0, "xr_put")   # (blown: as it is)
        a.label("xr_w").b(0xC9, WALK1).br(0xF0, "xr_o").b(0xC9, WALK2).br(0xD0, "xr_nx")
        a.label("xr_o").b(0xA9, 0x01)
        a.label("xr_put").abs(0xAE, F1).abs(0x20, "xr_app")
        a.label("xr_nx").abs(0xAC, TT).b(0x88).br(0x10, "xr_s")
        a.abs(0xAC, SAVY).b(0x60)
        # (XRLOAD: TurnOffVideo in a level's load (mode 3: a level starts; 4: a room shown at once, as out of a
        # cellar): the room's ($EB) special walls colored straight in the nametable $FF shows; Y lost)
        a.label("xrload").b(0xA5, 0x10).br(0xF0, "xl_q").b(0xA5, 0x12, 0xC9, 0x03).br(0xD0, "xl_q")
        a.b(0xA9, 0x00).abs(0x8D, XM)
        a.label("xl_m").abs(0x20, "xr_own").br(0xF0, "xl_go")
        a.label("xl_q").b(0x60)
        a.label("xl_go").b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
        a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01).b(0xA4, 0xEB, 0xB1, 0x00).abs(0x8D, VAL)
        a.b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00)
        a.b(0xA5, 0xFF, 0x29, 0x02, 0x4A).abs(0x8D, F1)                                 # the nametable: 0 $23, 1 $2B
        a.b(0xA6, 0xEB, 0xA0, 0x03)
        a.label("xl_s").abs(0x8C, TT).abs(0x20, "dtype").b(0xC9, BOMB_HOLE).br(0xD0, "xl_w")
        a.abs(0xB9, "xdir").abs(0x2D, VAL).br(0xD0, "xl_nx").b(0xA9, 0x00).br(0xF0, "xl_put")
        a.label("xl_w").b(0xC9, WALK1).br(0xF0, "xl_o").b(0xC9, WALK2).br(0xD0, "xl_nx")
        a.label("xl_o").b(0xA9, 0x01)
        a.label("xl_put").abs(0x8E, F2).abs(0xAE, F1).abs(0x2C, XM).br(0x30, "xl_b").abs(0x20, "xr_ppu")
        a.abs(0x4C, "xl_pd")
        a.label("xl_b").abs(0x20, "xr_app")
        a.label("xl_pd").abs(0xAE, F2)
        a.label("xl_nx").abs(0xAC, TT).b(0x88).br(0x10, "xl_s").b(0x60)
        # (XRAY4: mode 4's room shown at once (as out of a cellar): the same, through the tile buffer)
        a.label("xray4").b(0xA5, 0x10).br(0xF0, "xl_q").b(0xA9, 0x80).abs(0x8D, XM).abs(0x4C, "xl_m")
        # xr_ppu: as xr_app, straight to the PPU (the screen off)
        a.label("xr_ppu").abs(0x20, "xr_idx")
        a.b(0xA5, 0xFF, 0x29, 0x7A).abs(0x8D, 0x2000)
        a.label("xp_r").abs(0xAD, 0x2002).abs(0xAC, TMPK).abs(0xB9, "xblob").abs(0x8D, 0x2006)
        a.b(0xC8).abs(0xB9, "xblob").abs(0x8D, 0x2006).b(0xC8).abs(0xB9, "xblob").abs(0x8D, TMPO).b(0xC8)
        a.abs(0xAD, CNT).b(0x38, 0xE9, 0x03).abs(0xED, TMPO).abs(0x8D, CNT)
        a.label("xp_d").abs(0xB9, "xblob").abs(0x8D, 0x2007).b(0xC8).abs(0xCE, TMPO).br(0xD0, "xp_d")
        a.abs(0x8C, TMPK).abs(0xAD, CNT).br(0xD0, "xp_r").abs(0xAC, TT).b(0x60)
        # xr_idx: Y = side, A = colors, X = nametable -> TMPK = its records' start in xblob, CNT their length
        a.label("xr_idx").abs(0x8E, TMPS).b(0x0A).abs(0x0D, TMPS).abs(0x8D, TMPS)
        a.b(0x98, 0x0A, 0x18).abs(0x6D, TMPS).abs(0x8D, TMPS).b(0x98, 0x0A, 0x0A).abs(0x6D, TMPS).b(0xAA)
        a.abs(0xBD, "xlen").abs(0x8D, CNT).abs(0xBD, "xoff").abs(0x8D, TMPK).b(0x60)
        # (XRAY2: both nametables, the side's own colors)
        a.label("xray2").b(0xBA).abs(0xBC, 0x0104)
        a.label("xr2y").abs(0x8C, F2).abs(0x20, "xr_own").br(0xD0, "x2_x").abs(0xAC, F2).abs(0x8C, SAVY)
        a.b(0xA9, 0x02, 0xA2, 0x00).abs(0x20, "xr_app").b(0xA9, 0x02, 0xA2, 0x01).abs(0x20, "xr_app")
        a.abs(0xAC, SAVY)
        a.label("x2_x").abs(0xAC, F2).b(0x60)
        # xr_own: Z set when Link owns X-ray Glasses (Y lost)
        a.label("xr_own").b(0xA0, xr).abs(0x20, "state").b(0xC9, OWNED).b(0x60)
        # xr_app: Y = side, A = colors (0 grey, 1 orange, 2 its own), X = nametable (0 $23, 1 $2B): its records
        # after what the tile buffer holds (Y kept)
        a.label("xr_app").abs(0x20, "xr_idx")                                                  # (side*6+pal*2+nt)
        a.b(0xA2, 0x00)                                              # the buffer's end
        a.label("xr_e").abs(0xBD, BUF).b(0xC9, 0xFF).br(0xF0, "xr_end").abs(0xBD, BUF + 2).b(0x29, 0x40)
        a.br(0xF0, "xr_n").b(0xE8, 0xE8, 0xE8, 0xE8).br(0xD0, "xr_e")
        a.label("xr_n").abs(0xBD, BUF + 2).b(0x29, 0x3F, 0x18, 0x69, 0x03).abs(0x8D, TMPO).b(0x8A, 0x18)
        a.abs(0x6D, TMPO).b(0xAA).br(0xD0, "xr_e")
        a.label("xr_end").b(0x98, 0x48)
        a.label("xr_c").abs(0xAC, TMPK).abs(0xB9, "xblob").abs(0x9D, BUF).b(0xE8).abs(0xEE, TMPK).abs(0xCE, CNT)
        a.br(0xD0, "xr_c").b(0xA9, 0xFF).abs(0x9D, BUF).abs(0x8E, BUF - 1)
        a.b(0x68, 0xA8, 0x60)
        a.label("xdir").b(*DIRS)
        blobs = [xray_records(side, pal, nt) for side in range(4) for pal in (0, 1, 2) for nt in (0x23, 0x2B)]
        offs = [sum(len(b) for b in blobs[:k]) for k in range(len(blobs))]
        a.label("xoff").b(*offs)
        a.label("xlen").b(*[len(b) for b in blobs])
        a.label("xblob").b(*b"".join(blobs))
    else:
        a.b(0x60)
    # FIRE (a bomb's or a flame's hit, before the damage; argument = the monster's slot X): a flame ($09 $20) deals 2
    # ($07 $20) with the red candle (owner 2026-12-03; not with Blue/Red Candle Changes off); with Holy Fire the undead
    # take twice that and don't resist it ($09 0). A bomb ($09 $08) on Gohma ($33, $34) with Stone of Ghoma: the argument back $FE (bank 4's
    # stub deals the damage as an arrow in the open eye does, the eye open or shut).
    hf = seed_relics.index("holy fire") if "holy fire" in seed_relics else None
    gm = seed_relics.index("stone of ghoma") if "stone of ghoma" in seed_relics else None
    a.label("fire").abs(0x8C, SAVY).b(0xBA).abs(0xBC, 0x0104).b(0xA5, 0x09, 0xC9, 0x20).br(0xD0, "fi_b")
    if red2:                            # (Blue/Red Candle Changes off: the red candle deals 1, as vanilla)
        a.abs(0xAD, CANDLE).b(0xC9, 0x02).br(0x90, "fi_u").b(0xA9, 0x20, 0x85, 0x07)
    a.label("fi_u")                     # (owner 2026-12-07: Aquamentus, frost too, his normal fire damage: two flames
    a.abs(0xB9, 0x034F).b(0xC9, 0x3D).br(0xD0, "fi_a").abs(0xB9, 0x04F0).br(0xF0, "fi_a")   #  in one frame hit once:
    a.b(0xA9, 0x00, 0x85, 0x07)                                                               #  the second, struck
    a.label("fi_a")                                                                           #  already, deals 0)
    if "stone of manhandla" in seed_relics:     # (owner 2026-12-06) a hand ($3C) with the stone: twice, no resisting
        a.abs(0xB9, 0x034F).b(0xC9, 0x3C).br(0xD0, "fi_m").b(0xA9, STONE_BIT["stone of manhandla"]).abs(0x2D, BSTONE)
        a.br(0xF0, "fi_m").b(0x06, 0x07, 0xA9, 0x00, 0x85, 0x09)
        a.label("fi_m")
    if FROST_MAN[0]:                    # (owner 2026-12-13) a frost Manhandla's part (MANF on: its fight) takes double
        from .enemies2 import MANF
        a.abs(0xB9, 0x034F).b(0xC9, 0x3C).br(0xD0, "fi_f").abs(0xAD, MANF).br(0xF0, "fi_f").b(0x06, 0x07)
        a.label("fi_f")
    if hf is not None:                  # (owner 2026-12-03) with Holy Fire the undead take twice and don't resist it;
        a.abs(0xB9, 0x034F).b(0xA2, len(UNDEAD) - 1)          #  without it, a resisting monster resists
        a.label("fi_l").abs(0xDD, "undead").br(0xF0, "fi_h").b(0xCA).br(0x10, "fi_l").br(0x30, "fi_ok")
        a.label("fi_h").b(0xA0, hf).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "fi_ok")
        a.b(0x06, 0x07, 0xA9, 0x00, 0x85, 0x09)
    else:
        a.b(0xA9, 0x00)
    a.label("fi_b")
    if gm is not None:
        a.b(0xC9, 0x08).br(0xD0, "fi_ok").abs(0xB9, 0x034F).b(0xC9, 0x33).br(0x90, "fi_ok").b(0xC9, 0x35)
        a.br(0xB0, "fi_ok").b(0xA0, gm).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "fi_ok")
        a.b(0xBA, 0xA9, 0xFE).abs(0x9D, 0x0104)
    a.label("fi_ok").abs(0xAC, SAVY).b(0x60)
    a.label("undead").b(*UNDEAD)
    # BOOM (the wand's shot blocked, a wall or a monster; the fixed bank's LDX #FN / JSR GATE in place of the book's
    # check): with Boomstick a bomb (slot $10 or $11, if one is free) at the shot, blowing next frame, and every
    # monster's invincibility cleared (the blast lands right after the shot's hit). The book makes no fire (owner
    # 2026-12-03): the caller's return becomes the shot's end ($F411).
    if wdbl_on(seed_relics):            # (owner 2026-12-13) WDBL: A (the gate's, $0104 + S) the monster; Y the caller's
        from .enemies2 import MANH, MANF, WAND_BIT     #  $00 again
        a.label("wdbl").b(0xBA).abs(0xBC, 0x0104)
        if GREY_MAN[0]:
            a.b(0xA5, 0x09, 0xC9, WAND_BIT).br(0xD0, "wd_f").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "wd_f")
            a.abs(0xAD, MANF).br(0xF0, "wd_f").b(0x06, 0x07).b(0x60)
        a.label("wd_f")
        if "frozen wand tip" in seed_relics and FIREBATS:
            a.b(0xA5, 0x09, 0xC9, 0x10).br(0xF0, "wd_w").b(0xA5, 0x00, 0xC9, 0x12).br(0xD0, "wd_r")
            a.b(0xA5, 0x09, 0xC9, 0x01).br(0xD0, "wd_r")
            a.label("wd_w")
            _owned(a, seed_relics, "frozen wand tip", "wd_r")
            a.abs(0xB9, 0x034F)
            for i, (types, _) in enumerate(FIREBATS):
                for t in types:
                    a.b(0xC9, t).br(0xF0, f"wd_k{i}")
            a.br(0xD0, "wd_r")
            for i, (_, flag) in enumerate(FIREBATS):
                a.label(f"wd_k{i}").abs(0xAD, flag).br(0xF0, "wd_r").b(0x06, 0x07).b(0x60)
        a.label("wd_r").b(0x60)
    if "frozen wand tip" in seed_relics and PLUM_DOD[0]:
        # BO_DOD (owner 2026-12-13; X BOOM's stack, the shot's monster at $0109,X): a stunned plum Dodongo (state 2)
        # killed as the bats' flames kill it (gambit.enemies2's PDFR: its bomb drop); Y lost
        from .enemies2 import DODONGOS, DODF
        a.label("bo_dod").abs(0xBC, 0x0109).abs(0xB9, 0x034F).b(0xC9, DODONGOS[0]).br(0xF0, "bo_dd")
        a.b(0xC9, DODONGOS[1]).br(0xD0, "bo_nd")
        a.label("bo_dd").abs(0xAD, DODF).br(0xF0, "bo_nd").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "bo_nd")
        a.b(0xA9, 0x20).abs(0x8D, 0x0602).b(0xA9, 0x10).abs(0x99, 0x0405).b(0xA9, 0x02).abs(0x8D, 0x0601)
        a.b(0xA9, 0x80).abs(0x8D, 0x0603).b(0xA9, 0x00).abs(0x99, 0x00AC).abs(0x99, 0x042C)
        a.b(0xA9, 0x0A, 0x85, 0x50, 0x85, 0x51)
        a.label("bo_nd").b(0x60)
    bk = seed_relics.index("boomstick") if "boomstick" in seed_relics else None
    a.label("boom").abs(0x8C, SAVY)
    if "frozen wand tip" in seed_relics:    # (owner 2026-12-12: a monster hit, FROST_T frozen; X back to FN_BOOM)
        _owned(a, seed_relics, "frozen wand tip", "bo_nf")
        a.b(0xBA).abs(0xBD, 0x0108).b(0xC9, 0x7C).br(0xD0, "bo_nf").abs(0xBD, 0x0107).b(0xC9, 0xD8).br(0xD0, "bo_nf")
        if PLUM_DOD[0]:                 # (owner 2026-12-13: a stunned plum Dodongo, BO_DOD; X the stack still)
            a.abs(0x20, "bo_dod")
        a.abs(0xBC, 0x0109).abs(0xB9, 0x04B2).b(0x29, 0x10).br(0xD0, "bo_nf").abs(0xB9, 0x0485).br(0xF0, "bo_nf")
        a.abs(0xB9, 0x034F).b(0xA2, len(DOOM_TYPES) - 1)
        a.label("bo_ft").abs(0xDD, "bo_tab").br(0xF0, "bo_fz").b(0xCA).br(0x10, "bo_ft").br(0x30, "bo_nf")
        a.label("bo_tab").b(*DOOM_TYPES)
        a.label("bo_fz").b(0xA9, FROST_T).abs(0x99, 0x003D)
        a.label("bo_nf").b(0xA2, FN_BOOM)
    if "fire bracelet" in seed_relics:      # (owner 2026-12-08: the Fire Bracelet owned - the book's flame, $F3DE)
        a.abs(0xAD, BSTONE).b(0x29, FB_BIT).br(0xD0, "bo_f")
    if bk is not None:
        a.b(0xA0, bk).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "bo_x")
        a.b(0xA0, 0x10).abs(0xB9, 0x00AC).br(0xF0, "bo_put").b(0xC8).abs(0xB9, 0x00AC).br(0xD0, "bo_inv")
        a.label("bo_put").b(0xA9, 0x12).abs(0x99, 0x00AC).b(0xA9, 0x00).abs(0x99, 0x0028)
        a.b(0xA5, 0x70 + 0x0E).abs(0x99, 0x0070).b(0xA5, 0x84 + 0x0E).abs(0x99, 0x0084)
        a.label("bo_inv").b(0xA9, 0x00, 0xA0, 0x0B).label("bo_v").abs(0x99, 0x04F0).b(0x88).br(0xD0, "bo_v")
    a.label("bo_x").b(0xBA, 0xA9, (SHOT_DONE - 1) & 0xFF).abs(0x9D, 0x0105).b(0xA9, (SHOT_DONE - 1) >> 8)
    a.abs(0x9D, 0x0106).label("bo_f").abs(0xAC, SAVY).b(0x60)
    bs = seed_relics.index("bombsmith") if "bombsmith" in seed_relics else None
    # dtype: Y = side (0 N, 1 S, 2 W, 3 E), X = the room -> A = its door's type (bank 5's $A3F6; X kept)
    a.label("dtype").b(0xC0, 0x02).br(0xB0, "dt_we").abs(0xBD, 0x687E).br(0x90, "dt_s")
    a.label("dt_we").abs(0xBD, 0x68FE)
    a.label("dt_s").abs(0x8D, MSK).b(0x98, 0x29, 0x01).br(0xD0, "dt_2").abs(0x4E, MSK).abs(0x4E, MSK).abs(0x4E, MSK)
    a.label("dt_2").abs(0x4E, MSK).abs(0x4E, MSK).abs(0xAD, MSK).b(0x29, 0x07, 0x60)
    # BOMB (a bomb's blast by the wall $02, gambit.relics' bank 5 check): the door's type back, a locked one as a
    # bomb hole with Bombsmith (it opens, as a key would open it); a bomb hole: with X-ray Glasses its colors back
    a.label("bomb").abs(0x8C, SAVY).b(0xA5, 0x02, 0xA0, 0x03)
    a.label("bm_l").abs(0xD9, "xdir4").br(0xF0, "bm_g").b(0x88).br(0x10, "bm_l").b(0xA9, 0x08).br(0xD0, "bm_r")
    a.label("bm_g").b(0xA6, 0xEB).abs(0x20, "dtype").b(0xC9, BOMB_HOLE).br(0xF0, "bm_h")
    a.b(0xC9, LOCKED).br(0x90, "bm_r").b(0xC9, LOCKED2 + 1).br(0xB0, "bm_r")
    if bs is not None:
        a.abs(0x8D, VAL).b(0xA0, bs).abs(0x20, "state").b(0xC9, OWNED).br(0xF0, "bm_4").abs(0xAD, VAL).br(0xD0, "bm_r")
        a.label("bm_4").b(0xA9, BOMB_HOLE)
    a.br(0xD0, "bm_r")
    a.label("bm_h").abs(0x20, "xr2y").b(0xA9, BOMB_HOLE)
    a.label("bm_r").b(0xBA).abs(0x9D, 0x0104).abs(0xAC, SAVY).b(0x60)
    a.label("xdir4").b(*DIRS)
    # the seed's tables
    prices = prices or [0] * NREL
    a.label("price").b(*[prices[i] if n else 0 for i, n in enumerate(seed_relics)])
    a.label("pa").b(*[PREREQ[CATALOG[n][3]][0] if n else 0x57 for n in seed_relics])
    a.label("pm").b(*[PREREQ[CATALOG[n][3]][1] if n else 0xFF for n in seed_relics])
    a.label("pa2").b(*[PREREQ2.get(CATALOG[n][3], (0x57, 0xFF))[0] if n else 0x57 for n in seed_relics])
    a.label("pm2").b(*[PREREQ2.get(CATALOG[n][3], (0x57, 0xFF))[1] if n else 0xFF for n in seed_relics])
    a.label("tfirst").b(*[PER_TIER * t for t in range(TIERS)])
    a.label("vbit").b(*VISITED)
    a.label("rscr").b(*(list(shops) + [0xFF] * 4)[:BOOK_I + 1])
    recs = [box_record(r) for r in range(len(BOX))] + [box_record(r, BOX4) for r in range(len(BOX4))]
    offs = [sum(len(x) for x in recs[:k]) for k in range(len(recs) + 1)]
    a.label("boxoff").b(*offs[:-1])     # (row r of the box: records r, or 4 + r when Link may hold 4)
    a.label("boxoff1").b(*offs[1:])
    a.label("boxrec").b(*b"".join(recs))
    a.label("palt").b(*[(CATALOG[n][2] if n else 0) for n in seed_relics], 0)
    a.label("pics")
    for n in list(seed_relics) + [None]:
        a.b(*(picture(PICTURES[n]) if n else bytes(32)))
    for f in set(names):
        a.labels[f + "_1"] = a.labels[f] - 1
    return a


def _shop_take(a: Asm, seed_relics=(), book_level=8, bombs: int = 4, prize=None, book_list=()) -> None:
    """Bank 8: the relic shops (SHOP) and a relic taken (TAKE); the bomb upgrade's draw and take (gambit.bombup)."""
    from . import bombup as BU
    S4 = STATE[4]
    # setst: Y = relic, A = its new state (X lost, Y kept)
    a.label("setst").abs(0x8D, VAL).b(0xA9, 0x03).abs(0x8D, MSK).abs(0xBE, "ssh").br(0xF0, "st_go")
    a.label("st_sh").abs(0x0E, VAL).abs(0x0E, MSK).b(0xCA).br(0xD0, "st_sh")
    a.label("st_go").abs(0xBE, "sat").abs(0xAD, MSK).b(0x49, 0xFF).abs(0x3D, 0x0600).abs(0x0D, VAL)
    a.abs(0x9D, 0x0600).b(0x60)
    # preq: Y = relic -> C set: Link may have it (X lost)
    a.label("preq").abs(0xB9, "pa").b(0xAA).abs(0xBD, 0x0600).abs(0xD9, "pm").br(0xB0, "pq_x")
    a.abs(0xB9, "pa2").b(0xAA).abs(0xBD, 0x0600).abs(0xD9, "pm2")
    a.label("pq_x")
    pair = [seed_relics.index(n) for n in EXCLUSIVE if n in seed_relics]
    if len(pair) == 2:                                      # (never both: not while Link owns the other)
        a.br(0x90, "pq_r").b(0xC0, pair[0]).br(0xD0, "pq_b").b(0xA9, pair[1]).br(0xD0, "pq_c")
        a.label("pq_b").b(0xC0, pair[1]).br(0xD0, "pq_ok").b(0xA9, pair[0])
        a.label("pq_c").b(0xAA, 0x98, 0x48, 0x8A, 0xA8).abs(0x20, "state").b(0xAA, 0x68, 0xA8, 0xE0, OWNED)
        a.br(0xF0, "pq_no")
        a.label("pq_ok").b(0x38, 0x60)
        a.label("pq_no").b(0x18)
    a.label("pq_r").b(0x60)
    # (owner 2026-12-11: three relic shops) each shop's locked ware per tier in the file's stats card (SHOPW: 1 + the
    # relic, 0 none - the card is cleared for a new file): swx: X = the card's SHOPW index of shop CURSH, tier TT
    from .stats import CARD, CARD_SIZE, SHOPW
    a.label("swx").abs(0xAD, CURSH).b(0x0A, 0x18).abs(0x6D, CURSH).b(0x18).abs(0x6D, TT).b(0xAA, 0xA5, 0x16)
    a.br(0xF0, "sx_r").b(0x8A, 0x18, 0x69, CARD_SIZE, 0xAA)
    a.label("sx_r").b(0x60)
    # mine: A = this shop's (CURSH) ware in tier TT (still a ware), or $FF (X lost, Y lost)
    a.label("mine").abs(0x20, "swx").abs(0xBD, CARD + SHOPW).br(0xF0, "m_no").b(0xA8, 0x88).abs(0x20, "state")
    a.b(0xC9, WARE).br(0xD0, "m_no").b(0x98, 0x60)
    a.label("m_no").b(0xA9, 0xFF, 0x60)
    # own: Y = the ware this shop (CURSH) just locked in tier TT: kept in its SHOPW (Y kept, X lost)
    a.label("own").abs(0x20, "swx").b(0x98, 0x18, 0x69, 0x01).abs(0x9D, CARD + SHOPW).b(0x60)
    # SHOP: argument = the relic shop (0-2), TMPO = 3 * the cave: its wares (locked the first visit) and prices into
    # the cave table, OFFER[0-2]; the argument back $FF instead when Link holds 3 relics (it is shop D then)
    a.label("shop").b(0xBA).abs(0xBD, 0x0104).abs(0x8D, CURSH).abs(0x8C, SAVY)
    a.abs(0x20, "rcap").br(0x90, "c_ok")                     # (owner 2026-12-04: the book's not counted)
    a.b(0xA9, 0xFF).abs(0x8D, CURSH).b(0xBA).abs(0x9D, 0x0104).abs(0xAC, SAVY).b(0x60)
    a.label("c_ok").abs(0xAE, CURSH).abs(0xBD, "vbit").abs(0x2D, S4).br(0xD0, "wares")
    a.abs(0xBD, "vbit").abs(0x0D, S4).abs(0x8D, S4)
    a.b(0xA9, 0x00).abs(0x8D, TT)
    a.label("lk_t").abs(0xAE, TT).abs(0xBD, "tfirst").b(0xA8).b(0xA9, PER_TIER).abs(0x8D, TMPK)
    a.label("lk_l").abs(0x20, "state").br(0xD0, "lk_n").abs(0x20, "preq").br(0x90, "lk_n")
    a.b(0xA9, WARE).abs(0x20, "setst").abs(0x20, "own").abs(0x4C, "lk_d")
    a.label("lk_n").b(0xC8).abs(0xCE, TMPK).br(0xD0, "lk_l")
    a.label("lk_d").abs(0xEE, TT).abs(0xAD, TT).b(0xC9, TIERS).br(0xD0, "lk_t")
    a.label("wares").b(0xA9, 0x00).abs(0x8D, TT)
    a.label("w_t").abs(0x20, "mine").abs(0xAE, TT).abs(0x9D, OFFER)
    a.b(0x8A, 0x18).abs(0x6D, TMPO).b(0xAA)
    a.abs(0xAC, TT).abs(0xB9, OFFER).b(0xC9, 0xFF).br(0xF0, "w_none")
    a.b(0xA8).abs(0xB9, "price").abs(0x9D, 0x6ABA)
    a.abs(0xAD, TT).b(0x18, 0x69, RELIC).br(0xD0, "w_put")
    a.label("w_none").b(0xA9, 0x00).abs(0x9D, 0x6ABA).b(0xA9, 0x3F)
    a.label("w_put").abs(0x8D, VAL).abs(0xBD, 0x6A7E).b(0x29, 0xC0).abs(0x0D, VAL).abs(0x9D, 0x6A7E)
    a.abs(0xEE, TT).abs(0xAD, TT).b(0xC9, TIERS).br(0xD0, "w_t")
    a.b(0xA9, 0xFF).abs(0x8D, OFFER + 3)
    a.b(0xBA, 0xA9, 0x00).abs(0x9D, 0x0104).abs(0xAC, SAVY).b(0x60)
    # RSHOP (gambit.offers' SHOP, a shop's start; Y = the cave, kept): argument = the cave's type. On a relic
    # shop's screen: its wares (SHOP) and shop A's words, and 0 back (done); else the type back (shop D's when
    # Link holds 3 relics). CURSH: the relic shop, else $FF.
    a.label("rshop").b(0xA5, 0xEB, 0xA2, BOOK_I)
    a.label("r_l").abs(0xDD, "rscr").br(0xF0, "r_yes").b(0xCA).br(0x10, "r_l")
    a.b(0xA9, 0xFF).abs(0x8D, CURSH).b(0x60)
    a.label("r_yes").b(0x98).abs(0x8D, TMPO).b(0x0A, 0x18).abs(0x6D, TMPO).abs(0x8D, TMPO)
    a.b(0xE0, BOOK_I).br(0xD0, "r_shop").abs(0x20, "book").b(0xBA, 0xA9, 0x00).abs(0x9D, 0x0104).b(0x60)
    a.label("r_shop")
    a.b(0x8A, 0x48, 0x48).abs(0x20, "shop").b(0x68, 0x68)          # (SHOP's argument where it looks: $0104 + S)
    a.b(0xBA, 0xC9, 0xFF).br(0xF0, "r_d")
    a.b(0xA9, 2 * (RELIC_Q if RELIC_Q_ON[0] else SHOP_QUOTE)).abs(0x8D, 0x0415).b(0xA9, 0x00).abs(0x9D, 0x0104).b(0x60)
    a.label("r_d").b(0xA9, 0x7A).abs(0x9D, 0x0104).b(0x60)
    # BOOK (the book old man's visit; TMPO = 3 * the cave; Y kept): CURSH 3; his words, his wares (none unless Link
    # is at level N with the book: his list's first BOOK_N Link doesn't own and may have, at half price, in
    # BOOK_SLOTS); drawn as an old man
    a.label("book").abs(0x8C, SAVY).b(0xA9, BOOK_I).abs(0x8D, CURSH).b(0xA9, OLD_MAN).abs(0x8D, 0x0350)
    a.b(0xA9, 0xFF).abs(0x8D, OFFER).abs(0x8D, OFFER + 1).abs(0x8D, OFFER + 2)
    a.abs(0xAD, STATE[4]).b(0x29, BOOK_DONE).br(0xD0, "bk_sh").abs(0xAD, BOOK).br(0xF0, "bk_sh")
    from . import hard as HD
    HD.hearts(a)
    a.b(0xC9, (book_level - 1) << 4).br(0x90, "bk_sh")
    a.b(0xA9, 0x00).abs(0x8D, TMPK).abs(0x8D, TT)
    a.label("bk_l").abs(0xAE, TMPK).abs(0xBC, "blist").b(0xC0, 0xFF).br(0xF0, "bk_sh").abs(0xEE, TMPK)
    a.abs(0x20, "state").b(0xC9, OWNED).br(0xF0, "bk_l").abs(0x20, "preq").br(0x90, "bk_l")
    a.abs(0xAE, TT).abs(0xBD, "bslot").b(0xAA, 0x98).abs(0x9D, OFFER).abs(0xEE, TT).abs(0xAD, TT)
    a.b(0xC9, BOOK_N).br(0x90, "bk_l")
    a.label("bk_sh").b(0xA9, 0x00).abs(0x8D, TT)
    a.label("bk_t").abs(0xAE, TT).abs(0xBD, OFFER).abs(0x8D, F1)
    a.label("bk_w").abs(0xAE, TT).abs(0xAD, F1).abs(0x9D, OFFER)
    a.b(0x8A, 0x18).abs(0x6D, TMPO).b(0xAA).abs(0xAC, F1).b(0xC0, 0xFF).br(0xF0, "bk_0")
    a.abs(0xB9, "price").b(0x4A, 0x69, 0x00).abs(0x9D, 0x6ABA)                    # (half, rounded up)
    a.abs(0xAD, TT).b(0x18, 0x69, RELIC).br(0xD0, "bk_p")
    a.label("bk_0").b(0xA9, 0x00).abs(0x9D, 0x6ABA).b(0xA9, 0x3F)
    a.label("bk_p").abs(0x8D, VAL).abs(0xBD, 0x6A7E).b(0x29, 0xC0).abs(0x0D, VAL).abs(0x9D, 0x6A7E)
    a.abs(0xEE, TT).abs(0xAD, TT).b(0xC9, TIERS).br(0xF0, "bk_e").abs(0x4C, "bk_t")
    a.label("bk_e").b(0xA9, 0xFF).abs(0x8D, OFFER + 3)
    # his words: the thanks once the book is his; else, with wares, the inscription's (owner 2026-12-04); else the ask
    a.abs(0xAD, STATE[4]).b(0x29, BOOK_DONE).br(0xF0, "bk_a").b(0xA9, 2 * THANKS_Q).br(0xD0, "bk_q")
    a.label("bk_a").abs(0xAD, OFFER).abs(0x2D, OFFER + 1).abs(0x2D, OFFER + 2).b(0xC9, 0xFF)
    a.br(0xD0, "bk_s").b(0xA9, 2 * BOOK_Q).br(0xD0, "bk_q")
    a.label("bk_s").b(0xA9, 2 * INSCRIBE_Q)
    a.label("bk_q").abs(0x8D, 0x0415).abs(0xAC, SAVY).b(0x60)
    a.label("blist").b(*list(book_list), 0xFF)
    a.label("bslot").b(*BOOK_SLOTS[:BOOK_N])
    # TAKE: argument = the relic's item code: Link owns it; in a relic shop the other wares are gone
    # (gambit.bombup: the bomb upgrade's draw and take)
    BU.bank8(a, bombs)
    a.label("take").b(0xBA)
    if prize is not None:               # (gambit.shrines: its prize taken (a relic, a bomb upgrade) -> out as the triforce)
        a.abs(0xAD, prize).abs(0xDD, 0x0104).br(0xD0, "k_np").abs(0x20, 0xED94).b(0xBA)
        a.label("k_np")
    a.abs(0xBD, 0x0104).b(0xC9, BU.CODE).br(0xD0, "k_rel").abs(0x4C, "btake")
    a.label("k_rel").b(0x38, 0xE9, RELIC, 0xAA).abs(0x8C, SAVY)
    a.abs(0xBD, OFFER).b(0xC9, 0xFF).br(0xD0, "k_go").abs(0x4C, "k_x")
    a.label("k_go").b(0xA8, 0xA9, OWNED).abs(0x20, "setst").abs(0x20, "sword")
    a.b(0xA5, 0x10).br(0xF0, "k_om").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xD0, "k_om")      # (an old man's: no more
    a.abs(0xAD, BU.FLAGS).b(0x09, OLD_MAN_RELIC).abs(0x8D, BU.FLAGS)                      #  from the old men)
    a.label("k_om")
    pair = [seed_relics.index(n) for n in EXCLUSIVE if n in seed_relics]
    if len(pair) == 2:                                      # (one of the pair taken: the other gone for good)
        for me, other in (pair, pair[::-1]):
            a.b(0xC0, me).br(0xD0, f"k_e{me}").b(0x98, 0x48, 0xA0, other, 0xA9, GONE).abs(0x20, "setst")
            a.b(0x68, 0xA8).label(f"k_e{me}")
    if "mystical map" in seed_relics:                       # (owner 2026-12-04: every level's map; the shrines show
        a.b(0xC0, seed_relics.index("mystical map")).br(0xD0, "k_m").b(0xA9, 0xFF).abs(0x8D, 0x0668)   # their host's)
        a.abs(0xAD, 0x066A).b(0x09, 0x01).abs(0x8D, 0x066A)                                           # (Level 9's: bit 0)
        a.label("k_m")
    if "divining rod" in seed_relics:                       # (the Divining Rod: every level's compass)
        a.b(0xC0, seed_relics.index("divining rod")).br(0xD0, "k_c").b(0xA9, 0xFF).abs(0x8D, 0x0667)
        a.label("k_c")
    a.abs(0xAD, CURSH).b(0xC9, BOOK_I).br(0x90, "k_shop").br(0xF0, "k_book").abs(0x4C, "k_x")
    a.label("k_book")
    # (the book old man's: the book is his, the book blue; the other he offered stays where it is)
    a.abs(0xAD, STATE[4]).b(0x09, BOOK_DONE).abs(0x8D, STATE[4]).b(0xA9, 0x01).abs(0x8D, BOOK_PAL)
    a.b(0xA9, 0xFF).abs(0x8D, CURSH).abs(0x4C, "k_x")
    a.label("k_shop").b(0xA2, TIERS - 1)
    a.label("k_l").abs(0x8E, TT).abs(0xBD, OFFER).b(0xC9, 0xFF).br(0xF0, "k_n").b(0xA8).abs(0x20, "state")
    a.b(0xC9, WARE).br(0xD0, "k_n").b(0xA9, GONE).abs(0x20, "setst")
    a.label("k_n").abs(0xAE, TT).b(0xCA).br(0x10, "k_l")
    a.b(0xA9, 0xFF).abs(0x8D, CURSH)
    a.label("k_x").abs(0xAC, SAVY).b(0x60)


def place(rom: bytearray, quest: int, rng) -> list:
    """Three of the potion shops left become the relic shops (owner 2026-12-11: three), a fourth the book old man's
    (shop A's cave). Their screens: the relic shops', then the book's (fewer if fewer left)."""
    from .overworld import B, ways_in
    shops = [s for s in range(128) if rom[B + s] >> 2 == POTION_SHOP and ways_in(rom, s, quest, True)]
    picks = sorted(rng.sample(shops, min(NSHOPS, len(shops))))
    rest = [s for s in shops if s not in picks]
    if len(picks) == NSHOPS and rest:
        picks.append(rng.choice(rest))
    for s in picks:
        rom[B + s] = (rom[B + s] & 0x03) | (SHOP_DEST << 2)
    return picks


QUOTES_PTR = 0x8000                     # bank 1: the quotes' pointers


def _book_words(rom: bytearray, level: int, table=None) -> None:
    """The book old man's three quotes, past the game's 38 (BOOK_Q, THANKS_Q, INSCRIBE_Q: owner 2026-12-04, with
    the relics out at half price "CHOOSE THE ENCHANTMENT FOR ME TO INSCRIBE IN YOUR BOOK."). The game reads a quote's pointer from
    the table at $8000 (LDY $0415 / LDA $8000,Y / STA $00 / INY / LDA $8000,Y / STA $01: QUOTE_LDY); that LDY
    becomes JSR QSEL, which for ours has $00/$01 set and goes on past the reads. The words in bank 1's room, best
    fit; (owner 2026-12-05: bank 1 all but full with Shrines) the choice in bank 8 (FN_QSEL, through the gate: X
    kept by the stub). table: the dispatcher's (lo, hi) label addresses in bank 8."""
    from .offers import words
    b1 = lambda x: R.off(1, x)
    R.expect(rom, b1(QUOTE_LDY), bytes([0xAC, 0x15, 0x04, 0xB9, 0x00, 0x80, 0x85, 0x00, 0xC8, 0xB9, 0x00, 0x80,
                                        0x85, 0x01]), "the quote's pointer read")
    after = QUOTE_LDY + 14
    regions = ("bank1", "bank1b", "bank1c", "bank1d", "bank1e", "q01", "q07", "q0a")   # (q0a: gambit.hints frees it, first)
    from .enemies2 import RES

    def stub(org):                      # (bank 1) X kept; RES 1: ours, $00/$01 set, on past the reads
        q = Asm(org)
        q.b(0x8A, 0x48, 0xA2, FN_QSEL).abs(0x20, GATE).b(0x68, 0xAA).abs(0xAD, RES).br(0xF0, "q_n")
        q.b(0x68, 0x68).abs(0x4C, after)
        q.label("q_n").b(0xAC, 0x15, 0x04, 0x60)
        return q
    ask = words(["BRING ME A BOOK AT", f"LEVEL {level}."])
    rooms = sorted((space.REGIONS[r][2] - space.next_free(rom, r) for r in regions), reverse=True)
    # (2026-12-08) bank 1 is all but full in some seeds: the shorter words when the longer don't fit
    for ins, thanks in ((i, t) for i in (words(["CHOOSE THE ENCHANTMENT", "FOR ME TO INSCRIBE", "IN YOUR BOOK."]),
                                         words(["CHOOSE THE ENCHANTMENT", "FOR YOUR BOOK."]))
                        for t in (words(["THANKS FOR THE BOOK."]), words(["THANK YOU!"]))):
        need = sorted([len(ask), len(thanks), len(ins), len(stub(0).bytes())], reverse=True)
        if all(n <= r for n, r in zip(need, rooms)):
            break
    at = space.best_fit(rom, regions, {"ask": ask, "thanks": thanks, "ins": ins, "qsel": bytes(len(stub(0).bytes()))})
    rel = None                          # (owner 2026-12-09: the relic shops' words, where there's room)
    for w in RELIC_WORDS:
        try:
            rel = space.best_fit(rom, regions, {"rel": words(w)})["rel"]
            rom[b1(rel):b1(rel) + len(words(w))] = words(w)
            break
        except AssertionError:
            continue
    if rel is None:                     # (shop A's own words)
        rel = rom[b1(QUOTES_PTR) + 2 * SHOP_QUOTE] | rom[b1(QUOTES_PTR) + 2 * SHOP_QUOTE + 1] << 8
    code = stub(at["qsel"]).bytes()
    rom[b1(at["qsel"]):b1(at["qsel"]) + len(code)] = code
    rom[b1(QUOTE_LDY):b1(QUOTE_LDY) + 3] = bytes([0x20, at["qsel"] & 0xFF, at["qsel"] >> 8])
    # bank 8: QSEL8 (RES 1 and $00/$01 for our three quotes; else RES 0)
    q8 = Asm(space.next_free(rom, "bank8"))
    q8.label("qsel8").b(0xA9, 0x00).abs(0x8D, RES).abs(0xAD, 0x0415)
    at["rel"] = rel
    for k, (qn, lab) in enumerate(((BOOK_Q, "ask"), (THANKS_Q, "thanks"), (INSCRIBE_Q, "ins"), (RELIC_Q, "rel"))):
        t = at[lab]
        q8.b(0xC9, 2 * qn).br(0xD0, f"q8_{k}").b(0xA9, t & 0xFF, 0x85, 0x00, 0xA9, t >> 8, 0x85, 0x01)
        q8.abs(0xEE, RES).b(0x60).label(f"q8_{k}")
    q8.b(0x60)
    assert space.alloc(rom, "bank8", q8.bytes()) == q8.org
    lo, hi = table
    e = q8.labels["qsel8"] - 1
    rom[R.off(8, lo) + FN_QSEL] = e & 0xFF
    rom[R.off(8, hi) + FN_QSEL] = e >> 8


_EXT = {}


def book_order(seed_relics, key) -> list:
    """The book old man's list: the seed's relics he can inscribe (BOOK_RELICS), shuffled (their indexes)."""
    import random
    out = [k for k, n in enumerate(seed_relics) if n in BOOK_RELICS]
    random.Random(f"book {key}").shuffle(out)
    return out


def extend9(rom, fns: dict, make) -> None:
    """(owner 2026-12-07) Another module's bank 9 routines (bank 8 is full): their FNs to TO9, DISP9's table to them
    (the argument and the answer at $0106 + S); make(org) -> Asm."""
    _EXT9.setdefault(id(rom), []).append((fns, make))


_EXT9 = {}


def extend(rom, fns: dict, make) -> None:
    """Another module's bank 8 routines (fns: {FN: label}), placed after the gate's own by install: make(org) -> Asm."""
    _EXT.setdefault(id(rom), []).append((fns, make))


def _stones4(rom: bytearray, seed_relics) -> None:
    """(owner 2026-12-06) The boss stones in the seed: their bank 4 hooks (STONE_HOOKS) and stubs (REGIONS4)."""
    from .enemies2 import REGIONS4
    stones = [n for n in STONE_HOOKS if n in seed_relics]
    ganon_move = 0x9E1D
    for n in stones:
        at, old = STONE_HOOKS[n]
        if n == "stone of ganon" and rom[R.off(4, at)] == 0x20:      # (Enemy Mix: ZORA's own JSR there, its $BF00)
            ganon_move = rom[R.off(4, at) + 1] | rom[R.off(4, at) + 2] << 8
            continue
        R.expect(rom, R.off(4, at), bytes.fromhex(old), n)
    if "stone of digdogger" in stones:
        R.expect(rom, R.off(4, DIG_SPLIT), bytes.fromhex("fe4404"), "the Digdogger's split")
    if "stone of patra" in stones:      # (in place: EOR PATRA_X, the dead TYA gone)
        at = STONE_HOOKS["stone of patra"][0]
        rom[R.off(4, at) + 3:R.off(4, at) + 9] = bytes([0x4D, PATRA_X & 0xFF, PATRA_X >> 8, 0x9D, 0x5E, 0x04])

    def stub(n, org):
        a = Asm(org)
        if n == "stone of aquamentus":  # (owned: back out of the volley after its first shot)
            a.b(0xA9, STONE_BIT[n]).abs(0x2D, BSTONE).br(0xF0, "go").b(0x68, 0x68, 0x60)
            a.label("go").abs(0x4C, 0x982F)
        elif n == "stone of dodongo":   # (owned: the help drop's bomb, as its stunned death's)
            a.abs(0x2C, BSTONE).br(0x50, "go").b(0xA9, 0x0A, 0x85, 0x50, 0x85, 0x51)
            a.label("go").abs(0x4C, 0x9952)
        elif n == "stone of digdogger":  # (a child's target: owned $80 | fraction / 2, else whole + 1)
            a.b(0xA9, STONE_BIT[n]).abs(0x2D, BSTONE).br(0xD0, "h").abs(0xFE, 0x0444).b(0x60)
            a.label("h").b(0x38).abs(0x7E, 0x0437).b(0x60)
        elif n == "stone of gleeok":    # (owned: no flying head)
            a.b(0xA9, STONE_BIT[n]).abs(0x2D, BSTONE).br(0xD0, "r").b(0xA9, 0x46).abs(0x9D, 0x034F)
            a.label("r").b(0x60)
        elif n == "stone of ganon":     # (owned: drawn as he moves)
            from .ganon import GFLAG            # (owner 2026-12-07: in the hard fight his one pose - the others' tiles
            a.abs(0x20, ganon_move).abs(0x2C, BSTONE).br(0x10, "r")    #  are the helpers' then: he drew as nothing)
            a.abs(0xAD, GFLAG).br(0xF0, "d").b(0xA9, 0x04).abs(0x9D, 0x046B)
            a.label("d").abs(0x20, GANON_DRAW)
            a.label("r").b(0x60)
        return a
    need = [n for n in stones if n != "stone of patra"]
    at = space.best_fit(rom, REGIONS4, {n: stub(n, 0x8000).bytes() for n in need}, spare=("bank4",))
    for n in need:
        code = stub(n, at[n]).bytes()
        rom[R.off(4, at[n]):R.off(4, at[n]) + len(code)] = code
        h = R.off(4, STONE_HOOKS[n][0])
        if n == "stone of dodongo":
            rom[h:h + 2] = bytes([at[n] & 0xFF, at[n] >> 8])
        elif n == "stone of gleeok":
            rom[h:h + 5] = bytes([0x20, at[n] & 0xFF, at[n] >> 8, 0xEA, 0xEA])
        else:
            rom[h:h + 3] = bytes([0x20, at[n] & 0xFF, at[n] >> 8])
        if n == "stone of digdogger":
            rom[R.off(4, DIG_SPLIT):R.off(4, DIG_SPLIT) + 3] = bytes([0x20, at[n] & 0xFF, at[n] >> 8])


def _own(seed_relics, name) -> tuple:
    """A relic's save byte, its 2 bits' mask, and their value when Link owns it."""
    byte, bit = PLACES[seed_relics.index(name)]
    return byte, 3 << bit, OWNED << bit


def wdbl_on(seed_relics) -> bool:
    """(owner 2026-12-13) WDBL's seeds: the bone grey Manhandla, or the Frozen Wand Tip with a firebat boss."""
    return GREY_MAN[0] or ("frozen wand tip" in seed_relics and bool(FIREBATS))


def _owned(a: Asm, seed_relics, name, fail: str) -> None:
    """LDA its byte / AND / CMP / BNE fail: on, Link owns it (A lost)."""
    byte, m, v = _own(seed_relics, name)
    a.abs(0xAD, byte).b(0x29, m, 0xC9, v).br(0xD0, fail)


def to9(org: int) -> Asm:
    """TO9 (the same bytes in banks 8 and 9; X the routine, kept)."""
    a = Asm(org)
    a.label("to9").b(0xA9, 0x09).abs(0x20, SWITCH).abs(0x20, 0x8000).b(0xA9, 0x08).abs(0x20, SWITCH).b(0x60)
    return a


def bank9(seed_relics) -> Asm:
    """(owner 2026-12-06, 0.217) Bank 9 at $8000: DISP9 and the six's routines (their argument at $0106 + S)."""
    from .enemies2 import RES, ESLOT
    has = lambda n: n in seed_relics
    a = Asm(0x8000)
    a.label("disp9").abs(0xBD, "f9hi").b(0x48).abs(0xBD, "f9lo").b(0x48, 0x60)
    names = {FN_DIED: "died", FN_POUCH: "pouch", FN_PFIX: "pfix", FN_CHARM: "charm", FN_CYCLE: "cycle",
             FN_BDET: "bdet", FN_LVDRAW: "lvdraw", **({FN_BEND: "bend"} if has("fire bracelet") else {}),
             **({FN_DOOM: "doom"} if has("doomsday clock") else {}),
             **({FN_HRET: "hret"} if has("heart retainer") else {}),
             **({FN_ICE: "ice"} if has("frozen wand tip") else {}),
             **({FN_POTFX: "potfx", FN_POTOFF: "potoff"} if any(map(has, POWDERS)) else {})}
    fl = [names.get(i, "none9") for i in range(FN_COUNT)]
    a.label("f9lo").out += [("lo", f + "_1") for f in fl]
    a.label("f9hi").out += [("hi", f + "_1") for f in fl]
    a.label("none9").b(0x60)
    if has("doomsday clock"):           # (owner 2026-12-09) DOOM: the clock on, each play frame (Y kept)
        a.label("doom").abs(0x8C, SAVY)
        _owned(a, seed_relics, "doomsday clock", "dm_n")
        a.b(0xA9, 0x00).abs(0x8D, 0x066C).b(0xA2, 0x0B)
        a.label("dm_l").abs(0xBD, 0x034F).br(0xF0, "dm_x").b(0xA0, len(DOOM_TYPES) - 1)
        a.label("dm_t").abs(0xD9, "dm_tab").br(0xF0, "dm_k").b(0x88).br(0x10, "dm_t").br(0x30, "dm_x")
        a.label("dm_k").abs(0xBD, 0x0405).b(0x29, 0xF0, 0xC9, 0x10).br(0xF0, "dm_x")   # (dying already)
        a.b(0x8A, 0x48, 0xA9, 0xDF, 0x85, 0x07, 0xA9, 0x01, 0x85, 0x09).abs(0x20, DEAL_DAMAGE).b(0x68, 0xAA)   # ($DF: a powder's $20 more stays < $100)
        a.label("dm_x").b(0xCA).br(0xD0, "dm_l").abs(0xAC, SAVY).b(0x60)
        a.label("dm_n").abs(0xAD, 0x04F0).b(0x18, 0x69, 0x10).abs(0x8D, 0x04F0).abs(0xAC, SAVY).b(0x60)
        a.label("dm_tab").b(*DOOM_TYPES)
    if has("frozen wand tip"):          # (owner 2026-12-12) ICE: the shot's flight, each frame (Y kept; X: $0E)
        play = 0x6530
        a.label("ic_x").abs(0xAC, SAVY).b(0xA2, 0x0E, 0x60)
        a.label("ice").abs(0x8C, SAVY)
        _owned(a, seed_relics, "frozen wand tip", "ic_x")
        a.b(0xA5, 0x10).br(0xF0, "ic_x").b(0xA5, 0xAC + 0x0E).br(0x10, "ic_x")
        a.abs(0xAD, 0x0301).b(0xC9, 0x20).br(0xB0, "ic_x")                    # (the tile buffer long already)
        a.b(0xA5, 0x84 + 0x0E, 0x18, 0x69, 0x08, 0x38, 0xE9, 0x3D).br(0x90, "ic_x")
        a.b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x0B).br(0xB0, "ic_x").b(0x85, 0x02)   # $02: the square's row
        a.b(0xA5, 0x70 + 0x0E, 0x18, 0x69, 0x08, 0x4A, 0x4A, 0x4A, 0x4A, 0x85, 0x03)   # $03: its column
        a.abs(0x20, "ic_sq").b(0xA0, 0x00, 0xB1, 0x00, 0xC9, WATER_TILE).br(0xD0, "ic_x")
        a.b(0xA9, ICE_TILE, 0x91, 0x00, 0xC8, 0x91, 0x00, 0xA0, 0x16, 0x91, 0x00, 0xC8, 0x91, 0x00)
        a.abs(0xAE, 0x0301)                                                     # the tiles: two rows of two
        a.b(0xA5, 0x02, 0x4A, 0x4A, 0x18, 0x69, 0x21).abs(0x9D, 0x0302).abs(0x9D, 0x0307)
        a.b(0xA5, 0x02, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x85, 0x04, 0xA5, 0x03, 0x0A, 0x05, 0x04)
        a.abs(0x9D, 0x0303).b(0x09, 0x20).abs(0x9D, 0x0308)
        a.b(0xA9, 0x02).abs(0x9D, 0x0304).abs(0x9D, 0x0309)
        a.b(0xA9, ICE_TILE).abs(0x9D, 0x0305).abs(0x9D, 0x0306).abs(0x9D, 0x030A).abs(0x9D, 0x030B)
        a.b(0xA9, 0x23).abs(0x9D, 0x030C).b(0xA9, 0x01).abs(0x9D, 0x030E)    # its attribute byte
        a.b(0xA5, 0x02, 0x4A, 0x18, 0x69, 0x02, 0x0A, 0x0A, 0x0A, 0x85, 0x04, 0xA5, 0x03, 0x4A, 0x05, 0x04)
        a.b(0x18, 0x69, 0xC0).abs(0x9D, 0x030D)
        a.b(0xA5, 0x02, 0x29, 0xFE, 0x85, 0x02, 0xA5, 0x03, 0x29, 0xFE, 0x85, 0x03, 0xA9, 0x00, 0x85, 0x04)
        a.b(0xE6, 0x02, 0xE6, 0x03).abs(0x20, "ic_q").b(0xC6, 0x03).abs(0x20, "ic_q")      # BR, BL
        a.b(0xC6, 0x02, 0xE6, 0x03).abs(0x20, "ic_q").b(0xC6, 0x03).abs(0x20, "ic_q")      # TR, TL
        a.b(0xA5, 0x04).abs(0x9D, 0x030F).b(0xA9, 0xFF).abs(0x9D, 0x0310)
        a.b(0x8A, 0x18, 0x69, 0x0E).abs(0x8D, 0x0301).abs(0x4C, "ic_x")
        # ic_q: the square ($02 row, $03 column) into $04's next 2 bits: 0 ice, 3 water (2026-12-14, bug: water
        # beside the ice turned dark - its blue is palette 3), 2 else
        a.label("ic_q").abs(0x20, "ic_sq").b(0x06, 0x04, 0x06, 0x04, 0xA0, 0x00, 0xB1, 0x00, 0xC9, ICE_TILE)
        a.br(0xF0, "ic_qr").b(0xC9, WATER_TILE).br(0xD0, "ic_q2").b(0xA5, 0x04, 0x09, 0x01, 0x85, 0x04)
        a.label("ic_q2").b(0xA5, 0x04, 0x09, 0x02, 0x85, 0x04)
        a.label("ic_qr").b(0x60)
        # ic_sq: ($00) = PlayAreaTiles + 44 * column + 2 * row (Y lost)
        a.label("ic_sq").b(0xA9, play & 0xFF, 0x85, 0x00, 0xA9, play >> 8, 0x85, 0x01)
        a.b(0xA5, 0x02, 0x0A, 0x18, 0x65, 0x00, 0x85, 0x00).br(0x90, "ic_s1").b(0xE6, 0x01)
        a.label("ic_s1").b(0xA4, 0x03).br(0xF0, "ic_sr")
        a.label("ic_sl").b(0xA5, 0x00, 0x18, 0x69, 44, 0x85, 0x00).br(0x90, "ic_s2").b(0xE6, 0x01)
        a.label("ic_s2").b(0x88).br(0xD0, "ic_sl")
        a.label("ic_sr").b(0x60)
    if any(map(has, POWDERS)):          # (owner 2026-12-09) POTFX: a potion drunk; POTOFF: a room entered (Y kept)
        a.label("potfx")
        if has("power potion powder"):
            _owned(a, seed_relics, "power potion powder", "pf_x")
            for k, v in enumerate((0x20, POW_STUB[0] & 0xFF, POW_STUB[0] >> 8)):
                a.b(0xA9, v).abs(0x8D, DEAL_W + k)
        else:
            _owned(a, seed_relics, "defense potion powder", "pf_x")
            a.abs(0xAD, 0x0662).b(0x18, 0x69, 0x01).abs(0x8D, DEFRING)
            for k, v in enumerate((DEFRING & 0xFF, DEFRING >> 8)):
                a.b(0xA9, v).abs(0x8D, RING_LDY_W + 1 + k)
        a.label("pf_x").b(0x60)
        a.label("potoff")
        for k, v in enumerate(DEAL_W_BYTES if has("power potion powder") else RING_LDY_BYTES[1:]):
            a.b(0xA9, v).abs(0x8D, (DEAL_W if has("power potion powder") else RING_LDY_W + 1) + k)
        a.b(0x60)
    if has("heart retainer"):           # (owner 2026-12-09) HRET: the continue's hearts (Y kept)
        a.label("hret").abs(0xAD, 0x066F).b(0x29, 0xF0, 0x48)
        _owned(a, seed_relics, "heart retainer", "hr_n")
        a.b(0x68, 0x48, 0x4A, 0x4A, 0x4A, 0x4A, 0x85, 0x0A, 0x68, 0x05, 0x0A).br(0xD0, "hr_s")
        from . import hard as HD        # (Hardcore: as many as the containers when fewer than 3, its own rule)
        if HD.HARD["core"]:
            a.label("hr_n").abs(0xAD, 0x066F).b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x03).br(0x90, "hr_k").b(0xA9, 0x02)
            a.label("hr_k").b(0x85, 0x0A, 0x68, 0x05, 0x0A)
        else:
            a.label("hr_n").b(0x68, 0x09, 0x02)
        a.label("hr_s").abs(0x8D, 0x066F).b(0x60)
    # DIED (FN_DIED: HandleMonsterDied's INC WorldKillCount, X the monster, the argument; Y the weapon's slot, kept):
    # the Vampiric Boomerang's (Y $0F, the boomerang) quarter heart; the Ghost Farmer Charm's: a Ghini ($21, its
    # ghosts $22) the help drop's ten, a blue rupee
    a.label("died").abs(0x8C, SAVY)
    if has("vampiric boomerang"):
        a.b(0xC0, 0x0F).br(0xD0, "dd_v")
        _owned(a, seed_relics, "vampiric boomerang", "dd_v")
        a.b(0xA2, FN_HEAL).abs(0x20, GATE)
        a.label("dd_v")
    if has("ghost farmer charm"):
        _owned(a, seed_relics, "ghost farmer charm", "dd_g")
        a.b(0xBA).abs(0xBC, 0x0106).abs(0xB9, 0x034F).b(0xC9, 0x21).br(0xF0, "dd_gh").b(0xC9, 0x22).br(0xD0, "dd_g")
        a.label("dd_gh").b(0xA9, 0x0A, 0x85, 0x50, 0xA9, 0x00, 0x85, 0x51)
        a.label("dd_g")
    a.abs(0xAC, SAVY).b(0x60)
    # POUCH (FN_POUCH, from gambit.hard's TAKEALL: the argument a potion, $1F blue / $20 red): owned, it adds
    # (at most 4), RES 1 (TakeItem left); else RES 0 (the game's)
    a.label("pouch")
    if has("pouch of extra potions"):
        _owned(a, seed_relics, "pouch of extra potions", "po_n")
        a.b(0xBA).abs(0xBD, 0x0106).b(0x38, 0xE9, 0x1E, 0x18).abs(0x6D, POTION).b(0xC9, 0x05).br(0x90, "po_s")
        a.b(0xA9, 0x04)
        a.label("po_s").abs(0x8D, POTION).b(0xA9, 0x01).abs(0x8D, RES).abs(0x4C, "pfix")
    a.label("po_n").b(0xA9, 0x00).abs(0x8D, RES).b(0x60)
    # PFIX (FN_PFIX: the potion's count changed, or bank 1's copy made again): 3 the orange potion, 4 the white one
    # (their tile and palette in WRAM); else, and in a cave (its wares: the game's potions), the game's (X lost)
    a.label("pfix")
    if has("pouch of extra potions"):
        pfix_code(a, "pf")
    else:
        a.b(0x60)
    # CHARM (FN_CHARM, gambit.enemies2's HARM: Link hurt, ESLOT the attacker): a shot ($53 and up) with the Explosive
    # Charm owned: one of Link's bomb slots (empty, or a fire) blasting where he stands (state $13: never him)
    # PART (FN_PART, TOV's: the screen off): the potion's picture (sprite patterns $40-$41) straight to the PPU
    a.label("part")
    if has("pouch of extra potions"):
        a.abs(0x20, "partsel").b(0xA5, 0xFF, 0x29, 0x7A).abs(0x8D, 0x2000).abs(0xAD, 0x2002)
        a.b(0xA9, 0x04).abs(0x8D, 0x2006).b(0xA9, 0x00).abs(0x8D, 0x2006)
        a.label("pa_c").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8, 0xC0, 0x20).br(0xD0, "pa_c")
        a.b(0x60)
        # PARTSEL: X the class (0 below 3; 1 at 3; 2 at 4: its palette offset), [00] / [01] its picture (in a cave,
        # the game's: its wares are the game's potions), Y 0
        a.label("partsel").b(0xA2, 0x00).abs(0xAD, POTION).b(0xC9, 0x03).br(0x90, "ps_s").br(0xF0, "ps_3").b(0xE8)
        a.label("ps_3").b(0xE8)
        a.label("ps_s").b(0x8A, 0xA4, 0x12, 0xC0, 0x0B).br(0xF0, "ps_c").b(0xC0, 0x0C).br(0xD0, "ps_p")
        a.label("ps_c").b(0xA9, 0x00)
        a.label("ps_p").b(0xA8).abs(0xB9, "plo").b(0x85, 0x00).abs(0xB9, "phi").b(0x85, 0x01, 0xA0, 0x00, 0x60)
        a.label("plo").out += [("lo", "pot0"), ("lo", "pot1"), ("lo", "pot2")]
        a.label("phi").out += [("hi", "pot0"), ("hi", "pot1"), ("hi", "pot2")]
        a.label("poff").b(0x00, 0xFF, 0xFD)
        for k in range(3):
            a.label(f"pot{k}").b(*POT_ART[k])
    else:
        a.b(0x60)
    a.label("charm")
    if has("explosive charm"):
        a.abs(0xAE, ESLOT).abs(0xBD, 0x034F).b(0xC9, 0x53).br(0x90, "ch_r")
        _owned(a, seed_relics, "explosive charm", "ch_r")
        a.b(0xA0, 0x10).abs(0xB9, 0x00AC).br(0xF0, "ch_go").b(0xC9, 0x20).br(0xB0, "ch_go")
        a.b(0xC8).abs(0xB9, 0x00AC).br(0xF0, "ch_go").b(0xC9, 0x20).br(0x90, "ch_r")
        a.label("ch_go").b(0xA5, 0x70).abs(0x99, 0x0070).b(0xA5, 0x84).abs(0x99, 0x0084)
        a.b(0xA9, 0x13).abs(0x99, 0x00AC).b(0xA9, 0x18).abs(0x99, 0x0028).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.label("ch_r").b(0x60)
    # CYCLE (FN_CYCLE: WorldKillCycle back to 0): the Bomb Bag of Replenishment's bomb (to the most)
    a.label("cycle")
    if has("bomb bag of replenishment"):
        _owned(a, seed_relics, "bomb bag of replenishment", "cy_r")
        a.abs(0xAD, 0x0658).abs(0xCD, 0x067C).br(0xB0, "cy_r").abs(0xEE, 0x0658)
    a.label("cy_r").b(0x60)
    # BDET (FN_BDET: one of Link's bombs blasts, ESLOT it): the Bomb Emblem's - Link within $18 of it on both axes,
    # not invincible: 8 hearts (4 with the Amulet of Blast Protection), shoved from it
    a.label("bdet")
    if has("bomb emblem"):
        _owned(a, seed_relics, "bomb emblem", "bd_r")
        a.abs(0xAD, INVINCIBLE).br(0xD0, "bd_r").abs(0xAE, ESLOT)
        a.b(0xA5, 0x70, 0x38, 0xF5, 0x70).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "bd_r")
        a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "bd_r")
        a.b(0xA0, EMBLEM_HURT)
        if has("amulet of blast protection"):
            _owned(a, seed_relics, "amulet of blast protection", "bd_h")
            a.b(0xA0, EMBLEM_HURT // 2)
        a.label("bd_h").b(0x84, 0x0D, 0xA9, 0x00, 0x85, 0x0E, 0x85, 0x00).abs(0x20, SHOVE).abs(0x20, LINK_HARMED)
        a.label("bd_r").b(0x60)
        a.label("babs").br(0xB0, "ba_r").b(0x49, 0xFF, 0x69, 0x01)
        a.label("ba_r").b(0x60)
    else:
        a.b(0x60)
    # LVDRAW (FN_LVDRAW, gambit.leveling's: a room or screen loaded, a heart container from XP): "LV-N  A-N" added
    # to the end of the tile buffer, over -LIFE-: the level enemies see + 1 (1-16), the attack (the sword's damage (its WRAM
    # entry / 16: 1, 2, 4, one more with the Sword Emblem; 0 without a sword); X kept: the gate's
    from . import scaling as SC
    from .enemies2 import LVT, SWORD, RING, HEARTS
    from .statscreen import LVS          # (owner 2026-12-10: the stats card's level, the last one shown)
    a.label("lvdraw").abs(0x20, "lvl").b(0x18, 0x69, 0x01).abs(0x8D, LVT).abs(0x8D, LVS)
    a.abs(0xAE, BUF - 1)
    for k, v in enumerate((LV_PPU >> 8, LV_PPU & 0xFF, 0x09, 0x15, 0x1F, 0x62)):      # L, V, -
        a.b(0xA9, v).abs(0x9D, BUF + k)
    for k, v in enumerate((0x24, 0x0A, 0x62)):                                        # a blank, A, -
        a.b(0xA9, v).abs(0x9D, BUF + 8 + k)
    a.b(0xA0, 0x00).abs(0xAD, LVT)
    a.label("lv_t").b(0xC9, 0x0A).br(0x90, "lv_o").b(0xE9, 0x0A, 0xC8).br(0xD0, "lv_t")
    a.label("lv_o").b(0xC0, 0x00).br(0xF0, "lv_1")
    a.abs(0x9D, BUF + 7).b(0x98).abs(0x9D, BUF + 6).br(0xD0, "lv_s")     # two digits
    a.label("lv_1").abs(0x9D, BUF + 6).b(0xA9, 0x24).abs(0x9D, BUF + 7)  # one, a blank
    a.label("lv_s").abs(0xAC, SWORD).br(0xF0, "lv_w").abs(0xB9, SWORD_DAMAGE - 1).b(0x4A, 0x4A, 0x4A, 0x4A, 0xA8)
    a.label("lv_w").b(0x98).abs(0x9D, BUF + 11)
    a.label("lv_e").b(0x8A, 0x18, 0x69, 0x0C, 0xAA, 0xA9, 0xFF).abs(0x9D, BUF).abs(0x8E, BUF - 1).b(0x60)
    SC.lvl_code(a, LVT, SWORD, RING, HEARTS)
    if has("fire bracelet"):
        # BEND (FN_BEND, the fixed bank's sword beam blocked, X lost: $0E's): the Fire Bracelet owned, the book's
        # flame at the beam (as $F3DE makes it: the candle's flame, its once a screen let be, Link's state kept;
        # one in a slot $10-$11, then still where the beam is); its spread as the game's; X back $0E
        a.label("bend").b(0xA2, 0x0E).abs(0xAD, BSTONE).b(0x29, FB_BIT).br(0xF0, "be_x")
        a.b(0xA5, 0xAC, 0x48).abs(0xAD, CANDLE_USED).b(0x48, 0xA9, 0x00).abs(0x8D, CANDLE_USED).abs(0x20, MAKE_FIRE)
        a.b(0x68).abs(0x8D, CANDLE_USED).b(0x68, 0x85, 0xAC)
        a.b(0xB5, 0xAC, 0xC9, 0x21).br(0xD0, "be_r").b(0xF6, 0xAC)
        a.b(0xA5, 0x70 + 0x0E, 0x95, 0x70, 0xA5, 0x84 + 0x0E, 0x95, 0x84, 0xA5, 0x98 + 0x0E, 0x95, 0x98, 0xA9, 0x4F, 0x95, 0x28)
        a.label("be_r").b(0xA2, 0x0E)
        a.label("be_x").b(0xF6, 0xAC, 0xA9, 0xFE, 0x95, 0x98, 0x60)
    for f in set(fl):
        a.labels[f + "_1"] = a.labels[f] - 1
    return a


def pfix_code(a: Asm, p: str) -> None:
    """(bank 9) The potion's palette and picture by its count: 3 orange (palette 2), 4 white (palette 1), else (and
    in a cave: its wares are the game's potions) the game's; the picture into the tile buffer when it is empty this
    frame (else TOV's PART brings it) (X, Y lost)."""
    a.abs(0x20, "partsel").b(0xBD, 0x00, 0x00)
    a.out[-2:] = [("lo", "poff"), ("hi", "poff")]
    a.abs(0x8D, POT_OFF)
    a.b(0xA5, 0x14).br(0xD0, p + "_r").abs(0xAE, BUF - 1).b(0xE0, BUF_ROOM).br(0xB0, p + "_r")
    a.b(0xA9, 0x04).abs(0x9D, BUF).b(0xA9, 0x00).abs(0x9D, BUF + 1).b(0xA9, 0x20).abs(0x9D, BUF + 2)
    a.label(p + "_c").b(0xB1, 0x00).abs(0x9D, BUF + 3).b(0xE8, 0xC8, 0xC0, 0x20).br(0xD0, p + "_c")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 3).b(0x8A, 0x18, 0x69, 0x03).abs(0x8D, BUF - 1)
    a.label(p + "_r").b(0x60)


def potion_rows(rom, swap) -> list:
    """The game's potion (sprite tiles $40 / $41) with two of its colors swapped."""
    from .bombup import SPR, _rows
    rows = _rows(rom[SPR + 16 * 0x40:SPR + 16 * 0x41]) + _rows(rom[SPR + 16 * 0x41:SPR + 16 * 0x42])
    return ["".join(swap.get(c, c) for c in r) for r in rows]


def _six(rom: bytearray, seed_relics) -> None:
    """(owner 2026-12-06, 0.217) The six's hooks (bank 9: install's)."""
    from .enemies2 import ESLOT, REGIONS4
    has = lambda n: n in seed_relics
    # HandleMonsterDied's INC WorldKillCount (bank 1, run from WRAM): JSR VAMP (bank 1's free $B751, WRAM $7EE1): the
    # INC, then DIED through the gate (X the monster: the argument, back)
    if has("vampiric boomerang") or has("ghost farmer charm"):
        R.expect(rom, R.off(1, KILL_WRAM + 0x3870), bytes.fromhex("ee2706"), "HandleMonsterDied's INC WorldKillCount")
        v = bytes([0xEE, 0x27, 0x06, 0x8A, 0xA2, FN_DIED, 0x20, GATE & 0xFF, GATE >> 8, 0xAA, 0x60])
        R.expect(rom, R.off(1, VAMP), b"\xFF" * len(v), "bank 1's free room ($B751, copied to WRAM)")
        rom[R.off(1, VAMP):R.off(1, VAMP) + len(v)] = v
        w = VAMP - 0x3870
        rom[R.off(1, KILL_WRAM + 0x3870):R.off(1, KILL_WRAM + 0x3870) + 3] = bytes([0x20, w & 0xFF, w >> 8])
    if has("pouch of extra potions") or set(POWDERS) & set(seed_relics):
        # WieldPotion's DEC Potion (bank 5): DRINK - the DEC, then PFIX (the Pouch) and POTFX (a powder, owner
        # 2026-12-09) through the gate (X kept)
        d = Asm(space.next_free(rom, "bank5b"))
        d.abs(0xCE, POTION).b(0x8A, 0x48)
        if has("pouch of extra potions"):
            d.b(0xA2, FN_PFIX).abs(0x20, GATE)
        if set(POWDERS) & set(seed_relics):
            d.b(0xA2, FN_POTFX).abs(0x20, GATE)
        d.b(0x68, 0xAA, 0x60)
        assert space.alloc(rom, "bank5b", d.bytes()) == d.org
        b5 = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
        i = b5.find(POT_DRINK)
        assert i >= 0 and b5.find(POT_DRINK, i + 1) < 0, "WieldPotion's DEC Potion"
        o = R.off(5, 0x8000 + i + 5)
        rom[o:o + 3] = bytes([0x20, d.org & 0xFF, d.org >> 8])
    if has("bomb bag of replenishment"):
        # (fixed) INC WorldKillCycle / LDA / CMP #10 / BNE / JSR WRAP (bank 4, in at the objects' update): 0, CYCLE
        def wrap(org):
            g = Asm(org)
            g.b(0xA9, 0x00).abs(0x8D, 0x052A).abs(0x8E, ESLOT).b(0xA2, FN_CYCLE).abs(0x20, GATE).abs(0xAE, ESLOT)
            return g.b(0x60)
        at = space.best_fit(rom, REGIONS4, {"w": wrap(0x8000).bytes()}, spare=("bank4",))["w"]
        rom[R.off(4, at):R.off(4, at) + len(wrap(at).bytes())] = wrap(at).bytes()
        R.expect(rom, R.off(7, CYCLE_AT), CYCLE_BYTES, "WorldKillCycle's step")
        rom[R.off(7, CYCLE_AT):R.off(7, CYCLE_AT) + 15] = bytes([0xEE, 0x2A, 0x05, 0xAD, 0x2A, 0x05, 0xC9, 0x0A, 0xD0,
                                                                  0x03, 0x20, at & 0xFF, at >> 8, 0xEA, 0xEA])
    if has("bomb emblem"):
        # (fixed, banks 5 and 2 in: the weapons' update, or the whirlwind's) DrawBombOrCloudNoFlashing: JMP BDRAW, its
        # own and DrawCloud's work, palette 2 with the emblem owned; the blast's sound: BLAST, the sound then BDET
        def stubs(org):
            g = Asm(org)
            g.label("bdraw").b(0xB5, 0xAC, 0x29, 0x0F, 0x38, 0xE9, 0x02, 0x85, 0x0C, 0xA0, 0x00, 0x84, 0x0F)
            _owned(g, seed_relics, "bomb emblem", "bp_1")
            g.b(0xA9, 0x02).br(0xD0, "bp_s")
            g.label("bp_1").b(0xA9, 0x01)
            g.label("bp_s").b(0x85, 0x04, 0x85, 0x05, 0xA0, 0x01).abs(0x4C, 0x7915)
            g.label("blast").b(0xA9, 0x10).abs(0x20, PLAY_EFFECT).abs(0x8E, ESLOT).b(0xA2, FN_BDET).abs(0x20, GATE)
            g.abs(0xAE, ESLOT).b(0x60)
            return g
        g = stubs(space.next_free(rom, "bombstubs"))
        assert space.alloc(rom, "bombstubs", g.bytes()) == g.org
        R.expect(rom, R.off(2, g.org), b"\xFF" * len(g.bytes()), "bank 2's free room (the Bomb Emblem's stubs)")
        rom[R.off(2, g.org):R.off(2, g.org) + len(g.bytes())] = g.bytes()
        R.expect(rom, R.off(7, CLOUD_AT), CLOUD_BYTES, "DrawBombOrCloudNoFlashing, DrawCloud")
        b = g.labels["bdraw"]
        rom[R.off(7, CLOUD_AT):R.off(7, CLOUD_AT) + 3] = bytes([0x4C, b & 0xFF, b >> 8])
        R.expect(rom, R.off(7, BLAST_AT), BLAST_BYTES, "UpdateBomb's blast sound")
        b = g.labels["blast"]
        rom[R.off(7, BLAST_AT):R.off(7, BLAST_AT) + 5] = bytes([0x20, b & 0xFF, b >> 8, 0xEA, 0xEA])


def install(rom: bytearray, rng=None, shops=(), enabled=True, bombs: int = 4, prize=None, gambit: bool = True,
            frost: bool = True) -> dict:
    """The gate in every switchable bank, bank 8's routines and the seed's relics, the hooks. Relics off (enabled
    False: the website's option): the gate, bank 8 and the flames' hook only (the red candle's 2, the undead), no
    relic shops (gambit.build places none), no relics' hooks: the book's fire, the submenu, the take as vanilla."""
    import random
    from .shrines import _alloc5
    rng = rng or random.Random(0)
    seed_relics = pick(rng, (() if gambit else ("ring of bargaining",)) + (() if frost else ("fire bracelet",))) \
        if enabled else [None] * NREL       # (owner 2026-12-08: the Fire Bracelet only with a frost boss)
    SEED[:] = seed_relics
    for b in BANKS:
        o = R.off(b, DRAW)
        blk = block(b)
        R.expect(rom, o, b"\xFF" * len(blk), f"bank {b}'s room after its reset stub")
        rom[o:o + len(blk)] = blk
    org = space.next_free(rom, "bank8")
    assert org == 0x8000, hex(org)
    prices = [price(rng, n) if n else 0 for n in seed_relics]
    SEED_PRICES[:] = prices
    book_level = 8 + rng.randrange(5)               # (owner 2026-12-03: 8-12)
    book_list = book_order(seed_relics, rng.random())
    from .overworld import candles_on
    a = routines(org, seed_relics, prices, shops, book_level, candles_on(rom), bombs, prize, book_list)
    assert space.alloc(rom, "bank8", a.bytes()) == org
    LABELS.clear()
    LABELS.update(a.labels)
    # (owner 2026-12-06, 0.217) TO9 (banks 8 and 9) and bank 9's routines; the six's FNs to TO9
    t9 = to9(TO9).bytes()
    for b in (8, 9):
        R.expect(rom, R.off(b, TO9), b"\xFF" * len(t9), f"bank {b}'s TO9 room")
        rom[R.off(b, TO9):R.off(b, TO9) + len(t9)] = t9
    R.expect(rom, R.off(5, BSTONE_CLR), BSTONE_CLR_BYTES, "the room load's clear of $010C")
    rom[R.off(5, BSTONE_CLR):R.off(5, BSTONE_CLR) + 3] = b"\xEA\xEA\xEA"
    POT_ART[:] = [picture(potion_rows(rom, sw)) for sw in ({}, {"1": "2", "2": "1"}, {"1": "3", "3": "1"})]
    if "power potion powder" in seed_relics:    # (owner 2026-12-09) POW (bank 1's $ADFA, copied to WRAM)
        R.expect(rom, R.off(1, FB_STUB), b"\xFF" * len(POW_BYTES), "bank 1's free room ($ADFA, copied to WRAM)")
        rom[R.off(1, FB_STUB):R.off(1, FB_STUB) + len(POW_BYTES)] = POW_BYTES
        assert FB_STUB - 0x3870 == POW_STUB[0]
    nine = bank9(seed_relics)
    assert space.alloc(rom, "bank9", nine.bytes()) == 0x8000
    for fn in FNS9 + tuple(f for f, n in ((FN_DOOM, "doomsday clock"), (FN_HRET, "heart retainer"), (FN_ICE, "frozen wand tip"),
                                          (FN_POTFX, POWDERS), (FN_POTOFF, POWDERS))
                           if (set(n) & set(seed_relics) if isinstance(n, tuple) else n in seed_relics)):
        rom[R.off(8, a.labels["flo"]) + fn] = (TO9 - 1) & 0xFF
        rom[R.off(8, a.labels["fhi"]) + fn] = (TO9 - 1) >> 8
    for fns, make in _EXT9.pop(id(rom), []):        # (gambit.hints and the like: bank 9)
        e = make(space.next_free(rom, "bank9"))
        assert space.alloc(rom, "bank9", e.bytes()) == e.org
        for fn, lab in fns.items():
            assert fn not in FNS9 and fn < FN_COUNT
            rom[R.off(8, a.labels["flo"]) + fn] = (TO9 - 1) & 0xFF
            rom[R.off(8, a.labels["fhi"]) + fn] = (TO9 - 1) >> 8
            rom[R.off(9, nine.labels["f9lo"]) + fn] = (e.labels[lab] - 1) & 0xFF
            rom[R.off(9, nine.labels["f9hi"]) + fn] = (e.labels[lab] - 1) >> 8
    from . import hard as HD
    pouch = "pouch of extra potions" in seed_relics
    if HD.HARD["on"] or "ring of bargaining" in seed_relics or pouch:
        ring = "ring of bargaining" in seed_relics

        def hmake(org):
            h = Asm(org)
            h.labels["take"] = LABELS["take"]
            HD.bank8(h, HD.HARD["on"], ring, pouch)
            return h
        _EXT.setdefault(id(rom), []).append(({HD.FN_EFF: "eff8", HD.FN_TAKEALL: "takeall"}, hmake))
    for fns, make in _EXT.pop(id(rom), []):         # (gambit.offers' and the like: their FNs in the dispatcher)
        e = make(space.next_free(rom, "bank8"))
        assert space.alloc(rom, "bank8", e.bytes()) == e.org
        for fn, lab in fns.items():
            assert a.labels.get("none") is not None and fn < FN_COUNT
            none = (a.labels["none"] - 1) & 0xFFFF            # (owner 2026-12-05: FN_BAT took $24, picture slot 0's
            cur = rom[R.off(8, a.labels["flo"]) + fn] | rom[R.off(8, a.labels["fhi"]) + fn] << 8   #  draw: never again)
            assert cur == none, (hex(fn), "already taken")
            at = e.labels[lab] - 1
            rom[R.off(8, a.labels["flo"]) + fn] = at & 0xFF
            rom[R.off(8, a.labels["fhi"]) + fn] = at >> 8
    # (always: the bomb upgrade, gambit.bombup, is drawn and taken through the gate)
    R.expect(rom, R.off(7, DRAW_HOOK), DRAW_BYTES, "the item draw's start")
    rom[R.off(7, DRAW_HOOK):R.off(7, DRAW_HOOK) + 4] = bytes([0x4C, DRAW & 0xFF, DRAW >> 8, 0xEA])
    # TakeItem ($7391, its copy in bank 1): a relic or a bomb upgrade (always: gambit.bombup) -> TAKE, and out of
    # TakeItem (its first part has run: the sound, Link holding it up); else on as before (gambit.shrines' check
    # first, when it is there)
    old = bytes(rom[TAKE_SRC:TAKE_SRC + 4])
    t = Asm(space.next_free(rom, "fixed"))
    from . import hard as HD
    from .enemies2 import RES
    takeall = HD.HARD["on"] or "ring of bargaining" in seed_relics or "pouch of extra potions" in seed_relics
    if takeall:                         # (gambit.hard, the Ring of Bargaining: every item to bank 8's TAKEALL; RES 1: a
                                        #  relic's, TakeItem left)
        t.b(0xA2, HD.FN_TAKEALL).abs(0x20, GATE).abs(0xAE, RES).br(0xD0, "out")
    else:
        t.b(0xC9, RELIC).br(0xB0, "rel")
    if old == bytes([0x20, 0x43, 0xFF, 0xEA]):         # (gambit.shrines' check at $FF43: owner 2026-12-31)
        t.abs(0x4C, 0xFF43)
    else:
        assert old == TAKE_BYTES, old.hex()
        t.b(0xAA).abs(0xBD, 0x72A4).b(0x60)
    if takeall:
        t.label("out").b(0x68, 0x68, 0x60)
    else:
        t.label("rel").b(0xA2, FN_TAKE).abs(0x20, GATE).b(0x68, 0x68, 0x60)
    tk = space.alloc(rom, "fixed", t.bytes())
    rom[TAKE_SRC:TAKE_SRC + 4] = bytes([0x20, tk & 0xFF, tk >> 8, 0xEA])
    if "ember hourglass" in seed_relics:    # (owner 2026-12-05) UpdateFireball's aim (its state 0's end, once a shot):
        from .enemies import AIM_AT, AIM_BYTES, BOMB     # then, owned, both its speeds halved (not a red bomb's)
        o = R.off(4, AIM_AT)
        prev = (rom[o + 1] | rom[o + 2] << 8) if rom[o] == 0x4C else None
        if prev is None:
            R.expect(rom, o, AIM_BYTES, "UpdateFireball's aim")
        f = Asm(space.next_free(rom, "bank4"))
        f.label("slow").abs(0x20, prev if prev is not None else "orig").abs(0xAD, EMBER).br(0xF0, "sl_r")
        f.abs(0xBD, 0x034F).b(0xC9, BOMB).br(0xF0, "sl_r").abs(0x5E, 0x041F).abs(0x5E, 0x0444)
        f.label("sl_r").b(0x60)
        if prev is None:
            f.label("orig").b(*AIM_BYTES)
        assert space.alloc(rom, "bank4", f.bytes()) == f.org
        rom[o:o + 3] = bytes([0x4C, f.org & 0xFF, f.org >> 8])
    _stones4(rom, seed_relics)
    _six(rom, seed_relics)
    if "regeneration stone" in seed_relics:     # (owner 2026-12-05) every room or screen entered (gambit.leveling's
        from .leveling import ROOM_HOOK                 # room hook, at a scroll's start, mode 6, only: the
                                                        # overworld's runs it in modes 4 and 5 too): a quarter heart
        o = R.off(5, ROOM_HOOK)
        assert rom[o] == 0x20, hex(rom[o])
        old_room = rom[o + 1] | rom[o + 2] << 8

        def regen(org):
            g = Asm(org)
            g.abs(0x20, old_room).abs(0xAD, REGEN).br(0xF0, "rg_r").b(0xA5, 0x12, 0xC9, 0x06).br(0xD0, "rg_r")
            g.b(0x8A, 0x48, 0xA2, FN_HEAL).abs(0x20, GATE)
            g.b(0x68, 0xAA)
            g.label("rg_r").b(0x60)
            return g
        rg = _alloc5(rom, regen).org
        rom[o + 1:o + 3] = bytes([rg & 0xFF, rg >> 8])
    if "gem of haste" in seed_relics:   # (owner 2026-12-04) InitLinkSpeed's $60: with the gem, $60 + rupees / 2 (ZORA's)
        def haste(org):
            g = Asm(org)
            g.abs(0xAD, HASTE).br(0xF0, "h_n").abs(0xAD, 0x066D).b(0x4A, 0x18, 0x69, 0x60, 0x85, 0x00, 0x60)
            g.label("h_n").b(0xA9, 0x60, 0x85, 0x00, 0x60)
            return g
        hs = _alloc5(rom, haste).org
        R.expect(rom, R.off(5, SPEED_AT), SPEED_BYTES, "InitLinkSpeed's $60")
        rom[R.off(5, SPEED_AT):R.off(5, SPEED_AT) + 4] = bytes([0x20, hs & 0xFF, hs >> 8, 0xEA])
    if not enabled:
        j = Asm(space.next_free(rom, "bank4"))
        j.label("fire").abs(0x8E, TMPX).b(0x8A, 0xA2, FN_FIRE).abs(0x20, GATE).abs(0xAE, TMPX)
        j.b(0xA4, 0x00).abs(0x4C, 0x7C16)
        assert space.alloc(rom, "bank4", j.bytes()) == j.org
        R.expect(rom, R.off(1, FIRE_HOOK), FIRE_BYTES, "a bomb's or a flame's hit")
        rom[R.off(1, FIRE_HOOK):R.off(1, FIRE_HOOK) + 3] = bytes([0x20, j.org & 0xFF, j.org >> 8])
        return dict(labels=a.labels, relics=seed_relics, prices=prices, size=len(a.bytes()), book_level=book_level)
    if len(shops) > BOOK_I:                         # (the book old man's cave there)
        _book_words(rom, book_level, (a.labels["flo"], a.labels["fhi"]))
    R.expect(rom, R.off(7, TOV_HOOK), TOV_BYTES, "TurnOffVideo")
    rom[R.off(7, TOV_HOOK):R.off(7, TOV_HOOK) + 8] = bytes([0xA9, 0x00, 0x8D, 0x01, 0x20, 0x4C, TOV & 0xFF, TOV >> 8])

    def stubs(org5):
        s = Asm(org5)
        s.label("row").b(0xA9, 0x04, 0xA2, FN_PIC1).abs(0x4C, GATE)
        s.label("close").b(0xA9, 0x00, 0xA2, FN_PIC1).abs(0x20, GATE).abs(0x4C, CLOSING)
        return s
    def stubs2(org5):
        s = Asm(org5)                   # (owner 2026-12-09: apart from stubs - bank 5's room comes in small pieces)
        # (a bomb's blast by a wall: BOMB says the door's type, as bank 5's $A3F6 would, Bombsmith's and X-ray
        # Glasses' changes made)
        s.label("bmb").abs(0x8E, TMPX).b(0xA2, FN_BOMB).abs(0x20, GATE).abs(0xAE, TMPX).b(0x60)
        # (X-ray Glasses: a room change's step)
        s.label("xs").b(0xE6, 0x13, 0xA2, FN_XRAY).abs(0x4C, GATE)
        s.label("x4").abs(0x8D, 0x051F).abs(0x8E, TMPX).b(0xA2, FN_XRAY4).abs(0x20, GATE)
        if set(POWDERS) & set(seed_relics):     # (owner 2026-12-09: a room entered: the powders off)
            s.b(0xA2, FN_POTOFF).abs(0x20, GATE)
        s.abs(0xAE, TMPX).b(0x60)
        return s
    def rodstubs(org5):
        # (the Divining Rod: the wand in the hand, its palette bit RODPAL; its stab makes no shot)
        s = Asm(org5)
        s.label("rpal").abs(0x0D, RODPAL).abs(0x4C, 0xF7F2)
        s.label("rshot").b(0xE0, 0x12).br(0xF0, "rs_w").b(0x68, 0x68).abs(0x4C, 0xF85A)
        s.label("rs_w").abs(0xAD, RODPAL).br(0xD0, "rs_go").b(0x68, 0x68)
        s.label("rs_go").b(0x60)
        return s
    s1, s = _alloc5(rom, stubs), _alloc5(rom, stubs2)
    s.labels.update({k: v for k, v in s1.labels.items() if k in ("row", "close")})
    # (owner 2026-12-05, 0.211) the fixed bank's weapon code runs with bank 5 in, or bank 2 (the mode dispatcher's,
    # $EB30) while the whirlwind carries Link: a swing as it took him jumped into bank 2's empty room and the game
    # froze. So the stubs are written in both banks, at the same address
    rs = rodstubs(space.REGIONS["rodstubs"][1])         # (its own 23 bytes, bank 5's $AFE9: bank 2's is free too)
    assert space.alloc(rom, "rodstubs", rs.bytes()) == rs.org
    R.expect(rom, R.off(2, rs.org), b"\xFF" * len(rs.bytes()), "bank 2's free room (the Divining Rod's stubs)")
    rom[R.off(2, rs.org):R.off(2, rs.org) + len(rs.bytes())] = rs.bytes()
    j = Asm(space.next_free(rom, "bank4"))
    jam, skull = "statue jammer" in seed_relics, "skull ring" in seed_relics   # (owner 2026-12-11: 18 relics - their
    if jam:                                                                     #  stubs only in their seeds: bank 4)
        j.label("jam").abs(0x8E, TMPX).b(0xA9, 0x55, 0xA2, FN_JAM).abs(0x20, GATE).abs(0xAE, TMPX)
        j.b(0xC9, 0x55).br(0xD0, "jm_o").abs(0x4C, 0x82AF)
        j.label("jm_o").b(0x60)
    j.label("fire").abs(0x8E, TMPX).b(0x8A, 0xA2, FN_FIRE).abs(0x20, GATE).abs(0xAE, TMPX)
    j.b(0xA4, 0x00, 0xC9, 0xFE).br(0xF0, "fi_g").abs(0x4C, 0x7C16)      # (Y: the weapon, kept in $00)
    j.label("fi_g").b(0xA9, 0x02).abs(0x8D, 0x0601).abs(0x20, 0x7C54).abs(0x4C, 0x800D)   # (bank 4's $A466)
    # (Skull Ring: a bubble's touch; Z set: none)
    if skull:
        j.label("bubble").abs(0xAD, SKULL).br(0xD0, "bu_no").b(0xA5, 0x06).br(0xF0, "bu_r").abs(0xBD, 0x034F).b(0x60)
        j.label("bu_no").b(0xA9, 0x00)
        j.label("bu_r").b(0x60)
    assert space.alloc(rom, "bank4", j.bytes()) == j.org
    if "stone of the dueling wizard" in seed_relics:    # (owner 2026-12-08; only its seeds: bank 4's room)
        # WMASK (the Wizzrobe's mask each frame, before the game's own beam check, X): $F6, or $E6 without the
        # wand's bit when owned - and then the wand's stab (slot $12, WRAM's check; the game checks only the sword's)
        w = Asm(space.next_free(rom, "bank4"))
        w.label("wmask").abs(0xAD, BSTONE).b(0x29, STONE_BIT["stone of the dueling wizard"], 0x48, 0x49, 0xF6)
        w.abs(0x9D, 0x04B2).b(0x68).br(0xF0, "wm_r").b(0xA0, 0x12).abs(0x20, CHECK_STAB)
        w.label("wm_r").b(0x60)
        assert space.alloc(rom, "bank4", w.bytes()) == w.org
        R.expect(rom, R.off(4, WMASK_AT), WMASK_BYTES, "the Wizzrobe's mask")
        rom[R.off(4, WMASK_AT):R.off(4, WMASK_AT) + 5] = bytes([0x20, w.org & 0xFF, w.org >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(1, FIRE_HOOK), FIRE_BYTES, "a bomb's or a flame's hit")
    f = j.labels["fire"]
    rom[R.off(1, FIRE_HOOK):R.off(1, FIRE_HOOK) + 3] = bytes([0x20, f & 0xFF, f >> 8])
    if wdbl_on(seed_relics):            # (owner 2026-12-13) every weapon's hit: WDBL through the WRAM trampoline (TXA /
        from .enemies2 import WBEAM_TRAMP, WRAM_DELTA, WDBL_N      #  PHA / the gate / PLA / TAX / LDY $00 / LDA $04B2,X)
        at = WBEAM_TRAMP.get("at")
        assert at is not None, "gambit.enemies2.reserve_wbeam first"
        t = bytes([0x8A, 0x48, 0xA2, FN_WDBL, 0x20, GATE & 0xFF, GATE >> 8, 0x68, 0xAA, 0xA4, 0x00, 0xBD, 0xB2, 0x04, 0x60])
        assert len(t) == WDBL_N
        R.expect(rom, R.off(1, at), b"\xFF" * WDBL_N, "the WDBL trampoline's room")
        rom[R.off(1, at):R.off(1, at) + WDBL_N] = t
        w = at - WRAM_DELTA
        R.expect(rom, R.off(1, WDBL_HIT + 0x3870), WDBL_HIT_BYTES, "a weapon's hit: LDA $04B2,X")
        rom[R.off(1, WDBL_HIT + 0x3870):R.off(1, WDBL_HIT + 0x3870) + 3] = bytes([0x20, w & 0xFF, w >> 8])
    bb = R.off(4, BUBBLE_HIT)
    R.expect(rom, bb, BUBBLE_BYTES, "a bubble's touch")
    R.expect(rom, bb + 4, bytes([0xBD, 0x4F, 0x03]), "a bubble's touch")
    if skull:
        exit_ = BUBBLE_HIT + 4 + rom[bb + 3]
        bu = j.labels["bubble"]
        rom[bb:bb + 7] = bytes([0x20, bu & 0xFF, bu >> 8, 0xF0, (exit_ - (BUBBLE_HIT + 5)) & 0xFF, 0xEA, 0xEA])
    for at, old, new in ((ROD_PAL_HOOK, ROD_PAL_BYTES, bytes([0x4C, rs.labels["rpal"] & 0xFF, rs.labels["rpal"] >> 8, 0xEA, 0xEA])),
                         (ROD_SHOT_HOOK, ROD_SHOT_BYTES, bytes([0x20, rs.labels["rshot"] & 0xFF, rs.labels["rshot"] >> 8, 0xEA])),
                         (BOOM_HOOK, BOOM_BYTES, bytes([0xA2, FN_BOOM, 0x20, GATE & 0xFF, GATE >> 8]))):
        R.expect(rom, R.off(7, at), old, "the wand (Divining Rod, Boomstick)")
        rom[R.off(7, at):R.off(7, at) + len(new)] = new
    if "frozen wand tip" in seed_relics:    # (owner 2026-12-12: the shot's flight, bank 9's ICE)
        R.expect(rom, R.off(7, ICE_AT), ICE_BYTES, "the shot's flight")
        rom[R.off(7, ICE_AT):R.off(7, ICE_AT) + 5] = bytes([0xA2, FN_ICE, 0x20, GATE & 0xFF, GATE >> 8])
    if "doomsday clock" in seed_relics:     # (owner 2026-12-09: the clock's frame step, bank 9's DOOM)
        R.expect(rom, R.off(7, CLOCK_AT), CLOCK_BYTES, "the play frame's clock step")
        rom[R.off(7, CLOCK_AT):R.off(7, CLOCK_AT) + 14] = bytes([0xAD, 0x6C, 0x06, 0xF0, 0x05, 0xA2, FN_DOOM, 0x20,
                                                                 GATE & 0xFF, GATE >> 8]) + b"\xEA" * 4
    if "heart retainer" in seed_relics:     # (owner 2026-12-09: the continue's hearts, bank 9's HRET)
        b5 = R.off(5, 0x8000)
        c = rom.find(CONT_BYTES, b5, b5 + 0x4000)
        assert c > 0 and rom.find(CONT_BYTES, c + 1, b5 + 0x4000) < 0, "the continue's hearts"
        rom[c:c + 10] = bytes([0xA2, FN_HRET, 0x20, GATE & 0xFF, GATE >> 8]) + b"\xEA" * 5
    if "fire bracelet" in seed_relics:      # (owner 2026-12-08: the sword beam's flame; Link's flames never his harm)
        R.expect(rom, R.off(7, BEAM_END), BEAM_END_BYTES, "the sword beam blocked")
        rom[R.off(7, BEAM_END):R.off(7, BEAM_END) + 5] = bytes([0xA2, FN_BEND, 0x4C, GATE & 0xFF, GATE >> 8])
        ft = bytes([0xAD, BSTONE & 0xFF, BSTONE >> 8, 0x29, FB_BIT, 0x0D, 0xF0, 0x04, 0x60])   # (the flames' update
        R.expect(rom, R.off(1, FB_STUB), b"\xFF" * len(ft), "bank 1's free room ($ADFA, copied to WRAM)")
        rom[R.off(1, FB_STUB):R.off(1, FB_STUB) + len(ft)] = ft     # runs with bank 4, 5 or 2 in: WRAM's copy)
        R.expect(rom, R.off(7, FB_TOUCH), FB_TOUCH_BYTES, "Link's flame's touch")
        w = FB_STUB - 0x3870
        rom[R.off(7, FB_TOUCH):R.off(7, FB_TOUCH) + 3] = bytes([0x20, w & 0xFF, w >> 8])
    R.expect(rom, R.off(4, STATUE_HOOK), STATUE_BYTES, "a statue's fireball")
    if jam:
        jm = j.labels["jam"]
        rom[R.off(4, STATUE_HOOK):R.off(4, STATUE_HOOK) + 5] = bytes([0x20, jm & 0xFF, jm >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(5, ROOM4_HOOK), bytes.fromhex("8d1f0560"), "mode 4's last step")
    rom[R.off(5, ROOM4_HOOK):R.off(5, ROOM4_HOOK) + 3] = bytes([0x4C, s.labels["x4"] & 0xFF, s.labels["x4"] >> 8])
    xh = xray_hook(rom)
    rom[R.off(5, xh):R.off(5, xh) + 3] = bytes([0x4C, s.labels["xs"] & 0xFF, s.labels["xs"] >> 8])
    R.expect(rom, R.off(7, BOMB_HOOK), bytes([0x20, DOOR_TYPE & 0xFF, DOOR_TYPE >> 8]), "the bomb's door check")
    rom[R.off(7, BOMB_HOOK) + 1:R.off(7, BOMB_HOOK) + 3] = bytes([s.labels["bmb"] & 0xFF, s.labels["bmb"] >> 8])
    R.expect(rom, R.off(5, ROW_HOOK), ROW_BYTES, "the submenu's blank row record")
    rom[R.off(5, ROW_HOOK):R.off(5, ROW_HOOK) + 5] = bytes([0x20, s.labels["row"] & 0xFF, s.labels["row"] >> 8,
                                                            0xEA, 0xEA])
    for e in CLOSE_ENTRIES:
        R.expect(rom, R.off(5, e), bytes([CLOSING & 0xFF, CLOSING >> 8]), "the submenu's closing step")
        rom[R.off(5, e):R.off(5, e) + 2] = bytes([s.labels["close"] & 0xFF, s.labels["close"] >> 8])
    return dict(labels=a.labels, relics=seed_relics, prices=prices, size=len(a.bytes()), book_level=book_level)
