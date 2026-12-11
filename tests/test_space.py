"""python3 tests/test_space.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. (owner 2026-12-05) Bank 4's budget: with every
option that puts code in bank 4 on, each boss form the seed can pick (gambit.enemies2.FORMS) builds with at least
MARGIN bytes of "bank4" left, so a new form or feature too big for it fails here, not in a player's seed."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import space, enemies2 as E2, enemies as EN, rom as R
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
# (owner 2026-12-05: 72 picks now) bank 4's cost is each boss's form's own: one boss's form at a time (the others the
# defaults), then each boss's dearest form all together
picks = [dict(E2.DEFAULT_FORMS)] + [{**E2.DEFAULT_FORMS, b: f} for b, fs in E2.FORMS.items() for f in fs[1:]]
real = E2.variants


def measure(picks):
  for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for pick in picks:
        E2.variants = lambda seed, p=pick: p
        for seed, ow, dset in ((0, "gambit", "1q"), (1, "chaos", "2q"), (2, "gambit", "shapes")):
            left.clear()
            out = build(van, ow, "none", seed, "all", "on", dungeonset=dset, shrines=True, items=True, enemies=True,
                        mix="on", hard="on")
            # (owner 2026-12-05) each Aquamentus form's own hooks only: the plum's volley, the grey's shot
            plum = pick["aquamentus"] in ("plum", "dark")     # (owner 2026-12-11: the dark's Wizzrobe beams)
            assert (out[R.off(4, E2.ASHOT_AT):R.off(4, E2.ASHOT_AT) + 3] != E2.ASHOT_BYTES) == plum, pick
            dh = out[R.off(4, E2.DHIT_AT):R.off(4, E2.DHIT_AT) + 5] != E2.DHIT_BYTES       # (the stunned sword's check
            assert dh == (pick["dodongo"] in ("grey", "plum")), pick                     #  hooked: grey, plum)
            grey = pick["aquamentus"] == "grey"     # (owner 2026-12-06: frost too has no Bombamentus' shot)
            assert not grey or out[R.off(4, EN.AIM_AT):R.off(4, EN.AIM_AT) + 3] != EN.AIM_BYTES[:3], pick   # (the
            #  relics' ember hourglass hooks it too)
            k = tuple(sorted(pick.items()))
            worst[k] = min(worst.get(k, 1 << 16), left["now"])


measure(picks)
dearest = {b: min(fs, key=lambda f: worst[tuple(sorted({**E2.DEFAULT_FORMS, b: f}.items()))]) for b, fs in E2.FORMS.items()}
# (owner 2026-12-06) and with every boss stone dealt: their bank 4 stubs too
import gambit.relics as RL
_pick = RL.pick
def _stones(rng, exclude=()):
    out = _pick(rng, exclude)
    for t, ns in {1: [n for n in RL.STONE_HOOKS if RL.CATALOG[n][0] == 1], 2: ["stone of gleeok"], 3: ["stone of patra"]}.items():
        for k, n in enumerate(ns):
            out[RL.PER_TIER * (t - 1) + k] = n
    return out
RL.pick = _stones
measure([dearest])
RL.pick = _pick
measure([dearest])
E2.variants = real
print("bank 4 left at worst, by form:", worst)
assert all(v >= MARGIN for v in worst.values()), {k: v for k, v in worst.items() if v < MARGIN}
print("ok")
