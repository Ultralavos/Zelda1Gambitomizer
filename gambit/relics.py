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

Save state (with the file: unused inventory bytes, cleared for a new file by the game): 2 bits a relic, relic i in
STATE[i >> 2] bits 2*(i & 3): 0 in its line, 1 gone (seen), 2 owned, 3 a shop's ware. STATE[4] ($067A) bits 0-2:
per tier, the shop of its lower-numbered ware (0 the first shop); bits 3-4: shop 1, 2 closed."""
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
# save (the inventory's unused bytes; gambit.ram)
STATE = (0x0669, 0x066A, 0x0678, 0x0679, 0x067A)
OWNED = 2
TIERS, PER_TIER = 3, 5
NREL = TIERS * PER_TIER
BLANK = NREL                            # the blank picture's index (an empty RELICS box place)
FN_BOMB, FN_JAM = 7, 8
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
}
BOMB_HOOK = 0xF99F                      # (fixed bank) a bomb's blast by a wall: JSR $A3F6 (bank 5: the door's type)
DOOR_TYPE = 0xA3F6
BOMB_HOLE, LOCKED, LOCKED2 = 4, 5, 6
SWORD_DAMAGE, SWORD_BASE = 0x7D26, (0x10, 0x20, 0x40)   # WRAM: the swords' damage (bank 1's copy: $B596)
BOX_ROW0 = 14                           # the item screen's RELICS box: nametable rows 14-17, left of the B box
BANKS = [b for b in range(R.BANKS - 1) if b != 7]
FN_TOV, FN_PIC1, FN_SHOP, FN_TAKE, FN_RSHOP = 1, 2, 3, 4, 5
WARE, GONE = 3, 1
VISITED = (0x08, 0x10)                  # STATE[4]: shop 1, 2 has locked its wares
TAKE_SRC, TAKE_BYTES = 0x6C11, bytes.fromhex("aabda472")   # (file) bank 1's copy of TakeItem's $7391: TAX / LDA $72A4,X
SHOP_QUOTE = 0x0E                       # shop A's words (gambit.offers.SHOP_QUOTES[0]): YOU CAN ONLY BUY ONE.
SHOP_DEST = 0x1D                        # a relic shop's destination: shop A's cave (its keeper, its take memory)
POTION_SHOP = 0x1A
PREREQ = {None: (0x57, 0), "sword": (0x57, 1), "bombs": (0x58, 1), "boomerang": (0x74, 1)}   # (page $06 byte, at least)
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
    # (2026-12-03) a statue crossed out
    "statue jammer": ['..111...', '.11111..', '.1.1.1..', '2111112.', '.21112..', '.12121..', '1112111.', '1121211.', '.21112..', '2111112.', '.11111..', '.11111..', '1111111.', '........', '........', '........'],
    # (2026-12-03) +1 over a boomerang
    "boomerang mastery": [".3...3..", "333.33..", ".3...3..", ".....3..", "....333.", "........", ".22222..", ".2...22.",
                          ".2....2.", ".2......", ".2......", ".2......", "........", "........", "........", "........"],
}
# name: (tier 1-3, base price, sprite palette, what Link needs before it is offered)
CATALOG = {
    "key hoarder": (1, 50, 2, None),
    "sword mastery": (2, 125, 1, "sword"),
    "bombsmith": (3, 200, 2, "bombs"),
    "statue jammer": (1, 40, 2, None),              # (Legend of Link's)
    "boomerang mastery": (2, 110, 2, "boomerang"),  # (Legend of Link's: either boomerang)
}
# what each does (owner 2026-12-03; the effects come in their own steps)
EFFECTS = {
    "key hoarder": "each small key Link picks up counts as two",
    "sword mastery": "sword hits deal +1 damage",
    "bombsmith": "a bomb blast opens a locked door",
    "statue jammer": "the statues never fire",
    "boomerang mastery": "boomerang hits deal +1 damage (they hurt as well as stun)",
}


def picture(rows) -> bytes:
    assert len(rows) == 16 and all(len(r) == 8 for r in rows)

    def tile(rs):
        v = [[0 if c == "." else int(c) for c in r] for r in rs]
        lo = bytes(sum((p & 1) << (7 - x) for x, p in enumerate(r)) for r in v)
        hi = bytes(sum(((p >> 1) & 1) << (7 - x) for x, p in enumerate(r)) for r in v)
        return lo + hi
    return tile(rows[:8]) + tile(rows[8:])


def pick(rng) -> list:
    """The seed's relics: index i = 5 * (tier - 1) + its place in the tier's line; None where the tier runs out."""
    out = [None] * NREL
    for t in range(1, TIERS + 1):
        names = sorted(n for n, c in CATALOG.items() if c[0] == t)
        rng.shuffle(names)
        for k, n in enumerate(names[:PER_TIER]):
            out[PER_TIER * (t - 1) + k] = n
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


def box_record(r) -> bytes:
    col, tiles = BOX[r]
    at = 0x2800 + 32 * (BOX_ROW0 + r) + col
    return bytes([at >> 8, at & 0xFF, len(tiles)] + tiles)


# ---- bank 8 --------------------------------------------------------------------------------------------------------
def routines(org: int, seed_relics, prices=None, shops=()) -> Asm:
    a = Asm(org)
    a.label("dispatch").abs(0xBD, "fhi").b(0x48).abs(0xBD, "flo").b(0x48, 0x60)
    fns = {FN_TOV: "tov", FN_PIC1: "pic1", FN_SHOP: "shop", FN_TAKE: "take", FN_RSHOP: "rshop", FN_BOMB: "bomb", FN_JAM: "jam", **{RELIC + k: "draw" for k in range(SLOTS)}}
    names = [fns.get(i, "none") for i in range(0x40)]
    a.label("flo").out += [("lo", f + "_1") for f in names]
    a.label("fhi").out += [("hi", f + "_1") for f in names]
    a.label("none").b(0x60)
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
    a.label("state").b(0x98, 0x29, 0x03).abs(0x8D, TMPS).b(0x98, 0x4A, 0x4A, 0xAA, 0xE0, 0x02).br(0xB0, "s_hi")
    a.abs(0xBD, STATE[0]).br(0x90, "s_got")
    a.label("s_hi").abs(0xBD, STATE[2] - 2)
    a.label("s_got").abs(0xAE, TMPS).br(0xF0, "s_done")
    a.label("s_sh").b(0x4A, 0x4A, 0xCA).br(0xD0, "s_sh")
    a.label("s_done").b(0x29, 0x03, 0x60)
    # want: Y = slot k -> A = the relic it should hold, $FF none, $FE as it is (Y kept, X lost)
    a.label("want").b(0xA5, SUBMENU).br(0xF0, "w_off").b(0xC9, CLOSING_STEP).br(0xB0, "w_off")
    a.b(0xC0, 0x03).br(0xB0, "w_keep")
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
    a.label("tov").abs(0x20, "sword").b(0xBA)          # (bank 1's copy into WRAM comes with a level's load).abs(0xBD, 0x0103).b(0xC9, 0x03).br(0xD0, "t_go")
    a.b(0xA2, SLOTS - 1)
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
    a.label("t_end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00).abs(0xAC, SAVY).b(0x60)
    # pic1: argument = where in the tile buffer (0: after what it holds): one slot not as wanted, as a record there
    a.label("pic1").b(0xBA).abs(0xBD, 0x0104).b(0xAA)
    a.label("pic1x").b(0xE0, 0x00).br(0xD0, "p_box").b(0xA5, 0x14).br(0xD0, "p_no")   # ($14: another record this frame)
    a.abs(0xAE, BUF - 1).b(0xE0, BUF_ROOM).br(0x90, "p_go")
    a.label("p_no").b(0x60)             # (0: after what the buffer holds ($0301: its length), if there is room)
    # (the submenu's row: the blank row just put in the buffer is a RELICS box row: the box's part of it after)
    a.label("p_box").abs(0xAD, BUF).b(0x29, 0x03, 0x0A, 0x0A, 0x0A).abs(0x8D, TMPS)
    a.abs(0xAD, BUF + 1).b(0x4A, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x0D, TMPS).b(0x38, 0xE9, BOX_ROW0, 0xC9, len(BOX))
    a.br(0xB0, "p_go").b(0xA8).abs(0xB9, "boxoff1").abs(0x8D, TMPS).abs(0xB9, "boxoff").b(0xA8)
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
    _shop_take(a)
    # SWORD (each TurnOffVideo: after bank 1's WRAM copy, which a level's load makes again; a relic taken): the WRAM
    # tables the owned relics change: the swords' damage, +1 ($10) each with Sword Mastery
    a.label("sword")
    a.abs(0x8C, SAVY)
    for name, pokes in WRAM_POKES.items():
        if name not in seed_relics:
            continue
        a.b(0xA0, seed_relics.index(name)).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, f"wp_off_{name}")
        for at, off, on in pokes:
            a.b(0xA9, on).abs(0x8D, at)
        a.abs(0x4C, f"wp_x_{name}")
        a.label(f"wp_off_{name}")
        for at, off, on in pokes:
            a.b(0xA9, off).abs(0x8D, at)
        a.label(f"wp_x_{name}")
    a.abs(0xAC, SAVY).b(0x60)
    # BOMB (a bomb's blast by a locked door, gambit.relics' bank 5 check): with Bombsmith, the door's type comes
    # back as a bomb hole's (the blast opens it; the door opens as a key opens it: its type is still locked)
    # JAM (a statue about to fire, bank 4's check): with Statue Jammer, the argument back 0: it doesn't
    sj = seed_relics.index("statue jammer") if "statue jammer" in seed_relics else None
    a.label("jam")
    if sj is not None:
        a.abs(0x8C, SAVY).b(0xA0, sj).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "jm_x")
        a.b(0xBA, 0xA9, 0x00).abs(0x9D, 0x0104)
        a.label("jm_x").abs(0xAC, SAVY)
    a.b(0x60)
    bs = seed_relics.index("bombsmith") if "bombsmith" in seed_relics else None
    a.label("bomb")
    if bs is not None:
        a.abs(0x8C, SAVY).b(0xA0, bs).abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "bm_x")
        a.b(0xBA, 0xA9, BOMB_HOLE).abs(0x9D, 0x0104)
        a.label("bm_x").abs(0xAC, SAVY)
    a.b(0x60)
    # the seed's tables
    prices = prices or [0] * NREL
    a.label("price").b(*[prices[i] if n else 0 for i, n in enumerate(seed_relics)])
    a.label("pa").b(*[PREREQ[CATALOG[n][3]][0] if n else 0x57 for n in seed_relics])
    a.label("pm").b(*[PREREQ[CATALOG[n][3]][1] if n else 0xFF for n in seed_relics])
    a.label("pa2").b(*[PREREQ2.get(CATALOG[n][3], (0x57, 0xFF))[0] if n else 0x57 for n in seed_relics])
    a.label("pm2").b(*[PREREQ2.get(CATALOG[n][3], (0x57, 0xFF))[1] if n else 0xFF for n in seed_relics])
    a.label("tfirst").b(*[PER_TIER * t for t in range(TIERS)])
    a.label("tbit").b(1, 2, 4)
    a.label("vbit").b(*VISITED)
    a.label("rscr").b(*(list(shops) + [0xFF, 0xFF])[:2])
    recs = [box_record(r) for r in range(len(BOX))]
    offs = [sum(len(x) for x in recs[:k]) for k in range(len(recs) + 1)]
    a.label("boxoff").b(offs[0])
    a.label("boxoff1").b(*offs[1:])
    a.label("boxrec").b(*b"".join(recs))
    a.label("palt").b(*[(CATALOG[n][2] if n else 0) for n in seed_relics], 0)
    a.label("pics")
    for n in list(seed_relics) + [None]:
        a.b(*(picture(PICTURES[n]) if n else bytes(32)))
    for f in set(names):
        a.labels[f + "_1"] = a.labels[f] - 1
    return a


def _shop_take(a: Asm) -> None:
    """Bank 8: the relic shops (SHOP) and a relic taken (TAKE)."""
    S4 = STATE[4]
    # setst: Y = relic, A = its new state (X lost, Y kept)
    a.label("setst").abs(0x8D, VAL).b(0xA9, 0x03).abs(0x8D, MSK).b(0x98, 0x29, 0x03, 0xAA).br(0xF0, "st_go")
    a.label("st_sh").abs(0x0E, VAL).abs(0x0E, VAL).abs(0x0E, MSK).abs(0x0E, MSK).b(0xCA).br(0xD0, "st_sh")
    a.label("st_go").b(0x98, 0x4A, 0x4A, 0xAA, 0xE0, 0x02).br(0xB0, "st_hi")
    a.abs(0xAD, MSK).b(0x49, 0xFF).abs(0x3D, STATE[0]).abs(0x0D, VAL).abs(0x9D, STATE[0]).b(0x60)
    a.label("st_hi").abs(0xAD, MSK).b(0x49, 0xFF).abs(0x3D, STATE[2] - 2).abs(0x0D, VAL).abs(0x9D, STATE[2] - 2).b(0x60)
    # preq: Y = relic -> C set: Link may have it (X lost)
    a.label("preq").abs(0xB9, "pa").b(0xAA).abs(0xBD, 0x0600).abs(0xD9, "pm").br(0xB0, "pq_x")
    a.abs(0xB9, "pa2").b(0xAA).abs(0xBD, 0x0600).abs(0xD9, "pm2")
    a.label("pq_x").b(0x60)
    # mine: A = this shop's (CURSH) ware in tier TT, or $FF (X, Y lost)
    a.label("mine").b(0xA9, 0xFF).abs(0x8D, F1).abs(0x8D, F2).abs(0xAE, TT).abs(0xBD, "tfirst").b(0xA8)
    a.b(0xA9, PER_TIER).abs(0x8D, CNT)
    a.label("m_l").abs(0x20, "state").b(0xC9, WARE).br(0xD0, "m_n").abs(0xAD, F1).b(0xC9, 0xFF).br(0xD0, "m_2")
    a.abs(0x8C, F1).br(0xF0, "m_n")
    a.label("m_2").abs(0x8C, F2)
    a.label("m_n").b(0xC8).abs(0xCE, CNT).br(0xD0, "m_l")
    a.abs(0xAE, TT).abs(0xAD, S4).abs(0x3D, "tbit").br(0xF0, "m_o").b(0xA9, 0x01)   # (the first's shop)
    a.label("m_o").abs(0xCD, CURSH).br(0xF0, "m_f").abs(0xAD, F2).b(0x60)
    a.label("m_f").abs(0xAD, F1).b(0x60)
    # own: Y = the ware this shop (CURSH) just locked in tier TT: TT's bit = the shop of the tier's first ware
    a.label("own").abs(0x8C, F1).b(0xA9, 0xFF).abs(0x8D, F2).abs(0xAE, TT).abs(0xBD, "tfirst").b(0xA8)
    a.b(0xA9, PER_TIER).abs(0x8D, CNT)
    a.label("o_l").abs(0xCC, F1).br(0xF0, "o_n").abs(0x20, "state").b(0xC9, WARE).br(0xD0, "o_n").abs(0x8C, F2)
    a.label("o_n").b(0xC8).abs(0xCE, CNT).br(0xD0, "o_l")
    a.abs(0xAD, CURSH).abs(0xAC, F2).b(0xC0, 0xFF).br(0xF0, "o_set")       # (no other: this shop's)
    a.abs(0xAD, F1).abs(0xCD, F2).abs(0xAD, CURSH).br(0x90, "o_set").b(0x49, 0x01)   # (other first: its shop)
    a.label("o_set").abs(0xAE, TT).abs(0x20, "tset").abs(0xAC, F1).b(0x60)
    # tset: X = tier, A = shop (0/1): its bit in STATE[4]
    a.label("tset").b(0xC9, 0x00).br(0xD0, "ts_1").abs(0xBD, "tbit").b(0x49, 0xFF).abs(0x2D, S4).abs(0x8D, S4).b(0x60)
    a.label("ts_1").abs(0xBD, "tbit").abs(0x0D, S4).abs(0x8D, S4).b(0x60)
    # SHOP: argument = the relic shop (0/1), TMPO = 3 * the cave: its wares (locked the first visit) and prices into
    # the cave table, OFFER[0-2]; the argument back $FF instead when Link holds 3 relics (it is shop D then)
    a.label("shop").b(0xBA).abs(0xBD, 0x0104).abs(0x8D, CURSH).abs(0x8C, SAVY)
    a.b(0xA9, 0x00).abs(0x8D, CNT).b(0xA0, NREL - 1)
    a.label("c_l").abs(0x20, "state").b(0xC9, OWNED).br(0xD0, "c_n").abs(0xEE, CNT)
    a.label("c_n").b(0x88).br(0x10, "c_l")
    a.abs(0xAD, CNT).b(0xC9, 0x03).br(0x90, "c_ok")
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
    a.label("rshop").b(0xA5, 0xEB, 0xA2, 0x01)
    a.label("r_l").abs(0xDD, "rscr").br(0xF0, "r_yes").b(0xCA).br(0x10, "r_l")
    a.b(0xA9, 0xFF).abs(0x8D, CURSH).b(0x60)
    a.label("r_yes").b(0x98).abs(0x8D, TMPO).b(0x0A, 0x18).abs(0x6D, TMPO).abs(0x8D, TMPO)
    a.b(0x8A, 0x48, 0x48).abs(0x20, "shop").b(0x68, 0x68)          # (SHOP's argument where it looks: $0104 + S)
    a.b(0xBA, 0xC9, 0xFF).br(0xF0, "r_d")
    a.b(0xA9, 2 * SHOP_QUOTE).abs(0x8D, 0x0415).b(0xA9, 0x00).abs(0x9D, 0x0104).b(0x60)
    a.label("r_d").b(0xA9, 0x7A).abs(0x9D, 0x0104).b(0x60)
    # TAKE: argument = the relic's item code: Link owns it; in a relic shop the other wares are gone (and each
    # tier's first ware is the other shop's)
    a.label("take").b(0xBA).abs(0xBD, 0x0104).b(0x38, 0xE9, RELIC, 0xAA).abs(0x8C, SAVY)
    a.abs(0xBD, OFFER).b(0xC9, 0xFF).br(0xF0, "k_x").b(0xA8, 0xA9, OWNED).abs(0x20, "setst").abs(0x20, "sword")
    a.abs(0xAD, CURSH).b(0xC9, 0x02).br(0xB0, "k_x")
    a.b(0xA2, TIERS - 1)
    a.label("k_l").abs(0x8E, TT).abs(0xBD, OFFER).b(0xC9, 0xFF).br(0xF0, "k_n").b(0xA8).abs(0x20, "state")
    a.b(0xC9, WARE).br(0xD0, "k_n").b(0xA9, GONE).abs(0x20, "setst")
    a.label("k_n").abs(0xAE, TT).abs(0xAD, CURSH).b(0x49, 0x01).abs(0x20, "tset").b(0xCA).br(0x10, "k_l")
    a.b(0xA9, 0xFF).abs(0x8D, CURSH)
    a.label("k_x").abs(0xAC, SAVY).b(0x60)


def place(rom: bytearray, quest: int, rng) -> list:
    """Two of the potion shops left become the relic shops (shop A's cave). Their screens (fewer if fewer left)."""
    from .overworld import B, ways_in
    shops = [s for s in range(128) if rom[B + s] >> 2 == POTION_SHOP and ways_in(rom, s, quest, True)]
    picks = sorted(rng.sample(shops, min(2, len(shops))))
    for s in picks:
        rom[B + s] = (rom[B + s] & 0x03) | (SHOP_DEST << 2)
    return picks


def install(rom: bytearray, rng=None, shops=()) -> dict:
    """The gate in every switchable bank, bank 8's routines and the seed's relics, the hooks."""
    import random
    from .shrines import _alloc5
    rng = rng or random.Random(0)
    seed_relics = pick(rng)
    for b in BANKS:
        o = R.off(b, DRAW)
        blk = block(b)
        R.expect(rom, o, b"\xFF" * len(blk), f"bank {b}'s room after its reset stub")
        rom[o:o + len(blk)] = blk
    org = space.next_free(rom, "bank8")
    assert org == 0x8000, hex(org)
    prices = [price(rng, n) if n else 0 for n in seed_relics]
    a = routines(org, seed_relics, prices, shops)
    assert space.alloc(rom, "bank8", a.bytes()) == org
    R.expect(rom, R.off(7, DRAW_HOOK), DRAW_BYTES, "the item draw's start")
    rom[R.off(7, DRAW_HOOK):R.off(7, DRAW_HOOK) + 4] = bytes([0x4C, DRAW & 0xFF, DRAW >> 8, 0xEA])
    R.expect(rom, R.off(7, TOV_HOOK), TOV_BYTES, "TurnOffVideo")
    rom[R.off(7, TOV_HOOK):R.off(7, TOV_HOOK) + 8] = bytes([0xA9, 0x00, 0x8D, 0x01, 0x20, 0x4C, TOV & 0xFF, TOV >> 8])

    def stubs(org5):
        s = Asm(org5)
        s.label("row").b(0xA9, 0x04, 0xA2, FN_PIC1).abs(0x4C, GATE)
        s.label("close").b(0xA9, 0x00, 0xA2, FN_PIC1).abs(0x20, GATE).abs(0x4C, CLOSING)
        return s
    def stubs2(org5):
        s = stubs(org5)
        s.label("bmb").abs(0x20, DOOR_TYPE).b(0xC9, LOCKED).br(0x90, "bmb_x").b(0xC9, LOCKED2 + 1).br(0xB0, "bmb_x")
        s.abs(0x8E, TMPX).b(0xA2, FN_BOMB).abs(0x20, GATE).abs(0xAE, TMPX)
        s.label("bmb_x").b(0x60)
        return s
    s = _alloc5(rom, stubs2)
    j = Asm(space.next_free(rom, "bank4"))
    j.label("jam").abs(0x8E, TMPX).b(0xA9, 0x55, 0xA2, FN_JAM).abs(0x20, GATE).abs(0xAE, TMPX)
    j.b(0xC9, 0x55).br(0xD0, "jm_o").abs(0x4C, 0x82AF)
    j.label("jm_o").b(0x60)
    assert space.alloc(rom, "bank4", j.bytes()) == j.org
    R.expect(rom, R.off(4, STATUE_HOOK), STATUE_BYTES, "a statue's fireball")
    rom[R.off(4, STATUE_HOOK):R.off(4, STATUE_HOOK) + 5] = bytes([0x20, j.org & 0xFF, j.org >> 8, 0xEA, 0xEA])
    R.expect(rom, R.off(7, BOMB_HOOK), bytes([0x20, DOOR_TYPE & 0xFF, DOOR_TYPE >> 8]), "the bomb's door check")
    rom[R.off(7, BOMB_HOOK) + 1:R.off(7, BOMB_HOOK) + 3] = bytes([s.labels["bmb"] & 0xFF, s.labels["bmb"] >> 8])
    R.expect(rom, R.off(5, ROW_HOOK), ROW_BYTES, "the submenu's blank row record")
    rom[R.off(5, ROW_HOOK):R.off(5, ROW_HOOK) + 5] = bytes([0x20, s.labels["row"] & 0xFF, s.labels["row"] >> 8,
                                                            0xEA, 0xEA])
    for e in CLOSE_ENTRIES:
        R.expect(rom, R.off(5, e), bytes([CLOSING & 0xFF, CLOSING >> 8]), "the submenu's closing step")
        rom[R.off(5, e):R.off(5, e) + 2] = bytes([s.labels["close"] & 0xFF, s.labels["close"] >> 8])
    # TakeItem ($7391, its copy in bank 1): a relic -> TAKE, and out of TakeItem (its first part has run: the
    # sound, Link holding it up); else on as before (gambit.shrines' check first, when it is there)
    old = bytes(rom[TAKE_SRC:TAKE_SRC + 4])
    t = Asm(space.next_free(rom, "fixed"))
    t.b(0xC9, RELIC).br(0xB0, "rel")
    if old == bytes([0x20, 0x42, 0xFF, 0xEA]):
        t.abs(0x4C, 0xFF42)
    else:
        assert old == TAKE_BYTES, old.hex()
        t.b(0xAA).abs(0xBD, 0x72A4).b(0x60)
    t.label("rel").b(0xA2, FN_TAKE).abs(0x20, GATE).b(0x68, 0x68, 0x60)
    tk = space.alloc(rom, "fixed", t.bytes())
    rom[TAKE_SRC:TAKE_SRC + 4] = bytes([0x20, tk & 0xFF, tk >> 8, 0xEA])
    return dict(labels=a.labels, relics=seed_relics, prices=prices, size=len(a.bytes()))
