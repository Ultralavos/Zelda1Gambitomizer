"""(Owner 2026-12-08) The spoiler log: a text file with the seed's start screen, every entrance and what is there, the
secret amounts, the item deck and the relics (owner: no tables). gambit.build makes it (SPOILER) from the finished ROM and the seed's own draws; the page offers it when Spoiler Log is on."""
from . import overworld as O

DEST = {0x10: "Wood sword cave", 0x11: "Take any", 0x12: "White sword cave", 0x13: "Magical sword cave",
        0x14: "Any road", 0x15: "Hint cave", 0x16: "Money-making game", 0x17: "Door repair", 0x18: "Letter cave",
        0x19: "Hint cave", 0x1A: "Potion shop", 0x1B: "Hint cave", 0x1C: "Hint cave", 0x1D: "Shop A",
        0x1E: "Shop B", 0x1F: "Shop C", 0x20: "Shop D", 0x21: "Secret (medium)", 0x22: "Secret (large)",
        0x23: "Secret (small)", 0x0A: "Shrine A", 0x0B: "Shrine B", 0x0C: "Shrine C", 0x0D: "Shrine D"}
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
    return "\n".join(out) + "\n"
