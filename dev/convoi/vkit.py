"""vkit : petite boîte à outils des modèles PROVISOIRES du convoi de Knox Visitor 0.2.0 (Python standard).
Règle du 2026-12-01 : les modèles finaux se feront dans Blender (docs/convoi.md, « Fiche pour le modèle Blender »).

Repère du véhicule (celui du jeu, V_technique.md § 2) : unités = cases, +X = gauche, +Y = haut, +Z = avant ;
sol à y = 0, origine au milieu de la longueur.

- Builder : polygones plans (boîtes, prismes de profil, cylindres) avec matière et décors peints ;
- pack()  : un atlas 512 x 512 partagé (rectangle par face, à densité fixe ; petites pièces sur des pastilles) ;
- paint() : peinture procédurale « à la manière vanilla » (base terne, AO, arêtes usées, boue sur le tiers bas,
            rouille, grain, taches) + décors (joints, calandre, phares, pochoirs, bandes) ;
- write_x(), to_render() : fichier .x texte (une couche d'uv, uv image v vers le bas) et maillage pour le rendu.
"""
import math, os, struct, sys, zlib

REPO_SOUCOUPE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "soucoupe")
sys.path.insert(0, REPO_SOUCOUPE)
from font5x7 import text_pixels  # noqa: E402  (code du dépôt, lu seulement)

# ------------------------------------------------------------------ maths
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 1.0, 0.0)
def mat_apply(M, v): return (M[0][0] * v[0] + M[0][1] * v[1] + M[0][2] * v[2], M[1][0] * v[0] + M[1][1] * v[1] + M[1][2] * v[2], M[2][0] * v[0] + M[2][1] * v[1] + M[2][2] * v[2])
def mat_mul(A, B): return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
def rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return ((1, 0, 0), (0, c, -s), (0, s, c))
def ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return ((c, 0, s), (0, 1, 0), (-s, 0, c))
def rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return ((c, -s, 0), (s, c, 0), (0, 0, 1))
def clamp01(x): return 0.0 if x < 0 else 1.0 if x > 1 else x
def smooth(e0, e1, x):
    t = clamp01((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t)
def mix(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
def shade(c, k): return (c[0] * k, c[1] * k, c[2] * k)

def newell(pts):
    n = [0.0, 0.0, 0.0]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return norm(tuple(n))

# ------------------------------------------------------------------ bruit
def h3(ix, iy, iz, seed=0):
    x = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1442695041) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return ((x ^ (x >> 16)) & 0xffff) / 65535.0

def vnoise3(x, y, z, seed=0):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    def L(a, b, t): return a + (b - a) * t
    c00 = L(h3(ix, iy, iz, seed), h3(ix + 1, iy, iz, seed), fx)
    c10 = L(h3(ix, iy + 1, iz, seed), h3(ix + 1, iy + 1, iz, seed), fx)
    c01 = L(h3(ix, iy, iz + 1, seed), h3(ix + 1, iy, iz + 1, seed), fx)
    c11 = L(h3(ix, iy + 1, iz + 1, seed), h3(ix + 1, iy + 1, iz + 1, seed), fx)
    return L(L(c00, c10, fy), L(c01, c11, fy), fz)

def fbm3(p, f=1.0, seed=0, oct=3):
    s, a, t = 0.0, 0.5, 0.0
    for o in range(oct):
        s += a * vnoise3(p[0] * f, p[1] * f, p[2] * f, seed + o * 17); t += a; f *= 2.03; a *= 0.5
    return s / t

# ------------------------------------------------------------------ géométrie
class Poly:
    __slots__ = ("pts", "mat", "decals", "n", "kind", "uv", "vn", "strip", "eu", "ev", "o", "rect", "w", "h",
                 "dirt", "wear", "group", "rot")
    def __init__(self, pts, mat, decals=None, kind="atlas", vn=None, strip=None, dirt=1.0, wear=1.0):
        self.pts, self.mat, self.decals, self.kind, self.vn, self.strip = pts, mat, decals or [], kind, vn, strip
        self.n = newell(pts); self.uv = None; self.dirt = dirt; self.wear = wear; self.rot = False


class Builder:
    """Polygones d'un maillage (un fichier .x). Les uv sont posées par pack()."""
    def __init__(self, name):
        self.name = name; self.polys = []; self.strips = []

    def poly(self, pts, mat, outward=None, decals=None, **kw):
        pts = [tuple(float(c) for c in p) for p in pts]
        if outward is not None and dot(newell(pts), outward) < 0:
            pts = pts[::-1]
        p = Poly(pts, mat, decals, **kw)
        self.polys.append(p)
        return p

    def box(self, c, half, mat, M=I3, mats=None, decals=None, skip=(), **kw):
        """Boîte de centre c, demi-tailles half (x, y, z), tournée par M. mats/decals : par face
        ('+x','-x','+y','-y','+z','-z')."""
        hx, hy, hz = half
        mats = mats or {}; decals = decals or {}
        out = []
        for ax, sgn, key in ((0, 1, "+x"), (0, -1, "-x"), (1, 1, "+y"), (1, -1, "-y"), (2, 1, "+z"), (2, -1, "-z")):
            if key in skip:
                continue
            o = [0, 0, 0]; o[ax] = sgn
            a1, a2 = [i for i in range(3) if i != ax]
            pts = []
            for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = [0.0, 0.0, 0.0]; v[ax] = sgn * half[ax]; v[a1] = s1 * half[a1]; v[a2] = s2 * half[a2]
                pts.append(add(c, mat_apply(M, tuple(v))))
            out.append(self.poly(pts, mats.get(key, mat), outward=mat_apply(M, tuple(o)), decals=decals.get(key), **kw))
        return out

    def box2(self, p0, p1, mat, **kw):
        c = mul(add(p0, p1), 0.5); h = tuple(abs(p1[i] - p0[i]) / 2 for i in range(3))
        return self.box(c, h, mat, **kw)

    def prism(self, profile, x0, x1, mat, mats=None, cap_mat=None, decals_side=None, edge_mats=None, skip_edges=(), M=I3, t=(0, 0, 0), **kw):
        """Prisme : profil (z, y) (vue de côté) extrudé de x0 à x1. edge_mats[i] : matière de la bande i
        (arête profile[i] -> profile[i+1]). decals_side = {'+x': [...], '-x': [...]}."""
        P = [tuple(map(float, q)) for q in profile]
        ar = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
        if ar < 0:
            P = P[::-1]
            if edge_mats:
                n = len(edge_mats); edge_mats = [edge_mats[(n - 2 - i) % n] for i in range(n)]
        out = []
        decals_side = decals_side or {}
        def T(p): return add(mat_apply(M, p), t)
        for x, key in ((x1, "+x"), (x0, "-x")):
            pts = [T((x, q[1], q[0])) for q in P]
            o = mat_apply(M, (1 if key == "+x" else -1, 0, 0))
            out.append(self.poly(pts, cap_mat or mat, outward=o, decals=decals_side.get(key), **kw))
        n = len(P)
        for i in range(n):
            if i in skip_edges:
                continue
            a, b = P[i], P[(i + 1) % n]
            ds, dt = b[0] - a[0], b[1] - a[1]
            o = mat_apply(M, norm((0.0, -ds, dt)))
            pts = [T((x0, a[1], a[0])), T((x1, a[1], a[0])), T((x1, b[1], b[0])), T((x0, b[1], b[0]))]
            m = (edge_mats[i] if edge_mats and edge_mats[i] else (mats or {}).get(i, mat))
            out.append(self.poly(pts, m, outward=o, **kw))
        return out

    def cyl(self, p0, p1, r, mat, n=8, caps=True, cap_mat=None, strip=True, r1=None, cap_decals=None, phase=0.0, **kw):
        """Cylindre (ou tronc de cône si r1) de p0 à p1. Côtés lissés ; strip=True : une seule bande d'atlas."""
        ax = norm(sub(p1, p0)); r1 = r if r1 is None else r1
        ref = (0.0, 1.0, 0.0) if abs(ax[1]) < 0.9 else (1.0, 0.0, 0.0)
        u = norm(cross(ax, ref)); v = cross(ax, u)
        ring0, ring1, rad = [], [], []
        for i in range(n):
            a = 2 * math.pi * (i + phase) / n
            d = add(mul(u, math.cos(a)), mul(v, math.sin(a)))
            rad.append(d); ring0.append(add(p0, mul(d, r))); ring1.append(add(p1, mul(d, r1)))
        L = math.sqrt(dot(sub(p1, p0), sub(p1, p0)))
        sid = None
        if strip:
            sid = len(self.strips); self.strips.append({"n": n, "L": L, "r": max(r, r1), "mat": mat, "p0": p0, "p1": p1})
        out = []
        for i in range(n):
            j = (i + 1) % n
            pts = [ring0[i], ring0[j], ring1[j], ring1[i]]
            pp = Poly([tuple(float(c) for c in q) for q in pts], mat, None, kind=("strip" if strip else "swatch"),
                      vn=[rad[i], rad[j], rad[j], rad[i]], strip=(sid, i, j) if strip else None, **kw)
            self.polys.append(pp); out.append(pp)
        if caps:
            out.append(self.poly(ring1, cap_mat or mat, outward=ax, decals=cap_decals, **kw))
            out.append(self.poly(ring0, cap_mat or mat, outward=mul(ax, -1), decals=cap_decals, **kw))
        return out

    def ribbon(self, path, width, mat, side=(1.0, 0.0, 0.0), lift=0.02, inside=None, **kw):
        """Sangle, chaîne ou corde : bande de largeur width le long de path (points 3D). La face regarde à
        l'opposé du point inside (centre de la charge)."""
        out = []
        for k in range(len(path) - 1):
            a, b = path[k], path[k + 1]
            d = norm(sub(b, a)); s = norm(side)
            nrm = norm(cross(d, s))
            if inside is not None and dot(nrm, sub(mul(add(a, b), 0.5), inside)) < 0:
                nrm = mul(nrm, -1)
            a2 = add(a, mul(nrm, lift)); b2 = add(b, mul(nrm, lift))
            pts = [add(a2, mul(s, -width / 2)), add(a2, mul(s, width / 2)), add(b2, mul(s, width / 2)), add(b2, mul(s, -width / 2))]
            out.append(self.poly(pts, mat, outward=nrm, kind="swatch" if width < 0.045 else "atlas", **kw))
        return out

    def transformed_tris(self, M=I3, t=(0, 0, 0)):
        """Triangles pour le rendu : liste de (P[3], N[3], UV[3])."""
        out = []
        for p in self.polys:
            tri_ids = triangulate(p)
            pts = [add(mat_apply(M, q), t) for q in p.pts]
            if p.vn:
                nn = [mat_apply(M, q) for q in p.vn]
            else:
                nn = [mat_apply(M, p.n)] * len(p.pts)
            for a, b, c in tri_ids:
                out.append(((pts[a], pts[b], pts[c]), (nn[a], nn[b], nn[c]), (p.uv[a], p.uv[b], p.uv[c])))
        return out

    def ntris(self):
        return sum(len(p.pts) - 2 for p in self.polys)


def triangulate(p):
    n = len(p.pts)
    if n == 3:
        return [(0, 1, 2)]
    if n == 4 or convex(p):
        return [(0, i, i + 1) for i in range(1, n - 1)]
    eu = norm(cross((0, 1, 0), p.n)) if abs(p.n[1]) < 0.9 else norm(cross((0, 0, 1), p.n))
    ev = cross(p.n, eu)
    pts2 = [(dot(q, eu), dot(q, ev)) for q in p.pts]
    return ear_clip(pts2)


def convex(p):
    n = len(p.pts); s = None
    for i in range(n):
        a, b, c = p.pts[i - 1], p.pts[i], p.pts[(i + 1) % n]
        d = dot(cross(sub(b, a), sub(c, b)), p.n)
        if abs(d) < 1e-12:
            continue
        if s is None:
            s = d > 0
        elif s != (d > 0):
            return False
    return True


def ear_clip(pts):
    n = len(pts); idx = list(range(n))
    ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if ar < 0:
        idx.reverse()
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def inside(q, a, b, c): return cr(a, b, q) >= -1e-12 and cr(b, c, q) >= -1e-12 and cr(c, a, q) >= -1e-12
    tris = []; guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1; m = len(idx); done = False
        for i in range(m):
            ia, ib, ic = idx[i - 1], idx[i], idx[(i + 1) % m]
            a, b, c = pts[ia], pts[ib], pts[ic]
            if cr(a, b, c) <= 1e-12:
                continue
            if any(inside(pts[j], a, b, c) for j in idx if j not in (ia, ib, ic)):
                continue
            tris.append((ia, ib, ic)); idx.pop(i); done = True; break
        if not done:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    # garde l'orientation d'origine
    if ar < 0:
        tris = [(a, c, b) for a, b, c in tris]
    return tris

# ------------------------------------------------------------------ atlas
PAD = 2

def frame_of(p):
    n = p.n
    if abs(n[1]) < 0.75:
        eu = norm(cross((0.0, 1.0, 0.0), n))
    else:
        eu = norm(cross((0.0, 0.0, 1.0), n)) if n[1] > 0 else norm(cross((0.0, 0.0, -1.0), n))
    ev = cross(eu, n)
    return eu, ev


def pack(builders, size, dens, swatch_px=6, min_px=4):
    """Range toutes les faces des builders dans un atlas size x size à dens px/case. Renvoie la liste des
    zones peintes (pour paint) ; lève ValueError si ça ne tient pas."""
    items = []
    swatches = {}
    for B in builders:
        for si, s in enumerate(B.strips):
            w = max(min_px, int(math.ceil(2 * math.pi * s["r"] * dens))); h = max(min_px, int(math.ceil(s["L"] * dens)))
            if w * h < 40:
                s["swatch"] = True; swatches.setdefault(s["mat"], None)
            else:
                items.append(("strip", B, si, w, h))
        for p in B.polys:
            if p.kind == "strip":
                continue
            p.eu, p.ev = frame_of(p)
            us = [dot(q, p.eu) for q in p.pts]; vs = [dot(q, p.ev) for q in p.pts]
            p.o = add(add(mul(p.eu, min(us)), mul(p.ev, min(vs))), mul(p.n, dot(p.pts[0], p.n)))
            u0, v0 = min(us), min(vs)
            p.w = max(us) - u0; p.h = max(vs) - v0
            wpx, hpx = int(math.ceil(p.w * dens)), int(math.ceil(p.h * dens))
            if p.n[1] < -0.7 and p.mat not in ("toile",):
                p.mat = "dessous"
            if p.kind == "swatch" or p.n[1] < -0.7 or wpx < min_px or hpx < min_px or wpx * hpx < 30:
                p.kind = "swatch"; swatches.setdefault(p.mat, None)
            else:
                p.rot = hpx > wpx
                items.append(("poly", B, p, hpx, wpx) if p.rot else ("poly", B, p, wpx, hpx))
    for B in builders:
        for p in B.polys:
            if p.kind == "strip" and B.strips[p.strip[0]].get("swatch"):
                p.kind = "swatch"; p.eu, p.ev = frame_of(p); p.o = (0, 0, 0); p.w = p.h = 0
    # pastilles
    rects = []
    x = y = 0; rowh = 0
    sw = swatch_px + 2 * PAD
    for m in sorted(swatches):
        if x + sw > size:
            x = 0; y += sw
        swatches[m] = (x, y, sw, sw); x += sw
    y += sw; x = 0
    items.sort(key=lambda it: (-(it[4] + 2 * PAD), -(it[3])))
    for it in items:
        w, h = it[3] + 2 * PAD, it[4] + 2 * PAD
        if x + w > size:
            x = 0; y += rowh; rowh = 0
        if y + h > size or w > size:
            raise ValueError("atlas plein")
        rects.append((it, (x, y, w, h)))
        x += w; rowh = max(rowh, h)
    used = y + rowh
    zones = []
    for m, r in swatches.items():
        zones.append({"kind": "swatch", "mat": m, "rect": r})
    for B in builders:
        for p in B.polys:
            if p.kind == "swatch":
                rx_, ry_, w, h = swatches[p.mat]
                p.uv = [((rx_ + w / 2) / size, (ry_ + h / 2) / size)] * len(p.pts)
    for it, r in rects:
        kind = it[0]; X, Y, W, H = r
        if kind == "poly":
            p = it[2]; p.rect = r
            p.uv = []
            for q in p.pts:
                lu = dot(q, p.eu) - dot(p.o, p.eu); lv = dot(q, p.ev) - dot(p.o, p.ev)
                if p.rot:
                    lu, lv = lv, lu
                p.uv.append(((X + PAD + lu * dens) / size, (Y + PAD + lv * dens) / size))
            zones.append({"kind": "poly", "poly": p, "rect": r})
        else:
            B, si = it[1], it[2]; s = B.strips[si]; s["rect"] = r
            for p in B.polys:
                if p.kind == "strip" and p.strip[0] == si:
                    _, i, j = p.strip
                    n = s["n"]
                    ui, uj = i / n, (i + 1) / n
                    def U(f): return (X + PAD + f * (W - 2 * PAD)) / size
                    v0, v1 = (Y + PAD) / size, (Y + H - PAD) / size
                    base = [(U(ui), v0), (U(uj), v0), (U(uj), v1), (U(ui), v1)]
                    p.uv = base
            zones.append({"kind": "strip", "strip": s, "rect": r})
    return zones, used


# ------------------------------------------------------------------ peinture
PAL = {
    "od": (96, 102, 72), "od2": (58, 61, 48), "noir": (42, 41, 38), "pneu": (44, 43, 40), "flanc": (44, 43, 40),
    "acier": (112, 110, 104), "acier2": (72, 71, 68), "bois": (120, 94, 66), "vitre": (78, 86, 88),
    "toile": (112, 112, 84), "phare": (150, 148, 134), "rouge": (116, 46, 38), "ambre": (150, 112, 54),
    "jaune": (170, 146, 74), "sangle": (124, 114, 80), "chaine": (84, 82, 78), "blanc": (190, 186, 170),
    "boue": (98, 84, 63), "tole": (96, 98, 92), "graisse": (46, 44, 40), "dessous": (34, 34, 31),
    "cale": (106, 82, 56), "rouille": (112, 72, 48),
}
PAINTED = {"od", "od2", "camo", "jaune", "tole"}


class Style:
    def __init__(self, base="od", camo=False, dirt=0.6, rust=0.25, wear=1.0, dust_top=0.12, od=None, seed=1, tan=0.0):
        self.base, self.camo, self.dirt, self.rust, self.wear, self.dust_top, self.seed = base, camo, dirt, rust, wear, dust_top, seed
        self.od = od or (96, 102, 72); self.tan = tan


CAMO = [(84, 94, 60), (98, 80, 56), (48, 48, 42), (112, 108, 80)]


def base_color(mat, P, st):
    if mat == "od":
        if st.camo:
            n1 = fbm3((P[0] * 1.05 + 3.1, P[1] * 1.05, P[2] * 0.95), seed=st.seed + 5)
            n2 = fbm3((P[0] * 1.3, P[1] * 1.3 + 7.0, P[2] * 1.2), seed=st.seed + 9)
            c = CAMO[0]
            c = mix(c, CAMO[1], smooth(0.45, 0.52, n1))
            c = mix(c, CAMO[2], smooth(0.56, 0.62, n2) * 0.92)
            return c
        c = st.od
        if st.tan:
            c = mix(c, (128, 116, 84), st.tan * fbm3(mul(P, 0.7), seed=st.seed + 3))
        return c
    return PAL.get(mat, (128, 0, 128))


def edge_dist(lu, lv, w, h):
    return min(lu, w - lu, lv, h - lv)


def paint_px(mat, P, n, lu, lv, w, h, dpx, st, z, decals, dirt_k=1.0, wear_k=1.0, px=0, py=0):
    """Couleur d'un texel. P : point 3D (cases), n : normale, (lu, lv) : coordonnées locales (cases, v vers le bas),
    (w, h) : taille de la face, dpx : px par case."""
    c = base_color(mat, P, st)
    vertical = abs(n[1]) < 0.6
    up = n[1] > 0.6
    # --- matières à motif
    if mat == "bois":
        plank = 0.22
        k = (lu / plank) if abs(n[1]) > 0.6 else (lv / plank)
        i = math.floor(k); f = k - i
        c = shade(c, 0.88 + 0.22 * h3(i, 3, 7, st.seed))
        c = mix(c, (150, 122, 88), 0.18 * fbm3((lu * 9, lv * 0.7 + i * 3.3, 0), seed=11))
        if f < 0.06 or f > 0.97:
            c = shade(c, 0.55)
        c = mix(c, (70, 60, 48), 0.35 * smooth(0.55, 0.8, fbm3((lu * 1.3, lv * 1.3, 5), seed=12)))
    elif mat == "tole":
        a = (lu * 14 + lv * 14) % 1.0; b = (lu * 14 - lv * 14) % 1.0
        if (abs(a - 0.5) < 0.09 and abs(b - 0.25) < 0.22) or (abs(b - 0.5) < 0.09 and abs(a - 0.75) < 0.22):
            c = shade(c, 1.18)
    elif mat == "pneu":
        # bande de roulement : chevrons
        a = (lu * 10.0 + abs(lv - h / 2) * 7.0) % 1.0
        if a < 0.42:
            c = shade(c, 0.62)
        if lv < 0.025 or lv > h - 0.025:
            c = shade(c, 0.8)
    elif mat == "vitre":
        t = clamp01(lv / max(h, 1e-6))
        c = mix((140, 148, 152), (84, 92, 98), t)
        d = (lu - lv * 0.9) / max(w, 1e-6)
        if 0.18 < d % 1.0 < 0.30:
            c = mix(c, (168, 172, 170), 0.5)
        e = edge_dist(lu, lv, w, h)
        if e < 0.035:
            c = (40, 40, 37)
        elif e < 0.08:
            c = mix(c, (80, 76, 66), 0.4 * (1 - e / 0.08))
    elif mat == "toile":
        f = math.sin(lu * 9.0 + 2.0 * fbm3((lu, lv, 1), seed=7)) * 0.5 + 0.5
        c = shade(c, 0.9 + 0.12 * f)
        c = mix(c, (88, 86, 66), 0.3 * smooth(0.5, 0.8, fbm3((lu * 2, lv * 2, 3), seed=8)))
    elif mat == "chaine":
        k = (lv * 14.0) % 1.0
        c = shade(c, 1.15 if 0.2 < k < 0.45 else 0.7)
    elif mat == "sangle":
        if lu % 0.06 < 0.006:
            c = shade(c, 0.85)
    # --- décors
    for d in decals:
        c = decal(d, c, lu, lv, w, h, dpx, st)
    # --- lumière peinte, usure, crasse
    if vertical:
        c = shade(c, 0.88 + 0.12 * smooth(0.1, 2.2, P[1]))
    elif up:
        c = shade(c, 1.08)
    else:
        c = shade(c, 0.78)
    blot = fbm3((P[0] * 2.3, P[1] * 2.3, P[2] * 2.3), seed=st.seed + 21)
    c = shade(c, 0.84 + 0.32 * blot)
    painted = mat in PAINTED or mat == "od"
    e = edge_dist(lu, lv, w, h) * dpx
    if painted and wear_k > 0:
        if e < 1.4:
            c = mix(c, (150, 146, 132), 0.5 * st.wear * wear_k)
        elif e < 4.5 and h3(int(P[0] * 40), int(P[1] * 40), int(P[2] * 40), st.seed) > 0.93 - 0.05 * st.wear:
            c = mix(c, (104, 100, 92), 0.6)
        # rayures fines
        if h3(int(lu * 30), int(lv * 6), z, st.seed + 2) > 0.985:
            c = mix(c, (130, 126, 116), 0.4)
    if vertical and mat not in ("vitre",):
        if lv > h - 0.05:
            c = shade(c, 0.70)
        elif lv > h - 0.16:
            c = shade(c, 0.70 + 0.30 * (h - 0.05 - lv) / 0.11)
    # rouille
    if painted and st.rust > 0:
        r = fbm3((P[0] * 3.5, P[1] * 3.5, P[2] * 3.5), seed=st.seed + 33)
        lowk = 1.0 - smooth(0.3, 1.6, P[1])
        if r > 0.70 - 0.12 * st.rust * lowk:
            c = mix(c, PAL["rouille"], min(0.55, (r - 0.62) * 3.0) * st.rust * (0.5 + lowk))
        if vertical and e < 6 and lv > h * 0.5 and h3(int(lu * 50), 1, z, 9) > 0.8:
            c = mix(c, PAL["rouille"], 0.25 * st.rust)
    # boue et poussière
    if st.dirt > 0 and dirt_k > 0 and mat not in ("vitre",):
        if vertical or not up:
            k = smooth(1.05, 0.15, P[1]) * st.dirt * dirt_k
            sp = fbm3((P[0] * 5, P[1] * 1.6, P[2] * 5), seed=st.seed + 41)
            k *= 0.45 + 0.75 * sp
            c = mix(c, PAL["boue"], clamp01(k) * 0.75)
            if h3(int(lu * 60), int(lv * 60), z, 77) > 0.96 - 0.05 * smooth(0.9, 0.2, P[1]):
                c = mix(c, (78, 66, 50), 0.5 * st.dirt)
            # coulures
            if vertical and mat in PAINTED | {"od"}:
                s = fbm3((lu * 12, lv * 0.8, z * 0.37), seed=st.seed + 55)
                if s > 0.68:
                    c = shade(c, 0.93)
        else:
            c = mix(c, (128, 118, 96), st.dust_top * (0.6 + 0.6 * fbm3(mul(P, 1.7), seed=st.seed + 61)) * dirt_k)
    # grain
    g = (h3(px, py, z, 991) - 0.5) * 10.0
    c = (c[0] + g, c[1] + g, c[2] + g * 0.9)
    return c


_TXT = {}


def decal(d, c, lu, lv, w, h, dpx, st):
    k = d[0]
    if k == "seam":                     # joint de tôle : rectangle sombre de 1 px + reflet
        _, u0, v0, u1, v1 = d[:5]
        t = 1.0 / dpx
        inside = u0 - t <= lu <= u1 + t and v0 - t <= lv <= v1 + t
        if inside:
            dd = min(abs(lu - u0), abs(lu - u1), abs(lv - v0), abs(lv - v1))
            if dd < t:
                return shade(c, 0.55)
            if dd < 2 * t and (abs(lv - v0) < 2 * t or abs(lu - u0) < 2 * t):
                return shade(c, 1.12)
        return c
    if k == "hline":                    # ligne horizontale (pli, nervure)
        _, v, u0, u1 = d[:4]
        if u0 <= lu <= u1 and abs(lv - v) < 1.0 / dpx:
            return shade(c, 0.6)
        if u0 <= lu <= u1 and 0 < lv - v < 2.0 / dpx:
            return shade(c, 1.1)
        return c
    if k == "vline":
        _, u, v0, v1 = d[:4]
        if v0 <= lv <= v1 and abs(lu - u) < 1.0 / dpx:
            return shade(c, 0.6)
        return c
    if k == "grille":                   # calandre : fentes sombres
        _, u0, v0, u1, v1, nb = d[:6]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            f = ((lu - u0) / (u1 - u0) * nb) % 1.0
            e = min(lu - u0, u1 - lu, lv - v0, v1 - lv)
            if e < 1.5 / dpx:
                return shade(c, 0.7)
            return (34, 34, 31) if 0.25 < f < 0.85 else shade(c, 0.9)
        return c
    if k == "hgrille":                  # fentes horizontales
        _, u0, v0, u1, v1, nb = d[:6]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            f = ((lv - v0) / (v1 - v0) * nb) % 1.0
            return (34, 34, 31) if 0.3 < f < 0.8 else shade(c, 0.92)
        return c
    if k == "lamp":                     # phare rond éteint
        _, cu, cv, r, col = d[:5]
        dd = math.hypot(lu - cu, lv - cv)
        if dd < r:
            if dd > r * 0.78:
                return (38, 38, 35)
            g = PAL.get(col, col) if isinstance(col, str) else col
            t = dd / r
            cc = mix(shade(g, 1.08), shade(g, 0.72), t)
            if math.hypot(lu - cu + r * 0.3, lv - cv + r * 0.3) < r * 0.22:
                cc = mix(cc, (180, 176, 160), 0.5)
            return cc
        if dd < r * 1.18:
            return shade(c, 0.7)
        return c
    if k == "rlamp":                    # feu rectangulaire
        _, u0, v0, u1, v1, col = d[:6]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            e = min(lu - u0, u1 - lu, lv - v0, v1 - lv)
            if e < 1.2 / dpx:
                return (36, 36, 33)
            g = PAL.get(col, col) if isinstance(col, str) else col
            return mix(shade(g, 1.1), shade(g, 0.8), (lv - v0) / max(v1 - v0, 1e-6))
        return c
    if k == "rect":                     # aplat (plaque, boîte, ombre)
        _, u0, v0, u1, v1, col = d[:6]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            g = PAL.get(col, col) if isinstance(col, str) else col
            if callable(g):
                return g(c)
            e = min(lu - u0, u1 - lu, lv - v0, v1 - lv)
            return shade(g, 0.8) if e < 1.0 / dpx else g
        return c
    if k == "dark":                     # assombrir une zone (creux, ombre peinte)
        _, u0, v0, u1, v1, f = d[:6]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            return shade(c, f)
        return c
    if k == "text":                     # pochoir
        _, s, u0, v0, hh, col = d[:6]
        if not (v0 <= lv <= v0 + hh) or lu < u0:
            return c
        if s not in _TXT:
            _TXT[s] = set(text_pixels(s)[0])
        cell = hh / 7.0
        cx = int((lu - u0) / cell); cy = int((lv - v0) / cell)
        if (cx, cy) in _TXT[s]:
            g = PAL.get(col, col) if isinstance(col, str) else col
            return mix(c, g, 0.82)
        return c
    if k == "stripes":                  # bandes obliques (danger)
        _, u0, v0, u1, v1, c1, c2, per = d[:8]
        if u0 <= lu <= u1 and v0 <= lv <= v1:
            f = ((lu + lv) / per) % 1.0
            g = PAL.get(c1, c1) if f < 0.5 else PAL.get(c2, c2)
            return g
        return c
    if k == "dots":                     # rivets, boulons
        _, u0, v0, u1, v1, step, r = d[:7]
        if u0 - r <= lu <= u1 + r and v0 - r <= lv <= v1 + r:
            gu = u0 + round((lu - u0) / step) * step; gv = v0 + round((lv - v0) / step) * step if v1 > v0 else v0
            if u0 - 1e-6 <= gu <= u1 + 1e-6 and math.hypot(lu - gu, lv - gv) < r:
                return shade(c, 1.22) if (lu - gu + lv - gv) < 0 else shade(c, 0.7)
        return c
    if k == "wheel":                    # flanc de pneu + jante (disque centré sur la face)
        _, rim, hub, col = d[:4]
        R = min(w, h) / 2; dd = math.hypot(lu - w / 2, lv - h / 2) / R
        if dd > 1.0:
            return c
        if dd > rim:
            cc = PAL["flanc"]
            if dd > 0.94:
                cc = shade(cc, 0.75)
            if abs(dd - (rim + 1) / 2) < 0.03:
                cc = shade(cc, 1.25)
            return cc
        g = PAL.get(col, col) if isinstance(col, str) else col
        if dd > rim - 0.07:
            return shade(g, 0.7)
        if dd < hub:
            a = math.atan2(lv - h / 2, lu - w / 2)
            if dd > hub * 0.55 and (a * 8 / (2 * math.pi)) % 1.0 < 0.3:
                return (54, 52, 48)
            return shade(g, 1.05) if dd < hub * 0.5 else shade(g, 0.85)
        # disque : trous et léger relief
        a = math.atan2(lv - h / 2, lu - w / 2)
        if 0.45 < dd < 0.62 and (a * 6 / (2 * math.pi)) % 1.0 < 0.22:
            return (40, 39, 36)
        return shade(g, 0.95 + 0.1 * (1 - dd))
    return c


def paint(zones, size, st, dens):
    img = [[(0, 0, 0)] * size for _ in range(size)]
    for zi, zn in enumerate(zones):
        X, Y, W, H = zn["rect"]
        if zn["kind"] == "swatch":
            mat = zn["mat"]
            for y in range(Y, Y + H):
                for x in range(X, X + W):
                    P = (x * 0.013, 0.35, y * 0.013)
                    img[y][x] = paint_px(mat, P, (0, 1, 0), 0.02, 0.02, 0.04, 0.04, dens, st, zi, [], dirt_k=0.3, wear_k=0, px=x, py=y)
            continue
        if zn["kind"] == "strip":
            s = zn["strip"]; mat = s["mat"]
            p0, p1 = s["p0"], s["p1"]
            for y in range(Y, Y + H):
                fv = clamp01((y - Y - PAD + 0.5) / max(1, H - 2 * PAD))
                P = add(p0, mul(sub(p1, p0), fv))
                for x in range(X, X + W):
                    fu = clamp01((x - X - PAD + 0.5) / max(1, W - 2 * PAD))
                    lu = fu * 2 * math.pi * s["r"]; lv = fv * s["L"]
                    img[y][x] = paint_px(mat, (P[0], P[1] + s["r"] * math.sin(fu * 6.283) * 0.5, P[2]), (1, 0, 0), lu, lv,
                                         2 * math.pi * s["r"], s["L"], dens, st, zi, [], wear_k=0.3, px=x, py=y)
            continue
        p = zn["poly"]
        for y in range(Y, Y + H):
            for x in range(X, X + W):
                a = (x - X - PAD + 0.5) / dens; b = (y - Y - PAD + 0.5) / dens
                lu, lv = (b, a) if p.rot else (a, b)
                luc = min(max(lu, 0.0), p.w); lvc = min(max(lv, 0.0), p.h)
                P = add(p.o, add(mul(p.eu, luc), mul(p.ev, lvc)))
                img[y][x] = paint_px(p.mat, P, p.n, luc, lvc, p.w, p.h, dens, st, zi, p.decals, p.dirt, p.wear, px=x, py=y)
    return [[tuple(max(0, min(255, int(round(v)))) for v in c) for c in row] for row in img]


def write_png(path, img, alpha=False):
    h, w = len(img), len(img[0])
    if alpha:
        raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in img); ct = 6
    else:
        raw = b"".join(b"\x00" + bytes(v for p in row for v in p[:3]) for row in img); ct = 2
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write_x(path, builder, texname):
    sys.path.insert(0, REPO_SOUCOUPE)
    import make_saucer as MS
    V, N, UV, F = [], [], [], []
    for tri in builder.transformed_tris():
        P3, N3, U3 = tri
        b = len(V)
        for i in range(3):
            V.append(P3[i]); N.append(norm(N3[i])); UV.append(U3[i])
        F.append((b, b + 1, b + 2))
    name = os.path.splitext(os.path.basename(path))[0]
    MS.write_x(path, V, F, N, UV, name)
    # nom de texture : celui du véhicule
    txt = open(path).read().replace('"%s.png"' % name, '"%s.png"' % texname)
    open(path, "w").write(txt)
    return len(F)
