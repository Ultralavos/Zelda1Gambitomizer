"""python3 tests/test_enemies.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). New Enemies
(gambit.enemies) and the RAM map (gambit.ram)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import enemies as EN, ram, rom as R
from gambit.build import build

ram.check()
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for kw in (dict(), dict(leveling="on"), dict(leveling="on", shrines=True, dungeons="all", dungeonset="shapes")):
        off = build(van, "gambit", "none", 2, **kw)
        on = build(van, "gambit", "none", 2, enemies=True, **kw)
        assert on[R.off(7, EN.INIT_AT)] == 0x20 and off[R.off(7, EN.INIT_AT):R.off(7, EN.INIT_AT) + 3] == EN.INIT_BYTES
        assert on[R.off(4, EN.WALK_AT)] == 0x20 and off[R.off(4, EN.WALK_AT):R.off(4, EN.WALK_AT) + 3] == EN.WALK_BYTES
        for at in EN.HARD_CHECKS:       # (the second quest's Ropes and Stalfos: LDA HARD / BEQ)
            assert on[R.off(4, at):R.off(4, at) + 3] == bytes([0xAD, EN.HARD & 0xFF, EN.HARD >> 8])
            assert off[R.off(4, at):R.off(4, at) + 5] == bytes.fromhex("a416b92d06")
        for at, old in ((EN.SHOT_AT, EN.SHOT_BYTES), (EN.RDRAW_AT, EN.RDRAW_BYTES), (EN.REND_AT, EN.REND_BYTES),
                        (EN.GIB_AT_UPD, EN.GIB_BYTES), (EN.EAT_AT, EN.EAT_BYTES),
                        (EN.WDROP_AT, EN.WDROP_BYTES), (EN.WCHK_AT, EN.WCHK_BYTES)):
            assert on[R.off(4, at)] in (0x20, 0x4C) and off[R.off(4, at):R.off(4, at) + len(old)] == old   # (red Octoroks, Gibdos, Like Likes, Wizzrobes)
        assert on[R.off(1, EN.DMG + 0x3870 + EN.ROCKB)] == EN.BOMB_DMG
        assert R.apply_ips(van, R.make_ips(van, on)) == on
    print(var, "ok")
