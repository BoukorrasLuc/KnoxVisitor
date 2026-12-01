#!/usr/bin/env python3
"""Camion remorque de l'armée (Knox Visitor, Zone Juliette, juillet 1993) : épave statique, modèle DirectX .x (texte)
et texture PNG 512 x 512, en trois variantes. Python standard seulement.

Dessin original : un tracteur 6x6 générique « années 1990 » (capot plat, cabine carrée, ailes plates, prise d'air et
échappement verticaux, roue de secours derrière la cabine), vert olive mat, et une semi-remorque porte-engins
surbaissée (col de cygne, puits bas, essieux arrière). Aucune forme ni marque reprise d'un vrai constructeur.

Usage : python3 -I -B make_camion.py <1|2|3> [dossier] [--texture]
  --texture : écrit seulement camion_vN.png (même dépliage ; le .x ne bouge pas). La texture du mod se refait par
  « make_camion.py 1 dev/soucoupe/sources --texture » puis « refaire.py ».
  écrit <dossier>/camion_vN.x + camion_vN.png (le camion) et demi_b_vN.x (la moitié B de la soucoupe V2 posée sur
  le plateau, même repère, texture soucoupe_v2.png inchangée).

  1  Le convoi arrêté      attelé, moitié B sanglée, gyrophare, banderole OVERSIZE LOAD, fanions, porte conducteur
                           ouverte
  2  La base de récupération  attelé, grue de chargement derrière la cabine, bras déployé au-dessus de la moitié,
                           élingue encore accrochée, béquilles de grue posées au sol
  3  Le hangar             remorque dételée sur ses béquilles, moitié B à moitié bâchée ; tracteur avancé et braqué

Repère du fichier (comme la soucoupe) : mètres, +Y en haut, origine au sol au centre du rectangle d'emprise ; sans
rotation, l'avant du camion regarde l'ouest (-X), +Z = sud = côté gauche (conducteur). Faces tournées vers
l'extérieur ; les sangles, élingues et fanions ont deux faces. Rien sous y = 0.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
import demi_b as DB                     # noqa: E402  (importe aussi ../soucoupe/make_saucer.py)
MS = DB.MS
from font5x7 import text_pixels         # noqa: E402

sub, add, mulv, cross, dot, unit = MS.sub, MS.add, MS.mulv, MS.cross, MS.dot, MS.unit
lerp, clamp01, smooth = MS.lerp, MS.clamp01, MS.smooth
Piece = MS.Piece
I3 = MS.I3
TAU = 2 * math.pi
TEX = 512

# ================================================================ dimensions (repère du camion : s = X vers l'arrière)
CAB_W = 1.22          # demi-largeur de la cabine
HOOD_W = 0.80
WR, WW = 0.55, 0.40   # roues du tracteur : rayon, largeur
WZ = 1.03             # voie (centre des roues)
AX_F, AX_R1, AX_R2 = 1.30, 4.75, 6.05
TR_W = 1.30           # demi-largeur de la remorque
TWR, TWW = 0.45, 0.56  # roues jumelées de la remorque
TAX1, TAX2 = 15.05, 16.25
WELL_S0, WELL_S1 = 8.05, 14.35
WELL_TOP = DB.DESSUS_PUITS
REAR_S1 = 17.15

# ================================================================ texture : zones peintes et colonnes
REG = {
    "cote_g": (0, 0, 256, 160), "cote_d": (256, 0, 256, 160),
    "avant": (0, 160, 128, 128), "arr_cab": (128, 160, 64, 64), "roue": (192, 160, 64, 64),
    "dessus": (128, 224, 128, 64),
    "pneu": (256, 160, 64, 32), "bande": (208, 400, 256, 32), "arr_rem": (448, 160, 64, 32),
    "col_g": (256, 192, 128, 48), "col_d": (384, 192, 128, 48),
    "rail": (256, 240, 256, 24), "plateau": (0, 288, 256, 104), "bache": (256, 264, 128, 128),
}
ORIENT = ["od", "od_sombre", "noir", "acier", "bois", "sangle", "rouge", "ambre", "vitre", "chaine", "toile",
          "blanc", "jaune"]
COLX, COLY, COLW, COLH = 0, 400, 16, 112
SIDE_S = (0.0, 4.2); SIDE_Y = (0.45, 3.0)
FRONT_Z = (-1.25, 1.25); FRONT_Y = (0.45, 3.0)
BACK_Y = (1.0, 2.95)
TOP_S = (0.0, 4.2); TOP_Z = (-1.25, 1.25)
GOOSE_S = (4.55, 8.05); GOOSE_Y = (0.62, 1.75)
RAIL_S = (4.55, REAR_S1)
DECK_S = (WELL_S0, WELL_S1)
REAR_Y = (0.55, 1.25)


def nrm(v, a, b):
    return (v - a) / (b - a)


PROJ = {
    "cote_g": lambda p: (nrm(p[0], *SIDE_S), nrm(SIDE_Y[1] - p[1] + SIDE_Y[0], *SIDE_Y)),
    "cote_d": lambda p: (1.0 - nrm(p[0], *SIDE_S), nrm(SIDE_Y[1] - p[1] + SIDE_Y[0], *SIDE_Y)),
    "avant": lambda p: (nrm(p[2], *FRONT_Z), nrm(FRONT_Y[1] - p[1] + FRONT_Y[0], *FRONT_Y)),
    "arr_cab": lambda p: (nrm(-p[2], -CAB_W, CAB_W), nrm(BACK_Y[1] - p[1] + BACK_Y[0], *BACK_Y)),
    "dessus": lambda p: (nrm(p[0], *TOP_S), nrm(p[2], *TOP_Z)),
    "col_g": lambda p: (nrm(p[0], *GOOSE_S), nrm(GOOSE_Y[1] - p[1] + GOOSE_Y[0], *GOOSE_Y)),
    "col_d": lambda p: (1.0 - nrm(p[0], *GOOSE_S), nrm(GOOSE_Y[1] - p[1] + GOOSE_Y[0], *GOOSE_Y)),
    "plateau": lambda p: (nrm(p[0], *DECK_S), nrm(p[2], -TR_W, TR_W)),
    "arr_rem": lambda p: (nrm(-p[2], -TR_W, TR_W), nrm(REAR_Y[1] - p[1] + REAR_Y[0], *REAR_Y)),
}


# ================================================================ primitives
def facet(pts, mat, uvf=None, two=False, n_hint=None):
    """Polygone plan convexe ou simple (liste de points 3D dans l'ordre) ; uv par projection uvf(p)."""
    c = MS.centroid(pts)
    n = (0.0, 0.0, 0.0)
    for i in range(len(pts)):
        n = add(n, cross(sub(pts[i], c), sub(pts[(i + 1) % len(pts)], c)))
    n = unit(n)
    if n_hint is not None and dot(n, n_hint) < 0:
        pts = pts[::-1]; n = mulv(n, -1)
    # repère 2D du plan pour la triangulation
    a = unit(sub(pts[1], pts[0]))
    b = cross(n, a)
    p2 = [(dot(sub(p, pts[0]), a), dot(sub(p, pts[0]), b)) for p in pts]
    tris = MS.ear_clip(p2)
    T = MS.fix_by_outward(pts, tris, lambda q: n)
    UV = [uvf(p) for p in pts] if uvf else None
    return Piece(mat, pts, T, UV, [n] * len(pts), flat=True, two=two)


def choose(n, faces):
    """faces : dict '+x' '-x' '+y' '-y' '+z' '-z' 'def' -> matière (zone peinte ou colonne)."""
    ax = max(range(3), key=lambda i: abs(n[i]))
    key = ("+" if n[ax] > 0 else "-") + "xyz"[ax]
    if abs(n[ax]) < 0.62 or key not in faces:
        return faces.get("def", "od")
    return faces[key]


def faces_piece(polys, faces, two=False):
    out = []
    for pts in polys:
        c = MS.centroid(pts)
        n = (0.0, 0.0, 0.0)
        for i in range(len(pts)):
            n = add(n, cross(sub(pts[i], c), sub(pts[(i + 1) % len(pts)], c)))
        mat = choose(unit(n), faces)
        out.append(facet(pts, mat, PROJ.get(mat), two=two))
    return out


def extrude(profile, z0, z1, faces, M=None, t=(0.0, 0.0, 0.0)):
    """Profil (s, y) dans l'ordre, extrudé de z0 à z1 ; une facette par face (matière selon la normale)."""
    n = len(profile)
    A = [(s, y, z0) for s, y in profile]
    B = [(s, y, z1) for s, y in profile]
    polys = [A[::-1], B]
    for i in range(n):
        j = (i + 1) % n
        polys.append([A[i], A[j], B[j], B[i]])
    out = []
    # orientation : vers l'extérieur du prisme
    cen = MS.centroid(A + B)
    for pts in polys:
        c = MS.centroid(pts)
        nn = (0.0, 0.0, 0.0)
        for i in range(len(pts)):
            nn = add(nn, cross(sub(pts[i], c), sub(pts[(i + 1) % len(pts)], c)))
        if dot(nn, sub(c, cen)) < 0:
            pts = pts[::-1]
            nn = mulv(nn, -1)
        mat = choose(unit(nn), faces)
        out.append(facet(pts, mat, PROJ.get(mat), n_hint=unit(nn)))
    if M is not None or t != (0.0, 0.0, 0.0):
        MS.xf_all(out, M or I3, t)
    return out


def boxf(c, half, faces, M=I3):
    """Pavé (centre, demi-tailles) tourné par M autour de son centre ; matière par face."""
    hx, hy, hz = half
    P = [add(c, MS.apply(M, (sx * hx, sy * hy, sz * hz))) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    def v(ix, iy, iz): return P[ix * 4 + iy * 2 + iz]
    quads = [[v(0, 0, 0), v(0, 1, 0), v(0, 1, 1), v(0, 0, 1)], [v(1, 0, 0), v(1, 0, 1), v(1, 1, 1), v(1, 1, 0)],
             [v(0, 0, 0), v(0, 0, 1), v(1, 0, 1), v(1, 0, 0)], [v(0, 1, 0), v(1, 1, 0), v(1, 1, 1), v(0, 1, 1)],
             [v(0, 0, 0), v(1, 0, 0), v(1, 1, 0), v(0, 1, 0)], [v(0, 0, 1), v(0, 1, 1), v(1, 1, 1), v(1, 0, 1)]]
    out = []
    for q in quads:
        cc = MS.centroid(q)
        nn = (0.0, 0.0, 0.0)
        for i in range(4):
            nn = add(nn, cross(sub(q[i], cc), sub(q[(i + 1) % 4], cc)))
        if dot(nn, sub(cc, c)) < 0:
            q = q[::-1]; nn = mulv(nn, -1)
        mat = choose(unit(nn), faces) if isinstance(faces, dict) else faces
        out.append(facet(q, mat, PROJ.get(mat), n_hint=unit(nn)))
    return out


def box_between(p0, p1, w, h, mat, up=(0.0, 1.0, 0.0)):
    """Poutre de section w x h entre deux points (bras de grue, poteaux)."""
    T = unit(sub(p1, p0))
    u = up if abs(dot(unit(up), T)) < 0.95 else (1.0, 0.0, 0.0)
    X = unit(cross(u, T)); Y = cross(T, X)
    M = tuple(tuple((X[i], Y[i], T[i])[j] for j in range(3)) for i in range(3))
    c = mulv(add(p0, p1), 0.5)
    L = math.dist(p0, p1) / 2
    return boxf(c, (w / 2, h / 2, L), mat, M)


def cylinder(p0, p1, r, mat, n=8, caps=True, cap_mat=None):
    T = unit(sub(p1, p0))
    r0 = MS.frame_ring(p0, T, r, n); r1 = MS.frame_ring(p1, T, r, n)
    P, N, Tr = [], [], []
    for k in range(n):
        P += [r0[k], r1[k]]
        nn = unit(sub(r0[k], p0)); N += [nn, nn]
    for k in range(n):
        a, b, c, d = 2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1
        Tr += [(a, b, c), (a, c, d)]
    Tr = MS.fix_by_normals(P, Tr, N)
    out = [Piece(mat, P, Tr, None, N)]
    if caps:
        for ring, cen, sgn in ((r0, p0, -1), (r1, p1, 1)):
            out.append(facet(list(ring), cap_mat or mat, None, n_hint=mulv(T, sgn)))
    return out


def wheel(center, r, w, axis=(0.0, 0.0, 1.0), n=12, hub="roue"):
    """Roue : bande de roulement (zone « pneu ») et deux flancs (zone « roue », disque peint)."""
    ax = unit(axis)
    p0 = add(center, mulv(ax, -w / 2)); p1 = add(center, mulv(ax, w / 2))
    ref = (0.0, 1.0, 0.0) if abs(ax[1]) < 0.9 else (1.0, 0.0, 0.0)
    r0 = MS.frame_ring(p0, ax, r, n, ref=ref); r1 = MS.frame_ring(p1, ax, r, n, ref=ref)
    P, N, UV, Tr = [], [], [], []
    for k in range(n + 1):
        kk = k % n
        nn = unit(sub(r0[kk], p0))
        P += [r0[kk], r1[kk]]; N += [nn, nn]; UV += [(k / n * 3.0 % 1.0001, 0.0), (k / n * 3.0 % 1.0001, 1.0)]
    # uv de la bande : on répète 3 fois le motif sur le tour ; on recoupe aux raccords
    UV = []
    for k in range(n + 1):
        f = k / n
        UV += [(f, 0.0), (f, 1.0)]
    for k in range(n):
        a, b, c, d = 2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1
        Tr += [(a, b, c), (a, c, d)]
    Tr = MS.fix_by_normals(P, Tr, N)
    out = [Piece("pneu", P, Tr, UV, N)]
    for ring, cen, sgn in ((r0, p0, -1), (r1, p1, 1)):
        pts = list(ring)
        uvs = []
        for k, p in enumerate(pts):
            a = TAU * k / n
            uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        pc = facet(pts, hub, None, n_hint=mulv(ax, sgn))
        # uv du disque : correspondance par sommet (facet peut avoir retourné l'ordre)
        m = {id(p): uv for p, uv in zip(pts, uvs)}
        pc.UV = [uvs[pts.index(p)] if p in pts else (0.5, 0.5) for p in pc.P]
        out.append(pc)
    return out


def ribbon(path, width, mat, side=(1.0, 0.0, 0.0), uv=False):
    """Ruban (sangle, élingue, fanion) de largeur width le long de path, côté `side` ; deux faces."""
    P, T, UV = [], [], []
    tot = sum(math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)) or 1.0
    acc = 0.0
    for i, p in enumerate(path):
        if i:
            acc += math.dist(path[i - 1], p)
        P += [add(p, mulv(side, -width / 2)), add(p, mulv(side, width / 2))]
        UV += [(0.0, acc / tot), (1.0, acc / tot)]
    for i in range(len(path) - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        if MS.area2(P, (a, b, c)) > 1e-12:
            T.append((a, b, c))
        if MS.area2(P, (a, c, d)) > 1e-12:
            T.append((a, c, d))
    # orientation : vers le haut / l'extérieur en moyenne (l'autre face est ajoutée par two=True)
    return Piece(mat, P, T, UV if uv else None, None, flat=True, two=True)


# ================================================================ le tracteur
OD_FACES = {"def": "od"}


def tractor(var):
    out = []
    # capot : profil de côté, plus étroit que la cabine
    hood = [(0.28, 0.90), (0.28, 1.66), (0.36, 1.76), (2.34, 1.86), (2.34, 0.90)]
    out += extrude(hood, -HOOD_W, HOOD_W, {"+z": "cote_g", "-z": "cote_d", "-x": "avant", "+y": "dessus",
                                            "-y": "noir", "def": "od"})
    # cabine : pare-brise un peu incliné, toit chanfreiné
    cab = [(2.32, 1.00), (2.32, 1.90), (2.44, 2.80), (2.58, 2.95), (4.00, 2.95), (4.10, 2.84), (4.10, 1.00)]
    out += extrude(cab, -CAB_W, CAB_W, {"+z": "cote_g", "-z": "cote_d", "-x": "avant", "+x": "arr_cab",
                                         "+y": "dessus", "-y": "noir", "def": "od"})
    # ailes avant (plates, à l'armée), une de chaque côté
    fender = [(0.42, 0.98), (0.72, 1.28), (2.32, 1.28), (2.32, 1.21), (0.76, 1.21), (0.50, 0.98)]
    for z0, z1 in ((HOOD_W - 0.02, CAB_W + 0.05), (-CAB_W - 0.05, -HOOD_W + 0.02)):
        out += extrude(fender, z0, z1, {"+y": "od", "-y": "od_sombre", "def": "od"})
    # pare-chocs
    out += boxf((0.14, 0.69, 0.0), (0.14, 0.19, 1.26), {"-x": "avant", "+y": "od", "def": "od"})
    # longerons du châssis, traverse arrière
    for z in (0.46, -0.46):
        out += boxf((3.45, 0.77, z), (3.1, 0.15, 0.06), "od_sombre")
    out += boxf((6.55, 0.80, 0.0), (0.06, 0.14, 0.70), "od_sombre")
    # réservoir (côté gauche, sert de marchepied) et coffre à batteries (côté droit)
    out += cylinder((2.45, 0.80, 0.92), (3.75, 0.80, 0.92), 0.30, "acier", n=8)
    out += boxf((3.05, 0.78, -0.92), (0.55, 0.24, 0.30), {"def": "od"})
    out += boxf((3.05, 1.12, 1.02), (0.40, 0.025, 0.22), "noir")          # marche sur le réservoir
    # prise d'air (gauche) et échappement (droite), derrière la cabine
    out += cylinder((4.24, 1.30, 0.98), (4.24, 3.05, 0.98), 0.13, "od", n=8)
    out += boxf((4.24, 3.13, 0.98), (0.16, 0.08, 0.16), "od_sombre")
    out += cylinder((4.24, 1.15, -0.98), (4.24, 3.35, -0.98), 0.075, "chaine", n=6)
    # ailes arrière (plats noirs) et bavettes
    for sg in (1, -1):
        out += boxf((5.40, 1.19, sg * 1.03), (1.30, 0.025, 0.23), "noir")
        out += boxf((6.66, 0.66, sg * 1.03), (0.015, 0.30, 0.22), "noir")
    # sellette
    out += boxf((5.45, 1.26, 0.0), (0.42, 0.06, 0.62), "chaine")
    # rétroviseurs
    for sg in (1, -1):
        out += box_between((2.48, 2.35, sg * CAB_W), (2.48, 2.35, sg * (CAB_W + 0.24)), 0.04, 0.04, "noir")
        out += boxf((2.48, 2.30, sg * (CAB_W + 0.30)), (0.03, 0.26, 0.08), {"-x": "noir", "def": "noir"})
    # trappe de toit
    out += boxf((3.35, 2.98, 0.0), (0.38, 0.03, 0.38), "od_sombre")
    if var == 1:
        # gyrophare orange sur le toit (escorte de convoi)
        out += cylinder((2.90, 2.95, 0.0), (2.90, 3.12, 0.0), 0.09, "ambre", n=6)
        # banderole OVERSIZE LOAD sur le pare-chocs
        out.append(facet([(-0.005, 0.56, 1.0), (-0.005, 0.82, 1.0), (-0.005, 0.82, -1.0), (-0.005, 0.56, -1.0)],
                         "bande", lambda p: (nrm(p[2], -1.0, 1.0), nrm(0.82 - p[1] + 0.56, 0.56, 0.82)),
                         n_hint=(-1.0, 0.0, 0.0)))
    # roues du tracteur
    for s in (AX_F, AX_R1, AX_R2):
        for sg in (1, -1):
            out += wheel((s, WR, sg * WZ), WR, WW)
    if var == 1:
        out += open_door()
    return out


def open_door():
    """Porte conducteur (gauche, +Z) ouverte à 62 degrés ; le trou de la porte est sombre."""
    s0, s1, y0, y1 = 2.47, 3.52, 1.06, 2.72
    z = CAB_W + 0.004
    out = [facet([(s0, y0, z), (s1, y0, z), (s1, y1, z), (s0, y1, z)], "noir", None, n_hint=(0.0, 0.0, 1.0))]
    a = math.radians(62.0)
    def hinge(p):   # charnière à l'avant de la porte (s0), axe vertical
        ds = p[0] - s0
        return (s0 + ds * math.cos(a), p[1], z + ds * math.sin(a) + p[2] - z)
    th = 0.05
    outer = [(s0, y0, z + th), (s1, y0, z + th), (s1, y1, z + th), (s0, y1, z + th)]
    inner = [(s0, y0, z), (s0, y1, z), (s1, y1, z), (s1, y0, z)]
    po = facet([hinge(p) for p in outer], "cote_g", None)
    # uv de la face extérieure : celles de la porte fermée (avant rotation)
    po.UV = [PROJ["cote_g"](q) for q in outer]
    # orienter : normale vers l'extérieur de la porte ouverte (vers +Z tourné)
    nrm_o = (math.sin(a) * -1.0 * 0 + math.sin(-a) * 0, 0.0, 0.0)
    pi = facet([hinge(p) for p in inner], "od_sombre", None)
    edge = []
    for (p, q) in ((outer[0], outer[3]), (outer[1], outer[2])):
        pass
    return out + [po, pi]


# ================================================================ la remorque surbaissée
def trailer(var, landing_down=False):
    out = []
    goose = [(4.55, 1.40), (4.55, 1.75), (7.40, 1.75), (8.05, 0.98), (8.05, 0.66), (7.30, 1.40)]
    out += extrude(goose, -TR_W, TR_W, {"+z": "col_g", "-z": "col_d", "+y": "od", "-y": "od_sombre", "def": "od"})
    # puits (plancher de bois) et partie arrière au-dessus des roues
    deck = boxf((0.5 * (WELL_S0 + WELL_S1), 0.5 * (0.68 + WELL_TOP), 0.0),
                (0.5 * (WELL_S1 - WELL_S0), 0.5 * (WELL_TOP - 0.68), TR_W),
                {"+y": "plateau", "+z": "rail", "-z": "rail", "-y": "od_sombre", "def": "od"})
    out += deck
    out += boxf((0.5 * (WELL_S1 + REAR_S1), 1.10, 0.0), (0.5 * (REAR_S1 - WELL_S1), 0.15, TR_W),
                {"+z": "rail", "-z": "rail", "+x": "arr_rem", "+y": "od", "-y": "od_sombre", "def": "od"})
    # uv des longerons : bande le long de toute la remorque
    for pc in out:
        if pc.mat == "rail":
            ys = [p[1] for p in pc.P]
            yt, yb = max(ys), min(ys)
            pc.UV = [(nrm(p[0], *RAIL_S), nrm(yt - p[1], 0.0, yt - yb)) for p in pc.P]
    # roues jumelées
    for s in (TAX1, TAX2):
        for sg in (1, -1):
            out += wheel((s, TWR, sg * (TR_W - TWW / 2 - 0.02)), TWR, TWW)
    for sg in (1, -1):
        out += boxf((16.95, 0.55, sg * 1.00), (0.015, 0.26, 0.26), "noir")     # bavettes
    # béquilles (relevées en route, posées au sol en 3)
    yb = 0.0 if landing_down else 0.48
    for sg in (1, -1):
        out += boxf((7.05, 0.5 * (yb + 1.40), sg * 0.78), (0.07, 0.5 * (1.40 - yb), 0.07), "od_sombre")
        out += boxf((7.05, yb + 0.03, sg * 0.78), (0.16, 0.03, 0.16), "chaine")
    out += box_between((7.05, 1.22, 0.71), (7.05, 1.22, -0.71), 0.05, 0.05, "chaine")   # arbre de manivelle
    # roue de secours couchée sur le col de cygne
    out += wheel((5.95, 1.75 + WW / 2, 0.35), WR, WW, axis=(0.0, 1.0, 0.0), n=10)
    # feux arrière et réflecteurs : peints sur arr_rem ; fanions rouges (charge hors gabarit)
    if var == 1:
        for sg in (1, -1):
            p0 = (REAR_S1 - 0.05, 1.25, sg * (TR_W - 0.04))
            out += box_between(p0, add(p0, (0.0, 0.55, 0.0)), 0.025, 0.025, "noir")
            tip = add(p0, (0.0, 0.55, 0.0))
            flag = [tip, add(tip, (0.42, -0.08, 0.0)), add(tip, (0.0, -0.34, 0.0))]
            out.append(Piece("rouge", flag, [(0, 1, 2)], None, None, flat=True, two=True))
    return out


def cribbing(V, F):
    """Cales de bois sous le ventre de la moitié B : un pavé par appui, à la hauteur exacte du ventre."""
    out = []
    spots = [(11.10, 0.05, 0.42, 0.55), (9.15, -0.55, 0.30, 0.40), (13.05, -0.55, 0.30, 0.40), (11.1, -1.05, 0.5, 0.25)]
    for s, z, hs, hz in spots:
        top = bottom_under(V, F, s, z, hs, hz)
        if top is None or top <= WELL_TOP + 0.02:
            continue
        h = top - WELL_TOP
        out += boxf((s, WELL_TOP + h / 2, z), (hs, h / 2, hz), "bois")
    return out


def bottom_under(V, F, s, z, hs, hz):
    """Plus basse hauteur du maillage au-dessus du rectangle (s +- hs, z +- hz) (échantillons)."""
    best = None
    for ds in (-hs, 0.0, hs):
        for dz in (-hz, 0.0, hz):
            y = ray_down(V, F, s + ds, z + dz)
            if y is not None and (best is None or y < best):
                best = y
    return best


def ray_down(V, F, s, z):
    lo = None
    for a, b, c in F:
        A, B, C = V[a], V[b], V[c]
        d = (B[2] - C[2]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[2] - C[2])
        if abs(d) < 1e-12:
            continue
        w0 = ((B[2] - C[2]) * (s - C[0]) + (C[0] - B[0]) * (z - C[2])) / d
        w1 = ((C[2] - A[2]) * (s - C[0]) + (A[0] - C[0]) * (z - C[2])) / d
        w2 = 1 - w0 - w1
        if min(w0, w1, w2) < -1e-9:
            continue
        y = w0 * A[1] + w1 * B[1] + w2 * C[1]
        if lo is None or y < lo:
            lo = y
    return lo


STRAPS_S = (9.05, 10.35, 11.95, 13.25)
ANCHOR = (TR_W + 0.03, WELL_TOP - 0.04)


def strap_path(V, F, s, lift=0.025):
    """Sangle tendue de l'ancrage gauche (+Z) à l'ancrage droit (-Z) par-dessus la coupe de la moitié en X = s."""
    pts = DB.section(V, F, s)
    A = (ANCHOR[0], ANCHOR[1]); B = (-ANCHOR[0], ANCHOR[1])
    P = sorted(set([(round(z, 4), round(y, 4)) for z, y in pts] + [A, B]))

    def cr(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    lower, upper = [], []
    for p in P:
        while len(lower) >= 2 and cr(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(P):
        while len(upper) >= 2 and cr(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]          # sens trigonométrique (z, y)
    ia, ib = hull.index(A), hull.index(B)
    n = len(hull)
    arc1 = [hull[(ia + k) % n] for k in range((ib - ia) % n + 1)]
    arc2 = [hull[(ia - k) % n] for k in range((ia - ib) % n + 1)]
    arc = arc1 if max(p[1] for p in arc1) >= max(p[1] for p in arc2) else arc2
    # simplifier (garder les coins marqués), puis écarter un peu de la surface
    simp = [arc[0]]
    for i in range(1, len(arc) - 1):
        a, b, c = simp[-1], arc[i], arc[i + 1]
        d1 = (b[0] - a[0], b[1] - a[1]); d2 = (c[0] - b[0], c[1] - b[1])
        l1, l2 = math.hypot(*d1), math.hypot(*d2)
        if l1 < 0.06:
            continue
        cosang = (d1[0] * d2[0] + d1[1] * d2[1]) / (l1 * l2 + 1e-12)
        if cosang < 0.995:
            simp.append(b)
    simp.append(arc[-1])
    cx = sum(p[0] for p in simp) / len(simp); cy = sum(p[1] for p in simp) / len(simp)
    res = []
    for i, (z, y) in enumerate(simp):
        if 0 < i < len(simp) - 1:
            dz, dy = z - cx, y - cy
            l = math.hypot(dz, dy) or 1.0
            z, y = z + dz / l * lift, y + dy / l * lift
        res.append((s, y, z))
    return res


def straps(V, F):
    out = []
    for s in STRAPS_S:
        path = strap_path(V, F, s)
        out.append(ribbon(path, 0.07, "sangle"))
        # cliquet près de l'ancrage droit, crochets aux deux ancrages
        q = path[-2]; r = path[-1]
        m = lerpv(q, r, 0.55)
        out += boxf(m, (0.06, 0.05, 0.045), "acier")
        for p in (path[0], path[-1]):
            out += boxf(p, (0.05, 0.04, 0.025), "chaine")
    return out


def lerpv(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ================================================================ variante 2 : grue de chargement
def crane(V, F):
    out = []
    base = (4.48, 1.25, 0.0)
    out += boxf((4.48, 1.36, 0.0), (0.28, 0.12, 1.15), "od_sombre")              # embase sur le châssis
    out += cylinder((4.48, 1.45, 0.0), (4.48, 2.35, 0.0), 0.24, "od", n=8)        # colonne
    # béquilles de grue sorties et posées au sol (deux côtés)
    for sg in (1, -1):
        out += box_between((4.48, 1.36, sg * 1.10), (4.48, 1.36, sg * 2.05), 0.16, 0.14, "od")
        out += box_between((4.48, 1.36, sg * 2.05), (4.48, 0.06, sg * 2.05), 0.12, 0.12, "od_sombre")
        out += boxf((4.48, 0.03, sg * 2.05), (0.22, 0.03, 0.22), "chaine")
    # flèche principale (monte vers l'arrière), articulation, flèche secondaire jusqu'au-dessus de la moitié
    knee = (7.30, 4.60, 0.0)
    tipc = (11.15, 4.40, 0.0)
    out += box_between((4.48, 2.30, 0.0), knee, 0.30, 0.34, "od")
    out += box_between(knee, tipc, 0.24, 0.26, "od")
    out += boxf(knee, (0.22, 0.22, 0.20), "od_sombre")
    out += cylinder((4.70, 1.70, 0.0), (6.30, 3.80, 0.0), 0.07, "acier", n=6)     # vérins
    out += cylinder((6.95, 4.90, 0.0), (9.40, 4.68, 0.0), 0.06, "acier", n=6)
    # câble, moufle, crochet
    hook = (11.15, 3.75, 0.0)
    out += box_between(tipc, add(hook, (0.0, 0.18, 0.0)), 0.03, 0.03, "chaine", up=(1.0, 0.0, 0.0))
    out += boxf(add(hook, (0.0, 0.10, 0.0)), (0.12, 0.13, 0.08), "jaune")
    # élingue : 4 brins du crochet à 4 points de levage sur le dessus de la moitié
    for ds, dz in ((-1.75, -0.20), (1.75, -0.20), (-0.95, -1.25), (0.95, -1.25)):
        s, z = 11.15 + ds, dz
        y = top_over(V, F, s, z)
        if y is None:
            continue
        p = (s, y + 0.02, z)
        sidev = unit(cross(sub(p, hook), (0.0, 1.0, 0.0))) if abs(p[0] - hook[0]) + abs(p[2] - hook[2]) > 1e-6 else (1, 0, 0)
        out.append(ribbon([hook, p], 0.05, "sangle", side=sidev))
        out += boxf(p, (0.06, 0.03, 0.06), "chaine")
    return out


def top_over(V, F, s, z):
    hi = None
    for a, b, c in F:
        A, B, C = V[a], V[b], V[c]
        d = (B[2] - C[2]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[2] - C[2])
        if abs(d) < 1e-12:
            continue
        w0 = ((B[2] - C[2]) * (s - C[0]) + (C[0] - B[0]) * (z - C[2])) / d
        w1 = ((C[2] - A[2]) * (s - C[0]) + (A[0] - C[0]) * (z - C[2])) / d
        w2 = 1 - w0 - w1
        if min(w0, w1, w2) < -1e-9:
            continue
        y = w0 * A[1] + w1 * B[1] + w2 * C[1]
        if hi is None or y > hi:
            hi = y
    return hi


# ================================================================ variante 3 : bâche à moitié tirée
def tarp(V, F):
    """Bâche kaki tirée sur la moitié arrière de la charge (de s = 11.4 à l'arrière), bord avant roulé."""
    secs = [11.40, 11.95, 12.50, 13.05, 13.55, 13.95]
    rows = []
    for s in secs:
        path = strap_path(V, F, s, lift=0.05)
        # on garde le dessus : on remplace les ancrages par des points qui pendent sur les côtés
        top = path[1:-1]
        zs = [p[2] for p in top]
        left = max(top, key=lambda p: p[2]); right = min(top, key=lambda p: p[2])
        hang_l = (s, max(WELL_TOP + 0.25, left[1] - 0.55), left[2] + 0.05)
        hang_r = (s, max(WELL_TOP + 0.25, right[1] - 0.55), right[2] - 0.05)
        pts = [hang_l] + sorted(top, key=lambda p: -p[2]) + [hang_r]
        rows.append(resample(pts, 13))
    # surface quadrillée
    nodes = {}
    for i, row in enumerate(rows):
        for j, p in enumerate(row):
            nodes[(i, j)] = p
    P, T, UV = [], [], []
    keys = {}
    for i in range(len(rows)):
        for j in range(len(rows[0])):
            keys[(i, j)] = len(P); P.append(nodes[(i, j)])
            UV.append((i / (len(rows) - 1), j / (len(rows[0]) - 1)))
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            a, b, c, d = keys[(i, j)], keys[(i + 1, j)], keys[(i + 1, j + 1)], keys[(i, j + 1)]
            T += [(a, b, c), (a, c, d)]
    ctr = (12.9, 1.2, 0.0)
    T = MS.fix_by_outward(P, T, lambda q: sub(q, ctr))
    out = [Piece("bache", P, T, UV, None, two=True)]
    # bord avant roulé (boudin de toile)
    roll = [add(p, (-0.10, 0.06, 0.0)) for p in rows[0]]
    out += [MS.tube(roll, 0.09, "toile", n=5)]
    # cordes vers les ancrages
    for j in (0, len(rows[0]) - 1):
        for i in (1, 4):
            p = rows[i][j]
            q = (p[0], WELL_TOP - 0.04, (TR_W + 0.03) * (1 if p[2] > 0 else -1))
            out.append(ribbon([p, q], 0.025, "corde_bis"))
    return out


def resample(pts, n):
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + math.dist(pts[i - 1], pts[i]))
    out = []
    for k in range(n):
        t = L[-1] * k / (n - 1)
        i = max(1, min(len(pts) - 1, next((ii for ii in range(1, len(L)) if L[ii] >= t), len(L) - 1)))
        f = (t - L[i - 1]) / ((L[i] - L[i - 1]) or 1.0)
        out.append(lerpv(pts[i - 1], pts[i], f))
    return out


# ================================================================ assemblage
def finalize(pieces):
    V, NN, UVo, F = [], [], [], []
    for pc in pieces:
        if pc.mat == "corde_bis":
            pc.mat = "toile"
        if not pc.T:
            continue
        if pc.flat:
            P, T, UV = [], [], []
            for tri in pc.T:
                base = len(P)
                for i in tri:
                    P.append(pc.P[i]); UV.append(pc.UV[i] if pc.UV else None)
                T.append((base, base + 1, base + 2))
            pc.P, pc.T, pc.UV = P, T, (UV if pc.UV else None)
            pc.N = []
            for a, b, c in T:
                n = unit(cross(sub(P[b], P[a]), sub(P[c], P[a])))
                pc.N += [n, n, n]
        elif pc.N is None:
            pc.N = MS.vertex_normals(pc.P, pc.T)
        MS.clip_piece(pc, 0.0)
        if not pc.T:
            continue
        P, N, T, UV = pc.P, pc.N, list(pc.T), pc.UV
        if pc.two:
            P = P + P; N = N + [mulv(n, -1) for n in N]
            UV = (UV + UV) if UV else None
            off = len(pc.P)
            T = T + [(a + off, c + off, b + off) for a, b, c in pc.T]
        base = len(V)
        for i, p in enumerate(P):
            V.append(p); NN.append(N[i])
            UVo.append(final_uv(pc.mat, UV[i] if UV else None, N[i]))
        F += [(a + base, b + base, c + base) for a, b, c in T]
    return V, NN, UVo, F


def final_uv(mat, st, n):
    if mat in ORIENT:
        col = ORIENT.index(mat)
        ul = 0.5 + 0.40 * n[0]
        vl = (1.0 - n[1]) / 2
        return ((COLX + col * COLW + 2 + 12 * clamp01(ul)) / TEX, (COLY + 2 + (COLH - 4) * clamp01(vl)) / TEX)
    x0, y0, w, h = REG[mat]
    s, t = st if st else (0.5, 0.5)
    return ((x0 + 0.5 + clamp01(s) * (w - 1)) / TEX, (y0 + 0.5 + clamp01(t) * (h - 1)) / TEX)


def rot_yaw_about(pieces, deg, pivot):
    """Lacet (autour de Y) de deg degrés autour du point pivot ; deg > 0 tourne l'avant (-X) vers +Z."""
    M = MS.rot_y(-deg)
    for pc in pieces:
        pc.P = [add(MS.apply(M, sub(p, pivot)), pivot) for p in pc.P]
        if pc.N:
            pc.N = [unit(MS.apply(M, n)) for n in pc.N]
    return pieces


def build(var):
    """-> pièces du camion, (V, N, UV, F) de la moitié B dans le même repère, infos."""
    hv, hn, huv, hf, hinfo = DB.build()
    pieces = []
    tr = tractor(var)
    if var == 3:
        # dételé : avancé de 2,6 m et braqué de 14 degrés (avant vers le sud-ouest, côté conducteur)
        MS.xf_all(tr, I3, (-2.6, 0.0, 0.0))
        rot_yaw_about(tr, 14.0, (3.4, 0.0, 0.0))
    pieces += tr
    pieces += trailer(var, landing_down=(var == 3))
    pieces += cribbing(hv, hf)
    if var != 3:
        pieces += straps(hv, hf)
    else:
        # deux sangles seulement à l'avant, la bâche couvre l'arrière
        for s in STRAPS_S[:2]:
            path = strap_path(hv, hf, s)
            pieces.append(ribbon(path, 0.07, "sangle"))
        pieces += tarp(hv, hf)
    if var == 2:
        pieces += crane(hv, hf)
    return pieces, (hv, hn, huv, hf), hinfo


def centre_all(V, extra):
    xs = [p[0] for p in V + extra]; zs = [p[2] for p in V + extra]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    return cx, cz


# ================================================================ texture
# Style « esprit du jeu » (2026-12-01, guide pz-mod-docs/references/style-pz.md) : peinture olive mate passée et
# usée comme les véhicules militaires du jeu (Vehicles/vehicle_pickupshell_camo.png, Canteen_Military_*) : délavé
# sur les dessus, éclats d'apprêt, rouille aux arêtes et en bas, boue sur le tiers bas et les roues, AO peinte dans
# les creux (joints, pied de cabine, passages de roue), grain fin par texel. Pochoirs ternis, vitres sales, feux
# éteints, fanions rouge sombre, sangles moutarde passée, bandes de balisage salies : aucun pixel vif, aucun blanc.
def grad(stops, t):
    t = clamp01(t)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / ((t1 - t0) or 1)
            return tuple(c0[i] + (c1[i] - c0[i]) * f for i in range(3))
    return stops[-1][1]


OD = (88, 94, 64)          # vert olive mat (« olive drab »), passé
OD_D = (58, 61, 44)
OD_FADE = (124, 124, 98)   # délavé par le soleil
OD_EDGE = (118, 122, 92)   # arête usée, plus claire
PRIMER = (78, 74, 64)      # apprêt sous les éclats
RUST = (112, 74, 48)
RUST_D = (80, 54, 38)
MUD = (100, 86, 64)        # terre du Kentucky (#62543f éclairci)
MUD_D = (70, 60, 46)
DUST = (136, 128, 106)
BLACK = (36, 35, 33)
STEN = (172, 168, 150)     # pochoir blanc cassé, terni
GLASS_T, GLASS_B = (104, 112, 112), (38, 44, 46)
STRIPE_R, STRIPE_W = (132, 50, 42), (178, 172, 156)   # bande de balisage salie


mixc = MS.mixc


def noise(x, y, seed=0):
    return MS.fbm(x, y, seed)


def shade(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def wear(c, x, y, seed, dirt=0.0, rust=0.0, chips=1.0, fade=1.0):
    """Usure commune d'une surface peinte (x, y en mètres) : marbrure, délavé, éclats d'apprêt et de rouille,
    traînées de rouille, boue (dirt 0..1) avec éclaboussures."""
    c = shade(c, 0.92 + 0.15 * noise(x * 2.2, y * 2.2, seed) + 0.06 * (noise(x * 9.0, y * 9.0, seed + 5) - 0.5))
    c = mixc(c, OD_FADE, fade * 0.32 * smooth(0.52, 0.78, noise(x * 1.1, y * 1.1, seed + 21)))
    # éclats groupés par plaques (là où la tôle a été cognée) et plus nombreux en bas, près de la rouille
    m = smooth(0.50, 0.72, noise(x * 1.4, y * 1.4, seed + 33))
    ch = noise(x * 13.0, y * 13.0, seed + 31)
    lim = 0.84 - 0.12 * m * chips - 0.08 * rust
    if ch > lim:
        c = mixc(c, PRIMER, 0.70)
        if ch > lim + 0.05:
            c = mixc(c, RUST, 0.75)
    if rust > 0:
        r = clamp01(rust * (0.25 + 1.0 * smooth(0.42, 0.72, noise(x * 4.0, y * 2.0, seed + 41))))
        streak = 0.6 + 0.4 * math.sin(x * 23.0 + 4.0 * noise(x, y, seed + 43))
        c = mixc(c, RUST_D, r * streak)
    if dirt > 0:
        d = clamp01(dirt * (0.45 + 0.9 * noise(x * 3.0, y * 1.3, seed + 9)))
        c = mixc(c, MUD, d * 0.85)
        if noise(x * 17.0, y * 17.0, seed + 13) > 0.72 - 0.18 * dirt:
            c = mixc(c, MUD_D, 0.55 * min(1.0, dirt * 1.6))
    return c


def paint_od(x, y, dirt=0.0, seed=3, rust=0.0):
    """Peinture olive mate usée."""
    return wear(OD, x, y, seed, dirt, rust)


def rect_in(x, y, x0, y0, x1, y1):
    return x0 <= x <= x1 and y0 <= y <= y1


def edge_line(x, y, x0, y0, x1, y1, w):
    """1 sur le contour d'un rectangle (largeur w), sinon 0."""
    if not rect_in(x, y, x0 - w, y0 - w, x1 + w, y1 + w):
        return 0.0
    d = min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y1))
    return 1.0 if d < w else 0.0


def ao(d, w, k=0.32):
    """Facteur d'AO peinte : 1 - k au contact (d = 0), 1 au-delà de w."""
    return 1.0 - k * smooth(w, 0.0, d)


def glass(t, x, y, seed, lit=0.0):
    """Vitre sale : dégradé ciel -> sol terne, poussière et coulures, reflet doux."""
    g = mixc(GLASS_T, GLASS_B, clamp01(t) ** 0.85)
    g = mixc(g, DUST, 0.22 * noise(x * 6.0, y * 6.0, seed) + 0.18 * smooth(0.6, 1.0, t))
    if lit:
        g = mixc(g, (150, 156, 152), 0.30 * lit)
    return g


def paint_side(s, y, mirrored):
    """Côté du tracteur (capot + cabine), s le long du camion, y hauteur (mètres)."""
    seed = 7 if mirrored else 3
    dirt = smooth(1.45, 0.55, y)
    c = wear(OD, s, y, seed, dirt, rust=0.8 * smooth(0.85, 0.50, y))
    # capot : arête haute usée, persiennes, charnière
    if 0.28 <= s <= 2.34 and y <= 1.86:
        top = 1.66 + 0.10 * (s - 0.28) / 2.06
        if y > top - 0.035:
            c = mixc(c, OD_EDGE, 0.55)
        elif y > top - 0.10:
            c = shade(c, ao(top - 0.035 - y, 0.06, 0.12))
        for k in range(6):
            yy = 1.30 + k * 0.055
            if 1.35 <= s <= 2.05 and abs(y - yy) < 0.012:
                c = mixc(c, (34, 34, 28), 0.8)
            elif 1.35 <= s <= 2.05 and 0 < y - yy < 0.03:
                c = shade(c, 0.86)
        if abs(y - 1.12) < 0.012 and s < 2.3:
            c = mixc(c, OD_D, 0.7)
        # passage de roue avant : AO, boue projetée, rouille
        d = math.hypot(s - AX_F, y - 0.55)
        if d < 0.95:
            c = shade(c, ao(abs(d - 0.66), 0.30, 0.30))
            c = mixc(c, MUD, 0.55 * smooth(0.95, 0.62, d) * (0.5 + noise(s * 9, y * 9, seed + 61)))
    # joint capot / cabine
    c = shade(c, ao(abs(s - 2.32), 0.07, 0.30))
    # cabine : porte, vitre, poignée, joint
    if 2.32 <= s <= 4.10 and y >= 1.0:
        ds0, ds1 = (2.47, 3.52)
        if edge_line(s, y, ds0, 1.06, ds1, 2.72, 0.012):
            c = mixc(c, (36, 36, 28), 0.85)
        elif edge_line(s, y, ds0, 1.06, ds1, 2.72, 0.04):
            c = shade(c, 0.84)
        if rect_in(s, y, 2.56, 1.98, 3.44, 2.64):
            t = (2.64 - y) / 0.66
            c = glass(t, s, y, seed + 71, lit=smooth(0.08, 0.0, abs((s - 2.56) - (2.64 - y) * 0.9 - 0.25)))
        elif edge_line(s, y, 2.56, 1.98, 3.44, 2.64, 0.025):
            c = (44, 44, 40)
        hx = 3.40
        if rect_in(s, y, hx - 0.07, 1.80, hx + 0.02, 1.84):
            c = (58, 56, 50)
        elif rect_in(s, y, hx - 0.08, 1.76, hx + 0.03, 1.80):
            c = shade(c, 0.78)
        if rect_in(s, y, 3.66, 2.10, 3.98, 2.62):
            c = glass((2.62 - y) / 0.52, s, y, seed + 73)
        if y > 2.90:
            c = mixc(c, OD_EDGE, 0.45)
        # bas de porte : rouille et terre
        if y < 1.25:
            c = mixc(c, RUST_D, 0.45 * smooth(1.25, 1.06, y) * noise(s * 6, y * 6, seed + 81))
    if y < 1.0 and s > 2.3:
        c = mixc(c, (46, 46, 36), 0.55)
    # coulures sous le bas de la vitre et des persiennes
    if 2.56 <= s <= 3.44 and 1.30 < y < 1.98:
        c = mixc(c, RUST_D, 0.20 * smooth(0.55, 0.85, noise(s * 30, 0.5, seed + 91)) * smooth(1.3, 1.98, y))
    return c


def stamp(img, region, text, u0, v0, h_px, color, mirror_box=None):
    """Pochoir : texte en majuscules (police 5x7) posé dans la zone, coin haut gauche (u0, v0) en fraction de zone,
    hauteur de lettre h_px pixels. Peinture usée : un pixel sur six manque, le reste est fondu à 70 %."""
    x0, y0, w, h = REG[region]
    k = max(1, int(round(h_px / 7)))
    px, tw, th = text_pixels(text, k)
    X = x0 + int(u0 * w); Y = y0 + int(v0 * h)
    for dx, dy in px:
        xx, yy = X + dx, Y + dy
        if x0 <= xx < x0 + w and y0 <= yy < y0 + h:
            if MS.h2(xx, yy, 1201) < 0.16:
                continue
            o = img[yy][xx]
            img[yy][xx] = tuple(int(o[i] * 0.30 + color[i] * 0.70) for i in range(3)) + (255,)
    return tw / w


def paint_front(z, y, var):
    c = wear(OD, z + 7, y, 11, smooth(1.2, 0.5, y) * 0.8, rust=0.5 * smooth(1.0, 0.5, y))
    # pare-chocs : boue, rouille, arête usée
    if 0.50 <= y <= 0.88:
        c = wear(OD, z + 3, y * 2, 13, 0.55, rust=0.6)
        if abs(y - 0.87) < 0.012:
            c = mixc(c, OD_EDGE, 0.55)
        for zc in (-0.88, 0.88):                  # manilles de remorquage
            d = math.hypot(z - zc, y - 0.66)
            if 0.045 < d < 0.075:
                c = mixc((40, 38, 34), RUST_D, 0.4)
    # calandre et phares (éteints)
    if abs(z) <= HOOD_W and 0.90 <= y <= 1.72:
        c = (44, 45, 38)
        if 1.00 <= y <= 1.62 and abs(z) < 0.46:
            if (int((z + 0.46) / 0.046) % 2) == 0:
                c = (30, 30, 27)
            else:
                c = wear((64, 67, 50), z * 3, y * 3, 15, 0.25)
        for zc in (-0.62, 0.62):
            d = math.hypot(z - zc, y - 1.18)
            if d < 0.105:
                c = mixc((150, 148, 130), (88, 88, 78), d / 0.105)
                c = mixc(c, DUST, 0.25 * noise(z * 30, y * 30, 17))
            elif d < 0.13:
                c = (34, 33, 30)
        for zc in (-0.62, 0.62):                   # feux de black-out
            if rect_in(z, y, zc - 0.05, 1.40, zc + 0.05, 1.46):
                c = (118, 66, 46)
        if y > 1.68:
            c = mixc(c, OD, 0.6)
        c = shade(c, ao(min(abs(abs(z) - HOOD_W), abs(y - 0.90), abs(y - 1.72)), 0.05, 0.25))
    # pare-brise en deux glaces
    if abs(z) <= 1.16 and 1.96 <= y <= 2.78:
        if abs(z) < 0.05:
            c = (56, 58, 44)
        else:
            t = (2.78 - y) / 0.82
            lit = smooth(0.08, 0.0, abs((z + 1.2) * 0.35 - (2.78 - y) - 0.1))
            c = glass(t, z, y, 19, lit)
            for zc in (-0.55, 0.55):               # essuie-glaces, et l'arc qu'ils ont nettoyé
                if abs(y - 2.0 - (z - zc) * 0.25) < 0.012 and abs(z - zc) < 0.42:
                    c = (34, 33, 30)
                elif math.hypot(z - zc, y - 1.96) > 0.48:
                    c = mixc(c, DUST, 0.10)
    # feux de gabarit orange en haut de cabine (éteints)
    for zc in (-0.35, 0.0, 0.35):
        if rect_in(z, y, zc - 0.05, 2.86, zc + 0.05, 2.92):
            c = (146, 106, 58)
    return c


def paint_back(u, y):
    c = wear(OD, u * 3, y, 17, smooth(1.4, 1.0, y) * 0.5, rust=0.3 * smooth(1.3, 1.0, y))
    if rect_in(u, y, 0.30, 2.20, 0.70, 2.62):
        c = glass((2.62 - y) / 0.42, u * 3, y, 23)
    return c


def paint_top(s, z):
    c = wear(OD, s, z, 19, 0.0, fade=1.6)
    c = mixc(c, DUST, 0.22 + 0.18 * noise(s * 1.7, z * 1.7, 27))        # poussière posée
    if rect_in(s, z, 2.97, -0.38, 3.73, 0.38) and edge_line(s, z, 2.97, -0.38, 3.73, 0.38, 0.02):
        c = (44, 45, 36)
    if 0.3 < s < 2.3 and abs(abs(z) - 0.62) < 0.012:   # charnières du capot
        c = mixc(c, OD_D, 0.7)
    c = shade(c, ao(abs(s - 2.32), 0.08, 0.22))         # pied du pare-brise
    c = shade(c, ao(1.25 - abs(z), 0.05, 0.12))         # bords
    return c


def paint_wheel(u, v):
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    r = math.hypot(x, y)
    if r > 0.97:
        return (34, 33, 31)
    if r > 0.66:          # flanc de pneu, boue sur le bas
        k = 0.88 + 0.12 * math.sin(r * 40)
        c = (52 * k, 51 * k, 48 * k)
        return mixc(c, MUD_D, 0.55 * smooth(-0.1, 0.8, y) * noise(x * 6, y * 6, 21))
    if r > 0.62:
        return (38, 37, 34)
    c = wear(OD, x * 3, y * 3, 23, 0.35 + 0.3 * smooth(-0.2, 0.9, y), rust=0.3)
    for k in range(8):                     # écrous rouillés
        aa = TAU * k / 8
        if math.hypot(x - 0.40 * math.cos(aa), y - 0.40 * math.sin(aa)) < 0.05:
            c = mixc((48, 48, 38), RUST, 0.45)
    if r < 0.18:
        c = mixc(OD_D, (38, 38, 30), 0.5)
    if 0.58 < r < 0.62:
        c = mixc(c, (44, 44, 34), 0.6)
    return c


def paint_tread(u, v):
    # crampons en chevrons, terre dans les creux
    c = (48, 47, 44)
    ph = (u * 24 + abs(v - 0.5) * 2.2) % 1.0
    if ph < 0.45 and abs(v - 0.5) > 0.06:
        c = mixc((34, 33, 31), MUD_D, 0.6 * noise(u * 40, v * 6, 25))
    if v < 0.06 or v > 0.94:
        c = (38, 37, 34)
    return c


def paint_banner(u, v):
    """Banderole OVERSIZE LOAD : jaune passé et sali, bords effilochés."""
    c = mixc((178, 152, 72), (150, 126, 60), noise(u * 8, v * 2, 31))
    c = mixc(c, MUD, 0.30 * smooth(0.4, 1.0, v) * noise(u * 12, v * 4, 33))
    if v < 0.08 or v > 0.92 or u < 0.02 or u > 0.98:
        c = (40, 38, 32)
    return c


def paint_rear(u, v):
    """Panneau arrière de la remorque : bandes rouges et blanches salies, feux éteints."""
    c = wear(OD, u * 3, v, 29, 0.35, rust=0.4)
    if 0.55 < v < 0.95:
        k = int((u * 2.6 + v * 0.7) / 0.18) % 2
        c = mixc(STRIPE_R if k else STRIPE_W, MUD, 0.30 * noise(u * 9, v * 9, 35))
    for uc in (0.08, 0.92):
        if abs(u - uc) < 0.05 and 0.15 < v < 0.45:
            c = (110, 40, 34)
    return c


def stripe(s, period=0.30):
    return STRIPE_R if int(s / period) % 2 else STRIPE_W


def paint_goose(s, y, mirrored):
    seed = 31 if mirrored else 37
    c = wear(OD, s, y, seed, smooth(1.2, 0.6, y) * 0.7, rust=0.5 * smooth(1.0, 0.62, y))
    if 0.70 <= y <= 0.80 and s > 7.3:     # bande réfléchissante rouge et blanche
        c = mixc(stripe(s), MUD, 0.35 * noise(s * 8, y * 8, seed + 3))
    if 1.40 <= y <= 1.48:
        c = mixc(stripe(s), MUD, 0.20 * noise(s * 8, y * 8, seed + 5))
    if abs(y - 1.73) < 0.02:
        c = mixc(c, OD_EDGE, 0.55)
    return c


def paint_rail(u, v):
    s = RAIL_S[0] + u * (RAIL_S[1] - RAIL_S[0])
    c = wear(OD, s, v, 41, 0.25 + 0.45 * v, rust=0.5 * v)
    if v < 0.12:
        c = mixc(c, OD_EDGE, 0.45)
    if (s % 0.62) < 0.10 and 0.15 < v < 0.7:          # poches à ranchers
        c = mixc((40, 40, 32), RUST_D, 0.35)
    if (s % 1.55) < 0.08 and 0.25 < v < 0.55:          # catadioptres
        c = (140, 98, 50)
    if v > 0.82:
        c = mixc(stripe(s), MUD, 0.35 * noise(s * 6, v * 6, 45))
    return c


def paint_deck(u, v):
    """Plancher de bois : planches grisées par les intempéries, joints sombres, clous, taches d'huile, terre."""
    s = DECK_S[0] + u * (DECK_S[1] - DECK_S[0])
    z = -TR_W + v * 2 * TR_W
    plank = int((z + TR_W) / 0.18)
    base = (112, 92, 68) if plank % 3 else (98, 80, 58)
    base = mixc(base, (110, 104, 92), 0.25 * noise(s * 0.8, plank * 1.7, 42))     # bois grisé
    n = noise(s * 4.0, plank * 3.1, 43)
    g = 0.86 + 0.22 * n + 0.06 * math.sin(s * 23 + plank)
    c = tuple(base[i] * g for i in range(3))
    if ((z + TR_W) % 0.18) < 0.012:
        c = (56, 44, 32)
    if (s % 1.2) < 0.03:                         # bouts de planches
        c = mixc(c, (64, 50, 34), 0.7)
    if (s % 1.2) < 0.06 and abs(((z + TR_W) % 0.18) - 0.09) < 0.012:      # clous
        c = (60, 56, 50)
    if noise(s * 1.3, z * 1.3, 47) > 0.66:       # taches d'huile
        c = mixc(c, (50, 44, 38), 0.55)
    c = mixc(c, MUD, 0.30 * smooth(0.55, 0.8, noise(s * 2.1, z * 2.1, 48)))   # terre des bottes
    if abs(z) > TR_W - 0.06:
        c = paint_od(s, z, 0.4, seed=49, rust=0.4)
    return c


def paint_tarp(u, v):
    c = (96, 94, 68)
    n = noise(u * 6, v * 9, 51)
    fold = 0.5 + 0.5 * math.sin(v * 38 + 3 * n)
    k = 0.82 + 0.22 * fold + 0.08 * (noise(u * 20, v * 20, 53) - 0.5)
    c = (c[0] * k, c[1] * k, c[2] * k)
    c = mixc(c, (70, 62, 46), 0.40 * smooth(0.55, 0.8, noise(u * 4, v * 4, 55)))
    if u < 0.04 or u > 0.96:
        c = mixc(c, (70, 72, 50), 0.6)
    return c


COLUMNS = {
    # haut (face vers le ciel) -> bas (face vers le sol) ; dessus poussiéreux, dessous boueux
    "od": [(0, (104, 105, 80)), (0.45, (86, 90, 64)), (0.8, (60, 61, 44)), (1, (58, 53, 42))],
    "od_sombre": [(0, (86, 88, 66)), (0.7, (50, 51, 40)), (1, (52, 47, 38))],
    "noir": [(0, (70, 68, 64)), (1, (32, 31, 29))],
    "acier": [(0, (142, 142, 136)), (0.5, (104, 103, 98)), (1, (54, 53, 50))],
    "bois": [(0, (138, 112, 82)), (1, (72, 56, 40))],
    "sangle": [(0, (160, 142, 92)), (1, (96, 84, 54))],
    "rouge": [(0, (128, 50, 42)), (1, (70, 30, 26))],
    "ambre": [(0, (150, 112, 66)), (1, (100, 68, 38))],
    "vitre": [(0, (110, 118, 118)), (1, (38, 42, 44))],
    "chaine": [(0, (112, 106, 96)), (1, (38, 36, 33))],
    "toile": [(0, (118, 114, 84)), (1, (60, 58, 42))],
    "blanc": [(0, (184, 180, 166)), (1, (116, 114, 106))],
    "jaune": [(0, (172, 148, 80)), (1, (106, 88, 44))],
}


def column_paint(name):
    G = COLUMNS[name]
    def f(u, v):
        c = grad(G, v)
        if name == "bois":
            c = mulv(c, 0.9 + 0.1 * math.sin(u * 14))
        elif name in ("acier", "chaine"):
            c = mixc(c, RUST_D, 0.25 * smooth(0.4, 0.9, noise(u * 3, v * 12, 57)))
        elif name in ("od", "od_sombre"):
            c = mixc(c, RUST_D, 0.18 * smooth(0.55, 0.85, noise(u * 4, v * 10, 59)))
        return c
    return f


def clamp_rgb(c):
    return tuple(max(0, min(255, int(round(x)))) for x in c)


def texture(var):
    img = [[(0, 0, 0, 255)] * TEX for _ in range(TEX)]

    def fill(name, fn):
        x0, y0, w, h = REG[name]
        for py in range(h):
            t = (py + 0.5) / h
            row = img[y0 + py]
            for px in range(w):
                row[x0 + px] = clamp_rgb(fn((px + 0.5) / w, t)) + (255,)
    sy = lambda t: SIDE_Y[1] - t * (SIDE_Y[1] - SIDE_Y[0])
    fill("cote_g", lambda u, t: paint_side(SIDE_S[0] + u * (SIDE_S[1] - SIDE_S[0]), sy(t), False))
    fill("cote_d", lambda u, t: paint_side(SIDE_S[0] + (1 - u) * (SIDE_S[1] - SIDE_S[0]), sy(t), True))
    fy = lambda t: FRONT_Y[1] - t * (FRONT_Y[1] - FRONT_Y[0])
    fill("avant", lambda u, t: paint_front(FRONT_Z[0] + u * (FRONT_Z[1] - FRONT_Z[0]), fy(t), var))
    fill("arr_cab", lambda u, t: paint_back(u, BACK_Y[1] - t * (BACK_Y[1] - BACK_Y[0])))
    fill("dessus", lambda u, t: paint_top(TOP_S[0] + u * (TOP_S[1] - TOP_S[0]), TOP_Z[0] + t * (TOP_Z[1] - TOP_Z[0])))
    fill("roue", paint_wheel)
    fill("pneu", paint_tread)
    fill("bande", paint_banner)
    fill("arr_rem", paint_rear)
    gy = lambda t: GOOSE_Y[1] - t * (GOOSE_Y[1] - GOOSE_Y[0])
    fill("col_g", lambda u, t: paint_goose(GOOSE_S[0] + u * (GOOSE_S[1] - GOOSE_S[0]), gy(t), False))
    fill("col_d", lambda u, t: paint_goose(GOOSE_S[0] + (1 - u) * (GOOSE_S[1] - GOOSE_S[0]), gy(t), True))
    fill("rail", paint_rail)
    fill("plateau", paint_deck)
    fill("bache", paint_tarp)
    for ci, name in enumerate(ORIENT):
        f = column_paint(name)
        for py in range(COLH):
            vl = clamp01((py + 0.5 - 2) / (COLH - 4))
            for px in range(COLW):
                ul = clamp01((px + 0.5 - 2) / 12)
                img[COLY + py][COLX + ci * COLW + px] = clamp_rgb(f(ul, vl)) + (255,)
    # pochoirs (texte écrit à l'endroit des deux côtés)
    def side_uv(s, y):
        return nrm(s, *SIDE_S), nrm(SIDE_Y[1] - y + SIDE_Y[0], *SIDE_Y)
    u, v = side_uv(0.50, 1.58)
    stamp(img, "cote_g", "U.S. ARMY", u, v, 7, STEN)
    u, v = side_uv(0.50, 1.40)
    stamp(img, "cote_g", "4J 20731", u, v, 7, STEN)
    u, v = side_uv(2.70, 1.62)
    stamp(img, "cote_g", "J-07", u, v, 7, STEN)
    # côté droit : la zone est miroir en s, on place le texte pour qu'il se lise de l'avant vers l'arrière... vu de
    # droite, l'avant est à droite : on écrit donc depuis s = 1.25 (bord gauche vu de droite) vers l'avant
    for txt, s_left, y in (("U.S. ARMY", 1.20, 1.58), ("4J 20731", 1.20, 1.40), ("J-07", 3.35, 1.62)):
        uu, vv = side_uv(s_left, y)
        stamp(img, "cote_d", txt, 1 - uu, vv, 7, STEN)
    # banderole
    x0, y0, w, h = REG["bande"]
    k = 3
    px, tw, th = text_pixels("OVERSIZE LOAD", k)
    X = x0 + (w - tw) // 2; Y = y0 + (h - th) // 2
    if tw > w - 4:
        k = 2
        px, tw, th = text_pixels("OVERSIZE LOAD", k)
        X = x0 + (w - tw) // 2; Y = y0 + (h - th) // 2
    for dx, dy in px:
        if MS.h2(X + dx, Y + dy, 1203) < 0.10:
            continue
        img[Y + dy][X + dx] = (40, 38, 33, 255)
    # remorque : pochoir de capacité sur le col de cygne
    for reg, mir in (("col_g", False), ("col_d", True)):
        uu = nrm(5.0, *GOOSE_S)
        stamp(img, reg, "J-07  60T", (1 - uu - 0.32) if mir else uu, nrm(GOOSE_Y[1] - 1.30 + GOOSE_Y[0], *GOOSE_Y), 7, STEN)
    # grain fin par texel (±5 niveaux) sur tout ce qui est peint (le bourrage noir reste noir)
    for y in range(TEX):
        row = img[y]
        for x in range(TEX):
            p = row[x]
            if p[0] or p[1] or p[2]:
                g = (MS.h2(x, y, 1207) - 0.5) * 10.0
                row[x] = clamp_rgb((p[0] + g, p[1] + g, p[2] + g * 0.9)) + (255,)
    return img


# ================================================================ export
def write_files(var, out):
    pieces, half, hinfo = build(var)
    V, N, UV, F = finalize(pieces)
    hv, hn, huv, hf = half
    cx, cz = centre_all(V, hv)
    V = [(p[0] - cx, p[1], p[2] - cz) for p in V]
    hv = [(p[0] - cx, p[1], p[2] - cz) for p in hv]
    name = "camion_v%d" % var
    os.makedirs(out, exist_ok=True)
    MS.write_x(os.path.join(out, name + ".x"), V, F, N, UV, name)
    MS.write_png(os.path.join(out, name + ".png"), texture(var))
    hname = "demi_b_v%d" % var
    MS.write_x(os.path.join(out, hname + ".x"), hv, hf, hn, huv, "soucoupe_v2")
    xs = [p[0] for p in V + hv]; ys = [p[1] for p in V + hv]; zs = [p[2] for p in V + hv]
    print("V%d : camion %d triangles (%d sommets), moitié B %d triangles ; total %d ; emprise X %.2f m, Z %.2f m, "
          "haut %.2f m ; décalage du repère du camion : s -%.2f, z -%.2f" % (
              var, len(F), len(V), len(hf), len(F) + len(hf), max(xs) - min(xs), max(zs) - min(zs), max(ys), cx, cz))
    return len(F), len(hf), (max(xs) - min(xs), max(zs) - min(zs), max(ys)), (cx, cz)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    var = int(args[0])
    out = args[1] if len(args) > 1 else HERE
    if "--texture" in sys.argv[1:]:
        os.makedirs(out, exist_ok=True)
        MS.write_png(os.path.join(out, "camion_v%d.png" % var), texture(var))
        print("camion_v%d.png écrite (texture seule)" % var)
        return
    write_files(var, out)


if __name__ == "__main__":
    main()
