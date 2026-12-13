"""The hints (owner 2026-12-07): every vanilla hint gone; the seed's own, set when the seed is made.

The pool (each kind only when its option is on; picked at random, no two the same where it can be):
  the item deck   "IN YOUR ITEM DECK / I SAW X / AND Y."            (Gambitomize: the deck's unique cards)
  relics          "BE ON THE LOOKOUT FOR / X / AND Y."              (Relics: the seed's relics)
  shrines         "LOOK FOR X / OR Y / IN THE SHRINES."             (Shrines: the most common prizes)
  bosses          "THE DIGDOGGERS / WILL BECOME / FROST."           (New Enemies: the seed's boss forms)
  levels          "LEVEL 5 IS / UP ON DEATH MOUNTAIN."              (where each level's entrance is, by area)
Who says them:
  the pay-me caves  (two, three prices each: six hints, all different) each price rolled 5-55
  the levels' old men (1-8, not the Choose Wisely ones: they offer their gambit) a hint, free
  Level 9's old men  (not the guard, not the gambit's) where Zelda is, and Ganon: the quadrant of Level 9's map
How: the hints' words live in bank 9 (bank 1, the game's words', is full). A hint is a quote number past the game's
  ($29 up: HINT0, past the book old man's); the text box's two reads of a quote's byte (bank 1 $8848 and $8858: LDA ($00),Y / AND #...) become
  JSRs to FETCH (in the room the vanilla pay-me hints' words leave, quotes $0A-$0D): a game quote's byte as before,
  a hint's from bank 9 through the gate and TO9 (HCHR: its pointer, the byte Y). The pay-me caves' quotes by price (bank 1
  $893B: three for cave $0B, three for $0C) and the levels' persons' quotes by type ($8A1B levels 1, 2, 5, 7;
  $8A61 3, 4, 6, 8; $8A80 9) are the hints' numbers."""
import random

from . import rom as R, space
from .asm import Asm

HINT0 = 0x2A                            # the first hint's quote number (the game has $00-$25; the book old man's
                                        # $26-$28, gambit.relics: owner 2026-12-07, $26 had his line the first hint;
                                        # $29 the relic shops', owner 2026-12-09)
FETCH_AT = (0x8848, 0x8858)             # bank 1: the text box's reads: LDA ($00),Y / AND #$3F, AND #$C0
FETCH_BYTES = (bytes.fromhex("b100293f"), bytes.fromhex("b10029c0"))
FREE_LO, FREE_HI = 0x81AE, 0x8241       # bank 1: quotes $0A-$0D's words (the vanilla pay-me hints): "q0a"
PAY_TABLE, PAY_BYTES = 0x893B, bytes.fromhex("14141614181a")
PERSONS = {0x8A1B: "levels 1, 2, 5, 7", 0x8A61: "levels 3, 4, 6, 8"}
PERSON_HINTS = (0, 1, 2, 3, 5, 7)       # the old men's types ($4B + i) in those tables: $4F the bomb seller, $51 the
                                        # mugger keep theirs
L9_TABLE = 0x8A80                       # Level 9: $4B the guard (his own), $4C-$4E
PAY_CAVES = (0x0B, 0x0C)                # the cave table's pay-me caves (dests $1B, $1C)
PRICE_LO, PRICE_HI = 5, 55                 # (owner 2026-12-09: was 5-100)
FN_HCHR = 0x37
N_PAY, Z_ID, G_ID, P0 = 6, 6, 7, 8      # hint numbers: the pay-me six, Zelda's, Ganon's, the persons' from 8

DECK_NAMES = {"sword": "A SWORD", "candle": "A CANDLE", "ring": "A RING", "arrows": "ARROWS",
              "boomerang": "A BOOMERANG", "raft": "THE RAFT", "bait": "BAIT", "recorder": "THE RECORDER",
              "bracelet": "THE BRACELET", "shield": "THE MAGIC SHIELD", "book": "THE BOOK", "wand": "THE WAND",
              "ladder": "THE LADDER", "magic key": "THE MAGIC KEY"}
SHRINE_NAMES = {"red candle": "THE RED CANDLE", "magical sword": "THE MAGIC SWORD", "silver arrows": "SILVER ARROWS",
                "red ring": "THE RED RING", "magic key": "THE MAGIC KEY", "wand": "THE WAND", "bow": "THE BOW",
                "relic": "A RELIC"}
SHORT = {"Stone of the Broken Shield": "BROKEN SHIELD STONE", "Amulet of Blast Protection": "BLAST AMULET",
         "Bomb Bag of Replenishment": "REPLENISHING BAG", "Pouch of Extra Potions": "EXTRA POTION POUCH",
         "Glasses of True Sight": "TRUE SIGHT GLASSES", "Stone of Bombsmithing": "BOMBSMITH STONE",
         "Stone of the Dueling Wizard": "WIZARD DUEL STONE", "Power Potion Powder": "POWER POWDER",
         "Defense Potion Powder": "DEFENSE POWDER"}     # (owner 2026-12-09: "AND X." in 24)
BOSSES = {"digdogger1": "LONE DIGDOGGERS", "dodongo": "DODONGOS", "aquamentus": "AQUAMENTUS", "digdogger": "DIGDOGGERS", "patra": "PATRAS",
          "gleeok": "GLEEOKS", "manhandla": "MANHANDLAS"}
FORM_NAMES = {"grey": "GREY", "dark": "DARK", "plum": "PLUM", "frost": "FROST", "jade": "JADE", "gold": "GOLD",
              "purple": "PURPLE", "firebat": "FIREBAT", "rose": "ROSE"}
GUARD_ROW = 24


def quadrant(cell, cells) -> str:
    """NORTHEAST etc.: the cell's quarter of the cells' box (rows: north up)."""
    xs, ys = [c % 16 for c in cells], [c // 16 for c in cells]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return ("NORTH" if cell // 16 <= cy else "SOUTH") + ("EAST" if cell % 16 > cx else "WEST")


def pool(seed, rom, opts: dict) -> list:
    """The seed's hints: [(kind, rows)], shuffled by the seed."""
    from . import secret as SC, overworld as O
    r = random.Random(f"gambitomizer {seed} hints")
    out = []
    if opts.get("deck"):
        from . import deck as DK
        d = DK.make(seed, opts.get("hearts", 0), opts.get("relics"))
        uniq = sorted({DK.KINDS[k] for k in d["deck"] if k < len(DK.KINDS)})
        r.shuffle(uniq)
        for k in range(0, len(uniq), 2):
            two = uniq[k:k + 2]
            rows = ["IN YOUR ITEM DECK", "I SAW " + DECK_NAMES[two[0]]]
            rows += ["AND " + DECK_NAMES[two[1]] + "."] if len(two) > 1 else []
            if len(two) == 1:
                rows[-1] += "."
            out.append(("deck", rows))
    if opts.get("relics"):
        from . import relics as RL
        names = [SHORT.get(RL.NAMES[n], RL.NAMES[n]).upper() for n in RL.SEED if n]
        r.shuffle(names)
        for k in range(0, len(names) - 1, 2):
            a, b = sorted(names[k:k + 2], key=len, reverse=True)          # (the longer one alone on its row)
            out.append(("relics", ["BE ON THE LOOKOUT FOR", a, "AND " + b + "."]))
    if opts.get("shrines"):
        from . import offers as OF
        count = {}
        for line in OF.shrine_lines(seed, opts.get("relics")):
            for k, n in enumerate(line[:2]):
                count[n] = count.get(n, 0) + 2 - k
        top = sorted(count, key=lambda n: (-count[n], n))
        if len(top) >= 2:
            out.append(("shrines", [f"LOOK FOR {SHRINE_NAMES[top[0]]}", f"OR {SHRINE_NAMES[top[1]]}",
                                    "IN THE SHRINES."]))
        if len(top) >= 4:
            out.append(("shrines", [f"LOOK FOR {SHRINE_NAMES[top[2]]}", f"OR {SHRINE_NAMES[top[3]]}",
                                    "IN THE SHRINES."]))
    if opts.get("enemies"):
        from . import enemies2 as E2
        var = E2.variants(seed)
        for b, f in var.items():
            if b == "patra2":
                continue
            if b == "patra" and f != var["patra2"]:     # (owner 2026-12-09: each Patra its own form)
                out.append(("bosses", ["THE PATRAS WILL BECOME", f"{FORM_NAMES[f]} AND", FORM_NAMES[var["patra2"]] + "."]))
                continue
            if b == "gohma":
                a, c = f.split("/")
                out.append(("bosses", ["THE BLUE AND RED GOHMAS", f"WILL BECOME {FORM_NAMES[a]}",
                                       f"AND {FORM_NAMES[c]}."]))
            else:
                out.append(("bosses", [f"THE {BOSSES.get(b, b.upper() + 'S')}", "WILL BECOME", FORM_NAMES[f] + "."]))
    quest = opts.get("quest", 1)
    for lv in range(1, 10):
        at = [s for s in range(128) if rom[O.B + s] >> 2 == lv]
        open_ = [s for s in at if O.ways_in(rom, s, quest, True)]
        if open_ or at:
            s = (open_ or at)[0]
            out.append(("levels", [f"LEVEL {lv} IS", SC.HEAD[SC.REGION[s]]]))
    r.shuffle(out)
    for _, rows in out:
        assert len(rows) <= 3 and all(len(x) <= 24 for x in rows), rows
    return out


def deal(seed, hints: list, n: int) -> list:
    """n hints for the pay-me caves (all different) and the persons: the pay-me six first, kinds spread out."""
    by = {}
    for h in hints:
        by.setdefault(h[0], []).append(h)
    kinds = list(by)
    random.Random(f"gambitomizer {seed} hint deal").shuffle(kinds)
    order = []
    while any(by.values()):
        for k in kinds:
            if by[k]:
                order.append(by[k].pop(0))
    return [order[k % len(order)] for k in range(n)] if order else []


def apply(rom: bytearray, seed, opts: dict, world=None, choice=None, extra=()) -> None:
    """The hint numbers into the caves' and persons' tables, the pay-me prices, the text box's FETCH; bank 9's
    words and HCHR (built when relics are dealt: gambit.relics.install). world: the levels (gambit.dungeons.LAST)
    for Level 9's old men; choice: Level 9's gambit old man's room."""
    from . import relics as RL, offers as OF
    b1 = lambda a: R.off(1, a)
    rng = random.Random(f"gambitomizer {seed} hint prices")
    # the pay-me caves: six hints, their prices
    R.expect(rom, b1(PAY_TABLE), PAY_BYTES, "the pay-me caves' quotes")
    from .relics import BOOK_Q, THANKS_Q, INSCRIBE_Q, RELIC_Q
    assert HINT0 > max(BOOK_Q, THANKS_Q, INSCRIBE_Q, RELIC_Q), "the hints' quotes over the book old man's"
    rom[b1(PAY_TABLE):b1(PAY_TABLE) + N_PAY] = bytes(2 * (HINT0 + k) for k in range(N_PAY))
    for c in PAY_CAVES:
        for k in range(3):
            rom[OF.CAVE_PRICES + 3 * c + k] = rng.randint(PRICE_LO, PRICE_HI)
    # the levels' old men: a hint each type (P0 on)
    nid = P0
    for t in PERSONS:
        for i in PERSON_HINTS:
            rom[b1(t) + i] = 2 * (HINT0 + nid)
            nid += 1
    # Level 9's: Zelda's and Ganon's quadrants by the old men there (not the guard, not the gambit's)
    l9 = _level9(world, choice)
    for k, i in enumerate((1, 2, 3)):
        rom[b1(L9_TABLE) + i] = 2 * (HINT0 + (l9["who"].get(i, Z_ID if k != 1 else G_ID)))
    # FETCH in the vanilla pay-me hints' room (their words gone)
    rom[b1(FREE_LO):b1(FREE_HI)] = b"\xFF" * (FREE_HI - FREE_LO)
    from .relics import GATE
    a = Asm(space.next_free(rom, "q0a"))
    a.label("f1").abs(0x20, "f").b(0x29, 0x3F, 0x60)
    a.label("f2").abs(0x20, "f").b(0x29, 0xC0, 0x60)
    a.label("f").abs(0xAD, 0x0415).b(0xC9, 2 * HINT0).br(0xB0, "h").b(0xB1, 0x00, 0x60)
    a.label("h").b(0x8A, 0x48, 0x98, 0x48, 0xA2, FN_HCHR).abs(0x20, GATE).b(0x85, 0x0B, 0x68, 0xA8, 0x68, 0xAA)
    a.b(0xA5, 0x0B, 0x60)
    assert space.alloc(rom, "q0a", a.bytes()) == a.org
    for at, old, lab in zip(FETCH_AT, FETCH_BYTES, ("f1", "f2")):
        R.expect(rom, b1(at), old, "the text box's read")
        L = a.labels[lab]
        rom[b1(at):b1(at) + 4] = bytes([0x20, L & 0xFF, L >> 8, 0xEA])
    n = nid
    RARE_Q[0] = HINT0 + N_PAY + 2 + (n - P0)    # (owner 2026-12-11: extra words past the hints': gambit.rare's)
    RL.extend9(rom, {FN_HCHR: "hchr"}, lambda org: _bank9(org, seed, rom, opts, l9, n, extra))


def _level9(world, choice) -> dict:
    """{who: {table index: hint number}, zelda: cell, ganon: cell, cells}: Level 9's old men (types $4C-$4E) bar the
    gambit's room, the first Zelda's, the next Ganon's."""
    out = {"who": {}, "zelda": None, "ganon": None, "cells": []}
    if world is None:
        return out
    from zora.model.enums import RoomType
    lv = next((l for l in world.levels if l.level_num == 9), None)
    if lv is None:
        return out
    rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
    out["cells"] = list(rooms)
    # (2026-12-09, seed 830604917: "Ganon lurks in the southeast", he was in the northeast) who is in the room, first:
    # the room types stay where the level's shape had them when Ganon (and Zelda) are moved
    who = lambda t: next((c for c, r in rooms.items() if int(r.enemy) == t), None)
    out["zelda"] = who(0x37)
    if out["zelda"] is None:
        out["zelda"] = next((c for c, r in rooms.items() if r.room_type == RoomType.ZELDA_ROOM), None)
    if out["zelda"] is None:            # (owner 2026-12-12: the old man boss's seeds - his room, the way to her)
        from . import omb as OB
        out["zelda"] = OB.LAST.get("room")
    out["ganon"] = who(0x3E)
    if out["ganon"] is None:
        out["ganon"] = next((c for c, r in rooms.items() if r.room_type == RoomType.GANON_ROOM), None)
    from . import omb as OB
    men = sorted(c for c, r in rooms.items() if r.is_person and 0x4C <= int(r.enemy) <= 0x4E and c != choice
                 and c != OB.LAST.get("room"))      # (owner 2026-12-12: the old man boss isn't a hint's)
    for k, c in enumerate(men[:2]):
        out["who"][int(rooms[c].enemy) - 0x4B] = (Z_ID, G_ID)[k]
    return out


def _bank9(org, seed, rom, opts, l9, n, extra=()) -> Asm:
    """HCHR, bank 9 (the gate's argument, at $0106 + S, the byte's index; $0415 the hint's quote x 2): its byte; the words."""
    from . import offers as OF
    hints = pool(seed, rom, opts)
    dealt = deal(seed, hints, N_PAY + n - P0)        # (the pay-me six, then the persons': repeats only when used up)
    texts = [rows for _, rows in dealt[:N_PAY]]
    while len(texts) < N_PAY:
        texts.append(["THIS AIN'T ENOUGH", "TO TALK."])
    cells = l9["cells"]
    zq = quadrant(l9["zelda"], cells) if l9["zelda"] is not None and cells else "NORTH"
    gq = quadrant(l9["ganon"], cells) if l9["ganon"] is not None and cells else "NORTH"
    texts.append(["ZELDA AWAITS IN THE", zq + "."])
    texts.append(["GANON LURKS IN THE", gq + "."])
    texts += [rows for _, rows in dealt[N_PAY:]] or [["IT'S A SECRET", "TO EVERYBODY."]] * (n - P0)
    assert HINT0 + len(texts) == RARE_Q[0], (len(texts), RARE_Q)
    texts += [list(t) for t in extra]   # (owner 2026-12-11: gambit.rare's old men, RARE_Q on)
    assert 2 * (HINT0 + len(texts)) <= 0x100
    LAST[:] = texts
    a = Asm(org)
    a.label("hchr").b(0xBA).abs(0xAD, 0x0415).b(0x38, 0xE9, 2 * HINT0, 0x4A, 0xA8)
    a.abs(0xB9, "hlo").b(0x85, 0x0A).abs(0xB9, "hhi").b(0x85, 0x0B)
    a.abs(0xBD, 0x0106).b(0xA8, 0xB1, 0x0A).abs(0x9D, 0x0106).b(0x60)
    words = [OF.words(t) for t in texts]
    a.label("hlo")
    a.out += [("lo", f"w{k}") for k in range(len(words))]
    a.label("hhi")
    a.out += [("hi", f"w{k}") for k in range(len(words))]
    for k, w in enumerate(words):
        a.label(f"w{k}").b(*w)
    return a


LAST = []                               # (the last build's hints' words, by number: tests, the spoiler)
RARE_Q = [None]                         # (the first quote past the hints': gambit.rare's words)
