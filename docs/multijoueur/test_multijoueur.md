# Premier essai à 2 joueurs des 5 mods Knox (plan pas à pas)

Pour : Knox Visitor 0.5.1, Knox Retro Ray Gun 0.5.1, Knox Ray Saber 0.2.5, Knox Ray Generator 0.2.1,
Knox Parachute 0.1.8, jeu 42.22.2. Écrit le 04/12/2026.

Durée : 10 minutes de préparation, puis 40 à 50 minutes de jeu. Les étapes vont de la plus importante à la moins
importante : si le temps manque, garde la fin pour une autre fois.

Légende : ✅ vérifié dans le code du jeu · 🌐 lu sur le web · ⏳ pas vérifié, à voir pendant l'essai.
Les preuves sont dans `hebergement.md` (connexion, serveur) et `audit_04-12-2026.md` (les mods, avant les corrections
du 04/12/2026), même dossier.

---

## 1. La mise en place

### 1.1 Ce qu'il faut savoir avant

- **Les mods ne sont pas sur le Workshop : le jeu ne les envoie jamais à l'autre joueur.** Chaque joueur doit avoir
  les 5 mods chez lui, avec **exactement les mêmes fichiers**. À la connexion, le serveur compare les fichiers Lua et
  les scripts ; s'ils sont différents, le joueur est expulsé avec « Vous avez été expulsé car vos fichiers du jeu ne
  correspondent pas à ceux du serveur ». S'il manque un mod : « Le Mod "…" n'est pas installé ». ✅
- **Même version du jeu** pour les deux (42.22.2), sinon la connexion est refusée. ✅
- Le joueur qui rejoint n'a pas besoin d'activer les mods dans son menu : son jeu charge la liste du serveur. ✅
- **« Héberger » lance un 2e programme, le serveur**, sur l'ordinateur de l'hôte. Le jeu de l'hôte n'est qu'un
  joueur comme l'autre. Conséquence importante : les lignes du site, du pilote, de la balise et des objets donnés
  sont écrites dans le journal **du serveur**, `~/Zomboid/coop-console.txt`, pas dans `console.txt`. ✅
- Un jeu lancé avec Steam et un jeu lancé avec `-nosteam` ne peuvent pas jouer ensemble, dans aucun sens. ✅
- Deux jeux Steam du **même compte Steam** ne peuvent pas être sur le même serveur (« already connected »). ✅

Trois façons de jouer à deux. **Choisis la A si un ami a le jeu** ; la B si tu es seul.

| Façon | Il faut | État |
|---|---|---|
| **A. « Héberger » sur ce Mac + un ami chez lui** | un ami avec Project Zomboid 42.22.2 sur Steam, ami Steam avec toi | ✅ dans le code ; ⏳ jamais essayé ici (connexion Steam entre deux box) |
| **B. Seul : deux jeux sur ce Mac, sans Steam** | ce Mac (16 Go de mémoire, c'est juste) | ✅ dans le code (`-nosteam`, `-cachedir`) ; ⏳ le lancement de 2 jeux sur Mac n'a pas été essayé |
| C. Serveur dédié sur ce Mac | plus de réglages à la main | ✅ dans le code ; ⏳ jamais démarré ici. À garder si A et B ne marchent pas : voir `hebergement.md` § 3 et (b) |

### 1.2 Façon A : tu héberges, ton ami rejoint

**Sur ce Mac (toi = joueur 1, J1)**

1. Prépare les mods pour ton ami. Dans le Terminal (une seule fois, et **à refaire après chaque changement d'un mod**) :

   ```sh
   mkdir -p ~/Desktop/mods_knox
   cd ~/Zomboid/Workshop
   for m in KnoxVisitor RetroRayGun PlasmaSaber RayGenerator KnoxParachute; do
     cp -RL "$m/Contents/mods/$m" ~/Desktop/mods_knox/
   done
   cd ~/Desktop && zip -r -X mods_knox.zip mods_knox
   ```

   Envoie `mods_knox.zip` à ton ami (il est privé : ne le mets pas en ligne).
2. Dans Steam : Bibliothèque > clic droit sur Project Zomboid > Propriétés > Options de lancement : écris `-debug`.
   Le serveur lancé par « Héberger » passe alors aussi en mode debug, et les mods écrivent leurs lignes de test. ✅
   (Enlève `-debug` après l'essai.)
3. Lance le jeu **avec Steam** (pas de `-nosteam`). Menu principal > **HÉBERGER**.
4. **Avant de cliquer sur DÉMARRER**, clique sur **« Modifier les réglages ... »**. Choisis les réglages `servertest`
   (ou « Créer de nouveaux réglages » avec ce nom). Ajoute les 5 mods à la liste « Mods utilisés par ce serveur » :
   `KnoxVisitor`, `RetroRayGun`, `PlasmaSaber`, `RayGenerator`, `KnoxParachute` (pas Dragon Bloodline). Laisse la
   liste du Workshop vide. Le jeu se recharge, puis montre les options. Règle-les comme au § 2, puis **Enregistrer**.
   ✅ Piège : si tu cliques DÉMARRER avant, le jeu crée un réglage avec **aucun mod**, et le serveur tourne sans eux.
   (⏳ le nom exact de chaque bouton de cet écran n'a pas été vu en jeu.)
5. « Mémoire du serveur » : **3072** Mo. DÉMARRER. Crée ton personnage.
6. En jeu, tape dans le chat (touche T, ou Entrée) : `/players` pour voir ton nom exact, puis
   `/setaccesslevel "TonNom" admin`. Vérifie qu'une icône **Admin** est apparue dans la barre de gauche.
   Pourquoi : en mode Steam, tu te connectes sous ton nom Steam, et le serveur ne te donne peut-être pas le rôle admin
   tout seul ; sans ce rôle, le menu **[KV debug]** ne s'affiche pas (Knox Visitor 0.5.1), et le serveur refuserait ses
   commandes.
   ✅ (code) / ⏳ (ce que montre le jeu).
7. Échap > **INVITER DES AMIS** > choisis ton ami > **INVITER**. ✅

**Chez ton ami (joueur 2, J2)**

1. Même version du jeu, 42.22.2.
2. Il dézippe `mods_knox.zip` et met les **5 dossiers** dans son dossier `Zomboid/mods/` :
   - sur Mac : `~/Zomboid/mods/KnoxVisitor/42/mod.info` doit exister (pareil pour les 4 autres) ✅ ;
   - sur Windows : `C:\Users\<son nom>\Zomboid\mods\KnoxVisitor\42\mod.info` ⏳ (pas essayé).
   Il ne doit pas avoir une autre copie de ces mods ailleurs.
3. Il lance le jeu **avec Steam, sans `-debug`** (un joueur qui rejoint en `-debug` est refusé s'il n'est pas admin ✅),
   et accepte ton invitation Steam.

### 1.3 Façon B : seul, deux jeux sur ce Mac (sans Steam) ⏳

Tout se fait sans Steam, avec deux dossiers à part, pour ne pas toucher à ton `~/Zomboid` habituel.

1. Une seule fois, dans le Terminal (des liens vers tes mods, comme dans `Workshop`) :

   ```sh
   for d in ZomboidA ZomboidB; do
     mkdir -p "$HOME/$d/mods"
     for m in KnoxVisitor RetroRayGun PlasmaSaber RayGenerator KnoxParachute; do
       ln -s "$HOME/Zomboid/Workshop/$m/Contents/mods/$m" "$HOME/$d/mods/$m"
     done
   done
   ```

   Sans Steam, le jeu ne lit pas le dossier `Workshop`, seulement `mods` ✅.
2. Lance les deux jeux (chacun dans sa fenêtre ; ferme les autres programmes) :

   ```sh
   APP="$HOME/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app"
   open -n "$APP" --args -nosteam -cachedir="$HOME/ZomboidA" -debug
   open -n "$APP" --args -nosteam -cachedir="$HOME/ZomboidB"
   ```

   ⏳ Si les options ne passent pas (le jeu montre ton profil habituel), lance à la place
   `"$APP/Contents/MacOS/JavaAppLauncher" -nosteam -cachedir="$HOME/ZomboidA" -debug &` (puis pareil pour B, sans
   `-debug`). Les deux dossiers partent de zéro : langue, touches et options du jeu à régler dans chaque fenêtre.
   Mets les deux jeux **en fenêtre** (Options > Affichage) et les graphismes au plus bas.
3. Jeu A (J1) : HÉBERGER, « Nom du compte » au choix (par exemple `hote`), puis les étapes 4 à 6 de la façon A, avec
   **2048 Mo** de mémoire du serveur. Sans Steam, ton compte est déjà admin ✅ (l'étape 6 ne coûte rien).
4. Jeu B (J2) : REJOINDRE > adresse `127.0.0.1`, port `16261`, un nom (par exemple `invite`) et un mot de passe au
   choix : le compte est créé à la première connexion ✅. Accepte la fenêtre du pare-feu de macOS si elle s'ouvre ⏳.
5. Pour avoir aussi les lignes de test du jeu B : dans le jeu A, `/setaccesslevel "invite" admin`, puis relance le
   jeu B avec `-debug` ✅.

### 1.4 Ce qui est vérifié, ce qui ne l'est pas

| Point | État | Source |
|---|---|---|
| L'ami doit avoir les mêmes mods en local ; aucun envoi de mod hors Workshop | ✅ | `ConnectToServerState.CheckMods`, `ConnectionDetails.writeMods` |
| Contrôle des fichiers à la connexion (somme de contrôle, activé par défaut) | ✅ | `ServerOptions` (`DoLuaChecksum`), `LoginPacket.processServer` |
| Dossiers lus : `~/Zomboid/mods/<id>/` toujours ; `~/Zomboid/Workshop/…` seulement avec Steam | ✅ | `ZomboidFileSystem.getAllModFolders` |
| « Héberger » : mods pris dans `~/Zomboid/Server/servertest.ini` (`Mods=`), options dans `servertest_SandboxVars.lua` | ✅ | `ServerOptions.init`, `GameServer.main`, `CoopOptionsScreen.lua` |
| Format `Mods=KnoxVisitor;RetroRayGun;PlasmaSaber;RayGenerator;KnoxParachute` (le `\` devant n'est plus utile) | ✅ 🌐 | `GameServer.main` ; [Pine Hosting, B42](https://pinehosting.com/blog/modded-project-zomboid-server-hosting-build-42-install-steam-workshop-mods-fixes) (lu par l'agent de recherche) |
| Partie hébergée avec Steam : seuls l'hôte et les amis invités entrent | ✅ | `SteamUtils.clientInitiateConnectionCallback` |
| Journal du serveur hébergé : `~/Zomboid/coop-console.txt` ; serveur dédié : `server-console.txt` | ✅ | `GameServer.main`, `CoopSlave.initStreams` |
| Deux jeux sur un Mac : aucun verrou du jeu ; `-nosteam` et `-cachedir` existent | ✅ | `MainScreenState.main`, `ZomboidFileSystem.setCacheDir` |
| Lancer 2 jeux avec `open -n … --args` | ⏳ | — |
| Assez de mémoire (16 Go) pour 2 jeux + 1 serveur | ⏳ | — |
| Connexion Steam entre deux box, chemin Windows de l'ami | ⏳ | — |
| Serveur dédié sur Mac (`StartServer.command`, Java du jeu) | ✅ code, ⏳ démarrage | `hebergement.md` § 3 ; [Pindrop](https://pindrop.gg/project-zomboid/dedicated-server) (lu par l'agent) |
| PZwiki (serveur dédié, mods en multijoueur) | ⏳ | page refusée aux robots (403) : non lue |

---

## 2. Les réglages pour un essai rapide

### 2.1 Les options à changer (écran « Modifier les réglages ... »)

| Où | Option | Valeur pour l'essai | Pourquoi |
|---|---|---|---|
| Options du serveur | **PVP** | non | par défaut oui ✅ : un tir de rayon raté sur l'autre joueur le blesserait |
| Options de partie > Zombies | Nombre de zombie | **Faible** | moins de bazar ; les zombies du site suffisent |
| Options de partie > Véhicules | **Utilisation simplifiée** | oui | « Démarrer le moteur » sans clé ni fils ✅ (`ISVehicleMenu.lua:93-94`) : le tracteur n'a pas de clé |
| Knox Visitor | Site du crash (Zone Juliette) | oui | |
| Knox Visitor | Taille du site du crash | **L : le camp de campagne** | le convoi et le poste d'écoute n'existent qu'en L |
| Knox Visitor | Zombies du site du crash | **10** | au lieu de 120 |
| Knox Visitor | Zombies du poste d'écoute | **5** | au lieu de 60 |
| Knox Visitor | Recharge du Rayon du Visiteur (minutes) | **5** | une charge revient vite (le minimum) |
| Knox Parachute | Ouverture automatique | oui (par défaut) | |
| Le reste | — | par défaut | |

Si la page « Knox Visitor » n'apparaît pas dans l'écran, ferme le jeu et ajoute ceci dans
`~/Zomboid/Server/servertest_SandboxVars.lua`, à l'intérieur de `SandboxVars = { … }` ⏳ :

```lua
    VehicleEasyUse = true,
    Zombies = 5,
    KnoxVisitor = {
        SiteEnabled = true,
        SiteSize = 3,
        SiteZombies = 10,
        PostZombies = 5,
        VisitorRayRechargeMinutes = 5,
    },
```

et dans `~/Zomboid/Server/servertest.ini` : `PVP=false` et
`Mods=KnoxVisitor;RetroRayGun;PlasmaSaber;RayGenerator;KnoxParachute`.

### 2.2 Devenir admin, le menu [KV debug]

- Hôte : jeu lancé avec `-debug`, puis `/setaccesslevel "TonNom" admin` (§ 1.2, étape 6).
- Le menu : clic droit sur le sol > **[KV debug]** > Saucer, Convoy, Visitor's Core. En solo, il n'apparaît qu'en
  `-debug` ; sur un serveur (« Héberger » compris), seulement pour un admin (Knox Visitor 0.5.1), et le serveur
  revérifie le rôle à chaque commande ✅.
- Si une commande ne fait rien : cherche `debug command refused for` dans `~/Zomboid/coop-console.txt` (rôle
  manquant : refais `/setaccesslevel`).
- Commandes utiles dans le chat (admin) ✅ :
  - `/teleportto x,y,z` : aller à des coordonnées (exemple : `/teleportto 11426,8413,0`) ;
  - `/teleport "NomJ2" "NomJ1"` : amener J2 près de J1 ;
  - `/godmod "Nom" -true` (ou `-false`) : invincible pendant l'essai. **Pas de « Invisible »** : le jeu coupe alors
    les sons du personnage (le bourdonnement des lames) ;
  - `/additem "Nom" Module.Objet nombre` : donner un objet ;
  - `/save` : enregistrer le monde avant de quitter.

### 2.3 Trouver le site

Le serveur choisit l'endroit une seule fois, au premier lancement du monde. Sur ce Mac, après le premier lancement :

```sh
grep "chosen spot" ~/Zomboid/coop-console.txt
```

Tu lis par exemple `[KnoxVisitor] site: chosen spot B at 11440,8416 (from seed)`. **Garde une copie de ce fichier dès
le premier lancement** : la ligne n'est plus jamais réécrite. Plus tard, `grep "site: plan" ~/Zomboid/coop-console.txt`
donne au moins la lettre (`plan B size L: …`). Façon B : `~/ZomboidA/coop-console.txt`.

| Lettre | Centre du site L | Caisse K-7 (à une case près) |
|---|---|---|
| A | 9904, 10672 | 9907, 10658 |
| B | 11440, 8416 | 11426, 8413 |
| C | 8656, 8992 | 8659, 8978 |
| D | 6821, 7360 | 6818, 7374 |
| E | 6400, 11008 | 6397, 11022 |
| F | 4864, 5920 | 4867, 5906 |
| G | 2944, 11776 | 2958, 11779 |
| H | 10192, 14032 | 10206, 14035 |
| I | 7648, 10864 | 7634, 10861 |

(table du README de Knox Visitor). Le site se construit quand un joueur arrive : attendre quelques secondes.

Les autres lignes qui donnent un endroit (dans `coop-console.txt`, après le passage d'un joueur) :

```sh
grep -E "convoy: tractor|pilot at|copilot's point|copilot's things" ~/Zomboid/coop-console.txt
```

### 2.4 Les objets à se donner (J1, admin, dans le chat)

Remplace `J1` et `J2` par vos vrais noms (`/players`).

```
/additem "J1" Base.WalkieTalkie5 1
/additem "J2" Base.WalkieTalkie5 1
/additem "J1" Base.Battery 2
/additem "J2" Base.Battery 2
/additem "J2" RetroRayGun.RayGun 1
/additem "J2" RetroRayGun.EnergyCell 16
/additem "J2" PlasmaSaber.PlasmaSaber 1
/additem "J2" PlasmaSaber.SaberCell 2
/additem "J2" RayGenerator.RayGenerator 1
/additem "J2" RayGenerator.RayCell 20
/additem "J2" KnoxVisitor.JulietReport 1
/additem "J1" KnoxParachute.Parachute 1
/additem "J1" Base.ElectronicsMag4 1
/additem "J2" Base.ElectronicsMag4 1
```

Le talkie-walkie militaire va de 0,2 à 1000 MHz : il capte 243,0 ✅. Il marche avec une pile.
`Base.ElectronicsMag4` est le « Magazine : Tout savoir sur les groupes électrogènes » : le lire permet de brancher un
générateur (sinon il faut Électricité 3), pour le générateur à rayons comme pour le Cœur.

---

## 3. Les étapes

Pour chaque étape : ce que fait J1 (l'hôte, admin), ce que fait J2, et ce qu'on doit voir. Note ✅ ou ❌ et ce que
vous avez vu ; une capture d'écran aide beaucoup (Fn + F10, rangée dans `~/Zomboid/Screenshots/`).
Avant de commencer : `/godmod "J1" -true` et `/godmod "J2" -true`.

### Étape 0 — La connexion (5 min)

- **J2** se connecte.
- **On doit voir** : aucun message « Le Mod … n'est pas installé » ni « fichiers ne correspondent pas ». J2 apparaît
  dans le monde.
- **J2** fait un clic droit sur le sol : **pas** de menu [KV debug] (il n'est pas admin). **J1**, lui, l'a.
- **J1**, dans le Terminal : `grep "\[KnoxVisitor\]" ~/Zomboid/coop-console.txt | head -20` montre des lignes
  `core: tile knoxvisitor_core_01_0 …`, `beacon: channel 243.0 MHz registered …`, `site: chosen spot …`.
- [ ] ✅ / ❌ : ……

### Étape 1 — Un seul site pour les deux (5 min)

- **J1** : `/teleportto <centre du site>,0` (§ 2.3), puis `/teleport "J2" "J1"`.
- **Les deux** marchent dans le camp : la soucoupe (moitié A dans le cratère), les tentes, le mirador, le poste
  d'écoute et le convoi un peu plus loin. Choisissez un objet précis (une caisse, une tente) et dites ce que chacun voit.
- **On doit voir** : le **même** site, au même endroit, avec les mêmes objets, chez les deux.
- **À noter (point S-1 de l'audit)** : si l'un voit un trou (une tente, une clôture qui manque) et pas l'autre, il se
  déconnecte et revient. Le trou reste-t-il ?
- **J2** : clic droit sur le « Rapport de l'armée : Zone Juliette » > Lire. **On doit voir** chez J2 : « Zone Juliette
  marquée sur la carte » et la marque sur sa carte (touche M). J1 n'a rien de nouveau sur sa carte.
- [ ] ✅ / ❌ : ……

### Étape 2 — La caisse K-7 : un Rayon et une Lame pour chacun, un seul Cœur (5 min)

- **J1** va à 3 cases de la caisse « pièces à conviction K-7 » (coordonnées § 2.3). **J2** reste à 15 cases.
- **On doit voir** chez J1 : « Vous trouvez le Rayon du Visiteur dans la caisse K-7 » puis « … la Lame du Visiteur … »
  (au plus quelques secondes) ; le Rayon et la Lame sont **dans son inventaire**. Dans la caisse : **un** Cœur du
  Visiteur, des papiers, des cellules pour les autres mods.
- **J2** s'approche à son tour : il reçoit **son** Rayon et **sa** Lame, avec les mêmes messages.
- **J1** prend le Cœur. **J2** regarde la caisse : **plus de Cœur**, et il n'en revient pas.
- **J1** s'éloigne et revient à la caisse : **aucun** 2e Rayon.
- Dans `coop-console.txt` : `visitor ray for user:J1`, `visitor blade for user:J1`, la même chose pour J2, et une seule
  fois `visitor core for world`.
- [ ] ✅ / ❌ : ……

### Étape 3 — Le tir du rayon vu par l'autre (4 min)

- **J1** tire avec le **Rayon du Visiteur** sur un zombie du site ; **J2** regarde, à moins de 10 cases.
- Puis **J2** tire avec le **pistolet à rayons rétro** (charger : touche « Recharger », avec les cellules d'énergie
  dans l'inventaire) ; **J1** regarde.
- **On doit voir, chez les deux** : le zombie tombe d'un coup et devient un **squelette** ; le cadavre reste squelette.
- **À noter** : l'éclair vert du tir, l'autre le voit-il (point S-4) ? Le crépitement de la mort, entendu une ou
  **deux** fois (point M-1 de l'audit, corrigé : attendu **une seule fois**) ?
- Le Rayon garde ses charges (infobulle : charges et prochaine charge), et une charge revient au bout de 5 minutes de
  jeu.
- [ ] ✅ / ❌ : ……

### Étape 4 — La lame et le sabre allumés (5 min)

- **J1** prend la **Lame du Visiteur** en main et l'allume (touche à droite de M, ou clic droit > Allumer).
  **J2** regarde et écoute.
- **On doit voir** chez J2 : la lame **allumée** dans les mains de J1, le bourdonnement, la lumière. J1 éteint : le
  bourdonnement s'arrête chez J2 aussi (point S-5).
- **J2** insère une cellule dans le **sabre à rayons** (clic droit sur le sabre > Insérer une cellule), le prend en
  main et l'allume. **J1** regarde.
- **Attendu depuis Knox Ray Saber 0.2.5 (problème I-1 de l'audit, corrigé)** : J1 entend le bourdonnement et voit
  la **lame allumée** (au plus une demi-seconde après). J2 éteint : la lame disparaît chez J1. Note ce que tu vois
  (capture d'écran).
- Un coup de lame allumée sur un zombie le tue d'un coup, vu par les deux.
- [ ] ✅ / ❌ : ……

### Étape 5 — Le joueur 2 conduit le convoi attelé (6 min)

- Trouver le convoi : `grep "convoy: tractor" ~/Zomboid/coop-console.txt` (ligne `tractor at x,y … hitched`).
  `/teleportto x,y,0` pour J1, puis `/teleport "J2" "J1"`.
- **J2** ouvre la portière du tracteur, s'assied, « Démarrer le moteur », roule doucement 30 mètres, tourne, s'arrête.
- **J1** regarde de côté, puis monte comme passager si c'est possible.
- **On doit voir** chez les deux : le tracteur **et** la remorque (avec la moitié de la soucoupe) avancent ensemble,
  sans saut ni tremblement, et s'arrêtent au même endroit chez les deux.
- Si le convoi n'est pas là : **J1**, sur un terrain plat et dégagé, clic droit sur le sol > [KV debug] > Convoy >
  « Place army convoy (hitched) here, heading north ».
- [ ] ✅ / ❌ : ……

### Étape 6 — Le pilote et son parachute (4 min)

- Trouver le pilote : `grep "pilot at" ~/Zomboid/coop-console.txt` (il naît derrière le camp, à 40-60 cases du centre).
  Il porte une combinaison de vol et un casque de vol.
- **J2** le tue. **J1** ouvre son cadavre.
- **On doit voir** chez les deux : **un** « Parachute » dans le cadavre. Dans le journal : `pilot down: parachute in his
  inventory`. **J1** le prend (il servira à l'étape 9).
- [ ] ✅ / ❌ : ……

### Étape 7 — La balise sur 243,0 MHz, pour les deux (6 min)

- **Les deux** : clic droit sur le talkie-walkie > ouvrir la radio, mettre une pile, allumer, régler **243,0 MHz**.
- **On doit voir chez chacun, pour lui seul** : « …bip… » au-dessus de sa tête toutes les 3 à 6 secondes, avec un petit
  bip, et la radio qui affiche « bip... ... bip... ... bip... ».
- `grep "copilot" ~/Zomboid/coop-console.txt` donne la place du copilote. **J1** s'y téléporte à 100 cases environ,
  puis marche : le bip devient plus fort et plus serré, jusqu'à « BIP-BIP-BIP ». Au bout : une voile pliée, une
  trousse rangée en rang et la **Balise de détresse**. **J2** reste loin.
- **J1** ramasse la balise. **On doit voir** : dans la minute de jeu, le bip s'arrête **chez les deux**, même chez J2 qui
  est loin. Journal : `beacon picked up by J1: the signal stops for everyone`.
- [ ] ✅ / ❌ : ……

### Étape 8 — Le générateur à rayons, et le Cœur posé (4 min)

- Les deux lisent d'abord le magazine des groupes électrogènes (clic droit > Lire).
- Près d'une maison : **J2** pose le générateur à rayons par terre, puis clic droit > Générateur > **Brancher**, puis
  Générateur > **Insérer des cellules** > Remplir, puis Générateur > **Allumer**.
- **On doit voir** chez les deux : le même modèle (le bocal), la même charge dans Générateur > Infos, la lumière
  dans la maison.
- **J1** pose le **Cœur du Visiteur** près d'une autre maison, le branche et l'allume : J2 voit l'orbe, la maison
  s'allume, le Cœur reste plein (Infos).
- [ ] ✅ / ❌ : ……

### Étape 9 — Le saut en parachute vu par l'autre (6 min)

- **J1** porte le parachute (clic droit > Porter) et enlève l'invincibilité : `/godmod "J1" -false`.
- **J1** : `/teleportto 12633,1976,9` (toit du parking à étages de Louisville). **J2** : `/teleportto 12633,1976,0`,
  puis il sort dans la rue et lève les yeux vers le toit.
- **J1** s'approche de la rambarde et **maintient E** une demi-seconde : il enjambe et tombe, la voile s'ouvre
  (« Voile ouverte ! »), il se dirige avec les touches de déplacement, se pose.
- **On doit voir** chez J2 : J1 en l'air sous sa voile, bras tendus vers elle, qui descend doucement (pas de saut, pas de
  disparition), le son de l'ouverture et du vent, l'atterrissage. Chez J1 : **aucune blessure** ; dans l'inventaire,
  « Parachute à replier ».
- [ ] ✅ / ❌ : ……

### Étape 10 — Le joueur qui revient (2 min, si le temps)

- **J2** quitte la partie (Échap > Quitter) et revient.
- **On doit voir** : il a toujours son Rayon et sa Lame ; à la caisse K-7, rien de plus ; la balise ramassée reste
  muette ; le Cœur et le générateur sont toujours là.
- Avant d'arrêter : `/save`, puis l'hôte quitte.
- [ ] ✅ / ❌ : ……

---

## 4. Les journaux à m'envoyer

### 4.1 Où ils sont

| Qui | Façon A (Héberger) | Façon B (2 jeux sur ce Mac) | Serveur dédié |
|---|---|---|---|
| Serveur | `~/Zomboid/coop-console.txt` | `~/ZomboidA/coop-console.txt` | `~/Zomboid/server-console.txt` |
| Joueur 1 (toi) | `~/Zomboid/console.txt` | `~/ZomboidA/console.txt` | `~/Zomboid/console.txt` |
| Joueur 2 | chez l'ami : `~/Zomboid/console.txt` (Mac) ou `C:\Users\<son nom>\Zomboid\console.txt` (Windows ⏳) | `~/ZomboidB/console.txt` | chez lui, pareil |
| Réglages utilisés | `~/Zomboid/Server/servertest.ini` et `servertest_SandboxVars.lua` | dans `~/ZomboidA/Server/` | `~/Zomboid/Server/` |

Ces fichiers sont **réécrits à chaque lancement** ; les anciens partent dans `~/Zomboid/Logs/logs_<date>/` ⏳.
Copie-les **juste après l'essai**, avant de relancer le jeu (façon A) :

```sh
mkdir -p ~/Desktop/journaux_mp
cp ~/Zomboid/console.txt ~/Desktop/journaux_mp/joueur1_console.txt
cp ~/Zomboid/coop-console.txt ~/Desktop/journaux_mp/serveur_coop-console.txt
cp ~/Zomboid/Server/servertest.ini ~/Zomboid/Server/servertest_SandboxVars.lua ~/Desktop/journaux_mp/
```

Ton ami t'envoie son `console.txt`. Ajoute tes notes (✅ / ❌ de chaque étape) et les captures d'écran. Le fichier
`servertest.ini` peut contenir des mots de passe : regarde-le avant de le partager ailleurs qu'ici.

### 4.2 Les lignes qui m'intéressent

Toutes les lignes des mods :

```sh
grep -n -E "\[(KnoxVisitor|RetroRayGun|PlasmaSaber|RayGenerator|KnoxParachute)\]" ~/Zomboid/coop-console.txt
```

Les erreurs (dans les 3 fichiers) :

```sh
grep -n -i -E "error|exception|stack trace|attempted index" ~/Zomboid/coop-console.txt | head -50
```

| Ligne | Fichier | Ce qu'elle dit |
|---|---|---|
| `[KnoxVisitor] site: chosen spot X at x,y` | serveur | l'endroit du site (premier lancement seulement) |
| `[KnoxVisitor] site: plan X size L: … squares, … zombies` | serveur | le site prévu (à chaque lancement) |
| `[KnoxVisitor] site: visitor ray for user:…`, `visitor blade for user:…`, `visitor core for world` | serveur | objets donnés à la caisse K-7 |
| `[KnoxVisitor] site: convoy: tractor at x,y and trailer at x,y heading …, hitched` | serveur | le convoi posé et attelé |
| `[KnoxVisitor] site: debug command refused for …` | serveur | commande [KV debug] refusée (rôle admin manquant) |
| `[KnoxVisitor] pilot: pilot at x,y` puis `pilot down: parachute in his inventory` | serveur | le pilote né, puis tué |
| `[KnoxVisitor] beacon: channel 243.0 MHz registered`, `copilot's point …`, `copilot's things at …`, `beacon picked up by …` | serveur | la balise |
| `[KnoxVisitor] dress: …`, `site sweep: … naked …` | serveur | zombies rhabillés ; à chaque minute avec les mêmes nombres = point S-2 de l'audit |
| `[KnoxVisitor] ray: …`, `[KnoxVisitor] blade: …` (avec `isClient=` / `isServer=`) | les deux | tirs et lames, en `-debug` seulement |
| `[KnoxVisitor] convoy drive: …`, `convoy enter: …` | joueur qui conduit | seulement en `-debug` (J2 : seulement s'il est admin, § 1.3 étape 5) |
| `[RetroRayGun] …`, `[PlasmaSaber] …`, `[RayGenerator] cells in: …` | les deux | en `-debug` seulement |
| `[KnoxParachute] open #… by …, N player(s) told`, `land #…` | serveur | le saut, et combien de joueurs ont été prévenus |
| `ERROR`, `STACK TRACE`, `attempted index` | les trois | une erreur Lua : le plus important à m'envoyer |

Envoie-moi les fichiers entiers plutôt que des morceaux : je chercherai moi-même.
