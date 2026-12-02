"""Moitié B de la soucoupe V2 « La Brisée », posée à plat sur le plateau surbaissé du camion.

0.2.0 : la géométrie et les uv viennent de la soucoupe refaite dans Blender (dev/blender/soucoupe.py), qui écrit la
moitié B seule dans son repère : sources/moitie_b.x (mètres ; équateur à y = 0 ; cassure le long de X, tournée vers
+Z ; corps vers -Z). C'est le même maillage que la moitié B du cratère (sources/soucoupe_B.x, posée autrement) et la
même texture (sources/soucoupe.png, carré du haut à droite) : la moitié sur le camion et sur la remorque du convoi a
exactement l'aspect de celle des sites S et M.

Repère du camion (le même que make_camion.py) : mètres, +Y en haut ; s = X = le long du camion, de l'avant du
pare-chocs (s = 0) vers l'arrière (+X) ; Z = côté gauche du camion (côté conducteur, +Z = sud quand l'avant
regarde l'ouest). La coupe de la moitié (face intérieure, bobines) regarde +Z.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOUCOUPE = os.path.abspath(os.path.join(HERE, "..", "soucoupe"))
sys.path.insert(0, SOUCOUPE)
import make_saucer as MS   # noqa: E402  (outils : rotations, écriture des .x)
from rendu3d import parse_x   # noqa: E402

MOITIE_B = os.path.join(HERE, "sources", "moitie_b.x")

# Pose sur la remorque (repère du camion)
CENTRE_S = 11.15      # milieu de la moitié le long du camion (milieu du puits du plateau surbaissé)
INCLINAISON = 8.0     # degrés : le bord coupé est relevé pour que le ventre (conique) porte sur les cales
DESSUS_PUITS = 0.95   # dessus du plancher du puits
CALE = 0.16           # hauteur des cales de bois sous le point le plus bas du ventre


class _Half:
    """La moitié B lue dans moitie_b.x, comme une pièce de make_saucer (P, N, T, UV), pour xf_all."""

    def __init__(self, path=MOITIE_B):
        v, faces, n, nf, uv = parse_x(path)
        self.P = list(v)
        self.N = [n[i] for i in range(len(v))] if n else None
        self.T = [tuple(f) for f in faces]
        self.UV = list(uv)

    def xf(self, M, t=(0.0, 0.0, 0.0)):
        self.P = [MS.add(MS.apply(M, p), t) for p in self.P]
        if self.N:
            self.N = [MS.unit(MS.apply(M, n)) for n in self.N]
        return self


def pieces_b():
    """La moitié B (repère de la soucoupe : équateur à y = 0, coupe le long de X, corps côté -Z)."""
    return [_Half()]


def place_on_trailer(ps, s_shift=0.0):
    """Incline (bord coupé relevé), centre sur l'axe de la remorque (milieu de la largeur réelle de la moitié) et pose
    sur les cales. Renvoie la hauteur de l'équateur au point le plus bas et le point le plus bas (s, y, z)."""
    M = MS.rot_x(-INCLINAISON)          # +Z (bord coupé) monte
    MS.xf_all(ps, M, (CENTRE_S + s_shift, 0.0, 0.0))
    zs = [p[2] for pc in ps for p in pc.P]
    MS.xf_all(ps, MS.I3, (0.0, 0.0, -(min(zs) + max(zs)) / 2))
    low = min((p for pc in ps for p in pc.P), key=lambda p: p[1])
    dy = DESSUS_PUITS + CALE - low[1]
    MS.xf_all(ps, MS.I3, (0.0, dy, 0.0))
    low = (low[0], low[1] + dy, low[2])
    return dy, low


def build(s_shift=0.0):
    """-> V, N, UV, F de la moitié B posée, dans le repère du camion, et des infos de pose. Les sommets de moitie_b.x
    ont déjà leurs normales (une par sommet) et leurs uv : on ne fait que les tourner et les poser."""
    ps = pieces_b()
    dy, low = place_on_trailer(ps, s_shift)
    h = ps[0]
    return list(h.P), list(h.N), list(h.UV), list(h.T), {"equateur": dy, "bas": low}


def section(V, F, s):
    """Points de la coupe du maillage par le plan X = s (pour les sangles) : liste de (z, y)."""
    pts = []
    for a, b, c in F:
        tri = (V[a], V[b], V[c])
        for i in range(3):
            p, q = tri[i], tri[(i + 1) % 3]
            if (p[0] - s) * (q[0] - s) < 0:
                t = (s - p[0]) / (q[0] - p[0])
                pts.append((p[2] + (q[2] - p[2]) * t, p[1] + (q[1] - p[1]) * t))
            elif abs(p[0] - s) < 1e-9:
                pts.append((p[2], p[1]))
    return pts


def upper_hull(pts, a, b):
    """Chemin d'une sangle tendue de l'ancrage a à l'ancrage b (z croissant ou non) par-dessus les points :
    chaîne supérieure de l'enveloppe convexe (repère (z, y))."""
    P = sorted(set([(round(z, 4), round(y, 4)) for z, y in pts] + [a, b]))

    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    up = []
    for p in P:
        while len(up) >= 2 and cross(up[-2], up[-1], p) >= 0:
            up.pop()
        up.append(p)
    z0, z1 = min(a[0], b[0]), max(a[0], b[0])
    chain = [p for p in up if z0 - 1e-9 <= p[0] <= z1 + 1e-9]
    if a[0] > b[0]:
        chain = chain[::-1]
    return chain


if __name__ == "__main__":
    V, N, UV, F, info = build()
    xs = [p[0] for p in V]; ys = [p[1] for p in V]; zs = [p[2] for p in V]
    print("moitié B : %d sommets, %d triangles ; s %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f ; équateur %.2f ; bas %s" % (
        len(V), len(F), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), info["equateur"],
        tuple(round(c, 2) for c in info["bas"])))
