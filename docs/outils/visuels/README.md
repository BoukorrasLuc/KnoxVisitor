# Outils des images (repris de Retro Ray Gun 0.3.0)

Scripts en Python standard (aucune bibliothèque à installer), à lancer avec `python3 -I -B`, depuis ce dossier. Ils
ont dessiné le Rayon du Visiteur (ex « pistolet de politesse », version « Goutte », V1 de la direction « Nacre et
verre ») et les icônes des six papiers de l'histoire (style C « le fil vert »), choisis par le joueur sur une page de
variantes pour Retro Ray Gun 0.3.0. Chaque commande ci-dessous refait **exactement** (octet pour octet) les fichiers
du mod (vérifié le 30/11/2026 ; le Rayon, son icône, la charge et les papiers le 01/12/2026).

| Fichier du mod (`mod/Contents/mods/KnoxVisitor/42/media/`) | Commande |
|---|---|
| `models_X/KnoxVisitor/VisitorRay.x`, `textures/KnoxVisitor/VisitorRay.png` (style « esprit du jeu ») | `make_origin_model.py 1 <dossier 42>` |
| `textures/Item_KV_VisitorRay.png` (icône retouchée en aplats) | `make_origin_model.py 1 <tmp> IconModel --epais=2.0` puis `icone_propre.py <tmp>/media/models_X/KnoxVisitor/IconModel.x <tmp>/media/textures/KnoxVisitor/IconModel.png <sortie.png> style` |
| `textures/KnoxVisitor/VisitorRayCharge.png`, `textures/Item_KV_VisitorRayCharge.png` | `charge_style.py <dossier 42>` |
| `textures/Item_KV_{TVListing1954,PawnTicket,ArmyMemo,JulietReport,VisitorJournal,NameBadge,RadioLog}.png` (style « esprit du jeu » ; `RadioLog` : 0.5.0) | `papiers_style_c.py <dossier de sortie>` |

Style « esprit du jeu » (1er décembre 2026, règles : la fiche `style-pz.md` du skill de documentation de l'auteur) : le
Rayon garde le maillage et le dépliage de la Goutte (le `.x` ne change pas d'un octet) mais sa texture est repeinte
comme la soucoupe style C : alliage terne au lieu de la nacre (plus d'irisation ni de blanc), cuivre oxydé et
vert-de-gris, verre fumé, bobine verte à peine visible, cristal éteint, grain, marbrure, rayures, suie et terre
(`materials_v1` et `worn` de `make_origin_model.py`) ; l'icône prend les tons assortis (palette `style` de
`icone_propre.py`, contour brun très sombre). La Goutte nacrée d'origine se refait encore avec
`make_origin_model.py 1n <dossier>` et la palette `v1`. La charge (texture posée sur le maillage du jeu
`WorldItems/Battery`, même disposition que `Battery.png`, et son icône) n'est plus la cellule vert néon de Retro Ray
Gun (`make_assets.py`) : `charge_style.py` dessine une fiole de verre terne, liquide vert pâle, bouchons de métal
sombre usé et joints rouge sombre. Les papiers gardent le dessin du style C et leur touche verte, mais c'est le vert
d'une encre ou d'un crayon (`GREEN_C` de `papiers_style_c.py`, #4d7349) au lieu du vert néon ; bandeau du badge,
tampon du rapport et bande de la note en rouge sombre ; papiers blanc cassé un peu plus gris : aucun pixel vif.

Le reste : petit moteur de rendu (`rendu3d.py`, `toile.py`, `font5x7.py`, `pixlib.py`, `png_rw.py`), dessin commun et
style A des papiers (`papiers_commun.py`, `papiers_style_a.py`, base du style C), mesures (`measure.py`, `palette.py`).

Repère du modèle : celui du pistolet à rayons de Retro Ray Gun (lui-même calé sur le pistolet 9 mm du jeu), pour garder
ses points d'attache `world` et `Bip01_Prop2` (`scripts/KnoxVisitor/KV_Models.txt`, modèle `VisitorRay`).
