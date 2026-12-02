-- Knox Visitor 0.4.0 : journal de conduite du convoi, en mode -debug seulement (outil d'essai).
--
-- Le 02/12/2026, le tracteur M-994 du convoi démarrait mais ne bougeait pas. Pour savoir pourquoi au prochain essai,
-- quand le joueur conduit le tracteur (ou un véhicule qui tire la remorque), une ligne par 2 secondes environ va dans
-- console.txt : vitesse, régime, moteur, démarré aux fils, position, physique active, remorque attelée et sa
-- physique. Rien n'est écrit hors du mode -debug, ni quand le joueur ne conduit pas un véhicule du convoi, ni quand
-- rien n'a changé depuis la ligne précédente (moteur arrêté, à l'arrêt : une seule ligne).
-- Seules des méthodes de BaseVehicle (exposée à Lua) sont appelées : le CarController ne l'est pas (essai du
-- 02/12/2026 : « attempted index: isGasPedalPressed of non-table: CarController », message d'erreur à chaque ligne,
-- même dans un pcall).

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
    local s = string.format("[KnoxVisitor] convoy drive: %s speed %s km/h rpm %s engine %s hotwired %s at %s,%s z %s physics %s attaching %s towing %s",
        tostring(call(vehicle, "getScriptName")), fmt(call(vehicle, "getCurrentSpeedKmHour")),
        fmt(call(vehicle, "getEngineSpeed")), fmt(call(vehicle, "isEngineRunning")), fmt(call(vehicle, "isHotwired")),
        fmt(call(vehicle, "getX")), fmt(call(vehicle, "getY")), fmt(call(vehicle, "getZ")), fmt(call(vehicle, "isPhysicsActive")),
        fmt(call(vehicle, "isAttachingTrailer")), tostring(towing ~= nil and call(towing, "getScriptName") or "none"))
    if towing ~= nil then
        -- 0.4.0 : l'état de la remorque (le tracteur seul roule, attelé il reste sur place : essai du 02/12/2026)
        s = s .. string.format(" | trailer speed %s km/h at %s,%s z %s physics %s mass %s fudged %s",
            fmt(call(towing, "getCurrentSpeedKmHour")), fmt(call(towing, "getX")), fmt(call(towing, "getY")),
            fmt(call(towing, "getZ")), fmt(call(towing, "isPhysicsActive")), fmt(call(towing, "getMass")),
            fmt(call(towing, "getFudgedMass")))
    end
    return s
end

-- La même ligne sans la vitesse et le régime arrondis à l'unité près : sert à ne rien répéter tant que rien ne change.
function D.key(vehicle)
    local sp = tonumber(call(vehicle, "getCurrentSpeedKmHour")) or 0
    local x, y = tonumber(call(vehicle, "getX")) or 0, tonumber(call(vehicle, "getY")) or 0
    return string.format("%d|%s|%s|%d|%d|%s", math.floor(sp + 0.5), tostring(call(vehicle, "isEngineRunning")),
        tostring(call(vehicle, "isHotwired")), math.floor(x), math.floor(y), tostring(call(vehicle, "getVehicleTowing") ~= nil))
end

-- 0.4.0, essai du 02/12/2026 (soir) : « impossible d'entrer dans le convoi avec la remorque », le tracteur seul oui.
-- À pied près d'un véhicule du convoi : une ligne quand son état change (vitesse, position, inclinaison, physique,
-- attelage) : un convoi qui glisse ou tremble ne laisse peut-être pas monter.
local function doorText(v, id)
    local ok, p = pcall(function() return v:getPartById(id) end)
    if not ok or p == nil then return id .. " none" end
    local okd, door = pcall(function() return p:getDoor() end)
    if not okd or door == nil then return id .. " nodoor" end
    return string.format("%s locked %s open %s", id, fmt(call(door, "isLocked")), fmt(call(door, "isOpen")))
end

function D.nearLine(v, player)
    local towing, towedBy = call(v, "getVehicleTowing"), call(v, "getVehicleTowedBy")
    local useable = player ~= nil and call(player, "getUseableVehicle") or nil
    local doors = doorText(v, "DoorFrontLeft") .. ", " .. doorText(v, "DoorFrontRight") .. ", targeted " ..
        tostring(useable ~= nil and call(useable, "getScriptName") or "none")
    return string.format("[KnoxVisitor] convoy near: %s speed %s km/h at %s,%s z %s up %s angles %s/%s physics %s towing %s towed by %s driver %s",
        tostring(call(v, "getScriptName")), fmt(call(v, "getCurrentSpeedKmHour")), fmt(call(v, "getX")), fmt(call(v, "getY")),
        fmt(call(v, "getZ")), fmt(call(v, "getUpVectorDot")), fmt(call(v, "getAngleX")), fmt(call(v, "getAngleZ")),
        fmt(call(v, "isPhysicsActive")), tostring(towing ~= nil and call(towing, "getScriptName") or "none"),
        tostring(towedBy ~= nil and call(towedBy, "getScriptName") or "none"), tostring(call(v, "getDriver") ~= nil)) ..
        " | " .. doors
end

function D.onFoot(player)
    local v = call(player, "getNearVehicle")
    if v == nil then return end
    local name = call(v, "getScriptName")
    if type(name) ~= "string" or (name ~= D.TRACTOR and string.sub(name, 1, #D.TRAILER) ~= D.TRAILER) then return end
    D.count = D.count + 1
    if D.count % D.EVERY ~= 1 then return end
    local sp = tonumber(call(v, "getCurrentSpeedKmHour")) or 0
    local useable = call(player, "getUseableVehicle")
    local k = string.format("near|%s|%.1f|%.1f|%.1f|%s|%s|%s", name, sp, tonumber(call(v, "getX")) or 0, tonumber(call(v, "getY")) or 0,
        tostring(call(v, "getVehicleTowing") ~= nil or call(v, "getVehicleTowedBy") ~= nil), doorText(v, "DoorFrontLeft"),
        tostring(useable ~= nil and call(useable, "getScriptName") or "none"))
    if k == D.last then return end
    D.last = k
    D.lines = D.lines + 1
    print(D.nearLine(v, player))
end

function D.onPlayerUpdate(player)
    if not getDebug() or D.lines >= D.MAX_LINES or player == nil then return end
    local vehicle = call(player, "getVehicle")
    if vehicle == nil then return D.onFoot(player) end
    if call(vehicle, "getDriver") ~= player then return end
    local name = call(vehicle, "getScriptName")
    local towing = call(vehicle, "getVehicleTowing")
    if name ~= D.TRACTOR and not (towing ~= nil and call(towing, "getScriptName") == D.TRAILER) then return end
    D.count = D.count + 1
    if D.count % D.EVERY ~= 1 then return end
    local k = D.key(vehicle)
    if k == D.last then return end
    D.last = k
    D.lines = D.lines + 1
    print(D.line(vehicle))
end

if not D.installed then
    D.installed = true
    Events.OnPlayerUpdate.Add(function(player) return D.onPlayerUpdate(player) end)
end
