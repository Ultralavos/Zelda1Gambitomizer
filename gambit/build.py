"""python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit] [--markers none|have|on|random]

Takes a clean PRG0 or PRG1 ROM and writes the patch for that ROM."""
import sys

from . import VERSION, overworld, rom as R


def build(src: bytes, ow: str = "gambit", markers: str = "none", seed=None) -> bytes:
    from . import markers as M
    R.version(src)
    from . import space
    out = bytearray(src)
    space.reset(out)
    mode = M.pick(markers, seed)
    if ow == "gambit":
        overworld.gambit_base(out, mode)
    elif ow == "2q":
        overworld.check(out)
        out = overworld.second_quest_option(out)
        overworld.brown_and_candles(out)
        M.apply(out, overworld.marks(out, 2), mode)
    else:
        assert ow == "1q", ow
        overworld.check(out)
        overworld.brown_and_candles(out)
        M.apply(out, overworld.marks(out, 1), mode)
    return bytes(out)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    ow = "gambit"
    if "--overworld" in argv:
        ow = argv[argv.index("--overworld") + 1]
        args.remove(ow)
    mk = "none"
    if "--markers" in argv:
        mk = argv[argv.index("--markers") + 1]
        args.remove(mk)
    src = open(args[0], "rb").read()
    out = build(src, ow, mk)
    open(args[1], "wb").write(R.make_ips(src, out))
    if len(args) > 2:
        open(args[2], "wb").write(out)
    print(f"Gambitomizer {VERSION}: {R.version(src)}, overworld {ow}, "
          f"markers {mk}, {sum(a != b for a, b in zip(src, out))} bytes changed")


if __name__ == "__main__":
    main(sys.argv[1:])
