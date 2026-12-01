"""Pièces communes des prototypes : roues, moitié B posée, sangles, bâche, aides pour les décors."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit as K  # noqa: E402

KV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "soucoupe", "sources")
DEMI_B = os.path.join(KV, "demi_b_v1.x")
SAUCER_PNG = os.path.join(KV, "soucoupe.png")


# ------------------------------------------------------------------ décors en coordonnées du monde
def local(p, X):
    eu, ev = K.frame_of(p)
    us = [K.dot(q, eu) for q in p.pts]; vs = [K.dot(q, ev) for q in p.pts]
    return (K.dot(X, eu) - min(us), K.dot(X, ev) - min(vs))


def rect(p, A, B):
    a = local(p, A); b = local(p, B)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def add(p, kind, A, B, *extra):
    """Ajoute un décor rectangulaire défini par deux coins 3D sur la face p."""
    u0, v0, u1, v1 = rect(p, A, B)
    p.decals.append((kind, u0, v0, u1, v1) + extra)


def text(p, s, A, h, col="noir"):
    """Pochoir : A = coin haut-gauche (3D, vu de face), h = hauteur des lettres (cases)."""
    u, v = local(p, A)
    p.decals.append(("text", s, u, v, h, col))


def lamp(p, C, r, col="phare"):
    u, v = local(p, C)
    p.decals.append(("lamp", u, v, r, col))


def faces(lst):
    """Liste de 6 faces de box() -> dict par nom (même ordre, faces sautées absentes)."""
    d = {}
    for f in lst:
        n = f.n
        key = ("+x" if n[0] > 0.9 else "-x" if n[0] < -0.9 else "+y" if n[1] > 0.9 else "-y" if n[1] < -0.9
               else "+z" if n[2] > 0.9 else "-z" if n[2] < -0.9 else "?")
        d[key] = f
    return d


# ------------------------------------------------------------------ roues
def wheel(name, r, w, n=12, rim=0.56, hub=0.22, rim_col="od", dual=False, gap=0.025):
    """Roue (ou paire jumelée) centrée sur l'origine, axe X ; la face +X est le côté extérieur (gauche).
    Pour une roue droite, l'instance est tournée de 180° autour de Y."""
    B = K.Builder(name)
    xs = [(0.0, w)] if not dual else [(w / 2 + gap / 2, w), (-(w / 2 + gap / 2), w)]
    for k, (xc, ww) in enumerate(xs):
        p0 = (xc - ww / 2, 0.0, 0.0); p1 = (xc + ww / 2, 0.0, 0.0)
        out = B.cyl(p0, p1, r, "pneu", n=n, caps=False, phase=0.5)
        cap_o = B.poly([(xc + ww / 2, r * math.sin(2 * math.pi * (i + 0.5) / n), r * math.cos(2 * math.pi * (i + 0.5) / n)) for i in range(n)],
                       "pneu", outward=(1, 0, 0), decals=[("wheel", rim, hub, rim_col)], wear=0.0)
        if k == len(xs) - 1:
            B.poly([(xc - ww / 2, r * math.sin(2 * math.pi * (i + 0.5) / n), r * math.cos(2 * math.pi * (i + 0.5) / n)) for i in range(n)],
                   "pneu", outward=(-1, 0, 0), decals=[("wheel", rim * 0.9, hub * 0.6, "od2")], wear=0.0)
    return B


def wheel_inst(x, y, z, left=True):
    return (K.I3 if left else K.ry(180), (x, y, z))


# ------------------------------------------------------------------ moitié B
def half_b(deck_top, cale, z_center, x_shift=0.0, flip=False):
    """Triangles de la moitié B (demi_b_v1.x, repère du camion statique : x vers l'arrière, y haut, z gauche),
    posée sur une remorque : repère du véhicule (+X gauche, +Y haut, +Z avant). Le point le plus bas repose sur
    les cales (deck_top + cale) ; milieu de l'emprise en z_center ; la coupe (bobines) regarde la gauche (+X)."""
    sys.path.insert(0, os.path.dirname(KV))
    from rendu3d import parse_x
    v, f, nn, nf, uv = parse_x(DEMI_B)
    xs = [p[0] for p in v]; zs = [p[2] for p in v]; ymin = min(p[1] for p in v)
    xc = (min(xs) + max(xs)) / 2; zc = (min(zs) + max(zs)) / 2
    sg = -1 if flip else 1
    def T(p): return (sg * (p[2] - zc) + x_shift, p[1] - ymin + deck_top + cale, -sg * (p[0] - xc) + z_center)
    def Tn(n): return (sg * n[2], n[1], -sg * n[0])
    V = [T(p) for p in v]
    tris = []
    for fi, face in enumerate(f):
        nface = nf[fi] if nf else face
        for k in range(1, len(face) - 1):
            ids = (face[0], face[k], face[k + 1]); nids = (nface[0], nface[k], nface[k + 1])
            tris.append((tuple(V[i] for i in ids), tuple(Tn(nn[j]) for j in nids), tuple(uv[i] for i in ids)))
    return tris, V


def section_pts(V, tris, z):
    """Coupe de la moitié B par le plan Z = z : points (x, y)."""
    pts = []
    for P3, _, _ in tris:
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
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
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


def strap_path(tris, z, a, b, lift=0.03):
    """Chemin d'une sangle tendue de l'ancrage a=(x,y) à b par-dessus la moitié B (enveloppe convexe)."""
    pts = section_pts(None, tris, z)
    H = hull(pts + [a, b])
    ra = (round(a[0], 4), round(a[1], 4)); rb = (round(b[0], 4), round(b[1], 4))
    if ra not in H or rb not in H:
        return None
    ia, ib = H.index(ra), H.index(rb)
    n = len(H)
    p1 = [H[(ia + k) % n] for k in range((ib - ia) % n + 1)]
    p2 = [H[(ia - k) % n] for k in range((ia - ib) % n + 1)]
    best = p1 if max(q[1] for q in p1) > max(q[1] for q in p2) else p2
    # décolle un peu le chemin vers l'extérieur
    cx = sum(q[0] for q in best) / len(best)
    out = []
    for q in best:
        out.append((q[0] + (lift if q[0] > cx else -lift) * 0.3, q[1] + lift, z))
    return out


def tarp_surface(V, x0, x1, z0, z1, floor_y, hang_y, deck_half, nx=16, nz=12, slope=1.15, seed=3):
    """Bâche drapée sur la moitié B : grille (x, z) ; hauteur = enveloppe en cône des sommets (pente slope),
    au moins le plancher (floor_y) sur le plateau, et pend jusqu'à hang_y au-delà du bord du plateau."""
    S = V
    grid = []
    for i in range(nz + 1):
        z = z0 + (z1 - z0) * i / nz
        row = []
        for j in range(nx + 1):
            x = x0 + (x1 - x0) * j / nx
            h = -1.0
            for q in S:
                d = math.hypot(q[0] - x, (q[2] - z) * 1.4)
                hh = q[1] + 0.09 - slope * max(0.0, d - 0.16)
                if hh > h:
                    h = hh
            lim = floor_y + 0.02 if abs(x) <= deck_half else hang_y
            h = max(h, lim)
            h += 0.02 * math.sin(x * 6.0 + z * 2.0 + seed) + 0.015 * math.sin(z * 9.0 - x * 2.0)   # plis
            row.append((x, h, z))
        grid.append(row)
    return grid


def grid_normals(grid):
    nz, nx = len(grid), len(grid[0])
    N = []
    for i in range(nz):
        row = []
        for j in range(nx):
            a = grid[i][max(0, j - 1)]; b = grid[i][min(nx - 1, j + 1)]
            c = grid[max(0, i - 1)][j]; d = grid[min(nz - 1, i + 1)][j]
            n = K.norm(K.cross(K.sub(d, c), K.sub(b, a)))
            if n[1] < 0:
                n = K.mul(n, -1)
            row.append(n)
        N.append(row)
    return N
