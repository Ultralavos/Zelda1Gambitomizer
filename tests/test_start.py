"""python3 tests/test_start.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths).
Wood sword shuffle and the start screen options."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import overworld as O
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    # ZORA's start rows, from this ROM's own drawing
    assert all(O.start_row(van, s) == O.START_ROWS.get(s, 8) for s in O.FULL_START_SCREENS)
    for ow in ("gambit", "1q", "2q", "chaos"):
        q = 2 if ow == "2q" else 1
        normal = build(van, ow, seed=11)
        assert normal[O.START_SCREEN] == O.H8 and normal[O.START_Y] == 0x8D
        assert O.wood_sword_screen(normal, q) == O.H8
        for seed in range(6):
            for ws in (False, True):
                for st in O.STARTS:
                    out = build(van, ow, seed=seed, woodsword=ws, start=st, _flagset="t")   # (one flagset's draws)
                    w = O.wood_sword_screen(out, q)
                    if not ws:
                        assert w == O.H8
                    else:
                        assert O.open_from_start(out, w, q), O.name(w)
                    # the same dealt caves either way, but the wood sword's swap
                    other = build(van, ow, seed=seed, woodsword=ws, start="normal", _flagset="t")
                    assert all(out[O.B + s] == other[O.B + s] for s in range(128))
                    s, y = out[O.START_SCREEN], out[O.START_Y]
                    row = (y - 13) // 16
                    assert y == 16 * row + 13 and 3 <= row <= 13
                    wk = O.walk(out)
                    node = O.start_node(wk, s, row)
                    assert node[1] is not None, (ow, st, O.name(s), row)
                    assert O.reach(wk, node) & O.entrance_nodes(out, wk, w), (ow, st, O.name(s))
                    if st == "normal":
                        assert s == O.H8
                    elif st == "easy":
                        assert s in O.START_SCREENS
                    elif st == "full":
                        assert s in O.FULL_START_SCREENS
                    elif st == "wood":
                        assert s in (w, w + 16)
                    else:                       # (owner 2026-12-08) Level 9's screen (H8 if he can't start there)
                        s9 = next(x for x in range(128) if out[O.B + x] >> 2 == 9 and O.ways_in(out, x, q, True))
                        assert s in (s9, s9 + 16, O.H8), (ow, O.name(s), O.name(s9))
                    if s != O.H8:       # no enemies on the start screen; H8 has its monsters
                        assert out[O.C + s] == 0 and not out[O.D + s] & 0x80 and not out[O.A + s] & 0x08
                        assert out[O.C + O.H8] == other[O.C + s]
    print(var, "ok")
