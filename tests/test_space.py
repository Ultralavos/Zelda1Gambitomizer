"""python3 tests/test_space.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. (owner 2026-12-05) Bank 4's budget: with every
option that puts code in bank 4 on, each boss form the seed can pick (gambit.enemies2.FORMS) builds with at least
MARGIN bytes of "bank4" left, so a new form or feature too big for it fails here, not in a player's seed."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import space, enemies2 as E2
from gambit.build import build

MARGIN = 24
left = {}
orig = space.alloc


def alloc(rom, region, data):
    at = orig(rom, region, data)
    if region == "bank4":
        b, lo, hi = space.REGIONS[region]
        left["now"] = min(left.get("now", 1 << 16), hi - (at + len(data)))
    return at


space.alloc = alloc
worst = {}
picks = [dict(zip(E2.FORMS, c)) for c in itertools.product(*E2.FORMS.values())]
real = E2.variants
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for pick in picks:
        E2.variants = lambda seed, p=pick: p
        for seed, ow, dset in ((0, "gambit", "1q"), (1, "chaos", "2q"), (2, "gambit", "shapes")):
            left.clear()
            build(van, ow, "none", seed, "all", "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                  mix="on", hard="on")
            k = tuple(sorted(pick.items()))
            worst[k] = min(worst.get(k, 1 << 16), left["now"])
E2.variants = real
print("bank 4 left at worst, by form:", worst)
assert all(v >= MARGIN for v in worst.values()), worst
print("ok")
