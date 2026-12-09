"""The letter (owner 2026-12-02; Legend of Link's bribe): a thing Link uses up.

  Level 9's guard  without the letter: "USUALLY I'M GONE. MOST / WAIT TO COME HERE WITH / 8 TRIFORCE PIECES."; with
                   it: "AN OLD WOMAN CAME BY / EARLIER, BUT I WOULDN'T / LET HER IN." With the letter on B, B in his
                   room: he takes it, his shutter opens (the secret's tune) and he leaves; his room remembers it (its
                   item bit, $10: no item there). With all 8 pieces he is gone, as in the vanilla game.
  The potion shops  showing the letter opens them for good (the file's $067B bit 2) and the letter is gone.
  The deck          deals the letter once, when it runs empty (gambit.deck: a spot's record keeps it).

How (no cost in play): bank 1.
  InitUnderworldPerson's guard check ($8AA1: LDA $0671 / CMP #$FF) -> JSR GCHK: Z set, he goes (8 pieces, or
    bribed: levels 7-9's room memory, $077F + room, bit $10); else, with the letter, his words are the letter's.
  Link's B (bank 5 $B2B7 in PRG0: JSR UseItem, only when B is pressed) -> JSR USEB: the letter on B, Level 9, Link has
    it, the guard in the room (an object of type $4B): the bribe; else UseItem, as the game.
  The potion shop: its open test ($86F1: LDA $0666 / CMP #2 / BEQ) reads $067B bit 2; its show ($8714: INC $0666)
    -> JSR SHOW: the letter gone, the shops open.
Words: quote $22 (the guard's) -> his new words; the letter's words under quote $07 (the grave old man's, who says
$16 now: gambit.offers.tri_hints). Code and words where bank 1 has room: its free runs and the old rooms of quotes
$01 and $07 (gambit.space), best fit."""
from . import rom as R, space
from .asm import Asm

GUARD_TYPE, POTION_TYPE = 0x4B, 0x74
LETTER, B_ITEM, POTION_SLOT, LETTER_SLOT = 0x0666, 0x0656, 0x07, 0x0F
OPEN = (0x067B, 0x04)                   # the file's potion shops open (gambit.deck.FLAG's bit 2)
L9_FLAGS = 0x077F                       # levels 7-9's room memory (gambit.deck.ROOM_FLAGS + $100)
GUARD_CHECK, GUARD_BYTES = 0x8AA1, bytes.fromhex("ad7106c9ff")
USE_B = bytes.fromhex("a5f82940f00320")         # bank 5 ($B2B1 in PRG0): B pressed -> JSR UseItem
OPEN_TEST, OPEN_BYTES = 0x86F1, bytes.fromhex("ad6606c902f024")
SHOW, SHOW_BYTES = 0x8714, bytes.fromhex("ee6606")
GUARD_QUOTE, LETTER_QUOTE = 0x22, 0x07
GUARD_WORDS = ["USUALLY I'M GONE. MOST", "PEOPLE DON'T COME WITH", "LESS THAN 8 TRIFORCES."]   # (owner 2026-12-07)
LETTER_WORDS = ["AN OLD WOMAN CAME BY", "EARLIER, BUT I WOULDN'T", "LET HER IN."]   # (rows: 62 bytes)


def tri_ge(a, need: int, go: str, tag: str) -> None:
    """(Owner 2026-12-08: Level 9's triforces) To go if Link holds at least need pieces ($0671's bits; A, Y used)."""
    if need == 0:
        a.abs(0x4C, go)
    elif need == 8:
        a.abs(0xAD, 0x0671).b(0xC9, 0xFF).br(0xF0, go)
    else:
        a.abs(0xAD, 0x0671).b(0xA0, 0x00)
        a.label(tag + "l").b(0x0A).br(0x90, tag + "n").b(0xC8)
        a.label(tag + "n").b(0xC9, 0x00).br(0xD0, tag + "l")
        a.b(0xC0, need).br(0xB0, go)


def gchk(org, bribe: bool = True, need: int = 8):
    a = Asm(org)
    a.label("gchk")
    tri_ge(a, need, "go", "t")
    a.b(0xA4, 0xEB).abs(0xB9, L9_FLAGS).b(0x29, 0x10).br(0xD0, "go")
    if bribe:
        a.abs(0xAD, LETTER).br(0xF0, "no").b(0xA9, 2 * LETTER_QUOTE).abs(0x8D, 0x0415)
    a.label("no").b(0xA9, 0x01, 0x60)                                  # (Z clear: he stays)
    a.label("go").b(0xA9, 0x00)                                         # (Z set: he goes)
    a.label("r").b(0x60)
    return a


def useb(org, use_item):
    """(bank 5) B pressed: the letter on B in Level 9 with the guard there -> the bribe; else UseItem."""
    a = Asm(org)
    a.label("useb").abs(0xAD, B_ITEM).b(0xC9, LETTER_SLOT).br(0xD0, "go")
    a.b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "go")
    a.abs(0xAD, LETTER).br(0xF0, "go").b(0xA2, 0x01)
    a.label("lp").abs(0xBD, 0x034F).b(0xC9, GUARD_TYPE).br(0xF0, "him").b(0xE8, 0xE0, 0x0C).br(0xD0, "lp")
    a.label("go").abs(0x4C, use_item)
    a.label("him").b(0xA9, 0x00).abs(0x8D, LETTER).b(0x95, 0xAC)                         # the letter: his; he goes
    a.b(0xA9, POTION_SLOT).abs(0x8D, B_ITEM)
    a.b(0xA4, 0xEB).abs(0xB9, L9_FLAGS).b(0x09, 0x10).abs(0x99, L9_FLAGS)                # his room remembers it
    a.b(0xA9, 0x01).abs(0x8D, 0x04CE).abs(0x20, 0xFEB1)                                 # his shutter opens
    a.b(0xA9, 0x04).abs(0x8D, 0x0602).b(0x60)                                           # the secret's tune
    return a


def show(org):
    a = Asm(org)
    a.label("show").b(0xA9, 0x00).abs(0x8D, LETTER).abs(0xAD, OPEN[0]).b(0x09, OPEN[1]).abs(0x8D, OPEN[0]).b(0x60)
    return a


REGIONS = ("bank1", "bank1b", "bank1c", "bank1d", "bank1e", "q01", "q07")


def _place(rom, sizes: dict) -> dict:
    """Best fit, largest first: {name: (region, address)}."""
    left = {r: space.REGIONS[r][2] - space.next_free(rom, r) for r in REGIONS}
    nxt = {r: space.next_free(rom, r) for r in REGIONS}
    out = {}
    for name, n in sorted(sizes.items(), key=lambda kv: -kv[1]):
        fit = [r for r in REGIONS if left[r] >= n]
        assert fit, f"bank 1: no room for the letter's {name} ({n} bytes; {left})"
        r = min(fit, key=lambda r: left[r])
        out[name] = (r, nxt[r])
        nxt[r] += n
        left[r] -= n
    return out


def apply(rom: bytearray, bribe: bool = True, need: int = 8) -> dict:
    """bribe (owner 2026-12-03: the Shrines option): the guard takes the letter and his words change for it; off,
    he goes only with 8 pieces (no letter words, no bribe). need (owner 2026-12-08): the pieces he lets Link in with
    (0: he is never there); his words say it."""
    from .offers import QUOTES, words
    b1 = lambda x: R.off(1, x)
    for q in (0x01, 0x07):              # the two quotes' old rooms: free ($01's words moved, gambit.offers; $07's
        lo, hi = space.REGIONS[f"q{q:02x}"][1:]   #  is the letter's, below)
        p = rom[b1(QUOTES) + 2 * q] | rom[b1(QUOTES) + 2 * q + 1] << 8
        if q == 0x01 and p == lo:       # (Gambitomize off: the sword caves say it still)
            space.close(rom, "q01")
            continue
        R.expect(rom, b1(hi - 1), bytes([rom[b1(hi - 1)] | 0xC0]), f"quote ${q:02X}'s room")
        rom[b1(lo):b1(hi)] = b"\xFF" * (hi - lo)
    gw = GUARD_WORDS[:2] + [GUARD_WORDS[2].replace("8", str(need))]
    texts = {"guard words": words(gw), "letter words": words(LETTER_WORDS)}
    sizes = {k: len(v) for k, v in texts.items()}
    sizes.update(gchk=len(gchk(0, bribe, need).bytes()), show=len(show(0).bytes()))
    at = _place(rom, sizes)
    a = lambda k: at[k][1]
    code = {"gchk": gchk(a("gchk"), bribe, need), "show": show(a("show"))}
    blobs = dict(texts, **{k: c.bytes() for k, c in code.items()})
    for k in sorted(blobs, key=lambda k: a(k)):
        assert space.alloc(rom, at[k][0], blobs[k]) == a(k), k
    for q, k in ((GUARD_QUOTE, "guard words"), (LETTER_QUOTE, "letter words")):
        rom[b1(QUOTES) + 2 * q:b1(QUOTES) + 2 * q + 2] = bytes([a(k) & 0xFF, a(k) >> 8])
    jsr = lambda t: bytes([0x20, t & 0xFF, t >> 8])
    for addr, old, new in ((GUARD_CHECK, GUARD_BYTES, jsr(a("gchk")) + b"\xEA\xEA"),
                           (OPEN_TEST, OPEN_BYTES, bytes([0xAD, OPEN[0] & 0xFF, OPEN[0] >> 8, 0x29, OPEN[1], 0xD0, 0x24])),
                           (SHOW, SHOW_BYTES, jsr(a("show")))):
        R.expect(rom, b1(addr), old, f"bank 1 ${addr:04X}")
        rom[b1(addr):b1(addr) + len(old)] = new
    _keep_open(rom, need)
    if not bribe:
        return {k: a(k) for k in at}
    b5 = R.off(5, 0x8000)
    hit = rom.find(USE_B, b5, b5 + 0x4000)
    assert hit > 0 and rom.find(USE_B, hit + 1, b5 + 0x4000) < 0, "Link's B: JSR UseItem"
    j = hit + len(USE_B) - 1
    use_item = rom[j + 1] | rom[j + 2] << 8
    from .shrines import _alloc5
    u = _alloc5(rom, lambda org: useb(org, use_item)).org      # (bank 5's first region with room)
    rom[j:j + 3] = jsr(u)
    return dict({k: a(k) for k in at}, useb=u)


# (owner 2026-12-05) Coming back into the guard's room through his shutter (from the north) with him gone, the
# game closes it behind Link (bank 5 $8820: the door behind him, JSR $7013, AND the open doors -> $55, closed in
# turn) and nothing opens it again: Level 9's room above its start room (LevelInfo's StartRoomId, $6BAD), with all
# 8 pieces or bribed (its item bit), closes none.
BEHIND = bytes.fromhex("a598855320137025ee8555")   # (LDA $98 / STA $53 / JSR $7013 / AND $EE / STA $55)
START_ROOM = 0x6BAD


def _keep_open(rom: bytearray, need: int = 8) -> None:
    from .shrines import _alloc5
    b5 = R.off(5, 0x8000)
    hit = rom.find(BEHIND, b5, b5 + 0x4000)
    assert hit > 0 and rom.find(BEHIND, hit + 1, b5 + 0x4000) < 0, "the door behind Link"

    def make(org):
        k = Asm(org)
        k.label("behind").abs(0x20, 0x7013).b(0x48, 0x98, 0x48)
        k.b(0xA5, 0x10, 0xC9, 0x09).br(0xD0, "keep")
        k.abs(0xAD, START_ROOM).b(0x38, 0xE9, 0x10, 0xC5, 0xEB).br(0xD0, "keep")
        tri_ge(k, need, "none", "t")
        k.b(0xA4, 0xEB).abs(0xB9, L9_FLAGS).b(0x29, 0x10).br(0xD0, "none")
        k.label("keep").b(0x68, 0xA8, 0x68, 0x60)
        k.label("none").b(0x68, 0xA8, 0x68, 0xA9, 0x00, 0x60)
        return k
    org = _alloc5(rom, make).org
    rom[hit + 4:hit + 7] = bytes([0x20, org & 0xFF, org >> 8])
