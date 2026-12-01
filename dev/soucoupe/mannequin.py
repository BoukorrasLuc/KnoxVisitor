"""Mannequin maison (formes simples, pas le personnage du jeu) pour montrer le pistolet « en main ».
- hand_meshes() : main droite et avant-bras dans le repère du pistolet (+Y avant, +Z bas), posés sur la crosse
  du M9 (même place pour tous les pistolets du mod : même attache Bip01_Prop2).
- figure_meshes(gun) : personnage debout qui vise (monde : X est, Y avant, Z haut), à l'échelle du jeu
  (hauteur 0,98 unité, comme le corps du jeu ; le pistolet garde sa taille de fichier), pistolet dans la main droite.
"""
import math
from rendu3d import solid, Mesh, unit

SKIN = (206, 170, 140)
SLEEVE = (84, 98, 112)
SHIRT = (84, 98, 112)
PANTS = (66, 66, 74)
SHOES = (44, 40, 40)
HAIR = (74, 54, 42)


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _loft(rings, caps=True):
    verts, tris = [], []
    n = len(rings[0])
    idx = []
    for r in rings:
        verts.extend(r); idx.append(list(range(len(verts) - n, len(verts))))
    for A, B in zip(idx, idx[1:]):
        for k in range(n):
            a0, a1, b0, b1 = A[k], A[(k + 1) % n], B[k], B[(k + 1) % n]
            tris += [(a0, a1, b1), (a0, b1, b0)]
    if caps:
        for end, ring in ((0, idx[0]), (1, idx[-1])):
            c = len(verts)
            verts.append(tuple(sum(verts[i][j] for i in ring) / n for j in range(3)))
            for k in range(n):
                p, q = ring[k], ring[(k + 1) % n]
                tris.append((c, q, p) if end == 0 else (c, p, q))
    # orientation : volume signé positif
    vol = sum(_dot(verts[a], _cross(verts[b], verts[c])) for a, b, c in tris)
    if vol < 0:
        tris = [(a, c, b) for a, b, c in tris]
    return verts, tris


def tube(path, radii, color, n=10, ref=(0, 0, 1), squash=1.0):
    """Tube (bras, doigt) le long d'un chemin, rayon par point ; bouts arrondis par deux anneaux plus petits."""
    m = len(path)
    rings = []
    def frame(i):
        a, b = path[max(0, i - 1)], path[min(m - 1, i + 1)]
        T = unit(_sub(b, a))
        r_ = ref if abs(_dot(ref, T)) < 0.95 else (1, 0, 0)
        N = unit(_cross(T, r_)); B = _cross(T, N)
        return T, N, B
    def ring_at(p, r, N, B):
        return [_add(p, _add(_mul(N, r * math.cos(2 * math.pi * k / n)), _mul(B, r * squash * math.sin(2 * math.pi * k / n)))) for k in range(n)]
    T0, N0, B0 = frame(0)
    T1, N1, B1 = frame(m - 1)
    rings.append(ring_at(_sub(path[0], _mul(T0, radii[0] * 0.75)), radii[0] * 0.55, N0, B0))
    for i in range(m):
        T, N, B = frame(i)
        rings.append(ring_at(path[i], radii[i], N, B))
    rings.append(ring_at(_add(path[-1], _mul(T1, radii[-1] * 0.75)), radii[-1] * 0.55, N1, B1))
    v, t = _loft(rings)
    return solid(v, t, color)


def blob(center, radii, color, n=12, rings=8, rot=None):
    """Ellipsoïde (rayons x, y, z), éventuellement tourné (fonction p -> p autour du centre)."""
    cx, cy, cz = center
    rs = []
    for i in range(1, rings):
        a = math.pi * i / rings
        z = -math.cos(a); rr = math.sin(a)
        ring = []
        for k in range(n):
            b = 2 * math.pi * k / n
            p = (radii[0] * rr * math.cos(b), radii[1] * rr * math.sin(b), radii[2] * z)
            if rot:
                p = rot(p)
            ring.append((cx + p[0], cy + p[1], cz + p[2]))
        rs.append(ring)
    v, t = _loft(rs)
    return solid(v, t, color)


def rot_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda p: (p[0], c * p[1] - s * p[2], s * p[1] + c * p[2])


# ---------------------------------------------------------------- main sur la crosse (repère du pistolet)
def hand_meshes():
    """Main droite : paume côté -X, pouce côté +X, doigts qui font le tour de l'avant de la crosse, index sur la
    détente. Crosse du M9 : axe de (y 0,026 ; z -0,02) à (y 0,013 ; z 0,058), demi-largeur 0,007."""
    def gy(z):  # avant/arrière de l'axe de la crosse à la hauteur z
        return 0.026 + (0.013 - 0.026) * (z + 0.02) / 0.078
    ms = []
    # paume (côté -X) et talon de la main derrière la crosse
    ms.append(blob((-0.0140, gy(0.020) - 0.004, 0.020), (0.0068, 0.020, 0.030), SKIN, rot=rot_x(-10)))
    ms.append(blob((-0.0055, gy(0.006) - 0.015, 0.008), (0.0105, 0.0090, 0.020), SKIN, rot=rot_x(-12)))
    # trois doigts autour de l'avant de la crosse
    for z in (0.014, 0.027, 0.040):
        y0 = gy(z)
        path = [(-0.0120, y0 + 0.006, z), (-0.0085, y0 + 0.0150, z + 0.001), (0.0000, y0 + 0.0185, z + 0.0015),
                (0.0085, y0 + 0.0150, z + 0.002), (0.0110, y0 + 0.0080, z + 0.002)]
        ms.append(tube(path, [0.0060, 0.0056, 0.0054, 0.0050, 0.0046], SKIN, n=8, ref=(0, 0, 1)))
    # index sur la détente
    path = [(-0.0110, gy(0.0) + 0.006, 0.000), (-0.0075, 0.040, -0.003), (-0.0025, 0.0485, -0.0015), (0.0005, 0.0510, 0.0040)]
    ms.append(tube(path, [0.0056, 0.0052, 0.0048, 0.0044], SKIN, n=8, ref=(0, 0, 1)))
    # pouce côté +X, le long du corps du pistolet
    path = [(0.0040, gy(-0.004) - 0.012, -0.002), (0.0105, gy(-0.008) - 0.001, -0.0085), (0.0125, 0.034, -0.0105), (0.0125, 0.044, -0.0100)]
    ms.append(tube(path, [0.0070, 0.0062, 0.0055, 0.0050], SKIN, n=8, ref=(0, 0, 1)))
    # poignet et avant-bras (vers l'arrière, un peu vers le bas et vers -X)
    path = [(-0.0090, gy(0.014) - 0.010, 0.016), (-0.0140, -0.030, 0.026), (-0.0200, -0.075, 0.036), (-0.0260, -0.150, 0.052)]
    ms.append(tube(path, [0.0150, 0.0150, 0.0165, 0.0180], SKIN, n=12, ref=(0, 0, 1), squash=0.85))
    path = [(-0.0205, -0.082, 0.037), (-0.0225, -0.110, 0.043), (-0.0270, -0.170, 0.056)]
    ms.append(tube(path, [0.0205, 0.0210, 0.0215], SLEEVE, n=12, ref=(0, 0, 1), squash=0.85))
    return ms


# ---------------------------------------------------------------- personnage entier (monde, Z vers le haut)
GRIP_IN_GUN = (0.0, 0.020, 0.018)       # point de la crosse tenu par la main, repère du pistolet


def gun_to_world(hand):
    """Matrice et translation : repère du pistolet (x côté, y avant, z bas) -> monde (Y avant, Z haut).
    x -> -X, y -> +Y, z -> -Z (rotation propre). Le point GRIP_IN_GUN tombe sur hand."""
    M = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))
    g = GRIP_IN_GUN
    gw = (-g[0], g[1], -g[2])
    t = (hand[0] - gw[0], hand[1] - gw[1], hand[2] - gw[2])
    return M, t


def figure_meshes():
    ms = []
    # jambes et pieds
    for sx in (-1, 1):
        ms.append(tube([(sx * 0.050, 0.0, 0.47), (sx * 0.056, 0.012, 0.27), (sx * 0.058, -0.005, 0.06)], [0.042, 0.034, 0.028], PANTS, n=10))
        ms.append(blob((sx * 0.058, 0.025, 0.028), (0.030, 0.055, 0.026), SHOES))
    # bassin et torse
    ms.append(blob((0.0, 0.0, 0.50), (0.105, 0.066, 0.07), PANTS))
    ms.append(tube([(0.0, 0.0, 0.50), (0.0, 0.004, 0.62), (0.0, 0.006, 0.74)], [0.098, 0.106, 0.112], SHIRT, n=14, ref=(1, 0, 0), squash=0.60))
    ms.append(blob((0.0, 0.004, 0.765), (0.125, 0.068, 0.045), SHIRT))
    # cou, tête, cheveux
    ms.append(tube([(0.0, 0.006, 0.79), (0.0, 0.010, 0.84)], [0.028, 0.026], SKIN, n=10))
    ms.append(blob((0.0, 0.014, 0.895), (0.060, 0.066, 0.074), SKIN))
    ms.append(blob((0.0, 0.002, 0.918), (0.064, 0.068, 0.058), HAIR))
    # bras tendus vers l'avant
    hand_r = (0.016, 0.335, 0.742)
    ms.append(tube([(0.112, 0.0, 0.775), (0.090, 0.155, 0.745), (0.030, 0.300, 0.742)], [0.034, 0.030, 0.024], SHIRT, n=10))
    ms.append(blob((0.024, 0.322, 0.742), (0.020, 0.028, 0.024), SKIN))
    ms.append(tube([(-0.112, 0.0, 0.775), (-0.095, 0.150, 0.725), (-0.020, 0.292, 0.728)], [0.034, 0.030, 0.024], SHIRT, n=10))
    ms.append(blob((-0.008, 0.318, 0.730), (0.022, 0.026, 0.022), SKIN))
    return ms, hand_r
