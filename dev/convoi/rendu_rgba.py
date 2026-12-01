"""Rendu RGBA (fond transparent, sans sol ni ombre) à la caméra du jeu : sert aux mesures de pz_style.py.
(Copie de l'outil de la session du 2026-11-30, réduite à la fonction de rendu.) Python standard."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "soucoupe"))
from rendu3d import apply, unit  # noqa: E402
import scene  # noqa: E402


def render_rgba(meshes, view, W, H, scale, center, Lw, ss=3, amb=None, dif=None):
    """Comme scene.render_scene, sans sol : renvoie (W, H, rgba bytearray), alpha = couverture."""
    SW, SH = W * ss, H * ss
    sc = scale * ss
    cx, cy, _ = center
    cbuf = [None] * (SW * SH)
    zbuf = [-1e30] * (SW * SH)
    Lv = unit(apply(view, Lw))
    eye = view[2]
    amb = scene.DAY["amb"] if amb is None else amb
    dif = scene.DAY["dif"] if dif is None else dif
    tint = scene.DAY["tint"]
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
                continue
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = sp[i0], sp[i1], sp[i2]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            ymin = max(0, int(math.ceil(min(y0, y1, y2) - 0.5))); ymax = min(SH - 1, int(math.floor(max(y0, y1, y2) - 0.5)))
            xmn = max(0, int(math.ceil(min(x0, x1, x2) - 0.5))); xmx = min(SW - 1, int(math.floor(max(x0, x1, x2) - 0.5)))
            if ymin > ymax or xmn > xmx:
                continue
            a0 = (y1 - y2) / den; b0 = (x2 - x1) / den; c0 = -(a0 * x2 + b0 * y2)
            a1 = (y2 - y0) / den; b1 = (x0 - x2) / den; c1 = -(a1 * x2 + b1 * y2)

            def aff(v0, v1, v2):
                return (a0 * (v0 - v2) + a1 * (v1 - v2), b0 * (v0 - v2) + b1 * (v1 - v2), c0 * (v0 - v2) + c1 * (v1 - v2) + v2)
            za, zb, zc = aff(z0, z1, z2)
            s0, s1, s2 = shades[i0], shades[i1], shades[i2]
            sa, sb, scc = aff(s0, s1, s2)
            if tex:
                uv0, uv1, uv2 = mesh.UV[i0], mesh.UV[i1], mesh.UV[i2]
                ua, ub, uc = aff(uv0[0], uv1[0], uv2[0]); va, vb, vc = aff(uv0[1], uv1[1], uv2[1])
            col = mesh.color
            edges = ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))
            for y in range(ymin, ymax + 1):
                py = y + 0.5
                lo, hi = xmx + 1.0, xmn - 1.0
                for ex0, ey0, ex1, ey1 in edges:
                    if (ey0 <= py < ey1) or (ey1 <= py < ey0):
                        xi = ex0 + (py - ey0) * (ex1 - ex0) / (ey1 - ey0)
                        lo = min(lo, xi); hi = max(hi, xi)
                xs = max(xmn, int(math.ceil(lo - 0.5))); xe = min(xmx, int(math.floor(hi - 0.5)))
                row = y * SW
                zrow = zb * py + zc; srow = sb * py + scc
                if tex:
                    urow = ub * py + uc; vrow = vb * py + vc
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
                        fu = uu * tw - 0.5; fv = vv * th - 0.5
                        iu = int(fu) if fu > 0 else 0; iv = int(fv) if fv > 0 else 0
                        au = fu - iu if fu > 0 else 0.0; av = fv - iv if fv > 0 else 0.0
                        iu = min(tw - 1, iu); iv = min(th - 1, iv); ju = min(tw - 1, iu + 1); jv = min(th - 1, iv + 1)
                        r0, r1 = tex[iv], tex[jv]
                        c00, c10, c01, c11 = r0[iu], r0[ju], r1[iu], r1[ju]
                        c = tuple((c00[q] * (1 - au) + c10[q] * au) * (1 - av) + (c01[q] * (1 - au) + c11[q] * au) * av for q in range(3))
                    else:
                        c = col
                    cbuf[k] = (c[0] * s * tint[0], c[1] * s * tint[1], c[2] * s * tint[2])
    out = bytearray(W * H * 4)
    n = ss * ss
    for y in range(H):
        for x in range(W):
            r = g = b = 0.0; cnt = 0
            for j in range(ss):
                base = (y * ss + j) * SW + x * ss
                for i in range(ss):
                    c = cbuf[base + i]
                    if c is not None:
                        r += c[0]; g += c[1]; b += c[2]; cnt += 1
            if cnt:
                o = (y * W + x) * 4
                out[o] = min(255, int(r / cnt)); out[o + 1] = min(255, int(g / cnt)); out[o + 2] = min(255, int(b / cnt))
                out[o + 3] = int(255 * cnt / n)
    return W, H, out


