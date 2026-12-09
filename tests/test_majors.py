"""python3 tests/test_majors.py : needs GAMBIT_PRG0 and GAMBIT_PRG1. The Major Item Shuffle (gambit.majors): every
mode deals the same items it took (written into the level blocks and the Armos's and coast's code), the deal passes
the logic check, and Gambitomize on leaves it off."""
import os, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import majors as MJ, dungeons as D, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    plain = build(van, "1q", "none", 3, gambitomize="off")
    assert build(van, "1q", "none", 3, gambitomize="on", majors="full") == build(van, "1q", "none", 3)
    for k, (ow, mode, dset) in enumerate((("1q", "items", "1q"), ("gambit", "intra", "2q"), ("chaos", "full", "shapes"),
                                          ("2q", "items", "1q"))):
        dealt = {}
        real = MJ.shuffle

        def spy(world, rom, m, rng):
            dealt.update(real(world, rom, m, rng))
            dealt["world"] = world
            return dealt
        MJ.shuffle = spy
        out = build(van, ow, "none", 10 + k, "all", "off", gambitomize="off", majors=mode, dungeonset=dset)
        MJ.shuffle = real
        world = dealt.pop("world")
        I, majors, _ = MJ._items()
        assert sum(1 for it in dealt.values() if it in majors) == len(majors), (ow, mode)
        # written: the rooms' and cellars' item bytes as dealt, the Armos's and the coast's operands
        for (kind, w), it in dealt.items():
            if kind in ("room", "cellar"):
                base = D.block_address(D.slots(dset)[0 if w[0] <= 6 else 1]) + 4 * 0x80
                assert out[base + w[1]] & 0x1F == it & 0x1F, (kind, w, it)
            elif kind == "wsword":                  # (owner 2026-12-09: the white sword cave's ware)
                assert out[MJ.WS_ITEM] & 0x3F == it, (kind, it)
            else:
                at = R.off(4, MJ.ARMOS_HOOK) if kind == "armos" else R.off(5, MJ.COAST_HOOK)
                assert out[at] == 0xA9 and out[at + 1] == it, (kind, it)
        assert not MJ.check(world, out, MJ.Overworld(out), list(dealt)), (ow, mode)
    print(var, "ok")
