"""The build's one map of the RAM it uses (owner 2026-12-02: before the new enemies). Every byte the build's code
keeps in RAM is listed here with its owner; nothing is used that isn't (tests/test_ram.py checks the modules' own
names against it and that no two overlap).

  the stack page's unused bottom ($0110-$01BF): the game's stack stays above $01C0 in play (checked 2026-12-02: in
    play only $010E-$010F below it change, the game's own). The reset doesn't clear the stack page ($0300-$07FE
    only): a byte read before it is first written can hold anything.
  page $06's unused inventory bytes (saved with the file, cleared for a new one): $066B, bits 1-7 of $0669-$066A
    (bit 0: Level 9's compass, map) and $0678-$067A gambit.relics' state, $0673 gambit.bombup's flags, $0677 XP, $067B the file's flags ($067C is
    the game's own most bombs)
  save RAM $7F00-$7FFE: the item deck and the shrines' room memory (full)
Zero page $00-$0C is the game's scratch, free while a routine of ours runs (not kept across frames)."""

MAP = {
    # (address, size): (owner, what)
    (0x010C, 2): ("relics", "BSTONE, PATRA_X: the boss stones owned (bits), Patra's flip (1; 0 with its stone); the game's clear of $010C at a room's load taken out (relics.BSTONE_CLR)"),
    (0x0160, 3): ("offers", "P: the shop's picks"),
    (0x0163, 1): ("offers", "KIND: the shop's kind"),
    (0x0164, 1): ("offers", "WOOD: this cave is the wood shop"),
    (0x016A, 2): ("relics", "HASTE, BARGAIN: the Gem of Haste, the Ring of Bargaining owned (WRAM_POKES)"),
    (0x016C, 4): ("offers", "BARGAIN's sum, remainder, count (as a shop loads)"),
    (0x0165, 1): ("relics", "EMBER: the Ember Hourglass owned (WRAM_POKES)"),
    (0x0166, 1): ("shrines", "SHRINE: 1-4 in a shrine"),
    (0x0167, 1): ("shrines", "PRIZE: the prize room's item"),
    (0x0168, 1): ("roar", "ROARF: ROAR is up"),
    (0x0169, 1): ("secret", "SALE_N: the pieces this visit sells"),
    (0x0170, 1): ("oldman", "SAVE_X"),
    (0x0171, 1): ("relics", "REGEN: the Regeneration Stone owned (WRAM_POKES)"),
    (0x0172, 1): ("enemies2", "DIGF: a grey Digdogger's fight on"),
    (0x0173, 1): ("enemies2", "DFLUTE: UsedFlute as last seen"),
    (0x0176, 1): ("enemies2", "GOHF: the leveled Gohmas on"),
    (0x0177, 1): ("enemies2", "D1F: the plum Digdogger's phase"),
    (0x0178, 1): ("enemies2", "D1SAVE: its mini's state while it waits"),
    (0x0179, 1): ("enemies2", "D1SLOT: its mini's slot"),
    (0x017A, 1): ("enemies2", "D1CNT: the Keese still to make"),
    (0x017B, 1): ("enemies2", "D1ROOM: the dark room"),
    (0x017C, 1): ("enemies2", "D1KILL: the room's kills before the Keese"),
    (0x017D, 1): ("enemies2", "MANF: the plum Manhandla (3) on"),
    (0x011C, 1): ("enemies2", "PATF: the Patra's eyes' palette (2; 3: the Darkernut Patra on)"),
    (0x011D, 1): ("enemies2", "PTIME: its beams' timer"),
    (0x011E, 1): ("enemies2", "AQF: the plum Aquamentus' phase (1 fight, 2 dark, 3 back)"),
    (0x011F, 1): ("enemies2", "AQK: its dark's Keese killed (4 at most; the Keese's speed-up)"),
    (0x013C, 1): ("enemies2", "AQN: its dark's Keese made"),
    (0x013D, 1): ("enemies2", "AQT: its timer (the next Keese; back, the next edge bat)"),
    (0x013E, 1): ("enemies2", "AQI: its volley's bat"),
    (0x013F, 1): ("enemies2", "PBOMB: the bomb count last seen (the plum Dodongo's room: a bomb set down)"),
    (0x017E, 1): ("enemies2", "MPREV: the Keese it let out last seen"),
    (0x017F, 1): ("enemies2", "MBITE: their bites since"),
    (0x0174, 1): ("leveling", "TMP"),
    (0x0175, 1): ("enemies2", "VIREF: the room's Vires are orange (set by their init)"),
    (0x0180, 20): ("deck", "SPOT, FOFF, CODE, SKIP, TX, ROOMY, AV (14)"),
    (0x0194, 1): ("deck", "CI: the card the deal is at"),
    (0x0195, 1): ("enemies", "PALF: the frame enemy colors were last queued"),
    (0x0196, 1): ("enemies", "LVT: the level enemies see, its sum"),
    (0x0197, 1): ("enemies", "BRN: Darkernuts in the room (each red Darknut's init)"),
    (0x0198, 4): ("relics", "PAL: the picture slots' palettes"),
    (0x019C, 4): ("relics", "OFFER: the relic offered in each picture slot"),
    (0x01A0, 4): ("relics", "LOADED: the relic each picture slot holds"),
    (0x01A4, 13): ("relics", "TMPK, TMPS, SAVY, CNT, TMPO, CURSH, VAL, MSK, TT, F1, F2, PEND, TMPX"),
    (0x01B1, 4): ("relics", "DT: the new room's door types (X-ray Glasses)"),
    (0x01B5, 1): ("relics", "XM: X-ray Glasses' way of writing"),
    (0x01B8, 1): ("enemies", "HARD: the Ropes and Stalfos are the second quest's (set by their init)"),
    (0x01B9, 1): ("enemies", "ROK: the red Octoroks' rocks are red bombs (set by their init)"),
    (0x01BA, 1): ("enemies", "GIBF: the Gibdos are orange (1) or grey (2) (set by their init)"),
    (0x01BB, 1): ("enemies", "LKF: the Like Likes are sword-eaters (set by their init)"),
    (0x01BC, 1): ("enemies", "WIZF: the red Wizzrobes are Bombers (set by their init)"),
    (0x01BE, 2): ("enemies2", "MSTAMP, MBAR: the frame the Moblins were counted; no new charge"),
    (0x01BD, 1): ("enemies2", "DODF: the Dodongos are blue (set by their init)"),
    (0x01B6, 2): ("relics", "SKULL, RODPAL: Skull Ring owned; the wand's palette bit (0 with the Divining Rod)"),
    (0x0120, 1): ("enemies2", "ESLOT: the object InitObject is making"),
    (0x0121, 1): ("enemies2", "RMOB: the red Moblins are leveled (set by their init)"),
    (0x0122, 1): ("enemies2", "LVT: bank 8's LVL sum"),
    (0x0123, 1): ("enemies2", "RES: a bank 8 routine's answer"),
    (0x0124, 4): ("enemies2", "STUN, CHG, CSLOT, CTIME: Link's stun; the Goriya Charger's delay, slot, charge"),
    (0x0128, 3): ("enemies2", "GORF, KEESEF, ZOLF: the room's Goriyas, Keese, Zols are leveled"),
    (0x0100, 1): ("omb", "OMBF: the old man boss's phase (0 off; his room in Level 9: gambit.omb)"),
    (0x0101, 11): ("enemies2", "MDIR: per slot, a red Moblin's charge direction (slots 1-11; $0100, Link's, unused)"),
    (0x0110, 12): ("ganon", "MK: per slot, a monster he called up / a helper"),
    (0x012B, 5): ("ganon", "GFLAG, HRM, HST, HTM, HCN: the driver; the hard fight's room, state, timer, helpers"),
    (0x014C, 9): ("ganon", "GHP, GCNT, GKILL, CP, CM, GROOM, TL, TH, SPT: his health, the counts, the tiles, guards"),
    (0x0130, 12): ("enemies2", "KMARK: per slot, a Keese's step fraction"),
    (0x0155, 11): ("enemies2", "MPOS: per slot 1-11, a charging red Moblin's x ^ y last frame"),
    (0x0140, 12): ("enemies2", "ZMARK: per slot, a Gel's count / a Zol a Gel became"),
    (0x066B, 1): ("relics", "STATE (saved): relics 0-3, 2 bits each (the fairy's inventory slot, never kept)"),
    (0x0669, 2): ("relics", "STATE (saved): relics 4-7 in bits 1-7 (bit 0: Level 9's compass, map - the game's)"),
    (0x0678, 3): ("relics", "STATE 2-4 (saved): relics 8-15, the shops' wares and closings"),
    (0x0677, 1): ("leveling", "XP (saved)"),
    (0x0673, 1): ("bombup/hard", "FLAGS (saved): bit 0 a bomb upgrade from an old man, 1 from a shop, 2 a relic from "
                  "an old man; bits 4-7 gambit.hard's LOST (the heart containers given, * $10)"),
    (0x067B, 1): ("deck/shrines/letter/secret/player", "the file's flags (saved): bit 0 deck, 1 shrines, 2 potion shops "
                  "open, 3 LAVOS's items given, 5-6 the red ring / magical sword broken (gambit.enemies), 7 ON (gambit.secret: the four prizes taken)"),
    (0x7F00, 69): ("deck", "23 bytes a file (save RAM; the last one's high nibble: the Ring of Bargaining's purchases, "
                           "gambit.relics.BARGAIN_SAVE)"),
    (0x7F45, 186): ("shrines", "62 bytes a file (save RAM)"),
}


def check() -> None:
    spans = sorted((a, a + n, who) for (a, n), (who, _) in MAP.items())
    for (a0, e0, w0), (a1, e1, w1) in zip(spans, spans[1:]):
        assert e0 <= a1, f"RAM ${a0:04X} ({w0}) overlaps ${a1:04X} ({w1})"


check()
