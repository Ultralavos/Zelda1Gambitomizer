"""python3 tests/test_overworld.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import overworld as O, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    assert R.version(van) == var[-4:]
    q1 = build(van, "1q", deal=False)    # the first quest's overworld: the brown screens and the candle rule only
    from gambit import offers as OF      # (but the secret caves' amounts: table E's prices, gambit.offers)
    amounts = {OF.CAVE_PRICES + 3 * c + 1 for c in OF.SECRETS}
    from gambit import hints as HN       # (and the pay-me caves' prices: gambit.hints)
    amounts |= {OF.CAVE_PRICES + 3 * c + k for c in HN.PAY_CAVES for k in range(3)}
    amounts |= {O.F + s for s in range(128) if q1[O.B + s] >> 2 == O.ANY_ROAD}   # (and the Any roads' exits: on their stairs)
    assert all(q1[t + s] == van[t + s] for t in (O.C, O.D, O.E, O.F) for s in range(128) if t + s not in amounts)
    from gambit import oldman as OM      # (and the "Choose wisely" old men: every overworld)
    for lv in OM.ROOMS:
        t = q1[R.off(1, OM.TABLE) + 2 * lv] | q1[R.off(1, OM.TABLE) + 2 * lv + 1] << 8
        assert 0xB760 <= t < 0xBF50, lv
    q2 = build(van, "2q", deal=False)
    g = build(van, deal=False)          # (the placements as designed; built, they're dealt at random: below)
    trim = dict(O.TRIMMED)              # (owner 2026-12-11, Relics on: a shop A cave a medium secret, a shop C a potion shop)
    assert R.apply_ips(van, R.make_ips(van, g)) == g
    n1 = sum(bool(O.ways_in(q1, s, 1)) for s in range(128))
    n2 = sum(bool(O.ways_in(q2, s, 2)) for s in range(128))
    assert sum(bool(O.ways_in(q2, s, 1, True)) for s in range(128)) == 79   # (in a first-quest save file)
    assert all(q2[O.F + s] >> 6 == 0 for s in range(128))
    ng = sum(bool(O.ways_in(g, s, 1, True)) for s in range(128))
    fl = O.flags(van)
    assert (n1, n2, ng) == (72, 79, 75), (n1, n2, ng)
    for s in range(128):                # the gambit screens, and only they, have a way in
        assert bool(O.ways_in(g, s, 1, True)) == (O.GAMBIT in fl[s]), O.name(s)
    for s in O.NO_SECRET:               # (E3: the first quest's lake in Gambit, owner 2026-12-03)
        assert not O.ways_in(g, s, 1, True) or O.name(s) in O.GAMBIT_SWAP.values(), O.name(s)
    for s in list(O.FIRST_QUEST_SCREENS) + [O.screen(n) for n in O.GAMBIT_FIRST]:     # the first quest's screens
        assert all(g[t + s] == van[t + s] for t in (O.A, O.C, O.D)) and g[O.B + s] & 3 == van[O.B + s] & 3 and \
            g[O.F + s] & 0x3F == van[O.F + s] & 0x3F, \
            O.name(s)                   # (B's destination: DUNGEONS may change it)
    q2full = O.second_quest(van)        # every other gambit screen's layout is one a quest has
    for s in range(128):
        if O.name(s) in O.REWORKED or O.name(s) in O.TREES or O.name(s) in O.GAMBIT_VARIANTS or O.GAMBIT not in fl[s]:
            continue
        if O.name(s) not in O.DESIGNED or O.DESIGNED[O.name(s)][0] == "recorder":
            lay = O.layout(g, s)
            if O.name(s) in ("C4", "H10"):  # (2026-12-11: unbox_pushes - the square below the stairs ground)
                lay = [list(c) for c in lay]
                for c in range(16):
                    for r in range(11):
                        if O.layout(van, s)[c][r] != lay[c][r] and lay[c][r] == O.GROUND:
                            lay[c][r] = O.layout(van, s)[c][r]
            assert lay in (O.layout(van, s), O.layout(q2full, s)), O.name(s)
    sw = lambda n: O.GAMBIT_SWAP.get(n, n)                  # (the Gambit quest's cards in the left-out ones' places)
    placed = [sw(n) for ns in O.CAVES.values() for n in ns]
    assert len(placed) == len(set(placed)), "a screen placed twice"
    fl = O.flags(van)
    from gambit import relics as RL     # (two potion shops are the relic shops: shop A's cave)
    both = {RL.POTION_SHOP: RL.SHOP_DEST, RL.SHOP_DEST: RL.POTION_SHOP}
    for dest, ns in O.CAVES.items():     # each placed cave where CAVES puts it, and nowhere else
        ds = (dest, both[dest]) if dest in both else (dest,)
        want = {sw(n) for d in ds for n in O.CAVES[d]}
        for t, (old, new) in trim.items():
            if old in ds and new not in ds:
                want.discard(O.name(t))
            if new in ds and old not in ds:
                want.add(O.name(t))
        assert sorted(O.name(s) for s in range(128) if g[O.B + s] >> 2 in ds and
                      (dest != O.PLACEHOLDER or O.name(s) in placed)) == sorted(want), hex(dest)
    assert len(placed) + len(O.DUNGEONS) == 75, "every gambit screen placed"
    for s in range(128):                # the unplaced gambit screens: the placeholder
        if O.GAMBIT in fl[s] and O.name(s) not in placed and O.name(s) not in O.DUNGEONS.values():
            assert g[O.B + s] >> 2 == O.PLACEHOLDER, O.name(s)
    for level, n in O.DUNGEONS.items():  # each level once, where DUNGEONS puts it
        assert [O.name(s) for s in range(128) if g[O.B + s] >> 2 == level] == [n], level
    for s in range(128):                # flagged 1q / 2q exactly where the quests have a way in
        assert (O.Q1 in fl[s]) == bool(O.ways_in(van, s, 1)) and (O.Q2 in fl[s]) == bool(O.ways_in(q2, s, 2)), O.name(s)
    assert {O.name(s) for s in range(128) if O.GAMBIT in fl[s]} == (set(O.DESIGNED) - set(O.GAMBIT_SWAP)) | set(O.OPEN) | \
        set(O.BRACELET) | set(O.RECORDER) | set(O.BOMB) | set(O.REWORKED) | (set(O.GAMBIT_SWAP.values()) - set(O.GAMBIT_DROPPED))
    from gambit import markers as M      # markers: none changes nothing more; have / on mark the 45 item secrets and the grave that pushes (2026-12-08: C12 out)
    assert build(van, "gambit", "none", deal=False) == g
    for mode in ("have", "on"):
        gm = build(van, "gambit", mode, deal=False)
        assert len(O.marks(gm)) == 46 and O.marks(gm) == O.marks(g)
    assert M.pick("random", 1) in M.MODES
    for ow, q, n in (("1q", 1, 44), ("2q", 2, 53)):     # the quests' overworlds: their own item secrets marked
        assert build(van, ow, "none", deal=False) == (q1 if ow == "1q" else q2)
        assert len(O.marks(build(van, ow, "on", deal=False), q)) == n
    from collections import Counter     # Chaos: 75 screens, the Gambit caves' counts, the wood sword at H8; a seed
    gdest = Counter(g[O.B + s] >> 2 for s in range(128) if O.ways_in(g, s, 1, True))
    for seed in range(4):
        c = build(van, "chaos", "on", seed)
        assert c == build(van, "chaos", "on", seed)
        drawn = [s for s in range(128) if O.ways_in(c, s, 1, True)]
        assert len(drawn) == 75 and c[O.B + O.screen("H8")] >> 2 == 0x10
        assert Counter(c[O.B + s] >> 2 for s in drawn) == gdest
        assert {O.name(s) for s in drawn} >= set(O.ANY_ROADS) | {"B11", "H8", "D13"}
    for ow, base, q in (("1q", q1, 1), ("2q", q2, 2), ("gambit", g, 1)):   # dealt: the same screens and contents
        want = Counter(base[O.B + s] >> 2 for s in range(128) if O.ways_in(base, s, q, True))
        seen = set()
        for seed in range(3):
            d = build(van, ow, "none", seed)
            got = [s for s in range(128) if O.ways_in(d, s, q, True)]
            item = d[O.ARMOS_SCREENS]           # (the Armos shuffle: the item's screen's cave moved to C5)
            was = {s for s in range(128) if O.ways_in(base, s, q, True)}
            assert set(got) == (was if item == O.ARMOS_HOME else was - {item} | {O.ARMOS_HOME}), (ow, seed)
            assert (item == O.ARMOS_HOME) == (O.ARMOS_HOME not in got)
            assert Counter(d[O.B + s] >> 2 for s in got) == want and d[O.B + O.screen("H8")] >> 2 == 0x10
            seen.add(tuple(d[O.B + s] >> 2 for s in got))
        assert len(seen) == 3, ow
    assert build(van, "random", "none", 7) in [build(van, ow, "none", 7) for ow in ("1q", "2q", "gambit", "chaos")]
    # (owner 2026-12-03) Blue/Red Candle Changes off: no candle rule, the brown screens' own colors, blue markers
    for ow in ("gambit", "1q"):
        off = build(van, ow, "on", 4, candles="off")
        assert O.candles_on(build(van, ow, "on", 4)) and not O.candles_on(off)
        assert all(off[t + O.screen(n)] & 3 == van[t + O.screen(n)] & 3
                   for t, pal in ((O.B, O.INNER_PALETTE), (O.A, O.BORDER_PALETTE)) for n in pal)
        assert not any(m[3] == "red candle" for m in O.marks(off, 0 if ow == "gambit" else 1))
    print(var[-4:], "ok:", n1, n2, ng, "flags", {t: sum(t in f for f in fl.values()) for t in (O.Q1, O.Q2, O.GAMBIT)})

