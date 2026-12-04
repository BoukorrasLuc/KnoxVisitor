"""Charge du Rayon du Visiteur, style « esprit du jeu » (2026-12-01) : texture du modèle posé au sol et icône.
Python standard seulement.

    python3 -I -B charge_style.py <dossier .../42>
  écrit <42>/media/textures/KnoxVisitor/VisitorRayCharge.png (64 x 128) et <42>/media/textures/Item_KV_VisitorRayCharge.png
  (32 x 32).

Remplace la cellule verte néon de Retro Ray Gun (make_assets.py, copiée telle quelle jusqu'ici) : une fiole de verre
terne et poussiéreux, liquide vert pâle (saturation < 30 %), bouchons de métal sombre usé, deux joints rouge sombre
d'un pixel, spires de cuivre oxydé vues à travers le verre ; grain et crasse. Aucune lueur : le jeu ne met pas de lumière
sur un objet posé. Règles : le skill pz-mod-docs de l'auteur, references/style-pz.md.

La texture se pose sur le maillage du jeu WorldItems/Battery (scripts/KnoxVisitor/KV_Models.txt, modèle
VisitorRayCharge), donc même disposition que textures/WorldItems/Battery.png du jeu (relevée dans les uv de
models_X/WorldItems/Battery.fbx) :
  - corps : y 0 à 59 (axe de la pile ; y 0 = bout plat, y 59 = épaulement du bout +), x 0 à 63 = le tour (8 pans) ;
  - bout plat : ellipse de centre (11, 94), rayons 7 x 15 ;
  - épaulement du bout + : ellipse de centre (47, 94), rayons 15,5 x 31 ; dessus du téton : même centre, 8 x 16 ;
  - flanc du téton : bande x 21 à 29, y 61 à 126.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_origin_model import hsh, fbm, smooth, mixc, grad, clamp_rgb  # noqa: E402
import png_rw  # noqa: E402

TW, TH = 64, 128
METAL = (90, 91, 92)            # gris canon des bouchons
METAL_HI = (132, 132, 128)
RUST = (112, 74, 50)
DIRT = (98, 84, 64)
JOINT = (104, 46, 38)           # rouge sombre (V 41 % : pas « vif »)
LIQ = (116, 142, 106)           # vert pâle, saturation 25 %
COPPER = (100, 82, 62)
OUT = (34, 29, 24, 255)         # contour des icônes (#221d18)


def grain(x, y, seed, k=5.0):
    return (hsh(x, y, seed) - 0.5) * 2 * k


def add(c, g):
    return (c[0] + g, c[1] + g, c[2] + g * 0.9)


def metal(x, y, seed, wear=1.0):
    """Gris canon : marbrure lente, rayures claires, piqûres de rouille, grain."""
    c = mixc(METAL, tuple(v * 0.86 for v in METAL), fbm(x * 0.15, y * 0.08, seed))
    c = tuple(v * (0.92 + 0.16 * fbm(x * 0.4, y * 0.2, seed + 1)) for v in c)
    if hsh(y, 7, seed) < 0.10 * wear and abs(x - 64 * hsh(y, 9, seed)) < 6:
        c = mixc(c, METAL_HI, 0.45)
    if fbm(x * 0.5, y * 0.5, seed + 2) > 0.70:
        c = mixc(c, RUST, 0.55 * wear)
    return add(c, grain(x, y, seed + 3))


def body(x, y):
    """Corps (y 0..59) : bouchons, joints, verre et liquide, spires, reflet terne, poussière."""
    if y <= 7 or y >= 52:
        c = metal(x, y, 21)
        if y in (0, 59):
            c = mixc(c, METAL_HI, 0.35)                          # arête usée
        if y in (3, 56):
            c = tuple(v * 0.72 for v in c)                       # rainure du bouchon (AO)
        return c
    if y in (8, 51):
        return add(JOINT, grain(x, y, 22, 4))
    # verre et liquide ; un peu d'ombre peinte vers les joints (AO), le reste suit la lumière du jeu
    c = tuple(v * (0.80 + 0.20 * smooth(9, 13, y) * smooth(50, 46, y)) for v in LIQ)
    c = tuple(v * (0.90 + 0.18 * fbm(x * 0.12, y * 0.10, 23)) for v in c)          # liquide trouble
    if y in (20, 30, 40) or y in (21, 31, 41) and hsh(x, y, 24) < 0.5:
        c = mixc(c, COPPER, 0.65)                                                 # spires vues à travers le verre
    if 8 <= x <= 10 and 12 <= y <= 47:
        c = mixc(c, (150, 156, 144), 0.35)                                       # reflet terne
    c = mixc(c, DIRT, 0.30 * smooth(0.55, 0.80, fbm(x * 0.20, y * 0.16, 25)))      # poussière, traces de doigts
    return add(c, grain(x, y, 26, 4))


def ends(x, y):
    """Bas de la texture : bout plat, épaulement et téton du bout +, flanc du téton."""
    d1 = math.hypot((x + 0.5 - 11) / 7.0, (y + 0.5 - 94) / 15.0)
    d2 = math.hypot((x + 0.5 - 47) / 15.5, (y + 0.5 - 94) / 31.0)
    if d2 <= 1.05:
        if d2 < 0.52:                                            # dessus du téton : petite vitre ternie
            c = mixc((126, 140, 118), (84, 100, 80), smooth(0.0, 0.52, d2))
            c = mixc(c, DIRT, 0.25 * smooth(0.5, 0.8, fbm(x * 0.3, y * 0.2, 31)))
            return add(c, grain(x, y, 32, 4))
        if d2 < 0.60:
            return add((44, 44, 44), grain(x, y, 33, 3))             # sertissage sombre
        c = metal(x, y, 34)
        if d2 > 0.90:
            c = mixc(c, JOINT, 0.6)                                  # joint rouge sombre au bord
        return c
    if d1 <= 1.05:
        c = metal(x, y, 35)
        if 0.70 < d1 < 0.80:
            c = tuple(v * 0.75 for v in c)                           # anneau embouti
        if d1 < 0.25:
            c = tuple(v * 0.85 for v in c)
        return c
    c = metal(x, y, 36, wear=0.6)
    if 21 <= x <= 29 and 61 <= y <= 126 and (y - 61) % 8 == 0:
        c = tuple(v * 0.78 for v in c)                               # stries du téton
    return c


def texture():
    rgba = bytearray(TW * TH * 4)
    for y in range(TH):
        for x in range(TW):
            c = body(x, y) if y < 60 else ends(x, y)
            o = (y * TW + x) * 4
            rgba[o:o + 4] = bytes(clamp_rgb(c) + (255,))
    return rgba


def icon():
    """32 x 32 : la fiole debout vue un peu d'en haut, lumière en haut à gauche, 3 ou 4 tons par matière."""
    N = 32
    img = [[None] * N for _ in range(N)]
    MT = [(150, 150, 146), (118, 118, 116), (88, 88, 88), (60, 60, 62)]          # métal : clair -> sombre
    GL = [(152, 166, 142), (124, 146, 114), (100, 122, 94), (72, 88, 70)]         # verre et liquide
    JT = [(122, 58, 46), (104, 46, 38), (78, 36, 30), (60, 30, 26)]               # joints rouge sombre
    CU = (92, 76, 56)
    x0, x1 = 10, 21                                                               # largeur de la fiole : 12 px

    def tone(pal, x, top=False):
        t = (x - x0) / (x1 - x0)
        if top:
            return pal[0] if t < 0.55 else pal[1]
        return pal[0] if t < 0.12 else pal[1] if t < 0.45 else pal[2] if t < 0.78 else pal[3]

    # téton
    for y in range(3, 6):
        for x in range(14, 18):
            img[y][x] = MT[0] if x == 14 else MT[1] if x == 15 else MT[2] if x == 16 else MT[3]
    # bouchon du haut : dessus en ellipse (lignes 6-7) puis flanc (8-9)
    for y in range(6, 10):
        for x in range(x0, x1 + 1):
            if y == 6 and (x < x0 + 2 or x > x1 - 2):
                continue
            img[y][x] = tone(MT, x, top=(y <= 7))
    for x in range(x0, x1 + 1):
        img[10][x] = tone(JT, x)
    # verre et liquide
    for y in range(11, 24):
        for x in range(x0, x1 + 1):
            c = tone(GL, x)
            if y in (15, 19) and x0 < x < x1:
                c = CU if tone(GL, x) != GL[0] else GL[1]
            if (x * 7 + y * 3) % 11 == 0 and c == GL[1]:
                c = GL[2]                                                         # trouble du liquide
            img[y][x] = c
    for x in range(x0, x1 + 1):
        img[24][x] = tone(JT, x)
    # bouchon du bas, bord arrondi
    for y in range(25, 29):
        for x in range(x0, x1 + 1):
            if y == 28 and (x < x0 + 2 or x > x1 - 2):
                continue
            img[y][x] = tone(MT, x)
    img[27][x0 + 3] = (98, 84, 64)                                                # crasse
    img[26][x1 - 2] = (112, 74, 50)                                               # rouille
    # contour 1 px
    out = [[(0, 0, 0, 0)] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            if img[y][x] is not None:
                out[y][x] = img[y][x] + (255,)
            elif any(0 <= x + dx < N and 0 <= y + dy < N and img[y + dy][x + dx] is not None
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = OUT
    rgba = bytearray()
    for row in out:
        for c in row:
            rgba += bytes(c)
    return rgba


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    v42 = sys.argv[1]
    tdir = os.path.join(v42, "media", "textures")
    os.makedirs(os.path.join(tdir, "KnoxVisitor"), exist_ok=True)
    png_rw.write(os.path.join(tdir, "KnoxVisitor", "VisitorRayCharge.png"), TW, TH, texture())
    png_rw.write(os.path.join(tdir, "Item_KV_VisitorRayCharge.png"), 32, 32, icon())
    print("charge : texture 64 x 128 et icône 32 x 32 écrites dans", tdir)


if __name__ == "__main__":
    main()
