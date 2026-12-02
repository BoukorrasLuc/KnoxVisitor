"""Knox Visitor : vues du camp du crash (0.1.2, finition B « Grillage de Louisville ») tirées du VRAI code du mod.

Même chaîne que zone_apercus.py (zone_dump.lua : KV_SitePlan.lua, P.build, endroit I, taille L, entrée au nord ; cases
posées comme le serveur ; vrais sprites du jeu installé, sans lumière). En plus : les véhicules, le camion du poste
(avec la moitié B) et la soucoupe, qui sont des modèles 3D, sont dessinés en volumes simples (mêmes couleurs que les
rendus de l'étude finition/outils/rendu_camp.py, d'où viennent poly, box et reduce).

0.1.3 : la guérite et le mirador (version A « Barrage de Louisville ») ; les toits et les niveaux du mirador (z = 1 à 3)
sont dessinés niveau par niveau, après le sol, comme le jeu.

Usage : python3 -I -B docs/outils/zone/zone_camp.py <dossier media du mod> <dossier de sortie>
Sorties : zone_entree.png (la porte grande ouverte, le couloir et ses ornières, du convoi au cratère ; réduit 2x),
zone_camp.png (tout le camp et le poste ; réduit 4x) et zone_batiments.png (l'entrée avec la guérite et le mirador,
réduit 2x, puis trois vues au zoom 100 % : la guérite, le mirador, le joueur dans la cabine). Cache des sprites :
KV_SPRITE_CACHE (sinon le dossier temporaire).
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rendu_iso as R  # noqa: E402
import zone_apercus as A  # noqa: E402


def world(plan, u, v):
    """Repère local (u vers l'est, v vers le sud, entrée au sud) -> case du monde (KV_SitePlan.lua, P.rot)."""
    side = plan["side"]
    if side == "N":
        dx, dy = -u, -v
    elif side == "E":
        dx, dy = v, -u
    elif side == "W":
        dx, dy = -v, u
    else:
        dx, dy = u, v
    return plan["cx"] + dx, plan["cy"] + dy


def poly(cv, pts, col):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(cv.h, int(max(ys)) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(cv.w, int(xs[i + 1]) + 1)):
                k = (y * cv.w + x) * 3
                cv.px[k:k + 3] = bytes(col)


def box(cv, ox, oy, x0, y0, x1, y1, hpx, col):
    """Volume iso sur les cases x0..x1, y0..y1 (incluses), haut de hpx pixels."""
    def s(x, y):
        return (x - y) * 32 + ox + 32, (x + y) * 16 + oy
    a, b, c, d = s(x0, y0), s(x1 + 1, y0), s(x1 + 1, y1 + 1), s(x0, y1 + 1)

    def up(p):
        return p[0], p[1] - hpx
    dark = tuple(int(v * 0.62) for v in col)
    mid = tuple(int(v * 0.8) for v in col)
    poly(cv, [d, c, up(c), up(d)], dark)
    poly(cv, [c, b, up(b), up(c)], mid)
    poly(cv, [up(a), up(b), up(c), up(d)], col)


def reduce(cv, k):
    w2, h2 = cv.w // k, cv.h // k
    out = R.Canvas(w2, h2)
    src, w = cv.px, cv.w
    for y in range(h2):
        for x in range(w2):
            r = g = b = 0
            for j in range(k):
                base = ((y * k + j) * w + x * k) * 3
                for i in range(k):
                    q = base + i * 3
                    r += src[q]; g += src[q + 1]; b += src[q + 2]
            n = k * k
            o = (y * w2 + x) * 3
            out.px[o] = r // n; out.px[o + 1] = g // n; out.px[o + 2] = b // n
    return out


def draw(plan, region, view, top=3):
    """Sols, puis objets et volumes dans l'ordre de dessin du jeu (x + y, puis x), puis les niveaux 1 à top (toits,
    mirador), chacun ses sols d'abord. top = 2 : le joueur dans la cabine du mirador (le jeu cache le toit)."""
    cells = A.cells_for(plan, region, top=top)
    sx0, sy0, sx1, sy1 = view
    cv = R.Canvas(sx1 - sx0, sy1 - sy0, (28, 30, 26))
    ox, oy = -sx0, -sy0
    keys = sorted(cells, key=lambda p: (p[0] + p[1], p[0]))
    for p in keys:
        X, Y = R.screen(p[0], p[1], ox, oy)
        for n in cells[p]["floor"]:
            cv.blend(n, X, Y, 64)
    vols = []
    for (vx, vy, d, script) in plan.get("V", []):
        if (vx, vy) not in region:
            continue
        col = (70, 66, 60) if "Burnt" in script else (96, 104, 70)
        if d in ("N", "S"):
            bx0, by0, bx1, by1 = vx, vy - 2, vx + 1, vy + 2
        else:
            bx0, by0, bx1, by1 = vx - 2, vy, vx + 2, vy + 1
        vols.append(((bx1 + by1, bx1), (bx0, by0, bx1, by1, 44, col)))
    for q in plan.get("S", set()) & region:
        vols.append(((q[0] + q[1], q[0]), (q[0], q[1], q[0], q[1], 40, (112, 110, 92))))
    for q in plan.get("K", set()) & region:
        vols.append(((q[0] + q[1], q[0]), (q[0], q[1], q[0], q[1], 70, (88, 96, 66))))
    vols.sort(key=lambda v: v[0])
    j = 0
    for p in keys:
        while j < len(vols) and vols[j][0] <= (p[0] + p[1], p[0]):
            box(cv, ox, oy, *vols[j][1])
            j += 1
        X, Y = R.screen(p[0], p[1], ox, oy)
        for n in cells[p]["objs"]:
            cv.blend(n, X, Y, 0)
    while j < len(vols):
        box(cv, ox, oy, *vols[j][1])
        j += 1
    for z in (1, 2, 3):
        for key in ("z%df" % z, "z%d" % z):
            for p in keys:
                X, Y = R.screen(p[0], p[1], ox, oy, z)
                for n in cells[p].get(key, []):
                    cv.blend(n, X, Y, 0)
    return cv


def label(cv, text, x0, y0, x1, y1, h, view, f=1):
    """Étiquette au-dessus du milieu des cases x0..x1, y0..y1 (h pixels plus haut), toile réduite f fois."""
    X = (((x0 + x1 + 1) / 2 - (y0 + y1 + 1) / 2) * 32 + 32 - view[0]) / f
    Y = (((x0 + x1 + 1) / 2 + (y0 + y1 + 1) / 2) * 16 - h - 18 - view[1]) / f
    w = len(text) * 12
    x, y = int(X - w / 2), int(Y)
    cv.rect(x - 4, y - 3, x + w + 4, y + 17, (24, 24, 22))
    cv.text(text, x, y, c=(232, 214, 120), k=2, shadow=False)


def paste(dst, src, x, y):
    for yy in range(src.h):
        if 0 <= y + yy < dst.h:
            w = min(src.w, dst.w - x)
            dst.px[((y + yy) * dst.w + x) * 3:((y + yy) * dst.w + x + w) * 3] = src.px[yy * src.w * 3:(yy * src.w + w) * 3]


def around(x0, y0, x1, y1, w, h, up=0):
    """Région et cadre écran (w x h pixels, zoom 100 %) centrés sur les cases x0..x1, y0..y1."""
    cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
    sx, sy = int((cx - cy) * 32 + 32), int((cx + cy) * 16)
    region = {(x, y) for x in range(x0 - 9, x1 + 10) for y in range(y0 - 9, y1 + 10)}
    return region, (sx - w // 2, sy - h // 2 - up, sx + w // 2, sy + h // 2 - up)


def batiments(plan, out):
    """L'entrée du site L avec la guérite et le mirador (réduit 2x), puis la guérite, le mirador, et le joueur dans la
    cabine, au zoom 100 %."""
    region, view = frame(plan, -12, 21, 0, 31, top=260)
    big = reduce(draw(plan, region, view), 2)
    gx, gy, gw, gh = plan["guard"]
    tx, ty = plan["tower"]
    label(big, "GUERITE", gx, gy, gx + gw - 1, gy + gh - 1, 120, view, 2)
    label(big, "MIRADOR", tx, ty, tx + 4, ty + 4, 3 * 96 + 70, view, 2)
    pw, ph = 400, 470
    reg, v = around(gx, gy, gx + gw - 1, gy + gh - 1, pw, ph, 60)
    d1 = draw(plan, reg, v)
    reg, v = around(tx, ty, tx + 4, ty + 5, pw, ph, 150)
    d2 = draw(plan, reg, v)
    d3 = draw(plan, reg, v, top=2)
    gap, head = 12, 34
    w = max(big.w, 3 * pw + 2 * gap)
    cv = R.Canvas(w, head + big.h + 26 + ph + 26, (28, 28, 28))
    paste(cv, big, 0, head)
    y = head + big.h + 26
    for i, (d, t) in enumerate(((d1, "GUERITE (ZOOM 100 %)"), (d2, "MIRADOR"), (d3, "JOUEUR DANS LA CABINE : TOIT CACHE (Z = 2)"))):
        paste(cv, d, i * (pw + gap), y)
        cv.text(t, i * (pw + gap) + 8, y - 20, k=1)
    title(cv, "GUERITE ET MIRADOR (0.1.3, A BARRAGE DE LOUISVILLE) - SITE L, ENDROIT I - CODE DU MOD", k=1)
    cv.save(out)


def frame(plan, u0, u1, v0, v1, margin=40, top=120):
    """Cases et cadre écran d'un rectangle du repère local."""
    pts = [world(plan, u, v) for u in (u0, u1) for v in (v0, v1)]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    region = {(x, y) for x in range(x0 - 3, x1 + 4) for y in range(y0 - 3, y1 + 4)}
    xs = [(x - y) * 32 for x in (x0, x1) for y in (y0, y1)]
    ys = [(x + y) * 16 for x in (x0, x1) for y in (y0, y1)]
    view = (min(xs) - margin, min(ys) - top, max(xs) + 64 + margin, max(ys) + 32 + margin)
    return region, view


def title(cv, text, k=2):
    cv.rect(0, 0, cv.w, 30, (28, 28, 28))
    cv.text(text, 10, 8, c=(200, 198, 186), k=k)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    media, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    plan = A.load_plan(media)
    # l'entrée : de la piste (avec le convoi garé au bord) jusqu'au bord du cratère
    region, view = frame(plan, -13, 13, 6, 33)
    cv = reduce(draw(plan, region, view), 2)
    title(cv, "ENTREE GRANDE OUVERTE ET COULOIR DU CONVOI (0.1.3) - SITE L, ENDROIT I", k=1)
    cv.save(os.path.join(outdir, "zone_entree.png"))
    # tout le camp et le poste
    region, view = frame(plan, -29, 30, -27, 48)
    cv = reduce(draw(plan, region, view), 4)
    title(cv, "LE CAMP DU CRASH (0.1.3 : GUERITE ET MIRADOR) - SITE L, ENDROIT I", k=1)
    cv.save(os.path.join(outdir, "zone_camp.png"))
    batiments(plan, os.path.join(outdir, "zone_batiments.png"))
    print("zone_entree.png, zone_camp.png, zone_batiments.png ->", outdir)


if __name__ == "__main__":
    main()
