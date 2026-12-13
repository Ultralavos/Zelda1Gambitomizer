"""The Windows tracker app's data (desktop/GambitTracker/Data.g.cs) from the web tracker's: the relics (names,
prices, tiers, effects, needs), the dungeon nicknames and the overworlds' entrance screens (owdata.js). Run it after
changing either; tests/test_web.py checks the app's copy is up to date.

    python3 scripts/gen_tracker_app_data.py [--check]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "desktop", "GambitTracker", "Data.g.cs")


def _arr(src, name):
    m = re.search(r"const %s = (\[.*?\]);" % name, src, re.S)
    return json.loads(m.group(1))


def cs_str(v):
    return "null" if v is None else json.dumps(v, ensure_ascii=False)


def make() -> str:
    tj = open(os.path.join(ROOT, "web", "tracker", "tracker.js"), encoding="utf-8").read()
    ow = open(os.path.join(ROOT, "web", "tracker", "owdata.js"), encoding="utf-8").read()
    owd = json.loads(re.search(r"const OWDATA = (\{.*\});", ow, re.S).group(1))
    out = ["// Made by scripts/gen_tracker_app_data.py from web/tracker (tracker.js, owdata.js): don't edit.",
           "using System.Collections.Generic;", "", "namespace GambitTracker", "{",
           "    static partial class Data", "    {"]
    for name, cs, kind in (("UPGRADES", "RelicNames", "string"), ("PRICE", "RelicPrices", "int"),
                           ("RTIER", "RelicTiers", "int"), ("REFFECT", "RelicEffects", "string"),
                           ("NEEDS_", "RelicNeeds", "string"), ("NICKNAMES", "Nicknames", "string")):
        vals = _arr(tj, name)
        body = ", ".join(cs_str(v) if kind == "string" else str(v) for v in vals)
        out.append(f"        public static readonly {kind}[] {cs} = {{ {body} }};")
    out.append("        public static readonly Dictionary<string, OwInfo> Overworlds = new Dictionary<string, OwInfo>")
    out.append("        {")
    for mode, v in owd.items():
        acc = ", ".join('{ "%s", new int[] { %s } }' % (k, ", ".join(map(str, sorted(v["access"][k]))))
                        for k in sorted(v["access"]))
        out.append('            { "%s", new OwInfo(new int[] { %s }, new int[] { %s }, new Dictionary<string, int[]> { %s }) },'
                   % (mode, ", ".join(map(str, v["ents"])), ", ".join(map(str, v.get("armos", []))), acc))
    out += ["        };", "    }", "}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    text = make()
    if "--check" in sys.argv:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != text:
            sys.exit("desktop/GambitTracker/Data.g.cs is out of date: run scripts/gen_tracker_app_data.py")
        print("app data ok")
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        open(OUT, "w", encoding="utf-8", newline="\n").write(text)
        print("wrote", OUT)
