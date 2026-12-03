"""python3 tests/test_letter.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). The letter, used up
(gambit.letter): Level 9's guard's words and hooks, the potion shops'."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import letter as LT, offers as OF, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    b1 = lambda x: R.off(1, x)
    for ow, kw in (("gambit", {}), ("1q", dict(shrines=True, leveling="on")), ("chaos", dict(shrines=True)),
                   ("2q", dict(shrines=True, dungeonset="shapes", dungeons="all"))):
        for seed in range(4):
            out = build(van, ow, "none", seed, **kw)
            for q, rows in ((LT.GUARD_QUOTE, LT.GUARD_WORDS), (LT.LETTER_QUOTE, LT.LETTER_WORDS)):
                p = out[b1(OF.QUOTES) + 2 * q] | out[b1(OF.QUOTES) + 2 * q + 1] << 8
                w = OF.words(rows)
                assert out[b1(p):b1(p) + len(w)] == w, (ow, seed, hex(q))
            for at, n in ((LT.GUARD_CHECK, 5), (LT.SHOW, 3)):
                assert out[b1(at)] == 0x20, hex(at)
            assert out[b1(LT.OPEN_TEST):b1(LT.OPEN_TEST) + 7] == bytes([0xAD, 0x7B, 0x06, 0x29, 0x04, 0xD0, 0x24])
            ub = van.find(LT.USE_B) + len(LT.USE_B) - 1      # (the bribe: with Shrines only, owner 2026-12-03)
            assert (out[ub + 1:ub + 3] != van[ub + 1:ub + 3]) == bool(kw.get("shrines")), (ow, seed)
            # the grave's old quote is the letter's: the grave old man says a triforce hint
            assert out[b1(OF.CAVE_QUOTES) + 0x19 - 0x10] & 0x3F == 2 * 0x16
            assert R.apply_ips(van, R.make_ips(van, out)) == out
    print(var, "ok")
