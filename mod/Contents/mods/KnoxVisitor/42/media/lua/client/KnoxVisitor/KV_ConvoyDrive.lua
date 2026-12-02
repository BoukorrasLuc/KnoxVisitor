-- Knox Visitor 0.4.0 : journal de conduite du convoi, en mode -debug seulement (outil d'essai).
--
-- Le 02/12/2026, le tracteur M-994 du convoi démarrait mais ne bougeait pas. Pour savoir pourquoi au prochain essai,
-- quand le joueur conduit le tracteur (ou un véhicule qui tire la remorque), une ligne par 2 secondes environ va dans
-- console.txt : vitesse, régime, moteur, pédale d'accélérateur, position, physique active, remorque attelée et sa
-- physique. Rien n'est écrit hors du mode -debug, ni quand le joueur ne conduit pas un véhicule du convoi.
-- Chaque appel au jeu est protégé (pcall) : une méthode absente ne casse rien.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local D = KV.ConvoyDrive or {}
KV.ConvoyDrive = D
D.EVERY = 120          -- images entre deux lignes (environ 2 s)
D.MAX_LINES = 300      -- au plus par session
D.TRACTOR = "Base.KV_ArmyTractor"
D.TRAILER = "Base.KV_ArmyLowboyTrailer"
D.count = D.count or 0
D.lines = D.lines or 0

local function call(obj, name)
    if obj == nil then return nil end
    local ok, v = pcall(function() return obj[name](obj) end)
    if ok then return v end
    return nil
end

local function fmt(v)
    if type(v) == "number" then return string.format("%.2f", v) end
    return tostring(v)
end

function D.line(vehicle)
    local towing = call(vehicle, "getVehicleTowing")
    local ctrl = call(vehicle, "getController")
    return string.format("[KnoxVisitor] convoy drive: %s speed %s km/h rpm %s engine %s gas %s brake %s at %s,%s physics %s towing %s (physics %s)",
        tostring(call(vehicle, "getScriptName")), fmt(call(vehicle, "getCurrentSpeedKmHour")),
        fmt(call(vehicle, "getEngineSpeed")), fmt(call(vehicle, "isEngineRunning")),
        fmt(call(ctrl, "isGasPedalPressed")), fmt(call(ctrl, "isBrakePedalPressed")),
        fmt(call(vehicle, "getX")), fmt(call(vehicle, "getY")), fmt(call(vehicle, "isPhysicsActive")),
        tostring(towing ~= nil and call(towing, "getScriptName") or "none"), fmt(call(towing, "isPhysicsActive")))
end

function D.onPlayerUpdate(player)
    if not getDebug() or D.lines >= D.MAX_LINES or player == nil then return end
    local vehicle = call(player, "getVehicle")
    if vehicle == nil or call(vehicle, "getDriver") ~= player then return end
    local name = call(vehicle, "getScriptName")
    local towing = call(vehicle, "getVehicleTowing")
    if name ~= D.TRACTOR and not (towing ~= nil and call(towing, "getScriptName") == D.TRAILER) then return end
    D.count = D.count + 1
    if D.count % D.EVERY ~= 1 then return end
    D.lines = D.lines + 1
    print(D.line(vehicle))
end

if not D.installed then
    D.installed = true
    Events.OnPlayerUpdate.Add(function(player) return D.onPlayerUpdate(player) end)
end
