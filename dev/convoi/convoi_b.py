"""Le convoi B « Le lourd » de Knox Visitor 0.2.0 : MODÈLES PROVISOIRES (prototype Python, design choisi par le joueur).

Règle du joueur du 2026-12-01 : les modèles 3D se font avec Blender. Ce fichier garde le prototype B (fait en Python
par la session du 2026-12-01, scratchpad vehicule/outils/designs.py) avec seulement les corrections nécessaires au
premier essai en jeu :
  - roues : un modèle de roue simple (avant) et un modèle d'« essieu entier » (les deux côtés, roues jumelées) par
    roue physique arrière ; la remorque a aussi un modèle « paire jumelée » pour les deux roues physiques de son
    premier essieu (voir PHYS ci-dessous) ;
  - roue de secours dans la caisse du tracteur (plus une roue posée à part) ;
  - remorque recalée : son pivot (attache « trailer ») à z = +3,30, pour que l'écart entre les deux origines soit
    de 5 cases tout rond (1,70 + 3,30) : le serveur pose les deux véhicules au coin d'une case (addVehicleDebug) ;
  - moitié B intégrée au maillage de la remorque (ses uv vont dans la moitié droite de l'atlas 1024 x 512).
Les modèles finaux seront refaits dans Blender d'après la fiche de docs/convoi.md (« Fiche pour le modèle Blender »).

Repère (celui du jeu, docs/convoi.md) : unités = cases, +X = gauche (côté conducteur), +Y = haut, +Z = avant ;
sol à y = 0 (véhicule au repos), origine au milieu du tracteur, et à 3,30 cases derrière le pivot pour la remorque.
Tout est dessiné ici (formes simples, inventées) ; rien n'est repris d'un véhicule réel, d'un jeu ou d'un mod.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit as K  # noqa: E402
import vparts as VP  # noqa: E402
from vparts import faces, add, text, lamp  # noqa: E402

# ------------------------------------------------------------------ mesures qui comptent pour le jeu (cases)
# Elles sont recopiées dans media/scripts/KnoxVisitor/KV_Convoy.txt ; faire.py vérifie que les deux disent pareil.
FIFTH_Z, FIFTH_Y = -1.70, 1.02          # sellette du tracteur (attache « trailer » du tracteur)
KINGPIN_Z, KINGPIN_Y = 3.30, 1.02       # pivot de la remorque (attache « trailer » de la remorque)
TRAILER_SHIFT = KINGPIN_Z - 4.55        # le prototype avait son pivot à z = +4,55
TRACTOR_R, TRAILER_R = 0.46, 0.27       # rayons des roues
# Roues physiques (4 au plus par véhicule) : nom -> (x, z, modèle, décalage x du modèle). Le modèle d'une roue
# physique est posé au centre de cette roue (BaseVehicle.updateTransform : roue en -offset.x, puis le décalage du
# modèle de la pièce) ; un essieu entier posé sur une roue physique décalée en x se recentre par ce décalage.
PHYS = {
    "tracteur": {
        "FrontLeft": (0.80, 2.15, "Wheel", 0.0),
        "FrontRight": (-0.80, 2.15, "Wheel", 0.0),
        "RearLeft": (0.70, -1.35, "Axle", -0.70),       # 1er essieu arrière, roue physique à gauche
        "RearRight": (-0.70, -2.42, "Axle", 0.70),      # 2e essieu arrière, roue physique à droite
    },
    "remorque": {
        "FrontLeft": (0.72, -3.85 + TRAILER_SHIFT, "Wheel", 0.0),    # 1er essieu : une paire jumelée de chaque côté
        "FrontRight": (-0.72, -3.85 + TRAILER_SHIFT, "Wheel", 0.0),
        "RearLeft": (0.72, -4.43 + TRAILER_SHIFT, "Axle", -0.72),    # 2e essieu entier
        "RearRight": (-0.72, -5.01 + TRAILER_SHIFT, "Axle", 0.72),   # 3e essieu entier
    },
}


def sides(B, c, half, mat, **kw):
    return faces(B.box(c, half, mat, **kw))


def door(p_side, z_front, z_back, y_top, y_bot, handle_z, sgn):
    """Joint de porte et poignée sur une face de côté (sgn = +1 gauche, -1 droite)."""
    x = p_side.pts[0][0]
    add(p_side, "seam", (x, y_top, z_front), (x, y_bot, z_back))
    add(p_side, "rect", (x, y_top - 0.42, handle_z), (x, y_top - 0.46, handle_z - 0.12), "od2")


def window(B, x, z0, z1, y0, y1, sgn):
    xx = x + sgn * 0.004
    B.poly([(xx, y0, z0), (xx, y0, z1), (xx, y1, z1), (xx, y1, z0)], "vitre", outward=(sgn, 0, 0), dirt=0.3, wear=0)


def window_front(B, z, x0, x1, y0, y1, sgn=1):
    zz = z + sgn * 0.004
    B.poly([(x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz)], "vitre", outward=(0, 0, sgn), dirt=0.3, wear=0)


# ------------------------------------------------------------------ roues
def tire(B, xc, w, r, n, faces_out, M=K.I3, t=(0, 0, 0), rim=0.56, hub=0.22):
    """Un pneu d'axe X centré en (xc, 0, 0) dans le repère de la roue, puis M, t. faces_out : flancs à dessiner
    avec la jante (+1 = côté +X, -1 = côté -X)."""
    def T(p): return K.add(K.mat_apply(M, p), t)
    p0 = T((xc - w / 2, 0.0, 0.0)); p1 = T((xc + w / 2, 0.0, 0.0))
    B.cyl(p0, p1, r, "pneu", n=n, caps=False, phase=0.5)
    for s in faces_out:
        x = xc + s * w / 2
        pts = [T((x, r * math.sin(2 * math.pi * (i + 0.5) / n), r * math.cos(2 * math.pi * (i + 0.5) / n))) for i in range(n)]
        B.poly(pts, "pneu", outward=K.mat_apply(M, (s, 0, 0)), decals=[("wheel", rim, hub, "od")], wear=0.0)


def single_wheel(name, r, w, n=12):
    """Roue simple, jante des deux côtés (le même modèle sert à gauche et à droite)."""
    B = K.Builder(name)
    tire(B, 0.0, w, r, n, (1, -1))
    return B


def dual_pair(B, xc, r, w, gap, n, M=K.I3, t=(0, 0, 0)):
    """Paire jumelée centrée en xc : jante sur les deux flancs extérieurs de la paire."""
    tire(B, xc + (w + gap) / 2, w, r, n, (1,), M, t)
    tire(B, xc - (w + gap) / 2, w, r, n, (-1,), M, t)


def axle(name, r, w, gap, track, n, tube_r):
    """Essieu entier : une paire jumelée de chaque côté (x = +-track), tube d'essieu et nez de pont (cylindres
    d'axe X : ils tournent avec la roue sans que cela se voie)."""
    B = K.Builder(name)
    for s in (1, -1):
        dual_pair(B, s * track, r, w, gap, n)
    inner = track - w - gap / 2 - 0.01
    B.cyl((-inner, 0, 0), (inner, 0, 0), tube_r, "graisse", n=8, caps=False)
    B.cyl((-0.16, 0, 0), (0.16, 0, 0), tube_r * 2.4, "od2", n=8)
    return B


# ------------------------------------------------------------------ le tracteur M-994
def build_tractor():
    T = K.Builder("KV_ArmyTractor")
    for sx in (1, -1):
        T.box((sx * 0.38, 0.66, -0.05), (0.07, 0.10, 3.10), "od2", skip=("-y",))
    fb = sides(T, (0, 0.68, 3.08), (1.00, 0.16, 0.12), "od", skip=("-y",))
    text(fb["+z"], "J-07", (-0.92, 0.80, 3.20), 0.08)
    text(fb["+z"], "HQ-3", (0.55, 0.80, 3.20), 0.08)
    T.cyl((-0.34, 0.66, 3.25), (0.34, 0.66, 3.25), 0.09, "acier2", n=8)          # treuil
    for sg in (1, -1):
        T.box((sg * 0.62, 0.62, 3.24), (0.05, 0.05, 0.05), "rouille")             # crochets
    hood = T.prism([(3.00, 0.84), (3.00, 1.62), (2.92, 1.68), (1.20, 1.72), (1.20, 0.84)], -0.72, 0.72, "od", skip_edges=(3, 4))
    hf = faces(hood)
    add(hf["+z"], "grille", (-0.60, 1.52, 3.00), (0.60, 0.92, 3.00), 12)
    for sg in (1, -1):
        hs = hf["+x" if sg > 0 else "-x"]
        add(hs, "seam", (sg * 0.72, 1.62, 2.9), (sg * 0.72, 0.95, 1.30))
        add(hs, "hgrille", (sg * 0.72, 1.50, 1.75), (sg * 0.72, 1.20, 1.40), 6)
        add(hs, "dots", (sg * 0.72, 1.58, 2.85), (sg * 0.72, 1.58, 1.35), 0.25, 0.02)
    text(hf["+x"], "U.S. ARMY", (0.72, 1.45, 2.75), 0.10)
    top = [p for p in hood if p.n[1] > 0.9][0]
    add(top, "seam", (0.70, 1.72, 2.88), (-0.70, 1.72, 1.32))
    for sx in (-0.45, 0.45):                                                      # pare-buffle
        T.box((sx, 1.22, 3.10), (0.035, 0.40, 0.035), "od2")
    T.box((0, 1.58, 3.10), (0.50, 0.035, 0.035), "od2")
    for sg in (1, -1):                                                            # ailes, phares
        T.box((sg * 0.86, 1.12, 2.15), (0.17, 0.025, 0.88), "od", skip=("-y",))
        if sg > 0:
            T.prism([(3.03, 0.84), (3.03, 1.12), (2.92, 1.15), (2.80, 0.84)], 0.69, 1.03, "od")
        else:
            T.prism([(3.03, 0.84), (3.03, 1.12), (2.92, 1.15), (2.80, 0.84)], -1.03, -0.69, "od")
        hl = sides(T, (sg * 0.86, 1.25, 2.96), (0.14, 0.10, 0.07), "od")
        lamp(hl["+z"], (sg * 0.88, 1.25, 3.03), 0.075)                            # phare (zone du masque : avant)
        add(hl["+z"], "rlamp", (sg * 0.74, 1.32, 3.03), (sg * 0.78, 1.18, 3.03), "ambre")
    cab = sides(T, (0, 1.62, 0.45), (0.94, 0.62, 0.75), "od", skip=("-y",))       # cabine
    for sg in (1, -1):
        s = cab["+x" if sg > 0 else "-x"]
        door(s, 1.12, 0.10, 2.15, 1.05, 0.30, sg)
        window(T, sg * 0.94, 0.20, 1.02, 1.62, 2.10, sg)
        T.box((sg * 1.03, 1.80, 1.22), (0.025, 0.17, 0.08), "od2")
        T.box((sg * 0.98, 1.80, 1.22), (0.05, 0.012, 0.012), "od2")
        T.box((sg * 0.92, 0.80, 0.70), (0.08, 0.02, 0.22), "acier2")
        T.box((sg * 0.92, 0.95, 0.70), (0.08, 0.02, 0.22), "acier2")
        T.box((sg * 0.95, 1.60, 0.08), (0.012, 0.25, 0.02), "acier2")
    window_front(T, 1.20, 0.05, 0.86, 1.66, 2.15)
    window_front(T, 1.20, -0.86, -0.05, 1.66, 2.15)
    window_front(T, -0.30, -0.45, 0.45, 1.75, 2.08, sgn=-1)
    text(cab["+x"], "M-994", (0.94, 1.40, 0.95), 0.05)
    add(cab["+y"], "seam", (0.80, 2.24, 1.05), (-0.80, 2.24, -0.15))
    T.cyl((0.55, 2.24, 0.90), (0.55, 2.36, 0.90), 0.07, "ambre", n=8)               # gyrophare éteint
    for sx in (-0.30, 0.0, 0.30):
        T.box((sx, 2.255, 1.18), (0.04, 0.015, 0.02), "ambre")
    T.cyl((-0.88, 1.00, 1.32), (-0.88, 2.45, 1.32), 0.09, "od", n=8)               # prise d'air
    T.box((-0.88, 2.50, 1.32), (0.12, 0.05, 0.12), "od2")
    T.cyl((0.82, 1.00, -0.42), (0.82, 2.55, -0.42), 0.065, "acier2", n=6)          # échappement (côté gauche)
    T.box((0.82, 1.70, -0.32), (0.09, 0.40, 0.02), "acier")
    for sg in (1, -1):
        T.box((sg * 0.70, 1.12, -0.66), (0.22, 0.12, 0.22), "od", skip=("-y",))   # coffres
        T.cyl((sg * 0.76, 0.74, 0.0), (sg * 0.76, 0.74, 0.92), 0.20, "od", n=8)     # réservoirs
        T.cyl((sg * 0.55, 0.78, -0.95), (sg * 0.55, 0.78, -0.55), 0.10, "od2", n=6)
    # roue de secours debout derrière la cabine (dans le maillage : elle ne tourne pas)
    tire(T, 0.0, 0.36, TRACTOR_R, 12, (1, -1), M=K.ry(90), t=(0.0, 1.55, -0.70))
    # sellette et plancher
    T.box((0, 0.88, -1.95), (0.62, 0.11, 1.10), "tole", skip=("-y",))
    T.box((0, FIFTH_Y - 0.015, FIFTH_Z), (0.44, 0.015, 0.42), "graisse", skip=("-y",))
    for sg in (1, -1):
        T.box((sg * 0.86, 1.08, -1.88), (0.22, 0.02, 0.95), "od", skip=("-y",))
        T.box((sg * 0.86, 0.62, -2.98), (0.20, 0.30, 0.01), "noir")
        tl = sides(T, (sg * 0.52, 0.72, -3.16), (0.10, 0.06, 0.03), "od2")
        add(tl["-z"], "rlamp", (sg * 0.44, 0.76, -3.19), (sg * 0.60, 0.68, -3.19), "rouge")   # feu arrière + stop
    wheel = single_wheel("KV_ArmyTractorWheel", TRACTOR_R, 0.36)
    ax = axle("KV_ArmyTractorAxle", TRACTOR_R, 0.26, 0.025, 0.80, 12, 0.07)
    return dict(body=T, models={"Wheel": wheel, "Axle": ax}, length=6.53)


# ------------------------------------------------------------------ la remorque surbaissée M-377 + moitié B
def build_trailer():
    R = K.Builder("KV_ArmyLowboyTrailer")
    up = sides(R, (0, 1.14, 4.05), (1.00, 0.12, 1.05), "od", mats={"+y": "tole"})
    for sg in (1, -1):
        add(up["+z"], "rlamp", (sg * 0.86, 1.20, 5.10), (sg * 0.74, 1.08, 5.10), "ambre")
        # béquilles relevées sous le col (correction : dans le prototype, elles traversaient la sellette)
        R.box((sg * 0.60, 0.25, 2.45), (0.055, 0.11, 0.055), "od2")
        R.box((sg * 0.60, 0.13, 2.45), (0.10, 0.015, 0.10), "od2")
    R.box((0, 0.30, 2.45), (0.55, 0.03, 0.03), "od2")
    text(up["+x"], "M-377", (1.0, 1.20, 4.9), 0.06)
    R.prism([(2.30, 0.36), (2.60, 0.36), (3.05, 1.02), (3.05, 1.26), (2.78, 1.26), (2.30, 0.64)], -0.70, 0.70, "od")
    well = sides(R, (0, 0.50, -0.475), (1.00, 0.14, 2.775), "od", mats={"+y": "bois"})
    for sg in (1, -1):
        s = well["+x" if sg > 0 else "-x"]
        add(s, "hline", (sg * 1.0, 0.56, 2.25), (sg * 1.0, 0.56, -3.2))
        for k in range(7):
            R.box((sg * 1.06, 0.58, 2.0 - k * 0.85), (0.06, 0.04, 0.05), "od2")
    R.prism([(-3.45, 0.71), (-3.45, 0.97), (-3.22, 0.64), (-3.22, 0.36)], -1.0, 1.0, "od")
    rear = sides(R, (0, 0.84, -4.35), (1.00, 0.13, 0.90), "od", mats={"+y": "tole"})
    add(rear["-z"], "stripes", (1.0, 0.96, -5.25), (-1.0, 0.74, -5.25), "rouge", "blanc", 0.18)
    for sg in (1, -1):
        add(rear["-z"], "rlamp", (sg * 0.92, 0.95, -5.25), (sg * 0.78, 0.80, -5.25), "rouge")   # feux stop
        R.box(K.add((sg * 0.55, 0.97, -5.20), K.mat_apply(K.rx(14), (0, 0.55, 0))), (0.19, 0.55, 0.025), "tole", M=K.rx(14))
        R.box((sg * 0.80, 0.45, -5.15), (0.15, 0.17, 0.01), "noir")
        R.cyl((sg * 0.97, 0.97, -5.18), (sg * 0.97, 1.95, -5.18), 0.012, "acier2", n=4, caps=False, strip=False)
        for o in (1, -1):
            R.poly([(sg * 0.97, 1.95, -5.18), (sg * 0.97, 1.95, -4.92), (sg * 0.97, 1.78, -4.92), (sg * 0.97, 1.78, -5.18)], "rouge", outward=(o, 0, 0))
    plate = sides(R, (0, 0.53, -5.27), (0.62, 0.085, 0.015), "jaune")
    text(plate["-z"], "OVERSIZE LOAD", (0.58, 0.585, -5.29), 0.095)
    zc = -0.475
    for dz in (-2.1, -0.2, 1.9):
        R.box((0, 0.69, zc + dz), (0.92, 0.07, 0.14), "cale")
    hb, V = VP.half_b(0.64, 0.12, zc)
    for dz in (-2.0, -0.7, 0.8, 2.1):
        path = VP.strap_path(hb, zc + dz, (1.0, 0.64), (-1.0, 0.64))
        if path:
            R.ribbon(path, 0.05, "chaine", side=(0, 0, 1), inside=(0, 1.4, zc + dz))
            for sg in (1, -1):
                R.box((sg * 1.02, 0.78, zc + dz), (0.03, 0.10, 0.035), "acier2")
    # recalage : pivot à z = KINGPIN_Z
    for p in R.polys:
        p.pts = [(q[0], q[1], q[2] + TRAILER_SHIFT) for q in p.pts]
    for s in R.strips:
        s["p0"] = (s["p0"][0], s["p0"][1], s["p0"][2] + TRAILER_SHIFT)
        s["p1"] = (s["p1"][0], s["p1"][1], s["p1"][2] + TRAILER_SHIFT)
    hb = [(tuple((q[0], q[1], q[2] + TRAILER_SHIFT) for q in P3), N3, U3) for P3, N3, U3 in hb]
    wheel = K.Builder("KV_ArmyLowboyTrailerWheel")
    dual_pair(wheel, 0.0, TRAILER_R, 0.22, 0.025, 10)
    ax = axle("KV_ArmyLowboyTrailerAxle", TRAILER_R, 0.22, 0.025, 0.72, 10, 0.055)
    return dict(body=R, models={"Wheel": wheel, "Axle": ax}, halfb=hb, length=10.35)


STYLE = K.Style(camo=True, dirt=0.75, rust=0.35, wear=1.0, dust_top=0.14, seed=7)
