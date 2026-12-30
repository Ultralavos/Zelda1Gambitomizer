"""(owner 2026-12-30) web/romdiff.json: for a rejected ROM the page names the spots that differ from clean PRG0/PRG1.
The page doesn't carry the game, so it holds only a 16-bit hash of each 16-byte piece of each clean ROM (its data with
the allowed bytes zeroed: gambit.rom._masked), FNV-1a, the low 16 bits (web/app.js romDiff does the same).
Run: python3 tools/make_romdiff.py PRG0.nes PRG1.nes"""
import base64, json, struct, sys
sys.path.insert(0, ".")
from gambit import rom as R

CHUNK = 16


def fnv16(b: bytes) -> int:
    h = 0x811C9DC5
    for x in b:
        h = ((h ^ x) * 0x01000193) & 0xFFFFFFFF
    return h & 0xFFFF


def table(path: str) -> tuple[str, str]:
    data = open(path, "rb").read()
    v = R.version(data)
    m = R._masked(data)
    hs = [fnv16(m[i:i + CHUNK]) for i in range(0, len(m), CHUNK)]
    return v, base64.b64encode(struct.pack(f"<{len(hs)}H", *hs)).decode()


out = {"chunk": CHUNK}
for p in sys.argv[1:]:
    v, t = table(p)
    out[v] = t
json.dump(out, open("web/romdiff.json", "w"))
print({k: len(v) if isinstance(v, str) else v for k, v in out.items()})
