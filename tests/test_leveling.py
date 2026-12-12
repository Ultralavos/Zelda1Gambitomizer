"""python3 tests/test_leveling.py : needs the clean ROMs, GAMBIT_PRG0 and GAMBIT_PRG1 (paths)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gambit import leveling as L, rom as R
from gambit.build import build

for var in ("GAMBIT_PRG0", "GAMBIT_PRG1"):
    van = open(os.environ[var], "rb").read()
    for ow in ("gambit", "chaos", "2q", "1q"):
        off = build(van, ow, "on", seed=4, dungeons="all", _flagset="t")     # (one flagset's draws)
        on = build(van, ow, "on", seed=4, dungeons="all", leveling="on", _flagset="t")
        assert R.apply_ips(van, R.make_ips(van, on)) == on
        k = R.off(7, L.KILL_HOOK)
        assert on[k] == 0x20 and 0x8000 <= on[k + 1] | on[k + 2] << 8 < 0xC000
        s = R.off(5, L.ROOM_HOOK)
        from gambit import space as SP
        tgt = on[s + 1] | on[s + 2] << 8
        assert on[s] == 0x20 and any(lo <= tgt < hi for b, lo, hi in SP.REGIONS.values() if b == 5)
        t = L.COMMON_BG + 16 * L.ICON_TILE
        assert any(on[t:t + 16]) and not any(off[t:t + 16])     # the icon; the markers never use its tile
        hud = on.find(L.HUD_COLUMN[:4]) + 4                         # (the XP icon in the status bar's template)
        from gambit import overworld as O, offers as OF, space
        diff = [i for i in range(len(van)) if on[i] != off[i] and i != hud   # leveling touches only its own bytes,
                and not O.B <= i < O.B + 128                    # the take-any caves' destinations,
                and not R.off(5, 0xAC2A) <= i < R.off(5, 0xB000)]   # the item deck (no heart containers in it)
        from gambit import letter as LT, relics as RL, bombup as BU
        ub = van.find(LT.USE_B) + len(LT.USE_B) - 1              # (Link's B: its JSR moves with bank 5's routines)
        ok = lambda i: (ub <= i < ub + 3 or k <= i < k + 10 or s <= i < s + 4 or t <= i < t + 16 or
                   R.off(4, 0xB480) <= i < R.off(4, 0xBF50) or R.off(5, 0xB8A0) <= i < R.off(5, 0xBF50)   # (bank 5's regions)
                   or R.off(1, 0xB760) <= i < R.off(1, 0xBF50) or R.off(1, 0x8A07) <= i < R.off(1, 0x8A1B)   # (the wood shop: after the sword: bank 1's routines move)
                   or R.off(2, 0xB000) <= i < R.off(2, 0xB100)          # (gambit.title's file code: the options')
                   or R.off(1, 0x8000) <= i < R.off(1, 0x804C)          # (the quotes' pointers, and the words
                   or any(R.off(b, lo) <= i < R.off(b, hi) for b, lo, hi in space.REGIONS.values() if b in (1, 5))   #  that move with them)
                   or R.off(4, 0xA041) <= i < R.off(4, 0xA043)          # (2026-12-08: a bank 4 routine's JSR: it moves)
                   or any(R.off(5, a) <= i < R.off(5, a) + 3 for a in (RL.ROW_HOOK, *RL.CLOSE_ENTRIES))
                   or R.off(7, RL.BOMB_HOOK) <= i < R.off(7, RL.BOMB_HOOK) + 3
                   or R.off(4, RL.STATUE_HOOK) <= i < R.off(4, RL.STATUE_HOOK) + 3
                   or R.off(1, RL.FIRE_HOOK) <= i < R.off(1, RL.FIRE_HOOK) + 3
                   or R.off(4, RL.BUBBLE_HIT) <= i < R.off(4, RL.BUBBLE_HIT) + 7
                   or any(R.off(7, h) <= i < R.off(7, h) + 5 for h in (RL.ROD_PAL_HOOK, RL.ROD_SHOT_HOOK, RL.BOOM_HOOK))
                   or R.off(5, RL.xray_hook(van)) <= i < R.off(5, RL.xray_hook(van)) + 3
                   or R.off(5, RL.ROOM4_HOOK) <= i < R.off(5, RL.ROOM4_HOOK) + 3   # (gambit.relics' stubs move with them)
                   or R.off(5, RL.SPEED_AT) <= i < R.off(5, RL.SPEED_AT) + 3      # (the Gem of Haste's)
                   or R.off(4, 0x83C5) <= i < R.off(4, 0x83C5) + 3      # (the Ember Hourglass' aim: its routine moves)
                   or R.off(4, 0xB0CB) <= i < R.off(4, 0xB0CB) + 3      # (gambit.stats' forced bomb drop count: its stub moves)
                   or i in (R.off(5, 0x8825), R.off(5, 0x8826))          # (the guard room's door-behind hook: moves)
                   or R.off(5, 0xAB73) <= i < R.off(5, 0xAB73) + 3      # (2026-12-12: gambit.overworld's push_again stub moves)
                   or any(R.off(1, h) <= i < R.off(1, h) + 3 for h in (BU.SELL_PRICE, BU.SELL_ADD)))   # (gambit.bombup's too)
        assert all(ok(i) for i in diff), [hex(i) for i in diff if not ok(i)][:6]
    # (owner 2026-12-03) leveling on, Gambitomize off: no heart container in a level or at the coast: blue potions
    from gambit import deck as DK, dungeons as D
    for dset in ("1q", "2q"):
        out = build(van, "1q", "none", 2, "own", "on", dungeonset=dset, gambitomize="off")
        for slot in D.slots(dset)[:2]:
            items = out[D.block_address(slot) + 0x200:D.block_address(slot) + 0x280]
            assert not any(x & 0x1F == DK.HEART_CONTAINER for x in items), dset
        assert out[R.off(5, DK.COAST_HOOK) + 1] == DK.BLUE_POTION
    print(var, "ok")
