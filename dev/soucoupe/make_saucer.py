#!/usr/bin/env python3
"""Soucoupe écrasée du site de crash (Retro Ray Gun, comté de Knox, juillet 1993) : modèle DirectX .x (texte) et
texture PNG, en quatre variantes. Même famille que le pistolet de politesse « Goutte » : coque de nacre irisée,
verre vert où l'on voit une bobine verte lumineuse, filets et halo de cuivre, cristal vert. Python standard seulement.

Usage : python3 -I -B make_saucer.py <1|2|3|4> [dossier de sortie] [--sans-sol]
  écrit <dossier>/soucoupe_vN.x et <dossier>/soucoupe_vN.png (dossier par défaut : celui du script) ;
  --sans-sol : sans les taches plates posées au sol (cratère, traînée brûlée, terre piétinée), si le sol est fait
               avec des tuiles du jeu (et les éclats semés sur la traînée de V1) ; le reste (talus, débris, bâche,
               cordes, piquets) reste dans le modèle.

  1  La Plantée     soucoupe entière penchée de 20 degrés, le bord enfoncé dans un talus, traînée brûlée derrière
  2  La Brisée      cassée en deux moitiés écartées ; dôme fendu ; anneau et bobines de cuivre visibles
  3  La Bâchée      à moitié sous une bâche de l'armée déchirée, cordes et piquets ; le dôme dépasse
  4  L'Éclaireuse   petite soucoupe d'éclaireur sur la tranche, calée sur ses pieds, trappe ouverte

Repère du fichier : mètres, +Y vers le haut, origine au sol (y = 0) au centre du rectangle d'emprise (X, Z) ;
+X = est, +Z = sud quand le modèle est posé sans rotation (la caméra du jeu regarde du sud-ouest vers le nord-est).
Rien sous y = 0 (les parties enterrées sont coupées au ras du sol). Faces tournées vers l'extérieur (volume signé
positif, comme le pistolet) ; les éclats de verre fins ont deux faces. Texture 512 x 512, une seule, v = 0 en haut :
  - zones peintes en 2D (u, v suivent la surface) : dessus et dessous de la coque (projection de dessus), bande des
    hublots (un hublot par secteur), verre du dôme (un tour complet), coupe intérieure, sol, bâche ;
  - colonnes « orientation » de 16 px (comme le pistolet) : v = orientation verticale de la face.
"""
import math, os, struct, sys, zlib

TEX = 512
REG = {
    "top": (0, 0, 256, 256), "bot": (256, 0, 256, 256),
    "rimA": (0, 256, 256, 64), "rimB": (256, 256, 256, 64),
    "dome": (0, 320, 256, 64), "int": (256, 320, 256, 64),
    "ground": (0, 384, 256, 128), "cloth": (256, 384, 128, 128),
    "bobine": (496, 384, 16, 128),
}
ORIENT = ["cuivre", "sombre", "lueur", "corde", "bois", "verre", "nacre"]
COLX, COLY, COLW, COLH = 384, 384, 16, 128
RT = 3.0          # rayon (unités de la grande soucoupe) couvert par les zones « top » et « bot »
TAU = 2 * math.pi


# ================================================================ vecteurs
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mulv(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    l = math.sqrt(dot(a, a))
    return mulv(a, 1 / l) if l > 1e-12 else (0.0, 1.0, 0.0)
def lerp(a, b, t): return a + (b - a) * t
def lerpv(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
def mixc(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def clamp01(x): return 0.0 if x < 0 else 1.0 if x > 1 else x
def smooth(e0, e1, x):
    t = clamp01((x - e0) / (e1 - e0)) if e1 != e0 else (1.0 if x >= e1 else 0.0)
    return t * t * (3 - 2 * t)
def centroid(pts): return tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))


def rot_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((1, 0, 0), (0, c, -s), (0, s, c))
def rot_y(deg):
    """Lacet : envoie +X vers (cos, 0, sin) (vers le sud pour 90 degrés)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, 0, -s), (0, 1, 0), (s, 0, c))
def rot_z(deg):
    """Roulis : +X monte pour un angle positif."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))
def mmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def apply(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2], m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
            m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2])
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def axis_rot(axis, deg):
    """Rotation d'angle deg autour d'un axe quelconque (Rodrigues)."""
    x, y, z = unit(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    C = 1 - c
    return ((c + x * x * C, x * y * C - z * s, x * z * C + y * s),
            (y * x * C + z * s, c + y * y * C, y * z * C - x * s),
            (z * x * C - y * s, z * y * C + x * s, c + z * z * C))


# ================================================================ bruit
def h2(ix, iy, seed=0):
    x = (ix * 374761393 + iy * 668265263 + seed * 982451653) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    x ^= x >> 16
    return (x & 0xffffff) / float(0x1000000)


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = h2(ix, iy, seed), h2(ix + 1, iy, seed)
    c, d = h2(ix, iy + 1, seed), h2(ix + 1, iy + 1, seed)
    return lerp(lerp(a, b, fx), lerp(c, d, fx), fy)


def fbm(x, y, seed=0, octaves=3):
    s, a, n = 0.0, 0.5, 0.0
    for o in range(octaves):
        s += a * vnoise(x * (2 ** o), y * (2 ** o), seed + 17 * o)
        n += a; a *= 0.5
    return s / n


def rnd(i, seed=0):
    return h2(i, 7919, seed)


# ================================================================ pièces
class Piece:
    """Triangles d'une matière. UV : (s, t) dans la zone de la matière (matières peintes en 2D), ou None (matières
    « orientation », calculées à la fin d'après la normale). N : normales données (sinon calculées)."""
    def __init__(self, mat, P, T, UV=None, N=None, flat=False, two=False, ground=False):
        self.mat, self.P, self.T, self.UV, self.N = mat, list(P), list(T), UV, N
        self.flat, self.two, self.ground = flat, two, ground

    def xf(self, M, t=(0.0, 0.0, 0.0)):
        self.P = [add(apply(M, p), t) for p in self.P]
        if self.N:
            self.N = [unit(apply(M, n)) for n in self.N]
        return self

    def scale(self, sx, sy, sz):
        self.P = [(p[0] * sx, p[1] * sy, p[2] * sz) for p in self.P]
        if self.N:
            self.N = [unit((n[0] / sx, n[1] / sy, n[2] / sz)) for n in self.N]
        return self


def xf_all(pieces, M, t=(0.0, 0.0, 0.0)):
    for p in pieces:
        p.xf(M, t)
    return pieces


def fix_by_normals(P, T, N):
    out = []
    for a, b, c in T:
        fn = cross(sub(P[b], P[a]), sub(P[c], P[a]))
        nn = add(add(N[a], N[b]), N[c])
        out.append((a, b, c) if dot(fn, nn) >= 0 else (a, c, b))
    return out


def fix_by_volume(P, T):
    vol = sum(dot(P[a], cross(P[b], P[c])) for a, b, c in T)
    return T if vol >= 0 else [(a, c, b) for a, b, c in T]


def fix_by_outward(P, T, f):
    out = []
    for a, b, c in T:
        n = cross(sub(P[b], P[a]), sub(P[c], P[a]))
        ctr = centroid([P[a], P[b], P[c]])
        out.append((a, b, c) if dot(n, f(ctr)) >= 0 else (a, c, b))
    return out


def area2(P, t):
    n = cross(sub(P[t[1]], P[t[0]]), sub(P[t[2]], P[t[0]]))
    return math.sqrt(dot(n, n))


# ---------------------------------------------------------------- primitives
def prof_normals(profile, inside):
    out = []
    n = len(profile)
    for i, (r, y) in enumerate(profile):
        a, b = profile[max(0, i - 1)], profile[min(n - 1, i + 1)]
        tr, ty = b[0] - a[0], b[1] - a[1]
        nr, ny = ty, -tr
        l = math.hypot(nr, ny) or 1.0
        nr, ny = nr / l, ny / l
        if (r - inside[0]) * nr + (y - inside[1]) * ny < 0:
            nr, ny = -nr, -ny
        if r < 1e-9:
            nr, ny = 0.0, (1.0 if ny >= 0 else -1.0)
        out.append((nr, ny))
    return out


def revolve(profile, mat, seg, a0=0.0, a1=TAU, uvf=None, inside=(0.0, 0.0)):
    """Surface de révolution autour de Y ; profil [(r, y)] ; arc [a0, a1] (nombres ou listes, une valeur par point
    du profil) ; normales exactes (pas de couture d'ombre). uvf(i, f, r, y, th) -> (s, t)."""
    n = len(profile)
    A0 = a0 if isinstance(a0, list) else [a0] * n
    A1 = a1 if isinstance(a1, list) else [a1] * n
    nr2 = prof_normals(profile, inside)
    P, N, UV, rows = [], [], [], []
    for i, (r, y) in enumerate(profile):
        nr, ny = nr2[i]
        if r < 1e-9:
            P.append((0.0, y, 0.0)); N.append((0.0, ny, 0.0))
            UV.append(uvf(i, 0.5, 0.0, y, 0.0) if uvf else None)
            rows.append([len(P) - 1] * (seg + 1))
            continue
        row = []
        for k in range(seg + 1):
            f = k / seg
            th = A0[i] + (A1[i] - A0[i]) * f
            c, s = math.cos(th), math.sin(th)
            P.append((r * c, y, r * s)); N.append((nr * c, ny, nr * s))
            UV.append(uvf(i, f, r, y, th) if uvf else None)
            row.append(len(P) - 1)
        rows.append(row)
    T = []
    for i in range(n - 1):
        for k in range(seg):
            a, b, c, d = rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]
            for t in ((a, b, c), (a, c, d)):
                if len(set(t)) == 3 and area2(P, t) > 1e-10:
                    T.append(t)
    T = fix_by_normals(P, T, N)
    return Piece(mat, P, T, UV if uvf else None, N)


def same(ring): return max(math.dist(p, ring[0]) for p in ring) < 1e-9


def loft(rings, mat, closed=False, caps=True, flat=False, outward=None):
    """Bandes entre anneaux de même taille (pôles acceptés). Fermé (closed) : tore. Orientation par le volume
    (pièce fermée) ou par outward(centre du triangle)."""
    verts, tris = [], []
    n = len(rings[0])

    def ids(ring):
        if same(ring) and not closed:
            verts.append(ring[0]); return [len(verts) - 1] * n
        verts.extend(ring)
        return list(range(len(verts) - n, len(verts)))
    idx = [ids(r) for r in rings]
    bands = list(zip(idx, idx[1:]))
    if closed:
        bands.append((idx[-1], idx[0]))
    for A, B in bands:
        for k in range(n):
            a0, a1, b0, b1 = A[k], A[(k + 1) % n], B[k], B[(k + 1) % n]
            tris += [(a0, a1, b1), (a0, b1, b0)]
    if not closed and caps:
        for end, ring in ((0, rings[0]), (1, rings[-1])):
            if not same(ring):
                c = len(verts)
                verts.append(centroid(ring)); verts.extend(ring)
                for k in range(n):
                    p, q = c + 1 + k, c + 1 + (k + 1) % n
                    tris.append((c, q, p) if end == 0 else (c, p, q))
    tris = [t for t in tris if len(set(t)) == 3 and area2(verts, t) > 1e-12]
    tris = fix_by_outward(verts, tris, outward) if outward else fix_by_volume(verts, tris)
    return Piece(mat, verts, tris, flat=flat)


def frame_ring(p, T, radius, n, ref=(0.0, 1.0, 0.0), phase=0.0, squash=1.0):
    r_ = ref if abs(dot(unit(ref), T)) < 0.95 else (1.0, 0.0, 0.0)
    Nn = unit(cross(T, r_)); B = cross(T, Nn)
    return [add(p, add(mulv(Nn, radius * math.cos(TAU * k / n + phase)), mulv(B, radius * squash * math.sin(TAU * k / n + phase))))
            for k in range(n)]


def tube(path, radius, mat, n=5, closed=False, caps=True, ref=(0.0, 1.0, 0.0), phase=0.0):
    m = len(path)
    radii = radius if isinstance(radius, list) else [radius] * m
    rings = []
    for i in range(m):
        if closed:
            a, b = path[i - 1], path[(i + 1) % m]
        else:
            a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
        rings.append(frame_ring(path[i], unit(sub(b, a)), radii[i], n, ref, phase))
    return loft(rings, mat, closed=closed, caps=caps)


def torus(center, R, r, mat, nmaj=20, nmin=4, M=I3, a0=0.0, a1=TAU):
    full = abs(a1 - a0 - TAU) < 1e-9
    cnt = nmaj if full else nmaj + 1
    path = []
    for k in range(cnt):
        th = a0 + (a1 - a0) * k / nmaj
        path.append(add(center, apply(M, (R * math.cos(th), 0.0, R * math.sin(th)))))
    return tube(path, r, mat, n=nmin, closed=full, caps=not full, ref=apply(M, (0, 1, 0)), phase=math.pi / nmin)


def cylinder(p0, p1, r, mat, n=8, caps=True, flat=False):
    T = unit(sub(p1, p0))
    rings = [frame_ring(p0, T, r, n), frame_ring(p1, T, r, n)]
    return loft(rings, mat, caps=caps, flat=flat)


def bipyramid(p0, pm, p1, r, mat, n=6, phase=0.0):
    T = unit(sub(p1, p0))
    ring = frame_ring(pm, T, r, n, phase=phase)
    return loft([[p0] * n, ring, [p1] * n], mat, flat=True)


def box(center, half, mat, M=I3):
    hx, hy, hz = half
    P, T, N = [], [], []
    faces = [((1, 0, 0), (0, 1, 0), (0, 0, 1), hx, hy, hz), ((-1, 0, 0), (0, 1, 0), (0, 0, -1), hx, hy, hz),
             ((0, 1, 0), (0, 0, 1), (1, 0, 0), hy, hz, hx), ((0, -1, 0), (0, 0, -1), (1, 0, 0), hy, hz, hx),
             ((0, 0, 1), (1, 0, 0), (0, 1, 0), hz, hx, hy), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), hz, hx, hy)]
    for n_, u, v, d, du, dv in faces:
        base = len(P)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = add(mulv(n_, d), add(mulv(u, su * du), mulv(v, sv * dv)))
            P.append(add(center, apply(M, q))); N.append(apply(M, n_))
        T += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    return Piece(mat, P, fix_by_normals(P, T, N), None, N, flat=True)


def ellipsoid(center, radii, mat, n=8, rings=5, M=I3, flat_bottom=None):
    rs = []
    for i in range(rings + 1):
        a = math.pi * i / rings
        y, rr = -math.cos(a), math.sin(a)
        if flat_bottom is not None:
            y = max(y, flat_bottom)
        rs.append([add(center, apply(M, (radii[0] * rr * math.cos(TAU * k / n), radii[1] * y, radii[2] * rr * math.sin(TAU * k / n))))
                   for k in range(n)])
    return loft(rs, mat)


def shard(center, size, mat, seed, thick=0.035, tilt=12.0, two=False, nside=5):
    """Éclat plat irrégulier (prisme à nside côtés), posé à plat et un peu penché."""
    pts = []
    for k in range(nside):
        a = TAU * (k + 0.35 * (rnd(k, seed) - 0.5)) / nside
        rr = size * (0.55 + 0.6 * rnd(k + 11, seed))
        pts.append((rr * math.cos(a), rr * math.sin(a) * (0.6 + 0.5 * rnd(3, seed))))
    M = mmul(rot_y(360 * rnd(5, seed)), rot_x(tilt * (rnd(6, seed) - 0.5) * 2))
    top = [add(center, apply(M, (x, thick, z))) for x, z in pts]
    bot = [add(center, apply(M, (x, 0.0, z))) for x, z in pts]
    pc = loft([bot, top], mat, flat=True)
    return pc


def ear_clip(pts):
    """Triangulation d'un polygone simple 2D (liste de (x, y)) ; renvoie des indices."""
    n = len(pts)
    idx = list(range(n))
    ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if ar < 0:
        idx.reverse()

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(p, a, b, c):
        return cr(a, b, p) >= -1e-12 and cr(b, c, p) >= -1e-12 and cr(c, a, p) >= -1e-12
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 20000:
        guard += 1
        m = len(idx)
        done = False
        for i in range(m):
            ia, ib, ic = idx[i - 1], idx[i], idx[(i + 1) % m]
            a, b, c = pts[ia], pts[ib], pts[ic]
            if cr(a, b, c) <= 1e-12:
                continue
            if any(inside(pts[j], a, b, c) for j in idx if j not in (ia, ib, ic) and pts[j] not in (a, b, c)):
                continue
            tris.append((ia, ib, ic)); idx.pop(i); done = True
            break
        if not done:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


SHAPES = []      # taches posées au sol de la variante en cours (pour fondre leur bord dans l'herbe)


def fan_decal(center, radii, y, mat, seed=0):
    """Tache au sol (étoile) : centre + contour de rayons radii[k] ; tournée vers le haut."""
    n = len(radii)
    SHAPES.append(("fan", center, list(radii)))
    P = [(center[0], y, center[1])]
    for k in range(n):
        a = TAU * k / n
        P.append((center[0] + radii[k] * math.cos(a), y, center[1] + radii[k] * math.sin(a)))
    T = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    T = fix_by_outward(P, T, lambda c: (0, 1, 0))
    return Piece(mat, P, T, ground=True)


def strip_decal(left, right, y, mat):
    SHAPES.append(("strip", list(left), list(right)))
    P, T = [], []
    for l, r in zip(left, right):
        P += [(l[0], y, l[1]), (r[0], y, r[1])]
    for i in range(len(left) - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        T += [(a, b, c), (a, c, d)]
    T = fix_by_outward(P, T, lambda c: (0, 1, 0))
    return Piece(mat, P, T, ground=True)


def grid_surface(nodes, cells, mat, outward=(0, 1, 0), ground=False):
    """nodes : dict (i, j) -> point ; cells : liste de triangles de clés."""
    keys = {}
    P = []
    T = []
    for tri in cells:
        ids = []
        for k in tri:
            if k not in keys:
                keys[k] = len(P); P.append(nodes[k])
            ids.append(keys[k])
        T.append(tuple(ids))
    T = [t for t in T if area2(P, t) > 1e-10]
    T = fix_by_outward(P, T, lambda c: outward)
    return Piece(mat, P, T, ground=ground)


# ================================================================ la soucoupe (repère propre, unités de la grande)
PROF_TOP = [(2.92, 0.30), (2.55, 0.46), (2.10, 0.60), (1.65, 0.71), (1.30, 0.77)]
PROF_BEAD_T = [(2.92, 0.30), (3.005, 0.28), (2.99, 0.225)]
PROF_RIM = [(2.99, 0.225), (3.05, 0.0), (2.99, -0.225)]
PROF_BEAD_B = [(2.99, -0.225), (3.005, -0.28), (2.92, -0.30)]
PROF_BOT = [(2.92, -0.30), (2.55, -0.47), (2.05, -0.60), (1.45, -0.69), (0.85, -0.74), (0.42, -0.77), (0.0, -0.78)]
PROF_DOME = [(1.22, 0.74), (1.25, 0.92), (1.21, 1.13), (1.08, 1.36), (0.86, 1.60), (0.58, 1.83), (0.30, 2.02), (0.10, 2.14), (0.0, 2.17)]
PROF_COLLAR = [(1.385, 0.73), (1.39, 0.80), (1.32, 0.865), (1.24, 0.885)]
PROF_FLOOR = [(1.30, 0.77), (0.0, 0.77)]
HULL_R = 3.05
TIP_Y = 2.17


def prof_y(profile, r):
    """y du profil au rayon r (profil à r décroissant)."""
    p = sorted(profile)
    if r <= p[0][0]: return p[0][1]
    for (r0, y0), (r1, y1) in zip(p, p[1:]):
        if r <= r1:
            return lerp(y0, y1, (r - r0) / (r1 - r0))
    return p[-1][1]


def y_top(r):
    if r <= 1.30: return 0.77
    if r <= 2.92: return prof_y(PROF_TOP, r)
    return 0.30


def y_bot(r):
    return prof_y(PROF_BOT, min(r, 2.92))


def y_dome(r):
    return prof_y(PROF_DOME[1:], r) if r < 1.25 else 0.74


def uv_planar(x, z):
    return (0.5 + x / (2 * RT), 0.5 + z / (2 * RT))


def sector_arcs(a0, a1, nsec):
    """Découpe l'arc [a0, a1] aux limites de secteurs ; renvoie (j, b0, b1, s0, s1)."""
    w = TAU / nsec
    out = []
    j = math.floor(a0 / w + 1e-9)
    while j * w < a1 - 1e-9:
        b0, b1 = max(a0, j * w), min(a1, (j + 1) * w)
        if b1 - b0 > 1e-6:
            out.append((j, b0, b1, (b0 - j * w) / w, (b1 - j * w) / w))
        j += 1
    return out


def saucer(tiles, segsec=4, dome="full", part=None, hatch=False, nseg_dome=8):
    """Pièces de la soucoupe dans son repère (unités de la grande soucoupe, équateur à y = 0, axe Y).
    tiles : 'A' (hublot intact) ou 'B' (hublot brisé) par secteur. dome : 'full' | 'broken' | 'stub' | 'none'.
    part : None (entière) ou ('A' | 'B', dP, dM) : moitié côté +Z (A) ou -Z (B), coupe le long de X déchiquetée
    (dP(r), dM(r) : décalage en Z du bord de coupe côté +X et côté -X au rayon r)."""
    nsec = len(tiles)
    seg_full = nsec * segsec
    out = []

    def arcs(profile):
        if part is None:
            return 0.0, TAU, seg_full
        side, dP, dM = part
        A0, A1 = [], []
        for r, y in profile:
            if r < 1e-9:
                A0.append(0.0); A1.append(math.pi); continue
            ap = math.asin(max(-0.6, min(0.6, dP(r) / r)))
            am = math.asin(max(-0.6, min(0.6, dM(r) / r)))
            if side == "A":
                A0.append(ap); A1.append(math.pi - am)
            else:
                A0.append(math.pi - am); A1.append(TAU + ap)
        return A0, A1, seg_full // 2

    top_uv = lambda i, f, r, y, th: uv_planar(r * math.cos(th), r * math.sin(th))
    a0, a1, sg = arcs(PROF_TOP)
    out.append(revolve(PROF_TOP, "top", sg, a0, a1, top_uv))
    for prof, ins in ((PROF_BEAD_T, (2.93, 0.255)), (PROF_BEAD_B, (2.93, -0.255))):
        a0, a1, sg = arcs(prof)
        out.append(revolve(prof, "cuivre", sg, a0, a1, None, ins))
    # bande des hublots : un secteur par hublot (même image pour chaque secteur)
    if part is None:
        ra0, ra1 = 0.0, TAU
    else:
        A0, A1, _ = arcs([(3.0, 0.0)])
        ra0, ra1 = A0[0], A1[0]
    tv = [0.0, 0.5, 1.0]
    for j, b0, b1, s0, s1 in sector_arcs(ra0, ra1, nsec):
        sg = max(1, round(segsec * (s1 - s0)))
        mat = "rim" + tiles[j % nsec]
        out.append(revolve(PROF_RIM, mat, sg, b0, b1, lambda i, f, r, y, th, s0=s0, s1=s1: (lerp(s0, s1, f), tv[i])))
    # dessous
    prof_bot = PROF_BOT if not hatch else [p for p in PROF_BOT if p[0] > 0.70] + [(0.69, prof_y(PROF_BOT, 0.69))]
    a0, a1, sg = arcs(prof_bot)
    out.append(revolve(prof_bot, "bot", sg, a0, a1, top_uv))
    if hatch:
        yb = prof_y(PROF_BOT, 0.69)
        well = [(0.69, yb), (0.69, -0.12)]
        out.append(revolve(well, "lueur", 16, 0.0, TAU, None, (2.0, -0.2)))        # paroi du puits éclairée (vers l'intérieur)
        ceil_ = [(0.69, -0.12), (0.0, -0.12)]
        out.append(revolve(ceil_, "lueur", 16, 0.0, TAU, None, (0.3, 1.0)))         # plafond lumineux (vers le bas)
    # collier de cuivre au pied du dôme
    if dome != "none":
        a0, a1, sg = arcs(PROF_COLLAR)
        out.append(revolve(PROF_COLLAR, "cuivre", max(8, sg * 4 // 5), a0, a1, None, (1.30, 0.78)))
    # dôme
    dprof = PROF_DOME
    nd = len(dprof)
    tvals = [1.0 - i / (nd - 1) for i in range(nd)]          # t = 1 au pied, 0 à la pointe
    if dome == "full":
        out.append(revolve(dprof, "dome", nseg_dome * 4, 0.0, TAU, lambda i, f, r, y, th: (f, tvals[i]), (0.0, 1.0)))
    elif dome in ("broken", "stub"):
        out += broken_dome(part[0] if part else "A", dome, nseg_dome * 4)
    if dome == "full":
        out += tip_parts()
    if part is not None:
        side, dP, dM = part
        a0, a1, sg = arcs(PROF_FLOOR)
        out.append(revolve(PROF_FLOOR, "top", sg, a0, a1, top_uv, (0.5, 0.5)))
        out.append(cut_face(side, dP, dM))
    return out


def tip_parts(center=(0.0, 0.0, 0.0), M=I3):
    """Pointe du dôme : bague de cuivre, cristal vert, halo de cuivre horizontal tenu par trois tiges
    (comme le halo debout devant la bouche du pistolet « Goutte »)."""
    def P(p): return add(center, apply(M, p))
    out = [cylinder(P((0, 2.06, 0)), P((0, 2.24, 0)), 0.13, "cuivre", n=10)]
    out.append(bipyramid(P((0, 2.18, 0)), P((0, 2.40, 0)), P((0, 2.74, 0)), 0.125, "lueur", n=6))
    out.append(torus(P((0, 2.36, 0)), 0.42, 0.032, "cuivre", nmaj=20, nmin=4, M=M))
    for k in range(3):
        a = TAU * k / 3 + 0.5
        p0 = P((0.11 * math.cos(a), 2.20, 0.11 * math.sin(a)))
        p1 = P((0.40 * math.cos(a), 2.355, 0.40 * math.sin(a)))
        out.append(tube([p0, p1], 0.018, "cuivre", n=4))
    return out


def broken_dome(side, mode, nseg):
    """Dôme fendu (moitié A : coque de verre cassée en dents de scie) ou chicot (moitié B)."""
    dprof = PROF_DOME[:-1]
    nd = len(dprof)
    nrm = prof_normals(dprof, (0.0, 1.0))
    tvals = [1.0 - i / (len(PROF_DOME) - 1) for i in range(nd)]
    ks = range(0, nseg // 2) if side == "A" else range(nseg // 2, nseg)
    P, N, UV, T = [], [], [], []
    for k in ks:
        if mode == "broken":
            h = 1 + int(4.2 * rnd(k, 31)) + (1 if 3 < k < 12 else 0)
        else:
            h = int(2.6 * rnd(k, 37))
        h = min(h, nd - 1)
        for j in range(h):
            base = len(P)
            for kk, jj in ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)):
                th = TAU * kk / nseg
                r, y = dprof[jj]
                nr, ny = nrm[jj]
                c, s = math.cos(th), math.sin(th)
                top_jag = 0.0
                if jj == j + 1 and jj == h:          # bord cassé : un peu de zigzag
                    top_jag = 0.09 * (rnd(kk * 3 + jj, 41) - 0.5)
                    r2, y2 = dprof[jj - 1]
                    r, y = lerp(r, r2, 0.25 + top_jag), lerp(y, y2, 0.25 + top_jag)
                P.append((r * c, y, r * s)); N.append((nr * c, ny, nr * s))
                UV.append((kk / nseg, tvals[jj]))
            T += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    if not P:
        return []
    T = fix_by_normals(P, T, N)
    return [Piece("dome", P, T, UV, N, two=True)]


def cut_outline(dP, dM):
    """Contour de la coupe (x, y, z) : moitié +X puis moitié -X, en tournant."""
    def plus(prof):
        return [(math.sqrt(max(0.0, r * r - dP(r) ** 2)), y, dP(r)) if r > 1e-9 else (0.0, y, 0.0) for r, y in prof]

    def minus(prof):
        return [(-math.sqrt(max(0.0, r * r - dM(r) ** 2)), y, dM(r)) if r > 1e-9 else (0.0, y, 0.0) for r, y in prof]
    seq = [(0.0, 0.77)] + [(1.30, 0.77)] + PROF_TOP[::-1][1:] + PROF_BEAD_T[1:] + PROF_RIM[1:] + PROF_BEAD_B[1:] + PROF_BOT[1:]
    # seq : du centre du plancher, vers +X par le dessus, puis retour par le dessous jusqu'au centre (0, -0.78)
    p = plus(seq)
    back = seq[1:-1][::-1]                  # du dessous près du centre vers le bord, puis le dessus vers le centre
    m = minus(back)
    return p + m


def cut_face(side, dP, dM):
    pts = cut_outline(dP, dM)
    tris = ear_clip([(p[0], p[1]) for p in pts])
    UV = [(0.5 + p[0] / 6.2, (0.82 - p[1]) / 1.64) for p in pts]
    out_dir = (0.0, 0.0, -1.0) if side == "A" else (0.0, 0.0, 1.0)
    T = fix_by_outward(pts, tris, lambda c: out_dir)
    return Piece("int", pts, T, UV)


def jag(seed, amp=0.20):
    """Décalage de la coupe : dents de scie selon le rayon, constant sur la bande des hublots (r > 2.88)."""
    def f(r):
        rr = min(r, 2.88)
        return amp * (math.sin(rr * 5.3 + seed) * 0.75 + math.sin(rr * 12.7 + seed * 2.1) * 0.25) * smooth(0.0, 0.6, r)
    return f


def finish_saucer(pieces, s=1.0, ky=1.0):
    for p in pieces:
        p.scale(s, s * ky, s)
    return pieces


# ================================================================ assemblage
def lowest(pieces):
    return min(p[1] for pc in pieces for p in pc.P)


def clip_piece(pc, ymin=0.0):
    """Coupe les triangles sous y = ymin (normales et uv interpolés)."""
    P, N, UV = pc.P, pc.N, pc.UV
    nP, nN, nUV, nT = [], [], [], []
    for tri in pc.T:
        ys = [P[i][1] for i in tri]
        if min(ys) >= ymin:
            base = len(nP)
            for i in tri:
                nP.append(P[i]); nN.append(N[i]); nUV.append(UV[i] if UV else None)
            nT.append((base, base + 1, base + 2))
            continue
        if max(ys) <= ymin:
            continue
        poly = []
        for k in range(3):
            i, j = tri[k], tri[(k + 1) % 3]
            yi, yj = P[i][1], P[j][1]
            if yi >= ymin:
                poly.append((P[i], N[i], UV[i] if UV else None))
            if (yi >= ymin) != (yj >= ymin):
                t = (ymin - yi) / (yj - yi)
                pp = lerpv(P[i], P[j], t)
                pp = (pp[0], ymin, pp[2])
                nn = unit(lerpv(N[i], N[j], t))
                uu = lerpv(UV[i], UV[j], t) if UV else None
                poly.append((pp, nn, uu))
        base = len(nP)
        for q in poly:
            nP.append(q[0]); nN.append(q[1]); nUV.append(q[2])
        for k in range(1, len(poly) - 1):
            t = (base, base + k, base + k + 1)
            if area2(nP, t) > 1e-12:
                nT.append(t)
    pc.P, pc.N, pc.UV, pc.T = nP, nN, (nUV if UV else None), nT


def vertex_normals(P, T):
    acc = [[0.0, 0.0, 0.0] for _ in P]
    for a, b, c in T:
        n = cross(sub(P[b], P[a]), sub(P[c], P[a]))
        for i in (a, b, c):
            for k in range(3):
                acc[i][k] += n[k]
    return [unit(tuple(n)) for n in acc]


def finalize(pieces):
    """Normales, coupe au sol, faces doubles, uv finales -> (V, N, UV, F)."""
    V, NN, UVo, F = [], [], [], []
    for pc in pieces:
        if not pc.T:
            continue
        if pc.flat:          # facettes : sommets séparés par triangle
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
            # chaque sommet n'appartient qu'à un triangle : on garde n
        elif pc.N is None:
            pc.N = vertex_normals(pc.P, pc.T)
        clip_piece(pc, 0.0)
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
    s, t = st
    return ((x0 + 0.5 + clamp01(s) * (w - 1)) / TEX, (y0 + 0.5 + clamp01(t) * (h - 1)) / TEX)


# ================================================================ variantes
def place(pieces, M, lift_to):
    """Tourne puis lève (ou enfonce) pour que le point le plus bas soit à y = lift_to."""
    xf_all(pieces, M)
    dy = lift_to - lowest(pieces)
    xf_all(pieces, I3, (0.0, dy, 0.0))
    return dy


def build_v1():
    """La Plantée : entière, penchée de 20 degrés, le bord avant (+X) enfoncé de 0,55 m dans un talus de terre ;
    traînée brûlée derrière (-X) ; quelques éclats de coque."""
    tiles = list("AABAAAAAAB")
    sc = finish_saucer(saucer(tiles))
    M = rot_z(-20.0)
    dy = place(sc, M, -0.55)
    out = list(sc)
    ground = []
    # où la coque coupe le sol : on suit le dessus de la coque de l'intérieur vers le bord, dans chaque direction
    seq = [(r, y) for r, y in PROF_TOP[::-1]] + PROF_BEAD_T[1:] + PROF_RIM[1:] + PROF_BEAD_B[1:] + PROF_BOT[1:4]
    crest = []
    for k in range(15):
        th = math.radians(-78 + 156 * k / 14)
        pts = []
        for r, y in seq:
            p = apply(M, (r * math.cos(th), y, r * math.sin(th)))
            pts.append((p[0], p[1] + dy, p[2]))
        hit = None
        for a, b in zip(pts, pts[1:]):
            if a[1] > 0 >= b[1]:
                t = a[1] / (a[1] - b[1]); hit = lerpv(a, b, t); break
        if hit is None:
            lo = min(pts, key=lambda q: q[1])
            hit = (lo[0], 0.0, lo[2])
        crest.append((th, hit))
    nodes, cells = {}, []
    prof = [(-0.45, 0.02), (0.05, 1.0), (0.45, 0.55), (0.95, 0.12), (1.35, 0.02)]
    for i, (th, hit) in enumerate(crest):
        d = (math.cos(th), 0.0, math.sin(th))
        w = math.cos(th * 90 / 80) ** 0.8 if abs(th) < math.radians(80) else 0.0
        hc = 0.52 * w * (0.85 + 0.3 * rnd(i, 3))
        for j, (o, hy) in enumerate(prof):
            oo = o * (0.8 + 0.4 * w)
            p = (hit[0] + d[0] * oo, max(0.015, hy * hc if 0 < j < 4 else 0.015), hit[2] + d[2] * oo)
            nodes[(i, j)] = p
    for i in range(len(crest) - 1):
        for j in range(len(prof) - 1):
            cells += [((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))]
    ground.append(grid_surface(nodes, cells, "ground"))
    for k in range(7):                      # mottes de terre sur le talus
        th, hit = crest[2 + k * 10 // 6 if k < 6 else 7]
        d = (math.cos(th), 0.0, math.sin(th))
        o = 0.55 + 0.5 * rnd(k, 5)
        sz = 0.10 + 0.08 * rnd(k, 6)
        c = (hit[0] + d[0] * o + 0.3 * (rnd(k, 7) - 0.5), 0.0, hit[2] + d[2] * o + 0.3 * (rnd(k, 8) - 0.5))
        ground.append(box((c[0], sz * 0.5 + 0.12 * (1 - abs(th)), c[2]), (sz, sz * 0.7, sz * 0.8), "ground", rot_y(70 * k)))
    # cratère et traînée brûlée
    cx = 0.4
    radii = [3.55 + 0.55 * fbm(math.cos(TAU * k / 28) * 1.5 + 3, math.sin(TAU * k / 28) * 1.5, 5) - 0.25
             + 0.6 * max(0.0, math.cos(TAU * k / 28)) for k in range(28)]
    ground.append(fan_decal((cx, 0.0), radii, 0.018, "ground"))
    left, right = [], []
    for i in range(9):
        x = -1.0 - 7.2 * i / 8
        w = lerp(2.75, 0.55, (i / 8) ** 0.9) * (0.9 + 0.25 * rnd(i, 9))
        jz = 0.25 * (rnd(i, 13) - 0.5)
        left.append((x, -w + jz)); right.append((x, w + jz * 0.6))
    ground.append(strip_decal(left, right, 0.012, "ground"))
    # éclats de coque le long de la traînée
    for k, (x, z, sz) in enumerate([(-4.2, 0.9, 0.30), (-5.6, -0.6, 0.22), (-3.3, -1.5, 0.26), (-6.9, 0.3, 0.18), (-2.6, 1.9, 0.20)]):
        ground.append(shard((x, 0.02, z), sz, "nacre", 50 + k))
    ground.append(tube([(-4.9, 0.05, 1.6), (-4.6, 0.08, 1.9), (-4.15, 0.05, 2.0)], 0.03, "cuivre", n=4))
    for pc in ground[-6:]:
        pc.ground = True                    # les éclats vont avec la traînée (retirés par --sans-sol)
    return out + ground, dict(yaw=40.0, rdome=M, centre=(0.0, 0.0))


def build_v2():
    """La Brisée : deux moitiés écartées. A : grande moitié avec le dôme fendu, l'anneau intérieur et le socle du
    cristal ; B : l'autre moitié relevée sur sa tranche. Coupes déchiquetées : intérieur sombre, bobines et anneau
    de cuivre, conduit vert lumineux, câbles qui pendent."""
    dP, dM = jag(0.7), jag(2.9)
    tilesA = list("AABAAAAAAB")
    out = []
    halves = {}
    for side in ("A", "B"):
        ps = saucer(tilesA, dome="broken" if side == "A" else "stub", part=(side, dP, dM))
        sgn = -1.0 if side == "A" else 1.0          # sens de la sortie de la coupe (en z)
        # anneau d'entraînement (r = 1.9) : bouts qui sortent de la coupe ; bobines ; câbles
        for xs in (-1.9, 1.9):
            d = dP(abs(xs)) if xs > 0 else dM(abs(xs))
            x = math.copysign(math.sqrt(max(0.0, xs * xs - d * d)), xs)
            ps.append(cylinder((x, 0.0, d - sgn * 0.12), (x, 0.0, d + sgn * 0.20), 0.15, "cuivre", n=8))
        for xs, yc in ((-1.15, -0.22), (1.15, -0.22), (-2.45, -0.12), (2.45, -0.12)):
            d = dP(abs(xs)) if xs > 0 else dM(abs(xs))
            x = math.copysign(math.sqrt(max(0.0, xs * xs - d * d)), xs)
            top = min(y_top(abs(xs)) - 0.08, yc + 0.26); bot = max(y_bot(abs(xs)) + 0.08, yc - 0.26)
            ps += coil((x, bot, d + sgn * 0.04), (x, top, d + sgn * 0.04), 0.16)
        if side == "A":
            ps.append(torus((0.0, 0.83, 0.0), 0.95, 0.055, "cuivre", nmaj=10, nmin=4, a0=0.25, a1=math.pi - 0.25))
            ps.append(cylinder((0.0, 0.77, 0.55), (0.0, 1.12, 0.55), 0.13, "nacre", n=8))
            ps.append(torus((0.0, 1.12, 0.55), 0.13, 0.03, "cuivre", nmaj=8, nmin=4))
            ps.append(bipyramid((0.02, 1.10, 0.55), (0.06, 1.26, 0.58), (0.12, 1.42, 0.62), 0.09, "lueur", n=5))
        halves[side] = finish_saucer(ps)
    # A : la coupe (vers -Z) tournée vers le sud-sud-ouest, bord de coupe un peu relevé
    A = halves["A"]
    RA = mmul(rot_y(195.0), rot_x(9.0))
    place(A, RA, -0.12)
    xf_all(A, I3, (-1.9, 0.0, -0.9))
    B = halves["B"]
    place(B, mmul(rot_y(70.0), rot_x(-24.0)), -0.10)
    xf_all(B, I3, (2.2, 0.0, 0.9))
    out = A + B
    # débris : halo tombé avec son cristal, éclats de verre vert et de nacre, sillon brûlé
    Mh = rot_x(7.0)
    out.append(torus((0.55, 0.05, 1.55), 0.42, 0.032, "cuivre", nmaj=20, nmin=4, M=Mh))
    out.append(bipyramid((0.3, 0.09, 2.15), (0.48, 0.12, 2.0), (0.78, 0.10, 1.80), 0.11, "lueur", n=6))
    for k, (x, z, sz) in enumerate([(0.0, 0.2, 0.22), (0.9, -0.5, 0.18), (-0.4, 2.0, 0.16), (1.4, 2.4, 0.20), (-1.1, 1.2, 0.15), (0.6, 0.6, 0.12)]):
        out.append(shard((x, 0.02, z), sz, "verre", 70 + k, thick=0.02, two=False))
    for k, (x, z, sz) in enumerate([(1.2, -1.6, 0.26), (-0.6, 2.7, 0.22), (2.6, 3.3, 0.18)]):
        out.append(shard((x, 0.02, z), sz, "nacre", 90 + k))
    radii = [3.3 + 1.2 * fbm(math.cos(TAU * k / 28) * 1.6 + 7, math.sin(TAU * k / 28) * 1.6, 11) - 0.6 for k in range(28)]
    rad2 = [r * (1.0 + 0.30 * math.cos(TAU * k / 28 - 0.45) ** 2) for k, r in enumerate(radii)]
    out.append(fan_decal((0.15, 0.1), rad2, 0.015, "ground"))
    return out, dict(yaw=0.0, rdome=RA, centre=(0.15, 0.0))


def coil(p0, p1, r):
    """Bobine de cuivre (cylindre peint de spires) avec un couvercle sombre."""
    T = unit(sub(p1, p0))
    n = 10
    P, UV, Tr = [], [], []
    for e, p in enumerate((p0, p1)):
        ring = frame_ring(p, T, r, n)
        for k in range(n + 1):
            P.append(ring[k % n]); UV.append((k / n, float(e)))
    for k in range(n):
        a, b, c, d = k, k + 1, n + 1 + k + 1, n + 1 + k
        Tr += [(a, b, c), (a, c, d)]
    ctr = centroid([p0, p1])
    N = [unit(sub(sub(q, p0), mulv(T, dot(sub(q, p0), T)))) for q in P]
    Tr = fix_by_normals(P, Tr, N)
    side = Piece("bobine", P, Tr, UV, N)
    ring = frame_ring(add(p1, mulv(T, 0.02)), T, r * 0.9, n)
    c = add(p1, mulv(T, 0.02))
    P2 = [c] + ring
    T2 = fix_by_outward(P2, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], lambda q: T)
    return [side, Piece("cuivre", P2, T2)]


def build_v3():
    """La Bâchée : posée à plat, à moitié sous une bâche kaki déchirée (le dôme passe par la déchirure), deux
    cordes jetées par-dessus et tendues sur des piquets, sacs de sable sur le bord de la bâche."""
    tiles = list("AAAAABAAAA")
    sc = finish_saucer(saucer(tiles))
    L0 = 0.78 - 0.08
    xf_all(sc, I3, (0.0, L0, 0.0))
    out = list(sc)

    def hull_h(x, z):
        r = math.hypot(x, z)
        if r < 1.24:
            return L0 + y_dome(r)
        if r <= 2.92:
            return L0 + y_top(r)
        if r <= 3.02:
            return L0 + 0.30
        return -1.0

    def cloth_h(r, th, i, j):
        k = 1.5
        if r <= 2.95:
            h = L0 + y_top(max(r, 1.30)) + 0.05
        elif r <= 3.07:
            h = L0 + lerp(0.35, 0.31, (r - 2.95) / 0.12)
        else:
            h = max(0.035, L0 + 0.31 - k * (r - 3.07))
        hang = smooth(2.9, 3.2, r) * smooth(0.04, 0.3, h)
        h += hang * 0.075 * math.sin(th * 15.0 + 1.3 * fbm(r, th * 3, 4)) + 0.04 * hang * (fbm(r * 2, th * 6, 8) - 0.5)
        if h < 0.09:
            h = 0.035 + 0.045 * fbm(r * 2.5, th * 8, 9)
        return h
    radii = [1.40, 1.85, 2.30, 2.70, 2.95, 3.07, 3.30, 3.55, 3.80, 4.05, 4.35]
    nth = 16
    th0, th1 = math.radians(-112), math.radians(108)
    nodes = {}
    for j in range(nth + 1):
        th = lerp(th0, th1, j / nth)
        edge_out = 4.15 + 0.35 * fbm(j * 0.7, 2.0, 21)
        for i, r in enumerate(radii):
            rr = r
            if i == 0:
                rr = 1.40 + 0.18 * rnd(j, 23)        # bord déchiré autour du dôme
            if i == len(radii) - 1:
                rr = edge_out
            jt = 0.05 * (rnd(i * 31 + j, 25) - 0.5) if 0 < i < len(radii) - 1 else 0.0
            t2 = th + jt / max(rr, 1.0)
            x, z = rr * math.cos(t2), rr * math.sin(t2)
            nodes[(i, j)] = (x, cloth_h(rr, t2, i, j), z)
    # cellules ; trous (déchirures)
    cells = []
    for j in range(nth):
        for i in range(len(radii) - 1):
            if (i, j) in ((2, 4), (3, 4), (2, 5), (5, 13), (6, 13), (5, 14)):   # déchirures (la coque se voit)
                continue
            if i == len(radii) - 2 and rnd(j, 27) < 0.25:     # bord effiloché
                cells.append(((i, j), (i + 1, j), (i, j + 1)))
                continue
            cells += [((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))]
    tarp = grid_surface(nodes, cells, "cloth")
    tarp.UV = [((p[0] + 1.6) / 6.4, (p[2] + 4.7) / 9.4) for p in tarp.P]
    out.append(tarp)
    # cordes jetées par-dessus (nord-sud), piquets
    def surf(x, z):
        h = hull_h(x, z)
        r = math.hypot(x, z); th = math.atan2(z, x)
        if th0 < th < th1 and 1.45 < r < 4.1:
            h = max(h, cloth_h(r, th, 0, 0))
        return h
    stakes = []
    for xr, nz in ((-1.95, 7), (-0.30, 15)):
        zr = math.sqrt(3.0 ** 2 - xr * xr)
        path = [(xr, 0.12, -4.55), (xr, L0 + 0.37, -zr)]
        for i in range(nz):
            z = lerp(-zr + 0.25, zr - 0.25, i / (nz - 1))
            path.append((xr, surf(xr, z) + 0.035, z))
        path += [(xr, L0 + 0.37, zr), (xr, 0.12, 4.55)]
        out.append(tube(path, 0.03, "corde", n=4))
        stakes += [(xr, -4.62), (xr, 4.62)]
    for k, thd in enumerate((-95, -40, 25, 80)):
        th = math.radians(thd)
        r0 = 4.05
        p0 = (r0 * math.cos(th), 0.06, r0 * math.sin(th))
        p1 = ((r0 + 0.75) * math.cos(th), 0.14, (r0 + 0.75) * math.sin(th))
        out.append(tube([p0, p1], 0.025, "corde", n=4))
        stakes.append((p1[0] * 1.02, p1[2] * 1.02))
    for k, (x, z) in enumerate(stakes):
        lean = rot_y(math.degrees(math.atan2(z, x)))
        M = mmul(axis_rot((-z, 0, x), 14.0), rot_y(25 * k))
        out.append(box((x, 0.16, z), (0.035, 0.20, 0.035), "bois", M))
    for k, thd in enumerate((-62, 50)):
        th = math.radians(thd)
        c = (4.05 * math.cos(th), 0.10, 4.05 * math.sin(th))
        out.append(ellipsoid(c, (0.34, 0.13, 0.21), "corde", n=8, rings=4, M=rot_y(thd + 90), flat_bottom=-0.55))
    radii_d = [4.7 + 0.5 * fbm(math.cos(TAU * k / 24) * 1.4 + 2, math.sin(TAU * k / 24) * 1.4, 15) - 0.25 for k in range(24)]
    out.append(fan_decal((0.0, 0.0), radii_d, 0.012, "ground"))
    return out, dict(yaw=60.0, rdome=I3, centre=(0.0, 0.0))


def build_v4():
    """L'Éclaireuse : petite soucoupe (4,4 m) sur la tranche, calée sur deux de ses trois pieds télescopiques,
    trappe du dessous ouverte (porte pendante, puits éclairé en vert)."""
    s, ky = 0.72, 1.15
    tiles = list("AAAABAAA")
    ps = saucer(tiles, segsec=4, hatch=True, nseg_dome=6)
    # porte de la trappe (dans le repère non mis à l'échelle), charnière côté -X, ouverte de 105 degrés
    yb = prof_y(PROF_BOT, 0.69)
    hinge = (-0.69, yb, 0.0)
    door_pts = []
    Md = axis_rot((0, 0, 1), -105.0)      # autour de l'axe de la charnière (tangent, selon Z)
    def door_p(p):
        return add(hinge, apply(Md, sub(p, hinge)))
    n = 12
    ring_o = [door_p((0.67 * math.cos(TAU * k / n), yb - 0.01, 0.67 * math.sin(TAU * k / n))) for k in range(n)]
    ring_i = [door_p((0.67 * math.cos(TAU * k / n), yb + 0.07, 0.67 * math.sin(TAU * k / n))) for k in range(n)]
    ps.append(loft([ring_o, ring_i], "nacre"))
    ps.append(torus(door_p((0.0, yb + 0.03, 0.0)), 0.67, 0.05, "cuivre", nmaj=12, nmin=4, M=Md))
    ps = finish_saucer(ps, s, ky)
    # pieds : trois, à 120 degrés ; deux touchent le sol
    alpha = 64.0
    M = rot_z(alpha)
    dy = -0.10 - min(apply(M, p)[1] for pc in ps for p in pc.P)
    xf_all(ps, M, (0.0, dy, 0.0))
    out = list(ps)
    rl = 1.55
    for k, psi in enumerate((120.0, 240.0, 0.0)):
        a = math.radians(psi)
        A_loc = (rl * math.cos(a) * s, prof_y(PROF_BOT, rl) * s * ky + 0.02, rl * math.sin(a) * s)
        d_loc = unit((0.38 * math.cos(a), -1.0, 0.38 * math.sin(a)))
        A = add(apply(M, A_loc), (0.0, dy, 0.0))
        d = apply(M, d_loc)
        if k < 2:
            L = (0.07 - A[1]) / d[1]
        else:
            L = 0.95
        K = add(A, mulv(d, 0.55))
        Fp = add(A, mulv(d, L))
        out.append(cylinder(A, K, 0.075, "cuivre", n=6))
        out.append(cylinder(K, Fp, 0.05, "nacre", n=6))
        out.append(cylinder(sub(K, mulv(d, 0.06)), add(K, mulv(d, 0.06)), 0.095, "cuivre", n=6))
        # patin : disque à plat sur le sol (ou perpendiculaire au pied pour celui en l'air)
        if k < 2:
            out.append(cylinder((Fp[0], 0.0, Fp[2]), (Fp[0], 0.07, Fp[2]), 0.22, "nacre", n=8))
        else:
            out.append(cylinder(Fp, add(Fp, mulv(d, 0.07)), 0.22, "nacre", n=8))
    # sillon où le bord a raclé, mottes de terre
    lo = min((p for pc in ps for p in pc.P), key=lambda q: q[1])
    radii = [1.0 + 0.25 * fbm(math.cos(TAU * k / 20) * 1.3, math.sin(TAU * k / 20) * 1.3, 61) for k in range(20)]
    rad2 = [r * (1.0 + 1.6 * abs(math.sin(TAU * k / 20)) ** 1.5) for k, r in enumerate(radii)]
    out.append(fan_decal((lo[0] - 0.1, lo[2]), rad2, 0.014, "ground"))
    left, right = [], []
    for i in range(6):
        x = lo[0] - 0.6 - 4.5 * i / 5
        w = lerp(0.9, 0.25, i / 5) * (0.85 + 0.3 * rnd(i, 63))
        left.append((x, lo[2] - w)); right.append((x, lo[2] + w))
    out.append(strip_decal(left, right, 0.011, "ground"))
    for k in range(7):
        a = TAU * rnd(k, 65)
        rr = 1.0 + 1.2 * rnd(k, 66)
        c = (lo[0] + rr * math.cos(a) * 0.7, 0.0, lo[2] + rr * math.sin(a) * 1.4)
        sz = 0.08 + 0.10 * rnd(k, 67)
        out.append(box((c[0], sz * 0.6, c[2]), (sz, sz * 0.7, sz * 0.8), "ground", rot_y(80 * k)))
    return out, dict(yaw=90.0, rdome=M, centre=(0.0, 0.0))


VARIANTS = {
    "1": ("La Plantee", build_v1),
    "2": ("La Brisee", build_v2),
    "3": ("La Bachee", build_v3),
    "4": ("L'Eclaireuse", build_v4),
}


# ================================================================ texture
PEARL = (224, 217, 214)
TINTS = [(16, -6, 2), (2, -2, 14), (-10, 10, 4), (8, 6, -10)]
COPPER = [(0, (236, 172, 124)), (0.38, (198, 116, 70)), (0.62, (150, 80, 48)), (1, (84, 44, 30))]
GLASS, GLASS_EDGE, COIL, COIL_CORE, BETWEEN, HI = (36, 92, 62), (14, 40, 28), (130, 236, 120), (214, 255, 196), (22, 60, 40), (214, 236, 220)
SOOT, DIRT = (44, 40, 38), (104, 82, 58)


def grad(stops, t):
    t = clamp01(t)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0) if t1 > t0 else 0
            return mixc(c0, c1, k)
    return stops[-1][1]


def irid(x, y, amp=1.0, seed=0):
    t = ((0.42 * x + 0.30 * y + 1.4 * fbm(x * 0.55, y * 0.55, seed)) % 1.0) * 4
    k = int(t); w = t - k
    w = w * w * (3 - 2 * w)
    d = mixc(TINTS[k % 4], TINTS[(k + 1) % 4], w)
    return mulv(d, amp)


def pearl_at(x, y, base=PEARL, amp=1.2, seed=0):
    c = add(base, irid(x, y, amp, seed))
    g = 0.97 + 0.06 * (fbm(x * 2.2, y * 2.2, seed + 3) - 0.5)
    return mulv(c, g)


def line_k(d, w):
    """Couverture d'un trait de demi-largeur w à la distance d (bord adouci d'un demi-pixel)."""
    return clamp01(w + 0.5 - abs(d)) if w > 0 else 0.0


def paint_top(var, s, t, px_m):
    x, z = (s - 0.5) * 2 * RT, (t - 0.5) * 2 * RT
    r = math.hypot(x, z)
    a = math.atan2(z, x)
    if r < 1.32:            # plancher de la cabine (visible seulement par le dôme cassé)
        c = (58, 60, 70)
        c = mulv(c, 0.9 + 0.2 * fbm(x * 3, z * 3, 77))
        if abs(r - 0.95) < 0.05: c = (190, 112, 68)
        for k in range(3):
            aa = TAU * k / 3 + 0.5
            if math.hypot(x - 0.6 * math.cos(aa), z - 0.6 * math.sin(aa)) < 0.07: c = (150, 255, 120)
        if abs((a * 6 / TAU) % 1.0 - 0.5) > 0.47 and r > 0.3: c = mulv(c, 0.7)
        return c
    c = pearl_at(x, z)
    c = mulv(c, 0.88 + 0.12 * smooth(1.30, 1.75, r))                      # ombre au pied du dôme
    # coutures : deux cercles et douze rayons
    k = 0.0
    for rc in (1.80, 2.32):
        k = max(k, line_k((r - rc) * px_m, 0.45))
    if 1.45 < r < 2.88:
        ang = ((a / TAU * 12) % 1.0)
        dd = min(ang, 1 - ang) * TAU / 12 * r
        k = max(k, line_k(dd * px_m, 0.4))
    c = mixc(c, mulv(c, 0.80), k)
    # filet de cuivre près du bord
    kc = line_k((r - 2.74) * px_m, 0.9)
    c = mixc(c, (204, 124, 76), kc)
    # trois points (la marque des fabricants, comme sur la crosse du pistolet)
    for i in range(3):
        rr = 2.06 + 0.17 * (i - 1)
        cx, cz = rr * math.cos(math.radians(-128)), rr * math.sin(math.radians(-128))
        dd = math.hypot(x - cx, z - cz)
        if dd < 0.065:
            c = mixc(c, (138, 128, 138), clamp01((0.065 - dd) * px_m + 0.5))
    c = add_wear(var, "top", x, z, c)
    return c


def add_wear(var, zone, x, z, c):
    if var == "1":
        if zone == "top":
            k = smooth(0.0, 2.9, x) * 0.75 * (0.55 + 0.45 * fbm(x * 0.8, z * 4.0, 101))
            streak = 0.5 + 0.5 * math.sin(z * 9.0 + 2.0 * fbm(x, z, 102))
            k *= 0.7 + 0.3 * streak
            c = mixc(c, SOOT, clamp01(k))
            dd = math.hypot(x - 2.3, z + 0.7)
            c = mixc(c, (36, 30, 28), 0.55 * smooth(0.45, 0.15, dd - 0.15 * fbm(x * 3, z * 3, 103)))
        else:
            k = 0.35 + 0.45 * smooth(-1.0, 2.8, x)
            c = mixc(c, SOOT, clamp01(k * (0.6 + 0.4 * fbm(x * 2, z * 2, 104))))
    elif var == "2":
        k = math.exp(-abs(z) / 0.55) * 0.75 * (0.5 + 0.5 * fbm(x * 2, z * 2, 111))
        c = mixc(c, SOOT, clamp01(k))
        # fissures qui partent de la coupe
        for i in range(5):
            x0 = -2.4 + 1.2 * i + 0.3 * rnd(i, 112)
            dx = x - (x0 + 0.25 * math.sin(z * 3 + i))
            if abs(dx) < 0.025 and abs(z) < 0.5 + 0.7 * rnd(i, 113):
                c = mixc(c, (40, 36, 36), 0.8)
    elif var == "3":
        c = mixc(c, (150, 140, 120), 0.18 * fbm(x * 1.5, z * 1.5, 121))
    elif var == "4":
        if zone == "top":
            k = smooth(-1.4, -2.9, x) * 0.7 * fbm(x * 3, z * 3, 131)
            c = mixc(c, DIRT, clamp01(k))
            c = mixc(c, SOOT, 0.25 * smooth(0.5, 2.9, x) * fbm(x * 2, z * 5, 132))
        else:
            k = smooth(-1.6, -3.0, x) * 0.8 * fbm(x * 3, z * 3, 133)
            c = mixc(c, DIRT, clamp01(k))
    return c


def paint_bot(var, s, t, px_m):
    x, z = (s - 0.5) * 2 * RT, (t - 0.5) * 2 * RT
    r = math.hypot(x, z)
    a = math.atan2(z, x)
    c = pearl_at(x, z, (200, 192, 196), 0.9, 5)
    k = 0.0
    for rc in (1.15, 2.05, 2.62):
        k = max(k, line_k((r - rc) * px_m, 0.45))
    c = mixc(c, mulv(c, 0.78), k)
    if var != "4":
        # patins de train rentrés
        for i in range(3):
            aa = math.radians(90 + 120 * i)
            dd = math.hypot(x - 1.75 * math.cos(aa), z - 1.75 * math.sin(aa))
            if dd < 0.22:
                c = mixc(c, mulv(c, 0.82), 1.0)
            c = mixc(c, (196, 118, 72), line_k((dd - 0.22) * px_m, 0.7))
        # propulseur : verre vert sombre, spirale de bobine lumineuse, bague de cuivre
        if r < 0.40:
            g = mixc(GLASS, GLASS_EDGE, (r / 0.40) ** 1.5)
            ph = (r / 0.085 + a / TAU) % 1.0
            d = abs(ph - 0.5) * 2
            if d < 0.42:
                g = mixc(g, COIL, 0.9 * (1 - d / 0.42))
                if d < 0.14: g = mixc(g, COIL_CORE, 0.6)
            c = g
        c = mixc(c, (204, 124, 76), line_k((r - 0.42) * px_m, 1.1))
    else:
        # trappe (bord de cuivre) et trois petits propulseurs entre les pieds
        c = mixc(c, (204, 124, 76), line_k((r - 0.74) * px_m, 1.3))
        for i in range(3):
            aa = math.radians(60 + 120 * i)
            dd = math.hypot(x - 1.55 * math.cos(aa), z - 1.55 * math.sin(aa))
            if dd < 0.26:
                g = mixc(GLASS, GLASS_EDGE, (dd / 0.26) ** 1.5)
                ph = (dd / 0.07) % 1.0
                if abs(ph - 0.5) < 0.22: g = mixc(g, COIL, 0.85)
                c = g
            c = mixc(c, (204, 124, 76), line_k((dd - 0.27) * px_m, 0.9))
        for i in range(3):
            aa = math.radians(120 * i)
            dd = math.hypot(x - 1.55 * math.cos(aa), z - 1.55 * math.sin(aa))
            c = mixc(c, mulv(c, 0.7), line_k((dd - 0.16) * px_m, 0.8))
    c = add_wear(var, "bot", x, z, c)
    return c


def window_px(u, v, turns=5):
    """Vitre d'un hublot (repris du pistolet) : u = travers (0 = haut), v = le long (0 = gauche)."""
    e = min(1.0, abs(u - 0.5) * 2)
    base = mixc(GLASS, GLASS_EDGE, e ** 1.6)
    ph = (v * turns) % 1.0
    d = abs(ph - 0.5) * 2
    inner = 1 - e ** 2
    if 0.10 < v < 0.90 and d < 0.55:
        k = (1 - d / 0.55) * inner
        c = mixc(BETWEEN, COIL, min(1, k * 1.5))
        if d < 0.18 and inner > 0.5:
            c = mixc(c, COIL_CORE, 0.6)
        base = mixc(base, c, min(1.0, 0.25 + inner))
    elif 0.10 < v < 0.90:
        base = mixc(base, BETWEEN, inner * 0.7)
    if 0.12 < u < 0.30 and 0.16 < v < 0.62:
        base = mixc(base, HI, 0.40)
    return base


def paint_rim(broken, s, t, W, H):
    c = pearl_at(s * 1.9, t * 0.45 + 3.0, (214, 206, 206), 1.1, 9)
    c = mulv(c, 0.86 + 0.14 * math.sin(math.pi * t))
    ex, ey = 0.165, 0.36
    dx, dy = (s - 0.5) / ex, (t - 0.5) / ey
    e = math.hypot(dx, dy)
    fw = 5.0 / (ex * W)                     # épaisseur du cadre (en unités de e)
    for sx in (0.5 - 0.30, 0.5 + 0.30):     # deux rivets de cuivre
        dd = math.hypot((s - sx) * W, (t - 0.5) * H)
        if dd < 2.8:
            c = mixc(c, grad(COPPER, 0.2 + 0.25 * (t - 0.5) * 4), clamp01(2.8 - dd))
    if e < 1.0:
        if e > 1.0 - fw:
            c = grad(COPPER, 0.15 + 0.6 * clamp01(dy * 0.5 + 0.5))
        else:
            ei = e / (1.0 - fw)
            u = clamp01(dy * 0.5 * ei / max(e, 1e-6) + 0.5) if e > 0 else 0.5
            u = 0.5 + dy * 0.5 / (1.0 - fw)
            v = 0.5 + dx * 0.5 / (1.0 - fw)
            if not broken:
                c = window_px(clamp01(u), clamp01(v))
            else:
                ang = math.atan2(dy, dx)
                edge = 0.62 + 0.22 * math.sin(ang * 7.0 + 1.3) * math.sin(ang * 3.0)
                if ei > edge:
                    c = mixc(window_px(clamp01(u), clamp01(v)), (10, 26, 18), 0.35)
                else:
                    c = mixc((12, 11, 12), (40, 22, 16), 0.3 * (1 - ei))
    if broken:
        # suie qui monte du hublot cassé
        if t < 0.5 and e >= 0.98:
            k = math.exp(-((s - 0.5 - (0.5 - t) * 0.10) / (0.10 + (0.5 - t) * 0.15)) ** 2) * (0.35 + t)
            c = mixc(c, SOOT, clamp01(k * 1.3 * (0.6 + 0.4 * fbm(s * 20, t * 8, 141))))
    return c


DOME_HI = [0.0]       # angle (en tours) du reflet peint sur le dôme, tourné vers le soleil et la caméra du jeu


DOME_CAM = [0.0]      # angle (en tours) du côté du dôme tourné vers la caméra du jeu


def dome_rt(t):
    """Rayon et hauteur du profil du dôme pour la ligne t de la zone peinte (t = 0 pointe, 1 pied)."""
    nd = len(PROF_DOME)
    f = (1.0 - t) * (nd - 1)
    i = min(nd - 2, int(f)); w = f - i
    return lerp(PROF_DOME[i][0], PROF_DOME[i + 1][0], w), lerp(PROF_DOME[i][1], PROF_DOME[i + 1][1], w)


def paint_dome(var, s, t):
    """Verre du dôme (u = tour complet, t = 0 à la pointe, 1 au pied). Verre vert sombre ; à l'intérieur, une
    colonne de bobine (rayon 0,5 m) dont les spires vertes brillent à travers le verre, du côté de la caméra du
    jeu (comme la bobine vue par la vitre du pistolet) ; bords plus clairs (reflet du ciel), reflet peint."""
    R, y = dome_rt(t)
    phi = (s - DOME_CAM[0]) * TAU
    cphi, sphi = math.cos(phi), math.sin(phi)
    c = mixc((30, 82, 58), (12, 40, 28), smooth(0.2, 1.0, t) * 0.6)
    fres = (1.0 - abs(cphi)) ** 2.5
    c = mixc(c, (96, 146, 118), 0.45 * fres * smooth(0.95, 0.6, t))
    rc = 0.50
    lat = abs(R * sphi)
    if var != "2" and cphi > 0 and 0.80 < y < 1.80:
        vis = smooth(rc, rc - 0.10, lat) * smooth(0.80, 0.90, y) * smooth(1.80, 1.66, y) * smooth(0.0, 0.35, cphi)
        if vis > 0:
            bend = 0.10 * (lat / rc) ** 2                 # les spires vues de biais s'arrondissent
            ph = ((y - 0.80 - bend) / 0.105) % 1.0
            d = abs(ph - 0.5) * 2
            g = mixc((18, 56, 38), (34, 96, 64), smooth(rc, 0.0, lat))
            if d < 0.42:
                g = mixc(g, COIL, 1.0 - d / 0.42)
                if d < 0.14: g = mixc(g, COIL_CORE, 0.55)
            c = mixc(c, g, 0.92 * vis)
    da = (s - DOME_HI[0] + 0.5) % 1.0 - 0.5
    hk = math.exp(-(da / 0.040) ** 2) * smooth(0.06, 0.16, t) * smooth(0.62, 0.38, t)
    hk += 0.45 * math.exp(-((da + 0.08) / 0.018) ** 2) * smooth(0.2, 0.3, t) * smooth(0.6, 0.5, t)
    c = mixc(c, HI, min(0.75, 0.66 * hk))
    if t > 0.93: c = mulv(c, 0.75)
    return c


def paint_int(s, t, W, H):
    x, y = (s - 0.5) * 6.2, 0.82 - t * 1.64
    ax = abs(x)
    yt, yb = (y_top(ax) if ax < 2.95 else 0.25), (y_bot(ax) if ax < 2.95 else -0.25)
    if ax < 1.30: yt = 0.77
    c = (30, 30, 38)
    c = mulv(c, 0.85 + 0.3 * fbm(x * 4, y * 4, 151))
    # membrures verticales, ponts
    if abs(((x + 3.1) / 0.62) % 1.0 - 0.5) > 0.46: c = (46, 46, 56)
    for yd in (0.10, -0.40):
        if abs(y - yd) < 0.03: c = (118, 112, 118)
    # conduit vert lumineux (cassé par endroits)
    if abs(y - 0.33) < 0.045 and fbm(x * 1.3, 0.0, 152) > 0.33:
        c = mixc((140, 255, 110), (226, 255, 206), clamp01(1 - abs(y - 0.33) / 0.02))
    # blocs de bobines peints derrière
    for xc in (-1.75, -0.55, 0.65, 1.75):
        if abs(x - xc) < 0.16 and -0.36 < y < 0.02:
            st = ((y + 0.36) / 0.034) % 1.0
            c = grad(COPPER, 0.25 + 0.4 * (st > 0.5) + 0.25 * abs(x - xc) / 0.16)
    # câbles
    for k in range(6):
        xc = -2.6 + 1.05 * k + 0.2 * rnd(k, 153)
        if abs(x - xc - 0.08 * math.sin(y * 6 + k)) < 0.018 and y < 0.28: c = (16, 16, 18)
    # peau de la coque (nacre) sur le pourtour, bord cassé
    dtop, dbot = yt - y, y - yb
    sk = 0.055 + 0.03 * fbm(x * 6, 1.0, 154)
    if dtop < sk or dbot < sk:
        c = pearl_at(x, y, (200, 192, 192), 0.8, 155)
        if min(dtop, dbot) > sk - 0.015: c = mulv(c, 0.6)
    # suie
    c = mixc(c, (14, 13, 13), 0.35 * fbm(x * 2, y * 3, 156))
    return c


def paint_cloth(s, t):
    x, z = s * 6.4 - 1.6, t * 9.4 - 4.7
    c = (92, 96, 58)
    c = mulv(c, 0.88 + 0.24 * fbm(x * 3, z * 3, 161))
    if (int(x * 40) + int(z * 40)) % 2 == 0: c = mulv(c, 0.96)          # trame
    r = math.hypot(x, z)
    th = math.atan2(z, x)
    fold = math.sin(th * 15.0 + 1.3 * fbm(r, th * 3, 4)) * smooth(2.9, 3.3, r) * smooth(4.0, 3.6, r)
    c = mulv(c, 1.0 - 0.18 * max(0.0, -fold))
    c = mixc(c, (60, 54, 40), 0.35 * smooth(0.55, 0.8, fbm(x * 1.2, z * 1.2, 162)))   # taches
    # deux pièces de réparation cousues (un peu plus claires), œillets près du bord
    for (px_, pz_, hw, hh) in ((2.2, -1.6, 0.45, 0.32), (1.9, 1.9, 0.30, 0.40)):
        if abs(x - px_) < hw and abs(z - pz_) < hh:
            c = mulv(c, 1.10)
            if abs(x - px_) > hw - 0.05 or abs(z - pz_) > hh - 0.05:
                c = mulv(c, 0.85)
    return c


def edge_dist(x, z):
    """0 au centre des taches au sol, 1 sur leur bord (le plus petit sur toutes les taches)."""
    best = 9.0
    for sh in SHAPES:
        if sh[0] == "fan":
            (cx, cz), radii = sh[1], sh[2]
            n = len(radii)
            a = (math.atan2(z - cz, x - cx) / TAU) % 1.0 * n
            k = int(a) % n; f = a - int(a)
            rr = lerp(radii[k], radii[(k + 1) % n], f)
            best = min(best, math.hypot(x - cx, z - cz) / max(rr, 1e-6))
        else:
            L, R = sh[1], sh[2]
            for i in range(len(L) - 1):
                xa, xb = L[i][0], L[i + 1][0]
                if min(xa, xb) <= x <= max(xa, xb) and xa != xb:
                    f = (x - xa) / (xb - xa)
                    zl = lerp(L[i][1], L[i + 1][1], f); zr = lerp(R[i][1], R[i + 1][1], f)
                    mid, hw = (zl + zr) / 2, abs(zr - zl) / 2
                    along = (i + f) / (len(L) - 1)
                    best = min(best, max(abs(z - mid) / max(hw, 1e-6), along ** 4))
    return best


EDGE_GRASS = (92, 104, 46)


def paint_ground_v(var, x, z):
    c = paint_ground_core(var, x, z)
    e = edge_dist(x, z)
    k = smooth(0.70, 1.0, e) * (0.75 + 0.25 * fbm(x * 3, z * 3, 191))
    return mixc(c, mixc(EDGE_GRASS, (70, 78, 36), fbm(x * 2, z * 2, 192)), k)


def paint_ground_core(var, x, z):
    """Sol (repère de la scène avant la rotation finale)."""
    n1 = fbm(x * 1.3, z * 1.3, 171)
    n2 = fbm(x * 4.0, z * 4.0, 172)
    burnt_grass = mixc((84, 86, 40), (60, 58, 34), n1)
    earth = mixc((70, 54, 38), (46, 36, 28), n2)
    fresh = mixc((128, 96, 64), (98, 72, 48), n2)
    char = mixc((30, 28, 26), (48, 42, 36), n2)
    if var == "1":
        r = math.hypot(x - 0.4, z)
        k_cr = smooth(4.0, 2.6, r)
        c = mixc(burnt_grass, earth, k_cr)
        c = mixc(c, char, smooth(3.0, 1.2, r) * 0.7)
        if x < -0.5:
            w = lerp(2.75, 0.55, clamp01((-x - 1.0) / 7.2) ** 0.9)
            kz = smooth(w, w * 0.45, abs(z))
            furrow = 0.5 + 0.5 * math.sin(z * 7.5 + 1.5 * fbm(x * 0.5, z, 173))
            c = mixc(c, mixc(char, earth, 0.3 * furrow), kz * (0.75 + 0.25 * n1))
        c = mixc(c, fresh, smooth(1.8, 2.8, x) * smooth(4.6, 3.6, math.hypot(x, z)) * 0.9)
        return c
    if var == "2":
        c = mixc(burnt_grass, earth, 0.35 + 0.35 * n1)
        c = mixc(c, char, smooth(0.42, 0.22, n2) * 0.7)
        gouge = math.exp(-((z - 0.3 * x - 0.4) / 0.75) ** 2) * smooth(3.2, 1.2, abs(x - 0.3))
        c = mixc(c, mixc(char, fresh, 0.35 + 0.3 * n2), gouge * 0.85)
        return c
    if var == "3":
        c = mixc(mixc((96, 112, 48), (74, 86, 40), n1), earth, 0.25 + 0.45 * smooth(4.6, 3.0, math.hypot(x, z)))
        if fbm(x * 6, z * 6, 174) > 0.62: c = mulv(c, 0.8)            # traces de pas
        return c
    if var == "4":
        c = mixc(burnt_grass, fresh, 0.6 + 0.3 * n1)
        c = mixc(c, earth, smooth(0.35, 0.65, n2))
        return c
    return burnt_grass


def column_paint(name):
    if name == "cuivre":
        return lambda u, v: grad(COPPER, v)
    if name == "sombre":
        return lambda u, v: grad([(0, (70, 70, 80)), (1, (20, 20, 26))], v)
    if name == "lueur":
        return lambda u, v: grad([(0, (226, 255, 206)), (0.5, (140, 255, 110)), (1, (60, 205, 80))], v)
    if name == "corde":
        return lambda u, v: mulv(grad([(0, (204, 184, 136)), (1, (110, 94, 64))], v), 0.92 + 0.08 * math.sin(u * 20))
    if name == "bois":
        return lambda u, v: mulv(grad([(0, (176, 134, 88)), (1, (88, 60, 38))], v), 0.9 + 0.1 * math.sin(u * 14))
    if name == "verre":
        return lambda u, v: grad([(0, (170, 226, 186)), (0.45, (60, 140, 96)), (1, (18, 52, 36))], v)
    if name == "nacre":
        def f(u, v):
            c = grad([(0, (232, 226, 222)), (0.30, (214, 206, 204)), (0.52, (178, 170, 174)), (0.62, (192, 182, 182)), (1, (110, 102, 110))], v)
            return add(c, irid(u * 2.0, v * 2.0, 1.0, 181))
        return f


def clamp_rgb(c):
    return tuple(max(0, min(255, int(round(x)))) for x in c)


def texture(var, ground_rect):
    img = [[(0, 0, 0, 255)] * TEX for _ in range(TEX)]

    def fill(name, fn):
        x0, y0, w, h = REG[name]
        for py in range(h):
            t = py / (h - 1)
            row = img[y0 + py]
            for px in range(w):
                row[x0 + px] = clamp_rgb(fn(px / (w - 1), t)) + (255,)
    pxm_top = 256 / (2 * RT)
    fill("top", lambda s, t: paint_top(var, s, t, pxm_top))
    fill("bot", lambda s, t: paint_bot(var, s, t, pxm_top))
    fill("rimA", lambda s, t: paint_rim(False, s, t, 256, 64))
    fill("rimB", lambda s, t: paint_rim(True, s, t, 256, 64))
    fill("dome", lambda s, t: paint_dome(var, s, t))
    fill("int", lambda s, t: paint_int(s, t, 256, 64))
    gx0, gx1, gz0, gz1 = ground_rect
    fill("ground", lambda s, t: paint_ground_v(var, lerp(gx0, gx1, s), lerp(gz0, gz1, t)))
    fill("cloth", paint_cloth)
    fill("bobine", lambda s, t: grad(COPPER, 0.18 + 0.42 * (((t * 128 / 12.0) % 1.0) > 0.5) + 0.3 * abs(s - 0.5)) if 0.04 < t < 0.96 else (70, 40, 28))
    for ci, name in enumerate(ORIENT):
        f = column_paint(name)
        for py in range(COLH):
            vl = clamp01((py + 0.5 - 2) / (COLH - 4))
            for px in range(COLW):
                ul = clamp01((px + 0.5 - 2) / 12)
                img[COLY + py][COLX + ci * COLW + px] = clamp_rgb(f(ul, vl)) + (255,)
    return img


# ================================================================ fichiers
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


def build(var, sol=True):
    title, fn = VARIANTS[var]
    SHAPES.clear()
    pieces, info = fn()
    if not sol:              # sans les taches plates posées au sol (cratère, traînée, terre piétinée)
        pieces = [pc for pc in pieces if not pc.ground]
    # rectangle du sol (avant la rotation finale) pour la zone peinte « ground »
    gp = [p for pc in pieces if pc.mat == "ground" for p in pc.P]
    if gp:
        gx0, gx1 = min(p[0] for p in gp) - 0.1, max(p[0] for p in gp) + 0.1
        gz0, gz1 = min(p[2] for p in gp) - 0.1, max(p[2] for p in gp) + 0.1
    else:
        gx0, gx1, gz0, gz1 = -1, 1, -1, 1
    for pc in pieces:
        if pc.mat == "ground":
            pc.UV = [((p[0] - gx0) / (gx1 - gx0), (p[2] - gz0) / (gz1 - gz0)) for p in pc.P]
    # reflet du dôme : direction entre le soleil et la caméra du jeu, ramenée dans le repère de la soucoupe
    Rt = mmul(rot_y(info["yaw"]), info.get("rdome", I3))
    Hf = unit((-0.552, 0.249, 0.796))         # (fichier : X est, Y haut, Z sud)
    loc = tuple(sum(Rt[i][j] * Hf[i] for i in range(3)) for j in range(3))
    DOME_HI[0] = (math.atan2(loc[2], loc[0]) / TAU) % 1.0
    Ef = unit((-0.612, 0.5, 0.612))
    loc = tuple(sum(Rt[i][j] * Ef[i] for i in range(3)) for j in range(3))
    DOME_CAM[0] = (math.atan2(loc[2], loc[0]) / TAU) % 1.0
    xf_all(pieces, rot_y(info["yaw"]))
    V, N, UV, F = finalize(pieces)
    # origine : centre du rectangle d'emprise, au sol
    xs = [p[0] for p in V]; zs = [p[2] for p in V]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    V = [(p[0] - cx, p[1], p[2] - cz) for p in V]
    c0 = info.get("centre", (0.0, 0.0))
    c1 = apply(rot_y(info["yaw"]), (c0[0], 0.0, c0[1]))
    centre = (c1[0] - cx, c1[2] - cz)
    return title, V, N, UV, F, (gx0, gx1, gz0, gz1), centre


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    var = args[0]
    out = args[1] if len(args) > 1 else os.path.dirname(os.path.abspath(__file__))
    sol = "--sans-sol" not in sys.argv
    title, V, N, UV, F, grect, centre = build(var, sol)
    name = f"soucoupe_v{var}"
    os.makedirs(out, exist_ok=True)
    write_x(os.path.join(out, name + ".x"), V, F, N, UV, name)
    write_png(os.path.join(out, name + ".png"), texture(var, grect))
    xs = [p[0] for p in V]; ys = [p[1] for p in V]; zs = [p[2] for p in V]
    print(f"V{var} {title} : {len(V)} sommets, {len(F)} triangles ; X {min(xs):+.2f}..{max(xs):+.2f} "
          f"({max(xs) - min(xs):.2f} m)  Y {min(ys):+.2f}..{max(ys):+.2f} ({max(ys) - min(ys):.2f} m)  "
          f"Z {min(zs):+.2f}..{max(zs):+.2f} ({max(zs) - min(zs):.2f} m) ; axe de la soucoupe au sol en "
          f"X {centre[0]:+.2f} Z {centre[1]:+.2f}")


if __name__ == "__main__":
    main()
