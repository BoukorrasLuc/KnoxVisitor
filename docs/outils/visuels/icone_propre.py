"""Icône 32 x 32 « retouchée » d'un pistolet du mod : même vue que make_assets.py (gun_view), mais chaque pixel est
reconstruit par matière (passe d'identifiants à 4x) avec des aplats en quelques tons, comme les icônes du jeu
(5 à 25 couleurs, contour sombre 1 px). Les petites pièces importantes (cuivre, vitre, cristal) gagnent sur la nacre.
    python3 -I -B icone_propre.py <modele.x> <texture.png> <sortie.png> <palette: style|v1|v2|v3>
Palette « style » (celle du mod, 2026-12-01) : les tons de la Goutte « esprit du jeu » (alliage terne, cuivre oxydé,
verre fumé, bobine à peine verte), contour brun très sombre comme les icônes du jeu. v1, v2, v3 : les tons nacrés
de la page de choix de Retro Ray Gun 0.3.0 (contour gris-bleu)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendu3d import Mesh, render, rot, mul, apply, write_png

OUT = (40, 44, 58, 255)
OUT_STYLE = (34, 29, 24, 255)       # contour des icônes « esprit du jeu » (#221d18, dans la plage #151515-#2a1d13)


def gun_view(angle=-32.0, pitch=18.0, yaw=-14.0):
    side = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    v = mul(side, mul(rot("y", pitch), rot("z", yaw)))
    return mul(rot("z", angle), v)


# tons par matière (du plus clair au plus sombre) ; les colonnes de la texture : 0 nacre, 1 nacre_d, 2 cuivre,
# 3 fenetre, 4 lueur, 5 verre, 6 sombre, 7 cuivre_d
PAL = {
    "style": {0: [(178, 174, 162), (148, 144, 134), (116, 112, 104), (82, 80, 74)], 1: [(92, 88, 82), (56, 54, 50)],
              2: [(150, 118, 84), (112, 88, 64), (70, 56, 42)], 3: [(104, 122, 96), (54, 62, 56), (30, 34, 32)],
              4: [(140, 152, 134), (96, 110, 94)], 5: [(128, 134, 128), (96, 102, 98), (66, 72, 70)],
              6: [(66, 66, 64), (34, 34, 34)], 7: [(108, 84, 62), (60, 46, 36)]},
    "v1": {0: [(238, 232, 228), (214, 204, 204), (178, 166, 172), (128, 118, 128)], 1: [(150, 138, 146), (100, 90, 100)],
           2: [(232, 160, 104), (186, 104, 58), (120, 62, 36)], 3: [(150, 240, 130), (52, 150, 84), (24, 70, 46)],
           4: [(220, 255, 200), (120, 240, 100)], 5: [(214, 230, 218), (160, 184, 170), (110, 128, 120)],
           6: [(60, 60, 70), (30, 30, 36)], 7: [(160, 90, 56), (90, 48, 30)]},
    "v2": {0: [(230, 234, 240), (204, 208, 222), (164, 166, 186), (112, 112, 136)], 1: [(140, 142, 160), (90, 90, 110)],
           2: [(212, 144, 100), (156, 88, 56), (96, 62, 46)], 3: [(136, 232, 150), (44, 140, 92), (18, 62, 44)],
           4: [(220, 255, 200), (120, 240, 100)], 5: [(200, 226, 216), (130, 156, 146), (90, 110, 104)],
           6: [(60, 62, 74), (28, 28, 36)], 7: [(150, 88, 58), (80, 46, 32)]},
    "v3": {0: [(240, 234, 218), (222, 210, 190), (186, 170, 154), (130, 116, 104)], 1: [(150, 134, 122), (96, 84, 76)],
           2: [(240, 178, 140), (198, 118, 88), (130, 72, 54)], 3: [(170, 246, 160), (70, 160, 110), (30, 82, 60)],
           4: [(220, 255, 200), (120, 240, 100)], 5: [(216, 236, 222), (150, 170, 160), (100, 116, 106)],
           6: [(70, 62, 62), (34, 28, 28)], 7: [(170, 100, 74), (96, 54, 42)]},
}
PRIORITY = {0: 1.0, 1: 1.4, 2: 2.6, 3: 2.2, 4: 3.5, 5: 1.4, 6: 1.0, 7: 2.0}


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def main():
    xpath, texpath, out, pal = sys.argv[1:5]
    P = PAL[pal]
    mesh = Mesh.from_x(xpath, texpath)
    view = gun_view(pitch=float(sys.argv[5]) if len(sys.argv) > 5 else 18.0)
    N, K = 32, 4
    S = N * K
    pts = [apply(view, p) for p in mesh.P]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    fill = 0.90
    scale = S * fill / span
    center = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0)
    # passe couleur (ombrage du jour) et passe identifiant de matière (colonne de la texture)
    col = render([mesh], view, S, S, scale, center, ss=1, flat=False)
    idtex = [[(i // 16 + 1, 0, 0, 255) for i in range(128)] for _ in range(128)]
    mid = Mesh(mesh.P, mesh.N, mesh.T, mesh.UV, idtex)
    ids = render([mid], view, S, S, scale, center, ss=1, flat=True)
    # ombrage seul (texture blanche) pour choisir le ton
    white = [[(255, 255, 255, 255)] * 128 for _ in range(128)]
    sh = render([Mesh(mesh.P, mesh.N, mesh.T, mesh.UV, white)], view, S, S, scale, center, ss=1, flat=False)
    img = [[(0, 0, 0, 0)] * N for _ in range(N)]
    mats = [[None] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            votes = {}; cover = 0; lsum = {}; tsum = {}
            for j in range(K):
                for i in range(K):
                    c = ids[y * K + j][x * K + i]
                    if c is None:
                        continue
                    cover += 1
                    m = int(c[0]) - 1
                    votes[m] = votes.get(m, 0) + PRIORITY.get(m, 1)
                    cc = col[y * K + j][x * K + i]
                    s_ = sh[y * K + j][x * K + i]
                    lsum[m] = lsum.get(m, 0) + lum(cc[:3])
                    tsum[m] = tsum.get(m, 0) + (s_[0] if s_[3] else 0)
            if cover < 7:
                continue
            m = max(votes, key=votes.get)
            n_m = sum(1 for j in range(K) for i in range(K) if ids[y * K + j][x * K + i] is not None and int(ids[y * K + j][x * K + i][0]) - 1 == m)
            L = lsum[m] / n_m          # luminance du rendu texturé (texture + lumière)
            tones = P[m]
            # ton : on compare la luminance aux tons de la palette de la matière
            best = min(range(len(tones)), key=lambda k: abs(lum(tones[k]) - L))
            img[y][x] = tones[best] + (255,)
            mats[y][x] = m
    # vitre : spires (bandes perpendiculaires à l'axe du canon, qui monte vers la droite) et bord sombre
    for y in range(N):
        for x in range(N):
            if mats[y][x] != 3:
                continue
            edge = any(not (0 <= x + dx < N and 0 <= y + dy < N) or mats[y + dy][x + dx] != 3 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            t = x - y * 0.62
            if edge:
                img[y][x] = P[3][2] + (255,)
            else:
                img[y][x] = (P[3][0] if int(math.floor(t)) % 2 == 0 else P[3][1]) + (255,)
    # contour 1 px
    o = [row[:] for row in img]
    for y in range(N):
        for x in range(N):
            if img[y][x][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < N and 0 <= yy < N and img[yy][xx][3]:
                        o[y][x] = OUT_STYLE if pal == "style" else OUT; break
    write_png(out, o)
    print("ok", out, len(set(c for r in o for c in r if c[3])), "couleurs")


main()
