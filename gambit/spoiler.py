"""(Owner 2026-12-08) The spoiler log: a text file with the seed's start screen, every entrance and what is there, the
secret amounts, the item deck, the relics, and the old men's, the shrines' and the shops' tables. gambit.build makes
it (SPOILER) from the finished ROM and the seed's own draws; the page offers it when Spoiler Log is on."""
from . import overworld as O

# (owner 2026-12-08) abbreviations, with a key at the top
DEST = {0x10: "Wood sword cave", 0x11: "Take any", 0x12: "White sword cave", 0x13: "Magical sword cave",
        0x14: "Any road", 0x15: "Hint cave", 0x16: "Money-making game", 0x17: "Door repair", 0x18: "Letter cave",
        0x19: "Hint cave", 0x1A: "Potion shop", 0x1B: "Hint cave", 0x1C: "Hint cave", 0x1D: "Shop A",
        0x1E: "Shop B", 0x1F: "Shop C", 0x20: "Shop D", 0x21: "Secret (medium)", 0x22: "Secret (large)",
        0x23: "Secret (small)", 0x0A: "Shrine A", 0x0B: "Shrine B", 0x0C: "Shrine C", 0x0D: "Shrine D"}
ITEM = {"white sword": "WS", "magical sword": "MS", "wood sword": "WdS", "blue candle": "BC", "red candle": "RC",
        "blue ring": "BR", "red ring": "RR", "bow": "Bow", "arrows": "Arr", "silver arrows": "SA", "boomerang": "Boom",
        "magic boomer": "MB", "power bracelet": "PB", "raft": "Raft", "ladder": "Lad", "recorder": "Rec",
        "wand": "Wand", "red book": "Book", "magic key": "MK", "key": "Key", "bait": "Bait", "bomb pack": "Bomb",
        "bomb upgrade": "BU", "magic shield": "Shld", "pity heart": "PH", "relic": "Relic"}
ITEM_KEY = [("WS / MS / WdS", "white / magical / wood sword"), ("BC / RC", "blue / red candle"), ("BR / RR", "blue / red ring"),
            ("Arr / SA", "arrows / silver arrows"), ("Boom / MB", "boomerang / magic boomerang"), ("PB", "power bracelet"),
            ("Lad", "ladder"), ("Rec", "recorder"), ("Book", "red book"), ("MK", "magic key"), ("Bomb", "bomb pack"),
            ("BU", "bomb upgrade"), ("Shld", "magic shield"), ("PH", "pity heart")]
SECRET_CAVES = ((0x23, 0x13, "Small"), (0x21, 0x11, "Medium"), (0x22, 0x12, "Large"))   # (destination, cave, name)
VANILLA_SECRETS = {0x13: 10, 0x11: 30, 0x12: 100}
FILLER = ("Blue potion", "Bomb pack", "Key", "5 rupees")
CARDS = {"sword": "Sword upgrade", "candle": "Candle upgrade", "ring": "Ring upgrade", "arrows": "Arrow upgrade",
         "boomerang": "Boomerang upgrade", "bracelet": "Power bracelet", "shield": "Magic shield", "book": "Book"}


def _title(t: str) -> str:
    return t[:1].upper() + t[1:]


def make(rom: bytes, seed, quest: int, opts: dict, special: dict) -> str:
    """opts: the seed's options (as drawn); special: {screen: name} the caves gambit.build put on potion shops (the
    relic shops, the book old man, the smuggler's hint)."""
    from . import offers as OF, deck as DK, relics as RL
    out = [f"GAMBITOMIZER SPOILER LOG", f"Seed {seed}", ""]
    out += [f"  {k}: {v}" for k, v in opts.items() if not k.startswith("_")] + [""]
    gz, rel = opts.get("gambitomize"), opts.get("relics")
    st = rom[O.START_SCREEN]
    out += ["START SCREEN", f"  {O.name(st)}", ""]
    out += ["ENTRANCES (screen: what is there - the way in)"]
    for s in range(128):
        w = O.ways_in(rom, s, quest, True)
        if not w:
            continue
        d = rom[O.B + s] >> 2
        what = special.get(s) or (f"Level {d}" if 1 <= d <= 9 else DEST.get(d, f"cave ${d:02X}"))
        out.append(f"  {O.name(s):4} {what} - {', '.join(w)}")
    out.append("")
    amounts = OF.secrets(seed) if gz else VANILLA_SECRETS
    out += ["SECRET AMOUNTS"] + [f"  {n}: {amounts[c]} rupees" for _, c, n in SECRET_CAVES] + [""]
    if gz:
        d = DK.make(seed, opts.get("_hearts", 0), rel)
        names = []
        for k in d["deck"]:
            if k < len(DK.KINDS):
                names.append(CARDS.get(DK.KINDS[k], _title(DK.KINDS[k])))
            elif k == DK.BU_KIND:
                names.append("Bomb upgrade")
            elif k == DK.RL_KIND:
                names.append("Relic")
            elif k == DK.HC_KIND:
                names.append("Heart container")
            else:
                names.append(FILLER[k - DK.FILL_KIND])
        out += ["ITEM DECK (in the order it deals)"] + [f"  {i + 1:2}. {n}" for i, n in enumerate(names)] + [""]
    if rel and any(RL.SEED):
        out.append("RELICS (tier: name - price)")
        for i, n in enumerate(RL.SEED):
            if n:
                out.append(f"  Tier {i // RL.PER_TIER + 1}: {RL.NAMES.get(n, _title(n))} - {RL.SEED_PRICES[i]} rupees")
        out.append("")
    if gz or opts.get("shrines"):       # (owner 2026-12-08: abbreviations in the tables only)
        out += ["KEY (the tables below)"] + ["  " + ", ".join(f"{a} {b}" for a, b in ITEM_KEY[r:r + 5])
                                             for r in range(0, len(ITEM_KEY), 5)]
        out += ["  Prices follow the item (BC35: a blue candle, 35 rupees)", ""]
    if gz:
        labels = list(OF.table(rel))
        ls, pr = OF.lines(seed, rel), OF.prices(seed)
        ab = lambda n: ITEM.get(n, _title(n))
        out.append("OLD MEN (by Link's level: what they offer, first to last; the first ones Link can take)")
        for lab, line in zip(labels, ls[0]):
            out.append(f"  Lv{lab:5} " + " ".join(ab(n) for n in line))
        out.append("")
        for kind in range(1, OF.KINDS):
            out.append(f"SHOP {'ABCD'[kind - 1]} (by Link's level: wares first to last, with prices)")
            for lab, line in zip(labels, ls[kind]):
                out.append(f"  Lv{lab:5} " + " ".join(f"{ab(n)}{pr[kind - 1][n]}" for n in line))
            out.append("")
    if opts.get("shrines"):
        sl = OF.shrine_lines(seed, rel)
        ab = lambda n: ITEM.get(n, _title(n))
        out.append("SHRINE PRIZES (by Link's level: first to last)")
        for lv in range(1, 14):
            out.append(f"  Lv{lv:<5} " + " ".join(ab(n) for n in sl[lv]))
        out.append("  Lv14-16 " + " ".join(ab(n) for n in sl[0]))
        out.append("")
    return "\n".join(out) + "\n"
