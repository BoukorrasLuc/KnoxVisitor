"""Rendu de scène pour les soucoupes : sol d'herbe calculé (quadrillage de 1 m = 1 case du jeu), ombre portée du
soleil sur le sol, faces arrière cachées (comme dans le jeu), mannequin de 1,80 m. Repris de rendu3d.py (copie)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendu3d import Mesh, apply, unit, iso_view, read_png, write_png
from mannequin import tube, blob

FILE_TO_WORLD = ((1, 0, 0), (0, 0, -1), (0, 1, 0))     # fichier (Y haut, Z sud) -> monde (X est, Y nord, Z haut)
DAY = dict(light=(-0.38, -0.72, 0.58), amb=0.56, dif=0.52, tint=(1.0, 0.99, 0.96))
GRASS_A, GRASS_B = (112, 142, 54), (92, 124, 44)


def load_model(xpath, png):
    return Mesh.from_x(xpath, png).transformed(FILE_TO_WORLD)


def top_view():
    return ((1, 0, 0), (0, -1, 0), (0, 0, 1))


def pz_view():
    return iso_view(225.0, 30.0)


def world_light(view_iso):
    l = unit(DAY["light"])
    r0, r1, r2 = view_iso
    return unit(tuple(l[0] * r0[i] + l[1] * r1[i] + l[2] * r2[i] for i in range(3)))


def figure(pos=(0.0, 0.0), face_deg=225.0, height=1.80):
    """Mannequin debout, bras le long du corps, 1,80 m, tourné vers face_deg (degrés, 0 = est, 90 = nord)."""
    SK, SH, PA, SO, HA = (206, 170, 140), (70, 96, 128), (60, 62, 70), (40, 36, 36), (74, 54, 42)
    k = height / 1.80
    ms = []
    for sx in (-1, 1):
        ms.append(tube([(sx * 0.09, 0.0, 0.86), (sx * 0.10, 0.01, 0.48), (sx * 0.10, -0.01, 0.10)], [0.075, 0.062, 0.05], PA, n=8))
        ms.append(blob((sx * 0.10, 0.04, 0.05), (0.055, 0.11, 0.05), SO, n=8, rings=5))
    ms.append(blob((0.0, 0.0, 0.92), (0.19, 0.12, 0.12), PA, n=10, rings=6))
    ms.append(tube([(0.0, 0.0, 0.92), (0.0, 0.0, 1.14), (0.0, 0.0, 1.36)], [0.17, 0.18, 0.19], SH, n=10, ref=(1, 0, 0), squash=0.62))
    ms.append(blob((0.0, 0.0, 1.40), (0.22, 0.12, 0.08), SH, n=10, rings=6))
    ms.append(tube([(0.0, 0.0, 1.44), (0.0, 0.0, 1.53)], [0.05, 0.048], SK, n=8))
    ms.append(blob((0.0, 0.02, 1.64), (0.10, 0.11, 0.13), SK, n=10, rings=7))
    ms.append(blob((0.0, -0.01, 1.69), (0.106, 0.112, 0.10), HA, n=10, rings=6))
    for sx in (-1, 1):
        ms.append(tube([(sx * 0.215, 0.0, 1.40), (sx * 0.25, 0.0, 1.12), (sx * 0.26, 0.03, 0.86)], [0.06, 0.05, 0.045], SH, n=8))
        ms.append(blob((sx * 0.262, 0.04, 0.80), (0.04, 0.045, 0.06), SK, n=8, rings=5))
    a = math.radians(face_deg - 90.0)       # le mannequin regarde vers +Y à la construction
    c, s = math.cos(a), math.sin(a)
    M = ((c * k, -s * k, 0), (s * k, c * k, 0), (0, 0, k))
    out = []
    for m in ms:
        P = [(c * p[0] * k - s * p[1] * k + pos[0], s * p[0] * k + c * p[1] * k + pos[1], p[2] * k) for p in m.P]
        N = [(c * n[0] - s * n[1], s * n[0] + c * n[1], n[2]) for n in m.N]
        out.append(Mesh(P, N, m.T, None, None, m.color))
    return out


def ground_color(X, Y):
    n = _fbm(X * 0.9, Y * 0.9)
    m = _fbm(X * 3.1 + 40, Y * 3.1)
    c = tuple(GRASS_A[i] + (GRASS_B[i] - GRASS_A[i]) * n for i in range(3))
    k = 0.92 + 0.16 * m
    return (c[0] * k, c[1] * k, c[2] * k)


def _h(ix, iy):
    x = (ix * 374761393 + iy * 668265263) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return ((x ^ (x >> 16)) & 0xffff) / 65535.0


def _vn(x, y):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(ix, iy), _h(ix + 1, iy), _h(ix, iy + 1), _h(ix + 1, iy + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def _fbm(x, y):
    return (_vn(x, y) * 0.57 + _vn(x * 2.1, y * 2.1) * 0.29 + _vn(x * 4.3, y * 4.3) * 0.14)


def render_scene(meshes, view, W, H, scale, center, Lw, ss=3, grid=True, shadow=True, bg=None):
    """meshes : maillages du monde (Z haut). Sol z = 0 calculé (herbe + quadrillage), ombre portée (direction Lw vers
    le soleil) sur le sol et sur les triangles posés au sol. Renvoie une image RGB W x H."""
    SW, SH = W * ss, H * ss
    sc = scale * ss
    cx, cy, _ = center
    cbuf = [None] * (SW * SH)
    zbuf = [-1e30] * (SW * SH)
    recv = bytearray(SW * SH)          # 1 = pixel du sol ou d'un triangle posé au sol (reçoit l'ombre)
    Lv = unit(apply(view, Lw))
    eye = view[2]
    amb, dif, tint = DAY["amb"], DAY["dif"], DAY["tint"]
    allP = []

    def raster(sp, tri, fn_px):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = sp[tri[0]], sp[tri[1]], sp[tri[2]]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            return
        ymin = max(0, int(math.ceil(min(y0, y1, y2) - 0.5)))
        ymax = min(SH - 1, int(math.floor(max(y0, y1, y2) - 0.5)))
        xmn = max(0, int(math.ceil(min(x0, x1, x2) - 0.5)))
        xmx = min(SW - 1, int(math.floor(max(x0, x1, x2) - 0.5)))
        if ymin > ymax or xmn > xmx:
            return
        a0 = (y1 - y2) / den; b0 = (x2 - x1) / den; c0 = -(a0 * x2 + b0 * y2)
        a1 = (y2 - y0) / den; b1 = (x0 - x2) / den; c1 = -(a1 * x2 + b1 * y2)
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
            fn_px(y, xs, xe, py, (a0, b0, c0, a1, b1, c1))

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
            d = q[0] * Lv[0] + q[1] * Lv[1] + q[2] * Lv[2]
            shades.append(min(1.12, amb + dif * max(0.0, d) + 0.05 * max(0.0, -d)))
        for tri in mesh.T:
            i0, i1, i2 = tri
            P0, P1, P2 = mesh.P[i0], mesh.P[i1], mesh.P[i2]
            u = (P1[0] - P0[0], P1[1] - P0[1], P1[2] - P0[2]); v = (P2[0] - P0[0], P2[1] - P0[1], P2[2] - P0[2])
            fn = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if fn[0] * eye[0] + fn[1] * eye[1] + fn[2] * eye[2] <= 0:
                continue                                   # face arrière : cachée, comme dans le jeu
            allP.append((P0, P1, P2))
            on_ground = 1 if max(P0[2], P1[2], P2[2]) < 0.06 else 0
            z0, z1, z2 = sp[i0][2], sp[i1][2], sp[i2][2]
            s0, s1, s2 = shades[i0], shades[i1], shades[i2]
            if tex:
                uv0, uv1, uv2 = mesh.UV[i0], mesh.UV[i1], mesh.UV[i2]
            col = mesh.color

            def px(y, xs, xe, py, C, z0=z0, z1=z1, z2=z2, s0=s0, s1=s1, s2=s2, og=on_ground):
                a0, b0, c0, a1, b1, c1 = C

                def aff(v0, v1, v2):
                    return (a0 * (v0 - v2) + a1 * (v1 - v2), b0 * (v0 - v2) + b1 * (v1 - v2), c0 * (v0 - v2) + c1 * (v1 - v2) + v2)
                za, zb, zc = aff(z0, z1, z2)
                sa, sb, scc = aff(s0, s1, s2)
                if tex:
                    ua, ub, uc = aff(uv0[0], uv1[0], uv2[0]); va, vb, vc = aff(uv0[1], uv1[1], uv2[1])
                    urow = ub * py + uc; vrow = vb * py + vc
                zrow = zb * py + zc; srow = sb * py + scc
                row = y * SW
                for x in range(xs, xe + 1):
                    pxx = x + 0.5
                    z = za * pxx + zrow
                    k = row + x
                    if z <= zbuf[k]:
                        continue
                    zbuf[k] = z
                    s = sa * pxx + srow
                    if tex:
                        uu = ua * pxx + urow; vv = va * pxx + vrow
                        c = tex[min(th - 1, max(0, int(vv * th)))][min(tw - 1, max(0, int(uu * tw)))]
                    else:
                        c = col
                    cbuf[k] = (c[0] * s * tint[0], c[1] * s * tint[1], c[2] * s * tint[2])
                    recv[k] = og
            raster(sp, tri, px)
    # ombre portée : triangles projetés sur le sol le long de la lumière
    shad = bytearray(SW * SH)
    if shadow:
        lz = Lw[2]
        for P0, P1, P2 in allP:
            if max(P0[2], P1[2], P2[2]) < 0.06:
                continue
            pr = []
            for p in (P0, P1, P2):
                t = p[2] / lz
                g = (p[0] - Lw[0] * t, p[1] - Lw[1] * t, 0.0)
                q = apply(view, g)
                pr.append(((q[0] - cx) * sc + SW / 2, (q[1] - cy) * sc + SH / 2, 0.0))

            def spx(y, xs, xe, py, C):
                row = y * SW
                for x in range(xs, xe + 1):
                    shad[row + x] = 1
            raster(pr, (0, 1, 2), spx)
    # sol analytique : point du plan z = 0 sous chaque pixel
    r0, r1 = view[0], view[1]
    det = r0[0] * r1[1] - r0[1] * r1[0]
    out = []
    n = ss * ss
    for y in range(H):
        row = []
        for x in range(W):
            vx = (x + 0.5 - W / 2) / scale + cx
            vy = (y + 0.5 - H / 2) / scale + cy
            Xg = (vx * r1[1] - vy * r0[1]) / det
            Yg = (r0[0] * vy - r1[0] * vx) / det
            if bg is not None:
                gcol = bg
            else:
                gcol = ground_color(Xg, Yg)
                if grid:
                    fx, fy = Xg - math.floor(Xg + 0.5), Yg - math.floor(Yg + 0.5)
                    d = min(abs(fx), abs(fy)) * scale
                    k = max(0.0, 1.0 - d / 0.9)
                    gcol = (gcol[0] * (1 - 0.16 * k), gcol[1] * (1 - 0.16 * k), gcol[2] * (1 - 0.16 * k))
            r = g = b = 0.0
            for j in range(ss):
                base = (y * ss + j) * SW + x * ss
                for i in range(ss):
                    k = base + i
                    c = cbuf[k]
                    if c is None:
                        c = gcol; rc = True
                    else:
                        rc = recv[k]
                    if rc and shad[k] and bg is None:
                        c = (c[0] * 0.60, c[1] * 0.62, c[2] * 0.70)
                    r += c[0]; g += c[1]; b += c[2]
            row.append((min(255, int(r / n)), min(255, int(g / n)), min(255, int(b / n))))
        out.append(row)
    return out


def bounds2d(meshes, view):
    pts = [apply(view, p) for m in meshes for p in m.P]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)
