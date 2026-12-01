# Journal des versions

Légende des tests en jeu : ✅ vérifié · ❌ problème · ⏳ pas encore testé

## 0.2.0 — 01/12/2026 (pas encore essayée en jeu)

Contient la correction de la 0.1.1 (le mod se charge en mode debug : plan du site découpé en étapes, 85 variables locales au plus par fonction ; `test_site` 34 cas, 165 mutations tuées sur 165).

**Le convoi de l'armée qui roule.** Au poste d'écoute (site L), le camion statique de la 0.1.0 devient un vrai convoi
(design B « Le lourd », choisi par le joueur) :
- **le tracteur M-994** (`Base.KV_ArmyTractor`) : 6x6 à nez plat, treuil, pare-buffle, roue de secours, deux coffres,
  gyrophare éteint, camouflage trois tons terni ;
- **la remorque surbaissée M-377** (`Base.KV_ArmyLowboyTrailer`) : 3 essieux jumelés, rampes relevées, chaînes,
  fanions, plaque « OVERSIZE LOAD » jaune passé, et **la moitié B de la soucoupe** dans son modèle.

Les deux se conduisent ; la remorque s'attelle au tracteur (menu radial du véhicule du jeu). Noms inventés (M-994 et
M-377 ne sont pas de vrais véhicules militaires connus : recherche du 01/12/2026). Détails et preuves :
[docs/convoi.md](docs/convoi.md).

**Modèles faits dans Blender.** Les modèles 3D du tracteur et de la remorque ne sont plus provisoires : ils sont
refaits dans **Blender 5.3.0** (règle du joueur du 01/12/2026), d'après la fiche de
[docs/convoi.md](docs/convoi.md#fiche-pour-le-modèle-blender) et le design B du prototype Python, en mieux fini
(biseaux, calandre, vitres, portes, pochoirs lisibles, jantes, sculptures des pneus, occlusion et usure cuites).
Ils sont en **FBX**, comme les véhicules du jeu, réglés sur des véhicules vanilla étudiés dans Blender
([calibrage](docs/convoi.md#calibrage-de-lexport-fbx)). Une seule commande refait tout :
`blender -b --factory-startup -P dev/blender/convoi.py -- tout` (environ 1 min).

### Ce qui change

- **Scripts** `media/scripts/KnoxVisitor/KV_Convoy.txt` (module `Base`) : briques de pièces vanilla (pneus, freins,
  suspensions, moteur, batterie, réservoir, pot, capot, chauffage, radio, phares, portes, vitres, pare-brise, sièges,
  boîte à gants, coffre), pièces « robustes » (`mechanicType = 2`), **aucune clé** (`neverSpawnKey`, comme les
  camions de la 0.1.0 : on démarre aux fils), attaches `trailer` (sellette, pivot) et `trailerfront` (crochets
  avant). Premières valeurs : tracteur 1 800, moteur 9 000, freins 160, vitesse 55 ; remorque 1 400.
- **Noms affichés** FR/EN : « Tracteur de l'armée M-994 », « Remorque surbaissée M-377 » (clés
  `IGUI_VehicleNameKV_ArmyTractor`, `IGUI_VehicleNameKV_ArmyLowboyTrailer` : `ISVehicleMenu.getVehicleDisplayName`).
- **Le site** (`KV_SiteServer.lua`) : `S.CONVOY` aux nouveaux noms ; `S.placeConvoy` refait :
  - la remorque puis le tracteur, posés au coin de leur case, à 5 cases l'un de l'autre (sellette et pivot au même
    point), puis `setAngles` (efface l'écart de ±11° que `addVehicleDebug` ajoute au hasard) ;
  - état de départ : essence **10 à 25 %**, batterie 55 à 80 % (elle marche), pièces usées 55 à 80 %, rouille 20 à
    40 %, portes **fermées mais pas verrouillées** (l'équipage a fui ; il n'y a de clé nulle part), pas d'alarme ;
  - **attelage par le serveur**, sans joueur, si le jeu dit que c'est possible (`canAttachTrailer`, puis
    `addPointConstraint(nil, …)`) ; sinon les deux restent **dételés, alignés, la sellette sous le pivot** (un clic
    dans le menu suffit) et le journal le dit ;
  - en mode « vehicles », **l'accessoire statique `truckV1` n'est plus posé** et la moitié B n'est jamais en double
    (ni au sol, ni au cratère) ;
  - replis : scripts absents → le camion statique `truckV1` de la 0.1.0 ; remorque impossible à poser → le camion
    statique à la place ; tracteur impossible à poser → la remorque seule (journal).
- **Le plan** (`KV_SitePlan.lua`) : l'unité « convoy » donne le point du pare-chocs (milieu de la voie réservée) et
  le sens de marche dans le monde ; le convoi tient dans sa voie, hors de la piste, aux 9 endroits, en miroir ou non.
- **Monde commencé en 0.1.0** : il **garde son camion statique**, et rien ne plante. Le mode du convoi est maintenant
  figé au début du site (`d.convoy`) ; un site commencé sans ce champ (0.1.0) reste en « props », pour ne jamais poser
  des véhicules sur un camion déjà là, ni laisser un camion statique à moitié construit. Pour voir le convoi qui
  roule : une nouvelle partie, ou le menu de debug.
- **Multijoueur** : le serveur pose et attelle ; l'attelage part chez tous les joueurs connectés
  (`VehicleManager.attachTowing` → `VehicleTowingAttach`), et **un joueur qui arrive plus tard voit le convoi
  attelé** : à sa connexion, le serveur lui envoie toute sa table des attelages (`ConnectPacket.parse` →
  `GameServer.sendInitialWorldState` → `VehicleTowingState`), et son jeu refait la liaison
  (`BaseVehicle.update` → `tryReconnectToTowedVehicle`). Prouvé dans le jar ; simulé par le banc.
- **Menu de debug** : `[KV debug] > Convoy` pose le convoi attelé, l'avant du tracteur sur la case visée, vers le
  nord, l'est, le sud ou l'ouest ; le serveur vérifie les droits (administrateur sur un serveur, même en `-debug`).
- **Modèles Blender** (`dev/blender/`) : `convoi.py` (la commande), `convoi_tracteur.py`, `convoi_remorque.py`,
  `convoi_commun.py` (géométrie, cuisson, peinture, export), `convoi_mesures.py` (mesures ★, seule source, et contrôle
  de `KV_Convoy.txt`), `calibrage.py`, `rendus.py`, `lecture_modeles.py`, `convoi_tracteur.blend`,
  `convoi_remorque.blend` :
  - un modèle léger (le jeu) et un modèle détaillé (la cuisson) par pièce ; uv dépliés (Smart UV Project) ;
  - cuisson Cycles du détaillé vers le léger : couleur (camouflage trois tons en bruit 3D), occlusion ambiante, usure
    des arêtes (nœud Bevel), hauteur, bruits, masque ; peinture « esprit du jeu » (lumière peinte, rouille, boue,
    poussière, éclats, grain) ;
  - `media/models_X/vehicles/KV_Army*.fbx` (6 modèles, noms de `KV_Convoy.txt`) ; **les 6 anciens `.x` sont supprimés**
    (le jeu cherche un modèle par son nom, sans l'extension) ;
  - `media/textures/Vehicles/KV_Army*.png` : peinture, masque (phares, feux arrière, feux stop, et pour le tracteur
    portes, vitres, pare-brise, capot, couleurs exactes) et feux ;
  - le prototype Python (`dev/convoi/`) reste pour l'histoire et n'écrit plus jamais dans le mod.
- **Calibrage de l'export** : `ModernCarWithDoors_Martin.fbx`, `Vehicles_PickUpVan.fbx`, `vehicle_livestocktrailer.fbx`,
  `vehicle_utilitytrailer.fbx`, `SportsCarWithDoors.fbx` et `ModernCarWithDoors.blend` étudiés dans Blender (rien
  copié) : dans un FBX de véhicule vanilla, après les transformations des objets, la gauche est à −X, l'avant à −Z, le
  haut à +Y, et la taille = sommets × `scale` du script (facteur d'unité du fichier ignoré). Export réglé pareil
  (`axis_forward='-Z'`, `axis_up='Y'`, `bake_space_transform=True`, `FBX_SCALE_UNITS`) : `KV_Convoy.txt` ne change pas.
- **Docs** : [docs/convoi.md](docs/convoi.md) (fonctionnement, preuves, modèles Blender, calibrage, fiche, limites) ;
  README : section « Le convoi de l'armée », rendus Blender, sources (Blender 5.3.0, mods de KI5 lus seulement, rien
  copié), outils.

### Mesures des modèles Blender

- Triangles : tracteur **1 136** avec ses roues (caisse 624, roue 60, essieu 196 ; pick-up militaire vanilla : 1 102) ;
  remorque **1 763** avec la moitié B (1 039, pas simplifiée) et ses roues, 724 sans la moitié B (bétaillère vanilla :
  918).
- Style du jeu : `pz_style.py mesure --type=rendu` sur le rendu Blender à la caméra du jeu : convoi **100 / 100**,
  tracteur **100 / 100** ; textures (`--ref=metal`) 100 et 100.
- Textures : tracteur 512 × 512 (52 px par case) ; remorque 1 024 × 512 (67 px par case, et la texture de la soucoupe
  à droite) ; masque des zones et texture des feux allumés.
- Avant/après : prototype Python (1 170 et 2 168 triangles) et modèles Blender rendus avec la même caméra et la même
  lumière (planche hors du dépôt).

### Bancs d'essai (hors jeu, Lua 5.5)

| Banc | Cas | Mutations |
|---|---|---|
| `lua dev/test_site.lua` (site, poste, **convoi**, soucoupe, K-7, Rayon, infobulles, menu, intégration) | 34 cas | 165 tuées sur 165 |
| `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media` | 2 010 vérifications | 10 tuées sur 10 |
| `lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor` | 9 cas | 9 tuées sur 9 |
| `lua dev/test_blade.lua` | 11 cas | 40 tuées sur 40 |
| `lua dev/test_saucer.lua` | 18 cas | 69 tuées sur 69 |
| `lua dev/test_core.lua` | 16 cas | 68 tuées sur 68 |

Nouveau dans `test_site.lua` : le jeu simulé connaît les véhicules du convoi (boîtes, attaches et roues lues dans
`KV_Convoy.txt`) ; `addVehicleDebug` pose au coin de la case avec un écart de lacet au hasard et refuse une place où
deux boîtes se touchent ; `canAttachTrailer` contrôle attaches, alignement et distance ; l'attelage du serveur part chez
les joueurs, et un joueur qui se connecte plus tard reçoit la table des attelages. Cas nouveaux : convoi posé aux
coins prévus, lacet exact, attelé, dans sa voie, état de départ (sites A en miroir et G) ; attelage refusé ; remorque
impossible à poser ; monde commencé en 0.1.0 ; serveur + 2 joueurs + un joueur en retard ; menu de debug (solo,
administrateur, joueur refusé) ; le convoi dans sa voie et hors de la piste dans les 18 plans L en véhicules (9 endroits,
miroir ou non). 27 mutations nouvelles (setAngles
oublié, pas attelé, attelé à l'envers ou par un joueur, attelé malgré le refus du jeu, 6 cases d'écart, réservoir
plein, batterie, portes, alarme, pièces neuves, rien d'envoyé, camion statique en plus, pas de repli, place non valide
pas vue, monde 0.1.0 passé aux véhicules, mode pas figé, angle faux, avant au-delà du pare-chocs, ModData oublié, voie
décentrée, sens du plan, droits du debug, commande de debug perdue, menu muet…).

Modèles Blender : le banc vérifie que chaque modèle du convoi cité par `KV_Convoy.txt` existe en **un seul** fichier
(`.fbx`, `.x` ou `.glb` : le jeu le cherche par son nom, sans l'extension).

Une mutation de la 0.1.0 (« camion : une case à deux morceaux appelée deux fois ») survivait après le passage du site
L au convoi en véhicules : le contrôle « chaque morceau posé par un seul appel » est revenu dans le cas du camion
statique (scripts du convoi absents).

Autres contrôles : `python3 -I -B dev/blender/convoi_mesures.py` (le script dit la même chose que les mesures ★ des
modèles : roues, essieux, attaches, 5 cases d'écart, `scale = 1.0`, les 6 modèles ; `dev/convoi/faire.py --controle`
lit les mêmes mesures) ; boîtes des modèles Blender = la fiche (tracteur x ±1,08, y jusqu'à 2,55, z −3,19 à +3,33 ;
remorque x ±1,725, y 0,115 à 2,656, z −6,535 à +3,85) ; `calibrage.py -- --nous` : nos FBX dans le même espace que les
FBX vanilla ; `check_readme.py` sans ❌.

### ⏳ À essayer en jeu

Lancer avec `-debug` ; garder `~/Zomboid/console.txt` (lignes `[KnoxVisitor] site: convoy:`).

1. **Le tracteur seul** (*[KV debug] > Convoy*, sur un terrain plat, puis dételer) : roues au sol, dans leurs
   passages, ni flottantes ni enfoncées (rendu de la physique en mode debug) ; texture ; un seul essieu dessiné par
   essieu ; aucune erreur de chargement de modèle FBX ou de texture dans `console.txt`.
   - ⏳ **Le sens gauche/droite du modèle FBX** : l'avant (treuil, calandre) devant ; échappement, gyrophare et
     pochoirs « U.S. ARMY », « M-994 » à **gauche** (côté conducteur), texte lisible à l'endroit ; prise d'air et
     coffre à batteries à droite. Si tout est à l'envers : `MIROIR = True` dans `dev/blender/convoi_commun.py`, puis
     relancer `dev/blender/convoi.py`.
   - ⏳ **L'échelle en jeu** : le tracteur fait 6,5 cases de long et 2,2 de haut (toit de cabine), environ 1,6 fois la
     longueur d'un pick-up et 2 fois sa hauteur ; la remorque, avec la moitié B, environ 10,4 cases ; ni géant ni
     miniature à côté d'un personnage et d'un pick-up.
2. **La conduite** : faire les fils (Électricité 1, Mécanique 2), démarrer, vitesse, freins, virages, marche arrière,
   monter et descendre (place du personnage dans la cabine haute), les deux sièges, les coffres, la fenêtre de
   mécanique (liste des pièces).
3. **L'attelage et le dételage** : convoi du menu de debug attelé dès la pose (pas de saut) ; rouler, tourner serré,
   reculer ; dételer (la remorque se pose sur ses béquilles), puis ré-atteler par le menu du véhicule (sellette sous le
   pivot) ; essayer un pick-up sur la remorque.
4. **Le convoi du site** (nouvelle partie, site L) : posé attelé au bord de la piste, l'avant vers la route, sans
   camion statique ni moitié B en double, essence basse, portes ouvrables ; sauvegarder, quitter, recharger : toujours
   attelé, rien de reposé. Une partie commencée en 0.1.0 garde son camion statique, sans erreur.
5. **Les collisions** : la moitié B contre les arbres, les poteaux, les clôtures ; des zombies heurtés ; bosses,
   rouille et sang sur le tracteur et la remorque (calques du jeu sur nos uv), couleur des bosses (olive).
6. **La nuit et les feux** : phares du tracteur, feux arrière, feux stop du tracteur et de la remorque quand on freine.
7. **Le sens gauche/droite du modèle** (voir 1) et des roues (jantes vers l'extérieur) ; les zones du masque : une
   porte, une vitre ou le capot démontés deviennent gris au bon endroit ; les phares et feux s'allument sur les bonnes
   glaces.
8. **Le multijoueur à 2 joueurs** : le second joueur voit le convoi attelé ; un joueur arrive après la pose et le voit
   attelé ; l'un conduit, l'autre regarde ; reconnexion ; redémarrage du serveur (l'attelage revient-il ?).
9. **La lecture des journaux** : `console.txt` du solo et `DebugLog-server` / `console.txt` du serveur après chaque
   essai : lignes `[KnoxVisitor]`, erreurs de chargement de modèle ou de texture, `not hitched`, `not added to the
   world`.
## 0.1.1 — 01/12/2026

**Correction : le mod ne se chargeait pas en mode debug.** Premier lancement de la 0.1.0 par le joueur, le 01/12/2026
(solo, `-debug`, avec Retro Ray Gun, Ray Saber, Ray Generator, Dragon Bloodline et Knox Parachute) : le jeu signalait
une erreur à chaque chargement des mods.

- ❌ 0.1.0 : `console.txt` : `Error found in LUA file: …/KV_SitePlan.lua`,
  `java.lang.ArrayIndexOutOfBoundsException: Index 200 out of bounds for length 200 at LexState.new_localvar`.
  Le fichier du plan du site n'était pas chargé, donc le site du crash ne pouvait pas se construire.
- **Cause**, lue dans le code du jeu (`projectzomboid.jar`, `org.luaj.kahluafork.compiler`, avec `dev/jdis.py`) : en
  mode debug, Kahlua note la ligne de chaque variable locale dans `FuncState.actvarline`, un tableau de 200 cases
  indexé par le numéro de la locale dans la fonction (`registerlocalvar`). Ce numéro compte **toutes** les locales
  déclarées dans la fonction, boucles comprises (`for i` = 4, `for k, v in` = 3 + 2), et pas seulement celles
  actives en même temps. `P.build` en déclarait 496 d'un seul bloc ; la 201e (`fdx`, ligne 545) faisait planter.
  Le vrai Lua n'a pas ce défaut : les bancs (Lua 5.5) ne pouvaient pas le voir.
- **Correction** : `P.build` est découpée en étapes, une fonction par étape (sols, fondus, soucoupe, convoi,
  véhicules et K-7, objets, bords, zombies, zombies du poste), qui partagent l'état du plan. Le texte de chaque étape
  ne change pas. La plus grosse fonction déclare maintenant 82 locales. Le fichier lit les mêmes variables globales
  qu'avant (contrôlé avec `luac -l`).
- **Nouveau contrôle** `dev/kahlua_limits.py` : il compte les locales de chaque fonction comme Kahlua (avec
  `luac` 5.5) et signale celles qui dépassent 200. Son compte tombe pile sur l'erreur du jeu (la 201e locale est
  bien `fdx`, ligne 545, dans un `if` lui-même dans un `if`, comme la pile d'appels du journal). Tous les mods de la
  série ont été contrôlés : aucun autre fichier ne dépasse (99 au plus, Dragon Bloodline).
- Les autres lignes rouges du même journal viennent du jeu lui-même (polices `mainfont_0.png`, icône
  `Build_AnvilStone`, son `CorpseDrop`, `require` de fichiers vanilla) : elles étaient là avant les mods.

### Bancs d'essai (hors jeu, Lua 5.5)

| Banc | Résultat |
|---|---|
| `test_site` | 30 cas ✅, 138 mutations tuées sur 138 ✅ |
| `test_lore` | 1 998 vérifications ✅ |
| `test_effect` | 9 cas ✅ |
| `test_blade` | 11 cas ✅ |
| `test_saucer` | 18 cas ✅ |
| `test_core` | 16 cas ✅ |
| `kahlua_limits.py mod` | 28 fichiers, 82 locales au plus ✅ |

### En jeu

- ❌ 0.1.0 : chargement en mode debug (erreur ci-dessus).
- ⏳ 0.1.1 : chargement sans erreur en mode debug, puis la liste « À essayer en jeu » de la 0.1.0 ci-dessous.

## 0.1.0 — 30/11/2026 (pas encore essayée en jeu)

Première version de Knox Visitor. Elle réunit le travail de quatre lots, faits en parallèle puis fusionnés dans la
branche `v0.1/integration` : le **port** (site du crash, papiers, Rayon du Visiteur, poste de l'armée), la **lame**
(la Lame du Visiteur), la **soucoupe** (la soucoupe cassée et le camion en 3D) et le **cœur** (le Cœur du Visiteur).

Le mod marche **seul**, en solo comme en multijoueur. Le pistolet rouge reste dans Retro Ray Gun et le sabre copié dans
Ray Saber : ce sont les copies humaines des objets du Visiteur.

### Ce que contient le mod

**L'histoire.** Le 4 juillet 1993 au soir, le jour où l'épidémie commence, une soucoupe tombe sur un poste de l'armée
dans les bois du comté de Knox et se casse en deux. L'armée boucle la « Zone Juliette » et parle d'une pluie de
météores. Elle était en train d'emporter l'épave quand les morts se sont relevés.

**Le site du crash** (un par monde) :
- choisi une fois parmi 9 endroits des bois et des champs du comté de Knox, à partir de la graine du monde : le même
  endroit à chaque chargement de ce monde, même après un arrêt brutal ;
- trois tailles au choix (option de partie) : S « le cordon » (27 × 27 cases), M « le camp de crise » (37 × 37),
  L « le camp de campagne » (51 × 51, par défaut) ;
- un camp de l'armée abandonné : barbelés, tentes, caisses, projecteurs, camions de l'armée **sans clé**, sol brûlé
  (sans damier), une tente médicale avec un peu de matériel de soins, une piste de terre de 3 cases jusqu'à la route
  la plus proche ;
- beaucoup de zombies : S 40, M 80, L 120 par défaut (jusqu'à 300), surtout des soldats en casque et gilet
  pare-balles ;
- construit petit à petit, au fur et à mesure que le jeu charge la carte autour ; **chaque case une seule fois**, même
  après un arrêt brutal.

**La soucoupe cassée en 3D.** Au cratère : la grande moitié au dôme fendu, sous une bâche de l'armée, et les débris.
Chaque morceau est un objet du monde avec son modèle 3D, posé case par case ; on ne passe pas à travers la coque ; la
masse ne la casse pas.

**Tous les visuels dans l'esprit graphique du jeu** (couleurs sourdes, métal usé, rien qui brille sauf une vraie
lumière) : la soucoupe, repeinte en version « Sous la bâche » (choix du joueur parmi plusieurs versions), le camion de
l'armée, le Rayon « la Goutte » et sa charge, la Lame (poignée de métal patiné), le Cœur « l'Orbe » et les six
papiers.

**Le poste d'écoute de l'armée** (site L seulement), à côté du cratère : grillage haut et portail, salle radio en
tôle, paraboles, tentes, dortoir brûlé, parc à véhicules, caisse J-07 avec une note de l'armée, et 60 zombies de plus
(option). Au bord de la piste, devant le poste, **le camion remorque** de l'armée, en 3D, avec **l'autre moitié de la
soucoupe** sanglée sur le plateau. Il est garé sur le bas-côté : la piste reste libre sur 3 cases, une voiture passe.

**La caisse « pièce à conviction K-7 »**, au site. Quand un joueur arrive à 3 cases d'elle, il trouve (en solo, dans la
caisse ; en multijoueur, le Rayon et la Lame vont directement dans son inventaire, avec le message « Vous trouvez … dans
la caisse K-7 », et le Cœur reste dans la caisse) :
- **le Rayon du Visiteur** : un tir qui porte tue le zombie et laisse un squelette (parfois une désintégration) ;
  6 charges qui reviennent seules (une toutes les 20 minutes de jeu, option) ; ni cellule, ni usure ; l'infobulle
  montre les charges et les minutes avant la prochaine ;
- **la Lame du Visiteur** : une poignée de métal patiné qui s'allume en lame, avec lumière et bourdonnement discret ;
  un coup allumé tue un zombie (option) ; la charge baisse quand elle est allumée et revient seule quand elle est
  éteinte, même dans un sac ; ni cellule, ni usure ; l'infobulle montre la charge ; touche réglable dans Options > Mods ;
- **le Cœur du Visiteur** : un orbe d'énergie à poser chez soi et à brancher comme un générateur ; énergie sans fin,
  sans essence, sans fumée, presque silencieux ; il revient après un incendie (après avoir explosé comme un
  générateur plein : voir « Limites connues ») ; la masse ne le casse pas.

Un Rayon et une Lame **par compte** en multijoueur (un de chaque par monde en solo) ; un seul Cœur **par monde** : en
multijoueur, le premier joueur qui le prend dans la caisse le garde (c'est voulu).
Avec Retro Ray Gun, Ray Saber ou Ray Generator actif, la caisse donne aussi quelques cellules pour leur objet.

**Six papiers à lire** racontent l'histoire : un programme télé de 1954, un reçu de prêteur sur gages, une note de
l'armée, le rapport de la Zone Juliette, un carnet minuscule, un badge. Lire le rapport marque le site sur la carte du
monde. Ils se trouvent dans le butin du comté (option) et au site.

**Options de partie** (page « Knox Visitor ») : site oui / non, taille du site, zombies du site, zombies du poste,
recharge du Rayon, chance de désintégration, papiers dans le butin, un coup de Lame tue, durée allumée et recharge de
la Lame, énergie sans fin du Cœur.

**Menu de debug** : un seul menu « [KV debug] » au clic droit sur le sol, en mode `-debug` ou pour un administrateur,
avec les sous-menus « Saucer » (poser la soucoupe, le cratère, une moitié, le camion, tout enlever) et
« Visitor's Core » (un Cœur dans l'inventaire, entretien immédiat). Le serveur vérifie les droits : en multijoueur, il
faut être administrateur, même si le serveur tourne en `-debug` ; en solo, le mode `-debug` suffit.

Textes en français et en anglais.

### Ce qui a été réglé en réunissant les lots

- **Fusion** : les fichiers communs (traductions FR/EN, `sandbox-options.txt`) gardent les blocs de chaque lot, celui
  du port d'abord (il porte le titre de la page d'options), puis la lame, puis le cœur. Mêmes clés en FR et en EN,
  aucune clé ni option en double.
- **Cellules des mods amis** : les vrais noms sont `RetroRayGun.EnergyCell`, `PlasmaSaber.SaberCell` (Ray Saber garde
  son module) et `RayGenerator.RayCell`. Rien n'est donné si l'objet n'existe pas.
- **Le camion du poste** : il est posé par son pare-chocs avant sur la case prévue par le plan du poste, dans le bon
  sens (rotation 0 du camion = avant vers le sud), et **case par case** avec le reste du site.
- **Le cratère** : seulement la moitié A et les débris ; la moitié B est sur le camion.
- **Infobulles** : celle du Rayon et celle de la Lame s'enchaînent ; chaque arme a ses lignes une seule fois, et rien
  n'est enveloppé deux fois quand un fichier est rechargé (debug).
- **Menus de debug** : un seul menu « [KV debug] » au lieu d'un par lot.
- **Ordre de chargement** : aucun fichier n'a besoin d'un autre au chargement (vérifié aussi dans l'ordre inverse).
- La tuile `appliances_misc_01_1` est laissée au générateur de Ray Generator : Knox Visitor ne s'en sert jamais.

### Corrigé après la revue de code (01/12/2026)

Une revue faite avec des yeux neufs a trouvé 3 problèmes importants et 7 mineurs. Les voici, avec ce qui a changé :

- **I-1, un deuxième site après un arrêt brutal.** Le ModData global du jeu n'est enregistré qu'aux sauvegardes
  complètes ; après un plantage, l'endroit pouvait être tiré de nouveau, ailleurs : deux sites et de nouvelles armes.
  Maintenant l'endroit est **calculé** à partir de la graine du monde (`WorldGenParams.INSTANCE:getSeed()`, lue dans la
  sauvegarde avant `OnInitGlobalModData`), ou à défaut du nom de la sauvegarde : toujours le même pour un monde. Les
  marques par case restent.
- **I-2, « un par compte » et « un Cœur par monde » perdus dans un arrêt brutal.** Ces listes sont maintenant écrites
  aussi dans la caisse K-7 elle-même ; la caisse est enregistrée avec son morceau de carte, qui est marqué pour être
  enregistré sans attendre dès que sa liste change. Si l'une des deux listes
  dit « donné », c'est donné, et les deux sont remises d'accord. Les contrôles « il en a déjà un » restent.
- **I-3, multijoueur : un joueur pouvait prendre dans la caisse le Rayon ou la Lame d'un autre.** En multijoueur, le
  Rayon et la Lame vont directement dans l'inventaire de leur propriétaire (envoyés à son jeu), avec un message
  « Vous trouvez … dans la caisse K-7 » (français et anglais). En solo, rien ne change : ils apparaissent dans la caisse.
  Le Cœur reste un seul objet dans la caisse : premier arrivé, premier servi (voulu).
- **M-3, saccades possibles** quand des milliers de cases attendent d'être construites : la file utilise un indice de
  tête au lieu de `table.remove(file, 1)`.
- **M-4, la tente médicale restait vide** : elle contient maintenant 2 bandages, des lingettes alcoolisées, une aiguille
  de suture et des gants chirurgicaux (objets du jeu).
- **M-5, serveur lancé en `-debug`** : n'importe quel joueur pouvait se donner des Cœurs ou poser des soucoupes. Sur un
  serveur, les commandes de debug demandent toujours les droits d'administrateur.
- **M-6, le camion du poste bouchait la piste** (54 cases) : il est garé sur le bas-côté ouest (en miroir à A) ; le
  pick-up camouflé du poste et les deux caisses tombées passent de l'autre côté ; le contrôle de l'entrée (barrières, cône,
  camionnette brûlée) suit le miroir du poste. Une voie de 3 cases reste libre de la route à l'entrée du site, aux
  9 endroits, en miroir ou non (vérifié par le banc, 54 plans L).
- **M-7, la caisse K-7 jamais posée** si toutes ses cases étaient prises par un objet de joueur : nouvel essai toutes
  les 10 minutes de jeu, dès qu'une case est libre.

### Limites connues

- **Le Cœur dans un incendie** (M-1) : le jeu le traite comme un générateur plein. Il **explose** donc comme un
  générateur avec de l'essence (le feu peut s'étendre dans la base), puis il revient tout seul une fois le feu éteint.
  Le mod ne peut pas l'éviter simplement : sans essence, le jeu éteint le générateur.
- **Le retour du Cœur après un incendie** (M-2) : il est noté seulement dans le ModData global. Si le jeu plante entre
  l'incendie et le retour (ou avant la sauvegarde suivante du serveur), le Cœur est perdu, et on n'en reçoit pas
  d'autre (un seul par monde). De plus, si un administrateur supprime le Cœur (outil « Supprimer », debug), il revient
  tout seul comme après un incendie.
- **Plusieurs comptes** : un joueur qui a plusieurs comptes reçoit un Rayon et une Lame par compte.
- ⏳ **Multijoueur : crépitement en double** (trouvé en écrivant le README, à confirmer en jeu). Quand un zombie tué par
  le Rayon devient squelette, chaque joueur proche joue le crépitement avec `getEmitter():playSound`
  (`KV_ClientFX.lua:59`), que le jeu relaie aux autres joueurs proches (`FMODSoundEmitter.playSound` →
  `PlaySoundPacket.processServer`) : on l'entend sans doute une fois par joueur proche. Correction prévue dans une
  prochaine version : jouer le son seulement chez soi (`playSoundImpl`). Code inchangé en 0.1.0.
- ⏳ **Lame sans l'option « un coup tue »** : en multijoueur, juste après l'allumage, la copie de la lame sur le
  serveur peut garder ses dégâts « éteinte » jusqu'à la minute de jeu suivante (quelques secondes réelles), car le
  serveur ne remet l'état de la lame qu'à son passage de chaque minute (`KV_BladeServer.lua:76`). Avec l'option (par
  défaut), le coup tue quand même.

### Textes corrigés en écrivant le README (01/12/2026)

- Infobulle de l'option « Recharge du Rayon du Visiteur (minutes) » (FR et EN) : elle disait qu'une journée de jeu
  dure une heure réelle ; les préréglages du jeu font 1 h 30 (`Sandbox/Apocalypse.lua`, `DayLength = 4`). Elle donne
  maintenant les minutes de jeu et « environ 1 à 2 minutes réelles avec la durée de journée habituelle ». Même
  correction dans le commentaire de `KV_RayTooltip.lua`.
- Commentaire de l'endroit I (`KV_Site.lua`) : « au bout d'un chemin de terre sans nom » au lieu de Pigeon Road,
  comme sa description en jeu.

### Bancs d'essai (hors jeu, Lua 5.5)

Chaque banc remplace le jeu par un jeu simulé strict : un appel que le jeu n'a pas fait échouer le banc. Les
« mutations » sont des versions cassées exprès du mod : chacune doit faire échouer le banc.

| Banc | Cas | Mutations |
|---|---|---|
| `lua dev/test_site.lua` (site, poste, soucoupe, camion, K-7, Rayon, infobulles, menu, intégration) | 30 cas | 138 tuées sur 138 |
| `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media` (papiers, histoire) | 1 998 vérifications | 10 tuées sur 10 |
| `lua dev/test_effect.lua` (effet du rayon) | 9 cas | 9 tuées sur 9 |
| `lua dev/test_blade.lua` (Lame du Visiteur) | 11 cas | 40 tuées sur 40 |
| `lua dev/test_saucer.lua` (soucoupe et camion) | 18 cas | 69 tuées sur 69 |
| `lua dev/test_core.lua` (Cœur du Visiteur) | 16 cas | 68 tuées sur 68 |

Mutations : ajouter `--mutations` à la commande (pour `test_effect.lua`, donner d'abord le dossier :
`lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor --mutations`).

Le banc du site charge maintenant les **vrais fichiers des quatre lots** (plus de faux lots). Il contient deux cas
d'intégration :
- un site L entier en solo, puis sur un serveur avec 2 joueurs : cratère A + D, camion avec la moitié B, poste,
  caisse K-7 avec le Rayon, la Lame et le Cœur ; chaque case construite une fois, chaque morceau posé une fois, les
  joueurs reçoivent les morceaux avec leur modèle 3D ; même résultat avec les fichiers chargés dans l'ordre inverse ;
- les infobulles du Rayon et de la Lame ensemble, le rechargement des fichiers, le menu « [KV debug] ».

Après la revue de code, chaque correction a son cas et ses mutations (24 de plus dans `test_site.lua`, une de plus
dans `test_core.lua` et `test_saucer.lua`) :
- arrêt brutal sans ModData global, 4 fois avec un autre hasard : même endroit, rien de reconstruit, une seule caisse ;
  la graine (puis le nom de la sauvegarde) fait varier l'endroit d'un monde à l'autre (I-1) ;
- « déjà donné » retrouvé dans la caisse, en solo (Cœur posé, armes rangées ailleurs) et sur un serveur qui plante (I-2) ;
- multijoueur : Rayon et Lame dans l'inventaire de leur propriétaire et chez son jeu, message chez lui seul, Cœur
  dans la caisse (I-3) ;
- file des cases vidée sans `table.remove(file, 1)` (M-3) ; matériel de la tente médicale (M-4) ;
- serveur en `-debug` : un joueur sans droit est refusé pour le Cœur et la soucoupe, l'administrateur passe (M-5) ;
- piste libre sur 3 cases, de la route à l'entrée, dans 54 plans L (9 endroits, miroir ou non, camion en accessoire,
  en véhicules ou moitié B au sol), avec grillage, portail et objets au complet (M-6) ;
- caisse K-7 sans case libre : nouvel essai toutes les 10 minutes, posée dès qu'une case se libère (M-7).

Autres contrôles : `luac -p` sur tout le Lua ; JSON valides, sans doublon, mêmes clés en FR et en EN ; aucun caractère
non ASCII dans les chaînes Lua ; chaque objet, modèle, modèle de sprite, son, texture et clé de traduction cité
existe ; `python3 -I -B dev/soucoupe/refaire.py` redonne les mêmes fichiers, 0 pixel de différence.

### ⏳ À essayer en jeu

Rien de cette version n'a encore été essayé en jeu, sauf la première soucoupe, d'avant la bâche (62 morceaux, posée
par le menu de debug le 30/11 : elle s'affichait bien, la coque bloquait, les 4 rotations marchaient). La soucoupe
actuelle « Sous la bâche » (108 morceaux) n'a pas encore été vue en jeu (étape 5). Lancer le jeu avec `-debug` pour
avoir le menu « [KV debug] ». À chaque essai, garder `~/Zomboid/console.txt` (lignes `[KnoxVisitor]`).

**Démarrage**
1. Nouvelle partie solo avec le mod seul : pas d'erreur au chargement ; la page d'options « Knox Visitor » montre ses
   11 options en français et en anglais.
2. Dans `console.txt` : `[KnoxVisitor] core: tile knoxvisitor_core_01_0 id 2076704256` et
   `[KnoxVisitor] site: chosen spot … (from seed)` (l'endroit vient de la graine du monde).

**Menu de debug**
3. Clic droit au sol : un seul menu « [KV debug] », avec « Saucer » et « Visitor's Core ». Sans `-debug` (et pas
   administrateur) : pas de menu.

**Soucoupe et camion (menu de debug, sur un terrain plat et dégagé d'au moins 20 × 8 cases)**
4. *Place army truck with half B here, rotation 0* : le camion vert olive et sa remorque, l'avant vers le bas à
   gauche de l'écran (le sud), la moitié B sanglée sur le plateau ; le personnage dit « … (85 pieces) » ; on ne passe
   pas à travers le camion. Puis les rotations 90, 180 et 270 (le camion tourne dans le sens des aiguilles).
5. *Place saucer here, rotation 0* (puis 90, 180 et 270) : la soucoupe « Sous la bâche » entière ; le personnage dit
   « … (108 pieces) » ; on ne passe pas à travers la coque. *Place crater (half A + debris) here* : la moitié au dôme
   fendu sous la bâche et les débris, sans l'autre moitié.
6. *Remove saucer pieces near here* enlève tout (soucoupe et camion) dans un rayon de 16 cases.
7. À signaler : rochers (`boulders_0`) ou panneaux à la place d'un morceau (modèle non trouvé), raccords visibles,
   sangles jaunes qui clignotent sur la coque, haut du camion coupé, lignes `[KnoxVisitor] saucer:` et `props:`.

**Le site du crash (solo)**
8. Lire le rapport de la Zone Juliette (debug : le faire apparaître) : la marque « Zone Juliette » au centre du site
   sur la carte du monde ; sans carte du monde (option du serveur), le personnage décrit l'endroit.
9. Aller au site : il se construit en arrivant, sans saccade forte ; plus d'arbres dans le cordon ; sol brûlé sans
   damier ; piste de terre de 3 cases jusqu'à la route ; barbelés, tentes, caisses, projecteurs à leur place. La tente
   médicale (près des brancards) contient des bandages, des lingettes, une aiguille de suture et des gants. Arriver
   aussi au site par téléportation (debug) dans une partie déjà commencée : pas de longue saccade.
10. Taille L : le cratère avec la moitié A et les débris ; le poste à côté (grillage, salle radio, paraboles, tentes,
    dortoir brûlé, parc) ; au bord de la piste, sur le bas-côté opposé au poste, le camion avec la moitié B, **l'avant
    tourné vers la route** ; il ne touche ni le grillage ni le portail. **Une voiture passe sur la piste** à côté du
    camion, de la route jusqu'à l'entrée du site, et un camion du site peut ressortir par la piste.
11. Les camions de l'armée du site et du poste n'ont pas de clé : « Faire les fils » est proposé avec Électricité 1 et
    Mécanique 2 (ou le trait Cambrioleur), puis le camion démarre.
12. Les zombies : 120 au site et 60 au poste par défaut, surtout des soldats en casque et gilet ; ils viennent avec
    les cases chargées.
13. Quitter et revenir, puis quitter brutalement et revenir : rien n'est reconstruit ni posé deux fois (ni morceau de
    soucoupe, ni camion, ni caisse). Ajouter le mod à une partie déjà commencée, aller voir le site, s'éloigner, puis
    quitter brutalement (sans dormir ni sauvegarder) : au retour, le site est **au même endroit**, et il n'y a pas de
    second site ailleurs (la marque de la carte mène au même endroit).
14. Essayer les tailles S et M (option, nouvelle partie) : soucoupe entière (A + B + débris) au cratère, pas de poste.

**La caisse K-7**
15. Arriver à 3 cases de la caisse : elle reçoit le Rayon, la Lame et le Cœur, avec les papiers. Revenir plus tard :
    pas de second Rayon, ni de seconde Lame, ni de second Cœur. Puis : ranger le Rayon et la Lame dans un coffre, poser
    le Cœur chez soi, quitter brutalement avant toute sauvegarde, revenir à la caisse : toujours rien de nouveau.
16. Avec Retro Ray Gun, Ray Saber et Ray Generator actifs (nouvelle partie) : leurs cellules sont dans la caisse
    (`RetroRayGun.EnergyCell`, `PlasmaSaber.SaberCell`, `RayGenerator.RayCell`).

**Le Rayon du Visiteur**
17. Un tir qui porte tue (squelette, parfois une désintégration) ; 6 charges ; une charge revient toutes les 20 minutes
    de jeu, même dans un sac ; il ne s'use pas ; pas de cellule à mettre.
18. Infobulle : « Charges : 4 / 6 » et « Prochaine charge dans … min de jeu », ou « Charges au maximum ».

**La Lame du Visiteur**
19. En main : l'allumer par le menu « Allumer » (clic droit) puis par la touche (Options > Mods > Lame du Visiteur) :
    modèle allumé, lumière, bourdonnement très discret (volume réglable) ; un coup allumé tue un zombie ; éteinte, elle
    frappe faiblement.
20. Allumée, la charge baisse (60 minutes de jeu par défaut) ; vide, elle s'éteint avec un message ; éteinte, elle se
    recharge (120 minutes), même dans un sac ; elle ne s'use pas.
21. Infobulle : la charge en % et le temps avant d'être pleine (ou le temps qui reste, allumée).
22. **Les deux infobulles ensemble** : tenir le Rayon et la Lame, survoler l'un puis l'autre : chacun montre ses
    lignes une seule fois ; une autre arme n'a pas de ligne en plus.

**Le Cœur du Visiteur**
23. Le poser dans une maison : on voit l'Orbe en 3D (taille d'un objet de 90 cm) ; une image plate veut dire que le
    modèle n'est pas relié ; rien ou un carré rose veut dire que la tuile n'a pas d'image.
24. Le brancher (Électricité 3 ou revue) et l'allumer : bourdonnement doux entendu de près seulement ; lumière et
    frigo alimentés ; fenêtre d'infos « Énergie : sans fin / Aucune fumée » ; pas d'option « Ajouter du carburant » ;
    pas de fatigue due aux fumées.
25. Attendre quelques heures (ou *Service loaded cores now*) : toujours plein, état 100.
26. Éteindre, débrancher, ramasser : on récupère un **Cœur du Visiteur**, pas un générateur rouge.
27. Feu (debug) sur sa case : le Cœur disparaît, puis revient une fois le feu éteint (dans les 10 minutes de jeu).

**Multijoueur** (serveur avec `-debug`, ou administrateur ; deux joueurs)
28. Le serveur construit le site ; les deux joueurs voient la même chose : soucoupe, camion avec la moitié B, poste,
    camions, zombies (pas de zombie fantôme), sol brûlé.
29. Chaque joueur qui arrive près de la caisse reçoit son Rayon et sa Lame **directement dans son inventaire**, avec le
    message « Vous trouvez le Rayon du Visiteur dans la caisse K-7 » (puis la Lame) au-dessus de lui ; l'autre joueur ne
    voit rien de nouveau dans la caisse. Un seul Cœur pour tout le serveur, dans la caisse : le premier qui le prend.
30. Les charges du Rayon et de la Lame sont tenues par le serveur : l'infobulle de chaque joueur est juste ; un joueur
    voit la lame allumée ou éteinte d'un autre.
31. Le Cœur : un second joueur voit l'Orbe et entend son bourdonnement.
32. Menu « [KV debug] » d'un administrateur : poser le cratère et le camion, faire apparaître un Cœur ; un joueur
    ordinaire n'a pas le menu, et le serveur refuse sa demande, **même si le serveur tourne en `-debug`** (ligne
    `debug command refused for …` dans le journal du serveur).
33. Les deux joueurs côte à côte, l'un tue un zombie avec le Rayon : compter les crépitements entendus par chacun
    (un seul attendu ; deux = la limite connue « crépitement en double »).

**À signaler** : texte des fenêtres et des infobulles, volumes des sons, un Orbe ou un morceau tourné ou en miroir,
toute ligne d'erreur `[KnoxVisitor]` dans `console.txt`.
