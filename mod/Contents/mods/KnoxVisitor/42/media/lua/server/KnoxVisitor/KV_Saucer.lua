-- Knox Visitor 0.1 : la soucoupe V2 « La Brisée » posée dans le monde en modèles 3D (serveur et solo).
--
-- La soucoupe est coupée en un morceau par case (dev/soucoupe/decoupe_soucoupe.py). Chaque morceau est un objet du
-- monde (IsoObject) posé sur sa case avec une tuile vanilla, et son modèle 3D lui est donné par
-- setSpriteModelName("KnoxVisitor.<morceau>_r<rotation>") : un bloc « spriteModel » de
-- media/scripts/KnoxVisitor/KV_Saucer{A,B,D}.txt. Trois groupes : A (grande moitié, dôme fendu), B (moitié
-- relevée sur sa tranche), D (débris au sol). A et B se posent séparément ; placePair recompose la scène choisie.
--
-- Interface (plan 0.1, lot « soucoupe ») :
--   KnoxVisitor.Saucer.place(half, x, y, z, rot) : pose le groupe "A", "B" (ou "D"), sa case centre en x, y, z,
--     tourné de rot = 0, 90, 180 ou 270 degrés (sens des aiguilles, vu de dessus). Chaque objet porte
--     getModData().KV_site = true (et KV_saucer = groupe), il est envoyé aux joueurs. Retourne le nombre d'objets posés.
--   KnoxVisitor.Saucer.footprint(half, rot) : liste des cases occupées, { {dx, dy}, ... } (chaque entrée a aussi
--     .dx, .dy et .solid = la case bloque le passage).
--   KnoxVisitor.Saucer.placePair(x, y, z, rot) : A + B + D à leur place de la scène (centre de la scène en x, y) ;
--     KnoxVisitor.Saucer.pairOffset(half, rot) : case centre de chaque groupe dans la scène.
--   KnoxVisitor.Saucer.placeOne(half, x, y, z, rot, sx, sy) : seulement le morceau de la case (sx, sy), pour
--     construire au fil du chargement des cases ; retourne 1 ou 0.
--   KnoxVisitor.Saucer.clear(x, y, z, radius) : enlève les morceaux de soucoupe autour (outil de debug).
--
-- En multijoueur, les fichiers de server/ tournent aussi chez les joueurs : ce fichier s'arrête tout de suite chez
-- eux. Seul le serveur pose (un objet posé par un joueur n'existerait que chez lui).
--
-- Appels du jeu (vérifiés dans le code du jeu 42.22.2, détails dans docs/soucoupe.md) :
--   IsoObject.new(case, tuile, nom) + case:AddTileObject(objet) + objet:transmitCompleteItemToClients()
--     (paquet AddItemToMap -> IsoObject.save/load chez les joueurs ; ne fait rien en solo) ;
--   objet:setSpriteModelName(nom) : IsoObject.getSpriteModel lit ce nom avant le modèle de la tuile ; le nom est
--     sauvé avec l'objet (IsoObject.save, drapeau 8192) et voyage avec lui ; si le modèle manque, la tuile 2D
--     s'affiche (IsoObject.renderModel -> NoModel/Failed) ;
--   case:transmitRemoveItemFromSquare(objet) : enlève et prévient les joueurs sur un serveur, enlève en solo ;
--   joueur:getRole():hasCapability(Capability.UseBrushToolManager) : droit de poser des tuiles (ClientCommands.lua).
--
-- Tuiles (propriétés lues dans media/tile_definitions avec dev/pz_tiles.py de KnoxVisitor-RayGun) :
--   boulders_0 (case bloquante) : solidtrans, BlocksPlacement, IsLow, Surface 12 sans IsSurfaceOffset (le modèle
--     n'est pas relevé), pas de CustomName (ni minerai IsoObject.isOre, ni « ramasser » ISPickUpGroundCoverItem),
--     ni IsMoveAble, ni conteneur ; ininflammable (fireRequirement 900000) ;
--   street_decoration_01_48 (case libre : débris, bords) : seulement MaterialType ; ni bloquante, ni ramassable,
--     ni cendres (floors_burnt_01_1 se balaie : ISClearAshes), ni végétation, ni sol.

if isClient() then return end

require "KnoxVisitor/KV_SaucerData"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
local Data = KV.SaucerData

local Saucer = KV.Saucer or {}
KV.Saucer = Saucer

Saucer.MODULE = "KnoxVisitor"              -- module des scripts et des commandes réseau
Saucer.SPRITE_SOLID = "boulders_0"
Saucer.SPRITE_FREE = "street_decoration_01_48"
Saucer.OBJECT_NAME = "KnoxVisitorSaucer"
Saucer.GROUPS = { "A", "B", "D" }
Saucer.DEBUG_COMMAND = "saucerDebug"
Saucer.DEBUG_REPLY = "saucerDebugDone"
Saucer.DEBUG_RANGE = 40                    -- cases : une demande de debug doit viser près du joueur
Saucer.DEBUG_CLEAR_RADIUS = 16

local function log(msg)
    print("[KnoxVisitor] saucer: " .. msg)
end

-- 0, 90, 180, 270 (ou -90, 360...) ; nil pour un autre angle.
local function normRot(rot)
    rot = tonumber(rot)
    if rot == nil then return nil end
    rot = math.floor(rot + 0.5) % 360
    if rot == 0 or rot == 90 or rot == 180 or rot == 270 then return rot end
    return nil
end
Saucer.normRot = normRot

-- Tourne une case (dx vers l'est, dy vers le sud) de rot degrés dans le sens des aiguilles (vu de dessus) :
-- 90 envoie le nord vers l'est et l'est vers le sud.
function Saucer.rotate(dx, dy, rot)
    if rot == 90 then return -dy, dx end
    if rot == 180 then return -dx, -dy end
    if rot == 270 then return dy, -dx end
    return dx, dy
end

local function group(half)
    if half == "A" or half == "B" or half == "D" then return Data.groups[half] end
    return nil
end

-- Nom complet du bloc spriteModel d'un morceau tourné (KV_Saucer<groupe>.txt).
function Saucer.spriteModelName(model, rot)
    return Saucer.MODULE .. "." .. model .. "_r" .. string.format("%d", rot)
end

function Saucer.footprint(half, rot)
    local list = group(half)
    local r = normRot(rot)
    local out = {}
    if list == nil or r == nil then return out end
    for i = 1, #list do
        local p = list[i]
        local dx, dy = Saucer.rotate(p.dx, p.dy, r)
        out[#out + 1] = { dx, dy, dx = dx, dy = dy, solid = p.solid }
    end
    return out
end

-- Les objets de soucoupe d'une case (tous, ou ceux d'un groupe).
local function piecesOn(sq, half)
    local found = {}
    local objects = sq:getObjects()
    for i = objects:size() - 1, 0, -1 do
        local obj = objects:get(i)
        if obj:hasModData() then
            local tag = obj:getModData().KV_saucer
            if tag ~= nil and (half == nil or tag == half) then found[#found + 1] = obj end
        end
    end
    return found
end

local function removePieces(sq, half)
    local list = piecesOn(sq, half)
    for i = 1, #list do sq:transmitRemoveItemFromSquare(list[i]) end
    return #list
end

-- Pose un morceau p (entrée des données) tourné de r sur la case sq ; faux si la case manque ou n'a pas de sol.
local function placePiece(sq, half, p, r)
    if sq == nil or sq:getFloor() == nil then return false end
    removePieces(sq, half)   -- poser deux fois au même endroit ne double rien
    local obj = IsoObject.new(sq, p.solid and Saucer.SPRITE_SOLID or Saucer.SPRITE_FREE, Saucer.OBJECT_NAME)
    obj:setSpriteModelName(Saucer.spriteModelName(p.model, r))
    local md = obj:getModData()
    md.KV_site = true
    md.KV_saucer = half
    sq:AddTileObject(obj)
    obj:transmitCompleteItemToClients()
    return true
end

-- Pour construire au fil du chargement des cases (LoadGridsquare) : pose seulement le morceau du groupe (case
-- centre x, y, rotation rot) qui tombe sur la case (sx, sy). Retourne 1 s'il est posé, 0 sinon (pas de morceau
-- sur cette case, case absente ou sans sol).
function Saucer.placeOne(half, x, y, z, rot, sx, sy)
    local list = group(half)
    local r = normRot(rot)
    if list == nil or r == nil then return 0 end
    x, y, z, sx, sy = math.floor(x), math.floor(y), math.floor(z or 0), math.floor(sx), math.floor(sy)
    for i = 1, #list do
        local p = list[i]
        local dx, dy = Saucer.rotate(p.dx, p.dy, r)
        if x + dx == sx and y + dy == sy then
            if placePiece(getCell():getGridSquare(sx, sy, z), half, p, r) then return 1 end
            return 0
        end
    end
    return 0
end

function Saucer.place(half, x, y, z, rot)
    local list = group(half)
    local r = normRot(rot)
    if list == nil then
        log("place: unknown half " .. tostring(half))
        return 0
    end
    if r == nil then
        log("place: bad rotation " .. tostring(rot))
        return 0
    end
    x, y, z = math.floor(x), math.floor(y), math.floor(z or 0)
    local cell = getCell()
    local placed, missing = 0, 0
    for i = 1, #list do
        local p = list[i]
        local dx, dy = Saucer.rotate(p.dx, p.dy, r)
        if placePiece(cell:getGridSquare(x + dx, y + dy, z), half, p, r) then
            placed = placed + 1
        else
            missing = missing + 1
        end
    end
    if missing > 0 then
        log(string.format("place %s at %d,%d,%d rot %d: %d squares not loaded or without floor", half, x, y, z, r, missing))
    end
    return placed
end

-- Case centre d'un groupe quand la scène entière est posée en x, y (rot comprise).
function Saucer.pairOffset(half, rot)
    local o = Data.pair[half]
    local r = normRot(rot)
    if o == nil or r == nil then return nil, nil end
    return Saucer.rotate(o.dx, o.dy, r)
end

function Saucer.placePair(x, y, z, rot)
    local r = normRot(rot)
    if r == nil then
        log("placePair: bad rotation " .. tostring(rot))
        return 0
    end
    local total = 0
    for _, half in ipairs(Saucer.GROUPS) do
        local ox, oy = Saucer.pairOffset(half, r)
        total = total + Saucer.place(half, math.floor(x) + ox, math.floor(y) + oy, z, r)
    end
    return total
end

function Saucer.clear(x, y, z, radius)
    x, y, z = math.floor(x), math.floor(y), math.floor(z or 0)
    radius = math.floor(radius or Saucer.DEBUG_CLEAR_RADIUS)
    local cell = getCell()
    local removed = 0
    for yy = y - radius, y + radius do
        for xx = x - radius, x + radius do
            local sq = cell:getGridSquare(xx, yy, z)
            if sq ~= nil then removed = removed + removePieces(sq, nil) end
        end
    end
    return removed
end

---------------------------------------------------------------------------------------------------
-- Commande de debug (premier essai en jeu) : le menu du clic droit (client/KnoxVisitor/KV_SaucerClient.lua)
-- l'envoie ; elle n'est exécutée que si le jeu (ou le serveur) tourne en mode -debug, ou, sur un serveur, si le
-- joueur a le droit de poser des tuiles (administrateur). La case visée doit être près du joueur.

local function debugAllowed(player)
    if getDebug() then return true end
    if isServer() and player ~= nil then
        local role = player:getRole()
        if role ~= nil and role:hasCapability(Capability.UseBrushToolManager) then return true end
    end
    return false
end
Saucer.debugAllowed = debugAllowed

local function reply(player, text)
    log(text)
    if isServer() then
        sendServerCommand(player, Saucer.MODULE, Saucer.DEBUG_REPLY, { text = text })
    elseif player ~= nil then
        player:Say(text)   -- solo : le joueur du serveur est le joueur local
    end
end

function Saucer.onClientCommand(module, command, player, args)
    if module ~= Saucer.MODULE or command ~= Saucer.DEBUG_COMMAND then return end
    local who = player ~= nil and tostring(player:getUsername()) or "?"
    if player == nil or not debugAllowed(player) then
        log("debug command refused for " .. who)
        return
    end
    if type(args) ~= "table" then args = {} end
    local px, py, pz = math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ())
    local x, y = tonumber(args.x), tonumber(args.y)
    if x == nil or y == nil then x, y = px, py end
    x, y = math.floor(x), math.floor(y)
    if math.abs(x - px) > Saucer.DEBUG_RANGE or math.abs(y - py) > Saucer.DEBUG_RANGE then
        log("debug command refused for " .. who .. ": target too far")
        return
    end
    local action = args.action
    if action == "clear" then
        local n = Saucer.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS)
        reply(player, string.format("KV debug: %d saucer pieces removed", n))
        return
    end
    local r = normRot(args.rot or 0)
    if r == nil then
        log("debug command refused for " .. who .. ": bad rotation")
        return
    end
    if action == "place" then
        Saucer.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS)
        local n = Saucer.placePair(x, y, pz, r)
        reply(player, string.format("KV debug: saucer placed at %d,%d rot %d (%d pieces)", x, y, r, n))
    elseif action == "half" and (args.half == "A" or args.half == "B") then
        local n = Saucer.place(args.half, x, y, pz, r)
        reply(player, string.format("KV debug: half %s placed at %d,%d rot %d (%d pieces)", args.half, x, y, r, n))
    else
        log("debug command refused for " .. who .. ": unknown action " .. tostring(action))
    end
end

-- La masse ne casse pas un morceau : l'action (ISDestroyStuffAction, dans shared/, déjà chargée ici) est refusée
-- par le serveur ; le curseur des joueurs ne la propose pas (client/KnoxVisitor/KV_SaucerClient.lua).
function Saucer.protectFromSledgehammer()
    if ISDestroyStuffAction == nil or Saucer.wrappedDestroy then return end
    local original = ISDestroyStuffAction.isValid
    ISDestroyStuffAction.isValid = function(self)
        local obj = self.item
        if obj ~= nil and obj:hasModData() and obj:getModData().KV_saucer ~= nil then return false end
        return original(self)
    end
    Saucer.wrappedDestroy = true
end

Saucer.protectFromSledgehammer()
Events.OnClientCommand.Add(Saucer.onClientCommand)
