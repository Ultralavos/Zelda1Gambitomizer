"""The page's flags (owner 2026-12-06): each option's choices fit its radix in the current format (web/app.js'
FORMATS), and the options are the ones its FLAG_IDS lists, so a flag string keeps its meaning."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "..", "web")


def main() -> int:
    js = open(os.path.join(WEB, "app.js")).read()
    html = open(os.path.join(WEB, "index.html")).read()
    ids = re.findall(r'"(\w+)"', re.search(r"const FLAG_IDS = \[(.*?)\];", js, re.S).group(1))
    fmt = re.search(r'const FORMAT = "(\w)";', js).group(1)
    rad = [int(x) for x in re.search(fmt + r": \[([\d, ]+)\]", js).group(1).split(",")]
    assert len(rad) == len(ids), "a radix for each option (a new option: a new format letter, or its radix added)"
    for i, r in zip(ids, rad):
        n = len(re.findall("<option", re.search(rf'<select id="{i}">(.*?)</select>', html, re.S).group(1)))
        assert n <= r, f"{i}: {n} choices, radix {r} (a new format letter, its radices; the old ones kept)"
    print("flags ok:", len(ids), "options, format", fmt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
