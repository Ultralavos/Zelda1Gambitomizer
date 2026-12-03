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
BUF = 0x0302                            # the tile buffer
# RAM (the stack page's unused bottom, gambit.ram)
PAL, OFFER, LOADED = 0x0198, 0x019C, 0x01A0
TMPK, TMPS, SAVY, CNT, TMPO = 0x01A4, 0x01A5, 0x01A6, 0x01A7, 0x01A8
# save (the inventory's unused bytes; gambit.ram)
STATE = (0x0669, 0x066A, 0x0678, 0x0679, 0x067A)
OWNED = 2
TIERS, PER_TIER = 3, 5
NREL = TIERS * PER_TIER
BANKS = [b for b in range(R.BANKS - 1) if b != 7]
FN_TOV, FN_PIC1 = 1, 2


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
    "key hoarder": ["..333...", ".3...3..", ".3...3..", "..333...", "...2....", "...22...", "...2....", "...22...",
                    "...2....", "..111...", ".1...1..", "1.....1.", "1.....1.", ".1...1..", "..111...", "........"],
    "sword mastery": ["...3....", "..323...", "..323...", "..323...", "..323...", "..323...", "..323...", "..323...",
                      "..323...", ".11111..", "1.212.1.", "...2....", "...2....", "..111...", "........", "3......3"],
    "bombsmith": ["......3.", ".....3..", "..1113..", ".1....1.", "...11...", ".222222.", "22222222", "22322222",
                  "23222222", "22222222", "22222222", "22222222", ".222222.", "..2222..", "........", "........"],
}
# name: (tier 1-3, base price, sprite palette, what Link needs before it is offered)
CATALOG = {
    "key hoarder": (1, 50, 2, None),
    "sword mastery": (2, 125, 1, "sword"),
    "bombsmith": (3, 200, 2, "bombs"),
}
# what each does (owner 2026-12-03; the effects come in their own steps)
EFFECTS = {
    "key hoarder": "each small key Link picks up counts as two",
    "sword mastery": "sword hits deal +1 damage",
    "bombsmith": "a bomb blast opens a locked door",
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


# ---- bank 8 --------------------------------------------------------------------------------------------------------
def routines(org: int, seed_relics) -> Asm:
    a = Asm(org)
    a.label("dispatch").abs(0xBD, "fhi").b(0x48).abs(0xBD, "flo").b(0x48, 0x60)
    fns = {FN_TOV: "tov", FN_PIC1: "pic1", **{RELIC + k: "draw" for k in range(SLOTS)}}
    names = [fns.get(i, "none") for i in range(0x40)]
    a.label("flo").out += [("lo", f + "_1") for f in names]
    a.label("fhi").out += [("hi", f + "_1") for f in names]
    a.label("none").b(0x60)
    # draw: picture slot k = argument - RELIC; tile $57 + 2k, palette PAL[k]
    a.label("draw").b(0xBA).abs(0xBD, 0x0104).b(0x38, 0xE9, RELIC, 0xAA)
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
    a.b(0xA9, 0xFF).abs(0xAC, TMPK).b(0x60)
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
    a.label("tov").b(0xBA).abs(0xBD, 0x0103).b(0xC9, 0x03).br(0xD0, "t_go")
    a.b(0xA2, SLOTS - 1)
    a.label("t_u").b(0xA9, 0xFD).abs(0x9D, LOADED).b(0xA9, 0xFF).abs(0x9D, OFFER).b(0xCA).br(0x10, "t_u").b(0x60)
    a.label("t_go").abs(0x8C, SAVY).b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48, 0xA0, SLOTS - 1)
    a.label("t_l").abs(0x20, "next").br(0xB0, "t_end")
    a.abs(0x20, "setptr")
    a.b(0xA5, 0xFF, 0x29, 0x7A).abs(0x8D, 0x2000).abs(0xAD, 0x2002)
    a.b(0xA9, PIC_PPU >> 8).abs(0x8D, 0x2006).b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, PIC_PPU & 0xFF)
    a.abs(0x8D, 0x2006).abs(0x8C, TMPK).b(0xA0, 0x00)
    a.label("t_c").b(0xB1, 0x00).abs(0x8D, 0x2007).b(0xC8, 0xC0, 0x20).br(0xD0, "t_c")
    a.abs(0xAC, TMPK).b(0x88).br(0x10, "t_l")
    a.label("t_end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00).abs(0xAC, SAVY).b(0x60)
    # pic1: argument = where in the tile buffer (0: only if it is empty): one slot not as wanted, as a record there
    a.label("pic1").b(0xBA).abs(0xBD, 0x0104).b(0xAA).br(0xD0, "p_go").abs(0xAD, BUF).b(0xC9, 0xFF).br(0xF0, "p_go")
    a.b(0x60)
    a.label("p_go").abs(0x8E, TMPO).b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48, 0xA0, SLOTS - 1)
    a.abs(0x20, "next").br(0xB0, "p_none")
    a.abs(0x20, "setptr").abs(0xAE, TMPO)
    a.b(0xA9, PIC_PPU >> 8).abs(0x9D, BUF).b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, PIC_PPU & 0xFF)
    a.abs(0x9D, BUF + 1).b(0xA9, 0x20).abs(0x9D, BUF + 2).b(0xA0, 0x00)
    a.label("p_c").b(0xB1, 0x00).abs(0x9D, BUF + 3).b(0xE8, 0xC8, 0xC0, 0x20).br(0xD0, "p_c")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 3).br(0xD0, "p_end")
    a.label("p_none").abs(0xAE, TMPO).b(0xA9, 0xFF).abs(0x9D, BUF)
    a.label("p_end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x60)
    # the seed's tables
    a.label("palt").b(*[(CATALOG[n][2] if n else 0) for n in seed_relics])
    a.label("pics")
    for n in seed_relics:
        a.b(*(picture(PICTURES[n]) if n else bytes(32)))
    for f in set(names):
        a.labels[f + "_1"] = a.labels[f] - 1
    return a


def install(rom: bytearray, rng=None) -> dict:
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
    a = routines(org, seed_relics)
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
    s = _alloc5(rom, stubs)
    R.expect(rom, R.off(5, ROW_HOOK), ROW_BYTES, "the submenu's blank row record")
    rom[R.off(5, ROW_HOOK):R.off(5, ROW_HOOK) + 5] = bytes([0x20, s.labels["row"] & 0xFF, s.labels["row"] >> 8,
                                                            0xEA, 0xEA])
    for e in CLOSE_ENTRIES:
        R.expect(rom, R.off(5, e), bytes([CLOSING & 0xFF, CLOSING >> 8]), "the submenu's closing step")
        rom[R.off(5, e):R.off(5, e) + 2] = bytes([s.labels["close"] & 0xFF, s.labels["close"] >> 8])
    return dict(labels=a.labels, relics=seed_relics, size=len(a.bytes()))
