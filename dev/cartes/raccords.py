#!/usr/bin/env python3
"""Knox Visitor 0.4.0 : la carte vanilla autour du raccord de la piste du site sur la route existante (premier point de
Site.ROUTES[endroit][taille].road, KV_SiteRoutes.lua), là où le mod pose le barrage de police (KV_SiteRoadblock.lua).

Écrit dev/cartes/raccords_carte.lua : pour chaque raccord, un carré de 2 x R + 1 cases autour de lui, une lettre par
case (étage 0), lu dans les fichiers de la carte du jeu (.lotheader : noms des tuiles ; .lotpack : tuiles de chaque
case, format de IsoLot.load / CellLoader, 42.22.2) :
  R = route goudronnée (une tuile blends_street_*), D = terre de la carte (sol blends_natural_01_64 à _79 : chemins de
  terre, comme celui de l'endroit I), W = eau (blends_natural_02_*), B = objet qui bloque (mur, clôture, meuble,
  panneau, ligne de la route...), T = arbre (enlevé par le site), . = sol naturel (herbe), ? = autre sol, espace = pas
  de case.
Le banc (dev/test_site.lua, scénario « barrage ») relit ce fichier : aucun morceau du barrage sur R ou D (la route
existante), ni sur W ou B, aux 9 endroits et 3 tailles.

    python3 -I -B dev/cartes/raccords.py [--verifier] [<dossier media du jeu>] [<dossier media du mod>]

--verifier : ne réécrit rien, compare le fichier à la carte du jeu installé (sortie 1 s'il n'est plus à jour).
Python standard seulement. Lit les fichiers du jeu sans les modifier.
"""
import os, re, struct, sys

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
CHECK = "--verifier" in sys.argv[1:]
GAME = ARGS[0] if len(ARGS) > 0 else os.path.expanduser(
    "~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media")
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = ARGS[1] if len(ARGS) > 1 else os.path.join(HERE, "..", "..", "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
MAP = os.path.join(GAME, "maps", "Muldraugh, KY")
OUT = os.path.join(HERE, "raccords_carte.lua")
CELL = 256
R = 12
TREES = ("vegetation_trees", "jumbo_tree", "e_")
SOFT = ("vegetation_foliage", "vegetation_groundcover", "blends_grassoverlays", "d_plants", "d_generic", "f_bushes",
        "d_floorleaves", "boulders", "crafting_ore")


def junctions():
    """Les raccords : { (x, y) : [« endroit taille », ...] }, lus dans KV_SiteRoutes.lua."""
    src = open(os.path.join(MOD, "lua", "shared", "KnoxVisitor", "KV_SiteRoutes.lua"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'\n    (\w) = \{ free = \d+, street = "[^"]*",(.*?)\n    \},', src, re.S):
        for sm in re.finditer(r'(\w) = \{ x = \d+, y = \d+, side = "\w", road = \{ \{ (\d+), (\d+) \}', m.group(2)):
            out.setdefault((int(sm.group(2)), int(sm.group(3))), []).append(m.group(1) + sm.group(1))
    return out


def tile_names(cx, cy):
    """Noms des tuiles d'une cellule, et ses niveaux (.lotheader, IsoMetaGrid$MetaGridLoaderThread.loadCell)."""
    data = open(os.path.join(MAP, "%d_%d.lotheader" % (cx, cy)), "rb").read()
    p = 4 if data[:4] == b"LOTH" else 0
    version = struct.unpack_from("<i", data, p)[0]; p += 4
    n = struct.unpack_from("<i", data, p)[0]; p += 4
    names = []
    for _ in range(n):
        e = data.index(b"\n", p)
        names.append(data[p:e].decode("utf-8", "replace").strip()); p = e + 1
    if version == 0:
        p += 1
    p += 8
    if version == 0:
        mn, mx = 0, struct.unpack_from("<i", data, p)[0] - 1
    else:
        mn, mx = struct.unpack_from("<ii", data, p)
    return names, mn, mx


CACHE = {}


def cell_squares(cx, cy):
    """Tuiles de l'étage 0 de chaque case d'une cellule (.lotpack : IsoLot.load, 42.22.2)."""
    if (cx, cy) in CACHE:
        return CACHE[(cx, cy)]
    out = {}
    path = os.path.join(MAP, "world_%d_%d.lotpack" % (cx, cy))
    if not os.path.exists(path):
        CACHE[(cx, cy)] = out
        return out
    names, mn, mx = tile_names(cx, cy)
    d = open(path, "rb").read()
    ri = lambda o: struct.unpack_from("<i", d, o)[0]
    for ix in range(32):
        for iy in range(32):
            p = ri(12 + (ix * 32 + iy) * 8)
            skip = 0
            for z in range(mn, mx + 1):
                for x in range(8):
                    for y in range(8):
                        if skip > 0:
                            skip -= 1
                            continue
                        c = ri(p); p += 4
                        if c == -1:
                            skip = ri(p); p += 4
                            if skip > 0:
                                skip -= 1
                            continue
                        if c > 1:
                            p += 4  # pièce
                            if z == 0:
                                out[(cx * CELL + ix * 8 + x, cy * CELL + iy * 8 + y)] = [names[ri(p + 4 * k)] for k in range(c - 1)]
                            p += 4 * (c - 1)
    CACHE[(cx, cy)] = out
    return out


def letter(tiles):
    if not tiles:
        return " "
    if any(t.startswith("blends_street") for t in tiles):
        return "R"
    floor = tiles[0]
    ch = "?"
    if floor.startswith("blends_natural_02"):
        return "W"
    if floor.startswith("blends_natural_01_"):
        n = int(floor.rsplit("_", 1)[1])
        ch = "D" if 64 <= n <= 79 else "."
    for t in tiles[1:]:
        if t.startswith("blends_natural") or t.startswith(SOFT):
            continue
        if t.startswith(TREES):
            ch = "T" if ch in ".D" else ch
        else:
            return "B"
    return ch


def snapshot():
    out = []
    for (jx, jy), tags in sorted(junctions().items()):
        rows = []
        for y in range(jy - R, jy + R + 1):
            row = ""
            for x in range(jx - R, jx + R + 1):
                row += letter(cell_squares(x // CELL, y // CELL).get((x, y)))
            rows.append(row)
        out.append((jx, jy, sorted(tags), rows))
    return out


def lua_text(snap):
    lines = ["-- Knox Visitor 0.4.0 : la carte vanilla (42.22.2) autour des raccords de la piste du site sur la route existante.",
             "-- FICHIER GÉNÉRÉ par dev/cartes/raccords.py (lettres : voir ce script) ; relu par dev/test_site.lua.",
             "return {", "    R = %d," % R, "    junctions = {"]
    for jx, jy, tags, rows in snap:
        lines.append('        ["%d,%d"] = { x = %d, y = %d, spots = "%s", rows = {' % (jx, jy, jx, jy, " ".join(tags)))
        for r in rows:
            lines.append('            "%s",' % r)
        lines.append("        } },")
    lines += ["    },", "}", ""]
    return "\n".join(lines)


def main():
    if not os.path.isdir(MAP):
        print("carte du jeu absente : %s" % MAP)
        sys.exit(2)
    text = lua_text(snapshot())
    if CHECK:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        same = old == text
        print("raccords : %s" % ("à jour avec la carte du jeu" if same else "PAS à jour : relancer dev/cartes/raccords.py"))
        sys.exit(0 if same else 1)
    open(OUT, "w", encoding="utf-8").write(text)
    print("écrit %s (%d raccords)" % (OUT, text.count("spots =")))


if __name__ == "__main__":
    main()
