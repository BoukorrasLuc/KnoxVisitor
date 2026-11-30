-- Knox Visitor : le plan du site du crash, case par case (fichier partagé, sans aucun appel au jeu).
--
-- KnoxVisitor.Site.Plan.build(endroit, taille, zombies, options) rend tout ce que le serveur doit faire, case par case,
-- pour un endroit (A à I), une taille (S, M, L) et un nombre de zombies. Le serveur l'applique au fil du chargement des
-- cases (server/KnoxVisitor/KV_SiteServer.lua). Le plan ne dépend que de ces paramètres : il est le même à chaque
-- partie et sur chaque machine (pas de ZombRand ici, seulement KnoxVisitor.hash).
--
-- 1. Le plan de la taille (KV_SiteLayouts.lua, repère local, entrée au sud) tourne pour que l'entrée regarde la piste
--    (KV_SiteRoutes.lua : côté S -> (u, v) ; N -> (-u, -v) ; E -> (v, -u) ; W -> (-v, u)), puis se pose au centre.
-- 2. Toute l'emprise (le carré de la taille, cordon compris) est nettoyée : arbres, buissons, herbes hautes, rochers
--    (en 0.3.0 seul un disque l'était, et un arbre restait dans le cordon). Les bas-côtés de la piste aussi.
-- 3. Les sols : le sol de la case change de sprite et reçoit des fondus accrochés (pas d'objet posé dessus), comme la
--    carte du jeu et la commande vanilla shovelGround (media/lua/server/ClientCommands.lua, Commands.object.shovelGround).
--    Le cratère et le sillon sont des zones pleines (cases paires et impaires) : plus de damier (étude technique § 4).
--      ash    : terre + les quatre moitiés de brûlé doux floors_burnt_01_24 à _27 (la case est couverte, bords flous) ;
--      scorch : terre + brûlé vers les cases de cendre (moitiés 24 E+S, 25 N+W, 26 S+W, 27 E+N, bandes 16 N, 17 W,
--               18 E, 19 S : propriétés FloorAttachment des tuiles) + une tache de suie une fois sur deux ;
--      fringe : l'herbe garde son sol ; bandes de brûlé vers le brûlé, tache de suie une fois sur trois ;
--      berm, road : terre blends_natural_01_64/69/70/71 ; helipad : gravier blends_street_01_48/53/54/55 ;
--      bords : sur une case de terre, la bande d'herbe du côté de l'herbe (bloc d'herbe du sol d'origine : +8 N,
--      +9 W, +10 E, +11 S), comme les chemins de la carte.
--    Seul un sol naturel (blends_natural_01_*) change : la chaussée de la route existante, un plancher ou une dalle
--    posés par un joueur restent tels quels.
-- 4. Les objets : tentes, caisses, sacs de sable, projecteurs... en tuiles du jeu. Les tuiles orientées changent avec
--    le plan : tente 2 x 4 (camping_04_96 à _103, conteneur sur _100) ou 4 x 2 (camping_04_112 à _119, conteneur sur
--    _119), placées selon leur SpriteGridPos (media/tile_definitions) ; projecteurs, groupe, évier : une tuile par
--    direction ; barbelés : fencing_01_21 sur le bord nord d'une case, fencing_01_20 sur le bord ouest (le bord tourne
--    avec le plan).
-- 5. Les cases réservées : la soucoupe, les véhicules, les cases possibles de la caisse K-7. Rien d'autre n'y est posé.
--    La soucoupe vient du lot « soucoupe » (server/KnoxVisitor/KV_Saucer.lua) : trois groupes, A (grande moitié),
--    B (moitié relevée) et D (débris). La scène est centrée sur le centre du cratère et tourne avec le site
--    (KnoxVisitor.Saucer.pairOffset : case centre de chaque groupe ; footprint : ses cases ; sens des aiguilles vu de
--    dessus). Chaque case de soucoupe garde son morceau à poser (op.saucer) : le serveur le pose avec
--    KnoxVisitor.Saucer.placeOne quand il construit la case, bloc par bloc comme le reste. Les groupes posés au cratère
--    sont dans options.saucerGroups (A, B et D par défaut ; la moitié B ira peut-être sur la remorque de la mini base).
--    Sans le lot « soucoupe » : les abris en bâche de la 0.3.0 au centre, et les débris du plan.
-- 6. Les zombies : beaucoup, surtout des soldats (le butin doit se mériter). Par défaut S 40, M 80, L 120 (option
--    jusqu'à 300). Parts : armée 60 % (soldats en casque et gilet pare-balles : tenue KV_ArmyCombat de
--    media/clothing/clothing.xml ; officiers en uniforme de service), combinaisons 25 % autour de la soucoupe,
--    scientifiques 7 %, soignants 5 %, cuisiniers et mécaniciens 3 % (s'il y a leurs zones). Chaque zombie a sa case
--    dans sa zone : il naît quand sa case est construite, bloc par bloc comme les objets.
--
-- Forme du plan rendu :
--   plan.squares[« x,y »] = { x, y, clear = vrai, floor = { base, overlays = {...}, grass = { côtés }, kind },
--     objs = { { sprite, fill, surface, k7 } }, items = { type complet }, zombies = { { tenue, femmes % } },
--     saucer = { { groupe, x centre, y centre, rotation } }, reserved = "saucer" | "vehicle" | "k7" }
--   plan.blocks[« bx,by »] = { clés des cases } (blocs de 8 x 8 cases du monde, ceux du chargement du jeu)
--   plan.units = { { id, kind = "k7" | "vehicle", keys = {...}, ... } } : ce qui prend plusieurs cases ;
--     le serveur le pose quand toutes ses cases sont chargées et construites.
--   plan.bbox = { x0, y0, x1, y1 } ; plan.x, plan.y (centre), plan.side, plan.size, plan.spot, plan.zombieTotal.
-- Crochet pour la « mini base » de l'armée (lot à venir) : options.annex(plan, outils) est appelé avant l'index des
-- blocs ; il peut ajouter des cases (outils.at(x, y)) et des unités (table.insert(plan.units, ...)).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Site = KV.Site or {}
local Site = KV.Site
local P = {}
Site.Plan = P

local function hash(a, b, salt)
    if KV.hash then return KV.hash(a, b, salt) end
    local h = ((a or 0) * 73856093 + (b or 0) * 19349663 + (salt or 0) * 83492791) % 1000003
    if h < 0 then h = h + 1000003 end
    return h
end

P.BLOCK = 8
P.DIRT = { "blends_natural_01_64", "blends_natural_01_69", "blends_natural_01_70", "blends_natural_01_71" }
P.GRAVEL = { "blends_street_01_48", "blends_street_01_53", "blends_street_01_54", "blends_street_01_55" }
P.BURNT_FULL = { "floors_burnt_01_24", "floors_burnt_01_25", "floors_burnt_01_26", "floors_burnt_01_27" }
P.BURNT_BAND = { N = "floors_burnt_01_16", W = "floors_burnt_01_17", E = "floors_burnt_01_18", S = "floors_burnt_01_19" }
P.BURNT_HALF = { { "N", "W", "floors_burnt_01_25" }, { "E", "S", "floors_burnt_01_24" },
                 { "S", "W", "floors_burnt_01_26" }, { "E", "N", "floors_burnt_01_27" } }
P.GRIME = { "overlay_grime_floor_01_12", "overlay_grime_floor_01_13", "overlay_grime_floor_01_14",
            "overlay_grime_floor_01_15", "overlay_grime_floor_01_16", "overlay_grime_floor_01_17",
            "overlay_grime_floor_01_18", "overlay_grime_floor_01_19", "overlay_grime_floor_01_21",
            "overlay_grime_floor_01_22", "overlay_grime_floor_01_23" }
P.GRASS_BAND = { N = 8, W = 9, E = 10, S = 11 }   -- + début du bloc d'herbe (16, 32 ou 48) : bande d'herbe de ce côté
P.WIRE = { N = "fencing_01_21", W = "fencing_01_20" }
P.SIDES = { "N", "W", "E", "S" }
local DIR = { N = { 0, -1 }, S = { 0, 1 }, E = { 1, 0 }, W = { -1, 0 } }
P.SIDE_ANGLE = { S = 0, W = 90, N = 180, E = 270 }

-- Zombies : tenue du plan d'origine -> catégorie, tenue posée, femmes (%).
P.ZOMBIE = {
    ArmyCamoGreen = { cat = "army", outfit = "KV_ArmyCombat", female = 15 },
    ArmyServiceUniform = { cat = "army", outfit = "ArmyServiceUniform", female = 20 },
    HazardSuit = { cat = "hazmat", outfit = "HazardSuit", female = 40 },
    MadScientist = { cat = "science", outfit = "MadScientist", female = 40 },
    Doctor = { cat = "medic", outfit = "Doctor", female = 50 },
    Nurse = { cat = "medic", outfit = "Nurse", female = 80 },
    Cook_Generic = { cat = "staff", outfit = "Cook_Generic", female = 40 },
    Mechanic = { cat = "staff", outfit = "Mechanic", female = 0 },   -- tenue d'homme seulement (clothing.xml)
}
P.SHARES = { army = 0.60, hazmat = 0.25, science = 0.07, medic = 0.05, staff = 0.03 }
P.CAT_ORDER = { "army", "hazmat", "science", "medic", "staff" }
P.DEFAULT_ZOMBIES = { S = 40, M = 80, L = 120 }

-- La soucoupe cassée : groupes posés au cratère par défaut (lot « soucoupe » : A, B, D).
P.SAUCER_GROUPS = { "A", "B", "D" }
-- Sans le lot « soucoupe » : les abris en bâche de la 0.3.0 au milieu du cratère (deux abris de 2 x 2 cases).
P.FALLBACK_SHELTERS = { { -2, -1, "camping_03_14" }, { -1, -1, "camping_03_15" }, { -2, 0, "camping_03_8" },
                        { -1, 0, "camping_03_9" }, { 0, -1, "camping_03_14" }, { 1, -1, "camping_03_15" },
                        { 0, 0, "camping_03_8" }, { 1, 0, "camping_03_9" } }

---------------------------------------------------------------------------------------------------
-- Rotation du plan.
function P.rot(side, u, v)
    if side == "N" then return -u, -v end
    if side == "E" then return v, -u end
    if side == "W" then return -v, u end
    return u, v
end

function P.rotDir(side, facing)
    local d = DIR[facing]
    if not d then return facing end
    local x, y = P.rot(side, d[1], d[2])
    for k, v in pairs(DIR) do
        if v[1] == x and v[2] == y then return k end
    end
    return facing
end

-- Rectangle (u, v) de w x h cases -> décalage du coin nord-ouest et taille, après rotation.
function P.rotRect(side, u, v, w, h)
    local x1, y1 = P.rot(side, u, v)
    local x2, y2 = P.rot(side, u + w - 1, v + h - 1)
    return math.min(x1, x2), math.min(y1, y2), math.abs(x2 - x1) + 1, math.abs(y2 - y1) + 1
end

-- Un bord de case (N = bord nord, W = bord ouest) après rotation : la case qui le porte et son côté (N ou W).
-- Calcul en coordonnées doublées (milieu du bord), pour rester en nombres entiers.
function P.rotEdge(side, u, v, edge)
    local X, Y
    if edge == "N" then X, Y = 2 * u, 2 * v - 1 else X, Y = 2 * u - 1, 2 * v end
    local RX, RY = P.rot(side, X, Y)
    if RY % 2 ~= 0 then
        return math.floor(RX / 2), math.floor((RY + 1) / 2), "N"
    end
    return math.floor((RX + 1) / 2), math.floor(RY / 2), "W"
end

---------------------------------------------------------------------------------------------------
-- Les objets du plan : tuiles selon l'orientation (vérifiées dans media/tile_definitions 42.22.2 :
-- SpriteGridPos, Facing, container).
local function tent(nsBase, nsList, weBase, weList, nsContainer, weContainer)
    return { ns = nsList, we = weList, nsContainer = nsContainer, weContainer = weContainer, nsBase = nsBase, weBase = weBase }
end
-- { dx, dy, n } : tuile camping_04_<n> posée à (dx, dy) du coin nord-ouest.
P.TENTS = {
    tent_green = tent(96, { { 0, 3, 96 }, { 0, 2, 97 }, { 0, 1, 98 }, { 0, 0, 99 }, { 1, 3, 100 }, { 1, 2, 101 }, { 1, 1, 102 }, { 1, 0, 103 } },
                      112, { { 0, 0, 112 }, { 1, 0, 113 }, { 2, 0, 114 }, { 3, 0, 115 }, { 0, 1, 116 }, { 1, 1, 117 }, { 2, 1, 118 }, { 3, 1, 119 } },
                      100, 119),
    tent_yellow = tent(0, { { 0, 3, 0 }, { 0, 2, 1 }, { 0, 1, 2 }, { 0, 0, 3 }, { 1, 3, 4 }, { 1, 2, 5 }, { 1, 1, 6 }, { 1, 0, 7 } },
                       16, { { 0, 0, 16 }, { 1, 0, 17 }, { 2, 0, 18 }, { 3, 0, 19 }, { 0, 1, 20 }, { 1, 1, 21 }, { 2, 1, 22 }, { 3, 1, 23 } },
                       4, 23),
}
local FACING4 = function(prefix, e, s, w, n)
    return { E = prefix .. e, S = prefix .. s, W = prefix .. w, N = prefix .. n }
end
P.FACED = {
    flood = FACING4("lighting_outdoor_01_", 48, 49, 50, 51),
    generator = FACING4("appliances_misc_01_", 4, 5, 6, 7),
    sink = FACING4("fixtures_sinks_01_", 4, 5, 6, 7),
    sandbag = FACING4("carpentry_02_", 14, 15, 12, 13),       -- 12 W, 13 N, 14 E, 15 S
}
P.CRATES = { "location_military_generic_01_0", "location_military_generic_01_1" }
P.K7_SPRITE = "location_military_generic_01_0"

---------------------------------------------------------------------------------------------------
-- Répartition « au plus fort reste » : n en parts proportionnelles aux poids, somme exacte.
local function apportion(n, weights)
    local total = 0
    for _, w in ipairs(weights) do total = total + w end
    local out, rem, used = {}, {}, 0
    for i, w in ipairs(weights) do
        local exact = (total > 0) and (n * w / total) or 0
        out[i] = math.floor(exact)
        rem[i] = { i = i, r = exact - out[i] }
        used = used + out[i]
    end
    table.sort(rem, function(a, b) if a.r == b.r then return a.i < b.i end return a.r > b.r end)
    local k = 1
    while used < n and #rem > 0 do
        out[rem[k].i] = out[rem[k].i] + 1
        used = used + 1
        k = k % #rem + 1
    end
    return out
end
P.apportion = apportion

---------------------------------------------------------------------------------------------------
-- Le plan.
function P.build(spotId, size, zombieTotal, options)
    options = options or {}
    local layout = Site.LAYOUTS and Site.LAYOUTS[size]
    local routes = Site.ROUTES and Site.ROUTES[spotId]
    local route = routes and routes[size]
    if not layout or not route then return nil end
    local cx, cy, side = route.x, route.y, route.side
    local half = layout.half
    local plan = { spot = spotId, size = size, x = cx, y = cy, z = 0, side = side, squares = {}, blocks = {}, units = {},
                   zombieTotal = zombieTotal or 0, half = half }
    local squares = plan.squares

    local function key(x, y) return x .. "," .. y end
    local function at(x, y)
        local k = key(x, y)
        local op = squares[k]
        if not op then
            op = { x = x, y = y }
            squares[k] = op
        end
        return op
    end
    local function world(u, v)
        local dx, dy = P.rot(side, u, v)
        return cx + dx, cy + dy
    end
    plan.at, plan.key, plan.world = at, key, world

    -- 2. l'emprise entière est nettoyée
    for u = -half, half do
        for v = -half, half do
            local x, y = world(u, v)
            at(x, y).clear = true
        end
    end

    -- 3. les sols du plan (classe par case, coordonnées du monde)
    local RANK = { ash = 7, scorch = 6, berm = 5, road = 4, helipad = 3, fringe = 2, roadedge = 1 }
    local class = {}
    local function setClass(x, y, kind)
        local k = key(x, y)
        if class[k] == nil or RANK[kind] > RANK[class[k]] then class[k] = kind end
        at(x, y).clear = true
    end
    for kind, list in pairs(layout.floor) do
        for i = 1, #list - 1, 2 do
            local x, y = world(list[i], list[i + 1])
            setClass(x, y, kind)
        end
    end
    -- la piste jusqu'à la route existante : 3 cases de large, bas-côtés nettoyés sur 5
    local road = route.road or {}
    for i = 1, #road - 1 do
        local ax, ay, bx, by = road[i][1], road[i][2], road[i + 1][1], road[i + 1][2]
        local sx = (bx > ax and 1) or (bx < ax and -1) or 0
        local sy = (by > ay and 1) or (by < ay and -1) or 0
        local steps = math.max(math.abs(bx - ax), math.abs(by - ay))
        for s = 0, steps do
            local px, py = ax + sx * s, ay + sy * s
            for ox = -2, 2 do
                for oy = -2, 2 do
                    local onRoad
                    if sx ~= 0 and sy ~= 0 then
                        onRoad = math.abs(ox) + math.abs(oy) <= 1           -- diagonale : losange, pas de damier
                    elseif sx ~= 0 then
                        onRoad = ox == 0 and math.abs(oy) <= 1
                    else
                        onRoad = oy == 0 and math.abs(ox) <= 1
                    end
                    local nearRoad = (sx ~= 0 and sy ~= 0) or (sx ~= 0 and ox == 0) or (sy ~= 0 and oy == 0) or (sx == 0 and sy == 0)
                    if onRoad then setClass(px + ox, py + oy, "road")
                    elseif nearRoad then at(px + ox, py + oy).clear = true end
                end
            end
        end
    end

    -- 4. les sols : sprite et fondus de chaque case
    local DIRTLIKE = { ash = true, scorch = true, berm = true, road = true, helipad = true }
    local function nclass(x, y, s)
        local d = DIR[s]
        return class[key(x + d[1], y + d[2])]
    end
    for k, kind in pairs(class) do
        local op = squares[k]
        local x, y = op.x, op.y
        local h = hash(x, y, 11)
        local f = { kind = kind, overlays = {}, grass = {} }
        local burntSides, grassSides = {}, {}
        for _, s in ipairs(P.SIDES) do
            local c = nclass(x, y, s)
            if c == "ash" or (kind == "fringe" and c == "scorch") then burntSides[s] = true end
            if not DIRTLIKE[c] then grassSides[s] = true end
        end
        local function burntEdges()
            local left = {}
            for s in pairs(burntSides) do left[s] = true end
            for _, hf in ipairs(P.BURNT_HALF) do
                if left[hf[1]] and left[hf[2]] then
                    table.insert(f.overlays, hf[3])
                    left[hf[1]], left[hf[2]] = nil, nil
                end
            end
            for _, s in ipairs(P.SIDES) do
                if left[s] then table.insert(f.overlays, P.BURNT_BAND[s]) end
            end
        end
        if kind == "ash" then
            f.base = P.DIRT[h % 4 + 1]
            for _, o in ipairs(P.BURNT_FULL) do table.insert(f.overlays, o) end
        elseif kind == "scorch" then
            f.base = P.DIRT[h % 4 + 1]
            burntEdges()
            if h % 2 == 0 then table.insert(f.overlays, P.GRIME[h % #P.GRIME + 1]) end
        elseif kind == "fringe" then
            burntEdges()
            if h % 3 == 0 then table.insert(f.overlays, P.GRIME[h % #P.GRIME + 1]) end
        elseif kind == "berm" or kind == "road" then
            f.base = P.DIRT[h % 4 + 1]
        elseif kind == "helipad" then
            f.base = P.GRAVEL[h % 4 + 1]
        end
        if f.base and kind ~= "helipad" then
            for _, s in ipairs(P.SIDES) do
                if grassSides[s] then table.insert(f.grass, s) end
            end
        end
        if f.base or #f.overlays > 0 then op.floor = f end
    end

    -- 5. cases réservées : soucoupe, véhicules, puis caisse K-7 (cases libres d'objets du plan)
    local occupied = {}
    local function reserve(x, y, what)
        local op = at(x, y)
        op.clear = true
        op.reserved = op.reserved or what
        occupied[key(x, y)] = true
    end
    local saucer = options.saucer
    if saucer and type(saucer.footprint) == "function" and type(saucer.placeOne) == "function"
        and type(saucer.pairOffset) == "function" then
        plan.saucer = "model"
        local rot = P.SIDE_ANGLE[side]
        plan.saucerRot = rot
        for _, g in ipairs(options.saucerGroups or P.SAUCER_GROUPS) do
            local okO, ox, oy = pcall(saucer.pairOffset, g, rot)
            local okF, fp = pcall(saucer.footprint, g, rot)
            if okO and okF and ox and oy and type(fp) == "table" then
                local gx, gy = cx + ox, cy + oy
                for _, d in ipairs(fp) do
                    local x, y = gx + (d[1] or d.dx or 0), gy + (d[2] or d.dy or 0)
                    reserve(x, y, "saucer")
                    local op = at(x, y)
                    op.saucer = op.saucer or {}
                    table.insert(op.saucer, { g, gx, gy, rot })
                end
            end
        end
    else
        plan.saucer = "fallback"
        for _, s in ipairs(P.FALLBACK_SHELTERS) do
            local x, y = world(s[1], s[2])
            reserve(x, y, "saucer")
            local op = at(x, y)
            op.objs = op.objs or {}
            table.insert(op.objs, { sprite = s[3] })
        end
    end
    local vehicleN = 0
    for _, o in ipairs(layout.objects) do
        if o.kind == "truck" or o.kind == "truck_burnt" then
            vehicleN = vehicleN + 1
            local dx, dy, w, h = P.rotRect(side, o.u, o.v, o.w, o.h)
            local unit = { id = "vehicle" .. vehicleN, kind = "vehicle", script = o.script, dir = P.rotDir(side, o.facing),
                           x = cx + dx + math.floor((w - 1) / 2), y = cy + dy + math.floor((h - 1) / 2), z = 0, keys = {} }
            for ix = 0, w - 1 do
                for iy = 0, h - 1 do
                    reserve(cx + dx + ix, cy + dy + iy, "vehicle")
                    table.insert(unit.keys, key(cx + dx + ix, cy + dy + iy))
                end
            end
            table.insert(plan.units, unit)
        end
    end
    -- cases que les objets du plan vont prendre (pour placer les cases possibles de la K-7 à côté)
    local planned = {}
    for _, o in ipairs(layout.objects) do
        if o.kind ~= "truck" and o.kind ~= "truck_burnt" and o.kind ~= "saucer" and o.kind ~= "k7" then
            local dx, dy, w, h = P.rotRect(side, o.u, o.v, o.w, o.h)
            for ix = 0, w - 1 do for iy = 0, h - 1 do planned[key(cx + dx + ix, cy + dy + iy)] = true end end
        end
    end
    for _, o in ipairs(layout.objects) do
        if o.kind == "k7" then
            local kx, ky = world(o.u, o.v)
            local unit = { id = "k7", kind = "k7", keys = {} }
            local order = { { 0, 0 }, { 1, 0 }, { 0, 1 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }
            for _, d in ipairs(order) do
                local x, y = kx + d[1], ky + d[2]
                local k = key(x, y)
                if not occupied[k] and not planned[k] and squares[k] and squares[k].clear then
                    reserve(x, y, "k7")
                    table.insert(unit.keys, k)
                end
            end
            table.insert(plan.units, unit)
        end
    end

    -- 6. les objets
    local crateN = 0
    local function put(x, y, obj)
        local op = at(x, y)
        op.objs = op.objs or {}
        table.insert(op.objs, obj)
    end
    local function free(x, y) return not occupied[key(x, y)] end
    for oi, o in ipairs(layout.objects) do
        local dx, dy, w, h = P.rotRect(side, o.u, o.v, o.w, o.h)
        local x0, y0 = cx + dx, cy + dy
        local tiles = {}   -- { x, y, obj }
        local kind = o.kind
        if P.TENTS[kind] then
            local t = P.TENTS[kind]
            local we = w > h
            for _, g in ipairs(we and t.we or t.ns) do
                local obj = { sprite = "camping_04_" .. g[3] }
                if g[3] == (we and t.weContainer or t.nsContainer) then
                    obj.fill = (o.role == "medical") and "tent_medical" or "empty"
                end
                table.insert(tiles, { x0 + g[1], y0 + g[2], obj })
            end
        elseif kind == "stretcher" then
            if w > h then
                tiles = { { x0, y0, { sprite = "location_community_medical_01_74", surface = "Base.Sheet" } },
                          { x0 + 1, y0, { sprite = "location_community_medical_01_75" } } }
            else
                tiles = { { x0, y0, { sprite = "location_community_medical_01_73", surface = "Base.Sheet" } },
                          { x0, y0 + 1, { sprite = "location_community_medical_01_72" } } }
            end
        elseif kind == "table" then
            if w > h then
                tiles = { { x0, y0, { sprite = "furniture_tables_high_02_16" } }, { x0 + 1, y0, { sprite = "furniture_tables_high_02_17" } },
                          { x0 + 2, y0, { sprite = "furniture_tables_high_02_18" } } }
            else
                tiles = { { x0, y0, { sprite = "furniture_tables_high_02_21" } }, { x0, y0 + 1, { sprite = "furniture_tables_high_02_20" } },
                          { x0, y0 + 2, { sprite = "furniture_tables_high_02_19" } } }
            end
        elseif kind == "picnic" then
            tiles = { { x0, y0, { sprite = "location_restaurant_generic_01_1" } }, { x0, y0 + 1, { sprite = "location_restaurant_generic_01_0" } },
                      { x0 + 1, y0, { sprite = "location_restaurant_generic_01_3" } }, { x0 + 1, y0 + 1, { sprite = "location_restaurant_generic_01_2" } } }
        elseif kind == "counter" then
            local n = 16
            for ix = 0, w - 1 do
                for iy = 0, h - 1 do
                    table.insert(tiles, { x0 + ix, y0 + iy, { sprite = "location_restaurant_generic_01_" .. n, fill = "empty" } })
                    n = n + 1
                end
            end
        elseif kind == "barrier" then
            local spr = (w > h) and "street_decoration_01_28" or "street_decoration_01_29"
            for ix = 0, w - 1 do for iy = 0, h - 1 do table.insert(tiles, { x0 + ix, y0 + iy, { sprite = spr } }) end end
        elseif P.FACED[kind] then
            local f = P.rotDir(side, (o.facing ~= "" and o.facing) or "S")
            table.insert(tiles, { x0, y0, { sprite = P.FACED[kind][f] } })
        elseif kind == "toilet" then
            local f = P.rotDir(side, (o.facing ~= "" and o.facing) or "S")
            table.insert(tiles, { x0, y0, { sprite = (f == "E" or f == "W") and "fixtures_bathroom_02_5" or "fixtures_bathroom_02_4" } })
        elseif kind == "crate" then
            crateN = crateN + 1
            table.insert(tiles, { x0, y0, { sprite = P.CRATES[hash(x0, y0, 5) % 2 + 1], fill = "crate" .. ((crateN - 1) % 3 + 1) } })
        elseif kind == "barrel" then
            table.insert(tiles, { x0, y0, { sprite = (hash(x0, y0, 6) % 2 == 0) and "location_military_generic_01_6" or "location_military_generic_01_14" } })
        elseif kind == "fuel" then
            table.insert(tiles, { x0, y0, { sprite = o.propane and "industry_03_105" or "location_military_generic_01_14" } })
        elseif kind == "cone" then
            table.insert(tiles, { x0, y0, { sprite = (hash(x0, y0, 7) % 2 == 0) and "street_decoration_01_26" or "street_decoration_01_27" } })
        elseif kind == "sign" then
            table.insert(tiles, { x0, y0, { sprite = "location_military_generic_01_18" } })
        elseif kind == "radio" then
            table.insert(tiles, { x0, y0, { sprite = "appliances_com_01_10" } })
        elseif kind == "ashpile" then
            table.insert(tiles, { x0, y0, { sprite = (hash(x0, y0, 8) % 2 == 0) and "floors_burnt_01_1" or "floors_burnt_01_2" } })
        end
        -- un objet de plusieurs cases n'est posé que si toutes ses cases sont libres
        local ok = #tiles > 0
        for _, t in ipairs(tiles) do
            if not free(t[1], t[2]) then ok = false end
        end
        if ok then
            for _, t in ipairs(tiles) do
                put(t[1], t[2], t[3])
                occupied[key(t[1], t[2])] = true
            end
        end
    end

    -- 7. les barbelés (sur un bord de case : ils ne gênent pas les objets de la case)
    for _, wdef in ipairs(layout.wires) do
        local wx, wy, e = P.rotEdge(side, wdef[1], wdef[2], wdef[3])
        local x, y = cx + wx, cy + wy
        if not (squares[key(x, y)] and squares[key(x, y)].reserved == "vehicle") then
            put(x, y, { sprite = P.WIRE[e] })
        end
    end

    -- 8. les objets au sol : bûches du sillon, débris de l'épave
    local METAL = { "Base.SheetMetal", "Base.SmallSheetMetal", "Base.ScrapMetal", "Base.ElectronicsScrap", "Base.Wire" }
    for _, it in ipairs(layout.items) do
        local x, y = world(it[2], it[3])
        local op = at(x, y)
        op.items = op.items or {}
        if it[1] == "log" then table.insert(op.items, "Base.Log")
        else table.insert(op.items, METAL[hash(x, y, 9) % #METAL + 1]) end
    end

    -- 9. les zombies : catégories, zones, puis une case par zombie
    local present, zonesByCat = {}, {}
    for zi, z in ipairs(layout.zones) do
        local info = P.ZOMBIE[z[1]]
        if info then
            present[info.cat] = true
            zonesByCat[info.cat] = zonesByCat[info.cat] or {}
            table.insert(zonesByCat[info.cat], { index = zi, def = z, info = info })
        end
    end
    local cats, weights = {}, {}
    for _, c in ipairs(P.CAT_ORDER) do
        if present[c] then table.insert(cats, c); table.insert(weights, P.SHARES[c]) end
    end
    local perCat = apportion(plan.zombieTotal, weights)
    plan.zombieByCat = {}
    local spawned = 0
    for ci, c in ipairs(cats) do
        local zl = zonesByCat[c]
        local zw = {}
        for _, z in ipairs(zl) do table.insert(zw, z.def[6]) end
        local perZone = apportion(perCat[ci], zw)
        plan.zombieByCat[c] = perCat[ci]
        for zj, z in ipairs(zl) do
            local n = perZone[zj]
            if n > 0 then
                local dx, dy, w, h = P.rotRect(side, z.def[2], z.def[3], z.def[4] - z.def[2] + 1, z.def[5] - z.def[3] + 1)
                local cand = {}
                for iy = 0, h - 1 do
                    for ix = 0, w - 1 do
                        local k = key(cx + dx + ix, cy + dy + iy)
                        local op = squares[k]
                        if op and op.clear and not op.reserved and not op.objs then table.insert(cand, op) end
                    end
                end
                if #cand > 0 then
                    for i = 1, n do
                        local op = cand[hash(i, z.index, 13) % #cand + 1]
                        op.zombies = op.zombies or {}
                        table.insert(op.zombies, { z.info.outfit, z.info.female })
                        spawned = spawned + 1
                    end
                end
            end
        end
    end
    plan.zombiePlaced = spawned

    -- 10. crochet de la mini base (lot à venir)
    if type(options.annex) == "function" then
        pcall(options.annex, plan, { at = at, key = key, world = world, reserve = reserve })
    end

    -- 11. index des blocs de 8 x 8 et rectangle englobant
    local bb = { x0 = math.huge, y0 = math.huge, x1 = -math.huge, y1 = -math.huge }
    local n = 0
    for k, op in pairs(squares) do
        n = n + 1
        local bk = math.floor(op.x / P.BLOCK) .. "," .. math.floor(op.y / P.BLOCK)
        plan.blocks[bk] = plan.blocks[bk] or {}
        table.insert(plan.blocks[bk], k)
        if op.x < bb.x0 then bb.x0 = op.x end
        if op.y < bb.y0 then bb.y0 = op.y end
        if op.x > bb.x1 then bb.x1 = op.x end
        if op.y > bb.y1 then bb.y1 = op.y end
    end
    for _, list in pairs(plan.blocks) do table.sort(list) end
    plan.bbox = bb
    plan.count = n
    return plan
end
