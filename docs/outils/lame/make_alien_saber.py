"""Sabre d'origine « Nacre et verre » : l'ancêtre extraterrestre du Plasma Saber, trouvé dans l'épave de l'OVNI de
1993, fait par les mêmes mains que le pistolet de politesse « Goutte » (nacre, verre vert, cuivre). Modèles DirectX .x
(poignée seule = éteint, poignée + lame = allumé) et texture palette, en quatre variantes. Python standard seulement.

Usage : python3 -I -B make_alien_saber.py <1|2|3|4> [dossier de sortie, par défaut celui du script]
  écrit <dossier>/sabre_vN.x (éteint), <dossier>/sabre_vN_lit.x (allumé) et <dossier>/sabre_vN.png (texture commune).

  V1 « Goutte »     pommeau en goutte avec deux fenêtres vertes (la bobine), poignée de nacre fine, cône de verre et
                    halo de cuivre à l'émetteur ; lame ronde vert d'eau, pointe en ogive.
  V2 « Halo »       la lame sort d'un anneau de cuivre tenu par deux bras de nacre ; œil de verre vert au pommeau ;
                    lame de nacre (blanc irisé) qui s'affine vers la pointe.
  V3 « Coquillage » poignée en coquillage à tours (de plus en plus larges vers la bouche), rangée de pores de verre vert,
                    bouche évasée bordée de cuivre ; lame plate vert-blanc au cœur plus sombre.
  V4 « Orbe »       fil de cuivre enroulé sur la poignée, perle de nacre au pommeau, sphère de verre vert tenue par
                    trois pétales de cuivre ; lame ronde vert jade.

Mêmes contraintes que PlasmaSaber/make_model.py, pour garder les points d'attache des modèles Saber / SaberLit :
  - repère du katana du jeu (Katana.x) : +Y vers la pointe, axe de la poignée x = 0, z = 0,003, -Z = dessus ; mètres ;
  - mains du katana entre y = -0,05 et y = 0,12 ; pointe de la lame à y = 0,64 (comme le sabre actuel) ;
  - texture 128 x 128 RGBA, 8 colonnes de 16 px (une par matière), lue avec v = 0 en haut ;
    colonnes 4, 6 et 7 = matières lumineuses (cristal, lame, pied de la lame) ;
  - faces tournées vers l'extérieur (volume signé positif) ; moins de 2 000 triangles pour le modèle allumé.
Peinture des matières et primitives reprises de RetroRayGun/docs/outils/visuels/make_origin_model.py (variante 1).
"""
import math, os, struct, sys, zlib

AXIS_Z = 0.003      # axe de la poignée du katana
SEG = 16
TEX = 128
COLW = 16
TIP_Y = 0.640       # pointe de la lame (sabre actuel : 0,640 ; katana : 0,58)
EMISSIVE_COLS = (4, 6, 7)


# ---------------------------------------------------------------- vecteurs
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def addv(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mulv(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    l = math.sqrt(dot(a, a))
    return mulv(a, 1 / l) if l > 0 else (0.0, 0.0, 0.0)
def centroid(pts): return tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
def same(ring): return max(math.dist(p, ring[0]) for p in ring) < 1e-9
def lerp(a, b, t): return a + (b - a) * t
def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def radial(r, th, y, cx=0.0, cz=AXIS_Z):
    """Point à la distance r de l'axe, angle th (0 = côté +X, -pi/2 = dessus)."""
    return (cx + r * math.cos(th), y, cz + r * math.sin(th))


# ---------------------------------------------------------------- couleurs (comme le pistolet « Goutte »)
def grad(stops, t):
    t = min(1.0, max(0.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0) if t1 > t0 else 0
            return tuple(c0[i] + (c1[i] - c0[i]) * k for i in range(3))
    return stops[-1][1]


def clamp_rgb(c):
    return tuple(max(0, min(255, int(round(x)))) for x in c)


def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def orient_paint(stops, back=None, front=None):
    """u (0 = face tournée vers l'arrière, 1 = vers l'avant) teinte la couleur ; v = orientation verticale."""
    def f(u, v):
        c = grad(stops, v)
        w = (u - 0.5) * 2
        if back and w < 0:
            c = tuple(c[i] + back[i] * (-w) for i in range(3))
        if front and w > 0:
            c = tuple(c[i] + front[i] * w for i in range(3))
        return c
    return f


def nacre_paint(stops, tints, amp, freq=(1.25, 0.9), phase=0.0):
    """Nacre irisée peinte (sans reflet) : la teinte glisse entre des couleurs pastel selon l'orientation."""
    n = len(tints)
    def f(u, v):
        c = grad(stops, v)
        t = (freq[0] * v + freq[1] * u + phase) % 1.0 * n
        k = int(t); w = t - k
        w = w * w * (3 - 2 * w)
        d = mixc(tints[k % n], tints[(k + 1) % n], w)
        lumk = 0.55 + 0.45 * (1 - v)
        return tuple(c[i] + d[i] * amp * lumk for i in range(3))
    return f


def window_paint(glass, glass_edge, coil, coil_core, between, turns, hi=(214, 236, 220), hi_k=0.38):
    """Vitre (u = travers, 0 = bord haut ; v = le long de l'axe) : bobine verte vue à travers le verre, reflet en haut."""
    def f(u, v):
        e = min(1.0, abs(u - 0.5) * 2)
        base = mixc(glass, glass_edge, e ** 1.6)
        ph = (v * turns) % 1.0
        d = abs(ph - 0.5) * 2
        inner = 1 - e ** 2
        if 0.12 < v < 0.88 and d < 0.55:
            k = (1 - d / 0.55) * inner
            c = mixc(between, coil, min(1, k * 1.5))
            if d < 0.18 and inner > 0.5:
                c = mixc(c, coil_core, 0.6)
            base = mixc(base, c, min(1.0, 0.25 + inner))
        elif 0.12 < v < 0.88:
            base = mixc(base, between, inner * 0.7)
        if 0.14 < u < 0.30 and 0.18 < v < 0.70:
            base = mixc(base, hi, hi_k)
        return base
    return f


def glass_ball_paint(top, mid, bot, hi=(236, 255, 236)):
    """Verre vert bombé : clair en haut, sombre en bas, petit reflet peint vers le haut-arrière."""
    def f(u, v):
        c = grad([(0, top), (0.45, mid), (1, bot)], v)
        d = math.hypot((u - 0.30) / 0.22, (v - 0.22) / 0.16)
        if d < 1:
            c = mixc(c, hi, 0.75 * (1 - d * d))
        return c
    return f


def core_blade_paint(edge, mid, core, tip):
    """Lame plate (u = travers de la lame, v = de la base à la pointe) : bords clairs, cœur plus sombre au milieu,
    qui s'efface vers la pointe ; pied un peu plus vif."""
    def f(u, v):
        e = abs(u - 0.5) * 2                     # 0 au milieu, 1 au bord
        c = mixc(mid, edge, smoothstep(0.25, 0.95, e))
        k = math.exp(-(e / 0.30) ** 2) * (1 - smoothstep(0.80, 0.99, v))
        c = mixc(c, core, 0.85 * k)
        if v > 0.93:
            c = mixc(c, tip, smoothstep(0.93, 1.0, v))
        if v < 0.06:
            c = mixc(c, edge, 0.5 * (1 - v / 0.06))
        return c
    return f


# Matières communes : celles du pistolet « Goutte » (nacre rosée, cuivre clair, verre vert sombre, cristal vert).
NACRE = nacre_paint([(0, (232, 226, 222)), (0.30, (214, 206, 204)), (0.52, (178, 170, 174)), (0.62, (192, 182, 182)), (1, (110, 102, 110))],
                    tints=[(16, -6, 2), (2, -2, 14), (-10, 10, 4), (8, 6, -10)], amp=1.0)
NACRE_D = orient_paint([(0, (156, 146, 152)), (1, (78, 70, 80))])
CUIVRE = orient_paint([(0, (236, 172, 124)), (0.38, (198, 116, 70)), (0.62, (150, 80, 48)), (1, (84, 44, 30))])
FENETRE = window_paint(glass=(36, 92, 62), glass_edge=(14, 40, 28), coil=(130, 236, 120), coil_core=(214, 255, 196),
                       between=(22, 60, 40), turns=5)
LUEUR = orient_paint([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))])
VERRE = orient_paint([(0, (214, 230, 218)), (0.45, (170, 194, 180)), (1, (92, 110, 102))], back=(0, 6, 0))
CUIVRE_D = orient_paint([(0, (168, 96, 60)), (1, (70, 36, 24))])
OEIL = glass_ball_paint((120, 210, 140), (40, 120, 76), (12, 46, 30))


def materials(v):
    """8 colonnes, toujours dans cet ordre : 0 nacre, 1 nacre_d, 2 cuivre, 3 verre vert (fenêtre / œil / orbe),
    4 lueur (cristal), 5 verre dépoli ou cuivre sombre, 6 lame, 7 pied de la lame."""
    m = {"nacre": NACRE, "nacre_d": NACRE_D, "cuivre": CUIVRE}
    if v == "1":
        m["fenetre"] = FENETRE
        m["lueur"] = LUEUR
        m["verre"] = VERRE
        m["lame"] = orient_paint([(0, (240, 255, 244)), (0.28, (200, 250, 216)), (1, (108, 214, 152))])
        m["lame_b"] = orient_paint([(0, (236, 255, 226)), (1, (150, 255, 140))])
    elif v == "2":
        m["oeil"] = OEIL
        m["lueur"] = LUEUR
        m["cuivre_d"] = CUIVRE_D
        m["lame"] = nacre_paint([(0, (255, 254, 252)), (0.30, (242, 238, 246)), (1, (184, 186, 212))],
                                tints=[(6, -8, 4), (-4, 2, 10), (-8, 8, 0), (8, 4, -8)], amp=1.0, freq=(1.6, 1.0))
        m["lame_b"] = orient_paint([(0, (236, 255, 226)), (1, (150, 250, 150))])
    elif v == "3":
        m["fenetre"] = OEIL
        m["lueur"] = LUEUR
        m["cuivre_d"] = CUIVRE_D
        m["lame"] = core_blade_paint(edge=(236, 255, 240), mid=(196, 246, 212), core=(58, 150, 102), tip=(244, 255, 246))
        m["lame_b"] = orient_paint([(0, (236, 255, 226)), (1, (150, 255, 140))])
    else:
        m["orbe"] = glass_ball_paint((150, 236, 160), (52, 150, 92), (14, 54, 34))
        m["lueur"] = LUEUR
        m["cuivre_d"] = CUIVRE_D
        m["lame"] = orient_paint([(0, (246, 255, 228)), (0.28, (216, 250, 182)), (1, (128, 210, 104))])
        m["lame_b"] = orient_paint([(0, (240, 255, 212)), (1, (172, 255, 120))])
    assert len(m) == 8
    return m


# ---------------------------------------------------------------- style « esprit du jeu » (Knox Visitor 0.1, V1)
# Repeinte de la V1 « Goutte » pour le mod (2026-12-01), comme la soucoupe C « Sous la bâche » : alliage terne au
# lieu de la nacre blanche, cuivre oxydé avec du vert-de-gris, verre fumé, bobine à peine visible, cristal éteint ;
# grain par texel, marbrure, arêtes usées plus claires, dessous assombri (AO). Seule la lame allumée (une vraie
# lumière : LightStrength dans KV_Blade.txt) reste claire : cœur blanc chaud, bords vert pâle (saturation < 35 %).
# Mêmes 8 colonnes, dans le même ordre : le dépliage (uv) des .x ne change pas. Règles : pz-mod-docs/style-pz.md.
def _h2(ix, iy, seed):
    """Bruit blanc déterministe par texel (0..1)."""
    n = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _vnoise(x, y, seed):
    """Bruit de valeur lissé (0..1), une cellule par unité."""
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _h2(ix, iy, seed), _h2(ix + 1, iy, seed)
    c, d = _h2(ix, iy + 1, seed), _h2(ix + 1, iy + 1, seed)
    return lerp(lerp(a, b, fx), lerp(c, d, fx), fy)


def _fbm(x, y, seed):
    return 0.6 * _vnoise(x, y, seed) + 0.3 * _vnoise(x * 2.1, y * 2.1, seed + 7) + 0.1 * _vnoise(x * 4.3, y * 4.3, seed + 13)


ALU = [(0, (176, 172, 160)), (0.40, (160, 157, 147)), (0.70, (138, 135, 126)), (1, (100, 97, 91))]
ALU_D = [(0, (112, 109, 102)), (1, (58, 56, 52))]
CU = [(0, (150, 118, 86)), (0.50, (122, 94, 67)), (1, (82, 64, 48))]
VERDI = (96, 114, 98)
SOOT = (40, 37, 34)
DIRT = (104, 88, 66)

# nom : (peinture (u, v), grain en niveaux, marbrure, arêtes usées, vert-de-gris, crasse)
STYLE_V1 = {
    "nacre": (orient_paint(ALU), 5.0, 0.10, 0.14, 0.0, 0.22),
    "nacre_d": (orient_paint(ALU_D), 5.0, 0.08, 0.10, 0.0, 0.20),
    "cuivre": (orient_paint(CU), 5.0, 0.10, 0.16, 0.55, 0.15),
    "fenetre": (window_paint(glass=(52, 60, 55), glass_edge=(30, 34, 32), coil=(108, 126, 100), coil_core=(132, 148, 120),
                             between=(42, 50, 45), turns=5, hi=(104, 110, 104), hi_k=0.35), 3.5, 0.06, 0.0, 0.0, 0.0),
    "lueur": (orient_paint([(0, (150, 166, 148)), (0.5, (122, 138, 124)), (1, (80, 94, 82))]), 3.5, 0.06, 0.08, 0.0, 0.0),
    "verre": (orient_paint([(0, (138, 146, 140)), (0.45, (112, 120, 115)), (1, (70, 76, 73))]), 4.0, 0.08, 0.10, 0.0, 0.22),
    "lame": (orient_paint([(0, (188, 200, 182)), (0.35, (170, 200, 178)), (0.70, (142, 194, 160)), (1, (112, 178, 138))]),
             2.5, 0.03, 0.0, 0.0, 0.0),
    "lame_b": (orient_paint([(0, (186, 196, 176)), (1, (140, 176, 146))]), 2.5, 0.03, 0.0, 0.0, 0.0),
}


def materials_style(v="1"):
    """Matières de la V1 repeinte (mêmes noms et même ordre que materials("1"))."""
    assert v == "1", "seule la V1 « Goutte » est dans le mod"
    m = {name: STYLE_V1[name][0] for name in materials("1")}
    assert list(m) == list(materials("1"))
    return m


def texture_style(b):
    """Texture 128 x 128 de la V1 repeinte : chaque colonne peinte par materials_style, puis usée par texel."""
    img = [[(0, 0, 0, 255)] * TEX for _ in range(TEX)]
    for name in b.materials:
        paint, grain, mott, edge, verdi, dirt = STYLE_V1[name]
        ci = b.col[name]
        x0 = ci * COLW
        for y in range(TEX):
            v = min(1, max(0, ((y + 0.5) / TEX - 0.02) / 0.96))
            for x in range(COLW):
                ul = min(1, max(0, ((x + 0.5) - 2) / 12))
                c = paint(ul, v)
                # marbrure lente (taches de 4 à 10 texels)
                k = 1.0 + mott * (_fbm(x / 5.0 + ci * 3.1, y / 9.0, 31 + ci) - 0.5) * 2
                c = mulv(c, k)
                # arêtes : faces tournées vers le pommeau ou la pointe (bords des bagues, marches du profil)
                if edge:
                    e = smoothstep(0.30, 0.48, abs(ul - 0.5))
                    c = mixc(c, mulv(c, 1.18), edge / 0.16 * 0.9 * e * (1 - 0.6 * v))
                # vert-de-gris par plaques, surtout dans les creux (dessous)
                if verdi:
                    p = smoothstep(0.52, 0.78, _fbm(x / 3.0 + 11, y / 6.0, 41 + ci)) * (0.45 + 0.55 * v)
                    c = mixc(c, VERDI, verdi * p)
                # crasse et suie : taches sombres, plus fortes vers le dessous
                if dirt:
                    d = smoothstep(0.55, 0.85, _fbm(x / 4.0 + 5, y / 7.0, 53 + ci)) * (0.35 + 0.65 * v)
                    c = mixc(c, DIRT if (ci % 2) else SOOT, dirt * d)
                g = (_h2(x0 + x, y, 61) - 0.5) * 2 * grain
                c = (c[0] + g, c[1] + g, c[2] + g * 0.9)
                img[y][x0 + x] = clamp_rgb(c) + (255,)
    return img


# ---------------------------------------------------------------- construction du maillage
class Builder:
    def __init__(self, mats):
        self.materials = mats
        self.col = {n: i for i, n in enumerate(mats)}
        self.V, self.MAT, self.F, self.UVX = [], [], [], []

    def piece(self, verts, tris, mat, uvs=None, outward=None):
        """Ajoute une pièce. Fermée : faces orientées par le volume signé (positif = vers l'extérieur).
        Ouverte (outward donné) : chaque triangle est tourné du côté de outward(centre du triangle)."""
        def area2(t):
            n = cross(sub(verts[t[1]], verts[t[0]]), sub(verts[t[2]], verts[t[0]]))
            return math.sqrt(dot(n, n))
        tris = [t for t in tris if area2(t) > 1e-12]
        if outward is None:
            vol = sum(dot(verts[a], cross(verts[b], verts[c])) for a, b, c in tris)
            if vol < 0:
                tris = [(a, c, b) for a, b, c in tris]
        else:
            out = []
            for a, b, c in tris:
                n = cross(sub(verts[b], verts[a]), sub(verts[c], verts[a]))
                ctr = centroid([verts[a], verts[b], verts[c]])
                out.append((a, b, c) if dot(n, outward(ctr)) >= 0 else (a, c, b))
            tris = out
        base = len(self.V)
        self.V.extend(verts)
        self.MAT.extend([mat] * len(verts))
        self.UVX.extend(uvs if uvs is not None else [None] * len(verts))
        self.F.extend((a + base, b + base, c + base) for a, b, c in tris)

    def loft(self, rings, mat, smooth=True, caps=(True, True), closed=False, uvs=None, outward=None):
        """Relie des anneaux (même nombre de points). Un anneau réduit à un point devient un pôle. closed : le dernier
        anneau est relié au premier (tore). uvs : uv explicites par point (sinon uv d'orientation)."""
        verts, tris, uvl = [], [], []
        n = len(rings[0])

        def ids(ri):
            ring = rings[ri]
            if same(ring) and not closed:
                verts.append(ring[0]); uvl.append(uvs[ri][0] if uvs else None)
                return [len(verts) - 1] * n
            verts.extend(ring)
            uvl.extend(uvs[ri] if uvs else [None] * n)
            return list(range(len(verts) - n, len(verts)))

        if smooth:
            idx = [ids(i) for i in range(len(rings))]
            bands = list(zip(idx, idx[1:]))
            if closed:
                bands.append((idx[-1], idx[0]))
        else:
            bands = [(ids(i), ids(i + 1)) for i in range(len(rings) - 1)]
        for A, B in bands:
            for k in range(n):
                a0, a1, b0, b1 = A[k], A[(k + 1) % n], B[k], B[(k + 1) % n]
                tris += [(a0, a1, b1), (a0, b1, b0)]
        if not closed:
            for end, ring in ((0, rings[0]), (1, rings[-1])):
                if caps[end] and not same(ring):
                    c = len(verts)
                    verts.append(centroid(ring)); uvl.append(None)
                    verts.extend(ring); uvl.extend([None] * n)
                    for k in range(n):
                        p, q = c + 1 + k, c + 1 + (k + 1) % n
                        tris.append((c, q, p) if end == 0 else (c, p, q))
        self.piece(verts, tris, mat, uvs=uvl if uvs else None, outward=outward)

    def revolve(self, profile, mat, n=SEG, smooth=False, cx=0.0, cz=AXIS_Z):
        """Pièce ronde autour de l'axe ; profile = [(y, rayon), ...] de l'arrière vers l'avant."""
        self.loft([[radial(r, 2 * math.pi * k / n, y, cx, cz) for k in range(n)] for y, r in profile], mat, smooth=smooth)

    def blob(self, center, radii, mat, rings=4, n=8):
        """Ellipsoïde de demi-axes (ax, ay, az), axe des pôles selon Y."""
        cx, cy, cz = center; ax, ay, az = radii
        rs = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            y, rr = cy - ay * math.cos(a), math.sin(a)
            rs.append([(cx + ax * rr * math.cos(2 * math.pi * k / n), y, cz + az * rr * math.sin(2 * math.pi * k / n)) for k in range(n)])
        self.loft(rs, mat, smooth=True)

    def blob_z(self, center, radii, mat, rings=3, n=6):
        """Ellipsoïde dont l'axe des pôles est Z (pastille posée sur le dessus)."""
        cx, cy, cz = center; ax, ay, az = radii
        rs = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            z, rr = cz - az * math.cos(a), math.sin(a)
            rs.append([(cx + ax * rr * math.cos(2 * math.pi * k / n), cy + ay * rr * math.sin(2 * math.pi * k / n), z) for k in range(n)])
        self.loft(rs, mat, smooth=True)

    def pastille(self, center, th, radii, mat, rings=3, n=6):
        """Ellipsoïde posé sur la surface à l'angle th : demi-axes (travers, le long de Y, épaisseur radiale)."""
        cx, cy, cz = center; at, ay, ar = radii
        R = (math.cos(th), 0.0, math.sin(th)); Tg = (-math.sin(th), 0.0, math.cos(th))
        rs = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            h, rr = -ar * math.cos(a), math.sin(a)
            ring = []
            for k in range(n):
                ph = 2 * math.pi * k / n
                p = addv(center, addv(mulv(R, h), addv(mulv(Tg, at * rr * math.cos(ph)), (0.0, ay * rr * math.sin(ph), 0.0))))
                ring.append(p)
            rs.append(ring)
        self.loft(rs, mat, smooth=True)

    def tube_loop(self, path, radius, mat, n=5):
        """Tube fermé (anneau) le long d'une courbe fermée."""
        m = len(path)
        rings = []
        for i in range(m):
            p, a, b = path[i], path[i - 1], path[(i + 1) % m]
            T = unit(sub(b, a))
            ref = (0, 0, 1) if abs(T[2]) < 0.9 else (1, 0, 0)
            N = unit(cross(T, ref)); B = cross(T, N)
            rings.append([addv(p, addv(mulv(N, radius * math.cos(2 * math.pi * k / n)), mulv(B, radius * math.sin(2 * math.pi * k / n)))) for k in range(n)])
        self.loft(rings, mat, smooth=True, closed=True)

    def sweep(self, path, sizes, mat, n=12, p=2.6, lateral=(1.0, 0.0, 0.0), uvfun=None):
        """Pièce allongée le long d'un chemin : section en superellipse de demi-tailles (hx selon lateral, hd selon
        la profondeur). Bouts fermés. uvfun(i, point, ex/hx, ed/hd) -> uv explicite (optionnel)."""
        rings, uvs = [], []
        m = len(path)
        for i in range(m):
            a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
            T = unit(sub(b, a))
            N = unit(sub(lateral, mulv(T, dot(lateral, T))))
            B = cross(T, N)
            hx, hd = sizes[i]
            ring, uvr = [], []
            for k in range(n):
                ang = 2 * math.pi * (k + 0.5) / n
                c, s = math.cos(ang), math.sin(ang)
                ex = math.copysign(abs(c) ** (2 / p), c)
                ed = math.copysign(abs(s) ** (2 / p), s)
                pt = addv(path[i], addv(mulv(N, hx * ex), mulv(B, hd * ed)))
                ring.append(pt)
                if uvfun:
                    uvr.append(uvfun(i, pt, ex, ed))
            rings.append(ring); uvs.append(uvr)
        self.loft(rings, mat, smooth=True, uvs=uvs if uvfun else None)

    def bipyramid(self, y0, ym, y1, r, mat, n=6, cz=AXIS_Z, cx=0.0, phase=0.0):
        ring = [(cx + r * math.cos(2 * math.pi * k / n + phase), ym, cz + r * math.sin(2 * math.pi * k / n + phase)) for k in range(n)]
        self.loft([[(cx, y0, cz)] * n, ring, [(cx, y1, cz)] * n], mat, smooth=False)


class Body:
    """Profil r(y) tabulé (y croissant), écrasé sur les côtés par rx."""
    def __init__(self, pts, rx=1.0):
        self.pts = sorted(pts)
        self.rx = rx

    def r(self, y):
        p = self.pts
        if y <= p[0][0]: return p[0][1]
        for (y0, r0), (y1, r1) in zip(p, p[1:]):
            if y <= y1:
                return lerp(r0, r1, (y - y0) / (y1 - y0) if y1 > y0 else 0)
        return p[-1][1]

    def point(self, y, th, push=0.0):
        r = self.r(y) + push
        return (r * self.rx * math.cos(th), y, AXIS_Z + r * math.sin(th))

    def rings(self, ys, n=SEG):
        return [[self.point(y, 2 * math.pi * k / n) for k in range(n)] for y in ys]


def teardrop(y_tip, y_round, rmax, m, steps=26):
    """Goutte : pointe à y_tip, bout rond à y_round. Courbe x = cos t, r = sin t * sin^m(t/2)."""
    raw = []
    for i in range(steps + 1):
        t = math.pi * i / steps
        s = (1 - math.cos(t)) / 2
        raw.append((s, math.sin(t) * math.sin(t / 2) ** m))
    rm = max(r for _, r in raw)
    return [(y_tip + (y_round - y_tip) * s, rmax * r / rm) for s, r in raw]


def circle(center, axis, R, n=36):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = R * math.cos(a), R * math.sin(a)
        p = {'y': (c, 0.0, s), 'z': (c, s, 0.0), 'x': (0.0, c, s)}[axis]
        pts.append(addv(center, p))
    return pts


def window_patch(b, body, yc, thc, ay, ath, bulge, glass_mat, rim_mat, rim_r, K=3, M=14, base=0.00035, rim_n=3, rim_pts=16):
    """Fenêtre bombée posée sur le corps (suit sa courbure) + cadre en tube.
    uv : u = travers de la vitre (0 = bord haut), v = le long de l'axe (0 = côté pommeau)."""
    up_sign = 1.0
    zt = body.point(yc, thc - ath * 0.5)[2]; zb = body.point(yc, thc + ath * 0.5)[2]
    if zt > zb:
        up_sign = -1.0
    verts, uvs, tris = [], [], []
    verts.append(body.point(yc, thc, base + bulge)); uvs.append((0.5, 0.5))
    for k in range(1, K + 1):
        s = k / K
        h = base + bulge * math.sqrt(max(0.0, 1 - s * s))
        for j in range(M):
            ph = 2 * math.pi * j / M
            verts.append(body.point(yc + s * ay * math.cos(ph), thc + s * ath * math.sin(ph), h))
            uvs.append((0.5 + 0.5 * s * math.sin(ph) * up_sign, 0.5 + 0.5 * s * math.cos(ph)))
    for j in range(M):
        tris.append((0, 1 + j, 1 + (j + 1) % M))
    for k in range(1, K):
        A = 1 + (k - 1) * M; B = 1 + k * M
        for j in range(M):
            a0, a1, b0, b1 = A + j, A + (j + 1) % M, B + j, B + (j + 1) % M
            tris += [(a0, b0, b1), (a0, b1, a1)]
    b.piece(verts, tris, glass_mat, uvs=uvs, outward=lambda p: (p[0], 0.0, p[2] - AXIS_Z))
    path = [body.point(yc + ay * 1.03 * math.cos(2 * math.pi * j / rim_pts), thc + ath * 1.03 * math.sin(2 * math.pi * j / rim_pts), base + rim_r * 0.5)
            for j in range(rim_pts)]
    b.tube_loop(path, rim_r, rim_mat, n=rim_n)


def round_blade(b, y0, r_of_y, tip_len, mat, n=14, straight=(), tip_steps=5, ogive=False):
    """Lame ronde de y0 à TIP_Y : rayon r_of_y(y) ; bout arrondi (ou en ogive) sur tip_len."""
    ys = [y0] + list(straight) + [TIP_Y - tip_len]
    prof = [(y, r_of_y(y)) for y in ys]
    r_end = r_of_y(TIP_Y - tip_len)
    for i in range(1, tip_steps + 1):
        a = math.pi / 2 * i / tip_steps
        if ogive:   # ogive : le rayon tombe en arc, la pointe est fine
            t = i / tip_steps
            prof.append((TIP_Y - tip_len + tip_len * t, r_end * math.sqrt(max(0.0, 1 - t ** 1.6))))
        else:
            prof.append((TIP_Y - tip_len + tip_len * math.sin(a), r_end * math.cos(a)))
    b.loft([[radial(r, 2 * math.pi * k / n, y) for k in range(n)] for y, r in prof], mat, smooth=True)


# ================================================================ les variantes
def build_v1(b, lit):
    """« Goutte » : pommeau en goutte (bout rond en bas) avec deux fenêtres ovales où l'on voit la bobine verte,
    filet de cuivre sur le dessus, anneau de cuivre au bout ; poignée de nacre fine à trois points ; bague de cuivre,
    cône de verre dépoli, halo de cuivre debout tenu par trois tiges, cristal vert."""
    tear = teardrop(0.004, -0.092, 0.0192, 1.9, steps=16)
    grip = 0.0112

    tbody = Body(tear)

    def rr(y):   # maximum adouci entre la goutte et la poignée (raccord sans arête)
        if y > 0.004:
            return grip
        t = tbody.r(y)
        if y <= -0.078:
            return t
        k = 0.0016
        return (t + grip + math.sqrt((t - grip) ** 2 + k * k)) / 2
    ys = sorted(set([round(p[0], 6) for p in tear if p[0] <= -0.030] + [-0.022, -0.012, 0.004, 0.098, 0.106]))
    prof = [(y, 0.0 if y <= -0.092 + 1e-9 else rr(y)) for y in ys]
    body = Body(prof)
    b.loft(body.rings([p[0] for p in prof]), "nacre", smooth=True)
    # fenêtres ovales sur les deux côtés du pommeau
    for thc in (0.0, math.pi):
        window_patch(b, body, -0.0645, thc, 0.0140, 0.64, 0.0010, "fenetre", "cuivre", 0.00085)
    # filet de cuivre sur le dessus de la goutte (couture de la coque, comme le pistolet)
    path = [body.point(y, -math.pi / 2, 0.0002) for y in [-0.0885 + 0.0072 * i for i in range(8)]]
    b.sweep(path, [(0.0007, 0.0006)] * len(path), "cuivre", n=4, p=2.0)
    # anneau de cuivre pendu au bout du pommeau (comme la détente en anneau du pistolet)
    b.tube_loop(circle((0.0, -0.0972, AXIS_Z), 'x', 0.0058, n=10), 0.0013, "cuivre", n=4)
    # trois points de chaque côté de la poignée (comme la crosse du pistolet)
    for y in (-0.008, 0.020, 0.048):
        for sx in (-1, 1):
            b.blob((sx * grip, y, AXIS_Z), (0.0010, 0.0022, 0.0022), "nacre_d", rings=3, n=5)
    # bague de cuivre puis cône de verre dépoli
    b.revolve([(0.098, 0.0112), (0.0990, 0.0124), (0.1090, 0.0124), (0.1100, 0.0108)], "cuivre")
    b.revolve([(0.109, 0.0106), (0.112, 0.0110), (0.130, 0.0124), (0.146, 0.0150), (0.1475, 0.0138), (0.1475, 0.0085)], "verre")
    # halo de cuivre debout devant la bouche, tenu par trois fines tiges
    b.tube_loop(circle((0.0, 0.1520, AXIS_Z), 'y', 0.0178, n=24), 0.0019, "cuivre", n=4)
    for k in range(3):
        a = 2 * math.pi * k / 3 - math.pi / 2
        p0 = radial(0.0140, a, 0.1465); p1 = radial(0.0172, a, 0.1515)
        b.sweep([p0, p1], [(0.0006, 0.0006)] * 2, "cuivre", n=5, p=2.0, lateral=(-math.sin(a), 0, math.cos(a)))
    # cristal vert dans la bouche
    b.bipyramid(0.138, 0.1490, 0.1620, 0.0058, "lueur", n=6)
    if lit:
        b.revolve([(0.140, 0.0078), (0.154, 0.0092)], "lame_b", n=12, smooth=True)
        round_blade(b, 0.150, lambda y: 0.0105, 0.046, "lame", n=14, ogive=True, tip_steps=5)
    return 0.150


def build_v2(b, lit):
    """« Halo » : corps de nacre en sablier, œil de verre vert serti de cuivre au pommeau, deux bagues de cuivre ;
    au-dessus d'un collier de cuivre, deux bras de nacre (dessus et dessous) tiennent un anneau de cuivre debout ;
    cristal vert entre les bras. Allumé : la lame naît du cristal et passe dans l'anneau."""
    prof = [(-0.0800, 0.0104), (-0.0785, 0.0134), (-0.0740, 0.0150), (-0.0640, 0.0151), (-0.0500, 0.0138),
            (-0.0250, 0.0120), (0.0150, 0.0112), (0.0550, 0.0120), (0.0800, 0.0136), (0.0940, 0.0138), (0.1000, 0.0122)]
    body = Body(prof)
    b.loft(body.rings([p[0] for p in prof]), "nacre", smooth=True)
    # œil de verre vert au pommeau, serti d'un anneau de cuivre
    b.blob((0.0, -0.0806, AXIS_Z), (0.0096, 0.0042, 0.0096), "oeil", rings=4, n=14)
    b.tube_loop(circle((0.0, -0.0800, AXIS_Z), 'y', 0.0104, n=16), 0.0013, "cuivre", n=4)
    # deux fines bagues de cuivre sur la poignée (là où les mains s'arrêtent)
    for y in (-0.052, 0.084):
        r = body.r(y) + 0.0002
        b.revolve([(y - 0.0016, r), (y, r + 0.0011), (y + 0.0016, r)], "cuivre")
    # collier de cuivre
    b.revolve([(0.0960, 0.0128), (0.0975, 0.0146), (0.1060, 0.0146), (0.1080, 0.0118)], "cuivre")
    # deux bras de nacre, dessus (-Z) et dessous (+Z)
    arm = [(0.1030, 0.0060), (0.1130, 0.0134), (0.1260, 0.0192), (0.1420, 0.0213), (0.1570, 0.0206), (0.1685, 0.0186)]
    sizes = [(0.0062, 0.0042), (0.0060, 0.0040), (0.0055, 0.0036), (0.0048, 0.0032), (0.0041, 0.0028), (0.0036, 0.0025)]
    for sgn in (-1, 1):
        b.sweep([(0.0, y, AXIS_Z + sgn * d) for y, d in arm], sizes, "nacre", n=8, p=2.4)
        b.blob((0.0, 0.1690, AXIS_Z + sgn * 0.0186), (0.0030, 0.0030, 0.0030), "cuivre", rings=3, n=6)
    # l'anneau de cuivre debout
    b.tube_loop(circle((0.0, 0.1690, AXIS_Z), 'y', 0.0186, n=24), 0.0021, "cuivre", n=5)
    # tige de cuivre et cristal vert entre les bras
    b.revolve([(0.1070, 0.0024), (0.1170, 0.0018)], "cuivre_d", n=6)
    b.bipyramid(0.1135, 0.1250, 0.1395, 0.0052, "lueur", n=6, phase=math.pi / 6)
    if lit:
        b.blob((0.0, 0.1330, AXIS_Z), (0.0086, 0.0110, 0.0086), "lame_b", rings=5, n=12)
        round_blade(b, 0.138, lambda y: lerp(0.0112, 0.0068, smoothstep(0.15, 0.62, y)), 0.012, "lame", n=14,
                    straight=(0.20, 0.30, 0.40, 0.50), tip_steps=4)
    return 0.138


V3_TIP, V3_MOUTH = -0.104, 0.124


def v3_env(y):
    """Enveloppe du coquillage : 0 à la pointe (pommeau), 0,016 à la bouche."""
    s = min(1.0, max(0.0, (y - V3_TIP) / (V3_MOUTH - V3_TIP)))
    return 0.0160 * s ** 0.35


def build_v3(b, lit):
    """« Coquillage » : coquille à tours empilés (de plus en plus larges vers la bouche, coutures un peu penchées
    comme une spirale) ; rangée de pores de verre vert sertis de cuivre sur le dessus (comme un ormeau) ; bouche
    évasée d'un côté, bordée de cuivre, fond de verre vert lumineux. Allumé : lame plate, cœur plus sombre."""
    n = 14
    # coutures : la première après la pointe, puis tours de plus en plus longs (raison 1,10)
    L0 = (V3_MOUTH - (-0.088)) * 0.1 / (1.1 ** 8 - 1)
    sut = [-0.088]
    for k in range(8):
        sut.append(sut[-1] + L0 * 1.1 ** k)
    sut[-1] = V3_MOUTH

    def suture_y(j, th):
        if j == 0 or j == len(sut) - 1:
            return sut[j]
        L = (sut[j] - sut[j - 1] + sut[j + 1] - sut[j]) / 2
        return sut[j] + 0.30 * L * math.sin(th + 0.9 * j)

    def bump(t):
        return 0.80 + 0.20 * math.sin(math.pi * min(1.0, t ** 0.8))

    def whorl(ya_f, yb_f, ts, mat, pole=False):
        rings = []
        for t in ts:
            ring = []
            for k in range(n):
                th = 2 * math.pi * k / n
                ya, yb = ya_f(th), yb_f(th)
                y = lerp(ya, yb, t)
                r = 0.0 if (pole and t == 0) else v3_env(y) * bump(t)
                ring.append(radial(r, th, y))
            rings.append(ring)
        b.loft(rings, mat, smooth=True)

    # pointe (pommeau) : petit cône bombé jusqu'à la première couture
    whorl(lambda th: V3_TIP, lambda th: suture_y(0, th), (0.0, 0.45, 1.0), "nacre", pole=True)
    for j in range(len(sut) - 1):
        whorl(lambda th, j=j: suture_y(j, th), lambda th, j=j: suture_y(j + 1, th), (0.0, 0.35, 0.7, 1.0), "nacre")
    # pores de verre vert sur le haut du flanc, au ventre des tours 3 à 7 (comme les trous d'un ormeau)
    th = -math.pi / 2 + 0.8
    for j in range(3, 8):
        ya, yb = suture_y(j, th), suture_y(j + 1, th)
        y = lerp(ya, yb, 0.45)
        r = v3_env(y) * bump(0.45)
        b.pastille(radial(r - 0.0004, th, y), th, (0.0040, 0.0042, 0.0011), "cuivre")
        b.pastille(radial(r + 0.0002, th, y), th, (0.0026, 0.0028, 0.0012), "lueur")
    # bouche évasée (plus large et plus haute du côté th0), bord de cuivre
    m = 18
    th0 = -math.pi / 2 + 0.7
    outer_b, outer_e, inner_e, inner_b, rim = [], [], [], [], []
    rb = v3_env(V3_MOUTH) * 0.80
    for k in range(m):
        th = 2 * math.pi * k / m
        w = 0.5 + 0.5 * math.cos(th - th0)
        ye = 0.1390 + 0.0095 * w
        re = 0.0172 + 0.0062 * w
        outer_b.append(radial(rb + 0.0002, th, V3_MOUTH - 0.0010))
        outer_e.append(radial(re, th, ye))
        inner_e.append(radial(re - 0.0017, th, ye - 0.0004))
        inner_b.append(radial(rb - 0.0024, th, V3_MOUTH + 0.0020))
        rim.append(radial(re - 0.0006, th, ye + 0.0001))
    b.loft([outer_b, outer_e, inner_e, inner_b], "nacre", smooth=False, closed=True)
    b.tube_loop(rim, 0.0011, "cuivre", n=4)
    # fond de la bouche : verre vert lumineux
    b.revolve([(V3_MOUTH - 0.0005, 0.0112), (0.1290, 0.0110), (0.1330, 0.0084), (0.1350, 0.0)], "lueur", n=14, smooth=True)
    if lit:
        y0 = 0.128
        path_y = [y0, 0.150, 0.300, 0.450, 0.555, 0.600, 0.624, 0.6365, TIP_Y]
        sizes = [(0.0046, 0.0096), (0.0056, 0.0126), (0.0056, 0.0126), (0.0055, 0.0123), (0.0052, 0.0116),
                 (0.0046, 0.0099), (0.0034, 0.0070), (0.0018, 0.0036), (0.0003, 0.0005)]
        path = [(0.0, y, AXIS_Z) for y in path_y]

        def uvfun(i, pt, ex, ed):
            # u = travers de la lame (selon Z), v = de la base à la pointe
            return (0.5 - 0.5 * ed, (pt[1] - y0) / (TIP_Y - y0))
        b.sweep(path, sizes, "lame", n=12, p=2.3, uvfun=uvfun)
    return 0.128


def build_v4(b, lit):
    """« Orbe » : perle de nacre au pommeau, poignée de nacre où s'enroule un fil de cuivre (six tours), coupe de
    cuivre, sphère de verre vert tenue par trois pétales de cuivre (comme un calice). Allumé : la lame sort du haut de la sphère."""
    # perle du pommeau et bague de cuivre
    b.blob((0.0, -0.0740, AXIS_Z), (0.0142, 0.0140, 0.0142), "nacre", rings=8, n=16)
    b.revolve([(-0.0640, 0.0112), (-0.0620, 0.0128), (-0.0575, 0.0128), (-0.0555, 0.0112)], "cuivre")
    # poignée lisse
    b.revolve([(-0.0600, 0.0110), (0.1000, 0.0110)], "nacre", smooth=True)
    # fil de cuivre enroulé (hélice)
    turns, ya, yb, R = 6, -0.046, 0.082, 0.0117
    npts = turns * 10 + 1
    path = []
    for i in range(npts):
        t = i / (npts - 1)
        th = 2 * math.pi * turns * t - math.pi / 2
        path.append(radial(R, th, lerp(ya, yb, t)))
    b.sweep(path, [(0.0013, 0.0010)] * npts, "cuivre", n=4, p=2.0, lateral=(0.0, 1.0, 0.0))
    # coupe de cuivre
    b.revolve([(0.0960, 0.0110), (0.1000, 0.0118), (0.1120, 0.0128), (0.1170, 0.0134), (0.1185, 0.0118)], "cuivre")
    # sphère de verre vert
    b.blob((0.0, 0.1320, AXIS_Z), (0.0150, 0.0150, 0.0150), "orbe", rings=9, n=16)
    # trois pétales de cuivre (calice)
    for k in range(3):
        a = 2 * math.pi * k / 3 - math.pi / 2
        pts = [(0.0134, 0.1160), (0.0152, 0.1235), (0.0163, 0.1300), (0.0161, 0.1345), (0.0154, 0.1378)]
        path = [radial(r, a, y) for r, y in pts]
        sizes = [(0.0046, 0.0010), (0.0056, 0.0010), (0.0050, 0.0010), (0.0034, 0.0009), (0.0008, 0.0007)]
        b.sweep(path, sizes, "cuivre", n=6, p=2.2, lateral=(-math.sin(a), 0.0, math.cos(a)))
    if lit:
        b.revolve([(0.1400, 0.0092), (0.1500, 0.0108), (0.1540, 0.0100)], "lame_b", n=12, smooth=True)
        round_blade(b, 0.146, lambda y: 0.0100, 0.0100, "lame", n=14, tip_steps=4)
    return 0.146


VARIANTS = {
    "1": ("Goutte", build_v1),
    "2": ("Halo", build_v2),
    "3": ("Coquillage", build_v3),
    "4": ("Orbe", build_v4),
}


# ---------------------------------------------------------------- sorties
def normals(V, F):
    acc = [[0.0, 0.0, 0.0] for _ in V]
    for a, b_, c in F:
        n = cross(sub(V[b_], V[a]), sub(V[c], V[a]))
        for i in (a, b_, c):
            for k in range(3):
                acc[i][k] += n[k]
    out = []
    for n in acc:
        l = math.sqrt(dot(n, n))
        out.append(tuple(c / l for c in n) if l > 0 else (0.0, 0.0, -1.0))
    return out


def compute_uv(b, N):
    """Colonne de la matière ; dans la colonne : uv explicites, ou orientation (u = avant/arrière, v = haut/bas)."""
    UV = []
    for m, n, ex in zip(b.MAT, N, b.UVX):
        col = b.col[m]
        if ex is not None:
            ul, v = ex
        else:
            ul, v = 0.5 + 0.40 * n[1], 0.03 + 0.94 * (n[2] + 1) / 2
        ul = min(1.0, max(0.0, ul))
        u = (col * COLW + 2 + 12 * ul) / TEX
        v = 0.02 + 0.96 * min(1.0, max(0.0, v))
        UV.append((u, v))
    return UV


def texture(b):
    img = [[(0, 0, 0, 255)] * TEX for _ in range(TEX)]
    for name, paint in b.materials.items():
        x0 = b.col[name] * COLW
        for y in range(TEX):
            v = ((y + 0.5) / TEX - 0.02) / 0.96
            for x in range(COLW):
                ul = ((x + 0.5) - 2) / 12
                img[y][x0 + x] = clamp_rgb(paint(min(1, max(0, ul)), min(1, max(0, v)))) + (255,)
    return img


def write_x(path, V, F, N, UV, name, texname):
    L = ["xof 0303txt 0032"]
    L += TEMPLATES.strip("\n").split("\n")
    L += ["", f"Material {name}_Material {{", " 1.000000;1.000000;1.000000;1.000000;;", " 9.999999;",
          " 0.000000;0.000000;0.000000;;", " 0.000000;0.000000;0.000000;;", "", " TextureFilename {",
          f'  "{texname}.png";', " }", "}", "", f"Frame {name} {{", " ", "", " FrameTransformMatrix {",
          "  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;",
          " }", "", f" Mesh {name} {{", f"  {len(V)};"]
    def rows(items, fmt, indent):
        return [indent + fmt(it) + (";;" if i == len(items) - 1 else ";,") for i, it in enumerate(items)]
    f6 = lambda t: ";".join(f"{c:.6f}" for c in t)
    tri = lambda t: "3;" + ",".join(str(i) for i in t)
    L += rows(V, f6, "  ")
    L += [f"  {len(F)};"] + rows(F, tri, "  ")
    L += ["", "  MeshNormals {", f"   {len(N)};"] + rows(N, f6, "   ")
    L += [f"   {len(F)};"] + rows(F, tri, "   ") + ["  }"]
    L += ["", "  MeshMaterialList {", "   1;", f"   {len(F)};"]
    L += ["   0" + (";" if i == len(F) - 1 else ",") for i in range(len(F))]
    L += [f"   {{ {name}_Material }}", "  }"]
    L += ["", "  MeshTextureCoords c1 {", f"   {len(UV)};"] + rows(UV, f6, "   ") + ["  }", " }", "}", ""]
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(L))


def write_png(path, img):
    h, w = len(img), len(img[0])
    raw = b"".join(b"\x00" + bytes(c for p in row for c in p) for row in img)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


TEMPLATES = """
template ColorRGBA {
 <35ff44e0-6c7c-11cf-8f52-0040333594a3>
 FLOAT red;
 FLOAT green;
 FLOAT blue;
 FLOAT alpha;
}

template ColorRGB {
 <d3e16e81-7835-11cf-8f52-0040333594a3>
 FLOAT red;
 FLOAT green;
 FLOAT blue;
}

template Material {
 <3d82ab4d-62da-11cf-ab39-0020af71e433>
 ColorRGBA faceColor;
 FLOAT power;
 ColorRGB specularColor;
 ColorRGB emissiveColor;
 [...]
}

template TextureFilename {
 <a42790e1-7810-11cf-8f52-0040333594a3>
 STRING filename;
}

template Frame {
 <3d82ab46-62da-11cf-ab39-0020af71e433>
 [...]
}

template Matrix4x4 {
 <f6f23f45-7686-11cf-8f52-0040333594a3>
 array FLOAT matrix[16];
}

template FrameTransformMatrix {
 <f6f23f41-7686-11cf-8f52-0040333594a3>
 Matrix4x4 frameMatrix;
}

template Vector {
 <3d82ab5e-62da-11cf-ab39-0020af71e433>
 FLOAT x;
 FLOAT y;
 FLOAT z;
}

template MeshFace {
 <3d82ab5f-62da-11cf-ab39-0020af71e433>
 DWORD nFaceVertexIndices;
 array DWORD faceVertexIndices[nFaceVertexIndices];
}

template Mesh {
 <3d82ab44-62da-11cf-ab39-0020af71e433>
 DWORD nVertices;
 array Vector vertices[nVertices];
 DWORD nFaces;
 array MeshFace faces[nFaces];
 [...]
}

template MeshNormals {
 <f6f23f43-7686-11cf-8f52-0040333594a3>
 DWORD nNormals;
 array Vector normals[nNormals];
 DWORD nFaceNormals;
 array MeshFace faceNormals[nFaceNormals];
}

template MeshMaterialList {
 <f6f23f42-7686-11cf-8f52-0040333594a3>
 DWORD nMaterials;
 DWORD nFaceIndexes;
 array DWORD faceIndexes[nFaceIndexes];
 [Material <3d82ab4d-62da-11cf-ab39-0020af71e433>]
}

template Coords2d {
 <f6f23f44-7686-11cf-8f52-0040333594a3>
 FLOAT u;
 FLOAT v;
}

template MeshTextureCoords {
 <f6f23f40-7686-11cf-8f52-0040333594a3>
 DWORD nTextureCoords;
 array Coords2d textureCoords[nTextureCoords];
}
"""


def build(var, lit):
    title, fn = VARIANTS[var]
    b = Builder(materials(var))
    emit = fn(b, lit)
    return b, emit


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or args[0] not in VARIANTS:
        sys.exit(__doc__)
    var = args[0]
    out = args[1] if len(args) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    tex_name = f"sabre_v{var}"
    for lit in (False, True):
        b, emit = build(var, lit)
        N = normals(b.V, b.F)
        UV = compute_uv(b, N)
        name = f"sabre_v{var}" + ("_lit" if lit else "")
        write_x(os.path.join(out, name + ".x"), b.V, b.F, N, UV, name, tex_name)
        xs = [p[0] for p in b.V]; ys = [p[1] for p in b.V]; zs = [p[2] for p in b.V]
        print(f"V{var} {VARIANTS[var][0]} {'allumé' if lit else 'éteint'} : {len(b.V)} sommets, {len(b.F)} triangles ; "
              f"x {min(xs):+.4f}..{max(xs):+.4f}  y {min(ys):+.4f}..{max(ys):+.4f}  z {min(zs):+.4f}..{max(zs):+.4f} ; "
              f"sortie de la lame y = {emit:.3f}")
    write_png(os.path.join(out, tex_name + ".png"), texture(b))


if __name__ == "__main__":
    main()
