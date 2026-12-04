-- Simulation hors jeu de KV_Effect.lua de Knox Visitor (repris du banc de Retro Ray Gun) : un tir du Rayon du
-- Visiteur tue, squelette, désintégration visuelle, tirs ignorés.
--
-- Le jeu est remplacé par de faux objets qui reproduisent ce qui a été vérifié dans son code
-- (42.22.2) :
--   - le Lua du jeu (Kahlua) n'a pas next() ;
--   - en solo, isRemoteZombie() vaut vrai et isLocal() vaut vrai ;
--   - la santé est un float Java : 0.0001 revient en Lua comme 0.0000999999… ;
--   - l'événement de coup arrive avant les dégâts (IsoGameCharacter.Hit) ; les dégâts sont retirés
--     de la santé pendant le coup, ramenée à 0 si elle passe dessous (IsoGameCharacter.applyDamage) ;
--     un coup mortel compte le zombie dans les tués du tireur puis le tue (hitConsequences), ce qui
--     déclenche OnZombieDead tout de suite ; en multijoueur, chez un joueur, le jeu ignore les dégâts
--     d'un zombie qu'il ne contrôle pas (IsoZombie.hitConsequences) et ne tue jamais : le serveur tue
--     et envoie la mort (DeadCharacterPacket → dieNetwork → Kill, quelle que soit la santé) ;
--   - armes à feu : dégâts ×0,05 dans un bras ou une jambe, ×3 à la tête
--     (CombatManager.applyRangeHitLocationDamage), puis encore réduits (jusqu'à ×0,2 environ).
--
-- Usage (Lua 5.3 ou plus récent, pour string.pack ; par exemple « brew install lua ») :
--   lua dev/test_effect.lua mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor
--   lua dev/test_effect.lua <même dossier> --mutations   (chaque version cassée doit faire échouer le banc)

local DIR = (arg[1] or "mod/Contents/mods/KnoxVisitor/42/media/lua/shared/KnoxVisitor"):gsub("/+$", "")

-- Mutations : le dossier est copié dans un dossier temporaire, un fichier y est cassé, et ce banc relancé sur la copie
-- doit échouer.
local MUTATIONS = {
    { "le rayon ne descend plus la santé", "KV_Effect.lua", "    zombie:setHealth(KV.KILL_HEALTH)\n", "" },
    { "tir ignoré : santé jamais rendue", "KV_Effect.lua", "            zombie:setHealth(e.health)\n", "" },
    { "un zombie presque mort est « remonté »", "KV_Effect.lua", "    if health <= KV.KILL_HEALTH then return end -- déjà presque mort : rien à faire\n", "" },
    { "pas de squelette", "KV_Effect.lua", "    zombie:setSkeleton(true)", "    zombie:setSkeleton(false)" },
    { "une autre arme garde la marque du rayon", "KV_Effect.lua", "            if md.KV_rayHit then md.KV_rayHit = nil end\n", "" },
    { "option de désintégration ignorée", "KV_Effect.lua", 'local c = tonumber(KV.sandbox("RayDisintegrateChance", 10)) or 10', "local c = 10" },
    { "le mod tue lui-même", "KV_Effect.lua", "    local before = target:getHealth()\n", "    target:Kill(weapon, attacker)\n    local before = target:getHealth()\n" },
    { "chez un joueur, l'effet effacé avant la mort du serveur", "KV_Effect.lua", "if not isClient() and zombie:hasModData() then", "if zombie:hasModData() then" },
    { "next() dans le code", "KV_Effect.lua", "    if doomedCount == 0 then return end", "    if next(doomed) == nil then return end" },
    { "option « un tir tue » ignorée", "KV_Effect.lua", 'return KV.sandbox("VisitorRayOneHitKill", true) == true', "return true" },
    { "option « un tir tue » coupée par défaut", "KV_Effect.lua", 'KV.sandbox("VisitorRayOneHitKill", true)', 'KV.sandbox("VisitorRayOneHitKill", false)' },
    { "option coupée : plus de squelette", "KV_Effect.lua", "    md.KV_rayHit = true\n", "" },
}
local RUN_MUTATIONS = false
for _, a in ipairs(arg) do if a == "--mutations" then RUN_MUTATIONS = true end end
if RUN_MUTATIONS then
    local function readAll(path) local f = io.open(path, "rb"); if not f then return nil end local t = f:read("a"); f:close(); return t end
    local tmp = io.popen("mktemp -d"):read("l")
    local alive = 0
    for i, m in ipairs(MUTATIONS) do
        os.execute('rm -rf "' .. tmp .. '/d" && cp -R "' .. DIR .. '" "' .. tmp .. '/d"')
        local path = tmp .. "/d/" .. m[2]
        local src = readAll(path) or ""
        local a, b = src:find(m[3], 1, true)
        if not a then print("  MUTATION " .. i .. " introuvable : " .. m[1]); alive = alive + 1
        else
            local f = io.open(path, "wb"); f:write(src:sub(1, a - 1) .. m[4] .. src:sub(b + 1)); f:close()
            if os.execute('lua "' .. arg[0] .. '" "' .. tmp .. '/d" > /dev/null 2>&1') then
                alive = alive + 1; print("  SURVIT " .. i .. " : " .. m[1])
            else print("  tuée " .. i .. " : " .. m[1]) end
        end
    end
    os.execute('rm -rf "' .. tmp .. '"')
    if alive > 0 then print("mutations : " .. alive .. " survivante(s)"); os.exit(1) end
    print("mutations : " .. #MUTATIONS .. " tuées sur " .. #MUTATIONS)
    os.exit(0)
end

-- Le code du mod, chargé comme Kahlua : ni next, ni math.random.
next = nil
math.random, math.randomseed = nil, nil

local handlers = {}
Events = setmetatable({}, { __index = function(t, k)
    local e = { Add = function(f) handlers[k] = f end }
    rawset(t, k, e)
    return e
end })
getDebug = function() return true end
local realPrint = print
print = function() end -- lignes de debug du mod : exécutées, pas affichées
local CLIENT, SERVER = false, false
isClient = function() return CLIENT end
isServer = function() return SERVER end
ZombRand = function(n) return 0 end
SandboxVars = { KnoxVisitor = {} } -- options absentes = valeurs par défaut
ScriptManager = { instance = { getItem = function() return nil end } }
instanceof = function(o, c) return type(o) == "table" and o.class == c end

local function float(v) return (string.unpack("f", string.pack("f", v))) end

local player = { class = "IsoPlayer", k = 0 }
function player:getZombieKills() return self.k end
function player:setZombieKills(v) self.k = v end

local function Zombie(health)
    local z = { class = "IsoZombie", h = float(health), dead = false, md = {} }
    function z:isDead() return self.dead end
    function z:getHealth() return self.h end
    function z:setHealth(v) self.h = float(v); self.sets = (self.sets or 0) + 1 end
    function z:getModData() return self.md end
    function z:hasModData() return true end
    function z:getOnlineID() return 7 end
    function z:isRemoteZombie() return true end -- comme dans le jeu en solo
    function z:isLocal() return not self.remote end
    -- Kill appelé par le MOD (désintégration de l'option désactivée) ou par la mort envoyée par le serveur.
    function z:Kill() self.killed = (self.killed or 0) + 1; self:die() end
    function z:die() self.h = 0; self.dead = true; handlers.OnZombieDead(self) end
    function z:releaseBallisticsTarget() end
    function z:setSkeleton(v) self.skel = v end
    function z:isSkeleton() return self.skel end
    return z
end

local ray = { getFullType = function() return "KnoxVisitor.VisitorRay" end }
local axe = { getFullType = function() return "Base.Axe" end }



-- Le mod : KV_Core (la table et KnoxVisitor.sandbox) puis KV_Effect.
dofile(DIR .. "/KV_Core.lua")
dofile(DIR .. "/KV_Effect.lua")

-- Effets visuels (lua/client/KnoxVisitor/KV_ClientFX.lua) : on note seulement l'appel.
KnoxVisitor.onSkeletonized = function(z, disintegrated) z.fx = disintegrated end

local WHERE = { body = 1.0, limb = 0.05, head = 3.0 }

-- Un coup, comme IsoGameCharacter.Hit : événement Lua, puis dégâts réduits et retirés de la santé, puis mort par le
-- jeu. applied = false : le jeu ignore les dégâts (jet de précision raté).
local function hit(z, damage, applied, where, weapon)
    handlers.OnWeaponHitCharacter(player, z, weapon or ray, damage)
    if not applied or z.dead then return end
    if CLIENT and z.remote then return end -- IsoZombie.hitConsequences : dégâts ignorés chez ce joueur
    local d = damage * WHERE[where or "body"] * 0.2
    z.h = float(z.h - d)
    if z.h < 0 then z.h = 0 end
    if z.h <= 0 then
        player:setZombieKills(player:getZombieKills() + 1)
        if not CLIENT then z:die() end -- en multijoueur, chez un joueur : le serveur s'en charge
    end
end
local tick = function() handlers.OnTick() end
local n = 0
local function ok(name) n = n + 1; realPrint("  ok " .. n .. " : " .. name) end

realPrint("== Le Rayon du Visiteur : un tir qui porte tue")
assert(KnoxVisitor.isRayWeapon(ray) and KnoxVisitor.isRayWeapon("KnoxVisitor.VisitorRay"), "rayon reconnu")
assert(not KnoxVisitor.isRayWeapon("RetroRayGun.RayGun") and not KnoxVisitor.isRayWeapon(axe), "seulement le Rayon du Visiteur")
assert(KnoxVisitor.disintegrateChance() == 10, "désintégration : 10 % par défaut")
SandboxVars.KnoxVisitor.RayDisintegrateChance = 0

-- A. Un seul tir tue, quelle que soit la santé et l'endroit touché ; c'est le jeu qui tue.
for _, h in ipairs({ 3.8, 3.5, 1.8, 0.5 }) do
    for _, where in ipairs({ "limb", "body", "head" }) do
        local k = player.k
        local z = Zombie(h)
        hit(z, 0.9, true, where)
        tick()
        assert(z.dead and z.skel == true, "tué d'un tir " .. h .. " " .. where)
        assert(z.killed == nil, "le mod n'appelle jamais Kill")
        assert(player.k == k + 1, "compté une fois dans les tués")
        assert(z.fx == false, "pas de désintégration à 0 %")
    end
end
ok("un tir tue à 3,8 / 3,5 / 1,8 / 0,5 de santé, bras ou jambe, corps, tête ; squelette ; tué par le jeu, compté une fois")

-- A2. Dégâts minuscules (gilet pare-balles du zombie : jusqu'à 85 % de moins, CombatManager.calculateTotalDefense).
local tiny = Zombie(3.8)
hit(tiny, 0.9 * 0.15, true, "limb")
assert(tiny.dead, "dégâts minuscules")
ok("dégâts minuscules (0,9 × 0,15 × 0,05 × 0,2) : tué quand même")

-- B. Tir ignoré par le jeu : santé rendue au tick suivant, à l'identique.
local b = Zombie(2.87)
local before = b:getHealth()
hit(b, 1.2, false)
assert(b:getHealth() < 0.001, "santé descendue pendant le coup")
tick()
assert(not b.dead and b:getHealth() == before and not b.skel, "tir ignoré : santé rendue")
assert(b.md.KV_rayHit == true, "toujours marqué par le rayon")
tick()
assert(b:getHealth() == before, "rien au tick d'après")
ok("tir ignoré : santé rendue (2,87), zombie vivant, pas de squelette")

-- C. Deux tirs avant le tick : le premier ignoré, le second porte ; deux ignorés : la santé d'avant le PREMIER tir.
local c = Zombie(3.0)
hit(c, 1.0, false); hit(c, 1.0, true, "limb")
tick()
assert(c.dead and c.skel and c.killed == nil, "deux tirs, le second porte")
local c2 = Zombie(3.3)
before = c2:getHealth()
hit(c2, 1.0, false); hit(c2, 1.0, false)
tick()
assert(not c2.dead and c2:getHealth() == before, "deux tirs ignorés : santé d'origine")
ok("deux tirs avant le tick : ignoré puis porté = mort ; deux ignorés = santé d'origine")

-- D. Un zombie déjà presque mort n'est pas « remonté ».
local d = Zombie(0.00005)
hit(d, 1.0, false)
tick()
assert(d:getHealth() == float(0.00005) and d.sets == nil, "santé déjà sous le seuil")
ok("santé déjà sous 0,0001 : le mod n'y touche pas")

-- E. Désintégration : seulement l'effet visuel, jamais de Kill du mod.
SandboxVars.KnoxVisitor.RayDisintegrateChance = 100
local e = Zombie(3.8)
local k = player.k
hit(e, 1.0, true, "limb")
tick(); tick()
assert(e.dead and e.skel and e.fx == true and e.killed == nil and player.k == k + 1, "désintégration visuelle")
local e2 = Zombie(2.0)
hit(e2, 1.0, false)
tick()
assert(not e2.dead and e2.md.KV_disintegrated == nil, "tir ignoré : pas d'indicateur qui traîne")
SandboxVars.KnoxVisitor.RayDisintegrateChance = 0
hit(e2, 1.0, true)
assert(e2.dead and e2.fx == false, "nouveau tirage à chaque tir")
ok("désintégration = effet visuel à la mort (option) ; tir ignoré = rien ; tirage refait à chaque tir")

-- F. Une autre arme n'est pas touchée par le mod.
local f = Zombie(2.5)
hit(f, 1.0, false); tick() -- marqué par le rayon (tir ignoré)
local fh = f:getHealth()
local sets = f.sets
hit(f, 0.8, true, "body", axe)
assert(f.sets == sets and not f.dead, "hache : santé jamais changée par le mod")
assert(math.abs(f:getHealth() - float(fh - 0.8 * 0.2)) < 1e-6, "hache : dégâts normaux")
assert(f.md.KV_rayHit == nil, "hache : plus marqué par le rayon")
tick()
assert(math.abs(f:getHealth() - float(fh - 0.8 * 0.2)) < 1e-6, "hache : rien au tick")
-- un zombie tué ensuite par la hache ne devient pas squelette
hit(f, 100, true, "body", axe)
assert(f.dead and not f.skel, "tué par la hache : pas de squelette")
ok("autre arme : dégâts normaux, santé jamais touchée, marque du rayon effacée, pas de squelette")

-- G. Multijoueur, chez un joueur : le jeu ignore les dégâts d'un zombie qu'il ne contrôle pas ; le mod rend la santé
-- au tick, puis la mort envoyée par le serveur le tue, avec son effet de désintégration.
CLIENT = true
SandboxVars.KnoxVisitor.RayDisintegrateChance = 100
local g = Zombie(3.2); g.remote = true
hit(g, 1.0, true, "limb")
tick()
assert(not g.dead and math.abs(g:getHealth() - float(3.2)) < 1e-6, "client : santé rendue en attendant le serveur")
assert(g.md.KV_disintegrated == true, "client : l'effet attend la mort envoyée par le serveur")
g:Kill() -- DeadCharacterPacket.processClient -> dieNetwork -> Kill
assert(g.dead and g.skel and g.fx == true, "client : squelette et désintégration à la mort réseau")
local g2 = Zombie(3.2)
hit(g2, 1.0, true, "limb")
tick()
assert(g2:getHealth() == 0 and g2.killed == nil, "client propriétaire : rien rendu, pas de Kill")
CLIENT = false
SandboxVars.KnoxVisitor.RayDisintegrateChance = 0
ok("multijoueur, chez un joueur : santé rendue en attendant la mort du serveur ; jamais de Kill du mod")

-- H. Sur le serveur : il applique les dégâts et tue, par le jeu.
SERVER = true
local h = Zombie(3.8)
hit(h, 1.0, true, "limb")
tick()
assert(h.dead and h.skel and h.killed == nil, "serveur : tué par le jeu")
SERVER = false
ok("serveur : tué par le jeu, squelette")

-- I. Option « un tir tue » coupée (0.5.1) : dégâts normaux du jeu, le mod ne touche pas la santé ; un zombie tué
-- par le Rayon devient quand même un squelette.
assert(KnoxVisitor.rayOneHitKill(), "option absente = activée")
SandboxVars.KnoxVisitor.VisitorRayOneHitKill = false
assert(not KnoxVisitor.rayOneHitKill(), "option lue")
local i1 = Zombie(3.8)
hit(i1, 1.0, true, "body")
tick()
assert(not i1.dead and i1.sets == nil, "option coupée : santé jamais changée par le mod")
assert(math.abs(i1:getHealth() - float(float(3.8) - 0.2)) < 1e-6, "option coupée : dégâts normaux")
assert(i1.md.KV_rayHit == true, "option coupée : toujours marqué par le rayon")
local k2 = player.k
hit(i1, 100, true, "head")
tick()
assert(i1.dead and i1.skel == true and i1.killed == nil and player.k == k2 + 1, "option coupée : tué par le jeu, squelette")
SandboxVars.KnoxVisitor.VisitorRayOneHitKill = nil
ok("option « un tir tue » coupée : dégâts normaux, santé jamais touchée par le mod ; tué par le jeu = squelette")

realPrint("test_effect : " .. n .. " cas OK")
