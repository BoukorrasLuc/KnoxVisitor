# Knox Visitor : les mods de carte qui touchent les 9 endroits du site

Recherche du 1er décembre 2026, pour Project Zomboid B42 (42.22.2).
Rien n'a été lancé (ni le jeu, ni Java) : seulement des fichiers du jeu et des pages web lus. Fait par un agent, relu par le coordinateur (taille des cellules, listes de Grapeseed, Erika's Furniture Store, Constown et RaccoonCityB42 recontrôlées sur leurs descriptions).

<!-- ajout refonte README 2026-12-04 -->
## En bref, pour le joueur (repris de l'ancien README)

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

Aucun mod connu ne touche **F, G et H** : ce sont les endroits les plus sûrs. Les plus exposés sont **E** (5 mods),
**B**, **D** et **I**. Des mods proches (moins de 300 cases, sans recouvrir) sont listés plus bas (§ 2a et § 3). Un petit mod
de carte inconnu peut toujours tomber sur un endroit : l'outil du Workshop
[Map Mod Manager](https://steamcommunity.com/sharedfiles/filedetails/?id=3360392628) montre les cellules prises par
les mods de carte abonnés.

Pour savoir quel endroit a été choisi : ligne `[KnoxVisitor] site: chosen spot X at x,y` dans `console.txt` (le
tableau des endroits est dans le spoiler de [Comment l'obtenir](histoire.md#les-9-endroits-possibles-du-site)). Si le
site d'une partie commencée avant la 0.2.1 est recouvert, une nouvelle partie l'évitera.

Le tableau des mods de carte B42 qui recouvrent un endroit, que l'ancien README cachait dans un spoiler, est le § 2a
ci-dessous (avec les cellules et les sources) ; le bilan endroit par endroit est au § 3.

---

## Comment lire ce rapport

- **Zone du site** : le carré centre ± 110 cases (règle demandée).
- **recouvre** : au moins une cellule du mod chevauche la zone. Un mod de carte remplace
  la cellule **entière** (256 × 256 cases), donc tout ce qui est dans cette cellule vient du mod.
  « (centre) » veut dire que la cellule du centre du site elle-même est remplacée.
- **proche** : la cellule du mod la plus proche est à moins de 300 cases du bord de la zone
  (le nombre entre parenthèses est cette distance en cases).
- **loin** : 300 cases ou plus.
- **Certitude** :
  - *vérifié* = cellules écrites par l'auteur (page Workshop, fil de discussion ou journal des mises à jour) ;
  - *commentaire* = cellules données par un joueur dans les commentaires (souvent lues avec l'outil Map Mod Manager) ;
  - *déduit* = position tirée d'une phrase (« au nord de Rosewood »…), sans cellules.
- Les distances viennent de `dev/cartes/mods_de_carte.py` (il peut lire la liste des cellules vanilla, noms des
  `.lotheader` du jeu, une par ligne).
- Les nombres d'abonnés sont les « abonnés actuels » donnés par l'API publique de Steam
  (`ISteamRemoteStorage/GetPublishedFileDetails`) le 1er décembre 2026.

---

## 1. Taille des cellules en B42 (vérifiée dans le jeu installé)

**Une cellule B42 fait 256 × 256 cases. Un chunk fait 8 × 8 cases.**

Preuves, dans `…/Contents/Java/media/maps/Muldraugh, KY/` :

1. `map.info` contient la phrase : `description=Chunk size is 8x8, Cell size is 256x256`.
2. Il y a **4065** fichiers `X_Y.lotheader`. X va de 0 à 77 et Y de 0 à 62.
   78 × 256 = 19 968 cases de large.
3. `chunkdata_38_41.bin` fait 1026 octets = 2 + 32 × 32. Donc 32 chunks par côté × 8 cases = 256
   (c'est une déduction, mais elle tombe juste).
4. Les fichiers commencent par `LOTH` + version 1 (`4c4f 5448 0100 0000`).
5. Recoupement avec l'endroit A (9904, 10672) : 9904 / 256 = 38,7 et 10672 / 256 = 41,7.
   C'est donc la cellule **38_41**, et le fichier `38_41.lotheader` existe bien.
   A est à la case (176, 176) dans cette cellule.
6. Recoupement avec les noms de villes de `worldmap-annotations.lua` (fichier du jeu) :
   Muldraugh (10754, 9926), West Point (11654, 6864), Riverside (6450, 5430), Rosewood (8159, 11661),
   March Ridge (10130, 12801), Fallas Lake (7253, 8279), Echo Creek (3589, 10952),
   Brandenburg (2056, 6070), Ekron (634, 9746), Irvington (2427, 14185).
   Les 9 sites sont bien placés par rapport à ces villes (A à environ 1,1 km au sud-ouest de Muldraugh, etc.).

**La carte vanilla B42 couvre un rectangle plein** : X 0–77 sur Y 18–62, plus le nord-est (X ≥ 45 sur Y 3–17, et X ≥ 58 sur Y 0–2).
Donc **tout mod B42 dont les cellules sont dans ce rectangle REMPLACE des cellules vanilla**.
Il n'y AJOUTE quelque chose que s'il est hors du rectangle : au sud de Y 62, à l'est de X 77, ou dans le coin nord-ouest vide.

### Cellules des 9 sites

| Endroit | Centre (x, y) | Cellule B42 du centre | Cellules B42 de la zone ± 110 | Cellule B41 du centre (300) |
|---|---|---|---|---|
| A | 9904, 10672 | 38_41 | X 38–39, Y 41–42 | 33_35 |
| B | 11440, 8416 | 44_32 | X 44–45, Y 32–33 | 38_28 |
| C | 8656, 8992 | 33_35 | X 33–34, Y 34–35 | 28_29 |
| D | 6821, 7360 | 26_28 | X 26–27, Y 28–29 | 22_24 |
| E | 6400, 11008 | 25_43 | X 24–25, Y 42–43 | 21_36 |
| F | 4864, 5920 | 19_23 | X 18–19, Y 22–23 | 16_19 |
| G | 2944, 11776 | 11_46 | X 11, Y 45–46 | 9_39 |
| H | 10192, 14032 | 39_54 | X 39–40, Y 54–55 | 33_46 |
| I | 7648, 10864 | 29_42 | X 29–30, Y 42 | 25_36 |

Les 9 cellules de centre existent toutes dans le jeu installé.

### Conversion B41 → B42

- **Les coordonnées en cases (x, y) n'ont pas changé entre B41 et B42.** Seul le découpage en cellules a changé.
  Preuve : plusieurs auteurs donnent la même coordonnée pour leurs cellules B41 et B42.
  Par exemple, Erika's Furniture Store : B41 38x27, B42 44–45 × 31–32, point 11526, 8251 dans les deux cas.
  Autre exemple, Louisville Quarantine Zone : B41 44–46 × 13, B42 52–54 × 15–16, point 13627, 4099.
- Une cellule B41 fait 300 × 300 cases, avec des chunks de 10 × 10.
- Pour convertir :
  - case = cellule_B41 × 300 (+ décalage de 0 à 299) ;
  - cellule_B42 = partie entière de (case / 256).
  - Une cellule B41 (cx, cy) couvre les cases 300·cx … 300·cx + 299, donc les cellules B42
    de ⌊300·cx / 256⌋ à ⌊(300·cx + 299) / 256⌋ (2 ou 3 par axe).
  - Exemple : Blackwood B41 = cellule 26,35, soit les cases x 7800–8099 et y 10500–10799,
    donc les cellules B42 X 30–31 × Y 41–42.
- **Un mod B41 ne se charge pas en B42.**
  - Il faut un dossier `42/` ou `common/` (règle de structure des mods B42, sources communautaires).
  - Les `.lotheader` B41 sont refusés par le jeu : des joueurs citent l'erreur
    `java.io.IOException: invalid chunk width 10x10 … IsoMetaGrid$MetaGridLoaderThread.loadCell`
    (commentaires de [Daisy County B42](https://steamcommunity.com/sharedfiles/filedetails/comments/3390753141)
    et de [Fort Redstone B42](https://steamcommunity.com/sharedfiles/filedetails/comments/3824812561)).
  - Un mod « B41 seulement » ne crée donc **aucun conflit réel en 42.22.2**.
    Seul son **portage B42** compte, et il est souvent placé à d'autres cellules.
  - Je n'ai pas vérifié cette règle dans le code du jeu, parce qu'il ne fallait pas décompiler.

---


## 2. Mods de carte, mod par mod

### 2a. Mods B42 qui recouvrent un site ou en sont proches (les seuls vrais risques)

| Mod | ID | Abonnés | B42 ? | Ajoute / remplace | Cellules B42 (grille 256) | Endroits touchés | Certitude | Source |
|---|---|---|---|---|---|---|---|---|
| Grapeseed [B42 Unstable Remake] | 2463499011 | 1 222 830 | oui (+ version B41) | remplace 25 cellules | 23x43 23x44 24x43 24x44 24x45, 25–29 × 42–45 | **E recouvre (centre)**, **I recouvre (centre)** | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2463499011) |
| Tikitown & Powerplant | 3037854728 | 274 239 | oui | remplace 30 | X 25–30 × Y 26–30 | **D recouvre (centre)** | vérifié | [fil « Map Cells » de l'auteur, 23 avr. 2025](https://steamcommunity.com/workshop/filedetails/discussion/3037854728/595147071537834705/) ; [journal, 16 mars 2025 « Added 26,29 and 26,30 cells »](https://steamcommunity.com/sharedfiles/filedetails/changelog/3037854728) ; l'auteur cite aussi le coin nord-ouest de la ville à 6862, 7182 |
| Constown (B42) | 3480990544 | 286 245 | oui | remplace 18 | 19–24 × 42–44 | **E recouvre** (24_42, 24_43) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3480990544) |
| RaccoonCityB42 | 3388468313 | 273 714 | oui | remplace 4 | 33–34 × 33–34 | **C recouvre** (33_34, 34_34 ; centre non touché) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3388468313) |
| Greenleaf B42 version | 3602388131 | 220 041 | oui | remplace 12 | 24–26 × 39–42 | **E recouvre** (24_42, 25_42) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3602388131) |
| Chinatown B42 version | 3703704021 | 122 194 | oui | remplace 8 | 43–44 × 33–36 | **B recouvre** (44_33, 7 cases au sud du carré 51 × 51) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3703704021) |
| Xixi's Serene Cottage | 3685508479 | 126 434 | oui | remplace 1 | 25,27 | D proche (100) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3685508479) |
| Maplewood [B42] | 3644794945 | 94 852 | oui | remplace 4 | 31–32 × 32–33 | C proche (204) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3644794945) |
| New Hartburg | 3741334453 | 89 307 | oui | remplace 20 | 24–28 × 42–45 | **E recouvre (centre)**, I proche (115) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3741334453) |
| Fort Waterfront B42 | 3486814612 | 85 451 | oui | remplace 6 | 39–41 × 42–43 | **A recouvre** (39_42 = coin sud-est de la zone ; centre non touché) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3486814612) |
| Yanghu Town | 3638880637 | 70 412 | oui | remplace ? | cellules inconnues ; un joueur signale un bâtiment du mod à 11229, 8805 (cellule 43_34) | B proche (≈ 190) | commentaire, indices contradictoires | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3638880637) |
| Chinatown Expansion B42 version | 3703704638 | 66 671 | oui | remplace 8 | 42–43 × 32–35 | B proche (67) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3703704638) |
| VaultTec B42 version | 3697082724 | 64 690 | oui | remplace ≥ 3 | au moins 23_42, 24_41, 24_42 (cellules « en conflit » citées) | **E recouvre** (24_42) | commentaire (liste partielle) | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3697082724) |
| Park Rangers HQ | 1926271814 | 51 347 | oui (B42.2+) | remplace 1 | l'auteur écrit « x:42 / y:32 », mais son point 11050, 8253 tombe dans la cellule 43_32 | B proche (67 si 43_32, 323 si 42_32 ; le bâtiment est à ≈ 285 cases) | vérifié (petite contradiction) | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=1926271814) |
| Fort JadeLake | 3537326669 | 46 244 | oui | remplace 6 | 43–44 × 33–35 | **B recouvre** (44_33) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3537326669) |
| Erika's Furniture Store [B41/B42] | 3363546437 | 37 161 | oui | remplace 4 | 44–45 × 31–32 (point 11526, 8251) | **B recouvre (centre)** | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3363546437) |
| Nekomata Ridge | 3782173659 | 32 924 | oui | remplace ? (« 2x4 », au nord-est de Muldraugh) | au moins 46_32 (conflit cité avec Crossroads-Checkpoint) | B proche (226) | commentaire (partiel) | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3782173659) |
| Falcon Ridge B42 | 3747335481 | 20 192 | oui | remplace 21 | 41,51 et 41–45 × 52–55 | H proche (194) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3747335481) |
| Blackwood (乌木镇) [B42] (portage) | 3820667986 | 2 452 | oui | remplace ≥ 4 | au moins 30_40, 31_41, 30_42, 31_42 | **I recouvre** (30_42) | commentaire (partiel) | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3820667986) |
| Fort Redstone B42 (portage) | 3824812561 | 2 140 | oui, mais **8 fichiers `.lotheader` corrompus** : le jeu se bloque au chargement en 42.22.2 (rapports de joueurs) | remplace 23 | 21–23 × 43–47 + 18–19 × 37–40 | E proche (147) | commentaires | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3824812561) |
| Fort Redstone [B42] (portage « Arcadia ») | 3840538854 | 1 076 | oui | remplace 15 | 21–23 × 43–47 | E proche (147) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3840538854) |
| Lake Ivy Township [B42] (portage Arcadia) | 3840538897 | 1 015 | oui | remplace 25 | 33–37 × 37–41 | A proche (67) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3840538897) |
| Big Bear Lake / Tiki Town Expanded (Arcadia) | 3840538944 | 978 | oui | remplace 84 | BBL 16–24 × 26–31 ; Tikitown 25–30 × 26–30 | **D recouvre (centre)** (par la partie Tikitown) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3840538944) |

### 2b. Autres mods B42 connus : loin de tous les sites

| Mod | ID | Abonnés | Ajoute / remplace | Cellules B42 | Site le plus proche | Certitude | Source |
|---|---|---|---|---|---|---|---|
| [B42] Chestown | 2840889213 | 642 950 | remplace 1 | 18,26 (B41 : 15,22) | F à 626 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2840889213) |
| Rabbit Hash, KY [B42+] | 2815966702 | 292 022 | remplace 6 | 35–37 × 28–29 (B41 : 30–31 × 24) | C à 1218 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2815966702) |
| LV International Airport | 3045726312 | 230 974 | remplace | « 42:15, 43:14, 43:15, 44:14, 44:15 » (grille non précisée ; loin dans les deux cas) | B à plus de 3 000 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3045726312) |
| AnruisiTown | 3659676359 | 228 977 | remplace 9 | 40–42 × 37–39 | A à 394 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3659676359) |
| Petroville | 2886261613 | 225 824 | remplace 20 | 41–44 × 45–49 | A à 881 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2886261613) |
| Raven Creek B42 (portage) | 3484263516 | 207 018 | remplace 46, ajoute 70 | 16–23 × 59–69, 24–25 × 56–69 | E à 3218 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3484263516) |
| Louisville Quarantine Zone | 2934132344 | 204 433 | remplace 6 | 52–54 × 15–16 | très loin | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2934132344) |
| Iris Eyot | 3545473388 | 197 743 | remplace 2 | 14–15 × 37 | G à 2010 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3545473388) |
| Dawn Town | 3666180085 | 187 289 | remplace 1 | 10,27 | F à 2130 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3666180085) |
| Haven Fall | 3728357493 | 183 302 | remplace 6 | 14–16 × 29–30 | F à 1451 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3728357493) |
| Estate 39 | 3606927986 | 174 445 | remplace 4 | 32–33 × 38–39 | C à 626 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3606927986) |
| Muldraugh – West outskirts Shipping Co. | 2872461779 | 170 386 | remplace 1 | « Cell 32x32 » (grille non précisée) | C à 446 (lu en 256) ou A à 663 (lu en 300) | vérifié, grille incertaine | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2872461779) |
| Taylorsville | 3134394569 | 166 028 | remplace 25 | 35–40 × 24–29 (liste) | B à 1258 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3134394569) |
| Louisville Shipping Port | 3149613879 | 158 936 | remplace | 41:15, 41:16, 42:16 | très loin | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3149613879) |
| Nettle Township B42 | 3391349130 | 154 993 | remplace 12 | 25–28 × 35–37 (un point du mod, 7018, 9169, tombe dedans) | I à 1033 | commentaire | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3391349130) |
| Willowbrook Bastion | 3479667649 | 130 759 | remplace ≤ 6 | (29,33)–(30,33), (31,32)–(31,33) | C à 397 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3479667649) |
| Daisy County B42 | 3390753141 | 121 900 | remplace 16 | 38–41 × 28–31 (grille B42 confirmée : Taylorsville prend son coin 38,28) | B à 590 | commentaire | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3390753141) |
| Clover Lake | 3759558202 | 114 441 | remplace 13 | 37–38 × 35–38 et 37 × 31–35 | A à 579 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3759558202) |
| Begonia Town | 3736155379 | 113 657 | remplace 10 | 44–48 × 29–30 | B à 371 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3736155379) |
| Fort Preston | 3496507146 | 109 268 | remplace 12 | 33–36 × 42–44 | A à 323 (de justesse) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3496507146) |
| West Point Expansion B42 (portage) | 3475754603 | 100 129 | remplace 30 | 46–51 × 25–29 | B à 666 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3475754603) |
| Cathaya Valley 2.0 B42 | 3576150391 | 99 388 | remplace 6 | 28–29 × 49–51 | I à 1570 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3576150391) |
| Muldraugh Fire Department [B42] | 3585472912 | 87 876 | remplace 4 | 41–42 × 35–36 | B à 541 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3585472912) |
| Safeharbor Garrison | 3522517059 | 85 444 | remplace ? | cellules inconnues ; points d'apparition à 11768, 10967 et 12457, 10780 | A à ≈ 1500 | commentaire (points) | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3522517059) |
| Frogtown | 3449473111 | 48 529 | remplace 20 | 11–15 × 26–29 | F à 908 | commentaire | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3449473111) |
| EchoCreek MilitaryBase | 3476333350 | 44 031 | remplace ≥ 2 | au moins 13_42 et 14_42 (cellules de la ville vanilla d'Echo Creek) | G à ≥ 713 | commentaire (partiel) | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/3476333350) |
| Coryerdon B42 (portage) | 3502623745 | 28 781 | remplace 61 | 28–41 × 22–28 (liste) | D à 822 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3502623745) |
| Camden County B42 | 3504080284 | 24 030 | remplace ≈ 600 | cadre (50,33)–(73,57) | B à 1250 | vérifié (cadre) | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3504080284) |
| SHELTER Echo Creek B42 | 3450258411 | 23 130 | remplace 6 | 12–14 × 41–42 | G à 659 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3450258411) |
| Big Bear Lake [ALPHA] [B42] | 3816175183 | 21 931 | remplace | l'auteur écrit « Cells used [300x300] » : 12–19 × 23–28, soit les cases x 3600–5999, y 6900–8699 | D à 712, F à 870 | vérifié (voir § 5) | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3816175183) |
| New Ellroy and Shadyside B42 | 3747339147 | 13 625 | remplace 8 | 20–23 × 39–40 | E à 428 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3747339147) |
| Muldraugh 1993 B42 | 3701834205 | 6 408 | remplace 24 | 41–43 × 35–42 | B à 439 | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3701834205) |
| Portages « Arcadia » (même auteur) : Bedford Falls 3840538889, Eerie Country 3840538847, Eerie→Bedford Road 3840538840, Fort Knox 3840538850, Raven Creek 3840538918, Over the River 3840538906, Coryerdon 3840538886, Slocan Lake – New Denver 3840538932 | voir ID | ≈ 800 à 1 400 chacun | remplacent et ajoutent | Bedford Falls 49–56 × 29–51 ; Eerie 44–63 × 52–71 ; route 56 × 44–52 ; Fort Knox 55–77 × 44–70 (en partie) ; Raven Creek 16–25 × 56–69 ; Over the River 43–48 × 11–25 ; Coryerdon 28–42 × 22–28 ; Slocan Lake Y 72–106 | tous loin (le plus proche : Eerie à 962 de H) | vérifié | pages Workshop des ID |

### 2c. Les grands mods « classiques » B41 (les plus abonnés) : aucun conflit possible en 42.22.2

Ils ne se chargent pas en B42 (voir § 1). La colonne « endroits touchés (en B41) » est donnée seulement pour information.

| Mod | ID | Abonnés | B42 ? | Cellules B41 (grille 300) ou zone | Endroits touchés (en B41) | Portage B42 | Certitude | Source |
|---|---|---|---|---|---|---|---|---|
| Raven Creek | 2196102849 | 1 639 614 | non (« ONLY FOR 41.78.16 ») | au sud, hors carte (image sur la page) | — | voir 3484263516 et 3840538918 : loin | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2196102849) |
| Bedford Falls | 522891356 | 1 328 071 | non | non publié (à l'est) | — | Arcadia 49–56 × 29–51 : loin | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=522891356) |
| Fort Redstone | 1516836158 | 1 170 265 | non (« not compatible with build 42 yet ») | « au nord-ouest de Rosewood » | — | E proche (147), voir 2a | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=1516836158) |
| Blackwood | 2536865912 | 1 127 906 | non | 26x35 | I proche (42) | I recouvre (portage, voir 2a) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2536865912) |
| Lake Ivy Township | 2252982049 | 883 634 | non | 29–31 × 32–34 | A proche (204) | Arcadia : A proche (67) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2252982049) |
| Over the River (+ Secondary Road 2603239477) | 926737806 | 816 204 | non | 38–39 × 19–20 (cellules citées) | loin | Arcadia : loin | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=926737806) |
| West Point Expansion | 2195155059 | 724 986 | non (2020) | remplace des cellules de West Point (non listées) | — | 3475754603 : loin | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2195155059) |
| Ekron (mod) | 2712480036 | 694 077 | non | 23–24 × 27–28 (près de Fallas Lake) | loin | **Ekron est vanilla en B42**, mais ailleurs (étiquette à 634, 9746) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2712480036) |
| Pitstop | 2597946327 | 682 170 | non | 46x4, 47x4, 30x35–30x38, 31–32 × 37–38 | A à 318 (loin) | aucun trouvé | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2597946327) |
| Chinatown, KY 2.0 | 2730975264 | 681 536 | non | 37,29 | B proche (174) | 3703704021 : **B recouvre** | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2730975264) |
| Fort Rock Ridge | 2806456685 | 672 801 | non | 22–23 × 20–21 | loin | aucun trouvé | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2806456685) |
| Eerie Country | 1254546530 | 647 011 | non | carte immense au sud (image) | — | Arcadia 44–63 × 52–71 : loin ; autre portage 3825082626 sans cellules | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=1254546530) |
| Rosewood Expansion | 2718350686 | 552 202 | non | 27–28 × 36–37 | I à 342 (loin) | aucun trouvé | commentaire | [commentaires](https://steamcommunity.com/sharedfiles/filedetails/comments/2718350686) |
| Little Township | 2542249811 | 494 670 | non | 27,28 | C proche (234) | aucun trouvé | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2542249811) |
| Greenleaf | 2778799110 | 491 648 | non | « 4 cellules », route de Rosewood | — | 3602388131 : **E recouvre** | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2778799110) |
| Blueberry | 2671890843 | 471 384 | non | « 2 cellules », virage Rosewood–Riverside | — | portage 3820139236 sans cellules | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2671890843) |
| Trelai_4x4 Riverside Expansion | 2800337234 | 466 776 | non | « cellule de départ 22,22, 16 cellules » → 22–25 × 22–25 (déduit) | D recouvre | aucun trouvé | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2800337234) |
| Ashenwood | 2820363371 | 465 128 | non | 38 × 37–38 | loin | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2820363371) |
| Research Facility, KY | 2807152393 | 437 944 | non | 18–19 × 41–42 | loin | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2807152393) |
| Chinatown Expansion, KY | 2895386882 | 414 526 | non | « au nord de Muldraugh » | — | 3703704638 : B proche (67) | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2895386882) |
| Muldraugh Military Base | 2706673644 | 410 176 | non (« will not be updated for b42 ») | « près de Muldraugh » | — | — | déduit | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2706673644) |
| Coryerdon | 2782415851 | 286 289 | non | — | — | 3502623745 / 3840538886 : loin | — | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2782415851) |
| Xonic's Mega Mall | 1713269594 | 245 931 | non (attend les outils B42) | 37x28 (3 cellules) | B recouvre | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=1713269594) |
| Big Bear Lake | 2917162495 | 221 595 | non | 16–22 × 23–26 (grille 300, voir § 5) | D recouvre | 3816175183 / 3840538944 (voir 2a et 2b) | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2917162495) |
| Monmouth County | 2887123503 | 275 616 | non | 39–42 × 26–29 | B proche (150) | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2887123503) |
| Kingsmouth in KY | 2434339338 | 221 855 | non | 10–13 × 14–17 | loin | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2434339338) |
| Overlook Hotel | 2881386527 | 245 263 | non | 15,21 | F proche (270) | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2881386527) |
| Ed's Auto Salvage | 2485420813 | 278 049 | non | 29,28 | C proche (183) | — | vérifié | [Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2485420813) |
| Autres B41 vérifiés, tous loin : March Ridge Expansion (2778676843, 32x42), C.O.N. Research (2766626985, 31x42), Rosewood VHS & Gun (2922087098, 27x40), Rosewood Military Hospital (2847283719, 25,38), Utopia (2868565253, 24,32), Elysium Island (2819655145, 35 × 21–22), West Point / Muldraugh / Riverside Fire Dept (37:23, 35:35, 22:17), West Point Trailer Park (2721653030, 38x24), Road Fort Knox–Bedford Falls (2595785944, 45 × 38–43), Speck (2938016617, 30,41) | | | non | | loin | | vérifié | pages Workshop des ID |
| Hopewell, KY (2817859141), Trimble County Power Station (2802755864) | | 94 199 / 134 150 | non | « à l'est de Louisville » | loin | — | déduit | pages Workshop |
| Cherbourg (1827428289), Fort Benning (2693585128), Fort Waterfront B41 (2779248414), Save Our Station (2398274461), Fort Knox linked to Eerie (2595249356), Redstone Raceway (2707344076) | | | non | non publiés sur la page | — | Fort Waterfront B42 : A recouvre (voir 2a) | non vérifié | pages Workshop |

---

## 3. Endroit par endroit (mods B42 seulement, puisque les mods B41 ne se chargent pas)

| Endroit | Mods qui RECOUVRENT la zone ± 110 | Mods PROCHES (< 300 cases) | Bilan |
|---|---|---|---|
| **A** (38_41) | Fort Waterfront B42 3486814612, vérifié (coin sud-est seulement, cellule 39_42) | Lake Ivy Township [B42] Arcadia 3840538897 (67), vérifié | risque faible à moyen : le cœur du site (38_41) n'est remplacé par aucun mod connu |
| **B** (44_32) | Erika's Furniture Store 3363546437 (**centre**), vérifié ; Chinatown B42 3703704021 (44_33), vérifié ; Fort JadeLake 3537326669 (44_33), vérifié | Chinatown Expansion B42 3703704638 (67) ; Park Rangers HQ 1926271814 (67 à 323) ; Yanghu Town 3638880637 (≈ 190, commentaire) ; Nekomata Ridge 3782173659 (226, commentaire) | **risque élevé** : zone très demandée au sud de West Point |
| **C** (33_35) | RaccoonCityB42 3388468313 (cellules 33_34 et 34_34, juste au nord), vérifié | Maplewood [B42] 3644794945 (204), vérifié | **risque moyen à élevé** (RaccoonCity a 274 k abonnés) |
| **D** (26_28) | Tikitown 3037854728 (**centre**), vérifié ; Big Bear Lake / Tiki Town Expanded 3840538944 (centre), vérifié | Xixi's Serene Cottage 3685508479 (100), vérifié | **risque élevé** : le site est dans Tikitown (274 k abonnés) |
| **E** (25_43) | Grapeseed 2463499011 (**centre**, 1,2 M abonnés) ; New Hartburg 3741334453 (**centre**) ; Constown 3480990544 ; Greenleaf B42 3602388131 ; VaultTec B42 3697082724 (commentaire) | Fort Redstone B42 3824812561 et 3840538854 (147) | **risque très élevé** (5 mods) |
| **F** (19_23) | aucun connu | aucun connu (Chestown à 626, Frogtown à 908, Big Bear Lake ALPHA à 870) | **risque faible** |
| **G** (11_46) | aucun connu | aucun connu (SHELTER Echo Creek à 659, EchoCreek MilitaryBase ≥ 713) | **risque faible** |
| **H** (39_54) | aucun connu | Falcon Ridge B42 3747335481 (194), vérifié | **risque faible** |
| **I** (29_42) | Grapeseed 2463499011 (**centre**), vérifié ; Blackwood [B42] portage 3820667986 (30_42, commentaire) | New Hartburg 3741334453 (115), vérifié | **risque élevé** (Grapeseed) |

En clair : **F, G et H sont les endroits les plus sûrs. E, D, B et I sont les plus exposés.**
À noter : l'outil Workshop [Map Mod Manager](https://steamcommunity.com/sharedfiles/filedetails/?id=3360392628) (262 524 abonnés, B42) lit les cellules des mods de carte abonnés et montre les chevauchements avec la carte vanilla. Un joueur peut s'en servir pour voir si un site risque d'être couvert. Je ne l'ai pas testé.

---

## 4. Mods souvent cités : réponses courtes

- **Ekron** : oui, Ekron est **vanilla en B42**, avec Irvington, Brandenburg et Echo Creek. Leurs noms sont dans `worldmap-annotations.lua` ; l'étiquette d'Ekron est à 634, 9746.
  L'ancien mod « Ekron » (B41) était ailleurs, près de Fallas Lake (cellules B41 23–24 × 27–28), et il n'est pas B42.
- **Fort Knox** : la version B41 n'est pas B42. Le portage Arcadia (3840538850) est « décalé de 3 900 cases vers l'est » : il est loin.
- **New Denver** : pas de mod seul trouvé. Il fait partie du portage « Slocan Lake — New Denver, Rosebery & Silverton [B42] » (3840538932), aux cellules Y 72–106, hors carte vanilla au sud : loin.
- **Speck's Map Collection** : non trouvé sous ce nom. On a seulement « Speck » (2938016617), un mod B41 en cellule 30,41 : loin.
- **Hopewell, Trimble County** : B41 seulement, à l'est de Louisville : loin.
- **Riverside / Rosewood / Muldraugh expansions** : Trelai Riverside Expansion, Rosewood Expansion, Muldraugh Military Base et les Fire Departments B41 ne sont pas B42.
  Muldraugh Fire Department [B42] et Muldraugh 1993 B42 sont loin.

---

## 4b. Depuis la 0.2.1 : le mod écarte lui-même les endroits pris

Au début d'une nouvelle partie, le serveur lit dans la carte chargée (mods de carte compris) les pièces des bâtiments
à moins de 60 cases du centre de chaque endroit (`IsoMetaGrid:countRoomsIntersecting`, `KV_Site.lua`
`Site.spotProblem`, choix à l'événement `OnLoadedMapZones`). Un endroit avec des bâtiments est écarté ; la liste
ci-dessus n'est donc plus nécessaire au jeu, elle reste comme recherche. Ce contrôle voit aussi les mods inconnus,
pourvu qu'ils posent des bâtiments. Il ne voit pas un mod qui ne pose que des routes, des arbres ou de l'eau. Sur la
carte vanilla, aucun endroit n'est écarté : `python3 -I -B dev/cartes/verif_endroits.py` (le bâtiment le plus proche
d'un endroit est à 103 cases, D).

## 5. Ce qui reste incertain

1. **Mods B42 populaires sans liste de cellules publiée** (ni sur la page, ni dans les commentaires lus) :
   - Atlanta (3580819781, 105 994) ;
   - Asakusa lake town (3482962418, 77 406), « près du carrefour de Muldraugh », donc peut-être proche de A ou de B ;
   - SafeWayHamlet (3533315055, 146 839), extension de Safeharbor Garrison, donc probablement loin ;
   - Hazelnut Manor (3495993590, « 41,22 », loin quelle que soit la grille) ;
   - [B42] Blackpine County (3565649631, 20 047) ;
   - Rosewood Prison Upgrade (3707695684, 8 123) ;
   - Rosewood Compound (3818580211, « à l'est de Rosewood ») ;
   - West Point Mansion (3531900632, « à la sortie de West Point », peut-être près de B) ;
   - les portages Bedford Falls, Blackwood, Lake Ivy, Eerie Country et Over the River faits par d'autres auteurs (3824438499, 3826242378, 3825474553, 3825082626, 3820936959) ;
   - Blueberry, Leavenburg et Coryerdon (portages 3820139236, 3821474157, 3821472677, 3821470553).
2. **Listes partielles** venant de commentaires : VaultTec (E), Blackwood [B42] (I), Nekomata Ridge (B), EchoCreek MilitaryBase (G). Le mod peut occuper plus de cellules que celles citées.
3. **Yanghu Town** : les joueurs donnent des cellules contradictoires (29–31 × 31 ou 34–36 × 35–36), et un point à 11229, 8805. Le verdict « B proche » est donc fragile.
4. **Park Rangers HQ** : l'auteur écrit « x:42 / y:32 », mais son lien de carte (11050, 8253) tombe en 43_32. Si c'est 43_32, le mod est à 67 cases de la zone B ; si c'est 42_32, il est à 323.
5. **Big Bear Lake** : la page B41 donne 16–22 × 23–26 sous le titre « B42 Version », et la version ALPHA B42 écrit « Cells used [300x300] » 12–19 × 23–28.
   J'ai lu les deux listes en grille 300, pour deux raisons. D'abord, l'auteur l'écrit pour l'ALPHA. Ensuite, le conflit annoncé avec Haven Fall n'existe qu'avec cette lecture, et le portage Arcadia place BBL au même endroit.
   **Si c'était en grille 256, les deux listes recouvriraient F (cellule 19_23 = centre de F).** C'est le seul doute sérieux sur F.
6. **Muldraugh – West outskirts Shipping** : « Cell 32x32 » sans grille précisée, mais il est loin dans les deux cas.
7. **HydeCo. Knox Underground! 42.22.2** (3811471690, 19 108) : il ajoute 8 « puits secs » vers des grottes, « dans des endroits isolés du sud-ouest et du centre » du comté, et 22 mines. Les positions ne sont pas publiées. Ce n'est apparemment pas un mod qui remplace des cellules, mais un puits pourrait tomber près d'un site (non vérifié).
8. **Règle « un mod B41 ne se charge pas en B42 »** : elle est vérifiée par des sources communautaires et par l'erreur `invalid chunk width 10x10` citée par des joueurs, mais pas dans le code du jeu.
9. **Abonnés** : ce sont les abonnés actuels. Beaucoup ne jouent plus. Les portages B42 de petite taille (moins de 3 000 abonnés) sont listés pour être complet.
10. **Tous les mods de carte n'ont pas été examinés.** Le Workshop en compte des milliers. On a couvert les environ 90 plus abonnés avec l'étiquette « Map » (toutes versions, et B42 seulement), plus des recherches par nom pour chaque mod demandé.
    Un petit mod B42 inconnu peut encore occuper une cellule d'un site.

---

## Sources principales

- Fichiers du jeu installé : `…/media/maps/Muldraugh, KY/map.info`, noms des `*.lotheader` (4065), `chunkdata_38_41.bin`, `worldmap-annotations.lua`.
- API publique Steam `ISteamRemoteStorage/GetPublishedFileDetails` (titres, descriptions, abonnés, étiquettes).
- Listes Workshop triées par abonnés :
  - [toutes versions](https://steamcommunity.com/workshop/browse/?appid=108600&requiredtags%5B%5D=Map&browsesort=totaluniquesubscribers) ;
  - [B42](https://steamcommunity.com/workshop/browse/?appid=108600&requiredtags%5B%5D=Map&requiredtags%5B%5D=Build+42&browsesort=totaluniquesubscribers).
- Pages Workshop `https://steamcommunity.com/sharedfiles/filedetails/?id=<ID>`, commentaires `…/comments/<ID>`, fils de discussion et journaux de mises à jour cités dans les tableaux.
- Outils trouvés mais non utilisés comme source :
  - [Is this cell taken](https://rakib-ryan.itch.io/is-this-cell-taken) (données B41, 2024) ;
  - [Map Mod Manager](https://steamcommunity.com/sharedfiles/filedetails/?id=3360392628).
- PZwiki (pzwiki.net) a refusé l'accès automatique (erreur 403). Il n'est donc pas cité.
