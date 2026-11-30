"""Lit les .tiles.txt du jeu : nom de tuile -> propriétés. Usage : python3 -I tiles.py <motif regex sur nom ou propriétés> [--props]"""
import os, re, sys, json
T = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media/tile_definitions")

def load():
    tiles = {}
    for fn in sorted(os.listdir(T)):
        if not fn.endswith(".tiles.txt"):
            continue
        cur = None; name = None; props = None
        for line in open(os.path.join(T, fn), encoding="utf-8", errors="replace"):
            s = line.strip()
            m = re.match(r"//\s*(\S+)$", s)
            if m:
                name = m.group(1); continue
            if s == "tile":
                props = {}; continue
            if props is not None and "=" in s:
                k, v = s.split("=", 1); props[k.strip()] = v.strip(); continue
            if s == "}" and props is not None:
                if name:
                    tiles.setdefault(name, {}).update(props)
                props = None; name = None
    return tiles

if __name__ == "__main__":
    tiles = load()
    pat = re.compile(sys.argv[1], re.I)
    show = "--props" in sys.argv
    for n, p in tiles.items():
        hay = n + " | " + (p.get("GroupName", "") + " " + p.get("CustomName", "")).strip() + " | container=" + p.get("container", "") + " | " + p.get("Material", "")
        if pat.search(hay):
            if show:
                print(n, json.dumps({k: v for k, v in p.items() if k != "_file"}, ensure_ascii=False))
            else:
                print(n, "|", p.get("GroupName", ""), p.get("CustomName", ""), "| container=" + p.get("container", "") if "container" in p else "")
