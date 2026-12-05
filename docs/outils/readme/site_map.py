"""Knox Visitor : carte des 9 endroits possibles du site du crash, avec leurs pistes de terre.

Lit les données du mod (sans les exécuter) :
  KV_SiteRoutes.lua  centre, côté de l'entrée et piste de chaque endroit pour S, M, L
  KV_SitePost.lua    rectangles du poste d'écoute (taille L), repère du plan
  KV_SitePlan.lua    P.rot (rotation du plan), P.POST_MIRROR (poste en miroir)
Fond de carte : fonctions de pz_map.py (skill pz-mod-docs), fichiers de carte du jeu.

python3 -I -B site_map.py <dossier media du mod> <dossier skill scripts> <sortie sans extension> [options]
  --lang=en     libellés en anglais, pour README.md : <sortie>.en.png (et <sortie>_A.en.png ...) ; sans : français
  --sans-plans  seulement la carte du comté, pas les 9 plans locaux
"""
import math, os, re, sys

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
MEDIA, KDIR, OUTBASE = ARGS[0], ARGS[1], ARGS[2]
LANG = OPTS.get("lang", "fr")
SUFFIX = "" if LANG == "fr" else "." + LANG
T = {"fr": {"track": "PISTE DEPUIS %s (X %d Y %d)", "unnamed": "UN CHEMIN DE TERRE SANS NOM",
            "note_local": "CARRE ROUGE : SITE L 51X51 ; BRUN : M ET S ; VERT : POSTE (L) ; "
                          "DONNEES : KNOX VISITOR + CARTE DU JEU",
            "note_county": "UN SEUL DE CES 9 ENDROITS PAR MONDE (GRAINE DU MONDE) - "
                           "DONNEES : KNOX VISITOR (KV_SITE.LUA) + CARTE DU JEU B42"},
     "en": {"track": "TRACK FROM %s (X %d Y %d)", "unnamed": "AN UNNAMED DIRT TRACK",
            "note_local": "RED SQUARE: SITE L 51X51; BROWN: M AND S; GREEN: LISTENING POST (L); "
                          "DATA: KNOX VISITOR, GAME MAP",
            "note_county": "ONLY ONE OF THESE 9 SPOTS PER WORLD (WORLD SEED) - "
                           "DATA: KNOX VISITOR (KV_SITE.LUA), B42 GAME MAP"}}[LANG]
sys.path.insert(0, KDIR)
import pz_map as M  # noqa: E402

LUA = os.path.join(MEDIA, "lua/shared/KnoxVisitor")
routes_src = open(os.path.join(LUA, "KV_SiteRoutes.lua"), encoding="utf-8").read()
post_src = open(os.path.join(LUA, "KV_SitePost.lua"), encoding="utf-8").read()
plan_src = open(os.path.join(LUA, "KV_SitePlan.lua"), encoding="utf-8").read()

HALF = {"S": 13, "M": 18, "L": 25}  # 27, 37, 51 cases (KV_Site.lua l. 82-83)

SPOTS = {}
for m in re.finditer(r'\n    ([A-I]) = \{ free = (\d+), street = "([^"]*)",(.*?)\n    \},', routes_src, re.S):
    sid, body = m.group(1), m.group(4)
    sizes = {}
    for sm in re.finditer(r'([SML]) = \{ x = (\d+), y = (\d+), side = "([NESW])", road = \{(.*?)\} \},', body):
        pts = [(int(a), int(b)) for a, b in re.findall(r'\{ (\d+), (\d+) \}', sm.group(5))]
        sizes[sm.group(1)] = {"x": int(sm.group(2)), "y": int(sm.group(3)), "side": sm.group(4), "road": pts}
    SPOTS[sid] = {"street": m.group(3), "sizes": sizes}
assert len(SPOTS) == 9, SPOTS.keys()

clear = re.search(r'clear = \{(.*?)\},\n', post_src).group(1)
POST_RECTS = [tuple(int(v) for v in r.split(",")) for r in re.findall(r'\{ ([-\d, ]+) \}', clear)]
MIRROR = set(re.findall(r'(\w) = true', re.search(r'P\.POST_MIRROR = \{([^}]*)\}', plan_src).group(1)))


def rot(side, u, v):  # KV_SitePlan.lua P.rot
    if side == "N":
        return -u, -v
    if side == "E":
        return v, -u
    if side == "W":
        return -v, u
    return u, v


def post_world(sid):
    L = SPOTS[sid]["sizes"]["L"]
    out = []
    for u0, v0, u1, v1 in POST_RECTS:
        if sid in MIRROR:
            u0, u1 = -u1, -u0
        xs, ys = [], []
        for u, v in ((u0, v0), (u1 + 1, v0), (u0, v1 + 1), (u1 + 1, v1 + 1)):
            dx, dy = rot(L["side"], u - 0.5, v - 0.5)
            xs.append(L["x"] + dx + 0.5); ys.append(L["y"] + dy + 0.5)
        out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


BURNT = (92, 70, 52)
SITE = (120, 32, 32)
POST = (96, 128, 80)
DIRT = (150, 92, 50)
GREEN = (40, 140, 55)


def thick_line(cv, a, b, r, color):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / max(1, r / 2)))
    for i in range(n + 1):
        t = i / n
        cv.disc(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), r, color)


def draw_site(cv, sid, view, with_post=True):
    x0, y0, k = view
    P = lambda x, y: ((x - x0) * k, (y - y0) * k)  # noqa: E731
    sp = SPOTS[sid]["sizes"]
    if with_post:
        for rx0, ry0, rx1, ry1 in post_world(sid):
            a, b = P(rx0, ry0), P(rx1, ry1)
            cv.rect(a[0], a[1], b[0], b[1], POST)
    road = [P(x + 0.5, y + 0.5) for x, y in sp["L"]["road"]]
    for a, b in zip(road, road[1:]):
        thick_line(cv, a, b, 3 * k / 2 + 1.5, M.WHITE)
    for a, b in zip(road, road[1:]):
        thick_line(cv, a, b, 3 * k / 2 - 0.5, DIRT)
    for size, t, col in (("L", 3, SITE), ("M", 2, BURNT), ("S", 2, BURNT)):
        c = sp[size]; h = HALF[size]
        a, b = P(c["x"] - h, c["y"] - h), P(c["x"] + h + 1, c["y"] + h + 1)
        if size == "L":
            cv.frame(int(a[0]) - 1, int(a[1]) - 1, int(b[0]) + 1, int(b[1]) + 1, t + 2, M.WHITE)
        cv.frame(int(a[0]), int(a[1]), int(b[0]), int(b[1]), t, col)
    c = sp["L"]
    return P(c["x"] + 0.5, c["y"] + 0.5)


def local(sid, mapdir, cells, labels, k=3.0):
    sp = SPOTS[sid]["sizes"]
    xs = [sp["L"]["x"] - 26, sp["L"]["x"] + 26] + [p[0] for p in sp["L"]["road"]]
    ys = [sp["L"]["y"] - 26, sp["L"]["y"] + 26] + [p[1] for p in sp["L"]["road"]]
    for r in post_world(sid):
        xs += [r[0], r[2]]; ys += [r[1], r[3]]
    sw, sh = max(240, max(xs) - min(xs) + 80), max(170, max(ys) - min(ys) + 80)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    x0, y0 = cx - sw / 2, cy - sh / 2
    box = (x0, y0, x0 + sw, y0 + sh)
    cv = M.Canvas(int(sw * k), int(sh * k), M.BG)
    view = (x0, y0, k)
    M.draw_base(cv, view, mapdir, M.load_features(mapdir, box), cells, "map", overview=False)
    boxes = []
    mx, my = draw_site(cv, sid, view)
    boxes.append((mx - 70, my - 70, mx + 70, my + 70))
    ins = M.render_inset(mapdir, cells, [(sp["L"]["x"], sp["L"]["y"], 0, sid)], box, 130)
    ix, iy = cv.w - ins.w - 8, 8
    if ix < mx + 80 and iy + ins.h > my - 80:
        ix = 8
    M.blit(cv, ins, ix, iy); boxes.append((ix - 4, iy - 4, ix + ins.w + 4, iy + ins.h + 4))
    for lines, st, lx, ly in labels:
        if st in ("text-place", "text-building", "text-town") and box[0] <= lx <= box[2] and box[1] <= ly <= box[3]:
            M.place_label(cv, boxes, (lx - x0) * k, (ly - y0) * k, lines, 1 if st != "text-town" else 3)
    streets = M.load_streets(mapdir, box)
    M.draw_streets(cv, view, streets, boxes, [(sp["L"]["x"], sp["L"]["y"])])
    M.draw_marker(cv, mx - 26 * k - 16, my - 26 * k - 16, sid, ring=False, color=GREEN)
    M.draw_scale(cv, k, LANG, cv.h - 34)
    cv.frame(0, 0, cv.w, cv.h, 1, M.INK)
    j = sp["L"]["road"][0]
    st = M.nearest_street(j[0], j[1], streets, 12) or SPOTS[sid]["street"]
    town = M.nearest_town(sp["L"]["x"], sp["L"]["y"], labels, LANG)
    lines = ["%s  X %d  Y %d  -  %s" % (sid, sp["L"]["x"], sp["L"]["y"], town),
             T["track"] % (st or T["unnamed"], j[0], j[1])]
    return M.add_legend(cv, lines, k, LANG, T["note_local"]), st


def overview(mapdir, cells, labels, width=1000):
    x0, y0, k, W, H = M.county_view(cells, width)
    cv = M.Canvas(W, H, M.BG)
    M.draw_base(cv, (x0, y0, k), mapdir, M.load_features(mapdir), cells, "map", overview=True)
    boxes, marks = [], []
    for sid in sorted(SPOTS):
        c = SPOTS[sid]["sizes"]["L"]
        px, py = (c["x"] - x0) * k, (c["y"] - y0) * k
        marks.append((px, py, sid)); boxes.append((px - 18, py - 30, px + 30, py + 18))
    for lines, st, lx, ly in labels:
        if st == "text-town":
            px, py = (lx - x0) * k, (ly - y0) * k
            if not M.place_label(cv, boxes, px, py, [" ".join(lines)], 2):
                for dx, dy in ((0, -26), (0, 26), (0, -40), (0, 40), (-60, 0), (60, 0)):
                    if M.place_label(cv, boxes, px + dx, py + dy, [" ".join(lines)], 2):
                        break
    for px, py, sid in marks:
        cv.disc(px, py, 5, M.WHITE); cv.disc(px, py, 3.5, GREEN)
        M.draw_marker(cv, px + 13, py - 13, sid, ring=False, color=GREEN)
    M.draw_scale(cv, k, LANG, H - 34)
    cv.frame(0, 0, W, H, 1, M.INK)
    lines = []
    for sid in sorted(SPOTS):
        c = SPOTS[sid]["sizes"]["L"]
        lines.append("%s  X %d  Y %d  -  %s" % (sid, c["x"], c["y"], M.nearest_town(c["x"], c["y"], labels, LANG)))
    return M.add_legend(cv, lines, k, LANG, T["note_county"])


def main():
    media = M.DEFAULT_MEDIA
    mapdir = os.path.join(media, M.MAP_DIR)
    cells = M.existing_cells(mapdir)
    labels = M.load_labels(media, mapdir, LANG)
    cv = overview(mapdir, cells, labels)
    cv.save(OUTBASE + SUFFIX + ".png"); print(OUTBASE + SUFFIX + ".png", cv.w, cv.h)
    for sid in sorted(SPOTS) if "sans-plans" not in OPTS else ():
        cv, st = local(sid, mapdir, cells, labels)
        out = "%s_%s%s.png" % (OUTBASE, sid, SUFFIX)
        cv.save(out); print(out, cv.w, cv.h, "| rue du raccord (streets.xml):", st, "| mod:", SPOTS[sid]["street"],
                            "| poste:", [tuple(int(v) for v in r) for r in post_world(sid)])


main()
