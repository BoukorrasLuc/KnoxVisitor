# Knox Visitor : multijoueur

[← Index de docs](README.md) · [README du mod](../README.fr.md) · [English README](../README.md)

L'ancienne section « Multijoueur » du README en entier : qui exécute quoi, ce que règle l'administrateur, comment
tester à plusieurs, l'état des tests. Le README garde la version courte. Le dossier [multijoueur/](multijoueur/)
contient les documents de l'essai à deux :

| Fichier | Contenu |
|---|---|
| [multijoueur/test_multijoueur.md](multijoueur/test_multijoueur.md) | le plan pas à pas de l'essai à deux joueurs des 5 mods de la série, seul (deux jeux sur ce Mac) ou avec un ami : mise en place, réglages, étapes, journaux |
| [multijoueur/deux_jeux.sh](multijoueur/deux_jeux.sh) | le script de l'essai seul : prépare `~/ZomboidA` et `~/ZomboidB`, lance les deux jeux sans Steam, copie les journaux |
| [multijoueur/hebergement.md](multijoueur/hebergement.md) | héberger, rejoindre, serveur dédié, deux instances sur un Mac (jeu 42.22.2) |
| [multijoueur/audit_04-12-2026.md](multijoueur/audit_04-12-2026.md) | l'audit du code multijoueur des 5 mods (2026-12-04) ; ses points M-1 et M-3 sont corrigés en 0.5.1 |

## Ce qui est partagé

**Un seul crash pour tout le serveur**, partagé par tous les joueurs : même endroit, même soucoupe, mêmes zombies,
même caisse K-7. Chaque compte reçoit quand même **son** Rayon et **sa** Lame (directement dans son inventaire, en
arrivant à la caisse), et il n'y a qu'**un Cœur par monde**, dans la caisse. Chaque lecteur du rapport a la marque sur
sa propre carte. La guérite et le mirador, étages, escaliers et toits compris, sont posés par le
serveur : un joueur qui arrive plus tard les voit en entier.

**Essayer à deux** : le plan pas à pas des 5 mods de la série (mise en place, réglages, étapes, journaux) est dans
[docs/multijoueur/test_multijoueur.md](multijoueur/test_multijoueur.md) ; l'audit du code du 2026-12-04 dans
[docs/multijoueur/audit_04-12-2026.md](multijoueur/audit_04-12-2026.md). ⏳ Pas encore fait.

## Qui exécute quoi

| Quoi | Qui l'exécute |
|---|---|
| Endroit, construction du site, sols, clôtures et panneaux, toits de la baraque et de la guérite, mirador (étages et escaliers), zombies, soucoupe, camion, véhicules, barrage de police (0.4.0) | le **serveur**, qui envoie tout aux joueurs |
| Convoi : pose, état de départ, **attelage** | le **serveur** ; l'attelage part chez tous les joueurs connectés, et un joueur qui arrive plus tard le reçoit à sa connexion (`VehicleTowingState`, prouvé dans le jar : [docs/convoi.md](convoi.md#multijoueur)) |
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

Crépitement d'un zombie tué au Rayon : chaque joueur, pour lui seul, depuis la 0.5.1 (`getFreeEmitter` +
`playSoundImpl` ; avant, le jeu le relayait et on l'entendait deux fois à deux).

## Pour l'administrateur

- `Mods=KnoxVisitor` dans `Zomboid/Server/<nom du serveur>.ini` (et `WorkshopItems=` une fois le mod publié) ;
  options de partie dans les SandboxVars du serveur, page « Knox Visitor ».
- Anti-triche : rien à régler (le mod ne déplace ni ne téléporte personne).
- **Conseillé : `SaveWorldEveryMinutes` au-dessus de 0** (0 par défaut, vérifié : `ServerOptions`, 42.22.2). Sinon,
  après un plantage du serveur, le retour du Cœur après un incendie peut être perdu (voir [Limites connues](technique.md#limites-connues)).
- Le menu « [KV debug] » demande les droits d'administrateur, même sur un serveur lancé en `-debug`.

## Tester à plusieurs

**Tester à plusieurs** : « Héberger » depuis le menu (vrai serveur ; l'hôte est administrateur et l'anti-triche est
coupé), puis un **deuxième ordinateur** qui rejoint la partie (copier `mod/Contents/mods/KnoxVisitor` dans son
`Zomboid/mods/`). Seul : deux jeux sur ce Mac, sans Steam, avec
[multijoueur/deux_jeux.sh](multijoueur/deux_jeux.sh) (plan, § 1.2). Suivre les
étapes 28 à 33 de « À essayer en jeu » dans le [CHANGELOG](../CHANGELOG.md) et lire le `console.txt` de chaque
ordinateur.

Le plan complet : [multijoueur/test_multijoueur.md](multijoueur/test_multijoueur.md).

## État des tests

**État** (0.5.1) : ⏳ jamais essayé à plusieurs en jeu ; en solo, la 0.5.1 a été essayée le 2026-12-04
(site, convoi, caisse K-7, balise : voir le [CHANGELOG](../CHANGELOG.md)). Hors jeu, le banc `dev/test_site.lua` simule un serveur
et 2 joueurs (site L entier, convoi attelé vu par les deux joueurs et par un 3e qui se connecte après, caisse K-7,
objets dans l'inventaire de leur propriétaire, toit de la baraque, guérite et mirador vus par les joueurs connectés et
par un joueur arrivé après la construction ; 0.4.0 : le barrage de police, ses véhicules et ses zombies, vus par un
joueur connecté et par un joueur arrivé plus tard). ⏳ Après un redémarrage du serveur, l'attelage devrait revenir tout seul
(`tryReconnectToTowedVehicle`) : à confirmer.

Corrigé en 0.5.1 après l'audit (voir le [CHANGELOG](../CHANGELOG.md)) : le crépitement en double ; le menu [KV debug]
caché à un joueur `-debug` qui n'est pas administrateur ; les refus (décharger le Rayon, la masse sur le Cœur ou la
soucoupe) refaits par le serveur dans `serverStart`, `animEvent` et `complete`.
