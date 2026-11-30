-- Knox Visitor 0.1 (lot « coeur ») : ce que voit le joueur du Coeur du Visiteur (joueurs et solo ; affichage seulement).
--
--   - Fenêtre d'infos du générateur : le jeu (Java, ISWorldObjectContextMenuLogic.doGeneratorMenu) appelle les
--     fonctions Lua ISGeneratorInfoWindow.getRichText et ISGeneratorInfoWindow:setObject par leur nom. Pour un coeur :
--     nom « Coeur du Visiteur », « Énergie : sans fin », pas d'essence, pas d'avertissement de fumées.
--   - Pas d'option « Ajouter du carburant » : le jeu appelle ISWorldObjectContextMenu.onAddFuelGenerator, qui crée
--     elle-même l'option ; pour un coeur elle ne fait rien.
--   - Le bourdonnement doux vient du jeu (propriété GeneratorSound de la tuile, lua/shared/KnoxVisitor/KV_VisitorCore.lua).
--   - Menu de debug (clic droit, -debug ou administrateur) : un coeur dans l'inventaire, entretien immédiat. Le
--     serveur vérifie et exécute (server/KnoxVisitor/KV_VisitorCoreServer.lua).
--   - Le curseur de la masse ne propose pas un coeur.
-- Quand l'option de partie CoreEnabled est désactivée, le coeur est un générateur discret : tout redevient vanilla.

require "KnoxVisitor/KV_VisitorCore"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
local Core = KV.Core

local Client = Core.Client or {}
Core.Client = Client

local function endless(obj)
    return Core.enabled() and Core.isCore(obj)
end

function Client.richText(object, displayStats)
    if not displayStats then
        return " <INDENT:10> <RGB:0.55,1,0.6> " .. getText("IGUI_KV_CoreEndless")
    end
    local text = " <RGB:0.55,1,0.6> " .. getText("IGUI_KV_CoreEndless") .. " <RGB:1,1,1> <LINE> "
        .. getText("IGUI_KV_CoreNoFumes") .. " <LINE> "
    if object:isActivated() then
        text = text .. " <LINE> " .. getText("IGUI_PowerConsumption") .. ": <LINE> <INDENT:10> "
        local items = object:getItemsPowered()
        for i = 0, items:size() - 1 do
            text = text .. "   " .. items:get(i) .. " <LINE> "
        end
    end
    return text
end

function Client.wrapInfoWindow()
    if ISGeneratorInfoWindow == nil or Client.wrappedInfo then return end
    local getRichText = ISGeneratorInfoWindow.getRichText
    ISGeneratorInfoWindow.getRichText = function(object, displayStats)
        if endless(object) then return Client.richText(object, displayStats) end
        return getRichText(object, displayStats)
    end
    local setObject = ISGeneratorInfoWindow.setObject
    ISGeneratorInfoWindow.setObject = function(self, object)
        setObject(self, object)
        if Core.isCore(object) then self.panel:setName(getText("IGUI_KV_CoreName")) end
    end
    Client.wrappedInfo = true
end

function Client.wrapAddFuel()
    if ISWorldObjectContextMenu == nil or Client.wrappedFuel then return end
    local original = ISWorldObjectContextMenu.onAddFuelGenerator
    ISWorldObjectContextMenu.onAddFuelGenerator = function(worldobjects, petrolCan, generator, player, context)
        if endless(generator) then return end
        return original(worldobjects, petrolCan, generator, player, context)
    end
    Client.wrappedFuel = true
end

function Client.protectFromSledgehammer()
    if ISDestroyCursor == nil or Client.wrappedDestroy then return end
    local original = ISDestroyCursor.canDestroy
    ISDestroyCursor.canDestroy = function(self, object)
        if Core.isCore(object) then return false end
        return original(self, object)
    end
    Client.wrappedDestroy = true
end

---------------------------------------------------------------------------------------------------
-- Debug

local function debugMenuAllowed()
    return getDebug() or isAdmin()
end

function Client.sendDebug(player, action)
    sendClientCommand(player, Core.MODULE, "coreDebug", { action = action })
end

function Client.onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test or not debugMenuAllowed() then return end
    local player = getSpecificPlayer(playerNum)
    if player == nil then return end
    local root = context:addOption("[KV debug] Visitor's Core", worldobjects, nil)
    local sub = ISContextMenu:getNew(context)
    context:addSubMenu(root, sub)
    sub:addOption("Spawn a Visitor's Core in my inventory", player, Client.sendDebug, "spawn")
    sub:addOption("Service loaded cores now", player, Client.sendDebug, "service")
end

function Client.onServerCommand(module, command, args)
    if module ~= Core.MODULE or command ~= "coreDebugDone" then return end
    local player = getSpecificPlayer(0)
    if player ~= nil and type(args) == "table" and args.text then player:Say(args.text) end
end

function Client.onGameStart()
    Client.wrapInfoWindow()
    Client.wrapAddFuel()
    Client.protectFromSledgehammer()
end

Events.OnGameStart.Add(Client.onGameStart)
Events.OnFillWorldObjectContextMenu.Add(Client.onFillWorldObjectContextMenu)
Events.OnServerCommand.Add(Client.onServerCommand)
