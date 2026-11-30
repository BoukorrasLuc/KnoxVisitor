# Outils des images (repris de Retro Ray Gun 0.3.0)

Scripts en Python standard (aucune bibliothèque à installer), à lancer avec `python3 -I -B`, depuis ce dossier. Ils
ont dessiné le Rayon du Visiteur (ex « pistolet de politesse », version « Goutte », V1 de la direction « Nacre et
verre ») et les icônes des six papiers de l'histoire (style C « le fil vert »), choisis par le joueur sur une page de
variantes pour Retro Ray Gun 0.3.0. Chaque commande ci-dessous refait **exactement** (octet pour octet) les fichiers
du mod (vérifié le 30/11/2026).

| Fichier du mod (`mod/Contents/mods/KnoxVisitor/42/media/`) | Commande |
|---|---|
| `models_X/KnoxVisitor/VisitorRay.x`, `textures/KnoxVisitor/VisitorRay.png` | `make_origin_model.py 1 <dossier 42>` |
| `textures/Item_KV_VisitorRay.png` (icône retouchée en aplats) | `make_origin_model.py 1 <tmp> IconModel --epais=2.0` puis `icone_propre.py <tmp>/media/models_X/KnoxVisitor/IconModel.x <tmp>/media/textures/KnoxVisitor/IconModel.png <sortie.png> v1` |
| `textures/Item_KV_{TVListing1954,PawnTicket,ArmyMemo,JulietReport,VisitorJournal,NameBadge}.png` | `papiers_style_c.py <dossier de sortie>` |

`textures/Item_KV_VisitorRayCharge.png` et `textures/KnoxVisitor/VisitorRayCharge.png` sont l'icône et la texture de
la cellule d'énergie de Retro Ray Gun (son `make_assets.py`), copiées telles quelles.

Le reste : petit moteur de rendu (`rendu3d.py`, `toile.py`, `font5x7.py`, `pixlib.py`, `png_rw.py`), dessin commun et
style A des papiers (`papiers_commun.py`, `papiers_style_a.py`, base du style C), mesures (`measure.py`, `palette.py`).

Repère du modèle : celui du pistolet à rayons de Retro Ray Gun (lui-même calé sur le pistolet 9 mm du jeu), pour garder
ses points d'attache `world` et `Bip01_Prop2` (`scripts/KnoxVisitor/KV_Models.txt`, modèle `VisitorRay`).
