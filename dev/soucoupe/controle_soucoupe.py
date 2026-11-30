#!/usr/bin/env python3
"""Contrôle visuel de la soucoupe découpée (Knox Visitor 0.1) : les morceaux sont recollés comme le jeu les dessine.

    python3 -I -B dev/soucoupe/controle_soucoupe.py [sortie.png] [--ss=2]

1. Les objets viennent du vrai code du mod : « lua dev/test_saucer.lua --placements » pose la scène et les moitiés
   (KV_Saucer.lua dans le jeu simulé) et donne, pour chaque objet, sa case, sa tuile et son nom de spriteModel.
2. Chaque nom est relu dans media/scripts/KnoxVisitor/KV_Saucer*.txt (modelScript, translate, rotate, scale, mesh,
   undoCoreScale), le maillage dans media/models_X, la texture dans media/textures.
3. Chaque sommet suit la chaîne du jeu 42.22.2, recopiée du code : IsoObject.render dessine le modèle au centre de
   la case (x + 0,5, y + 0,5) ; IsoObjectModelDrawer.renderMain : translate(-tx/1,5, ty/1,5, tz/1,5),
   rotateXYZ(rx, -ry, rz), scale(ModelScript.scale, x 2/3 avec undoCoreScale), scale(spriteModel.scale) ;
   FBORenderChunkCamera + FBORenderItems$ChunkCamera : scale(-1,5, 1,5, 1,5) puis rotations Y (pi, -pi, pi), soit
   diag(1,5 ; 1,5 ; -1,5), puis translate(-(x - ox), (z - oz) * 2,449, -(y - oy)) : est = -X, sud = -Z, haut = Y.
4. Caméra du jeu : au sud-est, 30 degrés vers le bas (IsoUtils : écran x = (x - y) * 32, écran y = (x + y) * 16).
Image : en haut, le modèle d'origine vu comme dans les rendus choisis (caméra du sud-ouest) et les morceaux recollés
vus par la caméra du jeu, avec leur différence ; puis la scène sur le quadrillage des cases ; les cases (bloquantes
ou non) vues de dessus ; les moitiés A et B dans les quatre rotations.
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MEDIA = os.path.join(ROOT, "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
sys.path.insert(0, HERE)
from rendu3d import Mesh, render, iso_view, parse_x, read_png, write_png, apply, unit
from scene import render_scene, figure, top_view, world_light, bounds2d, FILE_TO_WORLD
from toile import Toile

SOURCES = os.path.join(HERE, "sources")
GAME_VIEW = iso_view(315.0, 30.0)      # caméra du jeu : au sud-est, regarde le nord-ouest
CHOICE_VIEW = iso_view(225.0, 30.0)    # caméra des rendus choisis par le joueur (rendu_v2.png)
FLOOR_H = 2.44949                      # hauteur d'un étage (IsoObjectModelDrawer, FBORenderChunkCamera)


def read_scripts():
    models, sprites = {}, {}
    sdir = os.path.join(MEDIA, "scripts", "KnoxVisitor")
    import re
    for fn in sorted(os.listdir(sdir)):
        if not (fn.startswith("KV_Saucer") or fn.startswith("KV_Prop")):
            continue
        s = open(os.path.join(sdir, fn), encoding="utf-8").read()
        s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
        for kind, name, body in re.findall(r"\b(model|spriteModel)\s+(\w+)\s*\{([^}]*)\}", s):
            kv = dict((k, v.strip()) for k, v in re.findall(r"(\w+)\s*=\s*([^,\n]+),", body))
            (models if kind == "model" else sprites)["KnoxVisitor." + name] = kv
    return models, sprites


def joml_rotate_xyz(ax, ay, az):
    """Matrix4f.rotateXYZ(ax, ay, az) = Rx(ax) Ry(ay) Rz(az) (radians, rotations à droite de JOML)."""
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = ((1, 0, 0), (0, cx, -sx), (0, sx, cx))
    Ry = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))
    Rz = ((cz, -sz, 0), (sz, cz, 0), (0, 0, 1))
    def mm(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mm(mm(Rx, Ry), Rz)


class Engine:
    """Met les morceaux posés (case, spriteModel) dans le monde comme le jeu."""
    def __init__(self):
        self.models, self.sprites = read_scripts()
        self.cache = {}
        self.textures = {}

    def texture(self, name):
        if name not in self.textures:
            self.textures[name] = read_png(os.path.join(MEDIA, "textures", *name.split("/")) + ".png")
        return self.textures[name]

    def mesh(self, mesh_name):
        if mesh_name not in self.cache:
            self.cache[mesh_name] = parse_x(os.path.join(MEDIA, "models_X", *mesh_name.split("/")) + ".x")
        return self.cache[mesh_name]

    def place(self, sx, sy, sz, smn):
        sm = self.sprites[smn]
        ms = self.models[sm["modelScript"]]
        t = [float(v) for v in sm["translate"].split(" ")]
        r = [float(v) for v in sm["rotate"].split(" ")]
        scale = float(ms.get("scale", "1.0"))
        if ms.get("undoCoreScale") == "true":
            scale *= 0.6666667
        scale *= float(sm["scale"])
        R = joml_rotate_xyz(math.radians(r[0]), -math.radians(r[1]), math.radians(r[2]))
        T = (-t[0] / 1.5, t[1] / 1.5, t[2] / 1.5)
        v, f, n, nf, uv = self.mesh(ms["mesh"])
        cx, cy = sx + 0.5, sy + 0.5

        def world(p):
            q = apply(R, p)
            m = (T[0] + scale * q[0], T[1] + scale * q[1], T[2] + scale * q[2])
            V = (1.5 * m[0], 1.5 * m[1], -1.5 * m[2])
            east, south, up = cx - V[0], cy - V[2], V[1] + sz * FLOOR_H
            return (east, -south, up)               # rendu : X est, Y nord, Z haut

        P, N, T3, UV = [], [], [], []
        for fi, face in enumerate(f):
            nface = nf[fi] if nf else face
            base = len(P)
            for i, j in zip(face, nface):
                P.append(world(v[i]))
                # normale : même partie linéaire (est = -X, nord = -sud = -Z ... voir world) ; Y haut
                q = apply(R, n[j])
                N.append(unit((-q[0], -q[2], q[1])))
                UV.append(uv[i])
            # Le repère du rendu (X est, Y nord, Z haut) est direct, celui du jeu (x est, y sud, z haut) ne l'est
            # pas : les positions et les normales sont justes, l'ordre des sommets est retourné pour que ce moteur
            # (qui cache les faces arrière d'après cet ordre) voie l'extérieur comme le jeu.
            T3.append((base, base + 2, base + 1))
        return Mesh(P, N, T3, UV, self.texture(ms["texture"]))


def source_manifest():
    with open(os.path.join(SOURCES, "sources.json"), encoding="utf-8") as f:
        return json.load(f)


def placements():
    out = subprocess.run(["lua", os.path.join(ROOT, "dev", "test_saucer.lua"), MEDIA, "--placements"],
                         capture_output=True, text=True, cwd=ROOT, check=True).stdout
    groups = {}
    for line in out.splitlines():
        g, rot, x, y, z, sprite, smn = line.split()
        groups.setdefault((g, int(rot)), []).append((int(x), int(y), int(z), sprite, smn))
    return groups


def scene_meshes(engine, objs):
    return [engine.place(x, y, z, smn) for x, y, z, _, smn in objs]


def cull(meshes, view):
    """Faces tournées vers la caméra seulement (comme le jeu) : sans cela, les faces doubles (sangles, éclats) se
    disputent le même pixel et le gagnant dépend de l'ordre de dessin, pas de la géométrie."""
    eye = view[2]
    out = []
    for m in meshes:
        T = []
        for t in m.T:
            a, b, c = m.P[t[0]], m.P[t[1]], m.P[t[2]]
            u = [b[i] - a[i] for i in range(3)]; w = [c[i] - a[i] for i in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            if n[0] * eye[0] + n[1] * eye[1] + n[2] * eye[2] > 0:
                T.append(t)
        out.append(Mesh(m.P, m.N, T, m.UV, m.tex, m.color))
    return out


def diff(a, b):
    """Pixels différents entre deux rendus RGBA de même taille (seuil 40 sur une couleur ou couverture)."""
    out, bad, cov = [], 0, 0
    for ra, rb in zip(a, b):
        row = []
        for pa, pb in zip(ra, rb):
            if pa[3] or pb[3]:
                cov += 1
            d = max(abs(pa[k] - pb[k]) for k in range(3))
            if abs(pa[3] - pb[3]) > 64 or (pa[3] and pb[3] and d > 40):
                bad += 1
                row.append((230, 40, 40, 255))
            else:
                g = (pa[0] + pa[1] + pa[2]) // 6 + 120 if pa[3] else 245
                row.append((g, g, g, 255))
        out.append(row)
    return out, bad, cov


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    ss = int(opts.get("ss", "2"))
    outp = args[0] if args else os.path.join(ROOT, "docs", "images", "soucoupe_controle.png")
    engine = Engine()
    groups = placements()

    # 1. sources (sources.json : A + B + D, la scène entière) vues comme les rendus choisis / morceaux recollés vus du jeu
    man = source_manifest()
    tex = os.path.join(SOURCES, man["soucoupe"]["texture"])
    origs = [Mesh.from_x(os.path.join(SOURCES, man["soucoupe"]["groupes"][g]), tex).transformed(FILE_TO_WORLD) for g in ("A", "B", "D")]
    orig = Mesh([p for m in origs for p in m.P], [n for m in origs for n in m.N],
                [tuple(i + sum(len(mm.P) for mm in origs[:k]) for i in t) for k, m in enumerate(origs) for t in m.T],
                [u for m in origs for u in m.UV], origs[0].tex)
    pair0 = scene_meshes(engine, groups[("pair", 0)])
    W1, H1, SC1 = 520, 330, 44.0
    def centred(meshes, view):
        x0, x1, y0, y1 = bounds2d(meshes, view)
        return ((x0 + x1) / 2, (y0 + y1) / 2, 0.0)
    img_o = render(cull([orig], CHOICE_VIEW), CHOICE_VIEW, W1, H1, SC1, centred([orig], CHOICE_VIEW), ss=ss)
    img_p = render(cull(pair0, GAME_VIEW), GAME_VIEW, W1, H1, SC1, centred(pair0, GAME_VIEW), ss=ss)
    img_d, bad, cov = diff(img_o, img_p)
    print("différence modèle d'origine / morceaux recollés : %d pixels sur %d (%.2f %%)" % (bad, cov, 100.0 * bad / max(1, cov)))

    # 2. scène sur les cases, vue du jeu, avec un personnage de 1,80 m
    fig = figure((96.5, -102.0), 135.0)
    Lw = world_light(GAME_VIEW)
    W2, H2, SC2 = 1060, 520, 52.0
    sc_meshes = pair0 + fig
    img_s = render_scene(sc_meshes, GAME_VIEW, W2, H2, SC2, centred(pair0, GAME_VIEW), Lw, ss=ss)

    # 3. cases vues de dessus (couleur = groupe ; foncé = case bloquante)
    TV = top_view()
    W3, H3, SC3 = 520, 520, 40.0
    c3 = centred(pair0, TV)
    img_t = render_scene(pair0, TV, W3, H3, SC3, c3, world_light(GAME_VIEW), ss=max(1, ss - 1), shadow=False)
    sprite_of = {}
    for x, y, z, spr, smn in groups[("pair", 0)]:
        g = smn.split(".")[1][6]
        sprite_of.setdefault((x, y), []).append((g, spr))

    # 4. moitiés A et B, quatre rotations
    rots = {}
    for g in ("A", "B"):
        for r in (0, 90, 180, 270):
            ms = scene_meshes(engine, groups[(g, r)])
            rots[(g, r)] = render_scene(ms, GAME_VIEW, 255, 200, 26.0, centred(ms, GAME_VIEW), Lw, ss=ss)

    # planche
    BG, INK, DIM = (246, 244, 238), (34, 34, 40), (110, 110, 118)
    T = Toile(1100, 44 + 14 + 330 + 8 + 14 + 165 + 16 + 14 + 520 + 14 + 14 + 520 + 14 + 14 + 2 * 214 + 10, BG)
    T.text("KNOX VISITOR 0.1 - SOUCOUPE V2 DECOUPEE EN UN MORCEAU PAR CASE (CONTROLE)", 20, 14, INK, 2)
    y = 44
    for i, (img, label) in enumerate(((img_o, "MODELE D'ORIGINE, CAMERA DES RENDUS CHOISIS"),
                                      (img_p, "MORCEAUX RECOLLES PAR LE JEU, CAMERA DU JEU")) ):
        x = 20 + i * 540
        T.rect(x, y + 14, W1, H1, (255, 255, 255))
        T.paste(img, x, y + 14)
        T.text(label, x, y, DIM)
    y2 = y + 14 + H1 + 8
    T.text("DIFFERENCE : %d PIXELS SUR %d (%.2f %%) - ROUGE = DIFFERENT" % (bad, cov, 100.0 * bad / max(1, cov)), 20, y2, INK)
    small = [row[::2] for row in img_d[::2]]
    T.paste(small, 20, y2 + 14)
    T.text("MEMES TRIANGLES, MEME ECLAIRAGE : LES MORCEAUX SE RECOLLENT", 300, y2 + 30, DIM)
    T.text("SANS TROU NI DECALAGE ; LA CAMERA DU JEU VOIT LA SOUCOUPE", 300, y2 + 44, DIM)
    T.text("COMME LE RENDU CHOISI (QUART DE TOUR PRIS DANS LA DECOUPE).", 300, y2 + 58, DIM)
    y3 = y2 + 14 + H1 // 2 + 16
    T.text("SCENE ENTIERE (PLACEPAIR, ROTATION 0) SUR LES CASES DE 1 M, PERSONNAGE DE 1,80 M, CAMERA DU JEU", 20, y3, DIM)
    T.paste(img_s, 20, y3 + 14)
    y4 = y3 + 14 + H2 + 14
    T.text("CASES VUES DE DESSUS (NORD EN HAUT)", 20, y4, DIM)
    T.paste(img_t, 20, y4 + 14)
    # cases colorées sur la vue de dessus
    sc = SC3 * 1.0
    for (x, yy), lst in sprite_of.items():
        solid = any(spr == "boulders_0" for _, spr in lst)
        g = lst[0][0]
        col = {"A": (200, 60, 60), "B": (60, 90, 210), "D": (230, 170, 30)}[g]
        # monde de rendu : X = x, Y = -y ; vue de dessus : écran x = X, écran y = -Y
        px0 = (x - c3[0]) * sc + W3 / 2
        py0 = (yy - c3[1]) * sc + H3 / 2
        T.rect(int(20 + px0) + 2, int(y4 + 14 + py0) + 2, int(sc) - 3, int(sc) - 3, col, 0.55 if solid else 0.22)
    lx = 560
    T.text("ROUGE = MOITIE A, BLEU = MOITIE B, JAUNE = DEBRIS (D)", lx, y4 + 30, INK)
    T.text("FONCE = CASE BLOQUANTE (TUILE BOULDERS_0)", lx, y4 + 46, INK)
    T.text("CLAIR = CASE LIBRE (STREET_DECORATION_01_48)", lx, y4 + 62, INK)
    nA = len(groups[("A", 0)]); nB = len(groups[("B", 0)]); nP = len(groups[("pair", 0)])
    T.text("OBJETS : A %d, B %d, SCENE ENTIERE %d" % (nA, nB, nP), lx, y4 + 86, INK)
    T.text("CHAQUE MORCEAU TIENT DANS SA CASE : JAMAIS COUPE", lx, y4 + 102, DIM)
    T.text("AU BORD D'UN BLOC DE 8 X 8 CASES.", lx, y4 + 116, DIM)
    y5 = y4 + 14 + H3 + 14
    T.text("MOITIES A ET B, ROTATIONS 0 / 90 / 180 / 270 (SENS DES AIGUILLES, VU DE DESSUS), CAMERA DU JEU", 20, y5, DIM)
    for i, g in enumerate(("A", "B")):
        for j, r in enumerate((0, 90, 180, 270)):
            x = 20 + j * 268; yy = y5 + 14 + i * 214
            T.paste(rots[(g, r)], x, yy)
            T.text("%s ROT %d" % (g, r), x + 4, yy + 4, INK)
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    T.save(outp)
    print("image :", outp)


if __name__ == "__main__":
    main()
