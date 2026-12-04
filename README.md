# Knox Visitor — mod Project Zomboid (Build 42)

<img src="docs/images/affiche.png" width="320" alt="Knox Visitor : la soucoupe cassée sous une bâche, dans un cratère">

Le 4 juillet 1993 au soir, le jour où l'épidémie commence, une soucoupe tombe sur un poste de l'armée, quelque part
dans le comté de Knox, et se casse en deux. Le soir même, les morts se relèvent. L'armée boucle la « Zone Juliette »,
parle d'une pluie de météores et tente d'emporter l'épave. L'épave n'est jamais partie.

Ce mod ajoute **le site du crash** (un seul par monde, gardé par beaucoup de zombies en tenue), **la soucoupe cassée
en 3D**, **le convoi de l'armée** qui emportait l'autre moitié (un tracteur et une remorque qui se conduisent),
**sept papiers à lire** qui racontent l'histoire, et les trois objets des visiteurs : **le Rayon, la Lame et le Cœur
du Visiteur**.

Version **0.5.1** (contient la 0.5.0, la 0.4.1, la 0.4.0, la 0.1.1, la 0.1.2, la 0.1.3, la 0.2.0, la 0.2.1 et la 0.3.0) · jeu 42.22 et plus (écrit pour 42.22.2) · solo et
multijoueur (écrit pour les deux ; en jeu, la 0.2.0 a été essayée en solo le 02/12/2026 : site L, convoi attelé, soucoupe
et convoi validés par le joueur ; le multijoueur n'a pas encore été essayé : voir [Essais en jeu](#essais-en-jeu)). Les modèles 3D
du convoi et de la soucoupe sont faits dans **Blender** (convoi en FBX réglés sur les véhicules du jeu ; soucoupe découpée
en morceaux par case). La 0.2.1 ajoute l'évitement des endroits pris par un mod de carte et la petite cage de la remorque ⏳ ; la 0.3.0, le
pilote de l'armée près du site, avec un parachute de Knox Parachute ⏳. La 0.5.0 : le cahier de
l'opérateur radio et la balise de détresse du copilote, sur 243,0 MHz ⏳. La 0.5.1 corrige (relecture complète et audit du
multijoueur) et ajoute l'option « Rayon du Visiteur : un tir tue un zombie », activée par défaut.
Identifiants : Mod ID `KnoxVisitor` · Workshop ID : pas encore publié.
L'état des tests en jeu de chaque version est dans [CHANGELOG.md](CHANGELOG.md).

## Aperçu

| | Objet | Ce que c'est |
|---|---|---|
| <img src="docs/images/icone_rayon.png" width="64" alt="Rayon du Visiteur"> | **Rayon du Visiteur** (`KnoxVisitor.VisitorRay`) | Le pistolet des visiteurs. Un tir qui porte tue un zombie (option) et laisse un squelette. 6 charges qui reviennent seules. |
| <img src="docs/images/icone_lame.png" width="64" alt="Lame du Visiteur"> | **Lame du Visiteur** (`KnoxVisitor.VisitorBlade`) | Une poignée qui s'allume en lame. Allumée, un coup tue un zombie. La charge revient seule. |
| <img src="docs/images/icone_coeur.png" width="64" alt="Cœur du Visiteur"> | **Cœur du Visiteur** (`KnoxVisitor.VisitorCore`) | Une source d'énergie à brancher comme un générateur : sans fin, sans essence, sans fumée. Un seul par monde. |
| <img src="docs/images/icone_rapport_juliette.png" width="64" alt="Rapport de l'armée : Zone Juliette"> | **Sept papiers de l'histoire** | À lire. Le rapport de l'armée marque le site du crash sur votre carte. Liste dans [Les papiers](#les-papiers). |

Les trois objets attendent dans la caisse « pièces à conviction K-7 », au site du crash. Rien ne se fabrique.

<img src="docs/images/rendu_convoi.png" width="640" alt="Le convoi de l'armée : tracteur 6x6 et remorque surbaissée avec la moitié B de la soucoupe, à côté du pick-up camouflé du jeu">

*0.2.0 : le convoi du poste d'écoute, le tracteur M-994 et la remorque surbaissée M-377 avec la moitié B, à côté du
pick-up camouflé du jeu pour l'échelle. 0.4.0 : la moitié B de la remorque en métal terni et sali par la route, et la
tôle larmée un peu assombrie (elle paraissait blanche en jeu). 0.5.0 : le tracteur refait (version B « Peinture
d'époque », camouflage trois tons de l'armée de 1993) et la remorque repeinte comme lui. Rendu Blender des modèles du mod à la caméra du jeu, pas
une capture du jeu. Voir [Le convoi de l'armée](#le-convoi-de-larmée).*

<img src="docs/images/rendu_cratere.png" width="640" alt="La moitié A de la soucoupe cassée, sa structure à nu, une bâche sur un bout, dans un cratère">

*Le cratère du site L : la grande moitié de la soucoupe, cassée net, la structure à nu (membrures, bobines, câbles),
le dôme brisé, une bâche de l'armée tenue par des piquets sur un bout seulement, et les débris vers la glissade ; la
moitié B est sur la remorque du convoi (personnage du jeu de 1,78 m pour l'échelle). 0.2.0 : rendu Blender des modèles
du mod à la caméra du jeu, pas une capture du jeu.*

<details><summary>Plus d'images</summary>

<img src="docs/images/rendu_soucoupe.png" width="480" alt="Les deux moitiés de la soucoupe cassée, dans le cratère">

*Sites S et M : les deux moitiés et les débris restent au cratère (rendu Blender).*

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

Dans les années 50, les revues pulp et la télé pour enfants promettaient des pistolets à rayons, des sabres à rayons et l'énergie sans fin. Des bricoleurs en ont monté des copies qui marchent à moitié. Le 4 juillet 1993 au soir, quelque chose est tombé dans le comté de Knox avec les vrais. La série compte **cinq mods** ; chacun marche seul.

**Knox Visitor est le centre de la série** : les vrais objets, faits par les visiteurs, sont ici, au site du crash : ils
ne s'usent pas et se rechargent seuls. Les copies humaines n'ont pas été faites d'après eux : des bricoleurs les ont
montées d'après les mêmes promesses des années 50, bien avant le 4 juillet 1993. Elles demandent des cellules et
s'usent.

| La promesse des années 50 | Le vrai objet, fait par les visiteurs (Knox Visitor) | La version humaine | Mod (dépôt) | Comment l'obtenir |
|---|---|---|---|---|
| le pistolet à rayons (revue pulp de 1954, télé pour enfants) | **Rayon du Visiteur** | **Pistolet à rayons rétro**, à l'émail rouge passé | **Knox Retro Ray Gun** ([fb1cc8d3/KnoxVisitor-RayGun](https://github.com/fb1cc8d3/KnoxVisitor-RayGun)) | à trouver ou à fabriquer ; marche avec des cellules d'énergie fabriquées avec une pile ou une batterie de voiture |
| le sabre à rayons (couvertures pulp) | **Lame du Visiteur** | **Sabre à rayons**, à lame blanc chaud | **Knox Ray Saber** ([fb1cc8d3/KnoxVisitor-RaySaber](https://github.com/fb1cc8d3/KnoxVisitor-RaySaber)) | à trouver ou à fabriquer ; marche avec une cellule rechargée sur le chargeur de batterie du jeu |
| l'énergie sans fin (revue de bricolage) | **Cœur du Visiteur**, un seul par monde | **Générateur à rayons**, rouge et chrome | **Knox Ray Generator** ([fb1cc8d3/KnoxVisitor-RayGenerator](https://github.com/fb1cc8d3/KnoxVisitor-RayGenerator)) | à fabriquer (recette apprise dans une revue rare, ou d'office à Électricité 8) ; marche avec des cellules à rayons |
| — | — | **Parachute** | **Knox Parachute** ([fb1cc8d3/KnoxParachute](https://github.com/fb1cc8d3/KnoxParachute)) | à coudre, ou à trouver dans les surplus de l'armée |

Dans la liste des mods du jeu, les trois copies s'appellent « Knox Retro Ray Gun », « Knox Ray Saber » et « Knox Ray Generator » (depuis le 01/12/2026, pour coller à la série). Leurs Mod ID ne changent pas.

**Chaque mod marche seul** : aucun n'a besoin d'un autre. En installer plusieurs ajoute des liens :
- **la caisse « pièces à conviction K-7 »** du site du crash donne un Rayon et une Lame du Visiteur **par compte** en
  multijoueur, directement dans l'inventaire (un de chaque par monde en solo), et **un seul Cœur par monde** ; elle
  donne aussi des cellules pour les autres mods de la série installés : 3 à 5 cellules d'énergie de Knox Retro Ray Gun
  (`RetroRayGun.EnergyCell`), 1 à 2 cellules de Knox Ray Saber (`PlasmaSaber.SaberCell` : le mod a changé de nom, pas
  ses objets), 1 à 2 cellules à rayons de Knox Ray Generator (`RayGenerator.RayCell`) ;
- **Knox Ray Generator accepte les cellules d'énergie de Knox Retro Ray Gun**, une cellule chacune (option de Knox Ray
  Generator `RayGunCells`, activée par défaut) ; il **refuse la cellule de Knox Ray Saber**, qui se recharge sur le
  chargeur de batterie du jeu : Knox Ray Generator peut alimenter le chargeur, et l'accepter en ferait un générateur
  sans fin ;
- **les papiers de l'histoire**, dans Knox Visitor, racontent la promesse des années 50 et ses versions humaines : la
  revue de 1954 qui apprend à monter un pistolet à rayons, le jouet rouge « de l'armée » laissé chez un prêteur sur
  gages, les projecteurs XM-58 de l'armée, « copies de l'objet 57-E » ;
- **avec Knox Parachute** (0.3.0) : un zombie pilote de l'armée traîne près du site du crash, et son
  cadavre porte un parachute plié, prêt à servir (voir [Le pilote](#le-pilote-avec-knox-parachute)).

Retro Ray Gun 0.3.0 contenait lui-même le crash de la soucoupe. Depuis Knox Retro Ray Gun 0.4.0 (sortie le
01/12/2026), le crash est dans Knox Visitor et Knox Retro Ray Gun garde seulement le pistolet rouge (voir
[Compatibilité](#compatibilité)).

## Installer

1. Copier le contenu de `mod/` dans `~/Zomboid/Workshop/KnoxVisitor/` (ou faire un lien symbolique vers `mod/`).
   Pas encore sur le Workshop.
2. Menu principal > Mods : cocher **Knox Visitor**. Pour une partie existante : Charger > choisir la partie >
   « Choisir les mods ». Le mod peut s'ajouter à une partie commencée.
3. Dépendances : aucune. Ordre de chargement : aucun. Va bien avec Knox Retro Ray Gun, Knox Ray Saber et Knox Ray
   Generator, sans les demander.

## Comment l'obtenir

Il n'y a **ni recette ni butin au hasard** pour le Rayon, la Lame et le Cœur : ils sont **au site du crash**, dans la
caisse « pièces à conviction K-7 ». Le chemin du joueur :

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
- **Une piste de terre de 3 cases** relie la route la plus proche à l'entrée du site : une voiture y passe, et un
  couloir libre la prolonge jusqu'au cratère. Ses bords sont ceux des chemins de terre de la carte (0.4.0) ⏳ : là où
  elle coupe l'herbe en diagonale, des lignes droites, plus de dents en escalier.
- **Un barrage de police à l'entrée de la piste** (0.4.0, version C « Contrôle mixte police-armée », choisie par le
  joueur) ⏳ : là où la piste quitte la route, pour empêcher les curieux de venir voir. Sur la bouche de la piste, une
  ligne de **cônes** (petits cônes sur la piste, cônes hauts sur les bas-côtés) ; sur les bas-côtés seulement, des
  **murets de sacs de sable** et des **barrières de chantier** tournées vers la route ; garés le long de la piste,
  l'avant vers la route, **la voiture de la police d'État du Kentucky** (« Chevalier Nyala de patrouilleurs », celle du
  jeu) et un **pick-up camouflé de l'armée**, tous deux **sans clé** ; **2 policiers** (tenue de la police d'État du jeu)
  et **2 soldats** zombies. **Rien sur la route elle-même**, et les 5 cases de la piste restent ouvertes (des cônes
  seulement, qu'un véhicule renverse) : **le convoi de l'armée peut sortir**. Le barrage tourne avec la piste, aux
  9 endroits et dans les 3 tailles ; là où le raccord est à l'étroit, ce qui ne tient pas est laissé de côté (à A en L,
  le poste d'écoute et son convoi vont jusqu'au bord de la route : pas de véhicules ni de 4e zombie au barrage ; à I en
  S, la piste tourne tout de suite : pas de pick-up). Avec l'option « Zombies du site » à 0, pas de zombie au barrage.
  **Un monde dont le site a commencé avant la 0.4.0 n'a pas de barrage** (voir [Limites connues](#limites-connues)).
- **Trois tailles** (option de partie, **L par défaut**) :

| Taille | Cases | Zombies (défaut) | Ce qu'on y trouve |
|---|---|---|---|
| **S** « le cordon » | 27 × 27 | 40 | la soucoupe entière (les deux moitiés) et les débris, 3 tentes, grillage de chantier, nids de sacs de sable, une guérite à l'entrée, caisses, projecteurs éteints, 2 véhicules de l'armée |
| **M** « le camp de crise » | 37 × 37 | 80 | en plus : un mirador métallique près du cratère, l'ambulance du jeu (0.4.0, sans clé), une tente de décontamination, une aire pour hélicoptère |
| **L** « le camp de campagne » | 51 × 51 | 120 + 60 au poste | en plus : un barbelé sur piquets autour du cratère, coin repas, deux cabines de WC, point de carburant ; au cratère, la grande moitié et les débris ; à côté, **le poste d'écoute de l'armée** |

- **Le poste d'écoute** (taille L seulement) : grillage haut et portail, salle radio en panneaux militaires olive avec
  un toit plat, paraboles, tentes, parc à véhicules, et la caisse **J-07** de la salle radio. Au bord de
  la piste, sur le bas-côté, hors du couloir et de la porte du camp, **le convoi de l'armée** emporte **l'autre moitié**
  de la soucoupe : un tracteur et une remorque surbaissée, attelés, que l'on peut conduire (voir
  [Le convoi de l'armée](#le-convoi-de-larmée)). Dans un monde commencé en 0.1.0, c'est le camion statique de la 0.1.0.
- **Les zombies** : une zone militaire très gardée, donc **pas de civils**, et **tous les types de militaires** (0.4.0,
  demandes du joueur) : 63 % d'armée, 37 % de combinaisons de protection, soit

  | Tenue | Part | Où |
  |---|---|---|
  | soldats dans la **tenue militaire de base du jeu** (casque ou chapeau de brousse 6 fois sur 10) ; en M et L, quelques officiers | 63 % | partout |
  | **combinaison NBC de l'armée**, kaki-olive | 22 % | autour du cratère, là où travaillaient les scientifiques et les médecins |
  | combinaison jaune du jeu | 15 % | au plus près de la soucoupe |

  0.4.1 : les soldats en casque et gilet toujours, et ceux en masque à gaz, de la 0.4.0 laissaient des zombies en
  sous-vêtements ; à la demande du joueur, les soldats portent maintenant la tenue de base du jeu.
  Au poste : presque tous des soldats, des opérateurs radio, des officiers, 2 tireurs en tenue de camouflage ghillie, et
  3 combinaisons (2 kaki, 1 jaune) près de la moitié B. Sur les cadavres : le casque, ou la
  **« Combinaison NBC de l'armée »**, un vêtement du mod, copie de la combinaison du jeu (mêmes protections, bouteille
  d'oxygène comprise) ⏳. **Les zombies de la région** qui naissent ou passent sur le site (et 8 cases
  autour) sont habillés par le jeu, eux aussi, avec les mêmes trois tenues aux mêmes parts : une zone militaire à nous,
  « KV_Site », posée sur le site (0.4.0) ⏳. Seuls ceux qui ont déjà été vus ailleurs gardent leur tenue (un civil qui
  vous suit depuis Rosewood reste un civil). **Plus de zombies nus** (0.4.0) ⏳ : nos zombies sont habillés avant que le
  jeu les note dans sa réserve, et ceux qui naissent sans vêtements sont rhabillés quelques instants plus tard.
- **Les véhicules de l'armée** du site (pick-up et camionnette camouflés, « Chevalier D6 » et « Dash Bulldriver »)
  n'ont **pas de clé** : il faut **faire les fils** (Électricité 1 et Mécanique 2, ou le trait Cambrioleur) ⏳. Depuis
  la 0.4.0, plus d'épave brûlée ni de dortoir brûlé : le site est une zone militaire en ordre.
- **La soucoupe** (et le camion statique des mondes de la 0.1.0) bloque le passage comme un mur ; la masse ne la casse
  pas. Le convoi, lui, est un vrai véhicule.

<img src="docs/images/plan_site_l.png" width="760" alt="Plan vu de dessus du site L et du poste d'écoute">

*Plan L « le camp de campagne » (51 × 51 cases), avec la guérite et le mirador, et le poste d'écoute avec la place
du convoi : 120 + 60 zombies (soldats en tenue de l'armée, officiers, combinaisons kaki et jaunes, pas de civils).
Vu de dessus, entrée au sud ; en jeu, le plan tourne avec la piste. Places calculées par le code du mod de la 0.5.0
(`KV_SitePlan.lua`, `docs/outils/readme/plan_site_dump.lua`), zombies compris.*

<details><summary>Plans S et M</summary>

<img src="docs/images/plan_site_s.png" width="640" alt="Plan vu de dessus du site S">

*Plan S « le cordon » (27 × 27 cases), 40 zombies (code de la 0.5.0).*

<img src="docs/images/plan_site_m.png" width="700" alt="Plan vu de dessus du site M">

*Plan M « le camp de crise » (37 × 37 cases), 80 zombies (code de la 0.5.0).*
</details>

**Le camp, version B « Grillage de Louisville »** (0.1.2, choisie par le joueur le 01/12/2026 après les vidéos du
premier essai en jeu ; modèle : le camp de l'armée du barrage de la Dixie Highway, à l'entrée sud de Louisville, sur la
carte du jeu) :

- **Le cordon** est un grillage de chantier gris à concertina, sans trou ; on ne l'escalade pas. Sur la face de
  l'entrée, un muret de sacs de sable court une rangée derrière, avec un gabion toutes les 3 cases, comme à Louisville ;
  un gabion à chaque coin.
- **L'entrée est une porte de chantier grande ouverte** : 7 cases de large, dans l'axe de la piste, les battants
  rabattus le long du grillage, dehors. Un tracteur avec sa remorque surbaissée et la moitié de la soucoupe (environ
  3,5 cases de large) y passe. Les nids de sacs, les gabions, les cônes et les panneaux restent **de part et d'autre**,
  jamais dans le passage ; il n'y a pas de chicane.
- **Un couloir libre** d'au moins 5 cases va de la piste jusqu'au cratère, à travers la porte : rien dedans (ni tente,
  ni caisse, ni projecteur, ni clôture, ni véhicule). Des **ornières de terre** aux bords irréguliers, avec de la
  boue, montrent que de gros véhicules sont venus jusqu'au cratère. En L, le barbelé autour du cratère s'ouvre aussi
  sur 7 cases, dans l'axe. Le convoi du poste (le tracteur et sa remorque, 0.2.0) est garé dehors, au bord de la
  piste, sans toucher ni la porte ni le couloir : il peut refaire le trajet jusqu'au cratère.
- **Ce qui faisait faux** dans la 0.1.1 est corrigé : chaque clôture a ses poteaux, ses coins et ses bouts ; les sacs
  de sable font des murets et des nids, plus des tas ; les panneaux sont accrochés au grillage, du bon côté ; plus de
  blocs de béton ni de cônes seuls ; les WC sont dans des cabines bleues ; tables et chaises pliantes au coin repas ;
  la radio est **sur** sa table ; un peu de désordre (déchets, cartons, palettes, pneus) contre les tentes, les caisses
  et les véhicules ; caisses grises usées et fûts vert foncé ; plus de zombie coincé dans un véhicule.

<img src="docs/images/zone_entree.png" width="760" alt="La porte du camp grande ouverte et le couloir en ornières jusqu'au cratère">

*La porte grande ouverte du site L à l'endroit I (entrée au nord, en haut à droite) et le couloir en ornières jusqu'au
cratère, posés par le code du mod avec les tuiles du jeu. Les véhicules, le camion du poste (à la place du convoi de la
0.2.0) et la soucoupe (des modèles 3D) sont dessinés en volumes simples ; sans la lumière du jeu.*

<details><summary>Tout le camp</summary>

<img src="docs/images/zone_camp.png" width="760" alt="Tout le camp du crash et le poste d'écoute, vus de loin">

*Le camp entier, avec la guérite et le mirador, et le poste d'écoute (site L, endroit I), réduit 4 fois.*
</details>

**La guérite et le mirador, version A « Barrage de Louisville »** (0.1.3, choisie par le joueur le 02/12/2026 parmi
trois ; modèle : la guérite et le mirador du même barrage de Louisville, sur la carte du jeu) :

- **La guérite** (S, M et L) : un préfabriqué gris à toit plat de tôle verte, à l'entrée du camp, **à côté du couloir du
  convoi, jamais dedans**. Sa porte (un encadrement sans porte) donne sur le couloir, du côté de la porte du camp ;
  trois fenêtres grillagées, une lampe éteinte au-dessus de la porte. Dedans : une table pliante avec la radio de
  l'armée, une chaise, un casier vide. Elle prend la place d'un des deux nids de sacs de l'entrée ; son projecteur est
  contre la guérite. Quand on entre, le jeu cache le toit.
- **Le mirador** (M et L) : le mirador métallique du barrage de Louisville, recopié case par case, près de l'anneau du
  cratère : des pieds en cadre métallique, **deux volées d'escalier**, une coursive en caillebotis, la **cabine** au
  2e étage (écrans, comptoirs, radio, casier) et un toit plat au 3e. On y monte par l'escalier ⏳ ; de là-haut, on voit
  par-dessus les clôtures, les tentes et les véhicules du camp (la vue ne porte pas plus loin : elle ne dépend pas de
  l'étage dans le jeu). S n'a pas de mirador : son camp n'a pas la place.
- Le couloir du convoi (5 cases) et la porte de 7 cases restent libres ; en L, le pick-up du parc a reculé d'une case.
  **Avec le convoi qui roule** (0.2.0), la guérite et le mirador sont dans le camp et le convoi est garé dehors : au
  moins 3 cases libres entre eux et sa place, quelle que soit la rotation du site, poste en miroir ou non ; leurs
  zombies ne naissent pas contre lui.

<img src="docs/images/zone_batiments.png" width="760" alt="L'entrée du camp avec la guérite grise et le mirador métallique, puis la guérite, le mirador et sa cabine de près">

*L'entrée du site L à l'endroit I avec la guérite et le mirador (réduit 2 fois), puis, au zoom 100 % : la guérite, le
mirador, et le joueur dans la cabine (le jeu cache le toit). Posés par le code du mod avec les tuiles du jeu ; véhicules,
camion et soucoupe en volumes simples ; sans la lumière du jeu.*

**Le cratère, l'aire et la baraque radio** (0.1.2, choisis par le joueur le 01/12/2026 après le premier essai en jeu) :

- **Le cratère « terre retournée »** : la soucoupe a labouré le sol. Une forme irrégulière (ni disque ni losange), de
  la terre retournée avec des mottes d'argile, un bourrelet d'argile projetée surtout devant, un petit cœur brûlé
  presque caché sous la soucoupe, un sillon qui ondule et s'amincit, des cailloux et des branches. Les bords se fondent
  dans l'herbe ; plus de dalle noire ni de dents noires. La forme est la même à chaque chargement et chez chaque joueur.
- **L'aire « plaques d'atterrissage »** (M et L) : une grille d'acier rouillée posée sur de la terre, un anneau de terre
  éclaboussée autour, les coins coupés en biais dans l'herbe, des taches de boue et d'huile. Plus de carré de gravier
  blanc.
- **La baraque radio « panneaux militaires olive »** (L) : les murs de la grande tente militaire du jeu, et un **toit
  plat** sali de suie. Quand on entre, le jeu cache le toit tout seul, comme pour une maison construite par un joueur.

<img src="docs/images/zone_cratere.png" width="640" alt="Le cratère en terre retournée, vu comme dans le jeu">

*Le cratère du site L à l'endroit I, posé par le code du mod avec les tuiles du jeu, vu à la caméra du jeu. Sans la
lumière du jeu et sans la soucoupe 3D (elle couvre le cœur brûlé).*

<details><summary>L'aire et la baraque radio</summary>

<img src="docs/images/zone_aire.png" width="560" alt="L'aire pour hélicoptère : grille rouillée sur de la terre">

*L'aire pour hélicoptère : la grille rouillée du jeu (`industry_01_38`) accrochée sur la terre.*

<img src="docs/images/zone_baraque.png" width="700" alt="La baraque radio en panneaux olive, avec son toit, puis vue de l'intérieur">

*La baraque radio vue du dehors, avec son toit plat ; à droite, le joueur est dedans et le jeu cache le toit.*
</details>

### La caisse « pièces à conviction K-7 »

Quand un joueur arrive **à 3 cases de la caisse** (au même étage), le serveur lui donne les objets du Visiteur :

| Objet | Combien | Où il arrive |
|---|---|---|
| **Rayon du Visiteur** | un **par compte** en multijoueur ; un par monde en solo | multijoueur : **directement dans l'inventaire**, avec le message « Vous trouvez le Rayon du Visiteur dans la caisse K-7 » ; solo : dans la caisse |
| **Lame du Visiteur** | un par compte en multijoueur ; un par monde en solo | pareil (« Vous trouvez la Lame du Visiteur dans la caisse K-7 ») |
| **Cœur du Visiteur** | **un seul par monde**, même sur un serveur | dans la caisse : le premier qui le prend le garde (voulu) |
| **Carnet de bord miniature**, **Badge « Bonjour, je m'appelle »** | un de chaque | dans la caisse, dès sa pose |
| Cellules des autres mods de la série | 3 à 5, 1 à 2, 1 à 2 | dans la caisse, seulement si le mod est installé (voir [La série](#la-série-knox-visitor)) |

On ne reçoit pas un deuxième Rayon ou une deuxième Lame, même après un arrêt brutal : ce qui est donné est noté deux
fois, dans les données du site et dans la caisse elle-même.

**Les autres caisses du site** : matériel ordinaire de l'armée (masque à gaz et filtres, pansements, corde,
barbelés, ruban adhésif, piles, eau, conserves, lampe torche) ; **tente médicale** : 2 pansements, des lingettes
alcoolisées, une aiguille de suture, des gants chirurgicaux ; **caisse J-07** du poste (L) : la **Note de l'armée du
6 juillet 1993**, le **Cahier de l'opérateur radio** (0.5.0), 2 piles et une lampe torche ; **casiers du poste** (L) : 2 pansements et une bouteille d'eau.

### Les papiers dans le butin

<img src="docs/images/ou_trouver.png" width="640" alt="Carte du comté : où trouver les papiers de l'histoire, par type de lieu">

| Papier | Où chercher (meuble) | Villes et lieux | Chance |
|---|---|---|---|
| **Rapport de l'armée : Zone Juliette** (`KnoxVisitor.JulietReport`) : **il mène au site** | comptoirs des réserves de l'armée et des salles de contrôle ; casiers des tentes de l'armée ; bureaux des commissariats | surtout le camp de Knox (Knox Boundary Camp, au nord-est de Valley Station) ; réserves près de Brandenburg et d'Echo Creek ; salles de contrôle sur Station Road, au sud-ouest de Riverside et au sud-ouest de Rosewood ; commissariats de Louisville, Riverside, Rosewood, Brandenburg, Fallas Lake, Irvington, Muldraugh, West Point, et le poste de police de l'aéroport de Louisville | ≈ 3,6 % par comptoir ; ≈ 1,2 % par casier de tente ; ≈ 0,6 % par bureau |
| **Note de l'armée du 6 juillet 1993** (`KnoxVisitor.ArmyMemo`) | comptoirs des réserves de l'armée et des salles de contrôle ; casiers militaires des réserves ; casiers des tentes | mêmes lieux de l'armée ; **toujours une** dans la caisse J-07 du poste d'écoute (site L) | ≈ 2,4 % par comptoir ; ≈ 1,2 % par casier militaire ; ≈ 0,7 % par casier de tente |
| **Programme télé du 14 mars 1954** (`KnoxVisitor.TVListing1954`) | comptoirs des cinémas et de leur snack ; vitrines, présentoirs et réserve des magasins de BD ; 1re vitrine des prêteurs sur gages | cinémas : Louisville, March Ridge, Riverside, Crossroads Mall (sud de Valley Station), snack du ciné-parc de Rosewood ; magasins de BD : Louisville (7e étage), Muldraugh (Perrine St), West Point (6th St), au sud-ouest d'Irvington | ≈ 2,4 % par comptoir de snack et pour le 1er comptoir d'un cinéma (puis ≈ 0,4 %) ; ≈ 1,2 % par vitrine de BD ; ≈ 0,5 à 1 % par présentoir ; ≈ 0,6 % pour la 1re vitrine d'un prêteur |
| **Reçu de prêteur sur gages (1984)** (`KnoxVisitor.PawnTicket`) | casiers à armes du bureau du prêteur de Louisville ; étagères des prêteurs | le bureau : Louisville, Scholars Lane (le seul de la carte) ; prêteurs de Louisville, Rosewood, Brandenburg, Muldraugh | **≈ 4,7 % par casier à armes du bureau** ; ≈ 0,2 % par étagère |
| **Carnet de bord miniature** (`KnoxVisitor.VisitorJournal`) | seulement dans la caisse K-7 (**toujours un**) ; plus dans les laboratoires depuis la 0.1.3 | — | — |
| **Badge « Bonjour, je m'appelle »** (`KnoxVisitor.NameBadge`) | seulement dans la caisse K-7 | — | — |
| **Cahier de l'opérateur radio** (`KnoxVisitor.RadioLog`, 0.5.0) | seulement dans la caisse J-07 de la salle radio du poste d'écoute (**toujours un**, taille L ; seulement sur un poste construit avec la 0.5.0 ou plus : la caisse J-07 d'un poste déjà construit ne change pas) | — | — |

La chance est celle qu'**un** meuble de ce type contienne le papier quand on le fouille, avec le préréglage
*Apocalypse* (rareté « Littérature » 0,6) et l'option du mod à 1 ; chaque meuble fait plusieurs tirages. L'option
« Papiers de l'histoire dans le butin » (0 à 5) multiplie à peu près ces chances ; 0 = jamais. Elle ne change que les
meubles pas encore fouillés, et jamais les caisses du site. Le reste (étagères simples des magasins de BD, greniers,
placards, salons) : ≤ 0,05 % par meuble, ou jamais.

<details><summary>Adresses (plans, rues, coordonnées)</summary>

<img src="docs/images/ou_trouver_camp_knox.png" width="480" alt="Plan : camp de Knox et salle de contrôle de Station Road">

<img src="docs/images/ou_trouver_louisville.png" width="720" alt="Plan : centre de Louisville, prêteurs, magasin de BD, cinéma, commissariat">

<img src="docs/images/ou_trouver_muldraugh.png" width="480" alt="Plan : Muldraugh, commissariat, prêteur et magasin de BD">

<img src="docs/images/ou_trouver_west_point.png" width="480" alt="Plan : West Point, commissariat et magasin de BD">

<img src="docs/images/ou_trouver_rosewood.png" width="720" alt="Plan : Rosewood, commissariats, prêteurs et snack du ciné-parc">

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

### La balise du copilote (243,0 MHz, 0.5.0)

⏳ Pas encore essayé en jeu. Quelque part dans les bois (ou, à défaut, dans l'herbe), à **250 à 500 cases du site du crash**, la **balise de
détresse** du copilote de WHIPPOORWILL 2 bipe sur **243,0 MHz**. Le cahier de l'opérateur radio l'entend déjà le
5 juillet. Pour la trouver :

1. **Une radio qui va jusqu'à 243,0 MHz**, allumée (avec une pile) :

   | Radio du jeu | Plage | 243,0 MHz |
   |---|---|---|
   | Talkie-Walkie Premium Technologies (`WalkieTalkie3`) | 25 à 300 MHz | oui |
   | Talkie-Walkie tactique (`WalkieTalkie4`) | 10 à 500 MHz | oui |
   | Talkie-Walkie de l'Armée américaine (`WalkieTalkie5`) | 0,2 à 1 000 MHz | oui |
   | Poste radio nomade de l'Armée américaine (`ManPackRadio`) | 0,2 à 1 000 MHz | oui |
   | Radioamateur Premium Technologies, de l'Armée américaine, artisanale (`HamRadio1`, `HamRadio2`, `HamRadioMakeShift`), posée | 10 à 500, 0,2 à 1 000, 10 à 500 MHz | oui |
   | Talkie-walkies Toys-R-Mine, ValuTech, artisanal ; radios FM (ValuTech, Premium Technologies, artisanale) | 50 à 200 MHz au plus | non |
   | Télés | 0,2 à 1 000 MHz | non : une chaîne de radio ne va pas aux télés |

2. **Se régler sur 243,0 MHz** : clic droit sur la radio > ouvrir sa fenêtre > « Ajouter une présélection » à 243,0
   (le curseur avance de 0,2 MHz), puis s'y régler. La chaîne s'appelle « Balise de détresse » ; elle affiche
   « bip... ... bip... ... bip... ».
3. **Chaud et froid** : tant que la radio est allumée sur 243,0 dans votre inventaire (ou en main), ou posée à 3 cases
   au plus, un bip s'affiche au-dessus de votre personnage toutes les 3,5 à 6 secondes, avec un petit bip sonore que
   vous seul entendez. Plus vous approchez, plus il est clair, fort et serré :

   | Distance de la balise | Bip |
   |---|---|
   | plus de 1 500 cases | « ...bip... », gris, très faible |
   | 800 à 1 500 | « ..bip.. ..bip.. » |
   | 300 à 800 | « bip... bip... » |
   | 100 à 300 | « bip. bip. bip. » |
   | 10 à 100 | « BIP BIP BIP » |
   | moins de 10 | « BIP-BIP-BIP » : vous y êtes |

   Il n'y a **pas de direction** : seulement la force. Marchez, et voyez si le bip monte ou descend.
4. **Au bout** : la voile du copilote (pliée en carré, ou en vrac avec Knox Parachute), sa trousse de survie rangée en rang, et la **Balise de détresse**
   (`KnoxVisitor.DistressBeacon`) posée sur la voile. Ramasser la balise, ou l'emporter (même glissée du sol dans un coffre), arrête le signal **pour tout le monde**.

La balise se tait aussi quand **sa pile meurt** : 30 jours de jeu après sa mise en route par défaut, c'est-à-dire le
début de la partie, ou le premier chargement avec la balise pour une sauvegarde plus ancienne (option « Pile de la
balise », 0.5.1). Sans site du crash (option coupée avant la construction), il n'y a pas de balise.

### Spoiler : les 9 endroits possibles du site

> ⚠️ **Spoiler. L'endroit du site est la surprise du mod** : on le découvre en lisant le rapport de la Zone
> Juliette. N'ouvrez cette partie que si vous voulez le savoir sans chercher (ou si vous êtes administrateur).

<details><summary><b>⚠️ Spoiler : voir la carte des 9 endroits</b></summary>

<img src="docs/images/site_endroits.png" width="640" alt="Carte du comté : les 9 endroits possibles du site du crash, A à I">

*Un seul de ces 9 endroits existe dans un monde, calculé à partir de la graine du monde. Si la sauvegarde a déjà le
site de Retro Ray Gun 0.3.0, cet endroit-là est évité, comme un endroit où un mod de carte a mis des bâtiments (0.2.1,
voir [Mods de carte](#mods-de-carte)).*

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
- **Un tir qui porte tue le zombie**, où qu'il touche (option, activée par défaut), et son cadavre devient un
  **squelette**, avec un crépitement et un éclair vert. Parfois (10 % par défaut), une **désintégration** : même
  crépitement, éclair plus long (simple effet : il serait mort de toute façon). Option coupée : le Rayon fait les
  dégâts normaux d'un pistolet, et un zombie qu'il tue devient quand même un squelette.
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

<img src="docs/images/icones_papiers.png" width="660" alt="Les sept icônes des papiers de l'histoire">

*Les sept papiers, dans l'ordre : programme télé de 1954, reçu du prêteur, note de l'armée, rapport de la Zone
Juliette, carnet de bord miniature, badge, cahier de l'opérateur radio (0.5.0).*

Clic droit sur un papier > **Inspecter** : il s'ouvre comme un journal du jeu. Sept papiers racontent l'histoire, du
« Club de l'espace de l'Oncle Fusée » de 1954 à la nuit du 4 juillet 1993 :
**Programme télé du 14 mars 1954**, **Reçu de prêteur sur gages (1984)**, **Note de l'armée du 6 juillet 1993**,
**Rapport de l'armée : Zone Juliette** (il marque le site sur la carte), **Carnet de bord miniature**,
**Badge « Bonjour, je m'appelle »**, et depuis la 0.5.0 le **Cahier de l'opérateur radio** du poste, du 4 au
6 juillet 1993 (taille L : caisse J-07 de la salle radio). Il entend une balise sur 243,0 MHz. Les papiers sont
traduits dans toutes les langues du mod sauf le chinois, où ils restent en anglais (voir [Langues](#langues)).

### Le convoi de l'armée

Au poste d'écoute (site L), sur le bas-côté de la piste, l'avant tourné vers la route, juste à côté de la porte grande
ouverte du camp (0.1.2) : il est censé être venu par le couloir en ornières, avoir chargé la moitié B au bord du
cratère, puis être ressorti se garer dehors. Rien n'est posé sur sa place ni sous lui, et il ne touche ni la porte, ni
le couloir, ni la piste :

- **le tracteur M-994** (« Tracteur de l'armée M-994 ») : un gros 6x6 à nez plat, treuil, pare-buffle, calandre en
  creux, rétroviseurs sur bras, marchepieds, échappement avec pare-chaleur, jerricans, un coffre contre la cabine (40 de
  capacité), gyrophare éteint ; peint en camouflage trois tons de l'armée américaine de 1993 (vert, brun, noir, mat et
  poussiéreux ; 0.5.0, version B « Peinture d'époque », choisie par le joueur) ;
- **la remorque surbaissée M-377** (« Remorque surbaissée M-377 ») : 3 essieux jumelés, rampes relevées, chaînes,
  fanions, plaque « OVERSIZE LOAD » et deux béquilles à roues jumelées à l'avant (0.4.0), peinte comme le tracteur
  (camouflage trois tons, 0.5.0) ; elle porte **la moitié B de la soucoupe** (elle fait partie de la remorque :
  on ne peut pas la décharger). Sur son plateau arrière, il y a aussi une petite cage, porte ouverte (0.2.1).

<img src="docs/images/rendu_tracteur.png" width="575" alt="Le tracteur M-994 vu de près : nez plat, calandre en creux, pare-buffle, camouflage vert, brun et noir, pochoir U.S. ARMY sur le capot">

*Le tracteur M-994 de près (128 px par case, le zoom 1 du jeu) : à gauche, côté conducteur, l'échappement, le
gyrophare et les pochoirs « U.S. ARMY » et « M-994 » ; derrière la cabine, le coffre et la sellette, plus de roue de
secours debout : le col de cygne de la remorque passe dans les virages serrés (0.5.0). Rendu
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

**État en jeu (0.4.0)** : le tracteur **seul** roule bien (essai du 02/12/2026 : 48 km/h, marche arrière, virages) ✅.
**Attelé**, il ne bougeait pas (0.2.0 à 0.3.0), puis on ne pouvait plus y monter : le convoi était **trop lourd**
pour le moteur physique du jeu (chaque roue porte au plus environ 612 kg) et l'origine du tracteur était au ras du
sol. Corrigé en 0.4.0 : tracteur et remorque allégés (1 200 et 400 ; remorque 200 depuis la 0.5.0), origine du tracteur remontée — voir
[Comment ça marche](#comment-ça-marche) (« Le convoi de l'armée »). **Vu en jeu le 03/12/2026** ✅ : on monte dans le
tracteur attelé, le convoi roule (marche avant, arrière, virages), on le dételle et on le réattelle. Dételée, la
remorque se posait sur deux petites roues de support (idée du joueur), presque à plat ✅, mais elles étaient mal
faites (pneu beige, l'air d'un jouet) ❌. Refait le soir même : **deux béquilles à roues jumelées** aux coins avant
du plateau bas (version A, choisie par le joueur parmi trois), vues en jeu avec les pneus noirs ✅ (« C'est bon, cela fonctionne bien » (essai du 03/12/2026, 19 h)).

**Dételer et atteler** : par le menu radial du véhicule (debout à côté du véhicule), comme une remorque vanilla :
dételer, puis, pour atteler, reculer le tracteur devant la remorque, la sellette sous le col de cygne (à moins d'1
case), les deux à peu près dans le même axe. Dételée, la remorque se pose sur ses deux béquilles à roues jumelées
(0.4.0) ✅.
Un autre véhicule du jeu peut, en principe, s'atteler à la remorque par son attache arrière (le jeu n'a que deux noms
d'attache).

**Si le serveur n'a pas pu les atteler** (le jeu a refusé, voir le journal), les deux véhicules sont posés dételés,
alignés, la sellette sous le pivot : un clic dans le menu du véhicule suffit.

### Le pilote (avec Knox Parachute)

0.3.0 ⏳. Seulement si le mod **Knox Parachute** est actif aussi.

- **Qui** : un seul zombie par monde, un aviateur de l'armée : combinaison de vol, casque de vol, plaque d'identité au
  cou, ceinture, chaussures noires (vêtements du jeu, tenue `KV_Pilot`). Le plus souvent un homme (15 % de femmes,
  comme les soldats du site).
- **Où** : pas très loin du site du crash, **derrière le camp, en diagonale**, quand on arrive par la piste (du côté
  opposé à l'entrée et au poste d'écoute), à environ 40 à 60 cases du centre du site (jusqu'à 70 à l'endroit D en taille L). Il naît
  sur la première case libre d'un carré de 13 × 13 cases : de l'herbe ou de la terre en plein air, sans arbre, sans
  rocher, sans eau, hors du site. Ensuite, comme tout zombie, il peut errer.
- **Ce qu'il porte** : à sa mort, son cadavre contient **un parachute plié, prêt à servir**
  (`KnoxParachute.Parachute`), en plus de ses vêtements. Un seul, même s'il meurt en brûlant.
- **Quand** : dès que le site est commencé (sa première case construite) et que sa zone est chargée (un joueur passe
  près). La ligne `[KnoxVisitor] pilot: pilot at x,y` du `console.txt` dit où il est né.
- **Sans Knox Parachute** : pas de pilote (il n'aurait rien à donner). Si Knox Parachute est ajouté plus tard à la
  partie, le pilote vient à son tour. Sans site du crash (option coupée), pas de pilote non plus.
- **Une seule fois par monde** : s'il disparaît (le jeu efface parfois des zombies loin des joueurs), il ne revient pas.

### La balise de détresse (0.5.0)

0.5.0 ⏳. Voir aussi [La balise du copilote](#la-balise-du-copilote-2430-mhz-050) pour la trouver.

- **Ce qu'on trouve au point** (une fois par monde) : la voile (le **Parachute à replier**, en vrac, de Knox Parachute si
  le mod est actif, sinon un **drap** du jeu), la trousse en rang du plus grand au plus petit (kit de premiers secours
  militaire, gourde, torche, couteau de chasse, allumettes, sifflet ; objets du jeu) et la **Balise de détresse**
  posée sur la voile. Pas de corps, pas de papier.
- **La Balise de détresse** (0,8 kg) : l'aspect du talkie-walkie de l'Armée américaine. Ce n'est pas une radio : on ne
  peut ni l'allumer ni l'éteindre. Infobulle : « Une balise de détresse de l'armée, réglée sur 243,0 MHz. Peint au
  pochoir sur le boîtier : WHIPPOORWILL 2. »
- **Fin du signal** : dès qu'un joueur a la balise dans son inventaire (ou dans un sac qu'il porte), la chaîne et le
  « chaud et froid » s'arrêtent pour tous, pour de bon (même si on la repose). Ou quand la pile meurt (option).
- **Journal** (`console.txt`) : `beacon: copilot's point for spot X: x,y` (le point, dès la première minute),
  `beacon: copilot's things at x,y` (les objets), `beacon picked up by …`, `battery dead after … days`.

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
| Rayon du Visiteur : un tir tue un zombie (0.5.1) | oui | oui / non | non : le Rayon fait les dégâts normaux d'un pistolet ; un zombie qu'il tue devient quand même un squelette |
| Papiers de l'histoire dans le butin | 1 | 0 à 5 | multiplie la fréquence des papiers dans le butin ; meubles pas encore fouillés seulement ; ne change pas les caisses du site |
| Lame du Visiteur : un coup de lame allumée tue un zombie | oui | oui / non | non : la lame allumée fait ses dégâts normaux |
| Lame du Visiteur : durée allumée (minutes de jeu) | 60 | 5 à 1440 | de pleine à vide |
| Lame du Visiteur : recharge (minutes de jeu) | 120 | 10 à 2880 | de vide à pleine, lame éteinte |
| Cœur du Visiteur : énergie sans fin | oui | oui / non | non : un générateur discret qui ne s'use pas, mais brûle de l'essence et fume comme les autres ; il revient quand même après un incendie |
| Pile de la balise (jours) (0.5.0) | 30 | 0 à 365 | jours de jeu après la mise en route de la balise (le début de la partie ; pour une sauvegarde plus ancienne que la balise, son premier chargement avec elle) avant qu'elle se taise ; 0 = jamais ; une pile morte ne revient pas |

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
  vers le nord, l'est, le sud ou l'ouest ; il s'étend sur environ 15 cases derrière. Aussi (0.4.0) : le tracteur seul
  ou la remorque seule (tracteur démarré aux fils), et « s'asseoir au volant du tracteur proche » sans passer par la
  porte. En `-debug`, chaque étape pour monter dans un véhicule du convoi écrit une ligne `convoy enter:` dans
  `console.txt`.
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
- **Les endroits pris par un mod de carte sont écartés** (0.2.1) : avant de hacher, le serveur retire de la liste
  chaque endroit qui a une pièce de bâtiment à moins de 60 cases de son centre (`Site.spotProblem`,
  `IsoMetaGrid:countRoomsIntersecting`, qui lit les pièces de toutes les cellules chargées, mods de carte compris).
  Le choix se fait donc à `OnLoadedMapZones`, quand la carte est lue, et plus à `OnInitGlobalModData`, quand les fils
  qui lisent les `.lotheader` tournent encore (vérifié : `IsoWorld.init` lance la lecture @2076 `CreateStep1`,
  `GlobalModData.init` @2863, attend les fils @3089 `CreateStep2`, puis `OnLoadedMapZones` @3251 ;
  `IsoMetaGrid.countRoomsIntersecting` et `IsoMetaCell.getRoomsIntersecting`, pièces « emptyoutside » non comptées).
  Sur la carte vanilla, aucun endroit n'est écarté (la pièce la plus proche est à 103 cases : `dev/cartes/verif_endroits.py`),
  donc l'endroit d'un monde ne change pas. Rattrapé à la première minute de jeu si l'événement ne vient pas.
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
- **La finition du camp** (0.1.2, `KV_SitePlan.lua`, en-tête § 4 et étape 7 `stepEdges`) : les clôtures, murets de
  sacs, cabines de WC et murs sont des **tuiles de bord** posées sur le bord nord ou ouest d'une case (le bord tourne
  avec le plan) ; deux bords d'une même famille sur une case prennent la tuile de coin. **Règle des points** : à chaque
  coin de case, on compte les bords d'une famille qui y arrivent ; un bout de ligne ou un coin reçoit un poteau (la
  tuile « avec poteau » si le point est le coin nord-ouest de sa case, sinon le poteau seul, jamais sur une case
  occupée), et le barbelé a un poteau toutes les 3 cases, comme sur la carte. Les panneaux sont des objets muraux
  (`MoveType = WallObject`) : posés seulement sur un bord, `Facing S` sur un bord nord, `Facing E` sur un bord ouest.
  Sur une case, le serveur pose les bords, puis les objets, puis les panneaux : l'ordre des tuiles de la carte du jeu.
  Tout se calcule avec `KnoxVisitor.hash` : le même camp à chaque chargement et chez chacun. (vérifié : propriétés des
  tuiles dans `media/tile_definitions` avec `dev/pz_tiles.py` ; carte du jeu lue dans les `.lotheader`/`.lotpack`)
  ⏳ en jeu (collision du grillage, sacs enjambés, cabines).
- **La porte et le couloir** (demande du joueur) : `KV_SiteLayouts.lua` donne à chaque taille un couloir
  `corridor = { u0, v0, u1, v1 }` de 5 cases, dans l'axe de la piste, de la piste au bord du cratère ; ses cases
  deviennent des ornières (sol de terre, sorte `ruts`, boue une case sur cinq, bords irréguliers tirés dans le repère du
  plan) et ses abords sont nettoyés. Le banc `dev/test_site.lua` contrôle, sur les 27 plans (9 endroits × S, M, L), en
  L avec et sans miroir du poste, avec le camion en accessoire ou en véhicules, et dans les 4 rotations de chaque
  taille : aucun objet, aucune clôture et aucun véhicule dans le couloir ni en travers de la piste devant la porte,
  porte de 7 cases dans l'axe, battants rabattus, cordon complet ailleurs, piste du monde alignée sur le couloir. Avec
  le convoi qui roule (0.2.0), le cas « convoi et camp » refait tout cela sur 72 plans L (9 endroits × 4 rotations,
  poste en miroir ou non) et contrôle en plus les boîtes du tracteur et de la remorque : dans leur place, hors de la
  porte, de ses battants, du couloir et de la piste, rien dessous. Avec la guérite et le mirador (0.1.3), il contrôle
  aussi qu'ils ne touchent ni la place du convoi, ni ses boîtes, ni le couloir, ni la porte, que le convoi est le même
  sans eux, et qu'aucun zombie ne naît sur leurs cases ni, déplacé par eux, contre le convoi.
- **Zombies** : `addZombiesInOutfit` côté serveur, toujours par `KnoxVisitor.Dress.spawn`
  (`server/KnoxVisitor/KV_Dress.lua`, 0.4.0) ; les soldats portent la tenue du jeu `ArmyCamoGreen` (0.4.1 ; de la
  0.1.0 à la 0.4.0, `KV_ArmyCombat`, une copie avec casque et gilet toujours présents : voir plus bas).
  Aucun ne naît sur une case qui touche un
  véhicule, le convoi (toute sa place), le camion ou la soucoupe (8 voisines : le modèle 3D déborde de ses cases), sauf
  si toute sa zone y touche. La zone « LA CHARGE » du poste prend une colonne de plus de chaque côté (u = -7 à 0 ;
  0.2.0, et 0.1.3 pour le camion) : ses 4 zombies ne naissent plus contre la remorque, le camion ou la moitié B ;
  aucun zombie ne touche un véhicule aux 27 plans avec les nombres par défaut (2 700), ni le convoi aux 72 plans du cas
  « convoi et camp » (12 960) (en 0.1.2, 32 sur 2 700, tous ceux de cette zone ; en 0.1.1, 11 % des zombies naissaient
  contre un véhicule).
- **Habiller pour de bon** (0.4.0, essai du 02/12/2026 : beaucoup de zombies du poste nus). `addZombiesInOutfit` crée
  le zombie, lance `OnZombieCreate`, le note dans la réserve de la population avec sa tenue **de ce moment** (0 en solo,
  celle de la zone sur un serveur), tire son sexe, puis l'habille (`LuaManager$GlobalObject.addZombiesInOutfit`
  @129-320, `VirtualZombieManager.createRealZombieAlways` @39-44 puis `ZombiePopulationManager.registerZombie`
  @184-193) ; la ligne « Spawning new … Zed, Dressed in … » de la console donne le nom demandé, avant l'habillage. Le
  zombie reste **nu** si un vêtement de sa tenue n'est pas encore chargé (`IsoZombie.dressInNamedOutfit` @51-67 ; seul
  un zombie déjà affiché est rhabillé quand le vêtement arrive : `IsoZombie.clothingItemChanged` @5-71,
  `ModelManager.Add` @246), ou si la tenue n'existe pas pour son sexe (`PersistentOutfits.pickOutfitFemale` @12-17 :
  le Ghillie, homme seulement, avait 10 % de femmes ; maintenant 0). `KV_Dress.lua` habille donc le zombie **dans
  `OnZombieCreate`**, avant sa fiche ; passe son sexe à `addZombiesInOutfit` (100 ou 0 %) ; lui remet ensuite le même
  numéro de tenue que la fiche (`dressInPersistentOutfitID`) ; et rhabille quelques instants plus tard, avec le même
  numéro et `resetModelNextFrame`, ceux qui sont nés nus (le numéro est comparé : le jeu réutilise les objets
  zombie). Une ligne « dress: » par minute de jeu dans la console dit combien sont nés habillés, nés nus, rhabillés.
  En multijoueur, tout se passe sur le serveur ; les joueurs reçoivent le numéro de tenue avec le zombie
  (`ZombiePacket.set` @15-18) et habillent par lui. Le pilote passe par le même chemin.
  0.4.1 (journal, vidéos et capture du joueur du 03/12/2026 : des soldats en culotte au site, des vêtements qui
  changeaient sans cesse) : **un vêtement du jeu utilisé par une tenue de mod doit être déclaré dans le
  `fileGuidTable.xml` du mod**. La version 42 préfixe chaque GUID par le mod qui le déclare (« game-… »,
  « KnoxVisitor-… » : `ZomboidFileSystem.loadFileGuidTable` @54-61 et @174-219, `FileGuidTable.setModID` @27-38) et
  une tenue de mod cherche ses vêtements avec le préfixe du mod (`OutfitManager.parse` @87-110,
  `ClothingItemReference.setModID` @0-46) ; un vêtement non déclaré est sauté sans message
  (`OutfitManager.getClothingItem`, `HumanVisual.dressInOutfit` @236-248) et il ne reste que la culotte au hasard
  (`IsoZombie.dressInNamedOutfit` @68, `UnderwearDefinition.addRandomUnderwear` @14-25 : rien dans 29 % des cas). Les
  34 vêtements du jeu de nos tenues sont maintenant déclarés (le banc le contrôle) ; les soldats portent la tenue de
  base du jeu (demande du joueur) ; un zombie en sous-vêtements seulement compte comme nu, et le balayage du site ne
  rhabille jamais un zombie habillé. ⏳ en jeu.
- **Tous les types de militaires** (0.4.0, choix du joueur ; 0.4.1 : les soldats en masque à gaz retirés, voir plus
  haut) : deux tenues de plus dans `clothing.xml`, homme et femme
  chacune, GUID neufs. `KV_ArmyNBC` est `KV_ArmyCombat` avec le masque NBC du jeu (`Hat_NBCmask`) au lieu du casque,
  et sans les lunettes : le masque (`FULL_HAT`) exclut le chapeau, les masques et les lunettes
  (`BodyLocations.lua:129-135`). `KV_HazmatArmy` est la tenue `HazardSuit` du jeu (la combinaison seule) avec notre
  combinaison : vêtement `clothing/clothingItems/KV_HazmatSuitArmy.xml` (copie de `HazmatSuit.xml` : mêmes maillages
  `Bob_Hazmat`/`Kate_Hazmat`, mêmes masques du corps), GUID neuf dans le `media/fileGuidTable.xml` du mod (le jeu y
  relie un GUID de tenue à un vêtement), texture `textures/Clothes/Hazmat/KV_HazmatSuitArmy.png`. Le jeu lit la texture
  à `media/textures/` + `textureChoices` + `.png` (`ModelInstanceTextureCreator.addClothingItem`), sans tenir compte des
  majuscules (`ZomboidFileSystem.getString`). L'objet `KnoxVisitor.HazmatSuitArmy` (`KV_Clothing.txt`) est une copie
  exacte de `Base.HazmatSuit` avec son vêtement et son icône : le jeu en a besoin pour mettre la combinaison sur le
  cadavre, et ne relie un vêtement qu'à un seul objet (d'où un vêtement à nous plutôt que `HazmatSuit`) ; la bouteille
  d'oxygène vient de l'étiquette `scba` (`ItemCodeOnCreate.onCreateGasMask`), son modèle au sol `Hazmat_Ground` est
  cherché dans le module Base (`ScriptBucketCollection.getScript` @45-63). Le mélange (`P.MIX` de `KV_SitePlan.lua`) se
  fait après le placement, zones inchangées : dans chaque catégorie, round(n × part ÷ part de la catégorie) zombies
  changent de tenue ; les combinaisons les plus loin du centre du cratère deviennent kaki (les jaunes restent au plus
  près) ; jusqu'à la 0.4.0, des soldats en casque passaient aussi en masque à gaz (retirés en 0.4.1) ; le poste suit la
  même règle avec ses propres nombres. Le serveur écrit le compte par tenue
  (`zombie outfits: site … ; post …`).
- **Les zombies de la région** (0.4.0) : le jeu habille un zombie ordinaire selon la zone de sa case — en solo à son
  premier affichage, sur un serveur dès sa création (`ZombiesZoneDefinition.dressInRandomOutfit` @8-106,
  `pickPersistentOutfit` @0-35). Le mod ajoute sa définition `ZombiesZoneDefinition.KV_Site`
  (`shared/KnoxVisitor/KV_SiteZone.lua` : `ArmyCamoGreen` 126 (0.4.1), `KV_HazmatArmy` 44, `HazardSuit` 30, total
  200, les parts du site ; `maleChance = 70`) et le serveur pose à
  `OnLoadedMapZones` une zone `ZombiesType` nommée `KV_Site` sur le rectangle du plan plus 8 cases
  (`getWorld():registerZone`). La zone « Army » du jeu ne suffirait pas : ses chances font 15 sur 100, le reste est
  habillé en civil (`getRandomOutfitInSetList` @36-61) ; ici le total dépasse 100, toujours une de nos tenues. Les
  zones sont enregistrées avec la carte (`map_zone.bin`) et reviennent avant `OnLoadedMapZones` : le serveur cherche la
  sienne (nom et type) avant d'en poser une, retire les doublons et l'ancienne taille, et n'en pose pas si le site est
  coupé avant d'avoir commencé. Les joueurs n'en ont pas besoin (ils habillent par le numéro reçu). Limite : un zombie
  déjà vu ailleurs garde sa tenue. Le jeu ne permet pas de baisser le nombre de zombies de la région depuis Lua (la
  densité est lue une fois, en natif : `MapCollisionData.init` @317-336).
- **Véhicules** : `addVehicleDebug` côté serveur ; `Base.KV_PickUpTruckCamo` et `Base.KV_PickUpVanCamo` sont des
  copies des pick-up camouflés du jeu avec `neverSpawnKey = true`, donc sans clé (vérifié :
  `BaseVehicle.trySpawnKey` @15-18). Sans clé, le jeu propose « Faire les fils » à Électricité 1 et Mécanique 2, ou
  avec le trait Cambrioleur (`ISVehicleMenu.lua:94-118`). ⏳ en jeu. 0.4.0 : `Base.KV_VanAmbulance` (l'ambulance du
  camp) et `Base.KV_CarLightsKST` (la voiture du barrage) sont des copies **exactes** de `VanAmbulance` et
  `CarLightsKST` du jeu, avec la même ligne en plus. `CarLightsKST` n'a pas de `template!` (qui rechargerait tout le
  véhicule d'un modèle : `VehicleScript.Load` @1742-1795) ; ses `template =` ne copient que zones, pièces, places,
  sons, roues et physique (`VehicleScript.LoadTemplate` @89-537) : `neverSpawnKey` reste vrai (banc : copie exacte
  contrôlée sur le script du jeu installé).
- **Le barrage de police** (0.4.0, `shared/KnoxVisitor/KV_SiteRoadblock.lua`, étape 9c du plan, après tous les
  zombies) : au premier point de la piste (`Site.ROUTES[endroit][taille].road[1]`, la case de la route la plus proche
  de la piste aux 9 endroits : bord de la route goudronnée, ou du chemin de terre à I). Ses morceaux sont décrits dans
  un repère « route au sud, piste vers le nord » (u = côté, a = distance à la route, a = 1 = première case hors de la
  route), tourné selon le premier segment de la piste (toujours droit) par les rotations du plan (`P.rot`,
  `P.rotEdge` pour les murets de sacs, posés sur le bord côté site de la rangée a = 1, `P.rotDir` pour les barrières
  et les véhicules, `P.rotPoint` pour le point de pose d'un véhicule). La police et l'armée sont toujours du même côté
  vu de la route. Cônes : 5 cases en travers de la bouche (u = -2 à 2) ; ce sont des « Road Cone » du jeu (`HitByCar`,
  sans `solid`, `solidtrans` ni `StopCar`) : rien qui bloque un véhicule sur la voie. Murets (u = ±3, ±4), barrières
  `solidtrans` (u = ±3, a = 2), véhicules sur une place de 2 × 6 cases (u = 3-4, a = 3-8), posés au coin de case qui
  met leur axe à 3,5 cases de celui de la piste (`addVehicleDebug` pose au coin nord-ouest de la case donnée et tourne
  de ±0,2 radian au hasard : `LuaManager$GlobalObject.addVehicleDebug` @60-159) ; leur boîte (extents × échelle du
  modèle, `VehicleScript.Loaded` @0-43) reste à plus de 2,2 cases de l'axe : le convoi (3,45 cases de large) passe à
  ±0,4 case près (banc). Un morceau sauté quand sa case est déjà prise par le camp, quand ce qui bloque tomberait sur la
  bande de la piste (5 cases de large, 5 × 5 autour d'une diagonale), quand un zombie toucherait un véhicule ; une ligne
  `roadblock at …` par plan dans le journal, avec ce qui est sauté. Au moment de construire, un morceau n'est posé que
  sur un sol naturel de la carte (`blends_natural_01_*`) : jamais sur la chaussée d'une route élargie par un mod de
  carte, un trottoir, un plancher ou l'eau (une seule ligne `roadblock: … not placed` par session). Une seule fois :
  tuiles et zombies avec leur case (marque `KV_sq`), véhicules en unités « vehicle » du plan. Le barrage est figé au
  début du site (`d.roadblock`) ; chaque case construite avec lui reçoit la marque `KV_rb`, qui le retrouve après un
  arrêt brutal (ModData global perdu) ; au début, le serveur cherche aussi une case déjà construite parmi les cases
  chargées avant de croire à un nouveau site.
- **Ce qui prend plusieurs cases** (caisse K-7, véhicules, camion, toits de la baraque et de la guérite, mirador) est
  posé quand toutes ses cases sont construites, et noté « fait » avant la pose. Une caisse K-7 sans case libre est
  réessayée toutes les 10 minutes de jeu.
- **La guérite et le mirador** (0.1.3, `KV_SiteBuildings.lua`, étape 5c du plan ; emplacements : clé `buildings` de
  `KV_SiteLayouts.lua`) : le plan dit tout, le serveur pose tout. La guérite tourne avec le plan (porte toujours côté
  couloir) ; ses murs sont des tuiles de bord, comme la baraque, avec la face intérieure ou extérieure choisie après la
  rotation, et son toit plat est une unité « toit » sur ses 6 cases seulement. Le mirador est posé tel quel dans le
  repère du monde (son escalier monte toujours vers l'ouest, comme tous les miradors de la carte : le jeu n'a pas
  d'escalier métallique dans l'autre sens) ; seul son emplacement tourne. Ses marches et ses étages (z = 1 à 3) sont
  une unité « bâtiment » posée par le serveur (`S.placeBuilding`), niveau par niveau, les sols d'abord : les cases qui
  manquent sont créées comme pour le toit, les sols par `addFloor` puis `transmitCompleteItemToClients`, les marches et
  les objets comme tout le site. **Une marche posée ainsi est le même objet que les marches de la carte** : le jeu ne
  fait une classe à part que pour les portes, fenêtres, lampes, radios… (`CellLoader.DoTileObjectCreation`), l'escalier
  passe par `IsoObject.getNew` ; son type `stairsBW`/`MW`/`TW` vient de la tuile (`IsoWorld.LoadTileDefinitions`,
  `IsoSprite.setTileType`) et `AddTileObject` → `RecalcAllWithNeighbours` → `RecalcProperties` le note dans la case
  (`HasStairs`, `getStairs`) ; comme l'escalier construit par un joueur (`buildRecipeCode.lua:270-306`), le palier a son
  sol et la case au-dessus de chaque marche est créée. **Jamais deux fois** : marque `KV_bld` sur chaque case du
  mirador, enregistrée avec sa case (le mirador peut couvrir deux morceaux de carte), et `KV_roof` sous le toit de la
  guérite ; après un arrêt brutal, seules les cases sans marque sont posées. **Pas sur un monde d'avant la 0.1.3** :
  le toit et le mirador ne se posent que si toutes leurs cases ont été construites avec eux (marque `KV_bsq`), jamais
  au-dessus de l'ancien nid de sacs. Un joueur qui arrive plus tard reçoit le morceau de carte avec tous ses niveaux
  (`IsoChunk.Save` @277-402). Les étages et les toits sont des « structures orphelines » : le jeu les cache quand ils
  passeraient devant le joueur, comme le toit de la baraque. La vue du haut ne porte pas plus loin
  (`IsoGameCharacter.calculateVisibilityData` ne lit pas l'étage), mais passe par-dessus ce qui est au sol
  (`LosUtil.lineClear` avance en 3D). Le banc contrôle 39 plans (9 endroits × S, M, L, plus les 4 rotations de chaque
  taille) : rien dans le couloir ni dans la porte, rien du plan perdu, escaliers complets, toits seulement sur
  l'intérieur, et sur un serveur simulé : posé une seule fois (aussi après un arrêt brutal qui perd la moitié du
  mirador), vu par les joueurs connectés et par un joueur arrivé plus tard. ⏳ en jeu.
- **Le sol du cratère** (`KV_SitePlan.lua`, en-tête § 3) : une matière par case (herbe, argile, terre, brûlé), tirée
  d'un champ de distance (ovale étiré vers l'avant, sillon qui ondule) et d'un bruit fixe calculé avec
  `KnoxVisitor.hash` dans le repère du plan : pas de hasard, la même forme à chaque chargement et chez chacun, tournée
  avec le site. Une case dont les 4 voisines ont une même autre matière la prend : aucune case isolée. Les bords
  suivent la règle des chemins de la carte : demi-case pour deux côtés qui se suivent, bande pour un côté, de la bonne
  matière (propriétés `FloorAttachmentN/W/E/S` des tuiles), et **jamais un morceau de brûlé tourné vers une case non
  brûlée** (la cause des dents noires de la 0.1.1). Un fondu accroché ne peut être ni décalé ni teinté case par case
  (`IsoObject.AttachExistingAnim` écrit décalage et teinte dans le sprite partagé, lu avec `dev/jdis.py`) : les
  limites suivent donc la grille des cases, comme les chemins de terre de la carte. La glissade de la moitié B suit la
  même règle. ⏳ en jeu.
- **Les bords de la piste** (0.4.0, version A « demi-cases vanilla », choisie par le joueur ; `KV_SitePlan.lua`,
  `grassEdges`, en-tête § 3 d) : la piste, le parc et les ornières suivent la règle des chemins de terre de la carte,
  comme l'aire : deux côtés d'herbe qui se suivent → la **demi-case d'herbe** (+1 N+W, +2 E+S, +3 S+W, +4 E+N), un côté
  seul → la bande (+8 à +11), dans le bloc d'herbe du sol d'origine. Preuve, lue dans les 4 065 `.lotpack` de la
  carte : 343 151 cases de terre portent une demi-case d'herbe, 6 479 cases une demi-case de terre. En 0.3.x, des bandes
  seulement : sur une diagonale (endroit I), chaque case du bord gardait sa pointe, d'où des dents en escalier vues en
  jeu. Une diagonale de la piste a maintenant **4 rangées** (`stepClasses`, une de plus du côté `(sy, -sx)`) : les
  demi-cases mangent une demi-rangée de chaque bord et la terre visible reste large d'environ 2,1 cases. Rien de nouveau
  sur le réseau (un sol et ses fondus par case, comme avant). Une case déjà construite n'est jamais refaite : un site
  déjà posé garde ses anciens bords. Le banc contrôle chaque case de terre de la piste sur les 27 plans et les 4
  rotations de I. ⏳ en jeu.
- **L'aire** : la grille `industry_01_38` est **accrochée** sur la terre (posée en sol, ses trous laisseraient voir du
  noir) ; `IsoObject.renderAttachedSprites` dessine tous les sprites accrochés, et le paquet `UpdateItemSprite` les
  envoie aux joueurs. ⏳ en jeu (si la grille ne s'affichait pas, il reste l'anneau de terre).
- **Le toit de la baraque** : une tuile de **sol** (`industry_trucks_01_38`, `solidfloor`) posée par le serveur à
  z = 1 au-dessus de chaque case intérieure, une fois la baraque construite (sinon, sous le toit, les cases ne seraient
  plus « dehors » et resteraient vides), comme le serveur vanilla pose un étage : `isValidSquare`,
  `createNewGridSquare(x, y, z, true)`, `EnsureSurroundNotNull` (`ISBuildIsoEntity.lua:528-537`), `addFloor` puis
  `transmitCompleteItemToClients` (`ISWoodenFloor.lua:6-8`), `RecalcAllWithNeighbours(true)`
  (`buildRecipeCode.lua:282-299`). Jamais deux fois : marque `KV_roof` sur la case du dessous, enregistrée avec la
  carte, et rien sur une case de l'étage qui a déjà un sol (celui d'un joueur reste). Le jeu B42 cache un tel toit
  quand il passerait devant le joueur : une case sans bâtiment de la carte qui a un sol à l'étage est une « structure
  orpheline » (`FBORenderCutaways$OrphanStructures.calculateOrphanStructureSquare`,
  `IsoGridSquare.getPlayerBuiltFloor`, `IsoCell.GetBuildingsInFrontOfCharacter`, `FBORenderCutaways.shouldRenderBuildingSquare`).
  Un toit en pente (tuiles `roofs_*` ou de tente, sans `solidfloor`) ne serait pas caché. Chez le joueur,
  `IsoObject.loadFromRemoteBuffer` crée les cases de l'étage qui manquent et `AddItemToMapPacket.processClient`
  recalcule ce qui cache ; un joueur qui arrive plus tard reçoit le morceau de carte avec son étage. ⏳ en jeu.

**La soucoupe et le camion en 3D**
- Un objet du monde par morceau : une tuile du jeu pour la collision (`boulders_0` qui bloque, ou
  `street_decoration_01_48` qui laisse passer) et un modèle 3D donné par
  `setSpriteModelName("KnoxVisitor.<morceau>_r<rotation>")`. Soucoupe : 70 morceaux (moitié A 33, avec sa bâche ;
  moitié B 25 ; débris 12). Camion : 83 morceaux (camion 60, moitié B 23) sur 61 cases, 1 ou 2 morceaux par case. Au
  cratère : moitié A + débris avec le poste (L), A + B + débris sans. (vérifié : `IsoObject.getSpriteModel`,
  `IsoObject.render`, `SpriteModel.Load` ; repère et preuves dans [docs/soucoupe.md](docs/soucoupe.md)) ✅ en jeu le
  30/11 pour la première soucoupe, d'avant la bâche (62 morceaux : affichage, blocage, 4 rotations) ; soucoupe
  refaite dans Blender (0.2.0) et camion ⏳.
- 0.2.0 : la soucoupe est **refaite dans Blender** (`dev/blender/soucoupe.py`), même design « Sous la bâche » mais
  la cassure se lit : peau arrachée le long de la cassure et structure à nu vue de haut, dôme brisé, déchirures, bâche
  sur un bout de la moitié A seulement, débris vers la glissade ; la moitié B est le même modèle au cratère, sur le
  camion statique et sur la remorque du convoi. En rotation 180 et 270 du site (endroits A, B, C, F, I), on voit le dos
  de la moitié A : la cassure se lit par le dôme ouvert, les déchirures et la couronne dentelée, pas par la coupe
  ([docs/soucoupe.md](docs/soucoupe.md#020--la-soucoupe-refaite-dans-blender)).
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
  remorque (1 024 × 512). 0.2.1 : la petite cage du plateau arrière est aussi dans ce maillage et cette texture
  (`dev/blender/convoi_cage.py`) : 2 882 triangles pour la remorque et ses roues ; les barreaux sont de la vraie
  géométrie, car le shader des véhicules n'a pas de transparence (`media/shaders/vehicle.frag`). 0.4.0 : deux béquilles
  télescopiques aux coins avant du plateau bas (tube carré, traverse, boîte de manivelle), chacune sur deux roues pleines
  noires (rayon 0,14), et la boîte invisible « appui avant » à leur niveau (`KV_Convoy.txt` : bas à y -0,03, attelée 3 cm
  au-dessus de la route) : 2 994 triangles. Caoutchouc et acier dans un bloc sombre de l'atlas, sans boue, là où le
  calque de rouille du jeu est vide (règle en tête de `dev/blender/convoi_remorque.py`).
- 0.4.0 : **la moitié B moins blanche**. Sur la remorque, sa peinture était la copie exacte de celle du cratère, un gris
  neutre clair (luminance 145 à 155 sur le dessus). Le shader des véhicules borne la lumière à 1 puis multiplie la
  couleur par elle : un véhicule n'est jamais plus clair que sa texture et, de jour, il est éclairé presque à plat. Ce
  gris paraissait donc blanc à côté de l'herbe jaune (luminance 98) et du tracteur olive. La copie de la remorque est
  maintenant salie à la construction (`dev/blender/convoi_moitie_b.py`, version A choisie par le joueur : métal terni,
  occlusion de la remorque, coulures, crasse et poussière de route ; médiane 88 → 71, clairs p95 147 → 99) ; la tôle
  larmée de la remorque est un peu assombrie (médiane 109 → 92). La soucoupe du cratère et le camion statique
  (`Saucer.png`) ne changent pas ; le maillage, le masque et les feux non plus.
- Les modèles sont faits dans **Blender 5.3** (`dev/blender/convoi.py`) et exportés en **FBX**, comme les 146 véhicules
  du jeu : dans un FBX de véhicule vanilla, après les transformations des objets, la gauche est à −X, l'avant à −Z, le
  haut à +Y, et la taille est celle des sommets fois le `scale` du script. Nos fichiers sont écrits pareil (en cases,
  `scale = 1.0`), sans transformation d'objet ([calibrage](docs/convoi.md#calibrage-de-lexport-fbx)).
- Le serveur pose la remorque puis le tracteur au coin d'une case (`addVehicleDebug`), à **5 cases** l'un de l'autre :
  la sellette (z −1,70) et le pivot (z +3,30) tombent au même point ; `setAngles` efface l'écart de ±11° que
  `addVehicleDebug` ajoute au hasard. Puis il règle l'état de départ et les **attelle sans joueur**, si le jeu dit
  que c'est possible (`canAttachTrailer`, puis `addPointConstraint(nil, …)`).
- **Le moteur physique du jeu (0.4.0)**, trois règles trouvées pendant les essais du 02/12/2026 et vérifiées dans le
  jeu (contrôlées par `dev/check_vehicles.py` et le banc) :
  1. un `template = X` entier (sans `/part/`) **efface les boîtes de collision** écrites avant lui : nos boîtes et
     `useChassisPhysicsCollision = false` viennent après tous les templates (avant, le jeu prenait la grande boîte
     du châssis, qui frottait le sol une fois attelé : le moteur tournait, rien n'avançait) ;
  2. chaque roue porte **au plus environ 612 kg** (force maximale de suspension par défaut du moteur physique, aucune
     clé de script ne la change) ; la masse en jeu = masse du script + pièces. Le tracteur faisait 1 800 (environ
     2,1 t en jeu) : attelé, la charge du pivot faisait passer ses roues arrière au-dessus de la limite, l'arrière
     s'affaissait sur sa boîte (penché de 5,2°). En 0.4.0 tracteur 1 200, remorque 400 ; en 0.5.0 remorque 200
     (règle 4) : roue la plus chargée environ 475 kg attelé ;
  3. la marche jusqu'à un siège vise l'étage `plancher(hauteur de l'origine / 2,449)`, **sans marge** : l'origine du
     tracteur était à 0,06 du sol ; penché, elle passait dessous, le jeu visait l'étage -1 et annulait « ouvrir la
     porte, monter » sans message. Elle est remontée de 0,40 sans que rien ne bouge dans le monde (décalage du modèle
     -0,40, que le jeu ajoute aux roues, aux attaches et aux places ; boîtes abaissées d'autant) ;
  4. (0.5.0, virages serrés) **le centre de masse du moteur physique est l'origine du véhicule** : `centerOfMassOffset`
     ne lui est jamais envoyé (seulement comme centre de la boîte du châssis), il ne sert qu'au jeu (boîte `extents`).
     Les pentes relevées dans les journaux (tracteur seul 0,08°, attelé 0,29°, remorque attelée 0,25°) collent à ce
     calcul à 0,01° près. La remorque, dont l'origine est 3,30 cases derrière le pivot, posait donc **63 %** de son
     poids sur la sellette (et non un tiers) : les roues arrière du tracteur étaient à 725 N de leur plafond. Et
     l'**attelage** est le point de l'attache du script : il était à 1,06 du sol, 0,61 au-dessus du centre de masse
     du tracteur (véhicules du jeu : −0,61 à +0,20). Une poussée de côté de la remorque y faisait rouler le tracteur :
     au pire (ses pneus tiennent au moins 6 850 N de côté), 5 400 N·m ou plus ; or au-delà de 5 300 N·m, le
     tracteur attelé n'a plus d'équilibre. Maintenant les deux attaches sont à y 0,40 (0,62 plus bas des deux côtés :
     attelés, les deux véhicules restent à la même place, le col posé sur la sellette) et la remorque pèse 200 : au
     pire 690 à 1 040 N·m, 11 à 17 % du seuil (6 200 N·m). L'attache bloque un point et limite les angles à ±45°
     (tangage, autour de l'axe latéral de la remorque), ±90° (lacet) et **±3° de roulis autour de l'axe avant du
     tracteur** : en virage serré, le roulis de la remorque compte divisé par cos(lacet), la pente du tracteur
     multipliée par tan(lacet) ; les boîtes des deux véhicules restent séparées d'au moins 0,23 case jusqu'à ±90° de
     lacet ; depuis le tracteur B (0.5.0), les dessins ne se croisent plus non plus. Calculs : `dev/check_vehicles.py` (règles 5, 9, 10)
     et `dev/convoi/virages.py` ; détails dans le [CHANGELOG](CHANGELOG.md) (0.5.0).
- **Les pneus (0.4.0)** : en jeu, les pneus arrière du tracteur étaient rayés de camouflage (essai du 03/12/2026),
  noirs dans Blender. Un FBX statique est chargé sans tangente (uv à l'attribut 2), mais le shader des roues
  `vehiclewheel` lit ses uv à l'attribut 3, comme pour les roues vanilla en `.txt` : avec une seule couche d'uv, il
  lisait les données d'un autre modèle. Les FBX des roues et des essieux ont maintenant **deux couches d'uv
  identiques** (comme 121 des 146 FBX de véhicules du jeu) ; `dev/check_vehicles.py` le contrôle. La remorque
  (1 024 × 512) est vue en 512 × 256 en jeu (option `maxVehicleTextureSize`) : règle des petites pièces sombres en
  tête de `dev/blender/convoi_remorque.py` ([détails](docs/convoi.md#les-pneus-et-le-shader-vehiclewheel)).
- **Monde commencé en 0.1.0** : le mode du convoi est figé au début du site ; un site déjà commencé garde le camion
  statique (rien n'est posé par-dessus, rien ne plante).
- **Avec le camp de la 0.1.2** : la voie du convoi (4 cases de large sur 18, au bord de la piste, du côté opposé au
  poste) est réservée dans le plan ; rien d'autre n'y est posé (ni clôture, ni gabion, ni cône, ni nid, ni panneau, ni
  décor, ni zombie). Les deux boîtes du script (`extents`), au lacet exact, restent dans cette voie, hors de la piste,
  de la porte de 7 cases, de ses battants et du couloir de 5 cases qui va de la piste au cratère, aux 9 endroits, dans
  les 4 rotations, en miroir ou non (banc `test_site`). Aucun zombie ne naît sur une case qui touche la voie (règle C10
  de la 0.1.2) : la zone « LA CHARGE » du poste, qui n'avait que de telles cases (ses 4 zombies naissaient contre la
  remorque, en dernier recours), prend une colonne de plus de chaque côté (`KV_SitePost.lua`).
- **Avec la guérite et le mirador de la 0.1.3** : ils sont dans le cordon, le convoi est dehors ; aux 72 plans L en
  véhicules (9 endroits × 4 rotations, poste en miroir ou non), aucune de leurs cases (murs, lampe, pilier, meubles,
  pieds, marches, étages, toits) ne touche la voie du convoi ni ses boîtes (3 cases libres au moins entre eux), ni le
  couloir, ni la porte et ses battants ; la voie, le pare-chocs et le sens du convoi sont les mêmes avec ou sans eux ; les
  zombies qu'ils déplacent ne naissent pas contre le convoi (banc `test_site`, cas « convoi et camp »).

**Le pilote (0.3.0)** — `server/KnoxVisitor/KV_PilotServer.lua`, tenue `KV_Pilot` dans `clothing.xml`
- **Knox Parachute est-il là ?** `getScriptManager():FindItem("KnoxParachute.Parachute")` : rien sans le mod. Aucune
  dépendance : Knox Visitor marche seul. Sans lui, le serveur refait ce seul contrôle chaque minute, sans regarder la
  carte.
- **La place** : un carré de 13 × 13 cases centré sur le point (−36, −36) du repère du plan du site (entrée au sud),
  tourné comme le site (`KV_SitePlan.lua`, `P.rot`, côté de l'entrée de la taille L) à partir du centre de base de
  l'endroit : il ne dépend pas de la taille. Le banc contrôle les 9 endroits contre 45 vrais plans (S, M, et L avec le
  convoi en véhicules, en accessoire ou sans) : jamais sur le plan ni sur l'emprise L, même avec 3 cases de marge,
  toujours du côté opposé à l'entrée, chaque case à 30-53 cases du centre en cases de déplacement.
- **La case** : la première qui convient dans un ordre fixe, en spirale depuis le centre (distance, puis y, puis x) :
  le même choix partout. Elle doit être chargée, avoir un sol naturel (`blends_natural_*`), être en plein air, hors
  d'une pièce, sans eau, sans véhicule, hors du site (marque `KV_sq`, cases du plan), sans arbre ni rien d'autre que
  de la végétation basse (herbe, buissons, plantes, feuilles, branches ; pas de rocher). Tant que tout le carré n'est
  pas chargé, on attend la minute suivante ; si aucune case ne convient, une ligne dans le journal et pas de pilote.
- **Une seule fois** : `pilot` est noté dans le ModData global du site **avant** `addZombiesInOutfit` (forme à 6
  arguments, comme les soldats, par `KnoxVisitor.Dress.spawn` depuis la 0.4.0 : habillé avant sa fiche de réserve, et
  rhabillé s'il naît nu), et la case reçoit la marque `KV_pilot`, enregistrée avec la carte : si le ModData
  global est perdu dans un plantage, la marque suffit. Un pilote disparu n'est jamais recréé.
- **Sa mort** : sur le serveur (et en solo), le jeu remplit d'abord l'inventaire du zombie avec ses vêtements, puis
  lance `OnZombieDead`, puis fait le cadavre, qui reprend cet inventaire et l'envoie aux joueurs : le parachute ajouté
  dans `OnZombieDead` est sur le cadavre, chez tous. Un zombie qui brûle lance l'événement une fois de plus : le
  parachute n'est ajouté que s'il n'y est pas déjà. (vérifié avec `dev/jdis.py` : voir [Sources](#code-du-jeu-42222))
- **On le reconnaît à sa tenue** (`getOutfitName() == "KV_Pilot"`), pas à sa ModData : quand sa case se décharge, le
  zombie part dans la réserve de la population avec son numéro de tenue, sans sa ModData, et revient habillé pareil.
- **Rien de neuf à part la tenue** : ni objet, ni vêtement à nous, ni texte, ni image ; la tenue reprend `AirCrew` du jeu
  (casque de vol et plaque toujours, sans montre ni lunettes).

**La balise de détresse (0.5.0)** — `shared/KnoxVisitor/KV_Beacon.lua`, `server/KnoxVisitor/KV_BeaconServer.lua`,
`server/KnoxVisitor/KV_BeaconSpots.lua`, `client/KnoxVisitor/KV_BeaconClient.lua` ; détails dans le
[CHANGELOG](CHANGELOG.md) (0.5.0, « La balise »)
- **La chaîne** : comme la chaîne d'urgence du jeu (`media/lua/server/radio/ISDynamicRadio.lua`), une
  `DynamicRadioChannel` (« Balise de détresse », 243000 kHz, `ChannelCategory.Military`, identifiant `KV-BCN-243`)
  ajoutée par `RadioScriptManager.AddChannel(chaîne, false)` à l'événement `OnLoadRadioScripts`. Les fréquences du jeu
  sont en kHz (FM : 88000 à 108000). L'événement part à chaque chargement d'un monde, sur le serveur et en solo
  (`ZomboidRadio.Init` @327-347) ; rien n'est dans la sauvegarde (`DynamicRadioChannel.LoadAiringBroadcast` ne fait
  rien) : une partie existante a la chaîne dès son prochain chargement. Si un autre mod occupe déjà 243,0, `AddChannel`
  ne le remplace pas (@4-24) : pas de chaîne, une ligne au journal, et le « chaud et froid » marche quand même. Le nom
  vient de `getText` sur le serveur (langue du serveur ; en solo, la vôtre).
- **L'émission** : un `RadioBroadCast` de 6 `RadioLine` ; `RadioChannel.update` (@0-293) en lit une ligne à la fois
  (1,5 à 5 secondes chacune) et l'envoie par `ZomboidRadio.SendTransmission` ; après la dernière, la chaîne n'a plus
  d'émission (@42-67) : le serveur en pose une nouvelle à la minute de jeu suivante, et plus aucune quand la balise se
  tait. Sur un serveur, chaque ligne part à tous les joueurs (`GameServer.sendIsoWaveSignal` @39-111, paquet
  `WaveSignal`), qui la donnent à leurs appareils allumés sur 243000 (`DistributeTransmission`, radios seulement :
  @199-211).
- **Le « chaud et froid »** (chez chaque joueur, `OnTick`, au plus un contrôle par seconde réelle avec
  `getTimestampMs`) : une radio (`instanceof(objet, "Radio")`, `getDeviceData`) de l'inventaire, ou un appareil posé
  (`IsoWaveSignal`) à 3 cases au plus, allumé (`getIsTurnedOn`), sur 243000 (`getChannel`), pas une télé
  (`getIsTelevision`) ; la distance à la balise donne le niveau (`KnoxVisitor.Beacon.LEVELS`) : texte au-dessus du
  joueur par `IsoGameCharacter.addLineChatElement(texte, r, v, b)` (→ `ChatElement.addChatLine`, affichage local) et
  son `KV_BeaconBeep` sur un émetteur libre du monde, `playSoundImpl(nom, false, nil)` puis `setVolume` (local : la
  méthode du bourdonnement de la Lame quand le joueur est invisible, vérifiée en jeu avec le Plasma Saber 0.1.7).
- **Le point** : `dev/cartes/balise.py` lit la carte vanilla et garde jusqu'à 8 points par endroit, chacun le centre
  d'un carré de 13 × 13 cases (ni route, ni chemin, ni eau, ni sol non naturel ; au moins 60 % de sol libre ; aucun
  objet qui bloque à moins de 9 cases ; aucune pièce à moins de 60 cases ; forêt de préférence, sinon herbe ; aucune
  zone de ville, route, ferme, camping, parking, eau ou histoire du jeu à moins de 20 cases ; aucune cellule d'un mod de
  carte B42 connu, sauf ceux qui recouvrent l'endroit lui-même). Le serveur en prend un avec le nombre du monde
  (`KnoxVisitor.hash(nombre, endroit, 243)`, le nombre venant de la graine comme pour l'endroit du site) : le même à
  chaque chargement et après un plantage. Un point avec des pièces de bâtiment à 30 cases autour
  (`IsoMetaGrid:countRoomsIntersecting`, mod de carte) est sauté.
- **Les objets** : quand tout le carré est chargé, la première case en spirale (distance, puis y, puis x) : sol naturel
  en plein air, hors d'une pièce, sans eau, sans véhicule, hors du site, rien que de la végétation basse ; à défaut,
  une case avec un arbre. `instanceItem` puis `IsoGridSquare.AddWorldInventoryItem(objet, x, y, h)`, qui envoie l'objet
  aux joueurs (@0-10 puis @533-546 `transmitCompleteItemToClients`). Le drapeau du ModData du site (`beacon.placed`) et
  la marque `KV_beacon` de la case (enregistrée avec la carte) sont posés **avant** : jamais deux fois.
- **La fin** : chaque minute de jeu, le serveur regarde l'inventaire des joueurs (`containsTypeRecurse`, sacs portés
  compris), et la case de la balise quand elle est chargée : plus d'objet `KnoxVisitor.DistressBeacon` au sol = emportée
  (`getWorldObjects`, 0.5.1) ; la pile : `getWorldAgeHours` − `beacon.since` (heure de mise en route) ≥ jours × 24 (0.5.1 ;
  avant, depuis le début de la partie). Les deux sont notés dans
  le ModData du site (`beacon.found`, `beacon.dead`) et la case reçoit `KV_beacon = 2` quand la balise est trouvée.
- **Le réseau** : l'état `{ on, x, y, seq }` part à tous les joueurs à chaque changement (`sendServerCommand`), et à un
  joueur qui arrive et le demande (`beaconHello`) ; le numéro `seq` écarte un état plus ancien arrivé en retard (les
  messages ne sont pas ordonnés). En solo, le joueur lit l'état directement.

**Contrôles du code** : seulement les fonctions Lua que Kahlua possède (ni `next`, ni `math.random`, ni `goto` ;
`math.atan2` oui, le Lua vanilla s'en sert) ; environ 70 méthodes (dont celles du toit, 0.1.2) et les 20 événements
utilisés contrôlés dans Umbrella ; aucune clé de script obsolète. Chaque fonction déclare moins de 200 variables
locales en tout, boucles comprises (`dev/kahlua_limits.py`) : au-delà, Kahlua refuse le fichier en mode debug. La
0.1.0 dépassait (le plan du site), la 0.1.1 corrige.

## Compatibilité

- **Multijoueur** : écrit pour (le serveur décide de tout), jamais essayé en jeu ⏳ : voir [Multijoueur](#multijoueur).
  Serveur : `Mods=KnoxVisitor` dans le .ini (et `WorkshopItems=` une fois publié).
- **Partie existante** : le mod peut être ajouté en cours de partie. L'endroit vient de la graine, le site se
  construit quand on s'en approche, les options absentes prennent leur valeur par défaut, et les papiers n'arrivent
  que dans les meubles pas encore fouillés.
- **Passer à la 0.3.0 dans une partie en cours** (avec ou sans Knox Parachute) : la nouvelle tenue `KV_Pilot` décale
  une fois les numéros des tenues du jeu (le jeu les numérote dans l'ordre alphabétique à chaque chargement et ne garde
  que leurs graines : `PersistentOutfits.init` @82-101, `initOutfitList` @9-62, `load` @47-85). Des zombies déjà en
  mémoire dans la partie peuvent donc **changer de vêtements une fois** (seulement l'aspect ; certains peut-être sans
  vêtements). `KV_ArmyCombat` a fait pareil en 0.1.0, `KV_ArmyNBC` et `KV_HazmatArmy` aussi en 0.4.0. Un nouveau
  monde n'a rien de tout cela.
- **Retirer le mod** (faire d'abord une copie de la sauvegarde) : les objets `KnoxVisitor.*` disparaissent ⏳ ; les
  morceaux de soucoupe et de camion restent en tuiles plates (des rochers qui bloquent, des débris) ; un Cœur posé
  perd sa tuile ⏳ ; tentes, clôtures, caisses et sols restent (tuiles du jeu) ; les véhicules `Base.KV_*` n'ont plus
  de script ⏳ ; la note de la carte risque d'afficher sa clé brute ⏳.
- **Ce que le mod change dans le jeu de base** : aucun fichier du jeu remplacé. Fonctions du jeu enveloppées (pour tout
  objet qui n'est pas à nous, la fonction d'origine est appelée ; pour nos objets, elle est remplacée : refus ou
  notre texte ; le ramassage du Cœur appelle quand même celle du jeu) : `ISUnloadBulletsFromFirearm.isValid`,
  `ISRackFirearm.isValid`, `ISToolTipInv.render`, `ISInventoryPaneContextMenu.onActivateItem`,
  `ISTakeGenerator.complete`, `ISDestroyStuffAction.isValid`, `ISDestroyCursor.canDestroy`,
  `ISGeneratorInfoWindow.getRichText` et `setObject`, `ISWorldObjectContextMenu.onAddFuelGenerator`,
  `ISReadABook.start` et `displayPrintMedia` (le temps d'afficher un de nos papiers, `getText` est remplacé). Ajouts :
  des lignes dans 10 listes de butin du jeu, une icône de conteneur (`KV_K7`), une valeur `KV_Core` pour `GeneratorSound`, la
  tuile du Cœur, des scripts de véhicules dans le module Base (`KV_PickUpTruckCamo`, `KV_PickUpVanCamo`,
  `KV_VanAmbulance`, `KV_CarLightsKST`, le tracteur et la remorque du convoi : `KV_Vehicles.txt`, `KV_Convoy.txt`), les tenues
  `KV_ArmyCombat`, `KV_Pilot` (0.3.0), `KV_ArmyNBC` et `KV_HazmatArmy` (0.4.0) (`clothing.xml`), un vêtement
  `KV_HazmatSuitArmy` (0.4.0, GUID neuf dans le `fileGuidTable.xml` du mod), les 34 vêtements du jeu de ces tenues
  redéclarés dans ce `fileGuidTable.xml` (0.4.1, chemin et GUID du jeu), une zone de zombies `KV_Site` et sa
  définition `ZombiesZoneDefinition.KV_Site` (0.4.0, `KV_SiteZone.lua`), une chaîne de radio sur 243,0 MHz
  (`KV-BCN-243`, 0.5.0, `KV_BeaconServer.lua`) et un type de munition
  (`AmmoType.register`, `registries.lua:7`).
- **Mods en conflit connus** :
  - **Retro Ray Gun 0.3.0** construit son propre site du crash : avec Knox Visitor, prendre Retro Ray Gun **0.4.0 ou
    plus**. Si une sauvegarde a déjà le site de la 0.3.0, Knox Visitor choisit un autre endroit.
- **Pas de conflit** :
  - **Ray Saber** a la même touche par défaut que la Lame (apostrophe), exprès : chaque mod n'allume que l'arme tenue
    en main (la touche de la Lame ne fait rien sans Lame du Visiteur en main) ;
  - Ray Generator : Knox Visitor n'utilise jamais sa tuile `appliances_misc_01_1` ;
  - **Knox Parachute** (0.3.0) : Knox Visitor lui prend seulement le nom de son objet (`KnoxParachute.Parachute`) pour le
    pilote, sans le demander ; rien ne change dans Knox Parachute.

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

**Depuis la 0.2.1, le mod évite les endroits pris par un mod de carte.** Au début d'une nouvelle partie, le serveur
regarde dans la carte chargée (mods de carte compris) s'il y a un bâtiment à moins de 60 cases du centre de chaque
endroit. Un endroit avec des bâtiments est écarté : ligne `[KnoxVisitor] site: spot X skipped (map mod?)` dans
`console.txt`. La carte du jeu sans mod n'en écarte aucun (le bâtiment le plus proche d'un endroit est à 103 cases).
Limites :
- un mod de carte qui ne pose **que** des routes, des arbres, de l'eau ou des clôtures, sans bâtiment, n'est pas vu ;
- une partie déjà commencée **garde** son endroit, même si un mod de carte arrive ensuite ;
- si les 9 endroits étaient tous pris, le choix normal reste (mieux vaut un site en morceaux que pas de site).

Les mods de carte « B41 seulement » ne comptent pas : ils ne se chargent pas en B42 (le jeu refuse leurs cellules de
300 × 300 cases), seuls leurs portages B42 comptent.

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
tableau des endroits est dans le spoiler de [Comment l'obtenir](#spoiler--les-9-endroits-possibles-du-site)). Si le
site d'une partie commencée avant la 0.2.1 est recouvert, une nouvelle partie l'évitera.

## Multijoueur

**Un seul crash pour tout le serveur**, partagé par tous les joueurs : même endroit, même soucoupe, mêmes zombies,
même caisse K-7. Chaque compte reçoit quand même **son** Rayon et **sa** Lame (directement dans son inventaire, en
arrivant à la caisse), et il n'y a qu'**un Cœur par monde**, dans la caisse. Chaque lecteur du rapport a la marque sur
sa propre carte. La guérite et le mirador, étages, escaliers et toits compris, sont posés par le
serveur : un joueur qui arrive plus tard les voit en entier.

**Essayer à deux** : le plan pas à pas des 5 mods de la série (mise en place, réglages, étapes, journaux) est dans
[docs/multijoueur/test_multijoueur.md](docs/multijoueur/test_multijoueur.md) ; l'audit du code du 04/12/2026 dans
[docs/multijoueur/audit_04-12-2026.md](docs/multijoueur/audit_04-12-2026.md). ⏳ Pas encore fait.

| Quoi | Qui l'exécute |
|---|---|
| Endroit, construction du site, sols, clôtures et panneaux, toits de la baraque et de la guérite, mirador (étages et escaliers), zombies, soucoupe, camion, véhicules, barrage de police (0.4.0) | le **serveur**, qui envoie tout aux joueurs |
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
| Pilote (0.3.0) : choix de la case, création, parachute à sa mort | le **serveur** ; les joueurs reçoivent le zombie (avec sa tenue) et son cadavre (avec son inventaire) par le jeu ; le fichier `server/` s'arrête chez eux |
| Balise (0.5.0) : chaîne 243,0 MHz, point du copilote, objets, balise trouvée, pile | le **serveur** ; chaque ligne de l'émission part à tous les joueurs (paquet `WaveSignal` du jeu), l'état de la balise à chaque changement et à un joueur qui arrive |
| « Chaud et froid » : bip au-dessus du joueur, petit bip sonore | chaque joueur, pour lui seul |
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

**État** : ⏳ 0.2.0 (02/12/2026) : jamais essayé à plusieurs. Hors jeu, le banc `dev/test_site.lua` simule un serveur
et 2 joueurs (site L entier, convoi attelé vu par les deux joueurs et par un 3e qui se connecte après, caisse K-7,
objets dans l'inventaire de leur propriétaire, toit de la baraque, guérite et mirador vus par les joueurs connectés et
par un joueur arrivé après la construction ; 0.4.0 : le barrage de police, ses véhicules et ses zombies, vus par un
joueur connecté et par un joueur arrivé plus tard). ⏳ Après un redémarrage du serveur, l'attelage devrait revenir tout seul
(`tryReconnectToTowedVehicle`) : à confirmer.

## Limites connues

- **Un site commencé avec la 0.1.1** garde les cases déjà construites (elles ne sont jamais refaites) : le cratère, l'aire
  ou le poste peuvent mélanger l'ancien et le nouveau sol, une baraque construite en 0.1.1 garde ses parois blanches, et
  le camp peut mélanger l'ancien barbelé et le nouveau grillage. Le toit, lui, se pose quand même au-dessus de la
  baraque. Un nouveau monde a tout en 0.1.2.
- ⏳ **Le grillage du cordon ferme le camp** : on ne l'escalade pas (`CantClimb`, comme le grillage de Louisville). On
  entre et on sort par la porte, les zombies du site aussi ; les murets de sacs s'enjambent. On peut démonter le
  grillage (`CanScrap`).
- **Une seule ligne entre le camp et le poste** (0.5.0, version B « le cordon seul », choisie par le joueur) : jusqu'à la 0.4.0,
  le grillage du poste et le cordon couraient côte à côte, à 2 cases l'un de l'autre, sur 18 cases. Le grillage du
  poste y est retiré ; deux raccords referment le poste contre le cordon (`KV_SitePost.lua`, banc `test_site`). Un site
  déjà construit garde ses deux lignes (le jeu ne refait jamais une case déjà posée) ⏳ à voir en jeu sur un site neuf.
- ⏳ **Le toit de la baraque** disparaît aussi quand le joueur passe juste derrière elle (au nord-ouest), car il serait
  devant lui : c'est le comportement du jeu pour un étage construit par un joueur. Pareil pour le toit de la guérite et
  pour les étages du mirador.
- **Un site commencé avant la 0.1.3** : la guérite et le mirador ne viennent que sur des cases pas encore construites.
  Si l'entrée ou la place du mirador étaient déjà construites, rien n'est posé par-dessus (ni toit sur l'ancien nid de
  sacs, ni mirador sans pieds), et le journal le dit. Un nouveau monde a tout.
- **Un site commencé avant la 0.4.0 n'a pas de barrage de police**, même sur les cases du raccord encore jamais
  construites (choix sûr : un barrage à moitié posé, ou une voiture et des zombies qui apparaissent sous les yeux du
  joueur là où il a peut-être garé sa voiture ou construit, seraient pires que rien). Un nouveau monde l'a.
- **Le barrage à l'étroit** : à A en taille L, le poste d'écoute et son convoi vont jusqu'à 3 cases de la route : le
  barrage n'y a que ses cônes, murets, barrières et 3 zombies (pas de véhicules) ; à I en taille S, la piste tourne en
  diagonale à 7 cases de la route : pas de pick-up de l'armée.
- **Le mirador est une copie de celui de Louisville** : l'encadrement de la cabine n'a pas de porte, ses fenêtres sont
  des cadres sans vitre (de vraies vitres seraient des fenêtres du jeu, à casser), ses lampes sont éteintes, ses
  comptoirs et son casier sont vides. Ses garde-corps s'enjambent : on peut sauter du 2e étage (la chute fait mal).

- **Chinois** : les sept papiers restent en anglais (les polices des papiers du jeu n'ont aucun caractère chinois),
  et la police chinoise du jeu n'a pas tous les caractères simplifiés : voir [Langues](#langues).
- **Le pilote (0.3.0)** : il n'existe qu'avec Knox Parachute ; s'il disparaît (le jeu efface parfois des zombies loin
  des joueurs), il ne revient jamais. Si aucune case de son carré ne convient (eau, route, bâtiment d'un mod de carte),
  il n'y a pas de pilote (une ligne dans le journal). Un zombie en tenue `KV_Pilot` posé par un administrateur (menu de
  debug des hordes du jeu) a lui aussi un parachute à sa mort.
- **La balise (0.5.0)** : pas de direction, seulement la force (voulu). Une radio dans un **sac** ne compte pas (dans
  l'inventaire, en main ou posée à 3 cases seulement) ; la radio d'un véhicule non plus. Une partie commencée bien
  après le début de l'épidémie (option du jeu « Temps depuis l'apocalypse ») a quand même une balise qui bipe : la pile
  compte depuis la mise en route de la balise. Le nom de la chaîne est dans la langue du serveur en multijoueur. Si la balise
  est ramassée puis que le serveur plante avant la sauvegarde suivante, elle peut biper de nouveau jusqu'à ce que celui
  qui l'a soit connecté, ou qu'un joueur repasse au point (la case marquée la remet « trouvée »). ⏳ Une radio haut de gamme née après le chargement
  (talkie-walkie et radio à dos de l'armée, radioamateur de l'armée) a 1 chance sur 100 d'avoir déjà la chaîne en
  présélection (`DeviceData.generatePresets` @582-712 ; quand le jeu l'appelle pour un objet : pas vérifié).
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
- ✅ **Convoi attelé conduit en jeu** (essai du 03/12/2026, soir) : on y monte, il roule (marche avant, arrière,
  virages), on le dételle et on le réattelle. ❌ puis ⏳ Dans un virage serré, le tracteur penchait d'environ 10° sur
  le côté puis se redressait (vidéo du joueur du 03/12/2026). Cause trouvée (attelage 0,61 au-dessus du centre de
  masse physique du tracteur, roues arrière presque au plafond) et corrigée en 0.5.0 : attelage abaissé de 0,62 des
  deux côtés, remorque allégée ([Comment ça marche](#comment-ça-marche), règle 4 du moteur physique) ; pas encore
  revu en jeu. Le col de cygne passait aussi à travers les coffres et la roue de secours derrière la cabine (dessins
  seulement) : réglé par le tracteur refait (version B, 0.5.0 : plus de roue de secours debout, coffre contre la
  cabine) ; pas encore revu en jeu ⏳.
  Les béquilles à roues
  jumelées et les pneus noirs (corrigés le 03/12/2026 au soir) sont vus en jeu ✅. Restent à voir :
  la conduite longue (freins, pente), collisions de la moitié B, rouille et bosses (calques du jeu posés sur nos uv). Défauts vus en jeu, corrigés en 0.4.0 (⏳ à voir en jeu) : la
  moitié B trop claire sur la remorque (assombrie, version A) ; les bords en escalier de la piste (demi-cases
  vanilla, version A, sur un nouveau site seulement) ; le bord du cratère, déjà cassé par son bruit et ses mottes
  d'argile, n'a pas changé.
- ⏳ **Multijoueur : crépitement en double.** Quand un zombie tué par le Rayon devient squelette, chaque joueur proche
  joue le crépitement (`KV_ClientFX.lua:59`, `getEmitter():playSound`), et le jeu relaie ce son aux autres joueurs
  proches : on l'entend sans doute **une fois par joueur proche**. Correction prévue : jouer le son seulement chez soi
  (`playSoundImpl`). À confirmer en jeu.
- ⏳ **Lame sans l'option « un coup tue »** : en multijoueur, juste après l'allumage, la copie de la lame sur le serveur
  peut garder ses dégâts « éteinte » jusqu'à la minute de jeu suivante (quelques secondes réelles). Avec l'option
  (par défaut), le coup tue quand même.

## Essais en jeu

- ⏳ **La balise du copilote (0.5.0)** : pas encore vue en jeu (étapes 1 à 8 dans le [CHANGELOG](CHANGELOG.md), « La
  balise (243,0 MHz) »).
- ⏳ **Le cahier de l'opérateur radio (0.5.0)** : dans la caisse J-07 du poste (taille L), sa lecture et son icône.
- ⏳ **Les virages du convoi (0.5.0)** : attelage abaissé, remorque à 200 : le tracteur reste droit en virage serré.
- ⏳ **Le tracteur refait (0.5.0, version B)** : couleurs sous la lumière du jeu, pochoirs, et le col de cygne qui ne
  traverse plus l'arrière de la cabine.
- ⏳ **Une seule clôture entre le camp et le poste (0.5.0)** : sur un site neuf, taille L.
- ⏳ **Le barrage de police (0.4.0)** : pas encore vu en jeu (étapes dans le [CHANGELOG](CHANGELOG.md), « Le barrage de
  police »).
- ✅ **La 0.2.0** (02/12/2026, solo, `-debug`, nouvelle partie, endroit I, taille L, avec Knox Parachute et Knox Ray
  Saber) : le site s'est construit en entier (120 + 60 zombies, toits, mirador), le convoi est posé attelé au bord de
  la piste, la caisse K-7 donne le Rayon, la Lame et le Cœur, qui tuent comme prévu ; aucune erreur du mod dans
  `console.txt`. La soucoupe refaite dans Blender et le convoi : « nettement mieux », d'après le joueur, avec des
  retouches à venir. Pas encore vus : la conduite à la main, la nuit, le rechargement, le multijoueur.
- ✅ **La première soucoupe, d'avant la bâche** (30/11/2026, solo, `-debug`, menu de debug, 62 morceaux) : elle
  s'affichait comme le rendu, sans raccord, la coque bloquait, les 4 rotations marchaient (`console.txt` : « saucer
  placed … (62 pieces) »).
- ❌ **Chargement de la 0.1.0 en mode debug** (01/12/2026, solo, `-debug`) : `KV_SitePlan.lua` refusé au chargement
  (`ArrayIndexOutOfBoundsException: Index 200 out of bounds for length 200` dans `LexState.new_localvar`) : la
  fonction du plan du site déclarait 496 variables locales. Corrigé en 0.1.1 (le plan est construit en étapes, 82 au
  plus par fonction). ✅ la 0.1.1 s'est chargée : son site s'est construit (ligne suivante).
- ✅ **Le site de la 0.1.1 s'est construit** (01/12/2026, solo, taille L, endroit I) : vu sur les captures du joueur.
- ❌ **La zone du crash de la 0.1.1** (mêmes captures) : l'aire pour hélicoptère sortait en carré de gravier blanc ; le
  cratère était une dalle de brûlé uni, avec des dents noires sur l'herbe et des bords en escalier ; la baraque radio
  était faite de parois blanches de remorque, sans toit. Refait en 0.1.2 (cratère « terre retournée », aire
  « plaques d'atterrissage », baraque « panneaux militaires olive » avec un toit plat) : ⏳.
- ❌ **Le camp de la 0.1.1** (vidéos du joueur du 01/12/2026, solo, taille L, endroit I) : barbelé couché sans poteau
  et en tirets, sacs de sable en tas, panneaux qui flottent, blocs de béton isolés, WC nus dans l'herbe, radio par
  terre, comptoir et évier dehors, un zombie coincé dans un pick-up, une entrée sans forme. Refait en 0.1.2 (version B
  « Grillage de Louisville », porte grande ouverte, couloir libre jusqu'au cratère) : ⏳.
- ⏳ **La guérite et le mirador** (0.1.3) : monter et descendre les deux volées, les zombies qui suivent, le toit et les
  étages cachés quand on passe dessous ou derrière, posés une seule fois, vus par un joueur qui se connecte après coup.
- ❌ **La soucoupe « Sous la bâche » de la 0.1.x** (captures du joueur du 01/12/2026, site L, endroit I) : au
  cratère, la moitié A ressemblait à une soucoupe entière sous un drap froissé percé d'un trou noir (la bâche couvrait
  aussi la place vide de la moitié B). Refaite dans Blender en 0.2.0 (70 morceaux) : ⏳.
- ✅ **Le tracteur seul roule** (essai du 02/12/2026, menu de debug : 48 km/h, marche arrière, virages). ❌ **Attelé**
  (0.2.0 à 0.3.0) : le moteur tournait mais rien n'avançait, puis on ne pouvait plus monter dans le tracteur ;
  corrigé en 0.4.0 (masses, origine du tracteur) : ✅ (essai du 03/12/2026, soir : on y monte, il roule, dételer et
  réatteler marchent).
- ⏳ **Le convoi qui roule (0.2.0)** : conduite attelée ✅, attelage et dételage ✅ (03/12/2026) ; restent le convoi du
  site après une sauvegarde, trajet par la porte et le couloir jusqu'au cratère (à côté de la guérite), collisions de la moitié B,
  nuit et feux, sens gauche/droite et échelle des modèles Blender, multijoueur à 2, journaux. Liste dans la 0.2.0 du
  [CHANGELOG](CHANGELOG.md).
- ⏳ **La petite cage de la remorque (0.2.1)** : posée sur le plateau arrière, vue dans les 4 sens du convoi, aux zooms
  1 et 2, en conduite et à 2 joueurs. Liste dans la 0.2.1 du [CHANGELOG](CHANGELOG.md).
- ⏳ **Le pilote (0.3.0)** : sa place derrière le camp, sa tenue, le parachute sur son cadavre (aussi s'il brûle), une
  seule fois, sans Knox Parachute puis avec, en solo et à 2 en multijoueur. Liste dans la 0.3.0 du
  [CHANGELOG](CHANGELOG.md).
- ⏳ **Les soldats en tenue de base (0.4.1)** : plus aucun zombie en culotte au site ni au poste, des vêtements qui ne
  changent plus ; le pilote en combinaison de vol. **Les combinaisons (0.4.0)** : kaki et jaunes (les
  jaunes au cratère), la combinaison kaki bien texturée (homme, femme, au sol, son icône) et sur les cadavres, au
  poste et en multijoueur. Liste dans la 0.4.0 du [CHANGELOG](CHANGELOG.md).
- ⏳ **Tout le reste** : site, zombies, camion, caisse K-7, Rayon, Lame, Cœur, papiers, carte, en solo et en
  multijoueur. La liste des essais (étapes 1 à 33) est dans « À essayer en jeu » de la 0.1.0 du [CHANGELOG](CHANGELOG.md).

Bancs d'essai hors jeu (Lua 5.5, jeu simulé strict ; les « mutations » sont des versions cassées exprès du mod, que
chaque banc doit attraper) :

| Banc | Cas | Mutations |
|---|---|---|
| `lua dev/test_site.lua` (site, cratère, aire, baraque et toit, finition du camp, porte et couloir, guérite et mirador, poste, **convoi** et sa place dans le camp avec la guérite et le mirador, soucoupe, camion, K-7, Rayon, infobulles, menu, intégration ; 0.4.0 : tenues des deux sexes, habillage de nos zombies, zone `KV_Site`, tous les types de militaires, fichiers de la combinaison NBC de l'armée ; les mutations cassent aussi les fichiers de données) | 51 cas | 378 tuées sur 378 (passage complet du 04/12/2026, code de la 0.5.0) |
| `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media` (papiers, histoire ; langues : les 8 dossiers, mêmes clés, `Mod.json`, copies `ES_MX` / `ES_CL`, phrases protégées et mots interdits de chaque langue, hauteur des papiers à l'écran calculée avec les polices du jeu, caractères et tampons, largeur des conseils de chargement, pas de papiers en chinois, affichage dans chaque langue) | 12 365 vérifications | 23 tuées sur 23 |
| `lua dev/test_effect.lua` (effet du rayon) | 9 cas | 9 tuées sur 9 |
| `lua dev/test_blade.lua` (Lame du Visiteur) | 11 cas | 40 tuées sur 40 |
| `lua dev/test_saucer.lua` (soucoupe et camion) | 18 cas | 72 tuées sur 72 |
| `lua dev/test_core.lua` (Cœur du Visiteur) | 16 cas | 68 tuées sur 68 |
| `lua dev/test_pilote.lua` (le pilote, 0.3.0 : sa place aux 9 endroits contre 45 vrais plans, choix de la case et refus, Knox Parachute absent puis ajouté, une seule fois, mort et feu, multijoueur, tenue ; 0.4.0 : par `KV_Dress.lua`, né nu puis rhabillé, retour par sa fiche) | 418 contrôles | 44 tuées sur 44 |
| `lua dev/test_balise.lua` (la balise, 0.5.0 : les 69 points contre les centres et 45 vrais plans, la chaîne, le point du monde, les objets une fois, l'émission, les 6 niveaux et la cadence, radios posées et télés, trouvée, la pile, multijoueur à 2 et joueur en retard, messages dans le désordre, sans site, radios du jeu) | 1 373 contrôles | 75 tuées sur 75 |
| `python3 -I dev/kahlua_limits.py mod` (limite de 200 variables locales par fonction de Kahlua) | 39 fichiers, 128 locales au plus | — |
| `python3 -I dev/check_vehicles.py` (scripts des véhicules ; 0.5.0 : centre de masse à l'origine, seuils de roulis du tracteur attelé, hauteur de l'attelage, boîtes attelées de −90° à +90° de lacet) | 6 véhicules, 0 erreur, 0 attention | — |

## Langues

| Langue | Code | Fichiers |
|---|---|---|
| Anglais | EN | `media/lua/shared/Translate/EN/` : `IG_UI.json`, `ItemName.json`, `Print_Media.json`, `Print_Text.json`, `Sandbox.json`, `Tooltip.json`, `UI.json` |
| Français | FR | `media/lua/shared/Translate/FR/` : mêmes fichiers, mêmes clés ; plus `Mod.json` |
| Espagnol | ES, ES_MX, ES_CL | `media/lua/shared/Translate/ES/`, copié tel quel dans `ES_MX/` et `ES_CL/` ; plus `Mod.json` |
| Portugais du Brésil | PTBR | `media/lua/shared/Translate/PTBR/` ; plus `Mod.json` |
| Russe | RU | `media/lua/shared/Translate/RU/` ; plus `Mod.json` |
| Chinois simplifié | CN | `media/lua/shared/Translate/CN/` : tout **sauf les papiers** (`Print_Media.json`, `Print_Text.json`) ; plus `Mod.json` |

Les traductions espagnole, portugaise, russe et chinoise sont **faites par IA, corrections bienvenues** (en
commentaire sur la page Workshop). Le jeu affiche le mod dans sa langue ; une phrase qui manque reste en anglais.
Les noms de lieux sont ceux de la traduction du jeu (« Малдро », « 马尔德劳 »…) ; les noms de rues restent en anglais,
comme sur la carte du jeu ; WHIPPOORWILL 2, K-7, J-07, 58-K, 243.0 MHz, les dates et les heures du cahier ne changent
pas. Les papiers suivent les règles de l'histoire dans chaque langue : ils n'expliquent jamais pourquoi l'armée était
là, et l'avion est « perdu », jamais « abattu » (le banc `dev/test_lore.lua` vérifie les phrases et les mots).

**En chinois, les sept papiers restent en anglais** (le reste est traduit : noms, infobulles, options, conseils de
chargement, balise). Vérifié dans le code du jeu 42.22.2 : la fenêtre d'un papier (`ISReadABook.displayPrintMedia` →
`PZAPI.UI.PrintMedia`) n'écrit qu'avec les polices SDF du jeu, sur la feuille (`SdfOldRegular`, `SdfCaveat`, tampons en
`SdfOldBold`) comme dans la vue « texte » et le titre de la fenêtre (`SdfRegular`). Ces 10 polices n'ont aucun caractère
chinois, et aucune langue ne les remplace (`media/fonts/CN/fonts.txt` n'en parle pas). Un caractère absent n'est pas
dessiné sur la feuille, ou devient « ? » dans la vue texte (`AtomUIText.updateInternalValues`). Les papiers chinois du
jeu ont le même défaut. Le joueur chinois lit donc les papiers en anglais, en entier.

Vérifié aussi dans le code du jeu 42.22.2 (détails dans « Sources et outils ») :
- l'espagnol du Mexique et du Chili (`ES_MX`, `ES_CL`) ne reprend pas `ES` tout seul : sans la copie, ces joueurs
  verraient l'anglais ;
- `Mod.json` traduit la description dans la liste des mods (aussi en français) ; le nom reste « Knox Visitor » ;
- le jeu prend lui-même ses polices russe et chinoise. Sa police chinoise n'a pas tous les caractères simplifiés :
  certains ne s'affichent pas, dans le mod comme dans les textes du jeu (⏳ à voir en jeu) ;
- la taille d'un papier : le jeu ne coupe une ligne qu'à une espace, dès qu'elle atteint la largeur de la feuille. Le
  banc refait ce calcul avec les polices du jeu, pour chaque langue : le texte doit s'arrêter avant le tampon ou le
  dessin placé dessous. Le papier le plus rempli est le badge russe (88 % de la place). Un tampon trop long est déplacé
  pour rester sur la feuille ; en russe, « ДЛЯ СЛУЖЕБНОГО ПОЛЬЗОВАНИЯ » tient sur deux lignes ;
- un conseil de chargement s'écrit sur une seule ligne, sans retour à la ligne : 1 280 pixels de large au plus (le plus
  large, en russe, en fait 1 008) ;
- le nom de la chaîne de la balise est dans la langue du serveur en multijoueur (en solo, la vôtre) ;
- contrôle : `python3 -I -B ~/.claude/skills/pz-mod-docs/scripts/check_translations.py . --game "<dossier Java du jeu>"`.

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
| `dev/blender/` | le convoi dans Blender : modèles, textures, `.blend`, rendus (`convoi.py`), mesures ★ et contrôle du script (`convoi_mesures.py`), calibrage de l'export FBX (`calibrage.py`) ; la soucoupe dans Blender : modèles, cuisson, sources, `.blend`, rendus (`soucoupe.py`) |
| `dev/convoi/` | le prototype Python du convoi (histoire, planche avant/après ; n'écrit pas dans le mod) |
| `dev/coeur/` | le Cœur : modèle, texture, icône, image 2D, sons (`fabrique_coeur.py`) |
| `docs/outils/visuels/` | Rayon, charge, papiers (mode d'emploi dans son [README](docs/outils/visuels/README.md)) |
| `docs/outils/lame/` | la Lame : modèles, texture, icône, sons (`assets_lame.py`) |
| `docs/outils/readme/` | images du README, affiche, icône et aperçu du mod, carte des 9 endroits |
| `docs/outils/zone/` | aperçus de la zone du crash vue comme dans le jeu (cratère, aire, baraque, porte et couloir, camp entier, guérite et mirador), tirés du vrai plan du mod |
| `dev/jdis.py`, `dev/pz_tiles.py` | lecture du code du jeu (jar) et des tuiles, sans décompilateur |
| `dev/kahlua_limits.py` | compte les variables locales de chaque fonction comme Kahlua (plus de 200 : fichier refusé en mode debug) |
| `dev/cartes/mods_de_carte.py`, `docs/mods_de_carte.md` | mods de carte connus et les endroits du site qu'ils recouvrent (recherche du 01/12/2026) |
| `docs/soucoupe.md`, `docs/coeur.md`, `docs/convoi.md` | fonctionnement et preuves de la soucoupe, du Cœur et du convoi (avec la fiche du modèle Blender) |
| `docs/plan_0.1.md` | cahier des charges de la 0.1.0 (historique : les nombres de zombies ont changé depuis) |

Installer pour tester : lien symbolique `~/Zomboid/Workshop/KnoxVisitor` → `mod/`.

Tests : `lua dev/test_site.lua`, `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media`,
`lua dev/test_blade.lua`, `lua dev/test_saucer.lua`, `lua dev/test_core.lua`, `lua dev/test_pilote.lua`,
`lua dev/test_balise.lua`,
`lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor` ; ajouter `--mutations`.
Avant chaque version : `python3 -I dev/kahlua_limits.py mod` (doit finir sans ❌).

Régénérer les ressources :

```sh
blender -b --factory-startup -P dev/blender/soucoupe.py -- tout   # soucoupe : sources, texture, .blend, rendu_cratere/soucoupe.png, ~3 min
python3 -I -B dev/soucoupe/refaire.py --camion      # découpe soucoupe + camion (+ docs/images/*_controle.png), ~1 min
blender -b --factory-startup -P dev/blender/convoi.py -- tout   # convoi (avec la moitié B) : FBX, textures, .blend, rendu_convoi/tracteur.png, ~1 min
python3 -I -B dev/blender/convoi_mesures.py         # convoi : KV_Convoy.txt contre les mesures des modèles
python3 -I -B dev/coeur/fabrique_coeur.py           # le Cœur
python3 -I -B dev/cartes/balise.py                  # les points du copilote (KV_BeaconSpots.lua), ~10 s ; --verifier
python3 -I -B dev/son_balise.py                     # le bip de la balise (KV_BeaconBeep.wav)
python3 -I -B docs/outils/lame/assets_lame.py --visuels   # la Lame
# Rayon, charge, papiers : commandes dans docs/outils/visuels/README.md
```

Régénérer les images du README (`K` = dossier `scripts` du skill pz-mod-docs, `M` = dossier `media` du mod) :

```sh
K=~/.claude/skills/pz-mod-docs/scripts; M=mod/Contents/mods/KnoxVisitor/42/media
X=$M/models_X/KnoxVisitor; T=$M/textures/KnoxVisitor
# camion, Cœur, plans S/M/L, affiche + aperçu + icône du mod (~2 min) ; cratère et soucoupe : soucoupe.py (Blender)
# fonds Blender de l'affiche et de l'icône (dev/blender/rendus/affiche_fond.png, icone_fond.png, ~10 s) :
blender -b --factory-startup -P dev/blender/soucoupe.py -- affiche
python3 -I -B docs/outils/readme/images_readme.py . docs/images camion coeur plans affiche
python3 -I -B $K/render_x.py $X/VisitorRay.x $T/VisitorRay.png docs/images/rendu_rayon.png --views trois --size 640x420 --ss 3 --crop
python3 -I -B $K/render_x.py $X/VisitorRay.x $T/VisitorRay.png docs/images/tourne_rayon.png --turntable 36 --size 320 --ss 2 --ms 70 --colors 256
python3 -I -B $K/render_x.py $X/KV_Blade.x $T/KV_Blade.png docs/images/rendu_lame.png --views trois --size 640x420 --ss 3 --crop
python3 -I -B $K/render_x.py $X/KV_BladeLit.x $T/KV_Blade.png docs/images/rendu_lame_allumee.png --views trois --size 640x420 --ss 3 --crop --glow 0.9
python3 -I -B $K/png_tools.py upscale $M/textures/Item_KV_VisitorRay.png docs/images/icone_rayon.png 4   # idem pour les autres icônes
python3 -I -B $K/png_tools.py sheet docs/images/icones.png $M/textures/Item_KV_{VisitorRay,VisitorRayCharge,VisitorBlade,VisitorCore}.png --cols 4
python3 -I -B $K/png_tools.py sheet docs/images/icones_papiers.png $M/textures/Item_KV_{TVListing1954,PawnTicket,ArmyMemo,JulietReport,VisitorJournal,NameBadge,RadioLog}.png --cols 7
# zone du crash vue comme dans le jeu (zone_cratere.png, zone_aire.png, zone_baraque.png ; sprites des .pack du jeu)
python3 -I -B docs/outils/zone/zone_apercus.py $M docs/images
# la porte grande ouverte et le couloir (zone_entree.png), le camp entier (zone_camp.png), la guérite et le mirador
# (zone_batiments.png) ; véhicules en volumes
python3 -I -B docs/outils/zone/zone_camp.py $M docs/images
# carte des 9 endroits (site_endroits.png) et plan de chaque endroit (site_endroits_A.png … _I.png)
python3 -I -B docs/outils/readme/site_map.py $M $K docs/images/site_endroits
# carte et plans du butin : pz_where.py --loot $M/lua/server/KnoxVisitor/KV_LoreLoot.lua --json, puis
# pz_map.py --point x,y,z,"Libellé" … --by-label --out docs/images/ou_trouver.png (adresses du tableau ci-dessus)
```

## Sources et outils

Tout ce sur quoi le mod s'appuie. Quand les sources se contredisent, c'est le code du jeu qui a raison.

### Ressources de tiers incluses

Aucune. Tous les modèles, textures, icônes et sons sont faits par les outils du dépôt (Python standard, et Blender
5.3.0 pour le convoi, la petite cage de sa remorque comprise (0.2.1), et la soucoupe ; le corps d'homme du jeu,
`models_X/Skinned/MaleBody.x` et `textures/Body/MaleBody01.png`, n'est posé que dans les rendus de la soucoupe et des
maquettes de la cage pour l'échelle, jamais copié). Les sons du
Rayon et de la Lame viennent des sons synthétisés de Retro Ray Gun et de Ray Saber (même auteur). La charge posée au
sol utilise le maillage de la pile du jeu ; les pick-up camouflés et les tenues à nous (du pilote, de 0.1.0 à 0.4.0 des soldats) sont des copies des scripts du jeu ; depuis la 0.4.1, les soldats portent la tenue `ArmyCamoGreen` du jeu elle-même
(permis par le § 2.1 des conditions de The Indie Stone). **La combinaison NBC de l'armée (0.4.0)** réutilise par son nom
le maillage de la combinaison du jeu (`Bob_Hazmat`, `Kate_Hazmat`) ; sa texture et son icône sont celles du jeu
(`textures/Clothes/Hazmat/Hazmat_Yellow.png`, `Item_Hazmatsuit` de `texturepacks/UI2.pack`) repeintes en kaki-olive par
`dev/blender/tenue_nbc.py` (gants, bottes, visière, logo effacé, poussière) : ce sont les seuls fichiers du mod faits à
partir de fichiers du jeu (même § 2.1). Le bip de la balise (0.5.0) est synthétisé par `dev/son_balise.py` ; la Balise de
détresse reprend, par leur nom, l'icône et le modèle du talkie-walkie de l'Armée américaine du jeu
(`WalkieTalkieMilitary`, `WalkieTalkieUSArmy`). Le mod utilise aussi, par leur nom, des sons, des tuiles et
des objets du jeu, sans livrer aucun autre fichier du jeu ; le convoi se sert, par leur nom, des briques de pièces, des sons
de moteur et des calques de rouille, de bosses et de sang des véhicules du jeu. Les aperçus de la zone du crash
(`docs/images/zone_*.png`) sont dessinés avec les tuiles du jeu installé, comme une capture d'écran : ils sont dans le
dépôt, pas dans le mod.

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
| Convoi : un véhicule n'est jamais plus clair que sa texture (lumière bornée à 1, puis `col *= lumière`) ; `forcedColor` ne repeint que les texels d'alpha < 255 (et les bosses) ; masque noir = zone « Roof » (ni feu, ni reflet de vitre) : la moitié B trop claire venait de la valeur de sa texture (0.4.0) | `media/shaders/vehicle.frag` |
| Convoi : script du véhicule (échelle, roues, attaches, passagers, masque et feux) | `VehicleScript.Load`, `Loaded` ; `BaseVehicle.updateTransform`, `getAttachmentLocalPos`, `getPassengerLocalPos`, `updateLights` ; `media/shaders/vehicle.frag` ; scripts `media/scripts/generated/vehicles/` (pick-up, remorque, briques `template_*.txt`) |
| Convoi : attelage par le serveur, joueur qui arrive plus tard, sauvegarde | `BaseVehicle.canAttachTrailer`, `addPointConstraint`, `tryReconnectToTowedVehicle`, `save` @756-814 ; `VehicleManager.attachTowing` ; `VehicleTowingAttachPacket`, `VehicleTowingStatePacket` ; `GameServer.sendInitialWorldState` (appelé par `ConnectPacket.parse`) ; `ISVehicleTrailerUtils.lua:3-18` |
| Convoi : un seul maillage par modèle | `ProcessedAiScene.processAiScene`, `findMesh` |
| Convoi : pneus rayés de l'atlas en jeu (0.4.0) — un FBX statique donne les uv à l'attribut 2 + k (pas de tangente), le shader `vehiclewheel` statique les lit à l'attribut 3 (roues vanilla en `.txt` : position, normale, tangente, uv) ; un attribut absent garde le tampon du modèle d'avant ; textures de véhicule sans mipmaps, bilinéaires, réduites par `maxVehicleTextureSize` (512 par défaut) | `ImportedStaticMesh.processAiScene` @35-95, @276-339 ; `VertexBufferObject.<init>(VertexPositionNormalTangentTexture[], int[])` @42-87, `BeginDraw` @39-298, `FinishDraw` @0-44 ; `ShaderUnit.attach` @57-100, `ShaderProgram.getRootVertFileName` @0-43, `ModelScript.<init>` @7-9 ; `media/shaders/vehiclewheel_static.vert`, `vehicle_static.vert` ; `BaseVehicle.LoadVehicleTexture` @0-24, `ModelManager.loadModelInternal` @54-97, `TextureID.generateHwId` @66-264, `limitMaxSize` @31-105, `Core.<init>` @1245-1256 ([docs/convoi.md](docs/convoi.md#les-pneus-et-le-shader-vehiclewheel)) |
| Tenues du mod en sous-vêtements (0.4.1) — chaque GUID de vêtement est préfixé par le mod qui le déclare ; une tenue de mod cherche ses vêtements avec le préfixe du mod ; un vêtement du jeu non déclaré dans le `fileGuidTable.xml` du mod est sauté sans message ; culotte au hasard avant la tenue, rien dans 29 % des cas | `ZomboidFileSystem.loadFileGuidTable` @54-61, @174-219 ; `FileGuidTable.setModID` @27-38 ; `OutfitManager.parse` @87-110, `getClothingItem` @0-13 ; `ClothingItemReference.setModID` @0-46, `randomize` @75-92 ; `HumanVisual.dressInOutfit` @236-248 ; `IsoZombie.dressInNamedOutfit` @68, @86-96 ; `UnderwearDefinition.addRandomUnderwear` @14-25 |
| Soucoupe 0.2.0 : ce que voit la caméra du jeu (d'en haut, 30° vers le bas : une face qui regarde plus de 60° sous l'horizontale n'est jamais vue ; aucune ombre portée sur le modèle, d'où la lumière d'appoint sans ombre des rendus) | `IsoUtils` (écran x = (x − y) × 32, écran y = (x + y) × 16), `IsoObjectModelDrawer.renderMain`, `media/shaders/basicEffect.frag` (lumière par les normales des sommets, une seule texture) ([docs/soucoupe.md](docs/soucoupe.md)) |
| Convoi : format FBX, axes, échelle et côté gauche des modèles de véhicule | FBX vanilla étudiés dans Blender, rien copié (`dev/blender/calibrage.py`) : `models_X/vehicles/ModernCarWithDoors_Martin.fbx`, `Vehicles_PickUpVan.fbx`, `vehicle_livestocktrailer.fbx`, `vehicle_utilitytrailer.fbx`, `SportsCarWithDoors.fbx`, `ModernCarWithDoors.blend` ; leurs scripts `scripts/generated/vehicles/vehicle_car_modern_martin*.txt`, `vehicle_pickupvan_*.txt`, `vehicle_trailer*.txt` ; masques `textures/Vehicles/vehicle_carmodern_mask.png`, `vehicle_pickuptruck_mask.png` |
| Convoi : nom affiché | `ISVehicleMenu.getVehicleDisplayName` (`ISVehicleMenu.lua:866-868`), `ISVehicleMechanics.lua:1155` |
| Barrage de police (0.4.0) : les tuiles | cônes « Road Cone » `street_decoration_01_26` (petit) et `_27` (haut) : `HitByCar`, `MinimumCarSpeedDmg = 5`, ni `solid`, ni `solidtrans`, ni `StopCar` (un véhicule les renverse) ; barrière de chantier « Road Block » `construction_01_8` (`Facing = S`) et `_9` (`Facing = E`), `solidtrans` ; muret de sacs `carpentry_02_13` (`HoppableN`, `WallNTrans`) et `_12` (`HoppableW`, `WallWTrans`) ; écartés : blocs de béton `street_decoration_01_28`/`29` (`StopCar`) (`media/tile_definitions`, `dev/pz_tiles.py`) |
| Barrage de police : la voiture et les tenues | `CarLightsKST` (`media/scripts/generated/vehicles/regionalPoliceVehicles/vehicle_car_lights_kst.txt` : modèle `Vehicles_CarLights_NoRandom`, texture `vehicle_carlights_kst`, `zombieType = PoliceState`, pas de `template!`) ; nom affiché `IGUI_VehicleNameCarLightsKST` (« State Trooper Chevalier Nyala », FR « Chevalier Nyala de patrouilleurs » : `Translate/EN` et `FR/IG_UI.json`) ; `VehicleScript.Load` @1607-1627 (`neverSpawnKey`), @1722-1795 (`template` → `LoadTemplate` @89-537 ; `template!` → `Load` du modèle), `Loaded` @0-43 (extents × échelle du modèle) ; pick-up `PickUpTruck` (`vehicle_pickuptruck.txt`, extents) ; tenue `PoliceState` (hommes et femmes, `media/clothing/clothing.xml`) |
| Convoi : la physique du véhicule | `VehicleScript.Load` (lignes lues dans l'ordre) → `LoadTemplate` @537 → `copyPhysicsFrom` @1-44 (un `template = X` entier efface les `physics box` écrites avant et remet `useChassisPhysicsCollision` à vrai) ; `VehicleScript.toBullet` @183-300 (roues attachées à roue.y + model.y + repos, centre de masse compté × 0 ; masse, ressorts, frottement envoyés au moteur physique, pas de force maximale de suspension) ; `BaseVehicle.getAttachmentLocalPos` @1-52 et `getPassengerPositionWorldPos` @0-43 (le décalage du modèle s'ajoute aux attaches et aux places, pas aux boîtes ni au centre de masse) ; `BaseVehicle.addPointConstraint` @183-284 (« Trailer » dans un des noms : attache rigide `Bullet.add6DofConstraint`, tangage ±45°, lacet ±90°, roulis ±3°) |
| Convoi : les virages serrés (0.5.0) | `VehicleScript.toBullet` @349-588 (`centerOfMassOffset` écrit seulement comme centre de la boîte du châssis ou de la boîte `extents`) ; `CarController.<init>` @240-285 (`Bullet.addVehicle` : position, rotation, nom) ; `BaseVehicle.updateBulletStats` @193-502 et `updateBulletStatsWheel` (par roue : pneu, gonflage, frottement, amortissement et compression de la pièce `Suspension`) ; `BaseVehicle.addPointConstraint` @216-348 (`Bullet.add6DofConstraint` : pivots = attaches + décalage du modèle, translation bloquée, angles ±45° / ±90° / ±3° ; souple 2 s puis ERP 0,2 : `checkTrailerAttachTime` @58-83) ; `CarController.updateTrailer` @0-290 (rien d'autre que moteur 1e-4, frein 0, braquage 0) ; `canAttachTrailer` @125-150 (distance en x et y seulement) ; symboles de `libPZBullet.dylib` (`nm` : `btGeneric6DofConstraint`, `btRaycastVehicle`, pas de `calculatePrincipalAxisTransform`) ; sens des angles : `btGeneric6DofConstraint::calculateAngleInfo` et `btRaycastVehicle` de Bullet ([bullet3](https://github.com/bulletphysics/bullet3), force de suspension bornée à 6 000 N par défaut) ; attaches « trailer » des 26 véhicules du jeu qui en ont une (`media/scripts/generated/vehicles`) ; journaux du joueur du 03/12/2026 (`~/Zomboid/Logs/*DebugLog.txt`, lignes `convoy near` et `convoy enter`) et sa vidéo |
| Convoi : monter dans le tracteur | touche E → `IsoPlayer.enterExitVehicle` → `OnUseVehicle` → `VehicleUtils.OnUseVehicle` (`media/lua/server/Vehicles/Vehicles.lua:1341`, `getBestSeat` renvoie toujours -1 en 42.22.2) → `Vehicles.Use.Door` (`:816`) → `ISVehicleMenu.onEnter` / `processEnter` / `onEnterAux` (`media/lua/client/Vehicles/ISUI/ISVehicleMenu.lua:1374-1484`) ; la marche jusqu'au siège vise l'étage `plancher(origine.y / 2,449)` sans marge (`PathFindBehavior2.pathToVehicleSeat` @506-526) ; un échec vide la file sans message (`ISPathFindAction:update`, `ISBaseTimedAction:stop`) ; `ISEnterVehicle.start` ne fait rien à plus de 2 cases de la place « outside » |
| Barrage de police : où est la route | `.lotheader` / `.lotpack` de `media/maps/Muldraugh, KY` autour des 10 raccords (`dev/cartes/raccords.py` → `dev/cartes/raccords_carte.lua`) : le premier point de chaque piste est la case de la route la plus proche de la piste (routes goudronnées de 5 à 8 cases à A-H, chemin de terre de 8 cases à I) ; aucune eau, aucun bâtiment, aucun objet du jeu sur la place du barrage ; des arbres à A et E (enlevés) |
| Construction au chargement, marque par case | événement `LoadGridsquare` (`IsoChunk.doLoadGridsquare`) ; `IsoGridSquare.save` @577-608, `load` @1083-1105 |
| Sol du cratère : tuiles et côtés des fondus (0.1.2) | `media/tile_definitions` (`newtiledefinitions`, `tiledefinitions_erosion`, contrôlées par `dev/pz_tiles.py`) : terre `blends_natural_01_64/69/70/71`, argile `96/101/102/103` (fondus `97`-`111`), mottes `120`-`127` (`FloorAttachmentN/W/E/S`), brûlé `floors_burnt_01_16`-`31` (`FloorAttachment*`), taches `overlay_grime_floor_01_12`-`15`, `21`-`23` ; objets `d_generic_1_*` (`Twigs`, `4Stones`, `FlatStone`, `Stone2`, herbe sèche) |
| Bords de la piste : la règle des chemins de terre de la carte (0.4.0) | les 4 065 `.lotpack` de `media/maps/Muldraugh, KY` lus case par case (lecteur en lecture seule de l'étude du site, `IsoLot.load`) : 343 151 cases de terre `blends_natural_01_64/69/70/71` portent une demi-case d'herbe (`17`-`20`, `33`-`36`, `49`-`52`), 6 479 cases une demi-case de terre (`65`-`68`) ; chemin en diagonale en 10012-10026 × 9194-9202 (`64 + 52`, `64 + 51`) ; côtés des demi-cases : propriétés `FloorAttachmentN/W/E/S` (`dev/pz_tiles.py`) |
| Un fondu ne se décale ni ne se teinte case par case | `IsoObject.AttachExistingAnim` (décalage et teinte écrits dans l'`IsoSprite` partagé, lu avec `dev/jdis.py`) |
| Aire : grille rouillée accrochée sur la terre | `industry_01_38` (`solidfloor`, `transparentFloor`, `FootstepMaterial = Metal`) ; taches `overlay_grime_floor_01_27`, `32`, `33`, `40`-`42`, `44` ; `IsoObject.renderAttachedSprites`, paquet `UpdateItemSprite` |
| Baraque : panneaux militaires olive | `location_military_tent_01_0` (`WallW`), `_1` (`WallN`), `_2` (`WallNW`), `_3` (`WallSE`, le pilier), `_8`/`_9` (fenêtres), `_10`/`_11` (portes) |
| Toit plat posé par le serveur à z = 1, caché quand on entre | tuile de sol `industry_trucks_01_38` (`solidfloor`) ; `ISBuildIsoEntity.lua:528-537`, `ISWoodenFloor.lua:6-8`, `buildRecipeCode.lua:282-299` ; `FBORenderCutaways$OrphanStructures.calculateOrphanStructureSquare`, `shouldCutaway`, `FBORenderCutaways.shouldRenderBuildingSquare`, `IsoGridSquare.getPlayerBuiltFloor`, `IsoCell.GetBuildingsInFrontOfCharacter`, `IsoGridOcclusionData` ; chez le joueur `IsoObject.loadFromRemoteBuffer` (`IsoCell.EnsureSurroundNotNull`), `AddItemToMapPacket.processClient` ; Umbrella : `IsoGridSquare.addFloor`, `EnsureSurroundNotNull`, `RecalcAllWithNeighbours`, `IsoCell.createNewGridSquare`, `IsoWorld.isValidSquare` |
| Finition du camp (0.1.2) : la référence | le camp de l'armée du barrage de la Dixie Highway (Route 31W) à l'entrée sud de Louisville, x 12455-12605, y 4165-4362 (cellules 48-49 × 16-17 ; `.lotheader`, `.lotpack`, `streets.xml` de `media/maps/Muldraugh, KY`) : grillage de chantier doublé d'un muret de sacs, gabion toutes les 3 cases, panneaux accrochés au grillage, petits cônes toutes les 3 cases le long de l'approche, désordre contre les structures (7,5 objets pour 1 000 cases), aucun bloc de béton ; ordre des tuiles d'une case (12504,4238 : grillage puis gabion) ; barbelé sur piquets (13985,4707 : poteau toutes les 3 ou 4 cases, coin, bout) ; cabine de WC (12458,4227) ; panneaux sur un grillage ou un mur (2542,10948 ; 1483,5518 ; 12217,1311) |
| Finition du camp : les tuiles | grillage de chantier `fencing_01_88`/`_89` (`WallNTrans`), `_90`/`_91` (`WallWTrans`), coin `_92`, tous `CantClimb` ; barbelé sur piquets `fencing_01_20`/`_21`, avec poteau `_16`/`_17`, coin `_18` (`HoppableN`/`W`), poteau seul `_19` ; muret de sacs `carpentry_02_13` (`HoppableN`), `_12` (`HoppableW`), coin `_14`, `IsLow` ; gabion `fencing_01_96`/`_97`/`_100` (« Military Barrier », `solidtrans`) ; montant du grillage du poste `fencing_01_61` (le grillage brûlé `fencing_burnt_01_*` n'est plus posé depuis la 0.4.0) ; cabine de WC `fixtures_bathroom_02_20` (`WallW`), `_21` (`WallN`), `_22` (`WallNW`), `_23` (`WallSE`), encadrement `_10`/`_11` (`DoorWallW`/`N`), WC chimique `_4`/`_5`/`_14`/`_15` (`Facing` S, E, W, N) ; panneaux `location_military_generic_01_16`-`_21` (`Facing S`) et `_24`-`_29` (`Facing E`), `MoveType = WallObject` ; tables pliantes `furniture_tables_high_01_48`-`_51`, chaises pliantes `furniture_seating_indoor_01_60`-`_63` ; caisses `location_military_generic_01_0`/`_1`/`_8`/`_9` (`militarycrate`), fûts `_6`/`_14`/`_15` ; fût de balisage `street_decoration_01_27`, petit cône `_26` ; désordre `trash_01_*`, cartons `trashcontainers_01_24`/`_26`/`_27`, palettes `construction_01_5`, `location_military_knox_01_0`, pneus `location_business_machinery_01_40`/`_48`, petit groupe électrogène `appliances_misc_01_0` (`media/tile_definitions`, `dev/pz_tiles.py`) |
| Guérite et mirador (0.1.3) : la référence | le barrage de la Dixie Highway à l'entrée sud de Louisville (`.lotheader`, `.lotpack` de `media/maps/Muldraugh, KY`) : la guérite préfabriquée en x 12502-12515, y 4351-4364 (5 × 4 cases, murs de remorque `location_trailer_01_24`-`35`, fenêtres grillagées `walls_commercial_01_40`/`41` et `location_shop_mall_01_18`/`19`, toit plat `roofs_03_55` à z = 1) ; le mirador métallique en x 12526-12530, y 4345-4350 (vue 12521-12535 × 4340-4355 ; le même aux barrages de 1514,5619 et 15649,3942) : deux volées, coursive à z = 1 et 2, cabine à z = 2, toit à z = 3 |
| Guérite et mirador : les tuiles | guérite `industry_trucks_01_0` (`WallW`), `_1` (`WallN`), `_2` (`WallNW`), `_3` (`WallSE`), `_8`/`_9` (`WindowW`/`N`), `_10`/`_11` (`DoorWallW`/`N`), grilles `location_shop_mall_01_18`/`19` (`WallWTrans`/`NTrans`), crasse `overlay_grime_wall_01_16`/`17`/`40`/`41`, sol `floors_interior_tilesandwood_01_18`, toit `roofs_03_55` (`solidfloor`), lampe `lighting_outdoor_01_32`/`33`/`36`/`37` (`WallObject`) ; mirador : pieds `constructedobjects_01_68`-`71` (`WallWTrans`/`NTrans`, `Hoppable`), socle `walls_detailing_01_88`-`91`, marches `fixtures_stairs_01_3`/`4`/`5` (`stairsBW`/`MW`/`TW`), rampes et garde-corps `fixtures_railings_01_48`-`61`, caillebotis `industry_01_37`/`38` et tôle `industry_01_7` (`solidfloor`), bandeau `industry_01_29`, cabine `industry_trucks_01_5`/`6`/`48`, cadres sans vitre `walls_commercial_01_60`/`61`, encadrement `_26`, pilier `_115`, comptoirs `fixtures_counters_01_56`-`63`, écrans `security_01_0`/`4`, radio `appliances_com_01_11`, toit `floors_interior_tilesandwood_01_18` (`media/tile_definitions`, `dev/pz_tiles.py`) |
| Escalier posé par le serveur = escalier de la carte | `IsoWorld.LoadTileDefinitions` @936-988 (`IsoObjectType.FromString`, `IsoSprite.setTileType`), `IsoObject.getType` ; `IsoGridSquare.AddTileObject` @72 (`RecalcAllWithNeighbours`), `RecalcProperties` @206-222 (`hasTypes`), `HasStairs`, `getStairs` ; `CellLoader.DoTileObjectCreation` (`IsoDoor` @283, `IsoWindow` @777, `IsoWindowFrame` @882, escalier par `IsoObject.getNew` @1637, @1988, @2420) ; palier et case du dessus : `server/BuildRecipeCode/buildRecipeCode.lua:270-306` ; `PolygonalMap2.squareChanged` |
| Étages vus par un joueur arrivé plus tard ; vue depuis le mirador | `IsoChunk.Save` @277-402 (de `minLevel` à `maxLevel`), `PlayerDownloadServer`, `IsoObject.loadFromRemoteBuffer` @96 (`EnsureSurroundNotNull`) ; `IsoGridSquare.CalcVisibility` @331-372, `LosUtil.lineClear` @53-57 ; `IsoGameCharacter.calculateVisibilityData` (sans l'étage) |
| Caisse K-7 : « déjà donné » enregistré vite | `IsoObject.transmitModData` → `flagForHotSave` → `IsoChunkMap.updateInternal` @400-424, `ServerMap$ServerCell.update` @67-76 |
| ModData global enregistré seulement aux sauvegardes complètes | `GlobalModData.save` (`GameWindow.save` @417, `ServerMap.QueuedSaveAll` @146) |
| Graine du monde lue avant `OnInitGlobalModData` | `WorldGenParams` `getSeed`, `getSeedString` ; `IsoWorld.init` @1949, @1970-2018, @2863 |
| Pièces des bâtiments de toute la carte (mods de carte compris) lues avant `OnLoadedMapZones`, pas avant `OnInitGlobalModData` ; `countRoomsIntersecting` exposé à Lua (0.2.1) | `IsoWorld.init` @2076 (`CreateStep1`), @2863, @3089 (`CreateStep2`), @3251 ; `IsoMetaGrid.countRoomsIntersecting`, `IsoMetaCell.getRoomsIntersecting` (`projectzomboid.jar`, `dev/jdis.py`) ; Umbrella `IsoMetaGrid.lua:44`, `events.lua:1248` |
| Les zones Forest, DeepForest, TownZone, Farm, FarmLand, TrailerPark, Nav et Vegitation de `objects.lua` ne sont pas enregistrées par le Lua du jeu (donc pas lues par le mod) | `media/lua/server/metazones/metazoneHandler.lua` l. 93 |
| Tenue des soldats | `ArmyCamoGreen` (`media/clothing/clothing.xml:491`) ; `OutfitManager` ; `IsoGameCharacter.getBodyPartClothingDefense` |
| Pilote (0.3.0) : sa tenue, objets du jeu seulement | `AirCrew` (`media/clothing/clothing.xml:155-191` femme, `:19919-19953` homme) ; GUID → noms dans `media/fileGuidTable.xml` (`Boilersuit_Flying`, `Hat_SPHhelmet`, `Necklace_DogTag_Male`/`Female`…) |
| Zombies du mod : ordre de `addZombiesInOutfit` ; la fiche de la réserve prend la tenue d'avant l'habillage ; la ligne « Dressed in » de la console est écrite avant l'habillage (0.4.0) | `LuaManager$GlobalObject.addZombiesInOutfit` @129-136, @158-183, @186-302, @305-320 ; `VirtualZombieManager.createRealZombieAlways` @39-44 (`OnZombieCreate`) puis @184-193 (`ZombiePopulationManager.registerZombie` @29-37) ; `packRealZombies` (pas de tenue) ; `removeChunkFromWorld` @277, @366, `virtualizeZombie` @49 |
| Zombie nu : vêtement pas encore chargé, ou tenue sans version pour son sexe (0.4.0) | `IsoZombie.dressInNamedOutfit` @51-67 ; `Outfit.isEmpty` ; `ClothingItemAssetManager.startLoading` (FileTask) ; `IsoZombie.clothingItemChanged` @5-71 ; `IsoGameCharacter.setAddedToModelManager` @36 ; `ModelManager.Add` @85, @246 ; `PersistentOutfits.pickOutfitFemale` @12-17 ; `IsoZombie.dressInPersistentOutfitID` @0-43 ; `PersistentOutfits.applyOutfit` @0-70 ; Ghillie seulement dans `<m_MaleOutfits>` du `clothing.xml` du jeu |
| Numéro de tenue des joueurs en multijoueur (0.4.0) | `ZombiePacket.set` @15-18 ; `NetworkZombieSimulator.parseZombie` @63, @156-164 ; `ModelManager.dressInRandomOutfit` @29-61 |
| Zone `KV_Site` des zombies de la région (0.4.0) : tenue tirée selon la zone, définition ajoutée par un mod, total > 100, zones enregistrées avec la carte | `ZombiesZoneDefinition.init` @12-113, `initZone` @13-50, `initOutfit` @10-104, `getDefinitionZoneAt` @0-163, `pickDefinition` @43-672, `getRandomOutfitInSetList` @36-61, `applyDefinition` @38-50, `dressInRandomOutfit` @8-106, `pickPersistentOutfit` @0-35 ; `LuaManager.RunLuaInternal` @266-267 ; `KahluaTableImpl.rawgetInt` @42-43 ; `VirtualZombieManager.createZombieOutsideWorld` @86-150 ; `IsoWorld.registerZone` @0-18, `IsoMetaGrid.registerZone` @12-204, `getZonesIntersecting`, `removeZone`, `saveZone` @36-69, `loadZone` @70-331 ; `IsoWorld.init` @3117-3123, @3157-3178, @3248-3251 ; `media/lua/shared/NPCs/ZombiesZoneDefinition.lua:1248-1277` (Army : 15 sur 100) ; `metazoneHandler.lua:82-155` ; Umbrella `IsoWorld.lua:270`, `IsoMetaGrid.lua:244`, `:450`, `Zone.lua` |
| Tous les types de militaires (0.4.0) : le masque NBC exclut le casque, les masques et les lunettes ; la combinaison exclut tout masque | `media/lua/shared/NPCs/BodyLocations.lua:129-135` (`FULL_HAT`), `:200-227` (`FULL_SUIT_HEAD`) ; `media/clothing/clothingItems/Hat_NBCmask.xml` ; emplacements des objets dans `media/scripts/generated/items/clothing.txt` (`Hat_Army` : `base:hat`, lunettes : `base:eyes`) |
| Combinaison NBC de l'armée (0.4.0) : copie du vêtement et de l'objet du jeu ; tenue comme `HazardSuit` | `media/clothing/clothingItems/HazmatSuit.xml` ; `item HazmatSuit` (`media/scripts/generated/items/clothing.txt`) ; tenue `HazardSuit` (`media/clothing/clothing.xml:9405` femme, `:28602` homme) ; bouteille d'oxygène par l'étiquette : `ItemCodeOnCreate.onCreateGasMask` (`SCBA` → `createFilterForMask`), recettes `recipes_gasmasks.txt:186-202` (étiquettes `hazmatsuit;scba`) |
| Vêtement d'un mod : texture à `media/textures/` + `textureChoices` + `.png`, cherchée sans majuscules ; GUID relié par le `fileGuidTable.xml` du mod ; modèle au sol d'un autre module cherché dans Base (0.4.0) | `ModelInstanceTextureCreator.addClothingItem` @0-17, @141-150, @235-242 (`ItemVisual.getTextureChoice`, `Texture.getSharedTexture`) ; `ZomboidFileSystem.getString` @18-97 (clé en minuscules, `activeFileMap`) ; `ScriptBucketCollection.getScript` @45-63 ; méthode de Knox Parachute (`KP_ParachutePack.xml`, `fileGuidTable.xml`) |
| Pas de moyen Lua de baisser le nombre de zombies de la région (0.4.0) | `MapCollisionData.init` @317-336 (`LotHeader.getZombieIntensityForChunk` → natif) ; `LuaManager$Exposer` (pas de `LotHeader`) ; `IsoMetaChunk.getZombieIntensity` lu seulement par `IsoChunk.AddCorpses` @30 et `AddBlood` @14 |
| Pilote : une tenue pour les deux sexes, sinon le zombie n'est pas habillé | `IsoZombie.dressInNamedOutfit` @21-50 (`OutfitManager.FindFemaleOutfit` / `FindMaleOutfit`, rien si la tenue manque) |
| Pilote : à sa mort, `OnZombieDead` part après le remplissage de l'inventaire et avant le cadavre (serveur et solo) | `IsoGameCharacter.die` @15-27 (`Kill` → `onKilled`) puis @56 (`becomeCorpse`) ; `IsoZombie.onKilled` @38-45 (`DoZombieInventory`, sauf chez un joueur) puis @48-52 (`OnZombieDead`) ; `IsoZombie.DoZombieInventory` @15-33 (sur un serveur, habille d'abord le zombie dans sa tenue), @36-40 (inventaire vidé) ; `IsoDeadBody.<init>` @697-702 (le cadavre prend l'inventaire) ; `DeadCharacterPacket.writeCharacterInventory` @12 → `IsoDeadBody.writeInventory` (envoyé aux joueurs) |
| Pilote : un zombie qui brûle lance `OnZombieDead` une fois de plus | `IsoGameCharacter.ReduceHealthWhenBurning` @229-251 |
| Pilote : sa tenue survit à la réserve de la population, pas sa ModData | `ZombiePopulationManager.removeChunkFromWorld` @275-297 et @364-382 (`n_addZombie(…, getPersistentOutfitID(), …)`) ; retour : `addZombieStanding` @210-220 → `VirtualZombieManager.createRealZombieAlways` @0-16 → `createZombieOutsideWorld` @135-150 (`setPersistentOutfitID`) ; `PersistentOutfits.dressInOutfit` @67-79, `applyOutfit` @64-70 (`dressInNamedOutfit`) ; `IsoGameCharacter.getOutfitName` @0-34 (nom de la tenue du `HumanVisual`) |
| Pilote : une nouvelle tenue décale une fois les numéros de tenue d'une partie en cours | `PersistentOutfits.init` @82-101 (femmes puis hommes), `initOutfitList` @9-62 (tri par nom), `load` @47-85 (seulement les graines) |
| Pilote : lire une case | `IsoGridSquare.getFloor`, `isOutside`, `getRoom`, `isWaterSquare`, `getObjects`, `getVehicleContainer`, `hasModData`, `getModData` (méthodes de `IsoGridSquare.class`) |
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
| Balise (0.5.0) : chaîne de radio créée par un mod, à chaque chargement, pas dans la sauvegarde | `media/lua/server/radio/ISDynamicRadio.lua` (`DynamicRadioChannel.new`, `AddChannel(…, false)`, `OnLoadRadioScripts`, fréquences en kHz) ; `ZomboidRadio.Init` @57-93 (joueur : s'arrête) et @327-347 (événement) ; `ZomboidRadio.Load`, `RadioScriptManager.Load` ; `DynamicRadioChannel.LoadAiringBroadcast` (vide) ; `RadioScriptManager.AddChannel` @4-44, `getRadioChannel` ; options lues avant (`IsoWorld.init` @2154, radio @2839, ModData global @2863) |
| Balise : l'émission, ligne par ligne, et le multijoueur | `ISWeatherChannel.lua` (`RadioBroadCast.new`, `RadioLine.new`, `setAiringBroadcast`) ; `RadioChannel.update` @0-293 (minmod 1,5, maxmod 5 : `RadioChannel.<init>`) ; `ZomboidRadio.SendTransmission` ; `GameServer.sendIsoWaveSignal` @39-111 ; `WaveSignalPacket.processClient` ; `ZomboidRadio.DistributeTransmission` @186-252 (télé seulement pour une chaîne de télé) |
| Balise : radios qui vont jusqu'à 243,0 MHz, réglage par pas de 0,2 MHz | `media/scripts/generated/items/radio.txt` (`MinChannel`, `MaxChannel`, `IsTelevision`, `IsHighTier`) ; `RWMChannel.lua:138`, `ISSliderPanel:setCurrentValue` ; `DeviceData.generatePresets` @582-712 |
| Balise : bip au-dessus du joueur, local ; son local | `IsoGameCharacter.addLineChatElement(String,float,float,float)` → `ChatElement.addChatLine` ; `getWorld():getFreeEmitter`, `playSoundImpl(nom, false, nil)`, `setVolume` (comme la Lame) |
| Balise : objets posés et envoyés ; pile | `IsoGridSquare.AddWorldInventoryItem` (objet, x, y, h) @0-10 → @533-546 `transmitCompleteItemToClients` ; `GameTime.getWorldAgeHours` (heures depuis le début, nuits × 24 + heure − 7) |
| Au plus 200 variables locales déclarées par fonction en mode debug (boucle `for i` = 4, `for k, v in` = 3 + 2) | `org.luaj.kahluafork.compiler.LexState.new_localvar`, `fornum`, `forlist` ; `FuncState.actvarline` (200 cases, indexé par `registerlocalvar`) |
| Langues : une phrase absente dans la langue du joueur reste en anglais ; `ES_MX` et `ES_CL` n'ont pas de langue de base (d'où la copie de `ES`) ; `Mod.json` traduit la description du `mod.info` dans la liste des mods ; un `language.json` dans un mod remplacerait la langue du jeu (le mod n'en a pas) | `Translator.forLanguageStack`, `Translator.tryFillMapFromFile`, `Translator.readModTranslation` (appelé par `ChooseGameInfo.readModInfoAux`), `LanguageFile` (clé `base`), `Languages.loadTranslateDirectory` ; `media/lua/shared/Translate/*/language.json` (aucun n'a de `base`) |
| Langues : le jeu charge lui-même ses polices selon la langue ; la police chinoise (« Noto Sans TC », la même que pour le chinois traditionnel) n'a pas une partie des caractères simplifiés, qui ne sont pas dessinés | `TextManager.Init`, `TextManager.getFontFilePath`, `AngelCodeFont.render` ; `media/fonts/CN/fonts.txt`, `media/fonts/CN/1x/zomboidSmallChinese.fnt`, `media/fonts/RU/fonts.txt` |
| Papiers en chinois : la fenêtre d'un papier n'écrit qu'avec les polices SDF (feuille : police de la mise en page ; vue « texte » : `SdfRegular`, titre `SdfOldBold` ; barre : `SdfRegular`), déclarées seulement dans `media/fonts/EN/fonts.txt` ; aucune n'a de caractère chinois (ni japonais, coréen, thaï, arabe) ; caractère au-delà de la table : « ? », dans la table sans glyphe : rien ; les papiers chinois du jeu (`Translate/CN/Print_Media.json`, 369 textes de feuille en chinois, `Print_Text.json`) ont le même défaut | `ISReadABook.displayPrintMedia` ; `PZAPI/ui/organisms/PrintMedia.lua` (`printMedia.init`, `textNode`), `PZAPI/ui/atoms/Text.lua` (`font = UIFont.SdfRegular`) ; `AtomUIText.loadFromTable`, `updateInternalValues` ; `TextManager.getFontFromEnum` ; `AngelCodeFont` (table de taille id maximal + 1) ; `media/fonts/SdfOldRegular.fnt`, `sdfCaveat.fnt`, `SdfOldBold.fnt`, `sdfRegular.fnt` (0 caractère entre U+4E00 et U+9FFF) |
| Taille d'un papier : retour à la ligne seulement à une espace, quand la largeur atteint `autoWidth` ; hauteur de ligne = `lineHeight` de la police × `scaleY` ; `^` = ligne suivante dans la mise en page | `AtomUIText.updateInternalValues` (1re boucle), `AngelCodeFont$CharDef.getKerning` ; `PZAPI/ui/organisms/PrintMedia.lua` (`^`) ; `lineHeight=41` des polices SDF |
| Conseils de chargement : une seule ligne, centrée, sans retour à la ligne, police `NewMedium` ; à 1080 lignes en taille automatique, polices « 1x » | `GameLoadingState.doQuickTips` (`TextManager.DrawStringCentre`), `loadQuickTipList` ; `Core.getOptionFontSizeReal`, `TextManager.Init` |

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
| [Tesla Semi pour B42](https://github.com/Minidoracat/MinidoracatTeslaFor42), Minidoracat (GitHub, licence MIT) et [bus Citaro](https://github.com/kipavy/pz-citaro), kipavy (GitHub, licence MIT) | lus seulement (0.4.0) : un tracteur et sa semi-remorque qui roulent attelés en B42 (masses 1 250 et 400, peu de poids sur le pivot, boîtes après les templates) ; mesures en jeu du bus : au-delà de 1,8 à 1,9 t sur 4 roues, la caisse s'affaisse. Ont mis sur la piste des deux pannes du convoi, revérifiées dans le jeu |
| Mods de véhicules de KI5 : [M911](https://steamcommunity.com/sharedfiles/filedetails/?id=2618213077) (2618213077), [Trailers!](https://steamcommunity.com/sharedfiles/filedetails/?id=3330403100) (3330403100), [that DAMN Library](https://steamcommunity.com/sharedfiles/filedetails/?id=3171167894) (3171167894), [P19A](https://steamcommunity.com/sharedfiles/filedetails/?id=2566953935) (2566953935), [M998](https://steamcommunity.com/sharedfiles/filedetails/?id=2642541073) (2642541073) | lus seulement (rien exécuté, rien copié ; leurs pages demandent une permission) pour comprendre l'organisation d'un camion à remorque en B42 : essieux entiers dessinés sur une roue physique, roues physiques en quinconce, semi-remorque attelée à la sellette, boîtes de collision ; le convoi de la 0.2.0 (modèles, textures, scripts, code) est entièrement à nous et ne dépend d'aucun d'eux |

### Outils

| Outil | Rôle |
|---|---|
| `dev/test_*.lua` (Lua 5.5), `luac -p` | bancs d'essai hors jeu avec mutations ; syntaxe de tout le Lua |
| `dev/jdis.py` | lire le code du jeu (jar) sans décompilateur (copie de celui de Retro Ray Gun) |
| `dev/kahlua_limits.py` (avec `luac` 5.5) | limite de 200 variables locales par fonction de Kahlua en mode debug |
| `dev/cartes/mods_de_carte.py` | chevauchement des cellules des mods de carte connus avec les 9 endroits |
| `dev/cartes/raccords.py` (0.4.0) | la carte vanilla autour des raccords de la piste sur la route (`raccords_carte.lua`, relu par le banc : rien du barrage sur la route) ; `--verifier` : le fichier est-il à jour avec le jeu installé |
| `dev/cartes/balise.py` (0.5.0) | les points possibles du copilote autour des 9 endroits, lus dans la carte vanilla (`.lotpack`, `.lotheader`, `objects.lua`) et la liste des mods de carte ; écrit `server/KnoxVisitor/KV_BeaconSpots.lua` ; `--verifier` : le fichier est-il à jour avec le jeu installé |
| `dev/son_balise.py` (0.5.0) | le bip de la balise (`KV_BeaconBeep.wav`), par synthèse ; `--verifier` |
| `dev/cartes/verif_endroits.py` | les 9 endroits passent le contrôle « aucun bâtiment à moins de 60 cases » sur la carte vanilla (pas de faux positif) ; relit le rayon dans `KV_Site.lua` |
| `dev/pz_tiles.py` | contrôler les tuiles du jeu utilisées par le site |
| `dev/convoi/virages.py` (0.5.0) | les virages du convoi, trois contrôles par le calcul : ce que mesure l'angle de roulis limité à ±3° de l'attelage (décomposition de Bullet rejouée) ; le centre de masse du moteur physique à l'origine (pentes et hauteurs des journaux du 03/12/2026 contre le calcul, pour les deux hypothèses) ; la plaque du col dessinée contre l'arrière de la cabine dessinée, de 0 à 90° de lacet |
| `dev/check_vehicles.py` (0.4.0) | contrôler les scripts de véhicules du mod : ordre `template` / boîtes, au plus 10 boîtes et 4 roues, une pièce `Tire<roue>` par roue, hauteur de l'origine des véhicules à places, charge par roue (seul et attelé ; 0.5.0 : centre de masse à l'origine, moments de roulis où une roue arrive au plafond et où le tracteur attelé n'a plus d'équilibre), attaches citées dans les deux sens ; 0.5.0 : hauteur de l'attelage au-dessus de l'origine du véhicule qui tire, boîtes du tracteur et de la remorque attelés séparées de −90° à +90° de lacet ; modèles au shader `vehiclewheel` en FBX : deux couches d'uv identiques (lecteur de FBX binaire en Python standard) |
| `dev/soucoupe/refaire.py`, `make_camion.py`, `demi_b.py`, `make_saucer.py` | soucoupe et camion : découpe en morceaux par case, camion et sa moitié B, contrôles (`make_saucer.py` : l'ancienne soucoupe Python de la 0.1.x, gardée pour ses outils) |
| [Blender](https://www.blender.org/) 5.3.0 (logiciel libre, GPL ; lancé sans fenêtre : `blender -b --factory-startup`) | modèles 3D du convoi et de la soucoupe : modélisation par script (booléens, épaisseurs, simulation de tissu pour la bâche), dépliage des uv, cuisson Cycles (occlusion ambiante, usure des arêtes), export FBX et `.x`, rendus à la caméra du jeu |
| `dev/blender/soucoupe.py`, `soucoupe_formes.py`, `soucoupe_rendus.py` | soucoupe : modèles léger et détaillé des moitiés A et B, bâche, débris, cuisson, peinture « esprit du jeu », export des sources `.x`, `.blend`, rendus (corps d'homme `MaleBody.x` du jeu posé pour l'échelle, rendu seulement) |
| `dev/blender/convoi.py`, `convoi_tracteur.py`, `convoi_remorque.py`, `convoi_cage.py`, `convoi_commun.py`, `convoi_moitie_b.py`, `convoi_mesures.py`, `rendus.py`, `lecture_modeles.py`, `calibrage.py` | convoi : modèles léger et détaillé (0.2.1 : la cage du plateau arrière de la remorque), cuisson, peinture « esprit du jeu », masque et feux, export FBX, `.blend`, rendus avec le pick-up vanilla pour l'échelle (rendu seulement), contrôle de `KV_Convoy.txt`, calibrage de l'export sur les FBX vanilla ; 0.4.0 : la moitié B de la remorque salie (passes cuites sur la moitié B, peinture en numpy à graines fixes) et sa tôle larmée assombrie (`convoi_moitie_b.py`) |
| `dev/convoi/faire.py`, `convoi_b.py`, `vkit.py`, `vparts.py`, `scene_v.py`, `rendu_rgba.py`, `fbx_txt.py` | convoi : le prototype Python du design B (histoire ; sert à la planche avant/après) |
| `dev/coeur/fabrique_coeur.py` | le Cœur (modèle, texture, icône, image 2D, sons) |
| `dev/blender/tenue_nbc.py` (Blender, `blender -b --factory-startup --python dev/blender/tenue_nbc.py`) | combinaison NBC de l'armée (0.4.0) : texture 256 × 256 et icône 32 × 32 repeintes d'après celles du jeu, mesures dans `tenue_nbc_infos.json` |
| `docs/outils/visuels/`, `docs/outils/lame/assets_lame.py` | Rayon, charge, papiers ; la Lame |
| `docs/outils/readme/images_readme.py`, `plan_site_dump.lua`, `site_map.py` | images du README, affiche, icône, aperçu ; plans S/M/L ; carte des 9 endroits |
| `docs/outils/zone/zone_apercus.py`, `zone_camp.py`, `zone_dump.lua`, `rendu_iso.py`, `spr.py` | aperçus de la zone du crash (cratère, aire, baraque ; porte et couloir, camp entier, guérite et mirador niveau par niveau, avec les véhicules en volumes simples repris des outils de l'étude de la finition) : le vrai plan du mod, posé comme le serveur, dessiné en vue du jeu avec les sprites des `.pack` du jeu installé |
| `pz_where.py`, `loot_chance.py` (skill pz-mod-docs) | pièces de la carte qui tirent chaque liste de butin ; chance exacte par meuble |
| `pz_map.py` (skill pz-mod-docs) | cartes du README, dessinées à partir des fichiers de carte du jeu (`worldmap.xml`, `streets.xml`, `forest.pyramid.zip`) |
| `render_x.py`, `png_tools.py`, `pz_style.py`, `anim_check.swift` (skill pz-mod-docs) | rendus 3D, icônes agrandies, planches, contrôle de l'esprit graphique du jeu, contrôle de l'animation |
| `check_readme.py` (skill pz-mod-docs) | contrôle de ce README |
| `check_translations.py` (skill pz-mod-docs, avec `--game`) | traductions : mêmes clés et paramètres que EN, copies `ES_MX` / `ES_CL`, `Mod.json`, caractères absents des polices du jeu ; papiers absents permis en chinois (polices des papiers sans caractères chinois), tampons déplacés permis |
| [`find_sites.py`](https://github.com/fb1cc8d3/KnoxVisitor-RayGun/blob/v0.3.0/dev/find_sites.py) (Retro Ray Gun 0.3.0) et `make_assets.py` (dépôt [KnoxVisitor-RayGun](https://github.com/fb1cc8d3/KnoxVisitor-RayGun)) ; `make_assets.py` ([KnoxVisitor-RaySaber](https://github.com/fb1cc8d3/KnoxVisitor-RaySaber)) (dépôts privés) | choix des 9 endroits ; sons du Rayon ; sons de la Lame |

### Recherches

Les preuves publiées sont dans [docs/soucoupe.md](docs/soucoupe.md) (soucoupe et camion en modèles de sprite),
[docs/coeur.md](docs/coeur.md) (le Cœur, sa tuile, le feu) et [docs/convoi.md](docs/convoi.md) (le convoi qui roule,
l'attelage, le multijoueur, les modèles Blender, le calibrage de l'export FBX, la fiche du modèle). La zone du crash de la 0.1.2 (cratère, aire, baraque et
toit) vient de deux études du 01/12/2026 (trois versions de chaque, aperçus et mesures de l'esprit graphique du jeu avec
`pz_style.py`) : les tuiles et les preuves retenues sont dans le tableau du code du jeu ci-dessus, et le prototype de la
forme du cratère est porté dans `KV_SitePlan.lua`. La finition du camp vient d'une troisième étude du 01/12/2026
(18 défauts relevés dans les vidéos du joueur, la référence vanilla de Louisville, 14 corrections et trois versions du
cordon et de l'entrée : A « Barbelé de campagne », B « Grillage de Louisville », C « Enceinte militaire ») : le joueur a
choisi B, en demandant une entrée grande ouverte et un couloir libre jusqu'au cratère pour le camion ; les données des
plans viennent de son générateur, repris avec cette demande. La guérite et le mirador viennent d'une quatrième étude, du
01/12/2026 (les références vanilla de Louisville, trois versions : A « Barrage de Louisville », B « Monté dans la
nuit », C « Shelter et tour de chantier », 81 plans contrôlés, preuves dans le code du jeu, prototype du module) : le
joueur a choisi A le 02/12/2026 ; le prototype est porté dans `KV_SiteBuildings.lua`, avec une correction (les meubles
de la guérite sortaient de la guérite quand l'entrée du site regarde l'est ou l'ouest). Le pilote (0.3.0) vient d'une
cinquième étude, du 02/12/2026 (le zombie, sa tenue, sa mort en multijoueur, la réserve de la population, prouvés dans
le jar avec `dev/jdis.py` ; trois versions d'une voile de parachute prise dans les arbres, rendues dans Blender) : le
joueur a choisi « juste un zombie avec l'item parachute dans son inventaire, pas très loin de la zone du crash », non
utilisé, sur un zombie militaire ; la voile n'est pas gardée, et le prototype est réduit à cela dans
`KV_PilotServer.lua` et `dev/test_pilote.lua`. Les tenues de la 0.4.0 viennent d'une sixième étude, du 02/12/2026 (trois variantes de la zone militaire, A, B et C, rendues dans Blender avec les vêtements du jeu, et la texture kaki-olive de la combinaison) : le joueur a voulu « tous les types de militaires », A + B + C ensemble. Les mods de carte qui recouvrent un endroit du site (pages et commentaires du Workshop, API publique de Steam, 01/12/2026) : [docs/mods_de_carte.md](docs/mods_de_carte.md). Le cahier des charges de la version :
[docs/plan_0.1.md](docs/plan_0.1.md).

### Tests en jeu

Le barrage de police (0.4.0) vient des rendus de l'étude « zone militaire » du 02/12/2026 (trois versions : A « Une
voiture et des barrières », B « Barrage complet », C « Contrôle mixte police-armée », dessinées à l'endroit I avec la
carte vanilla, les sprites et les modèles de véhicules du jeu) : le joueur a choisi C. Fichier lu après les essais du 30/11/2026 et du 01/12/2026 : `~/Zomboid/console.txt` (jeu 42.22.2, lignes
`[KnoxVisitor] saucer:`, erreur de chargement de `KV_SitePlan.lua`) ; captures du site de la 0.1.1 prises par le joueur
le 01/12/2026 (aire, cratère, baraque) ; deux vidéos du camp de la 0.1.1 filmées par le joueur le 01/12/2026 (défauts du
cordon, de l'entrée, des sacs, des panneaux, des WC, zombie dans un pick-up). État de chaque essai : [CHANGELOG.md](CHANGELOG.md).

### Droits

© 2026 fb1cc8d3. Tous droits réservés (dépôt privé). Rien n'est repris d'une marque, d'un film ou d'un jeu.
Thanks to The Indie Stone for creating Project Zomboid (https://projectzomboid.com/), which made this possible.
Project Zomboid est un jeu de The Indie Stone ; ce mod n'est pas officiel.
