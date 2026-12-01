-- Banc hors jeu du site du crash de Knox Visitor (site v2 ; repris du banc de Retro Ray Gun 0.3.0) : le plan des
-- trois tailles aux 9 endroits, la construction case par case au fil du chargement (LoadGridsquare, marque par case,
-- jamais deux fois), la piste, le sol brûlé sans damier, les camions, les zombies par zone, la caisse K-7, le Rayon et
-- la Lame du Visiteur, la soucoupe (lot « soucoupe ») ou son repli, la marque sur la carte, l'infobulle, les options,
-- les traductions, la tenue des soldats.
-- Intégration 0.1.0 : le banc charge les vrais fichiers des quatre lots (port, lame, soucoupe et props, coeur) ; deux
-- cas d'intégration (site L entier en solo et sur un serveur avec 2 joueurs ; infobulles, menu [KV debug],
-- rechargement) ; un processus peut sauter des fichiers (Process.without) ou les charger dans l'ordre inverse
-- (Process.reverse).
--
-- Le jeu est remplacé par un jeu simulé qui suit ce qui a été vérifié dans le code du jeu 42.22.2 (classes du jar
-- lues avec jd.py, fichiers media/, références pz-mod-docs/references/multijoueur.md) :
--   - chaque processus (solo, serveur, joueur) a son propre environnement Lua, comme Kahlua : ni next, ni
--     math.random ; ses événements, son ModData global (seul celui du serveur est sauvegardé), sa carte, son heure ;
--   - ordre de chargement : solo et joueur = shared/ puis client/ puis server/ ; serveur = shared/ puis server/ ;
--     en multijoueur, les fichiers de server/ tournent aussi chez les joueurs ;
--   - classes « strictes » : une méthode que le jeu n'a pas (ou que ce banc n'a pas vérifiée) plante avec son nom ;
--   - réseau : sendClientCommand → OnClientCommand du serveur au passage suivant ; sendServerCommand(joueur, …) →
--     ce joueur seul ; copie des arguments (table vide → nil) ; sendServerCommand ne fait rien en solo ;
--   - ce que le serveur pose n'arrive chez les joueurs que par les appels qui envoient (transmitCompleteItemToClients,
--     transmitRemoveItemFromSquare, AddWorldInventoryItem, sendAddItemToContainer, syncHandWeaponFields,
--     syncItemFields, sendRemoveItemFromContainer) ; tous ces appels ne font rien en solo ;
--   - addZombiesInOutfit crée de vrais zombies là où il tourne : ceux du serveur sont envoyés aux joueurs par le jeu,
--     ceux créés chez un joueur sont des fantômes que lui seul voit ; la tenue doit exister (clothing.xml du jeu ou
--     du mod) ;
--   - LoadGridsquare est déclenché pour chaque case chargée (IsoChunk.doLoadGridsquare), là où la case est chargée ;
--   - la ModData d'une case (IsoGridSquare.getModData) reste avec la carte ; le sol change par setSprite,
--     RemoveAttachedAnims, AttachExistingAnim et transmitUpdatedSpriteToClients (envoyé aux joueurs) ;
--   - addVehicleDebug(script, IsoDirections, nil, case) : script connu (jeu ou KV_Vehicles.txt), là où il tourne ;
--     case:getVehicleContainer() voit le véhicule sur ses cases ;
--   - la charge d'un tir n'est retirée que là où isClient() est faux (ISReloadWeaponAction.onShoot) ;
--   - noms de tuiles et d'objets vérifiés dans les fichiers du jeu installé (s'il est là).
--
-- Usage (Lua 5.4 ou 5.5) :
--   lua dev/test_site.lua [dossier media du mod]            tous les cas
--   lua dev/test_site.lua [dossier media] --mutations       chaque version cassée du mod doit faire échouer le banc

local MEDIA = "mod/Contents/mods/KnoxVisitor/42/media"
local RUN_MUTATIONS = false
local ONLY_MUTATION = nil   -- --mutation=N : seulement la mutation N (pour la mise au point)
for _, a in ipairs(arg) do
    if a:match("^%-%-mutation=%d+$") then RUN_MUTATIONS = true; ONLY_MUTATION = tonumber(a:match("%d+"))
    elseif a == "--mutations" then RUN_MUTATIONS = true
    elseif a:sub(1, 2) ~= "--" then MEDIA = a end
end
MEDIA = MEDIA:gsub("/$", "")

local GAME = (os.getenv("HOME") or "") ..
    "/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media"

---------------------------------------------------------------------------------------------------
-- Outils
local function readFile(path)
    local f = io.open(path, "rb")
    if not f then return nil end
    local s = f:read("a"); f:close()
    return s
end

local function listFiles(dir)
    local out = {}
    local p = io.popen('find "' .. dir .. '" -type f -name "*.lua" 2>/dev/null | sort')
    for line in p:lines() do table.insert(out, line) end
    p:close()
    return out
end

local function deepcopy(v, seen)
    if type(v) ~= "table" then return v end
    seen = seen or {}
    if seen[v] then return seen[v] end
    local t = {}
    seen[v] = t
    for k, x in pairs(v) do t[deepcopy(k, seen)] = deepcopy(x, seen) end
    return t
end

-- Copie réseau des arguments d'une commande (règle § 2 de multijoueur.md) : table vide → nil ; fonctions et objets
-- du jeu retirés.
local function netcopy(v)
    if type(v) ~= "table" then
        if type(v) == "function" or type(v) == "userdata" then return nil end
        return v
    end
    if getmetatable(v) ~= nil then return nil end -- objet du jeu
    local t, n = {}, 0
    for k, x in pairs(v) do
        local c = netcopy(x)
        if c ~= nil then t[k] = c; n = n + 1 end
    end
    if n == 0 then return nil end
    return t
end

local FAILS = {}
local CURRENT = "?"
local function check(cond, msg)
    if not cond then
        error({ bench = true, msg = CURRENT .. " : " .. msg }, 2)
    end
end

---------------------------------------------------------------------------------------------------
-- Données vérifiées du jeu (si le jeu est installé) : noms de tuiles, objets vanilla, symboles de la carte.
local GAME_TILES, GAME_ITEMS, MAP_SYMBOLS, GAME_OUTFITS, GAME_VEHICLES = nil, nil, nil, nil, nil
do
    local tdir = GAME .. "/tile_definitions/"
    local names = {}
    local found = false
    for _, f in ipairs({ "newtiledefinitions.tiles.txt", "tiledefinitions_noiseworks.patch.tiles.txt" }) do
        local s = readFile(tdir .. f)
        if s then
            found = true
            for n in s:gmatch("//%s*([%w_]+)%s*\n%s*tile") do names[n] = true end
        end
    end
    if found then GAME_TILES = names end
    local p = io.popen('find "' .. GAME .. '/scripts" -type f -name "*.txt" 2>/dev/null')
    local items, any = {}, false
    for path in p:lines() do
        local s = readFile(path)
        if s then
            local module = s:match("module%s+([%w_]+)") or "Base"
            for name in s:gmatch("\n%s*item%s+([%w_]+)%s*\n") do items[module .. "." .. name] = true; any = true end
        end
    end
    p:close()
    if any then GAME_ITEMS = items end
    local cx = readFile(GAME .. "/clothing/clothing.xml")
    if cx then
        GAME_OUTFITS = {}
        for n in cx:gmatch("<m_Name>([^<]+)</m_Name>") do GAME_OUTFITS[n] = true end
    end
    local pv = io.popen('find "' .. GAME .. '/scripts" -type f -name "*.txt" 2>/dev/null')
    local vs, anyV = {}, false
    for path in pv:lines() do
        local t = readFile(path)
        if t and t:find("vehicle", 1, true) then
            local module = t:match("module%s+([%w_]+)") or "Base"
            for name in t:gmatch("\n%s*vehicle%s+([%w_]+)%s*\n") do vs[module .. "." .. name] = true; anyV = true end
        end
    end
    pv:close()
    if anyV then GAME_VEHICLES = vs end
    local ms = readFile(GAME .. "/lua/shared/Definitions/MapSymbolDefinitions.lua")
    if ms then
        MAP_SYMBOLS = {}
        for n in ms:gmatch('addTexture%("([%w_]+)"') do MAP_SYMBOLS[n] = true end
    end
end

-- Scripts d'objets du mod : item Nom { clé = valeur, ... }
local function parseItems(src)
    local items = {}
    src = src:gsub("/%*.-%*/", "")
    local module = src:match("module%s+([%w_]+)")
    for name, body in src:gmatch("item%s+([%w_]+)%s*(%b{})") do
        local t = {}
        for k, v in body:gmatch("([%w_]+)%s*=%s*([^,\n]-)%s*,") do t[k] = v end
        items[module .. "." .. name] = t
    end
    return items
end
-- tous les objets du mod (KV_Items.txt, les papiers de KV_Lore.txt, la Lame de KV_Blade.txt, le Coeur de
-- KV_VisitorCore.txt...)
local MOD_ITEMS = {}
do
    local p = io.popen('find "' .. MEDIA .. '/scripts" -type f -name "*.txt" 2>/dev/null | sort')
    for path in p:lines() do
        for k, v in pairs(parseItems(readFile(path) or "")) do MOD_ITEMS[k] = v end
    end
    p:close()
end
-- modèles de sprite du mod (blocs « spriteModel Nom » : soucoupe et props), pour IsoObject:setSpriteModelName
local MOD_SPRITE_MODELS = {}
do
    local p = io.popen('find "' .. MEDIA .. '/scripts" -type f -name "*.txt" 2>/dev/null | sort')
    for path in p:lines() do
        local t = readFile(path) or ""
        local module = t:match("module%s+([%w_]+)") or "Base"
        for name in t:gmatch("\n%s*spriteModel%s+([%w_]+)") do MOD_SPRITE_MODELS[module .. "." .. name] = true end
    end
    p:close()
end
-- véhicules du mod (KV_Vehicles.txt, KV_Convoy.txt : module Base) et tenues du mod (media/clothing/clothing.xml).
-- 0.2.0 : la géométrie des véhicules du convoi (KV_Convoy.txt, scale = 1.0 : en cases) sert au jeu simulé : boîte
-- extents centrée sur centerOfMassOffset (BaseVehicle.testCollisionWithVehicle, IsoGridSquare.getVehicleContainer),
-- attaches (BaseVehicle.canAttachTrailer), neverSpawnKey, roues (pièces des pneus).
local MOD_VEHICLES = {}
local VEHICLE_GEOM = {}
local function numbers(s)
    local t = {}
    for v in (s or ""):gmatch("[-%d%.]+") do table.insert(t, tonumber(v)) end
    return t
end
do
    local p = io.popen('find "' .. MEDIA .. '/scripts" -type f -name "*.txt" 2>/dev/null | sort')
    for path in p:lines() do
        local t = (readFile(path) or ""):gsub("/%*.-%*/", "")
        local module = t:match("module%s+([%w_]+)") or "?"
        for name, body in t:gmatch("\n%s*vehicle%s+([%w_]+)%s*(%b{})") do
            local full = module .. "." .. name
            MOD_VEHICLES[full] = body
            if path:find("KV_Convoy%.txt$") then
                local flat = body:sub(2, -2):gsub("%b{}", "")       -- clés du véhicule seulement (pas des sous-blocs)
                local g = { extents = numbers(flat:match("\n%s*extents%s*=%s*([^,\n]+),")),
                            com = numbers(flat:match("centerOfMassOffset%s*=%s*([^,\n]+),")),
                            neverSpawnKey = flat:find("neverSpawnKey%s*=%s*true") ~= nil, att = {}, wheels = {} }
                for an, ab in body:gmatch("attachment%s+([%w_]+)%s*(%b{})") do
                    g.att[an] = { offset = numbers(ab:match("offset%s*=%s*([^,\n]+),")), canAttach = ab:match("canAttach%s*=%s*([%w_]+)") }
                end
                for wn in body:gmatch("wheel%s+([%w_]+)%s*%b{}") do table.insert(g.wheels, wn) end
                VEHICLE_GEOM[full] = g
            end
        end
    end
    p:close()
end
local MOD_OUTFITS = {}
do
    local x = readFile(MEDIA .. "/clothing/clothing.xml") or ""
    for sex, body in x:gmatch("<m_(%a+)Outfits>(.-)</m_%a+Outfits>") do
        local name = body:match("<m_Name>([^<]+)</m_Name>")
        if name then MOD_OUTFITS[name] = MOD_OUTFITS[name] or {}; MOD_OUTFITS[name][sex] = body end
    end
end

---------------------------------------------------------------------------------------------------
-- Classes strictes du jeu simulé.
local Classes = {}
local function Class(name, parent)
    local c = { name = name, methods = {}, parent = parent }
    c.mt = {
        __index = function(o, k)
            if type(k) == "string" and k:sub(1, 1) == "_" then return nil end -- champ interne du banc
            local cls = c
            while cls do
                local m = cls.methods[k]
                if m ~= nil then return m end
                cls = cls.parent
            end
            error("API absente du jeu simulé : " .. name .. ":" .. tostring(k), 2)
        end,
    }
    function c.make(fields)
        fields = fields or {}
        fields.__class = c
        return setmetatable(fields, c.mt)
    end
    Classes[name] = c
    return c
end

local function instanceOf(o, name)
    if type(o) ~= "table" then return false end
    local c = rawget(o, "__class")
    while c do
        if c.name == name then return true end
        c = c.parent
    end
    return false
end

local ArrayList = Class("ArrayList")
function ArrayList.methods:size() return #self.t end
function ArrayList.methods:get(i)
    if i < 0 or i >= #self.t then error("ArrayList.get hors limites : " .. tostring(i), 2) end
    return self.t[i + 1]
end
function ArrayList.methods:isEmpty() return #self.t == 0 end
local function list(t) return ArrayList.make({ t = t or {} }) end

-- Réseau du jeu simulé (déclaré ici : les véhicules simulés envoient aussi aux joueurs).
local NET = { toServer = {}, toClient = {} }
local SERVER = nil      -- processus serveur courant (multijoueur)
local CLIENTS = {}      -- processus joueurs connectés

---------------------------------------------------------------------------------------------------
-- Véhicules simulés (0.2.0, le convoi) : seulement les appels vérifiés dans le jeu 42.22.2 (Umbrella BaseVehicle.lua,
-- VehiclePart.lua, VehicleDoor.lua, DrainableComboItem.lua ; jar : addVehicleDebug, setAngles, canAttachTrailer,
-- addPointConstraint, VehicleManager.attachTowing). Les autres véhicules (camions du site) n'ont que getModData.
local Vehicle = Class("BaseVehicle")
local VPart = Class("VehiclePart")
local VDoor = Class("VehicleDoor")
local PartItem = Class("DrainableComboItem")
local VEHICLE_ERRORS = {}      -- appels interdits vus (véhicule fantôme, attelage chez un joueur...)
local HITCH_REFUSED = false    -- banc : canAttachTrailer répond non (repli « dételés, alignés »)
local INVALID_PLACE = {}       -- banc : [script] = vrai : le jeu ne met pas ce véhicule dans le monde (place non valide)

function Vehicle.methods:getModData() return self._md end
-- BaseVehicle.getSquare : la case sous le véhicule (getCell():getGridSquare(x, y, z)), même hors du monde ;
-- BaseVehicle.getId : le numéro donné par addToWorld -> createPhysics, -1 avant (et hors du monde)
function Vehicle.methods:getSquare() return self._sq end
function Vehicle.methods:getId() return self._inWorld and self._id or -1 end
function Vehicle.methods:getX() return self._x end
function Vehicle.methods:getY() return self._y end
function Vehicle.methods:getAngleY() return self._yaw end
-- BaseVehicle.setAngles(x, y, z) : degrés ; ne fait rien si les angles entiers sont déjà les mêmes (@0-31)
function Vehicle.methods:setAngles(ax, ay, az)
    check(type(ax) == "number" and type(ay) == "number" and type(az) == "number", "setAngles(x, y, z) en degrés")
    if not self._inWorld then table.insert(VEHICLE_ERRORS, "setAngles sur un véhicule hors du monde") end
    self._yaw = ay % 360; self._pitch = ax; self._roll = az
    self._setAngles = (self._setAngles or 0) + 1
end
function Vehicle.methods:getPartCount() return #self._parts end
function Vehicle.methods:getPartByIndex(i) return self._parts[i + 1] end
function Vehicle.methods:getPartById(id)
    for _, part in ipairs(self._parts) do if part._id == id then return part end end
    return nil
end
local function vehicleTransmit(v, what)
    v._transmits = v._transmits or {}
    v._transmits[what] = (v._transmits[what] or 0) + 1
end
function Vehicle.methods:transmitPartCondition(part) vehicleTransmit(self, "condition") end
function Vehicle.methods:transmitPartModData(part) vehicleTransmit(self, "modData") end
function Vehicle.methods:transmitPartUsedDelta(part) vehicleTransmit(self, "usedDelta") end
function Vehicle.methods:transmitPartDoor(part) vehicleTransmit(self, "door") end
function Vehicle.methods:transmitRust() vehicleTransmit(self, "rust") end
function Vehicle.methods:setRust(r) check(type(r) == "number" and r >= 0 and r <= 1, "setRust(0 à 1)"); self._rust = r end
function Vehicle.methods:setAlarmed(b) self._alarmed = b == true end
function Vehicle.methods:getVehicleTowing() return self._towing end
function Vehicle.methods:getVehicleTowedBy() return self._towedBy end

-- Point d'une attache dans le monde : origine + attache tournée du lacet (lacet 0 : +Z du véhicule vers le sud ;
-- +X du véhicule = gauche).
local function attachWorld(v, name)
    local g = VEHICLE_GEOM[v._script]
    local a = g and g.att[name]
    if not a then return nil end
    local t = math.rad(v._yaw)
    local ax, az = a.offset[1], a.offset[3]
    return v._x + ax * math.cos(t) + az * math.sin(t), v._y - ax * math.sin(t) + az * math.cos(t), a.offset[2]
end
-- Coins de la boîte extents (centrée sur centerOfMassOffset), dans le monde.
local function vehicleCorners(v)
    local g = VEHICLE_GEOM[v._script]
    local t = math.rad(v._yaw)
    local out = {}
    for _, c in ipairs({ { 1, 1 }, { -1, 1 }, { -1, -1 }, { 1, -1 } }) do
        local lx = g.com[1] + c[1] * g.extents[1] / 2
        local lz = g.com[3] + c[2] * g.extents[3] / 2
        table.insert(out, { v._x + lx * math.cos(t) + lz * math.sin(t), v._y - lx * math.sin(t) + lz * math.cos(t) })
    end
    return out
end
local function polysOverlap(a, b)   -- séparation sur les axes des côtés (deux rectangles)
    for _, poly in ipairs({ a, b }) do
        for i = 1, 4 do
            local p1, p2 = poly[i], poly[i % 4 + 1]
            local nx, ny = p2[2] - p1[2], p1[1] - p2[1]
            local amin, amax, bmin, bmax = math.huge, -math.huge, math.huge, -math.huge
            for _, q in ipairs(a) do local d = q[1] * nx + q[2] * ny; amin = math.min(amin, d); amax = math.max(amax, d) end
            for _, q in ipairs(b) do local d = q[1] * nx + q[2] * ny; bmin = math.min(bmin, d); bmax = math.max(bmax, d) end
            if amax <= bmin or bmax <= amin then return false end
        end
    end
    return true
end
local function insidePoly(poly, x, y)
    local sgn = nil
    for i = 1, 4 do
        local p1, p2 = poly[i], poly[i % 4 + 1]
        local c = (p2[1] - p1[1]) * (y - p1[2]) - (p2[2] - p1[2]) * (x - p1[1])
        if sgn == nil then sgn = c >= 0 elseif (c >= 0) ~= sgn then return false end
    end
    return true
end
-- BaseVehicle.canAttachTrailer(@0-446) : pas déjà attelés, attaches présentes, canAttach des deux côtés, à peu près
-- alignés (|cos| >= 0,6), distance des attaches < 1 case si un des noms contient « Trailer » (sinon < 2).
function Vehicle.methods:canAttachTrailer(other, a, b)
    check(other and other.__class == Vehicle and type(a) == "string" and type(b) == "string", "canAttachTrailer(véhicule, attache, attache)")
    if HITCH_REFUSED then return false end
    if self._towing or self._towedBy or other._towing or other._towedBy then return false end
    local ga, gb = VEHICLE_GEOM[self._script], VEHICLE_GEOM[other._script]
    if not (ga and gb and ga.att[a] and gb.att[b]) then return false end
    if ga.att[a].canAttach and ga.att[a].canAttach ~= b then return false end
    if gb.att[b].canAttach and gb.att[b].canAttach ~= a then return false end
    if math.abs(math.cos(math.rad(self._yaw - other._yaw))) < 0.6 then return false end
    local x1, y1, h1 = attachWorld(self, a)
    local x2, y2, h2 = attachWorld(other, b)
    local d2 = (x1 - x2) ^ 2 + (y1 - y2) ^ 2 + (h1 - h2) ^ 2
    local trailer = self._script:find("Trailer") or other._script:find("Trailer")
    return d2 < (trailer and 1 or 4)
end
-- BaseVehicle.addPointConstraint(joueur, véhicule, attache, attache) : ne vérifie PAS canAttachTrailer ; avec un
-- joueur, il doit être à 10 cases au plus ; sur le serveur, VehicleManager.attachTowing note l'attelage et envoie
-- VehicleTowingAttach à tous les joueurs connectés.
function Vehicle.methods:addPointConstraint(player, other, a, b)
    check(other and other.__class == Vehicle and type(a) == "string" and type(b) == "string", "addPointConstraint(joueur, véhicule, attache, attache)")
    local proc = self._proc
    if proc.kind == "client" then table.insert(VEHICLE_ERRORS, "attelage fait chez un joueur") end
    if player ~= nil then table.insert(VEHICLE_ERRORS, "attelage avec un joueur (contrôle de distance)") end
    self._towing, other._towedBy = other, self
    self._towAtt = { a, b }
    if proc.kind == "server" then
        proc.towed = proc.towed or {}
        proc.towed[self._id] = other._id
        for _, cl in ipairs(CLIENTS) do table.insert(cl.inbox, { kind = "towing", a = self._id, b = other._id }) end
    end
end

function VPart.methods:getId() return self._id end
function VPart.methods:getInventoryItem() return self._item end
function VPart.methods:getCondition() return self._cond end
function VPart.methods:setCondition(n)
    check(type(n) == "number" and n >= 0 and n <= 100, "VehiclePart:setCondition(0 à 100)")
    self._cond = n
end
function VPart.methods:getContainerCapacity() return self._capacity end
function VPart.methods:getContainerContentAmount() return self._amount end
function VPart.methods:setContainerContentAmount(n)
    check(type(n) == "number" and n >= 0 and n <= self._capacity, "setContainerContentAmount(0 à la capacité)")
    self._amount = n
end
function VPart.methods:getDoor() return self._door end
function VDoor.methods:setOpen(b) self._open = b == true end
function VDoor.methods:setLocked(b) self._locked = b == true end
function VDoor.methods:setLockBroken(b) self._broken = b == true end
function VDoor.methods:isLocked() return self._locked end
function PartItem.methods:setUsedDelta(d) check(type(d) == "number" and d >= 0 and d <= 1, "setUsedDelta(0 à 1)"); self._delta = d end
function PartItem.methods:getUsedDelta() return self._delta end

-- Pièces d'un véhicule du convoi à sa création (briques vanilla de KV_Convoy.txt) ; addVehicleDebug les met en bon
-- état (setGeneralPartCondition(1.3, 10)), essence et batterie au hasard, portes verrouillées une fois sur deux
-- (Vehicles.Create.Door, LockedCar par défaut), alarme possible.
local function makeParts(proc, full)
    local g = VEHICLE_GEOM[full]
    local parts = {}
    local function add(id, extra)
        local part = VPart.make({ _id = id, _cond = 100, _item = PartItem.make({ _delta = 1 }) })
        for k, v in pairs(extra or {}) do part[k] = v end
        table.insert(parts, part)
        return part
    end
    if not g then return parts end
    for _, w in ipairs(g.wheels) do add("Tire" .. w); add("Suspension" .. w) end
    if full:find("Tractor") then
        for _, w in ipairs(g.wheels) do add("Brake" .. w) end
        for _, id in ipairs({ "Engine", "Muffler", "EngineDoor", "Heater", "GloveBox", "SeatFrontLeft", "SeatFrontRight",
                              "Windshield", "WindowFrontLeft", "WindowFrontRight", "Radio", "HeadlightLeft", "HeadlightRight",
                              "HeadlightRearLeft", "HeadlightRearRight", "TruckBed" }) do add(id) end
        add("GasTank", { _capacity = 100, _amount = proc:rand(100) })
        add("Battery", { _item = PartItem.make({ _delta = proc:rand(100) / 100 }) })
        local locked = true      -- le pire cas de Vehicles.Create.Door : verrouillées
        add("DoorFrontLeft", { _door = VDoor.make({ _locked = locked, _open = false }) })
        add("DoorFrontRight", { _door = VDoor.make({ _locked = locked, _open = false }) })
        table.insert(parts, VPart.make({ _id = "PassengerCompartment", _cond = 100 }))   -- sans objet
    end
    return parts
end

---------------------------------------------------------------------------------------------------
-- Le jeu simulé : processus, réseau, carte, objets.
local NEXT_ID = 0
local newMenu   -- menus du clic droit (plus bas)
local function newId() NEXT_ID = NEXT_ID + 1; return NEXT_ID end

-- Conteneurs des tuiles (propriété « container » des fichiers de tuiles du jeu, vérifiée avec
-- python3 -I dev/pz_tiles.py '<motif>' --props) : de toutes les tuiles posées par le site, seules celles-ci en ont.
-- La tente (camping_04_96 à _103) n'en a qu'un, sur _100 ; chaque case des abris en bâche a le sien (« shelter »).
local SPRITE_CONTAINER = {
    location_military_generic_01_0 = "militarycrate", location_military_generic_01_1 = "militarycrate",
    camping_04_100 = "tent", camping_04_119 = "tent", camping_04_4 = "tent", camping_04_23 = "tent",
    location_military_generic_01_22 = "militarylocker", location_military_generic_01_23 = "militarylocker",
    location_military_generic_01_30 = "militarylocker", location_military_generic_01_31 = "militarylocker",
    location_restaurant_generic_01_16 = "restaurantdisplay", location_restaurant_generic_01_17 = "restaurantdisplay",
    location_restaurant_generic_01_18 = "restaurantdisplay", location_restaurant_generic_01_19 = "restaurantdisplay",
    camping_03_8 = "shelter", camping_03_9 = "shelter", camping_03_14 = "shelter", camping_03_15 = "shelter",
}

local Sprite = Class("IsoSprite")
function Sprite.methods:getName() return self._name end

local Container = Class("ItemContainer")
local Item = Class("InventoryItem")
local HandWeapon = Class("HandWeapon", Item)
local IsoObject = Class("IsoObject")
local IsoTree = Class("IsoTree", IsoObject)
local Square = Class("IsoGridSquare")
local Zombie = Class("IsoZombie")
local Player = Class("IsoPlayer")

local function newContainer(proc, kind, owner)
    return Container.make({ _proc = proc, _items = {}, _type = kind, _explored = false, _owner = owner, _id = newId() })
end

function Container.methods:getType() return self._type end
function Container.methods:setType(t) self._type = t end
function Container.methods:setExplored(b) self._explored = b end
function Container.methods:isExplored() return self._explored end
function Container.methods:getItems() return list(self._items) end

local makeItem -- défini plus bas
function Container.methods:AddItem(x)
    local item = x
    if type(x) == "string" then
        item = makeItem(self._proc, x)
        if not item then return nil end
    end
    if item._container then item._container:DoRemoveItem(item) end
    table.insert(self._items, item)
    item._container = self
    return item
end
function Container.methods:DoRemoveItem(item)
    for i, it in ipairs(self._items) do
        if it == item then table.remove(self._items, i); item._container = nil; return end
    end
end
local function collectRecurse(c, fullType, out)
    for _, it in ipairs(c._items) do
        if it._fullType == fullType then table.insert(out, it) end
        if it._inv then collectRecurse(it._inv, fullType, out) end
    end
    return out
end
function Container.methods:getAllTypeRecurse(fullType)
    check(fullType:find("%.") ~= nil, "getAllTypeRecurse doit recevoir le nom complet")
    return list(collectRecurse(self, fullType, {}))
end
function Container.methods:containsTypeRecurse(fullType)
    check(fullType:find("%.") ~= nil, "containsTypeRecurse doit recevoir le nom complet")
    return #collectRecurse(self, fullType, {}) > 0
end

function makeItem(proc, fullType)
    local known = MOD_ITEMS[fullType] or (GAME_ITEMS == nil) or GAME_ITEMS[fullType]
    if not known then return nil end -- le jeu rend nil pour un objet inconnu
    local s = MOD_ITEMS[fullType] or {}
    local cls = (s.ItemType == "base:weapon") and HandWeapon or Item
    local it = cls.make({ _proc = proc, _id = newId(), _fullType = fullType, _md = {},
        _ammo = 0, _maxAmmo = tonumber(s.MaxAmmo or "0") or 0,
        _condMax = tonumber(s.ConditionMax or "10") or 10 })
    it._cond = it._condMax
    proc.created = proc.created or {}
    table.insert(proc.created, it)
    return it
end
function Item.methods:getFullType() return self._fullType end
function Item.methods:getType() return self._fullType:match("%.(.+)$") end
function Item.methods:getModData() return self._md end
function Item.methods:hasModData() return next(self._md) ~= nil end -- le jeu : table non vide
function Item.methods:getID() return self._id end
function Item.methods:getContainer() return self._container end
function Item.methods:getCurrentAmmoCount() return self._ammo end
function Item.methods:setCurrentAmmoCount(n) self._ammo = n end
function Item.methods:getMaxAmmo() return self._maxAmmo end
function Item.methods:getCondition() return self._cond end
function Item.methods:setCondition(n) self._cond = n end
function Item.methods:getConditionMax() return self._condMax end
function Item.methods:isActivated() return self._act == true end
function Item.methods:setActivated(b) self._act = b == true end
-- HandWeapon : modèle en main, dégâts, sons (stubs Umbrella HandWeapon, lus par test_blade.lua)
function HandWeapon.methods:getWeaponSprite() return self._wsprite end
function HandWeapon.methods:setWeaponSprite(v) check(type(v) == "string", "setWeaponSprite(nom)"); self._wsprite = v end
for _, m in ipairs({ "setMinDamage", "setMaxDamage", "setCriticalChance", "setDoorDamage", "setTreeDamage" }) do
    HandWeapon.methods[m] = function(self, v) check(type(v) == "number", m .. "(nombre)"); self["_" .. m] = v end
end
for _, m in ipairs({ "setSwingSound", "setZombieHitSound", "setImpactSound", "setDoorHitSound", "setHitFloorSound" }) do
    HandWeapon.methods[m] = function(self, v) check(type(v) == "string", m .. "(nom)"); self["_" .. m] = v end
end

-- Objets de la carte
local function newObject(proc, sq, sprite, cls)
    return (cls or IsoObject).make({ _proc = proc, _sq = sq, _sprite = Sprite.make({ _name = sprite }),
        _md = {}, _containers = {}, _id = newId() })
end
function IsoObject.methods:getSprite() return self._sprite end
function IsoObject.methods:setSprite(spr)
    check(type(spr) == "table" and spr.__class == Sprite, "setSprite(IsoSprite) attendu (getSprite(nom))")
    self._sprite = spr
end
function IsoObject.methods:RemoveAttachedAnims() self._anims = {} end
function IsoObject.methods:AttachExistingAnim(spr, ox, oy, loop, hold, del, zb)
    check(type(spr) == "table" and spr.__class == Sprite, "AttachExistingAnim : IsoSprite attendu")
    check(ox == 0 and oy == 0 and loop == false and hold == 0 and del == false and zb == 0.0,
        "AttachExistingAnim(sprite, 0, 0, false, 0, false, 0.0) comme shovelGround")
    self._anims = self._anims or {}
    table.insert(self._anims, spr._name)
end
function IsoObject.methods:transmitUpdatedSpriteToClients()
    local proc = self._proc
    if proc.kind ~= "server" then return end
    local sq = self._sq
    for _, cl in ipairs(CLIENTS) do
        table.insert(cl.inbox, { kind = "sprite", x = sq._x, y = sq._y, z = sq._z, id = self._id, sprite = self._sprite._name,
            anims = deepcopy(self._anims or {}) })
    end
end
function IsoObject.methods:getModData() return self._md end
-- IsoObject.setSpriteModelName (soucoupe et props, lot « soucoupe ») : un bloc « spriteModel » des scripts du mod
function IsoObject.methods:setSpriteModelName(name)
    check(type(name) == "string" and MOD_SPRITE_MODELS[name], "setSpriteModelName : modèle de sprite inconnu " .. tostring(name))
    self._spriteModel = name
end
function IsoObject.methods:getSpriteModelName() return self._spriteModel end
function IsoObject.methods:hasModData() return next(self._md) ~= nil end -- IsoObject.hasModData : table non vide
function IsoObject.methods:getSquare() return self._sq end
function IsoObject.methods:getContainer() return self._containers[1] end
function IsoObject.methods:getContainerCount() return #self._containers end
function IsoObject.methods:getContainerByIndex(i) return self._containers[i + 1] end
function IsoObject.methods:createContainersFromSpriteProperties()
    if #self._containers > 0 then return end
    local kind = SPRITE_CONTAINER[self._sprite._name]
    if kind then table.insert(self._containers, newContainer(self._proc, kind, self)) end
end
function IsoObject.methods:transmitCompleteItemToClients()
    local proc = self._proc
    if proc.kind ~= "server" then return end -- ne fait rien en solo ni chez un joueur
    proc.transmitted = (proc.transmitted or 0) + 1
    local sq = self._sq
    local data = { sprite = self._sprite._name, containers = {}, spriteModel = self._spriteModel, md = deepcopy(self._md) }
    for _, c in ipairs(self._containers) do
        local items = {}
        for _, it in ipairs(c._items) do table.insert(items, { t = it._fullType, id = it._id, ammo = it._ammo }) end
        table.insert(data.containers, { type = c._type, explored = c._explored, items = items, id = c._id })
    end
    for _, cl in ipairs(CLIENTS) do
        table.insert(cl.inbox, { kind = "addObject", x = sq._x, y = sq._y, z = sq._z, data = deepcopy(data), id = self._id })
    end
end
-- IsoObject.transmitModData (Umbrella IsoObject.lua:1492 ; server/ClientCommands.lua l. 85 et 332) : sur un serveur, le
-- ModData de l'objet part chez les joueurs ; ne fait rien en solo
function IsoObject.methods:transmitModData()
    local proc = self._proc
    proc.modDataSent = (proc.modDataSent or 0) + 1
    if proc.kind ~= "server" then return end
    local sq = self._sq
    for _, cl in ipairs(CLIENTS) do
        table.insert(cl.inbox, { kind = "objModData", x = sq._x, y = sq._y, z = sq._z, id = self._id, md = deepcopy(self._md) })
    end
end
function IsoObject.methods:addItemToObjectSurface(fullType)
    -- le jeu : ItemSpawner.spawnItem → case:AddWorldInventoryItem(objet, x, y, z) (envoyé sur un serveur)
    local item = makeItem(self._proc, fullType)
    if not item then return nil end
    self._sq:AddWorldInventoryItem(item, 0.5, 0.5, 0.3)
    return item
end

-- Menus du clic droit
newMenu = function()
    local m = { __menu = true, _options = {} }
    function m:addOption(name, target, fn, ...)
        check(type(name) == "string", "addOption : nom attendu")
        local o = { name = name, target = target, onSelect = fn, params = { ... } }
        table.insert(self._options, o)
        return o
    end
    function m:addSubMenu(option, sub)
        check(type(option) == "table" and sub and sub.__menu, "addSubMenu(option, menu) attendu")
        option.subMenu = sub
    end
    return m
end

-- Cases
local function newSquare(proc, x, y, z)
    local sq = Square.make({ _proc = proc, _x = x, _y = y, _z = z, _objects = {}, _items = {}, _outside = true, _md = {} })
    return sq
end
function Square.methods:getX() return self._x end
function Square.methods:getModData() return self._md end
function Square.methods:hasModData() return next(self._md) ~= nil end -- IsoGridSquare.hasModData : table non vide
function Square.methods:disableErosion() self._erosionOff = true end
function Square.methods:getVehicleContainer()
    for _, v in ipairs(self._proc.vehicles or {}) do
        if v._geom then
            if v._inWorld ~= false and insidePoly(v._corners or vehicleCorners(v), self._x + 0.5, self._y + 0.5) then return v end
        elseif self._x >= v._x0 and self._x <= v._x1 and self._y >= v._y0 and self._y <= v._y1 then return v end
    end
    return nil
end
function Square.methods:getY() return self._y end
function Square.methods:getZ() return self._z end
function Square.methods:getFloor() return self._objects[1] end
function Square.methods:getObjects() return list(self._objects) end
function Square.methods:isOutside() return self._outside end
function Square.methods:isFree(b)
    for i, o in ipairs(self._objects) do
        if i > 1 and o._solid then return false end
    end
    return true
end
function Square.methods:AddTileObject(obj, index)
    obj._sq = self
    table.insert(self._objects, obj)
    self._proc.added = (self._proc.added or 0) + 1
end
function Square.methods:RemoveTileObject(obj)
    for i, o in ipairs(self._objects) do
        if o == obj then table.remove(self._objects, i); return i - 1 end
    end
    return -1
end
function Square.methods:transmitRemoveItemFromSquare(obj)
    local idx = self:RemoveTileObject(obj)
    if idx < 0 then return -1 end
    if self._proc.kind == "server" then
        for _, cl in ipairs(CLIENTS) do
            table.insert(cl.inbox, { kind = "removeObject", x = self._x, y = self._y, z = self._z, id = obj._id })
        end
    end
    return idx
end
function Square.methods:AddWorldInventoryItem(item, x, y, h)
    if type(item) == "string" then item = makeItem(self._proc, item) end
    if not item then return nil end
    table.insert(self._items, item)
    item._world = self
    if self._proc.kind == "server" then
        for _, cl in ipairs(CLIENTS) do
            table.insert(cl.inbox, { kind = "worldItem", x = self._x, y = self._y, z = self._z, t = item._fullType, id = item._id })
        end
    end
    return item
end

-- La carte d'un processus : seules les cases « chargées » existent.
local function newWorld()
    return { squares = {} }
end
local function key(x, y, z) return x .. "," .. y .. "," .. z end

-- Charge une zone (rectangle x0..x1, y0..y1) : herbe, quelques arbres et buissons ; LoadGridsquare pour chaque case
-- chargée (comme IsoChunk.doLoadGridsquare). FLOOR_AT(x, y) peut imposer un sol (route existante, plancher).
local FLOOR_AT = nil
local function loadRect(proc, x0, y0, x1, y1)
    for x = x0, x1 do
        for y = y0, y1 do
            local k = key(x, y, 0)
            if not proc.world.squares[k] then
                local sq = newSquare(proc, x, y, 0)
                sq._objects[1] = newObject(proc, sq, (FLOOR_AT and FLOOR_AT(x, y)) or ("blends_natural_01_" .. (16 + (x + y) % 16)))
                if (x * 7 + y * 3) % 11 == 0 then
                    local tree = newObject(proc, sq, "e_americanholly_1_" .. (x % 4), IsoTree); tree._solid = true
                    table.insert(sq._objects, tree)
                elseif (x + y * 5) % 13 == 0 then
                    table.insert(sq._objects, newObject(proc, sq, "f_bushes_1_" .. (y % 8)))
                elseif (x * 3 + y) % 17 == 0 then
                    table.insert(sq._objects, newObject(proc, sq, "blends_grassoverlays_01_" .. (x % 8)))
                end
                for i, o in ipairs(sq._objects) do o._id = "map:" .. k .. ":" .. i end -- même objet chez tous
                proc.world.squares[k] = sq
                proc:fire("LoadGridsquare", sq)
            end
        end
    end
end
local function loadArea(proc, cx, cy, r) loadRect(proc, cx - r, cy - r, cx + r, cy + r) end

local function playerBuilt(proc, x, y)
    local sq = proc.world.squares[key(x, y, 0)]
    local o = newObject(proc, sq, "carpentry_01_16")
    o._solid = true
    table.insert(sq._objects, o)
    return o
end

-- Zombies
function Zombie.methods:getOutfitName() return self._outfit end

-- Joueurs
local function newPlayer(proc, username, x, y, onlineID, num)
    local p = Player.make({ _proc = proc, _user = username, _x = x + 0.5, _y = y + 0.5, _z = 0,
        _onlineID = onlineID or 0, _num = num or 0, _said = {}, _halo = {} })
    p._inv = newContainer(proc, "none", p)
    return p
end
function Player.methods:getX() return self._x end
function Player.methods:getY() return self._y end
function Player.methods:getZ() return self._z end
function Player.methods:getInventory() return self._inv end
function Player.methods:getUsername() return self._user end
function Player.methods:getOnlineID() return self._onlineID end
function Player.methods:getPlayerNum() return self._num end
function Player.methods:Say(text) table.insert(self._said, text) end
-- Lame du Visiteur (KV_Blade*.lua) : objets en main, état du joueur
function Player.methods:isDead() return false end
function Player.methods:getPrimaryHandItem() return self._primary end
function Player.methods:getSecondaryHandItem() return self._secondary end
function Player.methods:isHandItem(it) return it ~= nil and (it == self._primary or it == self._secondary) end
function Player.methods:isLocalPlayer() return self._proc.kind ~= "server" end
function Player.methods:resetEquippedHandsModels() end
-- Rôles du joueur (B42 : IsoPlayer.getRole, Role.hasCapability, Capability.AddItem / UseBrushToolManager ; Umbrella)
local Role = Class("Role")
function Role.methods:hasCapability(cap) check(cap ~= nil, "hasCapability(nil)"); return self._caps[cap] == true end
function Player.methods:getRole() return Role.make({ _caps = self._caps or {} }) end

local TRANSLATIONS_USED = {} -- clés de traduction demandées par le mod (getText, notes de carte)
local SPRITES_ASKED = {}     -- tuiles demandées par le mod (getSprite)

---------------------------------------------------------------------------------------------------
-- Carte du monde (symboles) : MapItem.getSingleton() → symboles ; UIWorldMap:getAPIv3():getSymbolsAPIv2().
local MapItemC = Class("MapItem")
local UIWorldMapC = Class("UIWorldMap")
local UIWorldMapV3C = Class("UIWorldMapV3")
local SymbolsV2 = Class("WorldMapSymbolsV2")
local SymbolC = Class("WorldMapBaseSymbolV2")
function SymbolC.methods:setRGBA(r, g, b, a) self._rgba = { r, g, b, a } end
function SymbolC.methods:setAnchor(x, y) self._anchor = { x, y } end
function SymbolC.methods:setScale(s) self._scale = s end
function SymbolC.methods:isTexture() return self._kind == "texture" end
function SymbolC.methods:isText() return self._kind == "text" end
function SymbolC.methods:getWorldX() return self._x end
function SymbolC.methods:getWorldY() return self._y end
function UIWorldMapC.methods:getAPIv3() self._api = self._api or UIWorldMapV3C.make({ _ui = self }); return self._api end
function UIWorldMapV3C.methods:setMapItem(mi) self._mi = mi end
function UIWorldMapV3C.methods:getSymbolsAPIv2()
    check(self._mi ~= nil, "getSymbolsAPIv2 sans setMapItem : le jeu planterait (symbols nul)")
    return SymbolsV2.make({ _list = self._mi._symbols })
end
function SymbolsV2.methods:addTexture(id, x, y)
    check(MAP_SYMBOLS == nil or MAP_SYMBOLS[id], "symbole de carte inconnu du jeu : " .. tostring(id))
    local s = SymbolC.make({ _kind = "texture", _id = id, _x = x, _y = y })
    table.insert(self._list, s)
    return s
end
-- Le jeu (WorldMapSymbols.addTranslatedText / addUntranslatedText → addText(texte, translated, ...)) :
-- « translated » = texte déjà traduit, affiché tel quel ; « untranslated » = clé, traduite à l'affichage
-- (WorldMapTextSymbol.getTranslatedText : Translator.getText(texte) quand translated est faux).
function SymbolsV2.methods:addTranslatedText(text, layer, x, y)
    local s = SymbolC.make({ _kind = "text", _text = text, _translated = true, _layer = layer, _x = x, _y = y })
    table.insert(self._list, s)
    return s
end
function SymbolsV2.methods:addUntranslatedText(text, layer, x, y)
    TRANSLATIONS_USED[text] = true
    local s = SymbolC.make({ _kind = "text", _text = text, _translated = false, _layer = layer, _x = x, _y = y })
    table.insert(self._list, s)
    return s
end
function SymbolC.methods:getTranslatedText()
    if self._translated then return self._text end
    return "<traduit:" .. self._text .. ">"
end
function SymbolsV2.methods:getSymbolCount() return #self._list end
function SymbolsV2.methods:getSymbolByIndex(i) return self._list[i + 1] end

---------------------------------------------------------------------------------------------------
-- Infobulles du jeu (ObjectTooltip, sa mise en page) : ISToolTipInv:render appelle deux fois
-- self.item:DoTooltip(self.tooltip) (mesure puis dessin) ; InventoryItem.DoTooltip pose ses lignes puis
-- tooltip:setHeight(y + 5). Les lignes ajoutées par le mod passent par beginLayout / addItem / setLabel / setValue /
-- render / endLayout (CFarmingSystem.lua).
local TooltipC = Class("ObjectTooltip")
local LayoutC = Class("ObjectTooltip.Layout")
local LayoutItemC = Class("ObjectTooltip.LayoutItem")
function TooltipC.methods:getHeight() return self._h end
function TooltipC.methods:setHeight(h) self._h = h end
function TooltipC.methods:beginLayout()
    check(self._open == nil, "beginLayout deux fois sans endLayout")
    self._open = LayoutC.make({ _items = {} })
    return self._open
end
function TooltipC.methods:endLayout(l)
    check(self._open == l, "endLayout d'une autre mise en page")
    self._open = nil
end
function LayoutC.methods:addItem() local it = LayoutItemC.make({}); table.insert(self._items, it); return it end
function LayoutC.methods:render(left, top, ui)
    check(type(left) == "number" and type(top) == "number" and ui.__class == TooltipC, "Layout:render(gauche, haut, tooltip)")
    for _, it in ipairs(self._items) do table.insert(ui._rows, { label = it._label, value = it._value, y = top }) end
    return top + 14 * #self._items
end
function LayoutItemC.methods:setLabel(t, r, g, b, a)
    check(type(t) == "string" and type(a) == "number", "setLabel(texte, r, g, b, a)")
    self._label = t
end
function LayoutItemC.methods:setValue(t, r, g, b, a)
    check(type(t) == "string" and type(a) == "number", "setValue(texte, r, g, b, a)")
    self._value = t
end
function Item.methods:DoTooltip(tooltip)
    tooltip._rows = {}
    tooltip._gameLines = (tooltip._gameLines or 0) + 1
    tooltip:setHeight(100)
end

---------------------------------------------------------------------------------------------------
-- Processus
local Process = {}
Process.__index = Process

local TICKS_PER_MINUTE = 10 -- OnTick par minute de jeu dans ce banc (serveur : 10 par seconde, 2,5 s par minute)
local SANDBOX = {}       -- options de partie (SandboxVars.KnoxVisitor), communes à tous les processus
local MAP_ALLOWED = true -- option du serveur « carte du monde »

local ALL_PROCS = {}
local function newProcess(kind, name)
    local p = setmetatable({ kind = kind, name = name, handlers = {}, moddata = {}, world = newWorld(),
        hours = 7 * 24 + 9, inbox = {}, players = {}, logs = {}, zombies = {}, seed = 12345, loaded = {},
        worldSeed = "KnoxBench1993", saveName = "30-11-2026_21-04-11",
        mapItem = MapItemC.make({ _symbols = {} }) }, Process)
    table.insert(ALL_PROCS, p)
    return p
end

function Process:fire(event, ...)
    for _, f in ipairs(self.handlers[event] or {}) do f(...) end
end

function Process:rand(a, b)
    self.seed = (self.seed * 1103515245 + 12345) % 2147483648
    local r = self.seed / 2147483648
    if b == nil then return math.floor(r * a) end
    return a + math.floor(r * (b - a))
end

local KNOWN_EVENTS = {
    OnWeaponHitCharacter = true, OnTick = true, OnZombieDead = true, OnInitGlobalModData = true, OnGameStart = true,
    OnEquipPrimary = true, OnWeaponSwingHitPoint = true, OnPreDistributionMerge = true, EveryOneMinute = true,
    EveryTenMinutes = true, OnClientCommand = true, OnServerCommand = true, LoadGridsquare = true,
    -- autres lots (noms vérifiés par leurs bancs : test_blade.lua, test_core.lua, test_saucer.lua ; LuaEventManager)
    OnInitWorld = true, OnLoadedTileDefinitions = true, OnKeyPressed = true, OnPlayerUpdate = true,
    OnEquipSecondary = true, OnObjectAboutToBeRemoved = true, OnFillWorldObjectContextMenu = true,
}

-- Sources du mod (une copie modifiée pour les mutations).
local SOURCES = {}
local FILE_ORDER = {}
do
    for _, dir in ipairs({ "shared", "client", "server" }) do
        for _, path in ipairs(listFiles(MEDIA .. "/lua/" .. dir)) do
            local rel = path:sub(#(MEDIA .. "/lua/" .. dir .. "/") + 1)
            -- Tous les fichiers du mod, ceux des autres lots compris (Lame, soucoupe et props, Coeur) : intégration
            -- 0.1.0. Leurs détails ont leurs propres bancs (dev/test_blade.lua, test_saucer.lua, test_core.lua) ; un
            -- scénario peut démarrer un processus sans certains fichiers (Process.without) pour essayer les replis.
            if not rel:find("^Translate/") then
                SOURCES[dir .. "/" .. rel] = readFile(path)
                table.insert(FILE_ORDER, { dir = dir, rel = rel, key = dir .. "/" .. rel })
            end
        end
    end
end
local PATCHED = nil -- { [clé] = source modifiée }
local function source(k) return (PATCHED and PATCHED[k]) or SOURCES[k] end

function Process:makeEnv()
    local p = self
    local env = {}
    env._G = env
    for _, k in ipairs({ "type", "tonumber", "tostring", "pairs", "ipairs", "select", "error", "assert", "pcall",
                         "setmetatable", "getmetatable", "rawget", "rawset", "unpack" }) do env[k] = _G[k] end
    env.unpack = table.unpack
    env.string = { sub = string.sub, format = string.format, find = string.find, match = string.match,
                   gsub = string.gsub, len = string.len, lower = string.lower, upper = string.upper,
                   rep = string.rep, byte = string.byte, char = string.char, gmatch = string.gmatch }
    env.table = { insert = table.insert, concat = table.concat, sort = table.sort,
        -- revue M-3 : table.remove(t, 1) sur une longue table décale tous les éléments (Kahlua TableLib.remove) ; compté
        remove = function(t, pos)
            if pos == 1 and #t > 256 then p.headRemovals = (p.headRemovals or 0) + 1 end
            if pos == nil then return table.remove(t) end
            return table.remove(t, pos)
        end }
    env.math = {}
    for k, v in pairs(math) do env.math[k] = v end
    env.math.random, env.math.randomseed = nil, nil -- absents de Kahlua
    env.print = function(...)
        local t = {}
        for i = 1, select("#", ...) do t[i] = tostring((select(i, ...))) end
        table.insert(p.logs, table.concat(t, " "))
    end
    env.isClient = function() return p.kind == "client" end
    env.isServer = function() return p.kind == "server" end
    env.getDebug = function() return p.debug == true end
    env.ZombRand = function(a, b) return p:rand(a, b) end
    -- WorldGenParams.INSTANCE (zombie/iso/worldgen/WorldGenParams, exposé : MainScreen.lua l. 672) : getSeedString, et
    -- getSeed() = hashCode() Java de la chaîne (setSeedString @0-13), entier signé de 32 bits ; getWorld():getWorld() =
    -- nom de la sauvegarde (IsoWorld.getWorld)
    env.WorldGenParams = { INSTANCE = setmetatable({}, { __index = function(_, k)
        if k == "getSeedString" then return function() return p.worldSeed end end
        if k == "getSeed" then return function()
            local h = 0
            for i = 1, #(p.worldSeed or "") do h = (h * 31 + string.byte(p.worldSeed, i)) % 4294967296 end
            if h >= 2147483648 then h = h - 4294967296 end
            return h
        end end
        error("API absente du jeu simulé : WorldGenParams:" .. tostring(k), 2)
    end }) }
    env.getWorld = function()
        return setmetatable({}, { __index = function(_, k)
            if k == "getWorld" then return function() return p.saveName end end
            error("API absente du jeu simulé : IsoWorld:" .. tostring(k), 2)
        end })
    end
    env.instanceof = function(o, name) return instanceOf(o, name) end
    env.SandboxVars = { KnoxVisitor = SANDBOX, Map = { AllowWorldMap = MAP_ALLOWED } }
    env.Events = setmetatable({}, { __index = function(t, k)
        if not KNOWN_EVENTS[k] then error("événement inconnu du banc (à vérifier dans le jeu) : " .. tostring(k), 2) end
        local e = { Add = function(f) p.handlers[k] = p.handlers[k] or {}; table.insert(p.handlers[k], f) end,
                    Remove = function() end }
        rawset(t, k, e)
        return e
    end })
    env.ModData = {
        getOrCreate = function(k)
            p.moddata[k] = p.moddata[k] or {}
            return p.moddata[k]
        end,
        exists = function(k) return p.moddata[k] ~= nil end,
        get = function(k) return p.moddata[k] end,
    }
    env.getGameTime = function() return { getWorldAgeHours = function() return p.hours end } end
    env.getCell = function()
        return {
            getGridSquare = function(_, x, y, z) return p.world.squares[key(x, y, z)] end,
            -- IsoCell.getProcessIsoObjects (Coeur du Visiteur : générateurs chargés) ; aucun générateur ici
            getProcessIsoObjects = function() return list(p.processObjects or {}) end,
            addLamppost = function() end, removeLamppost = function() end,
        }
    end
    env.instanceItem = function(t) return makeItem(p, t) end
    env.getScriptManager = function()
        return { FindItem = function(_, t) return (MOD_ITEMS[t] or GAME_ITEMS == nil or GAME_ITEMS[t]) and {} or nil end,
                 getVehicle = function(_, n)
                     local full = n:find("%.") and n or ("Base." .. n)
                     return (MOD_VEHICLES[full] or (GAME_VEHICLES == nil and full:find("^Base%.")) or (GAME_VEHICLES and GAME_VEHICLES[full])) and {} or nil
                 end }
    end
    env.getSprite = function(name)
        check(type(name) == "string", "getSprite(nom) attendu")
        SPRITES_ASKED[name] = true
        if GAME_TILES and not GAME_TILES[name] then return nil end -- le jeu rend nil pour une tuile inconnue
        return Sprite.make({ _name = name })
    end
    env.IsoDirections = { N = { _dir = "N" }, S = { _dir = "S" }, E = { _dir = "E" }, W = { _dir = "W" } }
    env.addVehicleDebug = function(script, dir, skin, sq)
        check(p.kind ~= "client", "addVehicleDebug chez un joueur : véhicule fantôme")
        check(type(script) == "string" and type(dir) == "table" and dir._dir and skin == nil and sq and sq.__class == Square,
            "addVehicleDebug(script, IsoDirections.X, nil, case) attendu")
        local full = script:find("%.") and script or ("Base." .. script)
        check(MOD_VEHICLES[full] or GAME_VEHICLES == nil or GAME_VEHICLES[full], "véhicule inconnu du jeu : " .. script)
        p.vehicles = p.vehicles or {}
        local g = VEHICLE_GEOM[full]
        if g then
            -- véhicule du convoi (0.2.0) : au coin nord-ouest de la case, tourné vers la direction + pi, plus un écart au
            -- hasard de +-0,2 radian (LuaManager.GlobalObject.addVehicleDebug @54-159) ; dans le monde seulement si sa
            -- boîte ne touche pas celle d'un véhicule déjà posé (IsoChunk.doSpawnedVehiclesInInvalidPosition) ; pièces
            -- en bon état, rouille 0 (@212-226)
            local base = ({ N = 180, W = 270, S = 0, E = 90 })[dir._dir]
            local v = Vehicle.make({ _proc = p, _script = full, _dir = dir._dir, _md = {}, _id = newId(), _geom = true,
                                     _x = sq._x, _y = sq._y, _sq = sq, _yaw = (base + p:rand(-11, 12)) % 360, _rust = 0,
                                     _alarmed = true })      -- le pire cas : alarme posée
            v._parts = makeParts(p, full)
            local mine = vehicleCorners(v)
            v._inWorld = not INVALID_PLACE[full]
            for _, o in ipairs(p.vehicles) do
                if o._geom and o._inWorld and polysOverlap(mine, vehicleCorners(o)) then v._inWorld = false end
            end
            if v._inWorld then table.insert(p.vehicles, v) end
            p.spawned = p.spawned or {}
            table.insert(p.spawned, v)
            if p.kind == "server" and v._inWorld then
                -- VehicleManager.sendVehicles : paquet complet (BaseVehicle.save) au passage suivant : état de ce moment-là
                for _, cl in ipairs(CLIENTS) do table.insert(cl.inbox, { kind = "vehicle", script = full, ref = v }) end
            end
            return v
        end
        -- PickUp : environ 2 x 5 cases, dans l'axe de la direction
        local ns = dir._dir == "N" or dir._dir == "S"
        local v = { _script = full, _dir = dir._dir, _md = {}, _id = newId(),
                    _x0 = sq._x - (ns and 0 or 2), _x1 = sq._x + (ns and 1 or 2),
                    _y0 = sq._y - (ns and 2 or 0), _y1 = sq._y + (ns and 2 or 1) }
        function v.getModData(self) return self._md end
        table.insert(p.vehicles, v)
        if p.kind == "server" then
            for _, cl in ipairs(CLIENTS) do table.insert(cl.inbox, { kind = "vehicle", script = full, x0 = v._x0, y0 = v._y0, x1 = v._x1, y1 = v._y1 }) end
        end
        return v
    end
    env.ScriptManager = { instance = { getItem = function(_, t)
        local s = MOD_ITEMS[t]
        if not s then return nil end
        return { getMinDamage = function() return tonumber(s.MinDamage) end,
                 getMaxDamage = function() return tonumber(s.MaxDamage) end,
                 DoParam = function() end }
    end } }
    env.IsoObject = { new = function(sq, sprite, name)
        check(type(sprite) == "string" and type(name) == "string", "IsoObject.new(case, sprite, nom) attendu")
        check(GAME_TILES == nil or GAME_TILES[sprite], "tuile inconnue du jeu : " .. tostring(sprite))
        local o = newObject(p, sq, sprite)
        o._name = name
        if sprite:find("^location_military_generic_01_") or sprite:find("^camping_04_") or
            sprite:find("^fencing_01_9") or sprite == "boulders_0" then o._solid = true end
        return o
    end }
    env.addZombiesInOutfit = function(x, y, z, n, outfit, female)
        check(type(outfit) == "string" and (MOD_OUTFITS[outfit] or GAME_OUTFITS == nil or GAME_OUTFITS[outfit]),
            "tenue de zombie inconnue : " .. tostring(outfit))
        check(type(female) == "number" and female >= 0 and female <= 100, "femaleChance : nombre de 0 à 100")
        local made = {}
        for _ = 1, n do
            local zb = Zombie.make({ _x = x, _y = y, _z = z, _outfit = outfit, _female = female, _ghost = p.kind == "client" })
            table.insert(p.zombies, zb)
            table.insert(made, zb)
            if p.kind == "server" then
                for _, cl in ipairs(CLIENTS) do table.insert(cl.inbox, { kind = "zombie", x = x, y = y, outfit = outfit }) end
            end
        end
        return list(made)
    end
    env.sendAddItemToContainer = function(c, item)
        if p.kind ~= "server" then return end
        for _, cl in ipairs(CLIENTS) do
            table.insert(cl.inbox, { kind = "addItem", owner = c._owner, cid = c._id, t = item._fullType, id = item._id,
                ammo = item._ammo })
        end
    end
    env.sendRemoveItemFromContainer = function(c, item)
        if p.kind ~= "server" then return end
        for _, cl in ipairs(CLIENTS) do table.insert(cl.inbox, { kind = "removeItem", id = item._id }) end
    end
    env.syncHandWeaponFields = function(player, item)
        if p.kind ~= "server" then return end
        p.syncs = (p.syncs or 0) + 1
        for _, cl in ipairs(CLIENTS) do
            if cl.user == player._user then
                table.insert(cl.inbox, { kind = "syncWeapon", id = item._id, ammo = item._ammo, md = deepcopy(item._md) })
            end
        end
    end
    env.syncItemFields = function(player, item)
        if p.kind ~= "server" then return end
        for _, cl in ipairs(CLIENTS) do
            if cl.user == player._user then table.insert(cl.inbox, { kind = "syncItem", id = item._id, cond = item._cond }) end
        end
    end
    env.sendClientCommand = function(player, module, cmd, args)
        if p.kind ~= "client" then return end -- en solo, rien ne part
        table.insert(NET.toServer, { from = p, user = player._user, module = module, cmd = cmd, args = netcopy(args) })
    end
    env.sendServerCommand = function(a, b, c, d)
        if p.kind ~= "server" then return end -- ne fait rien en solo
        local target, module, cmd, args = nil, a, b, c
        if type(a) == "table" then target, module, cmd, args = a, b, c, d end
        for _, cl in ipairs(CLIENTS) do
            if target == nil or cl.user == target._user then
                table.insert(cl.inbox, { kind = "command", module = module, cmd = cmd, args = netcopy(args) })
            end
        end
    end
    env.getOnlinePlayers = function()
        check(p.kind ~= "solo", "getOnlinePlayers en solo")
        return list(p.players)   -- chez un joueur : les joueurs connectés qu'il voit (ici, les siens)
    end
    env.isAdmin = function() return p.admin == true end
    env.Capability = { AddItem = "AddItem", UseBrushToolManager = "UseBrushToolManager" }
    env.syncItemModData = function(player, item)
        if p.kind ~= "server" then return end
        for _, cl in ipairs(CLIENTS) do
            table.insert(cl.inbox, { kind = "syncWeapon", id = item._id, ammo = item._ammo, md = deepcopy(item._md) })
        end
    end
    env.getNumActivePlayers = function()
        check(p.kind ~= "server", "getNumActivePlayers sur le serveur")
        return #p.players
    end
    env.getSpecificPlayer = function(i)
        if p.kind == "server" then return nil end
        return p.players[i + 1]
    end
    env.getText = function(k, ...)
        TRANSLATIONS_USED[k] = true
        local args = { ... }
        if #args == 0 then return k end
        return k .. "(" .. table.concat(args, "|") .. ")"
    end
    -- côté joueur seulement
    if p.kind ~= "server" then
        env.HaloTextHelper = { addGoodText = function(player, text) table.insert(player._halo, text) end,
                               addText = function(player, text) table.insert(player._halo, text) end }
        env.ISWorldMap = { IsAllowed = function() return MAP_ALLOWED end }
        env.ISMap = { SCALE = 0.666 }
        env.MapItem = { getSingleton = function() return p.mapItem end }
        env.UIWorldMap = { new = function(t)
            check(type(t) == "table", "UIWorldMap.new(table) attendu")
            p.hiddenMaps = (p.hiddenMaps or 0) + 1
            return UIWorldMapC.make({})
        end }
        env.IsoLightSource = { new = function() return {} end }
        -- menus du clic droit (ISContextMenu : addOption(nom, cible, fonction, ...), addSubMenu, getNew)
        env.ISContextMenu = { getNew = function(_, parent)
            check(parent ~= nil and parent.__menu, "ISContextMenu:getNew(menu parent) attendu")
            return newMenu()
        end }
        env.getTimestampMs = function() return 0 end
    end
    -- modules du jeu demandés par require
    env.require = function(name)
        if name == "TimedActions/ISUnloadBulletsFromFirearm" then
            env.ISUnloadBulletsFromFirearm = env.ISUnloadBulletsFromFirearm or { isValid = function() return true end }
            return
        elseif name == "TimedActions/ISRackFirearm" then
            env.ISRackFirearm = env.ISRackFirearm or { isValid = function() return true end }
            return
        elseif name == "TimedActions/ISReadABook" then
            -- lecture des papiers de l'histoire (KV_LoreClient.lua, testée par dev/test_lore.lua) : la fenêtre des
            -- imprimés du jeu, comme ISReadABook.lua (start au début, displayPrintMedia à la fin)
            env.ISReadABook = env.ISReadABook or { start = function() end, displayPrintMedia = function() end }
            return
        elseif name == "ISUI/ISToolTipInv" then
            -- media/lua/client/ISUI/ISToolTipInv.lua : render dessine l'infobulle de self.item (mesure puis dessin)
            env.ISToolTipInv = env.ISToolTipInv or { render = function(self)
                if self.item then self.item:DoTooltip(self.tooltip) end
                if self.item then self.item:DoTooltip(self.tooltip) end
            end }
            return
        elseif name == "ISUI/ISInventoryPaneContextMenu" then
            -- menu « Allumer / Éteindre » du jeu (KV_BladeClient.lua l'enveloppe)
            env.ISInventoryPaneContextMenu = env.ISInventoryPaneContextMenu or { onActivateItem = function(item, player)
                item:setActivated(not item:isActivated())
            end }
            return
        elseif name == "PZAPI/ModOptions" then
            -- options du joueur (PZAPI.ModOptions, media/lua/shared/PZAPI/ModOptions.lua) : touche et curseur
            env.Keyboard = env.Keyboard or { KEY_APOSTROPHE = 40 }
            env.PZAPI = env.PZAPI or { ModOptions = { create = function(_, id, name)
                local o = { id = id }
                function o:addKeyBind(k, n, def) return { getValue = function() return def end } end
                function o:addSlider(k, n, a, b, step, def) return { getValue = function() return def end } end
                return o
            end } }
            return
        elseif name == "Definitions/ContainerButtonIcons" then
            env.ContainerButtonIcons = env.ContainerButtonIcons or { militarycrate = "crate", floor = "floor" }
            return
        elseif name == "Items/ProceduralDistributions" then
            env.ProceduralDistributions = env.ProceduralDistributions or { list = setmetatable({}, { __index =
                function(t, k) local l = { items = {} }; rawset(t, k, l); return l end }) }
            env.ItemPickerJava = { Parse = function() end }
            return
        end
        for _, dir in ipairs({ "shared", "client", "server" }) do
            local k = dir .. "/" .. name .. ".lua"
            if SOURCES[k] then
                if p.kind == "server" and dir == "client" then
                    error("require d'un fichier de client/ sur le serveur : " .. name, 2)
                end
                p:loadFile(k)
                return
            end
        end
        error("require introuvable : " .. tostring(name), 2)
    end
    self.env = env
    return env
end

function Process:loadFile(k)
    if self.loaded[k] then return end
    self.loaded[k] = true
    local src = source(k)
    local chunk, err = load(src, "@" .. k, "t", self.env)
    if not chunk then error("syntaxe : " .. tostring(err)) end
    chunk()
end

-- Fichier sauté par ce processus (self.without = { "KV_Saucer", ... } : préfixes de noms de fichiers) ?
function Process:skips(k)
    for _, prefix in ipairs(self.without or {}) do
        if k:find("/KnoxVisitor/" .. prefix, 1, true) then return true end
    end
    return false
end

function Process:boot(pre)
    self:makeEnv()
    if pre then pre(self.env) end
    local dirs = (self.kind == "server") and { "shared", "server" } or { "shared", "client", "server" }
    for _, dir in ipairs(dirs) do
        -- self.reverse : fichiers de chaque dossier dans l'ordre inverse (aucun appel d'un fichier à l'autre au chargement,
        -- hors require)
        local a, b, step = 1, #FILE_ORDER, 1
        if self.reverse then a, b, step = #FILE_ORDER, 1, -1 end
        for i = a, b, step do
            local f = FILE_ORDER[i]
            if f.dir == dir and not self:skips(f.key) then self:loadFile(f.key) end
        end
    end
    self:fire("OnInitGlobalModData", true)
    return self
end

-- Avance l'horloge minute par minute (EveryOneMinute à chaque minute, EveryTenMinutes toutes les 10).
function Process:advance(minutes)
    for _ = 1, minutes do
        for _ = 1, TICKS_PER_MINUTE do self:fire("OnTick") end
        self.minute = (self.minute or 0) + 1
        self.hours = self.hours + 1 / 60
        if self.minute % 10 == 0 then self:fire("EveryTenMinutes") end -- GameTime.update : juste avant EveryOneMinute
        self:fire("EveryOneMinute")
    end
end

-- Messages en attente : commandes vers le serveur, puis envois vers chaque joueur.
local function findItemById(proc, id)
    local function inC(c)
        for _, it in ipairs(c._items) do
            if it._id == id then return it end
            if it._inv then local r = inC(it._inv); if r then return r end end
        end
    end
    for _, pl in ipairs(proc.players) do local r = inC(pl._inv); if r then return r end end
    for _, sq in pairs(proc.world.squares) do
        for _, o in ipairs(sq._objects) do for _, c in ipairs(o._containers) do local r = inC(c); if r then return r end end end
        for _, it in ipairs(sq._items) do if it._id == id then return it end end
    end
end

local function findContainerById(proc, cid, owner)
    if owner and owner.__class == Player then
        for _, pl in ipairs(proc.players) do if pl._user == owner._user then return pl._inv end end
    end
    for _, sq in pairs(proc.world.squares) do
        for _, o in ipairs(sq._objects) do for _, c in ipairs(o._containers) do if c._id == cid then return c end end end
    end
end

local function applyToClient(cl, m)
    local sq = m.x and cl.world.squares[key(m.x, m.y, m.z or 0)]
    if m.kind == "addObject" then
        if not sq then return end
        local o = newObject(cl, sq, m.data.sprite)
        o._id = m.id
        o._spriteModel = m.data.spriteModel   -- IsoObject.save/load : nom du modèle (drapeau 8192) et ModData
        o._md = deepcopy(m.data.md or {})
        for _, cd in ipairs(m.data.containers) do
            local c = newContainer(cl, cd.type, o)
            c._id = cd.id
            c._explored = cd.explored
            for _, it in ipairs(cd.items) do
                local item = makeItem(cl, it.t); item._id = it.id; item._ammo = it.ammo; c:AddItem(item)
            end
            table.insert(o._containers, c)
        end
        table.insert(sq._objects, o)
    elseif m.kind == "sprite" then
        if not sq then return end
        for _, o in ipairs(sq._objects) do
            if o._id == m.id then o._sprite = Sprite.make({ _name = m.sprite }); o._anims = m.anims end
        end
    elseif m.kind == "vehicle" then
        cl.vehicles = cl.vehicles or {}
        if m.ref then
            -- VehicleFullUpdate : BaseVehicle.save au moment de l'envoi (position, lacet, ModData, attelage, pièces)
            local v = m.ref
            local copy = { _script = v._script, _id = v._id, _x = v._x, _y = v._y, _yaw = v._yaw, _md = deepcopy(v._md),
                           _geom = true, _inWorld = true, _towingId = v._towing and v._towing._id or nil }
            for _, o in ipairs(cl.vehicles) do if o._id == v._id then return end end
            copy._corners = vehicleCorners(copy)
            table.insert(cl.vehicles, copy)
        else
            table.insert(cl.vehicles, { _script = m.script, _x0 = m.x0, _y0 = m.y0, _x1 = m.x1, _y1 = m.y1 })
        end
    elseif m.kind == "towing" then
        -- VehicleTowingAttach (processClient : la paire dans VehicleManager.towedVehicleMap, puis addPointConstraint)
        cl.towed = cl.towed or {}
        cl.towed[m.a] = m.b
    elseif m.kind == "towingState" then
        -- VehicleTowingState, envoyé à la connexion (GameServer.sendInitialWorldState) : toute la table du serveur
        cl.towed = cl.towed or {}
        for k, v in pairs(m.map) do cl.towed[k] = v end
    elseif m.kind == "objModData" then
        if not sq then return end
        for _, o in ipairs(sq._objects) do if o._id == m.id then o._md = deepcopy(m.md) end end
    elseif m.kind == "removeObject" then
        if not sq then return end
        for i, o in ipairs(sq._objects) do if o._id == m.id then table.remove(sq._objects, i); break end end
    elseif m.kind == "worldItem" then
        if not sq then return end
        local item = makeItem(cl, m.t); item._id = m.id
        table.insert(sq._items, item)
    elseif m.kind == "zombie" then
        table.insert(cl.zombies, Zombie.make({ _x = m.x, _y = m.y, _outfit = m.outfit, _ghost = false }))
    elseif m.kind == "addItem" then
        local c = findContainerById(cl, m.cid, m.owner)
        if c then local item = makeItem(cl, m.t); item._id = m.id; item._ammo = m.ammo; c:AddItem(item) end
    elseif m.kind == "removeItem" then
        local it = findItemById(cl, m.id)
        if it and it._container then it._container:DoRemoveItem(it) end
    elseif m.kind == "syncWeapon" then
        local it = findItemById(cl, m.id)
        if it then it._ammo = m.ammo; it._md = m.md end
    elseif m.kind == "syncItem" then
        local it = findItemById(cl, m.id)
        if it then it._cond = m.cond end
    elseif m.kind == "command" then
        cl:fire("OnServerCommand", m.module, m.cmd, m.args)
    end
end

local function flush()
    for _ = 1, 4 do
        local q = NET.toServer
        NET.toServer = {}
        for _, m in ipairs(q) do
            if SERVER then
                local sp
                for _, pl in ipairs(SERVER.players) do if pl._user == m.user then sp = pl end end
                SERVER:fire("OnClientCommand", m.module, m.cmd, sp, m.args)
            end
        end
        for _, cl in ipairs(CLIENTS) do
            local inbox = cl.inbox
            cl.inbox = {}
            for _, m in ipairs(inbox) do applyToClient(cl, m) end
        end
    end
end

---------------------------------------------------------------------------------------------------
-- Aides des scénarios
local function siteOf(proc) return proc.moddata["KnoxVisitor_Site"] end

local function resetWorld()
    NET.toServer = {}
    SERVER = nil
    CLIENTS = {}
    for k in pairs(SANDBOX) do SANDBOX[k] = nil end
    MAP_ALLOWED = true
    FLOOR_AT = nil
end

-- Aides du site v2
local function srvOf(proc) return proc.env.KnoxVisitor.Site.server end
local function planOf(proc) return srvOf(proc).plan() end
local function forceSpot(proc, id)
    proc.moddata["KnoxVisitor_Site"] = proc.moddata["KnoxVisitor_Site"] or {}
    proc.moddata["KnoxVisitor_Site"].spot = id
end
local function loadPlan(proc, plan, margin)
    local bb = plan.bbox
    local m = margin or 2
    loadRect(proc, bb.x0 - m, bb.y0 - m, bb.x1 + m, bb.y1 + m)
end
local function sqAt(proc, x, y) return proc.world.squares[key(x, y, 0)] end
-- objets posés par le mod sur les cases du plan (marque KV_site)
local function siteObjects(proc, plan)
    local out = {}
    for _, op in pairs(plan.squares) do
        local sq = sqAt(proc, op.x, op.y)
        if sq then
            for i, o in ipairs(sq._objects) do
                if i > 1 and o._md and o._md.KV_site then table.insert(out, o) end
            end
        end
    end
    return out
end
local function clientObjects(proc, plan)
    local out = {}
    for _, op in pairs(plan.squares) do
        local sq = sqAt(proc, op.x, op.y)
        if sq then for i, o in ipairs(sq._objects) do
            local nm = o._sprite._name
            if i > 1 and not (nm:find("^e_") or nm:find("^f_bushes") or nm:find("^blends_")) then table.insert(out, o) end
        end end
    end
    return out
end
local function marked(proc, plan)
    local n = 0
    for _, op in pairs(plan.squares) do
        local sq = sqAt(proc, op.x, op.y)
        if sq and sq._md.KV_sq then n = n + 1 end
    end
    return n
end
local function k7Container(proc)
    local d = SERVER and siteOf(SERVER) or siteOf(proc)
    local sq = proc.world.squares[key(d.k7.x, d.k7.y, d.k7.z)]
    for _, o in ipairs(sq._objects) do
        for _, c in ipairs(o._containers) do if c._type == "KV_K7" then return c end end
    end
end
local function countType(c, t)
    local n = 0
    for _, it in ipairs(c._items) do if it._fullType == t then n = n + 1 end end
    return n
end
-- Le tir d'une arme, comme ISReloadWeaponAction.onShoot : la charge n'est retirée que si isClient() est faux.
local function shoot(proc, gun)
    if proc.kind ~= "client" and gun._ammo >= 1 then gun._ammo = gun._ammo - 1 end
end
local function logged(proc, text)
    for _, l in ipairs(proc.logs) do if l:find(text, 1, true) then return true end end
    return false
end
-- Un faux lot « soucoupe » qui suit l'interface de server/KnoxVisitor/KV_Saucer.lua (v0.1/soucoupe, 244cde2) :
-- footprint(groupe, rot), pairOffset(groupe, rot), placeOne(groupe, x, y, z, rot, sx, sy) (objets KV_site, KV_saucer).
local function fakeSaucer(proc)
    local G = { A = { { 0, 0 }, { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }, B = { { 0, 0 }, { 1, 0 }, { 0, 1 } }, D = { { 0, 0 }, { 1, 1 } } }
    local OFF = { A = { -2, 0 }, B = { 3, 1 }, D = { 0, 3 } }
    local function rotate(dx, dy, r)
        if r == 90 then return -dy, dx elseif r == 180 then return -dx, -dy elseif r == 270 then return dy, -dx end
        return dx, dy
    end
    local S = { calls = {} }
    function S.footprint(g, r)
        local out = {}
        for _, d in ipairs(G[g] or {}) do local x, y = rotate(d[1], d[2], r); table.insert(out, { x, y, dx = x, dy = y }) end
        return out
    end
    function S.pairOffset(g, r) local o = OFF[g]; if not o then return nil, nil end return rotate(o[1], o[2], r) end
    function S.placeOne(g, x, y, z, r, sx, sy)
        table.insert(S.calls, { g, x, y, z, r, sx, sy })
        for _, d in ipairs(G[g] or {}) do
            local dx, dy = rotate(d[1], d[2], r)
            if x + dx == sx and y + dy == sy then
                local sq = proc.world.squares[key(sx, sy, z)]
                local o = newObject(proc, sq, "boulders_0")
                o._solid = true
                o._md.KV_site = true
                o._md.KV_saucer = g
                sq:AddTileObject(o)
                o:transmitCompleteItemToClients()
                return 1
            end
        end
        return 0
    end
    function S.place() error("le site pose la soucoupe case par case (placeOne)") end
    return S
end

local n = 0
local function ok(msg) n = n + 1; print("  ok " .. n .. " : " .. msg) end

---------------------------------------------------------------------------------------------------
-- Scénarios
local SCENARIOS = {}
local function scenario(name, f) table.insert(SCENARIOS, { name = name, f = f }) end

scenario("plan : 9 endroits x 3 tailles, rotation, sols sans damier, piste, réserves, zombies", function()
    resetWorld()
    local solo = newProcess("solo", "plan"):boot()
    local Site = solo.env.KnoxVisitor.Site
    local P = Site.Plan
    -- rotation des bords (calcul à la main, voir KV_SitePlan.lua)
    local function e(side, u, v, edge) local x, y, s2 = P.rotEdge(side, u, v, edge); return x .. "," .. y .. s2 end
    check(e("S", 3, 4, "N") == "3,4N" and e("S", 3, 4, "W") == "3,4W", "bord, côté S : inchangé")
    check(e("N", 3, 4, "N") == "-3,-3N" and e("N", 3, 4, "W") == "-2,-4W", "bord, côté N")
    check(e("E", 3, 4, "N") == "4,-3W" and e("E", 3, 4, "W") == "4,-2N", "bord, côté E")
    check(e("W", 3, 4, "N") == "-3,3W" and e("W", 3, 4, "W") == "-4,3N", "bord, côté W")
    check(P.rotDir("E", "N") == "W" and P.rotDir("W", "N") == "E" and P.rotDir("N", "N") == "S", "directions tournées")
    local parts = {}
    for _, spot in ipairs(Site.SPOTS) do
        for _, size in ipairs({ "S", "M", "L" }) do
            local want = P.DEFAULT_ZOMBIES[size]
            local plan = P.build(spot.id, size, want, {})
            local tag = spot.id .. size
            local layout = Site.LAYOUTS[size]
            local route = Site.ROUTES[spot.id][size]
            check(plan.x == route.x and plan.y == route.y, tag .. " : centre de la piste")
            -- l'emprise entière est nettoyée (plus d'arbre oublié dans le cordon)
            for u = -layout.half, layout.half do
                for v = -layout.half, layout.half do
                    local x, y = plan.world(u, v)
                    check(plan.squares[x .. "," .. y] and plan.squares[x .. "," .. y].clear, tag .. " : case de l'emprise non nettoyée")
                end
            end
            -- la piste : chaque point de la ligne, du raccord à l'entrée, est en terre
            local road = route.road
            for i = 1, #road - 1 do
                local ax, ay, bx, by = road[i][1], road[i][2], road[i + 1][1], road[i + 1][2]
                local sx = (bx > ax and 1) or (bx < ax and -1) or 0
                local sy = (by > ay and 1) or (by < ay and -1) or 0
                for s2 = 0, math.max(math.abs(bx - ax), math.abs(by - ay)) do
                    local op = plan.squares[(ax + sx * s2) .. "," .. (ay + sy * s2)]
                    check(op and op.floor and op.floor.base, tag .. " : la piste a un trou")
                end
            end
            -- sol brûlé : cases paires ET impaires (plus de damier), chaque case de cendre touche le brûlé par un côté
            local even, odd = 0, 0
            for k2, op in pairs(plan.squares) do
                local f = op.floor
                if f and (f.kind == "ash" or f.kind == "scorch") then
                    if (op.x + op.y) % 2 == 0 then even = even + 1 else odd = odd + 1 end
                end
                if f and f.kind == "ash" then
                    local touch = 0
                    for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
                        local nb = plan.squares[(op.x + d[1]) .. "," .. (op.y + d[2])]
                        if nb and nb.floor and (nb.floor.kind == "ash" or nb.floor.kind == "scorch") then touch = touch + 1 end
                    end
                    check(touch >= 1, tag .. " : case de cendre isolée (damier)")
                    check(#f.overlays == 4 and f.base:find("^blends_natural_01_"), tag .. " : cendre = terre + 4 fondus de brûlé")
                end
                -- rien d'autre qu'un objet du site sur une case réservée ; pas de zombie dessus
                if op.reserved then
                    check(not op.zombies, tag .. " : zombie sur une case réservée")
                    if op.reserved ~= "saucer" then
                        for _, o in ipairs(op.objs or {}) do check(o.sprite:find("^fencing_01_2"), tag .. " : objet sur une case réservée " .. o.sprite) end
                    end
                end
                for _, o in ipairs(op.objs or {}) do
                    check(GAME_TILES == nil or GAME_TILES[o.sprite], tag .. " : tuile inconnue du jeu " .. o.sprite)
                end
                if f then
                    for _, o in ipairs(f.overlays) do check(GAME_TILES == nil or GAME_TILES[o], tag .. " : fondu inconnu " .. o) end
                    check(f.base == nil or GAME_TILES == nil or GAME_TILES[f.base], tag .. " : sol inconnu")
                end
            end
            check(even > 0.4 * (even + odd) and odd > 0.4 * (even + odd), tag .. " : brûlé sur les deux parités")
            -- barbelés : pas deux fois le même bord
            local seen = {}
            for k2, op in pairs(plan.squares) do
                local c = {}
                for _, o in ipairs(op.objs or {}) do
                    if o.sprite:find("^fencing_01_2") then
                        check(not c[o.sprite], tag .. " : barbelé en double")
                        c[o.sprite] = true
                    end
                end
            end
            -- unités : caisse K-7 avec plusieurs cases possibles, camions selon la taille, direction tournée
            local trucks, k7 = 0, nil
            for _, u in ipairs(plan.units) do
                if u.kind == "vehicle" then
                    trucks = trucks + 1
                    check(u.dir == P.rotDir(route.side, "N"), tag .. " : camion mal tourné")
                elseif u.kind == "k7" then k7 = u end
            end
            check(trucks == ({ S = 2, M = 3, L = 4 })[size], tag .. " : camions " .. trucks)
            check(k7 and #k7.keys >= 3, tag .. " : cases possibles de la caisse K-7")
            -- zombies : le nombre demandé, 60 % de l'armée, 25 % de combinaisons
            check(plan.zombiePlaced == want, tag .. " : zombies " .. plan.zombiePlaced .. "/" .. want)
            local army = plan.zombieByCat.army or 0
            check(army >= 0.55 * want and army <= 0.65 * want, tag .. " : part de l'armée " .. army)
            check((plan.zombieByCat.hazmat or 0) >= 0.2 * want, tag .. " : combinaisons autour de la soucoupe")
            parts[size] = plan.count
        end
    end
    -- le poste d'écoute (taille L) aux 9 endroits : miroir à A, 60 zombies (presque tous des soldats en tenue de combat),
    -- 3 véhicules en plus, baraque fermée par ses murs, grillage, place du camion réservée
    for _, spot in ipairs(Site.SPOTS) do
        local pl = P.build(spot.id, "L", 120, { post = true, postZombies = 60 })
        local tag = spot.id .. " poste"
        check(pl.post and pl.post.mirror == (spot.id == "A"), tag .. " : miroir seulement à A")
        check(pl.zombiePlaced == 120 and pl.postZombiePlaced == 60, tag .. " : 120 + 60 zombies")
        local zo, vehicles, walls, fence, propSq = {}, 0, 0, 0, 0
        for _, op in pairs(pl.squares) do
            for _, z in ipairs(op.zombies or {}) do zo[z[1]] = (zo[z[1]] or 0) + 1 end
            for _, o in ipairs(op.objs or {}) do
                check(GAME_TILES == nil or GAME_TILES[o.sprite], tag .. " : tuile inconnue " .. o.sprite)
                if o.sprite:find("^industry_trucks_01_") then walls = walls + 1 end
                if o.sprite:find("^fencing_01_5") or o.sprite:find("^fencing_01_6") then fence = fence + 1 end
            end
            if op.reserved == "convoy" then propSq = propSq + 1; check(not op.objs and not op.zombies, tag .. " : place du convoi occupée") end
            if op.floor then check(op.floor.base == nil or GAME_TILES == nil or GAME_TILES[op.floor.base], tag .. " : sol inconnu") end
        end
        for _, u in ipairs(pl.units) do if u.kind == "vehicle" then vehicles = vehicles + 1 end end
        check(vehicles == 7, tag .. " : 4 + 3 véhicules (" .. vehicles .. ")")
        check(walls == 19 and fence >= 70 and propSq >= 60, tag .. " : baraque (19 murs), grillage, place du camion (" .. walls .. "/" .. fence .. "/" .. propSq .. ")")
        check((zo.KV_ArmyCombat or 0) >= 100 and (zo.ArmyCamoGreen or 0) >= 1 and (zo.ArmyServiceUniform or 0) >= 4 and zo.Ghillie,
            tag .. " : soldats en tenue de combat, opérateurs radio, officiers")
        check(pl.truck == "debris", tag .. " : sans convoi ni soucoupe, des débris à la place du camion")
    end
    check(P.build("B", "M", 80, { post = false }).postZombiePlaced == 0, "pas de poste hors de la taille L")
    -- I en L : piste redressée par l'étude du poste (elle ne traverse plus le poste)
    local rI = Site.ROUTES.I.L.road
    check(#rI == 4 and rI[2][1] == 7661 and rI[3][2] == 10816, "I : piste redressée")
    -- entrée à l'est (A) : les tentes sont couchées (4 x 2 : camping_04_112 à _119, conteneur sur _119)
    local pa, we, ns = P.build("A", "L", 0, {}), 0, 0
    for _, op in pairs(pa.squares) do
        for _, o in ipairs(op.objs or {}) do
            local nb = tonumber(o.sprite:match("^camping_04_(%d+)$") or "")
            if nb and nb >= 112 and nb <= 119 then we = we + 1 elseif nb and nb >= 96 and nb <= 103 then ns = ns + 1 end
        end
    end
    check(we == 40 and ns == 0, "entrée à l'est : tentes vertes couchées (" .. we .. "/" .. ns .. ")")
    -- D : centre déplacé en M et L (un étang)
    check(Site.ROUTES.D.L.x ~= 6832 and P.build("D", "L", 0, {}).x == 6821, "D : centre déplacé en L")
    -- 300 zombies, 0 zombie
    check(P.build("A", "L", 300, {}).zombiePlaced == 300 and P.build("A", "S", 0, {}).zombiePlaced == 0, "300 et 0 zombies")
    local p300 = P.build("B", "M", 300, {})
    local combat = 0
    for _, op in pairs(p300.squares) do for _, z in ipairs(op.zombies or {}) do if z[1] == "KV_ArmyCombat" then combat = combat + 1 end end end
    check(combat >= 150, "les soldats portent la tenue de combat (" .. combat .. "/300)")
    ok("plan : 27 plans (9 endroits x S/M/L) : emprise nettoyée, piste continue, brûlé plein sans damier, barbelés sans " ..
        "doublon, K-7 et camions, zombies 40/80/120 (60 % armée) ; bords tournés ; D décalé ; " .. parts.S .. "/" .. parts.M .. "/" .. parts.L .. " cases")
end)

scenario("solo L : construit au fil du chargement, case par case, jamais deux fois", function()
    resetWorld()
    local solo = newProcess("solo", "solo")
    forceSpot(solo, "G")
    solo:boot()
    local S = srvOf(solo)
    local plan = planOf(solo)
    local d = siteOf(solo)
    check(plan and plan.size == "L" and plan.side == "S", "taille L par défaut, endroit G (entrée au sud)")
    -- la route existante sous le premier point de la piste : un sol de route, jamais changé
    local rx, ry = solo.env.KnoxVisitor.Site.ROUTES.G.L.road[1][1], solo.env.KnoxVisitor.Site.ROUTES.G.L.road[1][2]
    FLOOR_AT = function(x, y) if x == rx and y == ry then return "blends_street_01_80" end end
    solo.players = { newPlayer(solo, "solo", plan.x + 400, plan.y, 0, 0) }
    solo:advance(30)
    check(not d.started and #solo.zombies == 0, "rien tant que rien n'est chargé")
    -- le centre seulement
    loadArea(solo, plan.x, plan.y, 6)
    solo:advance(3)
    check(d.started and d.size == "L" and d.zombies == 120 and d.postZombies == 60, "commencé à la première case : taille et zombies figés")
    local m1 = marked(solo, plan)
    check(m1 > 100 and m1 < 200, "seules les cases chargées sont construites (" .. m1 .. ")")
    local z1 = #solo.zombies
    check(z1 > 0 and z1 < 180, "les zombies des cases chargées seulement (" .. z1 .. ")")
    check(not solo.vehicles, "pas de camion tant que ses cases ne sont pas chargées")
    -- un objet construit par un joueur et une culture dans l'emprise : laissés (cases chargées, pas encore construites)
    local px, py = plan.world(-21, -12)
    loadRect(solo, px, py, px, py)
    local psq = sqAt(solo, px, py)
    for i = #psq._objects, 2, -1 do table.remove(psq._objects, i) end
    local blocker = newObject(solo, psq, "carpentry_01_16"); blocker._solid = true
    table.insert(psq._objects, blocker)
    local cx2, cy2 = plan.world(19, -2)
    loadRect(solo, cx2, cy2, cx2, cy2)
    local csq = sqAt(solo, cx2, cy2)
    local crop = newObject(solo, csq, "vegetation_farming_01_5")
    table.insert(csq._objects, crop)
    -- tout le reste
    loadPlan(solo, plan, 3)
    check(S.queueSize() > 2000, "file longue après le chargement de tout le site (" .. S.queueSize() .. ")")
    solo:advance(12)
    check(marked(solo, plan) == plan.count, "toutes les cases du plan construites (" .. marked(solo, plan) .. "/" .. plan.count .. ")")
    -- revue M-3 : la file se vide par son indice de tête, jamais par table.remove(file, 1) (N²/2 décalages dans Kahlua)
    check(S.queueSize() == 0 and S.qhead == 1 and S.qtail == 0 and (solo.headRemovals or 0) == 0,
        "file vidée par l'indice de tête, remise à zéro (" .. tostring(solo.headRemovals) .. " retraits en tête)")
    check(#solo.zombies == 180, "120 zombies au site et 60 au poste (" .. #solo.zombies .. ")")
    local outfits = {}
    for _, z in ipairs(solo.zombies) do outfits[z._outfit] = (outfits[z._outfit] or 0) + 1 end
    check((outfits.KV_ArmyCombat or 0) + (outfits.ArmyServiceUniform or 0) >= 120 and (outfits.HazardSuit or 0) >= 24
        and outfits.MadScientist and outfits.Doctor, "surtout des soldats en tenue de combat, des combinaisons, des scientifiques, des médecins")
    -- véhicules : 4 au site, 3 au poste, sans clé (scripts)
    check(solo.vehicles and #solo.vehicles == 9, "9 véhicules : 4 du site, 3 du poste et le convoi")
    local scripts = {}
    for _, v in ipairs(solo.vehicles) do scripts[v._script] = (scripts[v._script] or 0) + 1; check(v._md.KV_site, "camion marqué") end
    check(scripts["Base.KV_PickUpVanCamo"] == 2 and scripts["Base.KV_PickUpTruckCamo"] == 3 and scripts["Base.PickUpVanBurnt"] == 1
        and scripts["Base.PickupBurnt"] == 1, "fourgons et pick-ups camouflés sans clé, épaves brûlées")
    -- le poste : caisse J-07 de la salle radio (note de l'armée), casiers fouillés
    local j07, lockers = nil, 0
    for _, o in ipairs(siteObjects(solo, plan)) do
        for _, c in ipairs(o._containers) do
            if c._type == "militarylocker" then lockers = lockers + 1; check(c._explored, "casier fouillé") end
            if countType(c, "KnoxVisitor.ArmyMemo") == 1 then j07 = c end
        end
    end
    check(j07 and j07._explored and lockers == 2, "caisse J-07 avec la note de l'armée, 2 casiers")
    -- caisse K-7
    check(d.k7 and k7Container(solo) and k7Container(solo)._explored, "caisse K-7 posée et fouillée")
    -- plus d'arbre dans l'emprise ; dehors, la forêt reste
    local L = solo.env.KnoxVisitor.Site.LAYOUTS.L
    for u = -L.half, L.half do
        for v = -L.half, L.half do
            local x, y = plan.world(u, v)
            for _, o in ipairs(sqAt(solo, x, y)._objects) do check(not instanceOf(o, "IsoTree"), "arbre resté dans l'emprise") end
        end
    end
    local trees = 0
    for _, sq in pairs(solo.world.squares) do for _, o in ipairs(sq._objects) do if instanceOf(o, "IsoTree") then trees = trees + 1 end end end
    check(trees > 50, "la forêt autour reste")
    -- objet du joueur et culture : laissés, rien posé dessus, sol inchangé
    local left = false
    for i, o in ipairs(psq._objects) do
        if o == blocker then left = true elseif i > 1 then check(not o._md.KV_site, "rien posé sur la case d'un joueur") end
    end
    check(left and psq._md.KV_sq == 2 and psq._objects[1]._sprite._name:find("^blends_natural_01_"), "objet du joueur laissé, case passée")
    local cropLeft = false
    for _, o in ipairs(csq._objects) do if o == crop then cropLeft = true end end
    check(cropLeft, "culture du joueur laissée")
    -- sols : cendre = terre + brûlé doux ; piste en terre ; route existante intacte ; érosion coupée
    local ashOk, roadOk, tasCendre = 0, 0, 0
    for _, op in pairs(plan.squares) do
        local sq = sqAt(solo, op.x, op.y)
        local fl = sq._objects[1]
        if op.floor and op.floor.kind == "ash" and sq._md.KV_sq == 1 then
            check(fl._sprite._name:find("^blends_natural_01_") and #(fl._anims or {}) == 4 and fl._anims[1]:find("^floors_burnt_01_2"),
                "case de cendre : terre + fondus de brûlé")
            ashOk = ashOk + 1
        end
        if op.floor and op.floor.kind == "road" and sq._md.KV_sq == 1 and not (op.x == rx and op.y == ry) then
            check(fl._sprite._name:match("^blends_natural_01_(%d+)$") and tonumber(fl._sprite._name:match("(%d+)$")) >= 64, "piste en terre")
            roadOk = roadOk + 1
        end
        for i, o in ipairs(sq._objects) do
            if i > 1 and o._sprite._name:find("^floors_burnt_01_[12]$") then tasCendre = tasCendre + 1 end
        end
        check(sq._erosionOff or sq._md.KV_sq == 2, "érosion coupée sur le site")
        if op.floor and op.floor.base and sq._md.KV_sq == 1 then
            for i, o in ipairs(sq._objects) do
                check(i == 1 or not o._sprite._name:find("^blends_grassoverlays"), "herbe rase laissée sur un sol changé")
            end
        end
    end
    check(ashOk >= 100 and roadOk >= 60 and tasCendre <= 5, "cendre " .. ashOk .. ", piste " .. roadOk .. ", tas de cendres " .. tasCendre)
    check(sqAt(solo, rx, ry)._objects[1]._sprite._name == "blends_street_01_80", "la chaussée de la route existante reste")
    -- bandes d'herbe au bord de la piste (bloc d'herbe du sol d'origine)
    local edges = 0
    for _, op in pairs(plan.squares) do
        local fl = sqAt(solo, op.x, op.y)._objects[1]
        for _, a in ipairs(fl._anims or {}) do
            local nb = tonumber(a:match("^blends_natural_01_(%d+)$") or "")
            if nb and nb >= 24 and nb <= 27 then edges = edges + 1 end
        end
    end
    check(edges > 50, "fondus d'herbe sur les bords de la terre (" .. edges .. ")")
    local nObj, nZ, nV = #siteObjects(solo, plan), #solo.zombies, #solo.vehicles
    -- encore 40 minutes : rien de plus
    solo:advance(40)
    check(#siteObjects(solo, plan) == nObj and #solo.zombies == nZ and #solo.vehicles == nV, "rien de reposé")
    ok("solo L : construit au fil du chargement (centre, puis tout) : " .. plan.count .. " cases, " .. nObj ..
        " objets, 120 + 60 zombies, 9 véhicules (convoi compris), poste d'écoute ; forêt rasée dans l'emprise ; objet et culture du joueur " ..
        "laissés ; cendre, piste, route existante intacte ; rien de reposé")

    -- rechargement : même ModData, même carte (et ses véhicules), tout a été pris ou cassé
    local saved = deepcopy(solo.moddata)
    local world, vehicles = solo.world, solo.vehicles
    for _, sq in pairs(world.squares) do
        for i = #sq._objects, 2, -1 do if sq._objects[i]._md.KV_site then table.remove(sq._objects, i) end end
        sq._items = {}
    end
    local again = newProcess("solo", "rechargé")
    again.moddata, again.world, again.vehicles = saved, world, vehicles
    for _, sq in pairs(world.squares) do sq._proc = again end
    again:boot()
    again:advance(30)
    check(#siteObjects(again, planOf(again)) == 0 and #again.zombies == 0 and #again.vehicles == 9,
        "rien ne se recrée après rechargement")
    -- une case déchargée puis rechargée (LoadGridsquare à nouveau) : pas reconstruite
    for _, sq in pairs(world.squares) do again:fire("LoadGridsquare", sq) end
    again:advance(10)
    check(#siteObjects(again, planOf(again)) == 0 and #again.zombies == 0, "cases rechargées : pas reconstruites (marque)")
    ok("rechargement : rien ne se recrée (marque de chaque case, camions vus sur place)")
end)

scenario("arrêt brutal : la carte enregistrée, pas le ModData global", function()
    resetWorld()
    local solo = newProcess("solo", "solo")
    forceSpot(solo, "A")
    SANDBOX.SiteSize = 1
    solo:boot()
    local before = deepcopy(solo.moddata)       -- endroit tiré, rien de construit
    local plan = planOf(solo)
    loadPlan(solo, plan)
    local p = newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0)
    solo.players = { p }
    solo:advance(10)
    local d = siteOf(solo)
    check(d.started and d.k7 and #solo.zombies == 40, "construit (S : 40 zombies)")
    p._x, p._y = d.k7.x + 2.5, d.k7.y + 0.5
    solo:advance(1)
    local gun
    for _, it in ipairs(k7Container(solo)._items) do if it._fullType == "KnoxVisitor.VisitorRay" then gun = it end end
    check(gun and gun._md.KV_owner == "world", "rayon dans la K-7, à son nom")
    p._inv:AddItem(gun)
    local nObj = #siteObjects(solo, plan)
    -- le pire cas : le morceau de carte de la caisse a été enregistré avant la remise (sa note « déjà donné », revue I-2,
    -- est perdue aussi), le joueur après : seuls les contrôles « il en a déjà un » restent
    local crateObj = k7Container(solo)._owner
    crateObj._md.KV_given = nil
    -- la partie reprend : la carte enregistrée se recharge APRÈS le démarrage (LoadGridsquare, case par case)
    local q = newProcess("solo", "après plantage")
    q.moddata, q.vehicles = deepcopy(before), solo.vehicles
    q:boot()
    local qp = newPlayer(q, "solo", d.k7.x + 1.5, d.k7.y + 0.5, 0, 0)
    qp._inv:AddItem(gun)
    q.players = { qp }
    q:advance(2)
    for k, sq in pairs(solo.world.squares) do
        sq._proc = q
        q.world.squares[k] = sq
        q:fire("LoadGridsquare", sq)
    end
    q:advance(5) -- avant le balayage des 10 minutes : la case rechargée suffit à reconnaître le site
    check(siteOf(q).started and siteOf(q).k7, "site reconnu dès le rechargement de ses cases")
    q:advance(5)
    local dq = siteOf(q)
    check(#siteObjects(q, planOf(q)) == nObj and #q.zombies == 0 and #q.vehicles == 2, "rien de reposé, ni zombie ni camion en plus")
    check(dq.k7 and dq.k7.x == d.k7.x and dq.k7.y == d.k7.y and logged(q, "K-7 crate already there"), "caisse K-7 retrouvée")
    check(countType(k7Container(q), "KnoxVisitor.VisitorRay") == 0 and countType(qp._inv, "KnoxVisitor.VisitorRay") == 1, "pas de 2e rayon")
    k7Container(q):AddItem(gun)
    crateObj._md.KV_given = nil
    local q2 = newProcess("solo", "rayon resté dans la caisse")
    q2.moddata, q2.world, q2.vehicles = deepcopy(before), solo.world, solo.vehicles
    for _, sq in pairs(q2.world.squares) do sq._proc = q2 end
    q2:boot()
    q2.players = { newPlayer(q2, "solo", d.k7.x + 1.5, d.k7.y + 0.5, 0, 0) }
    q2:advance(5)
    check(countType(k7Container(q2), "KnoxVisitor.VisitorRay") == 1, "rayon à son nom resté dans la caisse : pas de 2e")
    ok("arrêt brutal : cases marquées, camions sur place, caisse K-7 retrouvée ; rien de reposé, pas de 2e rayon")
end)

scenario("options : taille, zombies, site coupé ; figées une fois le site commencé", function()
    resetWorld()
    SANDBOX.SiteSize = 2
    local m = newProcess("solo", "M"); forceSpot(m, "D"); m:boot()
    local pm = planOf(m)
    check(pm.size == "M" and pm.zombieTotal == 80 and pm.x == 6830, "M : 80 zombies, centre de D déplacé")
    SANDBOX.SiteZombies = 300
    check(planOf(m).zombieTotal == 300, "avant la construction, l'option compte (300)")
    SANDBOX.SiteZombies = 0
    loadPlan(m, planOf(m))
    m:advance(8)
    check(#m.zombies == 0 and siteOf(m).zombies == 0, "0 zombie")
    SANDBOX.SiteSize = 3
    SANDBOX.SiteZombies = 200
    check(planOf(m).size == "M" and planOf(m).zombieTotal == 0, "site commencé : taille et zombies figés")
    resetWorld()
    SANDBOX.PostZombies = 20
    local l2 = newProcess("solo", "L, poste 20"); forceSpot(l2, "C"); l2:boot()
    check(planOf(l2).postZombieTotal == 20 and planOf(l2).postZombiePlaced == 20, "option PostZombies (20)")
    SANDBOX.PostZombies = 500
    check(planOf(l2).postZombieTotal == 100, "poste : 100 zombies au plus")
    SANDBOX.PostZombies = nil
    check(planOf(l2).postZombieTotal == 60, "poste : 60 par défaut")
    ok("options : taille M (80), 300 puis 0 zombies avant la construction ; figées ensuite ; poste 60 (0 à 100)")

    resetWorld()
    SANDBOX.SiteEnabled = false
    local off = newProcess("solo", "désactivé"):boot()
    check(siteOf(off) == nil or siteOf(off).spot == nil, "option désactivée : pas d'endroit")
    off.players = { newPlayer(off, "solo", 0, 0, 0, 0) }
    check(off.env.KnoxVisitor.Site.revealOnMap(off.players[1]) == false, "désactivé : rien sur la carte")
    check(#off.players[1]._said == 1 and off.players[1]._said[1] == "IGUI_KV_SiteNone", "le personnage dit que le rapport ne mène nulle part")
    -- coupée APRÈS le début : la construction continue, la caisse et la carte marchent
    resetWorld()
    SANDBOX.SiteSize = 1
    local s3 = newProcess("solo", "coupée après"); forceSpot(s3, "H"); s3:boot()
    local p3 = planOf(s3)
    loadArea(s3, p3.x, p3.y, 3)
    s3:advance(2)
    SANDBOX.SiteEnabled = false
    loadPlan(s3, p3)
    s3:advance(10)
    check(marked(s3, p3) == p3.count and siteOf(s3).k7, "site commencé puis option coupée : la construction continue")
    local pl = newPlayer(s3, "solo", siteOf(s3).k7.x + 0.5, siteOf(s3).k7.y + 2.5, 0, 0)
    s3.players = { pl }
    s3:advance(1)
    check(countType(k7Container(s3), "KnoxVisitor.VisitorRay") == 1, "la caisse donne encore le rayon")
    check(s3.env.KnoxVisitor.Site.revealOnMap(pl) == true and #pl._said == 0, "et le rapport marque encore la carte")
    ok("option « site » : coupée avant = pas de site (le personnage le dit) ; coupée après = le site se finit et marche")

    -- l'endroit du site de Retro Ray Gun 0.3.0 (même liste) n'est jamais repris
    resetWorld()
    local seenA = false
    for sd = 1, 120 do
        local q = newProcess("solo", "tirage")
        q.seed = sd * 7919
        q.moddata.RetroRayGun_Site = { spot = "A", built = true }
        q:boot()
        if siteOf(q).spot == "A" then seenA = true end
    end
    check(not seenA, "l'endroit du site de Retro Ray Gun 0.3.0 est évité")
    ok("le site de Retro Ray Gun 0.3.0 (même endroit possible) n'est jamais recouvert")
end)

-- Morceaux de soucoupe (KV_saucer) ou de props (KV_prop) posés sur la carte d'un processus : liste et compte par
-- (case, modèle) ; un même modèle deux fois sur une case = une case construite deux fois.
local function pieces(proc, mark)
    local out, seen, twice = {}, {}, 0
    for k, sq in pairs(proc.world.squares) do
        for _, o in ipairs(sq._objects) do
            if o._md and o._md[mark] ~= nil then
                table.insert(out, o)
                local id = k .. "|" .. tostring(o._spriteModel)
                if seen[id] then twice = twice + 1 end
                seen[id] = true
            end
        end
    end
    return out, twice
end
-- 0.2.0 : sans les scripts du convoi (KV_Convoy.txt absent) : le repli, l'accessoire statique « truckV1 ».
local CONVOY_SCRIPTS = { "Base.KV_ArmyTractor", "Base.KV_ArmyLowboyTrailer" }
local function withoutConvoyScripts(f)
    local saved = {}
    for _, n in ipairs(CONVOY_SCRIPTS) do saved[n] = MOD_VEHICLES[n]; MOD_VEHICLES[n] = nil end
    local ok2, err = pcall(f)
    for _, n in ipairs(CONVOY_SCRIPTS) do MOD_VEHICLES[n] = saved[n] end
    if not ok2 then error(err, 0) end
end
-- Les véhicules du convoi d'un processus (posés dans le monde) : tracteur, remorque.
local function convoyOf(proc)
    local tr, tl = {}, {}
    for _, v in ipairs(proc.vehicles or {}) do
        if v._script == "Base.KV_ArmyTractor" then table.insert(tr, v) end
        if v._script == "Base.KV_ArmyLowboyTrailer" then table.insert(tl, v) end
    end
    return tr, tl
end
-- Un joueur voit-il le convoi attelé ? Les deux véhicules reçus (paquet complet), et la paire dans sa table des
-- attelages (VehicleTowingAttach, ou VehicleTowingState à la connexion) : son jeu refait alors la liaison
-- (BaseVehicle.update -> tryReconnectToTowedVehicle, branche joueur : VehicleManager.getTowedVehicleID).
local function clientSeesHitched(cl)
    local tr, tl = convoyOf(cl)
    if #tr ~= 1 or #tl ~= 1 then return false, #tr .. " tracteur(s), " .. #tl .. " remorque(s)" end
    local ok2 = cl.towed ~= nil and cl.towed[tr[1]._id] == tl[1]._id and tr[1]._towingId == tl[1]._id
    return ok2, ok2 and "attelés" or ("pas attelés : table " .. tostring(cl.towed and cl.towed[tr[1]._id]) .. ", paquet " ..
        tostring(tr[1]._towingId) .. ", remorque " .. tostring(tl[1]._id))
end
-- Connexion d'un joueur qui arrive plus tard : GameServer.sendInitialWorldState (VehicleTowingState : la table des
-- attelages du serveur) puis VehicleManager.sendVehicles (paquet complet de chaque véhicule proche).
local function connectLate(server, cl)
    table.insert(CLIENTS, cl)
    local map = {}
    for k, v in pairs(server.towed or {}) do map[k] = v end
    table.insert(cl.inbox, { kind = "towingState", map = map })
    for _, v in ipairs(server.vehicles or {}) do
        if v._geom then table.insert(cl.inbox, { kind = "vehicle", script = v._script, ref = v }) end
    end
end

-- Morceaux attendus d'un groupe de soucoupe ou d'un prop (données du lot « soucoupe ») : { « x,y » = { modèles } }.
local function expectedPieces(list, x, y, r, prefix)
    local out, n = {}, 0
    local function rotate(dx, dy)
        if r == 90 then return -dy, dx elseif r == 180 then return -dx, -dy elseif r == 270 then return dy, -dx end
        return dx, dy
    end
    for _, pc in ipairs(list) do
        local dx, dy = rotate(pc.dx, pc.dy)
        local k = (x + dx) .. "," .. (y + dy)
        out[k] = out[k] or {}
        out[k][prefix .. pc.model .. "_r" .. r] = true
        n = n + 1
    end
    return out, n
end

scenario("soucoupe : lot « soucoupe » case par case, groupes au choix ; repli en bâches", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    local solo = newProcess("solo", "soucoupe")
    forceSpot(solo, "A") -- entrée à l'est : la scène tourne de 270 degrés
    solo:boot()
    local KVs = solo.env.KnoxVisitor
    local plan = planOf(solo)
    check(plan.saucer == "model" and plan.saucerRot == 270, "soucoupe du lot : rotation du site (270 pour une entrée à l'est)")
    loadPlan(solo, plan)
    solo:advance(10)
    -- les vrais morceaux (KV_SaucerData.lua) : A + B + D en S, chacun sur sa case, avec son modèle tourné de 270
    local want, wantN = {}, 0
    for _, g in ipairs({ "A", "B", "D" }) do
        local ox, oy = KVs.Saucer.pairOffset(g, 270)
        local e, n2 = expectedPieces(KVs.SaucerData.groups[g], plan.x + ox, plan.y + oy, 270, "KnoxVisitor.")
        for k, models in pairs(e) do want[k] = want[k] or {}; for m in pairs(models) do want[k][m] = true end end
        wantN = wantN + n2
    end
    local got, twice = pieces(solo, "KV_saucer")
    check(#got == wantN and twice == 0, "A, B et D posés, chaque morceau une fois (" .. #got .. "/" .. wantN .. ")")
    for _, o in ipairs(got) do
        local k = o._sq._x .. "," .. o._sq._y
        check(want[k] and want[k][o._spriteModel], "morceau à sa place : " .. tostring(o._spriteModel) .. " en " .. k)
        local op = plan.squares[k]
        check(op and op.reserved == "saucer" and not op.objs and not op.zombies, "case de soucoupe réservée")
        check(o._name == "KnoxVisitorSaucer" and o._md.KV_site, "objet de la soucoupe marqué KV_site")
    end
    -- taille L, sans l'accessoire du camion : la moitié B est posée au sol au poste, pas au cratère
    resetWorld()
    local sl = newProcess("solo", "L : B au poste")
    forceSpot(sl, "G")
    sl:boot()
    sl.env.KnoxVisitor.Props = nil      -- comme si KV_Props.lua manquait : repli
    local pl
    withoutConvoyScripts(function()     -- et sans les scripts du convoi
        pl = planOf(sl)
        check(pl.truck == "saucerB", "sans accessoire : la moitié B posée au sol à la place du camion")
        loadPlan(sl, pl)
        sl:advance(12)
    end)
    local bPost, bCrater = 0, 0
    for _, o in ipairs((pieces(sl, "KV_saucer"))) do
        if o._md.KV_saucer == "B" then
            if o._sq._y > pl.y + 25 then bPost = bPost + 1 else bCrater = bCrater + 1 end
        end
    end
    check(bPost == #sl.env.KnoxVisitor.SaucerData.groups.B and bCrater == 0,
        "la moitié B est au poste, pas au cratère (" .. bPost .. "/" .. bCrater .. ")")
    -- taille L avec l'accessoire (KV_Props.lua), sans les scripts du convoi (0.2.0 : le repli) : le camion du poste,
    -- son pare-chocs sur la case du poste, case par case
    withoutConvoyScripts(function()
    for _, spot in ipairs({ "A", "G" }) do
        resetWorld()
        local sp = newProcess("solo", "L : camion " .. spot)
        forceSpot(sp, spot)
        sp:boot()
        local KVp = sp.env.KnoxVisitor
        local pp = planOf(sp)
        check(pp.truck == "props" and pp.convoy, spot .. " : convoi = l'accessoire du camion (pas de véhicules du mod)")
        -- pare-chocs : case (-4, 44) du poste (front -3,50 / 45,00, vers le sud, garé sur le bas-côté ouest de la piste :
        -- revue M-6) ; en miroir à A : case (4, 44) ; tournée avec le site
        local P = KVp.Site.Plan
        local fx, fy = pp.world(spot == "A" and 4 or -4, 44)
        check(pp.convoy.front[1] == fx and pp.convoy.front[2] == fy, spot .. " : pare-chocs sur la case du poste")
        check(pp.convoy.heading == P.rotDir(pp.side, "S"), spot .. " : le camion regarde la route (sud du poste)")
        check(KVp.Props.heading("truckV1", pp.convoy.rot) == pp.convoy.heading, spot .. " : rotation = sens de marche (Props.rotFor)")
        loadPlan(sp, pp)
        sp:advance(12)
        local e, n2 = expectedPieces(KVp.PropsData.truckV1.pieces, pp.convoy.x, pp.convoy.y, pp.convoy.rot, "KnoxVisitor.")
        local got2, twice2 = pieces(sp, "KV_prop")
        check(#got2 == n2 and twice2 == 0, spot .. " : camion et moitié B posés, chaque morceau une fois (" .. #got2 .. "/" .. n2 .. ")")
        check(srvOf(sp).stats.props == n2, spot .. " : chaque morceau posé par un seul appel (" .. tostring(srvOf(sp).stats.props) .. "/" .. n2 .. ")")
        local bumper = false
        for _, o in ipairs(got2) do
            local k = o._sq._x .. "," .. o._sq._y
            check(e[k] and e[k][o._spriteModel], spot .. " : morceau du camion à sa place : " .. tostring(o._spriteModel))
            check(pp.squares[k].reserved == "convoy", spot .. " : case du camion réservée")
            if k == fx .. "," .. fy and o._spriteModel:find("TruckV1_E0S9_r", 1, true) then bumper = true end
        end
        check(bumper, spot .. " : le morceau du pare-chocs avant (E0S9) est sur la case du poste")
        -- au cratère : A et D seulement (la moitié B est sur la remorque)
        local gs = {}
        for _, o in ipairs((pieces(sp, "KV_saucer"))) do gs[o._md.KV_saucer] = (gs[o._md.KV_saucer] or 0) + 1 end
        check(gs.A == #KVp.SaucerData.groups.A and gs.D == #KVp.SaucerData.groups.D and not gs.B,
            spot .. " : cratère = moitié A + débris, sans B")
        if spot == "G" then
            -- arrêt brutal : rien n'est reposé (cases marquées, construites une seule fois)
            local again2 = newProcess("solo", "L : camion, rechargé")
            again2.moddata, again2.world, again2.vehicles = deepcopy(sp.moddata), sp.world, sp.vehicles
            again2.moddata.KnoxVisitor_Site.units = {}
            for _, sq in pairs(sp.world.squares) do sq._proc = again2 end
            again2:boot()
            again2:advance(12)
            local got3, twice3 = pieces(again2, "KV_prop")
            check(#got3 == n2 and twice3 == 0, "accessoire déjà là : pas reposé")
        end
    end
    end)
    -- 0.2.0 : avec nos véhicules (KV_Convoy.txt) : tracteur et remorque conduisibles, sans accessoire
    resetWorld()
    local sv = newProcess("solo", "L : convoi conduisible")
    forceSpot(sv, "G")
    sv:boot()
    local pv = planOf(sv)
    loadPlan(sv, pv)
    sv:advance(12)
    -- arrêt brutal (liste des unités perdue) : le convoi n'est pas reposé (véhicules vus sur place)
    local sv2 = newProcess("solo", "L : convoi conduisible, rechargé")
    sv2.moddata, sv2.world, sv2.vehicles = deepcopy(sv.moddata), sv.world, sv.vehicles
    sv2.moddata.KnoxVisitor_Site.units = {}
    for _, sq in pairs(sv.world.squares) do sq._proc = sv2 end
    sv2:boot()
    sv2:advance(12)
    local tr2, tl2 = convoyOf(sv2)
    check(#tr2 == 1 and #tl2 == 1, "convoi conduisible pas reposé après un arrêt brutal (" .. #tr2 .. " + " .. #tl2 .. ")")
    for _, sq in pairs(sv.world.squares) do sq._proc = sv end
    local tr, tl = convoyOf(sv)
    check(pv.truck == "vehicles" and #(pieces(sv, "KV_prop")) == 0, "véhicules du mod : pas d'accessoire")
    local hS = sv.env.KnoxVisitor.Site.server.HEADINGS[pv.convoy.heading]
    check(#tr == 1 and #tl == 1 and (tr[1]._x - tl[1]._x) * hS[1] + (tr[1]._y - tl[1]._y) * hS[2] == 5,
        "tracteur devant (vers la route), remorque 5 cases derrière")
    -- la moitié B ailleurs : seulement A et D au cratère (CRATER_GROUPS)
    resetWorld()
    SANDBOX.SiteSize = 1
    local s2 = newProcess("solo", "A et D")
    forceSpot(s2, "G")
    s2:boot()
    srvOf(s2).CRATER_GROUPS = { "A", "D" }
    local p2 = planOf(s2)
    loadPlan(s2, p2)
    s2:advance(10)
    local g2 = {}
    for _, o in ipairs((pieces(s2, "KV_saucer"))) do g2[o._md.KV_saucer] = true end
    check(g2.A and g2.D and not g2.B, "CRATER_GROUPS = A, D : la moitié B n'est pas au cratère")
    -- sans le lot « soucoupe » : abris en bâche (vides, fouillés)
    resetWorld()
    SANDBOX.SiteSize = 1
    local s3 = newProcess("solo", "repli"); forceSpot(s3, "G")
    s3.without = { "KV_Saucer", "KV_Props" }
    s3:boot()
    local p3 = planOf(s3)
    check(p3.saucer == "fallback", "sans le lot : repli")
    loadPlan(s3, p3)
    s3:advance(10)
    local shelters = 0
    for _, o in ipairs(siteObjects(s3, p3)) do
        for _, c in ipairs(o._containers) do
            if c._type == "shelter" then shelters = shelters + 1; check(c._explored and #c._items == 0, "abri vide et fouillé") end
        end
    end
    check(shelters == 8, "8 cases d'abris en bâche (" .. shelters .. ")")
    ok("soucoupe : les vrais morceaux posés un par un avec le site (Saucer.placeOne), tournés avec lui ; en L, le camion " ..
        "du poste (Props.placeOne, pare-chocs sur la case du poste) et le cratère A + D ; sinon véhicules du mod, ou la " ..
        "moitié B au sol ; sans le lot, les abris en bâche")
end)

scenario("caisse K-7 : Rayon et Lame du Visiteur par compte, histoire, mods amis, butin en plus", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    check(MOD_ITEMS["KnoxVisitor.VisitorBlade"] and MOD_ITEMS["KnoxVisitor.VisitorCore"], "la Lame et le Coeur sont dans les scripts du mod")
    -- mods amis actifs : leurs cellules existent (noms vérifiés dans leurs scripts)
    MOD_ITEMS["RetroRayGun.EnergyCell"] = {}
    MOD_ITEMS["PlasmaSaber.SaberCell"] = {}
    MOD_ITEMS["RayGenerator.RayCell"] = {}
    MOD_ITEMS["RaySaber.SaberCell"] = {}          -- ancien nom supposé : ne doit plus servir
    local prepared, cores = {}, {}
    local solo = newProcess("solo", "K-7"); forceSpot(solo, "C")
    solo:boot()
    local env = solo.env
    -- les vraies fonctions des lots « lame » et « coeur », espionnées
    local realBlade, realCore = env.KnoxVisitor.Blade.prepareNew, env.KnoxVisitor.Core.prepareNew
    env.KnoxVisitor.Blade.prepareNew = function(item, now) table.insert(prepared, { item, now }); return realBlade(item, now) end
    env.KnoxVisitor.Core.prepareNew = function(item) table.insert(cores, item); return realCore(item) end
    local extra = {}
    env.KnoxVisitor.Site.addExtraLoot(function(c, info) table.insert(extra, info); c:AddItem("Base.Battery") end)
    env.KnoxVisitor.Site.addExtraLoot(function() error("panne volontaire") end)
    local plan = planOf(solo)
    local first
    for _, u in ipairs(plan.units) do if u.kind == "k7" then first = plan.squares[u.keys[1]] end end
    loadRect(solo, first.x, first.y, first.x, first.y)
    playerBuilt(solo, first.x, first.y)          -- un joueur a posé quelque chose sur la 1re case de la caisse
    loadPlan(solo, plan)
    local p1 = newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0)
    local p2 = newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 1)
    solo.players = { p1, p2 }
    solo:advance(10)
    MOD_ITEMS["RetroRayGun.EnergyCell"] = nil
    MOD_ITEMS["PlasmaSaber.SaberCell"] = nil
    MOD_ITEMS["RayGenerator.RayCell"] = nil
    MOD_ITEMS["RaySaber.SaberCell"] = nil
    local d = siteOf(solo)
    check(d.k7 and not (d.k7.x == first.x and d.k7.y == first.y), "1re case occupée : caisse K-7 sur une autre case possible")
    local k7 = k7Container(solo)
    check(countType(k7, "KnoxVisitor.VisitorJournal") == 1 and countType(k7, "KnoxVisitor.NameBadge") == 1, "papiers dans la K-7")
    local cells = countType(k7, "RetroRayGun.EnergyCell")
    check(cells >= 3 and cells <= 5, "Retro Ray Gun actif : 3 à 5 cellules (" .. cells .. ")")
    local gcells = countType(k7, "RayGenerator.RayCell")
    check(gcells >= 1 and gcells <= 2, "Ray Generator actif : 1 ou 2 cellules (" .. gcells .. ")")
    local scells = countType(k7, "PlasmaSaber.SaberCell")
    check(scells >= 1 and scells <= 2 and countType(k7, "RaySaber.SaberCell") == 0,
        "Ray Saber actif : 1 ou 2 cellules PlasmaSaber.SaberCell (" .. scells .. ")")
    check(#extra == 1 and extra[1].spot == "C" and extra[1].size == "S" and countType(k7, "Base.Battery") == 1
        and logged(solo, "extra loot error"), "butin en plus : appelé une fois, une panne est notée sans gêner")
    check(countType(k7, "KnoxVisitor.VisitorRay") == 0 and countType(k7, "KnoxVisitor.VisitorBlade") == 0, "rien tant que personne n'est venu")
    p1._x, p1._y = d.k7.x + 2.5, d.k7.y + 0.5
    solo:advance(1)
    check(countType(k7, "KnoxVisitor.VisitorRay") == 1 and countType(k7, "KnoxVisitor.VisitorBlade") == 1, "le rayon et la lame arrivent")
    check(#prepared == 1 and prepared[1][1]._md.KV_owner == "world" and prepared[1][2] == solo.hours,
        "KnoxVisitor.Blade.prepareNew(objet, heures) appelée pour la lame")
    local blade = prepared[1][1]
    check(blade._md.KV_bladeCharge == 1 and blade._md.KV_bladeT == solo.hours and not blade:isActivated()
        and blade._wsprite == "KnoxVisitor.KV_Blade", "la vraie Lame : pleine, éteinte, horloge, modèle éteint")
    check(countType(k7, "KnoxVisitor.VisitorCore") == 1 and #cores == 1 and siteOf(solo).givenCore.world,
        "le Coeur du Visiteur : un, préparé par KnoxVisitor.Core.prepareNew, noté dans le ModData du site")
    check(cores[1]._md.fuel == 10 and cores[1]._md.KV_core == true and cores[1]._cond == cores[1]._condMax,
        "le vrai Coeur : plein (10), état au maximum")
    local taken = {}
    for _, it in ipairs(k7._items) do
        if it._fullType == "KnoxVisitor.VisitorRay" or it._fullType == "KnoxVisitor.VisitorBlade" then table.insert(taken, it) end
    end
    for _, it in ipairs(taken) do p1._inv:AddItem(it) end
    p2._x, p2._y = p1._x, p1._y
    solo:advance(5)
    check(countType(k7, "KnoxVisitor.VisitorRay") == 0 and countType(k7, "KnoxVisitor.VisitorBlade") == 0, "un seul de chaque par monde en solo")
    check(countType(k7, "KnoxVisitor.VisitorCore") == 1 and #cores == 1, "un seul Coeur")
    -- tente médicale : objets « tent » de l'histoire (forme { type, where = "tent" })
    ok("caisse K-7 : papiers, cellules des mods amis (Retro Ray Gun, Ray Saber, Ray Generator), butin en plus (crochet) ; " ..
        "rayon et vraie lame, un de chaque par monde ; un seul vrai Coeur du Visiteur")

    -- sans l'objet de la lame ni celui du coeur (contrôle doux : script absent) : ni lame ni coeur, pas d'erreur
    local savedBlade, savedCore = MOD_ITEMS["KnoxVisitor.VisitorBlade"], MOD_ITEMS["KnoxVisitor.VisitorCore"]
    MOD_ITEMS["KnoxVisitor.VisitorBlade"] = nil
    MOD_ITEMS["KnoxVisitor.VisitorCore"] = nil
    resetWorld()
    SANDBOX.SiteSize = 1
    local s2 = newProcess("solo", "sans lame"); forceSpot(s2, "C"); s2:boot()
    local p = planOf(s2)
    loadPlan(s2, p)
    s2:advance(10)
    local pl = newPlayer(s2, "solo", siteOf(s2).k7.x + 0.5, siteOf(s2).k7.y + 2.5, 0, 0)
    s2.players = { pl }
    s2:advance(1)
    MOD_ITEMS["KnoxVisitor.VisitorBlade"], MOD_ITEMS["KnoxVisitor.VisitorCore"] = savedBlade, savedCore
    check(countType(k7Container(s2), "KnoxVisitor.VisitorRay") == 1 and countType(k7Container(s2), "KnoxVisitor.VisitorBlade") == 0
        and countType(k7Container(s2), "KnoxVisitor.VisitorCore") == 0, "sans l'objet de la lame ni du coeur : le rayon seul")
    -- objets de l'histoire posés dans la tente médicale
    resetWorld()
    SANDBOX.SiteSize = 1
    local s3 = newProcess("solo", "tente"); forceSpot(s3, "B"); s3:boot()
    s3.env.KnoxVisitor.SITE_LORE_ITEMS = { "Base.Clipboard", { type = "Base.Notebook", where = "tent" }, "Base.ObjetQuiNExistePas" }
    local p4 = planOf(s3)
    loadPlan(s3, p4)
    s3:advance(10)
    local notebook = 0
    for _, o in ipairs(siteObjects(s3, p4)) do
        for _, c in ipairs(o._containers) do
            check(c._explored, "conteneur fouillé : " .. o._sprite._name)
            if c._type == "tent" then notebook = notebook + countType(c, "Base.Notebook") end
        end
    end
    check(notebook == 1 and countType(k7Container(s3), "Base.Clipboard") == 1, "objet de l'histoire dans la tente médicale et la K-7")
    -- revue M-4 : la tente médicale a son matériel de premiers soins (objets du jeu), même sans papier « tent »
    local med = { ["Base.Bandage"] = 2, ["Base.AlcoholWipes"] = 1, ["Base.SutureNeedle"] = 1, ["Base.Gloves_Surgical"] = 1 }
    local medTents = 0
    for _, o in ipairs(siteObjects(s3, p4)) do
        for _, c in ipairs(o._containers) do
            if c._type == "tent" and countType(c, "Base.Notebook") == 1 then
                medTents = medTents + 1
                for t, want in pairs(med) do
                    check(GAME_ITEMS == nil or GAME_ITEMS[t], "objet médical inconnu du jeu : " .. t)
                    check(countType(c, t) == want, "tente médicale : " .. t .. " x" .. want .. " (" .. countType(c, t) .. ")")
                end
            elseif c._type == "tent" then
                check(countType(c, "Base.Bandage") == 0, "une tente ordinaire reste vide")
            end
        end
    end
    check(medTents == 1, "une tente médicale (" .. medTents .. ")")
    ok("sans le lot « lame » : le rayon seul ; papiers dans la tente médicale ; conteneurs fouillés ; objet inconnu ignoré")
end)

scenario("solo : le Rayon du Visiteur (charges, recharge, pas d'usure)", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    local solo = newProcess("solo", "solo"); forceSpot(solo, "E"); solo:boot()
    local plan = planOf(solo)
    loadPlan(solo, plan)
    local p1 = newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0)
    solo.players = { p1 }
    solo:advance(10)
    local d = siteOf(solo)
    p1._x, p1._y = d.k7.x + 2.5, d.k7.y + 0.5
    solo:advance(1)
    local k7 = k7Container(solo)
    local gun
    for _, it in ipairs(k7._items) do if it._fullType == "KnoxVisitor.VisitorRay" then gun = it end end
    check(gun and gun._ammo == 6 and gun._maxAmmo == 6, "6 charges, pleines")
    p1._inv:AddItem(gun)
    local env = solo.env
    check(env.KnoxVisitor.isRayWeapon(gun), "reconnu comme rayon (un tir tue, squelette)")
    local zb = { h = 3.5, md = {}, __class = Zombie }
    function zb:getHealth() return self.h end
    function zb:setHealth(v) self.h = v end
    function zb:isDead() return false end
    function zb:getModData() return self.md end
    function zb:hasModData() return true end
    function zb:getOnlineID() return 1 end
    solo:fire("OnWeaponHitCharacter", p1, zb, gun, 0.9)   -- tous les crochets (Lame et Rayon), comme le jeu
    check(zb.h < 0.001, "un tir du rayon tue (santé descendue)")
    for _ = 1, 6 do shoot(solo, gun) end
    check(gun._ammo == 0, "6 tirs, plus de charge")
    solo:advance(10)
    check(gun._ammo == 0, "rien après 10 minutes")
    solo:advance(10)
    check(gun._ammo == 1, "une charge après 20 minutes (" .. gun._ammo .. ")")
    solo:advance(60)
    check(gun._ammo == 4, "4 charges après 80 minutes (" .. gun._ammo .. ")")
    solo:advance(600)
    check(gun._ammo == 6, "jamais plus de 6")
    SANDBOX.VisitorRayRechargeMinutes = 60
    for _ = 1, 6 do shoot(solo, gun) end
    solo:advance(50)
    check(gun._ammo == 0, "option 60 min : rien après 50 min")
    solo:advance(10)
    check(gun._ammo == 1, "option 60 min : une charge par heure")
    SANDBOX.VisitorRayRechargeMinutes = nil
    local bag = makeItem(solo, "Base.Bag_ALICEpack_Army") or makeItem(solo, "Base.Bag_Schoolbag")
    bag._inv = newContainer(solo, "bag", bag)
    p1._inv:AddItem(bag)
    bag._inv:AddItem(gun)
    gun._ammo = 2
    solo:advance(40)
    check(gun._ammo == 4, "recharge dans un sac")
    gun._cond = 3
    solo:advance(10)
    check(gun._cond == gun._condMax, "état remis au maximum")
    local script = MOD_ITEMS["KnoxVisitor.VisitorRay"]
    check(tonumber(script.ConditionLowerChanceOneIn) >= 100000, "ne s'use presque jamais au tir (script)")
    check(tonumber(script.MaxAmmo) == env.KnoxVisitor.RAY_MAX, "MaxAmmo du script = 6 du mod")
    check(script.AmmoType == "knoxvisitor:visitor_ray_charge" and script.AmmoBox == nil, "pas de cellules")
    check(env.ISUnloadBulletsFromFirearm.isValid({ gun = gun }) == false, "décharger : refusé")
    check(env.ISRackFirearm.isValid({ gun = gun }) == false, "retirer une munition : refusé")
    local other = makeItem(solo, "Base.Pistol") or makeItem(solo, "KnoxVisitor.VisitorRayCharge")
    check(env.ISUnloadBulletsFromFirearm.isValid({ gun = other }) == true, "décharger une autre arme : permis")
    p1._inv:AddItem(gun)
    gun._ammo = 3
    gun._md.KV_chargeT = solo.hours
    p1._inv:AddItem(makeItem(solo, "KnoxVisitor.VisitorRayCharge"))
    p1._inv:AddItem(makeItem(solo, "KnoxVisitor.VisitorRayCharge"))
    solo:advance(1)
    check(countType(p1._inv, "KnoxVisitor.VisitorRayCharge") == 0 and gun._ammo == 5, "charges sorties : rentrées")
    local k7c = k7Container(solo)
    k7c:AddItem(gun)
    gun._ammo = 1
    gun._md.KV_chargeT = solo.hours
    solo:advance(300)
    check(gun._ammo == 1, "pas de recharge hors de l'inventaire d'un joueur")
    p1._inv:AddItem(gun)
    solo:advance(1)
    check(gun._ammo == 6, "repris : rattrape son retard, 6 au plus (" .. gun._ammo .. ")")
    ok("Rayon du Visiteur : un tir tue, 6 charges, +1 toutes les 20 min (option), même dans un sac, ne s'use pas, " ..
        "pas de cellules, décharger refusé")
end)

scenario("solo : la marque sur la carte (centre du site)", function()
    resetWorld()
    local solo = newProcess("solo", "solo"); forceSpot(solo, "D"); solo:boot()
    local pl = newPlayer(solo, "solo", 100, 100, 0, 0)
    solo.players = { pl }
    check(solo.env.KnoxVisitor.Site.revealOnMap(pl) == true, "revealOnMap rend vrai")
    local tex, txt
    for _, s in ipairs(solo.mapItem._symbols) do if s._kind == "texture" then tex = s else txt = s end end
    check(tex and tex._x == 6821 and tex._y == 7360, "symbole au centre du site L de D (déplacé)")
    check(txt and txt._text == "IGUI_KV_MapNote" and txt:getTranslatedText() == "<traduit:IGUI_KV_MapNote>",
        "note : la clé, traduite à l'affichage (addUntranslatedText)")
    check(#pl._halo == 1, "message au joueur")
    solo.env.KnoxVisitor.Site.revealOnMap(pl)
    check(#solo.mapItem._symbols == 2, "pas de doublon si on relit le rapport")
    resetWorld()
    MAP_ALLOWED = false
    local nomap = newProcess("solo", "sans carte"):boot()
    local p2 = newPlayer(nomap, "solo", 0, 0, 0, 0)
    nomap.players = { p2 }
    nomap.env.KnoxVisitor.Site.revealOnMap(p2)
    check(#p2._said == 1 and p2._said[1]:find("IGUI_KV_SiteDesc_" .. siteOf(nomap).spot, 1, true), "sans carte : le personnage décrit l'endroit")
    ok("carte (solo) : symbole et note « Zone Juliette » au centre du site, sans doublon ; sans carte : description")
end)

scenario("multijoueur : le serveur seul construit, les joueurs voient tout, chaque compte a son rayon", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    local server = newProcess("server", "serveur")
    SERVER = server
    forceSpot(server, "I")
    server:boot()
    local d = siteOf(server)
    local plan = planOf(server)
    local a = newProcess("client", "joueur A"); a.user = "alice"
    local b = newProcess("client", "joueur B"); b.user = "bob"
    CLIENTS = { a, b }
    a:boot(); b:boot()
    check(a.env.KnoxVisitor.Site.server == nil and b.env.KnoxVisitor.Site.server == nil, "server/KV_SiteServer.lua s'arrête chez les joueurs")
    check(siteOf(a) == nil or siteOf(a).spot == nil, "les joueurs ne tirent rien")
    local sa = newPlayer(server, "alice", plan.x, plan.y - 25, 11)
    local sb = newPlayer(server, "bob", plan.x + 25, plan.y, 12)
    server.players = { sa, sb }
    a.players = { newPlayer(a, "alice", plan.x, plan.y - 25, 11) }
    b.players = { newPlayer(b, "bob", plan.x + 25, plan.y, 12) }
    loadPlan(a, plan); loadPlan(b, plan)
    a:advance(20); b:advance(20)
    check(#clientObjects(a, plan) == 0 and #a.zombies == 0 and not a.vehicles, "rien chez un joueur tant que le serveur n'a rien fait")
    loadPlan(server, plan)
    server:advance(10)
    flush()
    local so, ao, bo = siteObjects(server, plan), clientObjects(a, plan), clientObjects(b, plan)
    check(#so > 100 and #ao == #so and #bo == #so, "les joueurs voient la même scène (" .. #so .. "/" .. #ao .. "/" .. #bo .. ")")
    local ghosts = 0
    for _, z in ipairs(a.zombies) do if z._ghost then ghosts = ghosts + 1 end end
    check(#server.zombies == 40 and #a.zombies == 40 and ghosts == 0, "zombies du serveur, pas de fantôme")
    check(a.vehicles and #a.vehicles == 2 and #server.vehicles == 2, "camions du serveur vus par les joueurs")
    -- sols et arbres chez le joueur ; érosion coupée chez lui aussi
    local floorsSame, erosion = true, 0
    for _, op in pairs(plan.squares) do
        local ssq, asq = sqAt(server, op.x, op.y), sqAt(a, op.x, op.y)
        if ssq._objects[1]._sprite._name ~= asq._objects[1]._sprite._name then floorsSame = false end
        for _, o in ipairs(asq._objects) do
            if op.clear and ssq._md.KV_sq == 1 then check(not instanceOf(o, "IsoTree"), "arbre enlevé aussi chez le joueur") end
        end
        if asq._erosionOff then erosion = erosion + 1 end
        check(not asq._md.KV_sq, "le joueur ne construit rien lui-même")
    end
    check(floorsSame, "même sol (terre, brûlé) chez les joueurs")
    check(erosion >= plan.count - 5, "érosion coupée chez le joueur aussi (" .. erosion .. "/" .. plan.count .. ")")
    ok("multijoueur : le serveur seul tire et construit ; les joueurs reçoivent objets, sols, zombies, camions, érosion coupée")

    -- revue I-3 : en multijoueur, le Rayon et la Lame vont directement dans l'inventaire de leur propriétaire (un autre
    -- joueur ne peut pas les prendre dans la caisse commune) ; le Coeur, unique, reste dans la caisse
    local RAY, BLADE, CORE = "KnoxVisitor.VisitorRay", "KnoxVisitor.VisitorBlade", "KnoxVisitor.VisitorCore"
    local pa, pb = a.players[1], b.players[1]
    sa._x, sa._y = d.k7.x + 0.5, d.k7.y + 2.5
    server:advance(1); flush()
    local sk7, ak7 = k7Container(server), k7Container(a)
    check(countType(sa._inv, RAY) == 1 and countType(pa._inv, RAY) == 1 and countType(sa._inv, BLADE) == 1
        and countType(pa._inv, BLADE) == 1, "un Rayon et une Lame dans l'inventaire de A, envoyés à son jeu")
    check(countType(sk7, RAY) == 0 and countType(sk7, BLADE) == 0 and countType(ak7, RAY) == 0,
        "rien pour A dans la caisse commune")
    check(countType(sk7, CORE) == 1 and countType(ak7, CORE) == 1 and countType(sa._inv, CORE) == 0,
        "le Coeur reste dans la caisse (premier arrivé), vu par A")
    check(#pa._halo == 2 and pa._halo[1] == "IGUI_KV_FoundRay" and pa._halo[2] == "IGUI_KV_FoundBlade" and #pb._halo == 0,
        "« Vous trouvez ... dans la caisse K-7 » chez A seul")
    local gunA
    for _, it in ipairs(sa._inv._items) do if it._fullType == RAY then gunA = it end end
    check(gunA._md.KV_owner == "user:alice" and gunA._ammo == 6, "le Rayon de A : à son nom, chargé")
    server:advance(5); flush()
    check(countType(sa._inv, RAY) == 1 and countType(sa._inv, BLADE) == 1 and #pa._halo == 2, "A n'en reçoit pas un deuxième")
    sb._x, sb._y = d.k7.x - 1.5, d.k7.y + 0.5
    server:advance(1); flush()
    check(countType(sb._inv, RAY) == 1 and countType(pb._inv, RAY) == 1 and countType(sb._inv, BLADE) == 1
        and countType(sk7, RAY) == 0 and #pb._halo == 2, "B reçoit les siens dans son inventaire")
    check(countType(sk7, CORE) == 1 and countType(sb._inv, CORE) == 0 and siteOf(server).givenCore.world
        and not siteOf(server).givenCore["user:bob"], "un seul Coeur pour tout le serveur")
    check(siteOf(server).given["user:alice"] and siteOf(server).given["user:bob"], "liste par compte sur le serveur")
    local gunB
    for _, it in ipairs(sb._inv._items) do if it._fullType == RAY then gunB = it end end
    local sc = newPlayer(server, "carol", d.k7.x + 0.5, d.k7.y - 1.5, 13)
    sc._inv:AddItem(gunB)
    server.players = { sa, sb, sc }
    server:advance(1); flush()
    check(countType(sc._inv, RAY) == 2 and siteOf(server).given["user:carol"], "carol porte celui de bob : le sien arrive")
    server.players = { sa, sb }
    local saved, world = deepcopy(server.moddata), server.world
    local server2 = newProcess("server", "serveur redémarré")
    server2.moddata, server2.world, server2.vehicles = saved, world, server.vehicles
    for _, sq in pairs(world.squares) do sq._proc = server2 end
    server2.hours, server2.minute = server.hours, server.minute
    SERVER = server2
    server2:boot()
    local s2a = newPlayer(server2, "alice", d.k7.x, d.k7.y + 1, 11)
    s2a._inv:AddItem(gunA)
    server2.players = { s2a }
    server2:advance(5); flush()
    check(countType(s2a._inv, RAY) == 1 and countType(k7Container(server2), RAY) == 0, "après redémarrage, A n'en a pas d'autre")
    ok("multijoueur : un rayon par compte (A, B, carol), un Coeur pour le serveur, même après un redémarrage du serveur")

    local aGun = findItemById(a, gunA._id)
    for _ = 1, 3 do shoot(server2, gunA); shoot(a, aGun) end
    check(gunA._ammo == 3 and aGun._ammo == 6, "le tir retire la charge sur le serveur seulement")
    gunA._ammo = 3
    a:advance(60)
    check(aGun._ammo == 6, "rien ne change chez le joueur tout seul")
    aGun._ammo = 3
    server2:advance(20); flush()
    check(gunA._ammo == 4 and aGun._ammo == 4, "recharge du serveur envoyée au joueur (" .. gunA._ammo .. "/" .. aGun._ammo .. ")")
    gunA._cond = 2
    server2:advance(1); flush()
    check(aGun._cond == aGun._condMax, "état remis au maximum, envoyé au joueur")
    ok("multijoueur : charges et état tenus par le serveur et envoyés au joueur")

    local pa, pb = a.players[1], b.players[1]
    local function marker(proc)
        for _, s in ipairs(proc.mapItem._symbols) do if s._kind == "texture" then return s end end
    end
    a.env.KnoxVisitor.Site.revealOnMap(pa)
    flush()
    check(marker(a) == nil, "sans le rapport dans son inventaire (sur le serveur), pas de réponse")
    s2a._inv:AddItem(makeItem(server2, "KnoxVisitor.JulietReport"))
    a.env.KnoxVisitor.Site.revealOnMap(pa)
    flush()
    check(marker(a) and marker(a)._x == plan.x and marker(a)._y == plan.y, "A : symbole posé à la réponse du serveur")
    check(marker(b) == nil, "B : rien")
    server2.players = { s2a, newPlayer(server2, "bob", 0, 0, 12) }
    server2.env.KnoxVisitor.Site.revealOnMap(server2.players[2])
    flush()
    check(marker(b) and marker(b)._x == plan.x, "appel côté serveur : la carte de B est marquée")
    a.env.KnoxVisitor.Site.revealOnMap(pa); flush()
    local texA = 0
    for _, s in ipairs(a.mapItem._symbols) do if s._kind == "texture" then texA = texA + 1 end end
    check(texA == 1, "pas de doublon")
    -- pas de site : le serveur répond « siteNone »
    resetWorld()
    SANDBOX.SiteEnabled = false
    local srv3 = newProcess("server", "serveur sans site")
    SERVER = srv3
    srv3:boot()
    local c3 = newProcess("client", "joueur A"); c3.user = "alice"
    CLIENTS = { c3 }
    c3:boot()
    local s3a = newPlayer(srv3, "alice", 0, 0, 11)
    s3a._inv:AddItem(makeItem(srv3, "KnoxVisitor.JulietReport"))
    srv3.players = { s3a }
    c3.players = { newPlayer(c3, "alice", 0, 0, 11) }
    c3.env.KnoxVisitor.Site.revealOnMap(c3.players[1])
    flush()
    check(#c3.players[1]._said == 1 and c3.players[1]._said[1] == "IGUI_KV_SiteNone", "multijoueur sans site : le personnage le dit")
    ok("multijoueur : chacun voit le site sur sa propre carte ; pas de site : le personnage le dit")
end)

scenario("infobulle du Rayon du Visiteur : charges et minutes avant la prochaine charge (solo, joueur MP)", function()
    resetWorld()
    local solo = newProcess("solo", "solo"):boot()
    local env = solo.env
    local p1 = newPlayer(solo, "solo", 0, 0, 0, 0)
    solo.players = { p1 }
    local gun = makeItem(solo, "KnoxVisitor.VisitorRay")
    env.KnoxVisitor.Ray.prepareNew(gun, solo.hours)
    p1._inv:AddItem(gun)
    local function show(proc, item)
        local tip = TooltipC.make({ _h = 0, _rows = {} })
        local ui = { item = item, tooltip = tip }
        proc.env.ISToolTipInv.render(ui)
        check(ui.item == item, "l'objet de l'infobulle est remis après le dessin")
        return tip
    end
    local t = show(solo, gun)
    check(t._gameLines == 2, "les lignes du jeu sont dessinées (mesure et dessin)")
    check(#t._rows == 2 and t._rows[1].label == "Tooltip_KV_RayCharges" and t._rows[1].value == "6 / 6"
        and t._rows[2].label == "Tooltip_KV_RayFull", "plein : « Charges 6 / 6 » et « Charges au maximum »")
    check(t._rows[1].y == 95 and t:getHeight() == 100 + 2 * 14, "nos lignes sous celles du jeu, hauteur agrandie")
    solo:advance(3) -- tir hors des multiples de 10 minutes : la charge revient à la minute près
    for _ = 1, 2 do shoot(solo, gun) end
    solo:advance(5)
    t = show(solo, gun)
    check(t._rows[1].value == "4 / 6" and t._rows[2].label == "Tooltip_KV_RayNextCharge"
        and t._rows[2].value == "Tooltip_KV_RayMinutes(15)", "4 charges, prochaine dans 15 min (" .. tostring(t._rows[2].value) .. ")")
    solo:advance(15)
    t = show(solo, gun)
    check(t._rows[1].value == "5 / 6" and t._rows[2].value == "Tooltip_KV_RayMinutes(20)", "une charge revenue à la minute près")
    -- une autre arme : rien d'ajouté ; un autre mod qui enveloppe aussi render (la Lame) : les deux marchent
    local other = makeItem(solo, "Base.Pistol") or makeItem(solo, "KnoxVisitor.VisitorRayCharge")
    check(#show(solo, other)._rows == 0, "autre objet : infobulle du jeu seulement")
    local inner = env.ISToolTipInv.render
    local seen = nil
    env.ISToolTipInv.render = function(self, ...)
        seen = self.item:getFullType()
        return inner(self, ...)
    end
    t = show(solo, gun)
    check(seen == "KnoxVisitor.VisitorRay" and #t._rows == 2, "un autre mod qui enveloppe render : les deux marchent")
    env.ISToolTipInv.render = inner
    ok("infobulle (solo) : « Charges 6 / 6 », puis « 4 / 6, prochaine dans 15 min de jeu » ; autres objets intacts ; " ..
        "chaînage avec un autre mod")

    -- multijoueur : le joueur voit les charges et l'horloge envoyées par le serveur (syncHandWeaponFields + ModData)
    resetWorld()
    local server = newProcess("server", "serveur")
    SERVER = server
    server:boot()
    local a = newProcess("client", "joueur A"); a.user = "alice"
    CLIENTS = { a }
    a:boot()
    local sa = newPlayer(server, "alice", 0, 0, 11)
    server.players = { sa }
    a.players = { newPlayer(a, "alice", 0, 0, 11) }
    local sg = makeItem(server, "KnoxVisitor.VisitorRay")
    server.env.KnoxVisitor.Ray.prepareNew(sg, server.hours)
    sa._inv:AddItem(sg)
    local cg = makeItem(a, "KnoxVisitor.VisitorRay"); cg._id = sg._id; cg._ammo = 6; cg._md = deepcopy(sg._md)
    a.players[1]._inv:AddItem(cg)
    for _ = 1, 3 do shoot(server, sg) end
    server:advance(25); a:advance(25); flush()
    local tc = show(a, cg)
    check(cg._ammo == sg._ammo and tc._rows[1].value == "4 / 6", "joueur : charges du serveur (" .. tostring(tc._rows[1].value) .. ")")
    check(tc._rows[2].label == "Tooltip_KV_RayNextCharge", "joueur : prochaine charge annoncée")
    ok("infobulle (multijoueur) : le joueur voit les charges et l'attente tenues par le serveur")
end)

---------------------------------------------------------------------------------------------------
-- Contrôles des fichiers : options, traductions, chaînes ASCII, syntaxe Kahlua.
local function parseJson(path)
    local s = readFile(path)
    check(s ~= nil, "fichier absent : " .. path)
    local t, i = {}, 1
    local function ws() i = s:find("[^%s]", i) or #s + 1 end
    local function str()
        check(s:sub(i, i) == '"', "JSON : chaîne attendue (" .. path .. " @" .. i .. ")")
        local j, out = i + 1, {}
        while true do
            local c = s:sub(j, j)
            check(c ~= "", "JSON : chaîne non fermée (" .. path .. ")")
            if c == '"' then break end
            if c == "\\" then
                local e = s:sub(j + 1, j + 1)
                local map = { n = "\n", t = "\t", ['"'] = '"', ["\\"] = "\\", ["/"] = "/" }
                if e == "u" then table.insert(out, "?"); j = j + 6
                else check(map[e] ~= nil, "JSON : échappement inconnu (" .. path .. ")"); table.insert(out, map[e]); j = j + 2 end
            else
                table.insert(out, c); j = j + 1
            end
        end
        i = j + 1
        return table.concat(out)
    end
    ws(); check(s:sub(i, i) == "{", "JSON : { attendu (" .. path .. ")"); i = i + 1
    ws()
    if s:sub(i, i) == "}" then return t end
    while true do
        ws(); local k = str(); ws()
        check(s:sub(i, i) == ":", "JSON : « : » attendu (" .. path .. ")"); i = i + 1
        ws(); local v = str()
        check(t[k] == nil, "JSON : clé en double " .. k .. " (" .. path .. ")")
        t[k] = v
        ws()
        local c = s:sub(i, i); i = i + 1
        if c == "}" then break end
        check(c == ",", "JSON : « , » attendue (" .. path .. ")")
    end
    ws()
    check(i > #s, "JSON : texte après la fin (" .. path .. ")")
    return t
end

-- Chaînes littérales d'un fichier Lua (hors commentaires).
local function luaStrings(src)
    local out, i = {}, 1
    while i <= #src do
        local c = src:sub(i, i)
        if src:sub(i, i + 1) == "--" then
            local lvl = src:match("^%-%-%[(=*)%[", i)
            if lvl then
                local e = src:find("]" .. lvl .. "]", i, true)
                i = (e or #src) + #lvl + 2
            else
                i = (src:find("\n", i, true) or #src) + 1
            end
        elseif c == '"' or c == "'" then
            local j = i + 1
            while j <= #src and src:sub(j, j) ~= c do
                if src:sub(j, j) == "\\" then j = j + 1 end
                j = j + 1
            end
            table.insert(out, { s = src:sub(i + 1, j - 1), line = select(2, src:sub(1, i):gsub("\n", "")) + 1 })
            i = j + 1
        elseif src:match("^%[=*%[", i) then
            local lvl = src:match("^%[(=*)%[", i)
            local e = src:find("]" .. lvl .. "]", i, true) or #src
            table.insert(out, { s = src:sub(i + #lvl + 2, e - 1), line = select(2, src:sub(1, i):gsub("\n", "")) + 1 })
            i = e + #lvl + 2
        else
            i = i + 1
        end
    end
    return out
end

local function luaCode(src) -- le code sans chaînes ni commentaires
    local s = src:gsub("%-%-%[(=*)%[.-%]%1%]", ""):gsub("%-%-[^\n]*", "")
    s = s:gsub('"[^"\n]*"', '""'):gsub("'[^'\n]*'", "''")
    return s
end

---------------------------------------------------------------------------------------------------
-- Intégration 0.1.0 : les quatre lots ensemble (port, lame, soucoupe, coeur), avec leurs vrais fichiers.
local function noErrorLogged(proc, tag)
    for _, l in ipairs(proc.logs) do
        local low = l:lower()
        check(not low:find("error", 1, true) and not low:find("unknown prop", 1, true) and not low:find("bad rotation", 1, true),
            tag .. " : erreur dans le journal : " .. l)
    end
end

-- Un site L entier : chaque case une fois, le cratère A + D, le camion du poste avec la moitié B, le poste.
local function checkFullL(proc, plan, tag)
    local KVp = proc.env.KnoxVisitor
    local S = srvOf(proc)
    check(plan.size == "L" and plan.saucer == "model" and plan.truck == "vehicles" and plan.post, tag .. " : plan L avec la soucoupe, le convoi et le poste")
    check(marked(proc, plan) == plan.count and S.stats.squares == plan.count,
        tag .. " : chaque case construite une seule fois (" .. S.stats.squares .. "/" .. plan.count .. ")")
    -- cratère : A + D, chaque morceau à sa place, une fois ; pas de B au cratère
    local want, wantN = {}, 0
    for _, g in ipairs({ "A", "D" }) do
        local ox, oy = KVp.Saucer.pairOffset(g, plan.saucerRot)
        local e, n2 = expectedPieces(KVp.SaucerData.groups[g], plan.x + ox, plan.y + oy, plan.saucerRot, "KnoxVisitor.")
        for k, models in pairs(e) do want[k] = want[k] or {}; for m in pairs(models) do want[k][m] = true end end
        wantN = wantN + n2
    end
    local sp, twice = pieces(proc, "KV_saucer")
    check(#sp == wantN and twice == 0, tag .. " : cratère A + D, chaque morceau une fois (" .. #sp .. "/" .. wantN .. ")")
    for _, o in ipairs(sp) do
        check(o._md.KV_saucer ~= "B", tag .. " : pas de moitié B au cratère")
        check(want[o._sq._x .. "," .. o._sq._y][o._spriteModel], tag .. " : morceau de soucoupe à sa place")
    end
    -- 0.2.0 : le convoi du poste en véhicules (tracteur + remorque avec la moitié B), attelé ; plus d'accessoire statique
    local pp = pieces(proc, "KV_prop")
    local tr, tl = convoyOf(proc)
    check(#pp == 0 and #tr == 1 and #tl == 1 and tr[1]:getVehicleTowing() == tl[1],
        tag .. " : convoi attelé, pas de camion statique (" .. #pp .. " morceaux, " .. #tr .. " + " .. #tl .. " véhicules)")
    check(S.stats.props == nil and S.stats.saucer == wantN, tag .. " : chaque morceau posé par un seul appel (" ..
        tostring(S.stats.props) .. ", " .. tostring(S.stats.saucer) .. "/" .. wantN .. ")")
    -- la tuile appliances_misc_01_1 est réservée au générateur de Ray Generator : jamais posée par Knox Visitor
    for _, sq in pairs(proc.world.squares) do
        for _, o in ipairs(sq._objects) do
            check(o._sprite._name ~= "appliances_misc_01_1", tag .. " : tuile réservée à Ray Generator posée")
        end
    end
    -- le poste : baraque, grillage, véhicules (4 du site + 3 du poste), zombies (120 + 60)
    local walls, fence = 0, 0
    for _, o in ipairs(siteObjects(proc, plan)) do
        local nm = o._sprite._name
        if nm:find("^industry_trucks_01_") then walls = walls + 1 end
        if nm:find("^fencing_01_5") or nm:find("^fencing_01_6") then fence = fence + 1 end
    end
    check(walls == 19 and fence >= 70, tag .. " : le poste (baraque " .. walls .. ", grillage " .. fence .. ")")
    local vehicles = 0
    for _, v in ipairs(proc.vehicles or {}) do if v._md.KV_site then vehicles = vehicles + 1 end end
    check(vehicles == 9, tag .. " : 9 véhicules : 4 du site, 3 du poste, le convoi (" .. vehicles .. ")")
    check(#proc.zombies == 180, tag .. " : 120 + 60 zombies (" .. #proc.zombies .. ")")
end

-- La caisse K-7 : contenu par type.
local function k7Has(c, ray, blade, core)
    return countType(c, "KnoxVisitor.VisitorRay") == ray and countType(c, "KnoxVisitor.VisitorBlade") == blade
        and countType(c, "KnoxVisitor.VisitorCore") == core
end

scenario("intégration 0.1.0 : site L entier, soucoupe A + D, camion avec la moitié B, poste, caisse K-7 (solo, serveur + 2 joueurs)", function()
    -- solo
    resetWorld()
    local solo = newProcess("solo", "solo L")
    forceSpot(solo, "D")
    solo:boot()
    local plan = planOf(solo)
    local p1 = newPlayer(solo, "solo", plan.x + 200, plan.y, 0, 0)
    solo.players = { p1 }
    loadPlan(solo, plan, 3)
    solo:advance(12)
    loadPlan(solo, plan, 3)                 -- recharger les mêmes cases ne reconstruit rien
    solo:advance(12)
    checkFullL(solo, plan, "solo")
    local d = siteOf(solo)
    p1._x, p1._y = d.k7.x + 0.5, d.k7.y + 2.5
    solo:advance(1)
    local k7 = k7Container(solo)
    check(k7Has(k7, 1, 1, 1), "solo : la caisse K-7 donne le Rayon, la Lame et le Coeur")
    local blade, core
    for _, it in ipairs(k7._items) do
        if it._fullType == "KnoxVisitor.VisitorBlade" then blade = it elseif it._fullType == "KnoxVisitor.VisitorCore" then core = it end
    end
    check(blade._md.KV_bladeCharge == 1 and not blade:isActivated() and core._md.fuel == 10, "solo : Lame pleine et éteinte, Coeur plein")
    solo:advance(30)
    check(k7Has(k7, 1, 1, 1), "solo : un de chaque, pas de second")
    noErrorLogged(solo, "solo")
    -- ordre de chargement inverse dans chaque dossier : même résultat (pas d'appel d'un fichier à l'autre au chargement)
    resetWorld()
    local rev = newProcess("solo", "solo L, ordre inverse")
    rev.reverse = true
    forceSpot(rev, "D")
    rev:boot()
    local prev = planOf(rev)
    loadPlan(rev, prev, 3)
    rev:advance(12)
    checkFullL(rev, prev, "ordre inverse")
    noErrorLogged(rev, "ordre inverse")
    -- aux 9 endroits et dans les 3 tailles (poste compris) : jamais la tuile du générateur de Ray Generator
    local P = solo.env.KnoxVisitor.Site.Plan
    for _, spot in ipairs(solo.env.KnoxVisitor.Site.SPOTS) do
        for _, size in ipairs({ "S", "M", "L" }) do
            local pl = P.build(spot.id, size, 0, { post = size == "L", postZombies = 0 })
            for _, op in pairs(pl.squares) do
                for _, o in ipairs(op.objs or {}) do
                    check(o.sprite ~= "appliances_misc_01_1", spot.id .. " " .. size .. " : tuile réservée à Ray Generator dans le plan")
                end
            end
        end
    end
    ok("intégration (solo) : site L entier, chaque case une fois ; cratère A + D ; camion du poste avec la moitié B ; " ..
        "poste ; K-7 = Rayon + Lame + Coeur ; même chose avec les fichiers chargés dans l'ordre inverse")

    -- serveur dédié + 2 joueurs
    resetWorld()
    local server = newProcess("server", "serveur L")
    SERVER = server
    forceSpot(server, "D")
    server:boot()
    local splan = planOf(server)
    local a = newProcess("client", "joueur A"); a.user = "alice"
    local b = newProcess("client", "joueur B"); b.user = "bob"
    CLIENTS = { a, b }
    a:boot(); b:boot()
    check(a.env.KnoxVisitor.Saucer == nil and a.env.KnoxVisitor.Props == nil and a.env.KnoxVisitor.Site.server == nil,
        "joueur : les fichiers de server/ s'arrêtent (soucoupe, props, site)")
    local sa = newPlayer(server, "alice", splan.x + 200, splan.y, 11)
    local sb = newPlayer(server, "bob", splan.x + 210, splan.y, 12)
    server.players = { sa, sb }
    a.players = { newPlayer(a, "alice", splan.x + 200, splan.y, 11) }
    b.players = { newPlayer(b, "bob", splan.x + 210, splan.y, 12) }
    loadPlan(a, splan, 3); loadPlan(b, splan, 3)
    a:advance(12); b:advance(12)
    loadPlan(server, splan, 3)
    server:advance(12)
    flush()
    checkFullL(server, splan, "serveur")
    for _, cl in ipairs({ a, b }) do
        local sSa, sPr = pieces(server, "KV_saucer"), pieces(server, "KV_prop")
        local cSa, tw1 = pieces(cl, "KV_saucer")
        local cPr, tw2 = pieces(cl, "KV_prop")
        check(#cSa == #sSa and #cPr == #sPr and tw1 == 0 and tw2 == 0,
            cl.name .. " : voit la soucoupe et le camion du serveur (" .. #cSa .. "/" .. #sSa .. ", " .. #cPr .. "/" .. #sPr .. ")")
        for _, o in ipairs(cPr) do check(o._spriteModel and o._spriteModel:find("^KnoxVisitor%.TruckV1"), cl.name .. " : modèle du camion reçu") end
        for _, o in ipairs(cSa) do check(o._spriteModel and o._spriteModel:find("^KnoxVisitor%.Saucer[AD]_"), cl.name .. " : modèle de la soucoupe reçu") end
        check(#cl.zombies == 180, cl.name .. " : les zombies du serveur (" .. #cl.zombies .. ")")
        local seen, why = clientSeesHitched(cl)
        check(seen, cl.name .. " : voit le convoi attelé du serveur (" .. why .. ")")
        for _, op in pairs(splan.squares) do
            local sq = sqAt(cl, op.x, op.y)
            check(sq and not sq._md.KV_sq, cl.name .. " : le joueur ne construit rien lui-même")
        end
    end
    local sd = siteOf(server)
    sa._x, sa._y = sd.k7.x + 0.5, sd.k7.y + 2.5
    server:advance(1); flush()
    local sk7, ak7, bk7 = k7Container(server), k7Container(a), k7Container(b)
    -- revue I-3 : le Rayon et la Lame d'alice dans son inventaire (et chez son jeu) ; le Coeur dans la caisse, vu par tous
    check(k7Has(sk7, 0, 0, 1) and k7Has(ak7, 0, 0, 1) and k7Has(bk7, 0, 0, 1) and k7Has(sa._inv, 1, 1, 0)
        and k7Has(a.players[1]._inv, 1, 1, 0) and k7Has(b.players[1]._inv, 0, 0, 0),
        "serveur : alice arrive, son Rayon et sa Lame dans son inventaire, le Coeur dans la caisse, vu par les deux joueurs")
    -- bob arrive : un Rayon et une Lame pour lui, pas de second Coeur
    sb._x, sb._y = sd.k7.x - 1.5, sd.k7.y + 0.5
    server:advance(2); flush()
    check(k7Has(sk7, 0, 0, 1) and k7Has(sb._inv, 1, 1, 0) and k7Has(b.players[1]._inv, 1, 1, 0) and k7Has(sa._inv, 1, 1, 0),
        "serveur : bob reçoit son Rayon et sa Lame, le Coeur reste unique")
    check(sd.given["user:alice"] and sd.given["user:bob"] and sd.givenBlade["user:alice"] and sd.givenBlade["user:bob"]
        and sd.givenCore.world and not sd.givenCore["user:bob"], "listes par compte (Rayon, Lame), Coeur par monde")
    noErrorLogged(server, "serveur")
    noErrorLogged(a, "joueur A")
    ok("intégration (serveur + 2 joueurs) : le serveur seul construit ; les joueurs reçoivent soucoupe A + D, camion et " ..
        "moitié B avec leurs modèles ; un Rayon et une Lame par compte, un seul Coeur")
end)

scenario("intégration 0.1.0 : infobulles Rayon + Lame enchaînées une fois, menu [KV debug] unique, rechargement", function()
    resetWorld()
    local solo = newProcess("solo", "solo")
    solo:boot()
    local env = solo.env
    local p1 = newPlayer(solo, "solo", 0, 0, 0, 0)
    solo.players = { p1 }
    local gun = makeItem(solo, "KnoxVisitor.VisitorRay")
    env.KnoxVisitor.Ray.prepareNew(gun, solo.hours)
    local blade = makeItem(solo, "KnoxVisitor.VisitorBlade")
    env.KnoxVisitor.Blade.prepareNew(blade, solo.hours)
    local plain = makeItem(solo, "KnoxVisitor.VisitorRayCharge")
    local function show(item)
        local tip = TooltipC.make({ _h = 0, _rows = {} })
        local ui = { item = item, tooltip = tip }
        env.ISToolTipInv.render(ui)
        check(ui.item == item and env.KnoxVisitor.tooltipRelay == nil, "objet remis, relais effacé après le dessin")
        return tip
    end
    local function labels(t)
        local out = {}
        for _, r in ipairs(t._rows) do table.insert(out, r.label) end
        return table.concat(out, ",")
    end
    local function checkAll(tag)
        local tr, tb, tp = show(gun), show(blade), show(plain)
        check(labels(tr) == "Tooltip_KV_RayCharges,Tooltip_KV_RayFull" and tr._gameLines == 2, tag .. " : rayon, ses 2 lignes une fois (" .. labels(tr) .. ")")
        check(labels(tb) == "Tooltip_KV_BladeCharge,Tooltip_KV_BladeFull" and tb._gameLines == 2, tag .. " : lame, ses 2 lignes une fois (" .. labels(tb) .. ")")
        check(#tp._rows == 0 and tp._gameLines == 2, tag .. " : autre objet, infobulle du jeu seulement")
    end
    checkAll("chargement")
    check(env.ISToolTipInv.KV_rayTooltip and env.ISToolTipInv.KV_bladeTooltip, "les deux enveloppes posées")
    local render = env.ISToolTipInv.render
    local activate = env.ISInventoryPaneContextMenu.onActivateItem
    -- rechargement des fichiers (debug) : pas de seconde enveloppe
    for _, k in ipairs({ "client/KnoxVisitor/KV_RayTooltip.lua", "client/KnoxVisitor/KV_BladeClient.lua", "client/KnoxVisitor/KV_DebugMenu.lua",
                         "client/KnoxVisitor/KV_SaucerClient.lua", "client/KnoxVisitor/KV_ConvoyClient.lua" }) do
        solo.loaded[k] = nil
        solo:loadFile(k)
    end
    check(env.ISToolTipInv.render == render and env.ISInventoryPaneContextMenu.onActivateItem == activate,
        "rechargement : ISToolTipInv.render et onActivateItem pas enveloppés deux fois")
    checkAll("rechargé")
    -- menu de debug : un seul « [KV debug] » (sous-menus Saucer et Visitor's Core), -debug ou administrateur
    local function fill(proc)
        local menu = newMenu()
        proc:fire("OnFillWorldObjectContextMenu", 0, menu, {}, false)
        return menu
    end
    check(#fill(solo)._options == 0, "sans -debug ni administrateur : pas de menu de debug")
    solo.debug = true
    local m = fill(solo)
    check(#m._options == 1 and m._options[1].name == "[KV debug]" and m._options[1].subMenu, "-debug : un seul menu [KV debug]")
    local sub = m._options[1].subMenu._options
    check(#sub == 3 and sub[1].name == "Saucer" and sub[2].name == "Convoy" and sub[3].name == "Visitor's Core"
        and sub[1].subMenu and sub[2].subMenu and sub[3].subMenu, "[KV debug] > Saucer, Convoy, Visitor's Core")
    check(#sub[1].subMenu._options == 12 and #sub[2].subMenu._options == 4 and #sub[3].subMenu._options == 2,
        "options de la soucoupe (12), du convoi (4) et du Coeur (2)")
    -- multijoueur : un administrateur (sans -debug) demande, le serveur vérifie et agit
    resetWorld()
    local server = newProcess("server", "serveur")
    SERVER = server
    server:boot()
    server.debug = true
    local c = newProcess("client", "admin"); c.user = "root"; c.admin = true
    CLIENTS = { c }
    c:boot()
    loadArea(server, 100, 100, 20); loadArea(c, 100, 100, 20)
    local root = newPlayer(server, "root", 100, 100, 7)
    root._caps = { AddItem = true, UseBrushToolManager = true }      -- droits d'administrateur (rôle du serveur)
    local srvBob = newPlayer(server, "bob", 102, 100, 8)              -- joueur ordinaire, sur le même serveur -debug
    server.players = { root, srvBob }
    c.players = { newPlayer(c, "root", 100, 100, 7) }
    -- revue M-5 : serveur lancé avec -debug, joueur ordinaire (client modifié) : le serveur refuse tout
    local bobC = newProcess("client", "bob"); bobC.user = "bob"; bobC.debug = true
    table.insert(CLIENTS, bobC)
    bobC:boot()
    loadArea(bobC, 100, 100, 20)
    bobC.players = { newPlayer(bobC, "bob", 102, 100, 8) }
    bobC.env.sendClientCommand(bobC.players[1], "KnoxVisitor", "coreDebug", { action = "spawn" })
    bobC.env.sendClientCommand(bobC.players[1], "KnoxVisitor", "saucerDebug", { action = "crater", x = 102, y = 100, rot = 0 })
    flush()
    check(#srvBob._inv._items == 0 and #pieces(server, "KV_saucer") == 0 and logged(server, "debug command refused for bob"),
        "serveur -debug : un joueur sans droit n'a ni Coeur ni soucoupe (" .. #srvBob._inv._items .. ")")
    local cm = fill(c)
    check(#cm._options == 1, "administrateur : le menu [KV debug]")
    local crater
    for _, o in ipairs(cm._options[1].subMenu._options[1].subMenu._options) do if o.name:find("crater") then crater = o end end
    crater.onSelect(crater.target, table.unpack(crater.params))
    flush()
    local sp = pieces(server, "KV_saucer")
    local cp = pieces(c, "KV_saucer")
    local KVs = server.env.KnoxVisitor
    check(#sp == #KVs.SaucerData.groups.A + #KVs.SaucerData.groups.D and #cp == #sp, "cratère de debug posé par le serveur, vu par le joueur (" .. #sp .. ")")
    check(#c.players[1]._said == 1, "réponse du serveur dite par le personnage")
    ok("intégration : infobulles du Rayon et de la Lame enchaînées, une série de lignes chacune, rien en double après " ..
        "un rechargement ; un seul menu [KV debug] (Saucer, Convoy, Visitor's Core) pour -debug ou administrateur")
end)

scenario("arrêt brutal (revue I-1) : l'endroit vient du monde (graine, sinon nom de la sauvegarde), jamais d'un nouveau tirage", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    local solo = newProcess("solo", "graine Knox-1993")
    solo.worldSeed = "Knox-1993"
    solo:boot()
    local d = siteOf(solo)
    local first = d.spot
    check(first and logged(solo, "(from seed)"), "endroit calculé depuis la graine du monde")
    local plan = planOf(solo)
    loadPlan(solo, plan)
    solo.players = { newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0) }
    solo:advance(10)
    check(d.started and d.k7, "site construit, caisse K-7 posée")
    local nObj = #siteObjects(solo, plan)
    local function k7Crates(proc)
        local n = 0
        for _, sq in pairs(proc.world.squares) do
            for _, o in ipairs(sq._objects) do if o._md.KV_K7 then n = n + 1 end end
        end
        return n
    end
    -- arrêt brutal : le ModData global n'a jamais été enregistré (vide), la carte si ; un autre hasard à chaque démarrage
    for round = 1, 4 do
        local q = newProcess("solo", "après plantage " .. round)
        q.worldSeed = "Knox-1993"
        q.seed = 1000 + 7919 * round
        q.world, q.vehicles = solo.world, solo.vehicles
        for _, sq in pairs(q.world.squares) do sq._proc = q end
        q:boot()
        check(siteOf(q).spot == first, "plantage " .. round .. " : même endroit (" .. tostring(siteOf(q).spot) .. "/" .. first .. ")")
        q.players = { newPlayer(q, "solo", plan.x, plan.y - 30, 0, 0) }
        q:advance(12)
        check(siteOf(q).started and #siteObjects(q, planOf(q)) == nObj and #q.zombies == 0 and k7Crates(q) == 1,
            "plantage " .. round .. " : site reconnu, rien de construit ailleurs ni en double, une seule caisse K-7")
    end
    -- d'un monde à l'autre : la graine change l'endroit (au moins 6 des 9 endroits sur 40 graines)
    local seen, nSeen = {}, 0
    for i = 1, 40 do
        local w = newProcess("solo", "graine " .. i)
        w.worldSeed = "monde-" .. i
        w:boot()
        local sp = siteOf(w).spot
        if not seen[sp] then seen[sp] = true; nSeen = nSeen + 1 end
    end
    check(nSeen >= 6, "la graine fait varier l'endroit (" .. nSeen .. " endroits sur 40 mondes)")
    -- sans graine : le nom de la sauvegarde, toujours le même pour une sauvegarde donnée
    local function spotFor(seedStr, saveName, rrgSpot)
        local w = newProcess("solo", "sans graine")
        w.worldSeed, w.saveName = seedStr, saveName
        if rrgSpot then w.moddata.RetroRayGun_Site = { built = true, spot = rrgSpot } end
        w:boot()
        return siteOf(w).spot, w
    end
    local s1, w1 = spotFor("", "Sauvegarde-A")
    local s2 = spotFor("", "Sauvegarde-A")
    check(s1 and s1 == s2 and logged(w1, "(from save)"), "sans graine : le nom de la sauvegarde décide, toujours pareil")
    local variety = {}
    for i = 1, 12 do variety[spotFor("", "save-" .. i)] = true end
    local nv = 0
    for _ in pairs(variety) do nv = nv + 1 end
    check(nv >= 3, "le nom de la sauvegarde fait varier l'endroit (" .. nv .. ")")
    local s3, w3 = spotFor("", "")
    check(s3 and logged(w3, "(from random)"), "ni graine ni nom : tirage au hasard en dernier recours")
    -- le site de Retro Ray Gun 0.3.0 est évité, et le résultat reste le même à chaque démarrage
    local avoided = spotFor("Knox-1993", "x", first)
    local avoided2 = spotFor("Knox-1993", "y", first)
    check(avoided ~= first and avoided == avoided2, "endroit de Retro Ray Gun évité, résultat stable (" .. tostring(avoided) .. ")")
    ok("arrêt brutal : l'endroit est calculé depuis la graine du monde (ou le nom de la sauvegarde) ; après 4 plantages " ..
        "sans ModData global, même endroit, rien de reconstruit ; " .. nSeen .. " endroits sur 40 graines")
end)

scenario("caisse K-7 (revue I-2) : « déjà donné » noté aussi dans la caisse, retrouvé après un arrêt brutal", function()
    local RAY, BLADE, CORE = "KnoxVisitor.VisitorRay", "KnoxVisitor.VisitorBlade", "KnoxVisitor.VisitorCore"
    -- solo : le joueur prend tout, pose le Coeur chez lui (plus d'objet d'inventaire), range le Rayon et la Lame dans un
    -- coffre de sa base ; le jeu plante : le ModData global revient à l'état d'avant la remise
    resetWorld()
    SANDBOX.SiteSize = 1
    local solo = newProcess("solo", "solo"); forceSpot(solo, "E"); solo:boot()
    local plan = planOf(solo)
    loadPlan(solo, plan)
    local p = newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0)
    solo.players = { p }
    solo:advance(10)
    local before = deepcopy(solo.moddata)          -- dernière sauvegarde : caisse posée, rien de donné
    local d = siteOf(solo)
    p._x, p._y = d.k7.x + 2.5, d.k7.y + 0.5
    solo:advance(1)
    local k7 = k7Container(solo)
    check(k7Has(k7, 1, 1, 1), "la caisse reçoit le Rayon, la Lame et le Coeur")
    local crate = k7._owner
    local box = crate._md.KV_given
    check(type(box) == "table" and box.given.world and box.givenBlade.world and box.givenCore.world,
        "« déjà donné » écrit dans le ModData de la caisse (Rayon, Lame, Coeur)")
    check((solo.modDataSent or 0) >= 1, "solo : caisse marquée pour un enregistrement anticipé (transmitModData -> flagForHotSave)")
    local chest = newContainer(solo, "crate", nil)
    for i = #k7._items, 1, -1 do
        local it = k7._items[i]
        if it._fullType == RAY or it._fullType == BLADE then chest:AddItem(it)
        elseif it._fullType == CORE then k7:DoRemoveItem(it) end      -- posé chez lui : devenu un générateur
    end
    local q = newProcess("solo", "après plantage")
    q.moddata, q.world, q.vehicles = deepcopy(before), solo.world, solo.vehicles
    for _, sq in pairs(q.world.squares) do sq._proc = q end
    q:boot()
    check(not (siteOf(q).given or {}).world and not (siteOf(q).givenCore or {}).world, "ModData global d'avant la remise")
    q.players = { newPlayer(q, "solo", d.k7.x + 1.5, d.k7.y + 0.5, 0, 0) }
    q:advance(5)
    check(k7Has(k7Container(q), 0, 0, 0) and k7Has(q.players[1]._inv, 0, 0, 0), "rien de redonné : ni Rayon, ni Lame, ni Coeur")
    check(siteOf(q).given.world and siteOf(q).givenBlade.world and siteOf(q).givenCore.world,
        "les listes du ModData global reprises de la caisse")
    -- l'inverse : la caisse a perdu sa note (ancienne sauvegarde), le ModData global la lui redonne
    crate._md.KV_given = nil
    q:advance(1)
    check(k7Has(k7Container(q), 0, 0, 0) and crate._md.KV_given and crate._md.KV_given.givenCore.world,
        "la caisse reprend les listes du ModData global")
    ok("solo : « déjà donné » dans la caisse K-7 et dans le ModData global ; après un arrêt brutal (Coeur posé, armes " ..
        "rangées ailleurs), rien de redonné")

    -- serveur : alice a reçu les siens puis les a rangés ; le serveur plante ; alice revient, bob arrive pour la 1re fois
    resetWorld()
    SANDBOX.SiteSize = 1
    local server = newProcess("server", "serveur")
    SERVER = server
    forceSpot(server, "H")
    server:boot()
    local splan = planOf(server)
    local a = newProcess("client", "joueur A"); a.user = "alice"
    CLIENTS = { a }
    a:boot()
    loadPlan(server, splan); loadPlan(a, splan)
    local sa = newPlayer(server, "alice", splan.x, splan.y - 25, 11)
    server.players = { sa }
    a.players = { newPlayer(a, "alice", splan.x, splan.y - 25, 11) }
    server:advance(10); flush()
    local sbefore = deepcopy(server.moddata)
    local sd = siteOf(server)
    sa._x, sa._y = sd.k7.x + 0.5, sd.k7.y + 2.5
    server:advance(1); flush()
    check(k7Has(sa._inv, 1, 1, 0) and k7Has(k7Container(server), 0, 0, 1), "alice : Rayon et Lame dans son inventaire")
    local scrate = k7Container(server)._owner
    check(scrate._md.KV_given.given["user:alice"] and scrate._md.KV_given.givenBlade["user:alice"], "caisse : alice notée")
    check(k7Container(a)._owner._md.KV_given and k7Container(a)._owner._md.KV_given.given["user:alice"],
        "le ModData de la caisse est renvoyé aux joueurs (transmitModData)")
    for i = #sa._inv._items, 1, -1 do sa._inv:DoRemoveItem(sa._inv._items[i]) end   -- rangés dans un coffre de sa base
    local server2 = newProcess("server", "serveur redémarré")
    server2.moddata, server2.world, server2.vehicles = deepcopy(sbefore), server.world, server.vehicles
    for _, sq in pairs(server.world.squares) do sq._proc = server2 end
    SERVER = server2
    server2:boot()
    local s2a = newPlayer(server2, "alice", sd.k7.x + 0.5, sd.k7.y + 1.5, 11)
    local s2b = newPlayer(server2, "bob", sd.k7.x - 1.5, sd.k7.y + 0.5, 12)
    server2.players = { s2a, s2b }
    server2:advance(3); flush()
    check(k7Has(s2a._inv, 0, 0, 0), "après le plantage du serveur, alice n'en reçoit pas d'autres")
    check(k7Has(s2b._inv, 1, 1, 0) and k7Has(k7Container(server2), 0, 0, 1), "bob reçoit les siens ; le Coeur reste unique")
    ok("serveur : « déjà donné » par compte retrouvé dans la caisse après un plantage ; renvoyé aux joueurs")
end)

scenario("caisse K-7 (revue M-7) : toutes ses cases prises par un joueur : nouvel essai toutes les 10 minutes", function()
    resetWorld()
    SANDBOX.SiteSize = 1
    local solo = newProcess("solo", "K-7 bloquée"); forceSpot(solo, "C"); solo:boot()
    local plan = planOf(solo)
    local unit
    for _, u in ipairs(plan.units) do if u.kind == "k7" then unit = u end end
    local blockers = {}
    for _, k in ipairs(unit.keys) do
        local op = plan.squares[k]
        loadRect(solo, op.x, op.y, op.x, op.y)
        table.insert(blockers, playerBuilt(solo, op.x, op.y))
    end
    loadPlan(solo, plan)
    solo.players = { newPlayer(solo, "solo", plan.x, plan.y - 30, 0, 0) }
    solo:advance(10)
    local d = siteOf(solo)
    local function tries()
        local n = 0
        for _, l in ipairs(solo.logs) do if l:find("no free square for the K-7 crate yet", 1, true) then n = n + 1 end end
        return n
    end
    check(d.started and not d.k7 and not d.units.k7 and tries() == 1, "toutes les cases prises : pas de caisse, un essai (" .. tries() .. ")")
    -- le joueur enlève ce qu'il avait posé sur une case
    local b = blockers[2]
    for i, o in ipairs(b._sq._objects) do if o == b then table.remove(b._sq._objects, i) break end end
    solo:advance(10)
    check(d.k7 and d.units.k7 and d.k7.x == b._sq._x and d.k7.y == b._sq._y and tries() <= 2,
        "nouvel essai 10 minutes plus tard : la caisse posée sur la case libérée (" .. tries() .. " essais)")
    solo.players[1]._x, solo.players[1]._y = d.k7.x + 2.5, d.k7.y + 0.5
    solo:advance(1)
    check(k7Has(k7Container(solo), 1, 1, 1), "puis le Rayon, la Lame et le Coeur")
    solo:advance(30)
    check(tries() <= 2, "plus d'essai une fois posée")
    ok("caisse K-7 sans case libre : réessayée toutes les 10 minutes, posée dès qu'une case se libère")
end)

-- 0.2.0 : le convoi qui roule (KV_Convoy.txt, S.placeConvoy). Le jeu simulé suit le jeu : addVehicleDebug pose au coin
-- de la case avec un écart de lacet au hasard et refuse une place où la boîte touche un autre véhicule ;
-- canAttachTrailer contrôle attaches, alignement, distance ; addPointConstraint sur le serveur envoie l'attelage aux
-- joueurs ; un joueur qui arrive plus tard reçoit la table des attelages à sa connexion.
local function convoyUnit(plan)
    for _, u in ipairs(plan.units) do if u.kind == "convoy" then return u end end
end
local function convoyState(tag, T, R)
    local function inRange(v, a, b) return type(v) == "number" and v >= a - 1e-9 and v <= b + 1e-9 end
    local tank, bat = T:getPartById("GasTank"), T:getPartById("Battery")
    check(inRange(tank._amount / tank._capacity, 0.10, 0.25), tag .. " : essence du tracteur entre 10 et 25 % (" .. tank._amount .. ")")
    check(inRange(bat._item._delta, 0.55, 0.80), tag .. " : batterie qui marche (" .. bat._item._delta .. ")")
    for _, v in ipairs({ T, R }) do
        local n = 0
        for _, part in ipairs(v._parts) do
            if part._item then
                n = n + 1
                check(inRange(part._cond, 55, 80), tag .. " : pièce " .. part._id .. " usée mais utilisable (" .. part._cond .. ")")
            end
        end
        check(n > 0 and inRange(v._rust, 0.20, 0.40), tag .. " : " .. v._script .. " : pièces et rouille réglées")
        check(v._transmits and v._transmits.condition == n and v._transmits.rust == 1, tag .. " : changements envoyés aux joueurs")
    end
    for _, id in ipairs({ "DoorFrontLeft", "DoorFrontRight" }) do
        local d = T:getPartById(id)._door
        check(d._locked == false and d._open == false and d._broken == false, tag .. " : " .. id .. " fermée, pas verrouillée")
    end
    check(T._alarmed == false and T._transmits.modData == 1 and T._transmits.usedDelta == 1 and T._transmits.door == 2,
        tag .. " : pas d'alarme ; essence, batterie et portes envoyées")
end
local function footprintInLane(tag, proc, unit, vehicles)
    local lane = {}
    for _, k in ipairs(unit.keys) do lane[k] = true end
    for _, v in ipairs(vehicles) do
        local c = vehicleCorners(v)
        local x0, y0, x1, y1 = math.huge, math.huge, -math.huge, -math.huge
        for _, q in ipairs(c) do x0 = math.min(x0, q[1]); y0 = math.min(y0, q[2]); x1 = math.max(x1, q[1]); y1 = math.max(y1, q[2]) end
        for x = math.floor(x0), math.floor(x1) do
            for y = math.floor(y0), math.floor(y1) do
                if insidePoly(c, x + 0.5, y + 0.5) then
                    check(lane[x .. "," .. y], tag .. " : " .. v._script .. " hors de la voie réservée en " .. x .. "," .. y)
                end
            end
        end
    end
end

scenario("convoi 0.2.0 : posé, tourné juste, attelé par le serveur, état de départ ; replis ; multijoueur, joueur en retard ; menu de debug", function()
    -- 1. solo, site L : le convoi du poste
    for k in pairs(VEHICLE_ERRORS) do VEHICLE_ERRORS[k] = nil end
    for _, spot in ipairs({ "A", "G" }) do        -- A : poste en miroir
        resetWorld()
        local solo = newProcess("solo", "convoi " .. spot)
        forceSpot(solo, spot)
        solo:boot()
        local S = srvOf(solo)
        local plan = planOf(solo)
        local unit = convoyUnit(plan)
        check(plan.truck == "vehicles" and unit and unit.fx == math.floor(unit.fx) and unit.fy == math.floor(unit.fy)
            and S.HEADINGS[unit.heading], spot .. " : unité convoy, pare-chocs sur un coin de case, sens de marche")
        loadPlan(solo, plan)
        solo:advance(12)
        local tr, tl = convoyOf(solo)
        check(#tr == 1 and #tl == 1, spot .. " : un tracteur et une remorque (" .. #tr .. " + " .. #tl .. ")")
        local T, R = tr[1], tl[1]
        local h = S.HEADINGS[unit.heading]
        local L = S.convoyLayout(unit.fx, unit.fy, unit.heading)
        check(T._x == L.tractor[1] and T._y == L.tractor[2] and R._x == L.trailer[1] and R._y == L.trailer[2], spot .. " : posés aux coins prévus")
        check(T._yaw == h[4] and R._yaw == h[4] and T._setAngles == 1 and R._setAngles == 1, spot .. " : lacet exact (setAngles)")
        check(T:getVehicleTowing() == R and R:getVehicleTowedBy() == T and T._towAtt[1] == "trailer" and T._towAtt[2] == "trailer",
            spot .. " : attelés par le serveur, sellette sur pivot")
        check(T._md.KV_site and R._md.KV_site and logged(solo, "hitched"), spot .. " : marqués KV_site ; « hitched » dans le journal")
        local front = (T._x * h[1] + T._y * h[2]) + 3.34
        local line = unit.fx * h[1] + unit.fy * h[2]
        check(front <= line + 1e-9 and front > line - 1, spot .. " : l'avant du tracteur au plus sur la ligne du pare-chocs")
        footprintInLane(spot, solo, unit, { T, R })
        convoyState(spot, T, R)
        -- pas d'accessoire statique, pas de seconde moitié B
        local bPieces = 0
        for _, o in ipairs((pieces(solo, "KV_saucer"))) do if o._md.KV_saucer == "B" then bPieces = bPieces + 1 end end
        check(#(pieces(solo, "KV_prop")) == 0 and bPieces == 0, spot .. " : ni camion statique (truckV1) ni moitié B au sol")
    end
    check(#VEHICLE_ERRORS == 0, "appels interdits : " .. table.concat(VEHICLE_ERRORS, ", "))
    ok("convoi (solo, A en miroir et G) : remorque puis tracteur aux coins prévus, lacet exact, attelés par le serveur, " ..
        "dans la voie réservée ; essence 10-25 %, batterie, pièces usées 55-80 %, portes ouvertes, pas d'alarme ; pas de truckV1")

    -- 2. le jeu refuse l'attelage : dételés, alignés, attaches l'une sur l'autre (un clic dans le menu), journal
    resetWorld()
    HITCH_REFUSED = true
    local sr = newProcess("solo", "attelage refusé")
    forceSpot(sr, "G")
    sr:boot()
    local pr = planOf(sr)
    loadPlan(sr, pr)
    local okR, errR = pcall(function() sr:advance(12) end)
    HITCH_REFUSED = false
    if not okR then error(errR, 0) end
    local tr, tl = convoyOf(sr)
    check(#tr == 1 and #tl == 1 and tr[1]:getVehicleTowing() == nil and logged(sr, "not hitched"),
        "attelage refusé : les deux véhicules posés, dételés, et le journal le dit")
    local x1, y1, h1 = attachWorld(tr[1], "trailer")
    local x2, y2, h2 = attachWorld(tl[1], "trailer")
    check((x1 - x2) ^ 2 + (y1 - y2) ^ 2 + (h1 - h2) ^ 2 < 1e-9 and tr[1]._yaw == tl[1]._yaw and tr[1]:canAttachTrailer(tl[1], "trailer", "trailer"),
        "attelage refusé : alignés, attaches l'une sur l'autre : le menu du jeu peut les atteler")
    -- 3. la remorque ne peut pas être posée (place non valide) : l'accessoire statique à la place, rien en double
    resetWorld()
    INVALID_PLACE["Base.KV_ArmyLowboyTrailer"] = true
    local si = newProcess("solo", "place non valide")
    forceSpot(si, "G")
    si:boot()
    local pi2 = planOf(si)
    loadPlan(si, pi2)
    local okI, errI = pcall(function() si:advance(12) end)
    INVALID_PLACE["Base.KV_ArmyLowboyTrailer"] = nil
    if not okI then error(errI, 0) end
    local tr3, tl3 = convoyOf(si)
    local n85 = 0
    for _ in pairs(si.env.KnoxVisitor.PropsData.truckV1.pieces) do n85 = n85 + 1 end
    check(#tr3 == 0 and #tl3 == 0 and #(pieces(si, "KV_prop")) == n85 and logged(si, "static truck instead"),
        "remorque impossible à poser : le camion statique et sa moitié B à la place (" .. #(pieces(si, "KV_prop")) .. "/" .. n85 .. ")")
    -- 4. un monde commencé en 0.1.0 (site commencé, sans d.convoy) : il garde son camion statique, même avec les scripts
    resetWorld()
    local sl = newProcess("solo", "monde 0.1.0")
    forceSpot(sl, "G")
    sl.moddata.KnoxVisitor_Site.started = true
    sl.moddata.KnoxVisitor_Site.size, sl.moddata.KnoxVisitor_Site.zombies, sl.moddata.KnoxVisitor_Site.postZombies = "L", 120, 60
    sl:boot()
    local pl = planOf(sl)
    loadPlan(sl, pl)
    sl:advance(12)
    local trL, tlL = convoyOf(sl)
    check(pl.truck == "props" and #trL == 0 and #tlL == 0 and #(pieces(sl, "KV_prop")) == n85,
        "monde commencé en 0.1.0 : le camion statique, pas de véhicules")
    ok("replis : attelage refusé (dételés, alignés, attaches l'une sur l'autre, journal) ; remorque impossible à poser " ..
        "(le camion statique) ; monde commencé en 0.1.0 (garde son camion statique) ; scripts absents (voir « soucoupe »)")

    -- 5. serveur + 2 joueurs : le serveur pose et attelle ; les joueurs le voient attelé ; un 3e joueur arrive après
    resetWorld()
    local server = newProcess("server", "serveur convoi")
    SERVER = server
    forceSpot(server, "G")
    server:boot()
    local sp = planOf(server)
    local a = newProcess("client", "joueur A"); a.user = "alice"
    local b = newProcess("client", "joueur B"); b.user = "bob"
    CLIENTS = { a, b }
    a:boot(); b:boot()
    loadPlan(server, sp); loadPlan(a, sp); loadPlan(b, sp)
    server:advance(12)
    flush()
    local trS, tlS = convoyOf(server)
    check(#trS == 1 and #tlS == 1 and trS[1]:getVehicleTowing() == tlS[1] and server.towed[trS[1]._id] == tlS[1]._id,
        "serveur : convoi posé et attelé (table des attelages du serveur)")
    for _, cl in ipairs({ a, b }) do
        local seen, why = clientSeesHitched(cl)
        check(seen, cl.name .. " : voit le convoi attelé (" .. why .. ")")
        check(#(convoyOf(cl)) == 1 and #(pieces(cl, "KV_prop")) == 0, cl.name .. " : pas de camion statique")
    end
    local late = newProcess("client", "joueur C, plus tard"); late.user = "carol"
    late:boot()
    loadPlan(late, sp)
    connectLate(server, late)
    flush()
    local seenC, whyC = clientSeesHitched(late)
    check(seenC, "joueur arrivé plus tard : voit le convoi attelé (" .. whyC .. ")")
    check(#VEHICLE_ERRORS == 0, "appels interdits : " .. table.concat(VEHICLE_ERRORS, ", "))
    noErrorLogged(server, "serveur convoi")
    ok("multijoueur : le serveur seul pose et attelle ; les deux joueurs reçoivent les véhicules et l'attelage ; un joueur " ..
        "qui arrive plus tard reçoit la table des attelages à sa connexion et voit le convoi attelé")

    -- 6. menu de debug « Convoy » : solo -debug, administrateur sur un serveur, joueur ordinaire refusé
    resetWorld()
    local sd = newProcess("solo", "debug convoi")
    sd:boot()
    sd.debug = true
    loadArea(sd, 100, 100, 25)
    local pd = newPlayer(sd, "solo", 100, 100, 0, 0)
    sd.players = { pd }
    -- en solo, la commande va quand même au « serveur » du même jeu (SinglePlayerClient.sendClientCommand ->
    -- SinglePlayerServer.receiveClientCommand -> OnClientCommand, au passage suivant : comme dev/test_saucer.lua)
    local queued = {}
    sd.env.sendClientCommand = function(player, module, cmd, args)
        table.insert(queued, { player, module, cmd, netcopy(args) })
    end
    local menu = newMenu()
    sd:fire("OnFillWorldObjectContextMenu", 0, menu, { { getSquare = function() return sqAt(sd, 100, 100) end } }, false)
    local conv
    for _, o in ipairs(menu._options[1].subMenu._options) do if o.name == "Convoy" then conv = o end end
    check(conv and #conv.subMenu._options == 4, "[KV debug] > Convoy : 4 sens de marche")
    local south
    for _, o in ipairs(conv.subMenu._options) do if o.name:find("south") then south = o end end
    south.onSelect(south.target, table.unpack(south.params))
    for _, q in ipairs(queued) do sd:fire("OnClientCommand", q[2], q[3], q[1], q[4]) end
    sd:advance(1)
    local trD, tlD = convoyOf(sd)
    check(#trD == 1 and #tlD == 1 and trD[1]:getVehicleTowing() == tlD[1] and trD[1]._x == 100 and trD[1]._y == 96
        and tlD[1]._y == 91, "debug (solo) : convoi attelé, l'avant du tracteur à la case visée, vers le sud")
    check(#pd._said == 1 and pd._said[1]:find("hitched", 1, true), "debug (solo) : le personnage dit le résultat")
    resetWorld()
    local srv = newProcess("server", "serveur debug convoi")
    SERVER = srv
    srv:boot()
    srv.debug = true
    local adm = newProcess("client", "admin"); adm.user = "root"
    local bobC = newProcess("client", "bob"); bobC.user = "bob"; bobC.debug = true
    CLIENTS = { adm, bobC }
    adm:boot(); bobC:boot()
    loadArea(srv, 100, 100, 25); loadArea(adm, 100, 100, 25); loadArea(bobC, 100, 100, 25)
    local root = newPlayer(srv, "root", 100, 100, 7)
    root._caps = { UseBrushToolManager = true }
    local sBob = newPlayer(srv, "bob", 102, 100, 8)
    srv.players = { root, sBob }
    adm.players = { newPlayer(adm, "root", 100, 100, 7) }
    bobC.players = { newPlayer(bobC, "bob", 102, 100, 8) }
    bobC.env.sendClientCommand(bobC.players[1], "KnoxVisitor", "convoyDebug", { x = 102, y = 100, heading = "S" })
    flush()
    check(#(convoyOf(srv)) == 0 and logged(srv, "debug command refused for bob"), "serveur -debug : un joueur sans droit ne pose pas de convoi")
    adm.env.sendClientCommand(adm.players[1], "KnoxVisitor", "convoyDebug", { x = 100, y = 100, heading = "E" })
    flush()
    local trA, tlA = convoyOf(srv)
    check(#trA == 1 and #tlA == 1 and trA[1]:getVehicleTowing() == tlA[1] and trA[1]._x == 96 and tlA[1]._x == 91 and trA[1]._yaw == 90,
        "debug (administrateur) : convoi attelé vers l'est, posé par le serveur")
    local seenA = clientSeesHitched(adm)
    check(seenA and #adm.players[1]._said == 1, "debug (administrateur) : son jeu voit le convoi attelé et dit la réponse")
    check(#VEHICLE_ERRORS == 0, "appels interdits : " .. table.concat(VEHICLE_ERRORS, ", "))
    ok("menu [KV debug] > Convoy : convoi attelé près du joueur (solo -debug, administrateur), refusé à un joueur ordinaire " ..
        "même sur un serveur -debug")
end)

scenario("piste libre (revue M-6) : 3 cases pour les véhicules, 9 endroits, en miroir ou non, taille L", function()
    resetWorld()
    local solo = newProcess("solo", "piste"):boot()
    local KVp = solo.env.KnoxVisitor
    local P = KVp.Site.Plan
    local ref = nil
    local combos = 0
    for _, spot in ipairs(KVp.Site.SPOTS) do
        for _, mirror in ipairs({ false, true }) do
            for _, convoy in ipairs({ "props", "vehicles", "none" }) do
                local saved = P.POST_MIRROR[spot.id]
                P.POST_MIRROR[spot.id] = mirror
                local plan = P.build(spot.id, "L", 120, { saucer = KVp.Saucer, post = true, postZombies = 60, props = KVp.Props, convoy = convoy })
                P.POST_MIRROR[spot.id] = saved
                local tag = spot.id .. (mirror and " miroir " or " ") .. convoy
                check(plan.post.mirror == mirror, tag .. " : miroir")
                -- la piste : 3 cases de large (losange en diagonale), comme le plan (KV_SitePlan.lua, « onRoad »)
                local road = KVp.Site.ROUTES[spot.id].L.road
                local band, nBand = {}, 0
                local function add(x, y) local k = x .. "," .. y; if not band[k] then band[k] = true; nBand = nBand + 1 end end
                for i = 1, #road - 1 do
                    local ax, ay, bx, by = road[i][1], road[i][2], road[i + 1][1], road[i + 1][2]
                    local sx = (bx > ax and 1) or (bx < ax and -1) or 0
                    local sy = (by > ay and 1) or (by < ay and -1) or 0
                    for st = 0, math.max(math.abs(bx - ax), math.abs(by - ay)) do
                        local px, py = ax + sx * st, ay + sy * st
                        for o = -1, 1 do
                            if sx ~= 0 and sy ~= 0 then add(px + o, py); add(px, py + o)
                            elseif sx ~= 0 then add(px, py + o)
                            else add(px + o, py) end
                        end
                    end
                end
                local unitOf = {}
                for _, u in ipairs(plan.units) do for _, k in ipairs(u.keys) do unitOf[k] = u.kind end end
                for k in pairs(band) do
                    local op = plan.squares[k]
                    check(op and op.floor and op.floor.base, tag .. " : piste sans terre en " .. k)
                    check(not op.objs and not op.props and not op.saucer and not op.reserved and not unitOf[k],
                        tag .. " : piste bouchée en " .. k .. " (" .. tostring(op.objs and op.objs[1].sprite or op.props and "camion" or
                        op.saucer and "soucoupe" or op.reserved or unitOf[k]) .. ")")
                end
                -- aucun véhicule du plan sur la place du camion ; rien de supprimé en silence (mêmes objets partout)
                for _, u in ipairs(plan.units) do
                    if u.kind == "vehicle" then
                        for _, k in ipairs(u.keys) do
                            check(not plan.squares[k].props and plan.squares[k].reserved ~= "convoy", tag .. " : véhicule sur le camion en " .. k)
                        end
                    end
                end
                local objs, fence, gate = 0, 0, 0
                for _, op in pairs(plan.squares) do
                    for _, o in ipairs(op.objs or {}) do
                        objs = objs + 1
                        if o.sprite:find("^fencing_01_") then fence = fence + 1 end
                        if o.sprite:find("^fixtures_doors_fences_01_") then gate = gate + 1 end
                    end
                end
                ref = ref or { objs = objs, fence = fence }
                check(gate == 2 and fence == ref.fence and objs == ref.objs,
                    tag .. " : grillage, portail et objets au complet (" .. objs .. "/" .. ref.objs .. ", grillage " .. fence .. ", portail " .. gate .. ")")
                if convoy == "props" then
                    check(plan.truck == "props" and plan.convoy and plan.convoy.squares > 60, tag .. " : camion posé")
                elseif convoy == "vehicles" then
                    -- 0.2.0 : les deux véhicules (boîtes des scripts, lacet exact) dans la voie réservée, jamais sur la piste
                    local unit = convoyUnit(plan)
                    local S = srvOf(solo)
                    local L = S.convoyLayout(unit.fx, unit.fy, unit.heading)
                    local yaw = S.HEADINGS[unit.heading][4]
                    local fake = { { _script = "Base.KV_ArmyTractor", _x = L.tractor[1], _y = L.tractor[2], _yaw = yaw },
                                   { _script = "Base.KV_ArmyLowboyTrailer", _x = L.trailer[1], _y = L.trailer[2], _yaw = yaw } }
                    footprintInLane(tag, solo, unit, fake)
                    for _, v in ipairs(fake) do
                        local c = vehicleCorners(v)
                        for k in pairs(band) do
                            local bx, by = k:match("^(-?%d+),(-?%d+)$")
                            bx, by = tonumber(bx), tonumber(by)
                            check(not insidePoly(c, bx + 0.5, by + 0.5), tag .. " : " .. v._script .. " sur la piste en " .. k)
                        end
                    end
                end
                combos = combos + 1
            end
        end
    end
    ok("piste libre : 3 cases sans rien dessus de la route à l'entrée, " .. combos .. " plans L (9 endroits, miroir ou non, " ..
        "camion en accessoire, en véhicules ou moitié B au sol) ; grillage, portail et objets au complet ; le convoi en " ..
        "véhicules tient dans sa voie, hors de la piste")
end)

scenario("fichiers : options, traductions FR/EN, chaînes ASCII, syntaxe Kahlua, objets", function()
    -- options
    local so = readFile(MEDIA .. "/sandbox-options.txt")
    local opts = {}
    for name, body in so:gmatch("option%s+KnoxVisitor%.([%w_]+)%s*(%b{})") do
        local o = {}
        for k, v in body:gmatch("([%w_]+)%s*=%s*([^,}]+)") do o[k] = v:gsub("%s+$", "") end
        opts[name] = o
    end
    local function opt(name, typ, def, mn, mx)
        local o = opts[name]
        check(o, "option absente : " .. name)
        check(o.type == typ and o.default == def, "option " .. name .. " : type ou défaut")
        if mn then check(o.min == mn and o.max == mx, "option " .. name .. " : bornes") end
        check(o.page == "KnoxVisitor" and o.translation == "KnoxVisitor_" .. name, "option " .. name .. " : page, traduction")
    end
    opt("SiteEnabled", "boolean", "true")
    opt("SiteSize", "enum", "3")
    check(opts.SiteSize.numValues == "3" and opts.SiteSize.valueTranslation == "KnoxVisitor_SiteSize", "option SiteSize : 3 choix traduits")
    opt("SiteZombies", "integer", "-1", "-1", "300")
    opt("PostZombies", "integer", "60", "0", "100")
    opt("RayDisintegrateChance", "integer", "10", "0", "100")
    opt("LoreLoot", "double", "1.0", "0.0", "5.0")
    opt("VisitorRayRechargeMinutes", "integer", "20", "5", "240")
    resetWorld()
    local q = newProcess("solo", "options"):boot()
    check(q.env.KnoxVisitor.Site.zombieCount() == 120 and q.env.KnoxVisitor.Site.zombieCount("S") == 40
        and q.env.KnoxVisitor.Site.zombieCount("M") == 80 and q.env.KnoxVisitor.Site.size() == "L"
        and q.env.KnoxVisitor.Ray.intervalMinutes() == 20 and q.env.KnoxVisitor.disintegrateChance() == 10
        and q.env.KnoxVisitor.Site.enabled() == true, "défauts du Lua = défauts des options")
    SANDBOX.SiteZombies = 999
    check(q.env.KnoxVisitor.Site.zombieCount() == 300, "300 zombies au plus")
    SANDBOX.SiteZombies = nil
    ok("options de partie : site activé, nombre de zombies, recharge (défauts identiques dans le Lua)")
    -- traductions
    -- tous les fichiers de traduction du mod (ceux des autres lots compris), mêmes clés en FR et en EN ; les clés du
    -- jeu (IG_UI.json du jeu installé : IGUI_PowerConsumption pour la fenêtre du Coeur) comptent aussi
    local T, mine = {}, {}
    for _, lang in ipairs({ "EN", "FR" }) do
        T[lang], mine[lang] = {}, {}
        local pj = io.popen('find "' .. MEDIA .. '/lua/shared/Translate/' .. lang .. '" -name "*.json" | sort')
        for path in pj:lines() do
            for k, v in pairs(parseJson(path)) do
                check(mine[lang][k] == nil, lang .. " : clé de traduction en double " .. k)
                T[lang][k] = v
                mine[lang][k] = true
            end
        end
        pj:close()
        local game = readFile(GAME .. "/lua/shared/Translate/" .. lang .. "/IG_UI.json")
        if game then
            for k in game:gmatch('"(IGUI_[%w_]+)"%s*:') do T[lang][k] = T[lang][k] or true end
        else
            T[lang].IGUI_PowerConsumption = true   -- sans le jeu installé : clé vanilla connue
        end
    end
    for k in pairs(mine.EN) do check(mine.FR[k], "clé EN sans FR : " .. k) end
    for k in pairs(mine.FR) do check(mine.EN[k], "clé FR sans EN : " .. k) end
    local needed = {}
    for name in pairs(opts) do
        needed["Sandbox_KnoxVisitor_" .. name] = true
        needed["Sandbox_KnoxVisitor_" .. name .. "_tooltip"] = true
    end
    for full, s in pairs(MOD_ITEMS) do
        needed[full] = true
        if s.Tooltip then needed[s.Tooltip] = true end
    end
    for _, spot in ipairs(q.env.KnoxVisitor.Site.SPOTS) do needed["IGUI_KV_SiteDesc_" .. spot.id] = true end
    needed["IGUI_ContainerTitle_KV_K7"] = true
    for i = 1, 3 do needed["Sandbox_KnoxVisitor_SiteSize_option" .. i] = true end
    for full in pairs(MOD_VEHICLES) do needed["IGUI_VehicleName" .. full:match("%.(.+)$")] = true end
    needed[q.env.KnoxVisitor.Site.MAP_NOTE] = true
    for k in pairs(TRANSLATIONS_USED) do if k:find("^IGUI_") or k:find("^Tooltip_") then needed[k] = true end end
    for _, f in ipairs(FILE_ORDER) do
        for k in source(f.key):gmatch('getText%("([%w_]+)"') do needed[k] = true end
    end
    local missing = {}
    for k in pairs(needed) do
        for _, lang in ipairs({ "EN", "FR" }) do
            if not T[lang][k] then table.insert(missing, lang .. ":" .. k) end
        end
    end
    table.sort(missing)
    check(#missing == 0, "traductions manquantes : " .. table.concat(missing, ", "))
    ok("traductions FR/EN : JSON valides ; options, objets, infobulles, caisse K-7, carte, " ..
        #q.env.KnoxVisitor.Site.SPOTS .. " descriptions")
    -- la tuile du générateur de Ray Generator (appliances_misc_01_1) n'apparaît dans aucun fichier du mod
    local pr = io.popen('grep -rlE "appliances_misc_01_1([^0-9]|$)" "' .. MEDIA .. '" "' .. MEDIA .. '/../../common" 2>/dev/null')
    local hits = pr:read("a"); pr:close()
    check(hits == "", "tuile réservée à Ray Generator citée : " .. hits)
    -- chaînes ASCII et syntaxe Kahlua
    local nonAscii = {}
    for _, f in ipairs(FILE_ORDER) do
        for _, s in ipairs(luaStrings(source(f.key))) do
            if s.s:find("[\128-\255]") then table.insert(nonAscii, f.key .. ":" .. s.line) end
        end
        local code = luaCode(source(f.key))
        check(not code:find("goto%s") and not code:find("//") and not code:find("[^%w_]next%s*%(") and
            not code:find("math%.random"), "Kahlua : goto, //, next ou math.random dans " .. f.key)
        check(not code:find("[^~=<>]~[^=]") and not code:find("[%w%)]%s*&%s*[%w%(]") and not code:find("<<") and
            not code:find(">>"), "Kahlua : opérateur binaire de Lua 5.3 dans " .. f.key)
    end
    check(#nonAscii == 0, "chaînes non ASCII dans le code Lua : " .. table.concat(nonAscii, ", "))
    ok("code Lua : aucune chaîne non ASCII, rien que Kahlua n'a pas (goto, //, next, math.random, opérateurs binaires)")
    -- le Rayon du Visiteur : les réglages de tir du pistolet à rayons de Retro Ray Gun (valeurs de son script 0.3.0)
    local c = MOD_ITEMS["KnoxVisitor.VisitorRay"]
    local RRG_RAYGUN = { MinDamage = "0.9", MaxDamage = "1.4", HitChance = "90", MaxRange = "16.0", SoundRadius = "50",
        CriticalChance = "20.0", CritDmgMultiplier = "4.0", StopPower = "8.0", JamGunChance = "0", SwingSound = "KV_RayShoot" }
    for k, v in pairs(RRG_RAYGUN) do
        check(c[k] == v, "Rayon du Visiteur : " .. k .. " = " .. tostring(c[k]) .. " (" .. v .. " attendu)")
    end
    check(c.Researchablerecipes == nil, "pas de recette à apprendre")
    for _, f in ipairs(FILE_ORDER) do
        check(not source(f.key):find("ProceduralDistributions.list[^\n]*VisitorRay"), "pas de butin au hasard pour le rayon")
    end
    local reg = readFile(MEDIA .. "/registries.lua") or ""
    check(reg:find('AmmoType%.register%("knoxvisitor:visitor_ray_charge", "KnoxVisitor%.VisitorRayCharge"%)') and
        c.AmmoType == "knoxvisitor:visitor_ray_charge", "munition déclarée dans registries.lua")
    -- modèle 3D « Goutte » : le bloc du modèle, ses fichiers, ses trois points d'attache
    local models = readFile(MEDIA .. "/scripts/KnoxVisitor/KV_Models.txt") or ""
    local block = models:match("model%s+VisitorRay%s*(%b{})")
    check(c.WeaponSprite == "KnoxVisitor.VisitorRay" and block ~= nil, "modèle 3D VisitorRay absent")
    block = block or ""
    local mesh, tex = block:match("mesh%s*=%s*([%w_/]+)"), block:match("texture%s*=%s*([%w_/]+)")
    check(mesh == "KnoxVisitor/VisitorRay" and tex == "KnoxVisitor/VisitorRay",
        "le modèle doit être celui du rayon « Goutte » (mesh " .. tostring(mesh) .. ", texture " .. tostring(tex) .. ")")
    local x = readFile(MEDIA .. "/models_X/" .. tostring(mesh) .. ".x") or ""
    check(x:sub(1, 16) == "xof 0303txt 0032" and x:find("Mesh") ~= nil, "fichier du maillage absent ou illisible : " .. tostring(mesh))
    local function pngSize(p)
        local s = readFile(p)
        if not s or s:sub(2, 4) ~= "PNG" then return nil end
        local function u32(i) local a, b, c2, d = s:byte(i, i + 3); return ((a * 256 + b) * 256 + c2) * 256 + d end
        return u32(17), u32(21), s
    end
    local tw, th = pngSize(MEDIA .. "/textures/" .. tostring(tex) .. ".png")
    check(tw == 128 and th == 128, "texture du rayon : 128 x 128 attendu")
    for _, a in ipairs({ "muzzle", "world", "Bip01_Prop2" }) do
        check(block:find("attachment%s+" .. a .. "%s*{") ~= nil, "point d'attache absent : " .. a)
    end
    -- icônes : images 32 x 32 du mod ; la charge a son modèle (maillage du jeu, texture du mod)
    local iw, ih, icon = pngSize(MEDIA .. "/textures/Item_" .. c.Icon .. ".png")
    local ch = MOD_ITEMS["KnoxVisitor.VisitorRayCharge"]
    local cw, chh, cicon = pngSize(MEDIA .. "/textures/Item_" .. ch.Icon .. ".png")
    check(iw == 32 and ih == 32 and cw == 32 and chh == 32, "icônes du rayon et de la charge : 32 x 32 attendu")
    check(icon ~= cicon, "icône du rayon identique à celle de la charge")
    local cblock = models:match("model%s+VisitorRayCharge%s*(%b{})") or ""
    local ctex = cblock:match("texture%s*=%s*([%w_/]+)")
    check(ch.WorldStaticModel == "KnoxVisitor.VisitorRayCharge" and pngSize(MEDIA .. "/textures/" .. tostring(ctex) .. ".png"),
        "modèle de la charge : texture du mod absente")
    -- sons : chaque son du script existe, et chaque fichier .wav cité est dans le mod
    local sounds = readFile(MEDIA .. "/scripts/KnoxVisitor/KV_Sounds.txt") or ""
    for _, k in ipairs({ "AimReleaseSound", "BringToBearSound", "ClickSound", "EquipSound", "ShellFallSound",
                         "SwingSound", "UnequipSound" }) do
        check(sounds:find("sound%s+" .. c[k] .. "%s*{"), "son absent de KV_Sounds.txt : " .. tostring(c[k]))
    end
    for f in sounds:gmatch("file%s*=%s*media/sound/([%w_]+%.wav)") do
        check(readFile(MEDIA .. "/sound/" .. f) ~= nil, "fichier son absent : " .. f)
    end
    -- camions : copies des camouflés du jeu, sans clé (neverSpawnKey après template!, qui recharge le modèle)
    local nv = 0
    for full, body in pairs(MOD_VEHICLES) do
        nv = nv + 1
        if VEHICLE_GEOM[full] then
            check(full:find("^Base%.KV_") and VEHICLE_GEOM[full].neverSpawnKey, "véhicule du convoi " .. full .. " : sans clé (neverSpawnKey)")
        else
            local t, k = body:find("template!%s*=%s*[%w_]+"), body:find("neverSpawnKey%s*=%s*true")
            check(full:find("^Base%.KV_") and t and k and k > t, "véhicule " .. full .. " : neverSpawnKey = true après template!")
        end
    end
    check(nv == 4 and MOD_VEHICLES["Base.KV_PickUpTruckCamo"] and MOD_VEHICLES["Base.KV_PickUpVanCamo"]
        and VEHICLE_GEOM["Base.KV_ArmyTractor"] and VEHICLE_GEOM["Base.KV_ArmyLowboyTrailer"], "deux camions camouflés et le convoi, sans clé")
    -- 0.2.0, le convoi (KV_Convoy.txt) : la remorque a « Trailer » dans son nom, le tracteur non ; les modèles, textures
    -- et briques de pièces cités existent (mod ou jeu) ; une attache « trailer » de chaque côté, à 5 cases d'écart
    check(not ("Base.KV_ArmyTractor"):find("Trailer") and ("Base.KV_ArmyLowboyTrailer"):find("Trailer"), "« Trailer » dans le nom de la remorque seulement")
    local conv = readFile(MEDIA .. "/scripts/KnoxVisitor/KV_Convoy.txt"):gsub("/%*.-%*/", "")
    -- le jeu cherche un modèle par son nom, sans l'extension : un seul fichier (.fbx, .x ou .glb) par nom
    for mesh in conv:gmatch("mesh%s*=%s*vehicles/([%w_]+)") do
        local found = 0
        for _, ext in ipairs({ ".fbx", ".x", ".glb" }) do
            if readFile(MEDIA .. "/models_X/vehicles/" .. mesh .. ext) then found = found + 1 end
        end
        check(found >= 1, "modèle du convoi absent : " .. mesh)
        check(found <= 1, "modèle du convoi en double (même nom, deux extensions) : " .. mesh)
    end
    for tex in conv:gmatch("Vehicles/([%w_]+)") do
        local mine = readFile(MEDIA .. "/textures/Vehicles/" .. tex .. ".png")
        local game = readFile(GAME .. "/textures/Vehicles/" .. tex .. ".png")
        check(mine or game or GAME_ITEMS == nil, "texture du convoi absente : " .. tex)   -- Veh_* : celles du jeu
    end
    local templates = {}
    do
        local pt = io.popen('find "' .. GAME .. '/scripts" -type f -name "template_*.txt" 2>/dev/null')
        for path in pt:lines() do for tn in (readFile(path) or ""):gmatch("template%s+vehicle%s+([%w_]+)") do templates[tn] = true end end
        pt:close()
    end
    for tn in conv:gmatch("\n%s*template%s*=%s*([%w_]+)") do
        check(next(templates) == nil or templates[tn], "brique de pièces inconnue du jeu : " .. tn)
    end
    local gT, gL = VEHICLE_GEOM["Base.KV_ArmyTractor"].att.trailer, VEHICLE_GEOM["Base.KV_ArmyLowboyTrailer"].att.trailer
    check(gT and gL and gL.offset[3] - gT.offset[3] == 5 and gT.offset[2] == gL.offset[2], "sellette et pivot : même hauteur, 5 cases d'écart")
    for _, sz in ipairs({ "S", "M", "L" }) do
        for _, o in ipairs(q.env.KnoxVisitor.Site.LAYOUTS[sz].objects) do
            if o.script then
                check(MOD_VEHICLES[o.script] or GAME_VEHICLES == nil or GAME_VEHICLES[o.script], "véhicule du plan inconnu : " .. o.script)
            end
        end
    end
    -- tenue des soldats : ArmyCamoGreen du jeu + casque et gilet pare-balles toujours (homme et femme)
    local HELMET, VEST = "9709be80-dbd9-4f98-90a6-aaab8e87cd28", "1a437dbb-cee9-4013-8e8a-e158acf98b62"
    local combat = MOD_OUTFITS.KV_ArmyCombat
    check(combat and combat.Male and combat.Female, "tenue KV_ArmyCombat (homme et femme) dans media/clothing/clothing.xml")
    for sex, body in pairs(combat or {}) do
        for _, g in ipairs({ HELMET, VEST }) do
            local item = body:match("<m_items>%s*<itemGUID>" .. g:gsub("%-", "%%-") .. "</itemGUID>%s*</m_items>")
            check(item, sex .. " : casque et gilet toujours portés (sans probabilité, sans remplaçant)")
        end
    end
    local guidTable = readFile(GAME .. "/fileGuidTable.xml")
    if guidTable then
        check(guidTable:find("Hat_Army.xml</path>%s*<guid>" .. HELMET:gsub("%-", "%%-")) and
              guidTable:find("Vest_BulletArmy.xml</path>%s*<guid>" .. VEST:gsub("%-", "%%-")), "GUID du casque et du gilet du jeu")
        for sex, body in pairs(combat or {}) do
            for g in body:gmatch("<itemGUID>([^<]+)</itemGUID>") do
                check(guidTable:find("<guid>" .. g:gsub("%-", "%%-") .. "</guid>"), sex .. " : objet de tenue inconnu " .. g)
            end
        end
    end
    ok("Rayon du Visiteur : réglages de tir du pistolet à rayons, munition à part déclarée, ni recette ni butin ; " ..
        "modèle « Goutte » (maillage, texture 128 px, 3 attaches), icônes 32 px, sons présents ; camions sans clé ; " ..
        "tenue de combat des soldats (casque et gilet du jeu)")
end)

---------------------------------------------------------------------------------------------------
-- Lancement
local function runAll(quiet)
    local failures = {}
    for _, sc in ipairs(SCENARIOS) do
        CURRENT = sc.name
        ALL_PROCS = {}
        if not quiet then print("== " .. sc.name) end
        local okRun, err = pcall(sc.f)
        if not okRun then
            local msg = type(err) == "table" and err.msg or tostring(err)
            table.insert(failures, msg)
            if not quiet then
                print("ÉCHEC : " .. msg)
                for _, pr in ipairs(ALL_PROCS) do
                    if pr.name ~= "tirage" then for i = math.max(1, #pr.logs - 3), #pr.logs do print("    [" .. pr.name .. "] " .. pr.logs[i]) end end
                end
            end
        end
    end
    return failures
end

local savedPrint = print
if not RUN_MUTATIONS then
    local failures = runAll(false)
    if #failures > 0 then
        print("test_site : " .. #failures .. " échec(s)")
        os.exit(1)
    end
    print("test_site : " .. n .. " cas OK")
    os.exit(0)
end

-- Mutations : chaque version cassée du mod doit faire échouer le banc.
local MUTATIONS = {
    { "server/ ne s'arrête plus chez les joueurs", "server/KnoxVisitor/KV_SiteServer.lua", "if isClient() then return end", "" },
    { "un objet à chaque passage", "server/KnoxVisitor/KV_SiteServer.lua", "    if given[key] then return nil end\n", "" },
    { "un seul objet pour tout le serveur", "server/KnoxVisitor/KV_SiteServer.lua", "if isServer() then return \"user:\" .. tostring(player:getUsername()) end", "" },
    { "objets posés sans être envoyés", "server/KnoxVisitor/KV_SiteServer.lua", "    obj:transmitCompleteItemToClients()\n", "" },
    { "arme mise dans la caisse sans prévenir les joueurs", "server/KnoxVisitor/KV_SiteServer.lua", "sendAddItemToContainer(container, item)", "" },
    { "conteneurs non marqués fouillés", "server/KnoxVisitor/KV_SiteServer.lua", "        c:setExplored(true)\n", "" },
    { "caisse K-7 sans son type", "server/KnoxVisitor/KV_SiteServer.lua", "if kind then c:setType(kind) end", "" },
    { "on rase aussi ce qu'un joueur a construit", "server/KnoxVisitor/KV_SiteServer.lua", "return \"block\"\nend", "return \"remove\"\nend" },
    { "état jamais remis", "server/KnoxVisitor/KV_SiteServer.lua", "if Ray.repair(gun) then", "if false then" },
    { "recharge non envoyée au joueur", "server/KnoxVisitor/KV_SiteServer.lua", "if Ray.recharge(gun, now) then syncHandWeaponFields(player, gun) end", "Ray.recharge(gun, now)" },
    { "option de recharge ignorée", "shared/KnoxVisitor/KV_Ray.lua", "Ray.intervalMinutes() / 60", "20 / 60" },
    { "plus de 6 charges", "shared/KnoxVisitor/KV_Ray.lua", "if add > max - ammo then add = max - ammo end", "" },
    { "décharger permis", "shared/KnoxVisitor/KV_Ray.lua", "refuseForRay(ISUnloadBulletsFromFirearm)", "" },
    { "retirer une munition permis", "shared/KnoxVisitor/KV_Ray.lua", "refuseForRay(ISRackFirearm)", "" },
    { "le Rayon du Visiteur ne tue plus d'un tir", "shared/KnoxVisitor/KV_Effect.lua", "KV.RAY_WEAPONS = { [KV.RAY] = true }", "KV.RAY_WEAPONS = {}" },
    { "joueur multijoueur : la demande au serveur oubliée", "shared/KnoxVisitor/KV_Site.lua", "sendClientCommand(player, Site.MODULE, \"siteReveal\", {})", "" },
    { "marque en double", "client/KnoxVisitor/KV_SiteClient.lua", "if api and not hasMarker(api, x, y) then", "if api then" },
    { "cellules des mods amis oubliées", "server/KnoxVisitor/KV_SiteServer.lua", "            S.addFriendCells(c)\n", "" },
    { "recharge toutes les 10 minutes seulement", "server/KnoxVisitor/KV_SiteServer.lua", "    S.serviceAll()\nend", "end\nEvents.EveryTenMinutes.Add(S.serviceAll)" },
    { "infobulle : prochaine charge fausse", "shared/KnoxVisitor/KV_Ray.lua", "local left = math.ceil(interval - (nowHours - last) * 60 - 0.000001)", "local left = interval" },
    { "infobulle : l'objet d'origine pas remis", "client/KnoxVisitor/KV_RayTooltip.lua", "        self.item = item\n", "" },
    { "infobulle : un autre objet reçoit nos lignes", "client/KnoxVisitor/KV_RayTooltip.lua", "if item == nil or item == KV.tooltipRelay or not Ray.isRay(item) then", "if item == nil or item == KV.tooltipRelay then" },
    { "chaîne non ASCII", "server/KnoxVisitor/KV_SiteServer.lua", "log(\"chosen spot \"", "log(\"endroit tir\195\169 \"" },
    { "endroit retiré à chaque démarrage", "server/KnoxVisitor/KV_SiteServer.lua", "if d.spot ~= nil then return d end", "" },
    { "option « site » ignorée", "server/KnoxVisitor/KV_SiteServer.lua", "    if not Site.enabled() then return d end\n", "" },
    { "arme donnée sans être préparée (charges)", "server/KnoxVisitor/KV_SiteServer.lua", "    relic.prepare(item, nowHours())\n", "" },
    { "charges sorties gardées", "server/KnoxVisitor/KV_SiteServer.lua", "from:DoRemoveItem(charge)", "" },
    { "le serveur envoie l'endroit à tout le monde", "server/KnoxVisitor/KV_SiteServer.lua", "sendServerCommand(player, Site.MODULE, \"siteReveal\", info)", "sendServerCommand(Site.MODULE, \"siteReveal\", info)" },
    { "sans carte du monde, rien n'est dit", "client/KnoxVisitor/KV_SiteClient.lua", "if mapAllowed and api then", "if true then" },
    { "note de carte affichée telle quelle (clé)", "client/KnoxVisitor/KV_SiteClient.lua", "api:addUntranslatedText(Site.MAP_NOTE", "api:addTranslatedText(Site.MAP_NOTE" },
    { "objets du site sans marque", "server/KnoxVisitor/KV_SiteServer.lua", "    obj:getModData().KV_site = true      -- reconnu", "    -- reconnu" },
    { "2e arme après un arrêt brutal (portée)", "server/KnoxVisitor/KV_SiteServer.lua", "if inv and ownedBy(inv:getAllTypeRecurse(fullType), key) then return true end", "" },
    { "2e arme après un arrêt brutal (restée dans la caisse)", "server/KnoxVisitor/KV_SiteServer.lua", "if container and ownedBy(container:getAllTypeRecurse(fullType), key) then return true end", "" },
    { "l'arme d'un autre compte compte", "server/KnoxVisitor/KV_SiteServer.lua", "it:getModData().KV_owner == key then return true end", "true then return true end" },
    { "arme sans nom de compte", "server/KnoxVisitor/KV_SiteServer.lua", "    item:getModData().KV_owner = key\n", "" },
    { "endroit envoyé sans le rapport", "server/KnoxVisitor/KV_SiteServer.lua", "if inv and inv:containsTypeRecurse(S.REPORT) then", "if true then" },
    { "caisse K-7 : une seule case possible", "server/KnoxVisitor/KV_SiteServer.lua", "        for _, sq in ipairs(squares) do\n            if k7SquareFree(sq) then", "        for _, sq in ipairs({ squares[1] }) do\n            if k7SquareFree(sq) then" },
    { "plantes du joueur rasées", "server/KnoxVisitor/KV_SiteServer.lua", "\"vegetation_foliage\", \"vegetation_groundcover\", \"vegetation_trees\"", "\"vegetation_\"" },
    { "site commencé oublié quand l'option est coupée", "server/KnoxVisitor/KV_SiteServer.lua", "    if not d.started then\n        if not Site.enabled() then return nil end", "    if true then\n        if not Site.enabled() then return nil end" },
    { "pas de site : rien n'est dit (solo)", "shared/KnoxVisitor/KV_Site.lua", "if Site.sayNoSite then Site.sayNoSite(player) end", "" },
    { "pas de site : pas de réponse (multijoueur)", "server/KnoxVisitor/KV_SiteServer.lua", "sendServerCommand(player, Site.MODULE, \"siteNone\", { onlineID = player:getOnlineID() })", "" },
    { "une case construite deux fois", "server/KnoxVisitor/KV_SiteServer.lua", "    if sq:hasModData() and sq:getModData().KV_sq then\n        if not d.started", "    if false then\n        if not d.started" },
    { "case construite sans marque", "server/KnoxVisitor/KV_SiteServer.lua", "    md.KV_sq = 1\n", "" },
    { "chargement des cases ignoré (balayage seulement)", "server/KnoxVisitor/KV_SiteServer.lua", "Events.LoadGridsquare.Add(S.onLoadGridsquare)", "" },
    { "site déjà construit pas reconnu après un arrêt brutal", "server/KnoxVisitor/KV_SiteServer.lua", "        if not d.started then S.markStarted(d, true) end\n        return false", "        return false" },
    { "emprise nettoyée en partie seulement (l'arbre de la 0.3.0)", "shared/KnoxVisitor/KV_SitePlan.lua", "    for u = -half, half do", "    for u = -10, 10 do" },
    { "sol brûlé une case sur deux (damier)", "shared/KnoxVisitor/KV_SitePlan.lua", "            for i = 1, #list - 1, 2 do\n                local x, y = world(list[i], list[i + 1])", "            for i = 1, #list - 1, 4 do\n                local x, y = world(list[i], list[i + 1])" },
    { "piste trouée", "shared/KnoxVisitor/KV_SitePlan.lua", "        for s = 0, steps do", "        for s = 0, steps, 2 do" },
    { "la route existante change de sol", "server/KnoxVisitor/KV_SiteServer.lua", "if not name or string.sub(name, 1, 18) ~= \"blends_natural_01_\" then return false end", "if not name then return false end" },
    { "sol jamais changé (brûlé posé par-dessus)", "server/KnoxVisitor/KV_SiteServer.lua", "        floor:setSprite(s)\n", "" },
    { "herbe rase laissée sur la terre", "server/KnoxVisitor/KV_SiteServer.lua", "if startsWithAny(name, SOFT) then return changingFloor and \"remove\" or \"keep\" end", "if startsWithAny(name, SOFT) then return \"keep\" end" },
    { "érosion pas coupée", "server/KnoxVisitor/KV_SiteServer.lua", "    sq:disableErosion()\n    table.insert", "    table.insert" },
    { "érosion pas coupée chez les joueurs (serveur)", "server/KnoxVisitor/KV_SiteServer.lua", "sendServerCommand(Site.MODULE, \"erosionOff\", { z = 0, list = S.erosionBatch })", "" },
    { "érosion pas coupée chez les joueurs (joueur)", "client/KnoxVisitor/KV_SiteClient.lua", "            sq:disableErosion()\n", "" },
    { "sol changé sans prévenir les joueurs", "server/KnoxVisitor/KV_SiteServer.lua", "    floor:transmitUpdatedSpriteToClients()\n", "" },
    { "camion reposé après un arrêt brutal", "server/KnoxVisitor/KV_SiteServer.lua", "            if sq:getVehicleContainer() then\n                log(\"vehicle \"", "            if false then\n                log(\"vehicle \"" },
    { "unité posée avant que ses cases soient chargées", "server/KnoxVisitor/KV_SiteServer.lua", "if not d.units[unit.id] and S.unitReady(p, unit) and not waiting(unit) then", "if not d.units[unit.id] and not waiting(unit) then" },
    { "peu de soldats", "shared/KnoxVisitor/KV_SitePlan.lua", "P.SHARES = { army = 0.60,", "P.SHARES = { army = 0.10," },
    { "soldats sans casque ni gilet", "shared/KnoxVisitor/KV_SitePlan.lua", "ArmyCamoGreen = { cat = \"army\", outfit = \"KV_ArmyCombat\"", "ArmyCamoGreen = { cat = \"army\", outfit = \"ArmyCamoGreen\"" },
    { "zombies : la taille ignorée", "shared/KnoxVisitor/KV_Site.lua", "if n < 0 then return Site.DEFAULT_ZOMBIES[size or Site.size()] or 120 end", "if n < 0 then return 120 end" },
    { "zombies : plus de 300", "shared/KnoxVisitor/KV_Site.lua", "if n > Site.MAX_ZOMBIES then n = Site.MAX_ZOMBIES end", "" },
    { "option de taille ignorée", "shared/KnoxVisitor/KV_Site.lua", "return Site.SIZES[i] or \"L\"", "return \"L\"" },
    { "options pas figées une fois le site commencé", "server/KnoxVisitor/KV_SiteServer.lua", "    if d.started and d.size then return d.size, tonumber(d.zombies) or 0, tonumber(d.postZombies) or 0 end\n", "" },
    { "le site de Retro Ray Gun 0.3.0 recouvert", "server/KnoxVisitor/KV_SiteServer.lua", "if s.id ~= avoid then table.insert(list, s) end", "table.insert(list, s)" },
    { "soucoupe jamais posée", "server/KnoxVisitor/KV_SiteServer.lua", "if op.saucer and KV.Saucer and type(KV.Saucer.placeOne) == \"function\" then", "if false then" },
    { "soucoupe pas tournée avec le site", "shared/KnoxVisitor/KV_SitePlan.lua", "        local rot = P.SIDE_ANGLE[side]", "        local rot = 0" },
    { "groupes de la soucoupe imposés", "shared/KnoxVisitor/KV_SitePlan.lua", "for _, g in ipairs(options.saucerGroups or (post and P.CRATER_WITH_POST) or P.SAUCER_GROUPS) do", "for _, g in ipairs(P.SAUCER_GROUPS) do" },
    { "lame jamais donnée", "server/KnoxVisitor/KV_SiteServer.lua", "{ id = \"blade\", type = \"KnoxVisitor.VisitorBlade\"", "{ id = \"blade\", type = \"KnoxVisitor.VisitorBladeX\"" },
    { "lame pas préparée", "server/KnoxVisitor/KV_SiteServer.lua", "if blade and type(blade.prepareNew) == \"function\" then blade.prepareNew(item, now) end", "" },
    { "butin en plus jamais appelé", "server/KnoxVisitor/KV_SiteServer.lua", "            S.extraLoot(c, def.info or {})\n", "" },
    { "butin en plus : une panne casse la caisse", "server/KnoxVisitor/KV_SiteServer.lua", "local ok, err = pcall(fn, container, info)", "local ok, err = true, fn(container, info)" },
    { "barbelés : bord mal tourné", "shared/KnoxVisitor/KV_SitePlan.lua", "return math.floor((RX + 1) / 2), math.floor(RY / 2), \"W\"", "return math.floor((RX + 1) / 2), math.floor(RY / 2), \"N\"" },
    { "tentes jamais couchées", "shared/KnoxVisitor/KV_SitePlan.lua", "            local we = w > h", "            local we = false" },
    { "camions pas tournés", "shared/KnoxVisitor/KV_SitePlan.lua", "dir = P.rotDir(side, o.facing)", "dir = o.facing" },
    { "pas de poste en L", "server/KnoxVisitor/KV_SiteServer.lua", "post = size == \"L\", postZombies", "post = false, postZombies" },
    { "poste jamais en miroir", "shared/KnoxVisitor/KV_SitePlan.lua", "P.POST_MIRROR = { A = true }", "P.POST_MIRROR = {}" },
    { "zombies du poste : option ignorée", "shared/KnoxVisitor/KV_Site.lua", "local n = math.floor(tonumber(sandbox(\"PostZombies\", Site.DEFAULT_POST_ZOMBIES)) or Site.DEFAULT_POST_ZOMBIES)", "local n = 60" },
    { "zombies du poste : plus de 100", "shared/KnoxVisitor/KV_Site.lua", "if n > Site.MAX_POST_ZOMBIES then n = Site.MAX_POST_ZOMBIES end", "" },
    { "opérateurs radio en tenue de combat", "shared/KnoxVisitor/KV_SitePlan.lua", "if z[1] == \"ArmyCamoGreen\" and z[7] == \"SALLE RADIO\" then outfit = \"ArmyCamoGreen\" end", "" },
    { "soldats du poste sans casque ni gilet", "shared/KnoxVisitor/KV_SitePlan.lua", "ArmyCamoGreen = \"KV_ArmyCombat\", ArmyServiceUniform", "ArmyCamoGreen = \"ArmyCamoGreen\", ArmyServiceUniform" },
    { "moitié B au cratère malgré le poste", "shared/KnoxVisitor/KV_SitePlan.lua", "(post and P.CRATER_WITH_POST)", "(false and P.CRATER_WITH_POST)" },
    { "convoi : véhicules du mod ignorés", "server/KnoxVisitor/KV_SiteServer.lua", "    if ok and v then return \"vehicles\" end\n", "" },
    { "convoi : accessoire ignoré", "server/KnoxVisitor/KV_SiteServer.lua", "    if S.propsReady() then return \"props\" end\n", "" },
    { "convoi reposé après un arrêt brutal", "server/KnoxVisitor/KV_SiteServer.lua", "        if hasMarked(squares, \"KV_site\") then\n            log(\"convoy already there\")\n            return false\n        end\n        for _, sq in ipairs(squares) do\n            if sq:getVehicleContainer() then\n                log(\"convoy: a vehicle is already there\")\n                return false\n            end\n        end\n", "" },
    { "un Coeur par compte", "server/KnoxVisitor/KV_SiteServer.lua", "local key = relic.perWorld and \"world\" or accountKey(player)", "local key = accountKey(player)" },
    { "Coeur pas préparé", "server/KnoxVisitor/KV_SiteServer.lua", "if core and type(core.prepareNew) == \"function\" then core.prepareNew(item) end", "" },
    { "cellules de Ray Generator sous un autre nom", "server/KnoxVisitor/KV_SiteServer.lua", "{ types = { \"RayGenerator.RayCell\" }", "{ types = { \"RayGenerator.GeneratorCell\" }" },
    -- intégration 0.1.0
    { "cellules de Ray Saber sous le nom supposé", "server/KnoxVisitor/KV_SiteServer.lua", "{ types = { \"PlasmaSaber.SaberCell\" }", "{ types = { \"RaySaber.SaberCell\" }" },
    { "cellules de Retro Ray Gun sous un autre nom", "server/KnoxVisitor/KV_SiteServer.lua", "{ types = { \"RetroRayGun.EnergyCell\" }", "{ types = { \"RetroRayGun.RayCell\" }" },
    { "camion jamais posé", "server/KnoxVisitor/KV_SiteServer.lua", "if op.props and KV.Props and type(KV.Props.placeOne) == \"function\" then", "if false then" },
    { "camion : rotation oubliée à la pose", "server/KnoxVisitor/KV_SiteServer.lua", "pcall(KV.Props.placeOne, g[1], g[2], g[3], sq:getZ(), g[4],", "pcall(KV.Props.placeOne, g[1], g[2], g[3], sq:getZ(), 0," },
    { "camion : case centre = case du pare-chocs", "shared/KnoxVisitor/KV_SitePlan.lua", "local px, py = fx - fdx, fy - fdy", "local px, py = fx, fy" },
    { "camion : demi-case du pare-chocs oubliée", "shared/KnoxVisitor/KV_SitePlan.lua", "local frontV = math.floor(t.front[2] - d[2] * 0.5)", "local frontV = math.floor(t.front[2])" },
    { "camion : sens de marche pas tourné avec le site", "shared/KnoxVisitor/KV_SitePlan.lua", "local heading = P.rotDir(side, t.heading)", "local heading = t.heading" },
    { "camion : rotation par l'ancienne règle (avant à l'ouest)", "shared/KnoxVisitor/KV_SitePlan.lua", "local okR, rot = pcall(props.rotFor, t.prop, heading)", "local okR, rot = true, (P.HEADING_ANGLE[t.heading] + P.SIDE_ANGLE[side]) % 360" },
    { "camion : une case à deux morceaux appelée deux fois", "shared/KnoxVisitor/KV_SitePlan.lua", "                    if not op.props then                      -- une case peut porter deux morceaux : un seul appel\n                        reserve(x, y, \"convoy\")\n                        op.props = { { t.prop, px, py, rot } }", "                    if true then\n                        reserve(x, y, \"convoy\")\n                        op.props = op.props or {}\n                        table.insert(op.props, { t.prop, px, py, rot })" },
    { "cratère avec la moitié B", "shared/KnoxVisitor/KV_SitePlan.lua", "P.CRATER_WITH_POST = { \"A\", \"D\" }", "P.CRATER_WITH_POST = { \"A\", \"B\", \"D\" }" },
    { "générateur du poste sur la tuile de Ray Generator", "shared/KnoxVisitor/KV_SitePlan.lua", "generator = FACING4(\"appliances_misc_01_\", 4, 5, 6, 7)", "generator = FACING4(\"appliances_misc_01_\", 1, 1, 1, 1)" },
    { "props : morceaux pas envoyés aux joueurs", "server/KnoxVisitor/KV_Props.lua", "    obj:transmitCompleteItemToClients()\n", "" },
    { "props : modèle de sprite oublié", "server/KnoxVisitor/KV_Props.lua", "    obj:setSpriteModelName(E.spriteModelName(p.model, r))\n", "" },
    { "props : toute la liste posée sur une case", "server/KnoxVisitor/KV_Props.lua", "        if x + dx == sx and y + dy == sy then", "        if true then" },
    { "lame : vraie préparation sans charge", "shared/KnoxVisitor/KV_Blade.lua", "    md[B.KEY_CHARGE] = 1\n", "    md[B.KEY_CHARGE] = 0\n" },
    { "coeur : vraie préparation sans plein", "shared/KnoxVisitor/KV_VisitorCore.lua", "    md.fuel = Core.MAX_FUEL\n", "" },
    { "infobulle de la lame enveloppée à chaque chargement", "client/KnoxVisitor/KV_BladeClient.lua", "if not ISToolTipInv or ISToolTipInv.KV_bladeTooltip then return false end", "if not ISToolTipInv then return false end" },
    { "infobulle du rayon enveloppée à chaque chargement", "client/KnoxVisitor/KV_RayTooltip.lua", "if not ISToolTipInv or ISToolTipInv.KV_rayTooltip then return false end", "if not ISToolTipInv then return false end" },
    { "relais du rayon jamais effacé", "client/KnoxVisitor/KV_RayTooltip.lua", "        KV.tooltipRelay = before\n", "" },
    { "allumer / éteindre enveloppé à chaque chargement", "client/KnoxVisitor/KV_BladeClient.lua", "if not ISInventoryPaneContextMenu.KV_bladeActivate then", "if true then" },
    { "menu de debug sans -debug ni administrateur", "client/KnoxVisitor/KV_DebugMenu.lua", "if test or #DM.entries == 0 or not DM.canDebug() then return end", "if test or #DM.entries == 0 then return end" },
    { "menu de debug inscrit à chaque chargement", "client/KnoxVisitor/KV_DebugMenu.lua", "if not DM.installed then", "if true then" },
    { "sous-menu de debug en double au rechargement", "client/KnoxVisitor/KV_DebugMenu.lua", "        if DM.entries[i].name == name then table.remove(DM.entries, i) end\n", "" },
    { "le Coeur garde son propre menu de debug", "client/KnoxVisitor/KV_VisitorCoreClient.lua", "KV.DebugMenu.register(\"Visitor's Core\", 20,", "Events.OnFillWorldObjectContextMenu.Add(function(n, ctx, w, t) if not t then ctx:addOption(\"[KV debug] Visitor's Core\") end end); KV.DebugMenu.register(\"Visitor's Core\", 20," },
    { "caisse J-07 sans la note", "server/KnoxVisitor/KV_SiteServer.lua", "J07 = { { \"KnoxVisitor.ArmyMemo\", 1 }", "J07 = { { \"KnoxVisitor.ArmyMemoX\", 1 }" },
    { "baraque sans murs", "shared/KnoxVisitor/KV_SitePlan.lua", "if o.kind == \"hut\" or o.kind == \"hut_burnt\" then", "if false then" },
    { "I : piste d'origine (traverse le poste)", "shared/KnoxVisitor/KV_SiteRoutes.lua", "{ 7661, 10803 }, { 7648, 10816 }", "{ 7679, 10803 }, { 7648, 10834 }" },
    -- revue de code 0.1.0 (I-1 à M-7)
    { "endroit tiré au hasard, pas calculé depuis le monde (revue I-1)", "server/KnoxVisitor/KV_SiteServer.lua", "index = KV.hash(n, #list, 1993) % #list + 1", "index = ZombRand(#list) + 1" },
    { "graine du monde ignorée", "server/KnoxVisitor/KV_SiteServer.lua", "    if ok and n then return n, \"seed\" end\n", "" },
    { "nom de la sauvegarde ignoré", "server/KnoxVisitor/KV_SiteServer.lua", "    if ok2 and h then return h, \"save\" end\n", "" },
    { "caisse K-7 pas lue avant de donner (revue I-2)", "server/KnoxVisitor/KV_SiteServer.lua", "    S.mergeGiven(d, crate)\n    local given = d[relic.list]", "    local given = d[relic.list]" },
    { "note de la caisse K-7 pas reprise dans le ModData global", "server/KnoxVisitor/KV_SiteServer.lua", "            if v and not g[k] then g[k] = true end", "" },
    { "rien noté dans la caisse K-7", "server/KnoxVisitor/KV_SiteServer.lua", "            if v and not b[k] then b[k] = true; changed = true end", "" },
    { "note de la caisse pas renvoyée aux joueurs ni enregistrée tout de suite", "server/KnoxVisitor/KV_SiteServer.lua", "if changed then crate:transmitModData() end", "" },
    { "multijoueur : Rayon et Lame dans la caisse commune (revue I-3)", "server/KnoxVisitor/KV_SiteServer.lua", "if isServer() and not relic.perWorld then", "if false then" },
    { "multijoueur : le Coeur aussi dans l'inventaire", "server/KnoxVisitor/KV_SiteServer.lua", "if isServer() and not relic.perWorld then", "if isServer() then" },
    { "multijoueur : inventaire pas envoyé au joueur", "server/KnoxVisitor/KV_SiteServer.lua", "        sendAddItemToContainer(inv, item)\n", "" },
    { "multijoueur : pas de message", "server/KnoxVisitor/KV_SiteServer.lua", "        sendServerCommand(player, Site.MODULE, \"relicFound\", { onlineID = player:getOnlineID(), relic = relic.id })\n", "" },
    { "multijoueur : message envoyé à tous", "server/KnoxVisitor/KV_SiteServer.lua", "sendServerCommand(player, Site.MODULE, \"relicFound\"", "sendServerCommand(Site.MODULE, \"relicFound\"" },
    { "multijoueur : message jamais affiché", "client/KnoxVisitor/KV_SiteClient.lua", "    HaloTextHelper.addGoodText(player, getText(key))\n", "" },
    { "file vidée par table.remove(file, 1) (revue M-3)", "server/KnoxVisitor/KV_SiteServer.lua", "        local k = S.queue[S.qhead]\n        S.queue[S.qhead] = nil\n        S.qhead = S.qhead + 1\n", "        local k = table.remove(S.queue, 1)\n        S.qtail = S.qtail - 1\n" },
    { "tente médicale vide (revue M-4)", "server/KnoxVisitor/KV_SiteServer.lua", "    tent_medical = { ", "    tent_medicalX = { " },
    { "debug : le -debug du serveur suffit pour le Coeur (revue M-5)", "server/KnoxVisitor/KV_VisitorCoreServer.lua", "local function debugAllowed(player)\n    if isServer() then", "local function debugAllowed(player)\n    if getDebug() then return true end\n    if isServer() then" },
    { "debug : le -debug du serveur suffit pour la soucoupe", "server/KnoxVisitor/KV_Saucer.lua", "local function debugAllowed(player)\n    if isServer() then", "local function debugAllowed(player)\n    if getDebug() then return true end\n    if isServer() then" },
    { "camion du poste sur la piste, comme avant la revue (M-6)", "shared/KnoxVisitor/KV_SitePost.lua", "front = { -3.50, 45.00 }", "front = { 0.50, 45.00 }" },
    { "camion du poste à l'est, sur le grillage et le portail", "shared/KnoxVisitor/KV_SitePost.lua", "front = { -3.50, 45.00 }", "front = { 4.50, 45.00 }" },
    { "contrôle de l'entrée pas en miroir avec le poste", "shared/KnoxVisitor/KV_SitePlan.lua", "if postMirror and o.v > half then", "if false then" },
    { "moitié B au sol sur la piste (repli)", "shared/KnoxVisitor/KV_SitePlan.lua", "                tx, ty = world(t.u + (t.away or 0), t.v)\n", "" },
    { "caisse K-7 jamais réessayée (revue M-7)", "server/KnoxVisitor/KV_SiteServer.lua", "                d.units[unit.id] = nil                   -- pas posée", "                -- pas posée" },
    { "caisse K-7 réessayée à chaque minute", "server/KnoxVisitor/KV_SiteServer.lua", "S.k7Wait = S.K7_RETRY_MINUTES - 1", "S.k7Wait = 0" },
    { "case de la K-7 bloquée à la construction jamais revue", "server/KnoxVisitor/KV_SiteServer.lua", "    if md.KV_sq == 2 then\n        if sq:getFloor()", "    if md.KV_sq == 2 then\n        if true or sq:getFloor()" },
    -- 0.2.0 : le convoi qui roule (S.placeConvoy, KV_SitePlan, menu de debug « Convoy »)
    { "convoi : lacet au hasard gardé (pas de setAngles)", "server/KnoxVisitor/KV_SiteServer.lua", "    v:setAngles(0, h[4], 0)", "    -- v:setAngles(0, h[4], 0)" },
    { "convoi : pas attelé", "server/KnoxVisitor/KV_SiteServer.lua", "    local ok, err = pcall(function() tractor:addPointConstraint(nil, trailer, a, a) end)", "    local ok, err = true, nil" },
    { "convoi : attelé à l'envers (la remorque tire)", "server/KnoxVisitor/KV_SiteServer.lua", "tractor:addPointConstraint(nil, trailer, a, a)", "trailer:addPointConstraint(nil, tractor, a, a)" },
    { "convoi : attelé par un joueur", "server/KnoxVisitor/KV_SiteServer.lua", "tractor:addPointConstraint(nil, trailer, a, a)", "tractor:addPointConstraint(tractor, trailer, a, a)" },
    { "convoi : attelé malgré le refus du jeu", "server/KnoxVisitor/KV_SiteServer.lua", "    if not okCan or not can then\n", "    if false then\n" },
    { "convoi : 6 cases entre les origines", "server/KnoxVisitor/KV_SiteServer.lua", "    gap = 5,", "    gap = 6," },
    { "convoi : réservoir plein", "server/KnoxVisitor/KV_SiteServer.lua", "    fuel = { 10, 25 },", "    fuel = { 100, 100 }," },
    { "convoi : batterie pas réglée", "server/KnoxVisitor/KV_SiteServer.lua", "            battery:getInventoryItem():setUsedDelta(between(C.battery) / 100)\n", "" },
    { "convoi : portes verrouillées", "server/KnoxVisitor/KV_SiteServer.lua", "                door:setLocked(false)", "                door:setLocked(true)" },
    { "convoi : portes laissées comme à la création", "server/KnoxVisitor/KV_SiteServer.lua", "                door:setLocked(false)\n", "" },
    { "convoi : alarme laissée", "server/KnoxVisitor/KV_SiteServer.lua", "        v:setAlarmed(false)\n", "" },
    { "convoi : pièces neuves", "server/KnoxVisitor/KV_SiteServer.lua", "            part:setCondition(between(C.condition))\n", "" },
    { "convoi : état des pièces pas envoyé", "server/KnoxVisitor/KV_SiteServer.lua", "            v:transmitPartCondition(part)\n", "" },
    { "convoi : camion statique en plus des véhicules", "server/KnoxVisitor/KV_SiteServer.lua", "        if res == \"failed\" and S.propsReady()", "        if res ~= \"none\" and S.propsReady()" },
    { "convoi : pas de repli si la remorque ne peut pas être posée", "server/KnoxVisitor/KV_SiteServer.lua", "        if res == \"failed\" and S.propsReady()", "        if false and S.propsReady()" },
    { "convoi : place non valide pas vue", "server/KnoxVisitor/KV_SiteServer.lua", "    if v:getId() < 0 or v:getSquare() == nil then\n", "    if v:getSquare() == nil then\n" },
    { "convoi : monde de la 0.1.0 passé aux véhicules", "server/KnoxVisitor/KV_SiteServer.lua", "    local frozen = d.convoy or \"props\"", "    local frozen = d.convoy or \"vehicles\"" },
    { "convoi : mode pas figé au début du site", "server/KnoxVisitor/KV_SiteServer.lua", "    d.convoy = S.convoyMode()            -- 0.2.0", "    -- d.convoy = S.convoyMode()            -- 0.2.0" },
    { "convoi : angle du sud faux", "server/KnoxVisitor/KV_SiteServer.lua", "S = { 0, 1, \"S\", 0 }", "S = { 0, 1, \"S\", 180 }" },
    { "convoi : avant du tracteur au-delà du pare-chocs", "server/KnoxVisitor/KV_SiteServer.lua", "    local back = math.ceil(S.CONVOY.front)", "    local back = math.floor(S.CONVOY.front)" },
    { "convoi : ModData KV_site oublié", "server/KnoxVisitor/KV_SiteServer.lua", "    v:getModData().KV_site = true          -- même tick", "    -- v:getModData().KV_site = true          -- même tick" },
    { "convoi : voie décentrée (plan)", "shared/KnoxVisitor/KV_SitePlan.lua", "pu, pv = t.u - 1 + t.width / 2,", "pu, pv = t.u + t.width / 2," },
    { "convoi : sens de marche du plan, pas du monde", "shared/KnoxVisitor/KV_SitePlan.lua", "heading = heading, pfx = fx", "heading = t.heading, pfx = fx" },
    { "convoi : debug sans contrôle des droits", "server/KnoxVisitor/KV_SiteServer.lua", "    if player == nil or not debugAllowed(player) then", "    if player == nil then" },
    { "convoi : commande de debug pas reçue", "server/KnoxVisitor/KV_SiteServer.lua", "    if command == S.DEBUG_CONVOY then\n        S.onConvoyDebug(player, args)\n    elseif", "    if false then\n        S.onConvoyDebug(player, args)\n    elseif" },
    { "convoi : le menu de debug n'envoie rien", "client/KnoxVisitor/KV_ConvoyClient.lua", "    sendClientCommand(player, Client.MODULE, Client.COMMAND, args)\n", "" },
    { "convoi : réponse du debug jamais dite (multijoueur)", "client/KnoxVisitor/KV_ConvoyClient.lua", "player:Say(args.text)", "print(args.text)" },
}

print("== mutations : chaque version cassée doit faire échouer le banc")
local alive = 0
for i, m in ipairs(MUTATIONS) do
  if ONLY_MUTATION == nil or ONLY_MUTATION == i then
    local src = SOURCES[m[2]]
    local a, b = src:find(m[3], 1, true)
    if not a then
        print("  MUTATION " .. i .. " introuvable dans " .. m[2] .. " : " .. m[1])
        alive = alive + 1
    else
        PATCHED = { [m[2]] = src:sub(1, a - 1) .. m[4] .. src:sub(b + 1) }
        n = 0
        print = function() end
        local failures = runAll(true)
        print = savedPrint
        if #failures == 0 then
            alive = alive + 1
            print("  SURVIT " .. i .. " : " .. m[1])
        else
            print("  tuée " .. i .. " : " .. m[1] .. "  ->  " .. failures[1]:sub(1, 110))
        end
    end
  end
end
PATCHED = nil
if alive > 0 then
    print("mutations : " .. alive .. " survivante(s)")
    os.exit(1)
end
print("mutations : " .. (ONLY_MUTATION and 1 or #MUTATIONS) .. " tuée(s) sur " .. (ONLY_MUTATION and 1 or #MUTATIONS))
