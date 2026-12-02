# Knox Visitor 0.1.0 : plan commun

Ce fichier est le cahier des charges partagé par les agents qui fabriquent la 0.1.0. Chaque agent travaille dans
**son** worktree et **sa** branche, ne touche qu'aux fichiers de son lot, commite sur sa branche et ne pousse rien.
Le coordinateur fusionne les branches dans `main`, écrit le CHANGELOG, fait le README (skill pz-mod-docs), le tag et
le push.

## Histoire et décisions du joueur (30/11/2026)

- Le crash de la soucoupe sort du mod Retro Ray Gun (0.3.0) et devient ce mod, **Knox Visitor**. Il marche **seul**.
  - Retro Ray Gun (dépôt KnoxVisitor-RayGun) garde seulement le pistolet rouge : la copie humaine.
  - Plasma Saber devient « Ray Saber » (dépôt KnoxVisitor-RaySaber), le sabre copié.
  - Si l'un de ces mods est actif, la caisse du crash donne en plus quelques cellules pour son arme.
- Juillet 1993 : la soucoupe tombe dans les bois du comté de Knox. L'armée l'abat, boucle la **Zone Juliette**
  (EN « Zone Juliet » ; remplace « Secteur 7 », trop proche de l'agence des films Transformers) et parle d'une
  « pluie de météores ».
  - *Note du 02/12/2026 (histoire canonique validée par le joueur) : la soucoupe est **tombée, jamais abattue**.
    Aucun texte du jeu ne parle de tir ni ne dit qui l'a fait tomber ; elle tombe « quelque part » dans le comté, pas
    forcément dans les bois (3 endroits sur 9 sont des champs).*
  - L'armée était en train d'emporter la soucoupe quand l'épidémie a commencé.
  - La mini base et le camion remorque de cette récupération sont en cours de dessin : variantes à faire choisir au
    joueur, pas dans ce lot.
- **Soucoupe V2 « La Brisée »** : cassée en deux moitiés. Modèle :
  `scratchpad/crash_v2/soucoupe/soucoupe_v2.x` + `soucoupe_v2.png`, constructeur `make_saucer.py 2 [--sans-sol]`.
  Les moitiés doivent pouvoir être posées séparément (une moitié ira peut-être sur la remorque).
- **Le Rayon du Visiteur** (EN « Visitor's Ray ») : l'ancien « pistolet de politesse », modèle « Goutte ».
  - Même rayon que le pistolet à rayons : un tir qui porte tue, cadavre en squelette, désintégration.
  - 6 charges qui reviennent seules, pas de cellule, pas d'usure, ne se décharge pas.
  - Un par compte en multijoueur, un par monde en solo.
  - Nouveau : son infobulle affiche les charges et le temps avant la prochaine charge (le joueur a cru à une panne).
- **La Lame du Visiteur** (EN « Visitor's Blade »), version **V1 « Goutte »** :
  - modèle `scratchpad/crash_v2/sabre/sabre_v1.x` (éteinte) et `sabre_v1_lit.x` (allumée), texture `sabre_v1.png`,
    icône `icone_v1.png`, constructeur `make_alien_saber.py 1` ; repeinte dans l'esprit du jeu le 2026-12-01
    (texture `texture_style`, icône `icone_lame.py`, les deux par `docs/outils/lame/assets_lame.py --visuels`) ;
  - même logique que le pistolet : trouvée au crash, pas de cellule, des charges qui reviennent seules, pas
    d'usure, un coup allumé tue.
- **Site taille L par défaut** (51×51), avec une option de partie S / M / L.
  - Plans case par case : `scratchpad/crash_v2/site/layouts.lua`, `plan_{S,M,L}.png`, rapport `SI_site.md`.
  - Zombies du site : défaut selon la taille (S 25, M 40, L 60), option jusqu'à 100.
- **Route de terre** de 3 cases entre la route la plus proche et l'entrée du site. Tracés : `scratchpad/crash_v2/site/routes.lua`.
- **Sol brûlé sans damier** : `scratchpad/crash_v2/technique/T_technique.md` § 4.

`scratchpad` = le dossier de travail temporaire de la session Claude (non conservé ; les rapports utiles sont résumés dans docs/ et le CHANGELOG).
Le rapport technique `crash_v2/technique/T_technique.md` donne les preuves pour : la soucoupe en modèles de sprite,
la route, les véhicules et le sol brûlé.

## Noms

| Chose | Nom |
|---|---|
| Mod | id `KnoxVisitor`, nom « Knox Visitor » |
| Module des scripts | `KnoxVisitor` (`module KnoxVisitor { imports { Base } … }`) |
| Table Lua globale | `KnoxVisitor` (en local : `local KV = KnoxVisitor`) |
| Fichiers Lua | `media/lua/{shared,server,client}/KnoxVisitor/KV_*.lua` |
| Préfixes | sons `KV_`, textures `Item_KV_*`, clés de traduction `IGUI_KV_*`, `Tooltip_KV_*`, etc. |
| Options de partie | page `KnoxVisitor`, options `KnoxVisitor.<Nom>` |
| Pistolet | `KnoxVisitor.VisitorRay` ; munition interne `KnoxVisitor.VisitorRayCharge` (registre `knoxvisitor:visitor_ray_charge`) |
| Lame | `KnoxVisitor.VisitorBlade` |
| Papiers | `KnoxVisitor.TVListing1954`, `PawnTicket`, `ArmyMemo`, `JulietReport` (ex Sector7Report), `VisitorJournal`, `NameBadge` |
| ModData global | `KnoxVisitor_Site` |
| Commandes réseau | module `KnoxVisitor` |

Textes FR/EN dans `media/lua/shared/Translate/{FR,EN}/*.json`. Aucun caractère non ASCII dans une chaîne Lua : le jeu
l'affiche « ? ». Les textes accentués passent par les JSON.

## Lots

### Lot « port » : branche `v0.1/port`, worktree `../KnoxVisitor-wt-port`

C'est le seul lot qui possède les fichiers communs : `mod.info`, `sandbox-options.txt`, `registries.lua`, les JSON
de traduction et `mod/workshop.txt`.

1. Reprendre de KnoxVisitor-RayGun (commit `4a1e047`, lire avec `git -C ../KnoxVisitor-RayGun show 4a1e047:<chemin>`) :
   - le site du crash (`RRG_Site*.lua`) ;
   - les papiers (`RRG_Lore*.lua`, `RRG_LoreLoot.lua`, `RRG_Lore.txt`, icônes `Item_RRG_*.png`) ;
   - le pistolet de politesse (`RRG_Courtesy.lua`, `CourtesyRayGun` dans `RRG_Items.txt`, son modèle, sa texture,
     son icône) ;
   - la partie « rayon » de `RRG_Effect.lua` pour le Rayon du Visiteur ;
   - les sons utilisés, copiés et renommés `KV_*` ;
   - les traductions, les options et les bancs `dev/test_site.lua` et `dev/test_lore.lua` ;
   - les outils d'images utiles (`docs/outils/visuels/`).

   Tout renommer selon le tableau des noms. « Secteur 7 » devient « Zone Juliette » partout. Les papiers peuvent dire
   que l'armée emportait la soucoupe quand l'épidémie a commencé.
2. Infobulle du Rayon du Visiteur : charges et minutes avant la prochaine charge.
3. Le site v2 :
   - tailles S/M/L selon `layouts.lua`, L par défaut ;
   - construction par blocs de 8×8 cases au fil du chargement (`LoadGridsquare`, marque par case) ;
   - route de terre (`routes.lua`, recette `shovelGround` du rapport technique) ;
   - camions (`addVehicleDebug` côté serveur, sans clé) ;
   - sol brûlé corrigé ;
   - zombies répartis par zone.

   La soucoupe vient du lot « soucoupe » : appeler l'interface ci-dessous, et prévoir un repli si elle est absente
   (`KnoxVisitor.Saucer == nil`), car les branches seront fusionnées après. La caisse K-7 donne aussi la Lame du
   Visiteur (fonction du lot « lame » : `KnoxVisitor.Blade.prepareNew(item, nowHours)`, avec un repli si elle est
   absente).
4. Bancs à jour, avec des mutations toutes attrapées.

### Lot « soucoupe » : branche `v0.1/soucoupe`, worktree `../KnoxVisitor-wt-soucoupe`

La soucoupe V2 en modèles de sprite (`IsoObject:setSpriteModelName`, blocs `spriteModel`), un morceau par case,
comme la rampe vanilla `ramps_01`. Interface :

- `KnoxVisitor.Saucer.place(half, x, y, z, rot)` pose une moitié (`"A"` ou `"B"`), centre de la moitié en x,y et
  rotation 0/90/180/270. Elle marque chaque objet `getModData().KV_site = true`, transmet aux joueurs et retourne
  le nombre d'objets posés.
- `KnoxVisitor.Saucer.footprint(half, rot)` retourne la liste des cases `{dx, dy}` occupées.

Fichiers :
- `media/scripts/KnoxVisitor/KV_Saucer*.txt` ;
- `media/models_X/KnoxVisitor/Saucer/` et `media/textures/KnoxVisitor/Saucer*.png` ;
- `media/lua/server/KnoxVisitor/KV_Saucer.lua` ;
- une commande de debug pour poser la soucoupe près du joueur, pour le premier test en jeu ;
- `dev/test_saucer.lua`.

Repli prévu si les modèles de sprite ne marchent pas : une épave de véhicule (rapport technique § 1, plan B).
L'écrire dans le rapport, ne pas le coder.

### Lot « lame » : branche `v0.1/lame`, worktree `../KnoxVisitor-wt-lame`

La Lame du Visiteur, d'après Plasma Saber (`../KnoxVisitor-RaySaber`, à lire seulement) :
- allumée ou éteinte (`ActivatedItem`), lumière, son de bourdonnement (sons copiés en `KV_Blade*`) ;
- un coup allumé tue ;
- charges qui reviennent seules, pas d'usure ;
- infobulle avec charges et prochaine charge ;
- modèles éteint et allumé, icône.

Fichiers :
- `media/lua/{shared,client,server}/KnoxVisitor/KV_Blade*.lua` ;
- `media/scripts/KnoxVisitor/KV_Blade.txt` ;
- modèles, textures et sons `KV_Blade*` ;
- `dev/test_blade.lua`.

Interface : `KnoxVisitor.Blade.prepareNew(item, nowHours)`.

Les clés de traduction et les options de ce lot vont **en bloc à la fin** des fichiers communs, pour une fusion
facile.

## Règles pour tous

- Build 42.22.2. Le code du jeu fait foi : jar lu avec `python3 -I ../KnoxVisitor-RayGun/dev/jdis.py`, `media/`
  vanilla, stubs Umbrella dans `../KnoxVisitor-RayGun/tools/Umbrella/library`.
- Ne jamais lancer le jeu, Java ni un décompilateur. Python avec `-I`.
- Kahlua n'a ni `next`, ni `goto`, ni `math.random` (utiliser `ZombRand`).
- Aucun élément d'interface plein écran.
- Multijoueur obligatoire : le serveur décide et pose. Les joueurs n'envoient que des demandes vérifiées.
  Écrire avec les appels qui transmettent : `transmitCompleteItemToClients`, `sendAddItemToContainer`,
  `syncHandWeaponFields`, etc.
- Bancs hors jeu (`lua dev/<banc>.lua`, Lua 5.5 installée) avec un jeu simulé strict, comme
  `KnoxVisitor-RayGun/dev/test_site.lua`, plus des mutations (`--mutations`) qui doivent toutes faire échouer le banc.
- Rien de repris d'un film ou d'un jeu : ni nom, ni forme, ni personnage.
- Commits en français : `v0.1/<lot> : …`, terminés par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Ne pas pousser, ne pas toucher à `main`.
- Rapport final : ce qui est fait, ce qui est vérifié (et comment), ce qui reste à voir en jeu (⏳), les clés de
  traduction et options ajoutées.
