# Le convoi de l'armée qui roule (Knox Visitor 0.2.0)

Au poste d'écoute du site L, le camion de l'armée qui emportait la moitié B de la soucoupe est maintenant **un vrai
convoi** : un tracteur et une remorque que l'on peut conduire. Design choisi par le joueur : **B « Le lourd »**.

- **Tracteur M-994** (`Base.KV_ArmyTractor`, « Tracteur de l'armée M-994 ») : 6x6 à nez plat, treuil, pare-buffle,
  roue de secours, coffres, gyrophare éteint, camouflage trois tons terni.
- **Remorque surbaissée M-377** (`Base.KV_ArmyLowboyTrailer`, « Remorque surbaissée M-377 ») : 3 essieux jumelés,
  rampes relevées, chaînes, fanions, plaque « OVERSIZE LOAD » jaune passé, et **la moitié B de la soucoupe** dans son
  maillage.

Les noms M-994 et M-377 sont inventés (recherche du 2026-12-01 : aucun véhicule militaire connu sous ces numéros ;
le plus proche est la famille M996-M998, des Humvee). Rien n'est repris d'un véhicule réel, d'un jeu ou d'un mod.

**Modèles provisoires.** Les modèles 3D de la 0.2.0 sont le prototype B, fait en Python
(`python3 -I -B dev/convoi/faire.py`), avec seulement les corrections nécessaires au premier essai en jeu. Règle du
joueur du 2026-12-01 : les modèles 3D se font dans Blender ; les modèles finaux seront refaits dans Blender, d'après
la [fiche plus bas](#fiche-pour-le-modèle-blender), avant la publication de la 0.2.0.

Fichiers :

| Fichier | Rôle |
|---|---|
| `media/scripts/KnoxVisitor/KV_Convoy.txt` | les deux véhicules et leurs 6 modèles (module `Base`) |
| `media/models_X/vehicles/KV_ArmyTractor*.x`, `KV_ArmyLowboyTrailer*.x` | caisses, roues, essieux (provisoires) |
| `media/textures/Vehicles/KV_ArmyTractor*.png`, `KV_ArmyLowboyTrailer*.png` | peinture, masque des zones, feux |
| `media/lua/server/KnoxVisitor/KV_SiteServer.lua` | `S.CONVOY`, `S.placeConvoy`, attelage, état de départ, menu de debug (serveur) |
| `media/lua/shared/KnoxVisitor/KV_SitePlan.lua` | l'unité « convoy » du plan (point du pare-chocs, sens de marche) |
| `media/lua/client/KnoxVisitor/KV_ConvoyClient.lua` | le sous-menu `[KV debug] > Convoy` |
| `dev/convoi/` | le constructeur des modèles provisoires (`faire.py`, `convoi_b.py`, `vkit.py`…) |
| `dev/test_site.lua` | le banc : convoi posé, tourné, attelé, état de départ, replis, multijoueur, debug, mutations |

## Comment le convoi arrive dans le monde

1. **Le plan** (`KV_SitePlan.lua`) réserve la voie du camion au poste (4 × 18 cases, sur le bas-côté, jamais sur la
   piste). En mode « vehicles », il ajoute une unité `convoy` : `fx, fy` = le point du pare-chocs avant (un coin de
   case, au milieu de la voie, sur le bord avant de la case du pare-chocs), `heading` = le sens de marche dans le
   monde (vers la route).
2. **Quand toutes les cases de la voie sont chargées et construites**, le serveur appelle
   `S.placeConvoy(fx, fy, z, heading)` (`KV_SiteServer.lua`).
3. **Les places** (`S.convoyLayout`) : l'origine du tracteur à `ceil(3,34) = 4` cases derrière le point du
   pare-chocs, celle de la remorque **5 cases** plus loin. `addVehicleDebug` pose un véhicule **au coin nord-ouest**
   de la case (`setX(case.x)`, `setY(case.y)`, `LuaManager$GlobalObject.addVehicleDebug @130-159`) : les deux
   origines doivent être des coins de case. Avec la sellette à z −1,70 du tracteur et le pivot à z +3,30 de la
   remorque, l'écart est de 5 cases tout rond, et les deux attaches tombent au même point.
4. **La remorque d'abord**, puis le tracteur : `addVehicleDebug(script, IsoDirections.X, nil, case)`.
   - Le script est vérifié avant (`getScriptManager():getVehicle`) : un nom inconnu donnerait un véhicule au hasard
     (`BaseVehicle.setScript` → `chooseRandomScript`).
   - Un véhicule que le jeu n'a pas mis dans le monde (place non valide, `IsoChunk.doSpawnedVehiclesInInvalidPosition`)
     n'a pas de numéro : `v:getId() == -1` (le numéro est donné par `addToWorld` → `createPhysics`, @0-51 ;
     `BaseVehicle.<init>` le met à -1). `v:getSquare()` ne suffit pas : il rend la case sous le véhicule, même hors du
     monde (`BaseVehicle.getSquare` = `getCell():getGridSquare(x, y, z)`).
   - **`v:setAngles(0, angle, 0)`** efface l'écart au hasard : `addVehicleDebug` tourne le véhicule de
     `IsoDirections.toAngle() + π`, plus `Rand.Next(-0.2, 0.2)` radian (±11,5°, @60-127). `toAngle` = rang × 2π / 8
     (`IsoDirections.<init>`), donc l'angle de lacet exact vaut S 0°, E 90°, N 180°, W 270°. `setAngles` passe par
     `setWorldTransform` (`jniTransform`) ; c'est ce transform que `BaseVehicle.save` écrit, donc l'angle exact part
     dans la sauvegarde et dans le paquet complet envoyé aux joueurs.
   - `v:getModData().KV_site = true`, dans le même tick.
5. **L'état de départ** (`S.prepareConvoyVehicle`), comme un véhicule abandonné par l'armée :

   | | Tracteur | Remorque |
   |---|---|---|
   | État des pièces | 55 à 80 % (chaque pièce qui a un objet) | 55 à 80 % |
   | Essence | **10 à 25 %** du réservoir | — |
   | Batterie | 55 à 80 % : elle marche | — |
   | Portes | fermées, **pas verrouillées**, serrure intacte | — |
   | Alarme | coupée | — |
   | Rouille | 20 à 40 % | 20 à 40 % |
   | Clé | **aucune** (`neverSpawnKey = true` dans le script) : on démarre **aux fils** | — |

   Choix des portes : l'équipage a fui en hâte quand les morts se sont relevés ; il n'y a de clé nulle part, et le
   convoi est la récompense du site. Il reste à faire les fils (Électricité 1 et Mécanique 2, ou le trait
   Cambrioleur) et à trouver de l'essence.
   Appels (vanilla, `server/Vehicles/VehicleCommands.lua`) : `part:setCondition` + `vehicle:transmitPartCondition`,
   `part:setContainerContentAmount` + `transmitPartModData`, `battery:getInventoryItem():setUsedDelta` +
   `transmitPartUsedDelta` (`Vehicles.Create.Battery`), `door:setLocked/setOpen/setLockBroken` +
   `transmitPartDoor` (`Vehicles.Create.Door`), `setAlarmed(false)`, `setRust` + `transmitRust`.
6. **L'attelage par le serveur** (`S.hitchConvoy`) :
   - d'abord `tractor:canAttachTrailer(trailer, "trailer", "trailer")` : le jeu lui-même dit si c'est possible
     (`BaseVehicle.canAttachTrailer @0-446` : aucun des deux déjà attelé, attaches présentes, `canAttach` des deux
     côtés, alignés à 53° près, à plat, **attaches à moins d'1 case** quand un des noms contient « Trailer ») ;
   - puis `tractor:addPointConstraint(nil, trailer, "trailer", "trailer")` : sans joueur, le contrôle de distance au
     joueur est sauté (`BaseVehicle.addPointConstraint @9-77`) ; le jeu ne revérifie pas `canAttachTrailer`, d'où le
     contrôle d'avant ;
   - enfin `tractor:getVehicleTowing() == trailer`.
   - **Si l'attelage échoue**, les deux véhicules restent **dételés, alignés, attaches l'une sur l'autre** : le menu
     du véhicule du jeu les attelle en un clic. Le journal le dit (`[KnoxVisitor] site: convoy: not hitched …`).
7. **Replis** :
   - scripts du convoi absents → le mode « props » : l'accessoire statique `truckV1` de la 0.1.0, case par case ;
   - la remorque ne peut pas être posée → l'accessoire statique à la place (`Props.placeFront`, la moitié B comprise) ;
   - le tracteur ne peut pas être posé → la remorque reste seule, avec la moitié B (journal).
   La moitié B n'apparaît jamais deux fois : en mode « vehicles », le plan ne met ni `truckV1` ni moitié B au sol, et
   le cratère n'a que A et D.
8. **Un monde commencé en 0.1.0** garde son camion statique. Le mode du convoi est figé au début du site
   (`d.convoy`, `S.markStarted`) ; un site commencé sans `d.convoy` (0.1.0) reste en « props »
   (`S.siteConvoyMode`). Sinon, des véhicules pourraient arriver sur un camion statique déjà posé, ou un camion
   statique à moitié construit resterait coupé. Rien ne plante : le plan, la voie et les marques des cases sont les
   mêmes. Pour voir le convoi qui roule : une nouvelle partie, ou le menu de debug.
9. **Après un arrêt brutal**, l'unité n'est pas reposée : des véhicules sur la voie (`IsoGridSquare.getVehicleContainer`)
   ou des morceaux marqués `KV_site` suffisent à dire « déjà là ».

## Multijoueur

- **Le serveur pose et attelle** ; les joueurs n'envoient que la commande de debug, vérifiée par le serveur.
- **Les véhicules** partent chez les joueurs proches dans un paquet complet (`VehicleManager.sendVehicles` →
  `VehicleFullUpdate`, qui contient `BaseVehicle.save` : position, angle, pièces, ModData, attelage).
- **L'attelage** : sur le serveur, `addPointConstraint` appelle `VehicleManager.attachTowing`, qui note la paire dans
  sa table `towedVehicleMap` et envoie `VehicleTowingAttach` à **tous** les joueurs connectés
  (`INetworkPacket.sendToAll`) ; chacun refait la liaison chez lui (`VehicleTowingAttachPacket.processClient @0-67`).
  Sur un serveur, la liaison physique n'est créée que chez les joueurs : c'est le jeu de celui qui conduit qui simule.
- **Un joueur qui arrive plus tard voit le convoi attelé** (prouvé dans le jar 42.22.2) :
  1. à sa connexion, `ConnectPacket.parse` appelle `GameServer.sendInitialWorldState`, qui lui envoie
     `VehicleTowingState` avec **toute** la table `towedVehicleMap` du serveur ;
  2. `VehicleTowingStatePacket.processClient` la copie dans la table de son jeu ;
  3. le paquet complet du tracteur porte `vehicleTowingId` (`BaseVehicle.save @756-814`, relu par `load`) ;
  4. `BaseVehicle.update` appelle `tryReconnectToTowedVehicle` tant que l'attelage n'est pas refait
     (`physics != null`, `vehicleTowingId != -1`, `vehicleTowing == null`) ; chez un joueur, cette fonction prend la
     remorque dans `VehicleManager.getTowedVehicleID`, vérifie `canAttachTrailer(…, true)` et refait
     `addPointConstraint`.
- ⏳ **Après un redémarrage du serveur** : le serveur crée aussi le contrôleur physique des véhicules
  (`BaseVehicle.createPhysics @232-241`, sans condition), donc sa propre branche de `tryReconnectToTowedVehicle`
  (recherche par `getSqlId`) devrait refaire l'attelage et remplir sa table ; à confirmer en jeu.
- Le banc (`dev/test_site.lua`) simule ces paquets : serveur + 2 joueurs, puis un 3e joueur qui se connecte après
  l'attelage.

## Preuves : le véhicule dans le jeu (42.22.2)

| Fait | Preuve |
|---|---|
| Une remorque doit avoir « Trailer » dans son nom de script, sinon elle est tirée à la corde et freinée | `BaseVehicle.addPointConstraint @180-337`, `CarController.updateTrailer @155-287` (étude `R_vehicule.md`) |
| Module `Base` : les noms sans point des `template` et des modèles s'y cherchent | `ScriptBucketCollection.getScript @45-63` |
| 4 roues physiques au plus | `BaseVehicle.<init>` : tableau de 4 `WheelInfo` |
| La roue dessinée est à `offset.y + (repos − longueur de suspension)` (+ le décalage du modèle du véhicule) ; le modèle de la pièce est ensuite décalé de son propre `offset` (x retourné) | `BaseVehicle.updateTransform @926-1037` et `@1083-1171` |
| Le décalage du `model` du véhicule s'ajoute aussi aux attaches et aux passagers | `BaseVehicle.getAttachmentLocalPos @25-55`, `getPassengerLocalPos @12-33` |
| `scale` du `model` du véhicule multiplie toutes les valeurs du script (dont `suspensionRestLength`, `maxSuspensionTravelCm`) | `VehicleScript.Loaded @1-430` |
| La boîte `extents` est centrée sur `centerOfMassOffset` ; deux véhicules dont les boîtes se touchent ne sont pas posés tous les deux | `BaseVehicle.testCollisionWithVehicle @108-600`, `IsoChunk.doSpawnedVehiclesInInvalidPosition @103-148` |
| Un modèle = un seul maillage : le premier de la scène, ou celui nommé (`fichier\|nom`) ; un second matériau serait perdu | `ProcessedAiScene.processAiScene @16-48`, `findMesh @0-73` |
| Le jeu dessine un véhicule dans un repère où x est retourné (`-offset.x` partout) : le côté gauche du véhicule devrait être du côté −X du fichier (déduit du code ; ⏳ à confirmer en jeu) | `BaseVehicle.updateTransform @137-386` ; portes gauches des FBX vanilla (`ModernCarWithDoors_ez.fbx`) |
| Couleurs du masque et pièces qui les allument | `media/shaders/vehicle.frag` (colZone1 à 27) ; `BaseVehicle.updateLights @447-733` (`textureLightsEnables2`) |
| Les feux stop d'une remorque s'allument quand son tracteur freine | `BaseVehicle.updateLights @651-694` |
| `forcedColor = H S V` (la couleur des bosses `Veh_Damage1/2`) | `VehicleScript.Load @1333-1384` ; `vehicle.frag` |
| Le nom affiché vient de `IGUI_VehicleName` + nom du script | `client/Vehicles/ISUI/ISVehicleMenu.lua:866-868`, `ISVehicleMechanics.lua:1155` |

**Repère et hauteur** (`KV_Convoy.txt`, `scale = 1.0` partout, `model offset = 0`) : 1 unité = 1 case ; +Z avant,
+Y haut, +X gauche ; le sol est à y = 0 quand le véhicule est au repos. La roue est dessinée à `offset.y` plus le
tassement de la suspension ; on a pris `offset.y = rayon − 0,10` (tassement attendu ≈ 0,10 case avec la raideur
choisie, ordre de grandeur relevé sur le pick-up vanilla : roue du maillage dans son passage de roue). Au repos, la
roue touche le sol du modèle. ⏳ Si la caisse flotte ou s'enfonce, régler `offset.y` des roues (ou
`suspensionRestLength`) au premier essai.

**Le menu d'attelage** du jeu cherche les véhicules dont la case est à ±6 cases de celle du véhicule
(`ISVehicleTrailerUtils.getTowableVehicleNear`) : les deux origines sont à 5 cases quand le convoi est attelé.

## Le menu de debug « Convoy »

Clic droit au sol > `[KV debug]` > **Convoy** > *Place army convoy (hitched) here, heading north / east / south /
west* : le serveur pose le convoi attelé, l'avant du tracteur au coin nord-ouest de la case visée ; le convoi
s'étend sur environ 15 cases derrière (viser un terrain plat et dégagé). Mêmes droits que les autres menus de debug :
`-debug` en solo ; sur un serveur, administrateur (droit de poser des tuiles), même si le serveur tourne en `-debug`.

## Les modèles provisoires (prototype Python)

`python3 -I -B dev/convoi/faire.py` refait tout (environ 40 s) ; `--vite` sans les rendus ; `--controle` vérifie
seulement que `KV_Convoy.txt` dit la même chose que le modèle (roues, essieux, attaches).

| Modèle | Triangles |
|---|---|
| Tracteur : caisse 722 + 2 roues avant (44) + 2 essieux arrière (180) | **1 170** |
| Remorque : caisse 618 + moitié B 1 126 + 2 paires jumelées (56) + 2 essieux (156) | **2 168** (1 042 sans la moitié B) |
| Pour comparer : pick-up militaire vanilla avec ses roues | 1 102 |
| Bétaillère vanilla avec ses roues | 918 |

- Textures : tracteur 512 × 512 (52 px par case, 39 px/m) ; remorque 1 024 × 512 (à gauche la remorque, 57 px par
  case ; à droite la texture de la soucoupe, celle du cratère).
- Style du jeu : `pz_style.py mesure dev/convoi/rendus/rendu_rgba.png --type=rendu` → **100 / 100**.
- Corrections faites sur le prototype B : essieux entiers (les deux côtés), roue de secours dans la caisse,
  remorque recalée (pivot à z +3,30), béquilles relevées sous le col (elles traversaient la sellette), moitié B dans
  le maillage de la remorque, masque des feux, fichier retourné en x.

## Fiche pour le modèle Blender

À respecter par les modèles finaux, pour que les scripts (`KV_Convoy.txt`), le placement (`S.CONVOY`) et le banc
restent justes. Unités : **cases** (1 unité Blender = 1 case ; le pick-up vanilla fait 1,58 × 1,20 × 3,98 cases).
Repère du jeu : **+Z avant, +Y haut, +X gauche** (côté conducteur) ; sol à y = 0. Si on change une mesure marquée ★,
changer aussi `KV_Convoy.txt` et `dev/convoi/convoi_b.py` (la commande `--controle` les compare).

### Tracteur M-994

| Mesure | Valeur |
|---|---|
| Origine | au sol (y = 0), au milieu de la largeur ; z = 0 au milieu de la longueur |
| Boîte | x −1,08 à +1,08 (rétroviseurs) ; y 0 à 2,55 (haut de l'échappement ; toit de cabine 2,24) ; z −3,19 (feux arrière) à +3,34 (treuil) ★ |
| Roues avant (directrices) | ★ centre x ±0,80, z +2,15, rayon 0,46, largeur 0,36 ; roue simple, même modèle à gauche et à droite (jante des deux côtés) |
| Essieux arrière | ★ z −1,35 et −2,42 ; roues jumelées à x ±0,80 (2 pneus de 0,26 de large, 0,025 d'écart), rayon 0,46 ; **un modèle d'essieu entier** (les deux côtés, tube d'essieu, nez de pont en cylindres d'axe X), centré en x = 0 |
| Roues physiques | ★ FrontLeft (+0,80 ; +2,15), FrontRight (−0,80 ; +2,15), RearLeft (+0,70 ; −1,35), RearRight (−0,70 ; −2,42) ; les essieux sont recentrés par le décalage du modèle de la pièce (−0,70 et +0,70) |
| Attache `trailer` (sellette) | ★ (0 ; 1,02 ; −1,70) : le dessus de la sellette est à y 1,02 |
| Attache `trailerfront` (crochets avant) | (0 ; 0,62 ; +3,30) |
| Hauteur de caisse | longerons y 0,56 à 0,76 ; pare-chocs 0,52 à 0,84 ; plancher de cabine 1,00 ; derrière la cabine, rien au-dessus de y 0,98 sauf la sellette (le col de cygne de la remorque passe au-dessus) |
| Côté gauche (+X) | échappement, pochoirs « U.S. ARMY » et « M-994 », gyrophare ; à droite : prise d'air (pour reconnaître le sens en jeu) |
| Triangles | caisse ≤ 800 ; avec ses 4 modèles de roues ≈ 1 100 à 1 200 (comme le pick-up vanilla) |

### Remorque surbaissée M-377

| Mesure | Valeur |
|---|---|
| Origine | au sol, au milieu de la largeur, **3,30 cases derrière le pivot** ★ |
| Boîte | plateau x ±1,00 ; moitié B x ±1,725 ; y 0,115 (béquilles) à 2,66 (haut de la moitié B) ; z −6,535 (rampes) à +3,85 (avant du col) |
| Pivot (attache `trailer`) | ★ (0 ; 1,02 ; +3,30), sous le col de cygne, à la hauteur de la sellette |
| Col de cygne | dessus y 1,26, dessous 1,02, z +1,75 à +3,85 ; col incliné de z +1,05 à +1,80 ; **la remorque, sa boîte `extents` et ses boîtes physiques commencent derrière z +1,40**, sauf le col de cygne (au-dessus de y 1,04) |
| Plateau | puits y 0,36 à 0,64 (z −4,50 à +1,05) ; plateau arrière y 0,71 à 0,97 au-dessus des essieux |
| Essieux | ★ z −5,10, −5,68, −6,26 ; roues jumelées à x ±0,72 (2 pneus de 0,22, 0,025 d'écart), rayon 0,27 |
| Roues physiques | ★ FrontLeft (+0,72 ; −5,10) et FrontRight (−0,72 ; −5,10) : **une paire jumelée** chacune ; RearLeft (+0,72 ; −5,68) et RearRight (−0,72 ; −6,26) : **un essieu entier** chacune, recentré (−0,72 et +0,72) |
| Béquilles | relevées sous le col, z +1,20, bas à y 0,12 : dételée, la remorque s'y pose |
| Moitié B | la moitié B du cratère, **même échelle** (`dev/soucoupe/sources/demi_b_v1.x`), centrée en x = 0 et z −1,725, sur 3 cales (dessus y 0,76) ; boîte x ±1,725, y 0,76 à 2,656, z −4,777 à +1,327 ; la coupe (les bobines) regarde la gauche (+X) ; 4 chaînes de travers |
| Arrière | rampes relevées, 2 fanions rouges ternis, plaque « OVERSIZE LOAD » jaune passé, 2 feux stop |
| Triangles | caisse ≤ 700 ; moitié B ≈ 1 100 (peut être simplifiée) ; avec les roues ≤ 2 300 (le style du jeu : décor ≤ 3 000) |

### Textures attendues par le shader `vehicle` (une seule couche d'uv)

| Texture | Contenu |
|---|---|
| Peinture (`skin`) | RVB opaque (alpha 255 : pas de couleur au hasard ; alpha < 255 = zone repeinte de la couleur du véhicule). Tracteur 512 × 512 ; remorque 1 024 × 512 avec la moitié B (ou une seule texture si Blender cuit la moitié B dans l'atlas). Style du jeu : `references/style-pz.md` du skill. |
| `textureMask` | mêmes uv ; noir partout, sauf les zones : phare gauche (192, 0, 0), phare droit (64, 0, 0), feu arrière gauche (0, 64, 0), feu arrière droit (0, 192, 0), feu stop gauche (127, 192, 0), feu stop droit (127, 64, 0). À ajouter dans Blender : porte avant gauche (255, 0, 255), porte avant droite (0, 255, 255), vitre gauche (127, 0, 127), vitre droite (0, 127, 127), pare-brise (0, 127, 0), capot (255, 0, 127) : la pièce démontée devient grise, les vitres ont un reflet. Couleurs exactes à 0,01 près (`vehicle.frag`). |
| `textureLights` | RVBA, transparent sauf les feux, avec leur couleur allumée (phares blanc chaud, feux rouges) |
| Rouille, dégâts, sang | aujourd'hui ceux du jeu (`Veh_Rust`, `Veh_Damage1/2`, `Veh_Blood_Mask/Hvy`), posés au hasard sur nos uv ⏳ ; mieux : une rouille à nous (RVBA, alpha = où la rouille va : bas de caisse, arêtes, boulons) |
| Ombre | celle du jeu (`vehicleShadow.png`, étirée par `shadowExtents`) ; une `textureShadow` à nous est possible |

### Export

- Le jeu lit `.fbx` et `.glb` par le même chargeur que `.x` (un seul maillage par modèle). Un fichier par modèle :
  `KV_ArmyTractor`, `KV_ArmyTractorWheel`, `KV_ArmyTractorAxle`, `KV_ArmyLowboyTrailer`, `KV_ArmyLowboyTrailerWheel`,
  `KV_ArmyLowboyTrailerAxle` (noms de `KV_Convoy.txt`).
- ⏳ Sens gauche/droite : nos `.x` sont écrits avec le côté gauche du véhicule à −X dans le fichier (le jeu retourne x
  au dessin). Pour un FBX, régler l'export sur un véhicule vanilla étudié dans Blender (`references/blender.md`) et
  vérifier en jeu avec les détails d'un seul côté (échappement, pochoirs).

## Limites et essais en jeu (⏳)

- ⏳ **Rien n'a encore été essayé en jeu.** Les valeurs de conduite (masse 1 800 + 1 400, force du moteur 9 000,
  freins 160, suspensions) sont des premières valeurs.
- ⏳ Sens gauche/droite du modèle ; hauteur des roues ; collisions entre le col de cygne et le tracteur dans les
  virages serrés (le lacet de l'attelage est limité à ±90°) ; la moitié B, large de 3,45 cases, contre les arbres et
  les poteaux.
- ⏳ L'attelage automatique juste après la pose (saut si les deux points ne sont pas exactement l'un sur l'autre) ;
  repli prévu : dételés, alignés.
- ⏳ Les calques de rouille et de dégâts du jeu sur nos uv ; la couleur des bosses (`forcedColor`).
- Un pick-up pourrait atteler la remorque par son attache arrière (les deux s'appellent `trailer`) si on aligne les
  deux attaches à moins d'1 case (le pivot est à 1,02 case de haut) : sans gravité.
- Un monde commencé en 0.1.0 garde le camion statique (voulu).
