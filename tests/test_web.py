"""python3 tests/test_web.py : needs GAMBIT_PRG0 and ZORA (the ZORA checkout's path, default ../zora). The build as
the page runs it: gambit/ and ZORA's zora/ unpacked side by side under one folder (/g, /g/zora/zora), only that
folder on the path and ZORA_PATH set (web/worker.js), every option on."""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (owner 2026-12-04) the instruction booklet is made again with every version: python3 manual/gen.py
_ver = open(os.path.join(ROOT, "gambit", "__init__.py")).read().split('VERSION = "')[1].split('"')[0]
assert f"ALPHA {_ver}<" in open(os.path.join(ROOT, "web", "manual", "index.html")).read(), \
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
