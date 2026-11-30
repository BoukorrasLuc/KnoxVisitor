-- Knox Visitor : la table commune du mod et quelques outils (fichier partagé : serveur, joueurs, solo).
--
-- KnoxVisitor (en local : KV) est la seule table globale du mod. Chaque partie du mod y range la sienne :
--   KV.Ray (le Rayon du Visiteur), KV.Site (le site du crash), KV.Lore (les papiers), KV.Blade (la Lame du Visiteur,
--   KV_Blade*.lua), KV.Saucer et KV.Props (la soucoupe et le camion du poste, server/KV_Saucer.lua, KV_Props.lua :
--   serveur seulement), KV.Core (le Coeur du Visiteur, KV_VisitorCore*.lua ; ce fichier-ci, KV_Core.lua, n'est que la
--   table commune), KV.DebugMenu (le menu [KV debug], client/KV_DebugMenu.lua).
-- Ordre de chargement du jeu : shared/ puis client/ puis server/ (serveur dédié : shared/ puis server/ ; en
-- multijoueur, les fichiers de server/ tournent aussi chez les joueurs et s'y arrêtent tout de suite), et par ordre
-- alphabétique dans chaque dossier. Un fichier n'appelle la table d'un autre qu'au moment où elle sert (événement,
-- commande), jamais au chargement, sauf par require (banc : dev/test_site.lua charge aussi dans l'ordre inverse).
-- Chacun commence par « KnoxVisitor = KnoxVisitor or {} ».
--
-- Kahlua (le Lua du jeu) : pas de next(), pas de goto, pas de math.random (ZombRand) ; aucune chaîne non ASCII dans
-- le code (le jeu l'affiche « ? ») : les textes passent par les traductions (Translate/FR, Translate/EN).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

KV.MODULE = "KnoxVisitor"   -- module des commandes réseau (sendClientCommand / sendServerCommand) et des scripts

-- Lit une option de partie (page « Knox Visitor » : SandboxVars.KnoxVisitor.<Nom>), avec une valeur par défaut.
-- Une partie qui ne connaît pas encore l'option prend la valeur par défaut.
function KV.sandbox(name, default)
    local vars = SandboxVars and SandboxVars.KnoxVisitor
    if vars and vars[name] ~= nil then return vars[name] end
    return default
end

-- Lignes du mod dans ~/Zomboid/console.txt (et dans le journal du serveur).
function KV.log(part, msg)
    print("[KnoxVisitor] " .. tostring(part) .. ": " .. tostring(msg))
end

-- Petit hasard reproductible (même résultat pour les mêmes nombres, de tous les côtés et à chaque partie) : sert au
-- dessin du site, qui doit être le même à chaque chargement. Pas de math.random en Kahlua.
function KV.hash(a, b, salt)
    local h = ((a or 0) * 73856093 + (b or 0) * 19349663 + (salt or 0) * 83492791) % 1000003
    if h < 0 then h = h + 1000003 end
    return h
end
