"""Pack the build for the page: web/gambit-build.zip holds gambit/ (the build and its data) and zora/ (the ZORA
package the dungeon shuffle reads and writes levels with). Usage: python3 scripts/package_build.py PATH_TO_ZORA"""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
zora = sys.argv[1]
out = os.path.join(ROOT, "web", "gambit-build.zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for base, arc in ((os.path.join(ROOT, "gambit"), "gambit"), (os.path.join(zora, "zora"), "zora/zora")):
        for d, _, files in os.walk(base):
            if "__pycache__" in d:
                continue
            for f in files:
                if f.endswith(".pyc"):
                    continue
                p = os.path.join(d, f)
                z.write(p, os.path.join(arc, os.path.relpath(p, base)))
print(out, os.path.getsize(out), "bytes")
