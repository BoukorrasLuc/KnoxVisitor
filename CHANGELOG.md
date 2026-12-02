# Journal des versions

Légende des tests en jeu : ✅ vérifié · ❌ problème · ⏳ pas encore testé

## 0.1.3 — 02/12/2026

**La guérite et le mirador**, version **A « Barrage de Louisville »** (choisie par le joueur le 02/12/2026 parmi trois :
A « Barrage de Louisville », B « Monté dans la nuit », C « Shelter et tour de chantier ») : une guérite préfabriquée
grise à toit vert à l'entrée du camp, à côté du couloir du convoi, jamais dedans ; en M et L, le mirador métallique du
barrage de Louisville recopié case par case (deux volées, cabine au 2e étage, toit au 3e), près de l'anneau du cratère.

**La zone « LA CHARGE »** du poste d'écoute ne fait plus naître ses zombies contre le camion (trouvé par la fusion de la
0.1.2 dans la branche du convoi, corrigé de la même façon que dans `v0.2/convoi`).

**Les textes de l'histoire** suivent l'histoire canonique validée par le joueur (relecture L3 du 01/12/2026, décisions
1A 2A 3A 4C 5A) : 5 occupants dans la soucoupe, le Cœur dans les objets saisis, un seul nom pour chaque chose en
français, le vouvoiement, la section « La série Knox Visitor » commune aux cinq mods. Ni l'avion ni le pilote : ils
arrivent avec la V2. Le carnet de bord des visiteurs ne se trouve plus que dans la caisse K-7.

### En jeu

- ⏳ 0.1.3 : **la guérite** : grise à toit vert, à côté du couloir, porte côté couloir ; on entre par l'encadrement, le
  toit se cache quand on est dedans ; la radio sur la table, la chaise, le casier ; la lampe au-dessus de la porte ;
  dans les 4 rotations (entrée au nord, à l'est, au sud, à l'ouest), les meubles restent dedans.
- ⏳ 0.1.3 : **le mirador** (M et L) : monter et descendre les deux volées à pied, et en cliquant pour y aller ; les
  zombies suivent dans l'escalier ; la coursive, la cabine et le toit se cachent quand on passe dessous ou derrière ;
  de la cabine, on voit par-dessus les clôtures, les tentes et les véhicules du camp.
- ⏳ 0.1.3 : posés **une seule fois** : quitter et revenir, quitter brutalement (fermer le jeu) et revenir ;
  `console.txt` : `building tower: 150 tiles, 6 steps` et `roof roofGuard: 6 tiles` une seule fois.
- ⏳ 0.1.3 : **à plusieurs** : un joueur connecté voit la guérite et le mirador se poser ; un joueur qui se connecte
  après la construction les voit en entier (étages, escaliers, toits).
- ⏳ 0.1.3 : le couloir du convoi et la porte de 7 cases restent libres (passer en véhicule) ; en L, le pick-up du parc
  a reculé d'une case.
- ⏳ 0.1.3 : au poste (L), les zombies de « LA CHARGE » ne sont plus collés au camion.
- ⏳ 0.1.3 : **les papiers** en français et en anglais : le rapport de la Zone Juliette (5 occupants, 3 sous garde,
  « une boule qui ronronne ») et la note de l'armée (points 4 et 5) tiennent dans la fenêtre d'imprimé ; le programme
  télé parle de la famille Maplewood ; la caisse s'appelle « Pièces à conviction K-7 », le carnet « Carnet de bord
  miniature » ; le nouveau conseil de l'écran de chargement.
- ⏳ 0.1.3 : le carnet de bord ne sort plus des laboratoires, même avec l'option « Papiers de l'histoire dans le
  butin » à 5 ; toujours un dans la caisse K-7.

À essayer : un **nouveau monde** en taille L (puis M, puis S : guérite seule), les points ⏳ ci-dessus et ceux de la
0.1.2 ; à plusieurs, un deuxième joueur qui se connecte après la construction du mirador.

### Ce qui change

**La guérite et le mirador** (nouveau `shared/KnoxVisitor/KV_SiteBuildings.lua`, étape 5c du plan, `P.stepBuildings`,
appelée avant `stepUnits` ; prototype de l'étude « bâtiments militaires » du 01/12/2026 porté sur le code de `main`) :
- les emplacements sont des données : clé `buildings` de chaque taille dans `KV_SiteLayouts.lua` (S : guérite
  u = 4..6, v = 9..10 ; M : guérite v = 14..15, mirador dans le carré u = 11..16, v = 3..8 ; L : guérite v = 21..22,
  mirador u = 13..18, v = 5..10) ; pour leur faire la place, le nid de sacs est de la porte est retiré (sacs, projecteur,
  caisse, déchet ; M : le carton, L : les pneus), le projecteur va contre le mur est de la guérite, et en L le pick-up du
  parc recule d'une case (v = 16 → 15) ;
- **la guérite** tourne avec le plan : intérieur 3 × 2 réservé, sol de carreaux gris sali ; murs en panneaux de remorque
  gris (`industry_trucks_01_0`-`_3`, fenêtres `_8`/`_9`, encadrement `_10`/`_11`), face intérieure ou extérieure choisie
  après la rotation, coin nord-ouest et pilier sud-est du monde, grilles sur les fenêtres du dehors, crasse sur les murs,
  lampe éteinte au-dessus de la porte ; porte côté couloir, sur la case la plus proche de la porte du camp ; table
  pliante et radio de l'armée, chaise, casier vide ; toit plat `roofs_03_55` sali, unité « roof » sur ses 6 cases ;
- **le mirador** est posé tel quel dans le repère du monde (son escalier monte toujours vers l'ouest, comme tous les
  miradors de la carte) ; seul son carré de 6 × 6 tourne ; au sol, sa dalle de tôle, ses pieds et leur socle (posés avec
  les cases) ; les marches et les niveaux 1 à 3 (150 tuiles, dont 59 sols et 6 marches) sont une unité « building »,
  triée par niveau, sols d'abord ; seules les vitres de Louisville deviennent des cadres sans vitre ;
- rien du plan n'est posé sur leurs cases (réserve `building`) ni sur un mur de la guérite (`B.bldEdges`) ;
- **correction du prototype** : ses meubles sortaient de la guérite quand l'entrée du site regarde l'est ou l'ouest
  (largeur et hauteur tournées lues dans le repère local) ; aux 5 endroits concernés (A, C, D, E, F), la table, la
  radio, la chaise et le casier sont maintenant dedans. Hors de cela, le plan est le même que celui du prototype, case
  par case, aux 9 endroits, dans les 3 tailles et les 4 rotations (contrôlé).

**Le serveur** (`KV_SiteServer.lua`) :
- `S.placeBuilding` pose le mirador une fois toutes les cases de son bloc construites : cases de l'étage créées comme
  pour le toit (`isValidSquare`, `createNewGridSquare(x, y, z, true)`, `EnsureSurroundNotNull`), sols par `addFloor` puis
  `transmitCompleteItemToClients` (sauf sur le plancher d'un joueur), marches et objets comme tout le site, case
  au-dessus de chaque marche créée, `RecalcAllWithNeighbours(true)` ;
- **jamais deux fois** : marque `KV_bld` sur chaque case du mirador (enregistrée avec sa case : le mirador peut
  couvrir deux morceaux de carte) ; après un arrêt brutal, seules les cases sans marque sont posées ; le toit de la
  guérite garde `KV_roof` ;
- **pas sur un monde d'avant la 0.1.3** : `S.processSquare` marque `KV_bsq` les cases construites avec la guérite ou
  le mirador ; leur toit et le mirador ne se posent que si toutes leurs cases l'ont (`S.builtWithBuildings`), jamais
  sur l'ancien nid de sacs ni sans pieds ; une case bloquée par un joueur : pas de mirador (journal) ;
- aucun nouveau paquet : un joueur qui arrive plus tard reçoit le morceau de carte avec tous ses niveaux.

**Un monde déjà commencé** (0.1.0 à 0.1.2) : les cases déjà construites ne sont jamais refaites. Si l'entrée ou la
place du mirador étaient déjà construites, rien n'est posé par-dessus ; sinon, la guérite et le mirador viennent avec
leurs cases.

**La zone « LA CHARGE »** (`KV_SitePost.lua`, règle C10, même valeur que `v0.2/convoi`, commit `5bef3b6`) : u = -7 à 0
au lieu de -6 à -1. Toutes ses cases touchaient la place du convoi : ses 4 zombies naissaient contre le camion et la
moitié B en dernier recours (les 32 « zombies contre un véhicule » des 27 plans de la 0.1.2). Il n'y en a plus aucun.

**Les textes de l'histoire** (FR et EN ; corrections M1, M2, M3, M6, m1 à m5, m7 et G1 de la relecture L3, avec le
butin validé par le joueur) :
- **M1, le rapport de la Zone Juliette** : « Occupants : 5 », « 1 mort, 3 sous garde, 1 introuvable » ; les objets
  saisis : « pistolets, lames qui s'allument, une boule qui ronronne » (le Cœur) ; la ligne de Junior raccourcie :
  « Occupant manquant : « Junior » (badge trouvé dans l'herbe). Ne pas tirer. » (FR 810 octets, EN 688 ; 900 au plus) ;
- **M2, la note de l'armée** : point 4 « Pas assez de cellules en stock » (EN « Not enough cells in stock ») ; point 5
  « suivent le même plan » (EN « follow the same plan ») ; le point 1 ne change pas (FR 858 octets, EN 755) ;
- **M3, le résumé du mod** (`mod/workshop.txt`, `mod.info`, README) : la soucoupe tombe sur un poste de l'armée,
  « quelque part dans le comté de Knox » (3 endroits sur 9 sont des champs) ; « Le soir même, les morts se
  relèvent » ; l'armée « tente d'emporter l'épave. L'épave n'est jamais partie. » Les anciennes entrées du journal
  restent telles quelles. `docs/plan_0.1.md` : note « tombée, jamais abattue » ;
- **M6** : « LA FAMILLE MAPLEWOOD. Les Maplewood… » (EN « THE MAPLEWOODS ») à la place des Hollister, une vraie série de
  livres ;
- **m1** : l'infobulle du rapport parle du croquis « de l'endroit » (EN « the spot »), plus d'une clairière ;
  **m2** : la Lame est « une des lames des visiteurs » (EN « One of the visitors' blades ») ; **m3** : un seul nom en
  français : « Carnet de bord miniature » (objet, option de partie, README) et « Pièces à conviction K-7 » (titre de la
  caisse, infobulle du Rayon, option de partie) ; le reçu dit « rangé au casier à armes » ;
- **m4, le vouvoiement**, comme le jeu : « Posez-le, branchez-le et allumez-le » (infobulle du Cœur), « Prenez la lame en
  main » ;
- **m5** : le conseil de chargement n'est plus en double avec Knox Retro Ray Gun : « « Personne ne fait la guerre aux
  morts. » Rapport d'essai n° 14, 1962. » ;
- **m7** (Knox Visitor) : README, Knox Retro Ray Gun 0.4.0 est sortie ; noms longs « Knox … » ; commentaires de
  `KV_Blade.txt` (« métal patiné ») et de `KV_Lore.txt` (« sa femme ») ;
- **G1, la section « La série Knox Visitor »** du README et de `workshop.txt` : la phrase de la série et le tableau à 5
  lignes, mot pour mot ceux des quatre autres mods (copiés de Knox Parachute) ; Knox Visitor y reste le centre de la
  série (les vrais objets sont ici) ;
- **le multijoueur, dit clairement** (README, `workshop.txt`) : un seul crash pour tout le serveur, partagé par tous
  les joueurs (même endroit, même soucoupe, mêmes zombies, même caisse) ; chaque compte reçoit son Rayon et sa Lame ; un
  seul Cœur par monde.

**Le butin** (validé par le joueur) : le carnet des visiteurs (`KnoxVisitor.VisitorJournal`) ne se trouve plus que dans
la caisse K-7 ; la ligne `{ 0.1, "TestingLab" }` des laboratoires est retirée de `KV_LoreLoot.lua` (10 listes de butin
du jeu au lieu de 11). Les cartes « Où le trouver » du README sont refaites sans les laboratoires.

**Images** : nouvelle `docs/images/zone_batiments.png` (l'entrée avec la guérite et le mirador, puis la guérite, le
mirador et le joueur dans la cabine au zoom 100 %) ; `zone_camp.png`, `zone_entree.png` et les plans S, M et L refaits.
Les outils de `docs/outils/zone/` dessinent maintenant les niveaux 1 à 3, niveau par niveau (`zone_dump.lua` sort les
morceaux du mirador) ; les plans montrent la guérite et le mirador (`docs/outils/readme/`).

### Bancs d'essai (hors jeu, Lua 5.5)

| Banc | Résultat |
|---|---|
| `test_site` | 38 cas ✅ (36 avant), 231 mutations tuées sur 231 ✅ (21 nouvelles : 20 pour la guérite et le mirador, 1 pour « LA CHARGE ») |
| `test_lore` | 1 992 vérifications ✅ (le carnet n'a plus d'entrée de butin), 11 mutations tuées sur 11 ✅ (1 nouvelle : le carnet encore dans les laboratoires) |
| `test_effect` | 9 cas ✅ |
| `test_blade` | 11 cas ✅ |
| `test_saucer` | 18 cas ✅ |
| `test_core` | 16 cas ✅ |
| `kahlua_limits.py mod` | 29 fichiers (+ `KV_SiteBuildings.lua`), 128 locales au plus, aucune au-dessus de 200 ✅ |

Nouveaux contrôles de `test_site` (§ 4.5 et § 5.5 de l'étude) :
- **cas « bâtiments, le plan »**, sur 39 plans (9 endroits × S, M, L, et les 4 rotations de chaque taille), chacun
  comparé au même plan sans bâtiments : aucune case ni objet de la guérite ou du mirador dans le couloir du convoi ;
  aucune case réservée ni objet qui prend la case dans la porte de 7 cases ; tout dans le cordon ; ni sur le sol du
  cratère (terre, argile, brûlé), de l'aire ou de la glissade, ni sur une autre réserve ; aucun objet du plan perdu
  (seul le décor du cratère cède sa place), aucun bord changé, tous les zombies ; guérite : intérieur 3 × 2 à sa place
  du repère local, dix segments fermés en panneaux gris, une porte côté couloir sur la case la plus proche de l'entrée
  et la case devant libre (seulement la lampe au-dessus), trois fenêtres grillagées dehors seulement, crasse, pilier au
  sud-est du monde, table, radio sur la table, chaise et casier dedans ; toit : unité « roof » sur les 6 cases de
  l'intérieur seulement, z = 1, tuile de sol ; mirador (M, L ; pas en S) : bloc de 5 × 6 réservé, morceaux dans le bloc,
  triés par niveau (sols d'abord), deux volées de 3 marches (types `stairsBW`/`MW`/`TW` lus dans les tuiles du jeu),
  chaque marche du haut avec son palier, chaque pied libre (au sol) ou sur un sol (à l'étage), niveaux 0 à 3, toit de
  25 cases sur la cabine seulement, près du cratère ; toutes les tuiles connues du jeu ; plan identique d'une
  construction à l'autre ; aucun bord du plan posé sur un mur de la guérite ni dans la guérite (deux murets ajoutés pour
  l'essai) ;
- **cas « bâtiments, le serveur »** : rien du mirador avant que tout son bloc soit construit ; puis chaque morceau une
  fois sur sa case et à son niveau, sols en premier objet, case au-dessus de chaque marche, marques `KV_bld` et
  `KV_bsq` ; arrêt brutal avec le ModData global perdu : rien en double ; arrêt brutal qui perd la moitié ouest du
  mirador (son morceau de carte revient d'avant la pose) : cette moitié est reposée, l'autre pas en double ; une case
  du bloc bloquée par un joueur : ni marche ni étage ; un monde d'avant la 0.1.3 : ni toit de guérite ni mirador, le
  toit de la baraque posé ;
- **intégration** (site L entier en solo, dans l'ordre inverse des fichiers, et sur un serveur avec 2 joueurs) : la
  guérite, son toit et le mirador entier (150 morceaux sur 4 niveaux) chez le serveur, chez les 2 joueurs connectés et
  chez un joueur arrivé après la construction ; les joueurs ne posent rien eux-mêmes ;
- **C10** : aucun zombie contre un véhicule, le camion ou la soucoupe sur les 27 plans ; zone « LA CHARGE » de u = -7
  à 0 ;
- cas existants adaptés : les meubles et les pieds sont permis sur les cases réservées aux bâtiments ; une grille ou une
  crasse sur un mur de la guérite (`over`) ne compte pas comme un bord en double ; 3 casiers fouillés (2 au poste, 1
  dans la guérite) ; une radio de plus sur sa table (la guérite) ; le carré du mirador ne compte pas dans la forme du
  cratère ; le toit de la baraque est cherché par sa tuile (deux unités « roof » maintenant).

Textes : les papiers FR et EN passés aux règles de `test_lore` et de l'outil `verifie_textes.py` de la relecture (4 à 10
lignes, 900 octets au plus, pas de `< > ^ % {`, phrases protégées, mots interdits, aucun avion, pilote ni « abattu ») :
rapport FR 810 octets, EN 688 ; note FR 858, EN 755 ; programme télé FR 720, EN 605 ; conseils de chargement 73 et 65
octets. JSON lus ; mêmes clés en FR et en EN dans les 7 fichiers.

## 0.1.2 — 01/12/2026

**La zone du crash refaite** : le cratère, l'aire pour hélicoptère et la baraque radio, d'après les captures du site de
la 0.1.1 prises par le joueur le 01/12/2026. Pour chacun, trois versions faites avec les tuiles du jeu ; le joueur a
choisi : cratère **B « Terre retournée »**, aire **C « Plaques d'atterrissage »**, baraque **B « Panneaux militaires
olive »** avec un toit plat.

**La finition du camp** : 14 corrections des défauts vus dans les vidéos du joueur du 01/12/2026, et le cordon et
l'entrée en version **B « Grillage de Louisville »** (choisie par le joueur parmi trois), d'après le camp de l'armée du
barrage de la Dixie Highway, à l'entrée sud de Louisville. Avec **la demande du joueur**, qui passe avant l'étude :
« Attention à bien laisser l'espace dans l'entrée de la zone, pour vraiment faire croire que le camion a pu charger la
moitié de l'OVNI. » L'entrée est une porte de chantier grande ouverte, et un couloir libre en ornières va de la piste
jusqu'au cratère.

### En jeu

- ✅ 0.1.1 : le mod se charge et le site se construit (solo, taille L, endroit I, captures du joueur).
- ❌ 0.1.1 : **l'aire pour hélicoptère** était un carré net de 7 × 7 cases de gravier blanc (`blends_street_01_48`,
  le sol le plus clair du jeu après le sable : 1,66 fois plus clair que l'herbe), sans bord ni usure.
- ❌ 0.1.1 : **le cratère** était une dalle de brûlé uni (chaque case de cendre couverte par les 4 moitiés de brûlé),
  avec des **dents noires** sur l'herbe (morceaux de brûlé tournés vers de la terre orange non brûlée, sur les 29 cases
  du bord), des bords durs en escalier, un disque, un anneau et une bande droite ; la glissade près du poste aussi
  (sol brûlé plein).
- ❌ 0.1.1 : **la baraque radio** était faite de parois blanches de remorque (`industry_trucks_01_4/5/6`), **sans
  toit**.
- ⏳ 0.1.2 : le cratère « terre retournée » (forme irrégulière, mottes d'argile, bourrelet, petit cœur brûlé, plus de
  dents noires) ; la glissade et le dortoir avec les mêmes bords.
- ⏳ 0.1.2 : l'aire « plaques d'atterrissage » : la grille rouillée **accrochée** sur la terre s'affiche-t-elle (en
  solo, puis à plusieurs) ? Si non, l'anneau de terre reste.
- ⏳ 0.1.2 : la baraque en panneaux olive, son pilier au coin sud-est, et son **toit** : visible du dehors, caché quand
  on entre (et aussi quand on passe juste derrière la baraque, au nord-ouest), posé une seule fois (quitter et revenir,
  quitter brutalement et revenir), vu par un joueur qui se connecte après coup.
- ❌ 0.1.1 (vidéos du joueur, 01/12/2026, solo, taille L, endroit I) : **le camp**. Le barbelé du cordon est couché sur
  l'herbe, sans poteau, coupé en tirets (des trous voulus par l'étude), sans coin ni bout ; des projecteurs sont plantés
  dans le fil ; les sacs de sable font des tas en escalier ; des panneaux blancs flottent en l'air ; des blocs de béton
  isolés, un contre le pare-chocs du camion ; des cônes seuls ; trois WC nus dans l'herbe, la radio par terre à côté
  d'une longue table blanche ; un comptoir inox et un évier dehors ; quatre tentes au cordeau ; le barbelé passe sous la
  tente jaune ; **un zombie coincé dans la portière d'un pick-up** ; le camion du poste dans les hautes herbes ;
  l'anneau autour du cratère sans porte ni panneau ; une entrée sans forme.
- ⏳ 0.1.2 : **la porte grande ouverte et le couloir** : entrer avec un véhicule par la piste, passer la porte (7 cases)
  et rouler jusqu'au bord du cratère sans rien toucher ; en L, passer aussi la porte du barbelé autour du cratère ; les
  ornières se voient de la piste au cratère. Avec la 0.2.0 (convoi conduisible), refaire le trajet avec le tracteur et
  sa remorque.
- ⏳ 0.1.2 : **le cordon** : le grillage de chantier ne se traverse pas et ne s'escalade pas (on entre par la porte, les
  zombies aussi) ; on enjambe les murets de sacs ; on contourne les gabions ; le barbelé sur piquets autour du cratère
  s'enjambe ; les poteaux sont aux bouts et aux coins ; les battants rabattus se lisent comme une porte ouverte.
- ⏳ 0.1.2 : les panneaux accrochés au grillage (pas en l'air) et lisibles du dehors ; les cabines de WC (on entre par
  l'encadrement, le WC s'utilise) ; la radio sur sa table (camp et baraque) ; le coin repas en tables et chaises
  pliantes ; le désordre contre les tentes et les véhicules ; aucun zombie dans un véhicule.
- ⏳ 0.1.2 : sur une case, les bords d'abord, puis les objets, puis les panneaux (par exemple un gabion contre le
  grillage) : rien ne s'affiche à travers.

À essayer : un **nouveau monde** (taille L, l'endroit vient de la graine ; le debug peut téléporter), puis les étapes
9, 10 et 13 de « À essayer en jeu » de la 0.1.0 ci-dessous, et les points ⏳ ci-dessus. À plusieurs : les étapes 28 à
33, plus un joueur qui se connecte après la construction du poste.

### Ce qui change

**Le cratère « terre retournée »** (`KV_SitePlan.lua`, étapes `stepCraterField`, `stepCraterFloors`,
`stepCraterDecor` ; en-tête § 3a) :
- les listes de cases `ash`, `scorch`, `fringe` et `berm` du cratère sont retirées de `KV_SiteLayouts.lua` ; chaque
  taille a ses réglages `crater = { core, edge, flen, seed }` (S 4,2 / 6,0 / 15 / 1,3 ; M 5,0 / 7,2 / 21 / 2,1 ;
  L 5,6 / 7,8 / 27 / 3,7) ;
- la forme : un champ de distance (ovale étiré vers l'avant, bord ondulé ; sillon dont l'axe ondule, qui s'amincit,
  au bout arrondi) plus un bruit de valeur **fixe** (grille de `KnoxVisitor.hash` lissée, deux échelles), calculés dans
  le repère du plan : la même forme à chaque chargement, sur le serveur comme chez chaque joueur, tournée avec le site ;
  pas de `math.random` ;
- quatre matières : herbe d'origine (halo), argile (bourrelet projeté surtout devant, plaques), terre retournée, brûlé
  (petit cœur, presque tout sous la soucoupe, et le début du sillon). Une case dont les 4 voisines ont une même autre
  matière la prend (2 passes) : aucune case isolée ;
- les bords suivent la règle des chemins de la carte (demi-case pour deux côtés qui se suivent, bande pour un côté, de
  la bonne matière) ; **jamais un morceau de brûlé tourné vers une case non brûlée** ; mottes d'argile à bord
  irrégulier (`blends_natural_01_120` à `_127`) sur l'herbe au bord du bourrelet et sur un tiers de la terre ; taches
  de suie ; cailloux, branches et herbe sèche (`d_generic_1_*`) seulement sur les cases libres ;
- le portage Lua du prototype de l'étude (`crater_gen.py`) donne exactement le même sol sur les 597 cases du cratère du
  site L à l'endroit I (contrôlé case par case).

**La glissade de la moitié B et le dortoir brûlé** (sorte `skid`, poste du site L) : terre et brûlé plein, comme le
cœur du cratère, et leurs cases voisines reçoivent le brûlé tourné vers eux (en 0.1.1 : sol brûlé plein, sans bord).

**L'aire « plaques d'atterrissage »** (M et L) : terre ; sur les 5 × 5 cases du milieu, la grille d'acier rouillée
`industry_01_38` accrochée sur la terre ; l'anneau du bord en terre, avec les moitiés d'herbe aux coins (coupés en
biais) et des bandes ; taches de boue (`overlay_grime_floor_01_27`, `32`, `33`, `40`-`42`, `44`) et d'huile au milieu.

**La baraque « panneaux militaires olive »** (`P.EDGES.wall_canvas`, `KV_SitePost.lua` : `walls = "canvas"`,
`roof = "industry_trucks_01_38"`) :
- murs `location_military_tent_01_0` (W), `_1` (N), `_2` (coin), fenêtre `_9`/`_8`, porte `_11`/`_10` ;
- le pilier `_3` (`WallSE`) ferme le coin sud-est, calculé dans le repère du monde après rotation (étape `stepHuts`) ;
- **toit plat** : la tuile de sol `industry_trucks_01_38` posée à z = 1 sur les 25 cases intérieures, salie de suie
  (dégradés `overlay_grime_floor_01_0/1/8/9` vers l'extérieur, petites taches). C'est une unité « roof » du plan :
  le serveur la pose une fois toutes les cases de la baraque construites (`S.placeRoof`), comme il pose un étage dans
  le jeu vanilla (`createNewGridSquare`, `EnsureSurroundNotNull`, `addFloor`, `transmitCompleteItemToClients`,
  `RecalcAllWithNeighbours`). Jamais deux fois : marque `KV_roof` sur la case du dessous ; le plancher d'un joueur à
  l'étage reste. Le jeu B42 cache ce toit quand on entre (structure « orpheline » : `FBORenderCutaways`).

**Le serveur** : `setFloor` lit l'herbe en décalages (`f.grass` : +1..+4, +8..+15 dans le bloc d'herbe du sol
d'origine) au lieu de côtés.

**Un monde déjà commencé en 0.1.1** : les cases déjà construites ne sont jamais refaites (marque `KV_sq`). Un site à
moitié construit avec l'ancien plan **mélange les deux styles** (ancien et nouveau sol, parois blanches si la baraque
était déjà construite). Le toit se pose quand même, une fois, au-dessus de la baraque. Rien de spécial n'est fait pour
ces mondes : un nouveau monde a tout en 0.1.2.

**La finition du camp** (`KV_SitePlan.lua` : `P.EDGES`, `P.SIGNS`, `P.HESCO`, `P.DECOR`, `P.CRATES`, `P.BARRELS`,
étapes `stepObjects`, `stepEdges`, zombies ; `KV_SiteLayouts.lua` : `walls`, `signs`, `corridor` ; `KV_SitePost.lua`) :
- **C1 poteaux, coins et bouts** : chaque famille de bord a sa tuile avec poteau, son coin et son poteau seul ; règle
  des points (un bout de ligne ou un coin reçoit un poteau ; le poteau seul va sur la case du point, jamais sur une case
  occupée) ; barbelé sur piquets de la carte : poteau toutes les 3 cases (`fencing_01_16` à `_19`) ; montants du
  grillage du poste (`fencing_01_61`).
- **C2 plus de trous au hasard** : le cordon est complet, sauf la porte.
- **C3 sacs de sable = tuiles de bord** (`carpentry_02_13` N, `_12` W, `_14` coin) : murets et nids ; plus de sacs
  posés comme des objets tournés.
- **C4 panneaux accrochés** à un bord, tuile selon le côté **après rotation** (`Facing S` sur un bord N, `Facing E`
  sur un bord W) ; un panneau sans bord n'est pas posé ; une pancarte de 2 cases se lit toujours dans le bon sens.
- **C5 projecteurs** jamais sur une rangée de clôture (celui du poste descend en (25, 45)).
- **C6 gabions** (`fencing_01_96`, `_97`, `_100`) au lieu des blocs de béton ; le barrage du bout de la piste du poste :
  3 gabions et 2 fûts, rien devant le pare-chocs du camion.
- **C7 petits cônes** seulement le long de la piste, dehors, de part et d'autre ; fûts de balisage ailleurs.
- **C8 deux cabines de WC bleues** (L) ; la **radio sur sa table** (camp et baraque : `onTable`).
- **C9 coin repas** en tables et chaises pliantes, un petit groupe électrogène, un carton, un sac poubelle ; plus de
  comptoir, d'évier ni de tables de pique-nique.
- **C10 pas de zombie contre un véhicule**, le camion ou la soucoupe (8 cases voisines), sauf si toute sa zone y touche :
  32 zombies sur 2 700 aux 27 plans.
- **C11 le camion du poste** : 2 colonnes de plus nettoyées à l'ouest (`clear[2]` : u = -8).
- **C12 une clôture ne passe jamais sous un grand objet** (tente) : le bord est retiré, la tente bouche le trou.
- **C13 usure** : caisses grises usées et vertes (4 tuiles), fûts surtout vert foncé.
- **C14 désordre accroché** : déchets, cartons, sacs, palettes, pneus contre les tentes, les caisses et les véhicules,
  jamais sur une clôture ; les quatre tentes du nord de L en quinconce.

**Le cordon B « Grillage de Louisville »** : grillage de chantier à concertina (`fencing_01_88` à `_92`, `CantClimb`)
tout autour ; sur la face de l'entrée, un muret de sacs une rangée derrière, avec un gabion au bout et toutes les 3
cases ; deux nids de sacs adossés au muret (projecteur, caisse, déchet) ; un gabion à chaque coin ; panneaux
« Restricted Area » sur les quatre faces ; en L, un anneau de barbelé sur piquets autour du cratère, avec ses panneaux.

**La demande du joueur : la porte et le couloir** :
- la porte du cordon fait **7 cases** (u = -3 à 3), **grande ouverte**, dans l'axe de la piste ; ses battants (3
  panneaux de grillage de chaque côté) sont **rabattus le long de la clôture, dehors**, un gabion au bout ; panneaux
  « Warning » et « U.S. Army Property » sur les battants ;
- un **couloir libre de 5 cases** (u = -2 à 2) de la piste au bord du cratère (S : v = 8 à 14 ; M : 10 à 19 ; L : 11 à
  26), sans tente, caisse, projecteur, objet, clôture ni véhicule ; ses abords (2 cases de chaque côté) nettoyés ; en
  S et M, 7 cases sont libres ; en L, 5 (les piquets de la porte de l'anneau sont aux bords de ses 7 cases) ;
- des **ornières** sur le couloir (`layout.corridor`, sorte de sol `ruts`) : la terre de la piste, de la boue une case
  sur cinq, des bords irréguliers (une case sur trois à côté, une sur dix plus loin), la même trace dans les 4 rotations ;
- en L, l'anneau du cratère s'ouvre sur 7 cases, dans l'axe du couloir ;
- pour libérer le couloir et ses abords : S, la camionnette passe de u = -3 à u = 10 (v = 4) et le pick-up de u = 3 à
  5 ; M, la camionnette brûlée de u = 4 à 5 ; L, les fûts du chemin du cratère vont de part et d'autre de la porte de
  l'anneau ;
- le convoi (camion et moitié B) ne change pas : il est garé dehors, au bord de la piste, du côté opposé au poste ; la
  piste arrive au bout du couloir, dans son axe, aux 9 endroits.

**Le serveur** : sur une case, il pose les bords d'abord, puis les objets, puis les panneaux (l'ordre des tuiles de la
carte : grillage puis gabion à Louisville, 12504,4238). Rien d'autre ne change : pas de nouvel appel du jeu.

**Options** : l'infobulle de la taille du site (FR, EN) décrit le nouveau camp (aire pour hélicoptère, barbelé autour du
cratère, coin repas).

**Images** : `docs/images/zone_cratere.png`, `zone_aire.png`, `zone_baraque.png`, tirées du vrai plan du mod
(`docs/outils/zone/zone_apercus.py`) ; nouvelles `zone_entree.png` (la porte et le couloir) et `zone_camp.png` (tout le
camp), avec les véhicules en volumes simples (`docs/outils/zone/zone_camp.py`, repris des outils de l'étude) ; plans S,
M et L refaits (nouvelle légende des sols, grillage, murets, panneaux, ornières).

### Bancs d'essai (hors jeu, Lua 5.5)

| Banc | Résultat |
|---|---|
| `test_site` | 36 cas ✅ (30 avant), 210 mutations tuées sur 210 ✅ (35 nouvelles pour la zone, 37 pour la finition) |
| `test_lore` | 1 998 vérifications ✅ |
| `test_effect` | 9 cas ✅ |
| `test_blade` | 11 cas ✅ |
| `test_saucer` | 18 cas ✅ |
| `test_core` | 16 cas ✅ |
| `kahlua_limits.py mod` | 28 fichiers, 128 locales au plus (`stepEdges` et `stepObjects` grossissent), aucune au-dessus de 180 ✅ |

Nouveaux contrôles de `test_site` : forme du cratère identique aux 9 endroits et dans les 4 rotations (repère du plan),
plus grande de S à L, le même plan refait et sur une autre machine ; aucun morceau de brûlé tourné vers une case non
brûlée (côtés lus dans les propriétés `FloorAttachment` des tuiles du jeu) ; aucune case isolée ; brûlé = terre + brûlé
plein ; objets du cratère jamais sur une case réservée ; glissade et voisines ; aire 7 × 7 avec la grille au milieu et
les coins en biais ; baraque (19 murs, fenêtre, porte, pilier au coin sud-est du monde, 9 endroits, miroir à A) ;
toit : posé à z = 1 sur les 25 cases intérieures, après la baraque et pas avant, une seule fois (rechargement, arrêt
brutal avec le ModData global perdu, tuile démontée qui ne revient pas), plancher d'un joueur gardé, vu par les joueurs
connectés et par un joueur arrivé après la construction. Le jeu simulé sait maintenant créer une case à l'étage
(`createNewGridSquare`, `EnsureSurroundNotNull`, `addFloor`) et envoie les sprites accrochés avec l'objet.

Contrôles de la finition et de la demande du joueur (cas « finition du camp », sur les 27 plans avec le poste en L,
L en miroir et non, camion en accessoire et en véhicules, et les 4 rotations de chaque taille) :
- **le couloir** : aucune case encombrée (objet, bord, poteau, panneau, décor, réserve, véhicule) de la piste au
  cratère sur 5 cases ; aucune clôture en travers, le long ni aux deux bouts ; tout en ornières ; ornières à bord
  irrégulier, la même trace partout ; abords nettoyés ; la piste dégagée devant la porte (pas de chicane) ; la piste du
  monde arrive au bout du couloir, dans son axe ; largeur libre mesurée : 7 cases en S et M, 5 en L ;
- **la porte** : un seul trou dans le cordon, symétrique autour de l'axe de la piste, 7 cases ; les 6 panneaux des
  battants rabattus dehors ; en L, la porte de l'anneau du cratère dans l'axe et aussi large que le couloir ;
- **C1** : chaque bout et chaque coin d'une famille à poteaux a son poteau (806 points ; 17 sur une case occupée par une
  tente, qui bouche la ligne), coin `fencing_01_92` des grillages, barbelé jamais plus de 2 cases sans poteau ;
  propriétés des tuiles du jeu : une tuile de bord N n'a aucune propriété W (`WallW`, `HoppableW`…), un coin a les
  deux, un poteau seul aucune ; **C2** : cordon complet hors de la porte ; **C3** : aucun sac de sable posé en objet ;
  **C4** : chaque panneau sur un bord de son côté, `Facing` et `MoveType = WallObject` lus dans les tuiles du jeu,
  pancartes de 2 cases dans le bon sens, tous les panneaux des données posés, un panneau sans clôture refusé ;
  **C5** : aucun projecteur, fût, cône, tente, table ou chaise sur une case de clôture ; **C6** : aucun bloc de béton ;
  **C7** : petits cônes seulement le long de la piste, dehors ; **C8** : 2 cabines de WC (8 bords), WC tourné vers
  la porte, radios sur leur table ; **C9** : ni comptoir, ni évier, ni pique-nique, ni longue table blanche dans le
  camp ; **C10** : aucun zombie contre un véhicule, le camion ou la soucoupe, sauf si toute sa zone y touche (32 sur
  2 700), et tous les zombies posés : une zone dont toutes les cases touchent un véhicule garde ses zombies ; **C11** : 2 colonnes de plus nettoyées à l'ouest du camion ; **C12** : aucune
  clôture sous une tente ni sur la place d'un véhicule, aucun poteau seul sur une case occupée ; **C13** : caisses
  grises et vertes, fûts surtout vert foncé ; **C14** : chaque objet de désordre à 2 cases au plus d'une structure,
  jamais sur une clôture ; tentes du nord en quinconce ;
- **le serveur** : sur chaque case du site L entier construit (solo, serveur et 2 joueurs), les bords sont posés avant
  les objets, et les objets avant les panneaux.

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
- ✅ 0.1.1 (01/12/2026) : le mod se charge et le site L se construit à l'endroit I (captures du joueur).
- ❌ 0.1.1 (01/12/2026) : l'aire, le cratère et la baraque radio (voir la 0.1.2, qui les refait).
- ⏳ 0.1.1 : le reste de la liste « À essayer en jeu » de la 0.1.0 ci-dessous.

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
