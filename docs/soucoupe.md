# La soucoupe V2 « La Brisée » en modèles de sprite (lot « soucoupe », 0.1.0)

La soucoupe est un objet du monde par case : chaque objet porte une tuile vanilla (pour la collision) et un modèle 3D
donné par `IsoObject:setSpriteModelName("KnoxVisitor.<morceau>_r<rotation>")`. Le jeu ne fait jamais cet appel
lui-même : **le premier essai en jeu est décisif** (procédure plus bas).

## Fichiers

| Fichier | Rôle |
|---|---|
| `mod/.../42/media/lua/server/KnoxVisitor/KV_Saucer.lua` | `KnoxVisitor.Saucer.place`, `footprint`, `placePair`, `placeOne` (une case, pour construire au fil du chargement), `clear`, commande de debug, protection contre la masse (serveur) |
| `mod/.../42/media/lua/server/KnoxVisitor/KV_SaucerData.lua` | généré : cases de chaque groupe, collision, place des groupes dans la scène |
| `mod/.../42/media/lua/client/KnoxVisitor/KV_SaucerClient.lua` | menu de debug (clic droit), curseur de la masse, réponse du serveur |
| `mod/.../42/media/scripts/KnoxVisitor/KV_Saucer{A,B,D}.txt` | générés : un `model` et quatre `spriteModel` (0, 90, 180, 270) par morceau |
| `mod/.../42/media/models_X/KnoxVisitor/Saucer/*.x` | générés : 62 morceaux (A 25, B 24, débris D 13) |
| `mod/.../42/media/textures/KnoxVisitor/Saucer.png` | générée : la texture 512 x 512 de `make_saucer.py 2 --sans-sol` |
| `dev/soucoupe/decoupe_soucoupe.py` | construit, coupe et écrit tout ce qui précède |
| `dev/soucoupe/controle_soucoupe.py` | image de contrôle `docs/images/soucoupe_controle.png` |
| `dev/test_saucer.lua` | banc hors jeu (13 cas, 43 mutations) |
| `dev/soucoupe/make_saucer.py`, `rendu3d.py`, `scene.py`, `mannequin.py`, `toile.py`, `font5x7.py` | copies des outils du scratchpad (constructeur choisi, moteur de rendu maison) |

Refaire : `python3 -I -B dev/soucoupe/decoupe_soucoupe.py`, puis `lua dev/test_saucer.lua` et
`lua dev/test_saucer.lua --mutations`, puis `python3 -I -B dev/soucoupe/controle_soucoupe.py`.
Avec `--verifier=<dossier>`, l'outil contrôle que le modèle recollé est octet pour octet celui de
`make_saucer.py 2 <dossier> --sans-sol`.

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
  (serveur) refusent les objets marqués `KV_saucer`.

## Multijoueur

| Quoi | Qui |
|---|---|
| Poser, enlever les morceaux | serveur (`server/` s'arrête chez les joueurs) ; `transmitCompleteItemToClients`, `transmitRemoveItemFromSquare` |
| Voir la soucoupe | chaque joueur (objet reçu avec son nom de modèle et sa ModData) |
| Commande de debug | le joueur demande (`sendClientCommand`, aussi en solo : `SinglePlayerClient` -> `SinglePlayerServer` -> `OnClientCommand`) ; le serveur accepte si `getDebug()` ou `Capability.UseBrushToolManager`, case à 40 cases au plus du joueur, rotation 0/90/180/270 |

## Essai en jeu (⏳)

1. Lancer le jeu avec `-debug`, partie solo, se placer sur un terrain plat et dégagé (parking, champ).
2. Clic droit sur le sol, à 6 ou 7 cases du personnage : **[KV debug] Saucer** > *Place saucer here, rotation 0*.
3. Attendu : les deux moitiés et les débris comme sur `rendu_v2.png` (moitié au dôme fendu à gauche, l'autre à
   droite, halo de cuivre entre les deux) ; le personnage dit « KV debug: saucer placed … (62 pieces) ».
   On ne passe pas à travers la coque ; on marche sur les débris.
4. Essayer les rotations 90, 180, 270 (la scène tourne dans le sens des aiguilles) puis *Remove saucer pieces near here*.
5. À signaler : des rochers (`boulders_0`) ou des panneaux tombés à la place du modèle (modèle non trouvé) ; une
   soucoupe « en morceaux décalés » aux bords des cases, chaque morceau retourné nord-sud (relancer la découpe avec `--miroir`, autre hypothèse sur l'importeur .x) ; des
   morceaux qui disparaissent au bord de l'écran ; `console.txt` (lignes `[KnoxVisitor] saucer:`).
