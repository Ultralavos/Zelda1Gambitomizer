"""python3 tests/test_overworld.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import overworld as O, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    assert R.version(van) == var[-4:]
    assert build(van, "1q") == van
    q2 = build(van, "2q")
    g = build(van)
    assert R.apply_ips(van, R.make_ips(van, g)) == g
    n1 = sum(bool(O.ways_in(van, s, 1)) for s in range(128))
    n2 = sum(bool(O.ways_in(q2, s, 2)) for s in range(128))
    ng = sum(bool(O.ways_in(g, s, 1, True)) for s in range(128))
    assert (n1, n2, ng) == (72, 79, 92 + len(O.DESIGNED)), (n1, n2, ng)
    for s in range(128):                # nothing a quest has is lost, but the second quest's on H5 and A12
        if O.ways_in(van, s, 1) or (O.ways_in(q2, s, 2) and s not in (O.H5, O.A12)):
            assert O.ways_in(g, s, 1, True), O.name(s)
    for s in (O.H5, O.A12):             # the first quest's screens
        assert all(g[t + s] == van[t + s] for t in (O.A, O.B, O.C, O.D, O.F)), O.name(s)
    print(var[-4:], "ok:", n1, n2, ng)
