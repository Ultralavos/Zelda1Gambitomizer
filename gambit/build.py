"""python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit|chaos|random]
    [--markers none|have|on|random] [--dungeons vanilla|own|all] [--leveling off|on] [--woodsword]
    [--start normal|easy|full|wood] [--dungeonset 1q|2q|shapes] [--shrines] [--items] [--enemies]
    [--relics on|off|random] [--gambitomize on|off|random] [--majors off|items|intra|full|random]
    [--candles on|off|random] [--ehp|--bhp normal|2|4|random] [--elv|--blv normal|1|2|random] [--seed N]
    (every option but --overworld and --markers also takes random: --leveling random, --shrines random, ...)
    [--noflash] [--ctrl1] [--selectswap]

Takes a clean PRG0 or PRG1 ROM and writes the patch for that ROM."""
import sys

from . import VERSION, overworld, rom as R


OVERWORLDS = ("1q", "2q", "gambit", "chaos", "random")


CODE = []                               # (the last build's file code: gambit.title's indexes)
SEED = []                               # (the last build's seed with its flagset: every draw's)
SPOILER = []                            # (owner 2026-12-08: the last build's spoiler log, gambit.spoiler)


def build(src: bytes, ow: str = "gambit", markers: str = "none", seed=None, dungeons: str = "vanilla",
          leveling: str = "off", player=(), deal: bool = True, woodsword: bool = False,
          start: str = "normal", dungeonset: str = "1q", shrines: bool = False, items: bool = False,
          enemies: bool = False, relics="on", gambitomize="on", majors="off", candles="on", mix="off",
          ehp="normal", elv="normal", bhp="normal", blv="normal", elmode="normal", ganonzelda="no", hard="off",
          bossmix="off", owshuffle="all", triforces="8", trimin=0, trimax=8, spoiler="off",
          race="off", shopdecks="off", _flagset=None) -> bytes:
    """Every option but the overworld and the markers (theirs: the seed's own draw) may be "random": drawn here from
    the seed, apart from every other draw (a seed's game is the same whichever options are random or not)."""
    import random
    opt = random.Random(f"gambitomizer options {seed}")

    def pick(v, choices):
        return opt.choice(choices) if v == "random" else v

    def onoff(v):
        return pick({True: "on", False: "off"}.get(v, v), ("off", "on")) == "on"
    dungeonset = pick(dungeonset, ("1q", "2q", "shapes"))
    dungeons = pick(dungeons, ("vanilla", "own", "all"))
    leveling = pick(leveling, ("off", "on"))
    start = pick(start, ("normal", "easy", "full", "wood"))     # ("level9" is never picked at random)
    woodsword, shrines, items, enemies, relics, gambitomize = (
        onoff(v) for v in (woodsword, shrines, items, enemies, relics, gambitomize))
    from . import majors as MJ
    majors = pick(majors, MJ.MODES[1:]) if not gambitomize else "off"   # (owner 2026-12-03: Gambitomize off only)
    candles = onoff(candles)            # (owner 2026-12-03: Blue/Red Candle Changes)
    mix = onoff(mix)                    # (owner 2026-12-03: Enemy Mix)
    from . import scaling as HL         # (owner 2026-12-04: enemy / boss health and levels)
    ehp, bhp = (pick(v, HL.HP_MODES) for v in (ehp, bhp))
    elv, blv = (pick(v, HL.LV_MODES) for v in (elv, blv))
    elmode = pick(elmode, HL.LEVEL_MODES)   # (owner 2026-12-04: Enemy Level-Up, Normal or Progression)
    from .dungeons import GZ_MODES
    ganonzelda = pick(ganonzelda, GZ_MODES)     # (owner 2026-12-04: Shuffle Ganon and Zelda: no, linked, unlinked)
    from . import hard as HD            # (owner 2026-12-04: Hard Mode, Gambitomize only)
    # (owner 2026-12-06) Difficulty: off Casual, on Normal, hardcore Hardcore (Gambitomize only)
    hard = pick({True: "on", False: "off"}.get(hard, hard), ("off", "on", "hardcore"))
    HD.HARD["on"] = hard in ("on", "hardcore") and gambitomize
    HD.HARD["core"] = hard == "hardcore" and gambitomize
    # (owner 2026-12-07) Normal: one heart container card more in the deck
    extra_hc = 1 if HD.HARD["on"] and not HD.HARD["core"] else 0
    bossgroups = onoff(bossmix)         # (owner 2026-12-05: Boss Mix, gambit.bossgroups)
    # (owner 2026-12-08) Overworld Shuffle: all caves (as before), vanilla, dungeons only, open 1-8; Level 9's
    # triforces: 0-8, open (0), a range (trimin-trimax) or random (0-8)
    owshuffle = pick(owshuffle, overworld.OW_SHUFFLES)
    assert owshuffle in overworld.OW_SHUFFLES, owshuffle
    if triforces == "open":
        need = 0
    elif triforces == "random":
        need = opt.randint(0, 8)
    elif triforces == "range":
        lo, hi = sorted((int(trimin), int(trimax)))
        need = opt.randint(max(lo, 0), min(hi, 8))
    else:
        need = int(triforces)
    assert 0 <= need <= 8, need
    # (owner 2026-12-08) seeds differ across flagsets: the options as they play (random ones as drawn) are part of
    # every later draw's seed (the file code's too); the seed shown stays the one given
    shown = seed
    if ow == "random":                  # (the overworld and the markers drawn as the options are: in the flagset as
        ow = opt.choice(OVERWORLDS[:4])  #  they play)
    from . import markers as M0
    markers = M0.pick(markers, opt.random())
    shopdecks = onoff(shopdecks) and gambitomize   # (owner 2026-12-12: Item Shop Decks, gambit.offers; drawn last: the
                                                   #  other random options' draws as before)
    flagset = "|".join(str(v) for v in (ow, markers, dungeonset, dungeons, leveling, start, woodsword, shrines, items,
                                        enemies, relics, gambitomize, majors, candles, mix, ehp, elv, bhp, blv, elmode,
                                        ganonzelda, HD.HARD["on"], HD.HARD["core"], bossgroups, owshuffle, need,
                                        "maps" if spoiler == "maps" else spoiler == "on", deal, race == "on") + (("shopdecks",) if shopdecks else ()))
    seed = f"{seed}|{flagset if _flagset is None else _flagset}"
    SEED[:] = [seed]   # (_flagset: tests that compare two options' games)
    bdeal = None
    if bossgroups:
        from . import bossgroups as BG, ganon as GN0
        bdeal = BG.deal(seed, GN0.second(seed))
    HL.configure(seed, ehp, elv, bhp, blv, elmode)
    from . import markers as M
    R.version(src)
    src = R.GAME_HEADER + bytes(src[R.HEADER:])     # (owner 2026-12-05: the game's own header, whatever the ROM's)
    if R.custom(src):                   # (owner 2026-12-04: custom graphics: the tiles the game never draws blank)
        src = R.blank_unused(src)
    from . import space
    out = R.expand(src)                 # (256 KB: banks 8-14 new; gambit.rom)
    space.reset(out)
    from . import enemies2 as E2w       # (owner 2026-12-10: the bone grey Manhandla's wand hook: its trampoline in bank 1's
    E2w.reserve_wbeam(out, E2w.variants(seed) if enemies else None, relics)   #  first bytes, which the game copies into WRAM -
    rare_gold = bool(enemies) and ow in ("gambit", "chaos", "1q", "2q") and E2w.rare(seed, shrines)   # (owner 2026-12-11: the rare
                                        #  gold Aquamentus in a shrine's room of its own; three more caves on the overworld: gambit.rare)
    from . import rare as RA
    rare_at, rare_lv = RA.where(seed)   # (owner 2026-12-11: its shrine, the level its shutter opens at)
                                        #  before anything else takes them; again after the second quest's new ROM)
    from . import columns as CL0
    CL0.OLD.pop(id(out), None)          # (a ROM before at the same id: its heaps' moves aren't this one's)
    import random
    rng = random.Random(f"gambitomizer {seed}")
    mode = markers                      # (drawn with the options, above)
    if ow == "gambit":
        overworld.gambit_base(out, None, RA.gambit_plan(bytes(src), random.Random(f"gambitomizer {seed} rare caves"))
                              if rare_gold else None, candles=candles)
    elif ow == "chaos":
        overworld.gambit_base(out, None, overworld.chaos_plan(bytes(src), rng, owshuffle if deal else "all",
                              random.Random(f"gambitomizer {seed} overworld shuffle"), RA.EXTRA if rare_gold else 0), candles)
    elif ow == "2q":
        overworld.check(out)
        out = overworld.second_quest_option(out)
        overworld.brown_and_candles(out, candles)
    else:
        assert ow == "1q", ow
        overworld.check(out)
        overworld.brown_and_candles(out, candles)
    if rare_gold and ow in ("1q", "2q"):  # (owner 2026-12-11: the other quest's screens, three, for the old men)
        RA.quest_screens(out, bytes(src), 2 if ow == "2q" else 1, random.Random(f"gambitomizer {seed} rare caves"))
    if gambitomize and ow == "2q":      # (owner 2026-12-03) the second quest's three extra candle shops: secrets
        for n, d in overworld.Q2_CANDLE_SECRETS.items():
            s = overworld.screen(n)
            assert out[overworld.B + s] >> 2 == 0x1E, n
            out[overworld.B + s] = d << 2 | out[overworld.B + s] & 3
    overworld.top_up_large(out, 2 if ow == "2q" else 1)   # (owner 2026-12-07: four large secrets, before the deal)
    if deal:                            # (owner 2026-12-03: always; deal=False, the designed placements, tests only)
        overworld.shuffle_armos(out, 2 if ow == "2q" else 1, random.Random(f"gambitomizer {seed} armos"))
    if deal and ow != "chaos":          # (Chaos deals its own: chaos_plan)
        if owshuffle in ("all", "open"):
            overworld.deal_entrances(out, 2 if ow == "2q" else 1, random.Random(f"gambitomizer {seed} entrances"))
        if owshuffle in ("dungeons", "open"):
            overworld.place_levels(out, 2 if ow == "2q" else 1, owshuffle,
                                   random.Random(f"gambitomizer {seed} overworld shuffle"))
    quest = 2 if ow == "2q" else 1
    if rare_gold:                       # (their markers always: each on a screen with a marker's way in)
        RA.settle(out, quest if ow in ("1q", "2q") else 0, random.Random(f"gambitomizer {seed} rare settle"))
    if woodsword:                       # (the wood sword cave to a random entrance open from the start)
        overworld.shuffle_wood_sword(out, quest, random.Random(f"gambitomizer {seed} wood sword"),
                                     keep_levels=deal and owshuffle != "all")   # (the levels stay where they're put)
    assert leveling in ("off", "on"), leveling
    if leveling == "on":                # (leveling's heart containers: the take-any caves become rupees and a game)
        overworld.swap_take_anys(out, quest, random.Random(f"gambitomizer {seed} take any"))
    secret = None
    if shrines:                         # (four potion shops become shrines A-D; a fifth the smuggler's hint)
        from . import shrines as SR, secret as SC
        SR.place(out, quest, random.Random(f"gambitomizer {seed} shrines"))
        sr = random.Random(f"gambitomizer {seed} shrine secret")
        hint = SC.place_hint(out, quest, sr)
        spot = SC.choose(out, bytes(src), ow, quest, sr) if sr.random() < SC.CHANCE and not rare_gold else None
        #   (2026-12-11: never with the rare seed's old men - bank 1 has no room for both caves' code)
        if spot:
            spot = SC.build(out, spot)  # (None: no layout left for it)
        if spot:
            spot["sale"] = sr.choice(SC.SALES)
        secret = dict(spot=spot, hint=hint)
    from . import relics as RL
    overworld.TRIMMED.clear()
    if relics:                          # (owner 2026-12-11: shops A and C 3 each - a medium secret, a third relic shop)
        overworld.trim_shops(out, quest, random.Random(f"gambitomizer {seed} trim shops"))
    if shopdecks:                       # (owner 2026-12-12: the shops 3, 2, 2, 1 - a door repair and secrets)
        overworld.deck_shops(out, quest, random.Random(f"gambitomizer {seed} deck shops"))
    relic_shops = RL.place(out, quest, random.Random(f"gambitomizer {seed} relic shops")) if relics else []   # (three potion shops, the book's)
    overworld.fix_any_roads(out, quest)  # (wherever the deal put them)
    overworld.fix_recorder(out, quest)  # (the whirlwind to the levels where the deal put them)
    extra = []
    if secret and secret["spot"]:
        sp = secret["spot"]
        extra = [(sp["screen"], sp["col"], sp["row"], sp["icon"], sp["base"], SC.ON, SC.ON_BIT)]
    rare_screens = RA.finish(out) if rare_gold else None   # (owner 2026-12-11: the rare seed's three old men)
    from . import columns as CL
    CL.trim(out)                        # (the overworld's columns all in: their heaps packed, room for the markers)
    if rare_gold:                       # (owner 2026-12-11: the old men's markers, whatever the mode)
        extra += RA.marks(out, rare_screens, quest if ow in ("1q", "2q") else 0)
    M.apply(out, overworld.marks(out, quest if ow in ("1q", "2q") else 0), mode, extra)   # (the markers, after)
    assert start in overworld.STARTS, start
    overworld.set_start(out, *overworld.pick_start(out, start, quest, random.Random(f"gambitomizer {seed} start")))
    from . import dungeons as DG, oldman, offers
    plan = None
    from . import levelsets as LS       # (owner 2026-12-09: with Enemy Mix, the levels' enemy sets dealt)
    lsets = LS.deal(seed) if mix else None
    if shrines:                         # (planned before the dungeons: Shuffle Dungeon Items deals over them too)
        plan, grid = SR.plan(DG.parse(bytes(src)), dungeonset, random.Random(f"gambitomizer {seed} shrine rooms"),
                             LS.sets_of(lsets) if lsets else None, gold=rare_at if rare_gold else None)
        if bdeal:                       # (the guardians from their boss groups' blocks)
            BG.redraw_shrines(plan, bdeal, seed, rare_at if rare_gold else None)
    if bdeal:                           # (each level's block: every block in 3 of the levels and shrines at least)
        btiers = BG.tiers(seed, [sh["boss_set"] for sh in plan or ()])
    it = (plan, random.Random(f"gambitomizer {seed} items")) if items else None
    DG.return_fix(out)                  # (owner 2026-12-07: out of a level, Link back where he came in, always)
    from . import omb as OB             # (owner 2026-12-12: the old man boss, 1 seed in 100: Random Shapes, Ganon and
    omb = OB.chosen(seed, dungeonset, ganonzelda, enemies)   #  Zelda not shuffled or linked; New Enemies on)
    OB.LAST.clear()
    moved, men = DG.shuffle(bytes(src), out, dungeons, random.Random(f"gambitomizer dungeons {seed}"), dungeonset, it,
                            ganonzelda, omb)
    if bdeal:                           # (the boss rooms from their blocks; before the majors' walk)
        BG.redraw_levels(DG.LAST, bdeal, btiers, seed, gambitomize)
        DG.write(out, DG.LAST, dungeonset)
    if majors != "off":                 # (the Major Item Shuffle, after the rooms: gambit.majors)
        MJ.shuffle(DG.LAST, out, majors, random.Random(f"gambitomizer {seed} majors"))
        DG.write(out, DG.LAST, dungeonset)
    eng = offers.apply(out, seed, shrines,   # (Gambitomize: the shops, prices, secret amounts; old men's items;
                       "hearts" if leveling == "on" else "taken", secret, gambitomize,   #  the wood sword cave's
                       relics, rare_gold, shopdecks)                                               #  shop; Relics: the relic odds)
    if gambitomize:                     # (off: the levels' old men as vanilla)
        oldman.apply(out, moved, eng["labels"], men, oldman.takers(seed))
    oldman.tunic_fix(out, bool(relics))   # (owner 2026-12-09: a ring from a person shows on Link at once; 2026-12-13:
                                          #  an old man's relic not taken, out of the line as he goes)
    shrine = None
    if shrines:
        SR.roars(plan)
        shrine = SR.apply(out, plan, grid, dungeonset, eng["labels"], secret["spot"])
    from . import roar
    roar.apply(out)                     # (always: -ROAR- on the status bar, from the room's item setup)
    from . import deck
    if not gambitomize and leveling == "on":   # (owner 2026-12-03: no deck, leveling's containers: blue potions)
        from . import leveling as LV
        LV.hearts_to_potions(out, bytes(src), dungeonset)
    if gambitomize:                     # (off: no item deck)
        deck.apply(out, bytes(src), seed,   # (the item deck; after the dungeon shuffle; leveling off: 9
                   (0 if leveling == "on" else deck.HEART_CARDS) + extra_hc, dungeonset, shrine, None,       #  heart
                   relics)                                                                      #  containers)
    push = overworld.push_screens(out, quest)
    if mix:                             # (Enemy Mix, ZORA's: gambit.mix; the rooms and screens final)
        from . import mix as MX
        own = LS.owned_of(DG.LAST)      # (owner 2026-12-10: the levels' rooms as Gambit built them)
        LS.apply(out, bytes(src), seed, lsets, plan, (0 if dungeonset == "2q" else 2) if shrines else None, own)
        mixrep = MX.apply(out, bytes(src), seed, push, (0 if dungeonset == "2q" else 2) if shrines else None,  # (the
                          own)                                                                                 #  shrines too)
    HL.apply_table(out)                 # (the health table, after the mix; the leveled forms' as they are made)
    en = None
    if enemies:                         # (the New Enemies option: gambit.enemies)
        from . import enemies as EN, enemies2 as E2
        en = EN.apply(out, kill=leveling != "on",                       # (plum or frost: no Bombamentus)
                      plum=E2.variants(seed)["aquamentus"] != "grey", gleeok=E2.variants(seed)["gleeok"],
                      aqua_at={"rose": E2.ROSE_AT, "dark": E2.DAQ_AT}.get(E2.variants(seed)["aquamentus"]))
        from . import ganon as GN       # (owner 2026-12-04: the hard fight's second helper, the seed's)
        en["goh_xp"] = {t: E2.GFORM_XP[f] for t, f in E2.gohma_forms(E2.variants(seed)).items()}
        e2 = E2.apply(out, en, bytes(src), mix, GN.second(seed), {**E2.variants(seed), "gold": (rare_at + 1, plan[rare_at]["rare"]) if rare_gold else None}, bossgroups,
                      GN.pick_standin(out, bytes(src), seed), E2.vire_table(DG.LAST, mixrep["groups"] if mix else None))  #  forms; with Boss Groups the Ganon helper's tiles are the common block's;
                                        #  the hard fight's stand-in for the Lanmolas, the seed's)
        en = {**en, **{"e2_" + k: v for k, v in e2.items()}, "wdeath": e2["death"]}   # (leveling's kill: DEATH first)
    elif mix:                           # (the blue Moblin's colors in a level)
        from . import enemies as EN
        EN.moblins_only(out)
    from . import leveling as LV
    LV.RARE_ROOM[0] = rare_gold         # (owner 2026-12-11: the rare room's shutter, gambit.rare's RROOM)
    if leveling == "on":
        LV.apply(out, en, prize=shrines)
    else:                               # (the room hook: the shrine prize forgotten; LAVOS's test items)
        from . import leveling as LV
        LV.room_hook(out, xp=False, prize=shrines)
    from . import letter
    letter.apply(out, bribe=shrines, need=need)    # (the letter is used up; with Shrines, Level 9's guard takes it)
    from . import bombup as BU          # (owner 2026-12-04: the bomb upgrade, always; the levels' sellers with Gambitomize)
    BU.picture(out)
    from . import ganon as GN
    GN.top_bank8(out)                   # (always: his shutters open as the Triforce of Power is touched)
    from . import hints as HN           # (owner 2026-12-07: the seed's hints, every vanilla one gone; bank 8's words)
    m9 = (men or {lv: oldman.room_num(n) for lv, n in oldman.ROOMS.items()}).get(9)
    HN.apply(out, seed, dict(deck=gambitomize, hearts=(0 if leveling == "on" else deck.HEART_CARDS) + extra_hc, relics=relics,
                             shrines=shrines, enemies=enemies, quest=quest),
             DG.LAST, (moved or {}).get(9, {}).get(m9, m9) if gambitomize and m9 is not None else None,
             (RA.words(rare_at, rare_lv) if rare_gold else []) + ([OB.WORDS] if OB.LAST else []))
    if OB.LAST:                         # (owner 2026-12-12: the old man boss's frame; his words past the rare ones)
        OB.install(out, HN.RARE_Q[0] + (len(RA.words(rare_at, rare_lv)) if rare_gold else 0), bytes(src))
    if rare_gold:                       # (owner 2026-12-11: the three old men's words past the hints')
        RL0 = __import__("gambit.relics", fromlist=["extend9"])
        RL0.extend9(out, {RA.FN_RCAVE: "rcave"}, lambda org: RA.bank9(org, rare_screens, HN.RARE_Q[0]))
        RL0.extend9(out, {RA.FN_RROOM: "rroom"},
                    lambda org: RA.room9(org, rare_at, plan[rare_at]["rare_from"], rare_lv))
        RA.stub(out, eng["labels"]["rcj"])   # (bank 1: q0a free now; before the relics' words, which fit what's left)
    l9 = [lv for lv in (DG.LAST.levels if DG.LAST else ()) if lv.level_num == 9]   # (owner 2026-12-07: Ganon's guard
    GN.GUARD.update(rooms=list(l9[0].room_nums) if l9 else None, dset=dungeonset)   #  from Level 9's own rooms)
    from . import enemies2 as E2f       # (owner 2026-12-08: a frost boss in the seed - the Fire Bracelet may be dealt)
    fz = bool(enemies) and "frost" in [E2f.variants(seed)[b] for b in ("aquamentus", "digdogger", "gleeok", "manhandla")]
    RL.FROST_MAN[0] = bool(enemies) and E2f.variants(seed)["manhandla"] == "frost"   # (owner 2026-12-13: FIRE's double)
    RL.GREY_MAN[0] = bool(enemies) and E2f.variants(seed)["manhandla"] == "grey"     # (owner 2026-12-13: WDBL - the
    RL.FIREBATS[:] = E2f.firebat_targets(E2f.variants(seed)) if enemies else []      #  grey's wand beam, the Frozen
    RL.PLUM_DOD[0] = bool(enemies) and E2f.variants(seed)["dodongo"] == "plum"       #  Wand Tip on the firebats)
    from . import stats as ST           # (owner 2026-12-10: the stats card's take, bank 9 - before the gate's install)
    # (owner 2026-12-10) the credits' rooms: Levels 1-9's (as Gambit built them, else the game's), Shrines A-D's cells
    lvw = DG.LAST if DG.LAST is not None else DG.parse(bytes(out))
    lrooms = {lv.level_num: sorted(lv.room_nums) for lv in lvw.levels}
    ST.prepare(out, relics, shrines, secret["spot"]["screen"] if secret and secret["spot"] else None, woodsword,
               bool(enemies), ([lrooms.get(k, []) for k in range(1, 10)],
                               [sorted(sh["cells"]) for sh in plan] if shrines and plan else None))
    RL.install(out, random.Random(f"relics {seed}"), relic_shops, relics, BU.amount(seed),   # (the gate into banks
               SR.PRIZE if shrines else None, gambitomize, fz)                             #  8-14; the seed's relics)
    if gambitomize:                     # (after the relics' words: bank 1's last rooms)
        BU.sellers(out, BU.amount(seed), BU.price(seed))
    GN.top_shutters(out)
    HD.apply(out)                       # (owner 2026-12-06: Hardcore's 1 container, its hearts after a death)
    if bdeal:                           # (the tiles and frames, then the common block's load: last, after the markers)
        BG.load(out, BG.pack(out, bytes(src), bdeal)["common"])
        BG.set_tiers(out, btiers)
    from . import title as TI           # (owner 2026-12-07: the title's words, the file code)
    CODE[:] = TI.code(seed, dict(ow=ow, markers=markers, dungeons=dungeons, leveling=leveling, deal=deal,
                                 woodsword=woodsword, start=start, owshuffle=owshuffle, triforces=need, spoiler=spoiler != "off", race=race == "on", dungeonset=dungeonset, shrines=shrines, items=items,
                                 enemies=enemies, relics=relics, gambitomize=gambitomize, majors=majors,
                                 candles=candles, mix=mix, ehp=ehp, elv=elv, bhp=bhp, blv=blv, elmode=elmode,
                                 ganonzelda=ganonzelda, hard=hard, bossmix=bossmix))
    TI.apply(out, shown, CODE)        # (the title shows the seed as given)
    from . import slots as SL
    SL.apply(out)                       # (owner 2026-12-10: two save files; the third's room is the stats cards')
    ST.apply(out)                       # (owner 2026-12-10: the stats card: its clock)
    from . import statscreen as SS      # (owner 2026-12-10: the card's pages after the credits)
    vf = E2f.variants(seed) if enemies else None
    forms = None
    if vf:
        forms = {b: vf[b] for b in ("aquamentus", "dodongo", "manhandla", "gleeok", "digdogger", "gohma")}
        forms["patra"] = vf["patra"] if vf["patra"] == vf["patra2"] else f"{vf['patra']}/{vf['patra2']}"
    SS.apply(out, list(RL.SEED) if relics else [], forms, eng["tri"] if gambitomize else None, shown, shrines)
    from . import player as P
    P.fast_text(out)                    # (always)
    P.apply(out, player)                # (the player's options: not the seed's game)
    from . import spoiler as SP         # (owner 2026-12-08: the spoiler log, from the finished game)
    special = {sc: "Relic shop" for sc in relic_shops[:RL.NSHOPS]}
    special.update({sc: "Book old man" for sc in relic_shops[RL.NSHOPS:RL.NSHOPS + 1]})
    if secret:
        special[secret["hint"]] = "Smuggler's hint"
    overworld.push_again(out, quest)    # (owner 2026-12-12: C4's and H10's rock moves every visit)
    SPOILER[:] = [SP.make(out, shown, quest, {
        "overworld": ow, "overworld shuffle": owshuffle, "level 9 triforces": need, "start": start,
        "wood sword cave shuffled": woodsword, "gambitomize": gambitomize, "difficulty": hard, "relics": relics,
        "shrines": shrines, "leveling": leveling, "dungeon quest": dungeonset, "dungeon rooms": dungeons,
        "item shop decks": shopdecks, "_seed": seed, "_maps": spoiler == "maps", "_hearts": (0 if leveling == "on" else deck.HEART_CARDS) + extra_hc}, special)]
    if secret and secret["spot"]:
        SPOILER[0] += f"\nSMUGGLER'S CAVE (opens with all 4 shrine prizes)\n  {overworld.name(secret['spot']['screen'])}\n"
    if race == "on":                    # (owner 2026-12-08: Race ROM, last: the levels' and overworld's data scrambled)
        from . import race as RC, dungeons as DG2
        RC.apply(out, seed, [(DG2.BLOCK_HIGH[0 if dungeonset == "2q" else 2] << 8, 0x300)] if shrines else [],
                 [(DG2.BLOCK_HIGH[1 if dungeonset == "2q" else 3] << 8, 0x300)] if shrines else [])
    return bytes(R.finish(out))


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
    dg = "vanilla"
    if "--dungeons" in argv:
        dg = argv[argv.index("--dungeons") + 1]
        args.remove(dg)
    lvl = "off"
    if "--leveling" in argv:
        lvl = argv[argv.index("--leveling") + 1]
        args.remove(lvl)
    st = "normal"
    if "--start" in argv:
        st = argv[argv.index("--start") + 1]
        args.remove(st)
    def opt3(name):                     # --name (on), --name random, or off
        if "--" + name not in argv:
            return False
        i = argv.index("--" + name)
        if i + 1 < len(argv) and argv[i + 1] == "random":
            args.remove("random")
            return "random"
        return True
    ws, shr, itm, enm = (opt3(n) for n in ("woodsword", "shrines", "items", "enemies"))
    rel = "on"
    if "--relics" in argv:
        rel = argv[argv.index("--relics") + 1]
        args.remove(rel)
    cd = "on"
    if "--candles" in argv:
        cd = argv[argv.index("--candles") + 1]
        args.remove(cd)
    mj = "off"
    if "--majors" in argv:
        mj = argv[argv.index("--majors") + 1]
        args.remove(mj)
    gz = "on"
    if "--gambitomize" in argv:
        gz = argv[argv.index("--gambitomize") + 1]
        args.remove(gz)
    dset = "1q"
    if "--dungeonset" in argv:
        dset = argv[argv.index("--dungeonset") + 1]
        args.remove(dset)
    seed = None
    if "--seed" in argv:
        seed = argv[argv.index("--seed") + 1]
        args.remove(seed)
    from . import player as P
    pl = [o for o in P.OPTIONS if "--" + o in argv]
    src = open(args[0], "rb").read()
    sc = {}
    for k in ("ehp", "elv", "bhp", "blv", "elmode", "ganonzelda", "hard", "bossmix", "owshuffle", "triforces", "trimin",
              "trimax", "spoiler", "race", "shopdecks"):  # --ehp normal|2|4|random, --elv normal|1|2|random (and the bosses'), --elmode normal|progression|random
        if "--" + k in argv:
            sc[k] = argv[argv.index("--" + k) + 1]
            args.remove(sc[k])
    out = build(src, ow, mk, seed, dg, lvl, pl, woodsword=ws, start=st, dungeonset=dset, shrines=shr, items=itm, enemies=enm, relics=rel, gambitomize=gz, majors=mj, candles=cd, **sc)
    open(args[1], "wb").write(R.make_ips(src, out))
    if len(args) > 2:
        open(args[2], "wb").write(out)
    print(f"Gambitomizer {VERSION}: {R.version(src)}, overworld {ow}, "
          f"markers {mk}, dungeons {dset} {dg}{" shrines" if shr else ""}{" items" if itm else ""}{" enemies" if enm else ""}, leveling {lvl}, wood sword {"shuffled" if ws else "H8"}, start {st}, relics {rel}, gambitomize {gz}, majors {mj}, candles {cd}, seed {seed}, player {",".join(pl) or "-"}, {sum(a != b for a, b in zip(src, out))} bytes changed")


if __name__ == "__main__":
    main(sys.argv[1:])
