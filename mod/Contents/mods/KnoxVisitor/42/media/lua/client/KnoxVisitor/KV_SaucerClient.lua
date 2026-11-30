-- Knox Visitor 0.1 : la soucoupe, côté joueur.
--
-- 1. Menu de debug (clic droit sur le sol), seulement en mode -debug ou pour un administrateur : poser la scène
--    entière (rotation 0, 90, 180 ou 270), le cratère (moitié A + débris), une seule moitié, le camion remorque
--    avec la moitié B (prop « truckV1 », quatre rotations), ou enlever les morceaux autour. Le menu envoie une
--    demande au serveur (sendClientCommand, aussi en solo : SinglePlayerClient -> SinglePlayerServer ->
--    OnClientCommand) ; c'est server/KnoxVisitor/KV_Saucer.lua qui vérifie les droits et pose. Les textes de ce
--    menu sont en anglais, sans traduction : c'est un outil de test.
-- 2. La masse ne casse pas les morceaux de soucoupe ni de props : ISDestroyCursor.canDestroy refuse les objets
--    marqués KV_saucer ou KV_prop (le serveur refuse aussi l'action, voir KV_Saucer.lua).
-- 3. Réponse du serveur à la commande de debug (multijoueur) : le personnage la dit.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local Client = KV.SaucerClient or {}
KV.SaucerClient = Client

local MODULE = "KnoxVisitor"
local COMMAND = "saucerDebug"
local REPLY = "saucerDebugDone"

function Client.canDebug()
    return getDebug() or isAdmin()
end

function Client.send(player, args)
    sendClientCommand(player, MODULE, COMMAND, args)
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

function Client.onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test then return end
    if not Client.canDebug() then return end
    local player = getSpecificPlayer(playerNum)
    if player == nil then return end
    local sq = squareOf(worldobjects)
    local x = sq ~= nil and sq:getX() or math.floor(player:getX())
    local y = sq ~= nil and sq:getY() or math.floor(player:getY())
    local parent = context:addOption("[KV debug] Saucer")
    local sub = ISContextMenu:getNew(context)
    context:addSubMenu(parent, sub)
    for _, rot in ipairs({ 0, 90, 180, 270 }) do
        sub:addOption("Place saucer here, rotation " .. rot, player, Client.send,
            { action = "place", x = x, y = y, rot = rot })
    end
    sub:addOption("Place crater (half A + debris) here", player, Client.send, { action = "crater", x = x, y = y, rot = 0 })
    sub:addOption("Place half A only here", player, Client.send, { action = "half", half = "A", x = x, y = y, rot = 0 })
    sub:addOption("Place half B only here", player, Client.send, { action = "half", half = "B", x = x, y = y, rot = 0 })
    for _, rot in ipairs({ 0, 90, 180, 270 }) do
        sub:addOption("Place army truck with half B here, rotation " .. rot, player, Client.send,
            { action = "prop", name = "truckV1", x = x, y = y, rot = rot })
    end
    sub:addOption("Remove saucer pieces near here", player, Client.send, { action = "clear", x = x, y = y })
end

-- Les morceaux de soucoupe et de props ne se cassent pas à la masse.
function Client.isSaucerPiece(object)
    if object == nil or not object:hasModData() then return false end
    local md = object:getModData()
    return md.KV_saucer ~= nil or md.KV_prop ~= nil
end

function Client.protectFromSledgehammer()
    if ISDestroyCursor == nil or Client.wrappedCanDestroy then return end
    local original = ISDestroyCursor.canDestroy
    ISDestroyCursor.canDestroy = function(self, object)
        if Client.isSaucerPiece(object) then return false end
        return original(self, object)
    end
    Client.wrappedCanDestroy = true
end

function Client.onServerCommand(module, command, args)
    if module ~= MODULE or command ~= REPLY then return end
    local player = getSpecificPlayer(0)
    if player ~= nil and type(args) == "table" and type(args.text) == "string" then player:Say(args.text) end
end

Events.OnFillWorldObjectContextMenu.Add(Client.onFillWorldObjectContextMenu)
Events.OnGameStart.Add(Client.protectFromSledgehammer)
Events.OnServerCommand.Add(Client.onServerCommand)
