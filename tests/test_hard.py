"""python3 tests/test_hard.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. Hard Mode (gambit.hard, owner 2026-12-04): builds
with it on (every set, options on and off, the tightest banks), its words in the Choose wisely old man's quote,
Gambitomize off leaving it off; the emulator tests are in the owner's notes (a heart taken, none below 4 containers,
the level kept, the shops' gear by triforce pieces)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import hard as HD, offers as OF
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for seed, kw in ((1, {}), (2, dict(enemies=True, leveling="on", shrines=True, relics="on")),
                     (9, dict(dungeonset="2q", dungeons="own", shrines="on", leveling="on")),
                     (4, dict(dungeonset="shapes", dungeons="all", items=True, mix="on", enemies=True))):
        out = build(van, seed=seed, hard="on", **kw)
        assert OF.words(HD.WORDS) in out, (var, seed)
        assert HD.HARD["on"]
    off = build(van, seed=1, hard="on", gambitomize="off")
    assert not HD.HARD["on"] and OF.words(HD.WORDS) not in off
    build(van, seed=1)
    assert not HD.HARD["on"]
    # (owner 2026-12-06) Difficulty's Hardcore: a new file's 1 container, the continue's hearts; Normal neither
    from gambit import rom as R
    for hard, core in (("hardcore", True), ("on", False)):
        out = build(van, seed=3, hard=hard, enemies=True, leveling="on", relics="on")
        assert HD.HARD["on"] and HD.HARD["core"] == core
        b2 = bytes(out[R.off(2, 0x8000):R.off(2, 0x8000) + 0x4000])
        b5 = bytes(out[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
        assert all((p in b2) != core for p in HD.NEW_HEARTS) and (HD.CONTINUE in b5) != core, (var, hard)
    print(var, "ok")
