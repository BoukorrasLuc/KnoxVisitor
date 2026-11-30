-- Knox Visitor : la table commune du mod et quelques outils (fichier partagé : serveur, joueurs, solo).
--
-- KnoxVisitor (en local : KV) est la seule table globale du mod. Chaque partie du mod y range la sienne :
--   KV.Ray (le Rayon du Visiteur), KV.Site (le site du crash), KV.Lore (les papiers), KV.Saucer (la soucoupe, autre
--   lot), KV.Blade (la Lame du Visiteur, autre lot).
-- Les fichiers de shared/KnoxVisitor/ se chargent par ordre alphabétique ; chacun commence par
-- « KnoxVisitor = KnoxVisitor or {} » et peut appeler ces outils (KV_Core passe avant KV_Effect, KV_Lore, KV_Ray,
-- KV_Site...). Les fichiers d'autres lots (KV_Blade*, KV_Saucer*) n'en dépendent pas.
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
