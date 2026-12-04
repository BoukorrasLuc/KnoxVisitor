-- Knox Visitor : l'effet du Rayon du Visiteur (repris de la partie « rayon » de Retro Ray Gun, RRG_Effect.lua).
--
-- 1. Un tir du rayon qui porte tue le zombie, quelle que soit sa santé et l'endroit touché (option « Rayon du
--    Visiteur : un tir tue un zombie », activée par défaut ; coupée, le Rayon fait les dégâts normaux d'une arme à
--    feu, d'après son script : MinDamage 0,9, MaxDamage 1,4).
-- 2. Un zombie tué par le rayon devient un squelette (son cadavre reste squelette).
-- 3. Option « Chance de désintégration » (10 % par défaut) : le zombie tombe avec le même crépitement et un éclair
--    plus long (380 ms au lieu de 220, KV_ClientFX.lua) : seulement un effet visuel, il serait mort de toute façon.
--
-- Comment le tir tue : augmenter les dégâts ne suffirait pas. Un zombie a jusqu'à 3,8 de santé
-- (IsoZombie.resetForReuse), et le jeu multiplie les dégâts de toute arme à feu par 0,05 dans un bras ou une jambe
-- (CombatManager.applyRangeHitLocationDamage), puis les réduit encore (IsoGameCharacter.processHitDamage). À la
-- place, au moment du coup (l'événement OnWeaponHitCharacter arrive AVANT que le jeu retire les dégâts :
-- IsoGameCharacter.Hit), on descend la santé du zombie à presque rien. Les dégâts du jeu, même minuscules, la font
-- passer à zéro, et c'est le jeu lui-même qui tue le zombie par son chemin normal (hitConsequences) : zombie compté
-- dans les tués du tireur, OnZombieDead (donc le squelette), et en multijoueur la mort décidée par le serveur puis
-- envoyée aux joueurs. Le mod n'appelle jamais Kill : pas de double mort.
-- Si le jeu ignore les dégâts du tir (option du jeu « Chances d'infliger des dégâts » : un tir qui rate son jet de
-- précision touche à l'écran sans dégâts ; zombie invulnérable...), la santé n'a pas bougé au tick suivant : on lui
-- rend sa santé d'avant.
--
-- Pourquoi jamais de squelette vivant : quand un joueur vise avec une arme à feu, le moteur suit les os du zombie
-- visé (35 os). Le modèle squelette du jeu en a 45 : viser un squelette vivant fait planter le jeu. Le jeu lui-même
-- ne crée des squelettes qu'au moment de la mort ; un zombie mort n'est plus visé.
--
-- Fichier partagé : en multijoueur, l'événement de coup arrive chez le tireur, sur le serveur et chez les joueurs
-- proches ; chacun applique le même effet. Chez un joueur, le jeu ignore les dégâts d'un zombie qu'il ne contrôle pas
-- (IsoZombie.hitConsequences) et le mod rend la santé au tick suivant, ce qui ne gêne pas : la mort envoyée par le
-- serveur tue le zombie quelle que soit sa santé (DeadCharacterPacket.processClient -> dieNetwork -> Kill).
-- Le jeu sauvegarde l'état squelette du cadavre ; NetworkZombieVariables transmet IsSkeleton aux joueurs.
--
-- Ce fichier ne touche qu'au Rayon du Visiteur. Le pistolet à rayons de Retro Ray Gun a son propre code ; les deux
-- marques (KV_rayHit ici, RRG_rayHit là-bas) ne se gênent pas.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

KV.RAY = "KnoxVisitor.VisitorRay"
KV.RAY_WEAPONS = { [KV.RAY] = true }

-- Vrai pour le Rayon du Visiteur (l'objet, ou son nom complet « Module.Type »).
function KV.isRayWeapon(item)
    if item == nil then return false end
    local fullType = item
    if type(item) ~= "string" then fullType = item:getFullType() end
    return KV.RAY_WEAPONS[fullType] == true
end

-- Lignes de test dans ~/Zomboid/console.txt, seulement quand le jeu est lancé avec -debug.
local function debugLog(msg)
    if getDebug() then
        print("[KnoxVisitor] ray: " .. msg .. " (isClient=" .. tostring(isClient()) .. " isServer=" .. tostring(isServer()) .. ")")
    end
end

-- Tirage sur 100. En solo : vraiment au hasard. En multijoueur, chaque côté doit tomber sur le même résultat : on le
-- calcule à partir de l'identifiant réseau du zombie et des dégâts du coup, qui sont les mêmes partout.
local function rollPercent(zombie, damage)
    if not isClient() and not isServer() then
        return ZombRand(100)
    end
    local id = zombie:getOnlineID() or 0
    local d = math.floor((damage or 0) * 100000)
    local h = (id * 7919 + d * 104729) % 2147483647
    h = (h * 48271) % 2147483647
    return h % 100
end

-- Option « Rayon du Visiteur : un tir tue un zombie » (activée par défaut), comme celle de la Lame et celle du
-- pistolet de Retro Ray Gun. Lue de chaque côté : les options de partie sont les mêmes chez le serveur et les joueurs.
function KV.rayOneHitKill()
    return KV.sandbox("VisitorRayOneHitKill", true) == true
end

function KV.disintegrateChance()
    local c = tonumber(KV.sandbox("RayDisintegrateChance", 10)) or 10
    if c < 0 then c = 0 end
    if c > 100 then c = 100 end
    return c
end

KV.KILL_HEALTH = 0.0001

-- Zombies dont la santé a été descendue : zombie -> santé d'avant le tir. Pas de next() en Kahlua : on tient le
-- compte nous-mêmes.
local doomed = {}
local doomedCount = 0

local function doom(zombie)
    local health = zombie:getHealth()
    if health <= KV.KILL_HEALTH then return end -- déjà presque mort : rien à faire
    -- Deux tirs avant le tick : on garde la santé d'avant le PREMIER tir.
    if doomed[zombie] == nil then
        doomedCount = doomedCount + 1
        doomed[zombie] = health
    end
    zombie:setHealth(KV.KILL_HEALTH)
end

-- La santé est un nombre à virgule du jeu (float) : 0.0001 revient en Lua comme 0.0000999999..., d'où la marge.
local function healthUnchanged(zombie)
    return math.abs(zombie:getHealth() - KV.KILL_HEALTH) < KV.KILL_HEALTH * 0.01
end

-- Appelé AVANT que le jeu applique les dégâts du coup.
local function onWeaponHitCharacter(attacker, target, weapon, damage)
    if not instanceof(target, "IsoZombie") or target:isDead() then return end
    if weapon == nil or not KV.isRayWeapon(weapon) then
        -- Touché ensuite par une autre arme : ce ne sera pas un « kill » du rayon.
        if target:hasModData() then
            local md = target:getModData()
            if md.KV_rayHit then md.KV_rayHit = nil end
            if md.KV_disintegrated then md.KV_disintegrated = nil end
        end
        return
    end
    local md = target:getModData()
    md.KV_rayHit = true
    local chance = KV.disintegrateChance()
    local roll = rollPercent(target, damage)
    -- Chaque tir refait le tirage (le même de tous les côtés en multijoueur) ; onZombieDead le lit à la mort.
    md.KV_disintegrated = (chance > 0 and roll < chance) or nil
    if not KV.rayOneHitKill() then
        -- Option coupée : le jeu applique les dégâts normaux du tir. Si ce tir tue, le cadavre devient quand même un
        -- squelette (la marque KV_rayHit), avec la désintégration tirée ci-dessus.
        debugLog(string.format("hit zombie %d (one-hit kill off): health %.2f, damage %.2f, roll %d/%d",
            target:getOnlineID() or -1, target:getHealth(), damage or 0, roll, chance))
        return
    end
    local before = target:getHealth()
    doom(target)
    debugLog(string.format("hit zombie %d: health %.2f -> %.4f, roll %d/%d",
        target:getOnlineID() or -1, before, target:getHealth(), roll, chance))
end

-- Au tick suivant, le jeu a fini d'appliquer le coup. Zombie mort = le jeu l'a tué ; encore vivant avec la santé
-- laissée par le mod = le jeu a ignoré ce tir : on lui rend sa santé.
local function restoreIgnored()
    if doomedCount == 0 then return end
    local list = {}
    for zombie, health in pairs(doomed) do
        table.insert(list, { zombie = zombie, health = health })
    end
    doomed = {}
    doomedCount = 0
    for _, e in ipairs(list) do
        local zombie = e.zombie
        if not zombie:isDead() and healthUnchanged(zombie) then
            zombie:setHealth(e.health)
            -- Là où le jeu décide de la mort (solo, serveur), le tir raté n'a rien désintégré. Pas chez un joueur en
            -- multijoueur : la mort envoyée par le serveur peut arriver après ce tick et doit garder son effet.
            if not isClient() and zombie:hasModData() then zombie:getModData().KV_disintegrated = nil end
            debugLog(string.format("shot ignored by the game: health back to %.2f", e.health))
        end
    end
end

-- Appelé au moment où le zombie meurt, avant que son cadavre soit créé.
local function onZombieDead(zombie)
    if not zombie:hasModData() then return end
    local md = zombie:getModData()
    if not md.KV_rayHit then return end
    local disintegrated = md.KV_disintegrated == true
    md.KV_rayHit = nil
    md.KV_disintegrated = nil
    zombie:releaseBallisticsTarget()
    zombie:setSkeleton(true) -- le cadavre, créé juste après, copie cet état
    debugLog("zombie dead -> skeleton=" .. tostring(zombie:isSkeleton()) .. " disintegrated=" .. tostring(disintegrated))
    if KV.onSkeletonized then -- effets visuels et sonores, seulement chez les joueurs (client/KnoxVisitor/KV_ClientFX.lua)
        KV.onSkeletonized(zombie, disintegrated)
    end
end

Events.OnWeaponHitCharacter.Add(onWeaponHitCharacter)
Events.OnTick.Add(restoreIgnored)
Events.OnZombieDead.Add(onZombieDead)
