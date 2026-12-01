"""Knox Visitor : vues du camp du crash (0.1.2, finition B « Grillage de Louisville ») tirées du VRAI code du mod.

Même chaîne que zone_apercus.py (zone_dump.lua : KV_SitePlan.lua, P.build, endroit I, taille L, entrée au nord ; cases
posées comme le serveur ; vrais sprites du jeu installé, sans lumière). En plus : les véhicules, le camion du poste
(avec la moitié B) et la soucoupe, qui sont des modèles 3D, sont dessinés en volumes simples (mêmes couleurs que les
rendus de l'étude finition/outils/rendu_camp.py, d'où viennent poly, box et reduce).

Usage : python3 -I -B docs/outils/zone/zone_camp.py <dossier media du mod> <dossier de sortie>
Sorties : zone_entree.png (la porte grande ouverte, le couloir et ses ornières, du convoi au cratère ; réduit 2x) et
zone_camp.png (tout le camp et le poste ; réduit 4x). Cache des sprites : KV_SPRITE_CACHE (sinon le dossier temporaire).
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


def draw(plan, region, view):
    """Sols, puis objets et volumes dans l'ordre de dessin du jeu (x + y, puis x)."""
    cells = A.cells_for(plan, region)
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
        for n in cells[p].get("z1", []):
            cv.blend(n, X, Y - 96, 0)
    while j < len(vols):
        box(cv, ox, oy, *vols[j][1])
        j += 1
    return cv


def frame(plan, u0, u1, v0, v1, margin=40):
    """Cases et cadre écran d'un rectangle du repère local."""
    pts = [world(plan, u, v) for u in (u0, u1) for v in (v0, v1)]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    region = {(x, y) for x in range(x0 - 3, x1 + 4) for y in range(y0 - 3, y1 + 4)}
    xs = [(x - y) * 32 for x in (x0, x1) for y in (y0, y1)]
    ys = [(x + y) * 16 for x in (x0, x1) for y in (y0, y1)]
    view = (min(xs) - margin, min(ys) - 120, max(xs) + 64 + margin, max(ys) + 32 + margin)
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
    title(cv, "ENTREE GRANDE OUVERTE ET COULOIR DU CONVOI (0.1.2) - SITE L, ENDROIT I", k=1)
    cv.save(os.path.join(outdir, "zone_entree.png"))
    # tout le camp et le poste
    region, view = frame(plan, -29, 30, -27, 48)
    cv = reduce(draw(plan, region, view), 4)
    title(cv, "LE CAMP DU CRASH (0.1.2, GRILLAGE DE LOUISVILLE) - SITE L, ENDROIT I", k=1)
    cv.save(os.path.join(outdir, "zone_camp.png"))
    print("zone_entree.png, zone_camp.png ->", outdir)


if __name__ == "__main__":
    main()
