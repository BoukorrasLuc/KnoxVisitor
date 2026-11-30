# Journal des versions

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
- tiré une fois parmi 9 endroits des bois et des champs du comté de Knox ;
- trois tailles au choix (option de partie) : S « le cordon » (27 × 27 cases), M « le camp de crise » (37 × 37),
  L « le camp de campagne » (51 × 51, par défaut) ;
- un camp de l'armée abandonné : barbelés, tentes, caisses, projecteurs, camions de l'armée **sans clé**, sol brûlé
  (sans damier), une piste de terre de 3 cases jusqu'à la route la plus proche ;
- beaucoup de zombies : S 40, M 80, L 120 par défaut (jusqu'à 300), surtout des soldats en casque et gilet
  pare-balles ;
- construit petit à petit, au fur et à mesure que le jeu charge la carte autour ; **chaque case une seule fois**, même
  après un arrêt brutal.

**La soucoupe cassée en 3D.** Au cratère : la grande moitié au dôme fendu et les débris. Chaque morceau est un objet
du monde avec son modèle 3D, posé case par case ; on ne passe pas à travers la coque ; la masse ne la casse pas.

**Le poste d'écoute de l'armée** (site L seulement), à côté du cratère : grillage haut et portail, salle radio en
tôle, paraboles, tentes, dortoir brûlé, parc à véhicules, caisse J-07 avec une note de l'armée, et 60 zombies de plus
(option). Sur la route du poste, **le camion remorque** de l'armée, en 3D, avec **l'autre moitié de la soucoupe**
sanglée sur le plateau.

**La caisse « pièce à conviction K-7 »**, au site. Quand un joueur arrive à 3 cases d'elle, elle reçoit :
- **le Rayon du Visiteur** : un tir qui porte tue le zombie et laisse un squelette (parfois une désintégration) ;
  6 charges qui reviennent seules (une toutes les 20 minutes de jeu, option) ; ni cellule, ni usure ; l'infobulle
  montre les charges et les minutes avant la prochaine ;
- **la Lame du Visiteur** : une poignée de nacre qui s'allume en lame, avec lumière et bourdonnement discret ; un coup
  allumé tue un zombie (option) ; la charge baisse quand elle est allumée et revient seule quand elle est éteinte,
  même dans un sac ; ni cellule, ni usure ; l'infobulle montre la charge ; touche réglable dans Options > Mods ;
- **le Cœur du Visiteur** : un orbe d'énergie à poser chez soi et à brancher comme un générateur ; énergie sans fin,
  sans essence, sans fumée, presque silencieux ; il revient après un incendie ; la masse ne le casse pas.

Un Rayon et une Lame **par compte** en multijoueur (un de chaque par monde en solo) ; un seul Cœur **par monde**.
Avec Retro Ray Gun, Ray Saber ou Ray Generator actif, la caisse donne aussi quelques cellules pour leur objet.

**Six papiers à lire** racontent l'histoire : un programme télé de 1954, un reçu de prêteur sur gages, une note de
l'armée, le rapport de la Zone Juliette, un carnet minuscule, un badge. Lire le rapport marque le site sur la carte du
monde. Ils se trouvent dans le butin du comté (option) et au site.

**Options de partie** (page « Knox Visitor ») : site oui / non, taille du site, zombies du site, zombies du poste,
recharge du Rayon, chance de désintégration, papiers dans le butin, un coup de Lame tue, durée allumée et recharge de
la Lame, énergie sans fin du Cœur.

**Menu de debug** : un seul menu « [KV debug] » au clic droit sur le sol, en mode `-debug` ou pour un administrateur,
avec les sous-menus « Saucer » (poser la soucoupe, le cratère, une moitié, le camion, tout enlever) et
« Visitor's Core » (un Cœur dans l'inventaire, entretien immédiat). Le serveur vérifie les droits.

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

### Bancs d'essai (hors jeu, Lua 5.5)

Chaque banc remplace le jeu par un jeu simulé strict : un appel que le jeu n'a pas fait échouer le banc. Les
« mutations » sont des versions cassées exprès du mod : chacune doit faire échouer le banc.

| Banc | Cas | Mutations |
|---|---|---|
| `lua dev/test_site.lua` (site, poste, soucoupe, camion, K-7, Rayon, infobulles, menu, intégration) | 25 cas | 114 tuées sur 114 |
| `lua dev/test_lore.lua mod/Contents/mods/KnoxVisitor/42/media` (papiers, histoire) | 1 986 vérifications | 10 tuées sur 10 |
| `lua dev/test_effect.lua` (effet du rayon) | 9 cas | 9 tuées sur 9 |
| `lua dev/test_blade.lua` (Lame du Visiteur) | 11 cas | 40 tuées sur 40 |
| `lua dev/test_saucer.lua` (soucoupe et camion) | 18 cas | 68 tuées sur 68 |
| `lua dev/test_core.lua` (Cœur du Visiteur) | 16 cas | 67 tuées sur 67 |

Mutations : ajouter `--mutations` à la commande (pour `test_effect.lua`, donner d'abord le dossier :
`lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor --mutations`).

Le banc du site charge maintenant les **vrais fichiers des quatre lots** (plus de faux lots). Il contient deux cas
d'intégration :
- un site L entier en solo, puis sur un serveur avec 2 joueurs : cratère A + D, camion avec la moitié B, poste,
  caisse K-7 avec le Rayon, la Lame et le Cœur ; chaque case construite une fois, chaque morceau posé une fois, les
  joueurs reçoivent les morceaux avec leur modèle 3D ; même résultat avec les fichiers chargés dans l'ordre inverse ;
- les infobulles du Rayon et de la Lame ensemble, le rechargement des fichiers, le menu « [KV debug] ».

Autres contrôles : `luac -p` sur tout le Lua ; JSON valides, sans doublon, mêmes clés en FR et en EN ; aucun caractère
non ASCII dans les chaînes Lua ; chaque objet, modèle, modèle de sprite, son, texture et clé de traduction cité
existe ; `python3 -I -B dev/soucoupe/refaire.py` redonne les mêmes fichiers, 0 pixel de différence.

### ⏳ À essayer en jeu

Rien de cette version n'a encore été essayé en jeu, sauf la soucoupe seule (posée par le menu de debug le 30/11 :
elle s'affiche bien, la coque bloque, les 4 rotations marchent). Lancer le jeu avec `-debug` pour avoir le menu
« [KV debug] ». À chaque essai, garder `~/Zomboid/console.txt` (lignes `[KnoxVisitor]`).

**Démarrage**
1. Nouvelle partie solo avec le mod seul : pas d'erreur au chargement ; la page d'options « Knox Visitor » montre ses
   11 options en français et en anglais.
2. Dans `console.txt` : `[KnoxVisitor] core: tile knoxvisitor_core_01_0 id 2076704256` et
   `[KnoxVisitor] site: chosen spot …`.

**Menu de debug**
3. Clic droit au sol : un seul menu « [KV debug] », avec « Saucer » et « Visitor's Core ». Sans `-debug` (et pas
   administrateur) : pas de menu.

**Soucoupe et camion (menu de debug, sur un terrain plat et dégagé d'au moins 20 × 8 cases)**
4. *Place army truck with half B here, rotation 0* : le camion vert olive et sa remorque, l'avant vers le bas à
   gauche de l'écran (le sud), la moitié B sanglée sur le plateau ; le personnage dit « … (85 pieces) » ; on ne passe
   pas à travers le camion. Puis les rotations 90, 180 et 270 (le camion tourne dans le sens des aiguilles).
5. *Place crater (half A + debris) here* : la moitié au dôme fendu et les débris, sans l'autre moitié.
6. *Remove saucer pieces near here* enlève tout (soucoupe et camion) dans un rayon de 16 cases.
7. À signaler : rochers (`boulders_0`) ou panneaux à la place d'un morceau (modèle non trouvé), raccords visibles,
   sangles jaunes qui clignotent sur la coque, haut du camion coupé, lignes `[KnoxVisitor] saucer:` et `props:`.

**Le site du crash (solo)**
8. Lire le rapport de la Zone Juliette (debug : le faire apparaître) : la marque « Zone Juliette » au centre du site
   sur la carte du monde ; sans carte du monde (option du serveur), le personnage décrit l'endroit.
9. Aller au site : il se construit en arrivant, sans saccade forte ; plus d'arbres dans le cordon ; sol brûlé sans
   damier ; piste de terre de 3 cases jusqu'à la route ; barbelés, tentes, caisses, projecteurs à leur place.
10. Taille L : le cratère avec la moitié A et les débris ; le poste à côté (grillage, salle radio, paraboles, tentes,
    dortoir brûlé, parc) ; sur sa route, le camion avec la moitié B, **l'avant tourné vers la route** ; aux 9 endroits
    possibles, le camion ne doit pas sortir de la route du poste ni toucher le grillage.
11. Les camions de l'armée du site et du poste démarrent sans clé.
12. Les zombies : 120 au site et 60 au poste par défaut, surtout des soldats en casque et gilet ; ils viennent avec
    les cases chargées.
13. Quitter et revenir, puis quitter brutalement et revenir : rien n'est reconstruit ni posé deux fois (ni morceau de
    soucoupe, ni camion, ni caisse).
14. Essayer les tailles S et M (option, nouvelle partie) : soucoupe entière (A + B + débris) au cratère, pas de poste.

**La caisse K-7**
15. Arriver à 3 cases de la caisse : elle reçoit le Rayon, la Lame et le Cœur, avec les papiers. Revenir plus tard :
    pas de second Rayon, ni de seconde Lame, ni de second Cœur.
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
29. Chaque joueur reçoit son Rayon et sa Lame à la caisse ; un seul Cœur pour tout le serveur.
30. Les charges du Rayon et de la Lame sont tenues par le serveur : l'infobulle de chaque joueur est juste ; un joueur
    voit la lame allumée ou éteinte d'un autre.
31. Le Cœur : un second joueur voit l'Orbe et entend son bourdonnement.
32. Menu « [KV debug] » d'un administrateur : poser le cratère et le camion, faire apparaître un Cœur ; un joueur
    ordinaire n'a pas le menu, et le serveur refuse sa demande.

**À signaler** : texte des fenêtres et des infobulles, volumes des sons, un Orbe ou un morceau tourné ou en miroir,
toute ligne d'erreur `[KnoxVisitor]` dans `console.txt`.
