-- Banc hors jeu de l'avertissement du convoi (Knox Visitor 0.5.3, client/KnoxVisitor/KV_ConvoyWarn.lua) : le message
-- « la remorque va se décrocher » en virage serré et « reculez doucement » en marche arrière rapide, au seul
-- conducteur, une fois par épisode, au plus toutes les 4 s.
--
-- Le jeu est remplacé par de faux objets STRICTS (une méthode absente plante avec son nom), d'après ce qui a été
-- vérifié dans le jeu 42.22.2 et en jeu le 05/12/2026 :
--   - le Lua du jeu (Kahlua) : ni next ni goto ; math.acos et math.deg existent (journal d'articulation du banc
--     multijoueur, en jeu) ;
--   - BaseVehicle : getVehicleTowing, getScriptName, getDriver, getCurrentSpeedKmHour (négative en marche arrière),
--     getForwardVector(Vector3f) qui remplit le vecteur donné (x, z = le plan du sol) ;
--   - IsoPlayer : getVehicle, isLocalPlayer, getPlayerNum ; Vector3f.new, x(), z() (org.joml) ;
--   - HaloTextHelper.addBadText(joueur, texte), getText(clé), getTimestampMs, Events.OnPlayerUpdate.
--   - Courbe d'articulation : celle mesurée en jeu (8 km/h, plein braquage) : 0° à 1,2 s, 50° à 3,6 s, 60° à 4,3 s,
--     69° à 4,9 s, 78° à 5,5 s, 87° à 6,1 s ; dételée à 6,4 s.
--
-- Usage (Lua 5.4 ou 5.5) :
--   lua dev/test_convoi.lua [dossier media du mod]               tous les cas
--   lua dev/test_convoi.lua [dossier media] --mutations          chaque version cassée doit faire échouer le banc

local MEDIA = (arg[1] and not arg[1]:match("^%-%-") and arg[1] or "mod/Contents/mods/KnoxVisitor/42/media"):gsub("/+$", "")
local FILE = MEDIA .. "/lua/client/KnoxVisitor/KV_ConvoyWarn.lua"
local WANT_MUT = false
for _, a in ipairs(arg) do if a == "--mutations" then WANT_MUT = true end end

local function readAll(p)
    local f = assert(io.open(p, "rb"), "fichier introuvable : " .. p)
    local s = f:read("a")
    f:close()
    return s
end

-- ---------------------------------------------------------------- faux jeu
local function strict(name, t)
    return setmetatable(t, { __index = function(_, k) error(name .. " : méthode absente " .. tostring(k), 2) end })
end

local function newGame(src)
    local G = { now = 0, halos = {}, prints = {}, handlers = {} }
    local env = {
        math = math, string = string, table = table, tostring = tostring, tonumber = tonumber, type = type,
        ipairs = ipairs, pairs = pairs, pcall = pcall, error = error, setmetatable = setmetatable,
        print = function(s) table.insert(G.prints, s) end,
        getTimestampMs = function() return G.now end,
        getText = function(k) return "<" .. k .. ">" end,
        HaloTextHelper = strict("HaloTextHelper", {
            addBadText = function(p, text) table.insert(G.halos, { p = p, text = text, t = G.now }) end,
        }),
        Events = strict("Events", {
            OnPlayerUpdate = strict("OnPlayerUpdate", { Add = function(fn) table.insert(G.handlers, fn) end }),
        }),
        Vector3f = strict("Vector3f", {
            new = function()
                return strict("Vector3f", {
                    _v = { vx = 0, vy = 0, vz = 0 },
                    x = function(self) return self._v.vx end,
                    y = function(self) return self._v.vy end,
                    z = function(self) return self._v.vz end,
                })
            end,
        }),
    }
    env.next = nil
    env._G = env
    local chunk = assert(load(src, "=KV_ConvoyWarn.lua", "t", env))
    chunk()
    G.env = env
    G.W = env.KnoxVisitor.ConvoyWarn
    return G
end

-- un véhicule : script, cap (degrés), vitesse ; tow = véhicule tiré ; driver = joueur au volant
local function newVehicle(script, heading)
    local veh = { script = script, heading = heading or 0, kmh = 0, tow = nil, driver = nil }
    return strict("BaseVehicle(" .. script .. ")", {
        _s = veh,
        getScriptName = function(self) return self._s.script end,
        getVehicleTowing = function(self) return self._s.tow end,
        getDriver = function(self) return self._s.driver end,
        getCurrentSpeedKmHour = function(self) return self._s.kmh end,
        getForwardVector = function(self, out)
            local r = math.rad(self._s.heading)
            out._v.vx, out._v.vy, out._v.vz = math.sin(r), 0.01, math.cos(r)
            return out
        end,
    })
end

local function newPlayer(num, isLocal)
    local pl = { num = num or 0, isLocal = isLocal ~= false, vehicle = nil }
    return strict("IsoPlayer", {
        _s = pl,
        getVehicle = function(self) return self._s.vehicle end,
        isLocalPlayer = function(self) return self._s.isLocal end,
        getPlayerNum = function(self) return self._s.num end,
    })
end

-- mise en place : tracteur + remorque (scripts au choix), joueur au volant
local function rig(G, tractorScript, trailerScript)
    local tr = newVehicle(tractorScript or "Base.KV_ArmyTractor", 0)
    local tl = newVehicle(trailerScript or "Base.KV_ArmyLowboyTrailer", 0)
    tr._s.tow = tl
    local p = newPlayer(0, true)
    p._s.vehicle = tr
    tr._s.driver = p
    return p, tr, tl
end

-- fait passer le temps : `ms` millisecondes, une mise à jour du joueur toutes les 16 ms (60 images/s)
local function run(G, p, ms, setter)
    local stop = G.now + ms
    while G.now < stop do
        if setter then setter(G.now) end
        for _, h in ipairs(G.handlers) do h(p) end
        G.now = G.now + 16
    end
end

-- courbe mesurée en jeu (ms depuis le début du virage -> articulation)
local CURVE = { { 0, 0 }, { 1200, 0 }, { 3600, 50.5 }, { 4300, 60.3 }, { 4900, 69.4 }, { 5500, 78.1 }, { 6100, 86.8 } }
local function curveAt(t)
    if t <= CURVE[1][1] then return CURVE[1][2] end
    for i = 2, #CURVE do
        local a, b = CURVE[i - 1], CURVE[i]
        if t <= b[1] then return a[2] + (b[2] - a[2]) * (t - a[1]) / (b[1] - a[1]) end
    end
    return CURVE[#CURVE][2]
end

-- ---------------------------------------------------------------- cas
local CASES = {}
local function case(name, fn) table.insert(CASES, { name = name, fn = fn }) end
local function expect(cond, msg) if not cond then error(msg, 2) end end

case("angle calculé : 0, 30, 65, 90, 120, 180° entre les deux caps", function(src)
    local G = newGame(src)
    local a, b = newVehicle("Base.KV_ArmyTractor", 10), newVehicle("Base.KV_ArmyLowboyTrailer", 10)
    for _, d in ipairs({ 0, 30, 65, 90, 120, 180 }) do
        b._s.heading = 10 + d
        local got = G.W.articulation(a, b)
        expect(math.abs(got - d) < 0.5, string.format("angle %d° : calculé %.2f°", d, got))
    end
    b._s.heading = 10 - 70
    expect(math.abs(G.W.articulation(a, b) - 70) < 0.5, "angle de l'autre côté (-70°) : doit valoir 70°")
end)

case("virage serré à 8 km/h (courbe mesurée en jeu) : un seul message, entre 65° et la butée, au moins 1,2 s avant", function(src)
    local G = newGame(src)
    local p, tr, tl = rig(G)
    tr._s.kmh = 8
    local t0 = G.now
    run(G, p, 6100, function(now) tl._s.heading = curveAt(now - t0) end)
    expect(#G.halos == 1, "messages : " .. #G.halos .. " (attendu 1)")
    local h = G.halos[1]
    expect(h.p == p, "message à un autre que le conducteur")
    expect(h.text == "<IGUI_KV_ConvoyTooTight>", "texte : " .. tostring(h.text))
    local art = curveAt(h.t - t0)
    expect(art >= 65 and art < 67, string.format("message à %.1f° (attendu dès 65°)", art))
    expect(6400 - (h.t - t0) >= 1200, string.format("message %d ms avant le dételage (attendu 1 200 au moins)", 6400 - (h.t - t0)))
    expect(#G.prints == 1 and G.prints[1]:find("convoy: warning IGUI_KV_ConvoyTooTight", 1, true), "ligne du journal absente")
end)

case("pas de message sous 65°, ni à l'arrêt, ni en roulant tout doucement", function(src)
    local G = newGame(src)
    local p, tr, tl = rig(G)
    tr._s.kmh = 8; tl._s.heading = 64
    run(G, p, 5000)
    tr._s.kmh = 0; tl._s.heading = 85
    run(G, p, 5000)
    tr._s.kmh = 0.5
    run(G, p, 5000)
    expect(#G.halos == 0, "messages : " .. #G.halos)
end)

case("un message par épisode : rien de plus tant que l'angle ne redescend pas sous 50°, puis de nouveau", function(src)
    local G = newGame(src)
    local p, tr, tl = rig(G)
    tr._s.kmh = 8; tl._s.heading = 70
    run(G, p, 1000)
    tl._s.heading = 55          -- redescend, mais pas sous 50°
    run(G, p, 5000)
    tl._s.heading = 72
    run(G, p, 5000)
    expect(#G.halos == 1, "sans redescendre sous 50° : " .. #G.halos .. " messages (attendu 1)")
    tl._s.heading = 30
    run(G, p, 1000)
    tl._s.heading = 70
    run(G, p, 1000)
    expect(#G.halos == 2, "après être redescendu sous 50° : " .. #G.halos .. " messages (attendu 2)")
end)

case("au plus un message toutes les 4 s, et le message retardé arrive quand même", function(src)
    local G = newGame(src)
    local p, tr, tl = rig(G)
    tr._s.kmh = -12; tl._s.heading = 20
    run(G, p, 500)
    expect(#G.halos == 1 and G.halos[1].text == "<IGUI_KV_ConvoyReverse>", "marche arrière : pas de message")
    tr._s.kmh = 8; tl._s.heading = 70          -- 0,5 s plus tard : virage serré
    run(G, p, 2000)
    expect(#G.halos == 1, "deuxième message avant 4 s")
    run(G, p, 2500)
    expect(#G.halos == 2 and G.halos[2].text == "<IGUI_KV_ConvoyTooTight>", "message retardé jamais affiché")
    expect(G.halos[2].t - G.halos[1].t >= 4000, "écart " .. (G.halos[2].t - G.halos[1].t) .. " ms")
end)

case("marche arrière : message au-dessus de 10 km/h dès 15° ; rien à 8 km/h ; de nouveau après avoir redressé", function(src)
    local G = newGame(src)
    local p, tr, tl = rig(G)
    tr._s.kmh = -8; tl._s.heading = 30
    run(G, p, 3000)
    expect(#G.halos == 0, "à -8 km/h : " .. #G.halos .. " messages")
    tr._s.kmh = -12; tl._s.heading = 14
    run(G, p, 3000)
    expect(#G.halos == 0, "à 14° : " .. #G.halos .. " messages")
    tl._s.heading = 16
    run(G, p, 500)
    expect(#G.halos == 1 and G.halos[1].text == "<IGUI_KV_ConvoyReverse>", "à -12 km/h et 16° : pas de message")
    run(G, p, 5000)
    expect(#G.halos == 1, "même épisode : " .. #G.halos .. " messages")
    tl._s.heading = 5           -- redressé
    run(G, p, 500)
    tl._s.heading = 20
    run(G, p, 500)
    expect(#G.halos == 2, "après avoir redressé : " .. #G.halos .. " messages")
    tr._s.kmh = -1              -- presque arrêté : épisode fini
    run(G, p, 4500)
    tr._s.kmh = -12
    run(G, p, 500)
    expect(#G.halos == 3, "après un arrêt : " .. #G.halos .. " messages")
end)

case("seulement le conducteur, seulement un joueur de ce jeu, seulement le convoi", function(src)
    local G = newGame(src)
    -- passager : le conducteur est un autre
    local p, tr, tl = rig(G)
    tr._s.driver = newPlayer(1, true)
    tr._s.kmh = 8; tl._s.heading = 80
    run(G, p, 2000)
    expect(#G.halos == 0, "passager prévenu")
    -- joueur d'un autre jeu (copie distante)
    local G2 = newGame(src)
    local p2, tr2, tl2 = rig(G2)
    p2._s.isLocal = false
    tr2._s.kmh = 8; tl2._s.heading = 80
    run(G2, p2, 2000)
    expect(#G2.halos == 0, "joueur distant prévenu")
    -- tracteur sans remorque
    local G3 = newGame(src)
    local p3, tr3 = rig(G3)
    tr3._s.tow = nil; tr3._s.kmh = 8
    run(G3, p3, 2000)
    expect(#G3.halos == 0, "tracteur seul : message")
    -- pick-up du jeu et remorque du jeu : pas le convoi
    local G4 = newGame(src)
    local p4, tr4, tl4 = rig(G4, "Base.PickUpTruck", "Base.Trailer")
    tr4._s.kmh = 8; tl4._s.heading = 80
    run(G4, p4, 2000)
    expect(#G4.halos == 0, "véhicules du jeu : message")
    -- pick-up du jeu qui tire la remorque M-377 : prévenu
    local G5 = newGame(src)
    local p5, tr5, tl5 = rig(G5, "Base.PickUpTruck", "Base.KV_ArmyLowboyTrailer")
    tr5._s.kmh = 8; tl5._s.heading = 80
    run(G5, p5, 2000)
    expect(#G5.halos == 1, "pick-up + remorque M-377 : " .. #G5.halos .. " messages (attendu 1)")
    -- à pied : rien, et l'état est oublié
    p5._s.vehicle = nil
    run(G5, p5, 500)
    expect(G5.W.state[0] == nil, "état gardé après être descendu")
end)

case("deux chargements du fichier : un seul accrochage à OnPlayerUpdate", function(src)
    local G = newGame(src)
    local chunk = assert(load(src, "=KV_ConvoyWarn.lua", "t", G.env))
    chunk()
    expect(#G.handlers == 1, "accrochages : " .. #G.handlers)
end)

-- ---------------------------------------------------------------- lancement
local function runAll(src, quiet)
    local fails = 0
    for i, c in ipairs(CASES) do
        local ok, err = pcall(c.fn, src)
        if ok then
            if not quiet then print("  ok " .. i .. " : " .. c.name) end
        else
            fails = fails + 1
            if not quiet then print("  ÉCHEC " .. i .. " : " .. c.name .. "\n      " .. tostring(err)) end
        end
    end
    return fails
end

local MUTATIONS = {
    { "seuil du virage à 85°", "W.FORWARD_DEG = 65", "W.FORWARD_DEG = 85" },
    { "message jamais affiché", "    HaloTextHelper.addBadText(player, getText(key))\n", "" },
    { "passager prévenu aussi", "if v == nil or v:getDriver() ~= player then", "if v == nil then" },
    { "toute remorque", "if v:getScriptName() ~= W.TRACTOR and t:getScriptName() ~= W.TRAILER then return nil, nil end", "" },
    { "plus de réarmement (message à chaque contrôle)", "        st.tight, st.at = true, now\n", "        st.at = now\n" },
    { "pas d'attente de 4 s", "    if st.at ~= nil and now - st.at < W.COOLDOWN_MS then return nil end\n", "" },
    { "marche arrière ignorée", "    elseif kmh <= -W.REVERSE_KMH and", "    elseif false and" },
    { "angle avec la hauteur (y) au lieu de z", "fa:x(), fa:z(), fb:x(), fb:z()", "fa:x(), fa:y(), fb:x(), fb:y()" },
    { "joueurs distants aussi", "if player == nil or not player:isLocalPlayer() then return end", "if player == nil then return end" },
    { "accroché deux fois au rechargement", "if not W.installed then", "if true then" },
}

local src = readAll(FILE)
print("== test_convoi : avertissement du convoi (KV_ConvoyWarn.lua)")
local fails = runAll(src, false)
if fails > 0 then
    print("test_convoi : " .. fails .. " cas en échec")
    os.exit(1)
end
print("test_convoi : " .. #CASES .. " cas OK")
if WANT_MUT then
    local caught = 0
    for _, m in ipairs(MUTATIONS) do
        local a, b = src:find(m[2], 1, true)
        if not a then
            print("  mutation introuvable : " .. m[1])
            os.exit(1)
        end
        local broken = src:sub(1, a - 1) .. m[3] .. src:sub(b + 1)
        local okLoad = load(broken, "=mutant", "t", {})
        local f = (okLoad == nil) and 1 or runAll(broken, true)
        if f > 0 then
            caught = caught + 1
            print("  attrapée : " .. m[1])
        else
            print("  PAS ATTRAPÉE : " .. m[1])
        end
    end
    print(string.format("mutations : %d/%d attrapées", caught, #MUTATIONS))
    if caught < #MUTATIONS then os.exit(1) end
end
