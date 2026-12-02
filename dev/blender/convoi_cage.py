"""La cage aux trois chapeaux, sur le plateau arrière de la remorque M-377 (Knox Visitor 0.2.1, feuille de route V2,
étape 2). Design choisi par le joueur le 02/12/2026 : variante C « la cage de transport », peinte en vert olive de
l'armée, porte rabattue, et les trois petits chapeaux rangés en rang sur la porte, du plus grand au plus petit.
Aucun texte, aucun pochoir : c'est un indice muet.

Appelé par convoi_remorque.build_body() : la cage et les chapeaux font partie du maillage de la remorque (ils roulent
avec elle, ils partagent sa texture). Repère du SCRIPT du jeu, comme le reste de la remorque : +X gauche (côté de la
coupe de la moitié B), +Y haut, +Z avant, en cases ; origine au sol, 3,30 cases derrière le pivot. Pièces décrites avec
convoi_commun.Geo : la même fonction fait le modèle léger (le jeu) et le modèle détaillé (cuisson).

Place (mesurée sur le FBX de la 0.2.0) : le plateau arrière en tôle larmée (dessus y 0,97 ; x ±1,00 ; z −4,70 à −6,50)
est libre de z −4,80 à −6,10 ; la queue de la moitié B finit à z −4,80 (côté gauche, x +1,04 à +1,37, au-dessus de
y 1,42) ; les rampes relevées penchent jusqu'à z −6,10 en haut ; la chaîne la plus proche est à z −3,725. La cage va de
x −0,85 à +0,15 et de z −5,75 à −5,01 ; la porte rabattue va jusqu'à x +0,79, son bout posé sur la tôle.

Formes inventées : rien n'est repris d'une œuvre, d'un jeu, d'un mod ni d'un objet de marque (pas de cône, pas de
casque à bulle, pas de chapeau de clown, de melon ni de haut-de-forme).
"""
import math
from mathutils import Matrix, Vector

Y0 = 0.97                  # dessus du plateau arrière (convoi_remorque : box (0, 0.84, -5.60), demi-tailles (1.00, 0.13, 0.90))
XC, ZC = -0.35, -5.38      # centre de la cage
L, W, H, SK = 1.00, 0.74, 0.78, 0.04     # longueur (x), largeur (z), hauteur, patins

# ------------------------------------------------------------------ les chapeaux
# Demi-tailles (cases) : couronne crx, crz, hauteur ch ; bord brx, brz. Le feutre fait 0,23 x 0,20 : un chapeau
# d'enfant de 3 ans ou de grande poupée (le feutre vanilla d'adulte, M_Fedora.x, fait 0,40 x 0,31 x 0,19 à
# l'échelle du personnage de 1,78).
HATS = {
    "feutre": (0.075, 0.065, 0.085, 0.116, 0.101),
    "mou":    (0.068, 0.061, 0.074, 0.099, 0.091),
    "dame":   (0.060, 0.056, 0.046, 0.084, 0.079),
}


def _box_faces(c, h, mat, skip=()):
    x0, x1 = c[0] - h[0], c[0] + h[0]; y0, y1 = c[1] - h[1], c[1] + h[1]; z0, z1 = c[2] - h[2], c[2] + h[2]
    F = {"+x": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
         "-x": ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
         "+y": ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], (0, 1, 0)),
         "-y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
         "+z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
         "-z": ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1))}
    return [(pts, out, mat) for k, (pts, out) in F.items() if k not in skip]


def _hat_local(kind, n, hi, under, felt, band, scale):
    """Faces d'un chapeau dans son repère : base de la couronne au centre (y = 0), avant vers +x, côté vers +z."""
    crx, crz, ch, brx, brz = [v * scale for v in HATS[kind]]
    F = []
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    cs = [(math.cos(a), math.sin(a)) for a in ang]

    def crown_ring(t):
        """Anneau de la couronne à la hauteur relative t (0 = base, 1 = haut des côtés)."""
        out = []
        for c, s in cs:
            if kind == "feutre":
                k = 1 - 0.16 * t
                pinch = 1 - 0.22 * t * max(0.0, c)              # pincé à l'avant
                y = ch * t - 0.010 * scale * t * max(0.0, c) ** 2
                out.append((crx * k * c, y, crz * (k - 0.02 * t) * s * pinch))
            elif kind == "mou":
                k = 1 + 0.05 * math.sin(math.pi * t) - 0.20 * t * t
                out.append((crx * k * c, ch * 0.80 * t, crz * k * s))
            else:   # dame : petite toque à bord relevé
                k = 1 - 0.10 * t
                out.append((crx * k * c, ch * t, crz * k * s))
        return out

    def brim_y(c, s):
        if kind == "feutre":
            return scale * (0.002 + 0.012 * s * s - 0.010 * max(0.0, c) + 0.006 * max(0.0, -c))
        if kind == "mou":
            return scale * (-0.014 - 0.004 * (c * c - s * s))
        return scale * (0.016 + 0.006 * s * s)

    rings = [crown_ring(t) for t in ((0.0, 0.35, 0.7, 1.0) if hi else (0.0, 1.0))]
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            am = 2 * math.pi * (i + 1.0) / n
            F.append(([r0[i], r0[j], r1[j], r1[i]], (math.cos(am), 0.25, math.sin(am)), felt))
    top = rings[-1]
    if kind == "feutre":
        center = (-0.008 * scale, ch - 0.024 * scale, 0.0)        # pli du dessus
    elif kind == "mou":
        center = (0.0, ch, 0.0)                                   # dessus arrondi
    else:
        center = None
    if center is None:
        F.append((list(top), (0, 1, 0), felt))
    else:
        for i in range(n):
            j = (i + 1) % n
            F.append(([top[i], top[j], center], (0, 1, 0), felt))
    base = rings[0]
    outer = [(brx * c, brim_y(c, s), brz * s) for c, s in cs]
    for i in range(n):
        j = (i + 1) % n
        F.append(([base[i], base[j], outer[j], outer[i]], (0, 1, 0), felt))
    th = 0.006 * scale
    if under or hi:
        ob = [(p[0], p[1] - th, p[2]) for p in outer]
        bb = [(p[0], -th, p[2]) for p in base]
        for i in range(n):
            j = (i + 1) % n
            F.append(([bb[i], bb[j], ob[j], ob[i]], (0, -1, 0), felt))
            if hi:
                am = 2 * math.pi * (i + 1.0) / n
                F.append(([outer[i], outer[j], ob[j], ob[i]], (math.cos(am), 0, math.sin(am)), felt))
        F.append((list(bb), (0, -1, 0), "doublure"))
    if hi:
        # ruban autour de la couronne, et petit nœud côté gauche (+z) du feutre
        t0, t1 = 0.04, (0.30 if kind == "feutre" else 0.32 if kind == "mou" else 0.45)
        ra, rb = crown_ring(t0), crown_ring(t1)
        for i in range(n):
            j = (i + 1) % n
            am = 2 * math.pi * (i + 1.0) / n
            e = 0.0025 * scale
            qa = [(p[0] + e * math.cos(am), p[1], p[2] + e * math.sin(am)) for p in (ra[i], ra[j])]
            qb = [(p[0] + e * math.cos(am), p[1], p[2] + e * math.sin(am)) for p in (rb[j], rb[i])]
            F.append((qa + qb, (math.cos(am), 0, math.sin(am)), band))
        if kind == "feutre":
            F += _box_faces((-0.012 * scale, ch * 0.17, crz * 0.99 + 0.004 * scale),
                            (0.011 * scale, 0.008 * scale, 0.004 * scale), band)
    if kind == "dame":
        # la fleur de tissu sur le côté avant, et (détaillé) une petite plume couchée vers l'arrière
        fc = (0.030 * scale, ch * 0.55, crz * 0.86 + 0.006 * scale)
        F += _box_faces(fc, (0.015 * scale, 0.012 * scale, 0.007 * scale), "fleur", skip=("-z",))
        if hi:
            pts = []
            for k in range(7):
                u = k / 6.0
                pts.append((fc[0] - 0.11 * scale * u, fc[1] + 0.035 * scale * math.sin(math.pi * u * 0.8),
                            fc[2] + 0.010 * scale * u))
            for k in range(6):
                a, b = pts[k], pts[k + 1]
                w = 0.010 * scale * (1 - 0.6 * k / 6)
                F.append(([(a[0], a[1] - w, a[2]), (b[0], b[1] - w, b[2]), (b[0], b[1] + w, b[2]), (a[0], a[1] + w, a[2])],
                          (0, 0, 1), "plume"))
    return F


def hat(g, kind, felt, pos, yaw=0.0, tilt_x=0.0, tilt_z=0.0, flip=False, scale=1.0, under=False, band="ruban"):
    """Pose un chapeau : yaw (degrés, autour de la verticale), inclinaisons, retourné (flip), posé sur la surface
    y = pos[1] (le point le plus bas touche la surface ; calcul fait sur une forme fine, la même pour les deux
    modèles)."""
    R = Matrix.Rotation(math.radians(yaw), 3, "Y") @ Matrix.Rotation(math.radians(tilt_z), 3, "Z") @ \
        Matrix.Rotation(math.radians(tilt_x), 3, "X")
    if flip:
        R = R @ Matrix.Rotation(math.pi, 3, "X")
    ref = _hat_local(kind, 32, False, True, felt, band, scale)
    ymin = min((R @ Vector(p)).y for pts, _, _ in ref for p in pts)
    T = Vector((pos[0], pos[1] - ymin, pos[2]))
    n = 28 if g.hi else 8
    P = g.part(0.0)
    for pts, out, mat in _hat_local(kind, n, g.hi, under or flip, felt, band, scale):
        g.face(P, [tuple(R @ Vector(p) + T) for p in pts], tuple(R @ Vector(out)), mat)
    return P


# ------------------------------------------------------------------ la cage
def build_cage(g, with_hats=True):
    """Cage de transport en acier peint vert olive de l'armée : bac à rebord sur patins, montants carrés, barreaux sur
    les côtés et le dessus, porte à barreaux rabattue vers le bas (posée sur la tôle comme une rampe), loquet tiré.
    Les trois chapeaux sont rangés en rang sur la porte, du plus grand au plus petit (un feutre brun foncé, un
    chapeau mou beige, un petit chapeau de dame brique), tous tournés du même côté. Les barreaux font 0,021 case
    (prismes à 3 faces dans le modèle du jeu) : le shader des véhicules n'a pas de transparence (vehicle.frag l. 167 :
    l'alpha de la texture marque la zone repeinte), les barreaux sont donc de la vraie géométrie."""
    hi = g.hi
    x0, x1 = XC - L / 2, XC + L / 2
    z0, z1 = ZC - W / 2, ZC + W / 2
    yb = Y0 + SK
    yf = yb + 0.06
    yt = Y0 + H
    for zz in (z0 + 0.08, z1 - 0.08):
        g.box((XC, Y0 + SK / 2, zz), (L / 2 - 0.02, SK / 2, 0.03), "acier2", skip=("-y", "+y"), strip=True)
    g.box((XC, (yb + yf) / 2, ZC), (L / 2, (yf - yb) / 2, W / 2), "od_peint", skip=("-y",), bevel=0.006)
    pr = 0.015
    for px in (x0 + pr, x1 - pr):
        for pz in (z0 + pr, z1 - pr):
            g.box((px, (yf + yt) / 2, pz), (pr, (yt - yf) / 2, pr), "od_peint", skip=("-y",), bevel=0.004, strip=True)
    for pz in (z0 + pr, z1 - pr):
        g.box((XC, yt - pr, pz), (L / 2 - 2 * pr, pr, pr), "od_peint", skip=("-x", "+x"), bevel=0.004, strip=True)
    for px in (x0 + pr, x1 - pr):
        g.box((px, yt - pr, ZC), (pr, pr, W / 2 - 2 * pr), "od_peint", skip=("-z", "+z"), bevel=0.004, strip=True)
    r, nb = 0.0105, (12 if hi else 3)
    for k in range(1, 8):
        xx = x0 + k * L / 8
        for pz in (z0 + pr, z1 - pr):
            g.cyl((xx, yf, pz), (xx, yt - 2 * pr, pz), r, "od_peint", n=nb, caps=(False, False), strip=True)
    for k in range(1, 6):
        zz = z0 + k * W / 6
        g.cyl((x0 + pr, yf, zz), (x0 + pr, yt - 2 * pr, zz), r, "od_peint", n=nb, caps=(False, False), strip=True)
        g.cyl((x0 + 2 * pr, yt - pr, zz), (x1 - 2 * pr, yt - pr, zz), r, "od_peint", n=nb, caps=(False, False), strip=True)
    # porte rabattue : charnière horizontale au bord du bac (côté gauche, +X), bout posé sur la tôle
    Hd = (yt - 2 * pr) - yf
    alpha = math.asin((yf - Y0 - 0.012) / Hd)
    gam = math.pi / 2 + alpha
    hxp, hyp = x1, yf

    def M(p):
        qx, qy = p[0] - hxp, p[1] - hyp
        c, s = math.cos(-gam), math.sin(-gam)
        return (hxp + qx * c - qy * s, hyp + qx * s + qy * c, p[2])
    zd0, zd1 = z0 + 2 * pr, z1 - 2 * pr
    dx = 0.012
    for zz in (zd0 + 0.015, zd1 - 0.015):
        g.box((x1 + dx, yf + Hd / 2, zz), (0.012, Hd / 2, 0.015), "od_peint", skip=("-y",), M=M, bevel=0.004, strip=True)
    for yy in (yf + 0.015, yf + Hd - 0.015):
        g.box((x1 + dx, yy, ZC), (0.012, 0.015, (zd1 - zd0) / 2 - 0.03), "od_peint", skip=("-z", "+z"), M=M, bevel=0.004, strip=True)
    for k in range(1, 5):
        zz = zd0 + k * (zd1 - zd0) / 5
        g.cyl(M((x1 + dx, yf + 0.03, zz)), M((x1 + dx, yf + Hd - 0.03, zz)), r, "od_peint", n=nb, caps=(False, False), strip=True)
    if hi:
        _details(g, x0, x1, z0, z1, yb, yf, yt, zd0, zd1, pr)
    if not with_hats:
        return
    # les chapeaux en rang sur la porte, du plus grand au plus petit, tous tournés du même côté
    pu = M((x1 + dx - r, yf + 0.36, ZC))
    tilt = -math.degrees(alpha)
    for kind, felt, zz, sc, band in (("feutre", "feutre_brunfonce", ZC + 0.21, 1.0, "ruban"),
                                     ("mou", "feutre_beige", ZC - 0.005, 0.95, "ruban"),
                                     ("dame", "dame_brique", ZC - 0.205, 0.97, "ruban_clair")):
        hat(g, kind, felt, (pu[0], pu[1], zz), yaw=0.0, tilt_z=tilt, scale=sc, band=band)


def _details(g, x0, x1, z0, z1, yb, yf, yt, zd0, zd1, pr):
    """Modèle détaillé seulement (cuit dans la texture) : trous d'écoulement du bac, rebord, soudures, axe de
    charnière, loquet tiré."""
    for zz, s in ((z0, -1), (z1, 1)):
        for k in range(9):
            xx = x0 + 0.08 + k * 0.105
            g.cyl((xx, (yb + yf) / 2, zz), (xx, (yb + yf) / 2, zz + s * 0.0015), 0.007, "trou", n=8)
    g.box(((x0 + x1) / 2, yf + 0.006, z0 + 0.012), ((x1 - x0) / 2, 0.006, 0.012), "od_peint", bevel=0.003)
    g.box(((x0 + x1) / 2, yf + 0.006, z1 - 0.012), ((x1 - x0) / 2, 0.006, 0.012), "od_peint", bevel=0.003)
    g.cyl((x1 + 0.006, yf, zd0 + 0.02), (x1 + 0.006, yf, zd1 - 0.02), 0.009, "acier2", n=12)
    for k in range(1, 8):
        xx = x0 + k * (x1 - x0) / 8
        for pz in (z0 + pr, z1 - pr):
            g.cyl((xx, yt - 2 * pr - 0.006, pz), (xx, yt - 2 * pr + 0.006, pz), 0.015, "od_peint", n=8)
    g.box((x1 + 0.004, yt - 0.10, z1 - pr), (0.006, 0.03, 0.012), "acier", bevel=0.002)
    g.cyl((x1 + 0.012, yt - 0.10, z1 - pr - 0.01), (x1 + 0.012, yt - 0.10, z1 - pr - 0.06), 0.005, "acier", n=8)
