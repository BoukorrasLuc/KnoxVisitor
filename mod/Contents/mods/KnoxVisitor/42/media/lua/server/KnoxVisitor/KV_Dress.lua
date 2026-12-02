-- Knox Visitor 0.4.0 : habiller nos zombies (site, poste d'écoute, pilote) pour de bon.
--
-- Essai du joueur du 02/12/2026 : autour du convoi, beaucoup de zombies du poste « en sous-vêtements » (sans aucun
-- vêtement), quelques-uns en tenue. Ce que fait addZombiesInOutfit (vérifié avec dev/jdis.py, jeu 42.22.2,
-- LuaManager$GlobalObject.addZombiesInOutfit, forme longue) :
--   1. @129-136 crée le zombie (VirtualZombieManager.createRealZombieAlways(dir, false)) : tenue 0 en solo, tenue
--      tirée par la zone de la case sur un serveur (createZombieOutsideWorld @86-107) ;
--      dans createRealZombieAlways : OnZombieCreate @39-44, PUIS la fiche de la réserve de la population
--      (ZombiePopulationManager.registerZombie @184-193, qui lit getPersistentOutfitID @29-37) ;
--   2. @158-183 tire le sexe (setFemaleEtc(Rand(100) < femmes %)) ;
--   3. @186-302 écrit « Spawning new ... Zed, Dressed in <tenue> » : le nom DEMANDÉ, avant l'habillage ;
--   4. @305-320 habille (dressInPersistentOutfit) et coupe l'habillage au hasard (dressInRandomOutfit = false).
-- Deux défauts en sortent :
--   - la fiche de la réserve garde la tenue d'avant l'habillage (0 en solo, celle de la zone sur un serveur) :
--     packRealZombies n'envoie jamais la tenue, seule la mise en réserve d'un zombie réel la met à jour
--     (removeChunkFromWorld @277/@366, virtualizeZombie @49) ; un zombie qui revient de la réserve avec cette fiche est
--     rhabillé au hasard ;
--   - un zombie peut rester NU : IsoZombie.dressInNamedOutfit @51-67 s'arrête (pendingOutfitName) si un vêtement de
--     la tenue n'est pas encore chargé (chargement asynchrone : ClothingItemAssetManager.startLoading, FileTask) ; il
--     n'est rhabillé que par clothingItemChanged @5-71, appelé seulement pour un zombie déjà affiché
--     (IsoGameCharacter.setAddedToModelManager @36, ModelManager.Add @246). Nos zombies naissent hors de l'écran : si
--     le chargement finit avant qu'ils y arrivent, ModelManager.Add @85-128 ne refait rien (persistentOutfitInit
--     vrai) : nus toute la session. Et une tenue sans version pour le sexe tiré donne l'ID 0 (pickOutfitFemale @12-17)
--     : IsoZombie.dressInPersistentOutfitID @0-28 vide les vêtements et s'arrête (le Ghillie à 10 % de femmes).
-- Ce fichier :
--   - habille le zombie dans OnZombieCreate, seul moment Lua AVANT la fiche (@39-44 < @184-193) : la fiche a la bonne
--     tenue ; le sexe tiré ici est passé à addZombiesInOutfit (100 ou 0 %) pour qu'il ne retire pas au sort ;
--     addZombiesInOutfit ré-habille ensuite avec une autre graine (pickOutfitMale/Female @18-53 : Rand(500)) : on
--     remet le même numéro que la fiche (dressInPersistentOutfitID), même aspect avant et après la réserve ;
--   - surveille quelques instants les zombies restés nus (getOutfitName() nil : HumanVisual vidé, IsoZombie
--     .dressInNamedOutfit @7-11) et les rhabille avec le même numéro (dressInPersistentOutfitID + resetModelNextFrame) ;
--     les objets IsoZombie sont réutilisés par le jeu (createZombieOutsideWorld @173-230) : on compare le numéro avant
--     de toucher, et la liste ne vit que quelques minutes ;
--   - écrit une ligne par minute de jeu où il s'est passé quelque chose (« dress: ... ») : le console.txt du joueur dit
--     si des zombies sont nés nus.
-- Multijoueur : tout se passe sur le serveur. Le numéro de tenue part chez les joueurs avec le zombie (ZombiePacket.set
-- @15-18), après la fin de l'appel ; les joueurs habillent par ce numéro (NetworkZombieSimulator.parseZombie @156-164),
-- et le rhabillage différé garde le même numéro : rien à renvoyer. Il habille la copie du serveur, celle qui compte
-- pour le cadavre (IsoZombie.DoZombieInventory @22-33 ne rhabille pas un zombie dont persistentOutfitInit est vrai) et
-- pour reconnaître le pilote (getOutfitName).
-- Kahlua : pas de next(), pas de goto, pas de math.random ; chaînes ASCII seulement.

if isClient() then return end

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Dress = KV.Dress or {}
local D = KV.Dress

D.FIRST_CHECK = 30     -- premier contrôle d'un zombie nu : 30 ticks plus tard (3 s sur un serveur, moins en solo)
D.RETRY = 60           -- puis tous les 60 ticks
D.MAX_TRIES = 6        -- au plus 6 rhabillages, puis on le note « encore nu » et on l'oublie

D.pending = nil        -- habillage à faire dans OnZombieCreate (un seul zombie, pendant un appel de D.spawn)
D.watch = {}           -- zombies nés nus : { z, id, due, tries }
D.tick = 0
local function newStats()
    return { born = 0, dressed = 0, waiting = 0, redressed = 0, byGame = 0, naked = 0, noSex = 0, lost = 0 }
end
D.stats = newStats()

local function log(msg)
    print("[KnoxVisitor] dress: " .. tostring(msg))
end
D.log = log

-- OnZombieCreate : le zombie de D.spawn, avant sa fiche de réserve. Tous les autres zombies (ceux du jeu) : rien.
function D.onZombieCreate(zombie)
    local o = D.pending
    if o == nil or o.done or zombie == nil then return end
    o.done = true
    zombie:setFemaleEtc(o.female)
    zombie:dressInPersistentOutfit(o.outfit)
    o.id = zombie:getPersistentOutfitID()
end

-- Crée UN zombie dans cette tenue (comme addZombiesInOutfit(x, y, z, 1, tenue, femmes %)) ; rend la liste du jeu.
function D.spawn(x, y, z, outfit, femalePct)
    local female = ZombRand(100) < (tonumber(femalePct) or 0)
    D.pending = { outfit = outfit, female = female }
    local ok, made = pcall(addZombiesInOutfit, x, y, z, 1, outfit, female and 100 or 0)
    local o = D.pending
    D.pending = nil                       -- toujours, sinon le prochain zombie du jeu prendrait notre tenue
    if not ok then error(made) end
    if made == nil or made:size() == 0 then return made end
    local zb = made:get(0)
    local st = D.stats
    st.born = st.born + 1
    local id = o.id
    if id == nil or id == 0 then
        -- pas de version de cette tenue pour ce sexe (ou OnZombieCreate pas venu) : ce que le jeu a fait reste
        st.noSex = st.noSex + 1
        log("no " .. (female and "female" or "male") .. " version of outfit " .. tostring(outfit))
        return made
    end
    if zb:getPersistentOutfitID() ~= id then zb:dressInPersistentOutfitID(id) end
    if zb:getOutfitName() ~= nil then
        st.dressed = st.dressed + 1
    else
        st.waiting = st.waiting + 1
        table.insert(D.watch, { z = zb, id = id, due = D.tick + D.FIRST_CHECK, tries = 0 })
    end
    return made
end

-- Les zombies nés nus : rhabillés avec le même numéro quand c'est l'heure.
function D.onTick()
    D.tick = D.tick + 1
    if #D.watch == 0 then return end
    local st = D.stats
    local keep = {}
    for _, w in ipairs(D.watch) do
        local zb = w.z
        if D.tick < w.due then
            table.insert(keep, w)
        elseif zb:getPersistentOutfitID() ~= w.id then
            st.lost = st.lost + 1                      -- objet réutilisé pour un autre zombie, ou parti en réserve
        elseif zb:getOutfitName() ~= nil then
            st.byGame = st.byGame + 1                  -- habillé par le jeu entre-temps (affiché à l'écran)
        else
            zb:dressInPersistentOutfitID(w.id)
            zb:resetModelNextFrame()
            w.tries = w.tries + 1
            if zb:getOutfitName() ~= nil then
                st.redressed = st.redressed + 1
            elseif w.tries >= D.MAX_TRIES then
                st.naked = st.naked + 1
            else
                w.due = D.tick + D.RETRY
                table.insert(keep, w)
            end
        end
    end
    D.watch = keep
end

-- Une ligne par minute de jeu où il s'est passé quelque chose.
function D.everyMinute()
    local st = D.stats
    if st.born + st.redressed + st.byGame + st.naked + st.lost == 0 then return end
    log(string.format("%d zombie(s) born, %d dressed at birth, %d waiting for clothes, %d no outfit for that sex; " ..
        "%d re-dressed, %d dressed by the game, %d still naked, %d lost; %d watched",
        st.born, st.dressed, st.waiting, st.noSex, st.redressed, st.byGame, st.naked, st.lost, #D.watch))
    D.stats = newStats()
end

Events.OnZombieCreate.Add(D.onZombieCreate)
Events.OnTick.Add(D.onTick)
Events.EveryOneMinute.Add(D.everyMinute)
