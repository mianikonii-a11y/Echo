import re
from pathlib import Path

BASE = Path(__file__).parent
html = (BASE / "index.html").read_text(encoding="utf-8")
html_ids = set(re.findall(r'id="([^"]+)"', html))
eng = (BASE / "js" / "engine.js").read_text(encoding="utf-8")
data = (BASE / "js" / "data.js").read_text(encoding="utf-8")
maps = (BASE / "js" / "maps.js").read_text(encoding="utf-8")

ref_ids = set(re.findall(r'\$\("([^"]+)"\)', eng)) | set(re.findall(r'getElementById\("([^"]+)"\)', eng))
missing_ids = sorted(ref_ids - html_ids)
print("Missing HTML IDs:", missing_ids)

for fn in ["audio.js", "data.js", "pixelArt.js", "maps.js", "engine.js"]:
    s = (BASE / "js" / fn).read_text(encoding="utf-8")
    # remove comments carefully (ignore // inside URLs — none exist)
    s2 = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s2 = re.sub(r"//[^\n]*", "", s2)
    s2 = re.sub(r'"(?:\\.|[^"\\])*"', '""', s2)
    s2 = re.sub(r"`(?:\\.|[^`\\])*`", '""', s2, flags=re.S)
    pairs = [("(", ")"), ("{", "}"), ("[", "]")]
    counts = {a + b: (s2.count(a), s2.count(b)) for a, b in pairs}
    ok = all(x == y for x, y in counts.values())
    print(f"  [{'OK' if ok else 'CHECK'}] {fn}: {counts}")

dlg_refs = set(re.findall(r'startDialogue\("([^"]+)"\)', eng))
dlg_refs |= set(re.findall(r'dialogue:\s*"([^"]+)"', maps))
dlg_defs = set(re.findall(r"^\s{4}([a-zA-Z0-9_]+):\s*\{", data, flags=re.M))
print("Missing dialogue trees:", sorted(dlg_refs - dlg_defs))

ev_refs = set(re.findall(r'event:\s*"([^"]+)"', data))
ev_handled = set(re.findall(r'ev === "([^"]+)"', eng))
print("Unhandled events:", sorted(ev_refs - ev_handled))

# Check every map teleport target exists
map_defs = set(re.findall(r"^\s{4}([a-zA-Z0-9_]+):\s*\{", maps, flags=re.M))
map_refs = set(re.findall(r'teleport\("([^"]+)"', eng))
print("Missing maps:", sorted(map_refs - map_defs))

# Check sprite/portrait IDs referenced in maps/data exist in pixelArt
art = (BASE / "js" / "pixelArt.js").read_text(encoding="utf-8")
npc_ids = set(re.findall(r'id:\s*"([A-Z][a-zA-Z]+)"', maps))
missing_portraits = [n for n in sorted(npc_ids) if f'"{n}"' not in art]
print("Missing portraits:", missing_portraits)

# Check internal DIALOGUES next: links
m = data.split("const DIALOGUES = {")[1].split("window.ECHO_DATA")[0]
trees = re.split(r"\n    ([a-zA-Z0-9_]+): \{", m)
bad_links = []
for i in range(1, len(trees), 2):
    tname, tbody = trees[i], trees[i + 1]
    nodes = set(re.findall(r"\n      ([a-zA-Z0-9_]+): \{", tbody))
    refs = set(re.findall(r'next:\s*"([^"]+)"', tbody))
    miss = sorted(refs - nodes)
    if miss:
        bad_links.append((tname, miss))
print("Broken internal dialogue links:", bad_links)

