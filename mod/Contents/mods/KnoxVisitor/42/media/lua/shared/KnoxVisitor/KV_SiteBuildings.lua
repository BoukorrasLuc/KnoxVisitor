-- Knox Visitor : la guérite et le mirador du camp du crash (0.1.3, version A « Barrage de Louisville », choisie par le
-- joueur le 02/12/2026 parmi trois ; étude « bâtiments militaires » du 01/12/2026, R_batiments.md). Fichier PARTAGÉ,
-- sans aucun appel au jeu : il ajoute l'étape 5c de KnoxVisitor.Site.Plan.build (P.stepBuildings, appelée après
-- stepConvoy et avant stepUnits). Données des emplacements : KV_SiteLayouts.lua, clé « buildings » de chaque taille.
--
-- Le modèle : le barrage de l'armée de la Dixie Highway à l'entrée sud de Louisville, sur la carte du jeu :
--   - la GUÉRITE préfabriquée de 12502-12515 x 4351-4364 (5 x 4 cases, toit plat de tôle verte roofs_03_55 à z = 1,
--     fenêtres grillagées), en panneaux de remorque GRIS (industry_trucks_01_0 à _11) au lieu des murs blancs de
--     Louisville (location_trailer_01_24-35 et plâtre walls_interior_house_02_48-59 : 10 % de pixels presque blancs,
--     refusés par l'esprit graphique du jeu, comme la baraque blanche de la 0.1.1). Elle tourne avec le plan (repère
--     local, entrée au sud) : intérieur 3 x 2 juste à côté du couloir du convoi (u = 4 à 6, jamais dans u = -2 à 2 ni
--     dans la porte u = -3 à 3), porte côté couloir, sur la case la plus proche de la porte du camp. Ses murs sont des
--     bords de case, comme la baraque radio : le jeu montre la face intérieure des murs N et W et la face extérieure
--     des murs S et E, d'où le choix de la famille (inside, outside) APRÈS la rotation, avec le coin nord-ouest et le
--     pilier sud-est du monde (comme stepHuts). Son toit plat est une unité « roof » (S.placeRoof, comme la baraque) ;
--   - le MIRADOR métallique de 12526-12530 x 4345-4350 (le même sur les barrages de 1514,5619 et 15649,3942), recopié
--     case par case : pieds en cadre métallique 3 x 3, deux volées d'escalier, coursive en caillebotis à z = 1 et 2,
--     cabine 3 x 3 à z = 2 (écrans, comptoirs, radio, casier, lampes), toit plat à z = 3. Seules les vitres de
--     Louisville (walls_commercial_01_112/113 : de vraies fenêtres du jeu, IsoWindow) deviennent des cadres sans vitre
--     (walls_commercial_01_60/61), et l'encadrement de porte reste sans porte. Il est posé TEL QUEL dans le repère du
--     MONDE : son escalier monte toujours vers l'ouest sur sa face nord, comme tous les miradors de la carte (le jeu
--     n'a d'escalier métallique que dans ce sens : fixtures_stairs_01_3/4/5, stairsBW/MW/TW) ; seul son emplacement,
--     un carré de 6 x 6 cases du plan local qui contient le bloc de 5 x 6 quelle que soit la rotation, tourne avec le
--     site. M et L ont le mirador, près de l'anneau du cratère ; S n'a que la guérite (aucun carré de 6 x 6 libre).
--
-- Ce que le plan rend :
--   - cases de la guérite et du mirador réservées (reserved = "building", op.bld = vrai) : aucun objet, aucun bord,
--     aucun zombie du plan n'y est posé ; les murs de la guérite sont notés dans B.bldEdges : stepEdges ne pose aucun
--     bord du plan au même endroit ;
--   - au sol (z = plan.z), posé par S.processSquare comme le reste du site : sol de l'intérieur (op.floor, sorte
--     interior), murs, grilles et crasse (objets de bord : edge = "N", "W", "NW" ; les fondus de mur ont aussi
--     over = vrai), pilier, lampe, meubles ; pieds et socle du mirador. Tous ces objets ont bld = vrai ;
--   - l'unité « roof » roofGuard : le toit de la guérite, z = plan.z + 1, sur les 6 cases de l'intérieur seulement ;
--   - l'unité « building » tower : { id, kind = "building", keys = les 30 cases du bloc, parts = { { x, y, z, kind =
--     "F" (sol : addFloor) | "O" (objet) | "S" (marche d'escalier), sprite, edge } } }, les marches et tout ce qui est
--     au-dessus du sol, triées par niveau, les sols d'abord dans chaque niveau ; posée par le serveur (S.placeBuilding)
--     une fois toutes les cases du bloc construites ;
--   - plan.guard = { x0, y0, w, h } (intérieur, repère du monde) ; plan.tower = { x0, y0, face }.
-- options.buildings == false : pas de bâtiment (bancs). Les données retirées pour faire la place (le nid de sacs est
-- de la porte, le projecteur déplacé contre la guérite, le pick-up de L reculé d'une case) le sont dans
-- KV_SiteLayouts.lua lui-même.

require "KnoxVisitor/KV_SitePlan"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
local P = KV.Site.Plan

local function hash(a, b, salt)
    if KV.hash then return KV.hash(a, b, salt) end
    local h = ((a or 0) * 73856093 + (b or 0) * 19349663 + (salt or 0) * 83492791) % 1000003
    if h < 0 then h = h + 1000003 end
    return h
end

---------------------------------------------------------------------------------------------------
-- 1. La guérite (tuiles vérifiées dans media/tile_definitions 42.22.2 avec dev/pz_tiles.py) : industry_trucks_01_0
-- WallW, _1 WallN, _2 WallNW, _3 WallSE, _8 WindowW, _9 WindowN, _10 DoorWallW, _11 DoorWallN ; grilles
-- location_shop_mall_01_18 (WallWTrans) et _19 (WallNTrans) ; crasse overlay_grime_wall_01_16/40 (attachedW) et
-- _17/41 (attachedN) ; sol floors_interior_tilesandwood_01_18 (Grey Smooth Tiles) ; toit roofs_03_55 (solidfloor) ;
-- lampe lighting_outdoor_01_32 (Facing S), _33 (E), _36 (N), _37 (W), MoveType WallObject.
-- inside = faces vues de l'intérieur (murs N et W de l'intérieur), outside = faces vues du dehors (murs S et E).
P.BLD_GUARD = {
    floor = "floors_interior_tilesandwood_01_18", floorGrime = { "overlay_grime_floor_01_28", "overlay_grime_floor_01_29" },
    roof = "roofs_03_55",
    roofGrime = { W = "overlay_grime_floor_01_28", N = "overlay_grime_floor_01_29", S = "overlay_grime_floor_01_36", E = "overlay_grime_floor_01_37" },
    inside = { N = "industry_trucks_01_1", W = "industry_trucks_01_0", corner = "industry_trucks_01_2",
               windowN = "industry_trucks_01_9", windowW = "industry_trucks_01_8",
               doorN = "industry_trucks_01_11", doorW = "industry_trucks_01_10",
               grimeN = "overlay_grime_wall_01_17", grimeW = "overlay_grime_wall_01_16" },
    outside = { N = "industry_trucks_01_1", W = "industry_trucks_01_0", se = "industry_trucks_01_3",
                windowN = "industry_trucks_01_9", windowW = "industry_trucks_01_8",
                doorN = "industry_trucks_01_11", doorW = "industry_trucks_01_10",
                barsN = "location_shop_mall_01_19", barsW = "location_shop_mall_01_18",
                grimeN = "overlay_grime_wall_01_41", grimeW = "overlay_grime_wall_01_40" },
    lamp = { S = "lighting_outdoor_01_32", E = "lighting_outdoor_01_33", N = "lighting_outdoor_01_36", W = "lighting_outdoor_01_37" },
}

---------------------------------------------------------------------------------------------------
-- 2. Le mirador : { dx, dy, z, sorte, tuile, bord } depuis le coin nord-ouest du bloc (repère du MONDE). Sortes : F = sol
-- (z = 0 : sol de la case, posé par S.processSquare ; z >= 1 : addFloor), O = objet, S = marche d'escalier (objet
-- simple : son type stairsBW/MW/TW vient de la tuile, comme les marches de la carte). Chaque volée est sur la rangée
-- dy = 0, du bas (dx = 3) au haut (dx = 1) ; son palier est en (0, 0) au niveau du dessus. Tuiles : pieds
-- constructedobjects_01_68 (WallWTrans), _69 (WallNTrans), _70 (coin), _71 ; socle walls_detailing_01_88-91
-- (WallOverlay) ; marches fixtures_stairs_01_3 (stairsBW), _4 (stairsMW), _5 (stairsTW) ; rampes fixtures_railings_01_57
-- à _61 ; caillebotis industry_01_38 et _37 (solidfloor, transparentFloor), sol de tôle industry_01_7 (solidfloor) ;
-- bandeau industry_01_29 ; garde-corps fixtures_railings_01_48 (W), _49 (N), _52 (coin) ; cabine industry_trucks_01_5,
-- _6, _48, cadres walls_commercial_01_60/61, encadrement _26, pilier _115 ; toit floors_interior_tilesandwood_01_18.
local function add(list, dx, dy, z, kind, sprite, edge) table.insert(list, { dx, dy, z, kind, sprite, edge }) end

local function towerLegs(t, z, detail)
    add(t, 1, 1, z, "O", "constructedobjects_01_70", "NW"); if detail then add(t, 1, 1, z, "O", "walls_detailing_01_91") end
    for dx = 2, 3 do add(t, dx, 1, z, "O", "constructedobjects_01_69", "N"); if detail then add(t, dx, 1, z, "O", "walls_detailing_01_89") end end
    for dy = 1, 3 do add(t, 4, dy, z, "O", "constructedobjects_01_68", "W"); if detail then add(t, 4, dy, z, "O", "walls_detailing_01_88") end end
    for dy = 2, 3 do add(t, 1, dy, z, "O", "constructedobjects_01_68", "W"); if detail then add(t, 1, dy, z, "O", "walls_detailing_01_88") end end
    for dx = 1, 3 do add(t, dx, 4, z, "O", "constructedobjects_01_69", "N"); if detail then add(t, dx, 4, z, "O", "walls_detailing_01_89") end end
    add(t, 4, 4, z, "O", "constructedobjects_01_71"); if detail then add(t, 4, 4, z, "O", "walls_detailing_01_90") end
end

local function towerLouisville()
    local t = {}
    for dx = 0, 4 do for dy = 0, 4 do add(t, dx, dy, 0, "F", "industry_01_7") end end
    towerLegs(t, 0, true)
    -- 1re volée (z 0 -> 1) et sa rampe
    add(t, 1, 0, 0, "S", "fixtures_stairs_01_5"); add(t, 2, 0, 0, "S", "fixtures_stairs_01_4"); add(t, 3, 0, 0, "S", "fixtures_stairs_01_3")
    add(t, 1, 0, 0, "O", "fixtures_railings_01_59", "N"); add(t, 2, 0, 0, "O", "fixtures_railings_01_60", "N"); add(t, 3, 0, 0, "O", "fixtures_railings_01_61", "N")
    -- z = 1 : coursive en caillebotis tout autour, 2e volée au-dessus de la 1re
    add(t, 0, 0, 1, "F", "industry_01_38"); add(t, 0, 0, 1, "O", "fixtures_railings_01_52", "NW")
    add(t, 1, 0, 1, "S", "fixtures_stairs_01_5"); add(t, 2, 0, 1, "S", "fixtures_stairs_01_4"); add(t, 3, 0, 1, "S", "fixtures_stairs_01_3")
    add(t, 1, 0, 1, "O", "fixtures_railings_01_59", "N"); add(t, 1, 0, 1, "O", "fixtures_railings_01_57", "N")
    add(t, 2, 0, 1, "O", "fixtures_railings_01_60", "N"); add(t, 2, 0, 1, "O", "fixtures_railings_01_58", "N")
    add(t, 3, 0, 1, "O", "fixtures_railings_01_61", "N")
    add(t, 4, 0, 1, "F", "industry_01_38"); add(t, 4, 0, 1, "O", "fixtures_railings_01_49", "N")
    for dy = 1, 4 do add(t, 0, dy, 1, "F", "industry_01_38"); add(t, 0, dy, 1, "O", "fixtures_railings_01_48", "W") end
    for dy = 1, 4 do add(t, 4, dy, 1, "F", "industry_01_38") end
    for dx = 1, 3 do add(t, dx, 4, 1, "F", "industry_01_37") end
    add(t, 1, 1, 1, "O", "fixtures_railings_01_59", "N")
    towerLegs(t, 1, false)
    for dx = 0, 4 do add(t, dx, 5, 1, "O", "industry_01_29", "N"); add(t, dx, 5, 1, "O", "fixtures_railings_01_49", "N") end
    -- z = 2 : la cabine 3 x 3 (tôle, cadres de fenêtres) et la coursive
    add(t, 0, 0, 2, "F", "industry_01_38"); add(t, 0, 0, 2, "O", "fixtures_railings_01_52", "NW")
    add(t, 1, 0, 2, "O", "fixtures_railings_01_57", "N"); add(t, 2, 0, 2, "O", "fixtures_railings_01_58", "N")
    for dy = 1, 4 do add(t, 0, dy, 2, "F", "industry_01_38"); add(t, 0, dy, 2, "O", "fixtures_railings_01_48", "W") end
    add(t, 0, 1, 2, "O", "lighting_outdoor_01_37")
    for dx = 1, 3 do for dy = 1, 3 do add(t, dx, dy, 2, "F", "industry_01_7") end end
    for dy = 1, 4 do add(t, 4, dy, 2, "F", "industry_01_38") end
    for dx = 1, 3 do add(t, dx, 4, 2, "F", "industry_01_37") end
    add(t, 1, 1, 2, "O", "industry_trucks_01_6", "NW"); add(t, 1, 1, 2, "O", "location_military_generic_01_22")
    add(t, 2, 1, 2, "O", "industry_trucks_01_5", "N"); add(t, 2, 1, 2, "O", "security_01_4"); add(t, 2, 1, 2, "O", "security_01_0")
    add(t, 3, 1, 2, "O", "industry_trucks_01_5", "N"); add(t, 3, 1, 2, "O", "fixtures_counters_01_62")
    add(t, 4, 1, 2, "O", "industry_trucks_01_48", "W"); add(t, 4, 1, 2, "O", "fixtures_railings_01_49", "N"); add(t, 4, 1, 2, "O", "lighting_outdoor_01_33")
    add(t, 1, 2, 2, "O", "walls_commercial_01_26", "W")                         -- encadrement de porte (sans porte)
    add(t, 2, 2, 2, "O", "furniture_seating_indoor_01_49")
    add(t, 3, 2, 2, "O", "fixtures_counters_01_63"); add(t, 3, 2, 2, "O", "appliances_com_01_11")
    add(t, 4, 2, 2, "O", "industry_trucks_01_48", "W")
    add(t, 1, 3, 2, "O", "walls_commercial_01_60", "W"); add(t, 1, 3, 2, "O", "fixtures_counters_01_57")
    add(t, 2, 3, 2, "O", "fixtures_counters_01_57"); add(t, 3, 3, 2, "O", "fixtures_counters_01_56")
    add(t, 4, 3, 2, "O", "walls_commercial_01_60", "W")
    for dx = 1, 3 do add(t, dx, 4, 2, "O", "walls_commercial_01_61", "N") end
    add(t, 4, 4, 2, "O", "walls_commercial_01_115")
    for dx = 0, 4 do add(t, dx, 5, 2, "O", "fixtures_railings_01_49", "N") end
    -- z = 3 : le toit plat (tuile de sol : le jeu le cache quand il passerait devant le joueur) et sa bordure
    for dx = 0, 4 do for dy = 0, 4 do add(t, dx, dy, 3, "F", "floors_interior_tilesandwood_01_18") end end
    add(t, 0, 0, 3, "O", "walls_detailing_01_91")
    for dx = 1, 4 do add(t, dx, 0, 3, "O", "walls_detailing_01_89") end
    for dy = 1, 4 do add(t, 0, dy, 3, "O", "walls_detailing_01_88") end
    for dx = 0, 4 do add(t, dx, 5, 3, "O", "walls_detailing_01_89") end
    return t
end

P.BLD_TOWER = towerLouisville()
P.BLD_TOWER_SIZE = { 5, 6 }   -- bloc du mirador dans le monde (largeur, hauteur) : les clés de l'unité
P.BLD_TOWER_SQUARE = 6        -- carré réservé dans le repère local (il contient le bloc quelle que soit la rotation)

---------------------------------------------------------------------------------------------------
-- 3. L'étape.
local function guardFurniture(B, g)
    -- dans le repère local de l'intérieur (du, dv), tourné avec le plan : table pliante le long du mur côté porte du
    -- camp, radio de l'armée dessus, chaise devant, casier au fond
    local side, w, h = B.side, g.w, g.h
    local out = {}
    local function lw(du, dv)
        local dx, dy = P.rot(side, g.u + du, g.v + dv)
        return B.cx + dx, B.cy + dy
    end
    local tx1, ty1 = lw(1, h - 1)
    local tx2, ty2 = lw(2, h - 1)
    local horiz = ty1 == ty2
    local a, b = { tx1, ty1 }, { tx2, ty2 }
    if (horiz and a[1] > b[1]) or (not horiz and a[2] > b[2]) then a, b = b, a end
    if horiz then
        table.insert(out, { a[1], a[2], "furniture_tables_high_01_51" }); table.insert(out, { b[1], b[2], "furniture_tables_high_01_50" })
    else
        table.insert(out, { a[1], a[2], "furniture_tables_high_01_49" }); table.insert(out, { b[1], b[2], "furniture_tables_high_01_48" })
    end
    table.insert(out, { tx2, ty2, "appliances_com_01_10" })                 -- radio de l'armée sur la table
    local cxw, cyw = lw(1, h - 2 >= 0 and h - 2 or 0)
    local f = P.rotDir(side, "S")
    table.insert(out, { cxw, cyw, "furniture_seating_indoor_01_" .. ({ S = 60, E = 61, N = 62, W = 63 })[f] })
    local lx, ly = lw(w - 1, 0)
    table.insert(out, { lx, ly, P.FACED.locker[P.rotDir(side, "S")] })     -- casier militaire, vide
    return out
end

local function stepGuard(B, g, style)
    local side, cx, cy = B.side, B.cx, B.cy
    local dx, dy, w, h = P.rotRect(side, g.u, g.v, g.w, g.h)
    local x0, y0 = cx + dx, cy + dy
    -- les cases de l'intérieur sont réservées ; les murs sont des bords (B.bldEdges : stepEdges ne pose aucun bord du
    -- plan au même endroit), les cases voisines restent libres
    for x = x0, x0 + w - 1 do
        for y = y0, y0 + h - 1 do
            B.reserve(x, y, "building")
            B.at(x, y).bld = true
        end
    end
    B.bldEdges = B.bldEdges or {}
    -- sol de l'intérieur : carreaux gris, crasse sur les bords nord et ouest et une case sur trois
    for x = x0, x0 + w - 1 do
        for y = y0, y0 + h - 1 do
            local ov = {}
            local hg = hash(x, y, 41)
            if x == x0 or y == y0 or hg % 3 == 0 then table.insert(ov, style.floorGrime[hg % #style.floorGrime + 1]) end
            B.at(x, y).floor = { kind = "interior", base = style.floor, overlays = ov, grass = {} }
        end
    end
    -- le rôle de chaque segment dans le repère local (mur, fenêtre, porte), puis tourné
    local roles = {}   -- [« x,y,N|W »] = rôle
    local function setRole(lu, lv, ledge, role)
        local ex, ey, es = P.rotEdge(side, lu, lv, ledge)
        roles[(cx + ex) .. "," .. (cy + ey) .. "," .. es] = role
    end
    local mid = math.floor(g.w / 2)
    for i = 0, g.w - 1 do
        setRole(g.u + i, g.v, "N", (i == mid) and "window" or "wall")            -- côté cratère
        setRole(g.u + i, g.v + g.h, "N", (i == mid) and "window" or "wall")      -- côté porte du camp
    end
    for j = 0, g.h - 1 do
        setRole(g.u, g.v + j, "W", "wall")
        setRole(g.u + g.w, g.v + j, "W", "wall")
    end
    -- la porte : côté couloir, sur la case la plus proche de l'entrée du camp ; une fenêtre sur l'autre case de ce côté
    local du = ((g.door or "W") == "W") and g.u or (g.u + g.w)
    setRole(du, g.v + g.h - 1, "W", "door")
    if g.h >= 2 then setRole(du, g.v + g.h - 2, "W", "window") end
    -- pose, dans le repère du monde : faces intérieures (bords N et W de l'intérieur) ou extérieures (S et E)
    local function famFor(x, y, s)
        if s == "N" then return (y == y0) and style.inside or style.outside end
        return (x == x0) and style.inside or style.outside
    end
    local placed = {}
    for x = x0, x0 + w do
        for y = y0, y0 + h do
            local rN = (x < x0 + w) and roles[x .. "," .. y .. ",N"] or nil
            local rW = (y < y0 + h) and roles[x .. "," .. y .. ",W"] or nil
            if rN then B.bldEdges[B.key(x, y) .. ":N"] = true end
            if rW then B.bldEdges[B.key(x, y) .. ":W"] = true end
            if rN == "wall" and rW == "wall" and x == x0 and y == y0 then
                B.put(x, y, { sprite = style.inside.corner, edge = "NW", bld = true })
            else
                for _, pair in ipairs({ { "N", rN }, { "W", rW } }) do
                    local s, role = pair[1], pair[2]
                    if role then
                        local fam = famFor(x, y, s)
                        B.put(x, y, { sprite = fam[(role == "wall") and s or (role .. s)], edge = s, bld = true })
                        if role == "window" and fam["bars" .. s] then
                            B.put(x, y, { sprite = fam["bars" .. s], edge = s, bld = true, over = true })
                        end
                        -- crasse sur chaque segment de mur et de fenêtre (règle 3 de l'esprit graphique du jeu)
                        if role ~= "door" and fam["grime" .. s] then
                            B.put(x, y, { sprite = fam["grime" .. s], edge = s, bld = true, over = true })
                        end
                        placed[#placed + 1] = { x, y, s, role }
                    end
                end
            end
        end
    end
    B.put(x0 + w, y0 + h, { sprite = style.outside.se, bld = true })       -- pilier du coin sud-est du MONDE
    -- lampe murale dehors, au-dessus de la porte : « Facing S/E » (_32/_33) s'accroche au bord N/W de la case ;
    -- « Facing N/W » (_36/_37, attachedS/E) au bord S/E de la case voisine (au nord / à l'ouest du mur)
    for _, pl in ipairs(placed) do
        if pl[4] == "door" then
            local face = (pl[3] == "N") and ((pl[2] == y0) and "N" or "S") or ((pl[1] == x0) and "W" or "E")
            local lx, ly = pl[1], pl[2]
            if face == "N" then ly = ly - 1 elseif face == "W" then lx = lx - 1 end
            B.put(lx, ly, { sprite = style.lamp[face], bld = true })
        end
    end
    for _, f in ipairs(guardFurniture(B, g)) do B.put(f[1], f[2], { sprite = f[3], bld = true }) end
    -- le toit plat : une unité « roof » sur les 6 cases de l'intérieur (S.placeRoof) ; bld : seulement si l'intérieur a
    -- été construit avec la guérite (pas sur un nid de sacs d'un monde commencé avant la 0.1.3)
    local unit = { id = "roofGuard", kind = "roof", sprite = style.roof, z = B.plan.z + 1, keys = {}, grime = {}, bld = true }
    for iy = 0, h - 1 do
        for ix = 0, w - 1 do
            local x, y = x0 + ix, y0 + iy
            local k = B.key(x, y)
            table.insert(unit.keys, k)
            local gr = {}
            local hh = hash(x, y, 61)
            if x == x0 then table.insert(gr, style.roofGrime.W) end
            if y == y0 then table.insert(gr, style.roofGrime.N) end
            if y == y0 + h - 1 and hh % 2 == 0 then table.insert(gr, style.roofGrime.S) end
            if x == x0 + w - 1 and hh % 3 == 0 then table.insert(gr, style.roofGrime.E) end
            unit.grime[k] = gr
        end
    end
    table.insert(B.plan.units, unit)
    B.plan.guard = { x0 = x0, y0 = y0, w = w, h = h }
end

local function stepTower(B, t)
    local side, cx, cy = B.side, B.cx, B.cy
    local n = P.BLD_TOWER_SQUARE
    local dx, dy = P.rotRect(side, t.u, t.v, n, n)
    local bx0, by0 = cx + dx, cy + dy
    local size = P.BLD_TOWER_SIZE
    for x = bx0, bx0 + n - 1 do
        for y = by0, by0 + n - 1 do
            B.reserve(x, y, "building")
            B.at(x, y).bld = true
        end
    end
    local unit = { id = "tower", kind = "building", z = B.plan.z, keys = {}, parts = {} }
    for x = bx0, bx0 + size[1] - 1 do
        for y = by0, by0 + size[2] - 1 do table.insert(unit.keys, B.key(x, y)) end
    end
    for _, e in ipairs(P.BLD_TOWER) do
        local x, y, z, kind, sprite, edge = bx0 + e[1], by0 + e[2], e[3], e[4], e[5], e[6]
        if z == 0 and kind == "F" then
            local ov = {}
            local hg = hash(x, y, 45)
            if hg % 3 == 0 then table.insert(ov, (hg % 2 == 0) and "overlay_grime_floor_01_28" or "overlay_grime_floor_01_29") end
            B.at(x, y).floor = { kind = "interior", base = sprite, overlays = ov, grass = {} }
        elseif z == 0 and kind == "O" then
            B.put(x, y, { sprite = sprite, edge = edge, bld = true })
        else
            -- les marches (z = 0) et tout ce qui est au-dessus : posés par le serveur, dans l'ordre de la liste triée
            table.insert(unit.parts, { x = x, y = y, z = B.plan.z + z, kind = kind, sprite = sprite, edge = edge })
        end
    end
    -- ordre de pose : niveau par niveau, les sols d'abord (une case du dessus a son sol avant ses murs et ses
    -- garde-corps), puis le reste dans l'ordre de la liste (tri stable : rang d'origine)
    for i, part in ipairs(unit.parts) do part.rank = i end
    table.sort(unit.parts, function(a, b)
        if a.z ~= b.z then return a.z < b.z end
        local fa, fb = (a.kind == "F") and 0 or 1, (b.kind == "F") and 0 or 1
        if fa ~= fb then return fa < fb end
        return a.rank < b.rank
    end)
    table.insert(B.plan.units, unit)
    local fx, fy = cx - (bx0 + 2), cy - (by0 + 2)
    local face = (math.abs(fx) >= math.abs(fy)) and (fx > 0 and "E" or "W") or (fy > 0 and "S" or "N")
    B.plan.tower = { x0 = bx0, y0 = by0, face = face }
end

function P.stepBuildings(B)
    if B.options.buildings == false then return end
    local bl = B.layout.buildings
    if not bl then return end
    if bl.guard then stepGuard(B, bl.guard, P.BLD_GUARD) end
    if bl.tower then stepTower(B, bl.tower) end
end
