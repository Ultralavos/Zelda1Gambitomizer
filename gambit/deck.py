"""The item deck (owner 2026-12-02): the items of the levels' important spots and the overworld's two, dealt from a
deck the seed builds, as Link reaches each spot.

The deck (when the seed is built): 1-10 unique cards (the number rolled 1-10), drawn by these odds (out of 100, no
repeats; an item listed twice can come twice: one card per tier):
  10 each  boomerang upgrade (x2), candle upgrade, raft, bait
   5 each  recorder, power bracelet, magic shield, book, wand, candle upgrade, arrow upgrade, ladder
   3 each  sword upgrade, ring upgrade
   1 each  arrow upgrade, ring upgrade, sword upgrade, magic key
and (owner 2026-12-04) a bomb upgrade, always (gambit.bombup: none dealt while Link carries 32 bombs: it stays);
then filler cards to 20 (each: blue potion 50%, bomb pack 20%, key 20%, 5 rupees 10%), all shuffled.

The 20 spots: levels 1-8's item cellars (8) and heart container rooms (8), Level 1's boomerang room and Level 2's
magical boomerang room (wherever the dungeon shuffle put them), the coast's heart and the item under the Armos.
A spot takes the deck's next card the first time Link reaches it (its room or screen, the Armos when it moves) and
keeps it until taken. An upgrade card gives the next tier Link lacks (sword wood -> white -> magical, candle
blue -> red, ring blue -> red, arrows -> silver, boomerang -> magical).
  - Floor spots (the heart rooms, the two boomerang rooms) never take a bomb pack, key or 5 rupees: they take the
    next card that isn't one, the skipped ones staying in place; none left but those: a blue potion.
  - The coast never takes the ladder (it stays for the next spot).
  - When Link gets an item of a card's kind anywhere (a shop, an old man, a cave), the earliest card of that kind
    leaves the deck (progressive: one card per tier he gains; cards he took from the deck's spots count as theirs).
  - The deck empty: the letter, once (unless Link has it; a spot's record keeps it, taken or not: gambit.letter uses
    it up); then floor spots a blue potion, the others their own filler, rolled when the seed is built (bomb pack 50%, key 30%, 5 rupees 20%).
Level 9: one item cellar (by the seed) holds a red potion; the other, when Link enters, the first item he can still
get of the seed's order of: arrow upgrade, sword upgrade, ring upgrade, magic key, magic shield (each 20%,
shuffled); with all of them, a red potion.

The heart containers of levels 1-8 and the coast become deck cards; the levels' stair items and the boomerangs too.

Saved state (per file): a byte per spot (0 not reached, else $80 | its item; the bomb upgrade $C0) and the dealt cards' 20 bits, 23 bytes
in save RAM's unused page ($7F00 + 23 * file), kept at once. The inventory's unused byte $067B (saved with the file,
cleared for a new file) bit 0 says the file's deck state is set up; until then the deal clears it first.

When (owner 2026-12-08): a spot whose room drops its item (trigger 7: when its monsters are all dead) takes its card
when the room is cleared, not when Link walks in; leaving before then deals nothing. Every other spot as it loads.

How (no cost in play: the deal runs once per spot, as its room or screen loads, or as a dropping room is cleared):
  rooms  the room's item load (bank 5 $B849: LDA $6A7E,Y / AND #$1F / CMP #$03 / BNE / DEC $BF) becomes JSR ROOM:
         a spot's item, else the table's as before (a dropping spot not dealt yet: the table's, hidden)
  reveal bank 5 $8BDD (LDA #0 / STA $BF: a cleared room's item shown) becomes JSR REVEAL: a spot's card into $AB
  coast  bank 5 $B889 (LDA #$1A / STA $AB: the overworld's item, kept for screen $5F) becomes JSR COAST
  Armos  bank 4 $8CF4 (LDA #$14 / STA $AB) becomes JSR ARMOS_GATE ($BFC0, banks 4 and 5): bank 5 in, the
         deal, bank 4 back"""
import random

from . import rom as R, space
from .asm import Asm

# card kinds: 0-13 the unique ones, 16-19 the filler
KINDS = ["sword", "candle", "ring", "arrows", "boomerang", "raft", "bait", "recorder", "bracelet", "shield", "book",
         "wand", "ladder", "magic key"]
TIER_ADDR = [0x57, 0x5B, 0x62, 0x59, 0x74, 0x60, 0x5D, 0x5C, 0x65, 0x76, 0x61, 0x5F, 0x63, 0x64]   # page $06
CODES = [[0x01, 0x02, 0x03], [0x06, 0x07], [0x12, 0x13], [0x08, 0x09], [0x1D, 0x1E], [0x0C], [0x04], [0x05],
         [0x14], [0x1C], [0x11], [0x10], [0x0D], [0x0B]]
K = {n: i for i, n in enumerate(KINDS)}
ODDS = [("boomerang", 10), ("boomerang", 10), ("candle", 10), ("raft", 10), ("bait", 10),
        ("recorder", 5), ("bracelet", 5), ("shield", 5), ("book", 5), ("wand", 5), ("candle", 5), ("arrows", 5),
        ("ladder", 5), ("sword", 3), ("ring", 3), ("arrows", 1), ("ring", 1), ("sword", 1), ("magic key", 1)]
assert sum(w for _, w in ODDS) == 100
FILLER = [(0x1F, 50), (0x00, 20), (0x19, 20), (0x0F, 10)]          # blue potion, bomb pack, key, 5 rupees
FILL_KIND = 16                                                     # + the filler's index
HC_KIND = FILL_KIND + len(FILLER)                                  # a heart container (leveling off: 9 of them)
BU_KIND = 14                                                       # the bomb upgrade (gambit.bombup): one, always
BU_REC = 0xC0                                                      # (its spot's saved byte)
RL_KIND = 15                                                       # (owner 2026-12-04, Relics on) a relic: tier 1's
RL_REC = 0xE0                                                      #  first (gambit.relics' RGET); saved $E0 | it
HEART_CARDS = 9
SPOT_FALLBACK = [(0x00, 50), (0x19, 30), (0x0F, 20)]
L9_KINDS = ["arrows", "sword", "ring", "magic key", "shield"]
N_SPOTS, N_CARDS = 20, 20
BLUE_POTION, RED_POTION, LETTER, HEART_CONTAINER = 0x1F, 0x20, 0x15, 0x1A
FLOOR, COAST = 0x80, 0x40
SAVE = 0x7F00                       # 23 bytes a file: 20 spots, 3 bytes of dealt cards
FLAG = 0x067B
ROOM_FLAGS = 0x067F                 # the overworld's 128, levels 1-6's, levels 7-9's; bit $10: the item taken
COAST_SCREEN = 0x5F
ROOM_HOOK, COAST_HOOK, ARMOS_HOOK = 0xB849, 0xB889, 0x8CF4
ROOM_BYTES = bytes.fromhex("b97e6a291fc903d002c6bf")
REVEAL_HOOK = {"PRG0": 0x8BDD, "PRG1": 0x8BE7}                    # bank 5: a cleared room's item shown (trigger 7)
REVEAL_BYTES = bytes.fromhex("a5bff00e201473d009a90085bf")        # (LDA $BF / ... / LDA #0 / STA $BF: the last 4)
COAST_BYTES, ARMOS_BYTES = bytes.fromhex("a91a85ab"), bytes.fromhex("a91485ab")
ARMOS_TABLE = 0x8CB2                # bank 4: the Armos screens; entry 0 holds the item
SWITCH = 0xFFAC
ARMOS_GATE = 0xBFC0                 # banks 4 and 5: the Armos deal's way into bank 5 (14 bytes)
ITEM_STATE = 0x7314                 # (RAM) the room's item taken? (Z clear: taken)
# RAM scratch (the stack page: gambit.offers $0160-$0163, gambit.oldman $0170, gambit.leveling $0174-$0175)
SPOT, FOFF, CODE, SKIP, TX, ROOMY, AV = 0x0180, 0x0181, 0x0182, 0x0183, 0x0184, 0x0185, 0x0186   # AV: 14 bytes


def roll(weights, r):
    keyed = [(-r.random() ** (1 / w), i) for i, (_, w) in enumerate(weights)]
    return [weights[i][0] for _, i in sorted(keyed)]


def make(seed, hearts=0, relics=False):
    """The seed's deck (card kinds), the spots' filler, Level 9's order and red-potion cellar (0 / 1). hearts: heart
    container cards (leveling off: 9, the heart containers leveling would give)."""
    r = random.Random(f"gambitomizer {seed} deck")
    n = r.randint(1, 10)
    unique = [K[name] for name in roll(ODDS, r)[:n]]
    filler = [FILL_KIND + r.choices(range(len(FILLER)), [w for _, w in FILLER])[0]
              for _ in range(N_CARDS - n - hearts - 1 - relics)]
    deck = unique + [BU_KIND] + [RL_KIND] * relics + [HC_KIND] * hearts + filler
    r.shuffle(deck)
    fallback = [r.choices([c for c, _ in SPOT_FALLBACK], [w for _, w in SPOT_FALLBACK])[0] for _ in range(N_SPOTS)]
    l9 = [K[x] for x in L9_KINDS]
    r.shuffle(l9)
    return dict(n=n, deck=deck, fallback=fallback, l9=l9, l9_red=r.randrange(2))


def spots(src: bytes, out: bytes, dset: str = "1q"):
    """[(level, room, kind)] for the 18 level spots (cellars, hearts, the two boomerangs), read from the finished
    level tables (the dungeon shuffle moves rooms); and Level 9's two item cellars."""
    from . import dungeons as D
    from zora.model.enums import RoomType
    if dset == "shapes":                # (the shapes' own levels: the dungeon shuffle's world, just written)
        world = D.LAST
    else:
        world = D.parse(src)
        D.prepare(world, dset)
    level_spots, l9 = [], []
    for lv in world.levels:
        base = D.block_address(D.slots(dset)[0 if lv.level_num <= 6 else 1])
        item = lambda c: out[base + 4 * 0x80 + c] & 0x1F
        cellars = [st.room_num for st in lv.staircase_rooms if st.room_type == RoomType.ITEM_STAIRCASE]
        if lv.level_num == 9:
            l9 = cellars
            continue
        hearts = [c for c in lv.room_nums if item(c) == HEART_CONTAINER]
        assert len(hearts) == 1, (lv.level_num, hearts)
        level_spots.append((lv.level_num, hearts[0], FLOOR))
        floor = {1: 0x1D, 2: 0x1E}.get(lv.level_num)
        if floor:
            rooms = [c for c in lv.room_nums if item(c) == floor]
            assert len(rooms) == 1, (lv.level_num, rooms)
            level_spots.append((lv.level_num, rooms[0], FLOOR))
        level_spots += [(lv.level_num, c, 0) for c in cellars]
    assert len(level_spots) == 18 and len(l9) == 2, (len(level_spots), l9)
    return level_spots, l9


def flag_addr(level, room):
    return ROOM_FLAGS + 0x80 * (0 if level == 0 else 1 if level <= 6 else 2) + room


CI = 0x0194                         # (RAM) the card the deal is at


def c2k_table() -> bytes:
    """Each item code's card kind ($FF none)."""
    c2k = [0xFF] * 32
    for k, cs in enumerate(CODES):
        for c in cs:
            c2k[c] = k
    return bytes(c2k)


FN_DEAL = 0x1B                          # (gambit.relics' gate) DEAL in bank 8


def code(org, d, level_spots, l9, armos_screen, shrine=None, roar=None, relics=False, part=5):
    """part 5: the bank 5 routines and tables (labels: room, coast, armos5; DEAL through the gate); part 8: DEAL and
    its tables in bank 8 (owner 2026-12-04: bank 5's room ran out; label deal8, the gate's)."""
    allspots = level_spots + [(0, COAST_SCREEN, COAST), (0, armos_screen, 0)]
    from . import bombup as BU, relics as RL
    a = Asm(org)
    if part == 5:                       # DEAL: X = the spot -> A = its item, bank 8's
        a.label("deal").b(0x8A, 0xA2, FN_DEAL).abs(0x4C, RL.GATE)
        _routines5(a, d, level_spots, l9, shrine, roar, relics)
        _tables(a, d, allspots, level_spots, 5)
        return a
    # DEAL8 (the gate's; argument the spot): DEAL's item back (Y kept)
    a.label("deal8").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0105).b(0xAA).abs(0x20, "deal").b(0xBA).abs(0x9D, 0x0105)
    a.b(0x68, 0xA8, 0x60)
    # DEAL: X = the spot -> A = its item ($00 / $01 kept; X, Y not)
    a.label("deal").abs(0x8E, SPOT).b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
    a.abs(0xAD, FLAG).b(0x4A).br(0xB0, "set")                                 # a new file: clear its state
    a.b(0xA6, 0x16).abs(0xBC, "foffs").b(0xA2, 23, 0xA9, 0x00)
    a.label("clr").abs(0x99, SAVE).b(0xC8, 0xCA).br(0xD0, "clr")
    a.abs(0xAD, FLAG).b(0x09, 0x01).abs(0x8D, FLAG)
    a.label("set").b(0xA6, 0x16).abs(0xBD, "foffs").abs(0x8D, FOFF)
    a.b(0x18).abs(0x6D, SPOT).b(0xA8).abs(0xB9, SAVE).br(0xF0, "fresh").b(0xC9, BU_REC).br(0xD0, "r_n")
    a.b(0xA9, BU.CODE).br(0xD0, "r_b")
    a.label("r_n").b(0xC9, RL_REC).br(0x90, "r_n2").b(0x29, 0x0F).abs(0x8D, RL.OFFER + RL.FLOOR_SLOT)   # (a relic)
    a.b(0xA9, RL.RELIC + RL.FLOOR_SLOT).br(0xD0, "r_b")
    a.label("r_n2").b(0x29, 0x1F)
    a.label("r_b").abs(0x4C, "ret")
    a.label("fresh").b(0xA2, len(KINDS) - 1)                                  # AV = each kind's tier
    a.label("tl").abs(0x20, "tier").abs(0x9D, AV).b(0xCA).br(0x10, "tl")
    a.b(0xA2, N_SPOTS - 1)                                                    # less the spots' taken deck items
    a.label("kl").b(0x8A, 0x18).abs(0x6D, FOFF).b(0xA8).abs(0xB9, SAVE).br(0xF0, "kn")
    a.b(0xC9, BU_REC).br(0xB0, "kn")                                          # (a bomb upgrade, a relic: no kind)
    a.b(0x29, 0x1F, 0xA8).abs(0xB9, "c2k").br(0x30, "kn").abs(0x8D, CODE)
    a.abs(0xBD, "flo").b(0x85, 0x00).abs(0xBD, "fhi").b(0x85, 0x01).b(0xA0, 0x00, 0xB1, 0x00, 0x29, 0x10)
    a.br(0xF0, "kn").abs(0x8E, TX).abs(0xAE, CODE).abs(0xBD, AV).br(0xF0, "kr").abs(0xDE, AV)
    a.label("kr").abs(0xAE, TX)
    a.label("kn").b(0xCA).br(0x10, "kl")
    # the deck, in order
    a.b(0xA9, 0x00).abs(0x8D, SKIP).abs(0x8D, CI)
    a.label("cl").abs(0x20, "bit").abs(0x39, SAVE).br(0xD0, "cnt0")              # dealt already
    a.abs(0xAE, CI).abs(0xBD, "deck").b(0xC9, FILL_KIND).br(0x90, "uniq")
    a.br(0xF0, "fill")                                                         # a blue potion: anywhere
    from . import hard as HD
    a.b(0xC9, HC_KIND).br(0xD0, "nhc")
    HD.hearts(a)
    a.b(0xC9, 0xF0).br(0x90, "fill")                                          # a heart container:
    a.abs(0x4C, "cn")                                                          # anywhere, below 16 (else left)
    a.label("nhc").abs(0xAC, SPOT).abs(0xB9, "kind").br(0x10, "fill")          # floor: not bombs, keys, rupees
    a.abs(0xEE, SKIP).br(0xD0, "cnt0")
    a.label("fill").abs(0xAE, CI).abs(0xBD, "deck").b(0x38, 0xE9, FILL_KIND, 0xA8).abs(0xB9, "fcode")
    a.abs(0x4C, "take")
    a.label("cnt0").abs(0x4C, "cn")                                           # (the branches' way to cn)
    a.label("uniq").b(0xC9, RL_KIND).br(0xD0, "u_b")                          # a relic: tier 1's first (taken
    a.b(0xA9, 0x80, 0xA2, RL.FN_RDECK).abs(0x20, RL.GATE).b(0xC9, 0xFF).br(0xF0, "cnt")   #  out of its line)
    a.b(0x85, 0x01, 0xA9, RL.RELIC + RL.FLOOR_SLOT).abs(0x4C, "take")
    a.label("u_b").b(0xC9, BU_KIND).br(0xD0, "u_n").abs(0xAD, BU.MAX_BOMBS).b(0xC9, BU.MOST)   # the bomb upgrade:
    a.br(0xB0, "cnt").b(0xA9, BU.CODE).abs(0x4C, "take")                     #  below 32 bombs
    a.label("u_n").b(0xA8).abs(0xB9, AV).br(0xF0, "keep")                    # removed: Link got one of its kind
    a.b(0x38, 0xE9, 0x01).abs(0x99, AV).br(0xB0, "cnt")
    a.label("keep").b(0xC0, K["ladder"]).br(0xD0, "use").abs(0xAE, SPOT).abs(0xBD, "kind")
    a.b(0x29, COAST).br(0xF0, "use").abs(0xEE, SKIP).br(0xD0, "cnt")            # the coast: not the ladder
    a.label("use").b(0x98, 0xAA).abs(0x20, "brk").br(0xD0, "cnt").abs(0x20, "tier").abs(0xDD, "tmax").br(0xB0, "cnt")
    a.b(0x18).abs(0x7D, "tbase").b(0xA8).abs(0xB9, "codes").abs(0x4C, "take")
    a.label("cnt").abs(0x4C, "cn")                                            # (the branches' way to cn)
    a.label("cn").abs(0xEE, CI).abs(0xAD, CI).b(0xC9, N_CARDS).br(0xF0, "cn_e").abs(0x4C, "cl")
    a.label("cn_e")
    # nothing dealt: the deck empty (nothing skipped) -> the letter, if Link and the spots have none
    a.abs(0xAD, SKIP).br(0xD0, "fb")
    a.abs(0xAD, 0x0666).br(0xD0, "fb").b(0xA2, N_SPOTS - 1)
    a.label("lt").b(0x8A, 0x18).abs(0x6D, FOFF).b(0xA8).abs(0xB9, SAVE).b(0xC9, 0x80 | LETTER).br(0xF0, "fb")
    a.b(0xCA).br(0x10, "lt").b(0xA9, LETTER).br(0xD0, "store")
    a.label("fb").abs(0xAC, SPOT).abs(0xB9, "kind").br(0x10, "own").b(0xA9, BLUE_POTION).br(0xD0, "store")
    a.label("own").b(0x29, 0x3F).abs(0x4C, "store")
    a.label("take").abs(0x8D, CODE).abs(0x20, "bit").abs(0x19, SAVE).abs(0x99, SAVE).abs(0xAD, CODE)
    a.label("store").abs(0x8D, CODE).abs(0xAD, FOFF).b(0x18).abs(0x6D, SPOT).b(0xA8)
    a.abs(0xAD, CODE).b(0xC9, BU.CODE).br(0xD0, "st_r").b(0xA9, BU_REC & 0x7F).br(0xD0, "st_n")
    a.label("st_r").b(0xC9, RL.RELIC + RL.FLOOR_SLOT).br(0xD0, "st_n").b(0xA5, 0x01, 0x09, RL_REC & 0x7F)
    a.label("st_n").b(0x09, 0x80).abs(0x99, SAVE).abs(0xAD, CODE)
    a.label("ret").abs(0x8D, CODE).b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00).abs(0xAD, CODE).b(0x60)
    # BIT: the card CI -> Y = its dealt byte, A = its bit (X used)
    a.label("bit").abs(0xAD, CI).b(0x4A, 0x4A, 0x4A, 0x18, 0x69, N_SPOTS).abs(0x6D, FOFF).b(0xA8)
    a.abs(0xAD, CI).b(0x29, 0x07, 0xAA).abs(0xBD, "bits").b(0x60)
    _helpers(a)
    _tables(a, d, allspots, level_spots, 8)
    return a


def _helpers(a) -> None:
    # BRK: X = a kind -> Z clear when it is gear a monster broke (gambit.enemies.BROKE: the deck never gives it back)
    from .enemies import BROKE, BROKE_RING, BROKE_SWORD
    a.label("brk").b(0xE0, K["sword"]).br(0xD0, "bk_r").abs(0xAD, BROKE).b(0x29, BROKE_SWORD, 0x60)
    a.label("bk_r").b(0xE0, K["ring"]).br(0xD0, "bk_n").abs(0xAD, BROKE).b(0x29, BROKE_RING, 0x60)
    a.label("bk_n").b(0xA9, 0x00, 0x60)
    # TIER: X = a kind -> A = Link's tier in it (X kept; Y used): the boomerangs add up
    a.label("tier").abs(0xBC, "taddr").abs(0xB9, 0x0600).b(0xE0, K["boomerang"]).br(0xD0, "tr")
    a.b(0x18).abs(0x6D, 0x0675)
    a.label("tr").b(0x60)


def _routines5(a, d, level_spots, l9, shrine, roar, relics) -> None:
    from . import relics as RL
    _helpers(a)
    # ROOM (bank 5 $B849; Y = the room): a spot's item, else the table's (with its "nothing" step); X, Y kept
    a.label("room").abs(0x8C, ROOMY).b(0x8A, 0x48)
    if roar:                            # (gambit.roar: -ROAR- on the status bar)
        a.abs(0x20, roar)
    if shrine:                          # (gambit.shrines) in a shrine: its prize room's prize, else the table's
        from .shrines import SHRINE, PRIZE, NO_PRIZE
        a.b(0xA9, NO_PRIZE).abs(0x8D, PRIZE)                                   # (no prize in this room yet)
        a.abs(0xAD, SHRINE).br(0xF0, "nsh").abs(0xCC, 0x6BAE).br(0xF0, "prz").abs(0x4C, "plain")
        a.label("prz").b(0xA2, 0x0C).label("zs").b(0xB5, 0x00, 0x48, 0xCA).br(0x10, "zs")   # (PICK's zero page)
        a.abs(0x20, shrine["tramp"])
        a.b(0xA2, 0x00).label("zr").b(0x68, 0x95, 0x00, 0xE8, 0xE0, 0x0D).br(0xD0, "zr")
        a.abs(0xAD, PRIZE).abs(0x4C, "rx")
        a.label("nsh")
    a.b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "rs")
    a.b(0xC0, l9[d["l9_red"]]).br(0xD0, "r9").b(0xA9, RED_POTION).br(0xD0, "rx")
    a.label("r9").b(0xC0, l9[1 - d["l9_red"]]).br(0xD0, "plain")
    if relics:                          # (owner 2026-12-04) first a relic: tier 3's first, shown (Link takes it or not)
        a.b(0xA9, 0x02, 0xA2, RL.FN_RDECK).abs(0x20, RL.GATE).b(0xC9, 0xFF).br(0xF0, "r9n")
        a.b(0xA9, RL.RELIC + RL.FLOOR_SLOT).abs(0x4C, "rx")
        a.label("r9n")
    a.b(0xA0, 0x00)                                                            # Level 9's list
    a.label("ll").abs(0x8C, TX).abs(0xBE, "l9list").abs(0x20, "brk").br(0xD0, "ln")
    a.abs(0x20, "tier").abs(0xDD, "tmax").br(0xB0, "ln")
    a.b(0x18).abs(0x7D, "tbase").b(0xA8).abs(0xB9, "codes").br(0x10, "rx")
    a.label("ln").abs(0xAC, TX).b(0xC8, 0xC0, len(L9_KINDS)).br(0xD0, "ll").b(0xA9, RED_POTION).br(0xD0, "rx")
    a.label("rs").b(0xA2, len(level_spots) - 1)
    a.label("sl").abs(0xBD, "slv").b(0xC5, 0x10).br(0xD0, "sn").abs(0xBD, "sroom").abs(0xCD, ROOMY).br(0xF0, "hit")
    a.label("sn").b(0xCA).br(0x10, "sl")
    a.label("plain").abs(0xAC, ROOMY).abs(0xB9, 0x6A7E).b(0x29, 0x1F, 0xC9, 0x03).br(0xD0, "rx").b(0xC6, 0xBF)
    a.label("rx").abs(0x8D, CODE).b(0x68, 0xAA).abs(0xAC, ROOMY).abs(0xAD, CODE).b(0x60)
    # (owner 2026-12-08) a dropping room (trigger 7) deals when it is cleared (REVEAL), not as it loads: until
    # then its table's item, hidden; a spot dealt already (cleared, its item left) shows its card as before
    a.label("hit").abs(0xAC, ROOMY).abs(0xB9, 0x6AFE).b(0x29, 0x07, 0xC9, 0x07).br(0xD0, "hd")
    a.abs(0xAD, FLAG).b(0x4A).br(0x90, "hw")                                  # (the file's deck not set up yet)
    a.b(0x8A, 0xA4, 0x16, 0x18).abs(0x79, "foffs5").b(0xA8).abs(0xB9, SAVE).br(0xD0, "hd")
    a.label("hw").abs(0x4C, "plain")
    a.label("hd").abs(0x20, "deal").abs(0x4C, "rx")
    # REVEAL (bank 5 $8BDD, LDA #0 / STA $BF: a cleared room's item shown): a spot's card dealt now; X, Y kept
    a.label("reveal").b(0x8A, 0x48, 0x98, 0x48, 0xA5, 0x10).br(0xF0, "rv_o")
    if shrine:
        a.abs(0xAD, SHRINE).br(0xD0, "rv_o")
    a.b(0xA2, len(level_spots) - 1)
    a.label("rv_l").abs(0xBD, "slv").b(0xC5, 0x10).br(0xD0, "rv_n").abs(0xBD, "sroom").b(0xC5, 0xEB).br(0xF0, "rv_h")
    a.label("rv_n").b(0xCA).br(0x10, "rv_l")
    a.label("rv_o").b(0x68, 0xA8, 0x68, 0xAA, 0xA9, 0x00, 0x85, 0xBF, 0x60)
    a.label("rv_h").abs(0x20, "deal").b(0x85, 0xAB).abs(0x4C, "rv_o")
    # COAST (bank 5 $B889: the overworld's item, LDA #$1A / STA $AB)
    a.label("coast").b(0xA5, 0xEB, 0xC9, COAST_SCREEN).br(0xD0, "cp")
    a.abs(0xAD, flag_addr(0, COAST_SCREEN)).b(0x29, 0x10).br(0xD0, "cp")
    a.b(0xA2, N_SPOTS - 2).abs(0x20, "deal").b(0x85, 0xAB, 0x60)
    a.label("cp").b(0xA9, HEART_CONTAINER, 0x85, 0xAB, 0x60)
    # ARMOS5 (from the fixed bank's ARMOS, bank 5 in; X, Y kept)
    a.label("armos5").b(0x8A, 0x48, 0x98, 0x48).abs(0x20, ITEM_STATE).br(0xD0, "at")
    a.b(0xA2, N_SPOTS - 1).abs(0x20, "deal").b(0x85, 0xAB).br(0x10, "ad")
    a.label("at").b(0xA9, 0x14, 0x85, 0xAB)
    a.label("ad").b(0x68, 0xA8, 0x68, 0xAA, 0x60)


def _tables(a, d, allspots, level_spots, part) -> None:
    tb, flat = [], []
    for cs in CODES:
        tb.append(len(flat))
        flat += cs
    kinds = [lvl_kind | fb for (_, _, lvl_kind), fb in zip(allspots, d["fallback"])]
    fl = [flag_addr(lv, rm) for lv, rm, _ in allspots]
    a.label("taddr").b(*TIER_ADDR)
    a.label("tmax").b(*[len(c) for c in CODES])
    a.label("tbase").b(*tb)
    a.label("codes").b(*flat)
    if part == 5:
        a.label("slv").b(*[lv for lv, _, _ in level_spots])
        a.label("sroom").b(*[rm for _, rm, _ in level_spots])
        a.label("l9list").b(*d["l9"])
        a.label("foffs5").b(0, 23, 46)
        return
    a.label("foffs").b(0, 23, 46)
    a.label("bits").b(*[1 << i for i in range(8)])
    a.label("c2k").b(*c2k_table())
    a.label("fcode").b(*[c for c, _ in FILLER], HEART_CONTAINER)
    a.label("deck").b(*d["deck"])
    a.label("kind").b(*kinds)
    a.label("flo").b(*[x & 0xFF for x in fl])
    a.label("fhi").b(*[x >> 8 for x in fl])


# (owner 2026-12-11, a bug report: a cellar's Keese froze for good once Link took a bomb pack there) TakeItem ($7370,
# bank 1's power-on copy at $ABE0) holds every item a cave or cellar gives up for 128 frames ($0506 = $80, the world
# still meanwhile) - but bombs are never held up, so nothing counts $0506 down and the monsters stay still. The game's
# cellars never held bombs; the deck's do. Its first lines say the same in 3 bytes fewer, and those 3 skip the hold
# for bombs (the song and $0505 kept)
TAKE_AT = 0xABE0
TAKE_OLD = bytes.fromhex("a2088e0206c90ed005a2028e0206a612e005f00da2808e0605a2088e00068d0505")
TAKE_NEW = bytes.fromhex("a208c90ed002a2028e0206a612e005f010a2088e00068d0505aaf005a2808e0605")


def fix_bomb_hold(rom: bytearray) -> None:
    """TakeItem: no 128-frame hold (the world still) for bombs, never held up."""
    o = R.off(1, TAKE_AT)
    if rom[o:o + len(TAKE_NEW)] == TAKE_NEW:
        return
    R.expect(rom, o, TAKE_OLD, "TakeItem's start")
    rom[o:o + len(TAKE_NEW)] = TAKE_NEW


assert len(TAKE_OLD) == len(TAKE_NEW) == 0xAC01 - TAKE_AT


def apply(rom: bytearray, src: bytes, seed, hearts=0, dset: str = "1q", shrine=None, roar=None, relics=False) -> dict:
    """The deck's routines and hooks (after the dungeon shuffle); shrine: gambit.shrines.apply's (its prize)."""
    fix_bomb_hold(rom)
    d = make(seed, hearts, relics)
    level_spots, l9 = spots(src, bytes(rom), dset)
    armos = rom[R.off(4, ARMOS_TABLE)]
    a = code(space.next_free(rom, "bank5b"), d, level_spots, l9, armos, shrine, roar, relics)
    from . import relics as RL         # (DEAL in bank 8, placed with the gate's routines)
    RL.extend(rom, {FN_DEAL: "deal8"}, lambda org: code(org, d, level_spots, l9, armos, shrine, roar, relics, 8))
    assert space.alloc(rom, "bank5b", a.bytes()) == a.org
    L = a.labels
    R.expect(rom, R.off(5, ROOM_HOOK), ROOM_BYTES, "the room's item load")
    rom[R.off(5, ROOM_HOOK):R.off(5, ROOM_HOOK) + len(ROOM_BYTES)] = (
        bytes([0x20, L["room"] & 0xFF, L["room"] >> 8]) + b"\xEA" * (len(ROOM_BYTES) - 3))
    rv = R.off(5, REVEAL_HOOK[R.version(src)])
    R.expect(rom, rv - 9, REVEAL_BYTES, "a cleared room's item shown")
    rom[rv:rv + 4] = bytes([0x20, L["reveal"] & 0xFF, L["reveal"] >> 8, 0xEA])
    R.expect(rom, R.off(5, COAST_HOOK), COAST_BYTES, "the overworld's item")
    rom[R.off(5, COAST_HOOK):R.off(5, COAST_HOOK) + 4] = bytes([0x20, L["coast"] & 0xFF, L["coast"] >> 8, 0xEA])
    # (2026-12-03) the way into bank 5 sits at the same address in banks 4 and 5 (no fixed bank room): bank 4 runs
    # LDA #5 / JSR SWITCH, bank 5 JSR ARMOS5 / LDA #4 / JSR SWITCH, bank 4 the RTS
    t = Asm(ARMOS_GATE)
    t.b(0xA9, 0x05).abs(0x20, SWITCH).abs(0x20, L["armos5"]).b(0xA9, 0x04).abs(0x20, SWITCH).b(0x60)
    tb = t.bytes()
    for bank, lo, hi in ((4, 0, 5), (4, 13, 14), (5, 5, 13)):
        o = R.off(bank, ARMOS_GATE)
        R.expect(rom, o + lo, b"\xFF" * (hi - lo), f"bank {bank}'s room after its reset stub")
        rom[o + lo:o + hi] = tb[lo:hi]
    tr = ARMOS_GATE
    R.expect(rom, R.off(4, ARMOS_HOOK), ARMOS_BYTES, "the Armos item")
    rom[R.off(4, ARMOS_HOOK):R.off(4, ARMOS_HOOK) + 4] = bytes([0x20, tr & 0xFF, tr >> 8, 0xEA])
    return dict(deck=d, spots=level_spots + [(0, COAST_SCREEN, COAST), (0, armos, 0)], l9=l9,
                size=len(a.bytes()) + len(t.bytes()))


def model(d, recs, dealt, inv, spot, kinds):
    """The reference deal (what DEAL does): recs (20 spot bytes), dealt (set of cards) changed in place; inv:
    {page-$06 address: value}, taken: inv['taken'] (spots whose item Link took). Returns the item code."""
    if recs[spot]:
        return 0x28 if recs[spot] == BU_REC else 0x27 if recs[spot] >= RL_REC else recs[spot] & 0x1F
    tier = lambda k: inv.get(TIER_ADDR[k], 0) + (inv.get(0x75, 0) if k == K["boomerang"] else 0)
    av = [tier(k) for k in range(len(KINDS))]
    c2k = {c: k for k, cs in enumerate(CODES) for c in cs}
    for s in range(N_SPOTS):
        if recs[s] and s in inv.get("taken", ()) and (recs[s] & 0x1F) in c2k and av[c2k[recs[s] & 0x1F]]:
            av[c2k[recs[s] & 0x1F]] -= 1
    skip = False
    got = None
    for c, card in enumerate(d["deck"]):
        if c in dealt:
            continue
        if card == RL_KIND:              # (a relic: the model deals one while inv["relic"], its index)
            if inv.get("relic") is None:
                continue
            got = 0x27
            break
        if card == BU_KIND:
            if inv.get(0x7C, 8) >= 32:
                continue
            got = 0x28
            break
        if card == HC_KIND:
            if inv.get(0x6F, 0x22) >= 0xF0:
                continue
            got = HEART_CONTAINER
            break
        if card >= FILL_KIND:
            if card != FILL_KIND and kinds[spot] & FLOOR:
                skip = True
                continue
            got = FILLER[card - FILL_KIND][0]
            break
        if av[card]:
            av[card] -= 1
            continue
        if card == K["ladder"] and kinds[spot] & COAST:
            skip = True
            continue
        t = tier(card)
        if t >= len(CODES[card]):
            continue
        got = CODES[card][t]
        break
    if got is not None:
        dealt.add(c)
    else:
        if not skip and not inv.get(0x66) and (0x80 | LETTER) not in recs:
            got = LETTER
        elif kinds[spot] & FLOOR:
            got = BLUE_POTION
        else:
            got = kinds[spot] & 0x3F
    recs[spot] = BU_REC if got == 0x28 else (RL_REC | inv["relic"]) if got == 0x27 else 0x80 | got
    return got
