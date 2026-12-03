"""Images des variantes d'aspect du tracteur (0.5, branche v0.5/esthetique) pour la page de choix : même caméra, même
lumière, même sol pour toutes les variantes.

  blender -b --factory-startup -P dev/blender/rendus_variantes.py -- --modeles=<dossier>|mod --sortie=<dossier> [--vite]

--modeles : KV_ArmyTractor.fbx, ...Wheel.fbx, ...Axle.fbx et KV_ArmyTractor.png faits par
            convoi.py -- tracteur --style=X --sortie=<dossier> ; « mod » : ceux du mod (le tracteur d'aujourd'hui).
            La remorque vient toujours du mod (inchangée).
Écrit dans --sortie (images opaques sur un sol uni, ombre portée, environ 1 000 px de large) :
  convoi.png     le convoi entier à la caméra du jeu (orthographique, 30° vers le bas, rendus.py), pick-up vanilla à
                 côté pour l'échelle (rendu seulement) ;
  tracteur.png   gros plan du tracteur, même angle (cadrage de docs/images/rendu_tracteur.png, plus grand) ;
  jeu512.png     le même gros plan, texture vue comme en jeu : réduite par boîtes à 512 px au plus
                 (maxVehicleTextureSize), filtrage bilinéaire sans mipmap, rouille Veh_Rust à 30 % sur la caisse
                 (vehicle.frag : mix(col, rouille, rouille.a x rouille du véhicule) ; vehiclewheel.frag : pas de rouille
                 sur les roues) ;
  face.png       trois quarts avant gauche, vue basse (perspective) ;
  virage60.png   le convoi attelé en virage serré, remorque tournée de 60° autour de la sellette (vers la droite du
                 tracteur : l'avant du col de cygne passe derrière le côté gauche de la cabine), caméra du jeu, cadré sur
                 la cabine et le col de cygne (convoi_tracteur_variantes.NECK) ;
  tracteur_rgba.png (fond transparent, sans sol : mesure pz_style) et mesures.json.
Le cadrage vient des boîtes ★ du convoi (convoi_mesures.BOX), pas des maillages : il est le même pour toutes les
variantes.
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import convoi_mesures as CM  # noqa: E402
import convoi_commun as C  # noqa: E402
import rendus as RD  # noqa: E402

TRACTOR = "KV_ArmyTractor"
GROUND = (152, 148, 138)          # sol uni, gris chaud (entre l'asphalte et le gravier du jeu)
W_IMG = 1000


def opt(name, default=None):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return next((x.split("=", 1)[1] for x in a if x.startswith(name + "=")), default), a


# ------------------------------------------------------------------ textures
def load_np(path):
    img = bpy.data.images.load(path)
    a = C.img_to_np(img)[..., :3] * 255.0          # ligne 0 = bas
    bpy.data.images.remove(img)
    return a


def box_down(a, size=512):
    """Réduction par boîtes (moyenne) jusqu'à size px au plus (maxVehicleTextureSize)."""
    h, w = a.shape[:2]
    k = max(1, max(h, w) // size)
    if k == 1:
        return a
    return a[:h - h % k, :w - w % k].reshape(h // k, k, w // k, k, -1).mean(axis=(1, 3))


def game_textures(png, out_dir, rust=0.30):
    """(caisse, roues) : la texture réduite à 512, la caisse avec la rouille Veh_Rust du jeu (mêmes uv)."""
    a = box_down(load_np(png))
    img = bpy.data.images.load(os.path.join(RD.GAME, "textures", "Vehicles", "Veh_Rust.png"))
    r = C.img_to_np(img); bpy.data.images.remove(img)
    if r.shape[:2] != a.shape[:2]:
        raise SystemExit("Veh_Rust %s et texture %s : tailles différentes" % (r.shape[:2], a.shape[:2]))
    k = (r[..., 3] * rust)[..., None]
    body = a * (1 - k) + r[..., :3] * 255.0 * k
    pb, pw = os.path.join(out_dir, "_jeu512_caisse.png"), os.path.join(out_dir, "_jeu512_roues.png")
    C.save_png(body, pb)
    C.save_png(a, pw)
    return pb, pw


# ------------------------------------------------------------------ véhicules
def tractor(models, tex_body, tex_wheels, origin, heading):
    root = bpy.data.objects.new("tracteur", None)
    bpy.context.scene.collection.objects.link(root)
    mb = RD.material("caisse", tex_body)
    mw = mb if tex_wheels == tex_body else RD.material("roues", tex_wheels)
    body = RD.import_fbx(os.path.join(models, TRACTOR + ".fbx"), mb)
    parts = {"Wheel": RD.import_fbx(os.path.join(models, TRACTOR + "Wheel.fbx"), mw),
             "Axle": RD.import_fbx(os.path.join(models, TRACTOR + "Axle.fbx"), mw)}
    body.parent = root
    for wname, (x, z, model, mx) in CM.PHYS["tracteur"].items():
        o = RD.instance(parts[model], "tracteur_" + wname)
        o.location = Vector(C.to_blender((x + mx, CM.TRACTOR_R, z)))
        o.parent = root
    for m in parts.values():
        m.hide_render = True
    RD.place(root, origin, heading)
    return root


def to_world(p, origin, heading):
    """Point du repère du script d'un véhicule posé à origin, cap heading (rendus.place) -> monde Blender."""
    q = Vector(C.to_blender(p))
    a = math.radians(heading - 90)
    return Vector((q.x * math.cos(a) - q.y * math.sin(a), q.x * math.sin(a) + q.y * math.cos(a), q.z)) + Vector(origin)


def hitched_origin(t_origin, t_heading, r_heading):
    """Origine de la remorque attelée (pivot sur la sellette) pour un cap donné."""
    kp = to_world((0, CM.FIFTH_Y, CM.FIFTH_Z), t_origin, t_heading)
    kr = to_world((0, CM.KINGPIN_Y, CM.KINGPIN_Z), (0, 0, 0), r_heading)
    return tuple(kp - kr)


def box_corners(key, origin, heading, box=None):
    (x0, x1), (y0, y1), (z0, z1) = box or CM.BOX[key]
    a = math.radians(heading - 90)
    out = []
    for X in (x0, x1):
        for Y in (y0, y1):
            for Z in (z0, z1):
                p = Vector(C.to_blender((X, Y, Z)))
                q = Vector((p.x * math.cos(a) - p.y * math.sin(a), p.x * math.sin(a) + p.y * math.cos(a), p.z))
                out.append(q + Vector(origin))
    return out


def ortho_frame(corners, W, margin):
    right, up = RD.view_axes()
    xs = [p.dot(right) for p in corners]; ys = [p.dot(up) for p in corners]
    ppu = (W - 2 * margin) / (max(xs) - min(xs))
    H = int(round((max(ys) - min(ys)) * ppu)) + 2 * margin
    center = right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2)
    RD.camera(center, ppu, W, H)
    return W, H


def face_camera(corners, W=W_IMG, H=640, az=36.0, el=7.0, lens=60.0):
    """Perspective, trois quarts avant gauche (gauche du véhicule = -X de Blender), vue basse ; distance réglée pour
    que la boîte du tracteur remplisse 90 % de la largeur."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam = bpy.data.cameras.new("camera_face"); cam.lens = lens; cam.clip_end = 300
    co = bpy.data.objects.new("camera_face", cam); sc.collection.objects.link(co)
    sc.camera = co
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    target = sum(corners, Vector()) / len(corners)
    target.z = 1.05
    d = Vector((-math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)),
                math.sin(math.radians(el))))
    dist = 12.0
    for _ in range(12):
        co.location = target + d * dist
        co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        ps = [world_to_camera_view(sc, co, p) for p in corners]
        span = max(p.x for p in ps) - min(p.x for p in ps)
        vspan = max(p.y for p in ps) - min(p.y for p in ps)
        dist *= max(span / 0.90, vspan / 0.88)
    # recentrer (décalage de l'objectif)
    ps = [world_to_camera_view(sc, co, p) for p in corners]
    cx = (max(p.x for p in ps) + min(p.x for p in ps)) / 2; cy = (max(p.y for p in ps) + min(p.y for p in ps)) / 2
    cam.shift_x = (cx - 0.5); cam.shift_y = (cy - 0.5) * H / W
    return co


def sun_face():
    so = bpy.data.objects.get("soleil")
    so.rotation_euler = Vector((-0.50, 0.45, 0.74)).to_track_quat("Z", "Y").to_euler()


# ------------------------------------------------------------------ rendu opaque
def composite(rgba_png, out_png):
    img = bpy.data.images.load(rgba_png)
    a = C.img_to_np(img); bpy.data.images.remove(img)
    al = a[..., 3:4]
    rgb = a[..., :3] * 255.0 * al + np.asarray(GROUND, np.float32) * (1 - al)
    C.save_png(rgb, out_png)
    os.remove(rgba_png)


def shot(path, S, with_ground=True):
    if not with_ground:
        return RD.render(path, S)
    tmp = path[:-4] + "_tmp.png"
    RD.render(tmp, S)
    composite(tmp, path)
    return path


def main():
    models, _ = opt("--modeles", "mod")
    out, a = opt("--sortie")
    if not out:
        raise SystemExit("--sortie=<dossier> manque")
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    if models == "mod":
        models = RD.MODELS
        tex = os.path.join(RD.TEXTURES, TRACTOR + ".png")
    else:
        models = os.path.abspath(models)
        tex = os.path.join(models, TRACTOR + ".png")
    S = 24 if "--vite" in a else 96
    back = CM.KINGPIN_Z - CM.FIFTH_Z
    res = {"modeles": models, "texture": tex}
    # 1. le convoi (et le pick-up vanilla pour l'échelle)
    RD.scene(); RD.ground()
    tractor(models, tex, tex, (0, 0, 0), 270)
    RD.vehicle("remorque", (0, back, 0), 270)
    RD.pickup((3.3, 1.2, 0), 270)
    corners = box_corners("tracteur", (0, 0, 0), 270) + box_corners("remorque", (0, back, 0), 270)
    right, up = RD.view_axes()
    xs = [p.dot(right) for p in corners]; ys = [p.dot(up) for p in corners]
    H = int(W_IMG * 560 / 900)
    RD.camera(right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2), RD.PX_PER_CASE_1X * 1.6 * W_IMG / 900,
              W_IMG, H)
    shot(os.path.join(out, "convoi.png"), S)
    # 1 bis. virage serré : remorque à 60° autour de la sellette
    RD.scene(); RD.ground()
    tractor(models, tex, tex, (0, 0, 0), 270)
    org = hitched_origin((0, 0, 0), 270, 330)
    RD.vehicle("remorque", org, 330)
    neck = ((-1.0, 1.0), (1.02, 1.26), (CM.KINGPIN_Z - 1.55, CM.KINGPIN_Z + 0.55))
    ortho_frame(box_corners("tracteur", (0, 0, 0), 270) + box_corners(None, org, 330, neck), W_IMG, 30)
    shot(os.path.join(out, "virage60.png"), S)
    # 2. gros plan, texture telle quelle ; 3. le même, texture vue en jeu ; 4. mesure (sans sol)
    tb, tw = game_textures(tex, out)
    corners = box_corners("tracteur", (0, 0, 0), 270)
    for name, (t1, t2), ground in (("tracteur.png", (tex, tex), True), ("jeu512.png", (tb, tw), True),
                                   ("tracteur_rgba.png", (tex, tex), False)):
        RD.scene()
        if ground:
            RD.ground()
        tractor(models, t1, t2, (0, 0, 0), 270)
        ortho_frame(corners, W_IMG, 30)
        shot(os.path.join(out, name), S, ground)
    res["pz_style_tracteur"] = RD.style_note(os.path.join(out, "tracteur_rgba.png"))
    # 5. trois quarts avant, vue basse
    RD.scene(); RD.ground(); sun_face()
    tractor(models, tex, tex, (0, 0, 0), 90)
    face_camera(box_corners("tracteur", (0, 0, 0), 90))
    shot(os.path.join(out, "face.png"), S)
    for f in ("_jeu512_caisse.png", "_jeu512_roues.png"):
        os.remove(os.path.join(out, f))
    json.dump(res, open(os.path.join(out, "mesures.json"), "w"), indent=1, ensure_ascii=False)
    print("  rendus des variantes :", out, res)


if __name__ == "__main__":
    main()
