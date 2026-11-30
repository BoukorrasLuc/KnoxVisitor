"""Petit moteur de rendu 3D (Python standard) pour comparer les pistolets : lecture .x + texture PNG, maillages de
couleur unie (mannequin maison), caméra orthographique, éclairage de jour sans reflet, sur-échantillonnage.
Repère des armes du jeu : +Y = avant, +Z = bas. Aucun fichier du jeu n'est lu ici."""
import math, re, struct, zlib


# ---------------------------------------------------------------- fichiers
def parse_x(path):
    txt = open(path, encoding="latin-1").read()
    m = None
    for mm in re.finditer(r"\bMesh\s+\w+\s*\{", txt):
        if not txt[max(0, mm.start() - 10):mm.start()].strip().endswith("template"):
            m = mm; break
    body = txt[m.end():]
    num = r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"
    it = iter(re.findall(num, body))
    nv = int(next(it))
    verts = [tuple(float(next(it)) for _ in range(3)) for _ in range(nv)]
    faces = []
    for _ in range(int(next(it))):
        k = int(next(it))
        faces.append(tuple(int(next(it)) for _ in range(k)))
    normals = nfaces = uv = None
    mn = re.search(r"MeshNormals\s*\{", body)
    if mn:
        it = iter(re.findall(num, body[mn.end():]))
        normals = [tuple(float(next(it)) for _ in range(3)) for _ in range(int(next(it)))]
        nfaces = []
        for _ in range(int(next(it))):
            k = int(next(it))
            nfaces.append(tuple(int(next(it)) for _ in range(k)))
    mt = re.search(r"MeshTextureCoords\s*\w*\s*\{", body)
    if mt:
        it = iter(re.findall(num, body[mt.end():]))
        uv = [(float(next(it)), float(next(it))) for _ in range(int(next(it)))]
    return verts, faces, normals, nfaces, uv


def read_png(path):
    d = open(path, "rb").read()
    pos, idat = 8, b""
    while pos < len(d):
        n, t = struct.unpack(">I4s", d[pos:pos + 8])
        c = d[pos + 8:pos + 8 + n]
        if t == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", c)
        elif t == b"IDAT":
            idat += c
        pos += 12 + n
    bpp = {6: 4, 2: 3}[ct]
    raw, stride, prev, rows, p = zlib.decompress(idat), w * bpp, bytearray(w * bpp), [], 0
    for _ in range(h):
        f, line = raw[p], bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append([tuple(line[x * bpp:x * bpp + bpp]) + ((255,) if bpp == 3 else ()) for x in range(w)])
        prev = line
    return rows


def write_png(path, img):
    """img : lignes de pixels RGB ou RGBA."""
    h, w = len(img), len(img[0])
    ch = len(img[0][0])
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in img)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if ch == 4 else 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- matrices
def rot(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {"x": ((1, 0, 0), (0, c, -s), (0, s, c)),
            "y": ((c, 0, s), (0, 1, 0), (-s, 0, c)),
            "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax]


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def apply(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
            m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
            m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2])


def unit(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / l, v[1] / l, v[2] / l) if l else v


# ---------------------------------------------------------------- maillages
class Mesh:
    """Triangles avec, par coin : position, normale, uv. Texture (lignes RGBA) ou couleur unie."""
    def __init__(self, P, N, T, UV=None, tex=None, color=None):
        self.P, self.N, self.T, self.UV, self.tex, self.color = P, N, T, UV, tex, color

    @staticmethod
    def from_x(path, texpath):
        v, f, n, nf, uv = parse_x(path)
        tex = read_png(texpath)
        P, N, T, UV = [], [], [], []
        for fi, face in enumerate(f):
            nface = nf[fi] if nf else face
            for t in range(1, len(face) - 1):
                ids = (face[0], face[t], face[t + 1]); nids = (nface[0], nface[t], nface[t + 1])
                base = len(P)
                for i, j in zip(ids, nids):
                    P.append(v[i]); N.append(n[j]); UV.append(uv[i])
                T.append((base, base + 1, base + 2))
        return Mesh(P, N, T, UV, tex)

    def transformed(self, M, t=(0, 0, 0)):
        P = [tuple(a + b for a, b in zip(apply(M, p), t)) for p in self.P]
        N = [apply(M, n) for n in self.N]
        return Mesh(P, N, self.T, self.UV, self.tex, self.color)


def solid(verts, tris, color, smooth=True):
    """Maillage de couleur unie avec normales calculées (adoucies par sommet si smooth)."""
    acc = [[0.0, 0.0, 0.0] for _ in verts]
    fn = []
    for a, b, c in tris:
        u = [verts[b][i] - verts[a][i] for i in range(3)]
        w = [verts[c][i] - verts[a][i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        fn.append(n)
        for i in (a, b, c):
            for k in range(3):
                acc[i][k] += n[k]
    P, N, T = [], [], []
    for (a, b, c), n in zip(tris, fn):
        base = len(P)
        for i in (a, b, c):
            P.append(verts[i]); N.append(unit(acc[i]) if smooth else unit(n))
        T.append((base, base + 1, base + 2))
    return Mesh(P, N, T, color=color)


# ---------------------------------------------------------------- rendu
DAY = dict(light=(-0.38, -0.72, 0.58), amb=0.56, dif=0.52, tint=(1.0, 0.99, 0.96))


def render(meshes, view, W, H, scale, center, ss=3, light=DAY, back_light=0.10, flat=False):
    """view : matrice qui envoie le repère du monde vers l'écran (x à droite, y vers le bas, profondeur vers l'œil).
    center : point du monde (après view) au centre de l'image ; scale : pixels (finaux) par unité.
    Renvoie une image RGBA W x H (bords adoucis par sur-échantillonnage ss x ss)."""
    SW, SH = W * ss, H * ss
    sc = scale * ss
    cbuf = [None] * (SW * SH)
    zbuf = [-1e30] * (SW * SH)
    L = unit(light["light"]); amb, dif, tint = light["amb"], light["dif"], light["tint"]
    cx, cy, cz = center
    for mesh in meshes:
        tex = mesh.tex
        if tex:
            th, tw = len(tex), len(tex[0])
        sp = []
        for p in mesh.P:
            q = apply(view, p)
            sp.append(((q[0] - cx) * sc + SW / 2, (q[1] - cy) * sc + SH / 2, q[2]))
        shades = []
        for n in mesh.N:
            q = apply(view, n)
            d = q[0] * L[0] + q[1] * L[1] + q[2] * L[2]
            s = amb + dif * max(0.0, d) + back_light * max(0.0, -d) * 0.5
            shades.append(1.0 if flat else min(1.12, s))
        for (i0, i1, i2) in mesh.T:
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = sp[i0], sp[i1], sp[i2]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            ymin = max(0, int(math.ceil(min(y0, y1, y2) - 0.5)))
            ymax = min(SH - 1, int(math.floor(max(y0, y1, y2) - 0.5)))
            if ymin > ymax:
                continue
            xmn = max(0, int(math.ceil(min(x0, x1, x2) - 0.5)))
            xmx = min(SW - 1, int(math.floor(max(x0, x1, x2) - 0.5)))
            if xmn > xmx:
                continue
            # barycentriques affines : w0 = a0 x + b0 y + c0 ; w1 = ...
            a0 = (y1 - y2) / den; b0 = (x2 - x1) / den; c0 = -(a0 * x2 + b0 * y2)
            a1 = (y2 - y0) / den; b1 = (x0 - x2) / den; c1 = -(a1 * x2 + b1 * y2)

            def aff(v0, v1, v2):
                # attribut affine : v = v0 w0 + v1 w1 + v2 (1 - w0 - w1)
                return (a0 * (v0 - v2) + a1 * (v1 - v2), b0 * (v0 - v2) + b1 * (v1 - v2), c0 * (v0 - v2) + c1 * (v1 - v2) + v2)
            za, zb, zc = aff(z0, z1, z2)
            s0, s1, s2 = shades[i0], shades[i1], shades[i2]
            sa, sb, scc = aff(s0, s1, s2)
            if tex:
                u0, v0_ = mesh.UV[i0]; u1, v1_ = mesh.UV[i1]; u2, v2_ = mesh.UV[i2]
                ua, ub, uc = aff(u0, u1, u2)
                va, vb, vc = aff(v0_, v1_, v2_)
            else:
                col = mesh.color
            edges = ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))
            for y in range(ymin, ymax + 1):
                py = y + 0.5
                lo, hi = xmx + 1.0, xmn - 1.0
                for ex0, ey0, ex1, ey1 in edges:
                    if (ey0 <= py < ey1) or (ey1 <= py < ey0):
                        xi = ex0 + (py - ey0) * (ex1 - ex0) / (ey1 - ey0)
                        lo = min(lo, xi); hi = max(hi, xi)
                xs = max(xmn, int(math.ceil(lo - 0.5)))
                xe = min(xmx, int(math.floor(hi - 0.5)))
                if xs > xe:
                    continue
                row = y * SW
                zrow = zb * py + zc; srow = sb * py + scc
                if tex:
                    urow = ub * py + uc; vrow = vb * py + vc
                for x in range(xs, xe + 1):
                    px = x + 0.5
                    z = za * px + zrow
                    k = row + x
                    if z <= zbuf[k]:
                        continue
                    zbuf[k] = z
                    s = sa * px + srow
                    if tex:
                        u = ua * px + urow; v = va * px + vrow
                        c = tex[min(th - 1, max(0, int(v * th)))][min(tw - 1, max(0, int(u * tw)))]
                    else:
                        c = col
                    cbuf[k] = c if flat else (c[0] * s * tint[0], c[1] * s * tint[1], c[2] * s * tint[2])
    if flat:   # pas de réduction : renvoie le tampon brut (None = vide)
        return [cbuf[y * SW:(y + 1) * SW] for y in range(SH)]
    # réduction ss x ss avec couverture
    out = []
    n = ss * ss
    for y in range(H):
        row = []
        for x in range(W):
            r = g = b = 0.0; a = 0
            for j in range(ss):
                base = (y * ss + j) * SW + x * ss
                for i in range(ss):
                    c = cbuf[base + i]
                    if c is not None:
                        r += c[0]; g += c[1]; b += c[2]; a += 1
            if a:
                row.append((min(255, int(r / a)), min(255, int(g / a)), min(255, int(b / a)), int(255 * a / n)))
            else:
                row.append((0, 0, 0, 0))
        out.append(row)
    return out


def bounds(meshes, view):
    pts = [apply(view, p) for m in meshes for p in m.P]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def fit(meshes, view, W, H, fill=0.9):
    x0, x1, y0, y1, _, _ = bounds(meshes, view)
    scale = min(W * fill / max(1e-9, x1 - x0), H * fill / max(1e-9, y1 - y0))
    return scale, ((x0 + x1) / 2, (y0 + y1) / 2, 0.0)


# ---------------------------------------------------------------- vues
SIDE = ((0, 1, 0), (0, 0, 1), (1, 0, 0))     # vu de côté (œil côté +X), avant à droite, bas en bas


def three_quarter():
    return mul(mul(rot("x", 22), rot("y", -35)), SIDE)


def iso_view(azimuth_deg=25.0, elevation_deg=30.0):
    """Caméra du jeu (monde : X est, Y nord, Z haut ; élévation 30 degrés). Le personnage vise +Y :
    azimuth = angle dont la caméra est décalée vers l'avant du personnage."""
    b = math.radians(azimuth_deg); e = math.radians(elevation_deg)
    F = (-math.cos(b), -math.sin(b), 0.0)            # direction horizontale de la caméra
    R = (-math.sin(b), math.cos(b), 0.0)             # droite de l'écran
    up = (F[0] * math.sin(e), F[1] * math.sin(e), math.cos(e))
    eye = (-F[0] * math.cos(e), -F[1] * math.cos(e), math.sin(e))
    return (R, (-up[0], -up[1], -up[2]), eye)


def composite(dst, src, ox, oy):
    """Colle src (RGBA) sur dst (RGB) avec l'alpha."""
    for y, row in enumerate(src):
        yy = oy + y
        if not 0 <= yy < len(dst):
            continue
        d = dst[yy]
        for x, c in enumerate(row):
            a = c[3]
            if a == 0:
                continue
            xx = ox + x
            if 0 <= xx < len(d):
                if a == 255:
                    d[xx] = c[:3]
                else:
                    k = a / 255
                    p = d[xx]
                    d[xx] = (int(p[0] * (1 - k) + c[0] * k), int(p[1] * (1 - k) + c[1] * k), int(p[2] * (1 - k) + c[2] * k))
