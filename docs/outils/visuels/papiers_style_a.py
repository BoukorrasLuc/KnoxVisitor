"""Papiers de l'histoire - style A, fidèle au jeu : objets posés en biais (bords en escalier 2:1, comme
Item_Paperwork1, Item_LetterHandwritten1), livre vu de 3/4 (comme les carnets du jeu), aplats, une ombre intérieure
à gauche et en bas, contour gris presque noir #1b1b1b, 6 à 12 couleurs.
Les fonctions prennent une palette et un accent vert facultatif : le style C les réutilise (même dessin + le vert).
    python3 -I -B papiers_style_a.py <dossier_sortie>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixlib import Img, Frame, C, mix, hsh
from papiers_commun import paper_frame, words, book_shape, OBJETS, draw_small

PAL_A = dict(
    OUT=C('#1b1b1b'),
    NEWS=C('#cfcbbd'), NEWS2=C('#a8a495'), NEWS_INK=C('#58564f'), NEWS_HEAD=C('#2c2b28'), TV=C('#4a4844'), TV_SCR=C('#9a9c94'),
    CARD=C('#e4e2da'), CARD2=C('#b9b7ae'), BAND=C('#b8342b'), BAND2=C('#8a2620'), BAND_TXT=C('#e9c9c2'), NAME=C('#2e3550'),
    COVER=C('#6f9585'), SPINE=C('#4b6a5e'), PAGES=C('#d6ceb0'), PAGES_D=C('#9c9374'), LABEL=C('#e6dcc0'), LABEL_INK=C('#7a6e58'), STRAP=C('#3c4a44'),
    PAP=C('#dadbd6'), PAP2=C('#a6a8a4'), TYPE=C('#6c6c68'), HEAD=C('#2e2e2e'), OLIVE=C('#5f6b3e'), OLIVE_L=C('#c9ccb4'), RED=C('#b0352a'),
    CLIP=C('#c4c8cc'), CLIPD=C('#6d7378'),
    MEMO=C('#e2d8a6'), MEMO2=C('#b8ad78'), MEMO_INK=C('#5e5a48'),
    TAG=C('#d8c28c'), TAG2=C('#ae9862'), TAG_INK=C('#3e3628'), STRING=C('#8c7c5c'), HOLE=C('#f0e6c8'),
)
# l'accent vert du rayon (mêmes verts que les icônes du mod, make_assets.py G et g)
GREEN = dict(G=C('#8cff6e'), g=C('#28aa3c'), gd=C('#1e7a32'))


def _finish(im, shade_col, region, out):
    im.rim(shade_col, [(-1, 0), (0, 1)], region, outside=lambda x, y, q: q is None)
    im.outline(out)
    return im


TV_SPRITE = ["a...a..",
             ".a.a...",
             "ttttttt",
             "tssssst",
             "tssssst",
             "tssssst",
             "ttttttt",
             ".k...k."]


# ------------------------------------------------------------------ 1. programme télé de 1954 (coupure de journal)
def programme(P=PAL_A, green=None):
    im = Img(32, 32)
    m, n = 9.0, 10.6
    F = paper_frame(m, n, oy=1)

    def edge(v):                                         # bord droit découpé aux ciseaux, un peu irrégulier
        return m - 0.25 * (1 + math.sin(v * 2.1)) * 0.6

    def f(x, y, old):
        u, v = F.to_uv(x + .5, y + .5)
        if u < 0 or v < 0 or v > n or u > edge(v): return None
        if 0.55 <= v < 1.75:                             # bandeau titre (le téléviseur est posé après)
            if 3.4 <= u < m - 0.9 and (v < 1.0 or v >= 1.3): return P['NEWS_HEAD']
            return P['NEWS']
        if 2.05 <= v < 2.3 and 0.6 < u < m - 0.7: return P['NEWS2']     # filet
        if v >= 2.7 and v < n - 0.6:                     # deux colonnes : heure en gras + lignes
            row = int((v - 2.7) / 1.15); fr = (v - 2.7) - row * 1.15
            if fr < 0.42:
                if 0.7 <= u < 1.9: return P['NEWS_HEAD']
                if words(u, row, 2.3, m - 1.0, 17, wmin=1.0, wmax=2.4, gap=0.5): return P['NEWS_INK']
        return P['NEWS']
    im.shader(f)
    # petit téléviseur des années 50 (antennes, écran, pieds), en pixels
    tx, ty = F.to_px(1.9, 1.15)
    im.stamp(TV_SPRITE, int(tx) - 3, int(ty) - 4, {'a': P['NEWS_HEAD'], 't': P['TV'], 's': P['TV_SCR'], 'k': P['NEWS_HEAD']})
    if green:   # programme entouré au crayon vert (ligne 3)
        cu, cv_, ru, rv = 5.2, 2.7 + 3 * 1.15 + 0.2, 3.5, 0.95
        def g(x, y, old):
            if old is None: return ...
            u, v = F.to_uv(x + .5, y + .5)
            d = ((u - cu) / ru) ** 2 + ((v - cv_) / rv) ** 2
            return green['g'] if 0.72 <= d <= 1.25 else ...
        im.shader(g)
    return _finish(im, P['NEWS2'], lambda x, y, q: q == P['NEWS'], P['OUT'])


# ------------------------------------------------------------------ 2. badge « Bonjour, je m'appelle »
def badge(P=PAL_A, green=None):
    im = Img(32, 32)
    m, n = 11.6, 6.4
    F = paper_frame(m, n, oy=6.5)

    def f(x, y, old):
        u, v = F.to_uv(x + .5, y + .5)
        if u < 0 or u > m or v < 0 or v > n: return None
        cr = 0.55                                        # coins arrondis
        for cu, cv_ in ((cr, cr), (m - cr, cr), (cr, n - cr), (m - cr, n - cr)):
            if (u < cr or u > m - cr) and (v < cr or v > n - cr) and math.hypot(u - cu, v - cv_) > cr: return None
        if v < 2.35:                                     # bandeau rouge, « HELLO » en clair
            if 0.85 <= v < 1.45 and words(u, 1, 1.6, m - 1.6, 4, wmin=1.0, wmax=1.0, gap=0.35): return P['BAND_TXT']
            return P['BAND'] if v < 2.0 else P['BAND2']
        if v > n - 0.8: return P['BAND']
        if 3.2 <= v < 4.7:                               # le nom, écrit à la main avec soin
            w = 0.5 * math.sin(u * 2.4) + 3.95
            if abs(v - w) < 0.32 and 2.2 < u < m - 2.0: return green['g'] if green else P['NAME']
        return P['CARD']
    im.shader(f)
    return _finish(im, P['CARD2'], lambda x, y, q: q == P['CARD'], P['OUT'])


# ------------------------------------------------------------------ 3. journal d'un visiteur (carnet trop parfait)
def journal(P=PAL_A, green=None):
    im = Img(32, 32)
    cols = dict(cover=P['COVER'], spine=P['SPINE'], pages=P['PAGES'], pages_d=P['PAGES_D'])
    T = (15, 3.0); a = (-12.5, 6.4); b = (14.2, 13.4); t = 3.8
    L, R, B = book_shape(im, T, a, b, t, cols)
    Fc = Frame(T, a, b)

    def f(x, y, old):
        if old != cols['cover']: return ...
        u, v = Fc.to_uv(x + .5, y + .5)
        if 0.10 < v < 0.17: return P['STRAP']             # liseré
        if 0.83 < v < 0.90: return P['STRAP']
        if 0.22 < u < 0.70 and 0.28 < v < 0.56:           # étiquette, deux lignes écrites
            if 0.30 < u < 0.62 and 0.36 < v < 0.41: return P['LABEL_INK']
            if 0.30 < u < 0.52 and 0.45 < v < 0.50: return P['LABEL_INK']
            return P['LABEL']
        return ...
    im.shader(f)
    if green:   # fermoir des visiteurs : une pierre verte qui luit (sur le liseré), et un signet vert
        cx, cy = Fc.to_px(0.47, 0.80)
        glow = mix(P['COVER'], green['G'], 0.35)
        im.stamp([".hhh.", "hgggh", "hgGgh", "hgggh", ".hhh."], int(cx) - 2, int(cy) - 2,
                 {'g': green['g'], 'G': green['G'], 'h': glow}, where=lambda x, y, q: q is not None)
        sx, sy = B[0] + (R[0] - B[0]) * 0.45, B[1] + (R[1] - B[1]) * 0.45
        im.stamp(["g", "g", "d"], int(sx), int(sy) + 1, {'g': green['g'], 'd': green['gd']})
    im.rim(mix(P['COVER'], (255, 255, 255), 0.18), [(0, 1), (-1, 0)], lambda x, y, q: q == cols['cover'])
    im.outline(P['OUT'])
    return im


# ------------------------------------------------------------------ 4. rapport de l'armée « Secteur 7 »
def rapport(P=PAL_A, green=None):
    im = Img(32, 32)
    m, n = 9.2, 11.0
    F = paper_frame(m, n, oy=1)
    su0, su1, sv0, sv1 = 4.6, 8.4, 6.8, 9.6           # tampon rouge en bas à droite

    def f(x, y, old):
        u, v = F.to_uv(x + .5, y + .5)
        if u < 0 or u > m or v < 0 or v > n: return None
        if v < 1.7:                                      # en-tête kaki avec deux lignes claires
            if 0.55 <= v < 0.9 and 0.9 < u < m - 3.2: return P['OLIVE_L']
            return P['OLIVE']
        if su0 <= u <= su1 and sv0 <= v <= sv1:
            if u < su0 + 0.42 or u > su1 - 0.42 or v < sv0 + 0.4 or v > sv1 - 0.4: return P['RED']
            if sv0 + 0.95 <= v < sv0 + 1.35 and su0 + 0.9 < u < su1 - 0.9: return P['RED']
            return P['PAP']
        if v >= 2.3 and v < n - 0.6:
            row = int((v - 2.3) / 1.15); fr = (v - 2.3) - row * 1.15
            lim = su0 - 0.5 if v > sv0 - 0.4 else m - 0.8
            if fr < 0.4 and words(u, row, 0.8, lim, 41, wmin=1.3, wmax=3.0, gap=0.5): return P['TYPE']
        return P['PAP']
    im.shader(f)
    if green:   # bout de carte agrafé, avec un cercle vert : l'endroit du site
        mx0, my0 = 2, 17
        for j in range(9):
            for i in range(10):
                x, y = mx0 + i, my0 + j
                c = C('#c9cfa8') if (i + 2 * j) % 7 else C('#a9b088')
                if (i - 5) ** 2 / 9 + (j - 4) ** 2 / 9 >= 0.6 and (i - 5) ** 2 / 9 + (j - 4) ** 2 / 9 <= 1.25:
                    c = green['g']
                if i == 2 and 3 <= j <= 7: c = C('#8a8f74')
                im.set(x, y, c)
        im.set(mx0 + 5, my0 + 4, green['G'])
    # trombone en haut à gauche
    def seg(u0, v0, u1, v1, c):
        a_ = F.to_px(u0, v0); b_ = F.to_px(u1, v1); im.line(a_[0], a_[1], b_[0], b_[1], c)
    seg(1.2, -0.9, 1.2, 2.6, P['CLIP']); seg(2.4, -0.9, 2.4, 2.0, P['CLIP'])
    seg(1.2, -0.9, 2.4, -0.9, P['CLIP']); seg(1.7, -0.3, 1.7, 1.6, P['CLIPD'])
    return _finish(im, P['PAP2'], lambda x, y, q: q == P['PAP'], P['OUT'])


# ------------------------------------------------------------------ 5. note de service du 8 juillet (papier canari, pliée)
def note(P=PAL_A, green=None):
    im = Img(32, 32)
    m, n = 8.0, 9.0
    F = paper_frame(m, n, oy=3.5)
    fold = n * 0.5

    def f(x, y, old):
        u, v = F.to_uv(x + .5, y + .5)
        if u < 0 or u > m or v < 0 or v > n: return None
        if u > m - 1.5 and v < 1.5 and (u - (m - 1.5)) > v: return None          # coin corné
        if abs(v - fold) < 0.22: return P['MEMO2']                                 # pli
        # bande rouge « DIFFUSION RESTREINTE » (tamponnée le long de la feuille)
        if 2.0 <= v < 3.3 and 0.5 < u < m - 0.5:
            if 2.45 <= v < 2.85 and words(u, 3, 1.1, m - 1.1, 9, wmin=0.9, wmax=1.6, gap=0.4): return P['MEMO']
            return P['RED']
        if 1.7 <= v < 3.6: return P['MEMO'] if not (0.5 < u < m - 0.5) else P['MEMO']
        if 0.7 <= v < 1.1 and 0.8 < u < m - 2.8: return P['HEAD']
        if v >= 3.7 and v < n - 0.6:
            row = int((v - 3.7) / 1.1) + 2; fr = (v - 3.7) - (row - 2) * 1.1
            if fr < 0.4 and words(u, row, 0.8, m - 0.8, 23, wmin=1.2, wmax=2.8, gap=0.5):
                if green and row == 4: return green['g']
                return P['MEMO_INK']
            if green and row == 4 and fr < 0.62: return mix(P['MEMO'], green['G'], 0.45)    # surligné vert
        return P['MEMO']
    im.shader(f)
    # le coin corné, replié
    cx, cy = F.to_px(m - 1.5, 0.0)
    return _finish(im, P['MEMO2'], lambda x, y, q: q == P['MEMO'], P['OUT'])


# ------------------------------------------------------------------ 6. reçu du prêteur sur gages (étiquette à ficelle)
def recu(P=PAL_A, green=None):
    im = Img(32, 32)
    m, n = 5.6, 11.6
    F = paper_frame(m, n, ox=None, oy=2.2)
    perf = 7.6

    def f(x, y, old):
        u, v = F.to_uv(x + .5, y + .5)
        if u < 0 or u > m or v < 0 or v > n: return None
        if v < 1.3 and (u < 1.3 - v or u > m - 1.3 + v): return None              # coins coupés en haut
        if math.hypot(u - m / 2, v - 1.5) < 0.42: return None                       # trou
        if math.hypot(u - m / 2, v - 1.5) < 0.85: return P['HOLE']                  # renfort
        if abs(v - perf) < 0.2 and int(u * 2.2) % 2 == 0: return P['TAG2']         # pointillés
        if 2.6 <= v < 3.0 and 0.9 < u < m - 0.9: return P['TAG_INK']
        if 3.6 <= v < 6.9:
            row = int((v - 3.6) / 1.1); fr = (v - 3.6) - row * 1.1
            if fr < 0.4 and words(u, row, 0.8, m - 0.8, 51, wmin=0.9, wmax=1.8, gap=0.45): return P['TAG_INK']
        if 8.4 <= v < 9.3 and 1.0 < u < m - 1.0: return P['TAG_INK']               # numéro du talon
        if 10.0 <= v < 10.4 and 1.6 < u < m - 1.6: return P['TAG_INK']
        return P['TAG']
    im.shader(f)
    _finish(im, P['TAG2'], lambda x, y, q: q == P['TAG'], P['OUT'])
    # ficelle qui sort du trou et part en boucle vers le haut à droite
    hx, hy = F.to_px(m / 2, 1.5)
    col = green['g'] if green else P['STRING']
    pts = [(hx, hy), (hx + 3, hy - 3), (hx + 7, hy - 4), (hx + 10, hy - 2), (hx + 12, hy + 2)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        im.line(x0, y0, x1, y1, col, where=lambda x, y, q: q is None or q == P['HOLE'] or q == P['OUT'])
    return im


# ------------------------------------------------------------------ 7. cahier de l'opérateur radio (0.5.0)
def cahier(P=PAL_A, green=None):
    """Registre de l'armée vu de 3/4 comme le carnet (même forme), couverture olive, étiquette au pochoir « LOG »,
    tranche toilée sombre. Touche verte (style C) : le crayon de l'opérateur posé en travers du plat."""
    im = Img(32, 32)
    cols = dict(cover=P['OLIVE'], spine=mix(P['OLIVE'], P['OUT'], 0.45), pages=P['PAGES'], pages_d=P['PAGES_D'])
    T = (15, 3.0); a = (-12.5, 6.4); b = (14.2, 13.4); t = 4.6
    L, R, B = book_shape(im, T, a, b, t, cols)
    Fc = Frame(T, a, b)

    def f(x, y, old):
        if old != cols['cover']: return ...
        u, v = Fc.to_uv(x + .5, y + .5)
        if u < 0.12: return cols['spine']                 # dos toilé
        if 0.30 < u < 0.78 and 0.22 < v < 0.46:           # étiquette blanche, « LOG » au pochoir puis une ligne
            if 0.38 < u < 0.70 and 0.27 < v < 0.33: return P['HEAD']
            if 0.38 < u < 0.60 and 0.37 < v < 0.41: return P['TYPE']
            return P['OLIVE_L']
        return ...
    im.shader(f)
    im.rim(mix(P['OLIVE'], (255, 255, 255), 0.16), [(0, 1), (-1, 0)], lambda x, y, q: q == cols['cover'])
    if green:   # le crayon vert, en travers, du coin bas-gauche du plat vers le haut
        x0, y0 = Fc.to_px(0.30, 0.86)
        x1, y1 = Fc.to_px(0.86, 0.58)
        im.line(x0, y0, x1, y1, green['g'], where=lambda x, y, q: q is not None)
        im.line(x0, y0 + 1, x1, y1 + 1, green['gd'], where=lambda x, y, q: q is not None)
        im.stamp(["p"], int(x1), int(y1), {'p': P['PAGES']})       # bout taillé
    im.outline(P['OUT'])
    return im


FUNCS = [programme, badge, journal, rapport, note, recu, cahier]


def main(out, P=PAL_A, green=None):
    os.makedirs(out, exist_ok=True)
    for (fname, _, _), fn in zip(OBJETS, FUNCS):
        im = fn(P, green)
        im.save(os.path.join(out, fname + '.png'))
        print(fname, im.w, 'x', im.h, len(im.colors()), 'couleurs')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
