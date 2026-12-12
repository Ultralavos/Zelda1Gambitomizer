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
    allowed |= set(range(R.off(5, 0xAB73), R.off(5, 0xAB73) + 3))   # (gambit.overworld's push_again stub: it moves)
    assert all(i in allowed for i in diff), hex(next(i for i in diff if i not in allowed))
    print(var, "ok")

# (owner 2026-12-04) custom graphics and Link's colors: a ROM changed only there is taken (its tiles the game never
# draws blanked for the build's pictures), a code change isn't; the tunic option writes both tables
import random
from gambit import rom as R
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    c, rng = bytearray(van), random.Random(1)
    for o, n in R.SPRITE_BLOCKS + R.BG_BLOCKS:
        for i in range(o, o + n, 7):
            c[i] = rng.randrange(256)
    for o in R.TUNIC_COPIES:
        c[o:o + 3] = bytes([0x11, 0x22, 0x33])
    for o, n in R.LOOK_BYTES:           # (owner 2026-12-05: misc tiles, door faces, the thank-you; any header)
        for i in range(o, o + n, 5):
            c[i] = rng.randrange(256)
    c[7:16] = bytes(range(1, 10))
    for o in R.VANILLA_LINK_PALETTES:   # (owner 2026-12-05: Link recolored in the palettes, his tunic too)
        c[o:o + 3] = bytes([0x21, 0x36, 0x07])
    c = bytes(c)
    assert R.version(c) == R.version(van) and R.custom(c) and not R.custom(van)
    bad = bytearray(c)
    bad[R.off(1, 0x8000)] ^= 1
    try:
        R.version(bytes(bad))
        raise AssertionError("a code change taken")
    except ValueError:
        pass
    out = build(c, "gambit", "on", 3, shrines=True, enemies=True, leveling="on", player=("tunic=12,16,30",))
    mixed = build(c, "gambit", "on", 4, "all", shrines=True, enemies=True, mix="on", bossmix="on")   # (ZORA reads it)
    assert mixed[R.HEADER:R.HEADER + 4] and all(mixed[o:o + 3] == bytes([0x21, 0x36, 0x07]) for o in R.VANILLA_LINK_PALETTES)
    assert R.apply_ips(c, R.make_ips(c, out)) == out
    o = R.SPRITE_BLOCKS[0][0] + 16 * 0x10
    assert all(out[p:p + n] == c[p:p + n] for p, n in R.LOOK_BYTES), "the door faces kept"
    assert out[o:o + 16] == c[o:o + 16] and all(out[a:a + 3] == bytes([0x12, 0x16, 0x30]) for a in R.TUNIC_COPIES)
    print(var, "custom graphics ok")
