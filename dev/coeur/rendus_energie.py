#!/usr/bin/env python3
"""Images de la page de choix de la source d'énergie (Knox Visitor) : rendus maison en Python standard, pas des
captures du jeu.

    python3 -I -B rendus_energie.py rendu <coeur|copie> <N>     -> <kind>_vN.png  (caméra du jeu + mannequin 1,80 m)
    python3 -I -B rendus_energie.py icone <coeur|copie> <N>     -> icone_<kind>_vN.png (32 x 32) et icone_<kind>_vN_x4.png
    python3 -I -B rendus_energie.py apercu                      -> icone_apercu.png (les six icônes, x1 et x4)
    python3 -I -B rendus_energie.py planche                     -> planche_energie.png (tout, côte à côte)
    python3 -I -B rendus_energie.py tout                        -> tout ce qui précède

Les modèles <kind>_vN.x et leurs textures sont faits par make_energie.py (même dossier). Caméra du jeu : du
sud-ouest, 30 degrés vers le bas (comme rendu_soucoupe.py), sol d'herbe quadrillé en cases de 1 m, ombre du soleil.
Les matières lumineuses (cristal, bobine, verre allumé, tubes, néon) sont dessinées sans ombre, avec un halo.
Moteur : tools/ (copie de RetroRayGun/docs/outils/visuels et de crash_v2/soucoupe)."""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rendu3d import Mesh, apply, unit, iso_view, read_png, write_png  # noqa: E402
from scene import figure, ground_color, FILE_TO_WORLD, DAY  # noqa: E402
from toile import Toile  # noqa: E402
import make_energie as ME  # noqa: E402

D = HERE
BG = (40, 42, 50)
TXT = (232, 232, 232)
DIM = (160, 164, 172)
GREEN = (150, 236, 160)
RED = (236, 110, 100)


# ---------------------------------------------------------------- chargement
def load(kind, var, fat=1.0, tex=None, glow=True):
    """tex : autre texture (même dépliage) ; glow=False : aucune matière lumineuse (tout est éclairé par la scène,
    comme un modèle 3D dans le jeu, qui n'émet pas de lumière)."""
    name = f"{kind}_v{var}"
    m = Mesh.from_x(os.path.join(D, name + ".x"), tex or os.path.join(D, "tex_" + name + ".png")).transformed(FILE_TO_WORLD)
    if fat != 1.0:
        m.P = [(x * fat, y * fat, z * fat) for x, y, z in m.P]
    cols = ME.emissive_columns(kind, var) if glow else set()
    m.emis = [int(min(0.999, m.UV[t[0]][0]) * ME.TEX / ME.COLW) in cols for t in m.T]
    return m


def tri_count(kind, var):
    txt = open(os.path.join(D, f"{kind}_v{var}.x"), encoding="latin-1").read()
    import re
    mm = re.search(r"\bMesh\s+\w+\s*\{\s*(\d+);", txt)
    nv = int(mm.group(1))
    return int(txt[mm.end():].split("\n")[nv + 1].strip().rstrip(";"))


# ---------------------------------------------------------------- rendu (scene.render_scene + matières lumineuses)
def raster(sp, tri, SW, SH, fn_px):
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


def render_world(meshes, view, W, H, scale, center, Lw, ss=3, ground=True, shadow=True, cull=True):
    """Renvoie (image RGBA, masque lumineux 0..1). ground : sol d'herbe quadrillé (sinon fond transparent)."""
    SW, SH = W * ss, H * ss
    sc = scale * ss
    cx, cy, _ = center
    cbuf = [None] * (SW * SH)
    zbuf = [-1e30] * (SW * SH)
    ebuf = bytearray(SW * SH)
    recv = bytearray(SW * SH)
    Lv = unit(apply(view, Lw))
    eye = view[2]
    amb, dif, tint = DAY["amb"], DAY["dif"], DAY["tint"]
    allP = []
    for mesh in meshes:
        tex = mesh.tex
        if tex:
            th, tw = len(tex), len(tex[0])
        emis = getattr(mesh, "emis", None)
        sp = []
        for p in mesh.P:
            q = apply(view, p)
            sp.append(((q[0] - cx) * sc + SW / 2, (q[1] - cy) * sc + SH / 2, q[2]))
        shades = []
        for n in mesh.N:
            q = apply(view, n)
            d = q[0] * Lv[0] + q[1] * Lv[1] + q[2] * Lv[2]
            shades.append(min(1.12, amb + dif * max(0.0, d) + 0.05 * max(0.0, -d)))
        for ti, tri in enumerate(mesh.T):
            i0, i1, i2 = tri
            P0, P1, P2 = mesh.P[i0], mesh.P[i1], mesh.P[i2]
            u = (P1[0] - P0[0], P1[1] - P0[1], P1[2] - P0[2]); v = (P2[0] - P0[0], P2[1] - P0[1], P2[2] - P0[2])
            fn = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if cull and fn[0] * eye[0] + fn[1] * eye[1] + fn[2] * eye[2] <= 0:
                continue
            allP.append((P0, P1, P2))
            on_ground = 1 if max(P0[2], P1[2], P2[2]) < 0.03 else 0
            em = 1 if (emis and emis[ti]) else 0
            z0, z1, z2 = sp[i0][2], sp[i1][2], sp[i2][2]
            if em:
                s0 = s1 = s2 = 1.04
            else:
                s0, s1, s2 = shades[i0], shades[i1], shades[i2]
            if tex:
                uv0, uv1, uv2 = mesh.UV[i0], mesh.UV[i1], mesh.UV[i2]
            col = mesh.color

            def px(y, xs, xe, py, C, z0=z0, z1=z1, z2=z2, s0=s0, s1=s1, s2=s2, og=on_ground, em=em):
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
                    ebuf[k] = em
            raster(sp, tri, SW, SH, px)
    shad = bytearray(SW * SH)
    if shadow and ground:
        lz = Lw[2]
        for P0, P1, P2 in allP:
            if max(P0[2], P1[2], P2[2]) < 0.03:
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
            raster(pr, (0, 1, 2), SW, SH, spx)
    r0, r1 = view[0], view[1]
    det = r0[0] * r1[1] - r0[1] * r1[0]
    out, emask = [], []
    n = ss * ss
    for y in range(H):
        row, erow = [], []
        for x in range(W):
            gcol = None
            if ground:
                vx = (x + 0.5 - W / 2) / scale + cx
                vy = (y + 0.5 - H / 2) / scale + cy
                Xg = (vx * r1[1] - vy * r0[1]) / det
                Yg = (r0[0] * vy - r1[0] * vx) / det
                gcol = ground_color(Xg, Yg)
                fx, fy = Xg - math.floor(Xg + 0.5), Yg - math.floor(Yg + 0.5)
                d = min(abs(fx), abs(fy)) * scale
                k = max(0.0, 1.0 - d / 0.9)
                gcol = (gcol[0] * (1 - 0.16 * k), gcol[1] * (1 - 0.16 * k), gcol[2] * (1 - 0.16 * k))
            r = g = b = 0.0; a = 0; e = 0
            for j in range(ss):
                base = (y * ss + j) * SW + x * ss
                for i in range(ss):
                    k = base + i
                    c = cbuf[k]
                    if c is None:
                        if gcol is None:
                            continue
                        c = gcol; rc = True
                    else:
                        rc = recv[k]
                        e += ebuf[k]
                    if rc and shad[k]:
                        c = (c[0] * 0.60, c[1] * 0.62, c[2] * 0.70)
                    r += c[0]; g += c[1]; b += c[2]; a += 1
            if a:
                row.append((min(255, int(r / a)), min(255, int(g / a)), min(255, int(b / a)), int(255 * a / n)))
            else:
                row.append((0, 0, 0, 0))
            erow.append(e / n)
        out.append(row); emask.append(erow)
    return out, emask


def box_blur(m, r, passes=3):
    H, W = len(m), len(m[0])
    for _ in range(passes):
        nm = []
        for row in m:
            acc = 0.0; pre = [0.0]
            for v in row:
                acc += v; pre.append(acc)
            nm.append([(pre[min(W, x + r + 1)] - pre[max(0, x - r)]) / (2 * r + 1) for x in range(W)])
        cols = []
        for x in range(W):
            acc = 0.0; pre = [0.0]
            for y in range(H):
                acc += nm[y][x]; pre.append(acc)
            cols.append([(pre[min(H, y + r + 1)] - pre[max(0, y - r)]) / (2 * r + 1) for y in range(H)])
        m = [[cols[x][y] for x in range(W)] for y in range(H)]
    return m


def add_glow(img, emask, strength, radius):
    """Halo des parties lumineuses (repris de rendus_sabres.py) : flou de leur couleur, ajouté par-dessus."""
    H, W = len(img), len(img[0])
    if not any(v for row in emask for v in row):
        return img
    chans = [box_blur([[img[y][x][c] / 255.0 * emask[y][x] for x in range(W)] for y in range(H)], radius) for c in range(3)]
    a = box_blur(emask, radius)
    out = []
    for y in range(H):
        row = []
        for x in range(W):
            r, g, b, al = img[y][x]
            ga = min(1.0, a[y][x] * strength * 2.2)
            if ga <= 0.002:
                row.append((r, g, b, al)); continue
            gc = [min(255.0, chans[c][y][x] / max(1e-6, a[y][x]) * 255) for c in range(3)]
            fa = al / 255.0
            oa = fa + ga * (1 - fa)
            col = tuple(int(min(255, ((r, g, b)[c] * fa + gc[c] * ga * (1 - fa)) / oa + gc[c] * ga * fa * 0.30)) for c in range(3))
            row.append(col + (int(oa * 255),))
        out.append(row)
    return out


def world_light(view):
    l = unit(DAY["light"])
    r0, r1, r2 = view
    return unit(tuple(l[0] * r0[i] + l[1] * r1[i] + l[2] * r2[i] for i in range(3)))


def bounds2d(meshes, view):
    pts = [apply(view, p) for m in meshes for p in m.P]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


TITLES = {
    ("coeur", "1"): ("L'ORBE", ["SPHERE DE VERRE VERT DANS UNE CAGE DE CUIVRE,", "PIED DE NACRE EN PETITE SOUCOUPE"]),
    ("coeur", "2"): ("LA GOUTTE", ["LE CORPS DU PISTOLET DEBOUT SUR TROIS", "AILETTES, DEUX FENETRES SUR LA BOBINE"]),
    ("coeur", "3"): ("L'ECLAT", ["MORCEAU CASSE DE L'ANNEAU MOTEUR,", "BOBINE DE CUIVRE, CONDUIT VERT ALLUME"]),
    ("copie", "1"): ("LE BOCAL", ["CAISSE ROUGE, BATTERIE DE VOITURE, GROS", "BOCAL DE VERRE DANS UNE CAGE CHROMEE"]),
    ("copie", "2"): ("LA FUSEE", ["BALLON D'EAU CHAUDE EN FUSEE ROUGE, HUBLOT,", "TUBE A VIDE, BATTERIE POSEE A COTE"]),
    ("copie", "3"): ("LE TORE", ["JANTE CHROMEE BOBINEE DE CUIVRE, NEON VERT,", "BATTERIE ET TROIS TUBES A VIDE AU CENTRE"]),
}

SIZES = {
    ("coeur", "1"): "0,48 X 0,48 M, 0,90 M DE HAUT",
    ("coeur", "2"): "0,56 X 0,56 M, 1,03 M DE HAUT",
    ("coeur", "3"): "1,15 X 0,51 M, 0,32 M DE HAUT",
    ("copie", "1"): "0,59 X 0,54 M, 0,79 M DE HAUT",
    ("copie", "2"): "0,81 X 0,71 M, 1,05 M DE HAUT",
    ("copie", "3"): "0,69 X 0,71 M, 0,84 M DE HAUT",
}
ISO_SCALE = 220.0          # pixels par mètre, identique pour les six rendus
MANNEQUIN = (0.78, -0.78)  # au sud-est de l objet : à droite sur l image


def rendu(kind, var, ss=3):
    m = load(kind, var)
    fig = figure(MANNEQUIN, 225.0)
    meshes = [m] + fig
    view = iso_view(225.0, 30.0)
    Lw = world_light(view)
    W, H = 600, 470
    x0, x1, y0, y1 = bounds2d(meshes, view)
    center = ((x0 + x1) / 2, (y0 + y1) / 2 - 0.02, 0.0)
    img, em = render_world(meshes, view, W, H, ISO_SCALE, center, Lw, ss=ss)
    img = add_glow(img, em, 0.55, 7)
    cv = Toile(W, H + 40, BG)
    cv.paste(img, 0, 40)
    title, sub = TITLES[(kind, var)]
    tag = ("COEUR" if kind == "coeur" else "COPIE") + " V" + var
    cv.text(tag + " - " + title, 10, 8, GREEN if kind == "coeur" else RED, 2)
    cv.text("CAMERA DU JEU (SUD-OUEST, 30 DEG) - CASES DE 1 M - MANNEQUIN 1,80 M - %d TRIANGLES" % tri_count(kind, var),
            10, 27, DIM)
    out = os.path.join(D, f"{kind}_v{var}.png")
    cv.save(out)
    print(out)


# ---------------------------------------------------------------- icônes 32 x 32
OUTLINE = (34, 36, 46, 255)


def icon_img(kind, var, size=32, k=4, fill=0.92, tex=None, glow=True, outline=None, gain=1.0, hg=0.0):
    """tex, glow : voir load() ; outline : couleur du contour de 1 px (OUTLINE par défaut) ; gain : éclaircit tout ;
    hg : lumière peinte venant du haut à gauche (+hg en haut à gauche, -hg en bas à droite), comme les icônes du jeu."""
    m = load(kind, var, tex=tex, glow=glow)
    outline = outline or OUTLINE
    view = iso_view(225.0, 32.0)
    Lw = world_light(view)
    S = size * k
    x0, x1, y0, y1 = bounds2d([m], view)
    span = max(x1 - x0, y1 - y0)
    scale = S * fill / span
    center = ((x0 + x1) / 2, (y0 + y1) / 2, 0.0)
    a, em = render_world([m], view, S, S, scale, center, Lw, ss=1, ground=False, shadow=False)
    # réduction pondérée par l'opacité, seuil d'alpha (comme make_assets.py du pistolet et du sabre)
    small, mask = [], []
    for y in range(size):
        row, mrow = [], []
        for x in range(size):
            acc = [0, 0, 0]; al = 0; e = 0.0
            for j in range(k):
                for i in range(k):
                    p = a[y * k + j][x * k + i]
                    e += em[y * k + j][x * k + i]
                    if p[3]:
                        al += p[3]
                        for c in range(3):
                            acc[c] += p[c] * p[3]
            if al == 0 or al // (k * k) <= 90:
                row.append((0, 0, 0, 0))
            else:
                c = [acc[q] // al for q in range(3)]
                # contraste un peu renforcé (lisible en 32 px)
                c = [max(0, min(255, int((v - 128) * 1.12 + 132))) for v in c]
                if gain != 1.0 or hg:
                    f = gain * (1.0 + hg * (1.0 - (x + y) / (size - 1.0)))
                    c = [max(0, min(255, int(v * f))) for v in c]
                row.append(tuple(c) + (255,))
            mrow.append(e / (k * k))
        small.append(row); mask.append(mrow)
    out = [row[:] for row in small]
    for y in range(size):
        for x in range(size):
            if small[y][x][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < size and 0 <= yy < size and small[yy][xx][3] == 255:
                        out[y][x] = outline
                        break
    # petit halo vert autour des parties lumineuses (sur le fond seulement)
    em_px = [(x, y) for y in range(size) for x in range(size) if mask[y][x] > 0.35 and small[y][x][3]]
    if em_px:
        gcol = tuple(sum(small[y][x][c] for x, y in em_px) // len(em_px) for c in range(3))
        for y in range(size):
            for x in range(size):
                if out[y][x][3]:
                    continue
                d = min(math.hypot(x - ex, y - ey) for ex, ey in em_px)
                if d <= 2.2:
                    out[y][x] = gcol + (int(200 * (1 - d / 2.8) ** 1.5),)
    return out


def icone(kind, var):
    img = icon_img(kind, var)
    p1 = os.path.join(D, f"icone_{kind}_v{var}.png")
    write_png(p1, img)
    big = [[img[y // 4][x // 4] for x in range(128)] for y in range(128)]
    p4 = os.path.join(D, f"icone_{kind}_v{var}_x4.png")
    write_png(p4, big)
    print(p1, p4)


def apercu_icones():
    """icone_apercu.png : les six icônes côte à côte, en taille réelle puis x4, sur un fond d'inventaire."""
    cv = Toile(6 * 150 + 10, 200, (60, 62, 72))
    for i, (k, v) in enumerate((k, v) for k in ("coeur", "copie") for v in ("1", "2", "3")):
        ic = read_png(os.path.join(D, f"icone_{k}_v{v}.png"))
        cv.paste(ic, 10 + i * 150, 10)
        cv.paste(ic, 10 + i * 150, 50, 4)
    out = os.path.join(D, "icone_apercu.png")
    cv.save(out)
    print(out)


# ---------------------------------------------------------------- planche
def planche():
    cards = [(k, v) for k in ("coeur", "copie") for v in ("1", "2", "3")]
    CW, CH = 600, 510
    M, GAP = 24, 16
    W = M * 2 + CW * 3 + GAP * 2
    top = 92
    H = top + 2 * (CH + 150 + 30) + 4
    cv = Toile(W, H, BG)
    cv.text("SOURCE D'ENERGIE - KNOX VISITOR : TROIS VERSIONS DU COEUR D'ORIGINE, TROIS VERSIONS DE LA COPIE HUMAINE", M, 18, TXT, 3)
    cv.text("RENDUS MAISON EN PYTHON (PAS DES CAPTURES DU JEU). CAMERA DU JEU (SUD-OUEST, 30 DEG), CASES DE 1 M, MANNEQUIN DE "
            "1,80 M, MEME ECHELLE PARTOUT. PARTIES LUMINEUSES SANS OMBRE, AVEC UN HALO.", M, 50, DIM)
    cv.text("SOUS CHAQUE RENDU : L'ICONE 32 X 32 (TAILLE REELLE ET X4) ET LA TEXTURE 256 X 256 (REDUITE). AUCUN DESSIN REPRIS "
            "D'UNE MARQUE, D'UN FILM OU D'UN JEU.", M, 64, DIM)
    y = top
    for row in range(2):
        kind = "coeur" if row == 0 else "copie"
        label = ("LE COEUR DU VISITEUR (ORIGINAL EXTRATERRESTRE, AU CRASH) - NACRE, VERRE VERT, CUIVRE" if row == 0 else
                 "LA COPIE HUMAINE (NOUVEAU MOD) - ROUGE ET CHROME, PIECES DE RECUPERATION")
        cv.text(label, M, y, GREEN if row == 0 else RED, 2)
        y += 28
        for i, (k, v) in enumerate(c for c in cards if c[0] == kind):
            x = M + i * (CW + GAP)
            r = read_png(os.path.join(D, f"{k}_v{v}.png"))
            cv.paste(r, x, y)
            yy = y + len(r) + 8
            cv.rect(x, yy, CW, 132, (48, 50, 60))
            ic = read_png(os.path.join(D, f"icone_{k}_v{v}.png"))
            cv.rect(x + 10, yy + 10, 52, 52, (70, 74, 86))
            cv.paste(ic, x + 20, yy + 20)
            cv.rect(x + 72, yy + 2, 128, 128, (70, 74, 86))
            cv.paste(ic, x + 72, yy + 2, 4)
            tex = read_png(os.path.join(D, f"tex_{k}_v{v}.png"))
            cv.paste([rw[::2] for rw in tex[::2]], x + 212, yy + 2)
            title, sub = TITLES[(k, v)]
            cv.text("ICONE X1", x + 12, yy + 70, DIM)
            cv.text("X4", x + 76, yy + 6, DIM)
            tx = x + 350
            cv.text(("COEUR" if k == "coeur" else "COPIE") + " V" + v, tx, yy + 8, GREEN if k == "coeur" else RED, 2)
            cv.text(title, tx, yy + 30, TXT, 2)
            import textwrap
            for j, s in enumerate(textwrap.wrap(" ".join(sub), 40)[:3]):
                cv.text(s, tx, yy + 52 + 11 * j, DIM)
            cv.text("%d TRIANGLES, TEXTURE 256 X 256" % tri_count(k, v), tx, yy + 90, TXT)
            cv.text(SIZES[(k, v)], tx, yy + 104, TXT)
        y += CH + 150 + 22
    out = os.path.join(D, "planche_energie.png")
    cv.save(out)
    print(out, W, H)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "rendu":
        rendu(a[1], a[2])
    elif a[0] == "icone":
        icone(a[1], a[2])
    elif a[0] == "planche":
        planche()
    elif a[0] == "apercu":
        apercu_icones()
    elif a[0] == "tout":
        for k in ("coeur", "copie"):
            for v in ("1", "2", "3"):
                rendu(k, v); icone(k, v)
        apercu_icones()
        planche()
