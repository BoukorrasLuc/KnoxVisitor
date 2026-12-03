#!/usr/bin/env python3
"""Knox Visitor 0.5.0 : les places possibles du copilote de WHIPPOORWILL 2 (la balise sur 243,0 MHz), autour des 9
endroits du site, lues dans les fichiers de la carte vanilla du jeu installé (42.22.2).

Écrit mod/.../lua/server/KnoxVisitor/KV_BeaconSpots.lua : pour chaque endroit (A à I), jusqu'à 8 points, chacun le
centre d'une fenêtre de 13 x 13 cases où le serveur cherche, au chargement, la case qui recevra la voile, la trousse
et la balise (server/KnoxVisitor/KV_BeaconServer.lua, même méthode que le pilote). Le serveur en prend un par monde,
selon le nombre du monde (graine) : le même à chaque chargement.

Un point est gardé si (carte vanilla) :
  - il est à 250 à 500 cases du centre du site, pour les trois tailles (KV_SiteRoutes.lua, D se déplace en M et L) ;
  - sa fenêtre de 13 x 13 cases (étage 0, .lotpack : IsoLot.load) n'a ni route (R), ni chemin de terre (D), ni eau (W),
    ni sol autre que naturel (?), ni case vide ; aucun objet qui bloque (B : mur, clôture, meuble...) à moins de
    9 cases du centre ; au moins 60 % de sol naturel libre (.) dans la fenêtre, et le centre en est ;
  - aucune pièce de bâtiment (.lotheader) à moins de 60 cases (Site.FREE_ROOM_R, comme les endroits du site) ;
  - zones de la carte (objects.lua) : le centre dans une forêt (Forest, DeepForest : « bois ») ou, à défaut, dans une
    zone d'herbe (Vegitation, FarmLand : « herbe ») ; aucune zone de ville, de route, de ferme, de camping, d'histoire
    du jeu, de parking, d'eau... à moins de 20 cases (liste BAD_ZONES) ;
  - sa fenêtre ne touche aucune cellule d'un mod de carte B42 connu (dev/cartes/mods_de_carte.py, listes M et M2,
    grille de 256 cases ; les listes B41, en cellules de 300 cases, ne comptent pas), sauf les mods qui recouvrent
    l'endroit lui-même (avec eux, le site n'est pas à cet endroit : Site.spotProblem) ; en jeu, le serveur écarte
    aussi un point qui a des pièces de bâtiment autour de lui (mod de carte inconnu).
Parmi les points gardés, les « bois » d'abord, puis le plus de sol libre ; au plus 8, écartés d'au moins 40 degrés
autour du site (20 si besoin).

    python3 -I -B dev/cartes/balise.py [--verifier]

--verifier : ne réécrit rien, compare le fichier à la carte du jeu installé (sortie 1 s'il n'est plus à jour).
Python standard seulement. Lit les fichiers du jeu sans les modifier.
"""
import importlib.util, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = "--verifier" in sys.argv[1:]
MOD = os.path.join(HERE, "..", "..", "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
OUT = os.path.join(MOD, "lua", "server", "KnoxVisitor", "KV_BeaconSpots.lua")


def load(name):
    """Charge un outil voisin (raccords.py, verif_endroits.py) sans ses arguments de la ligne de commande."""
    saved = sys.argv
    sys.argv = [saved[0]]
    try:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


RAC = load("raccords")          # cell_squares, letter (tuiles de l'étage 0)
VER = load("verif_endroits")    # rooms_of_cell (pièces des .lotheader)
CELL = 256
DMIN, DMAX = 250, 500           # distance au centre du site (chaque taille)
RINGS = list(range(270, 481, 30))
ANGLE_STEP = 5
HALF = 6                        # fenêtre de 13 x 13 cases (P.ZONE_HALF du pilote)
BLOCK_R = 9                     # aucun objet qui bloque à moins de 9 cases du centre
FREE_MIN = 0.60                 # part de sol naturel libre dans la fenêtre
ROOM_R = 60                     # aucune pièce de bâtiment à moins de 60 cases
ZONE_R = 20                     # aucune zone de BAD_ZONES à moins de 20 cases
PER_SITE = 8
WOODS = ("Forest", "DeepForest")
GRASS = ("Vegitation", "FarmLand")
BAD_ZONES = ("TownZone", "Nav", "Farm", "TrailerPark", "Ranch", "ParkingStall", "ZoneStory", "WaterFlow", "WaterZone",
             "SpawnPoint", "LootZone", "Basement", "Mannequin", "RoomTone")


def site_centres():
    """{ endroit : [(x, y) des tailles S, M, L] } lus dans KV_SiteRoutes.lua."""
    src = open(os.path.join(MOD, "lua", "shared", "KnoxVisitor", "KV_SiteRoutes.lua"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'\n    (\w) = \{ free = \d+, street = "[^"]*",(.*?)\n    \},', src, re.S):
        out[m.group(1)] = [(int(a), int(b)) for a, b in
                           re.findall(r'\w = \{ x = (\d+), y = (\d+), side', m.group(2))]
    return out


def base_spots():
    """[(endroit, x, y)] de Site.SPOTS (KV_Site.lua)."""
    return VER.lua_site()[0]


def map_mods():
    """{ ID du mod : [rectangles [x0, x1] x [y0, y1] (cases) de ses cellules] } des mods de carte B42 connus
    (mods_de_carte.py, listes M et M2 ; grille de 256 cases : les listes B41, en cellules de 300 cases, ne comptent
    pas)."""
    src = open(os.path.join(HERE, "mods_de_carte.py"), encoding="utf-8").read()
    head = src.split("\ndef rect")[0]
    m2 = re.search(r"\nM2 = \[.*?\n\]\n", src, re.S).group(0)
    ns = {"math": math, "sys": sys}
    exec(head + m2, ns)
    out = {}
    for _name, mid, g, cells, _note in ns["M"] + ns["M2"]:
        if g != CELL:
            continue
        for cx, cy in cells:
            out.setdefault(mid, []).append((cx * g, cx * g + g - 1, cy * g, cy * g + g - 1))
    return out


def mod_rects_for(mods, bx, by):
    """Les cellules à éviter autour d'un endroit : celles des mods qui ne recouvrent pas l'endroit lui-même (avec un
    mod qui le recouvre, le site n'y est pas construit : Site.spotProblem ; KV_BeaconServer.lua revérifie les pièces
    de chaque point en jeu)."""
    out = []
    for rects in mods.values():
        if any(x0 <= bx <= x1 and y0 <= by <= y1 for x0, x1, y0, y1 in rects):
            continue
        out.extend(rects)
    return out


def parse_zones():
    """Zones de objects.lua : (type, x0, y0, x1, y1, forme, points, demi-largeur)."""
    src = open(os.path.join(RAC.MAP, "objects.lua"), encoding="utf-8", errors="replace").read()
    out = []
    for line in src.splitlines():
        m = re.match(r'\s*\{ name = "[^"]*", type = "(\w*)", (.*)\},?\s*$', line)
        if not m:
            continue
        t, rest = m.group(1), m.group(2)
        r = re.match(r'x = (-?\d+), y = (-?\d+), z = (-?\d+), width = (\d+), height = (\d+)', rest)
        if r:
            x, y, z, w, h = (int(v) for v in r.groups())
            if z == 0:
                out.append((t, x, y, x + w - 1, y + h - 1, "rect", None, 0))
            continue
        g = re.search(r'z = (-?\d+), geometry = "(\w+)"', rest)
        p = re.search(r'points = \{([^}]*)\}', rest)
        if not g or not p or int(g.group(1)) != 0:
            continue
        nums = [int(v) for v in p.group(1).replace(" ", "").split(",") if v]
        pts = list(zip(nums[0::2], nums[1::2]))
        if not pts:
            continue
        lw = re.search(r'lineWidth = (\d+)', rest)
        half = (int(lw.group(1)) / 2.0) if lw else 1.0
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        out.append((t, min(xs), min(ys), max(xs), max(ys), g.group(2), pts, half))
    return out


def in_poly(pts, x, y):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def zone_has(z, x, y):
    t, x0, y0, x1, y1, kind, pts, half = z
    if kind == "rect":
        return x0 <= x <= x1 and y0 <= y <= y1
    if kind == "polygon":
        return in_poly(pts, x + 0.5, y + 0.5)
    for i in range(len(pts) - 1):
        if seg_dist(x + 0.5, y + 0.5, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) <= half + 0.5:
            return True
    return False


def zones_near(zones, x, y, r):
    return [z for z in zones if z[1] - r <= x <= z[3] + r and z[2] - r <= y <= z[4] + r]


def letters(cx, cy, half):
    rows = []
    for y in range(cy - half, cy + half + 1):
        row = ""
        for x in range(cx - half, cx + half + 1):
            row += RAC.letter(RAC.cell_squares(x // CELL, y // CELL).get((x, y)))
        rows.append(row)
    return rows


ROOMS = {}


def rooms_near(x, y, r):
    cells = {((x + dx) // CELL, (y + dy) // CELL) for dx in (-r, 0, r) for dy in (-r, 0, r)}
    hits = 0
    for c in cells:
        if c not in ROOMS:
            ROOMS[c] = VER.rooms_of_cell(*c)
        for rm in ROOMS[c]:
            if VER.gap(x - r, y - r, x + r + 1, y + r + 1, rm[2], rm[3], rm[2] + rm[4], rm[3] + rm[5]) == 0:
                hits += 1
    return hits


def check_point(x, y, centres, zones, mods):
    """None si le point convient ; sinon la raison. Rend aussi (genre, part de sol libre)."""
    for cx, cy in centres:
        d = math.hypot(x - cx, y - cy)
        if d < DMIN or d > DMAX:
            return "distance", None
    for x0, x1, y0, y1 in mods:
        if x + HALF >= x0 and x - HALF <= x1 and y + HALF >= y0 and y - HALF <= y1:
            return "map mod", None
    rows = letters(x, y, BLOCK_R)
    win = [r[BLOCK_R - HALF:BLOCK_R + HALF + 1] for r in rows[BLOCK_R - HALF:BLOCK_R + HALF + 1]]
    flat = "".join(win)
    if any(ch in flat for ch in "RDW? "):
        return "window ground", None
    if "B" in "".join(rows):
        return "blocking object", None
    if win[HALF][HALF] != ".":
        return "centre", None
    free = flat.count(".") / float(len(flat))
    if free < FREE_MIN:
        return "free", None
    near = zones_near(zones, x, y, ZONE_R)
    for z in near:
        if z[0] in BAD_ZONES:
            for sx in range(x - ZONE_R, x + ZONE_R + 1, 4):
                for sy in range(y - ZONE_R, y + ZONE_R + 1, 4):
                    if zone_has(z, sx, sy):
                        return "zone " + z[0], None
    kind = None
    for z in near:
        if zone_has(z, x, y):
            if z[0] in WOODS:
                kind = "woods"
            elif z[0] in GRASS and kind is None:
                kind = "grass"
    if kind is None:
        return "not woods or grass", None
    if rooms_near(x, y, ROOM_R) > 0:
        return "rooms", None
    return None, (kind, free)


def pick(cands):
    """Au plus PER_SITE points, les bois d'abord, puis le plus libre, écartés d'au moins 40 (puis 20) degrés."""
    cands = sorted(cands, key=lambda c: (c["kind"] != "woods", -round(c["free"], 3), c["a"], c["d"]))
    chosen = []
    for sep in (40, 20):
        for c in cands:
            if len(chosen) >= PER_SITE:
                break
            if c in chosen:
                continue
            if all(min(abs(c["a"] - o["a"]), 360 - abs(c["a"] - o["a"])) >= sep for o in chosen):
                chosen.append(c)
    return sorted(chosen, key=lambda c: c["a"])


def compute():
    centres = site_centres()
    zones = parse_zones()
    mods = map_mods()
    result = []
    for sid, bx, by in base_spots():
        local = zones_near(zones, bx, by, DMAX + ZONE_R + 10)
        avoid = mod_rects_for(mods, bx, by)
        cands, why = [], {}
        for d in RINGS:
            for a in range(0, 360, ANGLE_STEP):
                x = int(round(bx + d * math.cos(math.radians(a))))
                y = int(round(by + d * math.sin(math.radians(a))))
                bad, info = check_point(x, y, centres[sid], local, avoid)
                if bad:
                    why[bad] = why.get(bad, 0) + 1
                else:
                    cands.append({"x": x, "y": y, "d": d, "a": a, "kind": info[0], "free": info[1]})
        result.append((sid, bx, by, pick(cands), len(cands), why))
    return result


def lua_text(result):
    lines = [
        "-- Knox Visitor 0.5.0 : les places possibles du copilote de WHIPPOORWILL 2 (la balise sur 243,0 MHz), pour chacun",
        "-- des 9 endroits du site. FICHIER GÉNÉRÉ par dev/cartes/balise.py (carte vanilla du jeu 42.22.2 : .lotpack,",
        "-- .lotheader, objects.lua ; règles : voir ce script) ; ne pas modifier à la main. Lu par",
        "-- server/KnoxVisitor/KV_BeaconServer.lua (B.candidates) et par dev/test_balise.lua.",
        "--   x, y = centre de la fenêtre de 13 x 13 cases ; d = distance au centre de base de l'endroit (Site.SPOTS) ;",
        "--   a = direction en degrés (0 = est, 90 = sud) ; kind = woods (forêt) ou grass (herbe) ; free = part de sol libre.",
        "",
        "KnoxVisitor = KnoxVisitor or {}",
        "",
        "KnoxVisitor.BeaconSpots = {",
    ]
    for sid, bx, by, chosen, n, why in result:
        lines.append("    %s = {   -- %d points possibles sur la carte vanilla" % (sid, n))
        for c in chosen:
            lines.append('        { x = %d, y = %d, d = %d, a = %d, kind = "%s", free = %.2f },'
                         % (c["x"], c["y"], c["d"], c["a"], c["kind"], c["free"]))
        lines.append("    },")
    lines += ["}", ""]
    return "\n".join(lines)


def main():
    if not os.path.isdir(RAC.MAP):
        print("carte du jeu absente : %s" % RAC.MAP)
        sys.exit(2)
    result = compute()
    for sid, bx, by, chosen, n, why in result:
        reasons = ", ".join("%s %d" % (k, v) for k, v in sorted(why.items(), key=lambda kv: -kv[1]))
        print("%s (%d, %d) : %d points gardés sur %d (%s) ; écartés : %s"
              % (sid, bx, by, len(chosen), n, " ".join(c["kind"][0] for c in chosen), reasons))
    text = lua_text(result)
    if CHECK:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        same = old == text
        print("balise : %s" % ("à jour avec la carte du jeu" if same else "PAS à jour : relancer dev/cartes/balise.py"))
        sys.exit(0 if same else 1)
    if any(len(r[3]) == 0 for r in result):
        print("ERREUR : un endroit sans aucun point")
        sys.exit(1)
    open(OUT, "w", encoding="utf-8").write(text)
    print("écrit %s" % os.path.relpath(OUT))


if __name__ == "__main__":
    main()
