"""Pistolet d'origine « Nacre et verre » (pistolet de politesse, pièce à conviction K-7) : modèle DirectX .x et
texture palette, en trois variantes. Python standard seulement.

Usage : python3 -I -B make_origin_model.py <1|1n|2|3> <dossier .../42> [NomDuModele]
  écrit <42>/media/models_X/KnoxVisitor/<Nom>.x et <42>/media/textures/KnoxVisitor/<Nom>.png
  (nom par défaut : VisitorRay).
  1 = la Goutte du mod, texture « esprit du jeu » (alliage terne, cuivre oxydé, verre fumé) ; 1n = la même Goutte
  avec la nacre d'origine (page de choix) ; les deux ont le même .x, octet pour octet.

Mêmes contraintes que make_model.py (pistolet actuel), pour reprendre les mêmes points d'attache :
  - repère du pistolet M9 du jeu : +Y = avant (canon), +Z = BAS (crosse), X = côtés ; unités du jeu ;
  - crosse au même endroit que celle du M9 (haut de la crosse vers y = 0,02 ; z = -0,02), axe du canon z = -0,026 ;
  - bout du canon (attache « muzzle ») : voir MUZZLE de chaque variante ;
  - texture 128 x 128 RGBA, 8 colonnes de 16 px (une par matière), lue avec v = 0 en haut ;
  - faces tournées vers l'extérieur (volume signé positif, comme le M9) ; 2 000 à 3 000 triangles.

Nouveau par rapport à make_model.py : dans sa colonne, une matière peut être une petite image en 2D.
  - matières « orientation » (nacre, cuivre...) : v = orientation verticale de la face (haut = haut de la colonne),
    u = orientation avant/arrière : la nacre change un peu de teinte selon la face (irisation peinte, sans reflet) ;
  - matière « fenetre » : u et v suivent la position sur la vitre (v le long du canon) : la bobine verte, les spires
    et le reflet du verre sont peints dans la colonne.
"""
import math, os, struct, sys, zlib

AXIS_Z = -0.026
SEG = 16
TEX = 128
COLW = 16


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


# ---------------------------------------------------------------- couleurs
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


def hsh(*v):
    x = 0
    for k in v:
        x = (x * 1000003) ^ (int(k * 977) & 0xffffffff)
        x = (x ^ (x >> 13)) * 0x5bd1e995 & 0xffffffff
    x ^= x >> 15
    return (x & 0xffff) / 65535.0


def orient_paint(stops, back=None, front=None):
    """u (0 = face tournée vers l'arrière, 1 = vers l'avant) teinte la couleur : irisation peinte.
    back / front = décalages RVB ajoutés aux extrémités (la moitié centrale reste neutre)."""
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
    """Nacre irisée peinte (sans reflet) : la luminosité suit v (orientation verticale de la face) ; la teinte
    glisse doucement entre plusieurs couleurs pastel selon l'orientation (u = avant/arrière, v = haut/bas),
    comme l'irisation d'un coquillage qui change avec la courbure. tints : décalages RVB, amp : force (0..1)."""
    n = len(tints)
    def f(u, v):
        c = grad(stops, v)
        t = (freq[0] * v + freq[1] * u + phase) % 1.0 * n
        k = int(t); w = t - k
        w = w * w * (3 - 2 * w)
        d = mixc(tints[k % n], tints[(k + 1) % n], w)
        lumk = 0.55 + 0.45 * (1 - v)          # irisation plus visible sur les faces éclairées
        return tuple(c[i] + d[i] * amp * lumk for i in range(3))
    return f


def window_paint(glass, glass_edge, coil, coil_core, between, turns, hi=(214, 236, 220), hi_k=0.38):
    """Petite image de la vitre : u = travers (0 = bord haut), v = le long du canon (0 = arrière).
    Une bobine vue à travers le verre : spires vertes lumineuses, verre sombre entre elles, reflet en haut."""
    def f(u, v):
        e = min(1.0, abs(u - 0.5) * 2)                       # 0 au milieu, 1 au bord
        base = mixc(glass, glass_edge, e ** 1.6)
        ph = (v * turns) % 1.0
        d = abs(ph - 0.5) * 2                                # 0 au centre d'une spire
        inner = 1 - e ** 2                                   # la bobine se voit au milieu de la vitre
        if 0.12 < v < 0.88 and d < 0.55:
            k = (1 - d / 0.55) * inner
            c = mixc(between, coil, min(1, k * 1.5))
            if d < 0.18 and inner > 0.5:
                c = mixc(c, coil_core, 0.6)
            base = mixc(base, c, min(1.0, 0.25 + inner))
        elif 0.12 < v < 0.88:
            base = mixc(base, between, inner * 0.7)
        if 0.14 < u < 0.30 and 0.18 < v < 0.70:              # reflet du verre (peint)
            base = mixc(base, hi, hi_k)
        return base
    return f


def belt_paint(glass, glass_edge, coil, coil_core, between, turns, hi=(214, 236, 220)):
    """Vitre en ceinture : u = orientation (0 = face vers le haut), v = le long du canon."""
    def f(u, v):
        top = 1 - u
        base = mixc(glass_edge, glass, 0.35 + 0.65 * math.sin(math.pi * min(1, u * 1.1)))
        ph = (v * turns) % 1.0
        d = abs(ph - 0.5) * 2
        if 0.10 < v < 0.90 and d < 0.5:
            k = 1 - d / 0.5
            c = mixc(between, coil, min(1, k * 1.6))
            if d < 0.16:
                c = mixc(c, coil_core, 0.55)
            base = mixc(base, c, 0.85)
        elif 0.10 < v < 0.90:
            base = mixc(base, between, 0.55)
        if top > 0.78 and 0.15 < v < 0.85:
            base = mixc(base, hi, 0.45)
        return base
    return f


# ---------------------------------------------------------------- construction du maillage
class Builder:
    def __init__(self, materials, uvmode):
        self.materials = materials          # nom -> peintre(u, v)
        self.col = {n: i for i, n in enumerate(materials)}
        self.uvmode = uvmode                # nom -> 'orient' | 'explicit'
        self.V, self.MAT, self.F, self.UVX = [], [], [], []
        self.thick = 1.0                    # > 1 : pièces fines grossies (seulement pour dessiner l'icône)

    def piece(self, verts, tris, mat, uvs=None, outward=None):
        """Ajoute une pièce. Fermée : faces orientées par le volume signé (positif = vers l'extérieur, comme le M9).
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

    # -------------------------------------------------- primitives
    def loft(self, rings, mat, smooth=True, caps=(True, True), closed=False, uvs=None):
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
        self.piece(verts, tris, mat, uvs=uvl if uvs else None)

    def ellipsoid(self, center, ry, r, mat, rx=1.0, rings=10, n=SEG):
        if r < 0.003:
            ry, r = ry * self.thick ** 0.5, r * self.thick ** 0.5
        cx, cy, cz = center
        rs = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            y, rr = cy - ry * math.cos(a), r * math.sin(a)
            rs.append([(cx + rr * rx * math.cos(2 * math.pi * k / n), y, cz + rr * math.sin(2 * math.pi * k / n)) for k in range(n)])
        self.loft(rs, mat, smooth=True)

    def revolve(self, profile, mat, rx=1.0, n=SEG, smooth=False, cz=AXIS_Z):
        self.loft([[(r * rx * math.cos(2 * math.pi * k / n), y, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
                   for y, r in profile], mat, smooth=smooth)

    def tube_loop(self, path, radius, mat, n=6):
        """Tube fermé (anneau) le long d'une courbe fermée."""
        radius *= self.thick
        m = len(path)
        rings = []
        for i in range(m):
            p, a, b = path[i], path[i - 1], path[(i + 1) % m]
            T = unit(sub(b, a))
            ref = (0, 0, 1) if abs(T[2]) < 0.9 else (1, 0, 0)
            N = unit(cross(T, ref)); B = cross(T, N)
            rings.append([addv(p, addv(mulv(N, radius * math.cos(2 * math.pi * k / n)), mulv(B, radius * math.sin(2 * math.pi * k / n)))) for k in range(n)])
        self.loft(rings, mat, smooth=True, closed=True)

    def sweep(self, path, sizes, mat, n=12, p=2.6, lateral=(1.0, 0.0, 0.0)):
        """Pièce allongée le long d'un chemin (dans le plan YZ) : section en superellipse de demi-tailles
        (hx selon X, hd selon la profondeur). Bouts fermés."""
        if max(max(s_) for s_ in sizes) < 0.002:
            sizes = [(hx * self.thick, hd * self.thick) for hx, hd in sizes]
        rings = []
        m = len(path)
        for i in range(m):
            a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
            T = unit(sub(b, a))
            N = unit(sub(lateral, mulv(T, dot(lateral, T))))
            B = cross(T, N)
            hx, hd = sizes[i]
            ring = []
            for k in range(n):
                ang = 2 * math.pi * (k + 0.5) / n
                c, s = math.cos(ang), math.sin(ang)
                ex = hx * math.copysign(abs(c) ** (2 / p), c)
                ed = hd * math.copysign(abs(s) ** (2 / p), s)
                ring.append(addv(path[i], addv(mulv(N, ex), mulv(B, ed))))
            rings.append(ring)
        self.loft(rings, mat, smooth=True)

    def bipyramid(self, y0, ym, y1, r, mat, n=6, cz=AXIS_Z, cx=0.0, phase=0.0):
        ring = [(cx + r * math.cos(2 * math.pi * k / n + phase), ym, cz + r * math.sin(2 * math.pi * k / n + phase)) for k in range(n)]
        self.loft([[(cx, y0, cz)] * n, ring, [(cx, y1, cz)] * n], mat, smooth=False)

    def slab(self, poly, half, mat, x=0.0):
        n = len(poly)
        front = [(x + half, y, z) for y, z in poly]
        back = [(x - half, y, z) for y, z in poly]
        verts, tris = [], []
        for pts, rev in ((front, False), (back, True)):
            c = len(verts)
            verts.append(centroid(pts)); verts.extend(pts)
            for k in range(n):
                p_, q = c + 1 + k, c + 1 + (k + 1) % n
                tris.append((c, q, p_) if rev else (c, p_, q))
        for k in range(n):
            f0, f1, b0, b1 = front[k], front[(k + 1) % n], back[k], back[(k + 1) % n]
            s = len(verts)
            verts += [f0, f1, b0, b1]
            tris += [(s + 1, s, s + 2), (s + 1, s + 2, s + 3)]
        self.piece(verts, tris, mat)


# ---------------------------------------------------------------- corps de révolution
class Body:
    """Profil r(y) tabulé (y croissant), écrasé sur les côtés par rx. Pôles aux deux bouts."""
    def __init__(self, pts, rx):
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
    """Goutte : pointe à y_tip, bout rond à y_round. Courbe x = cos t, r = sin t * sin^m(t/2), t de 0 (pointe) à pi."""
    pts = []
    raw = []
    for i in range(steps + 1):
        t = math.pi * i / steps
        s = (1 - math.cos(t)) / 2
        raw.append((s, math.sin(t) * math.sin(t / 2) ** m))
    rm = max(r for _, r in raw)
    for s, r in raw:
        pts.append((y_tip + (y_round - y_tip) * s, rmax * r / rm))
    return pts


def spindle(y0, y1, rmax, e=0.75, steps=26):
    pts = []
    for i in range(steps + 1):
        s = (1 - math.cos(math.pi * i / steps)) / 2      # plus de tranches près des pointes
        pts.append((y0 + (y1 - y0) * s, rmax * math.sin(math.pi * s) ** e))
    return pts


def circle(center, axis, R, n=36, tilt=None):
    """Cercle de centre center, perpendiculaire à l'axe 'x', 'y' ou 'z', éventuellement penché (rotation (axe, deg))."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = R * math.cos(a), R * math.sin(a)
        p = {'y': (c, 0.0, s), 'z': (c, s, 0.0), 'x': (0.0, c, s)}[axis]
        if tilt:
            p = rot_pt(p, *tilt)
        pts.append(addv(center, p))
    return pts


def rot_pt(p, ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = p
    if ax == 'x': return (x, c * y - s * z, s * y + c * z)
    if ax == 'y': return (c * x + s * z, y, -s * x + c * z)
    return (c * x - s * y, s * x + c * y, z)


def window_patch(b, body, yc, thc, ay, ath, bulge, glass_mat, rim_mat, rim_r, K=5, M=20, base=0.00035):
    """Fenêtre bombée posée sur le corps (suit sa courbure) + cadre en tube.
    uv : u = travers de la vitre (0 = bord haut), v = le long du canon (0 = arrière)."""
    up_sign = 1.0
    # sens du travers : on veut u = 0 du côté le plus haut (z le plus petit)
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
            y = yc + s * ay * math.cos(ph)
            th = thc + s * ath * math.sin(ph)
            verts.append(body.point(y, th, h))
            uvs.append((0.5 + 0.5 * s * math.sin(ph) * up_sign, 0.5 + 0.5 * s * math.cos(ph)))
    for j in range(M):
        tris.append((0, 1 + j, 1 + (j + 1) % M))
    for k in range(1, K):
        A = 1 + (k - 1) * M; B = 1 + k * M
        for j in range(M):
            a0, a1, b0, b1 = A + j, A + (j + 1) % M, B + j, B + (j + 1) % M
            tris += [(a0, b0, b1), (a0, b1, a1)]
    b.piece(verts, tris, glass_mat, uvs=uvs, outward=lambda p: (p[0], 0.0, p[2] - AXIS_Z))
    if rim_mat:
        path = [body.point(yc + ay * 1.02 * math.cos(2 * math.pi * j / 24), thc + ath * 1.02 * math.sin(2 * math.pi * j / 24), base + rim_r * 0.5)
                for j in range(24)]
        b.tube_loop(path, rim_r, rim_mat, n=4)


# ================================================================ les trois variantes
# ---------------------------------------------------------------- style « esprit du jeu » (2026-12-01)
# Même dépliage que la Goutte (mêmes colonnes, mêmes uv), repeinte comme la soucoupe style C « Sous la bâche » :
# alliage terne au lieu de la nacre (pas d'irisation, pas de blanc), cuivre oxydé avec du vert-de-gris, verre fumé,
# bobine verte à peine visible derrière le verre (saturation < 30 %), cristal éteint ; grain de ±5 niveaux par texel,
# marbrure lente, rayures claires, suie et terre sur les faces tournées vers le bas.
# Règles : le skill pz-mod-docs de l'auteur, references/style-pz.md.
def vnoise(x, y, seed=0):
    """Bruit de valeur lissé (0..1)."""
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = hsh(xi, yi, seed), hsh(xi + 1, yi, seed)
    c, d = hsh(xi, yi + 1, seed), hsh(xi + 1, yi + 1, seed)
    return lerp(lerp(a, b, fx), lerp(c, d, fx), fy)


def fbm(x, y, seed=0):
    return 0.55 * vnoise(x, y, seed) + 0.30 * vnoise(x * 2.1, y * 2.1, seed + 7) + 0.15 * vnoise(x * 4.3, y * 4.3, seed + 13)


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def shade(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


SOOT, DIRT = (40, 37, 34), (98, 84, 64)


def worn(fn, seed, grain=5.0, mottle=0.12, scr=0.0, soot=0.0, dirt=0.0):
    """Usure peinte d'une colonne (u, v dans 0..1 ; 12 x 123 texels utiles) : marbrure lente, rayures claires
    courtes, suie, terre sur les faces tournées vers le bas (v grand), grain par texel."""
    def f(u, v):
        c = fn(u, v)
        tx, ty = int(u * 12 + 0.5), int(v * 123 + 0.5)
        c = shade(c, 1.0 + mottle * (fbm(u * 2.5, v * 9.0, seed) - 0.5) * 2)
        if scr and hsh(ty, 3, seed) < scr and abs(u - hsh(ty, 5, seed)) < 0.25:
            c = mixc(c, shade(c, 1.20), 0.6)
        if soot:
            c = mixc(c, SOOT, soot * smooth(0.45, 0.80, fbm(u * 3.0, v * 6.0, seed + 1)))
        if dirt:
            c = mixc(c, DIRT, dirt * smooth(0.45, 0.95, v) * (0.4 + 0.6 * fbm(u * 4.0, v * 12.0, seed + 2)))
        g = (hsh(tx, ty, seed + 3) - 0.5) * 2 * grain
        return (c[0] + g, c[1] + g, c[2] + g * 0.9)
    return f


def materials_v1():
    """V1 « Goutte », style « esprit du jeu » (celle du mod) : alliage terne, cuivre oxydé, verre fumé."""
    def glass(u, v):
        c = window_paint(glass=(48, 56, 52), glass_edge=(26, 30, 28), coil=(86, 104, 82), coil_core=(100, 116, 94),
                         between=(38, 44, 40), turns=7, hi=(96, 102, 98), hi_k=0.32)(u, v)
        return mixc(c, (92, 86, 72), 0.18 * smooth(0.5, 0.8, fbm(u * 3.0, v * 5.0, 41)))    # poussière sur le verre
    def copper(u, v):
        c = grad([(0, (146, 116, 84)), (0.40, (116, 90, 66)), (0.70, (84, 66, 50)), (1, (54, 42, 34))], v)
        return mixc(c, (96, 114, 98), 0.55 * smooth(0.48, 0.72, fbm(u * 3.0, v * 8.0, 31)))   # vert-de-gris
    return {
        "nacre": worn(lambda u, v: grad([(0, (164, 160, 150)), (0.30, (150, 146, 136)), (0.52, (122, 118, 110)),
                                         (0.62, (128, 124, 115)), (1, (64, 62, 58))], v), 11, scr=0.10, soot=0.30, dirt=0.35),
        "nacre_d": worn(lambda u, v: grad([(0, (88, 84, 78)), (1, (42, 40, 38))], v), 12),
        "cuivre": worn(copper, 13, mottle=0.10),
        "fenetre": worn(glass, 14, grain=4.0, mottle=0.06),
        "lueur": worn(lambda u, v: grad([(0, (128, 140, 124)), (0.5, (94, 108, 92)), (1, (52, 60, 52))], v), 15, grain=4.0),
        "verre": worn(lambda u, v: grad([(0, (116, 122, 116)), (0.45, (86, 92, 88)), (1, (40, 46, 44))], v), 16, soot=0.25),
        "sombre": worn(lambda u, v: grad([(0, (72, 71, 68)), (1, (26, 26, 26))], v), 17, grain=4.0),
        "cuivre_d": worn(lambda u, v: grad([(0, (104, 80, 60)), (1, (50, 38, 30))], v), 18),
    }


def materials_v1_nacre():
    """V1 « Goutte » d'origine (page de choix de Retro Ray Gun 0.3.0) : nacre rosée, cuivre clair, verre vert sombre ;
    fidèle au croquis. Gardée pour mémoire (variante « 1n ») ; le mod utilise materials_v1 (esprit du jeu)."""
    m = {
        "nacre": nacre_paint([(0, (232, 226, 222)), (0.30, (214, 206, 204)), (0.52, (178, 170, 174)), (0.62, (192, 182, 182)), (1, (110, 102, 110))],
                             tints=[(16, -6, 2), (2, -2, 14), (-10, 10, 4), (8, 6, -10)], amp=1.0),
        "nacre_d": orient_paint([(0, (156, 146, 152)), (1, (78, 70, 80))]),
        "cuivre": orient_paint([(0, (236, 172, 124)), (0.38, (198, 116, 70)), (0.62, (150, 80, 48)), (1, (84, 44, 30))]),
        "fenetre": window_paint(glass=(36, 92, 62), glass_edge=(14, 40, 28), coil=(130, 236, 120), coil_core=(214, 255, 196),
                                between=(22, 60, 40), turns=7),
        "lueur": orient_paint([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))]),
        "verre": orient_paint([(0, (214, 230, 218)), (0.45, (170, 194, 180)), (1, (92, 110, 102))], back=(0, 6, 0)),
        "sombre": orient_paint([(0, (70, 70, 80)), (1, (20, 20, 26))]),
        "cuivre_d": orient_paint([(0, (168, 96, 60)), (1, (70, 36, 24))]),
    }
    return m


def materials_v2():
    """V2 « Comète » : nacre bleutée (lilas / turquoise), cuivre sombre un peu vert-de-gris, verre émeraude."""
    return {
        "nacre": nacre_paint([(0, (222, 226, 232)), (0.30, (198, 204, 214)), (0.52, (160, 164, 182)), (0.62, (174, 178, 194)), (1, (90, 92, 112))],
                             tints=[(-18, 12, 10), (10, -8, 22), (-6, 16, -4), (16, -4, 16)], amp=1.15, freq=(1.5, 1.1), phase=0.3),
        "nacre_d": orient_paint([(0, (140, 142, 160)), (1, (64, 64, 82))]),
        "cuivre": orient_paint([(0, (214, 146, 104)), (0.40, (166, 94, 60)), (0.66, (118, 64, 44)), (0.85, (84, 74, 60)), (1, (58, 60, 52))]),
        "fenetre": window_paint(glass=(26, 84, 60), glass_edge=(10, 34, 26), coil=(110, 224, 130), coil_core=(206, 255, 204),
                                between=(16, 52, 38), turns=5, hi=(206, 232, 226), hi_k=0.42),
        "lueur": orient_paint([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))]),
        "verre": orient_paint([(0, (200, 226, 216)), (1, (80, 104, 96))]),
        "sombre": orient_paint([(0, (64, 66, 78)), (1, (18, 18, 24))]),
        "cuivre_d": orient_paint([(0, (150, 88, 58)), (1, (60, 34, 26))]),
    }


def materials_v3():
    """V3 « Fuseau » : nacre ivoire dorée, cuivre rosé, verre menthe en ceinture."""
    return {
        "nacre": nacre_paint([(0, (236, 230, 216)), (0.30, (220, 210, 194)), (0.52, (182, 170, 158)), (0.62, (198, 186, 170)), (1, (108, 98, 92))],
                             tints=[(14, 2, -12), (14, -6, 6), (2, 8, -4), (-4, 2, 12)], amp=1.0, freq=(1.1, 0.8), phase=0.6),
        "nacre_d": orient_paint([(0, (150, 136, 124)), (1, (74, 64, 58))]),
        "cuivre": orient_paint([(0, (242, 184, 150)), (0.38, (208, 128, 96)), (0.62, (156, 88, 66)), (1, (86, 46, 36))]),
        "fenetre": belt_paint(glass=(64, 132, 100), glass_edge=(24, 62, 46), coil=(150, 244, 150), coil_core=(224, 255, 214),
                              between=(30, 76, 56), turns=6, hi=(222, 244, 228)),
        "lueur": orient_paint([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))]),
        "verre": orient_paint([(0, (216, 236, 222)), (1, (96, 116, 104))]),
        "sombre": orient_paint([(0, (72, 64, 64)), (1, (22, 18, 18))]),
        "cuivre_d": orient_paint([(0, (170, 100, 74)), (1, (72, 38, 30))]),
    }


UVMODE = {"fenetre": "explicit"}


def build_v1(b):
    """Goutte classique : gros arrière rond, effilée vers l'avant ; fenêtre ovale sur chaque côté ; cône de verre
    dépoli, halo de cuivre debout devant la bouche, cristal vert ; crosse fine trop longue et trop penchée, trois
    points ; détente en anneau."""
    body = Body(teardrop(0.118, -0.033, 0.0245, 1.9), 0.86)
    ys = [p[0] for p in body.pts]
    b.loft(body.rings(ys), "nacre", smooth=True)
    for thc in (0.0, math.pi):
        window_patch(b, body, 0.016, thc, 0.025, 0.62, 0.0013, "fenetre", "cuivre", 0.00085)
    # filet de cuivre sur le dessus (couture de la coque)
    path = [body.point(y, -math.pi / 2, 0.0003) for y in [-0.022 + 0.006 * i for i in range(21)]]
    b.sweep(path, [(0.0007 / b.thick, 0.0006 / b.thick)] * len(path), "cuivre", n=6, p=2.0, lateral=(1, 0, 0))  # pas grossi pour l'icône
    # cône de verre dépoli
    b.revolve([(0.100, 0.0050), (0.104, 0.0056), (0.120, 0.0068), (0.133, 0.0090), (0.1345, 0.0080), (0.1345, 0.0050)], "verre", smooth=False)
    # halo de cuivre debout, tenu par trois fines tiges
    b.tube_loop(circle((0.0, 0.1375, AXIS_Z), 'y', 0.0128, n=28), 0.0016, "cuivre", n=5)
    for k in range(3):
        a = 2 * math.pi * k / 3 - math.pi / 2
        p0 = (0.0085 * math.cos(a), 0.1345, AXIS_Z + 0.0085 * math.sin(a))
        p1 = (0.0122 * math.cos(a), 0.1372, AXIS_Z + 0.0122 * math.sin(a))
        b.sweep([p0, p1], [(0.0006, 0.0006)] * 2, "cuivre", n=5, p=2.0, lateral=(math.sin(a), 0, -math.cos(a)) if abs(math.cos(a)) > 0.1 else (1, 0, 0))
    # cristal
    b.bipyramid(0.127, 0.1395, 0.1505, 0.0046, "lueur", n=6)
    # crosse : fine, trop longue (z jusqu'à 0,084 ; M9 0,061), trop penchée
    path = [(0.0, 0.026, -0.024), (0.0, 0.021, 0.000), (0.0, 0.013, 0.026), (0.0, 0.003, 0.050), (0.0, -0.007, 0.071), (0.0, -0.013, 0.082), (0.0, -0.0155, 0.0855)]
    sizes = [(0.0066, 0.0112), (0.0068, 0.0116), (0.0066, 0.0110), (0.0063, 0.0104), (0.0060, 0.0098), (0.0050, 0.0080), (0.0026, 0.0040)]
    b.sweep(path, sizes, "nacre", n=12, p=2.8)
    # trois points (encoches) de chaque côté de la crosse
    for t in (0.30, 0.50, 0.70):
        y, z = lerp(0.017, -0.004, t + 0.05), lerp(0.012, 0.070, t)
        for sx in (-1, 1):
            b.ellipsoid((sx * 0.0062, y, z), 0.0023, 0.0023, "nacre_d", rx=0.45, rings=4, n=8)
    # détente en anneau de cuivre
    b.tube_loop(circle((0.0, 0.047, -0.0035), 'x', 0.0058, n=16), 0.00135, "cuivre", n=5)
    return (0.0, 0.147, AXIS_Z)


def build_v2(b):
    """Comète : goutte à l'envers (grosse boule devant, longue queue derrière) ; fenêtre en bulle sur le dessus ;
    anneau de cuivre horizontal autour de la boule, un peu penché, qui flotte ; cristal dans une bague ; crosse en
    crochet très longue qui finit par une perle, trois bagues de cuivre ; détente en crochet."""
    body = Body(teardrop(-0.040, 0.113, 0.0235, 2.4), 0.94)
    ys = [p[0] for p in body.pts]
    b.loft(body.rings(ys), "nacre", smooth=True)
    window_patch(b, body, 0.080, -math.pi / 2, 0.022, 0.92, 0.0080 * b.thick ** 0.5, "fenetre", "cuivre", 0.0010, K=6, M=22)
    # bague et cristal à l'avant
    b.tube_loop(circle((0.0, 0.1105, AXIS_Z), 'y', 0.0058, n=16), 0.0013, "cuivre", n=5)
    b.bipyramid(0.104, 0.1185, 0.1365, 0.0052, "lueur", n=6, phase=math.pi / 6)
    # anneau planétaire horizontal, penché de 16 degrés (avant plus bas)
    b.tube_loop(circle((0.0, 0.083, AXIS_Z), 'z', 0.0320, n=36, tilt=('x', 14)), 0.00150, "cuivre", n=5)
    # crosse en crochet
    path = [(0.0, 0.030, -0.022), (0.0, 0.026, 0.004), (0.0, 0.019, 0.030), (0.0, 0.008, 0.055), (0.0, -0.005, 0.073), (0.0, -0.017, 0.084)]
    sizes = [(0.0062, 0.0104), (0.0060, 0.0100), (0.0056, 0.0092), (0.0050, 0.0080), (0.0045, 0.0068), (0.0040, 0.0058)]
    b.sweep(path, sizes, "nacre", n=12, p=2.4)
    b.ellipsoid((0.0, -0.0205, 0.0862), 0.0068, 0.0066, "nacre", rx=0.9, rings=6, n=12)
    # trois bagues de cuivre autour de la crosse
    for t in (0.36, 0.52, 0.68):
        i = t * (len(path) - 1); k = int(i); f = i - k
        p = tuple(lerp(path[k][j], path[k + 1][j], f) for j in range(3))
        T = unit(sub(path[k + 1], path[k]))
        hx = lerp(sizes[k][0], sizes[k + 1][0], f) + 0.0004
        hd = lerp(sizes[k][1], sizes[k + 1][1], f) + 0.0004
        q0 = sub(p, mulv(T, 0.0011)); q1 = addv(p, mulv(T, 0.0011))
        b.sweep([q0, q1], [(hx, hd)] * 2, "cuivre", n=12, p=2.4)
    # détente en crochet
    path = [(0.0, 0.051, -0.012), (0.0, 0.054, -0.004), (0.0, 0.052, 0.002), (0.0, 0.047, 0.004)]
    b.sweep(path, [(0.0014, 0.0014), (0.0015, 0.0015), (0.0014, 0.0014), (0.0011, 0.0011)], "cuivre", n=8, p=2.0)
    return (0.0, 0.133, AXIS_Z)


def build_v3(b):
    """Fuseau : corps pointu aux deux bouts, ceinture de verre au milieu (la bobine se voit tout autour) entre deux
    colliers de cuivre ; deux anneaux de cuivre croisés autour de la pointe ; long cristal ; crosse droite très longue,
    trois rainures, pommeau de cuivre ; détente en goutte."""
    pts = spindle(-0.030, 0.126, 0.0188, e=0.70)
    body = Body(pts, 0.84)
    ya, yb = 0.030, 0.070
    ys = [p[0] for p in pts]
    rear = [y for y in ys if y < ya] + [ya]
    front = [yb] + [y for y in ys if y > yb]
    b.loft(body.rings(rear), "nacre", smooth=True)
    b.loft(body.rings(front), "nacre", smooth=True)
    # ceinture de verre (uv : u = orientation, v = position)
    nb = 8
    rings, uvs = [], []
    for i in range(nb + 1):
        y = lerp(ya, yb, i / nb)
        ring, uvr = [], []
        for k in range(SEG):
            th = 2 * math.pi * k / SEG
            ring.append(body.point(y, th, 0.0002))
            uvr.append(((math.sin(th) + 1) / 2, i / nb))    # sin th = -1 en haut (z vers le bas)
        rings.append(ring); uvs.append(uvr)
    b.loft(rings, "fenetre", smooth=True, caps=(False, False), uvs=uvs)
    for y in (ya, yb):
        r = body.r(y) + 0.0009
        path = [(r * body.rx * math.cos(2 * math.pi * k / 24), y, AXIS_Z + r * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        b.tube_loop(path, 0.0013, "cuivre", n=5)
    # deux anneaux croisés autour de l'avant
    for deg in (38, -38):
        b.tube_loop(circle((0.0, 0.103, AXIS_Z), 'y', 0.0158, n=30, tilt=('z', deg)), 0.00115, "cuivre", n=5)
    # long cristal dans un collier
    b.tube_loop(circle((0.0, 0.1185, AXIS_Z), 'y', 0.0040, n=12), 0.0011, "cuivre", n=5)
    b.bipyramid(0.114, 0.126, 0.1515, 0.0036, "lueur", n=5)
    # crosse droite très longue
    path = [(0.0, 0.025, -0.020), (0.0, 0.0215, 0.010), (0.0, 0.0175, 0.040), (0.0, 0.0135, 0.068), (0.0, 0.0118, 0.084)]
    sizes = [(0.0058, 0.0094), (0.0058, 0.0094), (0.0055, 0.0090), (0.0052, 0.0086), (0.0050, 0.0082)]
    b.sweep(path, sizes, "nacre", n=12, p=2.6)
    b.ellipsoid((0.0, 0.0115, 0.0880), 0.0062, 0.0062, "cuivre", rx=1.0, rings=6, n=12)
    for z in (0.046, 0.057, 0.068):
        t = (z + 0.020) / 0.104
        y = lerp(0.025, 0.0118, t)
        b.sweep([(0.0, y + 0.00012, z - 0.0009), (0.0, y - 0.00012, z + 0.0009)], [(0.0057, 0.0091)] * 2, "nacre_d", n=12, p=2.6)
    # détente en goutte de cuivre
    path = [(0.0, 0.050, -0.013), (0.0, 0.050, -0.006), (0.0, 0.0502, -0.001), (0.0, 0.0504, 0.004), (0.0, 0.0505, 0.0068)]
    b.sweep(path, [(0.0011, 0.0011), (0.0012, 0.0012), (0.0026, 0.0026), (0.0024, 0.0024), (0.0006, 0.0006)], "cuivre", n=10, p=2.0)
    return (0.0, 0.147, AXIS_Z)


VARIANTS = {
    "1": ("Goutte", materials_v1, build_v1),
    "1n": ("Goutte nacre", materials_v1_nacre, build_v1),
    "2": ("Comete", materials_v2, build_v2),
    "3": ("Fuseau", materials_v3, build_v3),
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
            v = (y + 0.5) / TEX
            v = (v - 0.02) / 0.96
            for x in range(COLW):
                ul = ((x + 0.5) - 2) / 12
                c = clamp_rgb(paint(min(1, max(0, ul)), min(1, max(0, v))))
                img[y][x0 + x] = c + (255,)
    return img


def write_x(path, V, F, N, UV, name):
    L = ["xof 0303txt 0032"]
    L += TEMPLATES.strip("\n").split("\n")
    L += ["", f"Material {name}_Material {{", " 1.000000;1.000000;1.000000;1.000000;;", " 9.999999;",
          " 0.000000;0.000000;0.000000;;", " 0.000000;0.000000;0.000000;;", "", " TextureFilename {",
          f'  "{name}.png";', " }", "}", "", f"Frame {name} {{", " ", "", " FrameTransformMatrix {",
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


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    var, v42 = args[0], args[1]
    name = args[2] if len(args) > 2 else "VisitorRay"
    title, mats, build = VARIANTS[var]
    b = Builder(mats(), UVMODE)
    for a in sys.argv[1:]:
        if a.startswith("--epais="):     # modèle pour l'icône seulement (pas pour le jeu)
            b.thick = float(a.split("=")[1])
    muzzle = build(b)
    N = normals(b.V, b.F)
    UV = compute_uv(b, N)
    mdir = os.path.join(v42, "media", "models_X", "KnoxVisitor")
    tdir = os.path.join(v42, "media", "textures", "KnoxVisitor")
    os.makedirs(mdir, exist_ok=True)
    os.makedirs(tdir, exist_ok=True)
    write_x(os.path.join(mdir, name + ".x"), b.V, b.F, N, UV, name)
    write_png(os.path.join(tdir, name + ".png"), texture(b))
    xs = [p[0] for p in b.V]; ys = [p[1] for p in b.V]; zs = [p[2] for p in b.V]
    print(f"V{var} {title} : {len(b.V)} sommets, {len(b.F)} triangles ; x {min(xs):+.4f}..{max(xs):+.4f}  "
          f"y {min(ys):+.4f}..{max(ys):+.4f}  z {min(zs):+.4f}..{max(zs):+.4f} ; muzzle {muzzle[1]:.3f} {muzzle[2]:.3f}")


if __name__ == "__main__":
    main()
