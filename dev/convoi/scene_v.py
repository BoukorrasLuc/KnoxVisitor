"""Rendus des prototypes de véhicules à la caméra du jeu (Python standard).

Monde : X = est, Y = nord, Z = haut, 1 unité = 1 case. Caméra de Project Zomboid : orthographique, 30° vers le bas,
regard vers le nord-ouest (on voit les faces sud et est ; le nord est en haut à droite de l'écran, comme en jeu :
IsoUtils.XToScreen = (x - y) * 64, YToScreen = (x + y) * 32 en tuiles 2x).
Le rendu de scène (herbe quadrillée en cases, ombre portée) est celui de KnoxVisitor/dev/soucoupe/scene.py (lu
seulement) ; le rendu RGBA (fond transparent) sert aux mesures de pz_style.py.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit as K  # noqa: E402
REPO = os.path.join(os.path.dirname(HERE), "soucoupe")
sys.path.insert(0, REPO)
from rendu3d import Mesh, iso_view, apply, unit  # noqa: E402
import scene  # noqa: E402
import fbx_txt  # noqa: E402
sys.path.insert(0, os.path.expanduser("~/.claude/skills/pz-mod-docs/scripts"))
import pz_style  # noqa: E402


def read_png(path):
    """Tout PNG (gris, palette, RVB, RVBA) -> lignes de (r, g, b, a)."""
    w, h, b = pz_style.read_png(path)
    return [[tuple(b[(y * w + x) * 4:(y * w + x) * 4 + 4]) for x in range(w)] for y in range(h)]

GAME = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media")
VIEW = iso_view(315.0, 30.0)               # regard vers le nord-ouest
SUN = (0.30, -0.55, 0.78)                  # soleil haut, au sud-sud-est : faces sud et est éclairées (jour)
# Une case fait 64 px de large à l'écran sur ces scènes (vue de loin). Au zoom 1 de B42 (tuiles 2x), elle en fait 128 :
# IsoUtils.XToScreen = (x - y) * 64, YToScreen = (x + y) * 32 (projectzomboid.jar 42.22.2, lu avec jdis.py).
PX_PER_CASE_1X = 64 / (2 * math.cos(math.radians(45)))


def veh_to_world(heading_deg):
    """Matrice repère véhicule (+X gauche, +Y haut, +Z avant) -> monde, l'avant vers heading (0 = est, 90 = nord,
    180 = ouest, 270 = sud)."""
    a = math.radians(heading_deg)
    f = (math.cos(a), math.sin(a), 0.0)      # avant
    l = (-math.sin(a), math.cos(a), 0.0)     # gauche
    return ((l[0], 0.0, f[0]), (l[1], 0.0, f[1]), (l[2], 1.0, f[2]))


def mesh_from_tris(tris, tex, M, t):
    P, N, UV, T = [], [], [], []
    for P3, N3, U3 in tris:
        b = len(P)
        for i in range(3):
            P.append(K.add(K.mat_apply(M, P3[i]), t)); N.append(K.norm(K.mat_apply(M, N3[i]))); UV.append(U3[i])
        T.append((b, b + 1, b + 2))
    return Mesh(P, N, T, UV, tex)


def place(builder, tex, heading, pos, inst=None):
    """Maillage monde d'un builder (inst : liste de (M, t) dans le repère du véhicule, pour les roues)."""
    M = veh_to_world(heading)
    out = []
    for (Mi, ti) in (inst or [(K.I3, (0, 0, 0))]):
        tris = builder.transformed_tris(Mi, ti)
        out.append(mesh_from_tris(tris, tex, M, pos))
    return out


def load_x_mesh(xpath, png, Mv=K.I3, tv=(0, 0, 0)):
    """Un .x (repère véhicule) -> triangles (pour place_tris)."""
    sys.path.insert(0, REPO)
    from rendu3d import parse_x
    v, f, n, nf, uv = parse_x(xpath)
    tris = []
    for fi, face in enumerate(f):
        nface = nf[fi] if nf else face
        for k in range(1, len(face) - 1):
            ids = (face[0], face[k], face[k + 1]); nids = (nface[0], nface[k], nface[k + 1])
            tris.append((tuple(K.add(K.mat_apply(Mv, v[i]), tv) for i in ids), tuple(K.mat_apply(Mv, n[j]) for j in nids),
                         tuple(uv[i] for i in ids)))
    return tris, read_png(png), len(tris)


def place_tris(tris, tex, heading, pos):
    return [mesh_from_tris(tris, tex, veh_to_world(heading), pos)]


# ------------------------------------------------------------------ pick-up vanilla (référence d'échelle)
def vanilla_pickup(heading, pos, which="camo"):
    """PickUpVan_Camo (Vehicles_PickUpVan.fbx, texture vehicle_pickupshell_camo, 910 triangles) et ses 4 roues
    (Vehicle_Wheel.txt, 48 triangles). Échelles du script : maillage x 0,008, véhicule x 1,82 ; roues aux places du
    script (vehicle_pickupvan_template.txt:47-74). Hauteur de caisse posée à vue (roues au sol)."""
    fbx = os.path.join(GAME, "models_X/vehicles/Vehicles_PickUpVan.fbx")
    texp = os.path.join(GAME, "textures/Vehicles/vehicle_pickupshell_camo.png")
    g = fbx_txt.load(fbx)[0]
    _, Pc, UVc, T = g
    s = 0.008 * 1.82
    zmin = min(p[2] for p in Pc)
    lift = 0.30                                   # bas de caisse à 0,30 case du sol (à vue)
    tris = []
    for a, b, c in T:
        pts = []
        for i in (a, b, c):
            x, y, z = Pc[i]
            pts.append((-x * s, (z - zmin) * s + lift, y * s))     # fichier : x largeur, y longueur (+y avant), z haut
        n = K.newell(pts)
        tris.append((tuple(pts), (n, n, n), (UVc[a], UVc[b], UVc[c])))
    tex = read_png(texp)
    out = place_tris(tris, tex, heading, pos)
    wg = fbx_txt.load_pzmesh(os.path.join(GAME, "models/Vehicle_Wheel.txt"))[0]
    wtex = read_png(os.path.join(GAME, "textures/Vehicles/vehicle_wheel.png"))
    for wx, wz in ((0.3462, 0.7637), (-0.3462, 0.7637), (0.3462, -0.5879), (-0.3462, -0.5879)):
        wt = []
        for a, b, c in wg[3]:
            pts = []
            for i in (a, b, c):
                x, y, z = wg[1][i]
                xx = x * 1.82 * (1 if wx > 0 else -1)
                pts.append((wx * 1.82 + xx, 0.15 * 1.82 + y * 1.82, wz * 1.82 + z * 1.82))
            n = K.newell(pts)
            if wx < 0:
                pts = pts[::-1]; n = K.newell(pts)
            wt.append((tuple(pts), (n, n, n), (wg[2][a], wg[2][b], wg[2][c])[::(-1 if wx < 0 else 1)]))
        out += place_tris(wt, wtex, heading, pos)
    return out, len(T) + 4 * len(wg[3])


# ------------------------------------------------------------------ rendus
def bounds(meshes):
    pts = [apply(VIEW, p) for m in meshes for p in m.P]
    return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def render_scene(meshes, out, scale, W=None, H=None, margin=24, ss=2, center=None):
    x0, x1, y0, y1 = bounds(meshes)
    if W is None:
        W = int((x1 - x0) * scale) + 2 * margin
    if H is None:
        H = int((y1 - y0) * scale) + 2 * margin
    c = center or ((x0 + x1) / 2, (y0 + y1) / 2, 0)
    img = scene.render_scene(meshes, VIEW, W, H, scale, c, unit(SUN), ss=ss, grid=True, shadow=True)
    K.write_png(out, img)
    return W, H


def render_rgba(meshes, out, scale, margin=8, ss=2):
    """Rendu sans sol, fond transparent (pour pz_style.py mesure --type=rendu)."""
    import rendu_rgba
    x0, x1, y0, y1 = bounds(meshes)
    W = int((x1 - x0) * scale) + 2 * margin; H = int((y1 - y0) * scale) + 2 * margin
    Wd, Hd, buf = rendu_rgba.render_rgba(meshes, VIEW, W, H, scale, ((x0 + x1) / 2, (y0 + y1) / 2, 0), unit(SUN), ss=ss)
    img = [[tuple(buf[(y * Wd + x) * 4:(y * Wd + x) * 4 + 4]) for x in range(Wd)] for y in range(Hd)]
    K.write_png(out, img, alpha=True)
    return W, H
