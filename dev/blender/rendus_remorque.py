"""Images des peintures de la remorque (0.5, branche v0.5/remorqueB) pour la page de choix : même caméra (celle du jeu,
rendus.py), même lumière, même sol pour toutes ; le tracteur B du mod attelé devant.

  blender -b --factory-startup -P dev/blender/rendus_remorque.py -- --remorque=<dossier>|mod --sortie=<dossier>
          [--tracteur=<dossier>|mod] [--vite]

--remorque : KV_ArmyLowboyTrailer.fbx, ...Wheel.fbx, ...Axle.fbx et KV_ArmyLowboyTrailer.png faits par
             convoi.py -- remorque --peinture=X --sortie=<dossier> ; « mod » : ceux du mod (la remorque d'aujourd'hui).
--tracteur : de même (par défaut « mod » : le tracteur B).
Écrit dans --sortie (images opaques sur un sol uni, ombre portée, 1 000 px de large) :
  convoi.png      le convoi entier, caméra du jeu (orthographique, 30° vers le bas, regard vers le nord-ouest), cap sud :
                  côté gauche du convoi (cadrage de rendus_variantes.py, sans le pick-up) ;
  avant.png       gros plan : avant de la remorque, col de cygne, béquilles et arrière du tracteur (même cap) ;
  arriere.png     gros plan : arrière de la remorque, rampes, cage, plaque (cap nord : l'arrière face à la caméra) ;
  jeu512.png      le convoi comme convoi.png, textures vues comme en jeu : réduites par boîtes à 512 px au plus
                  (maxVehicleTextureSize : l'atlas de la remorque 1 024 x 512 -> 512 x 256), filtre bilinéaire sans
                  mipmap, rouille Veh_Rust à 30 % sur les caisses (vehicle.frag : mix(col, rouille, rouille.a x rouille ;
                  lue aux mêmes uv : ici réduite à la taille de la texture), pas sur les roues (vehiclewheel.frag) ;
  convoi_rgba.png (fond transparent, sans sol : mesure pz_style, cadrage de rendus.py) et mesures.json.
"""
import json, os, sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import convoi_mesures as CM  # noqa: E402
import convoi_commun as C  # noqa: E402
import rendus as RD  # noqa: E402
import rendus_variantes as RV  # noqa: E402

TRAILER = "KV_ArmyLowboyTrailer"
W_IMG = RV.W_IMG


def files(arg, name):
    """(dossier des FBX, texture) d'un véhicule : « mod » ou un dossier de sortie de convoi.py."""
    if arg == "mod":
        return RD.MODELS, os.path.join(RD.TEXTURES, name + ".png")
    d = os.path.abspath(arg)
    return d, os.path.join(d, name + ".png")


def trailer(models, tex_body, tex_wheels, origin, heading):
    """La remorque (caisse avec la moitié B, roues et essieux à leurs places), comme rendus_variantes.tractor."""
    root = bpy.data.objects.new("remorque", None)
    bpy.context.scene.collection.objects.link(root)
    mb = RD.material("caisse_remorque", tex_body)
    mw = mb if tex_wheels == tex_body else RD.material("roues_remorque", tex_wheels)
    body = RD.import_fbx(os.path.join(models, TRAILER + ".fbx"), mb)
    parts = {"Wheel": RD.import_fbx(os.path.join(models, TRAILER + "Wheel.fbx"), mw),
             "Axle": RD.import_fbx(os.path.join(models, TRAILER + "Axle.fbx"), mw)}
    body.parent = root
    for wname, (x, z, model, mx) in CM.PHYS["remorque"].items():
        o = RD.instance(parts[model], "remorque_" + wname)
        o.location = C.to_blender((x + mx, CM.TRAILER_R, z))
        o.parent = root
    for m in parts.values():
        m.hide_render = True
    RD.place(root, origin, heading)
    return root


def game_textures(png, out_dir, tag, rust=0.30):
    """(caisse, roues) vues comme en jeu : réduites à 512 px au plus, la caisse avec la rouille Veh_Rust (512 x 512,
    réduite par boîtes à la taille de la texture : mêmes uv)."""
    a = RV.box_down(RV.load_np(png))
    img = bpy.data.images.load(os.path.join(RD.GAME, "textures", "Vehicles", "Veh_Rust.png"))
    r = C.img_to_np(img); bpy.data.images.remove(img)
    h, w = a.shape[:2]
    if r.shape[0] % h or r.shape[1] % w:
        raise SystemExit("Veh_Rust %s et texture %s : tailles incompatibles" % (r.shape[:2], a.shape[:2]))
    ky, kx = r.shape[0] // h, r.shape[1] // w
    r = r.reshape(h, ky, w, kx, 4).mean(axis=(1, 3))
    k = (r[..., 3] * rust)[..., None]
    body = a * (1 - k) + r[..., :3] * 255.0 * k
    pb, pw = os.path.join(out_dir, "_jeu512_%s_caisse.png" % tag), os.path.join(out_dir, "_jeu512_%s_roues.png" % tag)
    C.save_png(body, pb)
    C.save_png(a, pw)
    return pb, pw, (w, h)


def convoy(tm, tt, rm, rt, heading=270, tt_w=None, rt_w=None):
    """Le convoi attelé en ligne droite (tracteur à l'origine) ; rend (racines, origine de la remorque)."""
    back = CM.KINGPIN_Z - CM.FIFTH_Z
    org = RV.hitched_origin((0, 0, 0), heading, heading)
    t = RV.tractor(tm, tt, tt_w or tt, (0, 0, 0), heading)
    r = trailer(rm, rt, rt_w or rt, org, heading)
    assert abs((org[0] ** 2 + org[1] ** 2) ** 0.5 - back) < 1e-3
    return [t, r], org


def convoy_camera(org, heading=270):
    corners = RV.box_corners("tracteur", (0, 0, 0), heading) + RV.box_corners("remorque", org, heading)
    right, up = RD.view_axes()
    xs = [p.dot(right) for p in corners]; ys = [p.dot(up) for p in corners]
    H = int(W_IMG * 560 / 900)
    RD.camera(right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2), RD.PX_PER_CASE_1X * 1.6 * W_IMG / 900,
              W_IMG, H)


def main():
    rarg, a = RV.opt("--remorque", "mod")
    targ, _ = RV.opt("--tracteur", "mod")
    out, _ = RV.opt("--sortie")
    if not out:
        raise SystemExit("--sortie=<dossier> manque")
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    tm, tt = files(targ, RV.TRACTOR)
    rm, rt = files(rarg, TRAILER)
    S = 24 if "--vite" in a else 96
    res = {"tracteur": [tm, tt], "remorque": [rm, rt]}
    # 1. le convoi
    RD.scene(); RD.ground()
    _, org = convoy(tm, tt, rm, rt)
    convoy_camera(org)
    RV.shot(os.path.join(out, "convoi.png"), S)
    # 2. avant de la remorque et arrière du tracteur
    RD.scene(); RD.ground()
    _, org = convoy(tm, tt, rm, rt)
    corners = (RV.box_corners(None, (0, 0, 0), 270, ((-1.08, 1.08), (0.0, 2.55), (-3.19, -0.40)))
               + RV.box_corners(None, org, 270, ((-1.15, 1.15), (-0.03, 1.40), (0.30, 3.85))))
    RV.ortho_frame(corners, W_IMG, 30)
    RV.shot(os.path.join(out, "avant.png"), S)
    # 3. arrière de la remorque (cap nord : l'arrière face à la caméra)
    RD.scene(); RD.ground()
    _, org = convoy(tm, tt, rm, rt, heading=90)
    corners = RV.box_corners(None, org, 90, ((-1.15, 1.15), (-0.03, 2.00), (-6.60, -4.30)))
    RV.ortho_frame(corners, W_IMG, 30)
    RV.shot(os.path.join(out, "arriere.png"), S)
    # 4. le convoi, textures vues comme en jeu
    tb, tw, ts = game_textures(tt, out, "tracteur")
    rb, rw, rs = game_textures(rt, out, "remorque")
    res["textures_en_jeu"] = {"tracteur": ts, "remorque": rs}
    RD.scene(); RD.ground()
    _, org = convoy(tm, tb, rm, rb, tt_w=tw, rt_w=rw)
    convoy_camera(org)
    RV.shot(os.path.join(out, "jeu512.png"), S)
    for f in (tb, tw, rb, rw):
        os.remove(f)
    # 5. mesure du style : le convoi seul, sans sol (cadrage de rendus.py)
    RD.scene()
    objs, _ = convoy(tm, tt, rm, rt)
    RD.frame(objs, RD.PX_PER_CASE_1X * 1.5, margin=8)
    RD.render(os.path.join(out, "convoi_rgba.png"), S)
    res["pz_style_convoi"] = RD.style_note(os.path.join(out, "convoi_rgba.png"))
    json.dump(res, open(os.path.join(out, "mesures.json"), "w"), indent=1, ensure_ascii=False)
    print("  rendus de la remorque :", out, res)


if __name__ == "__main__":
    main()
