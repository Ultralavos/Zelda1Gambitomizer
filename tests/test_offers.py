"""python3 tests/test_offers.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import offers as OF, rom as R
from gambit.build import build

for seed in range(20):                          # the lines: every listed item once, by the odds; packed losslessly
    ls = OF.lines(seed)
    t = OF.table()
    for kind in range(OF.KINDS):
        for b, lab in enumerate(t):
            want = {n for n, v in t[lab].items() if v[0 if kind == 0 else 1] > 0}
            assert set(ls[kind][b]) == want and len(ls[kind][b]) == len(want)
    data, lens = OF.pack(ls)
    bits = "".join(f"{x:08b}" for x in data)
    k = 0
    for kind in range(OF.KINDS):
        for b in range(OF.BANDS):
            got = [OF.NAMES[int(bits[5 * (k + i):5 * (k + i) + 5], 2)] for i in range(lens[kind * OF.BANDS + b])]
            assert got == ls[kind][b]
            k += lens[kind * OF.BANDS + b]
    for kind, pr in enumerate(OF.prices(seed)):  # +-20%
        assert all(round(p * 0.8) <= pr[n] <= round(p * 1.2) for n, p in OF.PRICES.items())
    am = OF.secrets(seed)
    assert all(lo <= am[c] <= hi for c, (lo, hi) in OF.SECRETS.items())
# (owner 2026-12-04) Relics on: the relic among the old men's odds (each level's column 100, 13-16 first in line);
# none in the shops' lines; the shrines' top table first; the blue book's odds the red book's
t0, t1 = OF.table(), OF.table(True)
for lab in t1:
    if lab not in OF.RELIC_TOP:
        assert sum(v[0] for v in t1[lab].values()) == 100 and t1[lab]["relic"][0] > 0, lab
    assert [v[1] for n, v in t1[lab].items() if n != "relic"] == [v[1] for v in t0[lab].values()]
assert t0["16"]["red book"][0] == 5 and "blue book" not in t0["16"]
for seed in range(10):
    ls = OF.lines(seed, True)
    assert all(ls[0][OF.band(lv)][0] == "relic" for lv in range(13, 17))
    assert not any("relic" in line for kind in ls[1:] for line in kind)
    assert OF.shrine_lines(seed, True)[0][0] == "relic" and "relic" not in OF.shrine_lines(seed)[0]
# the reference: a higher tier without the lower gives the lower; owned ones skipped; no repeats
ls = OF.lines(1)
inv = {OF.SWORD: 0, OF.CANDLE: 0}
for lv in range(1, 17):
    got = OF.offer(ls, 1, lv, inv, 3)
    assert "magical sword" not in got and "white sword" not in got and "red candle" not in got
    assert len(got) == len(set(got))

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for ow in ("gambit", "chaos", "2q", "1q"):
        g = build(van, ow, "on", seed=7, dungeons="all", leveling="on")
        assert R.apply_ips(van, R.make_ips(van, g)) == g
        assert g[R.off(1, OF.QUOTE_STORE)] == 0x20 and g[R.off(1, OF.TAKE_TEST) + 1] == 0x77
        from gambit import build as B
        am = OF.secrets(B.SEED[0])          # (the seed with its flagset)
        for c, v in am.items():
            assert g[OF.CAVE_PRICES + 3 * c + 1] == v
        for q, w in zip(OF.SHOP_QUOTES, OF.WORDS):   # the shops' words in place
            p = g[R.off(1, OF.QUOTES) + 2 * q] | g[R.off(1, OF.QUOTES) + 2 * q + 1] << 8
            t = OF.words(w)
            assert g[R.off(1, p):R.off(1, p) + len(t)] == t
    print(var, "ok")

# the triforce caves: 3-5 and 6-8, the lists by the odds, a red potion when all are had
for seed in range(50):
    c4, c8 = OF.triforce_caves(seed)
    assert 3 <= c4[0] <= 5 and 6 <= c8[0] <= 8
    assert set(c4[1]) == set(OF.TRI4_ODDS) and set(c8[1]) == set(OF.TRI8_ODDS)
    assert OF.tri_prize(c4, {}) in (0x01, 0x0C, 0x0D, 0x10, 0x0A, 0x14, 0x06, 0x05, 0x11, 0x12)
    full = {OF.SWORD: 3, OF.ARROWS: 2, OF.BOW: 1, OF.CANDLE: 2, OF.RAFT: 1, OF.RING: 2, OF.LADDER: 1,
            OF.MAGIC_KEY: 1, OF.BRACELET: 1, OF.RECORDER: 1, OF.WAND: 1, OF.BOOK: 1}
    assert OF.tri_prize(c4, full) == 0x20 and OF.tri_prize(c8, full) == 0x20
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    g = build(van, seed=9)
    assert g[R.off(1, OF.HEART_TEST)] == 0x20                       # the heart test: the triforce count
    from gambit import build as B
    for q, (count, _, _) in zip(OF.TRI_QUOTES, OF.triforce_caves(B.SEED[0])):
        p = g[R.off(1, OF.QUOTES) + 2 * q] | g[R.off(1, OF.QUOTES) + 2 * q + 1] << 8
        t = OF.words([f"SHOW ME {count} TRIFORCES", "AND YOU CAN HAVE THIS."])
        assert g[R.off(1, p):R.off(1, p) + len(t)] == t
    print(var, "triforce caves ok")

# (owner 2026-12-12) Item Shop Decks: each kind's deck every item of its odds once; every band the deck; the shops
# 3/2/2/1 (Relics or not), the caves taken off a door repair and secrets; Shop C's words; the lines in the ROM
from gambit import overworld as O, build as B
for seed in range(20):
    d = OF.shop_decks(seed)
    assert [set(x) for x in d] == [set(o) for o in OF.SHOP_DECK_ODDS] and all(len(x) == len(set(x)) for x in d)
    ls = OF.lines(seed, False, True)
    assert all(ls[k + 1][b] == OF.deck_line(seed, k) and ls[k + 1][b][:len(d[k])] == d[k]
               for k in range(4) for b in range(OF.BANDS)) and ls[0] == OF.lines(seed)[0]
    # (owner 2026-12-12) every deck item had: the fallbacks in order (bait while he has none; the potion till red)
    full = {OF.SWORD: 3, OF.ARROWS: 2, OF.BOW: 1, OF.CANDLE: 2, OF.RAFT: 1, OF.RING: 2, OF.LADDER: 1,
            OF.MAGIC_KEY: 1, OF.BRACELET: 1, OF.RECORDER: 1, OF.WAND: 1, OF.BOOK: 1, OF.BOOMERANG: 1,
            OF.MAGIC_BOOMERANG: 1, OF.SHIELD: 1, OF.MAX_BOMBS: 32}
    assert [OF.offer(ls, k, 5, full, 3) for k in range(1, 5)] == [["bait", "blue potion", "keys"]] * 3 + [["letter", "bait", "blue potion"]]
    assert OF.offer(ls, 4, 5, {**full, OF.LADDER: 0}, 3) == ["ladder", "letter", "bait"]
    assert OF.offer(ls, 1, 5, {**full, OF.BAIT: 1, OF.POTION: 2}, 3) == ["keys", "bombs", "pity heart"]
    # (owner 2026-12-12) the shops' bomb upgrade again and again till 32 (the old men's still once)
    OF.DECKS.update(on=True, cap=26)
    assert not OF.can({**full, OF.MAX_BOMBS: 26}, "bomb upgrade", 1) and OF.can({**full, OF.MAX_BOMBS: 26}, "bomb upgrade", 0)
    bu = {**full, OF.MAX_BOMBS: 20, 0x73: 3}
    assert sorted(OF.offer(ls, 1, 5, bu, 3)) == ["bait", "blue potion", "bomb upgrade"]
    assert OF.can(bu, "bomb upgrade", 1) and not OF.can(bu, "bomb upgrade", 0)
    OF.DECKS.update(on=False, cap=32)
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    off = build(van, seed=4)
    assert build(van, seed=4, shopdecks="off") == off
    for ow, rel in (("gambit", "on"), ("gambit", "off"), ("1q", "on"), ("chaos", "off")):
        q = 2 if ow == "2q" else 1
        n = lambda g: {k: sum(1 for s in range(128) if g[O.B + s] >> 2 == k and O.ways_in(g, s, q, True))
                       for k in O.DECK_SHOPS}
        base = n(build(van, ow, seed=4, relics=rel))
        g = build(van, ow, seed=4, relics=rel, shopdecks="on")
        count = n(g)
        relic = base[O.SHOP_A] - (3 if rel == "on" else 4)      # (the relic shops and the book: shop A's cave)
        assert count == {**O.DECK_SHOPS, O.SHOP_A: 3 + relic}, (ow, rel, base, count)
        assert sum(1 for kind, to in O.TRIMMED.values() if to == O.DOOR_REPAIR) == 1
        assert all(to in (O.DOOR_REPAIR, O.SECRET_SMALL, O.SECRET_MED) for _, to in O.TRIMMED.values() if _ != O.SHOP_C or to != O.POTION)
        data, _ = OF.pack(OF.lines(B.SEED[0], rel == "on", True))
        assert bytes(data[:40]) in g
        p = g[R.off(1, OF.QUOTES) + 2 * OF.SHOP_QUOTES[2]] | g[R.off(1, OF.QUOTES) + 2 * OF.SHOP_QUOTES[2] + 1] << 8
        t = OF.words(OF.DECK_WORDS_C)
        assert g[R.off(1, p):R.off(1, p) + len(t)] == t
    assert build(van, "gambit", seed=4, gambitomize="off", shopdecks="on") == build(van, "gambit", seed=4, gambitomize="off")
    print(var, "item shop decks ok")
