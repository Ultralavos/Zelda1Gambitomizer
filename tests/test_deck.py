"""python3 tests/test_deck.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import deck as D, rom as R
from gambit.build import build

for seed in range(300):                         # the deck: 1-10 unique cards, a bomb upgrade, the rest filler, 20
    d = D.make(seed)
    assert d["deck"].count(D.BU_KIND) == 1
    dr = D.make(seed, 0, True)                  # (Relics on: one relic card)
    assert dr["deck"].count(D.RL_KIND) == 1 and d["deck"].count(D.RL_KIND) == 0 and len(dr["deck"]) == 20
    uniq = [c for c in d["deck"] if c < D.FILL_KIND and c != D.BU_KIND]
    assert len(d["deck"]) == 20 and len(uniq) == d["n"] and 1 <= d["n"] <= 10
    from collections import Counter
    cnt = Counter(uniq)
    assert all(cnt[k] <= sum(1 for n, _ in D.ODDS if D.K[n] == k) for k in cnt)
    assert sorted(d["l9"]) == sorted(D.K[x] for x in D.L9_KINDS) and d["l9_red"] in (0, 1)
# the model over random play: no item twice beyond its tiers, a floor spot never a bomb pack / key / rupees
for seed in range(200):
    d = D.make(seed)
    r = random.Random(seed)
    kinds = [(D.FLOOR if i in (0, 1, 3, 4, 5, 7, 9, 11, 13, 15) else D.COAST if i == 18 else 0) | d["fallback"][i]
             for i in range(20)]
    recs, dealt, inv = [0] * 20, set(), {"taken": set()}
    for spot in r.sample(range(20), 20):
        got = D.model(d, recs, dealt, inv, spot, kinds)
        if kinds[spot] & D.FLOOR:
            assert got not in (0x00, 0x19, 0x0F), (seed, spot, got)
        if spot == 18:
            assert got != 0x0D
        if r.random() < 0.7:                    # taken
            inv["taken"].add(spot)
            for k, cs in enumerate(D.CODES):
                if got in cs:
                    a = D.TIER_ADDR[k]
                    if k == D.K["boomerang"]:
                        inv[0x75 if got == 0x1E else 0x74] = 1
                    else:
                        inv[a] = cs.index(got) + 1
            if got == D.LETTER:
                inv[0x66] = 1
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for ow, dg in (("gambit", "vanilla"), ("chaos", "all"), ("2q", "own"), ("1q", "all")):
        for seed in (1, 2):
            g = build(van, ow, "on", seed=seed, dungeons=dg, leveling="on")
            assert R.apply_ips(van, R.make_ips(van, g)) == g
            assert g[R.off(5, D.ROOM_HOOK)] == 0x20 and g[R.off(5, D.COAST_HOOK)] == 0x20
            assert g[R.off(4, D.ARMOS_HOOK)] == 0x20
            ls, l9 = D.spots(van, g)              # 18 level spots wherever the shuffle put them
            assert len(ls) == 18 and len(l9) == 2
    print(var, "ok")

# leveling off: 9 heart container cards (dealt anywhere, below 16 containers); leveling on: none, and the take-any
# caves become a medium secret, two small secrets and a money making game
from gambit import overworld as O
for seed in range(100):
    d9 = D.make(seed, D.HEART_CARDS)
    assert d9["deck"].count(D.HC_KIND) == 9 and len(d9["deck"]) == 20
    assert D.make(seed)["deck"].count(D.HC_KIND) == 0
    kinds = [D.FLOOR | 0x19] * 20
    recs, dealt = [0] * 20, set()
    got = [D.model(d9, recs, dealt, {0x6F: 0x22}, s, kinds) for s in range(20)]
    assert got.count(0x1A) == 9, got
    assert D.model(d9, [0] * 20, set(), {0x6F: 0xF0}, 0, kinds) != 0x1A
    # (owner 2026-12-04) the bomb upgrade: dealt once (saved as $C0), never with 32 bombs
    recs, dealt = [0] * 20, set()
    got = [D.model(d9, recs, dealt, {0x6F: 0x22, 0x7C: 8}, s, kinds) for s in range(20)]
    assert got.count(0x28) == 1 and recs.count(D.BU_REC) == 1, got
    assert D.model(d9, recs, dealt, {0x7C: 8}, got.index(0x28), kinds) == 0x28
    recs, dealt = [0] * 20, set()
    assert 0x28 not in [D.model(d9, recs, dealt, {0x6F: 0x22, 0x7C: 32}, s, kinds) for s in range(20)]
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for ow in ("gambit", "chaos", "1q", "2q"):
        q = 2 if ow == "2q" else 1
        for lv in ("off", "on"):
            g = build(van, ow, seed=4, leveling=lv)
            ta = [s for s in range(128) if g[O.B + s] >> 2 == 0x11 and O.ways_in(g, s, q, True)]
            assert len(ta) == (4 if lv == "off" else 0), (ow, lv, len(ta))
    print(var, "take anys ok")
