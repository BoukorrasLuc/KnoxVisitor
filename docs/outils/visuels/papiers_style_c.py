"""Papiers de l'histoire - style C, le fil vert : le dessin du style A (perspective et contour du jeu), une palette un
peu plus froide, et sur chaque objet UNE touche du vert du rayon : le programme entouré au crayon vert, le nom écrit à
l'encre verte, la pierre terne sur le fermoir du journal, le cercle vert sur le bout de carte agrafé au rapport (c'est
lui qui marque le site), la ligne surlignée de la note, la ficelle verte du reçu.
À 16 px, la touche verte suffit à reconnaître les objets de l'histoire.

Style « esprit du jeu » (2026-12-01, guide pz-mod-docs/references/style-pz.md) : le vert est celui d'une encre ou
d'un crayon (#4d7349, saturation 37 %), plus le vert néon des premières icônes ; rouges imprimés et tampons rouge
sombre (#7c3a31, #86382e) ; papiers blanc cassé un peu plus gris, attache et trombone ternes. Aucun pixel vif.
    python3 -I -B papiers_style_c.py <dossier_sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixlib import C
import papiers_style_a as A

PAL_C = dict(A.PAL_A)
PAL_C.update(
    OUT=C('#1a1c1e'),
    NEWS=C('#c9c8bf'), NEWS2=C('#a2a198'),
    CARD=C('#dcd9cf'), CARD2=C('#b0aea4'),
    BAND=C('#7c3a31'), BAND2=C('#5c2b25'), BAND_TXT=C('#cbb9b1'),
    COVER=C('#3f4a58'), SPINE=C('#28303a'), LABEL=C('#d0cec4'), LABEL_INK=C('#5c5e66'), STRAP=C('#2a313a'),
    PAGES=C('#cfcab4'), PAGES_D=C('#8f8a76'),
    PAP=C('#d0d0c8'), PAP2=C('#9fa09a'), OLIVE=C('#5a6243'), OLIVE_L=C('#bfc2ac'), RED=C('#86382e'),
    CLIP=C('#aeb2b4'), CLIPD=C('#62686c'),
    MEMO=C('#c6ccd2'), MEMO2=C('#959ea6'), MEMO_INK=C('#4e5560'),
    TAG=C('#c4b386'), TAG2=C('#9c8c5c'), HOLE=C('#e0d6ba'),
)
# le vert du fil, éteint : encre, crayon, pierre terne (plus de néon)
GREEN_C = dict(G=C('#93a886'), g=C('#4d7349'), gd=C('#36523a'))

if __name__ == '__main__':
    A.main(sys.argv[1] if len(sys.argv) > 1 else '.', PAL_C, GREEN_C)
