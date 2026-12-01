#!/usr/bin/env python3
"""Source d'énergie de la série Knox Visitor : modèles DirectX .x (texte) et textures PNG 256 x 256.

  - le « cœur » d'origine (extraterrestre), trouvé au crash de juillet 1993 : même famille que le Rayon du Visiteur
    (pistolet « Goutte ») et la soucoupe : nacre irisée, verre vert où brille une bobine, cuivre, cristal vert ;
  - la « copie » humaine (nouveau mod) : années 50 à 90, rouge et chrome comme le Retro Ray Gun, faite de pièces de
    récupération (batterie de voiture, bobines de cuivre, tubes à vide, jante, ampoule verte).

Usage : python3 -I -B make_energie.py <coeur|copie> <1|2|3> [dossier de sortie]
        python3 -I -B make_energie.py tout [dossier]
  écrit <dossier>/<coeur|copie>_vN.x et sa texture <dossier>/tex_<coeur|copie>_vN.png (dossier par défaut : celui
  du script).

  coeur 1  L'Orbe         sphère de verre vert (bobine lumineuse) dans une cage de cuivre, sur un pied de nacre en
                          petite soucoupe ; halo de cuivre et cristal vert au sommet.
  coeur 2  La Goutte      goutte de nacre debout (le corps du pistolet, pointe en haut) sur trois ailettes de cuivre,
                          deux fenêtres ovales sur la bobine, cône de verre, halo et cristal au sommet.
  coeur 3  L'Éclat        morceau cassé de l'anneau moteur de la soucoupe : arc de nacre bobiné de cuivre, conduit de
                          verre vert allumé dessus, cassures sombres, fils arrachés et éclat de cristal.
  copie 1  Le Bocal       caisse d'acier rouge, batterie de voiture sanglée devant, bobine de cuivre, gros bocal de
                          verre dans une cage chromée, cerceau chromé et ampoule verte au sommet.
  copie 2  La Fusée       ballon d'eau chaude peint en rouge sur trois ailerons (fusée des années 50), hublot chromé,
                          bagues grises, tube à vide sous un cerceau chromé, batterie posée à côté.
  copie 3  Le Tore        jante chromée bobinée de cuivre sur un bâti rouge, tube néon vert sur la jante, batterie et
                          trois tubes à vide au centre, mât avec cerceau et ampoule verte.

Repère du fichier (comme la soucoupe, make_saucer.py) : mètres, +Y vers le haut, origine au sol (y = 0) au centre de
l'objet ; +X = est, +Z = sud quand l'objet est posé sans rotation. Rien sous y = 0. Faces tournées vers l'extérieur
(volume signé positif). Texture 256 x 256, v = 0 en haut, en colonnes de 16 px (une matière par colonne, certaines
sur 2 colonnes) : dans une colonne, la couleur suit l'orientation de la face (comme le pistolet et le sabre) ou des
uv donnés (fenêtres, bobines, sphère, rayures). Les matières « lumineuses » sont listées dans EMISSIVE (le rendu les
dessine sans ombre, avec un halo). Python standard seulement.
"""
import math, os, struct, sys, zlib

TEX = 256
COLW = 16
SEG = 16


# ---------------------------------------------------------------- vecteurs
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def addv(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mulv(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    l = math.sqrt(dot(a, a))
    return mulv(a, 1 / l) if l > 1e-12 else (0.0, 1.0, 0.0)
def centroid(pts): return tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
def same(ring): return max(math.dist(p, ring[0]) for p in ring) < 1e-9
def lerp(a, b, t): return a + (b - a) * t
def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)
def rot_y(p, a, c=(0.0, 0.0, 0.0)):
    """Rotation autour de l'axe vertical passant par c (a en radians, de +X vers -Z)."""
    x, z = p[0] - c[0], p[2] - c[2]
    ca, sa = math.cos(a), math.sin(a)
    return (c[0] + x * ca + z * sa, p[1], c[2] - x * sa + z * ca)


def ring_pt(cx, cz, r, th, y):
    """Point à la distance r de l'axe vertical (cx, cz), angle th (0 = +X, pi/2 = +Z sud), hauteur y."""
    return (cx + r * math.cos(th), y, cz + r * math.sin(th))


# ---------------------------------------------------------------- peintures (comme le pistolet « Goutte »)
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


def chrome_paint():
    """Chrome peint sans reflet réel : ciel clair en haut, ligne d'horizon sombre, sol brun-gris en bas."""
    def f(u, v):
        c = grad([(0, (246, 248, 252)), (0.30, (214, 220, 230)), (0.46, (150, 156, 168)), (0.52, (72, 76, 86)),
                  (0.60, (128, 124, 120)), (0.80, (176, 172, 166)), (1, (96, 94, 92))], v)
        w = (u - 0.5) * 2
        return tuple(c[i] + 10 * w for i in range(3))
    return f


def window_paint(glass, glass_edge, coil, coil_core, between, turns, hi=(214, 236, 220), hi_k=0.38):
    """Vitre (u = travers, 0 = bord gauche ; v = le long de la hauteur) : bobine vue à travers le verre, reflet."""
    def f(u, v):
        e = min(1.0, abs(u - 0.5) * 2)
        base = mixc(glass, glass_edge, e ** 1.6)
        ph = (v * turns) % 1.0
        d = abs(ph - 0.5) * 2
        inner = 1 - e ** 2
        if 0.10 < v < 0.90 and d < 0.55:
            k = (1 - d / 0.55) * inner
            c = mixc(between, coil, min(1, k * 1.5))
            if d < 0.18 and inner > 0.5:
                c = mixc(c, coil_core, 0.6)
            base = mixc(base, c, min(1.0, 0.25 + inner))
        elif 0.10 < v < 0.90:
            base = mixc(base, between, inner * 0.7)
        if 0.14 < u < 0.30 and 0.16 < v < 0.62:
            base = mixc(base, hi, hi_k)
        return base
    return f


def orb_paint(top, mid, bot, coil, coil_core, turns, hi=(236, 255, 236), width=0.5):
    """Sphère de verre (u = longitude, v = latitude, 0 = pôle haut) : spires lumineuses horizontales au milieu,
    verre plus sombre vers les pôles, reflet peint en haut sur une partie des méridiens."""
    def f(u, v):
        c = grad([(0, top), (0.5, mid), (1, bot)], v)
        if 0.22 < v < 0.80:
            ph = ((v - 0.22) / 0.58 * turns) % 1.0
            d = abs(ph - 0.5) * 2
            if d < width:
                k = 1 - d / width
                c = mixc(c, coil, min(1.0, k * 1.4))
                if d < 0.32 * width:
                    c = mixc(c, coil_core, 0.7)
        # coeur plus clair au centre (lueur derrière le verre)
        c = mixc(c, coil, 0.18 * math.exp(-((v - 0.5) / 0.22) ** 2))
        dd = math.hypot(((u * 4) % 1.0 - 0.35) / 0.14, (v - 0.20) / 0.07)
        if dd < 1:
            c = mixc(c, hi, 0.65 * (1 - dd * dd))
        return c
    return f


def stripes_paint(a, b, n, sharp=0.5, shade=0.25):
    """Rayures le long de v (spires d'un fil de cuivre, bagues) ; u = travers (ombre sur les bords)."""
    def f(u, v):
        ph = (v * n) % 1.0
        c = mixc(a, b, smoothstep(sharp - 0.15, sharp + 0.05, abs(ph - 0.5) * 2))
        e = abs(u - 0.5) * 2
        return tuple(c[i] * (1 - shade * e * e) for i in range(3))
    return f


def ring_paint(stops):
    """Disque (u = distance au centre 0..1) : cadran, bout de tube, borne."""
    def f(u, v):
        return grad(stops, u)
    return f


# matières communes du cœur (mêmes couleurs que le pistolet « Goutte » et le sabre)
NACRE = nacre_paint([(0, (234, 228, 224)), (0.30, (216, 208, 206)), (0.52, (180, 172, 176)), (0.62, (194, 184, 184)),
                     (1, (112, 104, 112))], tints=[(16, -6, 2), (2, -2, 14), (-10, 10, 4), (8, 6, -10)], amp=1.0)
NACRE_D = orient_paint([(0, (156, 146, 152)), (1, (78, 70, 80))])
CUIVRE = orient_paint([(0, (236, 172, 124)), (0.38, (198, 116, 70)), (0.62, (150, 80, 48)), (1, (84, 44, 30))])
CUIVRE_D = orient_paint([(0, (168, 96, 60)), (1, (70, 36, 24))])
LUEUR = orient_paint([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))])
VERRE = orient_paint([(0, (214, 230, 218)), (0.45, (170, 194, 180)), (1, (92, 110, 102))], back=(0, 6, 0))
FENETRE = window_paint(glass=(36, 92, 62), glass_edge=(14, 40, 28), coil=(130, 236, 120), coil_core=(214, 255, 196),
                       between=(22, 60, 40), turns=6)
SOMBRE = orient_paint([(0, (60, 58, 66)), (1, (22, 20, 26))])
BOBINE = stripes_paint((228, 150, 96), (120, 60, 36), 7, sharp=0.55, shade=0.35)

# matières communes de la copie (rouge et chrome du Retro Ray Gun)
ROUGE = orient_paint([(0, (236, 92, 80)), (0.35, (204, 48, 40)), (0.65, (160, 30, 28)), (1, (92, 18, 20))],
                     front=(10, 4, 4))
GRIS = orient_paint([(0, (128, 134, 148)), (0.5, (84, 90, 104)), (1, (44, 46, 56))])
CHROME = chrome_paint()
NOIR = orient_paint([(0, (92, 94, 100)), (0.4, (52, 54, 60)), (1, (22, 22, 26))])
CAOUTCHOUC = orient_paint([(0, (70, 70, 74)), (1, (20, 20, 22))])
LUEUR_H = orient_paint([(0, (236, 255, 210)), (0.5, (150, 250, 120)), (1, (70, 200, 80))])
TUBE = window_paint(glass=(150, 170, 150), glass_edge=(70, 84, 76), coil=(255, 196, 110), coil_core=(255, 240, 200),
                    between=(110, 120, 104), turns=3, hi=(240, 250, 240), hi_k=0.5)
FIL = stripes_paint((240, 168, 110), (130, 66, 38), 12, sharp=0.6, shade=0.4)
BORNE_R = orient_paint([(0, (244, 110, 96)), (1, (130, 24, 24))])
PLOMB = orient_paint([(0, (190, 192, 196)), (1, (90, 92, 98))])
ETIQUETTE = orient_paint([(0, (236, 226, 196)), (1, (150, 140, 116))])
CADRAN = ring_paint([(0, (200, 40, 36)), (0.12, (200, 40, 36)), (0.16, (240, 234, 214)), (0.78, (232, 226, 204)),
                     (0.84, (30, 30, 34)), (1, (60, 62, 70))])


# ---------------------------------------------------------------- construction du maillage
class Builder:
    def __init__(self, mats):
        """mats : liste (nom, peinture, largeur en colonnes)."""
        self.materials = mats
        self.col, x = {}, 0
        for name, paint, w in mats:
            self.col[name] = (x, w)
            x += w
        assert x * COLW <= TEX, "trop de colonnes"
        self.V, self.MAT, self.F, self.UVX = [], [], [], []

    def piece(self, verts, tris, mat, uvs=None, outward=None, both=False):
        def area2(t):
            n = cross(sub(verts[t[1]], verts[t[0]]), sub(verts[t[2]], verts[t[0]]))
            return math.sqrt(dot(n, n))
        tris = [t for t in tris if area2(t) > 1e-14]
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
        if both:
            tris = tris + [(a, c, b) for a, b, c in tris]
        base = len(self.V)
        if both:   # deux faces : sommets doublés pour des normales opposées
            verts2 = list(verts) + list(verts)
            uv2 = (list(uvs) + list(uvs)) if uvs is not None else None
            half = len(tris) // 2
            tris = tris[:half] + [(a + len(verts), b + len(verts), c + len(verts)) for a, b, c in tris[half:]]
            verts, uvs = verts2, uv2
        self.V.extend(verts)
        self.MAT.extend([mat] * len(verts))
        self.UVX.extend(uvs if uvs is not None else [None] * len(verts))
        self.F.extend((a + base, b + base, c + base) for a, b, c in tris)

    def loft(self, rings, mat, smooth=True, caps=(True, True), closed=False, uvs=None, outward=None):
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

    def revolve(self, profile, mat, n=SEG, smooth=True, cx=0.0, cz=0.0, phase=0.0, uvfun=None):
        """Pièce ronde autour d'un axe vertical ; profile = [(y, rayon), ...] de bas en haut.
        uvfun(i, k) -> uv explicite (i = indice du profil, k = indice autour)."""
        rings = [[ring_pt(cx, cz, r, phase + 2 * math.pi * k / n, y) for k in range(n)] for y, r in profile]
        uvs = [[uvfun(i, k) for k in range(n)] for i in range(len(profile))] if uvfun else None
        self.loft(rings, mat, smooth=smooth, uvs=uvs)

    def blob(self, center, radii, mat, rings=5, n=10):
        """Ellipsoïde de demi-axes (ax, ay, az), pôles selon Y."""
        cx, cy, cz = center; ax, ay, az = radii
        rs = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            y, rr = cy - ay * math.cos(a), math.sin(a)
            rs.append([(cx + ax * rr * math.cos(2 * math.pi * k / n), y, cz + az * rr * math.sin(2 * math.pi * k / n)) for k in range(n)])
        self.loft(rs, mat, smooth=True)

    def sphere_uv(self, center, R, mat, rings=9, n=16):
        """Sphère à uv explicites : u = longitude (0..1), v = latitude (0 = pôle haut). Couture doublée."""
        cx, cy, cz = center
        verts, uvs, tris = [], [], []
        idx = []
        for i in range(rings + 1):
            a = math.pi * i / rings
            y, rr = cy + R * math.cos(a), R * math.sin(a)
            row = []
            for k in range(n + 1):
                th = 2 * math.pi * k / n
                verts.append((cx + rr * math.cos(th), y, cz + rr * math.sin(th)))
                uvs.append((k / n, i / rings))
                row.append(len(verts) - 1)
            idx.append(row)
        for i in range(rings):
            for k in range(n):
                a0, a1, b0, b1 = idx[i][k], idx[i][k + 1], idx[i + 1][k], idx[i + 1][k + 1]
                if i > 0:
                    tris.append((a0, a1, b1))
                if i < rings - 1:
                    tris.append((a0, b1, b0))
        self.piece(verts, tris, mat, uvs=uvs, outward=lambda p: sub(p, center))

    def tube_path(self, path, radius, mat, n=5, closed=False, ref=(0.0, 1.0, 0.0), uvfun=None, radii=None):
        """Tube le long d'une ligne (fermée ou non ; bouts bouchés si ouverte). radii : rayon par point."""
        m = len(path)
        rings, uvs = [], []
        for i in range(m):
            p = path[i]
            if closed:
                a, b = path[i - 1], path[(i + 1) % m]
            else:
                a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
            T = unit(sub(b, a))
            r_ = ref if abs(dot(ref, T)) < 0.9 else (1.0, 0.0, 0.0)
            N = unit(cross(T, r_)); B = cross(T, N)
            rr = radii[i] if radii else radius
            rings.append([addv(p, addv(mulv(N, rr * math.cos(2 * math.pi * k / n)), mulv(B, rr * math.sin(2 * math.pi * k / n)))) for k in range(n)])
            if uvfun:
                uvs.append([uvfun(i, k) for k in range(n)])
        self.loft(rings, mat, smooth=True, closed=closed, uvs=uvs if uvfun else None)

    def sweep(self, path, sizes, mat, n=12, p=2.6, lateral=(1.0, 0.0, 0.0), uvfun=None, caps=(True, True)):
        """Pièce allongée le long d'un chemin : section en superellipse (hx selon lateral, hd selon l'autre axe)."""
        rings, uvs = [], []
        m = len(path)
        for i in range(m):
            a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
            T = unit(sub(b, a))
            lat = lateral(path[i]) if callable(lateral) else lateral
            N = unit(sub(lat, mulv(T, dot(lat, T))))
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
                    uvr.append(uvfun(i, k, ex, ed))
            rings.append(ring); uvs.append(uvr)
        self.loft(rings, mat, smooth=True, uvs=uvs if uvfun else None, caps=caps)

    def box(self, center, size, mat, ang=0.0, flat=True):
        """Boîte (demi-tailles hx, hy, hz), tournée de ang autour de la verticale ; faces plates (sommets séparés)."""
        cx, cy, cz = center; hx, hy, hz = size
        faces = [((1, 0, 0), (0, 0, 1), (0, 1, 0)), ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),
                 ((0, 1, 0), (1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
                 ((0, 0, 1), (-1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, 1, 0))]
        for nrm, u_, v_ in faces:
            c0 = (nrm[0] * hx, nrm[1] * hy, nrm[2] * hz)
            du = (u_[0] * hx, u_[1] * hy, u_[2] * hz)
            dv = (v_[0] * hx, v_[1] * hy, v_[2] * hz)
            pts = [addv(c0, addv(mulv(du, su), mulv(dv, sv))) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            pts = [rot_y(addv(p, center), ang, center) for p in pts]
            nw = rot_y(nrm, ang)
            self.piece(pts, [(0, 1, 2), (0, 2, 3)], mat, outward=lambda q, nw=nw: nw)

    def bipyramid(self, base, axis, h0, h1, r, mat, n=6, phase=0.0):
        """Cristal : pointe à base - axis*h0 et base + axis*h1, anneau de rayon r autour de base."""
        A = unit(axis)
        ref = (1.0, 0.0, 0.0) if abs(A[0]) < 0.9 else (0.0, 0.0, 1.0)
        N = unit(cross(A, ref)); B = cross(A, N)
        ring = [addv(base, addv(mulv(N, r * math.cos(2 * math.pi * k / n + phase)), mulv(B, r * math.sin(2 * math.pi * k / n + phase)))) for k in range(n)]
        self.loft([[sub(base, mulv(A, h0))] * n, ring, [addv(base, mulv(A, h1))] * n], mat, smooth=False)

    def disc(self, center, normal, R, mat, n=12, push=0.0):
        """Disque plat (cadran, borne) : uv u = distance au centre."""
        A = unit(normal)
        ref = (0.0, 1.0, 0.0) if abs(A[1]) < 0.9 else (1.0, 0.0, 0.0)
        N = unit(cross(A, ref)); B = cross(A, N)
        c = addv(center, mulv(A, push))
        verts = [c] + [addv(c, addv(mulv(N, R * math.cos(2 * math.pi * k / n)), mulv(B, R * math.sin(2 * math.pi * k / n)))) for k in range(n)]
        uvs = [(0.0, 0.5)] + [(1.0, 0.5)] * n
        tris = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        self.piece(verts, tris, mat, uvs=uvs, outward=lambda q: A)


def circle_h(cx, cy, cz, R, n):
    """Cercle horizontal (dans le plan y = cy)."""
    return [(cx + R * math.cos(2 * math.pi * k / n), cy, cz + R * math.sin(2 * math.pi * k / n)) for k in range(n)]


def teardrop(y_round, y_tip, rmax, m, steps=14):
    """Goutte debout : bout rond en bas (y_round), pointe en haut (y_tip). Courbe r = sin t * sin^m(t/2)."""
    raw = []
    for i in range(steps + 1):
        t = math.pi * i / steps
        s = (1 - math.cos(t)) / 2
        raw.append((s, math.sin(t) * math.sin(t / 2) ** m))
    rm = max(r for _, r in raw)
    return sorted((y_tip + (y_round - y_tip) * s, rmax * r / rm) for s, r in raw)


class Body:
    """Corps de révolution vertical r(y), pour poser des fenêtres et des filets qui suivent la surface."""
    def __init__(self, prof, cx=0.0, cz=0.0):
        self.pts = sorted(prof); self.cx, self.cz = cx, cz

    def r(self, y):
        p = self.pts
        if y <= p[0][0]: return p[0][1]
        for (y0, r0), (y1, r1) in zip(p, p[1:]):
            if y <= y1:
                return lerp(r0, r1, (y - y0) / (y1 - y0) if y1 > y0 else 0)
        return p[-1][1]

    def point(self, y, th, push=0.0):
        return ring_pt(self.cx, self.cz, self.r(y) + push, th, y)


def window_patch(b, body, yc, thc, ay, ath, bulge, glass_mat, rim_mat, rim_r, K=3, M=12, base=0.002, rim_n=3, rim_pts=14):
    """Fenêtre ovale bombée qui suit le corps (hauteur yc, angle thc) + cadre en tube.
    uv : u = travers (angle), v = hauteur (0 = haut)."""
    verts, uvs, tris = [], [], []
    verts.append(body.point(yc, thc, base + bulge)); uvs.append((0.5, 0.5))
    for k in range(1, K + 1):
        s = k / K
        h = base + bulge * math.sqrt(max(0.0, 1 - s * s))
        for j in range(M):
            ph = 2 * math.pi * j / M
            verts.append(body.point(yc + s * ay * math.cos(ph), thc + s * ath * math.sin(ph), h))
            uvs.append((0.5 + 0.5 * s * math.sin(ph), 0.5 - 0.5 * s * math.cos(ph)))
    for j in range(M):
        tris.append((0, 1 + j, 1 + (j + 1) % M))
    for k in range(1, K):
        A = 1 + (k - 1) * M; B = 1 + k * M
        for j in range(M):
            a0, a1, b0, b1 = A + j, A + (j + 1) % M, B + j, B + (j + 1) % M
            tris += [(a0, b0, b1), (a0, b1, a1)]
    b.piece(verts, tris, glass_mat, uvs=uvs, outward=lambda p: (p[0] - body.cx, 0.0, p[2] - body.cz))
    path = [body.point(yc + ay * 1.04 * math.cos(2 * math.pi * j / rim_pts), thc + ath * 1.04 * math.sin(2 * math.pi * j / rim_pts), base + rim_r * 0.6)
            for j in range(rim_pts)]
    b.tube_path(path, rim_r, rim_mat, n=rim_n, closed=True, ref=(0.0, 1.0, 0.0))


def halo(b, y, R, mat, r_tube=0.010, n=18, rods_from=None, rod_mat=None, cx=0.0, cz=0.0):
    """Halo horizontal (le halo de cuivre du pistolet, debout ici) tenu par trois tiges."""
    b.tube_path(circle_h(cx, y, cz, R, n), r_tube, mat, n=4, closed=True)
    if rods_from:
        y0, r0 = rods_from
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 6
            p0 = ring_pt(cx, cz, r0, a, y0); p1 = ring_pt(cx, cz, R * 0.92, a, y - r_tube * 0.3)
            b.tube_path([p0, p1], r_tube * 0.45, rod_mat or mat, n=4)


# ================================================================ le cœur (extraterrestre)
def mats_coeur(v):
    m = [("nacre", NACRE, 1), ("nacre_d", NACRE_D, 1), ("cuivre", CUIVRE, 1), ("cuivre_d", CUIVRE_D, 1),
         ("lueur", LUEUR, 1), ("verre", VERRE, 1), ("sombre", SOMBRE, 1)]
    if v == "1":
        m += [("orbe", orb_paint((110, 200, 130), (24, 92, 58), (8, 30, 20), (170, 255, 150), (236, 255, 226), 7), 2)]
    elif v == "2":
        m += [("fenetre", FENETRE, 2)]
    else:
        m += [("conduit", window_paint(glass=(70, 170, 100), glass_edge=(20, 70, 44), coil=(170, 255, 150),
                                       coil_core=(236, 255, 226), between=(60, 150, 90), turns=12, hi=(226, 255, 230)), 2),
              ("bobine", BOBINE, 1),
              ("cassure", orient_paint([(0, (214, 204, 204)), (0.25, (130, 120, 128)), (0.5, (64, 58, 66)), (1, (26, 22, 28))]), 1)]
    return m


def binding_post(b, p, mat_body="cuivre", mat_top="cuivre_d", h=0.045, r=0.018):
    """Borne de raccordement (gros plot à visser) : là où l'on branche les câbles de la maison."""
    b.revolve([(p[1], r * 1.25), (p[1] + 0.010, r * 1.25), (p[1] + 0.012, r), (p[1] + h, r), (p[1] + h + 0.006, 0.0)],
              mat_body, n=6, cx=p[0], cz=p[2], smooth=False)
    b.revolve([(p[1] + h * 0.55, r * 1.08), (p[1] + h * 0.80, r * 1.08)], mat_top, n=6, cx=p[0], cz=p[2], smooth=False)


def coeur_v1(b):
    """L'Orbe : pied de nacre en petite soucoupe (trois points gravés, deux bornes de cuivre), anneau de cuivre,
    sphère de verre vert à spires lumineuses dans une cage de quatre côtes de cuivre, chapeau de nacre, halo de cuivre
    et cristal vert au sommet."""
    prof = [(0.0, 0.0), (0.0, 0.150), (0.010, 0.190), (0.030, 0.212), (0.055, 0.214), (0.085, 0.196), (0.120, 0.160),
            (0.172, 0.112)]
    b.revolve(prof, "nacre", n=16)
    b.tube_path(circle_h(0, 0.050, 0, 0.216, 14), 0.006, "cuivre", n=3, closed=True)
    b.tube_path(circle_h(0, 0.176, 0, 0.122, 16), 0.014, "cuivre", n=4, closed=True)
    for a in (0.62 * math.pi, 0.75 * math.pi, 0.88 * math.pi):
        b.blob(ring_pt(0, 0, 0.184, a, 0.100), (0.011, 0.009, 0.011), "nacre_d", rings=2, n=6)
    # deux bornes de cuivre sur le pied (côtés sud-est et nord-ouest de la caméra)
    for a in (0.25 * math.pi, 1.25 * math.pi):
        binding_post(b, ring_pt(0, 0, 0.165, a, 0.118))
    C = (0.0, 0.405, 0.0); R = 0.215
    b.sphere_uv(C, R, "orbe", rings=9, n=16)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + math.pi / 4
        path = []
        for i in range(6):
            el = math.radians(-58 + i * (128 / 5))
            path.append(ring_pt(0, 0, (R + 0.012) * math.cos(el), a, C[1] + (R + 0.012) * math.sin(el)))
        b.tube_path(path, 0.013, "cuivre", n=4, ref=(0.0, 1.0, 0.0))
    b.revolve([(0.585, 0.090), (0.610, 0.078), (0.640, 0.050), (0.660, 0.0)], "nacre", n=12)
    b.revolve([(0.640, 0.042), (0.648, 0.048), (0.664, 0.048), (0.672, 0.032)], "cuivre", n=12, smooth=False)
    halo(b, 0.740, 0.090, "cuivre", r_tube=0.011, n=14, rods_from=(0.665, 0.032))
    b.bipyramid((0.0, 0.742, 0.0), (0, 1, 0), 0.090, 0.160, 0.044, "lueur", n=6)


def coeur_v2(b):
    """La Goutte : le corps du pistolet debout, pointe en haut, posé sur trois ailettes de cuivre ; deux fenêtres
    ovales sur la bobine ; filets de cuivre ; col, cône de verre, halo et cristal au sommet ; une borne de cuivre."""
    tear = teardrop(0.120, 0.840, 0.190, 1.7, steps=12)
    tear = [(y, r) for y, r in tear if y <= 0.760] + [(0.760, Body(tear).r(0.760))]
    body = Body(tear)
    b.loft([[body.point(y, 2 * math.pi * k / 14) for k in range(14)] for y, _ in tear], "nacre", smooth=True, caps=(False, True))
    for thc in (0.75 * math.pi, -0.25 * math.pi):
        window_patch(b, body, 0.340, thc, 0.125, 0.55, 0.006, "fenetre", "cuivre", 0.0070, K=3, M=12, rim_pts=12)
    for th in (0.25 * math.pi, -0.75 * math.pi):
        path = [body.point(y, th, 0.002) for y in [0.17 + 0.095 * i for i in range(7)]]
        b.tube_path(path, 0.005, "cuivre", n=3)
    # trois ailettes (aucune pointée vers la caméra du jeu : 135 +- 60 degrés et l'arrière)
    for adeg in (75, 195, 315):
        a = math.radians(adeg)
        pts = [(0.150, 0.300), (0.205, 0.210), (0.255, 0.125), (0.290, 0.055), (0.300, 0.012)]
        path = [ring_pt(0, 0, r, a, y) for r, y in pts]
        sizes = [(0.010, 0.050), (0.011, 0.058), (0.011, 0.055), (0.010, 0.042), (0.012, 0.030)]
        b.sweep(path, sizes, "cuivre", n=6, p=3.0, lateral=(-math.sin(a), 0.0, math.cos(a)))
        b.blob(ring_pt(0, 0, 0.300, a, 0.016), (0.026, 0.016, 0.026), "cuivre_d", rings=2, n=8)
    b.tube_path([body.point(0.205, 2 * math.pi * k / 14, 0.004) for k in range(14)], 0.007, "cuivre", n=3, closed=True)
    binding_post(b, body.point(0.150, 0.25 * math.pi, -0.02), h=0.03, r=0.014)
    r0 = body.r(0.760)
    b.revolve([(0.752, r0 + 0.004), (0.760, r0 + 0.014), (0.790, r0 + 0.014), (0.798, r0 + 0.002)], "cuivre", n=12, smooth=False)
    b.revolve([(0.796, r0 - 0.002), (0.840, r0 + 0.008), (0.890, r0 + 0.026), (0.900, r0 + 0.030), (0.904, 0.020)],
              "verre", n=10, smooth=False)
    halo(b, 0.940, 0.100, "cuivre", r_tube=0.012, n=14, rods_from=(0.900, r0 + 0.024))
    b.bipyramid((0.0, 0.910, 0.0), (0, 1, 0), 0.070, 0.120, 0.042, "lueur", n=6)


def coeur_v3(b):
    """L'Éclat : un morceau de l'anneau moteur de la soucoupe (arc posé à plat), nacre dehors, une lèvre de nacre
    le long du bord extérieur ; trois larges bobinages de cuivre ; un conduit de verre vert allumé sur le dessus ;
    deux cassures sombres d'où sortent des fils de cuivre ; un gros éclat de cristal vert planté dans la cassure est."""
    Rm = 0.86
    half = math.radians(31)
    cxa, cza = 0.0, Rm - 0.05        # axe de l'anneau au sud : l'arc bombe vers le nord, face concave vers la caméra
    hw, hh, yc = 0.170, 0.120, 0.134
    P = 4.0

    def arc_pt(t, dr=0.0, y=yc):
        th = -math.pi / 2 + t
        return ring_pt(cxa, cza, Rm + dr, th, y)

    def radial(t):
        th = -math.pi / 2 + t
        return (math.cos(th), 0.0, math.sin(th))
    lat = lambda p: unit((p[0] - cxa, 0.0, p[2] - cza))
    nseg = 10
    ts = [-half + 2 * half * i / nseg for i in range(nseg + 1)]
    b.sweep([arc_pt(t) for t in ts], [(hw, hh)] * (nseg + 1), "nacre", n=12, p=P, lateral=lat, caps=(False, False))
    # lèvre de nacre (bride) le long du bord extérieur, en bas
    b.sweep([arc_pt(t, hw + 0.020, 0.030) for t in ts[1:-1]], [(0.030, 0.026)] * (nseg - 1), "nacre_d", n=6, p=3.0, lateral=lat)

    def sect(t, k, kx=1.0, ky=1.0):
        ang = 2 * math.pi * (k + 0.5) / 12
        c, s_ = math.cos(ang), math.sin(ang)
        ex = math.copysign(abs(c) ** (2 / P), c); ed = math.copysign(abs(s_) ** (2 / P), s_)
        return addv(arc_pt(t), addv(mulv(radial(t), hw * ex * kx), (0.0, hh * ed * ky, 0.0)))
    for end, t in ((0, ts[0]), (1, ts[-1])):
        sgn = -1 if end == 0 else 1
        tang = mulv(unit(sub(arc_pt(t + 0.001), arc_pt(t))), sgn)
        outer = [sect(t, k) for k in range(12)]
        ring = [addv(outer[k], mulv(tang, (0.034 if k % 2 == 0 else -0.012) + 0.012 * math.sin(k * 2.3 + end))) for k in range(12)]
        inner = [addv(sect(t, k, 0.78, 0.78), mulv(tang, -0.024)) for k in range(12)]
        b.loft([outer, ring], "cassure", smooth=True, caps=(False, False), outward=lambda p, tg=tang: tg)
        b.loft([ring, inner], "cassure", smooth=True, caps=(False, True), outward=lambda p, tg=tang: tg)
        rad = radial(t)
        for j, (dx, dy, ln) in enumerate(((-0.07, 0.04, 0.11), (0.06, 0.01, 0.08), (0.0, -0.05, 0.10))):
            p0 = addv(arc_pt(t), addv(mulv(rad, dx), (0.0, dy, 0.0)))
            p1 = addv(p0, addv(mulv(tang, ln * 0.6), (0.0, 0.02 + 0.012 * j, 0.0)))
            p2 = addv(p1, addv(mulv(tang, ln * 0.4), mulv(rad, 0.03 * (1 if j % 2 else -1))))
            b.tube_path([p0, p1, p2], 0.007, "cuivre", n=4)
    # gros éclat de cristal vert planté dans la cassure est
    t = ts[-1]
    tang = unit(sub(arc_pt(t + 0.001), arc_pt(t)))
    b.bipyramid(addv(arc_pt(t), (0.0, 0.06, 0.0)), addv(tang, (0.0, 0.75, 0.0)), 0.06, 0.21, 0.050, "lueur", n=5, phase=0.3)
    b.bipyramid(addv(arc_pt(t, -0.07), (0.0, 0.03, 0.0)), addv(tang, (0.0, 0.3, 0.0)), 0.03, 0.09, 0.025, "lueur", n=4, phase=0.9)
    # conduit de verre vert allumé, posé dans le dessus
    cpath = [arc_pt(tt, 0.0, yc + hh + 0.002) for tt in ts[1:-1]]
    b.sweep(cpath, [(0.070, 0.022)] * len(cpath), "conduit", n=8, p=2.6, lateral=lat,
            uvfun=lambda i, k, ex, ed: (0.5 + 0.5 * ex, i / (len(cpath) - 1)))
    # trois larges bobinages de cuivre (rayures = spires)
    for j in range(3):
        tc = -half + 2 * half * (j + 0.5) / 3
        bp = [arc_pt(tc - 0.050), arc_pt(tc), arc_pt(tc + 0.050)]
        b.sweep(bp, [(hw + 0.012, hh + 0.012)] * 3, "bobine", n=12, p=P, lateral=lat,
                uvfun=lambda i, k, ex, ed: (0.5 + 0.5 * ed, i / 2.0))
    # deux bornes de cuivre sur le dessus, entre les bobinages (on y branche la maison)
    for tt in (-half / 3, half / 3):
        binding_post(b, arc_pt(tt, -0.110, yc + hh - 0.010), h=0.035, r=0.016)


# ================================================================ la copie (humaine)
def mats_copie(v):
    m = [("rouge", ROUGE, 1), ("chrome", CHROME, 1), ("gris", GRIS, 1), ("noir", NOIR, 1), ("caoutchouc", CAOUTCHOUC, 1),
         ("lueur", LUEUR_H, 1), ("borne_r", BORNE_R, 1), ("plomb", PLOMB, 1), ("fil", FIL, 1), ("cadran", CADRAN, 1),
         ("etiquette", ETIQUETTE, 1)]
    if v == "1":
        m += [("bocal", orb_paint((120, 176, 136), (40, 88, 60), (16, 36, 26), (255, 196, 104), (255, 242, 204), 6,
                                  hi=(240, 255, 244), width=0.28), 2)]
    elif v == "2":
        m += [("hublot", window_paint(glass=(60, 110, 84), glass_edge=(20, 44, 32), coil=(255, 208, 120), coil_core=(255, 246, 214),
                                      between=(40, 76, 58), turns=4), 2), ("tube", TUBE, 1)]
    else:
        m += [("neon", orient_paint([(0, (240, 255, 230)), (0.5, (160, 255, 140)), (1, (100, 230, 110))]), 1), ("tube", TUBE, 1),
              ("jante", orient_paint([(0, (190, 196, 206)), (0.35, (138, 144, 156)), (0.55, (90, 94, 106)), (1, (48, 50, 58))]), 1)]
    return m


def car_battery(b, c, ang=0.0, s=1.0):
    """Batterie de voiture (environ 26 x 17 x 20 cm) : bac noir, couvercle gris, étiquette, deux bornes (rouge +, plomb -)."""
    cx, cy, cz = c
    b.box((cx, cy + 0.085 * s, cz), (0.130 * s, 0.085 * s, 0.087 * s), "noir", ang)
    b.box((cx, cy + 0.180 * s, cz), (0.132 * s, 0.010 * s, 0.089 * s), "gris", ang)
    b.box(rot_y((cx, cy + 0.10 * s, cz + 0.088 * s), ang, c), (0.090 * s, 0.035 * s, 0.002 * s), "etiquette", ang)
    for dx, mat in ((-0.085, "borne_r"), (0.085, "plomb")):
        p = rot_y((cx + dx * s, cy + 0.19 * s, cz - 0.045 * s), ang, c)
        b.revolve([(p[1], 0.016 * s), (p[1] + 0.022 * s, 0.014 * s), (p[1] + 0.026 * s, 0.0)], mat, n=6, cx=p[0], cz=p[2], smooth=False)
    return [rot_y((cx + dx * s, cy + 0.215 * s, cz - 0.045 * s), ang, c) for dx in (-0.085, 0.085)]


def cable(b, pts, r=0.008, steps=7):
    """Câble souple (courbe de Bézier passant par les points de contrôle)."""
    def bez(t):
        P = list(pts)
        while len(P) > 1:
            P = [tuple(lerp(P[i][k], P[i + 1][k], t) for k in range(3)) for i in range(len(P) - 1)]
        return P[0]
    b.tube_path([bez(i / steps) for i in range(steps + 1)], r, "caoutchouc", n=4)


def coil(b, c, r, h, n=12):
    """Bobine de fil de cuivre (cylindre rayé de spires) d'axe vertical."""
    b.revolve([(c[1], r * 0.92), (c[1] + 0.004, r), (c[1] + h - 0.004, r), (c[1] + h, r * 0.92)], "fil", n=n,
              cx=c[0], cz=c[2], uvfun=lambda i, k: (0.5, [0.0, 0.02, 0.98, 1.0][i]))


def copie_v1(b):
    """Le Bocal : caisse d'acier rouge sur quatre patins, bord chromé, poignées chromées, deux cadrans ; batterie de
    voiture sanglée devant ; bobine de cuivre ; gros bocal de verre (tube à vide rond) dans une cage chromée ;
    cerceau chromé et ampoule verte."""
    b.box((0.0, 0.140, 0.0), (0.235, 0.110, 0.175), "rouge")
    for sz in (-1, 1):
        b.box((0.0, 0.244, sz * 0.177), (0.240, 0.008, 0.006), "chrome")
    for sx in (-1, 1):
        b.box((sx * 0.237, 0.244, 0.0), (0.006, 0.008, 0.177), "chrome")
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 0.200, 0.015, sz * 0.140), (0.025, 0.015, 0.025), "caoutchouc")
    for sx in (-1, 1):
        b.tube_path([(sx * 0.236, 0.200, -0.080), (sx * 0.285, 0.200, -0.060), (sx * 0.285, 0.200, 0.060), (sx * 0.236, 0.200, 0.080)],
                    0.009, "chrome", n=4)
    for dz in (-0.075, 0.035):
        b.disc((-0.236, 0.150, dz), (-1, 0, 0), 0.040, "cadran", n=10, push=0.002)
        b.tube_path([(-0.238, 0.150 + 0.042 * math.cos(2 * math.pi * k / 8), dz + 0.042 * math.sin(2 * math.pi * k / 8)) for k in range(8)],
                    0.005, "chrome", n=3, closed=True, ref=(1.0, 0.0, 0.0))
    t1, t2 = car_battery(b, (0.0, 0.03, 0.270), ang=0.0, s=0.95)
    b.box((0.0, 0.110, 0.270), (0.128, 0.012, 0.089), "caoutchouc")
    coil(b, (0.0, 0.251, 0.0), 0.110, 0.075, n=14)
    C = (0.0, 0.470, 0.0); R = 0.175
    b.sphere_uv(C, R, "bocal", rings=8, n=14)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        path = [ring_pt(0, 0, (R + 0.008) * math.cos(math.radians(-62 + i * 26.4)), a, C[1] + (R + 0.008) * math.sin(math.radians(-62 + i * 26.4)))
                for i in range(6)]
        b.tube_path(path, 0.007, "chrome", n=4)
    b.tube_path(circle_h(0, C[1] + 0.05, 0, (R + 0.009) * math.cos(math.asin(0.05 / R)), 12), 0.006, "chrome", n=4, closed=True)
    b.revolve([(0.630, 0.060), (0.650, 0.050), (0.668, 0.030), (0.676, 0.0)], "chrome", n=12)
    halo(b, 0.745, 0.090, "chrome", r_tube=0.008, n=12, rods_from=(0.665, 0.028))
    b.revolve([(0.672, 0.016), (0.690, 0.016)], "gris", n=8, smooth=False)
    b.blob((0.0, 0.738, 0.0), (0.036, 0.050, 0.036), "lueur", rings=5, n=10)
    cable(b, [t1, (t1[0] - 0.05, 0.40, t1[2] + 0.06), (-0.10, 0.36, 0.08), (-0.08, 0.30, 0.06)], 0.009, steps=6)
    cable(b, [t2, (t2[0] + 0.06, 0.38, t2[2] + 0.05), (0.11, 0.34, 0.07), (0.08, 0.30, 0.06)], 0.009, steps=6)


def copie_v2(b):
    """La Fusée : ballon d'eau chaude peint en rouge, en fusée des années 50, sur trois ailerons rouges à boules
    chromées ; bagues grises, hublot rond chromé sur la bobine ; col chromé, tube à vide, cerceau et ampoule verte ;
    batterie de voiture posée à côté, reliée par deux câbles."""
    prof = [(0.150, 0.0), (0.158, 0.075), (0.185, 0.135), (0.230, 0.165), (0.280, 0.170), (0.600, 0.170),
            (0.660, 0.155), (0.720, 0.115), (0.780, 0.060)]
    body = Body(prof)
    b.loft([[body.point(y, 2 * math.pi * k / 14) for k in range(14)] for y, _ in prof], "rouge", smooth=True, caps=(False, True))
    for y in (0.300, 0.580):
        b.revolve([(y - 0.016, 0.172), (y - 0.012, 0.182), (y + 0.012, 0.182), (y + 0.016, 0.172)], "gris", n=14, smooth=False)
    window_patch(b, body, 0.440, 0.75 * math.pi, 0.090, 0.55, 0.012, "hublot", "chrome", 0.011, K=3, M=12, rim_pts=12, rim_n=4)
    for adeg in (75, 195, 315):
        a = math.radians(adeg)
        pts = [(0.160, 0.440), (0.200, 0.330), (0.255, 0.200), (0.300, 0.090), (0.315, 0.040)]
        path = [ring_pt(0, 0, r, a, y) for r, y in pts]
        sizes = [(0.008, 0.030), (0.008, 0.070), (0.009, 0.080), (0.009, 0.060), (0.009, 0.030)]
        b.sweep(path, sizes, "rouge", n=6, p=3.5, lateral=(-math.sin(a), 0.0, math.cos(a)))
        b.blob(ring_pt(0, 0, 0.318, a, 0.030), (0.030, 0.030, 0.030), "chrome", rings=3, n=6)
    b.revolve([(0.772, 0.066), (0.780, 0.074), (0.810, 0.074), (0.818, 0.050)], "chrome", n=12, smooth=False)
    b.revolve([(0.816, 0.040), (0.830, 0.044), (0.930, 0.044), (0.950, 0.036), (0.966, 0.0)], "tube", n=10,
              uvfun=lambda i, k: (abs((k / 10.0) % 0.5 - 0.25) * 4 * 0.9 + 0.05, [0.95, 0.88, 0.12, 0.06, 0.0][i]))
    halo(b, 0.990, 0.090, "chrome", r_tube=0.008, n=14, rods_from=(0.810, 0.060))
    b.revolve([(0.962, 0.012), (0.985, 0.012)], "gris", n=6, smooth=False)
    b.blob((0.0, 1.010, 0.0), (0.030, 0.038, 0.030), "lueur", rings=5, n=8)
    t1, t2 = car_battery(b, (0.320, 0.0, 0.330), ang=math.radians(-25), s=0.95)
    p_in1 = body.point(0.300, math.radians(60), 0.0)
    p_in2 = body.point(0.250, math.radians(40), 0.0)
    cable(b, [t1, (t1[0], 0.33, t1[2]), (0.20, 0.36, 0.25), p_in1], 0.009, steps=6)
    cable(b, [t2, (t2[0] + 0.03, 0.30, t2[2] - 0.02), (0.22, 0.30, 0.18), p_in2], 0.009, steps=6)


def copie_v3(b):
    """Le Tore : bâti d'acier rouge à quatre pieds ; jante de voiture posée à plat, six bobines de cuivre enroulées
    autour ; tube néon vert sur le dessus de la jante (le conduit copié) ; batterie de voiture au centre et trois
    tubes à vide ; mât chromé avec cerceau et ampoule verte."""
    yr, Rr = 0.300, 0.300
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 0.250, 0.135, sz * 0.250), (0.018, 0.135, 0.018), "rouge")
            b.box((sx * 0.250, 0.008, sz * 0.250), (0.030, 0.008, 0.030), "caoutchouc")
    for sx in (-1, 1):
        b.box((sx * 0.250, 0.255, 0.0), (0.018, 0.015, 0.268), "rouge")
        b.box((0.0, 0.255, sx * 0.250), (0.268, 0.015, 0.018), "rouge")
    b.box((0.0, 0.080, 0.0), (0.230, 0.008, 0.230), "gris")
    n = 18
    path = circle_h(0, yr, 0, Rr, n)
    b.sweep(path + [path[0]], [(0.050, 0.036)] * (n + 1), "jante", n=6, p=2.4,
            lateral=lambda p: unit((p[0], 0.0, p[2])), caps=(False, False))
    for j in range(6):
        a = 2 * math.pi * j / 6 + math.pi / 6
        pts = [ring_pt(0, 0, Rr, a + d, yr) for d in (-0.13, 0.0, 0.13)]
        b.sweep(pts, [(0.060, 0.046)] * 3, "fil", n=6, p=2.4, lateral=lambda p: unit((p[0], 0.0, p[2])),
                uvfun=lambda i, k, ex, ed: (0.5 + 0.5 * ed, i / 2.0))
    b.tube_path(circle_h(0, yr + 0.046, 0, Rr, 18), 0.020, "neon", n=4, closed=True)
    t1, t2 = car_battery(b, (0.0, 0.088, 0.0), ang=0.0, s=0.9)
    for dx in (-0.075, 0.0, 0.075):
        b.revolve([(0.268, 0.020), (0.280, 0.024), (0.340, 0.022), (0.352, 0.012), (0.356, 0.0)], "tube", n=8,
                  cx=dx, cz=0.040, uvfun=lambda i, k: (abs((k / 8.0) % 0.5 - 0.25) * 4 * 0.9 + 0.05, [0.97, 0.9, 0.1, 0.03, 0.0][i]))
        b.revolve([(0.258, 0.024), (0.270, 0.024)], "noir", n=6, cx=dx, cz=0.040, smooth=False)
    cable(b, [t1, (t1[0] - 0.05, 0.36, t1[2] - 0.10), (-0.20, 0.36, -0.10), ring_pt(0, 0, Rr - 0.05, math.radians(210), yr)], 0.008, steps=6)
    cable(b, [t2, (t2[0] + 0.05, 0.36, t2[2] - 0.10), (0.20, 0.36, -0.10), ring_pt(0, 0, Rr - 0.05, math.radians(330), yr)], 0.008, steps=6)
    b.tube_path([(0.0, 0.258, -0.250), (0.0, 0.600, -0.250), (0.0, 0.690, -0.200), (0.0, 0.720, -0.120)], 0.012, "chrome", n=5)
    halo(b, 0.790, 0.080, "chrome", r_tube=0.008, n=14, cx=0.0, cz=-0.100, rods_from=None)
    b.tube_path([(0.0, 0.720, -0.120), (0.0, 0.760, -0.100)], 0.010, "gris", n=5)
    b.blob((0.0, 0.795, -0.100), (0.032, 0.044, 0.032), "lueur", rings=5, n=8)
    b.tube_path([(0.0, 0.790, -0.180), (0.0, 0.790, -0.250), (0.0, 0.700, -0.250)], 0.004, "chrome", n=3)


VARIANTS = {
    ("coeur", "1"): ("L'Orbe", mats_coeur, coeur_v1),
    ("coeur", "2"): ("La Goutte", mats_coeur, coeur_v2),
    ("coeur", "3"): ("L'Eclat", mats_coeur, coeur_v3),
    ("copie", "1"): ("Le Bocal", mats_copie, copie_v1),
    ("copie", "2"): ("La Fusee", mats_copie, copie_v2),
    ("copie", "3"): ("Le Tore", mats_copie, copie_v3),
}
EMISSIVE = {"lueur", "orbe", "fenetre", "conduit", "bocal", "hublot", "tube", "neon"}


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
        out.append(tuple(c / l for c in n) if l > 0 else (0.0, 1.0, 0.0))
    return out


def compute_uv(b, N):
    """Colonne de la matière ; dans la colonne : uv explicites, ou orientation (u = face tournée vers la caméra du
    jeu, sud-ouest ; v = 0 pour une face vers le haut, 1 vers le bas)."""
    UV = []
    for m, n, ex in zip(b.MAT, N, b.UVX):
        col, w = b.col[m]
        if ex is not None:
            ul, v = ex
        else:
            ul, v = 0.5 + 0.40 * (-n[0] + n[2]) / math.sqrt(2), (1 - n[1]) / 2
        ul = min(1.0, max(0.0, ul))
        u = (col * COLW + 2 + (w * COLW - 4) * ul) / TEX
        v = 0.02 + 0.96 * min(1.0, max(0.0, v))
        UV.append((u, v))
    return UV


def texture(b):
    img = [[(0, 0, 0, 255)] * TEX for _ in range(TEX)]
    for name, paint, w in b.materials:
        x0 = b.col[name][0] * COLW
        for y in range(TEX):
            v = ((y + 0.5) / TEX - 0.02) / 0.96
            for x in range(w * COLW):
                ul = ((x + 0.5) - 2) / (w * COLW - 4)
                img[y][x0 + x] = clamp_rgb(paint(min(1, max(0, ul)), min(1, max(0, v)))) + (255,)
    return img


# ---------------------------------------------------------------- style « esprit du jeu » (2026-12-01)
# L'Orbe repeinte dans l'esprit graphique de Project Zomboid (~/.claude/skills/pz-mod-docs/references/style-pz.md),
# comme la soucoupe style C « Sous la bâche » : métal gris terne et poussiéreux au lieu de la nacre irisée, cuivre
# oxydé (vert-de-gris), verre fumé sombre où la bobine se devine à peine, une faible lueur vert pâle au cœur
# seulement (saturation < 50 %, aucun pixel vif : le Cœur n'a pas de vraie source de lumière), cristal du sommet en
# verre gris-vert éteint ; grain par texel, marbrures, poussière dessus, crasse dessous. Mêmes matières, même ordre,
# mêmes largeurs que mats_coeur("1") : le dépliage (uv du .x) ne change pas. Les peintures d'origine restent
# au-dessus pour --verifier (page de choix).
def _h2(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _h2(ix, iy, seed), _h2(ix + 1, iy, seed)
    c, d = _h2(ix, iy + 1, seed), _h2(ix + 1, iy + 1, seed)
    return lerp(lerp(a, b, fx), lerp(c, d, fx), fy)


def _fbm(x, y, seed=0):
    return (_vnoise(x, y, seed) * 0.57 + _vnoise(x * 2.1, y * 2.1, seed + 1) * 0.29
            + _vnoise(x * 4.3, y * 4.3, seed + 2) * 0.14)


def _shade(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


S_DUST = (122, 112, 94)        # poussière (terre sèche du Kentucky)
S_GRIME = (66, 60, 50)         # crasse dans les creux
S_CU_HI, S_CU_LO, S_VERDI = (146, 116, 84), (66, 52, 40), (96, 114, 98)   # cuivre oxydé (soucoupe C)


def s_metal(u, v):
    """Pied et chapeau : métal gris terne (alu de la soucoupe C, plus sombre), poussière sur le dessus, crasse dessous."""
    c = grad([(0, (148, 145, 136)), (0.35, (130, 127, 119)), (0.55, (106, 104, 98)), (0.72, (86, 84, 80)),
              (1, (50, 48, 46))], v)
    c = _shade(c, 1.0 + 0.12 * (_fbm(u * 2.0, v * 7.0, 31) - 0.5))
    c = mixc(c, S_DUST, smoothstep(0.50, 0.12, v) * (0.18 + 0.40 * smoothstep(0.35, 0.75, _fbm(u * 3, v * 11, 32))))
    c = mixc(c, S_GRIME, smoothstep(0.55, 0.95, v) * 0.45 * _fbm(u * 4, v * 9, 33))
    return c


def s_metal_d(u, v):
    """Points gravés : creux sombres."""
    return mixc(grad([(0, (82, 80, 74)), (1, (38, 36, 34))], v), S_GRIME, 0.25)


def s_copper(u, v):
    c = grad([(0, S_CU_HI), (0.5, (106, 84, 62)), (1, S_CU_LO)], v)
    c = mixc(c, S_VERDI, 0.70 * smoothstep(0.38, 0.68, _fbm(u * 3, v * 9, 41)))
    c = _shade(c, 1.0 - 0.18 * smoothstep(0.62, 0.85, _fbm(u * 5, v * 17, 42)))
    return c


def s_copper_d(u, v):
    c = grad([(0, (100, 80, 60)), (1, (44, 36, 30))], v)
    return mixc(c, S_VERDI, 0.35 * smoothstep(0.4, 0.7, _fbm(u * 3, v * 9, 43)))


def s_crystal(u, v):
    """Cristal du sommet : verre gris-vert éteint, facettes un peu différentes."""
    c = grad([(0, (126, 136, 126)), (0.5, (90, 102, 92)), (1, (54, 62, 56))], v)
    return _shade(c, 0.94 + 0.10 * (u - 0.5) + 0.06 * (_fbm(u * 4, v * 6, 51) - 0.5))


def s_glass(u, v):
    return grad([(0, (112, 120, 114)), (1, (40, 46, 44))], v)


def s_dark(u, v):
    return grad([(0, (70, 68, 64)), (1, (26, 25, 24))], v)


def s_orb(u, v, turns=7):
    """Sphère de verre fumé (u = longitude, v = latitude, 0 = pôle haut) : spires de cuivre à peine visibles,
    irrégulières ; faible lueur vert pâle au cœur ; poussière sur le haut, coulures de crasse ; reflet terne."""
    c = grad([(0, (90, 98, 94)), (0.45, (56, 64, 60)), (1, (32, 37, 35))], v)
    if 0.22 < v < 0.80:
        ph = ((v - 0.22) / 0.58 * turns + 0.35 * (_fbm(u * 5, v * 2, 61) - 0.5)) % 1.0
        d = abs(ph - 0.5) * 2
        wdt = 0.36 + 0.22 * _vnoise(u * 9, int((v - 0.22) / 0.58 * turns), 62)
        if d < wdt:
            k = (1 - d / wdt) * (0.45 + 0.55 * _fbm(u * 4, v * 3, 63))
            c = mixc(c, (84, 80, 64), min(1.0, k * 0.8))
    heart = math.exp(-((v - 0.5) / 0.075) ** 2) * (0.55 + 0.45 * _fbm(u * 5, v * 4, 64))
    c = mixc(c, (122, 148, 108), 0.70 * heart)
    c = mixc(c, (98, 94, 82), smoothstep(0.38, 0.06, v) * (0.15 + 0.35 * _fbm(u * 6, v * 12, 65)))
    if _vnoise(u * 40, 0.5, 66) > 0.72 and v > 0.15:
        c = _shade(c, 0.88)                                       # coulures sous le chapeau
    dd = math.hypot(((u * 4) % 1.0 - 0.35) / 0.12, (v - 0.22) / 0.06)
    if dd < 1:
        c = mixc(c, (104, 108, 102), 0.40 * (1 - dd * dd))        # reflet terne
    return c


def mats_coeur_style(v):
    """Même liste que mats_coeur(v) (noms, ordre, largeurs), peintures dans l'esprit du jeu (L'Orbe seulement)."""
    assert v == "1", "style du jeu : seulement L'Orbe (coeur 1)"
    return [("nacre", s_metal, 1), ("nacre_d", s_metal_d, 1), ("cuivre", s_copper, 1), ("cuivre_d", s_copper_d, 1),
            ("lueur", s_crystal, 1), ("verre", s_glass, 1), ("sombre", s_dark, 1), ("orbe", s_orb, 2)]


def texture_style(b, var="1"):
    """Texture de l'Orbe dans l'esprit du jeu : peintures de mats_coeur_style, puis grain (±5 par texel) et
    marbrures lentes dans chaque colonne. Même dépliage que texture(b)."""
    mats = mats_coeur_style(var)
    assert [(n, w) for n, _, w in mats] == [(n, w) for n, _, w in b.materials], "matières différentes : uv changés"

    class _Mats:
        pass
    s = _Mats()
    s.materials, s.col = mats, b.col
    img = texture(s)
    for name, _, w in mats:
        x0 = b.col[name][0] * COLW
        for y in range(TEX):
            row = img[y]
            for x in range(x0, x0 + w * COLW):
                r, g, bb, a = row[x]
                k = 1.0 + 0.07 * (_fbm(x / 6.0, y / 14.0, 71) - 0.5)
                n = (_h2(x, y, 72) - 0.5) * 10
                row[x] = clamp_rgb((r * k + n, g * k + n, bb * k + n * 0.9)) + (255,)
    return img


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


def emissive_columns(kind, var):
    """Colonnes de la texture (index de colonne de 16 px) des matières lumineuses, pour les rendus."""
    _, mf, _ = VARIANTS[(kind, var)]
    b = Builder(mf(var))
    cols = set()
    for name, _, w in b.materials:
        if name in EMISSIVE:
            c0, w = b.col[name]
            cols.update(range(c0, c0 + w))
    return cols


def make(kind, var, out):
    title, mf, fn = VARIANTS[(kind, var)]
    b = Builder(mf(var))
    fn(b)
    N = normals(b.V, b.F)
    UV = compute_uv(b, N)
    name = f"{kind}_v{var}"
    write_x(os.path.join(out, name + ".x"), b.V, b.F, N, UV, name, "tex_" + name)
    write_png(os.path.join(out, "tex_" + name + ".png"), texture(b))
    xs = [p[0] for p in b.V]; ys = [p[1] for p in b.V]; zs = [p[2] for p in b.V]
    print(f"{name} {title} : {len(b.V)} sommets, {len(b.F)} triangles ; x {min(xs):+.3f}..{max(xs):+.3f}  "
          f"y {min(ys):+.3f}..{max(ys):+.3f}  z {min(zs):+.3f}..{max(zs):+.3f}")
    return len(b.F)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    if args[0] == "tout":
        out = args[1] if len(args) > 1 else os.path.dirname(os.path.abspath(__file__))
        os.makedirs(out, exist_ok=True)
        for kind, var in VARIANTS:
            make(kind, var, out)
        return
    if len(args) < 2 or (args[0], args[1]) not in VARIANTS:
        sys.exit(__doc__)
    out = args[2] if len(args) > 2 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    make(args[0], args[1], out)


if __name__ == "__main__":
    main()
