-- Knox Visitor : le site du crash (« Zone Juliette »), partie commune au serveur et aux joueurs. Repris de Retro
-- Ray Gun 0.3.0 (RRG_Site.lua, « Secteur 7 »).
--
-- Le 4 juillet 1993, jour où l'épidémie commence, une soucoupe tombe dans les bois du comté de Knox, juste à côté d'un
-- poste de l'armée déjà là (pourquoi : mystère), et se casse en deux ; l'armée commence à emporter une moitié, puis
-- l'épidémie emporte le cordon. Il reste un seul site par monde, choisi par le serveur parmi les endroits ci-dessous (lua/server/KnoxVisitor/KV_SiteServer.lua).
--
-- Ce fichier contient :
--   - la liste des endroits (vérifiés dans les fichiers de carte du jeu 42.22.2, voir plus bas) ;
--   - la lecture des options de partie du site (taille S / M / L, zombies) ;
--   - le crochet du butin en plus de la caisse K-7 (KnoxVisitor.Site.addExtraLoot) ;
--   - KnoxVisitor.Site.revealOnMap(joueur) : marque le site sur la carte du monde du joueur (appelée quand on lit le
--     rapport « Zone Juliette ») ; le dessin sur la carte est fait côté joueur (client/KnoxVisitor/KV_SiteClient.lua).
--
-- Kahlua : pas de next(), pas de math.random (ZombRand) ; aucune chaîne non ASCII dans le code (les textes passent
-- par les traductions : IG_UI.json, Sandbox.json).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Site = KV.Site or {}
local Site = KV.Site

Site.MODULE = KV.MODULE or "KnoxVisitor" -- module des commandes réseau (sendClientCommand / sendServerCommand)
Site.MODDATA = "KnoxVisitor_Site"    -- ModData global du serveur : l'endroit tiré, « construit », rayons donnés
Site.K7_TYPE = "KV_K7"               -- type du conteneur de la caisse K-7 (titre : IGUI_ContainerTitle_KV_K7)
Site.MAP_SYMBOL = "Exclamation"      -- symbole de la carte du jeu (media/lua/shared/Definitions/MapSymbolDefinitions.lua)
Site.MAP_NOTE = "IGUI_KV_MapNote"    -- texte traduit posé sous le symbole (« Zone Juliette »)
-- Multijoueur : le Rayon et la Lame vont dans l'inventaire de leur propriétaire quand il arrive à la caisse K-7 ; le
-- serveur lui envoie « relicFound » { relic = id } et son jeu affiche ce message (KV_SiteClient.lua).
Site.FOUND_TEXT = { ray = "IGUI_KV_FoundRay", blade = "IGUI_KV_FoundBlade" }

-- Les endroits possibles. Choisis à la main puis vérifiés case par case dans les fichiers de carte du jeu
-- (media/maps/Muldraugh, KY : .lotpack lus comme IsoLot.load, .lotheader, objects.lua, worldmap-annotations.lua),
-- outil find_sites.py du rapport de la 0.3.0 :
--   - les 29 x 29 cases autour du centre existent à l'étage 0, en plein air : sol naturel (herbe, terre), ni eau,
--     ni route, ni pièce, ni mur, ni clôture, ni meuble, rien aux étages au-dessus ;
--   - aucun bâtiment à moins de 70 cases ; l'étiquette de ville la plus proche à plus de 900 cases ;
--   - zone du jeu au centre : Forest, DeepForest (forêt) ou FarmLand (champ) ; ni ville, ni route, ni ferme, ni
--     camping, ni histoire du jeu sur la zone ; une route à moins de 110 cases (on vient en voiture, puis à pied).
-- desc : clé de traduction de la description (IGUI_KV_SiteDesc_<id>), pour un joueur qui n'a pas de carte.
-- Étude du site v2 (scratchpad crash_v2/site/SI_site.md, analyse_sites.py) : les 9 endroits acceptent les trois tailles
-- (place libre de 33 x 33 à 205 x 205 cases sans bâtiment, eau, route, clôture ni zone du jeu) ; seul D (un étang)
-- déplace son centre en M et L. Centre, entrée et piste de chaque taille : KV_SiteRoutes.lua.
Site.SPOTS = {
    { id = "A", x = 9904,  y = 10672, z = 0 }, -- forêt, sud-ouest de Muldraugh, près d'Inferno Road
    { id = "B", x = 11440, y = 8416,  z = 0 }, -- forêt profonde, sud de West Point, sous Riverside Road
    { id = "C", x = 8656,  y = 8992,  z = 0 }, -- lisière d'un champ, sud-est de Fallas Lake, près de Pony Trot Road
    { id = "D", x = 6832,  y = 7360,  z = 0 }, -- forêt près d'un étang, nord-ouest de Fallas Lake, près de la KY-163
    { id = "E", x = 6400,  y = 11008, z = 0 }, -- forêt profonde, ouest de Rosewood, près de Deer Trail Road
    { id = "F", x = 4864,  y = 5920,  z = 0 }, -- lisière d'un grand champ, ouest de Riverside, près de la KY-163
    { id = "G", x = 2944,  y = 11776, z = 0 }, -- forêt, sud-ouest d'Echo Creek, près d'Echo Creek Road
    { id = "H", x = 10192, y = 14032, z = 0 }, -- forêt profonde, sud de March Ridge, au-dessus de la KY-79
    { id = "I", x = 7648,  y = 10864, z = 0 }, -- champ, nord-ouest de Rosewood, au bout d'un chemin de terre sans nom
}

-- Endroit libre (0.2.0) : un mod de carte qui remplace la cellule d'un endroit (256 x 256 cases) par une ville, un fort
-- ou un magasin y met des bâtiments ; le site s'y construirait en morceaux (docs/mods_de_carte.md). Au début d'un
-- nouveau monde, le serveur écarte donc un endroit s'il y a une pièce de bâtiment à moins de FREE_ROOM_R cases de son
-- centre (le camp de taille L va de -25 à +29 cases autour du centre). La carte vanilla n'en a aucune : les 9 endroits
-- ont été choisis sans bâtiment à moins de 70 cases (vérifié par dev/cartes/verif_endroits.py, qui relit ces réglages).
-- Données : IsoMetaGrid.countRoomsIntersecting(x, y, w, h) (Umbrella IsoMetaGrid.lua:44), qui lit les pièces de
-- toutes les cellules de la carte, chargées par le jeu au début de la partie (IsoMetaGrid.CreateStep1 lance la
-- lecture des .lotheader des dossiers de carte actifs, mods compris, et CreateStep2 l'attend : IsoWorld.init
-- @2076 et @3089), donc AVANT l'événement OnLoadedMapZones (@3251) mais APRÈS OnInitGlobalModData (@2863) : le
-- choix se fait à OnLoadedMapZones (KV_SiteServer.lua, S.onMapReady).
Site.FREE_ROOM_R = 60

-- nil si l'endroit paraît libre, sinon une raison courte pour le journal. grid : getWorld():getMetaGrid() ; sans
-- grille ou si la lecture échoue, on ne sait pas : nil (l'endroit n'est pas écarté).
function Site.spotProblem(spot, grid)
    if grid == nil or spot == nil then return nil end
    local r = Site.FREE_ROOM_R
    local ok, n = pcall(function()
        return grid:countRoomsIntersecting(spot.x - r, spot.y - r, 2 * r + 1, 2 * r + 1)
    end)
    n = ok and tonumber(n) or nil
    if n and n > 0 then return tostring(n) .. " building room(s) within " .. tostring(r) .. " squares" end
    return nil
end

function Site.spotById(id)
    for _, s in ipairs(Site.SPOTS) do
        if s.id == id then return s end
    end
    return nil
end

function Site.descriptionKey(id)
    return "IGUI_KV_SiteDesc_" .. tostring(id)
end

---------------------------------------------------------------------------------------------------
-- Options de partie (page « Knox Visitor »). KV.sandbox est défini dans KV_Core.lua ; ce fichier passe après
-- (ordre alphabétique : KV_Core avant KV_Site), mais on garde une lecture de secours.
local function sandbox(name, default)
    if KV.sandbox then return KV.sandbox(name, default) end
    local vars = SandboxVars and SandboxVars.KnoxVisitor
    if vars and vars[name] ~= nil then return vars[name] end
    return default
end

-- Site activé (par défaut : oui).
function Site.enabled()
    return sandbox("SiteEnabled", true) == true
end

-- Taille du site (option à choix : 1 = S « le cordon » 27 x 27, 2 = M « le camp de crise » 37 x 37,
-- 3 = L « le camp de campagne » 51 x 51 ; L par défaut).
Site.SIZES = { "S", "M", "L" }
function Site.size()
    local i = math.floor(tonumber(sandbox("SiteSize", 3)) or 3)
    return Site.SIZES[i] or "L"
end

-- Zombies du site : -1 (par défaut) = selon la taille (S 40, M 80, L 120) ; sinon 0 à 300. Le butin doit se mériter.
Site.DEFAULT_ZOMBIES = { S = 40, M = 80, L = 120 }
Site.MAX_ZOMBIES = 300
function Site.zombieCount(size)
    local n = math.floor(tonumber(sandbox("SiteZombies", -1)) or -1)
    if n < 0 then return Site.DEFAULT_ZOMBIES[size or Site.size()] or 120 end
    if n > Site.MAX_ZOMBIES then n = Site.MAX_ZOMBIES end
    return n
end

-- Zombies du poste d'écoute de l'armée, à côté du site L (option PostZombies : 0 à 100, 60 par défaut).
Site.DEFAULT_POST_ZOMBIES = 60
Site.MAX_POST_ZOMBIES = 100
function Site.postZombieCount()
    local n = math.floor(tonumber(sandbox("PostZombies", Site.DEFAULT_POST_ZOMBIES)) or Site.DEFAULT_POST_ZOMBIES)
    if n < 0 then n = 0 end
    if n > Site.MAX_POST_ZOMBIES then n = Site.MAX_POST_ZOMBIES end
    return n
end

---------------------------------------------------------------------------------------------------
-- Butin en plus de la caisse K-7. Un autre fichier (de ce mod ou d'un autre mod, côté serveur) peut ajouter ce qu'il
-- veut dans la caisse au moment où elle est posée :
--   KnoxVisitor.Site.addExtraLoot(function(container, info) container:AddItem("Module.Objet") end)
-- info = { spot, size, x, y, z } ; la fonction tourne sur le serveur (et en solo), avant que la caisse soit envoyée
-- aux joueurs ; une erreur dedans est notée dans le journal sans gêner la caisse. (Le Coeur du Visiteur, lui, est donné
-- par le site lui-même, un par monde : KV_SiteServer.lua, S.RELICS.)
Site.EXTRA_LOOT = Site.EXTRA_LOOT or {}
function Site.addExtraLoot(fn)
    if type(fn) ~= "function" then return false end
    table.insert(Site.EXTRA_LOOT, fn)
    return true
end

---------------------------------------------------------------------------------------------------
-- Marquer le site sur la carte du monde d'un joueur.
--
-- À appeler avec l'IsoPlayer qui a lu le rapport. Marche partout :
--   - solo : le code du serveur tourne dans le même jeu ; on lit l'endroit et on marque la carte tout de suite ;
--   - joueur en multijoueur : il ne connaît pas l'endroit ; il le demande au serveur (commande « siteReveal »),
--     qui répond à lui seul ; la carte est marquée à la réponse (KV_SiteClient.lua) ;
--   - serveur multijoueur (par exemple depuis la fin d'une action) : il envoie l'endroit à ce joueur.
-- Retourne vrai si la marque est posée ou demandée ; faux s'il n'y a pas de site (le personnage le dit) ou si rien
-- n'est possible.
function Site.revealOnMap(player)
    if player == nil then return false end
    if isServer() then
        if Site.server and Site.server.sendReveal then
            return Site.server.sendReveal(player)
        end
        return false
    end
    if isClient() then
        if Site.known and Site.markMap then
            return Site.markMap(player, Site.known)
        end
        sendClientCommand(player, Site.MODULE, "siteReveal", {})
        return true
    end
    -- solo
    if not (Site.server and Site.server.info) then return false end
    local info = Site.server.info()
    if not info then
        if Site.sayNoSite then Site.sayNoSite(player) end
        return false
    end
    if not Site.markMap then return false end
    return Site.markMap(player, info)
end
