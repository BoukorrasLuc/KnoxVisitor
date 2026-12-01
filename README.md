# Knox Visitor — mod Project Zomboid (Build 42)

<img src="docs/images/affiche.png" width="320" alt="Knox Visitor : la soucoupe cassée sous une bâche, dans un cratère">

Le 4 juillet 1993 au soir, le jour où l'épidémie commence, une soucoupe tombe sur un poste de l'armée dans les bois
du comté de Knox et se casse en deux. L'armée boucle la « Zone Juliette », parle d'une pluie de météores et commence
à emporter l'épave. Puis les morts se relèvent.

Ce mod ajoute **le site du crash** (un seul par monde, gardé par beaucoup de zombies en tenue), **la soucoupe cassée
en 3D**, **le convoi de l'armée** qui emportait l'autre moitié (un tracteur et une remorque qui se conduisent),
**six papiers à lire** qui racontent l'histoire, et les trois objets des visiteurs : **le Rayon, la Lame et le Cœur
du Visiteur**.

Version **0.2.0** · jeu 42.22 et plus (écrit pour 42.22.2) · solo et multijoueur (écrit pour les deux ; en jeu, seule
la première soucoupe, d'avant la bâche, a été essayée, en solo : voir [Essais en jeu](#essais-en-jeu)). Les modèles 3D
du convoi sont faits dans **Blender** (FBX réglés sur les véhicules du jeu) ; leur sens et leur échelle sont encore à
voir en jeu ⏳.
Identifiants : Mod ID `KnoxVisitor` · Workshop ID : pas encore publié.
L'état des tests en jeu de chaque version est dans [CHANGELOG.md](CHANGELOG.md).

## Aperçu

| | Objet | Ce que c'est |
|---|---|---|
| <img src="docs/images/icone_rayon.png" width="64" alt="Rayon du Visiteur"> | **Rayon du Visiteur** (`KnoxVisitor.VisitorRay`) | Le pistolet des visiteurs. Un tir qui porte tue un zombie et laisse un squelette. 6 charges qui reviennent seules. |
| <img src="docs/images/icone_lame.png" width="64" alt="Lame du Visiteur"> | **Lame du Visiteur** (`KnoxVisitor.VisitorBlade`) | Une poignée qui s'allume en lame. Allumée, un coup tue un zombie. La charge revient seule. |
| <img src="docs/images/icone_coeur.png" width="64" alt="Cœur du Visiteur"> | **Cœur du Visiteur** (`KnoxVisitor.VisitorCore`) | Une source d'énergie à brancher comme un générateur : sans fin, sans essence, sans fumée. Un seul par monde. |
| <img src="docs/images/icone_rapport_juliette.png" width="64" alt="Rapport de l'armée : Zone Juliette"> | **Six papiers de l'histoire** | À lire. Le rapport de l'armée marque le site du crash sur votre carte. Liste dans [Les papiers](#les-papiers). |

Les trois objets attendent dans la caisse « pièce à conviction K-7 », au site du crash. Rien ne se fabrique.

<img src="docs/images/rendu_convoi.png" width="640" alt="Le convoi de l'armée : tracteur 6x6 et remorque surbaissée avec la moitié B de la soucoupe, à côté du pick-up camouflé du jeu">

*0.2.0 : le convoi du poste d'écoute, le tracteur M-994 et la remorque surbaissée M-377 avec la moitié B, à côté du
pick-up camouflé du jeu pour l'échelle. Rendu Blender des modèles du mod à la caméra du jeu, pas une capture du jeu.
Voir [Le convoi de l'armée](#le-convoi-de-larmée).*

<img src="docs/images/rendu_cratere.png" width="640" alt="La moitié A de la soucoupe sous une bâche, dans un cratère">

*Le cratère du site L : la grande moitié de la soucoupe, au dôme fendu, sous une bâche de l'armée, et les débris dans
la cendre (personnage de 1,80 m pour l'échelle). Rendu des modèles du mod, pas une capture du jeu.*

<details><summary>Plus d'images</summary>

<img src="docs/images/rendu_soucoupe.png" width="480" alt="Les deux moitiés de la soucoupe sous la bâche, dans le cratère">

*Sites S et M : les deux moitiés et les débris restent au cratère.*

<img src="docs/images/rendu_camion.png" width="480" alt="Camion militaire et remorque portant la moitié B de la soucoupe">

*Le camion statique de la 0.1.0, avec l'autre moitié sanglée sur le plateau : il reste dans les mondes commencés en
0.1.0, et il sert de repli si le convoi ne peut pas être posé.*

<img src="docs/images/rendu_rayon.png" width="320" alt="Rayon du Visiteur en 3D"> <img src="docs/images/tourne_rayon.png" width="240" alt="Rayon du Visiteur qui tourne">

*Le Rayon du Visiteur, « la Goutte » : alliage gris terne, fenêtre de verre fumé sur une bobine verte, bagues de
cuivre oxydé.*

<img src="docs/images/rendu_lame.png" width="420" alt="Lame du Visiteur éteinte (poignée)">

<img src="docs/images/rendu_lame_allumee.png" width="420" alt="Lame du Visiteur allumée, lame vert pâle">

*La Lame du Visiteur, éteinte (une poignée de métal terne cerclée de cuivre) puis allumée (lame vert pâle).*

<img src="docs/images/rendu_coeur.png" width="160" alt="Cœur du Visiteur en 3D">

*Le Cœur du Visiteur, « l'Orbe » : un globe de verre fumé vert-gris dans une cage de cuivre, sur un socle de métal
(90 cm de haut). La lueur verte au centre est peinte : il n'éclaire pas.*

<img src="docs/images/icones.png" width="444" alt="Les quatre icônes des objets du Visiteur">

*Icônes d'inventaire : Rayon, charge du Rayon (interne, voir [Comment ça marche](#comment-ça-marche)), Lame, Cœur.*

Tous les visuels suivent l'esprit graphique du jeu : couleurs sourdes, métal usé, rien qui brille sauf une vraie
lumière.
</details>

## La série Knox Visitor

Knox Visitor est le cœur d'une série de **quatre mods liés par la même histoire** : les visiteurs sont arrivés avec
trois objets, et les humains les ont copiés.

| Original du Visiteur (Knox Visitor) | Copie humaine | Mod de la copie (dépôts privés) | Comment on obtient la copie |
|---|---|---|---|
| **Rayon du Visiteur** | un pistolet à rayons rouge et chromé des années 50 | **Knox Retro Ray Gun** ([fb1cc8d3/KnoxVisitor-RayGun](https://github.com/fb1cc8d3/KnoxVisitor-RayGun)) | à trouver ou à fabriquer ; marche avec des cellules d'énergie fabriquées avec une pile ou une batterie de voiture |
| **Lame du Visiteur** | un sabre à lame d'énergie | **Knox Ray Saber**, autrefois Plasma Saber ([fb1cc8d3/KnoxVisitor-RaySaber](https://github.com/fb1cc8d3/KnoxVisitor-RaySaber)) | à trouver ou à fabriquer ; marche avec une cellule rechargée sur le chargeur de batterie du jeu |
| **Cœur du Visiteur** | un générateur fait maison, rouge et chrome | **Knox Ray Generator** ([fb1cc8d3/KnoxVisitor-RayGenerator](https://github.com/fb1cc8d3/KnoxVisitor-RayGenerator)) | à fabriquer (recette apprise dans une revue rare, ou d'office à Électricité 8) ; marche avec des cellules à rayons |

Dans la liste des mods du jeu, les trois copies s'appellent « Knox Retro Ray Gun », « Knox Ray Saber » et « Knox Ray Generator » (depuis le 01/12/2026, pour coller à la série). Leurs Mod ID ne changent pas.

L'original et sa copie : l'original ne s'use pas, se recharge tout seul et ne se trouve qu'au site du crash ; la copie
se trouve ou se fabrique, et demande des cellules.

**Chaque mod marche seul** : aucun n'a besoin d'un autre. En installer plusieurs ajoute des liens :
- **la caisse « pièce à conviction K-7 »** du site du crash donne un Rayon et une Lame du Visiteur **par compte** en
  multijoueur, directement dans l'inventaire (un de chaque par monde en solo), et **un seul Cœur par monde** ; elle
  donne aussi des cellules pour les autres mods de la série installés : 3 à 5 cellules d'énergie de Retro Ray Gun
  (`RetroRayGun.EnergyCell`), 1 à 2 cellules de Ray Saber (`PlasmaSaber.SaberCell` : le mod a changé de nom, pas
  ses objets), 1 à 2 cellules à rayons de Ray Generator (`RayGenerator.RayCell`) ;
- **Ray Generator accepte les cellules d'énergie de Retro Ray Gun**, une cellule chacune (option de Ray Generator
  `RayGunCells`, activée par défaut) ; il **refuse la cellule de Ray Saber**, qui se recharge sur le chargeur de
  batterie du jeu : Ray Generator peut alimenter le chargeur, et l'accepter en ferait un générateur sans fin ;
- **les papiers de l'histoire**, dans Knox Visitor, expliquent d'où viennent les copies : la revue de 1954 qui
  apprend à monter un pistolet à rayons, le jouet rouge « de l'armée » laissé chez un prêteur sur gages, les
  projecteurs XM-58 de l'armée, « copies de l'objet 57-E ».

Retro Ray Gun 0.3.0 contenait lui-même le crash de la soucoupe. À partir de Retro Ray Gun 0.4.0 (prête, pas encore
fusionnée), le crash est dans Knox Visitor et Retro Ray Gun garde seulement le pistolet rouge (voir
[Compatibilité](#compatibilité)).

## Installer

1. Copier le contenu de `mod/` dans `~/Zomboid/Workshop/KnoxVisitor/` (ou faire un lien symbolique vers `mod/`).
   Pas encore sur le Workshop.
2. Menu principal > Mods : cocher **Knox Visitor**. Pour une partie existante : Charger > choisir la partie >
   « Choisir les mods ». Le mod peut s'ajouter à une partie commencée.
3. Dépendances : aucune. Ordre de chargement : aucun. Va bien avec Retro Ray Gun, Ray Saber et Ray Generator, sans
   les demander.

## Comment l'obtenir

Il n'y a **ni recette ni butin au hasard** pour le Rayon, la Lame et le Cœur : ils sont **au site du crash**, dans la
caisse « pièce à conviction K-7 ». Le chemin du joueur :

1. trouver le papier **« Rapport de l'armée : Zone Juliette »** dans le butin de l'armée ou de la police (voir
   [Les papiers dans le butin](#les-papiers-dans-le-butin)) ;
2. clic droit dessus > **Inspecter** : à la fin de la lecture, un « ! » vert et la note « Zone Juliette » se posent
   sur la carte du monde (touche M), avec le message « Zone Juliette marquée sur la carte » ;
3. aller au site (en voiture jusqu'à la route la plus proche, puis par une piste de terre) et passer les zombies ;
4. arriver à 3 cases de la caisse K-7.

Si le serveur interdit la carte du monde, le personnage dit à voix haute où est le site : « Le rapport place la Zone
Juliette … », suivi d'une description (bois ou champ, distance et direction depuis une ville, route proche). Si
l'option « Site du crash » est coupée, il dit « Les coordonnées de ce rapport ne mènent nulle part. »

### Où ça se passe : le site du crash

- **Un seul site par monde**, choisi au début du monde parmi **9 endroits possibles** du comté de Knox, toujours
  dans les bois ou dans les champs, loin des villes, à moins de 110 cases d'une route. Le même monde garde
  toujours le même endroit, même après un arrêt brutal. Les 9 endroits sont dans le [spoiler plus bas](#spoiler--les-9-endroits-possibles-du-site).
- **Il se construit quand on s'en approche**, au fur et à mesure que le jeu charge la carte autour, et chaque case
  une seule fois. Il ne casse jamais une base : une case où un joueur a construit quelque chose reste telle quelle.
- **Une piste de terre de 3 cases** relie la route la plus proche à l'entrée du site : une voiture y passe.
- **Trois tailles** (option de partie, **L par défaut**) :

| Taille | Cases | Zombies (défaut) | Ce qu'on y trouve |
|---|---|---|---|
| **S** « le cordon » | 27 × 27 | 40 | la soucoupe entière (les deux moitiés) et les débris, 3 tentes, barbelés, caisses, projecteurs éteints, 2 véhicules de l'armée |
| **M** « le camp de crise » | 37 × 37 | 80 | en plus : une épave brûlée (à côté des 2 véhicules de l'armée), une tente de décontamination, une aire en gravier |
| **L** « le camp de campagne » | 51 × 51 | 120 + 60 au poste | deux lignes de barbelés, réfectoire, latrines, point de carburant ; au cratère, la grande moitié et les débris ; à côté, **le poste d'écoute de l'armée** |

- **Le poste d'écoute** (taille L seulement) : grillage haut et portail, salle radio en tôle, paraboles, tentes,
  dortoir brûlé, parc à véhicules, et la caisse **J-07** de la salle radio. Au bord de la piste, sur le bas-côté,
  **le convoi de l'armée** emporte **l'autre moitié** de la soucoupe : un tracteur et une remorque surbaissée, attelés,
  que l'on peut conduire (voir [Le convoi de l'armée](#le-convoi-de-larmée)). Dans un monde commencé en 0.1.0, c'est
  le camion statique de la 0.1.0.
- **Les zombies** : 60 % de soldats en tenue de combat (casque et gilet pare-balles : ils encaissent mieux), 25 % en
  combinaison de protection autour de la soucoupe, quelques scientifiques, médecins, infirmières, cuisiniers et
  mécaniciens. Au poste : presque tous des soldats, avec des opérateurs radio et des officiers.
- **Les véhicules de l'armée** du site (pick-up et camionnette camouflés, « Chevalier D6 » et « Dash Bulldriver »)
  n'ont **pas de clé** : il faut **faire les fils** (Électricité 1 et Mécanique 2, ou le trait Cambrioleur) ⏳ ; à
  côté, des épaves brûlées.
- **La soucoupe** (et le camion statique des mondes de la 0.1.0) bloque le passage comme un mur ; la masse ne la casse
  pas. Le convoi, lui, est un vrai véhicule.

<img src="docs/images/plan_site_l.png" width="760" alt="Plan vu de dessus du site L et du poste d'écoute">

*Plan L « le camp de campagne » (51 × 51 cases) et le poste d'écoute avec le camion : 120 + 60 zombies. Vu de dessus,
entrée au sud ; en jeu, le plan tourne avec la piste. Places calculées par le code du mod, zombies compris.*

<details><summary>Plans S et M</summary>

<img src="docs/images/plan_site_s.png" width="640" alt="Plan vu de dessus du site S">

*Plan S « le cordon » (27 × 27 cases), 40 zombies.*

<img src="docs/images/plan_site_m.png" width="700" alt="Plan vu de dessus du site M">

*Plan M « le camp de crise » (37 × 37 cases), 80 zombies.*
</details>

### La caisse « pièce à conviction K-7 »

Quand un joueur arrive **à 3 cases de la caisse** (au même étage), le serveur lui donne les objets du Visiteur :

| Objet | Combien | Où il arrive |
|---|---|---|
| **Rayon du Visiteur** | un **par compte** en multijoueur ; un par monde en solo | multijoueur : **directement dans l'inventaire**, avec le message « Vous trouvez le Rayon du Visiteur dans la caisse K-7 » ; solo : dans la caisse |
| **Lame du Visiteur** | un par compte en multijoueur ; un par monde en solo | pareil (« Vous trouvez la Lame du Visiteur dans la caisse K-7 ») |
| **Cœur du Visiteur** | **un seul par monde**, même sur un serveur | dans la caisse : le premier qui le prend le garde (voulu) |
| **Journal de bord miniature**, **Badge « Bonjour, je m'appelle »** | un de chaque | dans la caisse, dès sa pose |
| Cellules des autres mods de la série | 3 à 5, 1 à 2, 1 à 2 | dans la caisse, seulement si le mod est installé (voir [La série](#la-série-knox-visitor)) |

On ne reçoit pas un deuxième Rayon ou une deuxième Lame, même après un arrêt brutal : ce qui est donné est noté deux
fois, dans les données du site et dans la caisse elle-même.

**Les autres caisses du site** : matériel ordinaire de l'armée (masque à gaz et filtres, pansements, corde,
barbelés, ruban adhésif, piles, eau, conserves, lampe torche) ; **tente médicale** : 2 pansements, des lingettes
alcoolisées, une aiguille de suture, des gants chirurgicaux ; **caisse J-07** du poste (L) : la **Note de l'armée du
6 juillet 1993**, 2 piles et une lampe torche ; **casiers du poste** (L) : 2 pansements et une bouteille d'eau.

### Les papiers dans le butin

<img src="docs/images/ou_trouver.png" width="640" alt="Carte du comté : où trouver les papiers de l'histoire, par type de lieu">

| Papier | Où chercher (meuble) | Villes et lieux | Chance |
|---|---|---|---|
| **Rapport de l'armée : Zone Juliette** (`KnoxVisitor.JulietReport`) : **il mène au site** | comptoirs des réserves de l'armée et des salles de contrôle ; casiers des tentes de l'armée ; bureaux des commissariats | surtout le camp de Knox (Knox Boundary Camp, au nord-est de Valley Station) ; réserves près de Brandenburg et d'Echo Creek ; salles de contrôle sur Station Road, au sud-ouest de Riverside et au sud-ouest de Rosewood ; commissariats de Louisville, Riverside, Rosewood, Brandenburg, Fallas Lake, Irvington, Muldraugh, West Point, et le poste de police de l'aéroport de Louisville | ≈ 3,6 % par comptoir ; ≈ 1,2 % par casier de tente ; ≈ 0,6 % par bureau |
| **Note de l'armée du 6 juillet 1993** (`KnoxVisitor.ArmyMemo`) | comptoirs des réserves de l'armée et des salles de contrôle ; casiers militaires des réserves ; casiers des tentes | mêmes lieux de l'armée ; **toujours une** dans la caisse J-07 du poste d'écoute (site L) | ≈ 2,4 % par comptoir ; ≈ 1,2 % par casier militaire ; ≈ 0,7 % par casier de tente |
| **Programme télé du 14 mars 1954** (`KnoxVisitor.TVListing1954`) | comptoirs des cinémas et de leur snack ; vitrines, présentoirs et réserve des magasins de BD ; 1re vitrine des prêteurs sur gages | cinémas : Louisville, March Ridge, Riverside, Crossroads Mall (sud de Valley Station), snack du ciné-parc de Rosewood ; magasins de BD : Louisville (7e étage), Muldraugh (Perrine St), West Point (6th St), au sud-ouest d'Irvington | ≈ 2,4 % par comptoir de snack et pour le 1er comptoir d'un cinéma (puis ≈ 0,4 %) ; ≈ 1,2 % par vitrine de BD ; ≈ 0,5 à 1 % par présentoir ; ≈ 0,6 % pour la 1re vitrine d'un prêteur |
| **Reçu de prêteur sur gages (1984)** (`KnoxVisitor.PawnTicket`) | casiers à armes du bureau du prêteur de Louisville ; étagères des prêteurs | le bureau : Louisville, Scholars Lane (le seul de la carte) ; prêteurs de Louisville, Rosewood, Brandenburg, Muldraugh | **≈ 4,7 % par casier à armes du bureau** ; ≈ 0,2 % par étagère |
| **Journal de bord miniature** (`KnoxVisitor.VisitorJournal`) | bureaux et meubles des laboratoires ; **toujours un** dans la caisse K-7 | 13 laboratoires : Louisville (5), près de l'aéroport de Louisville, hors de la ville à environ 2,5 km au sud-est d'Echo Creek (2, dont un complexe souterrain), Fallas Lake, Riverside, Rosewood, West Point (sous-sol), à l'est d'Irvington | ≈ 0,08 % par meuble (presque introuvable ainsi) |
| **Badge « Bonjour, je m'appelle »** (`KnoxVisitor.NameBadge`) | seulement dans la caisse K-7 | — | — |

La chance est celle qu'**un** meuble de ce type contienne le papier quand on le fouille, avec le préréglage
*Apocalypse* (rareté « Littérature » 0,6) et l'option du mod à 1 ; chaque meuble fait plusieurs tirages. L'option
« Papiers de l'histoire dans le butin » (0 à 5) multiplie à peu près ces chances ; 0 = jamais. Elle ne change que les
meubles pas encore fouillés, et jamais les caisses du site. Le reste (étagères simples des magasins de BD, greniers,
placards, salons) : ≤ 0,05 % par meuble, ou jamais.

<details><summary>Adresses (plans, rues, coordonnées)</summary>

<img src="docs/images/ou_trouver_camp_knox.png" width="480" alt="Plan : camp de Knox et salle de contrôle de Station Road">

<img src="docs/images/ou_trouver_louisville.png" width="720" alt="Plan : centre de Louisville, prêteurs, magasin de BD, cinéma, commissariat">

<img src="docs/images/ou_trouver_muldraugh.png" width="480" alt="Plan : Muldraugh, commissariat, prêteur et magasin de BD">

<img src="docs/images/ou_trouver_west_point.png" width="480" alt="Plan : West Point, laboratoire, commissariat et magasin de BD">

<img src="docs/images/ou_trouver_rosewood.png" width="720" alt="Plan : Rosewood, commissariats, prêteurs, laboratoire et snack du ciné-parc">

| Lieu | Ville, rue | x, y, étage | Carte en ligne |
|---|---|---|---|
| Réserve de l'armée (camp de Knox) | Dixie Highway, côté Valley Station | 12536, 4240, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=12536:4240:Armee&v=12536,4240,1000) |
| Salle de contrôle | Station Road, côté Valley Station | 12705, 4392, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=12705:4392:Armee&v=12705,4392,1000) |
| Salle de contrôle | sud-ouest de Riverside | 4835, 6279, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=4835:6279:Armee&v=4835,6279,1000) |
| Commissariat | Muldraugh, Wilson St | 10639, 10410, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=10639:10410:Police&v=10639,10410,1000) |
| Poste de police de l'aéroport | est de Louisville | 15546, 2468, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=15546:2468:Police&v=15546,2468,1000) |
| Bureau du prêteur (casiers à armes) | Louisville, Scholars Lane | 12482, 1384, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=12482:1384:Preteur&v=12482,1384,1000) |
| Magasin de BD | Muldraugh, Perrine St | 10757, 10358, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=10757:10358:BD&v=10757,10358,1000) |
| Magasin de BD | West Point, 6th St | 11786, 6879, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=11786:6879:BD&v=11786,6879,1000) |
| Snack du ciné-parc | Rosewood | 8440, 12182, 0 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=8440:12182:Cinema&v=8440,12182,1000) |

Sur la carte du jeu (touche M), activez « Noms de rues » et cherchez la rue indiquée. Les coordonnées servent en
mode debug (Téléporter) ou à un admin (`/teleportto x,y,z`).
</details>

### Spoiler : les 9 endroits possibles du site

> ⚠️ **Spoiler. L'endroit du site est la surprise du mod** : on le découvre en lisant le rapport de la Zone
> Juliette. N'ouvrez cette partie que si vous voulez le savoir sans chercher (ou si vous êtes administrateur).

<details><summary><b>⚠️ Spoiler : voir la carte des 9 endroits</b></summary>

<img src="docs/images/site_endroits.png" width="640" alt="Carte du comté : les 9 endroits possibles du site du crash, A à I">

*Un seul de ces 9 endroits existe dans un monde, calculé à partir de la graine du monde. Si la sauvegarde a déjà le
site de Retro Ray Gun 0.3.0, cet endroit-là est évité.*

| Endroit | Ce que dit le jeu | Centre du site L (x, y) | Piste depuis | Caisse K-7 (L, à une case près) | Carte en ligne |
|---|---|---|---|---|---|
| A | dans les bois, à un peu plus d'un kilomètre au sud-ouest de Muldraugh | 9904, 10672 | Inferno Road, entrée à l'est (24 cases) | 9907, 10658 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=9904:10672:Site%20A&v=9904,10672,1000) |
| B | en pleine forêt, à 1,5 km au sud de West Point | 11440, 8416 | Riverside Road, entrée au nord (59) | 11426, 8413 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=11440:8416:Site%20B&v=11440,8416,1000) |
| C | à la lisière d'un champ, à 1,5 km au sud-est de Fallas Lake | 8656, 8992 | Pony Trot Road, entrée à l'est (70) | 8659, 8978 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=8656:8992:Site%20C&v=8656,8992,1000) |
| D | dans les bois près d'un étang, à un kilomètre au nord-ouest de Fallas Lake | 6821, 7360 (M : 6830, 7358 ; S : 6832, 7360) | KY-163, entrée à l'ouest (55) | 6818, 7374 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=6821:7360:Site%20D&v=6821,7360,1000) |
| E | en pleine forêt, à 2 km à l'ouest de Rosewood | 6400, 11008 | Deer Trail Road, entrée à l'ouest (77) | 6397, 11022 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=6400:11008:Site%20E&v=6400,11008,1000) |
| F | à la lisière d'un grand champ, à 1,5 km à l'ouest de Riverside | 4864, 5920 | KY-163, entrée à l'est (61) | 4867, 5906 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=4864:5920:Site%20F&v=4864,5920,1000) |
| G | dans les bois, à un kilomètre au sud-ouest d'Echo Creek | 2944, 11776 | Echo Creek Road, entrée au sud (63) | 2958, 11779 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=2944:11776:Site%20G&v=2944,11776,1000) |
| H | en pleine forêt, à un peu plus d'un kilomètre au sud de March Ridge | 10192, 14032 | KY-79, entrée au sud (54) | 10206, 14035 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=10192:14032:Site%20H&v=10192,14032,1000) |
| I | au milieu d'un champ, à un kilomètre au nord-ouest de Rosewood | 7648, 10864 | un chemin de terre sans nom, entrée au nord (72, coudée) | 7634, 10861 | [ZAP](https://zap-hosting.com/en/tools/project-zomboid/map?m=7648:10864:Site%20I&v=7648,10864,1000) |

La longueur de piste est celle du site L ; en S et M, même départ, piste un peu plus longue (sauf I : 54 cases). Le journal du jeu dit
quel endroit a été choisi : ligne `[KnoxVisitor] site: chosen spot X at x,y (from seed)` dans `console.txt`, avec le
centre du site S (pour D : 6832,7360 ; en M et L, le site D est un peu décalé à l'ouest, à cause d'un étang). Un
administrateur peut s'y rendre avec `/teleportto x,y,0`.

<details><summary>Plan de chaque endroit (piste, carrés S, M et L, poste d'écoute)</summary>

<img src="docs/images/site_endroits_A.png" width="360" alt="Plan de l'endroit A, près d'Inferno Road"> <img src="docs/images/site_endroits_B.png" width="360" alt="Plan de l'endroit B, près de Riverside Road">

<img src="docs/images/site_endroits_C.png" width="360" alt="Plan de l'endroit C, près de Pony Trot Road"> <img src="docs/images/site_endroits_D.png" width="360" alt="Plan de l'endroit D, près de la KY-163">

<img src="docs/images/site_endroits_E.png" width="360" alt="Plan de l'endroit E, près de Deer Trail Road"> <img src="docs/images/site_endroits_F.png" width="360" alt="Plan de l'endroit F, près de la KY-163">

<img src="docs/images/site_endroits_G.png" width="360" alt="Plan de l'endroit G, près d'Echo Creek Road"> <img src="docs/images/site_endroits_H.png" width="360" alt="Plan de l'endroit H, près de la KY-79">

<img src="docs/images/site_endroits_I.png" width="360" alt="Plan de l'endroit I, au bout d'un chemin de terre">

*Carré rouge : site L (51 × 51) ; carrés bruns : M et S ; vert : le poste d'écoute (L) ; trait brun : la piste de
terre.*
</details>
</details>

### Le fabriquer

Rien à fabriquer dans ce mod : aucune recette. Les copies humaines des objets du Visiteur se fabriquent dans les
autres mods de la [série](#la-série-knox-visitor).

## Dans le jeu

### Le Rayon du Visiteur

- Arme à feu à une main (1,2 kg, portée 16 cases) : viser et tirer comme un pistolet. Chaque tir fait un bref éclair
  vert autour du tireur.
- **Un tir qui porte tue le zombie**, où qu'il touche, et son cadavre devient un **squelette**, avec un crépitement et
  un éclair vert. Parfois (10 % par défaut), une **désintégration** : même crépitement, éclair plus long (simple effet :
  il serait mort de toute façon).
- **6 charges qui reviennent seules** : une toutes les 20 minutes de jeu par défaut (environ 1 min 15 s réelle avec
  la journée de 1 h 30 des préréglages), même dans un sac. Rien à recharger : les options du jeu pour décharger
  l'arme ne font rien. **Il ne s'use pas.**
- **Infobulle** (survoler l'arme dans l'inventaire) : « Charges : 4 / 6 » et « Prochaine charge dans 12 min de jeu »,
  ou « Charges au maximum ».

### La Lame du Visiteur

- Arme de mêlée **à deux mains** (1 kg). Éteinte, ce n'est qu'une poignée qui frappe faiblement.
- **L'allumer** : la tenir en main, puis clic droit dessus > **Allumer** (ou **Éteindre**), ou la touche (voir
  « Touches » plus bas). Elle prend son modèle allumé, éclaire autour du joueur et bourdonne doucement.
- **Allumée et chargée, un coup tue le zombie touché**, jusqu'à 3 zombies par coup (option, activée par défaut).
- **La charge** : allumée, elle se vide en 60 minutes de jeu (≈ 3 min 45 s réelles) ; vide, elle s'éteint seule avec
  le message « Lame épuisée » (« Lame faible » prévient avant). Éteinte, elle se recharge en 120 minutes de jeu (≈ 7 min 30 s réelles), même dans un
  sac. Sans charge, elle grésille et dit « Lame vide, pleine dans … ». Allumée hors des mains, elle s'éteint.
  **Elle ne s'use pas.**
- **Infobulle** : « Charge : » en %, « Pleine dans : … » ou, allumée, « Allumée, encore : … ».

### Le Cœur du Visiteur

- Objet lourd (15 kg, à deux mains). **Le poser au sol** (dans la maison, par exemple) : il devient un vrai
  générateur, en forme d'Orbe.
- Clic droit dessus : les options du jeu pour les générateurs : **Brancher le groupe électrogène** (il faut
  Électricité 3 ou la revue, comme pour un générateur du jeu), **Allumer**, **Info du groupe électrogène**,
  **Débrancher le groupe électrogène**, **Ramasser le groupe électrogène** (on récupère bien un Cœur du Visiteur).
- **Énergie sans fin** (option, activée par défaut) : il reste plein et neuf, se rallume après une longue absence,
  **ne dégage aucune fumée** (on peut le faire tourner dans la maison) et ronronne à peine : les zombies ne
  l'entendent pas de loin. Pas d'option « Ajouter du carburant ». La fenêtre d'infos dit « Cœur du Visiteur /
  Énergie : sans fin / Aucune fumée ».
- **Il survit au feu** : dans un incendie, il disparaît (après avoir explosé comme un générateur plein : voir
  [Limites connues](#limites-connues)), puis **revient sur sa case**, éteint et débranché, une fois le feu éteint
  (dans les 10 minutes de jeu, quand la case est chargée).
- La masse ne le casse pas.

### Les papiers

<img src="docs/images/icones_papiers.png" width="660" alt="Les six icônes des papiers de l'histoire">

*Les six papiers, dans l'ordre : programme télé de 1954, reçu du prêteur, note de l'armée, rapport de la Zone
Juliette, journal de bord miniature, badge.*

Clic droit sur un papier > **Inspecter** : il s'ouvre comme un journal du jeu. Six papiers racontent l'histoire, du
« Club de l'espace de l'Oncle Fusée » de 1954 à la nuit du 4 juillet 1993 :
**Programme télé du 14 mars 1954**, **Reçu de prêteur sur gages (1984)**, **Note de l'armée du 6 juillet 1993**,
**Rapport de l'armée : Zone Juliette** (il marque le site sur la carte), **Journal de bord miniature**,
**Badge « Bonjour, je m'appelle »**.

### Le convoi de l'armée

Au poste d'écoute (site L), sur le bas-côté de la piste, l'avant tourné vers la route :

- **le tracteur M-994** (« Tracteur de l'armée M-994 ») : un gros 6x6 à nez plat, treuil, pare-buffle, roue de
  secours, deux coffres derrière la cabine (40 de capacité), gyrophare éteint ;
- **la remorque surbaissée M-377** (« Remorque surbaissée M-377 ») : 3 essieux jumelés, rampes relevées, chaînes,
  fanions et plaque « OVERSIZE LOAD » ; elle porte **la moitié B de la soucoupe** (elle fait partie de la remorque :
  on ne peut pas la décharger).

<img src="docs/images/rendu_tracteur.png" width="575" alt="Le tracteur M-994 vu de près : nez plat, calandre, pare-buffle, treuil, camouflage trois tons usé, pochoir U.S. ARMY sur le capot">

*Le tracteur M-994 de près (128 px par case, le zoom 1 du jeu) : à gauche, côté conducteur, l'échappement, le
gyrophare et les pochoirs « U.S. ARMY » et « M-994 » ; derrière la cabine, la roue de secours et la sellette. Rendu
Blender, pas une capture du jeu.*

Ce qu'on trouve en arrivant :

| | Tracteur | Remorque |
|---|---|---|
| Attelage | **attelé** à la remorque par le serveur | attelée au tracteur |
| Clé | **aucune** : il faut **faire les fils** (Électricité 1 et Mécanique 2, ou le trait Cambrioleur) ⏳ | |
| Portes | fermées, pas verrouillées ; pas d'alarme | |
| Essence | **10 à 25 %** du réservoir : prévoir un bidon | |
| Batterie | 55 à 80 % : elle marche | |
| Pièces | usées : 55 à 80 % (pièces « robustes » de l'armée, comme le pick-up camouflé) | 55 à 80 % |

**Conduire** : le tracteur se conduit comme un camion lourd (premières valeurs, à régler en jeu ⏳) : il démarre et
freine lentement avec la remorque, plus lent qu'un pick-up (vitesse maximale du script : 55 ; pick-up : 70), braquage
large. Le convoi fait environ 15 cases de long et 3,5 de large avec la moitié B, qui dépasse des deux côtés : attention
aux arbres, aux poteaux et aux rues étroites.
La remorque n'a ni moteur ni frein : c'est le tracteur qui freine pour les deux. Ses feux stop s'allument quand le
tracteur freine.

**Dételer et atteler** : par le menu radial du véhicule (debout à côté du véhicule), comme une remorque vanilla :
dételer, puis, pour atteler, reculer le tracteur devant la remorque, la sellette sous le col de cygne (à moins d'1
case), les deux à peu près dans le même axe. Dételée, la remorque se pose sur ses béquilles ⏳.
Un autre véhicule du jeu peut, en principe, s'atteler à la remorque par son attache arrière (le jeu n'a que deux noms
d'attache).

**Si le serveur n'a pas pu les atteler** (le jeu a refusé, voir le journal), les deux véhicules sont posés dételés,
alignés, la sellette sous le pivot : un clic dans le menu du véhicule suffit.

### Touches (Options > Mods > « Lame du Visiteur »)

| Action | Touche par défaut |
|---|---|
| Allumer / éteindre la lame | `'` (apostrophe) sur un clavier QWERTY, `ù` sur un clavier AZERTY |

Aucune autre touche.

### Options de partie (page « Knox Visitor »)

| Option | Défaut | Plage | Effet |
|---|---|---|---|
| Site du crash (Zone Juliette) | oui | oui / non | non : pas de site (ni Rayon, ni Lame, ni Cœur) ; un site déjà commencé reste en place, avec sa caisse et sa marque |
| Taille du site du crash | L : le camp de campagne | S / M / L | figée dès que la première case du site est construite ; poste d'écoute en L seulement |
| Zombies du site du crash | -1 (selon la taille : S 40, M 80, L 120) | -1 à 300 | figée dès la première case construite |
| Zombies du poste d'écoute | 60 | 0 à 100 | taille L seulement ; figée dès la première case construite |
| Recharge du Rayon du Visiteur (minutes) | 20 | 5 à 240 | minutes de jeu pour qu'une charge revienne, même dans un sac |
| Chance de désintégration du rayon (%) | 10 | 0 à 100 | éclair plus long, même crépitement ; effet visuel seulement : le tir tue de toute façon |
| Papiers de l'histoire dans le butin | 1 | 0 à 5 | multiplie la fréquence des papiers dans le butin ; meubles pas encore fouillés seulement ; ne change pas les caisses du site |
| Lame du Visiteur : un coup allumée tue un zombie | oui | oui / non | non : la lame allumée fait ses dégâts normaux |
| Lame du Visiteur : durée allumée (minutes de jeu) | 60 | 5 à 1440 | de pleine à vide |
| Lame du Visiteur : recharge (minutes de jeu) | 120 | 10 à 2880 | de vide à pleine, lame éteinte |
| Cœur du Visiteur : énergie sans fin | oui | oui / non | non : un générateur discret qui ne s'use pas, mais brûle de l'essence et fume comme les autres ; il revient quand même après un incendie |

Une partie créée avant une option prend sa valeur par défaut.

### Options du joueur (Options > Mods > « Lame du Visiteur »)

| Option | Défaut | Effet |
|---|---|---|
| Allumer / éteindre la lame | `'` / `ù` | la touche ci-dessus |
| Volume du bourdonnement de la lame | 100 (0 à 300) | ne change que le bourdonnement de votre propre lame ; à 0, personne ne l'entend (en multijoueur, seul votre jeu le joue et le jeu le relaie aux joueurs proches ⏳) |

### Menu de debug (administrateur)

Lancé avec `-debug` en solo, ou pour un administrateur sur un serveur : clic droit au sol > **[KV debug]** (textes en
anglais).
- **Saucer** : poser la soucoupe entière, le cratère (moitié A + débris), une moitié, le camion statique avec la
  moitié B (4 rotations), ou tout enlever dans un rayon de 16 cases.
- **Convoy** : poser le convoi attelé (tracteur + remorque avec la moitié B), l'avant du tracteur sur la case visée,
  vers le nord, l'est, le sud ou l'ouest ; il s'étend sur environ 15 cases derrière.
- **Visitor's Core** : un Cœur dans l'inventaire ; entretien immédiat des Cœurs chargés.

Sur un serveur, il faut toujours être administrateur, même si le serveur tourne en `-debug`.

## Comment ça marche

En une phrase : le serveur choisit l'endroit à partir de la graine du monde, construit le site case par case quand la
carte se charge, et donne les objets du Visiteur à la caisse K-7 ; les objets eux-mêmes sont des objets du jeu
(arme à feu, arme de mêlée allumable, générateur) que le mod garde chargés et neufs.

Les points ci-dessous disent où ils ont été vérifiés (code du jeu 42.22.2, lu dans les fichiers Lua du jeu et dans
le jar avec `dev/jdis.py`, ou en jeu). ⏳ = pas encore vu en jeu.

**Le site**
- **L'endroit est calculé, pas tiré au hasard** : un nombre tiré de la graine du monde, haché parmi les 9 endroits
  (`KV_SiteServer.lua`, `S.choose`) ; sans graine, le nom de la sauvegarde ; en dernier recours seulement, `ZombRand`.
  Pourquoi : le ModData global n'est enregistré qu'aux sauvegardes complètes ; après un plantage, un endroit tiré au
  hasard pouvait changer et faire un second site (revue I-1). (vérifié : `GlobalModData.save` appelé par
  `GameWindow.save` @417 et `ServerMap.QueuedSaveAll` @146 ; graine lue avant `OnInitGlobalModData` :
  `IsoWorld.init` @1949 et @2863 ; `WorldGenParams:getSeed` dans Umbrella)
- **Construction case par case** : l'événement `LoadGridsquare` met chaque case chargée en file ; au plus 64 cases
  par tick ; un balayage à la première minute puis toutes les 10 minutes rattrape les cases déjà chargées. Chaque case
  construite porte une marque enregistrée avec la carte : jamais construite deux fois. (vérifié :
  `IsoChunk.doLoadGridsquare`, `IsoGridSquare.save` @577-608 et `load` @1083-1105)
- **Nettoyage** : arbres, buissons, herbes hautes et rochers sont enlevés ; tout autre objet (construit par un joueur,
  culture) bloque la case. **Sol** : seul le sol naturel change, avec la recette du jeu pour creuser
  (`Commands.object.shovelGround`, `ClientCommands.lua:183-216`) puis `transmitUpdatedSpriteToClients`. L'érosion est
  coupée sur les cases du site (`Commands.erosion.disableForSquare`, `ServerCommands.lua:62-67`) : l'herbe ne
  repousse pas.
- **Objets du site** : `IsoObject.new` + `AddTileObject` + `transmitCompleteItemToClients` (comme `MOCampfire.lua`) ;
  les caisses sont remplies avant l'envoi et marquées « fouillées » : pas de butin au hasard en plus.
- **Zombies** : `addZombiesInOutfit` côté serveur ; les soldats portent `KV_ArmyCombat` (`clothing.xml`), une copie
  de la tenue du jeu `ArmyCamoGreen` avec casque et gilet toujours présents.
- **Véhicules** : `addVehicleDebug` côté serveur ; `Base.KV_PickUpTruckCamo` et `Base.KV_PickUpVanCamo` sont des
  copies des pick-up camouflés du jeu avec `neverSpawnKey = true`, donc sans clé (vérifié :
  `BaseVehicle.trySpawnKey` @15-18). Sans clé, le jeu propose « Faire les fils » à Électricité 1 et Mécanique 2, ou
  avec le trait Cambrioleur (`ISVehicleMenu.lua:94-118`). ⏳ en jeu.
- **Ce qui prend plusieurs cases** (caisse K-7, véhicules, camion) est posé quand toutes ses cases sont construites, et
  noté « fait » avant la pose. Une caisse K-7 sans case libre est réessayée toutes les 10 minutes de jeu.

**La soucoupe et le camion en 3D**
- Un objet du monde par morceau : une tuile du jeu pour la collision (`boulders_0` qui bloque, ou
  `street_decoration_01_48` qui laisse passer) et un modèle 3D donné par
  `setSpriteModelName("KnoxVisitor.<morceau>_r<rotation>")`. Soucoupe : 108 morceaux (moitié A 26, moitié B 26,
  débris 56). Camion : 85 morceaux (camion 58, moitié B 27) sur 62 cases, 1 ou 2 morceaux par case. Au cratère :
  moitié A + débris avec le poste (L), A + B + débris sans. (vérifié : `IsoObject.getSpriteModel`, `IsoObject.render`,
  `SpriteModel.Load` ; repère et preuves dans [docs/soucoupe.md](docs/soucoupe.md)) ✅ en jeu le 30/11 pour la
  première soucoupe, d'avant la bâche (62 morceaux : affichage, blocage, 4 rotations) ; soucoupe actuelle « Sous la
  bâche » et camion ⏳.
- La masse ne les casse pas : `ISDestroyCursor.canDestroy` (joueur) et `ISDestroyStuffAction.isValid` (serveur)
  refusent les objets marqués.

**La caisse K-7**
- Chaque minute, le serveur regarde les joueurs à 3 cases ou moins de la caisse, au même étage
  (`KV_SiteServer.lua`, `S.checkK7`). Clé : `user:<nom du compte>` sur un serveur, `world` en solo ; le Cœur a
  toujours la clé `world`.
- Multijoueur : le Rayon et la Lame vont dans l'inventaire du joueur (`AddItem` puis `sendAddItemToContainer`, comme
  `ClientCommands.lua:229-230`), sinon un autre joueur pourrait prendre le sien dans la caisse commune (revue I-3).
- « Déjà donné » est noté dans le ModData global **et** dans celui de la caisse, enregistré avec son morceau de carte
  sans attendre (`IsoObject.transmitModData` → `flagForHotSave`, revue I-2). Filet en plus : rien de nouveau si le
  joueur porte déjà un objet à son nom.

**Le Rayon du Visiteur**
- Un zombie a jusqu'à 3,8 de santé, et le jeu multiplie les dégâts d'une arme à feu par 0,05 dans un bras ou une
  jambe (`IsoZombie.resetForReuse`, `CombatManager.applyRangeHitLocationDamage`) : augmenter les dégâts ne suffirait
  pas. Le mod descend la santé du zombie à 0,0001 dans `OnWeaponHitCharacter`, **avant** que le jeu applique les
  dégâts ; le jeu tue ensuite le zombie par son chemin normal (tué compté, mort décidée par le serveur). Le mod
  n'appelle jamais `Kill`. Si le jeu ignore le coup, la santé est rendue au tick suivant. (vérifié :
  `IsoGameCharacter.Hit` lance l'événement @115-125, avant `processHitDamage` @261 et `hitConsequences` @275)
- À la mort : `setSkeleton(true)` ; le cadavre reste squelette.
- Les charges sont une munition interne, `KnoxVisitor.VisitorRayCharge` (« Charge du Rayon du Visiteur »), qui
  n'existe jamais comme objet en jeu normal. Le serveur les rend chaque minute à partir de l'heure notée sur l'arme,
  et les envoie au joueur avec `syncHandWeaponFields` (vérifié : `SyncHandWeaponFieldsPacket` retrouve l'arme aussi
  dans un sac). Pas d'usure : `ConditionLowerChanceOneIn = 1000000` et réparation par le serveur.

**La Lame du Visiteur**
- La charge est dans le ModData de la lame, écrite par le serveur seul (`KV_BladeServer.lua`) et envoyée par
  `syncItemModData`. Allumer ou éteindre passe par le menu du jeu (`ISInventoryPaneContextMenu.lua:866-872`) et
  `SyncItemActivatedPacket`, qui relaie l'état aux voisins. L'état change le modèle, les dégâts et les sons
  (`KV_Blade.lua`, `applyState`). Le coup tue comme le Rayon, si la lame est allumée **et** chargée ; jusqu'à 3
  zombies par coup (`MaxHitcount = 3`). Touche et volume : `PZAPI.ModOptions`.

**Le Cœur du Visiteur**
- C'est un vrai `IsoGenerator` sur une tuile créée en Lua au chargement des tuiles, `knoxvisitor_core_01_0`, numéro
  fixe 2076704256 ; son son vient de la propriété `GeneratorSound = KV_Core`. Le jeu fait tout le reste : pose
  (`IsoGridSquare.AddWorldInventoryItem` @23-80), ramassage (`ISTakeGenerator`, qui rend un Cœur), courant,
  sauvegarde, réseau. (vérifié : `IsoWorld.init` @2130 `OnInitWorld`, @2704 `OnLoadedTileDefinitions` ; détails et
  preuves dans [docs/coeur.md](docs/coeur.md))
- Toutes les 10 minutes de jeu, le serveur le garde plein (10 L), à l'état 100, sans consommation, et le rallume s'il
  était allumé ; chaque minute, il efface les fumées du bâtiment si aucun vrai générateur n'y tourne.
- Feu : quand le jeu retire le Cœur (`IsoGridSquare.BurnWalls` @751-845), l'événement `OnObjectAboutToBeRemoved` note
  sa case ; le serveur le repose quand la case est chargée et sans feu. Un ramassage n'est pas une destruction (drapeau
  posé avant `ISTakeGenerator.complete`).

**Les papiers et la carte**
- Chaque papier porte un texte de journal (`printMedia`, posé par `OnCreate`) et s'ouvre dans la fenêtre d'imprimé du
  jeu (`ISReadABook`, `displayPrintMedia`). Le butin est ajouté aux listes du jeu à `OnPreDistributionMerge`, puis
  refait avec l'option de la sauvegarde avant `ItemPickerJava.Parse` (`KV_LoreLoot.lua`) ; listes et chances
  vérifiées avec `pz_where.py` et `loot_chance.py`. Dans un bureau ordinaire (pièce `office`), la liste des bureaux
  de police n'est tirée que si le bâtiment a aussi une pièce `policestorage` (`Distributions.lua:12140`,
  `forceForRooms`) : en pratique, seulement au poste de police de l'aéroport.
- La marque de la carte passe par l'API des symboles de la carte du monde (`getSymbolsAPIv2`, symbole `Exclamation`).
  En multijoueur, le serveur ne donne l'endroit qu'à un joueur qui a le rapport dans son inventaire.

**Le convoi de l'armée (0.2.0)** — détails et preuves dans [docs/convoi.md](docs/convoi.md)
- Deux véhicules à nous, dans `media/scripts/KnoxVisitor/KV_Convoy.txt` : `Base.KV_ArmyTractor` et
  `Base.KV_ArmyLowboyTrailer`. « Trailer » doit être dans le nom de la remorque, sinon le jeu la tire à la corde,
  freinée (`BaseVehicle.addPointConstraint`, `CarController.updateTrailer`). Pièces : les briques vanilla (pneus,
  freins, suspensions, moteur, batterie, réservoir, portes, vitres, sièges, phares, radio…), objets « robustes »
  (`mechanicType = 2`) ; `neverSpawnKey = true`.
- Un véhicule a 4 roues physiques au plus : à l'arrière, une roue physique par essieu, qui dessine **l'essieu entier**
  (les roues jumelées des deux côtés) ; la remorque a une paire jumelée de chaque côté au premier essieu.
- La moitié B est **dans le maillage de la remorque** : toujours visible, rien à synchroniser. Un modèle n'a qu'un
  maillage et une texture (`ProcessedAiScene.findMesh`) : sa peinture est dans la moitié droite de la texture de la
  remorque (1 024 × 512).
- Les modèles sont faits dans **Blender 5.3** (`dev/blender/convoi.py`) et exportés en **FBX**, comme les 146 véhicules
  du jeu : dans un FBX de véhicule vanilla, après les transformations des objets, la gauche est à −X, l'avant à −Z, le
  haut à +Y, et la taille est celle des sommets fois le `scale` du script. Nos fichiers sont écrits pareil (en cases,
  `scale = 1.0`), sans transformation d'objet ([calibrage](docs/convoi.md#calibrage-de-lexport-fbx)).
- Le serveur pose la remorque puis le tracteur au coin d'une case (`addVehicleDebug`), à **5 cases** l'un de l'autre :
  la sellette (z −1,70) et le pivot (z +3,30) tombent au même point ; `setAngles` efface l'écart de ±11° que
  `addVehicleDebug` ajoute au hasard. Puis il règle l'état de départ et les **attelle sans joueur**, si le jeu dit
  que c'est possible (`canAttachTrailer`, puis `addPointConstraint(nil, …)`).
- **Monde commencé en 0.1.0** : le mode du convoi est figé au début du site ; un site déjà commencé garde le camion
  statique (rien n'est posé par-dessus, rien ne plante).

**Contrôles du code** : seulement les fonctions Lua que Kahlua possède (ni `next`, ni `math.random`, ni `goto`) ;
environ 65 méthodes et les 20 événements utilisés contrôlés dans Umbrella ; aucune clé de script obsolète. Chaque
fonction déclare moins de 200 variables locales en tout, boucles comprises (`dev/kahlua_limits.py`) : au-delà, Kahlua
refuse le fichier en mode debug. La 0.1.0 dépassait (le plan du site), la 0.1.1 corrige.

## Compatibilité

- **Multijoueur** : écrit pour (le serveur décide de tout), jamais essayé en jeu ⏳ : voir [Multijoueur](#multijoueur).
  Serveur : `Mods=KnoxVisitor` dans le .ini (et `WorkshopItems=` une fois publié).
- **Partie existante** : le mod peut être ajouté en cours de partie. L'endroit vient de la graine, le site se
  construit quand on s'en approche, les options absentes prennent leur valeur par défaut, et les papiers n'arrivent
  que dans les meubles pas encore fouillés.
- **Retirer le mod** (faire d'abord une copie de la sauvegarde) : les objets `KnoxVisitor.*` disparaissent ⏳ ; les
  morceaux de soucoupe et de camion restent en tuiles plates (des rochers qui bloquent, des débris) ; un Cœur posé
  perd sa tuile ⏳ ; tentes, barbelés, caisses et sols restent (tuiles du jeu) ; les véhicules `Base.KV_*` n'ont plus
  de script ⏳ ; la note de la carte risque d'afficher sa clé brute ⏳.
- **Ce que le mod change dans le jeu de base** : aucun fichier du jeu remplacé. Fonctions du jeu enveloppées (pour tout
  objet qui n'est pas à nous, la fonction d'origine est appelée ; pour nos objets, elle est remplacée : refus ou
  notre texte ; le ramassage du Cœur appelle quand même celle du jeu) : `ISUnloadBulletsFromFirearm.isValid`,
  `ISRackFirearm.isValid`, `ISToolTipInv.render`, `ISInventoryPaneContextMenu.onActivateItem`,
  `ISTakeGenerator.complete`, `ISDestroyStuffAction.isValid`, `ISDestroyCursor.canDestroy`,
  `ISGeneratorInfoWindow.getRichText` et `setObject`, `ISWorldObjectContextMenu.onAddFuelGenerator`,
  `ISReadABook.start` et `displayPrintMedia` (le temps d'afficher un de nos papiers, `getText` est remplacé). Ajouts :
  des lignes dans 11 listes de butin du jeu, une icône de conteneur (`KV_K7`), une valeur `KV_Core` pour `GeneratorSound`, la
  tuile du Cœur, deux scripts de véhicules dans le module Base (`KV_PickUpTruckCamo`, `KV_PickUpVanCamo` :
  `KV_Vehicles.txt:15-17`), la tenue `KV_ArmyCombat` (`clothing.xml`) et un type de munition
  (`AmmoType.register`, `registries.lua:7`).
- **Mods en conflit connus** :
  - **Retro Ray Gun 0.3.0** construit son propre site du crash : avec Knox Visitor, prendre Retro Ray Gun **0.4.0 ou
    plus**. Si une sauvegarde a déjà le site de la 0.3.0, Knox Visitor choisit un autre endroit.
- **Pas de conflit** :
  - **Ray Saber** a la même touche par défaut que la Lame (apostrophe), exprès : chaque mod n'allume que l'arme tenue
    en main (la touche de la Lame ne fait rien sans Lame du Visiteur en main) ;
  - Ray Generator : Knox Visitor n'utilise jamais sa tuile `appliances_misc_01_1`.

### Mods de carte

Le site du crash tombe à **un de 9 endroits fixes** de la carte du jeu, dans les bois et les champs du comté de Knox.
Un mod de carte remplace des **cellules entières** de la carte (256 × 256 cases en B42 : `map.info` du jeu). Si un
mod de carte actif a remplacé la cellule de l'endroit choisi, le site se construit **au milieu de ce que le mod a
posé** (une ville, une base).

Ce qui se passe alors, d'après le code du site (`KV_SiteServer.lua`, `clearSquare` et `setFloor`) :
- le site **n'abîme rien** du mod de carte : il n'enlève que la végétation (arbres, buissons, herbes, rochers), ne
  change que les sols d'herbe et de terre (`blends_natural_01_*` : routes, trottoirs, eau et planchers restent), et
  ne pose rien dans un bâtiment ni sur une case qui porte déjà un objet (mur, clôture, meuble…) ;
- mais le camp est **en morceaux** : tentes, caisses, zombies, soucoupe et camion vont sur les cases libres qui
  restent (rues, jardins, parkings), et la marque de la carte peut tomber sur une ville.

⚠️ **Le mod ne détecte pas encore les mods de carte** : il peut choisir un endroit recouvert. Les mods de carte
« B41 seulement » ne comptent pas : ils ne se chargent pas en B42 (le jeu refuse leurs cellules de 300 × 300 cases),
seuls leurs portages B42 comptent.

Les mods de carte B42 qui recouvrent un endroit (zone du site : centre ± 110 cases, avec le poste et la piste ;
recherche du 01/12/2026 sur les ~90 mods de carte les plus abonnés du Workshop, détails et sources dans
[docs/mods_de_carte.md](docs/mods_de_carte.md)) :

<details><summary><b>⚠️ Spoiler : les mods de carte et les endroits qu'ils recouvrent</b> (les lettres renvoient au tableau des 9 endroits)</summary>

| Mod de carte (B42) | Workshop | Abonnés | Endroits recouverts | Certitude |
|---|---|---|---|---|
| Grapeseed [B42 Unstable Remake] | [2463499011](https://steamcommunity.com/sharedfiles/filedetails/?id=2463499011) | 1,2 M | **E** et **I** (cellule du centre) | cellules publiées par l'auteur |
| Tikitown & Powerplant | [3037854728](https://steamcommunity.com/sharedfiles/filedetails/?id=3037854728) | 274 k | **D** (cellule du centre) | fil « Map Cells » de l'auteur |
| Constown (B42) | [3480990544](https://steamcommunity.com/sharedfiles/filedetails/?id=3480990544) | 286 k | **E** (bord ouest) | cellules publiées |
| RaccoonCityB42 | [3388468313](https://steamcommunity.com/sharedfiles/filedetails/?id=3388468313) | 274 k | **C** (bord nord, pas le centre) | cellules publiées |
| Greenleaf B42 version | [3602388131](https://steamcommunity.com/sharedfiles/filedetails/?id=3602388131) | 220 k | **E** (bord nord) | cellules publiées |
| Chinatown B42 version | [3703704021](https://steamcommunity.com/sharedfiles/filedetails/?id=3703704021) | 122 k | **B** (bord sud) | cellules publiées |
| New Hartburg | [3741334453](https://steamcommunity.com/sharedfiles/filedetails/?id=3741334453) | 89 k | **E** (cellule du centre) | cellules publiées |
| Fort Waterfront B42 | [3486814612](https://steamcommunity.com/sharedfiles/filedetails/?id=3486814612) | 85 k | **A** (coin sud-est seulement) | cellules publiées |
| VaultTec B42 version | [3697082724](https://steamcommunity.com/sharedfiles/filedetails/?id=3697082724) | 65 k | **E** | liste partielle d'un joueur |
| Fort JadeLake | [3537326669](https://steamcommunity.com/sharedfiles/filedetails/?id=3537326669) | 46 k | **B** (bord sud) | cellules publiées |
| Erika's Furniture Store [B41/B42] | [3363546437](https://steamcommunity.com/sharedfiles/filedetails/?id=3363546437) | 37 k | **B** (cellule du centre) | cellules publiées |
| Blackwood [B42] (portage) | [3820667986](https://steamcommunity.com/sharedfiles/filedetails/?id=3820667986) | 2 k | **I** (bord est) | liste partielle d'un joueur |
| Big Bear Lake / Tiki Town Expanded [B42] | [3840538944](https://steamcommunity.com/sharedfiles/filedetails/?id=3840538944) | 1 k | **D** (cellule du centre) | cellules publiées |

</details>

Aucun mod connu ne touche **F, G et H** : ce sont les endroits les plus sûrs. Les plus exposés sont **E** (5 mods),
**B**, **D** et **I**. Des mods proches (moins de 300 cases, sans recouvrir) sont listés dans le document. Un petit mod
de carte inconnu peut toujours tomber sur un endroit : l'outil du Workshop
[Map Mod Manager](https://steamcommunity.com/sharedfiles/filedetails/?id=3360392628) montre les cellules prises par
les mods de carte abonnés.

Pour savoir quel endroit a été choisi : ligne `[KnoxVisitor] site: chosen spot X at x,y` dans `console.txt` (le
tableau des endroits est dans le spoiler de [Comment l'obtenir](#spoiler--les-9-endroits-possibles-du-site)). Si ton
site est recouvert, une nouvelle partie avec une autre graine choisit souvent un autre endroit.

## Multijoueur

Pour les joueurs, presque rien ne change : chacun reçoit **son** Rayon et **sa** Lame directement dans son inventaire
en arrivant à la caisse K-7 ; il n'y a qu'**un Cœur pour tout le serveur**, dans la caisse ; chaque lecteur du rapport
a la marque sur sa propre carte.

| Quoi | Qui l'exécute |
|---|---|
| Endroit, construction du site, sols, zombies, soucoupe, camion, véhicules | le **serveur**, qui envoie tout aux joueurs |
| Convoi : pose, état de départ, **attelage** | le **serveur** ; l'attelage part chez tous les joueurs connectés, et un joueur qui arrive plus tard le reçoit à sa connexion (`VehicleTowingState`, prouvé dans le jar : [docs/convoi.md](docs/convoi.md#multijoueur)) |
| Conduite du convoi | le jeu de celui qui conduit (comme tout véhicule du jeu) |
| Dons de la caisse K-7 | le **serveur** (message chez ce joueur seul) |
| Mort d'un zombie (Rayon, Lame), squelette | le **serveur** décide de la mort ; chaque joueur applique le même effet |
| Charges du Rayon, charge de la Lame | le **serveur** (envoyées au joueur, même arme dans un sac) |
| Allumer / éteindre la Lame | le joueur, relayé par le serveur aux voisins |
| Bourdonnement de la lame | le jeu du porteur seul (`emitter:playSound`), que le jeu relaie aux joueurs proches ⏳ ; volume réglé par le porteur, 0 = personne ne l'entend |
| Éclairs, lumière de la lame | chaque joueur |
| Cœur : plein, fumées, rallumage, retour après un incendie | le **serveur** |
| Fenêtre d'infos du Cœur, infobulles, curseur de la masse | chaque joueur, affichage seulement ; la masse est aussi refusée par le serveur |
| Marque sur la carte | le joueur demande, le serveur répond seulement s'il a le rapport |
| Butin des papiers | le **serveur** |
| Menu de debug | le joueur demande ; le serveur vérifie les droits d'administrateur |

**Pour l'administrateur**
- `Mods=KnoxVisitor` dans `Zomboid/Server/<nom du serveur>.ini` (et `WorkshopItems=` une fois le mod publié) ;
  options de partie dans les SandboxVars du serveur, page « Knox Visitor ».
- Anti-triche : rien à régler (le mod ne déplace ni ne téléporte personne).
- **Conseillé : `SaveWorldEveryMinutes` au-dessus de 0** (0 par défaut, vérifié : `ServerOptions`, 42.22.2). Sinon,
  après un plantage du serveur, le retour du Cœur après un incendie peut être perdu (voir [Limites connues](#limites-connues)).
- Le menu « [KV debug] » demande les droits d'administrateur, même sur un serveur lancé en `-debug`.

**Tester à plusieurs** : « Héberger » depuis le menu (vrai serveur ; l'hôte est administrateur et l'anti-triche est
coupé), puis un **deuxième ordinateur** qui rejoint la partie (copier `mod/Contents/mods/KnoxVisitor` dans son
`Zomboid/mods/`). Suivre les
étapes 28 à 33 de « À essayer en jeu » dans le [CHANGELOG](CHANGELOG.md) et lire le `console.txt` de chaque
ordinateur.

**État** : ⏳ 0.2.0 (01/12/2026) : jamais essayé. Hors jeu, le banc `dev/test_site.lua` simule un serveur et 2 joueurs
(site L entier, convoi attelé vu par les deux joueurs et par un 3e qui se connecte après, caisse K-7, objets dans
l'inventaire de leur propriétaire). ⏳ Après un redémarrage du serveur, l'attelage devrait revenir tout seul
(`tryReconnectToTowedVehicle`) : à confirmer.

## Limites connues

- **Le Cœur dans un incendie** : le jeu le traite comme un générateur plein. Il **explose** donc comme un générateur
  avec de l'essence (le feu peut s'étendre dans la base), puis il revient tout seul une fois le feu éteint. Le mod ne
  peut pas l'éviter simplement : sans essence, le jeu éteint le générateur.
- **Le retour du Cœur après un incendie** est noté seulement dans le ModData global : si le jeu plante entre
  l'incendie et la sauvegarde suivante, le Cœur est perdu, et il n'y en a pas d'autre (un seul par monde). Si un
  administrateur supprime le Cœur (outil « Supprimer » du debug), il revient aussi tout seul.
- **Plusieurs comptes** : un joueur qui a plusieurs comptes reçoit un Rayon et une Lame par compte.
- **Convoi dans un monde commencé en 0.1.0** : le camion statique reste (voulu). Pour voir le convoi qui roule : une
  nouvelle partie, ou le menu de debug.
- **La moitié B ne se décharge pas** : elle fait partie de la remorque.
- ⏳ **Convoi : rien n'est encore réglé en jeu** : sens gauche/droite et échelle des modèles FBX (réglés sur les
  véhicules du jeu, pas encore vus en jeu), hauteur des roues, conduite (masse, moteur, freins), collisions de la
  moitié B, rouille et bosses (calques du jeu posés sur nos uv).
- ⏳ **Multijoueur : crépitement en double.** Quand un zombie tué par le Rayon devient squelette, chaque joueur proche
  joue le crépitement (`KV_ClientFX.lua:59`, `getEmitter():playSound`), et le jeu relaie ce son aux autres joueurs
  proches : on l'entend sans doute **une fois par joueur proche**. Correction prévue : jouer le son seulement chez soi
  (`playSoundImpl`). À confirmer en jeu.
- ⏳ **Lame sans l'option « un coup tue »** : en multijoueur, juste après l'allumage, la copie de la lame sur le serveur
  peut garder ses dégâts « éteinte » jusqu'à la minute de jeu suivante (quelques secondes réelles). Avec l'option
  (par défaut), le coup tue quand même.

## Essais en jeu

- ✅ **La première soucoupe, d'avant la bâche** (30/11/2026, solo, `-debug`, menu de debug, 62 morceaux) : elle
  s'affichait comme le rendu, sans raccord, la coque bloquait, les 4 rotations marchaient (`console.txt` : « saucer
  placed … (62 pieces) »).
- ❌ **Chargement de la 0.1.0 en mode debug** (01/12/2026, solo, `-debug`) : `KV_SitePlan.lua` refusé au chargement
  (`ArrayIndexOutOfBoundsException: Index 200 out of bounds for length 200` dans `LexState.new_localvar`) : la
  fonction du plan du site déclarait 496 variables locales. Corrigé en 0.1.1 (le plan est construit en étapes, 82 au
  plus par fonction). ⏳ chargement de la 0.1.1.
- ⏳ **La soucoupe actuelle « Sous la bâche »** (108 morceaux, repeinte après cet essai) : pas encore vue en jeu.
- ⏳ **Le convoi qui roule (0.2.0)** : tracteur seul, conduite, attelage et dételage, convoi du site après une
  sauvegarde, collisions de la moitié B, nuit et feux, sens gauche/droite et échelle des modèles Blender, multijoueur
  à 2, journaux. Liste dans la 0.2.0 du [CHANGELOG](CHANGELOG.md).
- ⏳ **Tout le reste** : site, zombies, camion, caisse K-7, Rayon, Lame, Cœur, papiers, carte, en solo et en
  multijoueur. La liste des essais (étapes 1 à 33) est dans « À essayer en jeu » de la 0.1.0 du [CHANGELOG](CHANGELOG.md).

Bancs d'essai hors jeu (Lua 5.5, jeu simulé strict ; les « mutations » sont des versions cassées exprès du mod, que
chaque banc doit attraper) :

| Banc | Cas | Mutations |
|---|---|---|
| `lua dev/test_site.lua` (site, poste, **convoi**, soucoupe, camion, K-7, Rayon, infobulles, menu, intégration) | 34 cas | 165 tuées sur 165 |
| `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media` (papiers, histoire) | 2 010 vérifications | 10 tuées sur 10 |
| `lua dev/test_effect.lua` (effet du rayon) | 9 cas | 9 tuées sur 9 |
| `lua dev/test_blade.lua` (Lame du Visiteur) | 11 cas | 40 tuées sur 40 |
| `lua dev/test_saucer.lua` (soucoupe et camion) | 18 cas | 69 tuées sur 69 |
| `lua dev/test_core.lua` (Cœur du Visiteur) | 16 cas | 68 tuées sur 68 |
| `python3 -I dev/kahlua_limits.py mod` (limite de 200 variables locales par fonction de Kahlua) | 28 fichiers | — |

## Langues

| Langue | Code | Fichiers |
|---|---|---|
| Français | FR | `media/lua/shared/Translate/FR/` : `IG_UI.json`, `ItemName.json`, `Print_Media.json`, `Print_Text.json`, `Sandbox.json`, `Tooltip.json`, `UI.json` |
| Anglais | EN | `media/lua/shared/Translate/EN/` : mêmes fichiers, mêmes clés |

Les sous-menus du menu de debug sont en anglais seulement.

## Questions fréquentes

- **J'ai ajouté le mod à ma partie : où est le site ?** Il existe déjà (calculé à partir de la graine), mais il ne se
  construit que quand on s'en approche. Trouvez le rapport de la Zone Juliette ([Les papiers dans le
  butin](#les-papiers-dans-le-butin)), ou ouvrez le [spoiler](#spoiler--les-9-endroits-possibles-du-site).
- **Je ne trouve jamais le rapport.** Le meilleur endroit est le camp de Knox (comptoirs des réserves de l'armée,
  ≈ 3,6 % chacun) ; un administrateur peut monter l'option « Papiers de l'histoire dans le butin ».
- **Mon ami n'a pas reçu de Rayon.** Il doit aller lui-même à 3 cases de la caisse K-7. Le Rayon et la Lame
  arrivent dans **son** inventaire, pas dans la caisse ; le Cœur, lui, est unique.
- **La Lame ne s'allume pas.** Il faut la tenir en main et qu'elle ait de la charge : éteinte, elle se recharge
  seule (le message dit dans combien de temps).
- **Mon Cœur a disparu dans un incendie.** Il revient sur sa case une fois le feu éteint, dans les 10 minutes de jeu,
  quand vous êtes près de lui.
- **Puis-je retirer le mod ?** Oui, mais voir [Compatibilité](#compatibilité) : les objets du mod disparaissent et
  des rochers restent à la place de la soucoupe. Faites une copie de la sauvegarde avant.

## Signaler un bug

Donner : la version du jeu, la version du mod, la liste des mods actifs, et les lignes autour de l'erreur dans
`~/Zomboid/console.txt` (les lignes du mod commencent par `[KnoxVisitor]`). Essayer d'abord avec ce mod seul.

## Pour développer

| Dossier / fichier | Rôle |
|---|---|
| `mod/` | le mod tel que le jeu le lit (`Contents/mods/KnoxVisitor/42/…`, `workshop.txt`, `preview.png`) |
| `mod/Contents/mods/KnoxVisitor/42/media/lua/{shared,server,client}/KnoxVisitor/` | le code (`KV_*.lua`) ; `server/` agit seulement sur le serveur et en solo |
| `dev/test_*.lua` | bancs d'essai hors jeu (Lua 5.5), chacun avec `--mutations` |
| `dev/soucoupe/` | soucoupe et camion : sources, découpe en morceaux, contrôles (`refaire.py`) |
| `dev/blender/` | le convoi dans Blender : modèles, textures, `.blend`, rendus (`convoi.py`), mesures ★ et contrôle du script (`convoi_mesures.py`), calibrage de l'export FBX (`calibrage.py`) |
| `dev/convoi/` | le prototype Python du convoi (histoire, planche avant/après ; n'écrit pas dans le mod) |
| `dev/coeur/` | le Cœur : modèle, texture, icône, image 2D, sons (`fabrique_coeur.py`) |
| `docs/outils/visuels/` | Rayon, charge, papiers (mode d'emploi dans son [README](docs/outils/visuels/README.md)) |
| `docs/outils/lame/` | la Lame : modèles, texture, icône, sons (`assets_lame.py`) |
| `docs/outils/readme/` | images du README, affiche, icône et aperçu du mod, carte des 9 endroits |
| `dev/jdis.py`, `dev/pz_tiles.py` | lecture du code du jeu (jar) et des tuiles, sans décompilateur |
| `dev/kahlua_limits.py` | compte les variables locales de chaque fonction comme Kahlua (plus de 200 : fichier refusé en mode debug) |
| `dev/cartes/mods_de_carte.py`, `docs/mods_de_carte.md` | mods de carte connus et les endroits du site qu'ils recouvrent (recherche du 01/12/2026) |
| `docs/soucoupe.md`, `docs/coeur.md`, `docs/convoi.md` | fonctionnement et preuves de la soucoupe, du Cœur et du convoi (avec la fiche du modèle Blender) |
| `docs/plan_0.1.md` | cahier des charges de la 0.1.0 (historique : les nombres de zombies ont changé depuis) |

Installer pour tester : lien symbolique `~/Zomboid/Workshop/KnoxVisitor` → `mod/`.

Tests : `lua dev/test_site.lua`, `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media`,
`lua dev/test_blade.lua`, `lua dev/test_saucer.lua`, `lua dev/test_core.lua`,
`lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor` ; ajouter `--mutations`.
Avant chaque version : `python3 -I dev/kahlua_limits.py mod` (doit finir sans ❌).

Régénérer les ressources :

```sh
python3 -I -B dev/soucoupe/refaire.py               # soucoupe + camion (+ docs/images/*_controle.png), ~1 min
blender -b --factory-startup -P dev/blender/convoi.py -- tout   # convoi : FBX, textures, .blend, rendu_convoi/tracteur.png, ~1 min
python3 -I -B dev/blender/convoi_mesures.py         # convoi : KV_Convoy.txt contre les mesures des modèles
python3 -I -B dev/coeur/fabrique_coeur.py           # le Cœur
python3 -I -B docs/outils/lame/assets_lame.py --visuels   # la Lame
# Rayon, charge, papiers : commandes dans docs/outils/visuels/README.md
```

Régénérer les images du README (`K` = dossier `scripts` du skill pz-mod-docs, `M` = dossier `media` du mod) :

```sh
K=~/.claude/skills/pz-mod-docs/scripts; M=mod/Contents/mods/KnoxVisitor/42/media
X=$M/models_X/KnoxVisitor; T=$M/textures/KnoxVisitor
# cratère, soucoupe, camion, Cœur, plans S/M/L, affiche + aperçu + icône du mod (~2 min)
python3 -I -B docs/outils/readme/images_readme.py . docs/images cratere soucoupe camion coeur plans affiche
python3 -I -B $K/render_x.py $X/VisitorRay.x $T/VisitorRay.png docs/images/rendu_rayon.png --views trois --size 640x420 --ss 3 --crop
python3 -I -B $K/render_x.py $X/VisitorRay.x $T/VisitorRay.png docs/images/tourne_rayon.png --turntable 36 --size 320 --ss 2 --ms 70 --colors 256
python3 -I -B $K/render_x.py $X/KV_Blade.x $T/KV_Blade.png docs/images/rendu_lame.png --views trois --size 640x420 --ss 3 --crop
python3 -I -B $K/render_x.py $X/KV_BladeLit.x $T/KV_Blade.png docs/images/rendu_lame_allumee.png --views trois --size 640x420 --ss 3 --crop --glow 0.9
python3 -I -B $K/png_tools.py upscale $M/textures/Item_KV_VisitorRay.png docs/images/icone_rayon.png 4   # idem pour les autres icônes
python3 -I -B $K/png_tools.py sheet docs/images/icones.png $M/textures/Item_KV_{VisitorRay,VisitorRayCharge,VisitorBlade,VisitorCore}.png --cols 4
python3 -I -B $K/png_tools.py sheet docs/images/icones_papiers.png $M/textures/Item_KV_{TVListing1954,PawnTicket,ArmyMemo,JulietReport,VisitorJournal,NameBadge}.png --cols 6
# carte des 9 endroits (site_endroits.png) et plan de chaque endroit (site_endroits_A.png … _I.png)
python3 -I -B docs/outils/readme/site_map.py $M $K docs/images/site_endroits
# carte et plans du butin : pz_where.py --loot $M/lua/server/KnoxVisitor/KV_LoreLoot.lua --json, puis
# pz_map.py --point x,y,z,"Libellé" … --by-label --out docs/images/ou_trouver.png (adresses du tableau ci-dessus)
```

## Sources et outils

Tout ce sur quoi le mod s'appuie. Quand les sources se contredisent, c'est le code du jeu qui a raison.

### Ressources de tiers incluses

Aucune. Tous les modèles, textures, icônes et sons sont faits par les outils du dépôt (Python standard, et Blender
5.3.0 pour le convoi). Les sons du
Rayon et de la Lame viennent des sons synthétisés de Retro Ray Gun et de Ray Saber (même auteur). La charge posée au
sol utilise le maillage de la pile du jeu ; les pick-up camouflés et la tenue des soldats sont des copies des scripts du jeu
(permis par le § 2.1 des conditions de The Indie Stone). Le mod utilise aussi, par leur nom, des sons, des tuiles et
des objets du jeu, sans livrer aucun fichier du jeu ; le convoi se sert, par leur nom, des briques de pièces, des sons
de moteur et des calques de rouille, de bosses et de sang des véhicules du jeu.

### Code du jeu (42.22.2)

| Comportement | Vérifié dans |
|---|---|
| Un modèle 3D par objet du monde, tuile 2D si le modèle manque | `IsoObject.setSpriteModelName`, `getSpriteModel`, `render` ; `SpriteModel.Load` ; `SpriteModels.fromScriptManager` ([docs/soucoupe.md](docs/soucoupe.md)) |
| Repère des morceaux (+X ouest, +Y haut, +Z sud, 1 unité = 1 case) | `IsoObjectModelDrawer.renderMain` @676-807, `ModelScript.Load` @460-476 ; rampe `ramps_01` et radios `appliances_radio_01_0..3` de `media/spriteModels.txt` |
| Fichiers `.x` lus dans le repère du jeu | `FileTask_LoadMesh.loadX`, `ProcessedAiScene.findMesh` ; 24 `.x` du jeu contrôlés |
| La masse ne casse ni la soucoupe, ni le camion, ni le Cœur | `ISDestroyCursor.canDestroy`, `ISDestroyStuffAction.isValid` |
| Tuile du Cœur créée en Lua, au bon moment | `IsoWorld.init` @2130 `OnInitWorld`, @2550, @2704 `OnLoadedTileDefinitions` ; `IsoSpriteManager.AddSprite`, `IsoSprite.setName`, `setSpriteID`, `PropertyContainer.set` ([docs/coeur.md](docs/coeur.md)) |
| Le Cœur est un vrai générateur | `IsoGenerator.getGeneratorItemType` @0-42, `getSoundPrefix` @0-40, `update`, `setActivated`, `setTotalPowerUsing` ; `IsoGridSquare.AddWorldInventoryItem` @23-80 ; `ISTakeGenerator.complete` |
| Feu : le générateur est retiré, puis le Cœur revient | `IsoGridSquare.BurnWalls` @751-845 ; `OnObjectAboutToBeRemoved` (`RemoveTileObject` @191-195, `RemoveItemFromSquarePacket.removeItemFromMap` @344-349) ; explosion seulement à état ≤ 20 (`update` @548-616) |
| Fenêtre d'infos, option de carburant | `ISGeneratorInfoWindow.getRichText`, `setObject` ; `ISWorldObjectContextMenu.lua:565-646` |
| Piste de terre, érosion coupée | `Commands.object.shovelGround` (`ClientCommands.lua:183-216`), `transmitUpdatedSpriteToClients` ; `Commands.erosion.disableForSquare` (`ServerCommands.lua:62-67`) |
| Camions posés par le serveur, sans clé ; faire les fils | `addVehicleDebug` (usage serveur : `ProfessionVehicles.lua:26`) ; `BaseVehicle.trySpawnKey` @15-18 ; `ISVehicleMenu.lua:94-118` |
| Convoi : pose au coin de la case, écart de lacet au hasard, place non valide | `LuaManager$GlobalObject.addVehicleDebug` @0-231 ; `IsoDirections.<init>` ; `BaseVehicle.setAngles` @0-112, `setWorldTransform`, `save` @118-150 ; `IsoChunk.doSpawnedVehiclesInInvalidPosition`, `BaseVehicle.testCollisionWithVehicle` |
| Convoi : script du véhicule (échelle, roues, attaches, passagers, masque et feux) | `VehicleScript.Load`, `Loaded` ; `BaseVehicle.updateTransform`, `getAttachmentLocalPos`, `getPassengerLocalPos`, `updateLights` ; `media/shaders/vehicle.frag` ; scripts `media/scripts/generated/vehicles/` (pick-up, remorque, briques `template_*.txt`) |
| Convoi : attelage par le serveur, joueur qui arrive plus tard, sauvegarde | `BaseVehicle.canAttachTrailer`, `addPointConstraint`, `tryReconnectToTowedVehicle`, `save` @756-814 ; `VehicleManager.attachTowing` ; `VehicleTowingAttachPacket`, `VehicleTowingStatePacket` ; `GameServer.sendInitialWorldState` (appelé par `ConnectPacket.parse`) ; `ISVehicleTrailerUtils.lua:3-18` |
| Convoi : un seul maillage par modèle | `ProcessedAiScene.processAiScene`, `findMesh` |
| Convoi : format FBX, axes, échelle et côté gauche des modèles de véhicule | FBX vanilla étudiés dans Blender, rien copié (`dev/blender/calibrage.py`) : `models_X/vehicles/ModernCarWithDoors_Martin.fbx`, `Vehicles_PickUpVan.fbx`, `vehicle_livestocktrailer.fbx`, `vehicle_utilitytrailer.fbx`, `SportsCarWithDoors.fbx`, `ModernCarWithDoors.blend` ; leurs scripts `scripts/generated/vehicles/vehicle_car_modern_martin*.txt`, `vehicle_pickupvan_*.txt`, `vehicle_trailer*.txt` ; masques `textures/Vehicles/vehicle_carmodern_mask.png`, `vehicle_pickuptruck_mask.png` |
| Convoi : nom affiché | `ISVehicleMenu.getVehicleDisplayName` (`ISVehicleMenu.lua:866-868`), `ISVehicleMechanics.lua:1155` |
| Construction au chargement, marque par case | événement `LoadGridsquare` (`IsoChunk.doLoadGridsquare`) ; `IsoGridSquare.save` @577-608, `load` @1083-1105 |
| Caisse K-7 : « déjà donné » enregistré vite | `IsoObject.transmitModData` → `flagForHotSave` → `IsoChunkMap.updateInternal` @400-424, `ServerMap$ServerCell.update` @67-76 |
| ModData global enregistré seulement aux sauvegardes complètes | `GlobalModData.save` (`GameWindow.save` @417, `ServerMap.QueuedSaveAll` @146) |
| Graine du monde lue avant `OnInitGlobalModData` | `WorldGenParams` `getSeed`, `getSeedString` ; `IsoWorld.init` @1949, @1970-2018, @2863 |
| Tenue des soldats | `ArmyCamoGreen` (`media/clothing/clothing.xml:491`) ; `OutfitManager` ; `IsoGameCharacter.getBodyPartClothingDefense` |
| Un tir du Rayon tue, squelette, mort décidée par le serveur | `IsoGameCharacter.Hit` @115-125, `processHitDamage` @261, `IsoZombie.hitConsequences` @275 ; `IsoZombie.resetForReuse` ; `CombatManager.applyRangeHitLocationDamage` ; `DeadCharacterPacket.processClient` |
| Charges envoyées au joueur | `SyncHandWeaponFieldsPacket.setData` @196-212, `processClient` @197-256 |
| Lame : menu, touche, état envoyé, sons | `ISInventoryPaneContextMenu.lua:866-872` ; `PZAPI.ModOptions` ; `SyncItemActivatedPacket` ; `SyncItemModDataPacket` ; `FMODSoundEmitter.stopSound` |
| Son d'un joueur relayé aux voisins (crépitement en double, bourdonnement de la lame) | `CharacterSoundEmitter.playSound` → `FMODSoundEmitter.playSound` ; `PlaySoundPacket.processServer` |
| Infobulles du Rayon et de la Lame | `ISToolTipInv.render` (`ISUI/ISToolTipInv.lua:65` et `:105`) ; mise en page de `Farming/CFarmingSystem.lua` |
| Papiers : menu « Inspecter », fenêtre d'imprimé | `ISInventoryPaneContextMenu.doPrintMediaMenu` ; `ISReadABook.start`, `displayPrintMedia` ; `PZAPI.UI.PrintMedia` |
| Papiers dans le butin | `ProceduralDistributions.lua`, `Distributions.lua` (`PoliceDesk` : `forceForRooms="policestorage"`, l. 12140 ; `PawnShopGunsSpecial` : `forceForTiles`, l. 12583) ; préréglage `Sandbox/Apocalypse.lua` |
| Durée d'une journée des préréglages (1 h 30) | `Sandbox/Apocalypse.lua:8` (`DayLength = 4`, « 1 heure 30 minutes ») ; `SixMonthsLater.lua` : 1 h |
| Marque « Zone Juliette » sur la carte | `UIWorldMap:getAPIv3():getSymbolsAPIv2()`, `WorldMapTextSymbol` ; `Definitions/MapSymbolDefinitions.lua` |
| Objets du site posés et envoyés, caisses sans butin au hasard | `IsoObject.new` + `AddTileObject` + `transmitCompleteItemToClients` (`MOCampfire.lua`) ; `setExplored` (`ISMoveableSpriteProps.lua`) ; `ContainerButtonIcons.lua:75` |
| Droits du menu de debug | `Capability.UseBrushToolManager` (soucoupe), `Capability.AddItem` (Cœur, `ClientCommands.lua:354`) |
| Sauvegarde du monde sur un serveur | `ServerOptions` : `SaveWorldEveryMinutes`, 0 par défaut |
| Date de l'histoire : 4 juillet 1993 | radio du jeu « This thing began July 4th. Independence Day. » (`Translate/EN/RadioData.json:2889`) |
| Les 9 endroits | fichiers de carte `media/maps/Muldraugh, KY` (`.lotheader`, `.lotpack`, `worldmap-annotations.lua`, `streets.xml`) |
| Cellules de 256 × 256 cases en B42 (un mod de carte remplace des cellules entières) | `media/maps/Muldraugh, KY/map.info` (« Cell size is 256x256 »), noms des 4 065 `X_Y.lotheader` |
| Au plus 200 variables locales déclarées par fonction en mode debug (boucle `for i` = 4, `for k, v in` = 3 + 2) | `org.luaj.kahluafork.compiler.LexState.new_localvar`, `fornum`, `forlist` ; `FuncState.actvarline` (200 cases, indexé par `registerlocalvar`) |

### Documentation et outils de la communauté

| Source | Rôle pour ce mod |
|---|---|
| [Umbrella](https://github.com/PZ-Umbrella/Umbrella) (release « 42.22.2 ») | vérifier que chaque méthode et événement appelé existe (`library/java`, `events.lua`) |
| [pz-scripts-data](https://github.com/PZ-Wiki-Modding/pz-scripts-data) (copie locale 42.21.0) | clés des scripts d'objets (`blocks/item.yaml`), dont les papiers |

### Mods d'autres auteurs étudiés

Rien n'a été copié de ces mods.

| Mod (numéro Workshop) | Ce qui a servi |
|---|---|
| Functional Appliances 2, norby007 (3042138819, retiré du Workshop) | même méthode pour les propriétés d'une tuile créée en Lua (`OnInitWorld`, `OnLoadedTileDefinitions`) |
| [CommunityTilePack](https://steamcommunity.com/sharedfiles/filedetails/?id=3628736763) (3628736763) | exemple réel de `common/media/spriteModels.txt` |
| Mods de véhicules de KI5 : [M911](https://steamcommunity.com/sharedfiles/filedetails/?id=2618213077) (2618213077), [Trailers!](https://steamcommunity.com/sharedfiles/filedetails/?id=3330403100) (3330403100), [that DAMN Library](https://steamcommunity.com/sharedfiles/filedetails/?id=3171167894) (3171167894), [P19A](https://steamcommunity.com/sharedfiles/filedetails/?id=2566953935) (2566953935), [M998](https://steamcommunity.com/sharedfiles/filedetails/?id=2642541073) (2642541073) | lus seulement (rien exécuté, rien copié ; leurs pages demandent une permission) pour comprendre l'organisation d'un camion à remorque en B42 : essieux entiers dessinés sur une roue physique, roues physiques en quinconce, semi-remorque attelée à la sellette, boîtes de collision ; le convoi de la 0.2.0 (modèles, textures, scripts, code) est entièrement à nous et ne dépend d'aucun d'eux |

### Outils

| Outil | Rôle |
|---|---|
| `dev/test_*.lua` (Lua 5.5), `luac -p` | bancs d'essai hors jeu avec mutations ; syntaxe de tout le Lua |
| `dev/jdis.py` | lire le code du jeu (jar) sans décompilateur (copie de celui de Retro Ray Gun) |
| `dev/kahlua_limits.py` (avec `luac` 5.5) | limite de 200 variables locales par fonction de Kahlua en mode debug |
| `dev/cartes/mods_de_carte.py` | chevauchement des cellules des mods de carte connus avec les 9 endroits |
| `dev/pz_tiles.py` | contrôler les tuiles du jeu utilisées par le site |
| `dev/soucoupe/refaire.py`, `make_saucer.py`, `make_camion.py`, `demi_b.py` | soucoupe et camion : modèles, textures, découpe, contrôles |
| [Blender](https://www.blender.org/) 5.3.0 (logiciel libre, GPL ; lancé sans fenêtre : `blender -b --factory-startup`) | modèles 3D du convoi : modélisation par script, dépliage des uv, cuisson Cycles (occlusion ambiante, usure des arêtes), export FBX, rendus à la caméra du jeu |
| `dev/blender/convoi.py`, `convoi_tracteur.py`, `convoi_remorque.py`, `convoi_commun.py`, `convoi_mesures.py`, `rendus.py`, `lecture_modeles.py`, `calibrage.py` | convoi : modèles léger et détaillé, cuisson, peinture « esprit du jeu », masque et feux, export FBX, `.blend`, rendus avec le pick-up vanilla pour l'échelle (rendu seulement), contrôle de `KV_Convoy.txt`, calibrage de l'export sur les FBX vanilla |
| `dev/convoi/faire.py`, `convoi_b.py`, `vkit.py`, `vparts.py`, `scene_v.py`, `rendu_rgba.py`, `fbx_txt.py` | convoi : le prototype Python du design B (histoire ; sert à la planche avant/après) |
| `dev/coeur/fabrique_coeur.py` | le Cœur (modèle, texture, icône, image 2D, sons) |
| `docs/outils/visuels/`, `docs/outils/lame/assets_lame.py` | Rayon, charge, papiers ; la Lame |
| `docs/outils/readme/images_readme.py`, `plan_site_dump.lua`, `site_map.py` | images du README, affiche, icône, aperçu ; plans S/M/L ; carte des 9 endroits |
| `pz_where.py`, `loot_chance.py` (skill pz-mod-docs) | pièces de la carte qui tirent chaque liste de butin ; chance exacte par meuble |
| `pz_map.py` (skill pz-mod-docs) | cartes du README, dessinées à partir des fichiers de carte du jeu (`worldmap.xml`, `streets.xml`, `forest.pyramid.zip`) |
| `render_x.py`, `png_tools.py`, `pz_style.py`, `anim_check.swift` (skill pz-mod-docs) | rendus 3D, icônes agrandies, planches, contrôle de l'esprit graphique du jeu, contrôle de l'animation |
| `check_readme.py` (skill pz-mod-docs) | contrôle de ce README |
| [`find_sites.py`](https://github.com/fb1cc8d3/KnoxVisitor-RayGun/blob/v0.3.0/dev/find_sites.py) (Retro Ray Gun 0.3.0) et `make_assets.py` (dépôt [KnoxVisitor-RayGun](https://github.com/fb1cc8d3/KnoxVisitor-RayGun)) ; `make_assets.py` ([KnoxVisitor-RaySaber](https://github.com/fb1cc8d3/KnoxVisitor-RaySaber)) (dépôts privés) | choix des 9 endroits ; sons du Rayon ; sons de la Lame |

### Recherches

Les preuves publiées sont dans [docs/soucoupe.md](docs/soucoupe.md) (soucoupe et camion en modèles de sprite),
[docs/coeur.md](docs/coeur.md) (le Cœur, sa tuile, le feu) et [docs/convoi.md](docs/convoi.md) (le convoi qui roule,
l'attelage, le multijoueur, les modèles Blender, le calibrage de l'export FBX, la fiche du modèle). Les mods de carte qui recouvrent un endroit du site (pages et commentaires du Workshop, API publique de Steam, 01/12/2026) : [docs/mods_de_carte.md](docs/mods_de_carte.md). Le cahier des charges de la version :
[docs/plan_0.1.md](docs/plan_0.1.md).

### Tests en jeu

Fichier lu après les essais du 30/11/2026 et du 01/12/2026 : `~/Zomboid/console.txt` (jeu 42.22.2, lignes
`[KnoxVisitor] saucer:`, erreur de chargement de `KV_SitePlan.lua`). État de chaque essai : [CHANGELOG.md](CHANGELOG.md).

### Droits

© 2026 fb1cc8d3. Tous droits réservés (dépôt privé). Rien n'est repris d'une marque, d'un film ou d'un jeu.
Thanks to The Indie Stone for creating Project Zomboid (https://projectzomboid.com/), which made this possible.
Project Zomboid est un jeu de The Indie Stone ; ce mod n'est pas officiel.
