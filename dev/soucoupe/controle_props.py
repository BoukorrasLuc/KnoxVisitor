#!/usr/bin/env python3
"""Contrôle visuel des props découpés (Knox Visitor 0.1) et du cratère sans la moitié B.

    python3 -I -B dev/soucoupe/controle_props.py [sortie.png] [--ss=2]

Même méthode que controle_soucoupe.py (dont il reprend le moteur) : objets posés par le vrai code du mod
(« lua dev/test_saucer.lua --placements »), relus dans les scripts et les .x du mod, mis dans le monde avec la
chaîne de rendu du jeu 42.22.2, puis comparés aux sources (dev/soucoupe/sources/) vues comme le rendu choisi.
Image : sources / morceaux recollés / différence ; le camion sur les cases avec un personnage de 1,80 m ; les cases
vues de dessus (bloquantes ou non) ; le camion dans les quatre rotations ; le cratère (moitié A + débris, sans B).
"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("controle_soucoupe", os.path.join(HERE, "controle_soucoupe.py"))
CS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CS)
from rendu3d import Mesh, render, write_png   # noqa: E402
from scene import render_scene, figure, top_view, world_light, bounds2d, FILE_TO_WORLD   # noqa: E402
from toile import Toile   # noqa: E402


def centred(meshes, view):
    x0, x1, y0, y1 = bounds2d(meshes, view)
    return ((x0 + x1) / 2, (y0 + y1) / 2, 0.0)




def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    ss = int(opts.get("ss", "2"))
    outp = args[0] if args else os.path.join(ROOT, "docs", "images", "props_controle.png")
    engine = CS.Engine()
    groups = CS.placements()
    man = CS.source_manifest()
    name = "truckV1"
    spec = man["props"][name]

    # 1. sources vues comme le rendu choisi (caméra du sud-ouest) / morceaux recollés vus par la caméra du jeu
    origs = [Mesh.from_x(os.path.join(CS.SOURCES, part["x"]), os.path.join(CS.SOURCES, part["texture"])).transformed(FILE_TO_WORLD)
             for part in spec["parts"]]
    truck0 = CS.scene_meshes(engine, groups[(name, 0)])
    W1, H1, SC1 = 520, 300, 26.0
    img_o = render(CS.cull(origs, CS.CHOICE_VIEW), CS.CHOICE_VIEW, W1, H1, SC1, centred(origs, CS.CHOICE_VIEW), ss=ss)
    img_p = render(CS.cull(truck0, CS.GAME_VIEW), CS.GAME_VIEW, W1, H1, SC1, centred(truck0, CS.GAME_VIEW), ss=ss)
    img_d, bad, cov = CS.diff(img_o, img_p)
    print("différence sources / morceaux recollés (%s) : %d pixels sur %d (%.2f %%)" % (name, bad, cov, 100.0 * bad / max(1, cov)))

    # 2. le camion sur les cases, vue du jeu, personnage de 1,80 m
    Lw = world_light(CS.GAME_VIEW)
    xs = [p[0] for m in truck0 for p in m.P]; ys = [p[1] for m in truck0 for p in m.P]
    fig = figure((max(xs) + 1.2, (min(ys) + max(ys)) / 2 - 3.0), 180.0)
    W2, H2, SC2 = 1060, 470, 34.0
    img_s = render_scene(truck0 + fig, CS.GAME_VIEW, W2, H2, SC2, centred(truck0, CS.GAME_VIEW), Lw, ss=ss)

    # 3. cases vues de dessus
    TV = top_view()
    W3, H3, SC3 = 300, 760, 38.0
    c3 = centred(truck0, TV)
    img_t = render_scene(truck0, TV, W3, H3, SC3, c3, Lw, ss=max(1, ss - 1), shadow=False)

    # 4. quatre rotations ; 5. cratère sans B
    rots = {}
    for r in (0, 90, 180, 270):
        ms = CS.scene_meshes(engine, groups[(name, r)])
        rots[r] = render_scene(ms, CS.GAME_VIEW, 255, 200, 11.5, centred(ms, CS.GAME_VIEW), Lw, ss=ss)
    crater = CS.scene_meshes(engine, groups[("crater", 0)])
    img_c = render_scene(crater, CS.GAME_VIEW, 520, 300, 40.0, centred(crater, CS.GAME_VIEW), Lw, ss=ss)

    BG, INK, DIM = (246, 244, 238), (34, 34, 40), (110, 110, 118)
    T = Toile(1100, 44 + 14 + H1 + 8 + 14 + H1 // 2 + 16 + 14 + H2 + 14 + 14 + H3 + 14, BG)
    T.text("KNOX VISITOR 0.1 - PROP TRUCKV1 DECOUPE PAR CASE (CONTROLE)", 20, 14, INK, 2)
    y = 44
    for i, (img, label) in enumerate(((img_o, "SOURCES (CAMION_V1.X + DEMI_B_V1.X), CAMERA DU RENDU CHOISI"),
                                      (img_p, "MORCEAUX RECOLLES PAR LE JEU, ROTATION 0, CAMERA DU JEU"))):
        x = 20 + i * 540
        T.rect(x, y + 14, W1, H1, (255, 255, 255))
        T.paste(img, x, y + 14)
        T.text(label, x, y, DIM)
    y2 = y + 14 + H1 + 8
    T.text("DIFFERENCE : %d PIXELS SUR %d (%.2f %%) - ROUGE = DIFFERENT" % (bad, cov, 100.0 * bad / max(1, cov)), 20, y2, INK)
    T.paste([row[::2] for row in img_d[::2]], 20, y2 + 14)
    n = len(groups[(name, 0)])
    nsolid = sum(1 for o in groups[(name, 0)] if o[3] == "boulders_0")
    T.text("%d OBJETS (CAMION + MOITIE B), %d CASES BLOQUANTES (BOULDERS_0)" % (n, nsolid), 300, y2 + 30, DIM)
    T.text("ROTATION 0 : L'AVANT REGARDE LE SUD, COTE CONDUCTEUR A L'EST", 300, y2 + 44, DIM)
    T.text("(LE RENDU CHOISI VU PAR LA CAMERA DU JEU, AU SUD-EST).", 300, y2 + 58, DIM)
    y3 = y2 + 14 + H1 // 2 + 16
    T.text("LE CAMION SUR LES CASES DE 1 M, PERSONNAGE DE 1,80 M, CAMERA DU JEU", 20, y3, DIM)
    T.paste(img_s, 20, y3 + 14)
    y4 = y3 + 14 + H2 + 14
    T.text("CASES VUES DE DESSUS (NORD EN HAUT)", 20, y4, DIM)
    T.paste(img_t, 20, y4 + 14)
    solid_sq = set((o[0], o[1]) for o in groups[(name, 0)] if o[3] == "boulders_0")
    all_sq = set((o[0], o[1]) for o in groups[(name, 0)])
    for (x, yy) in all_sq:
        px0 = (x - c3[0]) * SC3 + W3 / 2
        py0 = (yy - c3[1]) * SC3 + H3 / 2
        T.rect(int(20 + px0) + 2, int(y4 + 14 + py0) + 2, int(SC3) - 3, int(SC3) - 3, (200, 60, 60),
               0.5 if (x, yy) in solid_sq else 0.18)
    x5 = 340
    T.text("ROUGE FONCE = CASE BLOQUANTE, CLAIR = LIBRE", x5, y4, DIM)
    T.text("ROTATIONS 0 / 90 / 180 / 270 (SENS DES AIGUILLES)", x5, y4 + 14, DIM)
    for j, r in enumerate((0, 90, 180, 270)):
        xx = x5 + (j % 2) * 268; yy = y4 + 30 + (j // 2) * 210
        T.paste(rots[r], xx, yy)
        T.text("ROT %d" % r, xx + 4, yy + 4, INK)
    yc = y4 + 30 + 2 * 210 + 6
    T.text("CRATERE : PLACECRATER = MOITIE A + DEBRIS, SANS LA MOITIE B", x5, yc, DIM)
    T.paste([row[::1] for row in img_c], x5, yc + 14)
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    T.save(outp)
    print("image :", outp)


if __name__ == "__main__":
    main()
