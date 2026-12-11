"""python3 tests/test_relics.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths). Relics (gambit.relics):
the gate in every switchable bank, bank 8's dispatcher, the hooks (item draw, TurnOffVideo, the submenu's rows and
closing); the pictures' tiles kept from the markers; the seed's relics, 5 a tier at most."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import relics as RL, markers as M, rom as R
from gambit.build import build

assert max(M.FREE_TILES) < RL.FIRST_TILE
import random
for k in range(20):
    seed = RL.pick(random.Random(k))
    assert len(seed) == RL.NREL
    for i, n in enumerate(seed):
        assert n is None or RL.CATALOG[n][0] == i // RL.PER_TIER + 1
    for n in RL.CATALOG:
        assert 0.8 * RL.CATALOG[n][1] - 1 <= RL.price(random.Random(k), n) <= 1.2 * RL.CATALOG[n][1] + 1
for n, pokes in RL.WRAM_POKES.items():  # (each poke's "without" is bank 1's own byte there: WRAM = bank 1 + $3870)
    for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
        van = open(os.environ[var], "rb").read()
        for at, off, on in pokes:
            if at >= 0x6000 and n != "amulet of blast protection":   # (WRAM: bank 1's copy; the amulet's: the red
                                                                      #  bombs' 4, gambit.enemies' own)
                assert van[R.off(1, at + 0x3870)] == off, (var, n, hex(at))
# (owner 2026-12-04: a relic's state showed Level 9's compass / map, bit 0 of $0669 / $066A) relic places: two bits
# each, none over another or over Level 9's bits; all in saved bytes the build owns (gambit.ram)
bits = [(at, sh + k) for at, sh in RL.PLACES for k in (0, 1)]
assert len(RL.PLACES) >= RL.NREL and len(set(bits)) == len(bits) and all(sh <= 6 for _, sh in RL.PLACES)
assert not {(0x0669, 0), (0x066A, 0)} & set(bits)
from gambit import ram as RAM
assert all(any(a <= at < a + n and who == "relics" for (a, n), (who, _) in RAM.MAP.items()) for at, _ in RL.PLACES)
# (owner 2026-12-04; 2026-12-05: seven; 2026-12-06: the boss stones, 12 / 8 / 8) five dealt a tier; the Ring of
# Bargaining never with Gambitomize off
assert [sum(c[0] == t for c in RL.CATALOG.values()) for t in (1, 2, 3)] == [12, 16, 13]
assert all(n in RL.CATALOG and n in RL.PICTURES for n in RL.BOMB_RELICS) and RL.PREREQ["bombup"] == (0x7C, 9)
assert set(RL.BOSS_STONES) <= set(RL.BOOK_RELICS) and set(RL.STONE_HOOKS) | set(RL.STONE_BIT) | {"stone of ghoma"} == set(RL.BOSS_STONES) | set(RL.ENEMY_STONES)
assert all("ring of bargaining" not in RL.pick(random.Random(k), ("ring of bargaining",)) for k in range(30))
assert set(RL.NAMES) == set(RL.CATALOG) == set(RL.PICTURES) == set(RL.EFFECTS)
for n, rows in RL.PICTURES.items():
    assert n in RL.CATALOG and len(RL.picture(rows)) == 32
for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for ow, kw in (("gambit", {}), ("1q", dict(shrines=True, leveling="on", markers="on")),
                   ("chaos", dict(shrines=True, items=True, enemies=True, dungeons="all", dungeonset="shapes"))):
        for seed in range(2):
            out = build(van, ow, kw.get("markers", "none"), seed, **{k: v for k, v in kw.items() if k != "markers"})
            for b in RL.BANKS:
                blk = RL.block(b)
                assert out[R.off(b, RL.DRAW):R.off(b, RL.DRAW) + len(blk)] == blk, (ow, seed, b)
                assert out[R.off(b, RL.GATE) + 2] == b
            # the gate in bank 8: JSR DISPATCH ($8000)
            assert out[R.off(8, RL.GATE + 9):R.off(8, RL.GATE + 12)] == bytes([0x20, 0x00, 0x80])
            fx = lambda a: 16 + 15 * 0x4000 + a - 0xC000        # (the fixed bank, last)
            assert out[fx(RL.DRAW_HOOK):fx(RL.DRAW_HOOK) + 4] == bytes([0x4C, RL.DRAW & 0xFF, RL.DRAW >> 8, 0xEA])
            assert out[fx(RL.TOV_HOOK):fx(RL.TOV_HOOK) + 8] == bytes([0xA9, 0, 0x8D, 1, 0x20, 0x4C, RL.TOV & 0xFF,
                                                                      RL.TOV >> 8])
            assert out[R.off(5, RL.ROW_HOOK)] == 0x20
            stub = lambda e: out[R.off(5, e)] | out[R.off(5, e) + 1] << 8
            assert stub(RL.CLOSE_ENTRIES[0]) == stub(RL.CLOSE_ENTRIES[1]) != RL.CLOSING
            c = R.off(5, stub(RL.CLOSE_ENTRIES[0]))
            assert out[c + 7:c + 10] == bytes([0x4C, RL.CLOSING & 0xFF, RL.CLOSING >> 8])
            assert out[R.off(8, 0x8000)] == 0xBD                # the dispatcher: LDA hi,X
            # TakeItem's copy: JSR to the relic check (fixed bank), which goes on to the old check or the old bytes
            tk = out[RL.TAKE_SRC + 1] | out[RL.TAKE_SRC + 2] << 8
            from gambit import hard as HD   # (Hard Mode or the Ring of Bargaining: every item through TAKEALL)
            from gambit import stats as STS     # (gambit.stats' stub first: LDX #FN / JSR GATE / JMP the relics')
            if out[fx(tk):fx(tk) + 2] == bytes([0xA2, STS.FN_TAKE]):
                tk = out[fx(tk) + 6] | out[fx(tk) + 7] << 8
            assert out[RL.TAKE_SRC] == 0x20 and out[fx(tk):fx(tk) + 2] in (bytes([0xC9, RL.RELIC]),
                                                                           bytes([0xA2, HD.FN_TAKEALL]))
            # a bomb's door check goes through bank 5's check (Bombsmith); 
            b = out[fx(RL.BOMB_HOOK) + 1] | out[fx(RL.BOMB_HOOK) + 2] << 8
            assert out[fx(RL.BOMB_HOOK)] == 0x20 and out[R.off(5, b):R.off(5, b) + 3] == bytes([0x8E, RL.TMPX & 0xFF, 0x01])
            assert (out[R.off(4, RL.STATUE_HOOK)] == 0x20) == ("statue jammer" in RL.SEED)   # (Statue Jammer: its seeds)
            assert out[R.off(1, RL.FIRE_HOOK)] == 0x20 and out[R.off(1, RL.FIRE_HOOK) + 3:R.off(1, RL.FIRE_HOOK) + 8] \
                == RL.FIRE_BYTES[3:]                                    # (the red candle, Holy Fire)
            assert (out[R.off(4, RL.BUBBLE_HIT)] == 0x20) == ("skull ring" in RL.SEED)      # (Skull Ring: its seeds)
            assert out[R.off(1, RL.QUOTE_LDY)] in (0x20, 0xAC)          # (the book old man's quotes, when he is there)
            # (Divining Rod; 0.211: its stubs in bank 5 and the same in bank 2, the whirlwind's)
            assert out[fx(RL.ROD_PAL_HOOK)] == 0x4C and out[fx(RL.ROD_SHOT_HOOK)] == 0x20
            for h in (RL.ROD_PAL_HOOK, RL.ROD_SHOT_HOOK):
                st = out[fx(h) + 1] | out[fx(h) + 2] << 8
                assert out[R.off(5, st):R.off(5, st) + 6] == out[R.off(2, st):R.off(2, st) + 6] != b"\xFF" * 6, hex(h)
            assert out[fx(RL.BOOM_HOOK):fx(RL.BOOM_HOOK) + 5] == bytes([0xA2, RL.FN_BOOM, 0x20, RL.GATE & 0xFF,
                                                                        RL.GATE >> 8])   # (Boomstick; no book fire)
            xh = 0x8000 + bytes(van[R.off(5, 0x8000):R.off(5, 0xBFFF)]).find(RL.XRAY_TAIL) + 5
            assert out[R.off(5, xh)] == 0x4C                            # (X-ray Glasses)
            # the shops' start asks the gate first (gambit.offers)
            assert bytes([0xA2, RL.FN_RSHOP, 0x20, RL.GATE & 0xFF, RL.GATE >> 8]) in out[R.off(1, 0x8000):R.off(1, 0xBFFF)]
            assert R.apply_ips(van, R.make_ips(van, out)) == out
    # Relics off: the gate, the flames' hook and the item draw (the bomb upgrade's, gambit.bombup) only; the book's
    # fire, the submenu and the relic shops as vanilla
    off = build(van, "1q", "none", 3, relics="off")
    fx = lambda a: 16 + 15 * 0x4000 + a - 0xC000
    assert off[fx(RL.DRAW_HOOK)] == 0x4C
    for h in (RL.BOOM_HOOK, RL.ROD_PAL_HOOK, RL.ROD_SHOT_HOOK, RL.TOV_HOOK):
        assert off[fx(h):fx(h) + 4] == van[16 + 7 * 0x4000 + h - 0xC000:16 + 7 * 0x4000 + h - 0xC000 + 4], hex(h)
    assert off[R.off(5, RL.ROW_HOOK)] == van[R.off(5, RL.ROW_HOOK)] and off[R.off(1, RL.FIRE_HOOK)] == 0x20
    assert off[R.off(4, RL.BUBBLE_HIT)] == van[R.off(4, RL.BUBBLE_HIT)]
    print(var, "ok")
