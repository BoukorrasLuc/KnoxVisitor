#!/usr/bin/env python3
"""Knox Visitor : refait TOUS les modèles découpés du lot « soucoupe » en une commande, depuis les sources.

    python3 -I -B dev/soucoupe/refaire.py [--camion] [--seuil=0.40] [--sans-controle] [--mutations]

Sources : dev/soucoupe/sources/ (liste dans sources.json) :
  - soucoupe_A.x, soucoupe_B.x, soucoupe_D.x + soucoupe.png : la soucoupe, un .x par groupe (A grande moitié,
    B moitié relevée, D débris), tous dans le repère de la scène entière ; 0.2.0 : faits dans Blender
    (blender -b --factory-startup -P dev/blender/soucoupe.py -- tout), avec moitie_b.x (la moitié B seule) ;
  - camion_v1.x + camion_v1.png, demi_b_v1.x (+ soucoupe.png) : le prop « truckV1 », avec la place du pare-chocs
    avant (« avant », en X et Z des sources).
Repère des sources (celui des rendus choisis) : mètres, +X est, +Y haut, +Z sud, origine au sol, vu du sud-ouest ;
faces vers l'extérieur (volume signé positif) ; uv dans 0..1, v = 0 en haut de la texture. Le calage de la grille
des cases (sources.json, « calage ») est celui de la 0.1.x : les cases du monde ne bougent pas.

Nouvelle soucoupe : relancer le script Blender, puis cette commande avec --camion (le camion statique refait ses
sangles par-dessus la nouvelle moitié B, demi_b.py la relit dans moitie_b.x). --depuis-constructeurs : ancien nom de
--camion.

Étapes : 1. (option) camion et sa moitié B (sources_depuis_constructeurs.py) ; 2. découpe de la soucoupe
(decoupe_soucoupe.py) ; 3. découpe des props (decoupe_props.py) ; 4. banc « lua dev/test_saucer.lua » (et ses
mutations avec --mutations) ; 5. images de contrôle docs/images/soucoupe_controle.png et props_controle.png (0 pixel
de différence attendu).
"""
import importlib.util, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
    seuil = float(opts.get("seuil", "0.40"))
    if "camion" in opts or "depuis-constructeurs" in opts:
        print("== camion statique et sa moitié B (make_camion.py, demi_b.py)")
        load("sources_depuis_constructeurs").main()
    print("== découpe de la soucoupe")
    DS = load("decoupe_soucoupe")
    DS.cut_saucer(DS.SOURCES, seuil, True)
    print("== découpe des props")
    load("decoupe_props").cut_props(DS.SOURCES, seuil)
    print("== banc")
    for extra in ([], ["--mutations"]) if "mutations" in opts else ([],):
        r = subprocess.run(["lua", "dev/test_saucer.lua"] + extra, cwd=ROOT, capture_output=True, text=True, errors="replace")
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
        if r.returncode != 0:
            print(r.stdout)
            sys.exit(1)
    if "sans-controle" not in opts:
        print("== images de contrôle")
        for script in ("controle_soucoupe.py", "controle_props.py"):
            r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, script)], cwd=ROOT, capture_output=True, text=True, errors="replace")
            print(r.stdout.strip())
            if r.returncode != 0:
                print(r.stderr)
                sys.exit(1)
            if "différence" in r.stdout and " 0 pixels" not in r.stdout:
                print("des pixels diffèrent : à regarder")
                sys.exit(1)


if __name__ == "__main__":
    main()
