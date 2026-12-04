"""python3 tests/test_scaling.py : needs GAMBIT_PRG0 (and GAMBIT_PRG1). Enemy / Boss Health and Levels (owner
2026-12-04): Normal changes nothing; each kind's health moves within the range, 0-15, never the Dodongos' or
Ganon's; the levels within theirs (Lv3-16); a seed's draw is its own."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gambit.build import build
from gambit import scaling as SC, rom as R

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    if not os.environ.get(var):
        continue
    van = open(os.environ[var], "rb").read()
    base = build(van, "gambit", "none", 5, enemies=True, leveling="on")
    assert build(van, "gambit", "none", 5, enemies=True, leveling="on", ehp="normal", elv="normal",
                 bhp="normal", blv="normal") == base
    at = R.off(7, SC.HP_TABLE)
    nib = lambda rom, t: rom[at + t // 2] >> 4 if t % 2 == 0 else rom[at + t // 2] & 15
    for k in ("2", "4"):
        seen = set()
        for seed in range(6):
            ref = build(van, "gambit", "none", seed, enemies=True, leveling="on")
            out = build(van, "gambit", "none", seed, enemies=True, leveling="on", ehp=k, bhp=k, elv="2", blv="2")
            for fams in (SC.ENEMY_HP, SC.BOSS_HP):
                for ts in fams.values():              # (a kind moves as one, 0-15)
                    fits = [o for o in range(-int(k), int(k) + 1)
                            if all(nib(out, t) == max(0, min(15, nib(ref, t) + o)) for t in ts)]
                    assert fits, ts
                    seen.add(fits[0])
            for t in (0x31, 0x32, 0x3E):              # Dodongos and Ganon never
                assert nib(out, t) == nib(ref, t), hex(t)
            lv = SC.CUR["lv"]
            assert all(abs(o) <= 2 for o in lv.values()) and any(lv.values())
        assert max(seen) > 0 and min(seen) < 0, seen
    print(var, "ok")
