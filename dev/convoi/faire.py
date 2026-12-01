"""Construit le PROTOTYPE Python du convoi (design B « Le lourd »), gardé pour l'histoire et la planche avant/après.

Les modèles du jeu sont faits dans Blender depuis le 01/12/2026 : dev/blender/convoi.py (docs/convoi.md). Ce
prototype n'écrit plus JAMAIS dans le mod (le jeu cherche un modèle par son nom, sans l'extension : un .x à côté
du .fbx de même nom serait un doublon) ; il écrit dans dev/convoi/sortie_prototype/ (hors du dépôt, .gitignore).

    python3 -I -B dev/convoi/faire.py            tout : modèles, textures, rendus, mesures, contrôle du script
    python3 -I -B dev/convoi/faire.py --vite     sans les rendus ni les mesures de style
    python3 -I -B dev/convoi/faire.py --controle seulement le contrôle de KV_Convoy.txt contre les mesures

Écrit (media = dev/convoi/sortie_prototype/media, PAS le mod) :
  media/models_X/vehicles/KV_ArmyTractor.x, KV_ArmyTractorWheel.x, KV_ArmyTractorAxle.x,
                          KV_ArmyLowboyTrailer.x (avec la moitié B), KV_ArmyLowboyTrailerWheel.x, KV_ArmyLowboyTrailerAxle.x
  media/textures/Vehicles/KV_ArmyTractor.png (512 x 512, RVB opaque), _mask.png, _lights.png
                          KV_ArmyLowboyTrailer.png (1024 x 512 : à gauche la remorque, à droite la soucoupe), _mask, _lights
  sortie_prototype/rendu_convoi.png, dev/convoi/rendus/ (rendus de contrôle), dev/convoi/infos.json (mesures).
Les mesures ★ (roues, attaches) viennent de dev/blender/convoi_mesures.py (seule source).

Règle du 2026-12-01 : ces modèles sont provisoires (prototype Python) ; les modèles finaux se feront dans Blender
d'après docs/convoi.md (« Fiche pour le modèle Blender »).

Miroir gauche/droite (MIROIR_X) : le jeu dessine un véhicule dans un repère où x est retourné
(BaseVehicle.updateTransform : roues en -offset.x, caisse en -offset.x, maillage en +x). Le côté gauche du véhicule
(roue FrontLeft, siège du conducteur, x > 0 dans le script) est donc du côté -X du fichier du maillage, comme les
portes gauches des véhicules vanilla une fois chargées. On dessine et on peint dans le repère du script (+X à gauche,
les pochoirs se lisent à l'endroit) et on écrit le .x retourné (x -> -x, faces remises dans le bon sens).
⏳ À vérifier au premier essai : si l'échappement ou « U.S. ARMY » sont du mauvais côté (texte à l'envers),
mettre MIROIR_X = False et relancer.
"""
import json, math, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit as K  # noqa: E402
import vparts as VP  # noqa: E402
import convoi_b as CB  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SORTIE = os.path.join(HERE, "sortie_prototype")
MEDIA = os.path.join(SORTIE, "media")            # jamais le mod : les modèles du jeu viennent de Blender
MODELS = os.path.join(MEDIA, "models_X", "vehicles")
TEXTURES = os.path.join(MEDIA, "textures", "Vehicles")
SCRIPT = os.path.join(ROOT, "mod", "Contents", "mods", "KnoxVisitor", "42", "media", "scripts", "KnoxVisitor", "KV_Convoy.txt")
STYLE = os.path.expanduser("~/.claude/skills/pz-mod-docs/scripts/pz_style.py")
TEX = 512
MIROIR_X = True

# Couleurs du masque (shader vehicle, media/shaders/vehicle.frag : colZone18 à colZone23, à 0,01 près) et pièce du
# jeu qui les allume (BaseVehicle.updateLights : textureLightsEnables2, rangée par rangée) :
#   HeadlightLeft -> « Lights L H » (0,75 ; 0 ; 0)      HeadlightRight -> « Lights R H » (0,25 ; 0 ; 0)
#   HeadlightRearLeft -> « Lights L T » (0 ; 0,25 ; 0)  HeadlightRearRight -> « Lights R T » (0 ; 0,75 ; 0)
#   feux stop (et ceux d'une remorque quand son tracteur freine) -> « StopLights L » (0,5 ; 0,75 ; 0), « R » (0,5 ; 0,25 ; 0)
# Mêmes valeurs que les masques vanilla (vehicle_pickuptruck_mask.png : 192, 64, 127).
ZONE = {
    "head_L": (192, 0, 0), "head_R": (64, 0, 0),
    "tail_L": (0, 64, 0), "tail_R": (0, 192, 0),
    "stop_L": (127, 192, 0), "stop_R": (127, 64, 0),
}
LIT = {"head": (242, 239, 216, 255), "tail": (196, 44, 34, 255), "stop": (236, 56, 42, 255)}
MASK_BG = (0, 0, 0)     # comme vanilla (vehicle_pickuptruck_mask.png) : zone « toit », jamais utilisée par une pièce


def atlas(builders, label):
    for dens in range(120, 28, -1):
        try:
            zones, used = K.pack(builders, TEX, dens)
            break
        except ValueError:
            continue
    t = time.time()
    img = K.paint(zones, TEX, CB.STYLE, dens)
    print("  %s : %d px/case (%.0f px/m), atlas rempli à %d %%, peint en %.0f s" % (label, dens, dens * 0.75, 100 * used / TEX, time.time() - t))
    return img, zones, dens


def lamp_zones(zones, vehicle):
    """Feux : (rect atlas, poly, décor, nom de zone) pour le masque et la texture des feux."""
    out = []
    for zn in zones:
        if zn["kind"] != "poly":
            continue
        p = zn["poly"]
        for d in p.decals:
            if d[0] not in ("lamp", "rlamp"):
                continue
            if d[0] == "rlamp" and d[5] != "rouge":
                continue            # clignotants et feux de gabarit orange : pas de zone
            # centre du décor en 3D (repère du véhicule : +X gauche, +Z avant)
            if d[0] == "lamp":
                cu, cv = d[1], d[2]
            else:
                cu, cv = (d[1] + d[3]) / 2, (d[2] + d[4]) / 2
            P = K.add(p.o, K.add(K.mul(p.eu, cu), K.mul(p.ev, cv)))
            side = "L" if P[0] > 0 else "R"
            if d[0] == "lamp":
                kind = "head"
            elif vehicle == "remorque":
                kind = "stop"        # une remorque n'a que les feux stop, allumés par son tracteur
            else:
                kind = "tailstop"    # tracteur : moitié haute feu arrière, moitié basse feu stop
            out.append((zn, p, d, kind, side))
    return out


def paint_lamps(zones, vehicle, W, H):
    mask = [[MASK_BG] * W for _ in range(H)]
    lights = [[(0, 0, 0, 0)] * W for _ in range(H)]
    n = 0
    for zn, p, d, kind, side in lamp_zones(zones, vehicle):
        X, Y, Wr, Hr = zn["rect"]
        dens = zn["dens"]
        for y in range(Y, Y + Hr):
            for x in range(X, X + Wr):
                a = (x - X - K.PAD + 0.5) / dens; b = (y - Y - K.PAD + 0.5) / dens
                lu, lv = (b, a) if p.rot else (a, b)
                if d[0] == "lamp":
                    inside = math.hypot(lu - d[1], lv - d[2]) < d[3] * 0.78
                    k = kind
                else:
                    inside = d[1] <= lu <= d[3] and d[2] <= lv <= d[4]
                    k = kind
                    if kind == "tailstop":
                        k = "tail" if lv < (d[2] + d[4]) / 2 else "stop"
                if inside:
                    mask[y][x] = ZONE[k + "_" + side]
                    lights[y][x] = LIT[k]
                    n += 1
    return mask, lights, n


def x_rows(builder, uscale=1.0, uoff=0.0, extra=None):
    """Triangles du .x : positions, normales, uv (retournés en x si MIROIR_X)."""
    tris = [(P3, N3, tuple((uoff + u * uscale, v) for u, v in U3)) for P3, N3, U3 in builder.transformed_tris()]
    if extra:
        tris = tris + list(extra)          # uv déjà placées (moitié B : moitié droite de l'atlas)
    V, N, UV, F = [], [], [], []
    for P3, N3, U3 in tris:
        b = len(V)
        for i in range(3):
            p, nn = P3[i], K.norm(N3[i])
            if MIROIR_X:
                p, nn = (-p[0], p[1], p[2]), (-nn[0], nn[1], nn[2])
            V.append(p); N.append(nn)
            UV.append(U3[i])
        F.append((b, b + 2, b + 1) if MIROIR_X else (b, b + 1, b + 2))
    return V, N, UV, F


def write_x(path, builder, texname, uscale=1.0, extra=None):
    sys.path.insert(0, K.REPO_SOUCOUPE)
    import make_saucer as MS
    V, N, UV, F = x_rows(builder, uscale, 0.0, extra)
    name = os.path.splitext(os.path.basename(path))[0]
    MS.write_x(path, V, F, N, UV, name)
    txt = open(path).read().replace('"%s.png"' % name, '"%s.png"' % texname)
    open(path, "w").write(txt)
    return len(F)


def rgb_rows(img):
    return [[c[:3] for c in row] for row in img]


def tag(zones, dens):
    for z in zones:
        z["dens"] = dens


# ------------------------------------------------------------------ contrôle du script contre les mesures
def controle():
    """KV_Convoy.txt dit-il la même chose que le modèle (roues, attaches, décalages des essieux) ?"""
    if not os.path.exists(SCRIPT):
        print("  contrôle : KV_Convoy.txt absent")
        return False
    src = re.sub(r"/\*.*?\*/", "", open(SCRIPT, encoding="utf-8").read(), flags=re.S)
    ok = True

    def block(text, kind, name):
        m = re.search(r"\b%s\s+%s\s*\{" % (kind, re.escape(name)), text)
        if not m:
            return None
        i = m.end(); depth = 1
        while depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0); i += 1
        return text[m.end():i - 1]

    def nums(s):
        return [float(v) for v in s.replace(",", " ").split()]

    for vname, key, att_z, att_y, r in (("KV_ArmyTractor", "tracteur", CB.FIFTH_Z, CB.FIFTH_Y, CB.TRACTOR_R),
                                        ("KV_ArmyLowboyTrailer", "remorque", CB.KINGPIN_Z, CB.KINGPIN_Y, CB.TRAILER_R)):
        vb = block(src, "vehicle", vname)
        if vb is None:
            print("  ❌ véhicule absent du script :", vname); ok = False; continue
        att = block(vb, "attachment", "trailer")
        off = nums(re.search(r"offset\s*=\s*([-\d. ]+),", att).group(1))
        if abs(off[0]) > 1e-6 or abs(off[1] - att_y) > 1e-6 or abs(off[2] - att_z) > 1e-6:
            print("  ❌ %s : attache trailer %s, modèle (0, %.2f, %.2f)" % (vname, off, att_y, att_z)); ok = False
        for wname, (x, z, model, mx) in CB.PHYS[key].items():
            wb = block(vb, "wheel", wname)
            o = nums(re.search(r"offset\s*=\s*([-\d. ]+),", wb).group(1))
            rad = float(re.search(r"radius\s*=\s*([-\d.]+)", wb).group(1))
            if abs(o[0] - x) > 1e-6 or abs(o[2] - z) > 1e-6 or abs(rad - r) > 1e-6:
                print("  ❌ %s roue %s : script %s r %.2f, modèle (%.2f, %.2f) r %.2f" % (vname, wname, o, rad, x, z, r)); ok = False
            pb = block(vb, "part", "Tire" + wname)
            mb = block(pb or "", "model", "InflatedTirePlusWheel") or ""
            fm = re.search(r"file\s*=\s*(\w+)", mb)
            om = re.search(r"offset\s*=\s*([-\d. ]+),", mb)
            want = vname + model
            mo = nums(om.group(1))[0] if om else 0.0
            if not fm or fm.group(1) != want or abs(mo - mx) > 1e-6:
                print("  ❌ %s pneu %s : modèle %s décalage %s, attendu %s %.2f" % (vname, wname, fm and fm.group(1), mo, want, mx)); ok = False
    a = CB.KINGPIN_Z - CB.FIFTH_Z
    if abs(a - round(a)) > 1e-9:
        print("  ❌ écart des origines %.2f : pas un nombre entier de cases" % a); ok = False
    print("  contrôle de KV_Convoy.txt :", "OK" if ok else "ÉCARTS")
    return ok


# ------------------------------------------------------------------ principal
def main(argv):
    if "--controle" in argv:
        return 0 if controle() else 1
    for d in (MODELS, TEXTURES):
        os.makedirs(d, exist_ok=True)
    tr = CB.build_tractor(); tl = CB.build_trailer()
    info = {"design": "B (provisoire, prototype Python)", "miroir_x": MIROIR_X}

    # ---- tracteur
    tb = [tr["body"], tr["models"]["Wheel"], tr["models"]["Axle"]]
    timg, tzones, tden = atlas(tb, "tracteur")
    tag(tzones, tden)
    tmask, tlights, nt = paint_lamps(tzones, "tracteur", TEX, TEX)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyTractor.png"), timg)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyTractor_mask.png"), tmask)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyTractor_lights.png"), tlights, alpha=True)
    tri = {}
    tri["KV_ArmyTractor"] = write_x(os.path.join(MODELS, "KV_ArmyTractor.x"), tr["body"], "KV_ArmyTractor")
    for m in ("Wheel", "Axle"):
        tri["KV_ArmyTractor" + m] = write_x(os.path.join(MODELS, "KV_ArmyTractor" + m + ".x"), tr["models"][m], "KV_ArmyTractor")

    # ---- remorque : atlas de la remorque à gauche (512 x 512), texture de la soucoupe à droite (512 x 512)
    lb = [tl["body"], tl["models"]["Wheel"], tl["models"]["Axle"]]
    limg, lzones, lden = atlas(lb, "remorque")
    tag(lzones, lden)
    sauc = [[c[:3] for c in row] for row in VP_png(VP.SAUCER_PNG)]
    full = [rgb_rows([limg[y]])[0] + sauc[y] for y in range(TEX)]
    lmask, llights, nl = paint_lamps(lzones, "remorque", 2 * TEX, TEX)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyLowboyTrailer.png"), full)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyLowboyTrailer_mask.png"), lmask)
    K.write_png(os.path.join(TEXTURES, "KV_ArmyLowboyTrailer_lights.png"), llights, alpha=True)
    # moitié B : ses uv (texture de la soucoupe) ramenées dans la moitié droite
    hb = [(P3, N3, tuple((0.5 + u * 0.5, v) for u, v in U3)) for P3, N3, U3 in tl["halfb"]]
    body = tl["body"]
    tri["KV_ArmyLowboyTrailer"] = write_x(os.path.join(MODELS, "KV_ArmyLowboyTrailer.x"), body, "KV_ArmyLowboyTrailer",
                                          uscale=0.5, extra=hb)
    for m in ("Wheel", "Axle"):
        tri["KV_ArmyLowboyTrailer" + m] = write_x(os.path.join(MODELS, "KV_ArmyLowboyTrailer" + m + ".x"), tl["models"][m],
                                                  "KV_ArmyLowboyTrailer", uscale=0.5)
    print("  feux : %d px au tracteur, %d px à la remorque" % (nt, nl))
    # triangles dessinés : caisse + un modèle par roue physique
    tw = sum(tri["KV_ArmyTractor" + v[2]] for v in CB.PHYS["tracteur"].values())
    lw = sum(tri["KV_ArmyLowboyTrailer" + v[2]] for v in CB.PHYS["remorque"].values())
    info["triangles"] = dict(tri, tracteur_total=tri["KV_ArmyTractor"] + tw,
                             remorque_total=tri["KV_ArmyLowboyTrailer"] + lw, moitie_B=len(hb),
                             remorque_sans_moitie_B=tri["KV_ArmyLowboyTrailer"] - len(hb) + lw)
    info["densite_px_par_case"] = {"tracteur": tden, "remorque": lden}
    info["mesures"] = {"sellette": [0.0, CB.FIFTH_Y, CB.FIFTH_Z], "pivot": [0.0, CB.KINGPIN_Y, CB.KINGPIN_Z],
                       "ecart_origines": CB.KINGPIN_Z - CB.FIFTH_Z, "roues": CB.PHYS,
                       "rayons": {"tracteur": CB.TRACTOR_R, "remorque": CB.TRAILER_R}}
    for nm, B in (("tracteur", tr["body"]), ("remorque", body)):
        pts = [q for p in B.polys for q in p.pts] + ([q for P3, _, _ in hb for q in P3] if nm == "remorque" else [])
        info["mesures"]["boite_" + nm] = [[round(min(q[i] for q in pts), 3), round(max(q[i] for q in pts), 3)] for i in range(3)]
    print(json.dumps(info["triangles"], ensure_ascii=False))
    print(json.dumps({k: info["mesures"][k] for k in ("boite_tracteur", "boite_remorque")}))

    if "--vite" not in argv:
        rendus(tr, tl, timg, limg, info)
    json.dump(info, open(os.path.join(HERE, "infos.json"), "w"), indent=1, ensure_ascii=False)
    return 0 if controle() else 1


def VP_png(path):
    import scene_v as S
    return S.read_png(path)


def rendus(tr, tl, timg, limg, info):
    import scene_v as S
    out = os.path.join(HERE, "rendus"); os.makedirs(out, exist_ok=True)
    ttex = [[c + (255,) for c in row] for row in timg]
    ltex = [[c + (255,) for c in row] for row in limg]
    sb = S.read_png(VP.SAUCER_PNG)

    def wheels(v, models, tex, pos, r):
        ms = []
        for wname, (x, z, model, mx) in CB.PHYS[v].items():
            ms += S.place(models[model], tex, 270, pos, [(K.I3, (x + mx, r, z))])
        return ms
    convoy = S.place(tr["body"], ttex, 270, (0, 0, 0)) + wheels("tracteur", tr["models"], ttex, (0, 0, 0), CB.TRACTOR_R)
    # la remorque est 5 cases derrière : le convoi roule vers le sud (cap 270), « derrière » = vers le nord (+Y ici)
    back = (0.0, CB.KINGPIN_Z - CB.FIFTH_Z, 0.0)
    convoy += S.place(tl["body"], ltex, 270, back) + wheels("remorque", tl["models"], ltex, back, CB.TRAILER_R)
    convoy += S.place_tris(tl["halfb"], sb, 270, back)
    pick, npick = S.vanilla_pickup(270, (3.3, 1.2, 0))
    info["pickup_vanilla_triangles"] = npick
    t = time.time()
    S.render_scene(convoy + pick, os.path.join(out, "rendu_jeu.png"), S.PX_PER_CASE_1X, ss=2, margin=20)
    S.render_rgba(convoy, os.path.join(out, "rendu_rgba.png"), S.PX_PER_CASE_1X * 1.5, ss=2)
    x0, x1, y0, y1 = S.bounds(convoy)
    S.render_scene(convoy + pick, os.path.join(SORTIE, "rendu_convoi.png"), S.PX_PER_CASE_1X * 1.6, ss=2,
                   W=900, H=560, center=((x0 + x1) / 2, (y0 + y1) / 2, 0))
    print("  rendus en %.0f s" % (time.time() - t))
    r = subprocess.run([sys.executable, "-I", "-B", STYLE, "mesure", os.path.join(out, "rendu_rgba.png"), "--type=rendu", "--json"],
                       capture_output=True, text=True)
    try:
        js = json.loads(r.stdout)
        info["pz_style_rendu"] = js[0]["note"]
        print("  pz_style, rendu du convoi : %s / 100" % js[0]["note"])
    except Exception:
        info["pz_style_rendu_brut"] = r.stdout[-1500:]
        print(r.stdout[-1500:], r.stderr[-800:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
