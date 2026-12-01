"""Icône 32 x 32 de la Lame du Visiteur (Knox Visitor 0.1), dans le style des icônes du jeu (2026-12-01).

    python3 -I -B docs/outils/lame/icone_lame.py <sortie.png>

Rendue depuis le modèle allumé (V1 « Goutte » de make_alien_saber.py, texture texture_style), vue en diagonale
(pommeau en bas à gauche, pointe en haut à droite), lumière en haut à gauche. Le modèle est épaissi autour de son axe
(x EPAIS, la lame x EPAIS_LAME) pour rester lisible en 32 px, comme les icônes d'armes du jeu. Chaque pixel est reconstruit par matière
(passe d'identifiants à 4x) avec 2 à 4 tons par matière (pixel art), puis un contour sombre de 1 px ; alpha tout ou
rien, aucun pixel presque blanc. Règles : pz-mod-docs/references/style-pz.md, § 6. Python standard seulement.
"""
import importlib.util, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rendu3d import Mesh, render, rot, mul, apply  # noqa: E402

N, K = 32, 4
EPAIS = 2.40                 # épaississement de la poignée autour de son axe
EPAIS_LAME = 1.85            # épaississement de la lame (un peu moins : la poignée se lit mieux)
OUTLINE = (32, 27, 22, 255)  # contour : brun-gris très foncé (#201b16)

# tons par colonne de la texture (du plus clair au plus sombre), pris dans texture_style :
# 0 alliage, 1 alliage sombre, 2 cuivre oxydé, 3 fenêtre (verre fumé, bobine), 4 cristal éteint, 5 verre dépoli,
# 6 lame allumée, 7 pied de la lame
PAL = {0: [(172, 168, 156), (138, 135, 126), (104, 101, 94), (70, 68, 64)],
       1: [(104, 100, 94), (62, 60, 56)],
       2: [(146, 114, 82), (108, 82, 58), (72, 64, 52)],
       3: [(112, 128, 104), (60, 70, 63), (38, 44, 40)],
       4: [(150, 164, 146), (100, 114, 102)],
       5: [(136, 144, 138), (98, 106, 101), (60, 66, 63)],
       6: [(190, 202, 184), (160, 194, 168), (122, 164, 136)],
       7: [(184, 196, 176), (132, 168, 140)]}
PRIORITY = {0: 1.0, 1: 1.3, 2: 2.4, 3: 2.2, 4: 2.6, 5: 1.4, 6: 1.0, 7: 1.6}


def load_builder():
    spec = importlib.util.spec_from_file_location("make_alien_saber", os.path.join(HERE, "make_alien_saber.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def blade_view():
    """Écran : x à droite, y vers le bas, profondeur vers l'œil. Axe de la lame (+Y) vers le haut à droite ; le
    dessus de la poignée (-Z) un peu tourné vers l'œil."""
    side = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    return mul(rot("z", -45.0), mul(rot("x", 24.0), side))


def mesh_lit(B):
    b, emit = B.build("1", True)
    def fat(p):
        k = EPAIS_LAME if p[1] > emit + 0.004 else EPAIS
        return (p[0] * k, p[1], B.AXIS_Z + (p[2] - B.AXIS_Z) * k)
    V = [fat(p) for p in b.V]
    Nn = B.normals(b.V, b.F)
    UV = B.compute_uv(b, Nn)          # uv du modèle d'origine (celles des .x du mod)
    Nf = B.normals(V, b.F)            # ombrage du modèle épaissi
    tex = B.texture_style(b)
    P, NN, T, UU = [], [], [], []
    for a, c, d in b.F:
        base = len(P)
        for i in (a, c, d):
            P.append(V[i]); NN.append(Nf[i]); UU.append(UV[i])
        T.append((base, base + 1, base + 2))
    return Mesh(P, NN, T, UU, tex)


def icon(B=None):
    B = B or load_builder()
    mesh = mesh_lit(B)
    view = blade_view()
    S = N * K
    pts = [apply(view, p) for p in mesh.P]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    scale = S * 0.94 / span
    center = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0)
    col = render([mesh], view, S, S, scale, center, ss=1, flat=False)
    idtex = [[(i // 16 + 1, 0, 0, 255) for i in range(128)] for _ in range(128)]
    ids = render([Mesh(mesh.P, mesh.N, mesh.T, mesh.UV, idtex)], view, S, S, scale, center, ss=1, flat=True)
    img = [[(0, 0, 0, 0)] * N for _ in range(N)]
    mats = [[None] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            votes, cover, lsum, cnt = {}, 0, {}, {}
            for j in range(K):
                for i in range(K):
                    c = ids[y * K + j][x * K + i]
                    if c is None:
                        continue
                    cover += 1
                    m = int(c[0]) - 1
                    votes[m] = votes.get(m, 0) + PRIORITY.get(m, 1)
                    lsum[m] = lsum.get(m, 0) + lum(col[y * K + j][x * K + i][:3])
                    cnt[m] = cnt.get(m, 0) + 1
            if cover < 6:
                continue
            m = max(votes, key=votes.get)
            L = lsum[m] / cnt[m] * (1.0 if m in (6, 7) else 1.12)
            tones = PAL[m]
            best = min(range(len(tones)), key=lambda k: abs(lum(tones[k]) - L))
            img[y][x] = tones[best] + (255,)
            mats[y][x] = m
    # lame : un liseré clair sur le bord haut-gauche (la lumière), le bord bas-droit plus sombre
    for y in range(N):
        for x in range(N):
            m = mats[y][x]
            if m not in (0, 6):
                continue
            up_l = (x - 1 < 0 or mats[y][x - 1] is None) or (y - 1 < 0 or mats[y - 1][x] is None)
            dn_r = (x + 1 >= N or mats[y][x + 1] is None) or (y + 1 >= N or mats[y + 1][x] is None)
            if up_l and not dn_r:
                img[y][x] = PAL[m][0] + (255,)
            elif dn_r and not up_l:
                img[y][x] = PAL[m][-1] + (255,)
    # contour 1 px, alpha tout ou rien
    out = [row[:] for row in img]
    for y in range(N):
        for x in range(N):
            if img[y][x][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < N and 0 <= yy < N and img[yy][xx][3]:
                        out[y][x] = OUTLINE
                        break
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    B = load_builder()
    B.write_png(sys.argv[1], icon(B))
    print("icône 32 x 32 :", sys.argv[1])


if __name__ == "__main__":
    main()
