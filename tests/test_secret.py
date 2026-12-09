"""python3 tests/test_secret.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). The shrine prizes'
cave and the smuggler's hint (gambit.secret)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import secret as SC, overworld as O, offers as OF, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    got = []
    orig_b, orig_h = SC.build, SC.place_hint
    SC.build = lambda o, s: (lambda r: (r and got.append(("spot", r)), r)[1])(orig_b(o, s))
    SC.place_hint = lambda r, q, g: (lambda h: (got.append(("hint", h)), h)[1])(orig_h(r, q, g))
    spots = 0
    for ow in ("1q", "2q", "gambit", "chaos"):
        for seed in range(12):
            got.clear()
            out = build(van, ow, "none", seed, "own", ("off", "on")[seed % 2], (), shrines=True,
                        woodsword=bool(seed % 2))
            info = dict(got)
            h = info["hint"]
            assert out[O.B + h] >> 2 == SC.HINT_DEST
            b1 = lambda x: R.off(1, x)
            p = out[b1(OF.QUOTES) + 2 * SC.HINT_QUOTE] | out[b1(OF.QUOTES) + 2 * SC.HINT_QUOTE + 1] << 8
            sp = info.get("spot")
            want = OF.words(SC.hint_text(sp))
            assert out[b1(p):b1(p) + len(want)] == want, (ow, seed)
            if sp:
                spots += 1
                s = sp["screen"]
                q = 2 if ow == "2q" else 1
                assert not O.ways_in(out, s, q, True)          # the screen as it is: no way in
                sec = bytearray(out)                            # the secret version: the way in, the take-any
                for t, v in zip((O.A, O.B, O.D, O.F), sp["on"]):
                    sec[t + s] = v
                assert O.ways_in(sec, s, q, True), (ow, seed, sp)
                assert sp["sale"] in SC.SALES
                L = O.layout(sec, s)
                assert L[sp["col"]][sp["row"]] == SC.KIND_SQ[sp["icon"]]
                p = out[b1(OF.QUOTES) + 2 * SC.DONGO_QUOTE] | out[b1(OF.QUOTES) + 2 * SC.DONGO_QUOTE + 1] << 8
                assert out[b1(p):b1(p) + len(OF.words(SC.DONGO))] == OF.words(SC.DONGO)
            # the two hint old men: where each triforce cave is
            from gambit import build as B
            tri = OF.triforce_caves(B.SEED[0])  # (the seed with its flagset)
            for dest, q, k in OF.TRI_HINTS:
                c = out[b1(OF.CAVE_QUOTES) + dest - 0x10]
                assert c & 0x3F == 2 * q
                p = out[b1(OF.QUOTES) + 2 * q] | out[b1(OF.QUOTES) + 2 * q + 1] << 8
                cave = [s for s in range(128) if out[O.B + s] >> 2 == OF.TRI_DESTS[k]]
                want = OF.words([f"WITH {tri[k][0]} TRIFORCE PIECES", "A PRIZE AWAITS", SC.HEAD[SC.REGION[cave[0]]]])
                assert out[b1(p):b1(p) + len(want)] == want, (ow, seed, k)
            assert R.apply_ips(van, R.make_ips(van, out)) == out
    SC.build, SC.place_hint = orig_b, orig_h
    assert spots > 8, spots
    # every region's words fit a quote
    for s in range(128):
        assert SC.hint_text(dict(screen=s))
    print(var, "ok", spots, "spots")
