"""Calibrage de l'export FBX sur des véhicules vanilla (étude seulement : rien n'est copié dans le mod).

    blender -b --factory-startup -P dev/blender/calibrage.py -- [--sortie=fichier.json] [--nous]

Lit dans les fichiers du jeu 42.22.2 (media/models_X/vehicles/), sans rien écrire dans le mod :
  - ModernCarWithDoors_Martin.fbx (script vehicle_car_modern_martin.txt) : portes en maillages à part, nommés
    DoorFrontLeft_mesh, DoorFrontRight_mesh... ; masque vehicle_carmodern_mask.png ;
  - Vehicles_PickUpVan.fbx (FBX texte, pick-up qui apparaît en jeu ; Blender n'importe pas le FBX texte : lu ici) ;
    masque vehicle_pickuptruck_mask.png ;
  - vehicle_livestocktrailer.fbx (remorque à bétail, qui apparaît en jeu) et vehicle_utilitytrailer.fbx (Base.Trailer) ;
  - SportsCarWithDoors.fbx (exporté par Blender 2.79, script vehicle_car_sports_ez.txt) ;
  - ModernCarWithDoors.blend : le fichier Blender des développeurs (ouvert sans ses scripts : --factory-startup,
    jamais -y).
Pour chaque FBX : réglages globaux (axes, unité), transformations des objets (PreRotation, Lcl...), sommets bruts,
puis « espace des nœuds » = sommets passés par les transformations des objets (comme le fait le chargeur Assimp du
jeu). Dans cet espace : côté des portes et des zones « gauche » du masque, côté du capot, du timon des remorques ;
tailles comparées aux scripts (scale, extents, attaches). Avec --nous : relit aussi nos FBX (KV_*.fbx du mod).
"""
import json, math, os, sys
import bpy

GAME = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/"
                          "Project Zomboid.app/Contents/Java/media")
VEH = os.path.join(GAME, "models_X", "vehicles")
TEX = os.path.join(GAME, "textures", "Vehicles")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MOD_VEH = os.path.join(ROOT, "mod", "Contents", "mods", "KnoxVisitor", "42", "media", "models_X", "vehicles")

sys.path.insert(0, HERE)
from lecture_modeles import read_fbx, node_matrix, node_meshes, bbox, centre  # noqa: E402


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"sortie": None, "nous": False}
    for x in a:
        if x.startswith("--sortie="):
            out["sortie"] = x.split("=", 1)[1]
        elif x == "--nous":
            out["nous"] = True
    return out


# ------------------------------------------------------------------ zones du masque
ZONES = {"phare gauche": (192, 0, 0), "phare droit": (64, 0, 0), "feu arrière gauche": (0, 64, 0),
         "feu arrière droit": (0, 192, 0), "feu stop gauche": (127, 192, 0), "feu stop droit": (127, 64, 0),
         "porte avant gauche": (255, 0, 255), "porte avant droite": (0, 255, 255), "capot": (255, 0, 127)}


def mask_zones(meshes, mask_png):
    """Centre (espace des nœuds) des triangles dont le centre uv tombe sur chaque couleur de zone."""
    img = bpy.data.images.load(mask_png, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    W, H = img.size
    px = list(img.pixels)
    acc = {k: [] for k in ZONES}
    for m in meshes.values():
        for P3, U3 in m["tris"]:
            if U3[0] is None:
                continue
            u = sum(t[0] for t in U3) / 3.0; v = sum(t[1] for t in U3) / 3.0
            i = (int((v % 1.0) * H) * W + int((u % 1.0) * W)) * 4      # pixels Blender : ligne 0 en bas, comme v
            c = [int(round(px[i + j] * 255)) for j in range(3)]
            for k, col in ZONES.items():
                if all(abs(c[j] - col[j]) <= 3 for j in range(3)):
                    acc[k].append(tuple(sum(p[j] for p in P3) / 3.0 for j in range(3)))
    return {k: {"centre": centre(v), "triangles": len(v)} for k, v in acc.items() if v}


def tongue_side(P):
    """Remorque : le bout étroit (timon) est l'avant. Rend le signe de z du bout le plus étroit."""
    zs = [p[2] for p in P]; z0, z1 = min(zs), max(zs); L = z1 - z0
    w0 = max((abs(p[0]) for p in P if p[2] < z0 + 0.08 * L), default=0)
    w1 = max((abs(p[0]) for p in P if p[2] > z1 - 0.08 * L), default=0)
    return {"largeur bout -z": round(w0, 3), "largeur bout +z": round(w1, 3), "timon": "-z" if w0 < w1 else "+z"}


def summary(R):
    gs = R["global"]
    keys = ("UpAxis", "UpAxisSign", "FrontAxis", "FrontAxisSign", "CoordAxis", "CoordAxisSign", "OriginalUpAxis",
            "UnitScaleFactor")
    return {"createur": R["createur"], "global": {k: gs.get(k) for k in keys},
            "objets": {m["nom"]: {k: m[k] for k in ("type", "T", "R", "S", "Pre")} for m in R["models"].values()
                       if m["type"] in ("Mesh", "Null", "LimbNode")}}


# ------------------------------------------------------------------ études
def study_vehicle(fname, mask=None, script_scale=None, extents=None, trailer=False, body=None):
    R = read_fbx(os.path.join(VEH, fname))
    meshes = node_meshes(R)
    allp = [p for k, m in meshes.items() if body is None or k == body for p in m["P"]]
    res = summary(R)
    res["boites"] = {k: {"brute": m["brut"], "noeuds": bbox(m["P"]), "centre_noeuds": centre(m["P"])} for k, m in meshes.items()}
    res["boite_noeuds"] = bbox(allp)
    if script_scale:
        b = res["boite_noeuds"]
        size = [round((b[i][1] - b[i][0]) * script_scale, 3) for i in range(3)]
        braw = bbox([p for m in R["geoms"].values() if body is None or R["models"][m["objet"]]["nom"] == body for p in m["P"]])
        res["taille_noeuds_x_scale"] = size
        res["taille_brute_x_scale"] = sorted(round((braw[i][1] - braw[i][0]) * script_scale, 3) for i in range(3))
        res["extents_script"] = extents
    if mask:
        res["zones_masque"] = mask_zones(meshes, os.path.join(TEX, mask))
    if trailer:
        res["timon"] = tongue_side(allp)
    return res


def blender_import(fname):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(VEH, fname))
    out = {}
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            out[ob.name] = centre([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
    return out


def study_blend(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    out = {}
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and len(ob.data.vertices):
            out[ob.name] = {"centre": centre([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices]),
                            "rotation": [round(math.degrees(a), 2) for a in ob.rotation_euler],
                            "scale": [round(a, 4) for a in ob.scale]}
    return out


def sign(v):
    return "-" if v < 0 else "+"


def verdict(out):
    """Résumé : dans l'espace des nœuds, de quel côté sont l'avant et la gauche ?"""
    lines = []
    m = out["voiture_martin"]
    lines.append("Martin : porte avant gauche x %s, droite x %s ; capot z %s" % (
        sign(m["boites"]["DoorFrontLeft_mesh"]["centre_noeuds"][0]), sign(m["boites"]["DoorFrontRight_mesh"]["centre_noeuds"][0]),
        sign(m["boites"]["Hood_mesh"]["centre_noeuds"][2])))
    for k in ("voiture_martin", "pickup_van"):
        z = out[k].get("zones_masque", {})
        for nm in ("phare gauche", "phare droit", "porte avant gauche", "porte avant droite", "capot"):
            if nm in z:
                c = z[nm]["centre"]
                lines.append("%s : zone « %s » du masque en x %s%.2f, z %s%.2f" % (k, nm, sign(c[0]), abs(c[0]), sign(c[2]), abs(c[2])))
    sp = out["voiture_sport_blender"]["boites"]
    lines.append("SportsCar (Blender 2.79) : porte gauche x %s, capot z %s" % (sign(sp["DoorFrontLeft_obj"]["centre_noeuds"][0]),
                                                                              sign(sp["Hood_obj"]["centre_noeuds"][2])))
    for k in ("remorque_betail", "remorque_utilitaire"):
        lines.append("%s : timon (avant) en %s ; taille noeuds x scale %s, brute x scale %s ; extents du script %s" % (
            k, out[k]["timon"]["timon"], out[k]["taille_noeuds_x_scale"], out[k]["taille_brute_x_scale"], out[k]["extents_script"]))
    for k in ("voiture_martin", "pickup_van"):
        lines.append("%s (caisse) : taille noeuds x scale %s ; extents du script %s ; avant/arrière du maillage en z %s" % (
            k, out[k]["taille_noeuds_x_scale"], out[k]["extents_script"], out[k]["boite_noeuds"][2]))
    lines.append("pickup_van : attache « trailer » du script z -1,1813 / 0,008 = noeuds z +147,7 (arrière) ; roues avant z +0,7637 / 0,008 = noeuds z -95,5")
    return lines


def main():
    a = args()
    out = {}
    out["voiture_martin"] = study_vehicle("ModernCarWithDoors_Martin.fbx", "vehicle_carmodern_mask.png", 0.01, [0.93, 0.64, 2.31],
                                          body="Vehicles_ModernCar_mesh")
    out["pickup_van"] = study_vehicle("Vehicles_PickUpVan.fbx", "vehicle_pickuptruck_mask.png", 0.008, [0.8681, 0.6264, 2.2308])
    out["voiture_sport_blender"] = study_vehicle("SportsCarWithDoors.fbx")
    out["remorque_betail"] = study_vehicle("vehicle_livestocktrailer.fbx", None, 0.4, [1.1152, 0.8848, 2.1818], trailer=True)
    out["remorque_utilitaire"] = study_vehicle("vehicle_utilitytrailer.fbx", "vehicle_utilitytrailer_mask.png", 0.01,
                                               [0.6264, 0.2198, 0.9341], trailer=True)
    out["import_blender_martin"] = blender_import("ModernCarWithDoors_Martin.fbx")
    out["blend_developpeurs"] = study_blend(os.path.join(VEH, "ModernCarWithDoors.blend"))
    if a["nous"] and os.path.isdir(MOD_VEH):
        for f in sorted(os.listdir(MOD_VEH)):
            if f.endswith(".fbx"):
                R = read_fbx(os.path.join(MOD_VEH, f))
                meshes = node_meshes(R)
                res = summary(R)
                res["boite_noeuds"] = bbox([p for mm in meshes.values() for p in mm["P"]])
                res["triangles"] = sum(len(mm["tris"]) for mm in meshes.values())
                out["nous_" + f] = res
    out["verdict"] = verdict(out)
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=str)
    if a["sortie"]:
        open(a["sortie"], "w").write(txt)
    print("\n".join(out["verdict"]))


main()
