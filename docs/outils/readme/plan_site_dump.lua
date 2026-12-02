-- Knox Visitor, images du README : lance le VRAI constructeur du plan du site (KV_SitePlan.lua, P.build) hors jeu,
-- avec la soucoupe et le camion du lot « soucoupe » (KV_Saucer.lua, KV_Props.lua), pour une taille S, M ou L, entrée
-- au sud et centre en (0, 0) : les cases du plan sont alors en coordonnées locales (u vers l'est, v vers le sud).
-- Écrit un JSON simple sur la sortie standard (lu par images_readme.py plans).
--   lua plan_site_dump.lua <dossier media du mod> <S|M|L> <zombies du site> [poste: 0|1] [zombies du poste]
-- Seules quelques fonctions du jeu sont simulées (isClient, isServer, Events) : rien n'est posé, on lit le plan.

local MEDIA, SIZE, ZOMB, POST = arg[1], arg[2], tonumber(arg[3] or "0"), arg[4] == "1"

local NOOP = setmetatable({}, { __index = function() return { Add = function() end, Remove = function() end } end })
Events = NOOP
function isClient() return false end
function isServer() return false end
function getDebug() return false end
SandboxVars = { KnoxVisitor = {} }
math.atan2 = math.atan2 or function(y, x) return math.atan(y, x) end   -- Kahlua l'a ; Lua 5.4+ : math.atan(y, x)

local loaded = {}
local function load(rel)
    if loaded[rel] then return end
    loaded[rel] = true
    local f = assert(loadfile(MEDIA .. "/lua/" .. rel))
    f()
end
function require(name)
    for _, d in ipairs({ "shared/", "server/", "client/" }) do
        local p = MEDIA .. "/lua/" .. d .. name .. ".lua"
        local fh = io.open(p, "r")
        if fh then fh:close(); return load(d .. name .. ".lua") end
    end
end

load("shared/KnoxVisitor/KV_Core.lua")
load("shared/KnoxVisitor/KV_Site.lua")
load("shared/KnoxVisitor/KV_SiteLayouts.lua")
load("shared/KnoxVisitor/KV_SitePost.lua")
load("shared/KnoxVisitor/KV_SiteRoutes.lua")
load("shared/KnoxVisitor/KV_SitePlan.lua")
load("shared/KnoxVisitor/KV_SiteBuildings.lua")   -- 0.1.3 : la guérite et le mirador
load("server/KnoxVisitor/KV_SaucerData.lua")
load("server/KnoxVisitor/KV_PropsData.lua")
load("server/KnoxVisitor/KV_Props.lua")
load("server/KnoxVisitor/KV_Saucer.lua")

local KV = KnoxVisitor
local Site = KV.Site
local P = Site.Plan or KV.SitePlan or KV.Plan
assert(P and P.build, "constructeur du plan introuvable")
local half = Site.LAYOUTS[SIZE].half
-- longueur de la piste (cases) aux 9 vrais endroits, pour cette taille : pour l'étiquette du plan
local roadMin, roadMax = nil, nil
for _, id in ipairs({ "A", "B", "C", "D", "E", "F", "G", "H", "I" }) do
    local r, n = Site.ROUTES[id][SIZE].road, 0
    for i = 2, #r do
        n = n + math.max(math.abs(r[i][1] - r[i - 1][1]), math.abs(r[i][2] - r[i - 1][2]))
    end
    if not roadMin or n < roadMin then roadMin = n end
    if not roadMax or n > roadMax then roadMax = n end
end
-- endroit fictif « Z » : centre (0, 0), entrée au sud, piste droite de 30 cases vers le sud
Site.ROUTES.Z = { free = 99, street = "-" }
Site.ROUTES.Z[SIZE] = { x = 0, y = 0, side = "S", road = { { 0, half + 31 }, { 0, half + 1 } } }
if POST then
    Site.ROUTES.Z[SIZE].road = { { 0, 62 }, { 0, half + 1 } }
end
-- mêmes options que le serveur (KV_SiteServer.lua, S.plan) avec l'accessoire 3D du camion (S.convoyMode = "props")
local plan = P.build("Z", SIZE, ZOMB, { saucer = KV.Saucer, props = KV.Props, post = POST,
    postZombies = POST and (tonumber(arg[5] or "") or Site.DEFAULT_POST_ZOMBIES) or 0, convoy = POST and "props" or nil })
assert(plan, "plan vide")

local out = {}
local function s(v) return '"' .. tostring(v):gsub('"', "'") .. '"' end
table.insert(out, '{"size":' .. s(SIZE) .. ',"half":' .. half .. ',"saucer":' .. s(plan.saucer) .. ',"truck":' .. s(plan.truck)
    .. ',"zombies":' .. tostring(plan.zombieTotal) .. ',"roadMin":' .. roadMin .. ',"roadMax":' .. roadMax
    .. ',"squares":[')
local first = true
local keys = {}
for k in pairs(plan.squares) do table.insert(keys, k) end
table.sort(keys)
for _, k in ipairs(keys) do
    local op = plan.squares[k]
    local parts = { '"x":' .. op.x, '"y":' .. op.y }
    if op.floor and op.floor.kind then table.insert(parts, '"floor":' .. s(op.floor.kind)) end
    if op.reserved then table.insert(parts, '"res":' .. s(op.reserved)) end
    if op.saucer then
        local g = {}
        for _, e in ipairs(op.saucer) do table.insert(g, s(e[1])) end
        table.insert(parts, '"saucer":[' .. table.concat(g, ",") .. ']')
    end
    if op.props then table.insert(parts, '"props":1') end
    if op.objs then
        local o = {}
        for _, e in ipairs(op.objs) do
            table.insert(o, s(e.sprite or "?") .. (e.k7 and ',"K7"' or ""))
        end
        table.insert(parts, '"objs":[' .. table.concat(o, ",") .. ']')
    end
    if op.edges then
        local o = {}
        for _, e in ipairs(op.edges) do table.insert(o, s(e.sprite or e[1] or "?")) end
        table.insert(parts, '"edges":[' .. table.concat(o, ",") .. ']')
    end
    if op.zombies then
        local o = {}
        for _, e in ipairs(op.zombies) do table.insert(o, s(e[1] or e.outfit or "?")) end
        table.insert(parts, '"z":[' .. table.concat(o, ",") .. ']')
    end
    if op.items then
        local o = {}
        for _, e in ipairs(op.items) do table.insert(o, s(e)) end
        table.insert(parts, '"items":[' .. table.concat(o, ",") .. ']')
    end
    table.insert(out, (first and "" or ",") .. "{" .. table.concat(parts, ",") .. "}")
    first = false
end
table.insert(out, '],"units":[')
for i, u in ipairs(plan.units) do
    local ks = {}
    for _, kk in ipairs(u.keys or {}) do table.insert(ks, s(kk)) end
    table.insert(out, (i > 1 and "," or "") .. '{"kind":' .. s(u.kind) .. ',"id":' .. s(u.id) .. ',"script":' .. s(u.script or u.prop or "")
        .. ',"keys":[' .. table.concat(ks, ",") .. ']}')
end
table.insert(out, '],"objects":[')
local objs = {}
for _, o in ipairs(Site.LAYOUTS[SIZE].objects) do table.insert(objs, o) end
-- bords (0.1.2 : walls = { famille, u, v, côté }) et panneaux accrochés (signs = { u, v, côté, sorte })
local edges, signs = {}, {}
for _, w in ipairs(Site.LAYOUTS[SIZE].walls or {}) do table.insert(edges, { w[2], w[3], w[4], w[1] }) end
for _, g in ipairs(Site.LAYOUTS[SIZE].signs or {}) do table.insert(signs, g) end
if POST then
    local post = P.postLayer(Site.POST, false)
    for _, o in ipairs(post.objects) do table.insert(objs, o) end
    for _, e in ipairs(post.edges) do table.insert(edges, e) end
    for _, g in ipairs(post.signs or {}) do table.insert(signs, g) end
end
for i, o in ipairs(objs) do
    table.insert(out, (i > 1 and "," or "") .. '{"kind":' .. s(o.kind) .. ',"u":' .. o.u .. ',"v":' .. o.v .. ',"w":' .. o.w
        .. ',"h":' .. o.h .. ',"facing":' .. s(o.facing or "") .. ',"role":' .. s(o.role or "") .. ',"script":' .. s(o.script or "") .. '}')
end
table.insert(out, '],"edges":[')
for i, e in ipairs(edges) do
    table.insert(out, (i > 1 and "," or "") .. '[' .. e[1] .. ',' .. e[2] .. ',' .. s(e[3]) .. ',' .. s(e[4]) .. ']')
end
table.insert(out, '],"signs":[')
for i, g in ipairs(signs) do
    local n = #P.SIGNS[g[4]].N
    table.insert(out, (i > 1 and "," or "") .. '[' .. g[1] .. ',' .. g[2] .. ',' .. s(g[3]) .. ',' .. s(g[4]) .. ',' .. n .. ']')
end
local cor = Site.LAYOUTS[SIZE].corridor
table.insert(out, '],"corridor":[' .. table.concat(cor or {}, ",") .. "]")
-- 0.1.3 : la guérite (intérieur x0, y0, w, h) et le mirador (coin nord-ouest du bloc de 5 x 6), endroit Z : monde = local
if plan.guard then
    table.insert(out, ',"guard":[' .. plan.guard.x0 .. "," .. plan.guard.y0 .. "," .. plan.guard.w .. "," .. plan.guard.h .. "]")
end
if plan.tower then table.insert(out, ',"tower":[' .. plan.tower.x0 .. "," .. plan.tower.y0 .. "]") end
table.insert(out, "}")
io.write(table.concat(out))
