# Zelda 1 Gambitomizer

A seeded randomizer for The Legend of Zelda (USA, PRG0 and PRG1), rebuilt from the ground up after Legend of Link.

Rules of the build:

- The instruction booklet (`manual/gen.py` -> `web/manual/`, linked from the page) is kept up to date: anything a
  player would notice gets its words there, and it is made again with every version (`python3 manual/gen.py`;
  `tests/test_web.py` checks). Kept out of it (owner's secrets): the letter, and Ganon's hard fight (magical sword
  and red ring: Lanmolas and the seed's Aquamentus or Gleeok; 0.211: no Lanmolas in a room they're barred from, NSU
  and the rest of ZORA's list; 0.212: there five Darkernuts or five Bomber Wizzrobes instead, the seed's 50/50, in his
  colors, whatever Link's level).
- Everything is decided when the ROM is built. The game only reads tables.
- Not a frame of lag more than the vanilla game.
- Both ROM versions from the start. No ROM is ever committed: the build makes a patch from the player's own ROM.

## Now

`python3 -m gambit.build ROM.nes OUT.ips [OUT.nes] [--overworld 1q|2q|gambit|chaos|random] [--markers none|have|on|random]
[--dungeons vanilla|own|all] [--leveling off|on] [--relics on|off|random] [--seed N]` (see `gambit/build.py` for the
rest). Every option but the overworld and the markers also takes `random`: the seed draws it, apart from the game's
other draws. The page (`web/`): the seed and the flags on top; tabs Overworld / Dungeons, Game Mechanics (leveling,
shrines, new enemies, relics) and Player. Relics off: no relic shops, and the book gives the wand its fire again (the
red candle's 2 and the undead's fire stay).
Gambitomize (on / off / random, `--gambitomize`; owner 2026-12-03): off, the shops, the sword caves, the hint folk and
the levels' old men are the game's own, and there is no item deck (relic shops and shrines work either way). On, the
second quest overworld's three extra candle shops (A15, B6: large secret; H5: medium) are secrets.
Major Item Shuffle (`--majors items|intra|full|random`, Gambitomize off only; `gambit/majors.py`): the 14 majors
(both boomerangs, bow, raft, ladder, power bracelet, recorder, wand, red candle, magic key, book, red ring, silver
arrows, the coast's heart) dealt over their spots; Intra Dungeon also swaps, 50/50 per level, its heart with one of
its cellars; Full adds the 8 levels' hearts. A logic check (overworld walk with ladder and raft, secrets' needs,
ZORA's dungeon walk: Gohma bow, Digdogger recorder, Ganon bow + silver arrows, moats ladder; Level 9 the 8
triforces) swaps a spot Link can't reach with another until all are reached.
The book old man (relics on; a third potion shop): "BRING ME A BOOK AT LEVEL N" (N 8-12); at that level with the
book, two relics at half price (owner 2026-12-05): his own list, the seed's relics of BOOK_RELICS (Skull Ring,
Symbol of Holy Fire, Ember Hourglass, Anti-Statue Charm, Mystical Map, Gem of Haste; 0.213, owner 2026-12-06: and the
boss stones, BOSS_STONES: Stone of Ghoma) shuffled as the seed is made,
dealt in order at each visit, skipping those Link owns or may not have (PREREQ), left and right; Link may then hold
4, the book turns blue, and the one not bought stays wherever else it is.
Relics beyond the shops (relics on, Gambitomize on; owner 2026-12-04): the deck one relic card (tier 1's first Link
may have, kept by its spot), the levels' old men a "relic" among their odds (tier 2's first; 1-3 +5, 4 +5, 5 +5,
6 +10, 7 +10, 8 +20, 9-12 +25 taken evenly from the items above 5, 13-16 always first; declined: that relic gone;
one taken: no more from the old men), the shrines' prizes the same odds (tier 3's first, first in the top table;
shown: kept in the prize room's memory until taken), Level 9's other stair tier 3's first. None while Link holds 3
(the book's not counted; the shops too). The blue book's odds are the red book's.
Test names (alpha; `gambit/leveling.py` NAMES, once a file at its first room): LAVOS (magical sword, 8 bombs, red
candle, recorder, raft, power bracelet) and GANNON! (250 rupees, 16 full hearts, the 8 triforces, red ring, recorder,
bow, silver arrows, magical sword, power bracelet, raft, 8 bombs, red candle, wand).

Every option: in each first-quest level, the hint old man closest to the entrance (Level 7: F12; Level 9: A7, not
the gatekeeper) says "CHOOSE WISELY" and offers two items; Link takes one, the other vanishes (none left: a red potion).

Every option, from Legend of Link 1.0 (`gambit/offers.py`, odds in `gambit/data/old_men_shops.tsv`): Link's level is
his heart containers. Each seed rolls the odds into a line per level for the old men and for each shop kind; an offer
is the first items of the line Link can get (owned ones skipped; a higher tier without the lower gives the lower; no
repeats), worked out at each visit, so offers change as Link levels up (nothing saved yet).
- Old men: two items, free. Shops: three, at the seed's prices (each item's price +-20% per shop kind). Shop D (G10,
  the one the Gambit overworld has once) offers one level higher. Buy one and the others are gone, and the shop stays
  closed. Their words: A "YOU CAN ONLY BUY ONE.", B "BUY ONE AND THE OTHERS ARE GONE.", C "IF YOU DON'T BUY NOW, MY
  WARES MAY CHANGE ONCE YOU LEVEL UP.", D "I HAVE BETTER WARES THAN THE OTHERS." (written over quotes no first-quest
  place says any more: a second-quest file's Level 3-8 old men of those kinds would say them).
- The item deck (`gambit/deck.py`): levels 1-8's item cellars and heart containers, Level 1's boomerang room,
  Level 2's magical boomerang room, the coast and the Armos (20 spots) take their items from a deck the seed builds:
  1-10 unique cards by the owner's odds (upgrades give the next tier), the rest filler (blue potion 50, bomb pack
  20, key 20, 5 rupees 10), shuffled. A spot takes the next card the first time Link reaches it and keeps it until
  taken; floor spots (the hearts' rooms, the boomerang rooms) skip bomb packs, keys and rupees (none else left: a
  blue potion); the coast skips the ladder (it stays). An item of a card's kind got anywhere removes the earliest
  such card. The deck empty: the letter, then blue potions (floor) or each spot's own filler (bomb pack 50, key 30,
  5 rupees 20). Level 9: one item cellar a red potion, the other the first Link can still get of the seed's order of
  arrow, sword, ring upgrades, magic key, magic shield (all had: a red potion). Saved: 23 bytes a file in save RAM's
  unused page ($7F00), kept at once; the inventory's unused $067B marks a file's deck as set up. 789 bytes of bank 5
  ($AC2A), 14 of the fixed bank; runs once per spot as it loads (the loading frames measured the same as before).
- The triforce caves (Legend of Link 1.0): the white sword cave (D9 on the Gambit overworld) asks for 3-5 triforces,
  the magic sword cave (C16) for 6-8 (the seed's picks; the old man says SHOW ME n TRIFORCES / AND YOU CAN HAVE
  THIS.). With that many, Link takes the first item of the seed's rolled list he doesn't have (an upgrade's next
  tier): 4-triforce odds white sword 25, bow 20, wand 15, ladder 10, recorder 10, bracelet 5, raft 5, candle 5, red
  book 4, blue ring 1; 8-triforce sword 30, bow 30, arrows 20, book 10, ring 5, magic key 5. All had: a red potion.
  Taking it empties the cave for good.
- Secret caves: each size's amount rolled per seed: small 1-20, medium 20-45, large 51-150.
- The bomb upgrade (`gambit/bombup.py`, item $28: the game's bomb with a white plus): + the seed's amount (2-6) of
  most bombs, to 32, and the bag filled. Old men and shops at Legend of Link's odds (one from an old man: no more from
  them; one from a shop: no more from the shops), at the seed's price (75 +-20%, every shop the same); one card in the
  deck, always; a shrine with nothing left: a bomb upgrade, then a red potion. The levels' bomb sellers (Gambitomize
  on) give the seed's amount at the seed's price (shown); with 32 bombs nothing is offered or sold. Drawn and taken
  through gambit.relics' gate (installed with Relics off too); its flags in $0673 (saved).
- No lag: it all runs once as a cave or the old man's room loads (a shop's loading frame measured 12,484 cycles of
  ~29,780; the frames and lag of entering a shop are the same as before). 1,256 bytes of bank 1.

`--markers` (any overworld; on the overworld only, never in caves or dungeons): the icon of the item a secret needs drawn on its square (bomb, red candle on a
green bush, blue candle on a brown or white one; power bracelet, recorder): none (the default), have (once Link has
the item), on, or random (one of the three). Drawn as the screen loads: no cost a frame.

Every overworld (0.072): the choice picks only the screens with an entrance (and their secrets); its own dungeons and
caves are dealt over them at random by the seed, but the wood sword cave stays at H8.
The recorder's whirlwind takes Link to the levels where the seed put them (a level at A15: set down at B15, 0.211).
0.211: a sword or wand swing just as the whirlwind took Link froze the game (the Divining Rod's checks lived in bank 5;
they're in the fixed bank now).

- `gambit` (the default): the Gambit overworld. The second quest's screens (H5, A12 and D13 as the first
  quest's), with 75 entrances, the screens flagged `gambit` (docs/overworld.md): 33 secrets designed for it, 28 open
  screens, and 14 bomb, power bracelet and recorder screens from the quests. Every other screen's secret is gone (plain
  squares). Dungeons 1-9 at A11, D8, C11, E4, A5, E2, G8, F14, D10; every cave placed (gambit.overworld.CAVES). The blue candle burns
  only brown and white bushes, the red any.
- `chaos`: 75 screens drawn at random (`--seed`): A12 a coin flip (the first quest's open door or the second's fairy
  fountain), the four Any roads, the waterfall and every screen open in any overworld (Armos stairs too), then the
  other screens with an entrance in any overworld shuffled and drawn to 75 (D13 and G8 a coin flip between their
  versions); the Gambit overworld's caves and dungeons dealt over them at random, but the wood sword at H8.
- `random`: one of 1q, 2q, gambit, chaos (by the seed).
- `2q`: the second quest's overworld, played in a first-quest save file (its secrets all on, the first quest's own
  gone). `1q`: the first quest's. Both also get the Gambit overworld's brown screens (C9, E12) and its candle rule.

`--dungeons` (Dungeon Room Shuffle, first-quest levels):
- `vanilla` (the default): every room where it is.
- `own`: each level's rooms dealt over its own cells, with their enemies, drops, items and push blocks. The entrance
  goes to a bottom-row cell (the game leaves a level only south off the map's bottom row). The doors and bomb walls
  are dealt again, each axis keeping the level's own mix; shutters open, except those a push block opens (they move
  with the room) and Ganon's. A narrow stair room keeps its east side solid; Zelda is walled north, east and west,
  with Ganon right below her. Level 9's gate old man stands above the entrance. Every room must be reachable (a
  horizontal chute joins east and west only, a vertical one north and south, a T room east, north and west; the
  stairways keep their pairs at their rooms' new cells). The Choose wisely old men move with their rooms.
  `python3 scripts/dungeon_map.py ROM.nes OUT.png --dungeons own --seed N` draws the levels.
- `all`: the room layouts mixed between the levels, then each level shuffled as `own`. The stair rooms' layouts
  are dealt by each level's stairway count (1, 0, 1, 1, 3, 3, 3, 4, 14), the rest to fill each level to its room
  count; a push block's stairs or shutters go with its layout. The entrance, Zelda and Ganon and the people (the
  old men, the bomb upgrade, the hungry Goriya, Level 9's gate) keep their whole rooms in their own level. Each
  level's enemies, items and drops are dealt over the layouts it gets: no enemy on a layout ZORA bars it from, the
  item on a square Link can reach (its level's spot), the triforce on a triforce room's layout when the level has
  one. The stairways keep their pairs, at whichever rooms get those layouts.

`--ganonzelda no|linked|unlinked|random` (Shuffle Ganon and Zelda, owner 2026-12-04; ZORA's Shuffle Ganon and Zelda
and Ganon Must Be Beaten, `gambit.dungeons.ganon_zelda`): `no`, as above. Otherwise Level 9's Ganon and Zelda (their
monsters, item and trigger) move to any room of the level but the way in, the gate, a person's, a push block's or a
stair room, on a layout ZORA allows them; the room's own go to theirs. Ganon keeps his dark, his Triforce of Power
and his trigger: every door of his is a shutter his side, but a bomb wall, which stays (a way past him alive). Zelda's room needs a door on land (the ladder crossing one square of water) that reaches the spot
Link must stand on to reach her (x $70-$80, y $95). Linked: every way into Zelda's room is a shutter of the room
before it, its only one, opened by the Triforce of Power (its trigger LAST_BOSS; Ganon's own room may be that room).
Unlinked: Zelda's doors open; Ganon need not be beaten. Every room but his (and, linked, hers) is reached before
he dies (through his room only by a bomb wall of his). The Triforce of Power (always, owner 2026-12-04): his shutters start opening the frame Link
touches it and are drawn through the fanfare (the game used to open them after it, and the fanfare's palette record
kept the door tiles from being drawn).

Relics added (owner 2026-12-04; each tier now six, a seed deals five): the Mystical Map (tier 1, 75: every level's
map as it's taken, $0668 and Level 9's bit 0 of $066A; the shrines show their host's), the Gem of Haste (tier 2,
100: InitLinkSpeed's $60 becomes ZORA's $60 + rupees / 2, bank 5 $B366, its flag HASTE from the relics' WRAM
pokes), the Ring of Bargaining (tier 3, 175; Gambitomize only: each regular shop purchase after it (shops A-D, not
the wood shop nor a relic shop; counted in TakeItem through gambit.hard's TAKEALL, 9 at most, kept in gambit.deck's
save byte's high nibble) takes 10% off every later regular-shop price and the wood shop's: price * (10 - K) / 10,
rounded up, 10 at least; a price of 10 or less as it is).

Relics added (owner 2026-12-05; each tier now seven, a seed still deals five): the Ember Hourglass (tier 1, 50:
UpdateFireball's aim, bank 4 $83C5, halves both of a new fireball's q-speeds, $041F and $0444, while owned (EMBER
$0165 from the WRAM pokes); chained after gambit.enemies' aim, a leveled Aquamentus' bombs not slowed), the Vampiric
Boomerang (tier 2, 75, offered once Link has a boomerang: owned, the WRAM pokes turn HandleMonsterDied's INC
WorldKillCount (WRAM $7C76) into a JSR to bank 1's free $B751 (WRAM $7EE1): the INC, and with the boomerang's slot,
$0F, a quarter heart through the gate, bank 1's free $ADFA, FN_HEAL $21), the Regeneration Stone (tier 3, 175:
gambit.leveling's room hook, at a scroll's start (mode 6; the overworld runs the hook in modes 4 and 5 too), a quarter
heart while owned, REGEN $0171). FN_HEAL is Legend of Link's quarter heart: $40 onto the partial heart, a full one more
on overflow, never past the containers.

0.225 (owner 2026-12-06): shorter flags. Format "H": the options' choices as one mixed-radix number (the first option
the lowest place; web/app.js' FORMATS holds each format's radices, never changed), in base 36 after the letter: 10
characters at most for today's 23 options, "H0" all defaults. A new option goes at the end with its radix appended
(old strings read it as 0); a list that outgrows its radix needs a new format letter, the old radices kept for
reading. The first format, "G" (a letter per option), is still read. tests/test_flags.py checks the radices.

0.220 (owner 2026-12-06): Difficulty, where Hard Mode was (the option's values kept: off, on, random; hardcore
after them, so old flags keep their meaning): Casual (off), Normal (on: Hard Mode, the shops holding back only the
magical sword and the silver arrows for all 8 pieces) and Hardcore (Hard Mode as it was; a new file's 1 heart container,
bank 2's two $22s; the Choose wisely old men take one from 2 containers, not 4; after a death bank 5's 3 full hearts
become no more than the containers, gambit.hard's apply).
0.218-0.219 (owner 2026-12-06): with leveling on, "LV-N  A-N" over -LIFE- (row 2, columns 22-30): the level enemies
see + 1 and the attack (the sword's damage / 16); gambit.relics' LVDRAW in bank 9, from leveling's room routine and
its heart containers.

0.217 (owner 2026-12-06): six relics (gambit.relics' BOMB_RELICS; their bank 8 routines in bank 9, through TO9: the
same bytes at $BF42 in banks 8 and 9, each JSR SWITCH going on in the other bank; DISP9 at bank 9's $8000).
Tier 2: the Pouch of Extra Potions (125; gambit.hard's TAKEALL sends a potion to POUCH: it adds, at most 4; the
potion's palette offset (WRAM $72F3) and its picture (sprite patterns $40-$41, rewritten: at TOV straight to the PPU,
on a change through the tile buffer; the game's in a cave, its wares the game's potions): 3 orange (palette 2), 4
white with light blue flecks (palette 1); WieldPotion's DEC through the gate to PFIX), the Ghost Farmer Charm (100: a
Ghini's death, $21 or $22, sets the help drop's count to 10, a blue rupee) and the Amulet of Blast Protection (150:
WRAM pokes, the red bombs' damage $29 / $54 2 hearts, not 4; the Bomb Emblem's 4, not 8; the frost blast's own 1
stays). Tier 3: the Bomb Bag of Replenishment (200, after a bomb upgrade: WorldKillCycle's step (fixed $FCAE)
rewritten, its wrap to 0 through bank 4's WRAP to CYCLE: a bomb, to the most), the Explosive Charm (175: Link hurt
by a shot, $53 and up, one of his bomb slots blasting where he stands, state $13 at once: never him) and the Bomb
Emblem (200: a bomb's damage $80; DrawBombOrCloudNoFlashing (fixed $F9C2) JMPs to BDRAW in banks 5 and 2 (the
weapons' update, the whirlwind's: "bombstubs", bank 5 $AF90), palette 2; the blast's sound (state $13, fixed $F950)
to BLAST: BDET, Link within $18 of it and not invincible: 8 hearts, shoved). HandleMonsterDied's INC (the Vampiric
Boomerang's poke before) is always JSR VAMP with either of the Vampiric Boomerang or the Ghost Farmer Charm in the
seed: DIED in bank 9. gambit.enemies' EXPLODE (a grey Gibdo's, a sword-eater's blast) now starts at state $13 with the
blast's sound, as the charm's (never through the Bomb Emblem's hook), and their touches read the red bombs' damage.
Lag: a frame of six kills at once, as before (its work up to 500 cycles more with all six owned); no other frame.

0.216 (owner 2026-12-06): a shrine's hungry Goriya room never has a shutter on its side (the levels already: its own
doors open; the shrines' doors had one in 56 of 93 such rooms over 45 builds; gambit.shrines asserts it now). The
Patra's lag (the Darkernut Patra's 8 eyes: one frame now and then, its worst 29,840 cycles of 29,781): PATF is now the
eyes' palette itself (2, the Darkernut's 3), their draw stores it and hands the game its 2 back (their animation's count
was 3), its worst frame 29,756.
The jade Patra (owner 2026-12-06, 0.216; gambit.enemies2's JPAT): the seed's Patra is the Darkernut one or the jade
one, from Lv13. Jade (its center, its eyes, the jade traps). Nothing a frame while its eyes are all up (the eight-eye
phase is the game's heaviest); an eye's death arms the frame. 2 gone: a pair of jade traps at Link every 128 frames
(up-down or left-right at random); 6 gone: both pairs. The last gone: it's away (its update skipped: not drawn, not
hit) for four bursts of three pairs (a pair every 16 frames, then 48 frames' rest); back with 15 health, a pair on a
random 3 of 4 64-frame beats until it dies. PTIME is its phase (0 the eyes, 1-24 the bursts, 25 back); no new RAM.
Bank 4's room (0.216): the Patra's two hooks are their own blob, and gambit.space.best_fit's spare keeps bank 4's
main run for the code that needs it (enemies2's blobs and the stones' stubs take its small rooms first: 61 bytes over
before, in some builds). The candle rule's bush test is in bank 8 now (gambit.overworld's FN_CANDLE, through the
gate; a 20-byte stub in bank 4 for its 59): it runs only the frame a standing fire's timer ends at a secret bush. Bank 4's
worst build now leaves 52 bytes (test margin 24).

The frost family (owner 2026-12-06, 0.215; gambit.enemies2's FROST): a fifth boss form, the seed's pick among the
others, for Aquamentus (from Lv10) and the Digdogger that splits (from Lv11): ice colors (dark blue, ice blue, white,
palette 3). Every 90 frames (not on the clock) an ice flame (the purple bats' flame, BAT state 2: 1 heart a touch)
appears at a random spot of the room (not within 24 px of Link), 3 up at most; 200 frames on it blasts as a red bomb
(made one by the frost frame as gambit.enemies' BOOM does), 1 heart to Link within $18 and frozen 90 frames (the Goriya
Charger's STUN). The frost Aquamentus' fireballs and the frost Digdoggers' touch (the minis' too) 4 hearts. Sprite
palette 2 (the red bomb's clouds) ice too in the fight; the level's back (LevelInfo, WRAM $6B9A) and the damage table
the game's once none is left. RAM: the plum Aquamentus' AQF / AQK (else the grey Digdogger's DIGF / DFLUTE). All in
bank 8: bank 4 has no room to spare (tests/test_space.py).

Boss stones (owner 2026-12-06, 0.214; tiers 12 / 8 / 8 now, a seed still deals five; the book old man inscribes them
all, BOSS_STONES): the Stone of Aquamentus (tier 1, 50: its volley's second shot, bank 4 $9801, returns from the volley:
one fireball, or one red bomb, or the plum form's one bat), of Dodongo (tier 1, 50: the bloated jump table's Die,
bank 4 $990C, sets the help drop first: a bomb pack, as its stunned death's), of Digdogger (tier 1, 65: a child's target
speed, bank 4 $96E7 and the split's $95C4, $80 | half the fraction: $00A0-$00C0 for $0140-$0180), of Gleeok (tier 2,
125: no flying head, bank 4 $A743), of Manhandla (tier 1, 50, needs a candle: gambit.relics' FIRE, a claw takes a flame
twice and doesn't resist it), of Patra (tier 3, 170: its maneuver flip, bank 4 $AB9F, EORs PATRA_X in place of #1, the
dead TYA gone: always the plain circle), of Ganon (tier 1, 25: his move, bank 4 $AD1E, then Ganon_DrawBody: in sight
as he moves). Owned: BSTONE $010C's bits, PATRA_X $010D, set by SWORD at each load and relic taken. The Gleeok and
Manhandla's tiers and the Manhandla's candle: ours.

Stairs (owner 2026-12-05): Link comes up out of a diamond stair room's stairs where the game puts him, left of the
diamond and outside it (a moved stairway kept its old room's place, which could be inside the diamond); every
stairway's way out must be land he can walk off (not a pocket walled in by blocks). Tracker: Gambitomized levels'
heart rooms hold the deck's item (a box for it); each level's item stairs as its quest has them (1Q: none in Level
2, two in Level 8; 2Q its own); the dungeon map's and side column's windows open above the pointer, the overworld's
too.

Shrines and the letter cave (owner 2026-12-03, built 2026-12-05): with Shrines on, the letter cave (the old man who
gives the letter) is shrine C, so the letter comes only from the deck; the other three shrines are potion shops as
before. A dealt overworld with a second letter cave makes that one a potion shop. The book old man's cave (a potion shop
the relics take) was left out whenever Shrines took the potion shops it needed; now there is one more, so his quote
selection moved to bank 8 (FN_QSEL $22, a 17-byte stub in bank 1 keeps X), and the designed graves' Ghini test too
(FN_GRAVE $23, an 18-byte stub), freeing bank 1 room for his words. Tracker: the UG choice (an upgrade) wherever a
relic can be, Relics on (the deck's spots: its relic card, tier 1; the old men; the shrines' prizes); with leveling on
the heart rooms' boxes are empty (no heart picture).

Bait rooms (owner 2026-12-05): a hungry Goriya's room never has a shutter (the room shuffle opens any it would get;
gambit.dungeons.write checks it). Tracker: the bomb upgrade is a choice in the deck's spots, the old men's and the
shrines' prizes.

The RELICS box's top-left corner (owner 2026-12-05): the submenu never writes that attribute byte ($2BD8; the
game left the spot blank), so after a level's vertical scroll it kept the room's colours (the map's tan). The box's
first row record writes it now ($05, the B box's).

Red Moblins' colours (owner 2026-12-05): a leveled red Moblin set "its" frames to the blue palette, but its frame
count was read as up to the next type's first frame, and the next type's frames are the levels' - 69 frames, every
overworld object's after the Moblin's (boulders, Peahats, Zoras, old men...) turned blue until a weaker one reset
them. Its own 4 now (the blue Moblin's count).

-ROAR- (owner 2026-12-05): it was set from gambit.deck's room routine, which the game skips in a room whose item
bit is set (a room come back to, or entered up out of stairs), and which isn't there with Gambitomize off: no
-ROAR- there. It runs from the room's item setup now (bank 5 $B842's JSR $7314, the taken-bit test), every room.

Level 9's guard room (owner 2026-12-05): with him gone (8 pieces or bribed), coming back in through his north
shutter closed it behind Link for good (the game's door-behind close, bank 5 $8820, and nothing opened it again). That
close skips his room (the one above LevelInfo's start room, $6BAD) when he's gone; with him there it closes as before.

Tracker (owner 2026-12-05): no XP counter; Patra among a room's enemies (the mouse wheel up); Chaos counts the
entrances left (a Chaos overworld's 75 caves less those marked) and the spots still to check; the mouse wheel on an
overworld screen marks what Link needs to get in (bomb, either candle, ladder, power bracelet, recorder, raft: a ?
and its picture); Any Road asks which stairs (1-4: a stair with the number in bold); a relic shop's window lists the
relics Link doesn't own (the one bought is his, the shop X'd out); one Level and one Shrine button, each with its
numbers or letters; Chaos's coast mark opens the coast item's window; the deck's spots in a level (heart room,
boomerang rooms, item stairs, Level 9's stairs): click seen (grey, left there), right-click got.

Grey Digdogger (owner 2026-12-05, New Enemies; Legend of Link's Bomb Digdogger as the owner made it): the Digdogger
that splits in 3, from Lv8 (Boss Levels moves it), bone grey; while it or any of its minis is in the room, three red
bombs on the squares (Link's, two north or south of it, two east or west) on the statues' timer (80, 96, 128 or 240
frames at random: the room's timer $27, idle in its fight) and whenever the recorder is played (it still splits as
ever). Its minis have 10 health and Link's bombs don't hurt them. gambit.enemies2's E2INIT ($38, $18) and the armed
play frame (DFR); DIGF $0172, DFLUTE $0173. Lag: none measured (the minis, six red bombs and Link's sword: 26,107
cycles at most, the game's own 20,916).

Boss families (owner 2026-12-05): bone grey bosses drop red bombs (the grey Digdogger, and the Dodongo that turns
at Lv10, bone grey now: palette 3, the grey Digdogger's colors, was blue); plum bosses send the purple fire bats
(the purple Gohma, the plum Digdogger, the plum Manhandla, the plum Aquamentus, the plum Dodongo); Darkernut bosses fire the red Wizzrobe's beam (the
Darkernut Gohma, the Darkernut Patra, the Darkernut Dodongo, the Beam Gleeok: Darkernut colors and its flying heads' beams since 0.18x). More variations may come.

Plum Aquamentus (owner 2026-12-05; `gambit/enemies2.py` AQP, AQV, AFR): Aquamentus' second form (the seed picks the
grey Bombamentus or it, each boss its own draw: the Dodongo's picks are unchanged), from Lv10, 12 health, the purple
Gohma's colors. Each volley is 3 purple Gohma bats from its mouth at Link, fanned as its fireballs. At half health it
vanishes and the room goes dark: 6 real purple Keese one at a time (a second apart, at random spots 48 px or more
from Link, immune their first 20 frames; 0.210: the last one's ran out too, it stayed immune), a bite 2 hearts and a flame; each one killed speeds the rest up a quarter
(twice their speed at most). Their kills don't count in the room's memory. All dead: the lights come back and it
appears again with the health it had; from then a bat also flies at Link from a random spot on the room's edge
every 2 s. Not with Ganon (his helper is the game's). Bank 4 cost: its volley's hook and the Keese's count (24
bytes), the plum seeds' only; the grey Bombamentus' shot code is left out of them. Checked in the emulator (PRG0,
PRG1): the fan, the dark, the Keese's speed-up count, its return at the health it had, the edge bats; no lag frame in
any phase (5-6 bats out with it).

Plum Dodongo (owner 2026-12-05; `gambit/enemies2.py` PDFR, DODEC): the Dodongo's third form (the seed picks grey,
Darkernut or plum), from Lv10, the purple Gohma's colors. Each time it turns, 2 purple Gohma bats from random spots
on the room's edge fly at Link; each bomb Link sets down, 3 more (6 out at most; 4 with 3 Dodongos up: 5-6 lagged
there). Only arrows stun it (the game's own smoke stun, about 5 s); bomb smoke and fire don't, and the sword can't hurt
it stunned. Stunned, a bat's purple flame on it kills it as the game's stab after the smoke does (the bomb drop,
$50/$51). It still eats bombs: the third kills it. Bank 4: its stunned sword check (none) and its bomb check (no
smoke stun), the plum seeds' only. Checked in the emulator (PRG0, PRG1): the turn and bomb bats, an arrow's stun
and its length, the sword on it stunned (nothing), a flame's kill and its drop, the bomb count; no lag frame with 3
Dodongos (the most a room has) and the bats (2400 frames, three movement seeds).

Jade Digdogger (owner 2026-12-05; `gambit/enemies2.py` JADE, `_jade8`): the trap family's first (jade: dark green,
green, pale green), the split-in-3 Digdogger's ($38) other form (the seed picks the grey one or it), from Lv11. Blade
traps come in pairs, 48 px above and below Link, and slide in (2 px a frame) to where he stood, gone there; a pair
every 90 frames with the big one up, and each mini adds its own pair in that time (2 up: 45, 3: 30). The recorder no
longer splits it (its shrink undone the frame after); a trap on the big one does (the game's own shrink and split).
Its minis take no harm from bombs. The traps are jade too (palette 3) and their touch takes 2 hearts (the game's 1),
both only while it's up (the game's own traps get theirs back). The traps are the game's ($49: their look, their
touch, their block of weapons),
made set up (no formation; the type's attribute: both halves of the draw), held charging at speed 0 (their own update
touches Link and draws them) and moved from bank 8. All bank 8, no new RAM (the grey's DIGF/DFLUTE: one form a seed).
Checked in the emulator (PRG0, PRG1): the pairs and their pace, a trap's touch, the recorder (nothing), a trap's split,
the minis and a bomb (no harm; harmed with the flag off), the traps' look in levels 1, 3, 4, 7, 9; no lag frame (2400
frames with 3 minis, 1200 with the big one).

Jade Gohma (owner 2026-12-05; `gambit/enemies2.py` `_jgoh8`, the traps `_traps8`): the Gohmas' forms are dealt now - the
blue and the red get two different of purple (bats), Darkernut (beams) and jade (traps), either way round (the seed's
one draw of six; the hooks, health, colors and XP by the deal). The jade one, from Lv12, 10 health, 30 XP: in place of
each fireball two trap pairs at once (above and below Link, left and right; the jade Digdogger's traps, now either
way), and each arrow in its eye (its health down) 10 pairs more, one each 12 frames, up-down and left-right by turns.
4 of our traps out at most (6 lagged: a shot's pairs on a burst). RAM: the plum Aquamentus' AQN/AQT/AQI and D1KILL
(never in its room). Checked in the emulator (PRG0, PRG1): either Gohma jade, its shot's pairs, the burst's pace and
turns, the swapped deal (a red purple Gohma's bats), the jade Digdogger on the shared traps; no lag frame (2400 frames
moving, a burst every 300).

Item Shop Decks (`--shopdecks on|off|random`, owner 2026-12-12; `gambit/offers.py`, `gambit/overworld.py`'s
deck_shops; Gambitomize only, off by default): the shops go down to A 3, B 2, C 2, D 1 (after Relics' trim; the caves
taken off become one door repair and small / medium secrets), and each kind has a deck rolled once by the seed from
its odds table (offers.SHOP_DECK_ODDS, lasting items only). The deck is that kind's line at every level, so PICK
offers the first three items Link can still get (an upgrade's lower tier when he lacks it); a purchase still closes
the shop. Once a deck is dry its kind's fallback fills the places left, in order (offers.SHOP_DECK_FALLBACK): A and
B a bomb upgrade (below 32), bait, a blue potion, keys, bombs, a pity heart; C the white sword, then A's; D the bow,
ladder, red candle, recorder, raft, power bracelet, bomb upgrade, letter, then A's. The triforce hold-back (Normal and
Hardcore: the magical sword, silver arrows and red ring for all 8) is off in the shops with the decks. The shops' bomb
upgrade is no longer once only (FLAGS bit 1 ignored): offered again while Link carries fewer than 32 less two
upgrades (room for the deck's card and an old man's: an amount of +6, shops to 20; +2, to 28); the old men in the
levels still offer it once. Shop C says "IF YOU GET ONE OF THESE ELSEWHERE, I'LL REPLACE IT!". With the decks a shop reads its kind's band-0 line whatever Link's level (the other bands' lines empty: bank 1's room), and PICK's item tables run past the relic only then. It joins the flagset only when on (seeds with it off as before), is
drawn last among the random options, and is the last place of flags format I. The spoiler log lists the decks.

Frozen Wand Tip on the firebat bosses (owner 2026-12-13): owned, the purple Gohma, the plum Aquamentus, Manhandla and
Digdogger (its mini too) and the firebat Gleeok take double from its shot and from the wand's stab (where they can be
hurt by them at all); the plum Dodongo doesn't, but stunned, its shot kills it as the bats' flames do (its bomb
drop). gambit.relics' WDBL (bank 8, FN $5D) doubles $07 at every weapon's hit (WRAM $7C16's LDA $04B2,X: a JSR to a
15-byte trampoline in bank 1's WRAM copy, gambit.enemies2.reserve_wbeam's room: TXA / PHA / the gate / PLA / TAX / LDY
$00 / LDA $04B2,X - any bank in); the bone grey Manhandla's wand beam twice moved there too (its $7CCA hook and bank
4 code gone). The Dodongo: BOOM's BO_DOD.

Spoiler Log with maps (owner 2026-12-13): Off, Without maps (the log as before) or With maps: the log adds LEVEL MAPS
in the style of the owner's example log - each level on its block's whole 16 x 8 grid, * a room, - and | the ways
between neighbors (any door, open from either side, its kind not told), an arrow off the entrance room (the way in)
and the staircases by letter (a transport staircase's two rooms; an item cellar's room and the cellar's own grid
spot), from the build's own levels (gambit.dungeons.LAST). With maps is its own game too (owner 2026-12-13: the flagset has "maps" there, Without maps True as before).
Flags format J: format I with the Spoiler Log's radix 3 (I strings still read). Both logs list the shop decks under
the item deck when Item Shop Decks is on.
Checked in the emulator (PRG1): shops A, B, C and D offer their decks' first three, and Shop C skips the bow once
Link has it.

Boss Mix (`--bossmix on|off|random`, owner 2026-12-05; `gambit/bossgroups.py`): one option for ZORA's Randomize Boss
Groups (B40) and Shuffle Bosses (B34), done in Gambit's own build. Each of Levels 1-8 draws which boss block it loads
(ZORA's odds: A and B even, Patra's C rare, rarer in later levels; bank 3's boss-set pointers $8014); Level 9 stays as
it is (its rooms untouched) and the shrines keep their own boss sets; each block is in at least 3 of Levels 1-8 and
the shrines (a short block takes levels from blocks with places to spare; shrines off, Patra's 2). Checked in the
emulator: Patra in Level 1 (block C there), Gleeoks of the common block in levels drawn to A and C. The boss families are dealt into the boss pattern blocks (A: levels 1, 2, 5, 7; B:
3, 4, 6, 8; C: 9) and a common block, their tiles copied and frames renumbered with ZORA's pack_bosses, and every
level's boss room and every shrine's guardian is redrawn from its block's bosses and the common one (zora's
boss_barred layouts). Gambit's rules: Level 9's block keeps Patra and Ganon; the common block's boss is the seed's
Ganon helper (Aquamentus or the Gleeok), so the hard fight streams no helper tiles (gambit.ganon); the common block is
loaded only in the levels: bank 3's pattern load ($805E) sends its 36 tiles to background patterns $30-$53 as a
level loads and the overworld's own (the markers) back as the overworld loads (the boss drawn from the background
table, an 8x16 sprite's odd tile); Gambitomize off, Levels 1-2 get no boss whose item (bow, recorder, wand) is in
them (ZORA's rule; the Major Item Shuffle's walk runs after the redraw); Gambitomize on, no item rule. Blocks A and
B take 64 tiles, C Patra's 8, the common 36: the five other families dealt into A and B as they fit. Off changes no
byte. tests/test_bossgroups.py. Checked in the emulator: every family drawn right in a moved block and in the common
block (levels 1, 2, 3, 9 and the shrines), the plum/Darkernut forms in their new levels, the Gleeok helper in Ganon's
hard fight with no tiles streamed, the markers back on the overworld.

Boss forms built only as picked (owner 2026-12-05, 0.201; always on with New Enemies): gambit.enemies2.FORMS lists
each boss's forms; the seed draws each boss's on its own (variants: "gambitomizer {seed} form {boss}"), and only the
picked forms' code, hooks and checks go in (the Dodongo: the grey one's wand-only stun hook, or the Darkernut one's
fire-stun hook; its shot fixed at build time). tests/test_space.py builds every form with every bank-4 option on and
asserts 24 bytes of "bank4" left at worst (now: grey Dodongo 24, Darkernut 46).

Fixed 0.200: the bats' bank 8 function (0.194's FN_BAT) had $24, the relic pictures' slot 0 draw's own number in the
gate's table; it is $29 now, and gambit.relics' extend asserts a number is free before it takes it. To make room in
bank 4 (full with every option on, 14 bytes left at worst over a sweep of options and seeds), a leveled Dodongo's
turn (FN_DOD $2A) and a monster's death (FN_DEATH $2B) are decided in bank 8 now.

Seed-picked boss forms (owner 2026-12-05; gambit.enemies2.variants, the seed's own draw): the Dodongo that changes at
Lv10 is bone grey (red bombs, the wand's stab only while stunned) or Darkernut (50/50). The Darkernut Dodongo: the
Darkernut's colors; the red Wizzrobe's beam at Link each time it turns; a bomb's blast doesn't stun it, Link's fire
does (DSMK, bank 4 $99EB: slot $10 at $21/$22); stunned, the sword's check (no wand, no wand's shot); it still eats
bombs, two kill it. Either form shoots nothing while 3 Dodongos are up and keeps one bomb or beam out at most (lag:
3 grey Dodongos lagged 4-5 frames over 3,000; now none for either, 28,703 cycles at most, the game's 28,634).
Bank 4 $B46F-$B47F ("bank4f") found free for it.

Darkernut Patra (owner 2026-12-05, New Enemies): both Patras from Lv13 (Boss Levels moves it), the Darkernut's colors
(palette 3: its center's frame 200 and its eyes' draw, OPAL). Every 120 frames (not on the clock) its center fires the
red Wizzrobe's beam (4 hearts) - one for each two of its 8 eyes gone: 2 gone, 1 at Link (the way he's nearer to lined
up); 4 gone, 2 (and the opposite way); 6, 3 (and across); all 8, all four ways. The game's MakeBeam done again in bank
8 (PFIRE, through BSPAWN's FN); the timer in its center's update (PTICK, bank 4 "bank4e" $AFBA-$AFFF, a free run
found for it): armed every play frame, the 8-eye phase - already at the game's limit - lagged more. PATF $011C,
PTIME $011D. Lag: the game's own Patra lags here (over 8 runs of 3,000 frames: $47 96 frames, $48 37); the Darkernut
one 91 and 33.

Plum Manhandla (owner 2026-12-05, New Enemies): from Lv11 (Boss Levels moves it), in the purple Gohma's colors
(palette 3: its draw's palette from MANF). Each head 6 health; a head's fireball is a purple Gohma bat instead
(straight at Link from that head, unkillable, a purple flame where it hits him; 6 out at most); a head dying lets
out 2 plum Keese there - real ones, immune their first 75 frames (a new head's Keese restart the time for all),
their bite 2 hearts and a flame. Its death clears them with it, as the game does. The Keese's kills are taken off
the room's again (MFR), so Link leaving brings it back whole. gambit.enemies2: E2INIT ($3C), bank 4 hooks on a
head's shot ($A217), a head gone ($A279) and its palette ($A2F6), bank 8 BSPAWN / KSPAWN / MFR; MANF $017D, MPREV
$017E, MBITE $017F (MIMM shares the plum Digdogger's D1SAVE). Lag: none measured (the game's own fight lags 2-23
frames over 2,000 with its fireballs, 31,677 cycles at most; the plum one 29,367 at most).

Frost Manhandla (owner 2026-12-13, New Enemies, its fourth form): from Lv10 (Boss Levels moves it), ice colors, each
head 10 health. The sword clinks off it, and a sword or wand swing that touches it freezes Link, as touching it does;
its fireballs hurt as ever and freeze him too. Fire (the candles' flames, the Fire Bracelet's) deals double; the
wand's beam, arrows and bombs as the game's. A head gone leaves the frost family's ice flame where it was (200
frames, then a blast: 1 heart, frozen within $18). The Fire Bracelet owned: the sword hurts it, swings don't freeze.
gambit.enemies2: bank 9's FMFR (FN $5C: its colors, its parts' masks each frame, the swing's freeze, the heads'
flames - a head's dying puff, $5D; the last head's when the body's puff is up - the flames' fuses) and FTOUCH (FN_FGT,
HARM's: its parts, its fireballs $56); the double in gambit.relics' FIRE (FROST_MAN). MPREV its colors done, MBITE
the heads whose flame is out.

Plum Digdogger (owner 2026-12-05, New Enemies): the single Digdogger (the one that splits in one) from Lv10 (Boss
Levels moves it), in the purple Gohma's colors. The recorder shrinks it as ever; then the room goes dark (the
level's own dark-room colors) and 6 plum Keese burst out - real Keese, one hit kills them once they've had 75 frames to spread (no weapon touches them before); a bite is 2 hearts and
leaves a purple flame (90 frames, 2 hearts a touch). The last one dead, the lights come back and the mini appears
with 12 health; until it dies, every 64 frames one purple bat (the purple Gohma's: unkillable, straight at Link,
a flame where it hits him) flies from it. Shutters stay shut until the mini dies; Link leaving brings the big one
back as ever (the Keese's kills don't count in the room's memory). In the dark the statues don't fire (gambit.relics'
JAM, or their fireballs taken away with relics off). gambit.enemies2: E2INIT ($39), the armed play frame (D1FR),
HARM (the bite); D1F $0177 (the phase), $0178-$017C. Lag: none measured (the game's 6 Keese and 4 statue
fireballs lag in that room, hence no fire in the dark; 26,063 cycles at most, the game's own fight 26,299).

Purple and Darkernut Gohmas (owner 2026-12-05, New Enemies): from Lv10 (Boss Levels moves it). The blue Gohma is
purple, 10 health, 25 XP: each fireball it shoots also sends three purple Keese (two at once, the third 16 frames
later; six out at most) from random spots on the room's edge, each flying straight (1.5 px a frame) at where Link
was when it appeared. No weapon touches them; one that reaches Link becomes a purple candle flame there for 90
frames, 2 hearts a touch. The red Gohma wears the Darkernut's colors, 8 health, 20 XP: it fires the red Wizzrobe's
beam (4 hearts) instead of fireballs and walks north or south at 0.875 px a frame (the game's 0.5). gambit.enemies2:
E2INIT ($33, $34: GOHF $0176), bank 4 hooks on its shot ($A3BA), its walk's step ($A331) and its palette ($A419),
the unused type $19 as the bat (its update, the Keese's frames, damage 2, attributes | $28), bank 8 FN $24 (the
bats made, each one's start). Lag: none measured (six bats and their flames: 27,699 cycles at most, the game's own
Gohma fight 23,269); three a shot with nine out also had none, but reached 28,713 of the frame's ~29,780.

`--hard on|off|random` (Hard Mode, owner 2026-12-04, Gambitomize only; `gambit.hard`): the Choose wisely old men
say "PICK ONE AND / GIVE ME A HEART!"; taking either item costs a heart container for good, and with 3 or fewer it
can't be taken (the cave's heart test, in bank 8). The hearts given (LOST: bits 4-7 of $0673, saved) still count
wherever the build reads Link's containers for a level: the level enemies see, leveling's XP and its sixteen, the old
men's and shops' lines, the shrines' prizes, the book's level, the deck's heart containers, the wood shop's nine.
Shops: the white sword and the blue ring only with 4 triforce pieces; the red ring, the magical sword and the silver
arrows (and the broken gear's return) only with all 8.

`--leveling on` (the basics of Legend of Link's experience hearts; its heart containers stand in for the take-any
caves': the overworld's four take-any caves become a medium secret, two small secrets and a money making game, in an
order the seed shuffles. Leveling off: the take-any caves stay, and the item deck gets 9 heart container cards,
dealt to any spot while Link has fewer than 16): a kill gives XP, the enemy's value (5 an
octorok, 9 a blue lynel, 15 a blue wizzrobe...) less Link's heart containers; a boss's value counts whole (15
Aquamentus, 20 Manhandla, 30 Patra...). Every 50 XP is a heart container and a heart, up to 16 (then no more XP).
The XP is saved with the file and shown under the rupees ("XP 37"), added to the end of the game's own tile
buffer (0.067: it used to write at its start, over what the game had queued). No lag (0.069): nothing runs on an ordinary frame. The digits are written when a kill changes the XP and once
when a room or screen loads; the XP icon is in the status bar's template. In vanilla's laggiest rooms (Level 3's
raft room, 8 Darknuts; Level 8's blue Darknut rooms) a build with every option on lags on exactly the same frames
as vanilla, its enemies in the same places. The heart containers in the levels and caves are kept.

Items in T rooms and chutes (owner 2026-12-04, `gambit.dungeons.spot_for`, every shuffled level and the shrines): an item stands only on land Link reaches from a side he comes in by (a T room's south land from the south, its east / west / north land from those; a chute's inside from its ends, each outside from that side). With none of the level's four item positions there, the item moves to the nearest empty room that can hold it (a shrine's kept item is dropped).

Enemy Level-Up (`--elmode normal|progression|random`, owner 2026-12-04): Normal, the level monsters see is Link's heart containers, + 1 for the magical sword and + 1 for the red ring; Progression, 3 plus one for each sword (the wood one too), ring and triforce piece he holds (hearts don't count), for every monster that levels (bosses and Ganon's guards too).

Enemy / Boss Health and Levels (`--ehp`, `--bhp`: normal|2|4|random; `--elv`, `--blv`: normal|1|2|random; `gambit/scaling.py`, owner 2026-12-04): each enemy or boss kind rolls its own offset in the range: its health (the health table and its leveled form's, 0-15; never the Dodongos or Ganon) and, with New Enemies, the level it changes at (Lv3-16; never Ganon). Normal changes no byte; nothing runs in play.

Every option: fast text (a person's words 2 frames a letter, ZORA's speed-up text).

Player options (`gambit/player.py`; they don't change the seed's game; CLI `--noflash --ctrl1 --selectswap`, the page's
Player tab, remembered in the browser): reduce flashing (the bomb's grey flash, the Triforce of Power's, a level's
end and the ending's), Up + A on controller 1 (the item screen's Continue / Save / Retry), Select swaps the B item
(instead of pausing), Link's colors ("tunic=AA,BB,CC": his tunic with no ring, the blue ring, the red ring).
Custom graphics (owner 2026-12-04, as Legend of Link): a ROM whose only changes are in the sprite pattern blocks,
the background and title pattern blocks and Link's colors (`gambit/rom.py` SPRITE_BLOCKS, BG_BLOCKS,
LINK_COLOR_BYTES) and, as ZORA (owner 2026-12-05), the misc tiles, the dungeon door faces and Zelda's thank-you
(LOOK_BYTES; the build writes none), and Link's tunic in the palettes too (a Startropics hack recolors him there; ZORA
is handed the ROM with the palettes' Link colors the clean game's, `rom.for_zora`) is taken, PRG0 or PRG1, whatever its header says (the page puts the game's own
header on, or adds one); the tiles blank in the clean ROM are blanked again (the build's own
pictures go there; markers are drawn from the ROM's own tiles), and the page checks the same.

The page (`web/`, published from the `alpha` branch to https://ultralavos.github.io/Zelda1Gambitomizer/): builds in
the browser (Pyodide) from the player's PRG0 or PRG1 ROM.

`docs/overworld.md` lists every screen (`python3 -m gambit.report ROM.nes`).

Tests: `GAMBIT_PRG0=... GAMBIT_PRG1=... python3 tests/test_overworld.py` and `tests/test_dungeons.py`
