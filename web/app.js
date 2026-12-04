"use strict";
// The page: checks the player's ROM (PRG0 or PRG1), runs the build in a worker, offers the game and the patch.

const KNOWN = {   // SHA-1 of the ROM without its 16-byte header
  "a12d74c73a0481599a5d832361d168f4737bbcf6": "PRG0",
  "be2f5dc8c5ba8ec1a344a71f9fb204750af24fe7": "PRG1",
};
const $ = (id) => document.getElementById(id);
let rom = null, ready = false, version = "";
const worker = new Worker("worker.js");

function status(text, bad = false) { $("status").textContent = text; $("status").className = bad ? "bad" : ""; }
function refresh() { $("build").disabled = !(ready && rom); }

async function sha1(bytes) {
  const d = await crypto.subtle.digest("SHA-1", bytes);
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

$("rom").addEventListener("change", async (ev) => {
  rom = null; refresh();
  const f = ev.target.files[0];
  if (!f) return;
  const bytes = new Uint8Array(await f.arrayBuffer());
  const which = bytes.length === 131088 ? KNOWN[await sha1(bytes.subarray(16))] : null;
  if (!which) {
    $("rominfo").textContent = "Not a clean Legend of Zelda (USA) ROM, PRG0 or PRG1.";
    $("rominfo").className = "bad";
    return;
  }
  rom = bytes;
  $("rominfo").textContent = `${which}: OK`;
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
const player = () => playerBoxes.filter((b) => b.checked).map((b) => b.dataset.player);
playerBoxes.forEach((b) => b.addEventListener("change", () => {
  try { localStorage.setItem(PLAYER_KEY, JSON.stringify(player())); } catch (e) { /* not remembered */ }
}));

// the flags: one letter per game option (its choice's place in the list), after the format letter "G". New options
// go at the end and new choices at the end of their list (never reordered), so old flags keep their meaning;
// missing letters are the defaults.
const FLAG_IDS = ["overworld", "markers", "dungeonset", "shrines", "items", "dungeons", "leveling", "woodsword", "start",
                  "enemies", "relics", "gambitomize", "majors", "candles", "mix", "ehp", "elv", "bhp", "blv", "elmode"];
const DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const FLAGS_KEY = "gambitomizer-flags";
function flagsOf() { return "G" + FLAG_IDS.map((id) => DIGITS[$(id).selectedIndex]).join(""); }
function applyFlags(text) {
  const f = text.trim().toUpperCase();
  if (!f.startsWith("G")) return false;
  const picks = FLAG_IDS.map((id, i) => {
    const c = f[i + 1];
    return c === undefined ? 0 : DIGITS.indexOf(c);
  });
  if (f.length > FLAG_IDS.length + 1 || picks.some((k, i) => k < 0 || k >= $(FLAG_IDS[i]).options.length)) return false;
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
}
$("gambitomize").addEventListener("change", majorsAllowed);
$("majors").addEventListener("change", majorsAllowed);
$("flags").addEventListener("input", () => {
  const ok = applyFlags($("flags").value);
  $("flags").classList.toggle("bad", !ok);
  if (ok) { try { localStorage.setItem(FLAGS_KEY, flagsOf()); } catch (e) { /* not remembered */ } }
});
$("flags").addEventListener("change", () => { if (applyFlags($("flags").value)) { showFlags(); majorsAllowed(); } });
$("copy-flags").addEventListener("click", async () => {
  showFlags();
  try { await navigator.clipboard.writeText($("flags").value); $("copy-flags").textContent = "Copied"; }
  catch (e) { $("flags").select(); $("copy-flags").textContent = "Select + copy"; }
  setTimeout(() => { $("copy-flags").textContent = "Copy"; }, 1500);
});
{
  const fromLink = new URLSearchParams(location.hash.slice(1)).get("flags");
  let saved = null;
  try { saved = localStorage.getItem(FLAGS_KEY); } catch (e) { /* none */ }
  if (!(fromLink && applyFlags(fromLink)) && saved) applyFlags(saved);
  showFlags();
  majorsAllowed();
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
                       ehp: $("ehp").value, elv: $("elv").value, bhp: $("bhp").value, blv: $("blv").value, elmode: $("elmode").value,
                       player: player() });
});

worker.onmessage = (ev) => {
  const m = ev.data;
  if (m.type === "status") status(m.text);
  else if (m.type === "ready") {
    ready = true; version = m.version;
    $("version").textContent = `Version ${version}`;
    status(rom ? "" : "Choose your ROM to start.");
    refresh();
  } else if (m.type === "error") { status(m.text, true); refresh(); }
  else if (m.type === "result") {
    const seed = $("seed").value.trim();
    const base = `Gambitomizer-${version}-${seed}`;
    last = { rom: m.rom, ips: m.ips, base };
    $("log").textContent = m.log;
    $("result").hidden = false;
    status("Done.");
    refresh();
  }
};
$("get-rom").addEventListener("click", () => last && download(last.rom, last.base + ".nes"));
$("get-ips").addEventListener("click", () => last && download(last.ips, last.base + ".ips"));
