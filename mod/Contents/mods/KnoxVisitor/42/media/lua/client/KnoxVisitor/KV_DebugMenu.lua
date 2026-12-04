-- Knox Visitor : le menu de debug commun (clic droit sur le sol), côté joueur.
--
-- Un seul menu « [KV debug] » pour tout le mod, seulement en mode -debug ou pour un administrateur. Chaque partie du
-- mod y range son sous-menu (KV_SaucerClient.lua : « Saucer » ; KV_VisitorCoreClient.lua : « Visitor's Core ») :
--   KnoxVisitor.DebugMenu.register(nom, ordre, fonction(sousMenu, joueur, x, y, worldobjects))
-- Le menu ne fait que demander : c'est le serveur qui vérifie les droits et agit (sendClientCommand, aussi en solo).
-- Les textes de ce menu sont en anglais, sans traduction : c'est un outil de test.
--
-- Une seule fonction est inscrite à OnFillWorldObjectContextMenu, même si le fichier est relu (debug) : register
-- remplace une entrée du même nom, et la fonction inscrite lit la liste au moment du clic.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local DM = KV.DebugMenu or {}
KV.DebugMenu = DM
DM.TITLE = "[KV debug]"
DM.entries = DM.entries or {}

-- Solo : jeu lancé avec -debug. Serveur (dédié ou « Héberger ») : administrateurs seulement, hôte compris ; un joueur
-- lancé avec -debug sans être admin ne voit pas le menu (0.5.1 : « TEST: sit at the wheel » agissait chez lui).
function DM.canDebug()
    if isClient() then return isAdmin() end
    return getDebug()
end

-- Inscrit (ou remplace) un sous-menu. order : place dans le menu (petit = en haut).
function DM.register(name, order, build)
    for i = #DM.entries, 1, -1 do
        if DM.entries[i].name == name then table.remove(DM.entries, i) end
    end
    table.insert(DM.entries, { name = name, order = order or 50, build = build })
    table.sort(DM.entries, function(a, b)
        if a.order == b.order then return a.name < b.name end
        return a.order < b.order
    end)
end

local function squareOf(worldobjects)
    if type(worldobjects) ~= "table" then return nil end
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        if obj ~= nil then
            local sq = obj:getSquare()
            if sq ~= nil then return sq end
        end
    end
    return nil
end
DM.squareOf = squareOf

function DM.onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test or #DM.entries == 0 or not DM.canDebug() then return end
    local player = getSpecificPlayer(playerNum)
    if player == nil then return end
    local sq = squareOf(worldobjects)
    local x = sq ~= nil and sq:getX() or math.floor(player:getX())
    local y = sq ~= nil and sq:getY() or math.floor(player:getY())
    local root = context:addOption(DM.TITLE, worldobjects, nil)
    local menu = ISContextMenu:getNew(context)
    context:addSubMenu(root, menu)
    for _, e in ipairs(DM.entries) do
        local option = menu:addOption(e.name, worldobjects, nil)
        local sub = ISContextMenu:getNew(menu)
        menu:addSubMenu(option, sub)
        e.build(sub, player, x, y, worldobjects)
    end
end

if not DM.installed then
    DM.installed = true
    Events.OnFillWorldObjectContextMenu.Add(function(...) return DM.onFillWorldObjectContextMenu(...) end)
end
