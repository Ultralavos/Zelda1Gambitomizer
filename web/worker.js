// The Gambitomizer build, run in the browser (Pyodide in a web worker).
// In:  {type: "build", rom: ArrayBuffer (a clean PRG0 or PRG1 ROM), overworld, markers, dungeons, leveling, woodsword, start, dungeonset, shrines, items, enemies, relics, gambitomize, majors, candles, mix, ehp, elv, bhp, blv, elmode, ganonzelda, hard, bossmix (each "on" / "off" / "random" or its choices), seed, player: [names]}
// Out: {type: "status", text} while loading; {type: "ready", version}; {type: "result", rom, ips, log, icons: the file code's [name, picture]} or {type: "error", text}
"use strict";

const PYODIDE = "0.28.3";
let pyodide = null;

const GLUE = `
import os, sys, io, contextlib
os.environ["ZORA_PATH"] = "/g/zora"
sys.path.insert(0, "/g")
from gambit import VERSION

def _b(x):
    return x.to_bytes() if hasattr(x, "to_bytes") else bytes(x)

def run_build(rom_bytes, overworld, markers, dungeons, leveling, seed, player, woodsword="off", start="normal", dungeonset="1q", shrines="off", items="off", enemies="off", relics="on", gambitomize="on", majors="off", candles="on", mix="off", ehp="normal", elv="normal", bhp="normal", blv="normal", elmode="normal", ganonzelda="no", hard="off", bossmix="off", owshuffle="all", triforces="8", trimin="0", trimax="8", spoiler="off", race="off", shopdecks="off"):
    player = list(player.to_py()) if hasattr(player, "to_py") else list(player or [])
    for m in [m for m in sys.modules if m == "gambit" or m.startswith("gambit.")]:
        if m != "gambit":
            del sys.modules[m]          # every build starts from fresh module state
    from gambit import build as B, rom as R
    src = _b(rom_bytes)
    out = B.build(src, overworld, markers, seed, dungeons, leveling, player, woodsword=woodsword, start=start, dungeonset=dungeonset, shrines=shrines, items=items, enemies=enemies, relics=relics, gambitomize=gambitomize, majors=majors, candles=candles, mix=mix, ehp=ehp, elv=elv, bhp=bhp, blv=blv, elmode=elmode, ganonzelda=ganonzelda, hard=hard, bossmix=bossmix, owshuffle=owshuffle, triforces=triforces, trimin=int(trimin), trimax=int(trimax), spoiler=spoiler, race=race, shopdecks=shopdecks)
    log = f"Gambitomizer {VERSION}: {R.version(src)}, overworld {overworld}, markers {markers}, dungeons {dungeonset} {dungeons}, items {items}, shrines {shrines}, enemies {enemies}, leveling {leveling}, wood sword {woodsword}, start {start}, relics {relics}, gambitomize {gambitomize}, majors {majors}, candles {candles}, mix {mix}, enemy health {ehp} levels {elv}, boss health {bhp} levels {blv}, enemy level-up {elmode}, ganon and zelda {ganonzelda}, difficulty {hard}, boss mix {bossmix}, overworld shuffle {owshuffle}, level 9 {triforces} ({trimin}-{trimax} if range), spoiler log {spoiler}, race rom {race}, item shop decks {shopdecks}, seed {seed}, player {\",\".join(player) or \"-\"}"
    from gambit import title as TI
    icons = [[TI.CODE_ICONS[i][0], f"img/code/{i:02d}.png"] for i in B.CODE]
    log += "\\nFile code: " + ", ".join(n for n, _ in icons)
    return out, R.make_ips(src, out), log, icons, B.SPOILER[0] if B.SPOILER and spoiler != "off" else ""
`;

async function init() {
  postMessage({ type: "status", text: "Loading Python (the first time takes a little while)..." });
  importScripts(`https://cdn.jsdelivr.net/pyodide/v${PYODIDE}/full/pyodide.js`);
  pyodide = await loadPyodide();
  postMessage({ type: "status", text: "Loading the Gambitomizer build..." });
  const zip = await (await fetch("gambit-build.zip", { cache: "no-cache" })).arrayBuffer();
  pyodide.unpackArchive(zip, "zip", { extractDir: "/g" });
  pyodide.runPython(GLUE);
  postMessage({ type: "ready", version: pyodide.globals.get("VERSION") });
}

const ready = init().catch((e) => postMessage({ type: "error", text: String(e) }));

onmessage = async (ev) => {
  await ready;
  const msg = ev.data;
  if (msg.type !== "build") return;
  try {
    postMessage({ type: "status", text: "Building your game..." });
    const run = pyodide.globals.get("run_build");
    const res = run(new Uint8Array(msg.rom), msg.overworld, msg.markers, msg.dungeons, msg.leveling, msg.seed, msg.player || [], msg.woodsword || "off", msg.start || "normal", msg.dungeonset || "1q", msg.shrines || "off", msg.items || "off", msg.enemies || "off", msg.relics || "on", msg.gambitomize || "on", msg.majors || "off", msg.candles || "on", msg.mix || "off", msg.ehp || "normal", msg.elv || "normal", msg.bhp || "normal", msg.blv || "normal", msg.elmode || "normal", msg.ganonzelda || "no", msg.hard || "off", msg.bossmix || "off", msg.owshuffle || "all", msg.triforces || "8", msg.trimin || "0", msg.trimax || "8", msg.spoiler || "off", msg.race || "off", msg.shopdecks || "off");
    const [rom, ips, log, icons, spoiler] = res.toJs();
    res.destroy();
    const romBytes = new Uint8Array(rom), ipsBytes = new Uint8Array(ips);
    postMessage({ type: "result", rom: romBytes, ips: ipsBytes, log, icons, spoiler: msg.spoiler && msg.spoiler !== "off" ? spoiler : "" },
                [romBytes.buffer, ipsBytes.buffer]);
  } catch (e) {
    postMessage({ type: "error", text: String(e) });
  }
};
