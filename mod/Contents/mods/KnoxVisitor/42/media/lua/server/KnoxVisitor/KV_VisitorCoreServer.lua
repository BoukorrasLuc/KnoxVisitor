-- Knox Visitor 0.1 (lot « coeur ») : le serveur garde le Coeur du Visiteur plein, neuf et sans fumées (serveur et solo).
--
-- En multijoueur, les fichiers de server/ tournent aussi chez les joueurs : ce fichier s'arrête tout de suite chez
-- eux. Le serveur décide de tout ; les joueurs ne font qu'afficher.
--
-- Ce que fait le jeu (42.22.2, détails dans docs/coeur.md) :
--   - IsoGenerator.update (serveur ou solo) brûle chaque heure (0,02 + appareils) x GeneratorFuelConsumption litres,
--     use l'état, et rend le bâtiment toxique (setToxic) s'il est allumé à l'intérieur ; une longue absence est
--     rattrapée d'un coup et peut le vider et l'éteindre ;
--   - setFuel, setCondition, setActivated, setToxic envoient chacun un paquet : on ne les appelle que si la valeur
--     change ; setTotalPowerUsing ne fait que changer le champ (pas de paquet) ;
--   - les coeurs chargés sont dans getCell():getProcessIsoObjects() (IsoGenerator.addToWorld) ;
--   - OnObjectAboutToBeRemoved est lancé avant qu'un objet du monde soit enlevé (IsoGridSquare.RemoveTileObject en
--     solo, RemoveItemFromSquarePacket.removeItemFromMap sur un serveur), feu compris (IsoGridSquare.BurnWalls).
--
-- Toutes les 10 minutes de jeu, pour chaque coeur chargé :
--   1. chien de garde : s'il était allumé (KV_on) et que le jeu l'a éteint vide ou cassé, il est rallumé ;
--      s'il est éteint avec de l'énergie, c'est le joueur : KV_on est effacé ;
--   2. charge comptée à 0 (setTotalPowerUsing) : le calcul par heure ne brûle plus rien ;
--   3. plein (10 L) et état 100, seulement si besoin.
-- Chaque minute de jeu : fumées effacées (setToxic(false)) d'un bâtiment toxique où un coeur est allumé, sauf si un
-- vrai générateur à essence y tourne aussi.
-- Feu : le coeur ne brûle pas. Si le jeu l'enlève (feu, ou toute autre cause que le ramassage), le serveur le note
-- dans le ModData global « KnoxVisitor_Core » et le repose sur sa case une fois le feu éteint, débranché et éteint.

if isClient() then return end

require "KnoxVisitor/KV_VisitorCore"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
local Core = KV.Core

Core.GLOBAL = "KnoxVisitor_Core"
Core.FUEL_EPS = 0.0001
Core.DEBUG_COMMAND = "coreDebug"
Core.DEBUG_REPLY = "coreDebugDone"

local log = Core.log

local function globalData()
    return ModData.getOrCreate(Core.GLOBAL)
end

-- Les coeurs chargés (serveur : autour de tous les joueurs ; solo : autour du joueur).
function Core.loadedCores()
    local out = {}
    local list = getCell():getProcessIsoObjects()
    for i = 0, list:size() - 1 do
        local o = list:get(i)
        if Core.isCore(o) and o:getSquare() ~= nil then out[#out + 1] = o end
    end
    return out
end

-- Entretien d'un coeur. Retourne le nombre d'appels qui envoient un paquet.
function Core.service(gen)
    local md = gen:getModData()
    local sent = 0
    local fuel, cond = gen:getFuel(), gen:getCondition()
    local restart = false
    if gen:isActivated() then
        if md.KV_on ~= true then md.KV_on = true end
    elseif md.KV_on == true then
        if (fuel <= Core.FUEL_EPS or cond <= 0) and gen:isConnected() then
            restart = true
        else
            md.KV_on = nil
        end
    end
    if gen:getTotalPowerUsing() > 0 then gen:setTotalPowerUsing(0) end
    if fuel < Core.MAX_FUEL - Core.FUEL_EPS then
        gen:setFuel(Core.MAX_FUEL)
        sent = sent + 1
    end
    if cond < 100 then
        gen:setCondition(100)
        sent = sent + 1
    end
    if restart then
        gen:setActivated(true)
        sent = sent + 1
        local sq = gen:getSquare()
        log(string.format("restarted at %d,%d,%d", sq:getX(), sq:getY(), sq:getZ()))
    end
    return sent
end

function Core.everyTenMinutes()
    Core.restorePending()
    if not Core.enabled() then return end
    local cores = Core.loadedCores()
    for i = 1, #cores do Core.service(cores[i]) end
end

---------------------------------------------------------------------------------------------------
-- Fumées

-- Un vrai générateur (pas un coeur) allumé à l'intérieur de ce bâtiment ?
function Core.otherFumes(building)
    local list = getCell():getProcessIsoObjects()
    for i = 0, list:size() - 1 do
        local o = list:get(i)
        if instanceof(o, "IsoGenerator") and not Core.isCore(o) and o:isActivated() then
            local sq = o:getSquare()
            if sq ~= nil and sq:getBuilding() == building and not sq:getProperties():has(IsoFlagType.exterior) then return true end
        end
    end
    return false
end

-- Retourne le nombre de bâtiments rendus sains.
function Core.clearFumes()
    if not Core.enabled() then return 0 end
    local cores = Core.loadedCores()
    local seen, n = {}, 0
    for i = 1, #cores do
        local gen = cores[i]
        local sq = gen:getSquare()
        local b = sq:getBuilding()
        if gen:isActivated() and b ~= nil and not seen[b] then
            seen[b] = true
            if b:isToxic() and not Core.otherFumes(b) then
                b:setToxic(false)
                n = n + 1
            end
        end
    end
    return n
end

---------------------------------------------------------------------------------------------------
-- Ramassage, feu, masse

-- Le ramassage (action du jeu ISTakeGenerator, exécutée par le serveur) marque le coeur : son retrait n'est pas une
-- destruction.
function Core.wrapTakeGenerator()
    if ISTakeGenerator == nil or Core.wrappedTake then return end
    local original = ISTakeGenerator.complete
    ISTakeGenerator.complete = function(self)
        local gen = self.generator
        local mine = Core.isCore(gen)
        if mine then gen:getModData().KV_taking = true end
        local r = original(self)
        if mine and gen:getObjectIndex() ~= -1 then gen:getModData().KV_taking = nil end
        return r
    end
    Core.wrappedTake = true
end

function Core.onObjectAboutToBeRemoved(obj)
    if not Core.isCore(obj) then return end
    if obj:getModData().KV_taking then return end
    local sq = obj:getSquare()
    if sq == nil then return end
    local g = globalData()
    if g.pending == nil then g.pending = {} end
    table.insert(g.pending, { x = sq:getX(), y = sq:getY(), z = sq:getZ() })
    log(string.format("core removed at %d,%d,%d (fire?): it will come back", sq:getX(), sq:getY(), sq:getZ()))
end

local function burning(sq)
    local objs = sq:getObjects()
    for i = 0, objs:size() - 1 do
        if instanceof(objs:get(i), "IsoFire") then return true end
    end
    return false
end

-- Repose les coeurs enlevés par le feu, une fois leur case chargée et sans feu. Retourne le nombre reposé.
function Core.restorePending()
    local g = globalData()
    local pending = g.pending
    if pending == nil or #pending == 0 then return 0 end
    local keep, n = {}, 0
    for _, p in ipairs(pending) do
        local sq = getCell():getGridSquare(p.x, p.y, p.z)
        if sq == nil or burning(sq) then
            table.insert(keep, p)
        else
            local item = instanceItem(Core.ITEM)
            Core.prepareNew(item)
            -- tag base:generator + WorldObjectSprite : le jeu en fait tout de suite un IsoGenerator, envoyé aux joueurs
            sq:AddWorldInventoryItem(item, 0.5, 0.5, 0)
            n = n + 1
            log(string.format("core back at %d,%d,%d", p.x, p.y, p.z))
        end
    end
    g.pending = keep
    return n
end

-- La masse ne casse pas un coeur (le curseur des joueurs ne le propose pas : client/KV_VisitorCoreClient.lua).
function Core.protectFromSledgehammer()
    if ISDestroyStuffAction == nil or Core.wrappedDestroy then return end
    local original = ISDestroyStuffAction.isValid
    ISDestroyStuffAction.isValid = function(self)
        if Core.isCore(self.item) then return false end
        return original(self)
    end
    -- 0.5.1 : le serveur n'appelle pas isValid, seulement complete() (NetTimedAction.perform)
    local originalComplete = ISDestroyStuffAction.complete
    if originalComplete then
        ISDestroyStuffAction.complete = function(self, ...)
            if Core.isCore(self.item) then return false end
            return originalComplete(self, ...)
        end
    end
    Core.wrappedDestroy = true
end

---------------------------------------------------------------------------------------------------
-- Commande de debug (premier essai en jeu) : le menu du clic droit (client/KnoxVisitor/KV_VisitorCoreClient.lua)
-- l'envoie. Sur un serveur, exécutée seulement si le joueur a le droit d'ajouter des objets (Capability.AddItem,
-- comme la commande vanilla d'ajout d'objet), MÊME si le serveur tourne en mode -debug (sinon un client modifié
-- obtiendrait des Coeurs à volonté). En solo, le mode -debug suffit.

local function debugAllowed(player)
    if isServer() then
        if player == nil then return false end
        local role = player:getRole()
        if role ~= nil and role:hasCapability(Capability.AddItem) then return true end
        return false
    end
    return getDebug() == true
end
Core.debugAllowed = debugAllowed

local function reply(player, text)
    log(text)
    if isServer() then
        sendServerCommand(player, Core.MODULE, Core.DEBUG_REPLY, { text = text })
    elseif player ~= nil then
        player:Say(text)   -- solo : le joueur du serveur est le joueur local
    end
end

function Core.onClientCommand(module, command, player, args)
    if module ~= Core.MODULE or command ~= Core.DEBUG_COMMAND then return end
    local who = player ~= nil and tostring(player:getUsername()) or "?"
    if player == nil or not debugAllowed(player) then
        log("debug command refused for " .. who)
        return
    end
    local action = type(args) == "table" and args.action or nil
    if action == "spawn" then
        local item = instanceItem(Core.ITEM)
        if item == nil then return end
        Core.prepareNew(item)
        local inv = player:getInventory()
        inv:AddItem(item)
        sendAddItemToContainer(inv, item)
        reply(player, "KV debug: Visitor's Core added to your inventory")
    elseif action == "service" then
        local cores = Core.loadedCores()
        local sent = 0
        for i = 1, #cores do sent = sent + Core.service(cores[i]) end
        local restored = Core.restorePending()
        reply(player, string.format("KV debug: %d core(s) serviced, %d update(s), %d restored", #cores, sent, restored))
    else
        log("debug command refused for " .. who .. ": unknown action " .. tostring(action))
    end
end

Core.wrapTakeGenerator()
Core.protectFromSledgehammer()
Events.EveryTenMinutes.Add(Core.everyTenMinutes)
Events.EveryOneMinute.Add(Core.clearFumes)
Events.OnObjectAboutToBeRemoved.Add(Core.onObjectAboutToBeRemoved)
Events.OnClientCommand.Add(Core.onClientCommand)
