"""python3 tests/test_web.py : needs GAMBIT_PRG0 and ZORA (the ZORA checkout's path, default ../zora). The build as
the page runs it: gambit/ and ZORA's zora/ unpacked side by side under one folder (/g, /g/zora/zora), only that
folder on the path and ZORA_PATH set (web/worker.js), every option on."""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (owner 2026-12-04) the instruction booklet is made again with every version: python3 manual/gen.py
_ver = open(os.path.join(ROOT, "gambit", "__init__.py")).read().split('VERSION = "')[1].split('"')[0]
assert f"BETA {_ver}<" in open(os.path.join(ROOT, "web", "manual", "index.html")).read(), \
    "web/manual is out of date: run python3 manual/gen.py (and add a page for anything new)"
ZORA = os.environ.get("ZORA", os.path.join(os.path.dirname(ROOT), "zora"))
with tempfile.TemporaryDirectory() as g:
    shutil.copytree(os.path.join(ROOT, "gambit"), os.path.join(g, "gambit"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(ZORA, "zora"), os.path.join(g, "zora", "zora"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    code = f"""
import os, sys
os.environ["ZORA_PATH"] = {os.path.join(g, "zora")!r}
sys.path = [{g!r}] + [p for p in sys.path if p not in ("", ".") and "site-packages" in p or p.endswith(".zip")
                      or "lib/python" in p]
from gambit.build import build
src = open({os.environ["GAMBIT_PRG0"]!r}, "rb").read()
for k, ow in enumerate(("gambit", "1q", "2q", "chaos")):
    build(src, ow, "have", k, "all", "on", ("selectswap",), woodsword=True, start="wood", dungeonset=("1q", "2q",
          "shapes", "2q")[k], shrines=True, items=True, enemies=True, mix="on")
build(src, "1q", "random", 7, "random", "random", (), woodsword="random", start="random", dungeonset="random",
      shrines="random", items="random", enemies="random", relics="random", mix="random")   # (the page's Random choices)
build(src, "gambit", "none", 8, "vanilla", "off", (), woodsword="off", start="normal", dungeonset="1q",
      shrines="off", items="off", enemies="off", relics="off", gambitomize="off")
build(src, "2q", "none", 9, "own", "on", (), shrines="on", relics="on", gambitomize="random")
build(src, "gambit", "none", 9, "all", "off", (), gambitomize="off", majors="random")
import zora
assert all(p.startswith({g!r}) for p in zora.__path__), zora.__path__
print("ok")
"""
    r = subprocess.run([sys.executable, "-I", "-c", code], cwd=g, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip().endswith("ok"), r.stderr[-2000:]
print("web layout ok")

# (0.233) the worker's Python glue as the page runs it: the JS template literal's text (its escapes made, as the
# browser makes them: 0.232's "\n" in a Python string broke the page's load), compiled and run_build called
import re, shutil, tempfile
js = open(os.path.join(ROOT, "web", "worker.js")).read()
raw = re.search(r"const GLUE = `(.*?)`;", js, re.S).group(1)
assert "${" not in raw
glue = re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "\\": "\\", "`": "`", "$": "$"}.get(m.group(1), m.group(1)), raw)
compile(glue, "worker.js GLUE", "exec")
with tempfile.TemporaryDirectory() as g:
    shutil.copytree(os.path.join(ROOT, "gambit"), os.path.join(g, "gambit"))
    shutil.copytree(os.path.dirname(__import__("zora").__file__), os.path.join(g, "zora", "zora"))
    glue = glue.replace('"/g/zora"', repr(os.path.join(g, "zora"))).replace('"/g"', repr(g))
    code = glue + f"""
out, ips, log, icons, spoiler = run_build(open({os.environ['GAMBIT_PRG0']!r}, "rb").read(), "gambit", "none", "vanilla", "on", "1", [])
assert len(icons) == 4 and log.splitlines()[-1].startswith("File code: ")
print("ok")
"""
    r = subprocess.run([sys.executable, "-I", "-c", code], cwd=g, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip().endswith("ok"), r.stderr[-2000:]
print("worker glue ok")

# (owner 2026-12-08) the tracker's relic lists (names, effects, tiers) one each per relic, in the catalog's order
import json, re
sys.path.insert(0, ROOT)
import gambit.relics as RL
_js = open(os.path.join(ROOT, "web", "tracker", "tracker.js")).read()
_ups = json.loads(re.search(r"const UPGRADES = (\[.*?\]);", _js).group(1))
_eff = json.loads(re.search(r"const REFFECT = (\[.*?\]);", _js).group(1))
_tier = json.loads(re.search(r"const RTIER = (\[.*?\]);", _js).group(1))
assert _ups == [RL.NAMES[n] for n in RL.CATALOG], "tracker.js UPGRADES out of step with gambit.relics"
assert len(_eff) == len(RL.CATALOG), "tracker.js REFFECT: one per relic"
assert _tier == [c[0] - 1 for c in RL.CATALOG.values()], "tracker.js RTIER out of step with the tiers"
_price = json.loads(re.search(r"const PRICE = (\[.*?\]);", _js).group(1))     # (owner 2026-12-08: two were missing)
assert _price == [c[1] for c in RL.CATALOG.values()], "tracker.js PRICE out of step with the base prices"
for i in range(len(RL.CATALOG)):
    assert os.path.exists(os.path.join(ROOT, "web", "tracker", "img", f"rel_{i:02d}.png")), f"rel_{i:02d}.png missing"
print("tracker relics ok")

# (owner 2026-12-13) the Windows tracker app's data (desktop/GambitTracker/Data.g.cs) made from the web tracker's
import subprocess, sys
_r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "gen_tracker_app_data.py"), "--check"], capture_output=True, text=True)
assert _r.returncode == 0, _r.stderr or _r.stdout
print("tracker app data ok")
