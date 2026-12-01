"""Moitié B de la soucoupe V2 « La Brisée », posée à plat sur le plateau surbaissé du camion.

La géométrie et les uv viennent du constructeur de la soucoupe (../soucoupe/make_saucer.py, lu sans le modifier) :
même construction que la moitié B de build_v2 (chicot du dôme, coupe déchiquetée, anneau et bobines de cuivre). La
texture reste celle de la soucoupe (soucoupe_v2.png) : la moitié sur la remorque a donc exactement l'aspect de la
moitié A restée dans le cratère.

Repère du camion (le même que make_camion.py) : mètres, +Y en haut ; s = X = le long du camion, de l'avant du
pare-chocs (s = 0) vers l'arrière (+X) ; Z = côté gauche du camion (côté conducteur, +Z = sud quand l'avant
regarde l'ouest). La coupe de la moitié (face intérieure, bobines) regarde +Z.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOUCOUPE = os.path.abspath(os.path.join(HERE, "..", "soucoupe"))
sys.path.insert(0, SOUCOUPE)
import make_saucer as MS   # noqa: E402

# Pose sur la remorque (repère du camion)
CENTRE_S = 11.15      # milieu de la moitié le long du camion (milieu du puits du plateau surbaissé)
DECALAGE_Z = 1.30     # la moitié (z de -3.05 à +0.2 dans son repère, inclinée) est recentrée sur l'axe de la remorque
INCLINAISON = 8.0     # degrés : le bord coupé est relevé pour que le ventre (conique) porte sur les cales
DESSUS_PUITS = 0.95   # dessus du plancher du puits
CALE = 0.16           # hauteur des cales de bois sous le point le plus bas du ventre


def pieces_b():
    """Pièces de la moitié B (repère de la soucoupe : équateur à y = 0, coupe le long de X, corps côté -Z)."""
    dP, dM = MS.jag(0.7), MS.jag(2.9)
    ps = MS.saucer(list("AABAAAAAAB"), dome="stub", part=("B", dP, dM))
    sgn = 1.0
    for xs in (-1.9, 1.9):
        d = dP(abs(xs)) if xs > 0 else dM(abs(xs))
        x = math.copysign(math.sqrt(max(0.0, xs * xs - d * d)), xs)
        ps.append(MS.cylinder((x, 0.0, d - sgn * 0.12), (x, 0.0, d + sgn * 0.20), 0.15, "cuivre", n=8))
    for xs, yc in ((-1.15, -0.22), (1.15, -0.22), (-2.45, -0.12), (2.45, -0.12)):
        d = dP(abs(xs)) if xs > 0 else dM(abs(xs))
        x = math.copysign(math.sqrt(max(0.0, xs * xs - d * d)), xs)
        top = min(MS.y_top(abs(xs)) - 0.08, yc + 0.26)
        bot = max(MS.y_bot(abs(xs)) + 0.08, yc - 0.26)
        ps += MS.coil((x, bot, d + sgn * 0.04), (x, top, d + sgn * 0.04), 0.16)
    return MS.finish_saucer(ps)


def place_on_trailer(ps, s_shift=0.0):
    """Incline (bord coupé relevé), recentre sur la remorque et pose sur les cales. Renvoie la hauteur de
    l'équateur au point le plus bas et le point le plus bas (s, y, z)."""
    M = MS.rot_x(-INCLINAISON)          # +Z (bord coupé) monte
    MS.xf_all(ps, M, (CENTRE_S + s_shift, 0.0, DECALAGE_Z))
    low = min((p for pc in ps for p in pc.P), key=lambda p: p[1])
    dy = DESSUS_PUITS + CALE - low[1]
    MS.xf_all(ps, MS.I3, (0.0, dy, 0.0))
    low = (low[0], low[1] + dy, low[2])
    return dy, low


def build(s_shift=0.0):
    """-> V, N, UV, F de la moitié B posée, dans le repère du camion, et des infos de pose."""
    ps = pieces_b()
    dy, low = place_on_trailer(ps, s_shift)
    V, N, UV, F = MS.finalize(ps)
    return V, N, UV, F, {"equateur": dy, "bas": low}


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
