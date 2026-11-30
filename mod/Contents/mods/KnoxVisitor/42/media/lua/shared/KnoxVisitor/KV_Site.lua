-- Knox Visitor : le site du crash (« Zone Juliette »), partie commune au serveur et aux joueurs. Repris de Retro
-- Ray Gun 0.3.0 (RRG_Site.lua, « Secteur 7 »).
--
-- Dans la nuit du 7 au 8 juillet 1993, une soucoupe est abattue au-dessus des bois du comté de Knox ; l'armée boucle
-- la Zone Juliette, monte des tentes et commence à emporter l'épave, puis l'épidémie emporte le cordon. Il reste un
-- seul site par monde, tiré par le serveur parmi les endroits ci-dessous (lua/server/KnoxVisitor/KV_SiteServer.lua).
--
-- Ce fichier contient :
--   - la liste des endroits (vérifiés dans les fichiers de carte du jeu 42.22.2, voir plus bas) ;
--   - la lecture des options de partie du site ;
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
Site.R = 14                          -- demi-côté de la zone de la scène (29 x 29 cases autour du centre)
Site.K7_TYPE = "KV_K7"               -- type du conteneur de la caisse K-7 (titre : IGUI_ContainerTitle_KV_K7)
Site.MAP_SYMBOL = "Exclamation"      -- symbole de la carte du jeu (media/lua/shared/Definitions/MapSymbolDefinitions.lua)
Site.MAP_NOTE = "IGUI_KV_MapNote"    -- texte traduit posé sous le symbole (« Zone Juliette »)

-- Les endroits possibles. Choisis à la main puis vérifiés case par case dans les fichiers de carte du jeu
-- (media/maps/Muldraugh, KY : .lotpack lus comme IsoLot.load, .lotheader, objects.lua, worldmap-annotations.lua),
-- outil find_sites.py du rapport de la 0.3.0 :
--   - les 29 x 29 cases autour du centre existent à l'étage 0, en plein air : sol naturel (herbe, terre), ni eau,
--     ni route, ni pièce, ni mur, ni clôture, ni meuble, rien aux étages au-dessus ;
--   - aucun bâtiment à moins de 70 cases ; l'étiquette de ville la plus proche à plus de 900 cases ;
--   - zone du jeu au centre : Forest, DeepForest (forêt) ou FarmLand (champ) ; ni ville, ni route, ni ferme, ni
--     camping, ni histoire du jeu sur la zone ; une route à moins de 110 cases (on vient en voiture, puis à pied).
-- desc : clé de traduction de la description (IGUI_KV_SiteDesc_<id>), pour un joueur qui n'a pas de carte.
Site.SPOTS = {
    { id = "A", x = 9904,  y = 10672, z = 0 }, -- forêt, sud-ouest de Muldraugh, près d'Inferno Road
    { id = "B", x = 11440, y = 8416,  z = 0 }, -- forêt profonde, sud de West Point, sous Riverside Road
    { id = "C", x = 8656,  y = 8992,  z = 0 }, -- lisière d'un champ, sud-est de Fallas Lake, près de Pony Trot Road
    { id = "D", x = 6832,  y = 7360,  z = 0 }, -- forêt près d'un étang, nord-ouest de Fallas Lake, près de la KY-163
    { id = "E", x = 6400,  y = 11008, z = 0 }, -- forêt profonde, ouest de Rosewood, près de Deer Trail Road
    { id = "F", x = 4864,  y = 5920,  z = 0 }, -- lisière d'un grand champ, ouest de Riverside, près de la KY-163
    { id = "G", x = 2944,  y = 11776, z = 0 }, -- forêt, sud-ouest d'Echo Creek, près d'Echo Creek Road
    { id = "H", x = 10192, y = 14032, z = 0 }, -- forêt profonde, sud de March Ridge, au-dessus de la KY-79
    { id = "I", x = 7648,  y = 10864, z = 0 }, -- champ, nord-ouest de Rosewood, près de Pigeon Road
}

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

-- Nombre de zombies en tenue créés à la construction (0 à 60, par défaut 18).
function Site.zombieCount()
    local n = math.floor(tonumber(sandbox("SiteZombies", 18)) or 18)
    if n < 0 then n = 0 end
    if n > 60 then n = 60 end
    return n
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
