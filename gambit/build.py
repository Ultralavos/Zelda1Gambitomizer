"""python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit]

Takes a clean PRG0 or PRG1 ROM and writes the patch for that ROM."""
import sys

from . import VERSION, overworld, rom as R


def build(src: bytes, ow: str = "gambit") -> bytes:
    R.version(src)
    out = bytearray(src)
    if ow == "gambit":
        overworld.gambit_base(out)
    elif ow == "2q":
        overworld.check(out)
        out = overworld.second_quest(out)
    else:
        assert ow == "1q", ow
    return bytes(out)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    ow = "gambit"
    if "--overworld" in argv:
        ow = argv[argv.index("--overworld") + 1]
        args.remove(ow)
    src = open(args[0], "rb").read()
    out = build(src, ow)
    open(args[1], "wb").write(R.make_ips(src, out))
    if len(args) > 2:
        open(args[2], "wb").write(out)
    print(f"Gambitomizer {VERSION}: {R.version(src)}, overworld {ow}, "
          f"{sum(a != b for a, b in zip(src, out))} bytes changed")


if __name__ == "__main__":
    main(sys.argv[1:])
