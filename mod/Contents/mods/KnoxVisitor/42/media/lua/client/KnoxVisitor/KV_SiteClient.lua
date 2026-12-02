-- Knox Visitor : le site du crash, côté joueur. Repris de Retro Ray Gun 0.3.0 (RRG_SiteClient.lua).
--
-- 1. La marque sur la carte du monde : KnoxVisitor.Site.markMap(joueur, { id, x, y }) pose un symbole et une note
--    traduite (« Zone Juliette ») sur la carte du monde du joueur. API des symboles de la carte du jeu 42.22.2 :
--    UIWorldMap:getAPIv3():getSymbolsAPIv2() (WorldMapSymbolsV2 : addTexture, addUntranslatedText, getSymbolCount,
--    getSymbolByIndex), sur les symboles de MapItem.getSingleton() : ceux de la carte du monde du joueur, que le
--    jeu sauvegarde avec la partie (MapItem.SaveWorldMap). Si la carte est ouverte au moins une fois, on passe par
--    elle (ISWorldMap_instance) ; sinon par une carte cachée, jamais affichée (aucune interface plein écran).
--    Sans carte du monde (option du serveur), le personnage dit une description de l'endroit.
--    La note est posée avec addUntranslatedText : dans le jeu, « untranslated » veut dire « clé de traduction,
--    traduite à l'affichage » (WorldMapTextSymbol.getTranslatedText appelle Translator.getText quand translated
--    est faux), comme les noms de la carte du jeu (media/maps/Muldraugh, KY/worldmap-annotations.lua). Avec
--    addTranslatedText, la carte afficherait la clé IGUI_KV_MapNote telle quelle.
-- 2. La réponse du serveur en multijoueur (commande « siteReveal ») : l'endroit, pour ce joueur seul ; « siteNone »
--    s'il n'y a pas de site dans ce monde (option coupée avant la construction).
-- 3. Le titre et l'icône de la caisse « pièces à conviction K-7 » dans la fenêtre de butin.
-- 4. Multijoueur : la commande « erosionOff » du serveur (une liste de cases du site qu'il vient de construire) coupe
--    l'érosion de ces cases chez ce joueur, s'il les a déjà, comme la commande vanilla « erosion disableForSquare »
--    (media/lua/client/ServerCommands.lua, l. 63-67 ; envoyée par buildRecipeCode.lua, l. 428-431). Un morceau de carte
--    reçu plus tard arrive déjà avec les données du serveur.

require "Definitions/ContainerButtonIcons"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Site = KV.Site or {}
local Site = KV.Site

-- Caisse K-7 : même icône qu'une caisse militaire (titre : IGUI_ContainerTitle_KV_K7 dans IG_UI.json).
if ContainerButtonIcons and ContainerButtonIcons.militarycrate then
    ContainerButtonIcons[Site.K7_TYPE or "KV_K7"] = ContainerButtonIcons.militarycrate
end

local hiddenMapApi = nil

-- L'API des symboles de la carte du monde (WorldMapSymbolsV2), ou nil.
local function symbolsApi()
    if ISWorldMap_instance and ISWorldMap_instance.mapAPI then
        return ISWorldMap_instance.mapAPI:getSymbolsAPIv2()
    end
    if hiddenMapApi == nil then
        if not (UIWorldMap and MapItem) then return nil end
        local ok, api = pcall(function()
            local ui = UIWorldMap.new({}) -- jamais ajoutée à l'écran
            local a = ui:getAPIv3()
            a:setMapItem(MapItem.getSingleton())
            return a
        end)
        if not ok then return nil end
        hiddenMapApi = api
    end
    return hiddenMapApi:getSymbolsAPIv2()
end
Site.symbolsApi = symbolsApi

-- Le symbole du site est-il déjà sur la carte ?
local function hasMarker(api, x, y)
    for i = 0, api:getSymbolCount() - 1 do
        local s = api:getSymbolByIndex(i)
        if s:isTexture() and math.abs(s:getWorldX() - x) < 3 and math.abs(s:getWorldY() - y) < 3 then
            return true
        end
    end
    return false
end

local GREEN = { 0.15, 0.55, 0.2 } -- le vert du rayon, foncé pour se lire sur la carte

function Site.markMap(player, info)
    if not info or not info.x or not info.y then return false end
    local x, y = info.x, info.y
    local scale = (ISMap and ISMap.SCALE) or 0.666
    local api = symbolsApi()
    if api and not hasMarker(api, x, y) then
        local sym = api:addTexture(Site.MAP_SYMBOL, x, y)
        sym:setRGBA(GREEN[1], GREEN[2], GREEN[3], 1.0)
        sym:setAnchor(0.5, 0.5)
        sym:setScale(scale)
        local note = api:addUntranslatedText(Site.MAP_NOTE, "text-note", x, y + 14)
        note:setRGBA(GREEN[1], GREEN[2], GREEN[3], 1.0)
        note:setAnchor(0.5, 0.0)
        note:setScale(scale)
    end
    local mapAllowed = true
    if ISWorldMap and ISWorldMap.IsAllowed then mapAllowed = ISWorldMap.IsAllowed() end
    if player then
        if mapAllowed and api then
            HaloTextHelper.addGoodText(player, getText("IGUI_KV_SiteMarked"))
        else
            player:Say(getText("IGUI_KV_SiteNoMap", getText(Site.descriptionKey(info.id))))
        end
    end
    return true
end

-- Le joueur local qui a cet identifiant réseau (le serveur répond à une connexion, qui peut avoir plusieurs
-- joueurs en écran partagé).
local function localPlayer(onlineID)
    local first = nil
    for i = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(i)
        if p then
            first = first or p
            if onlineID == nil or p:getOnlineID() == onlineID then return p end
        end
    end
    return first
end

-- Pas de site dans ce monde : le personnage le dit.
function Site.sayNoSite(player)
    if player then player:Say(getText("IGUI_KV_SiteNone")) end
end

-- Multijoueur : le serveur vient de mettre le Rayon (ou la Lame) du Visiteur dans l'inventaire de ce joueur, à la
-- caisse K-7 : « Vous trouvez ... dans la caisse K-7 » au-dessus de lui (HaloTextHelper, comme IGUI_KV_SiteMarked).
function Site.sayFound(player, relic)
    local key = Site.FOUND_TEXT and Site.FOUND_TEXT[relic]
    if not player or not key then return false end
    HaloTextHelper.addGoodText(player, getText(key))
    return true
end

-- Coupe l'érosion des cases listées (x1, y1, x2, y2, ...) qui sont chargées chez ce joueur.
function Site.erosionOff(args)
    local list = args and args.list
    if type(list) ~= "table" then return 0 end
    local cell = getCell()
    local n = 0
    for i = 1, #list - 1, 2 do
        local sq = cell:getGridSquare(list[i], list[i + 1], args.z or 0)
        if sq then
            sq:disableErosion()
            n = n + 1
        end
    end
    return n
end

local function onServerCommand(module, command, args)
    if module ~= Site.MODULE or type(args) ~= "table" then return end
    if command == "erosionOff" then
        Site.erosionOff(args)
        return
    end
    if command == "siteNone" then
        Site.sayNoSite(localPlayer(args.onlineID))
        return
    end
    if command == "relicFound" then
        Site.sayFound(localPlayer(args.onlineID), args.relic)
        return
    end
    if command ~= "siteReveal" then return end
    if not args.x or not args.y then return end
    Site.known = { id = args.id, x = args.x, y = args.y, z = args.z or 0 }
    Site.markMap(localPlayer(args.onlineID), Site.known)
end

Events.OnServerCommand.Add(onServerCommand)
