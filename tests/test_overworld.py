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
    assert (n1, n2, ng) == (72, 79, 92 - len(O.NO_SECRET) + len(O.DESIGNED)), (n1, n2, ng)
    for s in range(128):                # nothing a quest has is lost, but the NO_SECRET screens'
        if s not in O.NO_SECRET and (O.ways_in(van, s, 1) or O.ways_in(q2, s, 2)):
            assert O.ways_in(g, s, 1, True), O.name(s)
    for s in O.NO_SECRET:
        assert not O.ways_in(g, s, 1, True), O.name(s)
    for s in O.FIRST_QUEST_SCREENS:     # the first quest's screens
        assert all(g[t + s] == van[t + s] for t in (O.A, O.C, O.D, O.F)) and g[O.B + s] & 3 == van[O.B + s] & 3, \
            O.name(s)                   # (B's destination: DUNGEONS may change it)
    q2full = O.second_quest(van)        # every other screen's layout is one a quest has
    for s in range(128):
        if O.name(s) in O.REWORKED:
            continue
        if O.name(s) not in O.DESIGNED or O.DESIGNED[O.name(s)][0] == "recorder":
            assert O.layout(g, s) in (O.layout(van, s), O.layout(q2full, s)), O.name(s)
    for level, n in O.DUNGEONS.items():  # each level once, where DUNGEONS puts it
        assert [O.name(s) for s in range(128) if g[O.B + s] >> 2 == level] == [n], level
    fl = O.flags(van)                   # flagged exactly where there's a way in; gambit: the designed ones
    for s in range(128):
        assert bool(fl[s]) == bool(O.ways_in(g, s, 1, True)) or s in O.NO_SECRET, O.name(s)
    assert {O.name(s) for s in range(128) if O.GAMBIT in fl[s]} == set(O.DESIGNED) | set(O.OPEN) | set(O.BRACELET) | set(O.RECORDER) | set(O.BOMB) | set(O.REWORKED)
    print(var[-4:], "ok:", n1, n2, ng, "flags", {t: sum(t in f for f in fl.values()) for t in (O.Q1, O.Q2, O.GAMBIT)})

