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
--   KnoxVisitor.Saucer.placePair(x, y, z, rot [, groupes]) : A + B + D (ou seulement les groupes donnés, par
--     exemple { "A", "D" }) à leur place de la scène du rendu (centre de la scène en x, y) ;
--     KnoxVisitor.Saucer.pairOffset(half, rot) : case centre de chaque groupe dans la scène ;
--     KnoxVisitor.Saucer.footprintPair(rot [, groupes]) : cases de la scène (depuis son centre).
--   KnoxVisitor.Saucer.placeCrater(x, y, z, rot) : le cratère du site = moitié A + débris D, SANS la moitié B
--     (elle est sur la remorque du camion : KnoxVisitor.Props.place("truckV1", ...), KV_Props.lua). Mêmes places
--     que dans placePair : les débris restent entre A et l'endroit vide où était B.
--   KnoxVisitor.Saucer.placeOne(half, x, y, z, rot, sx, sy) : seulement le morceau de la case (sx, sy), pour
--     construire au fil du chargement des cases ; retourne 1 ou 0.
--   KnoxVisitor.Saucer.clear(x, y, z, radius) : enlève les morceaux de soucoupe autour (outil de debug).
-- Le moteur de pose (tuiles, marques, envoi aux joueurs) est commun avec les props : KnoxVisitor.PropEngine
-- (KV_Props.lua).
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
require "KnoxVisitor/KV_Props"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
local Data = KV.SaucerData
local E = KV.PropEngine

local Saucer = KV.Saucer or {}
KV.Saucer = Saucer

Saucer.MODULE = E.MODULE                   -- module des scripts et des commandes réseau
Saucer.SPRITE_SOLID = E.SPRITE_SOLID
Saucer.SPRITE_FREE = E.SPRITE_FREE
Saucer.OBJECT_NAME = "KnoxVisitorSaucer"
Saucer.GROUPS = { "A", "B", "D" }
Saucer.CRATER_GROUPS = { "A", "D" }        -- le cratère du site : la moitié B est sur la remorque
Saucer.DEBUG_COMMAND = "saucerDebug"
Saucer.DEBUG_REPLY = "saucerDebugDone"
Saucer.DEBUG_RANGE = 40                    -- cases : une demande de debug doit viser près du joueur
Saucer.DEBUG_CLEAR_RADIUS = 16

local function log(msg)
    print("[KnoxVisitor] saucer: " .. msg)
end

local normRot = E.normRot
Saucer.normRot = normRot
Saucer.rotate = E.rotate
Saucer.spriteModelName = E.spriteModelName

local function group(half)
    if half == "A" or half == "B" or half == "D" then return Data.groups[half] end
    return nil
end

function Saucer.footprint(half, rot)
    return E.footprint(group(half), rot)
end

-- Pour construire au fil du chargement des cases (LoadGridsquare) : pose seulement le morceau du groupe (case
-- centre x, y, rotation rot) qui tombe sur la case (sx, sy). Retourne 1 s'il est posé, 0 sinon (pas de morceau
-- sur cette case, case absente ou sans sol).
function Saucer.placeOne(half, x, y, z, rot, sx, sy)
    local list = group(half)
    local r = normRot(rot)
    if list == nil or r == nil then return 0 end
    return E.placeOneFromList(list, "KV_saucer", half, x, y, z, r, sx, sy, Saucer.OBJECT_NAME)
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
    local placed = E.placeList(list, "KV_saucer", half, x, y, z, r, Saucer.OBJECT_NAME)
    return placed
end

-- Case centre d'un groupe quand la scène entière est posée en x, y (rot comprise).
function Saucer.pairOffset(half, rot)
    local o = Data.pair[half]
    local r = normRot(rot)
    if o == nil or r == nil then return nil, nil end
    return E.rotate(o.dx, o.dy, r)
end

-- 0.2.0 : au cratère sans la moitié B (site L, placeCrater), la moitié A garde toujours la rotation CAMERA_ROT : sa
-- coupe regarde le sud-est, la caméra du jeu, quelle que soit la rotation du site ; sa place dans la scène
-- (pairOffset) tourne avec le site. Les débris D restent hors du disque de A (dev/blender/soucoupe.py, 3,25 m autour
-- de son axe) : rien ne se croise, dans aucune rotation. Avec la moitié B (sites S et M), tout tourne ensemble.
Saucer.CAMERA_ROT = 0

function Saucer.groupRot(half, rot, groups)
    if half ~= "A" then return rot end
    for _, g in ipairs(groups or Saucer.GROUPS) do
        if g == "B" then return rot end
    end
    return Saucer.CAMERA_ROT
end

function Saucer.placePair(x, y, z, rot, groups)
    local r = normRot(rot)
    if r == nil then
        log("placePair: bad rotation " .. tostring(rot))
        return 0
    end
    local total = 0
    for _, half in ipairs(groups or Saucer.GROUPS) do
        local ox, oy = Saucer.pairOffset(half, r)
        if ox ~= nil then
            total = total + Saucer.place(half, math.floor(x) + ox, math.floor(y) + oy, z, Saucer.groupRot(half, r, groups))
        end
    end
    return total
end

function Saucer.footprintPair(rot, groups)
    local r = normRot(rot)
    local out = {}
    if r == nil then return out end
    for _, half in ipairs(groups or Saucer.GROUPS) do
        local ox, oy = Saucer.pairOffset(half, r)
        if ox ~= nil then
            local fp = Saucer.footprint(half, Saucer.groupRot(half, r, groups))
            for i = 1, #fp do
                local c = fp[i]
                out[#out + 1] = { ox + c[1], oy + c[2], dx = ox + c[1], dy = oy + c[2], solid = c.solid, half = half }
            end
        end
    end
    return out
end

function Saucer.placeCrater(x, y, z, rot)
    return Saucer.placePair(x, y, z, rot, Saucer.CRATER_GROUPS)
end

function Saucer.clear(x, y, z, radius)
    return E.clear(x, y, z, radius or Saucer.DEBUG_CLEAR_RADIUS, "KV_saucer")
end

---------------------------------------------------------------------------------------------------
-- Commande de debug (premier essai en jeu) : le menu du clic droit (client/KnoxVisitor/KV_SaucerClient.lua)
-- l'envoie. Sur un serveur, elle n'est exécutée que si le joueur a le droit de poser des tuiles (administrateur :
-- Capability.UseBrushToolManager), MÊME si le serveur tourne en mode -debug ; en solo, le mode -debug suffit. La case
-- visée doit être près du joueur.
-- Actions : place (A + B + D), crater (A + D), half (A ou B seule), prop (name = un prop de KV_Props.lua),
-- clear (tous les morceaux de soucoupe et de props autour).

local function debugAllowed(player)
    if isServer() then
        if player == nil then return false end
        local role = player:getRole()
        if role ~= nil and role:hasCapability(Capability.UseBrushToolManager) then return true end
        return false
    end
    return getDebug() == true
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
        local n = E.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS, nil)
        reply(player, string.format("KV debug: %d saucer and prop pieces removed", n))
        return
    end
    local r = normRot(args.rot or 0)
    if r == nil then
        log("debug command refused for " .. who .. ": bad rotation")
        return
    end
    if action == "place" then
        E.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS, nil)
        local n = Saucer.placePair(x, y, pz, r)
        reply(player, string.format("KV debug: saucer placed at %d,%d rot %d (%d pieces)", x, y, r, n))
    elseif action == "crater" then
        E.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS, nil)
        local n = Saucer.placeCrater(x, y, pz, r)
        reply(player, string.format("KV debug: crater (half A + debris) placed at %d,%d rot %d (%d pieces)", x, y, r, n))
    elseif action == "half" and (args.half == "A" or args.half == "B") then
        local n = Saucer.place(args.half, x, y, pz, r)
        reply(player, string.format("KV debug: half %s placed at %d,%d rot %d (%d pieces)", args.half, x, y, r, n))
    elseif action == "prop" and KV.Props.exists(args.name) then
        E.clear(x, y, pz, Saucer.DEBUG_CLEAR_RADIUS, nil)
        local n = KV.Props.place(args.name, x, y, pz, r)
        reply(player, string.format("KV debug: prop %s placed at %d,%d rot %d (%d pieces)", args.name, x, y, r, n))
    else
        log("debug command refused for " .. who .. ": unknown action " .. tostring(action))
    end
end

-- La masse ne casse pas un morceau (soucoupe ou prop) : l'action (ISDestroyStuffAction, dans shared/, déjà chargée
-- ici) est refusée par le serveur ; le curseur des joueurs ne la propose pas (client/KnoxVisitor/KV_SaucerClient.lua).
function Saucer.protectFromSledgehammer()
    if ISDestroyStuffAction == nil or Saucer.wrappedDestroy then return end
    local original = ISDestroyStuffAction.isValid
    ISDestroyStuffAction.isValid = function(self)
        if E.isPiece(self.item) then return false end
        return original(self)
    end
    -- 0.5.1 : le serveur n'appelle pas isValid, seulement complete() (NetTimedAction.perform)
    local originalComplete = ISDestroyStuffAction.complete
    if originalComplete then
        ISDestroyStuffAction.complete = function(self, ...)
            if E.isPiece(self.item) then return false end
            return originalComplete(self, ...)
        end
    end
    Saucer.wrappedDestroy = true
end

Saucer.protectFromSledgehammer()
Events.OnClientCommand.Add(Saucer.onClientCommand)
