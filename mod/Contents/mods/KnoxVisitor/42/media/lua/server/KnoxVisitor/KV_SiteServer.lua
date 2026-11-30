-- Knox Visitor : le site du crash, côté serveur (et solo). Repris de Retro Ray Gun 0.3.0 (RRG_SiteServer.lua).
--
-- En multijoueur, les fichiers de server/ tournent aussi chez les joueurs : ce fichier s'arrête tout de suite chez
-- eux. C'est le serveur qui tire l'endroit, pose la scène, crée les zombies, remplit les caisses, donne les Rayons du
-- Visiteur et recharge leurs charges ; le jeu envoie ensuite tout cela aux joueurs. En solo, le même code tourne dans
-- le jeu du joueur.
--
-- 1. Au début du monde (OnInitGlobalModData), le serveur tire UN endroit parmi KnoxVisitor.Site.SPOTS et le note dans
--    son ModData global « KnoxVisitor_Site » (le seul sauvegardé). Il ne change plus jamais.
-- 2. Chaque minute de jeu, si la scène n'est pas encore posée et que toutes ses cases sont chargées, il la pose une
--    seule fois (drapeau built, mis AVANT de poser : même une erreur au milieu ne la reposera pas). Ensuite, rien ne
--    se recrée, même si les joueurs prennent ou cassent tout. Chaque objet posé porte la marque KV_site dans ses
--    données (enregistrées avec la carte) : si le jeu s'est arrêté brutalement après l'enregistrement de la carte
--    mais avant celui du ModData global, la scène déjà là est reconnue et n'est pas posée une 2e fois.
-- 3. La caisse « pièce à conviction K-7 » : quand un joueur arrive à 3 cases d'elle, le serveur y met UN Rayon
--    du Visiteur pour lui s'il n'en a jamais reçu : un par compte en multijoueur (liste des noms de compte), un par
--    monde en solo. Pas de 2e rayon non plus si le joueur en porte déjà un, ou si la caisse en contient déjà un à son
--    nom (après un arrêt brutal). Un site déjà construit continue de donner, même si l'option « site » est
--    coupée ensuite (l'option empêche seulement de construire).
-- 4. Chaque minute de jeu : les Rayons du Visiteur des joueurs regagnent leurs charges et leur état (chaque minute, et
--    non toutes les 10 : l'infobulle annonce la prochaine charge à la minute près).
--
-- Appels du jeu utilisés (vérifiés dans le code du jeu 42.22.2) :
--   IsoObject.new(case, sprite, nom) + case:AddTileObject + objet:transmitCompleteItemToClients (MOCampfire.lua) ;
--   case:transmitRemoveItemFromSquare (enlève et prévient les joueurs sur un serveur, enlève seulement en solo) ;
--   objet:createContainersFromSpriteProperties, conteneur:setExplored/setType/AddItem (ISMoveableSpriteProps.lua) ;
--   addZombiesInOutfit (crée de vrais zombies là où il tourne : serveur seulement) ;
--   objet:addItemToObjectSurface (IsoObject, passe par case:AddWorldInventoryItem, envoyé aux joueurs) ;
--   sendAddItemToContainer, syncHandWeaponFields, syncItemFields, sendRemoveItemFromContainer (ne font rien en solo).

if isClient() then return end

require "KnoxVisitor/KV_Site"
require "KnoxVisitor/KV_Ray"

local KV = KnoxVisitor
local Site = KV.Site
local Ray = KV.Ray

local S = {}
Site.server = S

local function log(msg)
    print("[KnoxVisitor] site: " .. msg)
end

local function nowHours()
    return getGameTime():getWorldAgeHours()
end

-- ModData global du serveur. Champs : spot (id), x, y, z, built, builtAt, k7 = {x, y, z},
-- given = { [compte] = true }, givenCount.
local function data()
    local t = ModData.getOrCreate(Site.MODDATA)
    if t.given == nil then t.given = {} end
    return t
end
S.data = data

-- Les joueurs à servir : sur un serveur, les joueurs connectés ; en solo, les joueurs locaux.
local function players()
    local out = {}
    if isServer() then
        local list = getOnlinePlayers()
        if list then
            for i = 0, list:size() - 1 do table.insert(out, list:get(i)) end
        end
    else
        for i = 0, getNumActivePlayers() - 1 do
            local p = getSpecificPlayer(i)
            if p then table.insert(out, p) end
        end
    end
    return out
end
S.players = players

---------------------------------------------------------------------------------------------------
-- 1. L'endroit, tiré une fois par monde.
function S.choose()
    local d = data()
    if d.spot ~= nil then return d end
    if not Site.enabled() then return d end
    local spot = Site.SPOTS[ZombRand(#Site.SPOTS) + 1]
    d.spot = spot.id
    d.x, d.y, d.z = spot.x, spot.y, spot.z or 0
    d.built = false
    log("chosen spot " .. tostring(spot.id) .. " at " .. tostring(spot.x) .. "," .. tostring(spot.y))
    return d
end

-- L'endroit pour la carte : { id, x, y, z }, ou nil s'il n'y a pas de site (option coupée avant la construction).
-- Un site déjà construit reste sur la carte même si l'option est coupée ensuite.
function S.info()
    local d = data()
    if not d.built then
        if not Site.enabled() then return nil end
        d = S.choose()
    end
    if d.spot == nil then return nil end
    return { id = d.spot, x = d.x, y = d.y, z = d.z or 0 }
end

-- Multijoueur : envoie l'endroit à ce joueur seul ; son jeu marque la carte (KV_SiteClient.lua). Sans site, le
-- joueur reçoit « siteNone » (son personnage dit que le rapport ne mène nulle part).
function S.sendReveal(player)
    local info = S.info()
    if not info then
        sendServerCommand(player, Site.MODULE, "siteNone", { onlineID = player:getOnlineID() })
        return false
    end
    info.onlineID = player:getOnlineID()
    sendServerCommand(player, Site.MODULE, "siteReveal", info)
    return true
end

---------------------------------------------------------------------------------------------------
-- 2. La scène.

-- Ce qu'on enlève pour faire place nette : arbres, buissons, herbes hautes, plantes, rochers (la carte et la
-- génération du monde B42 en posent : media/lua/server/WorldGen/features). Ce qu'on laisse sans gêne : les fondus
-- de sol, l'herbe rase, les feuilles mortes. Tout le reste est laissé, et rien n'est posé sur cette case : ce qu'un
-- joueur a construit ou posé, et ses plantes (cultures vegetation_farming_*, jardin vegetation_gardening_*, plantes
-- en pot vegetation_indoor_*, séchoirs vegetation_drying_*, foin vegetation_farm_*, haies vegetation_ornamental_*).
local REMOVE = { "vegetation_foliage", "vegetation_groundcover", "vegetation_trees", "jumbo_tree", "e_", "f_bushes",
                 "d_plants", "d_generic", "boulders", "crafting_ore" }
local KEEP = { "blends_natural", "blends_grassoverlays", "d_floorleaves", "floors_burnt" }

local function startsWithAny(name, list)
    for _, p in ipairs(list) do
        if string.sub(name, 1, #p) == p then return true end
    end
    return false
end

-- "remove", "keep" ou "block"
local function kindOf(obj)
    if instanceof(obj, "IsoTree") then return "remove" end
    local sprite = obj:getSprite()
    local name = sprite and sprite:getName()
    if not name then return "block" end
    if startsWithAny(name, KEEP) then return "keep" end
    if startsWithAny(name, REMOVE) then return "remove" end
    return "block"
end

-- Enlève la végétation de la case (le sol reste). Retourne vrai si la case est libre ensuite.
local function clearSquare(sq)
    local floor = sq:getFloor()
    local objects = sq:getObjects()
    local free = true
    for i = objects:size() - 1, 0, -1 do
        local obj = objects:get(i)
        if obj ~= floor then
            local kind = kindOf(obj)
            if kind == "remove" then
                sq:transmitRemoveItemFromSquare(obj)
            elseif kind == "block" then
                free = false
            end
        end
    end
    return free
end

-- Contexte d'une construction : la cellule, le centre, les cases déjà nettoyées, les compteurs (pour le banc).
local B = {}

local function square(dx, dy)
    return B.cell:getGridSquare(B.x + dx, B.y + dy, B.z)
end

-- Case prête : chargée, dehors, avec un sol, nettoyée ; nil sinon.
local function readySquare(dx, dy)
    local key = dx .. "," .. dy
    if B.ready[key] ~= nil then
        if B.ready[key] == false then return nil end
        return square(dx, dy)
    end
    local sq = square(dx, dy)
    local ok = sq ~= nil and sq:getFloor() ~= nil and sq:isOutside() and clearSquare(sq)
    B.ready[key] = ok
    if not ok then
        B.skipped = B.skipped + 1
        return nil
    end
    return sq
end

-- Conteneurs d'une tuile qui en a (caisse, tente, abri en bâche) : créés, marqués « fouillés » (le jeu n'y met
-- rien au hasard : sinon, au premier regard, il remplit un conteneur non fouillé avec sa liste de butin).
local function containers(obj, kind)
    obj:createContainersFromSpriteProperties()
    local list = {}
    for i = 0, obj:getContainerCount() - 1 do
        local c = obj:getContainerByIndex(i)
        c:setExplored(true)
        if kind then c:setType(kind) end
        table.insert(list, c)
    end
    return list
end

-- Pose une tuile du jeu (objet du monde) et l'envoie aux joueurs. Retourne l'objet, ou nil.
-- Sans fonction de remplissage, ses conteneurs éventuels sont créés vides (abris en bâche, tente).
local function place(dx, dy, sprite, fill)
    local sq = readySquare(dx, dy)
    if not sq then return nil end
    local obj = IsoObject.new(sq, sprite, "KnoxVisitor")
    obj:getModData().KV_site = true  -- reconnu après un arrêt brutal (S.findBuilt)
    if fill then fill(obj) else containers(obj) end  -- conteneurs remplis AVANT l'envoi aux joueurs
    sq:AddTileObject(obj)
    obj:transmitCompleteItemToClients()
    B.placed = B.placed + 1
    return obj
end

local function addItems(container, fullType, count)
    for _ = 1, count or 1 do
        container:AddItem(fullType)
    end
end

-- Objet posé au sol (débris, bûches) ; envoyé aux joueurs par le jeu.
local function ground(dx, dy, fullType)
    local sq = readySquare(dx, dy)
    if not sq then return nil end
    local item = instanceItem(fullType)
    if not item then return nil end
    sq:AddWorldInventoryItem(item, ZombRand(20, 80) / 100, ZombRand(20, 80) / 100, 0)
    B.items = B.items + 1
    return item
end

-- Petit hasard reproductible par case (même scène pour un même endroit, et pas de math.random en Kahlua).
local function hash(dx, dy, salt)
    local h = (dx * 73856093 + dy * 19349663 + (salt or 0) * 83492791) % 1000003
    if h < 0 then h = h + 1000003 end
    return h
end

local ASH = "floors_burnt_01_1"
local SCORCH = { "floors_burnt_01_8", "floors_burnt_01_13", "floors_burnt_01_14", "floors_burnt_01_15" }

local function burn(dx, dy, ash)
    if ash then
        place(dx, dy, ASH)
    else
        place(dx, dy, SCORCH[hash(dx, dy, 1) % #SCORCH + 1])
    end
    B.burnt = B.burnt + 1
end

-- Le cratère, le sillon venu du nord-ouest et les arbres couchés au bord du sillon.
local function buildCraterAndFurrow()
    for dx = -5, 5 do
        for dy = -5, 5 do
            local d = math.sqrt(dx * dx + dy * dy)
            if d <= 2.3 then
                burn(dx, dy, true)
            elseif d <= 5 and hash(dx, dy, 2) % 100 < 70 then
                burn(dx, dy, false)
            end
        end
    end
    for k = 4, 12 do
        for w = -1, 1 do
            local dx, dy = -k + w, -k - w
            if hash(dx, dy, 3) % 100 < 85 then burn(dx, dy, k <= 6 and w == 0) end
        end
        if k % 3 == 0 then
            ground(-k + 2, -k - 2, "Base.Log")
            ground(-k - 2, -k + 2, "Base.Log")
        end
    end
end

-- La « soucoupe » sous la bâche kaki : un bloc d'abris en bâche au centre, et des morceaux de métal qui dépassent.
-- (La soucoupe en 3D vient du lot « soucoupe » : KnoxVisitor.Saucer.)
local function buildTarp()
    -- abris en bâche du jeu (2 cases chacun) : face sud (camping_03_14, _15) et face nord (camping_03_8, _9)
    for _, x0 in ipairs({ -2, 0 }) do
        place(x0, -1, "camping_03_14"); place(x0 + 1, -1, "camping_03_15")
        place(x0, 0, "camping_03_8"); place(x0 + 1, 0, "camping_03_9")
    end
    local debris = {
        { -3, -2, "Base.SheetMetal" }, { 3, -1, "Base.SheetMetal" }, { 2, 2, "Base.SheetMetal" },
        { -3, 1, "Base.SmallSheetMetal" }, { 0, 2, "Base.SmallSheetMetal" }, { -1, -3, "Base.SmallSheetMetal" },
        { 3, 1, "Base.ScrapMetal" }, { -2, 2, "Base.ScrapMetal" }, { 1, -3, "Base.ScrapMetal" },
        { -4, 0, "Base.ElectronicsScrap" }, { 4, 0, "Base.Wire" }, { 2, -2, "Base.Tarp" }, { -2, -3, "Base.Tarp" },
    }
    for _, d in ipairs(debris) do ground(d[1], d[2], d[3]) end
end

-- Le cordon de l'armée, abandonné : barbelés tout autour (des morceaux manquent), une entrée au sud gardée par des
-- sacs de sable, un barrage poussé sur le côté et des cônes.
local WIRE_N, WIRE_W = "fencing_01_21", "fencing_01_20"         -- barbelés (BarbedWireFence : face N, face W)
local SAND_W, SAND_N, SAND_E, SAND_S = "carpentry_02_12", "carpentry_02_13", "carpentry_02_14", "carpentry_02_15"

local function buildCordon()
    local H = 10
    for i = -H, H do
        local gate = i >= -1 and i <= 1
        if hash(i, -H, 4) % 9 ~= 0 then place(i, -H, WIRE_N) end           -- bord nord
        if not gate and hash(i, H, 4) % 9 ~= 0 then place(i, H + 1, WIRE_N) end -- bord sud (entrée au milieu)
        if hash(-H, i, 5) % 9 ~= 0 then place(-H, i, WIRE_W) end           -- bord ouest
        if hash(H, i, 5) % 9 ~= 0 then place(H + 1, i, WIRE_W) end         -- bord est
        B.wire = B.wire + 1
    end
    for _, x in ipairs({ -4, -3, -2, 2, 3, 4 }) do place(x, H - 1, SAND_S) end -- sacs de sable de part et d'autre de l'entrée
    for y = 5, 7 do place(6, y, SAND_W) end                                    -- nid de sacs de sable au sud-est
    for x = 6, 8 do place(x, 5, SAND_N) end
    place(-3, H + 2, "construction_01_8")                                     -- barrage routier, poussé de côté
    place(2, H + 2, "street_decoration_01_26")
    place(3, H + 3, "street_decoration_01_27")
end

-- Tente verte du jeu (2 x 4 cases), posée comme RandomizedWorldBase.addTentNorthSouthNew : origine (ox, oy) =
-- coin nord-ouest ; camping_04_96 à _103. Son conteneur (« tent », sur camping_04_100 seulement) est créé vide.
local function buildTent(ox, oy)
    local base = 96
    local layout = {
        { 0, 3, 0 }, { 0, 2, 1 }, { 0, 1, 2 }, { 0, 0, 3 },
        { 1, 3, 4 }, { 1, 2, 5 }, { 1, 1, 6 }, { 1, 0, 7 },
    }
    local tentContainers = {}
    for _, t in ipairs(layout) do
        local n = base + t[3]
        place(ox + t[1], oy + t[2], "camping_04_" .. n, function(obj)
            for _, c in ipairs(containers(obj)) do table.insert(tentContainers, c) end
        end)
    end
    B.tents = B.tents + 1
    return tentContainers
end

-- Les objets de l'histoire (définis par la partie « indices » du mod, s'ils existent) :
-- KnoxVisitor.SITE_LORE_ITEMS = { "Module.Type", { type = "Module.Type", count = 1, where = "k7" | "tent" }, ... }
local function loreItems()
    local list = KV.SITE_LORE_ITEMS
    local out = {}
    if type(list) ~= "table" then return out end
    for _, e in ipairs(list) do
        if type(e) == "string" then
            table.insert(out, { type = e, count = 1, where = "k7" })
        elseif type(e) == "table" and type(e.type or e[1]) == "string" then
            table.insert(out, { type = e.type or e[1], count = tonumber(e.count) or 1, where = e.where or "k7" })
        end
    end
    return out
end

local function addLore(container, where)
    if not container then return end
    for _, e in ipairs(loreItems()) do
        if e.where == where then
            if getScriptManager():FindItem(e.type) then
                addItems(container, e.type, e.count)
                B.lore = B.lore + e.count
            else
                log("lore item not found: " .. tostring(e.type))
            end
        end
    end
end

local CRATE, CRATE2 = "location_military_generic_01_0", "location_military_generic_01_1"

-- Mods amis : si l'un d'eux est actif (son objet existe dans les scripts), la caisse K-7 donne en plus quelques
-- cellules pour son arme. Retro Ray Gun (le pistolet rouge, la copie humaine) : RetroRayGun.EnergyCell. Ray Saber
-- (ex Plasma Saber, le sabre copié) : sa cellule, sous son nom actuel ou l'ancien (le module change avec le nom).
S.FRIEND_CELLS = {
    { types = { "RetroRayGun.EnergyCell" }, min = 3, extra = 3 },
    { types = { "RaySaber.SaberCell", "PlasmaSaber.SaberCell" }, min = 1, extra = 2 },
}

function S.addFriendCells(container)
    local sm = getScriptManager()
    for _, f in ipairs(S.FRIEND_CELLS) do
        for _, t in ipairs(f.types) do
            if sm:FindItem(t) then
                addItems(container, t, f.min + ZombRand(f.extra))
                break
            end
        end
    end
end

-- Cases possibles pour la caisse K-7, dans l'ordre : si la première est occupée (objet posé par un joueur, tuile
-- inconnue), la suivante. Aucune n'est prise par une autre partie de la scène.
S.K7_SPOTS = { { 4, 3 }, { 3, 3 }, { 4, 2 }, { 3, 4 }, { 5, 2 }, { 2, 3 }, { 3, 5 }, { 5, 5 } }

-- Caisses de l'armée : la caisse K-7 (cellules, objets de l'histoire ; le Rayon du Visiteur y arrive pour
-- chaque joueur, voir giveRay) et deux caisses de matériel ordinaire.
local function buildCrates(d)
    local k7 = nil
    for _, spot in ipairs(S.K7_SPOTS) do
        if readySquare(spot[1], spot[2]) then
            k7 = place(spot[1], spot[2], CRATE, function(obj)
                local list = containers(obj, Site.K7_TYPE)
                local c = list[1]
                if c then
                    S.addFriendCells(c)
                    addLore(c, "k7")
                end
                obj:getModData().KV_K7 = true
            end)
            if k7 then
                d.k7 = { x = B.x + spot[1], y = B.y + spot[2], z = B.z }
                break
            end
        end
    end
    if not k7 then log("ERROR: no free square for the K-7 crate: no visitor ray in this world") end
    place(5, 3, CRATE2, function(obj)
        local c = containers(obj)[1]
        if c then
            addItems(c, "Base.Hat_Army", 1)
            addItems(c, "Base.Hat_GasMask", 1)
            addItems(c, "Base.GasmaskFilter", 2)
            addItems(c, "Base.Bandage", 3)
        end
    end)
    place(4, 4, CRATE, function(obj)
        local c = containers(obj)[1]
        if c then
            addItems(c, "Base.Rope", 1)
            addItems(c, "Base.BarbedWire", 2)
            addItems(c, "Base.DuctTape", 1)
            addItems(c, "Base.Battery", 2)
        end
    end)
    B.crates = B.crates + 3
    -- fûts verts de l'armée
    place(-4, 6, "location_military_generic_01_6")
    place(-3, 6, "location_military_generic_01_14")
end

-- Projecteurs, éteints (simples objets du décor : aucune lumière, aucun bruit).
local function buildLights()
    place(-2, -7, "lighting_outdoor_01_49")
    place(4, -6, "lighting_outdoor_01_49")
    place(0, 7, "lighting_outdoor_01_51")
end

-- Le brancard sous un drap, à côté de la tente médicale. Le visiteur n'est jamais montré.
local function buildStretcher()
    place(-5, 3, "location_community_medical_01_72") -- brancard (Mov_Gurney), face sud : _73 au nord, _72 au sud
    local gurney = place(-5, 2, "location_community_medical_01_73")
    if gurney then
        gurney:addItemToObjectSurface("Base.Sheet")
        B.items = B.items + 1
    end
end

-- Zombies en tenue autour de la scène : soldats (60 %), combinaisons de protection (25 %), scientifiques et médecins.
local OUTFITS = {
    { "ArmyCamoGreen", 60, 20 }, { "HazardSuit", 25, 40 }, { "MadScientist", 8, 40 }, { "Doctor", 7, 50 },
}

-- Tirée au hasard pour chaque zombie (un calcul fixe par numéro ne donnait jamais de scientifique).
local function outfitFor()
    local r = ZombRand(100)
    local acc = 0
    for _, o in ipairs(OUTFITS) do
        acc = acc + o[2]
        if r < acc then return o[1], o[3] end
    end
    return OUTFITS[1][1], OUTFITS[1][3]
end

local function spawnZombies(n)
    local made = 0
    local tries = 0
    while made < n and tries < n * 6 do
        tries = tries + 1
        local dx, dy = ZombRand(-13, 14), ZombRand(-13, 14)
        local sq = square(dx, dy)
        if sq and sq:isOutside() and sq:isFree(false) and math.abs(dx) + math.abs(dy) > 3 then
            local outfit, female = outfitFor()
            local list = addZombiesInOutfit(B.x + dx, B.y + dy, B.z, 1, outfit, female)
            if list and list:size() > 0 then made = made + list:size() end
        end
    end
    B.zombies = made
end

-- Pose toute la scène autour de (d.x, d.y, d.z).
function S.build(d)
    B = { cell = getCell(), x = d.x, y = d.y, z = d.z or 0, ready = {}, skipped = 0, placed = 0, items = 0,
          burnt = 0, wire = 0, tents = 0, crates = 0, lore = 0, zombies = 0 }
    S.last = B
    -- place nette : un disque de 11 cases autour de l'épave (les arbres abattus par le choc)
    for dx = -11, 11 do
        for dy = -11, 11 do
            if dx * dx + dy * dy <= 121 then readySquare(dx, dy) end
        end
    end
    buildCraterAndFurrow()
    buildTarp()
    buildCordon()
    buildTent(6, -8)                             -- tente des soldats (nord-est)
    local medical = buildTent(-8, 1)             -- tente médicale (ouest ; le brancard est juste à côté)
    buildTent(8, -1)                             -- tente de commandement (est ; la caisse K-7 est devant)
    addLore(medical[1], "tent")
    buildCrates(d)
    buildLights()
    buildStretcher()
    spawnZombies(Site.zombieCount())
    log(string.format("built at %d,%d: %d objects, %d items, %d zombies, %d squares skipped",
        B.x, B.y, B.placed, B.items, B.zombies, B.skipped))
end

-- Toutes les cases de la scène sont-elles chargées sur cette machine ?
function S.areaLoaded(d)
    local cell = getCell()
    if not cell then return false end
    local R = Site.R
    for dx = -R, R, 7 do
        for dy = -R, R, 7 do
            if not cell:getGridSquare(d.x + dx, d.y + dy, d.z or 0) then return false end
        end
    end
    return cell:getGridSquare(d.x + R, d.y + R, d.z or 0) ~= nil
end

-- La scène est-elle déjà dans le monde (objets marqués KV_site) ? Arrive si le jeu s'est arrêté brutalement : la
-- carte enregistrée contient la scène, mais le ModData global (enregistré en quittant, en dormant, ou par la
-- sauvegarde du serveur) dit encore « pas construit ». Retrouve aussi la caisse K-7. Retourne vrai si trouvée.
function S.findBuilt(d)
    local cell = getCell()
    local found = false
    for dx = -11, 11 do
        for dy = -11, 11 do
            local sq = cell:getGridSquare(d.x + dx, d.y + dy, d.z or 0)
            if sq then
                local objects = sq:getObjects()
                for i = 0, objects:size() - 1 do
                    local obj = objects:get(i)
                    if obj:hasModData() then
                        local md = obj:getModData()
                        if md.KV_K7 then
                            d.k7 = { x = d.x + dx, y = d.y + dy, z = d.z or 0 }
                            return true
                        end
                        if md.KV_site then found = true end
                    end
                end
            end
        end
    end
    return found
end

function S.tryBuild()
    if not Site.enabled() then return false end
    local d = S.choose()
    if d.spot == nil or d.built then return false end
    if not S.areaLoaded(d) then return false end
    if S.findBuilt(d) then
        d.built = true
        log("scene already in the world (saved map, global data not saved): not built again")
        return false
    end
    d.built = true
    d.builtAt = nowHours()
    local ok, err = pcall(S.build, d)
    if not ok then log("build error: " .. tostring(err)) end
    return true
end

---------------------------------------------------------------------------------------------------
-- 3. Le Rayon du Visiteur : un par compte (multijoueur), un par monde (solo).
local function accountKey(player)
    if isServer() then return "user:" .. tostring(player:getUsername()) end
    return "world"
end
S.accountKey = accountKey

local function findK7Container(d)
    if not d.k7 then return nil end
    local sq = getCell():getGridSquare(d.k7.x, d.k7.y, d.k7.z)
    if not sq then return nil end
    local objects = sq:getObjects()
    for i = 0, objects:size() - 1 do
        local obj = objects:get(i)
        local c = obj:getContainer()
        if c and c:getType() == Site.K7_TYPE then return c, sq end
    end
    return nil, sq
end

-- Un de ces rayons est-il au nom de ce compte (KV_owner, mis quand le serveur le crée) ?
local function ownedBy(guns, key)
    for i = 0, guns:size() - 1 do
        local gun = guns:get(i)
        if gun:hasModData() and gun:getModData().KV_owner == key then return true end
    end
    return false
end

-- Ce joueur a-t-il déjà son rayon, sans que la liste le dise (liste perdue dans un arrêt brutal) : il porte le
-- sien, ou la caisse contient le sien ? Le rayon d'un autre ne compte pas.
local function alreadyHasOne(player, key, container)
    local inv = player:getInventory()
    if inv and ownedBy(inv:getAllTypeRecurse(KV.RAY), key) then return true end
    if container and ownedBy(container:getAllTypeRecurse(KV.RAY), key) then return true end
    return false
end

-- Met un Rayon du Visiteur dans la caisse K-7 pour ce joueur (ou au sol si la caisse a disparu).
-- Retourne l'objet donné, ou nil s'il en a déjà reçu un.
function S.giveRay(player)
    local d = data()
    local key = accountKey(player)
    if d.given[key] then return nil end
    local container, sq = findK7Container(d)
    if not container and not sq then return nil end
    if alreadyHasOne(player, key, container) then
        d.given[key] = true
        log("visitor ray already there for " .. key .. ": none added")
        return nil
    end
    local gun = instanceItem(KV.RAY)
    if not gun then return nil end
    Ray.prepareNew(gun, nowHours())
    gun:getModData().KV_owner = key
    if container then
        container:AddItem(gun)
        sendAddItemToContainer(container, gun)
    else
        sq:AddWorldInventoryItem(gun, 0.5, 0.5, 0)
    end
    d.given[key] = true
    d.givenCount = (d.givenCount or 0) + 1
    log("visitor ray for " .. key)
    return gun
end

function S.checkK7()
    local d = data()
    if not d.built or not d.k7 then return end
    for _, p in ipairs(players()) do
        if math.floor(p:getZ()) == d.k7.z then
            local dx, dy = p:getX() - (d.k7.x + 0.5), p:getY() - (d.k7.y + 0.5)
            if dx * dx + dy * dy <= 9 then S.giveRay(p) end
        end
    end
end

---------------------------------------------------------------------------------------------------
-- 4. Les Rayon du Visiteur des joueurs : charges, état, charges sorties par erreur.
function S.serviceRay(player, now)
    local inv = player:getInventory()
    local guns = inv:getAllTypeRecurse(KV.RAY)
    -- une charge sortie en objet (ne devrait pas arriver) retourne dans un rayon
    local stray = inv:getAllTypeRecurse(KV.RAY_CHARGE)
    for i = 0, stray:size() - 1 do
        local charge = stray:get(i)
        local from = charge:getContainer()
        for j = 0, guns:size() - 1 do
            local gun = guns:get(j)
            if gun:getCurrentAmmoCount() < gun:getMaxAmmo() then
                gun:setCurrentAmmoCount(gun:getCurrentAmmoCount() + 1)
                syncHandWeaponFields(player, gun)
                break
            end
        end
        if from then
            from:DoRemoveItem(charge)
            sendRemoveItemFromContainer(from, charge)
        end
    end
    for j = 0, guns:size() - 1 do
        local gun = guns:get(j)
        if Ray.recharge(gun, now) then syncHandWeaponFields(player, gun) end
        if Ray.repair(gun) then syncItemFields(player, gun) end
    end
end

function S.serviceAll()
    local now = nowHours()
    for _, p in ipairs(players()) do
        S.serviceRay(p, now)
    end
end

function S.everyMinute()
    S.tryBuild()
    S.checkK7()
    S.serviceAll()
end

---------------------------------------------------------------------------------------------------
-- Commandes des joueurs (multijoueur).
-- « siteReveal » : le joueur vient de lire le rapport de la Zone Juliette (KV_LoreClient.lua) ; il le tient encore dans
-- son inventaire. Sans le rapport, pas de réponse (un client modifié ne peut pas demander l'endroit).
S.REPORT = "KnoxVisitor.JulietReport"

function S.onClientCommand(module, command, player, args)
    if module ~= Site.MODULE then return end
    if command == "siteReveal" then
        local inv = player and player:getInventory()
        if inv and inv:containsTypeRecurse(S.REPORT) then
            S.sendReveal(player)
        else
            log("siteReveal refused (no report) for " .. tostring(player and player:getUsername()))
        end
    end
end

Events.OnInitGlobalModData.Add(function() S.choose() end)
Events.EveryOneMinute.Add(S.everyMinute)
Events.OnClientCommand.Add(S.onClientCommand)
