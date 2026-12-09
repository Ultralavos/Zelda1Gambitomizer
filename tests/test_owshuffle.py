"""python3 tests/test_owshuffle.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). (Owner 2026-12-08) The
Overworld Shuffle's modes on every map, the Level 9 start, and Level 9's guard's number."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import overworld as O, letter as LT
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    spots = O.level_spots(van)
    for ow in ("gambit", "1q", "2q", "chaos"):
        q = 2 if ow == "2q" else 1
        for mode in O.OW_SHUFFLES:
            for seed in range(3):
                r = build(van, ow, "none", seed, owshuffle=mode, woodsword=seed == 1, start="level9" if seed == 2 else "normal",
                          triforces=str(seed + 3))
                lv = {r[O.B + s] >> 2: O.name(s) for s in range(128) if O.ways_in(r, s, q, True) and 1 <= r[O.B + s] >> 2 <= 9}
                assert sorted(lv) == list(range(1, 10)), (ow, mode, seed, lv)
                arm = O.name(r[O.ARMOS_SCREENS])           # (the Armos item's shuffle moves its screen's stairs to C5)
                lv0 = {k: arm if n == "C5" else n for k, n in lv.items()}
                if mode == "open":
                    assert all(set(O.ways_in(r, O.screen(lv[k]), q, True)) & O.OPEN_KINDS for k in range(1, 9)), (ow, seed, lv)
                if mode == "vanilla":
                    assert lv0 == spots[ow] if ow != "chaos" else \
                        all(lv0[k] in (spots[m][k] for m in spots) for k in lv0), (ow, seed, lv)
                if mode == "dungeons" and ow != "chaos":
                    assert set(lv0.values()) == set(spots[ow].values()), (ow, seed, lv)
                if seed == 2:
                    s9 = O.screen(lv[9])
                    assert r[O.START_SCREEN] in (s9, s9 + 16, O.H8), (ow, mode, O.name(r[O.START_SCREEN]), lv[9])
    print(var, "ok")
# the guard's check: Link's pieces against the number (0: none needed)
from gambit.asm import Asm
for need in range(9):
    a = Asm(0x8000)
    a.label("t")
    LT.tri_ge(a, need, "go", "x")
    a.b(0xA9, 0x01, 0x60).label("go").b(0xA9, 0x00, 0x60)
    assert a.bytes()
print("guard ok")
