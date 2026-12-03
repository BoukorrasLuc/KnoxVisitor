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
    -- 0.4.0 : masses en jeu (script + pièces, BaseVehicle.updateTotalMass) : chaque roue porte au plus environ 6 000 N
    return string.format("[KnoxVisitor] convoy near: %s speed %s km/h at %s,%s z %s up %s angles %s/%s physics %s towing %s towed by %s driver %s mass %s towing mass %s debugZ %s",
        tostring(call(v, "getScriptName")), fmt(call(v, "getCurrentSpeedKmHour")), fmt(call(v, "getX")), fmt(call(v, "getY")),
        fmt(call(v, "getZ")), fmt(call(v, "getUpVectorDot")), fmt(call(v, "getAngleX")), fmt(call(v, "getAngleZ")),
        fmt(call(v, "isPhysicsActive")), tostring(towing ~= nil and call(towing, "getScriptName") or "none"),
        tostring(towedBy ~= nil and call(towedBy, "getScriptName") or "none"), tostring(call(v, "getDriver") ~= nil),
        fmt(call(v, "getMass")), fmt(towing ~= nil and call(towing, "getMass") or nil),
        -- origine.y / 2,449 (BaseVehicle.getDebugZ @0-13) : la marche jusqu'au siège vise l'étage plancher(debugZ)
        fmt(call(v, "getDebugZ"))) ..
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
        tostring(call(v, "getVehicleTowing") ~= nil or call(v, "getVehicleTowedBy") ~= nil),
        doorText(v, "DoorFrontLeft") .. doorText(v, "DoorFrontRight"),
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

-- 0.4.0, essai du 02/12/2026 (fin de soirée) : attelé, monter dans le tracteur échoue sans message (« la barre de
-- progression a lieu mais à la fin il ne se passe rien ») ; portes NON verrouillées (journal). En mode -debug, on suit
-- les actions du jeu pour monter (ISOpenVehicleDoor, ISEnterVehicle) sur un véhicule du convoi : début, validité, fin,
-- et les contrôles du jeu (BaseVehicle.isEnterBlocked / isExitBlocked, isInArea, siège occupé).
local function isConvoy(v)
    local name = call(v, "getScriptName")
    return type(name) == "string" and (name == D.TRACTOR or string.sub(name, 1, #D.TRAILER) == D.TRAILER)
end
function D.enterState(chr, v, seat)
    if type(seat) ~= "number" or seat < 0 then return "seat none (not a seat door)" end
    local okA, a = pcall(function() return v:getPassengerArea(seat) end)
    local okI, inA = pcall(function() return v:isInArea(a, chr) end)
    local okB, eb = pcall(function() return v:isEnterBlocked(chr, seat) end)
    local okX, xb = pcall(function() return v:isExitBlocked(seat) end)
    local okO, occ = pcall(function() return v:isSeatOccupied(seat) end)
    local okD, door = pcall(function() local p = v:getPassengerDoor(seat); return p and p:getDoor() end)
    -- ISEnterVehicle.start (jeu) ne fait rien si le joueur est à plus de 2 cases (carré > 4) de la position « outside »
    -- (0.4.0, essai du 03/12/2026 : une place absente donnait 40 messages d'erreur en -debug, même dans un pcall)
    local okW, dist2 = pcall(function()
        if type(seat) ~= "number" or seat < 0 then return nil end
        local outside = v:getPassengerPosition(seat, "outside")
        if outside == nil then return nil end
        local wp = Vector3f.new()
        v:getWorldPos(outside:getOffset(), wp)
        return chr:DistToSquared(wp:x(), wp:y())
    end)
    return string.format("seat %s area %s in %s enterBlocked %s exitBlocked %s occupied %s doorLocked %s doorOpen %s " ..
        "dist2 outside %s player %.2f,%.2f vehicle in %s towing %s debugZ %s",
        tostring(seat), tostring(okA and a), tostring(okI and inA), tostring(okB and eb), tostring(okX and xb),
        tostring(okO and occ), tostring(okD and door and call(door, "isLocked")), tostring(okD and door and call(door, "isOpen")),
        tostring(okW and dist2), call(chr, "getX") or -1, call(chr, "getY") or -1,
        tostring(call(chr, "getVehicle") ~= nil), tostring(call(v, "getVehicleTowing") ~= nil), tostring(call(v, "getDebugZ")))
end
function D.wrapActions()
    if D.wrapped or not getDebug() then return end
    D.wrapped = true
    local function wrap(cls, name, fn)
        if cls == nil or type(cls[name]) ~= "function" then return end
        local orig = cls[name]
        cls[name] = function(self, ...)
            local r = orig(self, ...)
            local ok = pcall(function()
                if self.vehicle ~= nil and isConvoy(self.vehicle) then fn(self, r) end
            end)
            return r
        end
    end
    local function line(tag, self, r)
        -- ISOpenVehicleDoor : self.seat = part:getContainerSeatNumber() vaut -1 pour une porte ; la place de la porte
        local seat = self.seat or 0
        if seat < 0 and self.part ~= nil then
            local n = call(self.vehicle, "getMaxPassengers") or 0
            for i = 0, n - 1 do
                if seat < 0 and self.vehicle:getPassengerDoor(i) == self.part then seat = i end
            end
        end
        print("[KnoxVisitor] convoy enter: " .. tag .. " -> " .. tostring(r) .. " | " ..
            D.enterState(self.character, self.vehicle, seat))
    end
    wrap(ISOpenVehicleDoor, "start", function(self, r) line("open door start", self, r) end)
    wrap(ISOpenVehicleDoor, "complete", function(self, r) line("open door complete", self, r) end)
    wrap(ISOpenVehicleDoor, "stop", function(self, r) line("open door stopped", self, r) end)
    wrap(ISEnterVehicle, "start", function(self, r) line("enter start", self, r) end)
    wrap(ISEnterVehicle, "perform", function(self, r) line("enter perform", self, r) end)
    wrap(ISEnterVehicle, "stop", function(self, r) line("enter stopped", self, r) end)
    wrap(ISEnterVehicle, "complete", function(self, r) line("enter complete", self, r) end)
    -- validité : une seule ligne par action, la première fois qu'elle devient fausse
    local function onInvalid(tag)
        return function(self, r)
            if r == false and not self.kvInvalidLogged then
                self.kvInvalidLogged = true
                line(tag, self, r)
            end
        end
    end
    wrap(ISOpenVehicleDoor, "isValid", onInvalid("open door invalid"))
    wrap(ISEnterVehicle, "isValid", onInvalid("enter invalid"))
    -- la marche jusqu'au siège (ISPathFindAction:pathToVehicleSeat : goal = { 'VehicleSeat', vehicle, seat })
    local function pathLine(tag)
        return function(self, ...)
            local g = self.goal
            if type(g) == "table" and g[1] == "VehicleSeat" and g[2] ~= nil and isConvoy(g[2]) then
                print("[KnoxVisitor] convoy enter: " .. tag .. " | " .. D.enterState(self.character, g[2], g[3] or 0))
            end
        end
    end
    local function wrapAny(cls, name, fn)
        if cls == nil or type(cls[name]) ~= "function" then return end
        local orig = cls[name]
        cls[name] = function(self, ...)
            local r = orig(self, ...)
            pcall(fn, self, r)
            return r
        end
    end
    wrapAny(ISPathFindAction, "perform", pathLine("walk to seat done"))
    wrapAny(ISPathFindAction, "stop", pathLine("walk to seat stopped"))
    -- les fonctions du menu (appelées avec des points, pas des méthodes) : on note l'appel avant de le laisser faire
    local function wrapFn(tbl, name, tag)
        if tbl == nil or type(tbl[name]) ~= "function" then return end
        local orig = tbl[name]
        tbl[name] = function(a, b, c, ...)
            pcall(function()
                local chr, v, seat = a, b, c
                if tag == "use door" then
                    chr, v, seat = c, a, nil
                    for i = 0, (call(a, "getMaxPassengers") or 1) - 1 do
                        if seat == nil and a:getPassengerDoor(i) == b then seat = i end
                    end
                    seat = seat or 0
                end
                if v ~= nil and isConvoy(v) then
                    local extra = ""
                    if tag == "use door" then extra = " part " .. tostring(call(b, "getId")) end
                    print("[KnoxVisitor] convoy enter: " .. tag .. extra .. " | " .. D.enterState(chr, v, seat))
                end
            end)
            return orig(a, b, c, ...)
        end
    end
    if Vehicles ~= nil then wrapFn(Vehicles.Use, "Door", "use door") end
    wrapFn(ISVehicleMenu, "onEnter", "menu onEnter")
    wrapFn(ISVehicleMenu, "processEnter", "menu processEnter")
    wrapFn(ISVehicleMenu, "onEnterAux", "menu onEnterAux")
end

if not D.installed then
    D.installed = true
    Events.OnPlayerUpdate.Add(function(player) return D.onPlayerUpdate(player) end)
    Events.OnGameStart.Add(function() return D.wrapActions() end)
end
