#!/usr/bin/env python3
"""Knox Visitor 0.2.0 : vérifie, sur la carte vanilla du jeu installé, que les 9 endroits du site passent le contrôle
« endroit libre » que fait le mod au début d'une partie (KV_Site.lua, Site.spotProblem) : aucune pièce de bâtiment
dans le carré centre ± Site.FREE_ROOM_R (rectangles des pièces des .lotheader).
En jeu, le mod lit les mêmes données dans IsoMetaGrid (countRoomsIntersecting) : un mod de carte qui remplace la
cellule d'un endroit par une ville, un fort ou un magasin y met des pièces : l'endroit est alors écarté. Ce script
prouve que la carte vanilla, elle, n'écarte aucun des 9 endroits (pas de faux positif), et donne la marge : la pièce
la plus proche de chaque endroit. (Les zones de objects.lua ne servent pas : en 42.22.2, metazoneHandler.lua
n'enregistre pas les types Forest, DeepForest, TownZone, Farm, FarmLand, TrailerPark, Nav ni Vegitation.)

    python3 -I -B dev/cartes/verif_endroits.py [<dossier media du jeu>] [<dossier media du mod>]

Python standard seulement. Lit les fichiers du jeu sans rien écrire.
"""
import os, re, struct, sys

GAME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media")
MOD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                                         "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
MAP = os.path.join(GAME, "maps", "Muldraugh, KY")
CELL = 256


def lua_site():
    """Lit dans KV_Site.lua les endroits et le rayon du contrôle (une seule source de vérité)."""
    src = open(os.path.join(MOD, "lua", "shared", "KnoxVisitor", "KV_Site.lua"), encoding="utf-8").read()
    spots = [(m.group(1), int(m.group(2)), int(m.group(3)))
             for m in re.finditer(r'\{ id = "(\w)", x = (\d+),\s*y = (\d+)', src)]
    room_r = int(re.search(r"Site\.FREE_ROOM_R = (\d+)", src).group(1))
    return spots, room_r


def rooms_of_cell(cx, cy):
    """Rectangles des pièces d'une cellule (format de IsoMetaGrid$MetaGridLoaderThread.loadCell, 42.22.2)."""
    path = os.path.join(MAP, "%d_%d.lotheader" % (cx, cy))
    if not os.path.exists(path):
        return []
    data = open(path, "rb").read()
    p = 4 if data[:4] == b"LOTH" else 0

    def i32():
        nonlocal p
        v = struct.unpack_from("<i", data, p)[0]; p += 4
        return v
    version = i32()
    for _ in range(i32()):
        p = data.index(b"\n", p) + 1
    if version == 0:
        p += 1
    i32(); i32()
    if version == 0:
        i32()
    else:
        i32(); i32()
    out = []
    for _ in range(i32()):
        e = data.index(b"\n", p); name = data[p:e].decode("utf-8", "replace").strip(); p = e + 1
        level, nr = i32(), i32()
        for i in range(nr):
            x, y, w, h = struct.unpack_from("<iiii", data, p + 16 * i)
            out.append((name, level, cx * CELL + x, cy * CELL + y, w, h))
        p += 16 * nr
        p += 4 + 12 * i32()
    return out


def gap(ax0, ay0, ax1, ay1, bx0, by0, bx1, by1):
    """Distance (cases, de bord à bord) entre deux rectangles [x0, x1) ; 0 s'ils se touchent."""
    dx = max(bx0 - ax1, ax0 - bx1, 0)
    dy = max(by0 - ay1, ay0 - by1, 0)
    return max(dx, dy)


def main():
    spots, room_r = lua_site()
    print("Contrôle : aucune pièce à ± %d cases du centre" % room_r)
    bad = 0
    for sid, x, y in spots:
        cells = {((x + dx) // CELL, (y + dy) // CELL) for dx in (-300, 0, 300) for dy in (-300, 0, 300)}
        rooms = [r for c in cells for r in rooms_of_cell(*c)]
        bx0, by0, bx1, by1 = x - room_r, y - room_r, x + room_r + 1, y + room_r + 1
        hit = [r for r in rooms if gap(bx0, by0, bx1, by1, r[2], r[3], r[2] + r[4], r[3] + r[5]) == 0]
        near = min(((gap(x, y, x + 1, y + 1, r[2], r[3], r[2] + r[4], r[3] + r[5]), r[0]) for r in rooms),
                   default=(None, ""))
        ok = not hit
        bad += 0 if ok else 1
        print("%s (%d, %d) : %s — pièces dans le carré : %d ; la plus proche du centre à %s cases (%s)"
              % (sid, x, y, "libre" if ok else "ÉCARTÉ", len(hit), near[0], near[1]))
    print("ALL OK" if bad == 0 else "%d endroit(s) écarté(s) sur la carte vanilla : faux positif" % bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
