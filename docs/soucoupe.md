# La soucoupe V2 « La Brisée » et le camion remorque en modèles de sprite (lot « soucoupe », 0.1.0)

La soucoupe et le camion remorque du poste V1 sont des objets du monde, un par case : chaque objet porte une tuile
vanilla (pour la collision) et un modèle 3D donné par `IsoObject:setSpriteModelName("KnoxVisitor.<morceau>_r<rotation>")`.
Essai en jeu du 30/11 (commit 244cde2, solo, -debug) : la soucoupe s'affiche comme `rendu_v2.png`, sans raccord
visible ; la coque bloque le passage ; les rotations 90, 180 et 270 marchent. Le camion n'est pas encore essayé (⏳).

## Refaire tous les modèles : une commande

```
python3 -I -B dev/soucoupe/refaire.py [--depuis-constructeurs] [--seuil=0.40] [--mutations] [--sans-controle]
```

Elle découpe la soucoupe et les props depuis `dev/soucoupe/sources/`, écrit tout ce qui va dans le mod (morceaux .x,
textures, scripts, données Lua), lance le banc (`lua dev/test_saucer.lua`, et ses mutations avec `--mutations`) et
refait les deux images de contrôle (`docs/images/soucoupe_controle.png`, `docs/images/props_controle.png`) ; elle
s'arrête si un pixel diffère entre les sources et les morceaux recollés. Environ une minute ; deux passages donnent
les mêmes octets.

**Sources** (`dev/soucoupe/sources/`, liste dans `sources.json`) :

| Fichier | Contenu |
|---|---|
| `soucoupe_A.x`, `soucoupe_B.x`, `soucoupe_D.x` | la soucoupe, un fichier par groupe (A grande moitié au dôme fendu, B moitié relevée, D débris au sol), tous dans le repère de la scène entière (A + B + D = la scène du rendu) |
| `soucoupe.png` | la texture de la soucoupe (aussi celle de la moitié B sur le camion) → `textures/KnoxVisitor/Saucer.png` |
| `camion_v1.x`, `camion_v1.png` | le camion du poste V1 → `textures/KnoxVisitor/TruckV1.png` |
| `demi_b_v1.x` | la moitié B sanglée sur le plateau, dans le repère du camion |
| `sources.json` | groupes de la soucoupe ; pour chaque prop : ses parties (`.x`, texture source, nom de texture dans le mod) et `avant` = X, Z du milieu du pare-chocs avant |

**Règles pour une nouvelle version** (style refait, etc.) :
- repère des sources = celui des constructeurs et des rendus choisis : mètres, +X est, +Y haut, +Z sud, vu du
  sud-ouest ; origine au sol ; rien sous y = 0 ; un seul maillage et une seule matière par fichier ;
- faces vers l'extérieur (normale du fichier = sens des sommets, volume signé positif, comme les .x vanilla) ;
  les surfaces fines (sangles, fanions, éclats) en double face ; uv dans 0..1, v = 0 en haut de la texture ;
- **nouvelle texture**, même dépliage : remplacer le `.png` dans `sources/`, puis `refaire.py` ;
- **texture du camion** : elle est peinte par `make_camion.py` (style « esprit du jeu » du 2026-12-01 : olive mat
  passé, délavé, éclats d'apprêt, rouille aux arêtes et en bas, boue, AO peinte, grain ; pochoirs ternis, feux
  éteints, fanions rouge sombre) ; `python3 -I -B dev/soucoupe/make_camion.py 1 dev/soucoupe/sources --texture`
  réécrit `camion_v1.png` seule (le `.x` ne bouge pas), puis `refaire.py` ;
- **nouveau maillage** : remplacer le `.x` (soucoupe : un fichier par groupe, mêmes places dans la scène) ;
- **un constructeur Python a changé** (`make_saucer.py`, `make_camion.py`) : `refaire.py --depuis-constructeurs`
  réécrit les sources (contrôle : A + B + D = le modèle entier de `make_saucer.py 2 --sans-sol`) ;
- **nouveau prop** : l'ajouter dans `sources.json` (rubrique `props`), il est découpé et décrit dans
  `KV_PropsData.lua` ; le banc et l'image de contrôle sont à étendre pour lui.
Le quart de tour (caméra du jeu au sud-est) et le miroir vers le repère du jeu sont faits par la découpe : les
sources restent dans le repère des rendus.

## Fichiers

| Fichier | Rôle |
|---|---|
| `mod/.../42/media/lua/server/KnoxVisitor/KV_Props.lua` | moteur commun (`KnoxVisitor.PropEngine` : tuiles, marques, envoi aux joueurs, nettoyage) et `KnoxVisitor.Props` |
| `mod/.../42/media/lua/server/KnoxVisitor/KV_Saucer.lua` | `KnoxVisitor.Saucer`, commande de debug, protection contre la masse (serveur) |
| `mod/.../42/media/lua/server/KnoxVisitor/KV_SaucerData.lua`, `KV_PropsData.lua` | générés : cases, collision, place des groupes, pare-chocs et sens de marche |
| `mod/.../42/media/lua/client/KnoxVisitor/KV_SaucerClient.lua` | sous-menu « Saucer » du menu commun [KV debug] (`KV_DebugMenu.lua`), curseur de la masse, réponse du serveur |
| `mod/.../42/media/scripts/KnoxVisitor/KV_Saucer{A,B,D}.txt`, `KV_PropTruckV1.txt` | générés : un `model` et quatre `spriteModel` (0, 90, 180, 270) par morceau |
| `mod/.../42/media/models_X/KnoxVisitor/Saucer/*.x` | générés : 108 morceaux (A 26, B 26, débris D 56) |
| `mod/.../42/media/models_X/KnoxVisitor/Props/TruckV1/*.x` | générés : 85 morceaux (camion 58, moitié B 27) sur 62 cases |
| `mod/.../42/media/textures/KnoxVisitor/Saucer.png`, `TruckV1.png` | copiées des sources |
| `dev/soucoupe/refaire.py` | **la commande** |
| `dev/soucoupe/decoupe_soucoupe.py`, `decoupe_props.py` | découpe (bibliothèque et commandes seules) |
| `dev/soucoupe/sources_depuis_constructeurs.py` | sources depuis `make_saucer.py`, `make_camion.py`, `demi_b.py` |
| `dev/soucoupe/controle_soucoupe.py`, `controle_props.py` | images de contrôle |
| `dev/test_saucer.lua` | banc hors jeu (18 cas, 68 mutations), `--placements` pour les images |
| `dev/soucoupe/make_saucer.py`, `make_camion.py`, `demi_b.py`, `rendu3d.py`, `scene.py`, `mannequin.py`, `toile.py`, `font5x7.py` | copies des constructeurs et du moteur de rendu maison (scratchpad) |

## Interface pour le lot « port »

- `KnoxVisitor.Saucer.place(half, x, y, z, rot)`, `footprint(half, rot)`, `placeOne(half, x, y, z, rot, sx, sy)` :
  groupes `"A"`, `"B"`, `"D"`.
- **Le cratère du site L = moitié A + débris, sans B** : `KnoxVisitor.Saucer.placeCrater(x, y, z, rot)` (centre de la
  scène en x, y ; mêmes places que dans le rendu, l'endroit de B reste vide) ; ou
  `placePair(x, y, z, rot, { "A", "D" })` ; cases : `footprintPair(rot, { "A", "D" })`.
  `placePair(x, y, z, rot)` sans liste pose toujours A + B + D.
- **Le camion remorque avec la moitié B** : `KnoxVisitor.Props.place("truckV1", x, y, z, rot)` (case centre),
  `footprint`, `placeOne` (0, 1 ou 2 objets par case), `heading(name, rot)`, `rotFor(name, heading)`,
  `frontOffset(name, rot)` et `placeFront("truckV1", fx, fy, z, heading)` : pare-chocs avant sur la case (fx, fy),
  sens de marche `"N"`, `"E"`, `"S"` ou `"W"` (comme `front` et `heading` de `bases.lua`). Rotation 0 : l'avant
  regarde le sud, côté conducteur à l'est ; 90 : l'ouest ; 180 : le nord ; 270 : l'est.
- Marques : `KV_site = true` partout ; `KV_saucer = "A" | "B" | "D"` ou `KV_prop = "truckV1"`. Reposer au même
  endroit ne double rien ; la soucoupe et le camion ne s'effacent pas l'un l'autre ; `Saucer.clear` et `Props.clear`
  n'enlèvent que les leurs.

## Ce que fait le jeu (42.22.2, classes du jar lues avec `jdis.py`)

- **Bloc `spriteModel`** (`SpriteModel.Load`) : `modelScript`, `translate`, `rotate`, `scale` sont lus sans test
  (obligatoires) ; `translate` et `rotate` sont coupés par `split(" ")` : trois nombres séparés par **un** espace.
  `SpriteModels.fromScriptManager` relie un bloc nommé `<jeu>_<entier>` à la tuile de ce nom : nos noms finissent
  par `_r0`, `_r90`… (pas un entier).
- **Nom du modèle sur l'objet** : `IsoObject.getSpriteModel` lit `spriteModelName` d'abord, seulement si l'objet a une
  tuile (sinon il n'est jamais résolu) ; le nom est sauvé avec l'objet et envoyé par `transmitCompleteItemToClients`.
- **Où il est dessiné** : `IsoObject.render` appelle `renderModel(x + 0,5, y + 0,5, z)` (centre de la case) et ne
  dessine pas la tuile si le modèle est prêt ; s'il manque, la tuile 2D s'affiche. Décalage vertical : seulement si
  la tuile a `IsSurfaceOffset` (pas `boulders_0`).
- **Chaîne de transformation** (`IsoObjectModelDrawer.renderMain` @676-807, `FBORenderChunkCamera.pushModelViewMatrix`,
  `FBORenderItems$ChunkCamera.Begin`) : `translate(-tx/1,5, ty/1,5, tz/1,5)`, `rotateXYZ(rx, -ry, rz)`,
  `scale(ModelScript.scale)` (`undoCoreScale = true` : x 2/3, `ModelScript.Load` @460-476), `scale(spriteModel.scale)` ;
  caméra : `scale(-1,5, 1,5, 1,5)` et rotations Y qui s'annulent sauf une demi-tour, soit `diag(1,5 ; 1,5 ; -1,5)`.
  Résultat : `translate` x = est, z = sud, en cases ; maillage chargé : **+X = ouest, +Y = haut, +Z = sud**,
  1 unité = 1 case (1 étage = 2,449).
- **Preuves de ce repère** dans les données vanilla (`media/spriteModels.txt`) :
  - rampe `ramps_01` (`ramp20.glb`, segment *k* à z = -(k-1) dans le fichier) : le `translate` annule exactement la
    place du segment dans les quatre orientations, avec le z du .glb retourné au chargement et `rotateY` de JOML ;
  - radios `appliances_radio_01_0..3` (`Facing` S, E, N, W) : poussées de 0,14 à 0,25 case vers le mur de dos
    (translate z négatif = nord pour Facing S, x négatif = ouest pour Facing E) et tournées de 180, -90, 0, 90 :
    seul « +X = ouest » met la face avant du bon côté pour E et W.
- **Fichiers .x** : `FileTask_LoadMesh.loadX` passe par assimp avec `MAKE_LEFT_HANDED` (comme .glb et .fbx) ;
  l'importeur .x d'assimp passe le fichier en repère direct, le jeu le remet en repère indirect : les coordonnées du
  .x sont celles du jeu. Sens des faces : normale géométrique (produit vectoriel direct) = normale du fichier, comme
  **tous** les .x vanilla contrôlés (24 fichiers d'armes et d'objets, 92 à 100 %) et nos 62 morceaux.
  `mesh = fichier|nom` existe aussi pour les .x (`ProcessedAiScene.findMesh`), mais un fichier par morceau est
  plus sûr.
- **Caméra du jeu** : au **sud-est**, elle regarde le nord-ouest (`IsoUtils` : écran x = (x - y) * 32, écran
  y = (x + y) * 16 ; capture du site 0.3.0 : le sillon tracé vers le nord-ouest (-k, -k) monte tout droit à l'écran).
  Les rendus choisis (`rendu_v2.png`) sont vus du sud-ouest : la découpe tourne la scène d'un quart de tour pour que
  le jeu la montre comme le rendu (et que le reflet peint du dôme regarde la caméra).
- **Taille** : un morceau ne sort jamais de sa case, donc jamais du tampon de son bloc de 8 x 8 cases ; hauteur
  maximale 2,46 m (le tampon d'un bloc d'un étage laisse 2,5 étages au-dessus du sol, `extraHeightForJumboTrees`).

## Tuiles et collision

- Case bloquante (`solid` dans les données, coque sur au moins 40 % de la case) : **`boulders_0`** — `solidtrans`,
  `BlocksPlacement`, `IsLow`, `Surface = 12` sans `IsSurfaceOffset`, pas de `CustomName` (ni minerai
  `IsoObject.isOre`, ni « ramasser » `ISPickUpGroundCoverItem`), pas `IsMoveAble`, pas de conteneur, ininflammable.
- Case libre (bords fins, débris) : **`street_decoration_01_48`** — seulement `MaterialType`.
- Écartées : `camping_04_*` (invisibles mais `IsMoveAble` + `CustomItem` : on ramasserait une tente),
  `floors_burnt_01_1/2` (cendres : `ISClearAshes` les balaie), `boulders_8..15` (`CustomName` : ramassables),
  `vegetation_farming_*`, `d_generic_*` (`canBeRemoved`), `boulders_36..39` (pas d'image dans les .pack).
- La masse ne casse pas un morceau : `ISDestroyCursor.canDestroy` (joueur) et `ISDestroyStuffAction.isValid`
  (serveur) refusent les objets marqués `KV_saucer` ou `KV_prop`.
- Camion : une case peut porter deux morceaux (camion + moitié B) ; une seule de leurs deux tuiles bloque.

## Multijoueur

| Quoi | Qui |
|---|---|
| Poser, enlever les morceaux | serveur (`server/` s'arrête chez les joueurs) ; `transmitCompleteItemToClients`, `transmitRemoveItemFromSquare` |
| Voir la soucoupe | chaque joueur (objet reçu avec son nom de modèle et sa ModData) |
| Commande de debug | le joueur demande (`sendClientCommand`, aussi en solo : `SinglePlayerClient` -> `SinglePlayerServer` -> `OnClientCommand`) ; le serveur accepte si `getDebug()` ou `Capability.UseBrushToolManager`, case à 40 cases au plus du joueur, rotation 0/90/180/270 ; actions : scène, cratère (A + D), une moitié, camion `truckV1`, nettoyage |

## Essai en jeu

Fait le 30/11 pour la soucoupe (rotation 0, puis 90, 180, 270 ; la coque bloque). À faire (⏳) :
1. Lancer avec `-debug`, partie solo, sur un terrain plat et dégagé d'au moins 20 x 8 cases (parking, champ).
2. Clic droit au sol, à 6 ou 7 cases du personnage : **[KV debug] > Saucer** > *Place army truck with half B here,
   rotation 0*. Attendu : le camion vert olive et sa remorque comme `rendu_camion_v1.png`, l'avant vers le bas à
   gauche de l'écran (le sud), la moitié B sanglée sur le plateau ; le personnage dit « … (85 pieces) ». On ne
   passe pas à travers le camion.
3. Essayer les rotations 90, 180 et 270 (le camion tourne dans le sens des aiguilles).
4. *Place crater (half A + debris) here* : la moitié au dôme fendu et les débris, sans l'autre moitié.
5. *Remove saucer pieces near here* enlève tout (soucoupe et camion) dans un rayon de 16 cases.
6. À signaler : rochers (`boulders_0`) ou panneaux tombés à la place d'un morceau (modèle non trouvé), raccords
   visibles, sangles jaunes qui clignotent sur la coque (elles la touchent presque), haut du camion coupé,
   `console.txt` (lignes `[KnoxVisitor] saucer:` et `[KnoxVisitor] props:`).
