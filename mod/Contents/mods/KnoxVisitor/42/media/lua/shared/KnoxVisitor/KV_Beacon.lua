-- Knox Visitor 0.5.0 : la balise de détresse du copilote de WHIPPOORWILL 2 (243,0 MHz), partie commune au serveur et
-- aux joueurs.
--
-- La nuit du 4 juillet 1993, les deux hommes de l'avion d'observation WHIPPOORWILL 2 s'éjectent. Le pilote se pose
-- près du site (KV_PilotServer.lua). Le copilote se pose plus loin et on ne le retrouve jamais ; sa balise de détresse
-- bipe encore, faiblement, sur 243,0 MHz (la vraie fréquence de détresse militaire) quand la partie commence.
--   - server/KnoxVisitor/KV_BeaconServer.lua : la chaîne de radio, la place du copilote (une par monde), la voile, la
--     trousse et la balise posées une fois, la fin du signal (balise ramassée ou pile morte) ;
--   - client/KnoxVisitor/KV_BeaconClient.lua : le « chaud et froid » : un joueur dont la radio est allumée sur 243,0 MHz
--     voit un bip au-dessus de lui, plus fort et plus serré quand il se rapproche (pas de direction, la force seule).
--
-- Fréquences du jeu en kHz (FM : 88000 à 108000, media/lua/server/radio/ISDynamicRadio.lua) : 243,0 MHz = 243000.
-- Le réglage d'une radio se fait par pas de 0,2 MHz (RWMChannel.lua l. 138, ISSliderPanel:setCurrentValue arrondit au
-- pas) : 243,0 = 1215 pas, atteint juste. Radios du jeu qui vont jusque-là (media/scripts/generated/items/radio.txt :
-- MinChannel / MaxChannel) : talkie-walkies WalkieTalkie3 (25 à 300 MHz), WalkieTalkie4 (10 à 500), WalkieTalkie5
-- (militaire, 0,2 à 1000), radio à dos ManPackRadio (0,2 à 1000), radios amateurs HamRadio1 (10 à 500), HamRadio2
-- (0,2 à 1000), HamRadioMakeShift (10 à 500). Pas les talkie-walkies 1, 2 et bricolé, ni les postes FM ; les télés
-- (0,2 à 1000) ne reçoivent pas une chaîne de radio (ZomboidRadio.DistributeTransmission @199-211 : la chaîne et
-- l'appareil doivent être tous deux télé ou tous deux radio).
--
-- Kahlua : pas de next(), pas de goto, pas de math.random ; chaînes ASCII seulement (textes : Translate/FR, EN).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Beacon = KV.Beacon or {}
local B = KV.Beacon

B.FREQ = 243000                        -- kHz
B.UUID = "KV-BCN-243"                  -- identifiant fixe de la chaîne (DynamicRadioChannel)
B.ITEM = "KnoxVisitor.DistressBeacon"  -- l'objet balise (media/scripts/KnoxVisitor/KV_Beacon.txt)
B.CMD_STATE = "beaconState"            -- serveur -> joueurs : { on, x, y, seq }
B.CMD_HELLO = "beaconHello"            -- joueur -> serveur : « où en est la balise ? » (joueur qui arrive)

-- Les niveaux du « chaud et froid », du plus loin (1) au plus près (6). min = distance minimale en cases (la plus
-- grande qui convient l'emporte) ; text = clé de traduction (IG_UI.json) ; period = millisecondes réelles entre deux
-- bips ; color = couleur du texte (gris de radio, plus clair près de la balise) ; volume = volume du bip (0 à 1).
B.LEVELS = {
    { min = 1500, text = "IGUI_KV_BeaconBeep1", period = 6000, color = { 0.45, 0.45, 0.45 }, volume = 0.10 },
    { min = 800,  text = "IGUI_KV_BeaconBeep2", period = 5500, color = { 0.55, 0.55, 0.55 }, volume = 0.20 },
    { min = 300,  text = "IGUI_KV_BeaconBeep3", period = 5000, color = { 0.65, 0.65, 0.62 }, volume = 0.35 },
    { min = 100,  text = "IGUI_KV_BeaconBeep4", period = 4500, color = { 0.78, 0.78, 0.70 }, volume = 0.55 },
    { min = 10,   text = "IGUI_KV_BeaconBeep5", period = 4000, color = { 0.90, 0.90, 0.75 }, volume = 0.75 },
    { min = 0,    text = "IGUI_KV_BeaconBeep6", period = 3500, color = { 1.00, 1.00, 0.80 }, volume = 1.00 },
}

-- Le niveau (1 à 6) à cette distance (cases) : plus de 1500 = 1 ; 800 à 1500 = 2 ; 300 à 800 = 3 ; 100 à 300 = 4 ;
-- 10 à 100 = 5 ; moins de 10 = 6.
function B.level(dist)
    dist = tonumber(dist) or 0
    if dist > 1500 then return 1 end
    for i = 2, #B.LEVELS do
        if dist >= B.LEVELS[i].min then return i end
    end
    return #B.LEVELS
end

-- Option « Pile de la balise » : jours de jeu après le début de la partie avant que la pile meure (0 = jamais).
B.DEFAULT_BATTERY_DAYS = 30
B.MAX_BATTERY_DAYS = 365
function B.batteryDays()
    local v = KV.sandbox and KV.sandbox("BeaconBatteryDays", B.DEFAULT_BATTERY_DAYS) or B.DEFAULT_BATTERY_DAYS
    local n = math.floor(tonumber(v) or B.DEFAULT_BATTERY_DAYS)
    if n < 0 then n = 0 end
    if n > B.MAX_BATTERY_DAYS then n = B.MAX_BATTERY_DAYS end
    return n
end
