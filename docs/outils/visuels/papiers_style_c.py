"""Papiers de l'histoire - style C, le fil vert : le dessin du style A (perspective et contour du jeu), une palette un
peu plus froide, et sur chaque objet UNE touche du vert du rayon (les verts des icônes du mod) : le programme entouré
au crayon vert, le nom écrit à l'encre verte, la pierre qui luit sur le fermoir du journal, le cercle vert sur le bout
de carte agrafé au rapport (c'est lui qui marque le site), la ligne surlignée de la note, la ficelle verte du reçu.
À 16 px, la touche verte suffit à reconnaître les objets de l'histoire.
    python3 -I -B papiers_style_c.py <dossier_sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixlib import C
import papiers_style_a as A

PAL_C = dict(A.PAL_A)
PAL_C.update(
    OUT=C('#1a1c1e'),
    NEWS=C('#c9c8bf'), NEWS2=C('#a2a198'),
    BAND=C('#a43a32'), BAND2=C('#7a2a24'), BAND_TXT=C('#d9c3bf'),
    COVER=C('#3f4a58'), SPINE=C('#28303a'), LABEL=C('#d8d6cc'), LABEL_INK=C('#5c5e66'), STRAP=C('#2a313a'),
    PAGES=C('#cfcab4'), PAGES_D=C('#8f8a76'),
    MEMO=C('#cfd6de'), MEMO2=C('#9ea8b2'), MEMO_INK=C('#4e5560'),
    TAG=C('#cdbb8c'), TAG2=C('#a3925f'),
)

if __name__ == '__main__':
    A.main(sys.argv[1] if len(sys.argv) > 1 else '.', PAL_C, A.GREEN)
