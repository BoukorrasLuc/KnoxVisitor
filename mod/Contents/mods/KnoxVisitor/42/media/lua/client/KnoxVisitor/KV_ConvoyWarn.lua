-- Knox Visitor 0.5.3 : prévenir le conducteur du convoi avant que la remorque se décroche.
--
-- Le jeu dételle tout seul une remorque après un choc dans l'attelage : Bullet.onVehicleConstraintImpulse (jeu
-- 42.22.2) casse le lien au-dessus d'une impulsion de 1 500, ou de 500 si un des deux véhicules penche de plus de
-- 36,87° (getUpVectorDot < 0,8), sauf dans les 2 s qui suivent l'attelage ; puis breakConstraint et le son
-- « BreakMetalItem ». C'est la règle de toutes les remorques du jeu, pas un choix du mod. Le lien est fait par
-- BaseVehicle.addPointConstraint (Bullet add6DofConstraint) : l'articulation ne dépasse pas ±90°, et en butée le choc
-- casse l'attelage. La remorque M-377 est très longue (8,8 cases du pivot à ses roues) : en plein braquage à basse
-- vitesse, l'angle monte sans jamais se stabiliser. Essai du 05/12/2026 (serveur dédié local, 8 km/h, plein braquage) :
-- 60° à 4,3 s, 87° à 6 s, dételée à 6,4 s avec un choc (remorque penchée de 23°). En marche arrière rapide, une
-- remorque se met en travers (portefeuille) de plus en plus vite.
-- En multijoueur, c'est le jeu du conducteur qui décide (la règle ne fait rien sur le serveur) ; il prévient le serveur
-- (commande « vehicle » / « detachTrailerSpontaneous », Bullet → BaseVehicle.breakConstraintOnServer), qui dételle chez
-- tout le monde (VehicleCommands.lua du jeu). KV_SiteServer.lua le note dans le journal du serveur.
--
-- Garder l'attelage malgré tout a été essayé le même jour : relancer sans cesse les 2 s de grâce du jeu
-- (BaseVehicle.constraintChanged, chez le conducteur). Plus de dételage, mais en butée vers 85° la remorque claquait
-- d'un coup (retour à 10° en 0,6 s, pointe à 16 km/h, les deux caisses penchées de 11°) : écarté.
-- Le mod prévient donc seulement, par un message au-dessus du conducteur (HaloTextHelper, comme les autres messages de
-- KV) : en avançant, quand l'angle passe 65° (environ 1,5 s avant la butée à 8 km/h) ; en marche arrière, au-dessus de
-- 10 km/h, dès 15°. Pour réatteler : menu radial du véhicule, comme une remorque du jeu.
-- Tourne chez chaque joueur, pour le véhicule qu'il conduit (solo et multijoueur) ; rien sur le serveur, aucun message
-- réseau.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local W = KV.ConvoyWarn or {}
KV.ConvoyWarn = W

W.TRACTOR = "Base.KV_ArmyTractor"
W.TRAILER = "Base.KV_ArmyLowboyTrailer"
W.FORWARD_DEG = 65        -- en avançant : message à partir de cet angle (degrés)
W.FORWARD_REARM = 50      -- ... et pas de nouveau message avant d'être redescendu sous cet angle
W.REVERSE_KMH = 10        -- en marche arrière : au-dessus de cette vitesse (km/h)...
W.REVERSE_DEG = 15        -- ... à partir de cet angle
W.REVERSE_REARM = 8       -- ... nouveau message possible sous cet angle, ou presque arrêté (au-dessus de -3 km/h)
W.COOLDOWN_MS = 4000      -- au plus un message toutes les 4 s
W.EVERY = 6               -- un contrôle toutes les 6 mises à jour du joueur (environ 10 par seconde)
W.KEY_TIGHT = "IGUI_KV_ConvoyTooTight"
W.KEY_REVERSE = "IGUI_KV_ConvoyReverse"

-- La décision, sans le jeu (testée par dev/test_convoi.lua). st : état gardé d'un appel à l'autre ; now : ms ;
-- art : angle entre tracteur et remorque (0 à 180°) ; kmh : vitesse du véhicule conduit (négative en marche arrière).
-- Renvoie la clé du message à afficher, ou nil.
function W.decide(st, now, art, kmh)
    if st.tight and art < W.FORWARD_REARM then st.tight = false end
    if st.rev and (art < W.REVERSE_REARM or kmh > -3) then st.rev = false end
    if st.at ~= nil and now - st.at < W.COOLDOWN_MS then return nil end
    if kmh >= 1 and not st.tight and art >= W.FORWARD_DEG then
        st.tight, st.at = true, now
        return W.KEY_TIGHT
    elseif kmh <= -W.REVERSE_KMH and not st.rev and art >= W.REVERSE_DEG then
        st.rev, st.at = true, now
        return W.KEY_REVERSE
    end
    return nil
end

-- Angle entre les deux véhicules, vu de dessus (composantes x et z des vecteurs avant, comme le jeu dans
-- BaseVehicle.canAttachTrailer), en degrés de 0 à 180.
local fa, fb
function W.articulation(a, b)
    fa = fa or Vector3f.new()
    fb = fb or Vector3f.new()
    a:getForwardVector(fa)
    b:getForwardVector(fb)
    local ax, az, bx, bz = fa:x(), fa:z(), fb:x(), fb:z()
    local la, lb = math.sqrt(ax * ax + az * az), math.sqrt(bx * bx + bz * bz)
    if la < 0.01 or lb < 0.01 then return 0 end
    local c = (ax * bx + az * bz) / (la * lb)
    if c > 1 then c = 1 elseif c < -1 then c = -1 end
    return math.deg(math.acos(c))
end

-- La remorque tirée par le véhicule que ce joueur conduit, si l'un des deux est du convoi ; sinon nil.
function W.convoyTrailer(player)
    local v = player:getVehicle()
    if v == nil or v:getDriver() ~= player then return nil, nil end
    local t = v:getVehicleTowing()
    if t == nil then return nil, nil end
    if v:getScriptName() ~= W.TRACTOR and t:getScriptName() ~= W.TRAILER then return nil, nil end
    return v, t
end

W.state = W.state or {}
W.count = W.count or 0

function W.onPlayerUpdate(player)
    if player == nil or not player:isLocalPlayer() then return end
    W.count = W.count + 1
    if W.count % W.EVERY ~= 0 then return end
    local v, t = W.convoyTrailer(player)
    local n = player:getPlayerNum()
    if v == nil then
        W.state[n] = nil
        return
    end
    local st = W.state[n]
    if st == nil then
        st = {}
        W.state[n] = st
    end
    local art, kmh = W.articulation(v, t), v:getCurrentSpeedKmHour()
    local key = W.decide(st, getTimestampMs(), art, kmh)
    if key == nil then return end
    HaloTextHelper.addBadText(player, getText(key))
    print(string.format("[KnoxVisitor] convoy: warning %s at %.0f degrees, %.1f km/h", key, art, kmh))
end

if not W.installed then
    W.installed = true
    Events.OnPlayerUpdate.Add(function(player) return W.onPlayerUpdate(player) end)
end
