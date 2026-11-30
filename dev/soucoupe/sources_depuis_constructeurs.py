#!/usr/bin/env python3
"""Refait dev/soucoupe/sources/ (les fichiers que découpe refaire.py) avec les constructeurs Python du dossier :

    python3 -I -B dev/soucoupe/sources_depuis_constructeurs.py      (ou : refaire.py --depuis-constructeurs)

- make_saucer.py 2 --sans-sol : la soucoupe V2, écrite en trois fichiers (un par groupe, même repère que la scène
  entière) : soucoupe_A.x (grande moitié, dôme fendu), soucoupe_B.x (moitié relevée), soucoupe_D.x (débris au
  sol), et la texture soucoupe.png. Contrôle : A + B + D recollés = le modèle entier de make_saucer.py, sommet pour
  sommet.
- make_camion.py 1 : camion_v1.x, demi_b_v1.x (la moitié B sur le plateau, même repère) et camion_v1.png ; la place
  du milieu du pare-chocs avant est notée dans sources.json.

À n'utiliser que si un constructeur a changé. Pour une nouvelle texture ou un maillage refait ailleurs : poser les
fichiers dans sources/ (mêmes noms, ou noms changés dans sources.json) et lancer refaire.py.
"""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
sys.path.insert(0, HERE)
from rendu3d import parse_x   # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    os.makedirs(SRC, exist_ok=True)
    DS = load("decoupe_soucoupe")
    MS = load("make_saucer")
    V, N, UV, F, tgroup, grect = DS.build_groups(MS)
    groups = {}
    for g in DS.GROUPS:
        tris = [t for t, gg in zip(F, tgroup) if gg == g]
        lo = min(min(t) for t in tris)
        hi = max(max(t) for t in tris)
        # les groupes sont dans l'ordre A, B, D et leurs sommets ne sont pas partagés : une tranche suffit
        assert all(lo <= i <= hi for t in tris for i in t)
        fn = "soucoupe_%s.x" % g
        DS.write_x(MS, os.path.join(SRC, fn), V[lo:hi + 1], [tuple(i - lo for i in t) for t in tris],
                   N[lo:hi + 1], UV[lo:hi + 1], "soucoupe_%s" % g, "soucoupe.png")
        groups[g] = fn
    MS.write_png(os.path.join(SRC, "soucoupe.png"), MS.texture("2", grect))
    # contrôle : A + B + D = le modèle entier
    allv, allf = [], []
    for g in DS.GROUPS:
        v, f, _, _, _ = parse_x(os.path.join(SRC, groups[g]))
        base = len(allv)
        allv += v
        allf += [tuple(i + base for i in t) for t in f]
    ref = os.path.join(SRC, "_entier.x")
    MS.write_x(ref, V, F, N, UV, "soucoupe_v2")
    rv, rf, _, _, _ = parse_x(ref)
    os.remove(ref)
    assert rf == allf and all(abs(a - b) < 1e-9 for p, q in zip(rv, allv) for a, b in zip(p, q)) and len(rv) == len(allv), \
        "A + B + D différent du modèle entier"
    print("soucoupe : soucoupe_A.x, soucoupe_B.x, soucoupe_D.x, soucoupe.png (A + B + D = modèle entier : oui)")

    MC = load("make_camion")
    _, _, size, (cx, cz) = MC.write_files(1, SRC)
    manifest = {
        "soucoupe": {"texture": "soucoupe.png", "groupes": groups},
        "props": {
            "truckV1": {
                "titre": "camion remorque du poste V1 et moitie B de la soucoupe",
                "parts": [
                    {"prefixe": "TruckV1", "x": "camion_v1.x", "texture": "camion_v1.png", "texture_mod": "TruckV1"},
                    {"prefixe": "TruckV1B", "x": "demi_b_v1.x", "texture": "soucoupe.png", "texture_mod": "Saucer"},
                ],
                "avant": [round(-cx, 4), round(-cz, 4)],
            },
        },
    }
    with open(os.path.join(SRC, "sources.json"), "w", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("camion : camion_v1.x, demi_b_v1.x, camion_v1.png ; pare-chocs avant en X %.2f, Z %.2f" % (-cx, -cz))


if __name__ == "__main__":
    main()
