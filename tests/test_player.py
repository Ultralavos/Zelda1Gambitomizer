"""python3 tests/test_player.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import player as P, leveling as L, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    base = build(van, seed=3, leveling="on")
    assert base[P.TEXT_DELAY[0]] == 0x02                          # fast text, always
    assert base[base.find(L.HUD_COLUMN[:4]) + 4] == L.ICON_TILE  # the XP icon in the status bar's template
    on = build(van, seed=3, leveling="on", player=P.OPTIONS)
    assert R.apply_ips(van, R.make_ips(van, on)) == on
    for at, old, new in P.FLASH:
        assert on[at:at + len(new) // 2] == bytes.fromhex(new) and base[at:at + len(old) // 2] == bytes.fromhex(old)
    assert on[P.CTRL1[0]:P.CTRL1[0] + 2] == bytes.fromhex(P.CTRL1[2])
    assert on[R.off(7, P.PAUSE)] == 0xA9 and base[R.off(7, P.PAUSE):R.off(7, P.PAUSE) + 13] == P.PAUSE_BYTES
    # the options change only their own bytes (not the seed's game)
    diff = [i for i in range(len(van)) if on[i] != base[i]]
    allowed = set()
    for at, old, _ in P.FLASH:
        allowed |= set(range(at, at + len(old) // 2))
    allowed |= {P.CTRL1[0], P.CTRL1[0] + 1} | set(range(R.off(7, P.PAUSE), R.off(7, P.PAUSE) + 13))
    allowed |= set(range(R.off(5, 0xAC2A), R.off(5, 0xB000)))
    assert all(i in allowed for i in diff), hex(next(i for i in diff if i not in allowed))
    print(var, "ok")
