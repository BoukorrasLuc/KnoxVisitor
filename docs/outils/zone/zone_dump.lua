-- Knox Visitor, aperçus de la zone du crash : lance le VRAI constructeur du plan (KV_SitePlan.lua, P.build) hors jeu,
-- avec la soucoupe et le camion du lot « soucoupe » (cases réservées seulement : leurs modèles 3D ne sont pas dessinés),
-- pour un vrai endroit et une taille, et écrit le plan en texte (lu par zone_apercus.py) :
--   P cx cy côté | F x y sorte base fondus décalages_d_herbe | O x y tuile | R x y réservée | U id sorte tuile z clé fondus
--   | V x y direction script (véhicule) | S x y (case de la soucoupe) | K x y (case du camion du poste) | C x y (nettoyée)
--   | Z x y z sorte tuile (morceau du mirador : F sol, O objet, S marche ; 0.1.3) | G x0 y0 w h (intérieur de la guérite)
--   | T x0 y0 (coin nord-ouest du mirador)
--   lua zone_dump.lua <dossier media du mod> <endroit A..I> <S|M|L>
local MEDIA, SPOT, SIZE = arg[1], arg[2] or "I", arg[3] or "L"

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
    assert(loadfile(MEDIA .. "/lua/" .. rel))()
end
function require(name)
    for _, d in ipairs({ "shared/", "server/", "client/" }) do
        local fh = io.open(MEDIA .. "/lua/" .. d .. name .. ".lua", "r")
        if fh then fh:close(); return load(d .. name .. ".lua") end
    end
end
for _, f in ipairs({ "shared/KnoxVisitor/KV_Core.lua", "shared/KnoxVisitor/KV_Site.lua", "shared/KnoxVisitor/KV_SiteLayouts.lua",
                     "shared/KnoxVisitor/KV_SitePost.lua", "shared/KnoxVisitor/KV_SiteRoutes.lua", "shared/KnoxVisitor/KV_SitePlan.lua",
                     "shared/KnoxVisitor/KV_SiteBuildings.lua",
                     "server/KnoxVisitor/KV_SaucerData.lua", "server/KnoxVisitor/KV_PropsData.lua", "server/KnoxVisitor/KV_Props.lua",
                     "server/KnoxVisitor/KV_Saucer.lua" }) do
    load(f)
end
local KV = KnoxVisitor
local P = KV.Site.Plan
-- mêmes options que le serveur (KV_SiteServer.lua, S.plan) : soucoupe, camion du poste en accessoire 3D
local plan = assert(P.build(SPOT, SIZE, 0, { saucer = KV.Saucer, props = KV.Props, post = SIZE == "L", postZombies = 0,
                                             convoy = SIZE == "L" and "props" or nil }))
print(string.format("P %d %d %s", plan.x, plan.y, plan.side))
local keys = {}
for k in pairs(plan.squares) do keys[#keys + 1] = k end
table.sort(keys)
for _, k in ipairs(keys) do
    local op = plan.squares[k]
    local f = op.floor
    if f then
        print(string.format("F %d %d %s %s %s %s", op.x, op.y, f.kind, f.base or "-",
            (#f.overlays > 0) and table.concat(f.overlays, ",") or "-", (#f.grass > 0) and table.concat(f.grass, ",") or "-"))
    end
    for _, o in ipairs(op.objs or {}) do print(string.format("O %d %d %s", op.x, op.y, o.sprite)) end
    if op.reserved then print(string.format("R %d %d %s", op.x, op.y, op.reserved)) end
    if op.saucer then print(string.format("S %d %d", op.x, op.y)) end
    if op.props then print(string.format("K %d %d", op.x, op.y)) end
    if op.clear then print(string.format("C %d %d", op.x, op.y)) end
end
for _, u in ipairs(plan.units) do
    if u.kind == "vehicle" then print(string.format("V %d %d %s %s", u.x, u.y, u.dir, u.script)) end
end
for _, u in ipairs(plan.units) do
    if u.kind == "roof" then
        for _, k in ipairs(u.keys) do
            local g = u.grime[k] or {}
            print(string.format("U %s %s %s %d %s %s", u.id, u.kind, u.sprite, u.z, k, (#g > 0) and table.concat(g, ",") or "-"))
        end
    end
end
for _, u in ipairs(plan.units) do
    if u.kind == "building" then
        for _, pt in ipairs(u.parts) do print(string.format("Z %d %d %d %s %s", pt.x, pt.y, pt.z, pt.kind, pt.sprite)) end
    end
end
if plan.guard then print(string.format("G %d %d %d %d", plan.guard.x0, plan.guard.y0, plan.guard.w, plan.guard.h)) end
if plan.tower then print(string.format("T %d %d", plan.tower.x0, plan.tower.y0)) end
