#!/usr/bin/env python3
"""Knox Visitor 0.1 : images du README (docs/images/), affiche, icône et aperçu du mod. Python standard seulement.

    python3 -I -B images_readme.py <dépôt> <dossier de sortie> [cible ...] [--ss=2] [--lang=en]

Cibles (sans cible : toutes, sauf cratere et soucoupe) :
  cratere  -> rendu_cratere.png : moitié A sous la bâche + débris dans le cratère (sources dev/soucoupe/sources/) ;
              0.2.0 : cette image est faite par Blender (dev/blender/soucoupe.py -- rendus), comme rendu_soucoupe.png ;
              la cible reste pour comparer avec le moteur maison
  soucoupe -> rendu_soucoupe.png : sites S et M, les deux moitiés A et B et les débris au cratère (même remarque)
  camion   -> rendu_camion.png  : le camion remorque du poste, la moitié B sanglée sur le plateau
  coeur    -> rendu_coeur.png   : le Coeur du Visiteur « l'Orbe » (fond transparent)
  plans    -> plan_site_s.png, plan_site_m.png, plan_site_l.png : plans calculés par le VRAI KV_SitePlan.lua
              (lua plan_site_dump.lua, à côté de ce script), entrée au sud ; --lang=en : plan_site_s.en.png ...,
              libellés en anglais pour README.md (sans option : français)
  affiche  -> affiche.png (512 x 512), copiée en mod/.../42/poster.png ; mod/.../42/icon.png (64 x 64) écrit
              directement (mod/preview.png : bannieres du skill, voir docs/developper.md). 0.2.0 : fond = rendu Blender
              dev/blender/rendus/affiche_fond.png (blender ... dev/blender/soucoupe.py -- affiche)
Rendus vus par la caméra des rendus choisis (élévation 30°, du sud-ouest), qui est ce que montre le jeu après le
quart de tour de la découpe (docs/soucoupe.md). Moteur : dev/soucoupe/rendu3d.py, scene.py, toile.py du dépôt.
Sol : herbe aux couleurs de la carte du jeu (style-pz.md § 4), cendre et brûlé sous l'épave, sans quadrillage.
"""
import json, math, os, struct, subprocess, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
if len(ARGS) < 2:
    print(__doc__); sys.exit(1)
REPO, OUT = os.path.abspath(ARGS[0]), os.path.abspath(ARGS[1])
TARGETS = ARGS[2:] or ["camion", "coeur", "plans", "affiche"]
SS = int(OPTS.get("ss", "2"))
DEV = os.path.join(REPO, "dev", "soucoupe")
SRC = os.path.join(DEV, "sources")
MEDIA = os.path.join(REPO, "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
sys.path.insert(0, DEV)
from rendu3d import Mesh, render, iso_view, apply, read_png  # noqa: E402
import scene  # noqa: E402
from toile import Toile  # noqa: E402

VIEW = iso_view(225.0, 30.0)
LW = scene.world_light(VIEW)


# ------------------------------------------------------------------ PNG compact (filtres par ligne)
def save_png(path, rows):
    h, w, ch = len(rows), len(rows[0]), len(rows[0][0])
    bpp = ch
    out = bytearray()
    prev = bytes(w * bpp)
    for row in rows:
        cur = bytes(c for px in row for c in px)
        best = None
        for ft in (1, 2, 4):
            f = bytearray(len(cur))
            for i in range(len(cur)):
                a = cur[i - bpp] if i >= bpp else 0
                b = prev[i]
                if ft == 1:
                    p = a
                elif ft == 2:
                    p = b
                else:
                    c = prev[i - bpp] if i >= bpp else 0
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    p = a if pa <= pb and pa <= pc else b if pb <= pc else c
                f[i] = (cur[i] - p) & 255
            score = sum(v if v < 128 else 256 - v for v in f)
            if best is None or score < best[0]:
                best = (score, ft, f)
        out.append(best[1]); out += best[2]
        prev = cur

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if ch == 4 else 2, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(bytes(out), 9)) + chunk(b"IEND", b""))
    print("%s : %d x %d, %d Ko" % (path, w, h, os.path.getsize(path) // 1024))


def downscale(rows, k):
    """Réduction par moyenne de blocs k x k (RGB ou RGBA, couleur pondérée par l'alpha)."""
    h, w, ch = len(rows) // k, len(rows[0]) // k, len(rows[0][0])
    out = []
    for y in range(h):
        line = []
        for x in range(w):
            acc = [0.0] * 4; aw = 0.0
            for j in range(k):
                r = rows[y * k + j]
                for i in range(k):
                    c = r[x * k + i]
                    a = c[3] / 255 if ch == 4 else 1.0
                    aw += a
                    for q in range(3):
                        acc[q] += c[q] * a
            n = k * k
            if ch == 4:
                line.append(tuple(int(round(acc[q] / aw)) if aw else 0 for q in range(3)) + (int(round(255 * aw / n)),))
            else:
                line.append(tuple(int(round(acc[q] / n)) for q in range(3)))
        out.append(line)
    return out


# ------------------------------------------------------------------ sol aux couleurs du jeu
def _h(ix, iy, s=0):
    x = (ix * 374761393 + iy * 668265263 + s * 2246822519) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return ((x ^ (x >> 16)) & 0xffff) / 65535.0


def _vn(x, y, s=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(ix, iy, s), _h(ix + 1, iy, s), _h(ix, iy + 1, s), _h(ix + 1, iy + 1, s)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def _fbm(x, y, s=0):
    return _vn(x, y, s) * 0.55 + _vn(x * 2.3, y * 2.3, s + 1) * 0.28 + _vn(x * 5.1, y * 5.1, s + 2) * 0.17


GRASS_A, GRASS_B, GRASS_C = (112, 122, 74), (96, 108, 62), (126, 128, 84)       # herbe sourde (feuillage #7d8355)
ASH, SCORCH, FRINGE, DIRT = (60, 57, 53), (88, 76, 63), (104, 100, 72), (124, 106, 80)


def mix(a, b, t):
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def make_ground(crater=None, road=None):
    """crater = (x, y, r_cendre, r_brule) ; road = (y0, y1) bande de terre en Y (camion garé sur la piste)."""
    def g(X, Y):
        n = _fbm(X * 0.45, Y * 0.45)
        c = mix(GRASS_A, GRASS_B, n * 1.3 - 0.15)
        c = mix(c, GRASS_C, (_fbm(X * 1.7 + 30, Y * 1.7, 5) - 0.55) * 2.5)
        if road:
            y0, y1 = road
            e = min(Y - y0, y1 - Y) + (_fbm(X * 1.3, Y * 1.3, 7) - 0.5) * 0.9
            c = mix(c, mix(DIRT, (104, 90, 70), _fbm(X * 2.0, Y * 2.0, 8)), e * 1.6 + 0.2)
        if crater:
            cx, cy, r0, r1 = crater
            d = math.hypot(X - cx, Y - cy) + (_fbm(X * 0.8, Y * 0.8, 3) - 0.5) * 2.2
            if d < r1 + 1.2:
                burnt = mix(ASH, SCORCH, (d - r0) / max(0.1, r1 - r0))
                c = mix(burnt, mix(FRINGE, c, 0.5), (d - r1) / 1.2) if d > r1 else burnt
        k = 0.94 + 0.12 * _h(int(X * 9), int(Y * 9), 11)          # grain fin
        return (c[0] * k, c[1] * k, c[2] * k)
    return g


def load(xname, png, folder=SRC):
    return scene.load_model(os.path.join(folder, xname), os.path.join(folder, png))


def centred(meshes):
    x0, x1, y0, y1 = scene.bounds2d(meshes, VIEW)
    return ((x0 + x1) / 2, (y0 + y1) / 2, 0.0)


def scene_img(meshes, W, H, scale, ground, center=None, frame=None):
    scene.ground_color = ground
    return scene.render_scene(meshes, VIEW, W, H, scale, center or centred(frame or meshes), LW, ss=SS, grid=False)


def bounds_xy(meshes):
    xs = [p[0] for m in meshes for p in m.P]; ys = [p[1] for m in meshes for p in m.P]
    return min(xs), max(xs), min(ys), max(ys)


def crater_meshes():
    return [load("soucoupe_A.x", "soucoupe.png"), load("soucoupe_D.x", "soucoupe.png")]


CRATER = (-1.3, 1.0, 2.8, 5.4)      # cendre sous l'épave : centre (m, X est, Y nord), rayon de la cendre, du brûlé


def crater_ground():
    return make_ground(crater=CRATER)


def truck_meshes():
    return [load("camion_v1.x", "camion_v1.png"), load("demi_b_v1.x", "soucoupe.png")]


# ------------------------------------------------------------------ cibles 3D
def do_cratere():
    ms = crater_meshes()
    x0, x1, y0, y1 = bounds_xy(ms)
    fig = scene.figure((x1 - 1.6, y0 - 0.6), 135.0)
    img = scene_img(ms + fig, 960, 560, 72.0, crater_ground(), frame=ms)
    save_png(os.path.join(OUT, "rendu_cratere.png"), img)


def do_soucoupe():
    """Sites S et M (sans poste) : les deux moitiés et les débris restent au cratère."""
    ms = crater_meshes() + [load("soucoupe_B.x", "soucoupe.png")]
    x0, x1, y0, y1 = bounds_xy(ms)
    fig = scene.figure((x1 - 1.4, y0 - 0.9), 135.0)
    img = scene_img(ms + fig, 960, 560, 68.0, make_ground(crater=(-0.6, 0.4, 3.2, 5.9)), frame=ms)
    save_png(os.path.join(OUT, "rendu_soucoupe.png"), img)


def do_camion():
    ms = truck_meshes()
    x0, x1, y0, y1 = bounds_xy(ms)
    fig = scene.figure((x0 + 3.0, y0 - 1.3), 120.0)
    img = scene_img(ms + fig, 960, 520, 58.0, make_ground(road=(y0 - 2.4, y1 + 0.6)), frame=ms)
    save_png(os.path.join(OUT, "rendu_camion.png"), img)


def core_mesh():
    m = Mesh.from_x(os.path.join(MEDIA, "models_X", "KnoxVisitor", "KV_Core.x"),
                    os.path.join(MEDIA, "textures", "KnoxVisitor", "KV_Core.png"))
    return m.transformed(scene.FILE_TO_WORLD)


def do_coeur():
    m = core_mesh()
    view = iso_view(225.0, 24.0)
    x0, x1, y0, y1 = scene.bounds2d([m], view)
    H = 560
    scale = H * 0.9 / (y1 - y0)
    W = int((x1 - x0) * scale / 0.9) + 2
    img = render([m], view, W, H, scale, ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), ss=3)
    save_png(os.path.join(OUT, "rendu_coeur.png"), img)


# ------------------------------------------------------------------ affiche, aperçu, icône du mod
CREAM, INK = (226, 221, 204), (24, 22, 20)


def outlined_text(t, s, x, y, k, col, ink, o=None):
    o = o or max(1, k // 2)
    for dx in range(-o, o + 1):
        for dy in range(-o, o + 1):
            if dx or dy:
                t.text(s, x + dx, y + dy, ink, k)
    t.text(s, x, y, col, k)


AFFICHE_FOND = os.path.join(REPO, "dev", "blender", "rendus", "affiche_fond.png")
MOD42 = os.path.join(REPO, "mod", "Contents", "mods", "KnoxVisitor", "42")


def do_affiche():
    """0.2.0 : le fond est le rendu Blender de la soucoupe refaite (dev/blender/soucoupe.py -- affiche) ; sans lui, le
    moteur maison comme en 0.1. Écrit affiche.png dans <sortie> et, dans le mod, poster.png (= affiche.png)
    et icon.png (64 x 64)."""
    S = 512
    if os.path.exists(AFFICHE_FOND):
        # rendu clair (lumière douce des rendus) : tons moyens assombris pour une affiche, comme la 0.1
        img = [[tuple(int(255 * (c / 255) ** 1.35 * 0.95) for c in px[:3]) for px in row]
               for row in read_png(AFFICHE_FOND)]
        assert len(img) == S and len(img[0]) == S, "affiche_fond.png doit faire 512 x 512"
    else:
        ms = crater_meshes()
        c = centred(ms)
        img = scene_img(ms, S, S, 39.0, crater_ground(), center=(c[0] - 0.1, c[1] - 1.7, 0.0))
    t = Toile(S, S, (0, 0, 0))
    t.p = [[tuple(px) for px in row] for row in img]
    # haut assombri (ciel couvert de fin du monde) pour le titre
    for y in range(S):
        a = max(0.0, 1.0 - y / 190.0) * 0.82
        if a > 0:
            t.rect(0, y, S, 1, (34, 33, 30), a)
    # bas assombri aussi, pour la ligne du bas
    for y in range(S - 70, S):
        t.rect(0, y, S, 1, (34, 33, 30), (y - (S - 70)) / 70.0 * 0.6)
    # coins assombris (vignette douce)
    for y in range(S):
        row = t.p[y]
        for x in range(S):
            d = math.hypot((x - S / 2) / (S / 2), (y - S / 2) / (S / 2))
            k = 1.0 - max(0.0, d - 0.75) * 0.55
            r, g, b = row[x]
            row[x] = (int(r * k), int(g * k), int(b * k))
    k = 7
    for line, yy in (("KNOX", 26), ("VISITOR", 26 + 8 * k + 10)):
        w = t.text_w(line, k)
        outlined_text(t, line, (S - w) // 2, yy, k, CREAM, INK, 3)
    sub = "PROJECT ZOMBOID  -  BUILD 42"
    w = t.text_w(sub, 2)
    outlined_text(t, sub, (S - w) // 2, S - 30, 2, (200, 194, 176), INK, 1)
    save_png(os.path.join(OUT, "affiche.png"), t.p)
    save_png(os.path.join(MOD42, "poster.png"), t.p)
    # mod/preview.png (image Workshop) : carré 512 x 512 au style de la série Knox (gabarit B), fait par
    # make_bannieres.swift du skill pz-mod-docs de l'auteur (CARRES=1) ; ce script ne l'écrit plus (05/12/2026).

    # icône : la grande moitié A (dôme fendu) vue d'un peu plus haut (45°), 64 x 64, alpha tout ou rien, éclaircie de
    # 15 % (lisible en petit), contour sombre d'1 px comme les icônes du jeu (style-pz.md § 6)
    # 0.2.0 : fond rendu par Blender (dev/blender/rendus/icone_fond.png, 512 x 512 transparent) ; éclats détachés
    # enlevés (seule la plus grande tache reste) : en 64 x 64 ils ne font que du bruit
    N, K = 64, 8
    fond = os.path.join(REPO, "dev", "blender", "rendus", "icone_fond.png")
    if os.path.exists(fond):
        big = read_png(fond)
        assert len(big) == N * K and len(big[0]) == N * K, "icone_fond.png doit faire 512 x 512"
    else:
        allc = [load("soucoupe_A.x", "soucoupe.png")]
        v45 = iso_view(225.0, 45.0)
        bx0, bx1, by0, by1 = scene.bounds2d(allc, v45)
        scale = (N - 6) / max(bx1 - bx0, (by1 - by0))
        big = render(allc, v45, N * K, N * K, scale * K, ((bx0 + bx1) / 2, (by0 + by1) / 2, 0.0), ss=1)
    small = downscale(big, K)
    if os.path.exists(fond):     # rendu doux : un peu plus de contraste pour qu'il se lise en petit
        ico = [[tuple(max(0, min(255, int((c[q] - 110) * 1.3 + 126))) for q in range(3)) + (255,) if c[3] >= 110
                else (0, 0, 0, 0) for c in row] for row in small]
    else:
        ico = [[tuple(min(255, int(c[q] * 1.15)) for q in range(3)) + (255,) if c[3] >= 110 else (0, 0, 0, 0)
                for c in row] for row in small]
    seen, blobs = set(), []
    for y0 in range(N):
        for x0 in range(N):
            if not ico[y0][x0][3] or (x0, y0) in seen:
                continue
            blob, todo = [], [(x0, y0)]
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                blob.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < N and 0 <= q[1] < N and q not in seen and ico[q[1]][q[0]][3]:
                        seen.add(q); todo.append(q)
            blobs.append(blob)
    for blob in sorted(blobs, key=len)[:-1]:          # seule la plus grande tache reste : la moitié A
        for x, y in blob:
            ico[y][x] = (0, 0, 0, 0)
    out = [row[:] for row in ico]
    for y in range(N):
        for x in range(N):
            if ico[y][x][3]:
                continue
            if any(0 <= x + dx < N and 0 <= y + dy < N and ico[y + dy][x + dx][3]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = (30, 25, 20, 255)
    save_png(os.path.join(MOD42, "icon.png"), out)


# ------------------------------------------------------------------ plans du site (S, M, L)
# --lang=en : libellés des plans en anglais (README.md), mêmes plans ; sans option, le français ne change pas
LANG = OPTS.get("lang", "fr")
EN = {
    "PLAN S - LE CORDON (27 X 27 CASES)": "SITE S - THE CORDON (27 X 27 SQUARES)",
    "PLAN M - LE CAMP DE CRISE (37 X 37 CASES)": "SITE M - THE CRISIS CAMP (37 X 37 SQUARES)",
    "PLAN L - LE CAMP DE CAMPAGNE (51 X 51 CASES) ET LE POSTE D'ECOUTE":
        "SITE L - THE FIELD CAMP (51 X 51 SQUARES) AND THE LISTENING POST",
    "VU DE DESSUS - NORD EN HAUT - 1 CARRE = 1 CASE - ENTREE AU SUD (LE PLAN TOURNE AVEC LA PISTE)":
        "TOP-DOWN VIEW - NORTH UP - 1 CELL = 1 SQUARE - ENTRANCE TO THE SOUTH (THE LAYOUT TURNS WITH THE TRACK)",
    # sols, bâtiments, soucoupe
    "COEUR BRULE (CRATERE, SILLON)": "BURNT CORE (CRATER, FURROW)", "TERRE RETOURNEE": "CHURNED EARTH",
    "ARGILE PROJETEE (BOURRELET)": "THROWN-UP CLAY (RIM)", "PISTE EN TERRE": "DIRT TRACK",
    "ORNIERES (COULOIR LIBRE DU CONVOI)": "RUTS (CONVOY'S CLEAR LANE)",
    "AIRE : GRILLE D'ATTERRISSAGE ROUILLEE": "HELIPAD: RUSTY LANDING MAT",
    "SOL BRULE (GLISSADE DE LA MOITIE B)": "SCORCHED GROUND (HALF B'S SLIDE)",
    "GUERITE (TOIT PLAT VERT)": "GUARD BOOTH (FLAT GREEN ROOF)",
    "MIRADOR (2 VOLEES, CABINE A Z = 2)": "WATCHTOWER (2 FLIGHTS, CABIN AT Z = 2)",
    "SOUCOUPE 3D, MOITIE A": "3D SAUCER, HALF A", "SOUCOUPE 3D, MOITIE A ET B": "3D SAUCER, HALVES A AND B",
    "SOUCOUPE 3D, DEBRIS": "3D SAUCER, DEBRIS",
    "PLACE DU CONVOI (TRACTEUR, REMORQUE, MOITIE B)": "CONVOY SPOT (TRACTOR, TRAILER, HALF B)",
    # objets (OBJ)
    "TENTE VERTE": "GREEN TENT", "TENTE JAUNE (DECONTAMINATION)": "YELLOW TENT (DECONTAMINATION)",
    "TENTE ECRASEE": "CRUSHED TENT", "CAISSES MILITAIRES": "MILITARY CRATES",
    "CAISSE K-7 (RAYON, LAME, COEUR)": "K-7 CRATE (RAY, BLADE, CORE)",
    "CAISSE J-07 (NOTE ET CAHIER RADIO)": "J-07 CRATE (MEMO AND RADIO LOG)", "GABIONS": "GABIONS",
    "FUTS DE BALISAGE": "TRAFFIC DRUMS", "CONES LE LONG DE LA PISTE": "CONES ALONG THE TRACK",
    "PROJECTEURS ETEINTS": "FLOODLIGHTS (OFF)", "FUTS": "BARRELS", "CARBURANT": "FUEL",
    "GROUPE ELECTROGENE": "GENERATOR", "RADIO DE L'ARMEE": "ARMY RADIO", "TABLE": "TABLE",
    "TABLES ET CHAISES PLIANTES": "FOLDING TABLES AND CHAIRS", "BRANCARDS": "STRETCHERS",
    "WC CHIMIQUES EN CABINE": "PORTABLE TOILETS", "TAS DE CENDRES": "ASH PILES",
    "DESORDRE (DECHETS, CARTONS, PALETTES, PNEUS)": "CLUTTER (TRASH, BOXES, PALLETS, TIRES)",
    "SALLE RADIO (PANNEAUX OLIVE, TOIT PLAT)": "RADIO ROOM (OLIVE PANELS, FLAT ROOF)",
    "DORTOIR BRULE": "BURNT DORMITORY", "PARABOLES": "SATELLITE DISHES", "CASIERS": "LOCKERS",
    "VEHICULES DE L'ARMEE": "ARMY VEHICLES", "VEHICULES BRULES": "BURNT VEHICLES",
    # bords (EDGE)
    "GRILLAGE DE CHANTIER (CORDON)": "CONSTRUCTION FENCE (CORDON)", "MURETS DE SACS DE SABLE": "SANDBAG WALLS",
    "BARBELE SUR PIQUETS (ANNEAU)": "BARBED WIRE ON STAKES (RING)", "GRILLAGE HAUT": "TALL CHAIN-LINK FENCE",
    "PORTAIL OUVERT": "OPEN GATE", "MURS EN PANNEAUX OLIVE": "OLIVE PANEL WALLS", "MURS BRULES": "BURNT WALLS",
    "PANNEAUX SUR LE GRILLAGE": "SIGNS ON THE FENCE", "BUCHES (ARBRES COUCHES)": "LOGS (FELLED TREES)",
    "DEBRIS DE METAL": "METAL DEBRIS",
    # zombies (ZCOL)
    "SOLDATS (TENUE DE L'ARMEE)": "SOLDIERS (ARMY UNIFORM)", "COMBINAISONS KAKI": "KHAKI NBC SUITS",
    "OFFICIERS": "OFFICERS", "COMBINAISONS JAUNES": "YELLOW HAZMAT SUITS", "SCIENTIFIQUES": "SCIENTISTS",
    "MEDECINS": "DOCTORS", "INFIRMIERES": "NURSES", "CUISINIERS": "COOKS", "MECANICIENS": "MECHANICS",
    # étiquettes du plan
    "SOUCOUPE (MOITIE A SOUS LA BACHE)": "SAUCER (HALF A UNDER THE TARP)",
    "SOUCOUPE (MOITIES A ET B)": "SAUCER (HALVES A AND B)", "DEBRIS (D)": "DEBRIS (D)",
    "ENTREE OUVERTE": "OPEN ENTRANCE", "COULOIR DU CONVOI": "CONVOY LANE",
    "POSTE D'ECOUTE DE L'ARMEE": "ARMY LISTENING POST", "CONVOI + MOITIE B": "CONVOY + HALF B",
    "GUERITE": "GUARD BOOTH", "MIRADOR": "WATCHTOWER", "PISTE VERS LA ROUTE": "TRACK TO THE ROAD",
    "(%d A %d CASES SELON L'ENDROIT)": "(%d TO %d SQUARES, BY SPOT)",
    # légende des zombies et notes
    "ZOMBIES : %d": "ZOMBIES: %d", "OPTIONS PAR DEFAUT : SITE %s, %d ZOMBIES": "DEFAULT OPTIONS: SITE %s, %d ZOMBIES",
    " + 60 AU POSTE": " + 60 AT THE POST",
    "PLACES CALCULEES PAR LE CODE DU MOD": "POSITIONS WORKED OUT BY THE MOD'S CODE",
    "(KV_SITEPLAN.LUA), ZOMBIES COMPRIS": "(KV_SITEPLAN.LUA), ZOMBIES INCLUDED",
}


def tr(s):
    return s if LANG == "fr" else EN.get(s, s)


SIZE_TITLE = {"S": "PLAN S - LE CORDON (27 X 27 CASES)", "M": "PLAN M - LE CAMP DE CRISE (37 X 37 CASES)",
              "L": "PLAN L - LE CAMP DE CAMPAGNE (51 X 51 CASES) ET LE POSTE D'ECOUTE"}
P_BG = (236, 232, 220)
FOREST, TREE, TREE_D = (120, 132, 88), (92, 108, 66), (78, 92, 56)
CLEAR = (150, 160, 112)
# sortes de sol du plan (KV_SitePlan.lua, 0.1.2) : cratère (burnt, dirt, clay ; halo = herbe salie), poste, aire
FLOOR = {"burnt": (56, 53, 50), "dirt": (124, 90, 58), "clay": (156, 110, 92), "halo": (142, 150, 104),
         "fringe": (126, 122, 92), "berm": (134, 100, 68), "road": (172, 148, 106), "roadedge": (158, 146, 108),
         "helipad": (112, 92, 80), "skid": (66, 60, 54), "ruts": (150, 126, 88), "interior": (138, 126, 108)}
SAUCER_COL = {"A": (176, 178, 170), "B": (160, 162, 156), "D": (124, 122, 114)}
BLD_GUARD = ((156, 160, 158), (70, 96, 60))     # 0.1.3 : guérite grise à toit vert
BLD_TOWER = ((120, 116, 110), (64, 50, 40))     # 0.1.3 : mirador (tôle, cadre rouillé)
OBJ = {  # kind -> (couleur, contour, libellé de légende)
    "tent_green": ((84, 102, 62), (52, 66, 38), "TENTE VERTE"),
    "tent_yellow": ((196, 170, 78), (128, 106, 40), "TENTE JAUNE (DECONTAMINATION)"),
    "tent_crushed": ((96, 104, 74), (60, 66, 44), "TENTE ECRASEE"),
    "crate": ((116, 112, 70), (72, 70, 40), "CAISSES MILITAIRES"),
    "k7": ((70, 150, 96), (24, 70, 40), "CAISSE K-7 (RAYON, LAME, COEUR)"),
    "loot": ((70, 150, 96), (24, 70, 40), "CAISSE J-07 (NOTE ET CAHIER RADIO)"),
    "hesco": ((176, 164, 132), (104, 96, 74), "GABIONS"),
    "drum": ((214, 110, 48), (110, 50, 20), "FUTS DE BALISAGE"),
    "cone_line": ((230, 130, 56), (140, 70, 30), "CONES LE LONG DE LA PISTE"),
    "flood": ((218, 196, 96), (140, 120, 40), "PROJECTEURS ETEINTS"),
    "barrel": ((66, 86, 58), (36, 50, 30), "FUTS"),
    "fuel": ((168, 68, 50), (100, 36, 24), "CARBURANT"),
    "generator": ((168, 68, 50), (100, 36, 24), "GROUPE ELECTROGENE"),
    "radio": ((62, 72, 62), (30, 36, 30), "RADIO DE L'ARMEE"),
    "table": ((150, 150, 156), (96, 96, 100), "TABLE"),
    "ftable": ((150, 132, 100), (96, 80, 56), "TABLES ET CHAISES PLIANTES"),
    "chair": ((150, 132, 100), (96, 80, 56), None),
    "gen_small": ((168, 68, 50), (100, 36, 24), None),
    "stretcher": ((196, 196, 198), (120, 120, 124), "BRANCARDS"),
    "potty_toilet": ((76, 112, 164), (40, 64, 104), "WC CHIMIQUES EN CABINE"),
    "ashpile": ((36, 34, 32), (20, 18, 16), "TAS DE CENDRES"),
    "trash": ((150, 144, 128), (90, 86, 74), "DESORDRE (DECHETS, CARTONS, PALETTES, PNEUS)"),
    "trashbag": ((150, 144, 128), (90, 86, 74), None),
    "box": ((150, 144, 128), (90, 86, 74), None),
    "pallet": ((150, 144, 128), (90, 86, 74), None),
    "tires": ((150, 144, 128), (90, 86, 74), None),
    "hut": ((138, 126, 108), (90, 90, 96), "SALLE RADIO (PANNEAUX OLIVE, TOIT PLAT)"),
    "hut_burnt": ((96, 84, 72), (40, 36, 32), "DORTOIR BRULE"),
    "dish": ((196, 196, 192), (110, 110, 110), "PARABOLES"),
    "locker": ((104, 114, 100), (60, 68, 58), "CASIERS"),
    "truck": ((96, 106, 72), (50, 58, 34), "VEHICULES DE L'ARMEE"),
    "truck_camo": ((96, 106, 72), (50, 58, 34), None),
    "van_camo": ((96, 106, 72), (50, 58, 34), None),
    "truck_burnt": ((52, 48, 44), (24, 22, 20), "VEHICULES BRULES"),
    "pickup_burnt": ((52, 48, 44), (24, 22, 20), None),
}
EDGE = {"heras": ((150, 154, 160), "GRILLAGE DE CHANTIER (CORDON)"), "sandbag": ((176, 150, 96), "MURETS DE SACS DE SABLE"),
        "wire": ((44, 44, 46), "BARBELE SUR PIQUETS (ANNEAU)"), "fence_cl": ((112, 112, 116), "GRILLAGE HAUT"),
        "potty": ((76, 112, 164), None), "potty_door": ((76, 112, 164), None),
        "fence_cl_burnt": ((70, 62, 56), None), "gate_cl": ((200, 196, 186), "PORTAIL OUVERT"),
        "wall_canvas": ((86, 104, 72), "MURS EN PANNEAUX OLIVE"), "window_canvas": ((160, 190, 200), None),
        "door_canvas": ((200, 196, 186), None), "wall_burnt": ((40, 36, 32), "MURS BRULES"),
        "door_burnt": ((200, 196, 186), None)}
# 0.5.0 : les soldats portent la tenue de l'armée du jeu (ArmyCamoGreen, 0.4.1) ; combinaisons kaki (KV_HazmatArmy)
ZCOL = {"KV_ArmyCombat": ((70, 96, 44), "SOLDATS (TENUE DE L'ARMEE)"), "ArmyCamoGreen": ((70, 96, 44), None),
        "KV_HazmatArmy": ((176, 150, 80), "COMBINAISONS KAKI"),
        "Ghillie": ((70, 96, 44), None),
        "ArmyServiceUniform": ((40, 60, 120), "OFFICIERS"), "HazardSuit": ((232, 200, 48), "COMBINAISONS JAUNES"),
        "MadScientist": ((246, 246, 240), "SCIENTIFIQUES"), "Doctor": ((110, 170, 220), "MEDECINS"),
        "Nurse": ((232, 150, 180), "INFIRMIERES"), "Cook_Generic": ((228, 130, 50), "CUISINIERS"),
        "Mechanic": ((150, 150, 150), "MECANICIENS")}


def plan_data(size):
    lua = os.path.join(HERE, "plan_site_dump.lua")
    zomb = {"S": "40", "M": "80", "L": "120"}[size]
    r = subprocess.run(["lua", lua, MEDIA, size, zomb, "1" if size == "L" else "0"], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr); sys.exit(1)
    return json.loads(r.stdout)


def draw_plan(size, K=13):
    d = plan_data(size)
    half = d["half"]
    sq = {(q["x"], q["y"]): q for q in d["squares"]}
    u0, u1 = -half - 3, max(half, max(q["x"] for q in d["squares"])) + 3
    v0 = -half - 3
    v1 = (49 if size == "L" else half + 9)
    gw, gh = (u1 - u0 + 1) * K, (v1 - v0 + 1) * K
    M, LEG = 20, 330
    W, H = M + gw + 20 + LEG, 52 + gh + 700
    t = Toile(W, H, P_BG)
    t.text(tr(SIZE_TITLE[size]), M, 12, (30, 30, 30), 2)
    t.text(tr("VU DE DESSUS - NORD EN HAUT - 1 CARRE = 1 CASE - ENTREE AU SUD (LE PLAN TOURNE AVEC LA PISTE)"),
           M, 34, (90, 90, 90), 1)
    ox, oy = M, 52

    def px(u, v):
        return ox + (u - u0) * K, oy + (v - v0) * K
    # fond : forêt avec des arbres, puis cases nettoyées
    for v in range(v0, v1 + 1):
        for u in range(u0, u1 + 1):
            x, y = px(u, v)
            q = sq.get((u, v))
            if q is None:
                t.rect(x, y, K, K, FOREST)
                if _h(u, v, 21) < 0.45:
                    r = K // 2 - 1 + int(_h(u, v, 22) * 3)
                    cx, cy = x + K // 2 + int((_h(u, v, 23) - 0.5) * 4), y + K // 2 + int((_h(u, v, 24) - 0.5) * 4)
                    col = TREE if _h(u, v, 25) < 0.6 else TREE_D
                    for yy in range(-r, r + 1):
                        for xx in range(-r, r + 1):
                            if xx * xx + yy * yy <= r * r:
                                t.rect(cx + xx, cy + yy, 1, 1, col)
            else:
                col = FLOOR.get(q.get("floor"), CLEAR)
                t.rect(x, y, K, K, col)
                if q.get("floor") is None and (u + v) % 2:
                    t.rect(x, y, K, K, (146, 156, 108))
    # soucoupe (cases des groupes) et convoi (camion + moitié B)
    for (u, v), q in sq.items():
        if not (u0 <= u <= u1 and v0 <= v <= v1):
            continue
        x, y = px(u, v)
        if q.get("saucer"):
            g = "A" if "A" in q["saucer"] else ("B" if "B" in q["saucer"] else "D")
            t.rect(x, y, K, K, SAUCER_COL[g])
            if g == "D":
                t.rect(x + 2, y + 2, K - 4, K - 4, (150, 148, 140))
        if q.get("props"):
            t.rect(x, y, K, K, (96, 106, 72))
    # objets du plan
    for o in d["objects"]:
        kind = o["kind"]
        if kind == "saucer" or kind not in OBJ:
            continue
        col, edge, _ = OBJ[kind]
        x, y = px(o["u"], o["v"])
        w, h = o["w"] * K, o["h"] * K
        if kind in ("hut", "hut_burnt"):
            t.rect(x, y, w, h, col)
            continue
        if kind in ("drum", "cone_line", "flood", "barrel", "fuel", "dish", "ashpile", "chair", "gen_small", "trash",
                    "trashbag", "box", "pallet", "tires"):
            r = K // 2 - 2
            cx, cy = x + K // 2, y + K // 2
            for yy in range(-r - 1, r + 2):
                for xx in range(-r - 1, r + 2):
                    dd = xx * xx + yy * yy
                    if dd <= (r + 1) ** 2:
                        t.rect(cx + xx, cy + yy, 1, 1, edge if dd > r * r else col)
            continue
        t.rect(x + 1, y + 1, w - 2, h - 2, col)
        t.border(x + 1, y + 1, w - 2, h - 2, edge)
        if kind in ("tent_green", "tent_yellow", "tent_crushed"):
            if w >= h:
                t.rect(x + 2, y + h // 2, w - 4, 1, edge)
            else:
                t.rect(x + w // 2, y + 2, 1, h - 4, edge)
        if kind in ("truck", "truck_camo", "van_camo", "truck_burnt", "pickup_burnt"):
            f = o.get("facing")
            cab = (y + 2, K + 2) if f == "N" else (y + h - K - 4, K + 2)
            t.rect(x + 3, cab[0], w - 6, cab[1] - 2, (150, 170, 176) if "burnt" not in kind else (30, 28, 26))
    # 0.1.3 : la guérite (intérieur, toit vert) et le mirador (bloc de 5 x 6 : pieds, escalier au nord, cabine)
    if d.get("guard"):
        gx, gy, gw2, gh2 = d["guard"]
        x, y = px(gx, gy)
        t.rect(x, y, gw2 * K, gh2 * K, BLD_GUARD[0]); t.border(x, y, gw2 * K, gh2 * K, BLD_GUARD[1])
        t.border(x + 1, y + 1, gw2 * K - 2, gh2 * K - 2, BLD_GUARD[1])
    if d.get("tower"):
        tx, ty = d["tower"]
        x, y = px(tx, ty)
        t.rect(x, y, 5 * K, 5 * K, BLD_TOWER[0]); t.border(x, y, 5 * K, 5 * K, BLD_TOWER[1])
        for i in range(1, 4):
            t.rect(x + i * K + 2, y + 2, K - 4, K - 4, BLD_TOWER[1])          # les marches, au nord
        t.border(x + K, y + K, 3 * K, 3 * K, BLD_TOWER[1])                     # la cabine (z = 2)
    # K-7 : première case réservée de l'unité k7
    for un in d["units"]:
        if un["kind"] == "k7" and un["keys"]:
            ku, kv = (int(s) for s in un["keys"][0].split(","))
            x, y = px(ku, kv)
            col, edge, _ = OBJ["k7"]
            t.rect(x, y, K, K, col); t.border(x, y, K, K, edge)
            t.text("K-7", x + K + 3, y + 2, (20, 60, 34), 1)
    # bords : barbelés, grillage, murs
    for e in d["edges"]:
        u, v, side, typ = e
        col = EDGE.get(typ, ((0, 0, 0), None))[0]
        x, y = px(u, v)
        if side == "N":
            if typ == "wire":
                for i in range(0, K, 4):
                    t.rect(x + i, y - 1, 2, 2, col)
            else:
                t.rect(x, y - 1, K, 3 if "wall" in typ else 2, col)
        else:
            if typ == "wire":
                for i in range(0, K, 4):
                    t.rect(x - 1, y + i, 2, 2, col)
            else:
                t.rect(x - 1, y, 3 if "wall" in typ else 2, K, col)
    # panneaux accrochés aux bords (0.1.2) : un trait rouge le long du bord
    for g in d.get("signs", []):
        u, v, side, _, n = g
        x, y = px(u, v)
        if side == "N":
            t.rect(x + 1, y - 3, n * K - 2, 4, (178, 40, 36))
        else:
            t.rect(x - 3, y + 1, 4, n * K - 2, (178, 40, 36))
    # objets au sol : bûches, débris
    for (u, v), q in sq.items():
        if not (u0 <= u <= u1 and v0 <= v <= v1):
            continue
        x, y = px(u, v)
        for it in q.get("items", []):
            if it == "Base.Log":
                t.rect(x + 2, y + K // 2 - 1, K - 4, 3, (110, 76, 44))
            else:
                t.rect(x + K // 2 - 2, y + K // 2 - 2, 4, 4, (200, 204, 206))
                t.border(x + K // 2 - 2, y + K // 2 - 2, 4, 4, (90, 92, 96))
    # zombies
    zc = {}
    for (u, v), q in sq.items():
        for z in q.get("z", []):
            zc[z] = zc.get(z, 0) + 1
            if not (u0 <= u <= u1 and v0 <= v <= v1):
                continue
            x, y = px(u, v)
            col = ZCOL.get(z, ((200, 0, 200), None))[0]
            r = K // 3
            cx, cy = x + K // 2, y + K // 2
            for yy in range(-r - 1, r + 2):
                for xx in range(-r - 1, r + 2):
                    dd = xx * xx + yy * yy
                    if dd <= (r + 1) ** 2:
                        t.rect(cx + xx, cy + yy, 1, 1, (24, 24, 24) if dd > r * r else col)
    # étiquettes
    def label(s, u, v, col=(24, 24, 24), bg=(236, 232, 220)):
        s = tr(s)
        x, y = px(u, v)
        w = t.text_w(s, 1)
        t.rect(x - 2, y - 2, w + 4, 11, bg, 0.85)
        t.text(s, x, y, col, 1)
    label("SOUCOUPE (MOITIE A SOUS LA BACHE)" if size == "L" else "SOUCOUPE (MOITIES A ET B)", -9, -6)
    label("DEBRIS (D)", 3, 5)
    label("ENTREE OUVERTE", -6 if size != "L" else 1, half + 3)
    cor = d.get("corridor")
    if cor:
        label("COULOIR DU CONVOI", cor[2] + 1, cor[3] - 1)   # à droite du couloir (u0, v0, u1, v1), côté porte
    if size == "L":
        label("POSTE D'ECOUTE DE L'ARMEE", 9, 27)
        label("CONVOI + MOITIE B", -16, 33)
    if d.get("guard"):
        label("GUERITE", d["guard"][0] + d["guard"][2] + 1, d["guard"][1])
    if d.get("tower"):
        label("MIRADOR", d["tower"][0] + 5, d["tower"][1] - 1)
    label("PISTE VERS LA ROUTE", 2, v1 - 2)
    label(tr("(%d A %d CASES SELON L'ENDROIT)") % (d["roadMin"], d["roadMax"]), 2, v1 - 1)  # KV_SiteRoutes.lua
    # nord
    nx, ny = ox + gw - 26, oy + 8
    t.rect(nx - 2, ny - 2, 22, 30, (236, 232, 220), 0.85)
    t.text("N", nx + 5, ny, (24, 24, 24), 2)
    t.rect(nx + 8, ny + 16, 2, 10, (24, 24, 24))
    for i in range(4):
        t.rect(nx + 9 - i, ny + 16 + i, 1 + 2 * i, 1, (24, 24, 24))
    t.border(ox - 1, oy - 1, gw + 2, gh + 2, (80, 80, 80))
    # légende
    lx, ly = ox + gw + 20, oy
    used = {o["kind"] for o in d["objects"]} | ({"k7"} if any(u["kind"] == "k7" for u in d["units"]) else set())
    rows = [("sw", FLOOR["burnt"], "COEUR BRULE (CRATERE, SILLON)"), ("sw", FLOOR["dirt"], "TERRE RETOURNEE"),
            ("sw", FLOOR["clay"], "ARGILE PROJETEE (BOURRELET)"), ("sw", FLOOR["road"], "PISTE EN TERRE")]
    if any(q.get("floor") == "ruts" for q in d["squares"]):
        rows.append(("sw", FLOOR["ruts"], "ORNIERES (COULOIR LIBRE DU CONVOI)"))
    if any(q.get("floor") == "helipad" for q in d["squares"]):
        rows.append(("sw", FLOOR["helipad"], "AIRE : GRILLE D'ATTERRISSAGE ROUILLEE"))
    if any(q.get("floor") == "skid" for q in d["squares"]):
        rows.append(("sw", FLOOR["skid"], "SOL BRULE (GLISSADE DE LA MOITIE B)"))
    if d.get("guard"):
        rows.append(("sw", BLD_GUARD[0], "GUERITE (TOIT PLAT VERT)"))
    if d.get("tower"):
        rows.append(("sw", BLD_TOWER[0], "MIRADOR (2 VOLEES, CABINE A Z = 2)"))
    rows.append(("sw", SAUCER_COL["A"], "SOUCOUPE 3D, MOITIE A" + ("" if size == "L" else " ET B")))
    rows.append(("sw", SAUCER_COL["D"], "SOUCOUPE 3D, DEBRIS"))
    if size == "L":
        rows.append(("sw", (96, 106, 72), "PLACE DU CONVOI (TRACTEUR, REMORQUE, MOITIE B)"))
    seen = set()
    for k, (col, edge, lab) in OBJ.items():
        if k in used and lab and lab not in seen:
            seen.add(lab); rows.append(("sw", col, lab))
    for typ in sorted({e[3] for e in d["edges"]}, key=list(EDGE).index):
        col, lab = EDGE[typ]
        if lab:
            rows.append(("ln", col, lab))
    if d.get("signs"):
        rows.append(("ln", (178, 40, 36), "PANNEAUX SUR LE GRILLAGE"))
    rows.append(("sw", (110, 76, 44), "BUCHES (ARBRES COUCHES)"))
    rows.append(("sw", (200, 204, 206), "DEBRIS DE METAL"))
    for kind, col, lab in rows:
        if kind == "sw":
            t.rect(lx, ly, 12, 12, col); t.border(lx, ly, 12, 12, (60, 60, 60))
        else:
            t.rect(lx, ly + 5, 12, 3, col)
        t.text(tr(lab), lx + 18, ly + 3, (30, 30, 30), 1)
        ly += 17
    ly += 8
    total = sum(zc.values())
    t.text(tr("ZOMBIES : %d") % total, lx, ly, (30, 30, 30), 2); ly += 22
    seen = {}
    for z, n in zc.items():
        col, lab = ZCOL.get(z, ((200, 0, 200), z))
        lab = lab or ZCOL["KV_ArmyCombat"][1]
        seen.setdefault(lab, [col, 0])[1] += n
    for lab, (col, n) in sorted(seen.items(), key=lambda kv: -kv[1][1]):
        r = 4
        for yy in range(-r - 1, r + 2):
            for xx in range(-r - 1, r + 2):
                dd = xx * xx + yy * yy
                if dd <= (r + 1) ** 2:
                    t.rect(lx + 6 + xx, ly + 6 + yy, 1, 1, (24, 24, 24) if dd > r * r else col)
        t.text("%3d  %s" % (n, tr(lab)), lx + 18, ly + 3, (30, 30, 30), 1)
        ly += 16
    ly += 8
    notes = [tr("OPTIONS PAR DEFAUT : SITE %s, %d ZOMBIES") % (size, {"S": 40, "M": 80, "L": 120}[size])
             + (tr(" + 60 AU POSTE") if size == "L" else ""),
             tr("PLACES CALCULEES PAR LE CODE DU MOD"), tr("(KV_SITEPLAN.LUA), ZOMBIES COMPRIS")]
    for line in notes:
        t.text(line, lx, ly, (90, 90, 90), 1); ly += 13
    hh = max(oy + gh + M, ly + 16)
    rows_ = t.p[:hh] if len(t.p) >= hh else t.p + [[P_BG] * t.w for _ in range(hh - len(t.p))]
    save_png(os.path.join(OUT, "plan_site_%s%s.png" % (size.lower(), "" if LANG == "fr" else "." + LANG)), rows_)


def do_plans():
    for s in "SML":
        draw_plan(s)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for tg in TARGETS:
        {"cratere": do_cratere, "soucoupe": do_soucoupe, "camion": do_camion, "coeur": do_coeur, "plans": do_plans, "affiche": do_affiche}[tg]()
