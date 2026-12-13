"""The Gambitomizer instruction booklet (owner 2026-12-04: in the style of the old NES manuals; kept up to date as
features come in): builds web/manual/index.html (the seed page links to it; its pictures are in web/manual/img, the
relics' and items' from web/tracker/img). python3 manual/gen.py; node manual/pdf.js web/manual/index.html out.pdf
prints it (5.5 x 8.5 in pages, as the Legend of Link booklet).

Update it with every change set that a player would notice: the version on the cover is the build's
(gambit.VERSION), and tests/test_web.py checks the booklet was made for it. The relic catalog comes from
gambit.relics itself."""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "web", "manual")
sys.path.insert(0, ROOT)
from gambit import VERSION                              # noqa: E402
from gambit import relics as RL                         # noqa: E402

pages = []
P = pages.append
E = html.escape


def shot(src, cap, cls=""):
    return f'<figure class="shot {cls}"><img src="{src}" alt=""><figcaption>{cap}</figcaption></figure>'


def ic(name, alt=""):
    return f'<img class="ico" src="../tracker/img/{name}.png" alt="{E(alt)}">'


# ---------------- cover
cover_icons = "".join(f'<img src="../tracker/img/rel_{i:02d}.png" alt="">' for i in range(len(RL.CATALOG))) + "".join(
    ic(n) for n in ("sword3", "boom2", "candle2", "bow", "arrow2", "ring2", "wand", "book1", "recorder", "raft",
                    "ladder", "bracelet", "magickey", "potion2", "triforce", "xp1", "heart",
                    "bait", "map", "compass"))
P(f'''<section class="page cover">
<div class="cframe">
 <div class="ctop">INSTRUCTION BOOKLET</div>
 <div class="ctitle"><span class="the">ZELDA 1</span>GAMBIT&shy;OMIZER</div>
 <div class="csub">The Legend of Zelda, dealt fresh every seed.</div>
 <ul class="cfeat">
  <li>An item deck, the old men's gambits, and shops that grow with you</li>
  <li>New overworlds, reshaped dungeons and four shrines</li>
  <li>Experience, relics, and enemies that get tougher as Link does</li>
 </ul>
 <div class="ctag">Choose wisely.</div>
 <div class="cicons">{cover_icons}</div>
 <div class="cver">BETA {E(VERSION)}</div>
</div>
</section>''')

# ---------------- contents
toc = [("Before You Begin", "BEFORE YOU BEGIN"), ("Building Your Game", "BUILDING YOUR GAME"),
       ("The Options", "THE OPTIONS"), ("Gambitomized!", "GAMBITOMIZED!"), ("Difficulty", "DIFFICULTY"),
       ("The Overworld", "THE OVERWORLD"), ("Markers", "MARKERS"), ("Dungeons", "DUNGEONS"),
       ("Shrines", "SHRINES"), ("Leveling", "LEVELING"), ("Relics", "RELICS</h1>"),
       ("Relics at a Glance", "RELICS AT A GLANCE"), ("Relic Catalog", "RELIC CATALOG"), ("Enemies That Grow", "ENEMIES THAT GROW"),
       ("The Tracker", "THE TRACKER"), ("Hints and Tips", "HINTS AND TIPS")]
P('''<section class="page"><h1 class="band">CONTENTS</h1>
<div class="toc">@@TOC@@</div>
<div class="note">The Zelda 1 Gambitomizer is a fan-made randomizer. It needs your own copy of the original game, and
its page builds your game in your browser. This booklet grows with it: when something new comes in, it gets a page
here.</div>
</section>''')

# ---------------- before you begin
P('''<section class="page"><h1 class="band">BEFORE YOU BEGIN</h1>
<p class="lead">The land of Hyrule is the one you remember. What waits in it is not.</p>
<p>The <b>Gambitomizer</b> rebuilds The Legend of Zelda from a <b>seed</b>. The seed decides where every cave and
level is, what the old men offer, what the shops sell and at what price, and which item waits in each dungeon.
Two players with the same seed and flags play exactly the same game.</p>
<p>Some changes are always there. Old men in the dungeons offer Link a <b>gambit</b>: two items, and he takes one. Shops sell
from lists that grow with Link. Text prints three times faster. Others are options you pick on the page: new
overworlds, reshaped dungeons, four <b>shrines</b>, <b>experience</b>, <b>relics</b> and <b>new enemies</b>.</p>
<table class="ctl">
<tr><th>Control Pad</th><td>Move Link</td></tr>
<tr><th>A Button</th><td>Swing the sword</td></tr>
<tr><th>B Button</th><td>Use the item chosen on the item screen</td></tr>
<tr><th>START</th><td>Open the item screen (pause)</td></tr>
<tr><th>SELECT</th><td>Pause (or, with the Player option, swap the B item)</td></tr>
<tr><th>Up + A</th><td>On the item screen, controller 2: Continue / Save / Retry (controller 1 with the Player option)</td></tr>
</table>
<div class="hint"><b>HINT</b> Link's <b>level</b> is how many heart containers he has. Old men, shops,
shrines and enemies all look at it, so this booklet talks about it a lot. New enemies also take Link's rings and
swords into account (page @@EN@@).</div>
</section>''')

# ---------------- building
P('''<section class="page"><h1 class="band">BUILDING YOUR GAME</h1>
<p>Open the Gambitomizer page and choose your own <b>Legend of Zelda (USA)</b> ROM, PRG0 or PRG1. It never leaves
your computer: the whole build runs in your browser.</p>
<h2>Seed and Flags</h2>
<dl>
<dt>Seed</dt><dd>Any word or number. Leave it blank and one is picked for you, or roll one with the <b>die</b>.
<b>Copy</b> puts it on the clipboard.</dd>
<dt>Flags</dt><dd>All your options in one short code, such as <b>HCCG00000</b>. <b>Copy</b> puts it on the
clipboard to share; paste someone else's to load all their options at once (older codes starting with <b>G</b> still
work). A link to the page can carry flags too.</dd>
<dt>Gambitomize</dt><dd>The heart of the randomizer, on by default. See <b>Gambitomized!</b> (page @@GZ@@).</dd>
</dl>
<h2>Build</h2>
<p>Press <b>Build</b>. The first build of a visit takes a moment while the page loads. Then download the finished
<b>game</b>, or an <b>IPS patch</b> to apply to your ROM yourself. The log under the buttons lists your version, seed
and options.</p>
<p>Every option has a small <b>?</b> beside its name: point at it, or tap it, for a reminder of what it does.</p>
<div class="hint"><b>RANDOM</b> Most options can be set to <b>Random</b>. The seed then decides that option too,
so you won't know until you play.</div>
</section>''')

# ---------------- options
P('''<section class="page"><h1 class="band">THE OPTIONS</h1>
<p>The page's options sit on five tabs. Player options never change the seed's game.</p>
<h2>Overworld</h2>
<dl>
<dt>Overworld</dt><dd>Gambit (its own map), 1st Quest, 2nd Quest, or Chaos (a new map each seed). Page @@OW@@.</dd>
<dt>Overworld Shuffle</dt><dd><b>All Caves</b>: the levels and caves dealt over the entrances. <b>Vanilla</b>: where
the map has them (Chaos: each level where one of the three maps has it). <b>Dungeons Only</b>: all 9 levels trade
places among the level screens, the caves stay (Chaos: any of the three maps' level screens). <b>Open 1-8</b>: all
dealt, but Levels 1-8 are behind a door, the waterfall, an Armos or a grave to push.</dd>
<dt>Level 9 Entrance</dt><dd>The triforce pieces Level 9's old man lets you in with: 1 to 8, <b>Open</b> (he's not
there), a <b>Range</b> (a number from its Min to its Max) or <b>Random</b> (0 to 8). He tells you the seed's number.</dd>
<dt>Blue/Red Candle Changes</dt><dd>The blue candle burns only brown and white bushes; the red one burns them all,
and its flames deal 2 damage.</dd>
<dt>Markers</dt><dd>Draws on each secret the item it needs. Page @@MK@@.</dd>
<dt>Start Screen</dt><dd>Normal, Easy (one of 51 screens), Full (one of 90), the wood sword cave's screen or Level
9's screen.</dd>
<dt>Shuffle Wood Sword Cave</dt><dd>The wood sword cave moves to any cave open from the start.</dd>
</dl>
</section>''')
P('''<section class="page"><h1 class="band">THE OPTIONS (CONT.)</h1>
<h2>Dungeons</h2>
<dl>
<dt>Dungeon Quest</dt><dd>The levels' designs: 1st Quest, 2nd Quest or Random Shapes.</dd>
<dt>Dungeon Room Shuffle</dt><dd>Vanilla, Own Dungeon (rooms move within their level) or All Dungeons (between levels too).</dd>
<dt>Shuffle Ganon and Zelda</dt><dd>Level 9 only. <b>No</b>: where they always are. <b>Linked</b> and
<b>Unlinked</b>: Ganon and Zelda move to other rooms of the level. Linked: every door into Zelda's room is a
shutter that opens only once Link has taken the Triforce of Power from Ganon. Unlinked: Zelda can be reached without
beating Ganon.</dd>
<dt>Shuffle Dungeon Items</dt><dd>Moves the items around inside each level.</dd>
<dt>Major Item Shuffle</dt><dd>Gambitomize off only. Deals the major items (and with Full, the hearts) over their
spots. Always beatable.</dd>
</dl>
<h2>Enemies</h2>
<dl>
<dt>Enemy Mix</dt><dd>Deals the enemies into new groups, the overworld and Level 9 included. Levels 1-8 also get
new enemy sets (Level 9 keeps its own): every set is in two levels at least, and the shrines draw from them too.</dd>
<dt>Boss Mix</dt><dd>Deals the bosses into new groups, and each of Levels 1-8 draws which group it uses, so any boss
can turn up in any level (each group turns up in at least 3 of the levels and shrines). Level 9 and the shrines keep their own groups, and Ganon's helper (Aquamentus or the Gleeok) can appear in every level, shrines included. Levels 1-4 also get up to 2 extra bosses in ordinary rooms, Levels 5-9 up to 3, and in Levels 1-8 a boss often shuts the door on its side until it dies.</dd>
</dl>
</section>''')
P(f'''<section class="page"><h1 class="band">THE OPTIONS (CONT.)</h1>
<dl>
<dt>New Enemies</dt><dd>Enemies change as Link grows stronger. Page @@EN@@.</dd>
<dt>Enemy Health / Boss Health</dt><dd>Normal, +/- 2 or +/- 4: each kind of enemy (or boss) rolls its own health,
anywhere from 2 or 4 less to 2 or 4 more than usual (0 to 15). Never the Dodongos or Ganon.</dd>
<dt>Enemy Levels / Boss Levels</dt><dd>Normal, +/- 1 or +/- 2: with New Enemies, each kind rolls the level it
changes at, up or down by that much (Lv3 to Lv16). Never Ganon.</dd>
<dt>Enemy Level-Up</dt><dd><b>Normal</b>: Link's heart containers and gear. <b>Progression</b>: 3, plus 1 for
each sword, ring and triforce piece he holds.</dd>
</dl>
<h2>Game Mechanics</h2>
<dl>
<dt>Leveling</dt><dd>Enemies give experience; every 50 XP is a heart container. Page @@LV@@.</dd>
<dt>Shrines</dt><dd>Four small dungeons, A-D, each with a guardian and a prize. Page @@SH@@.</dd>
<dt>Difficulty</dt><dd>Gambitomize only. <b>Casual</b>, <b>Normal</b> (the default, and the rules this booklet
describes) or <b>Hardcore</b>. Page @@DF@@.</dd>
<dt>Relics</dt><dd>Two shops sell relics, charms that change how Link fights; he can hold three. Page @@RL@@.</dd>
<dt>Item Shop Decks</dt><dd>Gambitomize only. Fewer shops, each kind with its own deck of wares set by the seed.
Page @@SP@@.</dd>
</dl>
</section>''')
P(f'''<section class="page"><h1 class="band">THE OPTIONS (CONT.)</h1>
<h2>Player</h2>
<p>These only change how the game plays for you, and the page remembers them in your browser:</p>
<dl>
<dt>Reduce flashing</dt><dd>No grey flash from bombs, and no flash from the Triforce of Power, a level's end or the ending.</dd>
<dt>Up + A on controller 1</dt><dd>Continue / Save / Retry from the item screen without a second controller.</dd>
<dt>Select swaps the B item</dt><dd>SELECT moves the B item to the next one instead of pausing.</dd>
<dt>Link's colors</dt><dd>His tunic for each ring, or your ROM's. A ROM with custom graphics or colors works too.</dd>
</dl>
<h2>Race ROM</h2>
<p>Next to Gambitomize: <b>Race ROM</b> On scrambles the levels' and the overworld's data in the file with the seed's
key, so map viewers and hex editors can't read where anything is. The game unscrambles it as it plays. It's part of
the flags: the same seed number is a different game with it on.</p>
<h2>Spoiler Log</h2>
<p>Below the tabs: <b>Spoiler Log</b> on also gives you a text file with the seed's start screen, every entrance and
what's there, the secret amounts, the item deck (and the shop decks, with Item Shop Decks on) and the relics. <b>With maps</b>
also draws each level's rooms and the ways between them (not what kind of door), the way in, the staircases by letter (the two ends of a
staircase share a letter; an item cellar's letter is also put where the cellar lies on the grid). It's part of the flags and the file
code, so a spoiler seed is its own game, and with maps is a different one again.</p>
<div class="hint"><b>TIP</b> Friends racing the same seed should share the <b>flags</b> and the <b>seed</b>.
Player options can differ: they don't change the game.</div>
<h2>Custom Graphics</h2>
<p>A ROM whose only changes are its sprites, its background and title screen tiles and Link's colors works too, PRG0
or PRG1: the game uses your pictures, and the markers are drawn over your own bushes and rocks.</p>
</section>''')

# ---------------- gambitomized
P(f'''<section class="page"><h1 class="band">GAMBITOMIZED!</h1>
<p class="lead">With Gambitomize on, nothing is where the old maps say, and every item is a decision.</p>
<h2>The Item Deck</h2>
<p>Before you start, the seed shuffles a <b>deck</b> of up to 20 cards. A handful are real treasures (a better
boomerang, the raft, the bait, a recorder, a ring...); the rest are blue potions, bomb packs, keys and 5 rupees.</p>
<p>The deck is dealt over 20 <b>spots</b>: each level's item staircase and heart container room (levels 1-8), the
two boomerang rooms of Levels 1 and 2, the <b>coast</b> and the item under the <b>Armos</b>. A spot takes the next
card the first time Link reaches it, and keeps it until he takes it. A room whose item drops when its monsters
are all dead (a heart container room, say) takes its card when Link clears it, not when he walks in.</p>
<ul>
<li>An upgrade card gives the next one Link lacks: wood to white to magical sword, blue to red candle or ring,
arrows to silver arrows, boomerang to magical boomerang.</li>
<li>A floor spot never gets a bomb pack, key or rupees; the coast never gets the ladder.</li>
<li>Get an item anywhere else and its card leaves the deck.</li>
<li>When the deck runs out, the spots hold only small things.</li>
</ul>
<div class="hint"><b>HINT</b> The deck follows Link, not the map: the first spot you reach (or clear) gets the top card.</div>
</section>''')
P(f'''<section class="page"><h1 class="band">GAMBITOMIZED! (CONT.)</h1>
<h2>The Old Man's Gambit</h2>
<div class="two">{shot("img/oldman.png", "Level 3's gambit: bombs or a relic, for a heart.")}<div class="col">
<p>In each of Levels 1-9, the old man nearest the entrance offers a <b>gambit</b>: <b>two</b> items. Take one and the
other vanishes. About half of them (the seed decides which) say <b>PICK ONE AND GIVE ME A HEART!</b>: the one you take
costs Link a <b>heart container</b> for good, and with 3 or fewer he can't pay and can't take either. The others say
<b>CHOOSE WISELY</b>, and their gambit is free.</p>
<p>A heart given still counts wherever Link's strength is measured: the enemies, the old men's and shops' wares,
leveling, the shrines.</p>
<p>What he offers depends on Link's level. Items Link already has are skipped, and a better version of something he
lacks becomes the first version. Come back stronger and he may offer something else. With nothing left to give, he
offers a red potion.</p></div></div>
<h2>Level 9</h2>
<p>Level 9 has its own old man too (not the one at the gate). Of its two item staircases, one holds a red potion. The
other holds the first thing Link is still missing from the seed's list: arrows, a sword, a ring, the magic key or the
magic shield.</p>
</section>''')
P(f'''<section class="page"><h1 class="band">GAMBITOMIZED! (CONT.)</h1>
<h2>Shops</h2>
<p>Every shop sells <b>three</b> items picked for Link's level, at prices set by the seed. <b>Buy one and the others
are gone</b>, and that shop closes for good. There are four kinds, and each keeper tells you which:</p>
<table class="grid">
<tr><th>Shop</th><th>The keeper says</th></tr>
<tr><td>A</td><td>YOU CAN ONLY BUY ONE.</td></tr>
<tr><td>B</td><td>BUY ONE AND THE OTHERS ARE GONE.</td></tr>
<tr><td>C</td><td>IF YOU DON'T BUY NOW, MY WARES MAY CHANGE ONCE YOU LEVEL UP.</td></tr>
<tr><td>D</td><td>I HAVE BETTER WARES THAN THE OTHERS. (He sells as if Link were one level higher.)</td></tr>
</table>
<div class="two">{shot("img/shop_a.png", "Shop A: a raft, a potion, a sword.")}{shot("img/shop_c.png", "Shop C: wares for a growing hero.")}</div>
<p>Until Link buys, the wares are worked out again each visit, so a shop you skipped may offer something better
later. The <b>magical sword</b> and the <b>silver arrows</b> wait for all 8 triforce pieces: no shop sells them
before.</p>
<div class="hint"><b>ITEM SHOP DECKS</b> With this option on there are fewer shops: 3 of A, 2 of B, 2 of C and 1
of D (the rest become a door repair and secret caves). Each kind deals from its own deck, set by the seed: a visit
offers the first three items in it that Link doesn't have yet, whatever his level, and no shop holds anything back
for the triforce. Once a deck runs dry, the shop fills up with useful stock instead: potions, keys, bombs and the
like (Shop D first offers the basic gear Link still lacks, and the letter). A shop's <b>bomb upgrade</b> keeps coming back until Link is two upgrades short of 32 bombs (the last two come from
the item deck and an old man). Buy one and that shop closes, as always. Shop C's keeper says IF YOU GET ONE OF THESE ELSEWHERE, I'LL REPLACE IT!</div>
</section>''')
P('''<section class="page"><h1 class="band">DIFFICULTY</h1>
<p>This booklet describes <b>Normal</b>, the default. The other two change only what's below.</p>
<h2>Normal</h2>
<ul>
<li>Each old man's gambit is a coin flip of the seed's: <b>PICK ONE AND GIVE ME A HEART!</b> costs a heart container
for the item Link picks (he needs 4 or more), <b>CHOOSE WISELY</b> is free.</li>
<li>Shops sell the magical sword and the silver arrows only once Link has all 8 triforce pieces.</li>
<li>The item deck holds one <b>heart container</b> card.</li>
<li>From level 8, a shop with nothing left to sell offers a <b>heart container</b> instead (about 100 rupees).</li>
</ul>
<h2>Casual</h2>
<ul>
<li>The old men say <b>CHOOSE WISELY</b>, and their gambits are free.</li>
<li>Shops sell anything, any time.</li>
</ul>
<h2>Hardcore</h2>
<ul>
<li>Link starts with <b>1 heart container</b>.</li>
<li>Every old man takes a heart container for his gambit, as long as Link has 2 or more.</li>
<li>Shops also hold back the white sword and blue ring until 4 triforce pieces, and the red ring until all 8.</li>
<li>After a death Link starts again with 3 full hearts, or with all of them if he has fewer than 3 containers.</li>
</ul>
<div class="hint"><b>HINT</b> On Hardcore, the first heart containers matter twice: Link needs 2 before an old man will
deal, and every one he gives keeps counting toward his level.</div>
</section>''')
P(f'''<section class="page"><h1 class="band">GAMBITOMIZED! (CONT.)</h1>
<h2>The Bomb Upgrade <img class="ico" src="img/sp_bombup.png" alt=""></h2>
<div class="two">{shot("img/shop_bombup.png", "A bomb upgrade for sale.")}<div class="col">
<p>A bomb with a plus: it lets Link carry <b>more bombs</b> and fills his bag. How many more is set by the seed,
<b>2 to 6</b>, and every bomb upgrade in the game gives that many. Link can never carry more than <b>32</b>.</p>
<p>The deck always holds one. Old men and shops offer it at the odds of any other item, and every shop and bomb
seller asks the seed's price (60-90 rupees).</p></div></div>
<ul>
<li>Take one from an old man and the old men offer no more; buy one in a shop and the shops sell no more.</li>
<li>The dungeons' bomb sellers give the seed's amount, at the seed's price.</li>
<li>A shrine with nothing left for Link gives a bomb upgrade before it gives a red potion.</li>
<li>With 32 bombs, no one offers one, and the sellers have nothing to sell.</li>
</ul>
</section>''')
P(f'''<section class="page"><h1 class="band">GAMBITOMIZED! (CONT.)</h1>
<h2>The Triforce Caves</h2>
<div class="two">{shot("img/tricave.png", "SHOW ME 7 TRIFORCES AND YOU CAN HAVE THIS.")}<div class="col">
<p>The old white sword cave asks for <b>3 to 5</b> triforce pieces; the magical sword cave for <b>6 to 8</b>. Bring
that many and take his prize: the first thing on the seed's list Link doesn't have yet. Two hint old men tell where
each cave is: WITH N TRIFORCE PIECES, A PRIZE AWAITS...</p></div></div>
<h2>The Wood Sword Cave</h2>
<p>Once its sword is taken, or once Link reaches level 8, the old man there opens a little shop that never closes:
a <b>key</b> (about 40 rupees), a <b>bomb pack</b> (about 10) and a <b>blue potion</b> (about 25), one purchase a visit.</p>
<h2>Secret Rupees</h2>
<p>The seed sets how much each size of secret holds: small 1-20, medium 20-45, large 51-150 rupees. Every overworld
has at least <b>4 large</b> secrets: where it had fewer, door repairs became large secrets.</p>
<div class="hint"><b>GAMBITOMIZE OFF</b> The shops, sword caves, hint folk and old men are the game's own, and there
is no deck. Then <b>Major Item Shuffle</b> can deal the big items instead.</div>
</section>''')

# ---------------- overworld
P(f'''<section class="page"><h1 class="band">THE OVERWORLD</h1>
<p>Whichever map you play, its levels, caves and shops are dealt over its entrances by the seed. Only the wood sword
cave stays home (unless <b>Shuffle Wood Sword Cave</b> moves it), and <b>Overworld Shuffle</b> can keep the levels
or caves where they are.</p>
<dl>
<dt>Gambit</dt><dd>The Gambitomizer's own map: 75 entrances, many of them secrets made for it, built on the second
quest's land. All eleven recorder secrets work.</dd>
<dt>1st Quest / 2nd Quest</dt><dd>The original maps and their secrets.</dd>
<dt>Chaos</dt><dd>75 entrances drawn from every map, different each seed. Some screens come in two versions: one of
them may be a lake only the recorder can drain.</dd>
</dl>
<h2>Candles</h2>
<p>With <b>Blue/Red Candle Changes</b>, the <b>blue</b> candle burns only <b>brown</b> and white bushes. The
<b>red</b> candle burns them all, and its flames deal <b>2 damage</b> (the blue's deal 1).</p>
<h2>Take Any Caves</h2>
<p>With <b>Leveling</b>, the four "take any one you want" caves become secret rupees and a gambling game: Link's
hearts come from experience instead.</p>
<div class="hint"><b>HINT</b> Without the right item, a secret looks like any other rock, bush or grave. Turn on
<b>Markers</b> for help.</div>
</section>''')
P(f'''<section class="page"><h1 class="band">MARKERS</h1>
<div class="two">{shot("img/markers.png", "The grave that pushes, marked.")}{shot("img/grave_pushed.png", "Pushed: the stairs.")}</div>
<p>Markers draw on each secret the picture of what opens it: a <b>bomb</b> on a wall to blow up, a <b>candle</b> on a
bush to burn (red for a bush only the red candle can burn), a <b>bracelet</b> on a rock to push, a <b>recorder</b>
where its song reveals the way.</p>
<dl>
<dt>None</dt><dd>No markers.</dd>
<dt>When you have the item</dt><dd>A marker appears once Link owns what that secret needs.</dd>
<dt>On</dt><dd>Every marker, from the start.</dd>
</dl>
<p>The <b>grave that pushes</b> needs no item, so its bracelet marker is there from the start with either setting.</p>
<div class="hint"><b>NOTE</b> A marked bush or rock is still solid until you use the item on it.</div>
</section>''')

# ---------------- dungeons
P('''<section class="page"><h1 class="band">DUNGEONS</h1>
<dl>
<dt>Dungeon Quest</dt><dd>The levels' designs: the 1st Quest's, the 2nd Quest's, or <b>Random Shapes</b>, new
outlines grown each seed with their rooms dealt into them. In Random Shapes no level has more solid walls between
its rooms than its 1st Quest version. A level may come in up to three separate pieces (three rooms each at least),
joined by stairways as in the 2nd Quest. Every stair room (a stairway's end, an item cellar's way down) is dealt a
kind: open stairs (diamond, spiral, east-side corridor) that keep the room's item, or the 2nd Quest's push-block
stairs (push the leftmost block of the middle row once the room is cleared) in a room with no item or one that gives
up a minor drop (bombs, a key, rupees). Shrines are always one piece.</dd>
<dt>Dungeon Room Shuffle</dt><dd><b>Own Dungeon</b> deals each level's rooms over its own map, with their enemies and
items; doors and bomb walls are dealt again. <b>All Dungeons</b> also trades rooms between levels. Every room can
always be reached.</dd>
<dt>Shuffle Dungeon Items</dt><dd>The map, compass, triforce and the level's small items move to new rooms.</dd>
<dt>Major Item Shuffle</dt><dd>With Gambitomize off: <b>Items Only</b> deals the 15 major items (the white sword among them) over their spots;
<b>Intra Dungeon</b> also swaps some heart containers with item staircases; <b>Full</b> adds all eight heart
containers to the deal. Every item is checked to be reachable.</dd>
</dl>
<h2>Roars</h2>
<p>In Level 9 and the shrines, the rooms next to the boss <b>roar</b> while it lives. The status bar's -LIFE- reads
<b>-ROAR-</b> while you hear it, for anyone playing with the sound down.</p>
<div class="hint"><b>HINT</b> Gohma wants arrows, Digdogger the recorder, and Ganon the silver arrows. Plan ahead.</div>
</section>''')

# ---------------- shrines
P('''<section class="page"><h1 class="band">SHRINES</h1>
<p>Four <b>shrines</b>, A to D, hide behind entrances on the overworld. Each is a small dungeon of 12 to 16 rooms
built from another quest's rooms and monsters. The status bar reads <b>SHRINE-A</b> to <b>SHRINE-D</b>.</p>
<ul>
<li>Every shrine has a <b>guardian</b>: any boss, from Aquamentus to Patra. Some need an item (bombs, the
recorder, arrows). With <b>New Enemies</b>, a shrine's bosses see Link as 5 levels higher than he is.</li>
<li>Beyond the guardian's shutter waits the shrine's <b>prize</b>, picked for Link's level when he takes it. Taking
it fills his hearts and sends him back outside, as a triforce would. With nothing left for him: a bomb upgrade,
then a red potion.</li>
<li>Doors are shutters or locked: bring keys, or buy them.</li>
<li>The rooms beside the guardian roar while it lives.</li>
</ul>
<h2>The Smuggler</h2>
<p>In some seeds, claiming all four prizes uncovers a hidden cave somewhere on the overworld, its marker shown once
it opens. A smuggler there offers <b>silver arrows</b>, the <b>red ring</b> or the <b>magic key</b> (take one), and
he may sell triforce pieces too. A hint old man in a fifth cave says where he hides, or that he's on vacation.</p>
<div class="hint"><b>HINT</b> A turncoat Dodongo named Dongo is said to be involved.</div>
</section>''')

# ---------------- leveling
P('''<section class="page"><h1 class="band">LEVELING</h1>
<p>With <b>Leveling</b> on, every enemy Link defeats is worth <b>experience</b> (XP), shown under the rupees on the
status bar. Over -LIFE-, <b>LV</b> is Link's level as the enemies count it (page @@EN@@) and <b>A</b> his attack: how much
his sword (the A button) hits for.</p>
<ul>
<li>An enemy gives its value <b>minus Link's heart containers</b>, so weak enemies stop paying as he grows.</li>
<li><b>Bosses</b> always give their full value: Aquamentus 15, Manhandla 20, Patra 30...</li>
<li>Every <b>50 XP</b> is a new <b>heart container</b>, up to 16. Then XP stops.</li>
<li>With Gambitomize off, the dungeons' heart containers become <b>blue potions</b>.</li>
</ul>
<table class="grid"><tr><th>Enemy</th><th>XP</th><th>Enemy</th><th>XP</th></tr>
<tr><td>Octorok</td><td>5</td><td>Blue Lynel</td><td>9</td></tr>
<tr><td>Blue Wizzrobe</td><td>15</td><td>Aquamentus</td><td>15</td></tr></table>
<h2>Link's Level</h2>
<p>Link's level is his number of heart containers. Old men and shops offer by it, shrines prize by it, and with
<b>New Enemies</b> the monsters grow by it. New enemies also take Link's rings and swords into account (see Enemies
That Grow, page @@EN@@). Without Leveling, the deck carries 9 heart container cards instead.</p>
<div class="hint"><b>HINT</b> Fight early: the same Octorok is worth less once you're stronger.</div>
</section>''')

# ---------------- relics
_bk = ["the " + RL.NAMES[n] for n in RL.BOOK_RELICS]   # (the Book Enchanter's list, from gambit.relics: boss stones too)
BOOK_LIST = ", ".join(_bk[:-1]) + " and " + _bk[-1]
BOOK_COUNT = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen"
              " seventeen eighteen nineteen twenty".split() + [str(n) for n in range(21, 40)])[len(_bk) - 1]
# ---------------- relics
P(f'''<section class="page"><h1 class="band">RELICS</h1>
<div class="two">{shot("img/relicshop.png", "A relic shop: one relic of each tier.")}{shot("img/itemscreen.png", "Owned relics, left of the B box.")}</div>
<p><b>Relics</b> are charms that change how Link fights: 18 in each seed, six of each tier. Three caves on the
overworld are <b>relic shops</b>. Each shows one relic of each tier: <b>buy one, and the others there are gone</b>.
No two shops show the same relic, and a relic only appears once Link can use it (a sword relic needs a sword).</p>
<p>Link can hold <b>three</b> (the book's doesn't count). Once he has three, a relic shop sells ordinary wares, as a
better shop would.</p>
<h2>The Book Enchanter</h2>
<p>A fourth cave holds the <b>Book Enchanter</b>, an old man who says "BRING ME A BOOK AT LEVEL N." Reach that level with the book and he
says "CHOOSE THE ENCHANTMENT FOR ME TO INSCRIBE IN YOUR BOOK." He can only inscribe {BOOK_COUNT}: {BOOK_LIST},
and only those your seed has. He keeps them in his own order, set when the seed is made, and offers the first <b>two</b> Link doesn't
already own and could have, at <b>half price</b>. The book turns blue and carries that relic's power, a fourth
beside the three Link can hold. The one he doesn't buy can still turn up elsewhere.</p>
</section>''')
P(f'''<section class="page"><h1 class="band">RELICS (CONT.)</h1>
<h2>Relics Beyond the Shops</h2>
<p>With Gambitomize on, relics turn up in the dungeons too. Each place gives the <b>first</b> relic of its tier that
Link could use and hasn't been shown yet:</p>
<table class="grid">
<tr><th>Where</th><th>Tier</th><th>How</th></tr>
<tr><td>The item deck</td><td>1</td><td>One card. Its spot keeps the relic until Link takes it.</td></tr>
<tr><td>The old men's gambits</td><td>2</td><td>A relic is one of the things they may offer: rare at low levels, more
likely as Link grows, and always first from level 13. Take the other item and that relic is gone (another may
come later). Take a relic from an old man and the old men offer no more.</td></tr>
<tr><td>Shrine prizes</td><td>3</td><td>By the same odds, always first in the top table. Once a shrine shows one,
that relic stays its prize until Link takes it.</td></tr>
<tr><td>Level 9's item staircase</td><td>3</td><td>First, before the rest of its list.</td></tr>
</table>
<div class="hint"><b>HINT</b> No one offers a relic while Link holds three. The book's relic doesn't count.</div>
</section>''')

tiers = {1: [], 2: [], 3: []}
for i, (key, (tier, price, _pal, need)) in enumerate(RL.CATALOG.items()):
    lo, hi = round(price * 0.8), round(price * 1.2)
    tiers[tier].append((i, RL.NAMES[key], f"{lo}-{hi}", need, RL.EFFECTS[key]))


PLAIN = {   # (the code's notes, in a player's words)
    "Divining Rod": "The wand becomes a rod: it only stabs, a little weaker, but Link gets every level's compass.",
    "Boomstick": "The wand's shot ends in a bomb blast where it hits a wall or a monster.",
    "Glasses of True Sight": "In levels and shrines, a wall you can bomb glows grey and a wall you can walk through glows orange.",
    "Symbol of Holy Fire": "Fire burns the undead (Ghini, Stalfos, Gibdos, Pols Voice, and Peahats, the ghosts of flowers) twice as hard.",
    "Boomerang Emblem": "Boomerangs hit 1 harder, so they hurt as well as stun.",
    "Bow Emblem": "Arrows hit 2 harder: wood 4, silver 6.",
    "Sword Emblem": "Every sword hits 1 harder.",
    "Beam Emblem": "The sword shoots its beam at any health, not just full.",
    "Blue Candle Charger": "The blue candle burns as often as you like, not once a screen.",
    "Mystical Map": "The moment Link takes it, he has every level's map, Level 9's and the shrines' too.",
    "Gem of Haste": "Link walks faster the more rupees he carries: half again as fast with 100, more than twice with 255. Spending them slows him down.",
    "Ember Hourglass": "Fireballs from statues, bosses and Ganon fly at half speed.",
    "Vampiric Boomerang": "Each enemy Link kills with a boomerang (either one) heals him a quarter heart.",
    "Regeneration Stone": "Every time Link moves to a new screen or room, he heals a quarter heart.",
    "Stone of Aquamentus": "Aquamentus fires one shot at a time instead of three.",
    "Stone of Dodongo": "Every Dodongo drops a bomb pack when it dies, however it dies.",
    "Stone of Digdogger": "The little Digdoggers a big one splits into move at half speed.",
    "Stone of Gleeok": "A Gleeok head Link cuts off just dies: it doesn't fly around after him.",
    "Stone of Manhandla": "Fire hurts Manhandla's claws, and twice as hard as it hurts anything else.",
    "Stone of Patra": "Patra's eyes only circle it: they never swing out wide or into an oval.",
    "Stone of Ganon": "Ganon stays in sight while he moves around, not only when he's hit.",
    "Pouch of Extra Potions": "Link can carry up to 4 potions: buying one adds to what he has. At 3 the potion is orange, at 4 white with light blue flecks.",
    "Ghost Farmer Charm": "Every Ghini Link kills drops a blue rupee.",
    "Amulet of Blast Protection": "Bomb blasts hurt Link half as much: his own red bombs and the enemies' bombs (not the ice-blue frost blasts).",
    "Bomb Bag of Replenishment": "Link gets a bomb back every time the drop cycle comes round (every 10 kills), up to his most.",
    "Explosive Charm": "When a shot hits Link, a bomb blast goes off around him: 4 damage to every enemy in it. It never hurts Link.",
    "Bomb Emblem": "Link's bombs turn red and deal 8 damage, but their blast hurts Link too: 8 hearts if he's in it (rings still halve it).",
    "Stone of the Dueling Wizard": "Wizzrobes no longer shrug off the wand: its swing and its beam both hurt them.",
    "Anti-Magic Charm": "Beams hurt Link a quarter as much (Lynels' swords, Wizzrobes' spells; rings still halve that), but Link shoots no beams of his own: no sword beam, no wand shot. Never in a seed with the Beam Emblem, the Boomstick, the Stone of the Dueling Wizard or the Fire Bracelet.",
    "Doomsday Clock": "A clock Link picks up kills every monster in the room instead of stopping them; they drop items and give XP as ever. Bosses, Bubbles and traps are spared. The Book Enchanter can offer it.",
    "Heart Retainer": "After a continue (Up+A on controller 2, or after a game over), Link starts again with every heart full instead of three. The Book Enchanter can offer it.",
    "Power Potion Powder": "Link sprinkles some into every potion he drinks: drinking one gives all his weapons 2 more damage until he leaves the room. A seed has this powder or the Defense one, never both.",
    "Defense Potion Powder": "Link sprinkles some into every potion he drinks: drinking one doubles his defense (he takes half the damage) until he leaves the room. A seed has this powder or the Power one, never both.",
    "Frozen Wand Tip": "The wand's shot deals only 1 damage, but anything it can hurt is frozen in place for about 4 seconds (not bosses). In levels, water, lava and the river of blood freeze over where the shot flies, into ice Link can walk on until he leaves the room. The purple bosses take double damage from its shot and from the wand's stab, and a stunned purple Dodongo dies to its shot (dropping bombs). Needs the wand; never in a seed with the Divining Rod or the Anti-Magic Charm.",
    "Fire Bracelet": "Link's own flames never burn him. The sword hurts the frost bosses (the frost Aquamentus, Digdogger, Gleeok and Manhandla), and swinging at them no longer freezes him. Sword beams and wand shots end in a flame, as the book's would. Needs the power bracelet; only in seeds with a frost boss, never with the Boomstick or the Anti-Magic Charm.",
    "Ring of Bargaining": "Every purchase in a regular shop after Link gets it takes 10% off all later ones (down to 10 rupees). The wood sword shop's prices drop too, but buying there doesn't count.",
}


NEED_WORDS = {"bombup": "a bomb upgrade"}


def relic_rows(rows):
    out = []
    for i, name, pr, need, eff in rows:
        eff = PLAIN.get(name, eff[0].upper() + eff[1:] + ".")
        req = f'<div class="req">Needs: {E(NEED_WORDS.get(need, need))}</div>' if need else ""
        out.append(f'''<div class="up"><div class="ic"><img src="../tracker/img/rel_{i:02d}.png" alt=""></div>
<div class="ut"><div class="un">{E(name)} <span class="pr">{pr}<i class="rp"></i></span></div>
<div class="ue">{E(eff)}</div>{req}</div></div>''')
    return "\n".join(out)


BRIEF = {   # (owner 2026-12-04) a few words each, for Relics at a Glance
    "Key Duplicator": "Each key counts as two", "Sword Emblem": "Sword +1 damage",
    "Stone of Bombsmithing": "Bombs open locked doors", "Anti-Statue Charm": "Statues never fire",
    "Boomerang Emblem": "Boomerangs +1 damage", "Glasses of True Sight": "See bomb and walk-through walls",
    "Skull Ring": "Bubbles can't touch Link", "Divining Rod": "Every level's compass",
    "Boomstick": "Wand shots blast", "Blue Candle Charger": "Blue candle burns freely",
    "Bow Emblem": "Arrows +2 damage", "Stone of the Broken Shield": "Darknuts can't block",
    "Symbol of Holy Fire": "Fire burns the undead double", "Stone of Ghoma": "Bombs hurt Gohma",
    "Beam Emblem": "Sword beam at any health",
    "Mystical Map": "Every map, shrines too", "Gem of Haste": "Rupees make Link faster",
    "Ring of Bargaining": "Each purchase: -10% after",
    "Ember Hourglass": "Fireballs fly at half speed", "Vampiric Boomerang": "Boomerang kills heal 1/4 heart",
    "Regeneration Stone": "Each new screen heals 1/4 heart",
    "Stone of Aquamentus": "Aquamentus fires one shot", "Stone of Dodongo": "Dodongos drop bombs",
    "Stone of Digdogger": "Little Digdoggers half speed", "Stone of Gleeok": "Cut heads don't fly",
    "Stone of Manhandla": "Fire hurts Manhandla double", "Stone of Patra": "Patra only circles",
    "Stone of Ganon": "Ganon stays visible",
    "Pouch of Extra Potions": "Carry up to 4 potions", "Ghost Farmer Charm": "Ghinis drop blue rupees",
    "Amulet of Blast Protection": "Bombs hurt Link half", "Bomb Bag of Replenishment": "A bomb every 10 kills",
    "Explosive Charm": "Shots set off a blast", "Bomb Emblem": "Red bombs: 8 damage, hurt Link", "Stone of the Dueling Wizard": "The wand hurts Wizzrobes", "Anti-Magic Charm": "Beams 1/4 damage, no beams", "Fire Bracelet": "Fire-proof; beams end in flame", "Doomsday Clock": "Clocks kill the room", "Heart Retainer": "Continue with full hearts", "Power Potion Powder": "Potions: +2 damage this room", "Defense Potion Powder": "Potions: double defense this room", "Frozen Wand Tip": "Wand shots freeze; ice over water",
}


def glance(rows):
    return "\n".join(f'''<div class="gl"><div class="ic"><img src="../tracker/img/rel_{i:02d}.png" alt=""></div>
<div><div class="un">{E(name)}</div><div class="gb">{E(BRIEF[name])}</div></div></div>''' for i, name, _pr, _need, _eff in rows)


P(f'''<section class="page"><h1 class="band">RELICS AT A GLANCE</h1>
<p class="small0">Every relic in brief (tier 3 on the next page). The catalog after has the details and prices.</p>
''' + "".join(f'<h2>Tier {t}</h2><div class="gls">{glance(tiers[t])}</div>' for t in (1, 2)) + '''
</section>''')
P(f'''<section class="page"><h1 class="band">RELICS AT A GLANCE (CONT.)</h1>
<h2>Tier 3</h2><div class="gls">{glance(tiers[3])}</div>
</section>''')     # (owner 2026-12-06: 34 relics ran past one page's bottom in some browsers: two pages)
# (owner 2026-12-10: the catalog overflowed - 16 relics in tier 2 now) each tier split evenly over as few pages as hold
# CAT_PER relics at most; the first page has the catalog's own heading and note, the last the Divining Rod's
CAT_PER = 6
first = True
for t in (1, 2, 3):
    rows = tiers[t]
    n = -(-len(rows) // CAT_PER)
    cuts = [round(k * len(rows) / n) for k in range(n + 1)]
    for k in range(n):
        head = "RELIC CATALOG" if first else "RELIC CATALOG (CONT.)"
        intro = ('<p class="small0">Prices vary by seed within the range shown. Each seed has five relics of each tier.</p>\n'
                 if first else "")
        last = t == 3 and k == n - 1
        note = ('\n<div class="hint"><b>NOTE</b> The Divining Rod and the Boomstick never come in the same seed.</div>'
                if last else "")
        P(f'''<section class="page"><h1 class="band">{head}</h1>
{intro}<h2>Tier {t}{" (cont.)" if k else ""}</h2><div class="ups">{relic_rows(rows[cuts[k]:cuts[k + 1]])}</div>{note}
</section>''')
        first = False

# ---------------- enemies
P('''<section class="page"><h1 class="band">ENEMIES THAT GROW</h1>
<p>With <b>New Enemies</b> on, monsters watch how strong Link is. When his level reaches theirs, they change. Gear
counts toward it:</p>
<table class="grid">
<tr><th>Link has</th><th>Counts as</th></tr>
<tr><td>Each heart container</td><td>+1</td></tr>
<tr><td>White sword</td><td>+1</td></tr>
<tr><td>Magical sword</td><td>+2</td></tr>
<tr><td>Blue ring</td><td>+1</td></tr>
<tr><td>Red ring</td><td>+2</td></tr>
</table>
<p>So 6 hearts, the white sword and the blue ring make Lv8. With <b>Enemy Level-Up</b> set to Progression, Link instead counts as
Lv3, plus 1 for each sword, ring and triforce piece. On the next pages each monster comes first as you know it, then as
it becomes, with the level it needs. With <b>Enemy Levels</b> or <b>Boss Levels</b>, your seed may move them. In a shrine,
bosses count Link 5 levels higher.</p>
<table class="grid lvl">
<tr><th>Lv</th><th>Changes</th></tr>
<tr><td>6</td><td>Ropes, Stalfos, Keese</td></tr>
<tr><td>8</td><td>Red Moblins, Gibdos, Digdogger</td></tr>
<tr><td>9</td><td>Red Octoroks, Zols, Red Lynels, the rose Manhandla, the rose Dodongo</td></tr>
<tr><td>10</td><td>Red Darknuts, Dodongos, Gohmas, the other Digdogger, the other Aquamentus, the frost Aquamentus, the frost Manhandla, Peahats</td></tr>
<tr><td>11</td><td>Vires, Manhandla (plum or bone grey), the jade Digdogger, the frost Digdogger</td></tr>
<tr><td>12</td><td>Blue Goriyas, Pols Voices, Aquamentus, the dark Aquamentus, Gleeok, the jade Gohma, Boulders</td></tr>
<tr><td>13</td><td>Red Wizzrobes, Patra, the rose Aquamentus, the firebat and frost Gleeoks (or once Link has the magical sword)</td></tr>
<tr><td>14</td><td>Ganon</td></tr>
</table>
</section>''')

ENEMIES = [   # name, its own looks, what it becomes (picture or None: a secret, "?"; its level)
    ("Octorok", ["octo_red", "octo_blue"], [("octo_up", "Lv9")]),
    ("Moblin", ["moblin_red", "moblin_blue"], [("moblin_up", "Lv8")]),
    ("Lynel", ["lynel_red", "lynel_blue"], [("lynel_up", "Lv9")]),
    ("Peahat", ["peahat"], [("peahat_up", "Lv10")]),
    ("Boulder", ["boulder"], [("boulder_up", "Lv12")]),
    ("Stalfos", ["stalfos"], [("stalfos_up", "Lv6")]),
    ("Rope", ["rope"], [("rope_up", "Lv6")]),
    ("Keese", ["keese"], [("keese_up", "Lv6")]),
    ("Zol and Gel", ["zol", "gel"], [("zol_up", "Lv9")]),
    ("Gibdo", ["gibdo"], [("gibdo_up", "Lv8"), (None, "?")]),
    ("Like Like", ["likelike"], [(None, "?")]),
    ("Pols Voice", ["pols"], [("pols_up", "Lv12")]),
    ("Darknut", ["darknut_red", "darknut_blue"], [("darknut_up", "Lv10")]),
    ("Goriya", ["goriya_red", "goriya_blue"], [("goriya_up", "Lv12")]),
    ("Wizzrobe", ["wizz_red", "wizz_blue"], [("wizz_up", "Lv13")]),
    ("Vire", ["vire"], [("vire_up", "Lv11")]),
    ("Aquamentus", ["aqua"], [("aqua_up", "Lv12"), ("aqua_plum", "Lv10"), ("aqua_frost", "Lv10"), ("aqua_rose", "Lv13"), ("aqua_dark", "Lv12")]),
    ("Gleeok", ["gleeok"], [("gleeok_up", "Lv12"), ("gleeok_firebat", "Lv13"), ("gleeok_frost", "Lv13")]),
    ("Dodongo", ["dodongo"], [("dodongo_up", "Lv10"), ("dodongo_dark", "Lv10"), ("dodongo_plum", "Lv10"), ("dodongo_rose", "Lv9")]),
    ("Digdogger", ["digdogger"], [("digdogger_up", "Lv8"), ("digdogger_plum", "Lv10"), ("digdogger_jade", "Lv11"), ("digdogger_frost", "Lv11")]),
    ("Manhandla", ["manhandla"], [("manhandla_plum", "Lv11"), ("manhandla_grey", "Lv11"), ("manhandla_rose", "Lv9"), ("manhandla_frost", "Lv10")]),
    ("Gohma", ["gohma_blue", "gohma_red"], [("gohma_purple", "Lv10"), ("gohma_dark", "Lv10"), ("gohma_jade", "Lv12")]),
    ("Patra", ["patra"], [("patra_dark", "Lv13"), ("patra_jade", "Lv13")]),
    ("Ganon", ["ganon"], [(None, "?")]),                # (owner 2026-12-04: his fights a secret, as the sword-eater's)
]


def sprite(p, cls="", cap=""):
    pic = f'<img src="img/sp_{p}.png" alt="">' if p else '<span class="q">?</span>'
    return f'<figure class="sp {cls}">{pic}<figcaption>{E(cap)}</figcaption></figure>'


def en_card(name, normal, up):
    figs = "".join(sprite(p) for p in normal) + '<span class="arrow">&#9654;</span>' + \
        "".join(sprite(p, "lv", c if p or c != "?" else "") for p, c in up)
    wide = " wide" if len(normal) + len(up) > 3 else " span" if name == "Patra" else ""   # (span: its three
                                                    # wide pictures a whole row, at their size; owner 2026-12-06)
    return f'<div class="encard{wide}"><h2>{E(name)}</h2><div class="sprow">{figs}</div></div>'


_g = [n for n, *_ in ENEMIES].index("Gohma")   # (owner 2026-12-10: the Gohmas' wide card on the page number - it
_cuts = [k for k in range(0, _g, 7)] + [_g, len(ENEMIES)]  # starts the last page, with Patra and Ganon)
for k, k2 in zip(_cuts, _cuts[1:]):    # (owner 2026-12-06: seven a page, the frost forms' wider cards)
    P('<section class="page"><h1 class="band">ENEMIES THAT GROW (CONT.)</h1><div class="engrid">' +
      "".join(en_card(*x) for x in ENEMIES[k:k2]) + "</div></section>")

# ---------------- tracker
P(f'''<section class="page"><h1 class="band">THE TRACKER</h1>
<p>The <b>Tracker</b> button at the top of the page opens a tracker in its own window, made for the Gambitomizer.
It saves as you go, in your browser, and every tracker window you open shows the same run.</p>
{shot("img/tracker_top.png", "Items, triforces and old men, shrines, relics and the overworld.", "full")}
<h2>Setting Up</h2>
<p>Pick your <b>overworld</b> (Gambit, 1Q, 2Q, Chaos) and tick the options you're playing: Gambitomized, Shrines,
Relics, Leveling. <b>Start</b> runs the timer; <b>New run</b> clears everything. Mark the wood sword cave
(<b>SWORD</b>) yourself: on H8 before you start if it isn't shuffled, else wherever you find it.</p>
<p><b>Keys</b> sets your own hotkeys. <b>Stream</b> and <b>One map</b> fit the tracker into a small window.</p>
</section>''')
P(f'''<section class="page"><h1 class="band">THE TRACKER (CONT.)</h1>
<h2>The Overworld</h2>
<ul>
<li><b>Right-click</b> (or long-press) an entrance to say what's there: a level, a shrine, a shop and what you bought,
a triforce cave...</li>
<li><b>Click</b> an entrance to X it out ("don't need it"); click again to take the X off.</li>
<li>Point at an item under the map and the entrances it opens light up. <b>Checks left</b> and <b>available now</b>
keep count.</li>
<li>In Chaos, every screen can be clicked, and the <b>middle mouse button</b> flips A12, H5, D13 and C3 to their
other version.</li>
</ul>
{shot("img/tracker_dun.png", "A level's map: rooms, doors, and what you still need.", "full")}
<h2>Dungeons</h2>
<ul>
<li>Pick a level or shrine, and its shape: 1Q, 2Q or Shapes. Click a room to mark it; right-click to draw with the
brush (a room's kind, the entrance, the old man).</li>
<li>Click a door to mark it open, right-click for a wall, scroll the wheel to cycle door colors. Scroll over a room
for its items and enemies.</li>
<li>The <b>BLOCKED</b> boxes hold what stops you for now: a ladder, the recorder, the bow...</li>
</ul>
</section>''')

# ---------------- tips
P('''<section class="page"><h1 class="band">HINTS AND TIPS</h1>
<ul class="tips">
<li>Every gambit is final: the other item is gone for good, and the one you take costs a heart.</li>
<li>A shop you can't afford today may sell something better tomorrow.</li>
<li>The deck deals as you go: the first spot you reach gets the first card.</li>
<li>The blue candle can't burn a green bush.</li>
<li>With Markers on, a grave that pushes is always marked.</li>
<li>Shrine doors lock. Keep a key or two.</li>
<li>Old men talk about where the triforce caves are. Listen.</li>
<li>The pay-me caves and the levels' old men know this seed: its relics, deck, shrine prizes, bosses and levels. Level 9's know where Zelda and Ganon are.</li>
</ul>
<div class="end">CHOOSE WISELY!</div>
<p class="small">The Zelda 1 Gambitomizer is a free fan project, not affiliated with or endorsed by Nintendo. You
need your own copy of The Legend of Zelda (USA) to play.</p>
</section>''')


def find(mark):
    return next(i for i, pg in enumerate(pages) if ('class="band">' + mark) in pg) + 1


rows = "".join(f'<div class="tr"><span>{E(t)}</span><span class="dots"></span><span>{find(m)}</span></div>'
               for t, m in toc)
pages[1] = pages[1].replace("@@TOC@@", rows)
refs = {"@@GZ@@": "GAMBITOMIZED!", "@@OW@@": "THE OVERWORLD", "@@MK@@": "MARKERS", "@@LV@@": "LEVELING",
        "@@SH@@": "SHRINES", "@@EN@@": "ENEMIES THAT GROW", "@@RL@@": "RELICS</h1>", "@@DF@@": "DIFFICULTY",
        "@@SP@@": "GAMBITOMIZED! (CONT.)</h1>\n<h2>Shops"}
for k, m in refs.items():
    pages[:] = [pg.replace(k, str(find(m))) for pg in pages]
for i, p in enumerate(pages):
    if i:
        pages[i] = p.replace("</section>", f'<div class="pg">{i + 1}</div></section>')

css = open(os.path.join(HERE, "manual.css")).read()
fit = """<script>(function(){function f(){var w=document.documentElement.clientWidth,s=Math.min(1,(w-24)/528);
document.querySelector('.book').style.zoom=s;}f();addEventListener('resize',f);})();</script>"""
doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gambitomizer Instruction Booklet</title><style>{css}</style></head>
<body><div class="book">{"".join(pages)}</div>{fit}</body></html>'''
doc = re.sub(r'src="((?:\.\./tracker/)?img/[^"?]+)"', lambda m: f'src="{m.group(1)}?v={VERSION}"', doc)
open(os.path.join(OUT, "index.html"), "w").write(doc)
print(len(pages), "pages")
