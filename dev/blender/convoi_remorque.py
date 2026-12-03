"""La remorque surbaissée M-377 (design B) : caisse, paire jumelée, essieu entier, et la moitié B de la soucoupe ;
0.2.1 : la cage aux trois chapeaux sur le plateau arrière (convoi_cage.py), dans le maillage de la caisse.
Repère du script (+X gauche, +Y haut, +Z avant, en cases) ; l'origine est 3,30 cases derrière le pivot. Mesures ★ dans
convoi_mesures.py. Formes inventées : rien n'est repris d'un véhicule réel, d'un jeu ou d'un mod.

Petites pièces sombres dans la caisse (0.4.0, pneus du 03/12/2026 ; la petite roue de support paraissait beige en jeu) :
  - en jeu, l'atlas 1 024 x 512 est réduit à 512 x 256 (option maxVehicleTextureSize, 512 par défaut :
    TextureID.limitMaxSize @31-105, moyenne 2 x 2) ; ni mipmaps ni compression par défaut, filtre bilinéaire
    (TextureID.generateHwId @66-264). La caisse a donc environ 30 texels par case en jeu (61 dans le fichier), 15 avec
    l'option 256 ; au zoom 1 (90 px par case), un texel fait 3 px et le bilinéaire mélange un texel de chaque bord ;
  - la bande sombre la plus fine doit faire au moins 2 texels en jeu : 0,07 case, 4 px dans le fichier (0,13 case
    pour l'option 256). L'anneau de pneu de la roue de support (0,34 x 0,15 = 0,05 case) est en dessous ;
  - pas de boue sur le caoutchouc : la peinture (convoi_commun.paint) pousse le bas de la caisse vers la boue
    (98, 84, 63), jusqu'à 68 % sous y = 0,12 ; les modèles de roue en reçoivent moins (kv_h = 0,55,
    convoi.bake_vehicle). Îles du pneu de support : moyenne 67, 62, 49 (roues : 61, 58, 48), beige-brun en jeu
    (photo : 111, 93, 72) ;
  - le shader vehicle mêle Veh_Rust (lu avec nos uv) à toute la caisse, caoutchouc compris, selon la rouille du
    véhicule (20 à 40 % à la pose, KV_SiteServer.lua) ; les modèles au shader vehiclewheel ne rouillent pas ;
  - le plus sûr pour un pneu noir : un modèle à part au shader vehiclewheel (deux couches d'uv, convoi_commun.export_fbx),
    comme les roues ; sinon, dans la caisse : bande sombre de 0,07 case ou plus, caoutchouc sans boue, et contrôle sur
    un rendu « comme le jeu » (texture 512 x 256, bilinéaire sans mipmaps, rouille).
"""
import math, os
import convoi_mesures as CM
from convoi_commun import add, sub, mul
from convoi_tracteur import tire
from lecture_modeles import read_x
import convoi_cage as CG

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(os.path.dirname(HERE), "soucoupe", "sources")
DEMI_B = os.path.join(SOURCES, "demi_b_v1.x")          # la moitié B du cratère (même modèle Blender, même échelle)
SAUCER_PNG = os.path.join(SOURCES, "soucoupe.png")
R = CM.TRAILER_R
HB_Z = -1.725           # milieu de la moitié B en z
HB_Y0 = 0.76            # dessus des cales
CHAINS_DZ = (-2.0, -0.7, 0.8, 2.1)


# ------------------------------------------------------------------ moitié B
def half_b():
    """Triangles de la moitié B dans le repère du script : [(3 points, 3 uv du .x (v vers le bas))].
    Le .x est dans le repère du camion statique (x vers l'arrière, y haut, z gauche) : on le tourne (sans miroir)
    pour que la coupe (les bobines) regarde la gauche (+X), comme le prototype B choisi."""
    v, f, n, nf, uv = read_x(DEMI_B)
    xs = [p[0] for p in v]; zs = [p[2] for p in v]; ymin = min(p[1] for p in v)
    xc = (min(xs) + max(xs)) / 2; zc = (min(zs) + max(zs)) / 2

    def T(p):
        return (p[2] - zc, p[1] - ymin + HB_Y0, -(p[0] - xc) + HB_Z)
    V = [T(p) for p in v]
    tris = []
    for face in f:
        for k in range(1, len(face) - 1):
            ids = (face[0], face[k], face[k + 1])
            tris.append((tuple(V[i] for i in ids), tuple(uv[i] for i in ids)))
    return tris


def section(tris, z):
    pts = []
    for P3, _ in tris:
        for i in range(3):
            p, q = P3[i], P3[(i + 1) % 3]
            if (p[2] - z) * (q[2] - z) < 0:
                t = (z - p[2]) / (q[2] - p[2])
                pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return pts


def hull(points):
    P = sorted(set((round(a, 4), round(b, 4)) for a, b in points))
    if len(P) < 3:
        return P

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def chain_path(tris, z, a=(1.0, 0.64), b=(-1.0, 0.64), lift=0.025, maxpts=10):
    """Chaîne tendue d'un bord du plateau à l'autre, par-dessus la moitié B (enveloppe convexe de la coupe)."""
    H = hull(section(tris, z) + [a, b])
    ra = (round(a[0], 4), round(a[1], 4)); rb = (round(b[0], 4), round(b[1], 4))
    ia, ib = H.index(ra), H.index(rb)
    n = len(H)
    p1 = [H[(ia + k) % n] for k in range((ib - ia) % n + 1)]
    p2 = [H[(ia - k) % n] for k in range((ia - ib) % n + 1)]
    best = p1 if max(q[1] for q in p1) > max(q[1] for q in p2) else p2
    # simplifie : garde les points qui changent le plus la direction
    while len(best) > maxpts:
        worst, wi = None, None
        for i in range(1, len(best) - 1):
            a0, a1, a2 = best[i - 1], best[i], best[i + 1]
            d = abs((a1[0] - a0[0]) * (a2[1] - a0[1]) - (a1[1] - a0[1]) * (a2[0] - a0[0]))
            if worst is None or d < worst:
                worst, wi = d, i
        best.pop(wi)
    cx = sum(q[0] for q in best) / len(best)
    return [(q[0] + (lift if q[0] > cx else -lift) * 0.3, q[1] + lift, z) for q in best]


# 0.4.0 : petites roues de support à l'avant du plateau bas (rayon, largeur, hauteur de l'axe, position le long de la
# remorque, écart au milieu). Essai du 03/12/2026 : placées d'abord sous le col (x ±0,60, z 1,20), le col (±0,70) les
# cachait entièrement à la caméra du jeu ; le joueur les voulait sur le côté, sous le bord avant du plateau bas.
SUP_R, SUP_W, SUP_Y, SUP_Z, SUP_X = 0.15, 0.12, 0.12, 1.00, 0.88


# ------------------------------------------------------------------ roues
def build_wheel(g):
    """Une paire jumelée (1er essieu, une roue physique de chaque côté) : jantes sur les deux flancs extérieurs."""
    w, gap = CM.TRAILER_DUAL_W, CM.DUAL_GAP
    tire(g, (w + gap) / 2, w, R, outer=(1,), n_lo=12)
    tire(g, -(w + gap) / 2, w, R, outer=(-1,), n_lo=12)


def build_axle(g):
    w, gap, tr = CM.TRAILER_DUAL_W, CM.DUAL_GAP, CM.TRAILER_TRACK
    for s in (1, -1):
        tire(g, s * (tr + (w + gap) / 2), w, R, outer=(s,), n_lo=12)
        tire(g, s * (tr - (w + gap) / 2), w, R, outer=(), rim=False, n_lo=12)
    inner = tr - w - gap / 2 - 0.01
    g.cyl((-inner, 0, 0), (inner, 0, 0), 0.055, "acier2", n=6 if not g.hi else 16, caps=(False, False))


# ------------------------------------------------------------------ caisse
def build_body(g, hb):
    hi = g.hi
    # ---- col de cygne (plateau haut) et col incliné
    g.box((0, 1.14, 2.80), (1.00, 0.12, 1.05), "camo", skip=("-y",), mats={"+y": "tole"})
    g.prism_x([(1.05, 0.36), (1.35, 0.36), (1.80, 1.02), (1.80, 1.26), (1.53, 1.26), (1.05, 0.64)], -0.70, 0.70,
              "camo", skip_edges=(0, 1, 2, 5))
    # ---- 0.4.0 : deux petites roues de support à l'avant du plateau bas, à la place des béquilles relevées (idée du
    # joueur, essai du 03/12/2026 : dételée, la remorque piquait du nez). Bas des roues à y = SUP_Y - SUP_R = -0,03,
    # 3 cm au-dessus de la route quand elle est attelée ; la boîte « appui avant » de KV_Convoy.txt est au même niveau.
    # Fourche olive du dessous du plateau (y 0,36) au haut de la roue ; moyeu acier.
    for sg in (1, -1):
        x = sg * SUP_X
        g.box((x, (SUP_Y + SUP_R + 0.36) / 2, SUP_Z), (0.075, (0.36 - SUP_Y - SUP_R) / 2, 0.05), "od2", skip=("+y",))
        tire(g, x, SUP_W, SUP_R, outer=(1, -1), n_lo=8, M=lambda q: (q[0], q[1] + SUP_Y, q[2] + SUP_Z))
        g.cyl((x - SUP_W / 2 - 0.01, SUP_Y, SUP_Z), (x + SUP_W / 2 + 0.01, SUP_Y, SUP_Z), 0.035, "acier2",
              n=6 if not hi else 12)
    # ---- puits (plancher en bois), pente arrière, plateau arrière
    g.box((0, 0.50, HB_Z), (1.00, 0.14, 2.775), "camo", skip=("-y",), mats={"+y": "bois"})
    g.prism_x([(-4.70, 0.71), (-4.70, 0.97), (-4.47, 0.64), (-4.47, 0.36)], -1.00, 1.00, "camo",
              skip_edges=(0, 2, 3), mats={1: "tole"})
    g.box((0, 0.84, -5.60), (1.00, 0.13, 0.90), "camo", skip=("-y",), mats={"+y": "tole", "-z": "bandes"})
    # ---- feux stop, plaque, rampes relevées, fanions
    for sg in (1, -1):
        g.box((sg * 0.85, 0.875, -6.515), (0.07, 0.06, 0.015), "od2", skip=("-y",))
    g.box((0, 0.53, -6.52), (0.62, 0.085, 0.015), "jaune", skip=("-y",))
    for sg in (1, -1):
        piv = (sg * 0.55, 0.97, -6.45)
        g.box((sg * 0.55, 0.97 + 0.55, -6.45), (0.19, 0.55, 0.025), "tole", skip=("-y",),
              M=lambda p, piv=piv: rot_x14(p, piv))
        g.cyl((sg * 0.97, 0.97, -6.43), (sg * 0.97, 1.95, -6.43), 0.012, "acier2", n=4 if not hi else 8, caps=(False, False))
        for o in (1, -1):
            flag(g, sg, o, hi)
    # ---- cales sous la moitié B
    for dz in (-2.1, -0.2, 1.9):
        g.box((0, 0.69, HB_Z + dz), (0.92, 0.07, 0.14), "cale", skip=("-y",))
    # ---- chaînes par-dessus la moitié B et tendeurs
    for dz in CHAINS_DZ:
        z = HB_Z + dz
        path = chain_path(hb, z, maxpts=10 if not hi else 40)
        g.ribbon(path, 0.022, (0, 0, 1), "chaine", (0, 1.4, z))
        for sg in (1, -1):
            g.box((sg * 1.02, 0.70, z), (0.03, 0.08, 0.035), "acier2", skip=("-y", "-x" if sg > 0 else "+x"))
    # ---- 0.2.1 : la cage ouverte et les trois petits chapeaux, sur le plateau arrière (aucun texte)
    CG.build_cage(g)
    if hi:
        details(g)


def rot_x14(p, c):
    a = math.radians(14.0)
    q = sub(p, c)
    return add(c, (q[0], q[1] * math.cos(a) - q[2] * math.sin(a), q[1] * math.sin(a) + q[2] * math.cos(a)))


def flag(g, sg, o, hi):
    """Fanion rouge (deux faces : une de chaque côté). Modèle détaillé : un peu ondulé."""
    x = sg * 0.97
    if not hi:
        xo = x + o * 0.002           # deux faces écartées : jamais confondues
        g.quad([(xo, 1.95, -6.43), (xo, 1.95, -6.17), (xo, 1.78, -6.17), (xo, 1.78, -6.43)], (o, 0, 0), "rouge")
        return
    P = g.part(0.0)
    n = 8
    for i in range(n):
        za, zb = -6.43 + 0.26 * i / n, -6.43 + 0.26 * (i + 1) / n
        xa = x + 0.012 * math.sin(i * 1.3) * (i / n); xb = x + 0.012 * math.sin((i + 1) * 1.3) * ((i + 1) / n)
        g.face(P, [(xa + o * 0.003, 1.95, za), (xb + o * 0.003, 1.95, zb), (xb + o * 0.003, 1.78, zb), (xa + o * 0.003, 1.78, za)],
               (o, 0, 0), "rouge")


def details(g):
    # col de cygne : feux de gabarit orange, pare-chocs de col
    for sg in (1, -1):
        g.box((sg * 0.85, 1.20, 3.853), (0.05, 0.025, 0.004), "ambre", bevel=0.003)
    g.box((0, 1.05, 3.858), (0.95, 0.02, 0.008), "od2", bevel=0.004)
    # bords de plateau, poches de ridelles (puits)
    for sg in (1, -1):
        g.box((sg * 1.008, 0.58, HB_Z), (0.008, 0.022, 2.775), "od2", bevel=0.004)
        for k in range(7):
            g.box((sg * 1.02, 0.52, HB_Z + 2.4 - k * 0.80), (0.02, 0.05, 0.045), "od2", bevel=0.005)
    # feux stop : glaces
    for sg in (1, -1):
        side = "L" if sg > 0 else "R"
        g.quad([(sg * 0.79, 0.825, -6.5305), (sg * 0.91, 0.825, -6.5305), (sg * 0.91, 0.925, -6.5305), (sg * 0.79, 0.925, -6.5305)],
               (0, 0, -1), "feu", zone="stop_" + side)
    # plaque : attaches
    for sg in (1, -1):
        g.box((sg * 0.45, 0.66, -6.515), (0.03, 0.05, 0.008), "acier2", bevel=0.003)
    # rampes : charnières et nervures
    for sg in (1, -1):
        g.cyl((sg * 0.55 - 0.18, 0.985, -6.45), (sg * 0.55 + 0.18, 0.985, -6.45), 0.022, "acier2", n=12)
        for k in range(5):
            piv = (sg * 0.55, 0.97, -6.45)
            g.box((sg * 0.55, 0.97 + 0.15 + 0.2 * k, -6.45 - 0.027), (0.18, 0.008, 0.004), "tole", bevel=0.002,
                  M=lambda p, piv=piv: rot_x14(p, piv))


def build_decals(g):
    """Pochoirs : « M-377 » sur le côté gauche du col, « OVERSIZE LOAD » sur la plaque (lue de l'arrière : vers -X)."""
    g.text("M-377", (1.00, 1.215, 3.60), (0, 0, -1), (0, -1, 0), 0.08, (1, 0, 0), "pochoir")
    g.text("OVERSIZE LOAD", (0.55, 0.585, -6.535), (-1, 0, 0), (0, -1, 0), 0.095, (0, 0, -1), "pochoir")
