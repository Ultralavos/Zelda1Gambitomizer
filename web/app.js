"use strict";
// The page: checks the player's ROM (PRG0 or PRG1), runs the build in a worker, offers the game and the patch.

const KNOWN = {   // SHA-1 of the ROM without its 16-byte header
  "a12d74c73a0481599a5d832361d168f4737bbcf6": "PRG0",
  "be2f5dc8c5ba8ec1a344a71f9fb204750af24fe7": "PRG1",
};
// (owner 2026-12-04, as Legend of Link's page) custom graphics: a ROM whose only changes are in the sprite and
// background pattern blocks (the title screen's too) and Link's colors (gambit.rom: SPRITE_BLOCKS, BG_BLOCKS,
// LINK_COLOR_BYTES; offsets here without the header) is taken: with those bytes zeroed it is clean PRG0 or PRG1
const GFX_BYTES = [[32895, 1792], [53595, 1824], [55419, 544], [55963, 544], [56507, 256], [56763, 544], [57307, 1024],
  [58331, 1024], [59355, 1024], [34687, 1792], [49435, 2080], [51515, 2080], [19892, 2304], [22196, 2064],
  [41607, 3], [27541, 3], [103188, 3], [103440, 3], [103692, 3], [103944, 3], [104196, 3], [104448, 3], [104700, 3],
  [104952, 3], [105204, 3], [105456, 3], [38243, 3], [105708, 3], [105712, 3], [105716, 3],
  [36479, 224], [90094, 240], [43353, 38]];   // (owner 2026-12-05, as ZORA: misc tiles, door faces, the thank-you)
const MASKED = { "02fd3de86a0d37981ef535b05d01a27dd50ed575": "PRG0", "f008141f40563355bd33963222d93b35560e0cab": "PRG1" };
// Link's tunic colors (the Player tab), "" = the ROM's own
const TUNIC_CHOICES = [["", "From your ROM"], ["29", "Green"], ["1A", "Dark green"], ["2A", "Lime"], ["2C", "Teal"],
  ["21", "Sky blue"], ["32", "Light blue"], ["12", "Blue"], ["02", "Navy"], ["13", "Purple"], ["24", "Violet"],
  ["25", "Pink"], ["14", "Magenta"], ["16", "Red"], ["06", "Dark red"], ["27", "Orange"], ["17", "Brown"],
  ["28", "Gold"], ["38", "Yellow"], ["30", "White"], ["10", "Grey"], ["00", "Dark grey"], ["0F", "Black"]];
const NES_PALETTE = [
  "#545454", "#001e74", "#081090", "#300088", "#440064", "#5c0030", "#540400", "#3c1800",
  "#202a00", "#083a00", "#004000", "#003c00", "#00323c", "#000000", "#000000", "#000000",
  "#989698", "#084cc4", "#3032ec", "#5c1ee4", "#8814b0", "#a01464", "#982220", "#783c00",
  "#545a00", "#287200", "#087c00", "#007628", "#006678", "#000000", "#000000", "#000000",
  "#eceeec", "#4c9aec", "#787cec", "#b062ec", "#e454ec", "#ec58b4", "#ec6a64", "#d48820",
  "#a0aa00", "#74c400", "#4cd020", "#38cc6c", "#38b4cc", "#3c3c3c", "#000000", "#000000",
  "#eceeec", "#a8ccec", "#bcbcec", "#d4b2ec", "#ecaeec", "#ecaed4", "#ecb4b0", "#e4c490",
  "#ccd278", "#b4de78", "#a8e290", "#98e2b4", "#a0d6e4", "#a0a2a0", "#000000", "#000000"];
const $ = (id) => document.getElementById(id);
let rom = null, ready = false, version = "";
const worker = new Worker("worker.js");

function status(text, bad = false) { $("status").textContent = text; $("status").className = bad ? "bad" : ""; }
function refresh() { $("build").disabled = !(ready && rom); }

async function sha1(bytes) {
  const d = await crypto.subtle.digest("SHA-1", bytes);
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// (owner 2026-12-30) a rejected ROM: which 16-byte spots differ from the closest clean ROM, outside the allowed bytes.
// romdiff.json (tools/make_romdiff.py) holds a 16-bit hash of each piece of each clean ROM, never the game itself.
async function romDiff(bytes) {
  let t;
  try { t = await (await fetch("romdiff.json", { cache: "no-cache" })).json(); } catch (e) { return "Couldn't load the spot list."; }
  const m = bytes.slice(16);
  for (const [o, n] of GFX_BYTES) m.fill(0, o, o + n);
  const C = t.chunk, mine = [];
  for (let i = 0; i < m.length; i += C) {
    let h = 0x811C9DC5;
    for (let j = i; j < i + C; j++) h = Math.imul(h ^ m[j], 0x01000193) >>> 0;
    mine.push(h & 0xFFFF);
  }
  let best = null;
  for (const v of ["PRG0", "PRG1"]) {
    const raw = atob(t[v]), diff = [];
    for (let k = 0; k < mine.length; k++)
      if ((raw.charCodeAt(2 * k) | raw.charCodeAt(2 * k + 1) << 8) !== mine[k]) diff.push(k);
    if (!best || diff.length < best.diff.length) best = { v, diff };
  }
  const runs = [];   // neighbouring pieces as one spot
  for (const k of best.diff) {
    const r = runs[runs.length - 1];
    if (r && r[1] === k - 1) r[1] = k; else runs.push([k, k]);
  }
  const hex = (n, w) => n.toString(16).toUpperCase().padStart(w, "0");
  const spot = ([a, b]) => {
    const lo = a * C, hi = b * C + C - 1, bank = lo >> 14, cpu = (bank === 7 ? 0xC000 : 0x8000) + (lo & 0x3FFF);
    return `bank ${bank} $${hex(cpu, 4)}-$${hex(cpu + hi - lo, 4)} (file $${hex(lo + 16, 5)}-$${hex(hi + 16, 5)})`;
  };
  const shown = runs.slice(0, 12).map(spot).join("; ");
  if (!runs.length) return `Closest to ${best.v}, but the changed spot couldn't be pinned down.`;
  return `Closest to ${best.v}. Changed outside what's allowed (somewhere in each of these ${C}-byte stretches): ` +
    `${shown}${runs.length > 12 ? `; and ${runs.length - 12} more` : ""}.`;
}

$("rom").addEventListener("change", async (ev) => {
  rom = null; refresh();
  const f = ev.target.files[0];
  if (!f) return;
  let bytes = new Uint8Array(await f.arrayBuffer());
  // (owner 2026-12-05) the header's own bytes never matter: a ROM without one gets the game's, one with an odd one the
  // game's (the build copies the header into the game)
  const HEADER = [0x4E, 0x45, 0x53, 0x1A, 0x08, 0x00, 0x12, 0x00, 0, 0, 0, 0, 0, 0, 0, 0];
  if (bytes.length === 131072) { const b = new Uint8Array(131088); b.set(bytes, 16); bytes = b; }
  if (bytes.length === 131088) bytes.set(HEADER, 0);
  let which = bytes.length === 131088 ? KNOWN[await sha1(bytes.subarray(16))] : null, custom = false;
  if (!which && bytes.length === 131088) {
    const m = bytes.slice(16);
    for (const [o, n] of GFX_BYTES) m.fill(0, o, o + n);
    which = MASKED[await sha1(m)];
    custom = !!which;
  }
  if (!which) {
    $("rominfo").textContent = "Not a clean Legend of Zelda (USA) ROM, PRG0 or PRG1. Custom graphics and Link's " +
      "colors are fine, but only the sprites, the background and title tiles, the dungeon door faces, Link's colors " +
      "and Zelda's thank-you may be changed (not the dungeons' layouts, blocks' tile numbers, palettes or code).";
    $("rominfo").className = "bad";
    status(bytes.length === 131088 ? await romDiff(bytes) :
      `The file is ${f.size} bytes; the game is 131,088 (or 131,072 without its header).`, true);
    return;
  }
  status("");
  rom = bytes;
  ["tunic0", "tunic1", "tunic2"].forEach(swatch);
  $("rominfo").textContent = `${which}${custom ? " with custom graphics or colors" : ""}: OK`;
  $("rominfo").className = "good";
  refresh();
});

function download(bytes, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([bytes], { type: "application/octet-stream" }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}

// (owner 2026-12-04) each option's tip on a "?" beside its name (hover, or tap / Tab to it)
document.querySelectorAll("label[data-tip]").forEach((l) => {
  const q = Object.assign(document.createElement("span"), { className: "qm", textContent: "?", tabIndex: 0 });
  q.dataset.tip = l.dataset.tip;
  q.setAttribute("aria-label", l.dataset.tip);
  q.addEventListener("click", (ev) => ev.preventDefault());     // (not the label's control)
  delete l.dataset.tip;
  const span = l.querySelector(":scope > span");
  const text = span ? span.firstChild : [...l.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim());
  if (!text) return;
  const words = text.textContent.trim().split(" ");
  const last = Object.assign(document.createElement("span"), { textContent: words.pop() });
  last.style.whiteSpace = "nowrap";               // (the "?" stays with the name's last word)
  last.append(q);
  const parts = [...(words.length ? [words.join(" ") + " "] : []), last];
  if (span) text.replaceWith(...parts);
  else {
    const name = document.createElement("span");
    name.append(...parts);
    text.replaceWith(name);
  }
});

// the tabs
document.querySelectorAll(".tab").forEach((t) => t.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach((u) => {
    u.setAttribute("aria-selected", String(u === t));
    $(u.dataset.panel).hidden = u !== t;
  });
}));
// the player's options, remembered in this browser
const PLAYER_KEY = "gambitomizer-player";
const playerBoxes = [...document.querySelectorAll("[data-player]")];
try {
  const saved = JSON.parse(localStorage.getItem(PLAYER_KEY) || "[]");
  playerBoxes.forEach((b) => { b.checked = saved.includes(b.dataset.player); });
} catch (e) { /* no storage: the defaults */ }
// Link's tunic: three pickers (no ring, blue ring, red ring); with any picked the build gets all three
// ("tunic=AA,BB,CC", the unpicked ones as the ROM has them)
const TUNICS = ["tunic0", "tunic1", "tunic2"];
const romTunic = () => (rom ? [...rom.slice(41623, 41626)] : [0x29, 0x32, 0x16]);
function tunicSetting() {
  const picks = TUNICS.map((id) => $(id).value);
  if (picks.every((v) => !v)) return null;
  const own = romTunic();
  return "tunic=" + picks.map((v, k) => v || own[k].toString(16).padStart(2, "0")).join(",");
}
function swatch(id) {
  const v = $(id).value, c = v ? parseInt(v, 16) : romTunic()[Number(id.slice(-1))];
  $(id + "-sw").style.background = NES_PALETTE[c & 0x3F];
}
const player = () => {
  const out = playerBoxes.filter((b) => b.checked).map((b) => b.dataset.player);
  const t = tunicSetting();
  return t ? [...out, t] : out;
};
const playerSave = () => {
  try {
    localStorage.setItem(PLAYER_KEY, JSON.stringify([...playerBoxes.filter((b) => b.checked).map((b) => b.dataset.player),
      ...TUNICS.map((id) => `${id}:${$(id).value}`)]));
  } catch (e) { /* not remembered */ }
};
for (const id of TUNICS) {
  for (const [v, name] of TUNIC_CHOICES) $(id).append(Object.assign(document.createElement("option"), { value: v, textContent: name }));
  try {
    const saved = JSON.parse(localStorage.getItem(PLAYER_KEY) || "[]").find((x) => x.startsWith(id + ":"));
    if (saved && TUNIC_CHOICES.some(([v]) => v === saved.slice(id.length + 1))) $(id).value = saved.slice(id.length + 1);
  } catch (e) { /* the default */ }
  $(id).addEventListener("change", () => { swatch(id); playerSave(); });
  swatch(id);
}
playerBoxes.forEach((b) => b.addEventListener("change", playerSave));

// the flags (owner 2026-12-06: shorter): the options' choices as one mixed-radix number (the first option the lowest
// place), in base 36 after a format letter. A format's radices never change: new options go at the end (old strings
// read them as 0, their defaults) and new choices at the end of their list; a list that grows past its radix needs a
// new format letter (and its radices here), the old ones kept for reading. "G" (one letter per option, the first
// format) is still read.
const FLAG_IDS = ["overworld", "markers", "dungeonset", "shrines", "items", "dungeons", "leveling", "woodsword", "start",
                  "enemies", "relics", "gambitomize", "majors", "candles", "mix", "ehp", "elv", "bhp", "blv", "elmode", "ganonzelda", "hard", "bossmix",
                  "owshuffle", "triforces", "trimin", "trimax", "spoiler", "race", "shopdecks"];   // (2026-12-08: format I; 2026-12-12: Item Shop Decks at its end)
const DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const FORMATS = { H: [5, 4, 4, 3, 3, 4, 3, 3, 5, 3, 3, 3, 5, 3, 3, 4, 4, 4, 4, 3, 4, 4, 3],   // (each list's length, 2026-12-06)
                  I: [5, 4, 4, 3, 3, 4, 3, 3, 6, 3, 3, 3, 5, 3, 3, 4, 4, 4, 4, 3, 4, 4, 3, 5, 11, 9, 9, 2, 2, 3],   // (2026-12-08: Level 9 start; Overworld Shuffle, Level 9 Entrance)
                  J: [5, 4, 4, 3, 3, 4, 3, 3, 6, 3, 3, 3, 5, 3, 3, 4, 4, 4, 4, 3, 4, 4, 3, 5, 11, 9, 9, 3, 2, 3] };   // (2026-12-13: Spoiler Log with maps)
const FORMAT = "J";
const defaultIndex = (id) => { const o = $(id).querySelector("option[selected]"); return o ? o.index : 0; };
const FLAGS_KEY = "gambitomizer-flags";
function flagsOf() {
  const rad = FORMATS[FORMAT];
  let n = 0n;
  for (let i = FLAG_IDS.length - 1; i >= 0; i--) n = n * BigInt(rad[i]) + BigInt($(FLAG_IDS[i]).selectedIndex);
  return FORMAT + n.toString(36).toUpperCase();
}
function readFlags(f) {     // the choices' places, or null
  if (f.startsWith("G")) {
    if (f.length > FLAG_IDS.length + 1) return null;
    return FLAG_IDS.map((id, i) => (f[i + 1] === undefined ? defaultIndex(id) : DIGITS.indexOf(f[i + 1])));
  }
  const rad = FORMATS[f[0]];
  if (!rad || f.length < 2 || [...f.slice(1)].some((c) => DIGITS.indexOf(c) < 0)) return null;
  let n = 0n;
  for (const c of f.slice(1)) n = n * 36n + BigInt(DIGITS.indexOf(c));
  const picks = FLAG_IDS.map((id, i) => {
    if (i >= rad.length) return defaultIndex(id);   // (an option newer than the string: its default)
    const k = Number(n % BigInt(rad[i])); n /= BigInt(rad[i]); return k;
  });
  return n === 0n ? picks : null;
}
function applyFlags(text) {
  const f = text.trim().toUpperCase();
  const picks = readFlags(f);
  if (!picks || picks.some((k, i) => k < 0 || k >= $(FLAG_IDS[i]).options.length)) return false;
  picks.forEach((k, i) => { $(FLAG_IDS[i]).selectedIndex = k; });
  return true;
}
function showFlags() {
  $("flags").value = flagsOf();
  $("flags").classList.remove("bad");
  try { localStorage.setItem(FLAGS_KEY, $("flags").value); } catch (e) { /* not remembered */ }
}
FLAG_IDS.forEach((id) => $(id).addEventListener("change", showFlags));
// the Major Item Shuffle only with Gambitomize off (or random: then only when the seed turns it off)
function majorsAllowed() {
  const on = $("gambitomize").value === "on";
  $("majors").disabled = on;
  $("majors").classList.toggle("bad", on && $("majors").value !== "off");
  const off = $("gambitomize").value === "off";   // (Hard Mode: Gambitomize only)
  $("hard").disabled = off;
  $("hard").classList.toggle("bad", off && $("hard").value !== "off");
}
// (2026-12-08) Level 9 Entrance: Range shows its Min and Max
function triRange() { $("trirange").hidden = $("triforces").value !== "range"; }
$("triforces").addEventListener("change", triRange);
$("gambitomize").addEventListener("change", majorsAllowed);
$("majors").addEventListener("change", majorsAllowed);
$("hard").addEventListener("change", majorsAllowed);
$("flags").addEventListener("input", () => {
  const ok = applyFlags($("flags").value);
  $("flags").classList.toggle("bad", !ok);
  if (ok) { try { localStorage.setItem(FLAGS_KEY, flagsOf()); } catch (e) { /* not remembered */ } }
});
$("flags").addEventListener("change", () => { if (applyFlags($("flags").value)) { showFlags(); majorsAllowed(); triRange(); } });
// (owner 2026-12-06) the seed's Random and Copy buttons
$("random-seed").addEventListener("click", () => { $("seed").value = String(Math.floor(Math.random() * 1e9)); });
$("copy-seed").addEventListener("click", async () => {
  if (!$("seed").value.trim()) $("seed").value = String(Math.floor(Math.random() * 1e9));
  try { await navigator.clipboard.writeText($("seed").value.trim()); $("copy-seed").textContent = "Copied"; }
  catch (e) { $("seed").select(); $("copy-seed").textContent = "Ctrl+C"; }
  setTimeout(() => { $("copy-seed").textContent = "Copy"; }, 1500);
});
$("copy-flags").addEventListener("click", async () => {
  showFlags();
  try { await navigator.clipboard.writeText($("flags").value); $("copy-flags").textContent = "Copied"; }
  catch (e) { $("flags").select(); $("copy-flags").textContent = "Ctrl+C"; }
  setTimeout(() => { $("copy-flags").textContent = "Copy"; }, 1500);
});
{
  const fromLink = new URLSearchParams(location.hash.slice(1)).get("flags");
  let saved = null;
  try { saved = localStorage.getItem(FLAGS_KEY); } catch (e) { /* none */ }
  if (!(fromLink && applyFlags(fromLink)) && saved) applyFlags(saved);
  showFlags();
  majorsAllowed();
  triRange();
}

let last = null;
$("build").addEventListener("click", () => {
  if (!rom) return;
  let seed = $("seed").value.trim();
  if (!seed) { seed = String(Math.floor(Math.random() * 1e9)); $("seed").value = seed; }
  $("build").disabled = true;
  $("result").hidden = true;
  status("Building...");
  worker.postMessage({ type: "build", rom: rom.slice().buffer, seed,
                       overworld: $("overworld").value, markers: $("markers").value,
                       dungeons: $("dungeons").value, leveling: $("leveling").value,
                       woodsword: $("woodsword").value, start: $("start").value,
                       dungeonset: $("dungeonset").value, shrines: $("shrines").value,
                       items: $("items").value, enemies: $("enemies").value, relics: $("relics").value, gambitomize: $("gambitomize").value, majors: $("majors").value, candles: $("candles").value, mix: $("mix").value,
                       ehp: $("ehp").value, elv: $("elv").value, bhp: $("bhp").value, blv: $("blv").value, elmode: $("elmode").value, ganonzelda: $("ganonzelda").value, hard: $("hard").value, bossmix: $("bossmix").value,
                       owshuffle: $("owshuffle").value, triforces: $("triforces").value, trimin: $("trimin").value, trimax: $("trimax").value,
                       player: player(), spoiler: $("spoiler").value, race: $("race").value, shopdecks: $("shopdecks").value });
});

worker.onmessage = (ev) => {
  const m = ev.data;
  if (m.type === "status") status(m.text);
  else if (m.type === "ready") {
    ready = true; version = m.version;
    $("version").textContent = `Beta ${version}`;
    status(rom ? "" : "Choose your ROM to start.");
    refresh();
  } else if (m.type === "error") { status(m.text, true); refresh(); }
  else if (m.type === "result") {
    const seed = $("seed").value.trim();
    const base = `Gambitomizer-${version}-${seed}`;
    last = { rom: m.rom, ips: m.ips, base, spoiler: m.spoiler || "" };
    $("get-spoiler").hidden = !last.spoiler;
    $("log").textContent = m.log;
    // (owner 2026-12-07) the file code: the four pictures the game shows above the first file
    const fc = $("filecode"); fc.textContent = "";
    for (const [name, pic] of (m.icons || [])) {
      const cell = document.createElement("figure"), img = document.createElement("img"), cap = document.createElement("figcaption");
      img.src = pic; img.alt = name; cap.textContent = name;
      cell.append(img, cap); fc.appendChild(cell);
    }
    $("result").hidden = false;
    status("Done.");
    refresh();
  }
};
$("get-rom").addEventListener("click", () => last && download(last.rom, last.base + ".nes"));
$("get-ips").addEventListener("click", () => last && download(last.ips, last.base + ".ips"));
$("get-spoiler").addEventListener("click", () => last && last.spoiler &&
  download(new TextEncoder().encode(last.spoiler), last.base + "-spoiler.txt"));

