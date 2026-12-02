"""Knox Visitor : aperçus de la zone du crash (0.1.2) tirés du VRAI code du mod, pour le README.

Le plan est construit par le mod lui-même (zone_dump.lua : KV_SitePlan.lua, P.build, endroit I, taille L, entrée au
nord), puis chaque case est posée comme le fait le serveur (KV_SiteServer.lua, setFloor : sol de base, fondus du plan,
puis l'herbe d'origine en décalages de son bloc ; objets du plan ; toit de l'unité « roof » à z = 1) et dessinée en
vue isométrique du jeu (64 px par case, zoom 100 %) avec les vrais sprites du jeu installé (fichiers .pack, spr.py).
Sans lumière, sans la soucoupe ni le camion 3D (leurs cases restent vides), sans zombies ni véhicules, sans hautes herbes.
L'herbe d'origine est l'herbe claire de l'endroit I (blends_natural_01_48, 53, 54, 55).

Usage : python3 -I -B docs/outils/zone/zone_apercus.py <dossier media du mod> <dossier de sortie>
Sorties : zone_cratere.png (le cratère « terre retournée »), zone_aire.png (l'aire « plaques d'atterrissage »),
zone_baraque.png (la baraque « panneaux militaires olive » : vue du dehors avec le toit, et joueur dedans : le jeu cache
le toit). Cache des sprites : variable KV_SPRITE_CACHE (sinon le dossier temporaire).
"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rendu_iso as R  # noqa: E402

GRASS = [48, 53, 54, 55]       # herbe claire (endroit I)
GRASS_BLOCK = 48


def kvhash(a, b, salt):
    h = (a * 73856093 + b * 19349663 + salt * 83492791) % 1000003
    return h + 1000003 if h < 0 else h


def load_plan(media, spot="I", size="L"):
    out = subprocess.run(["lua", os.path.join(HERE, "zone_dump.lua"), media, spot, size], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(out.stderr)
    plan = {"floor": {}, "objs": {}, "res": {}, "roof": {}, "up": {}}
    for line in out.stdout.splitlines():
        a = line.split()
        if a[0] == "P":
            plan["cx"], plan["cy"], plan["side"] = int(a[1]), int(a[2]), a[3]
        elif a[0] == "F":
            plan["floor"][(int(a[1]), int(a[2]))] = {
                "kind": a[3], "base": None if a[4] == "-" else a[4],
                "overlays": [] if a[5] == "-" else a[5].split(","),
                "grass": [] if a[6] == "-" else [int(g) for g in a[6].split(",")]}
        elif a[0] == "O":
            plan["objs"].setdefault((int(a[1]), int(a[2])), []).append(a[3])
        elif a[0] == "R":
            plan["res"][(int(a[1]), int(a[2]))] = a[3]
        elif a[0] in ("S", "K", "C"):
            plan.setdefault(a[0], set()).add((int(a[1]), int(a[2])))
        elif a[0] == "V":
            plan.setdefault("V", []).append((int(a[1]), int(a[2]), a[3], a[4]))
        elif a[0] == "U":
            x, y = (int(v) for v in a[5].split(","))
            layers = [a[3]] + ([] if a[6] == "-" else a[6].split(","))
            plan["up"].setdefault((x, y, int(a[4])), {"floor": [], "objs": []})["floor"] = layers
            if a[1] != "roofGuard":                    # le toit de la baraque radio (cadrage de zone_baraque.png)
                plan["roof"][(x, y)] = layers
        elif a[0] == "Z":                              # le mirador (0.1.3) : marches au sol, niveaux 1 à 3
            x, y, z = int(a[1]), int(a[2]), int(a[3])
            if z == 0:
                plan["objs"].setdefault((x, y), []).append(a[5])
            else:
                c = plan["up"].setdefault((x, y, z), {"floor": [], "objs": []})
                (c["floor"] if a[4] == "F" else c["objs"]).append(a[5])
        elif a[0] == "G":
            plan["guard"] = tuple(int(v) for v in a[1:5])
        elif a[0] == "T":
            plan["tower"] = (int(a[1]), int(a[2]))
    return plan


def cells_for(plan, region, roof=True, top=3):
    """Les cases telles que le serveur les pose (setFloor, objets, toits et étages jusqu'au niveau top ; roof=False :
    rien au-dessus du sol)."""
    cells = {}
    for p in region:
        g = "blends_natural_01_%d" % GRASS[kvhash(p[0], p[1], 9) % 4]
        f = plan["floor"].get(p)
        layers = [g]
        if f:
            layers = [f["base"] or g] + f["overlays"]
            if f["base"]:
                layers += ["blends_natural_01_%d" % (GRASS_BLOCK + off) for off in f["grass"]]
        cells[p] = {"floor": layers, "objs": list(plan["objs"].get(p, []))}
        for z in (1, 2, 3):
            up = plan["up"].get((p[0], p[1], z))
            if up and roof and z <= top:
                cells[p]["z%df" % z] = list(up["floor"])
                cells[p]["z%d" % z] = list(up["objs"])
    return cells


def title(cv, text):
    cv.rect(0, 0, cv.w, 30, (28, 28, 28))
    cv.text(text, 10, 8, c=(200, 198, 186), k=2)


def view_around(x, y, w, h, dy=0):
    sx, sy = (x - y) * 32, (x + y) * 16
    return (sx - w // 2 + 32, sy - h // 2 + 16 + dy, sx + w // 2 + 32, sy + h // 2 + 16 + dy)


def do_cratere(plan, out):
    cx, cy = plan["cx"], plan["cy"]
    region = {(x, y) for x in range(cx - 32, cx + 33) for y in range(cy - 32, cy + 33)}
    view = ((cx - cy) * 32 - 14 * 32, (cx + cy) * 16 - 19 * 16, (cx - cy) * 32 + 14 * 32 + 64, (cx + cy) * 16 + 43 * 16)
    cv = R.render(cells_for(plan, region), 0, 0, 0, 0, view=view)
    title(cv, "CRATERE B, TERRE RETOURNEE (0.1.2) - SITE L, ENDROIT I - CODE DU MOD")
    cv.save(out)


def do_aire(plan, out):
    pad = [p for p, f in plan["floor"].items() if f["kind"] == "helipad"]
    xs, ys = [p[0] for p in pad], [p[1] for p in pad]
    x, y = (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2
    region = {(a, b) for a in range(x - 16, x + 17) for b in range(y - 16, y + 17)}
    cv = R.render(cells_for(plan, region), 0, 0, 0, 0, view=view_around(x, y, 800, 560, -20))
    title(cv, "AIRE C, PLAQUES D'ATTERRISSAGE (0.1.2) - SITE L, ENDROIT I")
    cv.save(out)


def do_baraque(plan, out):
    keys = list(plan["roof"])
    x0, y0 = min(p[0] for p in keys), min(p[1] for p in keys)
    x1, y1 = max(p[0] for p in keys), max(p[1] for p in keys)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    region = {(a, b) for a in range(x0 - 16, x1 + 18) for b in range(y0 - 16, y1 + 18)}
    sx, sy = (cx - cy) * 32, (cx + cy) * 16
    view = (sx - 230, sy - 330, sx + 294, sy + 250)
    a = R.render(cells_for(plan, region, roof=True), 0, 0, 0, 0, view=view)
    b = R.render(cells_for(plan, region, roof=False), 0, 0, 0, 0, view=view)
    gap = 12
    cv = R.Canvas(a.w * 2 + gap, a.h + 34, (28, 28, 28))
    for yy in range(a.h):
        cv.px[((yy + 34) * cv.w) * 3:((yy + 34) * cv.w + a.w) * 3] = a.px[yy * a.w * 3:(yy + 1) * a.w * 3]
        cv.px[((yy + 34) * cv.w + a.w + gap) * 3:((yy + 34) * cv.w + 2 * a.w + gap) * 3] = b.px[yy * b.w * 3:(yy + 1) * b.w * 3]
    cv.text("BARAQUE B (0.1.2) : VUE DU DEHORS", 10, 10, k=2)
    cv.text("JOUEUR DEDANS : TOIT CACHE PAR LE JEU", a.w + gap + 10, 10, k=2)
    cv.save(out)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    media, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    plan = load_plan(media)
    do_cratere(plan, os.path.join(outdir, "zone_cratere.png"))
    do_aire(plan, os.path.join(outdir, "zone_aire.png"))
    do_baraque(plan, os.path.join(outdir, "zone_baraque.png"))
    print("zone_cratere.png, zone_aire.png, zone_baraque.png ->", outdir)


if __name__ == "__main__":
    main()
